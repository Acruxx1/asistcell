from fastapi import APIRouter, HTTPException, status
from app.schemas import AssignRequest, AssignResponse, AssignResultData
from app.services.agent_assigner import AgentAssignerService

router = APIRouter(prefix="/api/v1/ai", tags=["Assignment"])

@router.post(
    "/assign",
    response_model=AssignResponse,
    status_code=status.HTTP_200_OK,
    summary="Talebine En Uygun Temsilci Ataması",
    description="Talep kategorisi için uzmanlık, aktif iş yükü ve müşteri performans puanına göre en yüksek skorlu temsilciyi belirler ve atar."
)
async def assign_agent_to_ticket(request_data: AssignRequest):
    try:
        result = await AgentAssignerService.assign_agent(
            ticket_id=request_data.ticket_id,
            category=request_data.category
        )

        return AssignResponse(
            success=True,
            data=AssignResultData(
                agent_id=result["agent_id"],
                agent_name=result["agent_name"],
                assignment_score=result["assignment_score"],
                reason=result["reason"]
            )
        )
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error during agent assignment: {str(err)}"
        )
