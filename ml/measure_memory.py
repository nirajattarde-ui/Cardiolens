import os
import sys
import numpy as np
import onnxruntime as ort
import psutil
import xgboost as xgb

process = psutil.Process(os.getpid())
def show(step):
    print(f"{step:22} {process.memory_info().rss / 1e6:6.0f} MB")

def run(name, shape):
    s = ort.InferenceSession(f"backend/models/{name}.onnx",
                             providers=["CPUExecutionProvider"])
    s.run(None, {"x": np.zeros(shape, dtype=np.float32)})
    return s

show("Libraries loaded")
boosters = [xgb.Booster(model_file=f"backend/models/xgb_{c}.json")
            for c in ["NORM", "MI", "STTC", "CD", "HYP"]]
show("+ XGBoost")
signal = [run(n, (1, 12, 1000)) for n in ["cnn", "resnet", "cnn_transformer"]]
show("+ signal models")
image = run("image", (1, 3, 480, 1000))
show("+ image model")
print("torch loaded:", "torch" in sys.modules)