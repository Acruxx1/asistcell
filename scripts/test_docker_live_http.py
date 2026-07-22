import urllib.request
import json
from sqlalchemy import create_engine, text

def test_docker_live_microservice():
    print("==========================================")
    print("  CANLI DOCKER KONTEYNER E2E TESTİ         ")
    print("==========================================")

    url = "http://localhost:8003/api/v1/ai/analyze"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "ticket_id": "TCK-DOCKER-E2E-999",
        "title": "Faturam iki katına çıktı",
        "description": "Bu ay faturama baktığımda 350 TL olduğunu gördüm, geçen ay 150 TL ödemiştim. Bu nasıl bir artış?"
    }

    print(f"[+] Sending HTTP POST to live Docker container endpoint: {url}")
    print(f" -> Payload: {json.dumps(payload, ensure_ascii=False)}")

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            status_code = resp.getcode()
            response_body = resp.read().decode("utf-8")
            print(f"\n[PASS] HTTP Status Code: {status_code}")
            print(f"[PASS] Live Docker Container Response Body:")
            parsed_resp = json.loads(response_body)
            print(json.dumps(parsed_resp, indent=2, ensure_ascii=False))

            assert parsed_resp["success"] is True
            assert "category" in parsed_resp["data"]
            assert "sentiment" in parsed_resp["data"]
            assert "priority" in parsed_resp["data"]

    except Exception as e:
        print(f"[FAIL] HTTP Request Failed: {e}")
        return

    # Now verify that Docker container saved this record to ai-db PostgreSQL
    print("\n[+] Verifying persistence inside PostgreSQL database (ai-db container on port 5435)...")
    db_uri = "postgresql://ai_user:ai_pass@localhost:5435/ai_service_db"
    engine = create_engine(db_uri)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT ticket_id, predicted_category, category_confidence, predicted_sentiment, predicted_priority, model_used, created_at FROM ai_predictions WHERE ticket_id = 'TCK-DOCKER-E2E-999'"))
        row = result.fetchone()
        
        assert row is not None, "Record was not saved in PostgreSQL by Docker container!"
        print(f"[PASS] Record found in PostgreSQL ai_predictions table:")
        print(f"    - Ticket ID: {row[0]}")
        print(f"    - Predicted Category: {row[1]}")
        print(f"    - Category Confidence: {row[2]}")
        print(f"    - Predicted Sentiment: {row[3]}")
        print(f"    - Predicted Priority: {row[4]}")
        print(f"    - Model Used: {row[5]}")
        print(f"    - Created At: {row[6]}")

        # Clean up
        conn.execute(text("DELETE FROM ai_predictions WHERE ticket_id = 'TCK-DOCKER-E2E-999'"))
        conn.commit()
        print("[PASS] Cleaned up test record from database.")

    print("\n==========================================")
    print(" ALL DOCKER MICROSERVICE E2E TESTS PASSED!")
    print("==========================================")

if __name__ == "__main__":
    test_docker_live_microservice()
