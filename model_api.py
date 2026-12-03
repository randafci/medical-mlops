# model_api.py — the prediction logic (no UI here, so it is easy to test).
import json, joblib, pandas as pd

model = joblib.load("model.joblib")
META = json.load(open("metrics.json"))
FEATURES = META["features"]          # the 8 inputs the model expects

def score(values: dict) -> float:
    """Return the probability of diabetes (0..1) for one patient."""
    row = pd.DataFrame([[values[f] for f in FEATURES]], columns=FEATURES)
    return float(model.predict_proba(row)[:, 1][0])
