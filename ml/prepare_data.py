import ast
from pathlib import Path
import numpy as np
import pandas as pd
import wfdb

CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]
root = next(Path("data").rglob("ptbxl_database.csv")).parent
out = Path("data/processed")
out.mkdir(exist_ok=True)

df = pd.read_csv(root / "ptbxl_database.csv", index_col="ecg_id")
scp = pd.read_csv(root / "scp_statements.csv", index_col=0)
mapping = scp[scp.diagnostic == 1].diagnostic_class

def encode(text):
    found = {mapping[c] for c in ast.literal_eval(text) if c in mapping.index}
    return [int(c in found) for c in CLASSES]

Y = np.array([encode(t) for t in df.scp_codes], dtype=np.float32)
keep = Y.sum(axis=1) > 0
df, Y = df[keep], Y[keep]

print("Reading signals, this takes a few minutes...")
X = np.stack([wfdb.rdsamp(str(root / f))[0] for f in df.filename_lr]).astype(np.float32)

folds = df.strat_fold.to_numpy()
splits = {"train": folds <= 8, "val": folds == 9, "test": folds == 10}

mean = X[splits["train"]].mean(axis=(0, 1))
std = X[splits["train"]].std(axis=(0, 1))
X = (X - mean) / std

for name, idx in splits.items():
    np.save(out / f"X_{name}.npy", X[idx])
    np.save(out / f"Y_{name}.npy", Y[idx])
    print(name, X[idx].shape, Y[idx].sum(axis=0))
np.savez(out / "scaler.npz", mean=mean, std=std)