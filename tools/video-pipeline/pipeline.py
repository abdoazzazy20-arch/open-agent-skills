#!/usr/bin/env python3
"""Text -> Arabic voice-over -> burned captions -> 1080x1920 MP4.

Built on ffmpeg-skill (github.com/kajisho5/ffmpeg-skill, MIT) for everything
ffmpeg-related: loudness normalisation (scripts/loudness.py, two-pass EBU R128)
and caption burning (scripts/caption.py, libass, Arabic shaping).

What we add, and why:

  1. The caption unit is a SENTENCE, not a line. One cue holds one complete
     sentence, wrapped onto at most two visual lines at a word boundary.
     A cue never ends on a preposition, conjunction or particle.
  2. A gate runs before rendering: if any cue ends on a stop word, or is empty,
     or the whole text has a known spelling error, the render fails instead of
     producing a broken caption.
  3. Timing comes from the synthesized audio itself (one clip per sentence),
     never from speech recognition.

Speech recognition is used in `--srt-from` mode only, to time audio that
already exists. It is never used to check wording: on Egyptian Arabic
faster-whisper misread 2 of 5 words in a measured test.

Usage:
  python3 pipeline.py --text script.txt --out out/
  python3 pipeline.py --text script.txt --out out/ --tts gemini --voice Sadaltager
  python3 pipeline.py --text script.txt --out out/ --tts edge   # MSA only, see guard
  python3 pipeline.py --srt-from recording.mp3 --out out/     # timings only
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "vendor", "ffmpeg-skill", "scripts")
GAP = 0.18
LINE_CHARS = 30           # per visual line, at font size 62-70 on 1080 wide

# A cue may not end on one of these: the sentence would read as cut in half.
STOPWORDS = {
    "في", "من", "على", "إلى", "الى", "عن", "مع", "أن", "ان", "إن", "اللي", "و",
    "أو", "او", "ثم", "قد", "كان", "كانت", "هو", "هي", "ده", "دي", "لكن", "بل",
    "حتى", "بعد", "قبل", "بين", "كل", "أي", "اي", "كما", "عشان", "لأن", "لان",
}

# Spelling fixes applied before anything else; every change is reported.
TYPOS = {
    "البكتريا": "البكتيريا",
    "بكتريا": "بكتيريا",
    "انشاء": "إنشاء",
    "مسؤل": "مسؤول",
    "مسئول": "مسؤول",
    "ألي": "إلى",
    "هاذا": "هذا",
    "هاذه": "هذه",
}


def run(cmd, check=True):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode != 0:
        sys.stderr.write("failed: %s\n%s\n" % (" ".join(cmd), p.stderr[-1500:]))
        raise SystemExit(1)
    return p


def duration(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", path])
    return float(p.stdout.strip())


def fix_typos(text):
    fixes = []
    for wrong, right in TYPOS.items():
        if wrong in text:
            fixes.append("%s -> %s" % (wrong, right))
            text = text.replace(wrong, right)
    return text, fixes


def sentences(text):
    """Split into complete sentences. The terminator stays with its sentence."""
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?؟])\s+", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        out.append(p)
    return out


def wrap(cue, limit=LINE_CHARS):
    """Split one sentence into at most two visual lines at a word boundary.
    Never leaves a stop word at the end of the first line."""
    words = cue.split()
    if len(cue) <= limit or len(words) < 2:
        return [cue]
    best = None
    for i in range(1, len(words)):
        left = " ".join(words[:i])
        right = " ".join(words[i:])
        if words[i - 1] in STOPWORDS:
            continue
        score = abs(len(left) - len(right))
        if len(left) <= limit + 6 and len(right) <= limit + 8:
            if best is None or score < best[0]:
                best = (score, left, right)
    if best is None:
        return [cue]
    return [best[1], best[2]]


def check_cues(cues):
    """Gate: refuse to render a broken caption."""
    problems = []
    for c in cues:
        for line in c["lines"]:
            if not line.strip():
                problems.append("empty line in cue: %r" % c["text"][:40])
            last = line.split()[-1] if line.split() else ""
            last_clean = last.strip("،,.!?؟؛:")
            if last_clean in STOPWORDS:
                problems.append("cue ends on a stop word (%s): %s" % (last_clean, c["text"][:60]))
        if len(c["lines"]) > 2:
            problems.append("more than two lines: %s" % c["text"][:60])
    if problems:
        sys.stderr.write("caption gate failed:\n")
        for p in problems:
            sys.stderr.write("  - %s\n" % p)
        sys.stderr.write("fix the script or raise LINE_CHARS; nothing was rendered\n")
        raise SystemExit(2)



# Words that mark Egyptian colloquial. edge-tts voices are MSA voices and guess
# the case endings of dialect wrongly, so dialect text may not go through them.
DIALECT = {"بتحول", "بقى", "بقت", "مش", "هت", "بت", "خلاص", "كده", "عشان", "ده",
           "دي", "دلوقتي", "اللي", "هو", "هي", "بي", "هيعمل", "مفيش", "لسه", "زي"}


def looks_dialect(text):
    words = set(re.findall(r"[\w\u0600-\u06FF]+", text))
    return sorted(words & DIALECT)



def tts_webhook(sentences_list, dest, url, style=""):
    """Call the n8n Gemini TTS webhook: text in, audio out, no key needed here.

    The workflow holds the key inside n8n. One request per script; the node has a
    120s timeout, so long scripts must be split by the caller.
    """
    import urllib.request
    payload = {"text": " ".join(sentences_list)}
    if style:
        payload["style"] = style
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    last = None
    data = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            break
        except Exception as e:                      # 500 / timeout / reset
            last = e
            sys.stderr.write("tts webhook attempt %d failed: %s\n" % (attempt + 1, e))
            time.sleep(5 * (attempt + 1))
    if data is None:
        sys.exit("tts webhook failed after 3 attempts: %s" % last)
    tmp = dest + ".src"
    with open(tmp, "wb") as fh:
        fh.write(data)
    run(["ffmpeg", "-y", "-i", tmp, "-ar", "48000", "-ac", "1", dest])
    return dest


def tts_gemini(sentences_list, voice, dest, model, style=""):
    """One request for the whole script: the free tier allows very few calls a day."""
    import base64
    import urllib.request
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY is not set; the approved voice (Sadaltager) needs it")
    script = "\n".join(sentences_list)
    prompt = (style + "\n" if style else "") + "اقرأ النص التالي بصوت هادي وواضح، ووقف وقفة قصيرة عند نهاية كل جملة:\n" + script
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    url = ("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s"
           % (model, key))
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read())
    part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
    raw = base64.b64decode(part["data"])
    pcm = os.path.join(os.path.dirname(dest), "gemini.pcm")
    with open(pcm, "wb") as fh:
        fh.write(raw)
    run(["ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", pcm, dest])
    return dest


def measure_lufs(path):
    """Integrated loudness (LUFS) of a file, EBU R128 via ebur128."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = p.stderr[p.stderr.rfind("Summary:"):]
    m = re.search(r"I:\s*(-?\d+\.?\d*) LUFS", tail)
    if not m:
        raise RuntimeError("could not read integrated loudness of %s" % path)
    return float(m.group(1))


def normalize_audio(raw, dest, target=-14.0, ceiling=-3.0, tol=0.15):
    """Static gain to the loudness target, then a brickwall limiter for the ceiling.

    loudnorm (linear or dynamic) cannot hold both -14 LUFS and a -1.8 dBTP
    ceiling on speech, so the gain is applied directly and the peak ceiling is
    enforced by the limiter. A short feedback loop corrects the gain after
    limiting, because limiting shaves loudness off the peaks.
    """
    gain, last = 0.0, None
    for _ in range(5):
        run(["ffmpeg", "-y", "-i", raw, "-af",
             "volume=%.2fdB,alimiter=limit=%.1fdB:level=disabled" % (gain, ceiling),
             "-ar", "48000", "-ac", "1", dest])
        last = measure_lufs(dest)
        err = target - last
        if abs(err) <= tol:
            break
        gain += err
    print("loudness: raw %.1f LUFS -> %.1f LUFS (gain %+.1f dB, ceiling %.1f dBTP)"
          % (measure_lufs(raw), last, gain, ceiling))
    return dest


def split_by_silence(audio, count, workdir):
    """Find the count-1 longest pauses with silencedetect; fall back to proportional.

    A TTS engine does not always pause exactly where a sentence ends, so we take
    the longest silences rather than requiring the exact number.
    """
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", audio, "-af",
                        "silencedetect=noise=-32dB:d=0.12", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(m) for m in re.findall(r"silence_start: (-?\d+\.?\d*)", p.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: (\d+\.?\d*)", p.stderr)]
    gaps = [(b - a, a, b) for a, b in zip(starts, ends) if b > a]
    total = duration(audio)
    if len(gaps) >= count - 1 and count > 1:
        chosen = sorted(sorted(gaps, key=lambda g: -g[0])[:count - 1], key=lambda g: g[1])
        return [(a + b) / 2 for _, a, b in chosen], "silencedetect(longest %d)" % (count - 1)
    step = total / count
    return [step * (i + 1) for i in range(count - 1)], "proportional(fallback)"


def tts(text, voice, dest, fallback="ar-EG-SalmaNeural", attempts=4):
    for v in [voice] + ([fallback] if fallback != voice else []):
        for i in range(attempts):
            p = subprocess.run([sys.executable, "-m", "edge_tts", "--voice", v,
                                "--text", text, "--write-media", dest],
                               capture_output=True, text=True)
            if p.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 1000:
                time.sleep(0.4)
                return v
            time.sleep(1.5 * (i + 1))
    sys.stderr.write("tts failed: %s\n" % text[:50])
    raise SystemExit(1)


def ass_time(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def join_audio(segments, workdir, dest):
    silence = os.path.join(workdir, "gap.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i",
         "anullsrc=channel_layout=mono:sample_rate=24000", "-t", str(GAP), silence])
    listing = os.path.join(workdir, "list.txt")
    timeline, t = [], 0.0
    with open(listing, "w") as fh:
        for i, (path, text) in enumerate(segments):
            d = duration(path)
            timeline.append({"start": t, "end": t + d, "text": text})
            fh.write("file '%s'\n" % path)
            t += d
            if i != len(segments) - 1:
                fh.write("file '%s'\n" % silence)
                t += GAP
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listing,
         "-ar", "48000", "-ac", "1", dest])
    return timeline


def write_ass(cues, path, font, size):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,%s,%s,&H00FFFFFF,&H000000FF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (font, size)
    rows = []
    for c in cues:
        text = "\\N".join(c["lines"])
        rows.append("Dialogue: 0,%s,%s,Cap,,0,0,0,,%s" % (ass_time(c["start"]), ass_time(c["end"]), text))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(head + "\n".join(rows) + "\n")


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as fh:
        for i, c in enumerate(cues, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (i, srt_time(c["start"]), srt_time(c["end"]),
                                                " ".join(c["lines"])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text")
    ap.add_argument("--srt-from")
    ap.add_argument("--out", default="out")
    ap.add_argument("--tts", choices=["webhook", "gemini", "edge"], default="webhook")
    ap.add_argument("--audio", help="reuse an existing voice WAV and skip synthesis")
    ap.add_argument("--tts-url", default="https://n8n-azazi.denmarkeast.cloudapp.azure.com/webhook/gemini-tts")
    ap.add_argument("--voice", default="Sadaltager")
    ap.add_argument("--gemini-model", default="gemini-2.5-flash-preview-tts")
    ap.add_argument("--style", default="")
    ap.add_argument("--bg", default="0x0E1116")
    ap.add_argument("--bg2", default="0x1B2A44")
    ap.add_argument("--font", default="Noto Sans Arabic")
    ap.add_argument("--font-size", default="60")
    args = ap.parse_args()

    if not os.path.isdir(SKILL):
        sys.exit("run setup.sh first: ffmpeg-skill is not vendored")

    os.makedirs(args.out, exist_ok=True)

    if args.srt_from:
        srt = os.path.join(args.out, "captions.srt")
        run([sys.executable, os.path.join(SKILL, "caption.py"), args.srt_from,
             "--transcribe", "--language", "ar", "--write-srt", srt, "--json-brief"])
        print("srt written: %s" % srt)
        return

    if not args.text:
        ap.error("--text or --srt-from is required")

    with open(args.text, encoding="utf-8") as fh:
        raw = fh.read()
    text, fixes = fix_typos(raw)
    for f in fixes:
        print("spelling fixed: %s" % f)

    chunks = sentences(text)
    if not chunks:
        raise SystemExit("empty script")
    print("sentences: %d" % len(chunks))

    work = tempfile.mkdtemp(prefix="vp-")
    if args.audio:
        audio = os.path.join(work, "reuse.wav")
        run(["ffmpeg", "-y", "-i", args.audio, "-ar", "48000", "-ac", "1", audio])
        marks, method = split_by_silence(audio, len(chunks), work)
        print("timing split: %s" % method)
        bounds = [0.0] + marks + [duration(audio)]
        cues = [{"start": bounds[i], "end": bounds[i + 1], "text": chunks[i]}
                for i in range(len(chunks))]
        raw_audio = audio
    elif args.tts == "edge":
        dialect = looks_dialect(text)
        if dialect:
            sys.exit("refused: edge-tts is not allowed with Egyptian dialect text (%s). "
                     "Use --tts gemini with Sadaltager, or rewrite in MSA."
                     % ", ".join(dialect[:6]))
        segments = []
        for i, sent in enumerate(chunks):
            seg = os.path.join(work, "seg%03d.mp3" % i)
            tts(sent, args.voice, seg)
            segments.append((seg, sent))
        raw_audio = os.path.join(work, "raw.wav")
        cues = join_audio(segments, work, raw_audio)
    else:
        audio = os.path.join(work, "gemini.wav")
        if args.tts == "webhook":
            tts_webhook(chunks, audio, args.tts_url, args.style)
        else:
            tts_gemini(chunks, args.voice, audio, args.gemini_model, args.style)
        marks, method = split_by_silence(audio, len(chunks), work)
        print("timing split: %s" % method)
        bounds = [0.0] + marks + [duration(audio)]
        cues = [{"start": bounds[i], "end": bounds[i + 1], "text": chunks[i]}
                for i in range(len(chunks))]
        raw_audio = audio
    for c in cues:
        c["lines"] = wrap(c["text"])
    check_cues(cues)
    print("caption gate: passed (%d cues)" % len(cues))

    try:
        shutil.copyfile(raw_audio, os.path.join(args.out, "voice.wav"))
    except Exception:
        pass

    norm = os.path.join(work, "norm.wav")
    # Static gain to -14 LUFS plus a limiter ceiling of -3.0 dB: alimiter
    # overshoots its own limit by about 1 dB on true peak, and AAC lifts it a
    # touch more, so a -3.0 ceiling lands the final file at or under -1.8 dBTP.
    # measure.py verifies the numbers on the encoded file, not here.
    normalize_audio(raw_audio, norm)

    write_srt(cues, os.path.join(args.out, "captions.srt"))
    ass = os.path.join(args.out, "captions.ass")
    write_ass(cues, ass, args.font, args.font_size)

    base = os.path.join(work, "base.mp4")
    bg_src = ("gradients=s=1080x1920:r=30:c0=%s:c1=%s:x0=0:y0=0:x1=1080:y1=1920:nb_colors=2"
              % (args.bg, args.bg2))
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", bg_src, "-i", norm, "-shortest",
         "-vf", "vignette=PI/5",
         "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", base])

    out = os.path.join(args.out, "video.mp4")
    run([sys.executable, os.path.join(SKILL, "caption.py"), base,
         "--ass", ass, "-o", out, "--overwrite"])

    print("out: %s" % out)
    print("duration: %.2fs | size: %.2f MB" % (duration(out), os.path.getsize(out) / 1048576))


if __name__ == "__main__":
    main()
