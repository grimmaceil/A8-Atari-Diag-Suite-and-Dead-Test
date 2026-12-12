"""The cycle layer (sim.py --cycles): the 6502's bus, cycle by cycle.

The co-sim with the purple-Pico cartridge (docs/superpowers/specs/
2026-12-12-atari-pico-cosim-design.md) needs every bus cycle the Atari
makes, in order, as the cartridge sees it. This module has:

  Cycle      one bus cycle: (n, addr, rw, data, who). n is the clock, the
             cycle's count from power-on (the CPU's processorCycles); addr
             the full address; rw 1 a read (the R/W line high), 0 a write;
             data the byte written, or the byte the bus carried on a read;
             who 'cpu' (the 6502), 'dma' (ANTIC) or 'idle' (nothing: the
             reset hold). Only 'cpu' comes yet: ANTIC, WSYNC's halt, the
             interrupts and the reset are the plan's Task 2.
  selects()  the cartridge's select lines for an address, as the machine
             decodes them.
  OPS        the documented opcodes: {opcode: (mnemonic, mode)}, py65's
             mode names.
  ACCESS     {opcode: [kind, ...]}: each documented opcode's bus cycles, in
             order, from the published table (below).
  CycleMPU   py65's 6502 with every access a bus cycle, the dummy reads and
             writes in place, handed one by one to the machine's
             cycle_sink (sim.py's Atari: hw.cycle_sink).
  Tally      a cycle_sink that counts (sim.py --cycles prints its line).

The table: "Documentation for the NMOS 65xx/85xx Instruction Set" (64doc,
also 6502_cpu.txt) by John West and Marko Makela, revision 1.8 of
1994-06-03, its part "6510 Instruction Timing"
(https://www.nesdev.org/6502_cpu.txt). tools/cyclestest.py's cyc-opcodes
checks every opcode against it, cycle by cycle.

ACCESS's kinds: R or W, then where the address comes from; a '*' marks a
dummy, a cycle whose data the instruction doesn't use:
  op       PC: the opcode (PC + 1)
  pc       PC: an instruction byte: the operand, an address's or a
           pointer's byte, a branch's offset (PC + 1)
  pc*      PC: the next byte, read and thrown away: the implied and
           accumulator modes and the stack's instructions (PC stays; BRK
           steps over it), and a taken branch's next instruction in line
  stk*     $0100+S, read and thrown away, S not moved
  stk      $0100+S: a pull (S + 1 first) or a push (S - 1 after)
  zp*      the zero-page operand itself, read and thrown away while the
           index is added (zp,X; zp,Y; (zp,X))
  ptr      the zero-page pointer, the effective address's low byte: the
           operand + X for (zp,X), the operand for (zp),Y
  ptr+1    the pointer + 1, wrapping in page 0: its high byte
  ind      JMP (ind)'s pointer: the new PC's low byte
  ind+1    the pointer + 1 in the pointer's page (its low byte wraps, the
           page doesn't): the new PC's high byte
  fix*     the effective address before the index's carry fixes its high
           byte (the base's high byte, the indexed low byte), read and
           thrown away (abs,X; abs,Y; (zp),Y)
  ea       the effective address: the read, or the write
  ea*      the effective address: a read-modify-write's first write, the
           byte as it was read
  ret*     RTS: the address pulled, read and thrown away (PC is it + 1)
  br*      a taken branch across a page: the old page with the target's
           low byte, thrown away
  vec      $FFFE: BRK's new PC, its low byte; vec+1 $FFFF, its high byte
and a condition, when the cycle isn't always there: ' +x' only when the
index carries into the high byte (a page crossed), ' +t' only when the
branch is taken, ' +tx' only when it is taken across a page.
"""
from collections import namedtuple

from py65.devices.mpu6502 import MPU

Cycle = namedtuple('Cycle', 'n addr rw data who')


def selects(addr, machine, rd4=True, rd5=True):
    """(S4, S5, CCTL), True where the line is asserted (each is active
    low), for a bus cycle at addr on machine 'ras' (a 400/800) or 'xl'
    (an XL/XE). The 400/800 decodes them from the address alone: S4
    $8000-$9FFF and S5 $A000-$BFFF are outputs of the memory map decoder
    Z103 (A13-A15; the 400/800 System Service Manual's Table 4-2, the
    400's board, by which it describes the 800's), whatever RD4 and RD5
    say; CCTL, $D500-$D5FF, is the I/O decoder's Y5, "External Select"
    (Table 4-3).
    An XL/XE's MMU gives S4 only while the cartridge holds RD4 high, and
    S5 only with RD5 high (the project's reading, and the MiSTer core's
    model: docs/design/atari-rom-sockets.md's Sources); CCTL by address.
    rd4 and rd5 default to high: by address alone."""
    s4 = 0x8000 <= addr < 0xA000
    s5 = 0xA000 <= addr < 0xC000
    if machine == 'xl':
        s4, s5 = s4 and rd4, s5 and rd5
    elif machine != 'ras':
        raise ValueError(f"machine {machine!r}: 'ras' (400/800) or 'xl' (XL/XE)")
    return s4, s5, addr & 0xFF00 == 0xD500


# The documented opcodes, by mnemonic: mode and opcode (hex), py65's mode
# names: imp implied, acc accumulator, imm immediate, zpg zero page, zpx
# and zpy zero page indexed, abs absolute, abx and aby absolute indexed,
# ind JMP's indirect, inx (zp,X), iny (zp),Y, rel a branch
_OPS = """
ADC imm 69 zpg 65 zpx 75 abs 6D abx 7D aby 79 inx 61 iny 71
AND imm 29 zpg 25 zpx 35 abs 2D abx 3D aby 39 inx 21 iny 31
ASL acc 0A zpg 06 zpx 16 abs 0E abx 1E
BCC rel 90
BCS rel B0
BEQ rel F0
BIT zpg 24 abs 2C
BMI rel 30
BNE rel D0
BPL rel 10
BRK imp 00
BVC rel 50
BVS rel 70
CLC imp 18
CLD imp D8
CLI imp 58
CLV imp B8
CMP imm C9 zpg C5 zpx D5 abs CD abx DD aby D9 inx C1 iny D1
CPX imm E0 zpg E4 abs EC
CPY imm C0 zpg C4 abs CC
DEC zpg C6 zpx D6 abs CE abx DE
DEX imp CA
DEY imp 88
EOR imm 49 zpg 45 zpx 55 abs 4D abx 5D aby 59 inx 41 iny 51
INC zpg E6 zpx F6 abs EE abx FE
INX imp E8
INY imp C8
JMP abs 4C ind 6C
JSR abs 20
LDA imm A9 zpg A5 zpx B5 abs AD abx BD aby B9 inx A1 iny B1
LDX imm A2 zpg A6 zpy B6 abs AE aby BE
LDY imm A0 zpg A4 zpx B4 abs AC abx BC
LSR acc 4A zpg 46 zpx 56 abs 4E abx 5E
NOP imp EA
ORA imm 09 zpg 05 zpx 15 abs 0D abx 1D aby 19 inx 01 iny 11
PHA imp 48
PHP imp 08
PLA imp 68
PLP imp 28
ROL acc 2A zpg 26 zpx 36 abs 2E abx 3E
ROR acc 6A zpg 66 zpx 76 abs 6E abx 7E
RTI imp 40
RTS imp 60
SBC imm E9 zpg E5 zpx F5 abs ED abx FD aby F9 inx E1 iny F1
SEC imp 38
SED imp F8
SEI imp 78
STA zpg 85 zpx 95 abs 8D abx 9D aby 99 inx 81 iny 91
STX zpg 86 zpy 96 abs 8E
STY zpg 84 zpx 94 abs 8C
TAX imp AA
TAY imp A8
TSX imp BA
TXA imp 8A
TXS imp 9A
TYA imp 98
"""
OPS = {int(w[i + 1], 16): (w[0], w[i]) for w in (ln.split() for ln in _OPS.strip().splitlines())
       for i in range(1, len(w), 2)}

# 64doc's tables. The instructions with their own (its "Instructions
# accessing the stack", JMP, the branches):
_OWN = {
    'BRK': ['R op', 'R pc*', 'W stk', 'W stk', 'W stk', 'R vec', 'R vec+1'],
    'RTI': ['R op', 'R pc*', 'R stk*', 'R stk', 'R stk', 'R stk'],
    'RTS': ['R op', 'R pc*', 'R stk*', 'R stk', 'R stk', 'R ret*'],
    'PHA': ['R op', 'R pc*', 'W stk'],
    'PHP': ['R op', 'R pc*', 'W stk'],
    'PLA': ['R op', 'R pc*', 'R stk*', 'R stk'],
    'PLP': ['R op', 'R pc*', 'R stk*', 'R stk'],
    'JSR': ['R op', 'R pc', 'R stk*', 'W stk', 'W stk', 'R pc'],
    ('JMP', 'abs'): ['R op', 'R pc', 'R pc'],
    ('JMP', 'ind'): ['R op', 'R pc', 'R pc', 'R ind', 'R ind+1'],
}
_BRANCH = ['R op', 'R pc', 'R pc* +t', 'R br* +tx']     # "Relative addressing"
_IMPLIED = ['R op', 'R pc*']                            # "Accumulator or implied addressing"
# the rest by addressing mode, for the read (R), read-modify-write (M) and
# write (W) instructions
_BYMODE = {
    ('imm', 'R'): ['R op', 'R pc'],
    ('zpg', 'R'): ['R op', 'R pc', 'R ea'],
    ('zpg', 'M'): ['R op', 'R pc', 'R ea', 'W ea*', 'W ea'],
    ('zpg', 'W'): ['R op', 'R pc', 'W ea'],
    ('zpx', 'R'): ['R op', 'R pc', 'R zp*', 'R ea'],
    ('zpx', 'M'): ['R op', 'R pc', 'R zp*', 'R ea', 'W ea*', 'W ea'],
    ('zpx', 'W'): ['R op', 'R pc', 'R zp*', 'W ea'],
    ('abs', 'R'): ['R op', 'R pc', 'R pc', 'R ea'],
    ('abs', 'M'): ['R op', 'R pc', 'R pc', 'R ea', 'W ea*', 'W ea'],
    ('abs', 'W'): ['R op', 'R pc', 'R pc', 'W ea'],
    ('abx', 'R'): ['R op', 'R pc', 'R pc', 'R fix* +x', 'R ea'],
    ('abx', 'M'): ['R op', 'R pc', 'R pc', 'R fix*', 'R ea', 'W ea*', 'W ea'],
    ('abx', 'W'): ['R op', 'R pc', 'R pc', 'R fix*', 'W ea'],
    ('inx', 'R'): ['R op', 'R pc', 'R zp*', 'R ptr', 'R ptr+1', 'R ea'],
    ('inx', 'W'): ['R op', 'R pc', 'R zp*', 'R ptr', 'R ptr+1', 'W ea'],
    ('iny', 'R'): ['R op', 'R pc', 'R ptr', 'R ptr+1', 'R fix* +x', 'R ea'],
    ('iny', 'W'): ['R op', 'R pc', 'R ptr', 'R ptr+1', 'R fix*', 'W ea'],
}
_BYMODE.update({('zpy', c): _BYMODE['zpx', c] for c in 'RW'})
_BYMODE.update({('aby', c): _BYMODE['abx', c] for c in 'RW'})
_CLASS = {**dict.fromkeys(('ADC', 'AND', 'BIT', 'CMP', 'CPX', 'CPY', 'EOR', 'LDA', 'LDX', 'LDY',
                           'ORA', 'SBC'), 'R'),
          **dict.fromkeys(('ASL', 'DEC', 'INC', 'LSR', 'ROL', 'ROR'), 'M'),
          **dict.fromkeys(('STA', 'STX', 'STY'), 'W')}


def _access(name, mode):
    if name in _OWN:
        return _OWN[name]
    if (name, mode) in _OWN:
        return _OWN[name, mode]
    if mode == 'rel':
        return _BRANCH
    if mode in ('imp', 'acc'):
        return _IMPLIED
    return _BYMODE[mode, _CLASS[name]]


ACCESS = {op: list(_access(name, mode)) for op, (name, mode) in OPS.items()}

# What CycleMPU.step() takes from ACCESS for each opcode (the overridden
# addressing modes, branches, JSR and RTS do the rest): the next byte read
# and thrown away after the opcode (DPC), and the stack's then (DSTK); a
# read-modify-write's first write (RMW); the unfixed address read even
# when no page is crossed (FIX: the writes and read-modify-writes)
DPC, DSTK, RMW, FIX = 1, 2, 4, 8
FLAGS = [0] * 256
for _op, _k in ACCESS.items():
    FLAGS[_op] = ((DPC if _k[1] == 'R pc*' else 0)
                  | (DSTK if _k[1:3] == ['R pc*', 'R stk*'] else 0)
                  | (RMW if 'W ea*' in _k else 0)
                  | (FIX if 'R fix*' in _k else 0))


class _Bus:
    """The 6502's side of the bus: each read or write is one bus cycle at
    the clock's count (the CPU's processorCycles, which it moves on by
    one), handed to the machine's cycle_sink after the machine has
    answered it (a WSYNC write moves the clock on first: its cycle keeps
    the count it began at)."""
    __slots__ = ('cpu', 'mem', 'last')

    def __init__(self, cpu, mem):
        self.cpu, self.mem, self.last = cpu, mem, 0

    def __getitem__(self, a):
        cpu = self.cpu
        n = cpu.processorCycles
        v = self.last = self.mem[a]
        cpu.processorCycles += 1
        self.mem.cycle_sink(Cycle(n, a, 1, v, 'cpu'))
        return v

    def __setitem__(self, a, v):
        if self.cpu.rmw:             # a read-modify-write: the byte read, written back first
            self._write(a, self.last)
        self._write(a, v)

    def _write(self, a, v):
        cpu = self.cpu
        n = cpu.processorCycles
        self.mem[a] = v
        cpu.processorCycles += 1
        self.mem.cycle_sink(Cycle(n, a, 0, v, 'cpu'))


class CycleMPU(MPU):
    """py65's 6502 (its instructions do the work) with its accesses made the
    bus cycles of ACCESS, in order: py65 reads and writes through _Bus, and
    the cycles it leaves out are added where the table has them (step()'s
    next byte and stack reads, the overridden addressing modes, branches,
    JSR and RTS). The clock moves by one a bus cycle, not by py65's count
    at the end (so DEC abs takes its 6, where py65 1.2.0 counts 3).

    memory is the machine (sim.py's Atari): it answers each access and
    takes each cycle in its cycle_sink. An opcode not in ACCESS (an
    undocumented one) runs as py65 runs it, a one-byte no-op: its opcode
    fetch is its only cycle. py65's irq() and nmi() are left as they are,
    not cycle by cycle (sim.py doesn't call them; the interrupts come
    with the plan's Task 2)."""
    instruct = list(MPU.instruct)

    def __init__(self, memory=None, pc=0x0000):
        self.rmw = self.fix = 0
        MPU.__init__(self, memory=_Bus(self, memory), pc=pc)

    def step(self):
        bus = self.memory
        op = bus[self.pc]                       # R op
        self.pc = (self.pc + 1) & 0xFFFF
        f = FLAGS[op]
        if f & DPC:
            bus[self.pc]                        # R pc*: the next byte, thrown away
            if f & DSTK:
                bus[0x100 + self.sp]            # R stk*
        self.rmw, self.fix = f & RMW, f & FIX
        self.instruct[op](self)
        self.rmw = 0                            # (a write outside an instruction is one write)
        self.pc &= 0xFFFF
        return self

    # the addressing modes with cycles py65 leaves out

    def ZeroPageXAddr(self):
        zp = self.ByteAt(self.pc)               # R pc
        self.memory[zp]                         # R zp*: read while X is added
        return (zp + self.x) & 0xFF

    def ZeroPageYAddr(self):
        zp = self.ByteAt(self.pc)
        self.memory[zp]                         # R zp*
        return (zp + self.y) & 0xFF

    def IndirectXAddr(self):
        zp = self.ByteAt(self.pc)               # R pc
        self.memory[zp]                         # R zp*
        p = (zp + self.x) & 0xFF
        return self.ByteAt(p) | self.ByteAt((p + 1) & 0xFF) << 8   # R ptr, R ptr+1

    def IndirectYAddr(self):
        zp = self.ByteAt(self.pc)               # R pc
        base = self.ByteAt(zp) | self.ByteAt((zp + 1) & 0xFF) << 8  # R ptr, R ptr+1
        return self._indexed(base, self.y)

    def AbsoluteXAddr(self):
        return self._indexed(self._word(), self.x)

    def AbsoluteYAddr(self):
        return self._indexed(self._word(), self.y)

    def _word(self):
        return self.ByteAt(self.pc) | self.ByteAt((self.pc + 1) & 0xFFFF) << 8   # R pc, R pc

    def _indexed(self, base, i):
        ea = (base + i) & 0xFFFF
        if self.fix or (base ^ ea) & 0xFF00:
            self.memory[base & 0xFF00 | ea & 0xFF]   # R fix*: before the carry fixes the high byte
        return ea

    # the branches: the offset read whether taken or not

    def opBCL(self, x):
        self._branch(not self.p & x)

    def opBST(self, x):
        self._branch(self.p & x)

    def _branch(self, taken):
        off = self.ByteAt(self.pc)              # R pc
        self.pc = (self.pc + 1) & 0xFFFF
        if taken:
            self.memory[self.pc]                # R pc* +t: the next instruction in line
            to = (self.pc + (off ^ 0x80) - 0x80) & 0xFFFF
            if (to ^ self.pc) & 0xFF00:
                self.memory[self.pc & 0xFF00 | to & 0xFF]   # R br* +tx: the old page
            self.pc = to

    def _jsr(self):
        lo = self.ByteAt(self.pc)               # R pc
        self.memory[0x100 + self.sp]            # R stk*
        self.pc = (self.pc + 1) & 0xFFFF
        self.stPushWord(self.pc)                # W stk, W stk: the high byte's address
        self.pc = lo | self.ByteAt(self.pc) << 8   # R pc

    def _rts(self):
        ret = self.stPopWord()                  # R stk, R stk (after step()'s R pc*, R stk*)
        self.memory[ret]                        # R ret*
        self.pc = (ret + 1) & 0xFFFF

    instruct[0x20] = _jsr
    instruct[0x60] = _rts


class Tally:
    """A cycle_sink that counts: the bus cycles, the clock's first and last,
    the reads and the writes, and the cycles by who. sim.py --cycles
    prints line() at the end."""

    def __init__(self):
        self.total = self.reads = 0
        self.first = self.last = None
        self.who = {}

    def __call__(self, c):
        if self.first is None:
            self.first = c.n
        self.last = c.n
        self.total += 1
        self.reads += c.rw
        self.who[c.who] = self.who.get(c.who, 0) + 1

    def line(self):
        return (f'cycles: {self.total} bus cycles, clock {self.first} to {self.last}: '
                f'{self.reads} reads, {self.total - self.reads} writes; '
                + ', '.join(f'{w} {k}' for w, k in sorted(self.who.items())))
