from typing import Callable
from fastapi import Depends, HTTPException, status
from app.infrastructure.auth.jwt import get_current_user, TokenData

class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: TokenData = Depends(get_current_user)):
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted"
            )
        return current_user

# Predefined role checkers for routes
admin_only = RoleChecker(["Admin"])
approver_only = RoleChecker(["Admin", "Approver"])
manager_only = RoleChecker(["Admin", "Procurement Manager"])
standard_access = RoleChecker(["Admin", "Approver", "Procurement Manager", "Requester", "Auditor"])
