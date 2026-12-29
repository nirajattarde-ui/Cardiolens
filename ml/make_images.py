import ast
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
import wfdb
from ecg_image import Painter

warnings.filterwarnings("ignore", category=DeprecationWarning)
root = next(Path("data").rglob("ptbxl_database.csv")).parent
out = Path("data/images")
painter = None

def start():
    global painter
    painter = Painter(dpi=100)

def make(task):
    ecg_id, filename = task
    path = out / f"{ecg_id}.jpg"
    if not path.exists():
        temp = out / f"{ecg_id}.part.jpg"
        painter.draw(wfdb.rdsamp(str(root / filename))[0], temp)
        temp.replace(path)

if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    df = pd.read_csv(root / "ptbxl_database.csv", index_col="ecg_id")
    scp = pd.read_csv(root / "scp_statements.csv", index_col=0)
    good = set(scp[scp.diagnostic == 1].index)
    keep = df.scp_codes.apply(lambda t: any(c in good for c in ast.literal_eval(t)))
    tasks = list(df[keep].filename_hr.items())
    print("Images to make:", len(tasks))
    with ProcessPoolExecutor(max_workers=6, initializer=start) as pool:
        for n, _ in enumerate(pool.map(make, tasks, chunksize=20), 1):
            if n % 1000 == 0:
                print(n, "done")
    print("Finished:", len(list(out.glob('*.jpg'))), "images")