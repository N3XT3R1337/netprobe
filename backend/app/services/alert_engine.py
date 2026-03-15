import asyncio
import hashlib
import json
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Any

import aiohttp
from sqlalchemy import select, and_, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.host import Host
from app.models.alert import Alert, AlertCondition, AlertRule, AlertSeverity, AlertStatus
from app.models.probe import ProbeResult, LatencyRecord


class WebhookNotifier:
    def __init__(self, timeout: float = 10.0):
        self._timeout = timeout

    async def send(self, url: str, payload: dict) -> dict[str, Any]:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=self._timeout),
                    headers={"Content-Type": "application/json"},
                ) as response:
                    body = await response.text()
                    return {
                        "success": 200 <= response.status < 300,
                        "status_code": response.status,
                        "body": body,
                    }
        except Exception as exc:
            return {"success": False, "error": str(exc)}


class EmailNotifier:
    def __init__(self):
        self._host = settings.smtp_host
        self._port = settings.smtp_port
        self._username = settings.smtp_username
        self._password = settings.smtp_password
        self._from_email = settings.smtp_from_email
        self._use_tls = settings.smtp_use_tls

    async def send(self, to_email: str, subject: str, body: str) -> dict[str, Any]:
        try:
            import aiosmtplib

            message = MIMEMultipart()
            message["From"] = self._from_email
            message["To"] = to_email
            message["Subject"] = subject
            message.attach(MIMEText(body, "html"))

            await aiosmtplib.send(
                message,
                hostname=self._host,
                port=self._port,
                username=self._username if self._username else None,
                password=self._password if self._password else None,
                use_tls=self._use_tls,
                timeout=10,
            )
            return {"success": True, "to": to_email}
        except ImportError:
            return {"success": False, "error": "aiosmtplib not installed"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}


class AlertEngine:
    def __init__(self, db: AsyncSession):
        self._db = db
        self._webhook = WebhookNotifier()
        self._email = EmailNotifier()

    async def evaluate_rules(self) -> list[dict]:
        stmt = select(AlertRule).where(AlertRule.enabled == True)
        result = await self._db.execute(stmt)
        rules = result.scalars().all()

        fired = []
        for rule in rules:
            check_result = await self.check_rule(rule)
            if check_result.get("triggered"):
                fired.append(check_result)
        return fired

    async def check_rule(self, rule: AlertRule) -> dict[str, Any]:
        metric_value = await self._get_metric_value(rule)
        if metric_value is None:
            return {"rule_id": rule.id, "triggered": False, "reason": "no_data"}

        triggered = self._evaluate_condition(rule.condition, metric_value, rule.threshold)

        if not triggered:
            return {"rule_id": rule.id, "triggered": False, "metric_value": metric_value}

        if await self._is_in_cooldown(rule):
            return {"rule_id": rule.id, "triggered": True, "metric_value": metric_value, "suppressed": True}

        alert_data = await self.fire_alert(rule, metric_value)
        return {
            "rule_id": rule.id,
            "triggered": True,
            "metric_value": metric_value,
            "alert_id": alert_data.get("alert_id"),
            "suppressed": False,
        }

    def _evaluate_condition(self, condition: AlertCondition, value: float, threshold: float) -> bool:
        if condition == AlertCondition.GT:
            return value > threshold
        elif condition == AlertCondition.LT:
            return value < threshold
        elif condition == AlertCondition.EQ:
            return abs(value - threshold) < 0.001
        elif condition == AlertCondition.GTE:
            return value >= threshold
        elif condition == AlertCondition.LTE:
            return value <= threshold
        return False

    async def _get_metric_value(self, rule: AlertRule) -> float | None:
        metric_type = rule.metric_type

        if metric_type == "latency":
            return await self._get_latency_metric(rule.host_id)
        elif metric_type == "packet_loss":
            return await self._get_packet_loss_metric(rule.host_id)
        elif metric_type == "http_status":
            return await self._get_http_status_metric(rule.host_id)
        elif metric_type == "ssl_expiry":
            return await self._get_ssl_expiry_metric(rule.host_id)
        elif metric_type == "host_status":
            return await self._get_host_status_metric(rule.host_id)
        return None

    async def _get_latency_metric(self, host_id: int | None) -> float | None:
        if host_id is None:
            return None
        stmt = (
            select(LatencyRecord.latency_ms)
            .where(LatencyRecord.host_id == host_id)
            .order_by(LatencyRecord.created_at.desc())
            .limit(1)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()
        return row

    async def _get_packet_loss_metric(self, host_id: int | None) -> float | None:
        if host_id is None:
            return None
        stmt = (
            select(LatencyRecord.packet_loss_pct)
            .where(LatencyRecord.host_id == host_id)
            .order_by(LatencyRecord.created_at.desc())
            .limit(1)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def _get_http_status_metric(self, host_id: int | None) -> float | None:
        if host_id is None:
            return None
        from app.models.probe import ProbeType
        stmt = (
            select(ProbeResult.status_code)
            .where(
                and_(
                    ProbeResult.host_id == host_id,
                    ProbeResult.probe_type == ProbeType.HTTP,
                )
            )
            .order_by(ProbeResult.created_at.desc())
            .limit(1)
        )
        result = await self._db.execute(stmt)
        val = result.scalar_one_or_none()
        return float(val) if val is not None else None

    async def _get_ssl_expiry_metric(self, host_id: int | None) -> float | None:
        if host_id is None:
            return None
        from app.models.alert import SSLCertificate
        stmt = (
            select(SSLCertificate.days_until_expiry)
            .where(SSLCertificate.host_id == host_id)
            .order_by(SSLCertificate.last_checked.desc())
            .limit(1)
        )
        result = await self._db.execute(stmt)
        val = result.scalar_one_or_none()
        return float(val) if val is not None else None

    async def _get_host_status_metric(self, host_id: int | None) -> float | None:
        if host_id is None:
            return None
        from app.models.host import HostStatus
        stmt = select(Host.status).where(Host.id == host_id)
        result = await self._db.execute(stmt)
        status = result.scalar_one_or_none()
        if status is None:
            return None
        if status == HostStatus.UP:
            return 1.0
        elif status == HostStatus.DOWN:
            return 0.0
        return -1.0

    async def _is_in_cooldown(self, rule: AlertRule) -> bool:
        cooldown_start = datetime.utcnow() - timedelta(minutes=rule.duration_seconds // 60 if rule.duration_seconds > 0 else 5)
        stmt = (
            select(Alert)
            .where(
                and_(
                    Alert.rule_id == rule.id,
                    Alert.triggered_at >= cooldown_start,
                )
            )
            .limit(1)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def fire_alert(self, rule: AlertRule, metric_value: float) -> dict[str, Any]:
        now = datetime.utcnow()
        incident_group_id = self._compute_incident_group(rule.host_id, rule.id, now)

        message = (
            f"Alert: {rule.name} - {rule.metric_type} is {metric_value} "
            f"(condition: {rule.condition.value} {rule.threshold})"
        )

        alert = Alert(
            rule_id=rule.id,
            host_id=rule.host_id,
            severity=rule.alerts[0].severity if rule.alerts else AlertSeverity.WARNING,
            status=AlertStatus.FIRING,
            message=message,
            metric_value=metric_value,
            incident_group_id=incident_group_id,
        )
        alert.severity = self._determine_severity(rule, metric_value)

        self._db.add(alert)
        await self._db.flush()

        channels = rule.notification_channels or []
        await self.send_notification(alert, rule, channels)

        return {
            "alert_id": alert.id,
            "incident_group_id": incident_group_id,
            "message": message,
        }

    def _determine_severity(self, rule: AlertRule, metric_value: float) -> AlertSeverity:
        ratio = abs(metric_value / rule.threshold) if rule.threshold != 0 else 1.0
        if ratio >= 2.0:
            return AlertSeverity.CRITICAL
        elif ratio >= 1.5:
            return AlertSeverity.WARNING
        return AlertSeverity.INFO

    def _compute_incident_group(self, host_id: int | None, rule_id: int, now: datetime) -> str:
        window = now.replace(minute=(now.minute // 5) * 5, second=0, microsecond=0)
        raw = f"{host_id}:{rule_id}:{window.isoformat()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    async def resolve_alert(self, alert_id: int) -> dict[str, Any]:
        stmt = select(Alert).where(Alert.id == alert_id)
        result = await self._db.execute(stmt)
        alert = result.scalar_one_or_none()
        if alert is None:
            return {"success": False, "error": "Alert not found"}
        alert.status = AlertStatus.RESOLVED
        alert.resolved_at = datetime.utcnow()
        await self._db.flush()
        return {"success": True, "alert_id": alert_id, "status": "resolved"}

    async def acknowledge_alert(self, alert_id: int) -> dict[str, Any]:
        stmt = select(Alert).where(Alert.id == alert_id)
        result = await self._db.execute(stmt)
        alert = result.scalar_one_or_none()
        if alert is None:
            return {"success": False, "error": "Alert not found"}
        alert.status = AlertStatus.ACKNOWLEDGED
        alert.acknowledged_at = datetime.utcnow()
        await self._db.flush()
        return {"success": True, "alert_id": alert_id, "status": "acknowledged"}

    async def send_notification(self, alert: Alert, rule: AlertRule, channels: list) -> list[dict]:
        results = []
        payload = {
            "alert_id": alert.id,
            "rule_name": rule.name,
            "severity": alert.severity.value,
            "message": alert.message,
            "metric_value": alert.metric_value,
            "host_id": alert.host_id,
            "triggered_at": alert.triggered_at.isoformat() if alert.triggered_at else None,
        }

        for channel in channels:
            if isinstance(channel, dict):
                ch_type = channel.get("type", "")
                ch_target = channel.get("target", "")
            elif isinstance(channel, str):
                ch_type = channel
                ch_target = ""
            else:
                continue

            if ch_type == "webhook":
                url = ch_target or settings.alert_webhook_url
                if url:
                    result = await self._webhook.send(url, payload)
                    results.append({"channel": "webhook", **result})

            elif ch_type == "email":
                to_email = ch_target
                if to_email:
                    subject = f"[{alert.severity.value}] {rule.name}"
                    body = self._format_email_body(alert, rule)
                    result = await self._email.send(to_email, subject, body)
                    results.append({"channel": "email", **result})

        if not channels:
            if settings.alert_webhook_url:
                result = await self._webhook.send(settings.alert_webhook_url, payload)
                results.append({"channel": "webhook", **result})

        return results

    def _format_email_body(self, alert: Alert, rule: AlertRule) -> str:
        return (
            f"<html><body>"
            f"<h2>Alert: {rule.name}</h2>"
            f"<p><strong>Severity:</strong> {alert.severity.value}</p>"
            f"<p><strong>Message:</strong> {alert.message}</p>"
            f"<p><strong>Metric Value:</strong> {alert.metric_value}</p>"
            f"<p><strong>Host ID:</strong> {alert.host_id}</p>"
            f"<p><strong>Triggered At:</strong> {alert.triggered_at}</p>"
            f"<p><strong>Rule:</strong> {rule.metric_type} {rule.condition.value} {rule.threshold}</p>"
            f"</body></html>"
        )

    async def escalate(self, alert: Alert) -> dict[str, Any]:
        rule = await self._db.get(AlertRule, alert.rule_id)
        if rule is None:
            return {"escalated": False, "error": "Rule not found"}

        policy = rule.escalation_policy or {}
        escalation_minutes = policy.get("after_minutes", 30)

        if alert.triggered_at is None:
            return {"escalated": False, "reason": "no_trigger_time"}

        elapsed = (datetime.utcnow() - alert.triggered_at).total_seconds() / 60
        if elapsed < escalation_minutes:
            return {"escalated": False, "reason": "not_due", "minutes_remaining": round(escalation_minutes - elapsed, 1)}

        if alert.status != AlertStatus.FIRING:
            return {"escalated": False, "reason": "not_firing"}

        escalation_channels = policy.get("channels", [])
        if escalation_channels:
            await self.send_notification(alert, rule, escalation_channels)

        stmt = update(Alert).where(Alert.id == alert.id).values(
            severity=AlertSeverity.CRITICAL
        )
        await self._db.execute(stmt)
        await self._db.flush()

        return {"escalated": True, "alert_id": alert.id, "new_severity": "CRITICAL"}

    async def group_incidents(self) -> list[dict]:
        stmt = (
            select(Alert.incident_group_id, Alert.host_id, Alert.rule_id)
            .where(Alert.status == AlertStatus.FIRING)
            .distinct()
        )
        result = await self._db.execute(stmt)
        groups_raw = result.all()

        incidents = []
        for group_id, host_id, rule_id in groups_raw:
            if group_id is None:
                continue
            alert_stmt = (
                select(Alert)
                .where(Alert.incident_group_id == group_id)
                .order_by(Alert.triggered_at)
            )
            alert_result = await self._db.execute(alert_stmt)
            group_alerts = alert_result.scalars().all()
            incidents.append({
                "incident_group_id": group_id,
                "host_id": host_id,
                "rule_id": rule_id,
                "alert_count": len(group_alerts),
                "first_triggered": group_alerts[0].triggered_at.isoformat() if group_alerts else None,
                "last_triggered": group_alerts[-1].triggered_at.isoformat() if group_alerts else None,
                "alert_ids": [a.id for a in group_alerts],
            })
        return incidents

    async def check_escalations(self) -> list[dict]:
        stmt = select(Alert).where(Alert.status == AlertStatus.FIRING)
        result = await self._db.execute(stmt)
        firing_alerts = result.scalars().all()

        escalated = []
        for alert in firing_alerts:
            esc_result = await self.escalate(alert)
            if esc_result.get("escalated"):
                escalated.append(esc_result)
        return escalated
