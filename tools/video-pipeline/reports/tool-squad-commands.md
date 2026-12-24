# أوامر التركيب والتشغيل اللي اشتغلت فعلاً (٢٣–٢٤ ديسمبر ٢٠٢٦)

بيئة القياس: ١ CPU، ٢ جيجا رام، بدون GPU، بدون أي مفتاح مدفوع. Node v22.24.0، Python 3.10.12، ffmpeg + ffprobe موجودين، Chrome موجود.
مدخل كل التجارب: ريل «السحابة» الحقيقي (`ourwork.mp4`، ٣١.٢ ثانية، 720×1280، h264+aac، 1.6MB).

## ١) ffmpeg-skill — kajisho5/ffmpeg-skill (MIT)
```bash
git clone --depth 1 https://github.com/kajisho5/ffmpeg-skill.git
python3 scripts/probe.py INPUT.mp4 --json                       # وصف الملف
python3 scripts/cut.py INPUT.mp4 --segments "0-3,10-14" --accurate -o out.mp4 --json
python3 scripts/check.py out.mp4 --platform reels               # ١٣ فحص منصّة، exit 1 لو فيه FAIL
python3 scripts/check.py out.mp4 --platform facebook|instagram|tiktok|youtube-shorts
# إصلاح الصوت: loudness.py --tp -1
```
قياس: قص ٧ ثواني (جزئين، re-encode frame-accurate) في ٦.٥ ثانية. الفحص طلّع FAIL حقيقي على ريلنا: true peak ‑0.6 dBTP (الحد ‑1)، وWARN دقة 720×1280.
ملفات: `scripts/` فيها 41 أداة (cut, caption, loudness, color, crop, sync, multicam, batch…). فيه MCP server: `mcp/server.py`.

## ٢) claude-video — bradautomates/claude-video (MIT)
```bash
git clone --depth 1 https://github.com/bradautomates/claude-video.git
cd skills/watch/scripts
python3 watch.py INPUT.mp4 --engine local --no-whisper --detail efficient --out-dir OUT
# مع مفتاح Gemini مجاني (AI Studio): --engine gemini --question "…"
```
قياس: ٧ فريمات بالتايم كود (0,5,10,15,20,25,30ث) في أقل من ثانية، بدون مفتاح.
التفريغ النصي يحتاج محرك ASR (فاستر-ويسبر تحت) أو مفتاح Gemini.

## ٣) youtube-agent-skill — Jakeschincariol/youtube-agent-skill (MIT)
```bash
git clone --depth 1 https://github.com/Jakeschincariol/youtube-agent-skill.git
python3 skills/yt-script/hookscore.py hooks.txt      # أو --hook "سطر"
python3 skills/yt-edit/deadair.py subs.srt           # يحتاج srt/vtt/whisper json
```
قياس: سكربت «ليه السما زرقا» → 26/100 WEAK (SPECIFICITY 34 · ADDRESS 26 · STAKES 22 · CURIOSITY 24 · BREVITY 34). المقياس متظبط على إنجليزي؛ العربي محتاج معايرة.

## ٤) OpenMontage — OpenMontageInc/OpenMontage (AGPL‑3.0)
```bash
git clone --depth 1 https://github.com/OpenMontageInc/OpenMontage.git
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # ٢٨ ثانية، بدون npm
.venv/bin/python -c "from tools.tool_registry import registry; registry.discover(); print(len(registry.support_envelope()))"   # ١٦٦ أداة
.venv/bin/python -c "
from tools.tool_registry import registry
registry.discover()
print(registry._tools['scene_detect'].execute({'input_path':'IN.mp4','threshold':0.3}))"
```
قياس: scene_detect → ٣ مشاهد (0–4.77، 4.77–14.7، 14.7–31.2) في ١.٢٦ ثانية، تكلفة ٠.
الـTTS/الفيديو المدفوع كله «unavailable» بدون مفاتيح؛ المتاح محليًا: scene_detect, frame_sampler, audio_energy, audio_probe, visual_qa, video_analyzer.

## ٥) herk-edit-kit — nateherkai/herk-edit-kit (MIT)
```bash
git clone --depth 1 https://github.com/nateherkai/herk-edit-kit.git
npm install                       # ١٢٧ باكدج، ١٠ ثواني
npm run demo                      # ينشئ video-projects/demo
cd video-projects/demo
npx --yes hyperframes render --quality draft --output renders/demo.mp4
```
قياس: 1920×1080، ٨ ثواني، ٢٤٠ فريم، رندر في ٣٣.٢ ثانية على ١ كور. بدون مفتاح وبدون GPU.
عنده ٤٠٦ كارت موشن + مكتبة ستايلات + سكربتات (transcribe, preflight, validate-beats, new-video).

## ٦) video-shotcraft — Vincentwei1021/video-shotcraft (Apache‑2.0)
```bash
git clone --depth 1 https://github.com/Vincentwei1021/video-shotcraft.git
cd workbench && npm install        # ١٥٨ باكدج، ٩.٥ ثانية (+ Chrome Headless Shell ٩٢ ميجا أول رندر)
npx remotion compositions src/remotion/index.ts --concurrency=1        # يعرض ١٥٠ كارت
npx remotion render src/remotion/index.ts demo-RowEmbed out.mp4 --concurrency=1 --scale=0.5
```
قياس: 960×540، ٢.٣٣ ثانية، ٦٨ فريم، ١١ ثانية رندر. **لازم `--concurrency=1`** وإلا: `Error: Maximum for --concurrency is 1 (number of cores on this system)`.
المسار الكامل (إعلان منتج) بيفلّم صفحات منتج حقيقية ومحتاج مشروع + dev server.

## مكسب جانبي: faster-whisper (MIT) — تفريغ محلي بتوقيتات
```bash
python3 -m venv /tmp/wh && /tmp/wh/bin/pip install faster-whisper    # ١٦ ثانية
/tmp/wh/bin/python -c "
from faster_whisper import WhisperModel
m = WhisperModel('base', device='cpu', compute_type='int8')
for s in m.transcribe('IN.mp4', language='ar', word_timestamps=True)[0]:
    print(round(s.start,2), s.text)"
```
قياس: ٣١ ثانية صوت مصري في ٣٨ ثانية على CPU. **موديل base ضعيف على المصري** («خمسوميت الفكيل») — استخدم small.

## المرفوضة (أسباب قابلة للتحقق)
- **claude-shorts**: `scripts/transcribe.py:79` لغة مثبتة `-l en`؛ الموديل الافتراضي ggml-large-v3 (٣.١ جيجا أوزان، تعليقهم: ~3.5GB/OOM على ٨ جيجا)؛ `-ml 1` ما خلّصش ٣١ث صوت في ١٠٠ث؛ setup.sh محتاج sudo/apt.
- **OpenMotion**: سيرفر API + worker:media + worker:render + Drizzle DB + Vite studio + BYOK؛ ريبو ~١ جيجا (كلون كامل فشل مرتين).
- **Remotion skills (remotion-dev/claude-code-plugin)**: مفيش LICENSE في الريبو.
- **Apify MCP**: APIFY_TOKEN + حساب؛ ٥ دولار كريدت مجاني بعدها مدفوع.
- **YouTube MCP**: YouTube Data API key + OAuth client + channel ID من Google Cloud.
- **Anything-NotebookLM**: GETNOTE_API_KEY من خدمة مدفوعة.
- **Instagram Agent Skill**: Meta app + long-lived token + app review.
- **Stickman Director**: مكرر (doorlessai/stickman-video-director، ٤ ديسمبر).
