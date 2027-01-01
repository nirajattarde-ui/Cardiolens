from pathlib import Path
import nibabel as nib
import numpy as np
from PIL import Image, ImageDraw

folder = Path("data/camus/database_nifti/patient0001")
print(*sorted(p.name for p in folder.iterdir()), sep="\n")
print((folder / "Info_2CH.cfg").read_text())

COLOURS = {1: (255, 60, 60), 2: (60, 200, 90), 3: (70, 130, 255)}
sheet = Image.new("RGB", (1600, 830), "black")
for n, (view, phase) in enumerate([("2CH", "ED"), ("2CH", "ES"), ("4CH", "ED"), ("4CH", "ES")]):
    scan = nib.load(folder / f"patient0001_{view}_{phase}.nii.gz")
    image = np.asarray(scan.dataobj).T.astype(np.float32)
    mask = np.asarray(nib.load(folder / f"patient0001_{view}_{phase}_gt.nii.gz").dataobj).T
    print(view, phase, "size:", image.shape, "pixel size:", scan.header.get_zooms()[:2],
          "labels:", np.unique(mask).tolist())
    grey = np.stack([image] * 3, axis=-1)
    coloured = grey.copy()
    for label, colour in COLOURS.items():
        coloured[mask == label] = 0.6 * grey[mask == label] + 0.4 * np.array(colour)
    for row, picture in enumerate([grey, coloured]):
        sheet.paste(Image.fromarray(picture.astype(np.uint8)).resize((400, 400)), (n * 400, 30 + row * 400))
    ImageDraw.Draw(sheet).text((n * 400 + 10, 10), f"{view} {phase}", fill="white")
sheet.save("data/camus_preview.jpg")
print("Saved data/camus_preview.jpg")