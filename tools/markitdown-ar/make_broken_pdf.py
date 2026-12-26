#!/usr/bin/env python3
"""Build a test PDF that reproduces the broken-Arabic-PDF failure.

A broken Arabic PDF stores the line in visual order: the tokens are in reverse
and the Arabic letters inside each token are reversed. This script writes exactly
that, so `ar_md.py` can be tested against the real defect instead of a plan.

Usage:  python3 make_broken_pdf.py OUT.pdf
"""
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
]


def to_visual(logical):
    """What a broken PDF stores: token order reversed, Arabic letters reversed.

    A run of consecutive latin tokens (MSH Supplies, GDT 1,732) stays one unit
    in its own order, exactly as Writer stored it in the real Sanad PDF.
    """
    import re
    arabic = re.compile(r"[\u0600-\u065F\u066A-\u06EF\u06FA-\u06FF]")
    units = []
    for tok in logical.split(" "):
        if arabic.search(tok):
            units.append(("ar", [tok]))
        elif units and units[-1][0] == "ltr":
            units[-1][1].append(tok)
        else:
            units.append(("ltr", [tok]))
    out = []
    for kind, grp in reversed(units):
        if kind == "ltr":
            out.extend(grp)
        else:
            for tok in grp:
                out.append("".join(
                    m.group(0)[::-1] if arabic.search(m.group(0)) else m.group(0)
                    for m in re.finditer(
                        r"[\u0600-\u065F\u066A-\u06EF\u06FA-\u06FF]+|[^\u0600-\u065F\u066A-\u06EF\u06FA-\u06FF]+",
                        tok)))
    return " ".join(out)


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
        print("logical:", line)
        print("stored :", to_visual(line))


if __name__ == "__main__":
    main()
