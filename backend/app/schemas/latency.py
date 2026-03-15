from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LatencyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    target: str
    latency_ms: float
    jitter_ms: float | None = None
    packet_loss_pct: float | None = None
    min_latency: float | None = None
    max_latency: float | None = None
    p50: float | None = None
    p95: float | None = None
    p99: float | None = None
    sample_count: int
    window_start: datetime
    window_end: datetime
    created_at: datetime


class LatencyRecordCreate(BaseModel):
    host_id: int
    target: str
    latency_ms: float
    jitter_ms: float | None = None
    packet_loss_pct: float | None = None
    min_latency: float | None = None
    max_latency: float | None = None
    p50: float | None = None
    p95: float | None = None
    p99: float | None = None
    sample_count: int = 1
    window_start: datetime
    window_end: datetime
