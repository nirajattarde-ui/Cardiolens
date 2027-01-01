import os
from pathlib import Path
import boto3

folder = Path(__file__).parent / "models"
folder.mkdir(exist_ok=True)

client = boto3.client("s3", endpoint_url="https://" + os.environ["B2_ENDPOINT"],
                      aws_access_key_id=os.environ["B2_KEY_ID"],
                      aws_secret_access_key=os.environ["B2_APP_KEY"])

for name in ["camus_segformer.onnx", "camus_ef.json"]:
    if not (folder / name).exists():
        client.download_file(os.environ["B2_BUCKET"], name, str(folder / name))
    print("ready:", name)