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
screen before that time. A check may also look at the sound: ('fn', time,
f), f(the simulator's logged register writes to that time) its misses
(the speaker's: sectortone). The plumbing checks use a stand-in
piece (tools/disktest/stub.asm); the others the real disk from build/.

The images are made first, each once, one after the other (IMAGES:
build/disktest-stub.atr and build/diag-disk-fast.atr; they write build/ as
build.py does, so nothing else may build then); then the checks run, each
its own simulator.
"""
import functools
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from share import SHARE

ROOT = Path(__file__).resolve().parent.parent
ROMS = Path(SHARE) / '_sysroms'


def sysrom(crc):
    """The ROM in ROMS by the CRC32 its name ends with ('... - CRC 1F9CD270.rom')."""
    return str(next(iter(sorted(ROMS.glob(f'* - CRC {crc}.rom'))),
                    ROMS / f'(no ROM with CRC {crc})'))


BASIC = sysrom('4BEC4DE2')      # BASIC rev A
OSXL = sysrom('1F9CD270')       # XL/XE OS rev 2 (test 1 names it: the made-up ROMs fail)
OS800 = sysrom('0E86D61D')      # 400/800 OS rev B NTSC
XL3 = ['--xl', '--osrom', sysrom('29F133F7')]   # the flow-first plan's machines (carttest.py's
XE3 = ['--xe', '--osrom', sysrom('29F133F7')]   # XL3, XE3: XE OS rev 3)
BUILD = ROOT / 'build'
TOOLS = ROOT / 'tools'
T1ST = 48                       # s: t1-stable's and t1-unstable's look (their result
                                # from 39.2 s and 41.2 s since 0.16's Task 5b: test 1's
                                # page from 34.0 s; 45.0 s with the CRC32 twice, Task 5;
                                # t1-stable's was 40.0 s with one read; from 42.8 s since
                                # the three-ways plan's Task 7, the result's own load)
T1Q = 44                        # s: t1-quick's look (0.16's Task 5b: its result from
                                # 45.0 s before, 41.6 s with the $E000 half only when shown;
                                # each 3.6 s later since the three-ways plan's Task 7: test
                                # 1's result is a piece of its own load, CONSOLE: from
                                # 42.8 s, measured; 48.6 s and 45.2 s the two older ways)
T1UO = 40                       # s: t1-unstable-os's look (its result from 33.8 s; 37.2 s
                                # since the three-ways plan's Task 7)
T1UB = 52                       # s: t1-unstable-basic's (from 41.2 s; 45.0 s since then)
sys.path.insert(0, str(TOOLS))
import simpool
import suitepool   # noqa: E402


def stub_disk():
    """build/disktest-stub.atr: the real boot, the stub as both RAM pieces."""
    import build
    stub = BUILD / 'disktest-stub'
    build.mads('../tools/disktest', 'stub.asm', stub, {})
    return build.make_disk(BUILD / 'disktest-stub.atr',
                           {'RAM8': Path(f'{stub}.bin'), 'RAM16': Path(f'{stub}.bin')})


def _mach(screens, events, out):
    """op-suite-mach-disk-xl: deadtest.py's two, the probe by RAM16's labels."""
    import deadtest
    return deadtest.op_suite_page('XL/XE', screens, events, out) + \
        deadtest.op_suite_mach(True, {-1: ('disk-ram16.lab',)}, screens, events, out)


def _ramskip(screens, events, out):
    """op-suite-ramkept-skip-disk: deadtest.py's, BANK 2's D4 in DTRES and DTMASK, BANK 3 and 4 not run."""
    import deadtest
    return deadtest.op_suite_ramkept(None, {'B1': ('OK', 0), 'B2': (16, 16), 'B3': (None, 0), 'B4': (None, 0)}, screens, events, out)


def real_disk():
    """build/diag-disk-fast.atr: the boot disk, FAST (no slow patterns)."""
    import build
    return build.build_disk(True)


def sim(image, args, snaps, events=False):
    """Run the simulator: ({time: screen text} for each snapshot time, its
    stdout, suitepool.ended()'s misses: none if the run went to its end,
    and with events its logged register writes, [(line, register, value)]:
    sim.py's --events, as carttest.py's)."""
    with tempfile.TemporaryDirectory() as tmp:
        ev = Path(tmp) / 'ev.txt'
        proc = simpool.run([sys.executable, str(TOOLS / 'sim.py'), str(image), *args,
                            *(['--events', str(ev)] if events else []),
                            '--snap', ','.join(str(t) for t in snaps),
                            '--until', str(max(snaps) + 0.5), '--seconds', '9999'])
        log = [tuple(int(x, 16) if i else int(x) for i, x in enumerate(ln.split()))
               for ln in ev.read_text().splitlines()] if ev.exists() else []
    out = proc.stdout
    screens, cur = {}, None
    for line in out.splitlines():
        if line.startswith('--- screen at '):
            cur = float(line.split()[3])
            screens[cur] = line + '\n'
        elif cur is not None:
            screens[cur] += line + '\n'
    return screens, out, suitepool.ended(proc), log


def piece_sector(image, name):
    """The first sector of the boot disk image's piece name (tools/mkatr.py's
    PIECES), from its boot's own table (dload.asm's dtsl and dtsh, at their
    labels in build/disk-boot.lab; the boot is sectors 1-4, loaded at
    $0600): so a check can fail a piece's sector wherever the build put it."""
    import mkatr
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
                                         (BUILD / 'disk-boot.lab').read_text(encoding='latin-1')
                                         .splitlines()) if len(p) == 3}
    disk, i = Path(image).read_bytes(), mkatr.PIECES.index(name)
    at = lambda a: disk[16 + a - 0x600]     # (the .atr's 16-byte header)
    return at(lab['DTSL'] + i) | at(lab['DTSH'] + i) << 8


SPK_VC = 4 * 15700 / 262        # Hz: the loader's low tone on the speaker (dload.asm's
                                # dl_in: VCOUNT's bit 4, four periods a frame)
F_END_HZ = 63921 / (2 * (144 + 1))  # Hz: POKEY's (voice 1 at hw.asm's F_END)


def sectortone(t0, t1):
    """('fn', t1, f): a sector that won't read (dload.asm's dl_err), from
    the failure to the press: the low tone on POKEY (voice 1, F_END, 220
    Hz) and on the console speaker (about 240 Hz: SPK_VC), one each from t0
    to t1 s, the speaker's starting and ending within 2 frames of POKEY's
    (the signals' Task 16b; the design's row 12, G7: both outputs at once).
    v0.16: POKEY's alone."""
    return ('fn', t1, functools.partial(_sectortone, t0, t1))


def _sectortone(t0, t1, log):
    import carttest
    import sim as simpy
    fr = 2 * carttest.FRAME_S
    ns = [(t, hz, n) for t, hz, n in carttest.voice1_notes(log) if t0 <= t < t1]
    bs = [(t / 1000, f, m / 1000) for t, m, f in simpy.speaker(log) if t0 * 1000 <= t < t1 * 1000]
    ok = (len(ns) == 1 and len(bs) == 1 and ns[0][2] is not None
          and abs(ns[0][1] / F_END_HZ - 1) <= 0.05 and abs(bs[0][1] / SPK_VC - 1) <= 0.06
          and abs(bs[0][0] - ns[0][0]) <= fr and abs(sum(bs[0][::2]) - sum(ns[0][::2])) <= fr)
    fmt = lambda xs: ', '.join(f'{t:.2f} s {hz:.0f} Hz {"held" if n is None else f"{n:.2f} s"}'
                               for t, hz, n in xs) or 'none'
    return [] if ok else [f'{t0}-{t1} s: POKEY {fmt(ns)}; the speaker {fmt(bs)}; not one '
                          f'{F_END_HZ:.0f} Hz note and one {SPK_VC:.0f} Hz tone with it']


def piasafe(t0, t1):
    """('fnout', t1, f): carttest.py's pb_safe and ctl_safe from t0 to t1
    s: port B's pins keep the OS ROM in, BASIC and the self-test out, a
    130XE's main RAM; the PIA's control registers enable no interrupt and
    drive neither CA2 nor CB2 low (the check gives --ctllog). The flow-first
    plan's Task 7."""
    return ('fnout', t1, functools.partial(_piasafe, t0, t1))


def _piasafe(t0, t1, screens, log, out):
    import carttest
    return (carttest._pb_safe(t0, t1, screens, log, out)
            + carttest._ctl_safe(t0, t1, screens, log, out))


def _nopic(t1, nt, screens, log, out):
    """('fnout', ...): controls.py's _nopic (no picture: the results page, every present
    part's test run, none of nt's; the check gives --bss 0x0800 --peek E0-F0)."""
    import controls
    return controls._nopic(t1, nt, screens, log, out)


def _errwait(t0, t1, key, log):
    """A sector that won't read waits for the key (dload.asm's dl_err: voice 1's low tone on
    from the failure to the press): one note starting from t0 to t1 s, ending at the key at
    key s (within a second), not before."""
    import carttest
    ns = [(t, n) for t, hz, n in carttest.voice1_notes(log) if t0 <= t < t1 and 200 < hz < 240]   # (F_END)
    return [] if len(ns) == 1 and ns[0][1] is not None and key <= ns[0][0] + ns[0][1] < key + 1 else \
        [f'{t0}-{t1} s: the error tone {ns}, not one ending within 1 s of the key at {key} s']


def _noteat(q0, t0, t1, log):
    """A note of POKEY's voice 1 starts from t0 to t1 s, and none from q0 to t0 (a press's
    tones, not a code still playing)."""
    import carttest
    ns = [round(t, 2) for t, hz, n in carttest.voice1_notes(log) if q0 <= t < t1]
    return [] if ns and min(ns) >= t0 else [f'{q0}-{t1} s: notes start at {ns}, not only from {t0} s']


def dmembss0():
    path = BUILD / 'disk-mem.lab'
    return next((int(p[1], 16) for p in (ln.split() for ln in path.read_text(encoding='latin-1').splitlines())
                 if len(p) == 3 and p[2] == 'BSS'), 0) if path.exists() else 0


def _ramhalt(t0, log):
    """The RAM halt (boot.asm's rm_red: signals.txt's row 11) from t0 s: COLBK red and voice
    1 turned on six times at least (its tone, on and off every 1.2 s)."""
    import carttest
    late = [(r, v) for ln, r, v in log if ln >= t0 * carttest.LINES_PER_S]
    red = sum(1 for r, v in late if r == 0xD01A and v == 0x34)
    on = sum(1 for r, v in late if r == 0xD201 and v == 0xA8)
    return [] if red and on >= 6 else [f'no RAM halt from {t0} s: red {red}, AUDC1 $A8 {on} times']


def inok(t, want):
    """('fnout', t, f): INOK (vars.asm: BSS $D7, the boot disk's results
    page $0800) at the run's end is want (the flow-first plan's Task 19:
    bit 0 the keyboard, 1 the console keys and fire, 2 the sticks). The
    check gives --bss 0x0800 --peek D7-D7."""
    return ('fnout', t, functools.partial(_inok, want))


def _inok(want, screens, log, out):
    m = re.search(r'^BSS \$0800 \+D7: ([0-9A-F]{2})', out, re.M)
    if not m:
        return ['no peek of BSS $08D7 in the output (--bss 0x0800 --peek D7-D7)']
    return [] if int(m[1], 16) == want else [f'INOK ${m[1]} at the end, not ${want:02X}']


# name: (image maker, simulator options, [(time s, text that must be on the
# screen or its header line by then)]; (after s, time s, text): seen between;
# ('fn', time s, f): the sound to that time, sectortone's)
CHECKS = {
    # the boot loads the RAM piece for this machine and enters it
    'stub': (stub_disk, ['--ram', '0xC000'], [(3, 'COLBK $C8')]),
    'stub8k': (stub_disk, ['--ram', '0x2000'], [(3, 'COLBK $C8')]),
    # a sector that won't read: red, the message, and SPACE reads it again (the three ways,
    # the three-ways plan's Task 7: SPACE, START, a stick's right; here the boot's own loader)
    'err': (stub_disk, ['--ram', '0xC000', '--diskerr', '6:2', '--kb', '21:4:0.25,21:6:0.25'],
            [(3, 'COLBK $34'), (8, 'COLBK $C8')]),
    # ... its low tone on the console speaker too (the signals' Task 16b;
    # the design's row 12): the boot's loader (dload.asm's DLBOOT) on a
    # 400/800 and an XL/XE, a sector of the stub that fails once (from
    # 0.11 s, measured) until the key at 4 s; then the piece loads.
    # disk-sector-spk-menu: a piece's own copy of the loader, the RAM
    # piece's (RAM16, DLFETCH: the longest, 14 bytes short of page 7's end
    # before it), going on by itself from its summary to the menu's piece
    # (from 46.39 s, measured; the summary's last beeps end at 41.1 s),
    # whose first sector fails once, until SPACE at 48 s; then the
    # menu's piece, which goes on to test 1's (its page by 60 s). The XL/XE only: the code is the boot's
    # (dl_in), which the stub's pair runs on both machines. v0.16: POKEY's
    # alone
    **{f'disk-sector-spk{x}': (stub_disk, m + ['--diskerr', '6:1', '--kb', '21:4:0.25'],
                               [sectortone(0, 4.5), (6, 'COLBK $C8')])
       for x, m in (('', ['--ram', '0xC000']), ('-xl', ['--xl']))},
    'disk-sector-spk-menu': (real_disk, ['--xl', '--diskerr', '@MENU:1', '--kb', '21:48:0.25'],
                             [sectortone(42, 48.5), (60, '#1#roms')]),
    # 16K and up: the one-part RAM test, its summary goes on by itself (the
    # third code), to the menu's piece and the ROM test
    'ram16': (real_disk, ['--xl', '--key', '12'],
              [(30, '|SPACE/START/]=GO ON'), (30, ' 0|PASS'),
               (75, '#1#roms')]),
    # power-on: RAM, the menu's piece, the ROM test's piece (the simulator's
    # made-up ROMs fail it), and back to the menu with its result
    'menu': (real_disk, ['--xl', '--auto'], [(110, '|SPACE/START/]=RUN'), (110, ' 1 ROMS  ')]),
    # START on each highlighted line in turn, as a person would: each test's
    # piece loads, runs, and the menu comes back with its line set (test 7
    # is Mike's: the walk ends there)
    'walk': (real_disk, ['--xl', '--auto'],
             [(400, ' 2 KEYBOARD         PASS'), (400, ' 3 CONSOLE KEYS     PASS'),
              (400, ' 4 JOYSTICKS        PASS'), (400, ' 5 PADDLES          PASS'),
              (400, ' 6 POKEY            PASS')]),
    # an 8K 400/800: RAM8 (its own RAM page by page), its summary's piece (SUM8: the
    # three-ways plan's Task 7), then the menu and a test, with the screen at $1C00, above
    # every piece
    'ram8': (real_disk, ['--ram', '0x2000', '--auto'],
             [(150, '|OWN RAM $0800-$1BFF'), (150, 'ALL RAM PASSED'),
              (150, '|SPACE/START/]=GO ON OR WAIT 3 CODES'),
              (400, ' 2 KEYBOARD         PASS')]),
    # ... on a real 800's empty bus, noise that one byte's look takes for RAM (carttest.py's size-*)
    'ram8-noise': (real_disk, ['--emptyread', 'noise', '--floatnoise', '--seed', '1', '--ram', '0x2000', '--auto'],
                   [(150, 'ALL RAM PASSED')]),
    # a stuck bit in RAM8's own RAM (the results page: a byte RAM8 doesn't
    # use; one in its code fails the image sum first, as on tape): its line
    # fails, D2, and the code is bank 1
    'ram8bad': (real_disk, ['--ram', '0x2000', '--stuck', '08D7-08D8:3:1'],
                [(150, 'fail:#see#the#code'), (150, 'D2')]),
    # 9 on the menu: the long test's piece; a key stops it, a key at its
    # summary goes back: the start-up again without the RAM test (line 0
    # SKIPPED), the menu
    'mem': (real_disk, ['--xl', '--auto', '--walk', '9', '--kb', '21:150:0.25'],
            [(140, 'PASSES 2'), (140, '!B9 D'), (400, ' 0 RAM              SKIPPED')]),
    # ... on a 48K 800 with an Axlon-type RAM card (carttest.py's mem-axlon), and back to the menu
    # (a card of 8 banks, each marched: 30 s a pass more, the stop 65 s later)
    'mem-axlon': (real_disk, ['--osrom', OS800, '--axlon', 'core', '--axbanks', '8', '--auto', '--walk', '9', '--kb', '21:215:0.25'],
                  [(205, 'PASSES 2'), *((205, f'!{b} D') for b in ('B1', 'B2', 'B3', 'B9', 'X$')), (470, ' 0 RAM              SKIPPED')]),
    # ... on Buchholz's 64K 400 (its extra 16K in at power-on: the loads went there), counted by the disk's start too
    'mem-d7': (real_disk, ['--osrom', OS800, '--axlon', 'd7xx', '--axstart', '1', '--auto', '--walk', '9'],
               [(185, 'PASSES 2'), (185, '400/800 64K: 48K + EXP. 16K'), *((185, f'!{b} D') for b in ('B1', 'B2', 'B3', 'B9', 'X$'))]),
    'mem-mosaic': (real_disk, ['--osrom', OS800, '--axlon', 'mosaic', '--auto', '--walk', '9'],
                   [(185, 'PASSES 2'), (185, '400/800 64K: 48K + EXP. 16K'), *((185, f'!{b} D') for b in ('B1', 'B2', 'B3', 'B9', 'X$'))]),
    # ... with 16K, no room for its copy B: the image's sum compared at every pass (carttest.py's mem-600xl), nothing red
    # (looked at in a march, 95.4 to 96.8 s with no card: at 110 s the screen is off for the refresh check, but for a moment)
    **{f'mem-16k{x}': (real_disk, m + ['--ram', '0x4000', '--auto', '--walk', '9'],
                       [(t, f'PASSES {p}'), (t, '!B9 D')]) for x, m, t, p in (('', [], 96, 3), ('-xl', ['--xl'], 108, 4))},
    # ... ruling FW-2: the long test's own BSS page (the page above its image: disk-mem's
    # BSS label) with a bit stuck from 75 s (after RAM16's RAM test: --stuckat; the screen
    # may be in that RAM, so the walk is by keys at their times, not --auto's reading:
    # SPACE at 85 s from test 1's result to the menu, 9 at 90 s): the RAM halt as it
    # starts (from 98 s: red, POKEY's 220 Hz on and off), never a pass counted. Before: it
    # hung there, silent (voice 1 on once, no red)
    'mem-bss-bad': (real_disk, ['--xl', '--kb', '21:85,30:90', '--stuck',
                                '%04X-%04X:1:1' % (dmembss0(), dmembss0() + 0x100), '--stuckat', '75'],
                    [(130, '!PASSES 1'), ('fn', 130, functools.partial(_ramhalt, 90))]),
    # ruling FW-1 on the boot disk (its pieces' waitrel calls wrdrop in low RAM, WRLOW, which
    # the boot sectors put there): START stuck from 80 s, at test 1's result (the CONSOLE
    # piece's): the menu by 93 s, the console keys dropped and START named (INOK $0D)
    'wr-stuck-start': (real_disk, ['--xl', '--con', 'START:80:999', '--bss', '0x0800', '--peek', 'D7-D7'],
                       [(94, '|SPACE/START/]=RUN'), inok(96, 0x0D)]),
    # Task RM (Mike, 2026-12-23: carttest.py's rm-*, found-*-final): the PIA
    # bad from power-on (A0 at 0) on an XL/XE: the RAM summary (from 19 s) the
    # RAM's alone, bank 4 NOT CHECKED, never red; the PIA on a line of its own, BAD CHIPS, on the
    # menu's row 15 (START at 26 s and 50 s) and the results' row 12 (8 at 62 s:
    # the final red), line 0 on both the RAM's PASS; and the long memory test
    # from the menu (SPACE at 76 s, 9 at 86 s; SPACE at 110 s ends it after its
    # first pass) yellow, bank 4 NOT CHECKED. fe1e394: RAM PASSED  PIA BAD in
    # both summaries, red, FAIL and PIA BAD on line 0
    'rm-pia': (real_disk, XL3 + ['--piaa0', '0', '--con', 'START:26,START:50',
                                 '--kb', '35:62:0.3,21:76:0.3,30:86:0.3,21:110:0.3'],
               [(26, "BANK 4     CAN'T TEST"), (26, ' 0|NOT ALL TESTED'), (20, 26, '!COLBK $34'), (60, '!COLBK $34'),
                (52, 60, ' 0 RAM              PASS'), (52, 60, '15|BAD CHIPS         PIA'),
                (68, 76, '0 RAM, BANKS      PASS'), (68, 76, '12|BAD CHIPS         PIA'),
                (68, 76, 'COLBK $34'), (128, 140, 'RAM PASSED  BANK 4 NOT CHECKED'),
                (98, 140, '!ALL PASSED'), (138, 140, 'COLBK $1C'), (98, 140, '!COLBK $34')]),
    # the suite's plan, Task S3 (deadtest.py's op-suite-mach-*): A0 at 1 from power-on, every piece loaded:
    # the machine right, no chip on a test's page, nothing but the PIA's probe (RAM16's boot) writes $D301
    'op-suite-mach-disk-xl': (real_disk, XL3 + ['--piaa0', '1', '--auto', '--pialog', '--bss', '0x0800', '--peek', '23-23'],
                              [('fnout', 120, _mach)]),
    # S in the march of BANK 2, a bit of it bad: kept (ramrow.asm's ramskip), through to the menu
    'op-suite-ramkept-skip-disk': (real_disk, ['--xl', '--stuck', '2:5:1', '--on', '~BANK 1 OK@2', 'KB:3E', '--on', '~#menu', '-',
                                               '--onend', '2', '--bss', '0x0340', '--peek', '0-1D'],
                                   [('fnout', 120, _ramskip)]),
    # 8K: test 6 without the "hello" recording (it needs 16K)
    'hello8k': (real_disk, ['--ram', '0x2000', '--auto', '--walk', '6'],
                [(300, 'TEST 6 PASS'), (300, '!HELLO 7 TIMES')]),
    # 8 on the menu: the results page, in a piece of its own (RESULTS); and
    # on an 8K 400/800, where it must fit under the screen at $1C00
    'results': (real_disk, ['--xl', '--auto', '--walk', '8'],
                [(150, '|NUMBERS AFTER FAIL = FAILED ITEMS')]),
    'results8k': (real_disk, ['--ram', '0x2000', '--auto', '--walk', '8'],
                  [(150, '|NUMBERS AFTER FAIL = FAILED ITEMS'), (150, '0 RAM, BANKS      PASS')]),
    # test 1 only on RAM the RAM test passed (t_rom.asm's ramstate; the
    # disk has no dead test: the fault straight away), an XL with OS rev 2.
    # t1-ramfault: bank 2 D4; its summary is up by 26.5 s, START at 27: test
    # 1 reads no ROM, every line NOT JUDGED, row 20 the dead test's line,
    # the result line not a pass, yellow; START at 44: the menu, test 1 not
    # run; 8 at 52: the results (the RESULTS piece), the same lines and the
    # RAM's fault, red
    't1-ramfault': (real_disk, ['--xl', '--osrom', OSXL, '--stuck', '2:5:0',
                                '--con', 'START:27,START:44', '--kb', '35:52:0.3'],
                    [(42, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                     (42, 'DIAG DISK  NOT JUDGED: RAM FAULT'),
                     (42, 'BASIC      NOT JUDGED: RAM FAULT'),
                     (42, 'THE DEAD TEST JUDGES THE ROM WITH NO RAM'),
                     (42, 'TEST 1 NOT JUDGED: RAM FAULT'), (42, 44, 'COLBK $1C'),
                     (27, 52, '!TEST 1 PASS'), (27, 52, '!COLBK $C8'),
                     (44, 52, ' 1 ROMS             -'),
                     (52, 62, '0 RAM, BANKS      fail 2'), (52, 62, '1 ROMS            -'),
                     (52, 62, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                     (52, 62, 'THE DEAD TEST JUDGES THE ROM WITH NO RAM'),
                     (56, 64, 'COLBK $34')]),
    # S in the RAM test (CTRL+S at 10 s for 1 s, in the RAM test proper:
    # since the flow-first plan's Task 19 a key held through RAM16's boot,
    # held from 2 s for 8 s as here before, is a key held, HELD: KEY, never
    # read: a tap once the RAM test shows; RAM16's RAM test from 9 s,
    # measured, so its skip about a second later than BASE's): test 1 names
    # the chip (its page from 15.9 s, its result from 21.1 s since 0.16's
    # Task 5b: 26.9 s with the CRC32 twice, 21.9 s with one read; about 1 s
    # later now), row 20 RAM NOT TESTED,
    # yellow, never green from the S on (before it boot.asm's "alive" green
    # with the chirp, 0.15 s at each piece's start: RAM16's at 7.95 s);
    # START at 30 the menu, 8 at 36 the results: line 0 SKIPPED and row 20
    # there too
    't1-skipram': (real_disk, ['--xl', '--osrom', OSXL, '--kb', 'BE:10.8:1,35:36:0.3',
                               '--con', 'START:30'],
                   [(28, 'OS XL/XE   REV 2             $1F9CD270'), (28, 'RAM NOT TESTED'),
                    (28, '22|SPACE/START/]=MENU               #1#roms\n'),  # (the result is another piece's: the name its own text)
                    (27, 30, 'COLBK $1C'), (10, 36, '!COLBK $C8'),
                    (36, 48, '0 RAM, BANKS      SKIPPED'), (36, 48, '|NUMBERS AFTER FAIL'),
                    (38, 48, 'RAM NOT TESTED')]),
    # test 1 run again after the RAM test, run again from the menu through
    # the RAM piece (0: xram), found a fault: NOT JUDGED, and its earlier
    # run's PASS gone, on its line and the menu's (carttest.py's t1-rerun,
    # the cartridge's). S at 10.8 s (t1-skipram's: the flow-first plan's Task
    # 19), test 1 judged (its result from 21.1 s
    # since 0.16's Task 5b; the presses after it were set for Task 5's
    # 26.9 s, which stays inside them); START at 29 the menu (up at 35 s: the pieces are longer); 0 at 35 the RAM test again, bank 2
    # D4 (its summary by 62.2 s); START at 63 the menu; 1 at 71 test 1;
    # START at 85 the menu
    't1-rerun': (real_disk, ['--xl', '--osrom', OSXL, '--stuck', '2:5:0',
                             '--kb', 'BE:10.8:1,32:35:0.3,1F:71:0.3',
                             '--con', 'START:29,START:63,START:85'],
                 [(16, 29, 'TEST 1 PASS'), (29, 36, ' 1 ROMS             PASS'),
                  (61, 71, ' 0 RAM              fail 2'),
                  (83, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                  (83, 'TEST 1 NOT JUDGED: RAM FAULT'), (72, 85, '!TEST 1 PASS'),
                  (85, 95, ' 1 ROMS             -'), (86, 95, '!1 ROMS             PASS')]),
    # a good machine: test 1 judges and passes, green (the charge), with
    # no note: an XL with OS rev 2, START at the RAM summary (up by 24 s)
    # (the coordinator's review of Task 4b: no disk check proved a good
    # machine's PASS)
    't1-stable': (real_disk, ['--xl', '--osrom', OSXL, '--con', 'START:26'],
                  [(T1ST, 'OS XL/XE   REV 2             $1F9CD270'), (T1ST, 'TEST 1 PASS'),
                   (T1ST, T1ST + 8, 'COLBK $C8'), (26, T1ST + 8, '!RAM NOT TESTED'),
                   (26, T1ST + 8, '!NOT JUDGED')]),
    # every ROM read twice: the OS flaky in its $C000 half (the
    # international font, which nothing else reads): the image and that
    # half UNSTABLE, the other half named, item 1; START at the result the
    # menu, 8 the results page (the RESULTS piece's copy of the lines)
    't1-unstable': (real_disk, ['--xl', '--osrom', OSXL, '--romflaky', 'CC00-D000:1',
                                '--con', f'START:26,START:{T1ST + 2}',
                                '--kb', f'35:{T1ST + 8}:0.3'],
                    [(T1ST, 'OS XL/XE   unstable'), (T1ST, 'OS $C000   unstable'),
                     (T1ST, 'OS $E000   REV 2             $397BAA67'),
                     (T1ST, 'TEST 1 fail, ITEMS 1'),
                     (T1ST + 8, T1ST + 18, '1 ROMS            fail 1'),
                     (T1ST + 8, T1ST + 18, 'OS XL/XE   unstable'),
                     (T1ST + 8, T1ST + 18, 'OS $C000   unstable')]),
    # 0.16's Task 5b: the XL/XE's $E000 half read only when the whole
    # image is unknown or unstable, and the CRC-8 rider (C8RIDE: the second
    # read the CRC-8 alone): t1-stable's case, its result by T1Q s. The
    # verdicts as before on a disk the rider rides (the plan's step 2:
    # carttest.py's t1-unstable-os and t1-unstable-basic on the boot disk):
    # an 800 whose $E000 chip is flaky in its font (the OS's disk code in
    # the rest of it must work), START at its RAM summary (up from 20 s):
    # UNSTABLE, the other two named, items 1 and 4; an XL/XE's built-in
    # BASIC flaky
    't1-quick': (real_disk, ['--xl', '--osrom', OSXL, '--con', 'START:26'],
                 [(T1Q, 'TEST 1 PASS')]),
    't1-unstable-os': (real_disk, ['--osrom', OS800, '--romflaky', 'E000-E400:3',
                                   '--con', 'START:22'],
                       [(T1UO, 'OS $D800   REV A/B, ANY      $6A5D766E'),
                        (T1UO, 'OS $E000   unstable'),
                        (T1UO, 'OS $F000   REV B NTSC        $C1690A9B'),
                        (T1UO, 'TEST 1 fail, ITEMS 1 4')]),
    't1-unstable-basic': (real_disk, ['--xl', '--osrom', OSXL, '--basic', BASIC,
                                      '--basicflaky', 'A000-C000:1', '--con', 'START:26'],
                          [(T1UB, 'OS XL/XE   REV 2             $1F9CD270'),
                           (T1UB, 'BASIC      unstable'), (T1UB, '!BASIC      unknown'),
                           (T1UB, 'TEST 1 fail, ITEMS 2')]),
    # a joystick button stuck from power-on (a short): it holds nothing up,
    # the keys still go on from the ROM test's result to the menu. Since the
    # flow-first plan's Task 19 RAM16's boot finds it held (HELD: FIRE on
    # its RAM test's row 21); since ruling FR-2 (2026-12-21) it drops
    # nothing for it (fire is no group's; before, the console keys went with
    # it, INOK bit 1). The summary goes on by itself (its three codes) and
    # SPACE (at 80 s, 85 s: test 1's result
    # from about 70 s, measured; --auto's START no longer counts on the
    # menu; any key went on until the three-ways plan's Task 7 gave test 1's
    # result the three ways) goes on to the menu
    'stuckfire': (real_disk, ['--xl', '--joy', 'FIRE:0:9999', '--kb', '21:80:0.3,21:85:0.3'],
                  [(20, '21|HELD: FIRE'), (110, '|SPACE/START/]=RUN'), (110, ' 1 ROMS  ')]),
    # the stick as the console keys on a result screen too: up = OPTION,
    # the full-screen flashes (the ROM test's result waits from ~75 s)
    'stickup': (real_disk, ['--xl', '--key', '12', '--joy', 'UP:85:0.5'],
                [(80, '#1#roms'), (85, 90, '(ANTIC DMA off)')]),
    # a cartridge in the slot (BASIC): the RAM's line 0 says CART IN WAY on
    # the menu and on the results page; S skips as ever (SKIPPED wins)
    'cartway': (real_disk, ['--xl', '--basic', BASIC, '--slot', '--auto'],
                [(110, ' 0 RAM              CART IN WAY'), (110, '|SPACE/START/]=RUN')]),
    'cartres': (real_disk, ['--xl', '--basic', BASIC, '--slot', '--auto', '--walk', '8'],
                [(40, 70, '0 RAM, BANKS      CART IN WAY')]),
    # (cartskip: S at 10.8 s, t1-skipram's: the flow-first plan's Task 19)
    'cartskip': (real_disk, ['--xl', '--basic', BASIC, '--slot', '--auto', '--kb', 'BE:10.8:1'],
                 [(110, ' 0 RAM              SKIPPED')]),
    # a 130XE (--xe; --xejunk: its extended RAM full of random bytes, as at
    # power-on): found as 128K, the four extended banks tested (BANK 4's
    # line, OK 128K: the page, up from 38.2 s: the 40 s look) and passed; then the
    # menu, its line 0 PASS (from 62.5 s: the 64 s look)
    'xe': (real_disk, ['--xe', '--xejunk', '--auto'],
           [(40, '11|BANK 4     OK   64K'), (40, '12|BANKS 5-8  OK   64K'), (40, ' 0|PASS'),      # (the machine: the old menu's row 22, left of its name)
            (64, ' 0 RAM              PASS'), (64, '|SPACE/START/]=RUN'), (64, '22|XL/XE 128K ')]),      # (the older menu: the machine and all its RAM, mtotal)
    # a stuck bit in an extended bank (--stuck xN: bank N + 5): line 12, BANKS 5-8, is
    # BAD with the bank and the bit, and main RAM's bank 2, whose addresses the extended banks
    # share, still passes, as does bank 4 (the summary is up from 25 s, the menu's piece from 42 s
    # with --auto: the 40 s look). xe-bank7: D2 stuck high in extended bank 2; then the menu's
    # line 0. xe-bank6: D7 stuck low in bank 1. xe-bank8: D0 stuck high in bank 3, the last
    'xe-bank7': (real_disk, ['--xe', '--stuck', 'x2:3:1', '--auto'],
                 [(40, ' 3|BANK 2     OK'), (40, '11|BANK 4     OK   64K'), (40, '12|BANKS 5-8  BAD: BANK 7 BIT 2'),
                  (40, ' 0|FAULT: BANKS 5-8'),
                  (68, ' 0 RAM              fail 7')]),
    'xe-bank6': (real_disk, ['--xe', '--stuck', 'x1:8:0'],
                 [(40, ' 3|BANK 2     OK'), (40, '11|BANK 4     OK   64K'), (40, '12|BANKS 5-8  BAD: BANK 6 BIT 7'),
                  (40, ' 0|FAULT: BANKS 5-8')]),
    # the first extended bank, bank 5, the one xebanks finds the extended
    # RAM by (it wrote $B0 there and wanted it back: a bit stuck opposite
    # to $B0 hid all four banks, ALL PASSED at 21 s). Both ways: xe-bank5,
    # D7 stuck low ($B0 has it set); xe-bank5-hi, D2 stuck high ($B0
    # has it clear)
    'xe-bank5': (real_disk, ['--xe', '--stuck', 'x0:8:0', '--auto'],
                 [(40, ' 3|BANK 2     OK'), (40, '11|BANK 4     OK   64K'), (40, '12|BANKS 5-8  BAD: BANK 5 BIT 7'),
                  (40, ' 0|FAULT: BANKS 5-8'),
                  (66, ' 0 RAM              fail 5')]),
    'xe-bank5-hi': (real_disk, ['--xe', '--stuck', 'x0:3:1'],
                    [(40, ' 3|BANK 2     OK'), (40, '11|BANK 4     OK   64K'), (40, '12|BANKS 5-8  BAD: BANK 5 BIT 2'),
                     (40, ' 0|FAULT: BANKS 5-8')]),
    'xe-bank8': (real_disk, ['--xe', '--stuck', 'x3:1:1'],
                 [(40, ' 3|BANK 2     OK'), (40, '11|BANK 4     OK   64K'), (40, '12|BANKS 5-8  BAD: BANK 8 BIT 0'),
                  (40, ' 0|FAULT: BANKS 5-8')]),
    # The boot disk writes the PIA failsafe too (the flow-first plan's Task
    # 7; the PIA write table, .superpowers/sdd/2026-12-01-flow-first/
    # pia-write-table.md, 3.2): a select fault from power-on, the boot, the
    # RAM piece (RAM16: its boot's piachk), its summary and the loader's
    # chain to the menu's piece (dload.asm's dchain, about 44 s) to 75 s,
    # pb_safe and ctl_safe (carttest.py's: piasafe). The brief's rows were
    # A1 at 0 and A0 at 1 on both resets; re-planned from the table's 3.2:
    # the fault core's reset only, which sim.py starts a disk in
    # (--piareset real refuses a disk: the OS's cold start isn't
    # modelled). On a 6520 with A1 at 0 the XL OS's own PORTB $FF lands in
    # DDRB with the latch at 0 ($C4FA) and switches its ROM out under
    # itself: no disk boots, nothing of the suite's runs; with A0 at 1 its
    # PBCTL $3C reaches CRB before its PORTB $FF, so it leaves the PIA as
    # the core's reset does (the latch $FF, DDRB $FF, CRB $3C): the core's
    # row is that row too. Added: A1 at 1 (every port write in a control
    # register) and A1 at 0 from 0.01 s (-late: after the OS's set-up,
    # PBCTL $3C in force, so a write meant for PBCTL lands in port B's
    # latch). RED on 0.16.5's build: A1 at 1, piachk's P_PIAX put its $55
    # in PACTL and the chain's PORTB $FF went to PBCTL (CB1's interrupt
    # enabled, then cli). Covers, PASS before and after: A1 at 0, A0 at 1
    # and -late; the mutant without piachk's reads first FAILs -late
    **{f'pb-safe-disk-{f}-{v}{late}-{m}': (real_disk, mach + ['--pia' + f, v, '--ctllog'] + at,
                                           [piasafe(0, 75)])
       for f, v, late, at in (('a1', '0', '', []), ('a0', '1', '', []), ('a1', '1', '', []),
                              ('a1', '0', '-late', ['--piaaat', '0.01']))
       for m, mach in (('xl', XL3), ('xe', XE3))},
    # The flow-first plan's Task 19: the boot disk reads a key only once its
    # chip answers (INOK, vars.asm: RAM16's boot's inset, display.asm, after
    # its PIA check; on an 8K machine the menu's piece at its power-on
    # start), and its tests say NOT TESTED with their part out (Task 18's,
    # carried in; test 3 in a piece of its own, CONSOLE: INPUT had no room
    # for both). GTIA out from power-on on an XL/XE: the RAM summary goes on
    # (by 22 s), test 1's result (by 40 s), then 3 (a key every 10 s from 45
    # s: test 1's result, the menu, test 3): TEST 3 NOT TESTED, never
    # PASS (before: the $FF bus read as no key seen, test 3 waited, a fail at
    # best). Not the 400/800: its bus reads the console keys held, and the
    # ROM piece (no room for INOK's reads: build.py's input_report) then
    # holds test 1's result for good (the task's report). Since the three-ways plan's Task 3
    # (ruling T2c-1: GTIA makes the video signal) GTIA out is no picture: no menu, the tests
    # in order, nothing on a screen; SPACE and the stick's right every 10 s (START is GTIA's)
    # go on from each result and answer test 6's questions: the results page reached by 420
    # s, tests 3 and 7 never run, the others all run (controls.py's _nopic, by a peek).
    # si-disk-nogtia-800 (the three-ways plan's Task 7): the 400/800 too, whose bus reads
    # the console keys and fire down for good (sim.py's own 400/800 bus: the address's
    # high byte, $D0; on the random one, BUS800, the ROM piece's raw reads went on by
    # chance): test 1's result is the CONSOLE piece's since then, read by INOK, and no
    # longer holds the run
    **{f'si-disk-nogtia{x}': (real_disk, m + ['--nogtia', '--bss', '0x0800', '--peek', 'E0-F0',
                                              '--kb', ','.join(f'21:{t}:0.3' for t in range(30, 420, 10)),
                                              '--joy', ','.join(f'RIGHT:{t}:0.3' for t in range(35, 420, 10))],
                              [('fnout', 420, functools.partial(_nopic, 420, 0x44))])
       for x, m in (('', XL3), ('-800', []))},
    # ... an input held from power-on (the plan's re-review R1 on a disk; Task 19's review
    # I1, cured by the three-ways plan's Task 7: test 1's result out of the ROM piece, which
    # read every input raw, into the CONSOLE piece): the warning and HELD: on RAM16's screen,
    # the summary goes on by itself (from 48 s, measured), the menu's piece, test 1 (the
    # ROM piece), its result (the CONSOLE piece: from 60 s on the 400/800, 66 s on the
    # XL/XE), which another chip's way at 90 s leaves: the menu, test 1's line set, by 100 s
    # (from 94 s). START held, SPACE goes on; a key (A) held, START; SELECT held, SPACE
    **{f'si-disk-stuck{h}{x}': (real_disk, m + held + on,
                                [(16, f'21|HELD: {name}'), (80, 'TEST 1 '),
                                 (90, 100, '|SPACE/START/]=RUN'), (90, 100, ' 1 ROMS  ')])
       for x, m in (('', []), ('-xl', XL3))
       for h, name, held, on in (('', 'START', ['--con', 'START:0:999'], ['--kb', '21:90:0.3']),
                                 ('-key', 'KEY', ['--kb', '3F:0:999'], ['--con', 'START:90:0.3']),
                                 ('-select', 'SELECT', ['--con', 'SELECT:0:999'], ['--kb', '21:90:0.3']))},
    # ... a good machine (covers): INOK 7 on RAM16 (16K and up) and on an 8K 400/800
    # (RAM8's own start test since the three-ways plan's Task 7; the menu's piece's before)
    **{f'si-disk-good{x}': (real_disk, m + ['--bss', '0x0800', '--peek', 'D7-D7'],
                            [(t, '!HELD:'), inok(t, 0x07)])
       for x, m, t in (('', [], 30), ('-xl', XL3, 30), ('-8k', ['--ram', '0x2000'], 120))},
    # ... the loader's dl_in (review I10): START and fire only while INOK
    # trusts GTIA's port. GTIA out on a 400/800 whose bus varies (BUS800),
    # the menu's piece's first sector failing once (the chain from RAM16's
    # summary by itself, about 44 s): the disk error waits for the key at
    # 60 s (DISK ERROR on row 23; its red is GTIA's, out), never tried
    # again by the bus's random START or fire before it; then the menu's
    # piece loads (test 1's page by 80 s). Since the three-ways plan's Task 3 GTIA out
    # is no picture (ruling T2c-1: no row 23, no page): the error's low tone on POKEY's
    # voice 1 (dload.asm's dl_err) from the failure to the key at 60 s, its one note
    # starting by 58 s and ending within a second of the key (SPACE since the three-ways
    # plan's Task 7: the retry's three ways)
    'si-disk-err-nogtia': (real_disk, ['--emptyread', 'noise', '--floatnoise', '--nogtia',
                                       '--diskerr', '@MENU:1', '--kb', '21:60:0.3'],
                           [('fn', 64, functools.partial(_errwait, 30, 58, 60))]),
    # ... and the keyboard (Task 19's review I2, K): SPACE, the retry's key (the three-ways
    # plan's Task 7), held from power-on (INSTAT bit 0 clear, so the loader's key mask
    # DLOKK is no key's code), the same sector failing once: DISK ERROR (from 46 s,
    # measured) waits for START at 60 s, test 1's page by 80 s (at 70 s); with the mask
    # SPACE's the held key holds dl_wr's wait for its release for good (DISK ERROR still at
    # 80 s)
    'si-disk-err-keyheld': (real_disk, ['--kb', '21:0:999', '--diskerr', '@MENU:1',
                                        '--con', 'START:60'],
                            [(56, 58, 'DISK ERROR'), (80, '#1#roms')]),
    # ... SPACE stuck after the start test (the final review's I6; from 45 s: the chain from
    # RAM16's summary is under way, the sector fails at 46 s): its mask is SPACE's, and the
    # retry's wait for "all let go" (dl_wr) held for good, the retry by itself never reached
    # (DISK ERROR still at 80 s). No such wait now: a SPACE down tries again, the piece loads,
    # test 1's page by 80 s (the keyboard then dropped at the menu's first wait for release,
    # ruling T9b-1)
    'si-disk-err-keystuck': (real_disk, ['--kb', '21:45:999', '--diskerr', '@MENU:1'],
                             [(80, '#1#roms')]),
    # ... and the sticks (the three-ways plan's Task 7: the retry's stick way, each port by
    # its own bit of INSTAT, the mask DLOKS): stick 1's right worn from power-on (held, its
    # contact opening at random: controls.py's WORN), dropped by the start test: the error's
    # tone waits for SPACE at 60 s, never tried again by the bouncing right before it (read
    # ungated, each closing is a new press)
    'si-disk-err-wornstick': (real_disk, ['--joy', 'RIGHT:0:999', '--joybounce', '1:4',
                                          '--diskerr', '@MENU:1', '--kb', '21:60:0.3'],
                              [('fn', 64, functools.partial(_errwait, 30, 58, 60))]),
    # ... and with no way left (ruling T7-1: a disk error is never a dead end): SPACE,
    # START and both sticks' right held from power-on (every group dropped), the same
    # sector failing once: nothing is pressed, the loader tries again by itself within
    # 4.3 s (the OS's frame count's low byte round to 0), test 1's page by 80 s; before, DISK
    # ERROR for good
    'si-disk-err-noway': (real_disk, ['--kb', '21:0:999', '--con', 'START:0:999',
                                      '--joy', 'RIGHT:0:999,S2RIGHT:0:999', '--diskerr', '@MENU:1'],
                          [(80, '#1#roms')]),
    # Test 1's FAIL result on the disk (the CONSOLE piece's report: the three-ways plan's
    # Task 7; the generated walks run on real ROMs, where it passes): sim.py's stand-in
    # ROM, START at the RAM summary (26 s), the result from 43 s, its code played once and
    # the screen silent by 62 s (quiet: no repeat). At 70 s the tones' way: a note starts
    # within 2 s (none in the 6 s before); the flash's: the screen off within 2 s
    **{f't1-fail-{fn}-{w}': (real_disk, ['--xl', '--con', 'START:26' + c, '--kb', '3F:5:0.1' + k] + j, want)
       for fn, ways, want in (('tones', (',SELECT:70:0.5', ',2D:70:0.5', ['--joy', 'DOWN:70:0.5']),
                               [(44, 62, 'TEST 1 fail'), ('fn', 74, functools.partial(_noteat, 64, 70, 72))]),
                              ('flash', (',OPTION:70:0.5', ',38:70:0.5', ['--joy', 'UP:70:0.5']),
                               [(44, 62, 'TEST 1 fail'), (62, 70, '!(ANTIC DMA off)'),
                                (70, 74, '(ANTIC DMA off)')]))
       for w, c, k, j in (('con', ways[0], '', []), ('key', '', ways[1], []), ('s1', '', '', ways[2]))},
    # The boot disk's RAM page, an XL/XE's line 7 (xr.asm's mmu, in RAM16's library; the cartridge's are deadtest.py's
    # op-suite-ram-mmu-*): good; the OS's select stuck (sim.py's --pbstuck: the OS stays in), what it switches not tested;
    # and a 130XE's four banks dead: line 12's, no expansion made of them (xr.asm's rule 3)
    'ram-mmu-ok': (real_disk, ['--xl', '--osrom', OSXL],
                   [(30, " 0|PASS\n"), (30, " 7|MMU        OK\n"), (30, "11|BANK 4     OK   64K\n12|BANKS 5-8  NONE\n13|EXP. RAM   NONE\n")]),
    'ram-mmu-os-in': (real_disk, ['--xl', '--osrom', OSXL, '--pbstuck', '0:1'],
                      [(30, " 0|FAULT: MMU\n"), (30, " 7|MMU        BAD: OS STAYS IN\n"),
                       (30, "11|BANK 4     CAN'T TEST\n12|BANKS 5-8  CAN'T TEST\n13|EXP. RAM   CAN'T TEST\n")]),
    # ... and a 16K 600XL, BASIC in, on a steady bus: its empty $A000 is no game that stays in (op-suite-ram-600xl's)
    'ram-mmu-600xl': (real_disk, ['--xl', '--osrom', OSXL, '--basic', BASIC, '--ram', '0x4000'],
                      [(40, " 0|PASS\n"), (40, " 7|MMU        OK\n"), (40, "11|BANK 4     NONE\n12|BANKS 5-8  NONE\n13|EXP. RAM   NONE\n")]),
    'ram-xe-dead': (real_disk, ['--xe', '--osrom', OSXL] + [x for n in range(4) for b in range(1, 9) for x in ('--stuck', f'x{n}:{b}:0')],
                    [(40, " 0|FAULT: BANKS 5-8\n"), (40, " 7|MMU        OK\n"),
                     (40, "12|BANKS 5-8  BAD: BANK 5 BITS 01234567\n13|EXP. RAM   NONE\n")]),
    # An 8K machine's RAM piece has the start test too (the three-ways plan's Task 7: RAM8
    # in two pieces, its S read by INOK): S held from power-on is a key held (HELD: KEY on
    # the RAM test's row 21), never the skip: its RAM test runs to its summary (before:
    # RAM8 read S raw and skipped, no summary, test 1's page by then)
    'si-disk8-sheld': (real_disk, ['--ram', '0x2000', '--kb', '3E:0:999'],
                       [(30, '21|HELD: KEY'), (30, 'RESULT: ALL RAM PASSED')]),
}


STEP = 2
# each maker's image (what it returns)
IMAGES = {stub_disk: BUILD / 'disktest-stub.atr', real_disk: BUILD / 'diag-disk-fast.atr'}


def built(name):
    """The maker of build/NAME for a generated check: the boot disk's, or one that makes
    nothing (a disk of the set: build.py's own, as it is in build/)."""
    path = BUILD / name
    for make, p in IMAGES.items():
        if p == path:
            return make
    IMAGES[make := lambda: path] = path
    return make


# The three ways (ruling R-3W): the checks tools/controls.py makes from its one table (the
# boot disk, the disk set), each image by its name in build/
import controls   # noqa: E402
_3W = controls.checks('disktest')
assert not set(_3W) & set(CHECKS)
CHECKS.update({n: (built(i), [str(sysrom(x[1:])) if re.fullmatch('@[0-9A-F]{8}', x) else x for x in a], w)
               for n, (i, a, w) in _3W.items()})      # (@CRC: the ROM's file; one()'s @ is a piece's)


def one(name, image, args, want):
    """Run one check on its image and print its block: the misses, counted.
    An option '@PIECE:...' names a piece's first sector (piece_sector), '@PIECE+N:...' the
    one N after it.
    ('fn', time s, f): f(the logged writes); ('fnout', time s, f): f(screens,
    the logged writes, the simulator's output), carttest.py's 'fn' (its
    pb_safe and ctl_safe: the flow-first plan's Task 7)."""
    bad = 0
    fns = [w for w in want if w[0] in ('fn', 'fnout')]
    want = [w if len(w) == 3 else (0, *w) for w in want if w[0] not in ('fn', 'fnout')]
    end = max([t for _, t, _ in want] + [int(-(-w[1] // STEP) * STEP) for w in fns])
    args = [re.sub(r'^@([A-Z0-9]+)(\+\d+)?', lambda m: str(piece_sector(image, m[1]) + int(m[2] or 0)), x)
            for x in args]              # ('@PIECE+N': its sector N on from its first)
    screens, out, died, log = sim(image, args, list(range(STEP, end + 1, STEP)), bool(fns))
    seen = lambda t0, t, text: any(text in sc for at, sc in screens.items() if t0 < at <= t)
    miss = [(t, text) for t0, t, text in want
            if (seen(t0, t, text[1:]) if text.startswith('!') else not seen(t0, t, text))]
    sound = [m for k, _, f in fns for m in (f(log) if k == 'fn' else f(screens, log, out))]
    mute = [ln for ln in out.splitlines() if ln.startswith('POKEY: voice')]
    print(f'{name}: {"PASS" if not miss and not mute and not died and not sound else "FAIL"}')
    for m in sound:
        bad += 1
        print(' ', m)
    for ln in died:                  # a run that didn't go to its end
        bad += 1
        print(' ', ln)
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
