from typing import List
from pydantic import BaseModel, Field
from app.services.intelligence.policy.models import PolicyDecision
from app.services.intelligence.risk.models import RiskAssessment

class DecisionResult(BaseModel):
    overall_decision: str = "PROCEED"  # PROCEED, REQUIRES_APPROVAL, REJECTED
    confidence: float = 1.0
    policy_result: PolicyDecision
    risk_result: RiskAssessment
    approval_required: bool = False
    recommended_actions: List[str] = Field(default_factory=list)
    enterprise_summary: str = ""
