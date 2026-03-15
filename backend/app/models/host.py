import enum
from datetime import datetime

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class HostStatus(str, enum.Enum):
    UP = "up"
    DOWN = "down"
    UNKNOWN = "unknown"


class PortProtocol(str, enum.Enum):
    TCP = "tcp"
    UDP = "udp"


class PortState(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"
    FILTERED = "filtered"


class ServiceType(str, enum.Enum):
    HTTP = "HTTP"
    SSH = "SSH"
    FTP = "FTP"
    SMTP = "SMTP"
    DNS = "DNS"
    MYSQL = "MySQL"
    REDIS = "Redis"


class Host(Base):
    __tablename__ = "hosts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ip_address: Mapped[str] = mapped_column(String(45), unique=True, nullable=False, index=True)
    hostname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    mac_address: Mapped[str | None] = mapped_column(String(17), nullable=True)
    os_fingerprint: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[HostStatus] = mapped_column(Enum(HostStatus), default=HostStatus.UNKNOWN, nullable=False)
    first_seen: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    last_seen: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    ports: Mapped[list["Port"]] = relationship("Port", back_populates="host", cascade="all, delete-orphan")
    fingerprints: Mapped[list["ServiceFingerprint"]] = relationship("ServiceFingerprint", back_populates="host", cascade="all, delete-orphan")
    probe_results: Mapped[list["ProbeResult"]] = relationship("ProbeResult", back_populates="host", cascade="all, delete-orphan")
    latency_records: Mapped[list["LatencyRecord"]] = relationship("LatencyRecord", back_populates="host", cascade="all, delete-orphan")
    traceroute_results: Mapped[list["TracerouteResult"]] = relationship("TracerouteResult", back_populates="host", cascade="all, delete-orphan")
    alerts: Mapped[list["Alert"]] = relationship("Alert", back_populates="host", cascade="all, delete-orphan")
    alert_rules: Mapped[list["AlertRule"]] = relationship("AlertRule", back_populates="host")
    ssl_certificates: Mapped[list["SSLCertificate"]] = relationship("SSLCertificate", back_populates="host", cascade="all, delete-orphan")
    topology_node: Mapped["TopologyNode | None"] = relationship("TopologyNode", back_populates="host", uselist=False)


class Port(Base):
    __tablename__ = "ports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    host_id: Mapped[int] = mapped_column(Integer, ForeignKey("hosts.id", ondelete="CASCADE"), nullable=False, index=True)
    port_number: Mapped[int] = mapped_column(Integer, nullable=False)
    protocol: Mapped[PortProtocol] = mapped_column(Enum(PortProtocol), default=PortProtocol.TCP, nullable=False)
    state: Mapped[PortState] = mapped_column(Enum(PortState), default=PortState.OPEN, nullable=False)
    service_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    service_version: Mapped[str | None] = mapped_column(String(255), nullable=True)
    banner: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    last_checked: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    host: Mapped["Host"] = relationship("Host", back_populates="ports")
    fingerprints: Mapped[list["ServiceFingerprint"]] = relationship("ServiceFingerprint", back_populates="port", cascade="all, delete-orphan")


class ServiceFingerprint(Base):
    __tablename__ = "service_fingerprints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    host_id: Mapped[int] = mapped_column(Integer, ForeignKey("hosts.id", ondelete="CASCADE"), nullable=False, index=True)
    port_id: Mapped[int] = mapped_column(Integer, ForeignKey("ports.id", ondelete="CASCADE"), nullable=False, index=True)
    service_type: Mapped[ServiceType] = mapped_column(Enum(ServiceType), nullable=False)
    fingerprint_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    host: Mapped["Host"] = relationship("Host", back_populates="fingerprints")
    port: Mapped["Port"] = relationship("Port", back_populates="fingerprints")
