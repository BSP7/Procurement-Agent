from typing import Any, Dict
from app.services.intelligence.context.models import IntelligenceContext, VendorContext
from app.core.config import settings

class IntelligenceContextBuilder:
    def __init__(self, db_session):
        self.db = db_session

    def build_context(self, workflow_state: dict) -> IntelligenceContext:
        """
        Builds a normalized, immutable enterprise context from workflow state 
        and database repositories.
        """
        workflow_id = workflow_state.get("workflow_id", "unknown")
        
        # In a real implementation, we would perform repository lookups here
        # Example:
        # vendor_data = self.vendor_repo.get(workflow_state.get("vendor_id"))
        
        vendor_ctx = VendorContext(
            name=workflow_state.get("vendor_name"),
            rating=workflow_state.get("vendor_rating")
        )

        flags = {
            "ENABLE_REFLECTION": settings.ENABLE_REFLECTION,
            "ENABLE_POLICY": settings.ENABLE_POLICY,
        }

        context = IntelligenceContext(
            workflow_id=workflow_id,
            procurement_category=workflow_state.get("category"),
            requested_amount=workflow_state.get("amount"),
            vendor=vendor_ctx,
            feature_flags=flags,
            metadata=workflow_state.get("metadata", {})
        )
        return context
