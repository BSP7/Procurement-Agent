from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class Explanation(BaseModel):
    workflow_id: str
    decision_summary: str
    confidence_score: float
    evidence_used: List[str] = Field(default_factory=list)
    policy_rules_applied: List[str] = Field(default_factory=list)
    risk_factors: List[str] = Field(default_factory=list)
    alternative_options: List[str] = Field(default_factory=list)
    recommended_action: str
    why_selected: str
    why_alternatives_rejected: str
    supporting_tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
