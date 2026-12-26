#!/usr/bin/env bash
# End-to-end check on a real (broken) Arabic PDF. Run after setup.sh.
set -euo pipefail
cd "$(dirname "$0")"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

python3 make_broken_pdf.py "$TMP/broken_ar.pdf" >/dev/null
python3 ar_md.py "$TMP/broken_ar.pdf" "$TMP/out.md" >/dev/null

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
check "مقابل Pixel 9 سعر"
check "Arabic PDF order test"

# The raw conversion must still be reversed, or the test proves nothing.
MD="$HOME/.local/bin/markitdown"
[ -x "$MD" ] || MD="python3 -m markitdown"
"$MD" "$TMP/broken_ar.pdf" > "$TMP/raw.md" 2>/dev/null
if grep -qF "السلام عليكم ورحمة الله" "$TMP/raw.md"; then
  echo "FAIL  raw MarkItDown output was already in logical order - the test cannot detect a regression"
  fail=1
else
  echo "PASS  raw output is still reversed (the fix is doing the work)"
fi

# Known defect, documented in README: Arabic-Indic digits are reversed too
# (٢٠٢٦ -> ٦٢٠٢). Reported, not asserted, so a fix here is visible.
if grep -qF "التقرير في العام ٢٠٢٦ للنسبة ٧٥%" "$TMP/out.md"; then
  echo "PASS  Arabic-Indic digits and % survived"
else
  echo "KNOWN DEFECT (documented in README): Arabic-Indic digits / % are reversed"
fi

if [ "$fail" -ne 0 ]; then
  echo
  echo "test FAILED"
  exit 1
fi
echo
echo "test ok"
