import { useEffect, useState } from "react";
import { api } from "./api";
import EcgViewer from "./EcgViewer";
import History from "./History";
import Result, { NAMES } from "./Result";

export default function Dashboard() {
    const [tab, setTab] = useState("Sample");
    const [samples, setSamples] = useState([]);
    const [output, setOutput] = useState(null);
    const [selected, setSelected] = useState("NORM");
    const [message, setMessage] = useState("");

    useEffect(() => {
        api("/samples").then(setSamples).catch((e) => setMessage(e.message));
    }, []);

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

    return (
        <main>
            <header>
                <h1>CardioLens</h1>
                <button onClick={() => { sessionStorage.clear(); location.reload(); }}>Log out</button>
            </header>
            <p className="warn">Learning project only. Not for medical decisions.</p>
            <nav>
                {["Sample", "Signal", "Picture", "History"].map((name) => (
                    <button key={name} className={tab === name ? "active" : ""}
                        onClick={() => { setTab(name); setOutput(null); setMessage(""); }}>{name}</button>
                ))}
            </nav>

            {tab === "Sample" && (
                <section className="card">
                    {samples.map((s) => (
                        <button key={s.id} onClick={() => run(`/samples/${s.id}/predict`)}>
                            #{s.id} (doctor: {s.label})
                        </button>
                    ))}
                </section>
            )}
            {tab === "Signal" && (
                <form className="card" onSubmit={(e) => upload(e, "/predict/signal")}>
                    <label>.hea <input type="file" name="hea" accept=".hea" required /></label>
                    <label>.dat <input type="file" name="dat" accept=".dat" required /></label>
                    <button>Analyse</button>
                </form>
            )}
            {tab === "Picture" && (
                <form className="card" onSubmit={(e) => upload(e, "/predict/image")}>
                    <p>Experimental. Works best with a 12-lead ECG on a pink grid: 3 rows of 4 leads, with a long lead II strip at the bottom. Crop to the grid first. Other layouts may give wrong results. Not a medical diagnosis.</p>
                    <input type="file" name="picture" accept="image/*" required />
                    <button>Analyse</button>
                </form>
            )}
            {tab === "History" && <History />}

            <p>{message}</p>
            {output && <Result output={output} selected={selected} onSelect={setSelected} />}
            {output?.signal && (
                <EcgViewer signal={output.signal} highlight={output.highlight[selected]}
                    name={NAMES[selected]} />
            )}
        </main>
    );
}