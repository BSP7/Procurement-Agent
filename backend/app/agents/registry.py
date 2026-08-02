from app.agents.base import BaseAgent
from app.agents.negotiation import NegotiationAgent
from app.agents.planner import PlannerAgent
from app.agents.purchase_order import PurchaseOrderAgent
from app.agents.requirement import RequirementAgent
from app.agents.supervisor import SupervisorAgent
from app.agents.vendor import VendorAgent
from app.llm.gateway import LLMGateway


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

# Initialize shared resources
llm_gateway = LLMGateway()

# Register agents
agent_registry.register("Planner", PlannerAgent(llm_gateway=llm_gateway))
agent_registry.register("Supervisor", SupervisorAgent())
agent_registry.register("Requirement", RequirementAgent(llm_gateway=llm_gateway))
agent_registry.register("Vendor", VendorAgent(llm_gateway=llm_gateway))
agent_registry.register("Negotiation", NegotiationAgent(llm_gateway=llm_gateway))
agent_registry.register("PurchaseOrder", PurchaseOrderAgent(llm_gateway=llm_gateway))
