import json
import re

from app.ai.llm import get_llm
from app.ai.state import ComplaintAnalysisState


def classify_risk(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    complaint = state.get("complaint", {})
    prompt = f"""You are a pharmaceutical QA expert. Classify the risk of this customer complaint.

Product: {complaint.get('product_name')}
Lot: {complaint.get('product_lot')}
Batch: {complaint.get('batch_number')}
Type: {complaint.get('complaint_type')}
Severity (reporter): {complaint.get('severity')}
Description: {complaint.get('description')}

Respond ONLY with valid JSON:
{{
  "level": "low|medium|high|critical",
  "score": 0.0-1.0,
  "factors": ["factor1", "factor2"],
  "regulatory_flags": ["flag1"],
  "rationale": "brief explanation"
}}

Risk criteria:
- critical: patient harm, adverse event, contamination, wrong product
- high: batch-wide defect, labeling error, stability concern
- medium: isolated quality issue, packaging defect
- low: cosmetic, informational, non-product complaint
"""
    try:
        llm = get_llm("fast")
        response = llm.invoke(prompt)
        content = response.content.strip()
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            risk = json.loads(match.group())
        else:
            risk = json.loads(content)
        state["risk"] = risk
    except Exception as exc:
        errors = state.get("errors", [])
        errors.append(f"Risk classification failed: {exc}")
        state["errors"] = errors
        state["risk"] = {
            "level": "medium",
            "score": 0.5,
            "factors": ["AI classification unavailable"],
            "regulatory_flags": [],
            "rationale": "Default medium risk assigned due to analysis error.",
        }
    return state
