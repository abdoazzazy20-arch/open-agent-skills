#!/usr/bin/env python3
"""Measure a finished video file and print the numbers that go into a publish doc.

Reads only the final file, never the target. Every value is measured here:
duration, dimensions, frame rate, bitrate, codecs, size, integrated loudness,
true peak and loudness range.

Loudness is measured with ffmpeg's ebur128 filter, which implements EBU R128
on top of ITU-R BS.1770 — the same algorithm the platforms meter with.
`loudnorm` is a normaliser, not a meter: it is used in pipeline.py to hit the
target, and ebur128 is used here to report what the file actually is.

Usage:
  python3 measure.py video.mp4
  python3 measure.py video.mp4 --json
  python3 measure.py video.mp4 --md >> publish-doc.md
"""

import argparse
import json
import os
import re
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    p = run(["ffprobe", "-v", "error", "-print_format", "json",
             "-show_format", "-show_streams", path])
    if p.returncode != 0:
        sys.exit("ffprobe failed: %s" % p.stderr[-300:])
    return json.loads(p.stdout)


def loudness(path):
    """Integrated LUFS, true peak (dBFS) and LRA, from ebur128."""
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
             "-af", "ebur128=peak=true", "-f", "null", "-"])
    out = p.stderr
    summary = out[out.rfind("Summary:"):] if "Summary:" in out else out
    def grab(pattern):
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None
    return {
        "integrated_lufs": grab(r"I:\s*(-?\d+\.?\d*)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*(-?\d+\.?\d*)\s*LU"),
        "true_peak_dbfs": grab(r"Peak:\s*(-?\d+\.?\d*)\s*dBFS"),
    }


def measure(path):
    info = probe(path)
    fmt = info.get("format", {})
    v = next((s for s in info["streams"] if s.get("codec_type") == "video"), {})
    a = next((s for s in info["streams"] if s.get("codec_type") == "audio"), {})
    fps = v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/0"
    try:
        num, den = fps.split("/")
        fps_val = round(float(num) / float(den), 2) if float(den) else None
    except Exception:
        fps_val = None
    data = {
        "file": os.path.basename(path),
        "duration_s": round(float(fmt.get("duration", 0)), 2),
        "size_mb": round(int(fmt.get("size", 0)) / 1048576, 2),
        "bitrate_kbps": round(int(fmt.get("bit_rate", 0)) / 1000),
        "video_codec": v.get("codec_name"),
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": fps_val,
        "pix_fmt": v.get("pix_fmt"),
        "audio_codec": a.get("codec_name"),
        "sample_rate": a.get("sample_rate"),
        "channels": a.get("channels"),
    }
    data.update(loudness(path))
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--md", action="store_true")
    args = ap.parse_args()

    d = measure(args.file)

    if args.json:
        print(json.dumps(d, ensure_ascii=False, indent=2))
        return

    if args.md:
        print("| القياس | القيمة |")
        print("|---|---|")
        print("| الملف | %s |" % d["file"])
        print("| المدة | %.2f ثانية |" % d["duration_s"])
        print("| الأبعاد | %s×%s |" % (d["width"], d["height"]))
        print("| الفريمات | %s fps |" % d["fps"])
        print("| الفيديو | %s / %s |" % (d["video_codec"], d["pix_fmt"]))
        print("| الصوت | %s · %s Hz · %s قناة |" % (d["audio_codec"], d["sample_rate"], d["channels"]))
        print("| معدل البت | %s kbps |" % d["bitrate_kbps"])
        print("| الحجم | %.2f ميجا |" % d["size_mb"])
        print("| Loudness (BS.1770) | %s LUFS |" % d["integrated_lufs"])
        print("| True Peak | %s dBTP |" % d["true_peak_dbfs"])
        print("| Loudness Range | %s LU |" % d["lra_lu"])
        return

    for k, v in d.items():
        print("%-16s %s" % (k, v))


if __name__ == "__main__":
    main()
