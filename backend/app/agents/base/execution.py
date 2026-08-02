from typing import Any

from app.llm.resource_manager import resource_manager


class AgentExecutionMixin:
    def invoke_llm(
        self, system_prompt: str, user_prompt: str, preferred_model: str = "gpt-4o"
    ) -> dict[str, Any]:
        return resource_manager.route_request(
            system_prompt, user_prompt, preferred_model
        )

    def call_tools(self, tools: list[Any], **kwargs) -> Any:
        # Placeholder for tool execution logic
        pass
