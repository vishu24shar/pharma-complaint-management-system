from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.complaint import (
    CAPACreate,
    CAPAOut,
    ComplaintCreate,
    ComplaintListOut,
    ComplaintOut,
    ComplaintUpdate,
    DuplicateOut,
    DuplicateReview,
    TimelineOut,
)
from app.services.ai_service import AIService
from app.services.complaint_service import ComplaintService

router = APIRouter()


def _serialize_complaint(db: Session, complaint) -> ComplaintOut:
    return ComplaintOut(
        id=complaint.id,
        complaint_number=complaint.complaint_number,
        received_date=complaint.received_date,
        source=complaint.source.value,
        product_name=complaint.product_name,
        product_lot=complaint.product_lot,
        ndc_sku=complaint.ndc_sku,
        manufacturing_site=complaint.manufacturing_site,
        batch_number=complaint.batch_number,
        complaint_type=complaint.complaint_type.value,
        severity=complaint.severity.value,
        description=complaint.description,
        status=complaint.status.value,
        reporter_name=complaint.reporter_name,
        reporter_contact=complaint.reporter_contact,
        ai_summary=complaint.ai_summary,
        ai_risk_level=complaint.ai_risk_level.value if complaint.ai_risk_level else None,
        ai_risk_score=complaint.ai_risk_score,
        ai_risk_rationale=complaint.ai_risk_rationale,
        ai_analysis_status=complaint.ai_analysis_status,
        created_at=complaint.created_at,
        updated_at=complaint.updated_at,
        duplicates=ComplaintService.enrich_duplicates(db, complaint),
        capa_records=[CAPAOut.model_validate(c) for c in complaint.capa_records],
        timeline=[TimelineOut.model_validate(t) for t in complaint.timeline],
    )


@router.get("", response_model=ComplaintListOut)
def list_complaints(
    status: str | None = None,
    risk_level: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = ComplaintService.list_complaints(db, status, risk_level, skip, limit)
    return ComplaintListOut(
        items=[_serialize_complaint(db, c) for c in items],
        total=total,
    )


@router.post("", response_model=ComplaintOut, status_code=201)
def create_complaint(
    data: ComplaintCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    complaint = ComplaintService.create(db, data)
    background_tasks.add_task(AIService.run_analysis, complaint.id)
    complaint = ComplaintService.get(db, complaint.id)
    return _serialize_complaint(db, complaint)


@router.get("/{complaint_id}", response_model=ComplaintOut)
def get_complaint(complaint_id: UUID, db: Session = Depends(get_db)):
    complaint = ComplaintService.get(db, complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return _serialize_complaint(db, complaint)


@router.patch("/{complaint_id}", response_model=ComplaintOut)
def update_complaint(complaint_id: UUID, data: ComplaintUpdate, db: Session = Depends(get_db)):
    complaint = ComplaintService.update(db, complaint_id, data)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    complaint = ComplaintService.get(db, complaint_id)
    return _serialize_complaint(db, complaint)


@router.get("/{complaint_id}/duplicates", response_model=list[DuplicateOut])
def get_duplicates(complaint_id: UUID, db: Session = Depends(get_db)):
    complaint = ComplaintService.get(db, complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return ComplaintService.enrich_duplicates(db, complaint)


@router.post("/{complaint_id}/duplicates/{dup_id}/review", response_model=DuplicateOut)
def review_duplicate(
    complaint_id: UUID,
    dup_id: UUID,
    data: DuplicateReview,
    db: Session = Depends(get_db),
):
    dup = ComplaintService.review_duplicate(db, complaint_id, dup_id, data.confirmed)
    if not dup:
        raise HTTPException(status_code=404, detail="Duplicate record not found")
    from app.models.complaint import Complaint

    other = db.get(Complaint, dup.duplicate_of_id)
    return DuplicateOut(
        id=dup.id,
        duplicate_of_id=dup.duplicate_of_id,
        duplicate_complaint_number=other.complaint_number if other else None,
        similarity_score=dup.similarity_score,
        detection_method=dup.detection_method,
        reviewed=dup.reviewed,
        confirmed=dup.confirmed,
    )


@router.post("/{complaint_id}/capa", response_model=CAPAOut)
def create_capa(complaint_id: UUID, data: CAPACreate, db: Session = Depends(get_db)):
    capa = ComplaintService.create_capa(db, complaint_id, data)
    if not capa:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return CAPAOut.model_validate(capa)
