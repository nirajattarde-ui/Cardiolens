import { useEffect, useState } from "react";
import { api } from "./api";
import EcgViewer from "./EcgViewer";

const NAMES = { NORM: "Normal", MI: "Heart attack signs", STTC: "ST/T changes",
  CD: "Conduction problem", HYP: "Thickened heart" };

export default function Dashboard() {
  const [samples, setSamples] = useState([]);
  const [signal, setSignal] = useState(null);
  const [output, setOutput] = useState(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    api("/samples").then(setSamples).catch((e) => setMessage(e.message));
  }, []);

  async function run(task) {
    setMessage("Analysing...");
    setOutput(null);
    setSignal(null);
    try {
      await task();
      setMessage("");
    } catch (e) {
      setMessage(e.message);
    }
  }

  const openSample = (id) => run(async () => {
    setSignal((await api(`/samples/${id}/signal`)).signal);
    setOutput(await api(`/samples/${id}/predict`, { method: "POST" }));
  });

  function upload(event, path) {
    event.preventDefault();
    const body = new FormData(event.target);
    run(async () => setOutput(await api(path, { method: "POST", body })));
  }

  return (
    <main>
      <header>
        <h1>CardioLens</h1>
        <button onClick={() => { sessionStorage.clear(); location.reload(); }}>Log out</button>
      </header>
      <p className="warn">Learning project only. Not for medical decisions.</p>

      <section className="card">
        <h2>Try a sample</h2>
        {samples.map((s) => (
          <button key={s.id} onClick={() => openSample(s.id)}>
            #{s.id} (doctor: {s.label})
          </button>
        ))}
      </section>

      <form className="card" onSubmit={(e) => upload(e, "/predict/signal")}>
        <h2>Upload signal</h2>
        <label>.hea <input type="file" name="hea" accept=".hea" required /></label>
        <label>.dat <input type="file" name="dat" accept=".dat" required /></label>
        <button>Analyse</button>
      </form>

      <form className="card" onSubmit={(e) => upload(e, "/predict/image")}>
        <h2>Upload picture (experimental)</h2>
        <p>Crop to the pink grid first.</p>
        <input type="file" name="picture" accept="image/*" required />
        <button>Analyse</button>
      </form>

      <p>{message}</p>

      {output && (
        <section className="card">
          <h2>Result</h2>
          {output.result.map((r, i) => (
            <div key={r.code} className={r.found ? "row found" : "row"}>
              <span>{NAMES[r.code]}</span>
              <progress value={r.score} max="1" />
              <span>
                {(r.score * 100).toFixed(0)} {r.found ? "Detected" : "Not detected"}
                {r.borderline && " (borderline)"}
              </span>
              {output.models && (
                <small>
                  {Object.entries(output.models)
                    .map(([name, p]) => `${name} ${(p[i] * 100).toFixed(0)}`).join(" | ")}
                </small>
              )}
            </div>
          ))}
        </section>
      )}

      {signal && <EcgViewer signal={signal} />}
    </main>
  );
}