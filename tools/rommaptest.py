#!/usr/bin/env python3
"""The ROM map cartridge (src/rommap/main.asm) in the simulator
(tools/sim.py), as carttest.py and deadtest.py check the others. Its own
file, so the dead test's suite stays as it is.

  python tools/rommaptest.py            every check
  python tools/rommaptest.py map-800    only these
  python tools/rommaptest.py --jobs N   N checks at once (suitepool.py;
                                        without it, one per core)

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
import suitepool   # noqa: E402

IMG = 'diag-rommap.car'
OLD42 = 'scratch/rommap-old42.car'
T = 12                  # s: two passes and more
# a real 400/800 (as Mike's 800 reads, 2026-11-26): no chip answering and
# two chips at once both read data that varies in every bit. sim.py's own
# defaults (--emptyread addr, --fight and) are the dead test's checks'.
REAL = ['--emptyread', 'noise', '--fight', 'flaky']
# Mike's 800 with one RAM board, as he read it with this cartridge, step by
# step: the chip in the math socket (D) and in the two OS sockets (E, F)
STEP0 = ['--ram', '0x4000', '--sockets', 'D=E,E=FP,F=F']   # the math and $E000 chips swapped
STEP1 = ['--ram', '0x4000', '--sockets', 'D=E,E=-,F=F']    # the math chip out
STEP2 = ['--ram', '0x4000', '--sockets', 'D=-,E=E,F=F']    # the $E000 chip home, D empty
STEP3 = ['--ram', '0x4000', '--sockets', 'D=FP,E=E,F=F']   # all home


def ln(pages, result):
    """A map line, whole: from the row's start to its end (no '+$300' nor
    anything else after it)."""
    return f'|{pages}  {result}\n'


E_CHIP, F_CHIP, VARY = 'E000 CHIP REV B NTSC', 'F000 CHIP REV B NTSC', 'BITS VARY 0-7'
# 20 pages ($E000-$F3FF) each all one value, 1 to 20: 23 runs, more than a
# screen's 16 rows
FILLS = [x for n in range(20)
         for x in ('--romfill', f'{0xE000 + n * 256:04X}-{0xE100 + n * 256:04X}:{n + 1:02X}')]

CHECKS = {
    # the build number (the build-number plan's Task 1): row 0 ends with
    # the version, build.py's VERSION (v0.16.N)
    'rommap-title-ver': (IMG, ['--ram', '0xC000'], [(2, carttest.titlerow('#rom#map'))]),
    # a normal 400/800 (48K): each chip in its own socket, named by its
    # socket and set. The math socket is selected at $C000-$DFFF and its
    # chip answers only at $D800-$DFFF: $C000-$CFFF reads as an empty
    # socket does, on a real 400/800 every bit varying
    'map-800': (IMG, ['--ram', '0xC000', *REAL],
                [(T, ln('$C000-$CFFF', VARY)),
                 (T, ln('$D800-$DFFF', 'D800 CHIP REV A/B, ANY')),
                 (T, ln('$E000-$EFFF', E_CHIP)),
                 (T, ln('$F000-$FFFF', F_CHIP)),
                 (T, 'PASS 2')]),
    # the same with the simulator's defaults (no real machine: an empty
    # read gives the address's high byte)
    'map-800-addr': (IMG, ['--ram', '0xC000'],
                     [(T, ln('$C000-$CFFF', 'THE ADDRESS')),
                      (T, ln('$D800-$DFFF', 'D800 CHIP REV A/B, ANY'))]),
    # the same on PAL (more reads a frame: the vertical blank is longer)
    'map-pal': (IMG, ['--ram', '0xC000', '--pal'],
                [(T, '$D800-$DFFF  D800 CHIP REV A/B, ANY'),
                 (T, '$E000-$EFFF  E000 CHIP REV B NTSC'),
                 (T, '$F000-$FFFF  F000 CHIP REV B NTSC')]),
    # an XL/XE: its one 16K chip at $C000 (no ROM-board model), named by its
    # screen name; the $D800 run starts $1800 into it
    'map-xl': (IMG, ['--xl'],
               [(T, '$C000-$CFFF  REV 2'), (T, '$D800-$FFFF  REV 2 +$1800')]),
    # a 130XE (its extended RAM full of random bytes, as at power-on): the
    # same one chip, both lines whole, and nothing else named: the map is
    # those two runs (first drawn at 4.4 s, PASS 2 from 8.5 s)
    'map-xe': (IMG, ['--xe', '--xejunk'],
               [(T, ln('$C000-$CFFF', 'REV 2')), (T, ln('$D800-$FFFF', 'REV 2 +$1800')),
                (T, 'PASS 2'), (T, '!UNKNOWN'), (T, '!BITS VARY'), (T, '!THE ADDRESS'),
                (T, '!CHIP')]),
    # Mike's 800, step 0 (the math and $E000 chips swapped). The math
    # socket's select covers $C000-$DFFF: the $E000 chip in it answers where
    # A12 is low, $C000-$CFFF, a chip named away from its home address.
    # Nothing answers at $D800-$EFFF (the $E000 chip not with A12 high, the
    # math chip in socket E only with A11 and A12 high); the $F000 chip is
    # alone at $F000-$F7FF and fights the math chip at $F800-$FFFF
    'map-mike-0': (IMG, [*STEP0, *REAL],
                   [(T, ln('$C000-$CFFF', E_CHIP)), (T, ln('$D800-$EFFF', VARY)),
                    (T, ln('$F000-$F7FF', F_CHIP)), (T, ln('$F800-$FFFF', VARY)),
                    (T, '!$F000-$FFFF'), (T, '!THE ADDRESS'), (T, '!UNKNOWN')]),
    # step 1 (the math chip out, socket E empty): the same below $F000 (he
    # reported those two lines); the $F000 chip now alone in all its 4K
    'map-mike-1': (IMG, [*STEP1, *REAL],
                   [(T, ln('$C000-$CFFF', E_CHIP)), (T, ln('$D800-$EFFF', VARY)),
                    (T, ln('$F000-$FFFF', F_CHIP)), (T, '!$F800-$FFFF')]),
    # step 2 (the $E000 chip home, the math socket empty): both of the math
    # socket's ranges vary, the OS chips read right
    'map-mike-2': (IMG, [*STEP2, *REAL],
                   [(T, ln('$C000-$CFFF', VARY)), (T, ln('$D800-$DFFF', VARY)),
                    (T, ln('$E000-$EFFF', E_CHIP)), (T, ln('$F000-$FFFF', F_CHIP))]),
    # step 3 (all home): a normal 800 with one RAM board
    'map-mike-3': (IMG, [*STEP3, *REAL],
                   [(T, ln('$C000-$CFFF', VARY)),
                    (T, ln('$D800-$DFFF', 'D800 CHIP REV A/B, ANY')),
                    (T, ln('$E000-$EFFF', E_CHIP)), (T, ln('$F000-$FFFF', F_CHIP))]),
    # the simulator's other reads on the step-0 board (no real 800 reads so):
    # the default (an empty read the address, a fight the AND of the two
    # bytes: neither chip, UNKNOWN), the fight alone flaky, the empty read
    # alone noise. The $E000 chip at $C000-$CFFF is named in all three
    'map-mike-addr': (IMG, STEP0,
                      [(T, ln('$C000-$CFFF', E_CHIP)), (T, ln('$D800-$EFFF', 'THE ADDRESS')),
                       (T, ln('$F000-$F7FF', F_CHIP)), (T, ln('$F800-$FFFF', 'UNKNOWN')),
                       (T, '!$F000-$FFFF')]),
    'map-mike-flaky': (IMG, [*STEP0, '--fight', 'flaky'],
                       [(T, ln('$C000-$CFFF', E_CHIP)), (T, ln('$D800-$EFFF', 'THE ADDRESS')),
                        (T, ln('$F000-$F7FF', F_CHIP)), (T, ln('$F800-$FFFF', VARY))]),
    'map-mike-noise': (IMG, [*STEP0, '--emptyread', 'noise'],
                       [(T, ln('$C000-$CFFF', E_CHIP)), (T, ln('$D800-$EFFF', VARY)),
                        (T, ln('$F800-$FFFF', 'UNKNOWN'))]),
    # the $F000 chip in the math socket (from the model, not read on a real
    # 800): it answers where A12 is high, $D800-$DFFF with its upper 2K
    # ($D000-$D7FF stays the I/O chips'), and nowhere in $C000-$CFFF
    'map-f-in-d': (IMG, ['--ram', '0x4000', '--sockets', 'D=F,F=-', *REAL],
                   [(T, ln('$C000-$CFFF', VARY)), (T, ln('$D800-$DFFF', F_CHIP + ' +$800')),
                    (T, ln('$E000-$EFFF', E_CHIP)), (T, ln('$F000-$FFFF', VARY))]),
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
    jobs, args = suitepool.jobs_arg(sys.argv[1:])
    bad = layout() if not args or 'map-8mbit-layout' in args else 0
    names = [n for n in args if n != 'map-8mbit-layout']
    if names or not args:
        old42()
        sys.stdout.flush()
        bad += carttest.run(CHECKS, names, step=STEP, jobs=jobs)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
