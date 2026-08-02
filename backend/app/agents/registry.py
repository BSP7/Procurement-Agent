from app.agents.base import BaseAgent
from app.agents.negotiation import NegotiationAgent
from app.agents.planner import PlannerAgent
from app.agents.purchase_order import PurchaseOrderAgent
from app.agents.requirement import RequirementAgent
from app.agents.supervisor import SupervisorAgent
from app.agents.vendor import VendorAgent


class AgentRegistry:
    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}

    def register(self, name: str, agent: BaseAgent):
        self._agents[name] = agent

    def get_agent(self, name: str) -> BaseAgent:
        if name not in self._agents:
            raise ValueError(f"Agent {name} not found in registry")
        return self._agents[name]


agent_registry = AgentRegistry()

# Register agents
agent_registry.register("Planner", PlannerAgent())
agent_registry.register("Supervisor", SupervisorAgent())
agent_registry.register("Requirement", RequirementAgent())
agent_registry.register("Vendor", VendorAgent())
agent_registry.register("Negotiation", NegotiationAgent())
agent_registry.register("PurchaseOrder", PurchaseOrderAgent())
