from typing import List, Optional
from app.services.audit.models import AuditEvent

class AuditRepository:
    def __init__(self, db_session):
        self.db = db_session
        self._store = [] # Mock in-memory for prototype

    def save(self, event: AuditEvent):
        # Immutable append
        self._store.append(event)

    def get_by_workflow(self, workflow_id: str) -> List[AuditEvent]:
        return [e for e in self._store if e.workflow_id == workflow_id]
