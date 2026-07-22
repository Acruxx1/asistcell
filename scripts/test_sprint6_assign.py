import asyncio
from app.services.agent_assigner import AgentAssignerService
from fastapi.testclient import TestClient
from app.main import app

def test_scoring_formula():
    print("==========================================")
    print("   SPRINT 6 SCORING ALGORITHM UNIT TEST  ")
    print("==========================================")

    # Agent 1: Expertise match = 1.0 (FATURA), active = 2 (capacity = 0.8), rating = 4.8 (perf = 0.96)
    # Score = (1.0 * 0.5) + (0.8 * 0.3) + (0.96 * 0.2) = 0.5 + 0.24 + 0.192 = 0.932
    agent1 = {"id": "A1", "name": "Ahmet", "expertise": ["FATURA"], "rating": 4.8}
    score1 = AgentAssignerService.calculate_score(agent1, "FATURA", active_ticket_count=2)
    print(f"[+] Agent 1 Score (FATURA, 2 active): {score1}")
    assert score1 > 0.90

    # Agent 2: No expertise match = 0.0 (SEBEKE), active = 0 (capacity = 1.0), rating = 5.0 (perf = 1.0)
    # Score = (0.0 * 0.5) + (1.0 * 0.3) + (1.0 * 0.2) = 0.50
    agent2 = {"id": "A2", "name": "Mehmet", "expertise": ["SEBEKE"], "rating": 5.0}
    score2 = AgentAssignerService.calculate_score(agent2, "FATURA", active_ticket_count=0)
    print(f"[+] Agent 2 Score (No match, 0 active): {score2}")
    assert score2 == 0.50

    # Agent 3: Capacity full = 10 active tickets -> returns -1.0
    agent3 = {"id": "A3", "name": "Zeynep", "expertise": ["FATURA"], "rating": 5.0}
    score3 = AgentAssignerService.calculate_score(agent3, "FATURA", active_ticket_count=10)
    print(f"[+] Agent 3 Score (Capacity full >= 10): {score3}")
    assert score3 == -1.0

    print("[PASS] Scoring algorithm unit tests passed!")

async def test_assign_service():
    print("\n==========================================")
    print(" SPRINT 6 AGENT ASSIGNER SERVICE TEST    ")
    print("==========================================")

    res = await AgentAssignerService.assign_agent(ticket_id="TCK-999", category="FATURA")
    print(f"[+] Assigned Agent: ID={res['agent_id']}, Name={res['agent_name']}, Score={res['assignment_score']}")
    print(f" -> Reason: {res['reason']}")

    assert res["agent_id"] is not None
    assert res["assignment_score"] > 0.0
    assert "FATURA" in res["reason"]
    print("[PASS] Agent assigner service tests passed!")

def test_fastapi_assign_route():
    print("\n==========================================")
    print(" SPRINT 6 FASTAPI POST /assign ROUTE TEST ")
    print("==========================================")

    client = TestClient(app)
    payload = {
        "ticket_id": "TCK-TEST-6001",
        "category": "SEBEKE"
    }

    response = client.post("/api/v1/ai/assign", json=payload)
    print(f"[+] HTTP Status Code: {response.status_code}")
    print(f" -> Body: {response.json()}")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["agent_id"] is not None
    assert body["data"]["assignment_score"] > 0.0
    print("[PASS] FastAPI POST /assign route tests passed!")

def main():
    test_scoring_formula()
    asyncio.run(test_assign_service())
    test_fastapi_assign_route()
    print("\n==========================================")
    print(" ALL SPRINT 6 AGENT ASSIGNMENT TESTS PASS ")
    print("==========================================")

if __name__ == "__main__":
    main()
