import { useState } from "react";
import { api } from "./api";
import Brand from "./Brand";
import Dashboard from "./Dashboard";

const POINTS = [
  ["12 leads", "Reads the heart from 12 angles"],
  ["5 findings", "Explained in plain words"],
  ["5 models", "Four for signals, one for photos"]
];

export default function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token"));
  const [form, setForm] = useState({ email: "", password: "" });
  const [message, setMessage] = useState("");
  const [register, setRegister] = useState(false);
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setMessage("Please wait. The server may take a minute to wake up.");
    try {
      if (register) await api("/auth/register", { method: "POST", json: form });
      const data = await api("/auth/login", { method: "POST", json: form });
      sessionStorage.setItem("token", data.token);
      setToken(data.token);
    } catch (e) {
      setMessage(e.message);
    }
    setBusy(false);
  }

  if (token) return <Dashboard />;
  return (
    <div className="signin">
      <section className="signin-art">
        <h1>Understand your ECG in plain words</h1>
        <div className="screen">
          <span>MONITOR · EXAMPLE</span>
          <svg viewBox="0 0 600 140" width="100%" aria-hidden="true">
            <path pathLength="1" fill="none" stroke="#5cf2a0" strokeWidth="3"
              d="M0 80H90L110 66L130 80H165L180 94L198 14L216 112L232 80H285Q320 40 355 80H400L420 66L440 80H470L485 94L503 14L521 112L537 80H600" />
          </svg>
        </div>
        <div className="points">
          {POINTS.map(([head, text]) => (
            <div key={head}><b>{head}</b><small>{text}</small></div>
          ))}
        </div>
        <p>A student project. Not a medical diagnosis.</p>
      </section>
      <div className="signin-side">
        <div className="decor" aria-hidden="true">
          <span>♥</span><span>+</span><span>♥</span><span>+</span><span>♥</span><span>+</span>
          <svg viewBox="0 0 600 140" preserveAspectRatio="none">
            <path pathLength="1" d="M0 80H90L110 66L130 80H165L180 94L198 14L216 112L232 80H285Q320 40 355 80H400L420 66L440 80H470L485 94L503 14L521 112L537 80H600" />
          </svg>
        </div>
        <div className="welcome">
          <h2>Welcome to your heart check</h2>
          <p>Sign in to read your first ECG.</p>
        </div>
        <form onSubmit={submit}>
          <Brand />
          <div className="switch">
            {[["Sign in", false], ["Create account", true]].map(([label, value]) => (
              <button type="button" key={label} className={register === value ? "active" : ""}
                onClick={() => { setRegister(value); setMessage(""); }}>{label}</button>
            ))}
          </div>
          <label htmlFor="email">Email</label>
          <input id="email" type="email" required autoComplete="email" placeholder="you@example.com"
            value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <label htmlFor="password">Password</label>
          <div className="password">
            <input id="password" type={show ? "text" : "password"} required
              minLength={register ? 8 : undefined} maxLength={72}
              autoComplete={register ? "new-password" : "current-password"}
              value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            <button type="button" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
          </div>
          {register && <small className="note">Use at least 8 characters.</small>}
          <button className="primary" disabled={busy}>{register ? "Create account" : "Sign in"}</button>
          <p role="status">{message}</p>
        </form>
        <div className="steps">
          {[["1", "Sign in"], ["2", "Choose an ECG"], ["3", "Get your report"]].map(([n, text]) => (
            <div key={n}><i>{n}</i>{text}</div>
          ))}
        </div>
      </div>
    </div>
  );
}