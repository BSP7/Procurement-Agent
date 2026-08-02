from typing import List
from pydantic import BaseModel, Field

class PolicyDecision(BaseModel):
    decision: str = "APPROVED" # "APPROVED", "REJECTED", "REQUIRES_APPROVAL"
    approval_required: bool = False
    violations: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    policy_trace: List[str] = Field(default_factory=list)
