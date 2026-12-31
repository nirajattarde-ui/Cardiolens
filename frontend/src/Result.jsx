export const NAMES = {
  NORM: "Normal", MI: "Heart attack signs", STTC: "ST/T changes",
  CD: "Conduction problem", HYP: "Thickened heart"
};
const ABOUT = {
  NORM: "A healthy-looking heartbeat",
  MI: "A pattern linked to heart muscle damage",
  STTC: "Changes in the recovery part of the heartbeat",
  CD: "The heart's electrical signal travels unusually",
  HYP: "The heart muscle may be thicker than usual"
};
const LINES = { NORM: 55, MI: 20, STTC: 24, CD: 20, HYP: 16 };
const MODELS = { xgb: "XGBoost", cnn: "CNN", resnet: "ResNet", cnn_transformer: "Transformer" };
const score = (p) => (p * 100).toFixed(0);

function answer(r) {
  if (r.code === "NORM") return r.found ? "Looks normal" : "Not clearly normal";
  if (r.borderline) return r.found ? "Weak sign: check" : "Close to the line: check";
  return r.found ? "Sign found" : "No sign";
}

export default function Result({ output, selected, onSelect }) {
  const models = Object.entries(output.models || {});
  const disagree = models.length > 0 && output.result.some((r, i) => {
    const scores = models.map(([, p]) => p[i]);
    return Math.max(...scores) - Math.min(...scores) > 0.5;
  });

  return (
    <div className="card report">
      <div className="report-head">
        <h2>ECG report</h2>
        <button onClick={() => window.print()}>Print report</button>
      </div>
      <div className="scroll">
        <table>
          <thead><tr><th>What was looked for</th><th>Answer</th><th>Score (0 to 100)</th></tr></thead>
          <tbody>
            {output.result.map((r) => (
              <tr key={r.code} className={selected === r.code ? "chosen" : ""}>
                <td>
                  {output.signal
                    ? <button onClick={() => onSelect(r.code)}>{NAMES[r.code]}</button>
                    : <b>{NAMES[r.code]}</b>}
                  <div className="note">{ABOUT[r.code]}</div>
                </td>
                <td className={r.borderline || (r.found && r.code !== "NORM") ? "warn" : ""}><b>{answer(r)}</b></td>
                <td>
                  <b>{score(r.score)}</b> <span className="note">(line: {LINES[r.code]})</span>
                  <div className="bar"><i style={{ width: `${r.score * 100}%` }} /><s style={{ left: `${LINES[r.code]}%` }} /></div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {disagree && <p className="warn">The models disagree strongly on this ECG, so trust it less.</p>}
      {models.length > 0 && (
        <details>
          <summary>Show what each model said</summary>
          <div className="scroll">
            <table>
              <thead><tr><th>Finding</th>{models.map(([key]) => <th key={key}>{MODELS[key] || key}</th>)}</tr></thead>
              <tbody>
                {output.result.map((r, i) => (
                  <tr key={r.code}>
                    <td>{NAMES[r.code]}</td>
                    {models.map(([key, p]) => <td key={key}>{score(p[i])}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      )}
      <p className="note">Made by a student project. This is not a medical diagnosis.</p>
    </div>
  );
}