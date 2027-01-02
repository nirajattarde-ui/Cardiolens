import { useEffect, useState } from "react";
import { api } from "./api";
import Dashboard from "./Dashboard";
import { wakeEcho } from "./echoServer";
import "./login.css";

const ICONS = {
  heart: "M12 21S3 15 3 8.8C3 6 5 4 7.6 4c1.8 0 3.4 1 4.4 2.6C13 5 14.6 4 16.4 4 19 4 21 6 21 8.8 21 15 12 21 12 21zM4 12h4l2-3 3 6 2-3h5",
  pulse: "M2 12h5l2-6 4 12 3-9 2 3h4",
  scan: "M12 3 4 18q8 4 16 0zM9 11q3-2 6 0M7.5 15q4.5-2.5 9 0",
  report: "M6 3h9l4 4v14H6zM9 12h7M9 16h7",
};

function Icon({ name }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d={ICONS[name]} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token"));
  const [form, setForm] = useState({ email: "", password: "" });
  const [message, setMessage] = useState("");
  const [register, setRegister] = useState(false);
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    wakeEcho();
    const timer = setInterval(() => { if (!document.hidden) wakeEcho(); }, 10 * 60 * 1000);
    return () => clearInterval(timer);
  }, []);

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
    <main className="lg">
      {["pulse", "scan", "report"].map((name) => (
        <span key={name} className={`lg-bubble ${name}`}><Icon name={name} /></span>
      ))}
      <svg className="lg-line" viewBox="0 0 400 100" preserveAspectRatio="none" aria-hidden="true">
        <path d="M0 70h120l10-8 10 8h30l16-60 18 86 14-26h40q16-26 32 0h110" />
      </svg>

      <form className="lg-card" onSubmit={submit}>
        <div className="lg-logo"><Icon name="heart" /></div>
        <p className="lg-name">Cardio<em>Lens</em></p>
        <h1>{register ? "Create your account" : "Welcome back!"}</h1>
        <p className="lg-sub">ECG and heart ultrasound analysis</p>

        <label htmlFor="email">Email</label>
        <input id="email" type="email" required autoComplete="email" placeholder="you@example.com"
          value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />

        <label htmlFor="password">Password</label>
        <div className="lg-pass">
          <input id="password" type={show ? "text" : "password"} required
            placeholder={register ? "At least 8 characters" : "Your password"}
            minLength={register ? 8 : undefined} maxLength={72}
            autoComplete={register ? "new-password" : "current-password"}
            value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <button type="button" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
        </div>

        <button className="lg-go" disabled={busy}>{register ? "Create account" : "Sign in"}</button>
        <p className="lg-msg" role="status">{message}</p>
        <p className="lg-swap">
          {register ? "Already have an account?" : "New here?"}{" "}
          <button type="button" onClick={() => { setRegister(!register); setMessage(""); }}>
            {register ? "Sign in" : "Create account"}
          </button>
        </p>
        <p className="lg-note">A student project. Not a medical diagnosis.</p>
      </form>
    </main>
  );
}