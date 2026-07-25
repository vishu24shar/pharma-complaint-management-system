from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.complaint import DashboardMetrics
from app.services.ai_service import AIService
from app.services.complaint_service import ComplaintService

router = APIRouter()


@router.post("/complaints/{complaint_id}/analyze")
def reanalyze_complaint(
    complaint_id: UUID,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    complaint = ComplaintService.get(db, complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    background_tasks.add_task(AIService.run_analysis, complaint_id)
    return {"message": "AI analysis started", "complaint_id": str(complaint_id)}


@router.get("/dashboard/metrics", response_model=DashboardMetrics)
def dashboard_metrics(db: Session = Depends(get_db)):
    return ComplaintService.get_dashboard_metrics(db)
