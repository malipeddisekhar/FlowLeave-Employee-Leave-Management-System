import { useState, useEffect } from "react";
import { getBalance, applyLeave, getMyLeaves } from "../api/leave";
import LeaveTable from "../components/LeaveTable";
import ErrorMessage from "../components/ErrorMessage";

export default function EmployeeDashboard({ user, onLogout }) {
  const [balance, setBalance] = useState(null);
  const [leaves, setLeaves] = useState([]);
  const [form, setForm] = useState({ start_date: "", end_date: "", reason: "" });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("history");

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [balRes, leavesRes] = await Promise.all([getBalance(), getMyLeaves()]);
      setBalance(balRes.data.leave_balance);
      setLeaves(leavesRes.data.leaves);
    } catch {}
  };

  const handleApply = async (e) => {
    e.preventDefault();
    setError(""); setSuccess("");

    if (!form.start_date || !form.end_date || !form.reason) return setError("All fields are required.");
    if (form.end_date <= form.start_date) return setError("End date must be after start date.");
    if (new Date(form.start_date) < new Date().setHours(0,0,0,0)) return setError("Start date cannot be in the past.");

    setLoading(true);
    try {
      await applyLeave(form);
      setSuccess("Leave request submitted successfully!");
      setForm({ start_date: "", end_date: "", reason: "" });
      await loadData();
      setActiveTab("history");
    } catch (err) {
      setError(err.response?.data?.error || "Failed to apply for leave.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", background: "#f1f5f9" }}>
      <nav style={navStyle}>
        <span style={{ fontWeight: 700, fontSize: 18, color: "#1e40af" }}>FlowLeave</span>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <span style={{ color: "#374151", fontSize: 14 }}>Hello, <b>{user.name}</b></span>
          {balance !== null && (
            <span style={{ background: "#dbeafe", color: "#1e40af", padding: "4px 12px", borderRadius: 20, fontSize: 13, fontWeight: 600 }}>
              {balance} days left
            </span>
          )}
          <button onClick={onLogout} style={logoutBtn}>Logout</button>
        </div>
      </nav>

      <div style={{ maxWidth: 860, margin: "0 auto", padding: "32px 20px" }}>
        <div style={{ display: "flex", gap: 0, marginBottom: 24, background: "white", borderRadius: 8, overflow: "hidden", border: "1px solid #e2e8f0" }}>
          {["history", "apply"].map(tab => (
            <button key={tab} onClick={() => setActiveTab(tab)} style={{
              flex: 1, padding: "12px 20px", border: "none", cursor: "pointer", fontWeight: 600, fontSize: 14,
              background: activeTab === tab ? "#1e40af" : "white",
              color: activeTab === tab ? "white" : "#374151",
            }}>
              {tab === "history" ? "My Leave History" : "Apply for Leave"}
            </button>
          ))}
        </div>

        {activeTab === "history" && (
          <div style={card}>
            <h2 style={cardTitle}>Leave History</h2>
            <LeaveTable leaves={leaves} />
          </div>
        )}

        {activeTab === "apply" && (
          <div style={card}>
            <h2 style={cardTitle}>Apply for Leave</h2>
            <ErrorMessage message={error} />
            {success && <div style={{ ...successStyle }}>{success}</div>}
            <form onSubmit={handleApply}>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 14 }}>
                <div>
                  <label style={label}>Start Date</label>
                  <input type="date" value={form.start_date}
                    onChange={e => setForm({ ...form, start_date: e.target.value })}
                    style={inputStyle} min={new Date().toISOString().split("T")[0]} />
                </div>
                <div>
                  <label style={label}>End Date</label>
                  <input type="date" value={form.end_date}
                    onChange={e => setForm({ ...form, end_date: e.target.value })}
                    style={inputStyle} min={form.start_date || new Date().toISOString().split("T")[0]} />
                </div>
              </div>
              <div style={{ marginBottom: 18 }}>
                <label style={label}>Reason</label>
                <textarea value={form.reason} onChange={e => setForm({ ...form, reason: e.target.value })}
                  rows={3} placeholder="Briefly describe the reason for your leave..."
                  style={{ ...inputStyle, resize: "vertical" }} />
              </div>
              <button type="submit" disabled={loading} style={btnStyle}>
                {loading ? "Submitting..." : "Submit Leave Request"}
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
}

const navStyle = { background: "white", padding: "14px 24px", display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #e2e8f0" };
const card = { background: "white", borderRadius: 10, padding: 28, boxShadow: "0 1px 4px rgba(0,0,0,0.06)", border: "1px solid #e2e8f0" };
const cardTitle = { margin: "0 0 20px 0", color: "#111827", fontSize: 18, fontWeight: 700 };
const label = { display: "block", marginBottom: 6, fontWeight: 500, color: "#374151", fontSize: 13 };
const inputStyle = { width: "100%", padding: "9px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 14, boxSizing: "border-box" };
const btnStyle = { padding: "10px 24px", background: "#1e40af", color: "white", border: "none", borderRadius: 6, fontSize: 14, fontWeight: 600, cursor: "pointer" };
const logoutBtn = { padding: "6px 14px", background: "transparent", border: "1px solid #d1d5db", borderRadius: 5, cursor: "pointer", fontSize: 13, color: "#374151" };
const successStyle = { background: "#f0fdf4", border: "1px solid #86efac", color: "#16a34a", padding: "10px 14px", borderRadius: 6, marginBottom: 16, fontSize: 14 };
