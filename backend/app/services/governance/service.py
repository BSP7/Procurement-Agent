from typing import Optional
from app.services.governance.models import GovernanceContext, GovernanceDecision

class GovernanceService:
    def __init__(self, engine):
        self.engine = engine

    def get_governance_decision(self, context: GovernanceContext) -> GovernanceDecision:
        return self.engine.evaluate(context)
