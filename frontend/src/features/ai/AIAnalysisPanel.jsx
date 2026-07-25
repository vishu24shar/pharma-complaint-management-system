import {
  useCreateCapaMutation,
  useGetComplaintQuery,
  useReanalyzeComplaintMutation,
  useReviewDuplicateMutation,
  useUpdateComplaintMutation,
} from "../../api/complaintsApi";
import RiskBadge from "../../components/RiskBadge";

export default function AIAnalysisPanel({ complaint, complaintId }) {
  const [reanalyze, { isLoading: reanalyzing }] = useReanalyzeComplaintMutation();
  const [reviewDuplicate] = useReviewDuplicateMutation();
  const [createCapa, { isLoading: creatingCapa }] = useCreateCapaMutation();

  const isAnalyzing = ["pending", "processing"].includes(complaint.ai_analysis_status);

  const handleReanalyze = () => reanalyze(complaintId);
  const handleAcceptCapa = () => createCapa({ complaintId, use_ai_recommendation: true });

  const aiCapa = complaint.capa_records?.find((c) => c.ai_recommended);

  return (
    <div className="ai-panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h3 style={{ margin: 0 }}>AI Analysis</h3>
        <button className="btn btn-secondary" onClick={handleReanalyze} disabled={reanalyzing}>
          {reanalyzing ? "Running..." : "Re-analyze"}
        </button>
      </div>

      {isAnalyzing && <p className="loading">AI analysis in progress...</p>}

      <div className="card ai-section">
        <h4>Complaint Summary</h4>
        <p>{complaint.ai_summary || (isAnalyzing ? "Generating summary..." : "No summary available.")}</p>
      </div>

      <div className="card ai-section">
        <h4>Risk Classification</h4>
        <div style={{ display: "flex", alignItems: "center", gap: "1rem", marginBottom: "0.75rem" }}>
          <RiskBadge level={complaint.ai_risk_level} />
          {complaint.ai_risk_score != null && (
            <span style={{ color: "var(--muted)", fontSize: "0.875rem" }}>
              Score: {(complaint.ai_risk_score * 100).toFixed(0)}%
            </span>
          )}
        </div>
        {complaint.ai_risk_rationale && (
          <>
            <p><strong>Rationale:</strong> {complaint.ai_risk_rationale.rationale}</p>
            {complaint.ai_risk_rationale.factors?.length > 0 && (
              <p><strong>Factors:</strong> {complaint.ai_risk_rationale.factors.join(", ")}</p>
            )}
            {complaint.ai_risk_rationale.regulatory_flags?.length > 0 && (
              <p><strong>Regulatory Flags:</strong> {complaint.ai_risk_rationale.regulatory_flags.join(", ")}</p>
            )}
          </>
        )}
      </div>

      <div className="card ai-section">
        <h4>Duplicate Detection</h4>
        {complaint.duplicates?.length > 0 ? (
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {complaint.duplicates.map((dup) => (
              <li key={dup.id} style={{ padding: "0.75rem 0", borderBottom: "1px solid var(--border)" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <div>
                    <strong>{dup.duplicate_complaint_number || dup.duplicate_of_id}</strong>
                    <span style={{ marginLeft: "0.5rem", color: "var(--muted)", fontSize: "0.875rem" }}>
                      {(dup.similarity_score * 100).toFixed(0)}% match · {dup.detection_method}
                    </span>
                  </div>
                  {!dup.reviewed && (
                    <div style={{ display: "flex", gap: "0.5rem" }}>
                      <button
                        className="btn btn-secondary"
                        style={{ padding: "0.375rem 0.75rem", fontSize: "0.75rem" }}
                        onClick={() => reviewDuplicate({ complaintId, dupId: dup.id, confirmed: true })}
                      >
                        Confirm
                      </button>
                      <button
                        className="btn btn-secondary"
                        style={{ padding: "0.375rem 0.75rem", fontSize: "0.75rem" }}
                        onClick={() => reviewDuplicate({ complaintId, dupId: dup.id, confirmed: false })}
                      >
                        Dismiss
                      </button>
                    </div>
                  )}
                  {dup.reviewed && (
                    <span style={{ fontSize: "0.75rem", color: dup.confirmed ? "var(--low)" : "var(--muted)" }}>
                      {dup.confirmed ? "Confirmed duplicate" : "Dismissed"}
                    </span>
                  )}
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <p style={{ color: "var(--muted)" }}>No duplicate complaints detected.</p>
        )}
      </div>

      <div className="card ai-section">
        <h4>CAPA Recommendation</h4>
        {aiCapa ? (
          <>
            <p><strong>Root Cause:</strong> {aiCapa.root_cause}</p>
            <p><strong>Corrective Action:</strong> {aiCapa.corrective_action}</p>
            <p><strong>Preventive Action:</strong> {aiCapa.preventive_action}</p>
            <p><strong>Suggested Owner:</strong> {aiCapa.suggested_owner_role}</p>
            {aiCapa.ai_confidence != null && (
              <p><strong>Confidence:</strong> {(aiCapa.ai_confidence * 100).toFixed(0)}%</p>
            )}
            {aiCapa.status === "draft" && (
              <button className="btn btn-primary" onClick={handleAcceptCapa} disabled={creatingCapa} style={{ marginTop: "0.75rem" }}>
                {creatingCapa ? "Accepting..." : "Accept AI CAPA Recommendation"}
              </button>
            )}
          </>
        ) : (
          <p style={{ color: "var(--muted)" }}>
            {isAnalyzing ? "Generating CAPA recommendation..." : "No CAPA recommendation available."}
          </p>
        )}
      </div>

      <p style={{ fontSize: "0.75rem", color: "var(--muted)", margin: 0 }}>
        AI-assisted analysis requires review by a qualified person. Not for auto-closure.
      </p>
    </div>
  );
}
