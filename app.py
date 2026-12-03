# app.py — Step 6: serve the model behind a web API + a web page.
# Run locally:  uvicorn app:app --reload   then open http://127.0.0.1:8000
import json, pathlib, pandas as pd, joblib
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Diabetes Risk API")

# Load the trained pipeline (preprocessing + model) ONCE at startup.
model = joblib.load("model.joblib")
META = json.load(open("metrics.json"))
FEATURES = META["features"]

# The 8 inputs the model expects (same names/order as training).
class Patient(BaseModel):
    Pregnancies: float = 2
    Glucose: float = 120
    BloodPressure: float = 70
    SkinThickness: float = 20
    Insulin: float = 80
    BMI: float = 32
    DiabetesPedigreeFunction: float = 0.4
    Age: float = 33

@app.get("/health")                      # used by the cloud to check the service is alive
def health():
    return {"status": "ok", "model": META["model"]}

@app.post("/predict")                    # the prediction endpoint
def predict(p: Patient):
    row = pd.DataFrame([[getattr(p, f) for f in FEATURES]], columns=FEATURES)
    proba = float(model.predict_proba(row)[:, 1][0])
    return {"diabetes_probability": round(proba, 3),
            "prediction": "At risk" if proba >= 0.5 else "Low risk"}

@app.get("/", response_class=HTMLResponse)   # serve the web interface
def home():
    return pathlib.Path("index.html").read_text()
