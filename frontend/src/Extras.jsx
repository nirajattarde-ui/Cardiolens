import { useState } from "react";
import { NAMES } from "./Result";

const BEAT = "M0 30H40l6-8 6 8h14l5 8 7-34 7 40 5-14h22q10-18 20 0h68";
const EXPLAIN = {
  NORM: "The heartbeat shape and rhythm look healthy.",
  MI: "A pattern that can appear when heart muscle is damaged by poor blood supply.",
  STTC: "The part of the wave where the heart recovers looks different.",
  CD: "The electrical signal takes an unusual path or moves slowly.",
  HYP: "Taller or changed waves that can mean thicker heart muscle."
};

function Beat() {
  return (
    <svg className="beat" viewBox="0 0 200 48" width="100%" height="40" aria-hidden="true">
      <path d={BEAT} pathLength="1" fill="none" stroke="#0b6e75" strokeWidth="2" />
    </svg>
  );
}

export function Loading() {
  return (
    <div className="loading" role="status">
      <div>
        <Beat />
        <b>Reading the ECG...</b>
        <p>The first time can take a minute while the server wakes up.</p>
      </div>
    </div>
  );
}

export function Patients({ samples, onPick }) {
  const [finding, setFinding] = useState("NORM");
  return (
    <>
      <h1 className="title">Choose a patient</h1>
      <p className="note">Real, anonymous ECGs that the models did not learn from.</p>
      <div className="patients">
        {samples.map((s) => (
          <button key={s.id} className="patient" onClick={() => onPick(s.id)}>
            <Beat />
            <b>Patient {s.id}</b>
            <small>Doctor: {NAMES[s.label] || s.label}</small>
          </button>
        ))}
      </div>
      <div className="info">
        <div className="info-card">
          <h2>What it checks</h2>
          <div className="pills">
            {Object.keys(EXPLAIN).map((code) => (
              <button key={code} className={finding === code ? "active" : ""}
                onClick={() => setFinding(code)}>{NAMES[code]}</button>
            ))}
          </div>
          <p>{EXPLAIN[finding]}</p>
        </div>
        <div className="info-card">
          <h2>How it works</h2>
          <ol>
            <li>Pick a patient or upload an ECG</li>
            <li>The models read it</li>
            <li>You get a plain-words report</li>
          </ol>
        </div>
        <div className="info-card">
          <h2>Good to know</h2>
          <ul>
            <li>Signal test score: 0.93 out of 1 on 2,158 unseen ECGs</li>
            <li>Photo reading is experimental</li>
            <li>Not a medical diagnosis</li>
          </ul>
        </div>
      </div>
    </>
  );
}