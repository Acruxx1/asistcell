import sys
import json
from pathlib import Path

def test_all():
    print("==========================================")
    print("   SYSTEM COMPONENTS INTEGRATION TEST     ")
    print("==========================================")
    
    passed = 0
    total = 0

    # 1. Config Test
    total += 1
    try:
        from app.config import settings
        assert settings.PORT == 8003
        assert "postgresql" in settings.DATABASE_URL
        print("[PASS] 1. Config Component: PASS")
        passed += 1
    except Exception as e:
        print(f"[✘] 1. Config Component: FAIL ({e})")

    # 2. Database Models Test
    total += 1
    try:
        from app.models import AIPrediction
        from app.database import Base
        assert "ai_predictions" in Base.metadata.tables
        cols = Base.metadata.tables["ai_predictions"].columns.keys()
        assert "ticket_id" in cols
        assert "predicted_category" in cols
        print(f"[PASS] 2. Database Models Component: PASS (Columns: {len(cols)})")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 2. Database Models Component: FAIL ({e})")

    # 3. Schemas Validation Test
    total += 1
    try:
        from app.schemas import AnalyzeRequest, HealthCheckResponse, AssignRequest
        req = AnalyzeRequest(ticket_id="TCK-100", title="Test Title", description="Test Desc")
        assert req.ticket_id == "TCK-100"
        h = HealthCheckResponse(status="healthy", database="connected")
        assert h.status == "healthy"
        print("[PASS] 3. Schemas Component: PASS")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 3. Schemas Component: FAIL ({e})")

    # 4. FastAPI Routes & App Registration Test
    total += 1
    try:
        from fastapi.testclient import TestClient
        from app.main import app
        client = TestClient(app)
        res = client.get("/")
        assert res.status_code == 200
        assert res.json()["service"] == "AsistCell AI Service"
        res_analyze = client.post("/api/v1/ai/analyze", json={})
        assert res_analyze.status_code == 422
        print(f"[PASS] 4. FastAPI App & Routes Component: PASS (Health, Root & Analyze routes OK)")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 4. FastAPI App & Routes Component: FAIL ({type(e).__name__}: {e})")

    # 5. Dataset Files Test
    total += 1
    try:
        base_dir = Path(__file__).resolve().parent.parent
        data_dir = base_dir / "data"
        raw_file = data_dir / "raw_dataset.jsonl"
        assert raw_file.exists()
        with open(raw_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        assert len(lines) == 750
        print(f"[PASS] 5. Synthetic Dataset Component: PASS (Lines: {len(lines)})")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 5. Synthetic Dataset Component: FAIL ({e})")

    print("\n------------------------------------------")
    print(f"RESULTS: {passed}/{total} components passed successfully!")
    print("------------------------------------------")

if __name__ == "__main__":
    test_all()
