import sys
import numpy as np
import torch
import torch.nn.functional as F
from camus_nets import build

def load(name):
    data = np.load(f"data/camus/processed/{name}.npz")
    return (torch.from_numpy(data["images"]).float()[:, None] / 255,
            torch.from_numpy(data["masks"]).long())

def prepare(x):
    return ((x - 0.5) / 0.25).expand(-1, 3, -1, -1)

def augment(x, y):
    n = x.size(0)
    r = lambda: torch.rand(n, device=x.device) * 2 - 1
    angle, scale, tx, ty = r() * 0.26, 1 + r() * 0.15, r() * 0.1, r() * 0.1
    cos, sin = torch.cos(angle) / scale, torch.sin(angle) / scale
    theta = torch.stack([torch.stack([cos, -sin, tx], 1), torch.stack([sin, cos, ty], 1)], 1)
    grid = F.affine_grid(theta, x.shape, align_corners=False)
    x = F.grid_sample(x, grid, align_corners=False)
    y = F.grid_sample(y[:, None].float(), grid, mode="nearest", align_corners=False)[:, 0].long()
    x = x.clamp(0, 1) ** (1 + r() * 0.35)[:, None, None, None]
    x = x * (1 + r() * 0.2)[:, None, None, None]
    return x.clamp(0, 1), y

def loss_fn(out, y):
    p = out.float().softmax(1)
    t = F.one_hot(y, 4).permute(0, 3, 1, 2).float()
    dice = (2 * (p * t).sum((0, 2, 3)) + 1) / (p.sum((0, 2, 3)) + t.sum((0, 2, 3)) + 1)
    return F.cross_entropy(out.float(), y) + 1 - dice[1:].mean()

@torch.no_grad()
def dice_scores(model, x, y):
    model.eval()
    scores = []
    for i in range(0, len(x), 8):
        pred = model(prepare(x[i:i + 8].cuda())).argmax(1)
        real = y[i:i + 8].cuda()
        scores.append(torch.stack([
            (2 * ((pred == c) & (real == c)).sum((1, 2)) + 1e-6) /
            ((pred == c).sum((1, 2)) + (real == c).sum((1, 2)) + 1e-6) for c in (1, 2, 3)], 1).cpu())
    return torch.cat(scores).mean(0).tolist()

if __name__ == "__main__":
    name = sys.argv[1]
    torch.manual_seed(42)
    x, y = load("train")
    vx, vy = load("val")
    model = build(name).cuda()
    lr = 1e-3 if name == "unet" else 3e-4
    EPOCHS, BATCH = 60, 8
    steps = len(x) // BATCH
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=EPOCHS * steps)
    scaler = torch.amp.GradScaler("cuda")
    best, wait = 0, 0

    for epoch in range(EPOCHS):
        model.train()
        order = torch.randperm(len(x))
        for i in range(steps):
            pick = order[i * BATCH:(i + 1) * BATCH]
            bx, by = augment(x[pick].cuda(), y[pick].cuda())
            opt.zero_grad()
            with torch.autocast("cuda"):
                out = model(prepare(bx))
            loss = loss_fn(out, by)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            sched.step()
        lv, wall, la = dice_scores(model, vx, vy)
        score = (lv + wall + la) / 3
        print(f"epoch {epoch+1}: chamber {lv:.3f}  wall {wall:.3f}  upper {la:.3f}", flush=True)
        if score > best:
            best, wait = score, 0
            torch.save(model.state_dict(), f"ml/models/camus_{name}.pt")
        else:
            wait += 1
            if wait == 10:
                break
    print("Best average Dice:", round(best, 3))