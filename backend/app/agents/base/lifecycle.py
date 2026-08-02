import uuid
from typing import Any

from app.events.dispatcher import dispatcher
from app.events.models import AgentEvent


class AgentLifecycleMixin:
    name: str

    def emit_event(
        self,
        event_name: str,
        workflow_id: str,
        execution_id: str,
        payload: dict[str, Any] | None = None,
    ):
        event = AgentEvent(
            event_id=str(uuid.uuid4()),
            workflow_id=workflow_id,
            event_name=event_name,
            agent_name=self.name,
            execution_id=execution_id,
            payload=payload or {},
        )
        dispatcher.dispatch(event_name, event)
