#!/usr/bin/env python3
"""Build a test PDF that reproduces the broken-Arabic-PDF failure.

A broken Arabic PDF stores the line in visual order: the tokens are in reverse
and the Arabic letters inside each token are reversed. This script writes exactly
that, so `ar_md.py` can be tested against the real defect instead of a plan.

Usage:  python3 make_broken_pdf.py OUT.pdf
"""
import re
import sys

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"

LOGICAL = [
    "السلام عليكم ورحمة الله",
    "التقرير في العام ٢٠٢٦ للنسبة ٧٥%",
    "الرقم ١٢٣٤٥ في الجدول",
    "مقابل Pixel 9 سعر",
    "Social Media 2026 النمو ٧٥% في",
    "شيكارة MSH Supplies 25 كجم",
    # shapes taken from the real Sanad PDF (see README):
    "وإيه الإجباري للـNFSA وإيه الاختياري",   # latin abbreviation glued to an Arabic prefix
    "الجرعة بـ٢٤٥–٣٨٠ جنيه",                  # Arabic-Indic number between two dashes, glued prefix
    "مرجع (GDT) عالمي",                        # brackets stored mirrored: ")GDT("
    "العمود مش متســق",                        # kashida (tatweel) inside the word
    "غاز (تعبئة خاملة)(cid:15) في المستودع وكمان (cid:3) هنا",  # glyphs with no ToUnicode map
]

AR_LETTERS = re.compile(r"[\u0600-\u065F\u066A-\u06EF\u06FA-\u06FF]")
LATIN_RUN = re.compile(r"[A-Za-z0-9\u0660-\u0669\u06F0-\u06F9][A-Za-z0-9\u0660-\u0669\u06F0-\u06F9.%+/\-\u2013_@]*")
CID = re.compile(r"\(cid:\d+\)")
BRACKET_MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")


def reverse_core(core):
    runs, pos = [], 0
    for m in LATIN_RUN.finditer(core):
        if m.start() > pos:
            runs.append(("ar", core[pos:m.start()]))
        runs.append(("ltr", m.group(0)))
        pos = m.end()
    if pos < len(core):
        runs.append(("ar", core[pos:]))
    return "".join(p.translate(BRACKET_MIRROR) if k == "ltr" else p[::-1]
                   for k, p in reversed(runs))


def flip_token(t):
    if not AR_LETTERS.search(t):
        return t
    core, lead, trail = t, "", ""
    while core and core[0] in '.,:;!?)]}"\'':
        lead += core[0]; core = core[1:]
    while core and core[-1] in '.,:;!?([{"\'':
        trail = core[-1] + trail; core = core[:-1]
    return trail + reverse_core(core) + lead


def to_visual(logical):
    """What a broken PDF stores: the same run model applied once.

    The transform is its own inverse, so applying it to logical text gives the
    stored (visual) order, and applying it again gives the logical text back.
    Shapes it reproduces, all measured on the real Sanad PDF: token order
    reversed, Arabic letters reversed, latin/number runs kept whole (NFSA,
    245-380, 6-12), a latin run glued to an Arabic prefix stored first
    (NFSAـلل), and brackets stored mirrored ()GDT( )."""
    # A "(cid:NN)" artifact is not text: the extractor emits it verbatim, so the
    # stored line keeps it whole. Swap it for a latin sentinel while flipping.
    artifacts = []

    def hide(m):
        artifacts.append(m.group(0))
        return "CIDSENT%dX" % (len(artifacts) - 1)

    logical = CID.sub(hide, logical)
    units = []
    for tok in logical.split(" "):
        if AR_LETTERS.search(tok):
            units.append(("ar", [tok]))
        elif units and units[-1][0] == "ltr":
            units[-1][1].append(tok)
        else:
            units.append(("ltr", [tok]))
    out = []
    for kind, grp in reversed(units):
        if kind == "ltr":
            out.extend(t.translate(BRACKET_MIRROR) for t in grp)
        else:
            out.extend(flip_token(t) for t in grp)
    stored = " ".join(out)
    for i, a in enumerate(artifacts):
        stored = stored.replace("CIDSENT%dX" % i, a)
    return stored


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "broken_ar.pdf"
    pdfmetrics.registerFont(TTFont("Naskh", FONT))
    c = canvas.Canvas(out, pagesize=(595, 842))
    c.setFont("Naskh", 14)
    y = 780
    c.drawString(60, y, "Arabic PDF order test")
    y -= 30
    for line in LOGICAL:
        c.drawString(60, y, to_visual(line))
        y -= 24
    c.save()
    print("wrote", out)
    for line in LOGICAL:
        stored = to_visual(line)
        assert to_visual(stored) == line, f"transform is not its own inverse: {line!r}"
        print("logical:", line)
        print("stored :", stored)


if __name__ == "__main__":
    main()
