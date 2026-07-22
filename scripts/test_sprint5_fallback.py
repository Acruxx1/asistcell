import asyncio
from unittest.mock import patch
from app.services.classifier import ClassifierOrchestrator
from app.services.llm_classifier import LLMClassificationError

async def test_sprint5_orchestration():
    print("==========================================")
    print("    SPRINT 5 ORCHESTRATOR & FALLBACK TEST  ")
    print("==========================================")

    # 1. Test Scenario A: Primary LLM succeeds with high confidence
    print("[+] Test Scenario A: Primary LLM Success...")
    res_a = await ClassifierOrchestrator.classify("Fatura Şikayeti", "Faturam bu ay 350 TL geldi, geçen ay 150 TL ödemiştim.")
    assert res_a["category"] in {"FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL", "BELIRSIZ"}
    assert res_a["model_used"] in {"llm-8b", "bert-finetuned"}
    print(f"[PASS] Scenario A Result: Category={res_a['category']}, Model={res_a['model_used']}")

    # 2. Test Scenario B: LLM Fails/Timeout -> Automatic BERTurk Fallback
    print("\n[+] Test Scenario B: LLM Unavailable -> BERTurk Fallback...")
    with patch("app.services.llm_classifier.LLMClassifierService.classify", side_effect=LLMClassificationError("Connection timeout")):
        res_b = await ClassifierOrchestrator.classify("İnternet Kesintisi", "Evde internet 3 gündür hiç çekmiyor.")
        assert res_b["model_used"] == "bert-finetuned"
        print(f"[PASS] Scenario B Result: Category={res_b['category']}, Confidence={res_b['category_confidence']}, Model={res_b['model_used']}")

    # 3. Test Scenario C: LLM Low Confidence (< 0.60) -> Fallback to BERTurk
    print("\n[+] Test Scenario C: LLM Low Confidence -> BERTurk Fallback...")
    low_conf_llm = {
        "category": "SEBEKE",
        "category_confidence": 0.40,
        "sentiment": "NOTR",
        "priority": "ORTA",
        "model_used": "llm-8b"
    }
    with patch("app.services.llm_classifier.LLMClassifierService.classify", return_value=low_conf_llm):
        res_c = await ClassifierOrchestrator.classify("Belirsiz Konu", "Rastgele bir cümle metni.")
        assert res_c["model_used"] == "bert-finetuned"
        print(f"[PASS] Scenario C Result: Category={res_c['category']}, Model={res_c['model_used']}")

    # 4. Test Scenario D: FastAPI Route & DB Persistence Integration
    print("\n[+] Test Scenario D: FastAPI Route Integration...")
    from fastapi.testclient import TestClient
    from app.main import app
    client = TestClient(app)

    payload = {
        "ticket_id": "TCK-SPRINT5-001",
        "title": "Faturam iki katına çıktı",
        "description": "Bu ay faturama baktığımda 350 TL olduğunu gördüm, geçen ay 150 TL ödemiştim. Bu nasıl bir zam!"
    }
    res_d = client.post("/api/v1/ai/analyze", json=payload)
    assert res_d.status_code == 200
    body = res_d.json()
    assert body["success"] is True
    assert "category" in body["data"]
    assert body["data"]["model_used"] in {"llm-8b", "bert-finetuned"}
    print(f"[PASS] Scenario D FastAPI Route Result: Status=200, Category={body['data']['category']}, Model={body['data']['model_used']}")

    print("\n==========================================")
    print(" ALL SPRINT 5 ORCHESTRATOR TESTS PASSED! ")
    print("==========================================")

def main():
    asyncio.run(test_sprint5_orchestration())

if __name__ == "__main__":
    main()
