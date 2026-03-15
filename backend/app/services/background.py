import asyncio
import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.scanner import SubnetScanner, PortScanner
from app.services.prober import ProbeScheduler
from app.services.latency import LatencyAnalyzer
from app.services.alert_engine import AlertEngine
from app.services.ssl_monitor import SSLMonitorService
from app.services.topology import TopologyDiscovery


logger = logging.getLogger("netprobe.background")


class BackgroundTaskManager:
    def __init__(self, db_factory):
        self._db_factory = db_factory
        self._tasks: dict[str, asyncio.Task] = {}
        self._running = False

    async def start(self) -> None:
        self._running = True
        self._tasks["periodic_scan"] = asyncio.create_task(
            self._run_periodic("periodic_scan", 300, self._periodic_scan)
        )
        self._tasks["periodic_probe"] = asyncio.create_task(
            self._run_periodic("periodic_probe", 60, self._periodic_probe)
        )
        self._tasks["periodic_latency_aggregation"] = asyncio.create_task(
            self._run_periodic("periodic_latency_aggregation", 60, self._periodic_latency_aggregation)
        )
        self._tasks["periodic_alert_check"] = asyncio.create_task(
            self._run_periodic("periodic_alert_check", 30, self._periodic_alert_check)
        )
        self._tasks["periodic_ssl_check"] = asyncio.create_task(
            self._run_periodic("periodic_ssl_check", 3600, self._periodic_ssl_check)
        )
        self._tasks["periodic_topology_update"] = asyncio.create_task(
            self._run_periodic("periodic_topology_update", 600, self._periodic_topology_update)
        )
        logger.info("Background tasks started")

    async def stop(self) -> None:
        self._running = False
        for name, task in self._tasks.items():
            task.cancel()
        for name, task in self._tasks.items():
            try:
                await task
            except asyncio.CancelledError:
                pass
        self._tasks.clear()
        logger.info("Background tasks stopped")

    async def _run_periodic(self, name: str, interval_seconds: int, func) -> None:
        while self._running:
            try:
                async with self._db_factory() as db:
                    await func(db)
                    await db.commit()
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.error("Task %s failed: %s", name, exc)
            await asyncio.sleep(interval_seconds)

    async def _periodic_scan(self, db: AsyncSession) -> None:
        scanner = SubnetScanner(db)
        from app.models.host import Host
        from sqlalchemy import select
        stmt = select(Host)
        result = await db.execute(stmt)
        hosts = result.scalars().all()
        if hosts:
            subnets: set[str] = set()
            for host in hosts:
                octets = host.ip_address.split(".")
                if len(octets) == 4:
                    subnets.add(f"{octets[0]}.{octets[1]}.{octets[2]}.0/24")
            port_scanner = PortScanner(db)
            for subnet in subnets:
                live = await scanner.scan(subnet)
                for h in live:
                    await port_scanner.scan_host(h["ip"])

    async def _periodic_probe(self, db: AsyncSession) -> None:
        scheduler = ProbeScheduler(db)
        await scheduler._run_probes()

    async def _periodic_latency_aggregation(self, db: AsyncSession) -> None:
        analyzer = LatencyAnalyzer(db)
        await analyzer.flush_to_db()

    async def _periodic_alert_check(self, db: AsyncSession) -> None:
        engine = AlertEngine(db)
        await engine.evaluate_rules()
        await engine.check_escalations()

    async def _periodic_ssl_check(self, db: AsyncSession) -> None:
        monitor = SSLMonitorService(db)
        await monitor.check_all_monitored()

    async def _periodic_topology_update(self, db: AsyncSession) -> None:
        discovery = TopologyDiscovery(db)
        await discovery.update_topology()
