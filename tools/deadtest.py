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
from mkromid import chipline, line   # noqa: E402
from mkromid import POK_NONE, pokey_out, pokey_text, pokey_words   # noqa: E402 (Task D2)
import mkromid   # noqa: E402 (the OS rows' chips)
import mkdtext   # noqa: E402 (text.txt's lines: Task D4's keys rows)
import mkrows   # noqa: E402 (the one page's table: the one-page plan's Task 1)
from carttest import BUS800, KEYS4, XE3, XL3   # noqa: E402, F401 (D3's machines and keys)
from carttest import writes   # noqa: E402 (the shared helper)
from carttest import GO8M, GO8M_KEY, T_GO   # noqa: E402 (a key in the pass's hold: the flow-first plan's Task 2)
from carttest import T1X, T1XXL   # noqa: E402 (test 1's 16 passes: the flow-first plan's Task 16)
from carttest import PINLOG, pb_safe, _pb_safe   # noqa: E402, F401 (port B's pins: Tasks 5-7)
from carttest import notegap, notes   # noqa: E402 (voice 1's notes: the signals' Task 13)
from carttest import spknotes   # noqa: E402 (the speaker's: the signals' Task 15, shared since 16a)
from carttest import spkaspokey   # noqa: E402 (voice 1's notes on the speaker too: Task 9's PIA code)
from carttest import notes_span, sig_items   # noqa: E402 (several faults' notes: Task 16a)
from carttest import sig_audf, sig_beeps, sig_notes, sig_span, sig_speaker   # noqa: E402
# The flow-first plan's Task 16: stage A reads every OS chip 16 times, so in
# a round with the RAM good (and the PIA good: with it bad no OS is read)
# whatever comes after stage A comes later: SA16 s on a 400/800 (its OS
# reads 0.673 -> 3.290 s, the OS crumb's span), SA16XL on an XL/XE (1.504
# -> 4.708 s; stage A's end 1.970 -> 4.588 s and 2.801 -> 6.005 s), every
# such round. Measured on a good machine (a chip found
# UNSTABLE ends its own passes at once: less). A check's time t in a round's
# show is t + SA16 in round 1, t + 2 x SA16 in round 2. T_A, T_AXL: the
# first round's stage A results by then (by 4 s before: a 400/800's pass
# from 5.2 s now, an XL/XE's from 6.5 s, on the checks' 0.5 s screens).
SA16, SA16XL = 2.618, 3.204
# The flow-first plan's Task 17 (the suite's inputs, INOK): T_HO, a part
# out from just after GO8M's hand-over (17.35 s on the 400/800 and XL3)
# and before the suite's boot asks its chips (test 2's bank's inboot,
# entered at 18.21 s on both: measured on Task 17's build); T_SUM, T_SUMXE
# the RAM summary up (the chips' bank at 32.47 s on the 48K 400/800, 62.36
# s on the 130XE, the summary drawn ~0.15 s on; looked at a little later);
# SUITEPEEK: the cartridge suite's BSS bytes for suitebss (the plan's
# helper: CHIPBAD $40, INOK $D7, NOCLK $EC)
T_HO, T_SUM, T_SUMXE = 17.44, 34, 66
SUITEPEEK = ['--bss', '0x0800', '--peek', '40-EC']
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


def _ranwith(t1, test, mask, bad, screens, events, out):
    """('fn', ...): test test run (MRUN, $08F0), its items (BADMASK+test) in mask bad at
    the end (the check gives --bss 0x0800 --peek 40-F0)."""
    m = re.search(r'^BSS \$0800 \+40:((?: [0-9A-F]{2})+)', out, re.M)
    b = [int(x, 16) for x in m[1].split()] if m else []
    return [] if len(b) > 0xB0 and b[test] & mask == bad and b[0xB0] & 1 << (test - 1) else \
        [f'by {t1} s: test {test} not run with items ${bad:02X} of ${mask:02X} (BADMASK+{test}, MRUN; or no peek)']


def nopic(t1, nt):
    """('fn', t1, f): no picture (controls.py's _nopic): the results page reached by t1, every
    test whose part is there run, none of nt's (MRUN's bits; 7's, $40, always: it needs the
    picture). The check gives NOPIC's peek."""
    import controls
    return ('fn', t1, functools.partial(controls._nopic, t1, nt | 0x40))


def vc0keys(S, n=11):
    """The flow-first plan's Task 18: the walk with VCOUNT stuck (no frame
    clock, no picture: no menu, the tests in order), S(k) a time of the
    vc-* checks' (round 2's show, test 1's 16 passes): a key at S(25) hands
    over, START at S(50) leaves the RAM summary's fault; from S(100), test 1's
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
    return ['--kb', ','.join([f'21:{S(25):.3f}:0.2'] + [f'21:{S(102) + 4 * k:.3f}'
                                                        for k in range(n)]),
            '--con', ','.join([f'START:{S(50):.3f}'] + [f'START:{S(100) + 4 * k:.3f}'
                                                        for k in range(n + 3)])]
DEADBK = 4                      # the first dead bank: the cold start and each round's start
                                # (start.asm):
                                # the build's (deadbk(), below), this with no build yet (bank 4
                                # since the bank-budget study's BB1 took the hello's bank out)
PROW = {'PIA': 26, 'POKEY': 27, 'ANTIC': 28, 'GTIA': 29}   # (each part's code, the design's
#   row: the cartridge suite's chip probes play the dead test's, the ho-* checks)
# The cartridge's RAM summary with the RAM bad and GTIA bad (ho-ramgtia: bank
# 2 D4; ho-ramchips-row12: banks 2 and 3 D4): the RAM's items, then GTIA's
# (its notes after the doom), each with its own closer (the signals' Task
# 16a), from the file
RAMGTIA = (sig_items(20, [dict(n=2, d=4)]) + sig_notes(29, 'suite')[len(sig_notes(5)):]
           if carttest.sig() else [])
RAMCHIPS = (sig_items(20, [dict(n=2, d=4), dict(n=3, d=4)])
            + sig_notes(29, 'suite')[len(sig_notes(5)):] if carttest.sig() else [])


def presses(at, want):
    """(s1, s2, k8): START after a RAM summary's first round whose code is
    want (from T, the summary's red: its 1 s of red, the code, the closer's
    1.4 s, into the round's 3 s pause), START 7 s on (test 1's result: the
    menu), and 8 3 s on (the results page): so the presses follow the
    file's code lengths."""
    s1 = round(at + 3 + notes_span(want))
    return s1, s1 + 7, s1 + 10

BUILD = carttest.BUILD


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
XGAME = SCRATCH / 'xegs-game.rom'  # (xgame(): game-parts' game ROM)

FOUND48 = 'FOUND: 400/800  RAM 48K'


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


def spoken(words, t1, t0=0):
    """('fn', ...): these words started one after another from t0 to t1 s
    whatever the screen showed: a phrase heard even where the screen is
    scrambled. A word is started by a switch to its bank with A its entry
    there (the simulator's cartridge A: line; the build's RIDW_<name> and
    RIDWI_<name>, build/ridbanks.asm)."""
    return ('fn', t1, functools.partial(_spoken, list(words), t1, t0))


def _spoken(words, t1, t0, screens, events, out):
    syms = ridsyms()
    word = {(v, syms[f'RIDWI_{k[5:]}']): k[5:] for k, v in syms.items() if k.startswith('RIDW_')}
    m = re.search(r'^cartridge A: (.*)$', out, re.M)
    got = [word[int(b), int(a)] for t, b, a in
           re.findall(r'([\d.]+) s bank (\d+) A=(\d+)', m.group(1) if m else '')
           if t0 <= float(t) <= t1 and (int(b), int(a)) in word]
    if any(got[i:i + len(words)] == words for i in range(len(got))):
        return []
    return [f'{t0}-{t1} s: never spoken: {" ".join(words)}' if t0 else
            f'by {t1} s: never spoken: {" ".join(words)}']


                # espeak's 1.57 s took 1.5); a key would stop it in its first bytes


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


def counter(n, t1):
    """('fn', ...): test 1's bank counter (t_rom.asm's sk_show) in the looks
    up to t1 s: every count OF n, never falling, 20 different ones or more
    (20: a look every 0.5 s, a bank every 0.23 s, 50 banks), the highest n - 2 or more
    (the last look before the end is within 0.5 s of it: at most two banks
    to go), and none once the SELF-CHECK line is up, which it is by t1.
    n None: the build's own count, bank 1's SKBANKS (skbanks())."""
    return ('fn', t1, functools.partial(_counter, n, t1))


def skbanks():
    """Test 1's count of the cartridge's banks (t_rom.asm's SKBANKS: the code
    banks, the dead test's program banks, the chips' bank and test 7's),
    from the build's labels (bank 1's, cart8m-sysa.lab): the plan's
    bank-number rule, so no count is written into a check by hand."""
    return labels_of(BUILD / 'cart8m-sysa.lab')['SKBANKS']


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


def _counter(n, t1, screens, events, out):
    n = n if n is not None else skbanks()
    got, miss, done = [], [], False
    for t, sc in sorted(screens.items()):
        if t > t1:
            break
        m = re.search(r'CHECKING CARTRIDGE: BANK (\d+) OF (\d+)', sc)
        done = done or 'self-check' in sc.lower()
        if m and done:
            miss.append(f'{t} s: the counter with the SELF-CHECK line up')
        elif m:
            if int(m.group(2)) != n:
                miss.append(f'{t} s: {m.group(0)!r}, not OF {n}')
            got.append(int(m.group(1)))
    need = 11                  # (27 banks, 6 s: 13 looks; 23 for 50 banks, 30 for 91)
    if not done:
        miss.append(f'by {t1} s: no SELF-CHECK line')
    if got != sorted(got):
        miss.append(f'the counts fall: {got}')
    if len(set(got)) < need:
        miss.append(f'by {t1} s: {len(set(got))} different counts ({got}), not {need} or more')
    elif max(got) < n - 2 or max(got) > n:
        miss.append(f'the highest count {max(got)}, not {n - 2} to {n}')
    return miss


# self-xl: its lines' look (the 83.5 s look since the signals' Task 13:
# the RAM summary's pass beeps per bank short, 0.4 s each where they were
# 0.8 s, so on an XL/XE's four banks its three rounds end 4.9 s sooner and
# test 1 starts by itself sooner: TEST 1 PASS from 83.2 s, measured, 88.1
# s before; the 88.0 s look since D3's FX9: test 1's
# self-check counts test 2's bank too, 0.23 s more; the 87.5 s look since
# D3's FX7, stage A's
# second reads: the hand-over 0.50 s later on an XL/XE, the looks of the
# checks moved by that; TEST 1 PASS from 86.6 s since 0.16's Task 5b,
# the XL/XE's $E000 half read only when shown: 0.4 s less; the 87.0 s look,
# and not yet at SELFXL - 1. From 87.00 s since Task 5, every ROM read
# twice: the OS and BASIC 0.9 s more. Before: the last reader ended at
# 85.98 s, its look 86.0; 86.03 s and the 86.5 s look before 0.16's
# counted waits, whose bigger stage A RAM code moved the CRC32 tables after it in ROM:
# fewer page crossings, so stage A's ROM CRC is 3 frames faster on an
# XL/XE, 1 on a 400/800; at 73.39 s before the pass's hold, show.asm's
# spdone, 78.39 s with its 6 s), and the lowest S it allows while test
# 1's readers are in page 1 ($0100-$018F; the build stops them at
# $01C0): 8 bytes down from $FF
SELFXL = 83.5
SELFXL = round(SELFXL + T1XXL, 1)  # (the flow-first plan's Task 16: test 1's OS read 16 times)
SELFXL = 81.5           # (Task 9b: TEST 1 PASS from 81.0 s, measured: the self-check's 50 banks)
S_LOW = 0xF4            # (Task 9b: $F4, 11 bytes down, measured since the three-ways readers;
                        # the readers end at $018F, the build's stop $01C0: 52 bytes clear)


def stack_low(t1):
    """('fn', ...): the simulator's line for test 1's readers in page 1 is
    there, its lowest S S_LOW or above."""
    return ('fn', t1, _stack_low)


def _stack_low(screens, events, out):
    m = re.search(r'^test 1: the readers ran in page 1, the lowest S \$(..)$', out, re.M)
    if not m:
        return ["no line for test 1's readers in page 1"]
    return [] if int(m.group(1), 16) >= S_LOW else [f'the lowest S ${m.group(1)}, below ${S_LOW:02X}']


# the game-* checks: an XEGS by its 32K chip, and their looks
XEGS = ['--xegs', '--osrom', '@D50260D1']
GAMET = 84.0                # (the 84.0 s look since the signals' Task 13: the RAM summary's
                            # pass beeps short, test 1 by itself 4.8 s sooner, TEST 1 PASS
                            # from 83.7 s, measured; the 88.5 s look since D3's FX9: test
                            # 1's self-check counts
                            # test 2's bank too, 0.23 s more; the 88.0 s look since D3's
                            # FX7: stage A's second reads, the
                            # hand-over 0.50 s later; TEST 1 PASS from 87.1 s since 0.16's Task 5b, the $E000
                            # half read only when shown: the 87.5 s look, not yet at
                            # GAMET - 1; from 87.50 s since Task 5, every ROM read twice;
                            # before, from 86.30 s, the 86.5 s look; 74 before the pass's
                            # hold, 79 with its 6 s)
GAMET = round(GAMET + T1XXL, 1)  # (the flow-first plan's Task 16: test 1's OS read 16 times)
GAMEX = 82.0            # (Task 9b, game-xegs: TEST 1 PASS from 81.5 s, measured: the self-check's
                        # 50 banks, so not yet at 81.0; the others' GAMET looks stay: they see it)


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
TITLE = 'DEAD TEST V' + carttest.VER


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


# The results page (the flow-first plan's Task 11, call C16): T_PG, T_PGXL
# 1 s into the speaker's first round with --nopokey (SPKBK entered 2.07 s on
# a 400/800, 2.96 s on XL3: sim.py's cartridge: line, Task 11's BASE
# build), on the checks' 0.5 s looks; stage A's chips row with POKEY out
T_PG = round(3.5 + SA16, 3)        # (+ SA16: the flow-first plan's Task 16's stage A)
# VCOUNT stuck at 0 on XL3 (vc-stuck*, st-vc0, st-t7-nopic: their S()): round 2's show from
# 31.80 s, 1.57 s later than 2 SA16XL put it (measured, Task 9b: round 1's "antic bad" on the
# speaker, Task PO, and the three-ways looks; the key at S(25) fell in its stage A): the key
# and every press after it so much later
VC0XL = 1.57
T_F1T2 = 60.68
T_F1T2XL = 66.17
# ... and these, measured on Task 9b's bench pass and runs (each round's phrases on the speaker
# too, Task PO, and the three-ways looks: the bad-PIA round's and the speaker's round's plays
# longer): before, 60.68, 66.17, 56.24 (53.62 + SA16), 177.72 s
T_F1T2, T_F1T2XL, T_F6T4, T_F6NP = 62.93, 70.40, 63.80, 190.09
T_F1PO, T_F1POXL = 60.55, 69.54     # (POKEY, GTIA and the PIA out: ruling FR-3's F1, two-none-alone; measured;
T_T4GO = 22.5           # (spk-t4dead-fault, ho-t4*: START inside the second round's code,
DT4 = round(T_T4GO - T_GO, 2)   # timer 4 dead; DT4 its lateness against carttest's T_GO)
T_T4OVGO = 24.5         # (ho-ramchips-row12: the same with GTIA dead too, an over-voltage
DT4OV = round(T_T4OVGO - T_GO, 2)   # round, its words 1.6 s longer, 1.2 with Kokoro's: Task 11's fix round 1)
# Since the flow-first plan's Task 16 the second round's SPKBK comes 2 x SA16
# later (two stage A's of 16 reads a chip): 19.70 -> 24.94 s on a 400/800,
# 21.27 -> 27.68 s on XL3; with GTIA dead too 26.61 s and 29.35 s, measured.
# The presses so much later, the same point of the code, per machine
T_T4GO, T_T4GOXL = round(T_T4GO + 2 * SA16, 2), round(T_T4GO + 2 * SA16XL + 2.02, 2)
DT4, DT4XL = round(T_T4GO - T_GO, 2), round(T_T4GOXL - T_GO, 2)
T_T4OVGO, T_T4OVGOXL = round(T_T4OVGO + 2 * SA16, 2), round(T_T4OVGO + 2 * SA16XL + 2.54, 2)
DT4OV, DT4OVXL = round(T_T4OVGO - T_GO, 2), round(T_T4OVGOXL - T_GO, 2)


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


def noclk(t1):
    """('fn', ...): the suite's NOCLK (src/common/vars.asm: vsync gave up
    waiting for a frame) is 1 at the run's end (suitebss(): the check gives
    --bss 0x0800 --peek EC-EC, or a range that holds $EC)."""
    return suitebss(t1, {'NOCLK': 1})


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
    zero page: the check gives --bss 0x0800 (the cartridge's BSS page) and
    a --peek LO-HI (offsets in it) that holds every label's byte."""
    return ('fn', t1, functools.partial(_suitebss, dict(want)))


def _suitebss(want, screens, events, out):
    lab = {p[2]: int(p[1], 16) for p in (ln.split() for ln in
           lines_of(BUILD / 'cart8m-sysa.lab')) if len(p) == 3}
    m = re.search(r'^BSS \$0800 \+([0-9A-F]{2}):((?: [0-9A-F]{2})+)', out, re.M)
    if not m:
        return ['no peek of BSS $0800 in the output (--bss 0x0800 --peek LO-HI)']
    lo, got = 0x0800 + int(m[1], 16), m[2].split()
    miss = []
    for name, v in want.items():
        at = lab.get(name, 0)
        if not lo <= at < lo + len(got):
            miss.append(f'{name} at ${at:04X} in cart8m-sysa.lab, not in the peek '
                        f'(${lo:04X}-${lo + len(got) - 1:04X}): it reads other bytes')
        elif int(got[at - lo], 16) != v:
            miss.append(f'{name} ${got[at - lo]} at the end, not ${v:02X}')
    return miss


def voice1(events):
    """POKEY voice 1's notes: (line, AUDF1) for each write of AUDC1 with a
    volume (its bits 0-3 not 0), AUDF1 as it is then: its last logged write
    (sim.py logs a register write only when it changes the register, so a
    run of notes at one pitch logs AUDF1 once, while each note turns AUDC1
    on from off). The start of the plan's notes() (ruling R54; the signals'
    Task 13 added the clock and each note's length: carttest.voice1_notes
    and notes())."""
    f, out = None, []
    for ln, r, v in events:
        if r == 0xD200:
            f = v
        elif r == AUDC1 and v & 0x0F:
            out.append((ln, f))
    return out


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


def notecount(t0, t1, audf, n):
    """('fn', ...): exactly n of voice 1's notes (voice1()) that start from
    t0 to t1 s are at AUDF1 audf."""
    return ('fn', t1, functools.partial(_notecount, t0, t1, audf, n))


def _notecount(t0, t1, audf, n, screens, events, out):
    c = sum(1 for ln, f in voice1(events)
            if f == audf and t0 * carttest.LINES_PER_S <= ln < t1 * carttest.LINES_PER_S)
    return [] if c == n else [f'{t0}-{t1} s: {c} notes at AUDF1 {audf}, not {n}']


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


# Over-voltage (the specific-diagnoses plan's Task D1): the verdict's line
# (text.txt's VERDICT MANY), its row 20 on a kernel screen, the fault core's
# overvolt.flt as simulator flags, and what a single fault must never show
# in 60 s (a no-RAM round and its turns' screens): the line in row 20 or in
# the speaker's row 1, the word, the serial console's line
MANYLINE = 'MANY FAULTS: CHECK THE POWER SUPPLY'


# POKEY's parts named (the specific-diagnoses plan's Task D2; Mike: "The
# faults are more specific so the diagnosis should be too"): by parts value v
# (mkromid.py's: 1 RANDOM, 2 timer 1, 4 timer 2, 8 timers 3+4; 0 here: not
# there), its line as the POKEY turn shows it and stage A's detail row (row
# 15, the results page's line 6) has it, and its words (after the turn's
# first, "pokey"; stage A's phrase the same)
def pokline(v):
    return chipline('POKEY', pokey_text(v) if v else POK_NONE)


# The bad-PIA round (the flow-first plan's Task 8): T_NP, 3 s into the first
# bad-PIA screen (NOPIABK's results), --piaa1 0 with the RAM good: the round's
# probe fails, sbns proves bank 1, stage A runs from $0400 told (Y 2), the
# console bank's probe fails too and NOPIABK shows from 0.75 s (measured on
# 53ac36b's build, where the show bank came then; on Task 8's the same)
T_NP = 4


# (Task 9b: the XL's from 44.34 s, measured: its turns' looks since the three-ways plan's
# Tasks 4-5 and the RL/PO rereads and speaker's passes before the PIA's turn, 2.47 s later)


CHECKS = {
    # the diag start: every bank's tail leads to the dead test, which hands
    # over to the suite (its RAM test's FOUND line), on each cartridge
    'skel-8m': ('diag-cart-8mbit.car', GO8M, [(1, '#dead#test'), (40, FOUND48)]),
    'skel-old8m': ('scratch/old42.car', GO8M, [(1, '#dead#test'), (40, FOUND48)]),
    # the standalone 8K: no suite to hand over to
    # (and its row 12 with no RAM is blank: v0.15's line is in its image,
    # never shown)
    'skel-std': ('diag-deadtest.car', ['--ram', '0'],
                 [(1, '#dead#test'), (20, '!FOUND:'), (20, '!OTHER CHIPS NEED RAM')]),
    # the build number (the build-number plan's Task 1): row 0 ends with
    # the version, build.py's VERSION (v0.16.N: two digits after the second
    # point from 10), at 1 s; the serial's first line is the title with it
    'title-ver': ('diag-cart-8mbit.car', ['--ram', '0'],
                  [(1, carttest.titlerow('#dead#test')), console_is([TITLE], 12)]),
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

    # The machine, the suite's own answer (common/machtest.asm: PB0 switches an XL/XE's OS ROM out,
    # never what $C000 reads). Mike's 800 with the $E000 chip in the math socket is a 400/800 and its port B
    # never written as an XL/XE's (joystick ports); an 800XL with a flaky OS bit, a 16K 600XL
    # and an XL with a bit stuck in the RAM under its OS are XL/XEs. No instruction from the OS ROM.
    'go-board-mike': ('diag-cart-8mbit.car', ['--sockets', 'D=E,E=FP,F=F', '--emptyread', 'noise',
                                              '--fight', 'flaky', '--kb', '21:10', '--romtrap'],
                      [ever(r'FOUND: 400/800  RAM 48K', 60), never(r'FOUND: XL/XE', 60),
                       *(('ev', 12, 60, 0xD301, v, 'max', 0) for v in (0xFE, 0xE3, 0x7F)),
                       ('out', 'hand-over at', 12), ('out', '!romtrap:', 60)]),
    **{f'go-{x}': ('diag-cart-8mbit.car', ['--xl', *opt, '--kb', '21:10', '--romtrap'],
                   [ever(rf'FOUND: XL/XE  RAM {k}K', 60), never(r'FOUND: 400/800', 60), *more,
                    ('out', 'hand-over at', 12), ('out', '!romtrap:', 60)])
       for x, opt, k, more in (
           ('xl-flaky', ['--romflaky', 'C000-C0FF:1'], 64, []),
           ('600xl', ['--ram', '0x4000'], 16, []),
           ('xl-badram', ['--stuck', '4:3:0'], 48, [ever(r'7 BANK 4 \$C000-\$FFFF +fail', 60)]))},
    'memtest-romtrap': ('diag-cart-8mbit.car', ['--xl', '--auto', '--walk', '9', '--romtrap',
                                                *SFONT, *GO8M],
                        [clock(MEMT), ('out', 'hand-over at', 19), ('out', '!romtrap:', MEMT),
                         ('out', '!font:', MEMT)]),
    'memtest-noE000': ('diag-cart-8mbit.car', ['--nochip', 'E000', '--emptyread', 'noise',
                                               '--kb', '21:10', '--auto', '--walk', '9',
                                               '--romtrap', *SFONT],
                       [clock(MEMT8), ('out', 'hand-over at', 12), ('out', '!romtrap:', MEMT8),
                        ('out', '!font:', MEMT8)]),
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
    # (The flow-first plan's Task 16: each round's stage A SA16 longer, so
    # the key comes 2 x SA16 later, at the same point of round 2's show,
    # and the suite's presses after it so much later, those after test 1
    # its 16 passes' T1X later again: S())
    **{f'vc-stuck{v}{t}': ('diag-cart-8mbit.car',
                           m + ['--vcountstuck', v, '--kb', f'21:{S(25):.3f}:0.2',
                                '--con', f'START:{S(50):.3f},START:{S(100):.3f},START:{S(104):.3f}',
                                '--bss', '0x0800', '--peek', 'EC-EC'],
                           [handed(S(25), S(25.5)),
                            ('ev', S(100), S(104), 0xD200, 121, 'max', 0),    # test 2 runs on
                            ('ev', S(104), S(110), 0xD200, 121, 'min', 1),    # its end: a fail
                            beeps(S(104), S(110), {981: 3}), writes(S(105), S(110), 1000),
                            ('out', 'BADMASK[1..9] $00 $02 $00', S(110)), noclk(S(110))])
       for v in ('0', '200')
       for t, m, S in (('', [], lambda k: k + 2 * SA16 + (T1X if k >= 100 else 0)),
                       ('-xl', XL3, lambda k: k + 2 * SA16XL + VC0XL * (k >= 25) + (T1XXL if k >= 100 else 0)))},
    # ... and on to the final result (FX3's review, fix round 1; the walk
    # since the flow-first plan's Task 18: vc0keys(), its tests run with no
    # clock): VCOUNT stuck at 0, START at 50 s from the RAM summary's fault
    # (FX5: ANTIC found bad again, CHIPBAD 2 at the end), then from 100 s
    # START every 4 s and Y every 4 s between: tests 2-6 run in turn (no
    # picture: no menu, the tests in order; test 6's "hello" plays its
    # seven words and waits for its answer with no clock, the fifth on the
    # speaker, its one bit a beep of about 783 Hz at S(137.42) on both
    # machines, alone from S(136.5) to S(138): Task 18's review, M5, the
    # look its rewrite had lost; its mutant, that word silent with its
    # timing kept, hello.asm's hl_md 1 -> 0, fails it and nothing else
    # here), test 7 is NOT TESTED (NO
    # PICTURE: the notice, yellow, from about S(140)), START at S(144) leaves
    # it: the final result, a fault (red, the doom twice: six beeps of 981 Hz),
    # the writes going on. At the end BADMASK is test 2's $02 (its keys not
    # pressed) and test 3's $07 (Y ended it before any console key), none
    # with item 8; every test but 7 ran (MRUN $3F); TEST 8 (final's), NOCLK
    # 1. Measured on the 400/800 (test 7's notice 150.0 s, the final's red
    # 154.0 s); the XL/XE by S() (its round 2's show and test 1's passes).
    # (Until Task 18: tests 2-6 each failed at once, item 8, and test 7,
    # skipped with no picture, passed.)
    **{f'vc-stuck0-final{t}': ('diag-cart-8mbit.car',
                               m + ['--vcountstuck', '0'] + vc0keys(S)
                               + ['--bss', '0x0800', '--peek', '40-F0'],
                               [handed(S(25), S(25.5)),
                                ('ev', S(100), S(104), 0xD200, 121, 'max', 0),    # test 2 runs
                                beeps(S(142.5), S(144), {783: 1}),                # the hello's speaker
                                ('ev', S(148.3), S(152), 0xD01A, 0x1C, 'min', 1),  # 7: the notice
                                ('ev', S(152), S(160.5), 0xD200, 121, 'min', 1),  # the final: a fault
                                ('ev', S(152), S(160.5), 0xD01A, 0x34, 'min', 1),
                                beeps(S(152), S(160.5), {981: 6}), writes(S(153), S(160.5), 1000),
                                ('out', 'BADMASK[1..9] $00 $02 $07 $00 $00 $00 $00 $00 $00',
                                 S(160.5)),     # (Task 9b: vc0keys' walk, test 7 8 s later)
                                suitebss(S(160.5), {'TEST': 8, 'NOCLK': 1, 'CHIPBAD': 2,
                                                    'MRUN': 0x3F})])
       for t, m, S in (('', [], lambda k: k + 2 * SA16 + (T1X if k >= 100 else 0)),
                       ('-xl', XL3, lambda k: k + 2 * SA16XL + VC0XL * (k >= 25) + (T1XXL if k >= 100 else 0)))},
    # VCOUNT topping out at 110 (sim.py's --vcounttop: up to 110, then 110):
    # the dead test calls ANTIC bad (its row), a key at 25 s goes on, and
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
    # XL/XE too (the flow-first plan's Task 16: S() as vc-stuck0-final's,
    # test 1's end, the menu's START, after its 16 passes)
    **{f'vc-top110{t}': ('diag-cart-8mbit.car',
                         m + ['--vcounttop', '110', '--kb', f'21:{S(25):.3f}:0.2',
                              '--con', f'START:{S(50):.3f},START:{S(98):.3f},START:{S(103):.3f},'
                              f'START:{S(110):.3f}'],
                         [handed(S(25), S(25.5)), (S(50), 'RAM PASSED  ANTIC BAD'),
                          (S(60), found), (S(98), 'TEST 1 PASS'), (S(98), S(103), '#menu#'),
                          (S(104), S(110), '##2#keyboard#'), (S(104), S(110), 'PRESS EVERY KEY'),
                          (S(111), S(116), 'TEST 2 fail, ITEMS 2'), never('NO FRAME CLOCK', S(116))])
       for t, m, found, S in (('', [], FOUND48, lambda k: k + 2 * SA16 + (T1X if k >= 98 else 0)),
                              ('-xl', XL3, 'FOUND: XL/XE  RAM 64K',
                               lambda k: k + 2 * SA16XL + (T1XXL if k >= 98 else 0)))},

    # the cartridge's suite runs the dead test's quick chip probes again
    # (D3's FX5; Mike's fault run: the suite said ALL PASSED after the dead
    # test had called a chip bad; his A 4: a key still goes on past a chip
    # fault, so the suite finds the chip again by its own probes, never by
    # a remembered flag). chipchk (src/common/chipchk.asm, in the chips'
    # bank since ruling R58: src/cart/chipbank.asm) runs after the RAM
    # test's last bank: with a part bad the summary's line is
    # RAM PASSED  <part> BAD, never ALL PASSED; the border red (C_RED $34,
    # report's) and never green (C_GREEN $C8, C_GFLASH $CC: G10) in the
    # round of the code; the doom, then the part's code as the dead test
    # plays it, at the ROM test's tones (the signals' Task 16a: the design's
    # rows 26-29, signals.txt's suite shapes): the marker (two blips, 780
    # Hz), ANTIC and GTIA 4+3 long (AUDF1 96), POKEY 4+2, the PIA 4, then
    # one short (47; GTIA two) and the closer, every note's Hz, length and
    # quiet as the file says (notes(), from T to T + 2 s past the code's
    # length: the second round's doom comes 4.4 s after its closer ends);
    # never the charge (its first note, AUDF1 81). With POKEY out
    # (ho-nopokey) the charge's 'max' 0 is vacuous (POKEY's writes are
    # logged nowhere): there the speaker's beeps, all at 981 Hz, in the
    # same rhythm (spknotes()). The long beeps counted too by voice 1's
    # notes (notecount(): AUDC1's on-writes, ruling R54), the first round's
    # by T + 12 s. (v0.16's, before the signals' Task 16a: no marker, the
    # counts straight, GTIA ANTIC's one short.) T, the summary's time, just
    # before its red (measured): a key
    # or START at 20 s, the hand-over then, 35.21 s on the 400/800 and
    # 39.91 s on the XL/XE (GTIA dead: its code's round runs past 20 s);
    # since the flow-first plan's Task 2 the dead test loops, so a press at
    # 20 s fell in the next round's RAM test for ANTIC's, POKEY's and timer
    # 4's faults (nothing is read there): their key or START is at T_GO
    # (17.34 s, inside the first round's show of each, as GO8M's in a
    # pass's hold), the hand-over at 17.35 s, the red at 32.55-32.61 s and
    # 37.25-37.39 s (32.76-32.81 s and 37.54-37.62 s before Task 7's fix
    # round 1). The PIA's cases with no key of their own (P4: with the
    # PIA bad nothing goes on at a press, FX2) go on by GO8M's key in the
    # pass's hold, before the fault (from 20 s or 30 s): the red at 32.59
    # s and 37.28 s, and 32.60 s on the XL/XE with A1 at 1 from 30 s
    # (underos's PORTB switch then reaches PBCTL: no RAM found under the OS,
    # bank 4 NOT FOUND, so 4.8 s sooner). (The suite starts 0.2-0.3 s later
    # after GO8M's key than after the pass's own hand-over, 17.44 s and
    # 18.19 s before Task 2, whose reds were 32.69 s, 38.14 s and 33.45 s:
    # the key is still down for the suite's first 0.1 s.) The code in T to
    # T + 12 s is the first round's (the second round's longs come 12.8 s
    # after T at the soonest: the PIA's 4 on the 400/800).
    # A1 (the PIA's RS0) letting go at 30 s is the fault core's menu codes
    # 22 and 23, Mike's "two faults went undetected" (REPORT.md:90-101);
    # with it at 0 piachk's reads first (P13) find port A and port B where
    # PACTL and PBCTL should be and write nothing, so on the XL/XE port B,
    # its MMU, stays as it was: the machine line still XL/XE once piachk
    # has run (looked for from T on) and test 1 still passes
    # (ho-pia-a1-30-xl: the summary goes on by itself after three rounds of
    # the code, test 1 passes by 125 s). A scratch build with piachk's reads
    # first taken out fails it (R56-R58's report). (Not checked: when the
    # summary comes on a 16K 400/800, maybe before 30 s.) RED on 546d886's
    # build: ALL PASSED at T and the charge, in every case. The XL/XE's
    # twins too. Since the POKEY-out plan's Task P2 (ruling F14) POKEY out
    # from power-on never reaches the suite by itself (pk-out*; since Mike's
    # ruling F14-2 a press in the code does, pog-suite-*): ho-nopokey's POKEY
    # goes out after the hand-over instead, 0.05 s before T (--nopokeyat,
    # as the ho-nopokey-*-s sweeps'; the pass goes on by GO8M's key): the
    # summary's code on the console speaker with POKEY out is still looked
    # at. Since the flow-first plan's Task 7 fix round 1 (28 bytes in bank
    # 0's boot: the RAM test's branches cross pages differently, the suite's
    # RAM test ends 0.21 s sooner on the 400/800, 0.30 s on the XL/XE, 0.65
    # s on the 130XE) its T is the chips bank's entry, 32.44 s and 37.14 s
    # (measured; the red at 32.56 s and 37.26 s), POKEY out 0.05 s before it.
    # The other rows' T too, re-measured on Task D1's build (Task 7's
    # review: their windows opened about 0.1 s after the red): the chips
    # bank's entry, 32.43-32.44 s and 37.13-37.14 s (vctop128's XL/XE
    # 37.21 s; pia-a1h-30's XL/XE 32.44 s), the red 0.11-0.18 s after it
    # (32.55-32.61 s and 37.25-37.39 s; pia-a1h-30-xl 32.60 s); gtiadead's
    # stays (its key at 20 s: the entry 35.09 s and 39.79 s, the red 35.21
    # s and 39.91 s)
    **{f'ho-{c}{t}': ('diag-cart-8mbit.car', m + (a(at) if callable(a) else a),
                      [(70, '!ALL PASSED'), (70, f'RAM PASSED  {part} BAD'),
                       ('ev', at, 70, 0xD01A, 0x34, 'min', 1),
                       ('ev', at, at + 12, 0xD01A, 0xC8, 'max', 0),
                       ('ev', at, at + 12, 0xD01A, 0xCC, 'max', 0),
                       ('ev', at, 70, 0xD200, 81, 'max', 0),
                       spknotes(at, round(at + 2 + sig_span(PROW[part], 'suite'), 2),
                                sig_speaker(PROW[part], 'suite')) if spk else
                       notes(at, round(at + 2 + sig_span(PROW[part], 'suite'), 2),
                             sig_notes(PROW[part], 'suite'), quiet=True)]
                      + ([] if spk else [notecount(at, at + 12, 96, n)])
                      + ([(at, 140, 'FOUND: XL/XE  RAM 64K'), (140, 'TEST 1 PASS')]
                         if c == 'pia-a1-30' and t else []))
       for c, a, part, n, spk, a800, axl in (
           ('gtiadead', ['--gtiadead', '--kb', '21:20:0.2'], 'GTIA', 7, False, 35.1, 39.8),
           ('vctop128', ['--vcounttop', '128', '--kb', f'21:{T_GO}:0.2'], 'ANTIC', 7, False,
            32.44, 37.22),
           ('pokeydead', ['--pokeydead', '--kb', f'21:{T_GO}:0.2'], 'POKEY', 6, False,
            32.44, 37.14),
           ('nopokey', lambda at: ['--nopokeyat', f'{at - 0.05:.2f}', *GO8M], 'POKEY', 6, True,
            32.44, 37.14),
           ('t4dead', lambda at: ['--pokeyt4dead', '--con',     # (the XL/XE's at is the later)
                                  f'START:{T_T4GO if at < 37.14 + DT4 else T_T4GOXL}'],
            'POKEY', 6, False, 32.44 + DT4, 37.14 + DT4XL),
           ('pia-a1-30', ['--piaa1', '0', '--piaaat', '30', *GO8M], 'PIA', 4, False, 32.44, 37.14),
           ('pia-a1h-30', ['--piaa1', '1', '--piaaat', '30', *GO8M], 'PIA', 4, False, 32.44, 32.44))
       for t, m, at in (('', [], a800), ('-xl', XL3, axl))},
    # A0 (the PIA's RS1) at 1 from 20 s, after the hand-over (GO8M's key in
    # the pass's hold, since the flow-first plan's Task 2; the pass's own
    # before it): the XL/XE as the MiSTer's settings had it, and its
    # 400/800 twin (the name is the plan's: the XL/XE's check first, P4).
    # T the chips bank's entry (37.14 s and 32.44 s), just before the
    # summary's red, 37.29 s and 32.59 s (measured on Task D1's build)
    **{f'ho-{c}': ('diag-cart-8mbit.car', m + ['--piaa0', '1', '--piaaat', '20', *GO8M],
                   [(70, '!ALL PASSED'), (70, 'RAM PASSED  PIA BAD'),
                    ('ev', at, 70, 0xD01A, 0x34, 'min', 1),
                    ('ev', at, at + 12, 0xD01A, 0xC8, 'max', 0),
                    ('ev', at, at + 12, 0xD01A, 0xCC, 'max', 0),
                    ('ev', at, 70, 0xD200, 81, 'max', 0),
                    notecount(at, at + 12, 96, 4)])
       for c, m, at in (('xl-piaa0h', XL3, 37.14), ('piaa0h-800', [], 32.44))},
    # two parts at once (the R56-R58 review's gap): timer 4 dead from power-on
    # (the dead test calls POKEY bad, START at 20 s goes on) and A1 (the
    # PIA's RS0) at 0 from 30 s: the summary names both in the tree's order
    # and counts both (FAILURES: 2), and its code is the first part's,
    # POKEY's 6 long, not the PIA's 4 (T 32.77 s and 37.54 s, measured;
    # START at T_GO, inside the first round's show: Task 2's loop. 35.21 s
    # and 39.91 s with START at 20 s before it). A cover: 1c88b5d's build
    # named both already
    # (Since the flow-first plan's Task 11 a timer-4-dead round ends after
    # its first pause's words: START at T_GO met them, so the press is
    # T_T4GO's, in the second round's code, and the A1 fault and every time
    # after the hand-over DT4 later, as measured: the chips bank's entry
    # 37.59 s and 42.29 s, 32.44 s and 37.14 s plus DT4)
    **{f'ho-t4pia{t}': ('diag-cart-8mbit.car',
                        m + ['--pokeyt4dead', '--piaa1', '0', '--piaaat', f'{30 + dt:.2f}',
                             '--con', f'START:{T_GO + dt}'],
                        [(70, '!ALL PASSED'), (70, 'RAM PASSED  POKEY PIA BAD'),
                         (70, 'FAILURES: 2'), ('ev', at, 70, 0xD01A, 0x34, 'min', 1),
                         ('ev', at, at + 12, 0xD01A, 0xC8, 'max', 0),
                         ('ev', at, at + 12, 0xD01A, 0xCC, 'max', 0),
                         ('ev', at, 70, 0xD200, 81, 'max', 0), notecount(at, at + 12, 96, 6)])
       for t, m, at, dt in (('', [], 32.65 + DT4, DT4), ('-xl', XL3, 37.45 + DT4XL, DT4XL))},
    # ... and on to the final result (ruling R55: the suite's own result
    # holds the chip, CHIPBAD, BADMASK's entry 0, the RAM test's own, and
    # the final reads it): GTIA dead, a key at 20 s, the summary's fault
    # (T 35.2 s, 39.9 s), START at 38 s / 43 s goes on to test 1, which
    # passes with its own pass tune (the charge, AUDF1 81, at 59.55 s /
    # 65.35 s since the chips' bank joined test 1's count: test 1 passed);
    # START at 62 s / 68 s, the menu, whose line 0 says FAIL, never PASS
    # (ruling R57; 1c88b5d said PASS there); 8 at 65 s / 71 s, the results
    # and the final code: the results page's line 0 names the part
    # (0 RAM, BANKS      GTIA BAD), and the final is a fault (red at 65.22 s
    # / 71.22 s, the doom 1.0 s on), never the charge or green; at the end
    # CHIPBAD is GTIA's bit and TEST 8 (the final's). Measured on both
    # machines. (546d886: ALL PASSED and the charge at the summary; the
    # final not every test ran, yellow and the chirp: never red, line 0
    # PASS)
    **{f'ho-gtiadead-final{t}': ('diag-cart-8mbit.car',
                                 m + ['--gtiadead', '--kb', f'21:20:0.2,35:{k8}:0.2',
                                      '--con', f'START:{s1},START:{s2}',
                                      '--bss', '0x0800', '--peek', '40-EC'],
                                 [handed(20, 20.5), (s1, 'RAM PASSED  GTIA BAD'),
                                  ('ev', at, t1p - 1, 0xD200, 81, 'max', 0),
                                  (s2, 'TEST 1 PASS'), ('ev', t1p - 1, s2, 0xD200, 81, 'min', 1),
                                  (s2 + 0.5, k8, ' 0 RAM              fail'),
                                  (k8, k8 + 5, '0 RAM, BANKS      GTIA BAD'),
                                  ('ev', k8, k8 + 7, 0xD01A, 0x34, 'min', 1),
                                  ('ev', k8, k8 + 7, 0xD01A, 0xC8, 'max', 0),
                                  ('ev', k8, k8 + 7, 0xD01A, 0xCC, 'max', 0),
                                  ('ev', k8, k8 + 7, 0xD200, 121, 'min', 1),
                                  ('ev', k8, k8 + 7, 0xD200, 81, 'max', 0),
                                  suitebss(k8 + 7, {'CHIPBAD': 4, 'TEST': 8})])
       for t, m, at, s1, t1p, s2, k8 in (('', [], 35.1, 38, 56.6, 62 + T1X, 65 + T1X),
                                         ('-xl', XL3, 39.8, 43, 64.1, 68 + T1XXL,
                                          71 + T1XXL))},    # (test 1's 16 passes: Task 16)
    # (t1p, Task 9b: test 1's charge at 56.36 s and 63.90 s, measured: its self-check's 50
    # banks, RL's 35 then Task 5's row sets; 0.24 s after t1p as before)
    # the RAM bad and a chip bad at once (ruling R57): bank 2's D4 stuck at
    # 0 from 19 s (after the dead test's RAM test; GTIA dead, a key at 20 s
    # hands over), so the suite's RAM test fails bank 2 and chipchk finds
    # GTIA. The summary names both, RAM FAILED  GTIA BAD on a row of its own
    # (15, over the RAM's detail), and counts both (FAILURES: 2); its code
    # plays the RAM's item first (the doom, bank 2's two longs, D4's five
    # shorts in fours, the closer), then the chip's (GTIA's: the marker,
    # 4+3 long at 96, two short, the closer), every note as the file says
    # (the signals' Task 16a: 23.07 s from the doom; 1c88b5d to 2031a19,
    # no marker, straight, about 17 s). START after that round (presses():
    # 66 s / 71 s; 58 s / 63 s before the signals' Task 16a) goes on to
    # test 1 (NOT JUDGED: RAM FAULT), START 7 s on (73 s / 78 s) the menu
    # (line 0: FAIL 2), 8 3 s on (76 s / 81 s) the results page:
    # line 0 0 RAM, BANKS      FAIL 2 GTIA BAD (the parts after the RAM's
    # items: the line has room), and the final a fault: red, never the
    # charge or green. T, the summary's red, 39.94 s / 44.63 s (measured:
    # the bad bank's errors slow the march). (1c88b5d: FAILURES: 2 but no
    # part named on the summary or the results page)
    **{f'ho-ramgtia{t}': ('diag-cart-8mbit.car',
                          m + ['--gtiadead', '--stuck', '4000-8000:5:0', '--stuckat', '19',
                               '--kb', f'21:20:0.2,35:{k8}:0.2', '--con', f'START:{s1},START:{s2}'],
                          [handed(20, 20.5), (s1, 'FAILURES: 2'), (s1, 'RAM FAILED  GTIA BAD'),
                           (s1, 'DETAIL: BANK 2'), ('ev', at, s1, 0xD01A, 0x34, 'min', 1),
                           notes(at, round(at + 2 + notes_span(RAMGTIA), 2), RAMGTIA, quiet=True),
                           (s2 - 1, s2, 'TEST 1 NOT JUDGED: RAM FAULT'),
                           (s2 + 0.5, k8, ' 0 RAM              fail 2'),
                           (k8, k8 + 5, '0 RAM, BANKS      fail 2 GTIA BAD'),
                           ('ev', k8, k8 + 7, 0xD01A, 0x34, 'min', 1),
                           ('ev', at, k8 + 7, 0xD01A, 0xC8, 'max', 0),
                           ('ev', at, k8 + 7, 0xD01A, 0xCC, 'max', 0),
                           ('ev', at, k8 + 7, 0xD200, 81, 'max', 0)])
       for t, m, at in (('', [], 39.9), ('-xl', XL3, 44.6)) for s1, s2, k8 in [presses(at, RAMGTIA)]},
    # ... and when the parts don't fit after the RAM's items (ruling R57's
    # row of their own): banks 2 and 3's D4 stuck at 0 from 19 s, GTIA
    # dead and timer 4 dead (the dead test calls both bad; START at 20 s
    # goes on). The results page's line 0 is 0 RAM, BANKS      FAIL 2 3,
    # where " GTIA POKEY BAD" would end at column 41, so the parts go on
    # row 12, under test 7's: 0 OTHER CHIPS     GTIA POKEY BAD. The summary
    # says RAM FAILED  GTIA POKEY BAD and FAILURES: 4, and its code is
    # GTIA's (the first in the tree's order: the marker, 4+3 at 96, two
    # short), after the RAM's two items (bank 2 D4, bank 3 D4: each with its
    # own closer), every note as the file says (32.86 s from the doom).
    # The first START at T_GO (17.34 s: inside the dead test's first round,
    # SPKBK's with timer 4 dead; at 20 s, before the flow-first plan's Task
    # 2, the round then started again, its RAM test, and the stuck bits
    # from 19 s would be the dead test's). T 39.63 s / 44.41 s (measured;
    # 42.07 s / 46.76 s with START at 20 s); START after the summary's
    # first round
    # (presses(): 75 s / 80 s; 78 s / 83 s with START at 20 s, 68 s / 73 s
    # before the signals' Task 16a)
    # goes on to test 1 (NOT JUDGED), START 7 s on the menu (fail 2 3), 8 3 s
    # on the results page.
    # (1c88b5d: no part named on the summary or the results page)
    # (Task 11: the first START in the second round's code, the stuck bits
    # and every time after DT4OV later. Since its fix round 1 (ruling
    # T11-1) this over-voltage round (GTIA and POKEY's timer 4) speaks
    # "check the power supply" before its part, about 1.6 s more: the
    # second round's code from 21.89 s and 23.45 s, so the press is
    # T_T4OVGO, 24.5 s (T_T4GO's 22.5 s fell in the XL's RAM test); the
    # hand-over 24.51 s and 24.50 s, the chips bank 46.48 s and 51.17 s,
    # measured)
    **{f'ho-ramchips-row12{t}': ('diag-cart-8mbit.car',
                                 m + ['--gtiadead', '--pokeyt4dead', '--stuck', '4000-C000:5:0',
                                      '--stuckat', f'{19 + dt:.2f}', '--kb', f'35:{k8}:0.2',
                                      '--con', f'START:{T_GO + dt},START:{s1},START:{s2}'],
                                 [handed(T_GO + dt, T_GO + dt + 0.5), (s1, 'FAILURES: 4'),
                                  (s1, 'RAM FAILED  GTIA POKEY BAD'),
                                  notes(at, round(at + 2 + notes_span(RAMCHIPS), 2), RAMCHIPS,
                                        quiet=True),
                                  (s2 + 0.5, k8, ' 0 RAM              fail 2 3'),
                                  (k8, k8 + 5, '0 OTHER CHIPS     GTIA POKEY BAD'),
                                  (k8, k8 + 5, '0 RAM, BANKS      fail 2 3'),
                                  (k8, k8 + 5, '!fail 2 3 GTIA'),
                                  ('ev', at, k8 + 5, 0xD01A, 0xC8, 'max', 0),
                                  ('ev', at, k8 + 5, 0xD01A, 0xCC, 'max', 0),
                                  ('ev', at, k8 + 5, 0xD200, 81, 'max', 0)])
       for t, m, at, dt in (('', [], 39.5 + DT4OV, DT4OV), ('-xl', XL3, 44.3 + DT4OVXL, DT4OVXL))
       for s1, s2, k8 in [presses(at, RAMCHIPS)]},
    # no fault: the pass goes on (GO8M's key in its hold, since the
    # flow-first plan's Task 2; by itself before), the chips answer, and the
    # summary says ALL PASSED with its own charge (AUDF1 81 at 32.59 s and
    # 37.28 s since Task 7's fix round 1, measured: 32.79 s and 37.59 s
    # before it, its at 32.7 and 37.5; 32.69 s and 38.14 s with the pass's own hand-over
    # at 17.44 s and 18.19 s, measured with the chips' bank; 546d886's
    # 0.15 s sooner, with no probes), as before FX5: looked for in T to
    # T + 1.5 s, so test 1's own tune (from about 59 s) can't stand in for
    # it. Covers
    **{f'ho-none{t}': ('diag-cart-8mbit.car', m + GO8M,
                       [(70, 'ALL PASSED'), (70, '!RAM PASSED  '),
                        ('ev', at, at + 1.5, 0xD200, 81, 'min', 1)])
       for t, m, at in (('', [], 32.5), ('-xl', XL3, 37.2))},
    # a random bus never passes a suite probe (Review Focus 1): POKEY out
    # on the 400/800's random bus (BUS800) and on the 130XE setting's (XE3,
    # P15), six seeds each. Out from just before chipchk (sim.py's
    # --nopokeyat; ruling R53): from power-on a random SKSTAT and KBCODE
    # read as S within a second of the suite's RAM test, which then skips
    # it and its summary (that flow is the roadmap's gap row, D4 with fs
    # 6g). The pass goes on by GO8M's key in its hold (17.35 s; since the
    # flow-first plan's Task 2: by itself before, 17.44 s and 18.19 s);
    # chipchk at 32.44 s on the 400/800 (48K) and 62.34 s on the 130XE
    # (128K), measured since the flow-first plan's Task 7 fix round 1 (32.65
    # s and 62.99 s before it, 32.54 s and 63.2 s before Task 2): POKEY out
    # at 32.39 s and 62.25 s (32.6 s and 62.9 s before; 32.5 s and 63.1 s
    # before Task 2), after the RAM test's
    # last look for S (stage 1's march: on the 130XE stage 2's skip2
    # before xebanks), and its
    # result read from the suite's BSS (CHIPBAD: POKEY's bit, 8, alone),
    # not the screen, and the border red, never green. (546d886: no
    # CHIPBAD, and green)
    **{f'ho-nopokey-{b}-s{n}': ('diag-cart-8mbit.car',
                                m + GO8M + ['--nopokeyat', str(at), '--seed', str(n),
                                            '--bss', '0x0800', '--peek', '40-40'],
                                [('ev', at, at + 3, 0xD01A, 0x34, 'min', 1),
                                 ('ev', at, at + 3, 0xD01A, 0xC8, 'max', 0),
                                 ('ev', at, at + 3, 0xD01A, 0xCC, 'max', 0),
                                 suitebss(at + 3, {'CHIPBAD': 8})])
       for b, m, at in (('noise', BUS800, 32.39), ('xe', XE3, 62.25)) for n in range(1, 7)},
    # ... and GTIA out never passes the suite's GTIA probe (ruling R56): out
    # from just before chipchk (sim.py's --nogtiaat, as R53's --nopokeyat:
    # from power-on a random CONSOL presses START at once and the dead test
    # hands over at about 1.85 s, a-nogtia-*), at 32.39 s on BUS800 and
    # 62.25 s on XE3 (since Task 7's fix round 1: 32.5 s and 63.1 s
    # before), six seeds each, its result read from the suite's BSS
    # (CHIPBAD: GTIA's bit, 4, alone: GTIA's writes are lost, so there is no
    # border to look at). 1c88b5d's probe (one P0PF read each way: nonzero,
    # then 0 after HITCLR) passed such a bus about 1 time in 256: on seed
    # 145 of either bus (the first of 13 in seeds 1-3000 by a scan of the
    # simulator's draws, 145, 335, 475 and 521 each confirmed by a run on
    # both: R56-R58's report), the -old checks, whose RED is that build;
    # the rule now (the PAL flag, then 8 reads of PF2 alone, then 8 of
    # none) about 1 time in 2^67. On 1c88b5d the sweeps' seeds 1-6 called
    # GTIA bad too (its probe failed 255 such runs in 256): covers there.
    # (The pass goes on by GO8M's key, the times as the POKEY sweep's)
    **{f'ho-nogtia-{b}-s{n}': ('diag-cart-8mbit.car',
                               m + GO8M + ['--nogtiaat', str(at), '--seed', str(n),
                                           '--bss', '0x0800', '--peek', '40-40'],
                               [suitebss(at + 3, {'CHIPBAD': 4})])
       for b, m, at in (('noise', BUS800, 32.39), ('xe', XE3, 62.25)) for n in range(1, 7)},
    **{f'ho-nogtia-{b}-old': ('diag-cart-8mbit.car',
                              m + GO8M + ['--nogtiaat', str(at), '--seed', '145',
                                          '--bss', '0x0800', '--peek', '40-40'],
                              [suitebss(at + 3, {'CHIPBAD': 4})])
       for b, m, at in (('noise', BUS800, 32.39), ('xe', XE3, 62.25))},
    # ... and GTIA out on the XL/XE's $FF bus (XL3; the whole-D3 review's
    # R67): the machine and the fault Mike ran (the fault core's
    # gtia-out.flt on the 64K XL). From power-on: CONSOL reads $FF, no
    # console key, so the dead test waits; its row calls GTIA bad and a key at 20 s hands over (20.01 s). $FF reads as NTSC, so
    # the suite's PAL gate passes and its 8 collision reads decide (R56),
    # the one bus where they do: chipchk (39.79 s) calls GTIA bad, the
    # summary says RAM PASSED  GTIA BAD, never ALL PASSED, and its code is
    # GTIA's (the doom from 40.91 s, then 7 long at AUDF1 96, 42.89-47.69
    # s, measured: the R54 count), never the charge; CHIPBAD is GTIA's bit
    # at the end. No border or speaker assertions: GTIA's writes are lost
    # (the simulator logs no COLBK write). A cover: 0ca65d3 does all this
    'ho-nogtia-xl': ('diag-cart-8mbit.car',
                     XL3 + ['--nogtia', '--kb', '21:20:0.2', '--bss', '0x0800', '--peek', '40-40'],
                     [handed(20, 20.5), notecount(39.8, 51.8, 96, 7),
                      ('ev', 39.8, 70, 0xD200, 81, 'max', 0), suitebss(70, {'CHIPBAD': 4})]),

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
    # skips the RAM test (FX5-S, audit #9), the summary names POKEY (T_SUM:
    # 34 s on the 48K 400/800, 66 s on the 130XE, measured), and no random
    # key runs a test (BASE: random keys skip the RAM test or walk the menu),
    # nor leaves test 1's result for the menu (its result from about 118 s
    # on the 400/800, 126 s on the 130XE, waits for START or fire: the
    # catch for inputs reading the keyboard whatever INOK says, the plan's
    # mutant, which the menu's own gate hides from never('TEST [2-7] '))
    **{f'si-nopokey-{b}-s{n}': ('diag-cart-8mbit.car',
                                bus + SUITEPEEK + GO8M + ['--nopokeyat', str(T_HO), '--seed', str(n)],
                                [handed(17.3, 17.4), (ts, 'RAM PASSED  POKEY BAD'),
                                 never('RAM NOT TESTED', 150), never('TEST [2-7] ', 150),
                                 never('##menu#', 150), suitebss(150, {'INOK': 0x06})])
       for b, bus, ts in (('800', BUS800, T_SUM), ('xe', XE3, T_SUMXE)) for n in range(1, 13)},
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
    **{f'si-t4-key{x}': ('diag-cart-8mbit.car', m + SUITEPEEK + ['--pokeyt4dead', '--con', 'START:8:1.6'],
                         [handed(8, 9.6), suitebss(80, {'INOK': 0x07})]) for x, m in (('', []), ('-xl', XL3))},
    # Re-review R1 (F4 in the suite): START, or a key, held from power-on
    # (bank 2's D5 stuck: the dead test shows its fault, round after round)
    # used to hang the suite's first waitrel for good (mgo's, before test 1).
    # The dead test drops the held group and goes on by the other at 10 s
    # (in-stuck-*'s press, measured there: the plan's 20 s falls in the
    # second round's RAM test); the suite's boot finds it held: HELD: on its
    # RAM test's row 21 (after the hand-over: the dead test's row 13 says
    # HELD: too), and the summary's code goes on by itself to test 1
    **{f'si-stuck-{k}{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0'] + held + go,
                            [handed(10, 10.6), (10.6, 60, f'21|HELD: {name}'), ever('TEST 1 ', 200)])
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
                          m + SUITEPEEK + GO8M + [f'--no{p}at', '25'],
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
                                m + SUITEPEEK + ['--noantic', '--con', 'START:12:1.2'],
                                [handed(12, 12.1), suitebss(40, {'INOK': 0x07})])
       for x, m in (('', []), ('-xl', XL3))},
    # Ruling T9b-1 (2026-12-21), and FW-1 on it: every wait for release is
    # bounded, at 8 s (5.2 s here: the simulator steals no DMA cycles). An
    # input that goes down after the boot's sample and stays (stuck): its
    # press is taken, and report.asm's waitrel, at its time-out, drops only
    # the group that is down, names it alone (wrdrop.asm: START, INOK $0D;
    # a key, $86; stick 1's right, INSTAT $4B, stick 2 still read, INOK 7)
    # and plays the friendly warning (the border orange, $28). From 40 s,
    # at the RAM summary (up from 33 s, its three codes to 50.5 s; bank 0:
    # its waitrel is test 2's bank's, by the stub in low RAM): test 1's page
    # by 48 s. BASE: START and SPACE held the wait for good (the summary
    # still up, INOK 7); the stick, a new press only, went on with nothing
    # dropped. -t1: START from 80 s, at test 1's result (bank 1's own
    # waitrel): the menu by 88 s (BASE: the result for good).
    # wr-held-3s: START held 3 s there and let go: nothing dropped (INOK 7),
    # no warning (the wave's first build dropped it at 1.3 s); wr-held-9s:
    # dropped, warned, named alone
    **{f'wr-stuck-{k}': ('diag-cart-8mbit.car', SUITEPEEK + a,
                         [ever('#1#roms#', 48), ('ev', 40, 48, 0xD01A, 0x28, 'min', 1), suitebss(52, v)])
       for k, a, v in (('start', GO8M + ['--con', 'START:40:999'], {'INOK': 0x0D}),
                       ('key', ['--kb', f'{GO8M_KEY},21:40:999'], {'INOK': 0x86}),
                       ('stick', GO8M + ['--joy', 'RIGHT:40:999'], {'INOK': 0x07, 'INSTAT': 0x4B}))},
    'wr-stuck-start-t1': ('diag-cart-8mbit.car', SUITEPEEK + GO8M + ['--con', 'START:80:999'],
                          [ever('#menu#', 88), ('ev', 80, 88, 0xD01A, 0x28, 'min', 1),
                           suitebss(92, {'INOK': 0x0D})]),
    'wr-held-3s': ('diag-cart-8mbit.car', SUITEPEEK + GO8M + ['--con', 'START:40:3'],
                   [ever('#1#roms#', 45), ('ev', 40, 52, 0xD01A, 0x28, 'max', 0), suitebss(52, {'INOK': 0x07})]),
    'wr-held-9s': ('diag-cart-8mbit.car', SUITEPEEK + GO8M + ['--con', 'SELECT:40:9'],
                   [('ev', 40, 48, 0xD01A, 0x28, 'min', 1), suitebss(52, {'INOK': 0x15, 'INSTAT': 0x0F})]),
    # Ruling FR-2: test 4 always reads the triggers. Fire on stick 1 held
    # from power-on: the dead test's pass goes on by GO8M's key, the suite's
    # start test names it (row 21 HELD: FIRE) and drops nothing; SPACE to
    # the menu (110 s), 4 runs test 4 (116 s), SPACE ends it (126 s): TEST 4
    # fail, its stuck fire an item, never PASS. BASE: the console keys
    # dropped with it, fire then never read: TEST 4 PASS
    'st-t4-fire-stuck': ('diag-cart-8mbit.car',
                         ['--joy', 'FIRE:0:999', '--kb', f'{GO8M_KEY},21:110,18:116,21:126'],
                         [ever(r'^21\|HELD: FIRE$', 60), ever('TEST 4 fail', 135), never('TEST 4 PASS', 135)]),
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
                             [ever(re.escape('TEST 2 NOT TESTED (POKEY)'), 250),
                              never('TEST 2 fail', 250), never('TEST 2 PASS', 250)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'st-t5-nopokey{x}': ('diag-cart-8mbit.car', m + GO8M + ['--nopokeyat', str(T_HO)] + WALK_NOPOKEY,
                             [ever(re.escape('TEST 5 NOT TESTED (POKEY)'), 300)])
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
    # no picture: test 2 run and failed, item 2, its keys left: BADMASK+2, $42)
    **{f'st-t2-ends-nogtia{x}': ('diag-cart-8mbit.car', m + ['--nogtiaat', str(T_HO), '--bss', '0x0800',
                                                           '--peek', '40-F0'] + GOS,
                                 [('fn', 400, functools.partial(_ranwith, 400, 2, 0xFF, 2))])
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
                            [ever(re.escape('TEST 4 NOT TESTED (PIA)'), 250)])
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
    # right going on; test 4 run, ports 3 and 4 not stuck, BADMASK+4's bits 2-3: no fire read
    # on GTIA's bus, which marks every port; port 1 is stuck if a right is down as it starts)
    **{f'st-t4-nogtia{x}': ('diag-cart-8mbit.car', m + ['--nogtiaat', str(T_HO), '--bss', '0x0800',
                                                      '--peek', '40-F0'] + GOS,
                            [('fn', 300, functools.partial(_ranwith, 300, 4, 0x0C, 0))])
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
    # TRIGGERS NOT TESTED (PIA), the paddles' rows (P8 the last), and never a
    # trigger's T (inverse: lower case here) at a row's end. The triggers
    # read on the PIA's bus (mutant Z, t_pad.asm's ptrig with no PTNT look):
    # the 400/800's $D3 reads paddles 1, 2, 5 and 6's down. XL3 a cover ($FF)
    **{f'st-t5-nopia{x}': ('diag-cart-8mbit.car', m + ['--nopiaat', str(T_HO), '--kb', f'{GO8M_KEY},{w}'],
                           [ever(re.escape('TRIGGERS NOT TESTED (PIA)'), t), ever(r'^ ?\d+\|P8 ', t),
                            never(r'^ ?\d+\|P[1-8] .*\d [tT]$', t)])
       for x, m, w, t in (('', [], '21:118,1D:124,21:130', 138), ('-xl', XL3, '21:126,1D:132,21:138', 146))},
    # VCOUNT stuck at 0 (no frame clock, no picture): tests 2-6 all run,
    # none with item 8 (BASE: each failed at once, NO FRAME CLOCK), NOCLK 1
    # (vc0keys(); vc-stuck0-final has the same walk's sounds). The plan's
    # mutant, tframe failing on NOCLK: items 8
    **{f'st-vc0{x}': ('diag-cart-8mbit.car',
                      m + ['--vcountstuck', '0'] + vc0keys(S) + ['--bss', '0x0800', '--peek', '40-F0'],
                      [noclk_nofail(2, 6, S(160.5))])
       for x, m, S in (('', [], lambda k: k + 2 * SA16 + (T1X if k >= 100 else 0)),
                       ('-xl', XL3, lambda k: k + 2 * SA16XL + VC0XL * (k >= 25) + (T1XXL if k >= 100 else 0)))},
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
                              ('out', 'BADMASK[1..9] $00 $03 $06 $03 $00 $00 $00 $00 $00', tf + 0.4),
                              suitebss(tf + 0.4, {'MRUN': 0x1F})])
       for x, m, t7, tf in (('', [], 247.7, 272.3), ('-xl', XL3, 256.5, 281.1))},
    # ... and test 7 NOT TESTED (NO PICTURE): not run (MRUN's bit 6 clear),
    # its notice (yellow) and never the charge (BASE: skipped with no
    # picture, it PASSED: the charge). Its line can't be seen with no
    # picture (the plan's ever('TEST 7 NOT TESTED (NO PICTURE)'): the screen
    # is the dead test's to the end), so its sound and the BSS judge it
    **{f'st-t7-nopic{x}': ('diag-cart-8mbit.car',
                           m + ['--vcountstuck', '0'] + vc0keys(S) + ['--bss', '0x0800', '--peek', '40-F0'],
                           [('ev', S(148.3), S(152), 0xD01A, 0x1C, 'min', 1),
                            ('ev', S(148.3), S(152), 0xD01A, 0xC8, 'max', 0),
                            ('ev', S(148.3), S(152), 0xD01A, 0xCC, 'max', 0),
                            suitebss(S(160.5), {'MRUN': 0x3F})])
       for x, m, S in (('', [], lambda k: k + 2 * SA16 + (T1X if k >= 100 else 0)),
                       ('-xl', XL3, lambda k: k + 2 * SA16XL + VC0XL * (k >= 25) + (T1XXL if k >= 100 else 0)))},

    # POKEY and the PIA out (a 400/800's bus): the bad-PIA round's speaker
    # (SPKNPBK) with the results page in bank 1's page (S proves it): its
    # RAM line C18's, at T_PG + 3 (the plan's; SPKNPBK from 0.72 s); the
    # verdict MANY FAULTS (two parts); no hand-over
    'two-pia-pokey': ('diag-cart-8mbit.car', BUS800 + ['--nopia', '--nopokey'] + NOPICK,   # (NOPICK:
                      # sim.py's START at 1 s, in SPKNPBK's first beep, is a press since the
                      # three-ways plan's Task 4: the hand-over at 1.00 s; Task 9b)
                      [(T_PG - SA16 + 2.5, T_PG - SA16 + 3, 'RAM: BANK 1 PASS, 2-3 NOT CHECKED (PIA)'),
                       (T_PG - SA16 + 2.5, T_PG - SA16 + 3, MANYLINE),    # (a bad-PIA round reads
                       ('out', '!hand-over at', 60)]),                     # no OS: no SA16)
    # The flow-first plan's Task 15: going on by itself (Mike's F1, the
    # coordinator's F6; the POKEY-out design's Task 15 line: neither applies
    # with POKEY out, F14). Every way to the next round passes its door
    # (main.asm's phase in the first dead bank; spkbank2.asm's s2_dr), where
    # with the round's bank 1 proved:
    # F1: no go-on group left (the keyboard held or untrusted, START and fire
    # held or GTIA's port not answering, and no last resort: the speaker's
    # round's stick, the PIA good): on, after the one play of the code;
    # F6: GTIA's port not answering (no picture) with a key or the last
    # resort left: the code again, and on after the third play (R_PLAYS, in
    # bank 1's page, set 0 each round by stage A's sample, s2_hd).
    # two-none-alone (the plan's: POKEY, GTIA and the PIA out): no way on
    # left, and since ruling FR-3 (2026-12-21, the final review's I3: the
    # spec's "always has a way on" with any chip out but bank 1's RAM) F1
    # applies with POKEY out too: the bad-PIA round's speaker, its turns,
    # then on, the hand-over at the round's end (T_F1PO, T_F1POXL,
    # measured, 60.55 s and 69.54 s: where BASE's next round came, round
    # after round for ever under F14: the door's P_POKEYOUT went first and
    # sent every POKEY-out round back, a way left or not); its older F1 form is POKEY there with its
    # timer 2 dead (the keyboard untrusted, C5), GTIA and the PIA out: the
    # bad-PIA round's speaker, its turns, the PIA's code, then on (T_F1T2,
    # T_F1T2XL: the hand-over, measured on Task 15's build; BASE: the next
    # round at 60.7 s, 66.2 s on XL3, for ever)
    **{f'two-none-alone{x}': ('diag-cart-8mbit.car', m + ['--nopokey', '--nogtia', '--nopia'],
                              [handed(t - 0.3, t + 0.3)])
       for x, m, t in (('', [], T_F1PO), ('-xl', XL3, T_F1POXL))},
    **{f'two-t2-alone{x}': ('diag-cart-8mbit.car', m + ['--pokeyt2dead', '--nogtia', '--nopia'],
                            [handed(t - 0.3, t + 0.3)])
       for x, m, t in (('', [], T_F1T2), ('-xl', XL3, T_F1T2XL))},
    'nr-down': ('diag-cart-8mbit.car', ['--ram', '0', '--joy', 'DOWN:29.5:0.3'],   # (rid-select's
                [('ev', 29.5, 35.6, 0xD200, 72, 'min', 1)]),                        # and rid-hold-
    # the PIA named and then on (the flow-first plan's Task 8; before, the
    # gate sent a key back to the round, NO GO ON (PIA) and never on): A0 at
    # 0 from power-on, the RAM good: stage A's row 12 PIA BAD in the bad-PIA
    # round's first screen, its code and "pia bad" (the PIA's, R_ROMBAD's
    # last bit, when no other part is bad; since Task 9 its turn's, the
    # round's last: 47.71 s, 52.93 s on the XL), its turns, then a key in the
    # next round's results (NOPIABK's from 49.94 s on the 400/800, 55.16 s
    # on the XL/XE: measured on task MR's build, the results held 6 s, ruling
    # MR-3; before, 45.31/50.53 s and 47.5/52.8 s, keys at 50 and 55 s) goes
    # on,
    # and the suite's machine line names the PIA. On the XL/XE, and its
    # 400/800 twin (NOPICK: sim.py's START at 1 s would go on in the first)
    **{f'ho-pia-names{t}': ('diag-cart-8mbit.car',
                            m + ['--piaa0', '0', '--kb', f'21:{k}:0.2'] + NOPICK,
                            [(T_NP, 'ANTIC OK  GTIA OK  POKEY OK  PIA BAD'),
                             spoken(['pia', 'bad'], k), handed(k, k + 0.5),
                             (k + 40, 'FOUND: ? (PIA BAD)')])
       for t, m, k in (('', XL3, 61.0), ('-800', [], 52.5))},   # (Task 9b: XL3's next round's


    # test 1's self-check (the suite's ROM test, after the RAM test) covers
    # the dead test's program banks too, the chips' bank (test 2's) and test 7's: skbanks(), 0.23 s
    # a bank (its looks: Task 8's to time again)
    'self-ok': ('diag-cart-8mbit.car', GO8M, [(72.5, 'DIAG CART  SELF-CHECK OK'),
                                            (69.5, '!DIAG CART  SELF-CHECK OK')]),
    # a byte changed in a row's bank, and in the page's last
    'self-poke': ('diag-cart-8mbit.car', ['--carpoke', f'{DEADBK + 4}:A100=00', *GO8M],
                  [(72.5, 'DIAG CART  self-check#failed'),
                   (69.5, '!DIAG CART  self-check#failed')]),
    'self-poke-top': ('diag-cart-8mbit.car', ['--carpoke', f'{pagebank()}:A000=00', *GO8M],
                      [(72.5, 'DIAG CART  self-check#failed'),
                       (69.5, '!DIAG CART  self-check#failed')]),
    # ... and in the chips' bank (its number from the build, chipbank():
    # test 2's since BB1, read twice by the count): a byte of its font copy,
    # $BC08 (character 1's top row: not on the title bar under the GTIA
    # probe's player 0, columns 13-14, and no code), so only test 1's count
    # can see it (1c88b5d had no chips' bank: its bank 115 was empty and
    # not checked)
    'self-poke-chip': ('diag-cart-8mbit.car', ['--carpoke', f'{chipbank()}:BC08=00', *GO8M],
                       [(72.5, 'DIAG CART  self-check#failed'),
                        (69.5, '!DIAG CART  self-check#failed')]),
    # ... and in test 7's bank (SYSCBK: the flow-first plan's Task 18 moved
    # test 7 there, out of bank 2; its number from the build, sysbank()): a
    # byte of its code, $A010; it takes the place in the count of the chips'
    # bank's second read (test 2's: read in its own place too), so the count
    # and its time are as before
    'self-poke-sysc': ('diag-cart-8mbit.car', ['--carpoke', f'{sysbank() or 0}:A010=00', *GO8M],
                       [(72.5, 'DIAG CART  self-check#failed'),
                        (69.5, '!DIAG CART  self-check#failed')]),
    # the bank counter on row 5 while it runs (counter(): whichever looks
    # catch it, so a frame's change before test 1 changes nothing here)
    'self-count': ('diag-cart-8mbit.car', GO8M, [counter(None, 81)]),
    # the cartridge's test 1 on an XL/XE with its BASIC, read with the
    # cartridge off: the same names and CRC32s as from a tape (rom-builtin),
    # the lines at the SELFXL s look; and the stack while the readers are in
    # the bottom of its page (S_LOW)
    'self-xl': ('diag-cart-8mbit.car', ['--xl', '--basic', '@BASIC', *GO8M],
                [(SELFXL, 'OS XL/XE   REV 2             $1F9CD270'),
                 (SELFXL, 'BASIC      REV A             $4BEC4DE2'),
                 (SELFXL, 'DIAG CART  SELF-CHECK OK'), stack_low(SELFXL),
                 (SELFXL, '!GAME  '), (SELFXL, 'TEST 1 PASS'),
                 (SELFXL - 1, '!TEST 1 PASS')]),

    # test 1 on an XE Game System (sim.py's --xegs: its one 32K chip, the
    # game at $A000 with PORTB bit 6 = 0 and BASIC out): the game is read
    # after BASIC, the cartridge off, and named by its CRC32; the stack as
    # in self-xl. The lines at the GAMET s look.
    'game-xegs': ('diag-cart-8mbit.car', XEGS + GO8M,
                  [(GAMEX, 'OS XL/XE   REV 4             $1EAF4002'),
                   (GAMEX, 'DIAG CART  SELF-CHECK OK'),
                   (GAMEX, 'BASIC      REV C             $7D684184'),
                   (GAMEX, 'GAME       MISSILE COMMAND   $BDCA01FB'),
                   (GAMEX, 'TEST 1 PASS'), stack_low(GAMEX),
                   (GAMEX - 1, '!TEST 1 PASS')]),
    # the same machine from its parts (--osrom the 16K, --basic, --game)
    'game-parts': ('diag-cart-8mbit.car',
                   ['--xegs', '--osrom', '@1EAF4002', '--basic', '@7D684184', '--game', str(XGAME),
                    *GO8M],
                   [(GAMET, 'GAME       MISSILE COMMAND   $BDCA01FB'), (GAMET, 'TEST 1 PASS')]),
    # a byte of the game changed ($B000: $F4 in the chip): UNKNOWN, item 7;
    # the OS and BASIC still named
    'game-bad': ('diag-cart-8mbit.car', [*XEGS, '--gamepoke', 'B000=00', *GO8M],
                 [(GAMET, 'OS XL/XE   REV 4             $1EAF4002'),
                  (GAMET, 'BASIC      REV C             $7D684184'),
                  (GAMET, 'GAME       unknown'), (GAMET, '!GAME       MISSILE'),
                  (GAMET, 'TEST 1 fail, ITEMS 7'), (GAMET, '!TEST 1 PASS')]),
    # no game ROM: an XL/XE with the XEGS's OS (a rev 4 chip in an 800XL)
    # says NONE, not a fault; a 16K 600XL (nothing at $A000 but the bus
    # with BASIC out: no ROM switches in) has no line, as self-xl's 64K XL
    'game-rev4-xl': ('diag-cart-8mbit.car',
                     ['--xl', '--osrom', '@1EAF4002', '--basic', '@7D684184', *GO8M],
                     [(GAMET, 'OS XL/XE   REV 4             $1EAF4002'),
                      (GAMET, 'GAME       NONE'), (GAMET, 'TEST 1 PASS')]),
    'game-600xl': ('diag-cart-8mbit.car', ['--xl', '--ram', '0x4000', '--basic', '@BASIC', *GO8M],
                   [(GAMET, 'BASIC      REV A             $4BEC4DE2'),
                    (GAMET, '!GAME  '), (GAMET, 'TEST 1 PASS')]),
    # the same 16K machine with an empty bus that isn't steady (--floatnoise:
    # every read of it another byte): still no line and no fault. No RAM at
    # $A000-$BFFF is no XEGS, so the game isn't looked for (R35)
    'game-600xl-noise': ('diag-cart-8mbit.car',
                         ['--xl', '--ram', '0x4000', '--basic', '@BASIC', '--floatnoise', *GO8M],
                         [(GAMET, 'BASIC      REV A             $4BEC4DE2'),
                          (GAMET, '!GAME  '), (GAMET, 'TEST 1 PASS')]),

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
OPROWS = {r[0]: int(r[2]) for r in mkrows.sections()['rows'] if 'DEAD' in r[4]}      # the dead test's rows: their lines
OPRAM = tuple(r[0] for r in mkrows.sections()['rows'] if 'DEAD' in r[4] and r[7] == 'RAM')
OPOS = tuple(r[0] for r in mkrows.sections()['rows'] if r[7][0] == '@')
# A good machine's whole board (OS rev B NTSC; rev 2, BASIC C); what a chip out keeps from being tested
OP8 = {r[0]: 'OK' for r in mkrows.sections()['rows'] if r[1] != 'XL'} | {'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2', 'B4': 'NONE', 'BASIC': 'NONE'}
OPX = {r[0]: 'OK' for r in mkrows.sections()['rows'] if r[1] != '800'} | {'XOS': 'K1', 'BASIC': 'REVC'}
OPNOPIA = dict.fromkeys(('SELF', 'B4', 'BASIC', 'JOYSTICKS'), 'CANT') | {'PADDLES': 'CANT2'}
OPNOPOKEY = dict.fromkeys(('KEYBOARD', 'PADDLES', 'SOUND'), 'CANT')
OPPICS = (      # the pictures, in OPDOC's order: machine, results, screen
    ('XL/XE', OPX, 'DEAD'), ('XL/XE', {**OPX, 'PIA': 'GONE', 'SELF': 'CANT'}, 'DEAD'), ('XL/XE', {**OPX, 'POKEY': 'GONE'}, 'DEAD'),
    ('400/800', {'B2': 'NORAM'}, 'DEAD'), ('400/800', {**OP8, 'B2': 1 << 3}, 'DEAD'), ('400/800', {**OP8, 'OE0': 'GONE'}, 'DEAD'),
    ('XL/XE', {k: OPX[k] for k in ('PIA', *OPRAM, 'ANTIC', 'GTIA', 'POKEY', 'B4')}, 'MENU'), ('XL/XE', OPX, 'MENU'),
    ('XL/XE', {**OPX, 'PIA': 'SELECT', **OPNOPIA}, 'MENU'),
    ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE', 'B2': 0x50, **OPNOPIA, **OPNOPOKEY}, 'MENU'),
    ('400/800', OP8, 'MENU'), ('400/800', {**OP8, 'B2': 1 << 4}, 'MENU'), ('XL/XE', {**OPX, 'OWN': 'BAD'}, 'MENU'),
    ('XL/XE', {'ZP': 'OK', 'STACK': 'OK', 'B1': 'OK'}, 'RAM'), ('XL/XE', OPX, 'RAM'), ('XL/XE', {**OPX, 'B2': 1 << 4}, 'RAM'),
    ('XL/XE', {**OPX, **OPNOPIA}, 'RAM'), ('400/800', {**OP8, 'PIA': 'GONE'}, 'RAM'),
    ('400/800', {**OP8, 'PIA': 'GONE'}, 'T1'), ('400/800', {**OP8, 'OE0': 'UNKNOWN'}, 'T1'), ('XL/XE', {**OPX, **OPNOPIA}, 'T1'),
    ('XL/XE', {**OPX, 'B2': 1 << 4, 'BASIC': 'CANT2'}, 'T1'),
    ('400/800', {**OP8, 'B2': 1 << 4, 'OWN': 'CANT'}, 'T1'), ('400/800', {**OP8, 'OWN': 'BAD'}, 'T1'),
    ('XL/XE', OPX, 'T2'), ('XL/XE', OPNOPOKEY, 'T2'), ('XL/XE', OPX, 'T3'), ('XL/XE', {'CONSOLE': 'CANT'}, 'T3'),
    ('400/800', OP8, 'T4'), ('XL/XE', OPNOPIA, 'T4'), ('XL/XE', OPX, 'T5'), ('XL/XE', OPNOPOKEY, 'T5'), ('XL/XE', OPX, 'T6'),
    ('XL/XE', OPNOPOKEY, 'T6'), ('XL/XE', {}, 'T7'), ('XL/XE', {'PICTURE': 'CANT2'}, 'T7'))


def op_want(m):
    """The dead test's every row and result on machine m: {SYM: {result: (its line, its phrase)}}."""
    return {r['sym']: {k: (f"{r['name']:<11}{text}", ws) for k, (_, text, ws) in r['results'].items()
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
        want[0] = re.sub(r'V0\.16\.xx *', lambda k: v.ljust(len(k[0])), want[0])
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
        if {r['sym'] for r in rows} != set(good) or len({r['line'] for r in rows} - {0, 1, 22, 23}) != len(rows):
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
                    got, want = p[r['line']], f"{r['name']:<11}" + (text if named or text[:5] != "CAN'T" else text.split(':')[0])
                    if screen == 'MENU' and r['line'] in keys:
                        want = want.ljust(39) + keys[r['line']]
                    if got != want or max(map(len, p)) > 40:
                        miss.append(f'{m} {screen} {sym}: {got!r}, not {want!r} (within 40)')
                    miss += [f'{m} {screen}: {x!r} names a chip' for x in p if not named and re.search('PIA|POKEY|GTIA|ANTIC', x)]
    red = [k for k, c in t['colours'].items() if 2 <= int(c[1:], 16) >> 4 <= 5]
    miss += [f'red, or near it: {red}'] * (red != ['BAD'])
    # good RAM is what BASIC's line alone needs: the dead test reads the OS's with none
    ram = [r['sym'] for r in t['rows'] if any(sym[:4] == 'CANT' and 'RAM' in x for sym, (_, x, _) in r['results'].items())]
    miss += [f'lines that need RAM: {ram}'] * (ram != ['BASIC'])
    # the verdict and the keys: two unrelated parts, one part on two rows, bank 1
    for m, res, screen, line, want in (
            ('XL/XE', {}, 'DEAD', 1, ln['TESTING']),
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE'}, 'DEAD', 1, ln['MANY']),
            ('XL/XE', {**OPX, 'B2': 1, 'ANTIC': 'VCOUNT'}, 'DEAD', 1, ln['MANY']),
            ('XL/XE', {**OPX, 'B2': 1, 'ZP': 1}, 'DEAD', 1, ln['FAULT'].format(mkrows.row('ZP')['name'])),
            ('XL/XE', {**OPX, 'PIA': 'UNSTABLE', 'SELF': 'CANT'}, 'DEAD', 1, ln['FAULT'].format('PIA')),
            ('400/800', {**OP8, 'OE0': 'SWAP2', 'OF0': 'SWAP2', 'GTIA': 'PAL'}, 'DEAD', 1, ln['FAULT'].format(mkrows.row('OE0')['name'])),
            *(('400/800', {**OP8, 'OE0': r, 'GTIA': 'PAL'}, 'DEAD', 1, w) for r, w in (
                ('UNSTABLE', ln['MANY']), ('BIT3', ln['MANY']), ('GONE', ln['MANY']),
                *((r, ln['FAULT'].format(mkrows.row('OE0')['name'])) for r in ('UNKNOWN', 'WSET1')))),
            ('400/800', {**OP8, 'B2': 'NONE', 'B3': 'NONE'}, 'DEAD', 1, ln['PASS']),
            ('400/800', {**OP8, 'ZP': 4, 'B1': 4}, 'DEAD', 22, ln['NOGO'].format(mkrows.row('B1')['name'])),
            *(('400/800', {**OP8, k: 4}, 'DEAD', 22, ln['NOGO'].format(mkrows.row(k)['name'])) for k in ('ZP', 'STACK')),     # (both are in bank 1)
            # no store: one text, whichever row is up (the cartridge has no other there)
            *((m, {k: r}, 'DEAD', at, want) for m, k, r in (*(('400/800', k, 4) for k in OPRAM), ('XL/XE', 'ZP', 'OK'), ('XL/XE', 'PIA', 'GONE'))
              for at, want in ((1, ln['NORAM']), (22, ln['NOGO'].format(mkrows.row('B1')['name'])))),
            # the suite: a fault before what isn't tested; a test at work says so whatever it has found
            ('XL/XE', {'B2': 1}, 'MENU', 1, ln['FAULT'].format(mkrows.row('B2')['name'])),
            ('XL/XE', {'B2': 1}, 'RAM', 1, ln['TESTING']),
            # (the cartridge's own fault first, but only where test 1's find belongs)
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE', 'OWN': 'BAD'}, 'MENU', 1, ln['CART']),
            ('XL/XE', {'OWN': 'BAD'}, 'T1', 1, ln['TESTING']), ('XL/XE', {**OPX, 'OWN': 'BAD'}, 'RAM', 1, ln['PASS']),
            ('XL/XE', {**OPX, 'OWN': 'CANT'}, 'MENU', 1, ln['NOTALL']),
            ('XL/XE', {**OPX, 'SOUND': 'MORE', 'KEYBOARD': 'STUCK'}, 'MENU', 1, ln['FAULT'].format(mkrows.row('KEYBOARD')['name'])),
            ('XL/XE', {**OPX, 'B2': 1, 'BASIC': 'CANT2'}, 'T1', 1, ln['NOTALL'])):
        got = mkrows.page(m, res, screen)[line]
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
    for n, (_, ws) in enumerate(t['verdicts'], len(OPROWS)):
        miss += [f'row {n}: its phrase'] * ([word[c] for c in op_proof(f'rows-{n}')[0]] != ws)
    b, lab = op_proof('rows-PAGE')
    osat, chips = OPROWS['OD8'], OPROWS['ANTIC']
    for m, o in (('400/800', '8'), ('XL/XE', 'X')):
        names = mkrows.page(m, {'B1': 'NORAM'})
        names[OPROWS['B1']] = mkrows.row('B1')['name']
        end = OPROWS['POKEY'] + 1
        at = [('T' + o, 1), ('1', osat - 1), ('O' + o, chips - osat), ('A', end - chips), ('', 22 - end), ('22', 2)]
        got = [text(b, lab[f'NB_{k}'] + 40 * i).rstrip() if k else '' for k, c in at for i in range(c)]
        miss += [f'{m} names: {got}'] * (got != names)
    ln, name = t['lines'], [mkrows.row(k)['name'] for k in OPROWS]
    verd = {'VD_TEST': ln['TESTING'], 'VD_PASS': ln['PASS'], 'VD_MANY': ln['MANY'], 'VD_GO': ln['GO'], 'VD_UNST': mkrows.row('B1')['results']['UNSTABLE'][1],
            **{f'VD_NO{n}': ln['NOGO'].format(name[n]) for n in (1, 2, 3)}, **{f'VD_F{n}': ln['FAULT'].format(k) for n, k in enumerate(name)}}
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
            s = ''
            for c in b[a - 0xA000:]:
                if c == 0xFF or c == 0xFD and not menu:
                    return s
                if c == 0xFE:
                    return s + ''.join(f' {n}' for n in range(8) if mask >> n & 1)
                s += {lab['ARB'] + 3: '>', lab['ARB'] + 2: '<', lab['ARB'] + 1: 'v', lab['ARB']: '^', 0xFD: ''}.get(c, chr(c + 32))

        def table(at, size):            # its entries, to the $FF
            at -= 0xA000
            while b[at] != 0xFF:
                yield b[at], b[at + 1:at + size]
                at += size

        def addrs(e):
            return [e[i] | e[i + 1] << 8 for i in range(0, len(e), 2)]
        own = tests if name == 'ALL' else [name]
        rows = [(f, e[0], *addrs(e[1:])) for f, e in table(lab['BD_TAB'], lab['BDLEN'])]
        tabs = {n: addrs(e) for n, e in table(lab['BS_TAB'], 11)}
        miss += [f'{name}: the screens {list(tabs)}'] * (list(tabs) != [lab[f'BS_{k}'] for k in own])
        for m, no in (('400/800', lab['BDF_XL']), ('XL/XE', lab['BDF_800'])):
            for screen in own:
                num, menu = lab[f'BS_{screen}'], screen == 'MENU'
                title, *keys = [text(a) for a in tabs[num]]
                mine = {f & 31: (f, k, text(n), res) for f, k, n, res in rows if not f & no and (menu or k == num)}
                want = mkrows.shown(m, screen)
                if list(mine) != [r['line'] for r in want] or [lab[f"BD_{r['sym']}"] for r in want] != list(mine):
                    miss.append(f'{name} {m} {screen}: the lines {list(mine)}')
                    continue

                def drawn(res, done):   # the page as the suite will draw it, its verdict left out
                    p = [title.ljust(31) + m] + [''] * 21 + keys[2 * done:][:2]
                    for r in want:
                        f, k, p[r['line']], at = mine[r['line']]
                        if r['sym'] in res:
                            sym = str(res[r['sym']])
                            entry = [addrs(e)[0] for n, e in table(at, 3) if n <= r['results'][sym][0]][-1]
                            p[r['line']] = f"{p[r['line']]:<11}" + text(entry, menu, int(sym) if sym.isdigit() else 0)
                        if menu and f & lab['BDF_KEY']:
                            p[r['line']] = p[r['line']].ljust(39) + str(k)
                    return p
                good = OP8 if m == '400/800' else OPX
                for res, done in [({}, 0), (good, 1)] + [({**good, r['sym']: sym}, 1) for r in want for sym in r['results']
                                                        if m in r['cant'].get(sym, m)]:
                    got, exp = drawn(res, done), mkrows.page(m, res, screen)
                    exp[1] = ''
                    miss += [f'{name} {m} {screen}: {g!r}, not {w!r}' for g, w in zip(got, exp) if g != w]
        verd = {'TESTING': name != 'MENU', 'CART': name in ('MENU', 'T1', 'ALL'), 'MANY': name in ('MENU', 'ALL'), 'FAULT': 1, 'NOTALL': 1, 'PASS': 1}
        miss += [f'{name}: BV_{k}' for k, on in verd.items() if on != (f'BV_{k}' in lab) or on and text(lab[f'BV_{k}']) != t['lines'][k].format('')]
        if 'BD_PART' in lab:            # (the bits' values are free: the same part, the same bit)
            got = [(b[lab['BD_PART'] - 0xA000 + 2 * n], b[lab['BD_PART'] - 0xA000 + 2 * n + 1]) for n in range(len(t['rows']))]
            same = {(r['part'], g[0]) for r, g in zip(t['rows'], got)}
            if len(same) != len({p for p, _ in same}) or len(same) != len({g for _, g in same}) or ('', 0) not in same or any(
                    g[1] != r['only'] for r, g in zip(t['rows'], got)):
                miss.append(f'{name}: the parts {got}')
        miss += [f'{name}: the parts'] * (('BD_PART' in lab) != (name in ('MENU', 'ALL')))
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
            y = (i * 5 + 3) % 14 << 4 | spk << 3 | i % 8        # (every row, every place)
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
    self-test's $5000, in its own row) and a store (store.asm); and the bank switch. The RAM's test (ramrow.asm):
    RAM too, but no page of its store; the PIA only where bank 2's judge asks it."""
    from py65.devices.mpu6502 import MPU
    miss, n, table = [], 0, MPU().disassemble
    for b in [DEADBK, *range(ridsyms()['ROWB'], ridsyms()['WORDB'])]:
        code, i = (BUILD / f'dead{b}.bin').read_bytes(), 0
        for pc, mnem, arg in lst_code(BUILD / f'dead{b}.lst'):
            op, n = code[pc - 0xA000], n + 1
            mode = table[op][1]
            a = int.from_bytes(code[pc - 0x9FFF:pc - 0x9FFD], 'little')
            if b == ridsyms()['ROWB'] + list(OPROWS).index('SELF') and mode[:2] == 'ab' and 0x5000 <= a < 0x5800:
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
            if 0 <= b - ridsyms()['PAGEBK'] < 3 and (0x33D <= a < 0x355 or a >> 8 == 8):
                continue            # (the hand-over: the warm-start marks, DTRES, DTMASK, INSTAT)
            if 0 <= s < 5 and mode == 'abs' and a >> 8 == 0xD3 and (a & 255 or mnem.upper() != 'LDA') and pc < labels_of(BUILD / f'dead{b}.lab').get('RJ_P', 0xFFFF):
                miss.append(f'bank {b} ${pc:04X}: {mnem} {arg}')
            if (op in STACKOPS and pc != 0xA006 or mode[:2] in ('zp', 'in')
                    or mode[:2] == 'ab' and a < 0xA000 or mode[:2] == 'ab' and mnem[:2].upper() == 'ST'
                    and not 0xD000 <= a < 0xD600):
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
    rom, miss, rowb, first = Path(carttest.sysrom(crc)).read_bytes(), [], ridsyms()['ROWB'], []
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


@functools.cache
def os_rows():
    """mkromid.py's: {an OS row: (its first page, [(name, the chip's bytes)])}."""
    return mkromid.os_rows(mkromid.load())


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
          'OE0': ('25', {'p': 3}), 'OF0': ('25', {'p': 4}), 'XOS': ('25', {'p': 1}), 'SELF': ('25', {'p': 1})}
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
            kind = {'OK': 'OK', 'NO': 'NONE', 'CA': 'CANT', 'BA': 'BAD'}[text[11:13]]
            wc = [colour['TEXT' if flat else {1: 'BAD', line: kind}.get(n, 'TEXT')] for n in range(24)]
            miss += [f'{sym}: the colours {cols}, not {wc}'] * (cols != wc)
    lines = [mkrows.page(m, {sym: r})[OPROWS[sym]] for sym, r in res.items()]
    starts = [sent[k:k + len(lines)] for k in (range(len(sent)) if after else (0,))]
    if (set(sent) & set(lines)) if mute else lines not in starts:
        miss.append(f'on the console {sent[:len(lines)]}')
    return miss + [f'on the console: {f!r}' for f in re.findall(r'^serial: (?:OVERRUN|BADCLOCK|COMMAND LOW).*', out, re.M)]


RA_LINE, RA_WORD = 1, 3     # row.asm's, speak.asm's
PA_NEW, PA_END, PA_OVER, PA_NOTE, PA_CODE = 0, 1, 3, 4, 5        # store.asm's
FLASH = 0x38                # a beep's flash (signals.txt's redflash: static_signals has the file's)


def op_store(res):
    """The bank the results are kept in: the first that passes (page zero and the stack are in bank 1), or None."""
    ok = [mkrows.row(k)['results'][str(res[k])][0] < mkrows.NONE for k in OPRAM]
    return next((n for n, good in enumerate((all(ok[:3]), ok[3], ok[4])) if good), None)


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
    names = [r['name'] for r in mkrows.shown(m, 'DEAD')]
    if blind:
        miss += [f'{len(page)} pictures with no ANTIC'] * bool(page)
    else:
        tests = [p for s, p in page if s < sw[end][0] / LPS]
        looks = [(s, p) for s, p in page if s > sw[end][0] / LPS + 1.2]
        for p in tests:
            miss += [f'at the tests, line {n}: {g!r}' for n, (g, w) in enumerate(zip(p, want))
                     if g != (t['lines']['TESTING'] if n == 1 else t['lines']['GO'] if n == 22 else '' if n == 23 else w) and not (g in names and w.startswith(g))
                     and (g[11:], w[11:]) != ('OK', 'BAD: UNSTABLE')][:2]      # (the page's own find)
        miss += [f'at {s:.1f} s: {[(n, g, w) for n, (g, w) in enumerate(zip(p, want)) if g != w] or len(p)}' for s, p in looks if p != want][:3]
        miss += [f'{len(tests)} looks at the tests, {len(looks)} at the page'] * (not tests or len(looks) < 3)
    if not nogtia:
        f0 = int((sw[end][0] + first) / 2 // fl * fl)
        cols = [next((v for ln, r, v in reversed(events) if r == 0xD018 and ln < f0 + 36 + 8 * n), 0) for n in range(24)]
        kind = {'OK': 'OK', 'NO': 'NONE', 'CA': 'CANT', 'BA': 'BAD'}
        lines = {r['line'] for r in mkrows.shown(m, 'DEAD')}
        wc = [colour['TEXT' if dark else kind1 if n == 1 else kind[w[11:13]] if n in lines else 'TEXT'] for n, w in enumerate(want)]
        miss += [f'the colours {cols}, not {wc}'] * (cols != wc)
        for a, b, v in ((start, sw[end][0], colour['WORK']), (sw[end][0] + 1, stop, colour[kind1])):
            on = {v for ln, r, v in events if r == 0xD01A and a < ln < b}
            miss += [f'the border {sorted(on)}, not {v}'] * (bool(on - {v, 0} if v == colour['WORK'] else on - {v} - ({FLASH} if plays else set())))
        red = {(r, v) for ln, r, v in events if r in range(0xD012, 0xD01B) and 2 <= v >> 4 <= 5 and v & 15 and ln < stop}
        miss += [f'red, or near it: {sorted(red)[:4]}'] * (bool(red) and not bad)
    sent, lines0 = re.findall(r'^serial: (.*?) *$', out, re.M), [w for w in want[:14] if w]
    miss += [f'on the console {sent[:14]}'] * (not after and (bool(sent) if mute else sent[:len(lines0)] != lines0))
    miss += [f'on the console: {f!r}' for f in re.findall(r'^serial: (?:OVERRUN|BADCLOCK|COMMAND LOW).*', out, re.M)]
    return miss + ([f'(the round {(stop - start) / LPS:.1f} s, its tests {(sw[end][0] - start) / LPS:.1f})'] if miss else [])
OPMACH = (('', []), ('-xl', XL3), ('-pal', ['--pal']))
CHECKS.update({f'op-word-{k}{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'] + a, [op_word_len(*w)])
               for k, a, w in (('noantic', ['--noantic'], (0.85, 1.05)), ('antic', [], (1, 1))) for x, m in OPMACH})
OPM = {'800': ('400/800', ['--osrom', '@0E86D61D'] + carttest.BUS800 + NOPICK), 'xl': ('XL/XE', XL3 + NOPICK)}     # (no key but the check's)
# Each machine's rows with a test, in the page's order, all good (its OS --osrom's, XL3's).
OPGOOD = {'800': {'PIA': 'OK', **dict.fromkeys(OPRAM, 'OK'), 'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2', 'ANTIC': 'OK', 'GTIA': 'OK', 'POKEY': 'OK'},
          'xl': {'PIA': 'OK', **dict.fromkeys(OPRAM, 'OK'), 'XOS': 'K2', 'SELF': 'OK', 'ANTIC': 'OK', 'GTIA': 'OK', 'POKEY': 'OK'}}


def op_res(k, r, opt=()):
    """Machine k's rows, good but for r's, with the simulator's opt (no RAM; an XL/XE's PIA bad:
    no self-test, and bank 2 can't be told where it isn't OK)."""
    res = OPGOOD[k] | (dict.fromkeys(OPRAM, 'NORAM') if '--ram' in opt else {}) | r
    if k == 'xl' and res['PIA'] != 'OK':
        res |= {'SELF': 'CANT'} | ({'B2': 'CANT'} if res['B2'] != 'OK' else {})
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
CHECKS['op-once-pia'] = ('diag-cart-8mbit.car', OPM['xl'][1] + ['--nopiaat', '3.0'], [op_page('XL/XE', OPGOOD['xl'] | {'PIA': 'UNSTABLE', 'SELF': 'CANT'})])
# ANTIC good in its own row, not in GTIA's: from there on, or for that moment.
CHECKS.update({f'op-once-antic-{k}': ('diag-cart-8mbit.car', OPM[k][1] + ['--vcountstuck', '60', '--vcountat', t], [
    op_page(OPM[k][0], OPGOOD[k] | {'ANTIC': 'UNSTABLE', 'GTIA': 'CANT'})]) for k, t in (('800', '4.9'), ('xl', '5.03:5.3'))})
# A PIA that misreads once: no line blames it while its own is OK; a 130XE; and bank 3 the same RAM as bank 2.
CHECKS.update({f'op-pia-glitch-{x}': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--piaglitch', x], [op_page('XL/XE', OPGOOD['xl'] | r)])
               for x, r in (('0', {}), *((x, {'PIA': 'UNSTABLE', 'SELF': 'CANT'}) for x in ('1.0', '1.0:ctl')))})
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
    machine's bank 1 does, one with RAM above a hole at $2000-$3FFF doesn't."""
    miss = []
    for bad, ram, want in [({b for b in range(3) if n >> b & 1}, 0xA000, (0, 1, 0, 2, 0, 1, 0, None)[n]) for n in range(8)] + [
            (set(), 0x2000, 0), (set(), 0x4000, 0), (set(), 0, None), ({'hole'}, 0xA000, 1)]:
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
OPUNSTEADY = [(ram, 0, lo, hi, p) for ram in (0x4000, 0x8000, 0xA000) for lo, hi in
              ((0, 0x2000), (0x2000, 0x4000), (0x4000, 0x8000), (0x8000, 0xA000)) if hi <= ram for p in (.5, .1, .01)]
OPEMPTY = [(ram, noise, 0, 0, 0) for ram in (0x2000, 0x4000, 0x8000, 0xA000) for noise in (0, 8, 0x24, 0xFF)]


def op_ram_bus(case, seed):
    """RamRun's fault for a case of OPUNSTEADY or OPEMPTY."""
    ram, noise, lo, hi, p = case
    rnd = random.Random(seed)
    return lambda a, v: v ^ (rnd.randrange(256) & noise if a >= ram else 8 * (lo <= a < hi and rnd.random() < p))


def op_ram_cases(cases, screens, events, out):
    """The bank rows and RFIND over each case: the unsteady bit by its number in its own bank, a
    bank that isn't fitted NONE (bank 1's upper half: 8K), and never a bad bank for the results."""
    miss = []
    for seed, case in enumerate(cases * 2):
        ram, noise, lo, hi, p = case
        bad = lo >> 14 if p else None
        for i, b in enumerate(('B1', 'B2', 'B3')):
            want = 'NONE' if ram <= i << 14 else '8' if i == bad else '8K' if ram < 0x4000 else 'OK'
            got = RamRun(3, ram, op_ram_bus(case, seed)).run(8 + 4 * i).end[:3]
            miss += [f'{case} seed {seed} {b}: {got}, not {want}'] * (got != op_ram_end(2 + i, want))
        got = RamRun(4, ram, op_ram_bus(case, seed)).run(8).end[:2]
        want = op_ram_to(0 if bad != 0 else 1 if ram > 0x4000 else None)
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
                   ('hole', ('800', 'xl'), {'B1': 'NORAM'}, ['--hole', '2000-4000']))
               for k in ks for np in (False, True)})
# (The empty bus steady, and with one and two noisy bits.)
CHECKS.update({'op-ram-8k-bus0': op_ram('800', {'B1': '8K', 'B2': 'NONE', 'B3': 'NONE'}, '--ram', '0x2000', '--floatnoise', '0'),
               'op-ram-16k-bus1': op_ram('800', {'B2': 'NONE', 'B3': 'NONE'}, '--ram', '0x4000', '--floatnoise', '8'),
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
OPPEEK = ['--bss', '0x340', '--bssb', '0x8CE', '--peek', '0-14']     # DTRES, DTMASK; INSTAT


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
    rows = list(OPROWS)
    num = [mkrows.row(r)['results'][str(res[r])][0] if r in res else 0xFF for r in rows] + [0xFF] * 2
    want = num + [0xFF if res[r] == 'NORAM' else int(res[r]) if str(res[r]).isdigit() else 0 for r in OPRAM]
    got = [[int(x, 16) for x in m.split()] for m in re.findall(r'^BSSB? .*?: (.*)$', out, re.M)]
    miss += [f'handed over {got[0]}, not {want}'] * (got[0] != want)
    miss += [f'INSTAT ${got[1][0]:02X}, not ${ways:02X}'] * (got[1][0] != ways)
    return miss + (_ever('ram.test', 999, screens, events, out) if res['ANTIC'] == 'OK' and res['GTIA'] != 'GONE' else [])      # (GTIA out: no picture)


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
    'op-tone-stick-up-line': ('diag-cart-8mbit.car', OPM['800'][1] + OPNORAM + SFONT + ['--joy', 'S2UP:53.0:0.2'], [
        op_tone('800', op_res('800', {}, OPNORAM), 53.0, wait=5, nostore=True)])})
# Every way out, or the last one held: by itself, once the round is over (INSTAT: the held one's bit); with bank 1 bad round and round.
OPOUT, OPOUTR = ['--nopia', '--nogtia', '--nopokey'], {'PIA': 'GONE', 'GTIA': 'GONE', 'POKEY': 'GONE'}
CHECKS.update({f'op-alone-{x}': ('diag-cart-8mbit.car', OPM[k][1] + opt + OPPEEK, [op_alone(k, op_res(k, r), ways)]) for x, k, r, opt, ways in (
    ('800', '800', OPOUTR, OPOUT, 0), ('xl', 'xl', OPOUTR, OPOUT, 0),
    ('held', 'xl', {'PIA': 'GONE', 'POKEY': 'GONE'}, ['--nopia', '--nopokey', '--con', 'START:0:999'], 0x20))})
CHECKS['op-alone-b1bad'] = ('diag-cart-8mbit.car', OPM['xl'][1] + OPOUT + ['--stuck', '0000-4000:4:1'], [
    op_page('XL/XE', op_res('xl', OPOUTR | OPB1), secs=(16, 128)), op_go('xl', None, 5, None, on=False, end=123)])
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
PIA_SITES = [(r'(ROWTEST\d+\.RT_(PIA|XOS|SELF)\d+\.)?P_PIAF\d+\.', 'P_PIAF'),
             (r'ROWTEST\d+\.RT_SELF\d+\.SE_[1O]$', 'SELF'),       # (port B: the self-test in, all back)
             (r'RD_SET$', 'the start'), (r'PG_K1$', 'the page'),     # (the page's: PACTL, the PIA found good)
             (r'C_PK$', 'W1'), (r'STAGEB$', 'W2-W4'), (r'C(23|3|21)[BC]$', 'W5'), (r'C3[US]$', 'W6'),   # (the standalone's)
             (r'SB_8F$', 'sbdone'), (r'TK_(L|PA)$', 'W10')]


def static_pia_writes(table):
    """Every write to the PIA ($D300-$D303) in every dead bank and the
    standalone (dead_stems(); their listings: lst_stores) is at a site the
    PIA write table lists (PIA_SITES), and P_PIAF (probe.asm: the flow-first
    plan's Task 6) is, once, in the start (each round's probe), the PIA row's bank (its check: row.asm), an
    XL/XE's OS row's test and SELF-TEST's (port B's) and the RAM rows' test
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
             if r['sym'] in ('PIA', 'XOS', 'SELF')] + [f"dead{syms['RAMBK'] + s}" for s in range(4)]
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
                   f'{", ".join(sorted(want_pf))} (the start, the PIA row, the OS and SELF-TEST rows, the RAM rows)')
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
VCWORK = {('rommap/main.asm', 'main'): "the ROM map's main loop: SELECT and the work "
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
    """D3's FX9, the call-site rule: in every image whose own boot draws the
    machine line (build.py's PIABOOT), where build.py gives it PIACHK (all
    but NOPIA's, no room), the suite's PIA check (common/piachk.asm) comes
    just before the machine test: JSR PIACHK, then only its carry's store
    (LDA #0, ROL, STA PIABAD), then (an image with INOK: the flow-first
    plan's Task 19) JSR INSET (display.asm: INOK and the inputs held, no
    PIA write: PORTA read only with the PIA proved), then JSR DETECT, each
    JSR to its label's address; and in NOPIA's images no JSR PIACHK at
    all. The cartridge's
    bank 0 (the flow-first plan's Task 7: static_cart_pia) has its own.
    An 8K tape in parts (the three-ways plan's Task 8: build/<name>.p1, its
    start part, has its boot): there, and between the carry's store and JSR
    LINSET (the start test, in the block for low RAM) only that block's
    copy down (boot.asm's lw_cp: LDX, LDA, INX, the branches, and STA to
    LOWAT on: no PIA write, nothing read).
    Read from each image's listing (build/<name>.lst, lst_code)."""
    import build
    bad, have = [], []
    for n in build.PIABOOT:
        parts = (BUILD / f'{n}.p1.lab').exists()
        stem = f'{n}.p1' if parts else n
        lab = labels_of(BUILD / f'{stem}.lab')
        code = lst_code(BUILD / f'{stem}.lst')
        calls = [i for i, (_, m, a) in enumerate(code) if m == 'JSR' and a.upper() == 'PIACHK']
        dets = [i for i, (_, m, a) in enumerate(code) if m == 'JSR' and a.upper() == 'DETECT']
        if n == CARTBOOT:
            miss = static_cart_pia(lab, code, calls, dets)
            bad += [f'{n}: {m}' for m in miss]
            if not miss:
                have.append(n)
            continue
        if n in build.NOPIA:
            if calls:
                bad.append(f'{n}: JSR PIACHK at ${code[calls[0]][0]:04X}, but build.py has no '
                           f'room for it there (NOPIA)')
            continue
        want = [('JSR', 'PIACHK'), ('LDA', '#0'), ('ROL', ''), ('STA', 'PIABAD'),
                *([('JSR', 'INSET')] if 'INSET' in lab else []), ('JSR', 'DETECT')]
        if len(calls) != 1 or len(dets) != 1:
            bad.append(f'{n}: {len(calls)} JSR PIACHK and {len(dets)} JSR DETECT, not one each')
            continue
        if parts:                       # the copy down, then JSR LINSET, JSR DETECT
            want[4:] = [('JSR', 'LINSET'), ('JSR', 'DETECT')]
            copy = code[calls[0] + 4:dets[0] - 1]
            code[calls[0] + 4:dets[0] - 1] = []
            dets[0] -= len(copy)
            other = [(m, a) for _, m, a in copy if not (
                m in ('LDX', 'LDA', 'INX', 'DEX', 'BNE', 'BPL')
                or m == 'STA' and a.upper().startswith(('LOWAT', 'WRLOW')))]     # (WRLOW: wrlow.asm's
            #   copy down, the wait for release's time-out, ruling FW-1)
            if other:
                bad.append(f'{n}: between STA PIABAD and JSR LINSET {other}, not the copy down alone')
                continue
        got = [(m, a.upper()) for _, m, a in code[calls[0]:calls[0] + len(want)]]
        if got != want or dets[0] != calls[0] + len(want) - 1:
            bad.append(f'{n}: after JSR PIACHK {got[1:]}, not {want[1:]}')
            continue
        img = (BUILD / f'{stem}.bin').read_bytes()
        base = lab['LOAD']
        for i, name in ((calls[0], 'PIACHK'), (dets[0], 'DETECT')):
            pc = code[i][0]
            op = img[pc - base:pc - base + 3]
            if op != bytes([0x20, lab[name] & 0xFF, lab[name] >> 8]):
                bad.append(f'{n}: ${pc:04X} is {op.hex()}, not JSR {name} (${lab[name]:04X})')
        have.append(n)
    print(f"the suite's PIA check just before its machine test (FX9: JSR PIACHK, its carry to "
          f"PIABAD, INOK's JSR INSET where it is, JSR DETECT; the cartridge's bank 0: P_PIAF "
          f"before any write but PACTL's, "
          f"the set-up and the machine test on its ok way): {len(have)} images, none in the "
          f'{len(build.NOPIA)} without room: {"PASS" if not bad else "FAIL"}')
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
    BP_NO; its three ways out to BP_OK (the set-up and MACHTEST: every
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
    them, letter for letter; and the parts' crumbs (the flow-first plan's
    Task 3): none a status colour (green, yellow, red, orange, purple:
    mksignals.py's STATUS), no two parts' the same. The file as it is, no
    alternate taken (the guide and G2 are the release's)."""
    import mksignals
    try:
        sig = mksignals.read()
        lines, g2 = mksignals.g2(sig)
        (top, cid, params), pos = mksignals.positions(mksignals.read(take=mksignals.STANDALONE))
        doc = mksignals.guide(sig, GUIDE, False)
        crumbline, cr = mksignals.crumbrule(sig)
    except mksignals.Bad as e:
        print(f'the signals file: FAIL\n  {e}')
        return 1
    print(f'the signals file: G2 ({len(lines) - 1} lines: mksignals.py --g2): '
          f'{"PASS" if not g2 else "FAIL"}; every code of the 8K standalone within {mksignals.MAXPOS} '
          f'positions (the longest {top}, row {cid}): {"PASS" if not pos else "FAIL"}; the '
          f"guide's tables ({', '.join(sig['guide'])}) as the file makes them: "
          f'{"PASS" if not doc else "FAIL"}; {crumbline}')
    for m in (g2 + pos + doc + cr)[:20]:
        print(' ', m)
    return len(g2) + len(pos) + len(doc) + len(cr)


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
    pbank = syms['ROWB'] + 13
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
    --pokeyt4dead --pokeyt4until 2: IRQST bit 2 never falls before 2 s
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


def xgame():
    """build/scratch/xegs-game.rom (XGAME): the XEGS's game, the first 8K of
    its 32K chip (D50260D1)."""
    src = carttest.sysrom('D50260D1')
    if not src.exists():
        return
    SCRATCH.mkdir(exist_ok=True)
    XGAME.write_bytes(src.read_bytes()[:0x2000])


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
    xgame()
    sys.exit(1 if run(CHECKS, args, step=0.5, jobs=jobs, seeds=seeds) else 0)


if __name__ == '__main__':
    main()
