from typing import Any

from pydantic import BaseModel


class PredictionResult(BaseModel):
    metric: str
    predicted_value: Any
    confidence_score: float
    explanation: str
    inputs_used: list[str]


class ProcurementForecastService:
    def predict_completion_time(
        self, workflow_complexity: float, department: str
    ) -> PredictionResult:
        # Deterministic dummy model
        base_time_hours = 24.0
        predicted_time = base_time_hours * workflow_complexity

        return PredictionResult(
            metric="estimated_completion_hours",
            predicted_value=predicted_time,
            confidence_score=0.85,
            explanation=f"Based on historical complexity metric {workflow_complexity} for {department}",
            inputs_used=["workflow_complexity", "department", "historical_averages"],
        )


class VendorRiskForecast:
    def predict_delivery_risk(
        self, vendor_id: str, past_delays: int
    ) -> PredictionResult:
        risk_score = min(1.0, past_delays * 0.1)

        return PredictionResult(
            metric="delivery_risk_probability",
            predicted_value=risk_score,
            confidence_score=0.92,
            explanation=f"Vendor {vendor_id} has {past_delays} past delays. Linear risk coefficient applied.",
            inputs_used=["vendor_id", "past_delays"],
        )
