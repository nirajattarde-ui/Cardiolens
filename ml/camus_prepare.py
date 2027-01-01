from pathlib import Path
import nibabel as nib
import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split

root = Path("data/camus/database_nifti")
out = Path("data/camus/processed")
out.mkdir(exist_ok=True)

def info(patient, view):
    lines = (root / patient / f"Info_{view}.cfg").read_text().splitlines()
    return dict(line.split(": ", 1) for line in lines if ": " in line)

def load(path, mode):
    scan = nib.load(path)
    array = np.asarray(scan.dataobj).T.astype(np.uint8)
    spacing_x, spacing_y = scan.header.get_zooms()[:2]
    spacing = (array.shape[0] * spacing_y / 256, array.shape[1] * spacing_x / 256)
    return np.array(Image.fromarray(array).resize((256, 256), mode)), spacing

patients = sorted(p.name for p in root.glob("patient*"))
quality = [info(p, "4CH")["ImageQuality"] for p in patients]
train, test = train_test_split(patients, test_size=100, random_state=42, stratify=quality)
quality_of = dict(zip(patients, quality))
train, val = train_test_split(train, test_size=50, random_state=42,
                              stratify=[quality_of[p] for p in train])

for name, group in [("train", train), ("val", val), ("test", test)]:
    images, masks, rows = [], [], []
    for patient in group:
        for view in ["2CH", "4CH"]:
            ef = float(info(patient, view)["EF"])
            for phase in ["ED", "ES"]:
                base = root / patient / f"{patient}_{view}_{phase}"
                image, spacing = load(f"{base}.nii.gz", Image.BILINEAR)
                mask, _ = load(f"{base}_gt.nii.gz", Image.NEAREST)
                images.append(image)
                masks.append(mask)
                rows.append((patient, view, phase, spacing[0], spacing[1], ef, quality_of[patient]))
    columns = list(zip(*rows))
    np.savez_compressed(out / f"{name}.npz", images=np.stack(images), masks=np.stack(masks),
                        patient=columns[0], view=columns[1], phase=columns[2],
                        spacing=np.array([columns[3], columns[4]]).T,
                        ef=np.array(columns[5]), quality=columns[6])
    print(name, "patients:", len(group), "images:", len(images),
          "labels:", np.unique(np.stack(masks)).tolist())