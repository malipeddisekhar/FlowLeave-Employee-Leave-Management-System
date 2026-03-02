// Consolidated into LoginPage.jsx — use that instead.
export { default } from "./LoginPage";


export default function Login({ onLogin }) {
  const [form, setForm] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState({});
  const [apiError, setApiError] = useState("");
  const [loading, setLoading] = useState(false);

  const validate = () => {
    const errs = {};
    if (!form.email || !form.email.includes("@")) errs.email = "Valid email required";
    if (!form.password) errs.password = "Password required";
    return errs;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validate();
    if (Object.keys(errs).length) { setErrors(errs); return; }
    setErrors({}); setApiError(""); setLoading(true);
    try {
      const { data } = await authApi.login(form);
      saveSession(data.token, data.user);
      onLogin(data.user);
    } catch (err) {
      setApiError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={pageStyle}>
      <div style={cardStyle}>
        <h1 style={{ margin: "0 0 8px", fontSize: 24, fontWeight: 700 }}>FlowLeave</h1>
        <p style={{ margin: "0 0 24px", color: "#6b7280" }}>Sign in to your account</p>
        <Alert type="error" message={apiError} />
        <form onSubmit={handleSubmit}>
          <Field label="Email" error={errors.email}>
            <input type="email" style={inputStyle} placeholder="you@example.com"
              value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </Field>
          <Field label="Password" error={errors.password}>
            <input type="password" style={inputStyle} placeholder="••••••"
              value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </Field>
          <button type="submit" disabled={loading} style={btnStyle}>{loading ? "Signing in…" : "Sign In"}</button>
        </form>
      </div>
    </div>
  );
}

function Field({ label, error, children }) {
  return (
    <div style={{ marginBottom: 16 }}>
      <label style={{ display: "block", marginBottom: 6, fontSize: 14, fontWeight: 500, color: "#374151" }}>{label}</label>
      {children}
      {error && <p style={{ margin: "4px 0 0", fontSize: 12, color: "#dc2626" }}>{error}</p>}
    </div>
  );
}

const pageStyle = { minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#f9fafb" };
const cardStyle = { background: "#fff", borderRadius: 12, padding: "36px 40px", boxShadow: "0 1px 3px rgba(0,0,0,.1)", width: "100%", maxWidth: 380 };
const inputStyle = { width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 14, boxSizing: "border-box" };
const btnStyle = { width: "100%", padding: "10px", background: "#2563eb", color: "#fff", border: "none", borderRadius: 6, fontSize: 15, fontWeight: 600, cursor: "pointer", marginTop: 8 };
