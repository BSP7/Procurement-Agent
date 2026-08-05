from app.services.governance.models import GovernanceContext, GovernanceDecision
from app.services.governance.rules import GovernanceRuleset


class GovernanceEngine:
    def __init__(self):
        self.rules = GovernanceRuleset.get_default_rules()

    def evaluate(self, context: GovernanceContext) -> GovernanceDecision:
        decision = GovernanceDecision(is_compliant=True)

        # Find applicable rule
        applicable_rule = next(
            (r for r in self.rules if r.department == context.department), None
        )

        if not applicable_rule:
            decision.is_compliant = False
            decision.violations.append(
                f"No governance rule found for department: {context.department}"
            )
            return decision

        if context.cost_center not in applicable_rule.allowed_cost_centers:
            decision.is_compliant = False
            decision.violations.append(
                f"Cost center {context.cost_center} not allowed for {context.department}"
            )

        if context.total_cost > applicable_rule.max_budget:
            decision.is_compliant = False
            decision.violations.append(
                f"Budget exceeded for {context.department}. Max: {applicable_rule.max_budget}"
            )

        # Approval Routing
        decision.required_approvers.append(f"{context.department}_Manager")

        if (
            applicable_rule.requires_executive_approval
            or context.total_cost >= applicable_rule.max_budget * 0.8
        ):
            decision.required_approvers.append("Executive_Board")
            decision.escalation_path = "Executive_Escalation"

        return decision
