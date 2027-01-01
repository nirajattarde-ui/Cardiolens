import json
import shutil
from pathlib import Path

import numpy as np

from core import NAMES

root = Path("data/camus/database_nifti")
out = Path("echo/samples")
data = np.load("data/camus/processed/test.npz")
ef = dict(zip(data["patient"].tolist(), data["ef"].tolist()))
ordered = sorted(ef, key=ef.get)

index = {}
for patient in [ordered[10], ordered[50], ordered[90]]:  # low, middle, high EF
    (out / patient).mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        shutil.copy(root / patient / f"{patient}_{name}.nii.gz", out / patient)
    index[patient] = round(ef[patient], 1)
(out / "index.json").write_text(json.dumps(index))
print("samples:", index)