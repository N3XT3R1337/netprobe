import asyncio
import socket
import time

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.host import Host
from app.models.probe import ProbeResult, ProbeType
from app.schemas.probe import (
    BulkProbeRequest,
    DnsProbeRequest,
    HttpProbeRequest,
    PingProbeRequest,
    ProbeResponse,
    TcpProbeRequest,
)

router = APIRouter(prefix="/probes", tags=["probes"])


async def _run_ping(target: str, count: int, timeout: int) -> dict:
    try:
        proc = await asyncio.create_subprocess_exec(
            "ping", "-n", str(count), "-w", str(timeout * 1000), target,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout + 5)
        output = stdout.decode(errors="replace")
        return {"success": proc.returncode == 0, "output": output}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def _run_tcp(host: str, port: int, timeout: int) -> dict:
    start = time.monotonic()
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port), timeout=timeout
        )
        elapsed = (time.monotonic() - start) * 1000
        writer.close()
        await writer.wait_closed()
        return {"success": True, "latency_ms": round(elapsed, 2)}
    except Exception as exc:
        elapsed = (time.monotonic() - start) * 1000
        return {"success": False, "latency_ms": round(elapsed, 2), "error": str(exc)}


async def _run_dns(hostname: str, record_type: str) -> dict:
    loop = asyncio.get_running_loop()
    try:
        result = await loop.getaddrinfo(hostname, None)
        addresses = list({addr[4][0] for addr in result})
        return {"success": True, "addresses": addresses, "record_type": record_type}
    except socket.gaierror as exc:
        return {"success": False, "error": str(exc)}


async def _run_http(url: str, method: str, headers: dict | None, timeout: int) -> dict:
    import urllib.request
    import urllib.error
    loop = asyncio.get_running_loop()
    req = urllib.request.Request(url, method=method, headers=headers or {})
    start = time.monotonic()
    try:
        resp = await loop.run_in_executor(
            None, lambda: urllib.request.urlopen(req, timeout=timeout)
        )
        elapsed = (time.monotonic() - start) * 1000
        return {
            "success": True,
            "status_code": resp.status,
            "latency_ms": round(elapsed, 2),
            "headers": dict(resp.headers),
        }
    except urllib.error.HTTPError as exc:
        elapsed = (time.monotonic() - start) * 1000
        return {
            "success": False,
            "status_code": exc.code,
            "latency_ms": round(elapsed, 2),
            "error": str(exc),
        }
    except Exception as exc:
        elapsed = (time.monotonic() - start) * 1000
        return {"success": False, "latency_ms": round(elapsed, 2), "error": str(exc)}


@router.get("/stats/")
async def get_probe_stats(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(ProbeResult.id)))
    by_type = await db.execute(
        select(ProbeResult.probe_type, func.count(ProbeResult.id))
        .group_by(ProbeResult.probe_type)
    )
    success = await db.execute(
        select(func.count(ProbeResult.id)).where(ProbeResult.error_message.is_(None))
    )
    total_val = total.scalar_one()
    success_val = success.scalar_one()
    return {
        "total": total_val,
        "by_type": dict(by_type.all()),
        "success_count": success_val,
        "success_rate": round(success_val / total_val * 100, 2) if total_val > 0 else 0.0,
    }


@router.get("/", response_model=list[ProbeResponse])
async def list_probes(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(ProbeResult).order_by(ProbeResult.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/history/{target}", response_model=list[ProbeResponse])
async def get_probe_history(
    target: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(ProbeResult)
        .where(ProbeResult.target == target)
        .order_by(ProbeResult.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/host/{host_id}", response_model=list[ProbeResponse])
async def get_probes_for_host(
    host_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(ProbeResult)
        .where(ProbeResult.host_id == host_id)
        .order_by(ProbeResult.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/host/{host_id}/latest", response_model=list[ProbeResponse])
async def get_latest_probes_for_host(host_id: int, db: AsyncSession = Depends(get_db)):
    subq = (
        select(
            ProbeResult.probe_type,
            func.max(ProbeResult.id).label("max_id"),
        )
        .where(ProbeResult.host_id == host_id)
        .group_by(ProbeResult.probe_type)
        .subquery()
    )
    query = select(ProbeResult).join(subq, ProbeResult.id == subq.c.max_id)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{probe_id}", response_model=ProbeResponse)
async def get_probe(probe_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ProbeResult).where(ProbeResult.id == probe_id))
    probe = result.scalar_one_or_none()
    if probe is None:
        raise HTTPException(status_code=404, detail="Probe result not found")
    return probe


@router.post("/ping", response_model=ProbeResponse, status_code=status.HTTP_201_CREATED)
async def execute_ping_probe(data: PingProbeRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    ping_result = await _run_ping(data.target, data.count, data.timeout)
    probe = ProbeResult(
        host_id=data.host_id,
        probe_type=ProbeType.PING,
        target=data.target,
        latency_ms=None,
        response_data=ping_result,
        error_message=ping_result.get("error"),
    )
    db.add(probe)
    await db.flush()
    await db.refresh(probe)
    return probe


@router.post("/http", response_model=ProbeResponse, status_code=status.HTTP_201_CREATED)
async def execute_http_probe(data: HttpProbeRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    http_result = await _run_http(data.url, data.method, data.headers, data.timeout)
    probe = ProbeResult(
        host_id=data.host_id,
        probe_type=ProbeType.HTTP,
        target=data.url,
        status_code=http_result.get("status_code"),
        latency_ms=http_result.get("latency_ms"),
        response_data=http_result,
        error_message=http_result.get("error"),
    )
    db.add(probe)
    await db.flush()
    await db.refresh(probe)
    return probe


@router.post("/tcp", response_model=ProbeResponse, status_code=status.HTTP_201_CREATED)
async def execute_tcp_probe(data: TcpProbeRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    tcp_result = await _run_tcp(data.host, data.port, data.timeout)
    probe = ProbeResult(
        host_id=data.host_id,
        probe_type=ProbeType.TCP,
        target=f"{data.host}:{data.port}",
        latency_ms=tcp_result.get("latency_ms"),
        response_data=tcp_result,
        error_message=tcp_result.get("error"),
    )
    db.add(probe)
    await db.flush()
    await db.refresh(probe)
    return probe


@router.post("/dns", response_model=ProbeResponse, status_code=status.HTTP_201_CREATED)
async def execute_dns_probe(data: DnsProbeRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    dns_result = await _run_dns(data.hostname, data.record_type)
    probe = ProbeResult(
        host_id=data.host_id,
        probe_type=ProbeType.DNS,
        target=data.hostname,
        response_data=dns_result,
        error_message=dns_result.get("error"),
    )
    db.add(probe)
    await db.flush()
    await db.refresh(probe)
    return probe


@router.post("/bulk", response_model=list[ProbeResponse], status_code=status.HTTP_201_CREATED)
async def execute_bulk_probes(data: BulkProbeRequest, db: AsyncSession = Depends(get_db)):
    results = []
    for probe_req in data.probes:
        if isinstance(probe_req, PingProbeRequest):
            r = await execute_ping_probe(probe_req, db)
        elif isinstance(probe_req, HttpProbeRequest):
            r = await execute_http_probe(probe_req, db)
        elif isinstance(probe_req, TcpProbeRequest):
            r = await execute_tcp_probe(probe_req, db)
        else:
            r = await execute_dns_probe(probe_req, db)
        results.append(r)
    return results


@router.delete("/{probe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_probe(probe_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ProbeResult).where(ProbeResult.id == probe_id))
    probe = result.scalar_one_or_none()
    if probe is None:
        raise HTTPException(status_code=404, detail="Probe result not found")
    await db.delete(probe)
