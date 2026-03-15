import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.host import Host
from app.models.probe import TracerouteResult
from app.schemas.traceroute import TracerouteRequest, TracerouteResponse

router = APIRouter(prefix="/traceroute", tags=["traceroute"])


async def _run_traceroute(target: str, max_hops: int, timeout: int) -> dict:
    try:
        proc = await asyncio.create_subprocess_exec(
            "tracert", "-h", str(max_hops), "-w", str(timeout * 1000), target,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=max_hops * timeout + 10)
        output = stdout.decode(errors="replace")
        lines = [line.strip() for line in output.splitlines() if line.strip()]
        hops = []
        for line in lines[1:]:
            parts = line.split()
            if parts and parts[0].isdigit():
                hops.append({"hop": int(parts[0]), "raw": line})
        return {"completed": proc.returncode == 0, "hops": hops, "total_hops": len(hops)}
    except Exception as exc:
        return {"completed": False, "hops": [], "total_hops": 0, "error": str(exc)}


@router.post("/", response_model=TracerouteResponse, status_code=status.HTTP_201_CREATED)
async def run_traceroute(data: TracerouteRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    trace_data = await _run_traceroute(data.target, data.max_hops, data.timeout)
    trace = TracerouteResult(
        host_id=data.host_id,
        target=data.target,
        hops=trace_data["hops"],
        total_hops=trace_data["total_hops"],
        completed=trace_data["completed"],
    )
    db.add(trace)
    await db.flush()
    await db.refresh(trace)
    return trace


@router.get("/", response_model=list[TracerouteResponse])
async def list_traceroutes(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(TracerouteResult).order_by(TracerouteResult.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/compare")
async def compare_traceroutes(
    target: str = Query(...),
    limit: int = Query(10, ge=2, le=50),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(TracerouteResult)
        .where(TracerouteResult.target == target)
        .order_by(TracerouteResult.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    traces = result.scalars().all()
    return {
        "target": target,
        "trace_count": len(traces),
        "traces": [
            {
                "id": t.id,
                "total_hops": t.total_hops,
                "completed": t.completed,
                "hops": t.hops,
                "created_at": t.created_at.isoformat(),
            }
            for t in traces
        ],
    }


@router.get("/host/{host_id}", response_model=list[TracerouteResponse])
async def get_traceroutes_for_host(
    host_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(TracerouteResult)
        .where(TracerouteResult.host_id == host_id)
        .order_by(TracerouteResult.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{trace_id}", response_model=TracerouteResponse)
async def get_traceroute(trace_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TracerouteResult).where(TracerouteResult.id == trace_id))
    trace = result.scalar_one_or_none()
    if trace is None:
        raise HTTPException(status_code=404, detail="Traceroute result not found")
    return trace


@router.delete("/{trace_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_traceroute(trace_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TracerouteResult).where(TracerouteResult.id == trace_id))
    trace = result.scalar_one_or_none()
    if trace is None:
        raise HTTPException(status_code=404, detail="Traceroute result not found")
    await db.delete(trace)
