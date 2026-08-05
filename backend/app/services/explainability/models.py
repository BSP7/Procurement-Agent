from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Explanation(BaseModel):
    workflow_id: str
    decision_summary: str
    confidence_score: float
    evidence_used: list[str] = Field(default_factory=list)
    policy_rules_applied: list[str] = Field(default_factory=list)
    risk_factors: list[str] = Field(default_factory=list)
    alternative_options: list[str] = Field(default_factory=list)
    recommended_action: str
    why_selected: str
    why_alternatives_rejected: str
    supporting_tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
