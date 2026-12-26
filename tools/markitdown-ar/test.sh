#!/usr/bin/env bash
# End-to-end check on a real (broken) Arabic PDF, plus the file-type guard.
# Run after setup.sh; exits 1 on any regression.
set -euo pipefail
cd "$(dirname "$0")"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail=0
check() {   # check <file> <exact string>
  if grep -qF "$2" "$1"; then
    echo "PASS  $2"
  else
    echo "FAIL  expected: $2"
    fail=1
  fi
}

echo "== PDF: reversed Arabic must come back in logical order"
python3 make_broken_pdf.py "$TMP/broken_ar.pdf" >/dev/null
python3 ar_md.py "$TMP/broken_ar.pdf" "$TMP/out.md" >/dev/null

check "$TMP/out.md" "السلام عليكم ورحمة الله"
check "$TMP/out.md" "التقرير في العام ٢٠٢٦ للنسبة ٧٥%"
check "$TMP/out.md" "الرقم ١٢٣٤٥ في الجدول"
check "$TMP/out.md" "مقابل Pixel 9 سعر"
check "$TMP/out.md" "Social Media 2026 النمو ٧٥% في"
check "$TMP/out.md" "شيكارة MSH Supplies 25 كجم"
check "$TMP/out.md" "وإيه الإجباري للـNFSA وإيه الاختياري"
check "$TMP/out.md" "الجرعة بـ٢٤٥–٣٨٠ جنيه"
check "$TMP/out.md" "مرجع (GDT) عالمي"
check "$TMP/out.md" "العمود مش متســق"
check "$TMP/out.md" "غاز (تعبئة خاملة) في المستودع وكمان هنا"
if grep -q "(cid:" "$TMP/out.md"; then
  echo "FAIL  a (cid:NN) artifact survived into the output"
  fail=1
else
  echo "PASS  no (cid:NN) artifact in the output"
fi

echo
echo "== the raw conversion must still be reversed (or the test proves nothing)"
MD="$HOME/.local/bin/markitdown"
[ -x "$MD" ] || MD="python3 -m markitdown"
"$MD" "$TMP/broken_ar.pdf" > "$TMP/raw.md" 2>/dev/null
if grep -qF "السلام عليكم ورحمة الله" "$TMP/raw.md"; then
  echo "FAIL  raw MarkItDown output was already logical - the test cannot detect a regression"
  fail=1
else
  echo "PASS  raw output is still reversed"
fi

echo
echo "== DOCX guard: already-logical text must not be touched"
python3 - "$TMP/guarded.docx" <<'PY'
import sys
from docx import Document
d = Document()
d.add_paragraph("التقرير في العام ٢٠٢٦ للنسبة ٧٥%")
d.add_paragraph("الرقم ١٢٣٤٥ في الجدول")
d.save(sys.argv[1])
PY
python3 ar_md.py "$TMP/guarded.docx" "$TMP/guarded.md" >/dev/null 2>"$TMP/guard.err"
check "$TMP/guarded.md" "التقرير في العام ٢٠٢٦ للنسبة ٧٥%"
check "$TMP/guarded.md" "الرقم ١٢٣٤٥ في الجدول"
if grep -qi "skipped" "$TMP/guard.err"; then
  echo "PASS  warning printed for the skipped fix"
else
  echo "FAIL  no warning on stderr for a non-PDF input"
  fail=1
fi

echo
if [ "$fail" -ne 0 ]; then
  echo "test FAILED"
  exit 1
fi
echo "test ok"
