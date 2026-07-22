import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, delete
from app.config import settings
from app.database import Base
from app.models import AIPrediction

async def test_db_persistence():
    print("==========================================")
    print("      DATABASE PERSISTENCE TEST           ")
    print("==========================================")

    # Use settings DATABASE_URL (localhost:5435)
    db_url = settings.DATABASE_URL
    print(f"[+] Connecting to PostgreSQL at: {db_url}")

    engine = create_async_engine(db_url, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    # 1. Create tables if not existing
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[PASS] Table schema verification / creation: PASS")

    test_ticket_id = "TEST-DB-VERIFY-001"

    async with async_session() as session:
        # Clean up any leftover test data
        await session.execute(delete(AIPrediction).where(AIPrediction.ticket_id == test_ticket_id))
        await session.commit()

        # 2. Insert mock prediction record
        print(f"[+] Inserting mock prediction for ticket '{test_ticket_id}'...")
        new_record = AIPrediction(
            ticket_id=test_ticket_id,
            input_text="Faturam 350 TL geldi, geçen ay 150 TL ödemiştim! Bu nasıl bir fiyat artışı?",
            predicted_category="FATURA",
            category_confidence=0.96,
            predicted_sentiment="OFKELI",
            predicted_priority="YUKSEK",
            model_used="llm-8b-trendyol",
            is_correct=True
        )
        session.add(new_record)
        await session.commit()
        print("[PASS] Record insertion: PASS")

        # 3. Query record back and verify data integrity
        print(f"[+] Fetching record '{test_ticket_id}' back from PostgreSQL...")
        stmt = select(AIPrediction).where(AIPrediction.ticket_id == test_ticket_id)
        result = await session.execute(stmt)
        record = result.scalar_one_or_none()

        assert record is not None, "Record not found in database!"
        assert record.ticket_id == test_ticket_id
        assert record.predicted_category == "FATURA"
        assert record.category_confidence == 0.96
        assert record.predicted_sentiment == "OFKELI"
        assert record.predicted_priority == "YUKSEK"
        assert record.model_used == "llm-8b-trendyol"
        assert record.is_correct is True

        print(f"[PASS] Retrieved Record: Ticket={record.ticket_id}, Category={record.predicted_category}, Confidence={record.category_confidence}, Sentiment={record.predicted_sentiment}, Priority={record.predicted_priority}")

        # 4. Clean up test record
        await session.execute(delete(AIPrediction).where(AIPrediction.ticket_id == test_ticket_id))
        await session.commit()
        print("[PASS] Cleanup test record: PASS")

    await engine.dispose()
    print("==========================================")
    print("   DATABASE INTEGRITY & PERSISTENCE PASS  ")
    print("==========================================")

if __name__ == "__main__":
    asyncio.run(test_db_persistence())
