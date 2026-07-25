import { useGetMetricsQuery } from "../../api/complaintsApi";
import { Link } from "react-router-dom";

export default function Dashboard() {
  const { data, isLoading, error } = useGetMetricsQuery();

  if (isLoading) return <p className="loading">Loading dashboard...</p>;
  if (error) return <p className="empty">Unable to load dashboard. Is the backend running?</p>;

  const stats = [
    { label: "Total Complaints", value: data.total_complaints },
    { label: "Open Complaints", value: data.open_complaints },
    { label: "High Risk", value: data.high_risk_count },
    { label: "Pending AI Analysis", value: data.pending_analysis },
  ];

  return (
    <div>
      <h1 className="page-title">Dashboard</h1>
      <p className="page-subtitle">Overview of customer complaint management</p>

      <div className="card-grid">
        {stats.map((stat) => (
          <div key={stat.label} className="card stat-card">
            <h3>{stat.label}</h3>
            <p>{stat.value}</p>
          </div>
        ))}
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
        <div className="card">
          <h3 style={{ marginTop: 0 }}>By Status</h3>
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {Object.entries(data.by_status || {}).map(([status, count]) => (
              <li key={status} style={{ display: "flex", justifyContent: "space-between", padding: "0.5rem 0" }}>
                <span style={{ textTransform: "capitalize" }}>{status.replace(/_/g, " ")}</span>
                <strong>{count}</strong>
              </li>
            ))}
          </ul>
        </div>
        <div className="card">
          <h3 style={{ marginTop: 0 }}>By Risk Level</h3>
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {Object.entries(data.by_risk || {}).map(([risk, count]) => (
              <li key={risk} style={{ display: "flex", justifyContent: "space-between", padding: "0.5rem 0" }}>
                <span style={{ textTransform: "capitalize" }}>{risk}</span>
                <strong>{count}</strong>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div style={{ marginTop: "1.5rem" }}>
        <Link to="/complaints/new" className="btn btn-primary">
          + New Complaint
        </Link>
      </div>
    </div>
  );
}
