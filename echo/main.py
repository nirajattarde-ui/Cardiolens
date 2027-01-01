import base64
import io
import json
import os
import threading
import time
from pathlib import Path

import jwt
import numpy as np
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from PIL import Image

from core import NAMES, Echo

HERE = Path(__file__).parent
SAMPLES = HERE / "samples"
SECRET = os.environ["SECRET_KEY"]
COLOURS = {1: (255, 90, 90), 2: (80, 230, 160), 3: (90, 160, 255)}

app = FastAPI(title="CardioLens ultrasound API")
app.add_middleware(CORSMiddleware,
                   allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
                   allow_methods=["GET", "POST"],
                   allow_headers=["Authorization", "Content-Type"])

echo = Echo(HERE / "models" / "camus_segformer.onnx", HERE / "models" / "camus_ef.json")
busy = threading.Lock()
hits = {}


def user(cred: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    """Accepts the same login token as the main CardioLens server."""
    try:
        who = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"],
                         options={"require": ["exp", "sub"]})["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Please log in again")
    recent = [t for t in hits.get(who, []) if time.time() - t < 60]
    if len(recent) >= 10:
        raise HTTPException(429, "Too many requests. Wait a minute")
    hits[who] = recent + [time.time()]
    return who


def picture(image, mask):
    colour = np.stack([image] * 3, axis=-1).astype(np.float32)
    for label, rgb in COLOURS.items():
        colour[mask == label] = 0.6 * colour[mask == label] + 0.4 * np.array(rgb)
    out = io.BytesIO()
    Image.fromarray(colour.astype(np.uint8)).save(out, "PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode()


def analyse(files):
    try:
        with busy:  # one at a time, to stay inside the memory limit
            result = echo.predict(files)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ef": result["ef"],
            "views": {n: picture(result["images"][n], result["masks"][n]) for n in NAMES}}


def samples_index():
    return json.loads((SAMPLES / "index.json").read_text())


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/samples")
def samples():
    return [{"id": k, "doctor_ef": v} for k, v in samples_index().items()]


@app.post("/samples/{sample_id}/predict")
def sample_predict(sample_id: str, who: str = Depends(user)):
    if sample_id not in samples_index():
        raise HTTPException(404, "Sample not found")
    return analyse({n: (SAMPLES / sample_id / f"{sample_id}_{n}.nii.gz").read_bytes()
                    for n in NAMES})


@app.post("/predict")
def predict(two_ed: UploadFile = File(...), two_es: UploadFile = File(...),
            four_ed: UploadFile = File(...), four_es: UploadFile = File(...),
            who: str = Depends(user)):
    files = {}
    for name, upload in zip(NAMES, [two_ed, two_es, four_ed, four_es]):
        data = upload.file.read(5_000_000 + 1)
        if len(data) > 5_000_000:
            raise HTTPException(413, "File is too large")
        files[name] = data
    return analyse(files)