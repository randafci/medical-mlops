# Diabetes Risk Predictor — Streamlit (FREE, no credit card)

A machine-learning model served as a web app on **Streamlit Community Cloud** — free, no credit card, CPU.
Problem: predict diabetes from patient data (Pima Indians Diabetes dataset).

- `train.py` — train & save the model (`model.joblib`)
- `model_api.py` — the prediction logic (testable)
- `streamlit_app.py` — the web interface
- `test_app.py` — unit test for the prediction logic
- `.github/workflows/ci.yml` — CI: runs the tests on every push
- See **`DEPLOY_STREAMLIT.md`** for the full step-by-step deploy guide.

## Run locally
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
