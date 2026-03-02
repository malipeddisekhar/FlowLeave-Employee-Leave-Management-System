const colors = {
  PENDING: { bg: "#fff8e1", color: "#f59e0b", border: "#fcd34d" },
  APPROVED: { bg: "#f0fdf4", color: "#16a34a", border: "#86efac" },
  REJECTED: { bg: "#fef2f2", color: "#dc2626", border: "#fca5a5" },
};

export default function StatusBadge({ status }) {
  const s = colors[status] || { bg: "#f5f5f5", color: "#666", border: "#ddd" };
  return (
    <span style={{
      padding: "3px 10px",
      borderRadius: 12,
      fontSize: 12,
      fontWeight: 600,
      background: s.bg,
      color: s.color,
      border: `1px solid ${s.border}`,
      textTransform: "uppercase",
      letterSpacing: 0.5,
    }}>
      {status}
    </span>
  );
}
