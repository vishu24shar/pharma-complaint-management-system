import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useCreateComplaintMutation } from "../../api/complaintsApi";

const initialForm = {
  source: "customer",
  product_name: "",
  product_lot: "",
  batch_number: "",
  ndc_sku: "",
  manufacturing_site: "",
  complaint_type: "quality",
  severity: "minor",
  description: "",
  reporter_name: "",
  reporter_contact: "",
};

export default function ComplaintForm() {
  const [form, setForm] = useState(initialForm);
  const [createComplaint, { isLoading, error }] = useCreateComplaintMutation();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const result = await createComplaint(form).unwrap();
      navigate(`/complaints/${result.id}`);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div>
      <h1 className="page-title">New Complaint</h1>
      <p className="page-subtitle">Submit a customer complaint for AI-assisted triage</p>

      <form onSubmit={handleSubmit} className="card">
        <div className="form-grid">
          <div className="form-group">
            <label>Source</label>
            <select name="source" value={form.source} onChange={handleChange}>
              <option value="customer">Customer</option>
              <option value="hcp">Healthcare Professional</option>
              <option value="regulatory">Regulatory</option>
              <option value="internal">Internal</option>
            </select>
          </div>
          <div className="form-group">
            <label>Reporter Name</label>
            <input name="reporter_name" value={form.reporter_name} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>Product Name *</label>
            <input name="product_name" value={form.product_name} onChange={handleChange} required />
          </div>
          <div className="form-group">
            <label>Product Lot</label>
            <input name="product_lot" value={form.product_lot} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>Batch Number</label>
            <input name="batch_number" value={form.batch_number} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>NDC / SKU</label>
            <input name="ndc_sku" value={form.ndc_sku} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>Manufacturing Site</label>
            <input name="manufacturing_site" value={form.manufacturing_site} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>Complaint Type</label>
            <select name="complaint_type" value={form.complaint_type} onChange={handleChange}>
              <option value="quality">Quality</option>
              <option value="packaging">Packaging</option>
              <option value="labeling">Labeling</option>
              <option value="adverse_event">Adverse Event</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div className="form-group">
            <label>Severity</label>
            <select name="severity" value={form.severity} onChange={handleChange}>
              <option value="minor">Minor</option>
              <option value="major">Major</option>
              <option value="critical">Critical</option>
            </select>
          </div>
          <div className="form-group">
            <label>Reporter Contact</label>
            <input name="reporter_contact" value={form.reporter_contact} onChange={handleChange} />
          </div>
          <div className="form-group full-width">
            <label>Description *</label>
            <textarea
              name="description"
              value={form.description}
              onChange={handleChange}
              required
              minLength={10}
              placeholder="Describe the complaint in detail..."
            />
          </div>
        </div>

        {error && <p style={{ color: "var(--critical)" }}>Failed to create complaint.</p>}

        <div style={{ marginTop: "1.5rem", display: "flex", gap: "0.75rem" }}>
          <button type="submit" className="btn btn-primary" disabled={isLoading}>
            {isLoading ? "Submitting..." : "Submit Complaint"}
          </button>
          <button type="button" className="btn btn-secondary" onClick={() => navigate("/complaints")}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}
