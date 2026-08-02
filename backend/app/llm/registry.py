from pydantic import BaseModel


class PromptMetadata(BaseModel):
    id: str
    version: str
    owner: str
    description: str
    compatible_models: list[str]
    template: str


class PromptRegistry:
    def __init__(self):
        self._prompts: dict[str, PromptMetadata] = {}

    def register(self, metadata: PromptMetadata):
        self._prompts[metadata.id] = metadata

    def get_prompt(self, prompt_id: str, **kwargs) -> str:
        if prompt_id not in self._prompts:
            raise ValueError(f"Prompt {prompt_id} not found in registry")

        template = self._prompts[prompt_id].template
        return template.format(**kwargs)


prompt_registry = PromptRegistry()

# Placeholder prompts
prompt_registry.register(
    PromptMetadata(
        id="planner_agent",
        version="1.0",
        owner="core",
        description="Planner Agent system prompt",
        compatible_models=["gpt-4o"],
        template="You are a Planning Agent. Analyze this request: {request}",
    )
)

prompt_registry.register(
    PromptMetadata(
        id="supervisor_agent",
        version="1.0",
        owner="core",
        description="Supervisor Agent system prompt",
        compatible_models=["gpt-4o"],
        template="You are the Supervisor. State: {state}",
    )
)

prompt_registry.register(
    PromptMetadata(
        id="requirement_agent",
        version="1.0",
        owner="core",
        description="Requirement Agent system prompt",
        compatible_models=["gpt-4o", "gpt-4o-mini"],
        template="Extract requirements from: {request}",
    )
)

prompt_registry.register(
    PromptMetadata(
        id="vendor_agent",
        version="1.0",
        owner="core",
        description="Vendor Agent system prompt",
        compatible_models=["gpt-4o"],
        template="Analyze vendors {vendors} for requirement {requirement}",
    )
)

prompt_registry.register(
    PromptMetadata(
        id="negotiation_agent",
        version="1.0",
        owner="core",
        description="Negotiation Agent system prompt",
        compatible_models=["gpt-4o"],
        template="Negotiate with {vendor}. History: {history}",
    )
)

prompt_registry.register(
    PromptMetadata(
        id="purchase_order_agent",
        version="1.0",
        owner="core",
        description="Purchase Order Agent system prompt",
        compatible_models=["gpt-4o-mini"],
        template="Generate PO for {vendor} at price {price}",
    )
)

prompt_registry.register(
    PromptMetadata(
        id="reflection_agent",
        version="1.0",
        owner="core",
        description="Reflection Agent system prompt",
        compatible_models=["gpt-4o"],
        template="Critique the following output: {output}",
    )
)
