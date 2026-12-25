#!/usr/bin/env python3
"""The ROM list (src/common/roms.txt) into every table made from it. Run by
hand with the ROM dumps; its outputs are committed (no ROM image goes in
git, only these numbers and names), so the build never needs the dumps:

  python tools/mkromid.py [SYSROMS]           write them
  python tools/mkromid.py --check [SYSROMS]   check the list and the tables

  src/common/romtab.asm     test 1's and stage A's CRC32 tables: a count,
                            then entries of the CRC32 (low byte first) and a
                            name number; the names (romnames). Name numbers
                            RN_<CRC32>: the Atari OS ROMs, then BASIC, then
                            the replacements from ROM_REPL (inverse names),
                            then the XEGS's game (tab_game, its name and
                            its number: only where ROMGAME is defined)
  src/deadtest/romcrc8.asm  v0.15's no-RAM chip phase (rphase, no longer
                            built; no image assembles the table now: the
                            show bank dropped it in 0.16): the CRC-8 of
                            each Atari production chip in the order rphase
                            read, a floating bus's, and the CRC-8 table
  src/deadtest/crc32tab.asm the CRC32 table (reflected, $EDB88320) as four
                            256-byte columns, for stage A
  src/deadtest/romidsym.asm the 8 Mbit's no-RAM ROM phase's symbols (equates
                            only, for any bank): its lines' numbers, the
                            floating values, the 400/800 candidate counts,
                            the machine test's counts
  src/deadtest/romid.asm    and its tables: the two CRC-8 tables, each
                            candidate's CRC-8s per region, the machine
                            test's two lists (rm_8, rm_x); each table
                            under its own guard (RID_NEED_<label>), so a
                            read bank (tools/mkrread.py) gets only those
                            its code names
  src/deadtest/ostab.asm    the dead test's OS rows (row.asm's OSREAD): each
                            row's known chips by two signatures
  src/deadtest/romtext.txt  the ROM phase's lines (tools/mkdtext.py's format)

SYSROMS: the ROM dumps, each named '... - CRC XXXXXXXX.rom' by its bytes'
CRC32 (default //nas/share/ATARI800/_sysroms, Mike's _sysroms).
The XEGS's game has no dump of its own: it is the first 8K of the XEGS's
32K chip (XEGS32: the game, BASIC, the OS, in that order; --check says so).

The ROM phase's CRC-8s read each region in the ROM's own byte order: p1 =
CRC-8/SMBUS (polynomial $07, init 0, check $F4), p2 = polynomial $1D (init
0, check $37); crc = table[crc EOR byte]. Its turns: XL/XE XC0, XD8, XE0,
XF0 (one 16K chip, regions $C000, $D800, $E000, $F000), 400/800 OD8, OE0,
OF0 (three chips). Turn T's lines
r = 0, 1, ...: a ROM turn's candidates k (Atari first), then UNKNOWN, NOT
THERE, UNSTABLE, BAD BIT 0-7, and on OE0 and OF0 WRONG SET per Atari set and
SWAP per candidate of the other socket.

The machine test (romid/logic.asm's RMKEY) reads $F000-$F7FF (MACH), the
half of the $F000 chip every 400/800 start runs in: its (p1, p2) in rm_8,
the lower half of each 400/800 $F000 chip in the list, is a 400/800; in
rm_x, $F000-$F7FF of each XL/XE image, an XL/XE (machine_lists; --check:
no pair in both, none a blank or floating 2K's).
"""
import os
import sys
import zlib
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mkdtext   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LIST = Path(os.environ.get('ATARI_ROMLIST') or ROOT / 'src' / 'common' / 'roms.txt')
# (ATARI_ROMLIST: a shorter list, for bench work only (the ROM-loop task):
# its tables are written over the committed ones; run again without it to
# put the whole list's back, byte for byte, before any commit or deploy)
SYSROMS = Path(os.environ.get('ATARI_SHARE', '//nas/share/ATARI800')) / '_sysroms'
OUT = {
    'romtab': ROOT / 'src' / 'common' / 'romtab.asm',
    'romcrc8': ROOT / 'src' / 'deadtest' / 'romcrc8.asm',
    'crc32tab': ROOT / 'src' / 'deadtest' / 'crc32tab.asm',
    'romidsym': ROOT / 'src' / 'deadtest' / 'romidsym.asm',
    'romid': ROOT / 'src' / 'deadtest' / 'romid.asm',
    'ostab': ROOT / 'src' / 'deadtest' / 'ostab.asm',
    'romtext': ROOT / 'src' / 'deadtest' / 'romtext.txt',
}
HEAD = 'made by tools/mkromid.py from src/common/roms.txt: do not edit'

FITS = {'800': (0xD800, 0x2800), 'fp': (0xD800, 0x800),     # where it sits,
        'xl': (0xC000, 0x4000), 'basic': (0xA000, 0x2000),  # how long
        'game': (0xA000, 0x2000)}
# The XEGS's one 32K chip (C101687), by its CRC32, and its parts in the
# chip's order: (fit, offset, the part's CRC32)
XEGS32 = 0xD50260D1
XEGS32PARTS = (('game', 0x0000, 0xBDCA01FB), ('basic', 0x2000, 0x7D684184),
               ('xl', 0x4000, 0x1EAF4002))
REGIONS = {'C0': (0xC000, 0x1000), 'D8': (0xD800, 0x800),   # the ROM phase's
           'E0': (0xE000, 0x1000), 'F0': (0xF000, 0x1000)}  # (no $D000 self-test)
PROTOTYPES = ('0D477AA1', 'D425A9CF', '0E000B99')   # 1450XLD rev 3, rev 3 ver 4, rev 5
# The XL/XE images whose 8K halves test 1 names when the whole image is
# unknown: the 1200XL's two chips (MAME) and revs 1-4 (the scope doc,
# section 10a). The design keeps these tables as they were.
HALVES = ('C5C11546', '1A1D7B1B', '643BCC98', '1F9CD270', '29F133F7', '1EAF4002')

XL_TURNS = (('XC0', 'C0'), ('XD8', 'D8'), ('XE0', 'E0'), ('XF0', 'F0'))
O_TURNS = (('OD8', 'D8'), ('OE0', 'E0'), ('OF0', 'F0'))
OTHER = {'E0': 'F0', 'F0': 'E0'}            # the socket a SWAP chip belongs in
MACH = (0xF000, 0x800)                      # the machine test's 2K: $F000-$F7FF
# POKEY's parts (the specific-diagnoses plan's Task D2), the wording's one
# place: a parts value v (stage A's R_POKPARTS bits 1-4 shifted down: 1
# RANDOM stuck, 2 timer 1, 4 timer 2, 8 timers 3+4, named "timer 4") as the
# screen names it after the chip's name (pokey_text) and as it is spoken
# after "pokey" (pokey_words). P_POKEYOUT's out rule (probe.asm: RANDOM,
# timer 2 and timers 3+4 all dead, as on an XL/XE's bus that reads $FF) is
# NOT THERE (pokey_out), as is P_POKEY0 failing (stage A's bit 0). Mike may
# reword: the screen's text here and stage A's pieces (stagea.asm's s_pk*:
# deadtest.py's static_pokparts holds them to this), the words here.
POK_TIMERS = ((2, '1', 'd1'), (4, '2', 'd2'), (8, '4', 'd4'))   # (bit, digit, word)
POK_NONE = 'BAD: NOT THERE'


def pokey_out(v):
    """Parts value v is POKEY out by P_POKEYOUT's rule: RANDOM, timer 2 and
    timers 3+4 all dead."""
    return v & 13 == 13


def pokey_text(v):
    """Parts value v (1-15, not out) on screen after POKEY's name: 'BAD: '
    and the parts, RANDOM then the timers, ', ' between: one timer is
    'TIMER 4', two or three 'TIMERS 1, 4' (40 columns: 'TIMER 1, TIMER 2,
    TIMER 4' would take 41)."""
    names = ['RANDOM'] if v & 1 else []
    ts = [d for b, d, _ in POK_TIMERS if v & b]
    if ts:
        names.append(('TIMER ' if len(ts) == 1 else 'TIMERS ') + ', '.join(ts))
    return 'BAD: ' + ', '.join(names)


def pokey_words(v):
    """Parts value v (1-15, not out) spoken after "pokey", before "bad":
    random; timer and its number (the timers' numbers after one timer, as on
    screen); "and" before the last: random and timer one, timer one and four,
    random timer one and two."""
    ts = [w for b, _, w in POK_TIMERS if v & b]
    if not ts:
        return ['random']
    tw = ['timer'] + ts[:-1] + (['and'] if len(ts) > 1 else []) + ts[-1:]
    return ['random'] + (['and'] if len(ts) == 1 else []) + tw if v & 1 else tw


class Rom(NamedTuple):
    crc32: int          # of the ROM file's bytes (an fp chip with no file: of its 2K)
    kind: str           # 'atari' (a pass) or 'repl' (named, NOT ATARI)
    fit: str            # '800', 'fp', 'xl', 'basic' (FITS)
    screen: str         # the ROM phase's name
    tabname: str        # test 1's (after "REV " for Atari)
    data: bytes


class Chip(NamedTuple):
    crc32: int          # of the chip's bytes
    rom: Rom            # the first ROM in the list it comes from: its name
    data: bytes


def line(label: str, name: str, status: str = '') -> str:
    """'OS $C000   REV 2           PASS': label, 3 spaces, name padded to 16, status."""
    return f'{label}   {name:<16}{status}'.rstrip()


def chipline(chip: str, result: str) -> str:
    """'ANTIC      OK': chip padded to 11, then OK, BAD or --."""
    return f'{chip:<11}{result}'


def swapline(label: str, other: str, name: str) -> str:
    """'OS $E000   SWAP: $F000 CHIP REV B NTSC': the chip of socket other (a
    region, 'F0'); without CHIP where a long name wouldn't fit 40 columns."""
    s = f'{label}   SWAP: ${other}00 CHIP {name}'
    return s if len(s) <= 40 else f'{label}   SWAP: ${other}00 {name}'


def label(region: str) -> str:
    return f'OS ${region}00'


def crc8table(poly):
    t = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c << 1 ^ poly if c & 0x80 else c << 1) & 0xFF
        t.append(c)
    return t


T1, T2 = crc8table(0x07), crc8table(0x1D)


def crc8(data, t=T1):
    c = 0
    for b in data:
        c = t[c ^ b]
    return c


def pair(data):
    """(p1, p2) of the bytes."""
    return crc8(data, T1), crc8(data, T2)


def ossum(data):
    """The OS rows' second signature, in row.asm's order (OSSUM): byte y of every
    page, then y + 1; an even page's added, the carry into the next add, an odd
    page's EORed. (It needs only A, 3 bytes of code a page. Added alone, two of
    Atari's $F000 chips come out the same.)"""
    a = c = 0
    for y in range(256):
        for p, b in enumerate(data[y::256]):
            if p & 1:
                a ^= b
            else:
                c, a = divmod(a + b + c, 256)
    return (a + c) & 255


def os_rows(roms):
    """{an OS row: (its first page, [(name, the bytes the row reads)])}, k = 0 first
    as in romtext.txt. An XL/XE's one chip is read whole, $D000-$D7FF left out: that
    is the self-test, each different one once, the last a blank one (two replacements
    have none), which reads as nothing there."""
    st = dict.fromkeys(c.data[0x1000:0x1800] for c in xl_candidates(roms))
    st.pop(blank := b'\xFF' * 0x800, None)
    return {**{'O' + r: (REGIONS[r][0], [(c.rom.screen, c.data) for c in socket(roms, r)]) for r in OTHER | {'D8': 0}},
            'XOS': (0xC000, [(c.rom.screen, c.data[:0x1000] + c.data[0x1800:]) for c in xl_candidates(roms)]),
            'SELF': (0x5000, [('', d) for d in [*st, blank]])}


def ostab_asm(roms):
    rows = os_rows(roms)
    L = [f'; {HEAD}',
         "; The OS rows' known chips (row.asm's OSREAD): os_<row>_1 their CRC-8s",
         '; (polynomial $07), os_<row>_2 their sums (ossum), k = 0 first; OSN_<row> how',
         "; many; OSFL_<row> the CRC-8 of a bus that holds the address's high byte;",
         "; OSATARI Atari's own sets, the first of OE0's and OF0's.",
         f"OSATARI\t= {sum(c.rom.kind == 'atari' for c in socket(roms, 'E0'))}"]
    for t, (lo, cs) in rows.items():
        fl = bytes((lo + i + 0x800 * (i > 0xFFF)) >> 8 for i in range(len(cs[0][1])))
        L += [f'OSN_{t}\t= {len(cs)}', f'OSFL_{t}\t= ${crc8(fl):02X}']
        for n, sig in ((1, crc8), (2, ossum)):
            L += [f'os_{t}_{n}'] + dtarows([sig(d) for _, d in cs])
    L += ['os_t1\t\t\t; the CRC-8 table'] + dtarows(T1)
    return '\n'.join(L) + '\n'


def floating(region):
    """A region with no chip: each byte reads its address's high byte."""
    lo, n = REGIONS[region]
    return bytes((lo + i) >> 8 for i in range(n))


def entries():
    """roms.txt: (crc32, kind, fit, screen, tabname) per line, in name-number
    order: the list's order within Atari OS, BASIC, the 400/800 replacements,
    the XL/XE replacements (a build with NOXLREPL leaves them out), the
    XEGS's game (last: only a build with ROMGAME has it)."""
    out = []
    for n, ln in enumerate(LIST.read_text(encoding='utf-8').splitlines(), 1):
        if not ln.strip() or ln.lstrip().startswith('#'):
            continue
        try:
            crc, kind, fit, rest = ln.split(None, 3)
            screen, tab = (s.strip() for s in rest.split('|'))
            c = int(crc, 16)
        except ValueError:
            sys.exit(f'roms.txt line {n}: not "CRC32 KIND FIT SCREEN-NAME | ROMTAB-NAME"')
        bad = (len(crc) != 8 and 'CRC32: 8 hex digits'
               or kind not in ('atari', 'repl') and 'KIND: atari or repl'
               or fit not in FITS and f'FIT: one of {", ".join(FITS)}'
               or crc.upper() in PROTOTYPES and 'a prototype: never in the list'
               or len(screen) > 15 and 'SCREEN-NAME: up to 15 characters'
               or (kind, fit) == ('repl', 'game') and 'a game: KIND atari'
               or len(tab) > (14 if kind == 'atari' and fit != 'game' else 18)
               and 'ROMTAB-NAME: test 1 has 18 columns, "REV " and up to 14 for Atari'
               or any(not 0x20 <= ord(ch) < 0x60 or ch == "'" for ch in screen + tab)
               and "names: the font's 64 characters (no ')")
        if bad:
            sys.exit(f'roms.txt line {n}: {bad}')
        if any(e[0] == c for e in out):
            sys.exit(f'roms.txt line {n}: {crc} twice')
        out.append((c, kind, fit, screen, tab))
    group = lambda e: (4 if e[2] == 'game' else 2 + (e[2] == 'xl') if e[1] == 'repl'
                       else 1 if e[2] == 'basic' else 0)
    return sorted(out, key=group)


def sysrom(sysroms, crc):
    """The dump whose name ends with this CRC32, or None."""
    return next(iter(sorted(Path(sysroms).glob(f'* - CRC {crc:08X}.rom'))), None)


def resolve(sysroms):
    """(the Roms, the problems): each line's bytes are the dump with its CRC32
    (whose bytes must give that CRC32 and fit its FIT); an fp line with no
    dump of its own is the $D800 chip of a 400/800 image in the list, a
    game line with none the game's 8K of the XEGS's 32K chip (XEGS32)."""
    es, roms, problems = entries(), [], []
    data = {}
    for crc, kind, fit, screen, tab in es:
        f = sysrom(sysroms, crc)
        if f:
            d = data[crc] = f.read_bytes()
            if zlib.crc32(d) != crc or len(d) != FITS[fit][1]:
                problems.append(f'{f.name}: CRC32 ${zlib.crc32(d):08X}, {len(d)} bytes')
    for crc, kind, fit, screen, tab in es:
        d = data.get(crc)
        if d is None and fit == 'fp':
            d = next((data[c][:0x800] for c, _, f, *_ in es
                      if f == '800' and c in data and zlib.crc32(data[c][:0x800]) == crc), None)
        if d is None and fit == 'game':
            f, (_, at, _) = sysrom(sysroms, XEGS32), XEGS32PARTS[0]
            d = f.read_bytes()[at:at + 0x2000] if f else None
            if d is not None and zlib.crc32(d) != crc:
                d = None
        if d is None:
            problems.append(f'{crc:08X} ({screen}): not in {sysroms}')
            continue
        roms.append(Rom(crc, kind, fit, screen, tab, d))
    return roms, problems


def load(sysroms: Path = SYSROMS) -> list[Rom]:
    """The list with each ROM's bytes, one Rom per line in name-number order:
    the ROM files, and the Atari FP chip (no file of its own: the $D800 chip
    of each Atari 400/800 set)."""
    roms, problems = resolve(sysroms)
    if problems:
        sys.exit('mkromid: ' + '; '.join(problems))
    return roms


def region(rom, r):
    """A Rom's bytes in region r (REGIONS) of the address space."""
    base, size = FITS[rom.fit]
    lo, n = REGIONS[r]
    assert base <= lo and lo + n <= base + size, (rom.screen, r)
    return rom.data[lo - base:lo - base + n]


def xl_candidates(roms):
    """The XL/XE turns' candidates k = 0, 1, ...: the 16K images, Atari first."""
    return [Chip(r.crc32, r, r.data) for r in roms if r.fit == 'xl']


def socket(roms, r):
    """The 400/800 socket r's candidates k = 0, 1, ... (D8, E0, F0): each chip
    once, named by the first line it comes from, Atari first."""
    fits = ('fp', '800') if r == 'D8' else ('800',)
    out = []
    for rom in roms:
        if rom.fit in fits:
            d = region(rom, r)
            c = zlib.crc32(d)
            if all(ch.crc32 != c for ch in out):
                out.append(Chip(c, rom, d))
    return out


def machine_lists(roms):
    """The machine test's two lists, {'8': ..., 'x': ...}: $F000-$F7FF (MACH)
    of each 400/800 $F000 chip (socket F0's candidates: the chip's lower
    half) and of each XL/XE image, as [((p1, p2), the first Rom with that
    pair)], each pair once, in the list's order."""
    lo, n = MACH
    at = lo - REGIONS['F0'][0]
    out = {}
    for m, chips in (('8', [(c.rom, c.data) for c in socket(roms, 'F0')]),
                     ('x', [(c.rom, region(c.rom, 'F0')) for c in xl_candidates(roms)])):
        seen = {}
        for rom, d in chips:
            seen.setdefault(pair(d[at:at + n]), rom)
        out[m] = list(seen.items())
    return out


def rom_turn(r, cands, other=None):
    """A ROM turn's lines and their numbers ({'UNK': ..., 'N': ...})."""
    lab = label(r)
    kinds = [c.rom.kind for c in cands]
    assert kinds == sorted(kinds), 'Atari candidates first'
    lines = [line(lab, c.rom.screen, 'PASS' if c.rom.kind == 'atari' else 'NOT ATARI')
             for c in cands]
    syms = {}
    for sym, texts in (('UNK', ['UNKNOWN']), ('NONE', ['NOT THERE']), ('UNST', ['UNSTABLE']),
                       ('BIT0', [f'BAD BIT {n}' for n in range(8)])):
        syms[sym] = len(lines)
        lines += [line(lab, t) for t in texts]
    if other:
        o, ocands = other
        syms['WSET0'] = len(lines)
        lines += [line(lab, c.rom.screen, 'WRONG SET') for c in cands if c.rom.kind == 'atari']
        syms['SWAP0'] = len(lines)
        lines += [swapline(lab, o, c.rom.screen) for c in ocands]
    syms['N'] = len(lines)
    return lines, syms


def turns(roms):
    """[(T, lines, {symbol suffix: line number})] for every turn."""
    xl = xl_candidates(roms)
    assert len(xl) <= 32, 'k is 5 bits in Y (bad<<7 | turn<<5 | k)'
    socks = {r: socket(roms, r) for r in ('D8', 'E0', 'F0')}
    atari = {r: [c.rom.screen for c in socks[r] if c.rom.kind == 'atari'] for r in ('E0', 'F0')}
    assert atari['E0'] == atari['F0'], 'WRONG SET lines: E0 and F0 list the Atari sets alike'
    out = [(t, *rom_turn(r, xl)) for t, r in XL_TURNS]
    for t, r in O_TURNS:
        other = (OTHER[r], socks[OTHER[r]]) if r in OTHER else None
        out.append((t, *rom_turn(r, socks[r], other)))
    return out


def dtarows(vals, width=16):
    return ['\tdta ' + ','.join(f'${v:02X}' for v in vals[i:i + width])
            for i in range(0, len(vals), width)]


def xlrepl(rom):
    """An XL/XE replacement: left out of romtab by NOXLREPL."""
    return rom.kind == 'repl' and rom.fit == 'xl'


def part(rom):
    """romtab's part a ROM's name is in: 0 every build's, 1 the XL/XE
    replacements (not with NOXLREPL), 2 the XEGS's game (only with ROMGAME)."""
    return 2 if rom.fit == 'game' else 1 if xlrepl(rom) else 0


PARTIF = {1: '\t.ifndef NOXLREPL', 2: '\t.ifdef ROMGAME'}


def romtab_asm(roms):
    repl = next(i for i, r in enumerate(roms) if r.kind == 'repl')
    L = [f'; {HEAD}',
         '; romtab: the known ROMs, by CRC32, and their names: test 1',
         "; (src/system/t_rom.asm) and the dead test's stage A",
         '; (src/deadtest/stagea.asm) both include it. Each table: a count, then',
         '; entries of the CRC32 (low byte first) and a name number (romnames).',
         '; Name numbers: the Atari OS ROMs, then BASIC, then the replacements',
         '; (from ROM_REPL: never a pass; their names inverse). RN_<CRC32>: the',
         "; name number of the list's line with that CRC32. NOXLREPL (a build",
         "; with no room for them: the 8K ROM tape and the boot disk's ROM",
         '; piece) leaves out the XL/XE replacements: such a chip reads as',
         "; unknown there, as any other. ROMGAME (test 1 where it reads the XEGS's",
         "; game, t_rom.asm): the game's table (tab_game) and its name, the last",
         '; name number (so never with NOXLREPL: the numbers before it are the',
         "; XL/XE replacements')."]
    for i, r in enumerate(roms):
        L.append(f'RN_{r.crc32:08X}\t= {i}\t; {r.screen}')
    L.append(f'ROM_REPL\t= {repl}\t; the first replacement')

    def table(name, ents, note=''):
        opt = [e for e in ents if xlrepl(e[1])]
        if opt:
            L.extend(['\t.ifdef NOXLREPL', f'{name}\t.byte {len(ents) - len(opt)}{note}',
                      '\t.else', f'{name}\t.byte {len(ents)}', '\t.endif'])
        else:
            L.append(f'{name}\t.byte {len(ents)}{note}')
        for c, rom in ents:
            if opt and (c, rom) == opt[0]:
                L.append('\t.ifndef NOXLREPL')
            L.extend([f'\t.dword ${c:08X}', f'\t.byte RN_{rom.crc32:08X}'])
        if opt:
            assert ents[-len(opt):] == opt, 'the XL/XE replacements last'
            L.append('\t.endif')

    L.append('; 400/800: each chip on its own ($D800-$DFFF, $E000-$EFFF, $F000-$FFFF)')
    for r in ('D8', 'E0', 'F0'):
        table(f'tab_{r.lower()}', [(c.crc32, c.rom) for c in socket(roms, r)])
    L.append('; XL/XE: the 16K image')
    table('tab_xl', [(r.crc32, r) for r in roms if r.fit == 'xl'])
    halves = [r for r in roms if f'{r.crc32:08X}' in HALVES]
    L.append("; The halves: the 1200XL's two chips (MAME), and revs 1-4 split from")
    L.append('; the images above (section 10a).')
    table('tab_c0h', [(zlib.crc32(r.data[:0x2000]), r) for r in halves])
    table('tab_e0h', [(zlib.crc32(r.data[0x2000:]), r) for r in halves])
    table('tab_bas', [(r.crc32, r) for r in roms if r.fit == 'basic'],
          "\t\t; BASIC (the XL/XE's built-in ROM is B or C)")
    games = [(r.crc32, r) for r in roms if r.fit == 'game']
    if games:
        L += ['\t.ifdef ROMGAME', '\t.ifdef NOXLREPL',
              '\t.error "ROMGAME: not with NOXLREPL (the name numbers)"', '\t.endif']
        table('tab_game', games, "\t\t; the XEGS's built-in game ($A000, PORTB bit 6 = 0)")
        L.append('\t.endif')

    labels, strings = [], {}        # (strings: the first line with that name)
    for r in roms:
        key = (r.tabname, r.kind)
        if key not in strings:
            strings[key] = (f'nm_{r.crc32:08X}', part(r))
        labels.append(strings[key][0])
    parts = [part(r) for r in roms]
    assert parts == sorted(parts), 'the XL/XE replacements, then the game, last'
    L.append('')
    for pt in (0, 1, 2):
        lbls = [lab for lab, q in zip(labels, parts) if q == pt]
        if pt and lbls:
            L.append(PARTIF[pt])
        for i in range(0, len(lbls), 6):
            L.append(('romnames .word ' if i == 0 and not pt else '\t.word ')
                     + ', '.join(lbls[i:i + 6]))
        if pt and lbls:
            L.append('\t.endif')
    for pt in (0, 1, 2):
        names = [(t, k, lab) for (t, k), (lab, q) in strings.items() if q == pt]
        if pt and names:
            L.append(PARTIF[pt])
        L += [f"{lab}\tdta d'{t}'{'*' if k == 'repl' else ''},$FF" for t, k, lab in names]
        if pt and names:
            L.append('\t.endif')
    return '\n'.join(L) + '\n'


C8PAGES = {                     # v0.15's rphase: pages, in the order it reads them
    'D8': list(range(0xD8, 0xE0)),
    'E0': list(range(0xE0, 0xF0)),
    'F0': list(range(0xF0, 0x100)),
    'XL': list(range(0xC0, 0xD0)) + list(range(0xD8, 0x100)),
    'C0': [0xC0],               # an XL/XE has ROM here; a 400/800 nothing
}


def crc8_v015(read, pages):
    """rphase's CRC-8: one X loop of 256, the chip's pages inside it (byte X
    of every page, then X+1)."""
    c = 0
    for x in range(256):
        for p in pages:
            c = T1[c ^ read(p * 256 + x)]
    return c


def romcrc8_asm(roms):
    found = {k: [] for k in ('D8', 'E0', 'F0', 'XL')}
    for r in ('D8', 'E0', 'F0'):
        lo = REGIONS[r][0]
        for c in socket(roms, r):
            if c.rom.kind == 'atari':
                found[r].append((crc8_v015(lambda a, d=c.data: d[a - lo], C8PAGES[r]), c.crc32, c.rom))
    for rom in roms:
        if rom.fit == 'xl' and rom.kind == 'atari':
            found['XL'].append((crc8_v015(lambda a, d=rom.data: d[a - 0xC000], C8PAGES['XL']),
                                rom.crc32, rom))
    L = [f'; {HEAD}',
         "; v0.15's no-RAM chip phase (rphase, no longer built: the ROM phase took",
         '; its place). No image assembles this table now (0.16 took it out of',
         '; the show bank, for room); kept for the record:',
         '; the CRC-8 (polynomial $07, init 0, crc = table[crc EOR byte]) of each',
         '; Atari production OS chip in the order rphase reads with no RAM: one X loop',
         "; of 256, the chip's pages inside it (byte X of every page, then X+1);",
         '; the XL/XE image without $D000-$D7FF (the self-test ROM). A count then',
         '; the CRC-8s; and of a floating bus (every byte its own page number:',
         '; the chip not there).']
    for k, lst in found.items():
        uniq = {}
        for c8, c32, rom in lst:
            uniq.setdefault(c8, (c32, rom))
        L.append(f'c8_{k.lower()}\tdta {len(uniq)}')
        for c8, (c32, rom) in uniq.items():
            L.append(f'\tdta ${c8:02X}\t\t; CRC32 ${c32:08X}: {rom.screen}')
    for k, pages in C8PAGES.items():
        L.append(f'C8FL_{k}\t= ${crc8_v015(lambda a: a >> 8, pages):02X}\t; a floating bus')
    L.append('crc8t\t\t\t; the CRC-8 table')
    L += dtarows(T1)
    return '\n'.join(L) + '\n'


def crc32tab_asm():
    t32 = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = c >> 1 ^ 0xEDB88320 if c & 1 else c >> 1
        t32.append(c)
    L = ['; made by tools/mkromid.py: do not edit',
         '; The CRC32 table (reflected, polynomial $EDB88320), one column per byte',
         '; of each entry: crc = (crc >> 8) EOR table[(crc EOR byte) AND $FF].']
    for b in range(4):
        L.append(f'crc32t{b}')
        L += dtarows([v >> 8 * b & 0xFF for v in t32])
    return '\n'.join(L) + '\n'


def romidsym_asm(roms):
    socks = {r: socket(roms, r) for r in ('D8', 'E0', 'F0')}
    L = [f'; {HEAD}',
         "; The 8 Mbit's no-RAM ROM phase's symbols, equates only (no bytes: any",
         '; bank may include it); its tables are in romid.asm.',
         '',
         "; Turn T's lines (romtext.txt R<T> L<r>, tools/mkdtext.py's DT_R<T>_L<r>):",
         "; a ROM turn's candidates k = 0, 1, ... (Atari first: PASS, else NOT",
         '; ATARI), then RT_<T>_UNK UNKNOWN, _NONE NOT THERE, _UNST UNSTABLE,',
         '; _BIT0 + n BAD BIT n; on OE0 and OF0 _WSET0 + k WRONG SET (Atari set',
         "; k), _SWAP0 + k SWAP (the other socket's candidate k).",
         '; RT_<T>_N: the count.']
    for t, lines, syms in turns(roms):
        L += [f'RT_{t}_{s}\t= {v}' for s, v in syms.items()]
    L += ['', '; p1 of each region with no chip there (a floating bus: each byte its',
          "; address's high byte): NOT THERE"]
    L += [f'RFL_{r}\t= ${crc8(floating(r)):02X}' for r in REGIONS]
    L += ['', "; the 400/800 sockets' candidate counts (romid.asm's r8_<socket>_<p>)"]
    L += [f'R8_{r}_N\t= {len(cs)}' for r, cs in socks.items()]
    L += ['', "; the machine test's candidate counts (romid.asm's rm_<machine>_<p>)"]
    L += [f'RM_{m.upper()}_N\t= {len(ps)}' for m, ps in machine_lists(roms).items()]
    return '\n'.join(L) + '\n'


def guarded(label, rows):
    """A table of romid.asm: its label and rows, assembled only where
    RID_NEED_<LABEL> is defined."""
    return [f'\t.ifdef RID_NEED_{label.upper()}', label] + rows + ['\t.endif']


def romid_asm(roms):
    xl = xl_candidates(roms)
    socks = {r: socket(roms, r) for r in ('D8', 'E0', 'F0')}
    atari = {r: [c.rom.screen for c in socks[r] if c.rom.kind == 'atari'] for r in ('E0', 'F0')}
    assert atari['E0'] == atari['F0'], 'WRONG SET lines: E0 and F0 list the Atari sets alike'
    L = [f'; {HEAD}',
         "; The 8 Mbit's no-RAM ROM phase's tables (its symbols: romidsym.asm):",
         '; p1 = CRC-8 polynomial $07, p2 = $1D (init 0, crc = table[crc EOR',
         "; byte]), each region in the ROM's own byte order. Each table is",
         '; assembled only where RID_NEED_<its label> is defined before this file',
         "; is included (romid/logic.asm's RIDNEED): a read bank (tools/mkrread.py)",
         '; gets the tables its code names, and no others.',
         '',
         '; the CRC-8 tables: p1 (rid_t1), p2 (rid_t2)']
    L += guarded('rid_t1', dtarows(T1))
    L += guarded('rid_t2', dtarows(T2))
    L += ['', '; XL/XE: rx_<region>_<p>: entry y = candidate (y AND $1F)\'s CRC-8 (Y =',
          '; bad<<7 | turn<<5 | k; $00 past the last). The candidates k:']
    for k, c in enumerate(xl):
        L.append(f';  {k:2d} {c.rom.screen:<16}${c.crc32:08X}  $C000 p1 ${crc8(region(c.rom, "C0")):02X}'
                 f' p2 ${crc8(region(c.rom, "C0"), T2):02X}')
    for r in REGIONS:
        for p, t in ((1, T1), (2, T2)):
            vals = [crc8(region(c.rom, r), t) for c in xl]
            L += guarded(f'rx_{r}_{p}', dtarows([vals[y & 0x1F] if (y & 0x1F) < len(vals) else 0
                                                 for y in range(256)]))
    L += ['', "; 400/800: r8_<socket>_<p>: each candidate's CRC-8 of its chip, k = 0 first",
          '; (R8_<socket>_N of them: romidsym.asm)']
    for r, cs in socks.items():
        for p, t in ((1, T1), (2, T2)):
            L += guarded(f'r8_{r}_{p}', [f'\tdta ${crc8(c.data, t):02X}\t; {k} {c.rom.screen}'
                                         f' ${c.crc32:08X}' for k, c in enumerate(cs)])
    lo, n = MACH
    L += ['', f'; the machine test (romid/logic.asm\'s RMKEY): rm_<machine>_<p>: the CRC-8s of',
          f'; ${lo:04X}-${lo + n - 1:04X} of each 400/800 $F000 chip (rm_8: its lower half) and of',
          '; each XL/XE image (rm_x), each pair once (RM_<machine>_N of them:',
          '; romidsym.asm)']
    for m, ps in machine_lists(roms).items():
        for p in (1, 2):
            L += guarded(f'rm_{m}_{p}', [f'\tdta ${pr[p - 1]:02X}\t; {k} {rom.screen}'
                                         for k, (pr, rom) in enumerate(ps)])
    return '\n'.join(L) + '\n'


def romtext(roms):
    L = [f'# {HEAD}',
         "# The 8 Mbit's no-RAM ROM phase: one line at a time in row 9. NAME R<T>",
         "# (the turn), VARIANT L<r> (the line): src/deadtest/romidsym.asm numbers",
         '# them (RT_<T>_*).']
    for t, lines, syms in turns(roms):
        L += [f'R{t} L{r:02d} {s}' for r, s in enumerate(lines)]
    text = '\n'.join(L) + '\n'
    mkdtext.lines(text)         # (40 columns, the font's 64 characters: or it stops)
    return text


def generate(roms):
    """{path: text} of every file made from the list."""
    return {OUT['romtab']: romtab_asm(roms), OUT['romcrc8']: romcrc8_asm(roms),
            OUT['crc32tab']: crc32tab_asm(), OUT['romidsym']: romidsym_asm(roms),
            OUT['romid']: romid_asm(roms),
            OUT['ostab']: ostab_asm(roms),
            OUT['romtext']: romtext(roms)}


def check(sysroms):
    """The list's rules and the tables up to date; False on any FAIL."""
    fails = 0

    def say(msg, ok):
        nonlocal fails
        print(f'{msg}: {"PASS" if ok else "FAIL"}')
        fails += not ok

    es = entries()
    roms, problems = resolve(sysroms)
    files = [e for e in es if sysrom(sysroms, e[0])]
    for p in problems:
        print(f'  {p}')
    x32 = sysrom(sysroms, XEGS32)
    xd = x32.read_bytes() if x32 else b''
    say(f"the XEGS's 32K chip {XEGS32:08X}: "
        + ', '.join(f'{fit} {c:08X} at ${at:04X}' for fit, at, c in XEGS32PARTS)
        + ', each in the list',
        len(xd) == 0x8000 and zlib.crc32(xd) == XEGS32
        and all(zlib.crc32(xd[at:at + FITS[fit][1]]) == c
                and any(e[0] == c and e[2] == fit for e in es) for fit, at, c in XEGS32PARTS))
    say(f'list: {len(files)} ROMs ({sum(e[1] == "atari" for e in files)} Atari OS and BASIC, '
        f'{sum(e[1] == "repl" for e in files)} replacements), each CRC32 in _sysroms', not problems)
    if problems:
        return False
    fp = [r for r in roms if r.kind == 'atari' and r.fit == 'fp']
    sets = [r for r in roms if r.kind == 'atari' and r.fit == '800']
    say(f'the Atari FP chip {" ".join(f"{r.crc32:08X}" for r in fp)}: the $D800 chip of all'
        f' {len(sets)} Atari 400/800 sets',
        len(fp) == 1 and all(zlib.crc32(region(s, 'D8')) == fp[0].crc32 for s in sets))
    say('CRC-8: $07 check $F4, $1D check $37',
        crc8(b'123456789', T1) == 0xF4 and crc8(b'123456789', T2) == 0x37)
    xl = [pair(region(c.rom, 'C0')) for c in xl_candidates(roms)]
    say(f'XL/XE: (p1, p2) of $C000 of {len(xl)} candidates all differ', len(set(xl)) == len(xl))
    socks = {r: socket(roms, r) for r in ('D8', 'E0', 'F0')}
    atari = {r: [c.rom.screen for c in socks[r] if c.rom.kind == 'atari'] for r in ('E0', 'F0')}
    assert atari['E0'] == atari['F0'], 'WRONG SET lines: E0 and F0 list the Atari sets alike'
    o8 = [pair(c.data) for cs in socks.values() for c in cs]
    say("400/800: (p1, p2) of every chip differs across all three sockets' lists",
        len(set(o8)) == len(o8))
    ok = True                   # p1 alone says NOT THERE: no candidate may share it
    for r, (lo, n) in REGIONS.items():
        cands = [region(c.rom, r) for c in xl_candidates(roms)]
        cands += [c.data for cs in socks.values() for c in cs if len(c.data) == n]
        p1s, pairs = {crc8(d) for d in cands}, {pair(d) for d in cands}
        fl = floating(r)
        ok &= crc8(fl) not in p1s and pair(fl) not in pairs
        ok &= all(pair(bytes([v]) * n) not in pairs for v in (0x00, 0xFF))
    say('floating and blank ($00, $FF) regions match no candidate', ok)
    pairs = [('EF' if t in ('OE0', 'OF0') else t, crc8(d), ossum(d)) for t, (_, cs) in os_rows(roms).items() for _, d in cs]
    say("the OS rows: every chip's CRC-8 and sum differ from its row's others', OE0's and OF0's together",
        len(set(pairs)) == len(pairs))
    say("Atari's own sets: OE0's sums differ, and OF0's (WRONG SET asks them alone)",
        all(len({ossum(c.data) for c in socks[r][:len(atari[r])]}) == len(atari[r]) for r in atari))
    ml = machine_lists(roms)
    m8, mx = ({pr for pr, _ in ml[m]} for m in ('8', 'x'))
    lo, n = MACH
    none = {pair(bytes((lo + i) >> 8 for i in range(n))), pair(bytes(n)), pair(b'\xFF' * n)}
    say(f'the machine test: ${lo:04X}-${lo + n - 1:04X} of {len(m8)} 400/800 and {len(mx)} XL/XE'
        ' chips: no (p1, p2) in both lists, none a floating or blank 2K\'s',
        m8 and mx and not m8 & mx and not none & (m8 | mx))
    gen = generate(roms)
    say(f'no prototype CRC32 ({", ".join(PROTOTYPES)}) in the generated files',
        not any(p in text.upper() for text in gen.values() for p in PROTOTYPES))
    stale = [p.name for p, text in gen.items()
             if not p.exists() or p.read_text(encoding='latin-1') != text]
    say('generated files up to date' + (f' ({", ".join(stale)} differ)' if stale else ''),
        not stale)
    return not fails


def main():
    args = [a for a in sys.argv[1:] if a != '--check']
    sysroms = Path(args[0]) if args else SYSROMS
    if '--check' in sys.argv:
        sys.exit(0 if check(sysroms) else 1)
    roms = load(sysroms)
    for path, text in generate(roms).items():
        with open(path, 'w', encoding='latin-1', newline='\n') as f:
            f.write(text)
        print(f'{path.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
