import { useState } from "react";
import { api } from "./api";
import Dashboard from "./Dashboard";

export default function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token"));
  const [form, setForm] = useState({ email: "", password: "" });
  const [message, setMessage] = useState("");

  async function submit(register) {
    setMessage("Please wait...");
    try {
      if (register) await api("/auth/register", { method: "POST", json: form });
      const data = await api("/auth/login", { method: "POST", json: form });
      sessionStorage.setItem("token", data.token);
      setToken(data.token);
    } catch (e) {
      setMessage(e.message);
    }
  }

  if (token) return <Dashboard />;
  return (
    <main className="card login">
      <h1>CardioLens</h1>
      {["email", "password"].map((key) => (
        <input key={key} type={key} placeholder={key} value={form[key]}
          onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
      ))}
      <button onClick={() => submit(false)}>Log in</button>
      <button onClick={() => submit(true)}>Create account</button>
      <p>{message}</p>
    </main>
  );
}