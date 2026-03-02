export default function ErrorMessage({ message }) {
  if (!message) return null;
  return (
    <div style={{
      background: "#fef2f2",
      border: "1px solid #fca5a5",
      color: "#dc2626",
      padding: "10px 14px",
      borderRadius: 6,
      marginBottom: 16,
      fontSize: 14,
    }}>
      {message}
    </div>
  );
}
