from pathlib import Path
import pandas as pd
import wfdb
from ecg_image import Painter

root = next(Path("data").rglob("ptbxl_database.csv")).parent
df = pd.read_csv(root / "ptbxl_database.csv", index_col="ecg_id")
out = Path("data/images_preview")
out.mkdir(exist_ok=True)

painter = Painter()
for ecg_id, row in df[df.strat_fold <= 8].sample(6, random_state=1).iterrows():
    signal = wfdb.rdsamp(str(root / row.filename_hr))[0]
    painter.draw(signal, out / f"{ecg_id}.png")
    print(ecg_id, row.scp_codes)