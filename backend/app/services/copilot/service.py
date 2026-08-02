from typing import Dict, Any, List
from pydantic import BaseModel

class CopilotQuery(BaseModel):
    user_id: str
    query: str
    context_workflow_id: str = None

class CopilotResponse(BaseModel):
    answer: str
    suggested_actions: List[str]
    confidence: float

class AICopilotService:
    def __init__(self, retrieval_service, analytics_service):
        self.retrieval = retrieval_service
        self.analytics = analytics_service

    def process_query(self, req: CopilotQuery) -> CopilotResponse:
        # 1. Routing Logic (Mock)
        if "vendor" in req.query.lower():
            return CopilotResponse(
                answer="Based on recent analytics, EnterpriseTech Corp provides the best hardware rates.",
                suggested_actions=["create_rfq_enterprisetech"],
                confidence=0.92
            )
        elif "explain" in req.query.lower():
            return CopilotResponse(
                answer="This workflow was blocked because it exceeded the $50k department limit without VP approval.",
                suggested_actions=["request_vp_approval"],
                confidence=0.98
            )
        else:
            return CopilotResponse(
                answer="I can help you analyze vendors, track budgets, and manage approvals.",
                suggested_actions=["show_dashboard"],
                confidence=1.0
            )
