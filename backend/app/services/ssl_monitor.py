import asyncio
import ssl
import socket
from datetime import datetime
from typing import Any

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.host import Host, Port, PortState
from app.models.alert import SSLCertificate


class SSLMonitorService:
    def __init__(self, db: AsyncSession, timeout: float = 10.0):
        self._db = db
        self._timeout = timeout

    async def check_certificate(self, hostname: str, port: int = 443) -> dict[str, Any]:
        loop = asyncio.get_event_loop()
        try:
            cert_data = await asyncio.wait_for(
                loop.run_in_executor(None, self._fetch_certificate, hostname, port),
                timeout=self._timeout,
            )
            return cert_data
        except asyncio.TimeoutError:
            return {
                "hostname": hostname,
                "port": port,
                "error": "Connection timed out",
                "is_valid": False,
            }
        except Exception as exc:
            return {
                "hostname": hostname,
                "port": port,
                "error": str(exc),
                "is_valid": False,
            }

    def _fetch_certificate(self, hostname: str, port: int) -> dict[str, Any]:
        context = ssl.create_default_context()
        conn = context.wrap_socket(socket.socket(socket.AF_INET), server_hostname=hostname)
        conn.settimeout(self._timeout)
        try:
            conn.connect((hostname, port))
            cert = conn.getpeercert()
            der_cert = conn.getpeercert(binary_form=True)
            cipher = conn.cipher()
            tls_version = conn.version()
        finally:
            conn.close()

        if not cert:
            return {
                "hostname": hostname,
                "port": port,
                "error": "No certificate returned",
                "is_valid": False,
            }

        subject = dict(x[0] for x in cert.get("subject", ()))
        issuer = dict(x[0] for x in cert.get("issuer", ()))
        serial = cert.get("serialNumber", "")
        not_before_str = cert.get("notBefore", "")
        not_after_str = cert.get("notAfter", "")

        not_before = None
        not_after = None
        days_until_expiry = None

        try:
            not_before = datetime.strptime(not_before_str, "%b %d %H:%M:%S %Y %Z")
        except Exception:
            pass

        try:
            not_after = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z")
            days_until_expiry = (not_after - datetime.utcnow()).days
        except Exception:
            pass

        san = [entry[1] for entry in cert.get("subjectAltName", ())]

        return {
            "hostname": hostname,
            "port": port,
            "subject": subject,
            "issuer": issuer,
            "serial_number": serial,
            "not_before": not_before.isoformat() if not_before else None,
            "not_after": not_after.isoformat() if not_after else None,
            "days_until_expiry": days_until_expiry,
            "subject_alt_names": san,
            "cipher": cipher,
            "tls_version": tls_version,
            "is_valid": True,
        }

    async def validate_chain(self, hostname: str, port: int = 443) -> dict[str, Any]:
        loop = asyncio.get_event_loop()
        try:
            result = await asyncio.wait_for(
                loop.run_in_executor(None, self._validate_chain_sync, hostname, port),
                timeout=self._timeout,
            )
            return result
        except Exception as exc:
            return {
                "hostname": hostname,
                "port": port,
                "chain_valid": False,
                "error": str(exc),
            }

    def _validate_chain_sync(self, hostname: str, port: int) -> dict[str, Any]:
        context = ssl.create_default_context()
        context.check_hostname = True
        context.verify_mode = ssl.CERT_REQUIRED
        conn = context.wrap_socket(socket.socket(socket.AF_INET), server_hostname=hostname)
        conn.settimeout(self._timeout)
        try:
            conn.connect((hostname, port))
            cert = conn.getpeercert()
            return {
                "hostname": hostname,
                "port": port,
                "chain_valid": True,
                "verified_by": dict(x[0] for x in cert.get("issuer", ())).get("organizationName", ""),
            }
        except ssl.SSLCertVerificationError as exc:
            return {
                "hostname": hostname,
                "port": port,
                "chain_valid": False,
                "error": str(exc),
            }
        finally:
            conn.close()

    async def get_expiry_days(self, hostname: str, port: int = 443) -> dict[str, Any]:
        cert_info = await self.check_certificate(hostname, port)
        return {
            "hostname": hostname,
            "port": port,
            "days_until_expiry": cert_info.get("days_until_expiry"),
            "not_after": cert_info.get("not_after"),
            "is_valid": cert_info.get("is_valid", False),
            "error": cert_info.get("error"),
        }

    async def check_all_monitored(self) -> list[dict]:
        stmt = (
            select(Host, Port)
            .join(Port, Port.host_id == Host.id)
            .where(
                Port.state == PortState.OPEN,
                Port.port_number.in_([443, 8443, 993, 995, 465, 636]),
            )
        )
        result = await self._db.execute(stmt)
        rows = result.all()

        results = []
        for host, port in rows:
            hostname = host.hostname or host.ip_address
            cert_info = await self.check_certificate(hostname, port.port_number)
            chain_info = await self.validate_chain(hostname, port.port_number)
            cert_info["chain_valid"] = chain_info.get("chain_valid", False)
            cert_info["chain_details"] = chain_info
            await self._save_certificate(host.id, cert_info)
            results.append(cert_info)

        return results

    async def get_expiring_soon(self, days: int = 30) -> list[dict]:
        stmt = (
            select(SSLCertificate)
            .where(
                and_(
                    SSLCertificate.days_until_expiry.isnot(None),
                    SSLCertificate.days_until_expiry <= days,
                    SSLCertificate.days_until_expiry >= 0,
                )
            )
            .order_by(SSLCertificate.days_until_expiry)
        )
        result = await self._db.execute(stmt)
        certs = result.scalars().all()
        return [
            {
                "id": c.id,
                "host_id": c.host_id,
                "hostname": c.hostname,
                "port": c.port,
                "issuer": c.issuer,
                "subject": c.subject,
                "not_before": c.not_before.isoformat() if c.not_before else None,
                "not_after": c.not_after.isoformat() if c.not_after else None,
                "days_until_expiry": c.days_until_expiry,
                "chain_valid": c.chain_valid,
                "last_checked": c.last_checked.isoformat(),
            }
            for c in certs
        ]

    async def _save_certificate(self, host_id: int, cert_info: dict) -> None:
        hostname = cert_info.get("hostname", "")
        port = cert_info.get("port", 443)

        stmt = select(SSLCertificate).where(
            and_(
                SSLCertificate.host_id == host_id,
                SSLCertificate.hostname == hostname,
                SSLCertificate.port == port,
            )
        )
        result = await self._db.execute(stmt)
        existing = result.scalar_one_or_none()

        subject = cert_info.get("subject", {})
        issuer = cert_info.get("issuer", {})
        subject_str = ", ".join(f"{k}={v}" for k, v in subject.items()) if isinstance(subject, dict) else str(subject)
        issuer_str = ", ".join(f"{k}={v}" for k, v in issuer.items()) if isinstance(issuer, dict) else str(issuer)

        not_before = None
        not_after = None
        if cert_info.get("not_before"):
            try:
                not_before = datetime.fromisoformat(cert_info["not_before"])
            except Exception:
                pass
        if cert_info.get("not_after"):
            try:
                not_after = datetime.fromisoformat(cert_info["not_after"])
            except Exception:
                pass

        now = datetime.utcnow()

        if existing is None:
            cert = SSLCertificate(
                host_id=host_id,
                hostname=hostname,
                port=port,
                issuer=issuer_str,
                subject=subject_str,
                serial_number=cert_info.get("serial_number", ""),
                not_before=not_before,
                not_after=not_after,
                days_until_expiry=cert_info.get("days_until_expiry"),
                chain_valid=cert_info.get("chain_valid", False),
                chain_details=cert_info.get("chain_details"),
                last_checked=now,
            )
            self._db.add(cert)
        else:
            existing.issuer = issuer_str
            existing.subject = subject_str
            existing.serial_number = cert_info.get("serial_number", "")
            existing.not_before = not_before
            existing.not_after = not_after
            existing.days_until_expiry = cert_info.get("days_until_expiry")
            existing.chain_valid = cert_info.get("chain_valid", False)
            existing.chain_details = cert_info.get("chain_details")
            existing.last_checked = now

        await self._db.flush()
