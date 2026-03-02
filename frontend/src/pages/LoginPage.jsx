import { useState } from "react";
import { login, register } from "../api/auth";
import ErrorMessage from "../components/ErrorMessage";

export default function LoginPage({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "", role: "EMPLOYEE" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    // Client-side validation
    if (!form.email || !form.password) return setError("Email and password are required.");
    if (mode === "register" && !form.name) return setError("Name is required.");
    if (mode === "register" && form.password.length < 6) return setError("Password must be at least 6 characters.");

    setLoading(true);
    try {
      let res;
      if (mode === "login") {
        res = await login({ email: form.email, password: form.password });
        const { token, user } = res.data;
        localStorage.setItem("token", token);
        localStorage.setItem("user", JSON.stringify(user));
        onLogin(user);
      } else {
        await register({ name: form.name, email: form.email, password: form.password, role: form.role });
        setMode("login");
        setError("");
        setForm({ ...form, name: "" });
        alert("Registered successfully! Please log in.");
      }
    } catch (err) {
      setError(err.response?.data?.error || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  const input = (name, type, placeholder) => (
    <input
      type={type} placeholder={placeholder} value={form[name]}
      onChange={(e) => setForm({ ...form, [name]: e.target.value })}
      style={inputStyle} required
    />
  );

  return (
    <div style={{ minHeight: "100vh", background: "#f1f5f9", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ background: "white", padding: 40, borderRadius: 12, width: 380, boxShadow: "0 4px 24px rgba(0,0,0,0.08)" }}>
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div style={{ fontSize: 28, fontWeight: 700, color: "#1e40af" }}>FlowLeave</div>
          <div style={{ fontSize: 14, color: "#6b7280", marginTop: 4 }}>
            {mode === "login" ? "Sign in to your account" : "Create a new account"}
          </div>
        </div>
        <ErrorMessage message={error} />
        <form onSubmit={handleSubmit}>
          {mode === "register" && input("name", "text", "Full Name")}
          {input("email", "email", "Email")}
          {input("password", "password", "Password")}
          {mode === "register" && (
            <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} style={inputStyle}>
              <option value="EMPLOYEE">Employee</option>
              <option value="MANAGER">Manager</option>
            </select>
          )}
          <button type="submit" disabled={loading} style={btnStyle}>
            {loading ? "Please wait..." : mode === "login" ? "Sign In" : "Register"}
          </button>
        </form>
        <div style={{ textAlign: "center", marginTop: 16, fontSize: 14, color: "#6b7280" }}>
          {mode === "login" ? "Don't have an account? " : "Already registered? "}
          <span onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}
            style={{ color: "#1e40af", cursor: "pointer", fontWeight: 600 }}>
            {mode === "login" ? "Register" : "Log In"}
          </span>
        </div>
      </div>
    </div>
  );
}

const inputStyle = {
  width: "100%", padding: "10px 12px", marginBottom: 12, border: "1px solid #d1d5db",
  borderRadius: 6, fontSize: 14, boxSizing: "border-box", outline: "none",
};
const btnStyle = {
  width: "100%", padding: "11px", background: "#1e40af", color: "white",
  border: "none", borderRadius: 6, fontSize: 15, fontWeight: 600, cursor: "pointer", marginTop: 4,
};
