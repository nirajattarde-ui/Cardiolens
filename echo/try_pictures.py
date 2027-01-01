import io
from pathlib import Path

import nibabel as nib
import numpy as np
from PIL import Image

from core import NAMES, Echo

patient = "patient0120"
source = Path("echo/samples") / patient
out = Path("data/test_pictures")
out.mkdir(parents=True, exist_ok=True)

scans, pictures = {}, {}
for name in NAMES:
    path = source / f"{patient}_{name}.nii.gz"
    scans[name] = path.read_bytes()
    scan = nib.load(path)
    array = np.asarray(scan.dataobj).T.astype(np.uint8)
    x, y = scan.header.get_zooms()[:2]
    size = (round(array.shape[1] * x / 0.3), round(array.shape[0] * y / 0.3))
    buffer = io.BytesIO()
    Image.fromarray(array).resize(size, Image.BILINEAR).save(buffer, "PNG")
    pictures[name] = buffer.getvalue()
    (out / f"{name}.png").write_bytes(pictures[name])

echo = Echo("echo/models/camus_segformer.onnx", "echo/models/camus_ef.json")
print("EF from scan files:", echo.predict(scans)["ef"])
print("EF from pictures:  ", echo.predict(pictures)["ef"])