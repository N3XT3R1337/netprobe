from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert, AlertStatus
from app.models.host import Host, HostStatus
from app.models.probe import LatencyRecord, ProbeResult

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary")
async def get_summary(db: AsyncSession = Depends(get_db)):
    host_count = await db.execute(select(func.count(Host.id)))
    hosts_up = await db.execute(select(func.count(Host.id)).where(Host.status == HostStatus.UP))
    alert_count = await db.execute(
        select(func.count(Alert.id)).where(Alert.status == AlertStatus.FIRING)
    )
    avg_latency = await db.execute(select(func.avg(LatencyRecord.latency_ms)))
    return {
        "total_hosts": host_count.scalar_one(),
        "hosts_up": hosts_up.scalar_one(),
        "active_alerts": alert_count.scalar_one(),
        "avg_latency_ms": round(avg_latency.scalar_one() or 0, 2),
    }


@router.get("/health")
async def get_health(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(Host.id)))
    up = await db.execute(select(func.count(Host.id)).where(Host.status == HostStatus.UP))
    down = await db.execute(select(func.count(Host.id)).where(Host.status == HostStatus.DOWN))
    critical_alerts = await db.execute(
        select(func.count(Alert.id)).where(
            Alert.status == AlertStatus.FIRING,
            Alert.severity == "CRITICAL",
        )
    )
    total_val = total.scalar_one()
    up_val = up.scalar_one()
    score = round((up_val / total_val * 100) if total_val > 0 else 100, 1)
    return {
        "score": score,
        "total_hosts": total_val,
        "hosts_up": up_val,
        "hosts_down": down.scalar_one(),
        "critical_alerts": critical_alerts.scalar_one(),
        "status": "healthy" if score >= 90 else "degraded" if score >= 70 else "critical",
    }


@router.get("/recent-events")
async def get_recent_events(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    alerts_query = (
        select(Alert)
        .order_by(Alert.triggered_at.desc())
        .limit(limit)
    )
    alerts_result = await db.execute(alerts_query)
    alerts = alerts_result.scalars().all()
    events = [
        {
            "type": "alert",
            "id": a.id,
            "severity": a.severity.value,
            "status": a.status.value,
            "message": a.message,
            "timestamp": a.triggered_at.isoformat(),
        }
        for a in alerts
    ]
    probes_query = (
        select(ProbeResult)
        .where(ProbeResult.error_message.is_not(None))
        .order_by(ProbeResult.created_at.desc())
        .limit(limit)
    )
    probes_result = await db.execute(probes_query)
    failed_probes = probes_result.scalars().all()
    for p in failed_probes:
        events.append({
            "type": "probe_failure",
            "id": p.id,
            "probe_type": p.probe_type.value,
            "target": p.target,
            "error": p.error_message,
            "timestamp": p.created_at.isoformat(),
        })
    events.sort(key=lambda e: e["timestamp"], reverse=True)
    return events[:limit]


@router.get("/top-issues")
async def get_top_issues(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Alert)
        .where(Alert.status == AlertStatus.FIRING)
        .order_by(Alert.severity.desc(), Alert.triggered_at.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    alerts = result.scalars().all()
    return [
        {
            "id": a.id,
            "severity": a.severity.value,
            "message": a.message,
            "host_id": a.host_id,
            "triggered_at": a.triggered_at.isoformat(),
        }
        for a in alerts
    ]


@router.get("/metrics")
async def get_key_metrics(
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    total_probes = await db.execute(
        select(func.count(ProbeResult.id)).where(ProbeResult.created_at >= cutoff)
    )
    failed_probes = await db.execute(
        select(func.count(ProbeResult.id)).where(
            ProbeResult.created_at >= cutoff,
            ProbeResult.error_message.is_not(None),
        )
    )
    avg_latency = await db.execute(
        select(func.avg(LatencyRecord.latency_ms)).where(LatencyRecord.created_at >= cutoff)
    )
    new_alerts = await db.execute(
        select(func.count(Alert.id)).where(Alert.triggered_at >= cutoff)
    )
    total_p = total_probes.scalar_one()
    failed_p = failed_probes.scalar_one()
    return {
        "hours": hours,
        "total_probes": total_p,
        "failed_probes": failed_p,
        "probe_success_rate": round((total_p - failed_p) / total_p * 100, 2) if total_p > 0 else 100.0,
        "avg_latency_ms": round(avg_latency.scalar_one() or 0, 2),
        "new_alerts": new_alerts.scalar_one(),
    }


@router.get("/uptime")
async def get_uptime_stats(
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
):
    hosts_result = await db.execute(select(Host))
    hosts = hosts_result.scalars().all()
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    uptimes = []
    for host in hosts:
        total = await db.execute(
            select(func.count(ProbeResult.id)).where(
                ProbeResult.host_id == host.id,
                ProbeResult.created_at >= cutoff,
            )
        )
        success = await db.execute(
            select(func.count(ProbeResult.id)).where(
                ProbeResult.host_id == host.id,
                ProbeResult.created_at >= cutoff,
                ProbeResult.error_message.is_(None),
            )
        )
        total_val = total.scalar_one()
        success_val = success.scalar_one()
        uptimes.append({
            "host_id": host.id,
            "ip_address": host.ip_address,
            "hostname": host.hostname,
            "total_probes": total_val,
            "successful_probes": success_val,
            "uptime_pct": round(success_val / total_val * 100, 2) if total_val > 0 else 0.0,
        })
    return {"hours": hours, "hosts": uptimes}
