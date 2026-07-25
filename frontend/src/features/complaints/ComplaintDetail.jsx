import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useParams } from "react-router-dom";
import { useGetComplaintQuery } from "../../api/complaintsApi";
import { setActiveTab } from "../ui/uiSlice";
import AIAnalysisPanel from "../ai/AIAnalysisPanel";
import RiskBadge from "../../components/RiskBadge";

export default function ComplaintDetail() {
  const { id } = useParams();
  const dispatch = useDispatch();
  const activeTab = useSelector((state) => state.ui.activeTab);
  const { data: complaint, isLoading, error, refetch } = useGetComplaintQuery(id);

  useEffect(() => {
    dispatch(setActiveTab("details"));
  }, [id, dispatch]);

  useEffect(() => {
    if (!complaint) return undefined;
    if (!["pending", "processing"].includes(complaint.ai_analysis_status)) return undefined;
    const interval = setInterval(() => refetch(), 3000);
    return () => clearInterval(interval);
  }, [complaint, refetch]);

  if (isLoading) return <p className="loading">Loading complaint...</p>;
  if (error || !complaint) return <p className="empty">Complaint not found.</p>;

  const tabs = [
    { id: "details", label: "Details" },
    { id: "ai", label: "AI Analysis" },
    { id: "timeline", label: "Timeline" },
  ];

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "1rem" }}>
        <div>
          <h1 className="page-title">{complaint.complaint_number}</h1>
          <p className="page-subtitle">{complaint.product_name}</p>
        </div>
        <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
          <RiskBadge level={complaint.ai_risk_level} />
          <span
            style={{
              padding: "0.25rem 0.625rem",
              borderRadius: "999px",
              fontSize: "0.75rem",
              fontWeight: 600,
              background: "var(--bg)",
              border: "1px solid var(--border)",
              textTransform: "capitalize",
            }}
          >
            {complaint.status.replace(/_/g, " ")}
          </span>
        </div>
      </div>

      <div className="tabs">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            className={`tab ${activeTab === tab.id ? "active" : ""}`}
            onClick={() => dispatch(setActiveTab(tab.id))}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === "details" && (
        <div className="card">
          <div className="form-grid">
            <div><strong>Source:</strong> {complaint.source}</div>
            <div><strong>Type:</strong> {complaint.complaint_type.replace(/_/g, " ")}</div>
            <div><strong>Severity:</strong> {complaint.severity}</div>
            <div><strong>Lot:</strong> {complaint.product_lot || "—"}</div>
            <div><strong>Batch:</strong> {complaint.batch_number || "—"}</div>
            <div><strong>Site:</strong> {complaint.manufacturing_site || "—"}</div>
            <div><strong>Reporter:</strong> {complaint.reporter_name || "—"}</div>
            <div><strong>Contact:</strong> {complaint.reporter_contact || "—"}</div>
            <div className="full-width" style={{ gridColumn: "1 / -1" }}>
              <strong>Description:</strong>
              <p>{complaint.description}</p>
            </div>
          </div>
        </div>
      )}

      {activeTab === "ai" && <AIAnalysisPanel complaint={complaint} complaintId={id} />}

      {activeTab === "timeline" && (
        <div className="card">
          {complaint.timeline?.length > 0 ? (
            complaint.timeline.map((item) => (
              <div key={item.id} className="timeline-item">
                <strong>{item.action}</strong>
                {item.notes && <p style={{ margin: "0.25rem 0", color: "var(--muted)" }}>{item.notes}</p>}
                <time>{new Date(item.timestamp).toLocaleString()}</time>
              </div>
            ))
          ) : (
            <p className="empty">No timeline events.</p>
          )}
        </div>
      )}
    </div>
  );
}
