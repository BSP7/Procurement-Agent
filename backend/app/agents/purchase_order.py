import uuid
from typing import Any

from app.agents.base import BaseAgent
from app.llm.gateway import LLMGateway
from app.llm.registry import prompt_registry


class PurchaseOrderAgent(BaseAgent):
    def __init__(self, llm_gateway: LLMGateway):
        super().__init__("PurchaseOrder", llm_gateway=llm_gateway)

    def _run(self, state: dict[str, Any]) -> dict[str, Any]:
        shortlist = state.get("vendor_shortlist", [])
        vendor = shortlist[0].get("name", "Unknown") if shortlist else "Unknown"
        price = state.get("negotiation_result", {}).get("target_price", 0)

        system_prompt = prompt_registry.get_prompt(
            "purchase_order_agent", vendor=vendor, price=price
        )
        user_prompt = "Generate PO details"
        response = self.invoke_llm(
            system_prompt, user_prompt, preferred_model="gpt-4o-mini"
        )

        po_number = f"PO-{str(uuid.uuid4())[:8].upper()}"

        po_output = {
            "po_number": po_number,
            "vendor": vendor,
            "amount": price,
            "status": "generated",
            "document_path": f"/docs/{po_number}.pdf",
            "llm_notes": response["content"],
        }

        state["purchase_order"] = po_output
        return state
