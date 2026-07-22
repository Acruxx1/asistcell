import logging
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import AIPrediction

logger = logging.getLogger("assistcell.accuracy_tracker")

class AccuracyTrackerService:
    """Service to process category corrections and compute real-time model accuracy metrics."""

    @classmethod
    async def process_feedback(
        cls,
        db: AsyncSession,
        ticket_id: str,
        new_category: str,
        changed_by: str
    ) -> Dict[str, Any]:
        """Processes human agent or system feedback correcting a ticket category.

        Updates the prediction record's correctness status (is_correct = predicted_category == new_category).
        """
        clean_new_category = new_category.upper().strip()

        stmt = select(AIPrediction).where(AIPrediction.ticket_id == ticket_id)
        res = await db.execute(stmt)
        record: Optional[AIPrediction] = res.scalar_one_or_none()

        if not record:
            raise ValueError(f"Prediction record with ticket_id '{ticket_id}' not found.")

        old_predicted_category = record.predicted_category.upper()
        is_correct = (old_predicted_category == clean_new_category)

        # Update prediction correctness in database
        record.is_correct = is_correct
        await db.commit()

        logger.info(
            f"[+] Feedback recorded for {ticket_id} by {changed_by}: "
            f"Predicted='{old_predicted_category}', Corrected='{clean_new_category}', IsCorrect={is_correct}"
        )

        return {
            "ticket_id": ticket_id,
            "predicted_category": old_predicted_category,
            "corrected_category": clean_new_category,
            "is_correct": is_correct,
            "changed_by": changed_by
        }

    @classmethod
    async def get_accuracy_metrics(cls, db: AsyncSession) -> Dict[str, Any]:
        """Computes overall model accuracy and detailed category breakdown."""
        stmt = select(AIPrediction)
        res = await db.execute(stmt)
        records = res.scalars().all()

        total_predictions = len(records)
        if total_predictions == 0:
            return {
                "overall_accuracy": 0.0,
                "total_predictions": 0,
                "correct_predictions": 0,
                "category_breakdown": {}
            }

        correct_predictions = sum(1 for r in records if r.is_correct)
        overall_accuracy = round((correct_predictions / total_predictions) * 100.0, 2)

        # Category Breakdown Calculation
        categories = ["FATURA", "SEBEKE", "CIHAZ", "TARIFE", "IPTAL", "BELIRSIZ"]
        breakdown = {cat: {"total": 0, "correct": 0, "accuracy": 0.0} for cat in categories}

        for r in records:
            cat = r.predicted_category.upper() if r.predicted_category else "BELIRSIZ"
            if cat not in breakdown:
                breakdown[cat] = {"total": 0, "correct": 0, "accuracy": 0.0}

            breakdown[cat]["total"] += 1
            if r.is_correct:
                breakdown[cat]["correct"] += 1

        # Calculate accuracy percentage per category
        for cat, stats in breakdown.items():
            if stats["total"] > 0:
                stats["accuracy"] = round((stats["correct"] / stats["total"]) * 100.0, 2)
            else:
                stats["accuracy"] = 0.0

        return {
            "overall_accuracy": overall_accuracy,
            "total_predictions": total_predictions,
            "correct_predictions": correct_predictions,
            "category_breakdown": breakdown
        }
