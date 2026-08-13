import json
from typing import Any, List
from pydantic import BaseModel, Field, ValidationError

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry
from app.utils.exceptions import AgentException
from app.infrastructure.factory import InfrastructureFactory
from app.rag.parsers import RAGQuery


class VendorScore(BaseModel):
    id: int = Field(default=0)
    name: str
    url: str = Field(default="")
    score: float
    reasoning: str

class VendorOutput(BaseModel):
    ranked_vendors: List[VendorScore]
    reasoning: str
    confidence: float


class VendorAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("Vendor", llm_gateway=llm_gateway)
        self.search_provider = InfrastructureFactory.get_search_provider()
        self.rag_provider = InfrastructureFactory.get_rag_provider()

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        requirement = state.get("requirement", {})
        
        # 1. Real Web Search for Vendors
        search_query = f"buy {requirement.get('quantity', '')} {requirement.get('category', 'equipment')}"
        if "items" in requirement and requirement["items"]:
            items_str = ", ".join([f"{item['quantity']} {item['name']}" for item in requirement["items"]])
            search_query = f"commercial vendors for {items_str}"

        search_results = self.search_provider.search(search_query, max_results=3)
        formatted_search = "\n".join([f"- {r.title} ({r.url}): {r.content}" for r in search_results])
        if not formatted_search:
            formatted_search = "No vendors found via search."

        # 2. RAG Policy Context
        # We generate a dummy vector for now, since embedding is not fully implemented
        rag_results = self.rag_provider.hybrid_search(
            query=RAGQuery(query=search_query),
            vector=[0.0] * 1536,
            db_adapter=None
        )
        formatted_rag = "\n".join([doc.content for doc in rag_results])
        if not formatted_rag:
            formatted_rag = "No relevant procurement policies found."

        combined_context = f"Web Search Results:\n{formatted_search}\n\nInternal Policies:\n{formatted_rag}"

        system_prompt = prompt_registry.get_prompt(
            "vendor_agent",
            vendors=combined_context,
            requirement=json.dumps(requirement),
        )
        user_prompt = """
        Output a JSON object with ranked vendors:
        {
            "ranked_vendors": [{"id": 1, "name": "TechCorp", "url": "https://techcorp.com", "score": 95.0, "reasoning": "Best match"}],
            "reasoning": "TechCorp has best ratings",
            "confidence": 0.92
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
            ven_output = VendorOutput(**parsed_data)
        except (json.JSONDecodeError, ValidationError) as e:
            raise AgentException("Vendor", f"Failed to parse LLM structured output: {e}")

        state["vendor_shortlist"] = [v.model_dump() for v in ven_output.ranked_vendors]
        return state
