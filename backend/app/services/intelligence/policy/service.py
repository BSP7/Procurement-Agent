from app.services.intelligence.context.models import IntelligenceContext
from app.services.intelligence.policy.models import PolicyDecision
from app.services.intelligence.rules.repository import RulesRepository


class PolicyEngine:
    def __init__(self, rules_repo: RulesRepository):
        self.rules_repo = rules_repo

    def evaluate(self, context: IntelligenceContext) -> PolicyDecision:
        decision = PolicyDecision()

        if not context.procurement_category:
            decision.warnings.append(
                "No procurement category provided, skipping specific budget rules."
            )
            return decision

        ruleset = self.rules_repo.get_ruleset(context.procurement_category)
        if not ruleset:
            decision.warnings.append(
                f"No ruleset found for category: {context.procurement_category}"
            )
            return decision

        amount = context.requested_amount or 0.0

        for rule in ruleset.rules:
            decision.policy_trace.append(f"Evaluating {rule.rule_id}")

            if rule.rule_id == "max_budget":
                limit = rule.parameters.get("limit", float("inf"))
                if amount > limit:
                    decision.violations.append(
                        f"Amount {amount} exceeds max budget of {limit}"
                    )
                    decision.decision = "REJECTED"

            elif rule.rule_id == "approval_required":
                threshold = rule.parameters.get("threshold", float("inf"))
                if amount > threshold and decision.decision != "REJECTED":
                    decision.approval_required = True
                    decision.decision = "REQUIRES_APPROVAL"
                    decision.recommendations.append(
                        "Route to human approver based on threshold."
                    )

        return decision
