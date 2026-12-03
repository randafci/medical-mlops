# test_app.py — tiny tests the CI pipeline runs before every deploy.
from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"

def test_predict_returns_probability():
    r = client.post("/predict", json={"Glucose": 180, "BMI": 40, "Age": 55})
    assert r.status_code == 200
    body = r.json()
    assert 0.0 <= body["diabetes_probability"] <= 1.0
    assert body["prediction"] in ("At risk", "Low risk")
