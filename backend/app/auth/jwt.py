# Verifies Supabase JWTs via JWKS
from typing import Optional, Dict, Any
import time
import httpx
from jose import jwt
from jose.utils import base64url_decode

JWKS_CACHE: Dict[str, Any] = {}
JWKS_CACHE_EXP: float = 0

async def get_jwks(jwks_url: str) -> Dict[str, Any]:
    global JWKS_CACHE, JWKS_CACHE_EXP
    now = time.time()
    if JWKS_CACHE and now < JWKS_CACHE_EXP:
        return JWKS_CACHE
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(jwks_url)
        resp.raise_for_status()
        JWKS_CACHE = resp.json()
        JWKS_CACHE_EXP = now + 3600  # 1 hour cache
        return JWKS_CACHE

async def verify_jwt(token: str, jwks_url: str, audience: Optional[str] = None) -> Dict[str, Any]:
    # Fetch JWKS and pick key
    jwks = await get_jwks(jwks_url)
    headers = jwt.get_unverified_header(token)
    kid = headers.get("kid")
    key = next((k for k in jwks.get("keys", []) if k.get("kid") == kid), None)
    if not key:
        raise ValueError("No matching JWK")

    # jose expects the key in this format
    public_key = {
        "kty": key["kty"], "kid": key["kid"], "use": key["use"],
        "n": key["n"], "e": key["e"],
        "alg": key["alg"],
    }

    claims = jwt.decode(
        token,
        public_key,
        algorithms=[key["alg"]],
        audience=audience,  # Often None for Supabase user tokens
        options={"verify_aud": False},  # disable aud by default for Supabase
    )
    return claims
