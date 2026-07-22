from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

# Base Generic Response
class StandardResponse(BaseModel):
    success: bool = True
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

# Health Check Schemas
class HealthCheckResponse(BaseModel):
    status: str
    database: str
    version: str = "1.0.0"

# Analyze Ticket Schemas
class AnalyzeRequest(BaseModel):
    ticket_id: str = Field(..., example="TCK-2026-000123")
    title: str = Field(..., example="Faturam iki katına çıktı")
    description: str = Field(..., example="Bu ay faturama baktığımda 350 TL olduğunu gördüm.")

class AnalyzeResultData(BaseModel):
    category: str
    category_confidence: float
    sentiment: str
    priority: str
    model_used: str

class AnalyzeResponse(BaseModel):
    success: bool = True
    data: AnalyzeResultData

# Agent Assignment Schemas
class AssignRequest(BaseModel):
    ticket_id: str = Field(..., example="TCK-2026-000123")
    category: str = Field(..., example="FATURA")

class AssignResultData(BaseModel):
    agent_id: Optional[str] = None
    agent_name: Optional[str] = None
    assignment_score: float
    reason: str

class AssignResponse(BaseModel):
    success: bool = True
    data: AssignResultData

# Feedback Schemas
class FeedbackRequest(BaseModel):
    ticket_id: str = Field(..., example="TCK-2026-000123")
    new_category: str = Field(..., example="SEBEKE")
    changed_by: str = Field(..., example="550e8400-e29b-41d4-a716-446655440000")

# Accuracy Tracker Schemas
class CategoryBreakdownItem(BaseModel):
    total: int
    correct: int
    accuracy: float

class AccuracyData(BaseModel):
    overall_accuracy: float
    total_predictions: int
    correct_predictions: int
    category_breakdown: Optional[Dict[str, CategoryBreakdownItem]] = None

class AccuracyResponse(BaseModel):
    success: bool = True
    data: AccuracyData
