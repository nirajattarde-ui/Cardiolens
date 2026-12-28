import json
from itertools import combinations
import numpy as np
import torch
from sklearn.metrics import roc_auc_score, roc_curve
from xgboost import XGBClassifier
import nets
from features import features

CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]

def predict(split):
    X = np.load(f"data/processed/X_{split}.npy")
    preds = {}
    F = features(X)
    cols = []
    for c in CLASSES:
        m = XGBClassifier()
        m.load_model(f"ml/models/xgb_{c}.json")
        cols.append(m.predict_proba(F)[:, 1])
    preds["xgb"] = np.stack(cols, axis=1)
    T = torch.from_numpy(X).transpose(1, 2)
    for name in ["cnn", "resnet", "cnn_transformer"]:
        model = getattr(nets, name)().cuda()
        model.load_state_dict(torch.load(f"ml/models/{name}.pt"))
        model.eval()
        with torch.no_grad():
            preds[name] = torch.cat([model(b.cuda()).sigmoid().cpu()
                                     for b in T.split(256)]).numpy()
    return preds, np.load(f"data/processed/Y_{split}.npy")

val, Yva = predict("val")
combos = [c for r in range(2, 5) for c in combinations(val, r)]
average = lambda p, c: np.mean([p[n] for n in c], axis=0)
best = max(combos, key=lambda c: roc_auc_score(Yva, average(val, c)))
print("Best mix on validation:", best)

thresholds = []
for i in range(5):
    fpr, tpr, th = roc_curve(Yva[:, i], average(val, best)[:, i])
    thresholds.append(float(th[np.argmax(tpr - fpr)]))

test, Yte = predict("test")
test["ensemble"] = average(test, best)
results = {n: float(roc_auc_score(Yte, p)) for n, p in test.items()}
for n, s in results.items():
    print(f"TEST {n}: {s:.3f}")

per_class = {}
for i, c in enumerate(CLASSES):
    guess = test["ensemble"][:, i] >= thresholds[i]
    truth = Yte[:, i] == 1
    per_class[c] = {"auroc": float(roc_auc_score(truth, test["ensemble"][:, i])),
                    "sensitivity": float(guess[truth].mean()),
                    "specificity": float((~guess[~truth]).mean()),
                    "threshold": thresholds[i]}
    print(c, {k: round(v, 3) for k, v in per_class[c].items()})

with open("ml/results.json", "w") as f:
    json.dump({"ensemble": best, "test": results, "per_class": per_class}, f, indent=2)