---
name: formusense
description: وكيل تطوير تركيبة غذائية offline — من مواصفة مكتوبة لوصفة وعملية، توقع نتيجة التجربة، تشخيص سبب الفشل، وتصحيح قبل إعادة كتابة التركيبة. Python stdlib فقط، مجاني ومفتوح (MIT). استخدمه لتطوير أو تعديل تركيبة حليب متابعة أو أي منتج غذائي.
---

# FormuSense — تطوير تركيبة من مواصفة

## المستودع
https://github.com/Kirisos-Guna/FormuSense — MIT · آخر دفع ٢٠٢٦-٠٩-٣٠ · ١ نجمة · ١٢٦ ملف · **٧٨ ملف بايثون / ٢٨٬٥١٦ سطر**.

## بيعمل إيه فعلًا (من الكود مش من الوصف)
- `app/core/formulate.py` (٤٣ كيلو) بناء وصفة، `optimize.py` تحسين، `reformulate.py` إعادة صياغة.
- `nutrition.py` حساب القيم الغذائية، `physical.py` خصائص فيزيائية، `process.py` خطوات العملية.
- `diagnose.py` تشخيص فشل تجربة، `doe.py` تصميم تجارب، `benchmark.py` مقارنة كفاءة التجارب.
- `spec_review.py` مراجعة مواصفة، `document_brief.py` قراءة مستند R&D وتحويله لمواصفة.

## اتجرب إزاي (٢٨ ديسمبر ٢٠٢٦)
```bash
git clone --depth 1 https://github.com/Kirisos-Guna/FormuSense
cd FormuSense
python3 run.py --seed        # ✅ «Seeded 4 products» — namkeen/cookie/spread/beverage، objective ≈ 0.97
python3 -m unittest discover -s tests -t .   # ✅ مئات التأكيدات عدّت قبل حد الـ١٠٠ ثانية (اختبار واحد skip)
```
بيشتغل على لينكس CPU بلا كارت وبلا أي تثبيت (stdlib + Pillow/Pygments للتقارير بس).

## الاستخدام
```bash
python3 run.py                 # واجهة على http://127.0.0.1:8770
python3 run.py --benchmark     # مقارنة الوكيل بتجربة عامل واحد في المرة
python3 run.py --report        # تقرير DOCX/HTML/Markdown
```
بعد كده تكتب المواصفة (أو ترفع مستند R&D) والوكيل يطلّع وصفة + عملية + توقع + تشخيص.

## الحدود
- **مش مخصص للألبان**: بيشتغل على منتجات غذائية عامة (نماذج تجريبية: مقرمشات، بسكويت، سبريد، مشروب).
- مرجع القيم الغذائية الافتراضي ICMR-NIN 2020 (هندي) — لازم تبدّله بمرجع مصري/Codex قبل أي استخدام رسمي.
- مفيش فيه حدود CXS 156؛ وكيل التركيبة في `AGENTS.md` هو اللي يقارن بالحدود.
- ١ نجمة ومساهم واحد: كود كتير ومنظم، لكن مفيش مجتمع يراجعه.

## المصادر
- المستودع: https://github.com/Kirisos-Guna/FormuSense
- الترخيص: MIT (LICENSE في الجذر)
