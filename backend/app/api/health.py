import time

from fastapi import APIRouter, Depends

from app.infrastructure.auth.rbac import standard_access
from app.infrastructure.factory import InfrastructureFactory

health_router = APIRouter()
start_time = time.time()


@health_router.get("/health")
def get_health(user=Depends(standard_access)):
    uptime = time.time() - start_time

    # Check Database
    db_status = "healthy"
    try:
        db = next(InfrastructureFactory.get_database()())
        db.execute("SELECT 1")
    except Exception:
        db_status = "unhealthy"

    # Assemble response
    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "version": "3.1.0",
        "uptime": f"{uptime:.2f}s",
        "components": {
            "database": {"status": db_status},
            "event_bus": {
                "provider": InfrastructureFactory.get_settings().EVENT_BUS_PROVIDER
            },
            "cache": {"provider": InfrastructureFactory.get_settings().CACHE_PROVIDER},
            "application": {"status": "healthy"},
        },
    }


@health_router.get("/readiness")
def get_readiness():
    return {"status": "ready"}


@health_router.get("/liveness")
def get_liveness():
    return {"status": "alive"}
