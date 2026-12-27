---
name: reputation-watch
description: مراقبة سمعة وتنبيهات لجهة أو مادة أو منتج من مصادر أخبار عامة بلا مفتاح (Google News RSS، Bing News RSS) مع تخزين حالة يمنع تكرار نفس الخبر. استخدمها لما تحتاج تعرف أي خبر طلع عن مورد أو معمل أو منافس أو عن حليب المتابعة.
---

# مراقبة سمعة وتنبيهات

## المشكلة اللي بتحلها
مفيش طريقة تعرف إن في خبر أو شكوى أو قرار طلع عن مورد أو معمل أو منافس قبل ما حد تاني يقوله.

## الأدوات المجانية
1. **Google News RSS** — رابط بحث RSS، بلا مفتاح وبلا حساب، بيرجّع حتى ١٠٠ نتيجة للاستعلام، عربي وإنجليزي.
   `https://news.google.com/rss/search?q=<الاستعلام>&hl=ar&gl=EG&ceid=EG:ar`
2. **Bing News RSS** — احتياطي: `https://www.bing.com/news/search?q=<الاستعلام>&format=rss`
3. **Google Alerts** — تنبيهات إيميل مجانية بلا API: https://www.google.com/alerts
4. **GDELT DOC 2.0** — بحث أخبار عالمي مجاني بلا مفتاح، ٦٥ لغة، آخر ٣ شهور: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/ — **لكن** بيحدد طلب واحد كل ٥ ثواني، ومن IP مشترك بيرجع 429 (اتجرّب ٣ مرات النهاردة ورفض).
5. **changedetection.io** — مفتوح المصدر Apache-2.0، يراقب صفحة معينة (سعر، مخزون، صفحة جهة) ويبعت تنبيه إيميل/تيليجرام/سلاك. https://github.com/dgtlmoon/changedetection.io

## الاستخدام (مُختبر)
```bash
python3 reputation_watch.py "حليب مجفف استيراد" --lang ar --limit 8 --state watch.json
python3 reputation_watch.py "Lacto Egypt" --lang en --limit 10 --bing --state watch.json
```
النتيجة: أول تشغيل رجّع ٨ أخبار عربية حقيقية (صوت المغرب، الحدث 24، Hespress) بتواريخ ٢٥–٢٦ ديسمبر ٢٠٢٦، والثاني بيرجّع الجديد بس (`new`).

## الحدود
- Google News RSS غير موثّق رسميًا؛ ممكن يتغير أو يتحدد من غير إشعار.
- مفيش أرشيف تاريخي: الأخبار اللي بتقع من الفيد مابتتحفظش — خزّنها انت (السكربت بيعمل كده في `--state`).
- بيرجّع العنوان والرابط والمصدر والتاريخ، مش نص الخبر الكامل.
- GDELT من IP سحابي مشترك عمليًا مقفول بـ429؛ استخدمه من IP مستقر أو بلاش.

## المصادر
- Google News RSS: https://news.google.com/rss/search
- Google Alerts: https://www.google.com/alerts
- GDELT DOC 2.0: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
- changedetection.io: https://github.com/dgtlmoon/changedetection.io
