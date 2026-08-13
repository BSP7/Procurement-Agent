import json
from typing import Any, List, Optional
from pydantic import BaseModel, Field, ValidationError

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry
from app.utils.exceptions import AgentException


class RequirementItem(BaseModel):
    name: str
    quantity: int
    specifications: dict = Field(default_factory=dict)

class RequirementOutput(BaseModel):
    items: List[RequirementItem]
    category: str
    budget: Optional[float] = None
    currency: Optional[str] = None
    missing_fields: List[str] = Field(default_factory=list)
    confidence: float
    reasoning: str


class RequirementAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Requirement", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        request = state.get("request", "")
        system_prompt = prompt_registry.get_prompt("requirement_agent", request=request)
        user_prompt = """
        Extract the requirements into a JSON object:
        {
            "items": [{"name": "laptop", "quantity": 10, "specifications": {"ram": "16GB"}}],
            "category": "Hardware",
            "budget": 10000.00,
            "currency": "USD",
            "missing_fields": [],
            "confidence": 0.9,
            "reasoning": "Standard hardware request"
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
            req_output = RequirementOutput(**parsed_data)
        except (json.JSONDecodeError, ValidationError) as e:
            raise AgentException("Requirement", f"Failed to parse LLM structured output: {e}")

        state["requirement"] = req_output.model_dump()
        return state
