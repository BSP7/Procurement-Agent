from fastapi import APIRouter

from app.services.security.service import SecurityAuditService

security_router = APIRouter(prefix="/security", tags=["Security"])


@security_router.get("/audit")
def get_security_audit():
    service = SecurityAuditService()
    return {
        "vulnerabilities": service.scan_vulnerabilities(),
        "score": service.generate_security_score(),
    }
