#!/usr/bin/env python3
"""The dead test in the simulator (tools/sim.py), as carttest.py checks the
rest of the cartridge.

  python tools/deadtest.py            every check
  python tools/deadtest.py b-good     only these
  python tools/deadtest.py --static   stage B's code: no stack, zero page
                                      or indirect use, no OS ROM reads; the
                                      console bank, the word banks and the
                                      show banks' spk_n with no RAM:
                                      no stack, zero page, indirect or RAM
                                      use; the show bank's probes and the
                                      speaker's bank's (SPKBK) position
                                      logic and speaker loop: no stack,
                                      zero page or RAM but ISFAULT's look,
                                      skr's and FX1's one store (R_ROMBAD
                                      bit 3, behind a RAMOK, before its
                                      first ISFAULT), and no SPKK for the
                                      charge's kinds;
                                      stage A's P_TIMER straight after its
                                      P_POKEY0; POKEY's parts (Task D2:
                                      stage A's check and the POKEY row's
                                      for every set of dead parts, the
                                      detail row, the show bank's
                                      phrases); the console bank with RAM: no
                                      stack or zero page, no RAM but stage
                                      A's rows read, one byte and the
                                      results page (Task 11); sim.py's
                                      --vcountstuck model, its
                                      --piaa0/--piaa1/--piaaat one, its
                                      POKEY (RANDOM with SKCTL 0, timer
                                      4's IRQEN latch, --nopokey, --seed,
                                      --pokeyt4dead, --turbo; timers 1
                                      and 2, IRQST's idle bits), its chips
                                      that aren't there (--nopia,
                                      --nopokey, --nogtia: each machine's
                                      empty bus), port B's pins by DDRB,
                                      its pin log and --piareset real
                                      (pb_safe on a hand-made cartridge:
                                      PB0 driven low FAILs, no pin log
                                      FAILs), --pokeyt4until, --seed's reseeding
                                      of --romflaky and --floatnoise, and
                                      its serial stream (the serial: lines,
                                      OVERRUN, BADCLOCK, COMMAND LOW); and
                                      the hand-over, in the show bank,
                                      SPKBK and the bad-PIA round's NOPIABK
                                      and SPKNPBK alone (R52): no gate (the
                                      PIA's gone with the flow-first plan's
                                      Task 8, POKEY's with Mike's ruling
                                      F14-2), JMP $BFE0 (its bank's tail),
                                      no OS ROM routine; every jump there
                                      at its start; no other JMP $BFE0; and the
                                      writes below $A000 of those four
                                      banks, each named (to stage A's
                                      results only FX1's); NOPIABK and
                                      SPKNPBK touching no PIA register; the
                                      first dead bank's writes below $A000
                                      and its TXS, each named (stage B's,
                                      sbdone's and sbns's); every PIA write
                                      in the dead banks at a site the PIA
                                      write table lists, and P_PIAF's own
                                      only its test values and its
                                      put-back (the flow-first plan's Task
                                      6); and
                                      in the
                                      suite's sources (src/system,
                                      common, tape2, cart, rommap) every
                                      loop that reads VCOUNT counts its
                                      tries (FX3), those with no room
                                      (BAREVC) and two that aren't waits
                                      named; and the signals file
                                      (src/common/signals.txt): G2 (no
                                      two messages share a rhythm but the
                                      pairs mksignals.py's lists name, and
                                      the design's tries), every dead-test
                                      code within 31 tune positions, the
                                      guide's tables as it makes them, the
                                      parts' crumbs (none a status colour,
                                      none shared: the flow-first plan's
                                      Task 3); and
                                      the tone tables as built (the
                                      suite's in every image, the show
                                      bank's, SPKBK's, the standalone's),
                                      unit for
                                      unit as build/signals.json has them
                                      (R75); and every hint row that
                                      names a way within 40 columns (the
                                      three-ways plan's Task 9:
                                      static_hintrows)
  python tools/deadtest.py --layout  every bank's tail in the 8 Mbit image
                                      (the dead banks a run from DEADBK and
                                      SPKBK), and its .car is type 75, the
                                      .bin after a header; the suite's font
                                      in bank 0 and the dead program banks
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
#   (each code's sound from src/common/signals.txt: the signals' Task 14a, G11)
B2D4 = dict(n=2, d=4)           # (bank 2, D4: the beep checks' code, row 20's n and d)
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
T_A, T_AXL = round(4 + SA16, 3), round(4 + SA16XL, 3)
# The flow-first plan's Task 17 (the suite's inputs, INOK): T_HO, a part
# out from just after GO8M's hand-over (17.35 s on the 400/800 and XL3)
# and before the suite's boot asks its chips (test 2's bank's inboot,
# entered at 18.21 s on both: measured on Task 17's build); T_SUM, T_SUMXE
# the RAM summary up (the chips' bank at 32.47 s on the 48K 400/800, 62.36
# s on the 130XE, the summary drawn ~0.15 s on; looked at a little later);
# SUITEPEEK: the cartridge suite's BSS bytes for suitebss (the plan's
# helper: INOK $D7, NOCLK $EC)
T_HO, T_SUM, T_SUMXE = 17.44, 34, 66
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


SUITE = ['--carpoke', suitestart(), '--dtres', '00' * 16]       # (no dead test before it: every row OK)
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
# WALK_NOGTIA(_XL): GTIA out (INOK 5: the keyboard and the sticks): a key
# leaves test 1's result for the menu, 2 runs test 2, a key in it, the
# stick down ends it (TDOWN: its result's look 1 s on), a key to the menu,
# 3 (NOT TESTED), a key, 7, Y, Y (test 7's two pages: the sim still draws
# with GTIA out)
WALK_NOGTIA, TDOWN = ['--kb', f'{GO8M_KEY},21:118,1E:124,21:128,21:140,1A:145,21:152,33:157,'
                      '2B:162,2B:167', '--joy', 'DOWN:133'], 133
WALK_NOGTIA_XL, TDOWN_XL = ['--kb', f'{GO8M_KEY},21:126,1E:132,21:136,21:148,1A:153,21:160,'
                            '33:165,2B:170,2B:175', '--joy', 'DOWN:141'], 141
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
                                # (main.asm's round: rounds(); SHOWBK, the show bank, after it):
                                # the build's (deadbk(), below), this with no build yet (bank 4
                                # since the bank-budget study's BB1 took the hello's bank out)
PROW = {'PIA': 26, 'POKEY': 27, 'ANTIC': 28, 'GTIA': 29}   # (each part's code, the design's
#   row: the cartridge suite's chip probes play the dead test's, the ho-* checks)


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
DB = str(DEADBK)                 # (sim.py --storewatch DB: the RAM test's bank sets the store)
SCRATCH = BUILD / 'scratch'
TRC0 = SCRATCH / 'tr-e0c0.rom'    # (trc0(): mach-tr-c0e0-settle's OS ROM)

FOUND48 = '#400/800#'        # (the title row's machine: the suite's screens)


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


def unspoken(words, t1):
    """('fn', ...): these words never started one after another by t1 s
    (read as spoken() reads them): a phrase not heard."""
    return ('fn', t1, functools.partial(_unspoken, list(words), t1))


def _unspoken(words, t1, screens, events, out):
    if _spoken(words, t1, 0, screens, events, out):
        return []
    return [f'by {t1} s: spoken: {" ".join(words)}']


def wordlog(out):
    """[(time s, word name)]: every word started in the run (the simulator's
    cartridge A: line, read as spoken() reads it)."""
    syms = ridsyms()
    word = {(v, syms[f'RIDWI_{k[5:]}']): k[5:] for k, v in syms.items() if k.startswith('RIDW_')}
    m = re.search(r'^cartridge A: (.*)$', out, re.M)
    return [(float(t), word[int(b), int(a)]) for t, b, a in
            re.findall(r'([\d.]+) s bank (\d+) A=(\d+)', m.group(1) if m else '')
            if (int(b), int(a)) in word]


OVWHOLE = 1.1   # s of check_supply that make it whole: Kokoro's is 1.17 s (18,432 samples;
                # espeak's 1.57 s took 1.5); a key would stop it in its first bytes


def firstword(name, t1, least=0.0):
    """('fn', ...): the first word started by t1 s is name (the over-voltage
    line's, check_supply: spoken before any other), and it plays least s or
    more before the cartridge leaves its word banks (not cut short)."""
    return ('fn', t1, functools.partial(_firstword, name, t1, least))


def _firstword(name, t1, least, screens, events, out):
    got = [(t, w) for t, w in wordlog(out) if t <= t1]
    if not got or got[0][1] != name:
        return [f'by {t1} s: the first word is {got[0][1] if got else "none"}, not {name}']
    syms = ridsyms()
    wbanks = range(syms['RIDWB'], syms['RIDWB'] + syms['RIDWN'])
    log = carlog(out)                   # (in order: the show bank's entry before the word
    i = next(k for k, (t, b) in enumerate(log)      # can share its printed hundredth)
             if t == got[0][0] and b == syms[f'RIDW_{name}'])
    back = next((t for t, b in log[i + 1:] if b not in wbanks), None)
    if least and (back is None or back - got[0][0] < least):
        return [f'{name} started at {got[0][0]} s and the cartridge left its word banks at '
                f'{back} s: not {least} s of it']
    return []


def nowords(t1):
    """('fn', ...): no word started by t1 s (POKEY out: nothing is spoken)."""
    return ('fn', t1, functools.partial(_nowords, t1))


def _nowords(t1, screens, events, out):
    got = [(t, w) for t, w in wordlog(out) if t <= t1]
    return [f'by {t1} s: spoken: {got}'] if got else []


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


def wordcount(name, n, t1):
    """('fn', ...): word name started n times or more by t1 s (every round's)."""
    return ('fn', t1, functools.partial(_wordcount, name, n, t1))


def _wordcount(name, n, t1, screens, events, out):
    c = sum(1 for t, w in wordlog(out) if t <= t1 and w == name)
    return [] if c >= n else [f'by {t1} s: {name} started {c} times, not {n}']


# The words on POKEY, then on the console speaker (Task PO; Mike,
# 2026-12-18: never both at once): each part of a word has a POKEY entry,
# n, and a speaker one, $80 + n (speak.asm). A word's span is the word
# banks' time, to the scan line (sim.py's $D500 events: a bank switched
# in).
LPS = carttest.LINES_PER_S


def wordspans(events, out, t1, passes=False):
    """[(word name, first scan line, last)]: each word started by t1 s, from
    the switch into its first word bank (from a bank that isn't one) to the
    switch out of the word banks (a word that goes on in the next word bank
    is one span); its name by its bank and entry (the A that switch wrote:
    the cartridge A: line's entries are the events' bank switches, one for
    one, in order; the speaker's entry, $80 on, the same word; None if the
    two lists differ). passes: [(name, 'P' POKEY's entry or 'S' the
    speaker's, first, last)]."""
    syms, words = ridsyms(), carttest.wordbanks()
    word = {(v, syms[f'RIDWI_{k[5:]}']): k[5:] for k, v in syms.items() if k.startswith('RIDW_')}
    log = carloga(out)
    sw = [(ln, v) for ln, r, v in events if r == 0xD500 and v != 0x80]
    ok = len(sw) == len(log) and all(b == v for (_, b, _), (_, v) in zip(log, sw))
    spans, at, k = [], None, -1
    for ln, r, v in events:
        if r != 0xD500:
            continue
        if v != 0x80:
            k += 1
        if v in words and at is None:
            at = (ln, v, log[k][2] if ok else None)
        elif v not in words and at is not None:
            if at[0] <= t1 * LPS:
                a = at[2]
                name = word.get((at[1], a & 0x7F)) if a is not None else None
                spans.append((name, '?' if a is None else 'PS'[a >> 7], at[0], ln) if passes
                             else (name, at[0], ln))
            at = None
    return spans


def twopass(t1, t0=0, phrases=(), n=100, pokey=True):
    """('fn', ...): from t0 to t1 s every phrase plays on POKEY, then the
    same words again on the console speaker, never both at once
    (wordspans' passes): each run of POKEY's words is followed by a run of
    the speaker's with the same names in the same order; in a POKEY word
    CONSOL bit 3 never changes, and AUDC1 is written (pokey False, POKEY
    out: never written, the word skipped by WSTART's out rule, under 30 ms);
    in a speaker's word AUDC1 is never written and CONSOL bit 3 changes n
    times or more. phrases: each of these word lists is one such phrase.
    At least one phrase."""
    return ('fn', t1, functools.partial(_twopass, t1, t0, [list(x) for x in phrases], n, pokey))


def _twopass(t1, t0, phrases, n, pokey, screens, events, out):
    sp = [s for s in wordspans(events, out, t1, True) if s[2] >= t0 * LPS]
    aud = [ln for ln, r, v in events if r == AUDC1]
    def writes(a, b):
        return sum(1 for ln in aud if a <= ln <= b)
    miss = []
    for w, ps, a, b in sp:
        at = f'{w} ({ps}) at {a / LPS:.2f} s'
        if ps == 'P' and spkchanges(events, a, b):
            miss.append(f'{at}: the speaker changed {spkchanges(events, a, b)} times on POKEY\'s pass')
        elif ps == 'P' and pokey and not writes(a, b):
            miss.append(f'{at}: no AUDC1 write on POKEY\'s pass')
        elif ps == 'P' and not pokey and (writes(a, b) or b - a > 0.03 * LPS):
            miss.append(f'{at}: POKEY out, but its word played ({writes(a, b)} AUDC1 writes, '
                        f'{(b - a) / LPS:.3f} s)')
        elif ps == 'S' and writes(a, b):
            miss.append(f'{at}: {writes(a, b)} AUDC1 writes on the speaker\'s pass')
        elif ps == 'S' and spkchanges(events, a, b) < n:
            miss.append(f'{at}: the speaker changed {spkchanges(events, a, b)} times, not {n}')
        elif ps == '?':
            miss.append(f'{at}: an entry the cartridge log didn\'t name')
    runs = []                           # [(pass, [names])]
    for w, ps, _, _ in sp:
        if runs and runs[-1][0] == ps:
            runs[-1][1].append(w)
        else:
            runs.append((ps, [w]))
    if runs and runs[-1][0] == 'P' and sp[-1][3] > (t1 - 4) * LPS:
        runs.pop()                      # (a phrase still on POKEY at t1: its speaker's to come)
    got = []
    for i, (ps, ws) in enumerate(runs):
        if ps == 'S' and (i == 0 or runs[i - 1][0] != 'P'):
            miss.append(f'on the speaker with no POKEY pass before it: {" ".join(map(str, ws))}')
        elif ps == 'P':
            nxt = runs[i + 1][1] if i + 1 < len(runs) else None
            if nxt != ws:
                miss.append(f'on POKEY: {" ".join(map(str, ws))}; then on the speaker: '
                            f'{" ".join(map(str, nxt)) if nxt else "nothing"}')
            got.append(ws)
    miss += [f'never one phrase on POKEY then the speaker: {" ".join(x)} (heard: '
             f'{"; ".join(" ".join(map(str, g)) for g in got[:6])})' for x in phrases if x not in got]
    if not sp:
        miss.append(f'{t0}-{t1} s: no word spoken')
    return miss[:6]


def spkchanges(events, l0, l1):
    """The console speaker's changes (CONSOL bit 3) from scan line l0 to l1."""
    bit, n = None, 0
    for ln, r, v in events:
        if r == 0xD01F:
            if l0 <= ln <= l1 and bit is not None and v & 8 != bit:
                n += 1
            bit = v & 8
    return n


def spk_ramps_quiet(secs, t1):
    """('fn', ...): no click on the console speaker as a word starts or
    ends: in every word on the speaker's pass started by t1 s (wordspans'
    passes), CONSOL bit 3 does not change in its first secs (its ramp up
    from level 0, mkwords.py's, the speaker at rest) nor in its last secs
    (its ramp down and its padding), and changes in between (not quiet for
    want of a voice); at least one word."""
    return ('fn', t1, functools.partial(_spk_ramps_quiet, secs, t1))


def _spk_ramps_quiet(secs, t1, screens, events, out):
    sp = [s for s in wordspans(events, out, t1, True) if s[1] == 'S']
    miss, k = [], round(secs * LPS)
    if not sp:
        return [f'by {t1} s: no word spoken on the speaker']
    for w, _, l0, l1 in sp:
        if not spkchanges(events, l0, l1):
            miss.append(f'{w} at {l0 / LPS:.2f} s: the speaker never changed in it')
        elif spkchanges(events, l0, l0 + k) or spkchanges(events, l1 - k, l1):
            miss.append(f'{w} at {l0 / LPS:.2f} s: the speaker changed in its first or last '
                        f'{secs * 1000:.0f} ms')
    return miss[:4]


def wordlen(name):
    """Word name's scan lines: its file's samples (levels())."""
    return len(levels(name)[0])


def word_whole(t):
    """('fn', ...): the word playing at t s plays whole: its span
    (wordspans()) as long as its file's samples, one a scan line, within 4
    lines (on POKEY's pass WSTART's out rule comes first: 3 scan lines,
    measured; Task PO)."""
    return ('fn', t + 2, functools.partial(_word_whole, t, True))


def word_cut(t):
    """('fn', ...): the word playing at t s is cut short: its span ends
    within 50 ms of t (a key without SHIFT: C7's read; then its level down
    a step every WRAMP scan lines, 10 x 15 at most: 10 ms), well short of
    its file's samples."""
    return ('fn', t + 2, functools.partial(_word_whole, t, False))


def _word_whole(t, whole, screens, events, out):
    sp = [s for s in wordspans(events, out, t + 2) if s[1] <= t * LPS <= s[2]]
    if not sp:
        return [f'{t} s: no word playing']
    w, a, b = sp[0]
    n = wordlen(w) if w else None
    if whole:
        return [] if n is not None and abs(b - a - n) <= 4 else [
            f'{w} at {a / LPS:.2f} s: {b - a} scan lines, not its {n}']
    return [] if b <= (t + 0.05) * LPS and (n is None or b - a < n - 2) else [
        f'{w} at {a / LPS:.2f} s: over at {b / LPS:.3f} s ({b - a} lines of {n}): not cut by '
        f'{t + 0.05:.2f} s']


def spk_only_words(t0, t1):
    """('fn', ...): from t0 to t1 s the console speaker (CONSOL bit 3) is
    set only by the words (inside a word bank's span: carttest.spkevents
    leaves those out): a good POKEY never takes the speaker for its round."""
    return ('fn', t1, functools.partial(_spk_only_words, t0, t1))


def _spk_only_words(t0, t1, screens, events, out):
    hit = [ln for ln, r, v in carttest.spkevents(events)
           if r == 0xD01F and v & 8 and t0 * LPS <= ln < t1 * LPS]
    return [f'{t0}-{t1} s: CONSOL bit 3 set outside the words at {hit[0] / LPS:.2f} s '
            f'({len(hit)} times)'] if hit else []


AUDC1 = 0xD201
EDGE = 1                # a word's level next to a voice that is off: 0 or this


def quiet(t0, t1):
    """('fn', ...): no click from t0 to t1 s. The words are AUDC1 in
    volume-only mode ($10 + the level; the simulator logs a write that
    changes the register). Each run of such writes (a phrase's words, up
    to the next write that is not volume-only: the voice off, a tone)
    starts and ends at level 0 ($10), the level of a voice that is off; so
    does the step from and to a write that is not (the run's first and
    last level at most EDGE); and no level is written above EDGE next to
    another run's end. A word cut by a key ends the same way."""
    return ('fn', t1, functools.partial(_quiet, t0, t1))


def _quiet(t0, t1, screens, events, out):
    ev = [(ln, v) for ln, r, v in events
          if r == AUDC1 and t0 * carttest.LINES_PER_S <= ln < t1 * carttest.LINES_PER_S]
    miss, runs, run = [], 0, []
    for ln, v in ev + [(None, 0)]:
        if v & 0xF0 == 0x10:
            run.append((ln, v & 15))
            continue
        if run:
            runs += 1
            (l0, a), (l1, b) = run[0], run[-1]
            if a > EDGE:
                miss.append(f'{l0 / carttest.LINES_PER_S:.2f} s: the words start at level {a}, '
                            f'a step from a voice that is off')
            if b > EDGE and ln is not None:
                miss.append(f'{l1 / carttest.LINES_PER_S:.2f} s: the words end at level {b}, '
                            f'a step to AUDC1 = ${v:02X}')
            run = []
    if not runs:
        miss.append(f'{t0}-{t1} s: no word (no volume-only AUDC1 write)')
    return miss[:6]


def shown(lo, hi, span, t1=18, end=0):
    """('fn', ...): a pass's results are on the screen lo to hi s in all
    before the bank end (0: the suite starts; DEADBK: the next round, the
    8 Mbit's dead test since the flow-first plan's Task 2): from the show
    bank's first switch in to the switch to bank end after it (the
    simulator's cartridge: line), the time
    with the playfield on (DMACTL, $D400, bits 0-1; the words play with it
    off, which doesn't count); and that whole time, the dark part too, is
    span s, 0.02 s more or less."""
    return ('fn', t1, functools.partial(_shown, lo, hi, span, end))


def _shown(lo, hi, span, end, screens, events, out):
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    log = [(float(t), b) for t, b in re.findall(r'([\d.]+) s (bank \d+|off)', m.group(1) if m else '')]
    t6 = next((t for t, b in log if b == f'bank {SHOWBK}'), None)
    t0 = next((t for t, b in log if t6 is not None and t >= t6 and b == f'bank {end}'), None)
    if t0 is None:
        return [f'no switch from the show bank to bank {end}']
    ev = sorted((ln / carttest.LINES_PER_S, v) for ln, r, v in events if r == 0xD400)
    on, last, total = False, t6, 0.0
    for t, v in ev + [(t0, 0)]:
        t = min(max(t, t6), t0)
        if on:
            total += t - last
        on, last = bool(v & 3), t
    return [] if lo <= total <= hi and abs(t0 - t6 - span) <= 0.02 else [
        f'the results on the screen {total:.2f} s of {t0 - t6:.2f} s (the show bank from '
        f'{t6} s, bank {end} at {t0} s), not {lo}-{hi} s of {span} s']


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
    Task 18, after SPKBK2), from the build: the -d:SYSCBK of bank 1's
    assembly, as kbbank(); None with no build yet."""
    path = BUILD / 'cart8m-sysa.lab'
    if not path.exists():
        return None
    m = re.search(r' -d:SYSCBK=(\d+)', head_of(path, 4096))
    return int(m[1]) if m else None


def spkbank():
    """The dead test's speaker bank's number (SPKBK, build/ridbanks.asm:
    build.py's build_car, the bank after test 2's), from the build; None
    with no build yet."""
    if not (BUILD / 'ridbanks.asm').exists():
        return None
    return ridsyms().get('SPKBK')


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


def conbank():
    """The console bank's number (CONBK, build/ridbanks.asm: the last
    before the plain banks, which test 1's self-check counts too since
    BB2), from the build;
    None with no build yet."""
    if not (BUILD / 'ridbanks.asm').exists():
        return None
    return ridsyms().get('CONBK')


# the lowest S test 1 may leave while its readers are in page 1 (from the menu; $0100-$018F; the build stops them at
# $01C0)
S_LOW = 0xF0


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


# The serial console (console.asm): sim.py's serial: lines. A flag there
# (two bytes too close or the port's clock touched under a byte's time
# after one; the port not at 9600; COMMAND low) fails every console check.
NOFLAGS = [('out', '!serial: OVERRUN'), ('out', '!serial: BADCLOCK'),
           ('out', '!serial: COMMAND LOW'), ('out', '!serial (cut)')]
FLAGS3 = NOFLAGS[:3]    # (a run that may end inside a line: a cut-off line is no fault)
# the round's first line: the version is build.py's (as the title row's:
# carttest.VER, v0.16.N)
TITLE = 'DEAD TEST V' + carttest.VER


def console_count(text, n, t1):
    """('fn', ...): the console's line text (a whole serial: line) is in
    the simulator's output n times or more in a run to t1 s."""
    return ('fn', t1, functools.partial(_console_count, text, n, t1))


def _console_count(text, n, t1, screens, events, out):
    c = len(re.findall(rf'^serial: {re.escape(text)}$', out, re.M))
    return [] if c >= n else [f'by {t1} s: {text!r} on the console {c} times, {n} wanted']


def console_round(ram, verdict, at, t1, rounds=1, live=False):
    """('fn', ...): with RAM, the console's lines in a run to t1 s start
    with rounds rounds of: the title, the RAM line ram, rows 9-15 of the
    screen at at s (stage A's lines, row 15 its detail row since Task D2,
    each one that isn't blank, without
    trailing blanks and inverse video: the simulator's screen shows an
    inverse letter in lower case and an inverse blank as #), and the
    verdict. live: a pass, whose lines go out at the round's start, before
    the show's first frame fills in the live input row (framemac.asm's
    LIVE, which since the flow-first plan's Task 2 runs on a pass too: it
    loops until a press): that row as stage A leaves it, LIVE0, in the
    screen's row's place."""
    return ('fn', t1, functools.partial(_console_round, ram, verdict, at, t1, rounds, live))


LIVE0 = 'INPUT  KEY $--  CONSOL -  STICKS $--'   # stage A's live input row, unfilled


def _console_round(ram, verdict, at, t1, rounds, live, screens, events, out):
    sc = screens.get(at, '')
    rows = [m.group(1).upper().replace('#', ' ').rstrip()
            for r in range(9, 16) for m in [re.search(rf'^{r:2d}\|(.*)$', sc, re.M)] if m]
    rows = [r for r in rows if r]
    if live:
        rows = [LIVE0 if r.startswith('INPUT ') else r for r in rows]
    if len(rows) < 3:
        return [f'the screen at {at} s: {len(rows)} lines in rows 9-15, 3 or more wanted']
    return _console_is([TITLE, ram, *rows, verdict] * rounds, t1, screens, events, out)


def console_width(n, t1, least=9, wide=0):
    """('fn', ...): no console line in a run to t1 s is longer than n
    characters (sim.py's serial: lines), there are least of them or more,
    and wide or more of them are exactly n long (a row sent to its last
    column)."""
    return ('fn', t1, functools.partial(_console_width, n, t1, least, wide))


def _console_width(n, t1, least, wide, screens, events, out):
    got = re.findall(r'^serial: (.*)$', out, re.M)
    miss = [f'a console line of {len(g)} characters, {n} at most wanted: {g[:60]!r}...'
            for g in got if len(g) > n][:3]
    if len(got) < least:
        miss.append(f'by {t1} s: {len(got)} console lines, {least} wanted')
    full = sum(len(g) == n for g in got)
    if full < wide:
        miss.append(f'by {t1} s: {full} console lines {n} characters long, {wide} wanted')
    return miss


def console_first(t0, t1):
    """('fn', ...): the console's first line in a run to t1 s starts at t0
    s or later (sim.py's serial port: line gives each line's time), and
    there is one."""
    return ('fn', t1, functools.partial(_console_first, t0, t1))


def _console_first(t0, t1, screens, events, out):
    m = re.search(r'^serial port: .* lines at ([\d.]+)', out, re.M)
    if not m:
        return [f'by {t1} s: nothing on the console']
    return [] if float(m.group(1)) >= t0 else \
        [f"the console's first line at {m.group(1)} s, not at {t0} s or later"]


def dark_with_words(t0, t1, least=2):
    """('fn', ...): every spell with the playfield off (DMACTL, $D400, bits
    0-1 both 0) that starts from t0 to t1 s has a word in it (a switch to a
    word bank, the simulator's cartridge: line): the screen goes dark for
    the words and for nothing else; and there are least such spells or
    more. A round's own tests are left out (from a switch to DEADBK, the
    round's start, to the show bank's next switch in: the RAM test, stage
    A's own screen, the console bank; the flow-first plan's Task 2: every
    round runs them, where only the first did before, which t0 left out).
    The cartridge: line's times are rounded to 0.01 s, so a round's start
    is taken from 5 ms before its printed time (the round's own DMACTL 0
    at 18.6877 s printed as a switch at 18.69 s, the flow-first plan's
    Task 6's timing)."""
    return ('fn', t1, functools.partial(_dark_with_words, t0, t1, least))


def _dark_with_words(t0, t1, least, screens, events, out):
    syms = ridsyms()
    wbanks = range(syms['RIDWB'], syms['RIDWB'] + syms['RIDWN'])
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    log = [(float(t), int(b)) for t, b in
           re.findall(r'([\d.]+) s bank (\d+)', m.group(1) if m else '')]
    words = [t for t, b in log if b in wbanks]
    tests = [(t, next((u for u, c in log if u >= t and c == SHOWBK), t1 + 1))
             for t, b in log if b == DEADBK]
    ev = sorted((ln / carttest.LINES_PER_S, v) for ln, r, v in events if r == 0xD400)
    spells, start = [], None
    for t, v in ev + [(t1 + 1, 3)]:
        if not v & 3 and start is None:
            start = t
        elif v & 3 and start is not None:
            spells.append((start, t))
            start = None
    mine = [(a, b) for a, b in spells if t0 <= a <= t1
            and not any(r0 - 0.005 <= a <= r1 for r0, r1 in tests)]
    miss = [f'the screen off {a:.2f}-{b:.2f} s ({b - a:.2f} s) with no word in it'
            for a, b in mine if not any(a - 0.01 <= w <= b + 0.01 for w in words)]
    if len(mine) < least:
        miss.append(f'{t0}-{t1} s: {len(mine)} spells with the screen off, {least} wanted')
    return miss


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


def exact(text, t1):
    """('fn', ...): some screen up to t1 s has a row that is text and
    nothing after it (sim.py's ' 9|...' rows, trailing blanks cut): e.g. an
    OS row with no CRC after its name."""
    return ever(r'^ ?\d+\|' + re.escape(text) + '$', t1)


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


def toggles(t0, t1, n):
    """('fn', ...): GTIA's speaker line (CONSOL bit 3, $D01F; the
    simulator logs a write that changes CONSOL) changes n times or more
    from t0 to t1 s: beeps on the speaker."""
    return ('fn', t1, functools.partial(_toggles, t0, t1, n))


def _toggles(t0, t1, n, screens, events, out):
    bit, c = 0, 0
    for ln, r, v in events:
        if r == CONSOL and v & 8 != bit:
            bit = v & 8
            c += t0 * carttest.LINES_PER_S <= ln < t1 * carttest.LINES_PER_S
    return [] if c >= n else [f'{t0}-{t1} s: the speaker (CONSOL bit 3) changed {c} times, '
                              f'not {n} or more']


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


def spkbeep(t0, t1, hz, secs):
    """('fn', ...): one of the speaker's beeps that start from t0 to t1 s
    (sim.py's speaker()) is at hz, within 3%, and it is secs long, within 2
    frames (beeps() counts by pitch alone, within 6%)."""
    return ('fn', t1, functools.partial(_spkbeep, t0, t1, hz, secs))


def _spkbeep(t0, t1, hz, secs, screens, events, out):
    import sim
    got = [(f, n / 1000) for t, n, f in sim.speaker(carttest.spkevents(events))
           if t0 * 1000 <= t < t1 * 1000 and abs(f / hz - 1) <= 0.03]
    if len(got) == 1 and abs(got[0][1] - secs) <= 2 * carttest.FRAME_S:
        return []
    return [f"{t0}-{t1} s: the speaker's beeps at {hz} Hz: "
            + (', '.join(f'{f:.0f} Hz {n:.2f} s' for f, n in got) or 'none') + f', not one of {secs:.2f} s']


def round1(code, prog='dead', **params):
    """The end of a window, from the run's start, that takes in a dead-test
    code's first round and nothing of its second (signals.txt's row code:
    its length, sig_span, so a --signals v16 build's shorter codes fit
    too): the code starts by 3 s (doom from 2.07-2.24 s on a 400/800,
    3.0 s on the XL/XE, measured), and its second round no sooner than 3.2
    s after its closer ends (the closer's quiet and its three pauses; the
    words with POKEY good), so 3 s past its length takes in the closer and
    stops short of the second round's doom. Since the flow-first plan's
    Task 16 stage A's 16 reads a chip put a RAM-good round's code up to
    SA16XL later (doom from 4.69-4.86 s and 6.2 s), and the second round's
    as much later again: SA16XL more."""
    return round(3 + SA16XL + sig_span(code, prog, **params), 2)


def nocharge(t0, t1):
    """('fn', ...): the speaker never plays the charge from t0 to t1 s: no
    four beeps running (sim.py's speaker()) at its four pitches in order
    (row 3's notes in signals.txt: 390, 524, 666 and 780 Hz, short, short,
    short, long), each within 6% (G10: a fault never plays the charge;
    FX1). Not "780 Hz never": a chip's marker blips at the charge's last
    pitch (the signals' Task 15)."""
    return ('fn', t1, functools.partial(_nocharge, t0, t1, tuple(n[0] for n in sig_notes(3))))


def _nocharge(t0, t1, charge, screens, events, out):
    import sim
    got = [(t, f) for t, n, f in sim.speaker(carttest.spkevents(events)) if t0 * 1000 <= t < t1 * 1000]
    for i in range(len(got) - len(charge) + 1):
        if all(abs(got[i + k][1] / hz - 1) <= 0.06 for k, hz in enumerate(charge)):
            return [f'{got[i][0] / 1000:.2f} s: the speaker played the charge '
                    f'({", ".join(f"{f:.0f}" for _, f in got[i:i + len(charge)])} Hz)']
    return []


def handed(t0, t1):
    """('fn', ...): the dead test hands over to the suite (sim.py's
    hand-over line) from t0 to t1 s, and not before."""
    return ('fn', t1, functools.partial(_handed, t0, t1))


def _handed(t0, t1, screens, events, out):
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    if m and t0 <= float(m.group(1)) <= t1:
        return []
    return [f'the hand-over {"at " + m.group(1) + " s" if m else "never"}, not {t0}-{t1} s']


def plays_then_on(n):
    """A 'fn' check's function: the dead test goes on by itself after the
    n-th play of its code and before an (n + 1)-th (the flow-first plan's
    Task 15, F1 and F6): sim.py's hand-over line is there, and n of voice
    1's doom.3 notes (AUDF1 172: doom's third note, one a play of a code on
    POKEY's voice) start before it. (The suite's own codes play doom too,
    after the hand-over: not counted.)"""
    return functools.partial(_plays_then_on, n)


def _plays_then_on(n, screens, events, out):
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    dooms = [round(ln / carttest.LINES_PER_S, 2) for ln, f in voice1(events) if f == 172]
    if not m:
        return [f'no hand-over ({len(dooms)} plays of the code, their doom.3 at {dooms[:6]} s)']
    c = sum(1 for t in dooms if t < float(m[1]))
    return [] if c == n else [f'the hand-over at {m[1]} s after {c} plays of the code '
                              f'(doom.3 at {dooms[:6]} s), not {n}']


def enters(t, dt, sym):
    """A 'fn' check's function: the cartridge enters the bank named sym (a
    build/ridbanks.asm symbol: build.py's bank numbers, never written into a
    check by hand) within dt s after t s (sim.py's cartridge: line, a bank
    switched in from t to t + dt)."""
    return functools.partial(_enters, t, dt, sym)


def _enters(t, dt, sym, screens, events, out):
    bank = ridsyms().get(sym)
    if bank is None:
        return [f'no {sym} in build/ridbanks.asm']
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    log = [(float(s), b) for s, b in re.findall(r'([\d.]+) s (bank \d+|off)', m.group(1) if m else '')]
    if any(t <= s <= t + dt and b == f'bank {bank}' for s, b in log):
        return []
    first = next((s for s, b in log if b == f'bank {bank}'), None)
    return [f'{sym} (bank {bank}) not entered {t}-{t + dt} s'
            + (f' (first at {first} s)' if first is not None else ' (never)')]


def stay(sym, lo, hi, t1):
    """('fn', t1, ...): the cartridge's first stay in the bank named sym (a
    build/ridbanks.asm symbol), from its first entry to the next bank
    switched in that isn't it (sim.py's cartridge: line), lasts lo to hi s
    (task MR: NOPIABK's results held ~6 s, ruling MR-3)."""
    return ('fn', t1, functools.partial(_stay, sym, lo, hi))


def _stay(sym, lo, hi, screens, events, out):
    bank = ridsyms().get(sym)
    if bank is None:
        return [f'no {sym} in build/ridbanks.asm']
    log = carlog(out)
    i = next((k for k, (_, b) in enumerate(log) if b == bank), None)
    if i is None:
        return [f'{sym} (bank {bank}) never entered']
    j = next((k for k in range(i + 1, len(log)) if log[k][1] != bank), None)
    if j is None:
        return [f'{sym} (bank {bank}) entered at {log[i][0]} s, never left']
    d = round(log[j][0] - log[i][0], 2)
    return [] if lo <= d <= hi else [f'{sym} (bank {bank}) from {log[i][0]} s to '
                                     f'{log[j][0]} s: {d} s, not {lo}-{hi} s']


def norounds(t1):
    """A 'fn' check's function: no round after the first by t1 s (the
    cartridge enters DEADBK once, the cold start: rounds()'s log)."""
    return functools.partial(_norounds, t1)


def _norounds(t1, screens, events, out):
    at = [t for t, b in carlog(out) if b == DEADBK and t <= t1]
    return [] if len(at) <= 1 else [f'by {t1} s: DEADBK (bank {DEADBK}) entered at {at}: a round again']


def again(sym, n, t1):
    """('fn', t1, ...): the next round's door (the flow-first plan's Task
    15: sim.py's cartridge: line, DEADBK entered and then SPKBK2, its
    s2_dr) answers with the code again in the bank named sym (a
    build/ridbanks.asm symbol: the bank entered next) n times by t1 s, and
    with no other bank but DEADBK (the round) or sym. A bad-PIA round's
    code again is NOPIABK's from its start, never the console bank's
    routing (I-N1: a PIA that passed the probe there would be read as the
    store)."""
    return ('fn', t1, functools.partial(_again, sym, n, t1))


def _again(sym, n, t1, screens, events, out):
    syms = ridsyms()
    bank, s2 = syms.get(sym), syms.get('SPKBK2')
    log = [(t, b) for t, b in carlog(out) if t <= t1]
    ans = [(log[k + 2][0], log[k + 2][1]) for k in range(len(log) - 2)
           if log[k][1] == DEADBK and log[k + 1][1] == s2]
    got = [t for t, b in ans if b == bank]
    other = [(t, b) for t, b in ans if b not in (bank, DEADBK)]
    miss = []
    if len(got) != n:
        miss.append(f"by {t1} s the door's answers {ans}: {sym} (bank {bank}) {len(got)} times, not {n}")
    if other:
        miss.append(f"the door answered with another bank: {other[:4]}")
    return miss


def nodoor(t1):
    """('fn', t1, ...): the next round's door (DEADBK, then SPKBK2: only its
    phase's door goes there) never asked by t1 s: with bank 1 not proved
    (S not 0) the round, nothing counted or gone on from (RAMOK's rule,
    R31; Task 15's review M3: a door with its RAMOK out ping-pongs and
    never hands over, which no-hand-over checks can't tell)."""
    return ('fn', t1, functools.partial(_nodoor, t1))


def _nodoor(t1, screens, events, out):
    s2, log = ridsyms().get('SPKBK2'), [(t, b) for t, b in carlog(out) if t <= t1]
    at = [log[k][0] for k in range(len(log) - 1) if log[k][1] == DEADBK and log[k + 1][1] == s2]
    return [f'the door asked at {at[:6]} s (DEADBK, then SPKBK2, bank {s2})'] if at else []


def glitched(text, sym, site, t0, t1):
    """('fn', ...): sim.py's pia glitch: line (--piaglitch's one misread)
    says text, from t0 to t1 s, in the bank named sym (a build/ridbanks.asm
    symbol) and in step 1 of the P_PIAF that starts at that bank's label
    site (its first 32 bytes: pf_r's and pf_d's reads): the misread fell
    where the check means it to (the flow-first plan's Task P1; Task 9's
    re-review 3, Out-of-Scope 1: a misread that moved to another probe
    would leave a check passing that no longer covers its case)."""
    return ('fn', t1, functools.partial(_glitched, text, sym, site, t0, t1))


def _glitched(text, sym, site, t0, t1, screens, events, out):
    m = re.search(r'^pia glitch: (.*?) at ([\d.]+) s \(bank (\d+|-), \$([0-9A-F]{4})\)', out, re.M)
    if not m:
        return ['no pia glitch: line (the misread never taken)']
    bank = ridsyms().get(sym)
    at = labels_of(BUILD / f'dead{bank}.lab').get(site) if bank is not None else None
    pc = int(m[4], 16) - 1          # (sim.py names the PC past the opcode)
    where = f'{m[1]!r} at {m[2]} s, bank {m[3]}, ${pc:04X}'
    if (text in m[1] and t0 <= float(m[2]) <= t1 and m[3] == str(bank) and at is not None
            and 0 <= pc - at < 32):
        return []
    return [f'the misread {where}: not {text!r} {t0}-{t1} s in {sym} (bank {bank})\'s '
            f'{site}' + (f' (${at:04X})' if at is not None else ' (no such label)')]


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




def roundsin(t0, t1, n):
    """('fn', ...): from t0 to t1 s the cartridge enters DEADBK (the round's
    start: rounds()'s log) n times, no more and no fewer."""
    return ('fn', t1, functools.partial(_roundsin, t0, t1, n))


def _roundsin(t0, t1, n, screens, events, out):
    at = [t for t, b in carlog(out) if b == DEADBK and t0 <= t <= t1]
    return [] if len(at) == n else [
        f'from {t0} to {t1} s: DEADBK (bank {DEADBK}) entered {len(at)} times ({at}), not {n}']


def carlog(out):
    """sim.py's cartridge: line as [(s, bank)] (a bank switched in)."""
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    return [(float(t), int(b)) for t, b in
            re.findall(r'([\d.]+) s bank (\d+)', m.group(1) if m else '')]


def carloga(out):
    """sim.py's cartridge A: line as [(s, bank, A)] (each bank a write
    switched in, A the byte written: XBANK's A, the next bank's reason to
    be entered, RA_*)."""
    m = re.search(r'^cartridge A: (.*)$', out, re.M)
    return [(float(t), int(b), int(a)) for t, b, a in
            re.findall(r'([\d.]+) s bank (\d+) A=(\d+)', m.group(1) if m else '')]


def pwsync_banks():
    """Every bank with P_WSYNC (probe.asm's voice probe with POKEY out: the
    flow-first plan's Task 12): [(bank, its 8K at $A000, its labels, the
    macro's first label)]: SPKBK2's first of two, s2_1y (spkbank2.asm; the other, s2_v's, is the
    same macro)."""
    got = []
    for n in sorted(int(f.stem[4:]) for f in BUILD.glob('dead*.lab') if f.stem[4:].isdigit()):
        lab = {}
        for ln in lines_of(BUILD / f'dead{n}.lab'):
            q = ln.split()
            if len(q) == 3:
                lab[q[2].upper()] = int(q[1], 16)
        go = 'S2_1Y' if 'S2_1Y' in lab else None
        if 'P_WSYNC0.PW_OK' in lab and go and (BUILD / f'dead{n}.bin').exists():
            got.append((n, (BUILD / f'dead{n}.bin').read_bytes(), lab, go))
    return got


def pwsync_run(code, lab, go, turbo, start, pal=False, **chip):
    """P_WSYNC alone, its bank's bytes as RAM at $A000, from label go on
    sim.py's --realline model with --turbo turbo, from CPU cycle start
    (chip: sim.Atari's noantic, vstuck, emptyread): 'ok' (it leaves the
    macro through its end, P_WSYNC0.PW_OK), 'fail' (anywhere else: its
    fail label's jump) or 'hang'. Judged by where it goes, not by a label
    it passes: a fail way that jumps on to the end is a pass (the fix
    round's mutant A)."""
    import sim
    from py65.devices.mpu6502 import MPU
    hw = sim.Atari(0xC000, None, False, False, pal, [])
    hw.mpu = MPU(memory=hw)
    hw.skctl = 3
    hw.realline, hw.turbo = True, turbo
    for k, v in chip.items():
        setattr(hw, k, v)
    hw.ram[0xA000:0xA000 + len(code)] = code
    hw.mpu.pc, hw.mpu.processorCycles = lab[go], start
    ok = lab['P_WSYNC0.PW_OK']
    for _ in range(20_000):
        if not lab[go] <= hw.mpu.pc < ok:
            return 'ok' if hw.mpu.pc == ok else 'fail'
        hw.mpu.step()
    return 'hang'


def pwsync_turbo(screens, events, out):
    """P_WSYNC alone (pwsync_run) in every bank that has it, at 1x, 2x and
    4x (R19; 8x and up: the dead test wants the turbo off, R11), NTSC and
    PAL: a good ANTIC passes from every start: each line of the frame's
    last 44 and its first 4 (the probe's 38 lines cross the frame's end
    from each of its tries), at ANTIC cycles 0, 30, 60, 90 and every one
    from 100 to 113 (a line sync written from cycle 104 waits for the next
    line's), at every CPU cycle within one. And it fails with no ANTIC (the
    bus read: the address's high byte $D4, an XL's $FF, noise) and with
    VCOUNT stuck at 0, from a start mid-frame. (The review of Task 12, I1:
    at 4x the first two line syncs were one now and then, two reads on one
    line, and the frame's end arm read past VCOUNT's step at 111: a good
    ANTIC failed.)"""
    got = pwsync_banks()
    if not got:
        return ['no bank with P_WSYNC (P_WSYNC0.PW_OK and s2_1y in build/dead<n>.lab)']
    miss = []
    for n, code, lab, go in got:
        for pal in (False, True):
            lines = 312 if pal else 262
            for turbo in (1, 2, 4):
                starts = [(ln, c, k) for ln in [*range(lines - 44, lines), *range(4)]
                          for c in (0, 30, 60, 90, *range(100, 114)) for k in range(turbo)]
                fails = [(ln, c, k, r) for ln, c, k in starts
                         if (r := pwsync_run(code, lab, go, turbo,
                                             (ln * 114 + c) * turbo + k, pal)) != 'ok']
                if fails:
                    miss.append(f'bank {n}, {turbo}x {"PAL" if pal else "NTSC"}: P_WSYNC failed '
                                f'from {len(fails)} of {len(starts)} starts (line, ANTIC cycle, '
                                f'CPU cycle): {fails[:3]}')
        for why, chip in (('no ANTIC, $D4', {'noantic': True}),
                          ('no ANTIC, $FF', {'noantic': True, 'emptyread': 'ff'}),
                          ('no ANTIC, noise', {'noantic': True, 'emptyread': 'noise'}),
                          ('VCOUNT stuck at 0', {'vstuck': 0})):
            r = pwsync_run(code, lab, go, 1, 100 * 114 + 50, **chip)
            if r != 'fail':
                miss.append(f'bank {n}, {why}: P_WSYNC {r}, not fail')
    return miss


# POKEY out's cycle (the POKEY-out plan's Task P2; ruling F14): row 22's
# notice on every screen of a POKEY-out round, and each machine's turns as
# measured on the built image (sim.py's cartridge: line, turns(): the time
# each turn's display bank is first entered in the first round, and the
# round's length, DEADBK to DEADBK; 2026-12-12, v0.16.2's build; on a bus
# that fails P_POKEY0 measured again after fix round 1, whose turns ask
# it before P_FRAME and so skip that probe's frame: 0.03 s a turn sooner).
# A turn is 4.66 to 4.82 s (its line 1.54 s, the hold 3.07 s, the bank changes and
# the probes between).
POKEYOUT = 'POKEY OUT: NO KEYS, IT LOOPS BY ITSELF'
# The results page (the flow-first plan's Task 11, call C16): T_PG, T_PGXL
# 1 s into the speaker's first round with --nopokey (SPKBK entered 2.07 s on
# a 400/800, 2.96 s on XL3: sim.py's cartridge: line, Task 11's BASE
# build), on the checks' 0.5 s looks; stage A's chips row with POKEY out
T_PG = round(3.5 + SA16, 3)        # (+ SA16: the flow-first plan's Task 16's stage A)
T_PGXL = round(4.5 + SA16XL, 3)
# Inside the first ROM turn's first word with no RAM (the flow-first plan's
# Task 12: wd-start-noskip, wd-key-stops), on POKEY: OD8's d, 12.90-13.29 s,
# on a 400/800; XC0's c, 13.60-14.03 s, on XL3 (measured: wordspans(); Task
# PO: after "bank one no ram" on the speaker, 1.47 s; v0.16.27 11.43 s and
# 12.13 s)
T_WORD = 12.92
T_WORDXL = 13.62
# The flow-first plan's Task 13 (each input read only after its chip
# answers): T_R2, T_R2XL NOPIABK's entry in round 2 with --stuck 2:5:0 and
# A1 at 1 from 6 s (in-a1-late: the first round a bad-PIA round from 6 s,
# its turns, the PIA's code last; round 2 from 53.79 s, NOPIABK 54.81 s on
# a 400/800; 59.05 s, 60.07 s on XL3: Task 13's build; the plan's T_R2, the
# round's start with the PIA good, 17.70 s and 18.45 s, came before ruling
# I-N1 made the rest of the round NOPIABK's); T_LONG inside the first round's long beeps with GTIA out and
# the RAM good (GTIA's code: doom, the marker, seven long), where no doom is
# due (measured on Task 13's build); T_BANK, T_BANKXL inside the first word
# of the first round's fault phrase with --stuck 2:5:0 ("bank", 13.48-13.94
# s on a 400/800, 14.22-14.68 s on XL3: BASE's cartridge: line)
T_R2 = 54.81
T_R2XL = 63.84          # (Task 9b, measured: Task PO's passes, the three-ways looks; 60.07)
T_LONG = 7.0           # (GTIA's seven long beeps 5.79-11.11 s, the second 6.61-7.21 s: Task 13's build)
T_BANK = 13.6
T_BANKXL = 14.3
# Rows 22 and 23 since the three-ways plan's Task 4 (text.txt's K3; sim.py prints an arrow,
# screen codes $40-$43, as ~): the show bank's and the results page's with the keyboard
# trusted; NOPIABK's (no stick read); the results page's with the keyboard not read (POKEY
# out, or untrusted by C5: STARTKEY, with the row's | so that it is no part of K3GO)
K3GO, K3TF = 'SPACE/START/~=GO ON', 'T/SELECT/~=TONES  F/OPTION/~=FLASH'
K3NPGO = 'SPACE/START=GO ON'
# ... and with a group not read (ruling T4-2: only the ways read now are named): the console
# out (GTIA's port failing, START or fire held) K3KS; the keyboard out (a key held) K3CS over
# K3SO; both sticks held K3KC (NOPIABK's own, K3NPGO); NOPIABK with the console out K3K; a stick alone K3S
K3KS, K3K = 'SPACE/~=GO ON  T/~=TONES  F/~=FLASH', 'SPACE=GO ON  T=TONES  F=FLASH'
K3CS, K3SO, K3KC, K3S = 'START/~=GO ON', 'SELECT/~=TONES  OPTION/~=FLASH', K3NPGO, '~=GO ON  ~=TONES  ~=FLASH'
NOKEYS = 'NO KEYS: IT GOES ON BY ITSELF'           # (C18: no input left: Task 15, F1)
# VCOUNT stuck at 0 on XL3 (vc-stuck*, st-vc0, st-t7-nopic: their S()): round 2's show from
# 31.80 s, 1.57 s later than 2 SA16XL put it (measured, Task 9b: round 1's "antic bad" on the
# speaker, Task PO, and the three-ways looks; the key at S(25) fell in its stage A): the key
# and every press after it so much later
VC0XL = 1.57
T_LOOK2 = 1.12          # the sample of the held inputs' second look (ruling T2c-2, spkbank2.asm's
#                         s2_hd: a round whose first look finds an input down is so much longer; measured)
# The flow-first plan's Task 15 (going on by itself): each the hand-over's
# time, sim.py's hand-over line on Task 15's build (BASE never hands over
# there). T_F1, T_F1XL: every input held, bank 2's D5 stuck (the first
# round's end); T_F1P: a pass with START and a key held (its hold's end);
# T_F1T2, T_F1T2XL: timer 2 dead, GTIA and the PIA out (the bad-PIA round's
# end); T_F6T4, T_F6T2: GTIA out with timer 4 or timer 2 dead (the speaker's
# round, its third play's end); T_F1T2S: the same with stick 1 held (its
# first play's end); T_F6NP: GTIA and the PIA out (NOPIABK's third play's
# end)
T_F1 = 16.24
T_F1XL = 16.97
T_F1P = 16.94
T_F1T2 = 60.68
T_F1T2XL = 66.17
T_F6T4 = 53.62
T_F6T2 = 54.31
T_F1T2S = 20.24          # (the held stick's warning first, 0.75 s)
T_F6NP = 177.72
# Task 15's review fix round (I1): --pokeydead (POKEY a part bad, the show
# bank's round) with START and a key held, F1's hand-over after the one
# play (T_F1PD, T_F1PDXL); with GTIA out (BUS800) and a key held (T_F1PDG)
T_F1PD = 18.56
T_F1PDXL = 19.31
T_F1PDG = 20.89
# The flow-first plan's Task 16: a RAM-good round's stage A reads every OS
# chip 16 times, SA16 (SA16XL) more: each hand-over after round 1's stage A
# so much later (F6's second and third plays have no RAM test and no stage
# A: once). Not the bad-PIA rounds' (T_F1T2, T_F1T2XL, T_F6NP: no OS read)
T_F1, T_F1XL, T_F1P = round(T_F1 + SA16, 2), round(T_F1XL + SA16XL, 2), round(T_F1P + SA16, 2)
T_F6T4, T_F6T2, T_F1T2S = round(T_F6T4 + SA16, 2), round(T_F6T2 + SA16, 2), round(T_F1T2S + SA16, 2)
T_F1PD, T_F1PDXL, T_F1PDG = (round(T_F1PD + SA16, 2), round(T_F1PDXL + SA16XL, 2),
                             round(T_F1PDG + SA16, 2))
# The three-ways plan's Task 4: the rounds that hold an input from power-on are T_LOOK2 longer
# (s2_hd's second look; not T_F6T4, T_F6T2: nothing held there). Not run since: 9b re-times.
T_F1, T_F1XL, T_F1P, T_F1T2S = (round(t + T_LOOK2, 2) for t in (T_F1, T_F1XL, T_F1P, T_F1T2S))
T_F1PD, T_F1PDXL, T_F1PDG = (round(t + T_LOOK2, 2) for t in (T_F1PD, T_F1PDXL, T_F1PDG))
# ... but these two, measured on Task 4's build (in-stuck-all-pass, in-nogtia-pokeydead-key, run
# singly): their pins were stale before it (7ffadf3: 18.37 s and 24.71 s, against 19.56 and 23.51)
T_F1P, T_F1PDG = 19.52, 25.87
# ... and these, measured on Task 9b's bench pass and runs (each round's phrases on the speaker
# too, Task PO, and the three-ways looks: the bad-PIA round's and the speaker's round's plays
# longer): before, 60.68, 66.17, 56.24 (53.62 + SA16), 177.72 s
T_F1T2, T_F1T2XL, T_F6T4, T_F6NP = 62.93, 70.40, 63.80, 190.09
T_F1PO, T_F1POXL = 60.55, 69.54     # (POKEY, GTIA and the PIA out: ruling FR-3's F1, two-none-alone; measured;
#                                     pog-none's, on BUS800 and with its presses, 60.57 s)
STARTKEY = '|START/~=GO ON'    # (the results page's row with the keyboard not read: above)
T_T4KB = 25             # (pk-t4-kb: a key inside the second round's code, timer 4 dead)
T_T4KB, T_T4KBXL = round(T_T4KB + 2 * SA16, 2), round(T_T4KB + 2 * SA16XL, 2)   # (Task 16)
T_T4GO = 22.5           # (spk-t4dead-fault, ho-t4*: START inside the second round's code,
DT4 = round(T_T4GO - T_GO, 2)   # timer 4 dead; DT4 its lateness against carttest's T_GO)
# Since the flow-first plan's Task 16 the second round's SPKBK comes 2 x SA16
# later (two stage A's of 16 reads a chip): 19.70 -> 24.94 s on a 400/800,
# 21.27 -> 27.68 s on XL3; with GTIA dead too 26.61 s and 29.35 s, measured.
# The presses so much later, the same point of the code, per machine
T_T4GO, T_T4GOXL = round(T_T4GO + 2 * SA16, 2), round(T_T4GO + 2 * SA16XL + 2.02, 2)
DT4, DT4XL = round(T_T4GO - T_GO, 2), round(T_T4GOXL - T_GO, 2)
#   (Task 9b: XL3's second round's SPKBK from 29.70 s, with GTIA dead too 31.89 s, measured:
#   2.02 s and 2.54 s later than that, round 1's phrases on the speaker too, Task PO, and the
#   three-ways looks; the 400/800's as before)
ALLHELD = ['--con', 'START:0:999,SELECT:0:999,OPTION:0:999',     # every input held from 0 s
           '--joy', 'UP:0:999,DOWN:0:999,LEFT:0:999,RIGHT:0:999,FIRE:0:999,'
           'S2UP:0:999,S2DOWN:0:999,S2LEFT:0:999,S2RIGHT:0:999,FIRE2:0:999']   # (stick 2 too since
#   Task 9b: since the three-ways plan's Task 2b each stick is a group of its own, so with
#   stick 2 free its ways stayed and the rows named them, '~=GO ON': not "every input held")
# The breadcrumbs (the flow-first plan's Task 3): each part's crumb, the
# border while a test of the part runs (src/common/signals.txt's part rows,
# from build/signals.json: CRUMB_<PART> in the code; none with no build)
CRUMB = {k: p['crumb'] for k, p in ((carttest.sig() or {}).get('parts') or {}).items()}
CRUMB_RAM = CRUMB.get('RAM', -1)


def crumbs(t0, t1, parts):
    """A 'fn' check's function: the border's (COLBK's) writes from t0 to
    t1 s include each part's crumb (CRUMB) in this order, other writes
    between them (the status colours, the flashes, other crumbs): the
    tests ran in that order, each painting its part's crumb as it began."""
    return functools.partial(_crumbs, t0, t1, list(parts))


def _crumbs(t0, t1, parts, screens, events, out):
    if any(p not in CRUMB for p in parts):
        return [f'no crumb for {", ".join(p for p in parts if p not in CRUMB)} in '
                f'build/signals.json (src/common/signals.txt\'s part rows)']
    lps = carttest.LINES_PER_S
    seen = [(ln, v) for ln, r, v in events if r == 0xD01A and t0 * lps <= ln < t1 * lps]
    i = 0
    for _, v in seen:
        if i < len(parts) and v == CRUMB[parts[i]]:
            i += 1
    if i == len(parts):
        return []
    name = {v: k for k, v in CRUMB.items()}
    got = [f'{name[v]} {ln / lps:.2f} s' for ln, v in seen if v in name]
    return [f'{t0}-{t1} s: the crumbs {", ".join(parts)} in order: '
            f'{", ".join(parts[:i]) or "none"}, then no {parts[i]} (the crumbs written: '
            f'{", ".join(got[:20]) or "none"}{" ..." if len(got) > 20 else ""})']


def os_reads_within(s):
    """A 'fn' check's function (the flow-first plan's Task 16, its budget:
    Mike's "10 seconds a chip or 30 seconds total"): the border's OS crumb
    spans (each from a COLBK write of CRUMB_OS to the next COLBK write:
    stage A's machine test and reads) in each round (from one DEADBK entry,
    carlog(), to the next) add to at most s seconds; at least one span (a
    run with no OS read passes nothing)."""
    return functools.partial(_os_reads_within, s)


def _os_reads_within(s, screens, events, out):
    lps = carttest.LINES_PER_S
    starts = [t for t, b in carlog(out) if b == DEADBK]
    w = [(ln / lps, v) for ln, r, v in events if r == 0xD01A]
    per = {}
    for (t, v), (t2, _) in zip(w, w[1:]):
        if v == CRUMB['OS']:
            k = sum(1 for x in starts if x <= t)     # (the round it is in)
            per[k] = per.get(k, 0) + t2 - t
    if not per:
        return ['no OS crumb span (no COLBK write of CRUMB_OS followed by another)']
    return [f'round {k}: the OS crumb\'s spans add to {v:.2f} s, over {s} s'
            for k, v in sorted(per.items()) if v > s]


def each_round(pattern, n, t1):
    """('fn', ...): each of the first n rounds (DEADBK entries more than a
    second apart: the next round's door re-enters DEADBK at once, Task 15)
    has a screen matching pattern (a regex) before the next starts, the
    n-th's next by t1 s (the flow-first plan's Task 16: every round's
    stage A reads the OS again)."""
    return ('fn', t1, functools.partial(_each_round, pattern, n, t1))


def _each_round(pattern, n, t1, screens, events, out):
    at = []
    for t, b in carlog(out):
        if b == DEADBK and (not at or t - at[-1] > 1):
            at.append(t)
    if len(at) <= n or at[n] > t1:
        return [f'by {t1} s: {len(at)} rounds started ({at[:n + 1]}), not {n} ended']
    miss = [k + 1 for k in range(n) if not any(re.search(pattern, sc, re.M)
                                                for t, sc in screens.items() if at[k] <= t < at[k + 1])]
    return [f'rounds {miss} (of the first {n}, from {at[:n]} s): no line matching {pattern!r}'] \
        if miss else []


def last_colbk(v):
    """A 'fn' check's function: the run's last border (COLBK) write is v
    (where the CPU stopped, sim.py's --cpustop, the border keeps the crumb
    the test painted)."""
    return functools.partial(_last_colbk, v)


def _last_colbk(v, screens, events, out):
    w = [(ln, x) for ln, r, x in events if r == 0xD01A]
    if w and w[-1][1] == v:
        return []
    return [f'the last COLBK write '
            f'{f"${w[-1][1]:02X} at {w[-1][0] / carttest.LINES_PER_S:.2f} s" if w else "none"}, '
            f'not ${v:02X}']


def passcrumb(part, t1):
    """('fn', ...): a passing round's border paints no crumb of part from its
    first green (C_GREEN, the charge's status after its first note) to the
    next round's first crumb, the PIA's probe's (or its RAM crumb), at
    least once by t1 s (ruling F9, Mike's friendly signals: nothing on a
    good machine looks like a fault; POKEY's crumb $44 is next to the fault
    red $34, and the pass's words painted it until Task 4). (The next
    round's own crumbs are its tests': since the flow-first plan's Task 14
    its sample of the held inputs paints POKEY's and GTIA's between the
    PIA's and the RAM test's, about 1.5 ms on a good machine.)"""
    return ('fn', t1, functools.partial(_passcrumb, part, t1))


def _passcrumb(part, t1, screens, events, out):
    c_green = 0xC8                   # (common/hw.asm's C_GREEN)
    if part not in CRUMB:
        return [f'no crumb for {part} in build/signals.json']
    lps = carttest.LINES_PER_S
    spans, bad, start = 0, [], None
    for ln, r, v in events:
        if r != 0xD01A or ln >= t1 * lps:
            continue
        if v == c_green and start is None:
            start = ln
        elif v in (CRUMB_RAM, CRUMB.get('PIA')) and start is not None:
            spans, start = spans + 1, None
        elif v == CRUMB[part] and start is not None:
            bad.append(f'{ln / lps:.2f} s')
    miss = [f'{part}\'s crumb (${CRUMB[part]:02X}) written in a pass at {", ".join(bad[:8])}']
    return ((miss if bad else [])
            + ([] if spans else [f'by {t1} s: no green followed by the next round\'s RAM crumb']))


# Port B's pins on an XL/XE, its memory controller (the flow-first plan's
# Task 5): pb_safe and the pin log's helpers are carttest.py's (imported
# above: the suite's boot's checks use them too, Task 7).


def pb_safe_stagea(t1):
    """('fn', ...): pb_safe from power-on to stage A's entry, the
    cartridge: line's first switch into DEADBK + 2 (stage A's bank built
    for bank 1's page, $0400), by t1 s: the round's PIA probe (probe.asm's
    P_PIAF), its set-up and the RAM test before it (ruling F12: stage A's
    machine test switches PB0, and on an XL/XE its self-test read PB7, on
    purpose, the probe passed). No entry by t1 s is a miss."""
    return ('fn', t1, functools.partial(_pb_safe_stagea, t1))


def _pb_safe_stagea(t1, screens, events, out):
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    at = next((float(t) for t, b in re.findall(r'([\d.]+) s bank (\d+)', m.group(1) if m else '')
               if int(b) == DEADBK + 2), None)
    if at is None or at > t1:
        return [f"by {t1} s: stage A's bank (bank {DEADBK + 2}) never entered"]
    return _pb_safe(0, at, screens, events, out)


def noclk(t1):
    """('fn', ...): the suite's NOCLK (src/common/vars.asm: vsync gave up
    waiting for a frame) is 1 at the run's end (suitebss(): the check gives
    --bss 0x0800 --peek EC-EC, or a range that holds $EC)."""
    return suitebss(t1, {'NOCLK': 1})


def lasts(title, line, dmin, t1):
    """('fn', ...): the flow-first plan's Task 18: a test runs dmin s or
    more by the looks: the first screen whose text has title (a regex: the
    test's page) to the first after it with line (a regex: its result), by
    t1 s (a test that ends at once, its result at the page's look or the
    next, fails)."""
    return ('fn', t1, functools.partial(_lasts, title, line, dmin, t1))


def _lasts(title, line, dmin, t1, screens, events, out):
    looks = sorted(t for t in screens if t <= t1)
    a = next((t for t in looks if re.search(title, screens[t], re.M)), None)
    b = next((t for t in looks if a is not None and t >= a and re.search(line, screens[t], re.M)),
             None)
    if a is None or b is None:
        return [f'by {t1} s: no {title!r} then {line!r}']
    return [] if b - a >= dmin else [f'{line!r} {b - a:.1f} s after {title!r} ({a} s), not {dmin} s']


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


def rombad(bit, t1):
    """('fn', ...): stage A's R_ROMBAD on sim.py's dead: line (as it was at
    the hand-over, or at the end with none) has bit set: bit 0 an OS chip
    (ramcode.asm), 1 ANTIC, 2 GTIA, 3 POKEY, 4 PIA (chips.asm)."""
    return ('fn', t1, functools.partial(_rombad, bit))


def _rombad(bit, screens, events, out):
    m = re.search(r'^dead: .* R_ROMBAD=(\S+)', out, re.M)
    if not m:
        return ['no R_ROMBAD on the dead: line']
    if m[1] == '-':
        return ['R_ROMBAD=- on the dead: line: stage A never ran from $0400']
    v = int(m[1][1:], 16)
    return [] if v >> bit & 1 else [f"stage A's R_ROMBAD ${v:02X}: bit {bit} clear"]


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


# the speaker's line (text.txt's SPK): POKEY out (show.asm's probes)
SPKLINE = 'POKEY BAD: BEEPS ON THE SPEAKER'
# no START at 1 s: sim.py presses it in every .car run (--pick, for an old
# menu); a run with --turbo has the dead test's results up by then
NOPICK = ['--pick', 'START:999']


def nobit1(t0, t1):
    """No write of PACTL ($D302) with bit 1 set from t0 to t1 s (see go-noram)."""
    return [('ev', t0, t1, 0xD302, v, 'max', 0) for v in range(0x40) if v & 2]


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
MANYROW = r'^20\|' + re.escape(MANYLINE) + '$'
OVFLT = ['--nopia', '--nogtia', '--stuck', '0000-10000:4:0', '--romflaky', 'E000-F000:1']
NOTOV = [never(r'^(?:20| 1)\|MANY FAULTS', 60), unspoken(['check_supply'], 60),
         ('out', '!serial: MANY FAULTS', 60)]


# POKEY's parts named (the specific-diagnoses plan's Task D2; Mike: "The
# faults are more specific so the diagnosis should be too"): by parts value v
# (mkromid.py's: 1 RANDOM, 2 timer 1, 4 timer 2, 8 timers 3+4; 0 here: not
# there), its line as the POKEY turn shows it and stage A's detail row (row
# 15, the results page's line 6) has it, and its words (after the turn's
# first, "pokey"; stage A's phrase the same)
def pokline(v):
    return chipline('POKEY', pokey_text(v) if v else POK_NONE)


def pokwords(v):
    return ['pokey'] + (pokey_words(v) + ['bad'] if v else ['not_there'])


# stage A's results page at $0400 at the run's end (sim.py's --peek, its
# BSS put at $0400): row 15's line (+$F0, 40 screen codes) to R_POKPARTS
# (+$428). The run must end where the page is stage A's (not in the next
# round's RAM test)
PAGEPEEK = ['--bss', '0x400', '--peek', 'F0-428']


def pokpage(v, t1):
    """('fn', ...): stage A's page (PAGEPEEK's line at the run's end, t1 s):
    R_POKPARTS is v's (bit 0 alone for 0: not there; else v's bits 1-4) and
    row 15's line is pokline(v), screen codes read as the font's ASCII."""
    return ('fn', t1, functools.partial(_pokpage, v))


def _pokpage(v, screens, events, out):
    m = re.search(r'^BSS \$0400 \+F0: (.*)$', out, re.M)
    if not m:
        return ["no BSS $0400 +F0: line (sim.py's --peek)"]
    b = [int(x, 16) for x in m[1].split()]
    row = ''.join(chr((c & 0x3F) + 0x20) for c in b[:40]).rstrip()
    got, want = b[0x428 - 0xF0], (v << 1 if v else 1)
    return ([] if got == want else [f"stage A's R_POKPARTS ${got:02X}, not ${want:02X}"]) + \
        ([] if row == pokline(v) else [f"stage A's row 15 {row!r}, not {pokline(v)!r}"])


# VCOUNT's faults at the one-cycle top (the specific-diagnoses plan's Task
# V1's review, I1 and M1): stage A's page (VCPEEK at the run's end, t1 s,
# while the page is still stage A's: its ANTIC check is done by 2.2 s, the
# next round's RAM test comes after the fault's words): ANTIC's bit in
# R_ROMBAD (+$413), row 12's line ANTIC BAD (+$78) and row 14's (+$C8) with
# the top and TRIES 3
VCPEEK = ['--bss', '0x400', '--peek', '78-413']


def vcpage(top, video, t1=4 + SA16XL):
    """('fn', ...): stage A called ANTIC bad, its row 14 VCOUNT TOP top,
    GTIA FLAG video ('NTSC' or 'PAL '), TRIES 3 (the page at t1 s: stage A
    done by 4 s, by 4.6 s and 6.0 s since its 16 reads a chip, Task 16)."""
    return ('fn', t1, functools.partial(_vcpage, top, video))


def _vcpage(top, video, screens, events, out):
    m = re.search(r'^BSS \$0400 \+78: (.*)$', out, re.M)
    if not m:
        return ["no BSS $0400 +78: line (sim.py's --peek)"]
    b = [int(x, 16) for x in m[1].split()]
    row = lambda off: ''.join(chr((c & 0x3F) + 0x20) for c in b[off - 0x78:off - 0x78 + 40]).rstrip()
    want12, want14 = 'ANTIC BAD GTIA --  POKEY OK  PIA OK', f'VCOUNT TOP {top}  GTIA FLAG {video}  TRIES 3'
    return (([] if b[0x413 - 0x78] & 2 else [f"stage A's R_ROMBAD ${b[0x413 - 0x78]:02X}: no ANTIC bit"])
            + ([] if row(0x78) == want12 else [f"stage A's row 12 {row(0x78)!r}, not {want12!r}"])
            + ([] if row(0xC8) == want14 else [f"stage A's row 14 {row(0xC8)!r}, not {want14!r}"]))


# Row 22 with bank 1 bad (the specific-diagnoses plan's Task D4; the design:
# "nothing can go on without bank 1", so say that): text.txt's lines (Mike may
# reword them there, the checks follow): K3 B1, bank 1 bad (S not 0) with RAM
# somewhere, and K3 NORAM, no RAM anywhere (every bank's row NO RAM); each a
# whole row 22, over row 23's ways (the next round's and the screen off's:
# K3 TF), on the show bank's screen, NOPIABK's and (the three-ways plan's
# Task 5: their reader takes the three ways) a turn's (the ROM phase's kernel
# show: an OS or chip line in row 9)
DTEXT = dict(mkdtext.lines((carttest.ROOT / 'src' / 'deadtest' / 'text.txt')
                           .read_text(encoding='utf-8')))
K3B1, K3NORAM = DTEXT['DT_K3_B1'], DTEXT['DT_K3_NORAM']


def keysrow(text):
    return r'^22\|' + re.escape(text) + '$'


B1BAD = ['--stuck', '1:5:0']      # (bank 1's D4 stuck low: S $10)


# The bad-PIA round (the flow-first plan's Task 8): T_NP, 3 s into the first
# bad-PIA screen (NOPIABK's results), --piaa1 0 with the RAM good: the round's
# probe fails, sbns proves bank 1, stage A runs from $0400 told (Y 2), the
# console bank's probe fails too and NOPIABK shows from 0.75 s (measured on
# 53ac36b's build, where the show bank came then; on Task 8's the same)
T_NP = 4
NPB1, NPB1NP = 'BANK 1 $0000-$3FFF  OK', 'BANK 1 $0000-$3FFF  NOT PROVED'
NPB2, NPB3 = 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)', 'BANK 3 $8000-$9FFF  NOT CHECKED (PIA)'
NPRAM, NPRAMNP = 'RAM: BANK 1 PASS, 2-3 NOT CHECKED (PIA)', 'RAM: BANK 1 NOT PROVED (PIA BAD)'

# The flow-first plan's Task 9 (the ROM lines in the bad-PIA round; the
# turns' screen, call C9; a press in a turn; the PIA last, C4; no state in
# the PIA, F5). PIALOG: sim.py's PIA write log (pia write: lines, the CPU's
# writes to $D300-$D3FF by site), for pia_writes().
PIALOG = ['--pialog']
PIAWRITE = re.compile(r'^pia write: bank (\d+|off) \$([0-9A-F]{4}) \$([0-9A-F]{4}): (\d+), '
                      r'seconds ([\d,]*)$', re.M)


def pia_writes(t0, t1, allow):
    """('fn', ...): the CPU's writes to the PIA ($D300-$D3FF: sim.py's PIA
    write log, --pialog, PIALOG in the check's args) from t0 to t1 s, or to
    the hand-over if that comes first (the suite's own after it), are all at
    sites in allow's code (the dead test's writes: its banks, DEADBK on;
    not the suite's, banks 0-4, nor the cartridge off): a label of the dead
    bank's (site_of: its .lab)
    with allow's expansion in its name, allow<n> (P_PIAF: P_PIAF<n>, and
    OVERVOLT<n>.P_PIAF<n>), and one of them at least (the log there, the
    probe run: never a pass on a run with no log). The log has each site's
    whole seconds; one in the window is the site in it. Ruling F5: in a
    bad-PIA round no flow state is kept in the PIA, and the only PIA writes
    are P_PIAF's (the flow-first plan's Task 9; its re-review R5)."""
    return ('fn', t1, functools.partial(_pia_writes, t0, t1, allow))


def _pia_writes(t0, t1, allow, screens, events, out):
    ho = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    end = min(t1, float(ho[1])) if ho else t1
    rx = re.compile(rf'(^|\.){re.escape(allow.upper())}\d+\.')
    labs, bad, ok = {}, [], 0
    for b, pc, reg, n, secs in PIAWRITE.findall(out):
        ss = [int(x) for x in secs.split(',') if x]
        if b == 'off' or int(b) < DEADBK or not any(x + 1 > t0 and x <= end for x in ss):
            continue
        names = []
        if b != 'off' and (BUILD / f'dead{b}.lab').exists():
            if b not in labs:
                labs[b] = code_labels(labels_of(BUILD / f'dead{b}.lab'))
            names = site_of(labs[b], int(pc, 16))
        if any(rx.search(x) for x in names):
            ok += 1
        else:
            bad.append(f'bank {b} ${pc} ${reg} ({", ".join(names) or "no label"}): {n} '
                       f'writes, seconds {secs}')
    miss = [f'{t0}-{end} s: a PIA write not {allow}\'s: {m}' for m in bad[:6]]
    if not ok:
        miss.append(f"{t0}-{end} s: no write of {allow}'s (sim.py --pialog: PIALOG)")
    return miss


PIALINE = chipline('PIA', 'BAD: REGISTER SELECT')   # (A0's or A1's: P_PIAF's sel way)

# The PIA's code in its turn (the flow-first plan's Task 9: code-pia, -800),
# a little before its first note (measured on task MR's build: 41.87 s on
# the XL, 36.64 s on the 400/800, A0 at 0 or 1, the RAM good; 2.4 s later
# than on Task 9's, 39.46 s and 34.24 s: the round's results held 6 s, not
# 3.6, ruling MR-3)
PIACODE = {'pia': 43.9, 'pia-800': 36.2}
# (Task 9b: the XL's from 44.34 s, measured: its turns' looks since the three-ways plan's
# Tasks 4-5 and the RL/PO rereads and speaker's passes before the PIA's turn, 2.47 s later)

# NOPIABK's results with the PIA the only bad part (A0 at 0 from power-on,
# the RAM good, NOPICK): no code of their own (skind.asm's NPHOLD silent
# positions, 1.2 s each), then the ROM phase. Mike chose "About 6 s" (task
# MR, ruling MR-3; it was 3.6 s, flow-first Task 9's): the first stay in
# NOPIABK (entered 1.03 s) lasts 5.7-6.3 s (measured 6.01 s on both
# machines; 3.61 s before)
NPHOLD_S = (5.7, 6.3)

CHECKS = {
    # the diag start: every bank's tail leads to the dead test, which hands
    # over to the suite (its title row's machine), on each cartridge
    'skel-8m': ('diag-cart-8mbit.car', GO8M, [(1, '#dead#test'), (40, FOUND48)]),
    'skel-old8m': ('scratch/old42.car', GO8M, [(1, '#dead#test'), (40, FOUND48)]),
    # the standalone 8K: no suite to hand over to
    # (and its row 12 with no RAM is blank: v0.15's line is in its image,
    # never shown)
    'skel-std': ('diag-deadtest.car', ['--ram', '0'],
                 [(1, '#dead#test'), (20, '!0|RAM TEST  '), (20, '!OTHER CHIPS NEED RAM')]),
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

    # stage B, the RAM test with no RAM: its results, the store (the
    # flow-first plan's Task 4, call C1: S bank 1's bad bits, zero page and
    # the stack inside it, DDRB bank 2's, DDRA bank 3's, $FF no RAM; PACTL
    # and PBCTL $38, bit 0 set ($39) for a bad zero page / stack page), as
    # sim.py's --storewatch saw it when the RAM test's bank (DEADBK, DB)
    # was left; bank 1's upper 8K left out when nothing answers there,
    # main.asm's sbdone telling an 8K machine (nothing above it) from a hole
    # (RAM above it: bank 1 NO RAM). No XL/XE twins: stage B runs the same
    # instructions on every machine, its results the RAM's (store-intact-xl
    # has the XL/XE's stage A, which borrows DDRB). (sim.py's dead: line,
    # the store at the hand-over or the end, for the XE's PORTB, the
    # standalone's own order and R_ROMBAD: rombad())
    'b-good': ('diag-cart-8mbit.car', ['--storewatch', DB],
               [('out', 'store set: ddra=$00 ddrb=$00 s=$00 pactl=$38 pbctl=$38')]),
    'b-zp': ('diag-cart-8mbit.car', ['--storewatch', DB, '--stuck', '0000-0100:4:1'],
             [('out', 'store set: ddra=$00 ddrb=$00 s=$08 pactl=$39 pbctl=$38')]),
    'b-stack': ('diag-cart-8mbit.car', ['--storewatch', DB, '--stuck', '0100-0200:1:0'],
                [('out', 'store set: ddra=$00 ddrb=$00 s=$01 pactl=$38 pbctl=$39')]),
    'b-noram': ('diag-cart-8mbit.car', ['--storewatch', DB, '--ram', '0'],
                [('out', 'store set: ddra=$FF ddrb=$FF s=$FF pactl=$39 pbctl=$39')]),
    'b-16k': ('diag-cart-8mbit.car', ['--storewatch', DB, '--ram', '0x4000'],
              [('out', 'store set: ddra=$FF ddrb=$FF s=$00'),
               ever(re.escape('BANK 1 $0000-$3FFF  OK'), 20)]),
    # an 8K machine: bank 1's upper 8K empty, nothing above (not a fault);
    # RAM above an empty $2000-$3FFF is (bank 1 NO RAM, as before)
    'b-8k': ('diag-cart-8mbit.car', ['--storewatch', DB, '--ram', '0x2000'],
             [('out', 'store set: ddra=$FF ddrb=$FF s=$00'),
              ever(re.escape('BANK 1 $0000-$1FFF  OK'), 20)]),
    'b-hole1': ('diag-cart-8mbit.car', ['--storewatch', DB, '--hole', '0000-4000'],
                [('out', 'store set: ddra=$00 ddrb=$00 s=$FF pactl=$39 pbctl=$39')]),
    'b-hole2': ('diag-cart-8mbit.car', ['--storewatch', DB, '--hole', '2000-4000'],
                [('out', 'store set: ddra=$00 ddrb=$00 s=$FF')]),
    'b-b2d4': ('diag-cart-8mbit.car', ['--storewatch', DB, '--stuck', '2:5:0'],
               [('out', 'store set: ddra=$00 ddrb=$10 s=$00')]),
    'b-b3d2': ('diag-cart-8mbit.car', ['--storewatch', DB, '--stuck', '3:3:0'],
               [('out', 'store set: ddra=$04 ddrb=$00 s=$00')]),
    # bank 3 aliasing bank 2: bank 3's mask (DDRA) not $00, an address
    # fault caught
    'b-mirror': ('diag-cart-8mbit.car', ['--storewatch', DB, '--mirror'],
                 [('out', 'store set: '), ('out', '!store set: ddra=$00 ')]),
    # (PORTB: $FF; $FE while stage A's machine test (common/machtest.asm)
    # switches the OS out; $7F while it reads the self-test ROM as test 1
    # does: bit 4 always 1, so never a 130XE bank)
    'b-xe': ('diag-cart-8mbit.car', ['--xe', '--xejunk'],
             [('out', 'ddra=$00 ddrb=$00 s=$00 pactl=$38 pbctl=$38 portb=7F,FE,FF')]),
    # (the standalone keeps its order, DDRA bank 1, DDRB bank 2, S bank 3:
    # its md5 763fc278)
    'b-std': ('diag-deadtest.car', ['--stuck', '2:5:0'],
              [('out', 'ddra=$00 ddrb=$10 s=$00 pactl=$38 pbctl=$38')]),
    # the store stays as the RAM test set it, round after round, through
    # stage A (on the XL/XE its machine test borrows DDRB), the show, the
    # speaker, the console bank and the ROM phase (its PIA turn, P_PIAF
    # since the flow-first plan's Task 6, puts DDRB back; P_PIAX put DDRA
    # and DDRB back: the mutant leaving DDRA as the probe left it FAILed
    # store-intact-noram): sim.py's
    # store: changed, looked at as each bank is left, never. Several rounds
    # each (17.4 s a pass; 18.6 s bank 2 D4 on the XL/XE; 49.7 s with no
    # RAM); the XL/XE's with bank 2 bad (its mask in DDRB, which the machine
    # test borrows)
    'store-intact': ('diag-cart-8mbit.car', ['--storewatch', DB],
                     [('out', 'store set:'), ('out', '!store: changed', 150)]),
    'store-intact-xl': ('diag-cart-8mbit.car', XL3 + ['--storewatch', DB, '--stuck', '2:5:0'],
                        [('out', 'store set:'), ('out', '!store: changed', 160)]),
    'store-intact-noram': ('diag-cart-8mbit.car', ['--storewatch', DB, '--ram', '0'],
                           [('out', 'store set:'), ('out', '!store: changed', 150)]),
    # the hand-over's gate (RAMOK: S = 0, bank 1 with zero page and the
    # stack good; it reads no PIA, call C1): bank 1 bad, a key never goes
    # on (the mutant reading DDRA, bank 3's now, goes on: gate-b1 FAILs);
    # bank 2 bad, a key goes on at once (a cover: so does today's DDRA
    # gate). The key at 9 s, in round 1's show on both machines (measured,
    # sim.py's cartridge: line: the show from 2.17 s to 12.30 s with bank 1
    # D4, to 13.11 s with bank 2's; 3.02 s to 13.15 s and 13.97 s on the
    # XL/XE): the plan's 20 s falls in round 2's RAM test and stage A since
    # Task 2's loop (bank 2 D4: its show from 20.01 s, 21.60 s on the
    # XL/XE), so the key is down before the show's first look and is no
    # fresh press
    **{f'gate-b1{x}': ('diag-cart-8mbit.car', m + ['--stuck', '1:5:0', '--kb', '21:9:0.2'],
                       [('out', '!hand-over at', 40)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'gate-b2{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0', '--kb', '21:9:0.2'],
                       [handed(9, 9.6)])
       for x, m in (('', []), ('-xl', XL3))},
    # the PIA first (the flow-first plan's Task 6, call C4; Mike: "the pia
    # test locks up and is not failsafe"): each round opens with probe.asm's
    # P_PIAF, whose writes can't move an XL/XE's memory controller (port B:
    # the OS ROM, BASIC, the self-test, a 130XE's banks) whichever register
    # a stuck select line lands them in, on the fault core's reset and a
    # real 6520's (the PIA write table, .superpowers/sdd/2026-12-01-flow-first/
    # pia-write-table.md, section 6), and only a PIA it proved gets the
    # round's set-up and the RAM test's results. No select fault moves port
    # B over the whole run (sim.py's pin log, pb_safe), on the 64K XL and
    # the 130XE, each reset; and every row comes round (the A1 rows' rounds
    # waited for Task 8's NOPIABK, the ledger's carry: until then the show
    # bank read the sticks through the PIA, DDRA or PACTL under A1, "up and
    # down held", the screen off and the code begun again each frame; RED on
    # 53ac36b's build). NOPICK in each, and in pb-safe-out-* (Task 8's review,
    # I1): sim.py's START at 1 s falls in the bad-PIA round's tune, from
    # 0.75 s, and goes on (bank 1 proved), so the windows judged the suite
    # and rounds() was met by test 1's bank walk (bank 5 at 83.92 s). RED on
    # Task 5's build (the table's
    # section 4): A1 at 0 on a 6520's reset, the cold start's $3C into DDRB
    # (the 130XE's PB4, PB5) and stage B's $FF (the OS ROM out) at 0.000 s
    **{f'pb-safe-{f}-{v}-{m}-{r}': ('diag-cart-8mbit.car',
                                    mach + ['--pia' + f, v] + reset + NOPICK,
                                    [pb_safe(0, 90), rounds(1, 90)])
       for f in ('a0', 'a1') for v in '01' for m, mach in (('xl', XL3), ('xe', XE3))
       for r, reset in (('core', []), ('real', ['--piareset', 'real']))},
    # covers (ruling F12): a good PIA on a 6520's reset (its latch 0) keeps
    # port B's pins from power-on through the probe, the round's set-up
    # (the latch $FF before DDRB) and the RAM test to stage A's entry
    # (pb_safe_stagea: stage A's machine test switches PB0, and on an XL/XE
    # its self-test read PB7, on purpose once the probe has passed); and with
    # no PIA at all nothing reaches port B
    **{f'pb-safe-good-{m}': ('diag-cart-8mbit.car', mach + ['--piareset', 'real'],
                             [pb_safe_stagea(5)])
       for m, mach in (('xl', XL3), ('xe', XE3))},
    **{f'pb-safe-out-{m}': ('diag-cart-8mbit.car', mach + ['--nopia'] + NOPICK, [pb_safe(0, 60)])
       for m, mach in (('xl', XL3), ('xe', XE3))},
    # p1 2b: A1 broken from power-on: nothing stored in the PIA; the RAM
    # test without a store (stageb.asm's sbns) proved bank 1 (S 0, sim.py's
    # store set: line as the RAM test's bank is left); stage A told the PIA
    # failed (Y 2: R_ROMBAD bit 4, no second probe)
    **{f'np-store-a1-{v}{x}': ('diag-cart-8mbit.car', m + ['--storewatch', DB, '--piaa1', v],
                               [('out', ' s=$00 ', 20), rombad(4, 30)])
       for v in '01' for x, m in (('', []), ('-xl', XL3))},
    # (those four PASSed on Task 5's build too: with the RAM good stage B's
    # results there came out 0 by chance, and stage A's own PIA check set
    # bit 4.) Nothing stored in the bad PIA, shown: bank 2 bad as well
    # (D4), the store as the RAM test's bank is left holds the PIA as power-on
    # left it (A1 at 0: the control registers 0, DDRA 0, DDRB sim.py's
    # power-on 0 on a 400/800, $FF on an XL/XE), not bank 2's mask (RED on
    # Task 5's build: ddrb=$10, stage B's result for bank 2 in DDRB)
    **{f'np-store-a1-b2{x}': ('diag-cart-8mbit.car',
                              m + ['--storewatch', DB, '--piaa1', '0', '--stuck', '2:5:0'],
                              [('out', f'store set: ddra=$00 ddrb=${b} s=$00 pactl=$00 pbctl=$00',
                                20)])
       for x, m, b in (('', [], '00'), ('-xl', XL3, 'FF'))},
    # sbns's verdict, with no PIA on a varying bus (a real 800's): zero
    # page bad, bank 1 not proved (S $FF); an 8K machine (no bit of $3F00
    # stores: its upper 8K left out), bank 1 proved (S 0)
    'np-sbns-zp': ('diag-cart-8mbit.car', BUS800 + ['--nopia', '--stuck', '0000-0100:4:1',
                                                    '--storewatch', DB],
                   [('out', ' s=$FF ', 20)]),
    'np-sbns-8k': ('diag-cart-8mbit.car', BUS800 + ['--nopia', '--ram', '0x2000',
                                                    '--storewatch', DB],
                   [('out', ' s=$00 ', 20)]),
    # sbns's upper-8K read-back and its second pass (Task 6's review, I1
    # and I2; ruling F15), with no PIA on the 400/800's varying bus and on
    # the XL (-xl), bank 1 not proved (S $FF) each time:
    # - np-sbns-up: D4 stuck high in $3000-$30FF: $3F00 keeps $55 and $AA,
    #   and the read-back of $2000-$3FFF finds it (a cover: it PASSed on
    #   c254f76; the mutant `cn_c jmp cn_d`, no read-back, FAILs it);
    # - np-sbns-up8k: D4 stuck high across $2000-$3FFF, $3F00 with it. RED
    #   on c254f76 (s=$00: $3F00 didn't keep $55, so "an 8K machine", and
    #   Task 8 would hand over on it). Since F15 the upper 8K is left out
    #   only where no bit of $3F00 stores: $55 and $AA, each read twice,
    #   steady and differing in some bits but not all is RAM that answers
    #   and is bad;
    # - np-sbns-mirror: A8 not reaching the RAM at $2000-$3FFF (sim.py
    #   --ramalias): each odd page there answers as the page below it;
    #   $3F00 keeps its probe (in $3E00's cells) and the read-back finds
    #   page $20 holding page $21's bytes (a cover; the same mutant FAILs
    #   it);
    # - np-sbns-pass1: one cell, $3100, its D1 stuck low: what pass 0
    #   writes there ($31) reads back right, pass 1's $CE doesn't (a cover;
    #   the mutant `cn_d jmp sn_ok`, one pass only, FAILs it)
    **{f'np-sbns-{n}{x}': ('diag-cart-8mbit.car', m + ['--nopia'] + fault + ['--storewatch', DB],
                           [('out', ' s=$FF ', 20)])
       for n, fault in (('up', ['--stuck', '3000-3100:5:1']),
                        ('up8k', ['--stuck', '2000-4000:5:1']),
                        ('mirror', ['--ramalias', '2000-4000:8']),
                        ('pass1', ['--stuck', '3100-3101:2:0']))
       for x, m in (('', BUS800), ('-xl', XL3))},
    # Task 6's review, I3: a select fault from power-on with bad RAM, as the
    # bad-PIA round must show it once Tasks 8 and 9 give it its own banks
    # (the plan's NOPIABK: rows 6 and 7 NOT CHECKED (PIA), rows 9-14 stage
    # A's only when bank 1 is proved, the PIA named in its turn). Known
    # gaps (KNOWN_GAPS, below) until then: c254f76's round still ran in
    # the old show bank and console bank, which read banks 2 and 3's masks
    # from the PIA the RAM test no longer writes, and stage A's rows from
    # $4000 whether stage A ran or not. Since Task 8 both rounds are right
    # (NOPIABK), but the turns' screens after them read the store through
    # the PIA (BANK 2 OK beside PIA BAD, from 14.0 s with bank 2 bad) until
    # Task 9 (call C9: the turns' rows blank), which took them off the known
    # gaps: they pass. NOPICK in both (Task 8's review,
    # C1): sim.py's START at 1 s falls in the bad-PIA round's tune and goes
    # on with bank 1 proved, which hid np-a0-b2bad's miss.
    # - np-a0-b1bad: A0 at 0, bank 1's D4 stuck low (banks 2 and 3 good):
    #   bank 1 isn't proved, so banks 2 and 3 are NOT CHECKED (PIA), never
    #   OK; rows 10-14 stay blank and row 9 is never a RAM row (no row from
    #   a page stage A didn't write: c254f76 shows the RAM test's bytes
    #   there as rows); the PIA is named in its turn. Rows 9-14 at two
    #   looks running (never()'s run 2: such a row stays the round): with
    #   Kokoro's shorter words (task HW) the turns come sooner and the look
    #   at 19.0 s falls in the frame OF0's screen comes on in (DMACTL at its
    #   line 37, the kernel's pointer writes from the next frame's line
    #   33), which sim.py walks from the pointer as it is: the ROM list's
    #   text as rows 5-24; the next look, 19.5 s, is the turn's screen.
    # - np-a0-b2bad: A0 at 0, bank 2's D4 stuck low (bank 1 good, stage A
    #   run and told): bank 1 OK, banks 2 and 3 NOT CHECKED (PIA), never OK
    #   beside PIA BAD.
    # No XL twins: the misses are the show bank's and the console bank's
    # reads, the same code on both machines (seen: --xl --osrom @29F133F7
    # shows the same rows for both); Task 8's np-a1-*-xl and Task 9's
    # np-rom-*-xl are the cured round's XL checks.
    'np-a0-b1bad': ('diag-cart-8mbit.car', ['--piaa0', '0', '--stuck', '1:5:0'] + NOPICK,
                    [(5, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                     (5, 'BANK 3 $8000-$9FFF  NOT CHECKED (PIA)'),
                     never(r'BANK [23] \$[0-9A-F]{4}-\$[0-9A-F]{4}  OK', 60),
                     never(r'^( 9\|(ZERO PAGE|STACK|BANK)|1[0-4]\|\S).*', 60, run=2),
                     ever(re.escape(chipline('PIA', 'BAD: REGISTER SELECT')), 150)]),
    'np-a0-b2bad': ('diag-cart-8mbit.car', ['--piaa0', '0', '--stuck', '2:5:0'] + NOPICK,
                    [(5, 'BANK 1 $0000-$3FFF  OK'),
                     (5, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                     (5, 'BANK 3 $8000-$9FFF  NOT CHECKED (PIA)'),
                     (5, 'PIA BAD'),
                     never(r'BANK [23] \$[0-9A-F]{4}-\$[0-9A-F]{4}  OK', 60)]),
    # The bad-PIA round in its own banks (the flow-first plan's Task 8;
    # calls C3, C12; ruling F5: no state in the PIA): the console bank asks
    # P_PIAF at each way in, and with it failing the round runs in NOPIABK
    # (main.asm with NOPIA: the show bank's code, no PIA read) and, POKEY
    # out, SPKNPBK (spkbank.asm with NOPIA). Rows: bank 1 by S alone (OK,
    # the 8K OK, NOT PROVED), banks 2 and 3 NOT CHECKED (PIA), stage A's
    # rows from $0400 with S 0; the sticks never read (A1's DDRA or PACTL
    # read as "up and down held" turned the screen off and began the code
    # again every frame), so the round's screen stays and comes round; a
    # fresh key goes on with bank 1 proved (the FX2 gate and R50 gone: C11).
    # (NOPICK in each: sim.py's START at 1 s, an old menu's --pick, falls in
    # NOPIABK's tune, from 0.75 s, and is a fresh press: on at 1.02 s.)
    # A1 at 0 or 1 from power-on, the RAM good, both machines
    **{f'np-a1-{v}{x}': ('diag-cart-8mbit.car', m + ['--piaa1', v] + NOPICK,
                         [(T_NP, NPB1), (T_NP, NPB2), (T_NP, NPB3), (T_NP, 'PIA BAD'),
                          never(r'\$[0-9A-F]{4}-\$[0-9A-F]{4}  BAD', 120), rounds(2, 300)])
       for v in '01' for x, m in (('', []), ('-xl', XL3))},
    # no PIA on a varying bus (a real 800's, the 130XE's), the RAM good or
    # none: never a zero page or stack row BAD on the round's own screens
    # (they read the bus before: PACTL and PBCTL bit 0), bank 1 by S, round
    # after round
    **{f'np-out-{b}-{r}-s{n}': ('diag-cart-8mbit.car',
                                bus + ['--nopia', '--seed', str(n)] + ram + NOPICK,
                                [never(r'(ZERO PAGE|STACK) +BAD', 120), (T_NP, want),
                                 rounds(2, 300)])
       for b, bus in (('800', BUS800), ('xe', XE3))
       for r, ram, want in (('good', [], NPB1), ('none', ['--ram', '0'], NPB1NP))
       for n in range(1, 13)},
    # the XL's $FF bus (its twin)
    'np-out-xl': ('diag-cart-8mbit.car', XL3 + ['--nopia'] + NOPICK, [(T_NP, NPB1), (T_NP, NPB2)]),
    # the turns after a RAM-good bad-PIA round (Task 8's review, I2): their
    # rows 2-7 are the frame kernel's, read through the PIA, so with no PIA
    # on the XL's $FF bus every turn frame from 14 s shows ZERO PAGE BAD,
    # STACK BAD and banks 2 and 3 NO RAM beside ANY KEY=GO ON. A known gap
    # from Task 8's fix round (deterministic, Task 9's RED) until Task 9's
    # call C9 (the turns' rows 2-7 and 10-14 blank): it passes since. (No
    # twin here: the 130XE's and the 400/800's varying bus showed it at
    # random, np-out-*'s comment; Task 9's np-turn-rows-xe is the 130XE's)
    'np-turns-rows-xl': ('diag-cart-8mbit.car', XL3 + ['--nopia'] + NOPICK,
                         [never(r'(ZERO PAGE|STACK) +BAD', 60),
                          never(r'BANK [23] \$[0-9A-F]{4}-\$[0-9A-F]{4}  (OK|BAD|NO RAM)', 60)]),
    # a fresh key goes on with bank 1 proved (R31), the PIA out; with the
    # zero page bad (S $FF) never, at either press (a cover: v0.16.10's gate
    # refused both). The XL/XE's hand-over in a bad-PIA round: np-a1-real-key-*
    'np-out-key': ('diag-cart-8mbit.car', BUS800 + ['--nopia', '--kb', f'21:{T_NP}:0.3'] + NOPICK,
                   [handed(T_NP, T_NP + 1)]),
    'np-out-zp-key': ('diag-cart-8mbit.car', BUS800 + ['--nopia', '--stuck', '0000-0100:4:1',
                                                       '--kb', '21:20:0.3,21:60:0.3'] + NOPICK,
                      [('out', '!hand-over at', 90)]),
    # the PIA letting go in a round that began with it good (A0 at 1 from 6
    # s: the round's probe and stage A passed it, bank 2's D4 stuck): the
    # console bank's probe at the fault's phrase (13.11 s) fails, the phrase
    # is dropped and the round goes on in NOPIABK from its start (its tune
    # 13.11-24.38 s, measured: the PIA's code, stage A having passed it,
    # then its words and the turns), where a key at 16 s goes on (bank 1
    # proved by the round's RAM test); with the zero page bad never (a
    # cover). (The plan's 30 s falls in the turns, where no key went on
    # until the flow-first plan's Task 9: np-turn-key*.) No XL twin: the console bank's
    # drop is the same code on both machines; the XL/XE's PIA letting go
    # mid-round, then a key in the bad-PIA round, is go-pia-late-key-xl
    # (Since the flow-first plan's Task 13 the show bank's tick asks the PIA
    # every frame, before the sticks: it fails at 6.00 s, and NOPIABK takes
    # the rest of the round from there, ruling I-N1: measured, 13.11 s before)
    'np-die-ram': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--piaa0', '1', '--piaaat', '6',
                                           '--kb', '21:16:0.3'] + NOPICK,
                   [('fn', 7, enters(6, 0.1, 'NOPIABK')), handed(16, 17)]),
    'np-die-zp': ('diag-cart-8mbit.car', ['--stuck', '0000-0100:4:1', '--piaa0', '1', '--piaaat', '6',
                                          '--kb', '21:16:0.3'] + NOPICK,
                  [('out', '!hand-over at', 60)]),
    # the ledger's carry S2: A1 at 0 from power-on on a real 6520's reset
    # (its port B latch 0), then a key in the bad-PIA round and the
    # hand-over: no pin of port B moves and no control register breaks the
    # rules from power-on through the dead test, the hand-over and the
    # suite's boot (its own P_PIAF: Task 7), on the XL and the 130XE
    **{f'np-a1-real-key-{m}': ('diag-cart-8mbit.car',
                               mach + ['--piaa1', '0', '--piareset', 'real', '--ctllog',
                                       '--kb', f'21:{T_NP}:0.3'] + NOPICK,
                               [handed(T_NP, T_NP + 1), pb_safe(0, T_NP + 30),
                                carttest.ctl_safe(0, T_NP + 30)])
       for m, mach in (('xl', XL3), ('xe', XE3))},
    # Task 6's review, M6: with the PIA bad S is $FF for any bank 1 fault,
    # so one stuck bit read as NO RAM: row 5 says NOT PROVED, never NO RAM,
    # and row 22 KEYS B1 (nothing goes on without bank 1; NO RAM's keys only
    # where every bank reads $FF, which with the PIA bad can't be read), on
    # the results screen; with no PIA and no RAM the same (S $FF alone).
    # (offturn_never: NOPIABK's screens, not the turns' that follow it,
    # whose rows 2-7 still read the store through the PIA until the
    # flow-first plan's Task 9 blanks them: its call C9)
    **{f'np-b1np{t}': ('diag-cart-8mbit.car', m + NOPICK,
                       [(T_NP, NPB1NP), never(re.escape('BANK 1 $0000-$3FFF  NO RAM'), 60),
                        ever(keysrow(K3B1), T_NP), never(keysrow(K3NORAM), 60)])
       for t, m in (('', ['--piaa0', '0'] + B1BAD), ('-xl', XL3 + ['--piaa0', '0'] + B1BAD),
                    ('-none', BUS800 + ['--nopia', '--ram', '0']))},
    # the serial console's lines in a bad-PIA round (the console bank's
    # bad-PIA way): the RAM line by S alone (C18), stage A's rows with bank 1
    # proved (with its phrase, as a PIA-good round's fault: ruling R35), the
    # verdict; never the PIA-good round's RAM PASS or NO RAM. (No XL twin:
    # the console bank's lines are the same code on both machines, and the
    # XL's RAM rows are np-out-xl's and np-a1-*-xl's)
    'np-serial-good': ('diag-cart-8mbit.car', ['--piaa1', '0'] + NOPICK,
                       [('out', 'serial: ' + NPRAM, 30),
                        ('out', 'serial: ANTIC OK  GTIA OK  POKEY OK  PIA BAD', 30),
                        ('out', 'serial: DEAD TEST -- FAULT', 30),
                        ('out', '!serial: RAM PASS', 30)]),
    'np-serial-none': ('diag-cart-8mbit.car', BUS800 + ['--nopia', '--ram', '0'] + NOPICK,
                       [('out', 'serial: ' + NPRAMNP, 30), ('out', 'serial: ' + MANYLINE, 30),
                        ('out', '!serial: NO RAM', 30)]),
    # re-review R5: no state in the bad PIA over whole rounds with their
    # turns: from 5 s (the round's first P_PIAF and stage B's set-up before)
    # the only writes to it are P_PIAF's (the console bank's, the show bank's
    # spk_n, each turn's per frame and row 20 and 22's, the PIA turn's, the
    # speech bank's); with a key in OD8's line (on to the suite: judged to
    # the hand-over), the same
    **{f'np-nostate{x}': ('diag-cart-8mbit.car', m + ['--piaa1', '0'] + PIALOG + NOPICK,
                          [pia_writes(5, 150, 'P_PIAF')])
       for x, m in (('', []), ('-xl', XL3))},
    'np-turn-key-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--kb', '21:60:0.3'],
                          [('out', '!hand-over at', 90)]),
    # NOPIABK's own results, the PIA the only bad part, hold about 6 s (task
    # MR, ruling MR-3: Mike's "About 6 s"; NPHOLD_S), then the turns; on
    # both machines (RED on 29712c5: 3.61 s)
    **{f'np-hold{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0'] + NOPICK,
                       [stay('NOPIABK', *NPHOLD_S, 9)])
       for x, m in (('', []), ('-xl', XL3))},
    # the fix round's M-a ruling (I1 of Task 9's review): a 6520 whose
    # direction registers read $FF after a real reset (--piadead --piareset
    # real: its latch 0, DDRB 0), the RAM good. P_PIAF's bad way put the
    # untrusted $FF it read back into DDRB, every port B pin low at 0.000 s
    # (the OS ROM out, BASIC and the self-test in), and the ROM phase's
    # machine test then read RAM where the OS was: every bad-PIA round named
    # a good XL OS BAD BIT 0, and Task 9's per-frame probe flickered PB0, PB1
    # and PB7 every frame (6,745 pin changes in 60 s). Now the bad way writes
    # back nothing it read: port B's pins safe all through (pb_safe), never
    # BAD BIT 0 on an OS line, the OS named right (OS $C000 REV 3 PASS).
    # On the XL and the 130XE (port B is their MMU; a 400/800's is the
    # sticks)
    **{f'np-piadead-real-{m}': ('diag-cart-8mbit.car',
                                mach + ['--piadead', '--piareset', 'real'] + NOPICK,
                                [pb_safe(0, 60), never(r'^ ?\d+\|OS \$[0-9A-F]{4} +BAD BIT 0', 60),
                                 ('out', '!BAD BIT 0', 60),
                                 ever(re.escape(line('OS $C000', 'REV 3', 'PASS')), 60)])
       for m, mach in (('xl', XL3), ('xe', XE3))},
    # The flow-first plan's Task P1 (the coordinator's ruling P1, Task 9's
    # re-review 2): P_PIAF's ok way puts back what its step 1 read, the
    # store (DDRB, at pf_d) or PBCTL (at pf_r), and read once, one misread
    # there was written back as the truth for the rest of the round. Now
    # step 1 reads each twice and a difference takes the bad way, nothing
    # written yet (rulings M-a, I-N1: the rest of the round a bad-PIA
    # round). The misread at the round's first probe after the RAM test,
    # with bank 1 proved (it decides the whole round): the console bank's
    # round-start probe (cb_pr) until the flow-first plan's Task 14, whose
    # stage A sample of the held inputs (SPKBK2's s2_hd, its P_PIAF at
    # S2_HA, 3 ms before cb_pr) now asks first and on its bad way sends the
    # round to NOPIABK the same way (I-N1); pinned there (glitched),
    # --piaglitch 2:store / 2:ctl:
    # - store: bank 2's D4 stuck (--stuck 2:5:0, its mask $10) and the store
    #   read $00: 2b78aab put the $00 back, BANK 2 OK and DEAD TEST -- PASS
    #   all round. Now NOPIABK from that probe (its rows: NOT CHECKED
    #   (PIA)), never PASS, never BANK 2 OK, and the next round's own FAULT
    #   with BANK 2 BAD;
    # - ctl: the RAM good and PBCTL's bit 2 read set: 2b78aab took pf_c's
    #   way (PBCTL $00, the store overwritten by the test) and put the
    #   misread back, $D301 then port B: BANK 2 NO RAM all round. Now NOPIABK
    #   from that probe, never a bank row NO RAM or BAD, the next round's
    #   own PASS; on the XL port B's pins safe from that probe to 18 s
    #   (pb_safe: $D301 left at port B is the MMU there; a cover, 2b78aab
    #   wrote nothing to it either; not to the next round, whose stage A's
    #   machine test switches PB0, as every PIA-good XL round's, and which
    #   2b78aab reached at 18.2 s).
    # The same misread at the console bank's cb_pr (-cb: Task 14's review
    # M2, its case kept: s2_hd's probe passed, cb_pr's 3 ms on fails),
    # --piaglitch 1.5 ms after s2_hd's read (measured: 2.172 s and 2.175 s,
    # store; 2.105 s, 2.108 s, ctl; on XL3 3.006 s, 3.009 s; 2.939 s, 2.942 s).
    # Since the flow-first plan's Task 16 stage A's 16 reads put s2_hd's
    # probe and cb_pr SA16 (SA16XL) later (measured: s2_hd 4.792 s, store,
    # 4.725 s, ctl; XL3 6.210 s, 6.144 s), and the next round SA16 later
    # again: its g1, the -cb misread and r2 moved by those
    **{f'np-glitch-{k}{c}{x}': ('diag-cart-8mbit.car',
                                mach + stuck + ['--piaglitch', f'{at}:{k}'] + NOPICK,
                                [glitched(what, sym, site, at, g1),
                                 ('fn', g1 + 0.5, enters(2, g1 - 1.5, 'NOPIABK')),
                                 (g1, g1 + 3, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                                 (g1, g1 + 3, 'BANK 3 $8000-$9FFF  NOT CHECKED (PIA)'),
                                 *never_k, rounds(1, r2 + 3),
                                 (r2, r2 + 3, after), (r2, r2 + 3, verdict)]
                                + ([pb_safe(2.9 + SA16XL, 18 + SA16XL)] if x and k == 'ctl' else []))
       for x, mach, g1, r2, cb in (('', [], 2.5 + SA16, 47.0,      # (s2_hd's reads
                                    {'store': 4.7935, 'ctl': 4.7265}),         # 4.792, 4.725 s)
                                   ('-xl', XL3, 3.3 + SA16XL, 57.0,
                                    {'store': 3.0075 + SA16XL, 'ctl': 2.9405 + SA16XL}))
       # (r2, Task 9b: the next round from 44.25-44.32 s, 52.45-52.82 s on XL3, its rows from
       # 49.5 s and 59.0-59.5 s, measured: Task PO's speaker passes and the three-ways looks;
       # 41 + 2 SA16 and 48 + 2 SA16XL before)
       for k, stuck, what, never_k, after, verdict in (
           ('store', ['--stuck', '2:5:0'], 'DDRB read $00 (holds $10)',
            [never('DEAD TEST -- PASS', 70), never(r'BANK 2 \$4000-\$7FFF  OK', 70)],
            'BANK 2 $4000-$7FFF  BAD', 'DEAD TEST -- FAULT'),
           ('ctl', [], 'PBCTL read $3C (holds $38)',
            [never(r'^ ?\d+\|BANK [123] \$[0-9A-F]{4}-\$[0-9A-F]{4}  (NO RAM|BAD)', 70)],
            'BANK 2 $4000-$7FFF  OK', 'DEAD TEST -- PASS'))
       for c, sym, site, at in (('', 'SPKBK2', 'S2_HA', 2), ('-cb', 'CONBK', 'CB_PR', cb[k]))},
    # A1 at 0 or 1 from power-on with no RAM (FX12; the folded
    # rid-pia-a1-noram*, Task 6's known gaps): the round comes round, the
    # PIA's line shows and is heard every round: on a 400/800's varying bus
    # (BUS800), the XL's and the 130XE's (--floatnoise: the core's empty
    # read), and the simulator's default bus (the address's high byte: -def,
    # -def-xl); A1 at 1 on BUS800 and the XL (np-a1h-noram*)
    **{f'np-a1{h}-noram{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--piaa1', v],
                              [rounds(2, 300), ever(re.escape(PIALINE), 300)])
       for h, v, x, m in (('', '0', '', BUS800), ('', '0', '-xl', XL3 + ['--floatnoise']),
                          ('', '0', '-xe', XE3 + ['--floatnoise']), ('', '0', '-def', []),
                          ('', '0', '-def-xl', XL3), ('h', '1', '', BUS800),
                          ('h', '1', '-xl', XL3 + ['--floatnoise']))},
    # the PIA last (call C4): its turn, the round's last, plays the PIA's
    # code on a fault (signals.txt's row 26 without its pauses: doom, the
    # marker, four long, one short, the closer), on POKEY's voice 1 and the
    # console speaker at once, every length counted (within 2 frames of the
    # file's, the quiet after each too), after its line's ~1.5 s; the round's
    # results before it play none (the PIA its only bad part). Measured on
    # Task 9's build: the 400/800's code 34.24-45.11 s (the turn from
    # 32.67 s), the XL's 39.46-50.34 s, with no RAM 39.56-50.44 s (the
    # round's own bank 1 code at 2.0-8.1 s, voice 1 only). Task MR (the
    # round's results held 6 s, not 3.6: ruling MR-3) moved the RAM-good
    # ones 2.4 s later, their windows with them (bench 1 cut the closer
    # off at 45.0 and 50.5 s): the code from 36.64 s and 41.87 s, measured
    # (the PIA's turn from 35.08 s and 40.30 s); the no-RAM one unchanged.
    # Kokoro's words (task HW): the no-RAM round speaks before its turns
    # ("check the power supply", then "bank one bad": 0.59 s shorter than
    # espeak's), so its code is 0.60 s sooner, 38.96-49.84 s
    # (measured; the PIA's turn from 37.39 s), its window with it; the
    # RAM-good ones speak nothing before it: 36.64 s and 41.90 s, measured
    # the crumbs in a bad-PIA round: the round's (the PIA's probe, the held
    # inputs' POKEY and GTIA probes: Task 14, the RAM test, stage A's chips,
    # NOPIABK's probes), then the turns', the PIA's
    # last (measured: 32.67 s on a 400/800, 37.9 s on the XL; with no RAM
    # 38.0 s, 37.39 s with Kokoro's words; the RAM-good ones 35.08 s and
    # 40.30 s since task MR, the
    # round's results held 6 s, ruling MR-3: still before 45 s). Covers:
    # the PIA's turn painted its crumb last before Task 9
    # too (on BASE the 400/800's and the no-RAM ones pass; the XL's PIA turn
    # came after 45 s, behind NOPIABK's 12 s of code)
    **{f'crumb-order-np{x}': ('diag-cart-8mbit.car', m + NOPICK,
                              [('fn', 45, crumbs(0, 45, parts))])
       for x, m, parts in (
           ('', ['--piaa0', '0'], ['PIA', 'POKEY', 'GTIA', 'RAM', 'ANTIC', 'GTIA', 'POKEY']),
           ('-xl', XL3 + ['--piaa0', '0'], ['PIA', 'POKEY', 'GTIA', 'RAM', 'ANTIC', 'GTIA',
                                           'POKEY']),
           ('-noram', ['--ram', '0', '--piaa0', '0'], ['PIA', 'POKEY', 'GTIA', 'RAM', 'POKEY']))},

    # the show bank: each row's line chosen by the display-list pointer,
    # bit boxes (player 0 written directly: GRAFP0 $D00D), the verdict,
    # START to go on from a fault
    # (a pass: 14.96 s from the results' first frame to the next round
    # (the flow-first plan's Task 2: it was the suite's start; main.asm's
    # round, DEADBK, the RAM test again), 13.75 s of them on the screen:
    # 2.46-3.45 s with the charge, off while "dead
    # test pass" is spoken (3.45-4.66 s), 4.66-17.35 s the hold, show.asm's
    # spdone; the console bank sends the pass's nine lines first, 2.11-2.46
    # s, the screen off. On the XL/XE (XL3) the charge 3.19-4.19 s, the
    # hold 5.39-18.09 s, the console 2.94-3.19 s. Then the next round, no
    # hand-over: the RAM test's title screen (17.35-18.61 s; the results
    # gone), and the pass again from 19.81 s (its charge to 20.80 s).
    # Measured with Kokoro's words (task HW): "dead test" 0.10 s shorter
    # than espeak's, so the words' dark spell 1.21 s (1.30) and everything
    # after it 0.09 s sooner; the hold, spdone's frames, 12.69 s as before
    # (14.98 s in all, 4.74-17.44 s and 5.49-18.19 s with espeak's; the
    # screen's 13.68 s the same).
    # Measured on D3's build: stage A's second reads (FX7, Task 4) +0.26
    # s on the 400/800 and +0.50 s on the XL/XE, then FX8 (Task 3) a frame
    # less; before D3 2.22-3.20 s, 4.51-17.20 s, 1.87-2.22 s. Before 0.16's
    # Task 6 the show bank was in at 1.87 s: 15.00 s and 13.69 s. Older
    # builds: the 6 s hold 7.31 s and 6.00 s, the suite at 9.18 s; with
    # none 1.00 s on the screen, the suite at 4.17 s. shown() counts both.
    # Since the flow-first plan's Task 16 every round's stage A is SA16
    # longer: the show bank from 5.08 s, the next round at 20.04 s, its pass
    # from 25.05 s, its look 2 x SA16 later and as wide as before, 1.5 s;
    # the show's own times the same. Task PO: "dead test pass" on POKEY,
    # then on the speaker, inside the 14.96 s, which stays, the hold's
    # parts 0.30 s shorter; the results on the screen 12.54 s, measured, 1.2
    # s less: the speaker's pass, the screen dark)
    'show-pass': ('diag-cart-8mbit.car', [],
                  [(T_A, 'BANK 1 $0000-$3FFF  OK'), (T_A, 'BANK 2 $4000-$7FFF  OK'),
                   (T_A, 'BANK 3 $8000-$9FFF  OK'), (T_A, 'ZERO PAGE  OK'), (T_A, 'STACK      OK'),
                   (T_A, 'DEAD TEST -- PASS'), (16 + SA16, 16.5 + SA16, 'DEAD TEST -- PASS'),
                   shown(12.52, 12.57, 14.96, 18 + SA16, end=DEADBK),
                   (17.5 + SA16, 18.5 + SA16, '!DEAD TEST -- PASS'),
                   (19.5 + 2 * SA16, 21 + 2 * SA16, 'DEAD TEST -- PASS'),
                   ('out', '!hand-over at', 23 + 2 * SA16)]),
    # a good machine's stage A on time with its second reads in (FX7, D3
    # Task 4; the plan's Review Focus 3): stage A's bank from 1.26 s to
    # 2.10 s on the 48K 400/800 (the console bank's switch in), to 2.94 s
    # on the XL/XE (2.45 s and 3.19 s the show bank's start; before FX7
    # 1.85 s and 2.45 s); then the pass's 15 s (show-pass) and, since the
    # flow-first plan's Task 2, the next round: on by GO8M's key in the
    # hold, at T_GO. (Before Task 2 the pass went on by itself: the
    # hand-over at 17.44 s and 18.19 s; FX7 made 17.19 s and 17.70 s
    # 17.45 s and 18.20 s, +0.26 s and +0.50 s; FX8, Task 3, a frame less;
    # the 16K 400/800's 17.39 s is 17.64 s). The flow-first plan's Task 16:
    # stage A's 16 reads a chip end it at 4.73 s and 6.14 s (SA16, SA16XL
    # later, measured), the results on the T_A and T_AXL screens; GO8M's
    # key still in the hold (7.28-20.04 s, 8.60-21.36 s)
    **{f'stagea-time{x}': ('diag-cart-8mbit.car', m + GO8M,
                           [(ta, 'DEAD TEST -- PASS'), ('fn', ta, enters(t, 0.1, 'CONBK')),
                            handed(T_GO, T_GO + 0.05)])
       for x, m, t, ta in (('', [], 2.05 + SA16, T_A), ('-xl', XL3, 2.89 + SA16XL, T_AXL))},
    'show-b2d4': ('diag-cart-8mbit.car', ['--stuck', '2:5:0'],
                  [(T_A, 'BANK 2 $4000-$7FFF  BAD'), (T_A, 'DEAD TEST -- FAULT'),
                   (T_A, '22|' + K3GO), (T_A, '23|' + K3TF),
                   ('ev', 2 + SA16, 6 + SA16, 0xD00D, 0x10, 'min', 1), (30, '!0|RAM TEST  ')]),
    'show-b2d4-start': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--con', 'START:10'],
                        [(T_A, 'DEAD TEST -- FAULT'), (45, '#400/800#')]),
    # PACTL bit 1 (the ROM phase's flag when the RAM failed) is never written set
    # while the fault waits, START or not: no PACTL value with bit 1 set, 0-58 s;
    # with no RAM anywhere, until the ROM phase sets it (7.5 s). START at 4 s
    # (the show bank waits: before the fault is spoken) and at 10 s (in the
    # ROM phase): never goes on
    'go-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'START:4,START:10'],
                 [(4, '22|NO RAM\n23|' + K3TF), (60, '!0|RAM TEST  ')] + nobit1(0, 7)),
    'go-hole1': ('diag-cart-8mbit.car', ['--hole', '0000-4000', '--con', 'START:10'],
                 [(T_A, 'BANK 1 $0000-$3FFF  NO RAM'), (60, '!0|RAM TEST  ')] + nobit1(0, 58)),
    'go-b2d4-key': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--kb', '21:10'],
                    [(T_A, 'DEAD TEST -- FAULT'), (45, '#400/800#')]),
    'go-b2d4-held': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--kb', '3F:0:999'],   # (the key
                     [(round(T_A + T_LOOK2, 2), 'DEAD TEST -- FAULT'), (45, '!0|RAM TEST  ')]),   # held:
    # s2_hd's second look, T_LOOK2 (the show at 6.70 s, its text by 7.0 s, measured: Task 9b)
    # the round loops for every case (the flow-first plan's Task 2; Mike:
    # "pia a1 0/1 at 30 goes undetected ... This is why a looping burnin is
    # needed"): every round runs the RAM test again (main.asm's round, its
    # first dead bank: rounds()), stage A where a page passed, the console
    # bank's lines and the show (or SPKBK), then the next round. A good
    # machine never goes on by itself: its pass is held 15 s each round, row
    # 22 says the keys (C14), and it loops until a fresh press (go-pass-key:
    # a key in the first round's hold goes on at once). With no RAM, with a
    # RAM fault: round after round, never on. A fault that starts late shows
    # on a later round: bank 2 D4 wrong on every read from 30 s (--flaky's
    # FROM), the PIA's A0 at 0 from 30 s (the round's PIA probe): never a
    # hand-over (the suite's RAM summary would name the PIA too: FX5). The
    # rounds' times, DEADBK to DEADBK (sim.py's cartridge: line), measured
    # on this build: a pass 17.35 s on the 48K 400/800, 18.09 s on the
    # XL/XE (XL3) (the RAM test, stage A and the console bank 2.46 s and
    # 3.19 s, then the show's 14.89 s: show-pass); no RAM 49.48 s and
    # 55.65 s (the code, its words and the ROM phase's turns); bank 2 D4
    # 17.70 s and 18.45 s (the code, its words, the ~2 s quiet) (Kokoro's
    # words, task HW; espeak's: 17.44, 18.19, 49.69, 55.82, 17.84 and
    # 18.57 s); POKEY out
    # (--nopokey: SPKBK's round) 18.13 s and 18.99 s. Each with its XL/XE
    # twin
    **{f'loop-good{x}': ('diag-cart-8mbit.car', m,
                         [rounds(2, 60), ('out', '!hand-over at', 60), (ta, K3GO)])
       for x, m, ta in (('', [], T_A), ('-xl', XL3, T_AXL))},
    **{f'loop-noram{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'], [rounds(2, 150)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'loop-b2d4{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0'],
                         [rounds(2, 90), ('out', '!hand-over at', 90)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'loop-late-b2{x}': ('diag-cart-8mbit.car', m + ['--flaky', '2:5:1:30'],
                            [(ta, 'BANK 2 $4000-$7FFF  OK'),
                             ever(re.escape('BANK 2 $4000-$7FFF  BAD'), 120),
                             ('out', '!hand-over at', 120)])
       for x, m, ta in (('', [], T_A), ('-xl', XL3, T_AXL))},
    **{f'loop-late-a0{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0', '--piaaat', '30'],
                            [ever('PIA BAD', 120), ('out', '!hand-over at', 120)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'go-pass-key{x}': ('diag-cart-8mbit.car', m + ['--kb', '21:10:0.2'], [handed(10, 11)])
       # (10 s, Task 9b: XL3's "dead test pass" on the speaker, Task PO, plays 8.11-9.32 s, and
       # a key inside a word stops it, C7, not a go-on: the hand-over never at 9 s; 10 s is past
       # it, in the hold on both machines)
       for x, m in (('', []), ('-xl', XL3))},
    # the breadcrumbs (the flow-first plan's Task 3; Mike: "It could change
    # the screen color for each test then if it gets stuck we know where
    # better"): each test paints the border with its part's crumb as it
    # starts (src/common/signals.txt's part rows, CRUMB_<PART>), and a
    # result's status or a code's flash takes it back. A good machine's
    # first round: the PIA's probe (main.asm's round: P_PIAF, the flow-first
    # plan's Task 6, before anything is stored in the PIA; stage A's own
    # PIA check, ch_pia, is gone: C4), the RAM test (stage B), stage A's OS
    # reads, its ANTIC, GTIA and POKEY checks, then the show bank's probes
    # (POKEY again: sim.py logs a write that changes the register, so the
    # one POKEY here is stage A's and the probes' both; the pass's words
    # painted a second until ruling F9, the flow-first plan's Task 4: now
    # none, pass-nocrumb). With no RAM: the PIA's probe, the RAM test,
    # the show bank's probes, then the ROM phase: the machine test and the
    # OS turns (OS), ANTIC's, GTIA's, POKEY's and the PIA's turns (the
    # words between them POKEY). The CPU stopped at stage B's first
    # instruction (sim.py's --cpustop @SBBEG: a RAM test that hangs): the
    # border keeps RAM's crumb. Task 9 changed the order again (the PIA's
    # verdict last); Task 14 puts the round's sample of the held inputs
    # after the PIA's probe, before the RAM test: POKEY's probes, then
    # GTIA's (main.asm's rd_in; RED on BASE). Each with its XL/XE twin.
    # Stage A's ANTIC check after its 16 reads a chip (the flow-first plan's
    # Task 16): at 4.59 s and 6.01 s, measured (6 s and more: + SA16)
    **{f'crumb-order{x}': ('diag-cart-8mbit.car', m,
                           [('fn', 6 + d, crumbs(0, 6 + d, ['PIA', 'POKEY', 'GTIA', 'RAM', 'OS',
                                                            'ANTIC', 'GTIA', 'POKEY']))])
       for x, m, d in (('', [], SA16), ('-xl', XL3, SA16XL))},
    **{f'crumb-order-noram{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'],
                                 [('fn', t, crumbs(0, t, ['PIA', 'POKEY', 'GTIA', 'RAM', 'POKEY']))])     # (63 s: the XL's PIA
    # turn's crumb at 60.89 s, measured, Task 9b: Task PO's speaker passes, the looks)
       for x, m, t in (('', [], 60), ('-xl', XL3, 63))},
    **{f'crumb-stop-ram{x}': ('diag-cart-8mbit.car', m + ['--cpustop', '@SBBEG'],
                              [('ev', 0, 5, 0xD01A, CRUMB_RAM, 'min', 1),
                               ('fn', 5, last_colbk(CRUMB_RAM))])
       for x, m in (('', []), ('-xl', XL3))},
    # a pass paints no crumb (ruling F9: the pass's words, "dead test pass",
    # painted POKEY's, $44, next to the fault red, for 1-2 s each round):
    # green from the charge to the next round's first crumb, its PIA probe's
    # (17.35 s; 18.09 s on the XL/XE; 17.44 s and 18.19 s with espeak's
    # words; the RAM crumb's until the flow-first plan's Task 14, whose
    # round-start sample of the held inputs paints POKEY's and GTIA's between
    # them, at 17.42 s and 18.15 s: the next round's tests, not the pass's)
    **{f'pass-nocrumb{x}': ('diag-cart-8mbit.car', m, [passcrumb('POKEY', 20 + d)])
       for x, m, d in (('', [], SA16), ('-xl', XL3, SA16XL))},    # (Task 16: the next
                                                                  # round at 20.04 s, 21.36 s)
    # the hand-over with no OS ROM routine (Mike, 2026-11-27: with the $E000
    # chip out a key after the dead test gave a black screen and a halt;
    # "don't use the roms use your own routines"): an OS chip out, a real
    # 800's varying bus where it was, RAM in, and a key goes on from the
    # dead test's fault to the full diag: its first screen readable (its own
    # font: sim.py shows a font in an empty socket as '?'), and test 1's
    # line for the chip, UNSTABLE (read twice, differently: 0.16's Task 5;
    # UNKNOWN before, named from its first read); and after the
    # hand-over no instruction fetched from ROM (sim.py's --romtrap: the
    # OS's cold start at $F125 was one). A good XL/XE: the menu reached
    # (the tests answered, --auto), no romtrap: either. The long memory
    # test from the cartridge's menu (9, as disktest.py's mem), on an XL/XE
    # and on a 400/800 with the $E000 chip out (its first VBI went through
    # the OS's NMI handler, in that chip): its clock keeps time, polled
    # from VCOUNT (clock()), no NMI through the ROM. Every text character
    # on the screen is the suite's font's (sim.py's --font, build/sfont.bin:
    # no font: line). Measured 2026-11-27: the hand-over at 17.4 s (a pass,
    # its 15 s hold), the memory test from about 62 s (test 1, then the
    # menu), a pass about 45 s on the XL/XE
    'go-noE000': ('diag-cart-8mbit.car', ['--nochip', 'E000', '--emptyread', 'noise',
                                          '--romtrap', '--kb', '21:10', *SFONT],
                  [(4, 'DEAD TEST -- FAULT'), (45, '#400/800#'),
                   ever(r'^ \d\|OS \$E000   unstable', 100), ('out', 'hand-over at', 12),
                   ('out', '!romtrap:', 100), ('out', '!font:', 100)]),
    'go-noD800': ('diag-cart-8mbit.car', ['--nochip', 'D800', '--emptyread', 'noise',
                                          '--romtrap', '--kb', '21:10', *SFONT],
                  [(T_A, 'DEAD TEST -- FAULT'), (45, '#400/800#'),   # (Task 16:
                   # $D800's passes end at its first, the $E000 and $F000 chips' 16 reads
                   # each: the show from 4.09 s, measured)
                   ever(r'^ \d\|OS \$D800   unstable', 100), ('out', 'hand-over at', 12),
                   ('out', '!romtrap:', 100), ('out', '!font:', 100)]),
    'go-xl-romtrap': ('diag-cart-8mbit.car', ['--xl', '--romtrap', '--auto', *SFONT, *GO8M],
                      [(40, '#xl/xe#'), (140, 'SPACE/START/]=RUN'),   # (the menu's row
                       # since the three-ways plan: Task 9b)
                       ('out', 'hand-over at', 19), ('out', '!romtrap:', 140),
                       ('out', '!font:', 140)]),
    'memtest-romtrap': ('diag-cart-8mbit.car', ['--xl', '--auto', '--walk', '9', '--romtrap',
                                                *SFONT, *GO8M],
                        [clock(MEMT), ('out', 'hand-over at', 19), ('out', '!romtrap:', MEMT),
                         ('out', '!font:', MEMT)]),
    'memtest-noE000': ('diag-cart-8mbit.car', ['--nochip', 'E000', '--emptyread', 'noise',
                                               '--kb', '21:10', '--auto', '--walk', '9',
                                               '--romtrap', *SFONT],
                       [clock(MEMT8), ('out', 'hand-over at', 12), ('out', '!romtrap:', MEMT8),
                        ('out', '!font:', MEMT8)]),
    # the machine, the suite's (boot.asm's entry) and stage A's alike, by
    # what an XL/XE is: PB0 switches its OS ROM out (common/machtest.asm,
    # the coordinator's ruling R11), not by what $C000 reads. Mike's 800
    # with the $E000 chip in the math socket (steady ROM at $C000) is a
    # 400/800: stage A's three chip lines, FOUND: 400/800, and port B never
    # switched as an XL/XE's after the hand-over (underos's $FE, xesel's
    # $E3, test 1's self-test $7F: the joystick ports driven otherwise).
    # An 800XL with a flaky OS bit at $C000 (its ROM unsteady there) is an
    # XL/XE: stage A's one line and FOUND: XL/XE. A 16K 600XL (nothing
    # under the OS: sim.py reads $FF there, the pull-ups) is one too. Each
    # with the hand-over seen and no romtrap:, and stage A's other lines
    # right (it puts DDRB back with the direction registers selected, as
    # stage B left them). (d652eba's $C000 test took the first for an
    # XL/XE, the second for a 400/800.)
    'go-board-mike': ('diag-cart-8mbit.car', ['--sockets', 'D=E,E=FP,F=F', '--emptyread', 'noise',
                                              '--fight', 'flaky', '--kb', '21:10,21:21',
                                              '--romtrap', *SFONT],
                      [(4, 'DEAD TEST -- FAULT'), (4, 'OS $F000'), (4, '!OS XL/XE'),
                       (4, 'BANK 2 $4000-$7FFF  OK'), (4, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'),
                       (45, '#400/800#'), (45, '!#xl/xe#'),
                       ('ev', 12, 60, 0xD301, 0xFE, 'max', 0),
                       ('ev', 12, 60, 0xD301, 0xE3, 'max', 0),
                       ('ev', 12, 60, 0xD301, 0x7F, 'max', 0),
                       ('out', 'hand-over at', 12), ('out', '!romtrap:', 60),
                       ('out', '!font:', 60)]),
    'go-xl-flaky': ('diag-cart-8mbit.car', ['--xl', '--romflaky', 'C000-C0FF:1',
                                            '--kb', '21:10,21:21', '--romtrap', *SFONT],
                    [(4, 'OS XL/XE'), (4, '!OS $F000'), (4, 'BANK 2 $4000-$7FFF  OK'),
                     (4, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'), (45, '#xl/xe#'),
                     (45, '!#400/800#'), ('out', 'hand-over at', 12),
                     ('out', '!romtrap:', 45), ('out', '!font:', 45)]),
    'go-600xl': ('diag-cart-8mbit.car', ['--xl', '--ram', '0x4000', '--romtrap', *SFONT, *GO8M],
                 [(T_AXL, 'OS XL/XE   REV 2'), (T_AXL, 'DEAD TEST -- PASS'),
                  (T_AXL, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'), (40, '#xl/xe#'),
                  (40, '!#400/800#'), ('out', 'hand-over at', 19),
                  ('out', '!romtrap:', 40), ('out', '!font:', 40)]),
    # (ruling R13) an XL/XE with a RAM data bit stuck under its OS (bank 4,
    # $C000-$FFFF: one bad chip of an XL's 64K puts it in every byte,
    # $F000-$F00F too): still an XL/XE (MACHTEST's step 1 takes a byte
    # whose $55 and $AA readings differ in 6 bits or more, 12 of 16), and
    # the fault reported as ever, bank 4 failed on the RAM test's summary
    # (the FOUND line's RAM says 48K, as before: boot.asm's size probe
    # counts the RAM under the OS only when an inverted byte sticks)
    'go-xl-badram': ('diag-cart-8mbit.car', ['--xl', '--stuck', '4:3:0', '--romtrap', *SFONT,
                                             *GO8M],
                     [(T_AXL, 'OS XL/XE   REV 2'), (T_AXL, 'DEAD TEST -- PASS'),
                      (40, '#xl/xe#'), (40, '!#400/800#'),
                      ever(r'^\d\d\|7 BANK 4 \$C000-\$FFFF +fail', 60),
                      ('out', 'hand-over at', 19), ('out', '!romtrap:', 60),
                      ('out', '!font:', 60)]),
    'show-16k': ('diag-cart-8mbit.car', ['--ram', '0x4000'],
                 [(T_A, 'BANK 2 $4000-$7FFF  NO RAM'), (T_A, 'BANK 3 $8000-$9FFF  NO RAM'),
                  (T_A, 'DEAD TEST -- PASS')]),
    'show-8k': ('diag-cart-8mbit.car', ['--ram', '0x2000'],
                [(T_A, 'BANK 1 $0000-$1FFF  OK'), (T_A, 'BANK 2 $4000-$7FFF  NO RAM'),
                 (T_A, 'OS $E000   REV B NTSC'), (T_A, 'DEAD TEST -- PASS')]),
    'show-hole2': ('diag-cart-8mbit.car', ['--hole', '2000-4000'],
                   [(T_A, 'BANK 1 $0000-$3FFF  NO RAM'), (T_A, 'DEAD TEST -- FAULT')]),
    'show-noram': ('diag-cart-8mbit.car', ['--ram', '0'],
                   [(4, 'BANK 1 $0000-$3FFF  NO RAM'), (4, 'ZERO PAGE  BAD'),
                    (4, 'STACK      BAD'), (4, 'DEAD TEST -- FAULT')]),
    'show-std': ('diag-deadtest.car', ['--stuck', '2:5:0'],
                 [(4, 'BANK 2 $4000-$7FFF  BAD'), (4, 'DEAD TEST -- FAULT'), (20, '!0|RAM TEST  ')]),
    'show-mixed': ('diag-cart-8mbit.car', ['--hole', '0000-4000', '--stuck', '2:5:0',
                                           '--hole', '8000-A000'],
                   [(4, 'BANK 1 $0000-$3FFF  NO RAM'), (4, 'BANK 2 $4000-$7FFF  BAD'),
                    (4, 'BANK 3 $8000-$9FFF  NO RAM'), ('ev', 2, 6, 0xD00D, 0x10, 'min', 1)]),

    # the beep codes, each against its code's notes in src/common/signals.txt
    # (sig_notes; the signals' Task 14a, G11): bank 2, D4 (row 20, the dead
    # test's: doom, two long beeps, five short as four and one, the
    # closer), in the first round (round1: its window from the file, so a
    # --signals v16 build's shorter code is taken in whole too: the
    # signals' Task 15); a pass, the charge (row 3) from 2.45 s
    'beep-b2d4': ('diag-cart-8mbit.car', ['--stuck', '2:5:0'],
                  [notes(1, round1(20, **B2D4), sig_notes(20, 'dead', **B2D4))]),
    'beep-pass': ('diag-cart-8mbit.car', GO8M,     # (the charge from 5.08 s: Task 16, SA16)
                  [notes(1, 5 + SA16, sig_notes(3)), (40, FOUND48)]),
    # the closer and doom's quiet (the signals' Task 13; the design's G6,
    # rows 5 and 6; plan call P5): bank 2, D4's first round by voice 1's
    # notes (carttest.notes: each note's Hz from AUDF1 at AUDCTL bit 0's
    # clock, its length from AUDC1 on to off): doom (262, 262, 185 Hz),
    # two long (438), five short (888), then the closer at 1.2 s, played
    # at 15 kHz (show.asm's sk_ctl: AUDCTL $09, written before its AUDF1
    # and AUDC1, so the note starts at its pitch: AUDF 35, 218 Hz, the
    # file's closer15). The first round's notes (round1: the window from
    # the file; the words after the closer are no notes; the signals' Task
    # 15). beep-doomgap: 1.4 s of quiet
    # from doom's last note to the first long beep (1.42 s measured: a note
    # ends on the frame after its count runs out). Both against row 20's
    # notes in signals.txt (sig_notes: the signals' Task 14a). v0.16: the
    # closer 220 Hz for 0.6 s, 0.41 s of quiet after doom
    **{f'beep-closer{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0'],
                           [notes(1, round1(20, **B2D4), sig_notes(20, 'dead', **B2D4))])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'beep-doomgap{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0'],
                            [notegap(1, round1(20, **B2D4), 2,
                                     sig_notes(20, 'dead', **B2D4)[2][2])])
       for x, m in (('', []), ('-xl', XL3))},
    # the dead test's codes (the signals' Task 15: the design's rows 20-29,
    # G4-G6): each against its code's notes in signals.txt (sig_notes) in
    # the first round (round1: its window from the file), every note's Hz
    # and length and the quiet after it (notes(..., quiet=True)): in fours
    # (G5: 0.6 s after a four with more after it), 1.4 s between where and
    # what and before the closer (G6). The RAM: bank 2 D4 (two long, five
    # short as four and one), bank 3 D7 (three long, eight short as four
    # and four: the longest code, 18 positions), bank 1 with no RAM (one
    # long, no short: the closer at once), the zero page's bit D3 (bank 1
    # D3's code: ruling R78). The chips, each with the marker first (two
    # blips at 780 Hz, 0.4 s before the first long beep): an OS chip's
    # part (the 400/800's $E000 out: 3; an XL/XE's one chip, unstable: 1),
    # the PIA (its A0 at 1), POKEY (4 + 2 long, 1 short), ANTIC (VCOUNT
    # topping at 128: 4 + 3, 1), GTIA (4 + 3, 2). v0.16: no marker, the
    # counts straight (0.2 s between every two beeps), the OS 3 short for
    # any part, GTIA ANTIC's code, bank 1 with no RAM as D0. -xl twins of
    # b2d4, pokey, antic and gtia; code-pia runs on XL3 and code-pia-800 is
    # its 400/800 twin, code-os-xl is code-os-e's (an XL/XE has one OS
    # chip); b3d7, b1noram and zp have none: the RAM's tune logic is the
    # same code on both machines, walked on XL3 by code-b2d4-xl. The
    # others from 1 s; the PIA's two in its turn (PIACODE: the flow-first
    # plan's Task 9, call C4, the PIA last: the round's results play none,
    # the PIA's turn its code after its line, on voice 1 and the speaker,
    # from 39.46 s on the XL, 34.24 s on the 400/800, measured; before, the
    # round's tune from 0.755 s), NOPICK as before (sim.py's START at 1 s
    # would go on in the round's results)
    **{f'code-{c}{x}': ('diag-cart-8mbit.car', m + a,
                        [notes(PIACODE[c], round(PIACODE[c] + 1 + sig_span(r, 'dead'), 2),
                               sig_notes(r, 'dead', **k), quiet=True)
                         if c in PIACODE else
                         notes(1, round1(r, **k), sig_notes(r, 'dead', **k), quiet=True)])
       for c, a, r, k, twin in (('b2d4', ['--stuck', '2:5:0'], 20, B2D4, True),
                                ('b3d7', ['--stuck', '3:8:0'], 20, dict(n=3, d=7), False),
                                ('b1noram', ['--hole', '0000-4000'], 21, {}, False),
                                ('zp', ['--stuck', '0000-0100:4:1'], 22, dict(d=3), False),
                                ('os-e', ['--nochip', 'E000'], 25, dict(p=3), False),
                                ('os-xl', XL3 + ['--romflaky', 'C000-D000:1'], 25, dict(p=1),
                                 False),
                                ('pia', XL3 + ['--piaa0', '1', *NOPICK], 26, {}, False),
                                ('pia-800', ['--piaa0', '1', *NOPICK], 26, {}, False),
                                ('pokey', ['--pokeydead'], 27, {}, True),
                                ('antic', ['--vcounttop', '128'], 28, {}, True),
                                ('gtia', ['--gtiadead'], 29, {}, True))
       for x, m in (('', []), ('-xl', XL3))[:1 + twin]},

    # stage A and the OS ROM chips. With a good page (anywhere): each chip's
    # CRC32 named as test 1 names it (label, name at column 11, $CRC at 29);
    # with none, the page's OS rows (op-800-os-*, op-xl-os-*)
    'a-800': ('diag-cart-8mbit.car', [],
              [(T_A, 'OS $D800   REV A/B, ANY      $6A5D766E'),
               (T_A, 'OS $E000   REV B NTSC'), (T_A, 'OS $F000   REV B NTSC')]),
    # an unknown or missing OS chip is a fault: the dead test's OS code (the
    # design's row 25, the signals' Task 15), the marker, one long (F_RLONG
    # 96) and its part's number short (F_RSHORT 47): three for $E000, part 3
    # (the suite's test 1 calls the same chip its item 3, row 30's own code:
    # the marker, two long, three short, the signals' Task 16a)
    'a-poke': ('diag-cart-8mbit.car', ['--rompoke', 'E123=00'],
               [(T_A, 'OS $E000   unknown'), (T_A, 'OS $F000   REV B NTSC'),
                (T_A, 'DEAD TEST -- FAULT'), ('ev', 2 + SA16, 9 + SA16, 0xD200, 96, 'min', 1),
                ('ev', 2 + SA16, 9 + SA16, 0xD200, 96, 'max', 1), ('ev', 2 + SA16, 9 + SA16, 0xD200, 47, 'min', 3),
                ('ev', 2 + SA16, 9 + SA16, 0xD200, 47, 'max', 3), (20, '!0|RAM TEST  ')]),
    'a-nochip': ('diag-cart-8mbit.car', ['--nochip', 'E000'],
                 [(T_A, 'OS $E000   NOT THERE'), (T_A, 'OS $D800   REV A/B, ANY'),
                  (T_A, 'DEAD TEST -- FAULT')]),
    'a-hole1': ('diag-cart-8mbit.car', ['--hole', '0000-4000'],
                [(T_A, 'BANK 1 $0000-$3FFF  NO RAM'), (T_A, 'OS $E000   REV B NTSC')]),
    # an 800 with RAM at $C000 (a 64K upgrade) is no XL/XE: the RAM takes a
    # write, ROM doesn't
    'a-ramc000': ('diag-cart-8mbit.car', ['--ramc000'],
                  [(T_A, 'OS $E000   REV B NTSC'), (T_A, 'DEAD TEST -- PASS')]),
    'a-xl': ('diag-cart-8mbit.car', ['--xl'],
             [(T_AXL, 'OS XL/XE   REV 2')]),
    # FX7 (D3 Task 4; Mike, A 3): a flaky OS chip with the RAM good is
    # UNSTABLE, as with none. Stage A reads each chip a second time, into a
    # CRC-8 only (ramcode.asm's crc8pg), and compares it with the CRC-8 the
    # first read made beside the CRC32 (crcpg): two that differ are UNSTABLE
    # (ident's $FD), found before NOT THERE. The row is the no-RAM reader's
    # letter for letter (romtext.txt): no CRC after it (exact()). It is a
    # fault (R_ROMBAD bit 0: the ROM test's code), spoken as the part's
    # letter, then "unstable"; the other chips are named as ever. On an
    # XL/XE the chip is one: OS XL/XE UNSTABLE, "c unstable" (the ROM's
    # part 1). The $D800 and $E000 chips are a 400/800's: their XL/XE twin
    # is a-xl-romflaky-c
    'a-romflaky-e': ('diag-cart-8mbit.car', ['--romflaky', 'E000-F000:1'],
                     [(4, 'DEAD TEST -- FAULT'), exact('OS $E000   UNSTABLE', 4),
                      (4, 'OS $D800   REV A/B, ANY'), (4, 'OS $F000   REV B NTSC'),
                      rombad(0, 4), spoken(['e', 'unstable'], 25)]),
    'a-romflaky-d': ('diag-cart-8mbit.car', ['--romflaky', 'D800-E000:1'],
                     [(T_A, 'DEAD TEST -- FAULT'), exact('OS $D800   UNSTABLE', T_A),
                      (T_A, 'OS $E000   REV B NTSC'), (T_A, 'OS $F000   REV B NTSC'),
                      rombad(0, T_A), spoken(['d', 'unstable'], 25)]),
    'a-xl-romflaky-c': ('diag-cart-8mbit.car', XL3 + ['--romflaky', 'C000-D000:1'],
                        [(4, 'DEAD TEST -- FAULT'), exact('OS XL/XE   UNSTABLE', 4),
                         rombad(0, 4), spoken(['c', 'unstable'], 25)]),
    # A chip out on a 400/800's random bus reads UNSTABLE too, as with no
    # RAM: its two reads differ. Two CRC-8s of random data agree 1 time in
    # 256 (then the CRC32's verdict: unknown), so "almost always"; these 12
    # seeds all differ. On the quiet bus (every byte its page number, read
    # the same twice) it is still NOT THERE, and a steady bad byte still
    # unknown (fs rule T5): two covers. (--nochip is a 400/800's socket:
    # no XL/XE twin; an XL/XE's ROM is one chip, a-xl-romflaky-c)
    **{f'a-nochip-e-noise-s{n}': ('diag-cart-8mbit.car',
                                  ['--nochip', 'E000', '--emptyread', 'noise', '--seed', str(n)],
                                  [(4, 'DEAD TEST -- FAULT'), exact('OS $E000   UNSTABLE', 4),
                                   rombad(0, 4)])
       for n in range(1, 13)},
    'a-nochip-e-quiet': ('diag-cart-8mbit.car', ['--nochip', 'E000'],
                         [(T_A, 'DEAD TEST -- FAULT'), exact('OS $E000   NOT THERE', T_A)]),
    'a-rompoke-e': ('diag-cart-8mbit.car', ['--rompoke', 'E123=00'],
                    [(T_A, 'DEAD TEST -- FAULT'), (T_A, 'OS $E000   unknown')]),
    # the second read stays in the page stage B passed (plan P10): bank 1
    # bad, so stage A runs from bank 2's page, $4000, its code at $4500, and
    # on an XL/XE the self-test window's reads (crcpg, crc8pg and both of
    # mxl's switches) below $5000, where the self-test ROM goes in
    'a-unstable-b2page': ('diag-cart-8mbit.car', ['--stuck', '1:1:0', '--romflaky', 'E000-F000:1'],
                          [(4, 'DEAD TEST -- FAULT'), (4, 'BANK 1 $0000-$3FFF  BAD'),
                           exact('OS $E000   UNSTABLE', 4)]),
    'a-xl-unstable-b2page': ('diag-cart-8mbit.car',
                             XL3 + ['--stuck', '1:1:0', '--romflaky', 'C000-D000:1'],
                             [(4, 'DEAD TEST -- FAULT'), (4, 'BANK 1 $0000-$3FFF  BAD'),
                              exact('OS XL/XE   UNSTABLE', 4)]),
    # ROM stability (the flow-first plan's Task 16, ruling R7; Mike: "harden
    # the redundant crc8 test ... for roms only maybe more passes"): a real
    # chip's marginal bit can hold a value for seconds (the MiSTer diffs'
    # section 1), so stage A reads every OS chip STABN (16) times, pass k
    # after a counted wait of k x 2.3 ms, each pass's CRC-8 against the
    # first's. sim.py's slow flaky bit (--romflaky ...:@300: each 300 ms
    # stretch inverted or not on a coin) slips past two reads close
    # together; sixteen spread over the chip's reads catch it: UNSTABLE by
    # 120 s. The XL/XE's $D800 part is the one image's (OS XL/XE)
    **{f'st-slow-{c}': ('diag-cart-8mbit.car', m + ['--romflaky', f'{r}:1:@300'], [ever(want, 120)])
       for c, r, want, m in (('d', 'D800-E000', r'OS \$D800 +UNSTABLE', []),
                             ('e', 'E000-F000', r'OS \$E000 +UNSTABLE', []),
                             ('f', 'F000-10000', r'OS \$F000 +UNSTABLE', []),
                             ('d-xl', 'D800-E000', r'OS XL/XE +UNSTABLE', XL3))},
    # Every round, on an XL/XE: its OS is one 16K chip, so its 16 reads span
    # 4.7 s (sixteen 300 ms stretches) and every round's stage A finds the
    # slow bit (24 rounds of 24 over six seeds, measured; two reads 10 of
    # 24): UNSTABLE in each of the first three rounds. No 400/800 twin: its
    # 2K and 4K chips' 16 reads span 0.8-1.3 s with the plan's k x 2.3 ms
    # waits, so one round finds a 300 ms bit 63% (D800) to 92% (E000) of
    # the time, measured (two reads 29-54%); st-slow-d, -e, -f there
    'st-each-xl': ('diag-cart-8mbit.car', XL3 + ['--romflaky', 'D800-E000:1:@300'],
                   [each_round(r'OS XL/XE +UNSTABLE', 3, 75)]),
    # The $E000 and $F000 chips' own passes (Task 16's review I2: st-slow-e,
    # -f pass with two reads too, the rounds giving them tries). A stretch's
    # coin is drawn as the chip's reads first meet it; on seed 3 the first
    # two a chip's reads meet hold one value and a later one the other, so
    # two reads close together (one or two stretches) agree, and 16 over
    # 1.3 s (four or more) don't: UNSTABLE in the first round, measured 4.0 s
    # and 4.5 s. RED (none in round 1; first at 50.0 s and 68.0 s with two
    # reads) on BASE, with STABN = 2, and with those two chips' passes cut
    # to one (the review's mutant, which no other stability check caught;
    # seeds 1-12 on the four, .superpowers/results/task16/f1/seeds-1.txt:
    # only seed 3 parts them on both chips)
    **{f'st-round1-{c}': ('diag-cart-8mbit.car', ['--romflaky', f'{r}:1:@300', '--seed', '3'],
                          [each_round(want, 1, 25)])
       for c, r, want in (('e', 'E000-F000', r'OS \$E000 +UNSTABLE'),
                          ('f', 'F000-10000', r'OS \$F000 +UNSTABLE'))},
    # the 16 passes' budget (Mike: "10 seconds a chip or 30 seconds total"):
    # a good machine's OS reads (the OS crumb's spans) take at most 30 s a
    # round, on a 400/800 and the XL/XE (covers: two reads before)
    'st-budget': ('diag-cart-8mbit.car', [], [('fn', 60, os_reads_within(30.0))]),
    'st-budget-xl': ('diag-cart-8mbit.car', XL3, [('fn', 60, os_reads_within(30.0))]),

    # (Task 16: stage A's 16 reads a chip put the first round's results on
    # the T_A screen, 6 s, on a 400/800, T_AXL on an XL/XE; the codes' notes
    # SA16 later)
    # the other chips, with a good page (row 12), and the live input row
    # (row 13) while a fault waits; with no RAM, row 12 is blank (the ROM
    # phase gives each its own turn)
    'c-800': ('diag-cart-8mbit.car', [], [(T_A, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK')]),
    'c-pal': ('diag-cart-8mbit.car', ['--pal'], [(T_A, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK')]),
    'c-noram': ('diag-cart-8mbit.car', ['--ram', '0'],
                [(4, '22|NO RAM\n23|' + K3TF), (45, '!OTHER CHIPS NEED RAM')]),
    # ANTIC bad (VCOUNT's top wrong): GTIA can't be judged without it ('--'),
    # not called bad
    'c-antic': ('diag-cart-8mbit.car', ['--vcounttop', '128'],
                [(T_A, 'ANTIC BAD GTIA --  POKEY OK  PIA OK'), (T_A, 'TRIES 3'),
                 (T_A, 'DEAD TEST -- FAULT')]),
    # row 14: what the ANTIC/GTIA checks measured (up to three tries)
    'c-vcount': ('diag-cart-8mbit.car', [], [(T_A, 'VCOUNT TOP 130  GTIA FLAG NTSC  TRIES 1')]),
    'c-vcount-pal': ('diag-cart-8mbit.car', ['--pal'],
                     [(T_A, 'VCOUNT TOP 155  GTIA FLAG PAL   TRIES 1')]),
    # ANTIC's VCOUNT with a stuck data bit (sim.py's --vcountbit) that makes
    # a line read the one-cycle top, 131 or 156, or hides the frame's own
    # top (Task V1's review, I1), and VCOUNT stuck at 131 or 156 (its M1):
    # ANTIC BAD every time, the top the rule saw on row 14 (vcpage). NTSC's
    # bit 0 at 1 reads 130 as 131: the top below it, 129; its bit 1 at 1
    # reads 129 as 131, 7 or so a frame: the count's 131. Both passed on
    # V1's first build, ff1b78b (a top of 131 with a wrap). PAL's bit 0 and
    # bit 1 at 0 read 155 as 154 and 153: here a cover (this simulator has
    # no one-cycle top; where a try lands on 156, cyclestest's
    # cyc-vcount-top-code). The screen is no guide: the frame kernel's
    # waits find no row with such a VCOUNT (the bank's text table is drawn)
    **{f'c-vc-{k}': ('diag-cart-8mbit.car', m + f + VCPEEK, [vcpage(top, video)])
       for k, m, f, top, video in (('bit0-1', [], ['--vcountbit', '0=1'], 129, 'NTSC'),
                                   ('bit1-1', [], ['--vcountbit', '1=1'], 131, 'NTSC'),
                                   ('bit1-1-xl', XL3, ['--vcountbit', '1=1'], 131, 'NTSC'),
                                   ('bit0-0-pal', [], ['--pal', '--vcountbit', '0=0'], 154, 'PAL '),
                                   ('bit1-0-pal', [], ['--pal', '--vcountbit', '1=0'], 153, 'PAL '),
                                   ('stuck131', [], ['--vcountstuck', '131'], 131, 'NTSC'),
                                   ('stuck156-pal', [], ['--pal', '--vcountstuck', '156'], 156, 'PAL '))},
    # the live input row (LIVE): the last key's code (KBCODE keeps it). The
    # key tapped at 0.5 s, in the RAM test (no input read there), after the
    # round's sample of the held inputs (main.asm's, 0 s) and let go before
    # stage A's (SPKBK2's s2_hd, 2.17 s, measured). Held from power-on
    # (3F:0:999 before the flow-first plan's Task 14) it is a held input
    # now: row 13 HELD: KEY (in-stuck-key), which LIVE leaves; pressed after
    # the samples it is a fresh press, which goes on
    'c-live': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--kb', '3F:0.5:0.3'],
               [(T_A, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'), (7 + SA16, 'INPUT  KEY $3F')]),
    # GTIA out on a 400/800's random bus (sim.py's --nogtia with BUS800): a
    # cover check (ruling R45). Stage A's GTIA check (chips.asm) passes a
    # random bus only by chance: PAL's bits 1-3 must agree with ANTIC's
    # frame (1 in 8), then P0PF must read nonzero with player 0 on and 0
    # with it off (1 in 256). Every seed: stage A's R_ROMBAD has bit 2,
    # GTIA's, set (rombad(): on sim.py's dead: line). Row 12 can't be looked
    # at on v0.16: CONSOL reads the bus too, so START reads down, and the
    # dead test hands over at about 1.85 s, before row 12 shows. The row-12
    # form of this check (row 12 says GTIA BAD) comes with Task 7 (FX10),
    # once a random START no longer hands over. Its XE3 twin, a-nogtia-xe
    # (the 130XE's bus varies too: the whole-D3 review's R67), the same 12
    # seeds: the hand-over at 2.92-3.02 s, bit 2 set on every seed. (On
    # XL3's $FF bus nothing is random, and CONSOL reads no key: ho-nogtia-xl
    # hands over at a key and follows it to the suite)
    **{f'a-nogtia-{b}-s{n}': ('diag-cart-8mbit.car', m + ['--nogtia', '--seed', str(n)],
                              [rombad(2, 4 + SA16XL)])     # (Task 16: stage A to 4.6 s, 6.0 s)
       for b, m in (('noise', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # POKEY's RANDOM and timer 1 dead with the RAM good (sim.py's
    # --pokeydead: timers 3 and 4 alive, so the show's probes pass): stage
    # A's check finds it, and the round is POKEY's code on POKEY: row 12,
    # the verdict, six long beeps (F_RLONG 96) in the first round (1.84-9.2
    # s; 2.44-9.8 s on the XL/XE; the second's doom at 13.4 and 13.9 s),
    # "pokey random and timer one bad" (Task D2: its parts; "pokey bad"
    # before), and the serial line. A cover check (FX1: it passes on
    # v0.16): --pokeydead was run with no RAM only, and no check ran
    # --pokeydead or --pokeyt4dead with RAM on an XL/XE
    **{f'a-pokeydead{x}': ('diag-cart-8mbit.car', m + ['--pokeydead'],
                           [(ta, 'ANTIC OK  GTIA OK  POKEY BAD PIA OK'), (ta, 'DEAD TEST -- FAULT'),
                            ('ev', 1, 13 + d, 0xD200, 96, 'min', 6),
                            ('ev', 1, 13 + d, 0xD200, 96, 'max', 6),
                            spoken(['pokey', 'random', 'and', 'timer', 'd1', 'bad'], 20 + d),
                            ('out', 'serial: ANTIC OK  GTIA OK  POKEY BAD PIA OK', 15 + d)])
       for x, m, ta, d in (('', [], T_A, SA16), ('-xl', XL3, T_AXL, SA16XL))},   # (Task 16)
    # timer 4 dead in stage A only (--pokeyt4until T: dead until T s, then
    # working; FX1): stage A's own P_TIMER (chips.asm, after P_POKEY0)
    # fails, and by the show's probes timer 4 runs, so the show takes the
    # kernel's screen: row 12 POKEY BAD, the verdict a fault, and no green
    # flash (no charge). T is between the two (sim.py's cartridge: line and
    # AUDCTL's writes, timer 4 dead throughout). On v0.16: stage A's POKEY
    # check from 1.836 s (2.437 s on the XL/XE), the console bank's probes
    # at 1.870 s (2.471), the show bank's at 1.879 s (2.479). With FX1, a
    # frame earlier (the CRC tables' new place: fewer page crossings in
    # crcpg's reads, ahead of the GTIA check's frame waits): stage A's
    # P_TIMER 1.819-1.827 s (2.420-2.428), the console bank's 1.828-1.837
    # (2.429-2.437), the show bank's 1.837-1.845 (2.438-2.446). T is that
    # window's middle (a probe whose timer starts running in its step 2
    # passes): 1.836 s (2.437). With FX7's second reads (D3 Task 4), stage
    # A's P_TIMER 2.086-2.095 s (2.921-2.929), the console bank's
    # 2.096-2.104 (2.930-2.938), the show bank's 2.104-2.112 (2.938-2.946):
    # T 2.103 s (2.938). With FX8's PIA check first (D3 Task 3) a frame
    # earlier again: stage A's P_TIMER 2.0696-2.0777 s (2.9040-2.9122), the
    # console bank's 2.0787-2.0868 (2.9131-2.9213), the show bank's
    # 2.0869-2.0952 (2.9214-2.9297): T 2.086 s (2.921). (At 2.103 timer 4
    # is dead through the show's probes too, and the check fails.) Stage
    # A's timing moves T: a task that changes stage A measures it again.
    # Measured again with sim.py's timers 1 and 2 (the flow-first plan's
    # Task 1: timer 1 runs out after AUDF1 + 1 ticks, not a fixed 4 ms):
    # the same three windows (the show bank's to 2.0951 s, 2.9296 s on
    # the XL/XE, a line's rounding), so T stands; stage A's P_POKEY1, the
    # POKEY turn and the suite's chipchk read IRQST bit 0 only after two
    # frames, so its earlier run-out moves none of them. With the
    # flow-first plan's Task 3's crumbs (each test's lda/sta COLBK: stage
    # A's five, the RAM test's) a frame later (stage A's frame waits):
    # stage A's P_TIMER 2.0862-2.0944 s (2.9207-2.9289), the console
    # bank's 2.0954-2.1035 (2.9298-2.9380), the show bank's 2.1036-2.1118
    # (2.9381-2.9462), measured (AUDCTL's writes, timer 4 dead
    # throughout): T 2.103 s (2.937). With the flow-first plan's Task 6
    # (the round's PIA probe first, stage A's own PIA check gone) a frame
    # later again: stage A's P_TIMER 2.1030-2.1111 s (2.9540-2.9622), the
    # console bank's 2.1121-2.1203 (2.9631-2.9713), the show bank's
    # 2.1204-2.1285 (2.9714-2.9796), measured the same way: T the console
    # bank's window's middle, 2.116 s (2.967). With the specific-diagnoses
    # plan's Task D2 (stage A's POKEY check by part: P_TIMER, then RANDOM,
    # timer 1 across two frames, P_TIMER2) stage A's P_TIMER 2.0696-2.0778 s
    # (2.8873-2.8954 on the XL/XE: its frame waits fall otherwise), the
    # console bank's 2.1056-2.1137 (2.9232-2.9313), the show bank's
    # 2.1139-2.1220 (2.9315-2.9397), measured the same way: T 2.110 s
    # (2.927). With the flow-first plan's Task 16 (stage A's 16 reads a
    # chip) every window SA16 later (SA16XL on the XL/XE): T 4.728 s
    # (6.131)
    # (v0.16 has no P_TIMER in stage A: POKEY OK and the pass)
    **{f'a-t4early{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead', '--pokeyt4until', t],
                         [(ta, 'ANTIC OK  GTIA OK  POKEY BAD PIA OK'), (ta, 'DEAD TEST -- FAULT'),
                          never(r'COLBK \$C[8C]', 20 + d)])
       for x, m, t, ta, d in (('', [], f'{2.110 + SA16:.3f}', T_A, SA16),
                              ('-xl', XL3, f'{2.927 + SA16XL:.3f}', T_AXL, SA16XL))},
    'wait-vc0-ram': ('diag-cart-8mbit.car', ['--vcountstuck', '0'],
                     [(25, 'ANTIC BAD GTIA --  POKEY OK  PIA OK'), (25, 'TRIES 3'),
                      (10, 'DEAD TEST -- FAULT'), spoken(['antic', 'bad'], 25)]),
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
    # (FX5: ANTIC found bad again), then from 100 s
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
    # the writes going on. Test 2 left its keys unseen, test 3 its three
    # console keys (SPACE ended it before any), the others OK; every test but 7 ran (MRUN $3F); TEST 8 (final's), NOCLK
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
                                ('out', tests_left(KEYBOARD='UNSEEN', CONSOLE='MORE', JOYSTICKS='OK', PADDLES='OK', SOUND='OK'),
                                 S(160.5)),     # (Task 9b: vc0keys' walk, test 7 8 s later)
                                suitebss(S(160.5), {'TEST': 8, 'NOCLK': 1,
                                                    'MRUN': 0x3F})])
       for t, m, S in (('', [], lambda k: k + 2 * SA16 + (T1X if k >= 100 else 0)),
                       ('-xl', XL3, lambda k: k + 2 * SA16XL + VC0XL * (k >= 25) + (T1XXL if k >= 100 else 0)))},
    # VCOUNT topping out at 110 (sim.py's --vcounttop: up to 110, then 110):
    # the dead test calls ANTIC bad (stage A's R_ROMBAD bit 1: on the XL/XE
    # its screen isn't caught whole by a look), a key at 25 s goes on, and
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
                         [rombad(1, S(30)), handed(S(25), S(25.5)), (S(50), 'RAM PASSED  ANTIC BAD'),
                          (S(60), found), (S(98), ' 1|PASS\n'), (S(98), S(103), '|MENU '),
                          (S(104), S(110), '#2#keyboard##'), (S(104), S(110), 'PRESS EVERY KEY'),
                          (S(111), S(116), 'TEST 2 fail, ITEMS 2'), never('NO FRAME CLOCK', S(116))])
       for t, m, found, S in (('', [], FOUND48, lambda k: k + 2 * SA16 + (T1X if k >= 98 else 0)),
                              ('-xl', XL3, '#xl/xe#',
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
                      + ([(at, 140, '#xl/xe#'), (140, ' 1|PASS\n')]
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
    # result read from DTRES (POKEY BAD, NOT THERE),
    # not the screen, and the border red, never green. (546d886: green)
    **{f'ho-nopokey-{b}-s{n}': ('diag-cart-8mbit.car',
                                m + GO8M + ['--nopokeyat', str(at), '--seed', str(n),
                                            '--bss', '0x0340', '--peek', '0-D'],
                                [('ev', at, at + 3, 0xD01A, 0x34, 'min', 1),
                                 ('ev', at, at + 3, 0xD01A, 0xC8, 'max', 0),
                                 ('ev', at, at + 3, 0xD01A, 0xCC, 'max', 0),
                                 ('fn', at + 3, functools.partial(dt_is, 'POKEY', 'GONE'))])
       for b, m, at in (('noise', BUS800, 32.39), ('xe', XE3, 62.25)) for n in range(1, 7)},
    # ... and GTIA out never passes the suite's GTIA probe (ruling R56): out
    # from just before chipchk (sim.py's --nogtiaat, as R53's --nopokeyat:
    # from power-on a random CONSOL presses START at once and the dead test
    # hands over at about 1.85 s, a-nogtia-*), at 32.39 s on BUS800 and
    # 62.25 s on XE3 (since Task 7's fix round 1: 32.5 s and 63.1 s
    # before), six seeds each, its result read from DTRES
    # (GTIA BAD: GTIA's writes are lost, so there is no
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
                                           '--bss', '0x0340', '--peek', '0-D'],
                               [('fn', at + 3, functools.partial(dt_is, 'GTIA', None))])
       for b, m, at in (('noise', BUS800, 32.39), ('xe', XE3, 62.25)) for n in range(1, 7)},
    **{f'ho-nogtia-{b}-old': ('diag-cart-8mbit.car',
                              m + GO8M + ['--nogtiaat', str(at), '--seed', '145',
                                          '--bss', '0x0340', '--peek', '0-D'],
                              [('fn', at + 3, functools.partial(dt_is, 'GTIA', None))])
       for b, m, at in (('noise', BUS800, 32.39), ('xe', XE3, 62.25))},
    # ... and GTIA out on the XL/XE's $FF bus (XL3; the whole-D3 review's
    # R67): the machine and the fault Mike ran (the fault core's
    # gtia-out.flt on the 64K XL). From power-on: CONSOL reads $FF, no
    # console key, so the dead test waits; stage A calls GTIA bad (R_ROMBAD
    # bit 2) and a key at 20 s hands over (20.01 s). $FF reads as NTSC, so
    # the suite's PAL gate passes and its 8 collision reads decide (R56),
    # the one bus where they do: chipchk (39.79 s) calls GTIA bad, the
    # summary says RAM PASSED  GTIA BAD, never ALL PASSED, and its code is
    # GTIA's (the doom from 40.91 s, then 7 long at AUDF1 96, 42.89-47.69
    # s, measured: the R54 count), never the charge; DTRES says so
    # at the end. No border or speaker assertions: GTIA's writes are lost
    # (the simulator logs no COLBK write). A cover: 0ca65d3 does all this
    'ho-nogtia-xl': ('diag-cart-8mbit.car',
                     XL3 + ['--nogtia', '--kb', '21:20:0.2', '--bss', '0x0340', '--peek', '0-D'],
                     [handed(20, 20.5), rombad(2, 21), notecount(39.8, 51.8, 96, 7),
                      ('ev', 39.8, 70, 0xD200, 81, 'max', 0), ('fn', 70, functools.partial(dt_is, 'GTIA', 'COLL'))]),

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
                                 never(r'\|MENU ', 150), suitebss(150, {'INOK': 0x06})])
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
                            [handed(10, 10.6), (10.6, 60, f'21|HELD: {name}'), ever('TEST 1: ROM', 200)])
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
           ('stuck-start-t1', ['--con', 'START:56:999'], r'\|MENU ', 67, ('min', 3), {'INOK': 0x0D}),
           ('held-3s', ['--con', 'START:18:3'], 'TEST 1: ROM', 28, ('max', 0), {'INOK': 0x07}),
           ('held-9s', ['--con', 'SELECT:18:9'], '0.RAM TEST  ', 28, ('min', 3), {'INOK': 0x15, 'INSTAT': 0x0F}))},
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
                            [('fn', 300, functools.partial(_ranwith, 300, 'JOYSTICKS', ('OK', 'PORT1')))])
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
                           [ever(re.escape('TRIGGERS NOT TESTED'), t), ever(r'^ ?\d+\|P8 ', t),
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
                              ('out', tests_left(KEYBOARD='MORE', CONSOLE='MORE', JOYSTICKS='MORE', PADDLES='OK'), tf + 0.4),
                              suitebss(tf + 0.4, {'MRUN': 0x1F})])
       for x, m, t7, tf in (('', [], 247.7, 272.3), ('-xl', XL3, 256.5, 281.1))},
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
       for x, m, S in (('', [], lambda k: k + 2 * SA16 + (T1X if k >= 100 else 0)),
                       ('-xl', XL3, lambda k: k + 2 * SA16XL + VC0XL * (k >= 25) + (T1XXL if k >= 100 else 0)))},

    # (POKEY out and a RAM fault are two parts: over-voltage since Task D1,
    # so the verdict's screen first, MANYLINE by 9 s, and the RAM's line
    # from the code's first pause, 12.8-15.8 s: ov-pokeyout-b2d4-*)
    # Since Task 11 the results page holds both from the code's start: the
    # verdict and the RAM's line at T_PG (before it the verdict's own
    # screen came first and the RAM's line only from the first pause)
    'pk-out-b2d4': ('diag-cart-8mbit.car', ['--nopokey', '--stuck', '2:5:0'],
                    [(T_PG - 0.5, T_PG, 'RAM: BANK 2 BAD, BIT 4'), (T_PG - 0.5, T_PG, MANYLINE),
                     (9, MANYLINE), (12.5 + SA16, 16 + SA16, 'RAM: BANK 2 BAD, BIT 4'), (9, STARTKEY),
                     (9, SPKLINE),
                     ('out', '!hand-over at', 60), ever(re.escape(chipline('PIA', 'OK')), 60)]),
    # every input held from power-on (START, SELECT, OPTION, fire and every
    # stick direction): the same lines as with none held (the same cycles,
    # outcycle(), within 0.5 s), each line on at every look: no skip, no
    # restart (SELECT), no blank screen (OPTION), no hand-over (START, fire,
    # the stick: held from the round's start, dropped, Task 14), every chip
    # line as with no input (GTIA OK, PIA OK). Since Mike's ruling F14-2
    # START, fire and the stick are read with POKEY out, so the round's start
    # warns (about 0.75 s more a round: the cycles' times by that, the
    # RAM-good forms' first turn 0.75 s later, so outside outcycle()'s 0.5 s)
    # and, with the RAM good, the results page says HELD: STK1 (START,
    # SELECT and OPTION all held fail P_GTIA's rule 2, as no GTIA: the
    # console not sampled) and START=GO ON; with no RAM nothing is read
    # (F14's notice).
    # Ruling FR-3 (2026-12-21): with the RAM good and no way on left (the
    # keyboard gone with POKEY, the console not answering, both sticks
    # held) F1 applies with POKEY out too: the one round, every turn's line
    # to the PIA's, then on, the hand-over where the second round began
    # (the cycle's length, measured: 55.63, 52.52, 51.94 s; BASE: round after
    # round, no hand-over by 150 s). With no RAM the loop stays (R31)
    **{f'pk-out-allheld{x}': ('diag-cart-8mbit.car', m + ['--nopokey'] + ALLHELD,
                              [handed(t - 0.3, t + 0.3), ever(re.escape(chipline('PIA', 'OK')), t),
                               ever(r'HELD: STK1 STK2$', t)])
       for x, m, t in (('', [], 55.63), ('-xl', XL3, 52.52), ('-xe', XE3, 51.94))},
    # Mike's ruling F14-2 (2026-12-19: "with pokey out the floating buss
    # makes the keyboard go crazy and can't go forward without checking
    # that"): with POKEY out the keyboard is never read, but START or fire
    # (GTIA's, after P_GTIA) and a stick's left or right (the PIA's, after
    # P_PIAF) go on to the suite, with bank 1 proved, between the speaker's
    # code's beeps (spkbank.asm's spk_k, sq_kb), whose results page's row 22
    # says START=GO ON (C18's line: conbank.asm's KEYPICK, C5 failing). The
    # turns after the code read the same ways since the three-ways plan's Task 5
    # (pk-out-start; with bank 1 not proved nothing: pk-out-allheld-noram).
    # Presses at 10 s, held 1.6 s: inside the code (SPKBK from 4.69 s on a
    # 400/800, 6.21 s on XL3, to 17.77 s and 19.51 s, measured); the hand-over
    # at 10.00 s (START, fire: the beep's own look), 10.58 s (the stick: the
    # look after the beep), 10.02 and 10.60 s on XL3. RED on 7fa822c (F14:
    # no input read with POKEY out, the hand-over's own gate besides)
    # (The three-ways plan's Task 4: START and a stick's right, either port; fire and left act on
    # no prompt: no hand-over, the round's end at 17.77 s and 19.51 s past.)
    **{f'pog-{k}{x}': ('diag-cart-8mbit.car', m + ['--nopokey'] + press,
                       [handed(10, 11.7) if go else ('out', '!hand-over at', 17),
                        ever(re.escape(STARTKEY), 9.5)])
       for k, press, go in (('start', ['--con', 'START:10:1.6'], True), ('fire', ['--joy', 'FIRE:10:1.6'], False),
                            ('left', ['--joy', 'LEFT:10:1.6'], False), ('right', ['--joy', 'RIGHT:10:1.6'], True),
                            ('right2', ['--joy', 'S2RIGHT:10:1.6'], True))
       for x, m in (('', []), ('-xl', XL3))},
    # ... START and fire held from power-on: the round's start warns (the
    # border orange, $28, and the pews: main.asm's rd_in, P_GTIA first) and
    # stage A's sample keeps them (HELD: START FIRE on the results page,
    # spkbank2.asm's s2_hd), dropped from the go-on groups (Task 14, F4): no
    # hand-over; the stick still goes on (LEFT at 10 s). RED on 7fa822c (no
    # sample with POKEY out: no warning, no HELD:)
    **{f'pog-held{x}': ('diag-cart-8mbit.car',
                        m + ['--nopokey', '--con', 'START:0:999', '--joy', 'FIRE:0:999' + go],
                        [('ev', 0, 3, 0xD01A, 0x28, 'min', 1), ever(r'HELD: START FIRE$', 9.5)]
                        + ([handed(10, 11.7)] if go else [('out', '!hand-over at', 40)]))
       for x, m, go in (('', [], ''), ('-xl', XL3, ''), ('-left', [], ',RIGHT:10:1.6'),      # (the stick's
                        ('-left-xl', XL3, ',RIGHT:10:1.6'))},                                 # right: Task 4)
    # ... the keyboard's empty bus (a 400/800's varying one, BUS800; a
    # 130XE's, XE3) with nothing pressed (NOPICK: no START at 1 s): never a
    # hand-over by itself in a round and more, never a key held (no HELD:,
    # no warning: rd_in and s2_hd read no key with POKEY out). Covers on
    # 7fa822c (F14 read nothing); the mutant (the keyboard trusted at sq_kb)
    # goes on by itself here
    **{f'pog-float-{b}-s{n}': ('diag-cart-8mbit.car', bus + ['--nopokey', '--seed', str(n)] + NOPICK,
                               [('out', '!hand-over at', 60), never('HELD:', 60),
                                ('ev', 0, 60, 0xD01A, 0x28, 'max', 0)])
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 4)},
    # ... GTIA out too, on a random bus (BUS800: CONSOL and TRIG read
    # anything), nothing pressed: no hand-over by itself (START and fire read
    # only behind P_GTIA; the mutant, sq_kb's way past it, goes on), and the
    # stick goes on (in-last)
    **{f'pog-nogtia-noise-s{n}': ('diag-cart-8mbit.car',
                                  BUS800 + ['--nopokey', '--nogtia', '--seed', str(n)] + NOPICK,
                                  [('out', '!hand-over at', 45)])
       for n in range(1, 4)},
    # ... with no trusted input left (POKEY, GTIA and the PIA out) or no RAM
    # (bank 1 not proved: nothing goes on, R31), START, the stick and fire
    # pressed in the code (10, 12, 14 s): no press goes on. No RAM: the
    # loop, as F14 has it (covers on 7fa822c). No input left, bank 1 proved:
    # since ruling FR-3 (the fix wave) F1, on by itself at the round's end
    # (T_F1PO, T_F1POXL: two-none-alone's), never at a press (the loop
    # before: no hand-over by 80 s)
    **{f'pog-{k}{x}': ('diag-cart-8mbit.car',
                       m + ['--nopokey'] + f + ['--con', 'START:10:1.6', '--joy', 'RIGHT:12:1.6,FIRE:14:1.6'],
                       [('out', '!hand-over at', 75), rounds(1, 75)] if k == 'noram' else
                       [handed(t - 0.3, t + 0.3)])
       for k, f in (('none', ['--nogtia', '--nopia']), ('noram', ['--ram', '0']))
       for x, m, t in (('', BUS800, T_F1PO), ('-xl', XL3, T_F1POXL))},
    # ... and the suite after it: POKEY out from power-on, START at 10 s,
    # inboot's sample trusts the keyboard only by C5 (INOK 6: the flow-first
    # plan's Task 17), the RAM summary names POKEY, and no key from the bus
    # skips the RAM test, runs a test or walks the menu (si-nopokey-*'s, with
    # POKEY out from power-on: their T_HO's 17.44 s here 10 s, the summary
    # about 7 s sooner). RED on 7fa822c (no hand-over)
    **{f'pog-suite-{b}-s{n}': ('diag-cart-8mbit.car',
                               bus + SUITEPEEK + ['--nopokey', '--con', 'START:10:1.6', '--seed', str(n)],
                               [handed(10, 11.7), ever('RAM PASSED  POKEY BAD', ts),
                                never('RAM NOT TESTED', 140), never('TEST [2-7] ', 140),
                                never(r'\|MENU ', 140), suitebss(140, {'INOK': 0x06})])
       for b, bus, ts in (('800', BUS800, 30), ('xe', XE3, 62)) for n in range(1, 4)},
    # POKEY there, a part of it bad: not out, the round as before: its code
    # on the speaker and the keys read: START (down 1.6 s from 25 s) goes
    # on. Timer 4 dead (RANDOM and timers 1 and 2 work); RANDOM steady and
    # timers 1 and 4 dead with timer 2 alive (--pokeydead --pokeyt4dead:
    # P_TIMER2 alone says POKEY is there); and RANDOM steady with timer 1
    # dead (--pokeydead: the show's probes pass, the tune, a key goes on)
    **{f'pk-t4-key{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead', '--con', f'START:{go}:1.6'],
                         [handed(go, go + 1.6), (20, SPKLINE), (20, '!' + POKEYOUT)])
       for x, m, go in (('', [], T_T4KB), ('-xl', XL3, T_T4KBXL))},    # (Task 16: round 2's code)
    'pk-dead-t4-key': ('diag-cart-8mbit.car',
                       ['--pokeydead', '--pokeyt4dead', '--con', 'START:27.6:1.6'],
                       [handed(27.6, 29.2), (20, SPKLINE), (20, '!' + POKEYOUT)]),
    'pk-pokeydead-go': ('diag-cart-8mbit.car', ['--pokeydead', '--kb', '21:33.3:1.6'],
                        [handed(33.3, 35.0), (20, '!' + POKEYOUT)]),   # (Task 16: + 2 x SA16)
    # (Task 9b: round 2's SPKBK from 26.39 s, its show bank's round from 32.08 s, measured:
    # round 1's phrases on the speaker too, Task PO, and the looks; the presses 1.2 s in)
    # Timer 4 dead with the RAM good (the flow-first plan's Task 11; audit
    # #4: before it the keyboard and the words were refused): the code on
    # the speaker with the results page (its keys line ANY KEY=GO ON: the
    # keyboard trusted by C5, P_POKEYQ and P_TIMER2), the fault's words at
    # the first pause ("pokey timer four bad": POKEY's voice works,
    # spkbank.asm's sk_pa through the show bank's spkf, SPK_PICK), then
    # the next round (spdone's P_TIMER: timer 4 dead, the RAM good); a key
    # (not START: the keyboard, --kb, in the code's beeps of the second
    # round, T_T4KB) goes on
    **{f'pk-t4{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead'],
                     [spoken(pokwords(8), 40), (tp - 0.5, tp, '|' + K3GO), (tp - 0.5, tp, '|' + K3TF),
                      (tp - 0.5, tp, SPKLINE), rounds(2, 60), ('out', '!hand-over at', 60)])
       for x, m, tp in (('', [], T_PG), ('-xl', XL3, T_PGXL))},
    # (ruling T4-5: the results page's rows 22 and 23 name only the ways read now, as the
    # kernel's: timer 4 dead with GTIA out, no START, SELECT or OPTION; with a key held, no
    # SPACE, T or F. Each fails on a row that names them)
    'pg-row-nogtia': ('diag-cart-8mbit.car', ['--pokeyt4dead', '--nogtia'],
                      [ever(r'\|' + re.escape(K3CS.replace('START', 'SPACE')) + r'\n\d+\|T/~=TONES  F/~=FLASH$', 12),
                       never(r'START|SELECT|OPTION', 12)]),
    'pg-row-key-held': ('diag-cart-8mbit.car', ['--pokeyt4dead', '--kb', '3F:0:999'],
                        [ever(r'\|' + re.escape(K3CS) + r'\n\d+\|' + re.escape(K3SO) + '$', 12),
                         ever(r'HELD: KEY$', 12), never(r'SPACE|\|T/|  F/', 12)]),
    **{f'pk-t4-kb{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead', '--kb', f'21:{kb}:1.6'],
                        [handed(kb, kb + 1.6)])
       for x, m, kb in (('', [], T_T4KB), ('-xl', XL3, T_T4KBXL))},
    # Timer 2 dead (sim.py's --pokeyt2dead; the flow-first plan's Task 11):
    # the show bank's tune times its notes on timers 3+4 with timer 2 its
    # heartbeat (HBEAT, KBEAT), so its probes ask P_TIMER2 too, failing it
    # to the speaker's round (else every look would miss and start the round
    # again, round after round, no code ever played); the keys line START=GO
    # ON (C5: the keyboard untrusted without timer 2), its words at the first
    # pause (P_WSYNC, since task AT1: at-t2dead), the next round. With no RAM the turns on the plain show
    # (their clock probe asks P_TIMER2 too: the kernel show's line time is
    # timers 1+2, and with timer 2 dead the first turn's line stayed for
    # good), the PIA's line, rounds
    **{f'pk-t2dead{x}': ('diag-cart-8mbit.car', m + ['--pokeyt2dead'],
                         [(tp - 0.5, tp, SPKLINE),
                          (tp - 0.5, tp, STARTKEY), (tp - 0.5, tp, '|' + K3SO),
                          rounds(2, 60), ('out', '!hand-over at', 60)])
       for x, m, tp in (('', [], T_PG), ('-xl', XL3, T_PGXL))},
    # Timer 4 dying in the middle of a round (sim.py's --pokeyt4from; the
    # flow-first plan's Task 11, fix round 1, ruling T11-3): the heartbeat is
    # timer 2, so the count timer 4 was timing never ended and the round
    # stayed there for good. Now each count has a bound in frames, kept in
    # bank 1's proved page (show.asm's wd_go, wd_in: 256 looks): with the RAM
    # good, timer 4 dead from 6 s in the pass's hold, the round starts again
    # as the speaker's (POKEY's timer 4 taken as dead), and the next round's
    # stage A names it (BAD: TIMER 4); no hand-over. With no RAM (timer 4
    # dead from 4 s, in the code's tune) there is nowhere to count, and no
    # stateless bound exists (Task 15's finding, ruling F5): the note stays
    # (no round by 7.9 s), and the way out is by hand (ruling T15-1, Task
    # 15's fix round 1; until then a known gap): with bank 1 not proved
    # SELECT, or stick 1 down, is the next round, not the code alone
    # (show.asm's tk_s). Pressed at 8 s: the round at once (8.01 s; main.asm's
    # round turns the stuck voice off), its probes find timer 4 dead: the
    # speaker's round (its line by 10.0 s; -down 10.5 s), its turns, the
    # PIA's line (55.0 s; XL3 61.0 s). SELECT held from there
    # (in-select-noram-held): the one round, then the code (bank 1's long
    # beep, 72) and no round again by 50 s (the fresh bit: Y 0 at the next
    # tune's start). Bank 1 bad with RAM above it (in-select-b1bad: S not 0
    # too): the round at the press. With the RAM passed (in-select-ram, a
    # cover: bank 2's D5 stuck) SELECT is the code alone as before: the
    # doom's third note (172) at 8.71 s, no round before the code's own
    # (23.53 s)
    **{f'pk-t4from-pass{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4from', '6'],
                              [rounds(1, 60), ever(re.escape(pokline(8)), 60),
                               ('out', '!hand-over at', 60)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'pk-t4from-noram{x}': ('diag-cart-8mbit.car',
                               m + ['--ram', '0', '--pokeyt4from', '4', '--con', 'SELECT:8'],
                               [roundsin(0.1, 7.9, 0), roundsin(8, 8.5, 1),
                                ever(re.escape(SPKLINE), 12),
                                ever(re.escape(chipline('PIA', 'OK')), 80)])   # (Task 9b: the
    # XL's PIA line from 74.0 s, measured: Task PO's passes, the looks)
       for x, m in (('', []), ('-xl', XL3))},
    # (ruling T4-6: the next round by each of its three ways: SELECT and down above and here, T)
    'pk-t4from-noram-t': ('diag-cart-8mbit.car',
                          ['--ram', '0', '--pokeyt4from', '4', '--kb', '2D:8:0.3'],
                          [roundsin(0.1, 7.9, 0), roundsin(8, 8.5, 1),
                           ever(re.escape(SPKLINE), 12.5)]),
    'pk-t4from-noram-down': ('diag-cart-8mbit.car',
                             ['--ram', '0', '--pokeyt4from', '4', '--joy', 'DOWN:8:0.3'],
                             [roundsin(0.1, 7.9, 0), roundsin(8, 8.5, 1),
                              ever(re.escape(SPKLINE), 12.5)]),
    # ... and NOPIABK's tick, the same source (Task 15's review M1: the
    # five above are all the show bank's): no PIA, NOPIABK from 1.45 s; the
    # round at the press (8.01 s), whose probes find timer 4 dead: the
    # bad-PIA round's speaker, SPKNPBK (8.19 s; 8.96 s since ruling FR-1,
    # the fix wave: SELECT, still down as the round it started begins, is
    # sampled there now and gets the friendly warning, 0.75 s, as T and
    # the stick's down always did: the window 1.5 s, measured). On 8d3a816
    # (no tk_s way): no round, the note hangs
    'pk-t4from-noram-nopia': ('diag-cart-8mbit.car',
                              ['--ram', '0', '--nopia', '--pokeyt4from', '4', '--con', 'SELECT:8'],
                              [roundsin(0.1, 7.9, 0), roundsin(8, 8.5, 1),
                               ('fn', 10, enters(8, 1.5, 'SPKNPBK'))]),
    'in-select-noram-held': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'SELECT:8:999'],
                             [roundsin(8, 8.5, 1), roundsin(8.5, 50, 0),
                              ('ev', 8.5, 16, 0xD200, 72, 'min', 1)]),
    'in-select-b1bad': ('diag-cart-8mbit.car', ['--stuck', '1:5:0', '--con', 'SELECT:8'],
                        [roundsin(0.1, 7.9, 0), roundsin(8, 8.5, 1)]),
    'in-select-ram': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--con', 'SELECT:8'],
                      [roundsin(0.1, 20, 0), ('ev', 8, 9.5, 0xD200, 172, 'min', 1)]),
    # ... with no RAM (a cover since the specific-diagnoses plan's Task D2:
    # the turns after the code; since Task 11 after the first pause's words,
    # spdone's P_TIMER): every line, the PIA's spoken, the rounds go on
    'pk-t4-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--pokeyt4dead'],
                    [ever(re.escape(chipline('PIA', 'OK')), 60), rounds(2, 260)]),
    # POKEY lost in the middle of a round (an XL/XE, out from 6 s: in the
    # pass's hold, timed on POKEY, which on a bus that reads $FF never
    # ended until a press: P's fix round 1, finding 2). Since the
    # flow-first plan's Task 11 the hold has the RAM screen's heartbeat
    # (show.asm's HBEAT and KBEAT: timer 2 alone, under a frame): it misses
    # at once, and the round starts again from the console bank, POKEY out
    # now: the speaker's round with the results page (SPKLINE by 9 s, its
    # RAM PASS), POKEY out's notice, then its turns and rounds; no key, no
    # hand-over (until Task 11 a known gap)
    # (the POKEY-out round from 6.04 s ends at about 61.6 s: 58.47 s less
    # its 2.96 s start, OUTXL's; so rounds(1, 70), the known gap's 60 s
    # asked before the cure was known)
    'pk-late-pass-xl-nokey': ('diag-cart-8mbit.car', XL3 + ['--nopokeyat', '6'],
                              [('out', '!hand-over at', 120), rounds(1, 70),
                               (9, SPKLINE), ever('RAM PASS', 12)]),
    # the same with bank 2's D4 bad (the plan's pk-late-b2d4-xl): at 6 s the
    # fault's code plays on POKEY (each note and gap timed on it, the same
    # heartbeat): the speaker's round by 9 s, its page with the RAM's line
    'pk-late-b2d4-xl': ('diag-cart-8mbit.car', XL3 + ['--nopokeyat', '6', '--stuck', '2:5:0'],
                        [('out', '!hand-over at', 70), rounds(1, 70),
                         (9, SPKLINE), ever('RAM: BANK 2 BAD, BIT 4', 12)]),
    # a 400/800's varying bus, POKEY out from 6 s (in the pass's hold), no
    # key: the hold's timer bit and the keys read anything, but nothing
    # hands over (each key read behind its probe at that frame: tick's
    # P_POKEYQ fails on the bus, the heartbeat misses; the hand-over's own
    # POKEY gate went with Mike's ruling F14-2), the rounds go on, and they
    # are POKEY out's
    'pk-late-pass': ('diag-cart-8mbit.car', BUS800 + ['--nopokeyat', '6'],
                     [('out', '!hand-over at', 120), rounds(2, 120),
                      ever(re.escape(chipline('PIA', 'OK')), 120)]),
    # (with START at 40 s: before Task 11 the pass stayed up to it, DEAD
    # TEST -- PASS at 30-36 s, and the press's refused hand-over began the
    # next round by 45 s; now the heartbeat ends the hold at 6 s, and START
    # at 40 s meets POKEY out's round's turns, which take it since the
    # three-ways plan's Task 5 (bank 1 proved; before, they read no input):
    # never a pass from 9 s, the hand-over at the press
    'pk-late-pass-xl': ('diag-cart-8mbit.car', XL3 + ['--nopokeyat', '6', '--con', 'START:40:1.6'],
                        [handed(40, 41.7),
                         (8.5, 40, '!DEAD TEST -- PASS')]),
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
    # POKEY out (sim.py's --nopokey): the show bank's probes fail, and the
    # speaker's round is in a bank of its own (the flow-first plan's Task 1,
    # call C2: the show bank's room): it goes on to SPKBK's $A003 with Y =
    # 0 (the bank's number from build/ridbanks.asm) in the round's first 6
    # s, on a 400/800 and on XL3
    'spkbk-enter': ('diag-cart-8mbit.car', ['--nopokey'], [('fn', 6, enters(0, 6, 'SPKBK'))]),
    'spkbk-enter-xl': ('diag-cart-8mbit.car', XL3 + ['--nopokey'],    # (6.22 s since Task 16's
                       [('fn', 6 + SA16XL, enters(0, 6 + SA16XL, 'SPKBK'))]),   # stage A)
    # The words on POKEY, then on the console speaker (Task PO; Mike,
    # 2026-12-18: never both at once; before, since the flow-first plan's
    # Task 12, each sample on both): with no RAM (the fault's phrase, then
    # each turn's) every phrase by 60 s on POKEY with the speaker still,
    # then again on the speaker with POKEY still, each speaker's word
    # changing it 200 times or more (measured: 484 at the fewest, the
    # letter e). RED on v0.16.27: no speaker's pass, the speaker in POKEY's
    **{f'wd-spk{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'], [twopass(60, n=200)])
       for x, m in (('', []), ('-xl', XL3))},
    # no click: each speaker's word starts and ends with the speaker still
    # (mkwords.py's ramps go to and from 7, the speaker's rest, and its
    # pin keeps the faint stretches there). 8 ms, not the plan's 20: the
    # speech itself starts 11.4 ms into a word at the soonest (d5) and ends
    # 10.5 ms before its end (bank), measured; a ramp to 8 would change
    # the speaker 4.9 ms in. (No XL twin: the ramps are the word files',
    # the same on every machine; wd-spk-xl plays the XL's words)
    'wd-spk-quiet': ('diag-cart-8mbit.car', ['--ram', '0'], [spk_ramps_quiet(0.008, 60)]),
    # Every way a phrase is spoken, on POKEY, then the same words on the
    # console speaker (Task PO; Mike, 2026-12-18: never both at once;
    # twopass): the no-RAM round's fault phrase and every turn's line (the
    # 400/800's seven, XL3's eight, to 70 s: the rounds 58.7 s and 67.7 s,
    # measured; v0.16.27 50.0 s and 58.1 s); a RAM fault's (bank 2, D3: the
    # 2 s wait after both); the pass's (inside its 15 s: show-pass); the
    # bad-PIA round's (NOPIABK: with no RAM "bank one bad", then the PIA
    # turn's "pia bad", the round's last, then the next round, SPKBK2's
    # sw_n; with the RAM good the PIA turn's alone); over-voltage's line
    # first, then the fault's (GTIA's collisions dead and POKEY's RANDOM:
    # SN_OV's way, POKEY there, its timers 3+4 the tune's). RED on v0.16.27
    # (one pass, the speaker in POKEY's words)
    **{f'po-{k}': ('diag-cart-8mbit.car', m, [twopass(t1, phrases=ph, n=200)])
       for k, m, t1, ph in (
           ('noram', ['--ram', '0'], 70, [['bank', 'd1', 'no_ram']]),
           ('noram-xl', XL3 + ['--ram', '0'], 70, [['bank', 'd1', 'no_ram']]),
           ('fault', ['--stuck', '4000-8000:4:0'], 25, [['bank', 'd2', 'bit', 'd3', 'bad']]),
           ('pass', [], 20, [['dead_test', 'pass']]),
           ('nopia', ['--nopia'] + NOPICK, 75, [['pia', 'bad']]),    # (NOPICK: nopress-nopia's)
           ('nopia-noram', ['--nopia', '--ram', '0'], 60, [['bank', 'd1', 'bad']]),
           ('ov', ['--gtiadead', '--pokeydead'], 30, [['check_supply'], ['gtia', 'bad']]))},
    # POKEY out with no RAM (a 400/800's varying bus, an XL's $FF): the
    # words on the speaker alone (POKEY's voice probe fails, the out rule
    # says out, P_WSYNC passes: spkbank2.asm, romid/turn.asm's rd_v; each
    # POKEY word skipped at its start, speak.asm's WSTART: Task PO): the
    # PIA's turn's line, the round's last, spoken (before Task 12 a POKEY-out
    # turn had no words)
    **{f'wd-nopokey{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nopokey'],
                          [twopass(260, phrases=[['bank', 'd1', 'no_ram']], n=200, pokey=False)])
       for x, m in (('', BUS800), ('-xl', XL3))},
    # ... with the RAM good: the speaker's first pause speaks the fault on
    # the speaker ("pokey bad": stage A's POKEY parts, all of them out),
    # then the turns (F14)
    **{f'wd-nopokey-ram{x}': ('diag-cart-8mbit.car', m + ['--nopokey'],
                              [twopass(60, phrases=[['pokey', 'bad']], n=200, pokey=False)])
       for x, m in (('', []), ('-xl', XL3))},
    # START or fire doesn't stop a word (C7, Mike's F2: only a probed
    # keyboard key does; START and fire act between words): START down 0.3
    # s in the first word of the first ROM turn's line (OD8's d, 11.28-11.67
    # s; XC0's c on the XL, 11.45-11.87 s: measured), the word plays whole;
    # a key without SHIFT (the A key, KBCODE $3F) cuts it (a cover: it did
    # before too)
    **{f'wd-start-noskip{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--con', f'START:{t}:0.3'],
                               [word_whole(t)])
       for x, m, t in (('', [], T_WORD), ('-xl', XL3, T_WORDXL))},
    'wd-fire-noskip': ('diag-cart-8mbit.car', ['--ram', '0', '--joy', f'FIRE:{T_WORD}:0.3'],
                       [word_whole(T_WORD)]),     # (fire: TRIG0, the same rule; no twin: START's has)
    # (any key without SHIFT, not SPACE alone: the spec's words exception, C7, ruling T4-3)
    **{f'wd-key-stops{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--kb', f'3F:{t}:0.3'],
                            [word_cut(t)])
       for x, m, t in (('', [], T_WORD), ('-xl', XL3, T_WORDXL))},
    # P_WSYNC, the speaker's voice probe with POKEY out, at the MiSTer's
    # turbo on the chip's line timing (the review of Task 12, I1; R19:
    # Mike's 2x, and 4x): alone from every bank's own bytes, a good ANTIC
    # passes from starts across the frame's end at 1x, 2x and 4x, and no
    # ANTIC or VCOUNT stuck fails it (pwsync_turbo). RED on 33c3848: at 4x
    # its first two line syncs were one now and then (two reads on one
    # line), and the frame's end arm read past VCOUNT's step at 111
    'wd-wsync-turbo': (None, [], [('fn', 0, pwsync_turbo)]),
    # The flow-first plan's Task 13: each input is read only after its chip
    # answers, at that frame or that beep (probe.asm: the keyboard after
    # P_POKEYQ, with P_TIMER2 or a kernel show's heartbeat, call C5; START,
    # SELECT, OPTION and fire after P_GTIA; the sticks after P_PIAF), and the
    # last resort, a stick left or right, where neither the keyboard nor the
    # console is trusted (the speaker's round alone: its keyboard untrusted
    # with POKEY there, as with timer 2 dead). GTIA out on a random bus
    # (BUS800, XE3) with the RAM good: no hand-over (audit #5: a random START
    # went on); a key still goes on (20 s: the second round's code, as the
    # first's is over), on a 400/800, BUS800 and XL3; row 22 by the groups
    # (C18) on the XL3, whose $FF bus fails P_GTIA (a GTIA that's there with
    # its console port dead shows this row in a picture); with no RAM the
    # round comes round (the tune no longer restarts on SELECT's noise); the
    # stick's down still gives SELECT (the code again: doom within a second)
    **{f'in-nogtia-{b}-s{n}': ('diag-cart-8mbit.car', bus + ['--nogtia', '--seed', str(n)],
                               [('out', '!hand-over at', 45)])
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    **{f'in-nogtia-key{x}': ('diag-cart-8mbit.car', m + ['--nogtia', '--kb', '21:20:0.5'],
                             [handed(20, 20.6)])
       for x, m in (('', []), ('-800', BUS800), ('-xl', XL3))},
    'in-nogtia-keys-row-xl': ('diag-cart-8mbit.car', XL3 + ['--nogtia'],
                              [ever(r'^22\|' + re.escape(K3KS) + '$', 10), never(r'^23\|.*=', 10)]),
    **{f'in-nogtia-noram{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nogtia'],
                               [rounds(2, 260)])
       for x, m in (('', BUS800), ('-xe', XE3))},
    'in-nogtia-down': ('diag-cart-8mbit.car', ['--nogtia', '--joy', f'DOWN:{T_LONG}:0.3'],
                       [('ev', T_LONG, T_LONG + 1, 0xD200, 121, 'min', 1)]),
    # ... and with ANTIC out too, no RAM (the turns' plain show: its keys,
    # lineshow.asm's WAYS3, read SELECT and OPTION only after P_GTIA): no
    # line ends early on SELECT's noise
    # The last resort. With POKEY out (Mike's ruling F14-2, which revised
    # F14's "nothing read", the POKEY-out design's D9) and GTIA out, the PIA
    # good: a stick left in the code (10 s: SPKBK from 4.63 s, 6.21 s on
    # XL3) goes on (the hand-over at 10.50 s, 10.59 s on XL3, measured; RED
    # on 7fa822c: no hand-over). With POKEY there and its keyboard
    # untrusted (timer 2 dead: P_TIMER2 fails, the speaker's round) and GTIA
    # out, a stick left goes on (in-last-t2); with the keyboard trusted
    # (POKEY good, the show bank; timer 4 dead, the speaker's round) a stick
    # left is no go-on (in-last-pokeyok, in-last-t4), and a key goes on in
    # the speaker's round with GTIA out (in-nogtia-t4key). (in-last-pokeyok
    # and in-last-t4* looked to 60 s; since the flow-first plan's Task 15
    # GTIA out goes on by itself after its third play, F6: 56.77 s with
    # POKEY good, 53.62 s with timer 4 dead, measured, in-nogtia-alone*: so
    # to 50 s, 18 s past the stick's 1.6 s; bench 1 of Task 15 met them)
    # (The three-ways plan's Task 4: the stick's way is its right, read wherever the PIA answers,
    # the keyboard trusted or not: in-last-pokeyok and in-last-t4*, once "no go-on", go on too; a
    # stick's left does nothing anywhere: in-left-*.)
    **{f'in-last{x}': ('diag-cart-8mbit.car', m + ['--nopokey', '--nogtia', '--joy', 'RIGHT:10:1.6'],
                       [handed(10, 11.7)])
       for x, m in (('', BUS800), ('-xl', XL3))},
    **{f'in-last-t2{x}': ('diag-cart-8mbit.car', m + ['--pokeyt2dead', '--nogtia', '--joy', 'RIGHT:30:1.6'],
                          [handed(30, 31.6)])
       for x, m in (('', []), ('-xl', XL3))},
    'in-last-pokeyok': ('diag-cart-8mbit.car', ['--nogtia', '--joy', 'RIGHT:30:1.6'],
                        [handed(30, 31.6)]),
    **{f'in-last-t4{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead', '--nogtia', '--joy', 'RIGHT:30:1.6'],
                          [handed(30, 31.6)])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'in-left-{k}': ('diag-cart-8mbit.car', f + ['--nogtia', '--joy', 'LEFT:30:1.6,S2LEFT:32:1.6'],
                        [('out', '!hand-over at', 50)])
       for k, f in (('pokeyok', []), ('t4', ['--pokeyt4dead']), ('t2', ['--pokeyt2dead']))},
    **{f'in-nogtia-t4key{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead', '--nogtia', '--kb', '21:30:1.6'],
                               [handed(30, 31.6)])
       for x, m in (('', []), ('-xl', XL3))},
    # GTIA out in the speaker's round (timer 4 dead) on a random bus: the
    # beeps' own looks (spkbank.asm's SPKTONE, spk_sil) read START and fire
    # with Y bit 7 set alone, which spk_k sets only where P_GTIA passed at
    # that look: no hand-over (RED on BASE: spk_k read START and fire from
    # the bus, and set bit 7)
    **{f'in-spk-nogtia-s{n}': ('diag-cart-8mbit.car',
                               BUS800 + ['--pokeyt4dead', '--nogtia', '--seed', str(n)],
                               [('out', '!hand-over at', 45)])
       for n in range(1, 13)},
    # ... and GTIA lost in the middle of the speaker's round (Task 13's
    # review I3: --nogtiaat 9, after spk_k's looks found it answering and
    # set Y bit 7): a beep's own look that reads START or fire down goes to
    # spk_k's look first (P_GTIA fails: bit 7 out), never straight on. No
    # hand-over, and the code plays on: SPKBK's stay 12.67 s on BUS800 and
    # a 400/800's fixed bus (one beep cut short at the look: 13.09 s with
    # GTIA good), 13.05 s on XE3, 13.09 s on XL3 (its $FF reads START up).
    # RED on 95efcdf: the hand-over at 9.01 s on BUS800 and the fixed bus
    # (a 400/800's $D0 reads START down), its stay 6.88 s; a look that cut
    # every beep (bit 7 kept when P_GTIA fails) ends the stay seconds early.
    # The bad-PIA round's speaker (SPKNPBK, the same source; bank 1 proved
    # with no store sets bit 7 too) the same: its stay 15.60 s (16.08 s with
    # GTIA good)
    # (NOPICK since Task 9b: sim.py's START at 1 s fell in SPKNPBK's first beep, 0.78-1.02 s,
    # which since the three-ways plan's Task 4 is a press there, ruling T2-4: the hand-over)
    **{f'in-spk-gtia-late{x}': ('diag-cart-8mbit.car',
                                m + ['--pokeyt4dead', '--nogtiaat', '9'] + NOPICK,
                                [('out', '!hand-over at', 45), stay(bk, lo, hi, 45)])
       for x, m, bk, lo, hi in [(f'-800-s{n}', BUS800 + ['--seed', str(n)], 'SPKBK', 12.4, 13.2)
                                for n in range(1, 7)]
       + [('', [], 'SPKBK', 12.4, 13.2), ('-xe', XE3, 'SPKBK', 12.4, 13.2),
          ('-xl', XL3, 'SPKBK', 12.4, 13.2), ('-np', ['--nopia'], 'SPKNPBK', 15.3, 16.2),
          ('-np-800', BUS800 + ['--nopia'], 'SPKNPBK', 15.3, 16.2)]},
    # ... the other look each way (Task 13's round-2 review, m1: at 9 s
    # SPKBK is in a pause, its words, and SPKNPBK in a tone, so each of the
    # above tries one look's jump): SPKBK with GTIA lost inside a tone (6.0
    # s: the first rlong, 5.82-6.42 s; the beep cut at 6.00 s, the stay
    # 12.66 s, 13.09 with GTIA good, measured on Task 14's build) and
    # SPKNPBK inside a pause (14.5 s: the first of its three, after the
    # closer; the stay 15.72 s, 16.08 good). Covers since a315167 (the
    # fix); the review's mutant A (SPKTONE's look straight to handover)
    # fails the first, spk_sil's the second
    'in-spk-gtia-late-tone': ('diag-cart-8mbit.car', ['--pokeyt4dead', '--nogtiaat', '6.0'],
                              [('out', '!hand-over at', 45), stay('SPKBK', 12.4, 13.2, 45)]),
    'in-spk-gtia-late-np-pause': ('diag-cart-8mbit.car',
                                  ['--nopia', '--pokeyt4dead', '--nogtiaat', '14.5'] + NOPICK,
                                  [('out', '!hand-over at', 45), stay('SPKNPBK', 15.3, 16.2, 45)]),
    # re-review R3: A1 failing late in a fault round, pinned after the fault.
    # tick's per-frame P_PIAF fails (A1 at 1: its sel way), and by ruling
    # I-N1 (Task 9's fix round 2: a probe that fails at any point of a
    # PIA-good round makes the rest of it a bad-PIA round) the round goes on
    # in NOPIABK at once (6.00 s): its rows (banks 2 and 3 NOT CHECKED (PIA))
    # after the fault, no held doom note in 8-20 s, the turns from 12 s with
    # the PIA named in its own (the round's last), and the next round a
    # bad-PIA round too (the plan's form, BANK 2 BAD at 12 and 20 s, came
    # before I-N1; RED on BASE: the stick read A1's PACTL, up and down held,
    # the screen off and the code restarting every frame)
    **{f'in-a1-late{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0', '--piaa1', '1', '--piaaat', '6'],
                          [(6.5, 12, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                           ('ev', 8, 20, 0xD200, 121, 'max', 2),
                           (12, r2 - 1, PIALINE),
                           (r2 + 0.1, r2 + 1.5, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)')])
       for x, m, r2 in (('', [], T_R2), ('-xl', XL3, T_R2XL))},
    # A dead chip's bus is never a press (Review Focus 1): POKEY, GTIA or the
    # PIA out on a random bus, the RAM good: no hand-over; with no RAM the
    # round comes round and no line ends early (never a restart)
    # (no PIA: NOPICK since task AT1: the round's serial lines go out with its
    # phrase now, not at its start, so NOPIABK looks at the inputs from 0.76 s,
    # not 1.03 s, and sim.py's own START at 1.0 s is a press)
    **{f'nopress-{c}-{b}-s{n}': ('diag-cart-8mbit.car', bus + [flag, '--seed', str(n)]
                                 + (NOPICK if c == 'nopia' else []),
                                 [('out', '!hand-over at', 45)])
       for c, flag in (('nopokey', '--nopokey'), ('nogtia', '--nogtia'), ('nopia', '--nopia'))
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    **{f'noreset-{c}-{b}-s{n}': ('diag-cart-8mbit.car', bus + ['--ram', '0', flag, '--seed', str(n)],
                                 [rounds(2, 260)])
       for c, flag in (('nopokey', '--nopokey'), ('nogtia', '--nogtia'), ('nopia', '--nopia'))
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # A good machine passes every probe at 1x, 2x and 4x (Review Focus 2;
    # covers): START goes on, bank 2's D5 stuck: at 20 s, the second round's
    # code on a 400/800 (its show from 19.88 s); on XL3 at 17 s, the first
    # round's quiet wait after its words (16.44-18.45 s: at 20 s its second
    # round's stage A runs, no key read); NOPICK, sim.py's START at 1 s off
    # (at 4x the show comes before it and it went on)
    **{f'in-good{x}': ('diag-cart-8mbit.car',
                       m + NOPICK + ['--stuck', '2:5:0', '--con', f'START:{t0}:0.5'] + t,
                       [handed(t0, t0 + 0.6)])
       for x, m, t, t0 in (('', [], [], 20), ('-xl', XL3, [], 17),
                           ('-turbo2', [], ['--turbo', '2'], round(20 + SA16, 2)),
                           ('-turbo4', [], ['--turbo', '4'], 21))},   # (Task 9b: at 4x round
    # 2's show from 20.31 s, measured, so START at 20 s met its round-start sample: held)
    # (turbo 2, Task 16: each stage A SA16 / 2 longer, two of them before the
    # press: round 2's show from 20.23 s, 17.61 s before; the press at the
    # same point of it)
    # START or fire between a phrase's words (Task 12's review M4: F2, C7):
    # read behind P_GTIA in spk_n, it stops the phrase as a key stops a
    # word, and with START let go since the round began, goes on: START
    # held across the first word's end ("bank", RAM good)
    **{f'wd-start-words{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0', '--con', f'START:{t}:0.6'],
                              [handed(t, t + 0.7)])
       for x, m, t in (('', [], T_BANK), ('-xl', XL3, T_BANKXL))},
    # The flow-first plan's Task 14 (F4, C8): a key, START, fire or stick 1
    # held at a round's start is a finding, never a block. The round's
    # start (main.asm) asks each group's chip and samples only the groups
    # that answer: one held plays the friendly warning (the border orange,
    # $28, and three pews on POKEY's voice and the speaker: signals.txt's
    # row 9), never red or the buzz. Stage A's sample (SPKBK2's s2_hd, with
    # bank 1 proved) keeps the held ones in R_STUCK and row 13 says HELD:
    # ...; the show, speaker and turn banks drop R_STUCK's groups, so any
    # other input goes on. START held from power-on (bank 2's D5 stuck: RAM
    # good): the warning, HELD: START, and a key goes on. The press at 10 s,
    # inside the first round's code (measured: the show from 2.93 s, 3.76 s
    # on XL3, to 13.87 s, 14.70 s; the plan's 20 s falls in the second
    # round's RAM test and stage A, 18.44-20.5 s, no key read there: every
    # round starts 0.75 s later with the warning)
    **{f'in-stuck-start{x}': ('diag-cart-8mbit.car',
                              m + ['--stuck', '2:5:0', '--con', 'START:0:999', '--kb', '21:10:0.5'],
                              [('ev', 0, 3, 0xD01A, 0x28, 'min', 1),
                               ever(r'^13\|HELD: START$', 10), ever(r'^22\|' + re.escape(K3KS) + '$', 10),
                               handed(10, 10.6)])
       for x, m in (('', []), ('-xl', XL3))},
    # ... a key held so: HELD: KEY, row 22 START=GO ON (C18's line for the
    # keyboard untrusted), START goes on (at 10 s: the second round's stage
    # A runs at 19.03-20.71 s on XL3)
    **{f'in-stuck-key{x}': ('diag-cart-8mbit.car',
                            m + ['--stuck', '2:5:0', '--kb', '3F:0:999', '--con', 'START:10:0.5'],
                            [ever(r'^13\|HELD: KEY$', 10),
                             ever(r'^22\|' + re.escape(K3CS) + r'\n23\|' + re.escape(K3SO) + '$', 10),
                             handed(10, 10.6)])
       for x, m in (('', []), ('-xl', XL3))},
    # ... and in the speaker's round (POKEY's timer 4 dead, RAM good: SPKBK
    # from 2.88 s, 3.71 s on XL3, to 15.95 s, 16.79 s, measured): START held,
    # a key goes on (spk_k: START and fire out as GTIA's port failing, the
    # key by its fresh bit); a key held, START goes on. Presses inside the
    # code, held 1.6 s (the speaker reads keys once a position)
    **{f'in-stuck-spk-{k}{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead'] + held + go,
                                [handed(8, 9.6)])
       for k, held, go in (('start', ['--con', 'START:0:999'], ['--kb', '21:8:1.6']),
                           ('key', ['--kb', '3F:0:999'], ['--con', 'START:8:1.6']))
       for x, m in (('', []), ('-xl', XL3))},
    # ... and in a bad-PIA round's turns with bank 1 proved (the PIA's A0
    # stuck: NOPIABK's code, then the turns, OD8's from 7.88 s to 12.46 s,
    # XC0's from 8.04 s to 12.63 s, measured): a key held, START in the line
    # goes on (rdisp: the keyboard not read, so the fresh bit comes). (Task 9b:
    # the held key's second look, T_LOOK2, and the PO pass: NOPIABK to 8.89 s,
    # OD8's display from 9.16 s, measured; START at 9 s met its read banks and
    # its first look down: no fresh bit; now 10.5 s, in either machine's line)
    **{f'in-stuck-np-key{x}': ('diag-cart-8mbit.car',
                               m + ['--piaa0', '0', '--kb', '3F:0:999', '--con', 'START:10.5:0.3'] + NOPICK,
                               [handed(10.5, 11.5)])
       for x, m in (('', []), ('-xl', XL3))},
    # Task 13's review M2: NOPIABK with GTIA's console port failing (XL3's
    # $FF bus) offered the stick's SELECT and OPTION, which it never reads:
    # its row 22 is KEY=GO ON alone (NOPIABK's results, from 1.75 s)
    'np-nogtia-keys-row-xl': ('diag-cart-8mbit.car', XL3 + ['--piaa0', '0', '--nogtia'] + NOPICK,
                              [ever(r'^22\|' + re.escape(K3K) + '$', 7), never(r'^23\|.*=', 7)]),
    # Task 14's review I1: rdisp found SELECT or OPTION down at one CONSOL
    # read, read CONSOL again to tell which, and went on to the suite when
    # neither read down there (a contact bouncing as it makes, or let go
    # between the reads): GOON stood after every read. Now one read decides
    # (its bits in A, the sticks' alike) and GOON stands behind the key's
    # and START/fire's reads alone (static_inputs walks every bank for it).
    # ... SELECT held so with no RAM: the turns go on (SELECT acts on a
    # fresh press only), every line of the round shown, the rounds come
    'in-stuck-select-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'SELECT:0:999'],
                              [rounds(2, 260), ever(re.escape(chipline('PIA', 'OK')), 200)]),
    # Task 14's review I2: stick 1 and fire held, half of R_STUCK (its
    # mutant C, neither sampled, passed every check above). Stick 1 down
    # held from power-on (RAM good, bank 2's D5 stuck): the warning's orange,
    # HELD: STK1 alone, START at 10 s goes on; fire held: HELD: FIRE, and no
    # more (ruling FR-2, the final review's I2: fire acts on no prompt, so
    # one held drops no console key: START at 10 s goes on, row 22 names all
    # three ways; before, the console keys went with it, START did nothing
    # and the row named SPACE and the stick alone).
    # Measured: the hand-over 10.01 s, the orange from 0.00 s
    **{f'in-stuck-{k}{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0', '--joy', f'{j}:0:999'] + go,
                            [('ev', 0, 3, 0xD01A, 0x28, 'min', 1), ever(rf'^13\|HELD: {name}$', 10),
                             ever(r'^22\|' + re.escape(row) + '$', 10), handed(10, 10.6)])
       # (both sticks held: no stick named; one alone leaves the other's ways, in-stuck-stick1)
       for k, name, j, go, row in (('stick', 'STK1 STK2', 'DOWN:0:999,S2DOWN', ['--con', 'START:10:0.5'], K3KC),
                                   ('stick1', 'STK1', 'DOWN', ['--con', 'START:10:0.5'], K3GO),
                                   ('fire', 'FIRE', 'FIRE', ['--con', 'START:10:0.5'], K3GO))
       for x, m in (('', []), ('-xl', XL3))},
    # ... SELECT or OPTION held so (ruling FR-1, the final review's I1: the
    # sample took START's bit alone, so one of these stuck was dropped
    # nowhere, its line down at every look, and the code again or the screen
    # off answered by no way at all, with no word of it): the warning, HELD:
    # and its name, the console keys' group dropped (row 22 the keyboard's
    # and the sticks' ways), SPACE at 10 s goes on. Their functions by the
    # other ways: controls.py's 3w-held-select-tones, 3w-held-option-flash
    **{f'in-stuck-{k.lower()}{x}': ('diag-cart-8mbit.car',
                                   m + ['--stuck', '2:5:0', '--con', f'{k}:0:999', '--kb', '21:10:0.5'],
                                   [('ev', 0, 3, 0xD01A, 0x28, 'min', 1), ever(rf'^13\|HELD: {k}$', 10),
                                    ever(r'^22\|' + re.escape(K3KS) + '$', 10), handed(10, 10.6)])
       for k in ('SELECT', 'OPTION') for x, m in (('', []), ('-xl', XL3))},
    # ... stick 1 down held in the speaker's round (POKEY's timer 4 dead):
    # START in the code goes on (spk_k reads no port A: the stick's
    # SELECT, and the last resort, out); with no RAM (no R_STUCK): the
    # warning, and the stick's SELECT, never fresh, ends no turn: every line
    # of the round, the PIA's last, then the next round (50.23 s; 9.8 s on
    # d594318, the held stick ending each round at its first turn)
    'in-stuck-stick-spk': ('diag-cart-8mbit.car', ['--pokeyt4dead', '--joy', 'DOWN:0:999',
                                                   '--con', 'START:8:1.6'], [handed(8, 9.6)]),
    'in-stuck-stick-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--joy', 'DOWN:0:999'],
                             [('ev', 0, 3, 0xD01A, 0x28, 'min', 1),
                              ever(re.escape(chipline('PIA', 'OK')), 62), rounds(1, 62)]),
    # (Task 9b: the PIA's line from 53.0 s, the next round 59.49 s, measured)
    # ... a key and START both held: HELD: START KEY, no go-on group left
    # (Task 14: the rounds came round, 16.22 s, 32.44 s, no hand-over; since
    # the flow-first plan's Task 15 F1 goes on by itself after the one play:
    # in-stuck-all below, and this one's hand-over at the round's end,
    # T_F1, measured there)
    # (The three-ways plan's Task 4: a stick's right is a way too, so "none left" needs both
    # sticks held as well: here, in-stuck-all-pass, in-stuck-pokeydead*, in-nogtia-pokeydead-key and
    # in-nogtia-t2-stick; with a stick free the round comes again: in-stuck-key-start-stick.)
    'in-stuck-key-start': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--con', 'START:0:999',
                                                   '--kb', '3F:0:999', '--joy', 'LEFT:0:999,S2LEFT:0:999'],
                           [ever(r'^13\|HELD: START KEY STK1 STK2$', 10), handed(T_F1 - 0.3, T_F1 + 0.3)]),
    # (its press at 30 s: in the second round's code, from 26 s; 40 s fell in the third's RAM test)
    'in-stuck-key-start-stick': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--con', 'START:0:999',
                                                         '--kb', '3F:0:999', '--joy', 'S2RIGHT:30:0.5'],
                                 [ever(r'^13\|HELD: START KEY$', 10), ever(r'^22\|' + re.escape(K3S) + '$', 10),
                                  rounds(1, 29), handed(30, 30.6)]),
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
    # every input held from power-on (RAM good, bank 2's D5 stuck: a fault
    # round in the show bank): HELD: START FIRE KEY STICK, row 22 NO KEYS: IT
    # GOES ON BY ITSELF (C18), the code once, its words and its quiet, then
    # on (T_F1, T_F1XL: the round's end, 16.23 s and 16.97 s on BASE, where
    # the next round came); and on a pass (START and a key held, nothing
    # bad): after its hold, at the first round's end (T_F1P)
    **{f'in-stuck-all{x}': ('diag-cart-8mbit.car',
                            m + ['--stuck', '2:5:0', '--con', 'START:0:999', '--kb', '3F:0:999',
                                 '--joy', 'FIRE:0:999,LEFT:0:999,S2LEFT:0:999'],
                            [ever(r'^13\|HELD: START FIRE KEY STK1 STK2$', 10),
                             ever(r'^22\|' + re.escape(NOKEYS) + '$', 10),
                             handed(t - 0.3, t + 0.3), ('fn', t + 1, plays_then_on(1))])
       for x, m, t in (('', [], T_F1), ('-xl', XL3, T_F1XL))},
    'in-stuck-all-pass': ('diag-cart-8mbit.car', ['--con', 'START:0:999', '--kb', '3F:0:999',
                                                  '--joy', 'LEFT:0:999,S2LEFT:0:999'],
                          [ever(r'^22\|' + re.escape(NOKEYS) + '$', 10),
                           handed(T_F1P - 0.3, T_F1P + 0.3)]),
    # ... POKEY a part bad, its round the show bank's (--pokeydead: RANDOM
    # stuck, stage A's R_ROMBAD bit 3; the round's probes pass), START and a
    # key held: no last resort either (the show bank's tick reads no stick),
    # so on after the one play (T_F1PD, T_F1PDXL). Task 15's review I1: the
    # door took bit 3 for the speaker's round, counted a last resort nobody
    # read, and the run came round for ever under NO KEYS (9c3ceba: the door
    # answered the round at 18.56, 37.11, 55.67 s, no hand-over); now the
    # speaker's round's own mark, bit 6 (SPKBK's spk_loop). With GTIA out
    # too and a key held (BUS800): F1's one play, not F6's three (9c3ceba:
    # doom.3 at 4.67, 22.78, 40.88 s, the hand-over 57.11 s; T_F1PDG)
    **{f'in-stuck-pokeydead{x}': ('diag-cart-8mbit.car',
                                  m + ['--pokeydead', '--con', 'START:0:999', '--kb', '3F:0:999',
                                       '--joy', 'LEFT:0:999,S2LEFT:0:999'],
                                  [ever(r'^13\|HELD: START KEY STK1 STK2$', 10),
                                   ever(r'^22\|' + re.escape(NOKEYS) + '$', 10),
                                   handed(t - 0.3, t + 0.3), ('fn', t + 1, plays_then_on(1))])
       for x, m, t in (('', [], T_F1PD), ('-xl', XL3, T_F1PDXL))},
    'in-nogtia-pokeydead-key': ('diag-cart-8mbit.car',
                                BUS800 + ['--pokeydead', '--nogtia', '--kb', '3F:0:999',
                                          '--joy', 'LEFT:0:999,S2LEFT:0:999'],
                                [handed(T_F1PDG - 0.3, T_F1PDG + 0.3),
                                 ('fn', T_F1PDG + 1, plays_then_on(1))]),
    # GTIA out, the RAM good (BUS800's random bus, XL3's $FF): the code three
    # times (the second and third with no RAM test between: the count is in
    # RAM; doom.3 at 2.82 s, 21.04 s, 39.26 s on BUS800), then on by itself
    # (F6: 56.77 s; 57.31 s on XL3; BASE: a round every 20.26 s, for ever); a key still goes on at once (in-nogtia-key
    # above, 20 s: in the second play). With no RAM never (a cover: nothing
    # goes on with bank 1 not proved, and there is nowhere to count): the
    # door is never asked (nodoor: Task 15's review M3, the door's RAMOK out
    # ping-ponged with no hand-over and passed), and the rounds come (a
    # round about every 50.5 s)
    **{f'in-nogtia-alone{x}': ('diag-cart-8mbit.car', m + ['--nogtia'],
                               [('fn', 150, plays_then_on(3))])
       for x, m in (('', BUS800), ('-xl', XL3))},
    'in-nogtia-alone-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--nogtia'],
                              [('out', '!hand-over at', 200), nodoor(200), rounds(2, 200)]),
    # ... in the speaker's round (POKEY there, a timer dead: no voice-1 doom
    # to count, so by the hand-over's time, measured). Timer 4 dead: the
    # keyboard trusted, three plays (T_F6T4). Timer 2 dead: the keyboard
    # untrusted (C5), the last resort left, a stick left or right (the PIA
    # good): three plays too (T_F6T2); with stick 1 held as well (R_STUCK:
    # no last resort) nothing is left: on after the one play (F1: T_F1T2S)
    'in-nogtia-alone-t4': ('diag-cart-8mbit.car', ['--nogtia', '--pokeyt4dead'],
                           [handed(T_F6T4 - 0.3, T_F6T4 + 0.3)]),
    'in-nogtia-alone-t2': ('diag-cart-8mbit.car', ['--nogtia', '--pokeyt2dead'],
                           [handed(T_F6T2 - 0.3, T_F6T2 + 0.3)]),
    'in-nogtia-t2-stick': ('diag-cart-8mbit.car', ['--nogtia', '--pokeyt2dead',
                                                   '--joy', 'LEFT:0:999,S2LEFT:0:999'],
                           [handed(T_F1T2S - 0.3, T_F1T2S + 0.3)]),
    # ... and in the bad-PIA round (GTIA and the PIA out, POKEY good: a key
    # left): its code, its lines and the PIA's code three times, NOPIABK
    # again each time (never the console bank's routing: a PIA that passed
    # its probe there would be read as the store, I-N1), then on (T_F6NP;
    # the door's three answers all NOPIABK: twice its round's start, then
    # its spk_n's hand-over; measured 59.70 s, 118.71 s, 177.72 s)
    'in-nogtia-alone-nopia': ('diag-cart-8mbit.car', ['--nogtia', '--nopia'],
                              [handed(T_F6NP - 0.5, T_F6NP + 0.5), again('NOPIABK', 3, T_F6NP + 1)]),
    # ... and the bad-PIA round's two marks of Task 15 (R_ROMBAD bit 5 on the
    # ways into its start that speak nothing, where spk_n's sp_n0 never sets
    # it: NOPIABK's show, SPKNPBK's FX1 store, ORA #$28), each with a run of
    # its own (Task 15's review M2: --static alone had them). One misread
    # (--piaglitch: the $04 read-back) sends the rest of the round to
    # NOPIABK (a pass: its tick's probe at 3 s, NOPIABK from 3.00 s, nothing
    # to say: the PIA alone) or to SPKNPBK (timer 4 dead: the speaker's
    # spk_k probe at 5 s, SPKNPBK from 5.16 s, no words there); GTIA lost at
    # 8 s, or out. At the door P_PIAF passes (one misread), so the mark alone
    # tells a bad-PIA round, and F6's code again is NOPIABK's (41.54 s, 55.89
    # s), never the console bank's routing (ruling I-N1); with either mark
    # out (a mutant) the door answered CONBK
    # (Task 16: the misread and GTIA's loss SA16 later, as the pass's show;
    # in -spk the misread SA16 later too (its review's M2), so it meets
    # spk_k's P_PIAF at the same point of the speaker's round, 3.08 s into
    # SPKBK, as on BASE: measured 7.762 s, SPKBK from 4.68 s, SPKNPBK from
    # 7.76 s, the door's answer 58.49 s; at 5 s it met that probe too, 0.59
    # s in, at 5.267 s, the answer 56.00 s)
    'np-glitch-door': ('diag-cart-8mbit.car',
                       ['--piaglitch', f'{3 + SA16:.3f}', '--nogtiaat', f'{8 + SA16:.3f}'] + NOPICK,
                       [('fn', 4 + SA16, enters(3 + SA16, 0.5, 'NOPIABK')),
                        again('NOPIABK', 1, 45 + SA16)]),
    'np-glitch-door-spk': ('diag-cart-8mbit.car',
                           ['--pokeyt4dead', '--nogtia', '--piaglitch', f'{5 + SA16:.3f}'] + NOPICK,
                           [('fn', 6 + SA16, enters(5 + SA16, 0.5, 'SPKNPBK')),
                            again('NOPIABK', 1, 58 + SA16)]),
    # Task 14's review 2, m1 (no dynamic check had them): OPTION in a
    # bad-PIA round's turn with bank 1 proved never goes on and starts no
    # round (the turns from about 7.1 s); and the stick in a no-RAM line
    # (rdisp's port A way): down the round again (rid-select's doom within
    # 6 s), up the screen off while held, no restart (rid-hold-option's
    # looks)
    'np-option': ('diag-cart-8mbit.car', ['--piaa0', '0', '--con', 'OPTION:9:1'] + NOPICK,
                  [('out', '!hand-over at', 14), ('fn', 14, norounds(14))]),
    'nr-down': ('diag-cart-8mbit.car', ['--ram', '0', '--joy', 'DOWN:29.5:0.3'],   # (rid-select's
                [('ev', 29.5, 35.6, 0xD200, 72, 'min', 1)]),                        # and rid-hold-
    # re-review R8: a dead chip's bus is never a stuck finding: GTIA, the
    # PIA or POKEY out on a random bus (BUS800, XE3), nothing held: no HELD:
    # line, never the warning's orange
    **{f'in-stuck-noise-{c}-{b}-s{n}': ('diag-cart-8mbit.car', bus + [flag, '--seed', str(n)]
                                        + (NOPICK if c == 'nopia' else []),   # (nopress-nopia's)
                                        [never('HELD:', 120), ('ev', 0, 120, 0xD01A, 0x28, 'max', 0)])
       for c, flag in (('nogtia', '--nogtia'), ('nopia', '--nopia'), ('nopokey', '--nopokey'))
       for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # POKEY out (sim.py's --nopokey: $D200-$D2FF read the empty bus, $D2 on
    # a 400/800, $FF on an XL/XE, anything with --emptyread noise; no sound,
    # no timer): the show bank's probes at phase 0's start (probe.asm's
    # P_POKEY0: RANDOM $FF 8 reads running with SKCTL 0; P_TIMER: timers 3
    # and 4's IRQ bit up, down and up again) fail, and its speaker loop runs
    # in the tune's place: the title row and SPKLINE, the code on GTIA's
    # speaker (CONSOL bit 3) by counted loops. Since the POKEY-out plan's
    # Task P2 (ruling F14) POKEY out stays in the dead test, RAM good or
    # not: no START goes on (before, with the RAM good, a fresh START did),
    # row 22's notice is on the speaker's screen, and the ROM phase's turns
    # follow the code on the plain show (before, they never came: its lines
    # were timed on POKEY): an OS line by 30 s (60 s), the store as the RAM
    # test left it (PACTL bit 1: in the turns). pk-out* have the cycle
    # itself. --pokeydead (rid-pokey: RANDOM $FF,
    # timers 3 and 4 alive) passes both probes: the tune and the words.
    # Since Mike's ruling F14-2 (pog-*) a press in the code goes on with the
    # RAM good (row 22 START=GO ON): none pressed here (its START at T_GO,
    # in F14's time a press that changed nothing, gone)
    'spk-nopokey-ram': ('diag-cart-8mbit.car', ['--nopokey'],
                        [(15, SPKLINE), (15, STARTKEY), toggles(2, 15, 200),
                         ('out', '!hand-over at', 30),
                         ('out', 'dead: ddra=$00 ddrb=$00 s=$00 pactl=$3A pbctl=$38', 30)]),
    'spk-nopokey-ff': ('diag-cart-8mbit.car', ['--ram', '0', '--nopokey', '--emptyread', 'ff'],
                       [(15, SPKLINE), (15, POKEYOUT), ever(r'OS \$', 30)]),
    # the RAM code on the speaker, at the tune's pitches (show.asm's
    # SPKTONE: AUDF n's, 63921 / 2(n + 1) Hz): bank 2, D4: doom (262, 262,
    # 185 Hz), two long (438), five short (888), the closer (AUDF 149: 213),
    # in the first round (the closer from 8.63 s; the second's doom from
    # 13.0 s, measured): row 20's beeps on the speaker in signals.txt
    # (sig_beeps: the signals' Task 14a)
    'spk-nopokey-b2d4': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--nopokey'],
                         [(15, SPKLINE),
                          beeps(0, round1(20, **B2D4), sig_beeps(20, 'dead', **B2D4))]),
    # ... and the codes on the speaker in their order, each beep's length
    # and the quiet after it (spknotes: the signals' Task 15, G5 and G6 on
    # the speaker too): bank 2 D4 (its -xl twin on XL3), and POKEY's (POKEY
    # out: stage A's R_ROMBAD bit 3; the marker's blips at 780 Hz on the
    # speaker, its own tone block sq_t40, never the charge's kind), over the
    # first round (round1), against the file's (sig_speaker). No -xl twin
    # for POKEY's: the chips' code path is the same on both machines
    # (spk-t4dead-fault-xl plays it on XL3)
    **{f'spk-code-{c}{x}': ('diag-cart-8mbit.car', m + a,
                            [(15, SPKLINE),
                             spknotes(0, round1(r, **k), sig_speaker(r, 'dead', **k))])
       for c, a, r, k, twin in (('b2d4', ['--stuck', '2:5:0', '--nopokey'], 20, B2D4, True),
                                ('pokey', ['--nopokey'], 27, {}, False))
       for x, m in (('', []), ('-xl', XL3))[:1 + twin]},
    # ... and its closer (the signals' Task 13; plan call P5): 1.2 s at
    # AUDF 149, 213 Hz (SPKTONE's 256 periods at most: at the tune's 220 Hz
    # they are 1.16 s), in the first round; the round's quiet counted in
    # half units (doom's 1.4 s: 172), so the second round's doom comes
    # from 13.0 s (13.9 s on the XL/XE), measured: the round by 12.5 s.
    # (The plan's 14 s would take in the second round's doom.) Against row
    # 20's beeps and row 6's closer on the speaker in signals.txt
    # (sig_beeps, sig_speaker: the signals' Task 14a), over the first round
    # (round1: its window from the file, so a --signals v16 build's shorter
    # round fits too: the signals' Task 15). v0.16: the closer 221 Hz for
    # 0.6 s
    **{f'spk-closer{x}': ('diag-cart-8mbit.car', m + ['--stuck', '2:5:0', '--nopokey'],
                          [beeps(0, round1(20, **B2D4), sig_beeps(20, 'dead', **B2D4)),
                           spkbeep(0, round1(20, **B2D4), *sig_speaker(6, 'dead')[0][:2])])
       for x, m in (('', []), ('-xl', XL3))},
    # a good POKEY never takes the speaker (no SPKLINE, CONSOL never
    # written $08 but by the words, which since the flow-first plan's Task
    # 12 play on both outputs: spk_only_words): P_POKEY0's first RANDOM read must come 9 POKEY cycles
    # or more after SKCTL 0 (the AHRM, p 112: 1s come in a bit a cycle).
    # v0.16's first build read it 6 cycles after: $FC on Altirra's 800, and
    # the speaker on Mike's real 800 and 800XL, both with good POKEYs. And
    # P_TIMER must set IRQEN bit 2 only after STIMER (sim.py latches bit 2
    # when it is set while timer 4 is on a 1-tick period, as it is from the
    # dead test's start). With the MiSTer's turbo (--turbo 2, 4: the CPU
    # that much faster, POKEY not) both waits must still be long enough.
    # And what the round does with POKEY good is seen (a run that shows
    # nothing proves nothing): the console's first line and its verdict,
    # which only a POKEY that passed both probes sends (the console and
    # not the screen: with --turbo the simulator's picture of a no-RAM
    # screen, made line by line in step with ANTIC, is the title row alone).
    # The turbo runs leave out sim.py's START at 1 s (its .car default
    # --pick, an old menu's): at 4x the pass's results are up by 0.7 s, and
    # since the flow-first plan's Task 2 a pass reads the keys, so it went
    # on to the suite, whose own beeps sound on the speaker
    **{f'spk-goodpokey{x}': ('diag-cart-8mbit.car', args,
                             [(12, '!' + SPKLINE), spk_only_words(0, 12),
                              ('out', 'serial: ' + TITLE, 12),
                              ('out', 'serial: DEAD TEST -- '
                               + ('FAULT' if '--ram' in args else 'PASS'), 12)])
       for x, args in (('', []), ('-noram', ['--ram', '0']), ('-xl', ['--xl']),
                       ('-xl-noram', ['--xl', '--ram', '0']),
                       ('-turbo2', ['--turbo', '2', *NOPICK]),
                       ('-turbo2-noram', ['--turbo', '2', '--ram', '0', *NOPICK]),
                       ('-turbo4', ['--turbo', '4', *NOPICK]),
                       ('-turbo4-noram', ['--turbo', '4', '--ram', '0', *NOPICK]))},
    # P_TIMER decides (sim.py's --pokeyt4dead: timer 4 never runs out,
    # RANDOM and timer 1 work, so P_POKEY0 passes). A dead timer 4 is a
    # fault (FX1, ruling R41: R39 reversed): stage A's P_TIMER sets
    # R_ROMBAD bit 3, and spk_loop sets it too with the RAM passed (call
    # P1), so the speaker's screen is red and plays POKEY's code: doom (263,
    # 263, 185 Hz), six long (331), one short (669: F_RSHORT, the charge's
    # third note's pitch), the closer (213), in the first round (the
    # second's doom at 14.6 s; 15.5 s on the XL/XE, before the signals'
    # Task 15): row 27's beeps on the speaker in signals.txt (sig_beeps: the
    # signals' Task 14a; beeps() takes 263 Hz for its 262 and so on, within
    # 6%), over the first round (round1: its window from the file). Never
    # the charge: its four notes in their order never play (nocharge: since
    # the signals' Task 15 POKEY's code opens with the chip marker's blips,
    # at the charge's last pitch, 780 Hz, so "786 Hz never" can't say it);
    # never a green border. A fresh START still goes on (the PIA is good).
    # With no RAM: the speaker's code, then the turns (spk-t4dead-noram:
    # Task D2). (v0.16, R39: a green border and the charge, every 3.94 s)
    # (Since the flow-first plan's Task 11 the round is the code, the fault
    # spoken at its first pause, then the next round, so START at T_GO
    # (17.34 s) met the end of the words (a key there only stops them) or
    # the next RAM test: the press moved into the second round's code,
    # T_T4GO, 22.5 s: SPKBK entered again at about 19.8 s on a 400/800,
    # 21.37 s on XL3, measured)
    **{f'spk-t4dead-fault{x}': ('diag-cart-8mbit.car',
                                m + ['--pokeyt4dead', '--con', f'START:{go}'],
                                [(ta, SPKLINE), ever(r'COLBK \$3[48]', 8 + d),
                                 never(r'COLBK \$C[8C]', go),
                                 beeps(0, round1(27), sig_beeps(27, 'dead')),
                                 nocharge(0, go),
                                 handed(go, go + 0.5)])
       for x, m, go, ta, d in (('', [], T_T4GO, T_A, SA16), ('-xl', XL3, T_T4GOXL, T_AXL, SA16XL))},
    # ... and the guard's own case (call P1; the whole-D3 review's R68, R46's
    # deferred check): POKEY out from T (sim.py's --nopokeyat) after stage A
    # passed it and before the show bank's probes. Stage A is done when the
    # console bank is entered (2.10 s; 2.94 s on the XL/XE), which starts
    # its serial send; the show bank's probes come after the send, about
    # 2.45 s (3.19 s): POKEY out by 2.44 s (3.1 s) takes the speaker, from
    # 2.48 s (3.2 s) on it passes the probes and is lost unseen (measured).
    # So stage A left R_ROMBAD 0, the show's probe fails, and spk_loop's
    # guard (RAMOK, then R_ROMBAD bit 3) is the only store that sets bit 3:
    # the speaker's screen red ($34, its flash $38) with POKEY's code on the
    # speaker (row 27's: sig_beeps, over the first round: round1), as
    # spk-t4dead-fault's, never green or the charge (nocharge); R_ROMBAD $08
    # on the dead: line. T is the window's middle: 2.27 s (3.07 s). The
    # guard taken out of spk_loop (a scratch build): both FAIL
    **{f'spk-pokeylate-fault{x}': ('diag-cart-8mbit.car', m + ['--nopokeyat', f'{t + d:.3f}'],
                                   [(4 + d, SPKLINE), ever(r'COLBK \$3[48]', 8 + d),
                                    never(r'COLBK \$C[8C]', round1(27)),
                                    beeps(0, round1(27), sig_beeps(27, 'dead')),
                                    nocharge(0, round1(27)),
                                    rombad(3, round1(27))])
       for x, m, t, d in (('', [], 2.27, SA16), ('-xl', XL3, 3.07, SA16XL))},
    # the same bus with the RAM good, where stage A's own POKEY check
    # (chips.asm) gives the verdict, the border and the code: P_POKEY0 is in
    # front of it too, so the noise can't pass there either (the final
    # review's finding: stage A's older check alone, RANDOM changing and
    # IRQST bit 0 at 0 once, passed 6 of these 12 seeds: a green border and
    # the charge on the speaker for a dead chip). Every seed: the speaker's
    # line, never green (COLBK $C8, or $CC in its flash), and on the
    # speaker the fault's code and nothing else in the first round: doom
    # (263, 263, 185 Hz), the marker's two blips (780: since the signals'
    # Task 15), 4 + 2 long (331), a short (669), the closer (213): row 27's
    # (sig_beeps, over the first round: round1); never the charge
    # (nocharge)
    **{f'spk-nopokey-noise-ram-s{n}': ('diag-cart-8mbit.car',
                                       ['--nopokey', '--emptyread', 'noise',
                                        '--seed', str(n)],
                                       [(15, SPKLINE), never(r'COLBK \$C[8C]', 30),
                                        beeps(0, round1(27), sig_beeps(27, 'dead')),
                                        nocharge(0, 30),
                                        ('out', '!hand-over at', 30)])
       for n in range(1, 13)},
    # FX12 (D3 Task 11, ruling R64): A1 at 0 or 1 from power-on with no RAM,
    # the PIA named every round. Its checks (rid-pia-a1-noram, -xl, -xe,
    # -quiet, -quiet-xl, rid-pia-a1h-noram, -xl: known gaps since Task 6,
    # the turns' stick read starting the round again at their first frame)
    # fold into the flow-first plan's Task 9's np-a1-noram* (with Task 9's
    # np-rom-* and np-nostate*, below the bad-PIA round's other checks).
    # with RAM, stage A's check (src/deadtest/chips.asm): row 12's PIA BAD
    # (no room there for more), a fault. With A1 the fault's screen can't
    # be read: the sticks' read (port A, PACTL bit 2) gets DDRA or PACTL,
    # whose bits 0 and 1 read 0, up and down held: the screen off and the
    # code begun again every frame (OPTION and SELECT). So the fault is
    # proved by no pass: never DEAD TEST -- PASS, never "dead test pass",
    # no hand-over (a pass hands over at about 17 s). Before the fix A1 at
    # 0 passed (DDRA and DDRB given one value at a time, each read back):
    # PASS shown and spoken, then the screen dark. A1 at 1 was a fault
    # already (the old check's DDRA was PACTL: $55 read back as $15, its
    # bits 0-5). Since FX8 (D3 Task 3) the OS row says NOT CHECKED
    # (a-xl-pia-a0's 400/800 twin: there the machine test came out right,
    # but the rule is the same on both machines)
    'c-pia-a0': ('diag-cart-8mbit.car', ['--piaa0', '0'] + NOPICK,
                 [(4, 'ANTIC OK  GTIA OK  POKEY OK  PIA BAD'), (4, 'DEAD TEST -- FAULT'),
                  (4, 'OS        NOT CHECKED')]),
    # FX8 (D3 Task 3; ruling R43): stage A has the PIA's verdict before the
    # machine test (ramcode.asm's rstart: R_ROMBAD 0, then the round's
    # probe's, P_PIAF, from its entry, Y 2: the flow-first plan's Task 6;
    # chips.asm's ch_pia until then), and with the PIA bad the OS is not
    # judged: no MACHTEST, no
    # OS read, row 9 OS NOT CHECKED, rows 10 and 11 blank, R_ROMBAD bit 0
    # clear, so the round's code and phrase are the PIA's. On an XL/XE with
    # A0 at 0 port B is out of reach ($D301 is $D300), so before FX8 the
    # machine test's PB0 write landed on port A, the XL/XE was taken for a
    # 400/800 and its OS read as three unknown chips: "rom bad" (one long,
    # three short), PIA BAD shown and never spoken (Mike's answer 6). An
    # inverse word reads lowercase on the sim's screen (unknown), and the
    # serial console's copy uppercase (UNKNOWN). The PIA's code: since the
    # flow-first plan's Task 9 in its own turn, the round's last (call C4):
    # its four long ones (F_RLONG 96) at 45.55-47.94 s on the XL, its words
    # at 52.94 s (task MR's build, measured: 2.4 s later than Task 9's
    # 43.14-45.54 s and 50.53 s, the round's results held 6 s, ruling MR-3;
    # bench 1 found the long ones and the words past this check's 47 s and
    # 52 s), and none before (the round's results play none: the PIA
    # its only bad part); before, in the round's tune (its long ones
    # 3.47-5.92 s).
    # (Before FX8: stage A over at 2.12 s, the ROM's code, one long and
    # three short, and "rom bad".) Its 400/800 twin is c-pia-a0. A0 at 1
    # (port A out of reach) told the machine right and spoke the PIA
    # before FX8 too: a cover (since FX8 its OS row says NOT CHECKED too)
    'a-xl-pia-a0': ('diag-cart-8mbit.car', XL3 + ['--piaa0', '0'] + NOPICK,
                    [(4, 'OS        NOT CHECKED'), never(r'unknown', 20),
                     ('out', '!UNKNOWN', 20),
                     spoken(['pia', 'bad'], 64), unspoken(['rom', 'bad'], 64),
                     ('ev', 47.0, 52.0, 0xD200, 96, 'min', 4),       # (Task 9b: the PIA's four
                     ('ev', 1, 52.0, 0xD200, 96, 'max', 4)]),        # long at 48.02-50.41 s)
    'a-xl-pia-a0h': ('diag-cart-8mbit.car', XL3 + ['--piaa0', '1'] + NOPICK,
                     [never(r'unknown', 20), spoken(['pia', 'bad'], 64)]),
    # c-pia-a1 and -a1h (above: A1 with RAM): what is seen (the run itself
    # proved): the RAM test's first screen, then the fault's red border
    # (COLBK $34 or $38). Since the flow-first plan's Task 8 the round is
    # the bad-PIA round's (NOPIABK: no sticks read, so the screen stays and
    # the round comes round: np-a1-*); NOPICK, as there: sim.py's START at
    # 1 s falls in its tune and would go on (bank 1 proved)
    'c-pia-a1': ('diag-cart-8mbit.car', ['--piaa1', '0'] + NOPICK,
                 [(25, '!DEAD TEST -- PASS'), unspoken(['dead_test', 'pass'], 25),
                  ('out', '!hand-over at', 25),
                  (1, 'TESTING THE RAM'), ever(r'COLBK \$3[48]', 25)]),
    'c-pia-a1h': ('diag-cart-8mbit.car', ['--piaa1', '1'] + NOPICK,
                  [(25, '!DEAD TEST -- PASS'), unspoken(['dead_test', 'pass'], 25),
                   ('out', '!hand-over at', 25),
                   (1, 'TESTING THE RAM'), ever(r'COLBK \$3[48]', 25)]),
    **{f'go-nopia-noise-{m}-{r}-s{n}': ('diag-cart-8mbit.car',
                                         bus + ['--nopia', '--seed', str(n),
                                                '--con', 'START:3:10'] + KEYS4 + ram
                                         + (NOPICK if r == 'good' else []),
                                         [handed(3, 3.5)] if r == 'good'
                                         else [('out', '!hand-over at', 45)])
       for m, bus in (('800', BUS800), ('xe', XE3))
       for r, ram in (('good', []), ('bad', ['--stuck', '1:5:0']), ('none', ['--ram', '0']))
       for n in range(1, 13)},
    # no key, the RAM good, the PIA out: never a pass (NOPIABK's round is a
    # fault: the PIA), so no pass's hold to go on from, and no key: never
    # on. (Before Task 8 a chance pass, stage B's S 0 by chance, held its 15
    # s and its hand-over met the gate: covers, ruling R51.) NOPICK: sim.py's
    # START at 1 s falls in NOPIABK's tune and would go on. The pass is the
    # verdict's, row 20, and the serial console's line (Task V1's fix round
    # 2: a snapshot 0.03 s after the console bank's start, seed 7 on the
    # 400/800, walked the display list straight through the bank's text
    # table, DEAD TEST -- PASS among its lines in row 18: not a verdict)
    **{f'go-nopia-pass-{m}-s{n}': ('diag-cart-8mbit.car',
                                   bus + ['--nopia', '--seed', str(n)] + NOPICK,
                                   [(T_NP, 'DEAD TEST -- FAULT'), never(r'^20\|DEAD TEST -- PASS', 60),
                                    ('out', '!serial: DEAD TEST -- PASS', 60),
                                    ('out', '!hand-over at', 60)])
       for m, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # the overvolt run's faults at once (the PIA and GTIA out: GTIA's
    # CONSOL reads the bus, START by chance; every bank's D3 stuck at 0, so
    # bank 1 never proved; the $E000 chip unsteady), no key: never on in 120
    # s (with the gate gone, R31's S is the whole rule: a cover since Task 8)
    **{f'go-overvolt-{m}-s{n}': ('diag-cart-8mbit.car',
                                 bus + ['--nopia', '--nogtia', '--stuck', '0000-10000:4:0',
                                        '--romflaky', 'E000-F000:1', '--seed', str(n)],
                                 [('out', '!hand-over at', 120)])
       for m, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
    # Over-voltage first (the specific-diagnoses plan's Task D1; Mike: "overvolt
    # should be first and most important on screen and talking"): two or
    # more unrelated parts bad in one round (framemac.asm's OVERVOLT, the
    # rule's table in DEVELOPMENT) and the verdict row reads MANYLINE, the
    # serial console's verdict too, and "check the power supply"
    # (check_supply, a word no key stops: with GTIA out a 400/800's bus reads
    # START pressed) is the round's first word, before the tune.
    # ov-*: the fault core's overvolt.flt (OVFLT: the PIA and GTIA out, D3
    # stuck in every bank, the $E000 chip unsteady) on a 400/800's varying
    # bus, an XL's $FF and a 130XE's varying one: no usable RAM, so the rule
    # is the fresh probes' (P_PIAF, P_GTIA0). Row 20 within 60 s (on a
    # varying bus OPTION and up read pressed three frames in four: the
    # screen is off then), the word first and whole (OVWHOLE: 1.1 s of its 1.17),
    # never DEAD TEST -- FAULT in row 20. On the XL also: the serial
    # verdict, a turn's screen with it (row 9 an OS line), and the word
    # again in the second round (from 50 s)
    **{f'ov-{m}-s{n}': ('diag-cart-8mbit.car', bus + OVFLT + ['--seed', str(n)],
                        [ever(MANYROW, 60), firstword('check_supply', 60, OVWHOLE),
                         never(r'^20\|DEAD TEST -- FAULT', 60)]
                        + ([('out', 'serial: ' + MANYLINE, 60),
                            ever(r'^ 9\|OS \$[0-9A-F]{4} .*\n(?:.*\n)*?20\|MANY FAULTS', 60),
                            wordcount('check_supply', 2, 70)] if m == 'xl' else []))   # (Task 9b:
    # round 1 to after its PIA's "pia bad" at 59.3-61 s, measured: the second word after 60 s)
       for m, bus in (('800', BUS800), ('xl', XL3), ('xe', XE3)) for n in (1, 2, 3)},
    # no RAM at all and two chips out (the PIA and GTIA): the same, by the
    # fresh probes, on the XL and on the 400/800: there with the simulator's
    # steady bus (the address's high byte: GTIA's CONSOL reads $D0, OPTION
    # held, so the screen stays off: the word and the serial line) and with
    # a varying one (row 20 within 60 s, as ov-800's)
    **{f'ov-noram{t}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nopia', '--nogtia'],
                        ([] if t == '' else [ever(MANYROW, t1), never(r'^20\|DEAD TEST -- FAULT', t1)])
                        + [firstword('check_supply', t1, OVWHOLE)]
                        + ([] if '800' in t else [('out', 'serial: ' + MANYLINE, t1)]))
       for t, m, t1 in (('', [], 20), ('-xl', XL3, 20), ('-800-s1', BUS800 + ['--seed', '1'], 60))},
    # no RAM, the PIA's A0 at 0 and POKEY's timer 4 dead: the speaker's
    # screen (bank 1 bad there is always two parts)
    'ov-noram-spk': ('diag-cart-8mbit.car', ['--ram', '0', '--piaa0', '0', '--pokeyt4dead'],
                     [ever(r'^ 1\|' + re.escape(MANYLINE) + r'\n 2\|' + re.escape(SPKLINE), 20),
                      nowords(20)]),
    # with the RAM good, from stage A's results: GTIA's collisions dead and
    # POKEY's RANDOM and timer 1 dead (its timers 3+4 run: the tune and the
    # words): row 20, the word first, then at the first pause the fault's
    # own phrase (GTIA's, the lowest bit) and the serial console's lines
    # with the verdict
    **{f'ov-chips{t}': ('diag-cart-8mbit.car', m + ['--gtiadead', '--pokeydead'],
                        [ever(MANYROW, 20), firstword('check_supply', 20, OVWHOLE),
                         spoken(['check_supply', 'gtia', 'bad'], 30),
                         never(r'^20\|DEAD TEST -- FAULT', 30),
                         ('out', 'serial: ' + MANYLINE, 30)])
       for t, m in (('', []), ('-xl', XL3))},
    # a key can't stop it: START held from power-on (GTIA dead and the PIA's
    # A0 at 0: nothing goes on), the word still whole
    'ov-nokey': ('diag-cart-8mbit.car', ['--gtiadead', '--piaa0', '0', '--con', 'START:0:999'],
                 [ever(MANYROW, 20), firstword('check_supply', 20, OVWHOLE),
                  ('out', '!hand-over at', 20)]),
    # POKEY there with its timer 4 dead (the speaker's screen with its keys)
    # and GTIA's collisions dead: the verdict in row 1 too. Since the
    # flow-first plan's Task 11 POKEY's voice speaks at the code's first
    # pause, and in an over-voltage round "check the power supply" first
    # (its fix round 1, ruling T11-1: Mike's D1), then the fault's part
    # ("gtia bad": stage A's lowest bit); with no RAM (POKEY and the RAM
    # are two parts, GTIA a third) the same, the part "bank one no ram"
    'ov-pokeyt4': ('diag-cart-8mbit.car', ['--pokeyt4dead', '--gtiadead'],
                   [ever(r'^ 1\|' + re.escape(MANYLINE) + r'\n 2\|' + re.escape(SPKLINE), 20),
                    firstword('check_supply', 22, OVWHOLE),
                    spoken(['check_supply', 'gtia', 'bad'], 25)]),
    **{f'ov-pokeyt4-noram{x}': ('diag-cart-8mbit.car',
                                m + ['--ram', '0', '--pokeyt4dead', '--gtiadead'],
                                [firstword('check_supply', 22, OVWHOLE),
                                 spoken(['check_supply', 'bank', 'd1', 'no_ram'], 25)])
       for x, m in (('', []), ('-xl', XL3))},
    # One fault alone never raises it (NOTOV: no row 20 or row 1 with it, no
    # serial line, the word never). The PIA out alone, which on a 400/800's
    # and a 130XE's varying bus reads as bad RAM rows too (banks 2 and 3's
    # results are read from it: the rule doesn't count them then). NOPICK
    # in every bad-PIA round here (the PIA out, ov-not-single-piaa0, -piaa1-xl
    # and -piadead: Task 8's re-review, carried into Task V1): sim.py's START
    # at 1 s falls in the bad-PIA round's tune and goes on (bank 1 proved),
    # so without it the round's word and serial line were never judged
    **{f'ov-not-pia-{m}-s{n}': ('diag-cart-8mbit.car', bus + ['--nopia', '--seed', str(n)] + NOPICK,
                                NOTOV)
       for m, bus in (('800', BUS800), ('xe', XE3), ('xl', XL3)) for n in (1, 2, 3)},
    # a single RAM fault (bank 2's D4, the RAM passed; bank 1's D4 and no
    # RAM at all, a no-RAM round: the fresh probes pass, through its turns'
    # screens), GTIA out and GTIA's collisions dead, POKEY out and its
    # timer 4 dead, ANTIC's VCOUNT stuck (the word and the serial line
    # only: the kernel finds no row then and the simulator draws the bank's
    # text table, the verdict's line among its lines), an OS chip unsteady,
    # the PIA's A0 or A1 stuck or its direction registers dead
    **{f'ov-not-single-{k}': ('diag-cart-8mbit.car', f, NOTOV[1:] if 'antic' in k else NOTOV)
       for k, f in (('ram2', ['--stuck', '2:5:0']), ('ram1', ['--stuck', '1:5:0']),
                    ('ram1-xl', XL3 + ['--stuck', '1:5:0']),
                    ('noram', ['--ram', '0']), ('noram-xl', XL3 + ['--ram', '0']),
                    ('gtia-800', BUS800 + ['--nogtia']), ('gtia-xl', XL3 + ['--nogtia']),
                    ('gtiadead', ['--gtiadead']),
                    ('pokey-800', BUS800 + ['--nopokey']), ('pokey-xl', XL3 + ['--nopokey']),
                    ('pokeyt4', ['--pokeyt4dead']), ('pokeydead', ['--pokeydead']),
                    ('antic', ['--vcountstuck', '0']), ('antic-xl', XL3 + ['--vcountstuck', '0']),
                    ('rom', ['--romflaky', 'E000-F000:1']),
                    ('piaa0', ['--piaa0', '0'] + NOPICK),
                    ('piaa1-xl', XL3 + ['--piaa1', '1'] + NOPICK),
                    ('piadead', ['--piadead'] + NOPICK))},
    # a pass never (a cover)
    'ov-not-pass': ('diag-cart-8mbit.car', [], NOTOV),
    # POKEY's fault named by part (the specific-diagnoses plan's Task D2):
    # stage A keeps the parts (R_POKPARTS) and writes the detail row (row 15),
    # POKEY's row works them out again with no RAM (row.asm: the op- checks),
    # the words name them (mkromid.py's pokey_text, pokey_words). POKEY out
    # (pd-out-*): NOT THERE on stage A's page, never a timer: on a 400/800's
    # varying bus P_POKEY0 fails; on an XL's $FF bus it passes and RANDOM,
    # timer 2 and timers 3+4 are all dead (P_POKEYOUT's out rule, not three
    # parts)
    **{f'pd-out-{m}': ('diag-cart-8mbit.car', bus + ['--nopokey'] + PAGEPEEK,
                       [never(r'POKEY .*TIMER', t1), pokpage(0, t1)])
       for m, bus, t1 in (('800', BUS800, 50), ('xl', XL3, 55))},
    # timer 4 dead (--pokeyt4dead: the show's P_TIMER fails, the speaker's
    # round): with the RAM good the speaker's screen has stage A's detail
    # row under its line (sim.py numbers a ROM display list's text lines:
    # 1 and 2), and the page; with no RAM the speaker's round goes on to the
    # turns after the code (Task D2: no RAM anywhere, as with POKEY out), and
    # the turn names it and says it
    # (Since the flow-first plan's Task 11 the speaker's screen with the RAM
    # good is the results page: SPKLINE its line 2, stage A's detail row
    # among its rows; before, sp_dlp's lines 1 and 2)
    **{f'pd-t4{x}': ('diag-cart-8mbit.car', m + ['--pokeyt4dead'] + PAGEPEEK,
                     [ever(r'^ 2\|' + re.escape(SPKLINE) + r'\n(?:.*\n)*?\d+\|'
                           + re.escape(pokline(8)) + '$', 8),
                      pokpage(8, 8), never('NOT THERE', 8)])
       for x, m in (('', []), ('-xl', XL3))},
    # RANDOM stuck and timer 1 dead (--pokeydead, the fault core's "RANDOM+T1
    # dead": its timers 3+4 run, the show's probes pass): two parts of one
    # chip, both named within 40 columns (Review Focus 3), and one fault
    # (ov-not-single-pokeydead). With the RAM good the results screen's row
    # 15, the words at the fault's pause, the serial console's row; with no
    # RAM the turn's line on the kernel show, its words, the console's line
    **{f'pd-random-t1{x}': ('diag-cart-8mbit.car', m + ['--pokeydead'],
                            [ever(r'^15\|' + re.escape(pokline(3)) + '$', 6 + d),
                             spoken(pokwords(3), 20 + d), ('out', 'serial: ' + pokline(3), 15 + d)])
       for x, m, d in (('', [], SA16), ('-xl', XL3, SA16XL))},     # (+ d: Task 16's stage A)
    # three parts (--pokeydead --pokeyt4dead: RANDOM, timers 1 and 4; timer
    # 2 alive, so POKEY is there): the speaker's detail row with the RAM
    # good, the turn's line and words with none
    'pd-three': ('diag-cart-8mbit.car', ['--pokeydead', '--pokeyt4dead'] + PAGEPEEK,
                 [ever(r'^ 2\|' + re.escape(SPKLINE) + r'\n(?:.*\n)*?\d+\|'
                       + re.escape(pokline(11)) + '$', 8),
                  pokpage(11, 8)]),
    # the keys row (frame.asm, row 22) with the RAM passed and the PIA bad
    # (A0 at 0 from power-on: the bad-PIA round, NOPIABK): ANY KEY=GO ON,
    # never NO GO ON (PIA), nor NO GO (PIA) (the shape Mike chose for a PIA
    # line of that kind, task MR's ruling MR-2): a fresh key goes on with
    # bank 1 proved (the hand-over's PIA gate and its row went with the
    # flow-first plan's Task 8: C11, R31; before, NO GO ON (PIA), call P6).
    # On the XL/XE, and its 400/800 twin (NOPICK: sim.py's START at 1 s
    # would go on)
    **{f'keys-pia-bad{t}': ('diag-cart-8mbit.car', m + ['--piaa0', '0'] + NOPICK,
                            [never(r'NO GO (?:ON )?\(PIA\)', 20),
                             ever(r'^22\|' + re.escape(K3NPGO) + '$', 20)])
       for t, m in (('', XL3), ('-800', []))},
    # the keys row with bank 1 bad (the specific-diagnoses plan's Task D4):
    # bank 1's D4 stuck (B1BAD) under banks 2 and 3 OK (a 48K 400/800, the
    # XL/XE, the 130XE setting), or with nothing above it (-16k: a 16K
    # 400/800 on its varying bus, Mike's MiSTer 800 of 2026-12-12; no bank
    # good, so the ROM phase's turns follow the code, their kernel show's
    # row 22 too), or bank 1 with no RAM at all under good banks 2 and 3
    # (-hole: S $FF, so S alone can't tell it from no RAM): row 22 is K3 B1
    # from the first results on, never K3 NORAM, round after round.
    # The twins: no RAM anywhere, K3 NORAM, on the show bank's screen and
    # the turns', never K3 B1.
    **{f'keys-b1bad{t}': ('diag-cart-8mbit.car', m,
                          [(6 + SA16XL, r5), (6 + SA16XL, r6), (6 + SA16XL, r7),   # (Task 16:
                           ever(keysrow(K3B1), 6 + SA16XL),                        # stage A)
                           never(keysrow(K3NORAM), 45)] + more)
       for t, m, r5, r6, r7, more in (
           ('', B1BAD, 'BANK 1 $0000-$3FFF  BAD', 'BANK 2 $4000-$7FFF  OK',
            'BANK 3 $8000-$9FFF  OK', []),
           ('-xl', XL3 + B1BAD, 'BANK 1 $0000-$3FFF  BAD', 'BANK 2 $4000-$7FFF  OK',
            'BANK 3 $8000-$9FFF  OK', []),
           ('-xe', XE3 + B1BAD, 'BANK 1 $0000-$3FFF  BAD', 'BANK 2 $4000-$7FFF  OK',
            'BANK 3 $8000-$9FFF  OK', []),
           ('-16k', BUS800 + ['--ram', '0x4000'] + B1BAD, 'BANK 1 $0000-$3FFF  BAD',
            'BANK 2 $4000-$7FFF  NO RAM', 'BANK 3 $8000-$9FFF  NO RAM',
            []),
           ('-hole', ['--hole', '0000-4000'], 'BANK 1 $0000-$3FFF  NO RAM',
            'BANK 2 $4000-$7FFF  OK', 'BANK 3 $8000-$9FFF  OK', []))},
    **{f'keys-b1bad-noram{t}': ('diag-cart-8mbit.car', m + ['--ram', '0'],
                                [ever(keysrow(K3NORAM), 45), never(keysrow(K3B1), 45)])
       for t, m in (('', []), ('-xl', XL3))},
    # a good PIA goes through the gate on time: GTIA dead (a fault with the
    # RAM good, stage A's check: the round waits for a key), a key at 20 s,
    # on at 20.0-20.5 s to the suite's RAM test. On the XL/XE through the
    # gate's DDRB writes (port B is its MMU: they must change no pin, so
    # the OS ROM, BASIC and the self-test stay as they were): its machine
    # found and test 1 passed (Review Focus 2 and 3; test 1 from 118.5 s,
    # after the RAM summary's three rounds of GTIA's code, measured: by
    # 110 s before the signals' Task 16a lengthened the code). Covers: they
    # pass without the gate too
    'go-pia-ok': ('diag-cart-8mbit.car', ['--gtiadead', '--kb', '21:20:0.2'],
                  [handed(20, 20.5), (45, FOUND48)]),
    'go-pia-ok-xl': ('diag-cart-8mbit.car', XL3 + ['--gtiadead', '--kb', '21:20:0.2'],
                     [handed(20, 20.5), (45, '#xl/xe#'), (122 + T1XXL, ' 1|PASS\n')]),
    # c-pia-*'s select faults (A0 or A1 at either level, from power-on) with
    # the RAM good and a key in the bad-PIA round's tune (T_NP: NOPIABK's
    # from 0.75 s), on both machines: on (the flow-first plan's Task 8, C11
    # and R31: bank 1 proved by sbns, the PIA's gate gone; before, never
    # on, and v0.16 on the XL/XE went on at 12.01 s through no gate at all),
    # and the suite's boot proves the PIA again and names it (its own
    # P_PIAF: Task 7). (The -xl twins were also D3 Task 5's go-xl-pia-a0,
    # -a0h, -a1, -a1h, the same runs: those names dropped for the twin
    # rule's.) NOPICK: sim.py's START at 1 s would go on first
    **{f'c-pia-{x}-key{t}': ('diag-cart-8mbit.car',
                             m + [opt, lv, '--kb', f'21:{T_NP}:0.2'] + NOPICK,
                             [handed(T_NP, T_NP + 0.5), (T_NP + 40, '#xl/xe#' if t else FOUND48)])
       for x, opt, lv in (('a0', '--piaa0', '0'), ('a0h', '--piaa0', '1'),
                          ('a1', '--piaa1', '0'), ('a1h', '--piaa1', '1'))
       for t, m in (('', []), ('-xl', XL3))},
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
                             (k + 40, FOUND48 if t else '#xl/xe#')])
       for t, m, k in (('', XL3, 61.0), ('-800', [], 52.5))},   # (Task 9b: XL3's next round's
    # NOPIABK from 58.65 s, measured, "pia bad" on the speaker too since Task PO: at 57.5 s the
    # key stopped that word, C7, and the turns began again; 2.35 s into the results, as before)
    # a PIA that fails after stage A passed it (A0's pin at 1 from 5 s on,
    # 6 s on the XL/XE: a contact that lets go in the pass's hold; fs branch
    # 4c) is named. (On the XL/XE at 5 s it meets "dead test pass" between
    # its words, 5.47 s: since the flow-first plan's Task 8 the show bank's
    # spk_n sends the rest on to NOPIABK, whose round then runs the turns.)
    # The pass holds its
    # 15 s; at its end (17.35 s on the 400/800, 18.09 s on the XL/XE;
    # 17.44 s and 18.19 s with espeak's words)
    # comes, since the flow-first plan's Task 2, the next round, whose
    # probe finds the PIA bad (since Task 8 its round is NOPIABK's, stage A
    # told: its row 12, R_ROMBAD bit 4); before Task 2 the hand-over met
    # the gate there, whose ho_pia, the RAM passed, set the same (ruling
    # R50, gone with the gate in Task 8). The round then: a fault, row 22
    # ANY KEY=GO ON (Task 8: a fresh key goes on, bank 1 proved; it was NO
    # GO ON (PIA)), row 12 and
    # the serial console's copy of it PIA BAD, the PIA's code (row 26's
    # notes in signals.txt, sig_notes: since the signals' Task 15 the
    # marker, four long, one short, the closer; since the flow-first plan's
    # Task 9 in the PIA's turn, the round's last: the code from 54.08 s on
    # the 400/800, 60.04 s on the XL, measured on task MR's build (2.4 s
    # later than Task 9's 51.68 s and 57.64 s: the round's results held 6 s,
    # ruling MR-3; bench 1 cut the closer off and, on the XL, the phrase,
    # 71.1 s, past 70 s: the XL's run now goes to 73 s), the window to its
    # length and
    # 1 s past then, pc, sig_span; the round's results play none) and its
    # phrase (65.15 s, 71.11 s; Task 9's 62.75 s, 68.71 s), never
    # the charge again (its first two notes' AUDF1, charge.1's and
    # charge.2's in the file, 81 and 60, which no code has: not its last,
    # 40, the chip marker's pitch too, nor its third, 47, F_RSHORT's) and
    # no key: never on. The pass path's discriminating check (R51). (df531bf:
    # the pass again every 15 s, charge and all, row 22 blank; v0.16 went on
    # at the hold's end.) Its -key twins: a key 4 s into that round, in the
    # PIA's code, goes on, and the suite's machine line names the PIA. (Since
    # the flow-first plan's Task 13 the pass's hold asks the PIA every frame:
    # the fault is met at 5.00 s, 6.00 s, the rest of the round NOPIABK's;
    # these windows pass as they were, re-run on its build)
    # (Task 16: stage A's 16 reads a chip put the pass's hold SA16 (SA16XL)
    # later, 7.28 s and 8.60 s: the fault, and all after it, so much later)
    **{f'go-pia-late{t}': ('diag-cart-8mbit.car', m + ['--piaa0', '1', '--piaaat', lg],
                           [(4 + d, 'DEAD TEST -- PASS'), (at, e, 'DEAD TEST -- FAULT'),
                            (at, e, '22|' + K3NPGO),
                            (at, e, 'ANTIC OK  GTIA OK  POKEY OK  PIA BAD'),
                            ('out', 'serial: ANTIC OK  GTIA OK  POKEY OK  PIA BAD', e),
                            spoken(['pia', 'bad'], e, at)]
                           + [('ev', at, e, 0xD200, sig_audf(f'charge.{k}'), 'max', 0)
                              for k in (1, 2)]
                           + [('out', '!hand-over at', e)])
       for t, m, at, lg, pc, e, d in (
           ('-800', [], 17.4 + SA16, f'{5 + SA16:.3f}', 53.4 + SA16, 70 + SA16, SA16),
           ('-xl', XL3, 18.15 + SA16XL, f'{6 + SA16XL:.3f}', 59.4 + SA16XL, 73 + SA16XL, SA16XL))},
    **{f'go-pia-late-key{t}': ('diag-cart-8mbit.car',
                               m + ['--piaa0', '1', '--piaaat', lg, '--kb', f'21:{at + 4}:0.2'],
                               [(at, at + 4, 'DEAD TEST -- FAULT'), handed(at + 4, at + 4.5),
                                (at + 45, '#xl/xe#' if t == '-xl' else FOUND48)])
       for t, m, at, lg in (('-800', [], 5.0, '5'), ('-xl', XL3, 6.0, '6'))},

    # the spoken results (8 Mbit): words through POKEY voice 1 in volume-only
    # mode; the middle level, AUDC1 = $18, comes back again and again while
    # one plays. After the first round of beeps (~8 s). And no click (quiet()).
    # (Kokoro's words, task HW, measured: 725 such writes in speak-b2d4's
    # window, its words from 13.48 s; 2442 in speak-pass's, 3.45-4.64 s)
    # (+ SA16: the flow-first plan's Task 16's stage A, round 1's words later)
    'speak-b2d4': ('diag-cart-8mbit.car', ['--stuck', '2:5:0'],
                   [('ev', 7 + SA16, 14 + SA16, 0xD201, 0x18, 'min', 200),
                    quiet(2 + SA16, 14 + SA16)]),
    'speak-pass': ('diag-cart-8mbit.car', GO8M,
                   [('ev', 2 + SA16, 6 + SA16, 0xD201, 0x18, 'min', 100), (40, FOUND48),
                    quiet(1 + SA16, 6 + SA16)]),

    # test 1's count of the cartridge's banks (t_rom.asm's sk_tab) covers the dead test's program banks,
    # the console's (CONBK), test 2's with the chips' font copy, and test 7's: a byte of each that no
    # code reads on a good machine changed, and not its bank's CRC32. (The dead test's speaker bank, the
    # last: op-suite-rom-cart-*.) They start in the suite, SPACE at the RAM test's result
    **{f'self-poke{k}': ('diag-cart-8mbit.car', SUITE + ['--carpoke', f'{suitestart()},{poke}=00', '--kb', '21:18'],
                         [(62, 'CARTRIDGE  BAD\n'), (62, ' 1|FAULT: CARTRIDGE\n')])
       for k, poke in (('', f'{DEADBK + 4}:A800'), ('-top', f'{conbank()}:A000'), ('-chip', f'{chipbank()}:BC08'),
                       ('-sysc', f'{sysbank()}:A010'))},

    # the simulator's ROM faults, and checks naming their own OS ROM (v0.15's
    # ROM check is the oracle)
    # a replacement OS is named (its name inverse) and is a fault: item 3
    'a-repl800': ('diag-cart-8mbit.car', ['--osrom', '@6B787243'],
                  [(T_A, 'OS $E000   newell#osn#6.01'), (T_A, 'DEAD TEST -- FAULT')]),
    'a-replxl': ('diag-cart-8mbit.car', ['--xl', '--osrom', '@BFA09B66'],
                 [(T_AXL, 'OS XL/XE   omnimon#xl'), (T_AXL, 'DEAD TEST -- FAULT')]),
    'a-bpal': ('diag-cart-8mbit.car', ['--osrom', '@0C913DFC'],
               [(T_A, 'OS $E000   REV B PAL'), (T_A, 'DEAD TEST -- PASS')]),
    'a-bfix': ('diag-cart-8mbit.car', ['--osrom', '@F28BC97D'], [(T_A, 'OS $E000   unknown')]),
    # a good machine: one round at the start, stage A's six rows in it
    # (ruling R32; the live input row as stage A leaves it: the lines go
    # before the show's first frame, console_round's live), then the suite,
    # on by GO8M's key in the pass's hold (nothing after the hand-over: the
    # full diag never sends)
    'con-ram': ('diag-cart-8mbit.car', GO8M,
                [console_round('RAM PASS', 'DEAD TEST -- PASS', 9, 40, live=True),   # (9 s, Task
                # 9b: "dead test pass" on the speaker, Task PO, 7.28-8.49 s, the screen dark)
                 console_count('OS $E000   REV B NTSC        $D818F3E8', 1, 40),
                 console_count('ANTIC OK  GTIA OK  POKEY OK  PIA OK', 1, 40),
                 ('out', ', 9 lines at ', 40), (40, FOUND48), handed(16.5, 18)] + NOFLAGS),
    # a row's send is counted on its own (ruling R1; CONROW's cpx #40): the
    # length byte of the good page ($080F) with D7 stuck high from 5 s on
    # (sim.py's --stuckat: after the RAM test and stage A, before the
    # fault's lines at about 8.7 s) reads back 128 too long, and each row
    # still ends at column 40: no line longer (without the bound a row
    # ran on through the next ones and the RAM after them, 110 characters
    # and more), and the rows sent 40 wide, their trailing blanks with
    # them (console_width's wide: the fault did reach the length byte, so
    # the check can't pass by missing it)
    # (Task 16: each round's lines SA16 later, the stuck bit too)
    'con-len-bound': ('diag-cart-8mbit.car',
                      ['--nochip', 'E000', '--stuck', '080F-0810:8:1', '--stuckat', f'{5 + SA16:.3f}'],
                      [console_width(40, 12 + SA16, wide=3),
                       console_count('DEAD TEST -- FAULT', 1, 12 + SA16)] + FLAGS3),
    'con-pal': ('diag-cart-8mbit.car', ['--pal'],
                [console_round('RAM PASS', 'DEAD TEST -- PASS', 9, 10, live=True),   # (9 s: as
                 ('out', 'serial port: 9535 baud', 10)] + NOFLAGS),                # con-ram's)
    'con-xl-ram': ('diag-cart-8mbit.car', ['--xl'],    # (the 11 s screen: 8 s + SA16XL on the 0.5 s grid)
                   [console_round('RAM PASS', 'DEAD TEST -- PASS', 11, 10 + SA16XL, live=True)]
                   + NOFLAGS),
    # a fault with RAM (ruling R35): its lines go out inside the dark
    # spell its words make, right before them, every round: nothing at the
    # round's start (the first line comes with the first words, not
    # before 5 s), each round's lines once, and the screen is never off
    # but for the words (dark_with_words: 0.16's first console sent them
    # at each round's start, a dark gap of its own). The RAM faults, each
    # its line; a fault of stage A's with the RAM good (an OS chip out: its
    # NOT THERE row; GTIA dead: the chips' row) is RAM PASS and the verdict
    # FAULT. With bank 1 out (con-hole1) or the zero page bad the rows are
    # those of the page stage A ran in, bank 2's.
    'con-bank3': ('diag-cart-8mbit.car', ['--stuck', '3:5:0'],
                  [console_round('RAM: BANK 3 BAD, BIT 4', 'DEAD TEST -- FAULT', 5, 40, 2),
                   console_first(5, 40), dark_with_words(3, 45)] + NOFLAGS),   # (round 2's
    # words from 40.02 s since Task PO's speaker pass: the round 23.48 s, measured: Task 9b)
    'con-bank2': ('diag-cart-8mbit.car', ['--stuck', '2:8:1'],
                  [console_round('RAM: BANK 2 BAD, BIT 7', 'DEAD TEST -- FAULT', 8, 16 + SA16),
                   console_first(5 + SA16, 16 + SA16)] + FLAGS3),
    'con-bank1': ('diag-cart-8mbit.car', ['--stuck', '0200-0400:1:1'],
                  [console_round('RAM: BANK 1 BAD, BIT 0', 'DEAD TEST -- FAULT', 5, 16)]
                  + FLAGS3),
    'con-zp': ('diag-cart-8mbit.car', ['--stuck', '0000-0100:4:1'],
               [console_round('RAM: ZERO PAGE BAD', 'DEAD TEST -- FAULT', 5, 16)] + FLAGS3),
    'con-stack': ('diag-cart-8mbit.car', ['--stuck', '0100-0200:1:0'],
                  [console_round('RAM: STACK BAD', 'DEAD TEST -- FAULT', 5, 16)] + FLAGS3),
    'con-16k': ('diag-cart-8mbit.car', ['--ram', '0x4000'],
                [console_round('RAM PASS', 'DEAD TEST -- PASS', 9, 10, live=True)] + NOFLAGS),   # (9 s)
    'con-hole1': ('diag-cart-8mbit.car', ['--hole', '0000-4000'],
                  [console_round('NO RAM', 'DEAD TEST -- FAULT', 5, 16)] + FLAGS3),
    'con-romfault': ('diag-cart-8mbit.car', ['--nochip', 'E000'],
                     [console_round('RAM PASS', 'DEAD TEST -- FAULT', 8, 30 + 2 * SA16, 2),
                      console_count('OS $E000   NOT THERE', 2, 30 + 2 * SA16),
                      console_first(5 + SA16, 30 + 2 * SA16),
                      dark_with_words(3 + SA16, 30 + 2 * SA16)] + NOFLAGS),
    'con-chipfault': ('diag-cart-8mbit.car', ['--gtiadead'],
                      [console_round('RAM PASS', 'DEAD TEST -- FAULT', 5, 20),
                       console_count('ANTIC OK  GTIA BAD POKEY OK  PIA OK', 1, 20),
                       console_first(5, 20)] + FLAGS3),
    # START, pressed after the first round's lines, goes on to the suite:
    # nothing more is sent (the lines at 13.90-14.24 s since the signals'
    # Task 15: bank 3 D4's code 2.86 s longer, in fours, so START moved from
    # 14 s to 16.9 s; 11.04-11.38 s before)
    'con-fault-start': ('diag-cart-8mbit.car',     # (Task 16: the lines 16.52-16.86 s, + SA16)
                        ['--stuck', '3:5:0', '--con', f'START:{16.9 + SA16:.3f}'],
                        [console_round('RAM: BANK 3 BAD, BIT 4', 'DEAD TEST -- FAULT', 8, 40 + SA16),
                         ('out', ', 9 lines at ', 40 + SA16), (40 + SA16, '#400/800#')]
                        + NOFLAGS),
                  #                             at 58.72 s, measured: Task PO's passes)
    # POKEY out: the speaker loop, and nothing sent, round after round (a
    # dead POKEY's port can't send; no wait on it either)
    'con-nopokey': ('diag-cart-8mbit.car', ['--ram', '0', '--nopokey'],
                    [(15, SPKLINE), toggles(2, 15, 200), toggles(45, 60, 200),
                     ('out', '!serial', 60)]),
    'con-nopokey-ram': ('diag-cart-8mbit.car', ['--nopokey'],
                        [(15, SPKLINE), toggles(2, 15, 200), ('out', '!serial', 20)]),
    # the standalone 8K has no console (it has no room for it)
    'con-std': ('diag-deadtest.car', ['--ram', '0'], [(4, '#dead#test'), ('out', '!serial', 10)]),
    'sim-osrom-apal': ('diag-cart-8mbit.car', ['--osrom', '@72B3FED4'], [(T_A, 'OS $E000   REV A PAL')]),
    # (--romflaky: stage A's two reads of the chip differ, so UNSTABLE since
    # D3's FX7; unknown, from one read, before)
    'sim-romflaky': ('diag-cart-8mbit.car', ['--romflaky', 'E000-F000:3'],
                     [exact('OS $E000   UNSTABLE', 4)]),
    'sim-romalias': ('diag-cart-8mbit.car', ['--romalias', 'E000-F000:11'], [(T_A, 'OS $E000   unknown')]),
    'sim-swap': ('diag-cart-8mbit.car', ['--swapchips'],
                 [(T_A, 'OS $E000   unknown'), (T_A, 'OS $F000   unknown')]),
    'sim-romchip': ('diag-cart-8mbit.car', ['--romchip', 'E000=@C1B3BB02'],
                    [(T_A, 'OS $E000   REV A NTSC'), (T_A, 'OS $F000   REV B NTSC')]),
}

# The known gaps (the flow-first plan's Task 6; ruling F16): checks that
# FAIL on purpose until the task named cures them. Since Task 6 nothing is
# stored in a bad PIA (F5: its round's probe, P_PIAF, fails, and the RAM
# test is sbns); but until Tasks 8 and 9 that round still runs in the old
# show bank and ROM phase, which read banks 2 and 3's masks (DDRB, DDRA),
# the ROM phase's flag (PACTL bit 1), the node page and the sticks through
# that same PIA. Before Task 6 those reads worked by luck, on what stage B
# had stored in the bad PIA. With a select fault from power-on and no RAM:
# A0 (at 0 or 1): DDRA and DDRB read 0 as the probe left them, so banks 2
# and 3 show OK (wrongly), the ROM phase never comes and the PIA is never
# named; A1 at 0 or 1: the show's stick read gets DDRA or PACTL (up and
# down held): the screen dark, one note held, one round, the PIA never
# named. (Ruling F13 held the deploy until
# Task 9 empties this list; F16, below, replaced that.) run() reports a
# known gap that FAILs as KNOWN GAP (its misses shown, not counted) and one
# that PASSes as a FAIL ("known gap now passes: take it off the list").
# An entry: name: (the task that cures it, why it fails[, the only misses
# it may have: any other is a FAIL]). The checks themselves are as before.
# Fix round 1 (Task 6's review, I3 and M3; ruling F16): every gap is
# pinned to its misses as c254f76's bench run printed them (a new miss
# inside one of these checks is a FAIL, not hidden until Task 9), and two
# more regressions are on the list, np-a0-b1bad and np-a0-b2bad: a select
# fault from power-on with RAM that is there and bad (the checks above,
# written for the cured round). F16 replaces F13's hold: Task 6's build is
# deployed with these listed for Mike. Task 6's re-review (I-A): A1 at 1
# with no RAM too, rid-pia-a1h-noram and -xl, pinned to their misses from
# a run on e4ed5e6's build (A1 at 0's three): thirteen.
# The flow-first plan's Task 8 (the bad-PIA round, NOPIABK) cured
# rid-pia-a0 and rid-pia-a0h (they pass, off the list), and
# ridx-pia-a0 (its C and D turns' words rewritten to call C10: unspoken in
# a bad-PIA round); the rest re-pinned to the misses Task 8's build leaves
# (A1 with no RAM: the round comes round now, so its ONEROUND miss is gone,
# but the turns' stick read still ends them at their first frame;
# np-a0-b1bad: the round's rows right, the turns' screens not yet): ten.
# Task 8's fix round 1 (its review, C1 and I2): np-a0-b2bad back on the
# list (it passed only by sim.py's START at 1 s, which went on in the
# bad-PIA round's tune; with NOPICK the turns' screens show BANK 2 OK), and
# np-turns-rows-xl new (the turns' rows 2-7 read through a missing PIA on
# the XL's $FF bus), both pinned to Task 9's C9: twelve.
# The flow-first plan's Task 9 cured eleven: the A1-with-no-RAM seven fold
# into np-a1-noram* and np-a1h-noram* (rdisp's probe: the turns run), they
# and np-a0-b1bad, np-a0-b2bad, np-turns-rows-xl pass (call C9: the turns'
# rows blank), and rid-pia's store line is S's alone (a bad PIA keeps no
# result). One left, Task 11's, which it cured (pk-late-pass-xl-nokey: the
# RAM screen's heartbeat ends a pass's hold whose POKEY is gone): none.
# Task 11's fix round 1 pinned two (timer 4 dying mid-count, no RAM:
# pk-t4from-noram, -xl), given to the flow-first plan's Task 15 (the
# coordinator's ruling T11-4), which found no stateless bound for them
# (the look is once a frame: a bound is a count of frames, or a second long
# timer, and while a note sounds POKEY's only spare timer is 8 bits, 16 ms;
# a count in a chip's latch is flow state in a chip under test). Ruling
# T15-1 (Task 15's fix round 1) cured them by hand: with bank 1 not proved
# SELECT, or stick down, is the next round; the two checks press it: none.
# The three ways (ruling R-3W): the checks tools/controls.py makes from its one table (the
# dead test's prompts D1-D10, a held input, a chip or two out): 3w-..., none named above
import controls   # noqa: E402
_3W = controls.checks('deadtest')
assert not set(_3W) & set(CHECKS)
CHECKS.update(_3W)

_AT = {
    # the bad-PIA round whose only fault is the PIA says "pia bad" at its
    # results page (NOPIABK's, after its 6 s; silent before), on POKEY, then
    # on the speaker, before the first turn
    **{f'at-np-results{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0'] + NOPICK,
                             [twopass(9.6, phrases=[['pia', 'bad']], n=200)])
       for x, m in (('', []), ('-xl', XL3))},
    # POKEY's timer 2 dead (the tune's heartbeat and the line clock's probe,
    # P_LINE: the speaker's round): its phrase at the code's first pause all
    # the same, POKEY's volume-only voice needing no timer (ANTIC's line sync
    # by VCOUNT, P_WSYNC, as a turn's), then the next round; with no RAM the
    # results' "bank one no ram" too, then the turns
    **{f'at-t2dead{x}': ('diag-cart-8mbit.car', m + ['--pokeyt2dead'] + NOPICK,
                         [twopass(60, phrases=[pokwords(4)], n=200), rounds(2, 60),
                          ('out', '!hand-over at', 60)])
       for x, m in (('', []), ('-xl', XL3))},
    'at-t2dead-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--pokeyt2dead'],
                        [twopass(40, phrases=[['bank', 'd1', 'no_ram']], n=200)]),
    # ... and with another part bad (GTIA's collisions dead: over-voltage):
    # "check the power supply", then the fault (sw_ov's P_TIMER2), then the
    # next round
    'at-t2dead-ov': ('diag-cart-8mbit.car', ['--pokeyt2dead', '--gtiadead'] + NOPICK,
                     [twopass(60, phrases=[['check_supply'], ['gtia', 'bad']], n=200), rounds(2, 60),
                      ('out', '!hand-over at', 60)]),
}
assert not set(_AT) & set(CHECKS)
CHECKS.update(_AT)

KNOWN_GAPS = {
    # (The flow-first plan's Task 12 pinned two more, GTIA out with no RAM on
    # a varying bus, wd-nogtia-words and -xe: the tune's tick read SELECT's
    # noise and restarted the code every frame, no turn. Task 13 cured them:
    # the tune reads CONSOL only after P_GTIA.)
    # (Task 17's fix round 1, its review's C1, pinned two more: with no
    # input left (INOK 0) the suite's own waits went on (NOIN) but two
    # tests' own endings read their inputs raw and waited, test 5's "press
    # a key" on the 400/800, test 2's console key or fire on XL3:
    # two-alone-final, -xl. Task 18 cured them: every test's own wait ends by
    # an input the fault leaves, else NOIN, and a test whose part is out is
    # NOT TESTED.)
}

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
OP8 = {r[0]: 'OK' for r in mkrows.sections()['rows'] if r[1] != 'XL'} | {'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2', 'B4': 'NONE', 'BASIC': 'NONE', 'OWN': 'OK'}
OPX = {r[0]: 'OK' for r in mkrows.sections()['rows'] if r[1] != '800'} | {'XOS': 'K1', 'BASIC': 'REVC', 'OWN': 'OK'}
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
    ('XL/XE', {**OPX, 'B2': 1 << 4, 'BASIC': 'CANT2', 'OWN': 'CANT'}, 'T1'),
    ('400/800', {**OP8, 'B2': 1 << 4, 'OWN': 'CANT'}, 'T1'), ('400/800', {**OP8, 'OWN': 'BAD'}, 'T1'),
    ('XL/XE', {k: v for k, v in OPX.items() if k != 'OWN'}, 'T1'),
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
        if {r['sym'] for r in rows} != set(good) - {'OWN'} or len({r['line'] for r in rows} - {0, 1, 22, 23}) != len(rows):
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
    # good RAM is what test 1's lines alone need (the dead test reads the OS's with none; a tape has test 1 alone)
    ram = [r['sym'] for r in t['rows'] if any(sym[:4] == 'CANT' and 'RAM' in x for sym, (_, x, _) in r['results'].items())]
    miss += [f'lines that need RAM: {ram}'] * (ram != ['OD8', 'OE0', 'OF0', 'XOS', 'SELF', 'BASIC'])
    # the verdict and the keys: two unrelated parts, one part on two rows, bank 1
    for m, res, screen, line, want in (
            ('XL/XE', {}, 'DEAD', 1, ln['TESTING']),
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE'}, 'DEAD', 1, ln['MANY']),
            ('XL/XE', {**OPX, 'B2': 1, 'ANTIC': 'VCOUNT'}, 'DEAD', 1, ln['MANY']),
            ('XL/XE', {**OPX, 'B2': 1, 'ZP': 1}, 'DEAD', 1, ln['FAULT'].format(mkrows.row('ZP')['name'])),
            ('XL/XE', {**OPX, 'SELF': 'CANT'}, 'DEAD', 1, ln['NOTALL']),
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
            ('XL/XE', {**OPX, 'OWN': 'CANT'}, 'MENU', 1, ln['NOTALL']), ('XL/XE', {**OPX, 'OWN': 'CANT'}, 'T1', 1, ln['NOTALL']),
            # (test 1's last find is its own: every line in and none of that, it is at work, a fault found or not)
            *((m, {k: v for k, v in {**good, **bad}.items() if k != 'OWN'}, 'T1', at, ln[want]) for m, good, bad in (
                ('400/800', OP8, {}), ('XL/XE', OPX, {}), ('400/800', OP8, {'OE0': 'UNKNOWN'})) for at, want in ((1, 'TESTING'), (22, 'SKIP'))),
            ('400/800', OP8, 'T1', 1, ln['PASS']), ('400/800', OP8, 'T1', 22, ln['GO']),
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
        return ''.join(chr(c + 32) for c in b[a - 0xA000:a - 0xA000 + 40]) if (a & 0xFFF) <= 0xFD8 else 'over 4K'

    def shown(b, lab, i):               # index i: its line, by the fragment and by the address; colour; r
        f, at = b[lab['RL_DL'] - 0xA000 + 4 * i:][:4], [b[lab[f'RL_{k}'] - 0xA000 + i] for k in ('LO', 'PG', 'C', 'R')]
        a = f[1] | f[2] << 8
        if f[0] != 0x42 or f[3] or a != at[0] + 256 * (at[1] + (lab['R_LINES'] >> 8)) or (a & 255) > 215 or b[a - 0xA000 + 40] != 255:
            return f'fragment {f.hex()}, address {at[:2]}'
        return text(b, a).rstrip(), at[2], at[3]
    parts = [p for p in dict.fromkeys(mkrows.row(k)['part'] for k in OPROWS) if p]
    for n, (row, line) in enumerate(OPROWS.items()):
        ram, want, r = row in OPRAM, wants[row], mkrows.row(row)
        proofs = [op_proof(f'rows-{n}' + f'p{p}' * ram) for p in range(3 if ram else 1)]
        lab = proofs[0][1]
        firsts = [0, lab['RP_1'], lab['RP_2'], 256] if ram else []
        for sym, (said, ws) in want.items():
            num, b = r['results'][sym][0], proofs[0][0]
            cols = [b[lab[f'PW{p}'] - 0xA000 + num] for p in range(lab['PWN'])] + [0]
            if [word[c] for c in cols[:cols.index(0)]] != ws:
                miss.append(f'{row} {sym}: the phrase {cols}, not {ws}')
            p, i = 0, num
            if ram:
                mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
                p = 0 if mask is None else sum(mask >= f for f in firsts[1:3])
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
    verd = {'VD_TEST': ln['TESTING'], 'VD_PASS': ln['PASS'], 'VD_MANY': ln['MANY'], 'VD_GO': ln['GO'],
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
                s += {lab['ARB'] + 3: '>', lab['ARB'] + 2: '<', 0xFD: ''}.get(c, chr(c + 32))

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
    file's samples at one a scan line, 4 lines over allowed (WSTART's out rule: 3)."""
    return ('fn', t1 + 2, functools.partial(_op_word_len, lo, hi, t1))


def _op_word_len(lo, hi, t1, screens, events, out):
    sp = wordspans(events, out, t1, True)
    if len({w for w, *_ in sp}) < 3 or {ps for _, ps, *_ in sp} != {'P', 'S'}:
        return [f'by {t1} s only {sorted({(w, ps) for w, ps, *_ in sp})}']
    miss = [f'{w} ({ps}) at {a / LPS:.2f} s: {(b - a) / wordlen(w):.1%} of its length'
            for w, ps, a, b in sp if not lo * wordlen(w) <= b - a <= hi * wordlen(w) + 4]
    return miss[:4] + [f'{len(miss)} of {len(sp)} words'] * bool(miss)


def op_word_regs(screens, events, out):
    """The cartridge's word banks as the row banks enter them (speak.asm with ROWB:
    WORDB on): the first one's $A003, A the word's number (W_*), Y the row, the pass
    and the place. Every word the rows with a test say,
    on each pass is its file's samples, each on its line; back at bank ROWB + row with
    A RA_WORD, Y and S as they were; no key looked at, SKCTL never written (the row's
    bank has the keys' latch on: OP-12); no RAM, no PIA. And its pace with
    no ANTIC: 85-105% of its length, 104 cycles at most between two samples (a line's
    105, refresh off)."""
    miss, num = [], mkrows.table()['wordno']
    syms = ridsyms()
    run = WordRun({'RIDWB': syms['WORDB'], 'RIDWN': syms['WORDN']})
    said = {w for r in mkrows.table()['rows'] for v in r['results'].values() for w in v[2]}
    lo = hi = None
    for i, name in enumerate(sorted(said)):
        q, plain, _, _ = levels(name)
        want = [(p - 1 + k, q[p - 1 + k]) for p in plain for k in (0, 1)]
        for spk in (0, 1):
            y = (i * 5 + 3) % 14 << 4 | spk << 3 | i % 8        # (every row, every place)
            bad, aud, gap, pbctl, _, left = run.run(run.wbanks[0], num[name], y=y, s=0x80 | i)
            at = f"{name} ({'PS'[spk]}): "
            m = run.mpu
            back = (left, m.a, m.y, m.sp)
            ok = (syms['ROWB'] + (y >> 4), RA_WORD, y, 0x80 | i)
            if bad or pbctl != 0x3C or back != ok:
                miss.append(f'{at}{bad} back at bank, A, Y, S {back}, not {ok}')
            if run.keyreads or run.skw:
                miss.append(f'{at}{run.keyreads} looks at the keys, {run.skw} SKCTL writes')
            got = [(k - 1, v) for k, v in run.spk] if spk else [(k - 1, v & 15) for k, v in aud[1:]]
            if (run.spk, aud)[spk]:
                miss.append(at + 'the other output written')
            if got != [(k, v & 8 if spk else v) for k, v in want] or len(run.lines) != len(q):
                miss.append(at + 'not its samples, each on its line')
            pace = (run.lines[-1] - run.lines[0]) / 114 / (len(q) - 1)
            lo, hi = min(lo or pace, pace), max(hi or pace, pace)
            if not 0.85 <= pace <= 1.05 or gap > LINE:
                miss.append(f'{at}{pace:.1%} of its length with no ANTIC, {gap} cycles at most')
    print(f'the words with no ANTIC: {lo:.1%} to {hi:.1%} of their length')
    return miss[:8]


def op_row_regs(screens, events, out):
    """The row banks (row.asm) by their listings: no stack but TSX and TXS (S is a value),
    no zero page or pointer, nothing under $A000 stored or read but the chips (and the
    self-test's $5000, in its own row); and the bank switch. The RAM's test (ramrow.asm):
    RAM too, but no page of its store; the PIA only where bank 2's judge asks it."""
    from py65.devices.mpu6502 import MPU
    miss, n, table = [], 0, MPU().disassemble
    for b in range(ridsyms()['ROWB'], ridsyms()['WORDB']):
        code, i = (BUILD / f'dead{b}.bin').read_bytes(), 0
        for pc, mnem, arg in lst_code(BUILD / f'dead{b}.lst'):
            op, n = code[pc - 0xA000], n + 1
            mode = table[op][1]
            a = int.from_bytes(code[pc - 0x9FFF:pc - 0x9FFD], 'little')
            if b == ridsyms()['ROWB'] + list(OPROWS).index('SELF') and mode[:2] == 'ab' and 0x5000 <= a < 0x5800:
                continue
            s = b - ridsyms()['RAMBK']
            if 0 <= s < 5 and mode[:2] == 'ab' and a < 0xA000 and (s > 2 or not 0 <= a - RAMSTORE[s] < 0x800):
                continue
            if 0 <= s < 5 and mode == 'abs' and a >> 8 == 0xD3 and pc < labels_of(BUILD / f'dead{b}.lab').get('RJ_P', 0xFFFF):
                miss.append(f'bank {b} ${pc:04X}: {mnem} {arg}')
            if (op in STACKOPS and pc != 0xA006 or mode[:2] in ('zp', 'in')
                    or mode[:2] == 'ab' and a < 0xA000 or mode[:2] == 'ab' and mnem[:2].upper() == 'ST'
                    and not 0xD000 <= a < 0xD600):
                miss.append(f'bank {b} ${pc:04X}: {mnem} {arg}')
    return miss[:8] or ([] if n > 10000 else [f'{n} instructions'])     # (the listings read)


RAMSTORE = 0x400, 0x4000, 0x8000       # ramrow.asm's: a store's first byte, by the bank it is in


class RowRun:
    """Row banks (row.asm) as py65 runs them, {bank: its bytes}: from $A003 with A and Y,
    through XBANK, a word handed back at once, to a bank that isn't given. VCOUNT and WSYNC
    by the cycles (NTSC, no DMA); RANDOM as a POKEY that is there; OPMACHAT's bytes os's; other reads by read (a function
    of the address), $FF without. The look's third frame is its last (its count in Y, at
    RS_F). Afterwards: writes [(the frame's line, register, value)] of the last frame begun,
    sent (the serial bytes), said [(W_*, Y, S)], end (bank, A)."""

    def __init__(self, img, syms, rs_f, os=(0xE7, 1, 0), read=None):
        self.img, self.syms, self.rs_f, self.read = img, syms, rs_f, read
        self.os = dict(zip(OPMACHAT, os))

    def __getitem__(self, a):
        if 0xA000 <= a < 0xC000:
            return self.img[self.bank][a - 0xA000]
        if a == 0xD40B:
            return self.mpu.processorCycles // 114 % 262 // 2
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
    """(RowRun of bank 2's row, its line's three banks; them, by part; their labels by bank)."""
    at = ridsyms()['ROWX'] + 6
    banks = [ridsyms()['ROWB'] + 4, at, at + 1]
    lab = {b: labels_of(BUILD / f'dead{b}.lab') for b in banks}
    return RowRun({b: (BUILD / f'dead{b}.bin').read_bytes() for b in banks}, ridsyms(),
                  {b: v['RS_F'] for b, v in lab.items()}, **kw), banks, lab


def op_index(row, sym, lab):
    """(the bank that has a RAM row's result sym, its line's index there): lab a bank's RP_, RX_."""
    n = list(OPROWS).index(row)
    mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
    p = 0 if mask is None else sum(mask >= lab[k] for k in ('RP_1', 'RP_2'))
    return (ridsyms()['ROWX'] + 2 * n + p - 3 if p else ridsyms()['ROWB'] + n,
            lab[f'RX_{row}_{sym}'] if mask is None else mask - (0, lab['RP_1'], lab['RP_2'])[p])


def op_line_index(screens, events, out):
    """The engine picks a line by its index, one way for every row (ruling OP-11): bank 2's
    three banks, entered as its test leaves with each of the 256 masks (op-ram-mask: that it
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


def op_rows(m, res, cut={}, fl=262, after=0, blind=False):
    """('fn', ...): the round's row banks (row.asm) with no store: every row of res {SYM:
    its result}, in the page's order, each shown, sent and said as mkrows has it; cut
    {SYM: the words said before a key ends the row's}; fl a frame's lines; after: the
    round that starts after that many seconds, not the first; blind: no ANTIC at all."""
    return ('fn', 5 + 7 * len(res) + 85 * bool(after),      # (the second round with no RAM: from 91 s)
            functools.partial(_op_rows, m, res, cut, fl, after, blind))


def _op_rows(m, res, cut, fl, after, blind, screens, events, out):
    """Each row, from the switch into its bank to the next row's: the page with its one
    line, whole, in every look of its 3 s, its colour and the verdict's (with ANTIC bad words
    alone, but ANTIC's own row, shown with no colours); its phrase on POKEY (AUDC1's levels,
    the speaker still; none is asked for with POKEY out), then on the speaker (CONSOL bit 3, POKEY's
    level 0): the output is judged, not taken for granted; its line on the serial console,
    once (none with POKEY out); the border the one working colour while it is tested. With GTIA out no colours and no speaker: both are GTIA's."""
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
            shown = next((ln for ln, _, a in sw[i + 1:] if a == RA_LINE), last)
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
        border = [v for ln, r, v in events if r == 0xD01A and last <= ln < said[0][2]]
        if not nogtia and (border[:1] != [colour['WORK']] or set(border) - {0, colour['WORK']}):
            miss.append(f'{sym}: the border {border[:6]}')
        look, want = (said[0][2] - shown) / LPS, mkrows.page(m, {sym: res[sym]})
        flat = dark and sym == 'ANTIC'      # (its own list: no colours, its 3 s counted by the CPU)
        dim = dark and (blind or not flat)
        more = 0.4 * (sym == 'XOS')         # (its 14K, read four times and more: 0.46 s, 0.62 s to its words in the dark)
        if not (2 <= look <= 4 if flat else 0 <= look < 0.5 + more if dark else 2.9 <= look <= 3.9 + more):
            miss.append(f'{sym}: {look:.2f} s before its words')
        t0, t1 = shown / LPS + 0.45 + more / 2, said[0][2] / LPS - 0.05     # (the test itself, dark)
        seen = [[r[3:] for r in sc.splitlines()[1:]] for t, sc in sorted(screens.items())
                if (last / LPS if dim else t0) <= t <= (sw[j][0] / LPS if dim else t1)]
        if not seen or any(p != ([''] if dim else want) and not (dim and len(p) == 1) for p in seen):
            bad = next((p for p in seen if p != want), [])
            miss.append(f'{sym}: {len(seen)} looks; ' + ('a picture' if dim else str(
                [(n, g, w) for n, (g, w) in enumerate(zip(bad, want)) if g != w] or f'{len(bad)} rows')))
        line, text = OPROWS[sym], want[OPROWS[sym]]
        if not dim and not nogtia:      # COLPF2 in the middle of each row, a frame in mid-look
            f0 = int((shown + said[0][2]) / 2 // fl * fl)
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
OPMACH = (('', []), ('-xl', XL3), ('-pal', ['--pal']))
# (With ANTIC the show bank's words come after the rows: from 78 s, PAL later.)
CHECKS.update({f'op-word-{k}{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'] + a, [op_word_len(*w)])
               for k, a, w in (('noantic', ['--noantic'], (0.85, 1.05)), ('antic', [], (1, 1, 100))) for x, m in OPMACH})
OPM = {'800': ('400/800', ['--osrom', '@0E86D61D'] + carttest.BUS800), 'xl': ('XL/XE', XL3)}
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
                    ('-out', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--noantic'], {'blind': True})],
          'gtia': [('', {'GTIA': 'COLL'}, ['--gtiadead']), ('-gone', {'GTIA': 'GONE'}, ['--nogtia']),
                   ('-pal', {'GTIA': 'PAL'}, ['--pal', '--vcounttop', '130'], {'fl': 312})],
          'pokey': [('', {'POKEY': 'P08'}, ['--pokeyt4dead']), ('-gone', {'POKEY': 'GONE'}, ['--nopokey']),
                    ('-noram', {'POKEY': 'P03'}, ['--pokeydead'] + OPNORAM),
                    ('-three', {'POKEY': 'P11'}, ['--pokeydead', '--pokeyt4dead'] + OPNORAM)],
          'good': [('', {}, []), ('-pal', {}, ['--pal'], {'fl': 312}), ('-noram', {}, OPNORAM)],
          # a select that lets go in the first round, after its rows (77.9 s, 70.9 s): the second round's
          'late': [('', {'PIA': 'SELECT'}, ['--piaa1', '0', '--piaaat', '80'] + OPNORAM, {'after': 81}),
                   ('-h', {'PIA': 'SELECT'}, ['--piaa1', '1', '--piaaat', '80'] + OPNORAM, {'after': 81}),
                   # (... and while they run: in the RAM's, and in ANTIC's to POKEY's, after SELF-TEST's port B)
                   *((f'-rows{t}', {'PIA': 'SELECT'}, ['--piaa1', '0', '--piaaat', str(t)] + OPNORAM, {'after': t + 1})
                     for t in (25, 63, 68))]}
CHECKS.update({f'op-{k}-{part}-line{x}': ('diag-cart-8mbit.car', a + opt, [op_rows(m, op_res(k, r, opt), **(kw[0] if kw else {}))])
               for k, (m, a) in OPM.items() for part, runs in OPLINE.items() for x, r, opt, *kw in runs})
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
CHECKS.update({f'op-{k}-os-{x}': ('diag-cart-8mbit.car', OPM[k][1] + opt, [op_rows(OPM[k][0], op_res(k, r, opt), **(kw[0] if kw else {}))])
               for k, runs in OPOSLINE.items() for x, r, opt, *kw in runs})
# The RAM rows, from the PIA's to bank 3's. A bit, a pair, none: in page zero and the
# stack it is bank 1's too, and with nothing in bank 3 it isn't fitted (OP-3). A bad PIA
# leaves them as they are, but an XL/XE's bank 2 when it isn't OK: that may be the PIA's.
OPRAMAT = {'zp': ('ZP', 0, 0x100), 'stack': ('STACK', 0x100, 0x200), 'b1': ('B1', 0, 0x4000),
           'b2': ('B2', 0x4000, 0x8000), 'b3': ('B3', 0x8000, 0xA000)}


def op_ram(k, r, *opt, nopia=False):
    """A check of machine k's RAM rows, OK but for r's, with the simulator's opt."""
    m, a = OPM[k]
    res = {'PIA': 'GONE' if nopia else 'OK'} | dict.fromkeys(OPRAM, 'OK') | r
    if nopia and k == 'xl' and res['B2'] != 'OK':
        res['B2'] = 'CANT'
    return 'diag-cart-8mbit.car', a + list(opt) + ['--nopia'] * nopia, [op_rows(m, res)]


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
        b = ridsyms()['RAMBK'] + store
        self.rom, self.lab = (BUILD / f'dead{b}.bin').read_bytes(), labels_of(BUILD / f'dead{b}.lab')
        self.ram, self.at, self.top, self.fault = bytearray([0xA5]) * 0xA000, [0] * 0xA000, ram, fault
        self.fffb, self.asked, self.wrote, self.seen = 0xC0 if xl else 0xE7, [], set(), collections.defaultdict(list)

    def __getitem__(self, a):
        if a < 0xA000:
            self.seen[a].append(self.mpu.processorCycles - self.at[a])
            v = self.ram[a] if a < self.top else a >> 8
            return self.fault(a, v) if self.fault else v
        if a >> 8 == 0xD3:
            self.asked.append(self.mpu.pc)
        return self.rom[a - 0xA000] if a - 0xA000 < len(self.rom) else self.fffb if a == 0xFFFB else 0xFF

    def __setitem__(self, a, v):
        if a < 0xA000:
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


def op_ram_end(i, sym, store):
    """How the test leaves with result sym for RAM row i: to its line, S the store."""
    lab = labels_of(BUILD / f"dead{ridsyms()['RAMBK']}.lab")
    bank, y = op_index(OPRAM[i], sym, lab)
    return bank, RA_LINE, y, store if store < 3 else 0x80


def op_ram_mask(screens, events, out):
    """Each of the 256 masks, each row, each store: the bank and the index of its line."""
    miss = []
    for store in range(4):
        r = RamRun(store)
        for i, row in enumerate(OPRAM):
            for mask in range(256):
                got = r.run(3 * i, 'RR_F', mask).end
                want = op_ram_end(i, {0: 'OK', 255: 'NORAM'}.get(mask, str(mask)), store)
                miss += [f'store {store} {row} ${mask:02X}: {got}, not {want}'] * (got != want)
    return miss[:8]


def op_ram_cell(screens, events, out):
    """Every byte of a row is read twice, at least 300,000 cycles (0.17 s: stage B's, ANTIC's
    share in it) after it was written, over a test that writes every page; one bad cell at
    either end is found by its bit."""
    miss = []
    for i, (row, lo, hi) in enumerate(OPRAMAT.values()):
        r = RamRun(3).run(3 * i)
        if r.end != op_ram_end(i, 'OK', 3) or r.wrote != set(range(0xA0)):
            miss.append(f'{row}: {r.end}, {len(r.wrote)} pages written')
        odd = [f'${a:04X}' for a in range(0xA000)
               if [c > 300000 for c in r.seen.get(a, [])] != [True] * 2 * (lo <= a < hi)]
        miss += [f'{row}: {len(odd)} bytes not read twice, late enough: {odd[:3]}'] * bool(odd)
        print(f'{row}: {r.mpu.processorCycles / 1789772:.2f} s')
        for bad, bit in ((lo, 6), (hi - 1, 0)):
            got = RamRun(3, fault=lambda a, v: v ^ (a == bad) << bit).run(3 * i).end
            miss += [f'{row} ${bad:04X} bit {bit}: {got}'] * (got != op_ram_end(i, str(1 << bit), 3))
    return miss


def op_ram_find(screens, events, out):
    """RFIND: S for each set of bad banks, the first that passes; an 8K machine's bank 1 does, one with
    RAM above a hole at $2000-$3FFF doesn't; then on to the first row."""
    miss = []
    for bad, ram, want in [({b for b in range(3) if n >> b & 1}, 0xA000, (0, 1, 0, 2, 0, 1, 0, 0x80)[n]) for n in range(8)] + [
            (set(), 0x2000, 0), (set(), 0x4000, 0), (set(), 0, 0x80), ({'hole'}, 0xA000, 1)]:
        r = RamRun(4, ram, lambda a, v: a >> 8 if 'hole' in bad and 0x2000 <= a < 0x4000 else v ^ 4 * (a >> 14 in bad)).run(6)
        if (r.end[0], r.end[1], r.end[3]) != (ridsyms()['ROWB'], 0, want):
            miss.append(f'bad {bad}, {ram >> 10}K: {r.end}, not S ${want:02X}')
    return miss


def op_ram_store(screens, events, out):
    """With the results in bank 1, 2 or 3 no row's test writes their eight pages, nor is misled
    by what is there; it writes every other, finds a bad bit beside them, and leaves S."""
    miss = []
    for store, at in enumerate(RAMSTORE):
        own = set(range(at >> 8, (at >> 8) + 8))
        for i, (row, lo, hi) in enumerate(OPRAMAT.values()):
            for bad in (None, hi - 1):
                r = RamRun(store, fault=lambda a, v: v ^ (a == bad) << 3).run(3 * i)
                if r.end != op_ram_end(i, 'OK' if bad is None else '8', store) or r.wrote != set(range(0xA0)) - own:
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
            got = RamRun(3, ram, op_ram_bus(case, seed)).run(6 + 3 * i).end
            miss += [f'{case} seed {seed} {b}: {got}, not {want}'] * (got != op_ram_end(2 + i, want, 3))
        got = RamRun(4, ram, op_ram_bus(case, seed)).run(6).end[3]
        want = 0 if bad != 0 else 1 if ram > 0x4000 else 0x80
        miss += [f'{case} seed {seed} RFIND: S ${got:02X}, not ${want:02X}'] * (got != want)
    return miss


def op_ram_nopia(screens, events, out):
    """The PIA is asked by bank 2's judge alone, on an XL/XE, when the bank isn't OK."""
    miss = []
    for xl in (False, True):
        for i, (row, lo, hi) in enumerate(OPRAMAT.values()):
            for bad in (False, True):
                r = RamRun(3, fault=lambda a, v: v ^ 2 * (bad and lo <= a < hi), xl=xl).run(3 * i)
                ask = xl and bad and row == 'B2'
                if bool(r.asked) != ask or any(pc < r.lab['RJ_P'] for pc in r.asked):
                    miss.append(f"{'XL/XE' if xl else '400/800'} {row}, bad {bad}: asked from {r.asked[:3]}")
                want = op_ram_end(i, 'CANT' if ask else '2' if bad else 'OK', 3)
                miss += [f'{row}, bad {bad}: {r.end}, not {want}'] * (r.end != want)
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
# The rows, then the way on: a key in the RAM test's results reaches the suite.
CHECKS.update({f'op-{k}-on{x}': ('diag-cart-8mbit.car', a + opt + ['--kb', f'21:{t}:0.5'],
                                 [op_rows(m, op_res(k, r)), ever('0.RAM TEST  ', t + 12)])
               for k, (m, a) in OPM.items()
               for x, r, opt, t in (('', {}, [], {'800': 77.6, 'xl': 71.9}[k]),
                                    ('-nopia', {'PIA': 'GONE'}, ['--nopia'], {'800': 76.1, 'xl': 69.9}[k]))})
# A key held from power-on ends no row's words: it is no new press (ruling OP-12: SKCTL =
# 0 restarts the key scan, so the latch goes on only after POKEY has been asked).
CHECKS.update({f'op-{k}-held{x}': ('diag-cart-8mbit.car', a + ['--kb', '21:0:999'] + opt,
                                   [op_rows(m, op_res(k, r, opt), **(kw[0] if kw else {}))])
               for k, (m, a) in OPM.items()
               for x, r, opt, *kw in (('', {}, []), ('-noram', {}, OPNORAM),
                                      ('-noantic', {'ANTIC': 'VCOUNT', 'GTIA': 'CANT'}, ['--noantic'], {'blind': True}))})


def op_press(n, at, screens, events, out):
    """The key goes down in the PIA's row where its check says: in its word n (0, 1 on the
    TV, 2, 3 on the speaker), or, n 1.5, between the passes: after the look that follows
    the TV's last word, in the same scan line's reach."""
    rowb, wordb = ridsyms()['ROWB'], ridsyms()['WORDB']
    sw = [(e[0], b) for (_, b, _), e in zip(carloga(out), [e for e in events if e[1] == 0xD500 and e[2] != 0x80])]
    row = [ln for k, (ln, b) in enumerate(sw) if b == rowb and sw[k - 1][1] >= wordb][:4]        # (back from each word)
    into = [ln for k, (ln, b) in enumerate(sw) if b == wordb and sw[k - 1][1] == rowb][:4]
    press = int(at * LPS)
    ok = row[1] <= press <= into[2] + 2 if n == 1.5 else into[n] + 100 < press < row[n] - 100
    return [] if ok else [f'the key at line {press}: words from {into}, back at {row}']


# A new press ends the row's words, on both outputs, when the word it is in is over; one
# between the passes, with the speaker's first (a gap of 2 lines: the row's look ends 8 lines
# later for each line its own is further down).
CHECKS.update({f'op-rowkey-{x}': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--kb', f'21:{t}:0.3'],
                                  [op_rows('XL/XE', OPGOOD['xl'], {'PIA': cut}), ('fn', 12, functools.partial(op_press, n, t))])
               for x, n, t, cut in (('tv1', 0, 3.35, 1), ('tv2', 1, 3.9, 2), ('between', 1.5, 4.24031 + 8 * OPROWS['PIA'] / LPS, 3),
                                    ('spk1', 2, 4.5, 3), ('spk2', 3, 5.0, 4))})
# Every known OS by its name (op-os-<its CRC32>).
CHECKS.update({f'op-os-{c}': (None, [], [('fn', 0, functools.partial(op_os, c))])
               for c in re.findall(r'^([0-9A-F]{8}) \w+ +(?:800|xl) ', '\n'.join(
                   lines_of(carttest.ROOT / 'src' / 'common' / 'roms.txt')), re.M)})
CHECKS.update({'op-row-regs': (None, [], [('fn', 0, op_row_regs)]),
               'op-line-index': (None, [], [('fn', 0, op_line_index)]),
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
        text = {self.lab['ARB'] + 3: '>', self.lab['ARB'] + 2: '<'}
        return [''.join(text.get(c, chr((c & 127) + 32)) for c in ram[0x3000 + 40 * r:0x3028 + 40 * r]).rstrip() for r in range(24)]

    def draw(self, screen, res):
        """The page with results res, as the suite will draw it; the 24 lines wanted, their colours."""
        machine, lab, t = '400/800 XL/XE'.split()[self.hw.xl], self.lab, mkrows.table()
        self.call('BPAGE', lab[f'BS_{screen}'])
        want, cols = mkrows.page(machine, res and {'OWN': 'OK', **res}, screen), [0] * 24
        for r in mkrows.shown(machine, screen):
            if r['sym'] in res:
                sym = str(res[r['sym']])
                num = r['results'][sym][0]
                self.put(MTMP=int(sym) if sym.isdigit() else 0)
                self.call('BLINE', num, lab[f"BD_{r['sym']}"])
                cols[r['line']] = op_colour(num)
        kind = next((k for k in ('CART', 'MANY', 'FAULT', 'NOTALL', 'PASS') if want[1] and want[1].startswith(t['lines'][k].format(''))), None)
        if kind:
            num = {'PASS': 0, 'NOTALL': mkrows.NONE}.get(kind, mkrows.BAD)
            self.call('BVERD', lab[f'BV_{kind}'], num, lab[f'BV_{kind}'] >> 8)
            cols[1] = op_colour(num)
            if kind == 'FAULT':
                at, name = 0x3028 + len(t['lines']['FAULT'].format('')), want[1][len(t['lines']['FAULT'].format('')):]
                self.hw.ram[at:at + len(name)] = bytes(ord(c) - 32 for c in name)
                if self.hw.ram[lab['CUR']] | self.hw.ram[lab['CUR'] + 1] << 8 != at:
                    want[1] = 'CUR not at the name'
        if len(res) == len(mkrows.shown(machine, screen)):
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
            runs = [{}, all_ok] + [{**all_ok, x['sym']: sym} for x in rows for sym in x['results']
                                   if machine in x['cant'].get(sym, machine) and not (sym.isdigit() and int(sym) % 37 and int(sym) & int(sym) - 1)]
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
            code, lab = '', {p[2]: int(p[1], 16) for p in map(str.split, lines_of(lst.with_suffix('.lab'))) if len(p) == 3}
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
    """Every screen of the suite: its title row ends with the machine; no FOUND line, no CHAR ROM
    line, and no chip named but on the menu."""
    miss, n = [], 0
    for t, sc in screens.items():
        rows = [ln for ln in sc.splitlines() if re.match(r'[ \d]\d\|', ln)]
        if not rows or not re.match(r' 0\|#[^A-Z ~]{29}', rows[0]):
            continue                    # (the dead test, no screen, a page being drawn, test 7's own pictures)
        n += 1
        if rows[0][3:].ljust(40, '#')[31:].strip('#') != machine.lower():
            miss.append(f'{t} s: {rows[0]!r}: no {machine}')
        miss += [f'{t} s: {ln!r}' for ln in rows if re.search(r'FOUND: |CHAR ROM|(PIA|GTIA|POKEY|ANTIC) BAD|DEAD TEST|\((PIA|GTIA|POKEY)\)', ln, re.I)]
    return miss[:8] + ['no screen of the suite'] * (n < 5)


def op_suite_rowcol(labs, screens, events, out):
    """The write log (sim.py --ramlog 03C4-03E0): after the start only screen.asm's scr_on, board.asm
    and the tests that put a byte's old value back (low RAM's march) write ROWCOL's 25 bytes and the
    two after; and scr_on did. labs: {bank: its .lab}."""
    miss, cleared = [], False
    for m in re.finditer(r'(?m)^ram write: (-?\d+) ([0-9A-F]{4}) (\d+)$', out):
        bank, pc = int(m[1]), int(m[2], 16)
        where = [n for f in labs.get(bank, ()) for n, d in ROWCOL_OK.items() if labels_of(BUILD / f).get(n, -9) + d == pc]
        cleared |= 'SO_RC' in where
        if not where:
            miss.append(f'bank {bank} ${pc:04X}: {m[3]} writes')
    return miss[:12] + ['scr_on never cleared it'] * (not cleared)


# (label: its store's offset. scr_on's clear; low RAM's march, boot.asm, and its putting the byte back;
# board.asm's three: bpage's clear, the verdict's, a line's)
ROWCOL_OK = {'SO_RC': 0, 'LR_PAT': 3, 'LR_OK': 6, 'BPAGE': 5, 'BP_T': 0, 'BL_O': 1}


CARTLABS = {0: ('cart8m-ram.lab', 'cart8m-ram.s2.lab'), 1: ('cart8m-sysa.lab',), 2: ('cart8m-sysb.lab',),
            97: ('cart8m-syskb.lab',), 102: ('cart8m-sysc.lab',), 103: ('cart8m-menu.lab',)}
CHECKS.update({
    'op-suite-text': (None, [], [('fn', 0, op_suite_text)]),
    'op-suite-rows': (None, [], [('fn', 0, op_suite_rows)]),
    'op-suite-tones': (None, [], [('fn', 0, op_suite_tones)]),
    'op-suite-colours': (None, [], [('fn', 0, op_suite_colours)]),
    **{f'op-suite-work{x}': ('diag-cart-8mbit.car', m + SUITE + ['--auto', '--ramlog', '03C4-03E0', '--kb', '2B:145,2B:155'],     # (Y: --auto can't read page 2's question)
                             [('fn', 170, functools.partial(op_suite_work, 1, '^ 1.PASS')),
                              ('fn', 170, functools.partial(op_suite_page, 'XL/XE' if x else '400/800')),
                              ('fn', 170, functools.partial(op_suite_rowcol, CARTLABS))])
       for x, m in (('', []), ('-xl', XL3))},
    **{f'op-suite-work-{k}': (f, m + ['--auto', '--ramlog', '03C4-03E0'],
                              [('fn', t, functools.partial(op_suite_work, 0, last)),
                               ('fn', t, functools.partial(op_suite_rowcol, {-1: labs}))])
       for k, f, m, t, last, labs in (('16k', 'diag-16k-01-ram.cas', [], 60, '^23.T/SELECT', ('diag-16k-01-ram.lab', 'diag-16k-01-ram.s2.lab')),
                                ('8k', 'diag-8k-04-ports.cas', [], 130, 'TEST 5 PASS', ('diag-8k-04-ports.lab', 'diag-8k-04-ports.p1.lab')),
                                ('32k', 'diag-32k-xl-xe.cas', XL3, 110, '^ 0.#7#video', ('diag-32k-xl-xe.lab', 'diag-32k-xl-xe.s2.lab', 'diag-32k-xl-xe.sys.lab')))}})


# The machine and the chips' results in the suite (the suite's plan, Task S3).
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
    """DTRES's 16 bytes as sim.py's --dtres takes them: every row OK but kw's, by their results' names, or a number."""
    rows = {r['sym']: r for r in mkrows.table()['rows']}
    b = bytearray(16)
    for k, v in kw.items():
        b[14 if k == 'B4' else list(OPROWS).index(k)] = v if isinstance(v, int) else rows[k]['results'][v][0]
    return b.hex()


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
    """vars.asm's DT_* numbers are rows.txt's: the rows' places (build/rows.asm's ROW_*) and the
    results' (its RS_*)."""
    asm = {m[1]: int(m[2]) for m in re.finditer(r'(?m)^(\w+)\s*= (\d+)\b', '\n'.join(lines_of(BUILD / 'rows.asm')))}
    var = '\n'.join(lines_of(carttest.ROOT / 'src' / 'common' / 'vars.asm'))
    row = {m[1]: int(m[2]) for m in re.finditer(r'(?m)^DT_(\w+)\s*= DTRES\+(\d+)', var)}
    num = {m[1]: int(m[2]) for m in re.finditer(r'(?m)^DR_(\w+)\s*= (\d+)', var)}
    return [f'DT_{k}: {row.get(k)}, not {asm["ROW_" + k]}' for k in DTROW if row.get(k) != asm['ROW_' + k]] + \
        [f'DR_{k}: {v}, not {asm.get("RS_" + k)}' for k, v in num.items() if v != asm.get('RS_' + k)] + \
        ['no DR_*'] * (not num)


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
    # the dead test's four BAD, all named on the menu, on no test's page
    'op-suite-badchips': ('diag-cart-8mbit.car', SUITE + ['--dtres', dtres(PIA='SELECT', GTIA='PAL', POKEY='P06', ANTIC='VCOUNT'), '--auto', '--kb', '2B:145,2B:155'],
                          [('fn', 170, functools.partial(op_suite_page, '400/800')), (170, ' 1|MANY FAULTS: CHECK THE POWER SUPPLY\n'),
                           (170, 'TEST 4 NOT TESTED'), (170, '!TEST 4 PASS')])})


# The suite's RAM test on the board (the suite's plan, Task S4): one page, running and finished.
RAMROWS = {r['sym']: r['line'] for r in mkrows.shown('XL/XE', 'RAM')} if (BUILD / 'rows.json').exists() else {}


def board_looks(title, screens):
    """[(t, its 24 rows as mkrows.page() writes them, the font's arrows as > and <)]: every look from the screen's
    first to the next screen's title or the end, the page there or not. The last run of it, if there are more."""
    seen, on = [], False
    for t, sc in sorted(screens.items()):
        rows = {int(m[1]): m[2].rstrip() for m in re.finditer(r'(?m)^([ \d]\d)\|(.*)$', sc)}
        p = [re.sub(r'(START/)[\]~]=', r'\1>=', re.sub(r'(SELECT/)[\[~]=', r'\1<=', rows.get(n, ''))) for n in range(24)]
        if p[0]:
            seen, on = seen if on else [] if p[0].startswith(title) else seen, p[0].startswith(title)
        if on:
            seen.append((t, p))
    return seen


def board_still(seen, done, late=()):
    """The page holds still: every look of board_looks' has it, with TESTING or the verdict, never a blank line 1; at work
    one line in one look may be blank (its own redraw), no more in the whole run (late: lines not there from the start, the finished
    page's keys, 23, too: blank till first seen); from the verdict on every look is done, the finished page."""
    miss, up, blank, over = [], set(range(23)) - {*late}, [], False
    for i, (t, p) in enumerate(seen):
        over |= p[1] == done[1]
        if p[0] != done[0] or p[1] not in ('TESTING', done[1]):
            miss.append(f'{t} s, no page: {p[0]!r}, {p[1]!r}')
        elif over:
            miss += [f'{t} s, finished, line {n}: {g!r}, not {w!r}' for n, (g, w) in enumerate(zip(p, done)) if g != w]
        else:
            blank += [f'{t} s, line {n} blank' for n in sorted(up) if i and done[n] and not p[n]]
        up |= {n for n in range(24) if p[n]}
    return miss + blank * (len(blank) > 1)


def op_suite_ram(machine, res, own, screens, events, out):
    """Every look at the RAM test, from its first to its last, is mkrows.page()'s with the rows done so far
    (res: {row: result}, all of them at the end), a row done staying done, letter for letter, but for its own drawing: own['HELD'] on row 21 at work and
    own, {line: text}, at the end. It was seen at work before BANK 1 was done, half way, and finished. The border is $84 while
    it works, then the verdict's: green, red or yellow; ROWCOL at the end has each row's colour (--peek 0-18 of it)."""
    phases, work, end, had = set(), [], None, set()
    full = mkrows.page(machine, res, 'RAM')
    seen = board_looks('RAM TEST', screens)
    miss = board_still(seen, [own.get(n, w.rstrip()) for n, w in enumerate(full)], [n for n in own if n != 'HELD'])
    for t, rows in seen:
        if rows[1] != 'TESTING':
            end = end or (t, rows[1])
            continue
        done = {k: res[k] for k, ln in RAMROWS.items() if len(rows[ln]) > 11}
        want = [w.rstrip() for w in mkrows.page(machine, done, 'RAM')]
        work.append(t)
        phases.add('start' if 'B1' not in done else 'half way')
        if 'half way' in phases or rows[21]:                # (drawn right after the page)
            want[21] = own.get('HELD', '')
        miss += [f'{t} s, row {i}: {g!r}, not {w!r}' for i, (g, w) in enumerate(zip(rows, want)) if g != w]
        miss += [f'{t} s: gone again: {k}' for k in sorted(had - done.keys())]
        had |= done.keys()
    miss += [f'never seen: {k}' for k in ('start', 'half way') if k not in phases] + ['never finished'] * (not end)
    if not work or not end:
        return miss[:12]
    seen = {v for ln, r, v in events if r == 0xD01A and work[0] * LPS <= ln < work[-1] * LPS}
    miss += [f'at work the border: ${v:02X}' for v in sorted(seen - {0x84})]
    want = {'PASS': 0xC8, 'NOT ALL TESTED': 0x1C}.get(full[1], 0x34)
    after = {v for ln, r, v in events if r == 0xD01A and work[-1] * LPS < ln < (end[0] + 12) * LPS} - {0x84, 0}
    miss += [f'finished: the border {", ".join(f"${v:02X}" for v in sorted(after))}, not ${want:02X}'] * (after - {want, want + 4} != set() or want not in after)
    rows = {r['line']: op_colour(r['results'][str(res[r['sym']])][0]) for r in mkrows.shown(machine, 'RAM')}
    rows[1] = op_colour({'PASS': 0, 'NOT ALL TESTED': mkrows.NONE}.get(full[1], mkrows.BAD))
    m = re.search(r'(?m)^BSS \$03C4 \+00:((?: \w\w)+)', out)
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
    b, at = bytes.fromhex(m[1]), {'ZP': 1, 'STACK': 2, 'B1': 3, 'B2': 4, 'B3': 5, 'B4': 14}
    rows = {r['sym']: r['results'] for r in mkrows.table()['rows']}
    miss = []
    for k, (sym, mask) in want.items():
        num = rows[k][str(sym)][0] if sym else 0xFF
        if b[at[k]] != num or mask and b[0x0F + at[k]] != mask:
            miss.append(f'{k}: {b[at[k]]} mask ${b[0x0F + at[k]]:02X}, not {num} ${mask:02X}')
    return miss


RAMOK = dict.fromkeys(('ZP', 'STACK', 'B1', 'B2', 'B3'), 'OK')
RAMNEW = '000000' + 'FF' * 8 + '000000FFFF'       # (DTRES: ZERO PAGE, STACK and the chips good, no other row run)
RAMPEEK = ['--bss', '0x03C4', '--peek', '0-18']
CHECKS.update({
    **{f'op-suite-ram-{k}': ('diag-cart-8mbit.car', m + SUITE + RAMPEEK + opt,
                             [('fn', t, functools.partial(op_suite_ram, 'XL/XE' if m else '400/800', {**RAMOK, **res}, own))])
       for k, m, opt, t, res, own in (
           ('good-xl', XL3, [], 40, {'B4': 'OK'}, {}),
           ('good-800', [], [], 30, {'B4': 'NONE'}, {}),
           ('130xe', ['--xe', *XL3[1:]], [], 60, {'B4': '128K'}, {}),
           ('held-800', [], ['--con', 'START:0:12'], 30, {'B4': 'NONE'}, {'HELD': 'HELD: START'}),
           ('b2-xl', XL3, ['--stuck', '2:5:1'], 50, {'B2': 16, 'B4': 'OK'},
            {16: 'FIRST $4000  WROTE $00  READ $10', 17: 'ERRORS 65535', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('b2-800', [], ['--stuck', '2:5:1', '--stuck', '2:7:1'], 50, {'B2': 80, 'B4': 'NONE'},
            {16: 'FIRST $4000  WROTE $00  READ $50', 17: 'ERRORS 65535', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}),
           ('xe7', ['--xe', *XL3[1:]], ['--stuck', 'x2:3:1'], 60, {'B4': 4},
            {16: 'BANK 7  FIRST $4000  WROTE $00  READ $04', 17: 'ERRORS 65535', 18: 'ONE BIT: ONE RAM CHIP'}),
           # two extra banks, one bit each, the same: no one chip
           ('xe57', ['--xe', *XL3[1:]], ['--stuck', 'x0:3:1', '--stuck', 'x2:3:1'], 60, {'B4': 4},
            {16: 'BANK 5  FIRST $4000  WROTE $00  READ $04', 17: 'ERRORS 65535', 18: 'SEVERAL BITS: CHIPS OR DATA BUS'}),
           # address line A8 out in part of BANK 1: every bit wrong in the march, the line's own in the address test
           ('b1-800', [], ['--ramalias', '1000-2000:8'], 40, {'B1': 'NORAM', 'B4': 'NONE'},
            {16: 'FIRST $1100  WROTE $00  READ $FF', 17: 'ERRORS 18432', 18: 'ADDRESS TEST: ADDRESS LINE OR MIRROR'}),
           # a bad PIA on an XL/XE: BANK 2's fault CAN'T TEST, no detail of it, BANK 3's with its own
           ('b2-pia-xl', XL3, ['--nopia', '--stuck', '2:5:1'], 28, {'B2': 'CANT', 'B4': 'CANT'}, {}),
           ('b23-pia-xl', XL3, ['--nopia', '--stuck', '2:5:1', '--stuck', '3:2:1'], 40, {'B2': 'CANT', 'B3': 2, 'B4': 'CANT'},
            {16: 'FIRST $A000  WROTE $00  READ $02', 17: 'ERRORS 57345', 18: 'ONE BIT: ONE RAM CHIP'}),
           ('pia-xl', XL3, ['--nopia'], 28, {'B4': 'CANT'}, {}),
           ('pia-800', [], ['--nopia'], 30, {'B4': 'NONE'}, {}),
           ('16k', [], ['--ram', '0x4000'], 20, {'B2': 'NONE', 'B3': 'NONE', 'B4': 'NONE'}, {}))},
    # what the dead test found stays, and what this test finds is added (DTRES by hand: bank 2 D4, bank 3 good)
    **{f'op-suite-ramkept-{k}': ('diag-cart-8mbit.car', ['--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2] + ['--dtres', dt] + opt,
                                 [('fn', 30, functools.partial(op_suite_ramkept, dt, want)), (30, f' 1|{v}')])
       for k, dt, opt, want, v in (
           ('bad', '0000000023000000000000000000FFFF' + '0000001000', [], {'ZP': ('OK', 0), 'B2': (16, 16), 'B3': ('OK', 0)}, 'FAULT: BANK 2'),
           ('worse', '0000000023000000000000000000FFFF' + '0000001000', ['--stuck', '2:1:1', '--stuck', '3:8:1'],
            {'B2': (127, 17), 'B3': (128, 128)}, 'FAULT: BANK 2'),
           ('none', '000000000000000000000000000000FF' + 'A5A5A5A5A5', [], {'B1': ('OK', 0), 'B2': ('OK', 0), 'B4': ('NONE', 0)}, 'PASS'))},
    # S in the march of BANK 2: its fault is kept, BANK 3 stays not run
    'op-suite-ramkept-skip': ('diag-cart-8mbit.car', ['--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2] + ['--dtres', RAMNEW]
                              + ['--stuck', '2:5:1', '--kb', '3E:11:0.3'],
                              [('fn', 30, functools.partial(op_suite_ramkept, None, {'B2': (16, 16), 'B3': (None, 0), 'B4': (None, 0)})),
                               (30, 'TEST 1: ROM')]),
    # S in a 130XE's extra banks, BANK 5 bad: on after the one at work (all four take to 46 s), BANK 4 BAD
    'op-suite-ramkept-skip-130xe': ('diag-cart-8mbit.car', ['--xe', *XL3[1:], '--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2] + ['--dtres', RAMNEW]
                                    + ['--stuck', 'x0:3:1', '--kb', '3E:22:0.3'],
                                    [('fn', 34, functools.partial(op_suite_ramkept, None, {'B2': ('OK', 0), 'B3': ('OK', 0), 'B4': (4, 4)})),
                                     (34, 'TEST 1: ROM')]),
    # the dead test's BANK 2 and BANK 4 BAD, both good now, and the test again from the menu: BAD both times
    'op-suite-ramkept-again': ('diag-cart-8mbit.car', XL3 + ['--bss', '0x0340', '--peek', '0-1D'] + SUITE[:2]
                               + ['--dtres', '00000000230000000000000000002100' + '0000001000' + '00' * 8 + '04',
                                  '--on', 'RAM TEST  &&=GO ON', 'KB:21', '--on', 'CARTRIDGE  OK', 'KB:21', '--on', '~MENU', 'KB:32',
                                  '--on', '~RAM TEST  &&TESTING', '-', '--on', '~RAM TEST  &&=GO ON', '-', '--onend', '1'],
                               [('fn', 130, functools.partial(op_suite_ramkept, None, {'B2': (16, 16), 'B4': (4, 4)})),
                                (130, '14|BANK 4     BAD: BIT 2'), (130, ' 6|BANK 2     BAD: BIT 4'), (130, ' 1|FAULT: BANK 2')])})
# Test 1 on the board (the suite's plan, Task S5). The page is mkrows.page()'s; what is test 1's own on it, the
# CRC32s and the cartridge's line, is worked out here from the ROM files.
def t1_crcs(machine, poke=None, basic=True, xegs=False):
    """{line: its text} of test 1's CRC32s on a good machine (carttest's OSes; poke: (address, value), an OS byte
    changed; xegs: the XE Game System's 32K chip, its game, BASIC and OS)."""
    import zlib
    if xegs:
        d = carttest.sysrom('D50260D1').read_bytes()
        return {ln: f"{'CRC32 ' + n:<16}${zlib.crc32(x):08X}" for ln, n, x in (
            (12, 'OS', d[0x4000:]), (18, 'SELF-TEST', d[0x5000:0x5800]), (19, 'BASIC', d[0x2000:0x4000]), (20, 'GAME', d[:0x2000]))}
    d = bytearray((carttest.OS800 if machine == '400/800' else carttest.sysrom('29F133F7')).read_bytes())
    if poke:
        d[poke[0] - (0xD800 if machine == '400/800' else 0xC000)] = poke[1]
    if machine == '400/800':
        parts = [(12, '$D800', d[:0x800]), (13, '$E000', d[0x800:0x1800]), (14, '$F000', d[0x1800:])]
    else:               # (a known OS: its file's, all 16K; an unknown one the 14K's)
        parts = [(12, 'OS', d[:0x1000] + d[0x1800:] if poke else d), (18, 'SELF-TEST', d[0x1000:0x1800])]
        parts += [(19, 'BASIC', carttest.BASIC.read_bytes())] * basic
    return {ln: f"{'CRC32 ' + n:<16}${zlib.crc32(x):08X}" for ln, n, x in parts}


def op_suite_rom(machine, res, own, given, last, screens, events, out):
    """Test 1's screen from its first look to its last, at t = the end: the finished page is mkrows.page()'s with
    res, and own ({line: text, or its regex: '^...'}) in the lines the table leaves blank; the page holds still (board_still; the
    game's line, 20, comes when it is read), and a line only goes on: its name alone, the dead test's result (given), its own; the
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
    miss = board_still(seen, want, [20]) + ['never finished'] * (got[1] != want[1])
    work, had = mkrows.page(machine, {}, 'T1'), mkrows.page(machine, given, 'T1')
    early = [(t, p) for t, p in seen if p[1] == work[1]]
    if len(early) < 6:
        miss.append(f'at work in {len(early)} looks')
    banks, at = labels_of(BUILD / 'cart8m-sysa.lab')['SKBANKS'], [0] * 24
    for i, (t, p) in enumerate(early):
        for n in range(2, 24):
            if n > 21:
                ok = p[n] in ('', work[n])
            elif n == 17:
                m = re.fullmatch(r'CARTRIDGE(?:  BANK (\d+) OF (\d+)|  OK|  BAD)?', p[n])
                k = int(m[1] or at[n]) if m else 0
                ok = m and k >= at[n] and m[2] in (None, str(banks)) or not p[n]
                at[n] = max(k, at[n])
            else:
                steps = [want[n][:11 if n < 12 or n == 15 else 16].rstrip(), had[n] or want[n], want[n]]
                k = max((k for k, x in enumerate(steps) if x == p[n]), default=-1)
                ok = k >= at[n] or not p[n]
                at[n] = max(k, at[n])
            if not ok:
                miss.append(f'at work, {t} s, line {n}: {p[n]!r}')
    if ' OF ' in want[17]:
        miss += [f'line 17: not of {banks}'] * (not want[17].endswith(f' OF {banks}'))
    elif at[17] < banks - 4:            # (four banks a second, two looks)
        miss.append(f'the count: {at[17]} of {banks}')
    m = re.search(r'(?m)^BSS \$0340 \+00:((?:.|\n  )*)', out)
    low = bytes.fromhex(''.join(re.findall(r'(?m)^BSS \$0340 \+\w+:((?: \w\w)+)', out)))
    if len(low) < 0x9D:
        return miss + ['no peek of low RAM']
    cols = [0] * 24
    for row, _, num, *_ in mkrows.results_of(machine, res, 'T1'):
        cols[row['line']] = op_colour(num)
    v = want[1]
    cols[1] = op_colour(0 if v == 'PASS' else mkrows.NONE if v == 'NOT ALL TESTED' else mkrows.BAD)
    cols[17] = op_colour(mkrows.BAD if want[17].endswith('BAD') else mkrows.CANT if ' OF ' in want[17] else 0)
    for n in (12, 13, 14, 18, 19):
        cols[n] = op_colour(mkrows.CANT) if own.get(n, '').endswith(("CAN'T TEST", 'NONE')) else 0
    miss += [f"line {n}'s colour: ${low[0x84 + n]:02X}, not ${c:02X}" for n, c in enumerate(cols) if low[0x84 + n] != c]
    t0, t1 = early[0][0] if early else 0, early[-1][0] if early else 0
    border = {v for ln, r, v in events if r == 0xD01A and t0 * LPS <= ln < t1 * LPS}
    miss += [f'the border at work: {sorted(hex(x) for x in border)}'] * bool(border - {0x84})
    end = {v for ln, r, v in events if r == 0xD01A and ln > t1 * LPS}
    miss += [f'the border after: {sorted(hex(x) for x in end)}, no ${last:02X}'] * (last not in end)
    return miss[:16]


ROMPEEK = ['--bss', '0x0340', '--peek', '0-9D']
GOODDT = {'800': dict(OD8='K0', OE0='K2', OF0='K2', XOS=0xFF, SELF=0xFF), 'xl': dict(OD8=0xFF, OE0=0xFF, OF0=0xFF, XOS='K2', SELF='OK')}
CARTOK = {17: 'CARTRIDGE  OK'}
XEGS = ['--xegs', '--osrom', '@D50260D1']


def op_suite_roms():
    """The checks: SPACE at 18 s at the RAM test's result, then test 1 left alone."""
    out = {}
    for x, machine, m, end in (('800', '400/800', [], 62), ('xl', 'XL/XE', XL3 + ['--basic', '@BASIC'], 72)):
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
                ('pia', good | nopia, {n: (crc if n < 15 else none)[n] for n in crc}, {'PIA': 'GONE'} | ({} if x == '800' else {'SELF': 'CANT'}),
                 ['--nopia'], 0xC8 if x == '800' else 0x1C),
                ('b2', good | b2, none, {'B2': mkrows.BAD}, [], 0x1C),
                # (the dead test's own BAD stays, whatever the CRC32 says)
                ('dead', good | {('OE0' if x == '800' else 'XOS'): 'BIT3'} if x == '800' else good | {'XOS': 'EBIT3'}, crc,
                 {'OE0': 'BIT3'} if x == '800' else {'XOS': 'EBIT3'}, [], 0x34),
                # (a byte of the dead test's speaker bank changed, not its CRC32: the cartridge's own fault)
                ('cart', good | {'OWN': 'BAD'}, crc | {17: 'CARTRIDGE  BAD'}, {}, ['--carpoke', f'{suitestart()},{spkbank()}:A010=00'], 0x34),
                # (a bit that holds each value 300 ms, on a coin: two reads miss it, sixteen don't)
                ('slow', good | {('OD8' if x == '800' else 'XOS'): 'UNSTABLE'}, crc | {12: f'^{re.escape(crc[12][:16])}\\$[0-9A-F]{{8}}'}, {},
                 ['--romflaky', 'D800-E000:1:@300'], 0x34),
                # the skip: left held from before the test never does it, nor keeps SELECT from it, in the
                # count; S in the first reads stops the count before it starts (the XL/XE)
                ('skip', good | {'OWN': 'CANT'}, crc | {17: '^CARTRIDGE  BANK ' + (r'([1-5]|1\d|2[0-3])' if x == '800' else '0') + r' OF \d+'}, {},
                 ['--joy', 'LEFT:17:99', '--on', '~CARTRIDGE  BANK 1', 'CON:SELECT'] if x == '800' else ['--on', '~TEST 1: ROM@1', 'KB:3E'], 0x1C))\
                + ((    # the RAM test skipped: its rows never run ($FF), PASS all the same (the verdict is on the ROMs). By
                        # SELECT, held on into test 1: no skip there; nor are SPACE (at 18 s) and fire, in the count
                    ('ramskip', good, crc, dict.fromkeys(('ZP', 'STACK', 'B1', 'B2', 'B3'), 0xFF), ['--con', 'SELECT:5:3', '--joy', 'FIRE:20:1'], 0xC8),
                        # again after the RAM test, run from the menu, found bank 2 bad: no CRC32 of the first run stays
                    ('rerun', good | b2, none, {}, ['--stuck', '2:4:0', '--con', 'SELECT:5:1', '--on', 'CARTRIDGE  OK@1', 'KB:21', '--on', '~|MENU @1', 'KB:32',
                                                    '--on', '~RAM TEST  &&TESTING', '-', '--on', 'RAM TEST  &&=GO ON@1', 'KB:21', '--on', '~|MENU @1', 'KB:1F'], 0x1C))
                   if x == '800' else
                   (    # the XL/XE's own: a byte of BASIC that changes; the RAM test's bad bank (4: the RAM
                        # under the OS); an XEGS, and a byte of its game changed; a 600XL (no RAM at $A000, so
                        # no game is looked for on its empty bus, which isn't steady: R35)
                    ('basic', good | {'BASIC': 'UNSTABLE'}, crc | {19: f'^{crc[19][:16]}\\$[0-9A-F]{{8}}'}, {}, ['--basicflaky', 'A000-C000:1'], 0x34),
                    ('ramfault', good | b2, none, {}, ['--stuck', '4:3:0', '--con', 'START:40'], 0x1C),
                    ('xegs', good | {'XOS': 'K3', 'BASIC': 'REVC'}, t1_crcs(machine, xegs=True), {'XOS': 'K3'}, XEGS, 0xC8),
                    ('gamebad', good | {'XOS': 'K3', 'BASIC': 'GAME'}, t1_crcs(machine, xegs=True) | {20: r'^CRC32 GAME      \$(?!BDCA01FB).{8}'},
                     {'XOS': 'K3', 'BASIC': 'REVC'}, XEGS + ['--gamepoke', 'B000=00'], 0x34),
                    # (its self-test's bytes changed: no file's number is the chip's, so the 14K's; no BASIC, a 1200XL)
                    ('selfbad', good | {'SELF': 'UNKNOWN'}, t1_crcs(machine, (0xD123, 0x00)), {}, ['--rompoke', 'D123=00'], 0x34),
                    ('nobasic', good | {'BASIC': 'NONE'}, crc | {19: 'CRC32 BASIC     NONE'}, {}, ['--basic', ''], 0xC8),
                    ('600xl', good, crc, {}, ['--ram', '0x4000', '--floatnoise'], 0xC8))):
            t = end + {'b2': 10, 'ramfault': 10, 'rerun': 50}.get(k, 0)
            out[f'op-suite-rom-{k}-{x}'] = (
                'diag-cart-8mbit.car', (opt if '--xegs' in opt else m + opt) + SUITE + ROMPEEK + ['--dtres', dtres(**{n: v for n, v in {**GOODDT[x], **given}.items() if n != 'BASIC'}) + '0000001000' * ('B2' in given)] + ['--kb', '21:18']
                + (opt if '--carpoke' in opt else []),
                [stack_low(t), ('fn', t, functools.partial(op_suite_rom, machine, res, CARTOK | own,
                                             {n: v for n, v in {**GOODDT[x], **given}.items() if n in ('OD8', 'OE0', 'OF0', 'XOS', 'SELF', 'BASIC') and v != 0xFF}, last))])
    return out


CHECKS.update(op_suite_roms())


# The menu, the one results screen (the suite's plan, Task S6): mkrows.page()'s, whatever is in the
# tests' results. Its bank (cart8m-menu) alone on the 6502, then the whole cartridge.
DTNEW = 0xFF            # a row not run
ROWAT = {r['sym']: i if i < 16 else i + 7 for i, r in enumerate(mkrows.table()['rows'])} if (BUILD / 'rows.json').exists() else {}


class MenuRun(SuiteRun):
    """The menu's bank with a machine's results in low RAM. raw: {row's SYM: what its test left, its result's name, a RAM
    row's bad bits, or a number}, the others OK as op8 or opx has them; own: DT_OWN."""

    def __init__(self, machine, raw=(), own=0, **kw):
        super().__init__(machine, None, 'menu')
        good, ram = OP8 if machine == '400/800' else OPX, self.hw.ram
        ram[0x340:0x35E] = b'\xFF' * 0x1E
        for r in mkrows.shown(machine, 'MENU'):
            v = {**good, **dict(raw)}[r['sym']]
            ram[0x340 + ROWAT[r['sym']]] = v if r['sym'] in raw and isinstance(v, int) and v in (0, DTNEW) else r['results'][str(v)][0]
            if r['part'] == 'RAM' and isinstance(v, int):
                ram[0x34F + ROWAT[r['sym']]] = v
        ram[0x356] = own
        self.put(RAMTOP=0xC0, INOK=7, INSTAT=0x0F, MSEL=3, **kw)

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
    for row, _, num, *_ in mkrows.results_of(machine, res, 'MENU'):
        cols[row['line']] = op_colour(num)
    cols[1] = op_colour({'PASS': 0, 'NOT ALL TESTED': mkrows.NONE}.get(want[1], mkrows.BAD))
    got = list(ram[r.lab['ROWCOL']:][:24])
    return miss + [f'{machine} {what}: the colours {bytes(got).hex()}, not {bytes(cols).hex()}'] * (got != cols)


def op_suite_menurows(screens, events, out):
    """The page for every kind of result of every row, a fault with each other part's, the chips' CAN'T TESTs with the test
    run and not, three faults at once, what has no row (test 1's own), a machine with nothing run but the RAM."""
    miss = []
    for machine, good in (('400/800', OP8), ('XL/XE', OPX)):
        rows = {x['sym']: x for x in mkrows.shown(machine, 'MENU')}
        runs = [('good', {}, {}, 'OK')] + [(f'own {k}', {}, {}, k) for k in ('BAD', 'CANT', None)]
        pia = {'SELF': 'CANT', 'BASIC': 'CANT', 'B4': 'CANT'} if machine == 'XL/XE' else {}
        cants = {'PIA': {'JOYSTICKS': 'CANT', 'PADDLES': 'CANT2'} | pia, 'POKEY': OPNOPOKEY, 'ANTIC': {'PICTURE': 'CANT'},
                 'GTIA': {'CONSOLE': 'CANT', 'JOYSTICKS': 'CANT2', 'SOUND': 'CANT2', 'PICTURE': 'CANT2'}}
        for s, x in rows.items():
            kinds = {}
            for sym, v in x['results'].items():
                if machine in x['cant'].get(sym, machine):
                    kinds.setdefault((v[1].split()[0], sym == 'CANT2', sym == 'MORE'), sym)
            runs += [(f'{s} {sym}', {s: int(sym) if sym.isdigit() else sym},     # (a chip's: its tests', good before it)
                      {k: v for k, v in cants.get(s, {}).items() if k != 'SELF' and x['results'][sym][0] >= mkrows.BAD}, 'OK') for sym in kinds.values()]
            if not (machine == '400/800' and s in ('B4', 'BASIC')):         # (none there, run or not)
                runs.append((f'{s} not run', {s: DTNEW}, {s: None}, 'OK'))
        runs += [('nothing of its own run', {s: DTNEW for s in ('B4', 'BASIC')}, {s: 'NONE' for s in ('B4', 'BASIC')}, 'OK')] * (machine == '400/800')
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
                  {s: ('NONE' if (machine, s) == ('400/800', 'BASIC') else None) for s in good if s not in ('PIA', *OPRAM, 'ANTIC', 'GTIA', 'POKEY', 'B4', 'OWN')}, None)]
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
    first the end's sound again. Then the start, from the RAM test."""
    miss = []
    kbbk, sysc = (int(m[1]) for m in re.finditer(r'-d:(?:KBBK|SYSCBK)=(\d+)', head_of(BUILD / 'cart8m-menu.lab', 4096)))
    bank = {0: (0, None), 1: (1, 1), 2: (kbbk, 2), **{n: (2, n) for n in (3, 4, 5, 6)}, 7: (sysc, 7), 9: (1, 8)}
    names = {0: 'ZERO PAGE0', 1: 'OS1', 2: 'KEYBOARD2', 3: 'CONSOLE3', 4: 'JOYSTICKS4', 5: 'PADDLES5', 6: 'SOUND6', 7: 'PICTURE7'}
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
                sel = sel and {4: 1, 2: 7, 3: 0}[sel]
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
    for n, kw, want in ((9, dict(RAMTOP=0x20), None), (0, dict(MSEL=0), 'up'), (0, dict(MSEL=7), 'down')):
        r = MenuRun('XL/XE')
        r.put(**kw)
        r.go('MENU')
        r.hw.presses = [(r.hw.line + 500, r.hw.line + 2000, 'KB', 0x30) if n == 9 else (r.hw.line + 500, r.hw.line + 2000, 'CON', 4 if want == 'up' else 2)]
        t, got = r.hw.line + 6000, None
        while r.hw.line < t and not got:
            got = r.go()
        if n == 9:
            miss += [f'9 with 8K: {got}'] * bool(got) + ['9 on the page with 8K'] * ('9=' in r.page()[23])
        else:
            miss += [f'{want}, round the end: {r.chosen()!r}'] * (r.chosen() != names[7 if want == 'up' else 0])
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


def op_suite_menus(machine, runs, last, own, screens, events, out):
    """The menu each time it shows, half a second after it came: runs in order, [(results, the chosen name's letters)], letter for
    letter but own's, {line: text}; all but the end's quiet, the border black. last: None, or the end's: its border, and the notes (POKEY out: the speaker's) from the last menu's start on, once
    (no more in the 20 s the run goes on, at least)."""
    miss, up, seen, t0, at = [], None, [], 0, {}
    for t, sc in sorted(screens.items()):
        rows = {int(m[1]): m[2] for m in re.finditer(r'(?m)^([ \d]\d)\|(.*)$', sc)}
        miss += [f'{t} s: an old page: {rows.get(0)!r}'] * bool(re.match('#(menu|results)#', rows.get(0, '')))
        if not rows.get(0, '').startswith('MENU '):
            up = None
            continue
        up = t if up is None else up
        at[up] = t
        if t - up >= .5:
            p = [re.sub('(START/)[]~]=', r'\1>=', rows.get(n, '')) for n in range(24)]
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
        want = [own.get(n, w.rstrip()) for n, w in enumerate(mkrows.page(machine, res, 'MENU'))]
        miss += [f'menu {i + 1}, {t} s, line {n}: {g!r}, not {w!r}' for n, (g, w) in enumerate(zip(p, want)) if g != w]
        miss += [f'menu {i + 1}, {t} s: {got!r} chosen, not {sel!r}'] * (got != sel)
    miss += [f'a menu more: {t} s, {p[1]!r}' for t, p, *_ in seen[len(runs):][:1]]
    for t, end in at.items():
        col = [v for ln, r, v in events if r == 0xD01A and ln <= end * LPS][-1:]
        miss += [f'the menu at {t} s: the border ${col[0]:02X}, a sound before the end'] * (col != [0] and not (last and t == t0))
    if last and seen:
        col, want = last
        end = max(screens)
        if runs[-1][0]['POKEY'] == 'OK':
            miss += carttest._notes(t0 - 0.6, end + 1, tuple(w[:2] for w in want), None, screens, events, out)
        else:                   # (on the console speaker, each note's length)
            import sim
            got = [n / 1000 for t, n, _ in sim.speaker(carttest.spkevents(events)) if t >= (t0 - 0.6) * 1000]
            if len(got) != len(want) or any(abs(n - w[1]) > .04 for n, w in zip(got, want)):
                miss.append(f'the speaker {got}, not {[w[1] for w in want]}')
        cols = [v for ln, r, v in events if r == 0xD01A and ln > (t0 - 0.6) * LPS]
        miss += [f'the border last ${cols[-1] if cols else 0:02X}, not ${col:02X}'] * (not cols or cols[-1] != col)
        miss += [f'only {end - t0:.0f} s of the end'] * (end - t0 < 20)
    return miss[:16]


CHOICE = ('KEYBOARD', 'CONSOLE', 'JOYSTICKS', 'PADDLES', 'SOUND', 'PICTURE')    # (tests 2 to 7's names on the menu, their rows' too)


def menus_of(res, left=()):
    """[(results, chosen)]: the menu after test 1, 2 ... 7 of a run of all, res the last's; left: the tests that show the same before."""
    return [({k: v for k, v in res.items() if k not in CHOICE[i:] or k in left}, (*CHOICE, 'ZERO PAGE')[i]) for i in range(7)]


def op_suite_menu_checks():
    out = {}
    doom = len(sig_notes(5))
    end = ['--auto', '--on', '~#video#modes@3', 'CON:START', '--on', '~|MENU &&zero#page', '-', '--onend', '24']
    for x, machine, m in (('800', '400/800', []), ('xl', 'XL/XE', XL3 + ['--basic', '@BASIC'])):
        xl = x == 'xl'
        good = {**(OPX if xl else OP8), **({'XOS': 'K2', 'BASIC': 'OK'} if xl else {})}
        nopia = {k: v for k, v in OPNOPIA.items() if xl or k in CHOICE}
        three = {**good, 'PIA': 'GONE', 'POKEY': 'GONE', 'B2': 0x50, **nopia, **OPNOPOKEY, 'OWN': 'CANT'} | ({'BASIC': 'CANT2'} if xl else {})
        cant = {'PIA': 'GONE'} | ({'SELF': 'CANT'} if xl else {})
        t1bad = lambda i: (0x34, sig_items(30, [dict(i=i)]))
        gtia = dict(CONSOLE='CANT', JOYSTICKS='CANT2', SOUND='CANT2', PICTURE='CANT2')
        for k, res, given, mask, opt, last in ((
                # the verdict's other kinds: not all tested (the RAM test skipped); test 1's items, an OS chip's, BASIC's, the cartridge's own; two banks;
                # a chip the dead test called good, bad since: its code; one item of two tests, the first's name
                ('notall', {k: v for k, v in good.items() if k not in ('B2', 'B3')}, dict(B2=DTNEW, B3=DTNEW, B4=DTNEW), '', ['--con', 'SELECT:5:1'], (0x1C, sig_notes(7))),
                # (test 1 skipped, START 0.25 s after its page came, S just up: op-suite-press)
                ('skip', {**good, 'OWN': 'CANT'}, {}, '', ['--on', '~CARTRIDGE  BANK 1', 'KB:3E'], (0x1C, sig_notes(7))),
                ('os', {**good, 'OE0': 'UNKNOWN'}, {}, '', ['--rompoke', 'E123=00'], t1bad(3)),
                ('own', {**good, 'OWN': 'BAD'}, {}, '', ['--carpoke', f'{suitestart()},{spkbank()}:A010=00'], t1bad(6)),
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
        out[f'op-suite-menu-new-{x}'] = ('diag-cart-8mbit.car', m + SUITE + ['--dtres', dtres(**GOODDT[x]), '--auto', '--on', '~|MENU @0.8', '-', '--onend', '0.1'],
                                         [('fn', 100, functools.partial(op_suite_menus, machine, [(first, 'KEYBOARD')], None, {}))])
        # results kept, test 3's fault with them: test 1 skipped, SELECT and OPTION not seen, test 3 again left with X, the
        # RAM test again, the long memory test and back
        some = {**first, 'OWN': 'CANT'}
        bad = {**some, 'CONSOLE': 'MORE'}
        on = lambda *a: sum((['--on', c, k] for c, k in a), [])
        go = ('=GO ON@1', 'KB:21')
        out[f'op-suite-menu-kept-{x}'] = (
            'diag-cart-8mbit.car', m + SUITE + ['--dtres', dtres(**GOODDT[x])] + on(
                ('RAM TEST  &&=GO ON@1', 'KB:21'), ('~CARTRIDGE  BANK 1', 'KB:3E'), ('TEST 1&&=GO ON@1', 'KB:21'),
                ('~|MENU @2', 'KB:1A'), ('ONE DEAD?@1', 'KB:21'), ('~CONSOLE SPEAKER@3', 'KB:2B'), ('TEST 3 @1', 'KB:21'),
                ('~|MENU @2', 'KB:1A'), ('ONE DEAD?@1', 'KB:16'),
                ('~|MENU @2', 'KB:32'), ('~RAM TEST  &&TESTING', '-'), ('RAM TEST  &&=GO ON@1', 'KB:21'),
                ('~|MENU @2', 'KB:30'), ('END AFTER PASS@1', 'KB:21'), ('#summary#@1', 'KB:21'), ('~|MENU @2', '-')) + ['--onend', '0.5'],
            [('fn', 300, functools.partial(op_suite_menus, machine, [
                (some, 'KEYBOARD'), (bad, 'JOYSTICKS'), (bad, 'CONSOLE'), (bad, 'OS' + ' D' * (not xl)), (bad, 'OS' + ' D' * (not xl))], None, {}))])
    good = {**OPX, 'XOS': 'K2', 'BASIC': 'OK'}
    out['op-suite-menu-tape'] = ('diag-32k-xl-xe.cas', XL3 + ['--basic', '@BASIC'] + end,
                                 [('fn', 330, functools.partial(op_suite_menus, 'XL/XE', menus_of(good), (0xC8, sig_notes(3) * 2),
                                                                {23: '0-7=RUN THAT TEST'}))])
    return out


CHECKS.update({'op-suite-menu-rows': (None, [], [('fn', 0, op_suite_menurows)]),
               'op-suite-menu-keys': (None, [], [('fn', 0, op_suite_menukeys)]),
               'op-suite-press': (None, [], [('fn', 0, op_suite_press)]),
               'op-suite-menu-items': (None, [], [('fn', 0, op_suite_menuitems)]), **op_suite_menu_checks()})


PAGE = 512              # a word's samples: whole pages of this many
HOLD = 0xF0             # a hold in a word's bytes: this, then its count (speak.asm's WHOLD)
HOLD_MIN = 6            # the shortest hold (tools/mkwords.py)
KEYLATE = 257           # scan lines from a key down to the player's look at most: a hold
                        # (255) and the plain byte after it
RAMP = 78               # its ramps: 5 ms of samples (tools/mkwords.py), to and from PIN
PIN, PIN_RUN = 7, 16    # mkwords.py's pin: a stretch within levels 7-8 this long is 7 (the
                        # console speaker's rest: the flow-first plan's Task 12)
STEP = 14               # the largest step between two samples in any word (measured: Kokoro's
                        # af_heart, random's d burst, 15 then 1; espeak's words had 11)
LINE = 104              # cycles between two samples at most (a scan line has 105
                        # for the CPU with the screen off)
NODE = 0x5A             # (a node for the runs: the bank must hand it back)
NOKEY = {'check_supply'}        # the words no key stops (build.py's NOKEY_WORDS: Task D1)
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


class WordRun:
    """The word banks as py65 runs them (the build's banks, build/dead<N>.bin):
    a word from its bank's $A003 with A its entry, Y a node, as XBANK enters
    it (y, s: Y's and S's start), to the bank switch that leaves the word
    banks. Reads: the cartridge,
    SKSTAT ($FB, a key without SHIFT, once keyat scan lines have started,
    WSYNC writes, if given; else $FF), and POKEY's RANDOM and IRQST
    (WSTART's out rule, P_POKEYOUT: Task PO): with POKEY there RANDOM
    reads $FF while SKCTL is 0 and steps at every read else; out (an
    XL/XE's empty bus) both read $FF. Writes: WSYNC, AUDC1, CONSOL (the
    speaker), DMACTL, AUDCTL, PBCTL, SKCTL and the out rule's timers (IRQEN,
    STIMER, AUDF2-4, AUDC2-4); any other is a miss (CONSOL and TRIG0 read
    too: since Task 12 START and fire stop no word, C7). The bank switch
    itself ($BFF0: XBANK) is done here, as the cartridge does it: bank X,
    then $A003."""

    OUTRULE = {0xD202, 0xD203, 0xD204, 0xD205, 0xD206, 0xD207, 0xD209, 0xD20E}

    def __init__(self, syms):
        self.syms = syms
        self.wbanks = range(syms['RIDWB'], syms['RIDWB'] + syms['RIDWN'])
        self.img = {b: (BUILD / f'dead{b}.bin').read_bytes() for b in self.wbanks}

    def __getitem__(self, a):
        if 0xA000 <= a < 0xC000:
            d = self.img[self.bank]
            return d[a - 0xA000] if a - 0xA000 < len(d) else 0xFF
        if a == SKSTAT:
            self.keyreads += 1
            return 0xFB if self.keyat is not None and len(self.lines) >= self.keyat else 0xFF
        if a == 0xD20A:                 # RANDOM (P_POKEY0, P_POKEYOUT)
            self.rnd = (self.rnd + 37) & 0xFF
            return 0xFF if self.out or not self.skctl else self.rnd
        if a == 0xD20E:                 # IRQST: out, the empty bus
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
        elif a == PBCTL:
            self.pbctl = v
        elif a == 0xD20F:
            self.skctl, self.skw = v, self.skw + 1
        elif a not in (0xD400, 0xD208) and a not in self.OUTRULE:
            self.miss.add(f'a write of ${a:04X}')

    def run(self, bank, entry, keyat=None, out=False, y=NODE, s=0xFF):
        """(its misses, the AUDC1 writes [(the WSYNC writes before it, the
        value)], the most cycles between two WSYNC writes, PBCTL at the
        end ($3C at the start), the banks it went through, the bank it
        left for); the CONSOL writes the same way in self.spk. out: POKEY
        out (RANDOM and IRQST read $FF)."""
        from py65.devices.mpu6502 import MPU
        self.bank, self.keyat, self.aud, self.lines, self.miss = bank, keyat, [], [], set()
        self.spk, self.out, self.skctl, self.rnd = [], out, 3, 0
        self.pbctl, self.keyreads, self.skw, banks = 0x3C, 0, 0, [bank]
        m = self.mpu = MPU(memory=self, pc=0xA003)
        m.a, m.x, m.y, m.sp = entry, bank, y, s
        for _ in range(4_000_000):
            if m.pc == XBANK:               # sta $D500,x / jmp $A003
                if m.x not in self.wbanks:
                    break
                self.bank = m.x
                banks.append(m.x)
                m.pc = 0xA003
                m.processorCycles += 8
                continue
            m.step()
        else:
            self.miss.add('never left the word banks')
        if m.sp != s:
            self.miss.add(f'S ${m.sp:02X}')
        gap = max((b - a for a, b in zip(self.lines, self.lines[1:])), default=0)
        return sorted(self.miss), self.aud, gap, self.pbctl, banks, m.x


def words():
    """--words: the words and the word banks.
    Every word's file (src/deadtest/words/*.bin, decoded: levels()): its
    holds by mkwords.py's rules; its samples whole pages; its first and
    last level 0, a voice that is off; the 5 ms after its first and before
    its last level 0 (its ramps) step by 1 at most and stay under 8 (the
    console speaker's bit clear: no click there either), and no two samples
    anywhere by more than STEP (the most the words have: the speech's own);
    pinned (mkwords.py's pin: no stretch of PIN_RUN samples or more within
    levels 7-8 holds an 8, so the speaker rests in a silence: the
    flow-first plan's Task 12).
    Every word the show banks say played from the build's banks (WordRun: the bank and entry
    that build/ridbanks.asm gives it), with no key, on each pass (Task PO:
    speak.asm's two entries a part). POKEY's (its entry): AUDC1 first
    written $10 (level 0) before any scan line, then written for exactly
    its file's plain bytes' samples, each on its own scan line (sample i
    after i + 1 WSYNC writes: a hold's scan lines pass with no write, the
    level staying), CONSOL never written, and as many scan lines in all as
    the file has samples (a hold at the end too: the word lasts as long as
    it did stored plain); LINE cycles at most between two WSYNC writes (so
    none is late, where a word goes on in the next bank too); the level
    left at 0, the node handed back in Y to the show bank, PBCTL untouched.
    The speaker's (its entry + $80): each of those samples' top bit (bit 3)
    written to CONSOL on the same scan line, AUDC1 never written, the same
    scan lines, the node handed back in Y to SPKBK2 (its speaker walk).
    POKEY out (RANDOM and IRQST $FF: an XL/XE's empty bus): POKEY's entry
    skips the word, no scan line, no AUDC1 or CONSOL write, the node back
    to the show bank at once (WSTART's out rule). On both passes the key
    read after every plain byte and not otherwise (SKSTAT three times, a key
    or none: C7, a key without SHIFT, $FB on three reads running; CONSOL and
    TRIG0 never read).
    With a key down from a loud sample on (its first of level 12 or more,
    or its loudest): the word plays to the first plain byte that ends at
    or after the key, then on POKEY the level comes down a step at a time
    to 0 (CONSOL never written), on the speaker it rests at once (one
    CONSOL write of 0, AUDC1 never written); PBCTL untouched and Y = 1 goes
    back to the show bank (node 1 itself says a key stopped it: since the
    flow-first plan's Task 8 no PIA bit, ruling F5: a bad PIA keeps
    nothing; before, PBCTL bit 1 said it). And with a key down from the
    middle of a hold (the word's longest with a plain byte after it): the
    same, the hold played out first, KEYLATE scan lines at most after the
    key. But NOKEY's words (build.py's NOKEY_WORDS: the over-voltage line,
    speak.asm's WPAGE with nokey; Task D1) read no key at all, and with one
    down play whole on both passes, the node handed back."""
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
    if bad:
        return len(bad)
    syms = ridsyms()
    lev = {k: v for k, v in lev.items() if 'RIDWI_' + k in syms}    # (the rows' own: op-word-*)
    run, cut, inhold, gaps, through, whole = WordRun(syms), 0, 0, 0, set(), 0
    spkbk2 = syms['SPKBK2']

    def played(q, plain, spk, miss, aud, gap, pbctl, left, home, keys):
        """A whole word's run on POKEY's pass (spk False) or the speaker's:
        what is wrong with it."""
        want = [(p - 1 + k, q[p - 1 + k]) for p in plain for k in (0, 1)]
        got = ([(k - 1, v & 15) for k, v in aud[1:]] if not spk else
               [(k - 1, v) for k, v in run.spk])
        if spk:
            want = [(i, x & 8) for i, x in want]
        diff = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b),
                    min(len(got), len(want)))
        return (miss[0] if miss else
                f'left for bank {left}, not {home}' if left != home else
                (f'AUDC1 first ${aud[0][1]:02X}, not $10' if not aud or aud[0] != (0, 0x10) else
                 'a write not volume-only' if any(v & 0xF0 != 0x10 for _, v in aud) else
                 f'{len(run.spk)} CONSOL writes on POKEY\'s pass, not 0' if run.spk else None)
                if not spk else
                f'{len(aud)} AUDC1 writes on the speaker\'s pass, not 0' if aud else None) or (
                (f"a write for sample {got[diff][0]}: {got[diff][1]}, the file's next plain "
                 f'sample is {want[diff][0]}: {want[diff][1]} (each write on its sample\'s scan '
                 f'line)') if diff < min(len(got), len(want)) else
                f"{len(got)} samples written, the file's plain bytes have {len(want)}"
                if len(got) != len(want) else
                f'{len(run.lines)} scan lines, the file has {len(q)} samples'
                if len(run.lines) != len(q) else
                f'{gap} cycles between two scan lines' if gap > LINE else
                f'Y ${run.mpu.y:02X} handed back, not the node' if run.mpu.y != NODE else
                f'PBCTL ${pbctl:02X}' if pbctl != 0x3C else
                f'{run.keyreads} key reads, not {keys} (SKSTAT three times after each plain byte'
                f'{", none in a word no key stops" if not keys else ""})'
                if run.keyreads != keys else None)

    def stopped(q, plain, at, spk, miss, aud, pbctl, left):
        """A key down from scan line at on, on POKEY's pass (spk False) or
        the speaker's: what is wrong with the run."""
        e = next((p for p in plain if p + 1 >= at), None)   # the look that sees it
        if e is None:
            return 'no plain byte after the key (the check, not the build)'
        want = [(p - 1 + k, q[p - 1 + k]) for p in plain if p <= e for k in (0, 1)]
        n = len(want)
        if spk:
            got = [(k - 1, v) for k, v in run.spk]
            ok = got == [(i, x & 8) for i, x in want] + [(want[-1][0], 0)] and not aud
        else:
            got = [(k - 1, v & 15) for k, v in aud[1:]]
            ok = (got[:n] == want and [v for _, v in got[n:]] == list(range(q[e] - 1, -1, -1))
                  and not run.spk and all(v & 0xF0 == 0x10 for _, v in aud))
        return (miss[0] if miss else
                f'the key at scan line {at}, seen {e + 1 - at} later' if e + 1 - at > KEYLATE else
                ('the speaker: not each sample\'s top bit to the look that sees it, then one 0'
                 if spk else 'played on with a key down, or not to the look that sees it, or '
                 'not down a step at a time on POKEY alone') if not ok else
                f'left for bank {left}, not the show bank' if left != SHOWBK else
                f'Y ${run.mpu.y:02X}, not 1' if run.mpu.y != 1 else
                f'PBCTL ${pbctl:02X}, not $3C (untouched: node 1 says a key stopped it)'
                if pbctl != 0x3C else None)

    for name, (q, plain, holds, _) in lev.items():
        bank, entry = syms[f'RIDW_{name}'], syms[f'RIDWI_{name}']
        keys = 0 if name in NOKEY else 3 * len(plain)
        why = None
        for spk in (0, 1):
            miss, aud, gap, pbctl, banks, left = run.run(bank, entry | 0x80 * spk)
            gaps = max(gaps, gap)
            through.update(banks)
            why = why or played(q, plain, spk, miss, aud, gap, pbctl, left,
                                spkbk2 if spk else SHOWBK, keys)
        miss, aud, gap, pbctl, banks, left = run.run(bank, entry, out=True)
        why = why or (miss[0] if miss else
                      'POKEY out: played' if aud or run.spk or run.lines else
                      f'POKEY out: left for bank {left}, not the show bank' if left != SHOWBK else
                      f'POKEY out: Y ${run.mpu.y:02X} handed back, not the node'
                      if run.mpu.y != NODE else None)
        if why:
            bad.append(f'{name} (bank {bank}, entry {entry}): {why}')
            continue
        at = next((i for i, x in enumerate(q) if x >= 12), q.index(max(q))) | 1
        mid = max(((k, i) for i, k in holds if any(p > i for p in plain)), default=None)
        for spk in (0, 1):
            miss, aud, gap, pbctl, _, left = run.run(bank, entry | 0x80 * spk, at)
            if name in NOKEY:               # a key down: it plays on, whole, as with none
                why = played(q, plain, spk, miss, aud, gap, pbctl, left,
                             spkbk2 if spk else SHOWBK, 0)
                whole += 1
                if why:
                    bad.append(f'{name} (bank {bank}, entry {entry | 0x80 * spk}), a key at scan '
                               f'line {at}: {why} (no key stops it)')
                continue
            why = stopped(q, plain, at, spk, miss, aud, pbctl, left)
            cut += 1
            if why:
                bad.append(f'{name} (bank {bank}, entry {entry | 0x80 * spk}), a key at scan '
                           f'line {at}: {why}')
                continue
            if mid is None:
                continue
            k = mid[1] + mid[0] // 2 + 1        # (the hold's middle scan line)
            miss, aud, gap, pbctl, _, left = run.run(bank, entry | 0x80 * spk, k)
            why = stopped(q, plain, k, spk, miss, aud, pbctl, left)
            inhold += 1
            if why:
                bad.append(f'{name} (bank {bank}, entry {entry | 0x80 * spk}), a key at scan '
                           f'line {k}, in a hold of {mid[0]}: {why}')
    if through != set(run.wbanks):
        bad.append(f'banks {sorted(set(run.wbanks) - through)}: no word')
    if not inhold:
        bad.append('no word with a hold to press a key in')
    print(f"word banks {run.wbanks[0]}-{run.wbanks[-1]} ({len(run.wbanks)}): {len(lev)} words "
          f"played on POKEY, then on the speaker, each its own file's samples on their scan "
          f"lines, and skipped with POKEY out; {gaps} cycles at most between two; {cut} cut by a "
          f"key, {inhold} again by a key during a hold, {whole} ({', '.join(sorted(NOKEY))}) "
          f"played whole with a key down: {'PASS' if not bad else 'FAIL'}")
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
    $A000 and $A003, rts at $A006: a run from DEADBK, the build's, and
    after test 2's bank the speaker's, SPKBK, the flow-first plan's Task 1,
    then the bad-PIA round's NOPIABK and SPKNPBK, its Task 8, and nothing
    else) carry the ordinary header and a right CRC32, every other bank the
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
    run = [i for i in dead if kb is None or i < kb]
    syms = ridsyms()
    late = [i for i in dead if i not in run]
    want_late = [syms.get(k) for k in ('SPKBK', 'NOPIABK', 'SPKNPBK', 'SPKBK2')]
    if not run or run != list(range(DEADBK, DEADBK + len(run))):
        bad.append(f'dead banks {run}: want a run from bank {DEADBK} (DEADBK)')
    if None in want_late or late != want_late:
        bad.append(f"dead banks after test 2's {late}: want the speaker's, SPKBK, the "
                   f"bad-PIA round's, NOPIABK and SPKNPBK ({want_late}: the flow-first plan's "
                   f"Task 8), and the speaker's second, SPKBK2 (its Task 12), alone")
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
    print(f'{name}: {len(banks)} banks, dead banks {run[0] if run else "-"}-'
          f"{run[-1] if run else '-'} and {', '.join(map(str, late)) or '-'}, the chips' bank "
          f"{chip} (test 2's), test 2's {kb}, test 7's {sc}: "
          f"{'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad) + font_layout(banks, run[:5] + late[:3], chip)    # (SPKBK2 shows nothing)


def font_layout(banks, dead, chip):
    """The suite's own font where its screens take it from (build.py's
    fonts(), build/sfont.bin): bank 0's at $BC00 (characters 0-63), and
    after it at $BE00 the keyboard test's arrows ($5C-$5F) and bar ($7C) for
    the system banks' copy in RAM; the chips' bank's (test 2's since BB1)
    at $BC00 (characters 0-63: the RAM test's screen while that bank is in,
    whose title bar GTIA's collision probe needs lit; system/main.asm's
    CHIPIN); every dead program
    bank's at $BC00 (the first five, and SPKBK: the speaker's screen's
    title row)."""
    sfont = (BUILD / 'sfont.bin').read_bytes()
    want = [(0, 0x1C00, sfont[:0x200], 'characters 0-63'),
            (0, 0x1E00, sfont[0x2E0:0x300] + sfont[0x3E0:0x3E8], 'the arrows and the bar')]
    want += [(chip, 0x1C00, sfont[:0x200], 'characters 0-63')] if chip is not None else []
    want += [(b, 0x1C00, sfont[:0x200], 'characters 0-63') for b in dead]
    bad = [f'bank {b} ${0xA000 + at:04X}: not the font ({what})'
           for b, at, data, what in want if banks[b][at:at + len(data)] != data]
    print(f"the suite's font in bank 0, the chips' bank and the dead test's program banks: "
          f"{'PASS' if not bad else 'FAIL'}")
    for m in bad:
        print(' ', m)
    return len(bad)


SIZES = {'imp': 1, 'acc': 1, 'imm': 2, 'zpg': 2, 'zpx': 2, 'zpy': 2, 'inx': 2, 'iny': 2,
         'rel': 2, 'abs': 3, 'abx': 3, 'aby': 3, 'ind': 3}
STACKOPS = {0x00: 'BRK', 0x08: 'PHP', 0x20: 'JSR', 0x28: 'PLP', 0x40: 'RTI', 0x48: 'PHA',
            0x60: 'RTS', 0x68: 'PLA'}


def static():
    """Stage B (SBBEG-SBEND in the first dead bank, DEADBK) uses no stack,
    no zero-page or indirect addressing, no unknown opcode, and reads
    nothing at $C000-$FFFF but the chips ($D000-$D7FF): every instruction,
    in order."""
    from py65.devices.mpu6502 import MPU
    lab = {}
    for line in lines_of(BUILD / f'dead{DEADBK}.lab'):
        p = line.split()
        if len(p) == 3:
            lab[p[2].upper()] = int(p[1], 16)
    code = (BUILD / f'dead{DEADBK}.bin').read_bytes()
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
    return (len(bad) + static_noram(table) + static_vstuck() + static_piaa()
            + static_pokey() + static_timers() + static_bus() + static_store() + static_pb_safe()
            + static_ctl_safe()
            + static_serial()
            + static_speaker(table)
            + static_stagea_timer() + static_pokparts()
            + static_conbank(table) + static_spkbk2(table)
            + static_handover(table) + static_show_stores(table)
            + static_deadbk(table) + static_pia_writes(table) + static_nopia(table)
            + static_ybit6() + static_inputs(table)
            + static_suite_vcount() + static_suite_piachk() + static_signals()
            + static_tables() + static_os_part() + static_known_gaps()
            + static_hintrows())


LSTLINE = re.compile(r'^\s*\d+ ([0-9A-F]{4}) ((?:[0-9A-F]{2} )*[0-9A-F]{2})(?: \+)?\s+(.*)$')
JUMPOPS = {0x4C: 'JMP', 0x10: 'BPL', 0x30: 'BMI', 0x50: 'BVC', 0x70: 'BVS', 0x90: 'BCC',
           0xB0: 'BCS', 0xD0: 'BNE', 0xF0: 'BEQ'}


def lst_jumps(path):
    """A bank's jumps and branches from its MADS listing (build.py's -l:
    every line it assembled, macro expansions and included files too):
    [(pc, mnemonic, target)], one for each line whose bytes are a JMP
    absolute or a branch and whose source names that mnemonic (so no dta
    line's bytes are taken for one)."""
    out = []
    for ln in lines_of(path):
        m = LSTLINE.match(ln.rstrip('\n'))
        if not m:
            continue
        b = bytes.fromhex(m[2].replace(' ', ''))
        mnem = JUMPOPS.get(b[0])
        words = [w.upper() for w in m[3].split(';')[0].split()[:2]]
        if mnem is None or mnem not in words or len(b) != (3 if mnem == 'JMP' else 2):
            continue
        pc = int(m[1], 16)
        out.append((pc, mnem, b[1] | b[2] << 8 if mnem == 'JMP'
                    else (pc + 2 + (b[1] ^ 0x80) - 0x80) & 0xFFFF))
    return out


def go_banks():
    """The banks that can go on to the suite, each with main.asm's handover
    (ruling R52 as the flow-first plan's Task 1 has it: every bank that can
    go on carries it): the show bank, the speaker's bank SPKBK, and the
    bad-PIA round's NOPIABK and SPKNPBK (the flow-first plan's Task 8), as
    [bank]; those the build hasn't left out."""
    syms = ridsyms()
    return [SHOWBK] + [syms[k] for k in ('SPKBK', 'NOPIABK', 'SPKNPBK') if k in syms]


def static_handover(table):
    """The hand-over (handover, main.asm), in the banks that can go on alone
    (go_banks(): the show bank, SPKBK, NOPIABK and SPKNPBK; ruling R52: no
    other bank goes on, so no other carries it): of every dead bank's labels
    (the program banks, the rows', the word banks, the banks after
    test 2's and the standalone) only theirs have HANDOVER. It has no gate:
    HANDOVER is HO_GO (POKEY's gate, the POKEY-out plan's Task P2's for
    ruling F14, went with Mike's ruling F14-2: with POKEY out START, fire or
    the stick goes on; no bank has HO_OUT); the PIA's gate (FX2, ruling
    R42's interim) and its refusal naming the PIA (ho_pia, R50) went with
    the flow-first plan's Task 8 (call C11), so no bank has HO_PIA, SQ_SHOW
    or HP_PIA. From HO_GO it runs no OS ROM routine: to its
    first jump no stack, zero-page or indirect use and no read of
    $C000-$FFFF but the chips, and that jump is JMP $BFE0, the bank's own
    tail (Mike, 2026-11-27: "don't use the roms use your own routines").
    And from the listings (lst_jumps): every jump or branch into handover
    (HANDOVER to that JMP $BFE0) from outside it lands on HANDOVER, and
    there is one at least; and no dead bank has a JMP $BFE0 but a HO_GO's
    own."""
    bad, ours = [], set()
    goers = go_banks()
    syms = ridsyms()
    for k in ('SPKBK', 'NOPIABK', 'SPKNPBK'):
        if k not in syms:
            bad.append(f'no {k} in build/ridbanks.asm')
    has = [stem for stem in dead_stems() if 'HANDOVER' in labels_of(BUILD / f'{stem}.lab')]
    if sorted(has) != sorted(f'dead{b}' for b in goers):
        bad.append(f'HANDOVER in {", ".join(has) or "no bank"}, not '
                   + ' and '.join(f'dead{b}' for b in goers) + ' alone')
    for stem in dead_stems():
        gone = [k for k in ('HO_PIA', 'HP_PIA', 'SQ_SHOW', 'HO_OUT')
                if k in labels_of(BUILD / f'{stem}.lab')]
        if gone:
            bad.append(f"{stem}: {', '.join(gone)}: a gate's (C11, F14-2: gone)")
    for bank in goers:
        path = BUILD / f'dead{bank}.lab'
        lab = labels_of(path)
        code = path.with_suffix('.bin').read_bytes()
        at = lambda a, k: code[a - 0xA000:a - 0xA000 + k]
        ho, go = lab.get('HANDOVER'), lab.get('HO_GO')
        if ho is None or go is None or ho != go:
            bad.append(f'dead{bank}: no HANDOVER, or not HO_GO (no gate: F14-2)')
            continue
        pc = go                                      # on: to the tail
        while True:
            op = at(pc, 1)[0]
            mnem, mode = table[op]
            size = SIZES[mode]
            arg = int.from_bytes(at(pc + 1, size - 1), 'little')
            if mnem == 'JMP':
                if mode != 'abs' or arg != 0xBFE0:
                    bad.append(f'dead{bank} ${pc:04X}: JMP {"(" if mode == "ind" else ""}'
                               f'${arg:04X}{")" if mode == "ind" else ""}, not JMP $BFE0')
                break
            if (op in STACKOPS or mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny', 'ind')
                    or mode in ('abs', 'abx', 'aby') and arg >= 0xC000
                    and not 0xD000 <= arg < 0xD800 and mnem not in ('STA', 'STX', 'STY')):
                bad.append(f'dead{bank} ${pc:04X} {mnem} ${arg:04X}')
            pc += size
        ours.add((bank, pc))
        span = range(ho, pc + 3)
        into = [(f, m, t) for f, m, t in lst_jumps(path.with_suffix('.lst'))
                if t in span and f not in span]
        bad += [f'dead{bank} ${f:04X}: {m} ${t:04X}, into handover past its start (${ho:04X})'
                for f, m, t in into if t != ho]
        if not into:
            bad.append(f'dead{bank}: no jump to handover')
    for stem in dead_stems():                        # every dead bank and the standalone
        path, b = BUILD / f'{stem}.lst', stem[4:]
        bad += [f"{path.stem} ${f:04X}: JMP $BFE0, not ho_go's" for f, m, t in lst_jumps(path)
                if m == 'JMP' and t == 0xBFE0 and (int(b) if b.isdigit() else b, f) not in ours]
    print(f"the hand-over in the show bank, SPKBK, NOPIABK and SPKNPBK alone: no gate (no "
          f"POKEY gate since F14-2, no PIA gate since C11: no ho_out, no ho_pia), then JMP "
          f'$BFE0, no OS ROM routine; every jump there at its start; no other '
          f'JMP $BFE0: {"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def dead_stems():
    """The dead test's banks as this build makes them (build.py's
    build_dead: the program banks from DEADBK, "hello", the console bank's,
    the rows', the word banks to RIDWB + RIDWN - 1, the speaker's bank SPKBK after test 2's,
    the bad-PIA round's NOPIABK and SPKNPBK after it and the speaker's
    second, SPKBK2 (the flow-first plan's Task 12); and the standalone):
    their files' stems in build/, dead<DEADBK> to dead<N>, dead<SPKBK>,
    dead<NOPIABK>, dead<SPKNPBK>, dead<SPKBK2> and deadstd (not a bank
    number an older layout left there)."""
    syms = ridsyms()
    return ([f'dead{b}' for b in range(DEADBK, syms['RIDWB'] + syms['RIDWN'])]
            + [f'dead{syms[k]}' for k in ('SPKBK', 'NOPIABK', 'SPKNPBK', 'SPKBK2') if k in syms]
            + ['deadstd'])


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


def static_show_stores(table):
    """The writes below $A000 of the banks that go on (go_banks(): the show
    bank, the speaker's, SPKBK, and the bad-PIA round's NOPIABK and SPKNPBK;
    their listings: lst_stores), each named, none other (the no-RAM rule's
    exceptions, which --static lists): FX1's STA $0813 in spk_loop (the two
    speaker banks' alone, one each; call P1; static_spk_guard: behind a
    RAMOK), the only write to stage A's results (R50's four in ho_pia went
    with the hand-over's PIA gate: the flow-first plan's Task 8); in the
    two show banks LIVE's numbers on the live input row (row 13, B+160 to
    B+199 in the first good bank's page, B $0400, $4000 or $8000:
    framemac.asm; NOPIABK's in $0400's alone) and the 8K check's STA $3F00
    (frame.asm); NOPIABK's two STA $0813, in its spk_n (sp_n0 to sp_nm) and
    at its show (show to sh_nm: the flow-first plan's Task 15, every way into
    its round's start), each right after LDA $0813, ORA #$20 and behind a
    B1MASK (TSX, TXA, BNE past the store): R_ROMBAD bit 5, the round's mark
    that the rest of it is NOPIABK's (Task 9's fix round 2, ruling I-N1: the
    show bank's spk_n asks it before its probe, and the next round's door,
    SPKBK2's s2_dr, before its own); in the two show banks the counts' watchdog
    (show.asm's wd_go and wd_in, behind a RAMOK: STX and INC of WD_AT,
    $080C, bank 1's page; the flow-first plan's Task 11, fix round 1,
    ruling T11-3); in the two speaker banks spk_k's masks for the beeps'
    own looks (R_LC, R_LS, R_LK, $0831-$0833 in bank 1's page: the
    three-ways plan's Task 4), set and hidden, each time behind a RAMOK's
    TSX, BNE; and each one's ho_go's $033D-$033F (the XL/XE OS's
    warm-start bytes, after the gate). No zero page."""
    bad, said = [], []
    goers = go_banks()
    syms = ridsyms()
    if len(goers) < 4:
        bad.append('no SPKBK, NOPIABK or SPKNPBK in build/ridbanks.asm')
    shows = {SHOWBK, syms.get('NOPIABK')}
    for bank in goers:
        path = BUILD / f'dead{bank}.lab'
        lab = labels_of(path)
        code = path.with_suffix('.bin').read_bytes()
        go = lab.get('HO_GO')
        if go is None:
            bad.append(f'dead{bank}: no HO_GO (no handover: static_handover)')
            continue
        tail = code.find(bytes([0x4C, 0xE0, 0xBF]), go - 0xA000) + 0xA000
        live = {b + c for b in ((0x0400,) if bank == syms.get('NOPIABK')
                                else (0x0400, 0x4000, 0x8000)) for c in range(160, 200)}
        named = {'FX1': [], 'LIVE': [], '8K': [], 'HO_GO': [], 'MARK': [], 'WDOG': [], 'LOOK': []}
        spk = 'SPK_LOOP' in lab
        for pc, mnem, mode, arg in lst_stores(path.with_suffix('.lst'), table):
            zp = mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny')
            if not zp and arg >= 0xA000:
                continue
            sta = mnem == 'STA' and mode == 'abs'
            if sta and arg == R_ROMBAD0 and spk and lab['SPK_LOOP'] <= pc < lab['SP_GQ']:
                named['FX1'].append(pc)
            elif sta and arg in live and bank in shows:
                named['LIVE'].append(pc)
            elif sta and arg == 0x3F00 and bank in shows:
                named['8K'].append(pc)
            elif (mnem in ('STX', 'INC') and mode == 'abs' and arg == WD_AT0
                  and bank in shows and lab.get('WD_GO', 0x10000) <= pc < lab.get('WI_X', 0)):
                named['WDOG'].append(pc)
            elif sta and 0x033D <= arg <= 0x033F and go <= pc < tail:
                named['HO_GO'].append(pc)
            elif (sta and arg in LOOKM.values() and spk and (
                    # spk_k's looks' masks, behind a RAMOK each time: set (sq_ku's TSX, BNE to
                    # sq_km, past them) and hidden (the TSX, BNE to sq_kv after INLINES, no label
                    # between it and the stores)
                    lab['SQ_KU'] <= pc < lab['SQ_KM']
                    and code[lab['SQ_KU'] - 0xA000:lab['SQ_KU'] - 0xA000 + 2] == bytes([0xBA, 0xD0])
                    and lab['SQ_KU'] + 3 + code[lab['SQ_KU'] - 0xA000 + 2] == lab['SQ_KM']
                    or lab['SQ_KR'] <= pc < lab['SQ_KS'] and (
                        lambda at: at >= 0 and lab['SQ_KR'] + at + 3 + code[lab['SQ_KR'] - 0xA000 + at + 2]
                        == lab['SQ_KV'] > pc
                        and not any(lab['SQ_KR'] + at < a <= pc for a in lab.values()))(
                            code[lab['SQ_KR'] - 0xA000:pc - 0xA000].rfind(bytes([0xBA, 0xD0]))))):
                named['LOOK'].append(pc)
            elif (sta and arg == R_ROMBAD0 and bank == syms.get('NOPIABK')
                  and any(lab.get(lo, 0x10000) <= pc < lab.get(hi, 0) and lab[hi] == pc + 3
                          for lo, hi in (('SP_N0', 'SP_NM'), ('SHOW', 'SH_NM')))
                  and code[pc - 0xA000 - 9:pc - 0xA000] == bytes(
                      [0xBA, 0x8A, 0xD0, 8, 0xAD, R_ROMBAD0 & 0xFF,
                       R_ROMBAD0 >> 8, 0x09, 0x20])):
                named['MARK'].append(pc)
            else:
                bad.append(f'dead{bank} ${pc:04X} {mnem} ${arg:04X} ({mode})')
        if len(named['FX1']) != (bank not in shows):
            bad.append(f"dead{bank}: {len(named['FX1'])} STA ${R_ROMBAD0:04X} in spk_loop, not "
                       + ("FX1's one" if bank not in shows else "none (the speaker banks' alone)"))
        if not named['LIVE'] if bank in shows else named['LIVE']:
            bad.append(f"dead{bank}: LIVE's stores {len(named['LIVE'])}")
        if len(named['WDOG']) != (2 if bank in shows else 0):
            bad.append(f"dead{bank}: {len(named['WDOG'])} watchdog stores (WD_AT), not "
                       + ("wd_go's STX and wd_in's INC" if bank in shows else 'none'))
        if len(named['LOOK']) != {syms.get('SPKBK'): 6, syms.get('SPKNPBK'): 4}.get(bank, 0):
            bad.append(f"dead{bank}: {len(named['LOOK'])} stores of the beeps' looks' masks, not spk_k's "
                       f"(SPKBK three masks twice, SPKNPBK two; none in a show bank)")
        if len(named['MARK']) != 2 * (bank == syms.get('NOPIABK')):
            bad.append(f"dead{bank}: {len(named['MARK'])} marks (R_ROMBAD bit 5), not "
                       + ("NOPIABK's two (its show, its spk_n)" if bank == syms.get('NOPIABK')
                          else 'none'))
        said.append(f"dead{bank}: FX1's {len(named['FX1'])}, "
                    f"LIVE's {len(named['LIVE'])}, the 8K check's {len(named['8K'])}, "
                    f"ho_go's {len(named['HO_GO'])}, the mark's {len(named['MARK'])}, "
                    f"the watchdog's {len(named['WDOG'])}")
    print(f"the writes below $A000 of the show bank, SPKBK, NOPIABK and SPKNPBK: to stage A's "
          f"results only FX1's in spk_loop, behind a RAMOK, and NOPIABK's mark at its show and "
          f"in its spk_n, behind a B1MASK ({'; '.join(said)}); "
          f'no other: {"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def code_labels(lab):
    """A bank's labels that can name code: [(address, name)] sorted, from
    its .lab, but the chips' ($D000-$D7FF) and zero page."""
    return sorted((a, n) for n, a in lab.items() if 0x0100 <= a < 0xC000 and n != 'T_PASSH')


def site_of(labels, pc):
    """The labels at the nearest address at or below pc (code_labels'
    list): the names a site goes by (several can share an address)."""
    best = max((a for a, _ in labels if a <= pc), default=None)
    return sorted(n for a, n in labels if a == best)


def static_deadbk(table):
    """The first dead bank (DEADBK: dead<DEADBK>), from its listing: its writes
    below $A000 are stage B's (each page's STA abs,X in wrall, the two
    passes' writes: WRALL to WDONE), the 8K check's STA $3F00 in sbdone
    (two: $55, $AA) and in sbns (cns: CN_C's two and CN_E's, the pass's
    byte put back), no other; its TXS are bank 1's mask to S (C1U, stage
    B), the hole's $FF (SB_8F, sbdone) and sbns's two verdicts (SN_OK, S 0;
    SN_F, S $FF) and the held inputs' warning's pitch before the RAM test
    (PW_S, PW_I: main.asm's pw_go, the flow-first plan's Task 14; S is set
    again by stage B's C1U or sbns's verdict before anything reads it), no
    other (the flow-first plan's Task 6, the store-free
    RAM test, call C13: "sbns joins the RAM-writing and txs lists"); and
    sbns lies inside SBBEG-SBEND, which static() walks (no stack, zero
    page, indirect use or OS ROM read)."""
    bad = []
    path = BUILD / f'dead{DEADBK}.lab'
    lab = labels_of(path)
    labels = code_labels(lab)
    need = ('SBBEG', 'SBEND', 'WRALL', 'WDONE', 'SBDONE', 'SBNS', 'CNS', 'CN_C', 'CN_E',
            'SN_OK', 'SN_F', 'C1U', 'SB_8F', 'SBDONE_NP', 'PW_S', 'PW_I', 'RD_GO')
    if any(n not in lab for n in need):
        print(f"the first dead bank's writes below $A000 and its TXS: FAIL")
        print(f"  {path.name} has no {', '.join(n for n in need if n not in lab)}")
        return 1
    if not lab['SBBEG'] <= lab['SBNS'] < lab['SBEND']:
        bad.append(f"SBNS ${lab['SBNS']:04X} outside SBBEG-SBEND "
                   f"(${lab['SBBEG']:04X}-${lab['SBEND']:04X}): static() doesn't walk it")
    k3f = {'SBDONE': 0, 'CN_C': 0, 'CN_E': 0}
    nwr = 0
    for pc, mnem, mode, arg in lst_stores(path.with_suffix('.lst'), table):
        if mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny'):
            bad.append(f'${pc:04X} {mnem} ${arg:02X} ({mode}): zero page')
            continue
        if arg >= 0xA000:
            continue
        names = site_of(labels, pc)
        if mnem == 'STA' and mode == 'abx' and lab['WRALL'] <= pc < lab['WDONE']:
            nwr += 1
        elif mnem == 'STA' and mode == 'abs' and arg == 0x3F00 and names and names[-1] in k3f:
            k3f[names[-1]] += 1
        else:
            bad.append(f'${pc:04X} {mnem} ${arg:04X} ({mode}) at {",".join(names)}: '
                       f'a write below $A000 no list names')
    if k3f != {'SBDONE': 2, 'CN_C': 2, 'CN_E': 1}:
        bad.append(f'the STA $3F00s by site {k3f}, not sbdone 2, sbns 3 (CN_C 2, CN_E 1)')
    if nwr != 2 * 160:
        bad.append(f"{nwr} STA abs,X in wrall, not 320 (each page, both passes' orders)")
    if not lab['PW_S'] < lab['PW_I'] < lab['RD_GO'] < lab['SBBEG']:
        bad.append(f"the warning (PW_S-RD_GO) not before stage B (SBBEG ${lab['SBBEG']:04X})")
    txs = {'C1U': 0, 'SB_8F': 0, 'SN_OK': 0, 'SN_F': 0, 'PW_S': 0, 'PW_I': 0}
    for pc, mnem, _ in lst_code(path.with_suffix('.lst')):
        if mnem != 'TXS':
            continue
        names = site_of(labels, pc)
        hit = [n for n in names if n in txs]
        if hit:
            txs[hit[0]] += 1
        else:
            bad.append(f'${pc:04X} TXS at {",".join(names)}: a TXS no list names')
    if txs != dict.fromkeys(txs, 1):
        bad.append(f'the TXS by site {txs}, not one each')
    print(f"the first dead bank's writes below $A000 (stage B's {nwr}, the 8K check's "
          f"{sum(k3f.values())}: sbdone's and sbns's) and its TXS (stage B's, sbdone's, sbns's "
          f"two, the held inputs' warning's two before them), no other; sbns inside "
          f'SBBEG-SBEND: {"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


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
PIA_SITES = [(r'((CONRAM2\d+\.)?OVERVOLT\d+\.|ROWTEST\d+\.RT_(PIA|XOS|SELF)\d+\.)?P_PIAF\d+\.', 'P_PIAF'),
             (r'ROWTEST\d+\.RT_SELF\d+\.SE_[1O]$', 'SELF'),       # (port B: the self-test in, all back)
             (r'RD_SET$', 'W1'), (r'C_PK$', 'W1'),
             (r'STAGEB$', 'W2-W4'), (r'C(1|23|3|21)[BC]$', 'W5'), (r'C(1|3)U$', 'W6'),
             (r'SB_8F$', 'sbdone'), (r'RA\.(RMACH|MACHTEST\d+\.)', 'W8'), (r'RA\.(MXL|MX_P)$', 'W9'),
             (r'(TK_L|TK_PA|INLINES\d+\.IL_P|SP_O|SW_R|SW_S|LIVE\d+\..*|S2_HP|S2_HQ3'   # (S2_HQ3: s2_hd's put-back,
              r'|SQ_KR|SQ_NT|SPK_SIL|SQ_QX|SPK_ND)$', 'W10'),   # after its 256 looks' loop: ruling T2b-1; TK_L,
             #   SQ_KR and INLINES's: the three ways' read (TK_L and TK_PA: also the standalone's own tick, the three-ways plan's Task 6) (framemac.asm's INLINES: the three-ways plan's Task 4);
             #   SP_SR, SW_SR: a stick's right between a phrase's words (show.asm's spk_n, spkbank2.asm's sw_s);
             #   SQ_NT, SPK_SIL, SQ_QX, SPK_ND: the speaker's beeps' looks' port A, on and off (spkbank.asm's PAON, PAOFF)
             (r'(SPKF|SF_C)$', 'W11'),
             (r'RD_B$', 'W1'), (r'SK_X$', 'W13'), (r'SD_FF$', 'W14')]


def static_pia_writes(table):
    """Every write to the PIA ($D300-$D303) in every dead bank and the
    standalone (dead_stems(); their listings: lst_stores) is at a site the
    PIA write table lists (PIA_SITES), and P_PIAF (probe.asm: the flow-first
    plan's Task 6) is in the first dead bank (the round's probe), the show
    bank (spk_n's, every word's way back: the flow-first plan's Task 8;
    tick's, each frame before the sticks: Task 13), SPKBK (before POKEY
    out's RAM line: the POKEY-out plan's Task P2; spk_k's, each beep
    before the sticks: Task 13),
    SPKBK2 (before stage A's sample of stick 1, s2_hd: Task 14; at the next
    round's door, s2_dr; and before a phrase's speaker's pass, sw_p), the PIA row's bank (its check: row.asm), the RAM rows' test
    (bank 2 on an XL/XE: ramrow.asm), the console bank (its
    routing: Task 8; twice since Task 11, the round's start with POKEY's
    probes failed taking its own way, cb_pk, the results page), and, in
    framemac.asm's OVERVOLT (over-voltage's fresh
    look with bank 1 bad: the specific-diagnoses plan's Task D1), the
    show bank (the frame kernel's row 19) and the
    console bank (its verdict line); none in the bad-PIA round's NOPIABK
    and SPKNPBK (static_nopia: no PIA access at all) and none at the
    hand-over (its gate went with Task 8),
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
    want_pf = {f'dead{b}' for b in (DEADBK, SHOWBK, syms.get('SPKBK'), syms.get('SPKBK2'),
                                    syms.get('CONBK'))} | set(prows)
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
                   f'{", ".join(sorted(want_pf))} (the round, spk_n, the routing, the '
                   f"speaker's, the PIA row, OVERVOLT's in the kernel and the console bank)")
    want_n = {f'dead{DEADBK}': 2, f'dead{SHOWBK}': 3, f"dead{syms.get('SPKBK')}": 2,
              f"dead{syms.get('SPKBK2')}": 3,
              f"dead{syms.get('CONBK')}": 3, **dict.fromkeys(prows, 1)}
    odd = {s: k for s, k in pfn.items() if k != want_n.get(s)}
    if odd:
        bad.append(f'P_PIAF {odd} times: twice in the first dead bank (the round, and '
                   f'after the rows), three '
                   f'times in SPKBK2 (s2_hd\'s stick 1: '
                   f'Task 14; s2_dr, the next round\'s door: Task 15; sw_w, the speaker\'s '
                   f'pass: Task PO), twice in SPKBK (sq_o, '
                   f"and spk_k's sticks: the flow-first plan's Task 13), three times in "
                   f"the show bank (the kernel's OVERVOLT, spk_n, tick's sticks: Task 13), "
                   f"three times in the "
                   f"console bank (the routing, the verdict's OVERVOLT, and the results "
                   f"page's way, cb_pk: the flow-first plan's Task 11), once in the PIA's, the OS's and SELF-TEST's rows and the RAM rows' test")
    print(f'every PIA write in the dead banks at a site the PIA write table lists '
          f'({", ".join(f"{k} {v}" for k, v in sorted(seen.items()))}); P_PIAF in '
          f'{len(pfb)} banks, its test values $00 and $04 alone and its put-back: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def static_nopia(table):
    """The bad-PIA round's banks (NOPIABK, SPKNPBK: main.asm with NOPIA, the
    flow-first plan's Task 8; call C3, ruling F5: which code runs is the
    PIA's state) read and write no PIA register at all: no instruction of
    theirs (their listings: every line with bytes whose source names its
    mnemonic) has an operand in $D300-$D3FF, so no store kept there, no flag,
    no sticks (port A), no probe (the console bank's found it bad: which code
    runs says so). And they are the show bank's and the speaker's code (SHOW,
    TICK and SKIND in NOPIABK; SPK_LOOP and SKIND in SPKNPBK), each with
    the hand-over (static_handover)."""
    syms = ridsyms()
    bad, n = [], 0
    for key, need in (('NOPIABK', ('SHOW', 'TICK', 'SKIND', 'SPK_N', 'SPDONE', 'HANDOVER')),
                      ('SPKNPBK', ('SPK_LOOP', 'SKIND', 'SPK_END', 'HANDOVER'))):
        bank = syms.get(key)
        if bank is None:
            bad.append(f'no {key} in build/ridbanks.asm')
            continue
        path = BUILD / f'dead{bank}.lst'
        lab = labels_of(path.with_suffix('.lab'))
        bad += [f'dead{bank} ({key}): no {k}' for k in need if k not in lab]
        for ln in lines_of(path):
            m = LSTLINE.match(ln.rstrip('\n'))
            if not m:
                continue
            b = bytes.fromhex(m[2].replace(' ', ''))
            mnem, mode = table[b[0]]
            words = [re.sub(r'\.[WB]$', '', w.upper()) for w in m[3].split(';')[0].split()[:2]]
            if mnem not in words or len(b) != SIZES[mode]:
                continue
            n += 1
            arg = int.from_bytes(b[1:], 'little')
            if mode in ('abs', 'abx', 'aby', 'ind') and 0xD300 <= arg < 0xD400:
                bad.append(f'dead{bank} ({key}) ${int(m[1], 16):04X} {mnem} ${arg:04X}: the PIA')
    print(f"the bad-PIA round's banks, NOPIABK and SPKNPBK: no PIA register read or written "
          f'({n} instructions): {"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


YNODE = ('SPK_N', 'SPK_C')          # a phrase's node in Y: show.asm's spk_n, spk_c


YASK = ('#OV_ASK', '#SN_OV', '#SN_GO',              # (show.asm: Task D1; spk_n's "go on" Y: Task 9;
        '#NPNODE', '#SN_OVNP', '#SN_KNP')           # NOPIABK's own nodes: its fix round 2)


def static_ybit6():
    """Y bit 6 in the show bank and SPKBK, and in the bad-PIA round's
    NOPIABK and SPKNPBK (Task 8): free since the flow-first plan's call C2
    for the inputs' fresh bit, which Task 13 made it (SELECT's and OPTION's;
    in spk_k with GTIA failing every input's): set, tested and cleared only
    in the inputs' code, tick to tk_t (the show banks) and spk_k to sq_ko
    (the speaker's), and outside it no instruction sets or tests it. From their listings (as lst_code
    reads them, with each line's bytes): no LDY # or CPY # of a value with
    bit 6 set, but an LDY # straight before a JMP to spk_n or spk_c (a
    phrase's node, YNODE: ST_PASS's $C2, not the round's state) and the
    show bank's LDY # and CPY # of OV_ASK and SN_OV by name (YASK: Task
    D1's question to the kernel's OVERVOLT before the tune, and the
    over-voltage line's next node): none is ever a frame's state; and after
    each TYA, up to the TAY, branch or jump that ends what A makes of Y,
    Y's bit 6 (where the LSRs and ASLs since have moved it) neither set nor
    flipped (ORA #, EOR #) nor kept for a test (AND #, CMP #, while no AND
    has masked it out). Before this the show bank told the tune from
    spdone's quiet wait (rsnd) by it: tk_c's AND #$40; rsnd is told by its
    position now (RS_Y, 31). (The standalone keeps its bytes, bit 6 set at
    the tune's start and read by nothing: md5 763fc278; not walked.)"""
    bad, n = [], 0
    goers = go_banks()
    if len(goers) < 4:
        bad.append('no SPKBK, NOPIABK or SPKNPBK in build/ridbanks.asm')
    for bank in goers:
        path = BUILD / f'dead{bank}.lst'
        lab = labels_of(path.with_suffix('.lab'))
        nodes = {lab[k] for k in YNODE if k in lab}
        lo, hi = (('TICK', 'TK_T') if 'TICK' in lab else ('SPK_K', 'SP_DL'))   # (spk_k to its end: sq_kb
        #   and sq_ko sit between the tone blocks since ruling T4-4's layout move)
        if lo not in lab or hi not in lab:
            bad.append(f'dead{bank}: no {lo} or no {hi} (the inputs\' code, Task 13)')
            continue
        inputs = range(lab[lo], lab[hi])           # (the fresh bit's own code: Task 13)
        code = []
        for ln in lines_of(path):
            m = LSTLINE.match(ln.rstrip('\n'))
            if not m:
                continue
            words = m[3].split(';')[0].split()
            if words and words[0].upper() not in MNEMS and len(words) > 1:
                words = words[1:]
            if words and words[0].upper() in MNEMS:
                code.append((int(m[1], 16), words[0].upper(),
                             bytes.fromhex(m[2].replace(' ', '')), ' '.join(words)))
        n += len(code)
        for i, (pc, mnem, b, src) in enumerate(code):
            if mnem in ('LDY', 'CPY') and b[0] in (0xA0, 0xC0) and b[1] & 0x40:
                nxt = code[i + 1] if i + 1 < len(code) else None
                if src.split()[-1] in YASK and b[1] == lab.get(src.split()[-1][1:]):
                    continue            # (OV_ASK, SN_OV, by name: not a round's state)
                if not (mnem == 'LDY' and nxt and nxt[2][0] == 0x4C
                        and nxt[2][1] | nxt[2][2] << 8 in nodes):
                    bad.append(f'dead{bank} ${pc:04X} {src}: Y bit 6')
            if mnem != 'TYA':
                continue
            at, live = 6, True          # Y bit 6's place in A, and whether A still has it
            for pc2, m2, b2, src2 in code[i + 1:]:
                if m2 in ('TAY', 'RTS', 'LDA', 'TXA', 'PLA') or m2 in JUMPOPS.values():
                    break                       # (A no longer Y's, or the test is made)
                if m2 in ('LSR', 'ASL') and len(b2) == 1:
                    at += -1 if m2 == 'LSR' else 1
                    live = live and 0 <= at <= 7
                    continue
                if len(b2) != 2 or b2[0] not in (0x29, 0x09, 0x49, 0xC9) or not 0 <= at <= 7:
                    continue
                hit = b2[1] >> at & 1
                if hit and (m2 in ('ORA', 'EOR') or live) and pc2 not in inputs:
                    bad.append(f'dead{bank} ${pc2:04X} {src2} (after TYA at ${pc:04X}): '
                               f'Y bit 6')
                if m2 == 'AND' and not hit:
                    live = False
    print(f'Y bit 6 in the show bank, SPKBK, NOPIABK and SPKNPBK the inputs\' fresh bit alone '
          f'(Task 13; C2 kept it free: no LDY or CPY # of it but a phrase\'s node, nothing '
          f'after a TYA sets or tests it outside tick and spk_k; {n} instructions): '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


INREGS = {0xD20F: 'K', 0xD209: 'K', 0xD01F: 'G', 0xD010: 'G', 0xD011: 'G', 0xD300: 'P'}   # SKSTAT, KBCODE, CONSOL, TRIG0-1, PORTA
INPASS = (('.PQ_OK', 'K'), ('.GT_OK', 'G'), ('.PF_OK2', 'P'))       # probe.asm's ok ways
INFAIL = (('.PQ_F', 'K'), ('.GT_F', 'G'), ('.PF_S', 'P'), ('.PF_B0', 'P'), ('.PF_B', 'P'))
INREAD = {'LDA', 'LDX', 'LDY', 'AND', 'ORA', 'EOR', 'CMP', 'CPX', 'CPY', 'BIT', 'ADC', 'SBC'}
# reads read as they are, each by its byte pattern from its first byte (the
# flow-first plan's Task 13): C7's look (a key without SHIFT, SKSTAT exactly
# $FB three reads running: its own probe, no bus gives it, F2: speak.asm's
# word player); LIVE's console digit (shown, never
# acted on: the live row shows what each input reads; its KBCODE the same);
# the key that stopped a word, read at the phrase's end (show.asm's spdone:
# KBCODE after C7's look took the key: only SPACE goes on, the three-ways
# plan's Task 4); the speaker's beeps' and quiet's looks (spkbank.asm's LOOK
# in SPKTONE and spk_sil: CONSOL, port A and SKSTAT, each ORed with its mask
# in bank 1's page, R_LC, R_LS, R_LK, only with Y bit 7 set, TYA, BPL before
# them, which spk_k sets only with bank 1 proved; the masks are spk_k's last
# look's, $FF for a group whose chip didn't answer there, and a look that
# finds a line down decides nothing: its way is to spk_nd or sq_qx, spk_k's
# look, every probe asked again, checked below; before the three-ways plan
# the looks read START and stick 1's fire behind Y bit 7 as GTIA's answer,
# the review's I3)
LOOKM = {0xD01F: 0x0831, 0xD300: 0x0832, 0xD20F: 0x0833}     # a look's register: its mask
C7LOOK = bytes.fromhex('AD0FD2CD0FD2D009CD0FD2D004C9FB')    # (the word player's: three reads alike, then $FB)
INEXEMPT = ((bytes.fromhex('AD0FD2C9FB'), 'C7: a key without SHIFT'),
            (bytes.fromhex('AD1FD0290709 10'.replace(' ', '')), "LIVE's console digit, shown"),
            (bytes.fromhex('AD09D28D'), "LIVE's key code, shown"),
            (bytes.fromhex('AD09D2293FC921'), "the key that stopped a word (C7's look took it)"),
            *((bytes([0xAD, r & 255, r >> 8, 0x0D, m & 255, m >> 8, 0xC9, 0xFF, 0xF0 if r == 0xD20F else 0xD0]),
               "a beep's look, behind its mask and Y bit 7") for r, m in LOOKM.items()),
            # (... and its key: KBCODE right after SKSTAT's look found one down, SPACE, T or F
            # alone cutting the beep: fix round 1, no unmapped input acts on a beep)
            (bytes.fromhex('AD09D2293FC921F0'), "a beep's look's key, behind SKSTAT's"),
            *((C7LOOK[n:], "C7: the word player's look") for n in (0, 3, 8)))     # (last: static_inputs
                                                                                # counts the others)


def static_inputs(table):
    """The flow-first plan's Task 13: no read of SKSTAT, KBCODE (the three-ways
    plan's Task 4: KFN's), CONSOL, TRIG0-1 or PORTA in a dead-test bank except after its probe on that path, at that
    frame or that look: every dead bank's code (dead_stems(): the standalone
    alone left out, its bytes kept, md5 763fc278; it never goes on), walked
    from its entries ($A000, $A003) along every path with what is known
    there: K, P_POKEYQ passed (the keyboard: call C5); G, P_GTIA passed
    (START, SELECT, OPTION, fire; P_GTIA's own reads aside); P, P_PIAF
    passed (the sticks; $D300 read as DDRA, the store, is no port A); and
    the V, C and Z flags where a set, a clear, a BIT of a known byte or a
    load of a value gives them, so that a branch on a carried answer (the
    kernel's row-21 P_GTIA in V for tick and rdisp; spk_k's keyboard in C)
    or an always-taken one keeps only its own paths. A probe's
    ok way adds its fact, its fail and sel ways take it away, and the
    kernel's frame (FRAME) and the speaker's look between beeps (SPK_K)
    forget them all (a new frame or a new look asks again). Each read needs
    its fact on every path that reaches it, but the reads INEXEMPT names
    (their byte patterns). And in SPKBK and SPKNPBK a beep's look's down
    way (the BNE after CONSOL's and port A's read, the BEQs after the key's:
    the three-ways plan's Task 4) goes to a JMP SPK_ND or to SQ_QY and nowhere else: spk_k's look, where every
    probe is asked again before anything acts (Task 13's review I3: the
    looks once went straight to handover, so a GTIA lost between two of
    spk_k's looks went on on the bus's START).
    (The turns' WAYS3 went with them; a row's reader: op-rowkey-*.)"""
    syms = ridsyms()
    bad, n, reads = [], 0, 0
    for stem in dead_stems():
        if stem == 'deadstd':
            continue
        path = BUILD / f'{stem}.lst'
        lab = labels_of(path.with_suffix('.lab'))
        names = {}
        for k, a in lab.items():
            names.setdefault(a, []).append(k)
        raw = (BUILD / f'{stem}.bin').read_bytes()
        code = {}
        for ln in lines_of(path):
            m = LSTLINE.match(ln.rstrip('\n'))
            if not m:
                continue
            b = bytes.fromhex(m[2].replace(' ', ''))
            mnem, mode = table[b[0]]
            words = [re.sub(r'\.[WB]$', '', w.upper()) for w in m[3].split(';')[0].split()[:3]]
            if mnem in words and len(b) == SIZES[mode]:
                arg = int.from_bytes(b[1:], 'little')
                if arg == 0xD300 and 'PORTA' not in words:
                    arg = -1                    # ($D300 as DDRA: the store, not port A)
                code[int(m[1], 16)] = (b, mnem, mode, arg)
        order = sorted(code)
        nxt = {a: b for a, b in zip(order, order[1:])}
        spk = 'SPK_K' in lab

        def facts_at(pc, st):
            for k in names.get(pc, ()):
                if k in ('FRAME', 'SPK_K'):
                    st = st - {'K', 'G', 'P'}
                st = st | {f for s, f in INPASS if k.endswith(s)}
                st = st - {f for s, f in INFAIL if k.endswith(s)}
            return st

        todo = [(pc, frozenset()) for pc in (0xA000, 0xA003) if pc in code]
        seen = set(todo)
        while todo:
            pc, st = todo.pop()
            st = facts_at(pc, st)
            b, mnem, mode, arg = code[pc]
            n += 1
            if mnem in INREAD and mode in ('abs', 'abx', 'aby') and arg in INREGS:
                reads += 1
                need = INREGS[arg]
                img = [raw[pc - 0xA000 - k:pc - 0xA000 - k + 15] for k in (0, 3)]   # (its own, or
                own = any(k.endswith(('.GT_1', '.GT_2')) for k in names.get(pc, ()))  # a pattern's
                if (need not in st and not own                                         # second read)
                        and not any(i.startswith(p) for p, _ in INEXEMPT for i in img)):
                    where = sorted(names.get(max((a for a in names if a <= pc), default=pc), []))
                    bad.append(f'{stem} ${pc:04X} {mnem} ${arg:04X} at {",".join(where[:2])}: '
                               f'read with no {need} on a path')
            o = pc - 0xA000
            # (a beep's look's down way, its BNE: to a JMP SPK_ND or to SQ_QX, never on by itself)
            # (the BNE after CONSOL's and port A's compare; the three BEQs after the key's)
            for at in ([9] if spk and any(raw[o:o + 9] == p and p[8] == 0xD0 for p, _ in INEXEMPT[4:7]) else
                       [8, 12, 16] if spk and raw[o:o + 8] == INEXEMPT[7][0] else []):
                to = pc + at + 1 + (raw[o + at] ^ 0x80) - 0x80
                if not (to == lab.get('SQ_QY') or raw[to - 0xA000] == 0x4C and
                        int.from_bytes(raw[to - 0xA000 + 1:to - 0xA000 + 3], 'little') == lab.get('SPK_ND')):
                    bad.append(f"{stem} ${pc:04X}: a beep's look's down way goes to ${to:04X}, "
                               f'not to spk_nd or sq_qy (spk_k\'s look)')
            if mnem == 'CLV':
                st = st - {'V1'} | {'V0'}
            elif mnem == 'BIT' and 0xA000 <= arg < 0xC000:
                st = st - {'V0', 'V1'} | {'V1' if raw[arg - 0xA000] & 0x40 else 'V0'}
            elif mnem in ('BIT', 'ADC', 'SBC', 'PLP', 'RTI'):
                st = st - {'V0', 'V1'}
            if mnem in ('LDA', 'LDX', 'LDY') and mode == 'imm':
                st = st - {'Z0', 'Z1'} | {'Z1' if arg == 0 else 'Z0'}
            elif (mnem not in ('STA', 'STX', 'STY', 'SEC', 'CLC', 'CLV', 'SEI', 'CLI', 'NOP')
                  and mnem not in JUMPOPS.values()):
                st = st - {'Z0', 'Z1'}
            if mnem == 'SEC':
                st = st - {'C0'} | {'C1'}
            elif mnem == 'CLC':
                st = st - {'C1'} | {'C0'}
            elif mnem in ('CMP', 'CPX', 'CPY', 'ADC', 'SBC', 'ASL', 'LSR', 'ROL', 'ROR', 'PLP', 'RTI'):
                st = st - {'C0', 'C1'}
            outs = []
            if mnem in JUMPOPS.values() and mnem != 'JMP':
                tgt = (pc + 2 + (b[1] ^ 0x80) - 0x80) & 0xFFFF
                flag = {'BVC': ('V', '0'), 'BVS': ('V', '1'), 'BCC': ('C', '0'),
                        'BCS': ('C', '1'), 'BNE': ('Z', '0'), 'BEQ': ('Z', '1')}.get(mnem)
                for to, taken in ((tgt, True), (nxt.get(pc), False)):
                    s = st
                    if flag:
                        f, v = flag
                        want = f + (v if taken else '1' if v == '0' else '0')
                        other = f + ('1' if want[1] == '0' else '0')
                        if other in s:
                            continue
                        s = s | {want}
                    outs.append((to, s))
            elif mnem == 'JMP' and mode == 'abs':
                outs.append((arg, st))
            elif mnem not in ('JMP', 'RTS', 'RTI', 'BRK'):
                outs.append((nxt.get(pc), st))
            for to, s in outs:
                if to in code and (to, s) not in seen:
                    seen.add((to, s))
                    todo.append((to, s))
    print(f'the dead banks read SKSTAT, KBCODE, CONSOL, TRIG0-1 and PORTA only after their probe on '
          f'every path, at that frame or look (Task 13; KBCODE with them: Task 4; C7\'s look and the key '
          f'it took, LIVE\'s digits and the beeps\' looks behind their masks and Y bit 7 as they are, a '
          f'look\'s down way only to spk_k\'s look, spk_nd or sq_qy: '
          f'{reads} reads, {n} steps): '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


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
    tools/mksignals.py's lists name, with the design's tries; every dead-test
    code within the tune's 31 positions (Y bits 1-5); and the guide's
    tables (docs/USER-GUIDE.md, between their markers) as the file makes
    them, letter for letter; and the parts' crumbs (the flow-first plan's
    Task 3): none a status colour (green, yellow, red, orange:
    mksignals.py's STATUS), no two parts' the same. The file as it is, no
    alternate taken (the guide and G2 are the release's)."""
    import mksignals
    try:
        sig = mksignals.read()
        lines, g2 = mksignals.g2(sig)
        (top, cid, params), pos = mksignals.positions(sig)
        doc = mksignals.guide(sig, GUIDE, False)
        crumbline, cr = mksignals.crumbrule(sig)
    except mksignals.Bad as e:
        print(f'the signals file: FAIL\n  {e}')
        return 1
    print(f'the signals file: G2 ({len(lines) - 1} lines: mksignals.py --g2): '
          f'{"PASS" if not g2 else "FAIL"}; every dead-test code within {mksignals.MAXPOS} '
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
    kind (its layout: mksignals.py's SUITE). The 8 Mbit's show bank, from
    its bytes: sk_frq, sk_ctl, sk_col, sk_lnl/h (units x 1042 - 1 at 64 kHz,
    x 256 - 1 at 15 kHz), sk_gpl/h (units x 256 - 1, none 0); its speaker's
    bank, SPKBK (spkbank.asm): sk_col, sp_gq (half units) and the speaker's
    SPKK lines (each kind's CPX, its periods, its jump to sq_t<AUDF>:
    SPK_U's count); as the JSON's elements in DEAD's layout; the 8K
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
    syms = ridsyms()
    spkbk, npbk, spnpbk = syms.get('SPKBK'), syms.get('NOPIABK'), syms.get('SPKNPBK')
    if None in (spkbk, npbk, spnpbk):
        bad.append("no SPKBK, NOPIABK or SPKNPBK in build/ridbanks.asm (the speaker's tables, "
                   "the bad-PIA round's: the flow-first plan's Task 8)")
    for stem, els, kind in ((f'dead{SHOWBK}', el, 'show'),
                            *([(f'dead{npbk}', el, 'show')] if npbk is not None else []),
                            *([(f'dead{spkbk}', el, 'spk')] if spkbk is not None else []),
                            *([(f'dead{spnpbk}', el, 'spk')] if spnpbk is not None else []),
                            ('deadstd', sj['standalone']['elements'], 'std')):
        std = kind == 'std'
        lab = labels_of(BUILD / f'{stem}.lab')
        code = (BUILD / f'{stem}.bin').read_bytes()
        at = lambda a, k: list(code[a - 0xA000:a - 0xA000 + k])
        de = mksignals.layout(mksignals.DEAD_STD if std else mksignals.DEAD, els)
        per = lambda e: 1042 if std else mksignals.PER_UNIT[e['clock']]
        ln = [els[x]['units'] * per(els[x]) - 1 for _, _, x, _ in de]
        gp = [els[x]['after_units'] * (1042 if std else 256) - 1 if els[x]['after_units'] else 0
              for _, _, x, _ in de]
        tabs = {'SK_FRQ': [els[x]['audf'] for _, _, x, _ in de],
                'SK_COL': [col(els[x]) for _, _, x, _ in de],
                'SK_LNL': [v & 0xFF for v in ln], 'SK_LNH': [v >> 8 for v in ln],
                'SK_GPL': [v & 0xFF for v in gp], 'SK_GPH': [v >> 8 for v in gp]}
        if std and any(els[x]['clock'] != 64 for _, _, x, _ in de):
            bad.append('the standalone\'s elements: not every one at 64 kHz')
        if kind == 'show':
            tabs['SK_CTL'] = [mksignals.AUDCTL[els[x]['clock']] for _, _, x, _ in de]
        if kind == 'spk':                   # (the speaker: the flash colours, its quiet)
            tabs = {'SK_COL': tabs['SK_COL'],
                    'SP_GQ': [2 * els[x]['after_units'] for _, _, x, _ in de]}
        for label, w in tabs.items():
            n += 1
            if label not in lab:
                bad.append(f'{stem}: no {label}')
            elif at(lab[label], len(w)) != w:
                bad.append(f'{stem}: {label} {at(lab[label], len(w))}, not {w}')
        if kind != 'spk':
            continue
        spk = {a: int(s[4:]) for s, a in lab.items() if re.fullmatch(r'SQ_T\d+', s)}
        a, got = None, []                   # SG_SPKK's expansion: CPX #k, BNE, LDX #p, JMP
        for line in lines_of(BUILD / f'{stem}.lst'):
            m = re.match(r'^\s*\d+ ([0-9A-F]{4})\s+SG_SPKK\s*$', line)
            if m:
                a = int(m[1], 16)
                break
        while a is not None:
            b = at(a, 9)
            if b[0] != 0xE0 or b[2:5] != [0xD0, 0x05, 0xA2] or b[6] != 0x4C:
                break
            got.append((b[1], b[5], spk.get(b[7] | b[8] << 8)))
            a += 9
        w = []
        for k, _, x, _ in de:
            e, f = els[x], els[x].get('spk_audf', 0) + 1
            if e['speaker'] is not None:
                p = (e['units'] * lab['SPK_U'] + 28 * f) // (56 * f)    # (spkbank.asm's SPKK)
                w.append((k, 0 if p >= 256 else p, e['spk_audf']))
        n += 1
        if got != w:
            bad.append(f'{stem}: the speaker\'s SPKK lines (kind, periods, sq_t AUDF) {got}, '
                       f'not {w}')
    print(f'the tone tables as signals.json has them, unit for unit (R75): {n} tables, the '
          f'suite\'s in {images} images, the show bank\'s, SPKBK\'s, the bad-PIA round\'s '
          f'NOPIABK\'s and SPKNPBK\'s, the standalone\'s: '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def static_os_part():
    """skr plays an OS chip's part (the signals' Task 15, signals.txt's row
    25), in the show bank and in the speaker's bank (SPKBK: skind.asm's
    copy), and in the bad-PIA round's NOPIABK and SPKNPBK (Task 8): on a 400/800 the first chip whose stage A name number (R_IDS) is
    OSREPL or more, a chip not known, as stage A's mb_lp takes it from
    ROM_REPL. OSREPL, in each bank's labels, is romtab.asm's ROM_REPL
    (src/common/romtab.asm, made by mkromid.py from roms.txt; neither bank
    assembles it), so a list that grows can't leave the part counting a
    known chip."""
    m = re.search(r'^ROM_REPL\s*=\s*(\d+)', (carttest.ROOT / 'src' / 'common' / 'romtab.asm')
                  .read_text(encoding='latin-1'), re.M)
    syms = ridsyms()
    more = [syms[k] for k in ('SPKBK', 'NOPIABK', 'SPKNPBK') if k in syms]
    bad = [] if len(more) == 3 else ['no SPKBK, NOPIABK or SPKNPBK in build/ridbanks.asm']
    for bank in [SHOWBK] + more:
        lab = labels_of(BUILD / f'dead{bank}.lab')
        if not (m and lab.get('OSREPL') == int(m[1])):
            bad.append(f"dead{bank}'s OSREPL {lab.get('OSREPL')}, romtab.asm's ROM_REPL "
                       f"{m[1] if m else 'not found'}")
    print(f"the OS part in the show bank, SPKBK, NOPIABK and SPKNPBK: OSREPL is romtab.asm's "
          f"ROM_REPL: "
          f'{"PASS" if not bad else "FAIL"}')
    for b in bad:
        print(' ', b)
    return len(bad)


R_ROMBAD0 = 0x0400 + 0x413       # stage A's R_ROMBAD with its page at $0400 (ISFAULT's look)
WD_AT0 = 0x0400 + 0x40C          # the counts' watchdog, bank 1's page (show.asm's WD_AT: Task 11)
R_UNST0 = 0x0400 + 0x42C         # stage A's R_UNST there (OVERVOLT's look, with R_ROMBAD's: Task D1)
R_STUCK0 = 0x0400 + 0x42D        # R_STUCK there (the inputs held at the round's start: Task 14)
R_PLAYS0 = 0x0400 + 0x42E        # R_PLAYS there (F6's count of the code's plays: Task 15)
R_STKM0 = 0x0400 + 0x430         # R_STKM there (the sticks' lines not read: the three-ways plan's Task 4)


SKR_READS = (0x0400 + 3, 0x0400 + 0x410, 0x0400 + 0x411)    # skr's: row 9's OS line, R_IDS
# the results page's marker, B+$3BF of each good page (framemac.asm's PG_MK:
# spkbank.asm's sq_scr reads it, each behind its bank's mask 0; the console
# bank writes the page: the flow-first plan's Task 11)
PGMK_READS = (0x0400 + 0x3BF, 0x4000 + 0x3BF, 0x8000 + 0x3BF)
PAGE_LO, PAGE_HI = 0x27F, 0x3BF   # the page's bytes from B (B+$27F: PGB's blanking loop's base, X 1-160)


def static_speaker(table):
    """The show bank's probes (show to sh_tune: probe.asm's P_POKEY0 and
    P_TIMER; since the flow-first plan's Task 13 the PIA-good show bank's
    are SPKBK2's, static_spkbk2: show to sh_tune is its crumb and the bank
    switch, NOPIABK's its own probes as before) and the speaker's bank, SPKBK (spkbank.asm, the flow-first
    plan's Task 1: call C2), run with no RAM: in SPKBK its copy of the
    tune's position logic (skind.asm: skind to spk_loop, with its sk_pa),
    its speaker loop (spk_loop to its gap table sp_gq, and spk_sil to its
    display list sp_dl): every instruction in order, no stack, no
    zero-page or indirect use, and no operand but the chips
    ($D000-$D7FF), the cartridge ($A000-$BFFF), LDA $0813 (ISFAULT's look
    at stage A's R_ROMBAD, only with the RAM passed), skr's LDA of row 9's
    OS line and R_IDS ($0403, $0810, $0811: a chip's code, only with the
    RAM passed), LDA $082C in the speaker loop and in sk_pa (OVERVOLT's
    look at stage A's R_UNST, only with the RAM passed: Task D1), the
    results page's marker in the speaker loop (LDA $07BF, $43BF, $83BF:
    sq_scr, each behind its bank's mask 0; the flow-first plan's Task 11),
    R_STUCK ($082D) in spk_k right behind a RAMOK's TSX, BNE (the inputs
    held at the round's start: Task 14), the three ways' RAM (the three-ways
    plan's Task 4: a beep's look's mask, ORA $0831-$0833 right after LDA of
    its register, CONSOL, port A or SKSTAT; INLINES's ORA $0830, R_STKM,
    after LDA port A and a BCS past it; spk_k's STA of the three masks and
    its LDA $0830 for one, static_show_stores: behind a RAMOK) and one STA
    $0813 (FX1, call P1). That store is the speaker loop's only write to
    stage A's results, and it is FX1's guard: R_ROMBAD's
    bit 3 set (LDA $0813, ORA #$08, STA $0813; SPKNPBK's ORA #$28: with it
    bit 5, the bad-PIA round's mark), reached only through a
    RAMOK's pass (its TSX, BNE: S, bank 1's mask, 0; the BNE and the jump
    after its JMP go round it), before the loop's first ISFAULT (its TSX,
    TXA, BNE, LDA DDRB: bank 1's mask, then bank 2's): so the
    speaker's screen is never a pass. And spk_note (to its gap, sq_gp) has
    no SPKK for the charge's kinds, T_J1 to T_J1+3 (no CPX # of them; call
    P2): such a kind would fall to spk_nd, so the speaker can't sound the
    charge. (SPKBK's hand-over: static_handover; its writes:
    static_show_stores.) The same for the bad-PIA round's NOPIABK (its
    probes) and SPKNPBK (the flow-first plan's Task 8), whose ISFAULT is a
    JMP (always a fault: framemac.asm's NOPIA form, nothing read), so its
    store comes before its first JMP to SQ_LF."""
    syms = ridsyms()
    pairs = [(SHOWBK, syms.get('SPKBK'), False), (syms.get('NOPIABK'), syms.get('SPKNPBK'), True)]
    if None in pairs[0] + pairs[1]:
        print("the show banks' probes and the speaker banks' speaker loops: FAIL")
        print('  no SPKBK, NOPIABK or SPKNPBK in build/ridbanks.asm')
        return 1
    total = 0
    for show, spk, nopia in pairs:
        bad, n, walks = [], 0, {}
        labs = {b: labels_of(BUILD / f'dead{b}.lab') for b in (show, spk)}
        for bank, lo, hi in ((show, 'SHOW', 'SH_TUNE'), (spk, 'SKIND', 'SPK_LOOP'),
                             (spk, 'SPK_LOOP', 'SP_GQ'), (spk, 'SPK_SIL', 'SP_DL')):
            lab, code = labs[bank], (BUILD / f'dead{bank}.bin').read_bytes()
            if lo not in lab or hi not in lab:
                bad.append(f'dead{bank}: no {lo} or no {hi}')
                continue
            pc, walks[lo] = lab[lo], []
            while pc < lab[hi]:
                op = code[pc - 0xA000]
                mnem, mode = table[op]
                size = SIZES[mode]
                arg = int.from_bytes(code[pc - 0xA000 + 1:pc - 0xA000 + size], 'little')
                walks[lo].append((pc, mnem, mode, arg, size))
                if (op in STACKOPS or mnem == '???'
                        or mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny', 'ind')
                        or mode in ('abs', 'abx', 'aby') and not (
                            0xD000 <= arg < 0xD800 or 0xA000 <= arg < 0xC000
                            or arg == R_ROMBAD0 and mnem in ('LDA', 'STA') and mode == 'abs'
                            or arg == R_UNST0 and mnem == 'LDA' and mode == 'abs'
                            and lo in ('SPK_LOOP', 'SKIND')
                            or arg in SKR_READS and mnem == 'LDA' and mode == 'abs'
                            and lo == 'SKIND'
                            or arg in PGMK_READS and mnem == 'LDA' and mode == 'abs'
                            and lo == 'SPK_LOOP'
                            or arg == R_STUCK0 and mnem == 'LDA' and mode == 'abs'
                            and lo == 'SPK_SIL' and len(walks[lo]) > 2
                            and [w[1] for w in walks[lo][-3:-1]] == ['TSX', 'BNE']
                            # the three ways (Task 4): a look's mask right after its register
                            or mnem == 'ORA' and mode == 'abs' and lo == 'SPK_SIL'
                            and len(walks[lo]) > 1 and walks[lo][-2][1] == 'LDA'
                            and LOOKM.get(walks[lo][-2][3]) == arg
                            # INLINES's held sticks (R_STKM: LDA PORTA, BCS past it with bank
                            # 1 not proved)
                            or arg == R_STKM0 and mnem == 'ORA' and mode == 'abs' and lo == 'SPK_SIL'
                            and [(w[1], w[3]) for w in walks[lo][-3:-2]] == [('LDA', 0xD300)]
                            and walks[lo][-2][1] == 'BCS'
                            # spk_k's masks for the looks: their stores (static_show_stores:
                            # behind a RAMOK) and R_STKM's copy among them
                            or arg in LOOKM.values() and mnem == 'STA' and mode == 'abs'
                            and lo == 'SPK_SIL'
                            or arg == R_STKM0 and mnem == 'LDA' and mode == 'abs'
                            and lab.get('SQ_KU', 0x10000) <= pc < lab.get('SQ_KM', 0))):
                    bad.append(f'dead{bank} ${pc:04X} {mnem} ${arg:04X} ({mode})')
                n += 1
                pc += size
        print(f"the {'bad-PIA round, NOPIABK' if nopia else 'show bank'}'s probes and "
              f"{'SPKNPBK' if nopia else 'SPKBK'}'s (bank {spk}) position logic and speaker loop: "
              f'{n} instructions, no RAM, stack or zero page: {"PASS" if not bad else "FAIL"}')
        for m in bad[:20]:
            print(' ', m)
        if 'SPK_LOOP' not in walks:
            total += len(bad) + 1
            continue
        total += (len(bad) + static_spk_guard(walks, labs[spk] if nopia else None)
                  + static_spk_charge(walks['SPK_LOOP'], labs[spk]))
    return total


def static_spk_guard(walks, nopia=None):
    """static_speaker's store rule (FX1, call P1): see its docstring.
    walks: each range's instructions, (pc, mnem, mode, arg, size); nopia:
    SPKNPBK's labels (its ISFAULT a JMP to SQ_LF), else None."""
    stores = [(lo, i) for lo, w in walks.items() for i, (_, mnem, _, arg, _) in enumerate(w)
              if mnem == 'STA' and arg == R_ROMBAD0]
    marks = []
    if nopia is not None:       # (NOPIABK's mark at its show, bit 5 behind a B1MASK: the
        #                         flow-first plan's Task 15; static_show_stores names it)
        marks = [s for s in stores if s[0] == 'SHOW']
        stores = [s for s in stores if s[0] != 'SHOW']
    bit = 0x28 if nopia is not None else 0x08   # (bit 3, with SPKNPBK's bit 5, the bad-PIA round's
    #   mark; SPKBK's bit 6, the round that read the last resort, went with the three-ways plan's
    #   Task 4: every round reads a stick's right)
    w = walks['SPK_LOOP']
    if nopia is not None:                               # ISFAULT: JMP SQ_LF (always a fault)
        isf = next((i for i in range(len(w)) if w[i][1] == 'JMP' and w[i][3] == nopia.get('SQ_LF')),
                   None)
    else:
        isf = next((i for i in range(len(w) - 3)        # ISFAULT: TSX, TXA, BNE, LDA DDRB
                    if (w[i][1], w[i + 1][1], w[i + 2][1]) == ('TSX', 'TXA', 'BNE')
                    and (w[i + 3][1], w[i + 3][3]) == ('LDA', 0xD301)), None)
    bad = []
    if len(marks) != (nopia is not None):
        bad.append(f"{len(marks)} STA ${R_ROMBAD0:04X} in NOPIABK's show, not its one mark")
    if len(stores) != 1 or stores[0][0] != 'SPK_LOOP':
        bad.append(f'{len(stores)} STA ${R_ROMBAD0:04X} in the probes and the speaker loop '
                   f'({", ".join(lo for lo, _ in stores) or "none"}), not one in spk_loop')
    elif isf is None or stores[0][1] > isf:
        bad.append(f'the STA ${R_ROMBAD0:04X} is not before spk_loop\'s first ISFAULT')
    else:
        i = stores[0][1]
        ram = [('TSX',), ('BNE',), ('JMP', 'abs'), ('JMP', 'abs'),
               ('LDA', 'abs', R_ROMBAD0), ('ORA', 'imm', bit)]
        seq = w[i - len(ram):i] if i >= len(ram) else []
        after = w[i][0] + w[i][4]                 # the store's next instruction
        same = len(seq) == len(ram) and all(
            (m, md, a)[:len(r)] == r for (_, m, md, a, _), r in zip(seq, ram))
        if not same:
            bad.append(f'${w[i][0]:04X} STA ${R_ROMBAD0:04X}: not RAMOK, a jump round, '
                       f'LDA ${R_ROMBAD0:04X}, ORA #${bit:02X} before it')
        else:
            jround = seq[3][0]                    # RAMOK's fail way: the jump round the store
            tgt = lambda k: seq[k][0] + 2 + (seq[k][3] - 256 if seq[k][3] > 127 else seq[k][3])
            if tgt(1) != jround or seq[2][3] != seq[4][0] or seq[3][3] != after:
                bad.append(f'${w[i][0]:04X} STA ${R_ROMBAD0:04X}: RAMOK\'s BNE not to '
                           f'${jround:04X}, its JMP not to the LDA, or the jump round not past '
                           f'the store')
    print(f'the speaker loop\'s one store below $A000: R_ROMBAD bit 3 (and its mark, ORA #${bit:02X}) '
          f'behind a RAMOK, before '
          f'its first ISFAULT (FX1): {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def static_spk_charge(walk, lab):
    """static_speaker's charge rule (call P2): see its docstring."""
    note = [(pc, a) for pc, m, md, a, _ in walk
            if lab['SPK_NOTE'] <= pc < lab['SQ_GP'] and m == 'CPX' and md == 'imm']
    kinds = {a for _, a in note}
    charge = range(lab['T_J1'], lab['T_J1'] + 4)
    bad = [f'${pc:04X} CPX #{a}: an SPKK for the charge\'s kind {a}' for pc, a in note
           if a in charge]
    if not {lab['T_DM1'], lab['T_RLONG'], lab['T_RSHORT']} <= kinds:
        bad.append(f'spk_note\'s CPX # kinds {sorted(kinds)}: not doom\'s and the ROM test\'s '
                   f'(the walk saw no SPKK)')
    print(f'the speaker\'s spk_note: no SPKK for the charge\'s kinds {charge.start}-'
          f'{charge.stop - 1} (P2): {"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def static_stagea_timer():
    """Stage A's POKEY check runs P_TIMER (FX1, ruling R41): in chips.asm
    the line after P_POKEY0 ch_po (blank lines and comments aside) is
    P_TIMER ch_p4, so a timer 4 that fails early is found (since Task D2 a
    part of its own, R_POKPARTS bit 4, and with it R_ROMBAD bit 3: ch_p4
    sets the one, ch_pb the other)."""
    lines = [ln.split(';')[0].split() for ln in
             (carttest.ROOT / 'src' / 'deadtest' / 'chips.asm').read_text(encoding='latin-1').splitlines()]
    lines = [ln for ln in lines if ln]
    i = next((k for k, ln in enumerate(lines) if ln == ['P_POKEY0', 'ch_po']), None)
    nxt = lines[i + 1] if i is not None and i + 1 < len(lines) else None
    if i is None:
        bad = ['chips.asm: no P_POKEY0 ch_po']
    elif nxt != ['P_TIMER', 'ch_p4']:
        bad = [f'chips.asm: after P_POKEY0 ch_po comes {" ".join(nxt) if nxt else "nothing"}']
    else:
        bad = []
    print(f'stage A\'s POKEY check: P_TIMER ch_p4 straight after P_POKEY0 ch_po (FX1): '
          f'{"PASS" if not bad else "FAIL"}')
    for m in bad:
        print(' ', m)
    return len(bad)


def static_pokparts():
    """POKEY's parts (the specific-diagnoses plan's Task D2), every one, on
    the built banks' own bytes and sim.py's chips (its Atari, POKEY's parts
    made dead by a model of this check's own: sim.py has no option for
    RANDOM alone or for timer 2):
    - stage A's check (stage A's first bank's RAM code at its address, ch_pok
      to ch_rows) and the POKEY row's (row.asm, rt_1 to RT_POKEY's end),
      for each of the 16 sets of dead parts (RANDOM reading $FF, timer 1,
      timer 2 and timer 4 never running out) and with POKEY out (a
      400/800's bus, the address's high byte; an XL's, $FF): stage A's
      R_POKPARTS is the parts' (bit 0 alone, not there, where P_POKEYOUT's
      rule calls it out: RANDOM, timer 2 and timer 4 all dead; or out), and
      the row's line (its result's, mkrows.py) is pokline() of the same;
    - stage A's detail row (ch_6 to ch_6x) for each R_POKPARTS byte, 0-31:
      row 15 (line 6, at $04F0) blank for 0, NOT THERE with bit 0, else the
      parts' line, and its fragment (R_FRAG+24: $42, $04F0);
    - spkf's st_pok (in SPKBK2 since the flow-first plan's Task 13: spkf.asm,
      a bank move out of the show bank): each byte's phrase (the show
      bank's nword, nwidx, spk_n's: each word by its bank and entry,
      build/ridbanks.asm) is "pokey", the parts' words and "bad" for
      build.py's POK_SPOKEN, "pokey bad" for any other."""
    import sim
    import build
    from py65.devices.mpu6502 import MPU

    class Hw(sim.Atari):
        dead = 0                         # 1 RANDOM, 2 timer 1, 4 timer 2, 8 timer 4

        def _timers_down(self):          # (IRQST bit 0 timer 1, 1 timer 2, 2 timer 4)
            return super()._timers_down() & ~(self.dead >> 1 & 7)

        def __getitem__(self, a):
            if a == RANDOM and self.dead & 1 and not self.nopokey:
                return 0xFF
            return super().__getitem__(a)

    def run(code, lab, at, stop, dead=0, out=None, pre=None):
        hw = Hw(0xC000, None, False, out == 'xl', False, [])
        hw.mpu = MPU(memory=hw)
        hw.skctl, hw.dead, hw.nopokey = 3, dead, out is not None
        hw.ram[0xA000:0xA000 + len(code)] = code
        if pre:
            pre(hw)
        hw.mpu.pc = lab[at]
        for _ in range(2_000_000):
            if hw.mpu.pc == lab[stop]:
                return hw
            hw.mpu.step()
        return None

    bad, n = [], 0
    sa = DEADBK + 2
    slab, scode = labels_of(BUILD / f'dead{sa}.lab'), (BUILD / f'dead{sa}.bin').read_bytes()
    syms = ridsyms()
    need = {f'dead{sa}': (slab, ('RA.CH_POK', 'RA.CH_ROWS', 'RA.CH_6', 'RA.CH_6X'))}
    pbank = syms['ROWB'] + 13
    plab = labels_of(BUILD / f'dead{pbank}.lab')
    need['the POKEY row'] = (plab, ('RT_1', 'ROWTEST0.RT_POKEY0.CP_X'))
    need['the show bank'] = (labels_of(BUILD / f'dead{SHOWBK}.lab'), ('NWORD', 'NWIDX'))
    need['SPKBK2'] = (labels_of(BUILD / f'dead{syms.get("SPKBK2")}.lab'), ('ST_POK',))
    miss = [f'{w}: no {k}' for w, (lab, ks) in need.items() for k in ks if k not in lab]
    if miss:
        print("POKEY's parts (Task D2): FAIL")
        for m in miss:
            print(' ', m)
        return len(miss)
    rb, tmpl, rend = slab['RA.RBEG'], slab['RA.TMPL'], slab['RA.REND']
    parts, row15, frag6 = rb - 0x500 + 0x428, rb - 0x500 + 240, rb - 0x500 + 0x3C0 + 24

    def ram_code(hw):                    # stage A's RAM code where it runs
        hw.ram[rb:rend] = scode[tmpl - 0xA000:tmpl - 0xA000 + rend - rb]
    pcode = (BUILD / f'dead{pbank}.bin').read_bytes()
    texts = {r: chipline('POKEY', text) for r, text, _ in mkrows.row('POKEY')['results'].values()}
    cases = [(d, None, 0 if pokey_out(d) else d) for d in range(16)] + \
        [(0, '800', 0), (0, 'xl', 0)]
    for dead, out, v in cases:
        name = f"{'out on ' + out if out else f'parts {dead}'}"
        want = (v << 1) if v or not (out or pokey_out(dead)) else 1
        hw = run(scode, slab, 'RA.CH_POK', 'RA.CH_ROWS', dead, out, ram_code)
        n += 1
        if hw is None:
            bad.append(f"stage A's check, {name}: never at ch_rows")
        elif hw.ram[parts] != want:
            bad.append(f"stage A's check, {name}: R_POKPARTS ${hw.ram[parts]:02X}, not ${want:02X}")
        hw = run(pcode, plab, 'RT_1', 'ROWTEST0.RT_POKEY0.CP_X', dead, out)
        n += 1
        line = texts.get(hw.mpu.y) if hw else None
        wline = chipline('POKEY', 'OK') if want == 0 else pokline(v)
        if line != wline:
            bad.append(f"the POKEY row, {name}: line {hw.mpu.y if hw else '-'} {line!r}, "
                       f"not {wline!r}")
    for p in range(32):
        def pre(hw, p=p):
            ram_code(hw)
            hw.ram[parts] = p
            hw.ram[row15:row15 + 40] = bytes([0x55]) * 40
        hw = run(scode, slab, 'RA.CH_6', 'RA.CH_6X', pre=pre)
        n += 1
        want = '' if not p else pokline(0) if p & 1 else pokline(p >> 1)
        got = None if hw is None else \
            ''.join(chr((c & 0x3F) + 0x20) for c in hw.ram[row15:row15 + 40]).rstrip()
        if got != want or hw.ram[frag6:frag6 + 3] != bytes([0x42, row15 & 0xFF, row15 >> 8]):
            bad.append(f"stage A's detail row, R_POKPARTS ${p:02X}: {got!r}, not {want!r} "
                       f"(or its fragment wrong)")
    shlab = labels_of(BUILD / f'dead{SHOWBK}.lab')
    shcode = (BUILD / f'dead{SHOWBK}.bin').read_bytes()
    s2lab = labels_of(BUILD / f'dead{syms["SPKBK2"]}.lab')
    s2code = (BUILD / f'dead{syms["SPKBK2"]}.bin').read_bytes()
    word = {(v, syms[f'RIDWI_{k[5:]}']): k[5:] for k, v in syms.items() if k.startswith('RIDW_')}
    rd = lambda label, i: shcode[shlab[label] - 0xA000 + i]
    for p in range(32):
        node, said_ = s2code[s2lab['ST_POK'] - 0xA000 + p], []
        while rd('NWORD', node) and len(said_) < 12:
            said_.append(word.get((rd('NWORD', node), rd('NWIDX', node)), '?'))
            node += 1
        v = p >> 1
        want = (['pokey'] + pokey_words(v) + ['bad'] if not p & 1 and v in build.POK_SPOKEN
                else ['pokey', 'bad'])
        n += 1
        if said_ != want:
            bad.append(f"SPKBK2's st_pok, R_POKPARTS ${p:02X}: {' '.join(said_)}, not "
                       f"{' '.join(want)}")
    print(f"POKEY's parts (Task D2): stage A's check and the POKEY row's for every set of "
          f"dead parts and POKEY out, stage A's detail row and spkf's phrase (SPKBK2) for "
          f"every R_POKPARTS: {n} looks: {'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def static_conbank(table):
    """The console bank (conbank.asm, CONBK; static_noram walks it as the
    machine with no RAM anywhere meets it: no RAM touched at all) as a
    machine with a good RAM page meets it: every instruction from its
    entry (cb_go) to its end (cb_end), in order: no stack, no zero-page or
    indirect use, no unknown opcode, and no operand but the chips
    ($D000-$D7FF), the cartridge ($A000-$BFFF) and, in RAM, only: a read
    of stage A's rows (LDA base,X with base in base to base + 240, for
    base $0400, $4000 or $8000: 280 bytes, rows 9-15: the detail row since
    Task D2), the row's length at base +
    $40F (STX and CPX), ISFAULT's LDA $0813 and OVERVOLT's LDA $0813 and
    $082C (R_ROMBAD and R_UNST, behind its B1MASK: Task D1). Every JMP stays in the
    code or is XBANK. And each row's send is counted on its own (ruling
    R1): the length's CPX is followed by BEQ, CPX #40 and BNE, so a length
    byte that reads back wrong ends the row at column 40. (The bad-PIA way,
    the flow-first plan's Task 8: CONRAMNP's seven rows from $0400 too, and
    its OVERVOLTNP's LDA $0813 and $082C.) And the results page (the
    flow-first plan's Task 11, call C16: PGB): its reads and writes only
    in B+$27F-$3BF of each good page (the blanking loop's STA base-1,X
    with X 1-160 and the copies' STA base,X and base,Y up to $3BF), and
    written in all three ($0400, $4000, $8000)."""
    bank = ridsyms()['CONBK']
    lab = {}
    for line in lines_of(BUILD / f'dead{bank}.lab'):
        q = line.split()
        if len(q) == 3:
            lab[q[2].upper()] = int(q[1], 16)
    code = (BUILD / f'dead{bank}.bin').read_bytes()
    bad, n, pc, rows, lens, bounds, pages = [], 0, lab['CB_GO'], 0, 0, 0, {}
    while pc < lab['CB_END']:
        op = code[pc - 0xA000]
        mnem, mode = table[op]
        size = SIZES[mode]
        arg = int.from_bytes(code[pc - 0xA000 + 1:pc - 0xA000 + size], 'little')
        base = arg & 0xC000 if arg >= 0x4000 else 0x0400
        row = mnem == 'LDA' and mode == 'abx' and base in (0x0400, 0x4000, 0x8000) \
            and arg - base in range(0, 280, 40)
        length = mnem in ('STX', 'CPX') and mode == 'abs' and arg in (0x080F, 0x440F, 0x840F)
        page = mnem in ('STA', 'STY', 'LDA') and mode in ('abs', 'abx', 'aby') \
            and base in (0x0400, 0x4000, 0x8000) and PAGE_LO <= arg - base <= PAGE_HI
        rows, lens = rows + row, lens + length
        pages[base] = pages.get(base, 0) + (page and mnem in ('STA', 'STY'))
        if length and mnem == 'CPX':       # BEQ +4, CPX #40, BNE
            nxt = code[pc - 0xA000 + size:pc - 0xA000 + size + 5]
            bounds += nxt[:4] == bytes([0xF0, 0x04, 0xE0, 40]) and nxt[4] == 0xD0
        if (op in STACKOPS or mnem in ('???', 'TXS')
                or mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny', 'ind')
                or mode in ('abs', 'abx', 'aby') and not (
                    0xD000 <= arg < 0xD800 or 0xA000 <= arg < 0xC000 or row or length or page
                    or arg in (R_ROMBAD0, R_UNST0) and mnem == 'LDA' and mode == 'abs')
                or mnem == 'JMP' and arg != XBANK and not lab['CB_GO'] <= arg < lab['CB_END']):
            bad.append(f'${pc:04X} {mnem} ${arg:04X} ({mode})')
        n += 1
        pc += size
    if (rows, lens) != (2 * 28, 2 * 28):      # (7 rows of 3 pages, and the bad-PIA way's
        bad.append(f'{rows} row reads and {lens} length uses, 56 and 56 wanted')  # 7 of $0400's:
    if bounds != 28:                          # a scan and a send each: Task 8's CONRAMNP)
        bad.append(f"{bounds} row sends with the hard bound (CPX #40) after the length's "
                   f'CPX, 28 wanted')
    if sorted(b for b, k in pages.items() if k) != [0x0400, 0x4000, 0x8000]:
        bad.append(f'the results page written in {sorted(hex(b) for b, k in pages.items() if k)}'
                   f', not in each good page ($0400, $4000, $8000)')
    print(f'the console bank ({bank}) with RAM: {n} instructions, no stack or zero page, '
          f"no RAM but stage A's rows, a length byte and the results page (B+$280-$3BF: "
          f"{sum(pages.values())} stores): {'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def static_spkbk2(table):
    """The speaker's second bank (spkbank2.asm, SPKBK2: the flow-first
    plan's Task 12): every instruction from its entry (S2_GO) to its end
    (S2_END), in order: no stack, no TXS, no zero-page or indirect use, no
    unknown opcode, and no operand but the chips ($D000-$D7FF), the
    cartridge ($A000-$BFFF) and OVERVOLT's LDA $0813 and $082C (stage A's
    R_ROMBAD and R_UNST, behind its B1MASK: bank 1 proved), and since the
    flow-first plan's Task 13 spkf's (spkf.asm, moved here from the show
    bank: ruling T11-5) LDA or LDX of stage A's page with the RAM fine:
    R_ROMBAD, R_UNST, R_IDS ($0810-$0812) and R_POKPARTS ($0828); and since
    Task 14 stage A's sample of the held inputs (s2_hd, entered with A
    SPK_HELD, which stage A's bank-1 build loads at its sa_ret: the same
    value, both labels read here) writing R_STUCK ($082D, its LDA and AND
    there too) and row 13 (STA $04A0,Y), and since the three-ways plan's
    Task 2b INSTAT in the same page (the input status handed to the suite:
    framemac.asm's label, hw.asm's INSTATO, $08CE: s2_hd's STY, STA, LDA
    and ORA, nowhere else); and since Task 15 the next round's
    door (s2_dr, entered with A SPK_DOOR from the first dead bank's phase,
    whose bytes are checked here: Y 0 and S 0, RAMOK's rule, else the round)
    reading R_STUCK and counting in R_PLAYS ($082E: s2_hd's STA, its second
    instruction, sets it 0 each round; INC and LDA from s2_d6, behind
    P_GTIA's fail way: the named write of F6's count, behind the door's
    RAMOK); and since the three-ways plan's Task 4 s2_hd's second look
    (ruling T2c-2: held is down at both, 1.1 s apart): R_PLAYS says which
    look (s2_hw to s2_h3: LDA, INC, and STA 0 again), the first look's
    findings wait in R_STUCK and in R_STKM's byte ($0830), which then gets
    the sticks' lines not read (STX), read again by the door (s2_dg) and by
    the look between a phrase's words on the speaker (sw_r to sw_on, with
    R_STUCK); every JMP stays in
    the code or is XBANK. And the out rule's answer SPKBK2 hands SPKBK in V (s2_spk,
    s2_nvo: Task 14's bank move, SPKBK's sq_np BVS): nothing in SPKBK from
    its round's start (SPK_LOOP) or SQ_P3 to SQ_NP changes V (no ADC, SBC,
    BIT, CLV, PLP, RTI), and SPKBK's phase entry (PHASE) neither."""
    bank = ridsyms().get('SPKBK2')
    if bank is None:
        print("the speaker's second bank: FAIL\n  no SPKBK2 in build/ridbanks.asm")
        return 1
    lab = labels_of(BUILD / f'dead{bank}.lab')
    code = (BUILD / f'dead{bank}.bin').read_bytes()
    bad, n, pc = [], 0, lab['S2_GO']
    while pc < lab['S2_END']:
        op = code[pc - 0xA000]
        mnem, mode = table[op]
        size = SIZES[mode]
        arg = int.from_bytes(code[pc - 0xA000 + 1:pc - 0xA000 + size], 'little')
        if (op in STACKOPS or mnem in ('???', 'TXS')
                or mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny', 'ind')
                or mode in ('abs', 'abx', 'aby') and not (
                    0xD000 <= arg < 0xD800 or 0xA000 <= arg < 0xC000
                    or arg in (R_ROMBAD0, R_UNST0, 0x0810, 0x0811, 0x0812, 0x0828)
                    and mnem in ('LDA', 'LDX') and mode == 'abs'
                    or arg == R_STUCK0 and mnem in ('LDA', 'AND', 'ORA', 'STA', 'STX', 'STY')
                    and mode == 'abs' and lab['S2_HD'] <= pc < lab['S2_DR']
                    or arg == lab['INSTAT'] == 0x08CE and mnem in ('STY', 'STA', 'LDA', 'ORA', 'AND')
                    and mode == 'abs' and lab['S2_HD'] <= pc < lab['S2_DR']
                    # (Task 4: R_STKM, the first look's status meanwhile; the door's and the
                    # between-words looks' reads of it)
                    or arg == R_STKM0 and mnem in ('STA', 'STX', 'ORA', 'AND')
                    and mode == 'abs' and lab['S2_HD'] <= pc < lab['S2_DR']
                    or arg == R_STKM0 and mnem in ('LDA', 'ORA') and mode == 'abs'
                    and (lab['S2_DG'] <= pc < lab['S2_DK'] or lab['SW_R'] <= pc < lab['SW_ON'])
                    or arg == R_STUCK0 and mnem == 'LDA' and mode == 'abs'
                    and lab['SW_R'] <= pc < lab['SW_ON']
                    # (ruling T4-5: s2_spk writes the results page's rows 22 and 23 in bank 1's
                    # page, behind its TSX and the page's marker: the marker, R_STKM and R_STUCK
                    # read, the rows ($0720,Y) and its two bytes past them, KR_G and KR_X)
                    or lab['S2_SPK'] <= pc < lab['S2_KX'] and (
                        arg in (0x07BF, R_STKM0, R_STUCK0) and mnem == 'LDA' and mode == 'abs'
                        or arg == 0x0720 and mnem == 'STA' and mode == 'aby'
                        or arg in (0x0770, 0x0771) and mode == 'abs'
                        and mnem in ('STY', 'STX', 'STA', 'LDA', 'LDX', 'AND', 'INC'))
                    or arg == 0x0400 + 160 and mnem == 'STA' and mode == 'aby'
                    and lab['S2_HD'] <= pc < lab['S2_DR']
                    or arg == R_STUCK0 and mnem == 'LDA' and mode == 'abs'
                    and lab['S2_DR'] <= pc < lab['S2_ON']
                    or arg == R_PLAYS0 and mode == 'abs' and (
                        mnem == 'STA' and pc == lab['S2_HD'] + 2
                        # (Task 4: which of s2_hd's two looks this is, 0 again after)
                        or mnem in ('LDA', 'INC', 'STA') and lab['S2_HW'] <= pc < lab['S2_H3']
                        or mnem in ('INC', 'LDA') and lab['S2_D6'] <= pc < lab['S2_ON']))
                or mnem == 'JMP' and arg != XBANK and not lab['S2_GO'] <= arg < lab['S2_END']):
            bad.append(f'${pc:04X} {mnem} ${arg:04X} ({mode})')
        n += 1
        pc += size
    held = labels_of(BUILD / f'dead{DEADBK + 2}.lab').get('SPK_HELD')
    if held is None or held != lab.get('SPK_HELD'):
        bad.append(f"SPK_HELD: stage A's bank-1 build's {held}, SPKBK2's {lab.get('SPK_HELD')}")
    # the next round's door (Task 15): the first dead bank's phase with Y 0
    # and S 0 (after Y 2, the last row's way back: row.asm; CPY #0, BNE,
    # TSX, BNE, STY DMACTL, LDA #SPK_DOOR, LDX
    # #SPKBK2, JMP XBANK, then JMP ROUND), its SPK_DOOR this bank's
    dl = labels_of(BUILD / f'dead{DEADBK}.lab')
    dc = (BUILD / f'dead{DEADBK}.bin').read_bytes()
    door = bytes([0xC0, 2, 0xD0, 3, 0x4C, dl['PH_2'] & 0xFF, dl['PH_2'] >> 8, 0xC0, 0,
                  0xD0, 13, 0xBA, 0xD0, 10, 0x8C, 0x00, 0xD4, 0xA9, lab.get('SPK_DOOR', 0),
                  0xA2, bank, 0x4C, XBANK & 0xFF, XBANK >> 8, 0x4C, dl['ROUND'] & 0xFF,
                  dl['ROUND'] >> 8])
    if dl.get('SPK_DOOR') != lab.get('SPK_DOOR'):
        bad.append(f"SPK_DOOR: the first dead bank's {dl.get('SPK_DOOR')}, SPKBK2's "
                   f"{lab.get('SPK_DOOR')}")
    if dc[dl['PHASE'] - 0xA000:dl['PHASE'] - 0xA000 + len(door)] != door:
        bad.append("the first dead bank's phase is not the door (Y 0 and S 0: SPKBK2 with "
                   "SPK_DOOR, the screen off; else round)")
    spk = ridsyms().get('SPKBK')
    sl = labels_of(BUILD / f'dead{spk}.lab')
    sc = (BUILD / f'dead{spk}.bin').read_bytes()
    for lo, hi in (('SPK_LOOP', 'SQ_NP'), ('SQ_P3', 'SQ_OR'), ('PHASE', 'HANDOVER')):
        pc, end = sl[lo], sl[hi]
        while pc < end:
            op = sc[pc - 0xA000]
            mnem, mode = table[op]
            if mnem in ('ADC', 'SBC', 'BIT', 'CLV', 'PLP', 'RTI'):
                bad.append(f'SPKBK ${pc:04X} {mnem}: V changed between {lo} and SQ_NP')
            pc += SIZES[mode]
    print(f"the speaker's second bank ({bank}): {n} instructions, no stack or zero page, no RAM "
          f"but OVERVOLT's and spkf's looks at stage A's page, s2_hd's R_STUCK, INSTAT and row 13 and "
          f"the door's R_PLAYS (behind the first dead bank's RAMOK); SPK_HELD stage A's, "
          f"SPK_DOOR the first dead bank's; SPKBK keeps V to sq_np: {'PASS' if not bad else 'FAIL'}")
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


def static_store():
    """sim.py's --storewatch and port A by its pins (the flow-first plan's
    Task 4: its model table). StoreWatch, fed bank switches as sim.py's loop
    feeds it: none before its bank is first left; leaving it, store set:
    with each register's whole value; leaving another with the store as it
    was, or with only PACTL's other bits changed (bit 1, a flag), nothing
    (the store kept as it was set); with DDRA changed, store: changed, the
    time, the bank left, old and new; then that taken (the same again:
    nothing); with PBCTL's bit 0 or S changed, a line each (the cartridge
    off: bank None); leaving its bank again, store set: again. Port A
    (PACTL bit 2 set) on a 400/800: DDRA $FF (outputs) and the output
    register $FF, nothing held: $FF; UP held: bit 0 reads 0 (the pin, not
    the register: the 6520's port A); DDRA $00, DOWN held: bit 1 reads 0;
    DDRA $FF, the output register $F0, nothing held: $F0."""
    import sim
    from py65.devices.mpu6502 import MPU
    bad = []
    w = sim.StoreWatch(5)
    good = (0x00, 0x00, 0x00, 0x38, 0x38)
    steps = [(4, good, None),
             (5, good, 'store set: ddra=$00 ddrb=$00 s=$00 pactl=$38 pbctl=$38'),
             (6, good, None),
             (6, (0x00, 0x00, 0x00, 0x3A, 0x38), None),
             (10, (0xAA, 0x00, 0x00, 0x38, 0x38),
              'store: changed at 1.50 s (bank 10): ddra=$00 ddrb=$00 s=$00 pactl=$38 pbctl=$38'
              ' -> ddra=$AA ddrb=$00 s=$00 pactl=$38 pbctl=$38'),
             (11, (0xAA, 0x00, 0x00, 0x38, 0x38), None),
             (12, (0xAA, 0x00, 0x00, 0x38, 0x39), 'store: changed at 1.50 s (bank 12): '
              'ddra=$AA ddrb=$00 s=$00 pactl=$38 pbctl=$38 -> '
              'ddra=$AA ddrb=$00 s=$00 pactl=$38 pbctl=$39'),
             (None, (0xAA, 0x00, 0x01, 0x38, 0x39), 'store: changed at 1.50 s (bank None): '
              'ddra=$AA ddrb=$00 s=$00 pactl=$38 pbctl=$39 -> '
              'ddra=$AA ddrb=$00 s=$01 pactl=$38 pbctl=$39'),
             (5, (0xFF, 0xFF, 0xFF, 0x39, 0x39),
              'store set: ddra=$FF ddrb=$FF s=$FF pactl=$39 pbctl=$39')]
    for bank, st, want in steps:
        got = w.left(bank, 1.5, st)
        if got != want:
            bad.append(f'StoreWatch(5) leaving bank {bank} with {sim.StoreWatch.text(st)}: '
                       f'{got!r}, not {want!r}')
    hw = sim.Atari(0xC000, None, False, False, False, [])
    hw.mpu = MPU(memory=hw)
    up, down = 1, 2
    for ddra, ora, held, want in ((0xFF, 0xFF, 0, 0xFF), (0xFF, 0xFF, up, 0xFE),
                                  (0x00, 0xFF, down, 0xFD), (0xFF, 0xF0, 0, 0xF0)):
        hw.presses = [(0, 10 ** 9, 'JOY', held)] if held else []
        for a, v in ((0xD302, 0x38), (0xD300, ddra), (0xD302, 0x3C), (0xD300, ora)):
            hw[a] = v
        if hw[0xD300] != want:
            bad.append(f'PORTA with DDRA ${ddra:02X}, the output register ${ora:02X}, '
                       f'stick bits ${held:02X} held: ${hw[0xD300]:02X}, not ${want:02X}')
    print(f'sim.py --storewatch (store set: leaving its bank, store: changed leaving '
          f'another, bit 0 of the control registers only) and port A by its pins: '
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
SHOWBK = DEADBK + 1               # the show bank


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


def static_noram(table):
    """The console bank, the word banks (RIDWB on, RIDWN of them) and the show
    bank's and NOPIABK's spk_n run with no RAM at all: from their entries
    ($A000 cold, $A003 phase; spk_n's up to sh_ovn, the tune's start
    after the over-voltage line, the frames (static_inputs), and the hand-over, whose RAM
    static_handover has) every instruction reachable (branches and jumps followed, a path
    ending at a jump to XBANK or to itself, or at a stop) uses no stack (nor
    TXS: S holds bank 1's result), no zero-page or indirect addressing, no
    unknown opcode, no RAM operand (below $A000), and writes nothing to the
    cartridge nor where RAM may be ($C000-$CFFF, $D800-$FFFF). Its jumps stay
    in the bank's code: to the font in a show bank, to $BEFF in the console
    bank, in a word bank to its samples (WDATA). No RAM: DDRA, DDRB and S are
    nonzero, so a BNE or BEQ right after LDA DDRA, LDA DDRB, TSX or TXA after
    it goes one way (the rows' own code: op-row-regs)."""
    syms = ridsyms()
    walks = []
    for bank in (SHOWBK, syms['NOPIABK']):
        lab = labels_of(BUILD / f'dead{bank}.lab')
        walks.append((bank, [lab['SPK_N']], 0xBC00, {lab[k] for k in ('SH_OVN', 'HANDOVER', 'FRAME')}))
    walks.append((syms['CONBK'], [0xA000, 0xA003], 0xBF00, set()))
    walks += [(bank, [0xA000, 0xA003], labels_of(BUILD / f'dead{bank}.lab')['WDATA'], set())
              for bank in range(syms['RIDWB'], syms['RIDWB'] + syms['RIDWN'])]
    n, bad = 0, []
    for bank, entries, top, stops in walks:
        code = (BUILD / f'dead{bank}.bin').read_bytes()
        # a path's state: 'nz' (Z from DDRA, DDRB or S: nonzero), 'x' (X =
        # S, from TSX) or None
        todo, seen = [(e, None) for e in entries], set()
        while todo:
            pc, st = todo.pop()
            if (pc, st) in seen:
                continue
            seen.add((pc, st))
            if pc in stops:
                continue
            if not 0xA000 <= pc < top:
                bad.append(f'bank {bank} ${pc:04X}: outside the code')
                continue
            op = code[pc - 0xA000]
            mnem, mode = table[op]
            size = SIZES[mode]
            arg = int.from_bytes(code[pc - 0xA000 + 1:pc - 0xA000 + size], 'little')
            hi = arg + (0xFF if mode in ('abx', 'aby') else 0)     # (indexed: any X, Y)
            store = mnem in STORES and mode in ('abs', 'abx', 'aby')
            n += 1
            why = (STACKOPS.get(op) or ('an unknown opcode' if mnem == '???' else None)
                   or ('TXS' if mnem == 'TXS' else None)
                   or (f'{mode} addressing' if mode in ('zpg', 'zpx', 'zpy', 'inx', 'iny', 'ind')
                       else None)
                   or ('a RAM operand' if mode in ('abs', 'abx', 'aby') and arg < 0xA000
                       else None)
                   or ('a write to the cartridge' if store and arg < 0xC000 and hi >= 0xA000
                       else None)
                   or ('a write where RAM may be ($C000-$CFFF, $D800-$FFFF)'
                       if store and (arg <= 0xCFFF and hi >= 0xC000 or hi >= 0xD800) else None))
            if why:
                bad.append(f'bank {bank} ${pc:04X} {mnem} ${arg:04X}: {why}')
                continue
            nst = ('nz' if (mnem == 'LDA' and mode == 'abs' and arg in (0xD300, 0xD301)
                            or mnem == 'TXA' and st == 'x')
                   else 'x' if mnem == 'TSX' else None)
            if mnem == 'JMP':
                if arg not in (XBANK, pc):
                    todo.append((arg, None))
            elif mode == 'rel':
                to = (pc + 2 + (arg ^ 0x80) - 0x80) & 0xFFFF
                if st in ('nz', 'x') and mnem in ('BNE', 'BEQ'):
                    todo.append((to if mnem == 'BNE' else pc + 2, None))   # (nonzero)
                else:
                    todo += [(pc + 2, None), (to, None)]
            else:
                todo.append((pc + size, nst))
    print(f"the console bank, the word banks {syms['RIDWB']}-{syms['RIDWB'] + syms['RIDWN'] - 1} and "
          f"the show banks' spk_n with no RAM: {n} instructions, no RAM, stack or zero page: "
          f"{'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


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
    mkdtext.py reads them); and SPKBK2's rows 22 and 23 put together from
    krp's pieces with every group read (s2_spk: each piece's last / under
    its function's =GO ON, =TONES, =FLASH). The rows over 40, counted."""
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
    kp = {}
    for ln in (src / 'deadtest' / 'spkbank2.asm').read_text(encoding='latin-1').splitlines():
        m = re.match(r"^kp_(\w\d)\s+dta\s+(.*?),0\s*(;.*)?$", ln)
        if m:
            kp[m[1]] = ''.join(x[2:-1] if x[:2] == "c'" else '^' for x in
                               (y.strip() for y in HINTSTR.findall(m[2])))
    for k in ('1', '23'):
        row = ''.join((kp[f'k{i}'] + kp[f'c{i}'] + kp[f's{i}'])[:-1] + kp[f'e{i}'] for i in k)
        rows.append((len(row.rstrip()), f'deadtest/spkbank2.asm krp (row {21 + len(k)})', row))
    bad = [r for r in rows if r[0] > 40]
    top = max(rows)
    print(f'the hint rows: {len(rows)} rows that name a way (the suite\'s, the dead test\'s '
          f'text.txt and SPKBK2\'s pieces), each within 40 columns with its PRINT column (the '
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
