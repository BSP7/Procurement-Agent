import json
from typing import Any

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry


class VendorAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Vendor", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        requirement = state.get("requirement", {})
        system_prompt = prompt_registry.get_prompt(
            "vendor_agent",
            vendors="Mock DB Results",
            requirement=json.dumps(requirement),
        )
        user_prompt = """
        Output a JSON object with ranked vendors:
        {
            "ranked_vendors": [{"id": 1, "name": "TechCorp", "score": 95}],
            "reasoning": "TechCorp has best ratings",
            "confidence": 0.92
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
            ven_output = json.loads(content)
        except Exception:
            ven_output = {
                "ranked_vendors": [{"id": 1, "name": "MockVendor", "score": 80}],
                "reasoning": "Fallback reasoning",
                "confidence": 0.5,
            }

        state["vendor_shortlist"] = ven_output.get("ranked_vendors", [])
        return state
