import io
import numpy as np
import uuid
from fastapi.testclient import TestClient
from PIL import Image
from app.main import app
from app.predictor import answer

client = TestClient(app)
HEA = "t 12 100 1000\n" + "t.dat 16 1000.0(0)/mV 16 0 0 0 0 x\n" * 12
DAT = np.zeros((1000, 12), dtype="<i2").tobytes()

def new_user():
    body = {"email": f"{uuid.uuid4().hex}@test.com", "password": "password123"}
    assert client.post("/auth/register", json=body).status_code == 201
    token = client.post("/auth/login", json=body).json()["token"]
    return body, {"Authorization": f"Bearer {token}"}

_, AUTH = new_user()
client.headers.update(AUTH)

def send(hea=HEA.encode(), dat=DAT):
    return client.post("/predict/signal", files={"hea": ("t.hea", hea), "dat": ("t.dat", dat)})

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_signal():
    response = send()
    assert response.status_code == 200
    assert len(response.json()["result"]) == 5

def test_bad_signal():
    assert send(hea=b"hello").status_code == 400
    assert send(dat=b"123").status_code == 400

def test_large_signal():
    assert send(dat=DAT + b"0").status_code == 413

def test_picture():
    buffer = io.BytesIO()
    Image.new("RGB", (1000, 480), "white").save(buffer, "PNG")
    response = client.post("/predict/image", files={"picture": ("a.png", buffer.getvalue())})
    assert response.json()["experimental"] is True

def test_bad_picture():
    response = client.post("/predict/image", files={"picture": ("a.png", b"not a picture")})
    assert response.status_code == 400

def test_borderline():
    result = answer([0.005, 0.18, 0, 0, 0], [0.05, 0.161, 0.5, 0.5, 0.5])
    assert not result[0]["borderline"]
    assert result[1]["borderline"]

def test_needs_login():
    assert TestClient(app).get("/history").status_code in (401, 403)

def test_duplicate_and_lock():
    body, _ = new_user()
    assert client.post("/auth/register", json=body).status_code == 409
    wrong = {**body, "password": "wrongpassword"}
    codes = [client.post("/auth/login", json=wrong).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]

def test_history_is_private():
    assert send().status_code == 200
    record = client.get("/history").json()[0]["id"]
    _, other = new_user()
    assert client.delete(f"/history/{record}", headers=other).status_code == 404
    assert client.delete(f"/history/{record}").status_code == 204

def test_samples():
    sample = client.get("/samples").json()[0]["id"]
    assert len(client.get(f"/samples/{sample}/signal").json()["signal"]) == 12
    assert client.post(f"/samples/{sample}/predict").status_code == 200
    assert client.get("/samples/nothing/signal").status_code == 404