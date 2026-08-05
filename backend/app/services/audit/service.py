import uuid
from typing import Any

from app.services.audit.models import AuditEvent
from app.services.audit.repository import AuditRepository
from app.utils.logger import logger


class AuditService:
    def __init__(self, repository: AuditRepository):
        self.repository = repository

    def log_event(
        self, workflow_id: str, actor: str, action: str, payload: dict[str, Any]
    ):
        event = AuditEvent(
            event_id=str(uuid.uuid4()),
            workflow_id=workflow_id,
            actor=actor,
            action=action,
            payload=payload,
        )
        self.repository.save(event)
        logger.info(f"Audit Logged: {actor} performed {action} on {workflow_id}")

    def get_workflow_audit_trail(self, workflow_id: str) -> list[AuditEvent]:
        return self.repository.get_by_workflow(workflow_id)
