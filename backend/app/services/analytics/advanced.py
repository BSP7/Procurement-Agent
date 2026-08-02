from typing import Dict, Any

class SpendAnalyticsEngine:
    def analyze_spend(self, department: str) -> Dict[str, Any]:
        return {
            "department": department,
            "total_spend_ytd": 450000.0,
            "projected_overrun": False,
            "top_categories": ["Software", "Hardware"]
        }

class VendorScorecardService:
    def generate_scorecard(self, vendor_id: str) -> Dict[str, Any]:
        return {
            "vendor_id": vendor_id,
            "overall_score": 92.5,
            "delivery_reliability": 98.0,
            "price_competitiveness": 85.0,
            "compliance_rating": 95.0,
            "carbon_footprint_score": "A-"
        }
