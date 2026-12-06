# Smart Road Safety AI — Accident Outcome Prediction

مشروع Data Science / Machine Learning كامل لتحليل سجلات حوادث المرور والتنبؤ بفئة نتيجة الحادث المسجل.

## 1) فكرة المشروع وحدوده
- **نوع المشكلة:** Binary Classification.
- **Target:** `crash_type` بفئتين: `NO INJURY / DRIVE AWAY` و`INJURY AND / OR TOW DUE TO CRASH`.
- النموذج يتوقع فئة النتيجة **بشرط وجود سجل حادث**؛ لا يتنبأ هل سيقع حادث أم لا.
- لا توجد أي مدخلات جغرافية في النموذج أو فورم التنبؤ.
- إزالة الموقع من المدخلات لا تعني أن بيانات التدريب تمثل كل الدول أو أن النتائج قابلة للتعميم عالمياً.

## 2) الملفات
- `traffic_accidents.csv`: ملف البيانات المرفق.
- `src/data_utils.py`: قراءة وتنظيف البيانات.
- `src/config.py`: الأعمدة المستخدمة والإعدادات.
- `src/train_model.py`: تدريب ومقارنة Logistic Regression وRandom Forest وExtra Trees.
- `app.py`: تطبيق Streamlit بثلاث صفحات تبويب: Prediction وDashboard وModel Evaluation.
- `models/`: الموديل المدرب بعد تشغيل التدريب.
- `reports/`: نتائج المقارنة ومقاييس الاختبار.

## 3) التشغيل على Windows وVS Code
1. فك ضغط المشروع.
2. افتح مجلد `Smart_Road_Safety_AI` في VS Code.
3. افتح Terminal داخل المجلد.
4. أنشئ بيئة افتراضية (اختياري لكنه مفضل):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
5. ثبت المكتبات:
   ```bash
   python -m pip install -r requirements.txt
   ```
6. درّب النماذج:
   ```bash
   python -m src.train_model
   ```
   ستظهر المقاييس الفعلية في الطرفية، وسيُحفظ أفضل موديل حسب Macro F1 داخل `models/`، والنتائج داخل `reports/model_metrics.json`.
7. شغّل التطبيق:
   ```bash
   streamlit run app.py
   ```
   ثم افتح عنوان Local URL الذي يظهر في الطرفية.

يمكن استخدام `run_training.bat` و`run_app.bat` بالنقر المزدوج بعد تثبيت Python.

## 4) الأعمدة المستخدمة
**Categorical:** `traffic_control_device`, `weather_condition`, `lighting_condition`, `trafficway_type`, `alignment`, `roadway_surface_cond`, `road_defect`, `intersection_related_i`.

**Numeric:** `crash_hour`, `crash_day_of_week`, `crash_month`.

## 5) منع Target Leakage
تم استبعاد `damage`, `most_severe_injury`, كل أعمدة أعداد الإصابات، وكذلك `first_crash_type` و`prim_contributory_cause` و`num_units` و`crash_date` من مدخلات التنبؤ. بعض هذه الحقول قد تكون مرتبطة بالنتيجة أو غير متاحة عند لحظة التنبؤ المقصودة.

## 6) التنظيف
- حذف الصفوف المكررة تماماً.
- التحقق من صيغة `crash_date` دون إدخال التاريخ النصي في النموذج.
- الاحتفاظ بفئتي Target المحددتين فقط.
- تحويل القيم الفئوية الفارغة إلى `UNKNOWN`.
- التحقق من نطاق الساعة (0–23)، واليوم (1–7)، والشهر (1–12).
- ملخص التنظيف الدقيق محفوظ مع نتائج التدريب.

## 7) تقييم النماذج
يتم تقسيم البيانات Stratified Train/Test بنسبة 80/20 مع `random_state=42`. تتم مقارنة ثلاثة نماذج، والاختيار حسب Macro F1 حتى لا نهتم بفئة واحدة فقط. يتم أيضاً حساب Accuracy وMacro Precision وMacro Recall وROC AUC وConfusion Matrix وClassification Report. لا تكتبي أي رقم في التقرير قبل تشغيل التدريب وقراءة النتائج الناتجة.

## 8) اختبار سريع
```bash
python -m pytest -q
```

## 9) تنبيه علمي
التنبؤ تقدير إحصائي وليس تشخيصاً أو ضماناً لسلامة الطريق. الداتا المقدمة تبدو مرتبطة بنطاق/جهة واحدة؛ لذلك يلزم اختبار خارجي على بيانات مناطق أخرى قبل الادعاء بالتعميم.
