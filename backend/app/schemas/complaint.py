from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class ComplaintCreate(BaseModel):
    source: Literal["customer", "hcp", "regulatory", "internal"] = "customer"
    product_name: str
    product_lot: str | None = None
    ndc_sku: str | None = None
    manufacturing_site: str | None = None
    batch_number: str | None = None
    complaint_type: Literal["quality", "packaging", "labeling", "adverse_event", "other"] = "quality"
    severity: Literal["critical", "major", "minor"] = "minor"
    description: str = Field(min_length=10)
    reporter_name: str | None = None
    reporter_contact: str | None = None


class ComplaintUpdate(BaseModel):
    status: Literal["new", "under_review", "investigation", "capa_pending", "closed"] | None = None
    severity: Literal["critical", "major", "minor"] | None = None


class DuplicateOut(BaseModel):
    id: UUID
    duplicate_of_id: UUID
    duplicate_complaint_number: str | None = None
    similarity_score: float
    detection_method: str
    reviewed: bool
    confirmed: bool | None = None

    model_config = {"from_attributes": True}


class CAPAOut(BaseModel):
    id: UUID
    root_cause: str | None
    corrective_action: str | None
    preventive_action: str | None
    ai_recommended: bool
    ai_confidence: float | None
    suggested_owner_role: str | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TimelineOut(BaseModel):
    id: UUID
    action: str
    notes: str | None
    user_id: str | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class ComplaintOut(BaseModel):
    id: UUID
    complaint_number: str
    received_date: datetime
    source: str
    product_name: str
    product_lot: str | None
    ndc_sku: str | None
    manufacturing_site: str | None
    batch_number: str | None
    complaint_type: str
    severity: str
    description: str
    status: str
    reporter_name: str | None
    reporter_contact: str | None
    ai_summary: str | None
    ai_risk_level: str | None
    ai_risk_score: float | None
    ai_risk_rationale: dict | None
    ai_analysis_status: str
    created_at: datetime
    updated_at: datetime
    duplicates: list[DuplicateOut] = []
    capa_records: list[CAPAOut] = []
    timeline: list[TimelineOut] = []

    model_config = {"from_attributes": True}


class ComplaintListOut(BaseModel):
    items: list[ComplaintOut]
    total: int


class DuplicateReview(BaseModel):
    confirmed: bool


class CAPACreate(BaseModel):
    root_cause: str | None = None
    corrective_action: str | None = None
    preventive_action: str | None = None
    use_ai_recommendation: bool = False


class DashboardMetrics(BaseModel):
    total_complaints: int
    open_complaints: int
    high_risk_count: int
    pending_analysis: int
    by_status: dict[str, int]
    by_risk: dict[str, int]
