import os
import time

import jwt

os.environ.setdefault("SECRET_KEY", "local-test-key-local-test-key-123")
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
token = jwt.encode({"sub": "1", "exp": time.time() + 600}, os.environ["SECRET_KEY"], algorithm="HS256")
login = {"Authorization": f"Bearer {token}"}

print("health:", client.get("/health").json())
samples = client.get("/samples").json()
first = samples[0]["id"]
print("without login:", client.post(f"/samples/{first}/predict").status_code)
for s in samples:
    result = client.post(f"/samples/{s['id']}/predict", headers=login).json()
    print(s["id"], "doctor EF", s["doctor_ef"], " our EF", result["ef"], " pictures", len(result["views"]))
bad = {k: ("x.nii.gz", b"not a scan") for k in ["two_ed", "two_es", "four_ed", "four_es"]}
print("bad file:", client.post("/predict", headers=login, files=bad).status_code)