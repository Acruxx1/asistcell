from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import AIPrediction
from app.schemas import AnalyzeRequest, AnalyzeResponse, AnalyzeResultData
from app.services.llm_classifier import LLMClassifierService, LLMClassificationError

router = APIRouter(prefix="/api/v1/ai", tags=["Analysis"])

@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    status_code=status.HTTP_200_OK,
    summary="Talep Kategorisi, Sentiment ve Öncelik Analizi",
    description="Müşteri talebini LLM ile analiz eder, iş kurallarını uygular ve tahmini veritabanına kaydeder."
)
async def analyze_ticket(
    request_data: AnalyzeRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        # 1. Primary Model: Classify via 8B LLM
        result = await LLMClassifierService.classify(
            title=request_data.title,
            description=request_data.description
        )

        input_text = f"{request_data.title} - {request_data.description}"

        # 2. Database Persistence: Check if ticket_id already exists
        stmt = select(AIPrediction).where(AIPrediction.ticket_id == request_data.ticket_id)
        res = await db.execute(stmt)
        existing_record = res.scalar_one_or_none()

        if existing_record:
            # Update existing prediction record
            existing_record.input_text = input_text
            existing_record.predicted_category = result["category"]
            existing_record.category_confidence = result["category_confidence"]
            existing_record.predicted_sentiment = result["sentiment"]
            existing_record.predicted_priority = result["priority"]
            existing_record.model_used = result["model_used"]
            existing_record.is_correct = True
        else:
            # Create new prediction record
            new_record = AIPrediction(
                ticket_id=request_data.ticket_id,
                input_text=input_text,
                predicted_category=result["category"],
                category_confidence=result["category_confidence"],
                predicted_sentiment=result["sentiment"],
                predicted_priority=result["priority"],
                model_used=result["model_used"],
                is_correct=True
            )
            db.add(new_record)

        await db.commit()

        return AnalyzeResponse(
            success=True,
            data=AnalyzeResultData(
                category=result["category"],
                category_confidence=result["category_confidence"],
                sentiment=result["sentiment"],
                priority=result["priority"],
                model_used=result["model_used"]
            )
        )

    except LLMClassificationError as llm_err:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"LLM Classification failed: {str(llm_err)}"
        )
    except Exception as err:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error during ticket analysis: {str(err)}"
        )
