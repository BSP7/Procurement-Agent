import json
from typing import Any

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry


class PlannerAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Planner", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        request = state.get("request", "")

        system_prompt = prompt_registry.get_prompt("planner_agent", request=request)
        user_prompt = """
        Output a JSON object with this exact structure:
        {
            "workflow_template": "standard_procurement",
            "execution_plan": ["Requirement", "Vendor", "Negotiation", "PurchaseOrder"],
            "routing_flags": {
                "requires_vendor_search": true,
                "requires_negotiation": true,
                "requires_purchase_order": true
            },
            "reasoning": "Explain why these steps are chosen",
            "confidence": 0.95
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

            planner_output = json.loads(content)
        except Exception:
            planner_output = {
                "workflow_template": "standard_procurement",
                "execution_plan": [
                    "Requirement",
                    "Vendor",
                    "Negotiation",
                    "PurchaseOrder",
                ],
                "routing_flags": {
                    "requires_vendor_search": True,
                    "requires_negotiation": True,
                    "requires_purchase_order": True,
                },
                "reasoning": "Fallback reasoning due to parse error",
                "confidence": 0.5,
            }

        state["planner_output"] = planner_output
        state["execution_plan"] = planner_output.get("execution_plan", [])
        return state
