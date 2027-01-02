import { useEffect, useState } from "react";
import { wakeEcho } from "./echoServer";

import { api } from "./api";
import Dashboard from "./Dashboard";
import "./login.css";

const ICONS = {
  logo: "M12 21S3 15 3 8.8C3 6 5 4 7.6 4c1.8 0 3.4 1 4.4 2.6C13 5 14.600 4 16.400 4 19 4 21 6 21 8.800 21 15 12 21 12 21zM4 12h4l2-3 3 6 2-3h5",
  home: "M3 11l9-8 9 8M5 10v10h14V10",
  info: "M12 3a9 9 0 100 18 9 9 0 000-18zM12 11v6M12 7v1",
  star: "M12 3l2.6 5.6 6 .7-4.4 4.1 1.2 6-5.4-3-5.4 3 1.2-6-4.4-4.1 6-.7z",
  leads: "M12 3l9 5-9 5-9-5zM3 13l9 5 9-5",
  chart: "M5 20v-6M12 20V9M19 20V4",
  chip: "M7 7h10v10H7zM10 2v5M14 2v5M10 17v5M14 17v5M2 10h5M2 14h5M17 10h5M17 14h5",
  cap: "M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5",
  mail: "M3 6h18v12H3zM3 7l9 7 9-7",
  lock: "M6 11h12v9H6zM8 11V8a4 4 0 018 0v3",
  enter: "M14 4h6v16h-6M4 12h11M11 8l4 4-4 4",
  user: "M12 4a4 4 0 100 8 4 4 0 000-8zM4 21c1-5 15-5 16 0",
  wave: "M2 12h5l2-6 4 12 3-9 2 3h4",
  report: "M6 3h9l4 4v14H6zM9 12h7M9 16h7"
};

function Icon({ name, size = 22 }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} aria-hidden="true">
      <path d={ICONS[name]} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

const INFO = {
  About: "CardioLens is a student project that reads ECGs and heart ultrasound pictures with machine learning and deep learning.",
  Features: "ECG signal and photo reading, ultrasound outlines with ejection fraction, sample patients and ECG history.",
  ecg: "A 12-lead ECG records the heart's electricity. We check for five findings.",
  echo: "Heart ultrasound shows the chambers. We outline them and estimate how much blood is pumped out.",
  models: "XGBoost, CNN, ResNet, CNN-Transformer and ResNet34 read ECGs. SegFormer reads ultrasound."
};

const CARDS = [
  ["ecg", "wave", "ECG", "Signal files or a photo"],
  ["echo", "logo", "Ultrasound", "Chambers and pumping"],
  ["models", "chip", "6 models", "Machine and deep learning"]
];
export default function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token"));
  const [form, setForm] = useState({ email: "", password: "" });
  const [message, setMessage] = useState("");
  const [register, setRegister] = useState(false);
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const [info, setInfo] = useState("");
  const [photo, setPhoto] = useState(true);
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

  const toggle = (name) => setInfo(info === name ? "" : name);

  if (token) return <Dashboard />;
  return (
    <div className="lg">
      <section className="lg-left">
        <header>
          <span className="lg-name"><Icon name="logo" size={44} /><span>Cardio<em>Lens</em></span></span>
          <nav>
            <button className={info ? "" : "on"} onClick={() => setInfo("")}><Icon name="home" size={18} />Home</button>
            <button className={info === "About" ? "on" : ""} onClick={() => toggle("About")}><Icon name="info" size={18} />About</button>
            <button className={info === "Features" ? "on" : ""} onClick={() => toggle("Features")}><Icon name="star" size={18} />Features</button>
          </nav>
        </header>

        <div className="lg-hero">
          <div>
            <h1>Understand your <em>heart</em> in plain words</h1>
            <p>Read an ECG or a heart ultrasound with ease.</p>
          </div>
          <div className="lg-heart" aria-hidden="true">
            {photo ? <img src="/heart.png" alt="" onError={() => setPhoto(false)} /> : <Icon name="logo" size={190} />}
          </div>
        </div>

        <div className="lg-monitor">
          <span>● MONITOR · EXAMPLE</span>
          <b>♥ 72 BPM</b>
          <svg viewBox="0 0 600 120" preserveAspectRatio="none" aria-hidden="true">
            <path pathLength="1" d="M0 70H110l12-4 14-24 12 34 10-10h22q12 10 22 0h60l10-6 14 14 16-68 14 90 14-36h20q16-34 34 0h90l12 6 12-44 8 58 10-20h84" />
          </svg>
        </div>

        <div className="lg-cards">
          {CARDS.map(([key, icon, head, text]) => (
            <button key={key} className={info === key ? "on" : ""} onClick={() => toggle(key)}>
              <Icon name={icon} size={32} />
              <span><b>{head}</b>{text}</span>
              <i>→</i>
            </button>
          ))}
        </div>

        <p className="lg-note" role="status">
          <Icon name={info ? "info" : "cap"} />
          {info ? INFO[info] : "A student project. Not a medical diagnosis."}
        </p>
      </section>

      <main className="lg-right">
        <p className="lg-motto">Better Insights.<br />Healthier Tomorrow.</p>
        <form onSubmit={submit}>
          <div className="lg-brand">
            <Icon name="logo" size={64} />
            <h2>Cardio<em>Lens</em></h2>
            <small>Heart analysis assistant</small>
          </div>
          <div className="lg-welcome">
            <h3>Welcome to your heart check</h3>
            <p>Sign in to run your first test.</p>
          </div>
          <div className="lg-switch">
            {[["Sign in", false, "enter"], ["Create account", true, "user"]].map(([label, value, icon]) => (
              <button type="button" key={label} className={register === value ? "on" : ""}
                onClick={() => { setRegister(value); setMessage(""); }}><Icon name={icon} size={18} />{label}</button>
            ))}
          </div>
          <label htmlFor="email"><Icon name="mail" size={18} />Email</label>
          <input id="email" type="email" required autoComplete="email" placeholder="you@example.com"
            value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <label htmlFor="password"><Icon name="lock" size={18} />Password</label>
          <div className="lg-pass">
            <input id="password" type={show ? "text" : "password"} required placeholder="Enter your password"
              minLength={register ? 8 : undefined} maxLength={72}
              autoComplete={register ? "new-password" : "current-password"}
              value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            <button type="button" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
          </div>
          {register && <small>Use at least 8 characters.</small>}
          <button className="lg-go" disabled={busy}><Icon name="enter" size={20} />{register ? "Create account" : "Sign in"} →</button>
          <p className="lg-msg" role="status">{message}</p>
          <ol>
            {[["user", "Sign in"], ["wave", "Choose a test"], ["report", "Get your report"]].map(([icon, text], n) => (
              <li key={text}><i>{n + 1}</i><Icon name={icon} />{text}</li>
            ))}
          </ol>
        </form>
      </main>
    </div>
  );
}
