#!/usr/bin/env python3
"""The dead test in the simulator (tools/sim.py), as carttest.py checks the
rest of the cartridge.

  python tools/deadtest.py            every check
  python tools/deadtest.py b-good     only these
  python tools/deadtest.py --static   stage B's code: no stack, zero page
                                      or indirect use, no OS ROM reads; the
                                      8 Mbit's ROM phase (its banks, the
                                      word banks, the show bank's rid_go
                                      and spk_n's way to the speech bank):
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
                                      OVERRUN, BADCLOCK, COMMAND LOW); the
                                      checks' bank rule (kernelshow(),
                                      noplain(): never a pass on an empty
                                      cartridge log); and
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
  python tools/deadtest.py --all-roms [all-<CRC32> ...]
                                      the 8 Mbit's ROM phase over every 10K
                                      and 16K OS ROM in _sysroms, listed
                                      in roms.txt or not (all_roms: needs
                                      the dumps; long, so not in the
                                      default run)
  python tools/deadtest.py --jobs N   N checks at once (the default run, the
                                      named checks, --all-roms; suitepool.py;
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
FINAL_RE = '##results#'         # (the results page's title bar: the final result's)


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
DB = str(DEADBK)                 # (sim.py --storewatch DB: the RAM test's bank sets the store)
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


def said(text, words, t1=45, strict=False):
    """('fn', ...): the 8 Mbit's ROM phase speaks line text with these words
    (src/deadtest/words/ names), in order: once text is on screen (first by
    t1 s), the words started next, up to where the speech bank goes on to
    anything but a word bank (the phrase over). A word is started by a
    switch to its bank with A its entry there (the simulator's cartridge A:
    line; the build's RIDW_<name> and RIDWI_<name>, build/ridbanks.asm;
    RIDSP the speech bank), or to the next round (DEADBK); a word bank's other entries are a word going on from
    the bank before, not counted. strict: the first word before the next
    round too (DEADBK entered between the text and it: nothing said, not
    the next round's phrase)."""
    return ('fn', t1, functools.partial(_said, text, list(words), t1, strict))


def _said(text, words, t1, strict, screens, events, out):
    syms = ridsyms()
    word = {(v, syms[f'RIDWI_{k[5:]}']): k[5:] for k, v in syms.items() if k.startswith('RIDW_')}
    wbanks = range(syms['RIDWB'], syms['RIDWB'] + syms['RIDWN'])
    at = min((t for t, sc in screens.items() if t <= t1 and text in sc), default=None)
    if at is None:
        return [f'by {t1} s: never {text!r}, so not heard']
    m = re.search(r'^cartridge A: (.*)$', out, re.M)
    after = [(int(b), int(a)) for t, b, a in
             re.findall(r'([\d.]+) s bank (\d+) A=(\d+)', m.group(1) if m else '')
             if float(t) >= at]
    got, i = [], next((k for k, e in enumerate(after) if e in word), len(after))
    if strict and any(b == DEADBK for b, _ in after[:i]):
        i = len(after)
    for k in range(i, len(after)):
        if after[k] in word:
            got.append(word[after[k]])
        elif after[k][0] == syms['RIDSP'] and (k + 1 == len(after)
                                               or after[k + 1][0] not in wbanks):
            break
        elif after[k][0] == DEADBK:     # (the next round)
            break
    if got != words:
        return [f'{text!r} spoken: {" ".join(got) or "nothing"}, not {" ".join(words)}']
    return []


def spoken(words, t1, t0=0):
    """('fn', ...): these words started one after another from t0 to t1 s
    (the simulator's cartridge A: line, read as said() reads it), whatever
    the screen showed: a phrase heard even where the screen is
    scrambled."""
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


def firstword_at(name, t, t0):
    """('fn', ...): the first word from t0 s on is name, started at t s
    (the cartridge A: line's hundredth, within 0.02 s)."""
    return ('fn', t + 1, functools.partial(_firstword_at, name, t, t0))


def _firstword_at(name, t, t0, screens, events, out):
    got = [(a, w) for a, w in wordlog(out) if a >= t0]
    return [] if got and got[0][1] == name and abs(got[0][0] - t) <= 0.02 else [
        f'from {t0} s: the first word {got[0] if got else "none"}, not {name} at {t} s']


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


def turnwords(n, t1, spoken=True):
    """('fn', ...): the round's first n turns (turns(): its seven ROM and
    chip turns on a 400/800, eight on an XL/XE) start and end by t1 s, and
    a word starts in each (wordlog(): its line spoken; with POKEY out on
    the speaker alone); with spoken False none starts in any (no voice:
    the turns come all the same). A probe that fails some lines fails it
    (the review of Task 12, I1: wd-nopokey asks for the PIA's line only)."""
    return ('fn', t1, functools.partial(_turnwords, n, t1, spoken))


def _turnwords(n, t1, spoken, screens, events, out):
    tu = [(x, a, b) for x, a, b in turns(out) if b is not None and b <= t1][:n]
    if len(tu) < n:
        return [f'by {t1} s: {len(tu)} turns over, not {n}: {[x for x, _, _ in tu]}']
    words = wordlog(out)
    miss = [f'{x} ({a}-{b} s): {"no word" if spoken else "spoken: " + w[0][1]}'
            for x, a, b in tu
            for w in [[(t, v) for t, v in words if a is not None and a <= t < b]]
            if bool(w) != spoken]
    return miss[:4]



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


def nolevel(t0, t1):
    """('fn', ...): from t0 to t1 s AUDC1 is never written a volume-only
    level above EDGE: no word is heard (one that a key held stops at its
    first samples stays at 0)."""
    return ('fn', t1, functools.partial(_nolevel, t0, t1))


def _nolevel(t0, t1, screens, events, out):
    hit = [(ln, v) for ln, r, v in events
           if r == AUDC1 and v & 0xF0 == 0x10 and v & 15 > EDGE
           and t0 * carttest.LINES_PER_S <= ln < t1 * carttest.LINES_PER_S]
    return [f'{t0}-{t1} s: AUDC1 = ${hit[0][1]:02X} at {hit[0][0] / carttest.LINES_PER_S:.2f} s '
            f'({len(hit)} volume-only writes above level {EDGE})'] if hit else []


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
    banks, the dead test's program banks, the chips' bank, test 2's and the
    dead test's speaker bank, SPKBK),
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
    need = 20                  # (Task 9b: 50 banks, 11.5 s: 23 looks; 30 for 91 banks)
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


# no OS line says PASS (a machine taken for the other kind must not): in row
# 9, the turn's line. (Not anywhere on the screen: the frame in which a
# turn's kernel show starts is drawn by the simulator as the bank's text
# table, every line of the turn among its rows, PASS lines too. A look
# falls on that frame now and then: three checks' did on Task D1's build,
# whose rounds run a frame later, 28.50 s for 28.48 s; the same frame is on
# v0.16.6's build.)
NOPASS = never(r'^ 9\|OS \$.... .*PASS')


# the rid-held-* checks' wants (their comment, in CHECKS; since the signals'
# Task 13 the key and the first round 1.6 s later, the second round 3.2 s)
HELD = [(12.0, 13.6, line('OS $D800', 'REV A/B, ANY', 'PASS')),   # (Task 9b, measured: OD8
        (26.0, 27.1, chipline('ANTIC', 'OK')),                     # 11.0-15.0 s, ANTIC 25.5,
        (30.6, 32.0, chipline('GTIA', 'OK')),                      # GTIA 30.5, POKEY 35.0, the
        (35.2, 36.6, chipline('POKEY', 'OK')),                     # PIA 39.5, round 2 43.82 s,
        (39.7, 41.1, chipline('PIA', 'OK')),                       # its OD8 53.5-57.5 s)
        (53.6, 55.2, line('OS $D800', 'REV A/B, ANY', 'PASS')),   # (49.6-51.2 before the
        nolevel(10.7, 51.7)]          # flow-first plan's Task 14: the second round's start meets the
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


def console_matches(t1, least=1):
    """('fn', ...): every ROM line and chip line of the ROM phase on a
    screen up to t1 s (row 9: an 'OS $' line or a chip's, as mkromid.py's
    line and chipline make them) is in the simulator's output as 'serial:
    <the same text>', a whole line, and at least least of them were seen;
    and no serial: flag is there (NOFLAGS's)."""
    return ('fn', t1, functools.partial(_console_matches, t1, least))


def _console_matches(t1, least, screens, events, out):
    sent = set(re.findall(r'^serial: (.*)$', out, re.M))
    seen = []
    for t, sc in sorted(screens.items()):
        m = re.search(r'^ 9\|(.*)$', sc, re.M)
        text = m.group(1).rstrip() if m else ''
        if t <= t1 and text not in seen and re.match(r'OS \$|ANTIC |GTIA |POKEY |PIA ', text):
            seen.append(text)
    miss = [f'on the screen by {t1} s, not on the console: {text!r}'
            for text in seen if text not in sent]
    if len(seen) < least:
        miss.append(f'by {t1} s: {len(seen)} ROM and chip lines on the screen, '
                    f'{least} wanted')
    miss += [f'on the console: {flag!r}' for flag in
             re.findall(r'^serial: (?:OVERRUN|BADCLOCK|COMMAND LOW).*$|^serial \(cut\).*$',
                        out, re.M)]
    return miss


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


def in_dead(t1):
    """('fn', ...): up to t1 s the cartridge never leaves the dead test's
    banks (sim.py's cartridge: line: every bank entered DEADBK or above,
    never off) and never hands over (no hand-over at line): Task 9's fix
    round 3, re-review 2's N1, where NOPIABK took the show bank's SN_OV
    for a node of its table, read past it and jumped into the suite's
    bank 2, the cartridge then off, the machine dark."""
    return ('fn', t1, functools.partial(_in_dead, t1))


def _in_dead(t1, screens, events, out):
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    log = re.findall(r'([\d.]+) s (bank (\d+)|off)', m.group(1) if m else '')
    bad = [f'{t} s {what}' for t, what, b in log if float(t) <= t1 and (not b or int(b) < DEADBK)]
    h = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    if h and float(h[1]) <= t1:
        bad.append(f'hand-over at {h[1]} s')
    return [f'by {t1} s: out of the dead test: ' + ', '.join(bad[:4])] if bad else []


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


# A ROM-phase line on a screen (sim.py's rows, ' 9|...'): an OS region's
# (romtext.txt's R<T> lines: OS $C000 ...) or a chip's (chipline(): the
# name, then blanks to column 11); not the speaker's SPKLINE (POKEY BAD:
# ...), nor stage A's chips row (ANTIC OK  GTIA OK ...)
LINEROW = re.compile(r'^ ?\d+\|((?:OS \$[0-9A-F]{4} |(?:ANTIC|GTIA|POKEY|PIA) {2,}).*)$', re.M)
# The kernel show (the frame kernel: a display list pointed row by row, so
# sim.py numbers its 24 rows) has a turn's line in row 9; the plain show's
# display list (romid/plain.asm: the title, blank lines, the line) has it as
# its second text line, row 1. Since the flow-first plan's Task 9 (call C9)
# a turn's kernel screen has no RAM row: its row 2 (ZERO PAGE) told it
# before.
KERNELROW = re.compile(r'^ 9\|(?:OS \$[0-9A-F]{4} |(?:ANTIC|GTIA|POKEY|PIA) {2,})', re.M)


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
    switched in, A the byte written: XBANK's A, which picks a read bank's
    unit, RIDU_<unit>: the ROM-loop task's packing, tools/mkrread.py)."""
    m = re.search(r'^cartridge A: (.*)$', out, re.M)
    return [(float(t), int(b), int(a)) for t, b, a in
            re.findall(r'([\d.]+) s bank (\d+) A=(\d+)', m.group(1) if m else '')]


def plainbanks():
    """The plain show's banks (build.py's RIDPB_<n>, build/ridbanks.asm:
    the flow-first plan's Task 10); none on a build before it."""
    return {v for k, v in ridsyms().items() if k.startswith('RIDPB_')}


def plainshow(t0, t1):
    """('fn', ...): the plain show (the flow-first plan's Task 10: the
    title and the line from a display list in ROM, ANTIC alone): no two
    screens running (0.5 s apart) from t0 to t1 s that show an OS or chip
    line (LINEROW) have it in row 9 (the kernel show's), and one at least
    shows a line. (Two looks, as outcycle()'s row-9 rule: one look can fall
    in a turn's first frame, where sim.py walks the bank's bytes from the
    pointer as it is then and can print a line at row 9: the flow-first
    plan's Task 12 moved the turns, and the bench met it at XL3's ANTIC
    turn, 35.0 s in pl-pokeyat-xl, 35.5 s in pk-noram-xl, the screen
    garbage around it; the kernel show has it in every frame.)"""
    return ('fn', t1, functools.partial(_show, False, t0, t1, 1))


def kernelshow(t0, t1, least=1):
    """('fn', ...): the kernel show: every screen from t0 to t1 s that
    shows an OS or chip line has it in row 9 (KERNELROW: the frame kernel's
    rows; the ZERO PAGE row above it before the flow-first plan's Task 9,
    call C9), least of them at least (1: never a pass on a run that shows
    no line), and the cartridge enters no plain bank (plainbanks(): sim.py's
    cartridge: line) in that time, a bank at least entered (_bankrule:
    never a pass on an empty log). (With --turbo or --realline the
    simulator's picture of the kernel's screen isn't its rows: least 0
    there, no screen judged, the bank rule carries it, and the check's own
    line on the console says the turns ran. Under --turbo the picture is
    the bank's bytes read as a display list, a line in it at no fixed row;
    before Task 9 it held the RAM rows' fragments beside the line, which
    the old rule took for the kernel's.) A line out of row 9 counts at two
    looks running, as plainshow()'s and outcycle()'s: one look can fall in
    a turn's first frame, where sim.py walks the bank's bytes from the
    pointer as it is then (the flow-first plan's Task 14, fix round 1:
    rdisp's no-RAM way two cycles a frame shorter put pl-good-xl's 127.0 s
    look on XD8's first frame, the bank's text table on the screen, the
    next frames the kernel's); the plain show in a turn's place holds for
    its whole line, every look."""
    return ('fn', t1, functools.partial(_show, True, t0, t1, least))


def _show(kernel, t0, t1, least, screens, events, out):
    looks = [(t, sc) for t, sc in sorted(screens.items()) if t0 <= t <= t1 and LINEROW.search(sc)]
    wrong = [(t, LINEROW.search(sc)[1]) for t, sc in looks
             if bool(KERNELROW.search(sc)) != kernel and (least or not kernel)]
    # (two looks running: one can fall in a turn's first frame, the docstrings)
    wrong = [(b, x) for (a, _), (b, x) in zip(wrong, wrong[1:]) if b - a <= 0.5]
    miss = [f'{t} s: {text!r} {"not" if kernel else ""} in row 9: not the '
            f'{"kernel" if kernel else "plain"} show' for t, text in wrong[:3]]
    if kernel:
        miss += _bankrule(t0, t1, out)
        if len(looks) < least:
            miss.append(f'{t0}-{t1} s: {len(looks)} screens show an OS or chip line, '
                        f'{least} wanted')
    elif not looks:
        miss.append(f'{t0}-{t1} s: no screen shows an OS or chip line')
    return miss


def noplain(t0, t1):
    """('fn', ...): the cartridge enters no plain bank (plainbanks():
    sim.py's cartridge: line) from t0 to t1 s, a bank at least entered:
    kernelshow()'s bank rule (_bankrule) alone, for the runs where the
    simulator's picture of the kernel's screen says nothing (--realline
    with --turbo: the frame kernel's line syncs land otherwise there, and
    the picture, read row by row from the pointer writes, has the line
    with or without the RAM rows)."""
    return ('fn', t1, functools.partial(_noplain, t0, t1))


def _noplain(t0, t1, screens, events, out):
    return _bankrule(t0, t1, out)


def _bankrule(t0, t1, out):
    """kernelshow()'s and noplain()'s bank rule: no plain bank entered
    from t0 to t1 s. Never a pass on nothing: the build has plain banks
    (plainbanks()) and sim.py's cartridge: line a bank entered in that
    time (an empty or cut log, or a build before the plain show, passed
    it: the round 2 re-review of the plain show, M4; static_bankrule)."""
    pb = plainbanks()
    if not pb:
        return ['no plain banks (RIDPB_<n>, build/ridbanks.asm): the bank rule says nothing']
    log = [(t, b) for t, b in carlog(out) if t0 <= t <= t1]
    if not log:
        return [f'{t0}-{t1} s: no bank entered (sim.py\'s cartridge: line): the bank rule '
                f'says nothing']
    into = [t for t, b in log if b in pb]
    return [f'{into[0]} s: a plain bank entered ({len(into)} times {t0}-{t1} s)'] if into else []


def pframe_bank():
    """The first display bank whose labels have P_FRAME (probe.asm's clock
    probe, P_FRAME0.PM_A): (its bank number, its 8K at $A000, its labels),
    or None on a build before it."""
    for n in sorted(int(f.stem[4:]) for f in BUILD.glob('dead*.lab') if f.stem[4:].isdigit()):
        lab = {}
        for ln in lines_of(BUILD / f'dead{n}.lab'):
            q = ln.split()
            if len(q) == 3:
                lab[q[2].upper()] = int(q[1], 16)
        if 'P_FRAME0.PM_A' in lab and (BUILD / f'dead{n}.bin').exists():
            return n, (BUILD / f'dead{n}.bin').read_bytes(), lab
    return None


def pframe_run(code, lab, turbo, start, pal=False):
    """P_FRAME alone, its bank's bytes as RAM at $A000, on sim.py's
    --realline model with --turbo turbo, from CPU cycle start: ('ok' or
    'fail', A at P_FRAME0.PM_W (step 2's count when it ended; None if not
    reached), the times P_FRAME0.PM_U was reached (1: step 2 tried
    nothing))."""
    import sim
    from py65.devices.mpu6502 import MPU
    hw = sim.Atari(0xC000, None, False, False, pal, [])
    hw.mpu = MPU(memory=hw)
    hw.skctl = 3
    hw.realline, hw.turbo = True, turbo
    hw.ram[0xA000:0xA000 + len(code)] = code
    hw.mpu.pc, hw.mpu.processorCycles = lab['P_FRAME0.PM_A'], start
    ok, fail = lab['P_FRAME0.PM_OK'], lab['P_FRAME0.PM_F']
    w, u = lab['P_FRAME0.PM_W'], lab['P_FRAME0.PM_U']
    left, tops = None, 0
    for _ in range(400_000):
        pc = hw.mpu.pc
        if pc in (ok, fail):
            return 'ok' if pc == ok else 'fail', left, tops
        if pc == u:
            tops += 1
        elif pc == w and left is None:
            left = hw.mpu.a
        hw.mpu.step()
    return 'hang', left, tops


def pframe_turbo(screens, events, out):
    """P_FRAME alone (pframe_run) at 1x, 2x, 4x, 8x and 16x, NTSC and PAL,
    from starts across the frame: every line of the first four (VCOUNT 0
    and 1: step 2's longest climb) at every seventh ANTIC cycle and up to
    four CPU cycles within one, and every 23rd line at three cycles. It
    passes from every start, and where step 2 tried anything its count
    (A at its end: the stands left, of 256) keeps a quarter at least (64)."""
    got = pframe_bank()
    if got is None:
        return ['no display bank with P_FRAME (P_FRAME0.PM_A in build/dead<n>.lab)']
    n, code, lab = got
    miss = []
    for pal in (False, True):
        lines = 312 if pal else 262
        for turbo in (1, 2, 4, 8, 16):
            subs = range(0, turbo, max(1, turbo // 4))
            starts = ([(ln, c, k) for ln in range(4) for c in range(0, 114, 7) for k in subs]
                      + [(ln, c, 0) for ln in range(4, lines, 23) for c in (0, 50, 104)])
            fails, least = [], None
            for ln, c, k in starts:
                r, left, tops = pframe_run(code, lab, turbo, (ln * 114 + c) * turbo + k, pal)
                if r != 'ok':
                    fails.append((ln, c, k, r))
                elif tops > 1 and (least is None or left < least[0]):
                    least = (left, ln, c, k)
            tv = 'PAL' if pal else 'NTSC'
            if fails:
                miss.append(f'bank {n}, {turbo}x {tv}: P_FRAME failed from {len(fails)} of '
                            f'{len(starts)} starts (line, ANTIC cycle, CPU cycle): {fails[:3]}')
            if least is not None and least[0] < 64:
                miss.append(f'bank {n}, {turbo}x {tv}: step 2\'s count left {least[0]} of 256 '
                            f'from line {least[1]}, cycle {least[2]} (+{least[3]}): under a '
                            f'quarter')
    return miss


def pwsync_banks():
    """Every bank with P_WSYNC (probe.asm's voice probe with POKEY out: the
    flow-first plan's Task 12): [(bank, its 8K at $A000, its labels, the
    macro's first label)]: the display banks' rd_vs (romid/turn.asm) and
    SPKBK2's first of two, s2_1y (spkbank2.asm; the other, s2_v's, is the
    same macro)."""
    got = []
    for n in sorted(int(f.stem[4:]) for f in BUILD.glob('dead*.lab') if f.stem[4:].isdigit()):
        lab = {}
        for ln in lines_of(BUILD / f'dead{n}.lab'):
            q = ln.split()
            if len(q) == 3:
                lab[q[2].upper()] = int(q[1], 16)
        go = next((k for k in ('RD_VS', 'S2_1Y') if k in lab), None)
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
    if len(got) < 2:
        return [f'{len(got)} banks with P_WSYNC (P_WSYNC0.PW_OK and rd_vs or s2_1y in '
                f'build/dead<n>.lab): not the display banks and SPKBK2']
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


def turns(out):
    """The ROM phase's turns in sim.py's cartridge: line: [(turn, the time
    its display bank was first entered or None, the time it ended or
    None)]. A turn starts when its first bank (RIDFB_<T>, build/
    ridbanks.asm) is entered while another turn, or none, is on; it ends
    at the next turn's start, at the round's start (DEADBK) or at the
    machine test's (RIDFB_MCH: the turns from the first again). The seven
    ROM turns' first bank is one, the go bank (RIDB_GO: the bank-budget
    study's BB2), whose every entry starts a turn: which, the bank it
    hands on to says (the turn's own first unit, RIDB_<T>_1 with A =
    RIDU_<T>_1: read banks hold several turns' units since the ROM-loop
    task; or its display bank straight away: NOT THERE, UNSTABLE, BAD BIT
    n); None if the log ends in the go bank. The machine test's start is
    its bank with A = RIDU_MCH_0."""
    syms = ridsyms()
    names = [k[2:] for k in syms if k.startswith('T_')]
    go = syms.get('RIDB_GO')
    first = {syms[f'RIDFB_{t}']: t for t in names if syms.get(f'RIDFB_{t}', go) != go}
    disp = {t: syms[f'RIDTB_{t}'] for t in names if f'RIDTB_{t}' in syms}
    own = {(syms[f'RIDB_{t}_1'], syms[f'RIDU_{t}_1']): t for t in names
           if f'RIDB_{t}_1' in syms}
    own.update({(syms[f'RIDTB_{t}'], None): t for t in names if f'RIDTB_{t}' in syms})
    mch = (syms.get('RIDFB_MCH'), syms.get('RIDU_MCH_0'))
    res, cur = [], None
    for t, b, a in carloga(out):
        if cur is not None and cur[0] is None:      # (the go bank's turn: named by the next unit)
            cur[0] = own.get((b, a), own.get((b, None)))
        if (b == go or b == deadbk() or (b, a) == mch
                or b in first and (cur is None or first[b] != cur[0])):
            if cur is not None:
                res.append((*cur, t))
            cur = [first.get(b), None] if b == go or b in first else None
        if cur is not None and cur[1] is None and b == disp.get(cur[0]):
            cur[1] = t
    if cur is not None:
        res.append((*cur, None))
    return res


def go_hands(turn, prev, t1):
    """('fn', ...): ROM turn's first steps run from the go bank and hand on
    to its own bank (the bank-budget study's BB2: one bank, RIDB_GO, for
    the seven ROM turns' first steps, picked there by A = the turn's
    number). By t1 s of sim.py's cartridge: line the turn's own first bank
    (RIDB_<turn>_1) is entered, each time straight from the go bank; the
    display bank (RIDTB_<T>) entered last before that go-bank entry is
    turn prev's (None: none yet, the round's first turn), the first one
    after it the turn's own. A dispatch that picks another turn's steps
    hands on to that turn's bank, with that turn's region and line. The
    bank numbers from build/ridbanks.asm (C15)."""
    return ('fn', t1, functools.partial(_go_hands, turn, prev, t1))


def _go_hands(turn, prev, t1, screens, events, out):
    syms = ridsyms()
    keys = ('RIDB_GO', f'RIDB_{turn}_1', f'RIDU_{turn}_1', f'RIDTB_{turn}') + (
        (f'RIDTB_{prev}',) if prev else ())
    if any(k not in syms for k in keys):
        return [f'no {", ".join(k for k in keys if k not in syms)} in build/ridbanks.asm']
    go, own = syms['RIDB_GO'], (syms[f'RIDB_{turn}_1'], syms[f'RIDU_{turn}_1'])
    disp = {v: k for k, v in syms.items() if k.startswith('RIDTB_')}
    log = [(s, b) for s, b, a in carloga(out) if s <= t1]
    at = [i for i, (s, b, a) in enumerate((s, b, a) for s, b, a in carloga(out) if s <= t1)
          if (b, a) == own]
    miss = [] if at else [f'by {t1} s: RIDB_{turn}_1 (bank {own}) never entered']
    for i in at:
        s = log[i][0]
        if i == 0 or log[i - 1][1] != go:
            miss.append(f'{s} s: RIDB_{turn}_1 entered from bank '
                        f'{log[i - 1][1] if i else "none"}, not the go bank ({go})')
            continue
        before = [disp[b] for _, b in log[:i - 1] if b in disp]
        after = [disp[b] for _, b in log[i:] if b in disp]
        if (before[-1] if before else None) != (f'RIDTB_{prev}' if prev else None):
            miss.append(f'{s} s: the go bank entered after {before[-1] if before else "no turn"}, '
                        f'not {f"RIDTB_{prev}" if prev else "as the first turn"}')
        if after[:1] != [f'RIDTB_{turn}']:
            miss.append(f'{s} s: then {after[0] if after else "no display bank"}, '
                        f'not RIDTB_{turn}')
    return miss[:4]


def least_on(t0, t1, secs):
    """('fn', ...): no line ends early: each ROM-phase turn (turns())
    whose display bank is first entered from t0 to t1 - secs s lasts secs s
    at least from then (its line, its words and its hold) to its end, and
    there is one at least. From the cartridge's bank switches, not the
    screen: it works with ANTIC or GTIA out."""
    return ('fn', t1, functools.partial(_least_on, t0, t1, secs))


def _least_on(t0, t1, secs, screens, events, out):
    mine = [(n, a, b) for n, a, b in turns(out) if a is not None and t0 <= a <= t1 - secs]
    miss = [f"turn {n}: its line from {a} s, over at {b} s: {b - a:.2f} s, under {secs} s"
            for n, a, b in mine if b is not None and b - a < secs]
    if not mine:
        miss.append(f'{t0}-{t1 - secs} s: no ROM-phase turn started')
    return miss[:6]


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
CHIPSPOUT = 'ANTIC OK  GTIA OK  POKEY BAD PIA OK'
T_T4KB = 25             # (pk-t4-kb: a key inside the second round's code, timer 4 dead)
T_T4KB, T_T4KBXL = round(T_T4KB + 2 * SA16, 2), round(T_T4KB + 2 * SA16XL, 2)   # (Task 16)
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
#   (Task 9b: XL3's second round's SPKBK from 29.70 s, with GTIA dead too 31.89 s, measured:
#   2.02 s and 2.54 s later than that, round 1's phrases on the speaker too, Task PO, and the
#   three-ways looks; the 400/800's as before)
ALLHELD = ['--con', 'START:0:999,SELECT:0:999,OPTION:0:999',     # every input held from 0 s
           '--joy', 'UP:0:999,DOWN:0:999,LEFT:0:999,RIGHT:0:999,FIRE:0:999,'
           'S2UP:0:999,S2DOWN:0:999,S2LEFT:0:999,S2RIGHT:0:999,FIRE2:0:999']   # (stick 2 too since
#   Task 9b: since the three-ways plan's Task 2b each stick is a group of its own, so with
#   stick 2 free its ways stayed and the rows named them, '~=GO ON': not "every input held")
O8 = [('OD8', line('OS $D800', 'REV A/B, ANY', 'PASS')), ('OE0', line('OS $E000', 'REV B NTSC', 'PASS')),
      ('OF0', line('OS $F000', 'REV B NTSC', 'PASS'))]
OX = [(f'X{r}', line(f'OS ${r}00', 'REV 3', 'PASS')) for r in ('C0', 'D8', 'E0', 'F0')]
CHIPS4 = [('ANT', chipline('ANTIC', 'OK')), ('GTI', chipline('GTIA', 'OK')),
          ('POK', chipline('POKEY', POK_NONE)), ('PIA', chipline('PIA', 'OK'))]   # (Task D2)


def cyc(lines, starts, length, d=0):
    """A machine's POKEY-out cycle: (its turns [(turn, line text)], each
    one's start in the first round, the round's length), each start and
    the length d s later (the RAM-good cycles' stage A: SA16, SA16XL, the
    flow-first plan's Task 16; measured: OD8 22.26 s, XC0 24.15 s, XE's
    23.74 s, round 2's OD8 77.41 s)."""
    assert len(lines) == len(starts)
    return lines, [round(t + d, 2) for t in starts], round(length + d, 2)


OUT800 = cyc(O8 + CHIPS4, [19.85, 24.86, 29.86, 34.51, 39.18, 43.90, 48.54], 53.17, SA16)
OUT800N = cyc(O8 + CHIPS4, [19.82, 24.82, 29.83, 34.48, 39.14, 43.86, 48.51], 53.13, SA16)    # (BUS800)
OUTXL = cyc(OX + CHIPS4, [21.73, 27.37, 33.07, 38.76, 43.57, 48.39, 53.28, 58.10], 62.90, SA16XL)
OUTXE = cyc(OX + CHIPS4, [21.28, 26.76, 32.29, 37.82, 42.47, 47.13, 51.86, 56.50], 61.14, SA16XL)
#   (Task 9b, measured on its bench pass, less SA16: since the three-ways plan's Tasks 4 and 5
#   every look of the speaker's round (spk_k) and of a plain-show turn (pl_o) asks its chips,
#   P_PIAF and P_GTIA: the first turn 0.2 s later on a 400/800, 0.8 s on the XL/XE (its turns
#   reread 24K since RL, v0.16.27), a round 3.3 s longer on a 400/800, 6.6 s on the XL. Before:
#   OD8 19.64 24.45 29.26 33.91 38.57 43.27 47.92, round 52.53; BUS800 52.52; XL 20.92, 59.51;
#   XE 20.53, 58.60)
#   (the flow-first plan's Task 13, measured on the bench: every turn about
#   37 ms shorter, a round 0.26-0.30 s: the plain banks' code moved, Task 13's
#   room, and the POKEY-out line's four counted turns, romid/plain.asm's
#   pl_os, no longer have one whose inner branch crosses a page: before, the
#   copy at $A400 took a cycle more a step, 65,280 steps, 36.5 ms. Before:
#   OD8 19.64 24.48 29.33 34.02 38.71 43.46 48.14, round 52.80; BUS800 52.77;
#   XL 59.77; XE 58.90)
#   (the flow-first plan's Task 12, measured: with the RAM good the code's end
#   speaks first, "pokey bad" on the speaker alone, with the console bank's lines
#   sent to no POKEY before it, so the turns come 1.37 s later on a 400/800,
#   1.32 s on the XL, 1.25 s on the XE (before: 18.27 s, round 51.41; XL 19.60,
#   58.47; XE 19.28, 57.63); its turns were silent, as every turn with RAM was: since
#   task AT1, ruling T12-6, they speak, so these are to be measured again)
NORAM800 = cyc(O8 + CHIPS4, [11.80, 17.69, 23.58, 29.15, 34.85, 40.91, 46.76], 52.54)  # (Task 11:
#   the turns from the code's second pause, 1.99 s sooner: 11.01 s and 44.16 s before)
NORAMXL = cyc(OX + CHIPS4, [12.81, 19.31, 25.82, 32.33, 37.99, 43.80, 49.97, 55.95], 61.82)
NORAMXE = cyc(OX + CHIPS4, [12.53, 18.92, 25.33, 31.74, 37.31, 43.01, 49.07, 54.92], 60.69)
#   (Task 9b, measured on its bench pass: the same looks, Tasks 4-5: before, 400/800 11.67 ...
#   46.23, round 51.99; XL 12.06, 59.03; XE 11.86, 58.27)
# ... every input held from power-on (pk-out-allheld*): the round's start warns (0.75 s, F14-2)
# and with the RAM good s2_hd looks twice (T_LOOK2), measured on Task 9b's bench pass
HELD800 = cyc(O8 + CHIPS4, [24.32, 29.33, 34.34, 38.99, 43.65, 48.37, 53.01], 57.64)
HELDXL = cyc(OX + CHIPS4, [26.78, 32.42, 38.12, 43.81, 48.62, 53.44, 58.33, 63.16], 67.96)
HELDXE = cyc(OX + CHIPS4, [26.33, 31.81, 37.34, 42.87, 47.52, 52.19, 56.91, 61.56], 66.19)
HELDNR800 = cyc(O8 + CHIPS4, [12.57, 18.46, 24.35, 29.92, 35.62, 41.68, 47.53], 53.30)
HELDNRXL = cyc(OX + CHIPS4, [13.58, 20.07, 26.59, 33.10, 38.76, 44.57, 50.74, 56.71], 62.59)
#   (the flow-first plan's Task 13, measured on the bench, as OUT800's note
#   says: each turn about 37 ms shorter; before, 400/800 17.40 ... 46.45,
#   round 52.25; XL round 59.32; XE 58.56)
#   (Task 11: the turns from the code's second pause, about 2 s sooner; before,
#   XL 11.38 s and 50.24 s, XE 11.20 s and 49.55 s; every input held: the same.
#   Task 12, measured: the code's end speaks first, "check the power supply"
#   and "bank one no ram" (POKEY out and no RAM are two parts), on the speaker
#   alone, then every turn's line, 4.7 s and its words (before: 400/800 9.02 s,
#   round 42.19; XL 9.38, 48.26; XE 9.22, 47.57))


def outcycle(cycle, t1, t0=0.0, tol=0.5, notice=None):
    """('fn', ...): POKEY out's cycle, by itself: from the round that starts
    at t0 s (0: power-on) the turns come as cycle has them (cyc()), round
    after round, up to t1 s:
    - each turn's display bank first entered within tol s of its time
      (turns(): sim.py's cartridge: line), the turns in order, none left
      out, none twice (a skip or a restart moves or drops one);
    - each turn 4.5 to 5.0 s long, less its words (since the flow-first
      plan's Task 12 a POKEY-out turn's line is spoken, on the speaker
      alone: wordspans());
    - its line on the plain show with row 22's notice (POKEYOUT: bank 1 not
      proved, no input read; notice PLAINGO: bank 1 proved, the three-ways
      plan's Task 5: its turns take START and right, SELECT and down, OPTION
      and up, and rows 22 and 23 say so) at every
      0.5 s look while it is up, but one (the title row alone for a frame
      or two between the line's 1.5 s and its hold) and those in its words
      (the screen off) or within 0.1 s after them: never a blank screen;
    - no line under the RAM rows (in row 9: the kernel show) and none
      without the notice but on the code's own screens (SPKLINE's: the
      results page, START=GO ON since Mike's ruling F14-2), either at two
      looks running (one look can fall
      in the frame the display list is changed in, between a line's 1.5 s
      and its hold, or the frame a turn's screen comes on in mid-frame:
      sim.py reads such a frame row by row from the pointer as it was).
    Two rounds at least must be whole by t1."""
    return ('fn', t1, functools.partial(_outcycle, cycle, t1, t0, tol, notice or POKEYOUT))


def _outcycle(cycle, t1, t0, tol, POKEYOUT, screens, events, out):
    lines, starts, length = cycle
    got = [(n, a, b) for n, a, b in turns(out) if a is not None and a >= t0]
    spoke = [(a / LPS, b / LPS) for _, a, b in wordspans(events, out, t1)]
    want = [(n, text, t0 + s + k * length) for k in range(int((t1 - t0) / length) + 1)
            for (n, text), s in zip(lines, starts) if t0 + s + k * length + 5.0 <= t1]
    miss = []
    if len(want) < 2 * len(lines):
        miss.append(f'by {t1} s: {len(want)} turns to look at, not two rounds ({2 * len(lines)})')
    for i, (n, text, a) in enumerate(want):
        if i >= len(got):
            miss.append(f'turn {n} at {a:.2f} s: never (the cycle stopped after {len(got)} turns)')
            break
        gn, ga, gb = got[i]
        if gn != n or abs(ga - a) > tol:
            miss.append(f'turn {i + 1}: {gn} at {ga} s, not {n} at {a:.2f} s')
            break
        said = [(a, b) for a, b in spoke if ga <= a < (gb or ga)]
        talk = sum(b - a for a, b in said)
        if gb is None or not 4.5 <= gb - ga - talk <= 5.0:
            miss.append(f'turn {n} at {ga} s: over at {gb} s, not 4.5 to 5.0 s long '
                        f'(less its words, {talk:.2f} s)')
        looks = [t for t in sorted(screens) if ga + 0.2 <= t <= (gb or ga) - 0.1
                 and not any(a <= t <= b + 0.1 for a, b in said)]
        seen = [t for t in looks if text in screens[t] and POKEYOUT in screens[t]
                and not KERNELROW.search(screens[t])]
        if len(seen) < max(len(looks) - 1, 7):
            miss.append(f'turn {n} at {ga} s: {text!r} with {POKEYOUT!r} at {len(seen)} of '
                        f'{len(looks)} looks (not at '
                        f'{", ".join(str(t) for t in looks if t not in seen)[:60]})')
    first = t0 + starts[0]
    looks = [(t, sc) for t, sc in sorted(screens.items()) if first <= t <= t1]
    bare = [t for t, sc in looks if LINEROW.search(sc) and POKEYOUT not in sc
            and SPKLINE not in sc and not any(a <= t <= b + 0.1 for a, b in spoke)]
    # (not the code's screens, SPKLINE's, whose results page has the OS and
    # POKEY rows: its row 22 is START=GO ON since Mike's ruling F14-2, a
    # press goes on there; F14's notice before it)
    # (a line in row 9 at two looks running: the kernel show puts it there in
    # every frame of a turn. One look alone can be a turn's first frame, the
    # plain show's screen coming on mid-frame: its blank lines and title from
    # there, its line printed lower, at row 9 for one phase of the frame: the
    # flow-first plan's Task 11 moved the rounds' phase, and the bench met it
    # once in pk-out-noise-s1-s3, at 121.0 s, the next look the plain show)
    k9 = [(t, sc) for t, sc in looks if LINEROW.search(sc) and KERNELROW.search(sc)]
    miss += [f'{a} and {b} s: {LINEROW.search(sa)[1]!r} in row 9 (the kernel show)'
             for (a, sa), (b, _) in zip(k9, k9[1:]) if b - a <= 0.5][:3]
    miss += [f'{a} and {b} s: a line without {POKEYOUT!r} at two looks running'
             for a, b in zip(bare, bare[1:]) if b - a <= 0.5][:3]
    if miss and got:
        miss.append('measured: ' + ', '.join(f'{n} {a}' for n, a, b in got[:2 * len(lines) + 1]))
    return miss[:8]


def turn_on(t0, t1):
    """('fn', ...): a turn is on at t0 s and still on at t1 s: one of
    turns() started by t0, and none ends from t0 to t1 s (the turn that
    is showing when a chip goes out stays its time: its line doesn't end
    at once)."""
    return ('fn', t1, functools.partial(_turn_on, t0, t1))


def _turn_on(t0, t1, screens, events, out):
    ts = turns(out)
    over = [f'turn {n} over at {b} s' for n, a, b in ts if b is not None and t0 < b <= t1]
    if over:
        return [f'{t0}-{t1} s: {", ".join(over[:4])}: a line that ended early']
    if not any(a is not None and a <= t0 and (b is None or b > t1) for n, a, b in ts):
        return [f'{t0}-{t1} s: no turn on all through']
    return []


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
# the plain show's row 22 where it reads (romid/plain.asm; the three-ways plan's Task 5; sim.py
# prints an arrow as ~), over K3SO; with POKEY out and bank 1 not proved, POKEYOUT
PLAINGO = re.sub('[↑↓←→]', '~', DTEXT['DT_PLAIN_OUTGO'])


def keysrow(text):
    return r'^22\|' + re.escape(text) + '$'


def turnkeys(text):
    """A turn's screen with text in row 22 (LINEROW's lines in row 9)."""
    return r'^ 9\|(?:OS \$[0-9A-F]{4} |(?:ANTIC|GTIA|POKEY|PIA) {2,}).*\n(?:.*\n)*?' + keysrow(text)[1:]


B1BAD = ['--stuck', '1:5:0']      # (bank 1's D4 stuck low: S $10)


def offturn_never(pattern, t1):
    """('fn', ...): pattern on no screen to t1 s but a turn's (the ROM
    phase's: an OS or chip line in row 9, LINEROW), as never() otherwise."""
    return ('fn', t1, functools.partial(_offturn_never, pattern, t1))


def _offturn_never(pattern, t1, screens, events, out):
    hit = [t for t, sc in sorted(screens.items())
           if t <= t1 and re.search(pattern, sc, re.M) and not LINEROW.search(sc)]
    return [f'by {t1} s: {pattern!r} at {hit[0]} s, off a turn\'s screen'] if hit else []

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


# The ROM phase's turn banks (build/ridbanks.asm): the display banks, the
# read banks (the machine test's too) and the plain banks
TURNBANKS = ('RIDTB_', 'RIDB_', 'RIDPB_')


ROWLINE = re.compile(r'^ ?(\d+)\|(.*)$', re.M)


def inbank(t, sym):
    """A 'fn' check's function: at t s the cartridge is in the bank named
    sym (a build/ridbanks.asm symbol: the last bank sim.py's cartridge:
    line enters before t; strictly before, as the line's times are
    rounded to 10 ms and a press that goes on at once leaves the bank in
    the same 10 ms: the XL's np-turn-key-xl), so a press at t is in that
    bank's code: e.g. RIDTB_OD8, a turn's line (the flow-first plan's
    Task 9: a press in a turn, not in the round's results before it)."""
    return functools.partial(_inbank, t, sym)


def _inbank(t, sym, screens, events, out):
    bank = ridsyms().get(sym)
    at = [(s, b) for s, b in carlog(out) if s < t
          and not (sym.startswith('RIDTB_') and b == ridsyms().get('RIDKB'))]   # (a turn's reader's
    #   bank, entered after each frame and left again within a millisecond, is the turn's: the
    #   three-ways plan's Task 5)
    if bank is not None and at and at[-1][1] == bank:
        return []
    return [f'at {t} s: in bank {at[-1][1] if at else "none"} ({at[-1][0] if at else "-"} s), '
            f'not {sym} (bank {bank})']


def turn_rows(t0, t1, least=1):
    """('fn', ...): call C9 (the flow-first plan's Task 9): every screen
    from t0 to t1 s with a ROM-phase line in row 9 (a turn's kernel show:
    LINEROW there) has text in rows 0 (the title), 9 (its line), 20
    (over-voltage's verdict alone, MANYLINE), 22 and 23 (the ways: the
    three-ways plan's Task 5) and in no other: no RAM row, no stage A row, no FAULT or PASS; least such
    screens at least (never a pass on a run with none)."""
    return ('fn', t1, functools.partial(_turn_rows, t0, t1, least))


def _turn_rows(t0, t1, least, screens, events, out):
    miss, n = [], 0
    for t, sc in sorted(screens.items()):
        rows = {int(r): x.rstrip() for r, x in ROWLINE.findall(sc)}
        if not t0 <= t <= t1 or not LINEROW.match(f' 9|{rows.get(9, "")}'):
            continue
        n += 1
        odd = [f'{r}|{x}' for r, x in sorted(rows.items())
               if x and r not in (0, 9, 22, 23) and not (r == 20 and x == MANYLINE)]
        if odd and len(miss) < 4:
            miss.append(f'{t} s: a turn\'s screen with {"; ".join(odd[:3])}')
    if n < least:
        miss.append(f'{t0}-{t1} s: {n} turn screens (row 9 a ROM-phase line), {least} wanted')
    return miss


# T_TURN: 1 s into OD8's line in the bad-PIA round (--piaa0 0, the RAM
# good, NOPICK): the turn's display bank first entered at TURN_OD8 s
# (sim.py's cartridge: line, measured on task MR's build: NOPIABK from
# 1.03 s, its results held 6.0 s with no code of its own (ruling MR-3, Mike:
# "About 6 s"; 3.6 s and OD8 from 4.76 s before), the machine test at
# 7.04 s), then 1 s
TURN_OD8 = 7.17
T_TURN = round(TURN_OD8 + 1, 2)
# ... and on the XL/XE (XL3, the same round): XC0's display bank from 7.33 s
# (4.92 s before task MR)
TURN_XC0 = 7.33
T_TURNXL = round(TURN_XC0 + 1, 2)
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
    # after round. (offturn_never: since Task 8 a RAM-good bad-PIA round
    # runs the ROM phase's turns after it, and their screens (RIDTURN, built
    # without NOPIA) read rows 2-7 through the PIA: every frame on the XL's
    # $FF bus, at random on the 130XE's (seeds 8 and 9 on the bench), until
    # the flow-first plan's Task 9 blanked them, its call C9: np-turns-rows-xl
    # below and Task 9's np-turn-rows* hold that now)
    **{f'np-out-{b}-{r}-s{n}': ('diag-cart-8mbit.car',
                                bus + ['--nopia', '--seed', str(n)] + ram + NOPICK,
                                [offturn_never(r'(ZERO PAGE|STACK) +BAD', 120), (T_NP, want),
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
                       [(T_NP, NPB1NP), offturn_never(re.escape('BANK 1 $0000-$3FFF  NO RAM'), 60),
                        ever(keysrow(K3B1), T_NP), offturn_never(keysrow(K3NORAM), 60)])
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
    # The flow-first plan's Task 9: the ROM lines in the bad-PIA round, the
    # turns' screen (call C9), a press in a turn, no
    # state in the PIA (F5). With the RAM good (A0 or A1 at 0 from power-on,
    # NOPICK: sim.py's START at 1 s would go on in the round's results) the
    # round's results (NOPIABK), then the turns name the OS (OS $F000 on a
    # 400/800, $C000 on the XL/XE). On the XL with its twin
    **{f'np-rom-{f}{x}': ('diag-cart-8mbit.car', m + [flag, '0'] + NOPICK,
                          [ever(os1, 120)])
       for f, flag in (('a0', '--piaa0'), ('a1', '--piaa1'))
       for x, m, os1 in (('', [], re.escape(line('OS $F000', 'REV B NTSC', 'PASS'))),
                         ('-xl', XL3, re.escape(line('OS $C000', 'REV 3', 'PASS'))))},
    # no PIA on a varying bus (a real 800's, the 130XE's), the RAM good: the
    # turns' lines show their time (least_on: 4 s each at least, their line,
    # words and hold), never cut short by port A read through the missing
    # PIA as "down held" (review I15: the round again), every seed
    **{f'np-rom-out-{b}-s{n}': ('diag-cart-8mbit.car', bus + ['--nopia', '--seed', str(n)] + NOPICK,
                                [ever(os1, 120), least_on(60, 200, 4.0)])
       for b, bus, os1 in (('800', BUS800, re.escape(line('OS $F000', 'REV B NTSC', 'PASS'))),
                           ('xe', XE3, re.escape(line('OS $C000', 'REV 3', 'PASS'))))
       for n in range(1, 13)},
    # re-review R5: no state in the bad PIA over whole rounds with their
    # turns: from 5 s (the round's first P_PIAF and stage B's set-up before)
    # the only writes to it are P_PIAF's (the console bank's, the show bank's
    # spk_n, each turn's per frame and row 20 and 22's, the PIA turn's, the
    # speech bank's); with a key in OD8's line (on to the suite: judged to
    # the hand-over), the same
    **{f'np-nostate{x}': ('diag-cart-8mbit.car', m + ['--piaa1', '0'] + PIALOG + NOPICK,
                          [pia_writes(5, 150, 'P_PIAF')])
       for x, m in (('', []), ('-xl', XL3))},
    'np-nostate-key': ('diag-cart-8mbit.car',
                       ['--piaa1', '0', '--kb', f'21:{T_TURN}:0.3'] + PIALOG + NOPICK,
                       [pia_writes(5, 150, 'P_PIAF'), ('fn', T_TURN, inbank(T_TURN, 'RIDTB_OD8'))]),
    # a fresh press in a turn with bank 1 proved goes on (review I5; Task 8's
    # review M1: the turns' ANY KEY=GO ON): pressed in OD8's line (inbank:
    # not in the round's results, where a key went on before Task 9 too);
    # with no RAM never (a cover)
    'np-turn-key': ('diag-cart-8mbit.car', ['--piaa0', '0', '--kb', f'21:{T_TURN}:0.3'] + NOPICK,
                    [handed(T_TURN, T_TURN + 1), ('fn', T_TURN, inbank(T_TURN, 'RIDTB_OD8'))]),
    'np-turn-key-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--kb', '21:60:0.3'],
                          [('out', '!hand-over at', 90)]),
    # NOPIABK's own results, the PIA the only bad part, hold about 6 s (task
    # MR, ruling MR-3: Mike's "About 6 s"; NPHOLD_S), then the turns; on
    # both machines (RED on 29712c5: 3.61 s)
    **{f'np-hold{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0'] + NOPICK,
                       [stay('NOPIABK', *NPHOLD_S, 9)])
       for x, m in (('', []), ('-xl', XL3))},
    # a key held from before (0.5-9.2 s: through NOPIABK's results, from
    # 2.11 s with a key held, the sample's second look, ruling T2c-2, into
    # OD8's line, from 8.3 s; 0.5-7.9 s and the line from 7.17 s before the
    # three-ways plan's Task 4) is never a fresh press,
    # there or in the line (Y bit 6 set only on a frame with no key down),
    # and with none after it nothing goes on (a cover: before Task 9 no key went on
    # from a line at all)
    'np-turn-held': ('diag-cart-8mbit.car', ['--piaa0', '0', '--kb', '3F:0.5:8.7'] + NOPICK,
                     [('out', '!hand-over at', 30), ('fn', 8.9, inbank(8.9, 'RIDTB_OD8'))]),
    # their XL twins (the fix round's m2: the XL/XE display banks, 10-13,
    # are assemblies of their own): a key 1 s into XC0's line (from 7.33 s,
    # T_TURNXL) goes on, its PIA writes P_PIAF's to the hand-over, a key held
    # from before never (to 9.8 s, in XC0's line, from 9.09 s with a key
    # held, at 9.5 s)
    'np-turn-key-xl': ('diag-cart-8mbit.car',
                       XL3 + ['--piaa0', '0', '--kb', f'21:{T_TURNXL}:0.3'] + NOPICK,
                       [handed(T_TURNXL, T_TURNXL + 1),
                        ('fn', T_TURNXL, inbank(T_TURNXL, 'RIDTB_XC0'))]),
    'np-nostate-key-xl': ('diag-cart-8mbit.car',
                          XL3 + ['--piaa1', '0', '--kb', f'21:{T_TURNXL}:0.3'] + PIALOG + NOPICK,
                          [pia_writes(5, 150, 'P_PIAF'),
                           ('fn', T_TURNXL, inbank(T_TURNXL, 'RIDTB_XC0'))]),
    'np-turn-held-xl': ('diag-cart-8mbit.car', XL3 + ['--piaa0', '0', '--kb', '3F:0.5:9.3'] + NOPICK,
                        [('out', '!hand-over at', 30), ('fn', 9.5, inbank(9.5, 'RIDTB_XC0'))]),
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
    # The fix round 2's I-N1: one PIA misread (sim.py --piaglitch: the first
    # read-back of P_PIAF's $04 at or after SECS reads $00) in a PIA-good
    # round with bank 1 not proved. Since M-a the failed probe leaves DDRB,
    # bank 2's result, at its own $00: b100eaa's show bank went on reading
    # it, row 20's OVERVOLT the probe (BANK 2 OK on a bank with no RAM, rows
    # 9-23 gone, DEAD TEST -- PASS with bank 2 bad, no ROM lines that round).
    # Ruling I-N1: a probe that fails makes the rest of the round a bad-PIA
    # round: NOPIABK's rows (bank 1 NOT PROVED, banks 2 and 3 NOT CHECKED
    # (PIA), MANY FAULTS, NO GO (BANK 1)), its words coming back to it (the
    # show bank's spk_n: their nodes, SN_OVNP), then the ROM lines (with RAM
    # in bank 2 too, which a PIA-good round never shows), and the next round
    # as before. 'out': the glitch fell where it was meant to (vacuity).
    # - noram: --ram 0, the misread at row 20's probe (2.5 s), the 400/800
    #   and the XL;
    # - b1: bank 1's D5 stuck low, RAM above (banks 2 and 3 OK before the
    #   misread), the same; the XL's at 3.5 s (its results from 3.0 s);
    # - con: the console bank's verdict probe (CONRAM2's OVERVOLT, 1.6 s:
    #   its lines at the round's start), MANY FAULTS the line it sends;
    # - word: bank 1 proved, bank 2 with a bit stuck (its phrase): the
    #   misread at spk_n's probe between its words, the rest of the phrase
    #   NOPIABK's by R_ROMBAD bit 5 (show.asm's sp_m): never BANK 2 OK or
    #   PASS (b100eaa: DEAD TEST -- PASS, BANK 2 OK);
    # - phrase: --ram 0, the misread at spk_n's probe after the first word
    #   of the show bank's own phrase (8.3 s): with bank 1 not proved its
    #   phrase is dropped, NOPIABK from its round's start (show.asm's sp_nf;
    #   b100eaa: NOPIABK played the rest, whose words came back through the
    #   probe into the PIA-good spdone: BANK 2 OK, no ROM lines);
    # - pk-glitch: POKEY out, --ram 0: the speaker's bank's probe at its
    #   first pause (sq_o2) fails: on in SPKNPBK, then its turns.
    **{f'np-glitch-{r}{x}': ('diag-cart-8mbit.car', mach + ram + ['--piaglitch', str(g)] + NOPICK,
                             [('out', 'pia glitch: DDRB read $00', g + 1),
                              (g + 1, g + 8, 'BANK 1 $0000-$3FFF  NOT PROVED'),
                              (g + 1, g + 8, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                              (g + 1, g + 8, 'MANY FAULTS: CHECK THE POWER SUPPLY'),
                              (g + 1, g + 8, 'NO GO (BANK 1)'),
                              (g + 0.1, 44, '!BANK 2 $4000-$7FFF  OK'),
                              (12.5, 22, osl), (44, end, 'DEAD TEST -- FAULT')])
       for r, ram, g in (('noram', ['--ram', '0'], 2.5), ('b1', ['--stuck', '1:5:0'], 2.5),
                         ('con', ['--ram', '0'], 1.6))
       for x, mach, osl, end in (('', [], 'OS $D800   REV A/B, ANY    PASS', 56),   # (Task 9b:
                                 # round 2's FAULT from 54.5 s, measured: Task PO's speaker
                                 # pass and the three-ways looks lengthen round 1)
                                 ('-xl', XL3, 'OS $C000   REV 3           PASS', 64))
       if not (r == 'con' and x)},
    'np-glitch-b1-xl': ('diag-cart-8mbit.car', XL3 + ['--stuck', '1:5:0', '--piaglitch', '3.5'] + NOPICK,
                        [('out', 'pia glitch: DDRB read $00', 4.5),
                         (4.5, 11.5, 'BANK 1 $0000-$3FFF  NOT PROVED'),
                         (4.5, 11.5, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                         (4.5, 11.5, 'MANY FAULTS: CHECK THE POWER SUPPLY'),
                         (4.5, 11.5, 'NO GO (BANK 1)'),
                         (3.6, 44, '!BANK 2 $4000-$7FFF  OK'),
                         (12.5, 22, 'OS $C000   REV 3           PASS'),
                         (50, 64, 'DEAD TEST -- FAULT')]),
    **{f'np-glitch-word{x}': ('diag-cart-8mbit.car', mach + ['--stuck', '2:3:0', '--piaglitch', str(g)]
                              + NOPICK,
                              [('out', 'pia glitch: DDRB read $00', g + 1),
                               never(r'BANK 2 \$4000-\$7FFF  OK', 60), never('DEAD TEST -- PASS', 60),
                               (g + 2, g + 9, osl)])
       for x, mach, g, osl in (('', [], 12.5, 'OS $D800   REV A/B, ANY    PASS'),
                               ('-xl', XL3, 13.0, 'OS $C000   REV 3           PASS'))},
    **{f'np-glitch-phrase{x}': ('diag-cart-8mbit.car', mach + ['--ram', '0', '--piaglitch', '8.3']
                                + NOPICK,
                                [('out', 'pia glitch: DDRB read $00', 9.3),
                                 (9.5, 16, 'BANK 1 $0000-$3FFF  NOT PROVED'),
                                 (9.5, 16, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                                 (9.5, 16, 'MANY FAULTS: CHECK THE POWER SUPPLY'),
                                 never(r'BANK 2 \$4000-\$7FFF  OK', 50), (18.5, 26, osl),
                                 (50, 62, 'DEAD TEST -- FAULT')])
       for x, mach, osl in (('', [], 'OS $D800   REV A/B, ANY    PASS'),
                            ('-xl', XL3, 'OS $C000   REV 3           PASS'))},
    # Fix round 3 (re-review 2's N1, a dead end): bank 1 proved and two
    # parts bad (GTIA and POKEY's parts: ov-chips' faults), so the show bank
    # says "check the power supply" before the tune (SN_OV its next node);
    # the PIA fails spk_n's probe when the word comes back (a misread, or
    # A0 at 0 from 2.5 s: any PIA that lets go in that word). sp_nf hands
    # Y = SN_OV to NOPIABK, whose spk_n after fix round 2 named only its own
    # SN_OVNP: it read past its nword table and went to the suite's bank 2
    # (c611747: the cartridge off, the screen dark, no round again). Now
    # NOPIABK takes SN_OV too (on to its tune): its rows, its code, the ROM
    # lines, the next round, never out of the dead test's banks.
    **{f'ov-{k}{x}': ('diag-cart-8mbit.car', mach + ['--gtiadead', '--pokeydead'] + f + NOPICK,
                      [in_dead(80), (g, g + 8, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                       (g, g + 8, 'MANY FAULTS: CHECK THE POWER SUPPLY'),
                       (g + 8, 40, osl), rounds(1, 80)]
                      + ([('out', 'pia glitch: DDRB read $00', g)] if k == 'glitch' else []))
       for x, mach, osl, gl, g in (('', [], 'OS $D800   REV A/B, ANY    PASS', '2.5', 3.6),
                                   ('-xl', XL3, 'OS $C000   REV 3           PASS', '3.0', 4.5))
       for k, f in (('glitch', ['--piaglitch', gl]), ('piaaat', ['--piaa0', '0', '--piaaat', '2.5']))},
    # (Task 9b: since the three-ways plan's Task 4 SPKBK's every look asks P_PIAF, so the
    # glitch, the first DDRB read from 3 s, is its first look's, 3.15 s: SPKNPBK at once, the
    # turns from 10.50 s, OD8's line 10.81-15.42 s, measured; before, a later probe's, 7-9 s)
    'pk-glitch': ('diag-cart-8mbit.car', ['--nopokey', '--ram', '0', '--piaglitch', '3'] + NOPICK,
                  [('out', 'pia glitch: DDRB read $00', 9), ('fn', 9, enters(3, 1, 'SPKNPBK')),
                   (11, 15, 'OS $D800   REV A/B, ANY    PASS')]),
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
                              [rounds(2, 300), ever(re.escape(PIALINE), 300),
                               said(PIALINE, ['pia', 'bad'], 300, strict=True)])
       for h, v, x, m in (('', '0', '', BUS800), ('', '0', '-xl', XL3 + ['--floatnoise']),
                          ('', '0', '-xe', XE3 + ['--floatnoise']), ('', '0', '-def', []),
                          ('', '0', '-def-xl', XL3), ('h', '1', '', BUS800),
                          ('h', '1', '-xl', XL3 + ['--floatnoise']))},
    # C9 (the flow-first plan's Task 9): a turn's screen is the title, its
    # line, the keys row and over-voltage's row 20 alone (turn_rows): after
    # a RAM-good bad-PIA round (A0 at 0; no PIA on the XL's $FF bus and on
    # the 130XE's varying one, its seed 8 Task 8's bench met BAD rows on),
    # a PIA-good round with no RAM, and no RAM with no PIA on a 400/800's
    # varying bus (MANY FAULTS in row 20: bank 1 not proved and the PIA)
    **{f'np-turn-rows{x}': ('diag-cart-8mbit.car', m, [turn_rows(t0, t1)] + more)
       for x, m, t0, t1, more in (
           ('', ['--piaa0', '0'] + NOPICK, 5, 45, []),
           ('-xl', XL3 + ['--nopia'] + NOPICK, 5, 50, []),
           ('-xe', XE3 + ['--nopia', '--seed', '8'] + NOPICK, 5, 50, []),
           ('-noram', ['--ram', '0'], 10, 45, [ever(turnkeys(K3NORAM), 45)]),
           ('-ov', BUS800 + ['--ram', '0', '--nopia'], 10, 50,
            [ever(r'^ 9\|(?:OS \$[0-9A-F]{4} |(?:ANTIC|GTIA|POKEY|PIA) {2,}).*\n(?:.*\n)*?20\|'
                  + re.escape(MANYLINE), 50), ever(turnkeys(K3B1), 50)]))},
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
    **{f'np-pia-code{x}': ('diag-cart-8mbit.car', m + NOPICK,
                           [notes(t0, t1, sig_notes(26, 'dead'), quiet=True),
                            spknotes(t0, t1, sig_speaker(26, 'dead')), spkaspokey(t0, t1)] + more)
       for x, m, t0, t1, more in (
           ('', ['--piaa0', '0'], 35.9, 47.4, [notes(1, 35.9, [])]),
           ('-xl', XL3 + ['--piaa0', '0'], 43.8, 55.4, [notes(1, 43.8, [])]),
           ('-noram', ['--ram', '0', '--piaa0', '0'], 41.5, 53.0, []))},
    # (Task 9b, measured: the XL's code from 44.34 s, the no-RAM one's 42.00 s: the turns
    # before the PIA's longer, Task PO's speaker passes and the three-ways plan's looks)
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
           ('', ['--piaa0', '0'], ['PIA', 'POKEY', 'GTIA', 'RAM', 'ANTIC', 'GTIA', 'POKEY', 'OS',
                                   'ANTIC', 'GTIA', 'POKEY', 'PIA']),
           ('-xl', XL3 + ['--piaa0', '0'], ['PIA', 'POKEY', 'GTIA', 'RAM', 'ANTIC', 'GTIA',
                                           'POKEY', 'OS', 'ANTIC', 'GTIA', 'POKEY', 'PIA']),
           ('-noram', ['--ram', '0', '--piaa0', '0'], ['PIA', 'POKEY', 'GTIA', 'RAM', 'POKEY',
                                                        'OS', 'ANTIC', 'GTIA', 'POKEY', 'PIA']))},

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
                   ('ev', 2 + SA16, 6 + SA16, 0xD00D, 0x10, 'min', 1), (30, '!FOUND:')]),
    'show-b2d4-start': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--con', 'START:10'],
                        [(T_A, 'DEAD TEST -- FAULT'), (45, 'FOUND: 400/800')]),
    # PACTL bit 1 (the ROM phase's flag when the RAM failed) is never written set
    # while the fault waits, START or not: no PACTL value with bit 1 set, 0-58 s;
    # with no RAM anywhere, until the ROM phase sets it (7.5 s). START at 4 s
    # (the show bank waits: before the fault is spoken) and at 10 s (in the
    # ROM phase): never goes on
    'go-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'START:4,START:10'],
                 [(4, '22|NO RAM\n23|' + K3TF), (60, '!FOUND:')] + nobit1(0, 7)),
    'go-hole1': ('diag-cart-8mbit.car', ['--hole', '0000-4000', '--con', 'START:10'],
                 [(T_A, 'BANK 1 $0000-$3FFF  NO RAM'), (60, '!FOUND:')] + nobit1(0, 58)),
    'go-b2d4-key': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--kb', '21:10'],
                    [(T_A, 'DEAD TEST -- FAULT'), (45, 'FOUND: 400/800')]),
    'go-b2d4-held': ('diag-cart-8mbit.car', ['--stuck', '2:5:0', '--kb', '3F:0:999'],   # (the key
                     [(round(T_A + T_LOOK2, 2), 'DEAD TEST -- FAULT'), (45, '!FOUND:')]),   # held:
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
                                 [('fn', t, crumbs(0, t, ['PIA', 'POKEY', 'GTIA', 'RAM', 'POKEY',
                                                          'OS', 'ANTIC', 'GTIA', 'POKEY',
                                                          'PIA']))])     # (63 s: the XL's PIA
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
    # the suite's crumbs (defs.asm's CRUMB, where the image has room:
    # build.py's crumb_report), on the cartridge: a key in the pass's hold
    # (GO8M), then its RAM test paints RAM's crumb (20.1 s, measured), the
    # chip probes after it ANTIC's, GTIA's, POKEY's and the PIA's (32.7 s
    # on the 48K 400/800, 37.4 s on the XL/XE), and test 1's reads the
    # OS's (34.0 s, 38.4 s), each taken back by the result's status
    **{f'crumb-suite{x}': ('diag-cart-8mbit.car', m + GO8M + ['--auto'],
                           [('fn', 60, crumbs(T_GO, 60, ['RAM', 'ANTIC', 'GTIA', 'POKEY',
                                                         'PIA', 'OS']))])
       for x, m in (('', []), ('-xl', XL3))},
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
                  [(4, 'DEAD TEST -- FAULT'), (45, 'FOUND: 400/800  RAM 48K'),
                   ever(r'^ \d\|OS \$E000   unstable', 100), ('out', 'hand-over at', 12),
                   ('out', '!romtrap:', 100), ('out', '!font:', 100)]),
    'go-noD800': ('diag-cart-8mbit.car', ['--nochip', 'D800', '--emptyread', 'noise',
                                          '--romtrap', '--kb', '21:10', *SFONT],
                  [(T_A, 'DEAD TEST -- FAULT'), (45, 'FOUND: 400/800  RAM 48K'),   # (Task 16:
                   # $D800's passes end at its first, the $E000 and $F000 chips' 16 reads
                   # each: the show from 4.09 s, measured)
                   ever(r'^ \d\|OS \$D800   unstable', 100), ('out', 'hand-over at', 12),
                   ('out', '!romtrap:', 100), ('out', '!font:', 100)]),
    'go-xl-romtrap': ('diag-cart-8mbit.car', ['--xl', '--romtrap', '--auto', *SFONT, *GO8M],
                      [(40, 'FOUND: XL/XE  RAM 64K'), (140, 'SPACE/START/]=RUN'),   # (the menu's row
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
                       (45, 'FOUND: 400/800  RAM 48K'), (45, '!FOUND: XL/XE'),
                       ('ev', 12, 60, 0xD301, 0xFE, 'max', 0),
                       ('ev', 12, 60, 0xD301, 0xE3, 'max', 0),
                       ('ev', 12, 60, 0xD301, 0x7F, 'max', 0),
                       ('out', 'hand-over at', 12), ('out', '!romtrap:', 60),
                       ('out', '!font:', 60)]),
    'go-xl-flaky': ('diag-cart-8mbit.car', ['--xl', '--romflaky', 'C000-C0FF:1',
                                            '--kb', '21:10,21:21', '--romtrap', *SFONT],
                    [(4, 'OS XL/XE'), (4, '!OS $F000'), (4, 'BANK 2 $4000-$7FFF  OK'),
                     (4, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'), (45, 'FOUND: XL/XE  RAM 64K'),
                     (45, '!FOUND: 400/800'), ('out', 'hand-over at', 12),
                     ('out', '!romtrap:', 45), ('out', '!font:', 45)]),
    'go-600xl': ('diag-cart-8mbit.car', ['--xl', '--ram', '0x4000', '--romtrap', *SFONT, *GO8M],
                 [(T_AXL, 'OS XL/XE   REV 2'), (T_AXL, 'DEAD TEST -- PASS'),
                  (T_AXL, 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'), (40, 'FOUND: XL/XE  RAM 16K'),
                  (40, '!FOUND: 400/800'), ('out', 'hand-over at', 19),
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
                      (40, 'FOUND: XL/XE'), (40, '!FOUND: 400/800'),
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
                 [(4, 'BANK 2 $4000-$7FFF  BAD'), (4, 'DEAD TEST -- FAULT'), (20, '!FOUND:')]),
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
    # with none, the ROM phase (rid-*, rid8-*, ridx-*)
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
                ('ev', 2 + SA16, 9 + SA16, 0xD200, 47, 'max', 3), (20, '!FOUND:')]),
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
    # every wait counted (the frame kernel's: the frame's top and WAITROW;
    # romid/chips.asm's WAITFR, stage A's FRAMES): VCOUNT stuck at a value
    # no wait looks for (sim.py's --vcountstuck: 0, or 200, above any
    # frame's top) never stops the round, though each frame is drawn wrong
    # (the screen's rows out of place: a line shows where its row's
    # pointer happens to be up). With no RAM the turns go on, on POKEY's
    # timers: ANTIC BAD, and POKEY still OK (timer 1 is timed across
    # WAITFR 2, whose tries are paced by WSYNC: given up, it has still
    # taken about two frames), on to the PIA's. A frame takes ~1,600
    # lines then and row 9's line is up for ~25 of them, so a 0.5 s look
    # catches a line only now and then (measured 2026-11-27: ANTIC BAD at
    # 29.0, 73.5 and 78.0 s; POKEY OK 39.0, 40.5, 88.0; PIA OK once,
    # 48.0): the round going on is proved by each line's words
    # (spoken()), whatever the screen, and the screen is checked only
    # where it has margin, ANTIC BAD (ruling R8). Since 0.16's Task 6 the
    # serial console proves the line too, with no chance in it: ANTIC BAD
    # is on the console by 60 s (console_count()); the looks moved with the
    # console's time (measured 2026-11-28: ANTIC BAD at 76.0 and 77.5 s,
    # with --vcountstuck 200 at 74.5 s too), so the screen's look is by
    # 90 s now. Since the signals' Task 13 (the round 1.6 s longer before
    # the ROM phase) no 0.5 s look catches it at 200 by 130 s (measured;
    # at 0, 80.5 s): wait-vc200-noram has no screen look, the console and
    # the words prove its line. Since the flow-first plan's Task 3 (the
    # crumbs' writes move the turns' timing) none catches it at 0 either
    # by 160 s (measured: looks 0.05 s apart see it at 28.4-33.1 and
    # 80.5-85.0 s, never on a 0.5 s one): wait-vc0-noram has no screen
    # look now, as wait-vc200-noram. Since the flow-first plan's Task 10
    # the turns' lines are on the plain show with VCOUNT stuck (the clock
    # probe's P_FRAME fails: it never reaches 100 from 0, never comes back
    # under 8 from 200), ANTIC drawing the title and the line by itself: so
    # the screen is looked at again, every line readable (plainshow(): no
    # RAM rows over a line from 10 s on) and ANTIC's line spoken as it
    # shows (said()); the RAM screen, the frame kernel's, is scrambled as
    # before. (rid-antic, VCOUNT's top 128, is not touched: its VCOUNT
    # steps and wraps, P_FRAME passes, the kernel show.) With RAM, the results
    # screen as c-antic's, its verdict by 10 s, and the fault spoken
    # ("antic bad") by 25 s; its chip line, caught only now and then, by
    # 25 s (at 3.0, 4.5, 8.0, 9.5 s before Task 8's fix round; at 11.0,
    # 15.5, 22.0 s after it, whose machine test moved stage A's timing).
    'wait-vc0-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--vcountstuck', '0'],
                       [said(chipline('ANTIC', 'BAD'), ['antic', 'bad'], 60),
                        console_count(chipline('ANTIC', 'BAD'), 1, 60), plainshow(10, 90),
                        spoken(['pokey', 'pass'], 90), spoken(['pia', 'pass'], 90)]),
    'wait-vc200-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--vcountstuck', '200'],
                         [said(chipline('ANTIC', 'BAD'), ['antic', 'bad'], 60),
                          console_count(chipline('ANTIC', 'BAD'), 1, 60), plainshow(10, 90),
                          spoken(['pokey', 'pass'], 90), spoken(['pia', 'pass'], 90)]),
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
    # console key, so the dead test waits; stage A calls GTIA bad (R_ROMBAD
    # bit 2) and a key at 20 s hands over (20.01 s). $FF reads as NTSC, so
    # the suite's PAL gate passes and its 8 collision reads decide (R56),
    # the one bus where they do: chipchk (39.79 s) calls GTIA bad, the
    # summary says RAM PASSED  GTIA BAD, never ALL PASSED, and its code is
    # GTIA's (the doom from 40.91 s, then 7 long at AUDF1 96, 42.89-47.69
    # s, measured: the R54 count), never the charge; CHIPBAD is GTIA's bit
    # at the end. No border or speaker assertions: GTIA's writes are lost
    # (the simulator logs no COLBK write). A cover: 0ca65d3 does all this
    'ho-nogtia-xl': ('diag-cart-8mbit.car',
                     XL3 + ['--nogtia', '--kb', '21:20:0.2', '--bss', '0x0800', '--peek', '40-40'],
                     [handed(20, 20.5), rombad(2, 21), notecount(39.8, 51.8, 96, 7),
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

    # the ROM phase (8 Mbit, no RAM anywhere: src/deadtest/romid/): a turn
    # at a time in row 9: its line ~1.5 s, then spoken (the screen off),
    # then the line again ~3 s (the hold); after the last, the tune again
    # (a round: 45.4 s on a 400/800, 51.6 s on an XL/XE, measured 2026-11-27
    # with the words at 15.7 kHz in whole pages of 33 ms; with v0.15's
    # pages of 65 ms the words were up to 0.4 s a round longer: 45.8 and
    # 52.0 s, the times in the comments below, whose windows hold both).
    # Since the signals' Task 13 the round's code is 1.6 s longer before
    # the ROM phase (the quiet after the doom 1.4 s, was 0.41; the closer
    # 1.2 s, was 0.6): every time after the first round's closer is 1.6 s
    # later, 3.2 s in the second round (measured: each line's first look
    # and each bank's entry, the same on both machines). The times in the
    # comments are as measured before it; the checks a window broke or
    # whose press now lands elsewhere (rid-select, rid-hold, ridx-hold,
    # rid-hold-select, rid-hold-option, rid-nopia, rid-pia, ridx-pia-a0,
    # rid-pia-a1-noram, rid-keyword, rid-keyword-0, rid-held-*) moved by
    # that, their presses too. Since the signals' Task 15 bank 1 with no RAM
    # plays one long beep and 1.4 s, then the closer (was a long, 0.2 s, a
    # short, 0.2 s): the ROM phase comes another 0.8 s later each round
    # (measured against Task 14b's build: every line's looks 0.5-1.0 s
    # later in the first round, 1.5 s in the second; the second round's
    # long beep 51.96 -> 52.78 s). Where the RAM rows read bank 1's D0 bad
    # instead (no PIA, --nopia: DDRA the bus's $D3; A1 at 0, $F9), its long
    # and its short beep each have 1.4 s after them now: 2.4 s a round
    # (rid-nopia's lines 2.5 s later, rid-pia-a1-noram's stop 48.61 ->
    # 51.05 s, -xl 54.79 -> 57.23 s). The windows that broke, and those
    # whose press would have landed at a line's edge, moved by that (rid-hold,
    # rid-hold-select, rid-hold-option, rid-nopia, rid-pia, rid-keyword,
    # rid-keyword-0, rid-pia-a1-noram, -xl, -xe); the times in the comments
    # are as before.
    # The first round's lines, a 400/800's: OD8 7.6-9.1 s and, the hold,
    # 9.9-12.9; OE0 13.1 and 15.5-18.5; OF0 18.6 and 21.0-24.0; ANTIC 24.0
    # and 26.6-29.6; GTIA 29.7 and 32.7-35.7; POKEY 35.7 and 38.3-41.3; PIA
    # 41.3-42.8 and 44.0-47.0; the tune's long beep at 49.0, OD8 again at
    # 53.0. An XL/XE's: XC0 7.7 and 10.2-13.2, XD8 13.4, XE0 19.1, XF0 24.8
    # and 27.2-30.2, ANTIC 30.2, GTIA 35.8, POKEY 41.8, PIA 47.4-48.9 and
    # 50.1-53.1. So within 10-45 s: every OS line of the first round (each
    # turn's hold comes after 10 s) and a 400/800's chips; an XL/XE's PIA
    # comes after (ridx-chips).
    # The chips' turns in registers only: the PIA check gives DDRA and
    # DDRB back (the dead: line at the end); ANTIC bad leaves GTIA unjudged
    # (--); SELECT while a line is up (at 19.5 s: OF0's turn; rid-hold-select,
    # at 22.5 s: OF0's hold) starts the tune again (bank 1's long beep, 72:
    # at 21.8 s, 24.8 s; without SELECT, at 49.4 s)
    # (Task 9b, measured on its build, the 0.5 s looks: OD8 11.5-12.5 s, its hold 15.0-17.5;
    # OE0 18.5, 21.5-24.0; OF0 25.0, 28.5-31.0; ANTIC 31.5, 35.0-37.5; GTIA 38.5, 42.5-45.0;
    # POKEY 45.5, 49.0-51.5; the PIA 52.0-53.0, 56.0-58.5; the next round 58.72 s, its long
    # beep 63.39 s: every phrase twice since Task PO, each turn's looks since the three-ways
    # plan's Tasks 4-5, RL's loops; the times in the comments above are as they were)
    'rid-select': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'SELECT:29.5'],   # (OF0's hold)
                   [('ev', 29.5, 35.6, 0xD200, 72, 'min', 1)]),
    # the hold: after a turn's words its line is on the screen again, ~3 s,
    # then the next turn (OD8's: 10.1-13.0 s, the next line, OE0's, from
    # 13.3; the last turn's, the PIA's, 44.4-47.3, then the tune: 49.4;
    # an XL/XE's first, XC0's, 10.3-13.2). In the hold, as while the line
    # waits to be spoken: SELECT starts the tune again (at 22.5 s, OF0's
    # hold: the long beep at 24.8), OPTION turns the screen off while held
    # (22-23.2 s) and the hold still ends at its time (24.1). (Before the
    # hold: OE0's line at 10.2-11.6 s, the tune at 28.4.)
    'rid-hold': ('diag-cart-8mbit.car', ['--ram', '0'],
                 [(15.3, 16.4, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                  (16.9, 17.4, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                  (18.0, 19.9, '!' + line('OS $D800', 'REV A/B, ANY', 'PASS')),
                  (18.0, 19.5, line('OS $E000', 'REV B NTSC', 'PASS')),
                  (56.3, 58.5, chipline('PIA', 'OK')),
                  ('ev', 59.0, 64.5, 0xD200, 72, 'min', 1)]),
    'ridx-hold': ('diag-cart-8mbit.car', ['--ram', '0', '--xl'],
                  [(15.6, 18.0, line('OS $C000', 'REV 2', 'PASS')),     # (Task 9b, measured:
                   (19.5, 21.0, line('OS $D800', 'REV 2', 'PASS'))]),    # XC0's hold 15.5-18.0 s,
    #                                                                      XD8's line from 19.5)
    'rid-hold-select': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'SELECT:24.9'],
                        [('ev', 24.9, 31.0, 0xD200, 72, 'min', 1)]),
    'rid-hold-option': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'OPTION:29.4:1.2'],
                        [(28.8, 29.4, line('OS $F000', 'REV B NTSC', 'PASS')),
                         (29.8, 30.4, '!' + line('OS $F000', 'REV B NTSC', 'PASS')),
                         (30.8, 31.4, line('OS $F000', 'REV B NTSC', 'PASS')),
                         (31.8, 32.9, chipline('ANTIC', 'OK'))]),
    # The plain show (the flow-first plan's Task 10; the POKEY-out plan's
    # Task P1): a turn's line goes on with POKEY's timer or the frame clock
    # out. Its display bank asks the clock probe first (probe.asm's P_FRAME,
    # then P_TIMER): both pass, the kernel show, its time on timers 1+2 and
    # timer 4 its heartbeat, looked at once a frame (KBEAT); either fails,
    # or the heartbeat misses, the plain show in the turn's plain bank
    # (RIDPB_<n>): the title and the line from a display list in ROM, drawn
    # by ANTIC alone, the time counted by the CPU (PS_N1 and PS_N2 outer
    # turns), no RAM rows (plainshow()).
    # POKEY out from 20 s, in the first round's turns (--nopokeyat 20, no
    # RAM: a 400/800's varying bus, an XL/XE's $FF, a 130XE's varying one):
    # every line from 25 s on the plain show and on for 4 s at least
    # (least_on(): an XL/XE's $FF reads IRQST's bits at 1 for ever, the old
    # turn never ended; a varying bus ended it in a frame or two), the PIA's
    # line reached, and the next round comes (rounds(1): the speaker's
    # then). The turn that is up at 20 s (OE0's hold from 18.3 s; on an
    # XL/XE XD8's from 18.5 s) doesn't end at once either: the kernel's
    # heartbeat misses and the hold starts again on the plain show, 3.07 s:
    # still on at 22.5 s (turn_on(); it ended at 23.1 s, measured. With the
    # time read before the heartbeat a varying bus ends it in a frame or
    # two: the plan's mutant).
    **{f'pl-pokeyat{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nopokeyat', '20'],
                          [rounds(1, 120), plainshow(25, 100), least_on(25, 100, 4.0),
                           turn_on(20, 22.5),
                           ever(re.escape(chipline('PIA', 'OK')), 120)])
       for x, m in (('', BUS800), ('-xl', XL3), ('-xe', XE3))},
    # ... and the varying bus over twelve seeds: the turn up at 20 s never
    # ends at once, every later line its time, the PIA's line reached.
    # (The mutant, the time read once before the heartbeat, ends OE0's
    # hold at 20.01 s on seed 2: about one seed in two.)
    **{f'pl-pokeyat-s{n}': ('diag-cart-8mbit.car',
                            BUS800 + ['--ram', '0', '--nopokeyat', '20', '--seed', str(n)],
                            [turn_on(20, 22.5), least_on(25, 100, 4.0),
                             ever(re.escape(chipline('PIA', 'OK')), 100)])
       for n in range(1, 13)},
    # covers: a good machine never drops to the plain show, at 1x, 2x and
    # 4x turbo (ruling R19): every line under the RAM rows, no plain bank
    # entered, the PIA's line reached (on the console with --turbo: the
    # simulator's picture of the kernel's screen is the title row alone
    # there)
    **{f'pl-good{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'] + t,
                       [kernelshow(10, 150, 0 if t else 1),
                        ('out', 'serial: ' + chipline('PIA', 'OK'), 150) if t else
                        ever(re.escape(chipline('PIA', 'OK')), 150)])
       for x, m, t in (('', [], []), ('-xl', XL3, []),
                       ('-turbo2', [], ['--turbo', '2', *NOPICK]),
                       ('-turbo4', [], ['--turbo', '4', *NOPICK]))},
    # ... and on the chip's own line timing (sim.py's --realline: a WSYNC
    # lets the CPU go on at cycle 105, VCOUNT steps at cycle 111: the
    # MiSTer core's antic.vhdl). v0.16.2's P_FRAME read VCOUNT twice right
    # after its line syncs, once before the step and once after it, and
    # failed whenever the first read fell on an odd line: a good machine's
    # lines came on the plain show about every second time (the review of
    # P1, finding 1). It now reads once a try (v0.16.3 waited six NOPs):
    # no plain bank entered in two rounds, the PIA's line reached (on the
    # console: with --realline, as with --turbo, the simulator's picture
    # of the kernel's screen, read row by row from its pointer writes, is
    # the title row alone; RED on v0.16.2: a plain bank entered 33 times)
    **{f'pl-good{x}-real': ('diag-cart-8mbit.car', m + ['--ram', '0', '--realline'],
                            [kernelshow(10, 150, 0), rounds(2, 150),
                             ('out', 'serial: ' + chipline('PIA', 'OK'), 150)])
       for x, m in (('', []), ('-xl', XL3))},
    # ... and with the MiSTer's turbo on that timing (2x, 4x, 8x; fix
    # round 2 of the plain show, finding 1). The core holds the CPU from
    # the second ANTIC cycle after a WSYNC write (antic.vhdl:1695-1698),
    # so with the CPU N times ANTIC N to 2N - 1 CPU cycles run before the
    # wait, and the cycles after it are N to an ANTIC cycle
    # (shared_enable.vhdl): v0.16.3's six NOPs, right for 1x (both reads
    # early in the next line), put a try's two reads at cycles 111.0 to
    # 111.5 and 115 at 2x, the first on the step's own cycle, and at 108
    # to 108.75 and 110 to 110.75 at 4x. P_FRAME now reads VCOUNT once a
    # try, straight after the line syncs (cycle 107 at 1x, 105 to 105.75
    # at 2x and 4x, 106 to 109.5 at 8x): no plain bank entered in two
    # rounds, the PIA's line reached. Covers: v0.16.3's P_FRAME passes
    # them too on this model (a read on cycle 111.0 is after the step
    # here; with the step half a cycle later, tried by hand, its 2x
    # fails and this one's doesn't).
    # The bank rule alone (noplain()), not the picture
    **{f'pl-good{x}-real-turbo{n}': ('diag-cart-8mbit.car',
                                     m + ['--ram', '0', '--realline', '--turbo', str(n), *NOPICK],
                                     [noplain(10, 150), rounds(2, 150),
                                      ('out', 'serial: ' + chipline('PIA', 'OK'), 150)])
       for x, m, n in (('', [], 2), ('', [], 4), ('', [], 8), ('-xl', XL3, 2))},
    # ... and P_FRAME alone at 1x, 2x, 4x, 8x and 16x (the core offers 16x:
    # its Atari800.sv:118; fix round 3 of the plain show, finding 1), from
    # a display bank's own bytes on sim.py's --realline model, NTSC and
    # PAL, starts across the frame: it passes from every start, with a
    # quarter of step 2's count left (pframe_turbo). RED on v0.16.4's
    # P_FRAME, which counted every try: 34 of 256 left at 16x (a try is
    # one line from 4x on, or none at 16x), 56 at 4x, 55 at 8x. Step 2 now
    # counts only the tries where VCOUNT stood: 120 left at 16x. Not the
    # whole flow at 16x (pl-good-real-turbo16, tried): POKEY's probes
    # reject it first (P_POKEY0's RANDOM read 87 CPU cycles after SKCTL
    # 0 is 5.4 POKEY cycles there, 9 wanted; P_TIMER's 256 tries 896 of
    # the count's 1792: their limits stay, ruling R11), so the turns never
    # reach P_FRAME, and the run, 16 times the CPU's steps, stops at
    # sim.py's step limit by 65 s: too slow for a suite.
    'pl-frame-turbo': (None, [], [('fn', 0, pframe_turbo)]),
    # and the frame clock out is still found on it: VCOUNT stuck, the
    # plain show (as pl-vc0)
    'pl-vc0-real': ('diag-cart-8mbit.car', ['--ram', '0', '--vcountstuck', '0', '--realline'],
                    [plainshow(10, 100), rounds(1, 100),
                     ever(re.escape(chipline('PIA', 'OK')), 100)]),
    # the frame clock out, VCOUNT stuck at 0 (P_FRAME fails: it never
    # reaches 100): every line on the plain show, the words still heard
    # (the voice probe's P_LINE times WSYNC on POKEY's 15 kHz clock, not on
    # VCOUNT: call C6), round after round
    # The plain show's rows name only the ways read (rulings T4-2 and T5-2, the
    # three-ways plan's Task 5: a display list for each set of ways, picked at
    # the plain bank's entry; sim.py numbers a plain screen's text rows 0 the
    # title, 1 the line, 2 and 3 the rows): VCOUNT stuck (the clock probe
    # fails: every turn on the plain show), and: no RAM: NO GO (BANK 1) over
    # the three ways' next round and screen off, no go-on way; GTIA out too:
    # no START, SELECT or OPTION; the PIA out (the bad-PIA round's turns, bank
    # 1 proved): no stick; a key held from power-on as well: the console keys
    # alone; POKEY out with the RAM good: POKEY OUT: START/right=GO ON over
    # SELECT/down, OPTION/up, no key; with no RAM: the notice (nothing read).
    # Each FAILs on 07dfbe4's one pair for every line (START/right=GO ON
    # (NEEDS BANK 1) over SELECT/down=TONES  OPTION/up=FLASH)
    **{f'pl-rows-{k}': ('diag-cart-8mbit.car', m + NOPICK,
                        [ever(r'^ 1\|OS \$[0-9A-F]{4} .*\n 2\|' + re.escape(ra) + r' *\n 3\|' + re.escape(rb) + ' *$', t)]
                        + [never(r'^ 1\|OS \$[0-9A-F]{4} .*\n 2\|(?:.*(?:' + no + r')|.*\n 3\|.*(?:' + no + '))', t)])
       for k, m, ra, rb, no, t in (
           ('noram', ['--ram', '0', '--vcountstuck', '0'], K3B1, K3TF, 'GO ON', 40),
           ('nogtia', BUS800 + ['--ram', '0', '--vcountstuck', '0', '--nogtia'], K3B1, 'T/~=TONES  F/~=FLASH',
            'START|SELECT|OPTION', 40),
           ('nopia', ['--nopia', '--vcountstuck', '0'], K3NPGO, 'T/SELECT=TONES  F/OPTION=FLASH', '~', 40),
           ('key-held', ['--nopia', '--vcountstuck', '0', '--kb', '3F:0:999'],
            'START=GO ON  SELECT=TONES  OPTION=FLASH', '', 'SPACE|/|~', 40),
           ('nopokey', XL3 + ['--nopokey'], PLAINGO, K3SO, 'SPACE|  F/', 50),
           ('nopokey-noram', XL3 + ['--nopokey', '--ram', '0'], POKEYOUT, '', 'START|SELECT|OPTION|~', 50))},
    'pl-vc0': ('diag-cart-8mbit.car', ['--ram', '0', '--vcountstuck', '0'],
               [plainshow(10, 220), rounds(2, 220),
                said(chipline('PIA', 'OK'), ['pia', 'pass'], 220)]),
    # ANTIC not there (sim.py's --noantic: no line clock, no picture): the
    # turns still end (counted), round after round, and POKEY is not
    # called bad (its turn times timer 1 against a wait counted by the CPU,
    # not across two frames: p1's call P9); on a varying bus too, each
    # turn its whole time
    'pl-noantic': ('diag-cart-8mbit.car', ['--ram', '0', '--noantic'],
                   [rounds(2, 220), ('out', 'serial: ' + chipline('POKEY', 'OK'), 220),
                    least_on(10, 220, 4.0)]),
    'pl-noantic-noise': ('diag-cart-8mbit.car', BUS800 + ['--ram', '0', '--noantic'],
                         [rounds(2, 220), least_on(10, 220, 4.0)]),
    # timer 4 dead from 20 s (sim.py's --pokeyt4from: the clock probe's
    # P_TIMER fails, or the kernel's heartbeat misses): the plain show from
    # 25 s, and the words still play (P_LINE is on timers 1+2)
    **{f'pl-t4from{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--pokeyt4from', '20'],
                         [plainshow(25, 100),
                          said(chipline('PIA', 'OK'), ['pia', 'pass'], 100)])
       for x, m in (('', []), ('-xl', XL3))},
    # POKEY's own turn on a varying bus (POKEY out from 20 s, before its
    # turn): BAD: NOT THERE on every seed (Task D2), never OK (its turn starts with P_POKEY0 and
    # P_TIMER; RANDOM "changing" and IRQST bit 0 at 0 once passed about one
    # seed in two)
    **{f'pl-pok-noise-s{n}': ('diag-cart-8mbit.car',
                              BUS800 + ['--ram', '0', '--nopokeyat', '20', '--seed', str(n)],
                              [ever(re.escape(pokline(0)), 120),
                               never(re.escape(chipline('POKEY', 'OK')), 120)])
       for n in range(1, 13)},
    # POKEY out: the dead test stays and loops its tests by itself, reading
    # no input (the POKEY-out plan's Task P2; the POKEY-out design, ruling
    # F14: Mike, "when pokey is out the input is triggered by the floating
    # bus ... stop at the dead test and cycle individual tests"; "start or
    # fire can't continue it's always supposed to be a loop delay 3
    # secounds"). The out rule (probe.asm's P_POKEYOUT: P_POKEY0 fails; or
    # it passes and RANDOM is steady, P_TIMER fails and P_TIMER2 fails): a
    # round then is the RAM test, stage A where a page passed, the code on
    # the console speaker with the RAM's line and row 22's notice on screen
    # (spkbank.asm's sq_o), then the ROM phase's turns, RAM good or not,
    # each on the plain show for 1.54 s and 3.07 s (the plain bank's pl_o),
    # then the next round; with bank 1 not proved no input read (pl_os: no
    # look; spk_k's P_POKEYOUT, sq_ko), with it proved the turns' looks take
    # START and right, SELECT and down, OPTION and up (the three-ways plan's
    # Task 5; an XL/XE's bus: 8 ms a look more, P_TIMER2's 256 tries: 0.1 s a
    # turn, measured: the chips' turns 4.82 s, 4.73 before).
    # pk-out, -xl, -xe (the RAM good; a 400/800's default bus, $D2; an
    # XL/XE's $FF; a 130XE's varying one): no hand-over in 150 s, every
    # turn's line in order on the plain show with its ways' rows, each 4.5 to
    # 5.0 s, at its measured time, two rounds and more (outcycle()); while
    # the code plays, SPKLINE, RAM PASS and the notice.
    # Since the flow-first plan's Task 11 (call C16, review I4) the code
    # plays with the results page on screen (the console bank builds it in
    # the good page, conbank.asm's PGB; the speaker's bank shows it,
    # spkbank.asm's sq_scr): at T_PG (1 s into the speaker's round, on the
    # 0.5 s looks: SPKBK from 2.07 s on a 400/800, 2.96 s on XL3,
    # measured) the title, DEAD TEST -- FAULT, SPKLINE, RAM PASS, stage A's
    # OS row and chips row, and row 22's keys (since Mike's ruling F14-2
    # START=GO ON: the keyboard never read, START, fire or the stick go on
    # between the code's beeps; F14's notice before it, now the turns' alone).
    # never(): no kernel show (ZERO PAGE) and never a pass (before the page
    # it was never 'DEAD TEST -- ' at all: the page's verdict is FAULT)
    **{f'pk-out{x}': ('diag-cart-8mbit.car', m + ['--nopokey'],
                      [('out', '!hand-over at', 150), rounds(2, 150), outcycle(c, 150, notice=PLAINGO),
                       (tp - 0.5, tp, 'DEAD TEST -- FAULT'), (tp - 0.5, tp, SPKLINE),
                       (tp - 0.5, tp, 'RAM PASS'), (tp - 0.5, tp, CHIPSPOUT),
                       (tp - 0.5, tp, osl), (tp - 0.5, tp, STARTKEY),
                       (9, SPKLINE), (9, 'RAM PASS'), (9, STARTKEY),
                       never(r'DEAD TEST -- PASS|ZERO PAGE ', 150)])
       for x, m, c, tp, osl in (('', [], OUT800, T_PG, 'OS $F000   REV B NTSC'),
                                ('-xl', XL3, OUTXL, T_PGXL, 'OS XL/XE   REV 3'),
                                ('-xe', XE3, OUTXE, T_PGXL, 'OS XL/XE   REV 3'))},
    # the go bank (the bank-budget study's BB2: one bank for the seven ROM
    # turns' first steps, the turn's number in A): each ROM turn, with no
    # RAM, enters its own first bank straight from the go bank, after the
    # turn before it and before its own line (go_hands(); a 400/800's
    # varying bus, an XL/XE; t1 from the turn's phrase: measured, OD8's
    # line from 10.01 s, XC0's 10.21 s, a turn 5.5-5.8 s)
    **{f'go-{t}': ('diag-cart-8mbit.car', m + ['--ram', '0'], [go_hands(t, prev, t1)])
       for m, ts in ((BUS800, ('OD8', 'OE0', 'OF0')), (XL3, ('XC0', 'XD8', 'XE0', 'XF0')))
       for t, prev, t1 in zip(ts, (None,) + ts, (13, 20, 27.5, 34.5))},   # (Task 9b: a turn
    # 7.0 s since Task PO's speaker passes and the looks; OE0's first bank 17.77 s, XC0's
    # display 12.03 s, measured: the lines from 11.5 s and 12.5 s, 7.0 s apart)
    # with no RAM (a 400/800's varying bus; an XL/XE; a 130XE): the same
    # cycle, the RAM's line NO RAM; with bank 2 D4 bad its line
    **{f'pk-noram{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nopokey'],
                        [('out', '!hand-over at', 150), rounds(2, 150), outcycle(c, 150),
                         (9, SPKLINE), (9, 'NO RAM'), (9, POKEYOUT), plainshow(10, 150)])
       for x, m, c in (('', BUS800, NORAM800), ('-xl', XL3, NORAMXL), ('-xe', XE3, NORAMXE))},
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
    # (the cycle's length, measured: 57.64, 67.96, 66.19 s; BASE: round after
    # round, no hand-over by 150 s). With no RAM the loop stays (R31)
    **{f'pk-out-allheld{x}': ('diag-cart-8mbit.car', m + ['--nopokey'] + ALLHELD,
                              [('out', '!hand-over at', 150), rounds(2, 150),
                               outcycle(c, 150), (9, POKEYOUT)] if 'noram' in x else
                              [handed(c[2] - 0.3, c[2] + 0.3), ever(re.escape(chipline('PIA', 'OK')), c[2]),
                               (9, '!=GO ON'), ever(r'HELD: STK1 STK2$', 9.5)])   # (both sticks
       # held, Task 9b: no way left, no row 22; HELD: STK1 STK2, measured)
       for x, m, c in (('', [], HELD800), ('-xl', XL3, HELDXL), ('-xe', XE3, HELDXE),
                       ('-noram', BUS800 + ['--ram', '0'], HELDNR800),
                       ('-xl-noram', XL3 + ['--ram', '0'], HELDNRXL))},
    # START at 30 s, in a turn (the plain show: the three-ways plan's Task 5:
    # with bank 1 proved its looks take START and right, SELECT and down,
    # OPTION and up, the keyboard never read; before, F14's: no input read
    # there, a press went on only between the code's beeps, pog-*): the
    # hand-over while it is held (a look every 0.38 s; in its words, between
    # two: spkbank2.asm's sw_s); the turn's rows name
    # the ways while it waits (PLAINGO). RED on 5b3d99a (no hand-over).
    **{f'pk-out-start{x}': ('diag-cart-8mbit.car', m + ['--nopokey', '--con', 'START:30:1.6'],
                            [handed(30, 31.7), ever(re.escape(PLAINGO), 30)])
       for x, m in (('', []), ('-xl', XL3))},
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
                                never('##menu#', 140), suitebss(140, {'INOK': 0x06})])
       for b, bus, ts in (('800', BUS800, 30), ('xe', XE3, 62)) for n in range(1, 4)},
    # a 400/800's varying bus (BUS800), three seeds: as pk-out
    **{f'pk-out-noise-s{n}': ('diag-cart-8mbit.car', BUS800 + ['--nopokey', '--seed', str(n)],
                              [('out', '!hand-over at', 150), rounds(2, 150),
                               outcycle(OUT800N, 150, notice=PLAINGO), (9, 'RAM PASS'), (9, STARTKEY)])
       for n in range(1, 4)},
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
    **{f'pk-t2dead{x}-noram': ('diag-cart-8mbit.car', m + ['--ram', '0', '--pokeyt2dead'],
                               [plainshow(15, 120), ever(re.escape(chipline('PIA', 'OK')), 120),
                                rounds(1, 120)])
       for x, m in (('', []), ('-xl', XL3))},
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
                    [said(chipline('PIA', 'OK'), ['pia', 'pass'], 260), rounds(2, 260)]),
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
                               (9, SPKLINE), ever('RAM PASS', 12),
                               ever(re.escape(PLAINGO), 120)]),      # (its turns' row 22: Task 5)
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
                      ever(re.escape(PLAINGO), 120),
                      ever(re.escape(chipline('PIA', 'OK')), 120)]),
    # (with START at 40 s: before Task 11 the pass stayed up to it, DEAD
    # TEST -- PASS at 30-36 s, and the press's refused hand-over began the
    # next round by 45 s; now the heartbeat ends the hold at 6 s, and START
    # at 40 s meets POKEY out's round's turns, which take it since the
    # three-ways plan's Task 5 (bank 1 proved; before, they read no input):
    # never a pass from 9 s, the hand-over at the press
    'pk-late-pass-xl': ('diag-cart-8mbit.car', XL3 + ['--nopokeyat', '6', '--con', 'START:40:1.6'],
                        [handed(40, 41.7),
                         (8.5, 40, '!DEAD TEST -- PASS'), ever(re.escape(PLAINGO), 40)]),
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
           ('noram', ['--ram', '0'], 70,
            [['bank', 'd1', 'no_ram']] + [[x, 'pass'] for x in ('d', 'e', 'f', 'antic', 'gtia',
                                                                'pokey', 'pia')]),
           ('noram-xl', XL3 + ['--ram', '0'], 70,
            [['bank', 'd1', 'no_ram']] + [[x, 'pass'] for x in ('c', 'd', 'e', 'f', 'antic',
                                                                'gtia', 'pokey', 'pia')]),
           ('fault', ['--stuck', '4000-8000:4:0'], 25, [['bank', 'd2', 'bit', 'd3', 'bad']]),
           ('pass', [], 20, [['dead_test', 'pass']]),
           ('nopia', ['--nopia'] + NOPICK, 75, [['pia', 'bad']]),    # (NOPICK: nopress-nopia's)
           ('nopia-noram', ['--nopia', '--ram', '0'], 60, [['bank', 'd1', 'bad'], ['pia', 'bad']]),
           ('ov', ['--gtiadead', '--pokeydead'], 30, [['check_supply'], ['gtia', 'bad']]))},
    # POKEY out with no RAM (a 400/800's varying bus, an XL's $FF): the
    # words on the speaker alone (POKEY's voice probe fails, the out rule
    # says out, P_WSYNC passes: spkbank2.asm, romid/turn.asm's rd_v; each
    # POKEY word skipped at its start, speak.asm's WSTART: Task PO): the
    # PIA's turn's line, the round's last, spoken (before Task 12 a POKEY-out
    # turn had no words)
    **{f'wd-nopokey{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nopokey'],
                          [twopass(260, phrases=[['pia', 'pass']], n=200, pokey=False)])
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
    # GTIA out with no RAM on a varying bus (a 400/800's, a 130XE's): CONSOL
    # and TRIG0 read START and fire down at random, which stopped every word
    # (and rd_v's look before a phrase skipped most): now GTIA's own line
    # is spoken whole; and since the flow-first plan's Task 13 the round
    # comes to its turns (the tune read SELECT down at random and started
    # again: a known gap until then)
    **{f'wd-nogtia-words{x}': ('diag-cart-8mbit.car', m + ['--ram', '0', '--nogtia'],
                               [said(chipline('GTIA', 'BAD'), ['gtia', 'bad'], 260)])
       for x, m in (('', BUS800), ('-xe', XE3))},
    # P_WSYNC, the speaker's voice probe with POKEY out, at the MiSTer's
    # turbo on the chip's line timing (the review of Task 12, I1; R19:
    # Mike's 2x, and 4x): alone from every bank's own bytes, a good ANTIC
    # passes from starts across the frame's end at 1x, 2x and 4x, and no
    # ANTIC or VCOUNT stuck fails it (pwsync_turbo). RED on 33c3848: at 4x
    # its first two line syncs were one now and then (two reads on one
    # line), and the frame's end arm read past VCOUNT's step at 111
    'wd-wsync-turbo': (None, [], [('fn', 0, pwsync_turbo)]),
    # ... and in the flow: POKEY out, no RAM, --realline at 2x and 4x: the
    # code's end's phrase and every line of the round spoken (turnwords:
    # each turn a word; the speaker alone). RED at 4x on 33c3848 (XL3:
    # XD8's line unspoken; the 400/800's fixed bus: the code's end and
    # three lines; BUS800: about half); covers at 2x. The round's turns are
    # over by t1 (measured: 2x 31.2 s on a 400/800, 35.2 s on XL3; 4x 20.7
    # s, 23.2 s), the code's end's phrase by t1 / 2 (6.6 s, 4.3 s)
    **{f'wd-turns{x}-t{n}': ('diag-cart-8mbit.car',
                             m + ['--ram', '0', '--nopokey', '--realline', '--turbo', str(n)],
                             [spoken(['check_supply', 'bank', 'd1', 'no_ram'], t1 / 2),
                              turnwords(k, t1)])
       for x, m, k in (('', [], 7), ('-800', BUS800, 7), ('-xl', XL3, 8))
       for n, t1 in ((2, 40), (4, 30))},
    # ... and its fail side (covers: no check had it): POKEY out with no
    # ANTIC (WSYNC returns at once, VCOUNT reads the bus) or VCOUNT stuck:
    # no word at all, and every turn comes (rd_vs: no line sync, the hold;
    # SPKBK2: no words at the code's end, the turns): the round's turns over
    # by 60 s (measured: 42.3 s with no RAM, 52.3 s with RAM, 48.7 s on XL3)
    **{f'wd-{c}{x}': ('diag-cart-8mbit.car', m + ['--nopokey', flag],
                      [nowords(60), turnwords(k, 60, False)])
       for c, flag in (('noantic', '--noantic'), ('vc0', '--vcountstuck=0'))
       for x, m, k in (('', ['--ram', '0'], 7), ('-ram', [], 7), ('-xl', XL3 + ['--ram', '0'], 8))},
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
    'in-nogtia-plain': ('diag-cart-8mbit.car', BUS800 + ['--ram', '0', '--nogtia', '--noantic'],
                        [least_on(10, 260, 4.0)]),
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
                                 [rounds(2, 260), least_on(10, 260, 4.0)])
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
    # In the bad-PIA round's turns (the PIA's A0 stuck, bank 1 proved: the
    # turns from about 7.1 s), SELECT bouncing for 50 ms from 9 s (sim.py's
    # --conbounce: each CONSOL read the line the other way; a frame's first
    # rdisp read down, its second up): the round again (DEADBK), never the
    # hand-over (86fa147: GOON, the hand-over at 9.03 s on a 400/800).
    # Since the three-ways plan's Task 5 the reader (romid/rkeys.asm) reads
    # CONSOL once a frame, after the kernel's P_GTIA's nine reads, so the
    # bounce's other phase (--conbounce's UP: up at the first read) is the
    # one whose tenth read, the reader's, is down: the round again by 9.2 s
    # from that one read; a reader that looked again would find it up and
    # take neither way or the wrong one.
    # (OPTION's bounce can't show it: its second look was the read after
    # next, down again; a release between the reads is static_inputs' case)
    **{f'in-bounce-select{x}': ('diag-cart-8mbit.car',
                                m + ['--piaa0', '0', '--conbounce', 'SELECT:9:50:UP'] + NOPICK,
                                [('out', '!hand-over at', 20), rounds(1, 9.2)])
       for x, m in (('', []), ('-xl', XL3))},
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
    'nr-up': ('diag-cart-8mbit.car', ['--ram', '0', '--joy', 'UP:29.4:1.2'],        # option's times,
              [(28.8, 29.4, line('OS $F000', 'REV B NTSC', 'PASS')),               # Task 9b)
               (29.8, 30.4, '!' + line('OS $F000', 'REV B NTSC', 'PASS')),
               (30.8, 31.4, line('OS $F000', 'REV B NTSC', 'PASS')),
               (31.8, 32.9, chipline('ANTIC', 'OK'))]),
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
    'spk-nopokey-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--nopokey'],
                          [(15, SPKLINE), (15, POKEYOUT), toggles(2, 15, 200),
                           toggles(45, 60, 200), ever(r'OS \$D800 ', 60),
                           ('out', '!hand-over', 60)]),
    # a bus that reads $FF (an XL/XE's pull-ups; --emptyread ff on a
    # 400/800): RANDOM's $FF passes P_POKEY0, and P_TIMER fails (IRQST bit 2
    # never falls): out by the out rule's second way (RANDOM steady, no
    # timer). (A 400/800 whose bus reads $FF is taken for an XL/XE by the
    # machine test: its OS lines are the XL/XE's four)
    'spk-nopokey-xl': ('diag-cart-8mbit.car', ['--xl', '--ram', '0', '--nopokey'],
                       [(15, SPKLINE), (15, POKEYOUT), ever(r'OS \$C000 ', 30)]),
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
    # (Task 16: stage A's 16 reads a chip end it SA16 (SA16XL) later: the
    # console bank at 4.73 s and 6.14 s, the show bank's probes from 5.08 s
    # and 6.40 s, measured: T so much later, between them)
    # ... and with no RAM: the speaker's code (no RAM and POKEY bad, two
    # parts: over-voltage's verdict over its line), then, since the
    # specific-diagnoses plan's Task D2, the ROM phase's turns after it
    # (spkbank.asm's spk_end: no RAM anywhere, as POKEY out; before, the
    # speaker played round after round and no line came), from 11 s on the
    # plain show (the clock probe's P_TIMER fails), POKEY's line naming
    # the part (pd-t4-noram hears it), then the next round (52.9 s)
    'spk-t4dead-noram': ('diag-cart-8mbit.car', ['--ram', '0', '--pokeyt4dead'],
                         [(4, SPKLINE), toggles(2, 10.5, 200), plainshow(11, 52),
                          exact(pokline(8), 50), rounds(1, 66)]),   # (Task 9b: the next round
    # at 63.55 s, measured: the turns' phrases on the speaker too, Task PO, and the looks)
    # a dead POKEY on a real 800 reads a varying bus: never a pass by
    # chance, over five seeds of the noise: POKEY out's round each time,
    # no hand-over
    **{f'spk-nopokey-noise-s{n}': ('diag-cart-8mbit.car',
                                   ['--ram', '0', '--nopokey', '--emptyread', 'noise',
                                    '--seed', str(n)],
                                   [(15, SPKLINE), (15, POKEYOUT), ever(r'OS \$D800 ', 30),
                                    ('out', '!hand-over at', 30)])
       for n in range(1, 6)},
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
    # FX2 (D3 Task 5; ruling R42, interim until phase 1's P_PIA) checked the
    # PIA at the hand-over and turned every press back with it bad, even a
    # select fault with good RAM: the RAM test's results were kept in the
    # PIA (DDRA, DDRB), so with it out on a random bus (a real 800's; the
    # core's 400/800 and 130XE settings: sim.py's --nopia with BUS800 or
    # XE3) "RAM passed" and START read by chance, and Mike's MiSTer run
    # (overvolt.flt: the PIA and GTIA out, RAM bit 3 stuck, $E000 flaky)
    # went on to the suite with bad RAM (v0.16). Since the flow-first
    # plan's Task 8 (C11, R31) the gate is gone: a round with the PIA bad
    # keeps nothing in it (NOPIABK: bank 1 by S alone, sbns's, which no
    # PIA read touches), so a fresh key goes on exactly when this round's
    # RAM test proved bank 1. 12 seeds each, START held 3-13 s and four keys
    # (KEYS4): the RAM good, on at START (NOPIABK's results 1.03-4.64 s since
    # the flow-first plan's Task 9, 1.03-7.04 s since task MR's 6 s hold,
    # ruling MR-3, so START from 3 s is in them; its turns after them:
    # START was at 5 s, which on the 130XE fell on XC0's line's first
    # frame, a key held from
    # before the line, so never fresh there; NOPICK: sim.py's START at 1 s
    # would go on first); bad (bank 1's D4) or none, never. (No XL3 twin, here or in go-nopia-pass and go-overvolt: the XL's
    # bad-PIA round is np-out-xl's, np-a1-*-xl's and np-a1-real-key-xl's)
    # ... and a press inside a line (the fix round's m2): START 1 s into the
    # round's first line (OD8's on BUS800, XC0's on XE3), seed 1: on
    **{f'go-nopia-noise-{m}-line': ('diag-cart-8mbit.car',
                                    bus + ['--nopia', '--seed', '1', '--con', f'START:{t}:1']
                                    + NOPICK,
                                    [handed(t, t + 0.5), ('fn', t, inbank(t, sym))])
       for m, bus, t, sym in (('800', BUS800, T_TURN, 'RIDTB_OD8'),
                              ('xe', XE3, T_TURNXL, 'RIDTB_XC0'))},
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
    # POKEY out and another part (F14). With a RAM page that
    # passed (the flow-first plan's Task 11: the results page, conbank.asm's
    # PGB) the verdict is the first line under the title all round, over
    # SPKLINE and the RAM's line, row 22's notice at the bottom (sim.py
    # numbers a display list's text lines, not its rows: 1, 2, 3); then the
    # turns. GTIA out with it (the RAM good: stage A's bits; RAM PASS), the
    # RAM bad with it (bank 1's D4, the zero page in it: POKEY and the RAM
    # are two; the page in bank 2's), and bank 2's D4 (the RAM passed: its
    # line the bit's). (Before Task 11 these had no page: the verdict's
    # screen first, then the RAM's from the code's first pause; that
    # sequence is now the no-RAM round's: -noram below.) Since the
    # flow-first plan's Task 12 (F7) the code's end speaks, on the speaker
    # alone: "check the power supply" first, then the fault (stage A's
    # lowest part: gtia bad; the zero page; bank 2's bit 4), measured: 19.2
    # s, 15.0 s and 17.0 s (XL) in (before, no word: nowords). With GTIA
    # out too the speaker is out with it (CONSOL is GTIA's): the words play
    # to no output (sim.py logs no CONSOL write: twopass with n 0). Since
    # Task PO each phrase's POKEY pass is skipped word by word (POKEY out)
    # and the speaker's plays. Row 22 since Mike's ruling F14-2: START=GO ON
    # with bank 1 proved, F14's notice with it bad (the zero page: nothing
    # goes on, nothing read: conbank.asm's KEYPICK)
    **{f'ov-pokeyout-{k}{t}': ('diag-cart-8mbit.car', m + ['--nopokey'] + f,
                               [ever(r'^ 1\|' + re.escape(MANYLINE) + r'\n 2\|' + re.escape(SPKLINE)
                                     + r'\n 3\|' + re.escape(line) + r'\n', 6 + d),
                                (6 + d, POKEYOUT if k == 'ram' else '|~=GO ON\n' if k == 'gtia'
                                 else STARTKEY),        # (GTIA out too: the stick's ways alone,
                                #                         ruling T4-2: rows 22-23 since Task 4)
                                never(r'^ 1\|' + re.escape(SPKLINE), 30),
                                twopass(30, phrases=[['check_supply'], said_],
                                        n=0 if k == 'gtia' else 200, pokey=False),
                                plainshow(20, 30)])
       for k, f, line, said_ in (('gtia', ['--nogtia'], 'RAM PASS', ['gtia', 'bad']),
                                 ('ram', ['--stuck', '1:5:0'], 'RAM: ZERO PAGE BAD',
                                  ['zero_page', 'bad']),
                                 ('b2d4', ['--stuck', '2:5:0'], 'RAM: BANK 2 BAD, BIT 4',
                                  ['bank', 'd2', 'bit', 'd4', 'bad']))
       for t, m, d in (('-800', BUS800, SA16), ('-xl', XL3, SA16XL))},   # (+ d: Task 16's stage A)
    # ... with no RAM at all (POKEY out and no RAM: two parts; no page):
    # the verdict's screen is the loop's first (the verdict over SPKLINE,
    # row 22's notice, no RAM line) while the code plays; then, from the
    # code's first pause, the RAM's screen (its line, no verdict), and the
    # turns from the second pause (Task 11; before, after the third); since
    # Task 12 the words first there, on the speaker alone: "check the power
    # supply", "bank one no ram" (8.9 s on a 400/800, 9.1 s on the XL,
    # measured), then the turns, each line spoken too
    **{f'ov-pokeyout-noram{t}': ('diag-cart-8mbit.car', m + ['--nopokey', '--ram', '0'],
                                 [after(r'^ 1\|' + re.escape(MANYLINE) + r'\n 2\|' + re.escape(SPKLINE)
                                        + r'\n 3\|' + re.escape(POKEYOUT),
                                        r'^ 1\|' + re.escape(SPKLINE) + r'\n 2\|NO RAM'
                                        + r'\n 3\|' + re.escape(POKEYOUT), 30),
                                  never(r'\|MANY FAULTS.*\n(?:.*\n)*.*\|NO RAM', 30),
                                  twopass(30, phrases=[['check_supply'], ['bank', 'd1', 'no_ram']],
                                          n=200, pokey=False),
                                  plainshow(20, 30)])
       for t, m in (('-800', BUS800), ('-xl', XL3))},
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
            [ever(turnkeys(K3B1), 45)]),
           ('-hole', ['--hole', '0000-4000'], 'BANK 1 $0000-$3FFF  NO RAM',
            'BANK 2 $4000-$7FFF  OK', 'BANK 3 $8000-$9FFF  OK', []))},
    **{f'keys-b1bad-noram{t}': ('diag-cart-8mbit.car', m + ['--ram', '0'],
                                [ever(keysrow(K3NORAM), 6), ever(turnkeys(K3NORAM), 45),
                                 never(keysrow(K3B1), 45)])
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
                     [handed(20, 20.5), (45, 'FOUND: XL/XE'), (122 + T1XXL, 'TEST 1 PASS')]),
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
                             [handed(T_NP, T_NP + 0.5), (T_NP + 40, 'FOUND: ? (PIA BAD)')])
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
                             (k + 40, 'FOUND: ? (PIA BAD)')])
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
                            spoken(['pia', 'bad'], e, at),
                            notes(at, round(pc + 1 + sig_span(26, 'dead'), 2),
                                  sig_notes(26, 'dead'))]
                           + [('ev', at, e, 0xD200, sig_audf(f'charge.{k}'), 'max', 0)
                              for k in (1, 2)]
                           + [('out', '!hand-over at', e)])
       for t, m, at, lg, pc, e, d in (
           ('-800', [], 17.4 + SA16, f'{5 + SA16:.3f}', 53.4 + SA16, 70 + SA16, SA16),
           ('-xl', XL3, 18.15 + SA16XL, f'{6 + SA16XL:.3f}', 59.4 + SA16XL, 73 + SA16XL, SA16XL))},
    **{f'go-pia-late-key{t}': ('diag-cart-8mbit.car',
                               m + ['--piaa0', '1', '--piaaat', lg, '--kb', f'21:{at + 4}:0.2'],
                               [(at, at + 4, 'DEAD TEST -- FAULT'), handed(at + 4, at + 4.5),
                                (at + 45, 'FOUND: ? (PIA BAD)')])
       for t, m, at, lg in (('-800', [], 5.0, '5'), ('-xl', XL3, 6.0, '6'))},
    # (the -key twins since the flow-first plan's Task 13: the pass's hold
    # asks the PIA every frame, tick's P_PIAF, so the fault is met where it
    # starts, 5.00 s and 6.00 s, measured, and the rest of the round is
    # NOPIABK's, ruling I-N1: its results, DEAD TEST -- FAULT, hold 6 s, and a
    # key 4 s in goes on; before, the next round's probe met it, 17.4 s and
    # 18.15 s)
    # each turn's line spoken after it (romid/rspeak.asm: its region's
    # letter or its chip, then its result; the screen off meanwhile, as for
    # every word): the word player's middle level (AUDC1 = $18, only a word
    # bank writes it; the simulator logs a write that changes the register)
    # through the turns, not only in v0.15's fault phrase (14-47 s, the
    # first round from OE0's words to the PIA's: 10811 writes measured at
    # 15.7 kHz, 10918 with Kokoro's words (task HW: 16.92-46.43 s), 8053
    # with them pinned for the speaker (the flow-first plan's Task 12: the
    # faint stretches held at 7, so fewer changes to 8), the count nine
    # tenths of that; at 7.85 kHz, 9288e21, 7341;
    # 9283799, with the fault phrase alone, 3094 there). And no click
    # (quiet(): 9288e21's player stepped from off to the middle and back
    # at every word). Task PO: each line on POKEY, then on the speaker, so
    # the same turns' POKEY words reach 56 s (OE0's 19.61 s to the PIA's
    # 54.56 s, measured; 5,600 writes by 47 s).
    # A key during a word (43.5 s: the PIA's, the last turn's, 42.8-44.0;
    # 45.1 s, in 44.4-45.6, since the signals' Task 13; 45.9 s since Kokoro)
    # starts the turns again from the first (OD8 at once, 43.7-45.1 s, not
    # after the tune: 53.4 s; then the round goes on: OE0 at 49.3) and never
    # goes on; without it, no OD8 line then (rid-keyword-0; before the hold
    # 43.5 s was in GTIA's line, where START does nothing: no OD8 either).
    # A keyboard key (the A key, no SHIFT) since the flow-first plan's Task
    # 12: only it stops a word (C7, Mike's F2), START and fire no longer
    # (wd-start-noskip)
    # Which words a line is spoken with, in order: said() on the rid-*,
    # rid8-* and ridx-* checks (every result's word and every first word)
    'rid-speak': ('diag-cart-8mbit.car', ['--ram', '0'],
                  [('ev', 14, 56, 0xD201, 0x18, 'min', 7200), quiet(2, 56)]),
    # (Task 9b: the PIA's words now pia 53.42 s, pass 54.07 s on POKEY, measured: the key in
    # its first, 53.6 s; OE0's line after a turn 7.0 s long, Task PO's passes)
    'rid-keyword': ('diag-cart-8mbit.car', ['--ram', '0', '--kb', '21:53.6'],
                    [(53.6, 55.1, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                     (60.0, 62.5, line('OS $E000', 'REV B NTSC', 'PASS')), (90, '!FOUND:'),
                     quiet(2, 52.4)]),
    'rid-keyword-0': ('diag-cart-8mbit.car', ['--ram', '0'],
                      [(53.6, 55.1, '!' + line('OS $D800', 'REV A/B, ANY', 'PASS')),
                       (52.0, 53.5, chipline('PIA', 'OK'))]),
    # a key, fire or START held from 9 s (OD8's line ends at 9.04 s; 10.6
    # s and 10.64 s since the signals' Task 13): every
    # phrase skipped (rd_h: no word, which it would stop, and the turns not
    # started again), each line just staying for the hold's 3 s (4.5 s in
    # all: OD8 7.6-12.0 s, OE0 12.3-16.7, OF0 17.0-21.4, ANTIC 21.5-25.9,
    # GTIA 26.1-30.5, POKEY 30.7-35.1, PIA 35.2-39.6), so the turns go on:
    # each line still up in its last second and a half (HELD: where, before
    # the hold, with every line 1.5 s, another line or the tune was), the
    # second round's first line (43.9-48.3 s), and no word: the second
    # round's fault phrase is cut at its first samples, still at level 0
    # (nolevel(): no volume-only level above EDGE from 9.1 to 48.5 s;
    # 9288e21's player wrote the middle, $18, once there; held, fc01e2d's
    # ROM phase stayed on OD8)
    'rid-held-key': ('diag-cart-8mbit.car', ['--ram', '0', '--kb', '3F:10.6:999'], HELD),
    # START or fire held so (the flow-first plan's Task 12: they stop no word,
    # C7, Mike's F2, and a turn's phrase waits only on a key without SHIFT):
    # nothing changes, every line spoken at its time as with nothing held
    # (measured: the same words at the same hundredths, OD8's d at 11.28 s
    # to the PIA's pass at 45.96 s); no hand-over (no RAM). (Before, HELD:
    # every phrase skipped)
    **{f'rid-held-{k}': ('diag-cart-8mbit.car', ['--ram', '0', o, f'{v}:10.6:999'],
                         [spoken(['d', 'pass', 'e', 'pass', 'f', 'pass', 'antic', 'pass', 'gtia',
                                  'pass', 'pokey', 'pass', 'pia', 'pass'], 56, 10.7),
                          firstword_at('d', 12.90, 10.7), firstword_at('pia', 53.42, 50),
                          # (Task 9b: as rid-chips', measured: d 12.90 s, pia 53.42 s)
                          ('out', '!hand-over at', 60)])
       for k, o, v in (('fire', '--joy', 'FIRE'), ('start', '--con', 'START'))},

    # the 400/800's OS chips, a turn each before the other chips' (OD8, OE0,
    # OF0: romid/logic.asm, tools/mkrread.py): each chip named by its two
    # CRC-8s; a replacement NOT ATARI; a chip of the other socket SWAP; an
    # Atari chip whose other socket holds another set's WRONG SET; a damaged
    # one UNKNOWN; a pulled one NOT THERE; a bit that never changes BAD BIT n;
    # one that reads differently twice UNSTABLE.
    # (a 400/800 by the machine test: never an XL/XE turn, so never an OS
    # $C000 line)
    'rid8-bntsc': ('diag-cart-8mbit.car', ['--ram', '0'],
                   [(10, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                    (10, 45, line('OS $E000', 'REV B NTSC', 'PASS')),
                    (10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                    (45, '!OS $C000'),
                    said(line('OS $D800', 'REV A/B, ANY', 'PASS'), ['d', 'pass']),
                    said(line('OS $E000', 'REV B NTSC', 'PASS'), ['e', 'pass']),
                    said(line('OS $F000', 'REV B NTSC', 'PASS'), ['f', 'pass'])]),
    'rid8-apal': ('diag-cart-8mbit.car', ['--ram', '0', '--osrom', '@72B3FED4'],
                  [(10, 45, line('OS $E000', 'REV A PAL', 'PASS'))]),
    'rid8-osn': ('diag-cart-8mbit.car', ['--ram', '0', '--osrom', '@6B787243'],
                 [(10, 45, line('OS $D800', 'FASTCHIP', 'NOT ATARI')),
                  (10, 45, line('OS $E000', 'NEWELL OSN 6.01', 'NOT ATARI')),
                  said(line('OS $D800', 'FASTCHIP', 'NOT ATARI'), ['d', 'not_atari'])]),
    'rid8-bfix': ('diag-cart-8mbit.car', ['--ram', '0', '--osrom', '@F28BC97D'],
                  [(10, 45, line('OS $E000', 'UNKNOWN')), (10, 45, line('OS $F000', 'UNKNOWN'))]),
    'rid8-swap': ('diag-cart-8mbit.car', ['--ram', '0', '--swapchips'],
                  [(10, 45, 'OS $E000   SWAP: $F000 CHIP REV B NTSC'),
                   (10, 45, 'OS $F000   SWAP: $E000 CHIP REV B NTSC'),
                   said('OS $E000   SWAP: $F000 CHIP REV B NTSC', ['e', 'swap'])]),
    'rid8-stuck': ('diag-cart-8mbit.car', ['--ram', '0', '--romstuck', 'E000-F000:4:0'],
                   [(10, 45, line('OS $E000', 'BAD BIT 3')),
                    said(line('OS $E000', 'BAD BIT 3'), ['e', 'bad', 'bit', 'd3'])]),
    # (a bit stuck at 1: the AND's lowest bit never 0, past bit 0)
    'rid8-stuck1': ('diag-cart-8mbit.car', ['--ram', '0', '--romstuck', 'E000-F000:5:1'],
                    [(10, 45, line('OS $E000', 'BAD BIT 4'))]),
    'rid8-blank': ('diag-cart-8mbit.car', ['--ram', '0', '--romfill', 'F000-10000:FF'],
                   [(10, 45, line('OS $F000', 'BAD BIT 0'))]),
    'rid8-flaky': ('diag-cart-8mbit.car', ['--ram', '0', '--romflaky', 'E000-F000:3'],
                   [(10, 45, line('OS $E000', 'UNSTABLE')),
                    said(line('OS $E000', 'UNSTABLE'), ['e', 'unstable'])]),
    'rid8-alias': ('diag-cart-8mbit.car', ['--ram', '0', '--romalias', 'E000-F000:11'],
                   [(10, 45, line('OS $E000', 'UNKNOWN')),
                    (10, 45, '!' + line('OS $E000', 'REV B NTSC', 'PASS'))]),
    'rid8-nochip': ('diag-cart-8mbit.car', ['--ram', '0', '--nochip', 'E000'],
                    [(10, 45, line('OS $E000', 'NOT THERE')),
                     said(line('OS $E000', 'NOT THERE'), ['e', 'not_there'])]),
    # the math chip pulled: its own line, and the $E000 chip still named
    # (the first round: OD8's hold 10.4-13.3 s, OE0's line 13.6-18.9 s)
    'rid8-nochip-d8': ('diag-cart-8mbit.car', ['--ram', '0', '--nochip', 'D800'],
                       [(10, 45, line('OS $D800', 'NOT THERE')),
                        (10, 45, line('OS $E000', 'REV B NTSC', 'PASS'))]),
    # an 800 with RAM at $C000 and none below: still a 400/800, all three
    # chips named (OD8's hold 9.9-12.9 s, OE0 13.2-18.5 s, OF0 18.8-24.1 s)
    'rid8-ramc000': ('diag-cart-8mbit.car', ['--ram', '0', '--ramc000'],
                     [(10, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                      (10, 45, line('OS $E000', 'REV B NTSC', 'PASS')),
                      (10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                      (45, '!OS $C000')]),
    'rid8-wset': ('diag-cart-8mbit.car', ['--ram', '0', '--romchip', 'E000=@C1B3BB02'],
                  [(10, 45, line('OS $E000', 'REV A NTSC', 'WRONG SET')),
                   (10, 45, line('OS $F000', 'REV B NTSC', 'WRONG SET')),
                   said(line('OS $F000', 'REV B NTSC', 'WRONG SET'), ['f', 'wrong_set'])]),
    # FX11: WRONG SET only for a real mixed board (rid8-wset, above). With
    # the other socket's chip out or flaky this chip is still its set's:
    # PASS, and the other socket's own turn names the fault (rid8-nochip,
    # rid8-flaky). R8WSET looks the other chip's p1 (a CRC-8) up in the
    # four Atari sets': a flaky chip's or a random bus's p1 is another
    # set's about 3 times in 256 a round, and then it still says WRONG SET
    # (a seeded check that fails for that swaps its seed, and says so in
    # the ledger). (No XL3 twin: an XL/XE has one chip, and no WRONG SET
    # line.)
    'rid8-nochip-f': ('diag-cart-8mbit.car', ['--ram', '0', '--nochip', 'E000'],
                      [(10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                       never('WRONG SET', 60)]),
    'rid8-nochip-f-noise': ('diag-cart-8mbit.car',
                            ['--ram', '0', '--nochip', 'E000', *BUS800],
                            [(10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                             never('WRONG SET', 60)]),
    'rid8-flaky-f': ('diag-cart-8mbit.car', ['--ram', '0', '--romflaky', 'E000-F000:1'],
                     [(10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                      never('WRONG SET', 60)]),
    'rid8-flaky-e': ('diag-cart-8mbit.car', ['--ram', '0', '--romflaky', 'F000-10000:1'],
                     [(10, 45, line('OS $E000', 'REV B NTSC', 'PASS')),
                      never('WRONG SET', 60)]),
    # and a replacement in the other socket is no Atari set's either: its
    # own line says NOT ATARI, and the Atari chip is still its set's
    'rid8-mix-repl': ('diag-cart-8mbit.car', ['--ram', '0', '--romchip', 'E000=@6B787243'],
                      [(10, 45, line('OS $E000', 'NEWELL OSN 6.01', 'NOT ATARI')),
                       (10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                       never('WRONG SET', 60)]),

    # the 400/800's ROM board (sim.py's --sockets, the service manual's Fig
    # 4-10, corrected by Mike's 800): every socket gets A11 on pin 18 and
    # A12 on pin 21, and each chip's mask decides what they mean; the math
    # socket (D) is selected at $C000-$DFFF, the OS sockets at $E000-$FFFF.
    # Each chip in its own socket (board-home, the simulator's default
    # reads) is as ever: a 400/800 (its $F000 chip a listed one's).
    'board-home': ('diag-cart-8mbit.car', ['--ram', '0', '--sockets', 'D=FP,E=E,F=F'],
                   [(10, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                    (10, 45, line('OS $E000', 'REV B NTSC', 'PASS')),
                    (10, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                    (45, '!OS $C000')]),
    # Mike's 800, the math and $E000 chips swapped (D=E, E=FP): the $E000
    # chip answers at $C000-$CFFF, no chip at $D800-$DFFF nor at
    # $E000-$EFFF, and the $F000 chip is alone at $F000-$F7FF and fights the
    # math chip at $F800-$FFFF. The machine test (the MCH chain, logic.asm's
    # RMKEY and RMC0) reads $F000-$F7FF first, the half every 400/800 start
    # uses and the clean half of this fight: a listed 400/800 $F000 chip's,
    # and the steady data at $C000-$CFFF is a listed $E000 chip's, so a
    # 400/800 (d652eba's test, $C000 alone, took this 800 for an XL/XE: an
    # OS $C000 line).
    # board-mike-real: as a real 800 reads an empty socket and a fight
    # (every bit varying: --emptyread noise --fight flaky): the three
    # 400/800 lines, each UNSTABLE, never an OS $C000 line, and no PASS for
    # $D800 or $E000 (no chip answers there). (The simulator's part: a byte
    # random per read. A real bus may vary less, but UNSTABLE needs only one
    # byte read differently twice.)
    'board-mike-real': ('diag-cart-8mbit.car', ['--ram', '0', '--sockets', 'D=E,E=FP,F=F',
                                                '--emptyread', 'noise', '--fight', 'flaky'],
                        [(5, 45, line('OS $D800', 'UNSTABLE')),
                         (5, 45, line('OS $E000', 'UNSTABLE')),
                         (5, 45, line('OS $F000', 'UNSTABLE')),
                         never(r'OS \$C000'),
                         never(r'OS \$(D8|E0)00 .*PASS'),
                         never(r'OS \$.... .*NOT THERE')]),
    # the same board with the simulator's default reads (no real 800 reads
    # so): an empty read the address, NOT THERE; the fight the AND of the
    # two chips' bytes, stable and no chip's, UNKNOWN (board-mike), or with
    # its bits flaky UNSTABLE (board-mike-flaky)
    'board-mike': ('diag-cart-8mbit.car', ['--ram', '0', '--sockets', 'D=E,E=FP,F=F',
                                           '--emptyread', 'addr'],
                   [(5, 45, line('OS $D800', 'NOT THERE')),
                    (5, 45, line('OS $E000', 'NOT THERE')),
                    (5, 45, line('OS $F000', 'UNKNOWN')),
                    never(r'OS \$C000'),
                    never(r'OS \$.... .*PASS')]),
    'board-mike-flaky': ('diag-cart-8mbit.car', ['--ram', '0', '--sockets', 'D=E,E=FP,F=F',
                                                 '--emptyread', 'addr', '--fight', 'flaky'],
                         [(5, 45, line('OS $D800', 'NOT THERE')),
                          (5, 45, line('OS $F000', 'UNSTABLE')),
                          never(r'OS \$C000')]),
    # every chip at home on a 400/800 as a real one reads (--emptyread
    # noise: Mike's 800 read $C000-$CFFF so in the ROM map): $F000-$F7FF is
    # a listed 400/800 chip's, so a 400/800: its three lines, all PASS,
    # never an OS $C000 line (d652eba's test took it for an XL/XE: OS $C000
    # UNSTABLE and each good chip UNKNOWN).
    'board-home-real': ('diag-cart-8mbit.car', ['--ram', '0', '--emptyread', 'noise',
                                                '--fight', 'flaky'],
                        [(5, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                         (5, 45, line('OS $E000', 'REV B NTSC', 'PASS')),
                         (5, 45, line('OS $F000', 'REV B NTSC', 'PASS')),
                         never(r'OS \$C000')]),

    # the machine test (the MCH chain: romid/logic.asm's RMP1, RMKEY and
    # RMC0). First $F000-$F7FF: a listed XL/XE image's is an XL/XE whatever
    # $C000 reads (mach-xl-ff: $FF there; mach-xl-noise: a bit that reads
    # differently twice). Else a 400/800 only when $C000-$CFFF reads one of:
    #   RAM (it takes a write: a 64K upgrade)          mach-fb-ram, rid8-ramc000
    #   every byte its address's high byte (the        mach-fb-addr, and every
    #     simulator's default empty read)                400/800 check
    #   unsteady in all eight bits (a real 800's       board-home-real,
    #     floating bus)                                  mach-fb-noise
    #   a listed $E000 chip's 4K, and $F000-$F7FF a    board-mike, -real,
    #     listed 400/800 $F000 chip's lower half         -flaky
    # Anything else is an XL/XE, whose lines never say PASS here: every
    # wrong guess lands on UNKNOWN.
    #   mach-800-ff, mach-fb-ff   steady $FF (an XL's read where nothing
    #                   answers), on a 400/800 board: taken for an XL/XE,
    #                   with the $F000 chip listed or not
    #   mach-fb-xl, mach-fb-xl-ff  an XL/XE with an unlisted chip, $C000
    #                   its own data or $FF
    #   mach-tr-*       an XL/XE whose 16K chip holds the 400/800 OS (a
    #                   translator ROM: 537B7D48 OLD800 rev B, FEFAF2C8
    #                   OS-A PAL; neither in the list): $F000-$F7FF is a
    #                   400/800 chip's, but $C000-$CFFF is the chip's own
    #                   data (mach-tr-*-own), $FF (-ff) or has one bit
    #                   that reads differently twice (-flaky): an XL/XE,
    #                   never the 400/800's PASS lines
    #   mach-c0-unlisted  a 400/800, the $F000 chip at home, a damaged $E000
    #                   chip in the math socket (steady at $C000, no
    #                   listed chip's): taken for an XL/XE
    #   mach-fb-steady  Mike's board with the $F000 chip changed: the same
    #   mach-tr-c0e0-settle1, -settle3  the translator ROM 537B7D48 with
    #                   the $E000 chip's 4K at $C000-$CFFF too (trc0():
    #                   steady, it is that chip in the math socket, a
    #                   400/800: mach-tr-c0e0), and bit 0 (-settle1; bit 2:
    #                   -settle3) of $C123 inverted on its first read only
    #                   (sim.py's --romflaky ...:1): unsteady in one bit,
    #                   so an XL/XE at once (RMC0's step c: a
    #                   difference seen, and not in all eight bits),
    #                   though every later read is the listed chip's. The
    #                   first round's
    #                   lines (0-45 s) are the XL/XE's, none PASS. (Up to
    #                   fccf8c2 a bit seen unsteady still went on to the
    #                   CRC-8s, which read each byte once more: the
    #                   400/800's three PASS lines. From the second round
    #                   the bit is steady, and the data says 400/800.)
    # (The simulator has no empty address on an XL/XE with its chip in:
    # --emptyread is the 400/800 board's, so the XL/XE's $C000 is set by
    # --romfill and --romflaky. An unlisted $F000 chip: a byte of
    # $F000-$F7FF changed.)
    'mach-xl-ff': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--romfill', 'C000-D000:FF'],
                   [(5, 45, line('OS $C000', 'BAD BIT 0')),
                    (5, 45, line('OS $F000', 'UNKNOWN'))]),
    'mach-xl-noise': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--romflaky', 'C000-D000:1'],
                      [(5, 45, line('OS $C000', 'UNSTABLE')),
                       (5, 45, line('OS $F000', 'UNKNOWN'))]),
    'mach-800-ff': ('diag-cart-8mbit.car', ['--ram', '0', '--emptyread', 'ff'],
                    [(5, 45, line('OS $C000', 'BAD BIT 0')), NOPASS]),
    'mach-fb-ff': ('diag-cart-8mbit.car', ['--ram', '0', '--rompoke', 'F123=00',
                                           '--emptyread', 'ff'],
                   [(5, 45, line('OS $C000', 'BAD BIT 0')), NOPASS]),
    'mach-fb-xl': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--rompoke', 'F123=00'],
                   [(5, 45, line(f'OS ${r}', 'UNKNOWN'))
                    for r in ('C000', 'D800', 'E000', 'F000')] + [NOPASS]),
    'mach-fb-xl-ff': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--rompoke', 'F123=00',
                                              '--romfill', 'C000-D000:FF'],
                      [(5, 45, line('OS $C000', 'BAD BIT 0')), NOPASS]),
    **{f'mach-tr-{c[:4].lower()}-{k}': ('diag-cart-8mbit.car',
                                        ['--ram', '0', '--xl', '--osrom', f'@{c}', *opt],
                                        [(5, 45, 'OS $C000'), NOPASS])
       for c in ('537B7D48', 'FEFAF2C8')
       for k, opt in (('own', []), ('ff', ['--romfill', 'C000-D000:FF']),
                      ('flaky', ['--romflaky', 'C000-D000:1']))},
    **{f'mach-tr-c0e0-settle{b}': ('diag-cart-8mbit.car',
                                   ['--ram', '0', '--xl', '--osrom', str(TRC0),
                                    '--romflaky', f'C123-C124:{b}:1'],
                                   [(5, 45, line('OS $C000', 'UNKNOWN')), NOPASS])
       for b in (1, 3)},
    # (the same ROM with every bit steady: a 400/800, as the rule says)
    'mach-tr-c0e0': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', str(TRC0)],
                     [(5, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')), never(r'OS \$C000')]),
    'mach-c0-unlisted': ('diag-cart-8mbit.car', ['--ram', '0', '--sockets', 'D=E,E=FP,F=F',
                                                 '--rompoke', 'E123=00',
                                                 '--emptyread', 'noise', '--fight', 'flaky'],
                         [(5, 45, line('OS $C000', 'UNKNOWN')), NOPASS]),
    'mach-fb-steady': ('diag-cart-8mbit.car', ['--ram', '0', '--sockets', 'D=E,E=FP,F=F',
                                               '--rompoke', 'F123=00',
                                               '--emptyread', 'noise', '--fight', 'flaky'],
                       [(5, 45, line('OS $C000', 'UNKNOWN')), NOPASS]),
    'mach-fb-noise': ('diag-cart-8mbit.car', ['--ram', '0', '--rompoke', 'F123=00',
                                              '--emptyread', 'noise', '--fight', 'flaky'],
                      [(5, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                       (5, 45, line('OS $F000', 'UNKNOWN')),
                       never(r'OS \$C000')]),
    'mach-fb-addr': ('diag-cart-8mbit.car', ['--ram', '0', '--rompoke', 'F123=00',
                                             '--emptyread', 'addr'],
                     [(5, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                      (5, 45, line('OS $F000', 'UNKNOWN')),
                      never(r'OS \$C000')]),
    'mach-fb-ram': ('diag-cart-8mbit.car', ['--ram', '0', '--rompoke', 'F123=00', '--ramc000'],
                    [(5, 45, line('OS $D800', 'REV A/B, ANY', 'PASS')),
                     (5, 45, line('OS $F000', 'UNKNOWN')),
                     never(r'OS \$C000')]),

    # the XL/XE's OS ROM, one 16K chip (the machine test: $F000-$F7FF a
    # listed XL/XE image's, or steady data at $C000), a turn per
    # region (XC0, XD8, XE0, XF0) before the other chips': $C000's two
    # CRC-8s name the chip, every region's must agree (shared chains), and a
    # chip with any region that disagrees is UNKNOWN on every region
    # (ridx-e0bad: never PASS). ridx-rev2 also tells the machine (an XL/XE
    # runs the XL/XE turns; rid8-bntsc: a 400/800 never does); ridx-chips:
    # after XF0, the other chips' turns.
    'ridx-rev2': ('diag-cart-8mbit.car', ['--ram', '0', '--xl'],
                  [(10, 45, line(f'OS ${r}', 'REV 2', 'PASS')) for r in ('C000', 'D800', 'E000', 'F000')]
                  + [said(line(f'OS ${r}', 'REV 2', 'PASS'), [r[0].lower(), 'pass'])
                     for r in ('C000', 'D800', 'E000', 'F000')]),
    'ridx-1200': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@1A1D7B1B'],
                  [(10, 45, line('OS $C000', '1200XL REV 11', 'PASS'))]),
    'ridx-59a': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@F0A236D3'],
                 [(10, 45, line('OS $F000', 'REV 59A', 'PASS'))]),
    'ridx-xegs': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@1EAF4002'],
                  [(10, 45, line('OS $F000', 'REV 4', 'PASS'))]),
    # the same machine with its whole 32K chip (--xegs): nothing changes
    'ridx-xegs32': ('diag-cart-8mbit.car', ['--ram', '0', '--xegs', '--osrom', '@D50260D1'],
                    [(10, 45, line('OS $F000', 'REV 4', 'PASS'))]),
    'ridx-omni': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@BFA09B66'],
                  [(10, 45, line('OS $C000', 'OMNIMON XL', 'NOT ATARI')),
                  said(line('OS $C000', 'OMNIMON XL', 'NOT ATARI'), ['c', 'not_atari'])]),
    'ridx-ramrod': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@64B77137'],
                    [(10, 45, line('OS $F000', 'RAMROD XL', 'NOT ATARI'))]),
    'ridx-other': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@0E5F9DC5'],
                   [(10, 45, line('OS $C000', 'UNKNOWN')),
                    said(line('OS $C000', 'UNKNOWN'), ['c', 'unknown'])]),
    # (ridx-variant: 81FF9D49, the 32-in-1's Omnimon XL, has RAMROD XL's
    # (and OMNIMON XL's) $D800-$FFFF and another $C000: UNKNOWN on every
    # region, never RAMROD XL nor OMNIMON XL on any line. ridx-c0same:
    # 527E72BE, its Omnimon XL Reverse BASIC, has RAMROD XL's $C000-$EFFF
    # and another $F000: UNKNOWN on $C000 and $F000, never RAMROD XL.)
    'ridx-variant': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@81FF9D49'],
                     [(10, 45, line(f'OS ${r}', 'UNKNOWN')) for r in ('C000', 'D800', 'E000', 'F000')]
                     + [(45, '!RAMROD XL'), (45, '!OMNIMON XL')]),
    'ridx-c0same': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@527E72BE'],
                    [(10, 45, line('OS $C000', 'UNKNOWN')), (10, 45, line('OS $F000', 'UNKNOWN')),
                     (45, '!RAMROD XL')]),
    # (A702A480, a Supermon variant: p1 of its $C000 is a floating bus's by
    # chance, but its bytes are full, every bit both 0 and 1: a chip, not
    # NOT THERE; rid8-nochip: a pulled chip still is)
    'ridx-p1float': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--osrom', '@A702A480'],
                     [(10, 45, line('OS $C000', 'UNKNOWN')), (45, '!' + line('OS $C000', 'NOT THERE'))]),
    'ridx-e0bad': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--rompoke', 'E123=00'],
                   [(10, 45, line('OS $E000', 'UNKNOWN')), (10, 45, line('OS $C000', 'UNKNOWN')),
                    (45, '!' + line('OS $C000', 'REV 2', 'PASS'))]),
    'ridx-stuck': ('diag-cart-8mbit.car', ['--ram', '0', '--xl', '--romstuck', 'C000-10000:8:1'],
                   [(10, 45, line('OS $C000', 'BAD BIT 7')),
                    said(line('OS $C000', 'BAD BIT 7'), ['c', 'bad', 'bit', 'd7'])]),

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

    # test 1's self-check (the suite's ROM test, after the RAM test) covers
    # the dead test's program banks too, the ROM phase's included, and the
    # chips' bank (D3's FX5, ruling R58), test 2's (D3's FX9) and the dead
    # test's speaker bank (SPKBK, the flow-first plan's Task 1: the last
    # one checked): 90 banks (0-2, 5-88, 115, 116 and 117; 89 before the
    # speaker bank, 88 before test 2's bank, 87 before the chips' bank, 86
    # and 5-87 before 0.16's console bank; the count read from the build,
    # skbanks()). The
    # cartridge takes the CRC32 from a table in low RAM (t_rom.asm's
    # crctab): 0.23 s a bank, from about 58.4 s to about 78.6 s (measured
    # with looks 0.05 s apart before the chips' bank: BANK 1 OF 87 first at
    # 58.4 s, the result's line first at 78.6 s; the chips' bank and test
    # 2's add 0.23 s each at the end; the dead test's pass holds
    # 15 s, show.asm's spdone, and with 0.16's console the suite is reached
    # at 17.20 s, 16.87 s before it; 0.16's Task 5 reads the OS twice
    # first, 0.3 s). The two looks stand 1.2-1.5 s to each side of that, so a
    # frame's change can't pass or fail the check by luck: the line is
    # there by the 80.0 s look and not yet at 77.0 s (six banks from the
    # end: the check still takes its 20 s, a bank's time each). Since the
    # signals' Task 13 the RAM summary's pass beeps per bank are short (0.4
    # s each, were 0.8), so its three rounds on a 48K 400/800's three banks
    # end 3.6 s sooner and test 1 starts by itself sooner: BANK 1 OF from
    # 55.0 s, the line from 75.8 s (measured; 58.6 and 79.4 s before), its
    # looks 3.5 s sooner, 76.5 and 73.5 s. With the speaker bank counted
    # too (the flow-first plan's Task 1, its fix round 1: 90 banks, 0.23 s
    # more) the line is first seen at 76.15 s (measured with looks 0.05 s
    # apart, 76.10 s still BANK 90 OF 90), inside the same looks
    # (a bit at a time it was 1.62 s a bank, 46.73 s to 185.96 s, its line
    # by 186.0 s).
    # (Task 9b: the self-check's line from 71.0-71.5 s, measured: 50 banks, RL's 35 and the
    # three-ways plan's Task 5's 15 more; 76.5 + T1X and 73.5 + T1X before, for 91)
    'self-ok': ('diag-cart-8mbit.car', GO8M, [(72.5, 'DIAG CART  SELF-CHECK OK'),
                                            (69.5, '!DIAG CART  SELF-CHECK OK')]),
    # a byte changed in stage A's last bank (DEADBK + 4: 9 before the
    # bank-budget study's BB1, 8 since), and in the console bank (CONBK:
    # 88, then 87, 81 since BB2; the last it counted up to BB2, the plain
    # banks after it now: self-poke-plain; both from the build)
    'self-poke': ('diag-cart-8mbit.car', ['--carpoke', f'{DEADBK + 4}:A800=00', *GO8M],
                  [(72.5, 'DIAG CART  self-check#failed'),
                   (69.5, '!DIAG CART  self-check#failed')]),
    'self-poke-top': ('diag-cart-8mbit.car', ['--carpoke', f'{conbank()}:A000=00', *GO8M],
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
    # ... and in the dead test's speaker bank (SPKBK, the last one checked
    # since the flow-first plan's Task 1, its fix round 1; its number from
    # the build, spkbank()): a byte of its code, $A010 (POKEY out's round,
    # never run on a good machine: only test 1's count can see it; 6237873
    # moved the round there and didn't count that bank)
    'self-poke-spk': ('diag-cart-8mbit.car', ['--carpoke', f'{spkbank()}:A010=00', *GO8M],
                      [(72.5, 'DIAG CART  self-check#failed'),
                       (69.5, '!DIAG CART  self-check#failed')]),
    # ... and in a plain bank, the last one (the bank-budget study's BB2: the
    # plain banks, RIDPB_<n>, are counted since: the ROM phase's last six,
    # after the console bank; its number from the build): a byte of its
    # code. Only test 1's count can see it on a good machine (the plain
    # show runs with POKEY out or the clock's timer dead)
    'self-poke-plain': ('diag-cart-8mbit.car',
                        ['--carpoke', f'{max(plainbanks(), default=DEADBK)}:A010=00', *GO8M],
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
    # The serial console (console.asm; sim.py's serial: lines): every line
    # as text out of the SIO port at 9600 baud, each ended CR LF. A round's
    # lines: the title, the RAM line (as the beep code picks it: the first
    # bad bank, its lowest bad bit), with a good page stage A's rows 9-14
    # as the screen has them, and the verdict (the console bank,
    # conbank.asm). With no RAM they come at the round's start, and then
    # each ROM line and chip line as its turn first shows it (not again
    # for its hold). No flag: no two bytes under a byte's time apart,
    # the port's clock not touched under a byte's time after the last, 9600
    # baud, COMMAND high. (A 400/800's first round's lines are all up by
    # 47 s, an XL/XE's by 53; the second round's title comes at about 49.)
    'con-noram': ('diag-cart-8mbit.car', ['--ram', '0'],
                  [console_is([TITLE, 'NO RAM', 'DEAD TEST -- FAULT',
                               line('OS $D800', 'REV A/B, ANY', 'PASS'),
                               line('OS $E000', 'REV B NTSC', 'PASS'),
                               line('OS $F000', 'REV B NTSC', 'PASS'),
                               chipline('ANTIC', 'OK'), chipline('GTIA', 'OK'),
                               chipline('POKEY', 'OK'), chipline('PIA', 'OK'),
                               TITLE, 'NO RAM', 'DEAD TEST -- FAULT',
                               line('OS $D800', 'REV A/B, ANY', 'PASS')], 72),   # (Task 9b: round
                # 2 from 58.72 s, its OD8 11.5 s on, measured: Task PO's passes, the looks)
                   ('out', 'serial port: 9623 baud, 8N1 (AUDCTL $28 AUDF3 $56 AUDF4 $00 '
                    'SKCTL $23)', 60),
                   console_matches(60, 7)]),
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
                         ('out', ', 9 lines at ', 40 + SA16), (40 + SA16, 'FOUND: 400/800')]
                        + NOFLAGS),
    # the XL/XE's lines, and a 400/800's fault lines (a chip out: NOT
    # THERE, and the lines after it)
    'con-xl': ('diag-cart-8mbit.car', ['--xl', '--ram', '0'],
               [console_is([TITLE, 'NO RAM', 'DEAD TEST -- FAULT',
                            line('OS $C000', 'REV 2', 'PASS'), line('OS $D800', 'REV 2', 'PASS'),
                            line('OS $E000', 'REV 2', 'PASS'), line('OS $F000', 'REV 2', 'PASS'),
                            chipline('ANTIC', 'OK'), chipline('GTIA', 'OK'),
                            chipline('POKEY', 'OK'), chipline('PIA', 'OK'), TITLE], 78),
                console_matches(78, 8)]),     # (Task 9b: the XL's no-RAM round past 62 s, its PIA
                #                               line from 61.0 s, measured: ridx-chips)
    'con-nochip': ('diag-cart-8mbit.car', ['--ram', '0', '--nochip', 'E000'],
                   [console_matches(60, 7), console_count('OS $E000   NOT THERE', 1, 60)]),
    # (con-antic to 59 s, not 60: the run ends half a second after its last
    # look, and carttest.sim() adds the simulator's final screen to the last
    # snapshot's text. At 60.5 s the second round's first turn has just
    # entered its display bank (60.43 s since Task D1, a few ms sooner than
    # before), ANTIC still on the bank before's list: the final screen is
    # that bank's text table, OS $D800   BAD BIT 3 in row 9. At 59.5 s the
    # fault's words are playing, the screen off)
    'con-antic': ('diag-cart-8mbit.car', ['--ram', '0', '--vcounttop', '128'],
                  [console_matches(59, 7), console_count(chipline('ANTIC', 'BAD'), 1, 59),
                   console_count(chipline('GTIA', '--'), 1, 59)]),
    # a key held (START, 9 to 39 s): each line still once a turn, in order.
    # Before the flow-first plan's Task 12 START skipped every phrase (each
    # line straight to its hold) and the next round's title came well
    # before 50 s; START stops no word now (C7), so the round is a plain
    # no-RAM round, its next title at the round's length, 49.5 s, and a
    # little: 51 s
    'con-held': ('diag-cart-8mbit.car', ['--ram', '0', '--con', 'START:9:30'],
                 [console_is([TITLE, 'NO RAM', 'DEAD TEST -- FAULT',
                              line('OS $D800', 'REV A/B, ANY', 'PASS'),
                              line('OS $E000', 'REV B NTSC', 'PASS'),
                              line('OS $F000', 'REV B NTSC', 'PASS'),
                              chipline('ANTIC', 'OK'), chipline('GTIA', 'OK'),
                              chipline('POKEY', 'OK'), chipline('PIA', 'OK'), TITLE], 64),
                  console_matches(58, 7)]),   # (Task 9b: the PIA's line from 52.0 s, round 2
                  #                             at 58.72 s, measured: Task PO's passes)
    # POKEY out: the speaker loop, and nothing sent, round after round (a
    # dead POKEY's port can't send; no wait on it either)
    'con-nopokey': ('diag-cart-8mbit.car', ['--ram', '0', '--nopokey'],
                    [(15, SPKLINE), toggles(2, 15, 200), toggles(45, 60, 200),
                     ('out', '!serial', 60)]),
    'con-nopokey-ram': ('diag-cart-8mbit.car', ['--nopokey'],
                        [(15, SPKLINE), toggles(2, 15, 200), ('out', '!serial', 20)]),
    # --pokeydead (RANDOM stuck, its timers alive): the tune's branch, so
    # the console runs (POKEY's line names its parts: Task D2)
    'con-pokeydead': ('diag-cart-8mbit.car', ['--ram', '0', '--pokeydead'],
                      [console_matches(60, 7), console_count(pokline(3), 1, 60)]),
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

# Always talk (ruling T12-6, task AT1; Mike on the fault core's "PIA DDRs read
# FF": "cycling the dead tests and displaying them but only speaking the bad
# part not all of them. It should always talk"): with bank 1 proved a turn's
# phrase keeps its state in one byte of stage A's page (R_TPG), never in the
# PIA, so every line a turn shows is spoken, any chip out but ANTIC, on POKEY's
# voice and then on the console speaker (T12-5; POKEY out: the speaker alone).
def at_turns(xl, pia='OK', pokey=True):
    """[(a turn's line as the screen has it, its phrase's words)]: a round's
    turns in order, the OS all PASS (a 400/800's rev B NTSC, XL3's and XE3's
    rev 3), the PIA's verdict pia (OK, BAD, BAD: REGISTER SELECT), POKEY
    there or (pokey False) out."""
    regs = ([('OS $C000', 'REV 3', 'c'), ('OS $D800', 'REV 3', 'd'), ('OS $E000', 'REV 3', 'e'),
             ('OS $F000', 'REV 3', 'f')] if xl else
            [('OS $D800', 'REV A/B, ANY', 'd'), ('OS $E000', 'REV B NTSC', 'e'),
             ('OS $F000', 'REV B NTSC', 'f')])
    return ([(line(a, r, 'PASS'), [w, 'pass']) for a, r, w in regs]
            + [(chipline(c, 'OK'), [c.lower(), 'pass']) for c in ('ANTIC', 'GTIA')]
            + [(chipline('POKEY', 'OK'), ['pokey', 'pass']) if pokey else (pokline(0), pokwords(0)),
               (chipline('PIA', pia), ['pia', 'pass' if pia == 'OK' else 'bad'])])


def at_talks(xl, t1, pia='OK', pokey=True, pre=()):
    """The checks of a round whose every turn talks: by t1 s each line's
    words right after it shows (said()), and each phrase on POKEY, then the
    same words on the speaker (twopass(); pokey False: the speaker alone);
    pre: the phrases before the turns (the results page's). POKEY out: its
    line is on the results page first (said() would read "pokey bad" there),
    so it is twopass()'s alone: "pokey not there" is its turn's phrase only."""
    tl = at_turns(xl, pia, pokey)
    return ([twopass(t1, phrases=[list(x) for x in pre] + [w for _, w in tl], n=200, pokey=pokey)]
            + [said(x, w, t1) for x, w in tl if w != pokwords(0)])


def roundlen(secs, tol, t1):
    """('fn', ...): the first round lasts secs s, tol more or less: from the
    cartridge's first entry of DEADBK (the cold start) to the next round's
    (its door's entry and the round's own, under 1 s apart, are one)."""
    return ('fn', t1, functools.partial(_roundlen, secs, tol))


def _roundlen(secs, tol, screens, events, out):
    at = []
    for t, b in carlog(out):
        if b == DEADBK and (not at or t - at[-1] > 1):
            at.append(t)
    if len(at) < 2:
        return [f'no second round (DEADBK entered at {at})']
    d = round(at[1] - at[0], 2)
    return [] if abs(d - secs) <= tol else [f'the round {d} s (DEADBK at {at[:3]}), not {secs} s']


def at_before(word, sym):
    """A 'fn' check's function: word is started before the cartridge first
    enters the bank named sym (build/ridbanks.asm)."""
    return functools.partial(_at_before, word, sym)


def _at_before(word, sym, screens, events, out):
    bank = ridsyms()[sym]
    t = next((t for t, b in carlog(out) if b == bank), None)
    w = next((a for a, v in wordlog(out) if v == word), None)
    return [] if w is not None and t is not None and w < t else [
        f'{word} first at {w} s, {sym} (bank {bank}) first at {t} s: not before it']


# T_ATKEY: in a turn's first word with the RAM good, the bad-PIA round (--piaa0
# 0, NOPICK): OD8's "d" on POKEY's pass (measured on task AT1's build: OD8's
# display bank from TURN_OD8, its line 1.5 s, "d" 11.15-11.54 s); on XL3 the
# $C000 chip's "c", 11.80-12.22 s
T_ATKEY, T_ATKEYXL = 11.3, 12.0
ATPIA = PIALINE[len(chipline('PIA', '')):]     # (BAD: REGISTER SELECT)
_AT = {
    # Mike's report itself: the PIA's direction registers read $FF (--piadead),
    # the RAM good: every line of the round spoken, the PIA's "pia bad" last;
    # on the 400/800, XL3 and XE3 (RED on v0.16.29: only "pia bad")
    **{f'at-piadead{x}': ('diag-cart-8mbit.car', m + ['--piadead'] + NOPICK,
                          at_talks(xl, t1, 'BAD', pre=[['pia', 'bad']]))
       for x, m, xl, t1 in (('', [], False, 75), ('-xl', XL3, True, 85), ('-xe', XE3, True, 85))},
    # ... and every other bad-PIA kind with the RAM good: no PIA at all (a
    # 400/800's and a 130XE's varying bus, three seeds; an XL's $FF), A0 or A1
    # not reaching it, at 0 or 1
    **{f'at-nopia-{b}-s{n}': ('diag-cart-8mbit.car', m + ['--nopia', '--seed', str(n)] + NOPICK,
                              at_talks(xl, t1, 'BAD', pre=[['pia', 'bad']]))
       for b, m, xl, t1 in (('800', BUS800, False, 75), ('xe', XE3, True, 85))
       for n in (1, 2, 3)},
    'at-nopia-xl': ('diag-cart-8mbit.car', XL3 + ['--nopia'] + NOPICK,
                    at_talks(True, 85, 'BAD', pre=[['pia', 'bad']])),
    **{f'at-pia{a}{h}{x}': ('diag-cart-8mbit.car', m + [f'--pia{a}', lv] + NOPICK,
                            at_talks(xl, t1, ATPIA, pre=[['pia', 'bad']]))
       for a, x, m, xl, t1 in (('a0', '', [], False, 75), ('a1', '-xl', XL3, True, 85))
       for h, lv in (('', '0'), ('h', '1'))},
    # POKEY out with the RAM good and the PIA good (ruling T12-2 overturned):
    # the results' "pokey bad", then every turn's line, on the speaker alone
    **{f'at-nopokey-ram{x}': ('diag-cart-8mbit.car', m + ['--nopokey'] + NOPICK,
                              at_talks(xl, t1, pokey=False, pre=[['pokey', 'bad']]))
       for x, m, xl, t1 in (('', [], False, 90), ('-xl', XL3, True, 100), ('-xe', XE3, True, 100))},
    # ... and with the PIA out too (the pair, bank 1 proved: the bad-PIA
    # round's speaker, SPKNPBK, then the turns): every line on the speaker
    'at-nopokey-nopia-xl': ('diag-cart-8mbit.car', XL3 + ['--nopia', '--nopokey'] + NOPICK,
                            at_talks(True, 110, 'BAD', pokey=False)),
    # the round's length with every line spoken (v0.16.29: 50.43 s and 57.61
    # s; the other lines' phrases, both passes, the PIA line's hold, and the
    # results' "pia bad": measured)
    **{f'at-round-piadead{x}': ('diag-cart-8mbit.car', m + ['--piadead'] + NOPICK,
                                [roundlen(secs, 0.3, secs + 3)])
       for x, m, secs in (('', [], 67.9), ('-xl', XL3, 76.9))},
    # a key in a turn's word with the RAM good (speak.asm's sp_key, node 1; the
    # speech bank's rv_k, which had never run with bank 1 proved): T stops the
    # word and the turns start again (the machine test's bank), no hand-over;
    # SPACE stops it and goes on (the three ways: SPACE alone)
    **{f'at-key-turn{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0', '--kb', f'2D:{t}:0.3'] + NOPICK,
                           [word_cut(t), ('fn', t + 1.5, enters(t, 1.5, 'RIDFB_MCH')),
                            ('out', '!hand-over at', t + 15)])
       for x, m, t in (('', [], T_ATKEY), ('-xl', XL3, T_ATKEYXL))},
    **{f'at-key-space{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0', '--kb', f'21:{t}:0.3'] + NOPICK,
                            [word_cut(t), handed(t, t + 1)])
       for x, m, t in (('', [], T_ATKEY), ('-xl', XL3, T_ATKEYXL))},
    # ... but a key held at the round's start (R_STUCK, HELD: KEY; let go at
    # 10.9 s) and down again in the second turn's first word (a stuck or
    # chattering key; 14.90-15.29 s, XL3's 16.07-16.46 s, measured) is no
    # press, SPACE or T: the word cut, then the next round (fix round 1, the
    # review's I1; RED: SPACE handed over, T started the turns again)
    **{f'at-heldkey-{k}{x}': ('diag-cart-8mbit.car',
                              m + ['--piaa0', '0', '--kb', f'{c}:0.02:10.9,{c}:{t}:0.3'] + NOPICK,
                              [ever('HELD: KEY$', t), word_cut(t), rounds(1, t + 0.3),
                               ('out', '!hand-over at', t + 3)])
       for k, c in (('space', '21'), ('t', '2D'))
       for x, m, t in (('', [], 15.0), ('-xl', XL3, 16.17))},
    # START, or a stick's right, tapped 0.5 s in a turn's words goes on after
    # that word (ruling T2-4; fix round 1, the review's I2: the look between
    # two words was past the turn's way out; RED: no hand-over): the PIA bad
    # (START alone), in POKEY's pass (show.asm's spk_n) and in the speaker's
    # (spkbank2.asm's sw_w); POKEY out, the speaker's pass alone, each way
    **{f'at-{n}{x}': ('diag-cart-8mbit.car', m + f + press(f'{t}:0.5') + NOPICK, [handed(t, t + 0.5)])
       for n, f, press, t8, tx in (
           ('start', ['--piaa0', '0'], lambda p: ['--con', f'START:{p}'], 11.2, 11.9),
           ('start-spk', ['--piaa0', '0'], lambda p: ['--con', f'START:{p}'], 12.15, 12.8),
           ('start-nopokey', ['--nopokey'], lambda p: ['--con', f'START:{p}'], 24.15, 26.75),
           ('right-nopokey', ['--nopokey'], lambda p: ['--joy', f'RIGHT:{p}'], 24.15, 26.75),
           ('right2-nopokey', ['--nopokey'], lambda p: ['--joy', f'S2RIGHT:{p}'], 24.15, 26.75))
       for x, m, t in (('', [], t8), ('-xl', XL3, tx))},
    # ... and one held since the round's start (R_STUCK, R_STKM) is no press
    # there: the first line's words, both passes, and on (12.9-14.9 s on a
    # 400/800; POKEY out 25.9-26.8 s, XL3 about 29 s)
    **{f'at-held-{n}{x}': ('diag-cart-8mbit.car', m + f + ['--con', 'START:0:999'] + NOPICK,
                           [ever('HELD: .*START', t), ('out', '!hand-over at', t)])
       for n, f, t8, tx in (('start', ['--piaa0', '0'], 17, 19),
                            ('nopokey', ['--nopokey', '--joy', 'RIGHT:0:999'], 28, 33))
       for x, m, t in (('', [], t8), ('-xl', XL3, tx))},
    # the mark is 0 outside a turn's phrase: with another part bad too (GTIA's
    # collisions dead) the bad-PIA round's own phrase ("gtia bad", the show
    # bank's nodes played by NOPIABK) is spoken right in the first round and,
    # after its turns' phrases, in the second
    'at-mark-clean': ('diag-cart-8mbit.car', ['--piadead', '--gtiadead'] + NOPICK,
                      [twopass(150, phrases=[['gtia', 'bad'], ['d', 'pass'], ['pia', 'bad']], n=200),
                       spoken(['check_supply', 'gtia', 'bad', 'd', 'pass', 'e', 'pass'], 40),
                       spoken(['pia', 'bad', 'check_supply', 'gtia', 'bad', 'd', 'pass', 'e', 'pass'], 150, 70)]),
    # bank 1 bad, bank 2 and 3 good, POKEY out (a double fault: the turns run,
    # F14): the turns' lines on the speaker (the "no RAM anywhere" tests are
    # bank 1's alone: with S not 0 PACTL bit 1 is never "START released")
    **{f'at-b1bad-nopokey{x}': ('diag-cart-8mbit.car', m + ['--stuck', '1:3:0', '--nopokey'] + NOPICK,
                                at_talks(xl, t1, pokey=False))
       for x, m, xl, t1 in (('', [], False, 110), ('-xl', XL3, True, 118))},  # (between phrases)
    # the bad-PIA round whose only fault is the PIA says "pia bad" at its
    # results page (NOPIABK's, after its 6 s; silent before), on POKEY, then
    # on the speaker, before the first turn
    **{f'at-np-results{x}': ('diag-cart-8mbit.car', m + ['--piaa0', '0'] + NOPICK,
                             [twopass(9.6, phrases=[['pia', 'bad']], n=200),
                              ('fn', 9.6, at_before('pia', 'RIDFB_MCH'))])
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


# The one page (docs/superpowers/plans/2026-12-24-one-page.md, Task 1): the table
# every page and phrase is made from, src/deadtest/rows.txt, by tools/mkrows.py
OPPLAN = carttest.ROOT / 'docs' / 'superpowers' / 'plans' / '2026-12-24-one-page.md'
OP8 = {**dict.fromkeys(('PIA', 'ZP', 'STACK', 'B1', 'B2', 'B3', 'ANTIC', 'GTIA', 'POKEY'), 'OK'),
       'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2'}           # a good 400/800, OS rev B NTSC
OPX = {**{k: v for k, v in OP8.items() if k not in ('OD8', 'OE0', 'OF0')}, 'XOS': 'K1', 'SELF': 'OK'}
OPSIX = (('XL/XE', OPX), ('XL/XE', {**OPX, 'PIA': 'GONE', 'SELF': 'CANT'}),   # the plan's six cases
         ('XL/XE', {**OPX, 'POKEY': 'GONE'}), ('400/800', {'B2': 'NORAM'}),
         ('400/800', {**OP8, 'B2': 1 << 3}), ('400/800', {**OP8, 'OE0': 'GONE'}))
# What every row says and shows, written out here by hand: none of it comes from
# mkrows.py or the files it reads, so a wrong table fails. {SYM: (row on the
# screen, name, its words)}, in the page's order; an 800's rows, an XL's.
OPROWS = {'PIA': (3, 'PIA', 'pia'), 'ZP': (4, 'ZERO PAGE', 'zero_page'), 'STACK': (5, 'STACK', 'stack'),
          'B1': (6, 'BANK 1', 'bank d1'), 'B2': (7, 'BANK 2', 'bank d2'), 'B3': (8, 'BANK 3', 'bank d3'),
          'OD8': (9, 'OS $D800', 'os d'), 'OE0': (10, 'OS $E000', 'os e'), 'OF0': (11, 'OS $F000', 'os f'),
          'XOS': (9, 'OS', 'os'), 'SELF': (10, 'SELF-TEST', 'self_test'), 'ANTIC': (12, 'ANTIC', 'antic'),
          'GTIA': (13, 'GTIA', 'gtia'), 'POKEY': (14, 'POKEY', 'pokey')}
OPRAM = ('ZP', 'STACK', 'B1', 'B2', 'B3')
OPNONE = ('NONE', 'no_ram')
OPGONE = ('BAD: NOT THERE', 'bad not_there')
OPRES = {       # {SYM: {result: (its text, its words)}}; OK, the bits and the OSes' are op_want's
    'PIA': {'GONE': OPGONE, 'SELECT': ('BAD: REGISTER SELECT', 'bad'), 'REGS': ('BAD: REGISTERS', 'bad')},
    'B1': {'8K': ('OK   8K', 'pass')}, 'B2': {'NONE': OPNONE}, 'B3': {'NONE': OPNONE},
    'SELF': {'GONE': OPGONE, 'UNKNOWN': ('BAD: UNKNOWN', 'bad unknown')},
    'ANTIC': {'VCOUNT': ('BAD: VCOUNT', 'bad')},
    'GTIA': {'GONE': OPGONE, 'PAL': ('BAD: PAL FLAG', 'bad'), 'COLL': ('BAD: COLLISIONS', 'bad')},
    'POKEY': {'GONE': OPGONE,           # (Pnn: 1 RANDOM, 2 timer 1, 4 timer 2, 8 timer 4)
              'P01': ('BAD: RANDOM', 'bad random'),
              'P02': ('BAD: TIMER 1', 'bad timer d1'),
              'P03': ('BAD: RANDOM, TIMER 1', 'bad random and timer d1'),
              'P04': ('BAD: TIMER 2', 'bad timer d2'),
              'P05': ('BAD: RANDOM, TIMER 2', 'bad random and timer d2'),
              'P06': ('BAD: TIMERS 1, 2', 'bad timer d1 and d2'),
              'P07': ('BAD: RANDOM, TIMERS 1, 2', 'bad random timer d1 and d2'),
              'P08': ('BAD: TIMER 4', 'bad timer d4'),
              'P09': ('BAD: RANDOM, TIMER 4', 'bad random and timer d4'),
              'P10': ('BAD: TIMERS 1, 4', 'bad timer d1 and d4'),
              'P11': ('BAD: RANDOM, TIMERS 1, 4', 'bad random timer d1 and d4'),
              'P12': ('BAD: TIMERS 2, 4', 'bad timer d2 and d4'),
              'P14': ('BAD: TIMERS 1, 2, 4', 'bad timer d1 d2 and d4')}}
OPCHIPS = ('REV A', 'REV A PAL', 'REV B', 'REV B PAL', 'NEWELL OSN 6.01', 'ALTIRRAOS 3.44')
OPOS = {'OD8': ('REV A/B', 'FASTCHIP', 'ALTIRRAOS 3.44'), 'OE0': OPCHIPS, 'OF0': OPCHIPS,
        'XOS': ('REV 1', 'REV 2', 'REV 3', 'REV 4', '1200XL REV 10', '1200XL REV 11', 'REV 59',
                'REV 59A', 'OMNIMON XL', 'RAMROD XL', 'OMNIVIEW XE 5', 'QMEG-OS 3.2', 'QMEG-OS 4.3',
                'APE WARP+ OS', 'HIAS HISPEED', 'ARGS OS 3.0', 'SPEEDER+ 1.33N', 'ULTRA SPEED OS',
                'HIGH CHIP XL', 'BIBOMON', 'XL FIX', 'OLDRUNNER', 'MYIDE 4.3E', 'ALTIRRAOS 3.44')}
OPCANT = {('XL/XE', 'B2'): 'PIA', ('XL/XE', 'XOS'): 'PIA', ('XL/XE', 'SELF'): 'PIA',
          ('XL/XE', 'GTIA'): 'ANTIC', ('400/800', 'GTIA'): 'ANTIC'}
OPCOLOURS = {'OK': '$C8', 'BAD': '$34', 'NONE': '$04', 'CANT': '$14', 'TEXT': '$00'}


def op_bits(mask):
    """A set of bad bits: bit n is shown as n, every one; said as n, up to three or
    a 4-bit-wide chip's four (0-3, 4-7), else "bad" alone."""
    ds = [n for n in range(8) if mask >> n & 1]
    said = len(ds) <= 3 or ds in ([0, 1, 2, 3], [4, 5, 6, 7])
    return (('BAD: BIT ' if len(ds) == 1 else 'BAD: BITS ') + ' '.join(str(n) for n in ds),
            ' '.join(['bad', 'bit'] + [f'd{n}' for n in ds]) if said else 'bad')


def op_want(m):
    """Machine m's every row and result: {SYM: {result: (its line, its phrase)}}."""
    out = {}
    for row, (_, name, say) in OPROWS.items():
        if row in (('XOS', 'SELF') if m == '400/800' else ('OD8', 'OE0', 'OF0')):
            continue
        res = dict(OPRES.get(row, {}))
        if row in OPOS:
            res |= {f'K{k}': ('OK   ' + n, 'pass') for k, n in enumerate(OPOS[row])}
            res |= {'GONE': OPGONE, 'UNKNOWN': ('BAD: UNKNOWN', 'bad unknown'),
                    'UNSTABLE': ('BAD: UNSTABLE', 'bad unstable')}
            res |= {f'BIT{n}': (f'BAD: BIT {n}', f'bad bit d{n}') for n in range(8)}
            if row in ('OE0', 'OF0'):
                res |= {f'WSET{k}': ('BAD: WRONG SET, ' + n, 'bad wrong_set') for k, n in enumerate(OPCHIPS[:4])}
                res |= {f'SWAP{k}': ('BAD: SWAPPED, ' + n, 'bad swap') for k, n in enumerate(OPCHIPS)}
        else:
            res['OK'] = ('OK', 'pass')
        if row in OPRAM:
            res |= {str(k): op_bits(k) for k in range(1, 255)}
            res['NORAM'] = ('BAD: NO RAM', 'bad no_ram')
        if (m, row) in OPCANT:
            res['CANT'] = (f"CAN'T TEST: {OPCANT[m, row]} BAD", 'cant_test')
        out[row] = {k: (f'{name:<11}{t}', f'{say} {w}'.split()) for k, (t, w) in res.items()}
    return out


def op_lacks():
    """op_want's results that the table hasn't, by name: the checks below look every
    one up, so they say these and stop there."""
    has = {r['sym']: r['results'] for r in mkrows.table()['rows']}
    return [f'{row}: no result {sym} in the table' for row, res in {**op_want('400/800'), **op_want('XL/XE')}.items()
            for sym in res if sym not in has.get(row, ())]


def op_plan():
    """The plan's six pages as it draws them, three side by side, each made 24
    lines (its one blank above the keys is rows 15-21) with this version."""
    pages, v = [], f"V{mkrows.table()['version']}"
    for block in OPPLAN.read_text(encoding='utf-8').split('```\n')[1:4:2]:
        rows = block.splitlines()
        cuts = [0] + [m.end() + 1 for m in re.finditer(r'\+', rows[1])] + [999]
        for a, b in zip(cuts, cuts[1:]):
            p = [re.sub(r'V0\.16\.xx *', lambda m: v.ljust(len(m[0])), r[a:b - 2]).rstrip() for r in rows[2:]]
            pages.append(p[:15] + [''] * 7 + p[16:])
    return pages


def op_page_text(screens, events, out):
    """The plan's six pages letter for letter; every result of every row on its line
    as op_want has it, no result more or less, within 40 columns; the verdicts, the
    keys, the colours. (The table is the last build's: op-rows-asm says if rows.txt
    changed since.)"""
    miss = op_lacks()
    if miss:
        return miss
    for n, (want, (m, res)) in enumerate(zip(op_plan(), OPSIX, strict=True), 1):
        got = mkrows.page(m, res)
        miss += [f'page {n}: {len(got)} lines'] * (len(got) != 24)
        miss += [f'page {n} row {i}: {g!r}, not {w!r}' for i, (g, w) in enumerate(zip(got, want)) if g != w]
    for m, good in (('400/800', OP8), ('XL/XE', OPX)):
        rows, want = {r['sym']: r for r in mkrows.table()['rows'] if m in r['on']}, op_want(m)
        if list(rows) != list(want):
            miss.append(f'{m}: rows {list(rows)}, not {list(want)}')
        for row in want:
            has = {k for k in rows[row]['results'] if k != 'CANT' or m in rows[row]['cant']}
            miss += [f'{m} {row}: results {sorted(has ^ set(want[row]))}'] * (has != set(want[row]))
            for sym, (line, _) in want[row].items() if has == set(want[row]) else ():
                p = mkrows.page(m, {**good, row: sym})
                if p[OPROWS[row][0]] != line or max(map(len, p)) > 40:
                    miss.append(f'{m} {row} {sym}: {p[OPROWS[row][0]]!r}, not {line!r} (within 40)')
    if mkrows.table()['colours'] != OPCOLOURS:
        miss.append(f"the colours: {mkrows.table()['colours']}, not {OPCOLOURS}")
    # the verdict and the keys: two unrelated parts, one part on two rows, bank 1
    for m, res, row, want in (
            ('XL/XE', {}, 1, 'TESTING'),
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'POKEY': 'GONE'}, 1, 'MANY FAULTS: CHECK THE POWER SUPPLY'),
            ('XL/XE', {**OPX, 'B2': 1, 'ANTIC': 'VCOUNT'}, 1, 'FAULT: BANK 2'),
            ('400/800', {**OP8, 'OE0': 'SWAP2', 'OF0': 'SWAP2', 'GTIA': 'PAL'}, 1, 'FAULT: OS $E000'),
            ('400/800', {**OP8, 'OE0': 'UNSTABLE', 'GTIA': 'PAL'}, 1, 'MANY FAULTS: CHECK THE POWER SUPPLY'),
            ('400/800', {**OP8, 'B2': 'NONE', 'B3': 'NONE'}, 1, 'PASS'),
            ('400/800', {**OP8, 'ZP': 4, 'B1': 4}, 22, 'NO GO ON: BANK 1 BAD'),
            ('400/800', {**OP8, 'STACK': 4}, 22, 'NO GO ON: STACK BAD'),     # (both are in bank 1)
            ('400/800', {**OP8, 'ZP': 4}, 22, 'NO GO ON: ZERO PAGE BAD'),
            # no store: one text, whichever row is up (the cartridge has no other there)
            *(('400/800', {row: 4}, r, t) for row in OPRAM
              for r, t in ((1, 'FAULT: RAM'), (22, 'NO GO ON: BANK 1 BAD'))),
            ('XL/XE', {'ZP': 'OK'}, 22, 'NO GO ON: BANK 1 BAD'),
            ('XL/XE', {'PIA': 'GONE'}, 22, 'NO GO ON: BANK 1 BAD')):
        got = mkrows.page(m, res)[row]
        miss += [f'{m} {res}: {got!r}, not {want!r}'] * (got != want)
    return miss


def op_page_words(screens, events, out):
    """All good is "dead test pass" alone; any fault every row once, in the page's
    order (many faults: the power supply first); every result of every row says
    op_want's phrase, 8 words or fewer (Y's three bits); a number is in its kind's
    range, under 128 (S beside its no-store bit), and has one phrase."""
    miss = op_lacks()
    if miss:
        return miss
    b3 = ['bank', 'd3', 'pass']
    for m, res, want in (
            ('XL/XE', OPX, [['dead_test', 'pass']]), ('400/800', OP8, [['dead_test', 'pass']]),
            ('XL/XE', {}, []), ('400/800', {'B2': 'NORAM'}, [['bank', 'd2', 'bad', 'no_ram']]),
            ('XL/XE', {**OPX, 'PIA': 'GONE', 'SELF': 'CANT', 'B2': 0b100101},
             [['check_supply'], ['pia', 'bad', 'not_there'], ['zero_page', 'pass'], ['stack', 'pass'],
              ['bank', 'd1', 'pass'], ['bank', 'd2', 'bad', 'bit', 'd0', 'd2', 'd5'], b3, ['os', 'pass'],
              ['self_test', 'cant_test'], ['antic', 'pass'], ['gtia', 'pass'], ['pokey', 'pass']]),
            ('400/800', {**OP8, 'B2': 0xF0, 'OE0': 'BIT6'},
             [['pia', 'pass'], ['zero_page', 'pass'], ['stack', 'pass'], ['bank', 'd1', 'pass'],
              ['bank', 'd2', 'bad', 'bit', 'd4', 'd5', 'd6', 'd7'], b3, ['os', 'd', 'pass'],
              ['os', 'e', 'bad', 'bit', 'd6'], ['os', 'f', 'pass'], ['antic', 'pass'], ['gtia', 'pass'],
              ['pokey', 'pass']])):
        got = mkrows.words(m, res)
        miss += [f'{m} {res}: {got}, not {want}'] * (got != want)
    for m in ('400/800', 'XL/XE'):
        for row, want in op_want(m).items():
            said = {}
            for sym, (line, ws) in want.items():
                got = mkrows.words(m, {row: sym})
                if got != [ws] or len(ws) > 8:
                    miss.append(f'{m} {row} {sym}: {got}, not {[ws]}')
                num = mkrows.row(row)['results'][sym][0]
                low, high = {'O': (0, 27), 'N': (28, 28), 'C': (29, 29), 'B': (30, 127)}[line[11]]
                if not low <= num <= high or said.setdefault(num, ws) != ws:
                    miss.append(f'{m} {row} {sym}: number {num} (its kind {low}-{high}; a phrase each)')
    return miss


def op_rows_asm(screens, events, out):
    """build/rows.asm's bytes, as the banks will have them (build.py's rowproof: each
    row's bank, each part of a RAM row's lines, the shared blocks): every line by its
    index (its fragment, address, colour, r), none over a page, every phrase by its
    columns, the names, all op_want's; the equates of each row's line and part. And rows.json is
    rows.txt's as it is now."""
    t, miss = mkrows.table(), op_lacks()
    if miss:
        return miss
    listed = [ln.split(':')[0].strip() for ln in lines_of(WORDDIR / 'words.txt') if ln.strip() and ln[0] != '#']
    if json.loads(json.dumps(mkrows.build_table(t['version'], listed))) != t:
        miss.append('build/rows.json is not rows.txt\'s: build first (build.py --nodeploy)')
    word = {n: w for w, n in t['wordno'].items()}
    wants = {**op_want('400/800'), **op_want('XL/XE')}

    def proof(name):
        lab = {p[2]: int(p[1], 16) for p in map(str.split, lines_of(BUILD / 'rowproof' / f'rows-{name}.lab')) if len(p) == 3}
        return (BUILD / 'rowproof' / f'rows-{name}.bin').read_bytes(), lab

    def text(b, a):                     # the 40 screen codes at a
        return ''.join(chr(c + 32) for c in b[a - 0xA000:a - 0xA000 + 40]) if (a & 0xFFF) <= 0xFD8 else 'over 4K'

    def shown(b, lab, i):               # index i: its line, by the fragment and by the address; colour; r
        f, at = b[lab['RL_DL'] - 0xA000 + 4 * i:][:4], [b[lab[f'RL_{k}'] - 0xA000 + i] for k in ('LO', 'PG', 'C', 'R')]
        a = f[1] | f[2] << 8
        if f[0] != 0x42 or f[3] or a != at[0] + 256 * (at[1] + (lab['R_LINES'] >> 8)) or (a & 255) > 215 or b[a - 0xA000 + 40] != 255:
            return f'fragment {f.hex()}, address {at[:2]}'
        return text(b, a).rstrip(), at[2], at[3]
    for n, (row, want) in enumerate((r, wants[r]) for r in OPROWS):
        ram = row in OPRAM
        proofs = [proof(f'{n}' + f'p{p}' * ram) for p in range(3 if ram else 1)]
        lab = proofs[0][1]
        firsts = [0, lab['RP_1'], lab['RP_2'], 256] if ram else []
        for sym, (line, ws) in want.items():
            num, b = mkrows.row(row)['results'][sym][0], proofs[0][0]
            cols = [b[lab[f'PW{p}'] - 0xA000 + num] for p in range(lab['PWN'])] + [0]
            if [word[c] for c in cols[:cols.index(0)]] != ws:
                miss.append(f'{row} {sym}: the phrase {cols}, not {ws}')
            p, i = 0, num
            if ram:
                mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
                p = 0 if mask is None else sum(mask >= f for f in firsts[1:3])
                i = lab[f'RX_{sym}'] if mask is None else mask - firsts[p]
            kind = {'O': 'OK', 'N': 'NONE', 'C': 'CANT', 'B': 'BAD'}[line[11]]
            got = shown(*proofs[p], i)
            if got != (line, int(OPCOLOURS[kind][1:], 16), num):
                miss.append(f'{row} {sym}: part {p} index {i}: {got}, not {line!r}, {kind}, {num}')
        part = {'PIA': 1, 'GTIA': 8, 'POKEY': 16, 'SELF': 0, 'ANTIC': 2, **dict.fromkeys(OPRAM, 2)}.get(row, 4)
        eq = {f'ROW_{row}': n, f'LINE_{row}': OPROWS[row][0], f'PART_{row}': part,
              f'PARTR_{row}': mkrows.row(row)['results']['UNSTABLE'][0] if part == 4 else 0,
              'ROWOFF': 0 if row in ('OD8', 'OE0', 'OF0') else 0x40 if row in ('XOS', 'SELF') else 255}
        miss += [f'{k} = {lab.get(k)}, not {v}' for k, v in eq.items() if lab.get(k) != v]
    for n, ws in ((14, ['dead_test', 'pass']), (15, ['check_supply'])):
        miss += [f'row {n}: its phrase'] * ([word[c] for c in proof(n)[0]] != ws)
    b, lab = proof('PAGE')
    for m, o, plan in (('400/800', '8', 3), ('XL/XE', 'X', 0)):     # (the plan's page 4 has the 800's names)
        names = [''] * 24
        for row in op_want(m):
            names[OPROWS[row][0]] = OPROWS[row][1]
        names[0], names[1], names[22:] = op_plan()[plan][0], 'FAULT: RAM', ['NO GO ON: BANK 1 BAD', op_plan()[3][23]]
        at = [('T' + o, 1), ('1', 8), ('O' + o, 3), ('12', 3), ('', 7), ('22', 2)]
        got = [text(b, lab[f'NB_{k}'] + 40 * i).rstrip() if k else '' for k, c in at for i in range(c)]
        miss += [f'{m} names: {got}'] * (got != names)
    verd = {'VD_TEST': 'TESTING', 'VD_PASS': 'PASS', 'VD_MANY': 'MANY FAULTS: CHECK THE POWER SUPPLY',
            'VD_GO': op_plan()[0][22], 'VD_NO1': 'NO GO ON: ZERO PAGE BAD', 'VD_NO2': 'NO GO ON: STACK BAD',
            'VD_NO3': 'NO GO ON: BANK 1 BAD', **{f'VD_F{n}': f'FAULT: {r[1]}' for n, r in enumerate(OPROWS.values())}}
    miss += [f'{k}: {text(b, lab[k]).rstrip()!r}' for k, v in verd.items() if text(b, lab[k]).rstrip() != v]
    # the store: a result a row, and beside it a RAM row's whole mask (all bits: the results page)
    if [lab.get(k) for k in ('ST_RES', 'ST_MASK', 'ST_LEN')] != [0, 16 - lab['ROW_ZP'], 21]:
        miss.append('the store: ST_RES, ST_MASK, ST_LEN')
    return miss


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
    said = {w for r in mkrows.table()['rows'] if r['sym'] in OPGOOD['800'] | OPGOOD['xl'] for v in r['results'].values() for w in v[2]}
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
    self-test's $5000, in its own row); and the bank switch."""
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
            if (op in STACKOPS and pc != 0xA006 or mode[:2] in ('zp', 'in')
                    or mode[:2] == 'ab' and a < 0xA000 or mode[:2] == 'ab' and mnem[:2].upper() == 'ST'
                    and not 0xD000 <= a < 0xD600):
                miss.append(f'bank {b} ${pc:04X}: {mnem} {arg}')
    return miss[:8] or ([] if n > 1500 else [f'{n} instructions'])     # (1,810: the listings read)


class RowRun:
    """Row banks (row.asm) as py65 runs them, {bank: its bytes}: from $A003 with A and Y,
    through XBANK, a word handed back at once, to a bank that isn't given. VCOUNT and WSYNC
    by the cycles (NTSC, no DMA); RANDOM as a POKEY that is there; $FFFB, $E6E7, $E6E8 os's; other reads by read (a function
    of the address), $FF without. The look's third frame is its last (its count in Y, at
    RS_F). Afterwards: writes [(the frame's line, register, value)] of the last frame begun,
    sent (the serial bytes), said [(W_*, Y, S)], end (bank, A)."""

    def __init__(self, img, syms, rs_f, os=(0xE7, 0, 0), read=None):
        self.img, self.syms, self.rs_f, self.read = img, syms, rs_f, read
        self.os = dict(zip((0xFFFB, 0xE6E7, 0xE6E8), os))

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


def op_engine(names, **kw):
    """(RowRun of build/rowproof's banks {bank: name}, their labels by bank)."""
    at = BUILD / 'rowproof'
    lab = {b: labels_of(at / f'{n}.lab') for b, n in names.items()}
    return RowRun({b: (at / f'{n}.bin').read_bytes() for b, n in names.items()}, ridsyms(),
                  {b: v['RS_F'] for b, v in lab.items()}, **kw), lab


def op_line_index(screens, events, out):
    """The engine picks a line by its index, one way for every row (ruling OP-11): row.asm as
    bank 2's three banks, given each of the 256 masks as its test's result, then its other
    lines. The line on the serial console; the page's list, the line's fragment while the
    row above is drawn, the rest while its own is; its colour; its words on both passes with
    S $80 | r; then the next row. On one machine and the other by turns."""
    rowb, miss = ridsyms()['ROWB'], []
    word = {w: n for w, n in mkrows.table()['wordno'].items()}
    own = rowb + 4
    for mi, (m, os) in enumerate((('XL/XE', (0xC0, 0x8D, 1)), ('400/800', (0xE7, 0x8D, 1)))):
        r, lab = op_engine({own: 'eng0', 100: 'eng1', 101: 'eng2'}, os=os)
        want = op_want(m)['B2']
        for sym, (line, ws) in want.items():
            mask = int(sym) if sym.isdigit() else {'OK': 0, 'NORAM': 255}.get(sym)
            if mask is not None and mask % 2 != mi:
                continue
            r.run(own, *((0, mask) if mask is not None else (1, lab[own][f'RX_{sym}'])))
            num = mkrows.row('B2')['results'][sym][0]
            bank = own if mask is None else [own, 100, 101][sum(mask >= lab[own][k] for k in ('RP_1', 'RP_2'))]
            img, bad = r.img[bank], []
            if bytes(r.sent) != line.ljust(40).encode() + b'\r\n':
                bad.append(f'sent {bytes(r.sent)}')
            dl = [(a[0], a[2] | b[2] << 8) for a, b in zip(r.writes, r.writes[1:]) if (a[1], b[1]) == (0xD402, 0xD403)]
            x = 'X' if m == 'XL/XE' else '8'
            frag = img[dl[1][1] - 0xA000:][:4] if len(dl) == 3 else b'\0' * 4
            text = ''.join(chr(c + 32) for c in img[(frag[1] | frag[2] << 8) - 0xA000:][:40]).rstrip()
            if (len(dl) != 3 or dl[0][0] < 248 or dl[0][1] != lab[bank]['DL' + x] or not 81 <= dl[1][0] < 88
                    or not 89 <= dl[2][0] < 96 or dl[2][1] != lab[bank]['DR' + x] or frag[0] != 0x42 or text != line):
                bad.append(f'lists {dl}, {text!r}')
            kind = {'O': 'OK', 'N': 'NONE', 'C': 'CANT', 'B': 'BAD'}[line[11]]
            col = [v for ln, a, v in r.writes if a == 0xD018 and 88 <= ln < 96]
            if col != [int(OPCOLOURS[kind][1:], 16)]:
                bad.append(f'colours {col}')
            say = [(word[w], 4 << 4 | spk << 3 | n, 0x80 | num) for spk in (0, 1) for n, w in enumerate(ws)]
            if r.said != say or r.end != (own + 1, 0):
                bad.append(f'said {r.said}, on to {r.end}')
            miss += [f'{m} {sym}: {b}' for b in bad]
    return miss[:8]


def op_mach(screens, events, out):
    """Every OS in roms.txt, by row.asm's own code (MACH): the page it picks is its machine's;
    a row on one machine's page alone (OD8, XOS) is passed over on the other's."""
    miss, n, rowb = [], 0, ridsyms()['ROWB']
    for ln in lines_of(carttest.ROOT / 'src' / 'common' / 'roms.txt'):
        f = re.match(r'([0-9A-F]{8}) \w+ +(800|xl) +(.*?) *\|', ln)
        if not f:
            continue
        rom = Path(carttest.sysrom(f[1])).read_bytes()[-0x2000:]
        os, n = (rom[0x1FFB], rom[0x6E7], rom[0x6E8]), n + 1
        r, lab = op_engine({rowb + 4: 'eng0'}, os=os)
        r.run(rowb + 4, 0, 0, until=lambda r: any(a == 0xD402 for _, a, _ in r.writes))
        lo = next((v for _, a, v in r.writes if a == 0xD402), None)
        if lo != lab[rowb + 4]['DL8' if f[2] == '800' else 'DLX'] & 255:
            miss.append(f'{f[3]}: not the {f[2]} page')
        for row, on in ((6, '800'), (9, 'xl')):
            r = RowRun({rowb + row: (BUILD / f'dead{rowb + row}.bin').read_bytes()}, ridsyms(), {}, os)
            r.end = None
            r.run(rowb + row, 0, 0, until=lambda r: r.sent)
            if (r.end == (rowb + row + 1, 0)) != (f[2] != on) or bool(r.sent) != (f[2] == on):
                miss.append(f'{f[3]}: row {row} {"passed over" if f[2] == on else "not passed over"}')
    return miss[:8] + ([] if n == 30 else [f'{n} OSes'])


def op_os(crc, screens, events, out):
    """The OS rows' banks, py65 (RowRun), over the OS dump crc: a listed chip by its
    name, any other UNKNOWN; and the seconds a row's test takes."""
    rom, miss, rowb, first = Path(carttest.sysrom(crc)).read_bytes(), [], ridsyms()['ROWB'], []
    m, good, base = ('XL/XE', 'xl', 0xC000) if len(rom) == 0x4000 else ('400/800', '800', 0xD800)
    for n, row in enumerate(OPROWS):
        if row not in OPOS or row not in OPGOOD[good]:
            continue
        r = RowRun({rowb + n: (BUILD / f'dead{rowb + n}.bin').read_bytes()}, ridsyms(), {},
                   [rom[a - base] for a in (0xFFFB, 0xE6E7, 0xE6E8)], lambda a: rom[a - base] if a >= base else 0xFF)
        first.clear()
        r.run(rowb + n, 0, 0, until=lambda r: r.sent and first.append(r.mpu.processorCycles) or 10 in r.sent)
        at, chips = os_rows()[row]
        own = rom[:0x1000] + rom[0x1800:] if row == 'XOS' else rom[at - base:][:len(chips[0][1])]
        k = next((f'K{k}' for k, (_, d) in enumerate(chips) if d == own), 'UNKNOWN')
        got, want = bytes(r.sent).decode('latin-1').strip(), op_want(m)[row][k][0]
        miss += [f'{row}: {got!r}, not {want!r}'] * (got != want)
        print(f"{got}: {(first or [0])[0] / 1789772:.2f} s")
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
    return ('fn', 3 + 8 * len(res) + 75 * bool(after),      # (a round with no RAM: under 75 s)
            functools.partial(_op_rows, m, res, cut, fl, after, blind))


def _op_rows(m, res, cut, fl, after, blind, screens, events, out):
    """Each row, from the switch into its bank to the next row's: the page with its one
    line, whole, in every look of its 3 s, its colour and the verdict's (with ANTIC bad words
    alone, but ANTIC's own row, shown with no colours); its phrase on POKEY (AUDC1's levels,
    the speaker still; none is asked for with POKEY out), then on the speaker (CONSOL bit 3, POKEY's
    level 0): the output is judged, not taken for granted; its line on the serial console,
    once (none with POKEY out). With GTIA out no colours and no speaker: both are GTIA's."""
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
        last, own = sw[i][0], {bank, *range(syms['WORDB'], syms['WORDB'] + syms['WORDN'])}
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
        look, want = (said[0][2] - last) / LPS, mkrows.page(m, {sym: res[sym]})
        flat = dark and sym == 'ANTIC'      # (its own list: no colours, its 3 s counted by the CPU)
        dim = dark and (blind or not flat)
        if not (2 <= look <= 4 if flat else 0 <= look < 0.5 if dark else 2.9 <= look <= 3.9 + 0.4 * (sym == 'XOS')):    # (its 14K)
            miss.append(f'{sym}: {look:.2f} s before its words')
        t0, t1 = last / LPS + 0.45, said[0][2] / LPS - 0.05     # (XOS's read, dark: 0.38 s)
        seen = [[r[3:] for r in sc.splitlines()[1:]] for t, sc in sorted(screens.items())
                if (last / LPS if dim else t0) <= t <= (sw[j][0] / LPS if dim else t1)]
        if not seen or any(p != ([''] if dim else want) and not (dim and len(p) == 1) for p in seen):
            bad = next((p for p in seen if p != want), [])
            miss.append(f'{sym}: {len(seen)} looks; ' + ('a picture' if dim else str(
                [(n, g, w) for n, (g, w) in enumerate(zip(bad, want)) if g != w] or f'{len(bad)} rows')))
        line, text = OPROWS[sym][0], want[OPROWS[sym][0]]
        if not dim and not nogtia:      # COLPF2 in the middle of each row, a frame in mid-look
            f0 = int((last + said[0][2]) / 2 // fl * fl)
            cols = [next((v for ln, r, v in reversed(events) if r == 0xD018 and ln < f0 + 36 + 8 * n), 0)
                    for n in range(24)]
            kind = {'OK': 'OK', 'NO': 'NONE', 'CA': 'CANT', 'BA': 'BAD'}[text[11:13]]
            wc = [colour['TEXT' if flat else {1: 'BAD', line: kind}.get(n, 'TEXT')] for n in range(24)]
            miss += [f'{sym}: the colours {cols}, not {wc}'] * (cols != wc)
    lines = [mkrows.page(m, {sym: r})[OPROWS[sym][0]] for sym, r in res.items()]
    starts = [sent[k:k + len(lines)] for k in (range(len(sent)) if after else (0,))]
    if (set(sent) & set(lines)) if mute else lines not in starts:
        miss.append(f'on the console {sent[:len(lines)]}')
    return miss + [f'on the console: {f!r}' for f in re.findall(r'^serial: (?:OVERRUN|BADCLOCK|COMMAND LOW).*', out, re.M)]


RA_WORD = 3             # speak.asm's
OPMACH = (('', []), ('-xl', XL3), ('-pal', ['--pal']))
CHECKS.update({f'op-word-{k}{x}': ('diag-cart-8mbit.car', m + ['--ram', '0'] + a, [op_word_len(*w)])
               for k, a, w in (('noantic', ['--noantic'], (0.85, 1.05)), ('antic', [], (1, 1))) for x, m in OPMACH})
OPM = {'800': ('400/800', ['--osrom', '@0E86D61D'] + carttest.BUS800), 'xl': ('XL/XE', XL3)}
# Each machine's rows with a test, in the page's order, all good (its OS --osrom's, XL3's).
OPGOOD = {'800': {'PIA': 'OK', 'OD8': 'K0', 'OE0': 'K2', 'OF0': 'K2', 'ANTIC': 'OK', 'GTIA': 'OK', 'POKEY': 'OK'},
          'xl': {'PIA': 'OK', 'XOS': 'K2', 'SELF': 'OK', 'ANTIC': 'OK', 'GTIA': 'OK', 'POKEY': 'OK'}}


def op_res(k, r):
    """Machine k's rows with a test, good but for r's (the PIA bad: no self-test)."""
    return OPGOOD[k] | r | ({'SELF': 'CANT'} if k == 'xl' and r.get('PIA', 'OK') != 'OK' else {})


# A part's checks: the round's rows with its fault, and the simulator's. (ANTIC bad: words
# alone, every row's. The PAL flag against the frame: a PAL machine whose VCOUNT stops at 130.)
OPNORAM = ['--ram', '0']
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
          # a select that lets go in the first round, after its rows (39.5 s, 32.9 s): the second round's
          'late': [('', {'PIA': 'SELECT'}, ['--piaa1', '0', '--piaaat', '42'] + OPNORAM, {'after': 43}),
                   ('-h', {'PIA': 'SELECT'}, ['--piaa1', '1', '--piaaat', '42'] + OPNORAM, {'after': 43})]}
CHECKS.update({f'op-{k}-{part}-line{x}': ('diag-cart-8mbit.car', a + opt, [op_rows(m, op_res(k, r), **(kw[0] if kw else {}))])
               for k, (m, a) in OPM.items() for part, runs in OPLINE.items() for x, r, opt, *kw in runs})
# The OS rows' faults, on the page. (A socket with nothing in it: a 400/800's bus floats
# (BUS800) or holds the address. A bus's sum is another set's about 3 times in 256.)
OPOSLINE = {'800': [('gone-e', {'OE0': 'GONE'}, ['--nochip', 'E000']),
                    ('gone-e-addr', {'OE0': 'GONE'}, ['--nochip', 'E000', '--emptyread', 'addr']),
                    ('gone-d', {'OD8': 'GONE'}, ['--nochip', 'D800']),
                    ('gone-d-addr', {'OD8': 'GONE'}, ['--nochip', 'D800', '--emptyread', 'addr']),
                    ('blank-e', {'OE0': 'GONE'}, ['--romfill', 'E000-F000:FF']),
                    ('unknown-d', {'OD8': 'UNKNOWN'}, ['--rompoke', 'D923=00']),
                    ('unknown', {'OE0': 'UNKNOWN', 'OF0': 'UNKNOWN'}, ['--osrom', '@F28BC97D']),
                    ('alias', {'OE0': 'UNKNOWN'}, ['--romalias', 'E000-F000:11']),
                    ('unstable-e', {'OE0': 'UNSTABLE'}, ['--romflaky', 'E000-F000:3']),
                    ('unstable-f', {'OF0': 'UNSTABLE'}, ['--romflaky', 'F000-10000:1']),
                    ('stuck-d', {'OD8': 'BIT7'}, ['--romstuck', 'D800-E000:8:1']),
                    ('stuck-e', {'OE0': 'BIT3'}, ['--romstuck', 'E000-F000:4:0']),
                    ('stuck1-e', {'OE0': 'BIT4'}, ['--romstuck', 'E000-F000:5:1']),
                    ('swap', {'OE0': 'SWAP2', 'OF0': 'SWAP2'}, ['--swapchips']),
                    ('wset', {'OE0': 'WSET0', 'OF0': 'WSET2'}, ['--romchip', 'E000=@C1B3BB02']),
                    ('mix-repl', {'OE0': 'K4'}, ['--romchip', 'E000=@6B787243']),
                    ('noram', {}, OPNORAM), ('ramc000', {}, OPNORAM + ['--ramc000'])],
            # (a register select stuck: the PIA's row says it, and what needs the PIA can't be tested)
            'xl': [('gone', {'XOS': 'GONE'}, ['--romfill', 'C000-D000:FF', '--romfill', 'D800-10000:FF']),
                   ('unknown', {'XOS': 'UNKNOWN'}, ['--rompoke', 'E123=00']),
                   ('variant', {'XOS': 'UNKNOWN'}, ['--osrom', '@527E72BE']),
                   ('unstable', {'XOS': 'UNSTABLE'}, ['--romflaky', 'F000-10000:1']),
                   ('stuck', {'XOS': 'BIT7'}, ['--romstuck', 'C000-D000:8:1', '--romstuck', 'D800-10000:8:1']),
                   ('noram', {}, OPNORAM), ('1200', {'XOS': 'K5'}, ['--osrom', '@1A1D7B1B']),
                   ('self-gone', {'SELF': 'GONE'}, ['--nochip', 'D000']),
                   ('self-gone-noram', {'SELF': 'GONE'}, ['--nochip', 'D000'] + OPNORAM),
                   ('self-unknown', {'SELF': 'UNKNOWN'}, ['--rompoke', 'D123=00']),
                   ('nopia', {'PIA': 'SELECT'}, ['--piaa1', '0']),
                   ('nopia-unknown', {'PIA': 'SELECT', 'XOS': 'CANT'}, ['--piaa1', '0', '--rompoke', 'E123=00'])]}
CHECKS.update({f'op-{k}-os-{x}': ('diag-cart-8mbit.car', OPM[k][1] + opt, [op_rows(OPM[k][0], op_res(k, r), **(kw[0] if kw else {}))])
               for k, runs in OPOSLINE.items() for x, r, opt, *kw in runs})
# The rows, then the way on: a key in the RAM test's results reaches the suite.
CHECKS.update({f'op-{k}-on{x}': ('diag-cart-8mbit.car', a + opt + ['--kb', f'21:{t}:0.5'],
                                 [op_rows(m, op_res(k, r)), ever('#diag-cart##ram#test', t + 12)])
               for k, (m, a) in OPM.items()
               for x, r, opt, t in (('', {}, [], {'800': 45.5, 'xl': 40}[k]),
                                    ('-nopia', {'PIA': 'GONE'}, ['--nopia'], {'800': 44, 'xl': 38}[k]))})
# A key held from power-on ends no row's words: it is no new press (ruling OP-12: SKCTL =
# 0 restarts the key scan, so the latch goes on only after POKEY has been asked).
CHECKS.update({f'op-{k}-held{x}': ('diag-cart-8mbit.car', a + ['--kb', '21:0:999'] + opt,
                                   [op_rows(m, op_res(k, r), **(kw[0] if kw else {}))])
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
# between the passes, with the speaker's first.
CHECKS.update({f'op-rowkey-{x}': ('diag-cart-8mbit.car', OPM['xl'][1] + ['--kb', f'21:{t}:0.3'],
                                  [op_rows('XL/XE', OPGOOD['xl'], {'PIA': cut}), ('fn', 12, functools.partial(op_press, n, t))])
               for x, n, t, cut in (('tv1', 0, 3.35, 1), ('tv2', 1, 3.9, 2), ('between', 1.5, 4.24175, 3),
                                    ('spk1', 2, 4.5, 3), ('spk2', 3, 5.0, 4))})
# Every known OS by its name (op-os-<its CRC32>).
CHECKS.update({f'op-os-{c}': (None, [], [('fn', 0, functools.partial(op_os, c))])
               for c in re.findall(r'^([0-9A-F]{8}) \w+ +(?:800|xl) ', '\n'.join(
                   lines_of(carttest.ROOT / 'src' / 'common' / 'roms.txt')), re.M)})
CHECKS.update({'op-row-regs': (None, [], [('fn', 0, op_row_regs)]),
               'op-line-index': (None, [], [('fn', 0, op_line_index)]),
               'op-mach': (None, [], [('fn', 0, op_mach)]),
               'op-pia-there': (None, [], [('fn', 0, op_pia_there)]),
               'op-word-regs': (None, [], [('fn', 0, op_word_regs)]),
               'op-page-text': (None, [], [('fn', 0, op_page_text)]),
               'op-page-words': (None, [], [('fn', 0, op_page_words)]),
               'op-rows-asm': (None, [], [('fn', 0, op_rows_asm)]),
               'op-words-recorded': (None, [], [('fn', 0, op_words_recorded)])})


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
    Every word played from the build's banks (WordRun: the bank and entry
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
    if 'RIDWI_' + files[0].stem not in syms:
        print("word banks: FAIL\n  build/ridbanks.asm has no RIDWI_<name>: not this build's")
        return 1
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
    return (len(bad) + static_rid(table) + static_vstuck() + static_piaa()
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
            + static_tables() + static_os_part() + static_bankrule() + static_known_gaps()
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
    (the program banks, the ROM phase's, the word banks, the banks after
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
    build_dead: the program banks from DEADBK, the ROM phase's, the word
    banks to RIDWB + RIDWN - 1, the speaker's bank SPKBK after test 2's,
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
    return sorted((a, n) for n, a in lab.items() if 0x0100 <= a < 0xC000)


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
# and W17 the node page, W13 and W14 a key's flag, W16 the ROM phase's
# flag, W18 a ROM-phase phrase's end; P_PIAF the probe (N2, N3, N5); the
# standalone's sbdone DDRA $FF (its md5).
PIA_SITES = [(r'((CONRAM2\d+\.)?OVERVOLT\d+\.|(TKEYS\d+\.)?WAYS3\d+\.|ROWTEST\d+\.RT_(PIA|XOS|SELF)\d+\.)?P_PIAF\d+\.', 'P_PIAF'),
             (r'ROWTEST\d+\.RT_SELF\d+\.SE_[1O]$', 'SELF'),       # (port B: the self-test in, all back)
             (r'RD_SET$', 'W1'), (r'C_PK$', 'W1'),
             (r'STAGEB$', 'W2-W4'), (r'C(1|23|3|21)[BC]$', 'W5'), (r'C(1|3)U$', 'W6'),
             (r'SB_8F$', 'sbdone'), (r'RA\.(RMACH|MACHTEST\d+\.)', 'W8'), (r'RA\.(MXL|MX_P)$', 'W9'),
             (r'(TK_L|TK_PA|INLINES\d+\.IL_P|SP_SR|SW_SR|LIVE\d+\..*|(TKEYS\d+\.)?WAYS3\d+\.W3_P|S2_HP|S2_HQ3'   # (S2_HQ3: s2_hd's put-back,
              r'|SQ_KR|SQ_NT|SPK_SIL|SQ_QX|SPK_ND)$', 'W10'),   # after its 256 looks' loop: ruling T2b-1; TK_L,
             #   WAYS3's: a turn's three ways, the reader's bank's (romid/rkeys.asm) and a plain bank's (the
             #   three-ways plan's Task 5: lineshow.asm; the plain show's old rule, no PIA write, gone);
             #   SQ_KR and INLINES's: the three ways' read (TK_L and TK_PA: also the standalone's own tick, the three-ways plan's Task 6) (framemac.asm's INLINES: the three-ways plan's Task 4);
             #   SP_SR, SW_SR: a stick's right between a phrase's words (show.asm's spk_n, spkbank2.asm's sw_s);
             #   SQ_NT, SPK_SIL, SQ_QX, SPK_ND: the speaker's beeps' looks' port A, on and off (spkbank.asm's PAON, PAOFF)
             (r'(SPKF|SF_C)$', 'W11'),
             (r'SP_V$', 'W12'), (r'SK_X$', 'W13'), (r'SD_FF$', 'W14'), (r'RID_GO$', 'W16'),
             (r'(RD_N|RD_B|RH_P)$', 'W17'), (r'(RV_E|RV_END|RV_1G|RV_EG)$', 'W18')]


def static_pia_writes(table):
    """Every write to the PIA ($D300-$D303) in every dead bank and the
    standalone (dead_stems(); their listings: lst_stores) is at a site the
    PIA write table lists (PIA_SITES), and P_PIAF (probe.asm: the flow-first
    plan's Task 6) is in the first dead bank (the round's probe), the show
    bank (spk_n's, every word's way back: the flow-first plan's Task 8;
    tick's, each frame before the sticks: Task 13), SPKBK (before POKEY
    out's RAM line: the POKEY-out plan's Task P2; spk_k's, each beep
    before the sticks: Task 13),
    SPKBK2 (before the speaker's turns: SPKBK's, until the flow-first
    plan's Task 12 moved it; and before stage A's sample of stick 1,
    s2_hd: Task 14), the PIA row's bank (its check: row.asm), every display
    bank (rd_v's, before a turn speaks: Task 8; the kernel's row 21, which
    names the sticks' ways only where it passes: the three-ways plan's Task
    5), the turns' key reader's bank (RIDKB: each turn's copy, before port
    A) and every plain bank (its rows' pick at the entry and its look: Task
    5), the console bank (its
    routing: Task 8; twice since Task 11, the round's start with POKEY's
    probes failed taking its own way, cb_pk, the results page), and, in
    framemac.asm's OVERVOLT (over-voltage's fresh
    look with bank 1 bad: the specific-diagnoses plan's Task D1), every
    display bank and the show bank (the frame kernel's row 19) and the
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
    turnbks = {v for k, v in syms.items() if k.startswith('RIDTB_')}   # (the display banks)
    plains = set(plainbanks())
    # (the rows with the PIA's probe: its own, and an XL/XE's OS and SELF-TEST, port B's)
    prows = [pia_row + i for i, r in enumerate(mkrows.table()['rows'])
             if r['sym'] in ('PIA', 'XOS', 'SELF')]
    want_pf = {f'dead{b}' for b in {DEADBK, SHOWBK, syms.get('SPKBK'), syms.get('SPKBK2'),
                                    *prows, syms.get('CONBK'), syms.get('RIDSP'),
                                    syms.get('RIDKB')} | turnbks | plains}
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
                   f'{", ".join(sorted(want_pf))} (the round, spk_n, the routing, rd_v, the '
                   f"speaker's, the PIA row, OVERVOLT's in the kernel and the console bank)")
    turns = {f'dead{b}' for b in turnbks}
    want_n = {f'dead{DEADBK}': 2, f'dead{SHOWBK}': 3, f"dead{syms.get('SPKBK')}": 2,
              f"dead{syms.get('SPKBK2')}": 4,
              f"dead{syms.get('CONBK')}": 3, f"dead{syms.get('RIDSP')}": 2,
              **{t: 3 for t in turns}, **{f'dead{b}': 1 for b in prows},
              f"dead{syms.get('RIDKB')}": len(turns), **{f'dead{b}': 2 for b in plains}}
    odd = {s: k for s, k in pfn.items() if k != want_n.get(s)}
    if odd:
        bad.append(f'P_PIAF {odd} times: twice in the first dead bank (the round, and '
                   f'after the rows), four '
                   f'times in SPKBK2 (sq_eo: the flow-first plan\'s Task 12; s2_hd\'s stick 1: '
                   f'Task 14; s2_dr, the next round\'s door: Task 15; sw_w, the speaker\'s '
                   f'pass: Task PO), twice in SPKBK (sq_o, '
                   f"and spk_k's sticks: the flow-first plan's Task 13), three times in "
                   f"the show bank (the kernel's OVERVOLT, spk_n, tick's sticks: Task 13), "
                   f"three in each display bank (the kernel's OVERVOLT and row 21, "
                   f"rd_v), once a turn in the reader's bank, twice in a plain bank (its rows' "
                   f"pick and its look: the three-ways plan's Task 5), three times in the "
                   f"console bank (the routing, the verdict's OVERVOLT, and the results "
                   f"page's way, cb_pk: the flow-first plan's Task 11), once in the PIA row's")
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
# word player, romid/turn.asm's rd_vk); LIVE's console digit (shown, never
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
    A turn's three ways (the three-ways plan's Task 5: lineshow.asm's WAYS3,
    in the reader's bank, RIDKB, once a turn, and in a plain bank, once: its
    look's, in a counted loop; its rows' pick at the entry reads no input,
    the probes alone): GTIA's answer comes to the reader's bank in V from the display
    bank's frame, so each display bank reaches its rdisp only with V known,
    and set only with G; the reader's bank is walked from $A003 with V clear
    and with V set and G; a plain bank's look forgets every fact at its
    counted turn (PSTURN's PT_O). And in every WAYS3 each input register is
    read once (CONSOL, PORTA, SKSTAT, KBCODE; P_GTIA's own reads aside): a
    group's functions all come from that one read (Task 14's review I1:
    rdisp read CONSOL again after the look that found SELECT or OPTION down
    and went on when the second read matched neither, a line bouncing or let
    go between the reads; the rule then, no GOON with CONSOL or PORTA the
    last read, went with that reader: START and right are theirs now)."""
    syms = ridsyms()
    turnbks = {f'dead{v}' for k, v in syms.items() if k.startswith('RIDTB_')}
    bad, n, reads, w3s = [], 0, 0, 0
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
                if k in ('FRAME', 'SPK_K') or k.endswith('.PT_O'):
                    st = st - {'K', 'G', 'P'}
                st = st | {f for s, f in INPASS if k.endswith(s)}
                st = st - {f for s, f in INFAIL if k.endswith(s)}
            return st

        todo = [(pc, frozenset()) for pc in (0xA000, 0xA003) if pc in code]
        if stem == f"dead{syms.get('RIDKB')}":      # (V: GTIA's answer, from the display bank)
            todo = [(0xA003, frozenset({'V0'})), (0xA003, frozenset({'V1', 'G'}))]
        # each WAYS3: its labels' span, each input register read once in it
        spans = {}
        for k, a in lab.items():
            m = re.match(r'((?:.*\.)?WAYS3\d+)\.', k)
            if m:
                lo, hi = spans.get(m[1], (a, a))
                spans[m[1]] = (min(lo, a), max(hi, a))
        for name, (lo, hi) in spans.items():
            w3s += 1
            got = sorted(f'{arg:04X}' for pc, (b, mnem, mode, arg) in code.items()
                         if lo <= pc <= hi and mnem in INREAD and arg in INREGS
                         and not any(k.endswith(('.GT_1', '.GT_2')) for k in names.get(pc, ())))
            if got != ['D01F', 'D209', 'D20F', 'D300']:
                bad.append(f'{stem} {name}: its input reads {got}, not CONSOL, KBCODE, SKSTAT and '
                           f'PORTA once each')
        seen = set(todo)
        while todo:
            pc, st = todo.pop()
            st = facts_at(pc, st)
            b, mnem, mode, arg = code[pc]
            n += 1
            if stem in turnbks and pc == lab.get('RDISP') and 'V0' not in st and not {'V1', 'G'} <= st:
                bad.append(f"{stem} ${pc:04X}: rdisp reached with V not GTIA's answer of this frame "
                           f'({sorted(st)})')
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
    if w3s != len(turnbks) + len(plainbanks()):
        bad.append(f"{w3s} WAYS3s, not one a turn in the reader's bank and one in each plain bank "
                   f'({len(turnbks)} + {len(plainbanks())})')
    print(f'the dead banks read SKSTAT, KBCODE, CONSOL, TRIG0-1 and PORTA only after their probe on '
          f'every path, at that frame or look (Task 13; KBCODE with them: Task 4; C7\'s look and the key '
          f'it took, LIVE\'s digits and the beeps\' looks behind their masks and Y bit 7 as they are, a '
          f'look\'s down way only to spk_k\'s look, spk_nd or sq_qy; a turn\'s three ways, {w3s} WAYS3s, '
          f'each register read once, GTIA\'s answer carried in V to the reader\'s bank: {reads} reads, {n} steps): '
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
    tools/mksignals.py's lists name, with the design's tries; every dead-test
    code within the tune's 31 positions (Y bits 1-5); and the guide's
    tables (docs/USER-GUIDE.md, between their markers) as the file makes
    them, letter for letter; and the parts' crumbs (the flow-first plan's
    Task 3): none a status colour (green, yellow, red, orange, purple:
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
R_TPG0 = 0x0400 + 0x434          # R_TPG there (a turn's phrase in flight, its page + 1: task AT1)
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
    """The console bank (conbank.asm, CONBK; static_rid walks it as the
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
    the look between a phrase's words on the speaker (sw_sr to sw_on, with
    R_STUCK); and since task AT1 (ruling T12-6: the turns always talk)
    R_TPG ($0834, a turn's phrase in flight: s2_hd's second STA, its third
    instruction, sets it 0 each round; sw_w's reads of it, bank 1
    proved: at sw_m and sw_f right behind TSX and BNE, at sw_s and sw_t
    behind sw_r's TSX, BEQ sw_s); every JMP stays in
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
                    and (lab['S2_DG'] <= pc < lab['S2_DK'] or lab['SW_SR'] <= pc < lab['SW_ON'])
                    or arg == R_STUCK0 and mnem == 'LDA' and mode == 'abs'
                    and lab['SW_SR'] <= pc < lab['SW_ON']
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
                    and lab['S2_DR'] <= pc < lab['SQ_EO']
                    or arg == R_PLAYS0 and mode == 'abs' and (
                        mnem == 'STA' and pc == lab['S2_HD'] + 2
                        # (Task 4: which of s2_hd's two looks this is, 0 again after)
                        or mnem in ('LDA', 'INC', 'STA') and lab['S2_HW'] <= pc < lab['S2_H3']
                        or mnem in ('INC', 'LDA') and lab['S2_D6'] <= pc < lab['SQ_EO'])
                    # (task AT1: a turn's phrase's mark, 0 each round; read by the speaker's
                    # walk behind B1MASK's TSX, TXA, BNE)
                    or arg == R_TPG0 and mode == 'abs' and (
                        mnem == 'STA' and pc == lab['S2_HD'] + 5
                        or mnem == 'LDA' and pc == lab['SW_M'] + 4
                        and code[pc - 0xA004:pc - 0xA001] == b'\xBA\x8A\xD0'
                        or mnem == 'LDA' and pc == lab['SW_F'] + 3
                        and code[pc - 0xA003:pc - 0xA001] == b'\xBA\xD0'
                        or mnem in ('LDA', 'LDX') and pc in (lab['SW_S'], lab['SW_T'])
                        and code[lab['SW_R'] - 0xA000:lab['SW_R'] - 0xA000 + 3]
                        == bytes([0xBA, 0xF0, lab['SW_S'] - lab['SW_R'] - 3])))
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
                hw.floatnoise = True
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
SHOWBK = DEADBK + 1               # the show bank: its rid_go
# logic.asm's RMC0 (the machine test's look at $C000-$CFFF): its write
# test at $C000 (RAM there: a 400/800), the
# byte read back and put back: lda $C000 / tax / eor #$FF / sta $C000 /
# cmp $C000 / stx $C000. Its STA (offset 6) and STX (12) are the ROM phase's
# only writes to where RAM may be.
MACHINE_TEST = bytes.fromhex('AD00C0AA49FF8D00C0CD00C08E00C0')
MACHINE_WRITES = (6, 12)
WRITES = ('STA', 'STX', 'STY', 'INC', 'DEC', 'ASL', 'LSR', 'ROL', 'ROR')


def static_rid(table):
    """The 8 Mbit's ROM phase runs with no RAM at all: its banks (RIDBK on,
    RIDN of them: build.py's build/ridbanks.asm; the speech bank, RIDSP,
    then the console bank, CONBK, the turns' key reader's, RIDKB, then the
    plain banks, RIDPB_<n>, the last) and the word banks it plays (RIDWB on, RIDWN of them) from their
    entries ($A000 cold, $A003 phase), and the show bank's ways in (rid_go:
    RIDGO, on to the machine test's banks; spk_n's way to the speech bank,
    up to sp_v, where
    v0.15's word path goes on, and to sh_ovn, the tune's start after the
    over-voltage line: Task D1). Every instruction reachable (branches and
    jumps followed, a path ending at a jump to XBANK or to itself, or at a
    stop) uses no stack (nor TXS: S holds bank 1's result), no zero-page or
    indirect addressing, no unknown opcode, no RAM operand (below $A000),
    writes nothing to the cartridge ($A000-$BFFF) nor to $C000-$CFFF or
    $D800-$FFFF (RAM on a 400/800 with RAM at $C000, or on an XL/XE with
    the OS switched out), but the machine test's write test (MACHINE_TEST,
    which puts
    the byte back); the chips at $D000-$D7FF may be written. Its jumps stay
    in the bank's code: up to the font ($A000-$BBFF: a display bank, a
    plain bank), in a read bank or the console bank (no font) up to $BEFF,
    in the speech bank up to the suite's "hello" (its label RS_HELLO: the
    bank-budget study's BB1 put it there, data), in a word bank up to its
    words (its label WDATA: the samples follow the code). (The OS ROM at $C000-$FFFF may be read: the ROM
    phase reads the ROM.)
    The ROM phase's kernel show runs only with no RAM anywhere: DDRA, DDRB
    and S are nonzero, so a BNE or BEQ right after LDA DDRA, LDA DDRB,
    TSX, TXA or TSX (RAMOK's: a turn's looks at R_STUCK and R_STKM, the
    inputs held at the round's start, behind it since the flow-first plan's
    Task 14: lineshow.asm's WAYS3, in the reader's bank and the plain
    banks, and the kernel's row 21) goes
    one way along that path (the frame kernel's RAM-passed
    rows, shared with the show bank, are not reached, nor OVERVOLT's look
    at stage A's results, framemac.asm: its B1MASK, BNE). With POKEY out the
    turns run with the RAM good too (the POKEY-out plan's Task P2, from
    SPKBK's sq_eo): always on the plain show then (the clock probe's
    P_TIMER can't pass), whose banks read no RAM result but, with S 0,
    R_STUCK and R_STKM, bank 1's page, proved that round. And with
    the PIA bad (the bad-PIA round's NOPIABK and SPKNPBK, the flow-first
    plan's Task 8: their ways in walked too, rid_go and NOPIABK's spk_n up
    to sh_ovn) the turns run with bank 1 proved too (S 0): their kernel show
    then reads stage A's rows from $0400, RAM this round proved (not walked
    here: the same frame kernel as the show bank's). A walk stops at the
    show bank's and NOPIABK's handover (the flow-first plan's Task 9: spk_n
    takes the "go on" Y, SN_GO, from a turn's fresh press by way of the
    console bank, and hands over behind RAMOK, S 0: bank 1 proved; the
    hand-over and its $033D-$033F are static_handover's).
    Since task AT1 (ruling T12-6: the turns always talk) the ROM phase has
    one RAM byte, R_TPG ($0834, bank 1's page: a turn's phrase in flight,
    its node page + 1), on the S 0 side of a TSX and its branch alone,
    which the walk above (S not 0) never takes: so its sites are checked
    byte for byte: every display bank's rd_vf (TSX, BNE +8, LDA #page + 1,
    STA R_TPG, JMP rd_ns) and rid_hd (TSX, BNE +5, STX R_TPG, BEQ), the
    speech bank's rv_pg (TSX, BEQ to rv_r: LDX R_TPG, DEX, BEQ) and rv_k
    (TSX, BNE, STX R_TPG, LDA R_STUCK), and the show bank's spk_n at sp_nf
    and sp_m (TSX, TXA, BNE, LDA R_TPG) and at sp_w, a turn's way out (TSX,
    BNE, LDA R_TPG, BEQ +5, LDX #RIDSP, JMP XBANK). (SPKBK2's are
    static_spkbk2's.)"""
    syms = ridsyms()
    first, count, rb = syms['RIDBK'], syms['RIDN'], syms['RIDRB']
    lab = {}
    for line in lines_of(BUILD / f'dead{SHOWBK}.lab'):
        p = line.split()
        if len(p) == 3:
            lab[p[2].upper()] = int(p[1], 16)
    walks = [(SHOWBK, [lab['RID_GO'], lab['SPK_N']], 0xBC00,
              {lab['SP_V'], lab['SH_OVN'], lab['HANDOVER']})]
    for key, entries, stops in (('NOPIABK', ('RID_GO', 'SPK_N'), ('SH_OVN', 'HANDOVER')),
                                ('SPKNPBK', ('RID_GO',), ())):
        nl = labels_of(BUILD / f'dead{syms[key]}.lab')
        walks.append((syms[key], [nl[e] for e in entries], 0xBC00, {nl[t] for t in stops}))
    pb = plainbanks()                  # (a plain bank has the font too: romid/plain.asm)
    hello = labels_of(BUILD / f"dead{syms['RIDSP']}.lab")['RS_HELLO']   # (BB1: data after it)
    walks += [(bank, [0xA000, 0xA003],
               hello if bank == syms['RIDSP'] else 0xBF00 if bank >= rb and bank not in pb
               else 0xBC00, set()) for bank in range(first, first + count)]
    for bank in range(syms['RIDWB'], syms['RIDWB'] + syms['RIDWN']):
        wdata = next(int(p[1], 16) for ln in lines_of(BUILD / f'dead{bank}.lab')
                     for p in [ln.split()] if len(p) == 3 and p[2].upper() == 'WDATA')
        walks.append((bank, [0xA000, 0xA003], wdata, set()))
    n, bad = 0, []
    for bank, entries, top, stops in walks:
        code = (BUILD / f'dead{bank}.bin').read_bytes()

        def machine(at):
            return any(at >= o and code[at - o:at - o + len(MACHINE_TEST)] == MACHINE_TEST
                       for o in MACHINE_WRITES)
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
            store = mnem in WRITES and mode in ('abs', 'abx', 'aby')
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
                       if store and (arg <= 0xCFFF and hi >= 0xC000 or hi >= 0xD800)
                       and not machine(pc - 0xA000) else None))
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
    tl, th, any_ = R_TPG0 & 0xFF, R_TPG0 >> 8, None

    def site(bank, lb, name, pat):
        """Bank's bytes at label name are pat (None: any byte)."""
        code, a = (BUILD / f'dead{bank}.bin').read_bytes(), lb.get(name)
        if a is None or any(p is not None and code[a - 0xA000 + i] != p for i, p in enumerate(pat)):
            bad.append(f'bank {bank} {name}: not R_TPG\'s bytes there (task AT1)')
    tb = sorted(v for k, v in syms.items() if k.startswith('RIDTB_'))
    for bank in tb:
        tlab = labels_of(BUILD / f'dead{bank}.lab')
        ns = tlab.get('RD_NS', 0)
        site(bank, tlab, 'RD_VF', [0xBA, 0xD0, 8, 0xA9, any_, 0x8D, tl, th, 0x4C, ns & 0xFF, ns >> 8])
        if not 1 <= (BUILD / f'dead{bank}.bin').read_bytes()[tlab.get('RD_VF', 0xA000) - 0xA000 + 4] <= 4:
            bad.append(f'bank {bank} RD_VF: R_TPG not a page + 1 (1-4)')
        site(bank, tlab, 'RID_HD', [0xBA, 0xD0, 5, 0x8E, tl, th, 0xF0])
    sl = labels_of(BUILD / f"dead{syms['RIDSP']}.lab")
    site(syms['RIDSP'], sl, 'RV_PG', [0xBA, 0xF0, sl.get('RV_R', 0) - sl.get('RV_PG', 0) - 3 & 0xFF])
    site(syms['RIDSP'], sl, 'RV_R', [0xAE, tl, th, 0xCA, 0xF0])
    site(syms['RIDSP'], sl, 'RV_K', [0xBA, 0xD0, any_, 0x8E, tl, th,
                                     0xAD, R_STUCK0 & 0xFF, R_STUCK0 >> 8, 0x29, 4])
    for name in ('SP_NF', 'SP_M'):
        site(SHOWBK, lab, name, [0xBA, 0x8A, 0xD0, any_, 0xAD, tl, th])
    site(SHOWBK, lab, 'SP_W', [0xBA, 0xD0, any_, 0xAD, tl, th, 0xF0, 5, 0xA2, syms['RIDSP'],
                               0x4C, XBANK & 0xFF, XBANK >> 8])
    print(f'ROM phase, banks {first}-{first + count - 1} (read banks from {rb}, the speech '
          f"bank {syms['RIDSP']}), its word banks {syms['RIDWB']}-"
          f"{syms['RIDWB'] + syms['RIDWN'] - 1} and the show bank's rid_go and spk_n: "
          f"{n} instructions; R_TPG's sites in {len(tb)} display banks, the speech bank and "
          f"the show bank, each behind a TSX and its branch: {'PASS' if not bad else 'FAIL'}")
    for m in bad[:20]:
        print(' ', m)
    return len(bad)


def all_roms():
    """--all-roms: the ROM phase (8 Mbit, no RAM) over every OS ROM: a
    check per 10K or 16K ROM of src/common/roms.txt (mkromid.load; its 2K
    FP chips are the 10K sets' $D800 chips) and per other 10K or 16K file in
    _sysroms (mkromid.SYSROMS, read as data, run as the OS ROM). A 16K file
    is an XL/XE's one chip (--xl): a listed ROM's name on every region,
    PASS for Atari, else NOT ATARI; any other file UNKNOWN on every region,
    but one equal to a listed XL/XE ROM everywhere except $D000-$D7FF (the
    self-test area, not read with no RAM: the design's result) reads as
    that ROM, and a NOTE names it every run.
    A 10K file is a 400/800's three chips (no --xl), each its own: a socket
    holding a listed chip shows it (PASS or NOT ATARI; an Atari set whose
    other socket holds another set's WRONG SET, told as R8WSET tells it, by
    the other socket's p1 alone (FX11); the other socket's chip SWAP), any
    other socket UNKNOWN. A region's own reads come first: the
    bytes of a floating bus NOT THERE, a bit never 1 (else never 0) BAD BIT
    n. Every other line of the region's turn: never in row 9, 0-45 s
    (the turn's row: NOPASS's note says why not anywhere on the screen).
    {name: check}, name all-<CRC32>; {name: the file's name}; and {name:
    its NOTE}."""
    import re
    import zlib
    from functools import reduce
    import mkromid as M
    roms = M.load()
    listed = {r.crc32: r for r in roms if r.fit in ('800', 'xl')}
    files = {}
    for f in sorted(M.SYSROMS.glob('* - CRC *.rom')):
        m = re.search(r' - CRC ([0-9A-F]{8})\.rom$', f.name)
        d = f.read_bytes()
        if m and len(d) in (0x2800, 0x4000):
            if zlib.crc32(d) != int(m.group(1), 16):
                sys.exit(f'--all-roms: {f.name}: its bytes CRC32 ${zlib.crc32(d):08X}')
            files[int(m.group(1), 16)] = (f.name, d)
    gone = [f'{c:08X}' for c in listed if c not in files]
    if gone:
        sys.exit(f'--all-roms: not in {M.SYSROMS}: {", ".join(gone)}')
    lines = {t: ls for t, ls, _ in M.turns(roms)}
    socks = {r: M.socket(roms, r) for r in ('D8', 'E0', 'F0')}
    xl = {t: r for t, r in M.XL_TURNS}
    o8 = {t: r for t, r in M.O_TURNS}

    def own(r, b):
        if b == M.floating(r):
            return 'NOT THERE'
        o, a = reduce(int.__or__, b), reduce(int.__and__, b)
        n = next((n for n in range(8) if not o >> n & 1), None)
        n = n if n is not None else next((n for n in range(8) if a >> n & 1), None)
        return None if n is None else f'BAD BIT {n}'

    def chip(r, b):
        return next((c for c in socks[r] if c.data == b), None)

    xlroms = [r for r in roms if r.fit == 'xl']
    checks, names, notes = {}, {}, {}
    for crc, (fname, d) in files.items():
        base = 0xC000 if len(d) == 0x4000 else 0xD800
        part = {r: d[lo - base:lo - base + n] for r, (lo, n) in M.REGIONS.items() if lo >= base}
        want = {}
        if base == 0xC000:
            rom = listed.get(crc)
            if rom is None:             # a listed ROM's every byte the ROM phase reads
                rom = next((x for x in xlroms
                            if all(M.region(x, r) == part[r] for r in xl.values())), None)
                if rom:
                    notes[f'all-{crc:08X}'] = (
                        f'NOTE: {crc:08X} {fname} reads as {rom.screen.strip()} '
                        f'(${rom.crc32:08X}): differs only in $D000-$D7FF, the self-test '
                        'area, not read with no RAM')
            for t, r in xl.items():
                lab, o = M.label(r), own(r, part[r])
                want[t] = (M.line(lab, o) if o else M.line(lab, 'UNKNOWN') if rom is None
                           else M.line(lab, rom.screen, 'PASS' if rom.kind == 'atari' else 'NOT ATARI'))
        else:
            for t, r in o8.items():
                lab, o, c = M.label(r), own(r, part[r]), chip(r, part[r])
                other = M.OTHER.get(r)
                swap = chip(other, part[r]) if other else None
                if o:
                    want[t] = M.line(lab, o)
                elif c and other and c.rom.kind == 'atari':     # an Atari set: the other socket's
                    k = socks[r].index(c)
                    sets = [M.crc8(x.data) for x in socks[other] if x.rom.kind == 'atari']
                    p1 = M.crc8(part[other])
                    mixed = p1 != sets[k] and p1 in sets
                    want[t] = M.line(lab, c.rom.screen, 'WRONG SET' if mixed else 'PASS')
                elif c:
                    want[t] = M.line(lab, c.rom.screen, 'PASS' if c.rom.kind == 'atari' else 'NOT ATARI')
                elif swap:
                    want[t] = M.swapline(lab, other, swap.rom.screen)
                else:
                    want[t] = M.line(lab, 'UNKNOWN')
        name = f'all-{crc:08X}'
        checks[name] = ('diag-cart-8mbit.car',
                        ['--ram', '0', *(['--xl'] if base == 0xC000 else []), '--osrom', f'@{crc:08X}'],
                        [(10, 45, w) for w in want.values()]
                        + [(45, '! 9|' + x) for t, w in want.items() for x in lines[t] if x != w])
        names[name] = f'{"listed" if crc in listed else "other"}, {fname}'
    return checks, names, notes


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


def static_bankrule():
    """kernelshow()'s and noplain()'s bank rule (no plain bank entered in
    the window) on made-up cartridge: lines, the plain banks {7} (and none):
    it passes only with a plain bank set and a bank entered in the window,
    none of them plain (the round 2 re-review of the plain show, M4: an
    empty log passed). The misses, counted."""
    g = globals()
    keep = g['plainbanks']
    bad = []
    cases = (('bank 5 at 12 s', {7}, 'cartridge: 12.0 s bank 5', True),
             ('bank 7 at 12 s', {7}, 'cartridge: 12.0 s bank 5, 12.5 s bank 7', False),
             ('an empty log', {7}, '', False),
             ('no cartridge: line', {7}, 'serial: PIA OK', False),
             ('bank 5 at 5 s alone', {7}, 'cartridge: 5.0 s bank 5', False),
             ('no plain banks', set(), 'cartridge: 12.0 s bank 5', False))
    try:
        for name, pb, out, ok in cases:
            g['plainbanks'] = lambda pb=pb: pb
            for what, fn in (('noplain', noplain(10, 150)[2]),
                             ('kernelshow', kernelshow(10, 150, 0)[2])):
                miss = fn({}, [], out)
                if (not miss) != ok:
                    bad.append(f'{what}(10, 150) on {name}: {miss or "a pass"}, '
                               f'{"a pass" if ok else "a miss"} wanted')
    finally:
        g['plainbanks'] = keep
    print(f'the bank rule (kernelshow(), noplain()): a pass only with plain banks known and a '
          f'bank entered in the window, none plain: {"PASS" if not bad else "FAIL"}')
    for m in bad:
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


def run_parallel(checks, names, about=None, jobs=None):
    """carttest.run's checks, jobs at once (None: one per core; each its own
    simulator): the misses, counted; a line per check, PASS or FAIL (and
    about[name]), a failed check's block, and the totals."""
    names = names or list(checks)
    bad, fails = 0, []
    for name, b, out in suitepool.each(carttest.captured,
                                       [(n, checks[n], 0.5) for n in names], jobs):
        head, _, rest = out.partition('\n')
        print(head + (f'   ({about[name]})' if about else ''))
        if b:
            print(rest, end='')
            fails.append(name)
        bad += b
        sys.stdout.flush()
    print(f'{len(names) - len(fails)} PASS, {len(fails)} FAIL'
          + (': ' + ' '.join(fails) if fails else ''))
    return bad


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
    if '--all-roms' in args:
        checks, about, notes = all_roms()
        names = [a for a in args if a != '--all-roms'] or list(checks)
        for n in names:
            if n in notes:
                print(notes[n])
        sys.exit(1 if run_parallel(checks, names, about, jobs) else 0)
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
