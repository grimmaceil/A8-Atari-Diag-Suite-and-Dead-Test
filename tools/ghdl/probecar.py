#!/usr/bin/env python3
"""The cross-check's probe cartridge: an 8K diagnostic cartridge (entered
65 cycles after the reset on a 400/800, before any OS code) that makes the
cycles the diag cartridge's first 0.15 s doesn't, for
tools/ghdl/crosscheck.py --car:

    python tools/ghdl/probecar.py OUT.car

- a display list (at $A300, in the cartridge) with a blank line with a
  DLI, every mode 2 to F, an LMS on three lines, a DLI on a mode line, two
  lines with horizontal scrolling, and a jump to its start;
- player and missile DMA, one-line, from the cartridge ($A800-$AFFF);
- DMACTL $3E, and from each vertical blank the next of $3D (narrow), $3F
  (wide), $2E (two-line players), $3E;
- the NMIs: DLIs and the vertical blank's, through the OS's handler to
  routines here (VDSLST, VVBLKI); the DLI's reads VCOUNT;
- the main loop, a WSYNC halt a scan line: after each, VCOUNT read on
  cycle 107, 109, 110, 111 and 112 of a blank line (it steps at 111;
  ANTIC's cycles move the reads on other lines);
- in the vertical blank (VCOUNT 124 or more), WSYNC written on cycle 101
  to 105 of a line (104 is the first that waits a line more): a halt, a
  counted delay, the write. (The instruction after a WSYNC write has its
  first cycle before the halt, so a halt's end at 105 is its second.)
Every loop turn starts from a WSYNC halt, so the 6502 is back in step with
the scan line each line: a difference between two machines shows where it
is and doesn't carry on.
Screen and player data are the cartridge's own bytes.
"""
import struct
import sys
from pathlib import Path

ORG, DL, TABLE = 0xA000, 0xA300, 0xA2F0
WSYNC, VCOUNT, DMACTL = 0xD40A, 0xD40B, 0xD400


class Asm:
    """Bytes at ORG on, with labels and branches."""

    def __init__(self):
        self.out, self.labels, self.fix = bytearray(), {}, []

    def here(self):
        return ORG + len(self.out)

    def label(self, name):
        self.labels[name] = self.here()

    def b(self, *bs):
        self.out += bytes(bs)

    def absw(self, op, a):
        """An absolute instruction; a: an address or a label."""
        if isinstance(a, str):
            self.fix.append((len(self.out) + 1, a, 'abs'))
            a = 0
        self.b(op, a & 0xFF, a >> 8)

    def lobyte(self, name, hi=False):
        """LDA #< or #> of a label."""
        self.fix.append((len(self.out) + 1, name, 'hi' if hi else 'lo'))
        self.b(0xA9, 0)

    def branch(self, op, name):
        self.fix.append((len(self.out) + 1, name, 'rel'))
        self.b(op, 0)

    def done(self):
        for at, name, how in self.fix:
            a = self.labels[name]
            if how == 'abs':
                self.out[at:at + 2] = bytes([a & 0xFF, a >> 8])
            elif how == 'rel':
                d = a - (ORG + at + 1)
                assert -128 <= d < 128, name
                self.out[at] = d & 0xFF
            else:
                self.out[at] = a >> 8 if how == 'hi' else a & 0xFF
        return bytes(self.out)


def delay(a, n):
    """n cycles (n >= 2, not 3 short of a loop: NOPs, BIT $80s and a DEX/BNE loop that crosses no page)."""
    if n >= 12:
        k = (n - 2 - 2) // 5            # LDX #k (2), the loop 5k - 1
        k = max(1, min(k, 255))
        a.b(0xA2, k)
        at = a.here()
        a.b(0xCA, 0xD0, 0xFD)           # DEX, BNE
        assert at >> 8 == (at + 2) >> 8
        n -= 2 + 5 * k - 1
    while n:
        if n == 3 or n >= 5 and n % 2:
            a.b(0x24, 0x80)             # BIT $80: 3
            n -= 3
        else:
            a.b(0xEA)                   # NOP: 2
            n -= 2
        assert n == 0 or n >= 2


def rom():
    a = Asm()
    a.b(0x78, 0xD8, 0xA2, 0xFF, 0x9A)                   # SEI, CLD, LDX #$FF, TXS
    a.b(0xA9, 0x00, 0x85, 0x81, 0x85, 0x84)             # LDA #0, STA $81, STA $84
    for vec, name in ((0x0200, 'dli'), (0x0222, 'vbi')):   # VDSLST, VVBLKI
        a.lobyte(name)
        a.absw(0x8D, vec)
        a.lobyte(name, hi=True)
        a.absw(0x8D, vec + 1)
    for reg, v in ((0xD402, DL & 0xFF), (0xD403, DL >> 8), (0xD409, 0xE0), (0xD407, 0xA8),
                   (0xD404, 0x05), (0xD401, 0x02), (DMACTL, 0x3E), (0xD40E, 0xC0)):
        a.b(0xA9, v)
        a.absw(0x8D, reg)
    a.label('main')
    for pad in ((), (0xEA,), (0x24, 0x80), (0xEA, 0xEA), (0xEA, 0x24, 0x80)):   # VCOUNT on 107, 109-112
        a.absw(0x8D, WSYNC)
        a.b(*pad)
        a.absw(0xAD, VCOUNT)
        a.b(0x85, 0x80)                                 # STA $80
    a.b(0xE6, 0x81)                                     # INC $81
    a.absw(0xAD, VCOUNT)
    a.b(0xC9, 124)                                      # CMP #124
    a.branch(0x90, 'main')                              # BCC main: not the vertical blank
    for t in (101, 102, 103, 104, 105):                 # WSYNC written on cycle t of the next line
        a.absw(0x8D, WSYNC)
        delay(a, t - 2)
        a.absw(0x8D, WSYNC)
    a.absw(0x4C, 'main')
    a.label('dli')
    a.b(0x48)                                           # PHA
    a.absw(0xAD, VCOUNT)
    a.b(0x85, 0x85, 0x68, 0x40)                         # STA $85, PLA, RTI
    a.label('vbi')                                      # (the OS's handler pushed A, X, Y)
    a.b(0xE6, 0x84, 0xA5, 0x84, 0x29, 0x03, 0xAA)       # INC $84, LDA $84, AND #3, TAX
    a.b(0xBD, TABLE & 0xFF, TABLE >> 8)                 # LDA TABLE,X
    a.absw(0x8D, DMACTL)
    a.b(0x68, 0xA8, 0x68, 0xAA, 0x68, 0x40)             # PLA, TAY, PLA, TAX, PLA, RTI
    code = a.done()
    assert len(code) <= TABLE - ORG, len(code)
    img = bytearray((i * 37 + (i >> 8) * 11 + 5) & 0xFF for i in range(0x2000))   # the screens', players' bytes
    img[:len(code)] = code
    img[TABLE - ORG:TABLE - ORG + 4] = bytes([0x3E, 0x3D, 0x3F, 0x2E])
    dl = [0x70, 0x70, 0xF0,                             # blank lines, the third with a DLI
          0x42, 0x00, 0xB0, 0x82, 0x03, 0x04, 0x05, 0x06, 0x07,
          0x48, 0x00, 0xB1, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F,
          0x52, 0x00, 0xB2, 0x16, 0x1D, 0x8F,
          0x41, DL & 0xFF, DL >> 8]
    img[DL - ORG:DL - ORG + len(dl)] = bytes(dl)
    img[0x1FFC:0x2000] = bytes([0x00, 0x80, ORG & 0xFF, ORG >> 8])   # a diagnostic cartridge, entered at ORG
    return bytes(img)


def main():
    img = rom()
    Path(sys.argv[1]).write_bytes(b'CART' + struct.pack('>III', 1, sum(img) & 0xFFFFFFFF, 0) + img)


if __name__ == '__main__':
    main()
