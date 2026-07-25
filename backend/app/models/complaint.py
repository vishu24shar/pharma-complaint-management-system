import enum
import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ComplaintSource(str, enum.Enum):
    customer = "customer"
    hcp = "hcp"
    regulatory = "regulatory"
    internal = "internal"


class ComplaintType(str, enum.Enum):
    quality = "quality"
    packaging = "packaging"
    labeling = "labeling"
    adverse_event = "adverse_event"
    other = "other"


class ComplaintSeverity(str, enum.Enum):
    critical = "critical"
    major = "major"
    minor = "minor"


class ComplaintStatus(str, enum.Enum):
    new = "new"
    under_review = "under_review"
    investigation = "investigation"
    capa_pending = "capa_pending"
    closed = "closed"


class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class CAPAStatus(str, enum.Enum):
    draft = "draft"
    approved = "approved"
    in_progress = "in_progress"
    verified = "verified"
    closed = "closed"


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    complaint_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    received_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    source: Mapped[ComplaintSource] = mapped_column(Enum(ComplaintSource), default=ComplaintSource.customer)
    product_name: Mapped[str] = mapped_column(String(255))
    product_lot: Mapped[str | None] = mapped_column(String(128), nullable=True)
    ndc_sku: Mapped[str | None] = mapped_column(String(64), nullable=True)
    manufacturing_site: Mapped[str | None] = mapped_column(String(255), nullable=True)
    batch_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    complaint_type: Mapped[ComplaintType] = mapped_column(Enum(ComplaintType), default=ComplaintType.quality)
    severity: Mapped[ComplaintSeverity] = mapped_column(Enum(ComplaintSeverity), default=ComplaintSeverity.minor)
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[ComplaintStatus] = mapped_column(Enum(ComplaintStatus), default=ComplaintStatus.new)
    reporter_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reporter_contact: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_risk_level: Mapped[RiskLevel | None] = mapped_column(Enum(RiskLevel), nullable=True)
    ai_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_risk_rationale: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    ai_analysis_status: Mapped[str] = mapped_column(String(32), default="pending")
    embedding = mapped_column(Vector(384), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    duplicates: Mapped[list["ComplaintDuplicate"]] = relationship(
        "ComplaintDuplicate",
        foreign_keys="ComplaintDuplicate.complaint_id",
        back_populates="complaint",
        cascade="all, delete-orphan",
    )
    capa_records: Mapped[list["CAPARecord"]] = relationship(
        "CAPARecord", back_populates="complaint", cascade="all, delete-orphan"
    )
    timeline: Mapped[list["ComplaintTimeline"]] = relationship(
        "ComplaintTimeline", back_populates="complaint", cascade="all, delete-orphan"
    )


class ComplaintDuplicate(Base):
    __tablename__ = "complaint_duplicates"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    complaint_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("complaints.id"))
    duplicate_of_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("complaints.id"))
    similarity_score: Mapped[float] = mapped_column(Float)
    detection_method: Mapped[str] = mapped_column(String(32), default="hybrid")
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)
    confirmed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    complaint: Mapped["Complaint"] = relationship("Complaint", foreign_keys=[complaint_id], back_populates="duplicates")


class CAPARecord(Base):
    __tablename__ = "capa_records"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    complaint_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("complaints.id"))
    root_cause: Mapped[str | None] = mapped_column(Text, nullable=True)
    corrective_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    preventive_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    suggested_owner_role: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[CAPAStatus] = mapped_column(Enum(CAPAStatus), default=CAPAStatus.draft)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="capa_records")


class ComplaintTimeline(Base):
    __tablename__ = "complaint_timeline"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    complaint_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("complaints.id"))
    action: Mapped[str] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    complaint: Mapped["Complaint"] = relationship("Complaint", back_populates="timeline")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type: Mapped[str] = mapped_column(String(64))
    entity_id: Mapped[str] = mapped_column(String(64))
    action: Mapped[str] = mapped_column(String(128))
    user_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
