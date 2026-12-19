#!/usr/bin/env python3
"""The ROM phase's read banks (the 8 Mbit, no RAM anywhere:
src/deadtest/romid/common.asm): each ROM turn's steps as units, packed
several to a cartridge bank, one MADS source per bank. build.py lists the
steps (RIDREAD), numbers the banks and units (build/ridbanks.asm: RIDB_<unit>
the bank a unit is in, RIDU_<unit> its number there) and assembles each
source.

A turn's steps, in order:
  Go(macro)    a turn's first steps (logic.asm's R8GO, RXGO: the region's own
               checks, no reads of a chain before them), in the go bank: one
               bank, GO, for every turn's (the bank-budget study's BB2). The
               go bank is entered with A = the turn's number (T_<turn>,
               build/ridbanks.asm) and its dispatch picks the turn's steps
               (gosource below); the macro's last argument is added here, the
               turn's first unit, <turn>_1. Only as a turn's first step.
  U1(lo, hi)   the CRC-8 with polynomial $07 (p1) of the ROM at lo..hi-1,
  U2(lo, hi)   or with $1D (p2), whole pages, in the ROM's own order: a loop
               per page (logic.asm's RMCRC: eor page,x, eight shifts with the
               polynomial in at each bit out, inx, bne; 46 bytes a page, about
               53 cycles a byte). A runs the CRC from $00, X the byte index,
               Y the turn's to keep (never touched), S bank 1's mask (never
               touched): the four registers there are, so no table lookup (it
               takes an index register more: X, while X counts the page). The
               bits give the tables' CRC for every byte (crc = table[crc EOR
               byte] is eight such shifts: rid_t1 and rid_t2 are the bit-wise
               CRC of their index, mkromid.py's T1, T2: --check proves it), so
               the candidates' CRC-8s (romid.asm) stay as they are. Until the
               ROM-loop task each ROM byte had its own EOR $hhll / TAX / LDA
               table,X (7 bytes), 1,090 bytes of ROM to a bank: 59 banks.
  End(macro, room)
               an end step: macro ('MACRO args') of src/deadtest/romid/
               logic.asm, run after its unit's reads (or alone: the machine
               test's last). Its last argument is added here: the next unit
               of the turn (<turn>_<i+1>), 0 after the turn's last. It ends in
               a display bank or in a unit by XBANK with A = that unit's
               number and X its bank (RIDU_<unit>, RIDB_<unit>). room: the
               bytes its code and the tables it names take (an upper bound),
               for the packing; the bank's own .error stops an overflow.
A unit is a run of reads of one polynomial and the end step after it (an
end step comes between two polynomials: A holds the CRC; a change of
polynomial with no end step between stops the build), or an end step alone.

The units are packed in order, as many to a bank as fit (CODEMAX), the go
bank first. Each bank is entered only at $A003 (by XBANK, from another bank
or itself) with A = the unit's number there: a compare for each unit but the
first (no table to jump through: an indirect jump needs RAM), unit 0 straight
after them. The first turn's first unit is unit 0 of the first read bank:
common.asm's RIDGO enters the machine test there with A = 0 (build.py's
RIDREAD lists MCH first). A bank includes src/deadtest/romid.asm, whose every
table is under its own guard: the bank defines RID_NEED_<table> (logic.asm's
RIDNEED) for each table its code names, so it holds only those. A bank must
fit a dead bank, $A000-$BEFF (mkcar.py's CODEMAX, the range the self-check's
CRC32 covers): the source stops the assembly (.error) if it doesn't.

  python tools/mkrread.py --check    the splitting and packing rules, on
                                     made-up turns; the bits against the tables
"""
import sys
from pathlib import Path
from typing import NamedTuple, Union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkcar import CODEMAX   # noqa: E402  (a dead bank's code: $A000-$BEFF)

HEAD = 7            # a bank's header: jmp *, jmp rr_go, rts
PAGE = 46           # RMCRC's code a ROM page: eor 3, eight shifts 40, inx 1, bne 2
UHEAD = 3           # a unit with reads: lda #0, tax (the CRC and the index from 0)
DISP = 7            # the dispatch, each unit of a bank but its first: cmp, bne, jmp


class U1(NamedTuple):
    lo: int
    hi: int


class U2(NamedTuple):
    lo: int
    hi: int


class Go(NamedTuple):
    macro: str                  # 'MACRO args' (logic.asm); the turn's first unit is added


class End(NamedTuple):
    macro: str                  # 'MACRO args' (logic.asm); the next unit is added
    room: Union[int, None] = None   # bytes: its code and the tables it names


Step = Union[U1, U2, End, Go]
GOBANK = 'GO'                   # the go bank's name (RIDB_GO): every turn's Go step
POLY = {U1: 0x07, U2: 0x1D}


def split(turn: str, steps: list[Step]) -> list[tuple[list, End]]:
    """Turn's steps as units: [(reads, end)], reads [(U1 or U2, lo, hi)] of
    one polynomial (none: an end step alone), end the end step. A Go step
    (the turn's first only) is not one of them: its code is in the go bank."""
    if not steps or not isinstance(steps[-1], End):
        sys.exit(f'mkrread: turn {turn} must end with an end step')
    bad = [s for s in steps if not isinstance(s, (U1, U2, End, Go))]
    if bad:
        sys.exit(f'mkrread: turn {turn}: {bad[0]!r} is not U1, U2, End or Go')
    if any(isinstance(s, Go) for s in steps[1:]):
        sys.exit(f"mkrread: turn {turn}: a Go step is a turn's first step only")
    if isinstance(steps[0], Go):
        steps = steps[1:]
    units, run = [], []
    for s in steps:
        if isinstance(s, End):
            if s.room is None:
                sys.exit(f'mkrread: turn {turn}: end step {s.macro!r}: give its room')
            units.append((run, s))
            run = []
            continue
        if not (0xC000 <= s.lo < s.hi <= 0x10000 and s.lo % 256 == 0 and s.hi % 256 == 0):
            sys.exit(f'mkrread: turn {turn}: {s} is not whole pages of the OS ROM')
        if run and run[-1][0] is not type(s):
            sys.exit(f'mkrread: turn {turn}: {s} follows a read of the other polynomial '
                     'with no end step between (A would carry the one CRC into the other)')
        run.append((type(s), s.lo, s.hi))
    for reads, end in units:
        if size(reads, end) + HEAD > CODEMAX:
            sys.exit(f'mkrread: turn {turn}: end step {end.macro!r}: its unit '
                     f'({size(reads, end)} bytes) is more than a bank')
    return units


def size(reads, end: End) -> int:
    """A unit's bytes (an upper bound: its end step's room is one)."""
    pages = sum((hi - lo) // 256 for _, lo, hi in reads)
    return (UHEAD + PAGE * pages if reads else 0) + end.room


def unit(name: str, reads, end: End, nxt: str) -> list[str]:
    """Unit name's code (its label ru_<name>)."""
    L = [f'ru_{name}']
    if reads:
        L += ['\tlda #0\t\t\t; the CRC from $00, X the byte index', '\ttax']
        for k, lo, hi in reads:
            L.append(f'\tRMCRC ${lo:04X},{(hi - lo) // 256},${POLY[k]:02X}'
                     f'\t; p{1 if k is U1 else 2} of ${lo:04X}-${hi - 1:04X}')
    m = end.macro
    L.append(f'\t{m}{"," if " " in m.strip() else " "}{nxt}')
    return L


def source(name: str, units: list) -> str:
    """Read bank name as MADS source: units [(unit name, reads, end, next)],
    unit 0 first (assembled from src/deadtest, as main.asm is)."""
    L = ['; made by tools/mkrread.py (build.py: RIDREAD): do not edit',
         f"; The ROM phase's read bank {name}: units "
         + ', '.join(u for u, *_ in units) + ', each picked by A = its number (RIDU_<unit>).',
         "\ticl '../common/hw.asm'",
         'XBANK\t= $BFF0\t\t\t; the tail\'s bank switch (main.asm, mkcar.py)',
         "\ticl '../../build/ridbanks.asm'",
         "\ticl '../../build/signals.asm'\t; (CRUMB_OS: logic.asm's RGCHK)",
         "\ticl 'romidsym.asm'",
         "\ticl 'romid/common.asm'",
         "\ticl 'romid/logic.asm'",
         '\topt h-f+',
         '\torg $A000',
         '\tjmp *\t\t\t; $A000: never (the tail starts the first dead bank)',
         '\tjmp rr_go\t\t; $A003: the only entry (XBANK), A = the unit\'s number',
         '\trts\t\t\t; $A006: the OS\'s init',
         'rr_go']
    for i, (u, *_) in enumerate(units[1:], 1):  # (once a unit: 5 cycles a unit passed over)
        L += [f'\tcmp #{i}', '\tbne *+5', f'\tjmp ru_{u}']
    for u, reads, end, nxt in units:
        L += unit(u, reads, end, nxt)
    L += ["\ticl 'romid.asm'\t\t; (only the tables named above: RIDNEED)",
          f'\t.if *>$A000+${CODEMAX:04X}',
          f'\t.error "read bank {name}: past $BEFF (a dead bank\'s CODEMAX: mkrread.py)"',
          '\t.endif']
    return '\n'.join(L) + '\n'


def gosource(gos: list[tuple[str, str]]) -> str:
    """The go bank as MADS source: gos [(turn, its Go step's macro)], in
    order. Entered at $A003 with A = the turn's number: a compare for each
    but the last (no table to jump through: an indirect jump needs RAM;
    5 cycles a turn passed over, 32 at most: a third of a scan line, once
    a turn, before its first read), which is what is left (A comes from a
    constant in ROM, RID1XLT, RID1800T or rspeak.asm's rid_nt: no other
    number is sent) and follows the compares; then the others' steps. Each
    ends in the turn's first unit (<turn>_1) or its display bank. MADS
    keeps each macro call's labels local (RGCHK's rg_sh, rg_un)."""
    L = ['; made by tools/mkrread.py (build.py: RIDREAD): do not edit',
         "; The ROM phase's go bank: the first steps of turns "
         + ', '.join(t for t, _ in gos) + ', each picked by A = its number (T_<turn>).',
         "\ticl '../common/hw.asm'",
         'XBANK\t= $BFF0\t\t\t; the tail\'s bank switch (main.asm, mkcar.py)',
         "\ticl '../../build/ridbanks.asm'",
         "\ticl '../../build/signals.asm'\t; (CRUMB_OS: logic.asm's RGCHK)",
         "\ticl 'romidsym.asm'",
         "\ticl 'romid/common.asm'",
         "\ticl 'romid/logic.asm'",
         '\topt h-f+',
         '\torg $A000',
         '\tjmp *\t\t\t; $A000: never (the tail starts the first dead bank)',
         '\tjmp rr_go\t\t; $A003: the only entry (XBANK), A = the turn\'s number',
         '\trts\t\t\t; $A006: the OS\'s init',
         'rr_go']
    for t, _ in gos[:-1]:
        L += [f'\tcmp #T_{t}', '\tbne *+5', f'\tjmp go_{t}']
    for t, m in gos[-1:] + gos[:-1]:       # (the last: no compare, straight on)
        L.append(f'go_{t}\t{m}{"," if " " in m.strip() else " "}{t}_1')
    L += ["\ticl 'romid.asm'\t\t; (only the tables named above: RIDNEED)",
          f'\t.if *>$A000+${CODEMAX:04X}',
          '\t.error "the go bank: past $BEFF (a dead bank\'s CODEMAX: mkrread.py)"',
          '\t.endif']
    return '\n'.join(L) + '\n'


def chains(turns: dict[str, list[Step]]):
    """Every read bank, in order, and where each unit is: ([(bank name, MADS
    source)], {unit: (the bank's place in that list, its number there)}).
    First the go bank, GO (gosource: the first steps of every turn that
    starts with a Go step), if any turn has one; then the read banks R0,
    R1, ..., the units <turn>_<i> (i from 1 after a Go step, else from 0)
    packed in order, a new bank when the next unit doesn't fit. The first
    turn starts with no Go step: its first unit is R0's unit 0 (RIDGO)."""
    gos = [(turn, steps[0].macro) for turn, steps in turns.items()
           if steps and isinstance(steps[0], Go)]
    if any(turn == GOBANK for turn in turns):
        sys.exit(f'mkrread: no turn may be named {GOBANK} (the go bank)')
    first = next(iter(turns), None)
    if first is not None and isinstance(turns[first][0], Go):
        sys.exit(f'mkrread: the first turn, {first}, must start with no Go step '
                 '(its first unit is entered with A = 0: RIDGO)')
    out = [(GOBANK, None)] if gos else []
    banks, used, where = [], CODEMAX, {}
    for turn, steps in turns.items():
        us = split(turn, steps)
        i0 = 1 if isinstance(steps[0], Go) else 0
        for i, (reads, end) in enumerate(us, i0):
            nxt = f'{turn}_{i + 1}' if i + 1 < i0 + len(us) else '0'
            n = size(reads, end)
            if used + DISP + n > CODEMAX:            # a new bank (its unit 0: no compare)
                banks.append([])
                used = HEAD - DISP
            banks[-1].append((f'{turn}_{i}', reads, end, nxt))
            where[f'{turn}_{i}'] = (len(out) + len(banks) - 1, len(banks[-1]) - 1)
            used += DISP + n
    if gos:
        out[0] = (GOBANK, gosource(gos))
    out += [(f'R{j}', source(f'R{j}', b)) for j, b in enumerate(banks)]
    return out, where


def check():
    """The splitting rules: every byte read once, in order, one polynomial
    a unit, whole pages; what must stop the build: a change of polynomial
    with no end step between, an end step with no room, a unit over a bank,
    a range not whole pages, a Go step that is not a turn's first, a first
    turn that starts with a Go step. The packing: units in order, each bank
    within CODEMAX by the sizes, the first turn's first unit R0's unit 0,
    each unit's dispatch and next unit. The go bank: one for every turn that
    starts with a Go step, the first bank; its dispatch a compare for each
    such turn but the last, in order, the last's steps straight after them,
    each turn's steps handing on to its own first unit. And the bits: the
    loop's eight shifts give rid_t1's and rid_t2's every entry (mkromid.py's
    T1, T2), so a region's CRC-8 is the tables' for any bytes."""
    R = 448                                     # (an end step's room, bytes)
    cases = {
        'A': [End('GO', 8), U2(0xE000, 0xF000), End('KEY', 128), U1(0xF000, 0x10000),
              End('SET', 32)],
        'B': [U2(0xD800, 0xE000), End('KEY', 64)],
        'C': [U1(0xC000, 0xD000), U1(0xD800, 0xE000), End('END', R)],
    }
    rejected = {
        # p1 into p2 with no end step: A would carry p1's CRC into p2's
        'E': [U1(0xD800, 0xE000), U1(0xE000, 0xE100), U2(0xF000, 0xF100), End('END', R)],
        'G': [U1(0xD800, 0xE000), End('END')],              # no room
        'H': [U1(0xD800, 0xE000), End('END', CODEMAX)],     # a unit over a bank
        'I': [U1(0xD800, 0xE000), End('END', R), Go('GO I'), End('END', 8)],   # Go not first
        'J': [U1(0xD800, 0xD880), End('END', R)],           # not whole pages
    }
    bad = 0
    for turn, steps in cases.items():
        us = split(turn, steps)
        want = [(type(s), a) for s in steps if not isinstance(s, End) for a in range(s.lo, s.hi)]
        got = [(k, a) for reads, _ in us for k, lo, hi in reads for a in range(lo, hi)]
        ok = (got == want and [e for _, e in us] == [s for s in steps if isinstance(s, End)]
              and all(len({k for k, _, _ in r}) <= 1 for r, _ in us))
        print(f'{turn}: {len(us)} units, '
              + ' '.join(f'{sum(hi - lo for _, lo, hi in r)}+{e.macro}' for r, e in us)
              + f': {"PASS" if ok else "FAIL"}')
        bad += not ok
    for turn, steps in rejected.items():
        try:
            split(turn, steps)
            why = None
        except SystemExit as e:
            why = str(e.code)
        print(f'{turn}: stops the build ({why or "it did not"}): {"PASS" if why else "FAIL"}')
        bad += not why
    try:
        chains({'P': [Go('PGO P'), U2(0xD800, 0xE000), End('KEY', 64)]})
        why = None
    except SystemExit as e:
        why = str(e.code)
    print(f'a first turn with a Go step stops the build ({why or "it did not"}): '
          f'{"PASS" if why else "FAIL"}')
    bad += not why
    # the packing: 2,000-byte units, three to a bank (3 x (7 + 2,000) + 7 <= 7,936 < 4 x)
    big = {'Q': [End(f'E{i}', 2000) for i in range(7)]}
    ch, where = chains(big)
    names = [n for n, _ in ch]
    src = dict(ch)
    ok = (names == ['R0', 'R1', 'R2']
          and [where[f'Q_{i}'] for i in range(7)] == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1),
                                                     (1, 2), (2, 0)]
          and '\tcmp #1\n\tbne *+5\n\tjmp ru_Q_1' in src['R0'] and 'cmp #3' not in src['R0']
          and '\tE0 Q_1' in src['R0'] and '\tE2 Q_3' in src['R0'] and '\tE6 0' in src['R2'])
    print(f'the packing: {", ".join(f"{u} {b}.{k}" for u, (b, k) in where.items())}: '
          f'{"PASS" if ok else "FAIL"}')
    bad += not ok
    go = {'Q': [U1(0xF000, 0xF100), End('END', R), End('LAST', 8)],
          'P': [Go('PGO P,1'), U2(0xD800, 0xE000), End('KEY', 64)],
          'S': [Go('SGO S'), U2(0xE000, 0xE100), End('KEY', 64)],
          'V': [Go('VGO V'), U2(0xE000, 0xE100), End('KEY', 64)]}
    ch, where = chains(go)
    names = [n for n, _ in ch]
    s = dict(ch)[GOBANK].split('\n')
    at = s.index('rr_go')
    want = ['\tcmp #T_P', '\tbne *+5', '\tjmp go_P', '\tcmp #T_S', '\tbne *+5', '\tjmp go_S',
            'go_V\tVGO V,V_1', 'go_P\tPGO P,1,P_1', 'go_S\tSGO S,S_1']
    r0 = dict(ch)['R0']
    ok = (names == ['GO', 'R0'] and s[at + 1:at + 10] == want
          and where == {'Q_0': (1, 0), 'Q_1': (1, 1), 'P_1': (1, 2), 'S_1': (1, 3), 'V_1': (1, 4)}
          and '\tEND Q_1' in r0 and '\tLAST 0' in r0 and '\tKEY 0' in r0
          and '\tRMCRC $D800,8,$1D\t; p2 of $D800-$DFFF' in r0
          and '\tRMCRC $F000,1,$07\t; p1 of $F000-$F0FF' in r0)
    print(f"the go bank: {', '.join(names)}; its dispatch P, S, then V's steps, each on to its "
          f'first unit: {"PASS" if ok else "FAIL"}')
    bad += not ok
    import mkromid
    for k, tab in ((U1, mkromid.T1), (U2, mkromid.T2)):
        def bits(c):
            for _ in range(8):
                c = (c << 1 ^ POLY[k]) & 0xFF if c & 0x80 else c << 1 & 0xFF
            return c
        miss = [i for i in range(256) if bits(i) != tab[i]]
        print(f'the bits (${POLY[k]:02X}) against rid_t{1 if k is U1 else 2}: '
              f'{256 - len(miss)} of 256 entries: {"PASS" if not miss else "FAIL"}')
        bad += bool(miss)
    return bad


if __name__ == '__main__':
    if '--check' in sys.argv:
        sys.exit(1 if check() else 0)
    sys.exit(__doc__)
