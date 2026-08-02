from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class VendorContext(BaseModel):
    vendor_id: Optional[str] = None
    name: Optional[str] = None
    rating: Optional[float] = None
    reliability_score: Optional[float] = None
    lead_time_days: Optional[int] = None
    certifications: List[str] = Field(default_factory=list)
    historical_failures: int = 0

class IntelligenceContext(BaseModel):
    workflow_id: str
    procurement_category: Optional[str] = None
    requested_amount: Optional[float] = None
    currency: str = "USD"
    urgency: str = "normal"
    vendor: Optional[VendorContext] = None
    pricing_history: List[Dict[str, Any]] = Field(default_factory=list)
    negotiation_history: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    feature_flags: Dict[str, bool] = Field(default_factory=dict)
