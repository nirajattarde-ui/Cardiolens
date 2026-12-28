import numpy as np
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier

CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]

def features(X):
    d = np.diff(X, axis=1)
    parts = [X.mean(1), X.std(1), X.min(1), X.max(1),
             *np.percentile(X, [5, 25, 50, 75, 95], axis=1),
             np.abs(d).mean(1), d.std(1), np.abs(d).max(1)]
    spec = np.abs(np.fft.rfft(X, axis=1))  # 0.1 Hz per bin
    for lo, hi in [(5, 40), (40, 100), (100, 200), (200, 400)]:
        parts.append(spec[:, lo:hi].mean(1))
    return np.hstack(parts)

data = {s: (features(np.load(f"data/processed/X_{s}.npy")),
            np.load(f"data/processed/Y_{s}.npy")) for s in ["train", "val"]}
(Xtr, Ytr), (Xva, Yva) = data["train"], data["val"]

scores = []
for i, name in enumerate(CLASSES):
    model = XGBClassifier(n_estimators=2000, learning_rate=0.03, max_depth=5,
                          subsample=0.8, colsample_bytree=0.8, device="cuda",
                          eval_metric="auc", early_stopping_rounds=100)
    model.fit(Xtr, Ytr[:, i], eval_set=[(Xva, Yva[:, i])], verbose=False)
    auc = roc_auc_score(Yva[:, i], model.predict_proba(Xva)[:, 1])
    scores.append(auc)
    model.save_model(f"ml/models/xgb_{name}.json")
    print(f"{name}: {auc:.3f}")
print(f"Macro AUROC: {np.mean(scores):.3f}")