import json
import shutil
import numpy as np
import torch
from sklearn.metrics import roc_auc_score
from torch.utils.data import DataLoader
from torchvision import models
from train_img import CLASSES, PLAIN, Images, predict, table

df = table()
test = DataLoader(Images(df[df.strat_fold == 10], PLAIN), batch_size=24)
model = models.resnet34()
model.fc = torch.nn.Linear(model.fc.in_features, 5)
model.load_state_dict(torch.load("ml/models/image_v2.pt", map_location="cpu"))
model.cuda()

truth, pred = predict(model, test)
per_class = dict(zip(CLASSES, roc_auc_score(truth, pred, average=None).tolist()))
score = float(np.mean(list(per_class.values())))
thresholds = json.load(open("ml/image_results_v2.json"))["thresholds"]
with open("ml/image_results.json", "w") as f:
    json.dump({"test": score, "per_class": per_class, "thresholds": thresholds}, f, indent=2)
shutil.copy("ml/models/image_v2.pt", "ml/models/image.pt")
print("Full test score:", round(score, 3))