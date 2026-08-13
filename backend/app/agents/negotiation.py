import json
from typing import Any
from pydantic import BaseModel, Field, ValidationError

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry
from app.utils.exceptions import AgentException
from app.infrastructure.factory import InfrastructureFactory

class NegotiationOutput(BaseModel):
    selected_vendor_id: str
    opening_offer: float = Field(default=0.0)
    target_price: float = Field(default=0.0)
    agreed_price: float = Field(default=0.0)
    savings_achieved: float = Field(default=0.0)
    negotiation_notes: str
    strategy: str
    confidence: float

class NegotiationAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Negotiation", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        shortlist = state.get("vendor_shortlist", [])
        vendor = shortlist[0].get("name", "Unknown") if shortlist else "Unknown"
        vendor_id = shortlist[0].get("id", "Unknown") if shortlist else "Unknown"
        requirement = state.get("requirement", {})
        budget = requirement.get("estimated_budget", 0)

        system_prompt = prompt_registry.get_prompt(
            "negotiation_agent", vendor=vendor, history=f"Budget: {budget}"
        )
        user_prompt = f"""
        You are a procurement negotiation AI.
        Based on the vendor and budget information, return a JSON object with your negotiation plan.
        DO NOT return any text other than the JSON object. 
        Example format:
        {{
            "selected_vendor_id": "{vendor_id}",
            "opening_offer": 10000.0,
            "target_price": 12000.0,
            "agreed_price": 11500.0,
            "savings_achieved": 500.0,
            "negotiation_notes": "Vendor agreed to 11500 due to volume.",
            "strategy": "Aggressive volume discount",
            "confidence": 0.85
        }}
        """
        response = self.invoke_llm(
            system_prompt, user_prompt, preferred_model="gpt-4o-mini"
        )

        content = response["content"]
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        else:
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1:
                content = content[start:end+1]

        try:
            parsed_data = json.loads(content)
            neg_output = NegotiationOutput(**parsed_data)
        except (json.JSONDecodeError, ValidationError) as e:
            raise AgentException("Negotiation", f"Failed to parse structured output: {e}")

        # Phase 8: Vendor Communication
        if neg_output.opening_offer > 0:
            notification_provider = InfrastructureFactory.get_notification_provider()
            notification_provider.send(
                recipient="vendor@example.com",
                subject=f"Procurement Negotiation for {vendor}",
                message=f"We are offering {neg_output.opening_offer} for the requested items. Our target price is {neg_output.target_price}."
            )

        state["negotiation_result"] = neg_output.model_dump()
        return state
