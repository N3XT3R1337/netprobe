from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TracerouteRequest(BaseModel):
    host_id: int
    target: str
    max_hops: int = 30
    timeout: int = 5


class TracerouteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    target: str
    hops: list | None = None
    total_hops: int
    completed: bool
    created_at: datetime
