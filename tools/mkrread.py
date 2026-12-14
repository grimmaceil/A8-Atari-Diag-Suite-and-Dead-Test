#!/usr/bin/env python3
"""The ROM phase's read banks (the 8 Mbit, no RAM anywhere:
src/deadtest/romid/common.asm): each ROM turn's steps, as one MADS source per
cartridge bank. build.py lists the steps (RIDREAD), numbers the banks
(build/ridbanks.asm: RIDB_<bank name>) and assembles each source.

A turn's steps, in order:
  Go(macro)    a turn's first steps (logic.asm's R8GO, RXGO: the region's own
               checks, no chain's reads before them), in the go bank: one
               bank, GO, for every turn's (the bank-budget study's BB2; each
               had a bank of its own, <turn>_0, mostly empty). The go bank
               is entered with A = the turn's number (T_<turn>, build/
               ridbanks.asm) and its dispatch picks the turn's steps
               (gosource below); the macro's last argument is added here, the
               turn's own next bank, RIDB_<turn>_1. Only as a turn's first
               step; RIDFB_<turn> of every such turn is the go bank.
  U1(lo, hi)   the CRC-8 with polynomial $07 (p1) of the ROM at lo..hi-1,
  U2(lo, hi)   or with $1D (p2), unrolled: per ROM byte, in the ROM's own
               order, EOR $hhll / TAX / LDA table,X (7 bytes; the table
               romid.asm's rid_t1 or rid_t2). A runs the CRC from $00; X
               is scratch; Y is the turn's to keep (never touched). Up to
               CAP bytes to a bank; a bank ends ldx #<next bank> / jmp
               XBANK (A kept).
  End(macro, room)
               an end step: macro ('MACRO args') of
               src/deadtest/romid/logic.asm, run after the bank's reads (a
               step with no reads before it gets a bank of its own: the
               machine test's last). Its last argument is added here: the bank after
               it (RIDB_<turn>_<i+1>), 0 after the turn's last. It ends in a
               display bank or in that bank. room: the bytes its code and
               the tables it names take (an upper bound), so the bank's
               reads leave it room (fits); an end step after reads must
               give it.
A U step after an end step starts a new bank. A turn's last step is an
end step, and an end step comes between two polynomials (A holds the CRC:
the next one starts from $00 only in an end step's next bank); a change
of polynomial with no end step between stops the build.

Each bank is entered only at $A003 (by XBANK, from another bank). It
includes src/deadtest/romid.asm, whose every table is under its own guard:
the bank defines RID_NEED_<table> (logic.asm's RIDNEED) for each table its
code names, so it holds only those. A bank must fit a dead bank, $A000-$BEFF
(mkcar.py's CODEMAX, the range the self-check's CRC32 covers): the source
stops the assembly (.error) if it doesn't.

  python tools/mkrread.py --check    the splitting rules, on made-up turns
"""
import sys
from pathlib import Path
from typing import NamedTuple, Union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkcar import CODEMAX   # noqa: E402  (a dead bank's code: $A000-$BEFF)

CAP = 1090          # ROM bytes per bank: a 7-byte header, 7 per byte, a
                    # 256-byte table and a 5-byte exit fit CODEMAX (7898 of 7936)
HEAD = 7            # a bank's header: jmp *, jmp rr_go, rts
TABSIZE = 256       # the chain's CRC-8 table (rid_t1 or rid_t2)


class U1(NamedTuple):
    lo: int
    hi: int


class U2(NamedTuple):
    lo: int
    hi: int


class Go(NamedTuple):
    macro: str                  # 'MACRO args' (logic.asm); the turn's next bank is added


class End(NamedTuple):
    macro: str                  # 'MACRO args' (logic.asm); the next bank is added
    room: Union[int, None] = None   # bytes: its code and the tables it names


Step = Union[U1, U2, End, Go]
GOBANK = 'GO'                   # the go bank's name (RIDB_GO): every turn's Go step
TABLE = {U1: 'rid_t1', U2: 'rid_t2'}


Bank = tuple[list[tuple[type, int, int]], Union[End, None]]


def fits(room: int) -> int:
    """The most ROM bytes a bank holds before an end step of room bytes:
    its header, 7 a byte, the chain's table and the step within CODEMAX."""
    return min(CAP, (CODEMAX - HEAD - TABSIZE - room) // 7)


def split(turn: str, steps: list[Step]) -> list[Bank]:
    """Turn's steps as banks: [(reads, end)], reads [(U1 or U2, lo, hi)] in
    order (one polynomial), end an end step or None (on to the next bank).
    A Go step (the turn's first only) is not one of them: its code is in
    the go bank (chains)."""
    if not steps or not isinstance(steps[-1], End):
        sys.exit(f'mkrread: turn {turn} must end with an end step')
    bad = [s for s in steps if not isinstance(s, (U1, U2, End, Go))]
    if bad:
        sys.exit(f'mkrread: turn {turn}: {bad[0]!r} is not U1, U2, End or Go')
    if any(isinstance(s, Go) for s in steps[1:]):
        sys.exit(f"mkrread: turn {turn}: a Go step is a turn's first step only")
    if isinstance(steps[0], Go):
        steps = steps[1:]
    banks = []
    i = 0
    while i < len(steps):
        if isinstance(steps[i], End):           # an end step with no reads
            banks.append(([], steps[i]))
            i += 1
            continue
        kind = type(steps[i])                   # a run of one polynomial
        run = []
        while i < len(steps) and type(steps[i]) is kind:
            s = steps[i]
            if not 0xC000 <= s.lo < s.hi <= 0x10000:
                sys.exit(f'mkrread: turn {turn}: {s} is not a range of the OS ROM')
            run.append(s)
            i += 1
        if i < len(steps) and not isinstance(steps[i], End):
            sys.exit(f'mkrread: turn {turn}: {steps[i]} follows {run[-1]} with no end step '
                     'between (A would carry the one CRC into the other)')
        end = steps[i]
        i += 1
        total = sum(s.hi - s.lo for s in run)
        if end.room is None:
            sys.exit(f'mkrread: turn {turn}: end step {end.macro!r} follows reads: give its room')
        room = fits(end.room)                   # the last bank's share
        if room < 1:
            sys.exit(f'mkrread: turn {turn}: end step {end.macro!r}: room {end.room} bytes '
                     'leaves no room for a read in its bank')
        sizes = []                              # whole banks first, then
        while total > room:                     # the last bank its share
            take = CAP if total > CAP else total - room
            sizes.append(take)
            total -= take
        sizes.append(total)
        cut = [(kind, a) for s in run for a in range(s.lo, s.hi)]
        at = 0
        for n, size in enumerate(sizes):
            part, at = cut[at:at + size], at + size
            reads = []                          # back into ranges
            for k, a in part:
                if reads and reads[-1][2] == a:
                    reads[-1] = (k, reads[-1][1], a + 1)
                else:
                    reads.append((k, a, a + 1))
            banks.append((reads, end if n == len(sizes) - 1 else None))
    return banks


def source(turn: str, i: int, count: int, reads, end, nxt: str) -> str:
    """Bank i of turn's count banks as MADS source (assembled from
    src/deadtest, as main.asm is)."""
    name = f'{turn}_{i}'
    what = []
    for k, lo, hi in reads:
        what.append(f'p{1 if k is U1 else 2} of ${lo:04X}-${hi - 1:04X}')
    if end:
        what.append(end.macro.split()[0])
    if not end:
        what.append(f'on to {turn}_{i + 1}')
    L = ['; made by tools/mkrread.py (build.py: RIDREAD): do not edit',
         f"; The ROM phase's read bank {name}, turn {turn}'s {i + 1} of {count}: "
         + ', '.join(what) + '.',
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
         '\tjmp rr_go\t\t; $A003: the only entry (XBANK)',
         '\trts\t\t\t; $A006: the OS\'s init',
         'rr_go']
    for k in sorted({k for k, _, _ in reads}, key=lambda k: TABLE[k]):
        L.append(f'\tRIDNEED {TABLE[k]}')
    for k, lo, hi in reads:
        for a in range(lo, hi):
            L += [f'\teor ${a:04X}', '\ttax', f'\tlda {TABLE[k]},x']
    if end:
        m = end.macro
        L.append(f'\t{m}{"," if " " in m.strip() else " "}{nxt}')
    else:
        L += [f'\tldx #{nxt}', '\tjmp XBANK']
    L += ["\ticl 'romid.asm'\t\t; (only the tables named above: RIDNEED)",
          f'\t.if *>$A000+${CODEMAX:04X}',
          f'\t.error "read bank {name}: past $BEFF (a dead bank\'s CODEMAX: mkrread.py)"',
          '\t.endif']
    return '\n'.join(L) + '\n'


def gosource(gos: list[tuple[str, str]]) -> str:
    """The go bank as MADS source: gos [(turn, its Go step's macro)], in
    order. Entered at $A003 with A = the turn's number: a compare for each
    but the last (no table to jump through: an indirect jump needs RAM;
    5 cycles a turn passed over, 35 at most: a third of a scan line, once
    a turn, before its first read), which is what is left (A comes from a
    constant in ROM, RID1XLT, RID1800T or rspeak.asm's rid_nt: no other
    number is sent) and follows the compares; then the others' steps. Each
    ends in the turn's own next bank (RIDB_<turn>_1) or its display bank.
    MADS keeps each macro call's labels local (RGCHK's rg_sh, rg_un)."""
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
        L.append(f'go_{t}\t{m}{"," if " " in m.strip() else " "}RIDB_{t}_1')
    L += ["\ticl 'romid.asm'\t\t; (only the tables named above: RIDNEED)",
          f'\t.if *>$A000+${CODEMAX:04X}',
          '\t.error "the go bank: past $BEFF (a dead bank\'s CODEMAX: mkrread.py)"',
          '\t.endif']
    return '\n'.join(L) + '\n'


def chains(turns: dict[str, list[Step]]) -> list[tuple[str, str]]:
    """Every read bank, in order: [(bank name, MADS source)]. First the go
    bank, GO (gosource: the first steps of every turn that starts with a Go
    step), if any turn has one; then each turn's banks, <turn>_<i>: i from
    1 after a Go step (its <turn>_0 is the go bank's part), else from 0."""
    gos = [(turn, steps[0].macro) for turn, steps in turns.items()
           if steps and isinstance(steps[0], Go)]
    if any(turn == GOBANK for turn in turns):
        sys.exit(f'mkrread: no turn may be named {GOBANK} (the go bank)')
    out = [(GOBANK, gosource(gos))] if gos else []
    for turn, steps in turns.items():
        banks = split(turn, steps)
        i0 = 1 if steps and isinstance(steps[0], Go) else 0
        if i0 and not banks:
            sys.exit(f'mkrread: turn {turn}: a Go step hands on to a bank of its own')
        for i, (reads, end) in enumerate(banks, i0):
            nxt = f'RIDB_{turn}_{i + 1}' if i + 1 < i0 + len(banks) else '0'
            out.append((f'{turn}_{i}', source(turn, i, i0 + len(banks), reads, end, nxt)))
    return out


def check():
    """The splitting rules: every byte read once, in order; no bank over CAP,
    none ending with an end step over fits(its room), each bank's code
    within CODEMAX; one polynomial a bank. And what must stop the build: a
    change of polynomial with no end step between, an end step after reads
    with no room, a room that leaves no read, a Go step that is not a
    turn's first. The go bank: one for every turn that starts with a Go
    step, the first bank; its dispatch a compare for each such turn but
    the last, in order, the last's steps straight after them, each turn's
    steps handing on to its own bank 1; a turn with no Go step numbered
    from 0 as before."""
    R = 448                                     # (an end step's room, bytes)
    cases = {
        'A': [End('GO'), U2(0xE000, 0xF000), End('KEY', 128), U1(0xF000, 0x10000),
              End('SET', 32)],
        'B': [End('GO'), U2(0xD800, 0xE000), End('KEY', 64)],
        'C': [U1(0xC000, 0xC000 + 2 * CAP + fits(R)), End('END', R)],      # (exactly fits)
        'D': [U1(0xC000, 0xC000 + 2 * CAP + fits(R) + 1), End('END', R)],
        # an XL key step naming two 256-byte tables: its own, bigger room
        'F': [U2(0xC000, 0xC000 + 3 * CAP + fits(1024) + 1), End('KEY', 1024)],
    }
    rejected = {
        # p1 into p2 with no end step: A would carry p1's CRC into p2's
        'E': [U1(0xD800, 0xE000), U1(0xE000, 0xE010), U2(0xF000, 0xF010), End('END', R)],
        'G': [U1(0xD800, 0xE000), End('END')],              # after reads, no room
        'H': [U1(0xD800, 0xE000), End('END', CODEMAX)],     # a room that leaves no read
        'I': [U1(0xD800, 0xE000), End('END', R), Go('GO I'), End('END')],   # Go not first
    }
    bad = 0
    for turn, steps in cases.items():
        banks = split(turn, steps)
        want = [(type(s), a) for s in steps if not isinstance(s, End) for a in range(s.lo, s.hi)]
        got = [(k, a) for reads, _ in banks for k, lo, hi in reads for a in range(lo, hi)]
        ends = [e for _, e in banks if e]
        n = [sum(hi - lo for _, lo, hi in r) for r, _ in banks]
        ok = (got == want and ends == [s for s in steps if isinstance(s, End)]
              and all(m <= (fits(e.room) if e and m else CAP) for m, (_, e) in zip(n, banks))
              and all(HEAD + TABSIZE + 7 * m + (e.room if e else 5) <= CODEMAX
                      for m, (_, e) in zip(n, banks) if m)
              and all(len({k for k, _, _ in r}) <= 1 for r, _ in banks))
        print(f'{turn}: {len(banks)} banks, '
              + ' '.join(f'{m}{"+" + e.macro if e else ""}' for m, (_, e) in zip(n, banks))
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
    names = [n for n, _ in chains({'A': cases['A']})]
    ok = names == [f'A_{i}' for i in range(9)] and HEAD + TABSIZE + 7 * CAP + 5 <= CODEMAX
    print(f'a full bank: {HEAD + TABSIZE + 7 * CAP + 5} of {CODEMAX} bytes; turn A: banks '
          f'{names[0]}-{names[-1]}: {"PASS" if ok else "FAIL"}')
    bad += not ok
    go = {'P': [Go('PGO P,1'), U2(0xD800, 0xE000), End('KEY', 64)],
          'Q': [U1(0xF000, 0xF010), End('END', R), End('LAST')],
          'S': [Go('SGO S'), U2(0xE000, 0xE010), End('KEY', 64)],
          'V': [Go('VGO V'), U2(0xE000, 0xE010), End('KEY', 64)]}
    ch = chains(go)
    names = [n for n, _ in ch]
    src = dict(ch)[GOBANK].split('\n')
    at = src.index('rr_go')
    want = ['\tcmp #T_P', '\tbne *+5', '\tjmp go_P', '\tcmp #T_S', '\tbne *+5', '\tjmp go_S',
            'go_V\tVGO V,RIDB_V_1', 'go_P\tPGO P,1,RIDB_P_1', 'go_S\tSGO S,RIDB_S_1']
    ok = (names == ['GO', 'P_1', 'P_2', 'Q_0', 'Q_1', 'S_1', 'V_1']
          and src[at + 1:at + 10] == want
          and 'ldx #RIDB_P_2' in dict(ch)['P_1'] and '\tKEY 0' in dict(ch)['P_2']
          and '\tLAST 0' in dict(ch)['Q_1'] and [n for n, _ in chains({'Q': go['Q']})] == ['Q_0', 'Q_1'])
    print(f"the go bank: {', '.join(names)}; its dispatch P, S, then V's steps, each on to its bank 1: "
          f'{"PASS" if ok else "FAIL"}')
    return bad + (not ok)


if __name__ == '__main__':
    if '--check' in sys.argv:
        sys.exit(1 if check() else 0)
    sys.exit(__doc__)
