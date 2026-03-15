import enum
from datetime import datetime

from sqlalchemy import JSON, Enum, Float, ForeignKey, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class NodeType(str, enum.Enum):
    ROUTER = "ROUTER"
    SWITCH = "SWITCH"
    SERVER = "SERVER"
    ENDPOINT = "ENDPOINT"
    UNKNOWN = "UNKNOWN"


class LinkType(str, enum.Enum):
    PHYSICAL = "PHYSICAL"
    LOGICAL = "LOGICAL"
    VPN = "VPN"


class TopologyNode(Base):
    __tablename__ = "topology_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    host_id: Mapped[int] = mapped_column(Integer, ForeignKey("hosts.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    node_type: Mapped[NodeType] = mapped_column(Enum(NodeType), default=NodeType.UNKNOWN, nullable=False)
    x_position: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    y_position: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    host: Mapped["Host"] = relationship("Host", back_populates="topology_node")
    source_links: Mapped[list["TopologyLink"]] = relationship(
        "TopologyLink",
        foreign_keys="TopologyLink.source_node_id",
        back_populates="source_node",
        cascade="all, delete-orphan",
    )
    target_links: Mapped[list["TopologyLink"]] = relationship(
        "TopologyLink",
        foreign_keys="TopologyLink.target_node_id",
        back_populates="target_node",
        cascade="all, delete-orphan",
    )


class TopologyLink(Base):
    __tablename__ = "topology_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_node_id: Mapped[int] = mapped_column(Integer, ForeignKey("topology_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    target_node_id: Mapped[int] = mapped_column(Integer, ForeignKey("topology_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    link_type: Mapped[LinkType] = mapped_column(Enum(LinkType), default=LinkType.LOGICAL, nullable=False)
    bandwidth_mbps: Mapped[float | None] = mapped_column(Float, nullable=True)
    latency_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    packet_loss_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    discovered_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    source_node: Mapped["TopologyNode"] = relationship("TopologyNode", foreign_keys=[source_node_id], back_populates="source_links")
    target_node: Mapped["TopologyNode"] = relationship("TopologyNode", foreign_keys=[target_node_id], back_populates="target_links")
