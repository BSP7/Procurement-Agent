import json

from app.agents.reflection.interfaces import IReflectionAgent
from app.agents.reflection.models import ReflectionResult, ReflectionStrategy
from app.agents.reflection.prompts import REFLECTION_PROMPT
from app.llm.gateway import LLMGateway


class ReflectionAgent(IReflectionAgent):
    def __init__(self, llm_gateway: LLMGateway):
        self.llm = llm_gateway

    def analyze_failure(
        self, agent_name: str, error_context: str, last_input: str
    ) -> ReflectionResult:
        prompt = REFLECTION_PROMPT.format(
            agent_name=agent_name, error_context=error_context, last_input=last_input
        )

        response = self.llm.invoke(
            system_prompt=prompt,
            user_prompt="Please provide your reflection analysis in JSON format.",
        )
        content = response["content"]

        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]

        try:
            parsed = json.loads(content.strip())
            strategy_action = (
                parsed.get("strategy", {}).get("action", "ESCALATE_TO_HUMAN")
                if isinstance(parsed.get("strategy"), dict)
                else "ESCALATE_TO_HUMAN"
            )
            return ReflectionResult(
                is_resolved=parsed.get("is_resolved", False),
                diagnosis=parsed.get("diagnosis", ""),
                root_cause=parsed.get("root_cause", ""),
                strategy=ReflectionStrategy(action=strategy_action),
            )
        except Exception:
            return ReflectionResult(
                is_resolved=False,
                diagnosis="Failed to parse reflection JSON from LLM.",
                root_cause=error_context,
                strategy=ReflectionStrategy(action="ESCALATE_TO_HUMAN"),
            )
