from pathlib import Path

import numpy as np
from core import NAMES, Echo

root = Path("data/camus/database_nifti")
echo = Echo("ml/models/camus_segformer.onnx", "ml/camus_ef.json")
patients = sorted(set(np.load("data/camus/processed/test.npz")["patient"].tolist()))

errors = []
for i, patient in enumerate(patients, 1):
    files = {name: (root / patient / f"{patient}_{name}.nii.gz").read_bytes() for name in NAMES}
    text = (root / patient / "Info_4CH.cfg").read_text()
    real = float(dict(l.split(": ", 1) for l in text.splitlines() if ": " in l)["EF"])
    try:
        errors.append(abs(echo.predict(files)["ef"] - real))
    except ValueError as e:
        print(patient, e)
    if i % 20 == 0:
        print(f"checked {i} patients", flush=True)

print(f"patients {len(errors)}  average EF error {np.mean(errors):.1f}")