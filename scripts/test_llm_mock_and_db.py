import asyncio
import json
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, delete
from app.config import settings
from app.database import Base
from app.models import AIPrediction
from app.services.llm_classifier import LLMClassifierService
from app.services.gguf_llm_runner import GGUFLLMRunner

def test_mock_llm_classification():
    print("\n==========================================")
    print(" 1. MOCK DATA LLM CLASSIFICATION TEST     ")
    print("==========================================")

    # 5 Mock Customer Tickets representing different categories & sentiments
    mock_tickets = [
        {
            "ticket_id": "TCK-MOCK-001",
            "title": "Faturam iki katına çıktı",
            "description": "Faturam bu ay 350 TL geldi, geçen ay 150 TL ödemiştim. Bu nasıl bir zam, kabul etmiyorum!"
        },
        {
            "ticket_id": "TCK-MOCK-002",
            "title": "İnternet çok hızlı harika",
            "description": "İnternetiniz o kadar hızlı ki bir sayfayı açmak için 5 dakika bekliyorum, harika gerçekten."
        },
        {
            "ticket_id": "TCK-MOCK-003",
            "title": "Garanti ve Ekran Arızası",
            "description": "Telefonun ekranı karardı, yetkili servis garanti kapsamında inceleyebilir mi?"
        },
        {
            "ticket_id": "TCK-MOCK-004",
            "title": "Tarife Değişikliği Sorgulama",
            "description": "Paketimi bir üst tarifeye yükseltmek istiyorum, ek ücret öder miyim?"
        },
        {
            "ticket_id": "TCK-MOCK-005",
            "title": "Abonelik Sonlandırma İptal",
            "description": "Hattımı tamamen kapatmak ve iptal etmek istiyorum. Cayma bedeli nedir?"
        }
    ]

    runner = GGUFLLMRunner()

    for idx, ticket in enumerate(mock_tickets, 1):
        prompt = LLMClassifierService.PROMPT_TEMPLATE.format(
            title=ticket["title"],
            description=ticket["description"]
        )
        
        raw_response = runner.generate(prompt, mock=True)
        parsed_data = LLMClassifierService._extract_json(raw_response)
        result = LLMClassifierService.apply_business_rules(parsed_data)

        print(f"\n[Ticket #{idx}] {ticket['ticket_id']}: '{ticket['title']}'")
        print(f" -> Result: Category={result['category']}, Confidence={result['category_confidence']}, Sentiment={result['sentiment']}, Priority={result['priority']}, Model={result['model_used']}")

        # Validate structure
        assert result["category"] in {"FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL", "BELIRSIZ"}
        assert result["sentiment"] in {"OFKELI", "NOTR", "MEMNUN"}
        assert result["priority"] in {"YUKSEK", "ORTA"}

    print("\n[PASS] Mock Data LLM Classification Test: ALL 5 MOCK TICKETS PASSED!")

async def test_database_integrity():
    print("\n==========================================")
    print(" 2. POSTGRESQL DATABASE PERSISTENCE TEST  ")
    print("==========================================")

    db_url = settings.DATABASE_URL
    print(f"[+] Connecting to PostgreSQL DB at: {db_url}")

    engine = create_async_engine(db_url, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    # 1. Init schema (catch if already existing)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as e:
        print(f"[i] Table already exists or initialized: {e}")

    test_id = "TCK-DB-TEST-777"

    async with async_session() as session:
        # Clean up existing test row if any
        await session.execute(delete(AIPrediction).where(AIPrediction.ticket_id == test_id))
        await session.commit()

        # 2. Write Data to DB
        print(f"[+] Writing mock prediction record '{test_id}' to PostgreSQL...")
        prediction_record = AIPrediction(
            ticket_id=test_id,
            input_text="Faturam iki katına çıktı - 350 TL geldi",
            predicted_category="FATURA",
            category_confidence=0.95,
            predicted_sentiment="OFKELI",
            predicted_priority="YUKSEK",
            model_used="llm-8b-trendyol",
            is_correct=True
        )
        session.add(prediction_record)
        await session.commit()
        print(" -> Data successfully written and committed to database.")

        # 3. Read Data Back from DB
        print(f"[+] Fetching prediction record '{test_id}' back from PostgreSQL...")
        stmt = select(AIPrediction).where(AIPrediction.ticket_id == test_id)
        result = await session.execute(stmt)
        record = result.scalar_one_or_none()

        assert record is not None, "FAILED: Record was not found in DB!"
        assert record.ticket_id == test_id
        assert record.predicted_category == "FATURA"
        assert record.category_confidence == 0.95
        assert record.predicted_sentiment == "OFKELI"
        assert record.predicted_priority == "YUKSEK"
        assert record.model_used == "llm-8b-trendyol"

        print(f" -> DB Verification SUCCESS:")
        print(f"    - ID: {record.id}")
        print(f"    - Ticket: {record.ticket_id}")
        print(f"    - Text: {record.input_text}")
        print(f"    - Category: {record.predicted_category}")
        print(f"    - Confidence: {record.category_confidence}")
        print(f"    - Sentiment: {record.predicted_sentiment}")
        print(f"    - Priority: {record.predicted_priority}")
        print(f"    - Model Used: {record.model_used}")
        print(f"    - Created At: {record.created_at}")

        # 4. Clean up
        await session.execute(delete(AIPrediction).where(AIPrediction.ticket_id == test_id))
        await session.commit()
        print(" -> Cleanup complete.")

    await engine.dispose()
    print("\n[PASS] PostgreSQL Database Persistence Test: READ/WRITE INTEGRITY 100% OK!")

def main():
    test_mock_llm_classification()
    asyncio.run(test_database_integrity())

if __name__ == "__main__":
    main()
