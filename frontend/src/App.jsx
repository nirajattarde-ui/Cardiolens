import { useEffect, useState } from "react";
import { api } from "./api";
import { wakeEcho } from "./echoServer";
import Dashboard from "./Dashboard";
import "./login.css";

const HEART = "M12 21S3 15 3 8.8C3 6 5 4 7.6 4c1.8 0 3.4 1 4.4 2.6C13 5 14.6 4 16.4 4 19 4 21 6 21 8.8 21 15 12 21 12 21zM4 12h4l2-3 3 6 2-3h5";

const FEATURES = [
  ["Five ECG findings", "Normal, heart attack signs, ST/T changes, conduction problem and thickened heart."],
  ["Signal or photo", "Upload 12-lead signal files, or a picture of an ECG (experimental)."],
  ["Heart ultrasound", "Colours the heart chambers and estimates how much blood is pumped out."],
  ["ECG paper view", "See all 12 leads the way they look on paper."],
  ["Printable report", "Plain-words ECG answers with a score for each finding."],
  ["Past reports", "Your earlier ECG results stay saved in your account."],
];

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
    <div className="lg">
      <header className="lg-head">
        <h1>Understand your heart in plain words</h1>
        <p>CardioLens reads ECGs and heart ultrasound using machine learning and deep learning.</p>
      </header>

      <main className="lg-card">
        <div className="lg-logo">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d={HEART} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <p className="lg-name">Cardio<em>Lens</em></p>
        <h2>{register ? "Create account" : "Welcome!"}</h2>
        <p className="lg-sub">{register ? "It takes a few seconds." : "Sign in to run your first test."}</p>
        <form onSubmit={submit}>
          <label htmlFor="email">Email</label>
          <input id="email" type="email" required autoComplete="email" placeholder="you@example.com"
            value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <label htmlFor="password">Password</label>
          <div className="lg-pass">
            <input id="password" type={show ? "text" : "password"} required placeholder="Your password"
              minLength={register ? 8 : undefined} maxLength={72}
              autoComplete={register ? "new-password" : "current-password"}
              value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            <button type="button" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
          </div>
          {register && <small>Use at least 8 characters.</small>}
          <button className="lg-go" disabled={busy}>{register ? "Create account" : "Sign in"}</button>
        </form>
        <p className="lg-msg" role="status">{message}</p>
        <p className="lg-swap">
          {register ? "Already have an account? " : "New here? "}
          <button type="button" onClick={() => { setRegister(!register); setMessage(""); }}>
            {register ? "Sign in" : "Create account"}
          </button>
        </p>
        <p className="lg-note">A student project. Not a medical diagnosis.</p>
      </main>

      <ul className="lg-features">
        {FEATURES.map(([title, text]) => (
          <li key={title}><b>{title}</b>{text}</li>
        ))}
      </ul>
    </div>
  );
}