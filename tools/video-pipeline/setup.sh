#!/usr/bin/env bash
# Set up the video pipeline: pinned ffmpeg-skill, edge-tts, faster-whisper.
# Nothing here needs a key, a subscription or an account.
set -euo pipefail

FFMPEG_SKILL_REPO="https://github.com/kajisho5/ffmpeg-skill.git"
FFMPEG_SKILL_COMMIT="69925be3fd4041630b760909738442b5b3cdc516"   # v1.1.x, MIT
HERE="$(cd "$(dirname "$0")" && pwd)"
VENDOR="$HERE/vendor"

echo "== checking ffmpeg"
for bin in ffmpeg ffprobe; do
  command -v "$bin" >/dev/null || { echo "missing $bin"; exit 1; }
done
ffmpeg -hide_banner -version | head -1
ffmpeg -hide_banner -filters 2>/dev/null | grep -q " ass " || echo "warning: this ffmpeg has no libass; captions will fail"
ffmpeg -hide_banner -filters 2>/dev/null | grep -q loudnorm || echo "warning: no loudnorm filter"

echo "== checking Arabic font"
fc-list 2>/dev/null | grep -qi "Noto Sans Arabic" \
  || echo "warning: Noto Sans Arabic is not installed; pass --font with a font you have"

echo "== fetching ffmpeg-skill at $FFMPEG_SKILL_COMMIT"
mkdir -p "$VENDOR"
if [ -d "$VENDOR/ffmpeg-skill/.git" ]; then
  git -C "$VENDOR/ffmpeg-skill" fetch --depth 1 origin "$FFMPEG_SKILL_COMMIT"
  git -C "$VENDOR/ffmpeg-skill" checkout -q "$FFMPEG_SKILL_COMMIT"
else
  git clone -q "$FFMPEG_SKILL_REPO" "$VENDOR/ffmpeg-skill"
  git -C "$VENDOR/ffmpeg-skill" checkout -q "$FFMPEG_SKILL_COMMIT"
fi
echo "   ffmpeg-skill at $(git -C "$VENDOR/ffmpeg-skill" rev-parse --short HEAD)"

echo "== python packages"
python3 -m pip install --quiet --upgrade edge-tts faster-whisper
python3 - <<'PY'
import edge_tts, faster_whisper
print("   edge-tts ok, faster-whisper ok")
PY

echo "== ready: python3 pipeline.py --text script.txt --out out/"
