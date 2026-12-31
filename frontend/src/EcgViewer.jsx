const LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"];

export default function EcgViewer({ signal, highlight, name }) {
  const peak = Math.max(...signal.flat().map(Math.abs), 0.001);
  const top = Math.max(...highlight.time, 0.05);
  const topLead = Math.max(...highlight.leads, 0.05);
  const line = (lead, from, to, mid) => lead.slice(from, to)
    .map((v, i) => `${from + i},${mid - (v / peak) * 75}`).join(" ");
  const label = (n, x, y, text = LEADS[n]) => (
    <text key={text} x={x} y={y} className={highlight.leads[n] >= topLead / 2 ? "key" : ""}>{text}</text>
  );

  return (
    <div className="card">
      <h2>12-lead ECG: where the model looked for {name}</h2>
      <svg className="paper" viewBox="0 0 1000 440" role="img" aria-label="12-lead ECG on grid paper">
        <defs>
          <pattern id="small" width="10" height="10" patternUnits="userSpaceOnUse">
            <path d="M10 0H0V10" fill="none" stroke="#f8d9d7" strokeWidth="0.6" />
          </pattern>
          <pattern id="big" width="50" height="50" patternUnits="userSpaceOnUse">
            <rect width="50" height="50" fill="url(#small)" />
            <path d="M50 0H0V50" fill="none" stroke="#eeb0ac" />
          </pattern>
        </defs>
        <rect width="1000" height="440" fill="url(#big)" />
        {highlight.time.map((v, i) => v >= 0.05 && v >= top * 0.6 && (
          <rect key={i} x={i * 50} y="0" width="50" height="440" fill="#f59e0b" opacity="0.22" />
        ))}
        {signal.map((lead, n) => {
          const col = Math.floor(n / 3);
          const mid = 60 + (n % 3) * 110;
          return (
            <g key={n}>
              <polyline points={line(lead, col * 250, col * 250 + 250, mid)} />
              {label(n, col * 250 + 6, mid - 40)}
            </g>
          );
        })}
        <polyline points={line(signal[1], 0, 1000, 390)} />
        {label(1, 6, 350, "II (full 10 seconds)")}
      </svg>
      <p className="note">Orange shows what influenced one model (ResNet). It is a hint, not proof.
        This drawing shows wave shapes and is not to medical scale.
        {Math.max(...highlight.time) < 0.05 && " No single half-second mattered much here."}</p>
    </div>
  );
}