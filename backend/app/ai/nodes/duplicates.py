from datetime import datetime, timedelta

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.ai.state import ComplaintAnalysisState
from app.database import SessionLocal
from app.models.complaint import Complaint


def find_duplicates(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    complaint = state.get("complaint", {})
    complaint_id = state.get("complaint_id")
    embedding = state.get("embedding")
    duplicates: list[dict] = []

    db: Session = SessionLocal()
    try:
        cutoff = datetime.utcnow() - timedelta(days=90)
        rule_query = select(Complaint).where(
            Complaint.id != complaint_id,
            Complaint.received_date >= cutoff,
            or_(
                and_(
                    Complaint.product_name == complaint.get("product_name"),
                    Complaint.batch_number == complaint.get("batch_number"),
                    Complaint.batch_number.isnot(None),
                ),
                and_(
                    Complaint.product_name == complaint.get("product_name"),
                    Complaint.product_lot == complaint.get("product_lot"),
                    Complaint.product_lot.isnot(None),
                ),
            ),
        )
        for match in db.scalars(rule_query).all():
            duplicates.append(
                {
                    "duplicate_of_id": str(match.id),
                    "complaint_number": match.complaint_number,
                    "similarity_score": 0.95,
                    "detection_method": "rule_based",
                }
            )

        if embedding:
            semantic_query = (
                select(Complaint)
                .where(Complaint.id != complaint_id, Complaint.embedding.isnot(None))
                .order_by(Complaint.embedding.cosine_distance(embedding))
                .limit(5)
            )
            for match in db.scalars(semantic_query).all():
                if match.embedding is not None:
                    import numpy as np

                    score = float(
                        np.dot(embedding, match.embedding)
                        / (np.linalg.norm(embedding) * np.linalg.norm(match.embedding) + 1e-9)
                    )
                    if score >= 0.75:
                        duplicates.append(
                            {
                                "duplicate_of_id": str(match.id),
                                "complaint_number": match.complaint_number,
                                "similarity_score": round(score, 3),
                                "detection_method": "semantic",
                            }
                        )

        seen = set()
        unique = []
        for item in sorted(duplicates, key=lambda x: x["similarity_score"], reverse=True):
            key = item["duplicate_of_id"]
            if key not in seen:
                seen.add(key)
                unique.append(item)
        state["duplicates"] = unique[:5]
    except Exception as exc:
        errors = state.get("errors", [])
        errors.append(f"Duplicate detection failed: {exc}")
        state["errors"] = errors
        state["duplicates"] = []
    finally:
        db.close()

    return state
