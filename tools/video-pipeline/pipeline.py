#!/usr/bin/env python3
"""Text -> Arabic voice-over -> burned captions -> 1080x1920 MP4.

Built on ffmpeg-skill (github.com/kajisho5/ffmpeg-skill, MIT) for everything
ffmpeg-related: loudness normalisation (scripts/loudness.py, two-pass EBU R128)
and caption burning (scripts/caption.py, libass, Arabic shaping, Noto Sans
Arabic). We add only what it does not do:

  1. edge-tts synthesis, one file per caption line
  2. caption timings taken from the synthesized audio itself, not from speech
     recognition, so the timing is exact
  3. joining the lines with a fixed gap

Speech recognition is used in `--srt-from` mode only, to time audio that
already exists. It is never used to check wording: on Egyptian Arabic
faster-whisper misread 2 of 5 words in a measured test.

Usage:
  python3 pipeline.py --text script.txt --out out/
  python3 pipeline.py --text script.txt --out out/ --voice ar-EG-SalmaNeural --bg 0x101418
  python3 pipeline.py --srt-from recording.mp3 --out out/     # timings only
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "vendor", "ffmpeg-skill", "scripts")
GAP = 0.18
MAX_CHARS = 26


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


def split_lines(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts = [p for p in re.split(r"(?<=[.!?؟،:])\s+", text) if p]
    lines, cur = [], ""
    for part in parts:
        if len(cur) + len(part) + 1 <= MAX_CHARS:
            cur = (cur + " " + part).strip()
            continue
        if cur:
            lines.append(cur)
        while len(part) > MAX_CHARS:
            cut = part.rfind(" ", 0, MAX_CHARS)
            cut = cut if cut > 10 else MAX_CHARS
            lines.append(part[:cut].strip())
            part = part[cut:].strip()
        cur = part
    if cur:
        lines.append(cur)
    return lines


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
            timeline.append((t, t + d, text))
            fh.write("file '%s'\n" % path)
            t += d
            if i != len(segments) - 1:
                fh.write("file '%s'\n" % silence)
                t += GAP
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listing,
         "-ar", "48000", "-ac", "1", dest])
    return timeline



def ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def write_ass(timeline, path, font, size):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,%s,%s,&H00FFFFFF,&H000000FF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,4,2,2,80,80,240,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (font, size)
    rows = []
    for start, end, text in timeline:
        rows.append("Dialogue: 0,%s,%s,Cap,,0,0,0,,%s" % (ass_time(start), ass_time(end), text))
    open(path, "w", encoding="utf-8").write(head + "\n".join(rows) + "\n")


def write_srt(timeline, path):
    with open(path, "w", encoding="utf-8") as fh:
        for i, (s, e, text) in enumerate(timeline, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (i, srt_time(s), srt_time(e), text))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text")
    ap.add_argument("--srt-from")
    ap.add_argument("--out", default="out")
    ap.add_argument("--voice", default="ar-EG-ShakirNeural")
    ap.add_argument("--bg", default="0x0E1116")
    ap.add_argument("--font", default="Noto Sans Arabic")
    ap.add_argument("--font-size", default="70")
    ap.add_argument("--platform", default="shorts")
    args = ap.parse_args()

    if not os.path.isdir(SKILL):
        sys.exit("run setup.sh first: ffmpeg-skill is not vendored")

    os.makedirs(args.out, exist_ok=True)

    if args.srt_from:
        srt = os.path.join(args.out, "captions.srt")
        run([sys.executable, os.path.join(SKILL, "caption.py"), args.srt_from,
             "--transcribe", "--language", "ar", "--write-srt", srt,
             "--json-brief"])
        print("srt written: %s" % srt)
        return

    if not args.text:
        ap.error("--text or --srt-from is required")

    with open(args.text, encoding="utf-8") as fh:
        lines = split_lines(fh.read())
    print("lines: %d" % len(lines))

    work = tempfile.mkdtemp(prefix="vp-")
    segments = []
    for i, line in enumerate(lines):
        seg = os.path.join(work, "seg%03d.mp3" % i)
        tts(line, args.voice, seg)
        segments.append((seg, line))

    raw = os.path.join(work, "raw.wav")
    timeline = join_audio(segments, work, raw)

    norm = os.path.join(work, "norm.wav")
    run([sys.executable, os.path.join(SKILL, "loudness.py"), raw,
         "-I", "-14", "--tp", "-1.5", "-o", norm])

    srt = os.path.join(args.out, "captions.srt")
    write_srt(timeline, srt)

    base = os.path.join(work, "base.mp4")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=%s:s=1080x1920:r=30" % args.bg,
         "-i", norm, "-shortest", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", base])

    ass = os.path.join(args.out, "captions.ass")
    write_ass(timeline, ass, args.font, args.font_size)

    out = os.path.join(args.out, "video.mp4")
    run([sys.executable, os.path.join(SKILL, "caption.py"), base,
         "--ass", ass, "-o", out, "--overwrite"])

    print("out: %s" % out)
    print("duration: %.2fs | size: %.2f MB" % (duration(out), os.path.getsize(out) / 1048576))


if __name__ == "__main__":
    main()
