from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from .jwt import verify_jwt

security = HTTPBearer(auto_error=True)
SUPABASE_JWKS = os.getenv("SUPABASE_JWKS_URL")  # e.g., https://<proj>.supabase.co/auth/v1/keys

async def require_user(creds: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    if not SUPABASE_JWKS:
        raise HTTPException(500, "Server missing SUPABASE_JWKS_URL")
    token = creds.credentials
    try:
        claims = await verify_jwt(token, SUPABASE_JWKS)
        # You’ll typically use `sub` as the unique user id
        if "sub" not in claims:
          raise ValueError("No 'sub' in token")
        return claims
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
