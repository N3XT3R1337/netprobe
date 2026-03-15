from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SSLCheckRequest(BaseModel):
    host_id: int
    hostname: str
    port: int = 443


class SSLCertificateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    host_id: int
    hostname: str
    port: int
    issuer: str | None = None
    subject: str | None = None
    serial_number: str | None = None
    not_before: datetime | None = None
    not_after: datetime | None = None
    days_until_expiry: int | None = None
    is_valid: bool
    chain_valid: bool
    error_message: str | None = None
    checked_at: datetime
