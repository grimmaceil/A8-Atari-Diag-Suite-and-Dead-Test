#!/usr/bin/env python3
"""The one page's table, src/deadtest/rows.txt, as what the dead test's banks
include, build/rows.asm, and what the checks expect, build/rows.json. build.py
runs make() on every build; page() and words() read the json, so a check asks
for the page the cartridge was built with.

A result's number, r (RS_*; the row says which row's), is all that S holds with
no store ($80 | r) and one byte with one. Its size says its kind, on every row:
  0-27     OK (0 plain, or the known OS k of an OS row)
  28       NONE           29  CAN'T TEST
  30-127   BAD: a fault is r >= RS_BAD, nowhere anything else
A RAM row's bad bits are 254 masks, more than r can hold beside $80, so r is
what is SAID and the mask picks what is SHOWN: the test ends with the mask in S,
the line is picked by it (rm_dl), and only then does r = rm_rs[mask] take its
place in S for the words. A phrase is 8 words (Y's three bits), "bank 2 bad bit"
four of them: r names up to three bits, or a 4-bit-wide RAM chip's four (0-3,
4-7: an XE's), and any other four or more are RS_RAM_ANY, "bank 2 bad", with
every one on the screen.
The store holds both (ST_*, from its results' first byte): a result a row, r, at
ST_RES + the row, and a RAM row's whole mask at ST_MASK + the row (0 OK or 8K,
$FF NO RAM or NONE), so any later page can name every bit.

rows.asm: the equates always (ROW_*; LINE_<row> its line on the screen; PART_<row>
its part's bit for MANY FAULTS and PARTR_<row> the one r that counts, 0 any BAD;
RS_*; ST_*; RC_* the colours; W_* a word's place in words.txt from 1, words not
recorded yet after them), then blocks, each only
where its includer asks, all lines 40 screen codes, none across a 4K boundary
(the includer's opt f+ fills what the .aligns skip):
  ROW = n     row n's bank: rl_<r> its lines (a RAM row's sets of bits not);
              rl_dl by 4r, in one page, each line's display-list fragment
              ($42, its address, 0: mkdtext.py's form); pw0, pw1 ...: column
              p by r is the phrase's word p (W_*, 0 the end; PWN columns).
              Everything is found by one index, as with no RAM there is no
              pointer. A number no result has reads 0s
  RMASK = 0/1 and ROW a RAM row's: rm_<mask>, that half's 128 lines (masks
              0-127, 128-255; 0 OK, 255 NO RAM), rm_dl their fragments by
              4 x (mask & 127), two pages, page-aligned
  ROWRS       rm_rs: a mask's r, 256 bytes
  ROWNAMES    the page with no result (the no-store page's names): nb_t8, nb_tx
              the title, nb_1 rows 1-8, nb_o8, nb_ox rows 9-11, nb_12 rows 12-23
  ROWVERD     vd_*: the verdict's lines (vd_f<row> FAULT: its name) and the keys'
"""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkdtext import dta     # noqa: E402
from mkromid import pokey_out, pokey_text, pokey_words   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC, BUILD = ROOT / 'src' / 'deadtest', ROOT / 'build'
MACHINES = {'800': '400/800', 'XL': 'XL/XE'}
NONE, CANT, BAD = 28, 29, 30            # each kind's first number
FIRST = {'OK': 0, 'NONE': NONE, "CAN'T": CANT, 'BAD:': BAD}
LAST = {'OK': NONE, 'NONE': CANT, "CAN'T": BAD, 'BAD:': 128}
# the sets of bad bits that are said, in their numbers' order: one bit, two, three, a x4 chip's
SAID = [m for n in (1, 2, 3) for m in range(255) if m.bit_count() == n] + [0x0F, 0xF0]


def sections():
    """rows.txt: {section: [its lines' cells]}."""
    out = {}
    for ln in (SRC / 'rows.txt').read_text(encoding='utf-8').splitlines():
        if ln[:1] == '[':
            cur = out[ln.strip('[]')] = []
        elif ln and ln[0] != '#':
            cur.append([c.strip() for c in ln.split('|')])
    return out


def machines(which):
    return [m for k, m in MACHINES.items() if which in ('both', k)]


def bits(mask):
    return [b for b in range(8) if mask >> b & 1]


def made(kind):
    """The results mkrows.py makes for a kind: (sym, text, words)."""
    if kind == 'RAM':
        for m in SAID + [m for m in range(1, 255) if m not in SAID]:
            yield (str(m), f"BAD: BIT{'S' * (m.bit_count() > 1)} {' '.join(map(str, bits(m)))}",
                   'bad bit ' + ' '.join(f'd{b}' for b in bits(m)) if m in SAID else 'bad')
    elif kind == 'POKEY':
        yield 'GONE', 'BAD: NOT THERE', 'bad not_there'
        for v in range(1, 16):          # (v: the parts, as P_POKEY*'s results are kept)
            if not pokey_out(v):
                yield f'P{v:02d}', pokey_text(v), 'bad ' + ' '.join(pokey_words(v))
    elif kind[0] == '@':                # a turn of the ROM reads: 'R<turn> Lnn OS $E000   <result>'
        n = dict.fromkeys(('K', 'WSET', 'SWAP'), -1)
        for ln in (SRC / 'romtext.txt').read_text(encoding='utf-8').splitlines():
            if not ln.startswith(f'R{kind[1:]} '):
                continue
            t = re.sub(r' NTSC\b|, ANY', '', ln[20:])           # (NTSC, any set: the plain name)
            if m := re.fullmatch(r'(.*?) +(PASS|NOT ATARI)', t):    # (a known OS: good, by its name)
                sym, text, say = 'K', f'OK   {m[1]}', 'pass'
            elif m := re.fullmatch(r'(.*?) +WRONG SET', t):
                sym, text, say = 'WSET', f'BAD: WRONG SET, {m[1]}', 'bad wrong_set'
            elif m := re.fullmatch(r'SWAP: \$.000 (?:CHIP )?(.*)', t):
                sym, text, say = 'SWAP', f'BAD: SWAPPED, {m[1]}', 'bad swap'
            elif m := re.fullmatch(r'BAD BIT (\d)', t):
                sym, text, say = f'BIT{m[1]}', f'BAD: BIT {m[1]}', f'bad bit d{m[1]}'
            else:
                sym, text, say = {'NOT THERE': 'GONE'}.get(t, t), f'BAD: {t}', f"bad {t.lower().replace(' ', '_')}"
            if sym in n:
                n[sym] += 1
                sym += str(n[sym])
            yield sym, text, say


# rows.asm's own notes for the code that reads it (Tasks 2 and 3 of the one-page plan)
FRAGNOTE = """; rl_dl, rm_dl: a fragment is one row, not a list: the CPU gives it to ANTIC, every
; frame, in time: DLISTL and DLISTH written while the row ABOVE is drawn, after that
; row's first scan line (ANTIC has read its own instruction by then) and before its
; last one ends. framemac.asm's PLAIN does it on the second: WAITROW, STA WSYNC,
; SETDL. Then, in the fragment's own row, the same write to the rest of the list,
; or ANTIC runs on into the next fragment."""
ENDNOTE = """; Back from a word, in this order (ruling OP-6): Y's low four bits all 1, the row's
; words are over (a key in any phrase, or an 8-word phrase's own end); then the table's
; end, BEFORE Y's place is stepped: place p's word is the pass's last when p = PWN-1 or
; pw<p+1> reads 0; only then Y steps. A phrase can be 8 words (bank 2 bad bit 0 1 2
; 3), so PWN can be 8, a place Y's three bits can't hold: INY past 7 carries into
; the pass bit."""


def build_table(version, recorded):
    """rows.txt worked out: the json's dict. A result: [r, its text, its phrase]."""
    s = sections()
    lines = dict(s['lines'])
    names = {r[0]: r[3] for r in s['rows']}
    zp, ram = [r[0] for r in s['rows']].index('ZP'), sum(r[6] == 'RAM' for r in s['rows'])
    t = {'version': version, 'lines': lines, 'colours': dict(s['colours']), 'rows': [],
         'verdicts': [[k, w.split()] for k, w in s['verdicts']],
         'store': {'ST_RES': 0, 'ST_MASK': 16 - zp, 'ST_LEN': 16 + ram},     # (the masks: the RAM rows' alone)
         'title': {m: lines['TITLE'].format(version).ljust(31) + m for m in MACHINES.values()}}
    for sym, on, line, name, say, part, kind, needs in s['rows']:
        found = [('OK', 'OK', 'pass')] * (kind[0] != '@')
        found += [r[1:] for r in s['results'] if r[0] in (sym, kind)] + list(made(kind))
        part, _, only = part.partition(' ')
        needs, _, where = needs.partition(' ')
        if needs:
            found.append(('CANT', f"CAN'T TEST: {names[needs]} BAD", 'cant_test'))
        nxt, res, many = dict(FIRST), {}, None
        for rs, text, words in found:
            k = text.split()[0]         # (a fifth kind of result: a KeyError here)
            if many is None or not rs.isdigit():
                r, nxt[k] = nxt[k], nxt[k] + 1
                if r >= LAST[k]:
                    sys.exit(f'mkrows: {sym} {rs}: no number left for {k}')
                if rs.isdigit() and int(rs) not in SAID:
                    many = r            # (the last number: every other set, said as one)
            res[rs] = [r, text, (say + ' ' + words).split()]
        t['rows'].append({'sym': sym, 'name': name, 'line': int(line), 'part': part, 'only': only,
                          'on': machines(on), 'cant': machines(where or on) if needs else [], 'results': res})
    said = {w for r in t['rows'] for _, _, ws in r['results'].values() for w in ws}
    said |= {w for _, ws in t['verdicts'] for w in ws}
    t['words'] = sorted(said)
    t['wordno'] = {w: n for n, w in enumerate(recorded + sorted(said - set(recorded)), 1)}
    return t


@lru_cache
def table():
    """build/rows.json: the table this build was made with."""
    return json.loads((BUILD / 'rows.json').read_text(encoding='utf-8'))


def row(sym):
    return next(r for r in table()['rows'] if r['sym'] == sym)


def results_of(machine, results):
    """[(the row, its result's sym, r, text, words)] for the rows with a result, in the page's order."""
    for r in table()['rows']:
        if results.get(r['sym']) == 'CANT' and machine not in r['cant']:
            raise KeyError(f"{r['sym']}: no CAN'T TEST on the {machine}")
    return [(r, str(results[r['sym']]), *r['results'][str(results[r['sym']])])
            for r in table()['rows'] if machine in r['on'] and r['sym'] in results]


def judge(machine, results):
    """(the bad rows' names in order, whether they are many faults)."""
    bad = [(r, sym) for r, sym, num, *_ in results_of(machine, results) if num >= BAD]
    parts = {r['part'] for r, sym in bad if r['part'] and r['only'] in ('', sym)}
    return [r['name'] for r, _ in bad], len(parts) > 1


def page(machine, results):
    """The 24 lines on machine ('400/800', 'XL/XE') with results {a row's SYM: its
    result's sym, or a RAM row's bad bits as a number}. Every row's: the page.
    Some rows' alone: the no-store page while those are said (its verdict and keys
    are fixed: no store means no good bank). None: the page as the tests start."""
    t, ln, out = table(), table()['lines'], [''] * 24
    mine = [r for r in t['rows'] if machine in r['on']]
    bad, many = judge(machine, results)
    store = len(results) in (0, len(mine))
    stop = next((n for n in ('BANK 1', 'ZERO PAGE', 'STACK') if n in bad), None) if store else 'BANK 1'
    out[0] = t['title'][machine]
    out[1] = (ln['NORAM'] if not store else ln['TESTING'] if not results else ln['MANY'] if many
              else ln['FAULT'].format(bad[0]) if bad else ln['PASS'])
    for r in mine:
        out[r['line']] = r['name']
    for r, _, _, text, _ in results_of(machine, results):
        out[r['line']] = f"{r['name']:<11}{text}"
    out[22:] = [ln['NOGO'].format(stop) if stop else ln['GO'], ln['TONES']]
    return out


def words(machine, results):
    """What page()'s results say, once on each output: [a phrase, a list of
    words.txt's names]: the good round's one, else every row's (many faults: the
    power supply's first); with some rows' alone, theirs."""
    says, (bad, many) = dict(table()['verdicts']), judge(machine, results)
    said = [w for *_, w in results_of(machine, results)]
    if len(said) == sum(machine in r['on'] for r in table()['rows']):
        return [says['SUPPLY']] * many + said if bad else [says['GOOD']]
    return said


def fit(n=40, k=4096):
    """No k boundary in the next n bytes (4K: ANTIC's memory counter)."""
    return [f'\t.if [*&{k - 1}]+{n}>{k}', f'\t.align {k}', '\t.endif']


def block(label, body):
    """A line's 40 screen codes."""
    return fit() + [label, '\tdta ' + dta(body.ljust(40))]


def column(label, vals, n=16):
    """A table, n to a line (MADS's line length)."""
    return [label] + ['\tdta ' + ','.join(map(str, vals[i:i + n])) for i in range(0, len(vals), n)]


def asm(t):
    out = ['; made by tools/mkrows.py from src/deadtest/rows.txt: do not edit']
    out += [f"ROW_{k}\t= {n}" for n, k in enumerate([r['sym'] for r in t['rows']] + [k for k, _ in t['verdicts']])]
    parts = [p for p in dict.fromkeys(r['part'] for r in t['rows']) if p]
    for r in t['rows']:
        out += [f"LINE_{r['sym']}\t= {r['line']}",
                f"PART_{r['sym']}\t= {1 << parts.index(r['part']) if r['part'] else 0}",
                f"PARTR_{r['sym']}\t= {r['results'][r['only']][0] if r['only'] else 0}"]
    out += [f'{k}\t= {v}' for k, v in t['store'].items()] + [FRAGNOTE, ENDNOTE]
    out += ['RS_OK\t= 0', f'RS_NONE\t= {NONE}', f'RS_CANT\t= {CANT}', f'RS_BAD\t= {BAD}']
    ram = row('B1')['results']
    out += [f"RS_RAM_NORAM\t= {ram['NORAM'][0]}", f"RS_RAM_BIT0\t= {ram['1'][0]}\t; bit n's is n more",
            f"RS_RAM_ANY\t= {ram['127'][0]}\t; four bits or more"]
    out += [f"RS_{r['sym']}_{k}\t= {v[0]}" for r in t['rows'] for k, v in r['results'].items()
            if k not in ('OK', 'NONE', 'CANT', 'NORAM') and not k.isdigit()]
    out += [f'RC_{k}\t= {v}' for k, v in t['colours'].items()]
    out += [f'W_{w}\t= {n}' for w, n in t['wordno'].items()]
    masks = []                          # (a RAM row's: the name by the row, RNAME)
    for half in (0, 128):
        masks += [f'\t.if RMASK={half >> 7}']
        for m in range(half, half + 128):
            text = 'OK' if not m else ram['NORAM' if m == 255 else str(m)][1]
            masks += fit() + [f'rm_{m}', '\tRNAME', f"\tdta d'{text:<29}'"]
        masks += ['\t.align $100', 'rm_dl'] + [f'\tdta $42,a(rm_{m}),0' for m in range(half, half + 128)]
        masks += ['\t.endif']
    out += ['\t.ifdef ROW']
    for sym, name, res in ([(r['sym'], r['name'], r['results']) for r in t['rows']]
                           + [(k, '', {'-': [0, None, w]}) for k, w in t['verdicts']]):
        by = {num: ws for num, _, ws in res.values()}
        top, wide = max(by) + 1, max(map(len, by.values()))
        shown = {num: text for k, (num, text, _) in res.items() if text and not k.isdigit()}
        out += [f'\t.if ROW=ROW_{sym}']
        for num, text in shown.items():
            out += block(f'rl_{num}', f'{name:<11}{text}')
        if shown:
            out.append(f"RLINE\t= {row(sym)['line']}")
            n = max(shown) + 1
            out += fit(4 * n, 256) + ['rl_dl']
            out += [f'\tdta $42,a(rl_{i}),0' if i in shown else '\tdta 0,0,0,0' for i in range(n)]
        out += [f'PWN\t= {wide}']
        for p in range(wide):
            out += column(f'pw{p}', [f'W_{by[i][p]}' if len(by.get(i, ())) > p else 0 for i in range(top)], 8)
        if '1' in res:
            out += ['\t.macro RNAME', f"\tdta d'{name:<11}'", '\t.endm']
        out += ['\t.endif']
    out += ['\t.endif', '\t.ifdef RMASK', *masks, '\t.endif', '\t.ifdef ROWRS']
    out += column('rm_rs', [0] + [ram[str(m)][0] for m in range(1, 255)] + [ram['NORAM'][0]])
    # the page's names: a result's line cut back to its name
    names = [page(m, {'B1': 'NORAM'}) for m in MACHINES.values()]
    for p in names:
        p[row('B1')['line']] = row('B1')['name']
    out += ['\t.endif', '\t.ifdef ROWNAMES']
    for label, p, a, b in (('nb_t8', 0, 0, 1), ('nb_tx', 1, 0, 1), ('nb_1', 0, 1, 9), ('nb_o8', 0, 9, 12),
                           ('nb_ox', 1, 9, 12), ('nb_12', 0, 12, 24)):
        out += fit(40 * (b - a)) + [label]
        out += ["\tdta d'" + ln.ljust(40) + "'" for ln in names[p][a:b]]
    out += ['\t.endif', '\t.ifdef ROWVERD']
    ln = t['lines']
    for label, text in [('vd_test', ln['TESTING']), ('vd_pass', ln['PASS']), ('vd_many', ln['MANY'])] + [
            (f'vd_f{n}', ln['FAULT'].format(r['name'])) for n, r in enumerate(t['rows'])] + [
            ('vd_go', ln['GO'])] + [(f'vd_no{n}', ln['NOGO'].format(t['rows'][n]['name'])) for n in (1, 2, 3)]:
        out += block(label, text)
    return '\n'.join(out + ['\t.endif']) + '\n'


def make(version, recorded):
    """build/rows.json, then build/rows.asm from it. recorded: words.txt's words, in order."""
    (BUILD / 'rows.json').write_text(json.dumps(build_table(version, recorded)), encoding='utf-8')
    table.cache_clear()
    (BUILD / 'rows.asm').write_text(asm(table()), encoding='latin-1')
