import abc

from app.agents.reflection.models import ReflectionResult


class IReflectionAgent(abc.ABC):
    @abc.abstractmethod
    def analyze_failure(
        self, 
        agent_name: str, 
        error_context: str, 
        last_input: str
    ) -> ReflectionResult:
        pass
