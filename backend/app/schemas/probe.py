from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.probe import ProbeType


class ProbeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    probe_type: ProbeType
    target: str
    status_code: int | None = None
    latency_ms: float | None = None
    response_data: dict | None = None
    ssl_info: dict | None = None
    error_message: str | None = None
    created_at: datetime


class PingProbeRequest(BaseModel):
    host_id: int
    target: str
    count: int = 4
    timeout: int = 5


class HttpProbeRequest(BaseModel):
    host_id: int
    url: str
    method: str = "GET"
    headers: dict | None = None
    timeout: int = 10


class TcpProbeRequest(BaseModel):
    host_id: int
    host: str
    port: int
    timeout: int = 5


class DnsProbeRequest(BaseModel):
    host_id: int
    hostname: str
    record_type: str = "A"


class BulkProbeRequest(BaseModel):
    probes: list[PingProbeRequest | HttpProbeRequest | TcpProbeRequest | DnsProbeRequest]
