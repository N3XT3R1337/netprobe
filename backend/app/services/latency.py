import math
import statistics
import time
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.probe import LatencyRecord


class LatencyAnalyzer:
    def __init__(self, db: AsyncSession, buffer_size: int = 1000):
        self._db = db
        self._buffer_size = buffer_size
        self._samples: dict[str, list[dict]] = defaultdict(list)
        self._failed_samples: dict[str, int] = defaultdict(int)
        self._total_samples: dict[str, int] = defaultdict(int)

    def _key(self, host_id: int, target: str) -> str:
        return f"{host_id}:{target}"

    def record_sample(self, host_id: int, target: str, latency_ms: float | None) -> None:
        key = self._key(host_id, target)
        self._total_samples[key] += 1
        if latency_ms is None:
            self._failed_samples[key] += 1
            return
        self._samples[key].append({
            "latency_ms": latency_ms,
            "timestamp": time.monotonic(),
            "recorded_at": datetime.utcnow(),
        })
        if len(self._samples[key]) > self._buffer_size:
            self._samples[key] = self._samples[key][-self._buffer_size:]

    def aggregate_window(self, host_id: int, target: str, window_minutes: int = 1) -> dict[str, Any]:
        key = self._key(host_id, target)
        samples = self._samples.get(key, [])
        cutoff = time.monotonic() - (window_minutes * 60)
        window_samples = [s for s in samples if s["timestamp"] >= cutoff]

        if not window_samples:
            return {
                "host_id": host_id,
                "target": target,
                "sample_count": 0,
                "min": None,
                "max": None,
                "avg": None,
                "p50": None,
                "p95": None,
                "p99": None,
                "jitter": None,
                "packet_loss_pct": self._compute_packet_loss(key),
            }

        values = sorted([s["latency_ms"] for s in window_samples])
        n = len(values)

        avg = statistics.mean(values)
        min_val = values[0]
        max_val = values[-1]
        p50 = self._percentile(values, 50)
        p95 = self._percentile(values, 95)
        p99 = self._percentile(values, 99)

        jitter = 0.0
        if n >= 2:
            diffs = [abs(values[i] - values[i - 1]) for i in range(1, n)]
            jitter = statistics.mean(diffs)

        return {
            "host_id": host_id,
            "target": target,
            "sample_count": n,
            "min": round(min_val, 3),
            "max": round(max_val, 3),
            "avg": round(avg, 3),
            "p50": round(p50, 3),
            "p95": round(p95, 3),
            "p99": round(p99, 3),
            "jitter": round(jitter, 3),
            "packet_loss_pct": self._compute_packet_loss(key),
        }

    def _compute_packet_loss(self, key: str) -> float:
        total = self._total_samples.get(key, 0)
        if total == 0:
            return 0.0
        failed = self._failed_samples.get(key, 0)
        return round((failed / total) * 100, 2)

    def _percentile(self, sorted_values: list[float], pct: float) -> float:
        n = len(sorted_values)
        if n == 0:
            return 0.0
        if n == 1:
            return sorted_values[0]
        rank = (pct / 100) * (n - 1)
        lower = int(math.floor(rank))
        upper = int(math.ceil(rank))
        if lower == upper:
            return sorted_values[lower]
        fraction = rank - lower
        return sorted_values[lower] + fraction * (sorted_values[upper] - sorted_values[lower])

    def detect_anomaly(self, host_id: int, target: str) -> dict[str, Any]:
        key = self._key(host_id, target)
        samples = self._samples.get(key, [])

        if len(samples) < 10:
            return {
                "host_id": host_id,
                "target": target,
                "is_anomaly": False,
                "reason": "insufficient_data",
                "sample_count": len(samples),
            }

        values = [s["latency_ms"] for s in samples]
        recent_values = values[-30:]
        current = values[-1]

        mean = statistics.mean(recent_values)
        if len(recent_values) >= 2:
            stddev = statistics.stdev(recent_values)
        else:
            stddev = 0.0

        upper_bound = mean + 3 * stddev
        lower_bound = max(0, mean - 3 * stddev)
        is_anomaly = current > upper_bound or current < lower_bound

        return {
            "host_id": host_id,
            "target": target,
            "is_anomaly": is_anomaly,
            "current_value": round(current, 3),
            "mean": round(mean, 3),
            "stddev": round(stddev, 3),
            "upper_bound": round(upper_bound, 3),
            "lower_bound": round(lower_bound, 3),
            "z_score": round((current - mean) / stddev, 3) if stddev > 0 else 0.0,
            "sample_count": len(recent_values),
        }

    async def get_trend(self, host_id: int, target: str, hours: int = 24) -> list[dict]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        stmt = (
            select(LatencyRecord)
            .where(
                and_(
                    LatencyRecord.host_id == host_id,
                    LatencyRecord.target == target,
                    LatencyRecord.window_start >= cutoff,
                )
            )
            .order_by(LatencyRecord.window_start)
        )
        result = await self._db.execute(stmt)
        records = result.scalars().all()
        return [
            {
                "window_start": r.window_start.isoformat(),
                "window_end": r.window_end.isoformat(),
                "avg": r.latency_ms,
                "min": r.min_latency,
                "max": r.max_latency,
                "p50": r.p50,
                "p95": r.p95,
                "p99": r.p99,
                "jitter": r.jitter_ms,
                "packet_loss_pct": r.packet_loss_pct,
                "sample_count": r.sample_count,
            }
            for r in records
        ]

    async def flush_to_db(self) -> int:
        flushed = 0
        for key, samples in list(self._samples.items()):
            if not samples:
                continue
            parts = key.split(":", 1)
            host_id = int(parts[0])
            target = parts[1]
            agg = self.aggregate_window(host_id, target, window_minutes=1)
            if agg["sample_count"] == 0:
                continue
            now = datetime.utcnow()
            record = LatencyRecord(
                host_id=host_id,
                target=target,
                latency_ms=agg["avg"],
                jitter_ms=agg["jitter"],
                packet_loss_pct=agg["packet_loss_pct"],
                min_latency=agg["min"],
                max_latency=agg["max"],
                p50=agg["p50"],
                p95=agg["p95"],
                p99=agg["p99"],
                sample_count=agg["sample_count"],
                window_start=now - timedelta(minutes=1),
                window_end=now,
            )
            self._db.add(record)
            flushed += 1
        if flushed > 0:
            await self._db.flush()
        self._samples.clear()
        self._failed_samples.clear()
        self._total_samples.clear()
        return flushed

    async def get_latest_aggregation(self, host_id: int, target: str) -> dict | None:
        stmt = (
            select(LatencyRecord)
            .where(
                and_(
                    LatencyRecord.host_id == host_id,
                    LatencyRecord.target == target,
                )
            )
            .order_by(desc(LatencyRecord.created_at))
            .limit(1)
        )
        result = await self._db.execute(stmt)
        record = result.scalar_one_or_none()
        if record is None:
            return None
        return {
            "avg": record.latency_ms,
            "min": record.min_latency,
            "max": record.max_latency,
            "p50": record.p50,
            "p95": record.p95,
            "p99": record.p99,
            "jitter": record.jitter_ms,
            "packet_loss_pct": record.packet_loss_pct,
            "sample_count": record.sample_count,
            "window_start": record.window_start.isoformat(),
            "window_end": record.window_end.isoformat(),
        }
