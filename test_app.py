# test_app.py — tests the prediction logic (no UI needed). The CI runs this before deploy.
from model_api import score

def test_score_in_range():
    p = score({"Pregnancies":2,"Glucose":185,"BloodPressure":70,"SkinThickness":20,
               "Insulin":80,"BMI":41,"DiabetesPedigreeFunction":0.4,"Age":56})
    assert 0.0 <= p <= 1.0

def test_high_glucose_higher_risk():
    base = {"Pregnancies":1,"Glucose":90,"BloodPressure":70,"SkinThickness":20,
            "Insulin":80,"BMI":22,"DiabetesPedigreeFunction":0.2,"Age":25}
    high = {**base, "Glucose":190, "BMI":42, "Age":60}
    assert score(high) > score(base)
