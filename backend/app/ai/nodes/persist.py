import uuid

from sqlalchemy.orm import Session

from app.ai.state import ComplaintAnalysisState
from app.database import SessionLocal
from app.models.complaint import AuditLog, CAPARecord, Complaint, ComplaintDuplicate, ComplaintTimeline, RiskLevel


def persist_results(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    complaint_id = uuid.UUID(state["complaint_id"])
    db: Session = SessionLocal()
    try:
        complaint = db.get(Complaint, complaint_id)
        if not complaint:
            errors = state.get("errors", [])
            errors.append("Complaint not found for persistence")
            state["errors"] = errors
            return state

        if state.get("embedding"):
            complaint.embedding = state["embedding"]
        if state.get("summary"):
            complaint.ai_summary = state["summary"]
        if state.get("risk"):
            risk = state["risk"]
            level = risk.get("level", "medium")
            try:
                complaint.ai_risk_level = RiskLevel(level)
            except ValueError:
                complaint.ai_risk_level = RiskLevel.medium
            complaint.ai_risk_score = float(risk.get("score", 0.5))
            complaint.ai_risk_rationale = risk

        db.query(ComplaintDuplicate).filter(ComplaintDuplicate.complaint_id == complaint_id).delete()

        for dup in state.get("duplicates", []):
            db.add(
                ComplaintDuplicate(
                    complaint_id=complaint_id,
                    duplicate_of_id=uuid.UUID(dup["duplicate_of_id"]),
                    similarity_score=dup["similarity_score"],
                    detection_method=dup.get("detection_method", "hybrid"),
                )
            )

        capa_rec = state.get("capa_recommendation")
        if capa_rec:
            existing_ai_capa = (
                db.query(CAPARecord)
                .filter(CAPARecord.complaint_id == complaint_id, CAPARecord.ai_recommended.is_(True))
                .first()
            )
            if not existing_ai_capa:
                db.add(
                    CAPARecord(
                        complaint_id=complaint_id,
                        root_cause=capa_rec.get("root_cause"),
                        corrective_action=capa_rec.get("corrective_action"),
                        preventive_action=capa_rec.get("preventive_action"),
                        ai_recommended=True,
                        ai_confidence=capa_rec.get("confidence"),
                        suggested_owner_role=capa_rec.get("suggested_owner_role"),
                    )
                )

        complaint.ai_analysis_status = "completed" if not state.get("errors") else "completed_with_errors"
        complaint.status = complaint.status

        db.add(
            ComplaintTimeline(
                complaint_id=complaint_id,
                action="AI analysis completed",
                notes=f"Risk: {state.get('risk', {}).get('level', 'N/A')}; Duplicates found: {len(state.get('duplicates', []))}",
                user_id="system",
            )
        )
        db.add(
            AuditLog(
                entity_type="complaint",
                entity_id=str(complaint_id),
                action="ai_analysis_completed",
                user_id="system",
                payload={
                    "summary": state.get("summary"),
                    "risk": state.get("risk"),
                    "duplicates_count": len(state.get("duplicates", [])),
                    "errors": state.get("errors", []),
                },
            )
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        errors = state.get("errors", [])
        errors.append(f"Persistence failed: {exc}")
        state["errors"] = errors
        try:
            complaint = db.get(Complaint, complaint_id)
            if complaint:
                complaint.ai_analysis_status = "failed"
                db.commit()
        except Exception:
            db.rollback()
    finally:
        db.close()

    return state
