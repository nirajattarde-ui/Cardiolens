import json
import sys
import matplotlib.pyplot as plt
import numpy as np
import torch
from xgboost import XGBClassifier
import nets
from features import features

CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]
X = np.load("data/processed/X_test.npy")
Y = np.load("data/processed/Y_test.npy")
info = json.load(open("ml/results.json"))

i = int(sys.argv[1]) if len(sys.argv) > 1 else np.random.randint(len(X))
x = X[i:i + 1]
preds = {}

F = features(x)
preds["xgb"] = []
for c in CLASSES:
    m = XGBClassifier()
    m.load_model(f"ml/models/xgb_{c}.json")
    preds["xgb"].append(m.predict_proba(F)[0, 1])

t = torch.from_numpy(x).transpose(1, 2)
for name in ["cnn", "resnet", "cnn_transformer"]:
    model = getattr(nets, name)()
    model.load_state_dict(torch.load(f"ml/models/{name}.pt", map_location="cpu"))
    model.eval()
    with torch.no_grad():
        preds[name] = model(t).sigmoid()[0].numpy()

final = np.mean([preds[n] for n in info["ensemble"]], axis=0)

print(f"\nECG number {i} of {len(X)}")
print(f"{'class':6}{'true':>6}{'xgb':>7}{'cnn':>7}{'resnet':>8}{'trans':>7}{'final':>7}  answer")
for k, c in enumerate(CLASSES):
    yes = final[k] >= info["per_class"][c]["threshold"]
    mark = "correct" if yes == bool(Y[i, k]) else "WRONG"
    p = [preds[n][k] for n in ["xgb", "cnn", "resnet", "cnn_transformer"]]
    print(f"{c:6}{'yes' if Y[i, k] else '-':>6}{p[0]:7.2f}{p[1]:7.2f}{p[2]:8.2f}{p[3]:7.2f}"
          f"{final[k]:7.2f}  {'YES' if yes else 'no'} ({mark})")

fig, axes = plt.subplots(12, 1, figsize=(10, 14), sharex=True)
for lead, ax in enumerate(axes):
    ax.plot(x[0, :, lead], linewidth=0.7)
plt.savefig("ml/try_ecg.png", dpi=100)