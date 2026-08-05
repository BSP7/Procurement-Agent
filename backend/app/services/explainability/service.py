from app.services.explainability.models import Explanation


class ExplainabilityService:
    def __init__(self, db_session):
        self.db = db_session
        self._explanations = []  # In-memory store for demonstration

    def persist_explanation(self, explanation: Explanation):
        """Persists the explanation to the database for enterprise auditing."""
        # In a real implementation, this would use a SQLAlchemy repository
        self._explanations.append(explanation)

    def get_explanations(self, workflow_id: str) -> list[Explanation]:
        """Expose explanations for UI rendering."""
        return [e for e in self._explanations if e.workflow_id == workflow_id]


class ExplanationBuilder:
    def __init__(self, workflow_id: str):
        self.workflow_id = workflow_id
        self.explanation_data = {
            "workflow_id": workflow_id,
            "decision_summary": "",
            "confidence_score": 1.0,
            "recommended_action": "",
            "why_selected": "",
            "why_alternatives_rejected": "",
        }

    def with_summary(
        self, summary: str, confidence: float, recommended_action: str
    ) -> "ExplanationBuilder":
        self.explanation_data.update(
            {
                "decision_summary": summary,
                "confidence_score": confidence,
                "recommended_action": recommended_action,
            }
        )
        return self

    def with_reasoning(
        self, why_selected: str, why_rejected: str
    ) -> "ExplanationBuilder":
        self.explanation_data.update(
            {"why_selected": why_selected, "why_alternatives_rejected": why_rejected}
        )
        return self

    def build(self) -> Explanation:
        return Explanation(**self.explanation_data)  # type: ignore
