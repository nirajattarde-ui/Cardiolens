import json
import os
import torch
from camus_nets import build
from camus_train import load, prepare

def dice(pred, real):
    return torch.stack([
        (2 * ((pred == c) & (real == c)).sum((1, 2)) + 1e-6) /
        ((pred == c).sum((1, 2)) + (real == c).sum((1, 2)) + 1e-6) for c in (1, 2, 3)], 1)

x, y = load("test")
results, total = {}, 0

def report(name, probs):
    scores = dice(probs.argmax(1), y)
    lv, wall, upper = scores.mean(0).tolist()
    weak = int((scores[:, 0] < 0.85).sum())
    results[name] = {"chamber": round(lv, 4), "wall": round(wall, 4),
                     "upper": round(upper, 4), "chamber_below_085": weak}
    print(f"{name:15s} chamber {lv:.3f}  wall {wall:.3f}  upper {upper:.3f}  weak images {weak}/{len(x)}")

for name in ["unet", "unet_resnet34", "deeplab", "segformer"]:
    path = f"ml/models/camus_{name}.pt"
    model = build(name, pretrained=False).cuda()
    model.load_state_dict(torch.load(path, weights_only=True))
    model.eval()
    with torch.no_grad():
        probs = torch.cat([model(prepare(x[i:i + 8].cuda())).softmax(1).cpu()
                           for i in range(0, len(x), 8)])
    report(name, probs)
    print(f"{'':15s} file size {os.path.getsize(path) / 1e6:.0f} MB")
    total = total + probs

report("ensemble", total / 4)
with open("ml/camus_results.json", "w") as f:
    json.dump(results, f, indent=2)