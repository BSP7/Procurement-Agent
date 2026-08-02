from typing import List
from app.services.governance.models import GovernanceRule

class GovernanceRuleset:
    @staticmethod
    def get_default_rules() -> List[GovernanceRule]:
        return [
            GovernanceRule(
                rule_id="GOV-IT-001",
                department="IT",
                max_budget=50000.0,
                requires_executive_approval=False,
                allowed_cost_centers=["CC-IT-101", "CC-IT-102"]
            ),
            GovernanceRule(
                rule_id="GOV-FIN-001",
                department="Finance",
                max_budget=100000.0,
                requires_executive_approval=True,
                allowed_cost_centers=["CC-FIN-201"]
            )
        ]
