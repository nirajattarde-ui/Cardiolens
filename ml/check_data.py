import ast
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import wfdb

root = next(Path("data").rglob("ptbxl_database.csv")).parent
df = pd.read_csv(root / "ptbxl_database.csv", index_col="ecg_id")
scp = pd.read_csv(root / "scp_statements.csv", index_col=0)
classes = scp[scp.diagnostic == 1].diagnostic_class

def labels(text):
    codes = ast.literal_eval(text)
    return sorted({classes[c] for c in codes if c in classes.index})

df["labels"] = df.scp_codes.apply(labels)
print("Records:", len(df))
print(df.labels.explode().value_counts(dropna=False))

missing = [f for f in df.filename_lr if not (root / f"{f}.dat").exists()]
print("Missing files:", len(missing))

signal, info = wfdb.rdsamp(str(root / df.filename_lr.iloc[0]))
fig, axes = plt.subplots(12, 1, figsize=(10, 14), sharex=True)
for i, ax in enumerate(axes):
    ax.plot(signal[:, i], linewidth=0.7)
    ax.set_ylabel(info["sig_name"][i])
plt.savefig("ml/sample_ecg.png", dpi=120)