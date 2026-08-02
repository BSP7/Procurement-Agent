import json
from typing import Any

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry


class NegotiationAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Negotiation", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        shortlist = state.get("vendor_shortlist", [])
        vendor = shortlist[0].get("name", "Unknown") if shortlist else "Unknown"
        system_prompt = prompt_registry.get_prompt(
            "negotiation_agent", vendor=vendor, history="None"
        )
        user_prompt = """
        Output JSON object for negotiation:
        {
            "strategy": "Aggressive volume discount",
            "opening_offer": 10000,
            "target_price": 12000,
            "reservation_price": 15000,
            "projected_savings": 3000,
            "confidence": 0.85,
            "reasoning": "High volume justifies discount"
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
            neg_output = json.loads(content)
        except Exception:
            neg_output = {
                "strategy": "Fallback strategy",
                "opening_offer": 0,
                "target_price": 0,
                "reservation_price": 0,
                "projected_savings": 0,
                "confidence": 0.5,
                "reasoning": "Fallback reasoning",
            }

        state["negotiation_result"] = neg_output
        return state
