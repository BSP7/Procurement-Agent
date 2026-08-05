from pydantic import BaseModel, Field


class RiskAssessment(BaseModel):
    risk_score: float = 0.0  # 0 to 100
    risk_level: str = "LOW"  # LOW, MEDIUM, HIGH, CRITICAL
    confidence: float = 1.0  # Currently deterministic, so 1.0
    contributing_factors: list[str] = Field(default_factory=list)
    mitigation_actions: list[str] = Field(default_factory=list)
