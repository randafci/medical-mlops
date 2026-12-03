# Deploy to the cloud — FREE, no credit card (Hugging Face · Gradio)

> **Note:** On Hugging Face, the **Docker** Space is now **Paid**. The **Gradio** Space is **Free** —
> so we use Gradio. It also builds the web page for us, so there is **no Dockerfile and no HTML** to write.

نشر الموديل على السحابة **مجانًا ومن غير كارت**. الـ Space = git repo فيه الكود؛ أي **push** بيعمل
**build + deploy أوتوماتيك** = ده الـ CI/CD.

---

## Part 0 — Try it locally first (اختبار محلي)
```bash
pip install -r requirements.txt
python train.py        # creates model.joblib
python app.py          # opens a local Gradio page (http://127.0.0.1:7860)
```
Fill the fields → **Submit** → you get the diabetes probability. ✔

---

## Part 1 — Deploy to a free Gradio Space (أبسط طريقة)

**Step 1 — Free account.** Go to **huggingface.co → Sign Up** (email only, **no card**).

**Step 2 — Create the Space.** Avatar → **New Space**:
- **Space name:** `diabetes-space`
- **License:** MIT
- **SDK:** **Gradio** → template **Blank**
- **Space hardware:** **ZeroGPU — Free**  *(CPU Basic now needs a PRO plan; ZeroGPU is the free option. Our sklearn model uses no GPU code, so it just runs on the Space's CPU — nothing to change.)*
- **Visibility:** Public → **Create Space**.

**Step 3 — Add the files.** Open the Space → **Files → Add file → Upload files**, drag in:
`README.md`, `app.py`, `model_api.py`, `requirements.txt`, `train.py`, `test_app.py`,
`model.joblib`, `metrics.json` → **Commit**.

> Git way (optional): `git clone https://huggingface.co/spaces/USERNAME/diabetes-space`, copy the files in,
> then `git add . && git commit -m "deploy" && git push`. If asked for a password, use an HF **write token**
> (Settings → Access Tokens).

**Step 4 — It builds automatically.** The Space shows **Building → Running**, then your app is live at:
```
https://USERNAME-diabetes-space.hf.space
```
Open it → a public web page for your model. 🎉

**Step 5 — Redeploy = push again.** Edit any file and push (or edit in the web UI) → the Space
**rebuilds and redeploys by itself**. That is continuous deployment.

---

## Part 2 — Full CI/CD from GitHub (tests, then auto-deploy)

لو عايزة تشرحي الـ **CI/CD الكامل** (اختبار الأول، وبعدين نشر تلقائي). في **طريقتين**؛
اختاري واحدة. الأحدث والأأمن هي **(B) Trusted Publisher** — من غير ما تخزّني أي توكن.

### (A) The simple way — a stored `HF_TOKEN` secret
Workflow file: `.github/workflows/deploy-to-hf.yml`

1. حطّي المشروع على **GitHub**.
2. HF → **Settings → Access Tokens → New token (role: write)** → copy it.
3. GitHub repo → **Settings → Secrets and variables → Actions → New secret:** name `HF_TOKEN`, value = the token.
4. In the workflow set `HF_USER` (your username) and `SPACE` (your Space name).
5. `git push origin main`.

> العيب: التوكن ده **طويل العمر** ومتخزّن في GitHub. لو اتسرّب، حد يقدر يكتب على الـ Space.

### (B) The secure way — Trusted Publisher (OIDC) · *recommended*
Workflow file: `.github/workflows/deploy-to-hf-oidc.yml`

الفكرة: بدل توكن ثابت متخزّن، كل مرة الـ workflow بيشتغل، **GitHub بيطلّع توكن مؤقت**
(صالح ~ساعة واحدة، وصلاحية الكتابة على الـ **Space ده بس**). Hugging Face بيتأكد إن
الطلب جاي فعلًا من الريبو والفرع اللي إنتي حدّدتيهم، وبيدّي التوكن المؤقت. **مفيش أي secret بيتخزّن.**

**Step 1 — Put the project on GitHub** (a normal repo).

**Step 2 — Add GitHub as a Trusted Publisher on the Space.**
الـ Space → **Settings → Trusted Publishers → Add publisher**، واملي:
- **Provider:** `GitHub Actions`
- **Repository:** الريبو بتاعك بالشكل `username/repo` (مثلاً `randafci0/diabetes-space`)
- **Branch (optional):** `main`
- **Workflow (optional):** `deploy-to-hf-oidc.yml`  *(اسم ملف الـ workflow — من غير المسار)*
- **Read-only:** سيبيه **فاضي / مش متظبّط** — إحنا محتاجين **write** عشان نعمل push. *(لو علّمتيه، هيقدر يقرا بس ومش هيعرف يرفع.)*
- اضغطي **Add publisher**.

**Step 3 — Edit the workflow.** في `.github/workflows/deploy-to-hf-oidc.yml` ظبطي `HF_USER` و `SPACE`
بنفس القيم اللي كتبتيها في الفورم. (لاحظي إنه فيه `permissions: id-token: write` — دي اللي بتخلّي OIDC يشتغل.)

**Step 4 — Push.** `git push origin main`.

Now **GitHub Actions** runs automatically on every push:
1. **CI** — installs deps, runs `train.py`, runs `pytest` (fails if a test fails).
2. **OIDC exchange** — GitHub mints a short-lived token; the `hf` CLI swaps it for a 1-hour HF token scoped to your Space.
3. **CD** — `hf upload` pushes the files to your Space → the Space **rebuilds and redeploys**.

No stored token, no one touching a server by hand — that is secure CI/CD. ✔

> Under the hood: the push is attributed to a system `[OIDC]` user, and every added/removed publisher is logged in the Space's audit log.

---

## How it is served (إزاي بيتسيرف بعد الرفع)
1. Hugging Face installs `requirements.txt` and runs **`app.py`**.
2. Gradio starts a web server and builds the input form from the `gr.Interface`.
3. `app.py` loads **`model.joblib`** (via `model_api.py`) once at startup.
4. A visitor fills the form → Gradio calls `predict()` → `model.predict_proba` → shows the probability.
5. Every push rebuilds the Space, so updating the model = pushing a new `model.joblib`.

---

## Other free, no-card options
- **Streamlit Community Cloud** — also free, GitHub-connected; similar idea with a Streamlit UI.
- Google Cloud Run / AWS / Azure give more control but **require a credit card** to activate billing.
