export const NAMES = {
    NORM: "Normal", MI: "Heart attack signs", STTC: "ST/T changes",
    CD: "Conduction problem", HYP: "Thickened heart"
};

export default function Result({ output, selected, onSelect }) {
    return (
        <section className="card">
            <h2>Result</h2>

            {output.result.map((r, i) => (
                <div key={r.code} onClick={() => onSelect(r.code)}
                    className={`row ${r.found ? "found" : ""} ${selected === r.code ? "selected" : ""}`}>
                    <span>{NAMES[r.code]}</span>
                    <progress value={r.score} max="1" />
                    <span>{(r.score * 100).toFixed(0)} {r.found ? "Detected" : "Not detected"}
                        {r.borderline && " (borderline)"}</span>
                    {output.models && (
                        <small>{Object.entries(output.models)
                            .map(([name, p]) => `${name} ${(p[i] * 100).toFixed(0)}`).join(" | ")}</small>
                    )}
                </div>
            ))}      {output.result[0].found && output.result.slice(1).some((r) => r.found) && (
                <p className="warn">Mixed result: both "Normal" and a problem were detected.
                    Treat this as uncertain.</p>
            )}
            {output.models && output.result.some((r, i) => {
                const scores = Object.values(output.models).map((p) => p[i]);
                return Math.max(...scores) - Math.min(...scores) > 0.5;
            }) && <p className="warn">The models disagree strongly on this ECG.</p>}
        </section>
    );
}