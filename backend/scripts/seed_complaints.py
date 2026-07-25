"""Seed sample complaints for demo purposes."""

from app.database import SessionLocal, init_db
from app.models.complaint import Complaint, ComplaintSource, ComplaintStatus, ComplaintType, ComplaintSeverity
from datetime import datetime


SAMPLES = [
    {
        "complaint_number": "CC-2026-00001",
        "source": ComplaintSource.customer,
        "product_name": "Acetaminophen 500mg Tablets",
        "product_lot": "LOT-A123",
        "batch_number": "BATCH-2026-001",
        "complaint_type": ComplaintType.quality,
        "severity": ComplaintSeverity.major,
        "description": "Customer reported discolored tablets in one bottle purchased from retail pharmacy. Tablets appear yellowish instead of white. No adverse events reported.",
        "status": ComplaintStatus.closed,
        "reporter_name": "Jane Smith",
    },
    {
        "complaint_number": "CC-2026-00002",
        "source": ComplaintSource.hcp,
        "product_name": "Ibuprofen 200mg Capsules",
        "product_lot": "LOT-B456",
        "batch_number": "BATCH-2026-002",
        "complaint_type": ComplaintType.packaging,
        "severity": ComplaintSeverity.minor,
        "description": "Physician reported damaged blister pack seal on sample provided to clinic. Product integrity may be compromised.",
        "status": ComplaintStatus.under_review,
        "reporter_name": "Dr. Patel",
    },
]


def seed():
    init_db()
    db = SessionLocal()
    try:
        existing = db.query(Complaint).count()
        if existing > 0:
            print(f"Database already has {existing} complaints. Skipping seed.")
            return
        for data in SAMPLES:
            db.add(Complaint(received_date=datetime.utcnow(), ai_analysis_status="pending", **data))
        db.commit()
        print(f"Seeded {len(SAMPLES)} sample complaints.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
