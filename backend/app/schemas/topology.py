from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.topology import NodeType, LinkType


class TopologyNodeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    node_type: NodeType
    x_position: float
    y_position: float
    metadata_: dict | None = None
    created_at: datetime
    updated_at: datetime


class TopologyNodeUpdate(BaseModel):
    node_type: NodeType | None = None
    x_position: float | None = None
    y_position: float | None = None
    metadata_: dict | None = None


class TopologyLinkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_node_id: int
    target_node_id: int
    link_type: LinkType
    bandwidth_mbps: float | None = None
    latency_ms: float | None = None
    packet_loss_pct: float | None = None
    metadata_: dict | None = None
    discovered_at: datetime
    updated_at: datetime
