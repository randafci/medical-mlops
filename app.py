
import gradio as gr
import torch
import spaces

from model_api import score, META


@spaces.GPU(duration=30)
def predict(
    Pregnancies,
    Glucose,
    BloodPressure,
    SkinThickness,
    Insulin,
    BMI,
    DiabetesPedigreeFunction,
    Age
):
    # Step 1: Verify GPU availability
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is not available")

    # Step 2: Execute a real GPU operation
    device = torch.device("cuda")

    gpu_data = torch.tensor(
        [
            Pregnancies,
            Glucose,
            BloodPressure,
            SkinThickness,
            Insulin,
            BMI,
            DiabetesPedigreeFunction,
            Age
        ],
        dtype=torch.float32,
        device=device
    )

    gpu_checksum = torch.sum(gpu_data ** 2).item()

    # Step 3: Original Scikit-learn prediction
    p = score({
        "Pregnancies": Pregnancies,
        "Glucose": Glucose,
        "BloodPressure": BloodPressure,
        "SkinThickness": SkinThickness,
        "Insulin": Insulin,
        "BMI": BMI,
        "DiabetesPedigreeFunction": DiabetesPedigreeFunction,
        "Age": Age,
    })

    verdict = (
        f"### {'⚠ At risk' if p >= 0.5 else '✓ Low risk'}"
        f" — {p*100:.0f}% probability of diabetes"
    )

    gpu_status = (
        f"**GPU:** {torch.cuda.get_device_name(0)}\n\n"
        f"**GPU checksum:** {gpu_checksum:.2f}\n\n"
        f"**Prediction model:** Scikit-learn (CPU)"
    )

    return (
        {"At risk": float(p), "Low risk": float(1-p)},
        verdict,
        gpu_status
    )


demo = gr.Interface(
    fn=predict,
    title="Diabetes Risk Predictor - ZeroGPU",
    description=(
        f"Model: {META['model']} | "
        f"Recall: {META['recall']} | "
        f"Precision: {META['precision']}"
    ),
    inputs=[
        gr.Number(label="Pregnancies", value=2),
        gr.Number(label="Glucose", value=120),
        gr.Number(label="Blood Pressure", value=70),
        gr.Number(label="Skin Thickness", value=20),
        gr.Number(label="Insulin", value=80),
        gr.Number(label="BMI", value=32),
        gr.Number(label="Diabetes Pedigree Function", value=0.4),
        gr.Number(label="Age", value=33),
    ],
    outputs=[
        gr.Label(label="Risk"),
        gr.Markdown(),
        gr.Markdown(label="Execution Information")
    ],
    flagging_mode="never"
)

if __name__ == "__main__":
    demo.launch()
