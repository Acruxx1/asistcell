from app.services.llm_classifier import LLMClassifierService, LLMClassificationError

def test_json_extractor():
    print("[+] Testing JSON Extractor...")
    # Test case 1: Pure JSON
    res1 = LLMClassifierService._extract_json('{"category": "FATURA", "category_confidence": 0.9, "sentiment": "OFKELI"}')
    assert res1["category"] == "FATURA"

    # Test case 2: Markdown wrapped JSON
    markdown_text = """Burada talep analizi yapılmıştır:
```json
{
  "category": "SEBEKE",
  "category_confidence": 0.85,
  "sentiment": "NOTR"
}
```
Umarım yardımcı olmuştur."""
    res2 = LLMClassifierService._extract_json(markdown_text)
    assert res2["category"] == "SEBEKE"
    print("[PASS] JSON Extractor PASS!")

def test_business_rules():
    print("[+] Testing Business Rules...")
    # Rule 1: Normal High Confidence & OFKELI Sentiment -> YUKSEK priority
    r1 = LLMClassifierService.apply_business_rules({
        "category": "FATURA",
        "category_confidence": 0.95,
        "sentiment": "OFKELI"
    })
    assert r1["category"] == "FATURA"
    assert r1["priority"] == "YUKSEK"

    # Rule 2: Low Confidence (< 0.60) -> category becomes BELIRSIZ, priority becomes ORTA
    r2 = LLMClassifierService.apply_business_rules({
        "category": "SEBEKE",
        "category_confidence": 0.45,
        "sentiment": "OFKELI"
    })
    assert r2["category"] == "BELIRSIZ"
    assert r2["priority"] == "ORTA"

    # Rule 3: NOTR Sentiment & High Confidence -> ORTA priority
    r3 = LLMClassifierService.apply_business_rules({
        "category": "TARIFE",
        "category_confidence": 0.88,
        "sentiment": "NOTR"
    })
    assert r3["category"] == "TARIFE"
    assert r3["priority"] == "ORTA"
    print("[PASS] Business Rules PASS!")

def test_analyze_route():
    print("[+] Testing POST /api/v1/ai/analyze route registration...")
    from fastapi.testclient import TestClient
    from app.main import app
    client = TestClient(app)

    # Test route exists (sending invalid payload should return 422 Unprocessable Entity)
    res = client.post("/api/v1/ai/analyze", json={})
    assert res.status_code == 422
    print("[PASS] POST /api/v1/ai/analyze route registration PASS!")

if __name__ == "__main__":
    print("==========================================")
    print("      SPRINT 2 LLM CLASSIFIER TEST       ")
    print("==========================================")
    test_json_extractor()
    test_business_rules()
    test_analyze_route()
    print("==========================================")
    print("ALL SPRINT 2 UNIT & INTEGRATION TESTS PASSED!")
    print("==========================================")
