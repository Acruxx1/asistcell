import asyncio
import httpx
from app.main import app

async def test_sprint7_accuracy_and_feedback():
    print("==========================================")
    print("  SPRINT 7 ACCURACY & FEEDBACK LOOP TEST  ")
    print("==========================================")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Step 1: Create a test prediction via POST /api/v1/ai/analyze
        analyze_payload = {
            "ticket_id": "TCK-ACC-7001",
            "title": "İnternet hızım çok yavaş",
            "description": "Evde 50 Mbps paketim var fakat 2 Mbps hız alıyorum."
        }
        print(f"[+] Creating test prediction via POST /analyze (Ticket: {analyze_payload['ticket_id']})...")
        res1 = await client.post("/api/v1/ai/analyze", json=analyze_payload)
        assert res1.status_code == 200
        b1 = res1.json()
        predicted_cat = b1["data"]["category"]
        print(f" -> Predicted Category: {predicted_cat}")

        # Step 2: Submit feedback correcting category to 'SEBEKE' via POST /api/v1/ai/feedback
        feedback_payload = {
            "ticket_id": "TCK-ACC-7001",
            "new_category": "SEBEKE",
            "changed_by": "AGENT-HUMAN-99"
        }
        print(f"\n[+] Submitting category feedback via POST /feedback (Corrected: SEBEKE)...")
        res2 = await client.post("/api/v1/ai/feedback", json=feedback_payload)
        print(f" -> Response Status: {res2.status_code}")
        print(f" -> Response Body: {res2.json()}")
        assert res2.status_code == 200
        b2 = res2.json()
        assert b2["success"] is True
        assert b2["data"]["corrected_category"] == "SEBEKE"
        assert "is_correct" in b2["data"]
        print(f"[PASS] Feedback processed successfully! IsCorrect={b2['data']['is_correct']}")

        # Step 3: Fetch accuracy metrics and category breakdown via GET /api/v1/ai/accuracy
        print(f"\n[+] Fetching system accuracy metrics via GET /accuracy...")
        res3 = await client.get("/api/v1/ai/accuracy")
        print(f" -> Response Status: {res3.status_code}")
        print(f" -> Response Body: {res3.json()}")
        assert res3.status_code == 200
        b3 = res3.json()
        assert b3["success"] is True
        data = b3["data"]
        assert "overall_accuracy" in data
        assert "total_predictions" in data
        assert "correct_predictions" in data
        assert "category_breakdown" in data
        assert data["total_predictions"] > 0
        print(f"[PASS] Overall Accuracy: {data['overall_accuracy']}% ({data['correct_predictions']}/{data['total_predictions']})")

        # Step 4: Verify non-existent ticket feedback returns 404
        bad_feedback = {
            "ticket_id": "TCK-NONEXISTENT-999",
            "new_category": "FATURA",
            "changed_by": "AGENT-99"
        }
        res4 = await client.post("/api/v1/ai/feedback", json=bad_feedback)
        assert res4.status_code == 404
        print(f"[PASS] Non-existent ticket feedback correctly returned 404 Not Found.")

    print("\n==========================================")
    print(" ALL SPRINT 7 ACCURACY & FEEDBACK TESTS PASS")
    print("==========================================")

def main():
    asyncio.run(test_sprint7_accuracy_and_feedback())

if __name__ == "__main__":
    main()
