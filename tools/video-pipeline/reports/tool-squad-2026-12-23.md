# ريل الأدوات ٢٣ ديسمبر ٢٠٢٦ — فريق الأدوات (نتائج التجربة الفعلية)

المصدر: https://www.facebook.com/share/r/1EGMvEE6aP/ (صفحة "Sis AI"، ٧٦ ثانية). الأدوات مستخرجة من الفيديو نفسه (`/plugin list` جوه Claude)، ١٤ أداة. الكابشن بيذكر ٦ بس.

اختبار على ١ CPU / ٢ جيجا رام، بدون GPU، بدون مفاتيح مدفوعة. مدخل التجربة: ريل «السحابة» الحقيقي بتاعنا (٣١.٢ ثانية، 720×1280، h264+aac).

## شغالة (٥)

| الأداة | الريبو | الترخيص | الفريق | المخرج الفعلي | التفعيل |
|---|---|---|---|---|---|
| ffmpeg-skill | kajisho5/ffmpeg-skill | MIT | إنتاج فيديو + بوابة جودة | قص ٧ ثواني frame-accurate + تقرير ١٣ فحص منصّة (طلّع FAIL حقيقي: true peak ‑0.6 dBTP، WARN: 720×1280) | `scripts/check.py --platform reels/fb/ig/tiktok/yt-shorts` قبل كل نشر + `loudness.py --tp -1`؛ `cut.py --accurate/--segments` لقص الريلز |
| claude-video | bradautomates/claude-video | MIT | إنتاج فيديو + مراجعة كابشن | ٧ فريمات بالتايم كود من ريلنا | `skills/watch/scripts/watch.py --engine local` — مطابقة الكابشن بالفريمات وتحليل المراجع |
| youtube-agent-skill | Jakeschincariol/youtube-agent-skill | MIT | تسويق + تحليل عربي | سكور هوك ٢٦/١٠٠ على سكريبت «ليه السما زرقا» | `skills/yt-script/hookscore.py` قبل تسجيل أي سكربت (يحتاج معايرة عربي — متظبط على إنجليزي) |
| OpenMontage | OpenMontageInc/OpenMontage | AGPL‑3.0 (copyleft، تمام داخليًا) | إنتاج فيديو + تعلّم | pip install ٢٨ ثانية، ١٦٦ أداة في الـregistry، scene_detect: ٣ مشاهد في ١.٢ ثانية بتكلفة ٠ | خط مونتاج بديل/تجارب موشن (HyperFrames + Piper TTS أوفلاين) |
| herk-edit-kit | nateherkai/herk-edit-kit | MIT | إنتاج فيديو + تصميم | رندر 1920×1080، ٨ ثواني/٢٤٠ فريم في ٣٣ ثانية (`npx hyperframes render`) | كروت موشن/إنترو/هوك بدل الصور الثابتة — ٤٠٦ كارت جاهز |

مكسب جانبي: **faster-whisper** (MIT) — تفريغ عربي بتوقيتات على CPU (٣١ ثانية صوت في ٣٨ ثانية). موديل base ضعيف على المصري؛ استخدم small.

## مرفوضة (٦)

| الأداة | السبب |
|---|---|
| Remotion skills (remotion-dev) | مفيش LICENSE في الريبو خالص = كل الحقوق محفوظة؛ Remotion نفسه مجاني للأفراد فقط |
| Apify MCP | حساب Apify + APIFY_TOKEN؛ ٥ دولار كريدت مجاني وبعدها مدفوع |
| YouTube MCP (pratikgh0se) | YouTube Data API key + OAuth client + channel ID من Google Cloud بتاعه |
| Anything-NotebookLM | GETNOTE_API_KEY من خدمة تالتة مدفوعة |
| Instagram Agent Skill | Meta app + long-lived token + app review + لمس حساباته |
| Stickman Director | مكررة: نفس doorlessai/stickman-video-director (٤ ديسمبر) |

## الحكم النهائي على الـ٣ الباقيين (٢٤ ديسمبر)

### video-shotcraft — شغالة (٦)
Apache‑2.0 · 28.6k⭐. `npm install` في workbench (١٥٨ باكدج، ٩ ثواني) + Chrome Headless Shell (٩٢ ميجا، نزّل نفسه) + `npx remotion render src/remotion/index.ts demo-RowEmbed --concurrency=1 --scale=0.5` → **mp4 حقيقي 960×540، ٢.٣٣ ثانية، ٦٨ فريم، في ١١ ثانية على ١ كور**. الفريق: تصميم + إنتاج فيديو (١٥٠ كارت موشن جاهز).
**حدود حقيقية:** لازم `--concurrency=1` وإلا الـCLI يرفض (`Maximum for --concurrency is 1`)، ومسار «إعلان منتج» الكامل بيفلّم صفحات منتج حقيقية ومحتاج مشروع كامل + dev server؛ الكروت لوحدها هي اللي تتنفع من غير مشروع.

### claude-shorts — مرفوضة
MIT · 15⭐. بنيت whisper-cli بنفسي (٥٨ ثانية، cmake) لأن setup.sh بيحتاج sudo/apt وممنوع هنا. لكن الكود نفسه بيقفلها على ٤ جيجا:
1. الموديل الافتراضي `ggml-large-v3.bin` = ٣.١ جيجا أوزان، وتعليقهم بيقول «~3.5 GB model... OOM-killed on 8 GB».
2. اللغة **مثبتة `-l en`** في `scripts/transcribe.py:79` — محتوانا عربي، فهتفضل تفرّغ إنجليزي.
3. وضع كلمة-كلمة (`-ml 1`) على CPU ما خلّصش ٣١ ثانية صوت في ١٠٠ ثانية بموديل base.

### OpenMotion — مرفوضة
Apache‑2.0 · 20.7k⭐. مش أداة CLI: تطبيق سيرفر (`src/entrypoints/api.ts` + `worker:media` + `worker:render` + Drizzle DB + Vite studio) بـBYOK لموديلات الميديا، والريبو ~١ جيجا (الكلون الكامل ما خلصش في دقيقتين مرتين). على ٤ جيجا/١ كور ده منصّة كاملة تتركب وتدار، مش أداة تنضم لفريق.

## العدد النهائي: ٦ شغالة · ٨ مرفوضة · ٠ معلّقة (من ١٤)

## ملاحظة على شغلنا

الريل المنشور «السحابة»: true peak ‑0.6 dBTP فوق حد المنصات (‑1) ودقة 720×1280 أقل من 1080 → إعادة تصدير من الماستر بـ1080 مع `loudness.py --tp -1`.
