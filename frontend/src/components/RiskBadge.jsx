const colors = {
  critical: { bg: "#fef2f2", text: "#dc2626", border: "#fecaca" },
  high: { bg: "#fff7ed", text: "#ea580c", border: "#fed7aa" },
  medium: { bg: "#fefce8", text: "#ca8a04", border: "#fef08a" },
  low: { bg: "#f0fdf4", text: "#16a34a", border: "#bbf7d0" },
};

export default function RiskBadge({ level }) {
  if (!level) return <span className="badge">—</span>;
  const style = colors[level] || colors.medium;
  return (
    <span
      className="badge"
      style={{
        background: style.bg,
        color: style.text,
        border: `1px solid ${style.border}`,
        padding: "0.25rem 0.625rem",
        borderRadius: "999px",
        fontSize: "0.75rem",
        fontWeight: 600,
        textTransform: "uppercase",
      }}
    >
      {level}
    </span>
  );
}
