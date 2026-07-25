from langgraph.graph import END, StateGraph

from app.ai.nodes.capa import recommend_capa
from app.ai.nodes.duplicates import find_duplicates
from app.ai.nodes.embed import embed_complaint
from app.ai.nodes.persist import persist_results
from app.ai.nodes.risk import classify_risk
from app.ai.nodes.summary import summarize_complaint
from app.ai.state import ComplaintAnalysisState


def build_complaint_agent():
    graph = StateGraph(ComplaintAnalysisState)
    graph.add_node("embed_complaint", embed_complaint)
    graph.add_node("find_duplicates", find_duplicates)
    graph.add_node("classify_risk", classify_risk)
    graph.add_node("summarize_complaint", summarize_complaint)
    graph.add_node("recommend_capa", recommend_capa)
    graph.add_node("persist_results", persist_results)

    graph.set_entry_point("embed_complaint")
    graph.add_edge("embed_complaint", "find_duplicates")
    graph.add_edge("find_duplicates", "classify_risk")
    graph.add_edge("classify_risk", "summarize_complaint")
    graph.add_edge("summarize_complaint", "recommend_capa")
    graph.add_edge("recommend_capa", "persist_results")
    graph.add_edge("persist_results", END)

    return graph.compile()


complaint_agent = build_complaint_agent()
