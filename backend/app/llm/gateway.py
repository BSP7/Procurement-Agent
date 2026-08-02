import time
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.utils.logger import logger
from app.infrastructure.llm.router import LLMRouter, RouterRequest

class LLMGateway:
    def __init__(self, model_name: str = "gpt-4o", router: LLMRouter = None):
        self.model_name = model_name
        self.default_model = model_name  # Maintain backward compatibility
        self.router = router or LLMRouter()

    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def invoke(self, system_prompt: str, user_prompt: str, router_request: RouterRequest = None) -> dict[str, Any]:
        start_time = time.time()
        
        selected_model = self.model_name
        if router_request:
            selected_model = self.router.route(router_request)
            logger.info(f"LLMRouter dynamically selected model: {selected_model}")
            
        # In a real enterprise system, we would instantiate the model based on provider (Anthropic, Azure, OpenAI)
        # For this prototype we will force the model string into ChatOpenAI.
        llm = ChatOpenAI(model=selected_model, temperature=0)

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        try:
            response = llm.invoke(messages)
            latency = time.time() - start_time

            # Extract token usage if available in response.response_metadata
            token_usage = response.response_metadata.get("token_usage", {})

            result = {
                "content": response.content,
                "latency": latency,
                "prompt_tokens": token_usage.get("prompt_tokens", 0),
                "completion_tokens": token_usage.get("completion_tokens", 0),
                "total_tokens": token_usage.get("total_tokens", 0),
                "model": selected_model,
            }
            logger.info("LLM Gateway invoked successfully", extra={"latency": latency})
            return result
        except Exception as e:
            logger.error(f"LLM Gateway invocation failed: {e}")
            raise
