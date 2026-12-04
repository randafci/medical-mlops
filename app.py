# app.py — Gradio web app (free on Hugging Face Spaces, no Docker, no credit card).
# Run locally:  python app.py   → opens a local web page.
from importlib import import_module

gr = import_module("gradio")
from model_api import score, META


try:
    spaces = import_module("spaces")
    gpu = spaces.GPU          # on ZeroGPU: registers the function with the scheduler
except Exception:
    def gpu(fn):              # local / non-Spaces: do nothing
        return fn

@gpu
            
def predict(Pregnancies, Glucose, BloodPressure, SkinThickness,
            Insulin, BMI, DiabetesPedigreeFunction, Age):
    p = score({
        "Pregnancies": Pregnancies, "Glucose": Glucose, "BloodPressure": BloodPressure,
        "SkinThickness": SkinThickness, "Insulin": Insulin, "BMI": BMI,
        "DiabetesPedigreeFunction": DiabetesPedigreeFunction, "Age": Age,
    })
    verdict = f"### {'⚠ At risk' if p >= 0.5 else '✓ Low risk'} — {p*100:.0f}% probability of diabetes"
    return {"At risk": p, "Low risk": 1 - p}, verdict

demo = gr.Interface(
    
    fn=predict,
    title="🩺 Diabetes Risk Predictor",
    description=f"Enter the patient's data to estimate diabetes risk. "
                f"Model: {META['model']} · recall={META['recall']} · precision={META['precision']}.",
    inputs=[
        gr.Number(label="Pregnancies", value=2),
        gr.Number(label="Glucose", value=120),
        gr.Number(label="Blood pressure", value=70),
        gr.Number(label="Skin thickness", value=20),
        gr.Number(label="Insulin", value=80),
        gr.Number(label="BMI", value=32),
        gr.Number(label="Diabetes pedigree function", value=0.4),
        gr.Number(label="Age", value=33),
    ],
    outputs=[gr.Label(label="Risk"), gr.Markdown()],
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch(ssr_mode=False)
