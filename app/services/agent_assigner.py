import httpx
import logging
from typing import Dict, Any, List, Optional
from app.config import settings

logger = logging.getLogger("assistcell.agent_assigner")

class AgentAssignerService:
    """Service to score and select the best customer service agent for a given ticket."""

    # Default Mock Agent Pool used if Identity Service microservice is not yet live
    MOCK_AGENTS = [
        {
            "id": "AGT-001",
            "name": "Ahmet Yılmaz",
            "expertise": ["FATURA", "TARIFE"],
            "rating": 4.8
        },
        {
            "id": "AGT-002",
            "name": "Ayşe Kaya",
            "expertise": ["SEBEKE", "CIHAZ"],
            "rating": 4.5
        },
        {
            "id": "AGT-003",
            "name": "Mehmet Demir",
            "expertise": ["IPTAL", "FATURA"],
            "rating": 4.9
        },
        {
            "id": "AGT-004",
            "name": "Zeynep Şahin",
            "expertise": ["FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL"],
            "rating": 4.2
        }
    ]

    @staticmethod
    def calculate_score(agent: Dict[str, Any], category: str, active_ticket_count: int) -> float:
        """Calculates agent assignment score based on:

        Formula: score = (expertise_match * 0.5) + (capacity_ratio * 0.3) + (performance_ratio * 0.2)
        - MAX capacity per agent: 10 active tickets.
        - Returns -1.0 if agent capacity is full (active_ticket_count >= 10).
        """
        if active_ticket_count >= 10:
            return -1.0

        # 1. Expertise Match (0.5 weight)
        expertise_list = [exp.upper() for exp in agent.get("expertise", [])]
        expertise_match = 1.0 if category.upper() in expertise_list else 0.0

        # 2. Capacity Ratio (0.3 weight) -> 1.0 - (active / 10.0)
        capacity_ratio = max(0.0, 1.0 - (active_ticket_count / 10.0))

        # 3. Performance Ratio (0.2 weight) -> rating / 5.0
        rating = agent.get("rating", 2.5)
        performance_ratio = min(1.0, max(0.0, float(rating) / 5.0))

        score = (expertise_match * 0.5) + (capacity_ratio * 0.3) + (performance_ratio * 0.2)
        return round(score, 4)

    @classmethod
    async def fetch_agents_from_identity_service(cls) -> List[Dict[str, Any]]:
        """Fetches active agent list from Identity Service REST API."""
        url = f"{settings.IDENTITY_SERVICE_URL.rstrip('/')}/api/v1/agents"
        try:
            async with httpx.AsyncClient(timeout=1.0) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("agents", data) if isinstance(data, dict) else data
        except Exception as err:
            logger.warning(f"[!] Identity Service unavailable at {url} ({err}). Using fallback mock agent list.")
        return cls.MOCK_AGENTS

    @classmethod
    async def fetch_active_counts_from_ticket_service(cls) -> Dict[str, int]:
        """Fetches active ticket count dictionary per agent from Ticket Service REST API."""
        url = f"{settings.TICKET_SERVICE_URL.rstrip('/')}/api/v1/tickets/active-counts"
        try:
            async with httpx.AsyncClient(timeout=1.0) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    return resp.json().get("counts", {})
        except Exception as err:
            logger.warning(f"[!] Ticket Service unavailable at {url} ({err}). Defaulting active ticket count to 2.")
        return {}

    @classmethod
    async def assign_agent(cls, ticket_id: str, category: str) -> Dict[str, Any]:
        """Scores available agents and assigns the highest scoring eligible agent."""
        category_clean = category.upper().strip()

        # 1. Retrieve Agents & Active Workloads
        agents = await cls.fetch_agents_from_identity_service()
        active_counts = await cls.fetch_active_counts_from_ticket_service()

        if not agents:
            return {
                "agent_id": None,
                "agent_name": None,
                "assignment_score": 0.0,
                "reason": "Identity Service erişilemedi, temsilci ataması yapılamadı."
            }

        best_agent: Optional[Dict[str, Any]] = None
        best_score: float = -1.0

        for agent in agents:
            agent_id = str(agent.get("id"))
            # Default active count to 2 if Ticket Service doesn't return count for this agent
            active_count = active_counts.get(agent_id, 2)
            score = cls.calculate_score(agent, category_clean, active_count)

            if score > best_score:
                best_score = score
                best_agent = agent

        # If all agents are capacity full or best_score < 0
        if best_agent is None or best_score < 0.0:
            return {
                "agent_id": None,
                "agent_name": None,
                "assignment_score": 0.0,
                "reason": "Tüm temsilcilerin aktif kapasitesi dolu (>=10). Talep atama kuyruğuna alındı."
            }

        expertise_str = ", ".join(best_agent.get("expertise", []))
        reason = (
            f"Temsilci {best_agent.get('name')} (Skor: {best_score:.2f}) "
            f"'{category_clean}' kategorisinde atandı. Uzmanlık: [{expertise_str}]."
        )

        return {
            "agent_id": str(best_agent.get("id")),
            "agent_name": str(best_agent.get("name")),
            "assignment_score": round(best_score, 2),
            "reason": reason
        }
