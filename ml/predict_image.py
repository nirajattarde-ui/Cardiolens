import json
import sys
import torch
from PIL import Image, ImageOps
from torchvision import models
from train_img import CLASSES, PLAIN, table

df = table()
if len(sys.argv) < 2:
    print("Test ECG ids:", df[df.strat_fold == 10].sample(5).index.to_list())
    sys.exit()

image = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
x = PLAIN(image.resize((1000, 480))).unsqueeze(0)

model = models.resnet34()
model.fc = torch.nn.Linear(model.fc.in_features, 5)
model.load_state_dict(torch.load("ml/models/image.pt", map_location="cpu"))
model.eval()
with torch.no_grad():
    scores = model(x).sigmoid()[0].tolist()

thresholds = json.load(open("ml/image_results.json"))["thresholds"]
truth = df.loc[int(sys.argv[2])] if len(sys.argv) > 2 else None
for c, s in zip(CLASSES, scores):
    real = "" if truth is None else f"   true: {'yes' if truth[c] else '-'}"
    print(f"{c:5} {s:.2f}  {'YES' if s >= thresholds[c] else 'no'}{real}")