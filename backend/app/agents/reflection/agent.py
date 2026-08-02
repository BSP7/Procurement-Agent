import json
from app.agents.reflection.interfaces import IReflectionAgent
from app.agents.reflection.models import ReflectionResult, ReflectionStrategy
from app.agents.reflection.prompts import REFLECTION_PROMPT
from app.infrastructure.llm.gateway import LLMGateway

class ReflectionAgent(IReflectionAgent):
    def __init__(self, llm_gateway: LLMGateway):
        self.llm = llm_gateway

    def analyze_failure(self, agent_name: str, error_context: str, last_input: str) -> ReflectionResult:
        prompt = REFLECTION_PROMPT.format(
            agent_name=agent_name,
            error_context=error_context,
            last_input=last_input
        )
        
        # In a real scenario, this would call the LLM Gateway and parse the JSON output.
        # For determinism in this structural setup, we'll return a mock escalation.
        # response = self.llm.invoke([{"role": "system", "content": prompt}])
        
        return ReflectionResult(
            is_resolved=False,
            diagnosis="Failure detected in standard execution pipeline.",
            root_cause=error_context,
            strategy=ReflectionStrategy(
                action="ESCALATE_TO_HUMAN"
            )
        )
