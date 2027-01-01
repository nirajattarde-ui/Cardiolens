import json
from pathlib import Path
import numpy as np
import torch
import wfdb
from sklearn.metrics import roc_auc_score
from torchvision import models
from styles import StylePainter, photo
from train_img import CLASSES, PLAIN, table
import sys
STYLES = {
    "original": {}, "grey grid": {"grid": "grey"}, "green grid": {"grid": "green"},
    "no grid": {"grid": "none"}, "blue thick line": {"ink": "#1f4fbf", "width": 1.3},
    "no bottom strip": {"rhythm": False}, "6 x 2 layout": {"layout": "6x2"},
    "12 rows": {"layout": "12x1", "rhythm": False}, "phone photo": {},
}

root = next(Path("data").rglob("ptbxl_database.csv")).parent
df = table()
df = df[df.strat_fold == 10].sample(500, random_state=1)
signals = [wfdb.rdsamp(str(root / name))[0] for name in df.filename_hr]
truth = df[CLASSES].values

model = models.resnet34()
model.fc = torch.nn.Linear(model.fc.in_features, 5)
MODEL = sys.argv[1] if len(sys.argv) > 1 else "image"
model.load_state_dict(torch.load(f"ml/models/{MODEL}.pt", map_location="cpu"))
model.cuda().eval()
preview = Path("data/style_preview")
preview.mkdir(exist_ok=True)

results = {}
for name, options in STYLES.items():
    painter = StylePainter(**options)
    scores, batch = [], []
    for i, signal in enumerate(signals):
        image = painter.draw(signal)
        if name == "phone photo":
            image = photo(image, i)
        if i == 0:
            image.save(preview / f"{name}.jpg")
        batch.append(PLAIN(image.resize((1000, 480))))
        if len(batch) == 24 or i == len(signals) - 1:
            with torch.no_grad():
                scores.append(model(torch.stack(batch).cuda()).sigmoid().cpu().numpy())
            batch = []
    results[name] = float(roc_auc_score(truth, np.concatenate(scores)))
    print(f"{name:18} {results[name]:.3f}", flush=True)

Path(f"ml/style_results_{MODEL}.json").write_text(json.dumps(results, indent=2))