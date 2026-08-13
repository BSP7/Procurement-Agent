import uuid
import json
from typing import Any
from pydantic import BaseModel, Field, ValidationError

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry
from app.utils.exceptions import AgentException

class PurchaseOrderOutput(BaseModel):
    po_number: str
    vendor: str
    vendor_url: str = Field(default="")
    amount: float
    status: str = Field(default="generated")
    document_path: str
    llm_notes: str

class PurchaseOrderAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("PurchaseOrder", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        shortlist = state.get("vendor_shortlist", [])
        vendor = shortlist[0].get("name", "Unknown") if shortlist else "Unknown"
        vendor_url = shortlist[0].get("url", "") if shortlist else ""
        price = state.get("negotiation_result", {}).get("target_price", 0)

        system_prompt = prompt_registry.get_prompt(
            "purchase_order_agent", vendor=vendor, price=price
        )
        user_prompt = """
        Generate PO details as JSON:
        {
            "llm_notes": "All requirements met. Price is optimal.",
            "status": "generated"
        }
        """
        response = self.invoke_llm(
            system_prompt, user_prompt, preferred_model="gpt-4o-mini"
        )

        content = response["content"]
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        try:
            parsed_data = json.loads(content)
        except json.JSONDecodeError:
            parsed_data = {"llm_notes": content}

        po_number = f"PO-{str(uuid.uuid4())[:8].upper()}"

        try:
            po_output = PurchaseOrderOutput(
                po_number=po_number,
                vendor=vendor,
                vendor_url=vendor_url,
                amount=price,
                status=parsed_data.get("status", "generated"),
                document_path=f"/docs/{po_number}.pdf",
                llm_notes=parsed_data.get("llm_notes", "")
            )
        except ValidationError as e:
            raise AgentException("PurchaseOrder", f"Failed to validate PO output: {e}")

        state["purchase_order"] = po_output.model_dump()
        return state
