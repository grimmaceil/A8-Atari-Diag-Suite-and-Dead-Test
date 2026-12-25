#!/usr/bin/env python3
"""The signals (the signal grammar's G11): src/common/signals.txt, every
sound and colour the programs give, makes the tone tables, the guide's
tables and the checks' expectations, so none is written by hand.
tools/build.py runs it before anything is assembled.

  python tools/mksignals.py                 read and check the file only
  python tools/mksignals.py --asm FILE      the tone tables as MADS macros
                                            (build/signals.asm)
  python tools/mksignals.py --json FILE     the elements, the colours and
                                            every code expanded to its notes
                                            (build/signals.json)
  python tools/mksignals.py --guide FILE --check
                                            the guide's tables (between its
                                            markers) as the file makes them:
                                            exit 1 where one differs
  python tools/mksignals.py --guide FILE --write
                                            rewrite them from the file
  python tools/mksignals.py --g2            G2: no two messages share a
                                            rhythm, but the pairs on the
                                            lists (G2_SHARED, G2_V16), and
                                            the design's tries
  python tools/mksignals.py --positions     every code of the 8K standalone
                                            dead test within its 31 tune
                                            positions, and every note it
                                            plays a kind of its table
                                            (DEAD_STD)
  python tools/mksignals.py --crumbs        the parts' crumbs: none a status
                                            colour (STATUS), no two parts'
                                            the same
  --signals v16                             take every [alternates] row:
                                            v0.16's sounds (for --asm,
                                            --json, --g2, --positions)
  --signal NAME=v16                         take one (closer=v16; repeatable)

Exit 1 on a file it can't read, a guide table that differs, a G2 clash
not on the lists, a standalone's code over 31 positions or with a note no
kind of its table plays, a code the 8 Mbit dead test's strings can't hold
(codeseq), or a part's crumb that is a status colour or another part's.

The file's form is in its own head. What this tool adds:
- The tables' layout: which elements each program's tone table holds, in
  the order its code numbers its kinds (SUITE: report.asm's tt_*,
  defs.asm's T_*; DEAD_STD: the 8K standalone's sk_* and show.asm's T_*),
  and how each table writes a value:
  - the suite (report.asm): tt_frq AUDF, tt_col the flash colour, tt_len
    and tt_gap in units (256 scan lines, timed by its delay); a kind under
    RPSYS, RPNOTE or RPMARK only where report.asm assembles it so (each
    with the ones before it: the kinds are numbered in order); SG_TT_HOLD
    and SG_TT_HOLDE, the first kind whose quiet keeps its flash colour and
    the one past the last (the rest go black: tone writes C_BLACK after a
    note), so those kinds are one run (the notice's); and SG_SU_G3L,
    SG_SU_GSL, the scan lines of quiet the suite's code waits after a
    note's own (g1's), so the quiet is g3's (in fours, G5) or gs's (its
    1.4 s, G6) in all (report.asm's run);
  - the 8 Mbit dead test (code.asm): no table of kinds by hand. codeseq
    takes each code's notes from its [codes] row's own expansion and
    numbers the kinds it meets, an element with the quiet after it: a
    CNOTE line each (AUDF, AUDCTL's bit 0 for the 15 kHz clock, the
    speaker's Hz, the note's and the quiet's units), and the codes as
    strings of those numbers (CODES, cs_pre, cs_wt, cs_wh);
  - the 8K standalone dead test (show.asm): DEAD_STD's kinds
    with the alternates it always takes (STANDALONE: no room for the new
    sounds), every note and gap at 64 kHz (its TIMERX writes AUDCTL $08):
    SG_STD_FRQ, _COL, _LNL/H (units x 1042 - 1), _GPL/H (the same; 0).
  Each program's first table macro checks the code's kind numbers against
  the layout (an .error), so a kind moved in one and not the other stops
  the build.
- The parts' colours ([colours]' part rows: the flow-first plan's Task 3):
  build/signals.asm's PC_<PART>, the part's own colour (its flash: d3
  Task 17), and CRUMB_<PART>, its crumb (the border while a test of the
  part runs: lda #CRUMB_<PART> / sta COLBK at the test's start); none a
  status colour (STATUS: crumbrule, --crumbs).
- The alternates (v0.16's sounds, the design's "Keeping v0.16's sounds"):
  build/signals.asm holds this build's tables and flags, SG_<NAME>_V16 =
  1 for an alternate taken, else 0, and under .ifdef SG_ALT every
  alternate's: build.py's rot check assembles code with SG_ALT, so each
  stays assemblable without a second build.
- The guide's tables ([guide]) and G2's lists (G2_SHARED, G2_V16).
"""
import argparse
import functools
import hashlib
import itertools
import json
import re
import sys
from collections import namedtuple
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIGNALS = ROOT / 'src' / 'common' / 'signals.txt'
LINES_PER_S = 15700             # NTSC scan lines a second
UNIT = 256                      # a table unit, in scan lines: 16.3 ms
CLOCKS = {64: 63921, 15: 15700}             # POKEY's clocks, Hz (AUDCTL bit 0)
AUDCTL = {64: 0x08, 15: 0x09}               # the dead test's per note (voices 3+4 joined)
PER_UNIT = {64: 1042, 15: 256}              # the joined timer's counts a unit
SUITE_SPK = LINES_PER_S / 16    # Hz: the suite's speaker (report.asm's delay
                                # flips CONSOL every 8 scan lines), every note
PROGS = ('dead', 'suite')
ELCOLS = ('hz', 'clock', 'audf', 'speaker', 'length', 'flash', 'after', 'quiet')
CODECOLS = ('meaning', 'shape', 'status', 'part', 'phrase', 'screen', 'serial', 'images')
MAXPOS = 31                     # the 8K standalone's tune positions: Y bits 1-5 (show.asm's
                                # skind; position 31 is the one past a 30-long code's end)
# The status colours ([colours]' names): the steady border says how it went
# (G14: red, green and yellow; purple, waiting for an answer; orange, the
# friendly warning). No part's crumb is one of them (the flow-first plan's
# Task 3: crumbrule), so a crumb never reads as a result.
STATUS = ('green', 'yellow', 'red', 'orange', 'purple')

# The tables' layout: (the code's name for the kind, the element or tune,
# the assembler condition it is under). A tune takes a kind a note.
SUITE = [('T_ALONG', 'long', None), ('T_BSHORT', 'short', None), ('T_END', 'closer', None),
         ('T_J1', 'charge', None), ('T_GBEEP', 'passbeep', None), ('T_DM1', 'doom', None),
         ('T_RLONG', 'rlong', 'RPSYS'), ('T_RSHORT', 'rshort', 'RPSYS'),
         ('T_N1', 'notice', 'RPNOTE'), ('T_MK1', 'marker', 'RPMARK')]
# The suite's notes that the code's quiet follows (report.asm's run: g1 after
# each, the table's, then SG_SU_* more): where, what, the closer and the pass
# beeps; each must have g1's quiet after it.
SUITE_RUN = ('long', 'short', 'rlong', 'rshort', 'closer', 'passbeep')
# The 8K standalone dead test's kinds (show.asm's T_*: v0.16's table, its tune's
# positions in Y's bits 1-5).
DEAD_STD = [('T_ALONG', 'long', None), ('T_BSHORT', 'short', None), ('T_END', 'closer15', None),
            ('T_J1', 'charge', None), (None, 'passbeep', None), ('T_DM1', 'doom', None),
            ('T_PAUSE', 'pause', None), ('T_RLONG', 'rlong', None), ('T_RSHORT', 'rshort', None)]
# The 8 Mbit dead test's codes (src/deadtest/code.asm: the one-page plan's Task 7), a
# name each (CD_<NAME>, the page's rows that play it: page.asm's pg_cd): its [codes] row
# and the parameters that are the row's own. What is left is "what", the count of
# its short beeps, m: a RAM bank's lowest bad bit + 1, row 20's d + 1, and none (0) where no
# bit is named, NOBIT's row; an OS chip's part, p; a chip's own count (CM_<NAME>).
# A code is cut where its first short beep comes (WHAT), or its closer: before it the
# code's own start, the same for every m (16 notes at most: code.asm's place); from it on
# a string that only m picks, shared by every code with the same ones.
CODES = [('B1', '20', {'n': 1}), ('B2', '20', {'n': 2}), ('B3', '20', {'n': 3}), ('PIA', '26', {}),
         ('POKEY', '27', {}), ('ANTIC', '28', {}), ('GTIA', '29', {}), ('OS', '25', {})]
NOBIT = '21'
WHAT = ('short', 'rshort')
CYCLES = 105                    # the CPU's cycles a scan line with the screen off (ANTIC's
                                # refresh takes 9 of 114): code.asm counts its notes in them
# The alternates the 8K standalone dead test always takes: it has no room
# for the longer closer's code, the marker, the parts, the fours or the
# kinds they need, so it keeps v0.16's closer, doom's quiet, its
# (unplayed) pass beep, its chip codes, its counts played straight and
# bank 1 with no RAM as D0, every note and gap at 64 kHz (show.asm's
# STANDALONE TIMERX), in v0.16's table (DEAD_STD). Its tables are made
# from these, never by hand, and its flags (SG_STD_<NAME>_V16, all 1) pick
# v0.16's code in show.asm.
STANDALONE = ('closer.v16', 'doomgap.v16', 'passbeep.v16', 'chipcodes.v16', 'grouping.v16',
              'bank1noram.v16')

# G2 ("no two messages share a rhythm"): a rhythm is a message's notes'
# lengths, in order (G1: "every code can be read from counts and lengths
# alone"): pitch, colour and the quiet between notes aside. A message is a
# code row with its parameters (the same row and values in both programs
# is one message where both play it alike; where they play it apart, one
# a program, with prog=dead or prog=suite among its parameters), or
# several faults of one row played together (a row whose shape has {...}:
# every set of two, ROW*). Rows 5 and 6 (doom alone
# and the closer alone) are the parts every code opens and ends with, not
# messages of their own (doom alone is row 32's).
#
# Two messages may share a rhythm only on an entry of these lists:
# - G2_SHARED: on purpose, for good (the design's "Rows that share a rhythm
#   on purpose");
# - G2_V16: v0.16's own clashes, each until the task that ends it. Empty
#   since the signals' Task 16a (the suite's codes: the marker, each fault
#   an item with its own closer); the signals' Task 15 took out the dead
#   test's.
# An entry is (side, side, why) in G2_SHARED, (side, side, why, until) in
# G2_V16, OWN after for a row's own. A side is a list of S(ROW, SAYS,
# PARAM=VALUE...): row ROW's messages (ROW*: two of its faults played
# together, each fault matching) with the parameter values S fixes (and
# prog=dead or prog=suite, a program's, where the two play the row
# apart), and
# what each one says, SAYS = 'L:S', L long beeps and S short, each a count
# of the message's parameters ('1', 'n', 'd+1'; ROW* says its faults'
# longs, the same for each, and their shorts summed; faults in two banks
# are two items, none of S's messages). An entry allows a pair only with
# one message on each side, both saying the same L:S (an entry with no
# SAYS, for selectors of one message each: any two), so a shape that loses
# or gains a count, and so plays one message's rhythm for another's, is a
# clash on no list. And only across rows: two messages of one row (a row
# and its several faults are one row) share only on an entry marked OWN,
# which allows nothing across rows.
Sel = namedtuple('Sel', 'row fixed says')


def S(row, says=None, **fixed):
    """A side's messages in a G2 list entry (see above)."""
    return Sel(row, tuple(sorted(fixed.items())), says)


OWN = 'own'
# bank 1 (n=1), zero page and the stack: 1 long, d+1 short
RAM1 = [S('20', '1:d+1', n=1), S('22', '1:d+1'), S('23', '1:d+1')]
G2_SHARED = [
    ([S('21', 'n:0'), S('24', '1:0'), S('31', 'n:0')], [S('21', 'n:0'), S('24', '1:0'), S('31', 'n:0')],
     "n long, no short, the closer: all of n bad, no bit named (the design's rows 21, 24 and "
     '31; the dead test and the suite never in the same program)'),
    (RAM1, RAM1, "bank 1's bit d, the zero page's bit d and the stack's bit d: one code (ruling "
     "R78: the zero page and the stack are bank 1's RAM, so the beeps say bank 1, bit d, and "
     "the screen and the words say which page; the design's rows 20 with n=1, 22 and 23)"),
]
# (Rows 25 and 30, the design's "marker, 1 long, n short", don't share: test
# 1's items aren't the OS chip's parts (1 the OS reads differently twice, 2
# BASIC, 3 an OS ROM unknown, 4 the character set; the parts 1 $C000, 2
# $D800, 3 $E000, 4 $F000), so row 30's where is two long: the signals'
# Task 16a, as the design's note on them says.)
G2_V16 = []
# The marker (two blips: "a chip, not RAM"; the signals' Task 15: the
# [elements] tune marker): G2's try takes its notes out of the chips'
# codes to show it is what tells them from the suite's banks.
MARKER = ('marker',)


class Bad(Exception):
    pass


def units(secs):
    """Seconds as whole table units, the nearest."""
    return int(secs * LINES_PER_S / UNIT + 0.5)


def usecs(u):
    """Table units as seconds."""
    return u * UNIT / LINES_PER_S


def rows(text):
    """{section: [(line number, row text)]}: comments and blank lines out."""
    out, sec = {}, None
    for n, ln in enumerate(text.splitlines(), 1):
        ln = re.sub(r'(^|\s)#(\s.*)?$', '', ln).strip()
        if not ln:
            continue
        m = re.fullmatch(r'\[(\w+)\]', ln)
        if m:
            sec = m[1]
            out.setdefault(sec, [])
        elif sec is None:
            raise Bad(f'line {n}: a row before any [section]')
        else:
            out[sec].append((n, ln))
    return out


def seconds(v, gaps, n):
    """A length or quiet: seconds, or a [gaps] name."""
    if v in gaps:
        return gaps[v]
    try:
        return float(v)
    except ValueError:
        raise Bad(f'line {n}: {v!r} is neither seconds nor a [gaps] name') from None


def alternates(sec, elnames, codeids, gapnames):
    """[alternates]: {name: [(line, target, value)]}, every target checked
    (an element's column, a code's column, a gap's seconds, or code: where
    the code keeps v0.16's way under the flag)."""
    out = {}
    for n, ln in sec:
        p = [x.strip() for x in ln.split('|')]
        if len(p) != 3:
            raise Bad(f'line {n}: an alternate is: name | what it replaces | v0.16\'s value')
        name, tgt, val = p
        if not re.fullmatch(r'[a-z0-9]+\.v16', name):
            raise Bad(f'line {n}: {name!r}: an alternate is named NAME.v16')
        if tgt != 'code':
            what, _, col = tgt.rpartition('.')
            if not (what in elnames and col in ELCOLS or what in codeids and col in CODECOLS
                    or what in gapnames and col == 'seconds'):
                raise Bad(f'line {n}: {tgt!r}: no such element column ({", ".join(ELCOLS)}), '
                          f'code column ({", ".join(CODECOLS)}) or gap (GAP.seconds)')
        out.setdefault(name, []).append((n, tgt, val))
    return out


def flag(name):
    """An alternate's assembler flag: closer.v16 -> SG_CLOSER_V16."""
    return f'SG_{name.split(".")[0].upper()}_V16'


def read(path=SIGNALS, take=()):
    """The file, read and checked, with the alternates in take (names,
    closer.v16) in place of the values they replace: {'elements', 'gaps',
    'colours', 'parts', 'codes', 'alternates', 'taken', 'guide', 'source_md5'}."""
    raw = path.read_bytes()
    sec = rows(raw.decode('utf-8'))
    for s in ('elements', 'gaps', 'colours', 'codes'):
        if s not in sec:
            raise Bad(f'no [{s}] section')
    elnames = {ln.split()[0] for _, ln in sec['elements']}
    codeids = {ln.split('|')[0].strip() for _, ln in sec['codes']}
    gapnames = {ln.split()[0] for _, ln in sec['gaps']}
    alts = alternates(sec.get('alternates', []), elnames, codeids, gapnames)
    take = set(take)
    if take - set(alts):
        raise Bad(f'no alternate {", ".join(sorted(take - set(alts)))} in [alternates]')
    over = {}                                   # (element or code, column): value
    for name in sorted(take):
        for n, tgt, val in alts[name]:
            if tgt == 'code':
                continue
            key = tuple(tgt.rpartition('.')[::2])
            if key in over:
                raise Bad(f'line {n}: {tgt}: two alternates taken change it')
            over[key] = val
    gaps, gaptext = {}, {}
    for n, ln in sec['gaps']:
        name, v = ln.split()
        v = over.get((name, 'seconds'), v)
        gaps[name], gaptext[name] = float(v), v
    colours = {}
    for n, ln in sec['colours']:
        p = ln.split()
        if p[0] == 'part':
            continue                            # (the parts: below, once every colour is in)
        if len(p) != 4 or not re.fullmatch(r'\$[0-9A-Fa-f]{2}', p[1]) \
                or not re.fullmatch(r'#[0-9A-Fa-f]{6}', p[2]):
            raise Bad(f'line {n}: a colour is: name $value #RGB brightness')
        v = int(p[1][1:], 16)
        if int(p[3]) != v & 0x0F:
            raise Bad(f'line {n}: {p[0]}: brightness {p[3]}, but ${v:02X}\'s is {v & 0x0F}')
        if p[0] in colours:
            raise Bad(f'line {n}: colour {p[0]} twice')
        colours[p[0]] = {'value': v, 'rgb': p[2].upper(), 'brightness': int(p[3])}
    parts = {}                                  # the part rows: part NAME flash crumb
    for n, ln in sec['colours']:
        p = ln.split()
        if p[0] != 'part':
            continue
        if len(p) != 4 or not re.fullmatch(r'[A-Z]+', p[1]):
            raise Bad(f'line {n}: a part is: part NAME flash crumb (NAME in capitals, the '
                      f'two colours [colours] names)')
        if p[1] in parts:
            raise Bad(f'line {n}: part {p[1]} twice')
        for c in p[2:]:
            if c not in colours:
                raise Bad(f'line {n}: part {p[1]}: no colour {c!r} in [colours]')
        parts[p[1]] = {'flash': p[2], 'crumb': p[3]}
    elements = {}
    for n, ln in sec['elements']:
        p = ln.split()
        if len(p) != 9:
            raise Bad(f'line {n}: an element is: name Hz clock AUDF speaker length flash after '
                      f'quiet')
        p[1:] = [over.get((p[0], c), v) for c, v in zip(ELCOLS, p[1:])]
        name, hz, clock, audf, spk, length, flash, after, quiet = p
        clock, audf = int(clock), int(audf)
        if clock not in CLOCKS:
            raise Bad(f'line {n}: {name}: clock {clock}: 64 or 15 (kHz)')
        if flash not in colours:
            raise Bad(f'line {n}: {name}: no colour {flash!r} in [colours]')
        if quiet not in colours and quiet != '-':
            raise Bad(f'line {n}: {name}: its quiet: no colour {quiet!r} in [colours]')
        e = {'hz': None if hz == '-' else int(hz), 'clock': clock, 'audf': audf,
             'speaker': None if spk == '-' else int(spk), 'units': units(float(length)),
             'flash': flash, 'after_units': units(seconds(after, gaps, n)),
             'quiet': None if quiet == '-' else quiet}
        if e['hz'] is not None:
            f = CLOCKS[clock] / (2 * (audf + 1))
            if abs(f / e['hz'] - 1) > 0.01:
                raise Bad(f'line {n}: {name}: AUDF {audf} at {clock} kHz is {f:.1f} Hz, '
                          f'not {hz}')
            if e['units'] < 1:
                raise Bad(f'line {n}: {name}: shorter than a unit')
        if e['speaker'] is not None:
            a = round(CLOCKS[64] / (2 * e['speaker']) - 1)
            if abs(CLOCKS[64] / (2 * (a + 1)) / e['speaker'] - 1) > 0.01:
                raise Bad(f'line {n}: {name}: no speaker AUDF within 1% of {spk} Hz')
            e['spk_audf'] = a
        e['secs'] = round(usecs(e['units']), 4)
        e['after'] = round(usecs(e['after_units']), 4)
        e['text'] = dict(zip(ELCOLS, p[1:]), after=gaptext.get(after, after))
        if name in elements:
            raise Bad(f'line {n}: {name} twice')
        elements[name] = e
    codes = {}
    for n, ln in sec['codes']:
        p = [x.strip() for x in ln.split('|')]
        if len(p) != 9:
            raise Bad(f'line {n}: a code has 9 columns split by |, not {len(p)}')
        cid = p[0]
        if cid in codes:
            raise Bad(f'line {n}: code {cid} twice')
        p[1:] = [over.get((cid, c), v) for c, v in zip(CODECOLS, p[1:])]
        c = dict(zip(CODECOLS, p[1:]))
        c['forms'] = forms(c['shape'], n)
        c['expand'] = expand(c['forms'], elements, gaps, n)
        if c['shape'].startswith('('):
            c['sound'] = c['shape'][1:-1]
        codes[cid] = c
    want = [str(i) for i in (*range(1, 15), *range(20, 33))]
    miss = [i for i in want if i not in codes]
    if miss:
        raise Bad(f'[codes] has no row {", ".join(miss)} (the design\'s rows 1-14 and 20-32)')
    guide = {}
    for n, ln in sec.get('guide', []):
        name, *cells = [x.strip() for x in ln.split('|')]
        if not re.fullmatch(r'[a-z0-9]+', name) or not cells:
            raise Bad(f'line {n}: a guide row is: its table\'s NAME | a cell | ...')
        if guide.get(name) and len(cells) != len(guide[name][0][1]):
            raise Bad(f'line {n}: {len(cells)} cells, but {name}\'s head has '
                      f'{len(guide[name][0][1])}')
        guide.setdefault(name, []).append((n, cells))
    return {'elements': elements, 'gaps': gaps, 'gaptext': gaptext, 'colours': colours,
            'parts': parts, 'codes': codes, 'alternates': alts, 'taken': sorted(take),
            'guide': guide, 'source_md5': hashlib.md5(raw).hexdigest()}


def tune(name, elements):
    """An element's notes: [name], or a tune's name.1, name.2, ..."""
    if name in elements:
        return [name]
    notes = [f'{name}.{k}' for k in range(1, 100) if f'{name}.{k}' in elements]
    return notes


def count(expr, env, n):
    """A shape's count: a number, or a parameter with + or - a number."""
    m = re.fullmatch(r'(\d+)|([a-z])([+-]\d+)?', expr)
    if not m:
        raise Bad(f'line {n}: count {expr!r}: a number or a parameter (n, n+1)')
    if m[1]:
        return int(m[1])
    if m[2] not in env:
        raise Bad(f'line {n}: count {expr!r}: no parameter {m[2]} here')
    return env[m[2]] + int(m[3] or 0)


def forms(shape, n):
    """A code's shape per program: [(prog, [(parameter, range)], tree)],
    tree its tokens with each {...} a list of its own (several faults)."""
    if shape == '-' or shape.startswith('('):
        if shape.startswith('(') and not shape.endswith(')'):
            raise Bad(f'line {n}: a sound no table makes is "(...)"')
        return []
    out = []
    for part in shape.split(';'):
        head, _, body = part.rpartition(':')
        head = head.split()
        progs = [head.pop(0)] if head and head[0] in PROGS else list(PROGS)
        params = []
        for h in head:
            m = re.fullmatch(r'([a-z])=(\d+)\.\.(\d+)', h)
            if not m:
                raise Bad(f'line {n}: {h!r}: a program (dead, suite) or a parameter n=1..3')
            params.append((m[1], range(int(m[2]), int(m[3]) + 1)))
        tree, stack = [], []
        for tok in re.findall(r'[{}]|[^\s{}]+', body):
            if tok == '{':
                stack.append(tree)
                tree.append([])
                tree = tree[-1]
            elif tok == '}':
                if not stack:
                    raise Bad(f'line {n}: a }} with no {{')
                tree = stack.pop()
            else:
                tree.append(tok)
        if stack:
            raise Bad(f'line {n}: a {{ with no }}')
        for prog in progs:
            if any(x[0] == prog for x in out):
                raise Bad(f'line {n}: two shapes for {prog}')
            out.append((prog, params, tree))
    return out


def envs(params):
    """Every combination of a form's parameter values: [{n: 1, d: 0}, ...]."""
    out = [{}]
    for k, r in params:
        out = [dict(e, **{k: v}) for e in out for v in r]
    return out


def uses(tok):
    """The parameters a token's count uses."""
    return set(re.findall(r'\*([a-z])', tok))


def flat(tree, faults, n):
    """A form's tokens for the faults played together, each with its
    parameters: [(token, env)]. A token outside {...} plays once (its
    parameters the same for every fault); a {...} once for each value of
    the parameters its own tokens use, in rising order, with those faults.
    One fault: every token once."""
    out = []
    for x in tree:
        if isinstance(x, list):
            own = sorted({p for t in x if isinstance(t, str) for p in uses(t)})
            for k in sorted({tuple(f[p] for p in own) for f in faults}):
                out += flat(x, [f for f in faults if tuple(f[p] for p in own) == k], n)
        else:
            for p in uses(x):
                if len({f[p] for f in faults}) > 1:
                    raise Bad(f'line {n}: {x!r} plays once, but its {p} differs between the '
                              f'faults: put it in {{...}}')
            out.append((x, faults[0]))
    return out


def expand(fms, elements, gaps, n):
    """A code's forms, every program and parameter value: [{'prog',
    'params', 'notes': [[Hz, secs, gap]], 'speaker': [[Hz, secs, gap]],
    'positions'}]. 'notes' are POKEY voice 1's; the gap is the quiet after
    each, to the next note (the last one's: its own; the dead test's
    pauses, its words and the round's start again come after). 'speaker':
    the dead test's speaker loop's (POKEY out: the notes it has a tone
    for), the suite's (every note at one pitch). 'positions': the dead
    test's tune positions, its notes and pauses (Y bits 1-5). ('names',
    the notes' elements, is for this tool: not in the JSON.)"""
    out = []
    for prog, params, tree in fms:
        for env in envs(params):
            out.append(dict(play(flat(tree, [env], n), prog, elements, gaps, n),
                            prog=prog, params=env))
    return out


def play(pairs, prog, elements, gaps, n):
    """One play of a shape's tokens, each with its parameters (flat)."""
    notes, pauses = [], 0
    for tok, env in pairs:
        if tok.startswith('+') or tok in gaps:
            if not notes:
                raise Bad(f'line {n}: {tok!r}: quiet after no note')
            notes[-1][2] = round(notes[-1][2] + float(tok[1:]) if tok.startswith('+')
                                 else usecs(units(gaps[tok])), 4)
            continue
        name, _, k = tok.partition('*')
        four = k.endswith('/4')             # in fours (G5): g3 after each four with more
        k = k[:-2] if four else k           # after it
        names = tune(name, elements)
        if not names:
            raise Bad(f'line {n}: {name!r}: no such element or tune in [elements]')
        if four and ('g3' not in gaps or any(elements[x]['hz'] is None for x in names)):
            raise Bad(f'line {n}: {tok!r}: in fours (/4) is notes\' and needs [gaps] g3')
        c = count(k, env, n) if k else 1
        for i in range(c):
            for x in names:
                e = elements[x]
                if e['hz'] is None:         # the dead test's pause: a position, no note
                    pauses += 1
                    continue
                spk = e['speaker'] if prog == 'dead' else round(SUITE_SPK)
                notes.append([e['hz'], e['secs'], e['after'], spk, x])
            if four and (i + 1) % 4 == 0 and i + 1 < c:
                notes[-1][2] = round(usecs(units(gaps['g3'])), 4)
    exp = {'notes': [x[:3] for x in notes],
           'speaker': [[spk, secs, gap] for _, secs, gap, spk, _ in notes if spk is not None],
           'names': [x[4] for x in notes]}
    if prog == 'dead':
        exp['positions'] = len(notes) + pauses
    return exp


# ---------------------------------------------------------------------------
# G2 and the positions

def rhythm(names, el):
    """A play's rhythm: its notes' lengths, in table units."""
    return tuple(el[x]['units'] for x in names)


def several(sig, cid, prog, faults):
    """Code cid in program prog with these faults (parameter dicts) played
    together: its notes' names (flat)."""
    fm = [f for f in sig['codes'][cid]['forms'] if f[0] == prog]
    if not fm:
        raise Bad(f'code {cid} has no {prog} shape')
    return play(flat(fm[0][2], faults, cid), prog, sig['elements'], sig['gaps'],
                f'(code {cid})')['names']


def said(sel, env):
    """Selector sel's L:S for one fault's parameters: (longs, shorts)."""
    try:
        return tuple(count(c, env, 0) for c in sel.says.split(':'))
    except Bad as e:
        raise Bad(f'G2 list: row {sel.row} says {sel.says!r}: '
                  f'{str(e).partition(": ")[2]}') from None


@functools.lru_cache(maxsize=None)
def says(sel, key):
    """What message key, (row, parameters), says on G2 list selector sel:
    (longs, shorts); () where sel says nothing; None where it isn't one of
    sel's messages (another row, another fixed value, or faults in two
    banks)."""
    row, params = key
    if row != sel.row:
        return None
    faults = [dict(p) for p in params] if row.endswith('*') else [dict(params)]
    if any(f.get(k) != v for f in faults for k, v in sel.fixed):
        return None
    if not sel.says:
        return ()
    got = [said(sel, f) for f in faults]
    if len({longs for longs, _ in got}) > 1:
        return None
    return got[0][0], sum(shorts for _, shorts in got)


def lists_check(lists, codes):
    """G2's lists against the file's codes: each selector's row there, its
    fixed parameters the row's, an entry's sides all saying L:S or none of
    them, each L:S a count of the row's parameters, an OWN entry's one side
    a row's several faults, its other side those rows alone. (A ROW* whose
    row plays one fault a round matches no message: its entry's count
    shows it.)"""
    for a, b, why, _, own in lists:
        sels = a + b
        if len({s.says is None for s in sels}) > 1:
            raise Bad(f'G2 list entry "{why[:40]}...": some selectors say L:S, some not')
        for s in sels:
            base = s.row.rstrip('*')
            if base not in codes:
                raise Bad(f'G2 list: row {s.row}: no such code')
            names = {k for f in codes[base]['forms'] for k, _ in f[1]}
            progs = {f[0] for f in codes[base]['forms']}
            for k, v in s.fixed:
                if k == 'prog' and v not in progs:
                    raise Bad(f'G2 list: row {s.row} prog={v}: row {base} plays in '
                              f'{", ".join(sorted(progs))}')
                if k not in names | {'prog'}:
                    raise Bad(f'G2 list: row {s.row} {k}=: row {base} has no parameter {k}')
            if s.says is not None and len(s.says.split(':')) != 2:
                raise Bad(f'G2 list: row {s.row} says {s.says!r}: L:S, long and short')
            for f in codes[base]['forms'] if s.says else ():
                for env in envs(f[1]):
                    if all(dict(env, prog=f[0]).get(k) == v for k, v in s.fixed):
                        said(s, env)
        if own and not (all(s.row.endswith('*') for s in a)
                        and {s.row.rstrip('*') for s in b} <= {s.row.rstrip('*') for s in a}):
            raise Bad(f'G2 list entry "{why[:40]}...": OWN takes several faults (ROW*) on one '
                      f'side, against their own rows on the other')


def allows(entry, ka, kb):
    """Whether a G2 list entry lets messages ka and kb share a rhythm: one
    on each side, saying the same; across rows, or within one if OWN."""
    a, b, _, _, own = entry
    if (ka[0].rstrip('*') == kb[0].rstrip('*')) != own:
        return False
    for x, y in ((ka, kb), (kb, ka)):
        sx = {v for v in (says(s, x) for s in a) if v is not None}
        if sx and any(v in sx for v in (says(s, y) for s in b) if v is not None):
            return True
    return False


def sides(sels):
    """A list entry's side, for a report: 20 n=1, 22, 23."""
    return ', '.join(s.row + ''.join(f' {k}={v}' for k, v in s.fixed) for s in sels)


def g2(sig):
    """G2 (see G2_SHARED): every message's rhythm against every other's,
    and the design's tries ("What G2's check must try"). (lines, problems)."""
    el, codes = sig['elements'], sig['codes']
    msgs = {}                       # rhythm: {(row, what)}
    for cid, c in codes.items():
        if cid in ('5', '6'):
            continue
        by = {}                     # parameters: {program: rhythm}
        for x in c['expand']:
            by.setdefault(tuple(sorted(x['params'].items())), {})[x['prog']] = \
                rhythm(x['names'], el)
        for params, rs in by.items():
            apart = len(set(rs.values())) > 1       # (the programs play it apart:
            for prog, r in rs.items():               # a message each)
                key = (cid, tuple(sorted(params + ((('prog', prog),) if apart else ()))))
                msgs.setdefault(r, set()).add(key)
        for prog, params, tree in c['forms']:
            if not any(isinstance(t, list) for t in tree):
                continue            # (one fault a round)
            for a, b in itertools.combinations(envs(params), 2):
                key = (cid + '*', (tuple(sorted(a.items())), tuple(sorted(b.items()))))
                msgs.setdefault(rhythm(several(sig, cid, prog, [a, b]), el), set()).add(key)
    lists = [(a, b, why, 'for good', False) for a, b, why in G2_SHARED] + [
        (a, b, why, until, x == [OWN]) for a, b, why, until, *x in G2_V16]
    lists_check(lists, codes)
    used, bad, pairs = [0] * len(lists), [], 0
    for r, keys in msgs.items():
        for (ra, pa), (rb, pb) in itertools.combinations(sorted(keys), 2):
            pairs += 1
            hit = [i for i, e in enumerate(lists) if allows(e, (ra, pa), (rb, pb))]
            for i in hit:
                used[i] += 1
            if not hit:
                bad.append(f'rows {ra} {show(pa)} and {rb} {show(pb)} share a rhythm, on no list '
                           f'({len(r)} notes)')
    nsev = sum(1 for k in msgs.values() for x in k if x[0].endswith('*'))
    lines = [f'G2: {sum(len(k) for k in msgs.values())} messages ({nsev} of them two faults of '
             f'one row played together), {len(msgs)} rhythms; {pairs} pairs share one, '
             f'{pairs - len(bad)} of them on a list (the pairs each list takes; a pair may be on '
             f'more than one):']
    for (a, b, why, until, own), k in zip(lists, used):
        tag = 'on purpose' if until == 'for good' else f'v0.16\'s, until {until}'
        lines.append(f'  {k:5} {sides(a) if a == b else sides(a) + " / " + sides(b)}'
                     f'{" (within a row)" if own else ""}: {why} ({tag})'
                     + ('' if k or until == 'for good' else ': no longer: take it off'))
    lines.append("G2's tries (the design's \"What G2's check must try\"):")
    if '20' in codes and any(f[0] == 'suite' for f in codes['20']['forms']):
        one = rhythm(several(sig, '20', 'suite', [{'n': 1, 'd': 4}]), el)
        two = rhythm(several(sig, '20', 'suite', [{'n': 1, 'd': 3}, {'n': 1, 'd': 0}]), el)
        lines.append(f'  bit D4 alone against bits D3 and D0 (the suite, bank 1): '
                     f'{"the same (a clash, unless a list takes it)" if one == two else "differ"}'
                     f'{"" if one == two else " (each bit an item with its own closer, G13)"}')
    banks = sum(1 for k in msgs.values() for x in k
                if x[0] in ('20*', '31*') and dict(x[1][0]).get('n') != dict(x[1][1]).get('n'))
    lines.append(f'  every set of two bad banks (the suite\'s rows 20 and 31: {banks} sets): '
                 f'among the messages above')
    for cid, n in (('26', 4), ('27', 6), ('28', 7)):
        bank = rhythm(several(sig, '20', 'suite', [{'n': n, 'd': 0}]), el)
        out = 0
        for x in codes[cid]['expand']:
            names = [y for y in x['names'] if y.split('.')[0] not in MARKER]
            out = max(out, len(x['names']) - len(names))
            if rhythm(names, el) != bank:
                bad.append(f'row {cid} ({x["prog"]}) with its marker taken out is not the '
                           f'suite\'s bank {n} D0: the marker is not all that tells them apart')
        lines.append(f'  row {cid} with its marker taken out ({out} notes) against the suite\'s '
                     f'bank {n} D0: the same rhythm, as it must be (the marker alone tells them '
                     f'apart)')
    notice = [rhythm(x['names'], el) for x in codes['7']['expand']]
    clash = [x['params']['n'] for x in codes['4']['expand'] if rhythm(x['names'], el) in notice]
    if clash:
        bad.append(f'"n passed" for n = {clash} has the notice\'s rhythm')
    lines.append(f'  "n passed", n = 1 to 8, against the notice: '
                 f'{"the same for " + str(clash) if clash else "differ"}')
    doom, long = tune('doom', el)[-1], 'long'
    same = rhythm([doom, long], el) == rhythm([long, long], el)
    if same:
        bad.append("doom's last note and one long beep have two long beeps' rhythm")
    lines.append(f'  doom and one long against two longs (doom\'s last note '
                 f'{el[doom]["secs"]:.2f} s, a long {el[long]["secs"]:.2f} s): '
                 f'{"the same" if same else "differ"}')
    return lines, bad


def show(params):
    """A message's parameters, for a report."""
    if params and isinstance(params[0][0], tuple):
        return ' and '.join(show(p) for p in params)
    return ' '.join(f'{k}={v}' for k, v in params) or '-'


def positions(std):
    """The 8K standalone's codes (std: the file with its alternates) against its tune's
    positions (Y bits 1-5) and its table: (the longest, its row and parameters, problems): a
    code over 31 positions, or a note with no kind in DEAD_STD's layout, its element with
    its quiet."""
    top, bad = (0, None, {}), []
    el = std['elements']
    kinds = {(x, el[x]['after_units']) for _, _, x, _ in layout(DEAD_STD, el)}
    for cid, c in std['codes'].items():
        for x in c['expand']:
            if x['prog'] != 'dead':
                continue
            p = show(tuple(sorted(x['params'].items())))
            if x['positions'] > top[0]:
                top = (x['positions'], cid, x['params'])
            if x['positions'] > MAXPOS:
                bad.append(f'row {cid} {p}: {x["positions"]} positions, more than {MAXPOS} '
                           f'(Y bits 1-5)')
            for name, (_, _, q) in zip(x['names'], x['notes']):
                if (name, units(q)) not in kinds:
                    bad.append(f'row {cid} {p}: {name} with {q} s of quiet after it: no such '
                               f'kind in the standalone\'s table (mksignals.py\'s DEAD_STD)')
                    break
    return top, bad


def crumbrule(sig):
    """The parts' crumbs (the flow-first plan's Task 3): none a status
    colour (STATUS), no two parts' the same, so a border that stops in one
    names its part and never reads as a result: (a line, the problems)."""
    cols, parts = sig['colours'], sig['parts']
    bad = [f'no status colour {c} in [colours] (mksignals.py\'s STATUS)'
           for c in STATUS if c not in cols]
    status = {cols[c]['value']: c for c in STATUS if c in cols}
    if not parts:
        bad.append('no part rows in [colours] (part NAME flash crumb)')
    seen = {}
    for name, p in parts.items():
        v = cols[p['crumb']]['value']
        if v in status:
            bad.append(f'part {name}: its crumb {p["crumb"]} (${v:02X}) is the status colour '
                       f'{status[v]}')
        if v in seen:
            bad.append(f'part {name}: its crumb ${v:02X} is part {seen[v]}\'s too')
        seen.setdefault(v, name)
    line = (f'the parts\' crumbs ({", ".join(f"{k} ${v:02X}" for v, k in seen.items())}): '
            f'none a status colour ({", ".join(f"{c} ${v:02X}" for v, c in status.items())}), '
            f'no two the same: {"PASS" if not bad else "FAIL"}')
    return line, bad


# ---------------------------------------------------------------------------
# The guide's tables

def fill(cell, sig, n):
    """A guide cell's {...} values from the file (see the file's [guide])."""
    el, cols, codes = sig['elements'], sig['colours'], sig['codes']

    def one(m):
        ref = m[1]
        p = ref.split('.')
        if p[0].isdigit():                          # {CODE.PROG.X}
            if len(p) != 3 or p[0] not in codes or p[1] not in PROGS:
                raise Bad(f'line {n}: {{{ref}}}: a code is {{ROW.dead.ELEMENT}} or '
                          f'{{ROW.dead.PARAMETER}}')
            fm = [f for f in codes[p[0]]['forms'] if f[0] == p[1]]
            got = [x for x in codes[p[0]]['expand'] if x['prog'] == p[1]]
            if not fm or not got:
                raise Bad(f'line {n}: {{{ref}}}: row {p[0]} has no {p[1]} shape')
            rng = dict(fm[0][1])
            if p[2] in rng:
                return f'{rng[p[2]].start}-{rng[p[2]].stop - 1}'
            four = p[2].endswith('/4')
            names = tune(p[2][:-2] if four else p[2], el)
            if not names:
                raise Bad(f'line {n}: {{{ref}}}: no element or parameter {p[2]!r}')
            k = {sum(y in names for y in x['names']) for x in got}
            if len(k) != 1:
                raise Bad(f'line {n}: {{{ref}}}: its count changes with the parameters')
            k = k.pop()
            return ' + '.join(['4'] * (k // 4) + [str(k % 4)] * (k % 4 > 0)) if four else str(k)
        name, _, field = ref.rpartition('.')
        pn, _, pc = name.partition('.')             # {PART.flash.X}, {PART.crumb.X}
        if pn in sig['parts'] and pc in ('flash', 'crumb'):
            name = sig['parts'][pn][pc]
        if name in el:
            e = el[name]
            if field in ('length', 'after', 'hz', 'audf'):
                return e['text'][field]
            m2 = re.fullmatch(r'hz~(\d+)', field)
            if m2:
                if e['hz'] is None or abs(int(m2[1]) / e['hz'] - 1) > 0.01:
                    raise Bad(f'line {n}: {{{ref}}}: {m2[1]} Hz is not within 1% of {name}\'s '
                              f'{e["hz"]}')
                return m2[1]
        elif name in cols and field in ('rgb', 'value', 'brightness'):
            v = cols[name][field]
            return f'${v:02X}' if field == 'value' else str(v)
        elif name in sig['gaptext'] and field == 'seconds':
            return sig['gaptext'][name]
        raise Bad(f'line {n}: {{{ref}}}: no such value (an element\'s length, after, hz, hz~N, '
                  f'audf; a colour\'s rgb, value, brightness, and a part\'s, PART.flash.X and '
                  f'PART.crumb.X; a gap\'s seconds; a code\'s {{ROW.dead.X}})')
    return re.sub(r'\{([^{}]+)\}', one, cell)


def guide_tables(sig):
    """{NAME: [table line, ...]}: the guide's tables as the file makes
    them (a head row, its rule, the rows)."""
    out = {}
    for name, rws in sig['guide'].items():
        cells = [[fill(c, sig, n) for c in cs] for n, cs in rws]
        line = lambda cs: '|' + '|'.join(f' {c} ' if c else ' ' for c in cs) + '|'
        out[name] = [line(cells[0]), '|' + '---|' * len(cells[0])] + [line(c) for c in cells[1:]]
    return out


def guide(sig, path, write):
    """The guide's tables between <!-- signals: NAME --> and <!--
    /signals: NAME --> (a blank line, the table, a blank line: so the
    markers are never taken for its rows): checked against the file's
    (problems), or rewritten (write). Its line ends are kept."""
    raw = path.read_bytes().decode('utf-8')
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    want = {k: ['', *v, ''] for k, v in guide_tables(sig).items()}
    bad, seen, out, i = [], [], [], 0
    while i < len(lines):
        out.append(lines[i])
        m = re.fullmatch(r'<!-- signals: ([a-z0-9]+) -->', lines[i])
        i += 1
        if not m:
            continue
        name = m[1]
        end = next((k for k in range(i, len(lines))
                    if lines[k] == f'<!-- /signals: {name} -->'), None)
        if end is None:
            bad.append(f'{path.name} line {i}: <!-- signals: {name} --> has no '
                       f'<!-- /signals: {name} -->')
            continue
        if name not in want:
            bad.append(f'{path.name} line {i}: no table {name!r} in the file\'s [guide]')
            out += lines[i:end]
        else:
            seen.append(name)
            have = lines[i:end]
            if have != want[name]:
                k = next((k for k, (a, b) in enumerate(zip(have, want[name])) if a != b),
                         min(len(have), len(want[name])))
                bad.append(f'{path.name} line {i + 1 + k}: the table {name} is not the file\'s '
                           f'(made from src/common/signals.txt: tools/mksignals.py --guide '
                           f'--write), from: {(have[k] if k < len(have) else "(its end)")[:70]!r}')
            out += want[name]
        i = end
    bad += [f'{path.name}: no <!-- signals: {name} --> ... <!-- /signals: {name} --> for the '
            f'file\'s [guide] table {name}' for name in want if name not in seen]
    if write and not [b for b in bad if 'not the file' not in b]:
        new = nl.join(out)
        if new != raw:
            path.write_bytes(new.encode('utf-8'))
        return []
    return bad


# ---------------------------------------------------------------------------
# build/signals.asm

def layout(table, elements):
    """[(kind number, code name or None, element name, condition)]."""
    out, k = [], 0
    for name, el, cond in table:
        notes = tune(el, elements)
        if not notes:
            raise Bad(f'the table layout names {el!r}: no such element or tune in the file')
        for i, x in enumerate(notes):
            out.append((k, name if i == 0 else None, x, cond))
            k += 1
    return out


def rowlines(kinds, directive, cell, per=8):
    """A table's rows: directive lines, each group under its condition."""
    out, i = [], 0
    while i < len(kinds):
        cond = kinds[i][3]
        j = i
        while j < len(kinds) and kinds[j][3] == cond:
            j += 1
        grp = kinds[i:j]
        if cond:
            out.append(f'\t.ifdef {cond}')
        for s in range(0, len(grp), per):
            cells = [cell(x) for x in grp[s:s + per]]
            names = ' '.join(x[2] for x in grp[s:s + per])
            out.append(f'\t{directive} {", ".join(cells)}\t; {names}')
        if cond:
            out.append('\t.endif')
        i = j
    return out


def checks(kinds, table):
    """The .error lines that pin the code's kind numbers to the layout."""
    out = []
    for k, name, el, _ in kinds:
        if name:
            out += [f'\t.if {name}<>{k}',
                    f'\t.error "signals.asm: {name} is kind {k} ({el}) in {table}\'s layout '
                    f'(tools/mksignals.py)"', '\t.endif']
    return out


def macro(name, body, what):
    return [f'; {what}', f'.macro {name}', *body, '.endm', '']


def codeseq(sig):
    """The 8 Mbit dead test's codes (CODES; code.asm), as signals.asm's lines: each kind
    of note the codes play, an element with the quiet after it (SG_CODE_NOTES: a CNOTE
    line each), and the strings of kinds: cs_pre (SG_CODE_PRE), 16 bytes a code, its start
    and then $80 + its what table's number; cs_wt (SG_CODE_WT), 16 bytes a table, by m the
    place of the string that ends the code, as Y has it ($90 on); cs_wh (SG_CODE_WH), those
    strings, each to its $FF, one inside another where it is its end. Nothing here is written by hand:
    every note and quiet is the [codes] row's expansion."""
    el, codes = sig['elements'], sig['codes']

    def notes(cid, **params):
        got = [x for x in codes[cid]['expand'] if x['prog'] == 'dead' and x['params'] == params]
        if len(got) != 1 or not got[0]['notes']:
            raise Bad(f'the dead test\'s codes: row {cid} has no dead shape with {params or "no parameter"}')
        return [(name, units(q)) for name, (_, _, q) in zip(got[0]['names'], got[0]['notes'])]

    def cut(seq):
        return next((i for i, (name, _) in enumerate(seq) if name in WHAT), len(seq) - 1)

    kinds, pre, what = {}, {}, {}
    for name, cid, fixed in CODES:
        free = [k for f in codes[cid]['forms'] if f[0] == 'dead' for k, _ in f[1] if k not in fixed]
        if cid == '20':                 # (m: the bit's number + 1; none: NOBIT's row)
            by = {0: notes(NOBIT, **fixed), **{d + 1: notes(cid, d=d, **fixed) for d in range(8)}}
        elif free:
            rng = dict(next(f[1] for f in codes[cid]['forms'] if f[0] == 'dead'))[free[0]]
            by = {v: notes(cid, **{free[0]: v}, **fixed) for v in rng}
        else:
            seq = notes(cid, **fixed)
            by = {sum(n in WHAT for n, _ in seq): seq}
        heads = {tuple(seq[:cut(seq)]) for seq in by.values()}
        if len(heads) != 1 or len(next(iter(heads))) > 15 or max(by) > 8:
            raise Bad(f'the dead test\'s codes: {name} (row {cid}): one start for every count, 15 notes at '
                      f'most, and a count of 8 at most')
        pre[name], what[name] = heads.pop(), {m: tuple(seq[cut(seq):]) for m, seq in by.items()}
        for k in [*pre[name], *(k for w in what[name].values() for k in w)]:
            kinds.setdefault(k, len(kinds))
    tabs = []                           # the what tables: {m: string}, each shared by the codes it fits
    for name in pre:
        t = next((t for t in tabs if all(t.get(m, w) == w for m, w in what[name].items())), None)
        if t is None:
            tabs.append(t := {})
        t.update(what[name])
        what[name] = tabs.index(t)
    pool = []                           # the strings, a longer one first: a shorter may be its end
    for w in sorted({w for t in tabs for w in t.values()}, key=len, reverse=True):
        ks = [kinds[k] for k in w] + [255]
        if not any(pool[i:i + len(ks)] == ks for i in range(len(pool))):
            pool += ks
    at = lambda w: next(i for i in range(len(pool)) if pool[i:i + len(w) + 1] == [kinds[k] for k in w] + [255])
    if 0x90 + len(pool) > 0x100 or len(tabs) > 8 or len(kinds) > 127:
        raise Bad('the dead test\'s codes: too many for code.asm\'s place (Y)')
    flash = {el[n]['flash'] for n, _ in kinds}
    if len(flash) != 1 or any(el[n]['speaker'] is None for n, _ in kinds):
        raise Bad('the dead test\'s codes: one flash colour, and a speaker pitch for every note')
    out = ['; ---- the 8 Mbit dead test\'s codes (code.asm): CD_<code> its number, CM_<code> a chip\'s',
           '; count of short beeps; the flash; CNOTE kind, AUDF, AUDCTL, the speaker\'s Hz, the',
           '; note\'s units (256 scan lines), the quiet\'s after it',
           *[f'CD_{name}\t= {i}' for i, name in enumerate(pre)],
           ]
    for name, cid, fixed in CODES:
        if cid != '20' and not [k for f in codes[cid]['forms'] if f[0] == 'dead' for k, _ in f[1] if k not in fixed]:
            out.append(f"CM_{name}\t= {sum(n in WHAT for n, _ in notes(cid, **fixed))}")
    out += [f'SG_CODE_FLASH\t= ${sig["colours"][flash.pop()]["value"]:02X}',
            *macro('SG_CODE_NOTES', [
                f'\tCNOTE {k},{el[n]["audf"]},{AUDCTL[el[n]["clock"]] & 1},{el[n]["speaker"]},{el[n]["units"]},{q}'
                f'\t; {n}, {usecs(q):.2f} s' for (n, q), k in kinds.items()],
                'the notes: code.asm\'s CNOTE, one a kind'),
            *macro('SG_CODE_PRE', [
                '\tdta ' + ','.join(map(str, [*(kinds[k] for k in pre[name]), 0x80 + what[name]]
                                         + [255] * (15 - len(pre[name])))) + f'\t; {name}' for name in pre],
                'cs_pre: each code\'s start, 16 bytes, then $80 + its table of ends'),
            *macro('SG_CODE_WT', ['\tdta ' + ','.join(str(0x90 + (at(t[m]) if m in t else len(pool) - 1))
                                                      for m in range(16)) for t in tabs],
                   'cs_wt: a table of ends, 16 bytes: by the count of short beeps, the end\'s place in cs_wh, $90 on'),
            *macro('SG_CODE_WH', ['\tdta ' + ','.join(map(str, pool))], 'cs_wh: the ends, each to its $FF')]
    return out + ['']


def tables(sig):
    """The suite's and the 8 Mbit dead test's tables, and the flags, for
    one set of alternates (sig's)."""
    el = sig['elements']
    col = lambda x: f'${sig["colours"][el[x[2]]["flash"]]["value"]:02X}'
    su = layout(SUITE, el)
    hold = []                       # the suite's kinds whose quiet keeps their colour
    for k, _, x, _ in su:
        e = el[x]
        if e['quiet'] not in ('black', e['flash']):
            raise Bad(f'{x}: its quiet in the suite is black or its flash colour held '
                      f'(report.asm\'s tone), not {e["quiet"]}')
        if e['quiet'] != 'black':
            if hold and hold[-1] != k - 1:
                raise Bad(f'{x}: kind {k} holds its colour, but not next to kind {hold[-1]}: '
                          f'the kinds that hold it are one run (tone\'s SG_TT_HOLD to '
                          f'SG_TT_HOLDE)')
            hold.append(k)
        if e['clock'] != 64:
            raise Bad(f'{x}: the suite plays every note at 64 kHz (report.asm\'s AUDCTL)')
        if e['units'] > 255 or e['after_units'] > 255:
            raise Bad(f'{x}: the suite\'s tt_len and tt_gap are bytes: 255 units at most')
    base = el[SUITE_RUN[0]]['after_units']          # (g1: the quiet every note has)
    odd = [x for x in SUITE_RUN if el[x]['after_units'] != base]
    if odd:
        raise Bad(f'{", ".join(odd)}: the suite\'s code waits after the quiet of '
                  f'{SUITE_RUN[0]} ({base} units: report.asm\'s run), not its own')
    more = {g: units(sig['gaps'][g]) - base for g in ('g3', 'gs')}
    if min(more.values()) < 0:
        raise Bad(f'g3 and gs: no shorter than a note\'s own quiet ({base} units)')
    return ['; the alternates (v0.16\'s sounds: [alternates]), 1 where taken',
            *[f'{flag(a)}\t= {int(a in sig["taken"])}' for a in sig['alternates']], '',
            '; ---- the suite: report.asm\'s tone table (tt_*), units of 256 scan lines',
            *macro('SG_TT_FRQ', checks(su, 'SUITE') + rowlines(su, '.byte',
                   lambda x: str(el[x[2]]['audf'])), 'tt_frq: AUDF (64 kHz)'),
            *macro('SG_TT_COL', rowlines(su, '.byte', col), 'tt_col: the flash colour'),
            *macro('SG_TT_LEN', rowlines(su, '.byte', lambda x: str(el[x[2]]['units'])),
                   'tt_len: the note, units'),
            *macro('SG_TT_GAP', rowlines(su, '.byte', lambda x: str(el[x[2]]['after_units'])),
                   'tt_gap: the quiet after it, units'),
            '; tone: the kinds from SG_TT_HOLD to before SG_TT_HOLDE hold their colour',
            '; through their quiet (the others go black; 256: none)',
            f'SG_TT_HOLD\t= {hold[0] if hold else 256}\t; '
            + (' '.join(x for k, _, x, _ in su if k in hold) or 'none'),
            f'SG_TT_HOLDE\t= {hold[-1] + 1 if hold else 256}', '',
            '; report.asm\'s run: the quiet its code waits after a note\'s own (g1, the',
            '; table\'s), in scan lines (units x 256), so the quiet is g3 (after a',
            '; fourth with more to come: in fours, G5) or gs (the suite\'s 1.4 s, G6)',
            f'SG_SU_G3L\t= {more["g3"] * UNIT}\t; g3, {sig["gaptext"]["g3"]} s',
            f'SG_SU_GSL\t= {more["gs"] * UNIT}\t; gs, {sig["gaptext"]["gs"]} s', '',
            *codeseq(sig)]


def standalone(std):
    """The 8K standalone's tables (show.asm under STANDALONE): DEAD's
    kinds with STANDALONE's alternates, at 64 kHz."""
    el = std['elements']
    de = layout(DEAD_STD, el)
    for _, _, x, _ in de:
        e = el[x]
        if e['clock'] != 64:
            raise Bad(f'{x}: the 8K standalone times every note at 64 kHz (its TIMERX), not '
                      f'{e["clock"]}: its alternates ({", ".join(STANDALONE)}) must give it that')
        if max(e['units'], e['after_units']) * 1042 - 1 > 0xFFFF:
            raise Bad(f'{x}: too long for the standalone\'s joined timer at 64 kHz')
    col = lambda x: f'${std["colours"][el[x[2]]["flash"]]["value"]:02X}'
    lnc = lambda x: f'{el[x[2]]["units"]}*1042-1'
    gpc = lambda x: f'{el[x[2]]["after_units"]}*1042-1' if el[x[2]]['after_units'] else None
    return [f'; ---- the 8K standalone dead test: show.asm\'s tune under STANDALONE, with '
            f'{", ".join(std["taken"])}',
            '; (no room for the new sounds), every note and gap at 64 kHz (units x 1042 - 1),',
            '; v0.16\'s table (DEAD_STD); its flags: SG_STD_<NAME>_V16, 1 where it takes one',
            *[f'SG_STD_{flag(a)[3:]}\t= {int(a in std["taken"])}' for a in std['alternates']],
            '',
            *macro('SG_STD_FRQ', checks(de, 'DEAD') + rowlines(de, 'dta',
                   lambda x: str(el[x[2]]['audf'])), 'sk_frq: AUDF'),
            *macro('SG_STD_COL', rowlines(de, 'dta', col), 'sk_col: the flash colour'),
            *macro('SG_STD_LNL', rowlines(de, 'dta', lambda x: f'<[{lnc(x)}]', 5),
                   'sk_lnl: the note\'s count, low'),
            *macro('SG_STD_LNH', rowlines(de, 'dta', lambda x: f'>[{lnc(x)}]', 5),
                   'sk_lnh: high'),
            *macro('SG_STD_GPL', rowlines(de, 'dta', lambda x: f'<[{gpc(x)}]' if gpc(x) else '0',
                                          5), 'sk_gpl: the gap\'s count (0: none), low'),
            *macro('SG_STD_GPH', rowlines(de, 'dta', lambda x: f'>[{gpc(x)}]' if gpc(x) else '0',
                                          5), 'sk_gph: high')]


def partcols(sig):
    """The parts' colours ([colours]' part rows): PC_<PART> and
    CRUMB_<PART>, as signals.asm's lines."""
    cols, parts = sig['colours'], sig['parts']
    return ['; ---- the parts\' colours ([colours]\' part rows): PC_<PART> the part\'s own',
            '; (its flash: d3 Task 17), CRUMB_<PART> its crumb, the border while a test of',
            '; the part runs (the flow-first plan\'s Task 3: lda #CRUMB_<PART> / sta COLBK',
            '; as the test starts; the status colours take it back at a result)',
            *[f'PC_{k}\t= ${cols[p["flash"]]["value"]:02X}\t; {p["flash"]}'
              for k, p in parts.items()],
            *[f'CRUMB_{k}\t= ${cols[p["crumb"]]["value"]:02X}\t; {p["crumb"]}'
              for k, p in parts.items()],
            '; the friendly warning\'s flash ([codes]\' row 9, an input held at the start:',
            '; the dead test\'s round start, main.asm\'s pw_go; the flow-first plan\'s Task 14)',
            f'SG_ORANGE\t= ${cols["orange"]["value"]:02X}\t; orange', '']


def asm(sig, alt, std):
    """build/signals.asm: this build's tables and flags (sig's alternates),
    every alternate's under SG_ALT (build.py's rot check), the
    standalone's."""
    return '\n'.join(
        ['; build/signals.asm: made by tools/mksignals.py from src/common/signals.txt.',
         '; Not to be edited: edit the file (or the layout in mksignals.py) and build.',
         f'; signals.txt md5 {sig["source_md5"]}; this build takes '
         f'{", ".join(sig["taken"]) or "no alternate"}', '',
         *partcols(sig),
         '\t.ifdef SG_ALT\t; build.py\'s rot check: every alternate taken',
         *tables(alt), '\t.else', *tables(sig), '\t.endif', '', *standalone(std), ''])


def doc(sig, std):
    """build/signals.json's content."""
    plain = lambda e: {k: v for k, v in e.items() if k != 'text'}
    codes = {cid: {k: ([{j: w for j, w in x.items() if j != 'names'} for x in v]
                       if k == 'expand' else v)
                   for k, v in c.items() if k != 'forms'}
             for cid, c in sig['codes'].items()}
    lay = lambda t: [[k, x, cond] for k, _, x, cond in layout(t, sig['elements'])]
    return {'source': 'src/common/signals.txt', 'source_md5': sig['source_md5'],
            'unit': round(usecs(1), 6), 'suite_speaker': round(SUITE_SPK),
            'taken': sig['taken'],
            'alternates': {a: [[t, v] for _, t, v in r] for a, r in sig['alternates'].items()},
            'elements': {k: plain(e) for k, e in sig['elements'].items()}, 'gaps': sig['gaps'],
            'colours': sig['colours'],
            'parts': {k: {c: sig['colours'][p[c]]['value'] for c in ('flash', 'crumb')}
                      for k, p in sig['parts'].items()},
            'codes': codes,
            'tables': {'suite': lay(SUITE)},
            'standalone': {'taken': std['taken'],
                           'elements': {k: plain(e) for k, e in std['elements'].items()}}}


# ---------------------------------------------------------------------------

def taking(signals, signal, names):
    """The alternates a build takes: --signals v16 every one, --signal
    NAME=v16 (NAME or NAME.v16) each named."""
    take = set(names) if signals == 'v16' else set()
    for s in signal or ():
        name, _, v = s.partition('=')
        if v != 'v16':
            raise Bad(f'--signal {s}: NAME=v16')
        name = name if name.endswith('.v16') else f'{name}.v16'
        if name not in names:
            raise Bad(f'--signal {s}: no alternate {name} in [alternates] '
                      f'({", ".join(names) or "none"})')
        take.add(name)
    return sorted(take)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--asm', type=Path, help='write the tone tables (build/signals.asm)')
    ap.add_argument('--json', type=Path, help='write the checks\' expectations '
                    '(build/signals.json)')
    ap.add_argument('--signals', choices=['v16'], help='take every alternate (v0.16\'s sounds)')
    ap.add_argument('--signal', action='append', metavar='NAME=v16',
                    help='take one alternate (repeatable)')
    ap.add_argument('--guide', type=Path, help='the guide (docs/USER-GUIDE.md): its tables')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--check', action='store_true', help='with --guide: exit 1 if one differs')
    g.add_argument('--write', action='store_true', help='with --guide: rewrite them')
    ap.add_argument('--g2', action='store_true', help='G2: no two messages share a rhythm')
    ap.add_argument('--positions', action='store_true', help='the dead test\'s codes within '
                    f'{MAXPOS} tune positions')
    ap.add_argument('--crumbs', action='store_true', help='the parts\' crumbs: no status colour, '
                    'none shared')
    a = ap.parse_args()
    if a.guide and not (a.check or a.write):
        ap.error('--guide takes --check or --write')
    where = SIGNALS.relative_to(ROOT)
    try:
        names = sorted(read()['alternates'])
        sig = read(take=taking(a.signals, a.signal, names))
        alt = read(take=names)
        std = read(take=sorted(set(STANDALONE) | set(sig['taken'])))
        text = asm(sig, alt, std)
        bad = []
        if a.positions:
            (top, cid, params), b = positions(std)
            print(f'the 8K standalone\'s codes: the longest {top} tune positions (row {cid} '
                  f'{show(tuple(sorted(params.items())))}), of {MAXPOS}: '
                  f'{"PASS" if not b else "FAIL"}')
            bad += b
        if a.crumbs:
            line, b = crumbrule(sig)
            print(line)
            bad += b
        if a.g2:
            lines, b = g2(sig)
            print('\n'.join(lines))
            print(f'G2: {"PASS" if not b else "FAIL"}')
            bad += b
        if a.guide:
            b = guide(read(), a.guide, a.write)
            print(f'the guide\'s tables ({", ".join(read()["guide"])}) as {where} makes them: '
                  + ('rewritten' if a.write and not b else 'PASS' if not b else 'FAIL'))
            bad += b
    except Bad as e:
        sys.exit(f'mksignals: {where}: {e}')
    if a.asm:
        a.asm.write_text(text, encoding='utf-8')
    if a.json:
        body = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',          # (an innermost list
                      lambda m: '[' + re.sub(r'\s+', ' ', m[1]) + ']',   # on one line)
                      json.dumps(doc(sig, std), indent=1))
        a.json.write_text(body, encoding='utf-8')
    if not (a.asm or a.json or a.guide or a.g2 or a.positions or a.crumbs):
        n = sum(len(c['expand']) for c in sig['codes'].values())
        print(f'{where}: {len(sig["elements"])} elements, {len(sig["codes"])} codes ({n} '
              f'expansions), {len(sig["alternates"])} alternates: good')
    for b in bad:
        print(' ', b)
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
