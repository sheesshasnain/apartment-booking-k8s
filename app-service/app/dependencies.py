
from dataclasses import dataclass, field

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.rbac_client import verify_token_with_rbac


bearer = HTTPBearer(auto_error=False)


@dataclass
class AuthenticatedUser:
    id: int
    role: str
    permissions: list[str] = field(default_factory=list)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer)
) -> AuthenticatedUser:

    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    data = verify_token_with_rbac(credentials.credentials)

    return AuthenticatedUser(
        id=data["user_id"],
        role=data["role"],
        permissions=data["permissions"]
    )


def require_permission(permission: str):

    def permission_checker(
        user: AuthenticatedUser = Depends(get_current_user)
    ):

        if permission not in user.permissions:
            raise HTTPException(
                status_code=403,
                detail="Permission denied"
            )

        return user

    return permission_checker


def require_admin(
    user: AuthenticatedUser = Depends(get_current_user)
):
    if user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return user
