import json
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from sklearn.metrics import roc_auc_score, roc_curve
from torch.utils.data import DataLoader
from torchvision import models
from train_img import AUGMENT, CLASSES, PLAIN, Images, predict, table

class NewImages(Images):
    def __getitem__(self, i):
        image = Image.open(f"data/images_v2/{self.ids[i]}.jpg").convert("RGB")
        return self.transform(image), self.y[i]

if __name__ == "__main__":
    torch.manual_seed(42)
    df = table()
    missing = [i for i in df.index if not Path(f"data/images_v2/{i}.jpg").exists()]
    print("ECGs:", len(df), "Missing images:", len(missing))
    assert not missing

    def loader(part, transform, train=False):
        return DataLoader(NewImages(part, transform), batch_size=24, shuffle=train,
                          num_workers=2 if train else 0, persistent_workers=train,
                          pin_memory=True, drop_last=train)

    train = loader(df[df.strat_fold <= 8], AUGMENT, True)
    val = loader(df[df.strat_fold == 9], PLAIN)

    model = models.resnet34()
    model.fc = torch.nn.Linear(model.fc.in_features, 5)
    model.load_state_dict(torch.load("ml/models/image_v1.pt", map_location="cpu"))
    model.cuda()
    EPOCHS = 12
    opt = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 1e-4, total_steps=EPOCHS * len(train))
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
            torch.save(model.state_dict(), "ml/models/image_v2.pt")
        else:
            wait += 1
            if wait == 4:
                break

    model.load_state_dict(torch.load("ml/models/image_v2.pt"))
    truth, pred = predict(model, val)
    thresholds = {}
    for i, c in enumerate(CLASSES):
        fpr, tpr, th = roc_curve(truth[:, i], pred[:, i])
        thresholds[c] = float(th[np.argmax(tpr - fpr)])
    with open("ml/image_results_v2.json", "w") as f:
        json.dump({"val": best, "thresholds": thresholds}, f, indent=2)
    print("Saved ml/models/image_v2.pt")