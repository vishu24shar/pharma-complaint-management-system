import json
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.llm import get_llm
from app.ai.state import ComplaintAnalysisState
from app.database import SessionLocal
from app.models.complaint import CAPARecord, Complaint


def recommend_capa(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    complaint = state.get("complaint", {})
    summary = state.get("summary", "")
    risk = state.get("risk", {})
    duplicates = state.get("duplicates", [])

    historical_context = ""
    db: Session = SessionLocal()
    try:
        for dup in duplicates[:3]:
            capas = db.scalars(
                select(CAPARecord).where(CAPARecord.complaint_id == dup["duplicate_of_id"]).limit(1)
            ).all()
            for capa in capas:
                historical_context += f"\nSimilar case {dup.get('complaint_number')}: Root cause: {capa.root_cause}; Corrective: {capa.corrective_action}"
    finally:
        db.close()

    prompt = f"""You are a pharmaceutical CAPA specialist. Recommend CAPA actions for this complaint.

Summary: {summary}
Product: {complaint.get('product_name')}
Risk Level: {risk.get('level')}
Risk Factors: {', '.join(risk.get('factors', []))}
Regulatory Flags: {', '.join(risk.get('regulatory_flags', []))}
Historical CAPA context:{historical_context or ' None available.'}

Respond ONLY with valid JSON:
{{
  "root_cause": "probable root cause using 5-whys style",
  "corrective_action": "action to address this occurrence",
  "preventive_action": "action to prevent recurrence",
  "suggested_owner_role": "QA|Manufacturing|Engineering|Regulatory",
  "confidence": 0.0-1.0
}}"""
    try:
        llm = get_llm("complex")
        response = llm.invoke(prompt)
        content = response.content.strip()
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            capa = json.loads(match.group())
        else:
            capa = json.loads(content)
        state["capa_recommendation"] = capa
    except Exception as exc:
        errors = state.get("errors", [])
        errors.append(f"CAPA recommendation failed: {exc}")
        state["errors"] = errors
        state["capa_recommendation"] = {
            "root_cause": "Pending investigation",
            "corrective_action": "Conduct root cause analysis per SOP",
            "preventive_action": "Review process controls after investigation",
            "suggested_owner_role": "QA",
            "confidence": 0.3,
        }
    return state
