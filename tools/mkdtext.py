#!/usr/bin/env python3
"""The standalone dead test's screen lines (src/deadtest/text.txt) as MADS source:

  python tools/mkdtext.py src/deadtest/text.txt build/dtextstd.asm

For each line: 40 bytes of screen codes (dta d'...', padded with blanks)
and a display-list fragment, DT_<NAME>_<VARIANT> (or DT_<NAME> for the
variant '-'): $42 (mode 2, LMS) and the line's address. The kernel
points ANTIC at one fragment per row (frame.asm); ANTIC's display-list
counter only counts within 1K, so the fragments are aligned to 4 (a 3-byte
fragment never crosses a 1K boundary), and its memory-scan counter only
within 4K, so no line crosses a 4K boundary.
"""
import re
import sys
from pathlib import Path


def lines(text):
    """[(label, text)]"""
    out = []
    for ln, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        name, variant, *rest = line.split(None, 2)
        body = rest[0].rstrip() if rest else ''
        if len(body) > 40:
            sys.exit(f'line {ln}: {len(body)} columns, a line holds 40')
        if any(not 0x20 <= ord(c) < 0x60 and c not in ARROWS for c in body):
            sys.exit(f'line {ln}: only space to underscore (the font\'s 64 characters) and the arrows')
        out.append((f'DT_{name}' if variant == '-' else f'DT_{name}_{variant}', body))
    return out


ARROWS = '↑↓←→'      # the four characters after the font's 64 (screen codes $40-$43:
                     # main.asm puts them there)


def dta(body):
    """A line's text as MADS dta arguments: its characters, an arrow by its screen code."""
    parts = re.split(f'([{ARROWS}])', body)
    return ','.join(f'${0x40 + ARROWS.index(p):02X}' if p in ARROWS else "d'" + p.replace("'", "''") + "'"
                    for p in parts if p)


def asm(entries):
    src = ['; made by tools/mkdtext.py from src/deadtest/text.txt: do not edit']
    for label, body in entries:
        src += ['\t.if [*&$FFF]+40>$1000', '\t.align $1000', '\t.endif', f'{label}_L']
        if body:
            src.append('\tdta ' + dta(body))
        if len(body) < 40:
            src.append(f'\t:{40 - len(body)} dta 0')
    src.append('\t.align 4')
    for label, _ in entries:
        src += [f'{label}\tdta $42,a({label}_L)', '\tdta 0']
    return '\n'.join(src) + '\n'


if __name__ == '__main__':
    Path(sys.argv[2]).write_text(asm(lines(Path(sys.argv[1]).read_text(encoding='utf-8'))), encoding='latin-1')
