from typing import TypedDict


class RiskAssessment(TypedDict, total=False):
    level: str
    score: float
    factors: list[str]
    regulatory_flags: list[str]
    rationale: str


class CAPARecommendation(TypedDict, total=False):
    root_cause: str
    corrective_action: str
    preventive_action: str
    suggested_owner_role: str
    confidence: float


class ComplaintAnalysisState(TypedDict, total=False):
    complaint_id: str
    complaint: dict
    embedding: list[float]
    similar_complaints: list[dict]
    duplicates: list[dict]
    summary: str
    risk: RiskAssessment
    capa_recommendation: CAPARecommendation
    errors: list[str]
