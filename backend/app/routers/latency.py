from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.host import Host
from app.models.probe import LatencyRecord
from app.schemas.latency import LatencyRecordCreate, LatencyResponse

router = APIRouter(prefix="/latency", tags=["latency"])


@router.get("/stats/")
async def get_latency_stats(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(LatencyRecord.id)))
    avg_lat = await db.execute(select(func.avg(LatencyRecord.latency_ms)))
    min_lat = await db.execute(select(func.min(LatencyRecord.latency_ms)))
    max_lat = await db.execute(select(func.max(LatencyRecord.latency_ms)))
    avg_jitter = await db.execute(
        select(func.avg(LatencyRecord.jitter_ms)).where(LatencyRecord.jitter_ms.is_not(None))
    )
    avg_loss = await db.execute(
        select(func.avg(LatencyRecord.packet_loss_pct)).where(LatencyRecord.packet_loss_pct.is_not(None))
    )
    return {
        "total_records": total.scalar_one(),
        "avg_latency_ms": round(avg_lat.scalar_one() or 0, 2),
        "min_latency_ms": round(min_lat.scalar_one() or 0, 2),
        "max_latency_ms": round(max_lat.scalar_one() or 0, 2),
        "avg_jitter_ms": round(avg_jitter.scalar_one() or 0, 2),
        "avg_packet_loss_pct": round(avg_loss.scalar_one() or 0, 2),
    }


@router.get("/compare")
async def compare_latency(
    host_ids: str = Query(..., description="Comma-separated host IDs"),
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    id_list = [int(h.strip()) for h in host_ids.split(",")]
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    comparison = {}
    for hid in id_list:
        query = select(
            func.avg(LatencyRecord.latency_ms),
            func.min(LatencyRecord.latency_ms),
            func.max(LatencyRecord.latency_ms),
            func.avg(LatencyRecord.jitter_ms),
            func.avg(LatencyRecord.packet_loss_pct),
        ).where(LatencyRecord.host_id == hid, LatencyRecord.created_at >= cutoff)
        result = await db.execute(query)
        row = result.one()
        comparison[str(hid)] = {
            "avg_latency_ms": round(row[0] or 0, 2),
            "min_latency_ms": round(row[1] or 0, 2),
            "max_latency_ms": round(row[2] or 0, 2),
            "avg_jitter_ms": round(row[3] or 0, 2),
            "avg_packet_loss_pct": round(row[4] or 0, 2),
        }
    return {"hours": hours, "hosts": comparison}


@router.get("/", response_model=list[LatencyResponse])
async def list_latency_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(LatencyRecord).order_by(LatencyRecord.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{host_id}", response_model=list[LatencyResponse])
async def get_latency_for_host(
    host_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(LatencyRecord)
        .where(LatencyRecord.host_id == host_id)
        .order_by(LatencyRecord.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{host_id}/current")
async def get_current_latency(host_id: int, db: AsyncSession = Depends(get_db)):
    query = (
        select(LatencyRecord)
        .where(LatencyRecord.host_id == host_id)
        .order_by(LatencyRecord.created_at.desc())
        .limit(1)
    )
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    if record is None:
        raise HTTPException(status_code=404, detail="No latency records for host")
    return {
        "host_id": host_id,
        "latency_ms": record.latency_ms,
        "jitter_ms": record.jitter_ms,
        "packet_loss_pct": record.packet_loss_pct,
        "min_latency": record.min_latency,
        "max_latency": record.max_latency,
        "recorded_at": record.created_at.isoformat(),
    }


@router.get("/{host_id}/trend")
async def get_latency_trend(
    host_id: int,
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    query = (
        select(LatencyRecord)
        .where(LatencyRecord.host_id == host_id, LatencyRecord.created_at >= cutoff)
        .order_by(LatencyRecord.created_at.asc())
    )
    result = await db.execute(query)
    records = result.scalars().all()
    return {
        "host_id": host_id,
        "hours": hours,
        "data_points": [
            {
                "timestamp": r.created_at.isoformat(),
                "latency_ms": r.latency_ms,
                "jitter_ms": r.jitter_ms,
                "packet_loss_pct": r.packet_loss_pct,
            }
            for r in records
        ],
    }


@router.get("/{host_id}/percentiles")
async def get_latency_percentiles(
    host_id: int,
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    query = (
        select(LatencyRecord)
        .where(LatencyRecord.host_id == host_id, LatencyRecord.created_at >= cutoff)
        .order_by(LatencyRecord.created_at.desc())
        .limit(1)
    )
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    if record is None:
        raise HTTPException(status_code=404, detail="No latency records for host")
    return {
        "host_id": host_id,
        "p50": record.p50,
        "p95": record.p95,
        "p99": record.p99,
        "sample_count": record.sample_count,
    }


@router.get("/{host_id}/anomalies")
async def get_latency_anomalies(
    host_id: int,
    hours: int = Query(24, ge=1, le=720),
    threshold_multiplier: float = Query(2.0, ge=1.0),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    avg_result = await db.execute(
        select(func.avg(LatencyRecord.latency_ms))
        .where(LatencyRecord.host_id == host_id, LatencyRecord.created_at >= cutoff)
    )
    avg_val = avg_result.scalar_one() or 0
    all_records = await db.execute(
        select(LatencyRecord.latency_ms)
        .where(LatencyRecord.host_id == host_id, LatencyRecord.created_at >= cutoff)
    )
    values = [r[0] for r in all_records.all()]
    if len(values) > 1:
        variance = sum((v - avg_val) ** 2 for v in values) / len(values)
        std_val = variance ** 0.5
    else:
        std_val = 0
    upper_bound = avg_val + (std_val * threshold_multiplier)
    anomaly_query = (
        select(LatencyRecord)
        .where(
            LatencyRecord.host_id == host_id,
            LatencyRecord.created_at >= cutoff,
            LatencyRecord.latency_ms > upper_bound,
        )
        .order_by(LatencyRecord.created_at.desc())
    )
    result = await db.execute(anomaly_query)
    records = result.scalars().all()
    return {
        "host_id": host_id,
        "avg_latency_ms": round(avg_val, 2),
        "std_dev_ms": round(std_val, 2),
        "upper_bound_ms": round(upper_bound, 2),
        "anomaly_count": len(records),
        "anomalies": [
            {"timestamp": r.created_at.isoformat(), "latency_ms": r.latency_ms}
            for r in records
        ],
    }


@router.get("/{host_id}/jitter")
async def get_jitter_data(
    host_id: int,
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    query = (
        select(LatencyRecord)
        .where(
            LatencyRecord.host_id == host_id,
            LatencyRecord.created_at >= cutoff,
            LatencyRecord.jitter_ms.is_not(None),
        )
        .order_by(LatencyRecord.created_at.asc())
    )
    result = await db.execute(query)
    records = result.scalars().all()
    return {
        "host_id": host_id,
        "hours": hours,
        "data_points": [
            {"timestamp": r.created_at.isoformat(), "jitter_ms": r.jitter_ms}
            for r in records
        ],
    }


@router.get("/{host_id}/packet-loss")
async def get_packet_loss_data(
    host_id: int,
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    query = (
        select(LatencyRecord)
        .where(
            LatencyRecord.host_id == host_id,
            LatencyRecord.created_at >= cutoff,
            LatencyRecord.packet_loss_pct.is_not(None),
        )
        .order_by(LatencyRecord.created_at.asc())
    )
    result = await db.execute(query)
    records = result.scalars().all()
    return {
        "host_id": host_id,
        "hours": hours,
        "data_points": [
            {"timestamp": r.created_at.isoformat(), "packet_loss_pct": r.packet_loss_pct}
            for r in records
        ],
    }


@router.post("/record", response_model=LatencyResponse, status_code=status.HTTP_201_CREATED)
async def record_latency(data: LatencyRecordCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    record = LatencyRecord(**data.model_dump())
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record
