import ast
import json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.metrics import roc_auc_score, roc_curve
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms as T

CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]
NORM = T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
PLAIN = T.Compose([T.ToTensor(), NORM])
AUGMENT = T.Compose([T.RandomAffine(1.5, (0.01, 0.02), (0.97, 1.03), fill=255),
                     T.ColorJitter(0.3, 0.3, 0.3), T.ToTensor(), NORM])

def table():
    root = next(Path("data").rglob("ptbxl_database.csv")).parent
    df = pd.read_csv(root / "ptbxl_database.csv", index_col="ecg_id")
    scp = pd.read_csv(root / "scp_statements.csv", index_col=0)
    mapping = scp[scp.diagnostic == 1].diagnostic_class
    for c in CLASSES:
        df[c] = df.scp_codes.apply(lambda t: float(any(
            mapping.get(code) == c for code in ast.literal_eval(t))))
    return df[df[CLASSES].sum(axis=1) > 0]

class Images(Dataset):
    def __init__(self, df, transform):
        self.ids = df.index.to_list()
        self.y = torch.tensor(df[CLASSES].values, dtype=torch.float32)
        self.transform = transform

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        image = Image.open(f"data/images/{self.ids[i]}.jpg").convert("RGB")
        return self.transform(image), self.y[i]

def predict(model, loader):
    model.eval()
    preds, truth = [], []
    with torch.no_grad(), torch.autocast("cuda"):
        for x, y in loader:
            preds.append(model(x.cuda()).float().sigmoid().cpu())
            truth.append(y)
    return torch.cat(truth).numpy(), torch.cat(preds).numpy()

if __name__ == "__main__":
    torch.manual_seed(42)
    df = table()
    missing = [i for i in df.index if not Path(f"data/images/{i}.jpg").exists()]
    print("ECGs:", len(df), "Missing images:", len(missing))
    assert not missing

    def loader(part, transform, train=False):
        return DataLoader(Images(part, transform), batch_size=24, shuffle=train,
                          num_workers=2 if train else 0, persistent_workers=train,
                          pin_memory=True, drop_last=train)

    train = loader(df[df.strat_fold <= 8], AUGMENT, True)
    val = loader(df[df.strat_fold == 9], PLAIN)
    test = loader(df[df.strat_fold == 10], PLAIN)

    model = models.resnet34(weights="DEFAULT")
    model.fc = torch.nn.Linear(model.fc.in_features, 5)
    model.cuda()
    EPOCHS = 15
    opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-4, total_steps=EPOCHS * len(train))
    scaler = torch.amp.GradScaler("cuda")
    loss_fn = torch.nn.BCEWithLogitsLoss()
    best, wait = 0, 0

    for epoch in range(EPOCHS):
        model.train()
        for x, y in train:
            opt.zero_grad()
            with torch.autocast("cuda"):
                loss = loss_fn(model(x.cuda()), y.cuda())
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            sched.step()
        truth, pred = predict(model, val)
        score = roc_auc_score(truth, pred)
        print(f"epoch {epoch+1}: val macro {score:.3f}", flush=True)
        if score > best:
            best, wait = score, 0
            torch.save(model.state_dict(), "ml/models/image.pt")
        else:
            wait += 1
            if wait == 4:
                break

    model.load_state_dict(torch.load("ml/models/image.pt"))
    truth, pred = predict(model, val)
    thresholds = {}
    for i, c in enumerate(CLASSES):
        fpr, tpr, th = roc_curve(truth[:, i], pred[:, i])
        thresholds[c] = float(th[np.argmax(tpr - fpr)])
    truth, pred = predict(model, test)
    per_class = dict(zip(CLASSES, roc_auc_score(truth, pred, average=None).tolist()))
    score = float(np.mean(list(per_class.values())))
    print("Per class:", {k: round(v, 3) for k, v in per_class.items()})
    print(f"TEST macro AUROC: {score:.3f}  ->  {'PASS' if score >= 0.85 else 'FAIL'}")
    with open("ml/image_results.json", "w") as f:
        json.dump({"test": score, "per_class": per_class, "thresholds": thresholds}, f, indent=2)