from typing import List, Optional
from pydantic import BaseModel, Field

class ReflectionStrategy(BaseModel):
    action: str  # e.g., "RETRY_WITH_NEW_PROMPT", "ESCALATE_TO_HUMAN", "USE_ALTERNATE_MODEL", "ABORT"
    alternate_prompt: Optional[str] = None
    alternate_model: Optional[str] = None
    alternate_tools: List[str] = Field(default_factory=list)

class ReflectionResult(BaseModel):
    is_resolved: bool
    diagnosis: str
    root_cause: str
    strategy: ReflectionStrategy
