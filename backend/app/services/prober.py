import asyncio
import socket
import ssl
import time
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.host import Host
from app.models.probe import ProbeResult, ProbeType


class PingProber:
    def __init__(self, timeout: float = 5.0):
        self._timeout = timeout
        self._common_ports = [80, 443, 22, 445, 139, 53, 3389]

    async def probe(self, target: str) -> dict:
        start = time.monotonic()
        success = False
        latency_ms = 0.0
        port_reached = 0

        for port in self._common_ports:
            try:
                conn_start = time.monotonic()
                _, writer = await asyncio.wait_for(
                    asyncio.open_connection(target, port),
                    timeout=self._timeout,
                )
                latency_ms = (time.monotonic() - conn_start) * 1000
                writer.close()
                await writer.wait_closed()
                success = True
                port_reached = port
                break
            except Exception:
                continue

        total_ms = (time.monotonic() - start) * 1000
        return {
            "target": target,
            "success": success,
            "latency_ms": round(latency_ms, 3) if success else None,
            "total_ms": round(total_ms, 3),
            "port_reached": port_reached if success else None,
            "probe_type": "PING",
        }


class HTTPProber:
    def __init__(self, timeout: float = 10.0, follow_redirects: bool = True, max_redirects: int = 5):
        self._timeout = timeout
        self._follow_redirects = follow_redirects
        self._max_redirects = max_redirects

    async def probe(self, target: str, port: int = 80, use_ssl: bool = False, path: str = "/") -> dict:
        result: dict[str, Any] = {
            "target": target,
            "port": port,
            "use_ssl": use_ssl,
            "probe_type": "HTTP",
            "success": False,
        }

        total_start = time.monotonic()

        try:
            dns_start = time.monotonic()
            loop = asyncio.get_event_loop()
            addr_info = await asyncio.wait_for(
                loop.run_in_executor(None, socket.getaddrinfo, target, port, socket.AF_INET, socket.SOCK_STREAM),
                timeout=self._timeout,
            )
            dns_ms = (time.monotonic() - dns_start) * 1000
            result["dns_resolution_ms"] = round(dns_ms, 3)
            result["resolved_address"] = addr_info[0][4][0] if addr_info else None
        except Exception as exc:
            result["error"] = f"DNS resolution failed: {exc}"
            result["total_ms"] = round((time.monotonic() - total_start) * 1000, 3)
            return result

        try:
            tcp_start = time.monotonic()
            if use_ssl:
                ssl_context = ssl.create_default_context()
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(target, port, ssl=ssl_context),
                    timeout=self._timeout,
                )
                tcp_connect_ms = (time.monotonic() - tcp_start) * 1000
                result["tcp_connect_ms"] = round(tcp_connect_ms, 3)

                ssl_object = writer.get_extra_info("ssl_object")
                if ssl_object:
                    result["tls_version"] = ssl_object.version()
                    result["tls_cipher"] = ssl_object.cipher()
                    cert = ssl_object.getpeercert()
                    if cert:
                        result["ssl_info"] = self._parse_cert(cert)
            else:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(target, port),
                    timeout=self._timeout,
                )
                tcp_connect_ms = (time.monotonic() - tcp_start) * 1000
                result["tcp_connect_ms"] = round(tcp_connect_ms, 3)
        except Exception as exc:
            result["error"] = f"Connection failed: {exc}"
            result["total_ms"] = round((time.monotonic() - total_start) * 1000, 3)
            return result

        try:
            request = f"GET {path} HTTP/1.1\r\nHost: {target}\r\nConnection: close\r\nUser-Agent: netprobe/1.0\r\n\r\n"
            send_start = time.monotonic()
            writer.write(request.encode())
            await writer.drain()

            first_byte = await asyncio.wait_for(reader.read(1), timeout=self._timeout)
            ttfb_ms = (time.monotonic() - send_start) * 1000
            result["ttfb_ms"] = round(ttfb_ms, 3)

            remaining = await asyncio.wait_for(reader.read(65536), timeout=self._timeout)
            response_data = first_byte + remaining

            writer.close()
            await writer.wait_closed()

            decoded = response_data.decode("utf-8", errors="replace")
            lines = decoded.split("\r\n")
            status_line = lines[0] if lines else ""
            parts = status_line.split(" ", 2)
            status_code = int(parts[1]) if len(parts) >= 2 else 0

            headers = {}
            for line in lines[1:]:
                if ": " in line:
                    key, val = line.split(": ", 1)
                    headers[key.lower()] = val
                elif line == "":
                    break

            result["status_code"] = status_code
            result["headers"] = headers
            result["success"] = 200 <= status_code < 400
            result["content_length"] = len(response_data)

            if self._follow_redirects and status_code in (301, 302, 303, 307, 308):
                location = headers.get("location", "")
                result["redirect_location"] = location

        except Exception as exc:
            result["error"] = f"Request failed: {exc}"

        result["total_ms"] = round((time.monotonic() - total_start) * 1000, 3)
        result["latency_ms"] = result.get("ttfb_ms", result["total_ms"])
        return result

    def _parse_cert(self, cert: dict) -> dict:
        info: dict[str, Any] = {}
        subject = dict(x[0] for x in cert.get("subject", ()))
        issuer = dict(x[0] for x in cert.get("issuer", ()))
        info["subject"] = subject
        info["issuer"] = issuer
        info["serial_number"] = cert.get("serialNumber", "")
        info["not_before"] = cert.get("notBefore", "")
        info["not_after"] = cert.get("notAfter", "")
        info["subject_alt_names"] = [x[1] for x in cert.get("subjectAltName", ())]

        not_after = cert.get("notAfter")
        if not_after:
            try:
                expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
                days_left = (expiry - datetime.utcnow()).days
                info["days_until_expiry"] = days_left
                info["expired"] = days_left < 0
            except Exception:
                pass

        return info


class TCPProber:
    def __init__(self, timeout: float = 5.0):
        self._timeout = timeout

    async def probe(self, target: str, port: int) -> dict:
        start = time.monotonic()
        try:
            _, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port),
                timeout=self._timeout,
            )
            latency_ms = (time.monotonic() - start) * 1000
            writer.close()
            await writer.wait_closed()
            return {
                "target": target,
                "port": port,
                "success": True,
                "latency_ms": round(latency_ms, 3),
                "probe_type": "TCP",
            }
        except Exception as exc:
            latency_ms = (time.monotonic() - start) * 1000
            return {
                "target": target,
                "port": port,
                "success": False,
                "latency_ms": round(latency_ms, 3),
                "error": str(exc),
                "probe_type": "TCP",
            }


class DNSProber:
    def __init__(self, timeout: float = 5.0):
        self._timeout = timeout

    async def probe(self, target: str) -> dict:
        loop = asyncio.get_event_loop()
        start = time.monotonic()
        try:
            addr_info = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    socket.getaddrinfo,
                    target,
                    None,
                    socket.AF_UNSPEC,
                    socket.SOCK_STREAM,
                ),
                timeout=self._timeout,
            )
            latency_ms = (time.monotonic() - start) * 1000
            addresses = list({info[4][0] for info in addr_info})
            families = list({("IPv4" if info[0] == socket.AF_INET else "IPv6") for info in addr_info})
            return {
                "target": target,
                "success": True,
                "latency_ms": round(latency_ms, 3),
                "addresses": addresses,
                "address_families": families,
                "record_count": len(addresses),
                "probe_type": "DNS",
            }
        except Exception as exc:
            latency_ms = (time.monotonic() - start) * 1000
            return {
                "target": target,
                "success": False,
                "latency_ms": round(latency_ms, 3),
                "error": str(exc),
                "addresses": [],
                "probe_type": "DNS",
            }


class ProbeScheduler:
    def __init__(self, db: AsyncSession):
        self._db = db
        self._tasks: dict[str, asyncio.Task] = {}
        self._running = False
        self._ping_prober = PingProber()
        self._http_prober = HTTPProber()
        self._tcp_prober = TCPProber()
        self._dns_prober = DNSProber()

    async def start(self) -> None:
        self._running = True
        self._tasks["probe_loop"] = asyncio.create_task(self._probe_loop())

    async def stop(self) -> None:
        self._running = False
        for task in self._tasks.values():
            task.cancel()
        for task in self._tasks.values():
            try:
                await task
            except asyncio.CancelledError:
                pass
        self._tasks.clear()

    async def _probe_loop(self) -> None:
        while self._running:
            try:
                await self._run_probes()
            except Exception:
                pass
            await asyncio.sleep(60)

    async def _run_probes(self) -> None:
        stmt = select(Host).where(Host.status != "down")
        result = await self._db.execute(stmt)
        hosts = result.scalars().all()

        for host in hosts:
            ping_result = await self._ping_prober.probe(host.ip_address)
            await self._save_probe_result(host.id, ProbeType.PING, host.ip_address, ping_result)

            http_ports = await self._get_host_ports(host.id, [80, 443, 8080, 8443])
            for port_num in http_ports:
                use_ssl = port_num in (443, 8443)
                http_result = await self._http_prober.probe(host.ip_address, port_num, use_ssl=use_ssl)
                await self._save_probe_result(host.id, ProbeType.HTTP, host.ip_address, http_result)

            dns_result = await self._dns_prober.probe(host.hostname or host.ip_address)
            await self._save_probe_result(host.id, ProbeType.DNS, host.hostname or host.ip_address, dns_result)

    async def _get_host_ports(self, host_id: int, port_filter: list[int]) -> list[int]:
        from app.models.host import Port, PortState
        stmt = select(Port.port_number).where(
            Port.host_id == host_id,
            Port.state == PortState.OPEN,
            Port.port_number.in_(port_filter),
        )
        result = await self._db.execute(stmt)
        return [row[0] for row in result.all()]

    async def _save_probe_result(self, host_id: int, probe_type: ProbeType, target: str, data: dict) -> None:
        probe_result = ProbeResult(
            host_id=host_id,
            probe_type=probe_type,
            target=target,
            status_code=data.get("status_code"),
            latency_ms=data.get("latency_ms"),
            response_data={k: v for k, v in data.items() if k not in ("ssl_info",)},
            ssl_info=data.get("ssl_info"),
            error_message=data.get("error"),
        )
        self._db.add(probe_result)
        await self._db.flush()

    async def run_single_probe(self, probe_type: str, target: str, **kwargs: Any) -> dict:
        if probe_type == "PING":
            return await self._ping_prober.probe(target)
        elif probe_type == "HTTP":
            port = kwargs.get("port", 80)
            use_ssl = kwargs.get("use_ssl", False)
            return await self._http_prober.probe(target, port=port, use_ssl=use_ssl)
        elif probe_type == "TCP":
            port = kwargs.get("port", 80)
            return await self._tcp_prober.probe(target, port=port)
        elif probe_type == "DNS":
            return await self._dns_prober.probe(target)
        else:
            return {"error": f"Unknown probe type: {probe_type}"}
