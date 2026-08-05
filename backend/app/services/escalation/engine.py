from datetime import UTC, datetime, timedelta

from app.services.escalation.models import DelegationRule, SLAStatus
from app.utils.logger import logger


class DelegationManager:
    def __init__(self):
        self.rules: list[DelegationRule] = []

    def add_rule(self, rule: DelegationRule):
        self.rules.append(rule)

    def get_delegated_approver(self, approver: str) -> str:
        now = datetime.now(UTC)
        for rule in self.rules:
            if (
                rule.original_approver == approver
                and rule.start_date <= now <= rule.end_date
            ):
                logger.info(
                    f"Delegating approval from {approver} to {rule.delegated_approver}"
                )
                return rule.delegated_approver
        return approver


class SLAEngine:
    def __init__(self, event_bus):
        self.event_bus = event_bus
        self.active_slas: list[SLAStatus] = []

    def start_timer(self, workflow_id: str, stage_name: str, timeout_hours: int):
        deadline = datetime.now(UTC) + timedelta(hours=timeout_hours)
        sla = SLAStatus(
            workflow_id=workflow_id, stage_name=stage_name, deadline=deadline
        )
        self.active_slas.append(sla)
        logger.info(
            f"SLA Timer started for workflow {workflow_id}. Deadline: {deadline}"
        )

    def check_slas(self):
        now = datetime.now(UTC)
        for sla in self.active_slas:
            if not sla.is_breached and now > sla.deadline:
                sla.is_breached = True
                logger.warning(
                    f"SLA Breached for workflow {sla.workflow_id} at {sla.stage_name}"
                )
                if self.event_bus:
                    self.event_bus.publish(
                        "sla_breached",
                        {"workflow_id": sla.workflow_id, "stage": sla.stage_name},
                    )


class EscalationEngine:
    def __init__(self, sla_engine: SLAEngine, delegation_manager: DelegationManager):
        self.sla = sla_engine
        self.delegation = delegation_manager

    def handle_breach(self, workflow_id: str):
        # Escalate up the chain based on policies
        logger.error(f"Escalation triggered for {workflow_id} due to SLA breach.")
