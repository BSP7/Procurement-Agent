import uuid
from abc import ABC, abstractmethod
from typing import Any

from app.core.constants import EventName
from app.llm.gateway import LLMGateway
from app.services.intelligence.context.injector import (
    ContextInjector,
    PromptBudgetManager,
)
from app.services.intelligence.context.models import IntelligenceContext
from app.utils.logger import logger

from .execution import AgentExecutionMixin
from .lifecycle import AgentLifecycleMixin
from .validation import AgentValidationMixin


class BaseAgent(ABC, AgentLifecycleMixin, AgentValidationMixin, AgentExecutionMixin):
    def __init__(
        self, name: str, llm_gateway: LLMGateway, tools: list[Any] | None = None
    ):
        self.name = name
        self.llm_gateway = llm_gateway
        self.tools = tools or []
        self.context_injector = ContextInjector(PromptBudgetManager())

    def get_system_prompt(self) -> str:
        """Override this to provide agent-specific instructions."""
        return f"You are {self.name}, a helpful AI agent."

    def execute(
        self, state: dict[str, Any], context: IntelligenceContext | None = None
    ) -> dict[str, Any]:
        execution_id = str(uuid.uuid4())
        logger.info(
            f"Agent {self.name} started execution",
            extra={"agent_name": self.name, "execution_id": execution_id},
        )
        self.emit_event(
            EventName.AGENT_STARTED, state.get("workflow_id", "unknown"), execution_id
        )

        system_prompt = self.get_system_prompt()
        if context:
            system_prompt = self.context_injector.inject_context(system_prompt, context)

        try:
            self.validate_input(state)
            new_state = self._run(state)
            self.validate_output(new_state)

            self.emit_event(
                EventName.AGENT_COMPLETED,
                state.get("workflow_id", "unknown"),
                execution_id,
            )
            logger.info(
                f"Agent {self.name} completed successfully",
                extra={"agent_name": self.name, "execution_id": execution_id},
            )
            return new_state
        except Exception as e:
            self.emit_event(
                EventName.AGENT_FAILED,
                state.get("workflow_id", "unknown"),
                execution_id,
                {"error": str(e)},
            )
            logger.error(
                f"Agent {self.name} failed: {e}",
                extra={"agent_name": self.name, "execution_id": execution_id},
            )

            try:
                from app.agents.reflection.agent import ReflectionAgent

                reflection_agent = ReflectionAgent(self.llm_gateway)
                last_input = str(state.get("request", "unknown"))
                reflection_result = reflection_agent.analyze_failure(
                    self.name, str(e), last_input
                )
                logger.info(
                    f"Reflection analysis complete for {self.name}",
                    extra={
                        "diagnosis": reflection_result.diagnosis,
                        "strategy": reflection_result.strategy.action,
                    },
                )
                self.emit_event(
                    "REFLECTION_ANALYSIS",
                    state.get("workflow_id", "unknown"),
                    execution_id,
                    {
                        "diagnosis": reflection_result.diagnosis,
                        "strategy": reflection_result.strategy.action,
                    },
                )
            except Exception as ref_e:
                logger.error(f"Failed to run reflection analysis: {ref_e}")

            raise

    @abstractmethod
    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        pass
