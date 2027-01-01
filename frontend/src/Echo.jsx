import { useEffect, useState } from "react";
import { echoApi } from "./echoServer";
import "./echo.css";

const VIEWS = [
  ["2CH_ED", "two_ed", "2-chamber, full"],
  ["2CH_ES", "two_es", "2-chamber, squeezed"],
  ["4CH_ED", "four_ed", "4-chamber, full"],
  ["4CH_ES", "four_es", "4-chamber, squeezed"],
];

function meaning(ef) {
  if (ef >= 50) return ["ok", "Pumping is in the normal range"];
  if (ef > 40) return ["check", "Pumping looks mildly weak"];
  return ["check", "Pumping looks weak"];
}

export default function Echo() {
  const [source, setSource] = useState("Sample");
  const [samples, setSamples] = useState(null);
  const [result, setResult] = useState(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let stopped = false;
    async function load() {
      for (let attempt = 0; attempt < 24 && !stopped; attempt++) {
        try {
          const list = await echoApi("/samples");
          if (!stopped) setSamples(list);
          return;
        } catch {
          await new Promise((done) => setTimeout(done, 5000));
        }
      }
      if (!stopped) setMessage("The ultrasound server did not start. Open this page again in a minute.");
    }
    load();
    return () => { stopped = true; };
  }, []);

  async function run(path, body, doctor) {
    setBusy(true);
    setResult(null);
    setMessage("Reading the heart... this can take a minute on the free server.");
    try {
      const data = await echoApi(path, { method: "POST", body });
      setResult({ ...data, doctor });
      setMessage("");
    } catch (e) {
      setMessage(e.message === "Failed to fetch" ? "Could not reach the server. Try again." : e.message);
    }
    setBusy(false);
  }

  function upload(event) {
    event.preventDefault();
    run("/predict", new FormData(event.target));
  }

  const [kind, text] = result ? meaning(result.ef) : [];

  return (
    <>
      {!result && (
        <>
          <section className="hero">
            <div>
              <h1>Heart <em>ultrasound</em></h1>
              <p>Measures how much blood the heart pumps out with each beat.</p>
            </div>
          </section>
          <nav className="source">
            {[["Sample", "Sample patients"], ["Upload", "Upload pictures"]].map(([name, label]) => (
              <button key={name} className={source === name ? "active" : ""} onClick={() => { setSource(name); setMessage(""); }}>{label}</button>
            ))}
          </nav>
        </>
      )}

      {!result && source === "Sample" && (
        samples ? (
          <div className="echo-grid">
            {samples.map((s, i) => (
              <button key={s.id} className="echo-sample" disabled={busy}
                onClick={() => run(`/samples/${s.id}/predict`, undefined, s.doctor_ef)}>
                <b>Sample {i + 1}</b>
                <span>Doctor's EF: {s.doctor_ef}%</span>
              </button>
            ))}
          </div>
        ) : !message && <p className="note">Starting the ultrasound server. This can take a minute.</p>
      )}

      {!result && source === "Upload" && (
        <form className="card echo-form" onSubmit={upload}>
          <p>Experimental. Add four pictures cropped to the scan (PNG, JPG or .nii.gz). Full and squeezed pictures of one view must be the same size. Remove patient names first.</p>
          {VIEWS.map(([key, name, label]) => (
            <label key={key}>{label} <input type="file" name={name} accept=".png,.jpg,.jpeg,.gz" required /></label>
          ))}
          <button disabled={busy}>Analyse</button>
        </form>
      )}

      {message && <p>{message}</p>}

      {result && (
        <>
          <div className={`verdict echo-verdict ${kind}`}>
            <strong>{result.ef}%</strong>
            <div>
              <b>{text}</b>
              <p>Ejection fraction (EF){result.doctor !== undefined && `. Doctor's value: ${result.doctor}%`}</p>
            </div>
            <button onClick={() => setResult(null)}>Check another</button>
          </div>
          <div className="echo-grid">
            {VIEWS.map(([key, , label]) => (
              <figure key={key}>
                <img src={result.views[key]} alt={label} />
                <figcaption>{label}</figcaption>
              </figure>
            ))}
          </div>
          <p className="echo-key"><i className="red" /> Pumping chamber <i className="green" /> Heart wall <i className="blue" /> Upper chamber</p>
          <p className="note">Check that the colours sit on the heart chambers. If they do not, do not trust the number. Average error on CAMUS test patients was about 5 points; other scanners are untested. Not a medical diagnosis. Data: CAMUS (Leclerc et al., 2019), CC BY-NC-SA 4.0.</p>
        </>
      )}
    </>
  );
}