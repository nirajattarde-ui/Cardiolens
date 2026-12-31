import os
import sys
from pathlib import Path
import boto3

FILES = ["cnn.onnx", "resnet.onnx", "cnn_transformer.onnx", "image.onnx",
         "scaler.npz", "results.json", "image_results.json"]
FILES += [f"xgb_{c}.json" for c in ["NORM", "MI", "STTC", "CD", "HYP"]]

folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "models"
folder.mkdir(parents=True, exist_ok=True)

client = boto3.client("s3", endpoint_url="https://" + os.environ["B2_ENDPOINT"],
                      aws_access_key_id=os.environ["B2_KEY_ID"],
                      aws_secret_access_key=os.environ["B2_APP_KEY"])

for name in FILES:
    if not (folder / name).exists():
        client.download_file(os.environ["B2_BUCKET"], name, str(folder / name))
    print("ready:", name)