#!/usr/bin/env python3
"""The cycle layer's checks: sim.py --cycles and tools/cycles.py.

  python tools/cyclestest.py                every check
  python tools/cyclestest.py cyc-opcodes    only these

cyc-opcodes: every documented 6502 opcode, in each of its addressing modes,
run alone (one instruction in RAM, on sim.py's Atari, through
cycles.CycleMPU as sim.py --cycles runs it), gives the bus cycles of the
published cycle-by-cycle table, in order: each cycle's address and R/W,
the dummy reads and writes in place. The table: "Documentation for the
NMOS 65xx/85xx Instruction Set" (64doc, also 6502_cpu.txt) by John West
and Marko Makela, revision 1.8 of 1994-06-03, its part "6510 Instruction
Timing" (https://www.nesdev.org/6502_cpu.txt). expect() is its tables, row
by row, made concrete for each case. The cases: a page crossed and not
(abs,X, abs,Y, (zp),Y: a read pays a cycle only when it crosses; a write
and a read-modify-write always read the unfixed address first), the zero
page's wrap (zp,X, zp,Y, and (zp,X)'s and (zp),Y's pointer at $FF), JMP
($xxFF), and a branch not taken, taken, and taken across a page forwards
and backwards. For each case it also checks:
  - the data: a read gives the byte that was there, a write the byte
    py65's own 6502 leaves there (a read-modify-write first writes back
    the byte it read);
  - n: the clock, one a cycle, from where the CPU's count stood, and the
    count after it;
  - the instruction's work: the registers, the flags, PC and RAM after it
    as py65's own 6502 (sim.py without --cycles) leaves them, in as many
    cycles as py65 counts (but DEC abs: PY65_COUNT);
  - cycles.ACCESS: its kinds for the opcode, its conditions taken as the
    case meets them, are the table's rows;
  - the opcode list: cycles.OPS is py65's documented opcodes, 151, with
    the same mnemonic and mode.
cyc-selects: cycles.selects(), the cartridge's select lines, as each
machine decodes the address (the 400/800 Service Manual's Tables 4-2 and
4-3: S4 and S5 by address alone; an XL/XE's MMU gives them only with RD4
or RD5 high).
cyc-run: sim.py --cycles on a small loop: every line of its output as
sim.py gives it without --cycles (the same instructions in the same time:
the cycles are py65's count), and its cycles: line, with a bus cycle for
every clock (no WSYNC in the loop) and its reads and writes adding up.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
sys.path.insert(0, str(TOOLS))
import sim   # noqa: E402
from py65.devices.mpu6502 import MPU   # noqa: E402

PC0 = 0x2000            # where an instruction runs (RAM)
N0 = 1000               # the CPU's cycle count before it
REGS = {'a': 0x5A, 'x': 0x05, 'y': 0x07, 'sp': 0xF0, 'p': 0x31}   # (U, B and C set)
READS = {'ADC', 'AND', 'BIT', 'CMP', 'CPX', 'CPY', 'EOR', 'LDA', 'LDX', 'LDY', 'ORA', 'SBC'}
WRITES = {'STA', 'STX', 'STY'}
RMWS = {'ASL', 'DEC', 'INC', 'LSR', 'ROL', 'ROR'}
BRANCH = {'BPL': (0x80, 0), 'BMI': (0x80, 1), 'BVC': (0x40, 0), 'BVS': (0x40, 1),
          'BCC': (0x01, 0), 'BCS': (0x01, 1), 'BNE': (0x02, 0), 'BEQ': (0x02, 1)}
# py65's own count where it isn't the table's: py65 1.2.0 declares DEC abs
# ($CE) 3 cycles (mpu6502.py, inst_0xce's cycles=3), where 64doc's
# read-modify-write absolute rows, and the 6502, take 6. sim.py without
# --cycles keeps py65's count (its runs unchanged); --cycles runs the 6.
PY65_COUNT = {0xCE: 3}


def documented():
    """{opcode: (mnemonic, mode)}: py65's 6502, its documented opcodes."""
    return {op: nm for op, nm in enumerate(MPU.disassemble) if nm[0] != '???'}


def variants(name, mode):
    """[(label, pc, operand bytes, register changes, RAM pokes)] for one
    opcode: its cases (the module's docstring)."""
    one = [('', PC0, [], {}, {})]
    if name in BRANCH:
        flag, level = BRANCH[name]
        no = REGS['p'] & ~flag | (0 if level else flag)
        yes = REGS['p'] & ~flag | (flag if level else 0)
        return [('not taken', PC0, [0x10], {'p': no}, {}),
                ('taken', PC0, [0x10], {'p': yes}, {}),
                ('taken across a page', 0x20FC, [0x10], {'p': yes}, {}),
                ('taken back across a page', 0x2100, [0xF0], {'p': yes}, {})]
    if name == 'RTS':
        return [('', PC0, [], {}, {0x1F1: 0x55, 0x1F2: 0x34})]
    if name == 'RTI':
        return [('', PC0, [], {}, {0x1F1: 0xC3, 0x1F2: 0x56, 0x1F3: 0x34})]
    if name in ('PLA', 'PLP'):
        return [('', PC0, [], {}, {0x1F1: 0x81})]
    if mode in ('imp', 'acc'):
        return one
    if mode == 'imm':
        return [('', PC0, [0xC3], {}, {})]
    if mode == 'zpg':
        return [('', PC0, [0x80], {}, {})]
    if mode in ('zpx', 'zpy'):
        r = mode[2]
        return [('', PC0, [0x80], {r: 0x05}, {}),
                ('wrapping in page 0', PC0, [0xF0], {r: 0x20}, {})]
    if mode == 'abs':
        return [('', PC0, [0x56, 0x34], {}, {})]
    if mode in ('abx', 'aby'):
        r = mode[2]
        return [('', PC0, [0x10, 0x34], {r: 0x05}, {}),
                ('across a page', PC0, [0xF0, 0x34], {r: 0x20}, {})]
    if mode == 'ind':
        return [('', PC0, [0x10, 0x34], {}, {0x3410: 0x56, 0x3411: 0x34}),
                ('at $xxFF', PC0, [0xFF, 0x34], {}, {0x34FF: 0x56, 0x3400: 0x34, 0x3500: 0x77})]
    if mode == 'inx':
        return [('', PC0, [0x80], {'x': 0x05}, {0x85: 0x56, 0x86: 0x34}),
                ('pointer at $FF', PC0, [0xF0], {'x': 0x0F}, {0xFF: 0x56, 0x00: 0x34})]
    if mode == 'iny':
        return [('', PC0, [0x80], {'y': 0x05}, {0x80: 0x10, 0x81: 0x34}),
                ('across a page', PC0, [0x80], {'y': 0x20}, {0x80: 0xF0, 0x81: 0x34}),
                ('pointer at $FF', PC0, [0xFF], {'y': 0x05}, {0xFF: 0x10, 0x00: 0x34})]
    raise ValueError(f'{name} {mode}: no cases')


def expect(name, mode, pc, mem, r):
    """64doc's rows for this instruction, made concrete: ([(address, R/W,
    kind)], a page crossed, the branch taken). kind is the row's name in
    cycles.ACCESS (R/W apart), a '*' a dummy: its data not used."""
    out = [(pc, 'R', 'op')]                 # 1  PC  R  fetch opcode, increment PC
    b1, b2 = mem[pc + 1], mem[pc + 2]
    s = 0x100 + r['sp']
    crossed = taken = False

    def add(a, rw, kind):
        out.append((a & 0xFFFF, rw, kind))

    def tail(ea):
        # the read, read-modify-write and write instructions' last rows:
        # R address (read from effective address); RMW: R, then W (write
        # the value back ... and do the operation on it), W (write the new
        # value); W address (write register to effective address)
        if name in READS:
            add(ea, 'R', 'ea')
        elif name in RMWS:
            add(ea, 'R', 'ea')
            add(ea, 'W', 'ea*')
            add(ea, 'W', 'ea')
        else:
            assert name in WRITES, name
            add(ea, 'W', 'ea')

    def indexed(base, i):
        # absolute indexed and indirect indexed: address+I* (the high byte
        # may be invalid, smaller by $100) read and the high byte fixed;
        # then the re-read (reads: only if the page was crossed) or the
        # read-modify-write's rows, or the write
        nonlocal crossed
        ea = (base + i) & 0xFFFF
        crossed = bool((base ^ ea) & 0xFF00)
        if crossed or name not in READS:
            add(base & 0xFF00 | ea & 0xFF, 'R', 'fix*')
        tail(ea)

    if name == 'BRK':
        add(pc + 1, 'R', 'pc*')             # 2  PC  R  read next instruction byte (and throw it away), increment PC
        add(s, 'W', 'stk')                  # 3  $0100,S  W  push PCH on stack (with B flag set), decrement S
        add(s - 1, 'W', 'stk')              # 4  $0100,S  W  push PCL on stack, decrement S
        add(s - 2, 'W', 'stk')              # 5  $0100,S  W  push P on stack, decrement S
        add(0xFFFE, 'R', 'vec')             # 6  $FFFE  R  fetch PCL
        add(0xFFFF, 'R', 'vec+1')           # 7  $FFFF  R  fetch PCH
    elif name == 'RTI':
        add(pc + 1, 'R', 'pc*')             # 2  PC  R  read next instruction byte (and throw it away)
        add(s, 'R', 'stk*')                 # 3  $0100,S  R  increment S
        add(s + 1, 'R', 'stk')              # 4  $0100,S  R  pull P from stack, increment S
        add(s + 2, 'R', 'stk')              # 5  $0100,S  R  pull PCL from stack, increment S
        add(s + 3, 'R', 'stk')              # 6  $0100,S  R  pull PCH from stack
    elif name == 'RTS':
        add(pc + 1, 'R', 'pc*')             # 2  PC  R  read next instruction byte (and throw it away)
        add(s, 'R', 'stk*')                 # 3  $0100,S  R  increment S
        add(s + 1, 'R', 'stk')              # 4  $0100,S  R  pull PCL from stack, increment S
        add(s + 2, 'R', 'stk')              # 5  $0100,S  R  pull PCH from stack
        add(mem[s + 1] | mem[s + 2] << 8, 'R', 'ret*')   # 6  PC  R  increment PC
    elif name in ('PHA', 'PHP'):
        add(pc + 1, 'R', 'pc*')             # 2  PC  R  read next instruction byte (and throw it away)
        add(s, 'W', 'stk')                  # 3  $0100,S  W  push register on stack, decrement S
    elif name in ('PLA', 'PLP'):
        add(pc + 1, 'R', 'pc*')             # 2  PC  R  read next instruction byte (and throw it away)
        add(s, 'R', 'stk*')                 # 3  $0100,S  R  increment S
        add(s + 1, 'R', 'stk')              # 4  $0100,S  R  pull register from stack
    elif name == 'JSR':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch low address byte, increment PC
        add(s, 'R', 'stk*')                 # 3  $0100,S  R  internal operation (predecrement S?)
        add(s, 'W', 'stk')                  # 4  $0100,S  W  push PCH on stack, decrement S
        add(s - 1, 'W', 'stk')              # 5  $0100,S  W  push PCL on stack, decrement S
        add(pc + 2, 'R', 'pc')              # 6  PC  R  copy low address byte to PCL, fetch high address byte to PCH
    elif name in BRANCH:
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch operand, increment PC
        flag, level = BRANCH[name]
        taken = bool(r['p'] & flag) == bool(level)
        if taken:
            nxt = pc + 2
            to = (nxt + (b1 ^ 0x80) - 0x80) & 0xFFFF
            add(nxt, 'R', 'pc*')            # 3  PC  R  fetch opcode of next instruction; taken: add operand to PCL
            crossed = bool((nxt ^ to) & 0xFF00)
            if crossed:
                add(nxt & 0xFF00 | to & 0xFF, 'R', 'br*')   # 4+  PC*  R  fix PCH (the high byte may be invalid)
            # (5!, and 4+ without a page crossed: the next instruction's own opcode fetch)
    elif mode in ('imp', 'acc'):
        add(pc + 1, 'R', 'pc*')             # 2  PC  R  read next instruction byte (and throw it away)
    elif mode == 'imm':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch value, increment PC
    elif name == 'JMP' and mode == 'abs':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch low address byte, increment PC
        add(pc + 2, 'R', 'pc')              # 3  PC  R  copy low address byte to PCL, fetch high address byte to PCH
    elif mode == 'ind':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch pointer address low, increment PC
        add(pc + 2, 'R', 'pc')              # 3  PC  R  fetch pointer address high, increment PC
        ptr = b1 | b2 << 8
        add(ptr, 'R', 'ind')                # 4  pointer  R  fetch low address to latch
        add(ptr & 0xFF00 | (ptr + 1) & 0xFF, 'R', 'ind+1')   # 5  pointer+1*  R  fetch PCH (in the same page)
    elif mode == 'zpg':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch address, increment PC
        tail(b1)                            # 3+ address
    elif mode in ('zpx', 'zpy'):
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch address, increment PC
        add(b1, 'R', 'zp*')                 # 3  address  R  read from address, add index register to it
        tail((b1 + r[mode[2]]) & 0xFF)      # 4+ address+I* (always in page 0)
    elif mode == 'abs':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch low byte of address, increment PC
        add(pc + 2, 'R', 'pc')              # 3  PC  R  fetch high byte of address, increment PC
        tail(b1 | b2 << 8)                  # 4+ address
    elif mode in ('abx', 'aby'):
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch low byte of address, increment PC
        add(pc + 2, 'R', 'pc')              # 3  PC  R  fetch high byte of address, add index register to low address byte
        indexed(b1 | b2 << 8, r[mode[2]])   # 4  address+I*  R ...
    elif mode == 'inx':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch pointer address, increment PC
        add(b1, 'R', 'zp*')                 # 3  pointer  R  read from the address, add X to it
        p = (b1 + r['x']) & 0xFF
        add(p, 'R', 'ptr')                  # 4  pointer+X  R  fetch effective address low
        add((p + 1) & 0xFF, 'R', 'ptr+1')   # 5  pointer+X+1  R  fetch effective address high (in page 0)
        tail(mem[p] | mem[(p + 1) & 0xFF] << 8)   # 6  address
    elif mode == 'iny':
        add(pc + 1, 'R', 'pc')              # 2  PC  R  fetch pointer address, increment PC
        add(b1, 'R', 'ptr')                 # 3  pointer  R  fetch effective address low, increment pointer
        add((b1 + 1) & 0xFF, 'R', 'ptr+1')  # 4  pointer+1  R  fetch effective address high, add Y to low byte
        indexed(mem[b1] | mem[(b1 + 1) & 0xFF] << 8, r['y'])   # 5  address+Y*  R ...
    else:
        raise ValueError(f'{name} {mode}: not in the table')
    return out, crossed, taken


def resolve(kinds, crossed, taken):
    """cycles.ACCESS's kinds for one opcode, with only the cycles this case
    has: ' +x' a page crossed, ' +t' the branch taken, ' +tx' both."""
    out = []
    for k in kinds:
        k, _, when = k.partition(' +')
        if (when == 'x' and not crossed or when == 't' and not taken
                or when == 'tx' and not (taken and crossed)):
            continue
        out.append(k)
    return out


def machine(op, pc, operand, r, pokes, cyc):
    """sim.py's Atari, 48K, RAM full of a pattern, the instruction at pc;
    its CPU py65's (cyc None) or the cycle layer's, its cycles into cyc."""
    import cycles
    hw = sim.Atari(0xC000, None, False, False, False, [])
    hw.ram[:0xC000] = bytes((i * 7 + 3) & 0xFF for i in range(0xC000))
    hw.ram[pc:pc + 1 + len(operand)] = bytes([op, *operand])
    for a, v in pokes.items():
        hw.ram[a] = v
    if cyc is None:
        mpu = MPU(memory=hw, pc=pc)
    else:
        hw.cycle_sink = cyc.append
        mpu = cycles.CycleMPU(memory=hw, pc=pc)
    hw.mpu = mpu
    mpu.a, mpu.x, mpu.y, mpu.sp, mpu.p = r['a'], r['x'], r['y'], r['sp'], r['p']
    mpu.processorCycles = N0
    return hw, mpu


def check_opcodes():
    import cycles
    bad = []
    ours = {op: tuple(v) for op, v in cycles.OPS.items()}
    if ours != documented():
        bad.append(f'cycles.OPS is not py65\'s documented opcodes: {len(ours)} against 151, '
                   f'differing at {sorted(set(ours.items()) ^ set(documented().items()))[:8]}')
    if set(cycles.ACCESS) != set(documented()):
        bad.append(f'cycles.ACCESS has {len(cycles.ACCESS)} opcodes, not py65\'s 151 documented ones')
    ncase = 0
    for op, (name, mode) in sorted(documented().items()):
        for label, pc, operand, regs, pokes in variants(name, mode):
            ncase += 1
            r = {**REGS, **regs}
            what = f'${op:02X} {name} {mode}' + (f', {label}' if label else '')
            got = []
            hw, mpu = machine(op, pc, operand, r, pokes, got)
            before = bytes(hw.ram)
            want, crossed, taken = expect(name, mode, pc, before, r)
            mpu.step()
            hw0, mpu0 = machine(op, pc, operand, r, pokes, None)
            mpu0.step()
            after = bytes(hw0.ram)
            have = [(c.addr, 'R' if c.rw else 'W') for c in got]
            if have != [(a, rw) for a, rw, _ in want]:
                bad.append(f'{what}: the cycles {fmt(have)}, the table {fmt([w[:2] for w in want])}')
                continue
            for i, ((a, rw, kind), c) in enumerate(zip(want, got)):
                v = (before[a] if a < 0xC000 else hw0[a]) if rw == 'R' or kind == 'ea*' else after[a]
                if c.data != v:
                    bad.append(f'{what}: cycle {i + 1} ({rw} ${a:04X}, {kind}) data ${c.data:02X}, not ${v:02X}')
                    break
            if [c.n for c in got] != list(range(N0, N0 + len(got))) or mpu.processorCycles != N0 + len(got):
                bad.append(f'{what}: n {[c.n for c in got]}, the count after it {mpu.processorCycles}')
            if any(c.who != 'cpu' for c in got):
                bad.append(f'{what}: who {sorted({c.who for c in got})}, not cpu')
            if mpu0.processorCycles - N0 != PY65_COUNT.get(op, len(got)):
                bad.append(f'{what}: {len(got)} cycles, py65 counts {mpu0.processorCycles - N0}')
            state = lambda m: (m.a, m.x, m.y, m.sp, m.p, m.pc)
            if state(mpu) != state(mpu0) or bytes(hw.ram) != after:
                bad.append(f'{what}: A X Y S P PC {fmt_state(state(mpu))} and RAM'
                           f'{" changed" if bytes(hw.ram) != after else ""}, py65 {fmt_state(state(mpu0))}')
            acc = resolve(cycles.ACCESS.get(op, []), crossed, taken)
            if acc != [f'{rw} {kind}' for _, rw, kind in want]:
                bad.append(f'{what}: cycles.ACCESS {acc}, the table {[f"{rw} {k}" for _, rw, k in want]}')
    for b in bad[:30]:
        print('  ' + b)
    return not bad, f'{len(bad)} of {ncase} cases differ' if bad else f'{ncase} cases'


def fmt(cyc):
    return ' '.join(f'{rw}${a:04X}' for a, rw in cyc)


def fmt_state(s):
    return ' '.join(f'${v:02X}' for v in s[:5]) + f' ${s[5]:04X}'


def check_selects():
    import cycles
    T, F = True, False
    want = [   # (address, machine, RD4/RD5 given, (S4, S5, CCTL))
        (0x0000, 'ras', {}, (F, F, F)), (0x7FFF, 'ras', {}, (F, F, F)),
        (0x8000, 'ras', {}, (T, F, F)), (0x9FFF, 'ras', {}, (T, F, F)),
        (0xA000, 'ras', {}, (F, T, F)), (0xBFFF, 'ras', {}, (F, T, F)),
        (0xC000, 'ras', {}, (F, F, F)), (0xD4FF, 'ras', {}, (F, F, F)),
        (0xD500, 'ras', {}, (F, F, T)), (0xD5FF, 'ras', {}, (F, F, T)),
        (0xD600, 'ras', {}, (F, F, F)), (0xFFFF, 'ras', {}, (F, F, F)),
        # the 400/800: by address alone, whatever RD4 and RD5 say
        (0x8000, 'ras', {'rd4': F}, (T, F, F)), (0xA000, 'ras', {'rd5': F}, (F, T, F)),
        # an XL/XE: the MMU, only with RD4 or RD5 high (a cartridge there)
        (0x8000, 'xl', {}, (T, F, F)), (0xA000, 'xl', {}, (F, T, F)),
        (0x8000, 'xl', {'rd4': F}, (F, F, F)), (0xA000, 'xl', {'rd5': F}, (F, F, F)),
        (0xA000, 'xl', {'rd4': F}, (F, T, F)), (0x9FFF, 'xl', {'rd5': F}, (T, F, F)),
        (0xD500, 'xl', {'rd4': F, 'rd5': F}, (F, F, T)), (0xD5FF, 'xl', {}, (F, F, T)),
    ]
    bad = [f'${a:04X} {m} {kw}: {cycles.selects(a, m, **kw)}, not {s}'
           for a, m, kw, s in want if tuple(cycles.selects(a, m, **kw)) != s]
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} of {len(want)} differ' if bad else ''


# A loop for cyc-run, at $2006 (a boot image's load + 6): INC zp, LDA abs,X,
# STA abs,X, INX, BNE back, then JMP to the start
LOOP = bytes([0xA2, 0x00,               # $2006 LDX #$00
              0xE6, 0x80,               # $2008 INC $80
              0xBD, 0x00, 0x30,         # $200A LDA $3000,X
              0x9D, 0x00, 0x31,         # $200D STA $3100,X
              0xE8,                     # $2010 INX
              0xD0, 0xF5,               # $2011 BNE $2008
              0x4C, 0x06, 0x20])        # $2013 JMP $2006


def check_run():
    with tempfile.TemporaryDirectory() as d:
        img = Path(d) / 'loop.bin'
        img.write_bytes(bytes([0, 1, 0x00, 0x20, 0, 0]) + LOOP)   # (sim.py runs a raw image at load + 6)
        run = lambda *x: subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(img),
                                         '--until', '0.05', *x],
                                        capture_output=True, text=True, timeout=600)
        plain, cyc = run(), run('--cycles')
    if plain.returncode or cyc.returncode:
        return False, f'sim.py exit {plain.returncode}, with --cycles {cyc.returncode}: {cyc.stderr.strip()[-300:]}'
    if any(ln.startswith('cycles:') for ln in plain.stdout.splitlines()):
        return False, 'a cycles: line without --cycles'
    lines = cyc.stdout.splitlines()
    tally = [ln for ln in lines if ln.startswith('cycles:')]
    if len(tally) != 1:
        return False, f'{len(tally)} cycles: lines with --cycles'
    if [ln for ln in lines if not ln.startswith('cycles:')] != plain.stdout.splitlines():
        return False, 'with --cycles the other lines differ'
    m = re.match(r'cycles: (\d+) bus cycles, clock (\d+) to (\d+): (\d+) reads, (\d+) writes; cpu (\d+)$',
                 tally[0])
    if not m:
        return False, f'not the cycles: line: {tally[0]}'
    total, first, last, reads, writes, cpu = map(int, m.groups())
    ok = total > 80_000 and total == last - first + 1 == reads + writes == cpu and first == 0   # (0.05 s: 89,600 clocks)
    return ok, tally[0]


CHECKS = {'cyc-opcodes': check_opcodes, 'cyc-selects': check_selects, 'cyc-run': check_run}


def main():
    names = sys.argv[1:] or list(CHECKS)
    for n in names:
        if n not in CHECKS:
            sys.exit(f'{n}: no such check ({", ".join(CHECKS)})')
    bad = 0
    for n in names:
        try:
            ok, why = CHECKS[n]()
        except Exception as e:            # (a check that can't run fails)
            ok, why = False, f'{type(e).__name__}: {e}'
        print(f'{n}: {"PASS" if ok else "FAIL"}' + (f' ({why})' if why else ''))
        sys.stdout.flush()
        bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
