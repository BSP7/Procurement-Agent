import time
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.infrastructure.llm.router import LLMRouter, RouterRequest
from app.utils.logger import logger


class LLMGateway:
    def __init__(self, model_name: str = "gpt-4o", router: LLMRouter | None = None):
        self.model_name = model_name
        self.default_model = model_name  # Maintain backward compatibility
        self.router = router or LLMRouter()

    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def invoke(
        self,
        system_prompt: str,
        user_prompt: str,
        router_request: RouterRequest | None = None,
        preferred_model: str | None = None,
    ) -> dict[str, Any]:
        start_time = time.time()

        selected_model = preferred_model or self.model_name
        if router_request:
            selected_model = self.router.route(router_request)
            logger.info(f"LLMRouter dynamically selected model: {selected_model}")

        # In a real enterprise system, we would instantiate the model based on provider (Anthropic, Azure, OpenAI)
        # For this prototype we will force the model string into ChatOpenAI.
        provider = settings.LLM_PROVIDER.lower()
        if provider == "ollama":
            selected_model = settings.OPENAI_MODEL if selected_model == self.default_model else selected_model
            llm = ChatOllama(
                model=selected_model,
                temperature=0,
                base_url=settings.OLLAMA_BASE_URL,
            )
        elif provider == "groq":
            groq_map = {
                "gpt-4o-mini": "llama-3.1-8b-instant",
                "gpt-4o": "llama-3.3-70b-versatile",
                "o1-mini": "llama-3.3-70b-versatile"
            }
            selected_model = groq_map.get(selected_model, selected_model)
            if "llama" not in selected_model and "mixtral" not in selected_model and "gemma" not in selected_model:
                selected_model = "llama-3.3-70b-versatile"
            llm = ChatGroq(
                model_name=selected_model,
                temperature=0,
                groq_api_key=settings.GROQ_API_KEY,  # type: ignore
                max_tokens=2000,
            )
        elif provider == "gemini":
            gemini_map = {
                "gpt-4o-mini": "gemini-1.5-flash",
                "gpt-4o": "gemini-1.5-pro",
                "o1-mini": "gemini-1.5-pro"
            }
            selected_model = gemini_map.get(selected_model, "gemini-1.5-pro")
            llm = ChatGoogleGenerativeAI(
                model=selected_model,
                temperature=0,
                google_api_key=settings.GEMINI_API_KEY,  # type: ignore
                max_tokens=2000,
            )
        else:
            raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        try:
            response = llm.invoke(messages)
            latency = time.time() - start_time

            # Extract token usage if available in response.response_metadata
            token_usage = response.response_metadata.get("token_usage", {})

            cost = self._calculate_cost(
                token_usage.get("prompt_tokens", 0),
                token_usage.get("completion_tokens", 0),
                selected_model,
            )

            result = {
                "content": response.content,
                "latency": latency,
                "prompt_tokens": token_usage.get("prompt_tokens", 0),
                "completion_tokens": token_usage.get("completion_tokens", 0),
                "total_tokens": token_usage.get("total_tokens", 0),
                "model": selected_model,
                "estimated_cost": cost,
            }
            logger.info("LLM Gateway invoked successfully", extra={"latency": latency})
            return result
        except Exception as e:
            logger.error(f"LLM Gateway invocation failed: {e}")
            raise

    def _calculate_cost(
        self, prompt_tokens: int, completion_tokens: int, model: str
    ) -> float:
        if model == "gpt-4o":
            return (prompt_tokens * 0.005 / 1000) + (completion_tokens * 0.015 / 1000)
        elif model == "gpt-4o-mini":
            return (prompt_tokens * 0.00015 / 1000) + (
                completion_tokens * 0.0006 / 1000
            )
        return 0.0
