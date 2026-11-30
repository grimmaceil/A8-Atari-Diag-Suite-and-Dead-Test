#!/usr/bin/env python3
"""The signals (the signal grammar's G11): src/common/signals.txt, every
sound and colour the programs give, makes the tone tables and the checks'
expectations, so neither is written by hand. tools/build.py runs it before
anything is assembled.

  python tools/mksignals.py                 read and check the file only
  python tools/mksignals.py --asm FILE      the tone tables as MADS macros
                                            (build/signals.asm)
  python tools/mksignals.py --json FILE     the elements, the colours and
                                            every code expanded to its notes
                                            (build/signals.json)

The file's form is in its own head. What this tool adds is the tables'
layout: which elements each program's tone table holds, in the order its
code numbers its kinds (SUITE: report.asm's tt_*, defs.asm's T_*; DEAD:
show.asm's sk_* and T_*), and how each table writes a value:
- the suite (report.asm): tt_frq AUDF, tt_col the flash colour, tt_len and
  tt_gap in units (256 scan lines, timed by its delay); a kind under RPSYS
  or RPNOTE only where report.asm assembles it so; SG_TT_HOLD, the first
  kind whose quiet keeps its flash colour (the rest go black: tone writes
  C_BLACK after a note), so those kinds must be the table's last;
- the dead test (show.asm, not the 8K standalone): sk_frq AUDF, sk_ctl
  AUDCTL ($08: voices 3 and 4 joined at 64 kHz; $09: at 15 kHz, every
  voice), sk_col, sk_lnl/h the note's count for the joined timer at its
  clock (units x 1042 - 1 at 64 kHz, units x 256 - 1 at 15 kHz), sk_gpl/h
  the gap's at 15 kHz (units x 256 - 1; none: 0), sp_gq the speaker's
  quiet in half units, and the speaker's SPKK lines (kind, units, AUDF,
  its tone block sq_t<AUDF>) for every kind it plays.
Each table macro also checks the code's kind numbers against the layout
(an .error), so a kind moved in one and not the other stops the build.
"""
import argparse
import hashlib
import json
import re
import sys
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

# The tables' layout: (the code's name for the kind, the element or tune,
# the assembler condition it is under). A tune takes a kind a note.
SUITE = [('T_ALONG', 'long', None), ('T_BSHORT', 'short', None), ('T_END', 'closer', None),
         ('T_J1', 'charge', None), ('T_GBEEP', 'passbeep', None), ('T_DM1', 'doom', None),
         ('T_RLONG', 'rlong', 'RPSYS'), ('T_RSHORT', 'rshort', 'RPSYS'),
         ('T_N1', 'notice', 'RPNOTE')]
DEAD = [('T_ALONG', 'long', None), ('T_BSHORT', 'short', None), ('T_END', 'closer15', None),
        ('T_J1', 'charge', None), (None, 'passbeep', None), ('T_DM1', 'doom', None),
        ('T_PAUSE', 'pause', None), ('T_RLONG', 'rlong', None), ('T_RSHORT', 'rshort', None)]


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


def read(path=SIGNALS):
    """The file, read and checked: {'elements', 'gaps', 'colours', 'codes',
    'source_md5'}."""
    raw = path.read_bytes()
    sec = rows(raw.decode('utf-8'))
    for s in ('elements', 'gaps', 'colours', 'codes'):
        if s not in sec:
            raise Bad(f'no [{s}] section')
    gaps = {}
    for n, ln in sec['gaps']:
        name, v = ln.split()
        gaps[name] = float(v)
    colours = {}
    for n, ln in sec['colours']:
        p = ln.split()
        if len(p) != 4 or not re.fullmatch(r'\$[0-9A-Fa-f]{2}', p[1]) \
                or not re.fullmatch(r'#[0-9A-Fa-f]{6}', p[2]):
            raise Bad(f'line {n}: a colour is: name $value #RGB brightness')
        v = int(p[1][1:], 16)
        if int(p[3]) != v & 0x0F:
            raise Bad(f'line {n}: {p[0]}: brightness {p[3]}, but ${v:02X}\'s is {v & 0x0F}')
        colours[p[0]] = {'value': v, 'rgb': p[2].upper(), 'brightness': int(p[3])}
    elements = {}
    for n, ln in sec['elements']:
        p = ln.split()
        if len(p) != 9:
            raise Bad(f'line {n}: an element is: name Hz clock AUDF speaker length flash after '
                      f'quiet')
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
        c = dict(zip(('meaning', 'shape', 'status', 'part', 'phrase', 'screen', 'serial',
                      'images'), p[1:]))
        c['expand'] = expand(c['shape'], elements, gaps, n)
        if c['shape'].startswith('('):
            c['sound'] = c['shape'][1:-1]
        codes[cid] = c
    want = [str(i) for i in (*range(1, 15), *range(20, 33))]
    miss = [i for i in want if i not in codes]
    if miss:
        raise Bad(f'[codes] has no row {", ".join(miss)} (the design\'s rows 1-14 and 20-32)')
    return {'elements': elements, 'gaps': gaps, 'colours': colours, 'codes': codes,
            'source_md5': hashlib.md5(raw).hexdigest()}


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


def expand(shape, elements, gaps, n):
    """A code's shape, every program and parameter value: [{'prog', 'params',
    'notes': [[Hz, secs, gap]], 'speaker': [[Hz, secs, gap]], 'positions'}].
    'notes' are POKEY voice 1's; the gap is the quiet after each, to the
    next note (the last one's: its own; the dead test's pauses, its words
    and the round's start again come after). 'speaker': the dead test's
    speaker loop's (POKEY out: the notes it has a tone for), the suite's
    (every note at one pitch). 'positions': the dead test's tune positions,
    its notes and pauses (Y bits 1-5)."""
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
        envs = [{}]
        for k, r in params:
            envs = [dict(e, **{k: v}) for e in envs for v in r]
        for prog in progs:
            if any(x['prog'] == prog for x in out):
                raise Bad(f'line {n}: two shapes for {prog}')
            for env in envs:
                out.append(dict(play(body.split(), env, prog, elements, gaps, n),
                                prog=prog, params=env))
    return out


def play(tokens, env, prog, elements, gaps, n):
    """One expansion of a shape's tokens (expand)."""
    notes, pauses = [], 0
    for tok in tokens:
        if tok.startswith('+') or tok in gaps:
            if not notes:
                raise Bad(f'line {n}: {tok!r}: quiet after no note')
            notes[-1][2] = round(notes[-1][2] + float(tok[1:]) if tok.startswith('+')
                                 else usecs(units(gaps[tok])), 4)
            continue
        name, _, k = tok.partition('*')
        names = tune(name, elements)
        if not names:
            raise Bad(f'line {n}: {name!r}: no such element or tune in [elements]')
        for _ in range(count(k, env, n) if k else 1):
            for x in names:
                e = elements[x]
                if e['hz'] is None:         # the dead test's pause: a position, no note
                    pauses += 1
                    continue
                spk = e['speaker'] if prog == 'dead' else round(SUITE_SPK)
                notes.append([e['hz'], e['secs'], e['after'], spk])
    exp = {'notes': [x[:3] for x in notes],
           'speaker': [[spk, secs, gap] for _, secs, gap, spk in notes if spk is not None]}
    if prog == 'dead':
        exp['positions'] = len(notes) + pauses
    return exp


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


def asm(sig):
    el = sig['elements']
    col = lambda x: f'${sig["colours"][el[x[2]]["flash"]]["value"]:02X}'
    su, de = layout(SUITE, el), layout(DEAD, el)
    hold = []                       # the suite's kinds whose quiet keeps their colour
    for k, _, x, _ in su:
        e = el[x]
        if e['quiet'] not in ('black', e['flash']):
            raise Bad(f'{x}: its quiet in the suite is black or its flash colour held '
                      f'(report.asm\'s tone), not {e["quiet"]}')
        if e['quiet'] != 'black':
            hold.append(k)
        elif hold:
            raise Bad(f'{x}: kind {k} goes black after kind {hold[-1]} held its colour: the '
                      f'kinds that hold it are the suite\'s last (tone\'s SG_TT_HOLD)')
        if e['clock'] != 64:
            raise Bad(f'{x}: the suite plays every note at 64 kHz (report.asm\'s AUDCTL)')
        if e['units'] > 255 or e['after_units'] > 255:
            raise Bad(f'{x}: the suite\'s tt_len and tt_gap are bytes: 255 units at most')
    for k, _, x, _ in de:
        e = el[x]
        if e['units'] * PER_UNIT[e['clock']] - 1 > 0xFFFF:
            raise Bad(f'{x}: too long for the joined timer at {e["clock"]} kHz')
        if 2 * e['after_units'] > 255:
            raise Bad(f'{x}: the speaker\'s quiet (sp_gq) is a byte of half units')
    lnc = lambda x: f'{el[x[2]]["units"]}*{PER_UNIT[el[x[2]]["clock"]]}-1'
    gpc = lambda x: f'{el[x[2]]["after_units"]}*256-1' if el[x[2]]['after_units'] else None
    spkk = [f'\tSPKK {k},{el[x]["units"]},{el[x]["spk_audf"]},sq_t{el[x]["spk_audf"]}'
            f'\t; {x}' for k, _, x, _ in de if el[x]['speaker'] is not None]
    pause = [x for _, n, x, _ in de if n == 'T_PAUSE']
    if pause and 2 * el[pause[0]]['units'] > 255:
        raise Bad('pause: the speaker\'s pause is a byte of half units')
    out = ['; build/signals.asm: made by tools/mksignals.py from src/common/signals.txt.',
           '; Not to be edited: edit the file (or the layout in mksignals.py) and build.',
           f'; signals.txt md5 {sig["source_md5"]}', '',
           '; ---- the suite: report.asm\'s tone table (tt_*), units of 256 scan lines',
           *macro('SG_TT_FRQ', checks(su, 'SUITE') + rowlines(su, '.byte',
                  lambda x: str(el[x[2]]['audf'])), 'tt_frq: AUDF (64 kHz)'),
           *macro('SG_TT_COL', rowlines(su, '.byte', col), 'tt_col: the flash colour'),
           *macro('SG_TT_LEN', rowlines(su, '.byte', lambda x: str(el[x[2]]['units'])),
                  'tt_len: the note, units'),
           *macro('SG_TT_GAP', rowlines(su, '.byte', lambda x: str(el[x[2]]['after_units'])),
                  'tt_gap: the quiet after it, units'),
           '; tone: the kinds from this one on hold their colour through their quiet',
           '; (the others go black; 256: none)',
           f'SG_TT_HOLD\t= {hold[0] if hold else 256}\t; '
           + (' '.join(x for k, _, x, _ in su if k in hold) or 'none'), '',
           '; ---- the dead test: show.asm\'s tune (sk_*, not the 8K standalone\'s) and its',
           '; speaker loop',
           *macro('SG_SK_FRQ', checks(de, 'DEAD') + rowlines(de, 'dta',
                  lambda x: str(el[x[2]]['audf'])), 'sk_frq: AUDF at the note\'s clock'),
           *macro('SG_SK_CTL', rowlines(de, 'dta', lambda x: f'${AUDCTL[el[x[2]]["clock"]]:02X}'),
                  'sk_ctl: AUDCTL for the note ($08 64 kHz, $09 15 kHz; voices 3+4 joined)'),
           *macro('SG_SK_COL', rowlines(de, 'dta', col), 'sk_col: the flash colour'),
           *macro('SG_SK_LNL', rowlines(de, 'dta', lambda x: f'<[{lnc(x)}]', 5),
                  'sk_lnl: the note\'s count at its clock, low'),
           *macro('SG_SK_LNH', rowlines(de, 'dta', lambda x: f'>[{lnc(x)}]', 5),
                  'sk_lnh: high'),
           *macro('SG_SK_GPL', rowlines(de, 'dta', lambda x: f'<[{gpc(x)}]' if gpc(x) else '0', 5),
                  'sk_gpl: the gap\'s count at 15 kHz (0: none), low'),
           *macro('SG_SK_GPH', rowlines(de, 'dta', lambda x: f'>[{gpc(x)}]' if gpc(x) else '0', 5),
                  'sk_gph: high'),
           *macro('SG_SP_GQ', rowlines(de, 'dta', lambda x: str(2 * el[x[2]]['after_units']), 14),
                  'sp_gq: the speaker\'s quiet after each kind, half units (0: none)'),
           *macro('SG_SPKK', spkk, 'spk_note\'s tones: SPKK kind, units, AUDF, its tone block '
                  '(the kinds the speaker plays)'),
           '; the speaker\'s pause (T_PAUSE): its quiet, half units',
           f'SG_SPK_PAUSE\t= {2 * el[pause[0]]["units"]}' if pause else '', '']
    return '\n'.join(out)


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--asm', type=Path, help='write the tone tables (build/signals.asm)')
    ap.add_argument('--json', type=Path, help='write the checks\' expectations '
                    '(build/signals.json)')
    a = ap.parse_args()
    try:
        sig = read()
        text = asm(sig)
    except Bad as e:
        sys.exit(f'mksignals: {SIGNALS.relative_to(ROOT)}: {e}')
    if a.asm:
        a.asm.write_text(text, encoding='utf-8')
    if a.json:
        doc = {'source': 'src/common/signals.txt', 'source_md5': sig['source_md5'],
               'unit': round(usecs(1), 6), 'suite_speaker': round(SUITE_SPK),
               'elements': sig['elements'], 'gaps': sig['gaps'], 'colours': sig['colours'],
               'codes': sig['codes']}
        text = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',          # (an innermost list
                      lambda m: '[' + re.sub(r'\s+', ' ', m[1]) + ']',   # on one line)
                      json.dumps(doc, indent=1))
        a.json.write_text(text, encoding='utf-8')
    if not (a.asm or a.json):
        n = sum(len(c['expand']) for c in sig['codes'].values())
        print(f'{SIGNALS.relative_to(ROOT)}: {len(sig["elements"])} elements, '
              f'{len(sig["codes"])} codes ({n} expansions): good')


if __name__ == '__main__':
    main()
