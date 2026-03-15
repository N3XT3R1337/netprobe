import ssl as stdlib_ssl
import socket
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.host import Host
from app.models.ssl import SSLCertificate
from app.schemas.ssl import SSLCertificateResponse, SSLCheckRequest

router = APIRouter(prefix="/ssl", tags=["ssl"])


def _fetch_ssl_info(hostname: str, port: int) -> dict:
    context = stdlib_ssl.create_default_context()
    try:
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                not_before = datetime.strptime(cert["notBefore"], "%b %d %H:%M:%S %Y %Z")
                not_after = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z")
                days_until = (not_after - datetime.utcnow()).days
                issuer_parts = dict(x[0] for x in cert.get("issuer", ()))
                subject_parts = dict(x[0] for x in cert.get("subject", ()))
                return {
                    "issuer": issuer_parts.get("organizationName", ""),
                    "subject": subject_parts.get("commonName", ""),
                    "serial_number": cert.get("serialNumber", ""),
                    "not_before": not_before,
                    "not_after": not_after,
                    "days_until_expiry": days_until,
                    "is_valid": days_until > 0,
                    "chain_valid": True,
                    "error_message": None,
                }
    except Exception as exc:
        return {
            "issuer": None,
            "subject": None,
            "serial_number": None,
            "not_before": None,
            "not_after": None,
            "days_until_expiry": None,
            "is_valid": False,
            "chain_valid": False,
            "error_message": str(exc),
        }


@router.get("/stats/")
async def get_ssl_stats(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(SSLCertificate.id)))
    valid = await db.execute(
        select(func.count(SSLCertificate.id)).where(SSLCertificate.is_valid == True)
    )
    expiring = await db.execute(
        select(func.count(SSLCertificate.id)).where(
            SSLCertificate.days_until_expiry.is_not(None),
            SSLCertificate.days_until_expiry <= 30,
            SSLCertificate.days_until_expiry > 0,
        )
    )
    expired = await db.execute(
        select(func.count(SSLCertificate.id)).where(
            SSLCertificate.days_until_expiry.is_not(None),
            SSLCertificate.days_until_expiry <= 0,
        )
    )
    return {
        "total": total.scalar_one(),
        "valid": valid.scalar_one(),
        "expiring_soon": expiring.scalar_one(),
        "expired": expired.scalar_one(),
    }


@router.get("/expiring", response_model=list[SSLCertificateResponse])
async def get_expiring_certs(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(SSLCertificate)
        .where(
            SSLCertificate.days_until_expiry.is_not(None),
            SSLCertificate.days_until_expiry <= days,
            SSLCertificate.days_until_expiry > 0,
        )
        .order_by(SSLCertificate.days_until_expiry.asc())
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/calendar")
async def get_ssl_calendar(
    months: int = Query(3, ge=1, le=12),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.utcnow() + timedelta(days=months * 30)
    query = (
        select(SSLCertificate)
        .where(
            SSLCertificate.not_after.is_not(None),
            SSLCertificate.not_after <= cutoff,
        )
        .order_by(SSLCertificate.not_after.asc())
    )
    result = await db.execute(query)
    certs = result.scalars().all()
    return {
        "months": months,
        "entries": [
            {
                "id": c.id,
                "hostname": c.hostname,
                "not_after": c.not_after.isoformat() if c.not_after else None,
                "days_until_expiry": c.days_until_expiry,
            }
            for c in certs
        ],
    }


@router.get("/", response_model=list[SSLCertificateResponse])
async def list_ssl_certs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(SSLCertificate).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/host/{host_id}", response_model=list[SSLCertificateResponse])
async def get_ssl_for_host(host_id: int, db: AsyncSession = Depends(get_db)):
    query = select(SSLCertificate).where(SSLCertificate.host_id == host_id)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{cert_id}", response_model=SSLCertificateResponse)
async def get_ssl_cert(cert_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SSLCertificate).where(SSLCertificate.id == cert_id))
    cert = result.scalar_one_or_none()
    if cert is None:
        raise HTTPException(status_code=404, detail="SSL certificate not found")
    return cert


@router.post("/check", response_model=SSLCertificateResponse, status_code=status.HTTP_201_CREATED)
async def check_ssl(data: SSLCheckRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Host).where(Host.id == data.host_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Host not found")
    import asyncio
    loop = asyncio.get_running_loop()
    info = await loop.run_in_executor(None, _fetch_ssl_info, data.hostname, data.port)
    cert = SSLCertificate(
        host_id=data.host_id,
        hostname=data.hostname,
        port=data.port,
        **info,
    )
    db.add(cert)
    await db.flush()
    await db.refresh(cert)
    return cert


@router.post("/check-all", status_code=status.HTTP_202_ACCEPTED)
async def check_all_ssl(db: AsyncSession = Depends(get_db)):
    query = select(SSLCertificate)
    result = await db.execute(query)
    certs = result.scalars().all()
    import asyncio
    loop = asyncio.get_running_loop()
    updated = 0
    for cert in certs:
        info = await loop.run_in_executor(None, _fetch_ssl_info, cert.hostname, cert.port)
        for key, value in info.items():
            setattr(cert, key, value)
        cert.checked_at = datetime.utcnow()
        updated += 1
    await db.flush()
    return {"status": "accepted", "certificates_checked": updated}


@router.delete("/{cert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ssl_cert(cert_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SSLCertificate).where(SSLCertificate.id == cert_id))
    cert = result.scalar_one_or_none()
    if cert is None:
        raise HTTPException(status_code=404, detail="SSL certificate not found")
    await db.delete(cert)
