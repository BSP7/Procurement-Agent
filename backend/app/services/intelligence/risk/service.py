from app.services.intelligence.context.models import IntelligenceContext
from app.services.intelligence.risk.models import RiskAssessment


class RiskEngine:
    def evaluate(self, context: IntelligenceContext) -> RiskAssessment:
        score = 0.0
        factors = []
        actions = []

        # Example rule: High value procurement
        amount = context.requested_amount or 0.0
        if amount > 50000:
            score += 40
            factors.append(f"High procurement value: {amount}")
            actions.append("Ensure secondary validation for high-value quotes.")

        # Example rule: Vendor reliability
        if context.vendor:
            reliability = context.vendor.reliability_score or 1.0
            if reliability < 0.7:
                score += 30
                factors.append(f"Low vendor reliability: {reliability}")
                actions.append("Consider alternative vendors if urgency is high.")

            if context.vendor.historical_failures > 2:
                score += 20
                factors.append(
                    f"Vendor has {context.vendor.historical_failures} historical failures."
                )
                actions.append("Require strict SLA penalties in contract.")

        # Determine level
        if score >= 80:
            level = "CRITICAL"
        elif score >= 50:
            level = "HIGH"
        elif score >= 20:
            level = "MEDIUM"
        else:
            level = "LOW"

        return RiskAssessment(
            risk_score=min(score, 100.0),
            risk_level=level,
            confidence=1.0,
            contributing_factors=factors,
            mitigation_actions=actions,
        )
