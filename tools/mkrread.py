#!/usr/bin/env python3
"""The ROM phase's read banks (the 8 Mbit, no RAM anywhere:
src/deadtest/romid/common.asm): each ROM turn's steps, as one MADS source per
cartridge bank. build.py lists the steps (RIDREAD), numbers the banks
(build/ridbanks.asm: RIDB_<bank name>) and assembles each source.

A turn's steps, in order:
  U1(lo, hi)   the CRC-8 with polynomial $07 (p1) of the ROM at lo..hi-1,
  U2(lo, hi)   or with $1D (p2), unrolled: per ROM byte, in the ROM's own
               order, EOR $hhll / TAX / LDA table,X (7 bytes; the table
               romid.asm's rid_t1 or rid_t2). A runs the CRC from $00; X
               is scratch; Y is the turn's to keep (never touched). Up to
               CAP bytes to a bank; a bank ends ldx #<next bank> / jmp
               XBANK (A kept).
  'MACRO args' an end step: a macro of src/deadtest/romid/logic.asm, run
               after the bank's reads (a step with no reads before it gets
               a bank of its own: a turn's first bank). Its last argument
               is added here: the bank after it (RIDB_<turn>_<i+1>), 0 after
               the turn's last. It ends in a display bank or in that bank.
A U step after an end step starts a new bank; so does a change of
polynomial. A turn's last step is an end step.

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
ENDROOM = 64        # ROM bytes left out of a bank that ends with an end step,
                    # for the step and the tables it names (448 bytes)


class U1(NamedTuple):
    lo: int
    hi: int


class U2(NamedTuple):
    lo: int
    hi: int


Step = Union[U1, U2, str]
TABLE = {U1: 'rid_t1', U2: 'rid_t2'}


Bank = tuple[list[tuple[type, int, int]], Union[str, None]]


def split(turn: str, steps: list[Step]) -> list[Bank]:
    """Turn's steps as banks: [(reads, end)], reads [(U1 or U2, lo, hi)] in
    order (one polynomial), end an end step or None (on to the next bank)."""
    if not steps or not isinstance(steps[-1], str):
        sys.exit(f'mkrread: turn {turn} must end with an end step')
    banks = []
    i = 0
    while i < len(steps):
        if isinstance(steps[i], str):           # an end step with no reads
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
        end = steps[i] if i < len(steps) and isinstance(steps[i], str) else None
        i += end is not None
        total = sum(s.hi - s.lo for s in run)
        room = CAP - ENDROOM if end else CAP    # the last bank's share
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
        what.append(end.split()[0])
    if not end:
        what.append(f'on to {turn}_{i + 1}')
    L = ['; made by tools/mkrread.py (build.py: RIDREAD): do not edit',
         f"; The ROM phase's read bank {name}, turn {turn}'s {i + 1} of {count}: "
         + ', '.join(what) + '.',
         "\ticl '../common/hw.asm'",
         'XBANK\t= $BFF0\t\t\t; the tail\'s bank switch (main.asm, mkcar.py)',
         "\ticl '../../build/ridbanks.asm'",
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
        L.append(f'\t{end}{"," if " " in end.strip() else " "}{nxt}')
    else:
        L += [f'\tldx #{nxt}', '\tjmp XBANK']
    L += ["\ticl 'romid.asm'\t\t; (only the tables named above: RIDNEED)",
          f'\t.if *>$A000+${CODEMAX:04X}',
          f'\t.error "read bank {name}: past $BEFF (a dead bank\'s CODEMAX: mkrread.py)"',
          '\t.endif']
    return '\n'.join(L) + '\n'


def chains(turns: dict[str, list[Step]]) -> list[tuple[str, str]]:
    """Every turn's read banks, in order: [(bank name, MADS source)], the
    name <turn>_<i>, i = 0 its first bank (RIDFB_<turn>)."""
    out = []
    for turn, steps in turns.items():
        banks = split(turn, steps)
        for i, (reads, end) in enumerate(banks):
            nxt = f'RIDB_{turn}_{i + 1}' if i + 1 < len(banks) else '0'
            out.append((f'{turn}_{i}', source(turn, i, len(banks), reads, end, nxt)))
    return out


def check():
    """The splitting rules: every byte read once, in order; no bank over CAP,
    none ending with an end step over CAP - ENDROOM; one polynomial a bank."""
    cases = {
        'A': ['GO', U2(0xE000, 0xF000), 'KEY', U1(0xF000, 0x10000), 'SET'],
        'B': ['GO', U2(0xD800, 0xE000), 'KEY'],
        'C': [U1(0xC000, 0xC000 + 3 * CAP - ENDROOM), 'END'],    # (exactly fits)
        'D': [U1(0xC000, 0xC000 + 3 * CAP - ENDROOM + 1), 'END'],
        'E': [U1(0xD800, 0xE000), U1(0xE000, 0xE010), U2(0xF000, 0xF010), 'END'],
    }
    bad = 0
    for turn, steps in cases.items():
        banks = split(turn, steps)
        want = [(type(s), a) for s in steps if not isinstance(s, str) for a in range(s.lo, s.hi)]
        got = [(k, a) for reads, _ in banks for k, lo, hi in reads for a in range(lo, hi)]
        ends = [e for _, e in banks if e]
        ok = (got == want and ends == [s for s in steps if isinstance(s, str)]
              and all(sum(hi - lo for _, lo, hi in r) <= (CAP - ENDROOM if e else CAP)
                      for r, e in banks)
              and all(len({k for k, _, _ in r}) <= 1 for r, _ in banks))
        print(f'{turn}: {len(banks)} banks, '
              + ' '.join(f'{sum(hi - lo for _, lo, hi in r)}{"+" + e if e else ""}'
                         for r, e in banks) + f': {"PASS" if ok else "FAIL"}')
        bad += not ok
    names = [n for n, _ in chains({'A': cases['A']})]
    ok = names == [f'A_{i}' for i in range(9)] and 7 + 256 + 7 * CAP + 5 <= CODEMAX
    print(f'a full bank: {7 + 256 + 7 * CAP + 5} of {CODEMAX} bytes; turn A: banks '
          f'{names[0]}-{names[-1]}: {"PASS" if ok else "FAIL"}')
    return bad + (not ok)


if __name__ == '__main__':
    if '--check' in sys.argv:
        sys.exit(1 if check() else 0)
    sys.exit(__doc__)
