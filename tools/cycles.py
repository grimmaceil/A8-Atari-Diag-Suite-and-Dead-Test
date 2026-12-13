"""The cycle layer (sim.py --cycles): the 6502's bus, cycle by cycle.

The co-sim with the purple-Pico cartridge (docs/superpowers/specs/
2026-12-12-atari-pico-cosim-design.md) needs every bus cycle the Atari
makes, in order, as the cartridge sees it. This module has:

  Cycle      one bus cycle: (n, addr, rw, data, who). n is the clock, the
             cycle's count from power-on (the CPU's processorCycles); addr
             the full address; rw 1 a read (the R/W line high), 0 a write;
             data the byte written, or the byte the bus carried on a read;
             who 'cpu' (the 6502), 'dma' (ANTIC: a display list, screen,
             character or player/missile byte, or a refresh cycle) or
             'idle' (nothing: the reset hold).
  selects()  the cartridge's select lines for an address, as the machine
             decodes them.
  OPS        the documented opcodes: {opcode: (mnemonic, mode)}, py65's
             mode names.
  ACCESS     {opcode: [kind, ...]}: each documented opcode's bus cycles, in
             order, from the published table (below).
  CycleMPU   py65's 6502 with every access a bus cycle, the dummy reads and
             writes in place, handed one by one to the machine's
             cycle_sink (sim.py's Atari: hw.cycle_sink); with an Antic,
             the reset, NMI and IRQ sequences too, each on its cycle.
  Antic      ANTIC's side of the bus (the plan's Task 2): the cycles it
             takes from the 6502 in each scan line, WSYNC's halt, VCOUNT,
             NMIST and the NMI. Its sources are in its docstring.
  Tally      a cycle_sink that counts (sim.py --cycles prints its line).
  TraceWriter  a cycle_sink that writes the cycle trace as it goes (sim.py
             --cycletrace): a header, then one 8-byte record a bus cycle,
             with S4, S5 and CCTL as the machine decodes them. The format:
             docs/design/cycle-trace-format.md.
  TraceReader  reads one back, a file or a pipe, as it grows if asked:
             Cycles, or TraceRecords (a Cycle's fields and the selects).
  PicoLink   the lockstep's pipe (sim.py --pico): a cycle_sink that sends
             the same records to the A8PicoCart fork's bus sim as the run
             goes, and ask(), a cycle sent and the cart's answer to it
             waited for: the byte it drove, RD4 and RD5, late or not.
             The framing: docs/design/cycle-trace-format.md, "The
             lockstep's pipe".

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
import atexit
import os
import struct
import threading
import time
from collections import namedtuple

from py65.devices.mpu6502 import MPU

Cycle = namedtuple('Cycle', 'n addr rw data who')
TraceRecord = namedtuple('TraceRecord', 'n addr rw data who s4 s5 cctl')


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
    __slots__ = ('cpu', 'mem', 'last', 'opn')

    def __init__(self, cpu, mem):
        self.cpu, self.mem, self.last, self.opn = cpu, mem, 0, None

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


class _AnticBus(_Bus):
    """_Bus with ANTIC on it (Antic): before each of the 6502's cycles ANTIC
    takes the cycles it needs (its DMA), and a read waits out a WSYNC halt;
    ANTIC's own registers ($D400-$D4FF) are its, and each cycle moves the
    line's count on."""
    __slots__ = ('an',)

    def __init__(self, cpu, mem, an):
        _Bus.__init__(self, cpu, mem)
        self.an = an

    def __getitem__(self, a):
        an = self.an
        if an.pat[an.x]:
            an.dma()
        if an.ws:
            an.hold(a)
        cpu = self.cpu
        n = cpu.processorCycles
        v = self.last = an.busv = an.read(a) if a & 0xFF00 == 0xD400 else self.mem[a]
        cpu.processorCycles = n + 1
        self.mem.cycle_sink(Cycle(n, a, 1, v, 'cpu'))
        an.x += 1
        if an.x == LINE:
            an.nextline()
        return v

    def _write(self, a, v):
        an = self.an
        if an.pat[an.x]:
            an.dma()
        cpu = self.cpu
        n = cpu.processorCycles
        if a & 0xFF00 == 0xD400:
            an.write(a, v, n)
        else:
            self.mem[a] = v
        an.busv = v
        cpu.processorCycles = n + 1
        self.mem.cycle_sink(Cycle(n, a, 0, v, 'cpu'))
        an.x += 1
        if an.x == LINE:
            an.nextline()


class CycleMPU(MPU):
    """py65's 6502 (its instructions do the work) with its accesses made the
    bus cycles of ACCESS, in order: py65 reads and writes through _Bus, and
    the cycles it leaves out are added where the table has them (step()'s
    next byte and stack reads, the overridden addressing modes, branches,
    JSR and RTS). The clock moves by one a bus cycle, not by py65's count
    at the end (so DEC abs takes its 6, where py65 1.2.0 counts 3).

    memory is the machine (sim.py's Atari): it answers each access and
    takes each cycle in its cycle_sink (which must be set: a clear error
    if not). An opcode not in ACCESS (an undocumented one) runs as py65
    runs it: its opcode fetch is its only bus cycle, and py65 then steps
    over one byte more (its inst_not_implemented), so two bytes go by in
    one cycle. Those are not the 6502's cycles for that opcode: nothing
    here runs one, and a program that does isn't cycle-exact from there.

    With antic (an Antic), ANTIC shares the bus (_AnticBus), and the
    interrupts are the 6502's own sequences: power_on() the reset hold and
    the reset, step() an NMI or an IRQ where one is due at the instruction
    boundary (64doc's "Interrupts": two reads at PC, thrown away, PC and P
    pushed, the vector's two bytes: 7 cycles). Without it py65's irq() and
    nmi() are left as they are, not cycle by cycle (nothing calls them)."""
    instruct = list(MPU.instruct)

    def __init__(self, memory=None, pc=0x0000, antic=None):
        if getattr(memory, 'cycle_sink', None) is None:
            raise ValueError('CycleMPU: the machine has no cycle_sink (set memory.cycle_sink '
                             'to what takes each cycles.Cycle before making the CPU)')
        self.rmw = self.fix = 0
        self.antic = antic
        if antic is None:
            MPU.__init__(self, memory=_Bus(self, memory), pc=pc)
        else:
            antic.mpu = self
            MPU.__init__(self, memory=_AnticBus(self, memory, antic), pc=pc)
            self.step = self._step_antic

    def step(self):
        bus = self.memory
        bus.opn = self.processorCycles          # (the instruction's first clock: sim.py's _carsel)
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

    def _step_antic(self):
        """step() with ANTIC on the bus: at the instruction boundary (ANTIC's
        cycles before the 6502's next one taken first) an NMI ANTIC asserted
        two cycles ago or more is taken (the manual, 4.8: from cycle 10 of
        its line), else an IRQ while POKEY holds the line and I is clear."""
        an = self.antic
        if an.pat[an.x]:
            an.dma()
        if an.nmi is not None and self.processorCycles >= an.nmi + 2:
            an.nmi = None
            an.hw.nmis += an.nmivbi             # (sim.py's count of the VBIs)
            return self._interrupt(0xFFFA)
        if not self.p & 4:
            hw = an.hw
            e = hw.irqen
            if e:
                # POKEY's IRQ line: an IRQEN bit whose IRQST bit is down, as
                # the machine counts them. The timers by the cycle; the
                # keyboard's and BREAK's (counted by the scan line) looked
                # at once a line and after each IRQEN write
                if e & 7 or an.irqkey != (an.lines, hw.irqen_cyc):
                    an.irqkey = (an.lines, hw.irqen_cyc)
                    an.irq = e & ~hw[0xD20E] & 0xFF
                if an.irq:
                    return self._interrupt(0xFFFE)
        return CycleMPU.step(self)

    def _interrupt(self, vec):
        """The 6502's interrupt sequence (64doc, "Interrupts"): the opcode at
        PC and the byte there again read and thrown away, PCH, PCL and P (B
        clear) pushed, I set, the vector read."""
        bus = self.memory
        bus.opn = self.processorCycles
        bus[self.pc]
        bus[self.pc]
        self.stPushWord(self.pc)
        self.stPush(self.p & ~self.BREAK | self.UNUSED)
        self.p |= self.INTERRUPT
        self.pc = bus[vec] | bus[vec + 1] << 8
        return self

    def power_on(self, hold, core=False):
        """Power-on: hold clocks with the 6502 held in reset, each an 'idle'
        cycle (nothing drives the bus: address $FFFF, a read, $FF: no
        select of the cartridge's), then the 6502's reset: the interrupt
        sequence with its three pushes turned to reads (R/W stays high), S
        counted down by 3, I set, and PC from $FFFC/$FFFD. PC and S before
        it are whatever the chip woke with: here $0000 and $00. ANTIC's
        line count starts with the clock, at power-on.
        core (sim.py --corereset): the MiSTer fault core's reset instead,
        for the cross-check against it. Its 6502 (cpu_65xx) reads the
        vector in its first two cycles, with S $FF (cpu_65xx.vhd:1347) and
        I set; its ANTIC is reset with it (Antic.core_reset): the scan
        line after the vector's first cycle is the frame's line 0."""
        sink = self.memory.mem.cycle_sink
        for n in range(hold):
            sink(Cycle(n, 0xFFFF, 1, 0xFF, 'idle'))
        self.processorCycles = hold
        bus = self.memory
        if core:
            self.antic.core_reset(hold + 1)
            self.sp = 0xFF
            self.p |= self.INTERRUPT
            self.pc = bus[0xFFFC] | bus[0xFFFD] << 8
            return
        self.antic.sync()
        self.pc, self.sp = 0x0000, 0x00
        bus[self.pc]
        bus[self.pc]
        for _ in range(3):
            bus[0x100 + self.sp]
            self.sp = (self.sp - 1) & 0xFF
        self.p |= self.INTERRUPT
        self.pc = bus[0xFFFC] | bus[0xFFFD] << 8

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


# The cycle trace (docs/design/cycle-trace-format.md, version 1; every
# number little-endian). The header: the magic, the version, the header's
# length (the records start there, a multiple of 8), a record's length, the
# machine (0 a 400/800, 1 an XL/XE), the video (0 NTSC), the reset hold in
# clocks, the name's length; then the cartridge image's name (UTF-8) and
# zeros to the header's length. A record: the clock's low 32 bits, the
# address, the data, the flags: R/W (1 a read), S4, S5, CCTL (1 asserted),
# who in bits 4-5 (0 cpu, 1 dma, 2 idle, 3 the end mark)
TRACE_MAGIC = b'A8CYCTRC'
TRACE_VERSION = 1
_HEAD = struct.Struct('<8sHHHBBIH')
_REC = struct.Struct('<IHBB')
_LO = struct.Struct('<I')
MACHINES = ('ras', 'xl')
VIDEO = ('ntsc', 'pal')
F_RW, F_S4, F_S5, F_CCTL, F_END = 0x01, 0x02, 0x04, 0x08, 0x30
F_ASK = 0x40                    # the lockstep's pipe: this cycle is answered (PicoLink)
A_DRIVEN, A_RD4, A_RD5, A_LATE, A_ENGINE = 0x01, 0x02, 0x04, 0x08, 0x10   # an answer's flags
WHO = ('cpu', 'dma', 'idle')
_WHO = {w: k << 4 for k, w in enumerate(WHO)}
_WHOF = tuple(WHO[f >> 4 & 3] if f & F_END != F_END else None for f in range(256))   # by the flags
_CHUNK = 1 << 20                # bytes a read asks for


class TraceWriter:
    """A cycle_sink that writes the cycle trace as it goes
    (docs/design/cycle-trace-format.md): the header at once, then one
    record a cycle, written every `every` records (flush()) and at close(),
    which writes the end mark. sink is the cycle_sink itself (a function:
    the quickest; the writer can be called as one too). dst is a path
    (made, or emptied) or a binary file object (a pipe: it is flushed, not
    closed). machine 'ras' or 'xl'; hold the reset hold in clocks; name the
    cartridge image's name (its file name: 255 bytes of UTF-8 at most). rd,
    on an XL/XE: a callable giving (RD4, RD5) now, true where the cartridge
    holds the line high, asked for each cycle at $8000-$BFFF (where they
    gate S4 and S5); without it both are high. S4, S5 and CCTL are
    selects()'s, the machine's decode: they depend on A8-A15 alone, so they
    are kept by the address's high byte for each RD4/RD5. Records still kept
    when the program ends are written then (without the end mark: the trace
    was cut short); cut() does that at once. The sink checks nothing, for
    speed: a cycle that doesn't fit a record raises as it is, from the sink
    (struct.error for an address over $FFFF or data over $FF, KeyError for
    a who that isn't 'cpu', 'dma' or 'idle', OSError from the file)."""

    def __init__(self, dst, machine, hold, name, rd=None, every=8192):
        if machine not in MACHINES:
            raise ValueError(f"machine {machine!r}: 'ras' (400/800) or 'xl' (XL/XE)")
        nm = name.encode('utf-8')
        if len(nm) > 255:
            raise ValueError(f'the name: {len(nm)} bytes of UTF-8, not 255 at most')
        size = (_HEAD.size + len(nm) + 7) & ~7
        self.own = isinstance(dst, (str, os.PathLike))
        self.f = f = open(dst, 'wb') if self.own else dst
        head = _HEAD.pack(TRACE_MAGIC, TRACE_VERSION, size, _REC.size, MACHINES.index(machine), 0, hold,
                          len(nm)) + nm
        f.write(head + bytes(size - len(head)))
        f.flush()
        tabs = [bytes(sum(b for b, on in zip((F_S4, F_S5, F_CCTL), selects(h << 8, machine, rd4, rd5)) if on)
                      for h in range(256))
                for rd4 in (False, True) for rd5 in (False, True)]     # [rd4 << 1 | rd5][A8-A15]
        tab, pack, who_f, limit, flush = tabs[3], _REC.pack, _WHO, every * _REC.size, self.flush
        rd = rd if machine == 'xl' else None
        self.buf = buf = bytearray()
        put = buf.extend
        self.lastlo = None          # the last record written's clock (its low 32 bits)

        def sink(c):
            n, a, rw, d, who = c
            if rd is not None and 0x8000 <= a < 0xC000:
                rd4, rd5 = rd()
                s = tabs[(2 if rd4 else 0) | (1 if rd5 else 0)][a >> 8]
            else:
                s = tab[a >> 8]
            put(pack(n & 0xFFFFFFFF, a, d, rw | s | who_f[who]))
            if len(buf) >= limit:
                flush()
        self.sink = sink
        atexit.register(self.flush)

    def __call__(self, c):
        self.sink(c)

    def flush(self):
        """The records kept, written (and the file flushed: a reader sees them)."""
        buf = self.buf
        if buf and self.f is not None:
            self.lastlo = _LO.unpack_from(buf, len(buf) - _REC.size)[0]
            self.f.write(buf)
            del buf[:]
            self.f.flush()

    def close(self):
        """The end mark (its clock the one after the last cycle's), written;
        the file closed if this opened it."""
        if self.f is None:
            return
        self.flush()
        self.f.write(_REC.pack(0 if self.lastlo is None else (self.lastlo + 1) & 0xFFFFFFFF, 0, 0, F_END))
        self.f.flush()
        atexit.unregister(self.flush)
        if self.own:
            self.f.close()
        self.f = None

    def cut(self):
        """The records kept written and the file closed if this opened it,
        with no end mark: the trace was cut short (a run that ended early).
        Nothing after close()."""
        if self.f is None:
            return
        self.flush()
        atexit.unregister(self.flush)
        if self.own:
            self.f.close()
        self.f = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


Answer = namedtuple('Answer', 'data rd4 rd5 late engine')


class PicoLink:
    """The lockstep's pipe (docs/design/cycle-trace-format.md, "The
    lockstep's pipe"): the cycle trace sent to the bus sim (the A8PicoCart
    fork's tests/sim/bus_sim.mjs lockstep) as the run makes it, and its
    answers read back.

    wr and rd are the descriptors of the bus sim's standard input and
    output (os.write and os.read: nothing is kept between this and the
    pipe but this object's own records). machine, hold and name as
    TraceWriter's. The header goes out at once.

    sink is the cycle_sink: a cycle's record, kept and written every
    `every` records, with no answer. S4, S5 and CCTL in it are by the
    address alone on both machines: on an XL/XE the bus sim gates S4 and
    S5 with the Pico's own RD4 and RD5 as its pins hold them at each
    instant (the MMU is on its side of the pipe).

    ask(n, addr, rw, data, dma) is a cycle whose answer the machine needs
    before it can go on (a cartridge read: the byte; any access where RD4
    or RD5 decides who answers): its record is sent with the ask bit
    (F_ASK), everything kept is written first, and the 4-byte answer is
    waited for. It returns Answer(data, rd4, rd5, late, engine): data the
    byte the cart drove on D0-D7 (None: it drove nothing, or not one whole
    byte at both of the bus sim's check points), rd4 and rd5 the lines
    (True: high), late True when the byte came after its time (data is
    then that byte) or was not held, engine True once the big cart's read
    loop runs (the cartridge is the image, no longer the menu). On a read
    data here is the byte the bus carries if the cart drives nothing (the
    Pico sees it on its pins). The sink then skips that cycle when the bus
    hands it over (it has gone out).

    close() sends the end mark and closes the pipe's writing end; the bus
    sim then ends. A bus sim that has gone (its pipe closed) raises
    RuntimeError from ask(), flush() or close().

    wait (wall seconds), with on_hang: the most a write to the pipe or an
    answer may take. A thread watches; past it the bus sim hangs, and
    on_hang() is called (sim.py: the bus sim stopped, so its pipes close),
    so the write or the read ends in a RuntimeError that says it hung.
    Without wait, they wait for ever."""

    def __init__(self, wr, rd, machine, hold, name, every=8192, wait=None, on_hang=None):
        if machine not in MACHINES:
            raise ValueError(f"machine {machine!r}: 'ras' (400/800) or 'xl' (XL/XE)")
        nm = name.encode('utf-8')
        if len(nm) > 255:
            raise ValueError(f'the name: {len(nm)} bytes of UTF-8, not 255 at most')
        size = (_HEAD.size + len(nm) + 7) & ~7
        self.wr, self.rd = wr, rd
        self.wait, self.hung, self.since = wait, False, None   # (since: when the write or read in hand began)
        head = _HEAD.pack(TRACE_MAGIC, TRACE_VERSION, size, _REC.size, MACHINES.index(machine), 0, hold,
                          len(nm)) + nm
        self._send(head + bytes(size - len(head)))
        self.buf = buf = bytearray()
        # (by the address alone: a 400/800's decode, on both machines)
        self.tab = tab = bytes(sum(b for b, on in zip((F_S4, F_S5, F_CCTL), selects(h << 8, 'ras')) if on)
                               for h in range(256))
        self.asked = -1             # the last cycle ask() sent (the sink skips it)
        self.asks = 0
        self.lastlo = None
        pack, who_f, limit, flush, put = _REC.pack, _WHO, every * _REC.size, self.flush, buf.extend

        def sink(c):
            n, a, rw, d, who = c
            if n == self.asked:
                return
            put(pack(n & 0xFFFFFFFF, a, d, rw | tab[a >> 8] | who_f[who]))
            if len(buf) >= limit:
                flush()
        self.sink = sink
        if wait is not None:
            threading.Thread(target=self._watch, args=(on_hang,), daemon=True).start()

    def _watch(self, on_hang):
        """(the thread of wait: until the pipe's writing end is closed)"""
        while self.wr is not None:
            time.sleep(min(1.0, self.wait / 4))
            t = self.since
            if t is not None and time.monotonic() - t > self.wait:
                self.hung = True
                if on_hang is not None:
                    on_hang()
                return

    def _gone(self, what):
        if self.hung:
            return f'the lockstep: the bus sim hung ({what}: nothing in {self.wait} s) and was stopped'
        return f'the lockstep: the bus sim has gone ({what})'

    def _send(self, data):
        view, at = memoryview(data), 0
        self.since = time.monotonic()
        try:
            while at < len(view):
                at += os.write(self.wr, view[at:])
        except OSError as e:
            raise RuntimeError(self._gone(f'writing to it: {e}')) from None
        finally:
            self.since = None
            view.release()

    def flush(self):
        """The records kept, written to the pipe."""
        buf = self.buf
        if buf and self.wr is not None:
            self.lastlo = _LO.unpack_from(buf, len(buf) - _REC.size)[0]
            self._send(buf)
            del buf[:]

    def ask(self, n, a, rw, d, dma=False):
        self.buf.extend(_REC.pack(n & 0xFFFFFFFF, a, d, rw | self.tab[a >> 8] | (0x10 if dma else 0) | F_ASK))
        self.flush()
        self.asked = n
        self.asks += 1
        got = b''
        self.since = time.monotonic()
        try:
            while len(got) < 4:
                try:
                    more = os.read(self.rd, 4 - len(got))
                except OSError:
                    more = b''
                if not more:
                    raise RuntimeError(self._gone(f'no answer for clock {n}, ${a:04X}'))
                got += more
        finally:
            self.since = None
        if got[0] != n & 0xFF:
            raise RuntimeError(f"the lockstep: out of step: an answer for clock ..{got[0]:02X}, "
                               f"asked for clock {n} (..{n & 0xFF:02X})")
        f = got[2]
        return Answer(got[1] if f & A_DRIVEN else None, bool(f & A_RD4), bool(f & A_RD5),
                      bool(f & A_LATE), bool(f & A_ENGINE))

    def close(self):
        """The end mark, and the pipe's writing end closed."""
        if self.wr is None:
            return
        self.flush()
        self._send(_REC.pack(0 if self.lastlo is None else (self.lastlo + 1) & 0xFFFFFFFF, 0, 0, F_END))
        os.close(self.wr)
        self.wr = None

    def cut(self):
        """The pipe's writing end closed with no end mark (a run that ended
        early): the bus sim reports the trace as cut short."""
        if self.wr is None:
            return
        try:
            self.flush()
        except RuntimeError:
            pass
        os.close(self.wr)
        self.wr = None


class TraceReader:
    """A cycle trace read back (docs/design/cycle-trace-format.md): its
    header on making it (version, machine 'ras' or 'xl', video 'ntsc', hold
    the reset hold in clocks, name the cartridge image's), then iterated:
    its Cycles; records(): TraceRecords (a Cycle's fields, then s4, s5 and
    cctl, True where asserted). n comes back whole: the record's low 32 bits
    and the count of times they wrapped (each record's n is the first after
    the one before with those low bits). The iteration stops at the end
    mark (complete True, end the clock it gives) or at the end of the data
    (complete False: the trace was cut short; a record cut short there is
    an error). One pass: iterate it, or records(), once.
    src is a path or a binary file object (a pipe: a read waits for data,
    and an empty one is its end). follow, for a file still being written:
    at its end wait (poll s at a time) for more, the header too, until the
    end mark, or until alive() (when given) says the writer is gone and it
    has nothing more."""

    def __init__(self, src, follow=False, alive=None, poll=0.005):
        self.own = isinstance(src, (str, os.PathLike))
        self.f = open(src, 'rb', buffering=0) if self.own else src
        self._read = getattr(self.f, 'read1', None) or self.f.read
        self.follow, self.alive, self.poll = follow, alive, poll
        self.complete, self.end, self.tail = False, None, b''
        magic, ver, size, rlen, m, v, hold, nlen = _HEAD.unpack(self._need(_HEAD.size))
        if magic != TRACE_MAGIC:
            raise ValueError(f'not a cycle trace: it begins {magic!r}, not {TRACE_MAGIC!r}')
        if ver != TRACE_VERSION:
            raise ValueError(f'a cycle trace of version {ver}: this reads version {TRACE_VERSION}')
        if rlen != _REC.size or size < _HEAD.size + nlen or m >= len(MACHINES) or v >= len(VIDEO):
            raise ValueError(f'a cycle trace\'s header: record length {rlen}, header length {size}, '
                             f'name length {nlen}, machine {m}, video {v}')
        self.version, self.machine, self.video, self.hold = ver, MACHINES[m], VIDEO[v], hold
        self.name = self._need(size - _HEAD.size)[:nlen].decode('utf-8')

    def _more(self):
        """The next bytes there are; b'' at the end (follow: the end once the
        writer is gone, or never)."""
        while True:
            b = self._read(_CHUNK)
            if b or not self.follow:
                return b
            if self.alive is not None and not self.alive():
                return self._read(_CHUNK)   # (what it wrote before it went)
            time.sleep(self.poll)

    def _need(self, k):
        while len(self.tail) < k:
            b = self._more()
            if not b:
                raise ValueError(f'a cycle trace cut short in its header ({len(self.tail)} of {k} bytes)')
            self.tail += b
        out, self.tail = self.tail[:k], self.tail[k:]
        return out

    def _records(self, full):
        """Cycles, or with full TraceRecords, to the end mark or the data's end."""
        tail, hi, prev, who_f = self.tail, 0, -1, _WHOF
        self.tail = b''
        while True:
            k = len(tail) & ~7
            for lo, a, d, f in _REC.iter_unpack(memoryview(tail)[:k]):
                n = hi | lo
                if n <= prev:               # (the low 32 bits wrapped)
                    hi += 1 << 32
                    n += 1 << 32
                w = who_f[f]
                if w is None:               # the end mark
                    self.complete, self.end = True, n
                    return
                prev = n
                if full:
                    yield TraceRecord(n, a, f & 1, d, w, bool(f & F_S4), bool(f & F_S5), bool(f & F_CCTL))
                else:
                    yield Cycle(n, a, f & 1, d, w)
            tail = tail[k:]
            b = self._more()
            if not b:
                if tail:
                    raise ValueError(f'a cycle trace cut short in a record ({len(tail)} of its 8 bytes)')
                return
            tail += b

    def __iter__(self):
        return self._records(False)

    def records(self):
        return self._records(True)

    def close(self):
        if self.own and self.f is not None:
            self.f.close()
        self.f = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


# ANTIC. The sources (docs/DEVELOPMENT.md, "Cycle-exact mode", has them
# with what each says):
#   AHRM   the Altirra Hardware Reference Manual, Avery Lee, the 2026-01-02
#          edition, chapter 4 (ANTIC): 4.8 non-maskable interrupts, 4.9
#          WSYNC, 4.10 VCOUNT, 4.11 playfield DMA, 4.13 player/missile DMA,
#          4.14 scan line timing
#   Altirra 4.40's antic.cpp (UpdateDMAPattern, UpdatePlayfieldTiming,
#          ATAnticSetRefreshCycles): the same rules as code
#   the MiSTer Atari800 core's rtl/common/a8core/antic.vhdl (the fault
#          core's fork): its line schedule, :949-:1046
LINE = 114                      # clocks in a scan line (AHRM 4.14)
LINES = 262                     # scan lines in an NTSC frame
VIS0, VIS1 = 8, 248             # the display list runs on lines 8-247; the VBI is line 248's
WSYNC_END = 105                 # a WSYNC halt ends at cycle 105 (AHRM 4.9; antic.vhdl:1024)
VCOUNT_STEP = 111               # VCOUNT's new value reads from cycle 111 (AHRM 4.10; antic.vhdl:1038)
NMI_CYCLE = 8                   # ANTIC pulls NMI at cycle 8; NMIST's bit is up from cycle 7 (AHRM 4.8)
PF_LAST = 105                   # no playfield DMA on cycle 106 or later (AHRM 4.14)
# A mode line's scan lines, and the clocks between its playfield fetches,
# by the instruction's mode (AHRM 4.11's Table 7: every 2, 4 or 8)
HEIGHT = {2: 8, 3: 10, 4: 8, 5: 16, 6: 8, 7: 16, 8: 8, 9: 4, 10: 4, 11: 2, 12: 1, 13: 2, 14: 1,
          15: 1}
STEP = {2: 2, 3: 2, 4: 2, 5: 2, 6: 4, 7: 4, 8: 8, 9: 8, 10: 4, 11: 4, 12: 4, 13: 2, 14: 2, 15: 2}
# What a cycle of the line is (Antic.pat): the 6502's (0), or ANTIC's
(MIS, DLF, PL0, PL1, PL2, PL3, LMSLO, LMSHI, NAME, BMP, CHD, REF, EV7, EV8) = range(1, 15)
_PF = (NAME, BMP, CHD)
_PATS = {}


def line_pattern(mode, tier, hs, first):
    """(the cycles of one scan line from cycle 8 on that ANTIC takes for the
    playfield and the refresh, as a list of LINE codes; the playfield
    fetches past cycle 105, which take no cycle but still count the screen
    address on): for a mode line of the instruction's mode (0, 1: none),
    fetch width tier (0 off, 1 narrow, 2 normal, 3 wide), the fetches hs
    clocks late (horizontal scrolling), on its first scan line or a later
    one. AHRM 4.14: character names from clock 26, 18 or 10 (narrow,
    normal, wide), every 2 clocks (modes 2-5) or 4 (6, 7), on the first
    line; each character's data 3 clocks after its name, on every line;
    mapped modes' bytes from clock 28, 20 or 12, every 8 (modes 8, 9), 4
    (A-C) or 2 (D-F), on the first line; over 64, 80 or 96 clocks; none
    on cycle 106 or later. Refresh: nine cycles a line, from cycle 25
    every 4; one blocked by the playfield takes the next free cycle
    (106 the last), and those blocked while one waits are dropped."""
    key = (mode, tier, hs, first)
    if key in _PATS:
        return _PATS[key]
    pat, virt = [0] * LINE, 0
    if mode >= 2 and tier:
        start = 34 - 8 * tier + hs
        for k in range((48 + 16 * tier) // STEP[mode]):
            c = start + k * STEP[mode]
            if mode < 8:
                if first and c <= PF_LAST:
                    pat[c] = NAME
                elif first:
                    virt += 1
                if c + 3 <= PF_LAST:
                    pat[c + 3] = CHD
            elif first and c + 2 <= PF_LAST:
                pat[c + 2] = BMP
            elif first:
                virt += 1
    _refresh(pat, 0)
    _PATS[key] = pat, virt
    return pat, virt


def _refresh(pat, frm):
    """The refresh cycles into pat (its playfield cycles in place, no
    refresh yet), those from cycle frm on."""
    r = 24
    for x in range(25, 61, 4):
        if r >= x:
            continue                # (blocked while one waits: dropped)
        r = x
        while r < 107:
            r += 1
            if not pat[r - 1] or pat[r - 1] >= EV7:
                if r - 1 >= frm:
                    pat[r - 1] = REF
                break


class Antic:
    """ANTIC on the bus, a scan line of LINE clocks at a time (NTSC): pat is
    the line's cycles, each the 6502's (0) or ANTIC's (a code), and x, y
    the clock's place (cycle 0-113, scan line 0-261). _AnticBus runs dma()
    before each of the 6502's cycles: ANTIC's cycles there, each a Cycle
    with who 'dma' read from the machine as the 6502 would read it (so a
    fetch from $D5xx switches the cartridge's bank, as on the machine).

    The line's cycles (the sources above; AHRM's section numbers):
      0        the missiles' byte, with player or missile DMA on (DMACTL
               bits 3, 2), on lines 8-247 (4.13)
      1        a display list instruction, on a mode line's first scan
               line (DMACTL bit 5) (4.14)
      2-5      the four players' bytes (DMACTL bit 3), lines 8-247
      6, 7     the address of an LMS or a jump, after its instruction
      10-105   the playfield: line_pattern()
      25-106   refresh, up to nine: line_pattern(). ANTIC puts its
               refresh count on the address bus and nothing answers (the
               decoders take /REF: AHRM 2.3, "Memory refresh"): here the
               count in the low byte under a high byte of 0 (no select of
               the cartridge's), the data the bus's last byte on a
               400/800, $FF on an XL/XE (its pull-ups)
    and what else it does there:
      7, 8     NMIST's bit set (a display list interrupt on the last scan
               line of a mode line with bit 7, the vertical blank's on
               line 248), and at 8 the NMI, if NMIEN has it (4.8)
      105      a WSYNC halt ends: the 6502, held on its next read from one
               cycle after the write (RDY), goes on (4.9). While it is
               held it repeats that read on every cycle ANTIC leaves it
               ("Bus activity during WSYNC"); a write isn't held. A write
               to WSYNC on cycle 104 or later waits for the next line's
      111      VCOUNT reads the next line's count from here (4.10)
    DMACTL, the display list pointer, CHBASE and PMBASE act from the cycle
    after their write; a DMACTL write changes the rest of its line only
    where the playfield hasn't started and its new start is 2 cycles or
    more away (4.11's deadlines), and the player/missile cycles 2 or more
    away (4.13). Not modelled: vertical scrolling (an instruction's bit 5),
    HSCROL written in the middle of a line, the abnormal playfield DMA
    of 4.12, the light pen, PAL, and the reset NMI of a 400/800's SYSTEM
    RESET key. The frame's line 0, cycle 0 is the clock's 0, power-on
    (the chip's counters wake anywhere: AHRM 4, "Reset behavior")."""

    def __init__(self, hw, machine):
        if machine not in ('ras', 'xl'):
            raise ValueError(f"machine {machine!r}: 'ras' (400/800) or 'xl' (XL/XE)")
        self.hw, self.mpu = hw, None
        self.pull = 0xFF if machine == 'xl' else None   # the data bus when nothing drives it
        self.busv = 0xFF            # the bus's last byte
        self.x = self.y = self.lines = 0
        self.dmactl = self.nmien = self.nmist = 0   # (DMACTL and NMIEN: cleared by reset)
        self.dl = self.ms = self.lo = 0             # the display list and screen addresses
        self.pmbase = self.chbase = self.chactl = self.hscrol = 0
        self.refc = 0               # the refresh count
        self.ir = 0                 # the display list instruction
        self.left = self.row = 0    # its scan lines to come, and the one it is on
        self.first = self.jvb = self.vis = False
        self.buf = [0] * 48         # the line buffer: the mode line's character names
        self.bi = self.ci = 0
        self.virt = 0               # screen address counts for fetches past cycle 105
        self.pfstart = LINE         # the cycle this line's playfield starts at (a name's first)
        self.ev = 0                 # this line's NMI: $80 a DLI, $40 the VBI
        self.nmi = None             # the clock ANTIC pulled NMI at, until the 6502 takes it
        self.nmivbi = False         # (that NMI is the vertical blank's)
        self.ws = False             # a WSYNC halt armed: the one cycle the 6502 still
        self.ws_free = self.ws_end = 0   # gets, and the clock (cycle 105) it ends at
        self.irq, self.irqkey = 0, None  # POKEY's IRQ line, and when it was last looked at
        self.off = 0                # the clock of a frame's line 0, cycle 0 (core_reset moves it)
        self.core0 = self.core8 = False   # core_reset(): its first scan line, its first frame
        self.pat = [0] * LINE
        self._line()

    def core_reset(self, n):
        """The MiSTer fault core's ANTIC as its reset leaves it (sim.py
        --corereset: the cross-check against the core), the clock n its
        line 0, cycle 0. Where a run from its reset isn't the chip's frame:
        - its refresh count is 0 then, so its first scan line has refresh
          from the line's start: cycles 1, 5, 9, 13, 17 and 21, before the
          nine from 25 (antic.vhdl:1100; :1020 loads the count again at
          cycle 24);
        - its row counter (4 bits) starts at 0 with no instruction ending,
          and until the first vertical blank nothing but the counter going
          round ends one: the first frame's first display list instruction
          is fetched on scan line 16, not 8 (antic.vhdl:1176-1207, :965);
        - it is not in its vertical blank (antic.vhdl:478), so the players'
          and missiles' bytes are fetched on scan lines 1 to 7 too
          (:1046, :952).
        From the first vertical blank on it is the chip's frame."""
        self.off = n
        self.sync()
        self.core0 = self.core8 = True

    def sync(self):
        """x and y from the clock (after the clock was set: power-on, or a
        shortcut that skipped time), and the line's cycles afresh."""
        n = self.mpu.processorCycles - self.off
        self.x, self.lines = n % LINE, n // LINE
        self.y = self.lines % LINES
        self.left, self.jvb, self.ws, self.nmi = 0, False, False, None
        self._line()

    def nextline(self):
        self.x = 0
        self.lines += 1
        self.y += 1
        if self.y == LINES:
            self.y = 0
        self._line()

    def _line(self):
        """The new scan line's cycles."""
        y = self.y
        if self.virt:
            self.ms = self.ms & 0xF000 | (self.ms + self.virt) & 0x0FFF
            self.virt = 0
        self.bi = self.ci = 0
        self.ev = 0
        self.vis = vis = VIS0 <= y < VIS1
        if not vis:
            self.left, self.jvb, self.first = 0, False, False
            self.pfstart = LINE
            self.pat = pat = line_pattern(0, 0, 0, False)[0][:]
            if y == VIS1:
                self.ev = 0x40
                pat[7], pat[8] = EV7, EV8
            elif self.core0:                # (core_reset: its first scan line's refresh)
                self.core0 = False
                pat[1:25:4] = [REF] * 6
            elif self.core8 and y < VIS0:   # (core_reset: no vertical blank yet: the players'
                d = self.dmactl             # and missiles' cycles on lines 1-7 too)
                if d & 0x0C:
                    pat[0] = MIS
                if d & 0x08:
                    pat[2], pat[3], pat[4], pat[5] = PL0, PL1, PL2, PL3
            return
        d = self.dmactl
        self.pat = pat = line_pattern(0, 0, 0, False)[0][:]
        if d & 0x0C:
            pat[0] = MIS
        if d & 0x08:
            pat[2], pat[3], pat[4], pat[5] = PL0, PL1, PL2, PL3
        if self.core8 and y == VIS0:        # (core_reset: no instruction ends before line 16:
            self.core8 = False              # eight blank lines more)
            self.ir, self.left, self.row, self.first = 0, 7, 0, False
        elif self.jvb:                      # waiting for the vertical blank
            self.first = False
        elif self.left and y != VIS0:
            self.left -= 1
            self.row += 1
            self.first = False
        elif d & 0x20:
            pat[1] = DLF                    # (the rest of the line once it is fetched)
            self.pfstart = LINE
            return
        else:
            self._decode(self.ir)           # no display list DMA: the instruction it has, again
        self._setpat()

    def _decode(self, op):
        self.ir, self.row, self.first = op, 0, True
        mode = op & 15
        if mode == 0:
            self.left = op >> 4 & 7
        elif mode == 1:
            self.left = 0
            self.jvb = bool(op & 0x40)
        else:
            self.left = HEIGHT[mode] - 1

    def _pf(self, d):
        """(tier, hs) of this mode line's playfield with DMACTL d."""
        op = self.ir
        tier = d & 3 if op & 15 >= 2 else 0
        if tier and op & 0x10:              # horizontal scrolling: a width wider, HSCROL / 2 late
            return min(3, tier + 1), self.hscrol >> 1
        return tier, 0

    def _setpat(self):
        """The line's cycles from cycle 6 on, by the instruction and DMACTL."""
        op, d = self.ir, self.dmactl
        mode = op & 15
        tier, hs = self._pf(d)
        new, self.virt = line_pattern(mode, tier, hs, self.first)
        new = new[:]
        new[0:6] = self.pat[0:6]
        self.pfstart = 34 - 8 * tier + hs if tier else LINE     # (its clock's start: a name's cycle)
        if self.first and d & 0x20 and (mode == 1 or mode >= 2 and op & 0x40):
            new[6], new[7] = LMSLO, LMSHI
        if op & 0x80 and (self.left == 0 or self.jvb):
            self.ev = 0x80
            if not new[7]:
                new[7] = EV7
            new[8] = EV8
        self.pat = new

    def _dmactl(self, v):
        """DMACTL written on cycle x: the rest of this line (the class's
        docstring)."""
        old, self.dmactl = self.dmactl, v
        if not self.vis:
            return
        x, pat = self.x, self.pat
        if x + 2 <= 2:                      # (the players: 2 cycles ahead)
            pat[2:6] = [PL0, PL1, PL2, PL3] if v & 8 else [0, 0, 0, 0]
        if pat[1] == DLF and x < 1:
            if not v & 0x20:                # the instruction's fetch itself, turned off in time:
                pat[1] = 0                  # (the instruction it has, again, as _line does)
                self._decode(self.ir)
                self._setpat()
            return                          # (else the fetch sets the line)
        if x + 2 <= 6 and self.first and (self.ir & 15 == 1 or self.ir & 15 >= 2 and self.ir & 0x40):
            pat[6], pat[7] = (LMSLO, LMSHI) if v & 0x20 else (0, EV7 if self.ev else 0)
        if (old ^ v) & 3 == 0 or self.ir & 15 < 2:
            return
        frm = max(x + 2, 8)
        mode = self.ir & 15
        if self.pfstart <= x + 1:           # the playfield is running: only turning it off
            if v & 3:                       # changes its cycles (the fetches go on counting)
                return
            self.virt += sum(1 for c in range(frm, LINE) if pat[c] in (NAME, BMP))
            keep = lambda c: 0
        else:
            tier, hs = self._pf(v)
            start = 34 - 8 * tier + hs if tier else LINE
            if start <= x + 1:              # its start already gone by: none this line
                tier, start = 0, LINE
            src, virt = line_pattern(mode, tier, hs, self.first)
            self.virt, self.pfstart = virt, start
            keep = lambda c: src[c] if src[c] in _PF else 0
        for c in range(frm, LINE):
            if pat[c] in _PF or pat[c] == REF:
                pat[c] = 0
            pat[c] = keep(c) or pat[c]
        busy = [k if k in _PF else 0 for k in pat]
        _refresh(busy, frm)
        for c in range(frm, LINE):
            if busy[c] == REF:
                pat[c] = REF

    def dma(self):
        """ANTIC's cycles from the clock's place up to the 6502's next."""
        hw, mpu = self.hw, self.mpu
        while True:
            k = self.pat[self.x]
            if not k:
                return
            if k >= EV7:
                if k == EV7:
                    self._nmist()
                elif self.nmien & self.ev:
                    self.nmi, self.nmivbi = mpu.processorCycles, self.ev == 0x40
                self.pat[self.x] = 0
                continue
            if k == REF:
                a = self.refc
                self.refc = (a + 1) & 0xFF
                v = self.busv if self.pull is None else self.pull
            else:
                y = self.y
                if k == NAME or k == BMP:
                    a = self.ms
                    self.ms = a & 0xF000 | (a + 1) & 0x0FFF
                elif k == CHD:
                    c = self.buf[self.ci]
                    self.ci += 1
                    mode = self.ir & 15
                    r = self.row >> 1 if mode in (5, 7) else self.row & 7
                    if self.chactl & 4:
                        r ^= 7
                    a = ((self.chbase & 0xFC) << 8 | (c & 0x7F) << 3 | r if mode < 6
                         else (self.chbase & 0xFE) << 8 | (c & 0x3F) << 3 | r)
                elif k == MIS:
                    a = ((self.pmbase & 0xF8) << 8 | 0x300 | y & 0xFF if self.dmactl & 0x10
                         else (self.pmbase & 0xFC) << 8 | 0x180 | y >> 1 & 0x7F)
                elif k <= PL3 and k >= PL0:
                    a = ((self.pmbase & 0xF8) << 8 | (k - PL0 + 4) << 8 | y & 0xFF
                         if self.dmactl & 0x10
                         else (self.pmbase & 0xFC) << 8 | (k - PL0 + 4) << 7 | y >> 1 & 0x7F)
                else:                       # the display list: an instruction, or an address byte
                    a = self.dl
                    self.dl = a & 0xFC00 | (a + 1) & 0x03FF
                v = self.read(a) if a & 0xFF00 == 0xD400 else hw[a]
                self.busv = v
                if k == NAME:
                    self.buf[self.bi] = v
                    self.bi += 1
                elif k == DLF:
                    self._decode(v)
                    self._setpat()
                elif k == LMSLO:
                    self.lo = v
                elif k == LMSHI:
                    if self.ir & 15 == 1:
                        self.dl = self.lo | v << 8
                    else:
                        self.ms = self.lo | v << 8
                    if self.ev:             # (cycle 7: NMIST's bit, as EV7)
                        self._nmist()
            n = mpu.processorCycles
            mpu.processorCycles = n + 1
            hw.cycle_sink(Cycle(n, a, 1, v, 'dma'))
            self.x += 1
            if self.x == LINE:
                self.nextline()

    def _nmist(self):
        # a DLI's bit clears the VBI's, the VBI's the DLI's; the reset key's stays (AHRM 4.8)
        self.nmist = self.nmist & 0x20 | self.ev

    def hold(self, a):
        """A read at a with a WSYNC halt armed: the cycle right after the
        write goes on; a later one is held, repeated on every cycle ANTIC
        leaves, until the clock ws_end (cycle 105)."""
        mpu = self.mpu
        if mpu.processorCycles == self.ws_free:
            return
        hw = self.hw
        while mpu.processorCycles < self.ws_end:
            n = mpu.processorCycles
            v = self.busv = self.read(a) if a & 0xFF00 == 0xD400 else hw[a]
            mpu.processorCycles = n + 1
            hw.cycle_sink(Cycle(n, a, 1, v, 'cpu'))
            self.x += 1
            if self.x == LINE:
                self.nextline()
            if self.pat[self.x]:
                self.dma()
        self.ws = False

    def read(self, a):
        """A read of $D400-$D4FF (the registers repeat every 16): VCOUNT and
        NMIST ANTIC's own, the others the machine's."""
        r = a & 15
        if r == 11:
            y = self.y + (self.x >= VCOUNT_STEP)
            # (the frame's last line: its cycle 111 reads the count one past
            # the end, 131, and 0 from cycle 112: AHRM 4.10)
            return 0 if y == LINES and self.x > VCOUNT_STEP else y >> 1
        if r == 15:
            return self.nmist | 0x1F
        return self.hw[0xD400 | r]

    def write(self, a, v, n):
        """A write to $D400-$D4FF at clock n."""
        r = a & 15
        if r == 10:                         # WSYNC
            if not self.ws:
                self.ws = True
                self.ws_free = n + 1
                self.ws_end = n - self.x + WSYNC_END + (LINE if self.x >= WSYNC_END - 1 else 0)
            return
        if r == 15:                         # NMIRES
            self.nmist = 0
            return
        if r == 0:
            self._dmactl(v)
        elif r == 14:
            self.nmien = v & 0xC0
        elif r == 2:
            self.dl = self.dl & 0xFF00 | v
        elif r == 3:
            self.dl = self.dl & 0x00FF | v << 8
        elif r == 1:
            self.chactl = v
        elif r == 4:
            self.hscrol = v & 15
        elif r == 7:
            self.pmbase = v
        elif r == 9:
            self.chbase = v
        self.hw[0xD400 | r] = v
