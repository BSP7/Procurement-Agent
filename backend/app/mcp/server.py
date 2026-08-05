import logging
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

logger = logging.getLogger(__name__)


class MCPTool(BaseModel):
    name: str
    description: str
    schema: dict[str, Any]  # type: ignore
    handler: Callable


class MCPServer:
    def __init__(self, name: str):
        self.name = name
        self.tools: dict[str, MCPTool] = {}

    def register_tool(self, tool: MCPTool):
        self.tools[tool.name] = tool
        logger.info(f"Registered MCP Tool {tool.name} on server {self.name}")

    def execute_tool(self, name: str, params: dict[str, Any]) -> Any:
        if name not in self.tools:
            raise ValueError(f"Tool {name} not found on MCP server {self.name}")
        return self.tools[name].handler(**params)


class ProcurementMCPServer(MCPServer):
    def __init__(self):
        super().__init__("Procurement_MCP")
        self._setup_tools()

    def _setup_tools(self):
        self.register_tool(
            MCPTool(
                name="create_purchase_order",
                description="Generate a purchase order for a specific workflow",
                schema={
                    "workflow_id": "string",
                    "vendor_id": "string",
                    "amount": "number",
                },
                handler=self._handle_create_po,
            )
        )
        self.register_tool(
            MCPTool(
                name="search_vendor",
                description="Search for a vendor in the enterprise registry",
                schema={"query": "string"},
                handler=self._handle_search_vendor,
            )
        )

    def _handle_create_po(self, workflow_id: str, vendor_id: str, amount: float):
        # Implementation mocking the orchestration call
        return {"status": "success", "po_number": f"PO-{workflow_id}-001"}

    def _handle_search_vendor(self, query: str):
        return [{"vendor_id": "V-123", "name": "EnterpriseTech Corp", "rating": 4.8}]
