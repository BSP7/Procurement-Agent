from typing import Any

from app.llm.gateway import LLMGateway
from app.utils.logger import logger


class AIResourceManager:
    def __init__(self):
        self._gateways = {
            "gpt-4o": LLMGateway("gpt-4o"),
            "gpt-4o-mini": LLMGateway("gpt-4o-mini"),
        }
        self.total_cost = 0.0

    def route_request(
        self, system_prompt: str, user_prompt: str, preferred_model: str = "gpt-4o"
    ) -> dict[str, Any]:
        # Implement model fallback if preferred_model is unavailable or rate-limited
        gateway = self._gateways.get(preferred_model, self._gateways["gpt-4o-mini"])

        logger.info(f"Routing request to model: {preferred_model}")
        response = gateway.invoke(system_prompt, user_prompt)

        # Naive cost calculation
        cost = self._calculate_cost(
            response["prompt_tokens"], response["completion_tokens"], response["model"]
        )
        self.total_cost += cost
        response["estimated_cost"] = cost

        return response

    def _calculate_cost(
        self, prompt_tokens: int, completion_tokens: int, model: str
    ) -> float:
        # Simplified cost estimation
        if model == "gpt-4o":
            return (prompt_tokens * 0.005 / 1000) + (completion_tokens * 0.015 / 1000)
        elif model == "gpt-4o-mini":
            return (prompt_tokens * 0.00015 / 1000) + (
                completion_tokens * 0.0006 / 1000
            )
        return 0.0


resource_manager = AIResourceManager()
