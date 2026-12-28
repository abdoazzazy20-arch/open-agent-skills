#!/usr/bin/env python3
"""MarkItDown wrapper that repairs reversed Arabic from PDFs.

Usage: ar_md.py INPUT [OUTPUT] [--force-fix]

The Arabic order fix runs on .pdf input only: DOCX / PPTX / XLSX already come
out in logical order, so reversing them would corrupt good text. --force-fix
applies it anyway, with a warning.
"""
import re, sys, subprocess, os

AR = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')
# Letters only: a token that carries no Arabic LETTER (just digits, %, a number)
# is already in reading order and must pass through untouched.
AR_LETTERS = re.compile(r'[\u0600-\u065F\u066A-\u06EF\u06FA-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')
# Arabic-Indic digits (U+0660-0669) and extended ones (U+06F0-06F9) are written
# left-to-right in the file, so they must NOT be reversed: 2026 was coming out
# as 6202 and 75% as %57. They travel as one block, in their own order.
AR_DIGITS = re.compile(r'[\u0660-\u0669\u06F0-\u06F9]+')
# A left-to-right run: latin letters and digits, plus the separators that live
# inside a number or an identifier (245-380, 2.7-4.4, 13/8/2026, E966, WPC/D90).
# Inside a stored LTR run the bracket glyphs are mirrored: ")GDT(" is "(GDT)".
BRACKET_MIRROR = str.maketrans('()[]{}<>«»', ')(][}{><»«')
LATIN_RUN = re.compile(r'[A-Za-z0-9\u0660-\u0669\u06F0-\u06F9][A-Za-z0-9\u0660-\u0669\u06F0-\u06F9.%+/\-\u2013_@]*')
LATIN_DIGIT = re.compile(r'^[A-Za-z0-9@._:/%+\-–—()\[\]{}<>#&*+=|\'"\\,;!?…]+$')

SKIP_FIX = ('.docx', '.pptx', '.xlsx')

# A glyph the PDF font gives no Unicode mapping for comes out as "(cid:15)".
# That is not text and not an order problem: drop it before any order fix and
# say how many were dropped.
CID = re.compile(r'\(cid:\d+\)')


def reverse_core(core):
    """Reverse a token by runs: Arabic runs reverse char by char, Latin/number
    runs (245-380, 6-12, E966, NFSA, 2026) keep their own order."""
    runs = []
    pos = 0
    for m in LATIN_RUN.finditer(core):
        if m.start() > pos:
            runs.append(('ar', core[pos:m.start()]))
        runs.append(('ltr', m.group(0)))
        pos = m.end()
    if pos < len(core):
        runs.append(('ar', core[pos:]))
    out = []
    for kind, part in reversed(runs):
        out.append(part.translate(BRACKET_MIRROR) if kind == 'ltr' else part[::-1])
    return ''.join(out)


def fix_token(t):
    if not AR_LETTERS.search(t):
        return t                      # pure latin / digits / punctuation: keep order
    core = t
    lead = ''
    trail = ''
    while core and core[0] in '.,:;!?)]}"\'':
        lead += core[0]; core = core[1:]
    while core and core[-1] in '.,:;!?([{"\'':
        trail = core[-1] + trail; core = core[:-1]
    # The stored token is in visual order, so leading punctuation is really the
    # trailing punctuation of the logical token and vice versa: mirror them.
    return trail + reverse_core(core) + lead


def fix_line(line):
    if not AR_LETTERS.search(line):
        return line
    # Units: a run of consecutive latin/number tokens stays one unit in its own
    # order (MSH Supplies, GDT 1,732); every Arabic token is its own unit.
    units = []
    for t in line.split(' '):
        if AR_LETTERS.search(t):
            units.append(('ar', [t]))
        elif units and units[-1][0] == 'ltr':
            units[-1][1].append(t)
        else:
            units.append(('ltr', [t]))
    out = []
    for kind, grp in reversed(units):
        if kind == 'ltr':
            out.extend(t.translate(BRACKET_MIRROR) for t in grp)
        else:
            out.extend(fix_token(t) for t in grp)
    return ' '.join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    force = '--force-fix' in sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(1)
    src = args[0]
    dst = args[1] if len(args) > 1 else None

    ext = os.path.splitext(src)[1].lower()
    do_fix = ext == '.pdf' or force
    if ext in SKIP_FIX and not force:
        sys.stderr.write(
            "warning: %s already converts in logical order; the Arabic order fix is "
            "skipped (use --force-fix only if you know the text is reversed)\n" % ext)
    elif ext in SKIP_FIX and force:
        sys.stderr.write(
            "warning: forcing the Arabic order fix on %s - this will reverse text that "
            "is already correct\n" % ext)

    exe = os.path.expanduser('~/.local/bin/markitdown')
    raw = subprocess.run([exe, src], capture_output=True, text=True)
    if raw.returncode != 0:
        sys.stderr.write(raw.stderr); sys.exit(raw.returncode)
    text = raw.stdout
    cids = len(CID.findall(text))
    if cids:
        kept = []
        for line in text.split('\n'):
            if CID.search(line):
                line = re.sub(r'[ \t]{2,}', ' ', CID.sub('', line))
            kept.append(line)
        text = '\n'.join(kept)
        sys.stderr.write('cid: removed %d artifact(s) - glyphs with no ToUnicode map\n' % cids)

    out = []
    for line in text.split('\n'):
        out.append(fix_line(line) if (do_fix and AR.search(line)) else line)
    text = '\n'.join(out)
    if dst:
        open(dst, 'w', encoding='utf-8').write(text)
        print(f'{dst}  ({len(text)} chars)')
    else:
        print(text)

if __name__ == '__main__':
    main()
