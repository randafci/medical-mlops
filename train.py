# train.py — Step 1–4: load data, feature engineering, train & compare models, save the best one.
# Dataset: Pima Indians Diabetes (a real, widely-used medical classification problem).
# Run:  python train.py
import json, glob, numpy as np, pandas as pd, joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

SEED = 42
FEATURES = ["Pregnancies","Glucose","BloodPressure","SkinThickness",
            "Insulin","BMI","DiabetesPedigreeFunction","Age"]

# ---------- load the real dataset (Kaggle) with an offline fallback ----------
def load_data():
    hits = glob.glob("/kaggle/input/**/diabetes.csv", recursive=True)
    if hits:
        print("Loaded real dataset:", hits[0]); return pd.read_csv(hits[0])
    # offline fallback: a Pima-like sample so the script always runs
    rng = np.random.default_rng(SEED); n = 768
    g = rng.normal(120, 32, n).clip(44, 199)
    bmi = rng.normal(32, 7, n).clip(18, 67)
    age = rng.integers(21, 70, n)
    d = pd.DataFrame({
        "Pregnancies": rng.integers(0, 15, n),
        "Glucose": g.round(), "BloodPressure": rng.normal(69, 19, n).clip(24, 122).round(),
        "SkinThickness": rng.normal(21, 16, n).clip(0, 70).round(),
        "Insulin": rng.normal(80, 115, n).clip(0, 600).round(),
        "BMI": bmi.round(1), "DiabetesPedigreeFunction": rng.gamma(2, 0.25, n).round(3),
        "Age": age})
    logit = -8.5 + 0.035*g + 0.07*bmi + 0.02*age
    d["Outcome"] = (rng.random(n) < 1/(1+np.exp(-logit))).astype(int)
    print("Real dataset not found — using a built-in sample.")
    return d

df = load_data()
X, y = df[FEATURES].copy(), df["Outcome"].astype(int)

# ---------- Step 2: feature engineering ----------
# In Pima, a 0 in these columns is physically impossible → it means "missing".
# We turn those zeros into NaN so the pipeline can impute them properly.
ZERO_IS_MISSING = ["Glucose","BloodPressure","SkinThickness","Insulin","BMI"]
X[ZERO_IS_MISSING] = X[ZERO_IS_MISSING].replace(0, np.nan)

# Preprocessing lives in the pipeline → fit on training data only (no leakage).
preprocess = Pipeline([("impute", SimpleImputer(strategy="median")),
                       ("scale",  StandardScaler())])

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)

# ---------- Step 3: try several models, pick the best by cross-validated recall ----------
candidates = {
    "LogisticRegression": LogisticRegression(max_iter=1000, class_weight="balanced"),
    "RandomForest":       RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=SEED),
    "GradientBoosting":   GradientBoostingClassifier(random_state=SEED),
}
scores = {}
for name, clf in candidates.items():
    pipe = Pipeline([("prep", preprocess), ("clf", clf)])
    scores[name] = cross_val_score(pipe, X_tr, y_tr, cv=5, scoring="recall").mean()
    print(f"{name:20s} CV recall = {scores[name]:.3f}")

best_name = max(scores, key=scores.get)
model = Pipeline([("prep", preprocess), ("clf", candidates[best_name])]).fit(X_tr, y_tr)
print("Selected model:", best_name)

# ---------- Step 4: evaluate (accuracy / precision / recall) ----------
pred = model.predict(X_te)
metrics = {
    "model": best_name,
    "accuracy":  round(accuracy_score(y_te, pred), 3),
    "precision": round(precision_score(y_te, pred), 3),
    "recall":    round(recall_score(y_te, pred), 3),
    "f1":        round(f1_score(y_te, pred), 3),
}
print("Test metrics:", metrics)

# ---------- save the model + its metrics (the serving app loads these) ----------
joblib.dump(model, "model.joblib")
json.dump({"features": FEATURES, **metrics}, open("metrics.json", "w"), indent=2)
print("Saved model.joblib and metrics.json")
