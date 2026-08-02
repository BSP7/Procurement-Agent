from typing import Any




class AgentExecutionMixin:
    def invoke_llm(
        self, system_prompt: str, user_prompt: str, preferred_model: str = "gpt-4o"
    ) -> dict[str, Any]:
        return self.llm_gateway.invoke(
            system_prompt, user_prompt
        )

    def call_tools(self, tools: list[Any], **kwargs) -> Any:
        # Placeholder for tool execution logic
        pass
