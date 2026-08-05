
from pydantic import BaseModel, Field


class ReflectionStrategy(BaseModel):
    action: str  # e.g., "RETRY_WITH_NEW_PROMPT", "ESCALATE_TO_HUMAN", "USE_ALTERNATE_MODEL", "ABORT"
    alternate_prompt: str | None = None
    alternate_model: str | None = None
    alternate_tools: list[str] = Field(default_factory=list)

class ReflectionResult(BaseModel):
    is_resolved: bool
    diagnosis: str
    root_cause: str
    strategy: ReflectionStrategy
