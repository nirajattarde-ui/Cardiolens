import io
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, ImageOps
from . import predictor

app = FastAPI(title="CardioLens API")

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

@app.post("/predict/signal")
def signal_route(hea: UploadFile = File(...), dat: UploadFile = File(...)):
    return predictor.predict_signal(parse_ecg(read(hea, 10_000), read(dat, 24_000)))

@app.post("/predict/image")
def image_route(picture: UploadFile = File(...)):
    data = read(picture, 5_000_000)
    try:
        image = Image.open(io.BytesIO(data))
        assert image.width * image.height <= 20_000_000
        image = ImageOps.exif_transpose(image).convert("RGB")
    except Exception:
        raise HTTPException(400, "Not a valid picture, or too large")
    return predictor.predict_image(image)