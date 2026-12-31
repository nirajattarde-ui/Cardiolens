import { useEffect, useState } from "react";
import { api } from "./api";
import Brand from "./Brand";
import History from "./History";
import { NAMES } from "./Result";
import ResultView from "./ResultView";

import { Loading, Patients } from "./Extras";

export default function Dashboard() {
  const [tab, setTab] = useState("Sample");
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

  const choosing = tab !== "History" && !output;

  return (
    <>
      <header className="topbar">
        <Brand />
        <nav>
          <button className={tab !== "History" ? "active" : ""} onClick={() => open("Sample")}>New ECG test</button>
          <button className={tab === "History" ? "active" : ""} onClick={() => open("History")}>Past reports</button>
          <button onClick={() => { sessionStorage.clear(); location.reload(); }}>Log out</button>
        </nav>
      </header>
      <main>
        
        {choosing && (
          <nav>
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
            <p>Experimental. Works best with a 12-lead ECG on a pink grid: 3 rows of 4 leads, with a long lead II strip at the bottom. Crop to the grid first. Other layouts may give wrong results. Not a medical diagnosis.</p>
            <input type="file" name="picture" accept="image/*" required />
            <button>Analyse</button>
          </form>
        )}
        
        {tab === "History" && <History />}

        {message === "Analysing..." ? <Loading /> : <p>{message}</p>}
        {output && (
          <ResultView output={output} selected={selected} onSelect={setSelected} onClose={() => open(tab)} />
        )}
      </main>
    
    </>
  );
}