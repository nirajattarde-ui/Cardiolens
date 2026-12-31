import io
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, ImageOps
from . import predictor

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from . import auth
from .db import Base, Record, User, engine, get_db

app = FastAPI(title="CardioLens API")

Base.metadata.create_all(engine)
app.include_router(auth.router)

import json
import os
import time
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(CORSMiddleware,
                   allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
                   allow_methods=["GET", "POST", "DELETE"],
                   allow_headers=["Authorization", "Content-Type"])

SAMPLES = Path(__file__).parents[1] / "samples"
hits = {}

@app.middleware("http")
async def headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response

def limited_user(user: User = Depends(auth.current_user)):
    recent = [t for t in hits.get(user.id, []) if time.time() - t < 60]
    if len(recent) >= 20:
        raise HTTPException(429, "Too many requests. Wait a minute")
    hits[user.id] = recent + [time.time()]
    return user

def read(upload, limit):
    data = upload.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "File is too large")
    return data

def parse_ecg(hea, dat):
    try:
        lines = [l for l in hea.decode().splitlines() if l and not l.startswith("#")]
        _, leads, rate, length = lines[0].split()[:4]
        assert (int(leads), int(rate), int(length)) == (12, 100, 1000)
        gains, bases = [], []
        for line in lines[1:13]:
            part = line.split()
            assert part[1] == "16"
            gain, rest = part[2].split("(")
            gains.append(float(gain))
            bases.append(float(rest.split(")")[0]))
        raw = np.frombuffer(dat, dtype="<i2").reshape(1000, 12)
        signal = (raw - np.array(bases)) / np.array(gains)
        assert np.isfinite(signal).all()
    except Exception:
        raise HTTPException(400, "Need a 12-lead, 100 Hz, 10-second ECG (.hea and .dat)")
    return signal.astype(np.float32)

@app.get("/health")
def health():
    return {"status": "ok"}

def save(db, user, kind, output):
    db.add(Record(user_id=user.id, kind=kind, output=output))
    db.commit()
    return output
def with_view(output, signal):
    return {**output, "signal": signal.T.astype(float).round(3).tolist(),
            "highlight": predictor.explain(signal)}

@app.post("/predict/signal")
def signal_route(hea: UploadFile = File(...), dat: UploadFile = File(...),
                 user: User = Depends(limited_user), db: Session = Depends(get_db)):
    signal = parse_ecg(read(hea, 10_000), read(dat, 24_000))
    return with_view(save(db, user, "signal", predictor.predict_signal(signal)), signal)

@app.post("/predict/image")
def image_route(picture: UploadFile = File(...),
                user: User = Depends(limited_user), db: Session = Depends(get_db)):
    data = read(picture, 5_000_000)
    try:
        image = Image.open(io.BytesIO(data))
        assert image.width * image.height <= 20_000_000
        image = ImageOps.exif_transpose(image).convert("RGB")
    except Exception:
        raise HTTPException(400, "Not a valid picture, or too large")
    return save(db, user, "image", predictor.predict_image(image))

@app.get("/history")
def history(user: User = Depends(auth.current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Record).where(Record.user_id == user.id)
                      .order_by(Record.id.desc()).limit(50))
    return [{"id": r.id, "kind": r.kind, "created": r.created, "output": r.output}
            for r in rows]

@app.delete("/history/{record_id}", status_code=204)
def delete(record_id: int, user: User = Depends(auth.current_user),
           db: Session = Depends(get_db)):
    record = db.get(Record, record_id)
    if not record or record.user_id != user.id:
        raise HTTPException(404, "Not found")
    db.delete(record)
    db.commit()

def load_sample(sample_id):
    index = json.loads((SAMPLES / "index.json").read_text())
    if sample_id not in index:
        raise HTTPException(404, "Sample not found")
    return parse_ecg((SAMPLES / f"{sample_id}.hea").read_bytes(),
                     (SAMPLES / f"{sample_id}.dat").read_bytes())

@app.get("/samples")
def samples():
    index = json.loads((SAMPLES / "index.json").read_text())
    return [{"id": k, "label": v} for k, v in index.items()]

@app.get("/samples/{sample_id}/signal")
def sample_signal(sample_id: str):
    signal = load_sample(sample_id).T.astype(float).round(3)
    return {"rate": 100, "signal": signal.tolist()}

@app.post("/samples/{sample_id}/predict")
def sample_predict(sample_id: str, user: User = Depends(limited_user),
                   db: Session = Depends(get_db)):
    signal = load_sample(sample_id)
    output = predictor.predict_signal(signal)
    return with_view(save(db, user, "sample", output), signal)