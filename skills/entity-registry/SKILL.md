---
name: entity-registry
description: قاعدة جهات واحدة (شركات، معامل، جهات تنظيمية، مصانع، أشخاص) على SQLite مع بحث عربي ورفض أي جهة بلا مصدر. استخدمها لما تحتاج تجمع ٢٦ شركة و٩ معامل و١١٥ جهة في مكان واحد، أو تسأل «مين بيورّد المادة دي» أو «مين يعتمد نتيجة المعمل».
---

# قاعدة جهات واحدة

## المشكلة اللي بتحلها
جهات المشروع متفرقة في شيتات وإيميلات وملفات. مفيش مكان واحد تعرف منه: الجهة اسمها إيه، نوعها، اتصالها، ومين بيورّد لمين.

## الأداة
`entity_registry.py` — سكربت بايثون بمكتبة SQLite بس (stdlib، بلا تثبيت).
- جدول `entity`: الاسم عربي/إنجليزي، النوع (company · lab · authority · factory · person · other)، البلد، الدور (supplier · regulator · lab · manufacturer)، تليفون/إيميل/موقع، `source_url`، `verified_on`.
- جدول `contact`: الأشخاص داخل الجهة.
- جدول `relation`: علاقة بين جهتين (يورّد · يعتمد نتيجة · منافس · ممول) مع رابط الدليل.
- `entity_fts`: بحث نص كامل عربي (FTS5).

**قاعدة إلزامية:** أي `add` من غير `--source-url` بيترفض. الجهة بلا مصدر مش بتدخل القاعدة.

## الاستخدام (مُختبر)
```bash
python3 entity_registry.py init sanad.db
python3 entity_registry.py add sanad.db --name "أليكس فور تريد" --name-en "Alex for Trade" \
  --kind company --country EG --role supplier --source-url "https://…" --notes "تغطية SMP و D90/WPC"
python3 entity_registry.py add sanad.db --name "جهاز تنظيم سلامة الغذاء" --name-en NFSA \
  --kind authority --country EG --role regulator --source-url "https://www.nfsa.gov.eg/"
python3 entity_registry.py link sanad.db 2 1 "يشتري من" --evidence-url "https://…"
python3 entity_registry.py find sanad.db "مصر"      # بحث عربي
python3 entity_registry.py stats sanad.db            # عدّ بالنوع + عدد الجهات بلا مصدر
```
نتيجة الاختبار (٢٨ ديسمبر ٢٠٢٦): القاعدة اتعملت، اتضاف ٣ جهات عربية، البحث عن «مصر» رجّع «لاكتو مصر»، و`add` بلا مصدر اترفض برسالة «مرفوض: source_url مطلوب لكل جهة».

## لو عايز واجهة بشرية
- **Baserow Free** — مجاني للأبد: ٣٠٠٠ صف للمساحة، ٢ جيجا، ٢٠٠٠ كريدت شهريًا. مصدر: https://baserow.io/pricing (اتقرأ ٢٨ ديسمبر ٢٠٢٦).
- **NocoDB** مفتوح المصدر (AGPL) — استضافة ذاتية بلا حد صفوف، لكن محتاج سيرفر. مصدر: https://github.com/nocodb/nocodb

## الحدود
- ملف واحد (SQLite): مناسب لفريق صغير وأجنت واحد يكتب؛ مش للكتابة المتوازية الكتيرة.
- مفيش واجهة ويب — الاستخدام CLI أو SQL أو واجهة فوق الملف.
- النسخ الاحتياطي = نسخ الملف (وملف `-wal` معاه لو مفتوح).

## المصادر
- SQLite: https://www.sqlite.org/
- Baserow Free: https://baserow.io/pricing
- NocoDB: https://github.com/nocodb/nocodb
