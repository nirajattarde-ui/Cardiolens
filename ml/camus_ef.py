import json
import numpy as np
import torch
from scipy import ndimage
from camus_nets import build
from camus_train import load, prepare

def disks(mask, spacing):
    lv, atrium = mask == 1, mask == 3
    parts, n = ndimage.label(lv)
    if n == 0 or not atrium.any():
        return None
    lv = parts == 1 + np.argmax(ndimage.sum(lv, parts, range(1, n + 1)))
    dist = ndimage.distance_transform_edt(~atrium, sampling=spacing)
    base = (np.argwhere(lv & (dist <= dist[lv].min() + 2)) * spacing).mean(0)
    points = np.argwhere(lv) * spacing
    apex = points[np.argmax(((points - base) ** 2).sum(1))]
    length = np.linalg.norm(apex - base)
    along = np.clip((points - base) @ (apex - base) / length, 0, length)
    counts = np.histogram(along, bins=20, range=(0, length))[0]
    return counts * spacing[0] * spacing[1] / (length / 20), length

def efs(split, masks=None):
    data = np.load(f"data/camus/processed/{split}.npz")
    names, views, phases = data["patient"], data["view"], data["phase"]
    spacing, ef = data["spacing"], data["ef"]
    masks = data["masks"] if masks is None else masks
    patients = {}
    for i in range(len(names)):
        view = "2" if "2" in str(views[i]) else "4"
        phase = "ES" if str(phases[i]).upper().endswith("S") else "ED"
        patients.setdefault(str(names[i]), {})[view + phase] = i
    ours, real = [], []
    for p in patients.values():
        volumes = []
        for phase in ("ED", "ES"):
            a = disks(masks[p["2" + phase]], spacing[p["2" + phase]])
            b = disks(masks[p["4" + phase]], spacing[p["4" + phase]])
            if a is not None and b is not None:
                volumes.append(np.pi / 4 * (a[0] * b[0]).sum() * max(a[1], b[1]) / 20)
        if len(volumes) == 2:
            ours.append(100 * (volumes[0] - volumes[1]) / volumes[0])
            real.append(float(ef[p["4ED"]]))
    return np.array(ours), np.array(real)

train, val = efs("train"), efs("val")
slope, shift = np.polyfit(np.concatenate([train[0], val[0]]),
                          np.concatenate([train[1], val[1]]), 1)
print(f"correction: EF = {slope:.3f} x ours + ({shift:.2f})")
with open("ml/camus_ef.json", "w") as f:
    json.dump({"slope": float(slope), "shift": float(shift)}, f)

def report(name, masks=None):
    ours, real = efs("test", masks)
    error = slope * ours + shift - real
    print(f"{name:15s} patients {len(ours)}  average error {np.abs(error).mean():.1f}  "
          f"bias {error.mean():+.1f}  match {np.corrcoef(ours, real)[0, 1]:.2f}")

report("doctor outlines")
x, _ = load("test")
total = 0
for name in ["unet", "unet_resnet34", "deeplab", "segformer"]:
    model = build(name, pretrained=False).cuda()
    model.load_state_dict(torch.load(f"ml/models/camus_{name}.pt", weights_only=True))
    model.eval()
    with torch.no_grad():
        probs = torch.cat([model(prepare(x[i:i + 8].cuda())).softmax(1).cpu()
                           for i in range(0, len(x), 8)])
    total = total + probs
    report(name, probs.argmax(1).numpy())
report("ensemble", total.argmax(1).numpy())