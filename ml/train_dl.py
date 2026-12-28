import sys
import numpy as np
import torch
from sklearn.metrics import roc_auc_score
import nets

torch.manual_seed(42)
name = sys.argv[1]

def load(split):
    X = torch.from_numpy(np.load(f"data/processed/X_{split}.npy")).transpose(1, 2)
    return X, torch.from_numpy(np.load(f"data/processed/Y_{split}.npy"))

Xtr, Ytr = load("train")
Xva, Yva = load("val")
model = getattr(nets, name)().cuda()
EPOCHS, BS = 30, 128
steps = len(Xtr) // BS
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)

max_lr = 1e-3 if name == "cnn_transformer" else 3e-3
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr, total_steps=EPOCHS * steps)

loss_fn = torch.nn.BCEWithLogitsLoss()
best, wait = 0, 0

for epoch in range(EPOCHS):
    model.train()
    order = torch.randperm(len(Xtr))
    for b in range(steps):
        idx = order[b * BS:(b + 1) * BS]
        x, y = Xtr[idx].cuda(), Ytr[idx].cuda()
        x = x * (0.8 + 0.4 * torch.rand(len(x), 1, 1, device="cuda"))
        opt.zero_grad()
        loss_fn(model(x), y).backward()
        opt.step()
        sched.step()

    model.eval()
    with torch.no_grad():
        pred = torch.cat([model(b.cuda()).sigmoid().cpu() for b in Xva.split(256)])
    aucs = roc_auc_score(Yva, pred, average=None)
    score = aucs.mean()
    print(f"epoch {epoch+1}: macro {score:.3f}  per class {np.round(aucs, 3)}")
    if score > best:
        best, wait = score, 0
        torch.save(model.state_dict(), f"ml/models/{name}.pt")
    else:
        wait += 1
        if wait == 8:
            break

print(f"Best {name} macro AUROC: {best:.3f}")