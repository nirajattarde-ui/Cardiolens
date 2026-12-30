import { useState } from "react";

const LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"];

export default function EcgViewer({ signal }) {
  const [zoom, setZoom] = useState(1);
  return (
    <section className="card">
      <h2>ECG waves</h2>
      <label>Zoom <input type="range" min="1" max="5" step="0.5" value={zoom}
        onChange={(e) => setZoom(Number(e.target.value))} /></label>
      <div className="scroll">
        <svg width={1000 * zoom} height={960}>
          {signal.map((lead, n) => (
            <g key={n}>
              <text x="4" y={n * 80 + 18}>{LEADS[n]}</text>
              <polyline fill="none" stroke="#7dd3fc"
                points={lead.map((v, i) => `${i * zoom},${n * 80 + 45 - v * 25}`).join(" ")} />
            </g>
          ))}
        </svg>
      </div>
    </section>
  );
}