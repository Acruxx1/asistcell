from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db
from app.schemas import HealthCheckResponse

router = APIRouter(prefix="/api/v1/ai", tags=["Health"])

@router.get(
    "/health",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="AI Microservice Sağlık Kontrolü",
    description="Servis ve PostgreSQL veritabanı bağlantı durumunu kontrol eder."
)
async def health_check(db: AsyncSession = Depends(get_db)):
    db_status = "disconnected"
    try:
        result = await db.execute(text("SELECT 1"))
        if result.scalar() == 1:
            db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return HealthCheckResponse(
        status="healthy" if db_status == "connected" else "degraded",
        database=db_status,
        version="1.0.0"
    )
