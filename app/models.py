from datetime import datetime
from typing import Optional
from sqlalchemy import String, Text, Float, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class AIPrediction(Base):
    __tablename__ = "ai_predictions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticket_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    input_text: Mapped[str] = mapped_column(Text, nullable=False)
    predicted_category: Mapped[str] = mapped_column(String(20), nullable=False)
    category_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    predicted_sentiment: Mapped[str] = mapped_column(String(20), nullable=False)
    predicted_priority: Mapped[str] = mapped_column(String(20), nullable=False)
    final_category: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    model_used: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    corrected_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    corrected_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    def __repr__(self) -> str:
        return f"<AIPrediction(ticket_id='{self.ticket_id}', category='{self.predicted_category}', sentiment='{self.predicted_sentiment}')>"
