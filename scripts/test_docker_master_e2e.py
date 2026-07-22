import sys
import time
import httpx
import asyncpg
import asyncio
from typing import Dict, Any

DOCKER_API_BASE_URL = "http://localhost:8003/api/v1/ai"
POSTGRES_DB_URL = "postgresql://ai_user:ai_pass@localhost:5435/ai_service_db"

async def test_live_postgres_persistence(ticket_id: str) -> Dict[str, Any]:
    """Connects directly to live PostgreSQL container ai-db on port 5435 and verifies persistence."""
    conn = await asyncpg.connect(POSTGRES_DB_URL)
    try:
        row = await conn.fetchrow(
            "SELECT ticket_id, predicted_category, category_confidence, predicted_sentiment, predicted_priority, model_used, is_correct, created_at FROM ai_predictions WHERE ticket_id = $1",
            ticket_id
        )
        return dict(row) if row else {}
    finally:
        await conn.close()

def run_docker_master_test():
    print("==========================================")
    print("   CANLI DOCKER E2E TÜM SİSTEM TESTİ       ")
    print("==========================================")

    client = httpx.Client(base_url=DOCKER_API_BASE_URL, timeout=10.0)

    # 1. GET /health (with retry loop for container startup)
    print("\n[TEST 1] CANLI DOCKER SAĞLIK KONTROLÜ (GET /health)...")
    resp1 = None
    for attempt in range(1, 10):
        try:
            resp1 = client.get("/health")
            if resp1.status_code == 200:
                break
        except Exception:
            time.sleep(1.0)
    
    assert resp1 is not None and resp1.status_code == 200
    print(f" -> Status Code: {resp1.status_code}")
    print(f" -> Response: {resp1.json()}")
    assert resp1.json()["status"] == "healthy"
    assert resp1.json()["database"] == "connected"
    print("[PASS] GET /health başarılı!")

    # 2. POST /analyze
    print("\n[TEST 2] CANLI DOCKER TALEP ANALİZİ (POST /analyze)...")
    ticket_id = "TCK-DOCKER-FINAL-101"
    analyze_payload = {
        "ticket_id": ticket_id,
        "title": "Faturam çok yüksek geldi",
        "description": "Geçen ay 100 TL olan faturam bu ay 300 TL geldi, incelenmesini istiyorum."
    }
    resp2 = client.post("/analyze", json=analyze_payload)
    print(f" -> Status Code: {resp2.status_code}")
    print(f" -> Response Body: {resp2.json()}")
    assert resp2.status_code == 200
    b2 = resp2.json()
    assert b2["success"] is True
    cat = b2["data"]["category"]
    print(f"[PASS] POST /analyze başarılı! Kategori: {cat}, Sentiment: {b2['data']['sentiment']}, Model: {b2['data']['model_used']}")

    # 3. DB Persistence Check
    print("\n[TEST 3] POSTGRESQL VERİTABANI KAYIT DOĞRULAMASI (ai-db container)...")
    db_row = asyncio.run(test_live_postgres_persistence(ticket_id))
    print(f" -> Veritabanı Kaydı: Ticket={db_row.get('ticket_id')}, Cat={db_row.get('predicted_category')}, Conf={db_row.get('category_confidence')}, Model={db_row.get('model_used')}")
    assert db_row.get("ticket_id") == ticket_id
    assert db_row.get("predicted_category") == cat
    print("[PASS] PostgreSQL kaydı doğrulandı!")

    # 4. POST /assign
    print("\n[TEST 4] CANLI DOCKER AKILLI TEMSİLCİ ATAMASI (POST /assign)...")
    assign_payload = {
        "ticket_id": ticket_id,
        "category": cat
    }
    resp4 = client.post("/assign", json=assign_payload)
    print(f" -> Status Code: {resp4.status_code}")
    print(f" -> Response Body: {resp4.json()}")
    assert resp4.status_code == 200
    b4 = resp4.json()
    assert b4["success"] is True
    assert b4["data"]["agent_id"] is not None
    print(f"[PASS] POST /assign başarılı! Atanan Temsilci: {b4['data']['agent_name']} (Skor: {b4['data']['assignment_score']})")

    # 5. POST /feedback
    print("\n[TEST 5] CANLI DOCKER KATEGORİ GERİBİLDİRİMİ (POST /feedback)...")
    feedback_payload = {
        "ticket_id": ticket_id,
        "new_category": cat,
        "changed_by": "SUPERVISOR-DOCKER"
    }
    resp5 = client.post("/feedback", json=feedback_payload)
    print(f" -> Status Code: {resp5.status_code}")
    print(f" -> Response Body: {resp5.json()}")
    assert resp5.status_code == 200
    b5 = resp5.json()
    assert b5["success"] is True
    assert b5["data"]["is_correct"] is True
    print("[PASS] POST /feedback başarılı!")

    # 6. GET /accuracy
    print("\n[TEST 6] CANLI DOCKER DOĞRULUK METRİKLERİ (GET /accuracy)...")
    resp6 = client.get("/accuracy")
    print(f" -> Status Code: {resp6.status_code}")
    print(f" -> Response Body: {resp6.json()}")
    assert resp6.status_code == 200
    b6 = resp6.json()
    assert b6["success"] is True
    print(f"[PASS] GET /accuracy başarılı! Genel Doğruluk Oranı: %{b6['data']['overall_accuracy']}")

    print("\n==========================================")
    print(" CANLI DOCKER TÜM SİSTEM TESTLERİ BAŞARILI!")
    print("==========================================")

if __name__ == "__main__":
    run_docker_master_test()
