# video-pipeline

نص → تعليق صوتي عربي → كابشن محروق → MP4 عمودي 1080×1920.

## إيه اللي بيعمله

| الملف | بيعمل إيه |
|---|---|
| `pipeline.py` | الخط كامل: بياخد ملف نص، بيعمل صوت لكل جملة، بيركّب الكابشن، ويطلع MP4. وبوابة قبل الرندر بترفض لو كابشن ناقص أو منتهي بحرف جر أو فيه خطأ إملائي معروف. |
| `measure.py` | بيقيس الملف النهائي: المدة، الأبعاد، الفريمات، البِت ريت، الكوديك، الحجم، والـloudness بـebur128 (BS.1770) — وبس. بيقرا الملف مش الهدف. |
| `reports/` | تقرير تجربة ١٤ أداة (٦ اشتغلوا / ٨ اترفضوا) وقائمة الأوامر اللي اشتغلت. |

## استخدام

```bash
python3 pipeline.py --text script.txt --out out/
python3 pipeline.py --text script.txt --out out/ --tts gemini --voice Sadaltager
python3 measure.py out/final.mp4 --json
```

## المتطلبات

- `ffmpeg` و`ffprobe` (لازم يكون فيهم libass للكابشن وloudnorm).
- `ffmpeg-skill` عند كوميت `69925be3fd4041630b760909738442b5b3cdc516` — [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT).
- `edge-tts` و`faster-whisper` من PyPI.
- خط عربي عندك (افتراضي: Noto Sans Arabic).

**سكريبت التركيب (`setup.sh`) مش هنا عن قصد** — بيجيب كود من مستودع خارجي ويركّب حزم، ومحتاج مراجعة قبل ما يتنشر على `main`. موجود على فرع `tools/video-pipeline`.

## الترخيص

كودنا — ملك الفريق. مبني على `ffmpeg-skill` (MIT). تراخيص `edge-tts` و`faster-whisper` لسه **مش متحققة** — لازم تتأكد قبل أي توزيع.

## الحالة

الكود متسلّم ومستخدم في الشغل، بس **ماتشغّلش في الجلسة اللي اتنقل فيها لـ`main`**. آخر تحقق مسجّل من `measure.py` على ملف حقيقي موجود في `reports/`.
