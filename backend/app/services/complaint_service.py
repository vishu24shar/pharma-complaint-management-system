from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.complaint import (
    AuditLog,
    CAPARecord,
    CAPAStatus,
    Complaint,
    ComplaintDuplicate,
    ComplaintStatus,
    ComplaintTimeline,
    RiskLevel,
)
from app.schemas.complaint import CAPACreate, ComplaintCreate, ComplaintUpdate, DuplicateOut


def _generate_complaint_number(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.scalar(select(func.count()).select_from(Complaint)) or 0
    return f"CC-{year}-{count + 1:05d}"


def _complaint_to_dict(complaint: Complaint) -> dict:
    return {
        "id": str(complaint.id),
        "complaint_number": complaint.complaint_number,
        "product_name": complaint.product_name,
        "product_lot": complaint.product_lot,
        "batch_number": complaint.batch_number,
        "complaint_type": complaint.complaint_type.value,
        "severity": complaint.severity.value,
        "description": complaint.description,
        "source": complaint.source.value,
    }


def _enrich_duplicates(db: Session, complaint: Complaint) -> list[DuplicateOut]:
    results = []
    for dup in complaint.duplicates:
        other = db.get(Complaint, dup.duplicate_of_id)
        results.append(
            DuplicateOut(
                id=dup.id,
                duplicate_of_id=dup.duplicate_of_id,
                duplicate_complaint_number=other.complaint_number if other else None,
                similarity_score=dup.similarity_score,
                detection_method=dup.detection_method,
                reviewed=dup.reviewed,
                confirmed=dup.confirmed,
            )
        )
    return results


class ComplaintService:
    @staticmethod
    def create(db: Session, data: ComplaintCreate) -> Complaint:
        complaint = Complaint(
            complaint_number=_generate_complaint_number(db),
            source=data.source,
            product_name=data.product_name,
            product_lot=data.product_lot,
            ndc_sku=data.ndc_sku,
            manufacturing_site=data.manufacturing_site,
            batch_number=data.batch_number,
            complaint_type=data.complaint_type,
            severity=data.severity,
            description=data.description,
            reporter_name=data.reporter_name,
            reporter_contact=data.reporter_contact,
            ai_analysis_status="pending",
        )
        db.add(complaint)
        db.flush()
        db.add(
            ComplaintTimeline(
                complaint_id=complaint.id,
                action="Complaint created",
                notes="New complaint submitted",
                user_id="system",
            )
        )
        db.add(
            AuditLog(
                entity_type="complaint",
                entity_id=str(complaint.id),
                action="complaint_created",
                user_id="system",
                payload={"complaint_number": complaint.complaint_number},
            )
        )
        db.commit()
        db.refresh(complaint)
        return complaint

    @staticmethod
    def get(db: Session, complaint_id: UUID) -> Complaint | None:
        return db.scalar(
            select(Complaint)
            .options(
                selectinload(Complaint.duplicates),
                selectinload(Complaint.capa_records),
                selectinload(Complaint.timeline),
            )
            .where(Complaint.id == complaint_id)
        )

    @staticmethod
    def list_complaints(
        db: Session,
        status: str | None = None,
        risk_level: str | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> tuple[list[Complaint], int]:
        query = select(Complaint).options(
            selectinload(Complaint.duplicates),
            selectinload(Complaint.capa_records),
            selectinload(Complaint.timeline),
        )
        count_query = select(func.count()).select_from(Complaint)

        if status:
            query = query.where(Complaint.status == status)
            count_query = count_query.where(Complaint.status == status)
        if risk_level:
            query = query.where(Complaint.ai_risk_level == risk_level)
            count_query = count_query.where(Complaint.ai_risk_level == risk_level)

        query = query.order_by(Complaint.created_at.desc()).offset(skip).limit(limit)
        items = list(db.scalars(query).all())
        total = db.scalar(count_query) or 0
        return items, total

    @staticmethod
    def update(db: Session, complaint_id: UUID, data: ComplaintUpdate) -> Complaint | None:
        complaint = db.get(Complaint, complaint_id)
        if not complaint:
            return None
        if data.status:
            complaint.status = ComplaintStatus(data.status)
        if data.severity:
            complaint.severity = data.severity
        complaint.updated_at = datetime.utcnow()
        db.add(
            ComplaintTimeline(
                complaint_id=complaint.id,
                action="Complaint updated",
                notes=f"Status: {complaint.status.value}",
                user_id="system",
            )
        )
        db.commit()
        db.refresh(complaint)
        return complaint

    @staticmethod
    def review_duplicate(db: Session, complaint_id: UUID, dup_id: UUID, confirmed: bool) -> ComplaintDuplicate | None:
        dup = db.scalar(
            select(ComplaintDuplicate).where(
                ComplaintDuplicate.id == dup_id,
                ComplaintDuplicate.complaint_id == complaint_id,
            )
        )
        if not dup:
            return None
        dup.reviewed = True
        dup.confirmed = confirmed
        db.commit()
        db.refresh(dup)
        return dup

    @staticmethod
    def create_capa(db: Session, complaint_id: UUID, data: CAPACreate) -> CAPARecord | None:
        complaint = db.get(Complaint, complaint_id)
        if not complaint:
            return None

        if data.use_ai_recommendation:
            ai_capa = (
                db.query(CAPARecord)
                .filter(CAPARecord.complaint_id == complaint_id, CAPARecord.ai_recommended.is_(True))
                .first()
            )
            if ai_capa:
                ai_capa.status = CAPAStatus.approved
                db.commit()
                db.refresh(ai_capa)
                return ai_capa

        capa = CAPARecord(
            complaint_id=complaint_id,
            root_cause=data.root_cause,
            corrective_action=data.corrective_action,
            preventive_action=data.preventive_action,
            ai_recommended=False,
        )
        db.add(capa)
        complaint.status = ComplaintStatus.capa_pending
        db.commit()
        db.refresh(capa)
        return capa

    @staticmethod
    def get_dashboard_metrics(db: Session) -> dict:
        total = db.scalar(select(func.count()).select_from(Complaint)) or 0
        open_count = db.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.status != ComplaintStatus.closed)
        ) or 0
        high_risk = db.scalar(
            select(func.count())
            .select_from(Complaint)
            .where(Complaint.ai_risk_level.in_([RiskLevel.high, RiskLevel.critical]))
        ) or 0
        pending = db.scalar(
            select(func.count()).select_from(Complaint).where(Complaint.ai_analysis_status == "pending")
        ) or 0

        by_status = {}
        for status in ComplaintStatus:
            count = db.scalar(
                select(func.count()).select_from(Complaint).where(Complaint.status == status)
            ) or 0
            by_status[status.value] = count

        by_risk = {}
        for level in RiskLevel:
            count = db.scalar(
                select(func.count()).select_from(Complaint).where(Complaint.ai_risk_level == level)
            ) or 0
            by_risk[level.value] = count

        return {
            "total_complaints": total,
            "open_complaints": open_count,
            "high_risk_count": high_risk,
            "pending_analysis": pending,
            "by_status": by_status,
            "by_risk": by_risk,
        }

    @staticmethod
    def complaint_dict(complaint: Complaint) -> dict:
        return _complaint_to_dict(complaint)

    @staticmethod
    def enrich_duplicates(db: Session, complaint: Complaint) -> list[DuplicateOut]:
        return _enrich_duplicates(db, complaint)
