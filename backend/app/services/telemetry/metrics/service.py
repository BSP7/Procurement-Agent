from typing import Any

from app.infrastructure.events.bus import EventBus
from app.utils.logger import logger


class MetricsService:
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.event_bus.subscribe("workflow_completed", self._handle_workflow_completed)
        self.event_bus.subscribe("workflow_failed", self._handle_workflow_failed)

    def _handle_workflow_completed(self, payload: dict[str, Any]):
        workflow_id = payload.get("workflow_id")
        duration = payload.get("duration")
        logger.info(
            f"Metrics: Workflow {workflow_id} completed successfully in {duration}s"
        )
        # In the future, persist to a metrics time-series DB table

    def _handle_workflow_failed(self, payload: dict[str, Any]):
        workflow_id = payload.get("workflow_id")
        reason = payload.get("reason", "unknown")
        logger.info(f"Metrics: Workflow {workflow_id} failed. Reason: {reason}")
        # In the future, persist to a metrics time-series DB table
