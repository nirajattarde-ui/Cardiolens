import { useState } from "react";
import EcgViewer from "./EcgViewer";
import Monitor from "./Monitor";
import Result, { NAMES } from "./Result";

export default function ResultView({ output, selected, onSelect, onClose }) {
  const [view, setView] = useState("Result");
  const normal = output.result.find((r) => r.code === "NORM");
  const problems = output.result.filter((r) => r.code !== "NORM" && r.found)
    .sort((a, b) => b.score - a.score);
  const names = problems.map((r) => NAMES[r.code]).join(", ");

  let title = "Unclear result: please check";
  let meaning = "The models could not say clearly whether this ECG is normal.";
  if (problems.length && normal.found) {
    title = "Mixed result: please check";
    meaning = `Parts look normal, but there are signs of: ${names}.`;
  } else if (problems.length) {
    title = "Signs found";
    meaning = `The models see signs of: ${names}.`;
  } else if (normal.found) {
    title = "No problem detected";
    meaning = "The models think this ECG looks normal. They can still miss problems.";
  }
  const safe = normal.found && !problems.length;
  const tabs = output.signal ? ["Result", "ECG paper", "Report"] : ["Result", "Report"];

  return (
    <>
      <div className="tabs">
        <div>
          {tabs.map((name) => (
            <button key={name} className={view === name ? "active" : ""} onClick={() => setView(name)}>{name}</button>
          ))}
        </div>
        <button onClick={onClose}>← New test</button>
      </div>

      {view === "Result" && (
        <>
          <div className={`verdict ${safe ? "ok" : "check"}`}>
            <h2>{title}</h2>
            <div className="readings">
              <span>Normal <b>{(normal.score * 100).toFixed(0)}%</b></span>
              {problems.map((r) => (
                <span key={r.code}>{NAMES[r.code]} <b>{(r.score * 100).toFixed(0)}%</b>
                  {r.borderline && " borderline"}</span>
              ))}
            </div>
          </div>
          {output.signal && <Monitor signal={output.signal} highlight={output.highlight[selected]} />}
          <div className="cards">
            <div className="card">
              <h2>What was checked</h2>
              <p>{output.signal ? "The heart's electrical signal from 12 angles." : "A photo of an ECG (experimental)."}</p>
            </div>
            <div className="card">
              <h2>What this means</h2>
              <p>{meaning}</p>
            </div>
            <div className="card">
              <h2>What to do</h2>
              <p>{safe ? "If you feel unwell, see a doctor." : "Show this ECG to a doctor."} With chest pain or trouble breathing, get emergency care at once.</p>
            </div>
          </div>
        </>
      )}
      {view === "ECG paper" && (
        <EcgViewer signal={output.signal} highlight={output.highlight[selected]} name={NAMES[selected]} />
      )}
      {view === "Report" && <Result output={output} selected={selected} onSelect={onSelect} />}
    </>
  );
}