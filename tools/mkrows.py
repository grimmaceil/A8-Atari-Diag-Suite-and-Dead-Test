#!/usr/bin/env python3
"""The board's table, src/deadtest/rows.txt, as what the dead test's banks
include, build/rows.asm, what the suite's images include, build/board.asm (board()'s
notes) and build/results.asm (the results' numbers alone), and what the checks expect, build/rows.json. build.py
runs make() on every build; page() and words() read the json, so a check asks
for the page the cartridge was built with.

A result's number, r (RS_*; the row says which row's), is all that S holds with
no store ($80 | r) and one byte with one. Its size says its kind, on every row:
  0-26     OK (0 plain, or the known OS k of an OS row)
  27       NONE
  28, 29   CAN'T TEST, for the row's first need or its second (rows.txt's NEEDS)
  30-127   BAD: a fault is r >= RS_BAD, nowhere anything else
r is what is SAID. What is SHOWN is picked by a line's index in its row's table
(ruling OP-11): the row's test ends with the index, and the table gives the line,
its colour and r. A chip's or an OS row's index is r itself. A RAM row's bad bits
are 254 masks, more than r can hold beside $80 and more lines than a bank holds,
so its index is the mask, over PARTS banks (RP_1-3: each part's first mask; a
part's own index starts at 0), its other lines after part 0's masks (RX_<row>_*). A phrase
is 8 words (Y's three bits), "bank 2 bad bit" four of them: r names up to three
bits, or a 4-bit-wide RAM chip's four (0-3, 4-7: an XE's), and any other four or
more are RS_RAM_ANY, "bank 2 bad", with every one on the screen.
The store holds both (ST_*, from its results' first byte): a result a row, r, at
ST_RES + the row, and a RAM row's whole mask at ST_MASK + the row ($FF NO RAM; 0
where there are none to name: OK, 8K, NONE, CAN'T TEST, UNSTABLE), so any later page can name every bit.

rows.asm, the dead test's rows alone: the equates always (ROW_*, the verdicts' two after the rows'; LINE_<row> its line on the screen; PART_<row>
its part's bit for MANY FAULTS and PARTR_<row> the first r that doesn't count, 128 none;
RS_*; RP_*, RX_*; ST_*; RC_* the colours; W_* a word's place in words.txt from 1, words not
recorded yet after them), then blocks, each only
where its includer asks, all lines 40 screen codes, none across a 4K boundary
(the includer's opt f+ fills what the .aligns skip):
  ROW = n, PART = p   part p of row n's lines, by index: rl_<i> the line and $FF
              after it, within one page; rl_dl, page-aligned, by 4i its display-list
              fragment ($42, its address, 0: mkdtext.py's form); rl_lo, rl_pg its
              address's low byte and its page; rl_c its colour; rl_r its
              r. RLINE its line on the page, ROWOFF what
              row.asm's MACH says on the machine the row is not on ($FF: none),
              ROWTEST the row's test (the working border, then row.asm's RT_<row>,
              a RAM row's RT_RAM). Part 0 has
              the phrases too: pw0, pw1 ...: column p by r is the phrase's word p
              (W_*, 0 the end; PWN columns). Everything is found by one index, as with
              no RAM there is no pointer. A number no result has reads 0s
  ROWNAMES    the page with no result (the no-store page's names): nb_t8, nb_tx
              the title, nb_1 rows 1-7, nb_o8, nb_ox rows 8-10 (the OS's), nb_a rows 11-13
              (from ANTIC's), nb_22 rows 22-23 (14-21 are blank, as nb_ox's last is)
  ROWVERD     vd_*: the verdict's lines (vd_f<row> FAULT: its name) and the keys', each in one page; vd_unst and vd_cmmu the
              results the page gives (page.asm's UNSTAB; bank 2's CAN'T TEST: MMU BAD)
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
SIZE = {'400/800': '48K', 'XL/XE': '64K'}       # the menu's total where a check gives none (results' SIZE)
NONE, CANT, BAD = 27, 28, 30            # each kind's first number
FIRST = {'OK': 0, 'NONE': NONE, 'BAD:': BAD}
LAST = {'OK': NONE, 'NONE': CANT, 'BAD:': 128}
# the sets of bad bits that are said, in their numbers' order: one bit, two, three, a x4 chip's
PARTS = (0, 60, 126, 191, 256)              # a RAM row's banks: each one's first mask (part 0 has the test and the words too)
NOGOLEN = 21                            # NO GO ON's columns of row 22 (the longest name after them: INCOGNITO V0.16.99)
AT = {'MMU': 30, 'B58': 31, 'XRAM': 32}     # a row's result outside DTRES's first 16 and the tests' six: vars.asm's DT_MMU, DT_B58, DT_XRAM
NONE8 = ('B58', 'BASIC')                # a 400/800 has none of these, run or not (the menu: NONE with no test)
XRONLY = ('MMU', 'XRAM')                # the RAM test's lines that only an image with xr.asm (XR) fills: the 8K RAM tape has no such line
OFF = ': OFF IN SET-UP'                 # [results]' {off}
MARKS = {'{off}': '\xF8', '{size}': '\xF9', '{bank}': '\xFA', '{bits}': '\xFB'}      # a text's runtime parts: board.asm's in-line marks
OWN = ('MENU', 'T1')                    # the screens whose verdict has the cartridge's own CRC32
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
FRAGNOTE = """; rl_dl: a fragment is one row, not a list: the CPU gives it to ANTIC, every
; frame, in time: DLISTL and DLISTH written while the row ABOVE is drawn, after that
; row's first scan line (ANTIC has read its own instruction by then) and before its
; last one ends (row.asm's rs_f: on the second). Then, in the fragment's own row, the same write to the rest of the list,
; or ANTIC runs on into the next fragment."""
ENDNOTE = """; Back from a word (ruling OP-6; a key is row.asm's own look, OP-12): the table's
; end, BEFORE Y's place is stepped: place p's word is the pass's last when p = PWN-1 or
; pw<p+1> reads 0; only then Y steps. A phrase can be 8 words (bank 2 bad bit 0 1 2
; 3), so PWN can be 8, a place Y's three bits can't hold: INY past 7 carries into
; the pass bit."""


def build_table(version, recorded):
    """rows.txt worked out: the json's dict. A result: [r, its text, its phrase]."""
    s = sections()
    lines = dict(s['lines'])
    names = {r[0]: r[4] for r in s['rows']}
    dead = [r for r in s['rows'] if 'DEAD' in r[5]]
    zp, ram = [r[0] for r in dead].index('ZP'), sum(r[8] == 'RAM' for r in dead)
    t = {'version': version, 'lines': lines, 'colours': dict(s['colours']), 'rows': [],
         'verdicts': [[k, w.split()] for k, w in s['verdicts']],
         'boards': {k: {'400/800': a, 'XL/XE': b, 'DEAD': d} for k, a, b, d in s['boards']},
         'store': {'ST_RES': 0, 'ST_MASK': 16 - zp, 'ST_LEN': 16 + ram},     # (the masks: the RAM rows' alone)
         'screens': {k: {'name': name, 'key': key, 'work': work.split(), 'done': done.split()}
                     for k, name, key, work, done in s['screens']}}
    for sym, on, line, field, name, screens, say, part, kind, needs in s['rows']:
        field = field and [(f := field.rsplit(None, 2))[0], int(f[1]), int(f[2])]
        found = {} if kind[0] == '@' else {'OK': ('OK', 'pass')}
        found |= {r[1]: (*r[2:], '')[:2] for r in s['results'] if r[0] in (sym, kind)} | {k: v for k, *v in made(kind)}
        part, _, nots = part.partition(' -')
        out = lambda k: k.rstrip('0123456789') in nots.split()      # (doesn't count: numbered last, so one compare tells)
        found = dict(sorted(found.items(), key=lambda f: out(f[0])))
        cant, nxt, res, many = {}, dict(FIRST), {}, None
        for rs, (text, words) in found.items():
            k = text.split()[0].split('{')[0]       # (a fifth kind of result: a KeyError here)
            if many is None or not rs.isdigit():
                r, nxt[k] = nxt[k], nxt[k] + 1
                if r >= LAST[k]:
                    sys.exit(f'mkrows: {sym} {rs}: no number left for {k}')
                if rs.isdigit() and int(rs) not in SAID:
                    many = r            # (the last number: every other set, said as one)
            res[rs] = [r, text, (say and say + ' ' + words).split()]
        for i, need in enumerate(needs.split(',')):
            if need:
                need, _, where = need.strip().partition(' ')
                res['CANT' + '2' * i] = [CANT + i, f"CAN'T TEST: {names.get(need, need)} BAD", (say and say + ' cant_test').split()]
                cant['CANT' + '2' * i] = machines(where or on)
        # (a CAN'T TEST for a part that lets nothing go on, NO GO ON's three, never leaves the dead test: the suite has no text for it)
        stay = [k for k in cant if 'DEAD' in screens.split() and re.search(r': (.*) BAD', res[k][1])[1] in {r[4] for r in dead[zp:zp + 3]}]
        t['rows'].append({'sym': sym, 'name': name, 'line': int(line), 'field': field or None, 'screens': screens.split(), 'part': part,
                          'only': min((v[0] for k, v in res.items() if out(k)), default=128), 'on': machines(on), 'cant': cant, 'results': res,
                          'deadonly': stay})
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


def shown(machine, screen):
    """The rows on machine's screen: the menu's are every row of its board."""
    return [r for r in table()['rows'] if machine in r['on'] and (screen == 'MENU' or screen in r['screens'])]


def bitsd(mask):
    """A bad bank's bits after BIT, as lines 12 and 13 have them: ' 4', 'S 06'."""
    return 'S ' * (mask.bit_count() > 1) + ' ' * (mask.bit_count() == 1) + ''.join(map(str, bits(mask)))


def results_of(machine, results, screen='DEAD'):
    """[(the row, its result's sym, r, text, words)] for screen's rows with a result, in the board's order. A result with
    runtime parts ([results]' {bits}, {bank}): 'SYM:its bad bits, hex:the bank's value, hex'; {size} is results' XK, and
    {off} shows with its BOARD on a 400/800."""
    for r in table()['rows']:
        if str(results.get(r['sym'])) in ('CANT', 'CANT2') and machine not in r['cant'].get(results[r['sym']], ()):
            raise KeyError(f"{r['sym']}: no CAN'T TEST on the {machine}")
    out = []
    for r in shown(machine, screen):
        if r['sym'] in results:
            sym, *a = str(results[r['sym']]).split(':')
            num, text, ws = r['results'][sym]
            if '{' in text:
                text = text.format(bits=bitsd(int(a[0], 16)) if a else '', bank=a[1] if a[1:] else '', size=results.get('XK', ''),
                                   off=OFF * (bool(results.get('BOARD')) and machine == '400/800'))
            out.append((r, sym, num, text, ws))
    return out


def judge(machine, results, screen='DEAD'):
    """(the bad rows' names in order, whether they are many faults). A bad zero page or stack
    is bank 1's where that is bad too (ruling OP-18): its name first, for its chips."""
    bad = [(r, num) for r, _, num, *_ in results_of(machine, results, screen) if num >= BAD]
    parts = {r['part'] for r, num in bad if r['part'] and num < r['only']}
    syms = [r['sym'] for r, _ in bad]
    first = [row('B1')['name']] if syms[:1] in (['ZP'], ['STACK']) and 'B1' in syms else []
    return first + [r['name'] for r, _ in bad], len(parts) > 1


def kinds(machine, results, screen='DEAD'):
    """{a line: its colour's kind ([colours]: OK, NONE, CANT, BAD)} for results' rows: a line of fields is BAD with any
    of them at once, else its last field's, and none till that one has its result (board.asm's bl_o, row.asm's STPUT)."""
    out, last = {}, {r['line']: r['sym'] for r in shown(machine, screen)}      # (a line's last row)
    for r, _, num, *_ in results_of(machine, results, screen):
        k = next(k for k, n in (('BAD', BAD), ('CANT', CANT), ('NONE', NONE), ('OK', 0)) if num >= n)
        if k == 'BAD' or out.get(r['line']) != 'BAD' and last[r['line']] == r['sym']:
            out[r['line']] = k          # (red at once and for good; any other colour is the last field's, when it has its result)
    return out


def states(machine, results, line, screen='DEAD'):
    """A line's texts as its rows' results come, in the table's order: its name or names alone first."""
    rows = [r for r in shown(machine, screen) if r['line'] == line]
    out = [named(machine, rows[0])] if rows else ['']
    text = {r['sym']: t for r, _, _, t, _ in results_of(machine, results, screen)}
    for r in rows:
        if r['sym'] in text:
            out.append(put(out[-1], r, text[r['sym']]))
    return out


def ftext(text, width):
    """A result's text in a field width columns wide (ruling R1): OK, OK 8K, NO RAM, UNSTBL, BAD and the bad bits
    as digits, with more than fit the first and a +."""
    if text[:8] == 'BAD: BIT':
        d, cap = ''.join(text.split()[2:]), width - 4
        return 'BAD ' + (d if len(d) <= cap else d[:cap - 1] + '+')
    return {'BAD: NO RAM': 'NO RAM', 'BAD: UNSTABLE': 'UNSTBL'}.get(text) or ' '.join(text.split())


def flen(r):
    """A field's columns: its short name, a blank, its result."""
    return len(r['field'][0]) + 1 + r['field'][2]


def put(line, r, text=''):
    """line with row r's name and result text in their place: a field's columns alone, else the whole line."""
    if not r['field']:
        return f"{r['name']:<11}{text}".rstrip()
    short, col, width = r['field']
    cell = f"{short} {ftext(text, width) if text else ''}".ljust(flen(r))
    return (line.ljust(col)[:col] + cell + line[col + len(cell):]).rstrip()


def named(machine, r):
    """Row r's line with no result: its name, or every field's."""
    out = ''
    for q in table()['rows']:
        if q['line'] == r['line'] and machine in q['on']:
            out = put(out, q)
    return out


def keys(machine, screen, ks, size=None, board=None):
    """Rows 21 to 23: a test's name at the right edge of the first; the [lines] ks, and at the right edge of row 22 (the menu's
    23) the machine and its RAM (size '': the 8K RAM tape's part 3 has no count), the dead test's the machine and the version;
    board ([boards]): its name for the machine's."""
    t, dead = table(), screen == 'DEAD'
    who = t['boards'][board]['DEAD' if dead else machine] if board else machine
    out = [t['lines'].get(k, k) for k in (['', *ks, '', ''])[:3]]
    for i, name in ((0, '' if dead else t['screens'][screen]['name']),
                    (1 + (screen == 'MENU'), t['screens'][screen]['name'].format(t['version'], machine=who) if dead else
                     f'{who} {SIZE[machine] if size is None else size}'.rstrip())):
        if len(out[i]) + len(name) >= 40:
            sys.exit(f'mkrows: {screen}: no room for {name!r} beside {out[i]!r}')
        out[i] = (out[i].ljust(40 - len(name)) + name).rstrip()
    return out


def page(machine, results, screen='DEAD'):
    """The 24 lines of screen (rows.txt's [screens]) on machine ('400/800', 'XL/XE')
    with results {a row's SYM: its result's sym, or a RAM row's bad bits as a number}:
    rows the screen doesn't show are passed over, a row with none hasn't run. The dead
    test's: every row's, the page; some rows' alone, the no-store page while those are said
    (its verdict and keys are fixed: no store means no good bank); none, the page as the
    tests start. A test's own drawing isn't here: its lines are blank. Test 1's own find, 'OWN',
    is no row, only a verdict's, there and on the menu: BAD the cartridge's CRC32, CANT the CRC32s' RAM or
    the cartridge's own not read to its end, OK neither. On test 1's screen its last: none, and it is at work."""
    t, ln, out = table(), table()['lines'], [''] * 24
    s, mine, has = t['screens'][screen], shown(machine, screen), results_of(machine, results, screen)
    bad, many = judge(machine, results, screen)
    own = results.get('OWN') if screen in OWN else None
    store = screen != 'DEAD' or len(has) in (0, len(mine))
    verdict, *ks = s['work'] if len(has) < len(mine) or screen == 'T1' and not own else ['', *s['done']]
    if not store:
        verdict, ks = 'NORAM', s['done']
    elif verdict != 'TESTING':
        verdict = 'CART' if own == 'BAD' else 'MANY' if many else 'FAULT' if bad else verdict or (
            'NOTALL' if own == 'CANT' or any(CANT <= r < BAD for _, _, r, *_ in has) else 'PASS')
    out[0] = ln[verdict].format(*bad[:1])
    for r in mine:
        out[r['line']] = put(out[r['line']], r)
    for r, _, num, text, _ in has:
        if CANT <= num < BAD and screen not in ('DEAD', 'MENU'):
            text = text.partition(':')[0]           # (a part's fault is named on those two alone)
        out[r['line']] = put(out[r['line']], r, text)
    if screen == 'MENU':
        for k, line in digits(machine).items():
            out[line] = out[line].ljust(39) + k
    stop = next((short(n) for n in ('BANK 1', 'ZERO PAGE', 'STACK') if n in bad), None) if store else 'BANK 1'
    if screen == 'DEAD':
        ks = [ln['NOGO'].format(stop) if k == 'GO' and stop else k for k in ks if k != 'TONES' or bad or not store]
    nopb = machine == 'XL/XE' and any(r['sym'] == 'PIA' and num >= BAD for r, _, num, *_ in results_of(machine, results, 'DEAD'))
    out[21:] = keys(machine, screen, ks, results.get('SIZE', '48K' if nopb else None), results.get('BOARD'))     # (an XL/XE's PIA bad: no port B, the 48K it reaches)      # (TONES, its code's keys: a fault's page alone)
    return out


def short(name):
    """A row's name as its field has it (NO GO ON's)."""
    return next(r['field'][0] if r['field'] else name for r in table()['rows'] if r['name'] == name)


def digits(machine):
    """{a test's key on the menu: the first line it fills on machine}."""
    return {s['key']: shown(machine, k)[0]['line'] for k, s in table()['screens'].items() if s['key']}


def words(machine, results):
    """What the dead test says of page()'s results, once on each output: [a phrase, a list of
    words.txt's names]: the good round's one (no line BAD), else every row's (many faults: the
    power supply's first); with some rows' alone, theirs."""
    says, (bad, many) = dict(table()['verdicts']), judge(machine, results)
    said = [w for *_, w in results_of(machine, results)]
    if len(said) == len(shown(machine, 'DEAD')):
        return [says['SUPPLY']] * many + said if bad else [says['GOOD']]
    return said


def fit(n=40, k=4096):
    """No k boundary in the next n bytes (4K: ANTIC's memory counter)."""
    return [f'\t.if [*&{k - 1}]+{n}>{k}', f'\t.align {k}', '\t.endif']


def phrases(by):
    """Part 0's: the phrases by r, a column a place."""
    wide, top = max(map(len, by.values())), max(by) + 1
    out = ['\t.if PART=0', f'PWN\t= {wide}']
    for p in range(wide):
        out += column(f'pw{p}', [f'W_{by[i][p]}' if len(by.get(i, ())) > p else 0 for i in range(top)], 8)
    return out + ['\t.endif']


def dd(text):
    """A dead test's text as dta arguments: v, the down arrow, is its font's own (store.asm's DFONT, screen code $3C);
    > and ^ are the font's characters."""
    return ',$3C,'.join(dta(p) for p in text.split('v'))


def block(label, body, n=40, k=4096):
    """A line's 40 screen codes."""
    return fit(n, k) + [label, '\tdta ' + dd(body.ljust(40))]


def column(label, vals, n=16):
    """A table, n to a line (MADS's line length)."""
    return [label] + ['\tdta ' + ','.join(map(str, vals[i:i + n])) for i in range(0, len(vals), n)]


def others(res):
    """A RAM row's lines that are no mask's: (sym, its index in part 0, after the masks)."""
    return [(k, PARTS[1] + i) for i, k in enumerate(k for k in res if k not in ('OK', 'NORAM') and not k.isdigit())]


def results_eq(rows):
    """The results' numbers, RS_*."""
    out = ['RS_OK\t= 0', f'RS_NONE\t= {NONE}', f'RS_CANT\t= {CANT}\t; the first need; RS_CANT + 1 the second', f'RS_BAD\t= {BAD}']
    ram = row('B1')['results']
    out += [f"RS_RAM_NORAM\t= {ram['NORAM'][0]}", f"RS_RAM_BIT0\t= {ram['1'][0]}\t; bit n's is n more",
            f"RS_RAM_ANY\t= {ram['127'][0]}\t; four bits or more"]
    return out + [f"RS_{r['sym']}_{k}\t= {v[0]}" for r in rows for k, v in r['results'].items()
                  if k not in ('OK', 'NONE', 'CANT', 'CANT2', 'NORAM') and not k.isdigit()]


def asm(t):
    out = ['; made by tools/mkrows.py from src/deadtest/rows.txt: do not edit']
    rows = [r for r in t['rows'] if 'DEAD' in r['screens']]
    out += [f"ROW_{k}\t= {n}" for n, k in enumerate([r['sym'] for r in rows] + [k for k, _ in t['verdicts']])]
    parts = [p for p in dict.fromkeys(r['part'] for r in rows) if p]
    for r in rows:
        out += [f"LINE_{r['sym']}\t= {r['line']}",
                f"PART_{r['sym']}\t= {1 << parts.index(r['part']) if r['part'] else 0}",
                f"PARTR_{r['sym']}\t= {r['only']}"]
    out += [f'{k}\t= {v}' for k, v in t['store'].items()] + [FRAGNOTE, ENDNOTE]
    out += results_eq(rows)
    out += [f'RP_{n}\t= {PARTS[n]}' for n in (1, 2, 3)]
    out += [f"RX_{r['sym']}_{k}\t= {i}" for r in rows if '1' in r['results'] for k, i in others(r['results'])]
    out += [f'RC_{k}\t= {v}' for k, v in t['colours'].items()]
    out += [f'W_{w}\t= {n}' for w, n in t['wordno'].items()]
    out += ['\t.ifdef ROW']
    off = {'both': '$FF\t; on both', '400/800': '0\t; not on an XL/XE', 'XL/XE': '$40\t; not on a 400/800'}
    for r in rows:
        sym, res = r['sym'], r['results']
        shown = {num: (text, num) for k, (num, text, _) in res.items() if not k.isdigit()}      # index: (text, r)
        parts = [shown]
        if '1' in res:                  # a RAM row: by the mask, its other lines after part 0's
            by = {0: res['OK'], **{m: res[str(m)] for m in range(1, 255)}, 255: res['NORAM']}
            parts = [{m - a: (by[m][1], by[m][0]) for m in range(a, b)} for a, b in zip(PARTS, PARTS[1:])]
            parts[0] |= {i: (res[k][1], res[k][0]) for k, i in others(res)}
        fld, last = r['field'], [q['sym'] for q in rows if q['line'] == r['line']][-1] == sym
        whole = lambda text: put(named(r['on'][0], r), r, text) if fld else f"{r['name']:<11}{text}"
        out += [f'\t.if ROW=ROW_{sym}', f"RLINE\t= {r['line']}",
                f"RFCOL\t= {fld[1] if fld else 0}\t; a field's own columns of the line (RFLEN 0: the whole line)",
                f"RFLEN\t= {flen(r) if fld else 0}", f"RFLAST\t= {int(last)}\t; the line's last row: its green waits for it",
                f"ROWOFF\t= {off[r['on'][0] if len(r['on']) == 1 else 'both']}",
                '\t.macro ROWTEST', '\tlda #RC_WORK', '\tsta COLBK', f"\tRT_{'RAM' if len(parts) > 1 else sym}", '\t.endm']
        for p, lines in enumerate(parts):
            n = max(lines) + 1
            col = [t['colours'][next(k for k, n in (('BAD', BAD), ('CANT', CANT), ('NONE', NONE), ('OK', 0)) if num >= n)]
                   for num in (lines.get(i, ('', 0))[1] for i in range(n))]
            out += [f'\t.if PART={p}']
            for i, (text, _) in lines.items():
                out += block(f'rl_{i}', whole(text), 41, 256) + ['\tdta $FF']
            out += ['rl_end', '\t.align $100', 'rl_dl']
            out += [f'\tdta $42,a(rl_{i}),0' if i in lines else '\tdta 0,0,0,0' for i in range(n)]
            out += column('rl_lo', [f'<rl_{i}' if i in lines else 0 for i in range(n)], 8)
            out += column('rl_pg', [f'rl_{i}/256' if i in lines else 0 for i in range(n)], 4)
            out += column('rl_c', col) + column('rl_r', [lines.get(i, ('', 0))[1] for i in range(n)])
            out += ['\t.endif']
        out += phrases({num: ws for num, _, ws in res.values()}) + ['\t.endif']
    # the verdicts' phrases: one bank's, the row after the last, by r in [verdicts]' order (page.asm's pg_say)
    out += [f"\t.if ROW=ROW_{t['verdicts'][0][0]}"] + phrases({i: w for i, (_, w) in enumerate(t['verdicts'])}) + ['\t.endif']
    out += ['\t.endif']
    # the page's names: the no-store page, its rows with no result
    names = [page(m, {'B1': 'NORAM'}) for m in MACHINES.values()]
    for p, m in zip(names, MACHINES.values()):
        p[row('B1')['line']] = named(m, row('B1'))
    out += ['\t.ifdef ROWNAMES']
    o, c, e = row('OD8')['line'], row('ANTIC')['line'], row('POKEY')['line'] + 1
    if (o, c, e) != (5, 8, 11) or any(p[e:22] != [''] * (22 - e) for p in names):
        sys.exit('mkrows: the dead test\'s blocks: rows 0-4, the OS\'s 5-7 (an XL/XE\'s 7 its MMU), 8-10, 11-21 blank')
    for label, p, a, b in (('nb_1', 0, 0, o), ('nb_o8', 0, o, c), ('nb_ox', 1, o, c), ('nb_a', 0, c, e),
                           ('nb_bl', 0, e, e + 2), ('nb_228', 0, 22, 24), ('nb_22x', 1, 22, 24)):
        out += fit(40 * (b - a)) + [label]
        out += ['\tdta ' + dd(ln.ljust(40)) for ln in names[p][a:b]]
    out += ['\t.endif', '\t.ifdef ROWVERD']
    ln, b1 = t['lines'], row('B1')
    go = [(f'vd_go{k}', keys(m, 'DEAD', ['GO'])[1]) for k, m in zip('8x', MACHINES.values())]
    go += [(f'vd_b{k}', keys('', 'DEAD', ['GO'], board=k)[1]) for k in t['boards']]      # (a board's name for the machine's)
    bcol = min(len(g) - len(g[len(ln['GO']):].lstrip()) for _, g in go[2:])
    for label, text in [('vd_test', ln['TESTING']), ('vd_pass', ln['PASS']), ('vd_many', ln['MANY'])] + [
            (f'vd_f{n}', ln['FAULT'].format(r['name'])) for n, r in enumerate(rows)] + go + [
            ('vd_unst', b1['results']['UNSTABLE'][1]), ('vd_unsf', ftext(b1['results']['UNSTABLE'][1], b1['field'][2])),
            ('vd_cmmu', row('B2')['results']['CANT2'][1])]:      # (bank 2's, the self-test in its place: page.asm's judge)
        out += block(label, text, 40, 256)
    out += ['vd_end', f"VDU_COL\t= {b1['field'][1] + len(b1['field'][0]) + 1}\t; where bank 1's field has its result,",
            f"VDU_LEN\t= {b1['field'][2]}\t; and how wide", f"VDN_LEN\t= {NOGOLEN}\t; NO GO ON's columns: the machine after them stays",
            f"VDB_COL\t= {bcol}\t; where a board's name starts on vd_b*'s row 22, to the row's end"] + fit(120, 256)
    if far := [g for _, g in go if g[len(ln['GO']):NOGOLEN].strip()]:      # (a name NO GO ON's columns would cut)
        sys.exit(f'mkrows: {far[0]!r}: the name reaches NO GO ON\'s {NOGOLEN} columns')
    for n in (1, 2, 3):
        text = ln['NOGO'].format(rows[n]['field'][0])
        if len(text) >= NOGOLEN:
            sys.exit(f'mkrows: {text}: over NO GO ON\'s {NOGOLEN} columns')
        out += block(f'vd_no{n}', text, 40, 256)
    return '\n'.join(out + ['\t.endif']) + '\n'


def board(t):
    """build/board.asm. The includer sets IN_<screen> = 1 for each screen it has (rows.txt's
    [screens], not the dead test's: that is rows.asm's) and ARB, its font's first arrow; it gets
    the equates and only what those screens show.
      BD_<row> its line; BS_<screen> its number, a test's its digit on the menu, the menu's 9;
      BL_ROW, BL_COL, BL_LEN where the menu's PICK has the long memory test, its 9= on;
      RC_* the colours. The results, RS_* (RS_CANT to RS_BAD-1 the two CAN'T TESTs), are build/results.asm's,
      which vars.asm includes: every image of the suite has them, with the board or without.
      bs_tab  the screens here: BS_*, the column of row 21 where its name starts (40, row 22's start: the menu, no
              name), then the texts' addresses: row 22, the name before it, and 23 while a line has no result, the same
              after. $FF ends it. (The machine and its RAM: machine.asm's, from machine_names())
      bd_tab  the rows here, in the board's order: BDLEN bytes each: the line, with BDF_800 or
              BDF_XL (on that machine alone) and BDF_KEY (its test's first line: the menu's
              digit); its test's number, 8 none (a chip's: the menu's alone); its name; its
              results; BD_<row> again (the line, and from bit 5 which of the line's fields: bline's X);
              a field's column, and its columns in all with $80 on the line's last (0, 0: the whole line). $FF ends it
      results (r, the text's address), r rising: a result's text is the last whose r isn't above
              it. $FF, above every r, ends them; rows with the same results share one list. None for a result that
              never leaves the dead test (rows.json's deadonly: the MMU's CAN'T TEST: BANK 1 BAD, with which nothing goes on)
      bd_menu (the menu alone) bd_tab's rows again, as long an entry: where the row's result is, from DTRES
              (vars.asm); its PART bit for MANY FAULTS, and $80 where a 400/800 has none, run or not; the first r
              that doesn't count, 128 none; where its two needs' results are, its own where it has none or
              the dead test says it itself; what the end plays for it (menu.asm's msound)
      bt_*    the texts, screen codes, each once ($F7 for a fault's "BAD: "; $F8-$FB a result's runtime parts, MARKS) (a field's name: its short one, $FF, the part's own, $FF) (a CAN'T TEST a part). $FF ends one; $FE too, and then the row's bad bits
              are written, a blank before each; $FC and a number too: a field's, the bits as digits alone, that many
              at most (more: a + for the last); $FD ends it on a test's screen, on the menu
              the part's name goes on
      bv_*    the verdicts (bv_cart the menu's and test 1's: the cartridge's own CRC32); bv_fault, then the row's name"""
    out = ['; made by tools/mkrows.py from src/deadtest/rows.txt: do not edit']
    rows, menu = t['rows'], {'MENU'}
    num = {k: int(s['key'] or 9) for k, s in t['screens'].items() if k != 'DEAD'}
    tests = {r['sym']: next((k for k in r['screens'] if k != 'DEAD'), None) for r in rows}
    pool = {}                           # text: the screens that need it

    def text(s, who):
        pool.setdefault(s, set()).update(who)
        return f'bt_{list(pool).index(s)}'

    def when(who, body):
        return ['\t.if ' + ' .or '.join([f'[.def IN_{k}]' for k in num if k in who]
                                         + ['[[.def IN_RAM] .and [.def XR]]'] * ('XR' in who))] + body + ['\t.endif']
    ordl = lambda r: [q['sym'] for q in rows if q['line'] == r['line'] and q['on'] == r['on']]      # (a line's rows: its fields)
    bid = lambda r: r['line'] | ordl(r).index(r['sym']) << 5
    out += [f"BD_{r['sym']}\t= {bid(r)}" for r in rows] + [f'BS_{k}\t= {n}' for k, n in num.items()]
    pick, row = t['lines']['PICK'], 22 + t['screens']['MENU']['done'].index('PICK')
    out += [f'BL_ROW\t= {row}', f"BL_COL\t= {pick.index('9=')}", f"BL_LEN\t= {len(pick) - pick.index('9=')}"]
    out += [f"BN_RAM\t= {40 - len(t['screens']['RAM']['name'])}\t; the RAM test's name's column on row 21 (held.asm)"]
    out += [f'RC_{k}\t= {v}' for k, v in t['colours'].items()]
    out += ['BDF_800\t= $80', 'BDF_XL\t= $40', 'BDF_KEY\t= $20', 'BDLEN\t= 9', 'bs_tab']
    for k, n in num.items():
        s = t['screens'][k]
        for m, b in [(m, b) for m in MACHINES.values() for b in (None, *t['boards'])]:
            keys(m, k, s['done'], '1088K', b), keys(m, k, s['work'][1:], '1088K', b)    # (the longest machine has its room)
        ks = [x for st in (s['work'][1:], s['done']) for x in (list(st) + ['', ''])[:2]]
        ks = [s['name'] * (i % 2 == 0) + t['lines'].get(x, x) for i, x in enumerate(ks)]
        out += when({k}, [f"\tdta {n},{40 - len(s['name'])},a({','.join(text(x, {k}) for x in ks)})"])
    out += ['\tdta $FF', 'bd_tab']
    lists, shared, first = [], {}, {(m, k): shown(m, k)[0]['sym'] for m in MACHINES.values() for k in set(tests.values()) - {None}}
    for r in rows:
        sym, k = r['sym'], tests[r['sym']]
        who = menu | ({'XR'} if sym in XRONLY else {k}) - {None}
        flags = 0 if len(r['on']) == 2 else 0x80 if r['on'] == ['400/800'] else 0x40
        flags |= 0x20 * any(first.get((m, k)) == sym for m in r['on'])
        fld = r['field']
        name, lst, last = text(fld[0] + '\x00' + r['name'] if fld else r['name'], who), [], None      # (a field's: both names)
        for n, s in sorted((n, s) for k, (n, s, _) in r['results'].items() if k not in r['deadonly']):
            if s[:8] == 'BAD: BIT' and fld:
                s = 'BAD \xFC' + chr(fld[2] - 4)                 # (a field's: its mask as digits, so many at most)
            elif fld:
                s = ftext(s, fld[2])
            elif s[:8] == 'BAD: BIT' and '1' in r['results']:
                s = re.match(r'BAD: BITS?', s)[0] + '\xFE'      # (a RAM row's: then its mask)
            if s != last:
                lst.append(f'\tdta {n},a({text(s, who)})')
            last = s
        at = shared.setdefault((*lst, *sorted(who)), f'br_{sym}')
        out += when(who, [f"\tdta ${r['line'] | flags:02X},{num[k] if k else 8},a({name},{at}),{bid(r)},"
                          f"{fld[1] if fld else 0},{(flen(r) | 0x80 * (ordl(r)[-1] == r['sym'])) if fld else 0}"])
        if at == f'br_{sym}':
            lists += when(who, [at] + lst + ['\tdta $FF'])
    out += ['\tdta $FF'] + lists
    parts = [p for p in dict.fromkeys(r['part'] for r in rows) if p]
    at = {r['sym']: n if n < 16 else n + 7 for n, r in enumerate(q for q in rows if q['sym'] not in AT)} | AT      # (tests 2 to 7's: DT_T, by the test)
    chip = {r['name']: at[r['sym']] for r in rows}
    play = {'ZP': 1, 'STACK': 1, 'B1': 1, 'B2': 2, 'B3': 4, 'B4': 8, 'BASIC': 0x82}     # (a RAM bank; $80: test 1's item)
    out += when(menu, ['bd_menu'])
    for r in rows:
        need = [] if 'DEAD' in r['screens'] else [re.search(r': (.*) BAD', r['results'][k][1])[1] for k in r['cant']]
        if r['sym'] in AT and 'DEAD' in r['screens']:       # (the MMU's: an image with no dead test fills it by its RAM test; not run
            need = [re.search(r': (.*) BAD', r['results']['CANT'][1])[1]]      # there with the PIA bad: CAN'T TEST, as before)
        need = [chip.get(n, at[r['sym']]) for n in need] + [at[r['sym']]] * 2
        part = (1 << parts.index(r['part']) if r['part'] else 0) | 0x80 * (r['sym'] in NONE8)
        out += when(menu, [f"\tdta {at[r['sym']]},{part},{r['only']},{need[0]},{need[1]},"
                           f"{play.get(r['sym'], 0x84 if 'T1' in r['screens'] else 0)},0,0,0\t; {r['sym']} (as long as bd_tab's: one index for both)"])
    for k in ('TESTING', 'CART', 'MANY', 'FAULT', 'NOTALL', 'PASS'):      # (many: the menu's, no test has two parts' lines)
        who = set(OWN) if k == 'CART' else menu if k == 'MANY' else set(num) - menu if k == 'TESTING' else set(num)
        out += when(who, [f'bv_{k.lower()}\tdta ' + codes(t['lines'][k].replace('{}', ''))])
    for i, (s, who) in enumerate(pool.items()):
        head, cant, part = s.partition(': ') if s[:5] == "CAN'T" else (s, '', '')
        out += when(who, [f'bt_{i}\tdta ' + codes(head, not cant)] + when(menu, ['\tdta $FD,' + codes(cant + part)])
                    * bool(cant) + ['\tdta $FF'] * bool(cant))
    if marked := {k for s, who in pool.items() if any(m in s for m in MARKS) for k in who}:
        out += when(marked, ['BMARKS\t= 1\t; a text here has an in-line mark ($F8-$FB: board.asm\'s bl_j)'])
        out += when({k for s, who in pool.items() if any(m in s for m in list(MARKS)[:3]) for k in who},
                    ['BMARKX\t= 1\t; and one of line 13\'s ($F8-$FA)', 'bt_off\tdta ' + codes(OFF)])
    return '\n'.join(out) + '\n'


def machine_names(t):
    """build/machines.asm: bm_tab, 3 bytes each: the machine's column at the right edge with a size of two digits, its name's
    address: a 400/800, an XL/XE, then a board (boardid.asm) in its XL/XE map and in its 800 map. Then the names."""
    mn = list(MACHINES.values()) + [b[m] for b in t['boards'].values() for m in reversed(MACHINES.values())]
    return '\n'.join(['; made by tools/mkrows.py from src/deadtest/rows.txt: do not edit', 'bm_tab']
                     + [f'\tdta {40 - len(n) - 4},a(bm_{i})' for i, n in enumerate(mn)]
                     + [f"bm_{i}\tdta d'{n}',$FF" for i, n in enumerate(mn)]) + '\n'


def codes(s, end=True):
    """A text's dta arguments: ^ and v, < and > the font's arrows (up, down, left, right from ARB); $FF after it, or the mark it has;
    MARKS' in-line ones as their bytes."""
    if '\x00' in s:
        return ','.join(codes(p) for p in s.split('\x00'))
    for k, c in MARKS.items():
        s = s.replace(k, c)
    if s[:5] == 'BAD: ':                 # (every fault's first five: one byte, board.asm's bl_5)
        s = '\xF7' + s[5:]
    mark, s = '$FE' if s[-1:] == '\xFE' else f'$FC,{ord(s[-1])}' if s[-2:-1] == '\xFC' else '$FF', re.sub('\xFE$|\xFC.$', '', s)
    parts = [f'${ord(p):02X}' if '\xF7' <= p <= '\xFB' else f"ARB+{'^v<>'.index(p)}" if p in '^v<>' else "d'" + p.replace("'", "''") + "'"
             for p in re.split('([\\^v<>\xF7-\xFB])', s) if p]
    return ','.join(parts + [mark] * end)


def make(version, recorded):
    """build/rows.json, then build/rows.asm, build/board.asm and build/machines.asm from it. recorded: words.txt's words, in order."""
    (BUILD / 'rows.json').write_text(json.dumps(build_table(version, recorded)), encoding='utf-8')
    table.cache_clear()
    (BUILD / 'rows.asm').write_text(asm(table()), encoding='latin-1')
    (BUILD / 'board.asm').write_text(board(table()), encoding='latin-1')
    (BUILD / 'machines.asm').write_text(machine_names(table()), encoding='latin-1')
    (BUILD / 'results.asm').write_text('; made by tools/mkrows.py from src/deadtest/rows.txt: do not edit\n'
                                       + '\n'.join(results_eq(table()['rows'])) + '\n', encoding='latin-1')
