from typing import Any

from pydantic import BaseModel, Field


class VendorContext(BaseModel):
    vendor_id: str | None = None
    name: str | None = None
    rating: float | None = None
    reliability_score: float | None = None
    lead_time_days: int | None = None
    certifications: list[str] = Field(default_factory=list)
    historical_failures: int = 0


class IntelligenceContext(BaseModel):
    workflow_id: str
    procurement_category: str | None = None
    requested_amount: float | None = None
    currency: str = "USD"
    urgency: str = "normal"
    vendor: VendorContext | None = None
    pricing_history: list[dict[str, Any]] = Field(default_factory=list)
    negotiation_history: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    feature_flags: dict[str, bool] = Field(default_factory=dict)
