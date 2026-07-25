from app.ai.llm import get_llm
from app.ai.state import ComplaintAnalysisState


def summarize_complaint(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    complaint = state.get("complaint", {})
    risk = state.get("risk", {})
    prompt = f"""Summarize this pharmaceutical customer complaint in 3-5 concise sentences for a QA reviewer.

Product: {complaint.get('product_name')}
Lot/Batch: {complaint.get('product_lot')} / {complaint.get('batch_number')}
Type: {complaint.get('complaint_type')}
Risk Level: {risk.get('level', 'unknown')}
Description: {complaint.get('description')}

Include: issue description, affected product/lot, patient/customer impact, and immediate concern.
Write only the summary, no preamble."""
    try:
        llm = get_llm("fast")
        response = llm.invoke(prompt)
        state["summary"] = response.content.strip()
    except Exception as exc:
        errors = state.get("errors", [])
        errors.append(f"Summarization failed: {exc}")
        state["errors"] = errors
        desc = complaint.get("description", "")
        state["summary"] = desc[:500] + ("..." if len(desc) > 500 else "")
    return state
