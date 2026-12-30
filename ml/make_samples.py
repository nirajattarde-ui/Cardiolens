import json
import shutil
from pathlib import Path
from train_img import CLASSES, table

root = next(Path("data").rglob("ptbxl_database.csv")).parent
out = Path("backend/samples")
out.mkdir(exist_ok=True)
df = table()
df = df[(df.strat_fold == 10) & (df[CLASSES].sum(axis=1) == 1)]

index = {}
for c in CLASSES:
    ecg_id, row = next(df[df[c] == 1].iterrows())
    for ext in ["hea", "dat"]:
        shutil.copy(root / f"{row.filename_lr}.{ext}", out / f"{ecg_id}.{ext}")
    index[str(ecg_id)] = c
(out / "index.json").write_text(json.dumps(index))
print(index)