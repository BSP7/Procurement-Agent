from typing import Any

from app.infrastructure.events.bus import EventBus
from app.utils.logger import logger


class CostManager:
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.daily_limit_cents = 5000  # $50.00 equivalent
        self.current_daily_spend = 0

        self.event_bus.subscribe("llm_called", self._handle_llm_called)

    def _handle_llm_called(self, payload: dict[str, Any]):
        workflow_id = payload.get("workflow_id")
        prompt_tokens = payload.get("prompt_tokens", 0)
        completion_tokens = payload.get("completion_tokens", 0)
        cost_cents = payload.get("cost_cents", 0)

        self.current_daily_spend += cost_cents

        logger.info(
            f"CostManager: Workflow {workflow_id} consumed {prompt_tokens + completion_tokens} "
            f"total tokens (${cost_cents / 100:.2f})"
        )

        if self.current_daily_spend >= self.daily_limit_cents:
            self.event_bus.publish(
                "cost_threshold_exceeded",
                {
                    "limit": self.daily_limit_cents,
                    "current_spend": self.current_daily_spend,
                    "workflow_id": workflow_id,
                },
            )
