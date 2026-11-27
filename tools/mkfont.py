#!/usr/bin/env python3
"""Pack the suite's own font (src/deadtest/font.txt: the dead test's, and
since 0.16 the cartridge's whole suite's) into the bytes ANTIC reads, in
Atari's internal order, 8 bytes a character, top row first, bit 7 the
leftmost pixel:

  python tools/mkfont.py src/deadtest/font.txt build/dtfont.bin [build/sfont.bin]

dtfont.bin: characters 0-63 (space to underscore, ATASCII $20-$5F), 512
bytes: the dead test's banks, the cartridge's bank 0 and its long memory
test. sfont.bin: all 128, 1K (a character font.txt doesn't have is blank):
the RAM copy the cartridge's system tests show (tape1/stage2.asm's
tomenu), which also needs the keyboard test's arrows and bar.

font.txt: '#' comment lines; '= c' (or '= space') starts a character by
its ATASCII $20-$5F, '= $XX' by its internal code (hex, 00-7F); then its 8
rows of 8 '.' or '#'. Characters 0-63 must all be there.
"""
import sys
from pathlib import Path


def code(name, ln, line):
    """The internal code a '= ' line names."""
    if name.startswith('$') and len(name) == 3:
        try:
            c = int(name[1:], 16)
        except ValueError:
            c = -1
        if 0 <= c < 0x80:
            return c
    elif name == 'space':
        return 0
    elif len(name) == 1 and 0x20 <= ord(name) < 0x60:
        return ord(name) - 0x20
    sys.exit(f'line {ln}: bad character {line!r}')


def pack(text):
    """font.txt as 1K: characters 0-127, the ones it doesn't have blank."""
    glyphs, cur = {}, None
    for ln, line in enumerate(text.splitlines(), 1):
        if line.startswith('#') and cur is None or not line.strip():
            continue
        if line.startswith('= '):
            c = code(line[2:], ln, line)
            if c in glyphs:
                sys.exit(f'line {ln}: repeated character {line!r}')
            glyphs[c] = cur = []
            continue
        if cur is None or len(line) != 8 or set(line) - set('.#'):
            sys.exit(f'line {ln}: want 8 of . or #: {line!r}')
        cur.append(int(line.replace('.', '0').replace('#', '1'), 2))
        if len(cur) == 8:
            cur = None
    out = bytearray()
    for c in range(128):
        g = glyphs.get(c)
        if g is None and c < 64:
            sys.exit(f'character {chr(0x20 + c)!r} (internal {c}) missing')
        if g is not None and len(g) != 8:
            sys.exit(f'character ${c:02X}: {len(g)} rows, not 8')
        out += bytes(g or bytes(8))
    return bytes(out)


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    font = pack(Path(sys.argv[1]).read_text(encoding='utf-8'))
    Path(sys.argv[2]).write_bytes(font[:0x200])
    if len(sys.argv) == 4:
        Path(sys.argv[3]).write_bytes(font)


if __name__ == '__main__':
    main()
