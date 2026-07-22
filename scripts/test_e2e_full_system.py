import asyncio
import httpx
from app.main import app

async def run_master_e2e_test():
    print("==========================================")
    print("   MASTER E2E FULL SYSTEM INTEGRATION TEST")
    print("==========================================")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:

        # 1. Test GET /health
        print("\n[STEP 1] Testing GET /health...")
        r_health = await client.get("/api/v1/ai/health")
        assert r_health.status_code == 200
        print(f" [PASS] Health Response: {r_health.json()}")

        # 2. Test POST /analyze (Ticket 1)
        print("\n[STEP 2] Testing POST /analyze (Ticket 1)...")
        payload1 = {
            "ticket_id": "TCK-MASTER-001",
            "title": "Fatura Tutarı Yüksek",
            "description": "Faturam bu ay 350 TL geldi, fazladan ücret çekilmiş."
        }
        r_ana1 = await client.post("/api/v1/ai/analyze", json=payload1)
        assert r_ana1.status_code == 200
        b_ana1 = r_ana1.json()
        assert b_ana1["success"] is True
        category1 = b_ana1["data"]["category"]
        print(f" [PASS] Analyze Ticket 1: Category={category1}, Sentiment={b_ana1['data']['sentiment']}, Model={b_ana1['data']['model_used']}")

        # 3. Test POST /assign (Assign Ticket 1)
        print("\n[STEP 3] Testing POST /assign (Assigning Ticket 1)...")
        payload_assign = {
            "ticket_id": "TCK-MASTER-001",
            "category": category1
        }
        r_ass = await client.post("/api/v1/ai/assign", json=payload_assign)
        assert r_ass.status_code == 200
        b_ass = r_ass.json()
        assert b_ass["success"] is True
        print(f" [PASS] Agent Assigned: ID={b_ass['data']['agent_id']}, Name={b_ass['data']['agent_name']}, Score={b_ass['data']['assignment_score']}")

        # 4. Test POST /feedback (Submitting Human Feedback)
        print("\n[STEP 4] Testing POST /feedback (Submitting Correction)...")
        payload_fb = {
            "ticket_id": "TCK-MASTER-001",
            "new_category": category1,
            "changed_by": "SUPERVISOR-TEST"
        }
        r_fb = await client.post("/api/v1/ai/feedback", json=payload_fb)
        assert r_fb.status_code == 200
        b_fb = r_fb.json()
        assert b_fb["success"] is True
        print(f" [PASS] Feedback Recorded: IsCorrect={b_fb['data']['is_correct']}")

        # 5. Test GET /accuracy (System Metrics)
        print("\n[STEP 5] Testing GET /accuracy (System Metrics)...")
        r_acc = await client.get("/api/v1/ai/accuracy")
        assert r_acc.status_code == 200
        b_acc = r_acc.json()
        assert b_acc["success"] is True
        metrics = b_acc["data"]
        print(f" [PASS] Accuracy Metrics: Overall={metrics['overall_accuracy']}%, Total={metrics['total_predictions']}, Correct={metrics['correct_predictions']}")

    print("\n==========================================")
    print(" MASTER E2E FULL SYSTEM TESTS PASSED!    ")
    print("==========================================")

def main():
    asyncio.run(run_master_e2e_test())

if __name__ == "__main__":
    main()
