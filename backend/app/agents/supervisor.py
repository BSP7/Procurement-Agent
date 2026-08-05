from typing import Any

from app.agents.base.agent import BaseAgent
from app.utils.logger import logger


class SupervisorAgent(BaseAgent):
    def __init__(
        self,
        decision_engine=None,
        reflection_agent=None,
        retry_manager=None,
        snapshot_service=None,
        event_bus=None,
    ):
        # We pass llm_gateway and tools dynamically, but for supervisor, it's pure orchestration
        super().__init__("Supervisor", llm_gateway=None)
        self.decision_engine = decision_engine
        self.reflection_agent = reflection_agent
        self.retry_manager = retry_manager
        self.snapshot_service = snapshot_service
        self.event_bus = event_bus

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        workflow_id = state.get("workflow_id", "unknown")

        # Check if we were just resumed from HITL
        if state.get("workflow_status") == "paused":
            approval_decision = state.get("human_approval_decision")
            if approval_decision == "REJECTED":
                state["workflow_status"] = "failed"
                state["current_agent"] = "end"
                return state
            # If APPROVED, we just resume
            state["workflow_status"] = "in_progress"
            logger.info(
                f"Supervisor: Resuming workflow {workflow_id} after human approval."
            )

        # Evaluate enterprise decision before proceeding
        if self.decision_engine:
            decision = self.decision_engine.evaluate(state)
            if decision.overall_decision == "REJECTED":
                state["workflow_status"] = "failed"
                state["current_agent"] = "end"
                return state

            if (
                decision.overall_decision == "REQUIRES_APPROVAL"
                and state.get("workflow_status") != "paused"
            ):
                logger.info(
                    f"Supervisor: Workflow {workflow_id} requires human approval. Pausing."
                )
                state["workflow_status"] = "paused"

                if self.snapshot_service:
                    self.snapshot_service.save_checkpoint(
                        workflow_id, "before_approval", state
                    )
                if self.event_bus:
                    self.event_bus.publish(
                        "approval_required", {"workflow_id": workflow_id}
                    )

                return state

        # Proceed with execution plan
        execution_plan = state.get("execution_plan", [])
        current_agent = state.get("current_agent")

        if not execution_plan:
            state["workflow_status"] = "completed"
            state["current_agent"] = "end"
            return state

        if current_agent is None or current_agent == "Planner":
            next_agent = execution_plan[0]
        else:
            try:
                idx = execution_plan.index(current_agent)
                if idx + 1 < len(execution_plan):
                    next_agent = execution_plan[idx + 1]
                else:
                    next_agent = "end"
            except ValueError:
                next_agent = "end"

        if next_agent == "end":
            state["workflow_status"] = "completed"
            state["current_agent"] = None
        else:
            state["workflow_status"] = "in_progress"
            state["current_agent"] = next_agent

        # Persist checkpoint before moving on
        if self.snapshot_service and next_agent != "end":
            self.snapshot_service.save_checkpoint(
                workflow_id, f"before_{next_agent}", state
            )

        return state
