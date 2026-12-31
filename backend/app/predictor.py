import json
from pathlib import Path
import numpy as np
import onnxruntime as ort
import xgboost as xgb
from PIL import Image
from .features import features

CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]
MODELS = Path(__file__).parents[1] / "models"

def session(name):
    return ort.InferenceSession(str(MODELS / f"{name}.onnx"),
                                providers=["CPUExecutionProvider"])

nets = {n: session(n) for n in ["cnn", "resnet", "cnn_transformer", "image"]}
boosters = []
for c in CLASSES:
    b = xgb.Booster(model_file=str(MODELS / f"xgb_{c}.json"))
    b.set_param({"device": "cpu"})
    boosters.append(b)

scaler = np.load(MODELS / "scaler.npz")
results = json.loads((MODELS / "results.json").read_text())
image_results = json.loads((MODELS / "image_results.json").read_text())

def run(name, x):
    logits = nets[name].run(None, {"x": x})[0][0]
    return 1 / (1 + np.exp(-logits))

def odds(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))

def answer(scores, thresholds):
    return [{"code": c, "score": round(float(s), 3), "found": bool(s >= t),
             "borderline": bool(abs(odds(s) - odds(t)) < 0.5)}
            for c, s, t in zip(CLASSES, scores, thresholds)]

def predict_signal(signal):
    x = ((signal - scaler["mean"]) / scaler["std"]).astype(np.float32)[None]
    f = features(x)
    preds = {"xgb": np.array([b.inplace_predict(f, iteration_range=(0, b.best_iteration + 1))[0]
                              for b in boosters])}
    for name in ["cnn", "resnet", "cnn_transformer"]:
        preds[name] = run(name, x.transpose(0, 2, 1))
    final = np.mean([preds[n] for n in results["ensemble"]], axis=0)
    thresholds = [results["per_class"][c]["threshold"] for c in CLASSES]
    return {"result": answer(final, thresholds),
            "models": {n: [round(float(v), 3) for v in p] for n, p in preds.items()}}

def predict_image(image):
    pixels = np.asarray(image.resize((1000, 480), Image.BILINEAR), dtype=np.float32) / 255
    pixels = (pixels - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = pixels.transpose(2, 0, 1)[None].astype(np.float32)
    thresholds = [image_results["thresholds"][c] for c in CLASSES]
    return {"result": answer(run("image", x), thresholds), "experimental": True}

def explain(signal):
    x = ((signal - scaler["mean"]) / scaler["std"]).astype(np.float32).T[None]
    base = run("resnet", x)

    def drop(part):
        hidden = x.copy()
        hidden[part] = 0
        return np.maximum(base - run("resnet", hidden), 0)

    times = np.array([drop((0, slice(None), slice(i, i + 50))) for i in range(0, 1000, 50)])
    leads = np.array([drop((0, n)) for n in range(12)])
    return {c: {"time": times[:, k].round(3).tolist(), "leads": leads[:, k].round(3).tolist()}
            for k, c in enumerate(CLASSES)}