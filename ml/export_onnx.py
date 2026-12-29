import shutil
import numpy as np
import onnxruntime as ort
import torch
from torchvision import models
import nets

def image_model():
    m = models.resnet34()
    m.fc = torch.nn.Linear(m.fc.in_features, 5)
    return m

jobs = {n: (getattr(nets, n), (1, 12, 1000)) for n in ["cnn", "resnet", "cnn_transformer"]}
jobs["image"] = (image_model, (1, 3, 480, 1000))

for name, (build, shape) in jobs.items():
    model = build()
    model.load_state_dict(torch.load(f"ml/models/{name}.pt", map_location="cpu"))
    model.eval()
    x = torch.randn(shape)
    path = f"backend/models/{name}.onnx"
    torch.onnx.export(model, (x,), path, input_names=["x"],
                      output_names=["y"], external_data=False)
    with torch.no_grad():
        a = model(x).numpy()
    session = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    b = session.run(None, {"x": x.numpy()})[0]
    print(f"{name}: biggest difference {np.abs(a - b).max():.6f}")

for c in ["NORM", "MI", "STTC", "CD", "HYP"]:
    shutil.copy(f"ml/models/xgb_{c}.json", "backend/models")
for f in ["data/processed/scaler.npz", "ml/results.json", "ml/image_results.json"]:
    shutil.copy(f, "backend/models")