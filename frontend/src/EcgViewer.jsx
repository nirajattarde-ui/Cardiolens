import { useState } from "react";

const LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"];

export default function EcgViewer({ signal, highlight, name }) {
    const [zoom, setZoom] = useState(1);
    const top = Math.max(...highlight.time, 0.05);
    const topLead = Math.max(...highlight.leads, 0.05);
    return (
        <section className="card">
            <h2>ECG waves: {name}</h2>
            <p>Orange shows what influenced ResNet for this class. It is a hint, not proof.
                Click a result to change the class.</p>
            {Math.max(...highlight.time) < 0.05 && (
                <p>No single half-second mattered much for this class.</p>
            )}
            <label>Zoom <input type="range" min="1" max="5" step="0.5" value={zoom}
                onChange={(e) => setZoom(Number(e.target.value))} /></label>
            <div className="scroll">
                <svg width={1000 * zoom} height={960}>
                    {highlight.time.map((v, i) => v >= top * 0.6 && (
                        <rect key={i} x={i * 50 * zoom} y="0" width={50 * zoom} height="960"
                            fill="#f59e0b" opacity="0.3" />
                    ))}
                    {signal.map((lead, n) => (
                        <g key={n}>
                            <text x="4" y={n * 80 + 18}
                                className={highlight.leads[n] >= topLead / 2 ? "key" : ""}>{LEADS[n]}</text>
                            <polyline fill="none" stroke="#7dd3fc"
                                points={lead.map((v, i) => `${i * zoom},${n * 80 + 45 - v * 25}`).join(" ")} />
                        </g>
                    ))}
                </svg>
            </div>
        </section>
    );
}