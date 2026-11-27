#!/usr/bin/env python3
"""The boot disk's checks, run in the simulator (tools/sim.py).

  python tools/disktest.py            every check
  python tools/disktest.py stub err   only these
  python tools/disktest.py --jobs N   N checks at once (suitepool.py; without
                                      it, one per core)
  python tools/disktest.py --images   only make the images (every check's)
  python tools/disktest.py --noimages the checks on the images as they are
                                      in build/ (allsuites.py: --images
                                      first, by itself)

Each check boots a disk image with some simulator options and looks at the
screen (and the border colour) every 2 s: each text must have been seen by
its time ('!text': never seen by then). A failed check prints the last
screen before that time. The plumbing checks use a stand-in
piece (tools/disktest/stub.asm); the others the real disk from build/.

The images are made first, each once, one after the other (IMAGES:
build/disktest-stub.atr and build/diag-disk-fast.atr; they write build/ as
build.py does, so nothing else may build then); then the checks run, each
its own simulator.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROMS = Path('//TRUENAS/Media/games/ATARI800/_sysroms')
BASIC = str(next(iter(sorted(ROMS.glob('* - CRC 4BEC4DE2.rom'))),   # BASIC rev A, by its CRC32
                 ROMS / '(no ROM with CRC 4BEC4DE2)'))
BUILD = ROOT / 'build'
TOOLS = ROOT / 'tools'
sys.path.insert(0, str(TOOLS))
import suitepool   # noqa: E402


def stub_disk():
    """build/disktest-stub.atr: the real boot, the stub as both RAM pieces."""
    import build
    stub = BUILD / 'disktest-stub'
    build.mads('../tools/disktest', 'stub.asm', stub, {})
    return build.make_disk(BUILD / 'disktest-stub.atr',
                           {'RAM8': Path(f'{stub}.bin'), 'RAM16': Path(f'{stub}.bin')})


def real_disk():
    """build/diag-disk-fast.atr: the boot disk, FAST (no slow patterns)."""
    import build
    return build.build_disk(True)


def sim(image, args, snaps):
    """Run the simulator; {time: screen text} for each snapshot time."""
    out = subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(image), *args,
                          '--snap', ','.join(str(t) for t in snaps),
                          '--until', str(max(snaps) + 0.5), '--seconds', '9999'],
                         capture_output=True, text=True).stdout
    screens, cur = {}, None
    for line in out.splitlines():
        if line.startswith('--- screen at '):
            cur = float(line.split()[3])
            screens[cur] = line + '\n'
        elif cur is not None:
            screens[cur] += line + '\n'
    return screens, out


# name: (image maker, simulator options, [(time s, text that must be on the
# screen or its header line by then)]; (after s, time s, text): seen between)
CHECKS = {
    # the boot loads the RAM piece for this machine and enters it
    'stub': (stub_disk, ['--ram', '0xC000'], [(3, 'COLBK $C8')]),
    'stub8k': (stub_disk, ['--ram', '0x2000'], [(3, 'COLBK $C8')]),
    # a sector that won't read: red, the message, and a key reads it again
    'err': (stub_disk, ['--ram', '0xC000', '--diskerr', '6:2', '--key', '4,6'],
            [(3, 'COLBK $34'), (8, 'COLBK $C8')]),
    # 16K and up: the one-part RAM test, its summary goes on by itself (the
    # third code), to the menu's piece and the ROM test
    'ram16': (real_disk, ['--xl', '--key', '12'],
              [(30, '|LEFT ALONE, IT GOES ON AFTER 3 CODES'), (30, '#diag-disk#'),
               (75, '#1#roms#')]),
    # power-on: RAM, the menu's piece, the ROM test's piece (the simulator's
    # made-up ROMs fail it), and back to the menu with its result
    'menu': (real_disk, ['--xl', '--auto'], [(110, '|START=RUN'), (110, ' 1 ROMS  ')]),
    # START on each highlighted line in turn, as a person would: each test's
    # piece loads, runs, and the menu comes back with its line set (test 7
    # is Mike's: the walk ends there)
    'walk': (real_disk, ['--xl', '--auto'],
             [(400, ' 2 KEYBOARD         PASS'), (400, ' 3 CONSOLE KEYS     PASS'),
              (400, ' 4 JOYSTICKS        PASS'), (400, ' 5 PADDLES          PASS'),
              (400, ' 6 POKEY            PASS')]),
    # an 8K 400/800: RAM8, one part (its own RAM page by page), then the
    # menu and a test, with the screen at $1C00, above every piece
    'ram8': (real_disk, ['--ram', '0x2000', '--auto'],
             [(150, '|OWN RAM $0800-$'), (150, 'ALL RAM PASSED'),
              (150, '|LEFT ALONE, IT GOES ON AFTER 3 CODES'),
              (400, ' 2 KEYBOARD         PASS')]),
    # a stuck bit in RAM8's own RAM (the results page: a byte RAM8 doesn't
    # use; one in its code fails the image sum first, as on tape): its line
    # fails, D2, and the code is bank 1
    'ram8bad': (real_disk, ['--ram', '0x2000', '--stuck', '08D7-08D8:3:1'],
                [(150, 'fail:#see#the#code'), (150, 'D2')]),
    # 9 on the menu: the long test's piece; a key stops it, a key at its
    # summary goes back: the start-up again without the RAM test (line 0
    # SKIPPED), the menu
    'mem': (real_disk, ['--xl', '--auto', '--walk', '9', '--key', '150'],
            [(140, 'PASSES '), (400, ' 0 RAM              SKIPPED')]),
    # 8K: test 6 without the "hello" recording (it needs 16K)
    'hello8k': (real_disk, ['--ram', '0x2000', '--auto', '--walk', '6'],
                [(300, 'TEST 6 PASS'), (300, '!HELLO 7 TIMES')]),
    # 8 on the menu: the results page, in the ROM test's piece
    'results': (real_disk, ['--xl', '--auto', '--walk', '8'],
                [(150, '|NUMBERS AFTER FAIL = FAILED ITEMS')]),
    # a joystick button stuck from power-on (a short): it holds nothing up,
    # the keys still go on from the ROM test's result to the menu
    'stuckfire': (real_disk, ['--xl', '--auto', '--joy', 'FIRE:0:9999'],
                  [(110, '|START=RUN'), (110, ' 1 ROMS  ')]),
    # the stick as the console keys on a result screen too: up = OPTION,
    # the full-screen flashes (the ROM test's result waits from ~75 s)
    'stickup': (real_disk, ['--xl', '--key', '12', '--joy', 'UP:85:0.5'],
                [(80, '#1#roms#'), (85, 90, '(ANTIC DMA off)')]),
    # a cartridge in the slot (BASIC): the RAM's line 0 says CART IN WAY on
    # the menu and on the results page; S skips as ever (SKIPPED wins)
    'cartway': (real_disk, ['--xl', '--basic', BASIC, '--slot', '--auto'],
                [(110, ' 0 RAM              CART IN WAY'), (110, '|START=RUN')]),
    'cartres': (real_disk, ['--xl', '--basic', BASIC, '--slot', '--auto', '--walk', '8'],
                [(40, 70, '0 RAM, BANKS      CART IN WAY')]),
    'cartskip': (real_disk, ['--xl', '--basic', BASIC, '--slot', '--auto', '--kb', 'BE:2:8'],
                 [(110, ' 0 RAM              SKIPPED')]),
    # a 130XE (--xe; --xejunk: its extended RAM full of random bytes, as at
    # power-on): found as 128K, the four extended banks tested (line 8 of
    # the summary, up from 38.2 s: the 40 s look) and passed; then the
    # menu, its line 0 PASS (from 62.5 s: the 64 s look)
    'xe': (real_disk, ['--xe', '--xejunk', '--auto'],
           [(40, 'FOUND: XL/XE  RAM 128K'), (40, '7 BANK 4 $C000-$FFFF      PASS'),
            (40, '8 130XE BANKS 5-8         PASS'), (40, 'ALL PASSED'),
            (64, ' 0 RAM              PASS'), (64, '|START=RUN')]),
    # a stuck bit in an extended bank (--stuck xN: bank N + 5): line 8
    # fails with that bank, the detail names it and the bit, and main RAM's
    # bank 2, whose addresses the extended banks share, still passes (bank
    # 7's summary is up from 41.5 s, bank 6's from 40.0 s: the 42 s look).
    # xe-bank7: D2 stuck high in extended bank 2; then the menu's line 0
    # (from 66.5 s: the 68 s look). xe-bank6: D7 stuck low in bank 1.
    # xe-bank8: D0 stuck high in bank 3, the last (its summary from 41.5 s)
    'xe-bank7': (real_disk, ['--xe', '--stuck', 'x2:3:1', '--auto'],
                 [(42, '4 BANK 2 $4000-$7FFF      PASS'),
                  (42, '8 130XE BANKS 5-8         fail 7'), (42, 'DETAIL: XE BANK 7'),
                  (42, 'BITS D2'), (42, 'FIX THIS FIRST'), (42, '!ALL PASSED'),
                  (68, ' 0 RAM              fail 7')]),
    'xe-bank6': (real_disk, ['--xe', '--stuck', 'x1:8:0'],
                 [(42, '4 BANK 2 $4000-$7FFF      PASS'),
                  (42, '8 130XE BANKS 5-8         fail 6'), (42, 'DETAIL: XE BANK 6'),
                  (42, 'BITS D7'), (42, 'FIX THIS FIRST'), (42, '!ALL PASSED')]),
    # the first extended bank, bank 5, the one xebanks finds the extended
    # RAM by (it wrote $B0 there and wanted it back: a bit stuck opposite
    # to $B0 hid all four banks, ALL PASSED at 21 s). Both ways: xe-bank5,
    # D7 stuck low ($B0 has it set; its summary from 40.0 s, the menu's
    # line 0 from 65.0 s: the 66 s look); xe-bank5-hi, D2 stuck high ($B0
    # has it clear; its summary from 41.5 s)
    'xe-bank5': (real_disk, ['--xe', '--stuck', 'x0:8:0', '--auto'],
                 [(42, '4 BANK 2 $4000-$7FFF      PASS'),
                  (42, '8 130XE BANKS 5-8         fail 5'), (42, 'DETAIL: XE BANK 5'),
                  (42, 'BITS D7'), (42, 'FIX THIS FIRST'), (42, '!ALL PASSED'),
                  (66, ' 0 RAM              fail 5')]),
    'xe-bank5-hi': (real_disk, ['--xe', '--stuck', 'x0:3:1'],
                    [(42, '4 BANK 2 $4000-$7FFF      PASS'),
                     (42, '8 130XE BANKS 5-8         fail 5'), (42, 'DETAIL: XE BANK 5'),
                     (42, 'BITS D2'), (42, 'FIX THIS FIRST'), (42, '!ALL PASSED')]),
    'xe-bank8': (real_disk, ['--xe', '--stuck', 'x3:1:1'],
                 [(42, '4 BANK 2 $4000-$7FFF      PASS'),
                  (42, '8 130XE BANKS 5-8         fail 8'), (42, 'DETAIL: XE BANK 8'),
                  (42, 'BITS D0'), (42, 'FIX THIS FIRST'), (42, '!ALL PASSED')]),
}


STEP = 2
# each maker's image (what it returns)
IMAGES = {stub_disk: BUILD / 'disktest-stub.atr', real_disk: BUILD / 'diag-disk-fast.atr'}


def one(name, image, args, want):
    """Run one check on its image and print its block: the misses, counted."""
    bad = 0
    want = [w if len(w) == 3 else (0, *w) for w in want]   # (after, by, text)
    end = max(t for _, t, _ in want)
    screens, out = sim(image, args, list(range(STEP, end + 1, STEP)))
    seen = lambda t0, t, text: any(text in sc for at, sc in screens.items() if t0 < at <= t)
    miss = [(t, text) for t0, t, text in want
            if (seen(t0, t, text[1:]) if text.startswith('!') else not seen(t0, t, text))]
    mute = [ln for ln in out.splitlines() if ln.startswith('POKEY: voice')]
    print(f'{name}: {"PASS" if not miss and not mute else "FAIL"}')
    for ln in mute:                  # a voice the hardware would keep silent
        bad += 1
        print(' ', ln)
    for t, text in miss:
        bad += 1
        last = max((at for at in screens if at <= t), default=None)
        print(f'  by {t} s: {"seen" if text.startswith("!") else "never"} {text!r}; '
              f'the screen at {last} s:')
        print(screens.get(last) or out[-2000:])
    return bad


def captured(item):
    """(a process of suitepool.each) one check, (name, image, options,
    texts): (its misses counted, its block as text)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        bad = one(*item)
    return bad, buf.getvalue()


def main():
    jobs, args = suitepool.jobs_arg(sys.argv[1:])
    build = '--noimages' not in args
    only = '--images' in args
    names = [a for a in args if a not in ('--images', '--noimages')] or list(CHECKS)
    image = {}
    for name in names:                  # each image once, before any check
        make = CHECKS[name][0]
        if make not in image:
            image[make] = make() if build else IMAGES[make]
            if Path(image[make]) != IMAGES[make]:
                sys.exit(f'{make.__name__}: made {image[make]}, not {IMAGES[make]}')
            if not IMAGES[make].exists():
                sys.exit(f'--noimages: no {IMAGES[make]} (disktest.py --images makes it)')
    sys.stdout.flush()
    if only:
        print('images:', ', '.join(sorted(p.name for p in image.values())))
        sys.exit(0)
    bad = 0
    items = [(n, str(image[CHECKS[n][0]]), CHECKS[n][1], CHECKS[n][2]) for n in names]
    for b, out in suitepool.each(captured, items, jobs):
        print(out, end='')
        sys.stdout.flush()
        bad += b
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
