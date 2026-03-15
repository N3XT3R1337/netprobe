import asyncio
import ipaddress
import socket
import struct
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.host import Host, HostStatus, Port, PortProtocol, PortState, ServiceFingerprint, ServiceType

TOP_PORTS = [
    20, 21, 22, 23, 25, 26, 37, 49, 53, 67, 68, 69, 79, 80, 81, 88,
    110, 111, 113, 119, 123, 135, 137, 138, 139, 143, 161, 162, 175,
    179, 194, 199, 201, 209, 210, 213, 220, 389, 443, 444, 445, 464,
    465, 497, 500, 502, 512, 513, 514, 515, 520, 523, 530, 548, 554,
    587, 593, 623, 626, 631, 636, 639, 646, 691, 860, 873, 902, 989,
    990, 993, 995, 1025, 1026, 1027, 1028, 1029, 1080, 1099, 1194,
    1214, 1241, 1311, 1337, 1433, 1434, 1521, 1589, 1720, 1723, 1741,
    1812, 1813, 1883, 1900, 2000, 2049, 2082, 2083, 2086, 2087, 2096,
    2100, 2181, 2222, 2375, 2376, 2483, 2484, 3000, 3128, 3268, 3269,
    3306, 3389, 3690, 4000, 4333, 4443, 4444, 4567, 4711, 4848, 4949,
    5000, 5001, 5004, 5005, 5050, 5060, 5061, 5222, 5223, 5269, 5280,
    5432, 5555, 5601, 5672, 5683, 5900, 5901, 5938, 5984, 6000, 6001,
    6379, 6443, 6588, 6667, 6668, 6697, 6881, 6882, 7000, 7001, 7070,
    7077, 7474, 7547, 7777, 8000, 8008, 8009, 8042, 8060, 8069, 8080,
    8081, 8088, 8090, 8091, 8139, 8140, 8180, 8181, 8222, 8291, 8333,
    8443, 8500, 8545, 8686, 8787, 8834, 8880, 8888, 8983, 9000, 9001,
    9042, 9043, 9060, 9080, 9090, 9091, 9100, 9160, 9200, 9300, 9418,
    9443, 9500, 9595, 9600, 9870, 9876, 9990, 9999, 10000, 10250,
    10443, 11211, 11300, 12345, 13579, 14147, 15672, 16010, 17000,
    18080, 19150, 20000, 20547, 25565, 27017, 27018, 27019, 28017,
    30000, 32400, 33060, 37215, 44818, 47808, 49152, 50000, 50070,
    51413, 54321, 55442, 55553, 60000, 60010, 61613, 61616,
]


class SubnetScanner:
    def __init__(self, db: AsyncSession, timeout: float = 2.0, concurrency: int = 100):
        self._db = db
        self._timeout = timeout
        self._semaphore = asyncio.Semaphore(concurrency)

    async def scan(self, cidr: str) -> list[dict]:
        network = ipaddress.ip_network(cidr, strict=False)
        tasks = [self._check_host(str(ip)) for ip in network.hosts()]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        live_hosts = []
        for r in results:
            if isinstance(r, dict) and r.get("alive"):
                live_hosts.append(r)
                await self._upsert_host(r)
        return live_hosts

    async def _check_host(self, ip: str) -> dict:
        async with self._semaphore:
            probe_ports = [80, 443, 22, 445, 139]
            for port in probe_ports:
                try:
                    _, writer = await asyncio.wait_for(
                        asyncio.open_connection(ip, port),
                        timeout=self._timeout,
                    )
                    writer.close()
                    await writer.wait_closed()
                    hostname = await self._resolve_hostname(ip)
                    return {"ip": ip, "alive": True, "hostname": hostname}
                except Exception:
                    continue
            return {"ip": ip, "alive": False, "hostname": None}

    async def _resolve_hostname(self, ip: str) -> str | None:
        try:
            loop = asyncio.get_event_loop()
            result = await asyncio.wait_for(
                loop.run_in_executor(None, socket.gethostbyaddr, ip),
                timeout=self._timeout,
            )
            return result[0]
        except Exception:
            return None

    async def _upsert_host(self, host_data: dict) -> Host:
        stmt = select(Host).where(Host.ip_address == host_data["ip"])
        result = await self._db.execute(stmt)
        host = result.scalar_one_or_none()
        now = datetime.utcnow()
        if host is None:
            host = Host(
                ip_address=host_data["ip"],
                hostname=host_data.get("hostname"),
                status=HostStatus.UP,
                first_seen=now,
                last_seen=now,
            )
            self._db.add(host)
        else:
            host.status = HostStatus.UP
            host.last_seen = now
            if host_data.get("hostname"):
                host.hostname = host_data["hostname"]
        await self._db.flush()
        return host


class PortScanner:
    def __init__(self, db: AsyncSession, timeout: float = 2.0, concurrency: int = 200):
        self._db = db
        self._timeout = timeout
        self._semaphore = asyncio.Semaphore(concurrency)

    async def scan_host(self, ip: str, ports: list[int] | None = None) -> list[dict]:
        if ports is None:
            ports = TOP_PORTS
        tasks = [self._check_port(ip, port) for port in ports]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        open_ports = []
        for r in results:
            if isinstance(r, dict) and r["state"] == PortState.OPEN:
                open_ports.append(r)
        await self._save_ports(ip, open_ports)
        return open_ports

    async def _check_port(self, ip: str, port: int) -> dict:
        async with self._semaphore:
            try:
                _, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=self._timeout,
                )
                writer.close()
                await writer.wait_closed()
                return {
                    "ip": ip,
                    "port": port,
                    "state": PortState.OPEN,
                    "protocol": PortProtocol.TCP,
                }
            except asyncio.TimeoutError:
                return {"ip": ip, "port": port, "state": PortState.FILTERED, "protocol": PortProtocol.TCP}
            except ConnectionRefusedError:
                return {"ip": ip, "port": port, "state": PortState.CLOSED, "protocol": PortProtocol.TCP}
            except Exception:
                return {"ip": ip, "port": port, "state": PortState.FILTERED, "protocol": PortProtocol.TCP}

    async def _save_ports(self, ip: str, open_ports: list[dict]) -> None:
        stmt = select(Host).where(Host.ip_address == ip)
        result = await self._db.execute(stmt)
        host = result.scalar_one_or_none()
        if host is None:
            return
        now = datetime.utcnow()
        for port_data in open_ports:
            stmt = select(Port).where(
                Port.host_id == host.id,
                Port.port_number == port_data["port"],
                Port.protocol == port_data["protocol"],
            )
            result = await self._db.execute(stmt)
            existing = result.scalar_one_or_none()
            if existing is None:
                port = Port(
                    host_id=host.id,
                    port_number=port_data["port"],
                    protocol=port_data["protocol"],
                    state=port_data["state"],
                    last_checked=now,
                )
                self._db.add(port)
            else:
                existing.state = port_data["state"]
                existing.last_checked = now
        await self._db.flush()


SERVICE_PORT_MAP = {
    21: ServiceType.FTP,
    22: ServiceType.SSH,
    25: ServiceType.SMTP,
    53: ServiceType.DNS,
    80: ServiceType.HTTP,
    110: ServiceType.HTTP,
    143: ServiceType.HTTP,
    443: ServiceType.HTTP,
    587: ServiceType.SMTP,
    993: ServiceType.HTTP,
    995: ServiceType.HTTP,
    3306: ServiceType.MYSQL,
    5432: ServiceType.HTTP,
    6379: ServiceType.REDIS,
    8080: ServiceType.HTTP,
    8443: ServiceType.HTTP,
}


class ServiceFingerprinter:
    def __init__(self, db: AsyncSession, timeout: float = 5.0):
        self._db = db
        self._timeout = timeout

    async def fingerprint_host(self, ip: str) -> list[dict]:
        stmt = (
            select(Port)
            .join(Host)
            .where(Host.ip_address == ip, Port.state == PortState.OPEN)
        )
        result = await self._db.execute(stmt)
        ports = result.scalars().all()
        results = []
        for port in ports:
            service_type = SERVICE_PORT_MAP.get(port.port_number)
            if service_type is None:
                continue
            fp_data = await self._fingerprint_service(ip, port.port_number, service_type)
            if fp_data:
                await self._save_fingerprint(port, service_type, fp_data)
                results.append(fp_data)
        return results

    async def _fingerprint_service(self, ip: str, port: int, service_type: ServiceType) -> dict | None:
        dispatch = {
            ServiceType.HTTP: self._fingerprint_http,
            ServiceType.SSH: self._fingerprint_ssh,
            ServiceType.FTP: self._fingerprint_ftp,
            ServiceType.SMTP: self._fingerprint_smtp,
            ServiceType.DNS: self._fingerprint_dns,
            ServiceType.MYSQL: self._fingerprint_mysql,
            ServiceType.REDIS: self._fingerprint_redis,
        }
        handler = dispatch.get(service_type)
        if handler is None:
            return None
        try:
            return await handler(ip, port)
        except Exception:
            return None

    async def _fingerprint_http(self, ip: str, port: int) -> dict | None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self._timeout,
            )
            request = f"GET / HTTP/1.1\r\nHost: {ip}\r\nConnection: close\r\n\r\n"
            writer.write(request.encode())
            await writer.drain()
            response = await asyncio.wait_for(reader.read(4096), timeout=self._timeout)
            writer.close()
            await writer.wait_closed()
            decoded = response.decode("utf-8", errors="replace")
            headers = {}
            lines = decoded.split("\r\n")
            status_line = lines[0] if lines else ""
            for line in lines[1:]:
                if ": " in line:
                    key, val = line.split(": ", 1)
                    headers[key.lower()] = val
                elif line == "":
                    break
            return {
                "service": "HTTP",
                "status_line": status_line,
                "server": headers.get("server", ""),
                "content_type": headers.get("content-type", ""),
                "headers": headers,
            }
        except Exception:
            return None

    async def _fingerprint_ssh(self, ip: str, port: int) -> dict | None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self._timeout,
            )
            banner = await asyncio.wait_for(reader.readline(), timeout=self._timeout)
            writer.close()
            await writer.wait_closed()
            decoded = banner.decode("utf-8", errors="replace").strip()
            return {"service": "SSH", "banner": decoded}
        except Exception:
            return None

    async def _fingerprint_ftp(self, ip: str, port: int) -> dict | None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self._timeout,
            )
            banner = await asyncio.wait_for(reader.readline(), timeout=self._timeout)
            writer.close()
            await writer.wait_closed()
            decoded = banner.decode("utf-8", errors="replace").strip()
            return {"service": "FTP", "banner": decoded}
        except Exception:
            return None

    async def _fingerprint_smtp(self, ip: str, port: int) -> dict | None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self._timeout,
            )
            banner = await asyncio.wait_for(reader.readline(), timeout=self._timeout)
            writer.close()
            await writer.wait_closed()
            decoded = banner.decode("utf-8", errors="replace").strip()
            return {"service": "SMTP", "banner": decoded}
        except Exception:
            return None

    async def _fingerprint_dns(self, ip: str, port: int) -> dict | None:
        try:
            loop = asyncio.get_event_loop()
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self._timeout)
            transaction_id = b"\xaa\xbb"
            flags = b"\x01\x00"
            questions = b"\x00\x01"
            answer_rrs = b"\x00\x00"
            authority_rrs = b"\x00\x00"
            additional_rrs = b"\x00\x00"
            qname = b"\x07version\x04bind\x00"
            qtype = b"\x00\x10"
            qclass = b"\x00\x03"
            query = transaction_id + flags + questions + answer_rrs + authority_rrs + additional_rrs + qname + qtype + qclass
            await loop.run_in_executor(None, sock.sendto, query, (ip, port))
            data = await asyncio.wait_for(
                loop.run_in_executor(None, sock.recv, 1024),
                timeout=self._timeout,
            )
            sock.close()
            return {"service": "DNS", "response_length": len(data), "responsive": True}
        except Exception:
            return None

    async def _fingerprint_mysql(self, ip: str, port: int) -> dict | None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self._timeout,
            )
            data = await asyncio.wait_for(reader.read(1024), timeout=self._timeout)
            writer.close()
            await writer.wait_closed()
            if len(data) > 5:
                payload = data[4:]
                if payload[0:1] == b"\x0a":
                    version_end = payload.find(b"\x00", 1)
                    if version_end > 1:
                        version = payload[1:version_end].decode("utf-8", errors="replace")
                        return {"service": "MySQL", "version": version}
            return {"service": "MySQL", "raw_length": len(data)}
        except Exception:
            return None

    async def _fingerprint_redis(self, ip: str, port: int) -> dict | None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self._timeout,
            )
            writer.write(b"*1\r\n$4\r\nPING\r\n")
            await writer.drain()
            response = await asyncio.wait_for(reader.readline(), timeout=self._timeout)
            writer.close()
            await writer.wait_closed()
            decoded = response.decode("utf-8", errors="replace").strip()
            return {"service": "Redis", "response": decoded}
        except Exception:
            return None

    async def _save_fingerprint(self, port: Port, service_type: ServiceType, fp_data: dict) -> None:
        fingerprint = ServiceFingerprint(
            host_id=port.host_id,
            port_id=port.id,
            service_type=service_type,
            fingerprint_data=fp_data,
            detected_at=datetime.utcnow(),
        )
        self._db.add(fingerprint)
        port.service_name = fp_data.get("service", "")
        port.banner = fp_data.get("banner", fp_data.get("server", ""))
        await self._db.flush()
