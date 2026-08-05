from typing import Any

from app.infrastructure.events.bus import EventBus
from app.infrastructure.providers.notification import NotificationProvider
from app.utils.logger import logger


class NotificationService:
    def __init__(self, event_bus: EventBus, provider: NotificationProvider):
        self.event_bus = event_bus
        self.provider = provider

        # Subscribe to critical alerts
        self.event_bus.subscribe("policy_violation", self._handle_policy_violation)
        self.event_bus.subscribe("workflow_failed", self._handle_workflow_failed)
        self.event_bus.subscribe("approval_required", self._handle_approval_required)
        self.event_bus.subscribe("cost_threshold_exceeded", self._handle_cost_exceeded)
        self.event_bus.subscribe("sla_breached", self._handle_sla_breach)
        self.event_bus.subscribe("compliance_failed", self._handle_compliance_failed)
        self.event_bus.subscribe("escalation_triggered", self._handle_escalation)

    def _handle_policy_violation(self, payload: dict[str, Any]):
        workflow_id = payload.get("workflow_id")
        self.provider.send(
            recipient="admin@enterprise.local",
            subject=f"Policy Violation in Workflow {workflow_id}",
            message=str(payload),
        )
        logger.info(
            f"NotificationService: Sent policy violation for workflow {workflow_id}"
        )

    def _handle_workflow_failed(self, payload: dict[str, Any]):
        workflow_id = payload.get("workflow_id")
        self.provider.send(
            recipient="support@enterprise.local",
            subject=f"Workflow Failed: {workflow_id}",
            message=str(payload),
        )
        logger.info(
            f"NotificationService: Sent failure alert for workflow {workflow_id}"
        )

    def _handle_approval_required(self, payload: dict[str, Any]):
        workflow_id = payload.get("workflow_id")
        self.provider.send(
            recipient="approver@enterprise.local",
            subject=f"Approval Required: {workflow_id}",
            message=str(payload),
        )
        logger.info(
            f"NotificationService: Sent approval request for workflow {workflow_id}"
        )

    def _handle_cost_exceeded(self, payload: dict[str, Any]):
        self.provider.send(
            recipient="finance@enterprise.local",
            subject="Cost Threshold Exceeded",
            message=str(payload),
        )
        logger.info("NotificationService: Sent cost threshold alert")

    def _handle_sla_breach(self, payload: dict[str, Any]):
        self.provider.send(
            recipient="escalation@enterprise.local",
            subject=f"SLA Breached: {payload.get('workflow_id')}",
            message=str(payload),
        )
        logger.warning(
            f"NotificationService: Sent SLA breach alert for {payload.get('workflow_id')}"
        )

    def _handle_compliance_failed(self, payload: dict[str, Any]):
        self.provider.send(
            recipient="compliance@enterprise.local",
            subject=f"Compliance Failure: {payload.get('workflow_id')}",
            message=str(payload),
        )
        logger.error(
            f"NotificationService: Sent compliance failure alert for {payload.get('workflow_id')}"
        )

    def _handle_escalation(self, payload: dict[str, Any]):
        self.provider.send(
            recipient="executive@enterprise.local",
            subject=f"Escalation: {payload.get('workflow_id')}",
            message=str(payload),
        )
        logger.info(
            f"NotificationService: Sent escalation alert for {payload.get('workflow_id')}"
        )
