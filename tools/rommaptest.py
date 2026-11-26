#!/usr/bin/env python3
"""The ROM map cartridge (src/rommap/main.asm) in the simulator
(tools/sim.py), as carttest.py and deadtest.py check the others. Its own
file, so the dead test's suite stays as it is.

  python tools/rommaptest.py            every check
  python tools/rommaptest.py map-800    only these

Each check runs build/diag-rommap.car with the real OS ROM (carttest.run:
the same check format) and looks for the map's lines: a run of pages,
'$SSSS-$EEEE  <result>'. The first pass is drawn by ~5 s (NTSC); every
line is looked for up to T s, two passes or more. The 400/800's ROM board
(--sockets, --fight, --emptyread) is sim.py's model of the service
manual's Fig 4-10.

The 8 Mbit image (build/diag-rommap-8mbit.bin) holds the 8K in all 128
banks: map-8mbit-layout checks its bytes (every bank the .rom, bank 127's
header and vectors bank 0's), and map-old8m runs it as an older 8 Mbit
cartridge does, from bank 127 (build/scratch/rommap-old42.car, .car type
42, made before the checks run).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carttest   # noqa: E402

IMG = 'diag-rommap.car'
OLD42 = 'scratch/rommap-old42.car'
T = 12                  # s: two passes and more
MIKE = ['--sockets', 'D=E,E=FP,F=F', '--emptyread', 'addr']    # Mike's 800: the FP and
                                                                # $E000 chips swapped
# 20 pages ($E000-$F3FF) each all one value, 1 to 20: 23 runs, more than a
# screen's 16 rows
FILLS = [x for n in range(20)
         for x in ('--romfill', f'{0xE000 + n * 256:04X}-{0xE100 + n * 256:04X}:{n + 1:02X}')]

CHECKS = {
    # a normal 400/800 (48K): each chip in its own socket, named by its
    # socket and set; nothing at $C000-$CFFF (a floating bus: the address)
    'map-800': (IMG, ['--ram', '0xC000'],
                [(T, '$C000-$CFFF  THE ADDRESS'),
                 (T, '$D800-$DFFF  D800 CHIP REV A/B, ANY'),
                 (T, '$E000-$EFFF  E000 CHIP REV B NTSC'),
                 (T, '$F000-$FFFF  F000 CHIP REV B NTSC'),
                 (T, 'PASS 2')]),
    # the same on PAL (more reads a frame: the vertical blank is longer)
    'map-pal': (IMG, ['--ram', '0xC000', '--pal'],
                [(T, '$D800-$DFFF  D800 CHIP REV A/B, ANY'),
                 (T, '$E000-$EFFF  E000 CHIP REV B NTSC'),
                 (T, '$F000-$FFFF  F000 CHIP REV B NTSC')]),
    # an XL/XE: its one 16K chip at $C000 (no ROM-board model), named by its
    # screen name; the $D800 run starts $1800 into it
    'map-xl': (IMG, ['--xl'],
               [(T, '$C000-$CFFF  REV 2'), (T, '$D800-$FFFF  REV 2 +$1800')]),
    # Mike's 800 with one RAM board: no chip answers at $D800-$EFFF (the E
    # chip in socket D, the FP chip in socket E: their selects never
    # match), the F chip alone at $F000-$F7FF, the F and FP chips both at
    # $F800-$FFFF: the AND of their bytes, neither chip
    'map-mike': (IMG, ['--ram', '0x4000', *MIKE],
                 [(T, '$C000-$CFFF  THE ADDRESS'), (T, '$D800-$EFFF  THE ADDRESS'),
                  (T, '$F000-$F7FF  F000 CHIP REV B NTSC'), (T, '$F800-$FFFF  UNKNOWN'),
                  (T, '!$F000-$FFFF'), (T, '!$F800-$FFFF  F000')]),
    # the fight with bits that differ random per read
    'map-mike-flaky': (IMG, ['--ram', '0x4000', *MIKE, '--fight', 'flaky'],
                       [(T, '$F000-$F7FF  F000 CHIP REV B NTSC'),
                        (T, '$F800-$FFFF  BITS VARY 0-7')]),
    # Mike's 800 where no chip answering reads a random byte each time: the
    # bits that vary, every one
    'map-mike-noise': (IMG, ['--ram', '0x4000', '--sockets', 'D=E,E=FP,F=F', '--emptyread', 'noise'],
                       [(T, '$C000-$CFFF  THE ADDRESS'), (T, '$D800-$EFFF  BITS VARY 0-7')]),
    # an empty socket whose reads give $FF; 8K of RAM is enough
    'map-ff': (IMG, ['--ram', '0x2000', '--sockets', 'E=-', '--emptyread', 'ff'],
               [(T, '$E000-$EFFF  ALL $FF'), (T, '$F000-$FFFF  F000 CHIP REV B NTSC')]),
    # a byte changed at $E223: its page UNKNOWN; the chip's pages after it a
    # line of their own, from $300 into the chip
    'map-poke': (IMG, ['--rompoke', 'E223=00'],
                 [(T, '$E000-$E1FF  E000 CHIP REV B NTSC'), (T, '$E200-$E2FF  UNKNOWN'),
                  (T, '$E300-$EFFF  E000 CHIP REV B NTSC +$300')]),
    # A11 reads 0 at $E000-$EFFF: $E800-$EFFF reads the chip's first 2K
    # again, a break in its offsets: a line of its own
    'map-alias': (IMG, ['--romalias', 'E000-F000:11'],
                  [(T, '$E000-$E7FF  E000 CHIP REV B NTSC'),
                   (T, '$E800-$EFFF  E000 CHIP REV B NTSC'), (T, '!$E000-$EFFF')]),
    # more runs than rows: a second screen, SELECT (at 12 s) shows it
    'map-screens': (IMG, [*FILLS, '--con', 'SELECT:12'],
                    [(11, 'SCREEN 1 OF 2  SELECT=NEXT'), (11, '$E000-$E0FF  ALL $01'),
                     (11, '!$F400-$FFFF'),
                     (13, 18, 'SCREEN 2 OF 2'), (13, 18, '$EE00-$EEFF  ALL $0F'),
                     (13, 18, '$F400-$FFFF  F000 CHIP REV B NTSC +$400')]),
    # the 8 Mbit image as an older 8 Mbit MaxFlash starts it, in bank 127
    'map-old8m': (OLD42, ['--ram', '0xC000'],
                  [(T, '$D800-$DFFF  D800 CHIP REV A/B, ANY'),
                   (T, '$E000-$EFFF  E000 CHIP REV B NTSC'),
                   (T, '$F000-$FFFF  F000 CHIP REV B NTSC')]),
    # no RAM: it says what it needs (from ROM)
    'map-noram': (IMG, ['--ram', '0'],
                  [(3, 'NEEDS RAM AT $0000-$1FFF: ONE RAM BOARD')]),
}


# The screen every STEP s. The map reads with ANTIC's DMA off below its last
# row (a third of each frame, the simulator's screen then '(ANTIC DMA
# off)'): a step that is no whole number of frames, NTSC or PAL, so the
# looks don't all fall there.
STEP = 0.37


def layout():
    """map-8mbit-layout: every 8K bank of the 8 Mbit image is the .rom, so
    bank 127 (where an older 8 Mbit MaxFlash powers up) starts as bank 0
    does: the same header and vectors at $BFFA ($BFFC 0, $BFFD's diag bit,
    the init and run addresses in $A000-$BFFF). The misses, counted."""
    rom = (carttest.BUILD / 'diag-rommap.rom').read_bytes()
    raw = (carttest.BUILD / 'diag-rommap-8mbit.bin').read_bytes()
    banks = [raw[i:i + 0x2000] for i in range(0, len(raw), 0x2000)]
    bad = [] if len(raw) == 0x100000 else [f'{len(raw)} bytes, not 1 MB']
    bad += [f'bank {i} is not the .rom' for i, b in enumerate(banks) if b != rom]
    head = banks[127][0x1FFA:] if len(banks) == 128 else b''
    run, init = (struct.unpack('<H', head[k:k + 2])[0] for k in (0, 4)) if head else (0, 0)
    if head != banks[0][0x1FFA:] or head[2] != 0 or not head[3] & 0x80             or not 0xA000 <= init < 0xC000 or not 0xA000 <= run < 0xC000:
        bad.append(f'bank 127 $BFFA-$BFFF: {head.hex()}, bank 0: {banks[0][0x1FFA:].hex()}')
    print(f'map-8mbit-layout: {"PASS" if not bad else "FAIL"}')
    for m in bad[:10]:
        print(' ', m)
    return len(bad)


def old42():
    """build/scratch/rommap-old42.car: the 8 Mbit image as a .car of type 42
    (the simulator starts it in bank 127)."""
    raw = (carttest.BUILD / 'diag-rommap-8mbit.bin').read_bytes()
    (carttest.BUILD / 'scratch').mkdir(exist_ok=True)
    (carttest.BUILD / OLD42).write_bytes(b'CART' + struct.pack('>II', 42, sum(raw) & 0xFFFFFFFF)
                                         + bytes(4) + raw)


def main():
    names = sys.argv[1:]
    bad = layout() if not names or 'map-8mbit-layout' in names else 0
    names = [n for n in names if n != 'map-8mbit-layout']
    if names or not sys.argv[1:]:
        old42()
        bad += carttest.run(CHECKS, names, step=STEP)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
