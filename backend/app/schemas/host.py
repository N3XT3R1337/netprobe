from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.host import HostStatus, PortProtocol, PortState, ServiceType


class HostCreate(BaseModel):
    ip_address: str
    hostname: str | None = None
    mac_address: str | None = None
    os_fingerprint: str | None = None
    status: HostStatus = HostStatus.UNKNOWN


class HostUpdate(BaseModel):
    ip_address: str | None = None
    hostname: str | None = None
    mac_address: str | None = None
    os_fingerprint: str | None = None
    status: HostStatus | None = None


class PortResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    port_number: int
    protocol: PortProtocol
    state: PortState
    service_name: str | None = None
    service_version: str | None = None
    banner: str | None = None
    last_checked: datetime


class HostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ip_address: str
    hostname: str | None = None
    mac_address: str | None = None
    os_fingerprint: str | None = None
    status: HostStatus
    first_seen: datetime
    last_seen: datetime
    created_at: datetime
    updated_at: datetime
    ports: list[PortResponse] = []


class PortCreate(BaseModel):
    host_id: int
    port_number: int
    protocol: PortProtocol = PortProtocol.TCP
    state: PortState = PortState.OPEN
    service_name: str | None = None
    service_version: str | None = None
    banner: str | None = None


class PortUpdate(BaseModel):
    port_number: int | None = None
    protocol: PortProtocol | None = None
    state: PortState | None = None
    service_name: str | None = None
    service_version: str | None = None
    banner: str | None = None


class ServiceFingerprintCreate(BaseModel):
    host_id: int
    port_id: int
    service_type: ServiceType
    fingerprint_data: dict | None = None


class ServiceFingerprintUpdate(BaseModel):
    service_type: ServiceType | None = None
    fingerprint_data: dict | None = None


class ServiceFingerprintResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    port_id: int
    service_type: ServiceType
    fingerprint_data: dict | None = None
    detected_at: datetime
