import { useEffect, useState } from "react";
import { api } from "./api";
import Brand from "./Brand";
import History from "./History";
import { NAMES } from "./Result";
import ResultView from "./ResultView";

import { Loading, Patients } from "./Extras";
import "./theme.css";
import Echo from "./Echo";

export default function Dashboard() {
  const [tab, setTab] = useState("Home");
  const [samples, setSamples] = useState([]);
  const [output, setOutput] = useState(null);
  const [selected, setSelected] = useState("NORM");
  const [message, setMessage] = useState("");

  useEffect(() => {
    api("/samples").then(setSamples).catch((e) => setMessage(e.message));
  }, []);

  function open(name) {
    setTab(name);
    setOutput(null);
    setMessage("");
  }

  async function run(path, body) {
    setMessage("Analysing...");
    setOutput(null);
    try {
      const data = await api(path, { method: "POST", body });
      setOutput(data);
      const sorted = [...data.result].sort((a, b) => b.score - a.score);
      const problem = sorted.find((r) => r.found && r.code !== "NORM");
      setSelected((problem || sorted[0]).code);
      setMessage("");
    } catch (e) {
      setMessage(e.message);
    }
  }

  function upload(event, path) {
    event.preventDefault();
    run(path, new FormData(event.target));
  }

  const choosing = ["Sample", "Signal", "Picture"].includes(tab) && !output;

  return (
    <div className="app">
      <header className="topbar">
        <Brand />
        <nav>
          <button className={tab === "Home" ? "active" : ""} onClick={() => open("Home")}>Home</button>
          <button className={["Sample", "Signal", "Picture"].includes(tab) ? "active" : ""} onClick={() => open("Sample")}>ECG test</button>
          <button className={tab === "Echo" ? "active" : ""} onClick={() => open("Echo")}>Ultrasound</button>
          <button className={tab === "History" ? "active" : ""} onClick={() => open("History")}>Past reports</button>
          <button onClick={() => { sessionStorage.clear(); location.reload(); }}>Log out</button>
        </nav>
      </header>
      <main>
        {tab === "Home" && (
          <>
            <section className="hero">
              <div>
                <h1>Check your <em>heart</em></h1>
                <p>Choose the test you want to run.</p>
              </div>
            </section>
            <div className="home">
              <button onClick={() => open("Sample")}>
                <svg viewBox="0 0 120 50" aria-hidden="true"><path d="M2 30h28l6-10 8 20 10-36 10 42 8-16h46" /></svg>
                <b>ECG test</b>
                <span>Reads the heart's electricity from signal files or a photo. Gives five findings.</span>
                <i>Start ECG →</i>
              </button>
              <button onClick={() => open("Echo")}>
                <svg viewBox="0 0 120 50" aria-hidden="true"><path d="M60 3 24 42q36 12 72 0zM48 20q12-8 24 0M40 29q20-10 40 0M34 36q26-11 52 0" /></svg>
                <b>Heart ultrasound</b>
                <span>Outlines the heart chambers and estimates how much blood is pumped out.</span>
                <i>Start ultrasound →</i>
              </button>
            </div>
            <p className="note">A student project. Not a medical diagnosis.</p>
          </>
        )}
        {choosing && (
          <section className="hero">
            <div>
              <h1>Read an <em>ECG</em></h1>
              <p>Pick a sample patient or upload your own file.</p>
            </div>
            <svg viewBox="0 0 400 60" preserveAspectRatio="none" aria-hidden="true">
              <path pathLength="1" d="M0 38H60l8-4 8-14 9 22 8-4h30q10 9 20 0h34l7-5 9 9 10-40 9 52 9-16h30q14-22 28 0h123" />
            </svg>
          </section>
        )}
        {choosing && (
          <nav className="source">
            {[["Sample", "Sample patients"], ["Signal", "Upload signal files"], ["Picture", "Upload ECG photo"]].map(([name, label]) => (
              <button key={name} className={tab === name ? "active" : ""} onClick={() => open(name)}>{label}</button>
            ))}
          </nav>
        )}
        {choosing && tab === "Sample" && (
          <Patients samples={samples} onPick={(id) => run(`/samples/${id}/predict`)} />
        )}
        {choosing && tab === "Signal" && (
          <form className="card" onSubmit={(e) => upload(e, "/predict/signal")}>
            <label>.hea <input type="file" name="hea" accept=".hea" required /></label>
            <label>.dat <input type="file" name="dat" accept=".dat" required /></label>
            <button>Analyse</button>
          </form>
        )}
        {choosing && tab === "Picture" && (
          <form className="card" onSubmit={(e) => upload(e, "/predict/image")}>
            <p>Experimental. Works with 12-lead ECGs in 3×4, 6×2 or 12-row layouts. Crop to the grid first. Real printouts and photos may still give wrong results. Not a medical diagnosis.</p>
            <input type="file" name="picture" accept="image/*" required />
            <button>Analyse</button>
          </form>
        )}
        {tab === "Echo" && <Echo />}
        {tab === "History" && (
          <>
            <section className="hero">
              <div>
                <h1>Past <em>reports</em></h1>
                <p>Every ECG you have checked, newest first.</p>
              </div>
            </section>
            <History />
          </>
        )}

        {message === "Analysing..." ? <Loading /> : <p>{message}</p>}
        {output && (
          <ResultView output={output} selected={selected} onSelect={setSelected} onClose={() => open(tab)} />
        )}
      </main>
    </div>
  );
}