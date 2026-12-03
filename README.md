# Medical ML → Cloud, step by step (teaching project)

مشروع تعليمي كامل: من **dataset طبي حقيقي** لحد **موديل شغّال على السحابة** بيتعامل معاه من **صفحة ويب**،
وكله بيتـ **deploy أوتوماتيك** عن طريق **CI/CD**.

**Problem:** predict whether a patient is likely to have **diabetes** (Pima Indians Diabetes dataset — a real, standard medical classification problem).

---

## The big picture (الصورة الكبيرة)

```
  train.py ──> model.joblib ──> app.py (+ index.html) ──> Docker image ──> Cloud Run (public URL)
     ▲                                                          ▲
   data (Kaggle)                                        GitHub Actions (CI/CD)
```

Six steps: **1** data → **2** feature engineering → **3** train & compare models →
**4** evaluate (accuracy/precision/recall) & save → **5** containerize + **CI/CD** → **6** serve via a web page.

---

## Files

| File | What it does |
|---|---|
| `train.py` | Steps 1–4: load data, feature engineering, compare 3 models, save `model.joblib` |
| `app.py` | Step 6: a FastAPI service — `/predict`, `/health`, and the web page at `/` |
| `index.html` | the web interface (a simple form that calls the API) |
| `test_app.py` | tiny tests the CI pipeline runs before every deploy |
| `requirements.txt` | Python dependencies (pinned versions) |
| `Dockerfile` | Step 5: packages everything into a container |
| `.github/workflows/deploy.yml` | **CI/CD**: test → build → deploy to Cloud Run on every push |
| `notebook/diabetes_mlops.ipynb` | the same ML part, step by step with plots (run on Kaggle) |

---

## Run it on your laptop first (جربيه locally)

```bash
pip install -r requirements.txt
python train.py                 # Steps 1–4 → creates model.joblib + metrics.json
uvicorn app:app --reload        # Step 6 → starts the API + web page
```
Open **http://127.0.0.1:8000** → fill the form → get a live prediction.
Test the API directly:
```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"Glucose":180,"BMI":40,"Age":55}'
# → {"diabetes_probability":0.78,"prediction":"At risk"}
```

---

## Deploy to the cloud, automatically (الـ automation + CI/CD)

We use **Google Cloud Run** (serverless containers: you give it an image, it gives you a public HTTPS URL,
it autoscales, and scales to zero when idle). The deploy happens **by itself** through GitHub Actions.

### One-time setup
1. Create a Google Cloud project and enable **Cloud Run** + **Artifact Registry**.
2. Create an Artifact Registry repo named `apps`.
3. Create a **service account**, give it `Cloud Run Admin` + `Artifact Registry Writer` + `Service Account User`, and download its JSON key.
4. In your GitHub repo → **Settings → Secrets and variables → Actions**, add:
   - `GCP_PROJECT_ID` — your project id
   - `GCP_SA_KEY` — paste the whole service-account JSON

### Then: just push your code
```bash
git add . && git commit -m "deploy" && git push origin main
```
That push triggers `.github/workflows/deploy.yml`, which **automatically**:
1. **CI** — installs deps, runs `train.py`, runs `pytest` (stops if a test fails).
2. **CD** — builds the Docker image, pushes it to Artifact Registry, and runs
   `gcloud run deploy` → Cloud Run returns a **public URL** like
   `https://diabetes-api-xxxx.a.run.app`. Open it to use the same web page, now online.

> **CI/CD in one line:** CI = *every change is automatically tested*; CD = *every passing change is
> automatically deployed*. No one logs into a server by hand.

---

## How the model is served after it is uploaded (إزاي بيتسيرف)

1. The container starts and runs `uvicorn app:app` on the port Cloud Run gives it (`$PORT`).
2. `app.py` loads `model.joblib` **once** at startup (the whole pipeline: preprocessing + model).
3. A browser opens `/` → gets `index.html` (the form).
4. The form sends the 8 inputs as JSON to `POST /predict`.
5. `app.py` turns them into a DataFrame, calls `model.predict_proba`, and returns the probability as JSON.
6. The page shows the result. Cloud Run adds more containers automatically if traffic rises, and uses
   `/health` to check the service is alive.

---

## Using the real Kaggle data
`train.py` auto-detects `/kaggle/input/**/diabetes.csv`. On Kaggle: **Add Input → “Pima Indians Diabetes
Database” → Add**, then run. Off Kaggle it falls back to a built-in sample so the project always runs.
