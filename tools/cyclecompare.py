#!/usr/bin/env python3
"""Two cycle traces (docs/design/cycle-trace-format.md) compared cycle for
cycle: the first difference with its context, and a count by kind.

    python tools/cyclecompare.py A B [--align clock|cpu | --from AN:BN] [--context 20]
        [--explain RULE[,RULE...]] [--readdata LO-HI,...] [--limit N]

A and B are traces: sim.py --cycles --cycletrace's, or the fault core's
(tools/ghdl/cycledump.py). Records are paired by their clock:
  --align clock   (the default) the same clock in both;
  --align cpu     the clock counted from each trace's first 6502 cycle
                  (the reset's first read): two machines whose reset holds
                  differ. The records before it are counted, not compared.
  --from AN:BN    A's clock AN is B's clock BN, and the comparison starts
                  there: two machines that differ in how they come out of
                  reset (the fault core: its 6502's reset is two cycles,
                  and its ANTIC's first scan line has six refresh cycles
                  more). The records before are counted, not compared.
A pair differs in one kind:
  dma       who differs (one a 6502 cycle, the other ANTIC's or idle), or
            both are ANTIC's and the address, R/W or data differ: ANTIC's
            cycles in another place, or another fetch;
  cpu       both the 6502's (or both idle): the address, R/W or data;
  select    the same cycle on the bus, but S4, S5 or CCTL differ;
  missing   a clock only one trace has (a gap: sim.py's SIOV skip).
After the first dma or cpu difference in the address or who, the two runs
may no longer be the same program path: the counts then say how far apart
they ran, no more. The first difference of each kind and field is printed,
the very first with --context cycles before and after it.

--explain names rules for differences that are known and explained (the
fault core against sim.py: .superpowers/results/*-cycle-crosscheck/README.md
has each one's reason). A difference a rule takes is counted under the
rule's name, apart from the kinds above, and doesn't make the exit status 1:
  refresh    both ANTIC's, both without a select, one at $0000 and the
             other at $00xx: a refresh cycle. The core fetches nothing and
             names address 0 (antic.vhdl:1076); sim.py puts ANTIC's
             refresh count there. The address and the data aren't compared.
  rdselect   a select difference at $8000-$BFFF where only one trace
             asserts S4 or S5 and the header says a 400/800: the core gates
             S4 and S5 by RD4 and RD5 on its 400/800 setting too
             (address_decoder.vhdl:1371, :1399); a 400/800 decodes them
             from the address alone (ruling R5).
  readdata   a read's data differs, in the same 6502 or ANTIC cycle, at an
             address in --readdata's (LO-HI or one, ... in hex; no default):
             a register the two machines don't model alike, each one named
             with its reason where the comparison is reported.
--limit N stops after N clocks from the alignment point. A trace that ends
before them is a failure (exit 1, and a line that says how far it went).

A clock that jumps 2^31 or more from one record to the next is flagged in
either trace: a writer that repeated a clock, or ran it back, reads as a
jump of 2^32 or just under (the format's reader can't tell: it takes each
record's clock as the first after the one before).

Exit status: 0 no difference outside the rules; 1 differences, a flagged
jump, a trace cut short or one longer than the other (with --limit what
lies past N isn't looked at, and a trace that ends before N is a failure);
2 a file that isn't a trace.
"""
import argparse
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cycles   # noqa: E402

JUMP = 1 << 31
KINDS = ('cpu', 'dma', 'select', 'missing')


def kind(a, b):
    """None if the two TraceRecords are the same cycle, else (kind, what differs)."""
    if a.who != b.who:
        return 'dma' if 'dma' in (a.who, b.who) or 'idle' in (a.who, b.who) else 'cpu', 'who'
    k = 'dma' if a.who == 'dma' else 'cpu'
    if a.addr != b.addr:
        return k, 'address'
    if a.rw != b.rw:
        return k, 'R/W'
    if a.data != b.data:
        return k, 'data'
    if (a.s4, a.s5, a.cctl) != (b.s4, b.s5, b.cctl):
        return 'select', '+'.join(n for n, x, y in (('S4', a.s4, b.s4), ('S5', a.s5, b.s5),
                                                     ('CCTL', a.cctl, b.cctl)) if x != y)
    return None


def rule_refresh(a, b, ctx):
    return (a.who == b.who == 'dma' and not (a.s4 or a.s5 or a.cctl or b.s4 or b.s5 or b.cctl)
            and a.addr < 0x100 and b.addr < 0x100 and 0 in (a.addr, b.addr) and a.rw == b.rw == 1)


def rule_rdselect(a, b, ctx):
    return (ctx['machine'] == 'ras' and a[:5][1:] == b[:5][1:] and 0x8000 <= a.addr < 0xC000
            and a.cctl == b.cctl and (a.s4, a.s5) != (b.s4, b.s5)
            and (a.s4 or a.s5) != (b.s4 or b.s5))


def rule_readdata(a, b, ctx):
    return (a.who == b.who and a.addr == b.addr and a.rw == b.rw == 1
            and (a.s4, a.s5, a.cctl) == (b.s4, b.s5, b.cctl)
            and any(lo <= a.addr <= hi for lo, hi in ctx['readdata']))


RULES = {'refresh': rule_refresh, 'rdselect': rule_rdselect, 'readdata': rule_readdata}


def show(r):
    if r is None:
        return f"{'':>10}  {'-':<4} {'':1} {'':5} {'':3} {'':10}"
    sel = ' '.join(n for n, on in (('S4', r.s4), ('S5', r.s5), ('CCTL', r.cctl)) if on)
    return f"{r.n:>10}  {r.who:<4} {'RW'[not r.rw]} ${r.addr:04X} ${r.data:02X} {sel:<10}"


def checked(reader, name, flags):
    """The reader's records, each clock jump of JUMP or more noted in flags."""
    prev = None
    for r in reader.records():
        if prev is not None and r.n - prev >= JUMP:
            flags.append(f'{name}: the clock jumps {r.n - prev} from {prev} to {r.n} '
                         f'(${prev & 0xFFFFFFFF:08X} then ${r.n & 0xFFFFFFFF:08X} in the records): '
                         'a repeated clock, or one that ran back, reads so')
        prev = r.n
        yield r


def lead(it, align):
    """(the records before the alignment point by who, the first record compared, its clock as base).
    align: 'clock', 'cpu' (the first 6502 cycle) or a clock (the first record at it or after)."""
    before = {}
    if align == 'clock':
        return before, next(it, None), 0
    for r in it:
        if r.who == 'cpu' if align == 'cpu' else r.n >= align:
            return before, r, r.n if align == 'cpu' else align
        before[r.who] = before.get(r.who, 0) + 1
    return before, None, 0


def compare(pa, pb, align='clock', context=20, explain=(), readdata=(), limit=None, out=print):
    """Compare the traces at pa and pb; print the report with out; the exit status.
    align: 'clock', 'cpu', or (A's clock, B's clock) for --from."""
    flags = []
    with cycles.TraceReader(pa) as ra, cycles.TraceReader(pb) as rb:
        for name, r in (('A', ra), ('B', rb)):
            out(f'{name}: {pa if name == "A" else pb}: {r.machine}, {r.video}, reset hold {r.hold}, '
                f'image {r.name!r}')
        if ra.machine != rb.machine:
            out(f'the machines differ: A {ra.machine}, B {rb.machine}')
        ctx = {'machine': ra.machine, 'readdata': list(readdata)}
        ia, ib = checked(ra, 'A', flags), checked(rb, 'B', flags)
        pair = not isinstance(align, str)
        la, a, ba = lead(ia, align[0] if pair else align)
        lb, b, bb = lead(ib, align[1] if pair else align)
        if align != 'clock':
            for name, ld, r in (('A', la, a), ('B', lb, b)):
                out(f"{name}: {'compared from' if pair else 'its first 6502 cycle at'} clock "
                    f"{r.n if r else '-'}; before it: "
                    + (', '.join(f'{k} {w}' for w, k in sorted(ld.items())) or 'nothing'))
        n = same = reach = 0
        counts = {k: 0 for k in KINDS}
        what = {}
        ruled = {r: 0 for r in explain}
        firsts = {}
        recent = deque(maxlen=context)
        first, after = None, []
        while a is not None or b is not None:
            ca = a.n - ba if a is not None else None
            cb = b.n - bb if b is not None else None
            if limit is not None and min(x for x in (ca, cb) if x is not None) >= limit:
                break
            if a is None or b is None:
                break                       # one trace ended: the rest isn't compared
            reach = min(ca, cb) + 1         # (the clocks from the start compared so far)
            if ca == cb:
                pair, d = (a, b), kind(a, b)
                a, b = next(ia, None), next(ib, None)
            elif ca < cb:
                pair, d = (a, None), ('missing', 'only in A')
                a = next(ia, None)
            else:
                pair, d = (None, b), ('missing', 'only in B')
                b = next(ib, None)
            n += 1
            name = None
            if d is not None and pair[0] is not None and pair[1] is not None:
                name = next((r for r in explain if RULES[r](pair[0], pair[1], ctx)), None)
            if d is None:
                same += 1
            elif name is not None:
                ruled[name] += 1
                firsts.setdefault(name, (pair, d, n))
            else:
                counts[d[0]] += 1
                what[d] = what.get(d, 0) + 1
                firsts.setdefault(d, (pair, d, n))
                if first is None:
                    first = (list(recent), pair, d, n)
            mark = ' ' if d is None else '~' if name is not None else '>'
            if first is not None and first[3] != n and len(after) < context:
                after.append((pair, mark, d))
            recent.append((pair, mark, d))
        rest = {}
        for name, r, it in (('A', a, ia), ('B', b, ib)):
            k = 0 if r is None else 1 + sum(1 for _ in it)
            if k and limit is None:
                rest[name] = k
        cut = [name for name, r in (('A', ra), ('B', rb)) if not r.complete and limit is None]
        short = limit is not None and reach < limit
        ended = [name for name, r in (('A', a), ('B', b)) if r is None]
    diffs = sum(counts.values())
    out(f'compared: {n} clocks' + (f' (--limit {limit})' if limit is not None else '')
        + f': {same} the same, {diffs} differ'
        + (' (' + ', '.join(f'{k} {counts[k]}' for k in KINDS if counts[k]) + ')' if diffs else '')
        + ''.join(f'; {r}: {k} explained' for r, k in ruled.items()))
    for (k, w), c in sorted(what.items()):
        out(f'    {k}: {w}: {c}')
    if short:
        out(f'--limit {limit}: only the first {reach} clocks compared: '
            f'{" and ".join(ended) or "the traces"} ended there')
    for name, k in rest.items():
        out(f'{name} goes on for {k} records more: not compared')
    for name in cut:
        out(f'{name} has no end mark: cut short')
    for f in flags:
        out(f)

    def line(pair, mark, d):
        return (f'  {mark} {show(pair[0])} | {show(pair[1])}'
                + (f'  {d[0]}: {d[1]}' if d is not None else ''))
    if first is not None:
        before, pair, d, _ = first
        out(f'the first difference ({d[0]}: {d[1]}), {context} clocks around it (A | B; > differs, ~ explained):')
        for p, m, dd in before:
            out(line(p, m, dd))
        out(line(pair, '>', d))
        for p, m, dd in after:
            out(line(p, m, dd))
    for k, (pair, d, at) in firsts.items():
        if first is None or at != first[3]:
            out(f'the first {k} ({d[0]}: {d[1]}):' if k in ruled else f'the first {d[0]}: {d[1]}:')
            out(line(pair, '~' if k in ruled else '>', d))
    return 1 if diffs or flags or rest or cut or short else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('a')
    ap.add_argument('b')
    ap.add_argument('--align', choices=['clock', 'cpu'], default='clock')
    ap.add_argument('--from', dest='frm', metavar='AN:BN')
    ap.add_argument('--context', type=int, default=20)
    ap.add_argument('--explain', default='')
    ap.add_argument('--readdata', default='')
    ap.add_argument('--limit', type=int)
    a = ap.parse_args(argv)
    explain = [r for r in a.explain.split(',') if r]
    bad = [r for r in explain if r not in RULES]
    if bad:
        ap.error(f'--explain: {", ".join(bad)}: not one of {", ".join(RULES)}')
    readdata = [(int(lo, 16), int(hi or lo, 16))
                for lo, _, hi in (rng.partition('-') for rng in a.readdata.split(',') if rng)]
    try:
        align = tuple(int(x) for x in a.frm.split(':')) if a.frm else a.align
        return compare(a.a, a.b, align, a.context, explain, readdata, a.limit)
    except (ValueError, OSError) as e:
        print(f'cyclecompare: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
