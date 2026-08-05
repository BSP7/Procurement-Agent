
from pydantic import BaseModel, Field


class PolicyDecision(BaseModel):
    decision: str = "APPROVED" # "APPROVED", "REJECTED", "REQUIRES_APPROVAL"
    approval_required: bool = False
    violations: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    policy_trace: list[str] = Field(default_factory=list)
