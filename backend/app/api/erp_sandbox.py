from fastapi import APIRouter, Request, HTTPException
from typing import Any

erp_sandbox_router = APIRouter()

@erp_sandbox_router.post("/sap/sync")
async def sap_sync(request: Request) -> dict[str, Any]:
    try:
        data = await request.json()
        return {
            "status": "success",
            "message": "SAP Sandbox: PO Synced successfully",
            "po_reference": data.get("po_number", "UNKNOWN")
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid payload: {e}")

@erp_sandbox_router.post("/servicenow/ticket")
async def servicenow_ticket(request: Request) -> dict[str, Any]:
    try:
        data = await request.json()
        return {
            "status": "success",
            "message": "ServiceNow Sandbox: Ticket created successfully",
            "ticket_id": f"INC{str(hash(str(data)))[:8]}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid payload: {e}")
