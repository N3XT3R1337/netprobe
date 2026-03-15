from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.host import Host, HostStatus, Port, ServiceFingerprint
from app.schemas.host import (
    HostCreate,
    HostResponse,
    HostUpdate,
    PortResponse,
    ServiceFingerprintResponse,
)

router = APIRouter(prefix="/hosts", tags=["hosts"])


@router.get("/search/", response_model=list[HostResponse])
async def search_hosts(
    q: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    pattern = f"%{q}%"
    query = (
        select(Host)
        .options(selectinload(Host.ports))
        .where(
            or_(
                Host.ip_address.ilike(pattern),
                Host.hostname.ilike(pattern),
            )
        )
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/stats/")
async def get_host_stats(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(Host.id)))
    up = await db.execute(select(func.count(Host.id)).where(Host.status == HostStatus.UP))
    down = await db.execute(select(func.count(Host.id)).where(Host.status == HostStatus.DOWN))
    unknown = await db.execute(select(func.count(Host.id)).where(Host.status == HostStatus.UNKNOWN))
    os_counts = await db.execute(
        select(Host.os_fingerprint, func.count(Host.id))
        .where(Host.os_fingerprint.is_not(None))
        .group_by(Host.os_fingerprint)
    )
    return {
        "total": total.scalar_one(),
        "up": up.scalar_one(),
        "down": down.scalar_one(),
        "unknown": unknown.scalar_one(),
        "by_os": dict(os_counts.all()),
    }


@router.get("/", response_model=list[HostResponse])
async def list_hosts(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status_filter: HostStatus | None = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
):
    query = select(Host).options(selectinload(Host.ports)).offset(skip).limit(limit)
    if status_filter is not None:
        query = query.where(Host.status == status_filter)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{host_id}", response_model=HostResponse)
async def get_host(host_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Host).options(selectinload(Host.ports)).where(Host.id == host_id)
    result = await db.execute(query)
    host = result.scalar_one_or_none()
    if host is None:
        raise HTTPException(status_code=404, detail="Host not found")
    return host


@router.post("/", response_model=HostResponse, status_code=status.HTTP_201_CREATED)
async def create_host(data: HostCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Host).where(Host.ip_address == data.ip_address))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Host with this IP already exists")
    host = Host(**data.model_dump())
    db.add(host)
    await db.flush()
    await db.refresh(host, attribute_names=["ports"])
    return host


@router.put("/{host_id}", response_model=HostResponse)
async def update_host(host_id: int, data: HostUpdate, db: AsyncSession = Depends(get_db)):
    query = select(Host).options(selectinload(Host.ports)).where(Host.id == host_id)
    result = await db.execute(query)
    host = result.scalar_one_or_none()
    if host is None:
        raise HTTPException(status_code=404, detail="Host not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(host, key, value)
    host.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(host, attribute_names=["ports"])
    return host


@router.delete("/{host_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_host(host_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == host_id))
    host = result.scalar_one_or_none()
    if host is None:
        raise HTTPException(status_code=404, detail="Host not found")
    await db.delete(host)


@router.get("/{host_id}/ports", response_model=list[PortResponse])
async def list_host_ports(host_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    ports_result = await db.execute(select(Port).where(Port.host_id == host_id))
    return ports_result.scalars().all()


@router.get("/{host_id}/services", response_model=list[ServiceFingerprintResponse])
async def list_host_services(host_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    svc_result = await db.execute(select(ServiceFingerprint).where(ServiceFingerprint.host_id == host_id))
    return svc_result.scalars().all()


@router.post("/scan-subnet", status_code=status.HTTP_202_ACCEPTED)
async def scan_subnet(cidr: str = Query(...), db: AsyncSession = Depends(get_db)):
    import ipaddress
    try:
        network = ipaddress.ip_network(cidr, strict=False)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid CIDR notation")
    hosts_found = []
    for addr in list(network.hosts())[:256]:
        ip_str = str(addr)
        existing = await db.execute(select(Host).where(Host.ip_address == ip_str))
        if existing.scalar_one_or_none() is None:
            host = Host(ip_address=ip_str, status=HostStatus.UNKNOWN)
            db.add(host)
            hosts_found.append(ip_str)
    await db.flush()
    return {"status": "accepted", "cidr": cidr, "hosts_queued": len(hosts_found)}


@router.post("/{host_id}/scan-ports", status_code=status.HTTP_202_ACCEPTED)
async def scan_ports(host_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == host_id))
    host = result.scalar_one_or_none()
    if host is None:
        raise HTTPException(status_code=404, detail="Host not found")
    return {"status": "accepted", "host_id": host_id, "ip_address": host.ip_address}


@router.patch("/{host_id}/status", response_model=HostResponse)
async def update_host_status(
    host_id: int,
    new_status: HostStatus = Query(..., alias="status"),
    db: AsyncSession = Depends(get_db),
):
    query = select(Host).options(selectinload(Host.ports)).where(Host.id == host_id)
    result = await db.execute(query)
    host = result.scalar_one_or_none()
    if host is None:
        raise HTTPException(status_code=404, detail="Host not found")
    host.status = new_status
    host.last_seen = datetime.utcnow()
    host.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(host, attribute_names=["ports"])
    return host
