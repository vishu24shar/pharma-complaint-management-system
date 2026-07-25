from app.ai.embedder import embed_text
from app.ai.state import ComplaintAnalysisState


def embed_complaint(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    complaint = state.get("complaint", {})
    text = " ".join(
        filter(
            None,
            [
                complaint.get("product_name"),
                complaint.get("batch_number"),
                complaint.get("product_lot"),
                complaint.get("description"),
            ],
        )
    )
    try:
        embedding = embed_text(text)
        state["embedding"] = embedding
    except Exception as exc:
        errors = state.get("errors", [])
        errors.append(f"Embedding failed: {exc}")
        state["errors"] = errors
    return state
