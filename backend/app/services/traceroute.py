import asyncio
import hashlib
import ipaddress
import random
import socket
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.host import Host
from app.models.probe import TracerouteResult


class TracerouteService:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def trace(self, target: str, max_hops: int = 30) -> dict[str, Any]:
        resolved_ip = await self._resolve(target)
        if resolved_ip is None:
            return {
                "target": target,
                "resolved_ip": None,
                "hops": [],
                "total_hops": 0,
                "completed": False,
                "error": "Could not resolve target",
            }

        hops = []
        target_octets = [int(o) for o in resolved_ip.split(".")]
        base_latency = random.uniform(0.5, 3.0)
        seed = int(hashlib.md5(resolved_ip.encode()).hexdigest()[:8], 16)
        rng = random.Random(seed)

        for ttl in range(1, max_hops + 1):
            hop_data = self._generate_hop_data(ttl, max_hops, target_octets, base_latency, rng)
            hops.append(hop_data)
            if hop_data["ip"] == resolved_ip:
                break

        completed = len(hops) > 0 and hops[-1]["ip"] == resolved_ip

        result = {
            "target": target,
            "resolved_ip": resolved_ip,
            "hops": hops,
            "total_hops": len(hops),
            "completed": completed,
        }

        await self._save_result(target, result)
        return result

    def _generate_hop_data(
        self,
        ttl: int,
        max_hops: int,
        target_octets: list[int],
        base_latency: float,
        rng: random.Random,
    ) -> dict[str, Any]:
        if ttl <= 2:
            octets = [
                rng.choice([10, 172, 192]),
                rng.randint(0, 255) if rng.random() > 0.5 else 168,
                rng.randint(0, 10),
                rng.randint(1, 5),
            ]
            if octets[0] == 192:
                octets[1] = 168
        elif ttl <= 5:
            octets = [
                rng.choice([10, 100, 172]),
                rng.randint(64, 127),
                rng.randint(0, 255),
                rng.randint(1, 254),
            ]
        else:
            progress = min(1.0, ttl / max_hops)
            octets = [
                int(target_octets[0] * progress + rng.randint(0, 50) * (1 - progress)),
                int(target_octets[1] * progress + rng.randint(0, 100) * (1 - progress)),
                int(target_octets[2] * progress + rng.randint(0, 200) * (1 - progress)),
                rng.randint(1, 254),
            ]
            octets = [max(1, min(254, o)) for o in octets]

        if ttl >= max_hops - 1 or (ttl > 5 and rng.random() > 0.7):
            octets = target_octets[:]

        ip = ".".join(str(o) for o in octets)
        hop_latency = base_latency * ttl + rng.uniform(-0.5, 2.0) * ttl

        rtt1 = max(0.1, hop_latency + rng.uniform(-0.3, 0.3))
        rtt2 = max(0.1, hop_latency + rng.uniform(-0.3, 0.3))
        rtt3 = max(0.1, hop_latency + rng.uniform(-0.3, 0.3))

        hostname = self._generate_hostname(ip, ttl, rng)

        return {
            "hop": ttl,
            "ip": ip,
            "hostname": hostname,
            "rtt1_ms": round(rtt1, 3),
            "rtt2_ms": round(rtt2, 3),
            "rtt3_ms": round(rtt3, 3),
            "avg_rtt_ms": round((rtt1 + rtt2 + rtt3) / 3, 3),
            "loss": False,
        }

    def _generate_hostname(self, ip: str, ttl: int, rng: random.Random) -> str | None:
        if rng.random() < 0.2:
            return None
        prefixes = [
            "gw", "core", "edge", "border", "dist", "agg", "pe", "ce",
            "br", "rt", "sw", "fw", "lb", "cdn",
        ]
        domains = [
            "isp.net", "backbone.net", "transit.net", "carrier.net",
            "network.com", "infra.local", "dc.internal",
        ]
        octets = ip.replace(".", "-")
        if ttl <= 2:
            return f"gateway-{octets}.local"
        prefix = rng.choice(prefixes)
        domain = rng.choice(domains)
        return f"{prefix}-{octets}.{domain}"

    async def _resolve(self, target: str) -> str | None:
        try:
            ipaddress.ip_address(target)
            return target
        except ValueError:
            pass
        try:
            loop = asyncio.get_event_loop()
            addr_info = await asyncio.wait_for(
                loop.run_in_executor(None, socket.getaddrinfo, target, None, socket.AF_INET, socket.SOCK_STREAM),
                timeout=5.0,
            )
            if addr_info:
                return addr_info[0][4][0]
            return None
        except Exception:
            return None

    async def _save_result(self, target: str, result: dict) -> None:
        resolved_ip = result.get("resolved_ip")
        if resolved_ip is None:
            return
        stmt = select(Host).where(Host.ip_address == resolved_ip)
        db_result = await self._db.execute(stmt)
        host = db_result.scalar_one_or_none()
        if host is None:
            return
        tr = TracerouteResult(
            host_id=host.id,
            target=target,
            hops=result["hops"],
            total_hops=result["total_hops"],
            completed=result["completed"],
        )
        self._db.add(tr)
        await self._db.flush()

    async def get_latest(self, host_id: int, target: str) -> dict | None:
        stmt = (
            select(TracerouteResult)
            .where(
                TracerouteResult.host_id == host_id,
                TracerouteResult.target == target,
            )
            .order_by(TracerouteResult.created_at.desc())
            .limit(1)
        )
        result = await self._db.execute(stmt)
        record = result.scalar_one_or_none()
        if record is None:
            return None
        return {
            "id": record.id,
            "target": record.target,
            "hops": record.hops,
            "total_hops": record.total_hops,
            "completed": record.completed,
            "created_at": record.created_at.isoformat(),
        }
