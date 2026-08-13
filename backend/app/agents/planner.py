import json
from typing import Any, List, Optional
from pydantic import BaseModel, Field, ValidationError

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry
from app.utils.exceptions import AgentException


class RoutingFlags(BaseModel):
    requires_vendor_search: bool = Field(default=True)
    requires_negotiation: bool = Field(default=True)
    requires_purchase_order: bool = Field(default=True)

class PlannerOutput(BaseModel):
    workflow_template: str = Field(..., description="The name of the template")
    execution_plan: List[str] = Field(..., description="List of agents to execute in order")
    routing_flags: RoutingFlags
    reasoning: str = Field(..., description="Explain why these steps are chosen")
    confidence: float = Field(..., description="Confidence score from 0.0 to 1.0")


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

        content = response["content"]
        
        # Clean up markdown formatting if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        try:
            parsed_data = json.loads(content)
            planner_output = PlannerOutput(**parsed_data)
        except (json.JSONDecodeError, ValidationError) as e:
            raise AgentException("Planner", f"Failed to parse LLM structured output: {e}")

        state["planner_output"] = planner_output.model_dump()
        state["execution_plan"] = planner_output.execution_plan
        return state
