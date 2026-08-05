from app.agents.reflection.models import ReflectionStrategy


class StrategyEvaluator:
    @staticmethod
    def is_escalation_required(strategy: ReflectionStrategy) -> bool:
        return strategy.action == "ESCALATE_TO_HUMAN"

    @staticmethod
    def is_abort_required(strategy: ReflectionStrategy) -> bool:
        return strategy.action == "ABORT"
