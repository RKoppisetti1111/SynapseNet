# backend/app/services/user_service.py

from typing import List, Dict, Any
from neo4j import Session
import uuid
from app.utils.normalize import normalize_topic   # 👈 import your helper here


def create_user_with_topics(
    session: Session,
    name: str,
    knows: List[str],
    wants: List[str],
) -> Dict[str, Any]:
    """
    Create a user node and connect it to Topic nodes via :KNOWS and :WANTS relationships.
    If a Topic node doesn't exist yet, we create it.
    Returns a dict with the created user's data.
    """

    # ✅ Normalize topics before saving them to Neo4j
    knows = [normalize_topic(x) for x in knows]
    wants = [normalize_topic(x) for x in wants]

    user_id = str(uuid.uuid4())

    cypher = """
    CREATE (u:User {user_id: $user_id, name: $name})

    WITH u, $knows AS knows_list, $wants AS wants_list

    // handle KNOWS topics
    UNWIND knows_list AS k
    MERGE (t1:Topic {name: k})
    MERGE (u)-[:KNOWS]->(t1)

    WITH u, wants_list

    // handle WANTS topics
    UNWIND wants_list AS w
    MERGE (t2:Topic {name: w})
    MERGE (u)-[:WANTS]->(t2)

    RETURN u
    """

    session.run(
        cypher,
        user_id=user_id,
        name=name,
        knows=knows,
        wants=wants,
    )

    return {
        "user_id": user_id,
        "name": name,
        "knows": knows,
        "wants": wants,
    }
