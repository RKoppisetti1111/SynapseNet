# backend/app/services/match_service.py
from typing import List, Dict, Any
from neo4j import Session

def find_matches_for_user(session: Session, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Return candidate users ranked by a two-way score:
    - supply_hits: topics target WANTS that candidate KNOWS
    - demand_hits: topics target KNOWS that candidate WANTS
    Score = |supply_hits| + |demand_hits|
    """

    cypher = """
    MATCH (u:User {user_id: $user_id})

    // Candidates who can teach me (u.WANTS <- candidate.KNOWS)
    OPTIONAL MATCH (u)-[:WANTS]->(w:Topic)<-[:KNOWS]-(cand:User)
    WHERE cand.user_id <> u.user_id
    WITH u, cand, collect(DISTINCT w.name) AS supply_hits

    // Candidates who want what I know (u.KNOWS -> candidate.WANTS)
    OPTIONAL MATCH (u)-[:KNOWS]->(k:Topic)<-[:WANTS]-(cand)
    WITH cand, supply_hits, collect(DISTINCT k.name) AS demand_hits

    WITH cand,
         supply_hits, size(supply_hits) AS supply_score,
         demand_hits, size(demand_hits) AS demand_score,
         size(supply_hits) + size(demand_hits) AS total_score
    WHERE total_score > 0

    RETURN cand.user_id AS user_id,
           cand.name    AS name,
           supply_hits, demand_hits,
           supply_score, demand_score, total_score
    ORDER BY total_score DESC, supply_score DESC, demand_score DESC, name ASC
    LIMIT $limit
    """

    result = session.run(cypher, user_id=user_id, limit=limit)
    rows = []
    for rec in result:
        rows.append({
            "user_id": rec["user_id"],
            "name": rec["name"],
            "supply_hits": rec["supply_hits"],   # topics they can teach me
            "demand_hits": rec["demand_hits"],   # topics they want that I know
            "supply_score": rec["supply_score"],
            "demand_score": rec["demand_score"],
            "total_score": rec["total_score"],
        })
    return rows
