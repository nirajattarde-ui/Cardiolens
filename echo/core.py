import gzip
import io
import json

import nibabel as nib
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps
from scipy import ndimage

NAMES = ["2CH_ED", "2CH_ES", "4CH_ED", "4CH_ES"]
LIMIT = 10_000_000


def read_scan(data):
    """Turn the bytes of a .nii.gz file into a 256x256 picture and its pixel size in mm."""
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as packed:
            raw = packed.read(LIMIT + 1)
        assert len(raw) <= LIMIT
        scan = nib.Nifti1Image.from_bytes(raw)
        assert len(scan.shape) == 2 and min(scan.shape) >= 64 and max(scan.shape) <= 2000
        array = np.asarray(scan.dataobj).T.astype(np.uint8)
        x, y = scan.header.get_zooms()[:2]
        assert 0 < x < 5 and 0 < y < 5
    except Exception:
        raise ValueError("Need a 2D ultrasound .nii.gz file in the CAMUS format")
    spacing = np.array([array.shape[0] * y / 256, array.shape[1] * x / 256])
    return np.array(Image.fromarray(array).resize((256, 256), Image.BILINEAR)), spacing


def read_picture(data):
    """Turn a cropped PNG or JPG into a 256x256 picture. Pixels are assumed to be square."""
    try:
        image = Image.open(io.BytesIO(data))
        assert image.format in ("PNG", "JPEG")
        assert min(image.size) >= 64 and max(image.size) <= 2000
        image = ImageOps.exif_transpose(image).convert("L")
    except Exception:
        raise ValueError("Need a PNG or JPG picture (64 to 2000 pixels), or a .nii.gz file")
    spacing = np.array([image.height, image.width]) * 0.3 / 256
    return np.array(image.resize((256, 256), Image.BILINEAR)), spacing


def read_file(data):
    return read_scan(data) if data[:2] == b"\x1f\x8b" else read_picture(data)


def disks(mask, spacing):
    lv, atrium = mask == 1, mask == 3
    parts, n = ndimage.label(lv)
    if n == 0 or not atrium.any():
        return None
    lv = parts == 1 + np.argmax(ndimage.sum(lv, parts, range(1, n + 1)))
    dist = ndimage.distance_transform_edt(~atrium, sampling=spacing)
    base = (np.argwhere(lv & (dist <= dist[lv].min() + 2)) * spacing).mean(0)
    points = np.argwhere(lv) * spacing
    apex = points[np.argmax(((points - base) ** 2).sum(1))]
    length = np.linalg.norm(apex - base)
    along = np.clip((points - base) @ (apex - base) / length, 0, length)
    counts = np.histogram(along, bins=20, range=(0, length))[0]
    return counts * spacing[0] * spacing[1] / (length / 20), length


def volume(two, four):
    a, b = disks(*two), disks(*four)
    if a is None or b is None:
        raise ValueError("Could not find the heart chambers in these pictures")
    return np.pi / 4 * (a[0] * b[0]).sum() * max(a[1], b[1]) / 20

def tidy(mask):
    clean = np.zeros_like(mask)
    for label in (1, 2, 3):
        parts, n = ndimage.label(mask == label)
        if n:
            clean[parts == 1 + np.argmax(np.bincount(parts.ravel())[1:])] = label
    return clean

class Echo:
    def __init__(self, model_path, ef_path):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.enable_cpu_mem_arena = False
        self.session = ort.InferenceSession(str(model_path), options,
                                            providers=["CPUExecutionProvider"])
        with open(ef_path) as f:
            self.fix = json.load(f)

    def outline(self, image):
        x = (image.astype(np.float32) / 255 - 0.5) / 0.25
        x = np.repeat(x[None, None], 3, axis=1)
        return self.session.run(None, {"image": x})[0][0].argmax(0).astype(np.uint8)

    def predict(self, files):
        """files: {"2CH_ED": bytes, "2CH_ES": bytes, "4CH_ED": bytes, "4CH_ES": bytes}"""
        scans = {name: read_file(files[name]) for name in NAMES}
        for view in ("2CH", "4CH"):
            if not np.allclose(scans[f"{view}_ED"][1], scans[f"{view}_ES"][1], rtol=0.01):
                raise ValueError(f"The two {view} pictures must be cropped to the same size")
        masks = {name: self.outline(scans[name][0]) for name in NAMES}
        full, squeezed = [
            volume((masks[f"2CH_{p}"], scans[f"2CH_{p}"][1]),
                   (masks[f"4CH_{p}"], scans[f"4CH_{p}"][1])) for p in ("ED", "ES")]
        if squeezed >= full:
            raise ValueError("The squeezed heart looks bigger than the full one. Check ED and ES files")
        ef = 100 * (full - squeezed) / full
        ef = float(np.clip(self.fix["slope"] * ef + self.fix["shift"], 0, 100))
        return {"ef": round(ef, 1),
                "images": {name: scans[name][0] for name in NAMES},
                "masks": {name: tidy(mask) for name, mask in masks.items()}}