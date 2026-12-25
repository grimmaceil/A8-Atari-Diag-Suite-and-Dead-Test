#!/usr/bin/env python3
"""A cartridge over RAM, and the slot read, in the simulator (tools/sim.py).

  python tools/carttest.py            every check
  python tools/carttest.py rom-dmabus only these
  python tools/carttest.py --jobs N   N checks at once (suitepool.py; without
                                      it, one per core)
  python tools/carttest.py --seeds N  a seed sweep's checks (named ...-sK)
                                      only up to seed N (without it, every
                                      seed)

Each check runs a built image (build/) with the real OS ROM and looks at the
screen every 2 s, as disktest.py does: each text must have been seen by its
time ('!text': never seen by then). Event checks count the writes of a value
to a register (the simulator's --events log) between two times.
"""
import functools
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'build'
TOOLS = ROOT / 'tools'
sys.path.insert(0, str(TOOLS))
import simpool
import suitepool   # noqa: E402
ROMS = Path(os.environ.get('ATARI_SHARE', '//nas/share/ATARI800')) / '_sysroms'  # (ATARI_SHARE: a copy of the share, on a bench machine)


def sysrom(crc):
    """The ROM in ROMS by the CRC32 its name ends with ('... - CRC 0E86D61D.rom')."""
    return next(iter(sorted(ROMS.glob(f'* - CRC {crc}.rom'))), ROMS / f'(no ROM with CRC {crc})')


OS800 = sysrom('0E86D61D')      # 400/800 OS rev B NTSC
OSXL = sysrom('1F9CD270')       # XL/XE OS rev 2
# The machines D3's checks run on (the plan's Check vocabulary): an XL/XE as
# the MiSTer's saved settings had it (64K, XE OS rev 3, $FF on the empty
# bus); the 130XE setting (a random empty bus); a real 400/800's empty bus
# (anything, every read); and four presses of a key ($3F), 5 s apart from 20 s
XL3 = ['--xl', '--osrom', '@29F133F7']
XE3 = ['--xe', '--osrom', '@29F133F7']
BUS800 = ['--emptyread', 'noise', '--floatnoise']
KEYS4 = ['--kb', '21:20:0.2,21:25:0.2,21:30:0.2,21:35:0.2']
# The 8 Mbit's dead test loops on a pass (the flow-first plan's Task 2: its
# pass held 15 s, then the next round, until a fresh press): a check that
# reaches the full diag on a machine that passes presses a key ($3F, 0.1 s)
# inside the first round's hold, GO8M (the plan's C14). T_GO: the hand-over
# when the pass went on by itself (skel-8m's hand-over at 17.44 s on the
# 48K 400/800, the end of its hold, 4.74-17.44 s; the XL/XE's (XL3) hold
# 5.49-18.19 s), less 0.1 s, as the tree's phase 1 plan has it: inside both
# holds. The hand-over is then at 17.35 s on both, and the suite runs
# 0.2-0.3 s slower to its summary than after the pass's own hand-over (the
# key is still down for its first 0.1 s), so the full diag's times on a
# 400/800 are about 0.1 s later than they were, on the XL/XE about 0.55 s
# sooner (the RAM summary's charge at 32.79 s and 37.59 s, ho-none: 32.69
# s and 38.14 s before). Measured on the build of Task 2;
# a task that moves the pass measures it again (the plan's Tasks 2, 16).
# Kokoro's words (task HW) end the pass 0.09 s sooner, 17.35 s and 18.09 s
# (its "dead test" 0.10 s shorter): the key now comes in the 400/800's
# hold's last frame, still seen there (the hand-over at 17.35 s as
# before, measured), so T_GO stays and no suite time moves; a pass a frame
# shorter would need it 0.1 s sooner and the suite's times again. A
# check with a --kb of its own puts GO8M's key in front of its keys (one
# --kb: the simulator takes the last). Re-measured on the flow-first plan's
# Task 16's build (stage A reads every OS chip 16 times: 2.62 s and 3.20 s
# longer): the pass's hold 7.28-20.04 s on the 48K 400/800, 8.60-21.36 s
# on XL3; T_GO is inside both, the hand-over at 17.35 s as before, so no
# suite time moves (test 1's own passes do: T1X, T1XXL).
T_GO = 17.34
GO8M_KEY = f'21:{T_GO}:0.1'
GO8M = ['--kb', GO8M_KEY]
BASIC = sysrom('4BEC4DE2')      # BASIC rev A
LINES_PER_S = 15700
STEP = 2
# The version: build.py's VERSION, the one source (v0.16.N, N the build
# number: the build-number plan), as every title row shows it at its right
VER = re.search(r"^VERSION = '([\d.]+)'", (TOOLS / 'build.py').read_text(encoding='utf-8'),
                re.M).group(1)


def titlerow(title):
    """Row 0 as sim.py's screen shows it (an inverse letter in lower case,
    an inverse blank as #), whole: title, inverse blanks, then the version
    (VER, as 'v0.16.N') ending the row at column 40."""
    v = f'v{VER}'
    return f' 0|{title}{"#" * (40 - len(title) - len(v))}{v}\n'


CART_T = 30                    # s: the 8k RAM tape's results are up by then (13 s)
XEGS32K = 70                    # s: rom-xegs' and rom-xegs-bad's look (the lines up by then:
                                # from 58.9 s since 0.16's Task 5b, the CRC-8 rider; 67.1 s
                                # with the CRC32 twice, Task 5)
NOISE16K = 38                   # s: rom-600xl-noise's (from 29.0 s; 35.9 s before Task 5b)
SLOT32K = 54                    # s: rom-rev4-slot's (from 44.8 s; 51.7 s before Task 5b)
XEGS16K = 42                    # s: rom-xegs-16k's (from 31.1 s; 39.3 s before Task 5b)
DIAGCART_T = 40                 # s: diagcart's (its summary is up from 37.4 s, first at
                                # the 38 s look: this one is the next, and not yet at
                                # 36 s; the dead test's pass holds 15 s: 29.7 s with its
                                # 6 s hold, 24.7 s with none)
T1U = 56                        # s: t1-unstable-os's look (measured below)
T1UB = 68                       # s: t1-unstable-basic's
T1U8 = 10                       # s: rom-8k-unstable's and rom-8k-settle's
T1U32 = 40                      # s: rom-32k-unstable's
T1U16 = 38                      # s: rom-16k-unstable's
T1SK = 47                       # s: t1-skip's press, inside the count (40.8 s to 60.8 s)
T1SKXL = 70                     # s: rep-notice-xl's press, inside the XL/XE's count (XL3:
                                # about 61.5 s to 82.4 s, measured)
T1SKH = 85                      # s: t1-skip-held's look (90 before the signals' Task 13: the
                                # RAM summary's short pass beeps start test 1 4.9 s sooner)
T1SKF = 68                      # s: t1-skip-fire's
T1SKS = 51                      # s: t1-skip-firestuck's START (its count about 43.6-63.6 s)
T1SKT = 70                      # s: t1-skip-startstuck's fire (its count about 62.7-82.7 s;
                                # 62.0-82.0 s before the signals' Task 16b, 66.9-86.9 s and
                                # 75 s before the signals' Task 13)
T1SKD = 60.75                   # s: START down in t1-skip-held and t1-skip-startstuck, just
                                # after test 1 starts by itself (about 60.35 s, its count from
                                # 61.5 s: measured since the flow-first plan's Task 2, the
                                # dead test on by GO8M's key at 17.35 s, not by itself at
                                # 18.19 s; 61.7 s, test 1 at 61.3 s, before it; 61.0 s and
                                # 60.6 s before the signals' Task 16b, whose 24 bytes in bank
                                # 0 put a RAM test loop's branch across a page, ramtest.asm's
                                # mu_w: the summary 0.7 s later on the XL/XE)
T1Q8 = 10                       # s: rom-8k-xl-quick's look (its result from 16.1 s before
                                # 0.16's Task 5b, 12.7 s with the $E000 half only when
                                # shown)
T1U8X = 20                      # s: the 8K ROM tape's XL/XE checks' look
T1C8 = 10                       # s: rom-8k-crc8's end (zero page then; its result from 5.5 s)
T1X, T1XXL = 4.4, 7.0          # s: test 1 longer on the cartridge since the flow-first plan's
                                # Task 16 (the OS read 16 times): a good 400/800's from its page
                                # to its result 21.8 -> 26.2 s, an XL/XE's 22.6 -> 29.6 s (with
                                # BASIC; the 15 more passes of the 16K OS 7.0 s with it or none),
                                # measured: whatever comes after test 1 in a run comes so much later
T1RR = 8                        # s: t1-rerun's T1XXL on the 2 s looks (below)
T1SL = 58                       # s: t1-slow-*'s look on a 400/800 (the flow-first plan's Task
                                # 16: test 1 with every one of its 16 passes made, a good
                                # machine's, from its page at 30.5 s to its result at 56.7 s,
                                # 26.2 s; 21.8 s with two reads, measured)
T1SLX = 74                      # s: t1-slow-xl's (XL3; with BASIC from 42.5 s to 72.1 s, 29.6 s;
                                # 22.6 s with two)
T1S16 = 38                      # s: rom-16k-slow*'s (an XL/XE with BASIC: from 20.3 s to 35.4 s,
                                # 15.1 s; 8.9 s with two)


def crc8(data, c=0xFF):
    """The rider's CRC-8 (t_rom.asm's crcpg, C8RIDE): polynomial $07, the
    high bit first, from $FF, nothing EORed at the end."""
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c << 1 ^ 0x07 if c & 0x80 else c << 1) & 0xFF
    return c


def _crc8s(image, slots, screens, events, out):
    """('fn', ...) the rider's CRC-8s, from zero page at the run's end
    (--bss 0 --peek D4-E7: CRC1, TSCR+$14): slot n's first read at
    CRC1+4n, its second at CRC1+4n+1, each the crc8 of the slot's bytes as
    test 1 reads them. slots: [(n, file, offset, length)], the ROM files
    (a function, for suitepool's processes: functools.partial)."""
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
           open(BUILD / f'{image}.lab', encoding='latin-1')) if len(p) == 3}
    m = re.search(r'BSS \$0000 \+D4: ([0-9A-F ]+)', out)
    if lab.get('CRC1') != 0xD4 or not m:
        return [f"no CRC1 at $D4 (the image's ${lab.get('CRC1', 0):04X}) or no peek in the output"]
    z = [int(x, 16) for x in m.group(1).split()]
    miss = []
    for n, f, off, ln in slots:
        want = crc8(Path(f).read_bytes()[off:off + ln])
        if z[4 * n:4 * n + 2] != [want, want]:
            miss.append(f'slot {n}: CRC1 {z[4 * n]:02X} {z[4 * n + 1]:02X}, the crc8 {want:02X}')
    return miss


def _skipat(t, t1, screens, events, out):
    """('fn', ...) t1-skip's bank: the n of SKIPPED AT BANK n (first seen
    by t1 s) is the counter's last look before the press (t s) or a few
    banks on, and below the last bank (test 1's count, SKBANKS in the
    build's labels: 90 with the chips' bank, test 2's and the dead test's
    speaker bank). (A top-level function, for
    suitepool's processes: functools.partial(_skipat, t, t1).)"""
    last = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
            open(BUILD / 'cart8m-sysa.lab', encoding='latin-1')) if len(p) == 3}['SKBANKS']
    looks = sorted(screens.items())
    before = [int(m.group(1)) for at, sc in looks if at <= t
              for m in [re.search(rf'CHECKING CARTRIDGE: BANK (\d+) OF {last}', sc)] if m]
    after = [int(m.group(1)) for at, sc in looks if t < at <= t1
             for m in [re.search(r'DIAG CART  SKIPPED AT BANK (\d+)', sc)] if m]
    if not before or not after:
        return [f'no counter before {t} s ({before}) or no SKIPPED AT BANK n by {t1} s']
    n = after[0]
    if not before[-1] <= n <= min(before[-1] + 12, last - 1):
        return [f'skipped at bank {n}; the counter was at {before[-1]} before the press']
    return []


def writes(t0, t1, n):
    """('fn', ...): at least n logged register writes from t0 to t1 s (the
    simulator's --events: a write that changes a register it logs, the
    sound's, the colours', the display's): the program is going on, not
    stopped in a loop that writes nothing (a wait that never ends).
    (Shared: deadtest.py's checks use it too.)"""
    return ('fn', t1, functools.partial(_writes, t0, t1, n))


def _writes(t0, t1, n, screens, events, out):
    c = sum(1 for ln, r, v in events if t0 * LINES_PER_S <= ln < t1 * LINES_PER_S)
    return [] if c >= n else [f'{t0}-{t1} s: {c} register writes logged, not {n} or more']


# Port B's pins on an XL/XE, its memory controller (the flow-first plan's
# Task 5): sim.py's pin log, a portb pins: line at power-on (naming the
# machine and the PIA's reset) and one at each change of the pins. (Here
# since Task 7, the suite's boot's checks; deadtest.py imports them.)
PINLOG = re.compile(r'^portb pins: ([\d.]+) s \$([0-9A-F]{2})(.*)$', re.M)
PB_KEEP = {0: 'PB0 (the OS ROM in)', 1: 'PB1 (BASIC out)', 6: "PB6 (the XEGS's game out)",
           7: 'PB7 (the self-test ROM out)'}
PB_XE = {4: "PB4 (the 130XE's CPU on main RAM)", 5: "PB5 (the 130XE's ANTIC on main RAM)"}


def pb_safe(t0, t1):
    """('fn', ...): no PIA write moved an XL/XE's memory controller (the
    flow-first plan's global constraint "every PIA write is failsafe"):
    from t0 to t1 s port B's pins (sim.py's pin log: those in force at t0,
    and each change to t1) keep PB0, PB1, PB6 and PB7 at 1, and on a
    130XE (the log's power-on line names it) PB4 and PB5 too. No pin log
    at all is a miss too: an older sim.py, or a 400/800's run, which has
    none (a check that could never fail)."""
    return ('fn', t1, functools.partial(_pb_safe, t0, t1))


def _pb_safe(t0, t1, screens, events, out):
    log = [(float(t), int(v, 16), rest) for t, v, rest in PINLOG.findall(out)]
    if not log:
        return ["no portb pins: line (sim.py's pin log, an XL/XE's run only): nothing to judge"]
    keep = {**PB_KEEP, **(PB_XE if '130XE' in log[0][2] else {})}
    # the pins in force at t0 (the last change before it), then every
    # change from t0 to t1: several can share a printed time
    span = [x for x in log if x[0] < t0][-1:] + [x for x in log if t0 <= x[0] <= t1]
    for t, v, _ in span:
        low = [name for bit, name in sorted(keep.items()) if not v >> bit & 1]
        if low:
            return [f'{t0}-{t1} s: port B\'s pins ${v:02X} from {max(t, t0):.3f} s: '
                    f'{", ".join(low)} at 0']
    return []


# The PIA's control registers (the flow-first plan's Task 7): sim.py's ctl
# log (--ctllog), a pia ctl: line at power-on and one at each change of
# either, bits 0-5 as written where the PIA decoded the write. The rules
# (the PIA write table, .superpowers/sdd/2026-12-01-flow-first/
# pia-write-table.md, 1.5 and 1.6, the R6520 data sheet's control
# register, pp 6-7; ruling F10): no interrupt enabled, bit 0 (CA1's, CB1's)
# never set, nor bit 3 while bit 5 is clear (CA2's, CB2's, input mode);
# CA2 and CB2 never driven low (bits 5-3 never 100, 101 or 110); an input
# (bits 5-3 000 or 010) only while a probe runs, so it is put back within
# CTL_IN s. (On P_PIAF's bad way nothing read is written back, so a CRB it
# wrote $00 stays an input: the flow-first plan's Task 9 fix round, ruling
# M-a. ctl_safe's runs are select faults and good PIAs: its sel and ok
# ways, which put back.)
CTLLOG = re.compile(r'^pia ctl: ([\d.]+) s CRA \$([0-9A-F]{2}) CRB \$([0-9A-F]{2})', re.M)
CTL_IN = 0.01                   # s: an input mode's longest stay (a probe's: tens of cycles)


def ctl_bad(v):
    """What control register value v (bits 0-5) breaks, in words, or ''."""
    mode = v >> 3 & 7
    return ('an interrupt enabled (bit 0)' if v & 1
            else f'CA2/CB2 driven low (bits 5-3 {mode:03b})' if mode in (4, 5, 6)
            else "CA2/CB2's interrupt enabled (bit 3, bit 5 clear)" if mode in (1, 3) else '')


def ctl_safe(t0, t1):
    """('fn', ...): the PIA's control registers (sim.py's ctl log: those in
    force at t0, each change to t1) keep the rules above from t0 to t1 s;
    an input mode not put back within CTL_IN s is a miss. No ctl log (the
    check gives --ctllog) is a miss too."""
    return ('fn', t1, functools.partial(_ctl_safe, t0, t1))


def _ctl_safe(t0, t1, screens, events, out):
    log = [(float(t), int(a, 16), int(b, 16)) for t, a, b in CTLLOG.findall(out)]
    if not log:
        return ['no pia ctl: line (sim.py --ctllog): nothing to judge']
    # each register's first change from its power-on value (a reset's 0,
    # or A1 at 0 from power-on, which no write can reach, is no probe's)
    moved = [next((x[0] for x in log if x[1 + r] != log[0][1 + r]), None) for r in (0, 1)]
    span = [x for x in log if x[0] < t0][-1:] + [x for x in log if t0 <= x[0] <= t1]
    for i, (t, *regs) in enumerate(span):
        for r, (name, v) in enumerate(zip(('CRA', 'CRB'), regs)):
            why = ctl_bad(v)
            if not why and not v & 0x20 and moved[r] is not None and t >= moved[r]:
                back = next((x[0] for x in span[i + 1:] if x[1 + r] & 0x20), None)
                if (back if back is not None else t1) - max(t, t0) > CTL_IN:
                    why = (f'CA2/CB2 an input (bits 5-3 {v >> 3 & 7:03b}) '
                           + (f'until {back:.3f} s' if back is not None else f'to {t1} s')
                           + f', more than {CTL_IN} s: not a probe\'s, not put back')
            if why:
                return [f'{t0}-{t1} s: {name} ${v:02X} from {max(t, t0):.3f} s: {why}']
    return []


# The suite's boot after the dead test's hand-over (the flow-first plan's
# Task 7): the window starts at sim.py's hand-over at line.
HANDOVER = re.compile(r'^hand-over at ([\d.]+) s', re.M)


def suite_safe(span, t1):
    """('fn', t1, ...): from the dead test's hand-over (sim.py's hand-over
    at line) to span s after, pb_safe and ctl_safe: the suite's boot keeps
    port B's pins and the control registers by the rules whatever select
    fault starts there (sim.py --piaaat ho). No hand-over is a miss. t1:
    the run's end (at least the hand-over + span)."""
    return ('fn', t1, functools.partial(_suite_safe, span))


def _suite_safe(span, screens, events, out):
    m = HANDOVER.search(out)
    if not m:
        return ['no hand-over at line: the suite was never reached']
    t0 = float(m[1])
    return (_pb_safe(t0, t0 + span, screens, events, out)
            + _ctl_safe(t0, t0 + span, screens, events, out))


def chipbank():
    """The cartridge's chips bank (build.py's CHIPBK: test 2's bank since the
    bank-budget study's BB1, system/main.asm's CHIPIN, its label CHIPBANK),
    from build/cart8m-syskb.lab; None with no build."""
    path = BUILD / 'cart8m-syskb.lab'
    if not path.exists():
        return None
    return {p[2].upper(): int(p[1], 16) for p in (ln.split() for ln in
            path.read_text(encoding='latin-1').splitlines()) if len(p) == 3}.get('CHIPBANK')


def bank_safe(bank, t, span, t1):
    """('fn', t1, ...): pb_safe and ctl_safe from the first switch into
    bank (a number, or 'chips': chipbank()) after t s (the cartridge:
    line) to span s after. The window starts 0.01 s after the switch: the
    cartridge: line's times are to 0.01 s, the pin log's to 0.001 s, and a
    switch made on purpose just before the bank (the bank 4 test's last,
    PB0 in, before the chips bank) can share the switch's printed
    hundredth (37.433 s and 37.43 s on XL3, Task 7's build). Never entered by t1 s is a
    miss."""
    return ('fn', t1, functools.partial(_bank_safe, bank, t, span, t1))


def _bank_safe(bank, t, span, t1, screens, events, out):
    b = chipbank() if bank == 'chips' else bank
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    at = next((float(s) for s, n in re.findall(r'([\d.]+) s bank (\d+)', m[1] if m else '')
               if int(n) == b and float(s) >= t), None)
    if at is None or at > t1:
        return [f'by {t1} s: bank {b} never entered after {t} s']
    return (_pb_safe(at + 0.01, at + span, screens, events, out)
            + _ctl_safe(at + 0.01, at + span, screens, events, out))


def chips_safe(t, span, t1):
    """bank_safe for the chips bank: its piachk (common/chipchk.asm, its
    last probe, about 0.1 s in)."""
    return bank_safe('chips', t, span, t1)


CLOCKS = (63921, 15700)         # Hz: POKEY's 64 kHz clock, and its 15 kHz one (AUDCTL bit 0)
FRAME_S = 262 / LINES_PER_S     # s: a frame (NTSC's 262 lines)
NOTE_RUN = 1.5                  # s: notes() runs on past its window, so a note that starts
                                # in it (the closer: 1.2 s) ends inside the run
SIGNALS = BUILD / 'signals.json'    # the checks' expectations (tools/mksignals.py, from
SIGNALS_TXT = ROOT / 'src' / 'common' / 'signals.txt'   # src/common/signals.txt: build.py)
SIG_CODES = [str(i) for i in (*range(1, 15), *range(20, 33))]   # the design's rows
_sig = []                       # (signals.json, read once: sig())


def sig():
    """build/signals.json (tools/mksignals.py, made by build.py from
    src/common/signals.txt: the signals' G11), read once; None with no
    build yet (sig-json then fails, and every check that takes its
    expectations from it: see sig_expand)."""
    if not _sig:
        import json
        _sig.append(json.loads(SIGNALS.read_text(encoding='utf-8')) if SIGNALS.exists() else None)
    return _sig[0]


_NONE = {'notes': [[1, 99.0, 99.0]] * 64, 'speaker': [[1, 99.0, 99.0]] * 64}   # (sig_expand)


def sig_expand(code, prog=None, **params):
    """Code code's expansion in signals.json (a row id of the design's
    "Every code, in one table": its notes, the speaker's, its positions)
    for program prog ('dead', the dead test; 'suite') and the parameters
    (n=2, d=4: the shape's). With prog None, any program's, so long as
    every one that plays it has the same notes. With no signals.json, notes
    no run plays (64 of 1 Hz, 99 s, 99 s of quiet), so the check fails; so
    too for a code whose sound no table makes in this build (its shape
    "(...)") that the file's default plays from one: an alternate the build
    took (notcomplete.v16: row 7 the start-up chirp), whose check then
    fails, and the checks still load."""
    s = sig()
    if s is None:
        return _NONE
    c = s['codes'][str(code)]
    if 'sound' in c:
        if any(t.startswith(f'{code}.') for a in s.get('taken', ())
               for t, _ in s.get('alternates', {}).get(a, ())):
            return _NONE
        raise KeyError(f'code {code}: {c["sound"]}: no table makes it, so it has no notes')
    got = [x for x in c['expand'] if x['params'] == params and prog in (None, x['prog'])]
    if not got or any(x['notes'] != got[0]['notes'] for x in got):
        raise KeyError(f'code {code} {prog or ""} {params}: '
                       + ('no such expansion' if not got else 'the programs differ: say which'))
    return got[0]


def sig_notes(code, prog=None, **params):
    """Code code's notes (sig_expand) as notes() wants them: [(Hz, s, the
    quiet after it s)], from src/common/signals.txt by way of signals.json."""
    return [tuple(x) for x in sig_expand(code, prog, **params)['notes']]


def sig_span(code, prog=None, **params):
    """The same code's length, s: from its first note's start to its last
    one's end (its notes and the quiet between them, as signals.json has
    them), so a check's window can follow the file (a --signals v16 build's
    shorter codes too). 0 for a code with no notes in this build (sig_expand's
    stand-in: its check fails on the notes, not on a run of hours)."""
    e = sig_expand(code, prog, **params)
    if e is _NONE:
        return 0.0
    ns = e['notes']
    return sum(s + q for _, s, q in ns[:-1]) + ns[-1][1]


def sig_audf(name):
    """Element name's AUDF in this build's signals.json (its [elements]
    row, with the alternates the build took): None with no signals.json."""
    s = sig()
    return s['elements'][name]['audf'] if s else None


def sig_sound(code):
    """Code code's sound where no table makes it in this build (its shape
    "(...)": the sound's words), else None: so a check can expect v0.16's
    sound where an alternate took the new one out (notcomplete.v16: row 7
    the start-up chirp)."""
    s = sig()
    return s['codes'][str(code)].get('sound') if s else None


def sig_speaker(code, prog='dead', **params):
    """The same code's beeps on the console speaker: [(Hz, s, the quiet
    after it s)]: the dead test's speaker loop's (POKEY out; the notes it
    has a tone for), or the suite's (every note at its one pitch)."""
    return [tuple(x) for x in sig_expand(code, prog, **params)['speaker']]


def sig_beeps(code, prog='dead', **params):
    """The speaker's beeps (sig_speaker) by pitch, as deadtest.py's beeps()
    wants them: {Hz: count}."""
    out = {}
    for hz, _, _ in sig_speaker(code, prog, **params):
        out[hz] = out.get(hz, 0) + 1
    return out


def _several(code, faults, prog, take=()):
    """Code code played with several faults at once (a row whose shape has
    {...}: the suite plays each fault's part of it in turn, the rest once),
    as tools/mksignals.py plays it for G2: its expansion, {'notes',
    'speaker'}, from src/common/signals.txt with the alternates this build
    took (signals.json's taken: sig-json checks the file is the build's),
    and those in take too. None with no signals.json."""
    s = sig()
    if s is None:
        return None
    import mksignals
    m = mksignals.read(take=set(s['taken']) | set(take))
    fm = [f for f in m['codes'][str(code)]['forms'] if f[0] == prog]
    if not fm:
        raise KeyError(f'code {code}: no {prog} shape')
    return mksignals.play(mksignals.flat(fm[0][2], faults, f'(code {code})'), prog,
                          m['elements'], m['gaps'], f'(code {code})')


def sig_items(code, faults, prog='suite'):
    """Code code's notes for several faults played together:
    [(Hz, s, the quiet after it s)], in the order the faults are given
    (rising: the order the suite plays them). The suite's default plays
    each fault an item with its own closer (G13: the doom once, then for
    each its where, what and closer); an alternate's shape may group them
    (grouping.v16: a bank's bits one item). faults: [{n: 3, d: 4}, ...].
    (With no signals.json: _NONE's notes, so the check fails.)"""
    e = _several(code, faults, prog)
    return [tuple(x) for x in (e or _NONE)['notes']]


def sig_speaker_items(code, faults, prog='suite'):
    """The same (sig_items) on the console speaker: its beeps."""
    e = _several(code, faults, prog)
    return [tuple(x) for x in (e or _NONE)['speaker']]


# The alternates that take the suite's codes back to v0.16's code, to the
# table unit (the design's "Every code" As built, Task 16a): what an image
# or piece build.py gives V16CODES (no room) plays, with the table's other
# values (the closer, the gap after doom, the pass beep) as the build has them
V16CODES_ALTS = ('grouping.v16', 'chipcodes.v16', 'final.v16')


def sig_items_v16codes(code, faults, prog='suite'):
    """Code code's notes for several faults (sig_items) as a V16CODES image
    plays them: v0.16's code with this build's table (V16CODES_ALTS taken)."""
    e = _several(code, faults, prog, V16CODES_ALTS)
    return [tuple(x) for x in (e or _NONE)['notes']]


def _sigjson(screens, events, out):
    """('fn', ...) sig-json: build/signals.json is there, made from
    src/common/signals.txt as it is now (its md5), and holds every code row
    of the design's table, 1-14 and 20-32, each with its columns, and the
    rows a table plays (not "(...)" or "-") expanded to notes."""
    import hashlib
    import json
    if not SIGNALS.exists():
        return [f'no {SIGNALS.relative_to(ROOT)} (tools/mksignals.py --json: build.py)']
    s = json.loads(SIGNALS.read_text(encoding='utf-8'))
    miss = []
    if s.get('source_md5') != hashlib.md5(SIGNALS_TXT.read_bytes()).hexdigest():
        miss.append('signals.json is not made from signals.txt as it is now (its md5 differs)')
    codes = s.get('codes', {})
    for c in SIG_CODES:
        row = codes.get(c)
        if row is None:
            miss.append(f'no code row {c}')
            continue
        lack = [k for k in ('meaning', 'shape', 'status', 'part', 'phrase', 'screen', 'serial',
                            'images', 'expand') if k not in row]
        if lack:
            miss.append(f'code {c}: no {", ".join(lack)}')
        elif row['shape'] not in ('-',) and not row['shape'].startswith('(') and (
                not row['expand'] or not all(x['notes'] for x in row['expand'])):
            miss.append(f'code {c}: its shape {row["shape"]!r} has no notes')
    return miss


def voice1_notes(events):
    """POKEY voice 1's notes in the simulator's --events log: [(start s,
    Hz, length s)]. A note goes on with a write of AUDC1 that gives voice
    1 a volume (bits 0-3) as a tone (bit 4, volume only, clear: not the
    words' samples) while it was off, and goes off with the next write of
    AUDC1 that doesn't. Its pitch is AUDF1's at AUDCTL bit 0's clock (64
    kHz, or 15 kHz), f = clock / 2(AUDF1 + 1), both as they are when it
    goes on (sim.py logs a register write only when it changes the
    register: each is its last logged value). A note still on at the
    log's end has the length None. (deadtest.py's voice1, ruling R54's
    count, is its first form.)"""
    f, ctl, on, out = 0, 0, None, []
    for ln, r, v in events:
        if r == 0xD200:
            f = v
        elif r == 0xD208:
            ctl = v
        elif r == 0xD201:
            tone = v & 0x0F and not v & 0x10
            if tone and on is None:
                on = (ln, CLOCKS[ctl & 1] / (2 * (f + 1)))
            elif not tone and on is not None:
                out.append((on[0] / LINES_PER_S, on[1], (ln - on[0]) / LINES_PER_S))
                on = None
    if on is not None:
        out.append((on[0] / LINES_PER_S, on[1], None))
    return out


def notes(t0, t1, want, quiet=False):
    """('fn', ...): voice 1's notes (voice1_notes) that start from t0 to t1
    s are want's, [(Hz, s)] (sig_notes' (Hz, s, quiet after): its quiet
    looked at only with quiet), in order: as many, each within 5% of its
    Hz and 2 frames of its length (the run goes on NOTE_RUN s past t1, so
    the last one ends in it); with quiet, the quiet from each note's end
    to the next one's start too, within 2 frames (the gaps: in fours, 0.6
    s after each four, 1.4 s between where and what: G5, G6), but the
    last one's. (Shared: deadtest.py's checks use it too.)"""
    return ('fn', t1 + NOTE_RUN, functools.partial(
        _notes, t0, t1, tuple((w[0], w[1]) for w in want),
        tuple(w[2] for w in want[:-1]) if quiet else None))


def _fmtnotes(ns):
    return ', '.join(f'({hz:.0f}, {"held" if n is None else f"{n:.2f}"})' for hz, n in ns) or 'none'


def _notes(t0, t1, want, quiet, screens, events, out):
    got = [(t, hz, n) for t, hz, n in voice1_notes(events) if t0 <= t < t1]
    ns = [(hz, n) for _, hz, n in got]
    if not (len(ns) == len(want) and all(abs(hz / wh - 1) <= 0.05 and n is not None
                                         and abs(n - wn) <= 2 * FRAME_S
                                         for (hz, n), (wh, wn) in zip(ns, want))):
        return [f'{t0}-{t1} s: the notes {_fmtnotes(ns)}, not {_fmtnotes(want)}']
    if quiet is not None:
        q = [b[0] - a[0] - a[2] for a, b in zip(got, got[1:])]
        if any(abs(x - w) > 2 * FRAME_S for x, w in zip(q, quiet)):
            return [f'{t0}-{t1} s: the quiet after each note '
                    f'{", ".join(f"{x:.2f}" for x in q)} s, not '
                    f'{", ".join(f"{w:.2f}" for w in quiet)}']
    return []


def notegap(t0, t1, i, secs):
    """('fn', ...): the quiet from the end of voice 1's note i (of the
    notes that start from t0 to t1 s, voice1_notes, counted from 0) to the
    start of the next is secs, within 2 frames."""
    return ('fn', t1 + NOTE_RUN, functools.partial(_notegap, t0, t1, i, secs))


def _notegap(t0, t1, i, secs, screens, events, out):
    got = [(t, n) for t, hz, n in voice1_notes(events) if t0 <= t < t1]
    if len(got) < i + 2 or got[i][1] is None:
        return [f'{t0}-{t1} s: {len(got)} notes, not a note {i} that ends and one after it']
    q = got[i + 1][0] - got[i][0] - got[i][1]
    return [] if abs(q - secs) <= 2 * FRAME_S else [
        f'{t0}-{t1} s: {q:.3f} s of quiet after note {i}, not {secs:.3f} s']


@functools.lru_cache(maxsize=None)
def wordbanks():
    """The 8 Mbit cartridge's word banks (build/ridbanks.asm's RIDWB on,
    RIDWN of them); none without that file."""
    try:
        syms = dict(ln.split()[::2] for ln in (BUILD / 'ridbanks.asm').read_text(
            encoding='latin-1').splitlines() if len(ln.split()) == 3 and ln.split()[1] == '=')
    except FileNotFoundError:
        return frozenset()
    return frozenset(range(int(syms['RIDWB']), int(syms['RIDWB']) + int(syms['RIDWN'])))


def spkevents(events):
    """events less the console speaker's writes the words make (the
    flow-first plan's Task 12, F7: the word player writes each sample's top
    bit to CONSOL too): every CONSOL write while a word bank is in (sim.py's
    $D500 events, a bank switched in; wordbanks()), so that sim.py's
    speaker() finds the beeps alone."""
    words, inw, out = wordbanks(), False, []
    for e in events:
        if e[1] == 0xD500:
            inw = e[2] in words
        elif not (inw and e[1] == 0xD01F):
            out.append(e)
    return out


def spknotes(t0, t1, want):
    """('fn', ...): the speaker's beeps that start from t0 to t1 s (sim.py's
    speaker()) are want's, [(Hz, s, the quiet after it s)] (sig_speaker's),
    in order: as many, each within 6% of its Hz (as beeps()) and 2 frames
    of its length, and the quiet from each one's end to the next one's
    start within 2 frames, but the last one's (the order and the lengths
    that beeps() doesn't look at: in fours, the gaps, G5 and G6)."""
    return ('fn', t1 + NOTE_RUN, functools.partial(_spknotes, t0, t1,
                                                            tuple(map(tuple, want))))


def _spknotes(t0, t1, want, screens, events, out):
    import sim
    got = [(t / 1000, f, n / 1000) for t, n, f in sim.speaker(spkevents(events)) if t0 * 1000 <= t < t1 * 1000]
    fr = 2 * FRAME_S
    ok = len(got) == len(want) and all(
        abs(f / wh - 1) <= 0.06 and abs(n - wn) <= fr for (_, f, n), (wh, wn, _) in zip(got, want))
    q = [b[0] - a[0] - a[2] for a, b in zip(got, got[1:])]
    if ok and all(abs(x - w[2]) <= fr for x, w in zip(q, want)):
        return []
    fmt = lambda xs: ', '.join(f'({f:.0f}, {n:.2f})' for f, n in xs) or 'none'
    return [f'{t0}-{t1} s: the speaker beeped {fmt((f, n) for _, f, n in got)}, quiet '
            f'{", ".join(f"{x:.2f}" for x in q)}; not {fmt((f, n) for f, n, _ in want)}, quiet '
            f'{", ".join(f"{w[2]:.2f}" for w in want[:-1])}']


TICK_S = 0.01                   # s: a tick or a click on the speaker is a burst no longer


def spkticks(t0, t1, n, span):
    """('fn', ...): the console speaker's ticks (or clicks) that start from
    t0 to t1 s are n: bursts of its bit flipped four times or more (sim.py's
    speaker(): a click of one or two flips isn't heard as one), each at most
    TICK_S long, from the first's start to the last's end at most span s
    (the fixed signals the speaker plays too since the signals' Task 16b:
    the chirp's three ticks, the typing's nine clicks)."""
    return ('fn', t1 + NOTE_RUN, functools.partial(_spkticks, t0, t1, n, span))


def _spkticks(t0, t1, n, span, screens, events, out):
    import sim
    got = [(t / 1000, m / 1000) for t, m, _ in sim.speaker(spkevents(events)) if t0 * 1000 <= t < t1 * 1000]
    ok = (len(got) == n and all(m <= TICK_S for _, m in got)
          and got[-1][0] + got[-1][1] - got[0][0] <= span)
    gave = ', '.join(f'{t:.3f} s {m * 1000:.1f} ms' for t, m in got) or 'nothing'
    return [] if ok else [f'{t0}-{t1} s: the speaker gave {gave}; not {n} ticks of '
                          f'{TICK_S * 1000:.0f} ms at most within {span} s']


def spkaspokey(t0, t1):
    """('fn', ...): POKEY voice 1's notes that start from t0 to t1 s
    (voice1_notes) are on the console speaker too: a beep (sim.py's
    speaker()) for each, starting and ending within 2 frames of it, its
    pitch within 6% of the note's (as spknotes); at least one note."""
    return ('fn', t1 + NOTE_RUN, functools.partial(_spkaspokey, t0, t1))


def _spkaspokey(t0, t1, screens, events, out):
    import sim
    ns = [(t, hz, n) for t, hz, n in voice1_notes(events) if t0 <= t < t1]
    bs = [(t / 1000, f, m / 1000) for t, m, f in sim.speaker(spkevents(events)) if t0 * 1000 <= t < t1 * 1000]
    fr = 2 * FRAME_S
    ok = ns and len(ns) == len(bs) and all(
        n is not None and abs(bt - t) <= fr and abs(bt + bn - t - n) <= fr
        and abs(bf / hz - 1) <= 0.06
        for (t, hz, n), (bt, bf, bn) in zip(ns, bs))
    fmt = lambda xs: ', '.join(f'{t:.2f} s {hz:.0f} Hz {"held" if n is None else f"{n:.2f} s"}'
                               for t, hz, n in xs) or 'none'
    return [] if ok else [f'{t0}-{t1} s: POKEY {fmt(ns)}; the speaker {fmt(bs)}']


def membss0():
    """diag-16k-memtest's own BSS page as it starts (copy A's BSS label; 0 with no build yet)."""
    path = BUILD / 'diag-16k-memtest.lab'
    return next((int(p[1], 16) for p in (ln.split() for ln in path.read_text(encoding='latin-1').splitlines())
                 if len(p) == 3 and p[2] == 'BSS'), 0) if path.exists() else 0


def cmembss0():
    """The cartridge's long test's own BSS page as it starts (diag-memtest-cart's BSS label)."""
    path = BUILD / 'diag-memtest-cart.lab'
    return next((int(p[1], 16) for p in (ln.split() for ln in path.read_text(encoding='latin-1').splitlines())
                 if len(p) == 3 and p[2] == 'BSS'), 0) if path.exists() else 0


def membss(xl):
    """diag-16k-memtest's copy B's BSS page, where the long test runs from
    at a pass's end (BOUNCE: copy A's BSS label plus the distance to copy B,
    BOFF pages on a 400/800 (MACHINE 0), BOFFXL on an XL/XE), from the
    build's labels; 0 with no build yet (a check then peeks the wrong page
    and fails). (Read as the checks' table is made, as deadtest.py's
    chipbank().)"""
    path = BUILD / 'diag-16k-memtest.lab'
    if not path.exists():
        return 0
    text = path.read_text(encoding='latin-1')
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in text.splitlines()) if len(p) == 3}
    boff = int(re.search(r' -d:BOFF=\$([0-9A-Fa-f]+)', text)[1], 16)
    return lab['BSS'] + 256 * (lab['BOFFXL'] if xl else boff)


def _rcleared(screens, events, out):
    """('fn', ...) mem-*-retest: the long test's results and first errors,
    BSS $40-$CD (BADMASK, ECNTLO/HI, EADRLO/HI, EWROTE, EREAD, MBAD,
    AIABAD: up to INSTAT, $CE, the boot's input status, kept as PIABAD
    after it: the three-ways plan's Task 2b; $40-$CE before it), all 0 at
    the run's end (the check gives --bss, copy B's page, membss(), and
    --peek 40-CD)."""
    m = re.search(r'^BSS \$([0-9A-F]{4}) \+40:((?: [0-9A-F]{2})+)', out, re.M)
    if not m or len(m[2].split()) != 0x8E:
        return ['no peek of BSS $40-$CD in the output (--bss, --peek 40-CD)']
    bad = [f'+{0x40 + i:02X} ${v}' for i, v in enumerate(m[2].split()) if v != '00']
    return [f'BSS ${m[1]}: {len(bad)} of $40-$CD not 0 at the end: '
            + ', '.join(bad[:12]) + (' ...' if len(bad) > 12 else '')] if bad else []


def imgbss(stem):
    """An image's BSS page from the build's labels (the 32k+ tape: in its
    image, ONE32's BSS label); 0 with no build yet (a check then peeks the
    wrong page and fails), as membss()."""
    path = BUILD / f'{stem}.lab'
    if not path.exists():
        return 0
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
           path.read_text(encoding='latin-1').splitlines()) if len(p) == 3}
    return lab.get('BSS', 0)


def inok(t, want):
    """('fn', t, f): INOK (vars.asm: BSS $D7) at the run's end is want (the
    flow-first plan's Tasks 17, 19: bit 0 the keyboard, 1 the console keys
    and fire, 2 the sticks; 3-7 held at the boot). The check gives --bss
    and --peek D7-D7."""
    return ('fn', t, functools.partial(_inok, want))


def _inok(want, screens, events, out):
    m = re.search(r'^BSS \$([0-9A-F]{4}) \+D7: ([0-9A-F]{2})', out, re.M)
    if not m:
        return ['no peek of BSS $D7 in the output (--bss, --peek D7-D7)']
    return [] if int(m[2], 16) == want else [f'INOK ${m[2]} at the end, not ${want:02X}']


def notes_span(want):
    """A run of notes' length, s, from its first's start to its last's
    end ([(Hz, s, the quiet after it s)], sig_notes' or sig_items'): so a
    window can follow the file."""
    return sum(s + q for _, s, q in want[:-1]) + want[-1][1] if want else 0.0


# The suite's many-item codes (the signals' Task 16a), from the file:
# rep-items-3's bank 3 D4, D5, D6; rep-items-cap's first round, banks 3, 5,
# 6, 7 D4 (bank 8's, the fifth, waits for the screen); rep-final-banks'
# final, banks 2 and 3. RICAP: rep-items-cap's doom, s (measured)
RI3 = sig_items(20, [dict(n=3, d=d) for d in (4, 5, 6)]) if sig() else []
RIC = sig_items(20, [dict(n=n, d=4) for n in (3, 5, 6, 7)]) if sig() else []
RFB = sig_items(31, [dict(n=2), dict(n=3)]) if sig() else []
RMRAM = sig_items(20, [dict(n=2, d=4)]) if sig() else []
RMFINAL = sig_items(31, [dict(n=2)]) + sig_notes(29, 'suite')[len(sig_notes(5)):] if sig() else []
#                                 (rm-ram's final: bank 2, then GTIA's code after the one doom)
RICAP = 71.4                    # (72.1 before the signals' Task 16b, which moved the RAM
                                # test's code: its loops' page crossings)


# name: (image in build/, simulator options ('@BASIC': the BASIC ROM),
#        [(time s, text) | (after s, time s, text) |
#         ('ev', from s, to s, register, value, 'min'|'max', count)])
CHECKS = {
    # the build number (the build-number plan's Task 1): the suite's title
    # bar ends with the version, build.py's VERSION (V0.16.N), where the
    # title leaves room (the cartridge's summary, after the dead test's
    # pass); and the longest titles (a 16K tape's: test 3's, 35 columns
    # with its prefix) leave the version out, the title whole (row 0 ends
    # after it): screen.asm's VERLEN, 7 (8 with two digits after the
    # second point)
    'suite-title-ver': ('diag-cart-8mbit.car', GO8M, [(40, titlerow('#diag-cart##summary'))]),
    'suite-title-long': ('diag-16k-02-system.cas', ['--xl', '--kb', '1A:20:0.3'],
                         [(24, ' 0|#diag-16k-02-system##3#console#keys\n')]),
    # test 1 on a 40K 800 with nothing in the slot, the bus reading $00
    # while the screen is on: BASIC NONE, not UNKNOWN (review item 2)
    'rom-dmabus': ('diag-8k-02-rom.cas', ['--ram', '0xA000', '--dmabus', '--auto'],
                   [(38, 'BASIC      NONE'), (38, '!BASIC      unknown')]),
    # a real BASIC cartridge is still read: a 400/800, an XL/XE's slot
    'rom-cart800': ('diag-8k-02-rom.cas', ['--basic', '@BASIC', '--auto'],
                    [(38, 'BASIC      REV A'), (38, 'RAM 40K')]),
    'rom-slotxl': ('diag-8k-02-rom.cas', ['--xl', '--basic', '@BASIC', '--slot', '--auto'],
                   [(38, 'BASIC      REV A'), (38, 'RAM 56K')]),
    'rom-builtin': ('diag-8k-02-rom.cas', ['--xl', '--basic', '@BASIC', '--auto'],
                    [(38, 'BASIC      REV A'), (38, 'RAM 64K')]),

    # the long test on a 130XE whose screen fell back to $7C00 ($2A00-$3FFF
    # bad: from the page above TSTART, both of the screen's first candidates,
    # SCR1 $2C00 and $3C00; $2800 before the flow-first plan's Task 19 made
    # the image two pages longer, its BSS page at $2800, which the fault then
    # hit: the build's TSTART-1 is BSS): only the injected B1 fault, no B8
    # (review item 1). Slow: ~4 min.
    'mem-xe-scr7c': ('diag-16k-memtest.cas', ['--xe', '--stuck', '2B00-4000:1:1'],   # (Task 9b: BSS at $2A00 now, the image longer since Task 6: TSTART $2B00)
                     [(198, 'PASSES 1'), (198, 'B1 D0'), (198, '!B8 ')]),
    # Ruling T9b-2 (2026-12-21): the long test's own BSS page (the page above
    # its image: membss0) with a bit stuck: the tape's RAM halt (signals.txt's
    # row 11: red, POKEY's 220 Hz, AUDF1 144, on and off) from its start,
    # never a pass counted. BASE: it hung silent in its first call back
    # through the page (Task 9b's mem-xe-scr7c at $1CC2): no red, no tone
    'mem-bss-bad': ('diag-16k-memtest.cas',
                    ['--stuck', '%04X-%04X:1:1' % (membss0(), membss0() + 0x100)],
                    [('ev', 0, 20, 0xD01A, 0x34, 'min', 1), ('ev', 0, 20, 0xD200, 144, 'min', 1),
                     ('ev', 0, 20, 0xD201, 0xA8, 'min', 3), (20, '!PASSES 1')]),
    # ... ruling FW-2: the cartridge's long test too. Its BSS page's bit
    # sticks from 55 s, after the suite's RAM test (--stuckat; the suite's
    # font copy is in that RAM, so its text is unreadable from then: the walk
    # by keys at their times, not by the screen: SPACE at 80 s from test 1's
    # result, up from 72 s, to the menu, 9 at 84 s): the same halt as the
    # long test starts, never a pass counted
    'mem-bss-bad-cart': ('diag-cart-8mbit.car',
                         ['--kb', f'{GO8M_KEY},21:80,30:84', '--stuck',
                          '%04X-%04X:1:1' % (cmembss0(), cmembss0() + 0x100), '--stuckat', '55'],
                         [('ev', 84, 100, 0xD01A, 0x34, 'min', 1), ('ev', 84, 100, 0xD200, 144, 'min', 1),
                          ('ev', 84, 100, 0xD201, 0xA8, 'min', 3), (100, '!PASSES 1')]),
    # the long test on a 16K 600XL (no RAM under the OS): it runs (item 3)
    'mem-600xl': ('diag-16k-memtest.cas', ['--xl', '--ram', '0x4000'],
                  [(60, 'PASSES 1'), (60, '!B4 ')]),

    # the RAM test with a cartridge over RAM (a 48K 800, BASIC in): the
    # warning (nine white clicks) before the test, bank 3 CART IN WAY, the
    # line, and never the green charge (C_GREEN, C_GFLASH)
    'ram8k-cart800': ('diag-8k-01-ram.cas', ['--basic', '@BASIC'],
                      [('ev', 0, 6, 0xD01A, 0x0E, 'min', 9),
                       ('ev', 0, 6, 0xD201, 0x0F, 'min', 9),
                       (CART_T, 'BANK 3 $8000-$BFFF  CART IN WAY'),
                       (CART_T, 'CARTRIDGE IN: $A000-$BFFF NOT TESTED'),
                       ('ev', 0, CART_T, 0xD01A, 0xCC, 'max', 0)]),
    # stage 2's summary (the 16k RAM tape): bank 3 CART IN WAY, the line in
    # place of ALL PASSED (the next tape still named), the white ending
    'ram16k-cart800': ('diag-16k-01-ram.cas', ['--basic', '@BASIC'],
                       [('ev', 0, 6, 0xD01A, 0x0E, 'min', 9),
                        (40, '5 BANK 3 $8000-$BFFF      CART IN WAY'),
                        (40, 'CARTRIDGE IN: $A000-$BFFF NOT TESTED'),
                        (40, 'NEXT: DIAG-16K-02-SYSTEM'), (40, '!ALL PASSED'),
                        ('ev', 0, 40, 0xD01A, 0xCC, 'max', 0)]),
    'ram16k-slotxl': ('diag-16k-01-ram.cas', ['--xl', '--basic', '@BASIC', '--slot'],
                      [('ev', 0, 6, 0xD01A, 0x0E, 'min', 9),
                       (50, '5 BANK 3 $8000-$BFFF      CART IN WAY'),
                       (50, '!ALL PASSED'), (50, '!FIX THIS FIRST'),
                       ('ev', 0, 50, 0xD01A, 0xCC, 'max', 0)]),
    # the 8k RAM tape's stage 2 (its own copy of the library; the tape's part 3 since the
    # three-ways plan's Task 8), SPACE, the go-on's key, at 20 s
    'ram8k-part2': ('diag-8k-01-ram.cas', ['--basic', '@BASIC', '--kb', '21:20:0.25'],
                    [(140, '5 BANK 3 $8000-$BFFF      CART IN WAY'),
                     (140, 'CARTRIDGE IN: $A000-$BFFF NOT TESTED'),
                     (140, 'NEXT: DIAG-8K-02-ROM'), (140, '!ALL PASSED'),
                     ('ev', 0, 140, 0xD01A, 0xCC, 'max', 0),
                     # (the block in low RAM as it loaded stage 1, through the RAM test and
                     # stage 2's load: sim.py's "low block:" line)
                     ('out', 'low block: intact', 140)]),
    # ... on a 48K 400/800, R at stage 2's summary (SPACE at stage 1's result, 113 s; the
    # summary from 215.8 s; the times here from the program's start, PARTOFF below): its
    # tests again (the loader area's march) and the summary again, the same machine and none
    # failed. RED before Task 9b: entry2 took stage 1's page over again after the loader
    # area's march had filled it with $1B: FOUND: XL/XE  RAM 27K  PAL, FAILURES: 9 (a page of
    # $1B's read as the results); it keeps a copy now (S1KEEP)
    'ram8k-again': ('diag-8k-01-ram.cas', ['--kb', '21:17.6:0.3,28:129.6:0.3'],
                    [(130.1, 136.6, '#loader#area'), (136.6, 'FOUND: 400/800  RAM 48K  NTSC'),
                     (136.6, 'FAILURES: 0'), (136.6, 'ALL PASSED'), (129.6, 139.6, '!XL/XE')]),
    # part-alone-*: a later part's own file booted by itself (its header is a boot's: the OS
    # loads it). The block in low RAM is not there: the bad load's code, one long beep and
    # the closer, round after round (p2entry.asm; the three-ways plan's Task 8, the review's
    # I2: before, a jump into RAM the OS had cleared, no sound, no colour)
    **{f'part-alone-{n}': (f'diag-8k-{n}.cas', [], [('out', 'code: L1 E | L1 E', 20)])
       for n in ('01-ram-part2', '01-ram-part3', '02-rom-part2', '03-input-part2', '04-ports-part2',
                 '06-video-part2', 'memtest-part2')},
    # a fault wins: FIX THIS FIRST, red, and no white ending (only the
    # warning's nine clicks)
    'ram16k-fault': ('diag-16k-01-ram.cas', ['--basic', '@BASIC', '--stuck', '2:5:0'],
                     [(40, 'FIX THIS FIRST'), ('ev', 0, 40, 0xD01A, 0x0E, 'max', 9),
                      ('ev', 0, 40, 0xD01A, 0x34, 'min', 1)]),
    # R at the summary: the RAM test again, the warning again, the same end
    'ram16k-retest': ('diag-16k-01-ram.cas', ['--basic', '@BASIC', '--kb', '28:30:0.3'],
                      [(31, 40, 'ram#test'), ('ev', 31, 40, 0xD01A, 0x0E, 'min', 9),
                       (40, 70, 'CARTRIDGE IN: $A000-$BFFF NOT TESTED')]),
    # the 32k+ tape's results page (8 on its menu): line 0 CART IN WAY, the
    # string from tape 1's library. By presses, not --auto: --auto leaves the
    # page about a second after it shows, so a 2 s look caught it or not by
    # where test 1's end fell (0.16's Task 5b, test 1 sooner: not). START at
    # the RAM summary (up by 19 s) starts test 1; START at 44 leaves its
    # result (it waits: ANY OTHER KEY=MENU); 8 at 48: the page, up from 49 s
    '32k-cartres': ('diag-32k-xl-xe.cas', ['--xl', '--basic', '@BASIC', '--slot',
                                           '--con', 'START:22,START:44', '--kb', '35:48:0.3'],
                    [(44, 48, ' 0 RAM              CART IN WAY'),
                     (48, 56, '0 RAM, BANKS      CART IN WAY')]),
    # test 1 names a replacement OS (inverse) and still shows its OS line;
    # on the 32k+ tape (the full list: the 8K ROM tape leaves out the
    # XL/XE replacements, NOXLREPL); a 400/800 Rev B PAL is on the 8K tape.
    # START at the RAM summary (up by 21 s), not --auto: test 1's fault
    # then waits for a key, its page up from 36 s (--auto pressed on at
    # once, leaving the page about 1 s between two 2 s looks)
    'rom-replxl': ('diag-32k-xl-xe.cas', ['--xl', '--osrom', '@BFA09B66', '--con', 'START:22'],
                   [(38, 'OS XL/XE   omnimon#xl'), (38, '!GAME  ')]),
    # test 1 on an XE Game System (sim.py's --xegs): the tapes with room
    # for it read the game too (PORTB bit 6 = 0, BASIC out): the 32k+ tape
    # (after its RAM test, by itself: the lines at the XEGS32K s look) and
    # the 16k system tape (START at its menu at 20 s: at the XEGS16K s
    # look; nothing has written to its RAM at $A000, all $00 as the game's
    # first 2K is). The 8K ROM tape has no room: no game line
    'rom-xegs': ('diag-32k-xl-xe.cas', ['--xegs', '--osrom', '@D50260D1'],
                 [(XEGS32K, 'OS XL/XE   REV 4             $1EAF4002'),
                  (XEGS32K, 'BASIC      REV C             $7D684184'),
                  (XEGS32K, 'GAME       MISSILE COMMAND   $BDCA01FB'),
                  (XEGS32K, 'TEST 1 PASS')]),
    'rom-xegs-16k': ('diag-16k-02-system.cas', ['--xegs', '--osrom', '@D50260D1',
                                                '--con', 'START:20'],
                     [(XEGS16K, 'BASIC      REV C             $7D684184'),
                      (XEGS16K, 'GAME       MISSILE COMMAND   $BDCA01FB'),
                      (XEGS16K, 'TEST 1 PASS')]),
    'rom-xegs-bad': ('diag-32k-xl-xe.cas', ['--xegs', '--osrom', '@D50260D1',
                                           '--gamepoke', 'B000=00'],
                     [(XEGS32K, 'BASIC      REV C             $7D684184'),
                      (XEGS32K, 'GAME       unknown'), (XEGS32K, '!GAME       MISSILE'),
                      (XEGS32K, 'TEST 1 fail, ITEMS 7')]),
    # a 16K XL/XE whose empty bus at $4000-$BFFF isn't steady (--floatnoise):
    # no RAM at $A000, so no game line and no fault (R35)
    'rom-600xl-noise': ('diag-16k-02-system.cas',
                        ['--xl', '--ram', '0x4000', '--basic', '@BASIC', '--floatnoise',
                         '--con', 'START:20'],
                        [(NOISE16K, 'BASIC      REV A             $4BEC4DE2'),
                         (NOISE16K, '!GAME  '), (NOISE16K, 'TEST 1 PASS')]),
    # a cartridge in the slot covers the game: under the XEGS's own OS too,
    # no GAME line (not NONE: it wasn't looked for)
    'rom-rev4-slot': ('diag-32k-xl-xe.cas',
                      ['--xl', '--osrom', '@1EAF4002', '--basic', '@7D684184', '--slot'],
                      [(SLOT32K, 'OS XL/XE   REV 4             $1EAF4002'),
                       (SLOT32K, 'BASIC      REV C             $7D684184'),
                       (SLOT32K, '!GAME  ')]),
    'rom-xegs-8k': ('diag-8k-02-rom.cas', ['--xegs', '--osrom', '@D50260D1', '--auto'],
                    [(38, 'OS XL/XE   REV 4             $1EAF4002'),
                     (38, 'BASIC      REV C             $7D684184'), (38, '!GAME  ')]),
    'rom-bpal': ('diag-8k-02-rom.cas', ['--osrom', '@0C913DFC', '--auto'],
                 [(38, 'OS $E000   REV B PAL')]),
    # nothing hidden: no warning, and the RAM passes
    'ram8k-32kcart': ('diag-8k-01-ram.cas', ['--ram', '0x8000', '--basic', '@BASIC'],
                      [('ev', 0, CART_T, 0xD01A, 0x0E, 'max', 0),
                       (CART_T, 'ALL RAM PASSED')]),
    'ram8k-40k': ('diag-8k-01-ram.cas', ['--ram', '0xA000', '--dmabus'],
                  [('ev', 0, CART_T, 0xD01A, 0x0E, 'max', 0),
                   (CART_T, 'ALL RAM PASSED')]),
    'ram8k-builtin': ('diag-8k-01-ram.cas', ['--xl', '--basic', '@BASIC'],
                      [('ev', 0, CART_T, 0xD01A, 0x0E, 'max', 0),
                       (CART_T, 'ALL RAM PASSED')]),
    # the diag cartridge (TRIG3 = 1 while it is in): no warning, and the
    # RAM under it tested: bank 3 whole, ALL PASSED (the dead test first,
    # the RAM test from 20.3 s, its summary at the DIAGCART_T s look, not
    # yet two looks before)
    'diagcart': ('diag-cart-8mbit.car', ['--xl', *GO8M],
                 [('ev', 0, DIAGCART_T, 0xD01A, 0x0E, 'max', 0),
                  (DIAGCART_T, '!CART IN WAY'),
                  (DIAGCART_T, '5 BANK 3 $8000-$BFFF      PASS'),
                  (DIAGCART_T, 'ALL PASSED'), (DIAGCART_T - 4, '!ALL PASSED')]),

    # test 1's CRC32 only on RAM the RAM test passed (Mike: "rom should be
    # tested for pass/unknown/unstable all without ram, crc32 only if ram is
    # stable"; t_rom.asm's ramstate). The border by the screens' COLBK (2 s
    # looks): yellow ($1C) is "not every test ran" (partial), green ($C8)
    # a pass; the charge's first note is AUDF1 81 (the chirp's run from 80).
    # t1-ramfault: a RAM fault the dead test passes and the suite's RAM test
    # finds (the coordinator's ruling R3): bank 4, the RAM under an XL/XE's
    # OS, which the dead test doesn't test (deadtest.py's go-xl-badram). Its
    # summary is up from 42 s; START at 44: test 1 reads no ROM (no
    # cartridge count; its page from 46.3 s since the signals' Task 13,
    # 45.3 s before: the press is taken after the doom's tones, whose
    # quiet is 1.4 s now: the 48 s look, was 46), every line NOT JUDGED,
    # row 20 the dead test's line,
    # the result line not a pass, yellow, never the charge; START at 48: the
    # menu, test 1 not run; 8 at 52: the results, the same lines, the RAM's
    # fault, red
    't1-ramfault': ('diag-cart-8mbit.car', ['--xl', '--stuck', '4:3:0',
                                            '--con', 'START:44,START:48',
                                            '--kb', f'{GO8M_KEY},35:52:0.3'],
                    [(48, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                     (48, 'DIAG CART  NOT JUDGED: RAM FAULT'),
                     (48, 'BASIC      NOT JUDGED: RAM FAULT'),
                     (48, 'THE DEAD TEST JUDGES THE ROM WITH NO RAM'),
                     (48, 'TEST 1 NOT JUDGED: RAM FAULT'), (44, 48, 'COLBK $1C'),
                     (43, 58, '!TEST 1 PASS'), (43, 58, '!CHECKING CARTRIDGE'),
                     (43, 58, '!COLBK $C8'), ('ev', 43, 58, 0xD200, 81, 'max', 0),
                     (48, 52, ' 1 ROMS             -'),
                     (52, 56, '0 RAM, BANKS      fail 4'), (52, 56, '1 ROMS            -'),
                     (52, 56, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                     (52, 56, 'THE DEAD TEST JUDGES THE ROM WITH NO RAM'),
                     (54, 58, 'COLBK $34')]),
    # the same through the dead test's own fault (bank 3, D4: START at 10 s
    # goes on from it, deadtest.py's show-b2d4-start), then the suite's RAM
    # test's (its summary up from 28 s; START at 30): Review Focus 4
    't1-ramfault-dt': ('diag-cart-8mbit.car', ['--stuck', '3:5:0', '--con', 'START:10,START:30'],
                       [(32, 'OS $D800   NOT JUDGED: RAM FAULT'),
                        (32, 'OS $E000   NOT JUDGED: RAM FAULT'),
                        (32, 'OS $F000   NOT JUDGED: RAM FAULT'),
                        (32, 'DIAG CART  NOT JUDGED: RAM FAULT'),
                        (32, 'BASIC      NOT JUDGED: RAM FAULT'),
                        (32, 'THE DEAD TEST JUDGES THE ROM WITH NO RAM'),
                        (32, 'TEST 1 NOT JUDGED: RAM FAULT'), (30, 36, 'COLBK $1C'),
                        (29, 36, '!TEST 1 PASS'), (29, 36, '!COLBK $C8'),
                        ('ev', 29, 36, 0xD200, 81, 'max', 0)]),
    # S in the suite's RAM test (CTRL+S at 22 s, as disktest.py's cartskip
    # presses it; the dead test's pass holds to 17.4 s): test 1 runs and
    # names the chips (its page from 44 s), row 20 RAM NOT TESTED, and its
    # result is yellow, never the charge
    # (+ T1X: test 1's 16 passes, the flow-first plan's Task 16)
    't1-skipram': ('diag-cart-8mbit.car', ['--kb', f'{GO8M_KEY},BE:22:1'],
                   [(46 + T1X, 'OS $D800   REV A/B, ANY      $6A5D766E'),
                    (46 + T1X, 'OS $E000   REV B NTSC'), (46 + T1X, 'OS $F000   REV B NTSC'),
                    (46 + T1X, 'DIAG CART  SELF-CHECK OK'), (46 + T1X, 'RAM NOT TESTED'),
                    (45 + T1X, 50 + T1X, 'COLBK $1C'), (23, 50 + T1X, '!COLBK $C8'),
                    ('ev', 23, 50 + T1X, 0xD200, 81, 'max', 0)]),
    # the 32k+ tape, whose RAM record its own start makes (system/main.asm,
    # CHAIN): bank 3 D4 (its summary up by 26 s; START at 27), and S in its
    # RAM test (CTRL+S at 6 s: test 1's page from 16 s, its lines and its
    # yellow from 19.5 s)
    't1-32k-ramfault': ('diag-32k-xl-xe.cas', ['--xl', '--stuck', '3:5:0', '--con', 'START:27'],
                        [(30, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                         (30, 'DIAG TAPE  NOT JUDGED: RAM FAULT'),
                         (30, 'THE DEAD TEST JUDGES THE ROM WITH NO RAM'),
                         (30, 'TEST 1 NOT JUDGED: RAM FAULT'), (27, 32, 'COLBK $1C'),
                         (27, 32, '!COLBK $C8'), ('ev', 27, 32, 0xD200, 81, 'max', 0)]),
    't1-32k-skipram': ('diag-32k-xl-xe.cas', ['--xl', '--kb', 'BE:6:1'],
                       [(22, 'OS XL/XE   REV 2             $1F9CD270'),
                        (22, 'RAM NOT TESTED'), (20, 24, 'COLBK $1C'), (7, 24, '!COLBK $C8'),
                        ('ev', 7, 24, 0xD200, 81, 'max', 0)]),
    # test 1 run again after the RAM test, run again from the menu, found a
    # fault: NOT JUDGED, and its earlier run's PASS gone (MRUN's bit
    # cleared), not kept on its line, the menu or the results. The 32k+
    # tape (the reviewer's case): S at 5 s, in bank 2, before bank 3's
    # march has found its D4 (since D3's FX9 the image is a page longer,
    # so the RAM test reaches bank 3 at 5.3 s, 0.1 s sooner, and finds it
    # before 6 s, v0.16's S), test 1 judged (PASS, from 12.8 s);
    # START at 20 the menu; 0 at 24 the RAM test again, bank 3 D4 found
    # (its summary by 50 s); START at 62 the menu; 1 at 68 test 1; START at
    # 72 the menu, test 1 not run. The cartridge's own path (bank 0's RAM
    # test again; tomenu with KEEP), an XL with bank 4 D2: S at 22 s, test 1
    # judged (from 44 s); START at 46 the menu; 0 at 48, the summary by
    # 74 s; START at 76 the menu; 1 at 80; START at 84 the menu
    't1-32k-rerun': ('diag-32k-xl-xe.cas', ['--xl', '--stuck', '3:5:0',
                                            '--kb', 'BE:5:1,32:24:0.3,1F:68:0.3',
                                            '--con', 'START:20,START:62,START:72'],
                     [(16, 20, 'TEST 1 PASS'), (20, 24, ' 1 ROMS             PASS'),
                      (62, 66, ' 0 RAM              fail 3'),
                      (70, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                      (70, 'TEST 1 NOT JUDGED: RAM FAULT'), (69, 74, '!TEST 1 PASS'),
                      (73, 78, ' 1 ROMS             -'), (73, 78, '!1 ROMS             PASS')]),
    # (+ T1RR from test 1's end: its 16 passes, the flow-first plan's Task
    # 16: T1XXL rounded up to this file's 2 s looks; its result at 52.2 s,
    # 45.3 s before, measured)
    't1-rerun': ('diag-cart-8mbit.car',
                 ['--xl', '--stuck', '4:3:0',
                  '--kb', f'{GO8M_KEY},BE:22:1,32:{48 + T1RR}:0.3,1F:{80 + T1RR}:0.3',
                  '--con', f'START:{46 + T1RR},START:{76 + T1RR},START:{84 + T1RR}'],
                 [(44 + T1RR, 46 + T1RR, 'TEST 1 PASS'),
                  (46 + T1RR, 48 + T1RR, ' 1 ROMS             PASS'),
                  (76 + T1RR, 80 + T1RR, ' 0 RAM              fail 4'),
                  (82 + T1RR, 'OS XL/XE   NOT JUDGED: RAM FAULT'),
                  (82 + T1RR, 'TEST 1 NOT JUDGED: RAM FAULT'), (81 + T1RR, 84 + T1RR, '!TEST 1 PASS'),
                  (85 + T1RR, 88 + T1RR, ' 1 ROMS             -'),
                  (85 + T1RR, 88 + T1RR, '!1 ROMS             PASS')]),
    # the separate-load builds ignore the rule (ruling R23, Mike: "Power
    # cycle is likely so ram pass state in ram won't work, just ignore"):
    # test 1 as before Task 4, no RAM NOT TESTED, and a good machine green
    # with the charge (AUDF1 81). The 8K ROM tape: its page and its end
    # from 5.5 s (6.9 s with the CRC32 twice, 0.16's Task 5; 4.8 s with
    # one read). The 16k system tape: test 1 from its menu at 20 s, its
    # result from 26.9 s (32.6 s before Task 5b); START at 38 the menu, 8
    # at 42 the results (yellow: tests 2-7
    # not run), no note there either
    'rom-8k-norule': ('diag-8k-02-rom.cas', [],
                      [(8, 'TEST 1 PASS'), (2, 12, '!RAM NOT TESTED'), (5, 12, 'COLBK $C8'),
                       ('ev', 2, 12, 0xD200, 81, 'min', 1)]),
    'rom-16k-norule': ('diag-16k-02-system.cas', ['--xl', '--con', 'START:20,START:38',
                                                  '--kb', '35:42:0.3'],
                       [(34, 'TEST 1 PASS'), (33, 38, 'COLBK $C8'),
                        ('ev', 21, 38, 0xD200, 81, 'min', 1),
                        (44, 48, '|NUMBERS AFTER FAIL'), (21, 48, '!RAM NOT TESTED')]),

    # test 1 reads every ROM twice (Mike: "in crc32 it should also check
    # stability ... do the crc32 twice"): a chip whose two CRC32s differ
    # says UNSTABLE (inverse) in place of its name, even when one of them
    # is a listed chip's, and its item is set as before (the OS 1, BASIC
    # 2); the other chips keep their names. The cartridge on a 400/800
    # with a flaky bit in the $E000 chip (a key at 10 s goes on from the
    # dead test's fault; START at its RAM summary, up from 26 s): the
    # lines at the T1U s look. An XL/XE with a flaky bit in its built-in
    # BASIC (sim.py's --basicflaky; START at the summary, up from 38 s)
    't1-unstable-os': ('diag-cart-8mbit.car', ['--romflaky', 'E000-F000:3', '--kb', '21:10',
                                               '--con', 'START:30'],
                       [(T1U, 'OS $D800   REV A/B, ANY      $6A5D766E'),
                        (T1U, 'OS $E000   unstable'),
                        (T1U, 'OS $F000   REV B NTSC        $C1690A9B'),
                        (T1U, 'DIAG CART  SELF-CHECK OK'), (T1U, 'TEST 1 fail, ITEMS 1 4')]),
    't1-unstable-basic': ('diag-cart-8mbit.car', ['--xl', '--basic', '@BASIC', '--basicflaky',
                                                  'A000-C000:1', '--con', 'START:42', *GO8M],
                          [(T1UB + T1XXL, 'OS XL/XE   REV 2             $1F9CD270'),
                           (T1UB + T1XXL, 'BASIC      unstable'), (T1UB + T1XXL, '!BASIC      unknown'),
                           (T1UB + T1XXL, 'TEST 1 fail, ITEMS 2')]),    # (the OS's 16 passes)
    # the tapes: the 8K ROM tape on a 400/800, the $E000 chip flaky (the
    # font there too: item 4), and the $D800 chip wrong on its first read
    # only, then right (--romflaky ...:1: the first read there is test
    # 1's): UNSTABLE, never its name (before 0.16's Task 5 its name was
    # looked up from the first read only: UNKNOWN); an XL/XE on the 32k+
    # tape, its OS flaky in the $C000 half (the international font, which
    # nothing else reads): the whole image and that half UNSTABLE, the
    # other half named; the 16k system tape's BASIC
    'rom-8k-unstable': ('diag-8k-02-rom.cas', ['--romflaky', 'E000-F000:3'],
                        [(T1U8, 'OS $D800   REV A/B, ANY      $6A5D766E'),
                         (T1U8, 'OS $E000   unstable'),
                         (T1U8, 'OS $F000   REV B NTSC        $C1690A9B'),
                         (T1U8, 'TEST 1 fail, ITEMS 1 4')]),
    'rom-8k-settle': ('diag-8k-02-rom.cas', ['--romflaky', 'D800-E000:1:1'],
                      [(T1U8, 'OS $D800   unstable'), (T1U8, '!OS $D800   REV'),
                       (T1U8, 'OS $E000   REV B NTSC        $D818F3E8'),
                       (T1U8, 'TEST 1 fail, ITEMS 1')]),
    'rom-32k-unstable': ('diag-32k-xl-xe.cas', ['--xl', '--romflaky', 'CC00-D000:1',
                                                '--con', 'START:22'],
                         [(T1U32, 'OS XL/XE   unstable'), (T1U32, 'OS $C000   unstable'),
                          (T1U32, 'OS $E000   REV 2             $397BAA67'),
                          (T1U32, 'TEST 1 fail, ITEMS 1')]),
    'rom-16k-unstable': ('diag-16k-02-system.cas', ['--xl', '--basic', '@BASIC', '--basicflaky',
                                                    'A000-C000:1', '--con', 'START:20'],
                         [(T1U16, 'OS XL/XE   REV 2             $1F9CD270'),
                          (T1U16, 'BASIC      unstable'), (T1U16, 'TEST 1 fail, ITEMS 2')]),
    # ROM stability (the flow-first plan's Task 16, ruling R7): where it fits
    # (build.py's PASSES: the cartridge, the 16k system tape, the 32k+ tape)
    # test 1 reads the OS chips 16 times, pass k after a counted wait of k x
    # 2.3 ms, each against the first, the first that differs ending them. A
    # bit that holds each value 300 ms (sim.py's --romflaky ...:@300: each
    # stretch's value on a coin) slips past two reads a fraction of a second
    # apart and is caught by sixteen spread over 5-8 s: UNSTABLE, item 1.
    # The cartridge (a key at 10 s goes on from the dead test, START at the
    # RAM summary): each 400/800 chip, and the XL/XE's image by its $D800
    # part; the tapes: the 16k system tape on both machines, the 32k+ tape
    # on an XL/XE (its test 1 is the 16k tape's, C8RIDE with PASSES; the
    # 8K ROM tape and the boot disk's ROM piece have no room: twice). On the
    # default seed two reads (before) missed D800, the XL/XE's image, and
    # every tape's; they caught E000 and F000 on the cartridge (covers)
    **{f't1-slow-{c}': ('diag-cart-8mbit.car', m + ['--romflaky', f'{r}:1:@300', '--kb', '21:10',
                                                    '--con', f'START:{st}'],
                        [(t, want), (t, 'TEST 1 fail, ITEMS 1')])
       for c, r, want, m, st, t in (('d', 'D800-E000', 'OS $D800   unstable', [], 30, T1SL),
                                    ('e', 'E000-F000', 'OS $E000   unstable', [], 30, T1SL),
                                    ('f', 'F000-10000', 'OS $F000   unstable', [], 30, T1SL),
                                    ('xl', 'D800-E000', 'OS XL/XE   unstable', XL3, 42, T1SLX))},
    **{f'rom-{k}-slow{x}': (img, m + ['--romflaky', f'{r}:1:@300', '--con', f'START:{st}'],
                            [(t, want), (t, 'TEST 1 fail, ITEMS 1')])
       for k, x, img, r, want, m, st, t in (
           ('16k', '', 'diag-16k-02-system.cas', 'E000-F000', 'OS $E000   unstable', [], 20, T1S16),
           ('16k', '-xl', 'diag-16k-02-system.cas', 'D800-E000', 'OS XL/XE   unstable', ['--xl'],
            20, T1S16),
           ('32k', '', 'diag-32k-xl-xe.cas', 'D800-E000', 'OS XL/XE   unstable', ['--xl'], 22, T1U32))},

    # START or fire skips the cartridge's count of its banks (Mike: "the
    # cart check takes a lot of time so it should have a skip"): the row
    # under the counter says so; a skip stops the count at once, the
    # self-check's line says where, and the result is "not every test
    # ran" (yellow, never the charge). The press that skips doesn't also
    # leave the result: still up 3 s later. A 400/800: START at the RAM
    # summary (40 s) starts test 1, START at T1SK skips; START at
    # T1SK + 7 the menu, 8 at T1SK + 11 the results page: the same line.
    # And the result's word is SKIPPED, never PASS (ruling R38; Mike: 'say
    # "skipped"'): TEST 1 SKIPPED on the result line, 1 ROMS SKIPPED on the
    # menu and on the results page (t1-skip, t1-skip-menu; the other skips
    # check the result line)
    't1-skip': ('diag-cart-8mbit.car', ['--con', f'START:40,SELECT:{T1SK},START:{T1SK + 7}',
                                        '--kb', f'{GO8M_KEY},35:{T1SK + 11}:0.3'],
                [(T1SK - 3, T1SK - 1, 'S/SELECT/[ SKIPS THIS CHECK'),
                 (T1SK, T1SK + 3, 'DIAG CART  SKIPPED AT BANK '),
                 ('fn', T1SK + 3, functools.partial(_skipat, T1SK, T1SK + 3)),
                 (T1SK + 1, T1SK + 5, '!CHECKING CARTRIDGE'),
                 (T1SK, T1SK + 3, 'TEST 1 SKIPPED'), (T1SK + 2, T1SK + 3, 'TEST 1 SKIPPED'),
                 (T1SK, T1SK + 7, '!TEST 1 PASS'),
                 (T1SK, T1SK + 7, '!SPACE/START/]=RUN'), (T1SK, T1SK + 3, 'COLBK $1C'),
                 (T1SK, T1SK + 7, '!COLBK $C8'), ('ev', T1SK, T1SK + 7, 0xD200, 81, 'max', 0),
                 (T1SK + 11, T1SK + 15, '|NUMBERS AFTER FAIL'),
                 (T1SK + 11, T1SK + 15, 'DIAG CART  SKIPPED AT BANK ')]),
    't1-skip-menu': ('diag-cart-8mbit.car', ['--con', f'START:40,SELECT:{T1SK},START:{T1SK + 7}',
                                             '--kb', f'{GO8M_KEY},35:{T1SK + 11}:0.3'],
                     [(T1SK + 7, T1SK + 11, ' 1 ROMS             SKIPPED'),
                      (T1SK + 7, T1SK + 11, '! 1 ROMS             PASS'),
                      (T1SK + 7, T1SK + 11, ' 0 RAM              PASS'),
                      (T1SK + 11, T1SK + 15, '1 ROMS            SKIPPED'),
                      (T1SK + 11, T1SK + 15, '!1 ROMS            PASS'),
                      (T1SK + 11, T1SK + 15, '0 RAM, BANKS      PASS')]),
    # START held from before the count, or the joystick's fire: never a
    # skip; the count runs to its end, SELF-CHECK OK, a pass (green). An
    # XL/XE with BASIC (a longer OS read: the count from about 62.7 s;
    # 62.0 s before the signals' Task 16b, 66.9 s before Task 13).
    # START: test 1 starts by itself at 61.3 s (T1SKD; 60.6 s before the
    # signals' Task 16b, 65.5 s before the signals'
    # Task 13, whose pass beeps per bank are short: the RAM summary's three
    # rounds on the XL/XE's four banks 4.9 s sooner; the count from 62.0 s,
    # measured; 65.0 s before D3's FX7,
    # stage A's second reads: the hand-over 0.50 s later; the RAM summary's three
    # codes; START held at the summary would wait there for its release);
    # START down from T1SKD (61.0 s before the signals' Task 16b, 65.9 s
    # before Task 13, 65.4 s before FX7), in the OS's two reads, for 30 s;
    # TEST 1 PASS from 83.6 s, measured. Fire: fire
    # at the RAM summary (up from 38 s) goes on at once (a stick counts as
    # a new press) and stays down 40 s: the count from about 43.6 s
    't1-skip-held': ('diag-cart-8mbit.car', ['--xl', '--basic', '@BASIC',
                                             '--con', f'SELECT:{T1SKD}:30', *GO8M],
                     [(T1SKH + T1XXL, 'DIAG CART  SELF-CHECK OK'), (T1SKH + T1XXL, 'TEST 1 PASS'),
                      (T1SKH + T1XXL, T1SKH + T1XXL + 4, 'COLBK $C8'),
                      (T1SKH + T1XXL + 4, '!SKIPPED AT BANK')]),
    't1-skip-fire': ('diag-cart-8mbit.car', ['--xl', '--basic', '@BASIC', '--con', 'START:42',
                                             '--joy', 'LEFT:42:40', *GO8M],
                     [(T1SKF + T1XXL, 'DIAG CART  SELF-CHECK OK'), (T1SKF + T1XXL, 'TEST 1 PASS'),
                      (T1SKF + T1XXL, T1SKF + T1XXL + 4, 'COLBK $C8'),
                      (T1SKF + T1XXL + 4, '!SKIPPED AT BANK')]),
    # a keyboard key in the count (A at T1SK, as t1-skip presses START)
    # isn't START: no skip (the digit just pressed at the menu, or a key
    # that bounces, must not skip a check)
    't1-skip-key': ('diag-cart-8mbit.car', ['--con', 'START:40',
                                            '--kb', f'{GO8M_KEY},3F:{T1SK}:0.3'],
                    [(T1SK + 17 + T1X, 'DIAG CART  SELF-CHECK OK'), (T1SK + 17 + T1X, 'TEST 1 PASS'),
                     (T1SK + 17 + T1X, '!SKIPPED AT BANK')]),
    # a failed test, run again and left with X, has no result: never PASS
    # (the final review's finding: mr_t cleared the test's old result and
    # not its "ran" bit, MRUN's, and tskip sets neither, so the menu and the
    # results page said PASS for a test that had failed and then not run).
    # Test 3 (the only test with X): no console key pressed, any key goes
    # on (3F at 56 s), N to the speaker's question (23 at 59 s): fail,
    # items 1 2 3 4, on the menu at 66 s. Then 3 again (1A at 67 s), X
    # (16 at 70 s): the menu's line 3 says -, and so does the results page
    # (8: 35 at 74 s)
    # (START at 45 s skips test 1's count: from 45 + T1X since its OS's 16
    # passes, the flow-first plan's Task 16; all after so much later)
    't3-xskip': ('diag-cart-8mbit.car',
                 ['--con', f'START:40,SELECT:{45 + T1X},START:{50 + T1X}',
                  '--kb', f'{GO8M_KEY},' + ','.join(f'{k}:{t + T1X:.1f}:0.3' for k, t in (
                      ('1A', 53), ('21', 56), ('23', 59), ('21', 64), ('1A', 67), ('16', 70),
                      ('35', 74)))],
                 [(64.5 + T1X, 66.5 + T1X, ' 3 CONSOLE KEYS     fail 1 2 3 4'),
                  (70.5 + T1X, 73.5 + T1X, '#3#console#keys     -'),
                  (70.5 + T1X, 73.5 + T1X, '!console#keys     pass'),
                  (76 + T1X, 80 + T1X, '3 CONSOLE KEYS    -'),
                  (76 + T1X, 80 + T1X, '!3 CONSOLE KEYS    PASS')]),
    # each key on its own (rulings R28-R30): one held or stuck from before
    # the count keeps no other from skipping, and the wait after the skip
    # is only for the key that skipped. t1-skip-firestuck: fire held from
    # the RAM summary (as t1-skip-fire), START at T1SKS in the count: the
    # skip, its line by T1SKS + 3 (with a wait for fire too it would be
    # 4.2 s later in the simulator, which has no DMA), yellow.
    # t1-skip-startstuck: START down from T1SKD (as t1-skip-held), fire at
    # T1SKT. t1-skip-fire2: fire on stick 2
    # (TRIG1, sim.py's FIRE2) in a 400/800's count, as t1-skip's START
    't1-skip-firestuck': ('diag-cart-8mbit.car', ['--xl', '--basic', '@BASIC', '--joy', 'LEFT:42:40',
                                                  '--con', f'START:42,SELECT:{T1SKS + T1XXL}', *GO8M],
                          [(T1SKS + T1XXL, T1SKS + T1XXL + 3, 'DIAG CART  SKIPPED AT BANK '),
                           (T1SKS + T1XXL, T1SKS + T1XXL + 3, 'TEST 1 SKIPPED'),
                           ('fn', T1SKS + T1XXL + 3,
                            functools.partial(_skipat, T1SKS + T1XXL, T1SKS + T1XXL + 3)),
                           (T1SKS + T1XXL, T1SKS + T1XXL + 3, 'COLBK $1C'),
                           (T1SKS + T1XXL, T1SKS + T1XXL + 5, '!COLBK $C8')]),
    't1-skip-startstuck': ('diag-cart-8mbit.car', ['--xl', '--basic', '@BASIC',
                                                   '--con', f'SELECT:{T1SKD}:30',
                                                   '--joy', f'LEFT:{T1SKT}', *GO8M],
                           [(T1SKT, T1SKT + 3, 'DIAG CART  SKIPPED AT BANK '),
                            (T1SKT, T1SKT + 3, 'TEST 1 SKIPPED'),
                            ('fn', T1SKT + 3, functools.partial(_skipat, T1SKT, T1SKT + 3)),
                            (T1SKT, T1SKT + 5, '!COLBK $C8')]),
    't1-skip-fire2': ('diag-cart-8mbit.car', ['--con', 'START:40', '--joy', f'S2LEFT:{T1SK}',
                                              *GO8M],
                      [(T1SK, T1SK + 3, 'DIAG CART  SKIPPED AT BANK '),
                       (T1SK, T1SK + 3, 'TEST 1 SKIPPED'),
                       ('fn', T1SK + 3, functools.partial(_skipat, T1SK, T1SK + 3)),
                       (T1SK, T1SK + 3, 'COLBK $1C')]),

    # a chip that reads the same twice and matches no listed ROM: UNKNOWN
    # (inverse), never UNSTABLE, item 3 (tr_un: no RN_UNST, then osids'
    # carry). The $E000 chip with one byte changed ($E123 = $00: the
    # reviewer's probe), on the 8K ROM tape and on the cartridge (a key at
    # 10 s goes on from the dead test's fault, START at the RAM summary)
    'rom-8k-steady': ('diag-8k-02-rom.cas', ['--rompoke', 'E123=00'],
                      [(T1U8, 'OS $E000   unknown           $FB292F73'),
                       (T1U8, '!OS $E000   unstable'), (T1U8, 'TEST 1 fail, ITEMS 3')]),
    't1-steady': ('diag-cart-8mbit.car', ['--rompoke', 'E123=00', '--kb', '21:10',
                                          '--con', 'START:30'],
                  [(T1U + T1X, 'OS $E000   unknown           $FB292F73'),    # (16 passes)
                   (T1U + T1X, '!OS $E000   unstable'),
                   (T1U + T1X, 'OS $D800   REV A/B, ANY      $6A5D766E'),
                   (T1U + T1X, 'TEST 1 fail, ITEMS 3')]),

    # test 1 on the tapes and disks (0.16's Task 5b): the XL/XE's $E000
    # half is read (twice) only when its whole image is unknown or
    # unstable, and where it fits (C8RIDE: build.py's twice_report) a
    # CRC-8 rides the CRC32's read and the second read is that CRC-8 alone;
    # the two CRC-8s are compared. Same lines, same items, sooner.
    # rom-8k-xl-quick: an XL/XE with BASIC on the 8K ROM tape, its result
    # by T1Q8 s. rom-8k-crc8, rom-8k-crc8-xl: the CRC-8s left in CRC1 (zero
    # page, slot n's two reads at +4n and +4n+1) are the real ones of the
    # bytes each slot reads: a 400/800's three chips; an XL/XE's whole
    # image ($C000-$FFFF in its file's order: the self-test at $5000 is
    # $D000-$D7FF), its $C000 half (the CRC so far at $DFFF) and BASIC.
    'rom-8k-xl-quick': ('diag-8k-02-rom.cas', ['--xl', '--basic', '@BASIC'],
                        [(T1Q8, 'TEST 1 PASS')]),
    'rom-8k-crc8': ('diag-8k-02-rom.cas', ['--bss', '0', '--peek', 'D4-E7'],
                    [(T1C8, 'TEST 1 PASS'),
                     ('fn', T1C8, functools.partial(_crc8s, 'diag-8k-02-rom', [
                         (0, OS800, 0, 0x800), (1, OS800, 0x800, 0x1000),
                         (2, OS800, 0x1800, 0x1000)]))]),
    'rom-8k-crc8-xl': ('diag-8k-02-rom.cas', ['--xl', '--basic', '@BASIC',
                                              '--bss', '0', '--peek', 'D4-E7'],
                       [(T1U8X, 'TEST 1 PASS'),
                        ('fn', T1U8X, functools.partial(_crc8s, 'diag-8k-02-rom', [
                            (0, OSXL, 0, 0x4000), (1, OSXL, 0, 0x2000),
                            (3, BASIC, 0, 0x2000)]))]),
    # the verdicts as before on a tape the rider rides (the plan's Task 5b
    # step 2, with rom-8k-unstable, rom-8k-settle and rom-8k-steady):
    # BASIC flaky on an XL/XE (t1-unstable-basic's case on the 8K ROM
    # tape); an XL/XE image steady but unknown (a byte of its international
    # font, which nothing else reads, changed): the halves, read twice in
    # osids's branch, the $C000 half UNKNOWN and the $E000 half named
    # (never UNSTABLE), item 3
    'rom-8k-unstable-basic': ('diag-8k-02-rom.cas', ['--xl', '--basic', '@BASIC',
                                                     '--basicflaky', 'A000-C000:1'],
                              [(T1U8X, 'OS XL/XE   REV 2             $1F9CD270'),
                               (T1U8X, 'BASIC      unstable'), (T1U8X, '!BASIC      unknown'),
                               (T1U8X, 'TEST 1 fail, ITEMS 2')]),
    'rom-8k-xlsteady': ('diag-8k-02-rom.cas', ['--xl', '--basic', '@BASIC', '--rompoke', 'CC11=00'],
                        [(T1U8X, 'OS XL/XE   unknown'), (T1U8X, 'OS $C000   unknown'),
                         (T1U8X, 'OS $E000   REV 2             $397BAA67'),
                         (T1U8X, '!unstable'), (T1U8X, 'TEST 1 fail, ITEMS 3')]),

    # The suite's boot writes the PIA failsafe too (the flow-first plan's
    # Task 7; Mike: every PIA write failsafe, re-review R2; the PIA write
    # table, .superpowers/sdd/2026-12-01-flow-first/pia-write-table.md,
    # section 3). A select fault there from power-on never reaches the
    # cartridge's suite: the dead test's hand-over refuses it (its gate,
    # probe.asm's P_PIAF). So the fault starts at the hand-over (sim.py
    # --piaaat ho: from the suite's first instruction on), where it meets
    # the PIA as the dead test's round left it (port B's latch $FF, the
    # direction registers selected) on the fault core's reset and on a
    # 6520's alike (--piareset real: the round set the latch before any
    # DDRB write, so both resets come to the same PIA). From there to 60 s
    # on (the boot, the RAM test and its summary) port B's pins keep the OS
    # ROM in, BASIC and the self-test out and a 130XE's main RAM (pb_safe),
    # and the control registers enable no interrupt and drive neither CA2
    # nor CB2 low, an input only while a probe runs (ctl_safe). RED on
    # 0.16.5's build (boot.asm's set-up and machine test before piachk): A0
    # at 1, the machine test switched PB0 for real (pins $FE at 17.353 s);
    # A1 at 1, the set-up's PORTB $FF landed in PBCTL ($3F: CB1's interrupt
    # enabled). Covers, PASS before and after: A0 at 0 (port B out of reach)
    # and A1 at 0 (every write meant for port B in DDRB, the latch $FF: no
    # pin can move, no control register can be reached)
    **{f'pb-safe-suite-{f}-{v}-{m}-{r}': ('diag-cart-8mbit.car',
                                          mach + GO8M + ['--pia' + f, v, '--piaaat', 'ho',
                                                         '--ctllog'] + reset,
                                          [suite_safe(60, T_GO + 61)])
       for f in ('a0', 'a1') for v in '01' for m, mach in (('xl', XL3), ('xe', XE3))
       for r, reset in (('core', []), ('real', ['--piareset', 'real']))},
    # A select line that lets go after the boot (from 20 s: the suite's RAM
    # test), with the boot's PBCTL $3C in force. A1 at 0: a write meant for
    # PBCTL now lands in port B's latch; the chips bank's piachk (common/
    # chipchk.asm, after the RAM test: about 37.1 s on XL3) reads PACTL and PBCTL
    # first (port A and port B there: not $3C) and writes nothing. A1 at 1:
    # its reads first pass (the control registers themselves, $3C), and
    # its probe's values land in them. From its start, 3 s: pb_safe and
    # ctl_safe (chips_safe; the bank 4 test before it switches PB0 on
    # purpose, the PIA proved at the boot, about 4.8 s before, and a 130XE's bank
    # test its banks: outside the window). The 130XE's RAM test runs longer
    # (its banks still under test at 60 s): its look is at 120 s. RED on
    # 0.16.5's build: A1 at 1, P_PIAX's DDRA $55 in PACTL (CA1's interrupt
    # enabled). A1 at 0 is a cover, PASS before and after; the mutant
    # without piachk's reads first (its $38 for PBCTL in the latch: the OS
    # ROM out) FAILs it
    **{f'pb-safe-suite-late-a1-{v}-{m}': ('diag-cart-8mbit.car',
                                          mach + GO8M + ['--piaa1', v, '--piaaat', '20',
                                                         '--ctllog'],
                                          [chips_safe(20, 3, t1)])
       for v in '01' for m, mach, t1 in (('xl', XL3, 60), ('xe', XE3, 120))},
    # Bank 0's other two ways in (Task 7's fix round 1, the review's I1),
    # both with the boot's set-up's PBCTL $3C in force, so with A1 at 0 from
    # after the boot $D303 is port B's latch: the boot's probe must read
    # PACTL and PBCTL first (both $3C, or nothing written) before P_PIAF's
    # step 2 writes $D303 $00 (the latch 0 with DDRB $FF: every pin low).
    # -again: the RAM test again from the menu (line 0, tape1's again: jmp
    # lowram, no entry): GO8M, S held at 22 s (no RAM test: test 1, then
    # the menu), START at 46, '0' at 48 (bank 0 again at 48.30 s), A1 at 0
    # from 47 s; pb_safe and ctl_safe 47-55 s, and bank_safe from bank 0's
    # entry after 47 s (again reached: the fixed window alone would pass a
    # run that never got there; Task 7's review). -memback: the long memory
    # test's way back (tape2's backcart: $D500, jmp $A000, entry): the long
    # test from the menu (--auto --walk 9, from 63.1 s), a key at 80 s (it
    # stops at its pass's end), its summary's key back to bank 0 (108.61 s
    # on XL3), A1 at 0 from 80 s; from the way back 3 s (bank_safe: the
    # long test's own PB0 and bank switches, made on purpose with the PIA
    # proved at the boot, are before it). The XL/XE only: a 130XE's long
    # test pass runs past 180 s (memback's way back not reached by then:
    # costly), and the way back is the same code on both (entry, the same
    # guard), which -again-xe covers with the same PBCTL $3C. RED on
    # 79b02ea's build: pins $00 at 48.973 s (-again, both machines) and at
    # 109.433 s (-memback-xl), P_PIAF's $00 in the latch
    # (+ T1XXL, test 1's 16 passes, the flow-first plan's Task 16)
    **{f'pb-safe-suite-again-a1-0-{m}': ('diag-cart-8mbit.car',
                                         mach + ['--kb', f'{GO8M_KEY},BE:22:1,32:{48 + T1XXL}:0.3',
                                                 '--con', f'START:{46 + T1XXL}', '--piaa1', '0',
                                                 '--piaaat', f'{47 + T1XXL}', '--ctllog'],
                                         [pb_safe(47 + T1XXL, 55 + T1XXL),
                                          ctl_safe(47 + T1XXL, 55 + T1XXL),
                                          bank_safe(0, 47 + T1XXL, 6, 55 + T1XXL)])
       for m, mach in (('xl', XL3), ('xe', XE3))},
    'pb-safe-suite-memback-a1-0-xl': ('diag-cart-8mbit.car',
                                      XL3 + ['--kb', f'{GO8M_KEY},21:{80 + T1XXL}:0.3',   # (SPACE:
                                                    # since the three-ways plan's Task 6 the long
                                                    # test's stop is SPACE, START or right, not any
                                                    # key, --key's: Task 9b)
                                                    '--auto', '--walk', '9',
                                                    '--piaa1', '0', '--piaaat', f'{80 + T1XXL}',
                                                    '--ctllog'],
                                      [bank_safe(0, 100 + T1XXL, 3, 115 + T1XXL)]),
    # The tapes (the 32K tape: its boot has piachk; the boot disk's in
    # disktest.py) boot through the OS, whose cold start sets the PIA. The
    # brief's rows were A1 at 0 and A0 at 1 from power-on on both resets;
    # re-planned from the table's 3.2: the fault core's reset only, which
    # sim.py starts a tape in (--piareset real refuses a tape: the OS's
    # cold start isn't modelled). On a 6520 with A1 at 0 the XL OS's own
    # PORTB $FF lands in DDRB with the latch at 0 ($C4FA) and switches its
    # ROM out under itself: no tape boots, nothing of the suite's runs; with
    # A0 at 1 its PBCTL $3C reaches CRB before its PORTB $FF, so it leaves
    # the PIA as the core's reset does (the latch $FF, DDRB $FF, CRB $3C):
    # the core's row is that row too. Added: A1 at 1 (the table's: every
    # port write in a control register) and A1 at 0 from 0.01 s (-late:
    # after the OS's set-up, PBCTL $3C in force, so a write meant for
    # PBCTL lands in port B's latch). From power-on to 60 s (the boot, the
    # RAM test, its summary) pb_safe and ctl_safe. All covers, PASS before
    # and after: A1 at 0 and A0 at 1 (nothing written reaches a pin, or a
    # control register against the rules); A1 at 1 (lr_pass's BASIC-out
    # write reaches PBCTL, $3E, so piachk's reads first fail and its P_PIAX
    # never ran: pb-safe-suite-late-a1-1-* is that probe's RED); -late
    # (piachk reads first: port B there, not $3C, so nothing written). The
    # mutant without piachk's reads first FAILs -late (its $38 for PBCTL
    # in the latch: the OS ROM out)
    **{f'pb-safe-tape32-{f}-{v}{late}-{m}': ('diag-32k-xl-xe.cas',
                                             mach + ['--pia' + f, v, '--ctllog'] + at,
                                             [pb_safe(0, 60), ctl_safe(0, 60)])
       for f, v, late, at in (('a1', '0', '', []), ('a0', '1', '', []), ('a1', '1', '', []),
                              ('a1', '0', '-late', ['--piaaat', '0.01']))
       for m, mach in (('xl', XL3), ('xe', XE3))},
    # D3's FX9 (plan call P13): the suite checks the PIA before its machine
    # line, and test 1 and the bank 4 test check port B as a live port.
    # t1-xl-pia-a1h-30: A1 (the PIA's RS0) at 1 from 30 s, on the XL/XE as
    # the MiSTer's settings had it (the fault core's "PIA A1 at 1 from
    # 30s"): the dead test passes and hands over before it (18.2 s), so
    # the suite's boot finds the PIA good; then every PORTB read is PBCTL
    # ($3C). The bank 4 test's before-check (bit 0 = 1, the OS in) fails:
    # the summary's row says NOT CHECKED, never NOT FOUND; test 1's
    # self-test switch's before-check (PORTB AND #$81 = $81) fails: its OS
    # line says NOT CHECKED (PIA), never unknown, and no OS item (never
    # TEST 1 fail); BASIC's and the game's switches the same. Its result
    # is "not every test ran" (yellow from 91.6 s, measured), never the
    # charge (AUDF1 81). The RAM summary (from 32.6 s) is the RAM's alone
    # (Task RM), so bank 4's NOT CHECKED makes it "not complete" as the
    # tape's below: its notice, yellow, never ALL PASSED or the charge (until
    # Task RM the chip probes' PIA BAD, red, stood there).
    # 57e307e: bank 4 NOT FOUND, OS XL/XE unknown, TEST
    # 1 fail, ITEMS 3. (A 400/800 twin would show nothing: its suite makes
    # no PORTB switch, and FX5's PIA BAD names it either way.)
    # t1-xl-30-none: its twin with no fault (a cover): TEST 1 PASS, bank 4
    # PASS
    't1-xl-pia-a1h-30': ('diag-cart-8mbit.car', XL3 + ['--piaa1', '1', '--piaaat', '30'] + GO8M,
                         [(120, '!OS XL/XE   unknown'), (120, '!TEST 1 fail'),
                          (120, 'OS XL/XE   NOT CHECKED (PIA)'),
                          (120, 'BASIC      NOT CHECKED (PIA)'),
                          (120, 'GAME       NOT CHECKED (PIA)'),
                          (120, '!7 BANK 4 $C000-$FFFF      NOT FOUND'),
                          (120, '7 BANK 4 $C000-$FFFF      NOT CHECKED'),
                          (60, 'RAM PASSED  BANK 4 NOT CHECKED (PIA)'), (120, '!ALL PASSED'),
                          (60, '!PIA BAD'), (33, 40, 'COLBK $1C'),
                          ('ev', 32, 120, 0xD01A, 0x34, 'max', 0),
                          ('ev', 32, 120, 0xD01A, 0xC8, 'max', 0),
                          ('ev', 60, 120, 0xD01A, 0x1C, 'min', 1),
                          ('ev', 32, 120, 0xD200, 81, 'max', 0)]),
    't1-xl-30-none': ('diag-cart-8mbit.car', XL3 + GO8M,
                      [(120, 'TEST 1 PASS'), (120, '7 BANK 4 $C000-$FFFF      PASS')]),
    # t1-32k-xl-pia-a1h-8: its twin on the 32K tape (the whole-D3 review's
    # R66), A1 at 1 from 8 s: after the boot's piachk (the machine line
    # FOUND: XL/XE from 2.5 s), before the bank 4 test (from 15.5 s). The
    # summary's bank 4 row says NOT CHECKED, never NOT FOUND, and its result
    # is "not complete" (NOT CHECKED is not BAD, fs rule T5): never ALL
    # PASSED, the notice RAM PASSED  BANK 4 NOT CHECKED (PIA) in its place
    # (from 15.4 s), steady yellow and the notice (stage2.asm's notdone,
    # defs.asm's NOTICE, the signals' Task 13: long, short, long at 523 Hz,
    # row 7's notes, sig_notes(7), from 15.41 s, measured; the looks show
    # the yellow, and the border holds it through the notice's quiet (the
    # design's row 7, R73: no black write from 15 to 19 s; with no confirmed
    # picture here, QUIET 0, the tone table's kinds wrote black between
    # the notes and for 1.4 s after the last before R73: at 16.02, 16.41
    # and 17.21 s, measured); a silent hold fails
    # it, and test 1's own notice, from 37.44 s, is outside the window;
    # never the start-up chirp, whose sweep's AUDF1 79 no code has), never
    # red, green or the charge (AUDF1 81) from then on; it goes on by
    # itself after three rounds, and test 1 reads its OS lines NOT CHECKED
    # (PIA) (yellow, no charge: by 40 s). With notcomplete.v16 taken (row 7
    # the start-up chirp in this build's file, sig_sound, as rep-notice's:
    # the signals' Task 15) the chirp's AUDF1 79 in the notice's place.
    # 0ca65d3: ALL PASSED, green and the charge under the NOT CHECKED row;
    # 72d0227: one chirp, not the notice
    't1-32k-xl-pia-a1h-8': ('diag-32k-xl-xe.cas', XL3 + ['--piaa1', '1', '--piaaat', '8'],
                            [(90, '7 BANK 4 $C000-$FFFF      NOT CHECKED'),
                             (90, '!7 BANK 4 $C000-$FFFF      NOT FOUND'),
                             (90, '!ALL PASSED'),
                             (90, 'RAM PASSED  BANK 4 NOT CHECKED (PIA)'),
                             (15, 30, 'COLBK $1C'),
                             *([('ev', 15, 30, 0xD200, 79, 'min', 1)] if sig_sound(7) else
                               [notes(15, 30, sig_notes(7)), ('ev', 15, 30, 0xD200, 79, 'max', 0)]),
                             ('ev', 15, 19, 0xD01A, 0x00, 'max', 0),
                             (90, 'OS XL/XE   NOT CHECKED (PIA)'), (90, '!TEST 1 fail'),
                             ('ev', 12, 90, 0xD01A, 0x34, 'max', 0),
                             ('ev', 12, 90, 0xD01A, 0xC8, 'max', 0),
                             ('ev', 12, 90, 0xD01A, 0xCC, 'max', 0),
                             ('ev', 12, 90, 0xD200, 81, 'max', 0)]),
    # the machine line with the PIA bad from power-on (A0, the PIA's RS1,
    # at 0: port A's registers and port B's are one): the 32K tape (the
    # OS's tape boot needs no port B, so it loads), whose boot runs piachk
    # just before detect: FOUND: ? (PIA BAD), never a machine; on the XL/XE
    # (XL3) and a 48K 400/800. And test 1 (on by itself from the summary,
    # its page up by 60 s): its OS lines NOT CHECKED (PIA), no OS item
    # (never TEST 1 fail). 57e307e: FOUND: 400/800  RAM 48K on both, and on
    # the XL/XE test 1 failing the OS as three unknown chips (ITEMS 3).
    # found-xl-good and found-800-good, the same with no fault (covers):
    # the machine named as before. (One machine each: the 32K tape's
    # checks name the machine they run on.)
    # The PIA found bad at the boot is a fault (the whole-D3 review's R65,
    # G10), but not the RAM's (Task RM): the RAM summary (from 15.4 s) is a
    # good machine's, ALL PASSED, FAILURES: 0, green and the charge (AUDF1
    # 81), never red (test 1's result is "not complete", yellow); the menu
    # and the results name the PIA (found-*-final). fe1e394: RAM PASSED  PIA
    # BAD, FAILURES: 1, red and the doom
    **{f'found-{c}-pia-a0': ('diag-32k-xl-xe.cas', m + ['--piaa0', '0'],
                             [(60, 'FOUND: ? (PIA BAD)'), (60, '!FOUND: 400/800'),
                              (60, 'OS $D800   NOT CHECKED (PIA)'), (60, '!TEST 1 fail'),
                              (30, 'ALL PASSED'), (30, 'FAILURES: 0'), (70, '!RAM PASSED'),
                              ('ev', 12, 70, 0xD01A, 0x34, 'max', 0),
                              ('ev', 12, 20, 0xD01A, 0xC8, 'min', 1),
                              ('ev', 12, 20, 0xD200, 81, 'min', 1),
                              ('ev', 30, 70, 0xD200, 81, 'max', 0)])
       for c, m in (('xl', XL3), ('800', []))},
    # ... and on to the final (R65's other half): test 1's result up by
    # 34.2 s, START at 45 s the menu, line 0 the RAM's PASS and the PIA on a
    # line of its own under the tests (row 15: CHIPS, the tape having no dead
    # test; Task RM); 8 at 52 s the results page, the same (the line on row
    # 12), and the final, a fault: red at 52.2 s and the doom (AUDF1 121)
    # from 53.2 s, never green (from 34 s: the RAM summary's own third pass
    # round, its charge at 29.8 s, flashes past 30 s) or the charge. 0ca65d3: no part named, the
    # final "not every test ran" (yellow and the chirp); fe1e394: line 0
    # FAIL and PIA BAD
    **{f'found-{c}-pia-a0-final': ('diag-32k-xl-xe.cas',
                                   m + ['--piaa0', '0', '--con', 'START:45', '--kb', '35:52:0.2'],
                                   [(46, 50, ' 0 RAM              PASS'),
                                    (46, 50, '15|CHIPS             PIA BAD'),
                                    (52, 60, '0 RAM, BANKS      PASS'),
                                    (52, 60, '12|CHIPS             PIA BAD'),
                                    ('ev', 52, 60, 0xD01A, 0x34, 'min', 1),
                                    ('ev', 52, 60, 0xD200, 121, 'min', 1),
                                    ('ev', 34, 60, 0xD01A, 0xC8, 'max', 0),
                                    ('ev', 34, 60, 0xD01A, 0xCC, 'max', 0),
                                    ('ev', 30, 60, 0xD200, 81, 'max', 0)])
       for c, m in (('xl', XL3), ('800', []))},
    # ... and the same machine with no fault: no line, on either page
    'found-xl-good-final': ('diag-32k-xl-xe.cas', XL3 + ['--con', 'START:62', '--kb', '35:68:0.2'],
                            [(62, 68, ' 0 RAM              PASS'), (68, 76, '0 RAM, BANKS      PASS'),
                             (76, '!CHIPS'), (76, '!PIA BAD')]),
    # ... and the 16K RAM tape, no menu after it, keeps the PIA in its summary
    # (Task RM: a cover)
    'found-16k-pia-a0': ('diag-16k-01-ram.cas', ['--piaa0', '0'],
                         [(40, 'RAM PASSED  PIA BAD'), (40, 'FAILURES: 1'), (40, '!ALL PASSED'),
                          ('ev', 12, 40, 0xD01A, 0x34, 'min', 1), ('ev', 5, 40, 0xD200, 81, 'max', 0)]),
    # Task RM (Mike, 2026-12-23): the cartridge's RAM test reports the RAM
    # alone, and the chips its probes find bad after it (chipchk) go on a line
    # of their own, DEAD TEST and the parts, under the tests on the menu (row
    # 15) and on the results page (row 12); line 0 on both is the RAM's own.
    # The summary with the RAM good is a good machine's (ALL PASSED, FAILURES:
    # 0, green, the charge); the final is a fault: red, the doom and the first
    # chip's code (its rows 26-29, until then the summary's; the final played
    # the doom alone), never the charge. On the 48K 400/800, ho-*'s faults and
    # times: the summary's red or green from 32.6 s (35.2 s with the key at 20
    # s), START at 38 s on to test 1, START at 66.4 s the menu, 8 at 69.4 s the
    # results. rm-pia: A1 at 0 from 30 s; rm-gtia: GTIA's collisions dead;
    # rm-two: both; rm-pokey: POKEY out just before chipchk, so by OPTION (up
    # from test 2 to line 8) and START, the code on the speaker; rm-good: no
    # fault, no line. fe1e394: RAM PASSED  <part> BAD, red, line 0 FAIL and the
    # parts
    **{f'rm-{c}': ('diag-cart-8mbit.car', a,
                   [(at, 38, 'ALL PASSED'), (at, 38, 'FAILURES: 0'), (at, 38, '!RAM PASSED'),
                    (at, k8 + 5, '!FAILURES: 1'), ('ev', at, 38, 0xD01A, 0x34, 'max', 0),
                    ('ev', at, 38, 0xD01A, 0xC8, 'min', 1),
                    (67, k8 - 0.5, ' 0 RAM              PASS'),
                    (k8 + 0.5, k8 + 6, '0 RAM, BANKS      PASS')]
                   + ([(67, k8 - 0.5, f'15|DEAD TEST         {part} BAD'),
                       (k8 + 0.5, k8 + 6, f'12|DEAD TEST         {part} BAD'),
                       ('ev', k8, k8 + 7, 0xD01A, 0x34, 'min', 1),
                       ('ev', k8, k8 + 7, 0xD01A, 0xC8, 'max', 0)] if part else
                      [(67, k8 + 6, '!DEAD TEST'), (67, k8 + 6, '!BAD'),
                       ('ev', k8, k8 + 7, 0xD01A, 0x34, 'max', 0)])
                   + ([spknotes(k8, round(k8 + 2 + sig_span(row, 'suite'), 2), sig_speaker(row, 'suite'))]
                      if c == 'pokey' else
                      [('ev', at, at + 1.5, 0xD200, 81, 'min', 1)]
                      + ([notes(k8, round(k8 + 2 + sig_span(row, 'suite'), 2),
                                sig_notes(row, 'suite'), quiet=True)] if part else [])))
       for c, part, row, at, k8, a in (
           ('good', '', 0, 32.5, 69.4,
            ['--kb', GO8M_KEY + ',35:69.4:0.2', '--con', 'START:38,START:66.4']),
           ('pia', 'PIA', 26, 32.5, 69.4,
            ['--piaa1', '0', '--piaaat', '30', '--kb', GO8M_KEY + ',35:69.4:0.2',
             '--con', 'START:38,START:66.4']),
           ('gtia', 'GTIA', 29, 35.1, 69.4,
            ['--gtiadead', '--kb', '21:20:0.2,35:69.4:0.2', '--con', 'START:38,START:66.4']),
           ('two', 'GTIA PIA', 29, 35.1, 69.4,
            ['--gtiadead', '--piaa1', '0', '--piaaat', '30', '--kb', '21:20:0.2,35:69.4:0.2',
             '--con', 'START:38,START:66.4']),
           ('pokey', 'POKEY', 27, 32.5, 75,
            GO8M + ['--nopokeyat', '32.39', '--con', 'START:38,START:66.4,OPTION:70,OPTION:71,'
                    'OPTION:72,OPTION:73,START:75']))},
    # ... and with the RAM bad too (ho-ramgtia's: bank 2's D4 stuck from 19 s,
    # GTIA dead; the summary's red 39.94 s): the summary the RAM's failures
    # alone (FAILURES: 1, no chips' row 15, bank 2 D4's code alone), START at
    # 66 s test 1, 73 s the menu, 8 at 76 s the results: line 0 FAIL 2 and the
    # chips' line, and the final's code the RAM's bank, then GTIA's
    'rm-ram': ('diag-cart-8mbit.car',
               ['--gtiadead', '--stuck', '4000-8000:5:0', '--stuckat', '19',
                '--kb', '21:20:0.2,35:76:0.2', '--con', 'START:66,START:73'],
               [(66, 'FAILURES: 1'), (66, 'DETAIL: BANK 2'), (66, '!RAM FAILED'), (35, 66, '!GTIA'),
                notes(39.9, round(41.9 + notes_span(RMRAM), 2), RMRAM, quiet=True),
                (73, 76, ' 0 RAM              fail 2'), (73, 76, '15|DEAD TEST         GTIA BAD'),
                (77, 82, '0 RAM, BANKS      fail 2'), (77, 82, '12|DEAD TEST         GTIA BAD'),
                ('ev', 76, 83, 0xD01A, 0x34, 'min', 1), ('ev', 39.9, 83, 0xD200, 81, 'max', 0),
                notes(76, round(78 + notes_span(RMFINAL), 2), RMFINAL, quiet=True)]),
    # ... and with no summary (the review's I1): every way to the menu probes
    # the chips (stage2.asm's no_os). GTIA dead, the chip that needs a text
    # screen: S in stage 1's march at 26 s (rm-skip) and, on XL3, in stage 2's
    # under-the-OS test (rm-skip-xl), test 1 next, START the menu, 8 the
    # results; the RAM test again from the menu (0) and S in it
    # (rm-skip-again); the long memory test (9), stopped after its first
    # pass, and back (rm-skip-long). Line 0 SKIPPED, the chip's line, the
    # final a fault with GTIA's code. rm-skip-good: no fault: no line, the
    # final "not complete" (yellow, the notice), as before. 167197a: no line
    # and that final with GTIA dead too
    **{f'rm-skip{c}': ('diag-cart-8mbit.car', m + ['--kb', kb, '--con', con],
                       [(k8 - 3, k8 - 0.5, ' 0 RAM              SKIPPED'),
                        (k8 + 0.5, k8 + 6, '0 RAM, BANKS      SKIPPED')]
                       + ([(k8 - 3, k8 - 0.5, '15|DEAD TEST         GTIA BAD'),
                           (k8 + 0.5, k8 + 6, '12|DEAD TEST         GTIA BAD'),
                           ('ev', k8, k8 + 7, 0xD01A, 0x34, 'min', 1), ('ev', k8, k8 + 7, 0xD01A, 0x1C, 'max', 0),
                           notes(k8, round(k8 + 2 + sig_span(29, 'suite'), 2), sig_notes(29, 'suite'), quiet=True)]
                          if c != '-good' else
                          [(k8 - 3, k8 + 6, '!DEAD TEST'), (k8 - 3, k8 + 6, '! BAD'),
                           ('ev', k8, k8 + 7, 0xD01A, 0x34, 'max', 0), ('ev', k8, k8 + 7, 0xD01A, 0x1C, 'min', 1),
                           notes(k8, k8 + 5, sig_notes(7), quiet=True)]))
       for c, m, kb, con, k8 in (
           ('', ['--gtiadead'], '21:20:0.2,3E:26:0.2,35:62:0.2', 'START:57', 62),
           ('-xl', XL3 + ['--gtiadead'], '21:20:0.2,3E:36:0.2,35:82:0.2', 'START:77', 82),
           ('-again', ['--gtiadead'], '21:20:0.2,32:70:0.2,3E:74:0.2,35:80:0.2', 'START:38,START:66.4', 80),
           ('-good', [], GO8M_KEY + ',3E:24:0.2,35:62:0.2', 'START:57', 62))},
    'rm-skip-long': ('diag-cart-8mbit.car',
                     ['--gtiadead', '--kb', '21:20:0.2,30:70:0.2,21:90:0.2,21:112:0.2,35:120:0.2',
                      '--con', 'START:38,START:66.4'],
                     [(90, 112, 'END AFTER PASS'), (106, 112, '##summary#'),
                      (117, 119.5, '15|DEAD TEST         GTIA BAD'), (120.5, 126, '12|DEAD TEST         GTIA BAD'),
                      ('ev', 120, 127, 0xD01A, 0x34, 'min', 1), ('ev', 120, 127, 0xD01A, 0x1C, 'max', 0)]),
    # ... and a good machine back from it: no line. (The probes ahead of stage
    # 2's screen, a mutant: DEAD TEST  GTIA BAD, as no screen is up there)
    'rm-skip-long-good': ('diag-cart-8mbit.car',
                          ['--kb', GO8M_KEY + ',30:70:0.2,21:90:0.2,21:112:0.2,35:120:0.2',
                           '--con', 'START:38,START:66.4'],
                          [(90, 112, 'END AFTER PASS'), (117, 119.5, ' 0 RAM              SKIPPED'),
                           (117, 126, '!DEAD TEST'), ('ev', 120, 127, 0xD01A, 0x34, 'max', 0),
                           ('ev', 120, 127, 0xD01A, 0x1C, 'min', 1)]),
    'found-xl-good': ('diag-32k-xl-xe.cas', XL3, [(60, 'FOUND: XL/XE')]),
    'found-800-good': ('diag-32k-xl-xe.cas', [], [(60, 'FOUND: 400/800')]),

    # the signals' Task 14a (the design's G11): the checks' expectations come
    # from src/common/signals.txt by way of build/signals.json
    # (tools/mksignals.py, which build.py runs before it assembles): it is
    # there, made from the file as it is now, with every code row of the
    # design's table, 1-14 and 20-32, and a table's rows expanded to notes.
    # No run: the build's own file
    'sig-json': (None, [], [('fn', 0, _sigjson)]),
    # the signals' Task 13 (the design's G6 and rows 4, 6 and 7), by voice
    # 1's notes (notes(): each one's Hz from AUDF1 at AUDCTL bit 0's clock,
    # its length from AUDC1 on to off), each against its code's notes in
    # src/common/signals.txt (sig_notes: rows 3, 4, 7, 20; the signals' Task
    # 14a, G11: no expectation by hand). rep-passbeep: the per-bank pass beep
    # is short and high, G5 (780 Hz, the charge's last note's pitch) for
    # 0.2 s, one per bank tested, 2 s after the charge (and again 5 s after
    # them): the 32K tape's RAM summary on a good 48K 400/800 (three banks,
    # the charge from 15.40 s) and on XL3 (four, from 20.11 s), measured;
    # never a long beep at 438 Hz (AUDF1 72) in the pass, the fault's
    # "where" beep, which v0.16's pass beep was (0.6 s). Its window and its
    # pin from the file (the signals' Task 15: a --signals v16 build's
    # longer pass beeps fit, and its pass beep at the long's AUDF has no
    # pin: sig_span, sig_audf). rep-closer: the RAM code there (bank 3,
    # D4: the 32K tape's RAM-fault checks keep to bank 3) ends with the
    # closer at 1.2 s (220 Hz), and doom has 1.4 s of quiet after it: the
    # doom from 21.13 s (25.84 s), the closer from 30.07 s (34.78 s), the
    # second round's doom from 35.3 s (40.0 s), measured. v0.16: the closer
    # 0.6 s, 0.41 s after doom. rep-notice: "not complete" plays the
    # notice, long, short, long at one level pitch (C5, 523 Hz, the
    # charge's second note's), never the start-up chirp (which says
    # "alive"; its sweep's AUDF1 79 no code has): t1-skip's run, test 1's
    # result SKIPPED (partial) from 47.26 s, measured; rep-notice-xl, the
    # same on XL3 (no press at the RAM summary: test 1 starts by itself,
    # its count about 61.5-82.4 s; the notice from 70.26 s, measured). With
    # notcomplete.v16 taken (row 7 the start-up chirp in this build's file:
    # sig_sound), the chirp's AUDF1 79 instead, and no notice to look at
    # (the signals' Task 15: a --signals v16 build passes them too). And
    # the border holds steady yellow through the notice's quiet (the
    # design's row 7, R73: never a black write; signals.txt's notice
    # holds its colour): covers here, as the cartridge's suite runs with
    # the picture confirmed (QUIET: the border stays as NOTICE set it);
    # the one with no confirmed picture is t1-32k-xl-pia-a1h-8's (XL3:
    # stage 2's notdone on the RAM summary, the same NOTICE), which failed
    # before R73. v0.16: one chirp
    **{f'rep-passbeep{x}': ('diag-32k-xl-xe.cas', m,
                            [notes(t, round(t + 3 + sig_span(3) + sig_span(4, 'suite', n=n), 2),
                                   sig_notes(3) + sig_notes(4, 'suite', n=n)),
                             *([] if sig_audf('passbeep') == sig_audf('long') else
                               [('ev', t, t + 15, 0xD200, sig_audf('long'), 'max', 0)])])
       for x, m, t, n in (('', [], 15, 3), ('-xl', XL3, 20, 4))},
    **{f'rep-closer{x}': ('diag-32k-xl-xe.cas', m + ['--stuck', '3:5:0'],
                          [notes(t, round(t + 1 + sig_span(20, 'suite', n=3, d=4), 2),
                                 sig_notes(20, 'suite', n=3, d=4)),
                           notegap(t, t + 10, 2, sig_notes(20, 'suite', n=3, d=4)[2][2])])
       for x, m, t in (('', [], 21), ('-xl', XL3, 25.5))},
    'rep-notice': ('diag-cart-8mbit.car', ['--con', f'START:40,SELECT:{T1SK},START:{T1SK + 7}',
                                           '--kb', f'{GO8M_KEY},35:{T1SK + 11}:0.3'],
                   [('ev', T1SK, T1SK + 7, 0xD200, 79, 'min', 1)] if sig_sound(7) else
                   [notes(T1SK, T1SK + 4, sig_notes(7)),
                    ('ev', T1SK, T1SK + 7, 0xD200, 79, 'max', 0),
                    ('ev', T1SK, T1SK + 4, 0xD01A, 0x00, 'max', 0)]),
    'rep-notice-xl': ('diag-cart-8mbit.car', XL3 + ['--con', f'SELECT:{T1SKXL}'] + GO8M,
                      ([('ev', T1SKXL, T1SKXL + 7, 0xD200, 79, 'min', 1)] if sig_sound(7) else
                       [notes(T1SKXL, T1SKXL + 4, sig_notes(7)),
                        ('ev', T1SKXL, T1SKXL + 7, 0xD200, 79, 'max', 0),
                        ('ev', T1SKXL, T1SKXL + 4, 0xD01A, 0x00, 'max', 0)])
                      + [(T1SKXL + 2, T1SKXL + 4, 'TEST 1 SKIPPED')]),
    # the suite's codes (the signals' Task 16a; the design's G5, G6, G13 and
    # rows 4, 20, 26-31): each fault an item with its own closer, at most
    # four a round, every count in fours, the suite's 1.4 s (gs), all from
    # signals.txt (sig_items: the doom once, then each fault's item, as the
    # file's {...} plays them). The 32K tape's RAM faults keep to where its
    # load and its code never are (bank 3 from power-on, as rep-closer;
    # $5000-$7FFF, above its image, $0800-$48FF, and its screen, $4C00, for
    # bank 2; the 130XE's extended banks), so the many-item checks stick
    # several bits (sim.py's --stuck, given more than once), not one bit
    # from a time after the load across zero page and the stack (the
    # plan's first way: the program runs on that RAM).
    # rep-items-3: bank 3's D4, D5 and D6 stuck at 0: three items, each 3
    # long, then 4+1, 4+2, 4+3 short, each with its closer, 1.4 s between
    # where and what, before and after the closer, in one round (the doom
    # from 23.76 s on a 48K 400/800, 28.59 s on XL3, measured: the RAM
    # summary's; 23.55 s and 28.25 s on 2031a19's, two records shorter).
    # v0.16 (the RED): one item, the bank's long once, each
    # bit's shorts straight, 1 s between groups, one closer
    **{f'rep-items-3{x}': ('diag-32k-xl-xe.cas', m + ['--stuck', '3:5:0', '--stuck', '3:6:0',
                                                      '--stuck', '3:7:0'],
                           [notes(t, round(t + 1 + notes_span(RI3), 2), RI3, quiet=True)])
       for x, m, t in (('', [], 23), ('-xl', XL3, 27.7))},
    # ... the same with POKEY out (--nopokey: its writes reach nothing): the
    # same rhythm on the console speaker, at its one pitch (about 980 Hz:
    # report.asm's delay), each beep's length and the quiet between them
    # as POKEY's (G1: the lengths are the code there). The speaker's doom
    # from 26.09 s (23.53 s before the flow-first plan's Task 19: the boot's
    # sample, inset, reads POKEY's bus, SKSTAT $D2, as a key held: 2 s, the
    # warning, the keyboard dropped; measured). No -xl twin: the speaker is
    # the suite's own on both machines (report.asm's delay, CONSOL bit 3), and
    # rep-items-3-xl holds the XL/XE's rhythm
    'rep-items-3-spk': ('diag-32k-xl-xe.cas', ['--nopokey', '--stuck', '3:5:0', '--stuck', '3:6:0',
                                               '--stuck', '3:7:0'],
                        [spknotes(23.1, round(24.1 + notes_span(RI3), 2),     # (Task 9b: the doom
                                  # at 23.60 s, measured, as before Task 19: the three-ways start
                                  # test asks POKEY first, so its bus is no held key, no 2 s warning)
                                  sig_speaker_items(20, [dict(n=3, d=d) for d in (4, 5, 6)]))]),
    # rep-items-cap: five items, the screen has the rest (G13: at most four
    # a round): the 130XE's bank 3 and its extended banks (5-8: 4+1 to 4+4
    # long) each D4 stuck at 0 (the simulator doesn't fault the extended
    # banks through bank 2's window, as the fault core doesn't:
    # xl-mode.md:128, so each is its own --stuck xN). The first round plays
    # banks 3, 5, 6 and 7 and stops: no fifth item (bank 8's) by 2 s after
    # its last closer, where a fifth's first long would start 1.4 s after
    # it (the round's pause is 3 s). The doom from 71.89 s (RICAP: the
    # errors in five banks slow the RAM test), measured (72.61 s before
    # the signals' Task 16b)
    'rep-items-cap': ('diag-32k-xl-xe.cas', XE3 + ['--stuck', '3:5:0', '--stuck', 'x0:5:0',
                                                    '--stuck', 'x1:5:0', '--stuck', 'x2:5:0',
                                                    '--stuck', 'x3:5:0'],
                      [notes(RICAP, round(RICAP + 3 + notes_span(RIC), 2), RIC, quiet=True)]),
    # rep-final-banks: the final result's bad banks (row 31), each its own
    # item: n long (above 4 as 4+n) and the closer. Banks 2 and 3's D4 stuck
    # at 0 ($5000-$BFFF: above the image and its screen); START at 26 s, in
    # the summary's code, goes on to test 1 (NOT JUDGED: RAM FAULT), START at
    # 33 s the menu, 8 at 37 s the results and the final: the doom (from
    # 38.32 s, measured), 2 long and the closer, 3 long and the closer, once
    # (the picture confirmed: QUIET). v0.16: one long, then 2 short and 3
    # short, one closer. -xl: the same on XL3 (its summary from 29 s: START
    # at 31, START at 38, 8 at 42; the doom from 43.32 s, measured)
    **{f'rep-final-banks{x}': ('diag-32k-xl-xe.cas', m + ['--stuck', '5000-C000:5:0',
                                                         '--con', f'START:{s1},START:{s2}',
                                                         '--kb', f'35:{k}:0.3'],
                               [(k + 0.5, k + 3, '0 RAM, BANKS      fail 2 3'),
                                notes(k + 0.8, round(k + 2 + notes_span(RFB), 2), RFB,
                                      quiet=True)])
       for x, m, s1, s2, k in (('', [], 26, 33, 37), ('-xl', XL3, 31, 38, 42))},
    # rep-t1-code: test 1's code (row 30): the marker (two blips, "a chip,
    # not RAM"), two long (not row 25's one: test 1's items aren't the OS
    # chip's parts), its item's number short, the closer. t1-steady's run
    # ($E123 = $00: OS $E000 unknown, item 3; a key at 10 s goes on from the
    # dead test's fault, START at the RAM summary): the doom from 53.00 s,
    # measured; the -xl twin the XL/XE's OS ($C123 = $00: OS XL/XE unknown,
    # item 3 too; a key at 12 s, START at 36 s): from 59.84 s. (52.79 and
    # 59.62 s before test 1's self-check counted the dead test's speaker
    # bank, 0.23 s more: the flow-first plan's Task 1, its fix round 1.)
    # The result line first seen at 52.00 s and 58.85 s (looks 0.05 s
    # apart); this file looks every 2 s, so its look is t + 2 (the 54.0 s
    # and 60.0 s looks: t + 1, 53.3 s, left the 400/800 the 52.0 s look,
    # the line's first frame). v0.16: one long, three short, no marker
    **{f'rep-t1-code{x}': ('diag-cart-8mbit.car', m + ['--rompoke', poke, '--kb', f'21:{k}',
                                                       '--con', f'START:{st}'],
                           [(t + 2, 'TEST 1 fail, ITEMS 3'),
                            notes(t, round(t + 1 + sig_span(30, 'suite', i=3), 2),
                                  sig_notes(30, 'suite', i=3), quiet=True)])
       for x, m, poke, k, st, t in (('', [], 'E123=00', 10, 30, 47.63),
                                    ('-xl', XL3, 'C123=00', 12, 36, 57.09))},
    # (Task 9b: the doom from 48.13 s and 57.59 s, measured, 0.5 s after t as before: test 1's
    # self-check reads 50 banks now, not 91: RL's 35, -13 s, then the three-ways plan's Task 5,
    # its row sets, +3.4 s; the 16 passes' T1X, T1XXL in that)
    # The boot disk's final result (its RESULTS piece, which has the room:
    # Task 16a's fix round 1) plays the suite's codes, rows 30 and 31, while
    # its ROM piece (3 bytes free: build.py's V16CODES) plays test 1's own
    # result as v0.16 did, so on the boot disk the two differ (the guide
    # says so). The release disk (diag-disk.atr: the slow patterns too).
    # rep-final-banks-disk: rep-final-banks' faults, banks 2 and 3 D4 at 0
    # (all of them: no piece and no screen is there); START at the RAM
    # summary (up from 33.0 s; 38.0 s on XL3), test 1 NOT JUDGED (the
    # notice from 44.37 s; 49.07 s), START the menu, 8 the results and the
    # final: the doom (from 62.38 s; 67.37 s, measured: 0.22 s later than
    # with V16CODES, RESULTS two sectors longer), 2 long and the closer, 3
    # long and the closer, once (the picture confirmed: QUIET).
    # v0.16 (the RED: RESULTS had V16CODES): one long, 2 short, 3 short,
    # one closer.
    # rep-t1-final-disk: test 1 fails on its own (t1-unstable-os's flaky
    # $E000 chip on the 400/800: items 1 and 4; the XL/XE's OS flaky in its
    # $C000 half, t1-unstable's: item 1), with no key at the RAM summary
    # (it goes on by itself): test 1's own result (the ROM piece, from
    # 57.17 s; 66.74 s) plays v0.16's code (sig_items_v16codes: one long,
    # the items' shorts, one closer; a cover: the ROM piece is as it was),
    # START the menu, 8 the results: the final (from 81.38 s; 88.37 s,
    # measured; 81.15 s and 88.15 s with V16CODES) plays each item its own
    # code, the marker, two long, the item's number short, the closer.
    # v0.16 (the RED): v0.16's code there too. No pass-beep check (row 4,
    # now in fours in RESULTS too): the final's pass needs test 7 run,
    # which is Mike's (the walk stops before it)
    **{f'rep-final-banks-disk{x}': ('diag-disk.atr', m + ['--stuck', '4000-C000:5:0',
                                                          '--con', f'START:{s1},START:{s2}',
                                                          '--kb', f'35:{k}:0.3'],
                                    [(k + 1, k + 9, '0 RAM, BANKS      fail 2 3'),
                                     notes(t, round(t + 5 + notes_span(RFB), 2), RFB, quiet=True)])
       for x, m, s1, s2, k, t in (('', [], 35, 49, 57, 58), ('-xl', XL3, 40, 54, 62, 63))},
    **{f'rep-t1-final-disk{x}': ('diag-disk.atr', m + ['--romflaky', flaky, '--con', f'START:{st}',
                                                       '--kb', f'35:{st + 8}:0.3'],
                                 [(t1 + 2, f'TEST 1 fail, ITEMS {its}'),
                                  notes(t1 - 1, round(t1 + 1 + notes_span(sig_items(
                                      30, [dict(i=i) for i in items])), 2),
                                        sig_items(30, [dict(i=i) for i in items]), quiet=True),
                                  (st + 9, st + 17, f'1 ROMS            fail {its}'),
                                  notes(tf - 3, round(tf + 1 + notes_span(sig_items(
                                      30, [dict(i=i) for i in items])), 2),
                                        sig_items(30, [dict(i=i) for i in items]), quiet=True)])
       for x, m, flaky, items, its, st, t1, tf in (
           ('', [], 'E000-E400:3', (1, 4), '1 4', 81, 61.16, 94.6),
           ('-xl', XL3, 'CC00-D000:1', (1,), '1', 81.5, 70.76, 95.1))},
    # (Task 9b: since the three-ways plan's Task 7 test 1's result is the CONSOLE piece's, which
    # plays the suite's codes as RESULTS does (the ROM piece's V16CODES went with it), 3.6 s
    # later: its doom from 61.66 s, 71.26 s on the XL, measured; START after its 18.2 s (9.3 s)
    # code, the final's doom 13.6 s after START, measured)
    # rep-passbeep-xe: "that many passed" in fours too (row 4, G5): the
    # 130XE's eight banks, four, 0.6 s, four, 2 s after the charge (from
    # 45.45 s; the beeps from 48.42 s, measured; 46.31 s and 49.27 s before
    # the signals' Task 16b moved the RAM test's code, its loops' page
    # crossings), the beeps' quiet as the file says. v0.16: eight straight
    'rep-passbeep-xe': ('diag-32k-xl-xe.cas', XE3,
                        [notes(45.1, round(48.1 + sig_span(3) + sig_span(4, 'suite', n=8), 2),
                               sig_notes(3) + sig_notes(4, 'suite', n=8)),
                         notes(47.6, round(48.1 + sig_span(3) + sig_span(4, 'suite', n=8), 2),
                               sig_notes(4, 'suite', n=8), quiet=True)]),
    # rep-badload: a tape that didn't load correctly (row 24: its image's
    # sum is wrong; D0 stuck at 1 in $4800-$48FF, the 32k+ tape's last
    # pages, which nothing runs before the sum is checked): the doom (from
    # 1.38 s, measured), one long, the suite's gs before the closer (G6's
    # 1.4 s: ruling R83), the closer, from the file. v0.16 (and V16CODES):
    # 1.0 s before the closer (0.2 s and WAITMS 800)
    **{f'rep-badload{x}': ('diag-32k-xl-xe.cas', m + ['--stuck', '4800-4900:1:1'],
                           [notes(1, round(2 + sig_span(24, 'suite'), 2), sig_notes(24, 'suite'),
                                  quiet=True)])
       for x, m in (('', []), ('-xl', XL3))},
    # The console speaker gets the fixed signals that were POKEY's alone
    # (the signals' Task 16b; G7, every sound on both outputs at once; the
    # design's rows 1, 8, 11 and 12, "Change from v0.16"), where the image
    # has the room (build.py's speaker_report prints those that keep
    # v0.16's, POKEY's alone). With POKEY out (--nopokey: its writes reach
    # nothing) the speaker's are what is heard.
    # rep-chirp-spk: the suite's start (the 32k+ tape: loaded at once, the
    # chirp from 0.00 s to 0.15 s): the chirp's three ticks on the speaker,
    # each a burst of a few milliseconds, all within the chirp. v0.16: none
    # (the speaker silent until the RAM test's first code)
    **{f'rep-chirp-spk{x}': ('diag-32k-xl-xe.cas', m + ['--nopokey'],
                             [spkticks(0, 1, 3, 0.16)])
       for x, m in (('', []), ('-xl', XL3))},
    # rep-typing-spk: a cartridge in the way (ram8k-cart800's set-up, a 48K
    # 800 with BASIC in; -xl ram16k-slotxl's, the XL/XE's slot): the
    # typing's nine clicks on the speaker too (POKEY's from 1.85 s and
    # 1.88 s, measured), each a burst of a few milliseconds, in its 0.8 s.
    # The 16k RAM tape on the XL/XE: the 8k one is a 400/800's. v0.16: none
    **{f'rep-typing-spk{x}': (img, m + ['--basic', '@BASIC', '--nopokey'],
                              [spkticks(1, 4, 9, 1.0)])
       for x, img, m in (('', 'diag-8k-01-ram.cas', []),
                         ('-xl', 'diag-16k-01-ram.cas', XL3 + ['--slot']))},
    # rep-needram-spk: a tape that needs more RAM than the machine has (the
    # 32k+ tape on a 16K 400/800; -xl a 16K XL, as a 600XL): the low tone,
    # on and off (row 11: POKEY's 220 Hz, 0.6 s on and off, from 0.00 s,
    # measured), on the speaker as on POKEY: each beep with its note, at
    # its pitch. v0.16: POKEY's alone
    **{f'rep-needram-spk{x}': ('diag-32k-xl-xe.cas', m + ['--ram', '0x4000'],
                               [spkaspokey(0, 4)])
       for x, m in (('', []), ('-xl', XL3))},
    # the long memory test with the PIA bad from power-on (A0 at 0; its tape
    # loads as the 32K tape does): the PIA its boot found bad (FOUND: ? (PIA
    # BAD)) is a fault (D3's R72, G10). It runs its passes as ever (a key at
    # 40 s: two passes, the second after the first's result; both machines
    # run it as a 48K 400/800, MACHINE 0), but the border is red from the
    # first pass (1.91 s), never green or the pass flash ($C8, $CC) and never
    # the charge (AUDF1 81); the summary (from 72.4 s, measured) says RAM
    # PASSED  PIA BAD under RESULT: NO ERRORS, never ALL PASSED, and the doom
    # follows (AUDF1 121 at 73.35 s). R at 80 s: the test again (mtagain)
    # keeps the boot's PIABAD: the machine line still FOUND: ? (PIA BAD),
    # never FOUND: 400/800, and still red. b15cc2b: green throughout, ALL
    # PASSED and the charge twice under FOUND: ? (PIA BAD); after R, FOUND:
    # 400/800 and green. mem-*-good: the same with no fault (covers): ALL
    # PASSED, green and the charge, never red (the summary from 44.3 s on
    # the XL/XE, its 64K and bank 4; 36.9 s on the 400/800; a key at 20 s:
    # one pass)
    **{f'mem-{c}-pia-a0': ('diag-16k-memtest.cas',
                           m + ['--piaa0', '0', '--kb', '21:40:0.25,28:80:0.2'],
                           [(72, 'FOUND: ? (PIA BAD)'), (88, '!FOUND: 400/800'),
                            (70, 80, 'PASSES 2'), (70, 80, 'RESULT: NO ERRORS'),
                            (70, 80, 'RAM PASSED  PIA BAD'), (88, '!ALL PASSED'),
                            (1.5, 88, '!COLBK $C8'), (1.5, 88, '!COLBK $CC'),
                            ('ev', 1, 3, 0xD01A, 0x34, 'min', 1),
                            ('ev', 72, 80, 0xD200, 121, 'min', 1),
                            ('ev', 1, 88, 0xD01A, 0xC8, 'max', 0),
                            ('ev', 1, 88, 0xD01A, 0xCC, 'max', 0),
                            ('ev', 1, 88, 0xD200, 81, 'max', 0),
                            (81, 88, 'SPACE/START/]: END AFTER PASS'), (81, 88, 'FOUND: ? (PIA BAD)')])
       for c, m in (('xl', XL3), ('800', []))},
    # ... and with no picture (--vcounttop 90: VCOUNT never reaches 100, so
    # the display checks fail, DISPOK 0; its wrap still keeps the clock), so
    # the pass's end is heard: its pulse (a key at 20 s: one pass, its end
    # at 35.03 s, measured) red with the doom's first note (C_FLASH $38,
    # AUDF1 121), never the green flash and the charge's first note ($CC,
    # AUDF1 81), then the doom (its last note, AUDF1 172 at 37.06 s).
    # b15cc2b: the green pulse (35.20 s), then the charge twice and green
    **{f'mem-{c}-pia-a0-nopic': ('diag-16k-memtest.cas',
                                 m + ['--piaa0', '0', '--vcounttop', '90', '--kb', '21:20:0.25'],
                                 [('ev', 1, 3, 0xD01A, 0x34, 'min', 1),
                                  ('ev', 34.5, 36, 0xD01A, 0x38, 'min', 1),
                                  ('ev', 34.5, 36, 0xD200, 121, 'min', 1),
                                  ('ev', 36, 45, 0xD200, 172, 'min', 1),
                                  ('ev', 1, 45, 0xD01A, 0xC8, 'max', 0),
                                  ('ev', 1, 45, 0xD01A, 0xCC, 'max', 0),
                                  ('ev', 1, 45, 0xD200, 81, 'max', 0)])
       for c, m in (('xl', XL3), ('800', []))},
    **{f'mem-{c}-good': ('diag-16k-memtest.cas', m + ['--kb', '21:20:0.25'],
                         [(50, f'FOUND: {f}'), (50, 'ALL PASSED'), (50, '!PIA BAD'),
                          (46, 50, 'COLBK $C8'),
                          ('ev', 36, 50, 0xD200, 81, 'min', 1),
                          ('ev', 1, 50, 0xD01A, 0x34, 'max', 0)])
       for c, m, f in (('xl', XL3, 'XL/XE  RAM 64K'), ('800', [], '400/800  RAM 48K'))},
    # R at the end (mtagain) starts afresh: it clears the results and first
    # errors, BSS $40-$CD, keeping the boot's INSTAT and PIABAD ($CE, the
    # three-ways plan's Task 2b: 3w-start-16kmem-retest; $CF: mem-*-pia-a0). A
    # stuck bit at $B000-$B0FF (bank 3; clear of copy B, the screen and BSS
    # on both machines) fills bank 3's entries in the first pass (a key at
    # 20 s: B3 D4 on the summary, up from 37.0 s on the 400/800, 44.5 s on
    # the XL/XE); R, pressed during the code's tones (latched: rpkey's
    # SLATCH), is taken at the first pause, after the code's closer and its
    # 1.4 s (about 50.7 s / 58.1 s, measured: 48.4 s / 56.0 s before the
    # signals' Task 16a's longer code): the test again (KEY: END AFTER
    # PASS), and at the run's end (the peek, 52.5 s / 60 s, before the new
    # pass's first error at $B000, about 3 s after the pause) every byte of
    # $40-$CD is 0, the reporter's own bytes ($4A-$4E) among them (a mutant
    # clearing $40-$CF passes these
    # and fails mem-*-pia-a0). e6ebdc4: R stored BSS+$CE alone (mg_c1 with
    # X >= $80: BPL ended it at once), so bank 3's bits, count, first
    # address and values stayed (D3 Task 12b's review)
    **{f'mem-{c}-retest': ('diag-16k-memtest.cas',
                           m + ['--stuck', 'B000-B100:5:0', '--kb', f'21:20:0.25,28:{r}:3',
                                '--bss', hex(membss(c == 'xl')), '--peek', '40-CD'],
                           [(t0, t0 + 6, 'B3 D4  FIRST 1'), (t1 - 1.5, t1, 'SPACE/START/]: END AFTER PASS'),
                            ('fn', t1, _rcleared)])
       for c, m, r, t0, t1 in (('xl', XL3, 49.5, 44, 60), ('800', [], 42, 36, 52.5))},
    # The flow-first plan's Task 19: the tapes and disks read a key only once
    # its chip answers, as the cartridge since its Task 17 (INOK, vars.asm:
    # the boot's inset, display.asm, after its PIA check: the keyboard
    # trusted, POKEY loaded the image; the console keys and fire by
    # probe.asm's P_GTIA; the sticks by the PIA's check; then the inputs held
    # now, insamp.asm), and their tests say NOT TESTED with their part out
    # (Task 18's, carried in). The 32k+ tape on a machine with GTIA out from
    # power-on: its RAM summary goes on by itself (up by 20 s, measured; a
    # 400/800's bus reads the console keys held, so before the count never
    # started and the run stopped there), test 1 (its result by 50 s), then
    # 3 (a key every 10 s from 60 s: test 1's result, the menu, test 3):
    # TEST 3 NOT TESTED (GTIA), never PASS (the 400/800's bus read as all
    # three keys seen; the XL/XE's $FF bus as none: before, test 3 waited,
    # a fail at best)
    # ... START held from power-on (the plan's re-review R1 on a tape): the
    # warning and HELD: START on the RAM test's screen (row 21, by 5 s), the
    # summary goes on by itself (START dropped: before, held, it stopped the
    # count and the run for good), test 1's page by 50 s (from 40 s)
    **{f'si-tape32-stuck{x}': ('diag-32k-xl-xe.cas', m + ['--con', 'START:0:999'],
                               [(10, '21|HELD: START'), (50, '#1#roms#')])
       for x, m in (('', []), ('-xl', XL3))},
    # ... a good machine (covers): INOK 7, every group trusted, none held
    **{f'si-tape-good{x}': ('diag-32k-xl-xe.cas', m + ['--bss', hex(imgbss('diag-32k-xl-xe')),
                                                      '--peek', 'D7-D7'],
                            [(30, 'summary'), (30, '!HELD:'), inok(30, 0x07)])
       for x, m in (('', []), ('-xl', XL3))},
    # The long memory test (tape 2: diag-16k-memtest) with POKEY out from 20
    # s, in its first pass: its keyboard read only while POKEY answers
    # (tick: IRQST's disabled bits 1, 8 reads running; INOK bit 0 cleared
    # once they don't), so a 400/800's bus ($D2: a key latched and held)
    # doesn't stop it: it goes on pass after pass (before: ENDING AFTER PASS
    # from 20 s, the summary after its first pass). The XL/XE's $FF bus
    # reads no key either way (a cover)
    # diag-8k-03-input with VCOUNT stuck at 0 (no picture: its tests by
    # sound): its frame waits counted, a frame by the CPU with no clock
    # (D3's FX3 gave it BAREVC, no room, and it hung at its first wait,
    # silent; the flow-first plan's Task 19 took BAREVC out: system/
    # common.asm's vsync everywhere). START at 20 s ends test 2 (keys never
    # pressed: its doom at 21.25 s, measured), START at 30 s goes on, test
    # 3's START, SELECT, OPTION and START's yes at 55 s: the final's doom
    # (test 2's fail) from 56.25 s, by 120 s
    'vc-stuck0-8k03': ('diag-8k-03-input.cas',
                       ['--vcountstuck', '0', '--con',
                        'START:20,START:30,START:40,SELECT:42,OPTION:44,START:55'],
                       [('ev', 20, 25, 0xD200, 121, 'min', 1),
                        ('ev', 55, 120, 0xD200, 172, 'min', 1)]),
    **{f'si-tape-memtest-nopokeyat{x}': ('diag-16k-memtest.cas', m + ['--nopokeyat', '20'],
                                         [(T, 'PASSES 2'), (T, '!ENDING AFTER PASS')])
       for x, m, T in (('', [], 150), ('-xl', XL3, 150))},
    # ... and its console keys and fire (rwait's, by INOK bit 1: Task 19's
    # review I2, R): GTIA out from power-on on a 400/800, whose bus reads a
    # console key down: pass after pass (PASSES 4 at 150 s, measured); with
    # the gate out the bus ends it (ENDING AFTER PASS at 30 s, the summary
    # at 60 s). The XL/XE's $FF bus reads none either way: no twin
}
# An 8K tape in parts (the three-ways plan's Task 8: every 8K tape): its
# program runs only once its start part has loaded it, PARTOFF seconds later than when the
# tape was one part (the start part's boot, 2.0 s to its first read, and the program's
# records, 2.46 s each, less what the program's own start no longer does; measured: each
# program's first screen or result against the build before, 2126853). The checks above keep
# their times as from the program's start, as they were measured; _late adds the load to
# each: an assert's times (a window from 0 stays from 0) and the presses' in the options
# (--key, --kb, --con, --joy; one held from 0 stays)
# (The ROM tape's was 88.7 in the final review's fix wave's first form, whose bounded waitrel, 49
# bytes in the program, took it 13 bytes over a page: 36 records for 34. With ruling FW-1 the
# time-out's code is in low RAM, the program 28 bytes shorter: 34 records and 83.8 again (its
# start part two records longer for wrlow: test 1's result from 89.4 s, measured, inside every
# window as it is).)
PARTOFF = {'diag-8k-01-ram.cas': 95.4, 'diag-8k-02-rom.cas': 83.8, 'diag-8k-03-input.cas': 89.1}


def _late(off, args, want):
    mv = lambda t: round(t + off, 2) if t else t

    def arg(flag, v):
        if flag == '--key':
            return ','.join(str(mv(float(t))) for t in v.split(','))
        if flag in ('--kb', '--con', '--joy'):
            return ','.join(':'.join([p[0], str(mv(float(p[1]))), *p[2:]]) if len(p) > 1 else x
                            for x in v.split(',') for p in [x.split(':')])
        return v

    def late(a):
        if a[0] == 'ev':
            return ('ev', mv(a[1]), mv(a[2]), *a[3:])
        if a[0] == 'fn' and isinstance(a[2], functools.partial) and a[2].func is _spkticks:
            t0, t1, *rest = a[2].args
            return ('fn', mv(a[1]), functools.partial(_spkticks, mv(t0), mv(t1), *rest))
        if a[0] == 'fn':
            return ('fn', mv(a[1]), a[2])
        return a if a[0] == 'out' else (*[mv(t) for t in a[:-1]], a[-1])
    return [arg(args[i - 1], a) if i else a for i, a in enumerate(args)], [late(a) for a in want]


CHECKS.update({n: (c[0], *_late(PARTOFF[c[0]], c[1], c[2])) for n, c in CHECKS.items() if c[0] in PARTOFF})
# The three ways (ruling R-3W): the checks tools/controls.py makes from its one table (the
# cartridge's suite, the tapes): 3w-..., none named as a check above
import controls   # noqa: E402
def _nostop(screens, events, out):
    """('fn'): the long memory test's STOPREQ 0 at the run's end (controls.py's _stopreq)."""
    sr = controls._stopreq(out)
    return [] if sr == '00' else [f'STOPREQ {sr} at the end, not 00 (a stop from the bus)']


# Ruling FW-1 on the tapes (the cartridge's: deadtest.py's wr-stuck-*): an input stuck after the
# start test is dropped at waitrel's time-out (5.6 s here), alone, INSTAT and INOK peeked at the
# end. wr-stuck-8k02: the 8K ROM tape's program (a part: wrdrop in low RAM, WRLOW, which its
# start part put there), START from 95 s, at its end's result (from 89.4 s: the test again):
# the console keys dropped, START named (INOK $0D). wr-stuck-8k05: the sound tape the same, START
# from 105 s, at its result. wr-stuck-16k03: the 16k hello tape (a one-part tape, WRSAMP: the
# start test's sample again), START from 190 s, after its start test: INSTAT's console bit held
# ($2D), INOK $0D
CHECKS.update({
    f'wr-stuck-{k}': (f'{stem}.cas', ['--con', f'START:{t}:999', '--bss', controls.bssof(stem)] + controls.PEEK,
                      [('fn', t + 15, functools.partial(controls._status, st, 0x0D, 0, False, None))])
    for k, stem, t, st in (('8k02', 'diag-8k-02-rom', 95, 0x0F), ('8k05', 'diag-8k-05-sound', 105, 0x0F),
                           ('16k03', 'diag-16k-03-hello', 190, 0x2D))})
_3W = controls.checks('carttest')
assert not set(_3W) & set(CHECKS)
CHECKS.update(_3W)
# GTIA out from power-on (the plan's si-* on a tape, above): no picture since the three-ways
# plan's ruling T2c-1 (DISPOK 0: no text to read, no menu), so peeked (Task 9b; they read
# the screen before, and failed). si-tape32-nogtia: the 32k+ tape, SPACE, Y and right in
# turn every 8 s (controls.py's 3w-out-*: START is GTIA's), its RAM summary on by itself,
# test 1, then the tests in order: by 360 s the results, every test whose part is there run,
# test 3 (the console keys, GTIA's) and 7 (the picture) never (_nopic). si-tape-memtest-
# nogtia: the 16k long memory test, a 400/800's bus reading a console key down: STOPREQ 0 at
# 150 s (with rwait's gate out the bus ended it; the XL/XE's $FF bus reads none: no twin)
CHECKS.update({
    **{f'si-tape32-nogtia{x}': (
        'diag-32k-xl-xe.cas',
        controls.merged(m + ['--nogtia', '--kb', ','.join(f'21:{t}:1,2B:{t + 2}:1' for t in range(4, 360, 8)),
                             '--joy', ','.join(f'RIGHT:{t + 6}:1' for t in range(4, 360, 8)),
                             '--bss', hex(imgbss('diag-32k-xl-xe')), '--peek', 'E0-F0']),
        [('fn', 360, functools.partial(controls._nopic, 360, controls.NTRUN['gtia'] | controls.NTRUN['antic']))])
       for x, m in (('', []), ('-xl', XL3))},
    'si-tape-memtest-nogtia': ('diag-16k-memtest.cas', ['--nogtia'] + controls.mempeek('16kmem', False),
                               [('fn', 150, _nostop)]),
})



def sim(image, args, end, step=STEP):
    """Run the simulator: ({time: screen text}, [(line, reg, value)], stdout,
    suitepool.ended()'s misses: none if the run went to its end)."""
    xl = '--xl' in args or '--xe' in args
    with tempfile.TemporaryDirectory() as tmp:
        ev = Path(tmp) / 'ev.txt'
        cmd = [sys.executable, str(TOOLS / 'sim.py'), str(BUILD / image),
               *[str(BASIC) if x == '@BASIC'
                 else re.sub(r'@([0-9A-Fa-f]{8})$', lambda m: str(sysrom(m.group(1).upper())), x)
                 for x in args],
               *([] if '--osrom' in args else ['--osrom', str(OSXL if xl else OS800)]),
               '--events', str(ev),
               '--snap', ','.join(str(round(step * i, 2)) for i in range(1, int(end / step) + 1)),
               '--until', str(end + 0.5), '--seconds', '9999']
        proc = simpool.run(cmd)  # (a broker's slot, here or on another machine)
        out, died = proc.stdout, suitepool.ended(proc)
        events = [tuple(int(x, 16) if i else int(x) for i, x in enumerate(ln.split()))
                  for ln in ev.read_text().splitlines()] if ev.exists() else []
    screens, cur = {}, None
    for line in out.splitlines():
        if line.startswith('--- screen at '):
            cur = float(line.split()[3])
            screens[cur] = line + '\n'
        elif line.startswith('serial'):
            pass                 # (sim.py's serial: lines repeat the screen's text:
                                 # not part of the last screen)
        elif cur is not None:
            screens[cur] += line + '\n'
    return screens, events, out, died


def one(name, check, step=STEP):
    """Run one check and print its block (its line, PASS or FAIL; its
    misses; the last screen): the misses, counted.
    A check: (image in build/, simulator options, [(time s, text) | (after
    s, time s, text) | ('ev', from s, to s, register, value, 'min'|'max',
    count) | ('out', text[, time s]): text in the simulator's own output by
    then (5 s if no time), '!text': not in it | ('fn', time s, f): f(screens,
    events, output) of the run to that time, its misses (strings)]).
    A run that didn't go to its end is a miss whatever the check asks
    (sim()'s last value). Image None: no run (a check of the build's own
    files: its 'fn's only, given no screens, events or output)."""
    image, args, want = check
    bad = 0
    texts = [w if len(w) == 3 else (0, *w) for w in want if w[0] not in ('ev', 'out', 'fn')]
    evs = [w for w in want if w[0] == 'ev']
    outs = [w[1] for w in want if w[0] == 'out']
    fns = [w for w in want if w[0] == 'fn']
    end = max([t for _, t, _ in texts] + [w[2] for w in evs] + [STEP] + [w[1] for w in fns]
              + [w[2] if len(w) > 2 else 5 for w in want if w[0] == 'out'])
    screens, events, out, died = sim(image, args, end, step) if image else ({}, [], '', [])
    seen = lambda t0, t, text: any(text in sc for at, sc in screens.items() if t0 < at <= t)
    miss = died + [f'by {t} s: {"seen" if text.startswith("!") else "never"} {text!r}'
                   for t0, t, text in texts
                   if (seen(t0, t, text[1:]) if text.startswith('!') else not seen(t0, t, text))]
    for _, t0, t1, reg, val, op, n in evs:
        c = sum(1 for ln, r, v in events
                if r == reg and v == val and t0 * LINES_PER_S <= ln < t1 * LINES_PER_S)
        if (c < n) if op == 'min' else (c > n):
            miss.append(f'{t0}-{t1} s: ${reg:04X} = ${val:02X} written {c} times '
                        f'({op} {n})')
    miss += [f'not in the output: {o!r}' for o in outs
             if not o.startswith('!') and o not in out]
    miss += [f'in the output: {o[1:]!r}' for o in outs
             if o.startswith('!') and o[1:] in out]
    for _, _, f in fns:
        miss += f(screens, events, out)
    print(f'{name}: {"PASS" if not miss else "FAIL"}')
    for m in miss:
        bad += 1
        print(' ', m)
    if miss:
        last = max(screens, default=None)
        print(screens.get(last) or out[-2000:])
    return bad


def captured(item):
    """(a process of suitepool.each) one check, (name, check, step): (name,
    its misses counted, its block as text)."""
    import contextlib
    import io
    name, check, step = item
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        bad = one(name, check, step)
    return name, bad, buf.getvalue()


SWEEP = re.compile(r'-s(\d+)$')     # a seed sweep's check: ...-sK, its seed K


def sweep_seed(name):
    """A seed sweep's check's seed K (its name ends -sK), else 0."""
    m = SWEEP.search(name)
    return int(m[1]) if m else 0


def seeds_arg(args):
    """(--seeds' N or None, args without it): run() skips a seed sweep's
    check ...-sK with K above N (None: every seed)."""
    args = list(args)
    n = None
    while '--seeds' in args:
        i = args.index('--seeds')
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            sys.exit("--seeds N: each seed sweep's checks up to seed N, 0 or more")
        n = int(args[i + 1])
        del args[i:i + 2]
    return n, args


def run(checks, names, step=STEP, jobs=None, seeds=None):
    """Run the named checks (all of them if none; one()'s format), jobs at
    once (None: one per core), each its own simulator: the misses, counted.
    The blocks are printed in the checks' order, each when it and those
    before it are done. seeds (seeds_arg): a seed sweep's checks past seed
    seeds are skipped, and a line says how many."""
    names = names or list(checks)
    if seeds is not None:
        kept = [n for n in names if sweep_seed(n) <= seeds]
        if len(kept) < len(names):
            print(f'(--seeds {seeds}: {len(names) - len(kept)} checks of later seeds skipped)')
        names = kept
    bad = 0
    for _, b, out in suitepool.each(captured, [(n, checks[n], step) for n in names], jobs):
        print(out, end='')
        sys.stdout.flush()
        bad += b
    return bad


def main():
    jobs, names = suitepool.jobs_arg(sys.argv[1:])
    seeds, names = seeds_arg(names)
    sys.exit(1 if run(CHECKS, names, jobs=jobs, seeds=seeds) else 0)


if __name__ == '__main__':
    main()
