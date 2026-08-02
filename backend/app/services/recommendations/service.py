from typing import List
from pydantic import BaseModel

class Recommendation(BaseModel):
    category: str
    suggestion: str
    impact: str
    explanation: str

class VendorRecommendationEngine:
    def recommend_vendors(self, requirement: str, budget: float) -> List[Recommendation]:
        # Deterministic Mock
        return [
            Recommendation(
                category="VENDOR_OPTIMIZATION",
                suggestion="Switch primary RFQ to EnterpriseTech Corp",
                impact="Estimated $15,000 savings based on past bulk orders.",
                explanation="EnterpriseTech Corp historically underbids competitors by 12% for similar hardware requirements."
            )
        ]

class CostOptimizationEngine:
    def recommend_cost_reductions(self, current_cost: float) -> List[Recommendation]:
        return [
            Recommendation(
                category="COST_OPTIMIZATION",
                suggestion="Consolidate software licenses.",
                impact="Estimated 5% total contract value reduction.",
                explanation="Multiple individual licenses found across departments. Consolidating into an Enterprise Agreement reduces per-seat cost."
            )
        ]
