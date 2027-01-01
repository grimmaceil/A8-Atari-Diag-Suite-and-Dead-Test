#!/usr/bin/env python3
"""The dead test in the simulator (tools/sim.py), as carttest.py checks the
rest of the cartridge.

  python tools/deadtest.py            every check
  python tools/deadtest.py op-page-text op-800-good-line     only these
  python tools/deadtest.py --static   what needs no run of the cartridge: the standalone's stage B
                                      (no stack, zero page or indirect use, no OS ROM reads);
                                      sim.py's models (VCOUNT stuck, the PIA's selects, POKEY,
                                      its timers, the empty buses, port B's pins, the serial
                                      port); POKEY's parts by its row; every PIA write in the
                                      dead banks at a listed site; the suite's VCOUNT loops
                                      counted (FX3) and its PIA check before its machine test;
                                      the signals file and the tone tables as built (R75);
                                      the hint rows within 40 columns
  python tools/deadtest.py --words    the words' files (their player: op-word-regs)
  python tools/deadtest.py --layout   every bank's tail in the 8 Mbit image
                                      (the dead banks one run from DEADBK), and its .car is
                                      type 75, the
                                      .bin after a header; the suite's font
                                      where its screens take it from
  python tools/deadtest.py --jobs N   N checks at once (the default run, the
                                      named checks; suitepool.py;
                                      without it, one per core)
  python tools/deadtest.py --seeds N  a seed sweep's checks (named ...-sK)
                                      only up to seed N (the default run and
                                      the named checks; without it, every
                                      seed: carttest.seeds_arg)

Checks run images in build/ with the real OS ROM, as carttest.py does
(the same check format, carttest.run's way, with the known gaps:
KNOWN_GAPS, checks that FAIL on purpose until a later task cures them,
reported KNOWN GAP and not counted; one that PASSes is a FAIL; --static
checks the list and the mechanism). build/scratch/old42.car is the 8
Mbit image as an older 8 Mbit cartridge (.car type 42: it powers up in
bank 127), made before the checks run.
"""
import bisect
import collections
import functools
import json
import random
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carttest   # noqa: E402
import suitepool   # noqa: E402
from mkromid import chipline   # noqa: E402
from mkromid import POK_NONE, pokey_out, pokey_text   # noqa: E402 (Task D2)
import mkromid   # noqa: E402 (the OS rows' chips)
import mkdtext   # noqa: E402 (text.txt's lines: Task D4's keys rows)
import mkrows   # noqa: E402 (the one page's table: the one-page plan's Task 1)
from carttest import BUS800, XE3, XL3   # noqa: E402 (D3's machines)
from carttest import GO8M, GO8M_KEY   # noqa: E402 (a key in the pass's hold: the flow-first plan's Task 2)
from carttest import T1X, T1XXL   # noqa: E402 (test 1's 16 passes: the flow-first plan's Task 16)
from carttest import PINLOG, pb_safe, _pb_safe   # noqa: E402, F401 (port B's pins: Tasks 5-7)
from carttest import sig_items, sig_notes, sig_speaker   # noqa: E402 (the signals' notes)
# The walks with VCOUNT stuck or short (st-vc*, st-t7-nopic, vc-top110*): S(k), k s after the dead test's hand-over (5.56 s on
# the 400/800, 5.66 s on XL3: T_HO, below), test 1's presses, from k = 98, its 16 passes later (T1X, T1XXL). XL3's RAM test and
# test 1 take longer: 1 s, and with no picture 2.5 s
def since(ho, t1):
    return lambda k: ho + k + (t1 if k >= 98 else 0)


# The flow-first plan's Task 17 (the suite's inputs, INOK): T_HO, a part
# out from just after GO8M's hand-over (17.35 s on the 400/800 and XL3)
# and before the suite's boot asks its chips (test 2's bank's inboot,
# entered at 18.21 s on both: measured on Task 17's build);
# SUITEPEEK: the cartridge suite's BSS bytes for suitebss (the plan's
# helper: INOK $D7, NOCLK $EC)
T_HO = 5.9         # (the one-page dead test: the hand-over at 5.62 s, 5.82 s on XL3 and XE3: 5.72 to 5.74 before the MMU's row, by the
#   simulator's START at 1 s as the first page is judged)
SUITEPEEK = ['--bss', '0x0800', '--peek', '40-EC']
BUILD = carttest.BUILD


def suitestart():
    """--carpoke's bytes that start the cartridge in its suite, no dead test before it: bank 0's start
    vector to a stub in its fill at $BF00: INSTAT $0F, as the dead test leaves it on a good
    machine, then the tail's way to bank 0; and the bank's sum."""
    if not (BUILD / 'diag-cart-8mbit.bin').exists():
        return ''
    b = (BUILD / 'diag-cart-8mbit.bin').read_bytes()[:0x2000]
    new = {0xBF00 + i: v for i, v in enumerate((0xA9, 0x0F, 0x8D, 0xCE, 0x08, 0x4C, 0xE0, 0xBF))} | {0xBFFE: 0, 0xBFFF: 0xBF}
    n = (b[0x1FEE] | b[0x1FEF] << 8) + sum(v - b[a - 0xA000] for a, v in new.items())
    return ','.join(f'0:{a:04X}={v:02X}' for a, v in {**new, 0xBFEE: n & 255, 0xBFEF: n >> 8 & 255}.items())


SUITE = ['--carpoke', suitestart(), '--dtres', '00' * 14 + 'FFFF']       # (no dead test before it: its rows OK, BANK 4 and BASIC not run, as it hands them)
# The flow-first plan's Task 18 (every test ends by an input the fault
# leaves; NOT TESTED; tests 2-6 with no frame clock): its walks, measured on
# its build (the presses after test 1's result, up from about 116 s on the
# 400/800 and 124 s on XL3 with a part out at T_HO, 111 s with timer 4 dead
# and the hand-over at 8 s, 101 s with the PIA bad). A list of keys holds
# GO8M's key too (sim.py takes one --kb: a second would drop the first).
# WALK_NOPOKEY: POKEY out (INOK 6: the console keys and the sticks): START
# leaves test 1's result for the menu, START runs test 2 (NOT TESTED), START
# back to the menu (test 3's line), SELECT twice (test 5's), START.
WALK_NOPOKEY = ['--con', 'START:125,START:131,START:145,SELECT:149,SELECT:151,START:155']
# WALK_T4: timer 4 dead from power-on: START at 8 s held 1.6 s hands over
# (si-t4-key's); START to the menu, SELECT four times (test 6's line),
# START; each of its four voices and the "hello" a START (yes): its result
# about 171 s (XL3)
WALK_T4 = ['--con', 'START:8:1.6,START:115,SELECT:120,SELECT:122,SELECT:124,SELECT:126,'
           'START:130,START:136,START:140,START:144,START:148,START:160,START:170']
# WALK_PIA: the PIA bad from the hand-over (A0 at 0: INOK 3): a key to the
# menu, 4 (NOT TESTED)
WALK_PIA = ['--kb', f'{GO8M_KEY},21:110,18:116']     # (SPACE: the three-ways plan's go-on key)
# RIGHTS: POKEY and GTIA out (INOK 4: the sticks alone; since the three-ways
# plan's Task 3 right goes on, is yes and ends test 2, left only skips): RIGHT,
# a 0.5 s tap (the spec's), every 5 s from 125 s, after test 1's result on both
# machines: each result, the questions (yes); test 4's own wait none of them
# ends (the sticks are what it tests): its NOIN does (about 4.3 s). (Every 6 s,
# 0.3 s, as the old LEFTS: a fault's round with POKEY out is about 6 s too, and
# the taps fell in its doom's quiet, where only START is kept: never seen.)
# NOPIC: the no-picture judge's peek (GTIA out is no picture: ruling T2c-1,
# controls.py's _nopic: the tests in order to the results page, an out part's
# never run); GOS: SPACE and right in turn, every 5 s from 118 s
RIGHTS = ['--joy', ','.join(f'RIGHT:{t}:0.5' for t in range(125, 400, 5))]
NOPIC = ['--bss', '0x0800', '--peek', 'E0-F0']
GOS = ['--kb', f'{GO8M_KEY},' + ','.join(f'21:{t}:0.3' for t in range(118, 400, 10)),
       '--joy', ','.join(f'RIGHT:{t}:0.3' for t in range(123, 400, 10))]


def _testmin(t1, n, screens, events, out):
    """('fn', ...): TEST (BSS $08E0) n or more at the end (the check gives NOPIC's peek)."""
    m = re.search(r'^BSS \$0800 \+E0: ([0-9A-F]{2})', out, re.M)
    return [] if m and int(m[1], 16) >= n else [f'by {t1} s: TEST under {n} (or no peek of $08E0)']


def tests_left(**res):
    """sim.py's DT_T line: what tests 2 to 7 left for the menu, a result's name each, none: not run."""
    return 'DT_T[2..7] ' + ' '.join(f"{mkrows.row(k)['results'][res[k]][0] if k in res else 255:02X}" for k in
                                    ('KEYBOARD', 'CONSOLE', 'JOYSTICKS', 'PADDLES', 'SOUND', 'PICTURE')) if (BUILD / 'rows.json').exists() else ''


def _ranwith(t1, row, syms, screens, events, out):
    """('fn', ...): row's test run, and its result one of syms."""
    m = re.search(r'^DT_T\[2\.\.7\]((?: [0-9A-F]{2}){6})', out, re.M)
    r = mkrows.row(row)
    got = int(m[1].split()[int(r['screens'][0][1]) - 2], 16) if m else -1
    return [f'by {t1} s: {row} left {got}, not {" or ".join(syms)}'] * (got not in [r['results'][k][0] for k in syms])


def nopic(t1, nt):
    """('fn', t1, f): no picture (controls.py's _nopic): the results page reached by t1, every
    test whose part is there run, none of nt's (MRUN's bits; 7's, $40, always: it needs the
    picture). The check gives NOPIC's peek."""
    import controls
    return ('fn', t1, functools.partial(controls._nopic, t1, nt | 0x40))


def vc0keys(S, n=11):
    """The flow-first plan's Task 18: the walk with VCOUNT stuck (no frame
    clock, no picture: no menu, the tests in order), S(k) k s after the
    hand-over, by START at 1 s (since()): START at S(50) leaves the RAM summary's fault; from S(100), test 1's
    result up, START every 4 s and Y every 4 s between: test 2 runs and START
    ends it (S(104): item 2, the keys not pressed); test 3, Y (a key: its
    console keys not seen, items 1-3), START to its speaker's question; test
    4, Y ends it; test 5, Y to the check, START ends it; test 6, four voices
    and the "hello" each a START or a Y; test 7, NOT TESTED (NO PICTURE)
    from about S(140); START at S(144) leaves its notice: the final result
    (a fault: ANTIC). n + 1 STARTs and n Ys: none after the final.
    (Task 9b: SPACE for Y: since the three-ways plan test 3's go on is SPACE or right, not any
    key, and Y left it waiting; SPACE ends test 4 and goes on at test 5 as Y did, and is no
    answer at test 6's questions, START answers them: test 6 from S(126.25), its hello's
    speaker word at S(143.42), test 7's notice from S(148.37), START at S(152) leaves it,
    measured; so n + 3 STARTs)"""
    return ['--kb', ','.join(f'21:{S(102) + 4 * k:.3f}' for k in range(n)),
            '--con', ','.join([f'START:{S(50):.3f}'] + [f'START:{S(100) + 4 * k:.3f}'
                                                        for k in range(n + 3)])]
DEADBK = 4                      # the first dead bank: the cold start and each round's start
                                # (start.asm):
                                # the build's (deadbk(), below), this with no build yet (bank 4
                                # since the bank-budget study's BB1 took the hello's bank out)


def deadbk():
    """DEADBK as the build has it: bank 1's .lab names it on its MADS
    command line (build.py's build_car: -d:DEADBK=N; read there, not from a
    dead bank's .lab, which an older layout may have left in build/); with
    no build, DEADBK above."""
    path = BUILD / 'cart8m-sysa.lab'
    if path.exists():
        with open(path, encoding='latin-1') as fh:
            m = re.search(r' -d:DEADBK=(\d+)', fh.read(4096))
        if m:
            return int(m[1])
    return DEADBK


DEADBK = deadbk()                # (every check takes the build's: the plan's bank-number rule)
SCRATCH = BUILD / 'scratch'
TRC0 = SCRATCH / 'tr-e0c0.rom'    # (trc0(): mach-tr-c0e0-settle's OS ROM)

FOUND48 = ' 400/800 48K\n'    # (the machine and all its RAM, at the right edge of the menu's row 23)


def lines_of(path):
    """A build file's lines (latin-1), the file closed again: a bank's
    .lab or .lst, read by --static for every dead bank. (Left open, under
    PyPy they stay open until a collection: with the plain banks' six more
    banks the static run on the bench hub ran out of file handles.)"""
    with open(path, encoding='latin-1') as f:
        return f.readlines()


def head_of(path, n):
    """A build file's first n characters (its MADS command line), the
    file closed again (lines_of's reason)."""
    with open(path, encoding='latin-1') as f:
        return f.read(n)


def ridsyms():
    """build/ridbanks.asm's symbols (build.py's rid_layout and word banks)."""
    syms = {}
    for ln in lines_of(BUILD / 'ridbanks.asm'):
        p = ln.split()
        if len(p) == 3 and p[1] == '=':
            syms[p[0]] = int(p[2])
    return syms


def after(a, b, t1):
    """('fn', ...): by t1 s a screen matches a (a regex), a later one
    matches b, and none matches both (one screen, then the other)."""
    return ('fn', t1, functools.partial(_after, a, b, t1))


def _after(a, b, t1, screens, events, out):
    sc = [(t, s) for t, s in sorted(screens.items()) if t <= t1]
    ta = next((t for t, s in sc if re.search(a, s, re.M)), None)
    tb = next((t for t, s in sc if ta is not None and t > ta and re.search(b, s, re.M)), None)
    both = next((t for t, s in sc if re.search(a, s, re.M) and re.search(b, s, re.M)), None)
    return ([f'by {t1} s: never a screen matching {a!r}'] if ta is None else
            [f'by {t1} s: no screen matching {b!r} after {ta} s'] if tb is None else
            [f'{both} s: one screen matches both {a!r} and {b!r}'] if both is not None else [])


# The words on POKEY, then on the console speaker (Task PO; Mike,
# 2026-12-18: never both at once): each part of a word has a POKEY entry,
# n, and a speaker one, $80 + n (speak.asm). A word's span is the word
# banks' time, to the scan line (sim.py's $D500 events: a bank switched
# in).
LPS = carttest.LINES_PER_S


def wordlen(name):
    """Word name's scan lines: its file's samples (levels())."""
    return len(levels(name)[0])


AUDC1 = 0xD201


def never(pattern, t1=45, run=1):
    """('fn', ...): no screen up to t1 s has a line matching pattern (a
    regex), e.g. any OS $F000 line that ends in PASS; run 2: not at two
    looks running (one look can fall in the frame a kernel screen comes on
    in, which sim.py walks from the pointer as it is then: outcycle())."""
    return ('fn', t1, functools.partial(_never, pattern, t1, run))


def _never(pattern, t1, run, screens, events, out):
    ts = [t for t in sorted(screens) if t <= t1]
    at = [i for i, t in enumerate(ts) if re.search(pattern, screens[t], re.M)]
    at = [i for i in at if run == 1 or i + 1 in at]
    return [f'by {t1} s: seen {re.search(pattern, screens[ts[at[0]]], re.M).group(0)!r}'
            + (f' at {ts[at[0]]} s and the next look' if run > 1 else '')] if at else []


def kbbank():
    """Test 2's bank's number (build.py's KBBK, D3's FX9: the bank after the
    words), from the build: the -d:KBBK of bank 1's assembly, on its label
    file's command line; None with no build yet."""
    path = BUILD / 'cart8m-sysa.lab'
    if not path.exists():
        return None
    m = re.search(r' -d:KBBK=(\d+)', head_of(path, 4096))
    return int(m[1]) if m else None


def sysbank():
    """Test 7's bank's number (build.py's SYSCBK: the flow-first plan's
    Task 18, after test 2's), from the build: the -d:SYSCBK of bank 1's
    assembly, as kbbank(); None with no build yet."""
    path = BUILD / 'cart8m-sysa.lab'
    if not path.exists():
        return None
    m = re.search(r' -d:SYSCBK=(\d+)', head_of(path, 4096))
    return int(m[1]) if m else None


def chipbank():
    """The chips' bank's number (build.py's CHIPBK: test 2's bank since the
    bank-budget study's BB1, system/main.asm's CHIPIN, its label CHIPBANK),
    from the build's labels (cart8m-syskb.lab); None with no build yet (a
    check that pokes it can't be made then). (Read here, not by labels_of():
    the checks' table calls it as it is made.)"""
    return syskb_labels().get('CHIPBANK')


def syskb_labels():
    """Test 2's bank's labels (build/cart8m-syskb.lab: its chipchk's, CHIPCHK,
    CHIPBANK, since BB1); {} with no build yet."""
    path = BUILD / 'cart8m-syskb.lab'
    if not path.exists():
        return {}
    return {p[2].upper(): int(p[1], 16) for p in (ln.split() for ln in
            lines_of(path)) if len(p) == 3}


def pagebank():
    """The last program bank before the words' (the fault's code's); None with no build yet."""
    return ridsyms()['WORDB'] - 1 if (BUILD / 'ridbanks.asm').exists() else None


# the lowest S test 1 may leave while its readers are in page 1 (from the menu; $0100-$018F; the build stops them at
# $01C0; rerun-800's lowest, $EF, is the menu's page between its two runs of test 1, the readers gone: clrrow under brow keeps the row there)
S_LOW = 0xEF


def stack_low(t1):
    """('fn', ...): the simulator's line for test 1's readers in page 1 is
    there, its lowest S S_LOW or above."""
    return ('fn', t1, _stack_low)


def _stack_low(screens, events, out):
    m = re.search(r'^test 1: the readers ran in page 1, the lowest S \$(..)$', out, re.M)
    if not m:
        return ["no line for test 1's readers in page 1"]
    return [] if int(m.group(1), 16) >= S_LOW else [f'the lowest S ${m.group(1)}, below ${S_LOW:02X}']


# memtest-romtrap's and memtest-noE000's looks (measured below)
MEMT = 160
MEMT8 = 200
# the suite's own font (build.py's fonts()): sim.py's --font checks every
# character on the screen by it, where the screen's font isn't the OS's
SFONT = ['--font', str(BUILD / 'sfont.bin')]


                                      # key held since 10.6 s, the friendly warning, 0.75 s more:
                                      # the line from 51.5 s, 51.0 s on BASE, measured)


# the round's first line: the version is build.py's (as the title row's:
# carttest.VER, v0.16.N)
TITLE = '400/800 V' + carttest.VER        # (the dead test's name: the machine and the version, at the right edge of row 22)


def op_console22(screens, events, out):
    """The serial page's last line is the page's row 22: the keys, the machine and the version."""
    return [] if re.search(r'(?m)^serial: SPACE/START/>=GO ON +' + re.escape(TITLE) + r' *$', out) else [
        'the console: no row 22 with the machine and the version']


def op_incog(screens, events, out):
    """No write to an Incognito's registers, $D380-$D3FF (sim.py's --incog: incog: WRITE)."""
    return re.findall(r'^incog: .*', out, re.M)[:2]


def console_is(lines, t1):
    """('fn', ...): the console's lines in a run to t1 s (sim.py's serial:
    lines, in the order sent) start with exactly these."""
    return ('fn', t1, functools.partial(_console_is, list(lines), t1))


def _console_is(lines, t1, screens, events, out):
    got = re.findall(r'^serial: (.*)$', out, re.M)
    return [] if got[:len(lines)] == lines else \
        [f'by {t1} s the console: {got[:len(lines) + 2]}, wanted first {lines}']


def ever(pattern, t1):
    """('fn', ...): some screen up to t1 s has a line matching pattern (a
    regex)."""
    return ('fn', t1, functools.partial(_ever, pattern, t1))


def _ever(pattern, t1, screens, events, out):
    return [] if any(re.search(pattern, sc, re.M) for t, sc in screens.items() if t <= t1) \
        else [f'by {t1} s: never a line matching {pattern!r}']


def sfont_after(screens, events, out):
    """sim.py --font: no character shown after the hand-over differs from the suite's font (before it: the dead test's own)."""
    ho = float((re.findall(r'^hand-over at ([\d.]+) s', out, re.M) or ['0'])[0])
    return [ln for ln in re.findall(r'^font: .*$', out, re.M) if float(re.search(r' at ([\d.]+) s', ln)[1]) > ho][:4]


def clock(t1, slack=0.1):
    """('fn', ...): the long memory test's clock keeps time: its row 5,
    "PASSES n   TIME h:mm:ss" (written as each pass starts), shows by t1 s
    a pass after the first, whose time is the time since the memory test
    began (its first PASSES 0 look, 2 s more or less) within slack, a
    tenth, and 3 s."""
    return ('fn', t1, functools.partial(_clock, t1, slack))


def _clock(t1, slack, screens, events, out):
    looks = [(t, re.search(r'PASSES (\d+)   TIME (\d+):(\d\d):(\d\d)', sc))
             for t, sc in sorted(screens.items()) if t <= t1]
    looks = [(t, int(m[1]), (int(m[2]) * 60 + int(m[3])) * 60 + int(m[4])) for t, m in looks if m]
    t0 = next((t for t, n, _ in looks if n == 0), None)
    later = [(t, n, s) for t, n, s in looks if n > 0]
    if t0 is None or not later:
        return [f'by {t1} s: no memory test pass after the first ({looks[-3:]})']
    t, n, s = later[0]
    want = t - t0
    if abs(s - want) > want * slack + 3:
        return [f'{t} s: PASSES {n}, TIME {s} s, but {want:.0f} s since PASSES 0 at {t0} s']
    return []


def beeps(t0, t1, want):
    """('fn', ...): the speaker's beeps that start from t0 to t1 s (sim.py's
    speaker(): its pitch from its changes), counted by pitch: want is
    {Hz: count}, each beep within 6% of one of them, exactly that many of
    each, and none at any other pitch."""
    return ('fn', t1, functools.partial(_beeps, t0, t1, dict(want)))


def _beeps(t0, t1, want, screens, events, out):
    import sim
    got = [f for t, n, f in sim.speaker(carttest.spkevents(events)) if t0 * 1000 <= t < t1 * 1000]
    c = {hz: sum(1 for f in got if abs(f / hz - 1) <= 0.06) for hz in want}
    other = [round(f) for f in got if all(abs(f / hz - 1) > 0.06 for hz in want)]
    if c == want and not other:
        return []
    return [f'{t0}-{t1} s: the speaker beeped {c} (by Hz){f", and at {other} Hz" if other else ""}, '
            f'not {want}']


def handed(t0, t1):
    """('fn', ...): the dead test hands over to the suite (sim.py's
    hand-over line) from t0 to t1 s, and not before."""
    return ('fn', t1, functools.partial(_handed, t0, t1))


def _handed(t0, t1, screens, events, out):
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    if m and t0 <= float(m.group(1)) <= t1:
        return []
    return [f'the hand-over {"at " + m.group(1) + " s" if m else "never"}, not {t0}-{t1} s']


def rounds(n, t1):
    """('fn', ...): the dead test comes round: the cartridge enters DEADBK
    (the first dead bank: the round's start, main.asm's round, the RAM test
    again) at least n times after its first (the cold start) by t1 s
    (sim.py's cartridge: line)."""
    return ('fn', t1, functools.partial(_rounds, n, t1))


def _rounds(n, t1, screens, events, out):
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    at = [float(t) for t, b in re.findall(r'([\d.]+) s bank (\d+)', m.group(1) if m else '')
          if int(b) == DEADBK and float(t) <= t1]
    return [] if len(at) > n else [
        f'by {t1} s: DEADBK (bank {DEADBK}) entered {len(at)} times '
        f'({", ".join(f"{t} s" for t in at) or "never"}): not {n} rounds after the first']


def carloga(out):
    """sim.py's cartridge A: line as [(s, bank, A)] (each bank a write
    switched in, A the byte written: XBANK's A, the next bank's reason to
    be entered, RA_*)."""
    m = re.search(r'^cartridge A: (.*)$', out, re.M)
    return [(float(t), int(b), int(a)) for t, b, a in
            re.findall(r'([\d.]+) s bank (\d+) A=(\d+)', m.group(1) if m else '')]




# Port B's pins on an XL/XE, its memory controller (the flow-first plan's
# Task 5): pb_safe and the pin log's helpers are carttest.py's (imported
# above: the suite's boot's checks use them too, Task 7).


def pb_safe_start(t1):
    """('fn', ...): pb_safe from power-on to the first look at the RAM (bank RAMBK + 4, by the
    cartridge: line): the start's PIA probe (probe.asm's P_PIAF) and its set-up. After it an
    XL/XE's rows switch PB0 and PB7 on purpose, the probe passed."""
    return ('fn', t1, functools.partial(_pb_safe_start, t1))


def _pb_safe_start(t1, screens, events, out):
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    at = next((float(t) for t, b in re.findall(r'([\d.]+) s bank (\d+)', m.group(1) if m else '')
               if int(b) == ridsyms()['RAMBK'] + 4), None)
    if at is None or at > t1:
        return [f'by {t1} s: the RAM never looked at']
    return _pb_safe(0, at, screens, events, out)


def noclk_nofail(lo, hi, t1):
    """('fn', ...): the flow-first plan's Task 18: with no frame clock
    (NOCLK 1 at the run's end) tests lo-hi all ran (MRUN's bits) and none
    has item 8, the old NO FRAME CLOCK fail (BADMASK's bit 7: sim.py's
    BADMASK line). The check gives --bss 0x0800 and a --peek that holds
    $EC-$F0."""
    return ('fn', t1, functools.partial(_noclk_nofail, lo, hi, t1))


def _noclk_nofail(lo, hi, t1, screens, events, out):
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
           lines_of(BUILD / 'cart8m-sysa.lab')) if len(p) == 3}
    m = re.search(r'^BSS \$0800 \+([0-9A-F]{2}):((?: [0-9A-F]{2})+)', out, re.M)
    b = re.search(r'^BADMASK\[1\.\.9\]((?: \$[0-9A-F]{2})+)', out, re.M)
    if not m or not b:
        return ['no BSS peek of $0800 or no BADMASK line in the output']
    lo8, got = 0x0800 + int(m[1], 16), [int(v, 16) for v in m[2].split()]
    peek = {n: got[lab[n] - lo8] for n in ('NOCLK', 'MRUN') if 0 <= lab[n] - lo8 < len(got)}
    if len(peek) < 2:
        return [f'NOCLK or MRUN not in the peek (${lo8:04X}-${lo8 + len(got) - 1:04X})']
    bm = [int(v[1:], 16) for v in b[1].split()]
    return (([] if peek['NOCLK'] == 1 else [f"NOCLK ${peek['NOCLK']:02X} at the end, not $01"])
            + [f'test {n} not run (MRUN ${peek["MRUN"]:02X})' for n in range(lo, hi + 1)
               if not peek['MRUN'] >> (n - 1) & 1]
            + [f'test {n} has item 8 (BADMASK ${bm[n - 1]:02X}): a fail for want of the clock'
               for n in range(lo, hi + 1) if bm[n - 1] & 0x80])


def suitebss(t1, want):
    """('fn', ...): the cartridge suite's BSS bytes at the run's end, want
    {label: value}, each label's place from the build's labels (bank 1's,
    cart8m-sysa.lab: NOCLK $08EC, TEST $08E0). Read as rom-8k-crc8 reads
    zero page: the check gives --bss 0x0800 (the cartridge's BSS page), or --bssb with a place
    in it, and a --peek LO-HI (offsets from it) that holds every label's byte."""
    return ('fn', t1, functools.partial(_suitebss, dict(want)))


def dt_is(chip, name, screens, events, out):
    """DTRES's number for chip at the end (--bss 0x0340 --peek 0-D) is its result name's (None: any
    BAD), and no other chip's is BAD."""
    m = re.search(r'(?m)^BSS \$0340 \+00:((?: \w\w)+)', out)
    got = bytes.fromhex(m[1]) if m else bytes(14)
    want = name and mkrows.row(chip)['results'][name][0]
    return [f'{k}: {got[i]}' for k, i in DTROW.items()
            if (got[i] < 30 or want and got[i] != want if k == chip else got[i] >= 30)]


def _suitebss(want, screens, events, out):
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
           lines_of(BUILD / 'cart8m-sysa.lab')) if len(p) == 3}
    m = re.search(r'^BSSB? \$(08[0-9A-F]{2}) \+([0-9A-F]{2}):((?: [0-9A-F]{2})+)', out, re.M)
    if not m:
        return ['no peek of BSS $0800 in the output (--bss 0x0800 --peek LO-HI)']
    lo, got = int(m[1], 16) + int(m[2], 16), m[3].split()
    miss = []
    for name, v in want.items():
        at = lab.get(name, 0)
        if not lo <= at < lo + len(got):
            miss.append(f'{name} at ${at:04X} in cart8m-sysa.lab, not in the peek '
                        f'(${lo:04X}-${lo + len(got) - 1:04X}): it reads other bytes')
        elif int(got[at - lo], 16) != v:
            miss.append(f'{name} ${got[at - lo]} at the end, not ${v:02X}')
    return miss


def still(t0, t1):
    """('fn', ...): from t0 to t1 s nothing moves: every look shows the
    screen of the first look from t0 (its rows and its COLBK), and AUDF1,
    AUDC1 and COLBK are not changed (sim.py logs a write that changes a
    register): a still screen, the border's colour and one note held."""
    return ('fn', t1, functools.partial(_still, t0, t1))


def _still(t0, t1, screens, events, out):
    # (a look: its header after the time, COLBK, and the rows under it; the
    # last look's text also holds the run's closing lines and final screen)
    def look(sc):
        lines = sc.splitlines()
        rows = [re.sub(r'^--- screen at [\d.]+ s', '', lines[0])]
        for ln in lines[1:]:
            if not re.match(r' ?\d+\|', ln):
                break
            rows.append(ln)
        return rows
    looks = [(t, look(sc)) for t, sc in sorted(screens.items()) if t0 <= t <= t1]
    if not looks:
        return [f'{t0}-{t1} s: no look']
    miss = [f'{t} s: the screen moved from the {looks[0][0]} s look'
            for t, sc in looks[1:] if sc != looks[0][1]][:1]
    moved = [(ln, r, v) for ln, r, v in events if r in (0xD200, AUDC1, 0xD01A)
             and t0 * carttest.LINES_PER_S <= ln < t1 * carttest.LINES_PER_S]
    if moved:
        ln, r, v = moved[0]
        miss.append(f'{t0}-{t1} s: {len(moved)} changes of AUDF1, AUDC1 or COLBK, the first '
                    f'${r:04X} = ${v:02X} at {ln / carttest.LINES_PER_S:.2f} s')
    return miss


# no START at 1 s: sim.py presses it in every .car run (--pick, for an old
# menu); a run with --turbo has the dead test's results up by then
NOPICK = ['--pick', 'START:999']


# The standalone's md5 with its title row's fill and version masked (D2 of
# the build-number design). Re-based on purpose by the three-ways plan's
# Task 6 (ruling R-3W: every prompt by its three ways, each read only once
# its chip answers): its tick takes T/SELECT/down for the code again and
# F/OPTION/up for the screen off behind P_GTIA, P_POKEYQ and the PIA's
# read-back, any key and fire no longer read; row 22 names them (it said
# ANY KEY=GO ON, and nothing goes on); the arrows after its font, the
# tune's tables moved after them, v0.15's NEEDRAM line out. Before: e4ed5e6's
# build, 763fc278 whole, masked 6bcf0c47908787d16bb90a3a567ddb75 (and
# Task 6's first build d77f207a...: its fix round 1 changed one byte, sd_f's
# mask, the screen off held through the code's own restart)
STD_MASKED = 'f4b7b9a60cacc2d8f95e7ae872176909'


def standalone_masked(screens, events, out):
    """build/diag-deadtest.car with the 30 bytes after row 0's ' DEAD
    TEST' (inverse, found once) set to $80, and the .car header's sum of
    the bytes (bytes 8-11, which the version's bytes change too) made
    again: md5 STD_MASKED."""
    import hashlib
    d = bytearray((BUILD / 'diag-deadtest.car').read_bytes())
    key = bytes(0x80 | (c - 32 if 32 <= c < 96 else c) for c in b' DEAD TEST')
    if d.count(key) != 1:
        return [f"diag-deadtest.car: inverse ' DEAD TEST' found {d.count(key)} times, not once"]
    i = d.find(key) + len(key)
    d[i:i + 30] = bytes([0x80]) * 30
    d[8:12] = struct.pack('>I', sum(d[16:]) & 0xFFFFFFFF)
    got = hashlib.md5(d).hexdigest()
    return [] if got == STD_MASKED else [f'diag-deadtest.car masked: md5 {got}, not {STD_MASKED}']


# POKEY's parts named (the specific-diagnoses plan's Task D2; Mike: "The
# faults are more specific so the diagnosis should be too"): by parts value v
# (mkromid.py's: 1 RANDOM, 2 timer 1, 4 timer 2, 8 timers 3+4; 0 here: not
# there), its line as the POKEY turn shows it and stage A's detail row (row
# 15, the results page's line 6) has it, and its words (after the turn's
# first, "pokey"; stage A's phrase the same)
def pokline(v):
    return chipline('POKEY', pokey_text(v) if v else POK_NONE)


CHECKS = {
    # the diag start: every bank's tail leads to the dead test, which hands
    # over to the suite (its title row's machine), on each cartridge
    'skel-8m': ('diag-cart-8mbit.car', GO8M, [(7, TITLE + '\n'), (40, ' RAM TEST\n')]),
    'skel-old8m': ('scratch/old42.car', GO8M, [(7, TITLE + '\n'), (40, ' RAM TEST\n')]),
    # the standalone 8K: no suite to hand over to
    # (and its row 12 with no RAM is blank: v0.15's line is in its image,
    # never shown)
    'skel-std': ('diag-deadtest.car', ['--ram', '0'],
                 [(1, '#dead#test'), (20, '! RAM TEST\n'), (20, '!OTHER CHIPS NEED RAM')]),
    # the build number (the build-number plan's Task 1): row 0 ends with
    # the version, build.py's VERSION (v0.16.N: two digits after the second
    # point from 10), at 1 s; the serial's first line is the title with it
    'title-ver': ('diag-cart-8mbit.car', NOPICK,       # (with a store: the whole page goes to the console, its title first)
                  [(7, TITLE + '\n'), ('fn', 12, op_console22)]),
    # the standalone (diag-deadtest.car) as the three-ways plan's Task 6
    # built it (STD_MASKED's note), but for its title row's version (D2):
    # row 0's 30 bytes after ' DEAD TEST' (the fill and the version) set to
    # $80, its md5 (no simulator run)
    'static_standalone_masked': (None, [], [('fn', 0, standalone_masked)]),

    # (the standalone keeps its order, DDRA bank 1, DDRB bank 2, S bank 3:
    # its md5 763fc278)
    'b-std': ('diag-deadtest.car', ['--stuck', '2:5:0'],
              [('out', 'ddra=$00 ddrb=$10 s=$00 pactl=$38 pbctl=$38')]),
    # the PIA first (the flow-first plan's Task 6, call C4; Mike: "the pia
    # test locks up and is not failsafe"): each round opens with probe.asm's
    # P_PIAF, whose writes can't move an XL/XE's memory controller (port B:
    # the OS ROM, BASIC, the self-test, a 130XE's banks) whichever register
    # stuck select line lands them in, on the fault core's reset and a
    # real 6520's (the PIA write table, .superpowers/sdd/2026-12-01-flow-first/
    # pia-write-table.md, section 6). No select fault moves port
    # B over the whole run (sim.py's pin log, pb_safe), on the 64K XL and
    # the 130XE, each reset, round after round
    **{f'pb-safe-{f}-{v}-{m}-{r}': ('diag-cart-8mbit.car',
                                    mach + ['--pia' + f, v] + reset + NOPICK,
                                    [pb_safe(0, 90), rounds(1, 90)])
       for f in ('a0', 'a1') for v in '01' for m, mach in (('xl', XL3), ('xe', XE3))
       for r, reset in (('core', []), ('real', ['--piareset', 'real']))},
    # ... a good PIA on a 6520's reset (its latch 0) keeps port B's pins from power-on through
    # the start; and with no PIA at all nothing reaches port B
    **{f'pb-safe-good-{m}': ('diag-cart-8mbit.car', mach + ['--piareset', 'real'],
                             [pb_safe_start(5)])
       for m, mach in (('xl', XL3), ('xe', XE3))},
    **{f'pb-safe-out-{m}': ('diag-cart-8mbit.car', mach + ['--nopia'] + NOPICK, [pb_safe(0, 60)])
       for m, mach in (('xl', XL3), ('xe', XE3))},

    # The machine, as the suite's title has it (MACH's answer, the dead test's too: never what $C000 reads). Mike's 800 with the $E000 chip in the math socket is a 400/800 and its port B
    # never written as an XL/XE's (joystick ports); an 800XL with a flaky OS bit, a 16K 600XL
    # and an XL with a bit stuck in the RAM under its OS are XL/XEs. No instruction from the OS ROM.
    'go-board-mike': ('diag-cart-8mbit.car', ['--sockets', 'D=E,E=FP,F=F', '--emptyread', 'noise',
                                              '--fight', 'flaky', '--kb', '21:10', '--romtrap'],
                      [ever(r'^22\|.* 400/800 V[\d.]+$', 60), ever(r'^21\|.* RAM TEST\n22\|.* 400/800 48K$', 60), never(r'XL/XE', 60),
                       *(('ev', 12, 60, 0xD301, v, 'max', 0) for v in (0xFE, 0xE3, 0x7F)),
                       ('out', 'hand-over at', 12), ('out', '!romtrap:', 60)]),
    **{f'go-{x}': ('diag-cart-8mbit.car', ['--xl', *opt, '--kb', '21:10', '--romtrap'],
                   [ever(r'^22\|.* XL/XE V[\d.]+$', 60), ever(r'^ 7\|MMU[\s\S]*^21\|.* RAM TEST\n22\|.* XL/XE \d+K$', 60), never(r'400/800', 60), *more,
                    ('out', 'hand-over at', 12), ('out', '!romtrap:', 60)])
       for x, opt, k, more in (
           ('xl-flaky', ['--romflaky', 'C000-C0FF:1'], 64, []),
           ('600xl', ['--ram', '0x4000'], 16, []),
           ('xl-badram', ['--stuck', '4:3:0'], 48, [ever(r'^11\|BANK 4     BAD: BIT 2', 60)]))},
    'memtest-romtrap': ('diag-cart-8mbit.car', ['--xl', '--auto', '--walk', '9', '--romtrap',
                                                *SFONT, *GO8M],
                        [clock(MEMT), (MEMT, 'PASSES 2'), ('out', 'hand-over at', 19), ('out', '!romtrap:', MEMT),
                         ('out', '!font:', MEMT)]),
    'memtest-noE000': ('diag-cart-8mbit.car', ['--nochip', 'E000', '--emptyread', 'noise',
                                               '--kb', '21:10', '--auto', '--walk', '9',
                                               '--romtrap', *SFONT],
                       [clock(MEMT8), (MEMT8, 'PASSES 2'), ('out', 'hand-over at', 12), ('out', '!romtrap:', MEMT8),
                        ('fn', MEMT8, sfont_after)]),      # (the dead test's page has a fault here: its own font's arrows)
    'show-std': ('diag-deadtest.car', ['--stuck', '2:5:0'],
                 [(4, 'BANK 2 $4000-$7FFF  BAD'), (4, 'DEAD TEST -- FAULT'), (20, '!FOUND:')]),


    # the suite's frame waits counted (D3's FX3; Mike's A 4: with ANTIC BAD
    # a key still goes on). VCOUNT stuck at 0 or 200 with the RAM good: the
    # dead test calls ANTIC bad and a key at 25 s goes on; the suite's
    # display check fails (VCOUNT never under 10 and up to 100:
    # display.asm), so it runs blind, no picture. Its RAM test passes;
    # since FX5 (D3 Task 10) its chip probes find ANTIC bad again (VCOUNT
    # never tops out), so the summary is a fault, ANTIC's code on POKEY and
    # the speaker, and START at 50 s goes on from it; test 1 passes (no
    # frame waits there) and its pass waits for a key. Until the flow-first
    # plan's Task 18 START at 100 s ran test 2, which failed at its first
    # frame (item 8, NO FRAME CLOCK: tframe gave up), and so did tests 3-6.
    # Since then a frame with no clock is one the CPU counts (vsync's
    # vs_cpu): START at 100 s runs test 2, which runs on (no doom: no fail
    # at once) until START at 104 s ends it, a fail for its keys not pressed
    # (item 2, not 8: BADMASK $02), its doom on POKEY (AUDF1 F_D1, 121) and
    # on the speaker (three beeps of 981 Hz), the writes going on, NOCLK 1
    # at the end. The same on both machines and at 0 and 200 (vsync gives
    # up on its other side there). v0.16 sat in vsync from START at 100 s
    # on, its last write at 95.8 s.
    # (S(): since().)
    # (vc-stuck0, -200 and vc-stuck0-final walked the old dead test's second round by the second; the same walk from the
    # hand-over on is st-vc0* and st-vc200*, and 3w-out-antic* from power-on.)
    # VCOUNT topping out at 110 (sim.py's --vcounttop: up to 110, then 110):
    # the dead test calls ANTIC bad (its row), START at 1 s goes on, and
    # the suite has its picture (VCOUNT under 10 and up to 100: DISPOK), but
    # vsync's 124 never comes. Its RAM test passes as on a good machine
    # (TEST 1 PASS by 86.9 s on the 400/800, 94.4 s on the XL/XE, measured
    # on v0.16, the summary going on by itself); since FX5 (D3 Task 10)
    # its chip probes find ANTIC bad again (VCOUNT's top 110, not 130), so
    # the summary says RAM PASSED  ANTIC BAD, a fault, and START at 50 s
    # goes on from it; test 1 passes; START at 98 s, the menu; START at
    # 103 s, test 2 (highlighted after test 1). Until the flow-first plan's
    # Task 18 it failed at its first frame (P12: TEST 2 FAIL, NO FRAME
    # CLOCK); now its frames are counted by the CPU: its page, PRESS EVERY
    # KEY, and START at 110 s ends it, a fail for its keys not pressed, never
    # NO FRAME CLOCK. v0.16 sat in the menu's vsync from 96 s on. On the
    # XL/XE too (the flow-first plan's Task 16: S() as st-vc0's,
    # test 1's end, the menu's START, after its 16 passes)
    **{f'vc-top110{t}': ('diag-cart-8mbit.car',
                         m + ['--vcounttop', '110', '--con', f'START:{S(50):.3f},START:{S(98):.3f},START:{S(103):.3f},'
                              f'START:{S(110):.3f}'],
                         # (the one-page dead test: on at its first page, 5.6 s; the RAM test's page names no chip, the menu's
                          # verdict does; the presses as they were, each still in its page: measured)
                         [handed(5.4, 5.9), (S(50), ' 0|PASS\n'), (S(50), ' RAM TEST\n'),
                          (S(98), 'CARTRIDGE  OK'), (S(98), S(103), '|0-7=TEST'), (S(98), S(103), found), (S(98), S(103), ' 0|FAULT: ANTIC\n'),
                          (S(104), S(110), '#2#keyboard\n'), (S(104), S(110), 'PRESS EVERY KEY'),
                          ('ev', S(111), S(116), 0xD200, 121, 'min', 1), never('NO FRAME CLOCK', S(116))])
       for t, m, found, S in (('', [], FOUND48, since(5.56, T1X)),
                              ('-xl', XL3, ' XL/XE 64K\n', since(5.66 + 1, T1XXL)))},

    # (ho-*, 49 checks, are gone with their subject: the RAM summary naming a chip the suite's probes found, its red and
    # its code there, FAILURES: n, and the bad-PIA round's line. Now: op-suite-dtres-cart-* (the probes turn an OK into
    # BAD), op-suite-late-* (they find a chip that died after the dead test, on a random bus), op-suite-badchips and op-suite-menu-* (named on the menu alone, the code at the end), op-join-* (from the
    # dead test on), op-code-pia* and op-keys-nopia (the dead test with the PIA bad).)
    # The flow-first plan's Task 17: the suite reads an input group only
    # after its chip answered (INOK, vars.asm: bit 0 the keyboard, P_POKEYQ
    # and P_TIMER2; bit 1 the console keys and fire, P_GTIA; bit 2 the
    # sticks, the PIA proved), set at bank 0's boot by test 2's bank's
    # inboot, which then samples the trusted groups: one still down 2 s on
    # is held (F4: its bit cleared, HELD: on the RAM test's row 21, the
    # friendly warning); chipchk clears the bits of the parts it finds bad.
    # A part goes out at T_HO, just after the hand-over (GO8M's, 17.35 s on
    # both machines) and before the suite's boot asks its chips (inboot,
    # test 2's bank entered at 18.21 s on both; measured): a POKEY out from
    # power-on never reached the suite (F14: the POKEY-out design moved
    # these checks to a POKEY lost after the hand-over; since Mike's ruling
    # F14-2 a press in the code takes it there: pog-suite-*). POKEY out on a
    # random bus (BUS800, XE3): the keyboard untrusted (INOK 6), so S never
    # skips the RAM test (FX5-S, audit #9), DTRES says POKEY BAD, NOT THERE (chipchk;
    # its line is the menu's), and no random
    # key runs a test (BASE: random keys skip the RAM test or walk the menu),
    # nor leaves test 1's result for the menu (its result from about 118 s
    # on the 400/800, 126 s on the 130XE, waits for START or fire: the
    # catch for inputs reading the keyboard whatever INOK says, the plan's
    # mutant, which the menu's own gate hides from never('TEST [2-7] '))
    **{f'si-nopokey-{b}-s{n}': ('diag-cart-8mbit.car',
                                bus + ['--bss', '0x0340', '--bssb', '0x08D0', '--peek', '0-D'] + GO8M + ['--nopokeyat', str(T_HO), '--seed', str(n)],
                                [handed(5.55, 5.85), ('fn', 150, functools.partial(dt_is, 'POKEY', 'GONE')),
                                 never('RAM NOT TESTED', 150), never('TEST [2-7] ', 150),
                                 never(r'\|0-7=TEST', 150), suitebss(150, {'INOK': 0x06})])
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # GTIA out so (audit #5): a random CONSOL and TRIG no longer press
    # START or fire (test 1's count never SKIPPED, no test walked into by a
    # random press); the console keys untrusted (INOK 5)
    **{f'si-nogtia-{b}-s{n}': ('diag-cart-8mbit.car',
                               bus + SUITEPEEK + GO8M + ['--nogtiaat', str(T_HO), '--seed', str(n)],
                               [never('TEST 3 PASS', 200), never('TEST 7 PASS', 200),
                                never(re.escape('DIAG CART  SKIPPED'), 200),
                                suitebss(200, {'INOK': 0x05})])
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # Timer 4 dead keeps the keyboard (C5: timer 2 runs; chipchk's POKEY
    # BAD does not clear bit 0). START goes on at 8 s, held 1.6 s, inside
    # the speaker's round's code (in-stuck-spk-*'s press, measured there;
    # the plan's 25 s fell between rounds): still down as the suite's boot
    # samples (0.86 s after the hand-over), it is let go within the 2 s the
    # sample waits for every input to be up (ruling T2b-3, the three-ways
    # plan's Task 2b: the wait, then the 32 looks of T2b-1), so it is not
    # held (INOK 7)
    # (the one-page dead test: START on its page, in the fault's code: on when the note at play is over)
    **{f'si-t4-key{x}': ('diag-cart-8mbit.car', m + SUITEPEEK + NOPICK + ['--pokeyt4dead', '--con', 'START:8:1.6'],
                         [handed(8, 10.7), suitebss(80, {'INOK': 0x07})]) for x, m in (('', []), ('-xl', XL3))},
    # Re-review R1 (F4 in the suite): START, or a key, held from power-on
    # (bank 2's D5 stuck: the dead test shows its fault, round after round)
    # used to hang the suite's first waitrel for good (mgo's, before test 1).
    # The dead test drops the held group and goes on by the other at 10 s
    # (in-stuck-*'s press, measured there: the plan's 20 s falls in the
    # second round's RAM test); the suite's boot finds it held: HELD: on its
    # RAM test's row 21 (after the hand-over: the dead test's row 13 says
    # HELD: too), and the summary's code goes on by itself to test 1
    **{f'si-stuck-{k}{x}': ('diag-cart-8mbit.car', m + NOPICK + ['--stuck', '2:5:0'] + held + go,
                            [handed(10, 12.7),      # (in the fault's code: on when its note is over)
                             (10.6, 60, f'21|HELD: {name}'), ever('TEST 1: ROM', 200)])
       for k, name, held, go in (('start', 'START', ['--con', 'START:0:999'], ['--kb', '21:10:0.5']),
                                 ('key', 'KEY', ['--kb', '3F:0:999'], ['--con', 'START:10:0.5']))
       for x, m in (('', []), ('-xl', XL3))},
    # POKEY and GTIA out after the hand-over (the empty bus: SKSTAT $D2, a
    # key down for ever; CONSOL $D0, every console key down): only the
    # sticks are left (INOK 4), where left or right goes on; BASE waited
    # on them in mgo's waitrel for ever. (Fix round 1, the review's I2: the
    # RAM summary goes on by itself, AUTON, so TEST 1 alone proved nothing;
    # now two waits only the stick ends: test 1's result, up from 116 s on
    # the 400/800 and 124 s on XL3, measured, waits for the stick (no NOIN:
    # a group is left), LEFT at TS leaves it for the menu, and LEFT at TS +
    # 10 runs the menu's highlighted line, test 2. The review's mutant C,
    # left or right never going on: neither comes. Review 2's m1 (the
    # flow-first plan's Task 18): TS 34 s after the result, past three plays
    # of its sound (about 17 s), so a result that left by itself with the
    # stick trusted would reach the menu before TS: 150 s, 160 s on XL3.)
    # (The three-ways plan's Task 3: right goes on, left only skips; GTIA out is no picture,
    # ruling T2c-1: no menu, the tests in order. So: the stick's right alone, RIGHTS, takes
    # the run to the results page, tests 1, 4 and 6 run, the out parts' never: nopic)
    **{f'two-sticks{x}': ('diag-cart-8mbit.car',
                          m + GO8M + NOPIC + ['--nopokeyat', str(T_HO), '--nogtiaat', str(T_HO)] + RIGHTS,
                          [nopic(400, 0x16)])
       for x, m in (('', []), ('-xl', XL3))},
    # ... and the PIA too (--nopiaat): no input at all (INOK 0): every wait
    # goes on by itself (NOIN, F1 per wait). Fix round 1 (the review's C1,
    # I2): test 3's question, left unanswered, moves the menu's line on as a
    # test's end does, so test 4 follows (0db0226 ran test 3 again for ever);
    # on the 400/800 test 4's result by 200 s and test 5's title (measured:
    # test 3 at 145 s, test 4 at 150 s, test 5 at 160 s). XL3: test 2 (the
    # menu's NOIN after test 1's result, its arm's count) by 140 s
    # (measured 129 s); test 2 then waits on its own ending, CONSOL reading
    # $FF there (the 400/800's $D0 ends it): Task 18's (its C2 line), as
    # test 5's "press a key" on the 400/800 (its R4 line): the results page
    # is two-alone-final's, a known gap until Task 18 (which cured it). The
    # review's mutant D (no NOIN in arm, yesno, the menu): both FAIL (test
    # 1's result waits). (Since Task 18 tests 2-5 are NOT TESTED there, each
    # its part out: their titles and lines, by the same times.)
    # (The three-ways plan's Task 3: GTIA out is no picture, ruling T2c-1: by 200 s past
    # test 4, TEST 5 or more, the tests in order by NOIN; peeked)
    **{f'two-alone{x}': ('diag-cart-8mbit.car',
                         m + GO8M + NOPIC + ['--nopokeyat', str(T_HO), '--nogtiaat', str(T_HO),
                                             '--nopiaat', str(T_HO)],
                         [('fn', 200, functools.partial(_testmin, 200, 5))])
       for x, m in (('', []), ('-xl', XL3))},
    # ... to the results page (F1: "the tests in order, then the results"):
    # a known gap (KNOWN_GAPS) until the flow-first plan's Task 18, which
    # cured it: tests 2-5 NOT TESTED (POKEY, GTIA, the PIA, POKEY), each its
    # notice three times by itself (about 18 s: Task 17's M6), test 6 run
    # (its timer: POKEY's bus) and its first question unanswered (NOIN: its
    # fail kept, tnoans), test 7's question unanswered (256 frames: no
    # result), the menu's NOIN on to the results: measured 224 s on both
    # machines (600 s before). The results page names each part (NOT
    # TESTED) and test 6's fail (tnoans keeps it: with it a plain tskip,
    # test 6 would read -)
    **{f'two-alone-final{x}': ('diag-cart-8mbit.car',     # (no picture: nopic, peeked; the
                               m + GO8M + NOPIC + ['--nopokeyat', str(T_HO), '--nogtiaat', str(T_HO),
                                                   '--nopiaat', str(T_HO)],     # three-ways plan's Task 3)
                               [nopic(285, 0x1E)])     # (Task 9b: the final at 271.6 s on both,
    # measured, and NOIN's tests again from 290.9 s, test 1's bit out: 300 s met them)
       for x, m in (('', []), ('-xl', XL3))},
    # The review's I3: chipchk clears a part's bit when it finds it bad (the
    # si-* above take their part out before inboot, which already leaves it
    # clear: its mutant E, chipchk clearing nothing, passed them all). Here
    # the part goes out at 25 s, after inboot (18.21 s) and before chipchk
    # (the chips' bank at 32.48 s on the 400/800, 37.18 s on XL3): INOK 7
    # at the boot, then 6 (POKEY), 5 (GTIA's console port), 3 (the PIA)
    **{f'si-chk-{p}{x}': ('diag-cart-8mbit.car',
                          m + SUITEPEEK + GO8M + [f'--no{p}at', '12'],    # (the one-page dead test: inboot 6.4 s, chipchk 20 s)
                          [suitebss(60, {'INOK': v})])
       for p, v in (('pokey', 0x06), ('gtia', 0x05), ('pia', 0x03)) for x, m in (('', []), ('-xl', XL3))},
    # The review's I1: with ANTIC out WSYNC holds nothing, and the sample's
    # 123 x 256 lines took 0.16 s: the dead test's go-on press (START, 1.2
    # s from 12 s: hand-over at 12.04 s, inboot at 12.76 s, measured) was
    # still down and taken for held (INOK $0D, START dropped for the run).
    # Each line is now 80 counted cycles too (1.4 s at 1x; since the
    # three-ways plan's Task 2b the wait before the sample, ruling T2b-3,
    # counted the same way): INOK 7
    **{f'si-noantic-start{x}': ('diag-cart-8mbit.car',
                                m + SUITEPEEK + NOPICK + ['--noantic', '--con', 'START:12:1.2'],
                                [handed(12, 14.7), suitebss(40, {'INOK': 0x07})])
       for x, m in (('', []), ('-xl', XL3))},
    # Ruling T9b-1 (2026-12-21), and FW-1 on it: every wait for release is
    # bounded, at 8 s (7.4 s here: the simulator steals no DMA cycles). An
    # input that goes down after the boot's sample and stays (stuck): its
    # press is taken, and report.asm's waitrel, at its time-out, drops only
    # the group that is down, names it alone (wrdrop.asm: START, INOK $0D;
    # a key, $86; stick 1's right, INSTAT $4B, stick 2 still read, INOK 7)
    # and plays the friendly warning (three pews, AUDC1 $AA, no orange).
    # The suite with no dead test before it (SUITE): from 18 s, at the RAM
    # summary (15.5-37 s; bank 0: its waitrel is test 2's bank's, by the
    # stub in low RAM), the pews from 24 s, test 1's page by 28 s. BASE:
    # START and SPACE held the wait for good; the stick, a new press only,
    # went on with nothing dropped. -t1: START from 56 s, at test 1's result
    # (bank 1's own waitrel): the menu by 67 s (BASE: the result for good).
    # wr-held-3s: START held 3 s there and let go: nothing dropped (INOK 7),
    # no warning (the wave's first build dropped it at 1.3 s); wr-held-9s:
    # dropped, warned, named alone
    **{f'wr-{k}': ('diag-cart-8mbit.car', SUITEPEEK + SUITE + a,
                   [ever(page, by), ('ev', by - 10, by - 4, 0xD201, 0xAA, 'max', 0), ('ev', by - 4, by, 0xD201, 0xAA, *pews),
                    ('ev', 0, by + 4, 0xD01A, 0x28, 'max', 0), suitebss(by + 4, v)])
       for k, a, page, by, pews, v in (
           ('stuck-start', ['--con', 'START:18:999'], 'TEST 1: ROM', 28, ('min', 3), {'INOK': 0x0D}),
           ('stuck-key', ['--kb', '21:18:999'], 'TEST 1: ROM', 28, ('min', 3), {'INOK': 0x86}),
           ('stuck-stick', ['--joy', 'RIGHT:18:999'], 'TEST 1: ROM', 28, ('min', 3), {'INOK': 0x07, 'INSTAT': 0x4B}),
           ('stuck-start-t1', ['--con', 'START:74:999'], r'\|0-7=TEST', 85, ('min', 3), {'INOK': 0x0D}),      # (test 1's result from 72.5 s: 93 banks)
           ('held-3s', ['--con', 'START:18:3'], 'TEST 1: ROM', 28, ('max', 0), {'INOK': 0x07}),
           ('held-9s', ['--con', 'SELECT:18:9'], ' RAM TEST$', 28, ('min', 3), {'INOK': 0x15, 'INSTAT': 0x0F}))},
    # Ruling FR-2: test 4 always reads the triggers. Fire on stick 1 held
    # from power-on: the dead test's pass goes on by GO8M's key, the suite's
    # start test names it (row 21 HELD: FIRE) and drops nothing; SPACE to
    # the menu (110 s), 4 runs test 4 (116 s), SPACE ends it (126 s): TEST 4
    # fail, its stuck fire an item, never PASS. BASE: the console keys
    # dropped with it, fire then never read: TEST 4 PASS
    'st-t4-fire-stuck': ('diag-cart-8mbit.car',
                         ['--joy', 'FIRE:0:999', '--kb', f'{GO8M_KEY},21:110,18:116,21:126'],
                         [ever(r'^21\|HELD: FIRE +RAM TEST$', 60), ever('TEST 4 fail', 135), never('TEST 4 PASS', 135)]),
    # (covers) a good machine trusts all three (Review Focus 2)
    **{f'si-good{x}': ('diag-cart-8mbit.car', m + SUITEPEEK + GO8M, [suitebss(60, {'INOK': 0x07})])
       for x, m in (('', []), ('-xl', XL3))},

    # The flow-first plan's Task 18: the suite's tests with a part out. A
    # test whose part is out says TEST n NOT TESTED (PART) (its line, the
    # menu's, the results page's) and plays the notice, never an item:
    # tests 2 and 5 POKEY's keyboard and POT (INOK bit 0, no key held), 3
    # GTIA's console port (bit 1), 4 the PIA, 7 the picture (DISPOK);
    # every test's own wait ends by an input the fault leaves (test 2 by a
    # stick with GTIA's port out; tests 4 and 5 by START or a key, else NOIN:
    # 256 frames); tests 2-6 run with no frame clock (a frame the CPU counts,
    # never a fail); test 6 asks timer 4 too (item 8). The walks: above.
    # POKEY out after the hand-over (F14: from power-on it never reached the
    # suite; F14-2: by a press now, pog-suite-*): test 2 NOT TESTED (POKEY), never run (BASE ran it on POKEY's
    # bus and failed it), and test 5 the same, from the menu by START and
    # SELECT; on the 400/800 too (the plan's XL3 alone: its $FF bus; the
    # 400/800's $D2 the other way)
    **{f'st-t2-nopokey{x}': ('diag-cart-8mbit.car', m + GO8M + ['--nopokeyat', str(T_HO)] + WALK_NOPOKEY,
                             [ever(re.escape('TEST 2 NOT TESTED'), 250),
                              never('TEST 2 fail', 250), never('TEST 2 PASS', 250)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'st-t5-nopokey{x}': ('diag-cart-8mbit.car', m + GO8M + ['--nopokeyat', str(T_HO)] + WALK_NOPOKEY,
                             [ever(re.escape('TEST 5 NOT TESTED'), 300)])
       for x, m in (('', []), ('-xl', XL3))},
    # timer 4 dead (POKEY there: the keyboard kept, C5): test 6 fails on it,
    # item 8 (BASE asked timer 1 alone: a PASS), every voice and the "hello"
    # heard
    **{f'st-t6-t4{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead'] + WALK_T4,
                        [ever(re.escape('TEST 6 fail, ITEMS 8'), 300), never('TEST 6 PASS', 300)])
       for x, m in (('', []), ('-xl', XL3))},
    # GTIA out after the hand-over (INOK 5): test 3 NOT TESTED (GTIA), its
    # console keys never read (BASE read GTIA's bus)
    # (The three-ways plan's Task 3: GTIA out is no picture, ruling T2c-1: no menu, the tests
    # in order, SPACE and right going on: test 3 never run, the results page: nopic)
    **{f'st-t3-nogtia{x}': ('diag-cart-8mbit.car', m + NOPIC + ['--nogtiaat', str(T_HO)] + GOS,
                            [nopic(400, 0x04)])
       for x, m in (('', []), ('-xl', XL3))},
    # ... and test 2 ends by the stick, down (review C2: with GTIA out it
    # read the console keys and fire, on XL3's $FF bus never, so the run
    # stopped there): not before the press, its result (a fail, keys not
    # pressed) a second after, and the run goes on to test 7. The plan's
    # mutant, the stick's ending out: never TEST 2, nor 7
    # (The three-ways plan's Task 3: test 2 ends by START or right, START GTIA's: right here;
    # no picture: test 2 run and failed, item 2, its keys left)
    **{f'st-t2-ends-nogtia{x}': ('diag-cart-8mbit.car', m + ['--nogtiaat', str(T_HO)] + GOS,
                                 [('fn', 400, functools.partial(_ranwith, 400, 'KEYBOARD', ('UNSEEN',)))])
       for x, m in (('', []), ('-xl', XL3))},
    # re-review R4: POKEY and GTIA out (INOK 4, the sticks alone): tests 4
    # and 5 end (5 NOT TESTED; 4 by its NOIN: left or right is what it
    # tests), the run reaches the results page (about 250 s; the plan's
    # 600, here 400). Test 4 runs from a LEFT to its NOIN about 4.3 s on,
    # so its result line 3 s or more after its page by the looks (lasts():
    # an absolute time fell foul of the presses' phase on the bench): BASE
    # ended it at once on the 400/800 (its SKSTAT on POKEY's $D2 bus reads a
    # key down: 0.0 s), and on XL3 never ($FF). The plan's mutant, test 4's
    # NOIN out: it never ends, no results page
    **{f'st-t4-ends-two{x}': ('diag-cart-8mbit.car',
                              m + GO8M + NOPIC + ['--nopokeyat', str(T_HO), '--nogtiaat', str(T_HO)] + RIGHTS,
                              [nopic(400, 0x16)])     # (no picture: the three-ways plan's Task 3)
       for x, m in (('', []), ('-xl', XL3))},
    # the PIA bad from the hand-over (A0 at 0: the boot's probe fails,
    # PIABAD): test 4 NOT TESTED (PIA) (BASE read the sticks through it)
    **{f'st-t4-piabad{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0', '--piaaat', str(T_HO)] + WALK_PIA,
                            [ever(re.escape('TEST 4 NOT TESTED'), 250)])
       for x, m in (('', []), ('-xl', XL3))},
    # A test reads another chip's input only while INOK trusts that chip
    # (Task 18's review, I1: each gate below had no check that fails
    # without it; measured on Task 18's build). GTIA out after the
    # hand-over (INOK 5): a key to the menu, 4 runs test 4, a key ends it:
    # TEST 4 PASS (the key at 132 s, 140 s on XL3; its line 0.5 s on), never
    # a fail. Its fire read on GTIA's bus (the review's mutant X, t_joy.asm's
    # jread with no INOK bit 1 look): the 400/800's $D0 reads fire down on
    # every port, items 1-4 stuck. XL3's $FF reads none: a cover there
    # (The three-ways plan's Task 3: no picture, ruling T2c-1: the tests in order, SPACE and
    # right going on; test 4 run, ports 3 and 4 not stuck: no fire read
    # on GTIA's bus, which marks every port; port 1 is stuck if a right is down as it starts)
    **{f'st-t4-nogtia{x}': ('diag-cart-8mbit.car', m + ['--nogtiaat', str(T_HO)] + GOS,
                            [('fn', 400, functools.partial(_ranwith, 400, 'JOYSTICKS', ('OK', 'PORT1')))])     # (test 1's 93 banks: XL3 is at test 4 after 300 s)
       for x, m in (('', []), ('-xl', XL3))},
    # ... POKEY out after the hand-over (INOK 6): START to the menu, START
    # runs test 2 (NOT TESTED), START back to the menu (test 3's line),
    # START runs test 3; START, SELECT, OPTION seen, the speaker's question
    # answered by START: TEST 3 PASS, never a fail. Its key read on POKEY's
    # bus (mutant Y, t_con.asm's SKSTAT with no INOK bit 0 look): the
    # 400/800's $D2 reads a key down at once, the question at once, START's
    # yes a fail, items 1-3 (the console keys not seen). XL3 a cover ($FF)
    **{f'st-t3-nopokey{x}': ('diag-cart-8mbit.car', m + GO8M + ['--nopokeyat', str(T_HO), '--con', w],
                             [ever(re.escape('TEST 3 PASS'), t), never('TEST 3 fail', t)])
       for x, m, w, t in (('', [], 'START:125,START:131,START:145,START:149,START:156,SELECT:158,'
                           'OPTION:160,START:166', 175),
                          ('-xl', XL3, 'START:133,START:139,START:153,START:157,START:164,SELECT:166,'
                           'OPTION:168,START:174', 183))},
    # ... the PIA out after the hand-over (INOK 3): a key to the menu, 5 runs
    # test 5, a key to its open-input check, then its live part: row 6
    # TRIGGERS NOT TESTED, the paddles' rows (P8 the last), and never a
    # trigger's T (inverse: lower case here) at a row's end. The triggers
    # read on the PIA's bus (mutant Z, t_pad.asm's ptrig with no PTNT look):
    # the 400/800's $D3 reads paddles 1, 2, 5 and 6's down. XL3 a cover ($FF)
    **{f'st-t5-nopia{x}': ('diag-cart-8mbit.car', m + ['--nopiaat', str(T_HO), '--kb', f'{GO8M_KEY},{w}'],
                           [ever(re.escape('TRIGGERS NOT TESTED'), t), ever(r'^ ?\d+\|P%d ' % (4 if x else 8), t),     # (an XL/XE: two ports; MACH knows it
                            #                                                                                 with the PIA out too)
                            never(r'^ ?\d+\|P[1-8] .*\d [tT]$', t)])
       for x, m, w, t in (('', [], '21:118,1D:124,21:130', 138), ('-xl', XL3, '21:126,1D:132,21:138', 146))},
    # VCOUNT stuck at 0, and at 200, a top no frame has (no frame clock,
    # no picture; vsync gives up on its other side there): tests 2-6 all run,
    # none with item 8 (BASE: each failed at once, NO FRAME CLOCK), NOCLK 1
    # (vc0keys()). The plan's mutant, tframe failing on NOCLK: items 8. Test
    # 6's hello with no clock: its fifth word is the console speaker's, one
    # bit, a beep of about 783 Hz at S(143.45), alone there (that word silent
    # with its timing kept, hello.asm's hl_md 1 -> 0, fails this alone); and
    # the end is a fault's, red. (vsync's 256 tries never ending, vs_1's dex a nop: -200 fails, -vc0 doesn't)
    **{f'st-vc{v}{x}': ('diag-cart-8mbit.car',
                        m + ['--vcountstuck', str(v)] + vc0keys(S) + ['--bss', '0x0800', '--peek', '40-F0'],
                        [noclk_nofail(2, 6, S(160.5)), beeps(S(142.5), S(144), {783: 1}),
                         ('ev', S(152), S(160.5), 0xD01A, 0x34, 'min', 1)])
       for v in (0, 200) for x, m, S in (('', [], since(5.56, T1X)), ('-xl', XL3, since(5.66 + 2.5, T1XXL)))},
    # ... with no picture and nothing to press (START, a key and both sticks
    # held from power-on: dropped, INOK AND 7 = 0; one stick alone, since the
    # three-ways plan's Task 2b, leaves the other to press; POKEY and GTIA there, so
    # the sound can be read): the run goes on by itself through every test
    # (tests 2-4 by their NOIN, each keeping the fail it found: the stuck
    # key, START seen but SELECT and OPTION not, the stuck sticks, ports 1
    # and 2 (test 4's item is the port): BADMASK $03 $06 $03, measured ($01
    # with port 1's alone, before Task 2b); test 6, nothing found, its first question unanswered: no
    # result, MRUN $1F), to test 7's NOT TESTED (its bank from 247.6 s, XL3 256.4 s)
    # and the final (bank 1 at 272.3 s, 281.1 s). With no picture nothing is
    # quiet, so "not complete" plays its notice in each of its three rounds
    # (Task 17's M6): nine tones on POKEY (AUDC1 on), once before (three)
    **{f'st-noin-nopic{x}': ('diag-cart-8mbit.car',
                             m + ['--vcountstuck', '0', '--kb', '3F:0:999', '--con', 'START:0:999',
                                  '--joy', 'LEFT:0:999,S2LEFT:0:999', '--bss', '0x0800', '--peek', '40-F0'],
                             [('ev', t7, tf - 0.1, AUDC1, 0xA8, 'min', 9),
                              ('out', tests_left(KEYBOARD='MORE', CONSOLE='MORE', JOYSTICKS='MORE', PADDLES='OK'), tf + 0.4),
                              suitebss(tf + 0.4, {'MRUN': 0x1F})])
       # (the one-page dead test goes on by itself at 77.5 s, 71.5 s on XL3; test 7's bank from 282.29 s, 284.92 s; the end, the
       # menu's bank, at 309.39 s, 312.01 s: measured)
       for x, m, t7, tf in (('', [], 282.3, 309.4), ('-xl', XL3, 284.95, 312.0))},
    # ... and test 7 NOT TESTED (NO PICTURE): not run (MRUN's bit 6 clear),
    # its notice (yellow) and never the charge (BASE: skipped with no
    # picture, it PASSED: the charge). Its line can't be seen with no
    # picture (the plan's ever('TEST 7 NOT TESTED'): the screen
    # is the dead test's to the end), so its sound and the BSS judge it
    **{f'st-t7-nopic{x}': ('diag-cart-8mbit.car',
                           m + ['--vcountstuck', '0'] + vc0keys(S) + ['--bss', '0x0800', '--peek', '40-F0'],
                           [('ev', S(148.3), S(152), 0xD01A, 0x1C, 'min', 1),
                            ('ev', S(148.3), S(152), 0xD01A, 0xC8, 'max', 0),
                            ('ev', S(148.3), S(152), 0xD01A, 0xCC, 'max', 0),
                            suitebss(S(160.5), {'MRUN': 0x3F})])
       for x, m, S in (('', [], since(5.56, T1X)), ('-xl', XL3, since(5.66 + 2.5, T1XXL)))},

    # (two-pia-pokey, the bad-PIA round's RAM line, is gone with that round: op-fault-pia-*, op-join-pia-pokey-b2-*.)
    # (Going on by itself with no way left, two-none-alone, is the new dead test's op-alone-*; two-t2-alone, timer 2 dead with
    # GTIA and the PIA out, waits for a key now, ruling OP-51: op-alone-t2-*.)
    # (nr-down, a stick's down in the old no-RAM lines, is gone with them: op-tone-stick-line.)


    # test 1's count of the cartridge's banks (t_rom.asm's sk_tab) covers the dead test's program banks,
    # test 2's with the chips' font copy, and test 7's: a byte of each that no
    # code reads on a good machine changed (a row's bank, the page's last), and not its bank's CRC32.
    # (op-suite-rom-cart-* too.) They start in the suite, SPACE at the RAM test's result
    **{f'self-poke{k}': ('diag-cart-8mbit.car', SUITE + ['--carpoke', f'{suitestart()},{poke}=00', '--kb', '21:18'],
                         [(62, 'CARTRIDGE  BAD\n'), (62, ' 0|FAULT: CARTRIDGE\n')])
       for k, poke in (('', f'{DEADBK + 4}:A100'), ('-top', f'{pagebank()}:A000'), ('-chip', f'{chipbank()}:BC08'),
                       ('-sysc', f'{sysbank()}:A010'))},

    # the standalone 8K has no console (it has no room for it)
    'con-std': ('diag-deadtest.car', ['--ram', '0'], [(4, '#dead#test'), ('out', '!serial', 10)]),
}

# The known gaps (KNOWN_GAPS, below; ruling F16): checks that
# FAIL on purpose until the task named cures them: run() reports a
# known gap that FAILs as KNOWN GAP (its misses shown, not counted) and one
# that PASSes as a FAIL ("known gap now passes: take it off the list").
# An entry: name: (the task that cures it, why it fails[, the only misses
# it may have: any other is a FAIL]). None today.
# The three ways (ruling R-3W): the checks tools/controls.py makes from its one table (the
# dead test's prompts D1-D10, a held input, a chip or two out): 3w-..., none named above
import controls   # noqa: E402
_3W = controls.checks('deadtest')
assert not set(_3W) & set(CHECKS)
CHECKS.update(_3W)

KNOWN_GAPS = {}

WORDDIR = Path(__file__).resolve().parent.parent / 'src' / 'deadtest' / 'words'


# The board (docs/DEVELOPMENT.md, "The page's rows"): the table every page and phrase is
# made from, src/deadtest/rows.txt, by tools/mkrows.py. The table is the checks' only
# expectation: no text and no line number is written here; what the pages look like is the
# pictures', the one other place that says it.
OPDOC = carttest.ROOT / 'docs' / 'superpowers' / 'specs' / '2026-12-24-board-pictures.md'
OPROWS = {r[0]: int(r[2]) for r in mkrows.sections()['rows'] if 'DEAD' in r[5]}      # the dead test's rows: their lines
OPRAM = tuple(r[0] for r in mkrows.sections()['rows'] if 'DEAD' in r[5] and r[8] == 'RAM')
# where the hand-over puts each of them (page.asm's pg_on): the suite's DTRES, the MMU's its own place there (vars.asm's DT_MMU)
DTAT = {k: n for n, k in enumerate(k for k in OPROWS if k not in mkrows.AT)} | {k: mkrows.AT[k] for k in OPROWS if k in mkrows.AT}
OPOS = tuple(r[0] for r in mkrows.sections()['rows'] if r[8][0] == '@')
# A good machine's whole board (OS rev B NTSC; rev 2, BASIC C); what a chip out keeps from being tested
OP8 = {r[0]: 'OK' for r in mkrows.sections()['rows'] if r[1] != 'XL'} | {'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2', 'B4': 'NONE', 'B58': 'NONE', 'XRAM': 'NONE', 'BASIC': 'NONE', 'OWN': 'OK'}
OPX = {r[0]: 'OK' for r in mkrows.sections()['rows'] if r[1] != '800'} | {'XOS': 'K1', 'B58': 'NONE', 'XRAM': 'NONE', 'BASIC': 'REVC', 'OWN': 'OK'}
OPNOPIA = dict.fromkeys(('SELF', 'B4', 'MMU', 'B58', 'XRAM', 'BASIC', 'JOYSTICKS'), 'CANT') | {'PADDLES': 'CANT2'}
OPNOPOKEY = dict.fromkeys(('KEYBOARD', 'PADDLES', 'SOUND'), 'CANT')
OPPICS = (      # the pictures, in OPDOC's order: machine, results, screen
    ('XL/XE', OPX, 'DEAD'), ('XL/XE', {**OPX, 'PIA': 'GONE', 'SELF': 'CANT', 'MMU': 'CANT'}, 'DEAD'), ('XL/XE', {**OPX, 'POKEY': 'GONE'}, 'DEAD'),
    ('400/800', {'B2': 'NORAM'}, 'DEAD'), ('400/800', {**OP8, 'B2': 1 << 3}, 'DEAD'), ('400/800', {**OP8, 'OE0': 'GONE'}, 'DEAD'),
    ('XL/XE', {k: OPX[k] for k in ('PIA', *OPRAM, 'ANTIC', 'GTIA', 'POKEY', 'B4')}, 'MENU'), ('XL/XE', OPX, 'MENU'),
    ('XL/XE', {**OPX, 'PIA': 'SELECT', **OPNOPIA}, 'MENU'),
    ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE', 'B2': 0x50, **OPNOPIA, **OPNOPOKEY}, 'MENU'),
    ('400/800', OP8, 'MENU'), ('400/800', {**OP8, 'B2': 1 << 4}, 'MENU'), ('XL/XE', {**OPX, 'OWN': 'BAD'}, 'MENU'),
    ('XL/XE', {'ZP': 'OK', 'STACK': 'OK', 'B1': 'OK'}, 'RAM'), ('XL/XE', OPX, 'RAM'), ('XL/XE', {**OPX, 'B2': 1 << 4}, 'RAM'),
    ('XL/XE', {**OPX, **OPNOPIA}, 'RAM'), ('400/800', {**OP8, 'PIA': 'GONE'}, 'RAM'),
    ('400/800', {**OP8, 'PIA': 'GONE'}, 'T1'), ('400/800', {**OP8, 'OE0': 'UNKNOWN'}, 'T1'), ('XL/XE', {**OPX, **OPNOPIA}, 'T1'),
    ('XL/XE', {**OPX, 'B2': 1 << 4, 'BASIC': 'CANT2', 'OWN': 'CANT'}, 'T1'),
    ('400/800', {**OP8, 'B2': 1 << 4, 'OWN': 'CANT'}, 'T1'), ('400/800', {**OP8, 'OWN': 'BAD'}, 'T1'),
    ('XL/XE', {k: v for k, v in OPX.items() if k != 'OWN'}, 'T1'),
    ('XL/XE', OPX, 'T2'), ('XL/XE', OPNOPOKEY, 'T2'), ('XL/XE', OPX, 'T3'), ('XL/XE', {'CONSOLE': 'CANT'}, 'T3'),
    ('400/800', OP8, 'T4'), ('XL/XE', OPNOPIA, 'T4'), ('XL/XE', OPX, 'T5'), ('XL/XE', OPNOPOKEY, 'T5'), ('XL/XE', OPX, 'T6'),
    ('XL/XE', OPNOPOKEY, 'T6'), ('XL/XE', {}, 'T7'), ('XL/XE', {'PICTURE': 'CANT2'}, 'T7'),
    # every extra bank and the MMU (Mike, 2026-12-28): the RAM test's lines 7, 12 and 13, the menu's total
    *(('400/800', {**OP8, 'XRAM': x, 'XK': '1024', 'BOARD': 'INCOG', 'SIZE': '1072K'}, 'RAM') for x in ('OK', 'BAD:10:E5')),
    ('400/800', {**OP8, 'BOARD': 'INCOG'}, 'RAM'), ('XL/XE', {**OPX, 'B58': 'BANK7:04', 'SIZE': '128K'}, 'RAM'),
    ('XL/XE', {**OPX, 'MMU': 'OSIN', 'B4': 'CANT2', 'B58': 'CANT2', 'XRAM': 'CANT2'}, 'RAM'),
    ('XL/XE', {**OPX, 'MMU': 'SWITCH', 'B4': 'CANT2', 'B58': 'CANT2', 'XRAM': 'CANT2'}, 'RAM'),
    ('XL/XE', {**OPX, 'B58': 'OK', 'XRAM': 'OK', 'XK': '960', 'SIZE': '1088K'}, 'MENU'),
    ('400/800', {**OP8, 'XRAM': 'MORE:41:E5', 'XK': '1024', 'BOARD': 'INCOG', 'SIZE': '1072K'}, 'MENU'),
    # the MMU on the dead test (Mike, 2026-12-28): its line there, the round goes on; the self-test in bank 2's place
    ('XL/XE', {**OPX, 'MMU': 'OSIN'}, 'DEAD'), ('XL/XE', {**OPX, 'MMU': 'SELFIN', 'B2': 'CANT2'}, 'DEAD'),
    ('XL/XE', {k: OPX[k] for k in ('PIA', *OPRAM, 'XOS', 'SELF', 'ANTIC', 'GTIA', 'POKEY')} | {'MMU': 'OSIN', 'B4': 'CANT2', 'B58': 'CANT2', 'XRAM': 'CANT2'}, 'MENU'))


def op_want(m):
    """The dead test's every row and result on machine m: {SYM: {result: (its line, its phrase)}}."""
    return {r['sym']: {k: (mkrows.put(mkrows.named(m, r), r, text), ws) for k, (_, text, ws) in r['results'].items()
                       if m in r['cant'].get(k, m)}
            for r in mkrows.shown(m, 'DEAD')}


def op_colour(num):
    """A result's colour, by its number."""
    return int(mkrows.table()['colours']['OK' if num < mkrows.NONE else 'NONE' if num < mkrows.CANT else 'CANT' if num < mkrows.BAD
                                         else 'BAD'][1:], 16)


def op_page_text(screens, events, out):
    """The pictures, letter for letter (a test's own drawing, a line the table leaves blank there, may
    not be a part's line); every result of every row on its own line on every screen that shows it, in
    its columns; a line a part, whatever the screen; no chip named on a test's screen; red for a
    fault alone; the verdicts and the keys. (The table is the last build's: op-rows-asm says if
    rows.txt changed since.)"""
    t, miss = mkrows.table(), []
    ln, names = t['lines'], tuple(r['name'] for r in t['rows'])
    v = f"V{t['version']}"
    *pics, listed = [b.splitlines() for b in OPDOC.read_text(encoding='utf-8').replace('\r', '').split('```\n')[1::2]]
    pics = [[r[4:44].rstrip() for r in p] for p in pics]
    for n, (want, (m, res, screen)) in enumerate(zip(pics, OPPICS, strict=True), 1):
        want = [re.sub(r'^HELD: \w+', lambda h: ' ' * len(h[0]), re.sub(r'(\S+ )V0\.16\.xx', lambda m: ' ' * (8 - len(v)) + m[1] + v, w)) for w in want]      # (the dead test's name; HELD:, the RAM test's own)
        got = mkrows.page(m, res, screen)
        miss += [f'picture {n}: {len(got)} and {len(want)} lines'] * (not len(got) == len(want) == 24)
        miss += [f'picture {n} line {i}: {g!r}, not {w!r}' for i, (g, w) in enumerate(zip(got, want))
                 if g != w and (g or screen in ('DEAD', 'MENU') or w.startswith(names))]
    # (a RAM row's masks and the known OSes are the pictures' alone)
    has = [f"{r['sym']} {k}{', ' + r['cant'][k][0] if r['cant'].get(k, r['on']) != r['on'] else ''} | {text} | {' '.join(ws)}".rstrip(' |')
           for r in t['rows'] for k, (_, text, ws) in r['results'].items() if not re.fullmatch(r'K?\d+', k)]
    listed = [' | '.join(c.strip() for c in x.split('|')) for x in listed]
    miss += [f'the results, listed: {x!r}' for x in listed if x not in has] + [f'the results, not listed: {x!r}' for x in has if x not in listed]
    for m, good in (('400/800', OP8), ('XL/XE', OPX)):
        rows = mkrows.shown(m, 'MENU')
        if {r['sym'] for r in rows} != set(good) - {'OWN'} or len({(r['line'], (r['field'] or [0])[0]) for r in rows}) != len(rows) or {
                r['line'] for r in rows} & {0, 22, 23}:
            miss.append(f"{m}: the menu's rows {[(r['sym'], r['line']) for r in rows]}")
        keys = {line: k for k, line in mkrows.digits(m).items()}
        miss += [f'{m}: the digits {keys}'] * (sorted(keys.values()) != [str(n) for n in range(8)])
        for screen in t['screens']:
            named = screen in ('DEAD', 'MENU')
            for r in mkrows.shown(m, screen):
                for sym, (num, text, _) in r['results'].items():
                    if m not in r['cant'].get(sym, m):
                        continue
                    p = mkrows.page(m, {**good, r['sym']: sym}, screen)
                    base = mkrows.states(m, {**good, r['sym']: sym}, r['line'], screen)[-1]         # (the line's other fields, good)
                    text = text.format(bits='', bank='', size='', off='') if '{' in text else text     # (its runtime parts: none here)
                    got, want = p[r['line']], mkrows.put(base, r, text if named or text[:5] != "CAN'T" else text.split(':')[0])
                    if screen == 'MENU' and r['line'] in keys:
                        want = want.ljust(39) + keys[r['line']]
                    if got != want or max(map(len, p)) > 40:
                        miss.append(f'{m} {screen} {sym}: {got!r}, not {want!r} (within 40)')
                    miss += [f'{m} {screen}: {x!r} names a chip' for x in p if not named and re.search('PIA|POKEY|GTIA|ANTIC', x)]
    red = [k for k, c in t['colours'].items() if 2 <= int(c[1:], 16) >> 4 <= 5]
    miss += [f'red, or near it: {red}'] * (red != ['BAD'])
    # good RAM is what test 1's lines alone need (the dead test reads the OS's with none; a tape has test 1 alone)
    ram = [r['sym'] for r in t['rows'] if any(sym[:4] == 'CANT' and 'RAM' in x for sym, (_, x, _) in r['results'].items())]
    miss += [f'lines that need RAM: {ram}'] * (ram != ['OD8', 'OE0', 'OF0', 'XOS', 'SELF', 'BASIC'])
    # the verdict and the keys: two unrelated parts, one part on two rows, bank 1
    for m, res, screen, line, want in (
            ('XL/XE', {}, 'DEAD', 0, ln['TESTING']),
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE'}, 'DEAD', 0, ln['MANY']),
            ('XL/XE', {**OPX, 'B2': 1, 'ANTIC': 'VCOUNT'}, 'DEAD', 0, ln['MANY']),
            ('XL/XE', {**OPX, 'B2': 1, 'ZP': 1}, 'DEAD', 0, ln['FAULT'].format(mkrows.row('ZP')['name'])),
            ('XL/XE', {**OPX, 'PIA': 'UNSTABLE', 'SELF': 'CANT', 'MMU': 'CANT'}, 'DEAD', 0, ln['FAULT'].format('PIA')),
            ('XL/XE', {**OPX, 'SELF': 'CANT'}, 'DEAD', 0, ln['NOTALL']),
            ('400/800', {**OP8, 'OE0': 'SWAP2', 'OF0': 'SWAP2', 'GTIA': 'PAL'}, 'DEAD', 0, ln['FAULT'].format(mkrows.row('OE0')['name'])),
            *(('400/800', {**OP8, 'OE0': r, 'GTIA': 'PAL'}, 'DEAD', 0, w) for r, w in (
                ('UNSTABLE', ln['MANY']), ('BIT3', ln['MANY']), ('GONE', ln['MANY']),
                *((r, ln['FAULT'].format(mkrows.row('OE0')['name'])) for r in ('UNKNOWN', 'WSET1')))),
            ('400/800', {**OP8, 'B2': 'NONE', 'B3': 'NONE'}, 'DEAD', 0, ln['PASS']),
            ('400/800', {**OP8, 'ZP': 4, 'B1': 4}, 'DEAD', 22, ln['NOGO'].format(mkrows.short(mkrows.row('B1')['name']))),
            *(('400/800', {**OP8, k: 4}, 'DEAD', 22, ln['NOGO'].format(mkrows.short(mkrows.row(k)['name']))) for k in ('ZP', 'STACK')),     # (both are in bank 1)
            # no store: one text, whichever row is up (the cartridge has no other there)
            *((m, {k: r}, 'DEAD', at, want) for m, k, r in (*(('400/800', k, 4) for k in OPRAM), ('XL/XE', 'ZP', 'OK'), ('XL/XE', 'PIA', 'GONE'))
              for at, want in ((0, ln['NORAM']), (22, ln['NOGO'].format(mkrows.short(mkrows.row('B1')['name']))))),
            # the suite: a fault before what isn't tested; a test at work says so whatever it has found
            ('XL/XE', {'B2': 1}, 'MENU', 0, ln['FAULT'].format(mkrows.row('B2')['name'])),
            ('XL/XE', {'B2': 1}, 'RAM', 0, ln['TESTING']),
            # (the cartridge's own fault first, but only where test 1's find belongs)
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE', 'OWN': 'BAD'}, 'MENU', 0, ln['CART']),
            ('XL/XE', {'OWN': 'BAD'}, 'T1', 0, ln['TESTING']), ('XL/XE', {**OPX, 'OWN': 'BAD'}, 'RAM', 0, ln['PASS']),
            ('XL/XE', {**OPX, 'OWN': 'CANT'}, 'MENU', 0, ln['NOTALL']), ('XL/XE', {**OPX, 'OWN': 'CANT'}, 'T1', 0, ln['NOTALL']),
            # (test 1's last find is its own: every line in and none of that, it is at work, a fault found or not)
            *((m, {k: v for k, v in {**good, **bad}.items() if k != 'OWN'}, 'T1', at, ln[want]) for m, good, bad in (
                ('400/800', OP8, {}), ('XL/XE', OPX, {}), ('400/800', OP8, {'OE0': 'UNKNOWN'})) for at, want in ((0, 'TESTING'), (22, 'SKIP'))),
            ('400/800', OP8, 'T1', 0, ln['PASS']), ('400/800', OP8, 'T1', 22, ln['GO']),
            ('XL/XE', {**OPX, 'SOUND': 'MORE', 'KEYBOARD': 'STUCK'}, 'MENU', 0, ln['FAULT'].format(mkrows.row('KEYBOARD')['name'])),
            ('XL/XE', {**OPX, 'B2': 1, 'BASIC': 'CANT2'}, 'T1', 0, ln['NOTALL'])):
        got = mkrows.page(m, res, screen)[line]
        got = got.split('  ')[0] if line == 22 else got         # (the keys alone: the machine stands at the row's right edge)
        miss += [f'{m} {screen} {res}: {got!r}, not {want!r}'] * (got != want)
    return miss[:20]


def op_page_words(screens, events, out):
    """All good is the good round's phrase alone; any fault every row's once, in the page's
    order (many faults: the power supply's first); some rows' alone, theirs. A phrase is 8 words
    or fewer (Y's three bits); a number is in its kind's range, under 128 (S beside its no-store
    bit), and has one phrase. A line of the suite's has no words."""
    miss, says = [], dict(mkrows.table()['verdicts'])
    for m, good in (('XL/XE', OPX), ('400/800', OP8)):
        wants = op_want(m)
        for bad, first in (({}, None), ({'PIA': 'GONE'}, []), ({'B2': 0xF0}, []), ({'PIA': 'GONE', 'B2': 0b100101}, [says['SUPPLY']])):
            res = {**good, **bad}
            want = [says['GOOD']] if first is None else first + [wants[k][str(res[k])][1] for k in wants]
            got = mkrows.words(m, res)
            miss += [f'{m} {bad}: {got}, not {want}'] * (got != want)
        miss += [f'{m}: words with no result'] * (mkrows.words(m, {}) != [])
        for row, want in wants.items():
            said = {}
            for sym, (line, ws) in want.items():
                got, num = mkrows.words(m, {row: sym}), mkrows.row(row)['results'][sym][0]
                if got != [ws] or not 0 < len(ws) <= 8 or said.setdefault(num, ws) != ws:
                    miss.append(f'{m} {row} {sym}: {got}, not {[ws]} (number {num}, a phrase each)')
    for r in mkrows.table()['rows']:
        for sym, (num, text, ws) in r['results'].items():
            low, high = {'O': (0, mkrows.NONE), 'N': (mkrows.NONE, mkrows.CANT), 'C': (mkrows.CANT, mkrows.BAD), 'B': (mkrows.BAD, 128)}[text[0]]
            if not low <= num < high or bool(ws) != ('DEAD' in r['screens']):
                miss.append(f"{r['sym']} {sym}: number {num} (its kind {low}-{high - 1}), {ws}")
    return miss[:20]


def op_proof(name):
    """build.py's rowproof name: (its bytes from $A000, its labels)."""
    at = BUILD / 'rowproof' / name
    return at.with_suffix('.bin').read_bytes(), {p[2]: int(p[1], 16) for p in map(str.split, lines_of(at.with_suffix('.lab'))) if len(p) == 3}


def op_rows_asm(screens, events, out):
    """build/rows.asm's bytes, as the banks will have them (build.py's rowproof: each
    row's bank, each part of a RAM row's lines, the shared blocks): every line by its
    index (its fragment, address, colour, r), none over a page, every phrase by its
    columns, the names, all the table's; the equates of each row's line and part. And rows.json is
    rows.txt's as it is now."""
    t, miss = mkrows.table(), []
    listed = [ln.split(':')[0].strip() for ln in lines_of(WORDDIR / 'words.txt') if ln.strip() and ln[0] != '#']
    if json.loads(json.dumps(mkrows.build_table(t['version'], listed))) != t:
        miss.append('build/rows.json is not rows.txt\'s: build first (build.py --nodeploy)')
    word = {n: w for w, n in t['wordno'].items()}
    wants = {**op_want('400/800'), **op_want('XL/XE')}

    def text(b, a):                     # the 40 screen codes at a
        return ''.join('v' if c == 0x3C else chr(c + 32) for c in b[a - 0xA000:a - 0xA000 + 40]) if (a & 0xFFF) <= 0xFD8 else 'over 4K'     # ($3C: DFONT's down arrow)

    def shown(b, lab, i):               # index i: its line, by the fragment and by the address; colour; r
        f, at = b[lab['RL_DL'] - 0xA000 + 4 * i:][:4], [b[lab[f'RL_{k}'] - 0xA000 + i] for k in ('LO', 'PG', 'C', 'R')]
        a = f[1] | f[2] << 8
        if f[0] != 0x42 or f[3] or a != at[0] + 256 * at[1] or (a & 255) > 215 or b[a - 0xA000 + 40] != 255:
            return f'fragment {f.hex()}, address {at[:2]}'
        return text(b, a).rstrip(), at[2], at[3]
    parts = [p for p in dict.fromkeys(mkrows.row(k)['part'] for k in OPROWS) if p]
    for n, (row, line) in enumerate(OPROWS.items()):
        ram, want, r = row in OPRAM, wants[row], mkrows.row(row)
        proofs = [op_proof(f'rows-{n}' + f'p{p}' * ram) for p in range(4 if ram else 1)]
        lab = proofs[0][1]
        firsts = [0, lab['RP_1'], lab['RP_2'], lab['RP_3'], 256] if ram else []
        for sym, (said, ws) in want.items():
            num, b = r['results'][sym][0], proofs[0][0]
            cols = [b[lab[f'PW{p}'] - 0xA000 + num] for p in range(lab['PWN'])] + [0]
            if [word[c] for c in cols[:cols.index(0)]] != ws:
                miss.append(f'{row} {sym}: the phrase {cols}, not {ws}')
            p, i = 0, num
            if ram:
                mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
                p = 0 if mask is None else sum(mask >= f for f in firsts[1:4])
                i = lab[f'RX_{row}_{sym}'] if mask is None else mask - firsts[p]
            got = shown(*proofs[p], i)
            if got != (said, op_colour(num), num):
                miss.append(f'{row} {sym}: part {p} index {i}: {got}, not {said!r}, {op_colour(num)}, {num}')
        eq = {f'ROW_{row}': n, f'LINE_{row}': line, f'PART_{row}': 1 << parts.index(r['part']) if r['part'] else 0,
              f'PARTR_{row}': r['only'],
              'ROWOFF': {'400/800': 0, 'XL/XE': 0x40}[r['on'][0]] if len(r['on']) == 1 else 255, 'RC_WORK': int(t['colours']['WORK'][1:], 16)}
        miss += [f'{k} = {lab.get(k)}, not {v}' for k, v in eq.items() if lab.get(k) != v]
    b, lab = op_proof(f'rows-{len(OPROWS)}')       # (the verdicts' one bank, the row after the last: a phrase by r, in their order)
    for r, (k, ws) in enumerate(t['verdicts']):
        cols = [b[lab[f'PW{p}'] - 0xA000 + r] for p in range(lab['PWN'])] + [0]
        miss += [f'{k}: the phrase {cols}, not {ws}'] * ([word[c] for c in cols[:cols.index(0)]] != ws)
    miss += [f"ROW_{k} = {lab.get(f'ROW_{k}')}" for n, (k, _) in enumerate(t['verdicts'], len(OPROWS)) if lab.get(f'ROW_{k}') != n]
    b, lab = op_proof('rows-PAGE')
    osat, chips = OPROWS['OD8'], OPROWS['ANTIC']
    for m, o in (('400/800', '8'), ('XL/XE', 'X')):
        names = mkrows.page(m, {'B1': 'NORAM'})
        names[OPROWS['B1']] = mkrows.named(m, mkrows.row('B1'))
        end = OPROWS['POKEY'] + 1
        at = [('1', osat), ('O' + o, chips - osat), ('A', end - chips), ('', 22 - end), ('22' + o, 2)]
        got = [text(b, lab[f'NB_{k}'] + 40 * i).rstrip() if k else '' for k, c in at for i in range(c)]
        miss += [f'{m} names: {got}'] * (got != names)
    ln, name = t['lines'], [mkrows.row(k)['name'] for k in OPROWS]
    b1 = mkrows.row('B1')
    verd = {'VD_TEST': ln['TESTING'], 'VD_PASS': ln['PASS'], 'VD_MANY': ln['MANY'], 'VD_UNST': b1['results']['UNSTABLE'][1],
            'VD_UNSF': mkrows.ftext(b1['results']['UNSTABLE'][1], b1['field'][2]),
            'VD_GO8': mkrows.keys('400/800', 'DEAD', ['GO'])[1], 'VD_GOX': mkrows.keys('XL/XE', 'DEAD', ['GO'])[1],
            **{f'VD_B{k}': mkrows.keys('', 'DEAD', ['GO'], board=k)[1] for k in t['boards']},
            **{f'VD_NO{n}': ln['NOGO'].format(mkrows.short(name[n])) for n in (1, 2, 3)}, **{f'VD_F{n}': ln['FAULT'].format(k) for n, k in enumerate(name)}}
    miss += [f'{k}: {text(b, lab[k]).rstrip()!r}' for k, v in verd.items() if text(b, lab[k]).rstrip() != v]
    # the store: a result a row, and beside it a RAM row's whole mask (all bits: the results page)
    if [lab.get(k) for k in ('ST_RES', 'ST_MASK', 'ST_LEN')] != [0, 16 - lab['ROW_ZP'], 16 + len(OPRAM)]:
        miss.append('the store: ST_RES, ST_MASK, ST_LEN')
    return miss[:20]


def op_board_asm(screens, events, out):
    """build/board.asm's bytes as an image has them (build.py's rowproof: each screen of the
    suite alone, and all of them), read as mkrows.board()'s notes say: every result of every row,
    the names, titles, keys, verdicts and the menu's digits are mkrows.page()'s; an image has its
    own screens' rows and no other."""
    t, miss = mkrows.table(), []
    tests = [k for k in t['screens'] if k != 'DEAD']
    for name in (*tests, 'ALL'):
        b, lab = op_proof(f'board-{name}')

        def text(a, menu=False, mask=0):
            s, it = '', iter(b[a - 0xA000:])
            for c in it:
                if c == 0xFF or c == 0xFD and not menu:
                    return s
                if c == 0xF7:           # (every fault's first five)
                    s += 'BAD: '
                    continue
                if 0xF8 <= c <= 0xFB:   # (a result's runtime parts: nothing with a result's plain name, as mkrows.page gives it)
                    continue
                if c == 0xFE:
                    return s + ''.join(f' {n}' for n in range(8) if mask >> n & 1)
                if c == 0xFC:           # (a field's: the digits alone, so many at most, a + for more)
                    cap, d = next(it), ''.join(str(n) for n in range(8) if mask >> n & 1)
                    return s + (d if len(d) <= cap else d[:cap - 1] + '+')
                s += {lab['ARB'] + 3: '>', lab['ARB'] + 2: '<', lab['ARB'] + 1: 'v', lab['ARB']: '^', 0xFD: ''}.get(c, chr(c + 32))

        def table(at, size):            # its entries, to the $FF
            at -= 0xA000
            while b[at] != 0xFF:
                yield b[at], b[at + 1:at + size]
                at += size

        def addrs(e):
            return [e[i] | e[i + 1] << 8 for i in range(0, len(e), 2)]
        own = tests if name == 'ALL' else [name]
        rows = [(f, e[0], *addrs(e[1:5]), *e[5:8]) for f, e in table(lab['BD_TAB'], lab['BDLEN'])]     # (..., BD_*, a field's column, its columns)
        tabs = {n: (e[0], addrs(e[1:])) for n, e in table(lab['BS_TAB'], 10)}
        miss += [f'{name}: the screens {list(tabs)}'] * (list(tabs) != [lab[f'BS_{k}'] for k in own])
        for m, no in (('400/800', lab['BDF_XL']), ('XL/XE', lab['BDF_800'])):
            for screen in own:
                num, menu = lab[f'BS_{screen}'], screen == 'MENU'
                keys = [text(a) for a in tabs[num][1]]
                mine = {bd: (f, k, text(n), res, col, fl) for f, k, n, res, bd, col, fl in rows if not f & no and (menu or k == num)}
                want = mkrows.shown(m, screen)
                if [f & 31 for f, *_ in mine.values()] != [r['line'] for r in want] or [lab[f"BD_{r['sym']}"] for r in want] != list(mine):
                    miss.append(f'{name} {m} {screen}: the lines {list(mine)}')
                    continue
                last = [[r['sym'] for r in want if r['line'] == q['line']][-1] == q['sym'] for q in want]
                if [(fl & 127, bool(fl & 128)) for *_, fl in mine.values()] != [(mkrows.flen(r) if r['field'] else 0, bool(r['field']) and e) for r, e in zip(want, last)]:
                    miss.append(f"{name} {m} {screen}: the fields' columns {[fl for *_, fl in mine.values()]}")

                def drawn(res, done):   # the page as the suite will draw it, its verdict left out
                    s = ' ' * tabs[num][0] + keys[2 * done]        # (the name at its column of row 21, and on into row 22 the keys)
                    p = [''] * 21 + [s[:40].rstrip(), s[40:], keys[2 * done + 1]]
                    for r in want:
                        f, k, nm, at, col, fl = mine[lab[f"BD_{r['sym']}"]]
                        got = ''
                        if r['sym'] in res:
                            sym = str(res[r['sym']])
                            entry = [addrs(e)[0] for n, e in table(at, 3) if n <= r['results'][sym][0]][-1]
                            got = text(entry, menu, int(sym) if sym.isdigit() else 0)
                        ln = r['line']
                        if fl:          # a field: its own columns, the name, a blank, the result
                            p[ln] = (p[ln].ljust(col)[:col] + f'{nm} {got}'.ljust(fl & 127) + p[ln][col + (fl & 127):]).rstrip()
                        else:
                            p[ln] = f'{nm:<11}{got}'.rstrip()
                        if menu and f & lab['BDF_KEY']:
                            p[ln] = p[ln].ljust(39) + str(k)
                    return p
                good = OP8 if m == '400/800' else OPX
                for res, done in [({}, 0), (good, 1)] + [({**good, r['sym']: sym}, 1) for r in want for sym in r['results']
                                                        if m in r['cant'].get(sym, m) and sym not in r['deadonly']]:     # (never the suite's to show)
                    got, exp = drawn(res, done), mkrows.page(m, res, screen)
                    exp[0] = ''
                    at, k = 22 + menu, len(t['lines']['PICK' if menu else 'GO'])       # (the machine and its RAM at the right of row 22, the
                    exp[at] = exp[at][:k].rstrip()                                      # menu's 23: machine.asm prints them, by bm_tab)
                    miss += [f'{name} {m} {screen}: {g!r}, not {w!r}' for g, w in zip(got, exp) if g != w]
        verd = {'TESTING': name != 'MENU', 'CART': name in ('MENU', 'T1', 'ALL'), 'MANY': name in ('MENU', 'ALL'), 'FAULT': 1, 'NOTALL': 1, 'PASS': 1}
        miss += [f'{name}: BV_{k}' for k, on in verd.items() if on != (f'BV_{k}' in lab) or on and text(lab[f'BV_{k}']) != t['lines'][k].format('')]
        # the names for the machine: its column with a size of two digits, the text
        got = [(e[0], text(addrs(e[1:3])[0])) for e in (b[lab['BM_TAB'] - 0xA000 + 3 * n:][:3] for n in range(2 + 2 * len(t['boards'])))]
        names = ['400/800', 'XL/XE'] + [bd[m] for bd in t['boards'].values() for m in ('XL/XE', '400/800')]
        miss += [f'{name}: the machines {got}'] * (got != [(36 - len(n), n) for n in names])
        if 'BD_MENU' in lab:            # (the bits' values are free: the same part, the same bit; the needs' rows: op-suite-menu-rows)
            got = [(b[at + 1] & 127, b[at + 2]) for at in (lab['BD_MENU'] - 0xA000 + lab['BDLEN'] * n for n in range(len(t['rows'])))]
            same = {(r['part'], g[0]) for r, g in zip(t['rows'], got)}
            if len(same) != len({p for p, _ in same}) or len(same) != len({g for _, g in same}) or ('', 0) not in same or any(
                    g[1] != r['only'] for r, g in zip(t['rows'], got)):
                miss.append(f'{name}: the parts {got}')
        miss += [f'{name}: the parts'] * (('BD_MENU' in lab) != (name in ('MENU', 'ALL')))
    return miss[:20]


def op_words_recorded(screens, events, out):
    """Every word the page can say is in words.txt with its .bin; each missing
    one is a miss by name."""
    listed = {ln.split(':')[0].strip() for ln in lines_of(WORDDIR / 'words.txt') if ln[:1] != '#'}
    return [f'no recording: {w}' for w in sorted(mkrows.table()['words'])
            if w not in listed or not (WORDDIR / f'{w}.bin').exists()]


def op_word_len(lo, hi, t1=60):
    """('fn', ...): every word started by t1 s, on either output, lasts lo to hi of its
    file's samples at one a scan line, 8 lines over allowed (the way to its bank, past up to 31)."""
    return ('fn', t1 + 2, functools.partial(_op_word_len, lo, hi, t1))


def _op_word_len(lo, hi, t1, screens, events, out):
    sp = [w for w in op_said(op_switches(events, out), events) if w[2] < t1 * LPS]
    if len({w for w, *_ in sp}) < 3 or {ps for _, ps, *_ in sp} != {'P', 'S'}:
        return [f'by {t1} s only {sorted({(w, ps) for w, ps, *_ in sp})}']
    miss = [f'{w} ({ps}) at {a / LPS:.2f} s: {(b - a) / wordlen(w):.1%} of its length'
            for w, ps, a, b in sp if not lo * wordlen(w) <= b - a <= hi * wordlen(w) + 8]
    return miss[:4] + [f'{len(miss)} of {len(sp)} words'] * bool(miss)


def op_word_regs(screens, events, out):
    """The cartridge's word banks as the row banks enter them (speak.asm: WORDB on): the first one's $A003, A the word's number (W_*), Y the row, the pass
    and the place. Every word the rows and the verdicts say,
    on each pass is its file's samples, each on its line; back at bank ROWB + row with
    A RA_WORD, Y and S as they were; START and the sticks looked at between its pages, what was down
    noted for page.asm; no keyboard, no memory else, SKCTL and the PIA never written (the row's
    bank has the keys' latch on: OP-12). And its pace with
    no ANTIC: 85-105% of its length, 104 cycles at most between two samples (a line's
    105, refresh off)."""
    miss, num = [], mkrows.table()['wordno']
    syms = ridsyms()
    run, late = WordRun(syms['WORDB'], syms['WORDN'], KEYNOTES[1:]), 0
    said = {w for r in mkrows.table()['rows'] for v in r['results'].values() for w in v[2]} | {
        w for _, ws in mkrows.table()['verdicts'] for w in ws}
    lo = hi = None
    for i, name in enumerate(sorted(said)):
        q, plain, _, _ = levels(name)
        want = [(p - 1 + k, q[p - 1 + k]) for p in plain for k in (0, 1)]
        for spk in (0, 1):
            run.tap = len(q) // 3
            y = (i * 5 + 3) % 16 << 4 | spk << 3 | i % 8        # (every row and the verdicts' bank, every place)
            bad, aud, gap, left = run.run(num[name], y, 0x80 | i)
            at = f"{name} ({'PS'[spk]}): "
            m = run.mpu
            back = (left, m.a, m.y, m.sp)
            ok = (syms['ROWB'] + (y >> 4), RA_WORD, y, 0x80 | i)
            looks = [0, *(bisect.bisect(run.lines, x) for x in run.looks), len(run.lines)]     # (a sample a line)
            if max(b - a for a, b in zip(looks, looks[1:])) > KEYGAP:
                miss.append(at + 'its looks at the keys over 50 ms apart')
            late = max(late, *(b - a for a, b in zip(looks, looks[1:])))
            down = any(run.tap <= n < run.tap + TAPLINES for n in [sum(c <= x for c in run.lines) for x in run.looks])
            if run.note != {0xA6E: 1 if down else 0xFF, 0xA6F: 0xFF, 0xA70: 0xFF} or run.also != ({0x466E: 1, 0x866E: 1} if down else {}):   # (1: START alone, in each store's place)
                miss.append(f'{at}noted {run.note}, START down at a look {down}')
            if bad or back != ok:
                miss.append(f'{at}{bad} back at bank, A, Y, S {back}, not {ok}')
            got = [(k - 1, v) for k, v in run.spk] if spk else [(k - 1, v & 15) for k, v in aud[1:]]
            if (run.spk, aud)[spk]:
                miss.append(at + 'the other output written')
            if got != [(k, v & 8 if spk else v) for k, v in want] or len(run.lines) != len(q):
                miss.append(at + 'not its samples, each on its line')
            pace = (run.lines[-1] - run.lines[0]) / 114 / (len(q) - 1)
            lo, hi = min(lo or pace, pace), max(hi or pace, pace)
            if not 0.85 <= pace <= 1.05 or gap > LINE:
                miss.append(f'{at}{pace:.1%} of its length with no ANTIC, {gap} cycles at most')
    print(f'START and the sticks looked at every {late / 15.7:.0f} ms at least')
    print(f'the words with no ANTIC: {lo:.1%} to {hi:.1%} of their length')
    return miss[:8]


def op_row_regs(screens, events, out):
    """The start (start.asm) and the row banks (row.asm) by their listings: no stack but TSX and TXS (S is a value),
    no zero page or pointer, nothing under $A000 stored or read but the chips (and the
    self-test's $5000, in its own row) and a store (store.asm); and the bank switch. The MMU's row alone has RAM, page zero
    and the stack, from where it has found the store in bank 1 (mu_r) to its test's end: the copy of mmu.asm and its call. The RAM's test (ramrow.asm):
    RAM too, but no page of its store; the PIA only where bank 2's judge asks it."""
    from py65.devices.mpu6502 import MPU
    miss, n, table = [], 0, MPU().disassemble
    for b in [DEADBK, *range(ridsyms()['ROWB'], ridsyms()['WORDB'])]:
        code = (BUILD / f'dead{b}.bin').read_bytes()
        for pc, mnem, arg in lst_code(BUILD / f'dead{b}.lst'):
            op, n = code[pc - 0xA000], n + 1
            mode = table[op][1]
            a = int.from_bytes(code[pc - 0x9FFF:pc - 0x9FFD], 'little')
            if b == ridsyms()['ROWB'] + list(OPROWS).index('SELF') and mode[:2] == 'ab' and 0x5000 <= a < 0x5800:
                continue
            if b == ridsyms()['ROWB'] + list(OPROWS).index('MMU'):
                mu = labels_of(BUILD / f'dead{b}.lab')
                if mu['ROWTEST0.RT_MMU0.MU_R'] <= pc < mu['ROWTEST0.RT_MMU0.MU_X']:
                    continue
            s = b - ridsyms()['RAMBK']
            if mode == 'abs' and a in KEYNOTES and s not in (1, 2, 3):
                continue
            if 0 <= s < 5 and mode[:2] == 'ab' and a < 0xA000 and (s > 2 or not 0 <= a - RAMSTORE[s] < 0x800):
                continue
            if not 0 <= s < 4 and mode[:2] == 'ab' and any(-1 <= a - at < 0x800 for at in RAMSTORE):
                continue            # (the store: absolute addresses, never a pointer)
            if mode[:2] == 'ab' and 0x9F80 <= a < 0xA000 and mnem[:2].upper() == 'LD' and mode != 'abs':
                continue            # (a table by X, $80 | r)
            if 0 <= b - ridsyms()['PAGEBK'] < 3 and (0x33D <= a < 0x365 or a >> 8 == 8):
                continue            # (the hand-over: the warm-start marks, DTRES, DTMASK, the extra banks' block to XMORE, INSTAT)
            if 0 <= s < 5 and mode == 'abs' and a >> 8 == 0xD3 and (a & 255 or mnem.upper() != 'LDA') and pc < labels_of(BUILD / f'dead{b}.lab').get('RJ_P', 0xFFFF):
                miss.append(f'bank {b} ${pc:04X}: {mnem} {arg}')
            if (op in STACKOPS and pc != 0xA006 or mode[:2] in ('zp', 'in')
                    or mode[:2] == 'ab' and a < 0xA000 or mode[:2] == 'ab' and mnem[:2].upper() == 'ST'
                    and not 0xD000 <= a < 0xD600 and not (0 <= s < 5 and a == 0xCFFF)):      # (ramrow.asm's AXBANK0)
                miss.append(f'bank {b} ${pc:04X}: {mnem} {arg}')
    return miss[:8] or ([] if n > 10000 else [f'{n} instructions'])     # (the listings read)


KEYNOTES = range(0xA6D, 0xA71)          # store.asm's SB_KS, SB_KC, SB_K1 and SB_K2 in store 1: every bank's looks at the keys
RAMSTORE = 0x400, 0x4000, 0x8000       # ramrow.asm's: a store's first byte, by the bank it is in


class RowRun:
    """Row banks (row.asm) as py65 runs them, {bank: its bytes}: from $A003 with A and Y,
    through XBANK, a word handed back at once, to a bank that isn't given. VCOUNT and WSYNC
    by the cycles (NTSC, no DMA); RANDOM as a POKEY that is there; OPMACHAT's bytes os's; other reads by read (a function
    of the address), $FF without. The look's third frame is its last (its count in Y, at
    RS_F). Afterwards: writes [(the frame's line, register, value)] of the last frame begun,
    sent (the serial bytes), said [(W_*, Y, S)], end (bank, A)."""

    frame, vcount = 262, (0xFF, 0)          # its lines; VCOUNT's reads: AND, OR

    def __init__(self, img, syms, rs_f, os=(0xE7, 1, 0), read=None):
        self.img, self.syms, self.rs_f, self.read = img, syms, rs_f, read
        self.os = dict(zip(OPMACHAT, os))

    def __getitem__(self, a):
        if 0xA000 <= a < 0xC000:
            return self.img[self.bank][a - 0xA000]
        if a == 0xD40B:
            return self.mpu.processorCycles // 114 % self.frame // 2 & self.vcount[0] | self.vcount[1]
        if a == 0xD20A:
            self.rnd = (self.rnd + 37) & 0xFF
            return self.rnd if self.skctl else 0xFF
        return self.os[a] if a in self.os else self.read(a) if self.read else 0xFF

    def __setitem__(self, a, v):
        if a == WSYNC:
            self.sync = True
        elif a == 0xD20D:
            self.sent.append(v)
        else:
            if a == 0xD20F:
                self.skctl = v
            self.writes.append((self.mpu.processorCycles // 114 % 262, a, v))

    def run(self, bank, a, y, until=None):
        from py65.devices.mpu6502 import MPU
        self.bank, self.sync, self.sent, self.said, self.writes, looks = bank, False, [], [], [], 0
        self.skctl, self.rnd = 3, 0
        m = self.mpu = MPU(memory=self, pc=0xA003)
        m.a, m.x, m.y, m.sp = a, bank, y, 0x5A
        for _ in range(3_000_000):
            if until and until(self):
                return self
            if m.pc == XBANK:
                m.pc = 0xA003
                if m.x == self.syms['WORDB']:
                    self.said.append((m.a, m.y, m.sp))
                    m.a, m.x = RA_WORD, self.syms['ROWB'] + (m.y >> 4)
                if m.x not in self.img:
                    self.end = m.x, m.a
                    return self
                self.bank = m.x
            if m.pc == self.rs_f.get(self.bank):
                looks += 1
                self.writes = []
                if looks == 3:
                    m.y = 1
            m.step()
            if self.sync:
                m.processorCycles, self.sync = -(-m.processorCycles // 114) * 114, False
        self.end = 'never', 0
        return self


def op_b2(**kw):
    """(RowRun of bank 2's row, its line's four banks; them, by part; their labels by bank)."""
    at = ridsyms()['ROWX'] + 9
    banks = [ridsyms()['ROWB'] + 4, at, at + 1, at + 2]
    lab = {b: labels_of(BUILD / f'dead{b}.lab') for b in banks}
    return RowRun({b: (BUILD / f'dead{b}.bin').read_bytes() for b in banks}, ridsyms(),
                  {b: v['RS_F'] for b, v in lab.items()}, **kw), banks, lab


def op_index(row, sym, lab):
    """(the bank that has a RAM row's result sym, its line's index there): lab a bank's RP_, RX_."""
    n = list(OPROWS).index(row)
    mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
    p = 0 if mask is None else sum(mask >= lab[k] for k in ('RP_1', 'RP_2', 'RP_3'))
    return (ridsyms()['ROWX'] + 3 * n + p - 4 if p else ridsyms()['ROWB'] + n,
            lab[f'RX_{row}_{sym}'] if mask is None else mask - (0, lab['RP_1'], lab['RP_2'], lab['RP_3'])[p])


def op_vcount_bits(screens, events, out):
    """ANTIC's row, by its listing's bank: VCOUNT with any one bit that never changes is BAD, a good one OK, NTSC and PAL."""
    miss, b = [], ridsyms()['ROWB'] + list(OPROWS).index('ANTIC')
    r, lab = RowRun({b: (BUILD / f'dead{b}.bin').read_bytes()}, ridsyms(), {}), labels_of(BUILD / f'dead{b}.lab')
    for r.frame in (262, 312):
        for r.vcount in [(0xFF, 0)] + [v for n in range(8) for v in ((0xFF ^ 1 << n, 0), (0xFF, 1 << n))]:
            r.run(b, 0, 0, until=lambda r: r.mpu.pc == lab['R_LINE'])
            want = mkrows.row('ANTIC')['results']['OK' if r.vcount == (0xFF, 0) else 'VCOUNT'][0]
            miss += [f'{r.frame} lines, VCOUNT and/or {r.vcount}: {r.mpu.y}, not {want}'] * (r.mpu.y != want)
    return miss


def op_line_index(screens, events, out):
    """The engine picks a line by its index, one way for every row (ruling OP-11): bank 2's
    four banks, entered as its test leaves with each of the 256 masks (op-ram-mask: that it
    does), then with its other lines. The line on the serial console; the page's list, the line's fragment while the
    row above is drawn, the rest while its own is; its colour; its words on both passes with
    S $80 | r; then the next row. On one machine and the other by turns."""
    miss = []
    word = {w: n for w, n in mkrows.table()['wordno'].items()}
    for mi, (m, os) in enumerate((('XL/XE', (0xC0, 0x8D, 1)), ('400/800', (0xE7, 0x8D, 1)))):
        r, banks, lab = op_b2(os=os)
        own = banks[0]
        want, top = op_want(m)['B2'], 32 + 8 * OPROWS['B2']      # (its line's first scan line)
        for sym, (line, ws) in want.items():
            mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
            if mask is not None and mask % 2 != mi:
                continue
            bank, i = op_index('B2', sym, lab[own])
            r.run(bank, RA_LINE, i)
            num = mkrows.row('B2')['results'][sym][0]
            img, bad = r.img[bank], []
            if bytes(r.sent) != line.ljust(40).encode() + b'\r\n':
                bad.append(f'sent {bytes(r.sent)}')
            dl = [(a[0], a[2] | b[2] << 8) for a, b in zip(r.writes, r.writes[1:]) if (a[1], b[1]) == (0xD402, 0xD403)]
            x = 'X' if m == 'XL/XE' else '8'
            frag = img[dl[1][1] - 0xA000:][:4] if len(dl) == 3 else b'\0' * 4
            text = ''.join(chr(c + 32) for c in img[(frag[1] | frag[2] << 8) - 0xA000:][:40]).rstrip()
            if (len(dl) != 3 or dl[0][0] < 248 or dl[0][1] != lab[bank]['DL' + x] or not top - 7 <= dl[1][0] < top
                    or not top < dl[2][0] < top + 8 or dl[2][1] != lab[bank]['DR' + x] or frag[0] != 0x42 or text != line):
                bad.append(f'lists {dl}, {text!r}')
            col = [v for ln, a, v in r.writes if a == 0xD018 and top <= ln < top + 8]
            if col != [op_colour(num)]:
                bad.append(f'colours {col}')
            say = [(word[w], 4 << 4 | spk << 3 | n, 0x80 | num) for spk in (0, 1) for n, w in enumerate(ws)]
            if r.said != say or r.end != (own + 1, 0):
                bad.append(f'said {r.said}, on to {r.end}')
            miss += [f'{m} {sym}: {b}' for b in bad]
    return miss[:8]


OPMACHAT = (0xFFFB, 0xE6E7, 0xE6E8)     # what MACH reads
# Two 16K dumps whose $D800-$FFFF is a 400/800 set's, byte for byte (537B7D48 rev B's, FEFAF2C8
# rev A PAL's): nothing there tells their machine.
OPMACHNOT = ('537B7D48', 'FEFAF2C8')


def op_mach(screens, events, out):
    """Every OS dump there is, in roms.txt or not, by row.asm's own code (MACH): the page it
    picks is its machine's (a 16K dump an XL/XE's); a row on one machine's page alone (OD8,
    XOS) is passed over on the other's. But OPMACHNOT's."""
    miss, n, rowb = [], 0, ridsyms()['ROWB']
    for at in sorted(carttest.ROMS.glob('*.rom')):
        rom = at.read_bytes()
        if len(rom) not in (0x2800, 0x4000):
            continue
        f = [0, 0, 'xl' if len(rom) == 0x4000 and at.stem[-8:] not in OPMACHNOT else '800', at.stem]
        os, n = [rom[a - 0x10000] for a in OPMACHAT], n + 1
        r, _, lab = op_b2(os=os)
        r.run(rowb + 4, RA_LINE, 0, until=lambda r: any(a == 0xD402 for _, a, _ in r.writes))
        lo = next((v for _, a, v in r.writes if a == 0xD402), None)
        if lo != lab[rowb + 4]['DL8' if f[2] == '800' else 'DLX'] & 255:
            miss.append(f'{f[3]}: not the {f[2]} page')
        for row, on in ((6, '800'), (9, 'xl')):
            r = RowRun({b: (BUILD / f'dead{b}.bin').read_bytes() for b in (rowb + row, ridsyms()['XOSBK'])}, ridsyms(), {}, os)
            r.end = None
            r.run(rowb + row, 0, 0, until=lambda r: r.sent)
            if (r.end == (rowb + row + 1, 0)) != (f[2] != on) or bool(r.sent) != (f[2] == on):
                miss.append(f'{f[3]}: row {row} {"passed over" if f[2] == on else "not passed over"}')
    return miss[:12] + ([] if n >= 106 else [f'{n} OSes'])


def op_os(crc, screens, events, out):
    """The OS rows' banks, py65 (RowRun), over the OS dump crc: a listed chip by its
    name, any other UNKNOWN; and the seconds a row's test takes."""
    rom, miss, rowb, first = next(r.data for r in roms() if r.crc32 == int(crc, 16)), [], ridsyms()['ROWB'], []
    m, good, base = ('XL/XE', 'xl', 0xC000) if len(rom) == 0x4000 else ('400/800', '800', 0xD800)
    for n, row in enumerate(OPROWS):
        if row not in OPOS or row not in OPGOOD[good]:
            continue
        r = RowRun({b: (BUILD / f'dead{b}.bin').read_bytes() for b in (rowb + n, ridsyms()['XOSBK'])}, ridsyms(), {},
                   [rom[a - base] for a in OPMACHAT], lambda a: rom[a - base] if a >= base else 0xFF)
        first.clear()
        r.run(rowb + n, 0, 0, until=lambda r: r.sent and first.append(r.mpu.processorCycles) or 10 in r.sent)
        at, chips = os_rows()[row]
        own = rom[:0x1000] + rom[0x1800:] if row == 'XOS' else rom[at - base:][:len(chips[0][1])]
        k = next((f'K{k}' for k, (_, d) in enumerate(chips) if d == own), 'UNKNOWN')
        got, want = bytes(r.sent).decode('latin-1').strip(), op_want(m)[row][k][0]
        miss += [f'{row}: {got!r}, not {want!r}'] * (got != want)
        print(f"{got}: {(first or [0])[0] / 1789772:.2f} s")
    return miss


def op_os_unsteady(screens, events, out):
    """An OS chip with every bit wrong in 1 read of 100 is there: UNSTABLE; a bus that varies
    all the time, nobody there."""
    miss, rnd = [], random.Random(5)
    rom = Path(carttest.sysrom('0E86D61D')).read_bytes()
    for name, read, want in (
            ('1 in 100', lambda a: rom[a - 0xD800] ^ sum((rnd.random() < .01) << b for b in range(8)), 'BAD: UNSTABLE'),
            ('noise', lambda a: rnd.randrange(256), 'BAD: NOT THERE')):
        for sym in ('OD8', 'OE0', 'OF0'):
            b = ridsyms()['ROWB'] + list(OPROWS).index(sym)
            r = RowRun({b: (BUILD / f'dead{b}.bin').read_bytes()}, ridsyms(), {},
                       [rom[a - 0xD800] for a in OPMACHAT], lambda a: read(a) if a >= 0xD800 else 0xFF)
            r.run(b, 0, 0, until=lambda r: 10 in r.sent)
            got = bytes(r.sent).decode('latin-1')[11:].strip()
            miss += [f'{sym}, {name}: {got!r}, not {want!r}'] * (got != want)
    return miss


roms = functools.cache(mkromid.load)


@functools.cache
def os_rows():
    """mkromid.py's: {an OS row: (its first page, [(name, the chip's bytes)])}."""
    return mkromid.os_rows(roms())


def op_pia_there(screens, events, out):
    """The PIA's row in the cartridge: one that answers wrongly is REGISTERS, a few unsteady
    reads too; NOT THERE only an empty bus: varying, $FF, $D3."""
    miss, bank = [], ridsyms()['ROWB']
    rnd = random.Random(3)
    unsteady = lambda pairs: (lambda k: 0x3C ^ (k // 2 % 17 in pairs and k & 1))        # noqa: E731
    for name, read, want in (
            ('one pair of 17 unsteady', unsteady({0}), 'BAD: REGISTERS'),
            ('five', unsteady({0, 3, 6, 9, 12}), 'BAD: REGISTERS'),
            ('$00', lambda k: 0, 'BAD: REGISTERS'), ('$FF', lambda k: 0xFF, 'BAD: NOT THERE'),
            ('$D3', lambda k: 0xD3, 'BAD: NOT THERE'), ('noise', lambda k: rnd.randrange(256), 'BAD: NOT THERE')):
        count = iter(range(10 ** 6))
        r = RowRun({bank: (BUILD / f'dead{bank}.bin').read_bytes()}, ridsyms(), {},
                   read=lambda a: read(next(count)) if a == PBCTL else 0)
        r.run(bank, 0, 0, until=lambda r: 10 in r.sent)
        got = bytes(r.sent).decode('latin-1')[11:].strip()
        miss += [f'{name}: {got!r}, not {want!r}'] * (got != want)
    return miss


# The fault's code (code.asm; the one-page plan's Task 7): a row's [codes] row in signals.txt and its own parameters.
OPCODE = {'PIA': ('26', {}), 'POKEY': ('27', {}), 'ANTIC': ('28', {}), 'GTIA': ('29', {}), 'OD8': ('25', {'p': 2}),
          'OE0': ('25', {'p': 3}), 'OF0': ('25', {'p': 4}), 'XOS': ('25', {'p': 1}), 'SELF': ('25', {'p': 1}),
          'MMU': ('32', {})}       # (no number of its own: the fail tune alone)
OPBANK = {'ZP': 1, 'STACK': 1, 'B1': 1, 'B2': 2, 'B3': 3}
PACE = 105 / 114        # the plain simulator's seconds for one of the code's: its CPU has a line's 114 cycles, the
                        # code counts the 105 ANTIC's refresh leaves (--cycles, with ANTIC: 1)


def op_code(sym, r):
    """Row sym's code with the result r, as signals.txt has it: (POKEY's notes, the speaker's), each [(Hz, s, the
    quiet after it s)]. A RAM row's: its bank, and its lowest bad bit; neither all bits nor none are one."""
    if sym in OPBANK:
        bits = r if isinstance(r, int) and 0 < r < 255 else 0
        code, par = ('20', {'n': OPBANK[sym], 'd': (bits & -bits).bit_length() - 1}) if bits else ('21', {'n': OPBANK[sym]})
    else:
        code, par = OPCODE[sym]
    return sig_notes(code, 'dead', **par), sig_speaker(code, 'dead', **par)


def op_first(m, res):
    """The row whose code a round with a store plays: the verdict's (the first bad one; bank 1 for its page zero or stack)."""
    bad = mkrows.judge(m, res)[0]
    return next(r['sym'] for r in mkrows.shown(m, 'DEAD') if r['name'] == bad[0]) if bad else None


def op_plays(events, out, t0, t1):
    """The code's plays that start from line t0 to t1: [(its first line, its last, the notes it went to the code's bank
    for)], a play from the entry with the place 0 (Y isn't logged: the first after another bank than the page's) to PA_CODE
    or bank 1's row."""
    syms, sw, plays = ridsyms(), op_switches(events, out), []
    page = range(syms['PAGEBK'], syms['TONEBK'])
    for k, (ln, b, a) in enumerate(sw):
        if b != syms['TONEBK'] or not t0 <= ln < t1:
            continue
        if not plays or plays[-1][1] is not None or sw[k - 1][2] != PA_NOTE:     # (a new play: not back from a look)
            if plays and plays[-1][1] is None:
                plays[-1][1] = ln                   # (cut short: a key)
            plays.append([ln, None, 0])
        nxt = sw[k + 1] if k + 1 < len(sw) else (None, None, None)
        plays[-1][2] += 1
        if nxt[1] is None or not (nxt[1] in page and nxt[2] == PA_NOTE or nxt[1] == syms['TONEBK']):
            plays[-1][1] = nxt[0] or ln
            plays[-1][2] -= 1                       # (the last entry found the string's end)
    return [tuple(p) for p in plays]


def op_code_is(sym, r, t0, t1, pace, mute, nogtia, events):
    """The notes between lines t0 and t1 are row sym's code, once: on POKEY's voice 1 each note's pitch within 1%, on
    the speaker within 2.5% (its half periods are counted), each one's length and the quiet after it within 3% or 12 ms
    of signals.txt's, in the simulator's seconds (pace); both at once, each beep's start within 2 ms of its note's; the
    border the flash through each beep and the fault's red in each quiet. With POKEY out the speaker's alone, with GTIA
    out POKEY's, and no colour."""
    import sim
    miss, t0 = [], t0 - 2            # (a note that starts on the line of its bank's entry)
    for what, want, got, tol, skip in (
            ('POKEY', op_code(sym, r)[0], [(t, hz, n) for t, hz, n in carttest.voice1_notes(events) if t0 <= t * LPS < t1], 0.01, mute),
            ('the speaker', op_code(sym, r)[1], [(t / 1000, hz, n / 1000) for t, n, hz in sim.speaker(carttest.spkevents(events))
                                                 if t0 <= t * LPS / 1000 < t1], 0.025, nogtia)):
        if skip:
            continue
        near = lambda g, w: g is not None and abs(g - w * pace) <= max(0.03 * w, 0.012)
        ok = len(got) == len(want) and all(abs(hz / (wh / (pace if tol > 0.01 else 1)) - 1) <= tol and near(n, wn)
                                            for (_, hz, n), (wh, wn, _) in zip(got, want))
        ok = ok and all(near(b[0] - a[0] - a[2], w[2]) for a, b, w in zip(got, got[1:], want))
        if not ok:
            miss.append(f"{sym}'s code on {what}: {[(round(hz), n and round(n / pace, 2)) for _, hz, n in got]} and the quiet "
                        f"{[round((b[0] - a[0] - a[2]) / pace, 2) for a, b in zip(got, got[1:]) if a[2]]}, not {want}")
    if not nogtia and not miss:         # the border: the flash all through each beep, the fault's red in each quiet
        got = [(t / 1000, n / 1000) for t, n, hz in sim.speaker(carttest.spkevents(events)) if t0 <= t * LPS / 1000 < t1]
        at = lambda t: next((v for ln, r, v in reversed(events) if r == 0xD01A and ln <= t * LPS), None)
        red = int(mkrows.table()['colours']['BAD'][1:], 16)
        wrong = [(round(t, 2), f'${at(x) or 0:02X}') for (t, n), nxt in zip(got, got[1:] + [(t1 / LPS, 0)])
                 for x, w in ((t + n / 4, FLASH), (t + 3 * n / 4, FLASH), ((t + n + nxt[0]) / 2, red)) if at(x) != w]
        miss += [f"{sym}'s code: the border at {wrong[:4]}: not the flash (${FLASH:02X}) in a beep and red in the quiet"] * bool(wrong)
    if not mute and not nogtia and not miss:
        p = [t for t, hz, n in carttest.voice1_notes(events) if t0 <= t * LPS < t1]
        k = [t / 1000 for t, n, hz in sim.speaker(carttest.spkevents(events)) if t0 <= t * LPS / 1000 < t1]
        miss += [f"{sym}'s code: POKEY and the speaker apart"] * any(abs(a - b) > 0.002 for a, b in zip(p, k))
    return miss


def op_nofont(screens, events, out):
    """No character shown is another font's than the suite's, but the dead test's own down arrow (store.asm's DFONT, $3C)."""
    return [ln for ln in re.findall(r'^font: .*', out, re.M) if not ln.startswith('font: $3C')][:2]


def op_rows(m, res, cut={}, fl=262, after=0, blind=False, pace=PACE):
    """('fn', ...): the round's row banks (row.asm) with no store: every row of res {SYM:
    its result}, in the page's order, each shown, sent and said as mkrows has it; cut
    {SYM: the words said before a key ends the row's}; fl a frame's lines; after: the
    round that starts after that many seconds, not the first; blind: no ANTIC at all."""
    return ('fn', 16 + 7 * len(res) + 96 * bool(after),      # (the second round with no RAM: from 98 s)
            functools.partial(_op_rows, m, res, cut, fl, after, blind, pace))


def _op_rows(m, res, cut, fl, after, blind, pace, screens, events, out):
    """Each row, from the switch into its bank to the next row's: the page with its one
    line, whole, in every look of its 3 s, its colour and the verdict's (with ANTIC bad words
    alone, but ANTIC's own row, shown with no colours); its phrase on POKEY (AUDC1's levels,
    the speaker still; none is asked for with POKEY out), then on the speaker (CONSOL bit 3, POKEY's
    level 0): the output is judged, not taken for granted; its line on the serial console,
    once (none with POKEY out); the border the one working colour while it is tested, then a fault's (no bank is good). With GTIA out no colours and no speaker: both are GTIA's.
    BANK 1's row: between its look and its words the round's code, bank 1's by its own result, once (op_code_is), the border its flash
    with the beeps; in no other row a note."""
    syms = ridsyms()
    if 'ROWB' not in syms:
        return ['no row banks']
    sw = [(ln, b, a) for (_, b, a), (ln, _, _) in
          zip(carloga(out), [e for e in events if e[1] == 0xD500 and e[2] != 0x80])]
    word = {n: w for w, n in mkrows.table()['wordno'].items()}
    colour = {k: int(v[1:], 16) for k, v in mkrows.table()['colours'].items()}
    dark, mute, miss = res.get('ANTIC', 'OK') != 'OK', res.get('POKEY') == 'GONE', []
    nogtia = res.get('GTIA') == 'GONE'
    sent = re.findall(r'^serial: (.*?) *$', out, re.M)
    last = -1
    for sym in res:
        bank = syms['ROWB'] + [r['sym'] for r in mkrows.table()['rows']].index(sym)
        i = next((k for k, (ln, b, _) in enumerate(sw) if b == bank and ln >= max(after * LPS, last)), None)
        if i is None:
            miss.append(f'{sym}: its bank {bank} never in, or before the row above it')
            continue
        last, own = sw[i][0], {bank, syms['XOSBK'], *range(syms['WORDB'], syms['WORDB'] + syms['WORDN'])}
        shown = last
        if sym in OPRAM:                # (its test's bank, then its line's: the look starts there)
            own |= {*range(syms['RAMBK'], syms['WORDB'])}
            shown = next((ln for ln, b, a in sw[i + 1:] if a == RA_LINE and not syms['RAMBK'] <= b < syms['ROWX']), last)
        j = next((k for k in range(i, len(sw)) if sw[k][1] not in own), len(sw) - 1)
        said = []
        for k in range(i, j):
            if sw[k][1] == bank and sw[k + 1][1] == syms['WORDB']:   # (a word starts: which output it writes)
                l1, _, a1 = sw[k + 1]
                back = next((ln for ln, b, _ in sw[k + 2:] if b == bank), sw[-1][0])
                on = [(r, v) for ln, r, v in events if l1 <= ln <= back]
                said.append((word.get(a1), 'P' * any(r == AUDC1 and v & 15 for r, v in on)
                             + 'S' * any(r == CONSOL and v & 8 for r, v in on), l1))
        ws = mkrows.words(m, {sym: res[sym]})[0]
        if [(w, p) for w, p, _ in said] != [(w, p) for p in ['P'] * (not mute) + ['' if nogtia else 'S'] for w in ws][:cut.get(sym)]:
            miss.append(f'{sym}: said {[(w, p) for w, p, _ in said]}, not {ws} on each output')
        if not said:
            continue
        border = [v for ln, r, v in events if r == 0xD01A and ln < said[0][2]]
        border = border[-1 - sum(r == 0xD01A and last <= ln < said[0][2] for ln, r, _ in events):] if sym == 'PIA' else [
            v for ln, r, v in events if r == 0xD01A and last <= ln < said[0][2]]        # (the round's own, before the first row)
        plays = op_plays(events, out, last, sw[j][0])
        if not nogtia and (border[:1] != [colour['WORK']] or set(border) - {colour['BAD'], colour['WORK']} - ({FLASH} if plays else set())):
            miss.append(f'{sym}: the border {border[:6]}')
        if len(plays) != (sym == 'B1') or plays and plays[0][1] > said[0][2]:
            miss.append(f"{sym}: the code {[(round(a / LPS, 2), round(b / LPS, 2)) for a, b, _ in plays]}, its words from {said[0][2] / LPS:.2f} s")
        elif plays:
            miss += op_code_is(sym, res[sym], *plays[0][:2], pace, mute, nogtia, events)
        said0 = plays[0][0] if plays else said[0][2]        # (the look's end)
        look, want = (said0 - shown) / LPS, mkrows.page(m, {sym: res[sym]})
        flat = dark and sym == 'ANTIC'      # (its own list: no colours, its 3 s counted by the CPU)
        dim = dark and (blind or not flat)
        more = 0.4 * (sym == 'XOS')         # (its 14K, read four times and more: 0.46 s, 0.62 s to its words in the dark)
        if not (2 <= look <= 4 if flat else 0 <= look < 0.5 + more if dark else 2.9 <= look <= 3.9 + more):
            miss.append(f'{sym}: {look:.2f} s before its words')
        t0, t1 = shown / LPS + 0.45 + more / 2, said0 / LPS - 0.05     # (the test itself, dark)
        seen = [[r[3:].replace('\\', 'v') for r in sc.splitlines()[1:] if not r.startswith('font: $3C')] for t, sc in sorted(screens.items())     # (v: DFONT's down arrow)
                if (last / LPS if dim else t0) <= t <= (sw[j][0] / LPS if dim else t1)]
        if not seen or any(p != ([''] if dim else want) and not (dim and len(p) == 1) for p in seen):
            bad = next((p for p in seen if p != want), [])
            miss.append(f'{sym}: {len(seen)} looks; ' + ('a picture' if dim else str(
                [(n, g, w) for n, (g, w) in enumerate(zip(bad, want)) if g != w] or f'{len(bad)} rows')))
        line, text = OPROWS[sym], want[OPROWS[sym]]
        if not dim and not nogtia:      # COLPF2 in the middle of each row, a frame in mid-look
            f0 = int((shown + said0) / 2 // fl * fl)
            cols = [next((v for ln, r, v in reversed(events) if r == 0xD018 and ln < f0 + 36 + 8 * n), 0)
                    for n in range(24)]
            kind = mkrows.kinds(m, {sym: res[sym]})[line]
            wc = [colour['TEXT' if flat else {0: 'BAD', line: kind}.get(n, 'TEXT')] for n in range(24)]
            miss += [f'{sym}: the colours {cols}, not {wc}'] * (cols != wc)
    if not miss and not cut and sw[j][1] != DEADBK:
        miss.append(f'after the last row bank {sw[j][1]}, not the next round')
    lines = [mkrows.page(m, {sym: r})[OPROWS[sym]] for sym, r in res.items()]
    starts = [sent[k:k + len(lines)] for k in (range(len(sent)) if after else (0,))]
    if (set(sent) & set(lines)) if mute else lines not in starts:
        miss.append(f'on the console {sent[:len(lines)]}')
    return miss + [f'on the console: {f!r}' for f in re.findall(r'^serial: (?:OVERRUN|BADCLOCK|COMMAND LOW).*', out, re.M)]


RA_LINE, RA_WORD = 1, 3     # row.asm's, speak.asm's
PA_NEW, PA_END, PA_OVER, PA_NOTE, PA_CODE = 0, 1, 3, 4, 5        # store.asm's
FLASH = 0x38                # a beep's flash (signals.txt's redflash: static_signals has the file's)


def op_store(res):
    """The bank the results are kept in: the first that passes (page zero and the stack are in bank 1; half a
    bank 2 is none), or None."""
    ok = [mkrows.row(k)['results'][str(res[k])][0] < mkrows.NONE for k in OPRAM]
    return next((n for n, good in enumerate((all(ok[:3]), ok[3] and res['B2'] != '8K', ok[4])) if good), None)


def op_page(m, res, fl=262, after=0, blind=False, secs=(16, 105), low=11.5, pace=PACE):
    """('fn', ...): a whole round of machine m with the results res: with a store the page's (_op_page), with none
    each row's own (op_rows). fl: a frame's lines; after: the round that starts after that many seconds; blind:
    no ANTIC at all; secs: the most a good and a bad round may take; low: the least a good one may (the plain
    simulator has no DMA, so its tests are 2.4 s too quick; --cycles has it: op-*-good-cycles)."""
    if op_store(res) is None:
        return op_rows(m, res, fl=fl, after=after, blind=blind, pace=pace)
    good = mkrows.words(m, res) == [dict(mkrows.table()['verdicts'])['GOOD']]
    return ('fn', after + secs[not good], functools.partial(_op_page, m, res, fl, after, blind, low, pace))


def op_switches(events, out):
    """[(line, bank, A)]: the cartridge's bank switches (XBANK)."""
    return [(ln, b, a) for (_, b, a), (ln, _, _) in zip(carloga(out), [e for e in events if e[1] == 0xD500 and e[2] != 0x80])]


def op_said(sw, events):
    """[(word, the outputs that had it: P POKEY, S the speaker, its first line, its last)]: the row
    words of op_switches' sw, each that is over."""
    syms, word = ridsyms(), {n: w for w, n in mkrows.table()['wordno'].items()}
    said, n = [], range(syms['WORDB'], syms['WORDB'] + syms['WORDN'])
    for k, (at, b, a) in enumerate(sw):
        if b == n[0] and a and sw[k - 1][1] not in n:
            back = next((ln for ln, b, a in sw[k + 1:] if a == RA_WORD and b not in n), None)
            on = [(r, v) for ln, r, v in events if at <= ln <= back] if back else []
            said += [(word.get(a), 'P' * any(r == AUDC1 and v & 15 for r, v in on)
                      + 'S' * any(r == CONSOL and v & 8 for r, v in on), at, back)] * bool(back)
    return said


def _op_page(m, res, fl, after, blind, low, pace, screens, events, out):
    """The round with a store: the page up while the rows are tested, each line in its own place once it is
    known, the border the one working colour; then the verdict, every line's colour and the border's, at once; the page as
    it was at every look until the round is over; the round's phrases in the page's order, once on POKEY (none with it
    out), then on the speaker, as the outputs have them; the page once on the serial console; no red, or near
    it, with no fault. A good round 15 s, and no note in it. With ANTIC bad no colours but the border's. A fault: its code,
    the verdict's row's, once, after the page's first look and before the first word (op_code_is), the border its
    flash with the beeps; row 23 only then, and not while the tests run."""
    syms, t = ridsyms(), mkrows.table()
    colour = {k: int(v[1:], 16) for k, v in t['colours'].items()}
    sw = op_switches(events, out)
    bank, bad = syms['PAGEBK'] + op_store(res), bool(mkrows.judge(m, res)[0])
    good = mkrows.words(m, res) == [dict(t['verdicts'])['GOOD']]
    kind1 = 'BAD' if bad else 'OK'
    new = next((k for k, (ln, b, a) in enumerate(sw) if ln >= after * LPS and syms['PAGEBK'] <= b < syms['TONEBK'] and a == PA_NEW), None)
    end = next((k for k in range(new or 0, len(sw)) if sw[k][1] == bank and sw[k][2] == PA_END), None)
    if new is None or end is None or sw[new][1] != bank:
        return [f'the page of store {bank - syms["PAGEBK"]}: in bank {new and sw[new][1]}, judged {end is not None}']
    over = next((k for k in range(end, len(sw)) if sw[k][1] == deadbk()), None)
    start = next((ln for ln, b, _ in reversed(sw[:new]) if b == deadbk()), 0)      # (0: the cold start)
    miss, stop = [] if over else ['the round never ended'], sw[over][0] if over else sw[-1][0]
    want, dark = mkrows.page(m, res), res['ANTIC'] != 'OK'
    mute, nogtia = res['POKEY'] == 'GONE', res['GTIA'] == 'GONE'
    said = [w for w in op_said(sw, events) if sw[end][0] <= w[2] < stop]
    says = [(w, p) for ws in mkrows.words(m, res) for p in ['P'] * (not mute) + ['' if nogtia else 'S'] for w in ws]
    got = [x[:2] for x in said]
    if got != says:
        n = next((i for i, (g, w) in enumerate(zip(got, says)) if g != w), min(len(got), len(says)))
        miss.append(f'said {len(got)} words, not {len(says)}; from {n}: {got[n:n + 6]}, not {says[n:n + 6]}')
    if over and good and not low <= (stop - start) / LPS <= 15.5:
        miss.append(f'the round: {(stop - start) / LPS:.1f} s')
    first = said[0][2] if said else stop
    plays, sym = op_plays(events, out, sw[new][0], stop), op_first(m, res)
    if len(plays) != (sym is not None) or plays and plays[0][1] > first:
        miss.append(f"the code {[(round(a / LPS, 2), round(b / LPS, 2)) for a, b, _ in plays]}, the words from {first / LPS:.2f} s")
    elif plays:
        miss += op_code_is(sym, res[sym], *plays[0][:2], pace, mute, nogtia, events)
        miss += [f'{(plays[0][0] - sw[end][0]) / LPS:.2f} s from the verdict to the code'] * (not 3 <= (plays[0][0] - sw[end][0]) / LPS <= 4.3)
    first = plays[0][0] if plays else first             # (the first look's end)
    page = [(s, [r[3:].replace('\\', 'v') for r in sc.splitlines()[1:] if not r.startswith('font: $3C')]) for s, sc in sorted(screens.items()) if sw[new][0] / LPS + 0.1 <= s < stop / LPS - 0.05]
    page = [(s, p) for s, p in page if len(p) > 1]
    go = mkrows.keys(m, 'DEAD', ['GO'])[1]
    if blind:
        miss += [f'{len(page)} pictures with no ANTIC'] * bool(page)
    else:
        tests = [p for s, p in page if s < sw[end][0] / LPS]
        looks = [(s, p) for s, p in page if s > sw[end][0] / LPS + 1.2]
        for p, q in zip(tests, tests[1:] + [p for _, p in looks[:1]]):     # (and the next look: it has the XL/XE's OS line
            miss += [f'at the tests, line {n}: {g!r}' for n, (g, w) in enumerate(zip(p, want))      # whole, that this one met between its OK and its name, 0.2 ms)
                     if not (g == 'OS         OK' and w.startswith(g) and q[n:n + 1] == [w]) and g != (t['lines']['TESTING'] if n == 0 else go if n == 22 else '' if n == 23 else w) and g not in mkrows.states(m, res, n)
                     and g not in (w.replace('BAD: UNSTABLE', 'OK'), w.replace('UNSTBL', 'OK'))      # (the page's own find)
                     and not (res.get('B2') == 'CANT2' and g.startswith(mkrows.put('', mkrows.row('B2'), 'BAD:')))][:2]     # (... its row's, till the MMU's is known)
        miss += [f'at {s:.1f} s: {[(n, g, w) for n, (g, w) in enumerate(zip(p, want)) if g != w] or len(p)}' for s, p in looks if p != want][:3]
        miss += [f'{len(tests)} looks at the tests, {len(looks)} at the page'] * (not tests or len(looks) < 3)
    if not nogtia:
        f0 = int((sw[end][0] + first) / 2 // fl * fl)
        cols = [next((v for ln, r, v in reversed(events) if r == 0xD018 and ln < f0 + 36 + 8 * n), 0) for n in range(24)]
        kind = mkrows.kinds(m, res)
        wc = [colour['TEXT' if dark else kind1 if n == 0 else kind.get(n, 'TEXT')] for n in range(24)]
        miss += [f'the colours {cols}, not {wc}'] * (cols != wc)
        for a, b, v in ((start, sw[end][0], colour['WORK']), (sw[end][0] + 1, stop, colour[kind1])):
            on = {v for ln, r, v in events if r == 0xD01A and a < ln < b}
            miss += [f'the border {sorted(on)}, not {v}'] * (bool(on - {v, 0} if v == colour['WORK'] else on - {v} - ({FLASH} if plays else set())))
        red = {(r, v) for ln, r, v in events if r in range(0xD012, 0xD01B) and 2 <= v >> 4 <= 5 and v & 15 and ln < stop}
        miss += [f'red, or near it: {sorted(red)[:4]}'] * (bool(red) and not bad)
    sent, lines0 = re.findall(r'^serial: (.*?) *$', out, re.M), [w for w in want[:11] + want[22:23] if w]       # (rows 0 to 10 and the keys' first)
    miss += [f'on the console {sent[:14]}'] * (not after and (bool(sent) if mute else sent[:len(lines0)] != lines0))
    miss += [f'on the console: {f!r}' for f in re.findall(r'^serial: (?:OVERRUN|BADCLOCK|COMMAND LOW).*', out, re.M)]
    return miss + ([f'(the round {(stop - start) / LPS:.1f} s, its tests {(sw[end][0] - start) / LPS:.1f})'] if miss else [])
OPMACH = (('', []), ('-xl', XL3), ('-pal', ['--pal']))
CHECKS.update({f'op-word-{k}{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'] + a, [op_word_len(*w)])
               for k, a, w in (('noantic', ['--noantic'], (0.85, 1.05)), ('antic', [], (1, 1))) for x, m in OPMACH})
OPM = {'800': ('400/800', ['--osrom', '@0E86D61D'] + carttest.BUS800 + NOPICK), 'xl': ('XL/XE', XL3 + NOPICK)}     # (no key but the check's)
# Each machine's rows with a test, in the page's order, all good (its OS --osrom's, XL3's).
OPGOOD = {'800': {'PIA': 'OK', **dict.fromkeys(OPRAM, 'OK'), 'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2', 'ANTIC': 'OK', 'GTIA': 'OK', 'POKEY': 'OK'},
          'xl': {'PIA': 'OK', **dict.fromkeys(OPRAM, 'OK'), 'XOS': 'K2', 'SELF': 'OK', 'MMU': 'OK', 'ANTIC': 'OK', 'GTIA': 'OK', 'POKEY': 'OK'}}


def op_res(k, r, opt=()):
    """Machine k's rows, good but for r's, with the simulator's opt (no RAM; an XL/XE's PIA bad:
    no self-test and no MMU test, and bank 2 can't be told where it isn't OK; its store not bank 1's:
    no RAM proved for the MMU's test to run in)."""
    res = OPGOOD[k] | (dict.fromkeys(OPRAM, 'NORAM') if '--ram' in opt else {}) | r
    if k == 'xl' and res['PIA'] != 'OK':
        res |= {'SELF': 'CANT', 'MMU': 'CANT'} | ({'B2': 'CANT'} if res['B2'] != 'OK' else {})
    elif k == 'xl' and op_store(res) != 0 and res['MMU'] == 'OK':
        res |= {'MMU': 'CANT2'}
    return res


# A part's checks: the round's rows with its fault, and the simulator's. (ANTIC bad: words
# alone, every row's. The PAL flag against the frame: a PAL machine whose VCOUNT stops at 130.)
OPNORAM = ['--ram', '0']
OPA10 = [x for n in range(0xC4, 0x100, 8) if n != 0xD4 for x in ('--romstuck', f'{n:X}00-{n + 4:X}00:7:0')]
OPLINE = {'pia': [('', {'PIA': 'GONE'}, ['--nopia']), ('-regs', {'PIA': 'REGS'}, ['--piadead']),
                  ('-select', {'PIA': 'SELECT'}, ['--piaa0', '0']), ('-select-a0h', {'PIA': 'SELECT'}, ['--piaa0', '1']),
                  ('-select-a1', {'PIA': 'SELECT'}, ['--piaa1', '0']), ('-select-a1h', {'PIA': 'SELECT'}, ['--piaa1', '1'])],
          'antic': [('', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--vcountstuck', '60']),
                    ('-top', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--vcounttop', '128']),
                    ('-bit', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--vcountbit', '3=0']),      # (it still tops at 130: op-vcount-bits)
                    ('-out', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--noantic'], {'blind': True})],
          'gtia': [('', {'GTIA': 'COLL'}, ['--gtiadead']), ('-gone', {'GTIA': 'GONE'}, ['--nogtia']),
                   ('-pal', {'GTIA': 'PAL'}, ['--palflag'])],
          'pokey': [('', {'POKEY': 'P08'}, ['--pokeyt4dead']), ('-gone', {'POKEY': 'GONE'}, ['--nopokey']),
                    ('-noram', {'POKEY': 'P03'}, ['--pokeydead'] + OPNORAM),
                    ('-three', {'POKEY': 'P11'}, ['--pokeydead', '--pokeyt4dead'] + OPNORAM)],
          'good': [('', {}, []), ('-pal', {}, ['--pal'], {'fl': 312}), ('-noram', {}, OPNORAM + SFONT)],
          # a select that lets go in the first round, in its last rows (the PIA asked by none): the second round's (from 78 s, 73.4 s)
          'late': [('', {'PIA': 'SELECT'}, ['--piaa1', '0', '--piaaat', '72'] + OPNORAM, {'after': 74}),
                   ('-h', {'PIA': 'SELECT'}, ['--piaa1', '1', '--piaaat', '72'] + OPNORAM, {'after': 74}),
                   # (... and while they run: in the RAM's, and in ANTIC's to POKEY's, after SELF-TEST's port B)
                   *((f'-rows{t}', {'PIA': 'SELECT'}, ['--piaa1', '0', '--piaaat', str(t)] + OPNORAM, {'after': t + 1})
                     for t in (25, 63, 68))]}
CHECKS.update({f'op-{k}-{part}-line{x}': ('diag-cart-8mbit.car', a + opt, [op_page(m, op_res(k, r, opt), **(kw[0] if kw else {}))])
               for k, (m, a) in OPM.items() for part, runs in OPLINE.items() for x, r, opt, *kw in runs})
# The MMU's line on the dead test (Mike, 2026-12-28: "MMU test should be part of deadtest but not cause it to halt"): the one
# test, common/mmu.asm, in its row, each of the simulator's faults (--pbstuck: a port B bit as the MMU sees it; --mmufight: a
# ROM that answers with the RAM beneath): its line red with the RAM test's texts, the fail tune alone for its code, its words,
# and the round goes on. The self-test in bank 2's place: BANK 2 is CAN'T TEST: MMU BAD, never the RAM's fault. Good on a
# 130XE, a 16K 600XL (no RAM beneath BASIC nor the OS: the high-byte rule), an XEGS (its game), an Incognito in its XL/XE map,
# with BASIC there. Atari's four banks (BANK SWITCH: Mike, 2026-12-28, the fault core's "Bank select stuck": "no error detected"):
# PB2 or PB3 stuck, two banks one, the window open with PB4 high, on a 130XE and every bigger board; none of it on a good one, a
# 64K machine, nor for a bank that is dead or not there (its own line's, the RAM test's). (No PIA: op-xl-pia-line*;
# no RAM, bank 1 bad: CAN'T TEST: BANK 1 BAD, op-xl-good-line-noram, op-store-2-xl, op-keys-*-b1bad: op_res.)
OPXE, OPXEGS = ['--xe', *XL3[1:]] + NOPICK, ['--xl', '--xegs', '--osrom', '@D50260D1'] + NOPICK
MMUBAD = dict.fromkeys(('B4', 'B58', 'XRAM'), 'CANT2')      # (the MMU's line BAD: what it switches is not tested)
XDEAD = lambda banks: [x for n in banks for b in range(1, 9) for x in ('--stuck', f'x{n}:{b}:0')]       # (130XE extra banks that keep nothing)
OPMMU = (('os-in', OPM['xl'][1], ['--pbstuck', '0:1'], {'MMU': 'OSIN'}), ('os-ram', OPM['xl'][1], ['--mmufight', 'os'], {'MMU': 'OSRAM'}),
         ('self-in', OPM['xl'][1], ['--pbstuck', '7:0'], {'MMU': 'SELFIN', 'B2': 'CANT2'}),
         ('self-ram', OPM['xl'][1], ['--mmufight', 'self'], {'MMU': 'SELFRAM', 'B2': 'CANT2'}),
         ('basic-in', OPM['xl'][1], ['--basic', '@BASIC', '--pbstuck', '1:0'], {'MMU': 'BASIN'}),
         ('basic-ram', OPM['xl'][1], ['--basic', '@BASIC', '--mmufight', 'basic'], {'MMU': 'BASRAM'}),
         ('game-in', OPXEGS, ['--pbstuck', '6:0'], {'XOS': 'K3', 'MMU': 'BASIN'}),
         ('good-basic', OPM['xl'][1], ['--basic', '@BASIC'], {}), ('good-xe', OPXE, [], {}), ('good-xegs', OPXEGS, [], {'XOS': 'K3'}),
         ('good-600xl', OPM['xl'][1], ['--basic', '@BASIC', '--ram', '0x4000'], {'B2': 'NONE', 'B3': 'NONE'}),
         ('good-incog', OPM['xl'][1], ['--incog', 'xl1088'], {'BOARD': 'INCOG'}),
         *((f'xe-{x}', OPXE, o, {'MMU': 'SWITCH'}) for x, o in (('pb2', ['--pbstuck', '2:1']), ('pb2-low', ['--pbstuck', '2:0']), ('pb3', ['--pbstuck', '3:1']),
                                                                ('pb23', ['--pbstuck', '2:1', '--pbstuck', '3:0']), ('pb4', ['--pbstuck', '4:0']), ('alias', ['--xealias']))),
         *((f'{x}-pb2', OPM['xl'][1], ['--xram', x, '--pbstuck', '2:1'], {'MMU': 'SWITCH'}) for x in ('rambo320', 'compy320', 'rambo576', 'compy576', 'meg1088')),
         ('incog-pb2', OPM['xl'][1], ['--incog', 'xl1088', '--pbstuck', '2:1'], {'MMU': 'SWITCH', 'BOARD': 'INCOG'}),
         *((f'good-{x}', OPM['xl'][1], ['--xram', x], {}) for x in ('rambo256', 'rambo320', 'compy320', 'rambo576', 'compy576', 'meg1088')),
         ('good-xl-pb2', OPM['xl'][1], ['--pbstuck', '2:1'], {}), ('good-xe-dead', OPXE, XDEAD(range(4)), {}), ('good-xe-onedead', OPXE, XDEAD([2]), {}),
         ('good-xe-gone', OPXE, ['--xgone', '2'], {}),
         # Newell's 4 MB: port B's bits are all the bank's, so the OS stays in and there is no self-test: no fault (v0.16.40: the MMU
         # BAD: OS STAYS IN, SELF-TEST BAD: NOT THERE), its bank select stuck still one; a card at an XL/XE's $CFFF: nothing changes
         ('good-newell', OPM['xl'][1], ['--xram', 'newell4128'], {'SELF': 'NONE'}), ('good-newell-sw', OPM['xl'][1], ['--xram', 'newell4128sw'], {}),
         ('newell-pb2', OPM['xl'][1], ['--xram', 'newell4128', '--pbstuck', '2:1'], {'SELF': 'NONE', 'MMU': 'SWITCH'}),
         ('good-xl-axlon', OPM['xl'][1], ['--axlon', 'core'], {}))
CHECKS.update({f'op-mmu-{x}': ('diag-cart-8mbit.car', m + opt, [op_page('XL/XE', OPGOOD['xl'] | r)]) for x, m, opt, r in OPMMU})


# ... and on the menu before the RAM test ran (the hand-over's DT_MMU): SPACE on the dead test's page, S as the RAM test's page
# comes up (skipped: BANK 4 has no result of its own), S again at test 1's and SPACE on its result, then the menu's lines 0 to 13 as the table has them: the MMU's line the dead
# test's, BANK 4 and the extra banks not tested for it where it is BAD.
def op_mmu_menu(res, screens, events, out, m='xl'):
    want = mkrows.page(OPM[m][0], OPGOOD[m] | res, 'MENU')
    looks = board_looks('MENU', screens)
    if not looks:
        return ['no menu']
    return [f'the menu, line {n}: {looks[-1][1][n]!r}, not {want[n]!r}' for n in range(14) if looks[-1][1][n] != want[n]]


CHECKS.update({f'op-mmu-menu-{x}': ('diag-cart-8mbit.car', (OPXE if x == 'pb2' else [*OPM[m][1]]) + opt + [
    '--on', '~=GO ON@1', 'KB:21:0.2', '--on', '~RAM TEST', 'KB:3E:0.4', '--on', '~TEST 1: ROM@0.3', 'KB:3E:0.4', '--on', '~=GO ON@1.5', 'KB:21:0.3',
    '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.1'], [('fn', 40, functools.partial(op_mmu_menu, r, m=m))])
               for x, m, opt, r in (('good', 'xl', [], {}), ('newell', 'xl', ['--xram', 'newell4128'], {'SELF': 'NONE'}), ('mosaic', '800', ['--axlon', 'mosaic'], {'B58': 'NONE'}),
                                    ('os-in', 'xl', ['--pbstuck', '0:1'], {'MMU': 'OSIN', **MMUBAD}),
                                    ('self-in', 'xl', ['--pbstuck', '7:0'], {'MMU': 'SELFIN', 'B2': 'CANT2', **MMUBAD}),
                                    ('pb2', 'xl', ['--pbstuck', '2:1'], {'MMU': 'SWITCH', **MMUBAD}),
                                    # an 800's expansion with a select bit stuck: the start's walk has it, no RAM test run
                                    ('axlon', '800', ['--axlon', 'core', '--axstuck', '2:1'], {'B58': 'NONE', 'XRAM': 'SWITCH'}),
                                    ('axlon-good', '800', ['--axlon', 'core'], {'B58': 'NONE'}),
                                    ('incog', '800', ['--incog', 'colleen-axlon', '--axstuck', '2:1'], {'B58': 'NONE', 'XRAM': 'SWITCH', 'BOARD': 'INCOG'}))})
for _k in OPM:                          # (with no store the font is the bank's: start.asm's CHBASE)
    CHECKS[f'op-{_k}-good-line-noram'][2].append(('fn', 1, op_nofont))
# (cycle by cycle, ANTIC's share of the time with it: the round as long as it really is)
CHECKS.update({f'op-{k}-good-cycles': ('diag-cart-8mbit.car', a + ['--cycles'], [op_page(m, op_res(k, {}), low=14.5)]) for k, (m, a) in
               {'800': ('400/800', ['--osrom', '@0E86D61D'] + NOPICK), 'xl': OPM['xl']}.items()})
# A fault that comes later: with the page up or a word playing, and in the tests: the round it comes in, or the next, has it. (The bad bit
# makes the page's own bytes wrong as well: its counts, its key notes.) And one that ends: a bank that was bad while the round looked for a
# store is UNSTABLE; the PIA gone after its own row leaves a round with nothing red but not all tested.
OPB = lambda r: {'ZP': r, 'STACK': r, 'B1': r}
OPLATE = {**{f'b1-d{b}{"lh"[v]}': ('800', OPB(1 << b), ['--stuck', f'0000-4000:{b + 1}:{v}'], t) for b, v, t in (
              (3, 1, 5.5), (0, 1, 5.5), (5, 1, 5.5), (0, 0, 7.0), (2, 0, 5.5), (6, 1, 9.0))},
          'cells': ('800', {'B1': 1}, ['--stuck', '0A30-0A3C:1:1'], 3.0), 'page': ('800', {'B1': 16}, ['--stuck', '0400-0C00:5:1'], 5.5),
          'b2': ('xl', {'B2': 8}, ['--stuck', '4000-8000:4:1'], 5.5), 'b3': ('800', {'B3': 8}, ['--stuck', '8000-A000:4:1'], 5.5),
          'pokey': ('800', {'POKEY': 'GONE'}, '--nopokeyat', 5.5), 'gtia': ('xl', {'GTIA': 'GONE'}, '--nogtiaat', 5.5),
          'pia': ('xl', {'PIA': 'GONE'}, '--nopiaat', 5.5), 'pia-tests': ('800', {'PIA': 'GONE'}, '--nopiaat', 3.0)}
CHECKS.update({f'op-late-{x}': ('diag-cart-8mbit.car', OPM[k][1] + (opt + ['--stuckat', str(t)] if opt[:1] == ['--stuck'] else [opt, str(t)]),
                               [op_page(OPM[k][0], op_res(k, r), after=t + 0.1)]) for x, (k, r, opt, t) in OPLATE.items()})
CHECKS.update({f'op-once-{x}-{k}': ('diag-cart-8mbit.car', OPM[k][1] + ['--stuck', where + ':4:1', '--stuckat', till], [op_page(OPM[k][0], op_res(k, r))])
               for k in OPM for x, where, till, r in (('b1', '0000-4000', '0:0.9', {'B1': 'UNSTABLE'}), ('b1-b2', '0000-8000', '0:1.3', {'B1': 'UNSTABLE', 'B2': 'UNSTABLE'}))})
CHECKS['op-once-pia'] = ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopiaat', '3.0'], [op_page('XL/XE', OPGOOD['xl'] | {'PIA': 'UNSTABLE', 'SELF': 'CANT', 'MMU': 'CANT'})])
# ANTIC good in its own row, not in GTIA's: from there on, or for that moment.
CHECKS.update({f'op-once-antic-{k}': ('diag-cart-8mbit.car', OPM[k][1] + ['--vcountstuck', '60', '--vcountat', t], [
    op_page(OPM[k][0], OPGOOD[k] | {'ANTIC': 'UNSTABLE', 'GTIA': 'CANT'})]) for k, t in (('800', '4.95'), ('xl', '5.14:5.41'))})       # (an XL/XE's 0.06 s later: the MMU's row is before ANTIC's, 5.043 to 5.106 s)
# A PIA that misreads once: no line blames it while its own is OK; a 130XE; and bank 3 the same RAM as bank 2.
CHECKS.update({f'op-pia-glitch-{x}': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--piaglitch', x], [op_page('XL/XE', OPGOOD['xl'] | r)])
               for x, r in (('0', {}), *((x, {'PIA': 'UNSTABLE', 'SELF': 'CANT'}) for x in ('1.0', '1.0:ctl')))})      # (the PIA reads right again for the MMU's row)
CHECKS.update({f'op-xe-{x}': ('diag-cart-8mbit.car', XE3 + NOPICK + opt, [op_page('XL/XE', op_res('xl', r))]) for x, r, opt in (
    ('good', {}, []), ('pia-b1', {'PIA': 'GONE', **OPB(8)}, ['--nopia', '--stuck', '0000-4000:4:1']),
    ('select-b1', {'PIA': 'SELECT', **OPB(8)}, ['--piaa1', '0', '--stuck', '0000-4000:4:1']))})
CHECKS['op-ram-mirror'] = ('diag-cart-8mbit.car', OPM['800'][1] + ['--mirror'], [op_page('400/800', op_res('800', {'B2': 0xC0, 'B3': 0xC0}))])
# The OS rows' faults, on the page. (A socket with nothing in it: a 400/800's bus floats
# (BUS800) or holds the address. A bus's sum is another set's about 3 times in 256.)
OPBOARD = ['--sockets', 'D=E,E=FP,F=F']
OPOSLINE = {'800': [('gone-e', {'OE0': 'GONE'}, ['--nochip', 'E000']),
                    ('gone-e-addr', {'OE0': 'GONE'}, ['--nochip', 'E000', '--emptyread', 'addr']),
                    ('gone-d', {'OD8': 'GONE'}, ['--nochip', 'D800']),
                    ('gone-d-addr', {'OD8': 'GONE'}, ['--nochip', 'D800', '--emptyread', 'addr']),
                    ('blank-e', {'OE0': 'GONE'}, ['--romfill', 'E000-F000:FF']),
                    ('unknown-d', {'OD8': 'UNKNOWN'}, ['--rompoke', 'D923=00']),
                    ('unknown', {'OE0': 'UNKNOWN', 'OF0': 'UNKNOWN'}, ['--osrom', '@F28BC97D']),
                    ('alias', {'OE0': 'UNKNOWN'}, ['--romalias', 'E000-F000:11']),
                    # (REV B's $E6E7 then reads as an XL/XE's: MACH asks $E6E8 too)
                    ('alias-9', {'OE0': 'UNKNOWN'}, ['--romalias', 'E000-F000:9']),
                    ('unstable-e', {'OE0': 'UNSTABLE'}, ['--romflaky', 'E000-F000:3']),
                    ('unstable-f', {'OF0': 'UNSTABLE'}, ['--romflaky', 'F000-10000:1']),
                    ('stuck-d', {'OD8': 'BIT7'}, ['--romstuck', 'D800-E000:8:1']),
                    ('stuck-e', {'OE0': 'BIT3'}, ['--romstuck', 'E000-F000:4:0']),
                    ('stuck1-e', {'OE0': 'BIT4'}, ['--romstuck', 'E000-F000:5:1']),
                    ('swap', {'OE0': 'SWAP2', 'OF0': 'SWAP2'}, ['--swapchips']),
                    ('wset', {'OE0': 'WSET0', 'OF0': 'WSET2'}, ['--romchip', 'E000=@C1B3BB02']),
                    ('mix-repl', {'OE0': 'K4'}, ['--romchip', 'E000=@6B787243']),
                    ('noram', {}, OPNORAM), ('ramc000', {}, OPNORAM + ['--ramc000']),
                    # Mike's 800 board, the math and $E000 chips in each other's sockets: nobody at
                    # $D800 and $E000, and two chips at $F800-$FFFF: as a real 800's bus reads it,
                    # and by the simulator's plain bus; and every chip at home on the real one
                    *((f'board-{x}', {'OD8': 'GONE', 'OE0': 'GONE', 'OF0': r}, OPNORAM + OPBOARD + opt)
                      for x, r, opt in (('mike-real', 'UNSTABLE', ['--fight', 'flaky']),
                                        ('mike-flaky', 'UNSTABLE', ['--emptyread', 'addr', '--fight', 'flaky']),
                                        ('mike', 'UNKNOWN', ['--emptyread', 'addr']))),
                    ('board-home-real', {}, OPNORAM + ['--fight', 'flaky'])],
            # (a register select stuck: the PIA's row says it, and what needs the PIA can't be tested)
            'xl': [('gone', {'XOS': 'GONE'}, ['--romfill', 'C000-D000:FF', '--romfill', 'D800-10000:FF']),
                   ('unknown', {'XOS': 'UNKNOWN'}, ['--rompoke', 'E123=00']),
                   ('variant', {'XOS': 'UNKNOWN'}, ['--osrom', '@527E72BE']),
                   ('unstable', {'XOS': 'UNSTABLE'}, ['--romflaky', 'F000-10000:1']),
                   ('stuck', {'XOS': 'BIT7'}, ['--romstuck', 'C000-D000:8:1', '--romstuck', 'D800-10000:8:1']),
                   ('noram', {}, OPNORAM), ('1200', {'XOS': 'K5'}, ['--osrom', '@1A1D7B1B']),
                   # (the 1200XL's two chips, each missing or with a stuck bit, by its half)
                   *((f'1200-{x}', {'XOS': r} | s, ['--osrom', '@1A1D7B1B', *opt]) for x, r, s, opt in (
                       ('c-gone', 'CGONE', {'SELF': 'GONE'}, ['--romfill', 'C000-E000:FF']),
                       ('c-stuck', 'CBIT3', {}, ['--romstuck', 'C000-D000:4:0', '--romstuck', 'D800-E000:4:0']),
                       ('e-stuck', 'EBIT6', {}, ['--romstuck', 'E000-10000:7:1']))),
                   ('xegs32', {'XOS': 'K3'}, ['--xegs', '--osrom', '@D50260D1']),
                   ('bibomon', {'XOS': 'K19', 'SELF': 'NONE'}, ['--osrom', '@A01830AD']),
                   ('oldrunner', {'XOS': 'K21', 'SELF': 'NONE'}, ['--osrom', '@10ABFD80']),
                   ('d6-a10', {'XOS': 'UNKNOWN'}, OPA10),      # (D6 low wherever A10 is 1: REV 11's by two signatures)
                   ('self-gone', {'SELF': 'GONE'}, ['--nochip', 'D000']),
                   ('self-gone-noram', {'SELF': 'GONE'}, ['--nochip', 'D000'] + OPNORAM),
                   ('self-unknown', {'SELF': 'UNKNOWN'}, ['--rompoke', 'D123=00']),
                   ('nopia', {'PIA': 'SELECT'}, ['--piaa1', '0']),
                   ('nopia-unknown', {'PIA': 'SELECT', 'XOS': 'CANT'}, ['--piaa1', '0', '--rompoke', 'E123=00'])]}
CHECKS.update({f'op-{k}-os-{x}': ('diag-cart-8mbit.car', OPM[k][1] + opt, [op_page(OPM[k][0], op_res(k, r, opt), **(kw[0] if kw else {}))])
               for k, runs in OPOSLINE.items() for x, r, opt, *kw in runs})
# The RAM rows, from the PIA's to bank 3's. A bit, a pair, none: in page zero and the
# stack it is bank 1's too, and with nothing in bank 3 it isn't fitted (OP-3). A bad PIA
# leaves them as they are, but an XL/XE's bank 2 when it isn't OK: that may be the PIA's.
OPRAMAT = {'zp': ('ZP', 0, 0x100), 'stack': ('STACK', 0x100, 0x200), 'b1': ('B1', 0, 0x4000),
           'b2': ('B2', 0x4000, 0x8000), 'b3': ('B3', 0x8000, 0xA000)}


def op_ram(k, r, *opt, nopia=False):
    """A check of machine k's round, its RAM rows OK but for r's, with the simulator's opt."""
    m, a = OPM[k]
    return 'diag-cart-8mbit.car', a + list(opt) + ['--nopia'] * nopia, [op_page(m, op_res(k, ({'PIA': 'GONE'} if nopia else {}) | r))]


def op_ram_at(k, at, what, nopia):
    sym, lo, hi = OPRAMAT[at]
    rng = f'{lo:X}-{hi:X}'
    r, opt = {'bit': (64, ['--stuck', rng + ':7:1']) if at == 'b3' else (8, ['--stuck', rng + ':4:1']),
              'pair': (0x21, ['--stuck', rng + ':1:0', '--stuck', rng + ':6:1']),
              'none': ('NORAM', ['--hole', rng])}[what]
    res = {sym: 'NONE' if (at, what) == ('b3', 'none') else r}
    if at in ('zp', 'stack', 'b1'):
        res['B1'] = r
    if at == 'b1':
        res['ZP'] = res['STACK'] = r
    return op_ram(k, res, *opt, nopia=nopia)


class RamRun:
    """The RAM rows' test (ramrow.asm), py65: the bank for store (0-2, 3 none, 4 RFIND) over ram
    bytes of RAM, a read of it fault(address, the byte there): from $A003, or a label, to its
    XBANK: end (bank, A, Y, S). wrote: the pages stored to; asked: the PCs that reach the
    PIA, a dead one; seen {a RAM address: the cycles from each of its reads back to its last
    write}."""

    def __init__(self, store, ram=0xA000, fault=None, xl=False):
        b, self.keys = ridsyms()['RAMBK'] + store, store == 0
        self.rom, self.lab = (BUILD / f'dead{b}.bin').read_bytes(), labels_of(BUILD / f'dead{b}.lab')
        self.ram, self.at, self.top, self.fault = bytearray([0xA5]) * 0xA000, [0] * 0xA000, ram, fault
        self.fffb, self.asked, self.wrote, self.seen = 0xC0 if xl else 0xE7, [], set(), collections.defaultdict(list)

    def __getitem__(self, a):
        if a < 0xA000:
            self.seen[a].append(self.mpu.processorCycles - self.at[a])
            v = self.ram[a] if a < self.top else a >> 8
            return self.fault(a, v) if self.fault else v
        if a >> 8 == 0xD3 and a != 0xD300:       # (port A: a look at the sticks)
            self.asked.append(self.mpu.pc)
        return self.rom[a - 0xA000] if a - 0xA000 < len(self.rom) else self.fffb if a == 0xFFFB else 0xFF

    def __setitem__(self, a, v):
        if a < 0xA000 and not (self.keys and a in KEYNOTES):
            self.wrote.add(a >> 8)
            self.ram[a], self.at[a] = v, self.mpu.processorCycles
        elif a >> 8 == 0xD3:
            self.asked.append(self.mpu.pc)

    def run(self, y, at=None, a=0):
        from py65.devices.mpu6502 import MPU
        m = self.mpu = MPU(memory=self, pc=self.lab[at] if at else 0xA003)
        m.a, m.y, m.sp = a, y, 0x5A
        while m.pc != XBANK:
            m.step()
        self.end = m.x, m.a, m.y, m.sp
        return self


def op_ram_end(i, sym):
    """How the test leaves with result sym for RAM row i: to its line."""
    lab = labels_of(BUILD / f"dead{ridsyms()['RAMBK']}.lab")
    bank, y = op_index(OPRAM[i], sym, lab)
    return bank, RA_LINE, y


def op_ram_mask(screens, events, out):
    """Each of the 256 masks, each row, each store: the bank and the index of its line."""
    miss = []
    for store in range(4):
        r = RamRun(store)
        for i, row in enumerate(OPRAM):
            for mask in range(256):
                got = r.run(4 * i, 'RR_F', mask).end[:3]
                want = op_ram_end(i, {0: 'OK', 255: 'NORAM'}.get(mask, str(mask)))
                miss += [f'store {store} {row} ${mask:02X}: {got}, not {want}'] * (got != want)
    return miss[:8]


def op_ram_cell(screens, events, out):
    """Every byte of a row is read twice, at least 300,000 cycles (0.17 s: stage B's, ANTIC's
    share in it) after it was written, over a test that writes every page; one bad cell at
    either end is found by its bit."""
    miss = []
    for i, (row, lo, hi) in enumerate(OPRAMAT.values()):
        r = RamRun(3).run(4 * i)
        if r.end[:3] != op_ram_end(i, 'OK') or r.wrote != set(range(0xA0)):
            miss.append(f'{row}: {r.end}, {len(r.wrote)} pages written')
        odd = [f'${a:04X}' for a in range(0xA000)
               if [c > 300000 for c in r.seen.get(a, [])] != [True] * 2 * (lo <= a < hi)]
        miss += [f'{row}: {len(odd)} bytes not read twice, late enough: {odd[:3]}'] * bool(odd)
        print(f'{row}: {r.mpu.processorCycles / 1789772:.2f} s')
        for bad, bit in ((lo, 6), (hi - 1, 0)):
            got = RamRun(3, fault=lambda a, v: v ^ (a == bad) << bit).run(4 * i).end[:3]
            miss += [f'{row} ${bad:04X} bit {bit}: {got}'] * (got != op_ram_end(i, str(1 << bit)))
    return miss


def op_ram_to(store):
    """Where RFIND leaves with that store: its page's bank, or the first row's."""
    return ridsyms()['ROWB'] if store is None else ridsyms()['PAGEBK'] + store, PA_NEW


def op_ram_find(screens, events, out):
    """RFIND: for each set of bad banks to the page of the first that passes, with none to the first row; an 8K
    machine's bank 1 does, one with RAM above a hole at $2000-$3FFF doesn't, nor half a bank 2."""
    miss = []
    for bad, ram, want in [({b for b in range(3) if n >> b & 1}, 0xA000, (0, 1, 0, 2, 0, 1, 0, None)[n]) for n in range(8)] + [
            (set(), 0x2000, 0), (set(), 0x4000, 0), (set(), 0, None), ({'hole'}, 0xA000, 1), ({0}, 0x6000, None)]:
        r = RamRun(4, ram, lambda a, v: a >> 8 if 'hole' in bad and 0x2000 <= a < 0x4000 else v ^ 4 * (a >> 14 in bad)).run(8)
        if r.end[:2] != op_ram_to(want):
            miss.append(f'bad {bad}, {ram >> 10}K: {r.end}, not to store {want}')
    return miss


def op_ram_store(screens, events, out):
    """With the results in bank 1, 2 or 3 no row's test writes their eight pages, nor is misled
    by what is there; it writes every other, and finds a bad bit beside them."""
    miss = []
    for store, at in enumerate(RAMSTORE):
        own = set(range(at >> 8, (at >> 8) + 8))
        for i, (row, lo, hi) in enumerate(OPRAMAT.values()):
            for bad in (None, hi - 1):
                r = RamRun(store, fault=lambda a, v: v ^ (a == bad) << 3).run(4 * i)
                if r.end[:3] != op_ram_end(i, 'OK' if bad is None else '8') or r.wrote != set(range(0xA0)) - own:
                    miss.append(f'store {store} {row}, bad {bad}: {r.end}, {sorted(r.wrote & own)} written')
    return miss


# An unsteady bit (D4 reads wrong 1 time in 2, 10, 100) in each half of bank 1 and in banks 2
# and 3, on each size that has it; and good machines with 0, 1, 2 and 8 noisy bits on the
# empty bus (the others hold the address's high byte): (RAM, noise, from, to, the chance).
OPUNSTEADY = [(ram, 0, lo, hi, p) for ram in (0x4000, 0x6000, 0x8000, 0xA000) for lo, hi in
              ((0, 0x2000), (0x2000, 0x4000), (0x4000, 0x6000), (0x4000, 0x8000), (0x8000, 0xA000)) if hi <= ram for p in (.5, .1, .01)]
OPEMPTY = [(ram, noise, 0, 0, 0) for ram in (0x2000, 0x4000, 0x6000, 0x8000, 0xA000) for noise in (0, 8, 0x24, 0xFF)]


def op_ram_bus(case, seed):
    """RamRun's fault for a case of OPUNSTEADY or OPEMPTY."""
    ram, noise, lo, hi, p = case
    rnd = random.Random(seed)
    return lambda a, v: v ^ (rnd.randrange(256) & noise if a >= ram else 8 * (lo <= a < hi and rnd.random() < p))


def op_ram_cases(cases, screens, events, out):
    """The bank rows and RFIND over each case: the unsteady bit by its number in its own bank, a
    bank that isn't fitted NONE (bank 1's or 2's upper half: 8K), and never a bad bank for the results."""
    miss = []
    for seed, case in enumerate(cases * 2):
        ram, noise, lo, hi, p = case
        bad = lo >> 14 if p else None
        for i, b in enumerate(('B1', 'B2', 'B3')):
            want = 'NONE' if ram <= i << 14 else '8' if i == bad else '8K' if i < 2 and ram < i + 1 << 14 else 'OK'
            got = RamRun(3, ram, op_ram_bus(case, seed)).run(8 + 4 * i).end[:3]
            miss += [f'{case} seed {seed} {b}: {got}, not {want}'] * (got != op_ram_end(2 + i, want))
        got = RamRun(4, ram, op_ram_bus(case, seed)).run(8).end[:2]
        want = op_ram_to(0 if bad != 0 else 1 if ram >= 0x8000 else None)
        miss += [f'{case} seed {seed} RFIND: {got}, not {want}'] * (got != want)
    return miss


def op_ram_nopia(screens, events, out):
    """The PIA is asked by bank 2's judge alone, on an XL/XE, when the bank isn't OK."""
    miss = []
    for xl in (False, True):
        for i, (row, lo, hi) in enumerate(OPRAMAT.values()):
            for bad in (False, True):
                r = RamRun(3, fault=lambda a, v: v ^ 2 * (bad and lo <= a < hi), xl=xl).run(4 * i)
                ask = xl and bad and row == 'B2'
                if bool(r.asked) != ask or any(pc < r.lab['RJ_P'] for pc in r.asked):
                    miss.append(f"{'XL/XE' if xl else '400/800'} {row}, bad {bad}: asked from {r.asked[:3]}")
                want = op_ram_end(i, 'CANT' if ask else '2' if bad else 'OK')
                miss += [f'{row}, bad {bad}: {r.end}, not {want}'] * (r.end[:3] != want)
    return miss


CHECKS.update({f'op-ram-{n}': (None, [], [('fn', 0, f)]) for n, f in (
    ('mask', op_ram_mask), ('cell', op_ram_cell), ('find', op_ram_find), ('store', op_ram_store), ('nopia', op_ram_nopia),
    ('unsteady', functools.partial(op_ram_cases, OPUNSTEADY)), ('empty', functools.partial(op_ram_cases, OPEMPTY)))})
# (An 8K machine: bank 1 good as far as it goes, nothing above; RAM above a hole there: a fault.)
CHECKS.update({f"op-ram-{n}{'-xl' * (k == 'xl')}{'-nopia' * np}": op_ram(k, r, *opt, nopia=np)
               for n, ks, r, opt in (
                   ('8k', ('800',), {'B1': '8K', 'B2': 'NONE', 'B3': 'NONE'}, ['--ram', '0x2000']),
                   ('16k', ('800', 'xl'), {'B2': 'NONE', 'B3': 'NONE'}, ['--ram', '0x4000']),
                   ('32k', ('800', 'xl'), {'B3': 'NONE'}, ['--ram', '0x8000']),
                   # half a bank 2: a 24K 400/800 (no XL/XE had that), and with a bad bit in it, D4, which NONE and PASS once hid
                   ('24k', ('800',), {'B2': '8K', 'B3': 'NONE'}, ['--ram', '0x6000']),
                   ('24k', ('xl',), {'B2': 'NORAM', 'B3': 'NONE'}, ['--ram', '0x6000']),
                   ('24k-bit', ('800', 'xl'), {'B2': 16, 'B3': 'NONE'}, ['--ram', '0x6000', '--stuck', '4000-6000:5:1']),
                   # ... the lower half gone, and the upper with bank 3 there: faults
                   ('b2-low', ('800', 'xl'), {'B2': 'NORAM', 'B3': 'NONE'}, ['--ram', '0x8000', '--hole', '4000-6000']),
                   ('b2-high', ('800', 'xl'), {'B2': 'NORAM'}, ['--hole', '6000-8000']),
                   ('hole', ('800', 'xl'), {'B1': 'NORAM'}, ['--hole', '2000-4000']))
               for k in ks for np in (False, True)})
# An 800's Axlon-type RAM card (sim.py's --axlon): good, a page of its own whatever bank it wakes in; a bit stuck in every
# bank of the core's, and in the main RAM behind bank 0 of the Incognito's, which the dead test must bring in to test it;
# BANK 1 bad, so the page itself lies in the card's window. v0.16.34 (no 0 to $CFFF): the core's all BANK 2 NO RAM, the
# Incognito's stuck bit not found (bank $FF tested in its place)
CHECKS.update({f'op-axlon-{n}-{x}': op_ram('800', r, '--axlon', x, *opt) for x, at in (('core', 'ax'), ('cfff', '4000-8000'))
               for n, r, opt in (('good', {}, []), ('bit', {'B2': 8}, ['--stuck', at + ':4:1']),
                                 ('store', {'ZP': 8, 'STACK': 8, 'B1': 8}, ['--stuck', '0000-4000:4:1']))})
MOSAIC = lambda n, *opt: ['--axlon', 'mosaic', '--axstart', str(n), *opt]       # (a Mosaic 64K RAM Select, 4K bank n in, 255 none)
CHECKS['op-mosaic'] = op_ram('800', {}, *MOSAIC(0))
D7 = lambda n, *opt: ['--axlon', 'd7xx', '--axstart', str(n), *opt]     # (Buchholz's 64K 400, its flip-flop n at power-on)
# Buchholz's 64K 400: the dead test writes no $D7xx: BANK 2's is the 16K that its flip-flop woke with, good either way; a bad bit
# of the extra 16K woken in is BANK 2's here, and the same chip (his board has one set of eight)
CHECKS.update({f'op-d7-{n}': op_ram('800', r, *D7(at, *opt)) for n, at, r, opt in (
    ('0', 0, {}, []), ('1', 1, {}, []), ('0-bit', 0, {}, ['--stuck', 'x1:4:1']), ('1-bit', 1, {'B2': 8}, ['--stuck', 'x1:4:1']))})
# (Half a bank 2 with no store, bank 1 bad: the same.)
CHECKS.update({f'op-ram-24k-nostore{n}': op_ram('800', {'ZP': 8, 'STACK': 8, 'B1': 8, 'B2': r, 'B3': 'NONE'}, '--ram', '0x6000', '--stuck', '0000-4000:4:1', *opt)
               for n, r, opt in (('', '8K', []), ('-bit', 16, ['--stuck', '4000-6000:5:1']))})
CHECKS.update({f'op-ram-24k-nostore{n}-nopia': op_ram('800', {'ZP': 8, 'STACK': 8, 'B1': 8, 'B2': r, 'B3': 'NONE'}, '--ram', '0x6000', '--stuck', '0000-4000:4:1', *opt, nopia=True)
               for n, r, opt in (('', '8K', []), ('-bit', 16, ['--stuck', '4000-6000:5:1']))})
# (The empty bus steady, and with one and two noisy bits.)
CHECKS.update({'op-ram-8k-bus0': op_ram('800', {'B1': '8K', 'B2': 'NONE', 'B3': 'NONE'}, '--ram', '0x2000', '--floatnoise', '0'),
               'op-ram-16k-bus1': op_ram('800', {'B2': 'NONE', 'B3': 'NONE'}, '--ram', '0x4000', '--floatnoise', '8'),
               'op-ram-24k-bus8': op_ram('800', {'B2': '8K', 'B3': 'NONE'}, '--ram', '0x6000', '--floatnoise', 'FF'),
               'op-ram-32k-bus2': op_ram('800', {'B3': 'NONE'}, '--ram', '0x8000', '--floatnoise', '24')})
CHECKS.update({f"op-ram-{at}-{what}{'-xl' * (k == 'xl')}{'-nopia' * np}": op_ram_at(k, at, what, np)
               for at in OPRAMAT for what in ('bit', 'pair', 'none') for k in OPM for np in (False, True)})
# Two parts and three at once: every one red, MANY FAULTS and the power supply; but those with one cause (ANTIC bad
# and GTIA can't be tested, page zero in bank 1) are one part's. And the page from each store: bank 1, bank 2 with
# bank 1 bad, bank 3 with both; a bad PIA with bank 1 bad keeps the page in bank 2, unless bank 2 is what it switches.
CHECKS.update({f'op-fault-{x}-{k}': ('diag-cart-8mbit.car', m[1] + opt, [op_page(m[0], op_res(k, r, opt), secs=(16, 97))])
               for k, m in OPM.items() for x, r, opt in (
                   ('pia-gtia', {'PIA': 'GONE', 'GTIA': 'COLL'}, ['--nopia', '--gtiadead']),
                   ('b2-pokey', {'B2': 8, 'POKEY': 'P08'}, ['--stuck', '4000-8000:4:1', '--pokeyt4dead']),
                   ('b3-gtia-pokey', {'B3': 8, 'GTIA': 'COLL', 'POKEY': 'P08'}, ['--stuck', '8000-A000:4:1', '--gtiadead', '--pokeyt4dead']),
                   ('pia-b1-b3', {'PIA': 'GONE', 'ZP': 8, 'STACK': 8, 'B1': 8, 'B3': 8},
                    ['--nopia', '--stuck', '0000-4000:4:1', '--stuck', '8000-A000:4:1']))})
CHECKS.update({f'op-store-{n}-{k}': op_ram(k, r, *opt) for k in OPM for n, r, opt in (
    (1, {}, []), (2, {'ZP': 8, 'STACK': 8, 'B1': 8}, ['--stuck', '0000-4000:4:1']),
    (3, {'ZP': 8, 'STACK': 8, 'B1': 8, 'B2': 32}, ['--stuck', '0000-4000:4:1', '--stuck', '4000-8000:6:1']))})
OPPEEK = ['--bss', '0x340', '--bssb', '0x8CE', '--peek', '0-1E']     # DTRES, DTMASK, to the MMU's (DT_MMU, $035E); INSTAT


def notrun(out):
    """BANK 4's row and BASIC's, 14 and 15, are $FF, not run, as the dead test hands over (the suite's own by the run's end)."""
    return [] if re.search(r'(?m)^hand-over at .*, not run: FF FF$', out) else ['handed over: BANK 4 or BASIC not $FF']


def op_go(k, res, at, where, ways=0x0F, on=True, end=14, low=0, wait=1):
    """('fn', ...): the way on at at s goes down while machine k's round, its results res, shows the page
    (where 'page') or says a word ('word'); on: in the suite within a word's length, 1 s, with every row's
    result, the RAM's bad bits and INSTAT ways as the suite has them end s later, its RAM tests over. Not on: never.
    wait: the seconds it may take; where 'tests': it acts within 1 s of the page's judging."""
    return ('fn', at + end, functools.partial(_op_go, k, res, at, where, ways, on, wait))


def _op_go(k, res, at, where, ways, on, wait, screens, events, out):
    syms, sw = ridsyms(), op_switches(events, out)
    was = next((b for ln, b, _ in reversed(sw) if ln < at * LPS), None)
    miss = [] if ('word' if syms['WORDB'] <= was < syms['WORDB'] + syms['WORDN'] else
                  'page' if syms['PAGEBK'] <= was < syms['TONEBK'] else 'code' if was == syms['TONEBK'] else 'tests') == where or not where else [f'at {at} s in bank {was}, not {where}']
    went = next((ln / LPS for ln, r, v in events if r == 0xD500 and v == 0), None)
    if not on:
        return miss + [f'went on at {went} s'] * (went is not None)
    if where == 'tests':
        wait += next((ln / LPS for ln, b, a in sw if syms['PAGEBK'] <= b < syms['TONEBK'] and a == PA_END), 99) - at
    if went is None or not at <= went <= at + wait:
        return miss + [f'the key at {at} s, the suite at {went}']
    num = {DTAT[r]: mkrows.row(r)['results'][str(res[r])][0] if r in res else 0xFF for r in OPROWS}
    want = [num[n] for n in range(14)] + [0xFF if res[r] == 'NORAM' else int(res[r]) if str(res[r]).isdigit() else 0 for r in OPRAM] + [num[30]]
    got = [[int(x, 16) for x in m.split()] for m in re.findall(r'^BSSB? .*?: (.*)$', out, re.M)]
    miss += [f'handed over {got[0]}, not {want} (the MMU\'s last)'] * (got[0][:14] + got[0][16:21] + got[0][30:31] != want) + notrun(out)
    miss += [f'INSTAT ${got[1][0]:02X}, not ${ways:02X}'] * (got[1][0] != ways)
    return miss + (_ever(r'^21\|.* RAM TEST$', 999, screens, events, out) if res['ANTIC'] == 'OK' and res['GTIA'] != 'GONE' and ways & 0x22 else [])      # (GTIA out: no picture)


def op_alone(k, res, ways):
    """('fn', ...): no way on is left: one whole round is shown and said, then the suite, handed over as by a key."""
    return ('fn', 128, functools.partial(_op_alone, k, res, ways))


def _op_alone(k, res, ways, screens, events, out):
    rows = len(mkrows.shown(OPM[k][0], 'DEAD')) + (mkrows.words(OPM[k][0], res)[0] == dict(mkrows.table()['verdicts'])['SUPPLY'])
    over = [ln / LPS for ln, b, a in op_switches(events, out) if ridsyms()['PAGEBK'] == b and a == PA_OVER]
    if len(over) != rows:
        return [f'{len(over)} phrases over, not {rows}']
    return _op_go(k, res, over[-1], None, ways, True, 2.5, screens, events, out)      # (the last look: 2 s)


# Every way on, on the page and in a word, a tap of 0.1 s, and in the tests from the start on: it acts when the page is judged; with no key while
# the pokey's out; and none with bank 1 bad.
OPWAY = {'space': lambda t: ['--kb', f'21:{t}:0.1'], 'start': lambda t: ['--con', f'START:{t}:0.1'],
         'right': lambda t: ['--joy', f'RIGHT:{t}:0.1'], 'right2': lambda t: ['--joy', f'S2RIGHT:{t}:0.1']}
OPKEYAT = {**{f'tests-{t}': ('800' if i % 2 else 'xl', {}, [], t, 'tests') for i, t in enumerate((0.3, 0.6, 1.0, 1.8, 3.0, 3.8, 4.2, 4.7))},
           'fault-tests': ('800', {'B2': 0x21, 'B3': 0x40}, ['--stuck', '4000-8000:1:0', '--stuck', '4000-8000:6:1', '--stuck', '8000-A000:7:1'], 2.4, 'tests'),       # (its bad bits, handed over)
           'good-page': ('800', {}, [], 7.0, 'page'), 'good-word': ('800', {}, [], 8.4, 'word'),
           'fault-page': ('xl', {'POKEY': 'P08'}, ['--pokeyt4dead'], 7.0, 'page'), 'fault-line': ('xl', {'POKEY': 'P08'}, ['--pokeyt4dead'], 23.2, 'page'),
           'fault-code': ('xl', {'POKEY': 'P08'}, ['--pokeyt4dead'], 12.0, 'code'),     # (in a note: it acts when the note and its quiet are over)
           'fault-word': ('xl', {'POKEY': 'P08'}, ['--pokeyt4dead'], 20.8, 'word')}
CHECKS.update({f'op-keys-{w}-{x}': ('diag-cart-8mbit.car', OPM[k][1] + opt + OPWAY[w](t) + OPPEEK, [op_go(k, op_res(k, r), t, where)])
               for w in OPWAY for x, (k, r, opt, t, where) in OPKEYAT.items()})
# Bank 1 misreads a bit for 0.1 s, in the tests or in a word: no press; a real one just then is one.
OPSLIP = lambda bit, t: ['--stuck', f'0000-4000:{bit + 1}:0', '--stuckat', f'{t}:{t + 0.1:.1f}']
CHECKS.update({f'op-keys-slip-{k}-d{b}-{t}': ('diag-cart-8mbit.car', OPM[k][1] + OPSLIP(b, t), [op_go(k, None, t, where, on=False, end=8)])
               for k in OPM for b in (0, 3) for t, where in ((3.5, 'tests'), (8.6, 'word'))})
CHECKS.update({f'op-keys-{w}-slip-{t}': ('diag-cart-8mbit.car', OPM['800'][1] + OPSLIP(0 if w == 'start' else 3, t) + OPWAY[w](t) + OPPEEK, [
    op_go('800', op_res('800', {}), t, where)]) for w in OPWAY for t, where in ((3.5, 'tests'), (8.6, 'word'))})
OPB1 = {'ZP': 8, 'STACK': 8, 'B1': 8}
CHECKS.update({f'op-keys-{w}-b1bad': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--stuck', '0000-4000:4:1'] + OPWAY[w](7.0), [
    op_go('xl', op_res('xl', OPB1), 7.0, 'page', on=False)]) for w in OPWAY})
# Held from power-on, or chattering: no way on, whole round after round; then another way, and it is handed over as held.
OPHELD = {'space': (['--kb', '21:0:999'], 'start', 0x1E), 'start': (['--con', 'START:0:999'], 'space', 0x2D),
          'right': (['--joy', 'RIGHT:0:999'], 'space', 0x4B), 'right2': (['--joy', 'S2RIGHT:0:999'], 'space', 0x87),
          'chatter': (['--con', 'START:0:999', '--conbounce', 'START:0:99999'], 'space', 0x2D),
          'worn': (['--joy', 'RIGHT:0:999', '--joybounce', '1:16'], 'space', 0x4B),
          'keychatter': (['--kb', ','.join(f'21:{n / 10:.1f}:0.05' for n in range(260))], 'start', 0x1E)}
CHECKS.update({f'op-keys-held-{x}': ('diag-cart-8mbit.car', OPM['xl'][1] + a + OPWAY[w](22.0) + OPPEEK, [op_go('xl', op_res('xl', {}), 22.0, None, ways)])
               for x, (a, w, ways) in OPHELD.items()})
# A chip that is out has no way on: the keyboard without POKEY, the sticks without the PIA.
CHECKS.update({'op-keys-nopokey': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopokey'] + OPWAY['start'](7.0) + OPPEEK, [
                   op_go('xl', op_res('xl', {'POKEY': 'GONE'}), 7.0, 'page', 0x0E)]),
               'op-keys-nopia': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopia'] + OPWAY['space'](7.0) + OPPEEK, [
                   op_go('xl', op_res('xl', {'PIA': 'GONE'}), 7.0, 'page', 0x03)]),
               'op-keys-noantic': ('diag-cart-8mbit.car', OPM['800'][1] + ['--vcountstuck', '60'] + OPWAY['space'](7.0) + OPPEEK, [
                   op_go('800', op_res('800', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}), 7.0, 'page')])})
# START, SELECT and OPTION down at once, which P_GTIA reads as no GTIA, on the good page and over its judging; the PIA away for a moment:
# the group is trusted again once all are let go, and the suite has it: START goes on there, and test 3 runs.
# (START let go last, and by itself; the bus's noise for the sticks: what was noted then is no press, or it would go on before SPACE.)
OP3 = lambda t, d: ['--con', f'START:{t}:{d + 0.1:.1f},SELECT:{t}:{d},OPTION:{t}:{d}']
CHECKS.update({f'op-keys-{x}': ('diag-cart-8mbit.car', OPM[k][1] + a + OPWAY['space'](10.0) + OPPEEK, [op_go(k, op_res(k, {}), 10.0, None)])
               for k, x, a in (('800', 'three', OP3(8.0, 0.4)), ('xl', 'three-judged', OP3(4.0, 2.0)), *(('800', f'pia-away-s{n}', ['--nopiaat', '8.0:8.2', '--seed', str(n)]) for n in range(1, 9)))})
CHECKS['op-keys-three-suite'] = ('diag-cart-8mbit.car', OPM['800'][1] + OP3(8.0, 0.4) + OPWAY['space'](10.0) + [
    '--on', 'RAM TEST&&=GO ON@1', 'CON:START', '--on', 'TEST 1&&=GO ON@1', 'CON:START', '--on', '~|0-7=TEST@2', 'KB:1A', '--on', 'ONE DEAD?@1', '-', '--onend', '0.5'],
    [ever('ONE DEAD', 200)])
# ... and a chip really gone in mid-round is no way on (op-late-noise-*), nor the suite's, whose own probe drops it.
CHECKS.update({f'op-keys-late-{c}': ('diag-cart-8mbit.car', OPM['800'][1] + [f'--no{c}at', '8.0'] + OPWAY['space'](10.0) + OPPEEK, [
    op_go('800', op_res('800', {}), 10.0, None, ways)]) for c, ways in (('gtia', 0x0D), ('pia', 0x03))})
# The fault's code (the one-page plan's Task 7). op-code-<row>: every row's, by a fault of its own, as signals.txt has it, on
# POKEY and the speaker at once, once, before the words (op_page: op_code_is); with POKEY out (the speaker's alone), GTIA out
# (POKEY's alone) and no ANTIC, where the first bad row may be the chip that is out: its code then. The plain simulator's CPU
# has every cycle of a line, as a machine with no ANTIC has: the code's seconds are PACE of signals.txt's there; cycle by
# cycle, ANTIC's refresh with it, they are the file's own (-cycles: the simulator has it for the RAM's faults alone).
OPALL = lambda r: dict.fromkeys(OPRAM, r)
OPCODES = {'pia': ('xl', {'PIA': 'GONE'}, ['--nopia']), 'zp': ('800', {'ZP': 8, 'B1': 8}, ['--stuck', '0-100:4:1']),
           'stack': ('800', {'STACK': 0x21, 'B1': 0x21}, ['--stuck', '100-200:1:0', '--stuck', '100-200:6:1']),
           'b1': ('xl', OPB(8), ['--stuck', '0000-4000:4:1']), 'b2': ('xl', {'B2': 8}, ['--stuck', '4000-8000:4:1']),
           'b3': ('800', {'B3': 64}, ['--stuck', '8000-A000:7:1']), 'b3-d7': ('800', {'B3': 128}, ['--stuck', '8000-A000:8:0']),
           'b2-none': ('800', {'B2': 'NORAM'}, ['--hole', '4000-8000']),
           'od8': ('800', {'OD8': 'GONE'}, ['--nochip', 'D800']), 'oe0': ('800', {'OE0': 'GONE'}, ['--nochip', 'E000']),
           'of0': ('800', {'OF0': 'UNSTABLE'}, ['--romflaky', 'F000-10000:1']), 'xos': ('xl', {'XOS': 'UNKNOWN'}, ['--rompoke', 'E123=00']),
           'self': ('xl', {'SELF': 'UNKNOWN'}, ['--rompoke', 'D123=00']),
           'antic': ('800', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--vcountstuck', '60']), 'gtia': ('xl', {'GTIA': 'COLL'}, ['--gtiadead']),
           'pokey': ('xl', {'POKEY': 'P08'}, ['--pokeyt4dead']),
           # no store: bank 1's, by its own row: no RAM at all; and one bad chip in an XL/XE, the same bit in every bank
           'noram': ('800', {}, OPNORAM + SFONT), 'nostore-bit': ('xl', OPALL(8), ['--stuck', '0000-A000:4:1'] + SFONT)}
OPCHIPOUT = {'': ({}, [], {}), '-nopokey': ({'POKEY': 'GONE'}, ['--nopokey'], {}), '-nogtia': ({'GTIA': 'GONE'}, ['--nogtia'], {}),
             '-noantic': ({'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--noantic'], {'blind': True})}
CHECKS.update({f'op-code-{x}{y}': ('diag-cart-8mbit.car', OPM[k][1] + opt + o, [op_page(OPM[k][0], op_res(k, r | rr, opt), **kw)])
               for x, (k, r, opt) in OPCODES.items() for y, (rr, o, kw) in OPCHIPOUT.items()})
# No RAM and one more chip out, on a 400/800's bus of noise: every line once, down to POKEY's, and the round ends: noise is no press
# (rs_k; the PIA's seeds: with PACTL read once each goes back to bank 1 again and again, with two reads still once, at the first lines,
# $D800's and ANTIC's; three reads let 1 frame in 2^17 through, eight 1 in 2^42).
OPNOISE = {'pia': (3, 9, 24), 'gtia': (1, 2, 3), 'pokey': (1, 2, 3)}
CHECKS.update({f'op-noram-no{c}-s{n}': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + [f'--no{c}', '--seed', str(n)], [
    op_page('400/800', op_res('800', {c.upper(): 'GONE'}, OPNORAM))]) for c, seeds in OPNOISE.items() for n in seeds})
CHECKS.update({f'op-noram-no{c}-xl': ('diag-cart-8mbit.car', OPM['xl'][1] + OPNORAM + [f'--no{c}'], [
    op_page('XL/XE', op_res('xl', {c.upper(): 'GONE'}, OPNORAM))]) for c in OPNOISE})
# ... and with a store, a chip that goes once its page is up: its noise doesn't go on, nor play the code again; the next round has it.
CHECKS.update({f'op-late-noise-{c}-s{n}': ('diag-cart-8mbit.car', OPM['800'][1] + [f'--no{c}at', '9.0', '--seed', str(n)], [
    op_page('400/800', op_res('800', {c.upper(): 'GONE'}), after=9.1)]) for c in OPNOISE for n in (1, 2)})
CHECKS.update({f'op-code-{x}-cycles': ('diag-cart-8mbit.car', [a for a in OPM[k][1] + opt if a not in BUS800 + SFONT] + ['--cycles'], [
    op_page(OPM[k][0], op_res(k, r, opt), pace=1, secs=(16, 118))]) for x, (k, r, opt) in OPCODES.items()
    if x in ('b1', 'b2', 'noram', 'nostore-bit')})       # (with no store too: the screen must be off there as well)


def op_tone(k, res, at, n=2, wait=1.6, nostore=False, again=None, pace=PACE):
    """('fn', ...): machine k's round, its results res; a key of the code's at at s. again (so with n 2): the code starts
    within wait s of it and is the round's own, whole (op_code_is: the verdict's row's; bank 1's with no store), and after
    it the first phrase again. n: the times a code starts from the round's start to 15 s after that: 2, the round's own and
    the key's (1: the key came before the round's own); not again, 1: the key did nothing."""
    again = n > 1 if again is None else again
    return ('fn', at + wait + 16, functools.partial(_op_tone, k, res, at, n, wait, nostore, again, pace))


def _op_tone(k, res, at, n, wait, nostore, again, pace, screens, events, out):
    import sim
    m, syms, sw = OPM[k][0], ridsyms(), op_switches(events, out)
    sym = 'B1' if nostore else op_first(m, res)
    mute, nogtia = res['POKEY'] == 'GONE', res['GTIA'] == 'GONE'
    notes = [(t, hz) for t, n_, hz in ((t / 1000, n_, hz) for t, n_, hz in sim.speaker(carttest.spkevents(events)))] if mute else [
        (t, hz) for t, hz, _ in carttest.voice1_notes(events)]
    want = op_code(sym, res[sym])[mute]
    is_ = lambda hz, w: abs(hz / (w / (pace if mute else 1)) - 1) <= 0.025
    dooms = [t for t, hz in notes if is_(hz, want[2][0]) and t < at + wait + 15]         # (doom's last note: no other is so low)
    if len(dooms) != n:
        return [f'the code started {len(dooms)} times ({[round(t, 1) for t in dooms]}), not {n}']
    if not again:
        return []
    start = next((t for t, hz in notes if t >= at and is_(hz, want[0][0])), None)
    if start is None or start > at + wait:
        return [f'the key at {at} s, the code again at {start}']
    over = next((ln for ln, b, a in sw if ln > start * LPS and (a == PA_CODE and syms['PAGEBK'] <= b < syms['TONEBK']
                                                                or (b, a) == (syms['ROWB'] + 3, 2))), None)
    if over is None:
        return ['the code again never ended']
    miss = op_code_is(sym, res[sym], int(start * LPS) - 2, over, pace, mute, nogtia, events)
    said = [w[0] for w in op_said(sw, events) if w[2] >= over][:1]
    first = 'bank' if nostore else mkrows.words(m, res)[0][0]
    return miss + [f'after it {said}, not {first!r}'] * (said != [first])


# T, SELECT, F and OPTION, each on the page (a look between two phrases), in a word and in a note of the code: the code again, from its
# start, then the phrases from the first; a stick's down as T, its up as F. One press is one code, however long it is held. Nothing:
# a key or stick held from power-on, or chattering; any of them on a good page, which is still 15 s. With bank 1 bad
# (the store in bank 2) and with POKEY or GTIA out, what is left. With no store, while a row's line shows: back to bank 1's row.
OPTKEY = {'t': lambda t, d=0.1: ['--kb', f'2D:{t}:{d}'], 'select': lambda t, d=0.1: ['--con', f'SELECT:{t}:{d}'],
          'f': lambda t, d=0.1: ['--kb', f'38:{t}:{d}'], 'option': lambda t, d=0.1: ['--con', f'OPTION:{t}:{d}']}
OPTFAULT = ('xl', {'POKEY': 'P08'}, ['--pokeyt4dead'])
CHECKS.update({f'op-tone-{w}-{x}': ('diag-cart-8mbit.car', OPM[OPTFAULT[0]][1] + OPTFAULT[2] + key(t), [
    op_tone('xl', op_res('xl', OPTFAULT[1]), t, wait=wait)])
    for w, key in OPTKEY.items() for x, t, wait in (('page', 23.2, 0.5), ('word', 20.8, 1.3), ('code', 12.0, 2.7))})
CHECKS.update({f'op-tone-{w}-first': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + key(6.5), [       # (in the first look: the round's own code, early)
    op_tone('xl', op_res('xl', OPTFAULT[1]), 6.5, n=1, wait=0.5, again=True)]) for w, key in OPTKEY.items()})
CHECKS.update({f'op-tone-{w}-good': ('diag-cart-8mbit.car', OPM[k][1] + key(t), [op_page(OPM[k][0], op_res(k, {}))])
               for (w, key), (k, t) in zip(OPTKEY.items(), (('800', 7.5), ('xl', 7.5), ('xl', 8.6), ('800', 8.6)))})
CHECKS.update({
    # a stick's down (the tones) and up (the flash), either stick: on the page, and a tap in a word
    **{f'op-tone-stick-{d.lower()}': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + ['--joy', f'{d}:23.2:0.1'], [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 23.2, wait=0.5)]) for d in ('DOWN', 'UP', 'S2DOWN', 'S2UP')},
    **{f'op-tone-stick-{d.lower()}-word': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + ['--joy', f'{d}:20.8:0.1'], [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 20.8, wait=1.3)]) for d in ('DOWN', 'S2UP')},
    'op-tone-stick-left': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + ['--joy', 'LEFT:23.2:0.1'], [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 23.2, n=1)]),
    'op-tone-stick-held': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + ['--joy', 'DOWN:0:999'], [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 10, n=1, wait=20)]),
    'op-tone-stick-long': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + ['--joy', 'DOWN:23.2:3.0'], [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 23.2, wait=1.6), op_tone('xl', op_res('xl', OPTFAULT[1]), 23.2, wait=4)]),
    'op-tone-stick-nopia': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopia', '--joy', 'DOWN:25:0.1'], [
        op_tone('xl', op_res('xl', {'PIA': 'GONE'}), 25, n=1)]),
    # bank 1 bad, the store in bank 2: a 0.1 s tap of a console key in the dark, in a note, a quiet and a word
    **{f'op-tone-{w}-b1bad-{x}': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--stuck', '0000-4000:4:1'] + OPTKEY[w](t), [
        op_tone('xl', op_res('xl', OPB1), t, wait=wait)])
       for w, x, t, wait in (('select', 'note', 12.2, 2.0), ('select', 'quiet', 13.0, 1.2), ('select', 'word', 18.0, 0.8),
                             ('option', 'note', 12.2, 2.0), ('option', 'word', 18.0, 0.8))},
    'op-tone-select-long': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + OPTKEY['select'](23.2, 3.0), [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 23.2, wait=1.6), op_tone('xl', op_res('xl', OPTFAULT[1]), 23.2, wait=4)]),
    'op-tone-select-held': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + OPTKEY['select'](0, 999), [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 10, n=1, wait=20)]),
    'op-tone-option-chatter': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + OPTKEY['option'](0, 999) + ['--conbounce', 'OPTION:0:99999'], [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 10, n=1, wait=20)]),
    'op-tone-t-held': ('diag-cart-8mbit.car', OPM['xl'][1] + OPTFAULT[2] + OPTKEY['t'](0, 999), [
        op_tone('xl', op_res('xl', OPTFAULT[1]), 10, n=1, wait=20)]),
    'op-tone-t-b1bad': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--stuck', '0000-4000:4:1'] + OPTKEY['t'](22.3), [
        op_tone('xl', op_res('xl', OPB1), 22.3, wait=1.3)]),
    'op-tone-select-b1bad': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--stuck', '0000-4000:4:1'] + OPTKEY['select'](20.0, 0.3), [
        op_tone('xl', op_res('xl', OPB1), 20.0, wait=1.6)]),
    'op-tone-select-nopokey': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopokey'] + OPTKEY['select'](17.0), [
        op_tone('xl', op_res('xl', {'POKEY': 'GONE'}), 17.0, wait=2.7)]),
    'op-tone-t-nopokey': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopokey'] + OPTKEY['t'](17.0), [
        op_tone('xl', op_res('xl', {'POKEY': 'GONE'}), 17.0, n=1)]),
    'op-tone-t-nogtia': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nogtia'] + OPTKEY['t'](23.2), [
        op_tone('xl', op_res('xl', {'GTIA': 'GONE'}), 23.2, wait=2.7)]),
    'op-tone-select-nogtia': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nogtia'] + OPTKEY['select'](23.2), [
        op_tone('xl', op_res('xl', {'GTIA': 'GONE'}), 23.2, n=1)]),
    **{f'op-tone-{w}-line': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + key(53.0), [
        op_tone('800', op_res('800', {}, OPNORAM), 53.0, wait=5, nostore=True)]) for w, key in OPTKEY.items()},
    'op-tone-select-line-b1': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + OPTKEY['select'](24.5), [
        op_tone('800', op_res('800', {}, OPNORAM), 24.5, n=1, wait=1, nostore=True, again=True)]),      # (in bank 1's own look: its code at once, the one)
    'op-tone-select-line-held': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + OPTKEY['select'](0, 999), [
        op_tone('800', op_res('800', {}, OPNORAM), 30, n=1, wait=30, nostore=True)]),
    'op-tone-stick-line': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + ['--joy', 'DOWN:53.0:0.2'], [
        op_tone('800', op_res('800', {}, OPNORAM), 53.0, wait=5, nostore=True)]),
    # (the PIA out, its bus noise: that isn't a stick down in the look's first frames either, which would stop SELECT for the look)
    'op-tone-select-line-nopia': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + ['--nopia'] + OPTKEY['select'](55.0), [
        op_tone('800', op_res('800', {'PIA': 'GONE'}, OPNORAM), 55.0, wait=5, nostore=True)]),
    'op-tone-stick-up-line': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + ['--joy', 'S2UP:53.0:0.2'], [
        op_tone('800', op_res('800', {}, OPNORAM), 53.0, wait=5, nostore=True)])})
# Bank 1 bad and a chip gone in the round's own code, on a 400/800's bus of noise: that is no key of the code's.
CHECKS.update({f'op-late-noise-{c}-b1bad': ('diag-cart-8mbit.car', OPM['800'][1] + ['--stuck', '0000-4000:4:1', f'--no{c}at', '12.0'], [
    op_tone('800', op_res('800', OPB(8) | ({'POKEY': 'GONE'} if c == 'pokey' else {})), 12.0, n=1, wait=40)]) for c in OPNOISE})
# Every way out, or the last one held: by itself, once the round is over (INSTAT: the held one's bit); with bank 1 bad round and round.
OPOUT, OPOUTR = ['--nopia', '--nogtia', '--nopokey'], {'PIA': 'GONE', 'GTIA': 'GONE', 'POKEY': 'GONE'}
CHECKS.update({f'op-alone-{x}': ('diag-cart-8mbit.car', OPM[k][1] + opt + OPPEEK, [op_alone(k, op_res(k, r), ways)]) for x, k, r, opt, ways in (
    ('800', '800', OPOUTR, OPOUT, 0), ('xl', 'xl', OPOUTR, OPOUT, 0),
    ('held', 'xl', {'PIA': 'GONE', 'POKEY': 'GONE'}, ['--nopia', '--nopokey', '--con', 'START:0:999'], 0x20))})
# POKEY's timer 2 dead, GTIA and the PIA out: POKEY answers, so its keyboard is a way on left, and the round comes again and again
# till a key is pressed (ruling OP-51: no time-out); SPACE at 135 s, past the first round's end, goes on.
CHECKS.update({f'op-alone-t2-{k}': ('diag-cart-8mbit.car', OPM[k][1] + ['--pokeyt2dead', '--nogtia', '--nopia', '--kb', '21:135:0.3'] + OPPEEK, [
    op_go(k, op_res(k, {'PIA': 'GONE', 'GTIA': 'GONE', 'POKEY': 'P04'}), 135, None, 0x00, wait=2.5)]) for k in OPM})
CHECKS['op-alone-b1bad'] = ('diag-cart-8mbit.car', OPM['xl'][1] + OPOUT + ['--stuck', '0000-4000:4:1'], [
    op_page('XL/XE', op_res('xl', OPOUTR | OPB1), secs=(16, 128)), op_go('xl', None, 5, None, on=False, end=123)])


def op_join(k, res, screens, events, out):
    """The hand-over, for real: machine k's dead test with the results res, a way on on its page, then the suite by
    itself to its first menu. The dead test's page is the table's; the RAM test's finished page and test 1's show the dead
    test's rows they have as it left them (a part's name after CAN'T TEST left out: rule 3); the menu's lines 2 to 13 are
    the dead test's page's, letter for letter; at the end DTRES holds the dead test's numbers (a RAM row's BAD may be
    another BAD's, the RAM test's own count of its bits) and DTMASK its bad bits. With no picture, DTRES alone."""
    m, miss = OPM[k][0], []
    want, rows = mkrows.page(m, res), [r for r in mkrows.shown(m, 'DEAD')]
    got = [int(x, 16) for x in (re.findall(r'^BSS .*?: (.*)$', out, re.M) or [''])[0].split()]
    num = {r: mkrows.row(r)['results'][str(res[r])][0] if r in res else 0xFF for r in OPROWS}
    mask = [0xFF if res[r] == 'NORAM' else int(res[r]) if str(res[r]).isdigit() else 0 for r in OPRAM]
    same = lambda g, w, r: g == w or r in OPRAM and g >= mkrows.BAD and w >= mkrows.BAD
    miss += [f'DTRES {got[:14]} and the MMU\'s {got[30:31]}, not {num}'] * (len(got) < 31 or not all(same(got[DTAT[r]], w, r) for r, w in num.items()))
    miss += [f'DTMASK {got[16:21]}, not {mask}'] * (got[16:21] != mask) + notrun(out)
    if res['ANTIC'] != 'OK' or res['GTIA'] == 'GONE':       # (no picture)
        return miss
    dead = [p for t, p in board_looks('DEAD TEST', screens) if p[0] == want[0]]
    miss += [f"the dead test's page, line {n}: {g!r}, not {w!r}" for n, (g, w) in enumerate(zip(dead[-1], want)) if g != w and n < 22] if dead else [
        f'no dead test page with {want[0]!r}']
    for title, screen in (('RAM TEST', 'RAM'), ('TEST 1', 'T1')):
        p = mkrows.page(m, res, screen)
        looks = [lk for lk in board_looks(title, screens) if lk[1][0] != 'TESTING' and lk[1][23]]       # (finished: its verdict and its keys)
        miss += [f'{title}, line {n}: {looks[-1][1][n]!r}, not {p[n]!r}' for n in [r['line'] for r in rows if screen in r['screens']] + [21, 22]
                 if looks[-1][1][n][19 * (n > 21):] != p[n][19 * (n > 21):]] if looks else [f'no {title}']     # (21, 22: its name; the machine, or its board, past the keys)
    menu = [[r.replace('#', ' ').upper() for r in p] for t, p in board_looks('MENU', screens)]
    last = mkrows.page(m, res, 'MENU')[23]              # (the machine, or the board that it is, and all its RAM: SIZE, BOARD)
    return miss + ([f'the menu, line {n}: {menu[-1][n][:39].rstrip()!r}, not {want[n]!r}' for n in sorted({r['line'] for r in rows})
                    if menu[-1][n][:39].rstrip() != want[n]] + [f'the menu, line 23: {menu[-1][23]!r}, not {last!r}'] * (menu[-1][23] != last)
                   if menu else ['no menu']) + re.findall(r'^incog: .*', out, re.M)[:2]


# Each chip out or bad, each bank that leaves a way on (bank 1 bad: none), each OS chip, two and three faults at once, the
# RAM a 16K machine's: SPACE and START on the page (--pick: sim.py's --auto presses nothing while a console key is
# still to come), then the suite's own way to its menu.
OPJOIN = {**{f'{x}-{k}': (k, r, opt) for x, r, opt in (
              ('good', {}, []), ('pia', {'PIA': 'GONE'}, ['--nopia']), ('nopokey', {'POKEY': 'GONE'}, ['--nopokey']),
              ('pokey', {'POKEY': 'P08'}, ['--pokeyt4dead']), ('nogtia', {'GTIA': 'GONE'}, ['--nogtia']),
              ('gtia', {'GTIA': 'COLL'}, ['--gtiadead']), ('antic', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--vcountstuck', '60']),
              ('b2', {'B2': 8}, ['--stuck', '4000-8000:4:1']), ('b2-two', {'B2': 0x21}, ['--stuck', '4000-8000:1:0', '--stuck', '4000-8000:6:1']),
              ('b3', {'B3': 64}, ['--stuck', '8000-A000:7:1']), ('b2-b3', {'B2': 8, 'B3': 0xF0}, ['--stuck', '4000-8000:4:1'] + [
                  x for b in '5678' for x in ('--stuck', f'8000-A000:{b}:1')]),
              ('pia-b3', {'PIA': 'GONE', 'B3': 64}, ['--nopia', '--stuck', '8000-A000:7:1']),
              ('pia-pokey-b2', {'PIA': 'GONE', 'POKEY': 'GONE', 'B2': 0x50}, ['--nopia', '--nopokey', '--stuck', '4000-8000:5:1', '--stuck', '4000-8000:7:1']),
              ('16k', {'B2': 'NONE', 'B3': 'NONE', 'SIZE': '16K'}, ['--ram', '0x4000'])) for k in OPM},
          # the board named and every bank in the total (Mike, 2026-12-28): an Incognito in each map, its extra RAM on
          'incog-800': ('800', {'BOARD': 'INCOG', 'SIZE': '1072K'}, ['--incog', 'colleen-axlon']),
          'incog-xl': ('xl', {'BOARD': 'INCOG', 'SIZE': '1088K'}, ['--incog', 'xl1088']),
          'xe': ('xl', {'SIZE': '128K'}, ['--xe']),
          'd7': ('800', {'SIZE': '64K'}, D7(1)),         # (Buchholz's 64K 400, its extra 16K in at power-on)
          **{x: OPCODES[x] for x in ('od8', 'oe0', 'of0', 'xos', 'self')},
          'b2-none': ('800', {'B2': 'NORAM', 'SIZE': '16K'}, OPCODES['b2-none'][2])}      # (the count stops at the hole: 16K)
CHECKS.update({f'op-join-{x}': ('diag-cart-8mbit.car', [a for a in OPM[k][1] if a not in NOPICK] + opt + [
    '--pick', 'START:7', '--kb', '21:7:0.1', '--auto', '--bss', '0x340', '--peek', '0-1E', '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.1'],
    [('fn', 150 if 'ANTIC' in r or r.get('GTIA') == 'GONE' else 300, functools.partial(op_join, k, op_res(k, r, [] if 'B2' in r else opt)))])
    for x, (k, r, opt) in OPJOIN.items()})
# The board named on the dead test's page (row 22's right edge, with a store), and nothing ever written to its set-up registers
# (sim.py's --incog: incog: WRITE). A stock machine's page, its PIA out or a register select stuck, has the machine's name: every
# other page check (sim.py mirrors the PIA at $D383 and $D384 as the machine does).
CHECKS.update({f'op-name-{x}': ('diag-cart-8mbit.car', OPM[k][1] + ['--incog', v], [
    op_page(OPM[k][0], op_res(k, {'BOARD': 'INCOG'})), ('fn', 1, op_incog)])
    for x, k, v in (('incog-800', '800', 'colleen'), ('incog-axlon', '800', 'colleen-axlon'), ('incog-xl', 'xl', 'xl1088'))})


def d7_wrong(on, out):
    """$D700-$D7FF written where on (a 400/800 with nothing at $CFFF: xr.asm's second walk), its last byte 0, the main RAM in; else
    never: an XL/XE, an Incognito, a machine with no walk or with a card at $CFFF."""
    d = re.search(r'(?m)^d7xx: .*', out)
    return [f"{d and d[0]}: {'a walk there, 0 the last' if on else 'no write there'} wanted"] * (
        bool(d) != on or on and not d[0].endswith('$00 the last'))


def xr_count(x4, nxb, walk, sel, d7, screens, events, out):
    """xr.asm's walk at the suite's start: X4 and NXB ($0361, $0362: --bss 0x340 --peek 0-2F), and line 13's BANK SWITCH ($0360) where
    sel, else not; every byte of main RAM, all 64K
    of it, and of every extra bank as it was when xcount was entered, at its end (sim.py's --snapram, between its two
    labels in the extra banks' bank; not its own scratch, stack and copy), with the bank register written in between where
    there is a walk and not at all where there is none; no write to an Incognito's registers; $D7FF only where d7."""
    m = re.search(r'(?m)^BSS \$0340 \+00:((?: \w\w)+)', out)
    got = list(bytes.fromhex(m[1]))[0x21:0x23] if m else None
    s = re.search(r'(?m)^snapram: the same \(\d+ extra banks, (\d+) writes', out)
    sw = m and int(m[1].split()[0x20], 16) == {r['sym']: r['results'] for r in mkrows.table()['rows']}['XRAM']['SWITCH'][0]
    return ([f'X4, NXB {got}, not {[x4, nxb]}'] * (got != [x4, nxb]) + [f'BANK SWITCH: {sw}'] * (sw != sel) + [f"{re.findall(r'^snapram.*', out, re.M) or 'no snapram line'}"] * (
        not s or bool(int(s[1])) != walk) + re.findall(r'^incog: .*', out, re.M)[:2]) + d7_wrong(d7, out)


def xr_cfff(screens, events, out):
    """A 52K board's byte at $CFFF (sim.py's --ramc000 starts it $FC) after the whole RAM test: its own, not the walk's 0."""
    m = re.search(r'(?m)^BSS \$CF00 \+FF: (\w\w)', out)
    return [] if m and m[1] == 'FC' and 'BANK 4     OK   52K' in screens[max(screens)] else [
        f"$CFFF {m and m[1]}, not FC, or no BANK 4 OK 52K:\n{screens[max(screens)]}"]




def xr_span():
    """--snapram's argument: xcount's entry and its end in the cartridge's extra banks' bank (build/cart8m-xr.lab)."""
    text = (BUILD / 'cart8m-xr.lab').read_text(encoding='latin-1') if (BUILD / 'cart8m-xr.lab').exists() else ''
    lab = {m[2]: m[1] for m in re.finditer(r'(?m)^00\t(\w{4})\t(XCOUNT|XC_X)$', text)}
    bank = re.search(r'-d:XRBK=(\d+)', text)
    return f"{bank[1] if bank else 0}:{lab.get('XCOUNT', '0')}:{lab.get('XC_X', '0')}"


# Each machine's real banks (design-every-bank.md 4.2's table): Atari's four, and the expansion's, 16K each. A select bit stuck
# (--xealias: bank 8 is bank 7) leaves three of the four. No walk: a PIA out, a 16K machine (no RAM at $7FFF).
XRCOUNT = {'d7-0': ('800', D7(0), 0, 1), 'd7-1': ('800', D7(1), 0, 1),
           # (its select dead is a 48K machine, whatever bank is in; Byrd's 800 Plus 256K: 15 banks, 0 main RAM; its high bits not decoded, by us)
           'd7-dead0': ('800', D7(1, '--axstuck', '0:0'), 0, 0), 'd7-dead1': ('800', D7(0, '--axstuck', '0:1'), 0, 0),
           'd7-byrd': ('800', D7(5, '--axbanks', '16'), 0, 15), '800-32k': ('800', ['--ram', '0x8000'], 0, 0), '800-16k': ('800', ['--ram', '0x4000'], 0, 0),
           '800': ('800', [], 0, 0), '800-52k': ('800', ['--ramc000'], 0, 0), 'axlon8': ('800', ['--axlon', 'cfff', '--axbanks', '8'], 0, 7),
           'axlon64': ('800', ['--axlon', 'cfff', '--axbanks', '64'], 0, 63), 'axlon256': ('800', ['--axlon', 'cfff', '--axbanks', '256'], 0, 255),
           'axlon-core': ('800', ['--axlon', 'core'], 0, 255), 'axlon-sel': ('800', ['--axlon', 'core', '--axstuck', '2:1'], 0, 127),
           'incog-sel': ('800', ['--incog', 'colleen-axlon', '--axstuck', '2:1'], 0, 31), 'incog-off': ('800', ['--incog', 'colleen'], 0, 0),
           'incog-on': ('800', ['--incog', 'colleen-axlon'], 0, 64), 'xl': ('xl', [], 0, 0), 'xl16k': ('xl', ['--ram', '0x4000'], 0, 0),
           'xl-nopia': ('xl', ['--nopia'], 0, 0), 'xe': ('xl', ['--xe'], 4, 0),
           'xe-alias': ('xl', ['--xe', '--xealias'], 3, 0),
           # a cell that keeps nothing is no bank (a dead bank's other values are not an expansion's 64), but Atari's four where
           # the window opens: four, their line's to call BAD (a bank not there, the bus random: the same); the window open with
           # bit 4 high: none (every value's one with bit 4 set is the same bank), the MMU's own test's to say
           'xe-gone': ('xl', ['--xe', '--xgone', '2'], 4, 0),
           'xe-dead': ('xl', ['--xe', *XDEAD(range(4))], 4, 0), 'xe-onedead': ('xl', ['--xe', *XDEAD([2])], 4, 0),
           'xe-pb4': ('xl', ['--xe', '--pbstuck', '4:0'], 0, 0),
           'rambo256': ('xl', ['--xram', 'rambo256'], 4, 8), 'rambo320': ('xl', ['--xram', 'rambo320'], 4, 12),
           'compy320': ('xl', ['--xram', 'compy320'], 4, 12), 'rambo576': ('xl', ['--xram', 'rambo576'], 4, 28),
           'compy576': ('xl', ['--xram', 'compy576'], 4, 28), 'meg1088': ('xl', ['--xram', 'meg1088'], 4, 60),
           'incog-xl': ('xl', ['--incog', 'xl1088'], 4, 60),
           # a Mosaic's 4K banks at $C000, whichever is in at the start, on a steady empty bus and on a random one, one board and three;
           # either select bit dead (four a board: no smaller one is made). A card at an XL/XE's $CFFF. Newell's 4 MB: all but main RAM's
           # $FF, bank 0 with them
           'mosaic': ('800', MOSAIC(0), 0, 4), 'mosaic-2': ('800', MOSAIC(2), 0, 4), 'mosaic-out': ('800', MOSAIC(255), 0, 4),
           **{f'mosaic-noise{n}': ('800', MOSAIC(255, *carttest.BUS800, '--seed', str(n)), 0, 4) for n in range(1, 5)},
           'mosaic-36': ('800', MOSAIC(0, '--axbanks', '36'), 0, 36), 'mosaic-0-sel': ('800', MOSAIC(0, '--axstuck', '0:0'), 0, 2),
           'mosaic-1-sel': ('800', MOSAIC(0, '--axstuck', '1:1'), 0, 2), '800-noise': ('800', carttest.BUS800, 0, 0),
           'xl-axlon': ('xl', ['--axlon', 'core'], 0, 255), 'xl-axlon8': ('xl', ['--axlon', 'cfff', '--axbanks', '8'], 0, 7),
           'xl-axlon-sel': ('xl', ['--axlon', 'core', '--axstuck', '2:1'], 0, 127), 'newell': ('xl', ['--xram', 'newell4128'], 4, 251)}
CHECKS.update({f'xr-count-{x}': ('diag-cart-8mbit.car', [a for a in OPM[k][1] if a not in NOPICK] + opt + [
    '--pick', 'START:7', '--kb', '21:7:0.1', '--bss', '0x340', '--peek', '0-2F', '--snapram', xr_span()],
    [('fn', 10, functools.partial(xr_count, x4, nxb, x not in ('xl16k', 'xl-nopia', '800-16k'), x.endswith('-sel'),
                                    k == '800' and x[:2] in ('d7', '80', 'mo') and x != '800-16k'))]) for x, (k, opt, x4, nxb) in XRCOUNT.items()})
CHECKS['xr-cfff-52k'] = ('diag-cart-8mbit.car', SUITE + ['--ramc000', '--bss', '0xCF00', '--peek', 'FF-FF'], [('fn', 30, xr_cfff)])
# Every known OS by its name (op-os-<its CRC32>).
CHECKS.update({f'op-os-{c}': (None, [], [('fn', 0, functools.partial(op_os, c))])
               for c in re.findall(r'^([0-9A-F]{8}) \w+ +(?:800|xl) ', '\n'.join(
                   lines_of(carttest.ROOT / 'src' / 'common' / 'roms.txt')), re.M)})
CHECKS.update({'op-row-regs': (None, [], [('fn', 0, op_row_regs)]),
               'op-line-index': (None, [], [('fn', 0, op_line_index)]),
               'op-vcount-bits': (None, [], [('fn', 0, op_vcount_bits)]),
               'op-mach': (None, [], [('fn', 0, op_mach)]),
               'op-pia-there': (None, [], [('fn', 0, op_pia_there)]),
               'op-800-os-unstable-all': (None, [], [('fn', 0, op_os_unsteady)]),
               'op-word-regs': (None, [], [('fn', 0, op_word_regs)]),
               'op-page-text': (None, [], [('fn', 0, op_page_text)]),
               'op-page-words': (None, [], [('fn', 0, op_page_words)]),
               'op-rows-asm': (None, [], [('fn', 0, op_rows_asm)]),
               'op-board-asm': (None, [], [('fn', 0, op_board_asm)]),
               'op-words-recorded': (None, [], [('fn', 0, op_words_recorded)])})


# ---------------------------------------------------------------------------
# The suite's board (the suite's plan, Task S2): op-suite-*. Its printer, board.asm, over screen.asm
# (build.py's rowproof: suite-<screen>, at $4000) runs with a real bank's waits, on the 6502 with
# ANTIC's cycles (cycles.py) where the colours or the lengths are judged.

class SuiteRun:
    """Bank img of the cartridge at $A000 and board screen's proof at $4000, all RAM; exact: ANTIC
    on the bus; screen None: the bank alone. log: (scan line, cycle, register, value) of COLPF2's, AUDC1's and CONSOL's writes."""
    BACK = 0x0600                           # (where a call returns to)

    def __init__(self, machine, screen='MENU', img='sysa', exact=False):
        import sim
        run = self

        class Machine(sim.Atari):
            def __setitem__(self, a, v):
                if a in (0xD018, 0xD201, 0xD01F):
                    an = run.antic
                    run.log.append((an.lines, an.x, a, v) if an else (0, 0, a, v))
                sim.Atari.__setitem__(self, a, v)
        self.log, self.antic, xl = [], None, machine == 'XL/XE'
        hw = self.hw = Machine(0xC000, None, False, xl, False, [])
        self.lab = {p[2]: int(p[1], 16) for f in [f'cart8m-{img}.lab'] + [f'rowproof/suite-{screen}.lab'] * bool(screen)
                    for p in map(str.split, lines_of(BUILD / f)) if len(p) == 3}
        for at, f in [(0xA000, f'cart8m-{img}.bin')] + [(0x4000, f'rowproof/suite-{screen}.bin')] * bool(screen):
            b = (BUILD / f).read_bytes()
            hw.ram[at:at + len(b)] = b
        if exact:
            import cycles
            hw.cycle_sink = lambda c: None
            self.antic = cycles.Antic(hw, 'xl' if xl else 'ras')
            self.mpu = cycles.CycleMPU(memory=hw, antic=self.antic)
        else:
            from py65.devices.mpu6502 import MPU
            self.mpu = MPU(memory=hw)
        hw.mpu = self.mpu
        self.put(SCRPG=0x30, DISPOK=1, VIDEOOK=1, MACHINE=xl, STACKOK=1, INOK=0)

    def put(self, **kw):
        for k, v in kw.items():
            self.hw.ram[self.lab[k]] = int(v)

    def call(self, name, a=0, x=0, y=0, vec=None, most=4_000_000):
        """The routine to its RTS (vec: its JMP (vec))."""
        m, back = self.mpu, self.BACK
        m.a, m.x, m.y, m.sp, m.pc, m.p = a & 255, x & 255, y & 255, 0xFD, self.lab[name], m.p & ~8 | 4
        self.hw.ram[0x1FE:0x200] = bytes(((back - 1) & 255, back - 1 >> 8))
        if vec:
            self.hw.ram[self.lab[vec]:self.lab[vec] + 2] = bytes((back & 255, back >> 8))
        n = 0
        while m.pc != back:
            m.step()
            n += 1
            if n > most:
                raise RuntimeError(f'{name}: no end')

    def page(self):
        ram = self.hw.ram
        text = {self.lab['ARB'] + 3: '>', self.lab['ARB'] + 2: '<', self.lab['ARB'] + 1: 'v', self.lab['ARB']: '^'}
        return [''.join(text.get(c, chr((c & 127) + 32)) for c in ram[0x3000 + 40 * r:0x3028 + 40 * r]).rstrip() for r in range(24)]

    def draw(self, screen, res):
        """The page with results res, as the suite will draw it; the 24 lines wanted, their colours."""
        machine, lab, t = '400/800 XL/XE'.split()[self.hw.xl], self.lab, mkrows.table()
        k, xk = 64 if self.hw.xl else 48, int(res.get('XK', 0))
        res = {'SIZE': f'{k + xk}K'} | res                  # (the start's count, before any screen; the board by its two bytes)
        self.put(RAMK=k, X4=0, NXB=xk // 16, XRU=4)
        self.hw.incog = (0x80 if self.hw.xl else 0x90) * bool(res.get('BOARD')) or None
        self.call('BPAGE', lab[f'BS_{screen}'])
        want, cols = mkrows.page(machine, res if len(res) == 1 else {'OWN': 'OK', **res}, screen), [0] * 24
        self.put(XNOFF=bool(res.get('BOARD')) and machine == '400/800')      # (lines 12 and 13's runtime parts)
        for r in mkrows.shown(machine, screen):
            if r['sym'] in res:
                sym, *a = str(res[r['sym']]).split(':')        # ('SYM:its bad bits:the bank', hex: mkrows.results_of)
                num = r['results'][sym][0]
                self.put(MTMP=int(a[0], 16) if a else int(sym) if sym.isdigit() else 0, XBV=int(a[1], 16) if a[1:] else 0)
                self.call('BLINE', num, lab[f"BD_{r['sym']}"])
        for n, k in mkrows.kinds(machine, res, screen).items():        # (a line of fields: red with any bad, else its last one's)
            cols[n] = int(t['colours'][k][1:], 16)
        kind = next((k for k in ('CART', 'MANY', 'FAULT', 'NOTALL', 'PASS') if want[0] and want[0].startswith(t['lines'][k].format(''))), None)
        if kind:
            num = {'PASS': 0, 'NOTALL': mkrows.NONE}.get(kind, mkrows.BAD)
            self.call('BVERD', lab[f'BV_{kind}'], num, lab[f'BV_{kind}'] >> 8)
            cols[0] = op_colour(num)
            if kind == 'FAULT':
                at, name = 0x3000 + len(t['lines']['FAULT'].format('')), want[0][len(t['lines']['FAULT'].format('')):]
                self.hw.ram[at:at + len(name)] = bytes(ord(c) - 32 for c in name)
                if self.hw.ram[lab['CUR']] | self.hw.ram[lab['CUR'] + 1] << 8 != at:
                    want[0] = 'CUR not at the name'
        if all(r['sym'] in res for r in mkrows.shown(machine, screen)):
            self.call('BKEYS', lab['BK_DONE'])
        return want, cols


def op_suite_text(screens, events, out):
    """Every screen as board.asm draws it: at work, and with every result of every row: the page is
    mkrows.page()'s, letter for letter; each line's colour in ROWCOL its result's, no other line's."""
    miss = []
    for machine, good in (('400/800', OP8), ('XL/XE', OPX)):
        for screen in (k for k in mkrows.table()['screens'] if k != 'DEAD'):
            r = SuiteRun(machine, screen)
            rows = mkrows.shown(machine, screen)
            all_ok = {x['sym']: good[x['sym']] for x in rows if x['sym'] in good} | {x['sym']: 'OK' for x in rows if x['sym'] not in good}
            all_ok['XK'] = '1024'       # (line 13's size; a bad bank's bits and its value with its result: lines 12 and 13's runtime parts)
            part = lambda x, sym: ':41' * ('{bits}' in x['results'][sym][1]) + ':E5' * ('{bank}' in x['results'][sym][1])
            runs = [{}, all_ok] + [{**all_ok, x['sym']: sym + part(x, sym)} for x in rows for sym in x['results']
                                   if machine in x['cant'].get(sym, machine) and sym not in x['deadonly'] and not (sym.isdigit() and int(sym) % 37 and int(sym) & int(sym) - 1)]
            runs += [{**all_ok, 'BOARD': 'INCOG', 'XRAM': 'NONE'}] * (machine == '400/800' and any(x['sym'] == 'XRAM' for x in rows))
            for res in runs:
                want, cols = r.draw(screen, res)
                got, at = r.page(), r.lab['ROWCOL']
                miss += [f'{machine} {screen} {res if len(res) < 2 else ""}: {g!r}, not {w!r}' for g, w in zip(got, want) if g != w.rstrip()]
                if list(r.hw.ram[at:at + 25]) != cols + [0]:
                    miss.append(f'{machine} {screen}: ROWCOL {r.hw.ram[at:at + 25].hex()}, not {bytes(cols).hex()}')
                if len(miss) > 12:
                    return miss
    return miss


def op_suite_rows(screens, events, out):
    """The colours on the picture: the menu's 24 lines, each row OK, neither and BAD in turn, in
    each wait of the suite (delay, vsync, waitrel with START held, hold: a result left alone for 6 s, the pews
    as a stuck control is dropped), the 6502 with ANTIC's cycles, NTSC and PAL (312 lines): the background of
    every scan line of every row is its result's, black where none: every look at the keys comes below the rows.
    (Not a tone's ends: a line or a few there, one frame, can have the colour of the row above; a pew's step one
    line.) hold's tenth of a second is six frames, PAL five."""
    import cycles
    try:
        return [m for n in (262, 312) for m in _suite_rows(cycles, n)]
    finally:
        cycles.LINES = 262


def _suite_rows(cycles, tv):
    cycles.LINES, miss = tv, []
    for machine in ('400/800', 'XL/XE'):
        for turn in range(3):
            r = SuiteRun(machine, img='menu', exact=True)
            res = {}
            for i, x in enumerate(mkrows.shown(machine, 'MENU')):
                kinds = [[s for s, v in x['results'].items() if lo <= v[0] < hi and machine in x['cant'].get(s, machine)]
                         for lo, hi in ((0, mkrows.NONE), (mkrows.NONE, mkrows.BAD), (mkrows.BAD, 128))]
                if kinds[(i + turn) % 3]:
                    res[x['sym']] = kinds[(i + turn) % 3][0]
            _, cols = r.draw('MENU', res)
            r.put(INOK=7)
            for wait in ('DELAY', 'VSYNC', 'WAITREL', 'HOLD', 'PEW'):
                r.log.clear()
                r.hw.presses = [(0, 1 << 40, 'CON', 1)] if wait == 'WAITREL' else []
                first = r.antic.lines
                if wait == 'DELAY':
                    r.call(wait, vec='RET2', y=6)
                elif wait == 'HOLD':
                    r.put(RCNT=60, HARMED=1, SLATCH=0)
                    r.hw.active = lambda k: []
                    r.call(wait, vec='RET1')
                    n, m = (r.antic.lines - first) / tv, 60 * (6 if tv == 262 else 5)
                    miss += [f'{tv} {machine} {turn} HOLD: {n:.1f} frames, not {m}'] * (abs(n - m) > 2)
                elif wait == 'VSYNC':
                    for _ in range(6):
                        r.call(wait)
                elif wait == 'PEW':
                    r.call(wait)
                else:
                    end = first + 6 * tv
                    r.hw.active = lambda k, a=r.hw.active: a(k) if r.antic.lines < end else []
                    r.call(wait)
                log, last, i, v, bad = r.log, r.antic.lines, 0, None, {}
                for ln in range(first, last):
                    while i < len(log) and log[i][:2] <= (ln, 22):      # (the first character shows from cycle 24)
                        if log[i][2] == 0xD018:
                            v = log[i][3]
                        i += 1
                    row = (ln % tv - 32) // 8
                    if first + tv <= ln < last - tv and 0 <= row < 24 and v != cols[row]:
                        bad.setdefault(row, []).append((ln % tv, v))
                bad = {k: b[0] for k, b in bad.items() if len(b) > (wait == 'PEW')}
                miss += [f'{tv} {machine} {turn} {wait}: row {k} at line {n}: {c}, not {cols[k]:02X}' for k, (n, c) in bad.items()]
    return miss[:20]


def op_suite_tones(screens, events, out):
    """delay keeps the tones' lengths: a long, a short and the lowest kind of bank 0's and 1's table, the text screen on and
    off, its note and its quiet within 1% and 3 lines of their 256-line units, the speaker a flip
    each 8 lines. The waits in milliseconds (WAITMS): hold's 20 tenths of a second before low RAM passes (98 ms each; after, six
    frames: op-suite-rows), test 2's click 30 ms.
    A tap in a note with no picture, ANTIC's VCOUNT standing still: kept (SLATCH). waitrel's
    time-out: 6 to 11 s, with the text screen and, by the CPU's cycles, with no ANTIC; and with nothing
    held it ends within 0.1 s and drops nothing, VCOUNT stuck in the middle of a run too."""
    miss = []
    for img in ('ram', 'sysa'):
        for dma in (0, 1):
            r = SuiteRun('400/800', None, img, True)
            r.call('SCR_ON')
            r.hw[0xD400] = 0x22 * dma
            ram, lab = r.hw.ram, r.lab
            r.antic._dmactl(0x22 * dma)
            for k in (0, 7, 10):
                a, (n, q) = r.antic.lines, (ram[lab[t] + k] for t in ('TT_LEN', 'TT_GAP'))
                r.log.clear()
                r.call('TONE', x=k, vec='RET1')
                on, off = (next(ln for ln, _, reg, v in r.log if reg == 0xD201 and v == w) for w in (0xA8, 0xA0))
                flips = sum(reg == 0xD01F and ln < off for ln, _, reg, _ in r.log)
                for what, got, lines in (('note', off - on, 256 * n), ('quiet', r.antic.lines - off, 256 * q)):
                    if abs(got - lines) > lines / 100 + 3:
                        miss.append(f'{img} dma {dma} kind {k}: its {what} {got} lines, not {lines}')
                if abs(flips - 32 * n) > n + 2:
                    miss.append(f'{img} dma {dma} kind {k}: {flips} flips, not {32 * n}')
    for img, name, ms, kw in (('sysa', 'HOLD', 1960, dict(vec='RET1')), ('syskb', 'CLICK', 30, {})):
        r = SuiteRun('400/800', None, img, True)
        r.put(STACKOK=0, RCNT=20)
        a = r.antic.lines
        try:
            r.call(name, most=400_000, **kw)
        except RuntimeError as e:
            miss.append(str(e))
            continue
        got, lines = r.antic.lines - a, ms * 15.734
        miss += [f'{name}: {got} lines, not {lines:.0f}'] * (abs(got - lines) > lines / 50 + 3)

    def still(vc):
        """Bank 1 with no ANTIC: VCOUNT vc for good, no wait at WSYNC; START down."""
        r = SuiteRun('400/800', None, 'sysa')
        r.call('SCR_ON')
        r.put(DISPOK=0, INOK=7)
        had = type(r.hw)
        r.hw.__class__ = type('Still', (had,), {'__getitem__': lambda s, a: vc if a == 0xD40B else had.__getitem__(s, a)})
        r.hw.presses = [(0, 1 << 40, 'CON', 1)]
        return r
    n = labels_of(BUILD / 'cart8m-sysa.lab')['WR_N']
    for vc in (0, 200):
        r = still(vc)
        r.call('DELAY', y=4, vec='RET2')
        miss += [f'VCOUNT {vc}: START down in a note, not seen'] * (not r.hw.ram[r.lab['SLATCH']] & 1)
    for vc in (0, 100, 200):
        r = still(vc)
        r.hw.presses = []
        r.put(DISPOK=1, INB=1)
        r.call('WAITREL')
        s = r.mpu.processorCycles / 1.79e6
        miss += [f'VCOUNT {vc}, nothing held: waitrel {s:.1f} s, INOK {r.hw.ram[r.lab["INOK"]]:02X}'] * (s > 0.1 or r.hw.ram[r.lab['INOK']] != 7)
    for what, unit in (('text screen', 15734), ('no ANTIC', 1.79e6)):
        t = []
        for k in (2, 6):
            if unit == 15734:
                r = SuiteRun('400/800', None, 'sysa', True)
                r.call('SCR_ON')
                r.antic._dmactl(0x22)
                r.put(INOK=7)
                r.hw.presses = [(0, 1 << 40, 'CON', 1)]
                at = lambda r=r: r.antic.lines
            else:
                r = still(200)
                r.hw.noantic = True             # (WSYNC holds nothing)
                at = lambda r=r: r.mpu.processorCycles
            r.put(AUTON=n - k)
            a = at()
            r.call('WAITREL')
            t.append(at() - a)
        s = (t[1] - t[0]) / 4 * n / unit
        miss += [f'waitrel, {what}: {s:.1f} s, not 6 to 11'] * (not 6 <= s <= 11)
    return miss[:20]


def op_suite_colours(screens, events, out):
    """No program of the suite writes hue 2 to 5 (orange, red, magenta) to a colour register but a
    fault's red, $34, and its flash, $38: every immediate stored to $D012-$D01A, the OS's shadows
    ($02C0-$02C8) or HOLDC, and the tone table's. (Test 7's own pictures are drawn from tables.)
    It sees a load right before its store and no other: not a colour from any other table, nor a
    fault's red where there is no fault (op-suite-work: the border's, in a good run)."""
    import build
    miss = []
    for name in build.CODEIMGS:
        for lst in sorted(BUILD.glob(f'{name}.*lst')):
            lab = {p[2]: int(p[1], 16) for p in map(str.split, lines_of(lst.with_suffix('.lab'))) if len(p) == 3}
            b = lst.with_suffix('.bin').read_bytes()
            hold = lab.get('HOLDC', 0)
            regs = {*range(0xD012, 0xD01B), *range(0x2C0, 0x2C9), hold}
            for i in range(len(b) - 4):
                if b[i] in (0xA9, 0xA2, 0xA0) and b[i + 2] == {0xA9: 0x8D, 0xA2: 0x8E, 0xA0: 0x8C}[b[i]] and b[i + 3] | b[i + 4] << 8 in regs \
                        and 2 <= b[i + 1] >> 4 <= 5 and b[i + 1] not in (0x34, 0x38):
                    miss.append(f'{lst.stem}: ${b[i + 1]:02X} to ${b[i + 3] | b[i + 4] << 8:04X}')
            if 'TT_COL' in lab and 'TT_LEN' in lab:
                m = re.search(r'(?m)^\s*\d+\s+' + f"{lab['TT_COL']:04X}" + r'((?: [0-9A-F]{2})+)', lst.read_text(encoding='latin-1'))
                miss += [f'{lst.stem}: the tone table: {v}' for v in (m[1].split() if m else ['not found']) if v[0] in '2345' and v not in ('34', '38')]
    return miss[:20]


def op_suite_work(t0, last, screens, events, out):
    """The border of a good machine's suite, from t0 s to the end, or to test 7's pictures: at work $84, a pass green, the
    menu and a flash's gap black, nothing else; and it was at work, and the run got to last, a line
    of its last screen (a program that hangs is blue for ever)."""
    t1 = min((t for t, s in screens.items() if '#7#' in s), default=1e9)
    seen = {v for ln, r, v in events if r == 0xD01A and t0 * LPS <= ln < (t1 - 1) * LPS}
    return [f'the border: {", ".join(f"${v:02X}" for v in sorted(seen))}'] * (not 0x84 in seen or bool(seen - {0x84, 0xC8, 0xCC, 0x00})) \
        + [f'never at {last!r}'] * (not any(re.search(last, t, re.M) for t in screens.values()))


def op_suite_page(machine, screens, events, out):
    """Every screen of the suite: no title line (row 0 the verdict's or empty, never an inverse bar), a name or keys on row 22
    or 23; the menu's row 23, and row 22 of every other page of the board, ends with the machine and its RAM; no FOUND line, no CHAR ROM
    line, and no chip named but on the menu, at any look. (The run's final screen, printed under the last look, is another moment's.)"""
    miss, n, menus, part = [], 0, 0, None
    for t, sc in sorted(screens.items()):
        rows = [ln for ln in sc.split('--- final screen')[0].splitlines() if re.match(r'[ \d]\d\|', ln)]
        keys = {ln[:2]: ln[3:] for ln in rows if ln[:2] in ('22', '23')}
        if not keys or re.search(r' V[\d.]+$', keys.get('22', '')) or any(ln.startswith(' 0|#7#') for ln in rows):
            continue                    # (no screen, a page being drawn, the dead test, test 7's own pictures)
        n, chips = n + 1, r'|(PIA|GTIA|POKEY|ANTIC) BAD'
        miss += [f'{t} s: a title bar: {ln!r}' for ln in rows if re.match(r' 0\|#', ln)]
        menu = keys.get('23', '').startswith(mkrows.table()['lines']['PICK'][:8])
        if menu or re.search(r'^21\|.* (RAM TEST|TEST \d: \w+)$', sc, re.M):     # (the board's: the menu, and a test's page with its name on row 21)
            menus, chips, at = menus + menu, '' if menu else chips, '23' if menu else '22'
            whole = re.search(rf' {re.escape(machine)} \d+K$', keys.get(at, ''))
            if part and not (whole and keys[at].startswith(part[0])):
                miss.append(part[1])
            part = None if whole else (keys.get(at, ''), f"{t} s: {keys.get(at)!r}: no {machine} and its RAM")     # (a look as the row
            #   is drawn: its beginning, and the next look has it all)
        elif keys.get('22', '').rstrip().endswith('#menu'):     # (the old menu, the boot disk's and the 16k system tape's: the machine at its row's left)
            menus += 1
            miss += [f"{t} s: {keys['22']!r}: no {machine}"] * (not keys['22'].startswith(machine + ' '))
        miss += [f'{t} s: {ln!r}' for ln in rows if re.search(r'FOUND: |CHAR ROM|DEAD TEST|\((PIA|GTIA|POKEY)\)' + chips, ln, re.I)]
    miss += [part[1]] if part else []
    return miss[:8] + ['no screen of the suite'] * (n < 5) + ['no menu'] * (not menus)


def op_suite_rowcol(labs, screens, events, out):
    """The write log (sim.py --ramlog 0380-03BF): after the start only screen.asm's scr_on, board.asm
    and the tests that put a byte's old value back (low RAM's march) write the 64 bytes
    PAINT can read; and scr_on did. labs: {bank: its .lab}."""
    miss, cleared = [], False
    for m in re.finditer(r'(?m)^ram write: (-?\d+) ([0-9A-F]{4}) (\d+)$', out):
        bank, pc = int(m[1]), int(m[2], 16)
        where = [n for f in labs.get(bank, ()) for n, d in ROWCOL_OK.items() if labels_of(BUILD / f).get(n, -9) + d == pc]
        cleared |= 'SO_RC' in where
        if not where:
            miss.append(f'bank {bank} ${pc:04X}: {m[3]} writes')
    return miss[:12] + ['scr_on never cleared it'] * (not cleared)


# (label: its store's offset. scr_on's clear; low RAM's march, boot.asm, and its putting the byte back;
# board.asm's one, bline's and bverd's)
ROWCOL_OK = {'SO_RC': 0, 'LR_PAT': 3, 'LR_OK': 6, 'BL_S': 1}       # (bl_s: bline's one store, after a field's rule)


CARTLABS = {0: ('cart8m-ram.lab', 'cart8m-ram.s2.lab'), 1: ('cart8m-sysa.lab',), 2: ('cart8m-sysb.lab',),
            chipbank(): ('cart8m-syskb.lab',), sysbank(): ('cart8m-sysc.lab',), (sysbank() or 0) + 1: ('cart8m-xr.lab',), (sysbank() or 0) + 2: ('cart8m-menu.lab',)}     # (the build's numbers)
CHECKS.update({
    'op-suite-text': (None, [], [('fn', 0, op_suite_text)]),
    'op-suite-rows': (None, [], [('fn', 0, op_suite_rows)]),
    'op-suite-tones': (None, [], [('fn', 0, op_suite_tones)]),
    'op-suite-colours': (None, [], [('fn', 0, op_suite_colours)]),
    **{f'op-suite-work{x}': ('diag-cart-8mbit.car', m + SUITE + ['--auto', '--ramlog', '0380-03BF', '--kb', '2B:145,2B:155'],     # (Y: --auto can't read page 2's question)
                             [('fn', 170, functools.partial(op_suite_work, 1, '^ 0.PASS')),
                              ('fn', 170, functools.partial(op_suite_page, 'XL/XE' if x else '400/800')),
                              ('fn', 170, functools.partial(op_suite_rowcol, CARTLABS))])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'op-suite-work-{k}': (f, m + ['--auto', '--ramlog', '0380-03BF'],
                              [('fn', t, functools.partial(op_suite_work, 0, last)),
                               ('fn', t, functools.partial(op_suite_rowcol, {-1: labs}))])
       for k, f, m, t, last, labs in (('16k', 'diag-16k-01-ram.cas', [], 60, '^23.T/SELECT', ('diag-16k-01-ram.lab', 'diag-16k-01-ram.s2.lab')),
                                ('8k', 'diag-8k-04-ports.cas', [], 130, 'TEST 5 PASS', ('diag-8k-04-ports.lab', 'diag-8k-04-ports.p1.lab')),
                                ('32k', 'diag-32k-xl-xe.cas', XL3, 110, '^ 0.#7#video', ('diag-32k-xl-xe.lab', 'diag-32k-xl-xe.s2.lab', 'diag-32k-xl-xe.sys.lab')))}})


# The machine and the chips' results in the suite (the suite's plan, Task S3).
PIAWRITE = re.compile(r'^pia write: bank (\d+|off) \$([0-9A-F]{4}) \$([0-9A-F]{4}): (\d+), '
                      r'seconds ([\d,]*)$', re.M)      # (sim.py --pialog's lines)


def op_suite_mach(xl, labs, screens, events, out):
    """MACHINE (BSS $23, the check's --peek 23-23) is the machine's with a bad PIA; and $D301 is
    written by the PIA's own probe alone, P_PIAF (sim.py --pialog), on every bank: labs, as
    op_suite_rowcol's."""
    m, miss, probe = re.search(r'(?m)^BSS \$\w+ \+23: (\w\w)', out), [], 0
    if not m or bool(int(m[1], 16)) != xl:
        miss.append(f'MACHINE {m and m[1]}: not {"XL/XE" if xl else "400/800"}')
    for b, pc, reg, n, secs in PIAWRITE.findall(out):
        if reg != 'D301':
            continue
        at = [x for f in labs.get(int(b) if b.isdigit() else -1, ()) for x in site_of(code_labels(labels_of(BUILD / f)), int(pc, 16))]
        if any('P_PIAF' in x for x in at):
            probe += 1
        else:
            miss.append(f'bank {b} ${pc} ({", ".join(at)}) wrote $D301, {n} times, seconds {secs}')
    return miss[:8]


def dtres(**kw):
    """DTRES's 16 bytes as sim.py's --dtres takes them: every row OK but kw's, by their results' names, or a number;
    the MMU's, where given, after a colon (its own place: DT_MMU)."""
    rows = {r['sym']: r for r in mkrows.table()['rows']}
    num = lambda k, v: v if isinstance(v, int) else rows[k]['results'][v][0]
    b = bytearray(14) + b'\xFF\xFF'      # (BANK 4 and BASIC: not run, as the dead test hands them)
    for k, v in kw.items():
        if k != 'MMU':
            b[14 if k == 'B4' else DTAT[k]] = num(k, v)
    return b.hex() + (f":{num('MMU', kw['MMU']):02X}" if 'MMU' in kw else '')


DTROW = {'PIA': 0, 'ANTIC': 11, 'GTIA': 12, 'POKEY': 13}        # (rows.txt's order: op-suite-dtnums)


def op_suite_dtres(want, screens, events, out):
    """DTRES at the end (the check's --bss 0x0340 --peek 0-D): the four chips' numbers are want's
    ({chip: its result's name}, OK the rest)."""
    m = re.search(r'(?m)^BSS \$0340 \+00:((?: \w\w)+)', out)
    if not m:
        return ['no peek of $0340']
    got, exp = bytes.fromhex(m[1]), bytes.fromhex(dtres(**want))
    return [f'{k}: {got[i]}, not {exp[i]} ({want.get(k, "OK")})' for k, i in DTROW.items() if got[i] != exp[i]]


def op_suite_piabad(screens, events, out):
    """chipchk with the PIA bad at bank 0's boot alone (PIABAD 1, a PIA that answers now): DTRES's row
    turns BAD (REGISTERS); found bad here alone: PIABAD turns 1 too."""
    miss, want = [], bytes.fromhex(dtres(PIA='REGS'))[0]
    for was, pia in ((1, True), (0, False), (0, True)):
        r = SuiteRun('XL/XE', None, 'syskb')
        r.put(PIABAD=was)
        r.hw.nopia = not pia
        r.hw.ram[0x340:0x350] = bytes(16)
        r.call('CHIPCHK')
        got = r.hw.ram[0x340], r.hw.ram[r.lab['PIABAD']]
        exp = (want, 1) if was or not pia else (0, 0)
        if got != exp:
            miss.append(f'PIABAD {was}, the PIA {"answers" if pia else "out"}: DTRES {got[0]}, PIABAD {got[1]}, not {exp}')
    return miss


def op_suite_dtnums(screens, events, out):
    """vars.asm's DT_* numbers are rows.txt's: the rows' places (build/rows.asm's ROW_*, but the MMU's, which has its own: mkrows.py's
    AT, and the rows after it one down: page.asm's pg_on); the results'
    numbers it only includes (build/results.asm)."""
    asm = {m[1]: int(m[2]) for m in re.finditer(r'(?m)^(\w+)\s*= (\d+)\b', '\n'.join(lines_of(BUILD / 'rows.asm')))}
    var = '\n'.join(lines_of(carttest.ROOT / 'src' / 'common' / 'vars.asm'))
    row = {m[1]: int(m[2]) for m in re.finditer(r'(?m)^DT_(\w+)\s*= DTRES\+(\d+)', var)}
    at = {k: n for n, k in enumerate(k[4:] for k, v in sorted(asm.items(), key=lambda kv: kv[1]) if k[:4] == 'ROW_' and k[4:] not in mkrows.AT)} | mkrows.AT
    return [f'DT_{k}: {row.get(k)}, not {at[k]}' for k in (*DTROW, 'MMU') if row.get(k) != at[k]] + \
        ['a result number written out in vars.asm'] * bool(re.search(r'(?m)^(DR|RS)_\w+\s*=', var))


PIAOUT = {'none': ['--nopia'], 'dead': ['--piadead'], 'a0-0': ['--piaa0', '0'], 'a0-1': ['--piaa0', '1'],
          'a1-0': ['--piaa1', '0'], 'a1-1': ['--piaa1', '1']}
T32LABS = {-1: ('diag-32k-xl-xe.lab', 'diag-32k-xl-xe.s2.lab', 'diag-32k-xl-xe.sys.lab')}
DTPEEK = ['--bss', '0x0340', '--peek', '0-D']
CHECKS.update({
    'op-suite-dtnums': (None, [], [('fn', 0, op_suite_dtnums)]),
    'op-suite-piabad': (None, [], [('fn', 0, op_suite_piabad)]),
    # the PIA out every way, from power-on: the cartridge's suite and the 32K tape
    **{f'op-suite-mach-{i}-{x}-{p}': (f, m + start + ['--auto', '--pialog', '--bss', bss, '--peek', '23-23'] + opt,
                                      [('fn', t, functools.partial(op_suite_page, 'XL/XE' if x == 'xl' else '400/800')),
                                       ('fn', t, functools.partial(op_suite_mach, x == 'xl', labs))]
                                      + [carttest.pb_safe(0, t)] * (x == 'xl'))
       for i, f, start, bss, labs, t in (('cart', 'diag-cart-8mbit.car', SUITE, '0x0800', CARTLABS, 110),
                                         ('tape', 'diag-32k-xl-xe.cas', [], hex(carttest.imgbss('diag-32k-xl-xe')), T32LABS, 90))
       for x, m in (('xl', XL3), ('800', [])) for p, opt in PIAOUT.items()},
    # what a tape's boot leaves in DTRES, each chip bad (its 8K start part's too)
    **{f'op-suite-dtres-{i}-{k}': (f, DTPEEK + opt, [('fn', 12, functools.partial(op_suite_dtres, want))])
       for i, f in (('32k', 'diag-32k-xl-xe.cas'), ('8k', 'diag-8k-04-ports.cas'))
       for k, opt, want in (('good', [], {}), ('pia', ['--piaa0', '0'], {'PIA': 'REGS'}), ('nopia', ['--nopia'], {'PIA': 'REGS'}),
                            ('antic', ['--vcountstuck', '0'], {'ANTIC': 'VCOUNT'}), ('gtia', ['--nogtia'], {'GTIA': 'GONE'}),
                            ('pokey', ['--pokeyt2dead'], {'POKEY': 'P04'}))},
    # the cartridge: the dead test's numbers stay, and the suite's probe turns an OK into BAD, nothing else
    **{f'op-suite-dtres-cart-{k}': ('diag-cart-8mbit.car', DTPEEK + SUITE + ['--dtres', dtres(**given)] + opt,
                                    [('fn', 40, functools.partial(op_suite_dtres, want))])
       for k, given, opt, want in (
           ('good', {}, [], {}),
           ('cant', {'PIA': 28}, ['--piaa0', '0'], {'PIA': 28}),       # (a CAN'T TEST stays one)
           ('kept', {'PIA': 'SELECT', 'GTIA': 'PAL', 'POKEY': 'P06', 'ANTIC': 'VCOUNT'}, ['--piaa0', '0'],
            {'PIA': 'SELECT', 'GTIA': 'PAL', 'POKEY': 'P06', 'ANTIC': 'VCOUNT'}),
           ('pia', {}, ['--piaa0', '0'], {'PIA': 'REGS'}), ('antic', {}, ['--vcountstuck', '0'], {'ANTIC': 'VCOUNT'}),
           ('gtia', {}, ['--gtiadead'], {'GTIA': 'COLL'}), ('random', {}, ['--pokeydead'], {'POKEY': 'P01'}),
           ('nopokey', {}, ['--nopokey'], {'POKEY': 'GONE'}), ('timer4', {}, ['--pokeyt4dead'], {'POKEY': 'P08'}))},
    # A chip that dies after the dead test, on a random bus (BUS800, a real 800's; XE3's own): out from just before chipchk
    # (test 2's bank at 21.13 s, 27.16 s, measured; earlier a random key or console key skips the RAM test), GTIA past inboot, so
    # there is a picture still. Its probe never takes the bus for the chip (ruling R56: one read each way passed 1 time in 256, seed 145):
    # DTRES has it BAD and no other chip, and the menu says so.
    **{f'op-suite-late-{p}-{b}-s{n}': ('diag-cart-8mbit.car', DTPEEK + bus + GO8M + [f'--no{p}at', str(at), '--seed', str(n),
                                                                                     '--on', 'CARTRIDGE  OK@1', key, '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.1'],
                                       [('fn', 150, functools.partial(dt_is, p.upper(), sym)), ever(line, 150)])
       for p, sym, key, line in (('gtia', None, 'KB:21', r'^ 9\|GTIA       BAD: '), ('pokey', 'GONE', 'CON:START', r'^10\|POKEY      BAD: NOT THERE'))
       for b, bus, at in (('800', BUS800, 21.12), ('xe', XE3, 27.15)) for n in (1, 2, 3, 4, *[145] * (p == 'gtia'))},
    # the dead test's four BAD, all named on the menu, on no test's page
    'op-suite-badchips': ('diag-cart-8mbit.car', SUITE + ['--dtres', dtres(PIA='SELECT', GTIA='PAL', POKEY='P06', ANTIC='VCOUNT'), '--auto', '--kb', '2B:145,2B:155'],
                          [('fn', 170, functools.partial(op_suite_page, '400/800')), (170, ' 0|MANY FAULTS: CHECK THE POWER SUPPLY\n'),
                           (170, 'TEST 4 NOT TESTED'), (170, '!TEST 4 PASS')])})


# The suite's RAM test on the board (the suite's plan, Task S4): one page, running and finished.
RAMROWS = {r['sym']: r['line'] for r in mkrows.shown('XL/XE', 'RAM')} if (BUILD / 'rows.json').exists() else {}


def board_looks(title, screens):
    """[(seconds, the 24 rows)] of the suite's screen title (the name at the right of its keys' row, 22; the menu: its PICK
    line on row 23; the dead test's: its version there), its arrows as rows.txt has them: from its
    first to the next screen's or the end, the page there or not. The last run of it, if there are more."""
    t = mkrows.table()
    mark = ((lambda p: p[22].endswith(' V' + t['version'])) if title.startswith('DEAD') else
            (lambda p: p[23].startswith(t['lines']['PICK'][:8])) if title == 'MENU' else (lambda p: title.strip() in p[21][19:]))
    seen, on = [], False
    for at, sc in sorted(screens.items()):
        rows = {int(m[1]): m[2].rstrip() for m in re.finditer(r'(?m)^([ \d]\d)\|(.*)$', sc)}
        p = [re.sub(r'(START/)[\]~]=', r'\1>=', re.sub(r'(SELECT/)[\[~]=', r'\1<=', rows.get(n, ''))) for n in range(24)]
        if p[22] or p[23]:
            seen, on = seen if on else [] if mark(p) else seen, mark(p)
        if on:
            seen.append((at, p))
    return [(at, [re.sub(r'(SELECT/)[~<](=TONES  F/OPTION/)~(=FLASH)', r'\1v\2^\3', r) for r in p]) for at, p in seen]      # (bank 0's font: every arrow reads ~)


def board_still(seen, done, late=()):
    """The page holds still: every look of board_looks' has TESTING or the verdict on line 0, never blank (but in the one look between the two, the
    verdict being written: the next look has it); at work
    one line in one look may be blank (its own redraw), no more in the whole run (late: lines not there from the start, the finished
    page's keys, 23, too: blank till first seen); from the verdict on every look is done, the finished page."""
    miss, up, blank, over = [], set(range(23)) - {*late}, [], False
    for i, (t, p) in enumerate(seen):
        first, over = not over, over or p[0] == done[0]
        if p[0] not in ('TESTING', done[0]):
            if p[0] or [q[0] for _, q in seen[max(i - 1, 0):i + 2:2]] != ['TESTING', done[0]]:
                miss.append(f'{t} s, no page: {p[0]!r}')
        elif over:      # (the keys follow the verdict in the same millisecond: the look that has the verdict first may be before
            miss += [f'{t} s, finished, line {n}: {g!r}, not {w!r}' for n, (g, w) in enumerate(zip(p, done))   # them, or in one)
                     if g != w and not (first and n >= 21 and (not g or not g[:19].strip() or w.startswith(g)))]
        else:
            blank += [f'{t} s, line {n} blank' for n in sorted(up) if i and done[n] and not p[n]]
        up |= {n for n in range(24) if p[n]}
    return miss + blank * (len(blank) > 1)


def row_done(r, text):
    """Row r has its result in its line's text: its field's columns, or the whole line's after the name."""
    f = r['field']
    return bool(text[f[1] + len(f[0]) + 1:f[1] + mkrows.flen(r)].strip() if f else text[11:].strip())


def op_suite_ram(machine, res, own, screens, events, out):
    """Every look at the RAM test, from its first to its last, is mkrows.page()'s with the rows done so far
    (res: {row: result}, all of them at the end), a row done staying done, letter for letter, but for its own drawing: own['HELD'] on row 21 at work and
    own, {line: text}, at the end. It was seen at work before BANK 1 was done, half way, and finished. The border is $84 while
    it works, then the verdict's: green, red or yellow; ROWCOL at the end has each row's colour (--peek 0-18 of it)."""
    phases, work, end, had, part = set(), [], None, set(), []
    full = mkrows.page(machine, res, 'RAM')
    seen = board_looks('RAM TEST', screens)
    miss = board_still(seen, [own.get(n, w.rstrip()) for n, w in enumerate(full)], [n for n in own if n != 'HELD'])
    for t, rows in seen:
        if rows[0] != 'TESTING':
            end = end or (t, rows[0])
            continue
        prog = re.fullmatch(r'(EXP\. RAM)   (?:WRITE|READ ) \d+ OF \d+', rows[13])      # (line 13 at work in an expansion: its name alone)
        rows = rows[:13] + [prog[1]] + rows[14:] if prog else rows
        done = {r['sym']: res[r['sym']] for r in mkrows.shown(machine, 'RAM') if row_done(r, rows[r['line']])}
        want = [w.rstrip() for w in mkrows.page(machine, done | {k: res[k] for k in ('XK', 'BOARD', 'SIZE') if k in res}, 'RAM')]
        work.append(t)
        phases.add('start' if 'B1' not in done else 'half way')
        if 'half way' in phases or rows[21].startswith('H'):        # (drawn right after the page, over the name's row)
            want[21] = own.get('HELD', '').ljust(32)[:32] + want[21][32:]
        miss += [f'{t} s, row {i}: {g!r}, not {w!r}' for i, (g, w) in enumerate(zip(rows, want)) if not w.startswith(g)]
        part += [f'{t} s, row {i} half written: {g!r}' for i, (g, w) in enumerate(zip(rows, want)) if g != w and w.startswith(g)]
        miss += [f'{t} s: gone again: {k}' for k in sorted(had - done.keys())]
        had |= done.keys()
    miss += part * (len(part) > 1)       # (a line caught as it is written, blank or to a column: one look of one line in a run, as board_still's)
    miss += [f'never seen: {k}' for k in ('start', 'half way') if k not in phases] + ['never finished'] * (not end)
    miss += d7_wrong(machine != 'XL/XE' and not res.get('BOARD') and '\nd7xx: ' in out, out)      # ($D7FF: its 0 last; never on an XL/XE or an Incognito)
    if not work or not end:
        return miss[:12]
    seen = {v for ln, r, v in events if r == 0xD01A and work[0] * LPS <= ln < work[-1] * LPS}
    miss += [f'at work the border: ${v:02X}' for v in sorted(seen - {0x84})]
    want = {'PASS': 0xC8, 'NOT ALL TESTED': 0x1C}.get(full[0], 0x34)
    after = {v for ln, r, v in events if r == 0xD01A and work[-1] * LPS < ln < (end[0] + 12) * LPS} - {0x84, 0}
    miss += [f'finished: the border {", ".join(f"${v:02X}" for v in sorted(after))}, not ${want:02X}'] * (after - {want, want + 4} != set() or want not in after)
    rows = {n: int(mkrows.table()['colours'][k][1:], 16) for n, k in mkrows.kinds(machine, res, 'RAM').items()}
    rows[0] = op_colour({'PASS': 0, 'NOT ALL TESTED': mkrows.NONE}.get(full[0], mkrows.BAD))
    m = re.search(r'(?m)^BSS \$0384 \+00:((?: \w\w)+)', out)
    got = list(bytes.fromhex(m[1])) if m else []
    if got != [rows.get(i, 0) for i in range(24)] + [0]:
        miss.append(f'the rows\' colours {bytes(got).hex(" ")}, not {bytes(rows.get(i, 0) for i in range(24)).hex(" ")}')
    return miss[:12]


def op_suite_ramkept(given, want, screens, events, out):
    """DTRES's and DTMASK's RAM rows at the end (--bss 0x0340 --peek 0-1D): want {row: (its result's name, its
    mask)}, no name = not run, $FF: a result handed over never better, a new fault added."""
    m = re.search(r'(?m)^BSS \$0340 \+00:((?: \w\w)+)', out)
    if not m:
        return ['no peek of $0340']
    b, at = bytes.fromhex(m[1]), {'ZP': 1, 'STACK': 2, 'B1': 3, 'B2': 4, 'B3': 5, 'B4': 14, 'B58': 31}
    rows = {r['sym']: r['results'] for r in mkrows.table()['rows']}
    miss = []
    for k, (sym, mask) in want.items():
        num = rows[k][str(sym)][0] if sym else 0xFF
        if b[at[k]] != num or mask and b[0x0F + at[k]] != mask:
            miss.append(f'{k}: {b[at[k]]} mask ${b[0x0F + at[k]]:02X}, not {num} ${mask:02X}')
    return miss


RAMOK = dict.fromkeys(('ZP', 'STACK', 'B1', 'B2', 'B3'), 'OK')


def ramx(xl, res):
    """The RAM test's lines 7, 12 and 13 where a check names none: an XL/XE's MMU good, no extra bank; with BANK 4 CAN'T TEST for
    the PIA (CANT), all three the same."""
    k = 'CANT' if res.get('B4') == 'CANT' else None
    return ({'MMU': k or 'OK'} if xl else {}) | {'B58': k or 'NONE', 'XRAM': k or 'NONE'}


def ramsize(opt):
    """The machine's total, row 22's (Mike, v0.16.36: the machine on the RAM test's screen too), from the simulator's options alone:
    the RAM below the cartridge and under it, an XL/XE's under the OS, 52K's 4K, and every extra bank. (A check with a fault that
    takes RAM from the count gives its own SIZE: a ROM that stays in, no four banks, a bank gone, the RAM under the OS bad.)"""
    if 'mosaic' in opt:
        return f"{48 + 4 * int(opt[opt.index('--axbanks') + 1] if '--axbanks' in opt else 4)}K"
    val, xl = lambda k, d: opt[opt.index(k) + 1] if k in opt else d, bool({'--xl', '--xe', '--xegs'} & {*opt})
    k = min([int(val('--ram', '0xC000'), 0)] + [int(h.split('-')[0], 16) for i, h in enumerate(opt) if opt[i - 1] == '--hole']) >> 10
    k += (k == 48 and xl and '--nopia' not in opt) * 16 + 4 * ('--ramc000' in opt) + 64 * ('--xe' in opt)
    k += {'core': 255, 'cfff': int(val('--axbanks', 256)) - 1, 'd7xx': int(val('--axbanks', 2)) - 1}.get(val('--axlon', ''), 0) * 16
    return f"{k + {'colleen-axlon': 1024, 'xl1088': 1024}.get(val('--incog', ''), 0) + int(re.sub('[a-z]+', '', val('--xram', '64'))) - 64}K"


# The extra banks' value for the simulator's bank n of an expansion (xr.asm: the highest of a bank's values): an Incognito's
# or an Axlon-type card's the register's byte, a port B board's its bank bits with every other bit high but 4
XV = lambda bits, n: f'{0xEF & ~sum(1 << b for b in bits) | sum((n >> i & 1) << b for i, b in enumerate(reversed(bits))):02X}'
XMEG = (7, 6, 5, 3, 2, 1)       # (sim.py's XRAM: the 1088K's bank bits, high to low)
XEGS3 = ['--xl', '--xegs', '--osrom', '@D50260D1']      # (an XE Game System: its 32K chip)
RAMNEW = '000000' + 'FF' * 8 + '000000FFFF'       # (DTRES: ZERO PAGE, STACK and the chips good, no other row run)
RAMPEEK = ['--bss', '0x0384', '--peek', '0-18']
BANKAT = {1: r' 2\|.*BANK 1 ', 2: r' 3\|BANK 2     ', 3: r' 4\|BANK 3     '}      # (a bank's place on the board: 1 is line 2's last field)
# BANK 2's line where the RAM test itself finds the self-test in its place (an image with no dead test: the MMU's test comes after
# bank 2's): red till the MMU's line is known, then CAN'T TEST, and the verdict the MMU's (ramrow.asm's rr_d, asked again by ramdone)
# An extra bank that isn't there on a random bus (the fault core's "One extra bank"): BANKS 5-8's own fault, never the MMU's
CHECKS['op-suite-ram-xe-gone'] = ('diag-cart-8mbit.car', ['--xe', *XL3[1:]] + SUITE + ['--xgone', '2'], [
    ever(r"^ 0\|FAULT: BANKS 5-8\n[\s\S]*^ 7\|MMU        OK\n[\s\S]*^12\|BANKS 5-8  BAD: BANK 7 BITS 01234567\n", 40)])
# The RAM test's page while the extra banks' bank is in: its font has the keys' arrows too (a solid block up to v0.16.39)
CHECKS['op-suite-ram-x-font'] = ('diag-cart-8mbit.car', SUITE + SFONT + ['--incog', 'colleen-axlon'], [('out', '!font:', 44), (44, 'EXP. RAM   OK   1024K')])
CHECKS['op-suite-ram-mmu-self-late'] = ('diag-cart-8mbit.car', XL3 + SUITE + ['--mmufight', 'self'], [
    ever(r"^ 0\|FAULT: MMU\n[\s\S]*^ 3\|BANK 2     CAN'T TEST\n[\s\S]*^ 7\|MMU        BAD: SELF-TEST AND RAM\n", 30),
    never(r"^ 0\|FAULT: BANK 2", 30)])
CHECKS.update({
    **{f'op-suite-ram-{k}': ('diag-cart-8mbit.car', m + SUITE + RAMPEEK + opt,
                             [('fn', t, functools.partial(op_suite_ram, 'XL/XE' if m else '400/800', {**RAMOK, **ramx(m, res), 'SIZE': ramsize(m + opt), **res}, own))])
       for k, m, opt, t, res, own in (
           ('good-xl', XL3, [], 40, {'B4': 'OK'}, {}),
           ('good-800', [], [], 30, {'B4': 'NONE'}, {}),
           ('130xe', ['--xe', *XL3[1:]], [], 32, {'B4': 'OK', 'B58': 'OK'}, {}),
           # every extra bank (Mike, 2026-12-28: three lines). An 800's RAM at $C000 is its BANK 4; an Incognito's 1 MB and an
           # Axlon-type card's banks the expansion's, 16K each; off in the Incognito's set-up: said so, grey
           ('x-52k', [], ['--ramc000'], 30, {'B4': '52K'}, {}),
           ('x-incog-on', [], ['--incog', 'colleen-axlon'], 44, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '1024', 'BOARD': 'INCOG'}, {}),
           ('x-incog-off', [], ['--incog', 'colleen'], 30, {'B4': 'NONE', 'XRAM': 'NONE', 'BOARD': 'INCOG'}, {}),
           ('x-axlon8', [], ['--axlon', 'cfff', '--axbanks', '8'], 30, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '112'}, {}),
           # a bit of one bank: the bank's value and the bit; of two banks: the first found, the highest, and a +
           ('x-incog-bit', [], ['--incog', 'colleen-axlon', '--stuck', 'x37:5:1'], 42, {'B4': 'NONE', 'XRAM': 'BAD:10:E5', 'XK': '1024', 'BOARD': 'INCOG'},
            {16: 'FIRST $4000  WROTE $A5  READ $B5', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('x-axlon-two', [], ['--axlon', 'cfff', '--axbanks', '8', '--stuck', 'x3:1:0', '--stuck', 'x3:7:0', '--stuck', 'x5:2:1'], 30,
            {'B4': 'NONE', 'XRAM': 'MORE:02:FD', 'XK': '112'}, {16: 'FIRST $4000  WROTE $BD  READ $BF', 17: 'ERRORS 20480', 18: 'ONE BIT: ONE RAM CHIP'}),
           # no card at $CFFF: the register at $D7FF, Buchholz's 64K 400, whatever its flip-flop woke with (D7): 16K, a bad bit of it, the
           # select dead (not told from a 48K board); Byrd's 800 Plus 256K
           ('x-d7-0', [], D7(0), 30, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '16'}, {}),
           ('x-d7-1', [], D7(1), 30, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '16'}, {}),
           ('x-d7-bit', [], D7(1, '--stuck', 'x1:4:1'), 30, {'B4': 'NONE', 'XRAM': 'BAD:08:FF', 'XK': '16'},
            {16: 'FIRST $4001  WROTE $C0  READ $C8', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('x-d7-dead', [], D7(1, '--axstuck', '0:0'), 30, {'B4': 'NONE', 'XRAM': 'NONE', 'SIZE': '48K'}, {}),
           # a Mosaic 64K RAM Select: four banks of 4K at $C000, the expansion's, whatever was in; a bit of one; a select bit dead
           ('x-mosaic', [], MOSAIC(0), 30, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '16'}, {}),
           ('x-mosaic-out', [], MOSAIC(255), 30, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '16'}, {}),
           ('x-mosaic-36', [], MOSAIC(3, '--axbanks', '36'), 36, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '144'}, {}),
           ('x-mosaic-bit', [], MOSAIC(0, '--stuck', 'x1:4:1'), 30, {'B4': 'NONE', 'XRAM': 'BAD:08:C1', 'XK': '16'},
            {16: 'FIRST $C000  WROTE $01  READ $09', 17: 'ERRORS 2048', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('x-mosaic-sel', [], MOSAIC(0, '--axstuck', '0:0'), 30, {'B4': 'NONE', 'XRAM': 'SWITCH', 'SIZE': '56K'}, {}),
           # an XL/XE's card at $CFFF; Newell's 4 MB, two of its banks bad, one of them $00
           ('x-xl-axlon8', XL3, ['--axlon', 'cfff', '--axbanks', '8'], 36, {'B4': 'OK', 'XRAM': 'OK', 'XK': '112'}, {}),
           ('x-xl-axlon8-bit', XL3, ['--axlon', 'cfff', '--axbanks', '8', '--stuck', 'x5:2:1'], 36, {'B4': 'OK', 'XRAM': 'BAD:02:FD', 'XK': '112'},
            {16: 'FIRST $4000  WROTE $BD  READ $BF', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('x-xl-axlon-sel', XL3, ['--axlon', 'cfff', '--axbanks', '64', '--axstuck', '0:0'], 45, {'B4': 'OK', 'XRAM': 'SWITCH', 'SIZE': '560K'}, {}),
           ('x-newell', XL3, ['--xram', 'newell4128'], 110, {'B4': 'NONE', 'B58': 'OK', 'XRAM': 'OK', 'XK': '4016'}, {}),
           ('x-newell-bit', XL3, ['--xram', 'newell4128', '--stuck', 'x0:4:1'], 110, {'B4': 'NONE', 'B58': 'OK', 'XRAM': 'BAD:08:00', 'XK': '4016'},
            {16: 'FIRST $4000  WROTE $40  READ $48', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           # its PB7 switch closed, the self-test in every bank with bit 7 low: those from $5800 up, one of them bad
           ('x-newell-sw', XL3, ['--xram', 'newell4128sw'], 95, {'B4': 'NONE', 'B58': 'OK', 'XRAM': 'OK', 'XK': '4016'}, {}),
           ('x-newell-sw-bit', XL3, ['--xram', 'newell4128sw', '--stuck', 'x0:4:1'], 95, {'B4': 'NONE', 'B58': 'OK', 'XRAM': 'BAD:08:00', 'XK': '4016'},
            {16: 'FIRST $5808  WROTE $60  READ $68', 17: 'ERRORS 5120', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('x-d7-byrd', [], D7(5, '--axbanks', '16'), 36, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '240'}, {}),
           # port B's bigger sizes: Atari's four stay BANKS 5-8, the rest is the expansion's
           ('x-rambo256', XL3, ['--xram', 'rambo256'], 32, {'B4': 'OK', 'B58': 'OK', 'XRAM': 'OK', 'XK': '128'}, {}),
           ('x-compy576', XL3, ['--xram', 'compy576'], 40, {'B4': 'OK', 'B58': 'OK', 'XRAM': 'OK', 'XK': '448'}, {}),
           ('x-meg1088', XL3, ['--xram', 'meg1088'], 48, {'B4': 'OK', 'B58': 'OK', 'XRAM': 'OK', 'XK': '960'}, {}),
           ('x-incog-xl', XL3, ['--incog', 'xl1088'], 48, {'B4': 'OK', 'B58': 'OK', 'XRAM': 'OK', 'XK': '960', 'BOARD': 'INCOG'}, {}),
           ('x-meg-bit', XL3, ['--xram', 'meg1088', '--stuck', 'x37:7:0'], 46, {'B4': 'OK', 'B58': 'OK', 'XRAM': f'BAD:40:{XV(XMEG, 37)}', 'XK': '960'},
            {16: 'FIRST $4000  WROTE $CB  READ $8B', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           # one of Atari's four on such a board is line 12's, by its number
           ('x-meg-b7', XL3, ['--xram', 'meg1088', '--stuck', 'x61:3:1'], 70, {'B4': 'OK', 'B58': 'BANK7:04', 'XRAM': 'OK', 'XK': '960'},
            {16: 'BANK 7  FIRST $4000  WROTE $AB  READ $AF', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           # an XL/XE's MMU, line 7 (sim.py's --pbstuck: a port B bit as the MMU sees it; --mmufight: a ROM that answers with the
           # RAM beneath): the OS's faults keep BANK 4 from being tested, the self-test's and the banks' the extra banks
           # (a fault's page goes on by itself after its code's three rounds, the doom alone here: looked at to 30 s)
           ('mmu-os-in', XL3, ['--pbstuck', '0:1'], 30, {'MMU': 'OSIN', **MMUBAD, 'SIZE': '48K'}, {}),
           ('mmu-os-ram', XL3, ['--mmufight', 'os'], 30, {'MMU': 'OSRAM', **MMUBAD, 'SIZE': '48K'}, {}),
           # (the self-test in the window is BANK 2's every bit wrong somewhere: not the RAM's fault to say: CAN'T TEST, as the dead
           # test hands it over, its MMU line with it; where the RAM test finds it first, a tape's: op-suite-ram-mmu-self-late;
           # the fail tune's three rounds are over at 27.5 s, and test 1 follows)
           ('mmu-self-in', XL3, ['--pbstuck', '7:0', '--dtres', dtres(B2='CANT2', MMU='SELFIN')], 24, {'B2': 'CANT2', 'MMU': 'SELFIN', **MMUBAD, 'SIZE': '36K'}, {}),
           ('mmu-self-ram', XL3, ['--mmufight', 'self', '--dtres', dtres(B2='CANT2', MMU='SELFRAM')], 24, {'B2': 'CANT2', 'MMU': 'SELFRAM', **MMUBAD, 'SIZE': '36K'}, {}),
           ('mmu-basic-ok', XL3, ['--basic', '@BASIC'], 30, {'B4': 'OK'}, {}),
           ('mmu-basic-in', XL3, ['--basic', '@BASIC', '--pbstuck', '1:0'], 30, {'MMU': 'BASIN', **MMUBAD, 'SIZE': '56K'}, {}),
           ('mmu-basic-ram', XL3, ['--basic', '@BASIC', '--mmufight', 'basic'], 30, {'MMU': 'BASRAM', **MMUBAD, 'SIZE': '56K'}, {}),
           ('mmu-xegs', XEGS3, [], 30, {'B4': 'OK'}, {}),
           ('mmu-game-in', XEGS3, ['--pbstuck', '6:0'], 30, {'MMU': 'BASIN', **MMUBAD, 'SIZE': '56K'}, {}),
           # a 130XE's bank select stuck: banks 7 and 8 are one, three of the four: the MMU's fault, no bank tested
           ('mmu-switch', ['--xe', *XL3[1:]], ['--xealias'], 30, {'MMU': 'SWITCH', **MMUBAD, 'SIZE': '64K'}, {}),
           ('mmu-pb2', ['--xe', *XL3[1:]], ['--pbstuck', '2:1'], 30, {'MMU': 'SWITCH', **MMUBAD, 'SIZE': '64K'}, {}),
           # the window open with PB4 high (the walk finds no bank then: every value's one with bit 4 set is the same bank)
           ('mmu-pb4', ['--xe', *XL3[1:]], ['--pbstuck', '4:0'], 30, {'MMU': 'SWITCH', **MMUBAD, 'SIZE': '64K'}, {}),
           # an 800's expansion, a select bit that switches nothing below one that does (sim.py's --axstuck, the fault core's "Bank
           # select stuck"): half its banks, line 13's fault, never a smaller card. Its highest bit dead is a card of half the size,
           # but an Incognito's: 64 banks, always
           ('x-axlon-sel', [], ['--axlon', 'core', '--axstuck', '2:1'], 70, {'B4': 'NONE', 'XRAM': 'SWITCH', 'SIZE': '2080K'}, {}),
           ('x-axlon64-sel0', [], ['--axlon', 'cfff', '--axbanks', '64', '--axstuck', '0:0'], 38, {'B4': 'NONE', 'XRAM': 'SWITCH', 'SIZE': '544K'}, {}),
           ('x-axlon64-top', [], ['--axlon', 'cfff', '--axbanks', '64', '--axstuck', '5:0'], 45, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '496', 'SIZE': '544K'}, {}),
           ('x-axlon64', [], ['--axlon', 'cfff', '--axbanks', '64'], 50, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '1008'}, {}),
           ('x-incog-sel', [], ['--incog', 'colleen-axlon', '--axstuck', '2:1'], 40, {'B4': 'NONE', 'XRAM': 'SWITCH', 'SIZE': '544K', 'BOARD': 'INCOG'}, {}),
           ('x-incog-top', [], ['--incog', 'colleen-axlon', '--axstuck', '5:0'], 40, {'B4': 'NONE', 'XRAM': 'SWITCH', 'SIZE': '560K', 'BOARD': 'INCOG'}, {}),
           ('axlon', [], ['--axlon', 'core'], 110, {'B4': 'NONE', 'XRAM': 'OK', 'XK': '4080'}, {}),      # (the MiSTer's 4MB (Axlon): 255 banks)
           ('held-800', [], ['--con', 'START:0:12'], 30, {'B4': 'NONE'}, {'HELD': 'HELD: START'}),
           ('b2-xl', XL3, ['--stuck', '2:5:1'], 50, {'B2': 16, 'B4': 'OK'},
            {16: 'FIRST $4000  WROTE $00  READ $10', 17: 'ERRORS 65535', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('b2-800', [], ['--stuck', '2:5:1', '--stuck', '2:7:1'], 50, {'B2': 80, 'B4': 'NONE'},
            {16: 'FIRST $4000  WROTE $00  READ $50', 17: 'ERRORS 65535', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}),
           # a 130XE's extra banks dead, all four or one: line 12's, every bit; no expansion made of their other values (ERRORS: the
           # first bad bank's 16K but the 64 bytes written $00; all four: detail.asm's "another bank on this line bad too" hint)
           ('xe-dead', ['--xe', *XL3[1:]], XDEAD(range(4)), 60, {'B4': 'OK', 'B58': 'BANK5:FF'},
            {16: 'BANK 5  FIRST $4000  WROTE $A3  READ $00', 17: 'ERRORS 16320', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}),
           ('xe-onedead', ['--xe', *XL3[1:]], XDEAD([2]), 60, {'B4': 'OK', 'B58': 'BANK7:FF'},
            {16: 'BANK 7  FIRST $4000  WROTE $AB  READ $00', 17: 'ERRORS 16320', 18: 'ALL BITS: BOARD, SLOT OR DECODER'}),
           ('xe7', ['--xe', *XL3[1:]], ['--stuck', 'x2:3:1'], 60, {'B4': 'OK', 'B58': 'BANK7:04'},
            {16: 'BANK 7  FIRST $4000  WROTE $AB  READ $AF', 17: 'ERRORS 8192', 18: 'ONE BIT: ONE RAM CHIP'}),
           # two extra banks, one bit each, the same: no one chip
           ('xe57', ['--xe', *XL3[1:]], ['--stuck', 'x0:3:1', '--stuck', 'x2:3:1'], 60, {'B4': 'OK', 'B58': 'BANK5:04'},
            {16: 'BANK 5  FIRST $4000  WROTE $A3  READ $A7', 17: 'ERRORS 8192', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}),
           # address line A8 out in part of BANK 1: every bit wrong in the march, the line's own in the address test
           ('b1-800', [], ['--ramalias', '1000-2000:8'], 40, {'B1': 'NORAM', 'B4': 'NONE'},
            {16: 'FIRST $1100  WROTE $00  READ $FF', 17: 'ERRORS 18432', 18: 'ADDRESS TEST: ADDRESS LINE OR MIRROR'}),
           # a bad PIA on an XL/XE: BANK 2's fault CAN'T TEST, no detail of it, BANK 3's with its own
           ('b2-pia-xl', XL3, ['--nopia', '--stuck', '2:5:1'], 28, {'B2': 'CANT', 'B4': 'CANT'}, {}),
           ('b23-pia-xl', XL3, ['--nopia', '--stuck', '2:5:1', '--stuck', '3:2:1'], 40, {'B2': 'CANT', 'B3': 2, 'B4': 'CANT'},
            {16: 'FIRST $A000  WROTE $00  READ $02', 17: 'ERRORS 57345', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('pia-xl', XL3, ['--nopia'], 28, {'B4': 'CANT'}, {}),
           ('pia-800', [], ['--nopia'], 30, {'B4': 'NONE'}, {}),
           # a board gone since the dead test passed it: BAD, red; the bank above the gap, out of this test's reach, keeps its OK
           ('b3-gone', [], ['--ram', '0x8000'], 30, {'B3': 'NORAM', 'B4': 'NONE'}, {}),
           ('b2-gone', [], ['--hole', '4000-8000'], 30, {'B2': 'NORAM', 'B4': 'NONE'}, {}),
           ('b2-gone-xl', XL3, ['--hole', '4000-8000'], 40, {'B2': 'NORAM', 'B4': 'OK', 'SIZE': '32K'}, {}),
           # ... and half a bank, one of an 800's 8K boards (BANK 3's: 4K of the 8K below the cartridge)
           ('b1-half', [], ['--ram', '0x2000'], 30, {'B1': 'NORAM', 'B4': 'NONE'}, {}),
           ('b2-half', [], ['--ram', '0x6000'], 30, {'B2': 'NORAM', 'B4': 'NONE'}, {}),
           ('b3-half', [], ['--ram', '0x9000'], 30, {'B3': 'NORAM', 'B4': 'NONE'}, {}),
           # ... a 24K machine's 8K of BANK 2
           ('24k-gone', [], ['--ram', '0x4000', '--dtres', '00000000' + '011B' + '00' * 8 + 'FFFF'], 20, {'B2': 'NORAM', 'B3': 'NONE', 'B4': 'NONE'}, {}),
           # (the dead test's NONE handed over: a machine that never had them)
           ('16k', [], ['--ram', '0x4000', '--dtres', '00000000' + '1B1B' + '00' * 8 + 'FFFF'], 20, {'B2': 'NONE', 'B3': 'NONE', 'B4': 'NONE'}, {}),
           # ... on the noise of an empty bus whose first byte reads back near enough as written (seed 1: carttest.py's
           # size-*): a good machine, its size right
           *((f'{k}-noise', [], BUS800 + ['--seed', '1', '--ram', top, '--dtres', '000000' + dt + '00' * 8 + 'FFFF'], 20 + 10 * (k == '32k'), r | {'B4': 'NONE'}, {})
             for k, top, dt, r in (('8k', '0x2000', '011B1B', {'B1': '8K', 'B2': 'NONE', 'B3': 'NONE'}),
                                   ('16k', '0x4000', '001B1B', {'B2': 'NONE', 'B3': 'NONE'}), ('32k', '0x8000', '00001B', {'B3': 'NONE'}))),
           # a 16K 600XL on that noise, seed 11's $5A where xebanks looks for a 130XE's banks (the 50th read): it has none
           ('600xl-noise', XL3, ['--floatnoise', '--seed', '11', '--ram', '0x4000', '--dtres', '00000000' + '1B1B' + '00' * 8 + 'FFFF'], 20,
            {'B2': 'NONE', 'B3': 'NONE', 'B4': 'NONE'}, {}),
           # ... and on a steady bus, BASIC in: an empty $A000 reads the address's high byte in and out, the bus's own, no ROM
           # that stays in (the game's entry of the MMU test, with no game): MMU OK
           ('600xl', XL3, ['--basic', '@BASIC', '--ram', '0x4000', '--dtres', '00000000' + '1B1B' + '00' * 8 + 'FFFF'], 20,
            {'B2': 'NONE', 'B3': 'NONE', 'B4': 'NONE'}, {}),
           # a 130XE's main BANK 2 with its first bit stuck: the extra banks are found all the same (gone: no walk, the count's
           # cell is in it: BANK 2's fault first). And no banks on a 64K XL whose BANK 2 has one good bit left (D0): it says the RAM changed
           ('130xe-b2-gone', ['--xe', *XL3[1:]], ['--hole', '4000-8000'], 60, {'B2': 'NORAM', 'B4': 'OK', 'SIZE': '32K'}, {}),
           ('130xe-b2-bit', ['--xe', *XL3[1:]], ['--stuck', '2:1:1'], 50, {'B2': 1, 'B4': 'OK', 'B58': 'OK'},
            {16: 'FIRST $4000  WROTE $00  READ $01', 17: 'ERRORS 65535', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('b2-7bits-xl', XL3, [x for b in range(2, 9) for x in ('--stuck', f'2:{b}:{b % 2}')], 60, {'B2': 254, 'B4': 'OK'},
            {16: 'FIRST $4000  WROTE $00  READ $54', 17: 'ERRORS 65535', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}),
           # seven bits of BANK 2 stuck, one good: still RAM, and BAD by its bits, not NO RAM (the dead test's rule)
           ('b2-7bits', [], [x for b in range(1, 8) for x in ('--stuck', f'2:{b}:{b % 2}')], 50, {'B2': 127, 'B4': 'NONE'},
            {16: 'FIRST $4000  WROTE $00  READ $55', 17: 'ERRORS 65535', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}))},
    # what the dead test found stays, and what this test finds is added (DTRES by hand: bank 2 D4, bank 3 good)
    **{f'op-suite-ramkept-{k}': ('diag-cart-8mbit.car', ['--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2] + ['--dtres', dt] + opt,
                                 [('fn', 30, functools.partial(op_suite_ramkept, dt, want)), (30, f' 0|{v}')])
       for k, dt, opt, want, v in (
           ('bad', '0000000023000000000000000000FFFF' + '0000001000', [], {'ZP': ('OK', 0), 'B2': (16, 16), 'B3': ('OK', 0)}, 'FAULT: BANK 2'),
           ('worse', '0000000023000000000000000000FFFF' + '0000001000', ['--stuck', '2:1:1', '--stuck', '3:8:1'],
            {'B2': (127, 17), 'B3': (128, 128)}, 'FAULT: BANK 2'),
           ('none', '0000000000000000000000000000FFFF' + 'A5A5A5A5A5', [], {'B1': ('OK', 0), 'B2': ('OK', 0), 'B4': ('NONE', 0)}, 'PASS'))},
    # ... and on the menu as on the RAM test's page
    **{f'op-suite-ramkept-b{b}-{k}': ('diag-cart-8mbit.car', SUITE + ['--bss', '0x0340', '--peek', '0-1D', '--auto', '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.1'] + opt,
                                      [('fn', 120, functools.partial(op_suite_ramkept, None, {**dict.fromkeys(('B1', 'B2', 'B3'), ('OK', 0)), f'B{b}': ('NORAM', 255)})),
                                       ever(rf'^{BANKAT[b]}(BAD: )?NO RAM[\s\S]*^23\|0-7=TEST', 120), never(rf'^{BANKAT[b]}OK', 120),
                                       (120, f' 0|FAULT: BANK {b}\n')])
       for b, k, opt in ((2, 'gone', ['--hole', '4000-8000']), (3, 'gone', ['--ram', '0x8000']),
                         (1, 'half', ['--ram', '0x2000']), (2, 'half', ['--ram', '0x6000']), (3, 'half', ['--ram', '0x9000']))},
    # A machine that size, from the dead test on (half of BANK 1 or 2 is OK 8K), on a real 800's empty bus: the RAM
    # test, test 1, the menu, the RAM test again and the menu: never a fault
    **{f'op-suite-real-{k}': ('diag-cart-8mbit.car', BUS800 + ['--ram', top, '--seed', '1', '--bss', '0x0340', '--peek', '0-1D',
                                                               '--on', 'RAM TEST&&=GO ON', 'KB:21', '--on', 'CARTRIDGE  OK', 'KB:21', '--on', '~|0-7=TEST', 'KB:32',
                                                               '--on', '~RAM TEST&&TESTING', '-', '--on', 'RAM TEST&&=GO ON', 'KB:21', '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.1'],
                              [handed(5, 7), ('fn', 150, functools.partial(op_suite_ramkept, None, {b: (v, 0) for b, v in want.items()})),
                               never('BAD:|FAULT', 150), *(ever(rf'^{BANKAT[b]}{w} *0?$[\s\S]*^2{page}', 150)      # (0: the menu's digit, line 2's)
                                                           for page in (r'1\|.* RAM TEST$', r'3\|0-7=TEST') for b, w in zip((1, 2, 3), words))])
       for k, top, want, words in (('8k', '0x2000', {'B1': '8K', 'B2': 'NONE', 'B3': 'NONE'}, ('OK 8K', 'NONE', 'NONE')),
                                   ('24k', '0x6000', {'B1': 'OK', 'B2': '8K', 'B3': 'NONE'}, ('OK', 'OK   8K', 'NONE')),
                                   ('40k', '0xA000', {'B1': 'OK', 'B2': 'OK', 'B3': 'OK'}, ('OK', 'OK', 'OK')))},
    # S in the march of BANK 2: its fault is kept, BANK 3 stays not run
    'op-suite-ramkept-skip': ('diag-cart-8mbit.car', ['--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2] + ['--dtres', RAMNEW]
                              + ['--stuck', '2:5:1', '--kb', '3E:11:0.3'],
                              [('fn', 30, functools.partial(op_suite_ramkept, None, {'B2': (16, 16), 'B3': (None, 0), 'B4': (None, 0)})),
                               (30, 'TEST 1: ROM')]),
    # S in a 130XE's extra banks, 8 and 5 bad, as 8 is read (20.78 to 20.95 s; the four written before, 5 the last read, to 21.4 s):
    # on after the one at work, 8's fault kept and 5 never found
    'op-suite-ramkept-skip-130xe': ('diag-cart-8mbit.car', ['--xe', *XL3[1:], '--bss', '0x0340', '--peek', '0-2E'] + SUITE[:2] + ['--dtres', RAMNEW]
                                    + ['--stuck', 'x0:3:1', '--stuck', 'x3:3:1', '--kb', '3E:20.85:0.3'],
                                    [('fn', 34, functools.partial(op_suite_ramkept, None, {'B2': ('OK', 0), 'B3': ('OK', 0), 'B4': ('OK', 0), 'B58': ('BANK8', 4)})),
                                     (34, 'TEST 1: ROM')]),
    # the dead test's BANK 2 and BANK 4 BAD, both good now, and the test again from the menu: BAD both times
    'op-suite-ramkept-again': ('diag-cart-8mbit.car', XL3 + ['--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2]
                               + ['--dtres', '00000000230000000000000000002100' + '0000001000' + '00' * 8 + '04',
                                  '--on', 'RAM TEST&&=GO ON', 'KB:21', '--on', 'CARTRIDGE  OK', 'KB:21', '--on', '~|0-7=TEST', 'KB:32',
                                  '--on', '~RAM TEST&&TESTING', '-', '--on', '~RAM TEST&&=GO ON', '-', '--onend', '1'],
                               [('fn', 130, functools.partial(op_suite_ramkept, None, {'B2': (16, 16), 'B4': (4, 4)})),
                                (130, '11|BANK 4     BAD: BIT 2'), (130, ' 3|BANK 2     BAD: BIT 4'), (130, ' 0|FAULT: BANK 2')])})
# Test 1 on the board (the suite's plan, Task S5). The page is mkrows.page()'s; what is test 1's own on it, the
# CRC32s and the cartridge's line, is worked out here from the ROM files.
def t1_crcs(machine, poke=None, basic=True, xegs=False):
    """{line: its text} of test 1's CRC32s on a good machine (carttest's OSes; poke: (address, value), an OS byte
    changed; xegs: the XE Game System's 32K chip, its game, BASIC and OS)."""
    import zlib
    if xegs:
        d = carttest.sysrom('D50260D1').read_bytes()
        return {ln: f"{'CRC32 ' + n:<16}${zlib.crc32(x):08X}" for ln, n, x in (
            (16, 'OS', d[0x4000:]), (17, 'SELF-TEST', d[0x5000:0x5800]), (18, 'BASIC', d[0x2000:0x4000]), (19, 'GAME', d[:0x2000]))}
    d = bytearray((carttest.OS800 if machine == '400/800' else carttest.sysrom('29F133F7')).read_bytes())
    if poke:
        d[poke[0] - (0xD800 if machine == '400/800' else 0xC000)] = poke[1]
    if machine == '400/800':
        parts = [(16, '$D800', d[:0x800]), (17, '$E000', d[0x800:0x1800]), (18, '$F000', d[0x1800:])]
    else:               # (a known OS: its file's, all 16K; an unknown one the 14K's)
        parts = [(16, 'OS', d[:0x1000] + d[0x1800:] if poke else d), (17, 'SELF-TEST', d[0x1000:0x1800])]
        parts += [(18, 'BASIC', carttest.BASIC.read_bytes())] * basic
    return {ln: f"{'CRC32 ' + n:<16}${zlib.crc32(x):08X}" for ln, n, x in parts}


def op_suite_rom(machine, res, own, given, last, screens, events, out):
    """Test 1's screen from its first look to its last, at t = the end: the finished page is mkrows.page()'s with
    res, and own ({line: text, or its regex: '^...'}) in the lines the table leaves blank; the page holds still (board_still; the
    game's line, 19, comes when it is read), and a line only goes on: its name alone, the dead test's result (given), its own; the
    cartridge's count rises, to its end but for a skip, of SKBANKS; TESTING and no go-on key; the border works in $84, then
    last; ROWCOL (the check's --bss 0x0340 --peek 0-9D) is each result's colour."""
    want = [own.get(n, w.rstrip()) for n, w in enumerate(mkrows.page(machine, res, 'T1'))]
    seen = board_looks('TEST 1: ROM ', screens)
    if not seen:
        return ['no test 1 on the board']
    t, got = seen[-1]
    for n, x in own.items():
        if x[0] == '^' and re.fullmatch(x, got[n]):
            want[n] = got[n]
    miss = board_still(seen, want, [19]) + ['never finished'] * (got[0] != want[0])
    work, had = (mkrows.page(machine, r | {'SIZE': res['SIZE']}, 'T1') for r in ({}, given))
    early = [(t, p) for t, p in seen if p[0] == work[0]]
    if len(early) < 6:
        miss.append(f'at work in {len(early)} looks')
    banks, at = labels_of(BUILD / 'cart8m-sysa.lab')['SKBANKS'], [0] * 24
    for i, (t, p) in enumerate(early):
        for n in range(1, 24):
            if n > 21:
                ok = p[n] in ('', work[n])
            elif n == 20:
                m = re.fullmatch(r'CARTRIDGE(?:  BANK (\d+) OF (\d+)|  OK|  BAD)?', p[n])
                k = int(m[1] or at[n]) if m else 0
                ok = m and k >= at[n] and m[2] in (None, str(banks)) or not p[n] or \
                    p[n].lstrip() == (x := f'CARTRIDGE  BANK {at[n]} OF {banks}')[len(p[n]) - len(p[n].lstrip()):]   # (a look in the redraw at its end: brow's clrrow, from the left)
                at[n] = max(k, at[n])
            else:
                steps = [want[n][:11 if n < 16 else 16].rstrip(), had[n] or want[n], want[n]]
                k = max((k for k, x in enumerate(steps) if x == p[n]), default=-1)
                # (a look in the line's own redraw: blank, or cleared from the left with its text's rest still there: clrrow's way)
                ok = k >= at[n] or not p[n] or any(len(p[n]) <= len(x) and p[n].lstrip() == x[len(p[n]) - len(p[n].lstrip()):len(p[n])] for x in steps)
                at[n] = max(k, at[n])
            if not ok:
                miss.append(f'at work, {t} s, line {n}: {p[n]!r}')
    if ' OF ' in want[20]:
        miss += [f'line 20: not of {banks}'] * (not want[20].endswith(f' OF {banks}'))
    elif at[20] < banks - 4:            # (four banks a second, two looks)
        miss.append(f'the count: {at[20]} of {banks}')
    m = re.search(r'(?m)^BSS \$0340 \+00:((?:.|\n  )*)', out)
    low = bytes.fromhex(''.join(re.findall(r'(?m)^BSS \$0340 \+\w+:((?: \w\w)+)', out)))
    if len(low) < 0x9D:
        return miss + ['no peek of low RAM']
    cols = [0] * 24
    for row, _, num, *_ in mkrows.results_of(machine, res, 'T1'):
        cols[row['line']] = op_colour(num)
    v = want[0]
    cols[0] = op_colour(0 if v == 'PASS' else mkrows.NONE if v == 'NOT ALL TESTED' else mkrows.BAD)
    cols[20] = op_colour(mkrows.BAD if want[20].endswith('BAD') else mkrows.CANT if ' OF ' in want[20] else 0)
    for n in (16, 17, 18):
        cols[n] = op_colour(mkrows.CANT) if own.get(n, '').endswith(("CAN'T TEST", 'NONE')) else 0
    miss += [f"line {n}'s colour: ${low[0x44 + n]:02X}, not ${c:02X}" for n, c in enumerate(cols) if low[0x44 + n] != c]
    t0, t1 = early[0][0] if early else 0, early[-1][0] if early else 0
    border = {v for ln, r, v in events if r == 0xD01A and t0 * LPS <= ln < t1 * LPS}
    miss += [f'the border at work: {sorted(hex(x) for x in border)}'] * bool(border - {0x84})
    end = {v for ln, r, v in events if r == 0xD01A and ln > t1 * LPS}
    miss += [f'the border after: {sorted(hex(x) for x in end)}, no ${last:02X}'] * (last not in end)
    return miss[:16]


ROMPEEK = ['--bss', '0x0340', '--peek', '0-9D']
GOODDT = {'800': dict(OD8='K0', OE0='K2', OF0='K2', XOS=0xFF, SELF=0xFF), 'xl': dict(OD8=0xFF, OE0=0xFF, OF0=0xFF, XOS='K2', SELF='OK')}
CARTOK = {20: 'CARTRIDGE  OK'}
XEGS = ['--xegs', '--osrom', '@D50260D1']


def op_suite_roms():
    """The checks: SPACE at 18 s at the RAM test's result, then test 1 left alone."""
    out = {}
    for x, machine, m, end in (('800', '400/800', [], 73), ('xl', 'XL/XE', XL3 + ['--basic', '@BASIC'], 83)):       # (11 s more: every bank counted)
        good = ({k: OP8[k] for k in ('OD8', 'OE0', 'OF0', 'BASIC')} if x == '800' else {'XOS': 'K2', 'SELF': 'OK', 'BASIC': 'OK'}) | {'OWN': 'OK'}
        poke = (0xE123, 0x00)           # (a byte that isn't 0 in either OS)
        bad = {'OE0' if x == '800' else 'XOS': 'UNKNOWN'}
        nopia = {} if x == '800' else {'SELF': 'CANT', 'BASIC': 'CANT'}
        b2 = {'OWN': 'CANT'} | ({} if x == '800' else {'BASIC': 'CANT2'})
        crc = t1_crcs(machine)
        none = {n: crc[n][:16] + "CAN'T TEST" for n in crc}
        for k, res, own, given, opt, last in (
                ('good', good, crc, {}, [], 0xC8),
                ('badchip', good | bad, t1_crcs(machine, poke), {}, ['--rompoke', '{:04X}={:02X}'.format(*poke)], 0x34),
                ('pia', good | nopia, crc if x == '800' else none | {16: crc[16]}, {'PIA': 'GONE'} | ({} if x == '800' else {'SELF': 'CANT'}),
                 ['--nopia'], 0xC8 if x == '800' else 0x1C),
                ('b2', good | b2, none, {'B2': mkrows.BAD}, [], 0x1C),
                # (the dead test's own BAD stays, whatever the CRC32 says)
                ('dead', good | {('OE0' if x == '800' else 'XOS'): 'BIT3'} if x == '800' else good | {'XOS': 'EBIT3'}, crc,
                 {'OE0': 'BIT3'} if x == '800' else {'XOS': 'EBIT3'}, [], 0x34),
                # (a byte of the dead test's code bank changed, not its CRC32: the cartridge's own fault)
                ('cart', good | {'OWN': 'BAD'}, crc | {20: 'CARTRIDGE  BAD'}, {}, ['--carpoke', f'{suitestart()},{pagebank()}:A010=00'], 0x34),
                # (a bit that holds each value 300 ms, on a coin: two reads miss it, sixteen don't)
                ('slow', good | {('OD8' if x == '800' else 'XOS'): 'UNSTABLE'}, crc | {16: f'^{re.escape(crc[16][:16])}\\$[0-9A-F]{{8}}'}, {},
                 ['--romflaky', 'D800-E000:1:@300'], 0x34),
                # the skip: left held from before the test never does it, nor keeps SELECT from it, in the
                # count; S in the first reads stops the count before it starts (the XL/XE)
                ('skip', good | {'OWN': 'CANT'}, crc | {20: '^CARTRIDGE  BANK ' + (r'([1-5]|1\d|2[0-3])' if x == '800' else '0') + r' OF \d+'}, {},
                 ['--joy', 'LEFT:17:99', '--on', '~CARTRIDGE  BANK 1', 'CON:SELECT'] if x == '800' else ['--on', '~TEST 1: ROM@1', 'KB:3E'], 0x1C))\
                + ((    # the RAM test skipped: its rows never run ($FF), PASS all the same (the verdict is on the ROMs). By
                        # SELECT, held on into test 1: no skip there; nor are SPACE (at 18 s) and fire, in the count
                    ('ramskip', good, crc, dict.fromkeys(('ZP', 'STACK', 'B1', 'B2', 'B3'), 0xFF), ['--con', 'SELECT:5:3', '--joy', 'FIRE:20:1'], 0xC8),
                        # again after the RAM test, run from the menu, found bank 2 bad: no CRC32 of the first run stays
                    ('rerun', good | b2, none, {}, ['--stuck', '2:4:0', '--con', 'SELECT:5:1', '--on', 'CARTRIDGE  OK@1', 'KB:21', '--on', '~|0-7=TEST@1', 'KB:32',
                                                    '--on', '~RAM TEST&&TESTING', '-', '--on', 'RAM TEST&&=GO ON@1', 'KB:21', '--on', '~|0-7=TEST@1', 'KB:1F'], 0x1C))
                   if x == '800' else
                   (    # the XL/XE's own: a byte of BASIC that changes; the RAM test's bad bank (4: the RAM
                        # under the OS); an XEGS, and a byte of its game changed; a 600XL (no RAM at $A000, so
                        # no game is looked for on its empty bus, which isn't steady: R35)
                    ('basic', good | {'BASIC': 'UNSTABLE'}, crc | {18: f'^{crc[18][:16]}\\$[0-9A-F]{{8}}'}, {}, ['--basicflaky', 'A000-C000:1'], 0x34),
                    ('ramfault', good | b2 | {'SIZE': '48K'}, none, {}, ['--stuck', '4:3:0', '--con', 'START:40'], 0x1C),
                    ('xegs', good | {'XOS': 'K3', 'BASIC': 'REVC'}, t1_crcs(machine, xegs=True), {'XOS': 'K3'}, XEGS, 0xC8),
                    ('gamebad', good | {'XOS': 'K3', 'BASIC': 'GAME'}, t1_crcs(machine, xegs=True) | {19: r'^CRC32 GAME      \$(?!BDCA01FB).{8}'},
                     {'XOS': 'K3', 'BASIC': 'REVC'}, XEGS + ['--gamepoke', 'B000=00'], 0x34),
                    # (Newell's 4 MB: bit 7 a bank's, no self-test; no BASIC either)
                    ('newell', good | {'SELF': 'NONE', 'BASIC': 'NONE'}, crc | {17: 'CRC32 SELF-TEST NONE', 18: 'CRC32 BASIC     NONE'},
                     {'SELF': 'NONE', **dict.fromkeys(('ZP', 'STACK', 'B1', 'B2', 'B3'), 0xFF)}, ['--xram', 'newell4128', '--con', 'SELECT:5:3'], 0xC8),
                    # (its self-test's bytes changed: no file's number is the chip's, so the 14K's; no BASIC, a 1200XL)
                    ('selfbad', good | {'SELF': 'UNKNOWN'}, t1_crcs(machine, (0xD123, 0x00)), {}, ['--rompoke', 'D123=00'], 0x34),
                    ('nobasic', good | {'BASIC': 'NONE'}, crc | {18: 'CRC32 BASIC     NONE'}, {}, ['--basic', ''], 0xC8),
                    ('600xl', good | {'B2': 'NONE', 'B3': 'NONE'}, crc, {'B2': 'NONE', 'B3': 'NONE'}, ['--ram', '0x4000', '--floatnoise'], 0xC8))):
            t = end + {'b2': 10, 'ramfault': 10, 'rerun': 50}.get(k, 0)
            out[f'op-suite-rom-{k}-{x}'] = (
                'diag-cart-8mbit.car', (opt if '--xegs' in opt else m + opt) + SUITE + ROMPEEK + ['--dtres', dtres(**{n: v for n, v in {**GOODDT[x], **given}.items() if n != 'BASIC'}) + '0000001000' * (given.get('B2') == mkrows.BAD)] + ['--kb', '21:18']
                + (opt if '--carpoke' in opt else []),
                [stack_low(t), ('fn', t, functools.partial(op_suite_rom, machine, {'SIZE': ramsize(m + opt), **res}, CARTOK | own,
                                             {n: v for n, v in {**GOODDT[x], **given}.items() if n in ('OD8', 'OE0', 'OF0', 'XOS', 'SELF', 'BASIC') and v != 0xFF}, last))])
    return out


CHECKS.update(op_suite_roms())


# The menu, the one results screen (the suite's plan, Task S6): mkrows.page()'s, whatever is in the
# tests' results. Its bank (cart8m-menu) alone on the 6502, then the whole cartridge.
DTNEW = 0xFF            # a row not run
ROWAT = ({r['sym']: i if i < 16 else i + 7 for i, r in enumerate(q for q in mkrows.table()['rows'] if q['sym'] not in mkrows.AT)} | mkrows.AT
         if (BUILD / 'rows.json').exists() else {})       # (mkrows.board's at: lines 7, 12 and 13's results are past the tests')


class MenuRun(SuiteRun):
    """The menu's bank with a machine's results in low RAM. raw: {row's SYM: what its test left, its result's name, a RAM
    row's bad bits, or a number}, the others OK as op8 or opx has them; own: DT_OWN."""

    def __init__(self, machine, raw=(), own=0, **kw):
        super().__init__(machine, None, 'menu')
        good, ram = OP8 if machine == '400/800' else OPX, self.hw.ram
        ram[0x340:0x361] = b'\xFF' * 0x21
        ram[0x361:0x366] = bytes(5)         # (X4, NXB, XBV, XMORE, XNOFF: no extra bank)
        for r in mkrows.shown(machine, 'MENU'):
            v = {**good, **dict(raw)}[r['sym']]
            ram[0x340 + ROWAT[r['sym']]] = v if r['sym'] in raw and isinstance(v, int) and v in (0, DTNEW) else r['results'][str(v)][0]
            if r['part'] == 'RAM' and isinstance(v, int):
                ram[0x34F + ROWAT[r['sym']]] = v
        ram[0x356] = own
        nopb = self.hw.xl and ram[0x340] >= mkrows.BAD and ram[0x340] != 0xFF       # (an XL/XE's PIA bad: the boot found the 48K it reaches)
        self.put(RAMTOP=0xC0, RAMK=64 if self.hw.xl and not nopb else 48, INOK=7, INSTAT=0x0F, MSEL=3, **kw)     # (RAMK: the menu's total, mkrows.SIZE's)

    def go(self, at=None, most=20.0):
        """From label at (or on from here) to the menu's loop or another bank: None or (bank, XREQ); most: seconds."""
        m, lab, end = self.mpu, self.lab, None
        if at:
            m.pc, m.sp, m.p = lab[at], 0xFF, m.p & ~8 | 4
        else:
            m.step()
        end = self.hw.line + most * LPS
        while m.pc not in (lab['MN_LP'], 0xBFF0, lab['MSOUND']):
            m.step()
            if self.hw.line > end:
                raise RuntimeError(f'no end, at ${m.pc:04X}')
        return (m.x, self.hw.ram[lab['XREQ']]) if m.pc == 0xBFF0 else m.pc == lab['MSOUND'] or None

    def chosen(self):
        """The inverse text on the page: the chosen line's name and key."""
        return ''.join(chr((c & 127) + 32) for c in self.hw.ram[0x3000:0x33C0] if c & 128)


def menu_miss(r, machine, res, what):
    want, ram = [w.rstrip() for w in mkrows.page(machine, res, 'MENU')], r.hw.ram
    miss = [f'{machine} {what}: line {n}: {g!r}, not {w!r}' for n, (g, w) in enumerate(zip(r.page(), want)) if g != w]
    cols = [0] * 24
    for n, k in mkrows.kinds(machine, res, 'MENU').items():
        cols[n] = int(mkrows.table()['colours'][k][1:], 16)
    cols[0] = op_colour({'PASS': 0, 'NOT ALL TESTED': mkrows.NONE}.get(want[0], mkrows.BAD))
    got = list(ram[r.lab['ROWCOL']:][:24])
    return miss + [f'{machine} {what}: the colours {bytes(got).hex()}, not {bytes(cols).hex()}'] * (got != cols)


def op_suite_menurows(screens, events, out):
    """The page for every kind of result of every row, a fault with each other part's, the chips' CAN'T TESTs with the test
    run and not, three faults at once, what has no row (test 1's own), a machine with nothing run but the RAM."""
    miss = []
    for machine, good in (('400/800', OP8), ('XL/XE', OPX)):
        rows = {x['sym']: x for x in mkrows.shown(machine, 'MENU')}
        runs = [('good', {}, {}, 'OK')] + [(f'own {k}', {}, {}, k) for k in ('BAD', 'CANT', None)]
        pia = dict.fromkeys(('SELF', 'BASIC', 'B4', 'MMU'), 'CANT') if machine == 'XL/XE' else {}       # (lines 12 and 13: NONE as they were)
        cants = {'PIA': {'JOYSTICKS': 'CANT', 'PADDLES': 'CANT2'} | pia, 'POKEY': OPNOPOKEY, 'ANTIC': {'PICTURE': 'CANT'}, 'MMU': {'B4': 'CANT2'},
                 'GTIA': {'CONSOLE': 'CANT', 'JOYSTICKS': 'CANT2', 'SOUND': 'CANT2', 'PICTURE': 'CANT2'}}
        for s, x in rows.items():
            kinds = {}
            for sym, v in x['results'].items():
                if machine in x['cant'].get(sym, machine) and sym not in x['deadonly'] and '{' not in v[1].replace('{off}', ''):     # (a size, a bank's value or its bits in the text: op-suite-text's, with them; never the dead test's own)
                    kinds.setdefault((v[1].split()[0], sym == 'CANT2', sym == 'MORE'), sym)
            runs += [(f'{s} {sym}', {s: int(sym) if sym.isdigit() else sym},     # (a chip's: its tests', good before it)
                      {k: v for k, v in cants.get(s, {}).items() if k != 'SELF' and x['results'][sym][0] >= mkrows.BAD}, 'OK') for sym in kinds.values()]
            if not (machine == '400/800' and s in mkrows.NONE8):         # (none there, run or not)
                runs.append((f'{s} not run', {s: DTNEW}, {s: None}, 'OK'))
        runs += [('nothing of its own run', {s: DTNEW for s in mkrows.NONE8}, {s: 'NONE' for s in mkrows.NONE8}, 'OK')] * (machine == '400/800')
        for chip, sym in (('PIA', 'SELECT'), ('POKEY', 'P02'), ('ANTIC', 'VCOUNT'), ('GTIA', 'PAL')):
            c = cants[chip]
            runs += [(f'{chip} bad, its tests {k}', {chip: sym, **{s: v for s in c if s != 'SELF'}, **({'SELF': 'CANT'} if 'SELF' in c else {})},
                      {chip: sym, **c}, 'OK') for k, v in (('not run', DTNEW), ('good', 0))]
        runs += [('a stuck stick, fire bad too', {'GTIA': 'PAL', 'JOYSTICKS': 'PORT1', **{s: DTNEW for s in ('CONSOLE', 'SOUND', 'PICTURE')}},
                  {'GTIA': 'PAL', 'JOYSTICKS': 'PORT1', 'CONSOLE': 'CANT', 'SOUND': 'CANT2', 'PICTURE': 'CANT2'}, 'OK')]
        three = {'PIA': 'GONE', 'POKEY': 'GONE', 'B2': 0x50}
        c = {**cants['PIA'], **cants['POKEY']}
        runs += [(f'three {k}', {**three, **{s: v for s in c if s != 'SELF'}, **{s: 'CANT' for s in c if s == 'SELF'}}, {**three, **c}, 'OK')
                 for k, v in (('new', DTNEW), ('run', 0))]
        # (another set's OS chip is no part of many faults, one gone is)
        off = {s: DTNEW for s in OPNOPOKEY}
        runs += [(f'OS {k} and POKEY', {'OE0' if machine == '400/800' else 'XOS': k, 'POKEY': 'P02', **off}, OPNOPOKEY, 'OK') for k in ('UNKNOWN', 'GONE')]
        runs += [('b2 and ANTIC', {'B2': 1, 'ANTIC': 'VCOUNT', 'PICTURE': DTNEW}, {'PICTURE': 'CANT'}, 'OK')]
        runs += [('new', {s: DTNEW for s in good if s not in ('PIA', *OPRAM, 'ANTIC', 'GTIA', 'POKEY', 'B4', 'OWN')},
                  {s: ('NONE' if machine == '400/800' and s in mkrows.NONE8 else None) for s in good if s not in ('PIA', *OPRAM, 'ANTIC', 'GTIA', 'POKEY', 'B4', 'OWN')}, None)]
        for what, raw, exp, own in runs:
            raw = {s: v for s, v in raw.items() if s in rows}
            r = MenuRun(machine, raw, {'OK': 0, 'BAD': mkrows.BAD, 'CANT': mkrows.CANT, None: DTNEW}[own])
            r.go('MENU')
            res = {k: v for k, v in {**good, **raw, **exp, 'OWN': own or 'CANT'}.items() if v is not None}
            miss += menu_miss(r, machine, res, what)
            if len(miss) > 12:
                return miss
    return miss


def op_suite_menukeys(screens, events, out):
    """Every key, console key and stick direction the menu has, from its loop and in the end's sound: a digit its test at once,
    9 the long memory test (under 16K nothing, and not on the page), SPACE, START and right the chosen line, SELECT and down
    the next, OPTION and up the one before, round the ends; any other key nothing; no input left: the chosen line, or at the
    first the end's sound again. MOVE's whole round, 9 in it. Then the start, from the RAM test."""
    miss = []
    kbbk, sysc = (int(m[1]) for m in re.finditer(r'-d:(?:KBBK|SYSCBK)=(\d+)', head_of(BUILD / 'cart8m-menu.lab', 4096)))
    bank = {0: (0, None), 1: (1, 1), 2: (kbbk, 2), **{n: (2, n) for n in (3, 4, 5, 6)}, 7: (sysc, 7), 9: (1, 8)}
    names = {0: 'ZP0', 1: 'OS1', 2: 'KEYBOARD2', 3: 'CONSOLE3', 4: 'JOYSTICKS4', 5: 'PADDLES5', 6: 'SOUND6', 7: 'PICTURE7', 8: mkrows.table()['lines']['PICK'].split()[-2] + ' ' + mkrows.table()['lines']['PICK'].split()[-1]}
    code = {0: 0x32, 1: 0x1F, 2: 0x1E, 3: 0x1A, 4: 0x18, 5: 0x1D, 6: 0x1B, 7: 0x33, 9: 0x30}
    down = lambda bit: ('JOY', bit)
    run = [('KB', 0x21), ('CON', 1), down(8)]
    acts = [(p, bank[3], None) for p in run] + [(('KB', c), bank[n], None) for n, c in code.items()] + \
        [(p, None, 4) for p in (('CON', 2), down(2))] + [(p, None, 2) for p in (('CON', 4), down(1))] + [(p, None, 3) for p in (('KB', 0x2D), ('KB', 0x3F), down(4))]
    for sound in (False, True):
        for (kind, v), want, sel in acts:
            r = MenuRun('XL/XE')
            r.go('FINAL' if sound else 'MENU')
            if sound:
                sel = sel and {4: 1, 2: 8, 3: 0}[sel]
                want = bank[0] if want and (kind, v) in run else want
            r.hw.presses = [(r.hw.line + 5000, r.hw.line + 8000, kind, v)] if kind != 'JOY' else []
            if kind == 'JOY':
                r.hw.presses = [(r.hw.line + 5000, r.hw.line + 8000, 'JOY', v)]
            got, t = None, r.hw.line + 14000
            while r.hw.line < t and not got:
                got = r.go()
                got = None if got is True else got
            if (got and (got[0], got[1] if want and want[1] is not None else None)) != want:
                miss.append(f'sound {sound} {kind} ${v:02X}: {got}, not {want}')
            elif sel is not None and r.chosen() != names[sel]:
                miss.append(f'sound {sound} {kind} ${v:02X}: {r.chosen()!r} chosen, not {names[sel]!r}')
    def tap(r, kind, v):
        r.hw.presses = [(r.hw.line + 500, r.hw.line + 2000, kind, v)]
        t, got = r.hw.line + 6000, None
        while r.hw.line < t and not got:
            got = r.go()
        return got
    r = MenuRun('XL/XE')
    r.put(RAMTOP=0x20)
    r.go('MENU')
    got = tap(r, 'KB', 0x30)
    miss += [f'9 with 8K: {got}'] * bool(got) + ['9 on the page with 8K'] * ('9=' in r.page()[23])
    # all round by each of MOVE's ways, the keyboard out too: 9 between 7 and 0 (8K: none), its words as they were once left; it runs
    for ramtop, inok in ((0xC0, 7), (0x40, 6), (0x20, 6)):
        for (kind, v), step in ((('CON', 2), 1), (down(2), 1), (('CON', 4), -1), (down(1), -1)):
            r, n = MenuRun('XL/XE'), 9 - (ramtop < 0x40)
            r.put(RAMTOP=ramtop, INOK=inok)
            r.go('MENU')
            row = r.page()[23]
            got = [(tap(r, kind, v), r.chosen())[1] for _ in range(n + 1)]
            want = [names[(3 + step * i) % n] for i in range(1, n + 2)]
            miss += [f'{ramtop:02X}00, {kind} ${v:02X} round: {got}, not {want}'] * (got != want)
            plain = ''.join(chr((c & 127) + 32) for c in r.hw.ram[0x3398:0x33C0]).rstrip()
            miss += [f'row 23 after it: {plain!r}, not {row!r}'] * (plain != row)
    for run1 in run:
        r = MenuRun('XL/XE')
        r.go('MENU')
        for _ in range(4):
            tap(r, 'CON', 4)
        got = tap(r, *run1)
        miss += [f'the long test by {run1}: {got}, not {bank[9]}'] * (got != bank[9])
    for sel, want in ((3, bank[3]), (0, True)):
        r = MenuRun('XL/XE')
        r.put(MSEL=sel, INOK=0)
        r.go('MENU')
        got = r.go()
        miss += [f'no input, line {sel}: {got}, not {want}'] * (got != want)
    # from the RAM test, run again (KEEP): the menu, every result kept; with no picture test 1, all of them again
    for dark in (0, 1):
        r = MenuRun('XL/XE')
        r.put(MSEL=0, KEEP=1, DISPOK=1 - dark)
        got = r.go('TRUN')
        left = [bytes(r.hw.ram[a:b]).hex() for a, b in ((0x356, 0x35D), (r.lab['KEEP'], r.lab['KEEP'] + 1), (r.lab['MMODE'], r.lab['MMODE'] + 1))]
        want = (bank[1], ['ff' * 7, '00', '01']) if dark else (None, ['00' * 7, '00', '00'])
        miss += [f'the RAM test again, no picture {dark}: {got} {left}, not {want}'] * ((got, left) != want)
    # no picture: whatever is pressed at the end, everything runs again
    for kind, v in (('CON', 1), ('CON', 2), ('CON', 4), ('KB', 0x2D), ('KB', 0x1A), ('JOY', 2)):
        r = MenuRun('XL/XE', DISPOK=0)
        r.go('FINAL')
        r.hw.presses = [(r.hw.line + 5000, r.hw.line + 8000, kind, v)]
        got, t = None, r.hw.line + 14000
        while r.hw.line < t and got in (None, True):
            got = r.go()
        got = got, r.hw.ram[r.lab['MSEL']], r.hw.ram[r.lab['KEEP']]
        miss += [f'no picture, the end, {kind} ${v:02X}: {got}, not the RAM test'] * (got[0] in (None, True) or (got[0][0], *got[1:]) != (0, 0, 1))
    return miss[:16]


# (each test's items in order, as its file's head has them)
ITEMS = {2: ('syskb', 'KEYBOARD', 'STUCK UNSEEN'), 3: ('sysb', 'CONSOLE', 'START SELECT OPTION SPEAKER'), 4: ('sysb', 'JOYSTICKS', 'PORT1 PORT2 PORT3 PORT4'),
         5: ('sysb', 'PADDLES', 'PAD1 PAD2 PAD3 PAD4 PAD5 PAD6 PAD7 PAD8'),
         6: ('sysb', 'SOUND', 'TIMER1 RANDOM VOICE1 VOICE2 VOICE3 VOICE4 HELLO TIMER4'), 7: ('sysc', 'PICTURE', 'COLORS MODES')}


def op_suite_menuitems(screens, events, out):
    """tend, in each test's bank: the result it leaves for no item, each one alone, two; test 6's with POKEY's row BAD (none
    left) and not run (as good)."""
    miss = []
    for n, (img, sym, items) in ITEMS.items():
        res = mkrows.row(sym)['results']
        runs = [(0, 'OK', 0), (3, 'MORE', 0)] + [(1 << i, k, 0) for i, k in enumerate(items.split())]
        runs += [(1, None, mkrows.BAD), (1, 'TIMER1', DTNEW), (0, 'OK', DTNEW)] * (n == 6)
        for mask, want, pokey in runs:
            r = SuiteRun('XL/XE', None, img)
            m, ram = r.mpu, r.hw.ram
            ram[0x355 + n], ram[0x34D], ram[r.lab['BADMASK'] + n] = 0xAA, pokey, mask
            r.put(TEST=n)
            m.pc, m.sp = r.lab['TEND'], 0xFF
            while m.pc != r.lab['TRESULT']:
                m.step()
            want = res[want][0] if want else 0xAA
            miss += [f'test {n}, items ${mask:02X}, POKEY {pokey}: {ram[0x355 + n]}, not {want}'] * (ram[0x355 + n] != want)
    return miss[:16]


def op_suite_press(screens, events, out):
    """A tap works from the moment row 22 names the way on, whatever was down before the page came: START, SPACE and right, 0.25 s
    long, as row 22 comes and 0.1 s later, with nothing down before and with the skip's SELECT held 0.2 s into the page's start;
    SPACE held 1 s from before, alone, goes nowhere. Test 1's NOT ALL TESTED and the RAM test's (their first note is the longest), the
    menu's end."""
    miss = []
    ways = {'START': ('CON', 1), 'SPACE': ('KB', 0x21), 'right': ('JOY', 8), 'SELECT': ('CON', 2)}
    for page in ('test 1', 'RAM', 'menu'):
        for held, way, at in [(h, w, t) for h in (None, 'SELECT') for w in ('START', 'SPACE', 'right') for t in (0, .1)] + [('SPACE', None, 0)]:
            r = MenuRun('XL/XE') if page == 'menu' else SuiteRun('XL/XE', None, 'sysa' if page == 'test 1' else 'ram')
            m, lab, ram, line = r.mpu, r.lab, r.hw.ram, lambda: r.hw.line
            if page == 'RAM':
                lab.update({p[2]: int(p[1], 16) for p in map(str.split, lines_of(BUILD / 'cart8m-ram.s2.lab')) if len(p) == 3})
                r.put(INSTAT=0x0F, RAMTOP=0xC0, OSRAM=3)
                ram[0x340:0x35E] = bytes(14) + b'\xFF' + bytes(15)
                r.call('RAMSTART')
            elif page == 'test 1':
                r.put(INSTAT=0x0F, TEST=1, T1NOT=1, T1CS=0, SCRON=1, NEXTVEC=0)
                ram[lab['NEXTVEC'] + 1] = 6
                r.call('BPAGE', lab['BS_T1'])
            r.put(INOK=7)
            ram[0x3370:0x3398] = bytes(40)
            r.hw.presses = [(0, line() + int((.2 if way else 1) * LPS), *ways[held])] if held else []
            m.pc, m.sp, m.p = lab[{'test 1': 'TRESULT', 'RAM': 'CH_OK', 'menu': 'FINAL'}[page]], 0xFF, m.p & ~8 | 4
            on = {'test 1': 0x600, 'RAM': lab.get('TOMENU'), 'menu': 0xBFF0}[page]
            up, banks = None, (bytes(ram[0xA000:0xC000]), (BUILD / 'cart8m-syskb.bin').read_bytes().ljust(0x2000, b'\xFF'))
            while m.pc != on and (up is None or line() < up + 2 * LPS):
                if page == 'RAM' and m.pc in (0x600, 0x606):    # (bank 0's waitrel is in test 2's bank)
                    ram[0xA000:0xC000] = banks[m.pc == 0x600]
                m.step()
                if up is None and any(ram[0x3370:0x3398]):
                    up = line()
                    if way:
                        r.hw.presses = r.hw.presses + [(up + int(at * LPS), up + int((at + .25) * LPS), *ways[way])]
            miss += [f'{page}, {held} held before, {way} {at} s after row 22: ' + ('it went on' if m.pc == on else 'lost')] * ((m.pc == on) != bool(way))
    return miss


def op_suite_pause(noclk, screens, events, out):
    """Tests 2 and 3 have no row with a colour: from the first key to the last nothing but black is ever written to COLPF2, so a stop
    of the CPU at any line of the frame holds black. At the end (--bss 0x0380 --peek 0-56C) all that PAINT can read, 64 bytes, is
    0, and NOCLK is noclk."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if len(on) < 29:
        return [f'{len(on)} of 29 steps']
    low = bytes.fromhex(re.search(r'(?m)^BSS \$0380 \+00:(.*)', out)[1])
    bad = [f'{ln / LPS:.3f} s: the text ${v:02X}' for ln, r, v in events
           if r == 0xD018 and v and (on[4] <= ln / LPS < on[24] or on[27] <= ln / LPS < on[28])]
    return bad[:8] + [f'{len(bad)} writes not black'] * bool(bad) + [f'${0x380 + i:04X}: ${v:02X}' for i, v in enumerate(low[:64]) if v][:8] + \
        [f'NOCLK {low[-1]}, not {noclk}'] * (low[-1] != noclk)


def op_suite_menus(machine, runs, last, own, screens, events, out):
    """The menu each time it shows, half a second after it came: runs in order, [(results, the chosen name's letters)], letter for
    letter but own's, {line: text}; all but the end's quiet, the border black. last: None, or the end's: its border, and the notes (POKEY out: the speaker's) from the last menu's start on, once
    (no more in the 20 s the run goes on, at least). The screen is read every 0.5 s: what came before the read without the menu
    is the last test's (its jingle's last note 0.55 s before, on the 32K tape)."""
    miss, up, seen, t0, at = [], None, [], 0, {}
    for t, sc in sorted(screens.items()):
        rows = {int(m[1]): m[2] for m in re.finditer(r'(?m)^([ \d]\d)\|(.*)$', sc)}
        miss += [f'{t} s: an old page: {rows.get(22)!r}'] * bool(re.search('#(menu|results)$', rows.get(22, '').rstrip()))
        if not rows.get(23, '').upper().startswith(mkrows.table()['lines']['PICK'][:8]):
            up = None
            continue
        up = t if up is None else up
        at[up] = t
        if t - up >= .5:
            p = [re.sub('(START/)[]~]=', r'\1>=', rows.get(n, '')).replace('SELECT/v', 'SELECT/V') for n in range(24)]
            sel = ''.join(c for r in p for c in r if c.islower() or c == '#').replace('#', ' ').upper()
            p = [r.replace('#', ' ').upper().rstrip() for r in p]
            if not seen or seen[-1][1:] != (p, sel, up):
                seen.append((t, p, sel, up))
                t0 = up
    for i, (res, sel) in enumerate(runs):
        if i >= len(seen):
            miss.append(f'the menu {i + 1} never came')
            break
        t, p, got, _ = seen[i]
        want = [own.get(n, w.rstrip()).replace('SELECT/v', 'SELECT/V') for n, w in enumerate(mkrows.page(machine, res, 'MENU'))]
        miss += [f'menu {i + 1}, {t} s, line {n}: {g!r}, not {w!r}' for n, (g, w) in enumerate(zip(p, want)) if g != w]
        miss += [f'menu {i + 1}, {t} s: {got!r} chosen, not {sel!r}'] * (got != sel)
    miss += [f'a menu more: {t} s, {p[0]!r}' for t, p, *_ in seen[len(runs):][:1]]
    for t, end in at.items():
        col = [v for ln, r, v in events if r == 0xD01A and ln <= end * LPS][-1:]
        miss += [f'the menu at {t} s: the border ${col[0]:02X}, a sound before the end'] * (col != [0] and not (last and t == t0))
    if last and seen:
        col, want = last
        end = max(screens)
        if runs[-1][0]['POKEY'] == 'OK':
            miss += carttest._notes(t0 - 0.5, end + 1, tuple(w[:2] for w in want), None, screens, events, out)
        else:                   # (on the console speaker, each note's length)
            import sim
            got = [n / 1000 for t, n, _ in sim.speaker(carttest.spkevents(events)) if t >= (t0 - 0.5) * 1000]
            if len(got) != len(want) or any(abs(n - w[1]) > .04 for n, w in zip(got, want)):
                miss.append(f'the speaker {got}, not {[w[1] for w in want]}')
        cols = [v for ln, r, v in events if r == 0xD01A and ln > (t0 - 0.5) * LPS]
        miss += [f'the border last ${cols[-1] if cols else 0:02X}, not ${col:02X}'] * (not cols or cols[-1] != col)
        miss += [f'only {end - t0:.0f} s of the end'] * (end - t0 < 20)
    return miss[:16]


CHOICE = ('KEYBOARD', 'CONSOLE', 'JOYSTICKS', 'PADDLES', 'SOUND', 'PICTURE')    # (tests 2 to 7's names on the menu, their rows' too)


def menus_of(res, left=()):
    """[(results, chosen)]: the menu after test 1, 2 ... 7 of a run of all, res the last's; left: the tests that show the same before."""
    return [({k: v for k, v in res.items() if k not in CHOICE[i:] or k in left}, (*CHOICE, 'ZP')[i]) for i in range(7)]


def op_suite_menu_checks():
    out = {}
    doom = len(sig_notes(5))
    end = ['--auto', '--on', '~#video#modes@3', 'CON:START', '--on', '~|0-7=TEST&&zp OK', '-', '--onend', '24']
    for x, machine, m in (('800', '400/800', []), ('xl', 'XL/XE', XL3 + ['--basic', '@BASIC'])):
        xl = x == 'xl'
        good = {**(OPX if xl else OP8), **({'XOS': 'K2', 'BASIC': 'OK'} if xl else {})}
        # POKEY out: MOVE to the long test (OPTION; up), START or right runs it, right ends it after its pass and leaves its summary, no
        # letter or arrow of it another font's (the 400/800: a bad bit's summary; its bit
        # clear of copy A and of copy B, $8000-$A7FF: a bad bit there and copy B is never run)
        walk = [('RAM TEST&&=GO ON@1', 'CON:START'), ('~CARTRIDGE  BANK 1', 'CON:SELECT'), ('TEST 1&&=GO ON@1', 'CON:START'),
                *[('~|0-7=TEST@1', 'JOY:UP' if xl else 'CON:OPTION')] * 3, ('~|0-7=TEST@1', 'JOY:RIGHT' if xl else 'CON:START'),
                ('~=END AFTER PASS@3', 'JOY:RIGHT'), ('~ENDING AFTER PASS', '-'), ('~#summary@2', 'JOY:RIGHT'), ('~|0-7=TEST@1', '-')]
        out[f'op-suite-menu-long-{x}'] = (
            'diag-cart-8mbit.car', m + SUITE + SFONT + ['--dtres', dtres(**{n: v for n, v in {**GOODDT[x], 'POKEY': 'GONE'}.items() if n != 'BASIC'}), '--nopokey']
            + ([] if xl else ['--stuck', '7000-7100:5:0']) + sum((['--on', *w] for w in walk), []) + ['--onend', '0.5'],
            [('out', f'on {len(walk) - 1}:', 300), ('out', '!font:', 300)])
        nopia = {k: v for k, v in OPNOPIA.items() if xl or k in CHOICE}
        three = {**good, 'PIA': 'GONE', 'POKEY': 'GONE', 'B2': 0x50, **nopia, **OPNOPOKEY, 'OWN': 'CANT'} | ({'BASIC': 'CANT2'} if xl else {})
        cant = {'PIA': 'GONE'} | ({'SELF': 'CANT'} if xl else {})
        t1bad = lambda i: (0x34, sig_items(30, [dict(i=i)]))
        gtia = dict(CONSOLE='CANT', JOYSTICKS='CANT2', SOUND='CANT2', PICTURE='CANT2')
        for k, res, given, mask, opt, last in ((
                # the verdict's other kinds: not all tested (the RAM test skipped); test 1's items, an OS chip's, BASIC's, the cartridge's own; two banks;
                # a chip the dead test called good, bad since: its code; one item of two tests, the first's name
                ('notall', {k: v for k, v in good.items() if k not in ('B2', 'B3', 'B4', 'XRAM')}, dict(B2=DTNEW, B3=DTNEW, B4=DTNEW), '', ['--con', 'SELECT:5:1'], (0x1C, sig_notes(7))),
                # (test 1 skipped, START 0.25 s after its page came, S just up: op-suite-press)
                ('skip', {**good, 'OWN': 'CANT'}, {}, '', ['--on', '~CARTRIDGE  BANK 1', 'KB:3E'], (0x1C, sig_notes(7))),
                ('os', {**good, 'OE0': 'UNKNOWN'}, {}, '', ['--rompoke', 'E123=00'], t1bad(3)),
                ('own', {**good, 'OWN': 'BAD'}, {}, '', ['--carpoke', f'{suitestart()},{pagebank()}:A010=00'], t1bad(6)),
                ('banks', {**good, 'B2': 16, 'B3': 128, 'OWN': 'CANT'}, {}, '', ['--stuck', '2:5:1', '--stuck', '3:8:1'], (0x34, sig_items(31, [dict(n=2), dict(n=3)]))),
                ('antic', {**good, 'ANTIC': 'VCOUNT', 'PICTURE': 'CANT'}, {}, '', ['--vcounttop', '128'], (0x34, sig_notes(28, 'suite')))) if not xl else (
                ('basic', {**good, 'BASIC': 'UNSTABLE'}, {}, '', ['--basicflaky', 'A000-C000:1'], t1bad(2)),
                ('gtia', {**good, 'GTIA': 'COLL', **gtia}, {}, '', ['--gtiadead'], (0x34, sig_notes(29, 'suite'))),
                ('items', {**good, 'KEYBOARD': 'UNSEEN', 'CONSOLE': 'SPEAKER'}, {}, '', ['--skip', '1', '--deny', 'CONSOLE SPEAKER'], (0x34, sig_notes(5))))) + (
                ('good', good, {}, '', [], (0xC8, sig_notes(3) * 2)),
                ('pia', {**good, 'PIA': 'GONE', **nopia}, cant, '', ['--nopia'], (0x34, sig_notes(26, 'suite'))),
                ('three', three, {**cant, 'POKEY': 'GONE', 'B2': 'NORAM'}, '0000005000',
                 ['--nopia', '--nopokey'] + ([] if xl else ['--stuck', '2:5:1', '--stuck', '2:7:1']),
                 (0x34, sig_items(31, [dict(n=2)]) + sig_notes(27, 'suite')[doom:]))):
            left = {s for s in CHOICE if str(res[s])[:4] == 'CANT'}
            dt = dtres(**{n: v for n, v in {**GOODDT[x], **given}.items() if n != 'BASIC'}) + mask
            out[f'op-suite-menu-{k}-{x}'] = ('diag-cart-8mbit.car', m + SUITE + ['--dtres', dt] + opt + end,
                                             [('fn', 300, functools.partial(op_suite_menus, machine, menus_of(res, left), last, {}))])
        # the first menu, test 1 just done; a run of test 1 alone after a skip in it (its own bank count): NOT ALL TESTED
        first = {k: v for k, v in good.items() if k not in CHOICE}
        out[f'op-suite-menu-new-{x}'] = ('diag-cart-8mbit.car', m + SUITE + ['--dtres', dtres(**GOODDT[x]), '--auto', '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.1'],
                                         [('fn', 100, functools.partial(op_suite_menus, machine, [(first, 'KEYBOARD')], None, {}))])
        # results kept, test 3's fault with them: test 1 skipped, SELECT and OPTION not seen, test 3 again left with X, the
        # RAM test again, the long memory test and back
        some = {**first, 'OWN': 'CANT'}
        bad = {**some, 'CONSOLE': 'MORE'}
        on = lambda *a: sum((['--on', c, k] for c, k in a), [])
        out[f'op-suite-menu-kept-{x}'] = (
            'diag-cart-8mbit.car', m + SUITE + ['--dtres', dtres(**GOODDT[x])] + on(
                ('RAM TEST&&=GO ON@1', 'KB:21'), ('~CARTRIDGE  BANK 1', 'KB:3E'), ('TEST 1&&=GO ON@1', 'KB:21'),
                ('~|0-7=TEST@2', 'KB:1A'), ('ONE DEAD?@1', 'KB:21'), ('~CONSOLE SPEAKER@3', 'KB:2B'), ('TEST 3 @1', 'KB:21'),
                ('~|0-7=TEST@2', 'KB:1A'), ('ONE DEAD?@1', 'KB:16'),
                ('~|0-7=TEST@2', 'KB:32'), ('~RAM TEST&&TESTING', '-'), ('RAM TEST&&=GO ON@1', 'KB:21'),
                ('~|0-7=TEST@2', 'KB:30'), ('END AFTER PASS@1', 'KB:21'), ('#summary@1', 'KB:21'), ('~|0-7=TEST@2', '-')) + ['--onend', '0.5'],
            [('fn', 300, functools.partial(op_suite_menus, machine, [
                (some, 'KEYBOARD'), (bad, 'JOYSTICKS'), (bad, 'CONSOLE'), (bad, 'OS' + ' D' * (not xl)), (bad, 'OS' + ' D' * (not xl))], None, {}))])
    good = {**OPX, 'XOS': 'K2', 'BASIC': 'OK'}
    out['op-suite-menu-tape'] = ('diag-32k-xl-xe.cas', XL3 + ['--basic', '@BASIC'] + end,
                                 [('fn', 330, functools.partial(op_suite_menus, 'XL/XE', menus_of(good), (0xC8, sig_notes(3) * 2),
                                                                {23: f"{mkrows.table()['lines']['PICK'].split()[0]:<31}XL/XE 64K"}))])
    # (its own fault: D4 from the end of the program up (IMGEND, the build's: a page of the program itself with it is
    # a tape not loaded right, one long, before any test), but for the last screen block, $BC00: the screen there, never at
    # $3C00, in the program itself; no ROM is read by a program in bad RAM)
    out['op-suite-menu-tape-banks'] = ('diag-32k-xl-xe.cas', XL3 + ['--basic', '@BASIC', '--stuck', f"{carttest.imgbss('diag-32k-xl-xe', 'IMGEND'):04X}-BC00:5:0"] + end,
                                       [('fn', 330, functools.partial(op_suite_menus, 'XL/XE', menus_of(
                                           {**good, 'B2': 16, 'B3': 16, 'XOS': 'CANT2', 'SELF': 'CANT2', 'BASIC': 'CANT2', 'OWN': 'CANT'}),
                                           (0x34, sig_items(31, [dict(n=2), dict(n=3)])), {23: f"{mkrows.table()['lines']['PICK'].split()[0]:<31}XL/XE 64K"}))])
    return out


# Every way to the menu probes the chips (Task RM's review, I1: stage2.asm's no_os): GTIA's collisions dead, the RAM test
# skipped with S a few seconds in (on XL3 in its under-the-OS part), START at test 1's result: the menu names GTIA. -good: no
# fault, NOT ALL TESTED. They start in the suite and press by what the screen says.
CHECKS.update({f'rm-skip{c}': ('diag-cart-8mbit.car', m + SUITE + ['--on', f'~RAM TEST&&=SKIP@{at}', 'KB:3E', '--on', 'CARTRIDGE  OK@1.2', 'CON:START',
                                                                 '--on', '~|0-7=TEST@0.8', '-', '--onend', '0.5'],
                               [(150, '|0-7=TEST')] + ([(150, 'GTIA       BAD: '), (150, ' 0|FAULT: GTIA\n')] if c != '-good' else
                                                      [(150, ' 0|NOT ALL TESTED\n'), (150, '!BAD: ')]))
               for c, m, at in (('', ['--gtiadead'], 6), ('-xl', XL3 + ['--gtiadead'], 16), ('-good', [], 4))})
CHECKS.update({'op-suite-menu-rows': (None, [], [('fn', 0, op_suite_menurows)]),
               'op-suite-menu-keys': (None, [], [('fn', 0, op_suite_menukeys)]),
               # the CPU held 0.3 s and more at each [Atari] key in test 2 (the MiSTer core's pause: right Alt is both), ten times, each at
               # another place in the frame; and the same keys with VCOUNT stuck at 116, below the rows, from test 2 on
               **{f'op-suite-pause{k}': ('diag-cart-8mbit.car', SUITE + v + ['--bss', '0x0380', '--peek', '0-56C', '--dtres', dtres(**GOODDT['800'])] + sum((['--on', *w] for w in (
                   ('RAM TEST&&=GO ON@1', 'KB:21'), ('~CARTRIDGE  BANK 1', 'KB:3E'), ('TEST 1&&=GO ON@1', 'KB:21'), ('~|0-7=TEST@1', 'KB:1E'),
                   *[w for i in range(10) for w in (('~PRESS EVERY@.7', f'KB:27,HALT:{.3 + i * .0017:.4f}'), ('~PRESS EVERY@.7', f'KB:{0x15 + i:02X}'))],
                   ('~PRESS EVERY@1', 'CON:START'), ('~=MENU@2', 'KB:21'), ('~|0-7=TEST@2', 'CON:START'), ('~ONE DEAD@1', 'CON:SELECT'), ('~ONE DEAD@1', '-'))), [])
                   + ['--onend', '0.5'], [('fn', 150, functools.partial(op_suite_pause, n))])
                  for k, v, n in (('', [], 0), ('-vc', ['--vcountstuck', '116', '--vcountat', '34'], 1))},
               'op-suite-press': (None, [], [('fn', 0, op_suite_press)]),
               'op-suite-menu-items': (None, [], [('fn', 0, op_suite_menuitems)]), **op_suite_menu_checks()})


PAGE = 512              # a word's samples: whole pages of this many
HOLD = 0xF0             # a hold in a word's bytes: this, then its count (speak.asm's WHOLD)
HOLD_MIN = 6            # the shortest hold (tools/mkwords.py)
                        # (255) and the plain byte after it
RAMP = 78               # its ramps: 5 ms of samples (tools/mkwords.py), to and from PIN
PIN, PIN_RUN = 7, 16    # mkwords.py's pin: a stretch within levels 7-8 this long is 7 (the
                        # console speaker's rest: the flow-first plan's Task 12)
STEP = 14               # the largest step between two samples in any word (measured: Kokoro's
                        # af_heart, random's d burst, 15 then 1; espeak's words had 11)
LINE = 104              # cycles between two samples at most (a scan line has 105
                        # for the CPU with the screen off)
SKSTAT, CONSOL, TRIG0, PBCTL, WSYNC = 0xD20F, 0xD01F, 0xD010, 0xD303, 0xD40A
VCOUNT = 0xD40B


def levels(name):
    """Word name's file (src/deadtest/words/<name>.bin) decoded: a byte is
    two samples (levels 0-15, high nibble first), or HOLD and a count: the
    level before it that many more samples (tools/mkwords.py). Returns its
    samples; the plain bytes, each the index of its second sample (the
    player writes AUDC1 for those two, then looks at the keys); the holds,
    each (the index of its first sample, its count); and what breaks
    mkwords.py's rules: a hold of fewer than HOLD_MIN, a hold at a page's
    last byte (the pages counted from the file's end: its count would be
    the next page's first byte), a hold after a hold (no look at the keys
    between them), the file ending inside one."""
    d = (WORDDIR / f'{name}.bin').read_bytes()
    q, plain, holds, why, i, held = [], [], [], [], 0, False
    while i < len(d):
        if d[i] != HOLD:
            q += [d[i] >> 4, d[i] & 15]
            plain.append(len(q) - 1)
            i, held = i + 1, False
            continue
        if i + 1 == len(d):
            why.append('ends inside a hold')
            break
        if d[i + 1] < HOLD_MIN:
            why.append(f'a hold of {d[i + 1]} at byte {i}')
        if (len(d) - 1 - i) % 256 == 0:
            why.append(f"a hold at a page's last byte (byte {i})")
        if held:
            why.append(f'a hold after a hold (byte {i})')
        holds.append((len(q), d[i + 1]))
        q += [q[-1] if q else 0] * d[i + 1]
        i, held = i + 2, True
    return q, plain, holds, why


def pinruns(q):
    """[(start, end)]: the stretches of PIN_RUN samples or more within
    levels 7-8 (mkwords.py's pin makes them all PIN)."""
    out, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and 7 <= q[j] <= 8:
            j += 1
        if j - i >= PIN_RUN:
            out.append((i, j))
        i = max(j, i + 1)
    return out


KEYGAP = 786            # scan lines between two looks at the keys at most: 50 ms
TAPLINES = 1900         # (a key down 120 ms)


class WordRun:
    """The word banks as py65 runs them (the build's banks, build/dead<N>.bin):
    a word from the first one's $A003 with A its number, as XBANK enters
    it (y, s: Y's and S's start), to the bank switch that leaves the word
    banks. Reads: the cartridge, and the keys' looks (speak.asm's NOTEK: CONSOL, port A;
    START down for TAPLINES from tap). Writes: WSYNC, AUDC1, CONSOL (the
    speaker), AUDCTL and the notes in store 1; any other is a miss. The bank switch
    itself ($BFF0: XBANK) is done here, as the cartridge does it: bank X,
    then $A003."""

    def __init__(self, first, n, notes):
        self.notes, self.tap = notes, 0
        self.wbanks = range(first, first + n)
        self.img = {b: (BUILD / f'dead{b}.bin').read_bytes() for b in self.wbanks}

    def __getitem__(self, a):
        if 0xA000 <= a < 0xC000:
            d = self.img[self.bank]
            return d[a - 0xA000] if a - 0xA000 < len(d) else 0xFF
        if a == CONSOL:                 # (a look: speak.asm's NOTEK, whose notes are never read: a miss)
            self.looks.append(self.mpu.processorCycles)
            return 0xFF ^ (self.tap <= len(self.lines) < self.tap + TAPLINES)
        if a == 0xD300:
            return 0xFF
        self.miss.add(f'a read of ${a:04X}')
        return 0xFF

    def __setitem__(self, a, v):
        if a == WSYNC:
            self.lines.append(self.mpu.processorCycles)
        elif a == AUDC1:
            self.aud.append((len(self.lines), v))
        elif a == CONSOL:
            self.spk.append((len(self.lines), v))
        elif a in self.note:
            self.note[a] = v
        elif a in (0x466E, 0x866E):     # (the console keys' note, where stores 2 and 3 have it)
            self.also[a] = v
        elif a != 0xD208:
            self.miss.add(f'a write of ${a:04X}')

    def run(self, entry, y, s):
        """(its misses, the AUDC1 writes [(the WSYNC writes before it, the
        value)], the most cycles between two WSYNC writes, the bank it
        left for); the CONSOL writes the same way in self.spk."""
        from py65.devices.mpu6502 import MPU
        self.bank, self.aud, self.lines, self.miss, self.spk = self.wbanks[0], [], [], set(), []
        self.note, self.looks, self.also = dict.fromkeys(self.notes, 0xFF), [], {}
        m = self.mpu = MPU(memory=self, pc=0xA003)
        m.a, m.x, m.y, m.sp = entry, self.bank, y, s
        for _ in range(4_000_000):
            if m.pc == XBANK:               # sta $D500,x / jmp $A003
                if m.x not in self.wbanks:
                    break
                self.bank = m.x
                m.pc = 0xA003
                m.processorCycles += 8
                continue
            m.step()
        else:
            self.miss.add('never left the word banks')
        if m.sp != s:
            self.miss.add(f'S ${m.sp:02X}')
        gap = max((b - a for a, b in zip(self.lines, self.lines[1:])), default=0)
        return sorted(self.miss), self.aud, gap, m.x


def words():
    """--words: every word's file (src/deadtest/words/*.bin, decoded: levels()): its
    holds by mkwords.py's rules; its samples whole pages; its first and
    last level 0, a voice that is off; the 5 ms after its first and before
    its last level 0 (its ramps) step by 1 at most and stay under 8 (the
    console speaker's bit clear: no click there either), and no two samples
    anywhere by more than STEP (the most the words have: the speech's own);
    pinned (mkwords.py's pin: no stretch of PIN_RUN samples or more within
    levels 7-8 holds an 8, so the speaker rests in a silence). The player: op-word-regs."""
    bad, files = [], sorted(WORDDIR.glob('*.bin'))
    lev = {f.stem: levels(f.stem) for f in files}
    most = nholds = held = 0
    for name, (q, plain, holds, rules) in lev.items():
        steps = [abs(b - a) for a, b in zip(q, q[1:])]
        end = max((i for i, x in enumerate(q) if x), default=0) + 1
        most = max(most, max(steps, default=0))
        nholds += len(holds)
        held += sum(k for _, k in holds)
        eight = next((i for i, j in pinruns(q) if 8 in q[i:j]), None)
        why = (rules[0] if rules else
               'not whole pages of samples' if len(q) % PAGE or not q else
               f'starts at level {q[0]}' if q[0] else f'ends at level {q[-1]}' if q[-1] else
               'a ramp steps by more than 1' if max(steps[:RAMP] + steps[end - RAMP:end]) > 1 else
               'a ramp reaches 8 (the speaker set)' if max(q[:RAMP] + q[end - RAMP:end]) > PIN else
               f'a step of {max(steps)}' if max(steps) > STEP else
               f'not pinned: an 8 in a stretch of levels 7-8 from sample {eight}'
               if eight is not None else None)
        if why:
            bad.append(f'{name}.bin: {why}')
    total = sum(len(q) for q, _, _, _ in lev.values())
    print(f'words: {len(files)} files, {total} samples, {held} of them in {nholds} holds, '
          f'the largest step {most}: {"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


TAIL_RUN = bytes.fromhex('A2009D00D54C00A0')     # $BFE0: bank 0's cold start
TAIL_DIAG = bytes.fromhex('8D')                  # $BFE8: sta $D500+DEADBK (the build's),
TAIL_DIAG2 = bytes.fromhex('D54C00A0')          # jmp $A000
TAIL_XBANK = bytes.fromhex('9D00D54C03A0')       # $BFF0
HEAD_SUITE = bytes.fromhex('E0BF0080E8BF')       # $BFFA: run, in, diag, init $BFE8
HEAD_DEAD = bytes.fromhex('E0BF000406A0')        # dead banks: ordinary, init $A006


def layout(raw, name):
    """Every bank's tail as the plan's table says; the dead banks (jmp at
    $A000 and $A003, rts at $A006: one run from DEADBK, the build's, to test 2's)
    carry the ordinary header and a right CRC32, every other bank the
    diag header, whose $BFE8 selects DEADBK; every sum right; the code
    banks (0-2), test 2's (kbbank(), D3's FX9: a system bank's JMP $BFE0,
    then JMP warm) and test 7's (sysbank(), the flow-first plan's Task 18:
    a system bank's too) a right CRC32 too. The chips' bank (chipbank(),
    D3's FX5) is test 2's since the bank-budget study's BB1, and bank 0's
    stub calls its chipchk there: STA $D500+KBBK, JSR CHIPCHK (test 2's
    bank's label), STA $D500, RTS."""
    import zlib
    bad = []
    banks = [raw[i:i + 0x2000] for i in range(0, len(raw), 0x2000)]
    chip, kb, ckat = chipbank(), kbbank(), syskb_labels().get('CHIPCHK')
    sc = sysbank()
    stub = (bytes([0x8D, kb, 0xD5, 0x20, ckat & 0xFF, ckat >> 8, 0x8D, 0x00, 0xD5, 0x60])
            if None not in (kb, ckat) else None)
    if chip is None or chip != kb:
        bad.append(f"the chips' bank {chip}: not test 2's ({kb}: system/main.asm's CHIPIN)")
    if stub is None or stub not in banks[0]:
        bad.append(f"bank 0: no stub calling test 2's bank's chipchk (stage2.asm's ck_src: "
                   f"STA $D500+{kb}, JSR {ckat if ckat is None else f'${ckat:04X}'}, STA $D500, "
                   f'RTS)')
    if kb is None or banks[kb][:4] != bytes.fromhex('4CE0BF4C'):
        bad.append(f"test 2's bank {kb}: not a system bank's entries (JMP $BFE0, then a JMP)")
    if sc is None or banks[sc][:4] != bytes.fromhex('4CE0BF4C'):
        bad.append(f"test 7's bank {sc}: not a system bank's entries (JMP $BFE0, then a JMP)")
    dead = [i for i, b in enumerate(banks)
            if i >= 3 and b[0] == 0x4C and b[3] == 0x4C and b[6] == 0x60]
    if dead != list(range(DEADBK, kb or 0)):
        bad.append(f"dead banks {dead}: want a run from bank {DEADBK} (DEADBK) to test 2's, {kb}")
    for i, b in enumerate(banks):
        want = HEAD_DEAD if i in dead else HEAD_SUITE
        for at, exp in ((0x1FE0, TAIL_RUN), (0x1FE8, TAIL_DIAG + bytes([DEADBK]) + TAIL_DIAG2),
                        (0x1FF0, TAIL_XBANK), (0x1FFA, want)):
            if b[at:at + len(exp)] != exp:
                bad.append(f'bank {i} ${0xA000 + at:04X}: {b[at:at + len(exp)].hex()} != {exp.hex()}')
        if (sum(b) - b[0x1FEE] - b[0x1FEF]) & 0xFFFF != b[0x1FEE] | b[0x1FEF] << 8:
            bad.append(f'bank {i}: sum wrong')
        if ((i < 3 or i in dead or i in (kb, sc))
                and struct.unpack('<I', b[0x1FF6:0x1FFA])[0] != zlib.crc32(b[:0x1F00])):
            bad.append(f'bank {i}: CRC32 wrong')
    print(f"{name}: {len(banks)} banks, dead banks {DEADBK}-{dead[-1] if dead else '-'}, the chips' bank "
          f"{chip} (test 2's), test 2's {kb}, test 7's {sc}: "
          f"{'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad) + font_layout(banks, chip)


def font_layout(banks, chip):
    """The suite's own font where its screens take it from (build.py's
    fonts(), build/sfont.bin): bank 0's at $BC00 (characters 0-63), and
    after it at $BE00 the keyboard test's arrows ($5C-$5F) and bar ($7C) for
    the system banks' copy in RAM; the chips' bank's (test 2's since BB1)
    at $BC00 (characters 0-63: the RAM test's screen while that bank is in,
    whose title bar GTIA's collision probe needs lit; system/main.asm's
    CHIPIN); every row's bank's and every page's bank's (its own place there: PG_FONT)."""
    sfont = (BUILD / 'sfont.bin').read_bytes()
    want = [(0, 0x1C00, sfont[:0x200], 'characters 0-63'),
            (0, 0x1E00, sfont[0x2E0:0x300] + sfont[0x3E0:0x3E8], 'the arrows and the bar')]
    want += [(chip, 0x1C00, sfont[:0x200], 'characters 0-63')] if chip is not None else []
    syms = ridsyms()
    dfont = sfont[:0x1E0] + bytes.fromhex('000000c66c381000') + sfont[0x1E8:0x200]      # (store.asm's DFONT: $3C the down arrow)
    want += [(syms['ROWB'] + r, 0x1C00, dfont, 'characters 0-63, the dead test\'s down arrow') for r in range(len(OPROWS))]
    want += [(b, labels_of(BUILD / f'dead{b}.lab')['PG_FONT'] - 0xA000, dfont, 'characters 0-63, the dead test\'s down arrow')
             for b in range(syms['PAGEBK'], syms['PAGEBK'] + 3)]
    bad = [f'bank {b} ${0xA000 + at:04X}: not the font ({what})'
           for b, at, data, what in want if banks[b][at:at + len(data)] != data]
    print(f"the suite's font in bank 0, the chips' bank, the rows' and the page's: "
          f"{'PASS' if not bad else 'FAIL'}")
    for m in bad:
        print(' ', m)
    return len(bad)


SIZES = {'imp': 1, 'acc': 1, 'imm': 2, 'zpg': 2, 'zpx': 2, 'zpy': 2, 'inx': 2, 'iny': 2,
         'rel': 2, 'abs': 3, 'abx': 3, 'aby': 3, 'ind': 3}
STACKOPS = {0x00: 'BRK', 0x08: 'PHP', 0x20: 'JSR', 0x28: 'PLP', 0x40: 'RTI', 0x48: 'PHA',
            0x60: 'RTS', 0x68: 'PLA'}


def static():
    """The standalone's stage B (SBBEG-SBEND) uses no stack,
    no zero-page or indirect addressing, no unknown opcode, and reads
    nothing at $C000-$FFFF but the chips ($D000-$D7FF): every instruction,
    in order. (The cartridge's banks: op-row-regs, op-word-regs.)"""
    from py65.devices.mpu6502 import MPU
    lab = labels_of(BUILD / 'deadstd.lab')
    code = (BUILD / 'deadstd.bin').read_bytes()
    table = MPU().disassemble
    pc, n, bad = lab['SBBEG'], 0, []
    while pc < lab['SBEND']:
        op = code[pc - 0xA000]
        mnem, mode = table[op]
        size = SIZES[mode]
        arg = int.from_bytes(code[pc - 0xA000 + 1:pc - 0xA000 + size], 'little')
        why = (STACKOPS.get(op) or ('an unknown opcode' if mnem == '???' else None)
               or (f'{mode} addressing' if mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny', 'ind')
                   else None)
               or ('an OS ROM read' if mode in ('abs', 'abx', 'aby') and arg >= 0xC000
                   and not 0xD000 <= arg < 0xD800 and mnem not in ('STA', 'STX', 'STY', 'JMP')
                   else None))
        if why:
            bad.append(f'${pc:04X} {mnem} ${arg:04X}: {why}')
        n += 1
        pc += size
    print(f'stage B: {n} instructions, ${lab["SBBEG"]:04X}-${lab["SBEND"] - 1:04X}: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return (len(bad) + static_vstuck() + static_piaa()
            + static_pokey() + static_timers() + static_bus() + static_pb_safe()
            + static_ctl_safe() + static_serial() + static_pokparts()
            + static_pia_writes(table)
            + static_suite_vcount() + static_suite_piachk() + static_signals()
            + static_tables() + static_known_gaps() + static_hintrows())


LSTLINE = re.compile(r'^\s*\d+ ([0-9A-F]{4}) ((?:[0-9A-F]{2} )*[0-9A-F]{2})(?: \+)?\s+(.*)$')


def dead_stems():
    """The dead test's banks as this build makes them, their files' stems in build/, and the
    standalone's."""
    syms = ridsyms()
    return [f'dead{b}' for b in range(DEADBK, syms['WORDB'] + syms['WORDN'])] + ['deadstd']


def labels_of(path):
    """A bank's MADS label file (build.py's -t): {NAME: address}."""
    lab = {}
    for line in lines_of(path):
        p = line.split()
        if len(p) == 3:
            lab[p[2].upper()] = int(p[1], 16)
    return lab


STORES = ('STA', 'STX', 'STY', 'INC', 'DEC', 'ASL', 'LSR', 'ROL', 'ROR')


def lst_stores(path, table):
    """A bank's writes to memory from its MADS listing (read as lst_jumps
    reads it): [(pc, mnemonic, mode, operand)], one for each line whose
    bytes are a STA, STX, STY, INC, DEC, ASL, LSR, ROL or ROR on memory
    and whose source names that mnemonic (with MADS's forced width, .w or
    .b, as stage B's sta.w, too)."""
    out = []
    for ln in lines_of(path):
        m = LSTLINE.match(ln.rstrip('\n'))
        if not m:
            continue
        b = bytes.fromhex(m[2].replace(' ', ''))
        mnem, mode = table[b[0]]
        words = [re.sub(r'\.[WB]$', '', w.upper()) for w in m[3].split(';')[0].split()[:2]]
        if (mnem not in STORES or mode in ('acc', 'imp') or mnem not in words
                or len(b) != SIZES[mode]):
            continue
        out.append((int(m[1], 16), mnem, mode, int.from_bytes(b[1:], 'little')))
    return out


def code_labels(lab):
    """A bank's labels that can name code: [(address, name)] sorted, from
    its .lab, but the chips' ($D000-$D7FF) and zero page."""
    return sorted((a, n) for n, a in lab.items() if 0x0100 <= a < 0xC000 and n != 'T_PASSH')


def site_of(labels, pc):
    """The labels at the nearest address at or below pc (code_labels'
    list): the names a site goes by (several can share an address)."""
    best = max((a for a, _ in labels if a <= pc), default=None)
    return sorted(n for a, n in labels if a == best)


# Every PIA write the dead test's banks make, by its site (the nearest
# label at or before it): the PIA write table's rows
# (.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md, sections 2.1
# and 6.3; the flow-first plan's Task 6). W1 the cold start's $3C (the
# standalone's; the 8 Mbit's after its probe passed, the table's N6), W2-W4
# stage B's set-up, W5 its masks and flags, W6 bank 1's mask out (the
# 8 Mbit's) or bank 3's (the standalone's), W8 stage A's machine test, W9
# its self-test switch (the first read's, mxl, and each later pass's, mx_p:
# the flow-first plan's Task 16), W10 the sticks' PACTL bit 2, W11 START's flag, W12
# the node page, W13 and W14 a key's flag (W16 to W18 went with the ROM
# phase); P_PIAF the probe (N2, N3, N5); the
# standalone's sbdone DDRA $FF (its md5).
PIA_SITES = [(r'(ROWTEST\d+\.RT_(PIA|XOS|SELF|MMU)\d+\.)?P_PIAF\d+\.', 'P_PIAF'),
             (r'ROWTEST\d+\.RT_SELF\d+\.SE_[1NO]$', 'SELF'),      # (port B: the self-test in; none: bit 7 high and low again, a bank's? all back)
             (r'ROWTEST\d+\.RT_MMU\d+\.(MU_[R1]|MM_[DGX]|MB_[126]|PBTWO|PB_N)$', 'MMU'),     # (port B all outputs, each ROM out and in by mmu.asm's copy, OS STAYS IN: bit 0 a bank's? (pbtwo.asm), Atari's four banks and main RAM by its second, all back)
             (r'RD_SET$', 'the start'), (r'PG_K1$', 'the page'),     # (the page's: PACTL, the PIA found good)
             (r'C_PK$', 'W1'), (r'STAGEB$', 'W2-W4'), (r'C(23|3|21)[BC]$', 'W5'), (r'C3[US]$', 'W6'),   # (the standalone's)
             (r'SB_8F$', 'sbdone'), (r'TK_(L|PA)$', 'W10')]


def static_pia_writes(table):
    """Every write to the PIA ($D300-$D303) in every dead bank and the
    standalone (dead_stems(); their listings: lst_stores) is at a site the
    PIA write table lists (PIA_SITES), and P_PIAF (probe.asm: the flow-first
    plan's Task 6) is, once, in the start (each round's probe), the PIA row's bank (its check: row.asm), an
    XL/XE's OS row's test, SELF-TEST's and the MMU's (port B's) and the RAM rows' test
    (bank 2 on an XL/XE: ramrow.asm),
    no other; in each, its writes are its test values alone, an STA right
    after LDA #$00 or #$04 ($D303's $00 once, $D301's $04 and $00 five
    times, the fifth the bad way's $00 while $D303's bit 2 reads clear,
    the review's M2: no bit of PB0, PB1, PB4-PB7 wherever they land), and its
    put-back, STX $D301 and STX $D303 on its ok and sel ways (the one the
    carry picks: what X was loaded from), none on its bad way (the
    flow-first plan's Task 9 fix round, ruling M-a: a read there is no
    evidence of what the register held); no write to $D300 or $D302."""
    bad, seen, pfb, pfn = [], {}, [], {}
    syms = ridsyms()
    pia_row = syms['ROWB']
    # (the rows with the PIA's probe: its own, and an XL/XE's OS and SELF-TEST, port B's;
    # and the RAM rows' test, for an XL/XE's bank 2: ramrow.asm's rj_p)
    prows = [f"dead{syms['XOSBK'] if r['sym'] == 'XOS' else pia_row + i}" for i, r in enumerate(mkrows.table()['rows'])
             if r['sym'] in ('PIA', 'XOS', 'SELF', 'MMU')] + [f"dead{syms['RAMBK'] + s}" for s in range(4)]
    want_pf = {f'dead{DEADBK}', *prows}
    for stem in dead_stems():
        path = BUILD / f'{stem}.lab'
        labels = code_labels(labels_of(path))
        code = {pc: (m, a) for pc, m, a in lst_code(path.with_suffix('.lst'))}
        order = sorted(code)
        pf = []
        for pc, mnem, mode, arg in lst_stores(path.with_suffix('.lst'), table):
            if mode != 'abs' or not 0xD300 <= arg <= 0xD303:
                continue
            names = site_of(labels, pc)
            row = next((w for rx, w in PIA_SITES for n in names if re.match(rx, n)), None)
            if row is None:
                bad.append(f'{stem} ${pc:04X} {mnem} ${arg:04X} at {",".join(names) or "?"}: '
                           f'a PIA write the table lists nowhere')
                continue
            seen[row] = seen.get(row, 0) + 1
            if row != 'P_PIAF':
                continue
            pf.append((mnem, arg))
            i = order.index(pc) if pc in code else -1
            prev = code[order[i - 1]] if i > 0 else None
            if arg in (0xD300, 0xD302):
                bad.append(f'{stem} ${pc:04X}: P_PIAF writes ${arg:04X} (never $D300 or $D302)')
            elif mnem == 'STA' and (prev is None or prev[0] != 'LDA'
                                    or prev[1].upper() not in ('#0', '#4', '#$00', '#$04')):
                bad.append(f'{stem} ${pc:04X}: P_PIAF STA ${arg:04X} after {prev}, not LDA #$00 '
                           f'or #$04 (its test values)')
            elif mnem not in ('STA', 'STX'):
                bad.append(f'{stem} ${pc:04X}: P_PIAF {mnem} ${arg:04X}')
        if pf:
            pfb.append(stem)
            got = sorted(f'{m} ${a:04X}' for m, a in pf)
            one = ['STA $D303'] + ['STA $D301'] * 5 + ['STX $D301'] * 2 + ['STX $D303'] * 2
            k, rest = divmod(len(got), len(one))
            pfn[stem] = k
            if rest or got != sorted(one * k):
                bad.append(f'{stem}: P_PIAF writes {got}, not (each time it is there) $D303 '
                           f'$00 once, $D301 $04 and $00 '
                           f'(5), and the put-back STX $D301, STX $D303 on the ok and sel ways '
                           f'(2 each: none on the bad way, ruling M-a)')
    if set(pfb) != want_pf:
        bad.append(f'P_PIAF in {", ".join(sorted(pfb)) or "no bank"}, not '
                   f'{", ".join(sorted(want_pf))} (the start, the PIA row, the OS, SELF-TEST and MMU rows, the RAM rows)')
    odd = {s: k for s, k in pfn.items() if k != 1}
    if odd:
        bad.append(f'P_PIAF {odd} times, not once')
    print(f'every PIA write in the dead banks at a site the PIA write table lists '
          f'({", ".join(f"{k} {v}" for k, v in sorted(seen.items()))}); P_PIAF in '
          f'{len(pfb)} banks, its test values $00 and $04 alone and its put-back: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


                                                                                # counts the others)


def static_vstuck():
    """sim.py's --vcountstuck N, the model the wait-vc checks run on: over
    two frames (NTSC and PAL), VCOUNT reads N on every line while each
    WSYNC write still takes the CPU to the next line (the beam goes on);
    without it, VCOUNT is the line / 2 (each value on two lines)."""
    import sim
    from py65.devices.mpu6502 import MPU
    bad = []
    for pal in (False, True):
        for n in (None, 0, 200):
            hw = sim.Atari(0, None, False, False, pal, [])
            hw.vstuck = n
            hw.mpu = MPU(memory=hw)
            for ln in range(2 * hw.frame_lines):
                want = (ln % hw.frame_lines) // 2 if n is None else n
                if hw.line != ln or hw[VCOUNT] != want:
                    bad.append(f'{"PAL" if pal else "NTSC"}, --vcountstuck {n}: line {hw.line} '
                               f'(not {ln}), VCOUNT {hw[VCOUNT]} (not {want})')
                    break
                hw[WSYNC] = 0
    print(f'sim.py --vcountstuck: VCOUNT reads N on every line, WSYNC goes on: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


SRC = BUILD.parent / 'src'
VCDIRS = ('system', 'common', 'tape2', 'cart', 'rommap')   # the suite's and the ROM map's
BRANCHOPS = {'BCC', 'BCS', 'BEQ', 'BNE', 'BMI', 'BPL', 'BVC', 'BVS', 'JMP'}
# loops that read VCOUNT and are not waits (file, the loop's label): named
VCWORK = {('common/report.asm', 'dl_al'): "delay's alignment: it ends at two reads alike, at once with "
                                           'VCOUNT stuck, about 256 turns of 20 cycles on an empty bus',
          ('rommap/main.asm', 'main'): "the ROM map's main loop: SELECT and the work "
                                       'between reads go on whatever VCOUNT says',
          ('rommap/main.asm', 'w_rd'): 'the window: it ends after the 8 reads (readcp '
                                       'counts kread)'}
ASMLINE = re.compile(r'^(?P<label>[A-Za-z_@?][\w@?]*)?\s*(?P<op>\.?\w+)?\s*(?P<arg>[^;]*)')


def static_suite_vcount():
    """Every wait is counted (D3's FX3): no backward branch or JMP in
    src/system, src/common, src/tape2, src/cart or src/rommap closes a loop
    that reads VCOUNT unless the loop (its label's line to the branch)
    also decrements a counter (DEX, DEY or DEC). Each file's lines as
    MADS assembles them: a branch goes to the nearest definition of its
    label above it, so a label defined in both halves of an .ifdef is
    each half's own. Not counted, and named: the loops under .ifdef
    BAREVC (an image with no room for the counts keeps the old waits:
    build.py gives BAREVC and prints which images) and VCWORK's loops,
    which aren't waits."""
    loops, bad, bare, work = 0, [], {}, {}
    for d in VCDIRS:
        for f in sorted((SRC / d).glob('*.asm')):
            name = f'{d}/{f.name}'
            rows, stack, defs = [], [], {}
            for i, raw in enumerate(f.read_text(encoding='latin-1').splitlines()):
                m = ASMLINE.match(raw)
                lab, op = m['label'], (m['op'] or '').upper()
                arg = m['arg'].strip()
                if op in ('.IFDEF', '.IFNDEF'):
                    stack.append([arg.split()[0] == 'BAREVC', op == '.IFDEF'])
                elif op in ('.IF', '.MACRO'):
                    stack.append([False, True])
                elif op == '.ELSEIF':
                    stack[-1][0] = False
                elif op == '.ELSE':
                    stack[-1][1] = not stack[-1][1]
                elif op in ('.ENDIF', '.ENDM'):
                    stack.pop()
                fenced = any(b and pos for b, pos in stack)
                if lab and op != '=' and not arg.startswith('='):
                    defs.setdefault(lab.lower(), []).append(i)
                rows.append((op, arg, fenced))
            for i, (op, arg, fenced) in enumerate(rows):
                if op not in BRANCHOPS or not arg:
                    continue
                at = [j for j in defs.get(arg.split()[0].lower(), []) if j <= i]
                if not at:
                    continue            # (forward, or not a label of this file)
                body = rows[at[-1]:i + 1]
                if not any(re.search(r'\bVCOUNT\b', a) for o, a, _ in body
                           if o and not o.startswith('.')):
                    continue
                loops += 1
                loop = (name, arg.split()[0])
                if any(o in ('DEX', 'DEY', 'DEC') for o, _, _ in body):
                    continue
                if fenced:
                    bare.setdefault(loop, []).append(i + 1)
                elif loop in VCWORK:
                    work.setdefault(loop, []).append(i + 1)
                else:
                    bad.append(f'{name} {loop[1]} (line {i + 1}): reads VCOUNT, no counter in the loop')
    lines = lambda at: f'line{"s" if len(at) > 1 else ""} {", ".join(map(str, at))}'
    print(f"the suite's VCOUNT loops ({', '.join('src/' + d for d in VCDIRS)}): {loops}, "
          f'each with a counter: {"PASS" if not bad else "FAIL"}')
    for (name, lab), at in bare.items():
        print(f'  not counted, BAREVC (no room in an image): {name} {lab} ({lines(at)})')
    for (name, lab), at in work.items():
        print(f'  not a wait: {name} {lab} ({lines(at)}): {VCWORK[name, lab]}')
    for m in bad:
        print(' ', m)
    return len(bad)


def lst_code(path):
    """A listing's instructions in the order MADS assembled them (read as
    lst_jumps reads it): [(pc, the source's mnemonic, its operand)], for
    each line with bytes whose source starts with a 6502 mnemonic (no dta
    or .byte line)."""
    out = []
    for ln in lines_of(path):
        m = LSTLINE.match(ln.rstrip('\n'))
        if not m:
            continue
        words = m[3].split(';')[0].split()
        if words and words[0].upper() not in MNEMS and len(words) > 1:
            words = words[1:]           # (a label first)
        if not words or words[0].upper() not in MNEMS:
            continue
        out.append((int(m[1], 16), words[0].upper(), words[1] if len(words) > 1 else ''))
    return out


MNEMS = {'ADC', 'AND', 'ASL', 'BCC', 'BCS', 'BEQ', 'BIT', 'BMI', 'BNE', 'BPL', 'BRK', 'BVC',
         'BVS', 'CLC', 'CLD', 'CLI', 'CLV', 'CMP', 'CPX', 'CPY', 'DEC', 'DEX', 'DEY', 'EOR',
         'INC', 'INX', 'INY', 'JMP', 'JSR', 'LDA', 'LDX', 'LDY', 'LSR', 'NOP', 'ORA', 'PHA',
         'PHP', 'PLA', 'PLP', 'ROL', 'ROR', 'RTI', 'RTS', 'SBC', 'SEC', 'SED', 'SEI', 'STA',
         'STX', 'STY', 'TAX', 'TAY', 'TSX', 'TXA', 'TXS', 'TYA'}


def static_suite_piachk():
    """The suite's PIA check comes before anything writes port B, in every image with a boot of its
    own (build.py's PIABOOT; an 8K tape in parts: its start part, build/<name>.p1): MACH, then JSR
    PIACHK (common/piachk.asm), LDA #0, ROL, STA PIABAD, BNE past the BASIC-out write, and no STA
    PORTB in the listing's boot before it. The cartridge's bank 0 (the flow-first plan's Task 7:
    static_cart_pia) has its own. Read from each image's listing (build/<name>.lst, lst_code)."""
    import build
    bad, have = [], []
    for n in build.PIABOOT:
        stem = f'{n}.p1' if (BUILD / f'{n}.p1.lab').exists() else n
        lab, code = labels_of(BUILD / f'{stem}.lab'), lst_code(BUILD / f'{stem}.lst')
        calls = [i for i, (_, m, a) in enumerate(code) if m == 'JSR' and a.upper() == 'PIACHK']
        dets = [i for i, (_, m, a) in enumerate(code) if m == 'JSR' and a.upper() == 'DETECT']
        if n == CARTBOOT:
            miss = static_cart_pia(lab, code, calls, dets)
        else:
            want = [('JSR', 'PIACHK'), ('LDA', '#0'), ('ROL', ''), ('STA', 'PIABAD'), ('BNE', 'MA_NB'), ('LDA', 'PORTB')]
            miss = [f'{len(calls)} JSR PIACHK, not one'] if len(calls) != 1 else []
            if not miss:
                got = [(m, a.upper()) for _, m, a in code[calls[0]:calls[0] + 6]]
                miss += [f'at JSR PIACHK {got}, not {want}'] * (got != want)
                miss += [f'${pc:04X} writes PORTB before it' for pc, m, a in code[:calls[0]] if (m, a.upper()) == ('STA', 'PORTB')]
        bad += [f'{n}: {m}' for m in miss]
        have += [n] * (not miss)
    print(f"the suite's PIA check before any write to port B (JSR PIACHK, its carry to PIABAD; the "
          f"cartridge's bank 0: P_PIAF before any write but PACTL's, the set-up on its ok way): "
          f'{len(have)} images: {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


CARTBOOT = 'cart8m-ram'         # the cartridge's bank 0 (build.py's PIABOOT)
PIAREGS = {'PORTA', 'PORTB', 'PACTL', 'PBCTL', 'DDRA', 'DDRB'}


def static_cart_pia(lab, code, calls, dets):
    """The cartridge's bank 0 (the flow-first plan's Task 7, boot.asm): its
    PIA proved by probe.asm's P_PIAF (its first instruction LDX PBCTL, at
    BP_PF) before anything else is written to the PIA, but entry's STA
    PACTL (the motor off, $3C: harmless wherever a select fault lands it);
    just before it the reads first where PBCTL reads bit 2 set (Task 7's
    fix round 1: the RAM test again and the long test's way back come with
    the set-up's PBCTL $3C, and with A1 at 0 P_PIAF's $D303 $00 would land
    in port B's latch): LDA PBCTL, AND #4, BEQ BP_PF, LDA PACTL, AND #$3F,
    CMP #$3C, BNE BP_G, LDA PBCTL, AND #$3F, CMP #$3C, BEQ BP_PF, JMP
    BP_NO; its three ways out to BP_OK (the set-up: every
    other PIA write the boot makes before detect is P_PIAF's own or at
    BP_OK and after) and BP_NO (INC PIABAD); no JSR PIACHK; one JSR DETECT,
    after it all. The misses (strings)."""
    miss = []
    if calls:
        miss.append(f'JSR PIACHK at ${code[calls[0]][0]:04X}: its boot uses P_PIAF itself')
    probe = next((i for i, (_, m, a) in enumerate(code) if (m, a.upper()) == ('LDX', 'PBCTL')), None)
    if probe is None or len(dets) != 1 or dets[0] < probe:
        return miss + [f'no LDX PBCTL (P_PIAF) before its one JSR DETECT ({len(dets)})']
    writes = lambda i0, i1: [(pc, m, a.upper()) for pc, m, a in code[i0:i1]
                             if m in ('STA', 'STX', 'STY') and a.upper() in PIAREGS]
    early = writes(0, probe)
    if [(m, a) for _, m, a in early] != [('STA', 'PACTL')]:
        miss.append(f'PIA writes before P_PIAF: {early}, not entry\'s STA PACTL alone')
    for k in ('BP_OK', 'BP_NO', 'BP_X', 'BP_PF', 'BP_G'):
        if k not in lab:
            return miss + [f'no {k} in its labels']
    guard = [('LDA', 'PBCTL'), ('AND', '#4'), ('BEQ', 'BP_PF'), ('LDA', 'PACTL'),
             ('AND', '#$3F'), ('CMP', '#$3C'), ('BNE', 'BP_G'), ('LDA', 'PBCTL'),
             ('AND', '#$3F'), ('CMP', '#$3C'), ('BEQ', 'BP_PF'), ('JMP', 'BP_NO')]
    got = [(m, a.upper()) for _, m, a in code[max(0, probe - len(guard)):probe]]
    if got != guard or code[probe][0] != lab['BP_PF']:
        miss.append(f"no reads first just before P_PIAF (at BP_PF ${lab['BP_PF']:04X}): {got}")
    ways = [a.upper() for _, m, a in code[probe:dets[0]] if m == 'JMP']
    if sorted(set(ways) & {'BP_OK', 'BP_NO'}) != ['BP_NO', 'BP_OK'] or ways.count('BP_NO') != 2:
        miss.append(f"P_PIAF's ways out {ways}: not ok to BP_OK, sel and bad to BP_NO")
    at = {pc: (m, a.upper()) for pc, m, a in code}
    if at.get(lab['BP_NO']) != ('INC', 'PIABAD'):
        miss.append(f"BP_NO (${lab['BP_NO']:04X}) is {at.get(lab['BP_NO'])}, not INC PIABAD")
    setup = [(pc, m, a) for pc, m, a in writes(probe, dets[0])
             if a not in ('DDRB', 'PBCTL') or pc >= lab['BP_OK']]
    if any(pc < lab['BP_OK'] for pc, _, _ in setup):
        miss.append(f'PIA writes past P_PIAF before BP_OK: '
                    f'{[x for x in setup if x[0] < lab["BP_OK"]]}')
    if not any(a == 'PORTB' and pc >= lab['BP_OK'] for pc, _, a in setup):
        miss.append('no set-up (STA PORTB) at BP_OK or after')
    return miss


def static_piaa():
    """sim.py's --piaa0, --piaa1 and --piaaat, the model the PIA's
    register-select checks run on (a 400/800: DDRB starts at 0). PACTL and
    PBCTL given $38 (the direction registers selected), then $D300 $11 and
    $D301 $22, the four addresses read back as the PIA decodes them, and
    DDRA and DDRB hold: wired, $11 $22 $38 $38 (DDRA $11, DDRB $22); A0's
    pin (RS1) at 0, $D300 = $D301 and $D302 = $D303: $22 $22 $38 $38 (DDRA
    took both, DDRB nothing); at 1, the same in DDRB; A1's pin (RS0) at 0
    from power-on, the control registers never written (DDRA and DDRB took
    the $38s, then $11 and $22): $11 $22 $11 $22; at 1, the direction
    registers never reached (the control registers took $11 and $22): $11
    $22 $11 $22, DDRA and DDRB as they started. And --piaaat: A1 at 0 from
    1 s, the same writes wired at the start, then $D300 $33 at 1 s: the
    control registers keep their $38 (no reset), so $D300 is still DDRA,
    and $D302 reads it: $33 $22 $33 $22."""
    import sim
    from py65.devices.mpu6502 import MPU
    want = {(None, None, None): ([0x11, 0x22, 0x38, 0x38], 0x11, 0x22),
            (0, None, None): ([0x22, 0x22, 0x38, 0x38], 0x22, 0x00),
            (1, None, None): ([0x22, 0x22, 0x38, 0x38], 0x00, 0x22),
            (None, 0, None): ([0x11, 0x22, 0x11, 0x22], 0x11, 0x22),
            (None, 1, None): ([0x11, 0x22, 0x11, 0x22], 0x00, 0x00),
            (None, 0, 1.0): ([0x33, 0x22, 0x33, 0x22], 0x33, 0x22)}
    bad = []
    for (a0, a1, at), (reads, ddra, ddrb) in want.items():
        hw = sim.Atari(0, None, False, False, False, [])
        hw.mpu = MPU(memory=hw)
        hw.piaa(a0, a1, at)
        for a, v in ((0xD302, 0x38), (0xD303, 0x38), (0xD300, 0x11), (0xD301, 0x22)):
            hw[a] = v
        if at is not None:
            hw.mpu.processorCycles = hw.aline * 114
            hw[0xD300] = 0x33
        got = ([hw[a] for a in range(0xD300, 0xD304)], hw.ddra, hw.ddrb)
        if got != (reads, ddra, ddrb):
            fmt = lambda r, x, y: f'{" ".join(f"${v:02X}" for v in r)} (DDRA ${x:02X}, DDRB ${y:02X})'
            bad.append(f'--piaa0 {a0} --piaa1 {a1} --piaaat {at}: {fmt(*got)}, '
                       f'not {fmt(reads, ddra, ddrb)}')
    print(f'sim.py --piaa0, --piaa1, --piaaat: the PIA decodes $D300-$D303 as its '
          f'select pins see them: {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


GUIDE = carttest.ROOT / 'docs' / 'USER-GUIDE.md'


def static_signals():
    """The signals file (src/common/signals.txt, the signals' Task 14b), as
    build.py checks it: G2, no two messages share a rhythm but the pairs
    tools/mksignals.py's lists name, with the design's tries; every code of the 8K
    standalone within its tune's 31 positions (Y bits 1-5); and the guide's
    tables (docs/USER-GUIDE.md, between their markers) as the file makes
    them, letter for letter. The file as it is, no
    alternate taken (the guide and G2 are the release's)."""
    import mksignals
    try:
        sig = mksignals.read()
        lines, g2 = mksignals.g2(sig)
        (top, cid, params), pos = mksignals.positions(mksignals.read(take=mksignals.STANDALONE))
        doc = mksignals.guide(sig, GUIDE, False)
    except mksignals.Bad as e:
        print(f'the signals file: FAIL\n  {e}')
        return 1
    print(f'the signals file: G2 ({len(lines) - 1} lines: mksignals.py --g2): '
          f'{"PASS" if not g2 else "FAIL"}; every code of the 8K standalone within {mksignals.MAXPOS} '
          f'positions (the longest {top}, row {cid}): {"PASS" if not pos else "FAIL"}; the '
          f"guide's tables ({', '.join(sig['guide'])}) as the file makes them: "
          f'{"PASS" if not doc else "FAIL"}')
    for m in (g2 + pos + doc)[:20]:
        print(' ', m)
    return len(g2) + len(pos) + len(doc)


LSTVALUE = re.compile(r'([<>])\[(\d+)\*(\d+)-1\]|\$([0-9A-Fa-f]+)|(\d+)')


def lst_table(path, label, macro):
    """A table's bytes as its MADS listing (build.py's -l) shows them: the
    lines macro's expansion assembled at label (`tt_len SG_TT_LEN`), their
    values read from the source each line shows (numbers, $hex, <[a*b-1]
    and >[a*b-1]) and checked against the bytes the line shows (MADS shows
    up to 6 a line). None when label isn't macro's expansion there."""
    out, on, at = [], False, None
    for ln in lines_of(path):
        ln = ln.rstrip('\n')
        if not on:
            m = re.match(rf'^\s*\d+ ([0-9A-F]{{4}})\s+{label}\s+{macro}\s*$', ln)
            if m:
                on, at = True, int(m[1], 16)
            continue
        if ln.startswith('Source:'):
            break
        m = LSTLINE.match(ln)
        if not m:
            continue
        shown = bytes.fromhex(m[2].replace(' ', ''))
        if int(m[1], 16) != at + len(out):
            return None
        vals = []
        for v in m[3].split(';')[0].split(None, 1)[1].split(','):
            p = LSTVALUE.fullmatch(v.strip())
            if not p:
                return None
            if p[1]:
                n = int(p[2]) * int(p[3]) - 1
                vals.append(n & 0xFF if p[1] == '<' else n >> 8)
            else:
                vals.append(int(p[4], 16) if p[4] else int(p[5]))
        if list(shown) != vals[:len(shown)]:
            return None
        out += vals
    return out if on else None


def static_tables():
    """Ruling R75: the tone tables as built, exactly as build/signals.json
    (the checks' expectations) has them, unit for unit, so a one-unit drift
    fails here and not only an image's md5. The suite: in every image
    build.py assembled (build/assembled.txt) whose labels have TT_LEN,
    report.asm's tt_frq, tt_col, tt_len and tt_gap (its listing: each the
    SG_TT_* macro's expansion, as many kinds as that image's table holds)
    are the JSON's AUDF, flash colour, length and quiet in units, kind by
    kind (its layout: mksignals.py's SUITE). The 8K
    standalone's sk_* (every count x 1042 - 1) as the JSON's standalone
    elements (its alternates) in DEAD_STD's, v0.16's table."""
    import json
    import mksignals
    bad, n = [], 0
    path = BUILD / 'signals.json'
    sj = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    el = sj.get('elements')
    if not el or 'standalone' not in sj:
        print('the tone tables as signals.json has them: FAIL\n  no build/signals.json with the '
              "elements and the standalone's (tools/mksignals.py --json: build.py)")
        return 1
    col = lambda e: sj['colours'][e['flash']]['value']
    su = mksignals.layout(mksignals.SUITE, el)
    want = {'tt_frq': [el[x]['audf'] for _, _, x, _ in su],
            'tt_col': [col(el[x]) for _, _, x, _ in su],
            'tt_len': [el[x]['units'] for _, _, x, _ in su],
            'tt_gap': [el[x]['after_units'] for _, _, x, _ in su]}
    made = BUILD / 'assembled.txt'
    stems = made.read_text().split() if made.exists() else []
    if not stems:
        bad.append('no build/assembled.txt (build.py: the images it assembled)')
    images = 0
    for stem in stems:
        lab = labels_of(BUILD / f'{stem}.lab')
        if 'TT_LEN' not in lab:
            continue
        images += 1
        k = lab['TT_COL'] - lab['TT_FRQ']
        for label, w in want.items():
            got = lst_table(BUILD / f'{stem}.lst', label, f'SG_{label.upper()}')
            n += 1
            if got is None:
                bad.append(f'{stem}: {label} is not SG_{label.upper()}\'s expansion (its listing)')
            elif got != w[:k]:
                bad.append(f'{stem}: {label} {got}, not {w[:k]}')
    els = sj['standalone']['elements']
    lab, code = labels_of(BUILD / 'deadstd.lab'), (BUILD / 'deadstd.bin').read_bytes()
    de = [els[x] for _, _, x, _ in mksignals.layout(mksignals.DEAD_STD, els)]
    ln = [e['units'] * 1042 - 1 for e in de]
    gp = [e['after_units'] * 1042 - 1 if e['after_units'] else 0 for e in de]
    if any(e['clock'] != 64 for e in de):
        bad.append('the standalone\'s elements: not every one at 64 kHz')
    for label, w in {'SK_FRQ': [e['audf'] for e in de], 'SK_COL': [col(e) for e in de],
                     'SK_LNL': [v & 0xFF for v in ln], 'SK_LNH': [v >> 8 for v in ln],
                     'SK_GPL': [v & 0xFF for v in gp], 'SK_GPH': [v >> 8 for v in gp]}.items():
        n += 1
        got = list(code[lab[label] - 0xA000:][:len(w)])
        if got != w:
            bad.append(f'deadstd: {label} {got}, not {w}')
    print(f'the tone tables as signals.json has them, unit for unit (R75): {n} tables, the '
          f"suite's in {images} images, the standalone's: {'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def static_pokparts():
    """POKEY's parts (the specific-diagnoses plan's Task D2), every one, on
    the built row's own bytes and sim.py's chips (its Atari, POKEY's parts
    made dead by a model of this check's own: sim.py has no option for
    RANDOM alone or for timer 2): the POKEY row's test (row.asm, rt_1 to RT_POKEY's end),
    for each of the 16 sets of dead parts (RANDOM reading $FF, timer 1,
    timer 2 and timer 4 never running out) and with POKEY out (a
    400/800's bus, the address's high byte; an XL's, $FF): its line (its result's, mkrows.py) is
    pokline() of the parts, NOT THERE where P_POKEYOUT's
    rule calls it out (RANDOM, timer 2 and timer 4 all dead)."""
    import sim
    from py65.devices.mpu6502 import MPU

    class Hw(sim.Atari):
        dead = 0                         # 1 RANDOM, 2 timer 1, 4 timer 2, 8 timer 4

        def _timers_down(self):          # (IRQST bit 0 timer 1, 1 timer 2, 2 timer 4)
            return super()._timers_down() & ~(self.dead >> 1 & 7)

        def __getitem__(self, a):
            if a == RANDOM and self.dead & 1 and not self.nopokey:
                return 0xFF
            return super().__getitem__(a)

    def run(code, lab, at, stop, dead, out):
        hw = Hw(0xC000, None, False, out == 'xl', False, [])
        hw.mpu = MPU(memory=hw)
        hw.skctl, hw.dead, hw.nopokey = 3, dead, out is not None
        hw.ram[0xA000:0xA000 + len(code)] = code
        hw.mpu.pc = lab[at]
        for _ in range(2_000_000):
            if hw.mpu.pc == lab[stop]:
                return hw
            hw.mpu.step()
        return None

    bad, n = [], 0
    syms = ridsyms()
    pbank = syms['ROWB'] + list(OPROWS).index('POKEY')
    plab = labels_of(BUILD / f'dead{pbank}.lab')
    pcode = (BUILD / f'dead{pbank}.bin').read_bytes()
    texts = {r: chipline('POKEY', text) for r, text, _ in mkrows.row('POKEY')['results'].values()}
    cases = [(d, None, 0 if pokey_out(d) else d) for d in range(16)] + \
        [(0, '800', 0), (0, 'xl', 0)]
    for dead, out, v in cases:
        name = f"{'out on ' + out if out else f'parts {dead}'}"
        hw = run(pcode, plab, 'RT_1', 'ROWTEST0.RT_POKEY0.CP_X', dead, out)
        n += 1
        line = texts.get(hw.mpu.y) if hw else None
        wline = pokline(v) if v or out or pokey_out(dead) else chipline('POKEY', 'OK')
        if line != wline:
            bad.append(f"the POKEY row, {name}: line {hw.mpu.y if hw else '-'} {line!r}, "
                       f"not {wline!r}")
    print(f"POKEY's parts (Task D2): the POKEY row's test for every set of dead parts and POKEY out: "
          f"{n} looks: {'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


RANDOM, SKCTL, IRQEN, IRQST, STIMER = 0xD20A, 0xD20F, 0xD20E, 0xD20E, 0xD209
SEROUT = 0xD20D


def static_pokey():
    """sim.py's POKEY, the model the speaker checks (show.asm's probes) run
    on. A good POKEY's RANDOM with SKCTL 0 (init mode: its counters held in
    reset, the Altirra Hardware Reference Manual, p 103) reads $FC 6 cycles
    after the write (1s come in from the left a bit a cycle: Altirra reads
    that for v0.16's first P_POKEY0) and $FF 16 times running from 9 cycles
    on (p 112); with SKCTL 3 not; --pokeydead's reads $FF both ways; timer
    4 doesn't count in init mode (p 103: its clock is frozen) and runs out
    once it is left. --nopokey: on
    a 400/800 every read of $D200-$D2FF is $D2 (the empty bus), with
    --emptyread noise a random byte per read (16 reads of RANDOM not all
    $FF, 64 of IRQST with bit 2 both ways), the same bytes for the same
    --seed and others for another; on an XL/XE $FF (its pull-ups). And
    nothing written there is kept: SKCTL 0 then a timer set going (IRQEN
    bit 2, STIMER) leaves RANDOM and IRQST reading as before, a frame on,
    and nothing logged. --nopokeyat (D3's FX5): POKEY answers until its
    line (RANDOM varies with SKCTL 3, a write to AUDF1 kept and logged),
    and from it on reads $D2 and keeps and logs nothing, as --nopokey.
    Timer 4 on a 1-tick period (power-on: AUDF 0) with
    P_TIMER's count written: IRQEN bit 2 set before STIMER latches IRQST
    bit 2 at once (the worst case of a race on the chip: AHRM p 109, 123),
    set after it doesn't, and the count runs out on time; clearing IRQEN
    releases it. --pokeyt4dead: timer 4 never runs out, timer 1 does,
    RANDOM varies. --turbo 4: RANDOM's fill counts POKEY cycles (27 CPU
    cycles are 6: $FC; 36 are 9: $FF), a line is 456 CPU cycles."""
    import random
    import sim
    from py65.devices.mpu6502 import MPU

    def atari(xl=False, nopokey=False, dead=False, noise=False, seed=9):
        hw = sim.Atari(0, None, False, xl, False, [])
        hw.mpu = MPU(memory=hw)
        hw.skctl, hw.nopokey, hw.pokeydead = 3, nopokey, dead
        hw.emptyread = 'noise' if noise else 'addr'
        hw.boardrand = random.Random(seed)
        return hw
    bad = []
    for dead in (False, True):
        hw = atari(dead=dead)
        hw[SKCTL] = 0
        hw.mpu.processorCycles += 6         # (as v0.16's first P_POKEY0 read it: Altirra $FC)
        if not dead and hw[RANDOM] != 0xFC:
            bad.append(f'a good POKEY: RANDOM 6 cycles after SKCTL 0 ${hw[RANDOM]:02X}, '
                       f'not $FC (1s come in a bit a cycle)')
        hw.mpu.processorCycles += 3
        if [hw[RANDOM] for _ in range(16)] != [0xFF] * 16:
            bad.append(f'{"--pokeydead" if dead else "a good POKEY"}: RANDOM 9 cycles after '
                       f'SKCTL 0 on not $FF')
        if not dead:                        # timer 4 (64 kHz, 16 ticks) frozen in init
            hw[0xD208], hw[0xD206], hw[0xD204] = 0, 15, 0
            hw[STIMER] = 0
            hw[IRQEN] = 4
            hw.mpu.processorCycles += 100 * 114
            if not hw[IRQST] & 4:
                bad.append('a good POKEY: timer 4 counted in init mode (SKCTL 0)')
            hw[SKCTL] = 3
            hw.mpu.processorCycles += 20 * 114
            if hw[IRQST] & 4:
                bad.append('a good POKEY: timer 4 not up 20 lines after init mode, '
                           'its count 4 lines')
        hw[SKCTL] = 3
        if (len({hw[RANDOM] for _ in range(16)}) == 1) != dead:
            bad.append(f'{"--pokeydead" if dead else "a good POKEY"}: RANDOM with SKCTL 3 '
                       f'{"varies" if dead else "steady"}')
    for xl in (False, True):
        hw = atari(xl=xl, nopokey=True)
        want = 0xFF if xl else 0xD2
        got = {hw[a] for a in range(0xD200, 0xD300)}
        hw[SKCTL] = 0
        hw[IRQEN] = 4
        hw[STIMER] = 0
        hw.mpu.processorCycles += 300 * 114
        got |= {hw[RANDOM], hw[IRQST]}
        if got != {want}:
            bad.append(f'--nopokey{" --xl" if xl else ""}: $D200-$D2FF read '
                       f'{" ".join(f"${v:02X}" for v in sorted(got))}, not ${want:02X}')
        if hw.events or any(0xD200 <= r < 0xD300 for r in hw.regs) or hw.stimer is not None:
            bad.append(f'--nopokey{" --xl" if xl else ""}: a write to POKEY kept or logged')
    hw = atari(nopokey=True)                         # --nopokeyat: out from line 100
    hw.nopokeyline = 100
    hw[0xD200] = 0x11
    early = (len({hw[RANDOM] for _ in range(16)}) > 1, hw.regs.get(0xD200), len(hw.events))
    hw.mpu.processorCycles = 100 * 114
    hw[0xD200] = 0x22
    late = ({hw[a] for a in range(0xD200, 0xD300)}, hw.regs.get(0xD200), len(hw.events))
    if early != (True, 0x11, 1) or late != ({0xD2}, 0x11, 1):
        bad.append(f'--nopokeyat (line 100): before it RANDOM varies, AUDF1 kept, a write '
                   f'logged {early}; from it $D2, nothing kept or logged {late}')
    seq = {}
    for seed in (9, 9, 1):
        hw = atari(nopokey=True, noise=True, seed=seed)
        r = [hw[RANDOM] for _ in range(16)]
        q = [hw[IRQST] & 4 for _ in range(64)]
        if r == [0xFF] * 16 or len(set(q)) != 2:
            bad.append(f'--nopokey --emptyread noise --seed {seed}: RANDOM {r[:4]}..., '
                       f'IRQST bit 2 {sorted(set(q))}: not varying')
        if seed in seq and seq[seed] != r:
            bad.append(f'--seed {seed}: other bytes the second time')
        seq.setdefault(seed, r)
    if seq[9] == seq[1]:
        bad.append('--seed 9 and --seed 1: the same bytes')
    for order in ('IRQEN first', 'STIMER first'):   # timer 4 latched by IRQEN on a 1-tick
        hw = atari()                                 # period (from power-on: AUDF 0)
        hw[0xD208], hw[0xD204], hw[0xD206] = 8, 63, 0    # (P_TIMER's: joined, 64 ticks)
        for r in ((IRQEN, STIMER) if order == 'IRQEN first' else (STIMER, IRQEN)):
            hw[r] = 4
        early = not hw[IRQST] & 4
        if early != (order == 'IRQEN first'):
            bad.append(f'{order}: IRQST bit 2 {"latched" if early else "not latched"} at once')
        hw[IRQEN] = 0
        if not hw[IRQST] & 4:
            bad.append(f'{order}: IRQST bit 2 still latched with IRQEN cleared')
        if order == 'STIMER first':
            hw[IRQEN] = 4
            hw.mpu.processorCycles += 20 * 114
            if hw[IRQST] & 4:
                bad.append('STIMER first: timer 4 (64 ticks, 16 lines) not up 20 lines on')
    hw = atari()                                     # --pokeyt4dead: timer 4 never, timer 1
    hw.pokeyt4dead = True                            # and RANDOM alive
    hw[0xD208], hw[0xD204], hw[0xD206], hw[0xD200] = 8, 63, 0, 10
    hw[STIMER] = 0
    hw[IRQEN] = 5
    hw.mpu.processorCycles += 200 * 114
    if hw[IRQST] & 5 != 4 or len({hw[RANDOM] for _ in range(16)}) == 1:
        bad.append(f'--pokeyt4dead: IRQST ${hw[IRQST]:02X} (bit 2 up, bit 0 down wanted), '
                   f'or RANDOM steady')
    hw = atari()                                     # --turbo 4: RANDOM's fill counts POKEY
    hw.turbo = 4                                     # cycles, a line 456 CPU cycles
    hw[SKCTL] = 0
    hw.mpu.processorCycles += 27                     # (6 POKEY cycles)
    r6 = hw[RANDOM]
    hw.mpu.processorCycles += 9
    r9 = hw[RANDOM]
    hw.mpu.processorCycles = 456 * 3
    if (r6, r9, hw.line) != (0xFC, 0xFF, 3):
        bad.append(f'--turbo 4: RANDOM ${r6:02X} 27 CPU cycles after SKCTL 0, ${r9:02X} after '
                   f'36, line {hw.line} at 3 x 456: not $FC, $FF, 3')
    print(f'sim.py POKEY: RANDOM $FF with SKCTL 0; --nopokey reads the empty bus and keeps '
          f'nothing, --nopokeyat from its time; --seed; timer 4 latched by IRQEN before STIMER; --pokeyt4dead; --turbo: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


SCANLINE = 114                    # POKEY cycles a scan line


def static_timers():
    """sim.py's timers 1 and 2 and IRQST's idle bits (the flow-first plan's
    model table; review I7: P_LINE, KTIMER/KBEAT and the RAM screen's
    heartbeat time on them), as the Altirra Hardware Reference Manual's
    POKEY chapter and the MiSTer core (pokey.vhdl: the timers' clocks, the
    joined pair, IRQST) have them. A timer runs (AUDF + 1) ticks of 28
    POKEY cycles (64 kHz) or 114 (15 kHz, AUDCTL bit 0) from STIMER, or
    AUDF1 + 4 cycles with timer 1 on the 1.79 MHz clock (bit 6); joined
    (AUDCTL bit 4) timer 2 counts AUDF2:AUDF1 + 1 ticks (+ 7 cycles at
    1.79 MHz). Its IRQST bit (0 or 1) falls when it runs out while its
    IRQEN bit is set, and clearing that IRQEN bit lets it go.
    - Timer 2 alone at 64 kHz, AUDF2 255 (STIMER, then IRQEN bit 1): bit 1
      up a line before 256 x 28 = 7,168 cycles (4.0 ms), down a line after;
      bit 0 never (its IRQEN bit is 0); IRQEN 0 lets it go.
    - Timers 1 and 2 joined at 15 kHz, a count of 40: bit 1 up a line
      before 41 x 114 cycles (41 lines), down a line after.
    - Timer 1 on the 1.79 MHz clock, AUDF1 100: bit 0 down 104 cycles on,
      not 100.
    - As timer 4 (static_pokey): IRQEN bit 1 set before STIMER while timer 2
      is on a 1-tick period (power-on: AUDF 0) latches bit 1 at once (the
      worst case of the race: the AHRM, p 109, 123); STIMER first doesn't.
    - A bit that has fallen stays down through another STIMER: timers 1, 2
      and 4 with AUDF 10 run out with their IRQEN bit set, then STIMER: the
      bit still down at once and 100 cycles on, inside the new count (only
      clearing IRQEN lets it go: the AHRM, p 123; STIMER "fires nothing",
      pp 108-109), up with IRQEN cleared; and a STIMER before the count runs
      out restarts it, the bit up 200 cycles after it (review of the
      flow-first plan's Task 1).
    - Timer 4 with AUDF4 10 and IRQEN rewritten every 120 cycles with bit
      2 kept set (the RAM screen's heartbeat's looks: the flow-first plan's
      Task 11): its count isn't restarted, bit 2 down by 360 cycles (only
      bit 2's setting, 0 to 1, and STIMER start it).
    - --pokeydead: timer 1 dead, timer 2 runs; --pokeyt2dead (the
      flow-first plan's Task 11): timer 2 dead alone and joined, timer 1
      runs.
    - IRQST with IRQEN 0 and the serial port idle: $F7 (bit 3, serial
      output complete, is not latched and reads 0 while nothing goes out:
      the core's IRQST read, serout_active; bits 4-7 read 1 while their
      IRQEN bits are 0); bit 3 reads 1 while a byte goes out (a byte's time
      at 9600 baud from the SEROUT write, sim.py's SER_BYTE), then 0."""
    import sim
    from py65.devices.mpu6502 import MPU

    def atari(dead=False):
        hw = sim.Atari(0, None, False, False, False, [])
        hw.mpu = MPU(memory=hw)
        hw.skctl, hw.pokeydead = 3, dead
        return hw

    def at(hw, c0, cyc):
        hw.mpu.processorCycles = c0 + cyc
        return hw[IRQST]
    bad = []
    hw = atari()
    if hw[IRQST] != 0xF7:
        bad.append(f'IRQST with IRQEN 0, the serial port idle: ${hw[IRQST]:02X}, not $F7')
    hw[SKCTL] = 0x23
    hw[SEROUT] = 0x41
    c0 = hw.mpu.processorCycles
    busy, idle = at(hw, c0, 10) & 8, at(hw, c0, sim.SER_BYTE + SCANLINE) & 8
    if (busy, idle) != (8, 0):
        bad.append(f'IRQST bit 3 while a byte goes out {busy >> 3}, a byte\'s time on {idle >> 3}: '
                   f'not 1 and 0')
    for name, ctl, f1, f2, bit, cyc in (
            ('timer 2 alone at 64 kHz, AUDF2 255', 0x00, 0, 255, 2, 256 * 28),
            ('timers 1 and 2 joined at 15 kHz, a count of 40', 0x11, 40, 0, 2, 41 * SCANLINE)):
        hw = atari()
        hw[0xD208], hw[0xD200], hw[0xD202] = ctl, f1, f2
        hw[STIMER] = 0
        hw[IRQEN] = bit
        c0 = hw.mpu.processorCycles
        before, after = at(hw, c0, cyc - SCANLINE), at(hw, c0, cyc + SCANLINE)
        if before & 3 != 3 or after & 3 != 3 & ~bit:
            bad.append(f'{name}: IRQST ${before:02X} a line before {cyc} cycles, ${after:02X} '
                       f'a line after (bit 1 up, then down, bit 0 up wanted)')
        hw[IRQEN] = 0
        if not hw[IRQST] & bit:
            bad.append(f'{name}: IRQST bit 1 still down with IRQEN cleared')
    hw = atari()                                       # timer 1 at 1.79 MHz: AUDF1 + 4
    hw[0xD208], hw[0xD200] = 0x40, 100
    hw[STIMER] = 0
    hw[IRQEN] = 1
    c0 = hw.mpu.processorCycles
    if (at(hw, c0, 100) & 1, at(hw, c0, 104) & 1) != (1, 0):
        bad.append('timer 1 at 1.79 MHz, AUDF1 100: IRQST bit 0 not up at 100 cycles and '
                   'down at 104')
    for order in ('IRQEN first', 'STIMER first'):     # the race, as timer 4's
        hw = atari()
        hw[0xD208], hw[0xD202] = 0, 255
        for r in ((IRQEN, STIMER) if order == 'IRQEN first' else (STIMER, IRQEN)):
            hw[r] = 2
        early = not hw[IRQST] & 2
        if early != (order == 'IRQEN first'):
            bad.append(f'timer 2, {order}: IRQST bit 1 {"latched" if early else "not latched"} '
                       f'at once')
    for name, reg, bit in (('timer 1', 0xD200, 1), ('timer 2', 0xD202, 2),
                           ('timer 4', 0xD206, 4)):  # a second STIMER lets no bit go
        hw = atari()
        hw[0xD208], hw[reg] = 0, 10
        hw[STIMER] = 0
        hw[IRQEN] = bit
        hw.mpu.processorCycles += 1000                # (11 ticks: 308 cycles)
        out = hw[IRQST] & bit
        hw[STIMER] = 0
        held = [hw[IRQST] & bit]
        hw.mpu.processorCycles += 100                 # (inside the new count)
        held.append(hw[IRQST] & bit)
        hw[IRQEN] = 0
        free = hw[IRQST] & bit
        hw[IRQEN] = bit                               # (STIMER before it runs out:
        hw[STIMER] = 0                                # the count restarts, the bit up)
        hw.mpu.processorCycles += 200
        hw[STIMER] = 0
        hw.mpu.processorCycles += 200
        early = hw[IRQST] & bit
        if (out, held, free, early) != (0, [0, 0], bit, bit):
            bad.append(f'{name}, AUDF 10, run out with its IRQEN bit set: IRQST bit '
                       f'{bit.bit_length() - 1} {"down" if not out else "up"}; after a second '
                       f'STIMER {"down" if held == [0, 0] else "up"} (down wanted: only clearing '
                       f'IRQEN lets it go, the AHRM p 123), with IRQEN cleared '
                       f'{"up" if free else "down"}; STIMER again before it runs out: '
                       f'{"up" if early else "down"} (up wanted)')
    hw = atari()                                       # timer 4 the time, IRQEN rewritten
    hw[0xD208], hw[0xD206], hw[0xD202] = 0, 10, 255    # with bit 2 kept set (the RAM
    hw[STIMER] = 0                                     # screen's heartbeat's looks,
    hw[IRQEN] = 4                                      # KBEAT: the flow-first plan's
    for _ in range(3):                                 # Task 11): no restart, it runs
        hw.mpu.processorCycles += 120                  # out 11 ticks (308 cycles) on
        hw[IRQEN] = 6
        hw[IRQEN] = 4
    if hw[IRQST] & 4:
        bad.append('timer 4, AUDF4 10, IRQEN rewritten with bit 2 set every 120 cycles: IRQST '
                   'bit 2 still up at 360 cycles (the rewrites restarted its count)')
    hw = atari(dead=True)                              # --pokeydead: timer 1 dead, 2 runs
    hw[0xD208], hw[0xD200], hw[0xD202] = 0, 10, 10
    hw[STIMER] = 0
    hw[IRQEN] = 3
    hw.mpu.processorCycles += 200 * SCANLINE
    if hw[IRQST] & 3 != 1:
        bad.append(f'--pokeydead: IRQST ${hw[IRQST]:02X} (bit 0 up, bit 1 down wanted)')
    hw = atari()                                       # --pokeyt2dead: timer 2 dead, 1 runs
    hw.pokeyt2dead = True                              # (alone, and joined with timer 1)
    for ctl in (0x00, 0x10):
        hw[0xD208], hw[0xD200], hw[0xD202] = ctl, 10, 10
        hw[IRQEN] = 0
        hw[STIMER] = 0
        hw[IRQEN] = 3
        hw.mpu.processorCycles += 200 * SCANLINE
        if hw[IRQST] & 2 == 0 or (ctl == 0 and hw[IRQST] & 1):
            bad.append(f'--pokeyt2dead, AUDCTL ${ctl:02X}: IRQST ${hw[IRQST]:02X} (bit 1 up'
                       f'{", bit 0 down" if ctl == 0 else ""} wanted)')
    print(f'sim.py timers 1 and 2 (64 kHz, 15 kHz, 1.79 MHz, joined; the race; a fallen bit '
          f'kept through STIMER, timer 4 the same; timer 4 not restarted by an IRQEN write that '
          f'keeps bit 2; --pokeydead, --pokeyt2dead) and IRQST idle $F7 (bit 3 while a byte '
          f'goes out): '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def static_bus():
    """sim.py's chips that aren't there, port B's pins, timer 4 dead for a
    while and the seeds: the models D3's checks run on (the fault core's
    fault_inject.vhd:782-815 and pia.vhdl:420-427). Each machine's own
    empty bus: $D300 with --nopia, read 16 times, reads $D3 on a 400/800
    (--emptyread's default, the address's high byte), not one value with
    --emptyread noise, $FF every time on an XL/XE (its pull-ups) and not
    one value on a 130XE (the core's random empty read there); --nopokey's
    $D20A the same on an XL/XE and a 130XE. --nogtia: CONSOL ($D01F) reads
    $D0 on a 400/800 and $FF on an XL/XE, and a write to COLBK ($D01A)
    leaves GTIA's register as it was, logged nowhere. --nogtiaat (D3's FX5,
    ruling R56): GTIA answers until its line (CONSOL $0F, a COLBK write kept
    and logged), and from it on reads $D0 and keeps and logs nothing, as
    --nogtia. --conbounce (Task 14's review I1): from its line each CONSOL
    read finds the key's line the other way from the read before, down
    first, and after its time as the presses have it. GTIA's collisions:
    with ANTIC's DMA on, GRAFP0 nonzero gives
    P0PF $04 (PF2: a hi-res text screen's lit pixels), HITCLR then 0, and
    --gtiadead 0 either way. Port B on an XL/XE:
    each pin the latch's bit where DDRB's is 1, else 1: DDRB $00 and the
    latch $FE, the OS in; DDRB $FF, the latch $FE, out; DDRB $55, the
    latch $FF, in; DDRB $0F, the latch $00, PORTB reads $F0; a 130XE's
    DDRB $00 and latch $E3, main RAM at $4000 (bit 4 reads 1).
    --axlon: which addresses take a bank, bank 0 the core's card's own or main RAM (cfff), and the RAM at $0FC0
    keeps the byte. --pokeyt4dead --pokeyt4until 2: IRQST bit 2 never falls before 2 s
    (timer 4 set going at the start, P_TIMER's count), and does after.
    --pokeyt4from 2 (the flow-first plan's Task 10): it falls before 2 s
    and never from 2 s on, each count set going anew. --noantic (the fault
    suite's N14): VCOUNT ($D40B) reads the empty bus ($D4 on a 400/800,
    $FF on an XL/XE), a write to WSYNC leaves the CPU where it is (with
    ANTIC it goes to the next line's start), a DMACTL write is kept and
    logged nowhere and the screen reads "(ANTIC DMA off)".
    --seed: with --romflaky E000-F000:1 the first 64 reads of $E000, and
    with --floatnoise of $4000, differ between seeds 1 and 2, and with no
    seed are as they were before --seed reseeded them (5 and 11).
    --romflaky's P form (0.1: about 400 of 4,000 reads inverted) and its
    @MS form (@300: every read in a 300 ms stretch the same, both values
    over 40 stretches): the flow-first plan's Task 16."""
    import random
    import sim
    from py65.devices.mpu6502 import MPU

    def atari(xl=False, xe=False, noise=False, ram=0):
        hw = sim.Atari(ram, None, False, xl or xe, False, [], xe)
        hw.mpu = MPU(memory=hw)
        hw.skctl = 3
        hw.emptyread = 'noise' if noise else 'addr'
        return hw
    machines = {'a 400/800': {}, 'a 400/800 with --emptyread noise': {'noise': True},
                'an XL/XE': {'xl': True}, 'a 130XE': {'xe': True}}
    fmt = lambda r: ' '.join(f'${v:02X}' for v in r[:4]) + (' ...' if len(r) > 4 else '')
    bad = []
    for opt, addr, wants in (('--nopia', 0xD300, ('D3', 'vary', 'FF', 'vary')),
                             ('--nopokey', RANDOM, (None, None, 'FF', 'vary'))):
        for (name, kw), want in zip(machines.items(), wants):
            if want is None:
                continue
            hw = atari(**kw)
            setattr(hw, opt[2:], True)
            r = [hw[addr] for _ in range(16)]
            ok = len(set(r)) > 1 if want == 'vary' else r == [int(want, 16)] * 16
            if not ok:
                bad.append(f'{opt} on {name}: ${addr:04X} read {fmt(r)}, not '
                           f'{"varying" if want == "vary" else "$" + want + " every time"}')
    for name, kw, want in (('a 400/800', {}, 0xD0), ('an XL/XE', {'xl': True}, 0xFF)):
        hw = atari(**kw)
        hw[0xD01A] = 0x12
        hw.nogtia = True
        hw[0xD01A] = 0x34
        if hw[0xD01F] != want:
            bad.append(f'--nogtia on {name}: CONSOL ${hw[0xD01F]:02X}, not ${want:02X}')
        if hw.regs.get(0xD01A) != 0x12 or len(hw.events) != 1:
            bad.append(f'--nogtia on {name}: a write to COLBK kept or logged')
    hw = atari()                                     # --nogtiaat: out from line 100
    hw.nogtia, hw.nogtialine = True, 100
    hw[0xD01A] = 0x12
    early = (hw[0xD01F], hw.regs.get(0xD01A), len(hw.events))
    hw.mpu.processorCycles = 100 * 114
    hw[0xD01A] = 0x34
    late = (hw[0xD01F], hw.regs.get(0xD01A), len(hw.events))
    if early != (0x0F, 0x12, 1) or late != (0xD0, 0x12, 1):
        bad.append(f'--nogtiaat (line 100): before it CONSOL $0F, COLBK kept and logged '
                   f'{early}; from it $D0, nothing kept or logged {late}')
    hw = atari()                                     # --conbounce SELECT:line 100:3 lines
    hw.conbounce = [100, 103, 2, 0]
    got = []
    for ln in (99, 100, 100, 100, 102, 103):
        hw.mpu.processorCycles = ln * 114
        got.append(hw[0xD01F])
    if got != [0x0F, 0x0D, 0x0F, 0x0D, 0x0F, 0x0F]:
        bad.append(f'--conbounce SELECT (lines 100-102): CONSOL read '
                   f'{" ".join(f"${v:02X}" for v in got)}, not $0F $0D $0F $0D $0F $0F')
    got = []                                         # the collisions: PF2, HITCLR, --gtiadead
    for dead in (False, True):
        hw = atari()
        hw.gtiadead = dead
        hw[0xD400] = 0x22                            # (DMACTL: ANTIC's DMA on)
        hw[0xD01E] = 0
        hw[0xD00D] = 0xFF
        got.append(hw[0xD004])
        hw[0xD00D] = 0
        hw[0xD01E] = 0
        got.append(hw[0xD004])
    if got != [0x04, 0, 0, 0]:
        bad.append(f'P0PF with GRAFP0 on, then off and HITCLR, then the same with --gtiadead: '
                   f'{" ".join(f"${v:02X}" for v in got)}, not $04 $00 $00 $00')
    for xe, ddrb, latch, what in ((False, 0x00, 0xFE, 'in'), (False, 0xFF, 0xFE, 'out'),
                                  (False, 0x55, 0xFF, 'in'), (False, 0x0F, 0x00, 0xF0),
                                  (True, 0x00, 0xE3, 'main')):
        hw = atari(xl=True, xe=xe, ram=0xC000)
        hw.ram[0xC001], hw.ram[0x4000], hw.ext[0x0000] = 0xA5, 0x11, 0x22
        for a, v in ((0xD303, 0x38), (0xD301, ddrb), (0xD303, 0x3C), (0xD301, latch)):
            hw[a] = v
        if what == 'in':
            got, want = hw[0xC001] != 0xA5, 'the OS in'
        elif what == 'out':
            got, want = hw[0xC001] == 0xA5, 'the OS out'
        elif what == 'main':
            got, want = hw[0x4000] == 0x11, 'main RAM at $4000'
        else:
            got, want = hw[0xD301] == what, f'PORTB ${what:02X} (read ${hw[0xD301]:02X})'
        if not got:
            bad.append(f'port B on {"a 130XE" if xe else "an XL/XE"}: DDRB ${ddrb:02X}, '
                       f'the latch ${latch:02X}: not {want}')
    for kind, card in (('core', ({0x0FC0, 0x0FFF, 0xCFC0, 0xCFFF}, 0x33)), ('cfff', ({0xCFFF}, 0x11))):     # --axlon
        hw = atari(ram=0xC000)
        hw.axlon, hw.ext = kind, bytearray(256 * 0x4000)
        hw.ram[0x4000], hw.ext[0], hw.ext[7 * 0x4000] = 0x11, 0x33, 0x77
        got = set()
        for a in (0x0FBF, 0x0FC0, 0x0FFF, 0x1FFF, 0x4FC0, 0x8FFF, 0xCFBF, 0xCFC0, 0xCFFF):
            hw.axbank = 0
            hw[a] = 7
            got |= {a} if hw[0x4000] == 0x77 else set()
        hw[0xCFFF] = 0
        if (got, hw[0x4000]) != card or hw[0x0FC0] != 7:
            bad.append(f'--axlon {kind}: bank 7 in by a write to {sorted(map(hex, got))}, bank 0 ${hw[0x4000]:02X}, $0FC0 ${hw[0x0FC0]:02X}')
    hw = atari()                                     # --pokeyt4until 2: timer 4 dead
    hw.pokeyt4dead = True                            # to 2 s, then working
    t2 = int(2 * 1000 * sim.LINES_PER_MS)
    hw.t4until = t2
    hw[0xD208], hw[0xD204], hw[0xD206] = 8, 63, 0    # (P_TIMER's: joined, 64 ticks)
    hw[STIMER] = 0
    hw[IRQEN] = 4
    before = []
    for ln in [*range(0, t2, 157), t2 - 1]:
        hw.mpu.processorCycles = ln * 114
        before.append(hw[IRQST] & 4)
    after = []
    for ln in (t2, t2 + 157, t2 + 1570):
        hw.mpu.processorCycles = ln * 114
        after.append(hw[IRQST] & 4)
    if 0 in before or 4 in after:
        bad.append(f'--pokeyt4dead --pokeyt4until 2: IRQST bit 2 '
                   f'{"fell before 2 s" if 0 in before else "up after 2 s"}')
    hw = atari()                                     # --pokeyt4from 2: timer 4 runs
    t2 = int(2 * 1000 * sim.LINES_PER_MS)            # out before 2 s, never from it
    hw.t4from = t2
    hw[0xD208], hw[0xD204], hw[0xD206] = 8, 63, 0
    hw[STIMER] = 0
    hw[IRQEN] = 4
    hw.mpu.processorCycles = (t2 - 1) * 114
    early = hw[IRQST] & 4
    late = []
    for ln in (t2, t2 + 157, t2 + 1570):
        hw.mpu.processorCycles = ln * 114
        hw[IRQEN] = 0                                # (a new count, as P_TIMER sets it)
        hw[STIMER] = 0
        hw[IRQEN] = 4
        hw.mpu.processorCycles += 64 * 28 * 4
        late.append(hw[IRQST] & 4)
    if early or 0 in late:
        bad.append(f'--pokeyt4from 2: IRQST bit 2 '
                   f'{"up before 2 s" if early else "fell after 2 s"}')
    for name, kw, want in (('a 400/800', {}, 0xD4), ('an XL/XE', {'xl': True}, 0xFF)):
        hw = atari(**kw)                             # --noantic: the empty bus, no WSYNC
        hw.noantic = True
        hw.mpu.processorCycles = 20 * 114 + 5
        hw[0xD400] = 0x22
        hw[WSYNC] = 0
        got = (hw[VCOUNT], hw.mpu.processorCycles, hw.regs.get(0xD400), len(hw.dmaw),
               hw.screen())
        if got != (want, 20 * 114 + 5, None, 0, '(ANTIC DMA off)'):
            bad.append(f'--noantic on {name}: VCOUNT, the cycle after a WSYNC write, DMACTL '
                       f'kept, its log, the screen: {got}, not ${want:02X}, the same cycle, '
                       f'nothing kept or logged, no picture')
    # --realline: a WSYNC write holds the CPU from the second ANTIC cycle
    # after it to cycle 105; VCOUNT steps at cycle 111; CPU cycles are
    # 1/turbo of ANTIC's; a write cycle is never held (the core's
    # cpu.vhd:118). Each case: WSYNC stores (4 CPU cycles each, the write
    # on the fourth) from ANTIC cycle 5 or 101 of line 21 (and a CPU
    # cycle or none), then a VCOUNT read (taken on its fourth cycle) and
    # one 8 CPU cycles on (24 at 16x). Wanted: the reads' line and ANTIC
    # cycle, and what they give.
    #   1x, one store from 5: the read's first cycle runs before the
    #     hold: taken at cycle 107 of line 21 (10), the next at 115 (11)
    #   1x, from 101 (the write at 104: late): the next line's, 107 (11)
    #   2x, two stores: the second is held with its write to come: two
    #     line syncs, the read at 105.5 of line 22 (11)
    #   2x, two stores a CPU cycle later: the first one's write on an
    #     ANTIC cycle's first CPU cycle, the second's on the hold's first
    #     cycle: it goes through, the hold starts on the read after it:
    #     one line sync, the read at 106.5 of line 21 (10), then 110.5
    #   4x, two stores: the second runs before the first one's hold: one
    #     line sync, the read at 105.75 of line 21 (10), then 107.75
    #   8x, two stores: the read too runs before the hold, where the
    #     stores were: cycle 6.375 of line 21 (10); 8 CPU cycles on the
    #     CPU is held: cycle 105.375
    #   16x, two stores: the read too runs before the hold, at 5.6875 of
    #     line 21 (10); 24 CPU cycles on the CPU is held: 105.1875
    got = []
    for turbo, c0, sub, stores, later in ((1, 5, 0, 1, 8), (1, 101, 0, 1, 8), (2, 5, 0, 2, 8),
                                          (2, 5, 1, 2, 8), (4, 5, 0, 2, 8), (8, 5, 0, 2, 8),
                                          (16, 5, 0, 2, 24)):
        hw = atari()
        hw.realline, hw.turbo = True, turbo
        hw.mpu.processorCycles = (21 * 114 + c0) * turbo + sub
        for _ in range(stores):
            hw[WSYNC] = 0
            hw.mpu.processorCycles += 4              # (py65: the store's cycles)
        for step in (0, later):
            hw.mpu.processorCycles += step
            v = hw[VCOUNT]                           # (the wait is taken by here)
            at = (hw.mpu.processorCycles + 3) / turbo
            got.append((turbo, c0, sub, int(at // 114), at % 114, v))
    want = [(1, 5, 0, 21, 107, 10), (1, 5, 0, 22, 1, 11),      # (115: the next line's 1)
            (1, 101, 0, 22, 107, 11), (1, 101, 0, 23, 1, 11),
            (2, 5, 0, 22, 105.5, 11), (2, 5, 0, 22, 109.5, 11),
            (2, 5, 1, 21, 106.5, 10), (2, 5, 1, 21, 110.5, 10),
            (4, 5, 0, 21, 105.75, 10), (4, 5, 0, 21, 107.75, 10),
            (8, 5, 0, 21, 6.375, 10), (8, 5, 0, 21, 105.375, 10),
            (16, 5, 0, 21, 5.6875, 10), (16, 5, 0, 21, 105.1875, 10)]
    if got != want:
        bad.append(f'--realline: WSYNC stores from ANTIC cycle 5 or 101 of line 21, then two '
                   f'VCOUNT reads: (turbo, the store\'s cycle, CPU cycles on, the '
                   f'read\'s line, its ANTIC cycle, VCOUNT) {got}, not {want}')
    hw = atari()                                     # (and with ANTIC there WSYNC waits)
    hw.mpu.processorCycles = 20 * 114 + 5
    hw[WSYNC] = 0
    if hw.mpu.processorCycles != 21 * 114 or hw[VCOUNT] != 10:
        bad.append(f'with ANTIC: a WSYNC write at line 20 leaves cycle {hw.mpu.processorCycles} '
                   f'(line 21 wanted), VCOUNT {hw[VCOUNT]}')
    seq = {}
    for opt, addr, home, n0 in (('--romflaky E000-F000:1', 0xE000, atari()[0xE000], 5),
                                ('--floatnoise', 0x4000, None, 11)):
        for seed in (1, 2, None):
            hw = atari()
            if addr == 0xE000:
                hw.romflaky = [(0xE000, 0xF000, 1, 0.5)]
            else:
                hw.floatnoise = 0xFF
            hw.seed(seed)
            seq[opt, seed] = [hw[addr] for _ in range(64)]
        r = random.Random(n0)
        old = ([home ^ (r.random() < 0.5) for _ in range(64)] if home is not None
               else [r.randrange(256) for _ in range(64)])
        if seq[opt, 1] == seq[opt, 2]:
            bad.append(f'{opt}: the same reads with --seed 1 and --seed 2')
        if seq[opt, None] != old:
            bad.append(f'{opt} with no --seed: {fmt(seq[opt, None])}, not as before '
                       f'({fmt(old)})')
    # --romflaky's P and @MS forms (the flow-first plan's Task 16): P 0.1
    # inverts about a tenth of the reads; @300 holds one value through each
    # 300 ms stretch (every read in it the same) and draws each stretch's
    # value on a coin (over 40 stretches both values come)
    hw = atari()
    hw.romflaky = [(0xE000, 0xF000, 1, 0.1)]
    home = atari()[0xE000]
    n = sum(hw[0xE000] != home for _ in range(4000))
    if not 300 <= n <= 500:
        bad.append(f'--romflaky ...:0.1: {n} of 4000 reads inverted, not about 400')
    hw = atari()
    hw.romslow = [[0xE000, 0xF000, 1, round(300 * sim.LINES_PER_MS), -1, False]]
    vals = []
    for k in range(40):
        got = set()
        for j in range(10):              # ten reads spread over stretch k
            hw.mpu.processorCycles = round((k * 300 + 5 + j * 29) * sim.LINES_PER_MS) * 114
            got.add(hw[0xE000])
        vals.append(got)
    if any(len(g) != 1 for g in vals) or len(set().union(*vals)) != 2:
        bad.append(f'--romflaky ...:@300: each stretch\'s reads {vals}, not one value a '
                   f'stretch and both values over 40 stretches')
    print(f'sim.py --nopia, --nopokey, --nogtia: each machine\'s empty bus, --nogtiaat from its '
          f'time; GTIA\'s collisions PF2; port B\'s pins by '
          f'DDRB; --pokeyt4until; --pokeyt4from; --noantic (the empty bus, WSYNC at once, no '
          f'picture); --realline (WSYNC held from the second ANTIC cycle after the write to cycle 105, a write cycle never, VCOUNT stepping at 111, at 1x and with --turbo 2, 4, 8, 16); --seed reseeds --romflaky and --floatnoise; --romflaky\'s P and @MS forms: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def pbsafe_image():
    """build/scratch/pbsafe.car: a hand-made 8K diag cartridge (static_pb_safe)
    that drives PB0 low, telling the two resets' latch apart: PBCTL $38 (the
    direction registers), DDRB $01, about 0.11 s of WSYNCs, DDRB $00, PBCTL
    $3C (the latch), PORTB $FE, PBCTL $38, DDRB $FF, then a loop. On the
    core's reset (the latch $FF) the pins stay $FF until the last DDRB write;
    on a 6520's (the latch $00) PB0 goes low at once at DDRB $01, back at
    DDRB $00, and low again at the last write."""
    code = bytes([0x78,                     # sei
                  0xA9, 0x38, 0x8D, 0x03, 0xD3,   # lda #$38, sta PBCTL
                  0xA9, 0x01, 0x8D, 0x01, 0xD3,   # lda #$01, sta DDRB
                  0xA0, 0x07,               # ldy #7: 7 x 256 lines
                  0xA2, 0x00,               # w1: ldx #0
                  0x8D, 0x0A, 0xD4,         # w2: sta WSYNC
                  0xCA, 0xD0, 0xFA,         # dex, bne w2
                  0x88, 0xD0, 0xF5,         # dey, bne w1
                  0xA9, 0x00, 0x8D, 0x01, 0xD3,   # lda #$00, sta DDRB
                  0xA9, 0x3C, 0x8D, 0x03, 0xD3,   # lda #$3C, sta PBCTL
                  0xA9, 0xFE, 0x8D, 0x01, 0xD3,   # lda #$FE, sta PORTB
                  0xA9, 0x38, 0x8D, 0x03, 0xD3,   # lda #$38, sta PBCTL
                  0xA9, 0xFF, 0x8D, 0x01, 0xD3,   # lda #$FF, sta DDRB
                  0x4C, 0x31, 0xA0])        # jmp * ($A031)
    data = bytearray(0x2000)
    data[:len(code)] = code
    data[0x1FFD] = 0x80                     # a diag cartridge: entered at ($BFFE)
    data[0x1FFE:0x2000] = b'\x00\xA0'
    SCRATCH.mkdir(exist_ok=True)
    path = SCRATCH / 'pbsafe.car'
    path.write_bytes(b'CART' + struct.pack('>II', 1, sum(data) & 0xFFFFFFFF) + bytes(4) + data)
    return 'scratch/pbsafe.car'


def static_pb_safe():
    """sim.py's port B pin log and --piareset real, and pb_safe() itself
    (the flow-first plan's Task 5). The hand-made image (pbsafe_image) on
    an XL with the core's reset: the pin log's power-on line $FF, then $FF
    until its last DDRB write (0.1-0.2 s): pb_safe(0, 0.05) PASSes,
    pb_safe(0, 1) FAILs; with --piareset real (the latch 0): PB0 at 0 at
    its first DDRB write, before 0.05 s, so pb_safe(0, 0.05) FAILs too; on
    a 400/800 no pin log at all: pb_safe FAILs
    (its vacuity guard). And pb_safe on hand-made logs: PB4 at 0 is a
    fault on a 130XE (the power-on line names it), not on an XL; pins
    that go low and back within one printed time are a fault in a window
    that starts at that time or before it, not in one that starts after
    (the pins in force at t0 are the last change before t0)."""
    image = pbsafe_image()
    bad = []

    def pins(args):
        out = carttest.sim(image, args, 1)[2]
        return out, [(float(t), int(v, 16)) for t, v, _ in PINLOG.findall(out)]
    for args, low_from, low_to in (([], 0.1, 0.2), (['--piareset', 'real'], 0, 0.05)):
        out, log = pins(['--xl'] + args)
        first = next((t for t, v in log if not v & 1), None)
        if (not log or log[0] != (0.0, 0xFF) or first is None
                or not low_from <= first <= low_to):
            bad.append(f'--xl {" ".join(args)}: the pin log {log}: not $FF at power-on, '
                       f'then PB0 at 0 from {low_from}-{low_to} s')
        if not _pb_safe(0, 1, {}, [], out):
            bad.append(f'--xl {" ".join(args)}: pb_safe(0, 1) PASSed with PB0 driven low')
        if bool(_pb_safe(0, 0.05, {}, [], out)) != bool(args):
            bad.append(f'--xl {" ".join(args)}: pb_safe(0, 0.05) '
                       f'{_pb_safe(0, 0.05, {}, [], out) or "PASSed"}: the first DDRB '
                       "write drives PB0 low on a 6520's reset only")
    out, log = pins([])
    if log or not _pb_safe(0, 1, {}, [], out):
        bad.append(f'a 400/800: the pin log {log}, pb_safe {_pb_safe(0, 1, {}, [], out)}: '
                   f'not no log and a miss')
    for machine, want in (('130XE', True), ('XL', False)):
        out = (f'portb pins: 0.000 s $FF at power-on ({machine}; the core\'s reset)\n'
               f'portb pins: 0.500 s $EF (DDRB $FF, the latch $EF)\n')
        if bool(_pb_safe(0, 1, {}, [], out)) != want:
            bad.append(f'pb_safe with PB4 at 0 on a hand-made {machine} log: '
                       f'{"PASS" if want else "FAIL"}, not {"FAIL" if want else "PASS"}')
    # pins that go low and back within one printed time: at t0 itself, and
    # before t0 (the window starts with the pins in force at t0, not with
    # the last change at or before it)
    out = ('portb pins: 0.000 s $FF at power-on (XL; a 6520\'s reset)\n'
           'portb pins: 0.000 s $00 (DDRB $FF, the latch $00)\n'
           'portb pins: 0.000 s $FF (DDRB $00, the latch $00)\n'
           'portb pins: 2.000 s $7F (DDRB $80, the latch $00)\n'
           'portb pins: 2.000 s $FF (DDRB $00, the latch $00)\n')
    for t0, t1, want in ((0, 1, True), (0.5, 1, False), (1, 3, True), (2, 3, True), (2.5, 3, False)):
        if bool(_pb_safe(t0, t1, {}, [], out)) != want:
            bad.append(f'pb_safe({t0}, {t1}) on pins low and back at 0.000 s and 2.000 s: '
                       f'{"PASS" if want else "FAIL"}, not {"FAIL" if want else "PASS"}')
    print(f'sim.py\'s port B pin log and --piareset real; pb_safe (PB0 driven low: FAIL; '
          f'no pin log: FAIL; PB4 on a 130XE only; its window): {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def static_ctl_safe():
    """sim.py's ctl log (--ctllog) and carttest.py's ctl_safe (the flow-first
    plan's Task 7). The hand-made 8K cartridge (pbsafe_image, as
    static_pb_safe) run with --ctllog on an XL logs its PBCTL writes ($38,
    $3C, $38: no rule broken, ctl_safe PASSes); --piaa1 1 lands its DDRB
    and PORTB writes in PBCTL ($01 first: bit 0, ctl_safe FAILs); no ctl
    log, ctl_safe FAILs (its vacuity guard). On hand-made logs: bit 0, bit 3 with bit 5 clear, and modes
    100, 101, 110 FAIL; an input (000) put back within CTL_IN PASSes, one
    that stays FAILs; the power-on state's input (A1 at 0 from power-on:
    never written) PASSes."""
    import carttest
    bad = []
    image = pbsafe_image()
    for args, want in (([], False), (['--piaa1', '1'], True)):
        out = carttest.sim(image, ['--xl', '--ctllog'] + args, 1)[2]
        if bool(carttest._ctl_safe(0, 1, {}, [], out)) != want:
            bad.append(f'the hand-made cartridge {" ".join(args) or "wired"}: ctl_safe '
                       f'{carttest._ctl_safe(0, 1, {}, [], out) or "PASSed"}, not '
                       f'{"a FAIL" if want else "a PASS"}')
    if not carttest._ctl_safe(0, 1, {}, [], 'no log here\n'):
        bad.append('no pia ctl: line: ctl_safe PASSed')
    head = 'pia ctl: 0.000 s CRA $3C CRB $3C at power-on\n'
    for line, want in (('pia ctl: 0.500 s CRA $3C CRB $3D', True),
                       ('pia ctl: 0.500 s CRA $3C CRB $0C', True),
                       ('pia ctl: 0.500 s CRA $2C CRB $3C', True),
                       ('pia ctl: 0.500 s CRA $3C CRB $34', True),
                       ('pia ctl: 0.500 s CRA $3C CRB $00', True),
                       ('pia ctl: 0.500 s CRA $3C CRB $00\npia ctl: 0.500 s CRA $3C CRB $38', False),
                       ('pia ctl: 0.500 s CRA $3C CRB $38', False)):
        if bool(carttest._ctl_safe(0, 1, {}, [], head + line + '\n')) != want:
            bad.append(f'ctl_safe on {line!r}: {"PASS" if want else "FAIL"}, '
                       f'not {"FAIL" if want else "PASS"}')
    if carttest._ctl_safe(0, 1, {}, [], 'pia ctl: 0.000 s CRA $00 CRB $00 at power-on\n'):
        bad.append("ctl_safe FAILed the power-on state's inputs (no write reached them)")
    print(f"sim.py's ctl log and ctl_safe (an interrupt enabled, CA2/CB2 driven low or left an "
          f'input: FAIL; no ctl log: FAIL): {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def static_serial():
    """sim.py's serial stream, the model the console's checks (con-*) run
    on. A hand-written burst (the console's set-up: SKCTL $23, AUDCTL $28,
    AUDF3 86, AUDF4 0; then 'HI', CR, LF, 2,000 cycles apart) prints the
    serial port: line at 9,623 baud and one serial: line, no flag; a byte
    that isn't printable is its hex escape, bytes after the last CR LF a serial
    (cut): line; 1,859 cycles between two bytes is OVERRUN and 1,860 isn't;
    AUDF3 changed 1,859 cycles after a byte is OVERRUN, the same value
    written again isn't; STIMER written 1,859 cycles after one is (it
    starts the timers' count again, whatever is written); AUDF3 87 is still 9600 within 2%, AUDF3 40 is
    BADCLOCK, and so are SKCTL $03 (no send clock) and AUDCTL $08; PBCTL
    $34 (CB2 low) is COMMAND LOW; a byte written in init mode (SKCTL 0)
    isn't in the stream; --nopokey: nothing; --turbo 4: the gap counts
    POKEY cycles (8,000 CPU cycles are 2,000); PAL: 9,535 baud."""
    import sim
    from py65.devices.mpu6502 import MPU

    def burst(data, gap=2000, skctl=0x23, audctl=0x28, audf3=86, pbctl=0x3C, pal=False,
              nopokey=False, turbo=1, after=None):
        hw = sim.Atari(0, None, False, False, pal, [])
        hw.mpu = MPU(memory=hw)
        hw.skctl, hw.nopokey, hw.turbo = 3, nopokey, turbo
        hw[0xD303] = pbctl
        hw[SKCTL], hw[0xD208], hw[0xD204], hw[0xD206] = skctl, audctl, audf3, 0
        for b in data:
            hw[SEROUT] = b
            hw.mpu.processorCycles += gap
        if after:
            hw.mpu.processorCycles -= gap
            hw.mpu.processorCycles += after[0]
            hw[after[1]] = after[2]
        return hw.serial_lines()
    hi = b'HI\r\n'
    flag = lambda lines: sorted(ln.split(':')[1].strip() for ln in lines
                                if ln.startswith('serial: ') and ln.split(':')[1].strip()
                                in ('OVERRUN', 'BADCLOCK', 'COMMAND LOW'))
    bad = []
    got = burst(hi)
    if (len(got) != 2 or not got[0].startswith('serial port: 9623 baud, 8N1 (AUDCTL $28 AUDF3 '
                                               '$56 AUDF4 $00 SKCTL $23), 4 bytes, 1 lines at ')
            or got[1] != 'serial: HI'):
        bad.append(f"the burst 'HI' CR LF: {got}")
    got = burst(b'A\x00\\\x80\r\nB\rC\nD')
    if got[1:] != ['serial: A\\x00\\x5C\\x80', 'serial (cut): B\\x0DC\\x0AD']:
        bad.append(f'non-printable bytes and a cut-off line: {got[1:]}')
    for what, lines, want in (
            ('two bytes 1,859 cycles apart', burst(hi, gap=1859), ['OVERRUN']),
            ('two bytes 1,860 cycles apart', burst(hi, gap=1860), []),
            ('AUDF3 changed 1,859 cycles after a byte', burst(hi, after=(1859, 0xD204, 0)),
             ['OVERRUN']),
            ('AUDF3 changed 1,860 cycles after a byte', burst(hi, after=(1860, 0xD204, 0)), []),
            ('AUDF3 written the same 10 cycles after a byte', burst(hi, after=(10, 0xD204, 86)),
             []),
            ('AUDF4 changed 10 cycles after a byte', burst(hi, after=(10, 0xD206, 1)),
             ['OVERRUN']),
            ('AUDCTL changed 10 cycles after a byte', burst(hi, after=(10, 0xD208, 9)),
             ['OVERRUN']),
            ('SKCTL changed 10 cycles after a byte', burst(hi, after=(10, SKCTL, 3)),
             ['OVERRUN']),
            ('STIMER written 1,859 cycles after a byte', burst(hi, after=(1859, STIMER, 0)),
             ['OVERRUN']),
            ('STIMER written 1,860 cycles after a byte', burst(hi, after=(1860, STIMER, 0)), []),
            ('AUDF3 87 (9,521 baud)', burst(hi, audf3=87), []),
            ('AUDF3 40 (19,040 baud)', burst(hi, audf3=40), ['BADCLOCK']),
            ('SKCTL $03 (no send clock)', burst(hi, skctl=3), ['BADCLOCK']),
            ('SKCTL $13 (async receive)', burst(hi, skctl=0x13), ['BADCLOCK']),
            ('AUDCTL $08 (timer 3 on the 64 kHz clock)', burst(hi, audctl=8), ['BADCLOCK']),
            ('PBCTL $34 (COMMAND low)', burst(hi, pbctl=0x34), ['COMMAND LOW']),
            ('PBCTL $2C (CB2 a strobe: high)', burst(hi, pbctl=0x2C), []),
            ('--turbo 4, 8,000 CPU cycles apart', burst(hi, gap=8000, turbo=4), []),
            ('--turbo 4, 2,000 CPU cycles apart', burst(hi, gap=2000, turbo=4), ['OVERRUN'])):
        if flag(lines) != want or len(lines) < 2 or lines[1] != 'serial: HI':
            bad.append(f'{what}: {lines[1:]}, wanted serial: HI and {want or "no flag"}')
    if burst(hi, skctl=0) or burst(hi, nopokey=True):
        bad.append(f'a burst in init mode (SKCTL 0), or with --nopokey: '
                   f'{burst(hi, skctl=0) + burst(hi, nopokey=True)}, not nothing')
    got = burst(hi, pal=True)
    if not got or not got[0].startswith('serial port: 9535 baud'):
        bad.append(f'PAL: {got[:1]}, not 9535 baud')
    print(f'sim.py serial: a burst is one serial: line; \\xNN; OVERRUN at 1,859 cycles; '
          f'BADCLOCK; COMMAND LOW; init mode, --nopokey: nothing; --turbo; PAL: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


XBANK = 0xBFF0                    # the tail's bank switch (main.asm)


def gap_verdict(name, bad, out, gaps):
    """A check's block (carttest.captured's: its line, PASS or FAIL, its
    misses as '  <miss>' lines, its last screen) and misses counted, as run()
    reports them, given the known gaps (KNOWN_GAPS' form): (the block to
    print, the misses to count). A check not in gaps: as it is. A known gap
    that FAILs: 'name: KNOWN GAP' and its misses, none counted (with the
    entry's only misses, a miss outside them makes it a FAIL); one that
    PASSes: a FAIL, one miss."""
    if name not in gaps:
        return out, bad
    cure, why, *only = gaps[name]
    head, _, rest = out.partition('\n')
    if not bad:
        return (f'{name}: FAIL\n  known gap now passes: take it off the list '
                f"(deadtest.py's KNOWN_GAPS; {cure})\n"), 1
    lines = rest.splitlines()
    misses = []
    for ln in lines:
        if not ln.startswith('  '):
            break
        misses.append(ln[2:])
    if only and sum(1 for m in only[0] if m in misses) < bad:
        return (f'{name}: FAIL\n  fails beyond its known gap ({cure}: {why}); its misses:\n'
                + rest), bad
    return (f'{name}: KNOWN GAP   ({cure}: {why})\n'
            + ''.join(f'  {m}\n' for m in misses)), 0


def run(checks, names, step=0.5, jobs=None, seeds=None, gaps=None):
    """carttest.run with the known gaps (gaps: KNOWN_GAPS if None;
    gap_verdict): the misses, counted, a known gap's not; then a line
    naming the known gaps that ran, if any."""
    gaps = KNOWN_GAPS if gaps is None else gaps
    names = names or list(checks)
    if seeds is not None:
        kept = [n for n in names if carttest.sweep_seed(n) <= seeds]
        if len(kept) < len(names):
            print(f'(--seeds {seeds}: {len(names) - len(kept)} checks of later seeds skipped)')
        names = kept
    bad, held = 0, []
    for name, b, out in suitepool.each(carttest.captured,
                                       [(n, checks[n], step) for n in names], jobs):
        text, b = gap_verdict(name, b, out, gaps)
        if name in gaps and text.startswith(f'{name}: KNOWN GAP'):
            held.append(name)
        print(text, end='')
        sys.stdout.flush()
        bad += b
    if held:
        print(f'{len(held)} known gaps, not counted (KNOWN_GAPS, ruling F16): {" ".join(held)}')
    return bad


def gap_pass(screens, events, out):
    """(static_known_gaps' check that always passes: a known gap's PASS)"""
    return []


def gap_fail(screens, events, out):
    """(static_known_gaps' check that always fails, with one miss)"""
    return ['a miss']


def static_known_gaps():
    """The known gaps (KNOWN_GAPS, ruling F16): each a check of CHECKS and
    cured by Task 8 or 9 (the PIA's), Task 11 (the RAM screen's heartbeat:
    pk-late-pass-xl-nokey), Task 13 (an input read before its chip answers:
    wd-nogtia-words, -xe, cured there), Task 15 (timer 4 dying mid-count with bank 1
    not proved: pk-t4from-noram, -xl; cured by hand, ruling T15-1) or Task
    18 (a test's own wait with no input left: two-alone-final, -xl, Task
    17's fix round 1);
    and run()'s mechanism,
    on checks with no image
    (no simulator: their fn only): a known gap that PASSes is a FAIL; one
    that FAILs is KNOWN GAP, not counted; one with its only misses given
    and another miss is a FAIL; a check not on the list is as it is. The
    misses, counted."""
    import contextlib
    import io
    bad = [f'{n}: not a check' for n in KNOWN_GAPS if n not in CHECKS]
    bad += [f'{n}: names no cure by Task 8, 9, 11, 13, 15, 18 or a one-page task ({e[0]!r})'
            for n, e in KNOWN_GAPS.items() if not re.search(r'\bTask (8|9|11|13|15|18)\b|one-page Task \d', e[0])]
    ok, no = (None, [], [('fn', 0, gap_pass)]), (None, [], [('fn', 0, gap_fail)])
    gaps = {'g-pass': ('Task 9', 'test'), 'g-fail': ('Task 9', 'test'),
            'g-only': ('Task 9', 'test', ['a miss']), 'g-beyond': ('Task 9', 'test', ['b miss'])}
    for name, check, gapped, want, head in (
            ('g-pass', ok, gaps, 1, 'g-pass: FAIL\n  known gap now passes'),
            ('g-fail', no, gaps, 0, 'g-fail: KNOWN GAP'),
            ('g-only', no, gaps, 0, 'g-only: KNOWN GAP'),
            ('g-beyond', no, gaps, 1, 'g-beyond: FAIL\n  fails beyond its known gap'),
            ('g-fail', no, {}, 1, 'g-fail: FAIL\n  a miss'),
            ('g-pass', ok, {}, 0, 'g-pass: PASS')):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            got = run({name: check}, [name], jobs=1, gaps=gapped)
        if got != want or not buf.getvalue().startswith(head):
            bad.append(f'{name} ({"listed" if gapped else "not listed"}): counted {got}, '
                       f'not {want}; {buf.getvalue().splitlines()[0]!r}')
    print(f'the known gaps: {len(KNOWN_GAPS)}, each a check cured by Task 8, 9, 11, 13, 15, 18 or a one-page task; a known gap '
          f'that PASSes a FAIL, one that FAILs KNOWN GAP (not counted), a miss beyond its '
          f'only misses a FAIL, any other check as it is: {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


HINTWAY = re.compile(r'\b(SPACE|START|SELECT|OPTION)\b|\b[A-Z]/|\^')   # (^: an arrow, below)
HINTSTR = re.compile(r"[dc]'(?:[^']|'')*'\*?|[^,]+")
HINTARROW = re.compile(r'AR_(UP|DN|LT|RT)|ARB(\+[0-3])?|\$(4[0-3]|5[C-F]|6[0-3])', re.I)


def static_hintrows():
    """The hint rows (the three-ways spec's "The hint rows"; its plan's
    Task 9): every screen row that names a way (a key, START, SELECT,
    OPTION, X/ and the like, or an arrow) fits in 40 columns. The suite's,
    the menu's and the tapes' and disks' loaders' (every dta line in
    src/**/*.asm but the ROM map's, a tool of its own): its characters and
    its arrows (AR_*, ARB+n, $40-$43, $5C-$5F, $60-$63: a column each; no
    other byte, terminator or leading mask, counted; $FF ends a row), plus
    the column a PRINT puts it at; the dead test's lines (text.txt, as
    mkdtext.py reads them). The page's own keys row: op-page-text. The rows over 40, counted."""
    src = carttest.ROOT / 'src'
    rows, bad = [], []                  # (width, where, text)
    col = {}                            # label: the widest PRINT column it is put at
    for f in sorted(src.rglob('*.asm')):
        if f.parent.name == 'rommap':
            continue
        for m in re.finditer(r'PRINT\s+[^,\n]+,\s*(\d+),\s*(\w+)', f.read_text(encoding='latin-1')):
            col[m[2]] = max(col.get(m[2], 0), int(m[1]))
    for f in sorted(src.rglob('*.asm')):
        if f.parent.name == 'rommap':
            continue
        for n, ln in enumerate(f.read_text(encoding='latin-1').splitlines(), 1):
            m = re.match(r"^(\w+)?\s+dta\s+((?:[^';]|'(?:[^']|'')*')*)", ln, re.I)
            if not m or "'" not in m[2]:
                continue
            text = ''
            for it in (x.strip() for x in HINTSTR.findall(m[2])):
                if it[:2].lower() in ("d'", "c'"):
                    text += it[2:].rstrip('*')[:-1].replace("''", "'")
                elif HINTARROW.fullmatch(it):
                    text += '^'
                elif it.upper() == '$FF':
                    text += '\n'
            for row in text.split('\n'):
                if HINTWAY.search(row):
                    rows.append((len(row) + col.get(m[1], 0), f'{f.relative_to(src).as_posix()}:{n}', row))
    for n, ln in enumerate((src / 'deadtest' / 'text.txt').read_text(encoding='utf-8').splitlines(), 1):
        if ln.strip() and not ln.startswith('#'):
            name, variant, *rest = ln.split(None, 2)
            body = (rest[0].rstrip() if rest else '').translate({ord(c): '^' for c in mkdtext.ARROWS})
            if HINTWAY.search(body):
                rows.append((len(body), f'deadtest/text.txt:{n}', body))
    bad = [r for r in rows if r[0] > 40]
    top = max(rows)
    print(f'the hint rows: {len(rows)} rows that name a way (the suite\'s, the standalone\'s '
          f'text.txt), each within 40 columns with its PRINT column (the '
          f'widest {top[0]}: {top[1]}): {"PASS" if not bad else "FAIL"}')
    for w, where, row in bad:
        print(f'  {where}: {w} columns: {row}')
    return len(bad)


def old42():
    """build/scratch/old42.car: the 8 Mbit .car (type 75) as type 42."""
    src = BUILD / 'diag-cart-8mbit.car'
    if not src.exists():
        return
    raw = bytearray(src.read_bytes())
    raw[4:8] = struct.pack('>I', 42)
    SCRATCH.mkdir(exist_ok=True)
    (SCRATCH / 'old42.car').write_bytes(raw)


def trc0():
    """build/scratch/tr-e0c0.rom (TRC0): the translator ROM 537B7D48 (a
    400/800 OS in an XL/XE's 16K chip) with its $E000-$EFFF, a listed $E000
    chip's 4K, at $C000-$CFFF too."""
    src = carttest.sysrom('537B7D48')
    if not src.exists():
        return
    d = bytearray(src.read_bytes())
    d[:0x1000] = d[0x2000:0x3000]
    SCRATCH.mkdir(exist_ok=True)
    TRC0.write_bytes(d)


def main():
    jobs, args = suitepool.jobs_arg(sys.argv[1:])
    seeds, args = carttest.seeds_arg(args)
    if '--words' in args:
        sys.exit(1 if words() else 0)
    if '--static' in args:
        sys.exit(1 if static() else 0)
    if '--layout' in args:
        raw = (BUILD / 'diag-cart-8mbit.bin').read_bytes()
        n = layout(raw, 'diag-cart-8mbit.bin')
        # the .car (a release file too: emulators, the MiSTer, the simulator):
        # 'CART', type 75, the sum of its bytes, then the raw 1 MB image, so
        # the checks run the bytes the flasher writes
        car = BUILD / 'diag-cart-8mbit.car'
        c = car.read_bytes() if car.exists() else b''
        ok = (len(raw) == 0x100000 and c[16:] == raw and c[:4] == b'CART'
              and c[4:16] == struct.pack('>II', 75, sum(raw) & 0xFFFFFFFF) + bytes(4))
        print(f"diag-cart-8mbit.car: type 75, the .bin's 1 MB after its header: "
              f"{'PASS' if ok else 'FAIL'}")
        n += not ok
        sys.exit(1 if n else 0)
    old42()
    trc0()
    sys.exit(1 if run(CHECKS, args, step=0.5, jobs=jobs, seeds=seeds) else 0)


if __name__ == '__main__':
    main()
