import { NavLink } from "react-router-dom";

const links = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/complaints", label: "Complaints" },
  { to: "/complaints/new", label: "New Complaint" },
];

export default function Sidebar() {
  return (
    <aside
      style={{
        width: "240px",
        background: "var(--sidebar)",
        color: "var(--sidebar-text)",
        padding: "1.5rem 0",
        flexShrink: 0,
      }}
    >
      <div style={{ padding: "0 1.5rem 1.5rem" }}>
        <h2 style={{ margin: 0, color: "#fff", fontSize: "1.125rem", fontWeight: 700 }}>
          PCMS
        </h2>
        <p style={{ margin: "0.25rem 0 0", fontSize: "0.75rem", opacity: 0.7 }}>
          Pharma Complaint Management
        </p>
      </div>
      <nav>
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.end}
            style={({ isActive }) => ({
              display: "block",
              padding: "0.75rem 1.5rem",
              color: isActive ? "#fff" : "var(--sidebar-text)",
              background: isActive ? "rgba(255,255,255,0.1)" : "transparent",
              fontWeight: isActive ? 600 : 400,
              fontSize: "0.875rem",
            })}
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
