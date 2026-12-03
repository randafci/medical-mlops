---
title: Diabetes Risk Predictor
emoji: 🩺
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 4.44.1
app_file: app.py
pinned: false
license: mit
---

# Diabetes Risk Predictor — Hugging Face Space (Gradio, FREE)

A machine-learning model served as a web app on a **free Hugging Face Space** — **no Docker, no credit card**.
Problem: predict diabetes from patient data (Pima Indians Diabetes dataset).

- `train.py` — train & save the model (`model.joblib`)
- `model_api.py` — the prediction logic (testable)
- `app.py` — the Gradio web interface
- See **`DEPLOY_STEPS.md`** for the full step-by-step deploy + CI/CD guide.
