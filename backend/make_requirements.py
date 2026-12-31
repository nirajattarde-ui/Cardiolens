from importlib.metadata import version
from pathlib import Path

names = ["fastapi", "uvicorn", "python-multipart", "numpy", "onnxruntime", "xgboost",
         "pillow", "sqlalchemy", "psycopg", "psycopg-binary", "pyjwt", "bcrypt", "boto3"]
lines = [f"{'xgboost-cpu' if n == 'xgboost' else n}=={version(n)}" for n in names]
Path(__file__).with_name("requirements.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))