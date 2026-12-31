import { useState } from "react";

const LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"];

export default function Monitor({ signal, highlight }) {
  const [lead, setLead] = useState(1);
  const values = signal[lead];
  const peak = Math.max(...values.map(Math.abs), 0.001);
  const points = values.map((v, i) => `${i},${100 - (v / peak) * 85}`).join(" ");
  const top = Math.max(...highlight.time, 0.05);

  return (
    <div className="monitor">
      <div className="monitor-head">
        <span>MONITOR · LEAD {LEADS[lead]}</span>
        <div>
          {LEADS.map((name, n) => (
            <button key={name} className={n === lead ? "on" : ""} onClick={() => setLead(n)}>{name}</button>
          ))}
        </div>
      </div>
      <svg viewBox="0 0 1000 200" preserveAspectRatio="none" role="img" aria-label={`ECG lead ${LEADS[lead]}`}>
        {Array.from({ length: 21 }, (_, i) => <line key={`x${i}`} x1={i * 50} x2={i * 50} y1="0" y2="200" />)}
        {Array.from({ length: 5 }, (_, i) => <line key={`y${i}`} x1="0" x2="1000" y1={i * 50} y2={i * 50} />)}
        {highlight.time.map((v, i) =>  v >= 0.05 && v >= top * 0.6 && (
          <rect key={i} x={i * 50} y="0" width="50" height="200" fill="#f59e0b" opacity="0.25" />
        ))}
        <polyline points={points} />
        <rect className="sweep" x="0" y="0" width="28" height="200" fill="#06151a" />
      </svg>
    </div>
  );
}