import StatusBadge from "./StatusBadge";

export default function LeaveTable({ leaves, onApprove, onReject, showActions = false, showEmployee = false }) {
  if (!leaves.length) {
    return <p style={{ color: "#888", textAlign: "center", padding: 24 }}>No leave requests found.</p>;
  }

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
        <thead>
          <tr style={{ background: "#f8fafc", borderBottom: "2px solid #e2e8f0" }}>
            {showEmployee && <th style={th}>Employee</th>}
            <th style={th}>Start Date</th>
            <th style={th}>End Date</th>
            <th style={th}>Days</th>
            <th style={th}>Reason</th>
            <th style={th}>Status</th>
            {showActions && <th style={th}>Actions</th>}
          </tr>
        </thead>
        <tbody>
          {leaves.map((l) => (
            <tr key={l.id} style={{ borderBottom: "1px solid #e2e8f0" }}>
              {showEmployee && <td style={td}>{l.user_id}</td>}
              <td style={td}>{l.start_date}</td>
              <td style={td}>{l.end_date}</td>
              <td style={{ ...td, textAlign: "center" }}>{l.duration_days}</td>
              <td style={{ ...td, maxWidth: 200 }}>{l.reason}</td>
              <td style={td}><StatusBadge status={l.status} /></td>
              {showActions && (
                <td style={td}>
                  <button onClick={() => onApprove(l.id)} style={approveBtn}>Approve</button>
                  <button onClick={() => onReject(l.id)} style={rejectBtn}>Reject</button>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const th = { padding: "10px 14px", textAlign: "left", fontWeight: 600, color: "#374151", fontSize: 13 };
const td = { padding: "10px 14px", color: "#4b5563" };
const approveBtn = {
  padding: "4px 12px", background: "#16a34a", color: "white",
  border: "none", borderRadius: 4, cursor: "pointer", marginRight: 6, fontSize: 12,
};
const rejectBtn = {
  padding: "4px 12px", background: "#dc2626", color: "white",
  border: "none", borderRadius: 4, cursor: "pointer", fontSize: 12,
};
