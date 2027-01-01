import ast
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import wfdb
from styles import StylePainter, photo

warnings.filterwarnings("ignore", category=DeprecationWarning)
plt.rcParams["figure.max_open_warning"] = 0
root = next(Path("data").rglob("ptbxl_database.csv")).parent
out = Path("data/images_v2")
painters = {}

def make(task):
    ecg_id, filename = task
    path = out / f"{ecg_id}.jpg"
    if path.exists():
        return
    rng = np.random.default_rng(int(ecg_id))
    layout, rhythm = [("3x4", True), ("3x4", False), ("6x2", True), ("6x2", False),
                      ("12x1", False)][rng.choice(5, p=[0.35, 0.10, 0.15, 0.10, 0.30])]
    grid = str(rng.choice(["pink", "grey", "none"], p=[0.6, 0.2, 0.2]))
    ink, width = [("black", 0.7), ("#1f4fbf", 1.3)][rng.choice(2, p=[0.8, 0.2])]
    key = (layout, grid, ink, width, rhythm)
    if key not in painters:
        painters[key] = StylePainter(layout, grid, ink, width, rhythm)
    image = painters[key].draw(wfdb.rdsamp(str(root / filename))[0])
    if rng.random() < 0.25:
        image = photo(image, int(ecg_id))
    temp = out / f"{ecg_id}.part.jpg"
    image.resize((1000, 480)).save(temp, quality=90)
    temp.replace(path)

if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    df = pd.read_csv(root / "ptbxl_database.csv", index_col="ecg_id")
    scp = pd.read_csv(root / "scp_statements.csv", index_col=0)
    good = set(scp[scp.diagnostic == 1].index)
    keep = df.scp_codes.apply(lambda t: any(c in good for c in ast.literal_eval(t)))
    tasks = list(df[keep].filename_hr.items())
    print("Images to make:", len(tasks))
    with ProcessPoolExecutor(max_workers=4) as pool:
        for n, _ in enumerate(pool.map(make, tasks, chunksize=20), 1):
            if n % 1000 == 0:
                print(n, "done")
    print("Finished:", len([p for p in out.glob("*.jpg") if ".part" not in p.name]), "images")