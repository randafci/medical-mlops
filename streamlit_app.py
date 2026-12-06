# streamlit_app.py — free web app for the diabetes model (Streamlit Community Cloud).
# Run locally:  streamlit run streamlit_app.py
import streamlit as st
from model_api import score, META

st.set_page_config(page_title="Diabetes Risk Predictor", page_icon="🩺")

st.title("🩺 Diabetes Risk Predictor")
st.caption(
    f"Model: {META['model']} · recall = {META['recall']} · precision = {META['precision']}  "
    "— Machine Learning Systems · Dr. Randa Mohamed"
)
st.write("Enter the patient's data, then press **Predict**.")

# --- inputs (two columns) ---
c1, c2 = st.columns(2)
Pregnancies   = c1.number_input("Pregnancies", 0, 20, 2)
Glucose       = c2.number_input("Glucose", 0, 300, 120)
BloodPressure = c1.number_input("Blood pressure", 0, 200, 70)
SkinThickness = c2.number_input("Skin thickness", 0, 100, 20)
Insulin       = c1.number_input("Insulin", 0, 900, 80)
BMI           = c2.number_input("BMI", 0.0, 70.0, 32.0, step=0.1)
Pedigree      = c1.number_input("Diabetes pedigree function", 0.0, 3.0, 0.4, step=0.01)
Age           = c2.number_input("Age", 1, 120, 33)

# --- predict ---
if st.button("Predict", type="primary"):
    p = score({
        "Pregnancies": Pregnancies, "Glucose": Glucose, "BloodPressure": BloodPressure,
        "SkinThickness": SkinThickness, "Insulin": Insulin, "BMI": BMI,
        "DiabetesPedigreeFunction": Pedigree, "Age": Age,
    })
    st.metric("Probability of diabetes", f"{p*100:.0f}%")
    st.progress(min(max(p, 0.0), 1.0))
    if p >= 0.5:
        st.error(f"⚠ At risk — {p*100:.0f}% probability of diabetes")
    else:
        st.success(f"✓ Low risk — {p*100:.0f}% probability of diabetes")
