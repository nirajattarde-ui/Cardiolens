import { useEffect, useState } from "react";
import { api } from "./api";
import { NAMES } from "./Result";

export default function History() {
  const [rows, setRows] = useState([]);
  const [message, setMessage] = useState("Loading...");

  useEffect(() => {
    api("/history")
      .then((data) => { setRows(data); setMessage(data.length ? "" : "No history yet."); })
      .catch((e) => setMessage(e.message));
  }, []);

  async function remove(id) {
    try {
      await api(`/history/${id}`, { method: "DELETE" });
      setRows((old) => old.filter((r) => r.id !== id));
    } catch (e) {
      setMessage(e.message);
    }
  }

  return (
    <section className="card">
      <p>{message}</p>
      {rows.map((r) => (
        <div className="row" key={r.id}>
          <span>{new Date(r.created.endsWith("Z") || r.created.includes("+")
            ? r.created : r.created + "Z").toLocaleString()}</span>
          <span>{r.kind}</span>
          <span>{r.output.result.filter((x) => x.found).map((x) => NAMES[x.code]).join(", ")
            || "Nothing detected"}</span>
          <button onClick={() => remove(r.id)}>Delete</button>
        </div>
      ))}
    </section>
  );
}