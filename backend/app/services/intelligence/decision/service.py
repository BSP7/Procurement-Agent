from app.services.intelligence.context.service import IntelligenceContextBuilder
from app.services.intelligence.decision.models import DecisionResult
from app.services.intelligence.policy.service import PolicyEngine
from app.services.intelligence.risk.service import RiskEngine


class DecisionEngine:
    def __init__(
        self,
        context_builder: IntelligenceContextBuilder,
        policy_engine: PolicyEngine,
        risk_engine: RiskEngine,
    ):
        self.context_builder = context_builder
        self.policy_engine = policy_engine
        self.risk_engine = risk_engine

    def evaluate(self, workflow_state: dict) -> DecisionResult:
        # Build centralized context once
        context = self.context_builder.build_context(workflow_state)

        # Execute engines
        policy_res = self.policy_engine.evaluate(context)
        risk_res = self.risk_engine.evaluate(context)

        # Aggregate Results
        decision = "PROCEED"
        approval_required = policy_res.approval_required
        recommendations = list(policy_res.recommendations) + list(
            risk_res.mitigation_actions
        )

        # High risk demands approval regardless of policy budget thresholds
        if risk_res.risk_level in ["HIGH", "CRITICAL"]:
            approval_required = True
            recommendations.append("Mandatory review triggered due to risk level.")

        if policy_res.decision == "REJECTED":
            decision = "REJECTED"
        elif approval_required:
            decision = "REQUIRES_APPROVAL"

        summary = f"Workflow decision: {decision}. Policy: {policy_res.decision}. Risk Level: {risk_res.risk_level}."

        return DecisionResult(
            overall_decision=decision,
            confidence=min(1.0, risk_res.confidence),
            policy_result=policy_res,
            risk_result=risk_res,
            approval_required=approval_required,
            recommended_actions=recommendations,
            enterprise_summary=summary,
        )
