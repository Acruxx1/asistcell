from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import (
    FeedbackRequest,
    StandardResponse,
    AccuracyResponse,
    AccuracyData,
    CategoryBreakdownItem
)
from app.services.accuracy_tracker import AccuracyTrackerService

router = APIRouter(prefix="/api/v1/ai", tags=["Accuracy & Feedback"])

@router.post(
    "/feedback",
    response_model=StandardResponse,
    status_code=status.HTTP_200_OK,
    summary="Kategori Düzeltme Geribildirimi Alma",
    description="Müşteri temsilcisinin bir talebin kategorisini düzeltmesini kaydeder ve veritabanındaki tahmin doğruluğunu günceller."
)
async def submit_feedback(
    request_data: FeedbackRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await AccuracyTrackerService.process_feedback(
            db=db,
            ticket_id=request_data.ticket_id,
            new_category=request_data.new_category,
            changed_by=request_data.changed_by
        )
        return StandardResponse(
            success=True,
            data=result,
            message="Kategori geribildirimi başarıyla işlendi ve tahmin doğruluğu güncellendi."
        )
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(val_err)
        )
    except Exception as err:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error processing feedback: {str(err)}"
        )

@router.get(
    "/accuracy",
    response_model=AccuracyResponse,
    status_code=status.HTTP_200_OK,
    summary="Genel Doğruluk Oranı ve Kategori Bazlı Kırılım",
    description="Sistemdeki tüm AI tahminlerinin genel başarı yüzdesini ve kategori bazlı detay kırılım verilerini sunar."
)
async def get_accuracy_metrics(
    db: AsyncSession = Depends(get_db)
):
    try:
        metrics = await AccuracyTrackerService.get_accuracy_metrics(db=db)

        # Convert dictionary to Pydantic CategoryBreakdownItem schema format
        breakdown_data = {}
        for cat, stats in metrics.get("category_breakdown", {}).items():
            breakdown_data[cat] = CategoryBreakdownItem(
                total=stats["total"],
                correct=stats["correct"],
                accuracy=stats["accuracy"]
            )

        return AccuracyResponse(
            success=True,
            data=AccuracyData(
                overall_accuracy=metrics["overall_accuracy"],
                total_predictions=metrics["total_predictions"],
                correct_predictions=metrics["correct_predictions"],
                category_breakdown=breakdown_data
            )
        )
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error fetching accuracy metrics: {str(err)}"
        )
