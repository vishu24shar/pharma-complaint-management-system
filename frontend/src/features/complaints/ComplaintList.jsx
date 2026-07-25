import { Link } from "react-router-dom";
import { useGetComplaintsQuery } from "../../api/complaintsApi";
import RiskBadge from "../../components/RiskBadge";

export default function ComplaintList() {
  const { data, isLoading, error } = useGetComplaintsQuery({});

  if (isLoading) return <p className="loading">Loading complaints...</p>;
  if (error) return <p className="empty">Unable to load complaints.</p>;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
        <div>
          <h1 className="page-title">Complaints</h1>
          <p className="page-subtitle">{data.total} total complaints</p>
        </div>
        <Link to="/complaints/new" className="btn btn-primary">
          + New Complaint
        </Link>
      </div>

      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Number</th>
              <th>Product</th>
              <th>Type</th>
              <th>Status</th>
              <th>AI Risk</th>
              <th>AI Status</th>
              <th>Received</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((c) => (
              <tr key={c.id}>
                <td>
                  <Link to={`/complaints/${c.id}`} style={{ color: "var(--primary)", fontWeight: 500 }}>
                    {c.complaint_number}
                  </Link>
                </td>
                <td>{c.product_name}</td>
                <td style={{ textTransform: "capitalize" }}>{c.complaint_type.replace(/_/g, " ")}</td>
                <td style={{ textTransform: "capitalize" }}>{c.status.replace(/_/g, " ")}</td>
                <td><RiskBadge level={c.ai_risk_level} /></td>
                <td style={{ textTransform: "capitalize" }}>{c.ai_analysis_status.replace(/_/g, " ")}</td>
                <td>{new Date(c.received_date).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {data.items.length === 0 && <p className="empty">No complaints yet.</p>}
      </div>
    </div>
  );
}
