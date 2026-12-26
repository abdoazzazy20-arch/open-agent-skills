#!/usr/bin/env python3
"""MarkItDown wrapper that repairs reversed Arabic from PDFs.

Usage: ar_md.py INPUT [OUTPUT]
"""
import re, sys, subprocess, os

AR = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')
LATIN_DIGIT = re.compile(r'^[A-Za-z0-9@._:/%+\-–—()\[\]{}<>#&*+=|\'"\\,;!?…]+$')

def fix_token(t):
    if not AR.search(t):
        return t                      # pure latin / digits / punctuation: keep order
    core = t
    lead = ''
    trail = ''
    while core and core[0] in '.,:;!?)]}"\'':
        lead += core[0]; core = core[1:]
    while core and core[-1] in '.,:;!?([{"\'':
        trail = core[-1] + trail; core = core[:-1]
    return lead + core[::-1] + trail

def fix_line(line):
    if not AR.search(line):
        return line
    toks = line.split(' ')
    toks = [fix_token(t) for t in toks]
    return ' '.join(reversed(toks))

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else None
    exe = os.path.expanduser('~/.local/bin/markitdown')
    raw = subprocess.run([exe, src], capture_output=True, text=True)
    if raw.returncode != 0:
        sys.stderr.write(raw.stderr); sys.exit(raw.returncode)
    out = []
    for line in raw.stdout.split('\n'):
        out.append(fix_line(line) if AR.search(line) else line)
    text = '\n'.join(out)
    if dst:
        open(dst, 'w', encoding='utf-8').write(text)
        print(f'{dst}  ({len(text)} chars)')
    else:
        print(text)

if __name__ == '__main__':
    main()
