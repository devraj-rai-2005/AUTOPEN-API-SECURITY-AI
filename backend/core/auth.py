# backend/core/auth.py
import time
import jwt
from typing import Dict, Optional
from fastapi import Header, HTTPException, Query, Security, WebSocket, status
from fastapi.security import APIKeyHeader
from backend.core.config import settings

JWT_SECRET = getattr(settings, "JWT_SECRET_KEY", "prod-super-secret-pen-test-key-32bytes")
JWT_ALGORITHM = "HS256"
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def create_access_token(subject: str, role: str = "operator", expires_delta: int = 3600) -> str:
    payload = {
        "sub": subject,
        "role": role,
        "exp": int(time.time()) + expires_delta,
        "iat": int(time.time()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> Dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Auth token expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token signature.")


async def require_auth(
    api_key: Optional[str] = Security(API_KEY_HEADER),
    authorization: Optional[str] = Header(None),
) -> Dict:
    master_key = getattr(settings, "SYSTEM_API_KEY", "dev-secret-key")
    if api_key and api_key == master_key:
        return {"sub": "system-admin", "role": "admin"}

    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        return decode_token(token)

    # Allow unauthenticated access only in local development
    if settings.ENVIRONMENT.lower() == "development" and not api_key and not authorization:
        return {"sub": "dev-local-user", "role": "admin"}

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing or invalid authentication credentials.",
    )


async def verify_ws_auth(websocket: WebSocket, token: Optional[str] = Query(None)) -> bool:
    """
    Validates token on handshake.
    Returns True if allowed, or closes socket and returns False.
    """
    master_key = getattr(settings, "SYSTEM_API_KEY", "dev-secret-key")
    if token == master_key:
        return True

    if token:
        try:
            decode_token(token)
            return True
        except Exception:
            pass

    # Permit connection in development if token is omitted or matches dev default
    if settings.ENVIRONMENT.lower() == "development":
        return True

    # Reject connection cleanly without raising an unhandled ASGI exception
    await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
    return False