from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.alert import AlertCondition, AlertSeverity, AlertStatus


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rule_id: int
    host_id: int | None = None
    severity: AlertSeverity
    status: AlertStatus
    message: str
    metric_value: float
    triggered_at: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    incident_group_id: str | None = None


class AlertRuleCreate(BaseModel):
    name: str
    description: str | None = None
    metric_type: str
    condition: AlertCondition
    threshold: float
    duration_seconds: int = 0
    host_id: int | None = None
    enabled: bool = True
    notification_channels: list | None = None
    escalation_policy: dict | None = None


class AlertRuleUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    metric_type: str | None = None
    condition: AlertCondition | None = None
    threshold: float | None = None
    duration_seconds: int | None = None
    host_id: int | None = None
    enabled: bool | None = None
    notification_channels: list | None = None
    escalation_policy: dict | None = None


class AlertRuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None
    metric_type: str
    condition: AlertCondition
    threshold: float
    duration_seconds: int
    host_id: int | None = None
    enabled: bool
    notification_channels: list | None = None
    escalation_policy: dict | None = None
    created_at: datetime
    updated_at: datetime


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    group_id: str
    title: str
    severity: AlertSeverity
    status: AlertStatus
    alert_count: int
    started_at: datetime
    resolved_at: datetime | None = None
    created_at: datetime
