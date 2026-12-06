# Deploy to the cloud — FREE, no credit card (Streamlit Community Cloud)

نشر الموديل على السحابة **مجانًا ومن غير كارت ومن غير GPU** — مثالي لموديل sklearn.
الفكرة: Streamlit Community Cloud بيتربط بريبو GitHub بتاعك، وأي **push** بيعمل **redeploy أوتوماتيك** = ده الـ CD.

---

## Part 0 — Try it locally first (اختبار محلي)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
بيفتح صفحة على `http://localhost:8501` → املي الحقول → **Predict** → تظهر النسبة. ✔

---

## Part 1 — Put the project on GitHub
ارفعي ملفات الفولدر ده على ريبو GitHub (ممكن نفس الريبو بتاع قبل، بس بدّلي الملفات):
`streamlit_app.py` · `model_api.py` · `model.joblib` · `metrics.json` · `requirements.txt` ·
`train.py` · `test_app.py` · `.github/workflows/ci.yml` · `README.md`

> **مهم:** لازم يكون فيه `requirements.txt` و `streamlit_app.py` في جذر الريبو.

---

## Part 2 — Deploy on Streamlit Community Cloud (مجاني، من غير كارت)

1. روحي **https://share.streamlit.io** → **Sign in with GitHub** (بحساب GitHub بس، **من غير كارت**).
2. اضغطي **Create app → Deploy a public app from GitHub**.
3. املي:
   - **Repository:** `randafci/<اسم-الريبو>`
   - **Branch:** `main`
   - **Main file path:** `streamlit_app.py`
4. اضغطي **Deploy**.
5. Streamlit هيركّب `requirements.txt` ويشغّل التطبيق، ويدّيكي لينك عام زي:
   ```
   https://<your-app-name>.streamlit.app
   ```
افتحيه → صفحة الموديل شغّالة أونلاين. 🎉

---

## Part 3 — CI/CD (الأتمتة اللي تشرحيها للطلبة)

- **CD (نشر تلقائي):** أي تعديل على GitHub + `git push` → Streamlit Cloud **يعيد النشر لوحده** على طول. مفيش توكن، مفيش سيرفر تلمسيه بإيدك.
- **CI (اختبارات):** ملف `.github/workflows/ci.yml` بيشغّل الاختبارات (`pytest`) على كل push. لو اختبار وقع، بيظهر ❌ في تبويب **Actions** — فإنتي عارفة إن في مشكلة قبل ما حد يستخدم الصفحة.

خط كامل: **push → GitHub Actions يختبر → Streamlit Cloud ينشر → صفحة ويب عامة.** ✔

---

## إزاي بيتسيرف (للشرح)
1. Streamlit Cloud بيقرا `requirements.txt` ويركّب المكتبات.
2. بيشغّل `streamlit_app.py`.
3. التطبيق بيحمّل `model.joblib` (عن طريق `model_api.py`) أول ما يبدأ.
4. الزائر بيملا الحقول ويضغط Predict → `model.predict_proba` → تظهر النسبة.
5. كل push بيعيد النشر، فتحديث الموديل = رفع `model.joblib` جديد.

---

## ليه Streamlit مش Hugging Face هنا؟
الـ Hugging Face Spaces المجاني بقى على **ZeroGPU** بس (الـ CPU basic بقى مدفوع)، و ZeroGPU متعمل لموديلات **GPU** — فموديل sklearn اللي بيشتغل على CPU بيدّي أخطاء عند التنبؤ. Streamlit Community Cloud **مجاني وعلى CPU**، فهو المكان الصح لموديل زي ده.
