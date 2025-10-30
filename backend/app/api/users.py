from fastapi import APIRouter, Depends, HTTPException, Query
from neo4j import Session

from app.db.neo4j import get_session
from app.services.user_services import create_user_with_topics
from app.services.match_service import (
    find_matches_for_user,
    find_mentors_for_user,
    find_mentees_for_user,
)
from app.auth.deps import require_user  # ✅ JWT verification dependency


router = APIRouter(prefix="/users", tags=["users"])


# ---------------------------------------------------------------------
#  Create or update a User node (authenticated)
# ---------------------------------------------------------------------
@router.post("", response_model=dict)
async def create_user(
    payload: dict,
    session: Session = Depends(get_session),
    claims: dict = Depends(require_user),
):
    """
    Create a user in the graph linked to Supabase Auth.

    Expects a JSON body:
      {
        "name": "Alice",
        "knows": ["python", "fastapi"],
        "wants": ["neo4j", "mlops"]
      }

    The 'sub' claim from Supabase JWT becomes the user's auth_id.
    """
    try:
        supabase_uid = claims["sub"]

        # Use auth_id as the stable unique key
        result = create_user_with_topics(
            session=session,
            name=payload.get("name", "Anonymous"),
            knows=payload.get("knows", []),
            wants=payload.get("wants", []),
        )

        # Attach auth_id for traceability
        session.run(
            """
            MATCH (u:User {user_id: $user_id})
            SET u.auth_id = $auth_id
            """,
            user_id=result["user_id"],
            auth_id=supabase_uid,
        )

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create user: {e}")


# ---------------------------------------------------------------------
#  Retrieve matches for a given user_id (authenticated)
# ---------------------------------------------------------------------
@router.get("/{user_id}/matches", response_model=dict)
async def get_matches(
    user_id: str,
    mode: str = Query("mutual", pattern="^(mutual|mentors|mentees)$"),
    limit: int = Query(10, ge=1, le=50),
    session: Session = Depends(get_session),
    claims: dict = Depends(require_user),
):
    """
    Find top matching users for a given user_id.
    'mode' can be:
      - mutual  → both supply & demand
      - mentors → users who can teach you (they KNOW what you WANT)
      - mentees → users who want your skills (they WANT what you KNOW)
    """
    try:
        if mode == "mentors":
            results = find_mentors_for_user(session, user_id, limit)
        elif mode == "mentees":
            results = find_mentees_for_user(session, user_id, limit)
        else:
            results = find_matches_for_user(session, user_id, limit)

        return {"user_id": user_id, "mode": mode, "results": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch matches: {e}")


# ---------------------------------------------------------------------
#  Health check for this router (optional)
# ---------------------------------------------------------------------
@router.get("/health")
async def user_health():
    return {"status": "ok"}
