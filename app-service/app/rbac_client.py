
import httpx

from fastapi import HTTPException
from app.config import settings


def verify_token_with_rbac(token: str) -> dict:
    """
    Verify a JWT token through the RBAC microservice.
    """

    try:
        response = httpx.post(
            f"{settings.rbac_service_url}/auth/verify",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=5.0
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="RBAC service timed out"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="RBAC service unavailable"
        )

    if response.status_code == 401:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="RBAC service returned an unexpected response"
        )

    try:
        data = response.json()

        if not isinstance(data.get("user_id"), int):
            raise ValueError("Invalid user ID")

        if not isinstance(data.get("role"), str):
            raise ValueError("Invalid role")

        if not isinstance(data.get("permissions"), list):
            raise ValueError("Invalid permissions")

        return data

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Invalid response from RBAC service"
        )
