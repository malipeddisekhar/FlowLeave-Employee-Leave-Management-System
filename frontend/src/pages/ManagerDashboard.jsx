import { useState, useEffect } from "react";
import { getPendingLeaves, approveLeave, rejectLeave } from "../api/leave";
import LeaveTable from "../components/LeaveTable";
import ErrorMessage from "../components/ErrorMessage";

export default function ManagerDashboard({ user, onLogout }) {
  const [leaves, setLeaves] = useState([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => { loadLeaves(); }, []);

  const loadLeaves = async () => {
    try {
      const res = await getPendingLeaves();
      setLeaves(res.data.leaves);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load leaves.");
    }
  };

  const handleApprove = async (id) => {
    setError(""); setMessage("");
    try {
      await approveLeave(id);
      setMessage("Leave approved successfully.");
      await loadLeaves();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to approve leave.");
    }
  };

  const handleReject = async (id) => {
    setError(""); setMessage("");
    try {
      await rejectLeave(id);
      setMessage("Leave rejected.");
      await loadLeaves();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to reject leave.");
    }
  };

  return (
    <div style={{ minHeight: "100vh", background: "#f1f5f9" }}>
      <nav style={navStyle}>
        <span style={{ fontWeight: 700, fontSize: 18, color: "#1e40af" }}>FlowLeave</span>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <span style={{ color: "#374151", fontSize: 14 }}>Manager: <b>{user.name}</b></span>
          <button onClick={onLogout} style={logoutBtn}>Logout</button>
        </div>
      </nav>

      <div style={{ maxWidth: 900, margin: "0 auto", padding: "32px 20px" }}>
        <div style={{ background: "white", borderRadius: 10, padding: 28, boxShadow: "0 1px 4px rgba(0,0,0,0.06)", border: "1px solid #e2e8f0" }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 20 }}>
            <h2 style={{ margin: 0, color: "#111827", fontSize: 18, fontWeight: 700 }}>
              Pending Leave Requests
            </h2>
            <span style={{ background: "#fef3c7", color: "#b45309", padding: "4px 12px", borderRadius: 20, fontSize: 13, fontWeight: 600 }}>
              {leaves.length} pending
            </span>
          </div>
          <ErrorMessage message={error} />
          {message && <div style={successStyle}>{message}</div>}
          <LeaveTable
            leaves={leaves}
            onApprove={handleApprove}
            onReject={handleReject}
            showActions={true}
            showEmployee={true}
          />
        </div>
      </div>
    </div>
  );
}

const navStyle = { background: "white", padding: "14px 24px", display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #e2e8f0" };
const logoutBtn = { padding: "6px 14px", background: "transparent", border: "1px solid #d1d5db", borderRadius: 5, cursor: "pointer", fontSize: 13, color: "#374151" };
const successStyle = { background: "#f0fdf4", border: "1px solid #86efac", color: "#16a34a", padding: "10px 14px", borderRadius: 6, marginBottom: 16, fontSize: 14 };
