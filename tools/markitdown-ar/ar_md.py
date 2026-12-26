#!/usr/bin/env python3
"""MarkItDown + Arabic order fixer.

Converts a document to Markdown with MarkItDown, then repairs the Arabic that a
PDF hands back in visual order (reversed), which is the common failure mode of
Arabic PDFs: the words come out backwards and the sentence reads right to left
in the wrong direction.

What the fix does, per line:
  * reverses the order of the tokens,
  * reverses the letters of Arabic tokens only - Latin words and numbers inside
    a token keep their own order.

The fix runs on PDF input only. PPTX / DOCX / XLSX already come out in logical
order, and reversing them would corrupt good text.

Usage:
    python3 ar_md.py INPUT [-o OUT] [--fix auto|on|off] [--raw]

    --fix auto   fix Arabic order for .pdf input only (default)
    --fix on     always apply the fix (e.g. a PDF saved with another extension)
    --fix off    never apply it (plain MarkItDown output)
    --raw        skip MarkItDown: treat INPUT as plain text and only fix it
"""
import argparse
import os
import re
import sys

ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
# Arabic letters only: the Arabic-Indic digits (U+0660-0669) and the extended
# ones (U+06F0-06F9) are deliberately excluded, so a number inside a token is
# never reversed.
ARABIC_RUN = re.compile(r"[\u0600-\u065F\u066A-\u06EF\u06FA-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+")
# Harakat and tatweel sit on a letter; reversing a line keeps them attached to
# their own letter, so they travel with the run and are not treated separately.


def reverse_arabic_token(tok):
    """Reverse an Arabic token's letters, leaving Latin/number runs in order."""
    runs = []
    pos = 0
    for m in ARABIC_RUN.finditer(tok):
        if m.start() > pos:
            runs.append((False, tok[pos:m.start()]))
        runs.append((True, m.group(0)))
        pos = m.end()
    if pos < len(tok):
        runs.append((False, tok[pos:]))
    out = []
    for is_arabic, text in reversed(runs):
        out.append(text[::-1] if is_arabic else text)
    return "".join(out)


def fix_line(line):
    if not ARABIC.search(line):
        return line
    tokens = line.split(" ")
    fixed = []
    for tok in reversed(tokens):
        fixed.append(reverse_arabic_token(tok) if ARABIC.search(tok) else tok)
    return " ".join(fixed)


def fix_text(text):
    """Fix every line that carries Arabic; leave the rest byte-for-byte."""
    return "\n".join(fix_line(line) for line in text.split("\n"))


def convert(path):
    try:
        from markitdown import MarkItDown
    except ImportError:
        sys.exit("markitdown is not installed: run setup.sh (pip install 'markitdown[all]')")
    return MarkItDown().convert(path).text_content


def main():
    ap = argparse.ArgumentParser(description="MarkItDown + Arabic order fixer")
    ap.add_argument("input")
    ap.add_argument("-o", "--out", help="write here instead of stdout")
    ap.add_argument("--fix", default="auto", choices=["auto", "on", "off"])
    ap.add_argument("--raw", action="store_true",
                    help="treat the input as plain text and only apply the fix")
    a = ap.parse_args()

    if not os.path.exists(a.input):
        sys.exit("no such file: " + a.input)

    text = open(a.input, encoding="utf-8").read() if a.raw else convert(a.input)
    if a.fix == "on" or (a.fix == "auto" and a.input.lower().endswith(".pdf")):
        text = fix_text(text)

    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote %s (%d chars)" % (a.out, len(text)), file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
