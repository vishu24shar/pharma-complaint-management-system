import logging
from uuid import UUID

from app.ai.graph import complaint_agent
from app.database import SessionLocal
from app.models.complaint import Complaint
from app.services.complaint_service import ComplaintService

logger = logging.getLogger(__name__)


class AIService:
    @staticmethod
    def run_analysis(complaint_id: UUID) -> None:
        db = SessionLocal()
        try:
            complaint = db.get(Complaint, complaint_id)
            if not complaint:
                return

            complaint.ai_analysis_status = "processing"
            db.commit()

            initial_state = {
                "complaint_id": str(complaint_id),
                "complaint": ComplaintService.complaint_dict(complaint),
                "errors": [],
            }

            try:
                complaint_agent.invoke(initial_state)
            except Exception:
                logger.exception("AI analysis failed for complaint %s", complaint_id)
                complaint = db.get(Complaint, complaint_id)
                if complaint:
                    complaint.ai_analysis_status = "failed"
                    db.commit()
        finally:
            db.close()
