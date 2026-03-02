// Consolidated into LoginPage.jsx (register mode) — use that instead.
export { default } from "./LoginPage";


export default function RegisterPage({ onLogin }) {
  const [form, setForm] = useState({ name: "", email: "", password: "", role: "EMPLOYEE" });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const validate = () => {
    if (!form.name.trim()) return "Name is required";
    if (!form.email.trim() || !/\S+@\S+\.\S+/.test(form.email)) return "Valid email is required";
    if (form.password.length < 6) return "Password must be at least 6 characters";
    return null;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const err = validate();
    if (err) { setError(err); return; }

    setLoading(true);
    try {
      await register(form);
      setSuccess(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div style={styles.container}>
        <div style={styles.card}>
          <h2 style={{ color:"#16a34a" }}>Registered successfully!</h2>
          <p>You can now sign in.</p>
          <button onClick={onLogin} style={styles.button}>Go to Login</button>
        </div>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h1 style={styles.title}>Create Account</h1>
        {error && <div style={styles.error}>{error}</div>}
        <form onSubmit={handleSubmit}>
          {["name","email","password"].map((field) => (
            <div key={field} style={styles.field}>
              <label style={styles.label}>{field.charAt(0).toUpperCase()+field.slice(1)}</label>
              <input
                type={field === "password" ? "password" : "text"}
                value={form[field]}
                onChange={(e) => setForm({ ...form, [field]: e.target.value })}
                style={styles.input}
              />
            </div>
          ))}
          <div style={styles.field}>
            <label style={styles.label}>Role</label>
            <select
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              style={styles.input}
            >
              <option value="EMPLOYEE">Employee</option>
              <option value="MANAGER">Manager</option>
            </select>
          </div>
          <button type="submit" disabled={loading} style={styles.button}>
            {loading ? "Registering..." : "Register"}
          </button>
        </form>
        <p style={styles.link}>
          Already have an account?{" "}
          <span onClick={onLogin} style={styles.linkText}>Sign in</span>
        </p>
      </div>
    </div>
  );
}

const styles = {
  container: { display:"flex", justifyContent:"center", alignItems:"center", minHeight:"100vh", background:"#f5f7fb" },
  card: { background:"#fff", borderRadius:8, padding:40, width:360, boxShadow:"0 2px 12px rgba(0,0,0,0.1)" },
  title: { margin:0, fontSize:24, fontWeight:700, color:"#1a1a2e" },
  error: { background:"#fef2f2", border:"1px solid #fca5a5", color:"#dc2626", padding:"10px 12px", borderRadius:6, marginBottom:16, fontSize:14 },
  field: { marginBottom:16 },
  label: { display:"block", fontSize:13, fontWeight:600, color:"#374151", marginBottom:4 },
  input: { width:"100%", padding:"10px 12px", border:"1px solid #d1d5db", borderRadius:6, fontSize:14, boxSizing:"border-box" },
  button: { width:"100%", padding:"11px", background:"#4f46e5", color:"#fff", border:"none", borderRadius:6, fontSize:15, fontWeight:600, cursor:"pointer" },
  link: { textAlign:"center", fontSize:13, color:"#666", marginTop:16 },
  linkText: { color:"#4f46e5", cursor:"pointer", fontWeight:600 },
};
