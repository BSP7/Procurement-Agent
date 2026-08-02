import json
from typing import Any

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry


class RequirementAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Requirement", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        request = state.get("request", "")
        system_prompt = prompt_registry.get_prompt("requirement_agent", request=request)
        user_prompt = """
        Extract the requirements into a JSON object:
        {
            "items": [{"name": "laptop", "quantity": 10}],
            "category": "Hardware",
            "missing_fields": [],
            "confidence": 0.9,
            "reasoning": "Standard hardware request"
        }
        """
        response = self.invoke_llm(
            system_prompt, user_prompt, preferred_model="gpt-4o-mini"
        )

        try:
            content = response["content"]
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            req_output = json.loads(content)
        except Exception:
            req_output = {
                "items": [{"name": "unknown", "quantity": 1}],
                "category": "General",
                "missing_fields": [],
                "confidence": 0.5,
                "reasoning": "Fallback reasoning",
            }

        state["requirement"] = req_output
        return state
