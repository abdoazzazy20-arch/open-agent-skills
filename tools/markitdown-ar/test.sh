#!/usr/bin/env bash
# End-to-end check: build a broken Arabic PDF, convert it, and require the
# logical order back. Run after setup.sh; exits 1 on any mismatch.
set -euo pipefail
cd "$(dirname "$0")"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

python3 make_broken_pdf.py "$TMP/broken_ar.pdf" >/dev/null
python3 ar_md.py "$TMP/broken_ar.pdf" -o "$TMP/out.md"

fail=0
check() {
  if grep -qF "$1" "$TMP/out.md"; then
    echo "PASS  $1"
  else
    echo "FAIL  expected: $1"
    fail=1
  fi
}

check "السلام عليكم ورحمة الله"
check "التقرير في العام ٢٠٢٦ للنسبة ٧٥%"
check "مقابل Pixel 9 سعر"

# The Latin line must survive untouched.
check "Arabic PDF order test"

# And the raw conversion must still be broken, or the test proves nothing.
python3 ar_md.py "$TMP/broken_ar.pdf" --fix off -o "$TMP/raw.md"
if grep -qF "السلام عليكم ورحمة الله" "$TMP/raw.md"; then
  echo "FAIL  raw MarkItDown output was already fixed - the test cannot detect a regression"
  fail=1
else
  echo "PASS  raw output is still reversed (the fix is doing the work)"
fi

if [ "$fail" -ne 0 ]; then
  echo
  echo "test FAILED"
  exit 1
fi
echo
echo "test ok"
