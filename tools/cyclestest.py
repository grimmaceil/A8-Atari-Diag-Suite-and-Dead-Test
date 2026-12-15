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
cyc-run: sim.py --cycles on a small loop in a cartridge (a diagnostic
one: the OS jumps to it at once), beside the same run without --cycles:
the same lines come, in the same order (their times differ: ANTIC takes
cycles, and the reset hold comes first), and its cycles: line: a bus
cycle for every clock from 0 (no gap), reads and writes and the cycles by
who adding up, the idle ones the reset hold's. (Task 1's form of this
check held every line equal to the plain run's; that relied on a loop with
no DEC abs, which py65 counts 3 cycles, and no WSYNC. With ANTIC's cycles
and the reset hold no --cycles run keeps a plain run's times.)

The plan's Task 2 (ANTIC, the interrupts, the real OS from reset). The
manual is the Altirra Hardware Reference Manual (Avery Lee, the 2026-01-02
edition), its chapter 4; frame() below is its rules, written out apart
from cycles.py's:
cyc-dma-mode2 ... cyc-dma-modeF: a frame of a screen of that ANTIC mode
(three blank instructions, four mode lines, the first with an LMS, the
last with its DLI bit, a jump and wait), narrow, normal and wide: every
clock of the frame is one bus cycle, and ANTIC's are the manual's, each at
its cycle of its scan line with its address and the byte there: the
instruction at cycle 1, an LMS's or jump's address at 6 and 7, the
playfield's names, data and bytes (4.14: from clock 26, 18 or 10, or 28,
20 or 12, every 2, 4 or 8, a character's data 3 clocks after its name on
every line, nothing on cycle 106 or later), and refresh (nine from cycle
25 every 4, a blocked one on the next free cycle, the others blocked
meanwhile dropped; its address the count, nothing driving the data).
cyc-dma-pm: the same with player and missile DMA (4.13: the missiles at
cycle 0, the players at 2-5, lines 8-247; one-line and two-line
addresses), and with an instruction that scrolls horizontally (a width
wider, HSCROL / 2 clocks late).
cyc-dma-dmactl: DMACTL written in the middle of a line (4.11's deadline:
the normal playfield starts in that line when written by cycle 16, from
the next line when written on cycle 17).
cyc-wsync: a write to WSYNC (4.9): one more cycle goes on, the next read
is held to cycle 105 and repeated on every cycle between ("Bus activity
during WSYNC"); a write on cycle 103 still ends in its own line, one on
cycle 104 waits for the next line's; when ANTIC has the cycle after the
write, the instruction after starts over at cycle 105.
cyc-nmi-vbi: the NMIs (4.8): a DLI on the last scan line of its mode line
and the vertical blank's on line 248, each the 6502's 7-cycle sequence
(64doc) through ($FFFA), begun at the first instruction boundary on cycle
10 or later, NMIST reading $9F and $5F in the handler; and none with
NMIEN's bit clear.
cyc-irq: POKEY's IRQ (a key, as sim.py counts it): the 7-cycle sequence
through ($FFFE) at the first instruction boundary of the key's line, P
pushed with B clear; none while I is set.
cyc-reset-hold: sim.py --cycles from power-on: the reset hold's clocks
(35 ms on a 400/800, --resethold's, 300 ms on an XL/XE) are idle cycles,
then the 6502's reset: 7 cycles, the last two $FFFC and $FFFD with the OS
ROM's bytes, and the first opcode from where they point.
cyc-os-cold: the real OS's cold start. With the diag cartridge (the build's
8 Mbit image) it checks for the cartridge and jumps through ($BFFE): on a
400/800 (rev B) a read of $BFFC, INC $BFFC (read, the byte written back,
the byte + 1 written: the cartridge sees two writes), $BFFC again, $BFFD,
then the vector; on an XL/XE (rev 2) TRIG3, $BFFC, $BFFD, the vector; and
the cartridge's first instruction comes from ($BFFE). That is before the
OS sizes its RAM (a diagnostic cartridge gets nothing set up), so the RAM
sizing is checked with a plain 8K cartridge made here: a write to the
first byte of each 4K from $1000 up, the complement then the byte back,
to $A000, where the cartridge is (a write to it too), then the
cartridge's init through ($BFFE) and its start through ($BFFA).
cyc-car: the build's 8 Mbit cartridge for 5.5 s (stage A, bank 6, to 4.73 s
since its 16 reads a chip: the flow-first plan's Task 16; 3 s before), with
--cycles and without:
the banks of the cartridge: line are the same, in order, and cartridge A:
has every one of them (the write after sta $D500,x's own dummy read).
cyc-vcount-top, cyc-vcount-top-code (the specific-diagnoses plan's Task
V1): VCOUNT reads one past its end (131 NTSC, 156 PAL) on cycle 111 of the
frame's last line, and the ANTIC checks' loops (stage A's ch_v, the suite's
chipchk) land a read there now and then: a good chip, not a fault (since
V1's fix rounds the read is counted, not a top; more often than once a
frame is a fault: a stuck bit reads it on whole lines). The first runs the
dead test from power-on with --cycles (the build's cartridge, the real OS,
both machines), the reset hold moved a clock at a time, VCOUNT's reads
tapped: every run all four chips OK and VCOUNT TOP 130 ... TRIES 1, and
some run's ANTIC check read 131. The second runs the two checks' own code
alone on cycles.Antic, stage A's started a clock apart with DMA off,
chipchk's across the frame with the suite's screen up (its DMA makes a try
3.3-3.7 frames), NTSC and PAL (PAL: the same Antic with 312 lines): every
start passes ANTIC in one try with the frame's top kept and GTIA's flag
agreeing, and some start read 131 (156);
and with each of four stuck bits of VCOUNT's reads (VT_FAULTS: NTSC's bit 0
or 1 at 1, PAL's bit 0 or 1 at 0) every start ANTIC bad. Before V1 such a
read failed its try (TRIES 2 or 3); on V1's first commit (ff1b78b) the
four faults passed (the NTSC ones always, the PAL ones on a try that
landed on 156).
cyc-options: (the lockstep's refusals too: --pico without --cycles or
--picofs, its other options without it, with --corereset, with no bus sim)
--cycles refuses the options it doesn't run with, a tape,
and a run without --osrom, each with a message; --resethold, --corereset
and --cycletrace are refused without --cycles; a CycleMPU on a machine with no
cycle_sink raises a clear error.

The plan's Task 4 (the cycle trace: docs/design/cycle-trace-format.md):
cyc-trace-roundtrip: a trace written (cycles.TraceWriter) and read back
(cycles.TraceReader) equals the Cycles: made-up ones (every who, reads and
writes, the select windows' edges, every byte, the clock across 2^32 and
a gap), with the selects of each record as cycles.selects() gives them for
the machine and RD4/RD5 at that cycle, on both machines; a frame of ANTIC
and the 6502 on the check's own machine; the bytes of a header and its
records, written out here from the format's tables; and sim.py --cycles
--cycletrace on both machines with a cartridge that switches itself off
and on: every clock one record, the counts of its cycles: line, the
header's machine, reset hold and name, and S4, S5 and CCTL as the machine
decodes them (on an XL/XE no S5 while the cartridge is off).
cyc-trace-stream: a reader keeps up with a writer that is still running: a
trace's bytes written to a file a few at a time by another thread (the
header too), read as they come (a record cut in two waits for the rest);
and sim.py --cycles --cycletrace for 1 s, read while it runs: its records
come while it runs, every clock from 0 to the end mark, the counts of its
cycles: line. And what the reader refuses: a bad magic, another version, a
record length that isn't 8, a machine it doesn't know, a header cut short;
a record cut short at the end (after the whole ones before it); a trace
with no end mark reads as cut short (complete False); and a sim.py run
that ends early, on an error in its loop, leaves every record before it
in its trace, with no end mark.

The plan's Task 3 (the cross-check: tools/cyclecompare.py):
cyc-poweron: what a diagnostic cartridge reads 65 cycles after the reset:
DDRB 0 (a 6520's reset) and CONSOL $0F, and with --corereset $FF and 0
(the fault core's reset); CONSOL $07 once 8 is written to it and $0F
again after 0 (the latch pulls its lines low); $D015 and $D01E $0F (no
register there), TRIG2 1. And the reset itself, with a cartridge that
turns its display list on at once: a 6502's seven cycles, refresh at
cycles 25 to 57 of the next scan line, the list's first fetch on scan line
8, the missiles' first byte on line 8; with --corereset the vector's two
cycles alone, ANTIC's frame starting the cycle after the first, six
refresh cycles more (1 to 21) in that scan line, the list's first fetch on
scan line 16, and the missiles' first byte on the scan line after
DMACTL's write (line 2).
cyc-compare: cyclecompare.py on made-up traces: the same cycles (exit 0);
one data byte (the first difference with 20 clocks before and after it,
the count by kind); a DMA cycle moved; the selects of an XL/XE with RD4
low, and --explain rdselect on a 400/800's header; refresh cycles at
address 0 and --explain refresh; --explain readdata in and out of its
ranges; another reset hold by the clock and with --align cpu; a gap and a
shorter trace; --limit (a difference past it not seen, a trace that ends
before it a failure); a repeated clock (flagged as a jump of 2^32); a trace with
no end mark (exit 1); a file that isn't a trace (exit 2).
The checks that run the real OS need its ROMs (rev B NTSC, XL/XE rev 2:
ATARI_SHARE's _sysroms, as the suites) and, for the diag cartridge, the
build (python tools/build.py).

The plan's Task 6 (the lockstep: sim.py --pico, the Atari and the purple
Pico's Fu 9000 cycle by cycle; docs/design/cycle-trace-format.md, "The
lockstep's pipe"):
ls-link: the pipe's framing, cycles.PicoLink against a stand-in bus sim
written here from the format's tables: the header and every record as it
was sent, in order, the asked ones once (the bus hands such a cycle to the
sink afterwards: not sent again) with the ask bit, the selects by the
address alone on both machines, each answer's byte, RD4, RD5, late and
engine, the end mark with the pipe closed after it; and a RuntimeError
that says so when the answer is out of step or the other side has gone,
and when it hangs (PicoLink's wait: no answer in 1 s, the stand-in
stopped).
The lockstep's runs, only when named (each starts the real firmware in
the A8PicoCart fork's bus sim, with Node: minutes; LS_RUNS's comment has
the files they need):
ls-l1-ras, ls-l1-xl: from power-on the Fu 9000 boots, the OS starts its
menu and the menu lists the flash image's directory. From the run's own
cycle trace: the menu's $D5DF commands, the bus scan ($30) first and
READ_CUR_DIR ($01) among them, each echoed by the cart ($D500 reads $11
and $D5DD the sequence number the menu wrote at $D5DE); READ_CUR_DIR's
status 0 at $D501 and its count at $D502; the screen's text (the display
list SDLSTL names, in memory as the bus carried it) lists that many names,
the image's cartridge among them, above the menu's help line; the scan's
end ($D5D0 reads $A5), on a 400/800 with a sample point chosen in the
cart's map (an XL/XE: its "no scan" line). And the bus sim's verdict:
outside the scan no read of the cartridge wrong, late or missing once the
menu is served, nothing driven out of turn (the menu loop's fight with
the OS's writes to $A000 let off by name, --picoopt s5writes).
ls-l2-ras, ls-l2-xl: RETURN on the menu's first item, the diag cartridge:
OPEN_ITEM and ACTIVATE at the end of its commands, the cartridge's start
(the Pico's read loop), and 0.05 s after sim.py's first result the dead
test's first results screen, which must read as sim.py --cycles alone
shows it with the same image (the live row's numbers apart: unlive());
ANTIC's reads of the cartridge among the bus sim's right ones, and its
verdict, the engines' state at the end with it.
ls-late: the bus sim's lateat= makes the Pico's answer to one read late,
the OS's read of $BFFC at its cartridge check on a 400/800: sim.py logs
'pico: late read at <clock> $BFFC', the trace's cycle at that clock
carries the empty bus's byte ($BF, where the Pico drove $00), and the run
goes on to its end. sim.py's exit status is 3 there (the bus sim's FAIL),
and 0 in the runs that pass. The menu's $D500 polls with no answer are
'pico: d5none' lines with their own total, none of them a late read.
ls-report (Node, no firmware: a stand-in bus sim): sim.py's exit status is
the verdict's (0 on PASS, 3 on FAIL), and the bus sim's report is printed
when the end mark can't be written (the bus sim gone after its last
answer) and when PicoLink() itself fails.
"""
import contextlib
import io
import os
import random
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time
import traceback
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


def state(m):
    return m.a, m.x, m.y, m.sp, m.p, m.pc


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


ROMS = Path(os.environ.get('ATARI_SHARE', '//nas/share/ATARI800')) / '_sysroms'  # (as the suites)
OS800, OSXL = '0E86D61D', '1F9CD270'    # 400/800 OS rev B NTSC; XL/XE OS rev 2
DIAG = ROOT / 'build' / 'diag-cart-8mbit.car'
LINE, LINES = 114, 262                  # clocks in a scan line, scan lines in a frame (NTSC)
FRAME = LINE * LINES
HOLD800 = 62643                         # 35 ms of clocks (sim.py's 15.7 lines a ms)


def sysrom(crc):
    """The ROM in ROMS by the CRC32 its name ends with."""
    f = next(iter(sorted(ROMS.glob(f'* - CRC {crc}.rom'))), None)
    if f is None:
        raise FileNotFoundError(f'no OS ROM with CRC {crc} in {ROMS} (ATARI_SHARE)')
    return f


def simrun(*args):
    """sim.py's main() run here with these arguments: (its bus cycles, what
    it printed, its exit status). With --cycles the cycles are its cycle
    trace's (--cycletrace to a file of the run's own, read back with
    cycles.TraceReader), without the idle ones, which are only counted
    (got.idle; got.idle_bad the first that isn't clock n of the run, a read
    of $FFFF, or comes after another kind)."""
    import cycles
    got = Kept()
    argv, out, code = sys.argv, io.StringIO(), 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:   # (a run that raised keeps its file open)
        f = Path(d) / 'run.trace'
        sys.argv = ['sim.py', *map(str, args), *(['--cycletrace', str(f)] if '--cycles' in args else [])]
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                sim.main()
        except SystemExit as e:
            code = e.code
        finally:
            sys.argv = argv
        if f.exists():
            with cycles.TraceReader(f) as r:
                for c in r:
                    if c.who != 'idle':
                        got.append(c)
                    else:
                        if got.idle_bad is None and (got or c[:4] != (got.idle, 0xFFFF, 1, 0xFF)):
                            got.idle_bad = c
                        got.idle += 1
    return got, out.getvalue(), code


class Kept(list):
    idle, idle_bad = 0, None


def car8k(path, rom):
    """An 8K cartridge image as a .car (type 1)."""
    path.write_bytes(b'CART' + struct.pack('>III', 1, sum(rom), 0) + bytes(rom))
    return path


# ANTIC, on sim.py's Atari with a program in RAM (no OS: the ROM is the
# simulator's stand-in bytes, the font's too)

def antic_machine(prog, xl=False, org=0x0600, vectors=None, keys=()):
    """(the machine, its ANTIC, its 6502 at org with prog there, the list
    its cycles go to). vectors: {address: byte} of the ROM's vectors."""
    import cycles
    hw = sim.Atari(0xC000, None, False, xl, False, list(keys))
    hw.ram[:0xC000] = bytes((i * 5 + 1) & 0xFF for i in range(0xC000))
    hw.ram[org:org + len(prog)] = bytes(prog)
    hw.romover.update(vectors or {})
    got = []
    hw.cycle_sink = got.append
    an = cycles.Antic(hw, 'xl' if xl else 'ras')
    mpu = cycles.CycleMPU(memory=hw, pc=org, antic=an)
    hw.mpu = mpu
    mpu.sp = 0xFF
    return hw, an, mpu, got


def run_to(mpu, clock):
    while mpu.processorCycles < clock:
        mpu.step()


def poke(regs):
    """LDA #v, STA register for each (register, value)."""
    out = []
    for r, v in regs:
        out += [0xA9, v, 0x8D, r & 0xFF, r >> 8]
    return out


A_HEIGHT = {2: 8, 3: 10, 4: 8, 5: 16, 6: 8, 7: 16, 8: 8, 9: 4, 10: 4, 11: 2, 12: 1, 13: 2, 14: 1,
            15: 1}
A_EVERY = {2: 2, 3: 2, 4: 2, 5: 2, 6: 4, 7: 4, 8: 8, 9: 8, 10: 4, 11: 4, 12: 4, 13: 2, 14: 2, 15: 2}
A_FIRST = {1: 26, 2: 18, 3: 10}         # a character name's first clock: narrow, normal, wide
A_CLOCKS = {1: 64, 2: 80, 3: 96}        # the playfield's clocks


def frame(mem, dl, dmactl, chbase, pmbase, hscrol=0, width_at=None):
    """A frame's DMA by the manual's rules (the module's docstring):
    ({(scan line, cycle): (kind, address)} without the refresh; {scan
    line: [refresh cycles]}). mem(a) is the byte at a. width_at: {scan
    line: the playfield width (DMACTL bits 0-1) from that line on}, where
    it isn't dmactl's all through."""
    out, busy = {}, {y: set() for y in range(LINES)}
    width = dmactl & 3
    y, ms = 8, 0

    def bump(a):
        return a & 0xFC00 | (a + 1) & 0x03FF    # the display list's address counts in its 1K

    def put(y, c, kind, a):
        out[y, c] = (kind, a)
        busy[y].add(c)
    if dmactl & 0x0C:
        one = dmactl & 0x10
        for yy in range(8, 248):
            put(yy, 0, 'missiles', (pmbase & 0xF8) << 8 | 0x300 | yy if one
                else (pmbase & 0xFC) << 8 | 0x180 | yy >> 1)
            if dmactl & 0x08:
                for k in range(4):
                    put(yy, 2 + k, 'player', (pmbase & 0xF8) << 8 | (4 + k) << 8 | yy if one
                        else (pmbase & 0xFC) << 8 | (4 + k) << 7 | yy >> 1)
    while y < 248 and dmactl & 0x20:
        op = mem(dl)
        put(y, 1, 'instruction', dl)
        dl = bump(dl)
        mode = op & 15
        if mode == 0:
            y += (op >> 4 & 7) + 1
            continue
        if mode == 1 or op & 0x40:
            put(y, 6, 'address', dl)
            put(y, 7, 'address', bump(dl))
            a = mem(dl) | mem(bump(dl)) << 8
            dl = bump(bump(dl))
            if mode == 1:
                dl = a
                if op & 0x40:
                    break           # (nothing more to the vertical blank)
                y += 1
                continue
            ms = a
        names = {}
        for row in range(A_HEIGHT[mode]):
            if y >= 248:
                break
            for k in sorted(width_at or ()):
                if k <= y:
                    width = width_at[k]
            tier, late = width, 0
            if tier and op & 0x10:              # horizontal scrolling: a width wider, HSCROL / 2 late
                tier, late = min(3, tier + 1), hscrol >> 1
            if tier:
                for k in range(A_CLOCKS[tier] // A_EVERY[mode]):
                    c = A_FIRST[tier] + late + k * A_EVERY[mode]
                    if mode < 8:
                        if row == 0:
                            if c <= 105:
                                put(y, c, 'name', ms)
                                names[k] = mem(ms)
                            ms = ms & 0xF000 | (ms + 1) & 0x0FFF
                        r = row >> 1 if mode in (5, 7) else row & 7
                        ch = ((chbase & 0xFC) << 8 | (names.get(k, 0) & 0x7F) << 3 | r if mode < 6
                              else (chbase & 0xFE) << 8 | (names.get(k, 0) & 0x3F) << 3 | r)
                        if c + 3 <= 105:
                            put(y, c + 3, 'data', ch)
                    elif row == 0:
                        if c + 2 <= 105:
                            put(y, c + 2, 'byte', ms)
                        ms = ms & 0xF000 | (ms + 1) & 0x0FFF
            y += 1
    refresh = {}
    for yy in range(LINES):
        cyc, waiting, due = [], False, 0
        for c in range(25, 107):
            sched = (c - 25) % 4 == 0 and due < 9
            if sched:
                due += 1
            if c in busy[yy]:
                waiting = waiting or sched      # (one waits; others blocked meanwhile are dropped)
            elif waiting or sched:
                cyc.append(c)
                waiting = False
        refresh[yy] = cyc
    return out, refresh


def frame_check(got, hw, xl, want, refresh, f=1):
    """The frame f of the cycles got against frame()'s: a list of what
    differs (empty: the same)."""
    bad = []
    cyc = [c for c in got if f * FRAME <= c.n < (f + 1) * FRAME]
    if [c.n for c in cyc] != list(range(f * FRAME, (f + 1) * FRAME)):
        return [f'frame {f}: {len(cyc)} bus cycles for its {FRAME} clocks, or out of order']
    have = {(c.n % FRAME // LINE, c.n % LINE): c for c in cyc if c.who == 'dma'}
    ref = {k: c for k, c in have.items() if k[1] in refresh[k[0]] and k not in want}
    for k in sorted(set(want) | set(have) - set(ref)):
        c, w = have.get(k), want.get(k)
        if c is None or w is None or c.addr != w[1] or not c.rw or c.data != hw[w[1]]:
            bad.append(f'line {k[0]} cycle {k[1]}: '
                       + ('no DMA' if c is None else f'DMA R ${c.addr:04X} = ${c.data:02X}')
                       + ', the manual: ' + ('none' if w is None else f'{w[0]} ${w[1]:04X} = ${hw[w[1]]:02X}'))
    for y in range(LINES):
        if sorted(c for (yy, c) in ref if yy == y) != refresh[y]:
            bad.append(f'line {y}: refresh at {sorted(c for (yy, c) in ref if yy == y)}, '
                       f'the manual: {refresh[y]}')
    order = [ref[k] for k in sorted(ref)]
    by_n = {c.n: c for c in cyc}
    for a, b in zip(order, order[1:]):
        if b.addr != (a.addr + 1) & 0xFF:
            bad.append(f'refresh addresses ${a.addr:04X} then ${b.addr:04X} (clock {b.n}): not the count')
            break
    for c in order[1:]:
        v = 0xFF if xl else by_n[c.n - 1].data
        if c.data != v or not c.rw:
            bad.append(f'refresh at clock {c.n}: data ${c.data:02X}, not ${v:02X} (nothing drives the bus)')
            break
    if any(c.who not in ('cpu', 'dma') for c in cyc):
        bad.append(f'who: {sorted({c.who for c in cyc})}')
    return bad


DL, SCREEN = 0x3000, 0x4FB0             # (the screen crosses $5000: its address wraps in its 4K)


def screen(mode, dmactl, xl=False, pm=0x18, hscrol=None, frames=2):
    """A frame of a screen of mode (the module's docstring) with DMACTL:
    what differs from the manual's."""
    m = mode | (0x10 if hscrol is not None else 0)
    dlist = [0x70, 0x70, 0x70, 0x40 | m, SCREEN & 0xFF, SCREEN >> 8, m, m, 0x80 | m,
             0x41, DL & 0xFF, DL >> 8]
    prog = poke([(0xD402, DL & 0xFF), (0xD403, DL >> 8), (0xD409, 0xE0), (0xD407, pm),
                 (0xD404, hscrol or 0), (0xD400, dmactl)]) + [0x4C, 0x1E, 0x06]   # JMP *
    hw, an, mpu, got = antic_machine(prog, xl)
    hw.ram[DL:DL + len(dlist)] = bytes(dlist)
    run_to(mpu, frames * FRAME + 8)
    want, refresh = frame(lambda a: hw[a], DL, dmactl, 0xE0, pm, hscrol or 0)
    return frame_check(got, hw, xl, want, refresh, frames - 1)


def check_dma(mode):
    def check():
        bad, n = [], 0
        for dmactl, name in ((0x21, 'narrow'), (0x22, 'normal'), (0x23, 'wide')):
            for xl in ((False, True) if dmactl == 0x22 else (False,)):
                n += 1
                bad += [f'{name}{", XL/XE" if xl else ""}: {b}' for b in screen(mode, dmactl, xl)]
        for b in bad[:12]:
            print('  ' + b)
        return not bad, f'{len(bad)} differ' if bad else f'{n} frames'
    return check


def check_dma_pm():
    bad = []
    for dmactl, name in ((0x3E, 'players and missiles, one line'), (0x2E, 'two lines'),
                         (0x26, 'missiles alone'), (0x2A, 'players (the missiles with them)')):
        bad += [f'{name}: {b}' for b in screen(2, dmactl)]
    for hs in (0, 6, 15):
        for dmactl in (0x21, 0x22, 0x23):
            for mode in (2, 6, 8, 15):
                bad += [f'mode {mode:X}, DMACTL ${dmactl:02X}, HSCROL {hs}: {b}'
                        for b in screen(mode, dmactl, hscrol=hs)]
    for b in bad[:12]:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def nops(n):
    return [0xEA] * n


def lines_of(got):
    """[(scan line counted from the clock's 0, cycle, the Cycle)]."""
    return [(c.n // LINE, c.n % LINE, c) for c in got]


def fmt_n(cyc):
    return ' '.join(f'{c.n % LINE}:{c.who[0]}{"R" if c.rw else "W"}${c.addr:04X}' for c in cyc)


def check_dmactl():
    """DMACTL $20 (the display list alone) to $22 on a chosen cycle of scan
    line 35, the fourth of a mode 2 line (every mode line with an LMS)."""
    bad = []
    for at, late in ((3, False), (16, False), (17, True)):
        dlist = [0x70, 0x70, 0x70] + [0x42, SCREEN & 0xFF, SCREEN >> 8] * 6 + [0x41, DL & 0xFF, DL >> 8]
        # after the WSYNC's NOP (its last cycle 105): to cycle 113, then to the write's cycle
        burn = {3: nops(4), 16: nops(4) + nops(5) + [0x24, 0x80], 17: nops(4) + nops(7)}[at]
        prog = (poke([(0xD402, DL & 0xFF), (0xD403, DL >> 8), (0xD409, 0xE0), (0xD400, 0x20)])
                + [0xAD, 0x0B, 0xD4, 0xC9, 17, 0xD0, 0xF9,      # LDA VCOUNT / CMP #17 / BNE
                   0xA9, 0x22, 0x8D, 0x0A, 0xD4, 0xEA]          # LDA #$22 / STA WSYNC / NOP
                + burn + [0x8D, 0x00, 0xD4])                    # STA DMACTL
        prog += [0x4C, (0x600 + len(prog)) & 0xFF, 0x06]        # JMP *
        hw, an, mpu, got = antic_machine(prog)
        hw.ram[DL:DL + len(dlist)] = bytes(dlist)
        run_to(mpu, FRAME + 8)
        wr = [(y, x) for y, x, c in lines_of(got) if c.addr == 0xD400 and not c.rw and c.data == 0x22]
        if wr != [(35, at)]:
            bad.append(f'cycle {at}: DMACTL written at (line, cycle) {wr}, not (35, {at}): the check\'s timing')
            continue
        want, refresh = frame(lambda a: hw[a], DL, 0x20, 0xE0, 0, width_at={0: 0, 36 if late else 35: 2})
        bad += [f'written on cycle {at}: {b}' for b in frame_check(got, hw, False, want, refresh, 0)]
    for b in bad[:12]:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def check_wsync():
    bad = []
    # 1: the write anywhere, then on cycle 109 (too late: the next line's 105), on 103 and on 104
    prog = ([0xA9, 0x00, 0x8D, 0x0A, 0xD4, 0xEA,                # LDA #0 / STA WSYNC / NOP
             0x8D, 0x0A, 0xD4, 0xEA]                            # STA WSYNC (from 106: on 109) / NOP
            + [0x24, 0x80] + nops(48) + [0x8D, 0x0A, 0xD4, 0xEA]   # 99 cycles: STA WSYNC on 103 / NOP
            + nops(50) + [0x8D, 0x0A, 0xD4, 0xEA]               # 100 cycles: on 104 / NOP
            + [0x4C, 0x00, 0x07])
    hw, an, mpu, got = antic_machine(prog)
    hw.ram[0x700:0x703] = bytes([0x4C, 0x00, 0x07])
    run_to(mpu, 8 * LINE)
    cyc = lines_of(got)
    wr = [i for i, (y, x, c) in enumerate(cyc) if c.addr == 0xD40A and not c.rw]
    if [cyc[i][1] for i in wr[1:]] != [109, 103, 104]:
        bad.append(f'WSYNC written on cycles {[cyc[i][1] for i in wr]}: after the first, 109, 103 and 104 '
                   '(the halt ends at 105, the next instruction starts at 106)')
    else:
        for i, lines in zip(wr[1:], (1, 0, 1)):     # (the halt ends in the line after the write's, or its own)
            y, x, w = cyc[i]
            end = (y + lines) * LINE + 105
            after = [c for c in got if w.n < c.n <= end + 1]
            cpu = [c for c in after if c.who == 'cpu']
            op = cpu[0]                             # the NOP's opcode, on the one cycle more
            if (op.n != w.n + 1 or [c.n for c in after] != list(range(w.n + 1, end + 2))
                    or any((c.addr, c.rw) != (op.addr + 1, 1) for c in cpu[1:-1])
                    or cpu[-2].n != end or (cpu[-1].addr, cpu[-1].n) != (op.addr + 1, end + 1)
                    or any((c.who == 'dma') != (25 <= c.n % LINE <= 57 and c.n % LINE % 4 == 1) for c in after)):
                bad.append(f'WSYNC written on cycle {x}: not the next cycle the opcode at ${op.addr:04X}, then '
                           f'${op.addr + 1:04X} read on every cycle ANTIC leaves to clock {end} (cycle 105), and '
                           f'the next opcode at 106: {fmt_n(after[:6])} ... {fmt_n(after[-4:])}')
    # 2: ANTIC (refresh, cycle 25) has the cycle after the write (on 24): the next instruction
    # is held from its opcode, which is fetched on 105
    prog = ([0xA9, 0x00, 0x8D, 0x0A, 0xD4, 0xEA]
            + [0x24, 0x80] + nops(13) + [0x8D, 0x0A, 0xD4, 0xEA, 0xEA, 0x4C, 0x00, 0x07])
    hw, an, mpu, got = antic_machine(prog)
    hw.ram[0x700:0x703] = bytes([0x4C, 0x00, 0x07])
    run_to(mpu, 5 * LINE)
    cyc = lines_of(got)
    wr = [i for i, (y, x, c) in enumerate(cyc) if c.addr == 0xD40A and not c.rw]
    y, x, w = cyc[wr[1]]
    end = y * LINE + 105
    after = [c for c in got if w.n < c.n <= end + 1]
    cpu = [c for c in after if c.who == 'cpu']
    nop = 0x600 + len(prog) - 5
    if (x != 24 or after[0].who != 'dma' or any(c.addr != nop for c in cpu[:-1])
            or cpu[-2].n != end or (cpu[-1].addr, cpu[-1].n) != (nop + 1, end + 1)
            or [c.n for c in after] != list(range(w.n + 1, end + 2))):
        bad.append(f'WSYNC written on cycle {x} (24: refresh has 25): not the opcode at ${nop:04X} read on every '
                   f'cycle ANTIC leaves to cycle 105, its next byte at 106: {fmt_n(after[:5])} ... {fmt_n(after[-3:])}')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def sequences(got, vec):
    """The 6502's interrupt sequences through the vector at vec in got:
    [the 7 cycles of each], or a string saying what is wrong with one."""
    cpu = [c for c in got if c.who == 'cpu']
    out = []
    for i, c in enumerate(cpu):
        if c.addr == vec:
            s = cpu[i - 5:i + 2]
            pc, sp = s[0].addr, s[2].addr
            if ([(x.addr, x.rw) for x in s] != [(pc, 1), (pc, 1), (sp, 0), (0x100 | (sp - 1) & 0xFF, 0),
                                                (0x100 | (sp - 2) & 0xFF, 0), (vec, 1), (vec + 1, 1)]
                    or (s[2].data, s[3].data) != (pc >> 8, pc & 0xFF) or sp >> 8 != 1):
                return f'the sequence through ${vec:04X} at clock {c.n}: {fmt_n(s)}'
            out.append(s)
    return out


# PHA / LDA NMIST / STA $0500,X / INX / PLA / RTI
HANDLER = [0x48, 0xAD, 0x0F, 0xD4, 0x9D, 0x00, 0x05, 0xE8, 0x68, 0x40]


def check_nmi():
    bad = []
    dlist = [0x70, 0x70, 0xF0, 0x41, DL & 0xFF, DL >> 8]    # the DLI on scan line 31
    for nmien, want in ((0xC0, [(31, 0x9F), (248, 0x5F)]), (0x40, [(248, 0x5F)]), (0x80, [(31, 0x9F)]),
                        (0x00, [])):
        prog = ([0xA2, 0x00] + poke([(0xD402, DL & 0xFF), (0xD403, DL >> 8), (0xD400, 0x20),
                                     (0xD40E, nmien)]) + [0x4C, 0x16, 0x06])
        hw, an, mpu, got = antic_machine(prog, vectors={0xFFFA: 0x00, 0xFFFB: 0x07})
        hw.ram[0x700:0x700 + len(HANDLER)] = bytes(HANDLER)
        hw.ram[DL:DL + len(dlist)] = bytes(dlist)
        run_to(mpu, FRAME + 8)
        seqs = sequences(got, 0xFFFA)
        if isinstance(seqs, str):
            bad.append(f'NMIEN ${nmien:02X}: {seqs}')
            continue
        where = [(s[0].n // LINE, s[0].n % LINE) for s in seqs]
        # the first instruction boundary on cycle 10 or later: the loop's JMP (3 cycles, no DMA
        # on those cycles of these lines) puts it on 10, 11 or 12
        if [y for y, x in where] != [y for y, v in want] or any(not 10 <= x <= 12 for y, x in where):
            bad.append(f'NMIEN ${nmien:02X}: NMIs begun at (line, cycle) {where}, not lines '
                       f'{[y for y, v in want]}, at the first boundary from cycle 10')
        for s in seqs:
            prev = [c for c in got if c.n == s[0].n - 3][0]
            if (prev.addr, prev.who) != (0x616, 'cpu') or [c.n for c in s] != list(range(s[0].n, s[0].n + 7)):
                bad.append(f'NMIEN ${nmien:02X}: the NMI at clock {s[0].n} not at an instruction boundary, '
                           'or not 7 cycles in a row')
            if s[4].data & 0x10:
                bad.append(f'NMIEN ${nmien:02X}: P pushed with B set (${s[4].data:02X})')
        seen = list(hw.ram[0x500:0x500 + len(seqs)])
        if seen != [v for y, v in want]:
            bad.append(f'NMIEN ${nmien:02X}: NMIST read {[f"${v:02X}" for v in seen]} in the handler, '
                       f'not {[f"${v:02X}" for y, v in want]}')
        if hw.nmis != sum(1 for y, v in want if y == 248):
            bad.append(f'NMIEN ${nmien:02X}: {hw.nmis} VBIs counted')
        if an.nmist | 0x1F != 0x5F:
            bad.append(f'NMIEN ${nmien:02X}: NMIST ${an.nmist | 0x1F:02X} after line 248, not $5F (the bit '
                       'is set whatever NMIEN has)')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def check_irq():
    bad = []
    key = 300                               # the scan line a key goes down on
    for cli in (True, False):
        prog = [0xA9, 0x40, 0x8D, 0x0E, 0xD2, 0x58 if cli else 0x78, 0x4C, 0x06, 0x06]   # IRQEN $40 / CLI / JMP *
        hw, an, mpu, got = antic_machine(prog, vectors={0xFFFE: 0x00, 0xFFFF: 0x07},
                                         keys=[(key, key + 4000)])
        hw.ram[0x700:0x706] = bytes([0xA9, 0x00, 0x8D, 0x0E, 0xD2, 0x40])   # LDA #0 / STA IRQEN / RTI
        run_to(mpu, FRAME * 2)
        seqs = sequences(got, 0xFFFE)
        if isinstance(seqs, str):
            bad.append(seqs)
        elif not cli:
            if seqs:
                bad.append(f'{len(seqs)} IRQs taken with I set')
        elif len(seqs) != 1:
            bad.append(f'{len(seqs)} IRQs for one key (IRQEN cleared in the handler)')
        else:
            s = seqs[0]
            if not key * LINE <= s[0].n < key * LINE + 3 or [c.n for c in s] != list(range(s[0].n, s[0].n + 7)):
                bad.append(f'the IRQ begun at clock {s[0].n} (line {s[0].n // LINE}, cycle {s[0].n % LINE}), '
                           f'not at the first instruction boundary of line {key}')
            if s[4].data & 0x14:
                bad.append(f'P pushed ${s[4].data:02X}: B or I set')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def check_reset_hold():
    bad = []
    for name, crc, opts, hold in (('400/800', OS800, [], HOLD800),
                                  ('400/800 --resethold 10', OS800, ['--resethold', '10'], 17898),
                                  ('XL/XE', OSXL, ['--xl'], 536940)):
        rom = sysrom(crc)
        got, out, code = simrun(DIAG, '--osrom', rom, '--cycles', '--until', hold / LINE / 15.7 / 1000 + 0.002,
                                *opts)
        if code:
            bad.append(f'{name}: sim.py exit {code}: {out.strip()[-200:]}')
            continue
        if got.idle != hold or got.idle_bad is not None or len(got) < 20:
            bad.append(f'{name}: not {hold} idle clocks first (reads of $FFFF, nothing selected), then '
                       f'none: {got.idle} idle cycles, the first wrong one {got.idle_bad}')
            continue
        img = rom.read_bytes()
        vec = img[-4] | img[-3] << 8
        cpu = [c for c in got if c.who == 'cpu'][:8]
        seq = [(c.addr, c.rw) for c in cpu]
        pc, sp = cpu[0].addr, cpu[2].addr
        if (seq[:7] != [(pc, 1), (pc, 1), (sp, 1), (0x100 | (sp - 1) & 0xFF, 1), (0x100 | (sp - 2) & 0xFF, 1),
                        (0xFFFC, 1), (0xFFFD, 1)] or sp >> 8 != 1
                or (cpu[5].data, cpu[6].data) != (img[-4], img[-3]) or seq[7] != (vec, 1)):
            bad.append(f'{name}: after the hold not the reset\'s 7 cycles to $FFFC/$FFFD (${img[-4]:02X}, '
                       f'${img[-3]:02X}) and the opcode at ${vec:04X}: '
                       + ' '.join(f'R${a:04X}' if rw else f'W${a:04X}' for a, rw in seq))
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def subseq(cyc, want):
    """want, [(address, R/W)], in order in cyc (other cycles between)."""
    i = 0
    for c in cyc:
        if i < len(want) and (c.addr, 'R' if c.rw else 'W') == want[i]:
            i += 1
    return i == len(want)


def check_os_cold():
    bad = []
    car = DIAG.read_bytes()[16:]
    start = car[0x1FFE] | car[0x1FFF] << 8
    show = lambda seq: ' '.join(f'{rw}${a:04X}' for a, rw in seq)
    with tempfile.TemporaryDirectory() as d:
        rom = bytearray(0x2000)                 # a plain cartridge: init an RTS, its start a loop
        rom[0:3], rom[0x10] = bytes([0x4C, 0x00, 0xA0]), 0x60
        rom[0x1FFA:0x2000] = bytes([0x00, 0xA0, 0x00, 0x04, 0x10, 0xA0])
        plain = car8k(Path(d) / 'plain8k.car', rom)
        for name, crc, opts in (('400/800', OS800, []), ('XL/XE', OSXL, ['--xl', '--resethold', '35'])):
            xl = bool(opts)
            # the diag cartridge: the check, then its first instruction from ($BFFE)
            got, out, code = simrun(DIAG, '--osrom', sysrom(crc), '--cycles', '--until', 0.2, *opts)
            cpu = [c for c in got if c.who == 'cpu']
            ent = next((i for i, c in enumerate(cpu) if c.addr == 0xBFFF), None)
            if code or ent is None:
                bad.append(f'{name}: the diag cartridge: sim.py exit {code}, ($BFFE) '
                           f'{"not " if ent is None else ""}read: {out.strip()[-200:]}')
                continue
            win = [(c.addr, 'R' if c.rw else 'W') for c in cpu[:ent + 2]
                   if 0xA000 <= c.addr < 0xC000 or c.addr == 0xD013]
            want = ([(0xD013, 'R'), (0xBFFC, 'R'), (0xBFFD, 'R'), (0xBFFE, 'R'), (0xBFFF, 'R'), (start, 'R')]
                    if xl else
                    [(0xBFFC, 'R'), (0xBFFC, 'R'), (0xBFFC, 'W'), (0xBFFC, 'W'), (0xBFFC, 'R'), (0xBFFD, 'R'),
                     (0xBFFE, 'R'), (0xBFFF, 'R'), (start, 'R')])
            if win != want:
                bad.append(f'{name}: the diag cartridge: its window\'s cycles to its start {show(win)}, '
                           f'not {show(want)}')
            elif not xl:
                inc = [c.data for c in cpu[:ent] if c.addr == 0xBFFC]
                if inc != [car[0x1FFC]] * 3 + [(car[0x1FFC] + 1) & 0xFF, car[0x1FFC]]:
                    bad.append(f'{name}: INC $BFFC\'s data {inc}')
            if any(not c.rw and 0x200 <= c.addr < 0xC000 and c.addr != 0xBFFC for c in cpu[:ent]):
                bad.append(f'{name}: RAM written before the diag cartridge\'s start')
            # a plain cartridge: the RAM sizing, its init and its start
            got, out, code = simrun(plain, '--osrom', sysrom(crc), '--cycles', '--until', 1.6 if xl else 0.6,
                                    *opts)
            cpu = [c for c in got if c.who == 'cpu']
            if code or not cpu:
                bad.append(f'{name}: a plain cartridge: sim.py exit {code}: {out.strip()[-200:]}')
                continue
            # each step's first byte (rev B: every 4K from $1000; XL/XE rev 2: every page from
            # $2800): read, its complement written ((zp),Y: the address read first), read
            # back, and the byte written back; at $A000 the cartridge, which doesn't keep it
            step, per = (0x100, 'RRWRRWR') if xl else (0x1000, 'RRWRRW')
            first = 0x2800 if xl else 0x1000
            sizing = [(a, rw) for a in range(first, 0xA000, step) for rw in per]
            page = [c for c in cpu if c.addr % step == 0 and first <= c.addr <= 0xA000]
            if [(c.addr, 'R' if c.rw else 'W') for c in page[:len(sizing)]] != sizing:
                bad.append(f'{name}: a plain cartridge: the RAM sizing\'s cycles begin '
                           f'{show([(c.addr, "R" if c.rw else "W") for c in page[:14]])}')
            wrote = [c.data for c in page[:len(per)] if not c.rw]
            if len(wrote) != 2 or wrote[0] ^ wrote[1] != 0xFF:
                bad.append(f'{name}: a plain cartridge: ${first:04X} written {wrote}: not a byte\'s '
                           'complement, then the byte')
            top = [c for c in page[len(sizing):] if c.addr == 0xA000][:4]
            if [(c.rw, c.data) for c in top if not c.rw] != [(0, rom[0] ^ 0xFF)]:
                bad.append(f'{name}: a plain cartridge: at $A000 not one write, of its byte\'s complement: '
                           f'{show([(c.addr, "R" if c.rw else "W") for c in top])}')
            if not subseq(cpu, [(0xBFFE, 'R'), (0xBFFF, 'R'), (0xA010, 'R'), (0xBFFA, 'R'), (0xBFFB, 'R'),
                                (0xA000, 'R'), (0xA001, 'R'), (0xA002, 'R'), (0xA000, 'R')]):
                bad.append(f'{name}: a plain cartridge: not its init through ($BFFE) and its start through ($BFFA)')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def banks(out, label):
    ln = next((x for x in out.splitlines() if x.startswith(label + ':')), '')
    return re.findall(r'(?:bank \d+|off)(?: A=\d+)?', ln)


def check_car():
    rom = sysrom(OS800)
    run = lambda *x: subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(DIAG), '--osrom', str(rom),
                                     '--until', '5.5', *x], capture_output=True, text=True, timeout=900)
    plain, cyc = run(), run('--cycles')
    if plain.returncode or cyc.returncode:
        return False, f'sim.py exit {plain.returncode}, with --cycles {cyc.returncode}: {cyc.stderr.strip()[-300:]}'
    a, b = banks(plain.stdout, 'cartridge'), banks(cyc.stdout, 'cartridge')
    n = min(len(a), len(b))
    if n < 3 or a[:n] != b[:n]:
        return False, f'cartridge: the banks {b} with --cycles, {a} without'
    wa, wb = banks(plain.stdout, 'cartridge A'), banks(cyc.stdout, 'cartridge A')
    if [w.split(' A=')[0] for w in wb] != b or wa[1:n] != wb[1:n]:
        # (the first bank's A is the machine's at the cartridge's start: the OS's, where a plain run has 0)
        return False, f'cartridge A: {wb} with --cycles (cartridge: {b}), {wa} without'
    return True, f'{n} banks: {", ".join(wb[:n])}'


# VCOUNT's one-cycle top (the specific-diagnoses plan's Task V1). On the
# frame's last scan line, cycle 111 reads the count one past its end, 131 on
# NTSC and 156 on PAL, and 0 from cycle 112 (cycles.py's Antic.read; the
# Altirra Hardware Reference Manual's 4.10, "End-of-frame anomaly"; the fault
# core's antic.vhdl:1038 and :771/:778). The ANTIC checks that read VCOUNT in
# a loop with no line sync, stage A's (ch_v, src/deadtest/chips.asm) and the
# suite's chipchk (src/common/chipchk.asm), land a read there now and then:
# where depends on the loop's phase against the frame. Since V1 the read is
# counted, not a top (a try fails when it came more often than its frames
# and one: V1's second fix round), so the screens read as
# they always did: whether a read landed is seen at the read itself (a tap
# on Antic.read, or the cycle sink).
VT_HOLDS = 36           # cyc-vcount-top: reset holds a clock apart, on each machine (the runs
                        # that land come in clusters about 23 holds apart on the 400/800, 35 on
                        # the XL/XE, gaps of 30 at most: 2026-12-13, Task V1's build)
VT_PHASES = 40          # cyc-vcount-top-code: start clocks a clock apart, each check and video
VT_ROW12 = 'ANTIC OK  GTIA OK  POKEY OK  PIA OK'
VT_ROW14 = 'VCOUNT TOP 130  GTIA FLAG NTSC  TRIES 1'
VT_HOLDXL = 536940      # (an XL/XE's 300 ms: cyc-reset-hold's)
# sim.py's main() with Antic.read tapped: the PC of each read of VCOUNT that
# gives the one-cycle top (131), printed at the end ("vt: $PC ..."; the PC
# as py65 holds it while an absolute operand is read: the instruction's + 1)
VT_TAP = """import sys
sys.path.insert(0, sys.argv[1])
import cycles, sim
seen, read = [], cycles.Antic.read
def tap(self, a):
    v = read(self, a)
    if (a & 15) == 11 and v == cycles.LINES >> 1:
        seen.append(self.mpu.pc)
    return v
cycles.Antic.read = tap
sys.argv = ['sim.py'] + sys.argv[2:]
try:
    sim.main()
finally:
    print('vt:', ' '.join(f'${pc:04X}' for pc in seen), flush=True)
"""


def vt_run(xl, k):
    """sim.py --cycles on the diag cartridge from power-on, its reset hold k
    clocks longer than the machine's own, to 0.05 s after the dead test's
    first results screen, VCOUNT's reads tapped (VT_TAP): (the idle clocks,
    row 12, row 14, [the PC of each read of 131], the output)."""
    hold = (VT_HOLDXL if xl else HOLD800) + k
    ms = (hold + 0.25) / (sim.LINES_PER_MS * LINE)     # (sim.py rounds ms x 15.7 x 114 to a clock)
    out = subprocess.run([sys.executable, '-c', VT_TAP, str(TOOLS), str(DIAG), '--cycles', '--osrom',
                          str(sysrom(OSXL if xl else OS800)), *(['--xl'] if xl else []),
                          '--resethold', f'{ms:.9f}', '--seconds', '0.05', '--until', '8'],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout
    rows = {ln[:3]: ln[3:].rstrip() for ln in (final_screen(out) or '').splitlines()}
    idle = re.search(r'^cycles: .*, idle (\d+)$', out, re.M)
    vt = re.search(r'^vt:(.*)$', out, re.M)
    return (int(idle[1]) if idle else None, rows.get('12|'), rows.get('14|'),
            [int(x[1:], 16) for x in vt[1].split()] if vt else None, out)


def check_vcount_top():
    """cyc-vcount-top: the dead test's ANTIC check on the build's cartridge,
    the real OS, sim.py --cycles, from power-on to its first results screen,
    on both machines, the reset hold moved a clock at a time (VT_HOLDS): that
    moves ch_v's reads against the frame. Every run: row 12 all OK, row 14
    VCOUNT TOP 130, GTIA FLAG NTSC, TRIES 1; and on each machine some run
    where stage A's ANTIC check read 131 (its code, chips to ch_g, in any of
    stage A's banks: the tap's PC), whose try passed all the same. Before
    Task V1 such a run failed its try (TRIES 2 or 3)."""
    from concurrent.futures import ThreadPoolExecutor
    build = ROOT / 'build'
    spans = [(sa['RA.CHIPS'], sa['RA.CH_G']) for sa in (labels(build / f'dead{b}.lab')
                                                       for b in stagea_banks(build))]
    jobs = [(xl, k) for xl in (False, True) for k in range(VT_HOLDS)]
    with ThreadPoolExecutor(max(1, min(8, (os.cpu_count() or 2) // 2))) as ex:
        runs = dict(zip(jobs, ex.map(lambda j: vt_run(*j), jobs)))
    bad, said = [], []
    for xl in (False, True):
        name, hold, hits = ('XL/XE', VT_HOLDXL, []) if xl else ('400/800', HOLD800, [])
        for k in range(VT_HOLDS):
            idle, r12, r14, vt, out = runs[xl, k]
            if idle != hold + k or r12 != VT_ROW12 or r14 != VT_ROW14 or vt is None:
                bad.append(f'{name}, the reset hold {k} clocks longer ({idle} idle): row 12 "{r12}", '
                           f'row 14 "{r14}"' + ('' if r14 and vt is not None else f': {out.strip()[-300:]}'))
            elif any(lo <= pc < hi for pc in vt for lo, hi in spans):
                hits.append(k)
        if not hits:
            bad.append(f'{name}: no passing run\'s ANTIC check read 131 (nothing proved there; widen '
                       'VT_HOLDS)')
        said.append(f'{name}: {VT_HOLDS} holds, 131 read and TRIES 1 at +{",".join(map(str, hits)) or "none"}')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else '; '.join(said)


def stagea_banks(build):
    """Stage A's three banks, DEADBK + 2 to + 4 (build.py's: 7-9 before the
    bank-budget study's BB1, 6-8 since), DEADBK from bank 1's label file's
    MADS command line (cart8m-sysa.lab: -d:DEADBK=N)."""
    m = re.search(r' -d:DEADBK=(\d+)', (build / 'cart8m-sysa.lab').read_text(encoding='latin-1')[:4096])
    return [int(m[1]) + k for k in (2, 3, 4)]


def labels(lab):
    """A MADS label table (-t) as {name: address}."""
    return {m[2]: int(m[1], 16) for m in re.finditer(r'^[0-9A-F]{2}\t([0-9A-F]{4})\t(\S+)$', lab.read_text(),
                                                     re.M)}


# cyc-vcount-top-code's faults, each a stuck bit of VCOUNT's reads (sim.py's
# --vcountbit; Task V1's review, I1): (name, PAL, AND mask, OR mask). Each
# must read ANTIC bad at every start. Before V1's count rule (ff1b78b) the
# first two always passed (NTSC's 130, or 129, read as 131: a top of 131
# with a wrap), the PAL ones on any try that landed on 156 (155 read as 154
# or 153, 156 as 156)
VT_FAULTS = (('NTSC bit 0 stuck at 1', False, 0xFF, 0x01),
             ('NTSC bit 1 stuck at 1', False, 0xFF, 0x02),
             ('PAL bit 0 stuck at 0', True, 0xFE, 0x00),
             ('PAL bit 1 stuck at 0', True, 0xFD, 0x00))
# starts at the frame's line pair v (a VCOUNT wait), then d cycles (the
# re-review of V1's fix round, I2): chipchk's good chip at every 3rd pair,
# VT_SCREEN_D cycles in; the faults' (both copies) at fewer: NTSC's fail
# whatever lands, PAL's must meet a landing somewhere
VT_SCREEN_D = (0, 7, 13, 19, 26)
VT_FAULT_STARTS = {False: [(v, 0) for v in (0, 45, 90, 129)],
                   True: [(v, d) for v in range(0, 156, 6) for d in (0, 13)]}
# the suite's screen (common/screen.asm's scr_on): 3 blank lines' rows, a
# mode 2 row with its LMS, 23 more, the jump back; DMACTL $22. Here at
# $23C0, its text at $2000, CHBASE $E0, CHACTL 2
VT_DL = 0x23C0
VT_SCREEN = bytes([0x70, 0x70, 0x70, 0x42, 0x00, 0x20] + [0x02] * 23 + [0x41, VT_DL & 0xFF, VT_DL >> 8])


VT_CASES = []


def vt_cases():
    """cyc-vcount-top-code's two copies of the check, from the build (read
    once a process): (name, its address, its bytes, its entry, pokes, {stop:
    verdict}, where the tries, the top, the count and the frames are)."""
    if not VT_CASES:
        VT_CASES.extend(vt_read_cases())
    return VT_CASES


def vt_read_cases():
    build = ROOT / 'build'
    a = stagea_banks(build)[0]                       # (stage A's first bank, at $A000;
    sa, ck = labels(build / f'dead{a}.lab'), labels(build / 'cart8m-syskb.lab')   # chipchk:
    dead = (build / f'dead{a}.bin').read_bytes()     # test 2's bank since BB1)
    return (("stage A's chips", sa['RA.RBEG'], dead[sa['RA.TMPL'] - 0xA000:][:sa['RA.REND'] - sa['RA.RBEG']],
             sa['RA.CHIPS'], {sa['RA.R_ROMBAD']: 0},
             {sa['RA.CH_GC']: 'ok', sa['RA.CH_GB']: 'GTIA bad', sa['RA.CH_GK']: 'ANTIC bad'},
             sa['RA.R_TRY'], sa['RA.R_VTOP'], sa['RA.R_VCNT'], sa['RA.R_WRAP']),
            ('chipchk', 0xA000, (build / 'cart8m-syskb.bin').read_bytes(), ck['CHIPCHK'], {ck['DISPOK']: 1},
             {ck['CK_GC']: 'ok', ck['CK_GB']: 'GTIA bad', ck['CK_P']: 'ANTIC bad'}, ck['CKTRY'], ck['CKTOP'],
             ck['CKCNT'], ck['CKWRAP']))


def vt_code_run(job):
    """One start of one copy on cycles.Antic (a process pool's job: job is
    (case index, PAL, AND mask, OR mask, v, d, the one-cycle top, the
    screen)): (verdict, tries, top, VCOUNT's reads of the one-cycle top,
    the last try's count and frames). The start: with v None, d cycles
    from power-on (NOPs, one BIT zp when odd); else a new frame's line pair
    v, then d cycles. With the screen, the suite's (VT_SCREEN) first. The
    stuck bit, if any, from the check's entry (the waits before read the
    chip as it is)."""
    import cycles
    i, pal, vand, vor, v, d, one, screen = job
    name, org, code, start, pokes, stops, at_try, at_top, at_cnt, at_wrap = vt_cases()[i]
    prog = []
    if screen:
        prog += poke([(0xD402, VT_DL & 0xFF), (0xD403, VT_DL >> 8), (0xD409, 0xE0), (0xD401, 2), (0xD400, 0x22)])
    if v is not None:                               # VCOUNT not 0, then 0, then v
        prog += [0xAD, 0x0B, 0xD4, 0xF0, 0xFB, 0xAD, 0x0B, 0xD4, 0xD0, 0xFB,
                 0xAD, 0x0B, 0xD4, 0xC9, v, 0xD0, 0xF9]
    prog += [0x24, 0x80] * (d % 2) + [0xEA] * ((d - 3 * (d % 2)) // 2) + [0x4C, start & 0xFF, start >> 8]
    seen = []
    lines, cycles.LINES = cycles.LINES, 312 if pal else 262
    try:
        hw, an, mpu, _ = antic_machine(prog)
        hw.cycle_sink = lambda c: c[1] == 0xD40B and c[3] == one and seen.append(c[0])
        hw.pal = pal
        if screen:
            hw.ram[VT_DL:VT_DL + len(VT_SCREEN)] = VT_SCREEN
        hw.ram[org:org + len(code)] = code
        for a, x in pokes.items():
            hw.ram[a] = x
        armed = (vand, vor) == (0xFF, 0)
        while mpu.pc not in stops and mpu.processorCycles < 3_000_000:
            if not armed and mpu.pc == start:       # the stuck bit, on ANTIC's VCOUNT read
                read = an.read
                an.read = lambda a: read(a) & vand | vor if (a & 15) == 11 else read(a)
                armed = True
            mpu.step()
    finally:
        cycles.LINES = lines
    return (stops.get(mpu.pc, 'no verdict'), hw.ram[at_try], hw.ram[at_top], len(seen), hw.ram[at_cnt],
            hw.ram[at_wrap])


def check_vcount_top_code():
    """cyc-vcount-top-code: the two checks' own code, alone on cycles.Antic
    (antic_machine: no OS), each as it runs: stage A's chips (its RAM code,
    from stage A's first bank's template, at RB $0400) with DMA off (stage
    A turns it off), started VT_PHASES clocks apart; the suite's chipchk
    (the chips' bank, test 2's since BB1, at $A000, DISPOK 1) with the
    suite's screen up (VT_SCREEN: its 24
    mode 2 rows' DMA make a try 3.9-4.0 frames on NTSC, where chipchk's
    count of a good chip's one-cycle tops reaches 4, its frames and one at
    most), started at every 3rd line pair of the frame, VT_SCREEN_D cycles
    in. NTSC and PAL (cycles.py's Antic is NTSC's; PAL here is the same
    Antic with 312 lines: VCOUNT 0-155, 156 on the last line's cycle 111).
    A good chip, every start: ANTIC passed in one try with the frame's top
    kept, 130 (155), and GTIA's flag agreed (the pass's label reached); and
    some start read 131 (156), the cycle sink's, its try passing all the
    same. Each of VT_FAULTS: ANTIC bad (three tries failed) at every start
    of VT_FAULT_STARTS (NTSC's 4, PAL's 52), on both copies; the PAL ones
    with some start that read 156 (the try the rule before the count
    passed). The runs share a process pool (8 at
    most)."""
    from concurrent.futures import ProcessPoolExecutor
    names = [c[0] for c in vt_cases()]
    jobs = []
    for pal, one in ((False, 131), (True, 156)):
        jobs += [(0, pal, 0xFF, 0, None, k + 2, one, False, 'good') for k in range(VT_PHASES)]
        jobs += [(1, pal, 0xFF, 0, v, d, one, True, 'good')
                 for v in range(0, (155 if pal else 130) + 1, 3) for d in VT_SCREEN_D]
    for fault, pal, vand, vor in VT_FAULTS:
        one = 156 if pal else 131
        jobs += [(i, pal, vand, vor, v, d, one, i == 1, fault) for i in (0, 1) for v, d in VT_FAULT_STARTS[pal]]
    with ProcessPoolExecutor(max(1, min(8, (os.cpu_count() or 2) // 2))) as ex:
        res = list(ex.map(vt_code_run, [j[:8] for j in jobs], chunksize=4))
    bad, said = [], []
    groups = {}
    for (i, pal, vand, vor, v, d, one, screen, fault), r in zip(jobs, res):
        groups.setdefault((names[i] + (" (the suite's screen)" if screen else ''), fault, pal, one),
                          []).append((d if v is None else f'{v}+{d}', r))
    for (name, fault, pal, one), rs in groups.items():
        video = 'PAL' if pal else 'NTSC'
        if fault == 'good':
            top = 155 if pal else 130
            odd = [f'{s}: {how}, tries {t}, top {got}, {n} read, count {c}, frames {w}'
                   for s, (how, t, got, n, c, w) in rs if how != 'ok' or t != 1 or got != top]
            hits = [n for s, (how, t, got, n, c, w) in rs if n and how == 'ok' and t == 1 and got == top]
            if odd:
                bad.append(f'{name}, {video}, started at ' + '; '.join(odd))
            if not hits:
                bad.append(f'{name}, {video}: no passing start read {one} (nothing proved there; widen '
                           'the starts)')
            said.append(f'{name} {video}: {one} read in {len(hits)} of {len(rs)} starts, at most {max(hits or [0])}'
                        f' in one; the count at most {max(c for s, (how, t, got, n, c, w) in rs)}, under its '
                        f'frames and one by {min(w + 1 - c for s, (how, t, got, n, c, w) in rs)} or more')
        else:
            odd = [f'{s}: {how}, tries {t}, top {got}, {n} read'
                   for s, (how, t, got, n, c, w) in rs if how != 'ANTIC bad']
            hits = [s for s, (how, t, got, n, c, w) in rs if n]
            if odd:
                bad.append(f'{name}, {fault}, not ANTIC bad, started at ' + '; '.join(odd))
            if pal and not hits:
                bad.append(f'{name}, {fault}: no start read {one} (the case the rule before the count '
                           'let through not met; widen the starts)')
            said.append(f'{name} {fault}: ANTIC bad at {len(rs)} starts' + (f' ({one} read at {len(hits)})'
                                                                              if pal else ''))
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else '; '.join(said)


# A loop for cyc-run, a diagnostic cartridge's code at $A000: INC zp,
# LDA abs,X, STA abs,X, INX, BNE back, then JMP to the start
LOOP = bytes([0xA2, 0x00,               # $A000 LDX #$00
              0xE6, 0x80,               # $A002 INC $80
              0xBD, 0x00, 0x30,         # $A004 LDA $3000,X
              0x9D, 0x00, 0x31,         # $A007 STA $3100,X
              0xE8,                     # $A00A INX
              0xD0, 0xF5,               # $A00B BNE $A002
              0x4C, 0x00, 0xA0])        # $A00D JMP $A000


def check_run():
    rom = bytearray(0x2000)
    rom[:len(LOOP)] = LOOP
    rom[0x1FFC:0x2000] = bytes([0x00, 0x80, 0x00, 0xA0])    # a diagnostic cartridge, entered at $A000
    with tempfile.TemporaryDirectory() as d:
        img = car8k(Path(d) / 'loop.car', rom)
        run = lambda *x: subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(img), '--osrom',
                                         str(sysrom(OS800)), '--until', '0.1', *x],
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
    label = lambda out: [re.split(r'[:$|]| at | \d', ln)[0] for ln in out if not ln.startswith('cycles:')]
    if label(lines) != label(plain.stdout.splitlines()):
        return False, 'with --cycles the other lines are not the plain run\'s lines'
    m = re.match(r'cycles: (\d+) bus cycles, clock (\d+) to (\d+): (\d+) reads, (\d+) writes; '
                 r'cpu (\d+), dma (\d+), idle (\d+)$', tally[0])
    if not m:
        return False, f'not the cycles: line: {tally[0]}'
    total, first, last, reads, writes, cpu, dma, idle = map(int, m.groups())
    ok = (total > 170_000 and total == last - first + 1 == reads + writes == cpu + dma + idle   # (0.1 s: 179,000)
          and first == 0 and idle == HOLD800 and dma >= 9 * ((total - idle) // LINE - 1))
    return ok, tally[0]


def check_options():
    import cycles
    bad = []
    rom = sysrom(OS800)
    for args, say in ((['--nopokey'], '--cycles: not with --nopokey'),
                      (['--xe'], '--cycles: not with --xe'),
                      (['--auto', '--romtrap'], '--cycles: not with --auto, --romtrap'),
                      (['--pal'], '--cycles: not with --pal')):
        got, out, code = simrun(DIAG, '--osrom', rom, '--cycles', '--until', 0.05, *args)
        if code != 2 or say not in out or got or got.idle:
            bad.append(f'{" ".join(args)}: exit {code}, {out.strip()[-160:]!r}: not refused with "{say}"')
    for args, say in (([DIAG, '--cycles'], '--cycles: a cartridge (.car) and --osrom'),
                      ([ROOT / 'build' / 'diag-8k-01-ram.cas', '--osrom', rom, '--cycles'],
                       '--cycles: a cartridge (.car) and --osrom'),
                      ([DIAG, '--osrom', rom, '--resethold', '35'], '--resethold: with --cycles'),
                      ([DIAG, '--osrom', rom, '--corereset'], '--corereset: with --cycles'),
                      ([DIAG, '--osrom', rom, '--cycletrace', 'x.trace'], '--cycletrace: with --cycles'),
                      # the lockstep's (refused before anything is started)
                      ([DIAG, '--osrom', rom, '--pico', 'x.uf2', '--picofs', 'x.img'], '--pico: with --cycles'),
                      ([DIAG, '--osrom', rom, '--picoopt', 's5writes'], '--pico: with --cycles'),
                      ([DIAG, '--osrom', rom, '--cycles', '--pico', 'x.uf2'], '--pico: with --picofs IMG'),
                      ([DIAG, '--osrom', rom, '--cycles', '--picofs', 'x.img'], '--picofs, --picomap, --picoopt, --picosim: with --pico'),
                      ([DIAG, '--osrom', rom, '--cycles', '--corereset', '--pico', 'x.uf2', '--picofs', 'x.img'],
                       '--pico: not with --corereset'),
                      ([DIAG, '--osrom', rom, '--cycles', '--pico', 'x.uf2', '--picofs', 'x.img', '--picosim',
                        'no-such-bus_sim.mjs'], "--pico: --picosim FILE, the A8PicoCart fork's tests/sim/bus_sim.mjs")):
        got, out, code = simrun(*args, '--until', 0.05)
        if code != 2 or say not in out or got or got.idle:
            bad.append(f'{" ".join(map(str, args))}: exit {code}, {out.strip()[-160:]!r}: not refused with "{say}"')
    hw = sim.Atari(0xC000, None, False, False, False, [])
    try:
        cycles.CycleMPU(memory=hw)
        bad.append('a CycleMPU on a machine with no cycle_sink: no error')
    except ValueError as e:
        if 'cycle_sink' not in str(e):
            bad.append(f'a CycleMPU on a machine with no cycle_sink: {e}')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def check_poweron():
    """The chips a cartridge meets at power-on, by what a diagnostic cartridge
    reads 65 cycles after the reset (before any OS code writes them)."""
    code = [0xAD, 0x01, 0xD3,               # LDA $D301   DDRB (PBCTL bit 2 is 0)
            0xAD, 0x1F, 0xD0,               # LDA CONSOL
            0xA9, 0x08, 0x8D, 0x1F, 0xD0,   # LDA #8, STA CONSOL: the speaker's bit
            0xAD, 0x1F, 0xD0,               # LDA CONSOL
            0xAD, 0x15, 0xD0,               # LDA $D015   no register
            0xAD, 0x1E, 0xD0,               # LDA $D01E   no register
            0xAD, 0x12, 0xD0,               # LDA TRIG2
            0xA9, 0x00, 0x8D, 0x1F, 0xD0,   # LDA #0, STA CONSOL
            0xAD, 0x1F, 0xD0,               # LDA CONSOL
            0x4C, 0x1F, 0xA0]               # JMP here
    rom = bytearray(0x2000)
    rom[:len(code)] = code
    rom[0x1FFC:0x2000] = bytes([0x00, 0x80, 0x00, 0xA0])    # a diagnostic cartridge, entered at $A000
    regs = (0xD301, 0xD01F, 0xD015, 0xD01E, 0xD012)
    bad = []
    with tempfile.TemporaryDirectory() as d:
        img = car8k(Path(d) / 'poweron.car', rom)
        for args, want in (([], [(0xD301, 0x00), (0xD01F, 0x0F), (0xD01F, 0x07), (0xD015, 0x0F),
                                 (0xD01E, 0x0F), (0xD012, 0x01), (0xD01F, 0x0F)]),
                           (['--corereset'], [(0xD301, 0xFF), (0xD01F, 0x00), (0xD01F, 0x07), (0xD015, 0x0F),
                                              (0xD01E, 0x0F), (0xD012, 0x01), (0xD01F, 0x0F)])):
            got, out, rc = simrun(img, '--osrom', sysrom(OS800), '--cycles', '--until', 0.05, *args)
            reads = [(c.addr, c.data) for c in got if c.rw and c.addr in regs]
            if rc or reads != want:
                bad.append(f"--cycles {' '.join(args)}: exit {rc}, read "
                           + ', '.join(f'${a:04X} ${v:02X}' for a, v in reads) + '; not '
                           + ', '.join(f'${a:04X} ${v:02X}' for a, v in want))
        # the 6502's and ANTIC's reset: a cartridge that turns the display list on at once
        # (its list at $A100: blank lines, then a jump back)
        code = [0xA9, 0x00, 0x8D, 0x02, 0xD4,   # LDA #$00, STA DLISTL
                0xA9, 0xA1, 0x8D, 0x03, 0xD4,   # LDA #$A1, STA DLISTH
                0xA9, 0xA8, 0x8D, 0x07, 0xD4,   # LDA #$A8, STA PMBASE
                0xA9, 0x3E, 0x8D, 0x00, 0xD4,   # LDA #$3E, STA DMACTL: the list, players, missiles
                0x4C, 0x14, 0xA0]               # JMP here
        rom = bytearray(0x2000)
        rom[:len(code)] = code
        rom[0x100:0x105] = bytes([0x70, 0x70, 0x41, 0x00, 0xA1])
        rom[0x1FFC:0x2000] = bytes([0x00, 0x80, 0x00, 0xA0])
        img = car8k(Path(d) / 'list.car', rom)
        hold = 100
        ms = repr(hold / (15.7 * LINE))
        for args, reset, extra, line0, first, pm in (
                ([], [0x0000, 0x0000, 0x0100, 0x01FF, 0x01FE, 0xFFFC, 0xFFFD], [], 0, 8, 8),
                (['--corereset'], [0xFFFC, 0xFFFD], [1, 5, 9, 13, 17, 21], hold + 1, 16, None)):
            got, out, rc = simrun(img, '--osrom', sysrom(OS800), '--cycles', '--until', 0.05, '--resethold', ms,
                                  *args)
            cpu = [c for c in got if c.who == 'cpu']
            vec = next((i for i, c in enumerate(cpu) if c.addr == 0xFFFD), -1)
            seq = [c.addr for c in cpu[:vec + 1]]
            # the refresh cycles of the scan line after the vector's, by their place in it
            ref = [(c.n - line0) % LINE for c in got if c.who == 'dma' and c.addr < 0x100
                   and 0 <= c.n - (line0 if args else (hold // LINE + 1) * LINE) < LINE]
            dl = next((c.n for c in got if c.who == 'dma' and c.addr == 0xA100), None)
            at = None if dl is None else divmod(dl - line0, LINE)
            # the missiles' first byte ($AB00 + the line): on the scan line after DMACTL's write
            # with --corereset (no vertical blank yet), else on line 8
            wr = next((c.n for c in got if not c.rw and c.addr == 0xD400), line0)
            mis = next((divmod(c.n - line0, LINE) for c in got if c.who == 'dma' and c.addr & 0xFF00 == 0xAB00),
                       None)
            pmline = pm if pm is not None else (wr - line0) // LINE + 1
            if (rc or got.idle != hold or not cpu or cpu[0].n != hold or seq != reset
                    or ref != extra + list(range(25, 61, 4)) or at != (first, 1) or mis != (pmline, 0)
                    or not 1 <= pmline <= 8):
                bad.append(f"--cycles {' '.join(args)}: exit {rc}, {got.idle} idle ({hold}); the reset's cycles "
                           + ' '.join(f'${a:04X}' for a in seq) + f'; the next scan line\'s refresh at {ref}; '
                           f'the first display list fetch at (line, cycle) {at}, not ({first}, 1); the '
                           f'first missile fetch at {mis}, not ({pmline}, 0)')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


# The cycle trace (the plan's Task 4; docs/design/cycle-trace-format.md)

def trace_cases():
    """Made-up cycles for the round trip, each with the RD4 and RD5 the
    cartridge holds then: [(Cycle, (rd4, rd5))]. Every who, reads and
    writes, the select windows' edges (and other bytes in their pages),
    every byte; the clock from 0, a gap (as SIOV's skip), across 2^32, and
    a gap of 2^32 exactly (the most two records may be apart)."""
    import cycles
    edges = [0x0000, 0x7FFF, 0x8000, 0x8123, 0x9FFF, 0xA000, 0xB456, 0xBFFF, 0xC000, 0xD4FF,
             0xD500, 0xD5AB, 0xD5FF, 0xD600, 0xFFFF]
    rds = [(True, True), (False, True), (True, False), (False, False)]
    out, n = [], 0
    for i in range(1200):
        if i == 400:
            n += 200_000
        elif i == 600:
            n = (1 << 32) - 300
        elif i == 900:
            n += (1 << 32) - 1              # (2^32 after the record before)
        a = edges[i % len(edges)]
        if i // len(edges) % 3 == 1:
            a = a & 0xFF00 | (i * 37) & 0xFF
        out.append((cycles.Cycle(n, a, (i ^ i // 30) & 1, (i * 7 + 3) & 0xFF, ('cpu', 'dma', 'idle')[i // 5 % 3]),
                    rds[i // 7 % 4]))
        n += 1
    return out


def trace_write(cases, machine, f, hold=12345, name='made-up.car'):
    """cases (trace_cases()'s form) written to f through a TraceWriter, RD4
    and RD5 set before each cycle; the writer closed (the end mark)."""
    import cycles
    rd = [True, True]
    w = cycles.TraceWriter(f, machine, hold, name, rd=lambda: (rd[0], rd[1]))
    for c, r in cases:
        rd[:] = r
        w(c)
    w.close()


def first_diff(got, want):
    i = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
    return (f'{len(got)} read back, {len(want)} written; the first that differs (#{i}): '
            f'{got[i] if i < len(got) else None}, written {want[i] if i < len(want) else None}')


def switch_car(path):
    """A 128K AtariMax cartridge (.car type 41) whose bank 0 is a diagnostic
    one (the OS jumps to it at once). It copies a loop to $0600 and runs it
    there: LDA $A000 (the cartridge), STA $D510 (the cartridge off: RD5
    low), LDA $A000 (RAM), LDA $9000, STA $D500 (bank 0 on), JMP $0600."""
    loop = [0xAD, 0x00, 0xA0, 0x8D, 0x10, 0xD5, 0xAD, 0x00, 0xA0, 0xAD, 0x00, 0x90,
            0x8D, 0x00, 0xD5, 0x4C, 0x00, 0x06]
    code = [0xA2, len(loop) - 1,            # LDX #17
            0xBD, 0x00, 0xA1,               # LDA $A100,X
            0x9D, 0x00, 0x06,               # STA $0600,X
            0xCA, 0x10, 0xF7,               # DEX / BPL
            0x4C, 0x00, 0x06]               # JMP $0600
    rom = bytearray(0x20000)
    rom[:len(code)] = code
    rom[0x100:0x100 + len(loop)] = loop
    rom[0x1FFC:0x2000] = bytes([0x00, 0x80, 0x00, 0xA0])
    path.write_bytes(b'CART' + struct.pack('>III', 41, sum(rom), 0) + bytes(rom))
    return path


def tally_of(out):
    """The cycles: line's numbers: {total, first, last, reads, writes, cpu,
    dma, idle}, or None."""
    m = re.search(r'^cycles: (\d+) bus cycles, clock (\d+) to (\d+): (\d+) reads, (\d+) writes; '
                  r'cpu (\d+), dma (\d+), idle (\d+)$', out, re.M)
    return None if m is None else dict(zip(('total', 'first', 'last', 'reads', 'writes', 'cpu', 'dma',
                                            'idle'), map(int, m.groups())))


def check_trace_roundtrip():
    import cycles
    bad = []
    # 1: made-up cycles, both machines: the cycles, the selects, the header, the end
    cases = trace_cases()
    want = [c for c, _ in cases]
    for machine in ('ras', 'xl'):
        buf = io.BytesIO()
        trace_write(cases, machine, buf)
        data = buf.getvalue()
        r = cycles.TraceReader(io.BytesIO(data))
        head = (r.version, r.machine, r.video, r.hold, r.name)
        if head != (1, machine, 'ntsc', 12345, 'made-up.car'):
            bad.append(f'{machine}: the header read back (version, machine, video, hold, name) {head}')
        got = list(r)
        if got != want or any(type(c) is not cycles.Cycle for c in got):
            bad.append(f'{machine}: the cycles: {first_diff(got, want)}')
        if not r.complete or r.end != want[-1].n + 1:
            bad.append(f'{machine}: the end mark: complete {r.complete}, end {r.end} (not {want[-1].n + 1})')
        r = cycles.TraceReader(io.BytesIO(data))
        recs = list(r.records())
        sel = [tuple(x[5:]) for x in recs]
        wsel = [tuple(cycles.selects(c.addr, machine, *rd)) for c, rd in cases]
        if [tuple(x[:5]) for x in recs] != [tuple(c) for c in want] or sel != wsel:
            bad.append(f'{machine}: records() (n, addr, rw, data, who, s4, s5, cctl): '
                       f'{first_diff([tuple(x) for x in recs], [(*c, *s) for c, s in zip(want, wsel)])}')
    # 2: the bytes, written out here from the format's tables (an XL/XE; RD4
    # low for the fourth cycle, so its S4 is not asserted)
    buf = io.BytesIO()
    rd = [True, True]
    w = cycles.TraceWriter(buf, 'xl', 536940, 'diag-cart-8mbit.car', rd=lambda: (rd[0], rd[1]))
    for c, rd4 in ((cycles.Cycle(0, 0xFFFF, 1, 0xFF, 'idle'), True),
                   (cycles.Cycle(0x12345678, 0xA123, 0, 0x5A, 'dma'), True),
                   (cycles.Cycle(0x12345679, 0x9FFF, 1, 0x00, 'cpu'), True),
                   (cycles.Cycle(0x1234567A, 0x8000, 0, 0x80, 'cpu'), False),
                   (cycles.Cycle(0x100000005, 0xD5FF, 1, 0xC3, 'cpu'), True)):
        rd[0] = rd4
        w(c)
    w.close()
    doc = bytes.fromhex('41 38 43 59 43 54 52 43  0100  3000  0800  01  00  6c310800  1300'
                        + b'diag-cart-8mbit.car'.hex() + '00' * 7
                        + '00000000 ffff ff 21'     # idle: R, who 2
                        + '78563412 23a1 5a 14'     # dma: W, S5, who 1
                        + '79563412 ff9f 00 03'     # cpu: R, S4
                        + '7a563412 0080 80 00'     # cpu: W, no S4 (RD4 low)
                        + '05000000 ffd5 c3 09'     # cpu: R, CCTL; the clock past 2^32
                        + '06000000 0000 00 30')    # the end mark: who 3, the clock after the last
    if buf.getvalue() != doc:
        bad.append(f'the bytes: {buf.getvalue().hex(" ")}, the format\'s: {doc.hex(" ")}')
    # 3: a frame of ANTIC (mode 2, players and missiles) and the 6502, its cycles kept
    # and written at once (a 400/800, no reset hold, no name)
    dlist = [0x70, 0x70, 0x70, 0x42, SCREEN & 0xFF, SCREEN >> 8, 0x02, 0x02, 0x82, 0x41, DL & 0xFF, DL >> 8]
    prog = poke([(0xD402, DL & 0xFF), (0xD403, DL >> 8), (0xD409, 0xE0), (0xD407, 0x18),
                 (0xD400, 0x3E)]) + [0x4C, 0x19, 0x06]
    hw, an, mpu, got = antic_machine(prog)
    hw.ram[DL:DL + len(dlist)] = bytes(dlist)
    buf = io.BytesIO()
    w = cycles.TraceWriter(buf, 'ras', 0, '')

    def both(c):
        got.append(c)
        w(c)
    hw.cycle_sink = both
    run_to(mpu, FRAME + 8)
    w.close()
    r = cycles.TraceReader(io.BytesIO(buf.getvalue()))
    back = list(r)
    if back != got or (r.machine, r.hold, r.name) != ('ras', 0, '') or not r.complete:
        bad.append(f'a frame: {first_diff(back, got)}; header {r.machine, r.hold, r.name}, '
                   f'complete {r.complete}')
    elif {c.who for c in got} != {'cpu', 'dma'}:
        bad.append(f'a frame: who {sorted({c.who for c in got})}: the check\'s frame has no DMA')
    # 4: sim.py --cycles --cycletrace, both machines, a cartridge that switches itself off and on
    with tempfile.TemporaryDirectory() as d:
        car = switch_car(Path(d) / 'switch.car')
        for machine, crc, opts, until in (('ras', OS800, [], 0.06),
                                          ('xl', OSXL, ['--xl', '--resethold', '35'], 0.2)):
            f = Path(d) / f'{machine}.trace'
            p = subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(car), '--osrom', str(sysrom(crc)),
                                '--cycles', '--cycletrace', str(f), '--until', str(until), *opts],
                               capture_output=True, text=True, timeout=600)
            t = tally_of(p.stdout)
            if p.returncode or t is None or not f.exists():
                bad.append(f'{machine}: sim.py exit {p.returncode}, trace {f.exists()}: '
                           f'{(p.stdout + p.stderr).strip()[-300:]}')
                continue
            with cycles.TraceReader(f) as r:
                if (r.version, r.machine, r.video, r.hold, r.name) != (1, machine, 'ntsc', t['idle'], 'switch.car'):
                    bad.append(f'{machine}: the header {(r.version, r.machine, r.video, r.hold, r.name)}, '
                               f'not (1, {machine}, ntsc, {t["idle"]} (the idle cycles), switch.car)')
                n, rd5, reads, who, seen, why = 0, True, 0, {}, set(), None
                for x in r.records():
                    if x.n != n:
                        why = f'clock {x.n} where {n} comes'
                        break
                    s = tuple(cycles.selects(x.addr, machine, False, rd5))
                    if tuple(x[5:]) != s:
                        why = f'{x}: S4, S5, CCTL not {s} (RD5 {"high" if rd5 else "low"})'
                        break
                    if x.addr & 0xFFE0 == 0xD500:   # (the AtariMax 128K: $D500-$D50F a bank, $D510-$D51F off)
                        rd5 = not x.addr & 0x10
                    if x.who == 'cpu' and x.addr in (0xA000, 0x9000) and not rd5:
                        seen.add((x.addr, x.s4 or x.s5))
                    n += 1
                    reads += x.rw
                    who[x.who] = who.get(x.who, 0) + 1
                complete = r.complete
            if why:
                bad.append(f'{machine}: {why}')
                continue
            if (n, reads, who.get('cpu'), who.get('dma'), who.get('idle'), complete) != (
                    t['total'], t['reads'], t['cpu'], t['dma'], t['idle'], True):
                bad.append(f'{machine}: {n} records, {reads} reads, who {who}, complete {complete}; the cycles: '
                           f'line {t}')
            sel = machine == 'ras'              # (a 400/800 selects by address alone)
            if seen != {(0xA000, sel), (0x9000, sel)}:
                bad.append(f'{machine}: with the cartridge off, $A000 and $9000 read with S5, S4 {seen}, not '
                           f'both {sel}')
    # 5: what the reader refuses (each a ValueError that says why), and a trace cut short
    buf = io.BytesIO()
    trace_write(cases[:5], 'ras', buf)
    good = buf.getvalue()
    hl = struct.unpack_from('<H', good, 10)[0]
    for what, data, msg in (('a bad magic', b'A8CYCTRX' + good[8:], 'not a cycle trace'),
                            ('version 2', good[:8] + b'\x02\x00' + good[10:], 'version 2'),
                            ('a record length of 16', good[:12] + b'\x10\x00' + good[14:], 'record length 16'),
                            ('machine 2', good[:14] + b'\x02' + good[15:], 'machine 2'),
                            ('a header cut short', good[:hl - 3], 'cut short in its header'),
                            ('an empty file', b'', 'cut short in its header')):
        try:
            cycles.TraceReader(io.BytesIO(data))
            bad.append(f'{what}: read, not refused')
        except ValueError as e:
            if msg not in str(e):
                bad.append(f'{what}: refused with {str(e)!r}, without {msg!r}')
    r = cycles.TraceReader(io.BytesIO(good[:hl + 8 * 2 + 5]))   # the third record cut
    got = []
    try:
        for c in r:
            got.append(c)
        bad.append('a record cut short at the end: read, not refused')
    except ValueError as e:
        if 'cut short in a record (5 of its 8 bytes)' not in str(e) or got != want[:2]:
            bad.append(f'a record cut short: {str(e)!r} after {len(got)} cycles (2 whole ones before it)')
    r = cycles.TraceReader(io.BytesIO(good[:hl + 8 * 3]))       # no end mark
    got = list(r)
    if got != want[:3] or r.complete or r.end is not None:
        bad.append(f'no end mark: {len(got)} cycles (3), complete {r.complete}, end {r.end}')
    # 6: a sim.py run that ends early (here an error at its 100,000th cycle, in this
    # process, which goes on) leaves every record before it, and no end mark
    class Stop(cycles.Tally):
        def __call__(self, c):
            super().__call__(c)
            if self.total == 100_000:
                raise RuntimeError('stopped by the check')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        f = Path(d) / 'early.trace'
        argv, tally, ended = sys.argv, cycles.Tally, 'at its end'
        sys.argv = ['sim.py', str(DIAG), '--osrom', str(sysrom(OS800)), '--until', '1', '--cycles',
                    '--cycletrace', str(f)]
        cycles.Tally = Stop
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                sim.main()
        except RuntimeError as e:
            ended = str(e)
        finally:
            sys.argv, cycles.Tally = argv, tally
        with cycles.TraceReader(f) as r:
            ns = [c.n for c in r]
            complete = r.complete
        if ended != 'stopped by the check' or ns != list(range(99_999)) or complete:
            bad.append(f'a run that ended early ({ended}): {len(ns)} records (99,999: clocks 0 to 99,998), '
                       f'complete {complete}')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


def check_trace_stream():
    import cycles
    bad = []
    # 1: a trace's bytes written to a file a few at a time by another thread
    cases = trace_cases()
    want = [c for c, _ in cases]
    buf = io.BytesIO()
    trace_write(cases, 'xl', buf)
    data = buf.getvalue()
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'pieces.trace'
        f.write_bytes(b'')

        def feed():
            rnd = random.Random(4)
            with open(f, 'ab', buffering=0) as out:
                i = 0
                while i < len(data):
                    k = rnd.randint(1, 23)
                    out.write(data[i:i + k])
                    i += k
                    time.sleep(0.0002)
        t = threading.Thread(target=feed)
        t.start()
        got, early = [], None
        with cycles.TraceReader(f, follow=True, alive=t.is_alive) as r:
            for c in r:
                if early is None:
                    early = t.is_alive()
                got.append(c)
            complete = r.complete
        t.join()
    if got != want or not complete:
        bad.append(f'written a few bytes at a time: {first_diff(got, want)}, complete {complete}')
    elif not early:
        bad.append('written a few bytes at a time: the first cycle came only after the writer ended')
    # 2: sim.py --cycles --cycletrace, read while it runs
    with tempfile.TemporaryDirectory() as d:
        f, log = Path(d) / 'live.trace', Path(d) / 'live.out'
        with open(log, 'w') as out:
            p = subprocess.Popen([sys.executable, str(TOOLS / 'sim.py'), str(DIAG), '--osrom', str(sysrom(OS800)),
                                  '--cycles', '--cycletrace', str(f), '--until', '1'],
                                 stdout=out, stderr=subprocess.STDOUT)
        while not f.exists() and p.poll() is None:
            time.sleep(0.01)
        n = running = reads = 0
        who, why, complete = {}, None, False
        if f.exists():
            with cycles.TraceReader(f, follow=True, alive=lambda: p.poll() is None) as r:
                for c in r:
                    if c.n != n:
                        why = f'clock {c.n} where {n} comes'
                        break
                    n += 1
                    reads += c.rw
                    who[c.who] = who.get(c.who, 0) + 1
                    if not n & 0xFFFF and p.poll() is None:
                        running = n
                complete = r.complete
        p.wait()
        out = log.read_text()
    t = tally_of(out)
    if p.returncode or t is None or why:
        bad.append(f'sim.py running: exit {p.returncode}, {why or ""}: {out.strip()[-300:]}')
    elif (n, reads, who.get('cpu'), who.get('dma'), who.get('idle'), complete) != (
            t['total'], t['reads'], t['cpu'], t['dma'], t['idle'], True):
        bad.append(f'sim.py running: {n} records, {reads} reads, who {who}, complete {complete}; the cycles: line {t}')
    elif running < n // 2:
        bad.append(f'sim.py running: {running} of its {n} records read while it ran (not half)')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else f'{running} of {n} records read while sim.py ran'


def check_compare():
    import cycles
    import cyclecompare

    def cyc(hold=10, shift=0):
        """Made-up cycles: hold idle ones, then the 6502's and ANTIC's (a refresh cycle every 9th)."""
        out = [cycles.Cycle(n, 0xFFFF, 1, 0xFF, 'idle') for n in range(hold)]
        addrs = [0xF000, 0xA000, 0x9000, 0x0012, 0xD500, 0x4000, 0xBFFF, 0x0600, 0x8000]
        for i in range(300):
            a = addrs[i % 9] + (i // 9 if i % 9 != 3 else i // 9 % 16)
            out.append(cycles.Cycle(hold + shift + i, a, 0 if i % 7 == 5 else 1, (i * 5 + 1) & 0xFF,
                                    'dma' if i % 9 in (3, 5) else 'cpu'))
        return out

    def write(path, cs, machine='ras', rd=(True, True), end=True):
        w = cycles.TraceWriter(path, machine, 10, 'made-up.car', rd=lambda: rd)
        for c in cs:
            w(c)
        if end:
            w.close()
        else:
            w.flush()
            w.f.close()
            w.f = None
        return path

    def run(a, b, **kw):
        out = []
        return cyclecompare.compare(a, b, out=out.append, **kw), out

    bad = []
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        base = cyc()
        A = write(d / 'a.trace', base)
        # the same trace: nothing differs
        rc, out = run(A, write(d / 'same.trace', base))
        if rc != 0 or not any('310 clocks: 310 the same, 0 differ' in x for x in out):
            bad.append(f'the same cycles: exit {rc}, {out[2:3]}')
        # one data byte of the 6502's: the first difference, 20 clocks before and after it
        one = list(base)
        one[210] = one[210]._replace(data=one[210].data ^ 0x40)
        rc, out = run(A, write(d / 'data.trace', one))
        marked = [x for x in out if x.startswith('  > ')]
        ctx = [x for x in out if x.startswith('    ') and ' | ' in x]
        if (rc != 1 or not any('309 the same, 1 differ (cpu 1)' in x for x in out)
                or not any(x.startswith('the first difference (cpu: data)') for x in out)
                or len(marked) != 1 or f'{210:>10}' not in marked[0] or len(ctx) != 40):
            bad.append(f'one data byte: exit {rc}, {len(marked)} marked, {len(ctx)} around it: {out[2:4]}')
        # ANTIC's cycle moved one clock: who differs twice (dma)
        mv = list(base)
        i = next(i for i, c in enumerate(mv) if c.who == 'dma')
        mv[i], mv[i + 1] = mv[i + 1]._replace(n=mv[i].n), mv[i]._replace(n=mv[i + 1].n)
        rc, out = run(A, write(d / 'dma.trace', mv))
        if rc != 1 or not any('2 differ (dma 2)' in x for x in out) or '    dma: who: 2' not in out:
            bad.append(f'a DMA cycle moved: exit {rc}, {out[2:4]}')
        # the selects: an XL/XE whose cartridge holds RD4 low, and the same records under a
        # 400/800's header (the fault core's gating): a select difference, explained by rdselect
        X = write(d / 'x.trace', base, 'xl')
        rc, out = run(X, write(d / 'x4.trace', base, 'xl', (False, True)))
        n4 = sum(1 for c in base if 0x8000 <= c.addr < 0xA000)
        if rc != 1 or not any(f'{n4} differ (select {n4})' in x for x in out) or f'    select: S4: {n4}' not in out:
            bad.append(f'RD4 low on an XL/XE: exit {rc}, {out[2:4]} (not {n4} select differences)')
        g = bytearray((d / 'x4.trace').read_bytes())
        g[14] = 0
        (d / 'gated.trace').write_bytes(g)
        rc, out = run(A, d / 'gated.trace')
        rc2, out2 = run(A, d / 'gated.trace', explain=['rdselect'])
        if (rc != 1 or rc2 != 0 or not any(f'{n4} differ (select {n4})' in x for x in out)
                or not any(f'0 differ; rdselect: {n4} explained' in x for x in out2)):
            bad.append(f'a 400/800 with gated selects: exit {rc}, {out[2:3]}; with rdselect exit {rc2}, {out2[2:3]}')
        # refresh cycles at address 0 with other data: differences, explained by refresh
        ref = [c._replace(addr=0, data=0xFF) if c.who == 'dma' and c.addr < 0x100 and c.rw else c for c in base]
        nr = sum(1 for c, x in zip(base, ref) if c != x)
        R = write(d / 'ref.trace', ref)
        rc, out = run(A, R)
        rc2, out2 = run(A, R, explain=['refresh'])
        if (rc != 1 or rc2 != 0 or not any(f'{nr} differ (dma {nr})' in x for x in out)
                or not any(f'0 differ; refresh: {nr} explained' in x for x in out2)):
            bad.append(f'refresh cycles: exit {rc}, {out[2:3]}; with refresh exit {rc2}, {out2[2:3]}')
        # readdata: a read's data, only in the ranges given
        fl = [c._replace(data=0xFF) if 0x4000 <= c.addr < 0x4100 and c.rw else c for c in base]
        nf = sum(1 for c, x in zip(base, fl) if c != x)
        F = write(d / 'fl.trace', fl)
        rc, out = run(A, F, explain=['readdata'], readdata=[(0x5000, 0x5FFF)])
        rc2, out2 = run(A, F, explain=['readdata'], readdata=[(0x4000, 0x40FF)])
        if rc != 1 or rc2 != 0 or not any(f'readdata: {nf} explained' in x for x in out2):
            bad.append(f'readdata: exit {rc} outside the range, {rc2} in it, {out2[2:3]}')
        # another reset hold: by the clock everything differs, from the first 6502 cycle nothing
        H = write(d / 'hold.trace', cyc(25))
        rc, out = run(A, H)
        rc2, out2 = run(A, H, align='cpu')
        if (rc != 1 or rc2 != 0 or not any('300 clocks: 300 the same, 0 differ' in x for x in out2)
                or not any(x.startswith('B: its first 6502 cycle at clock 25; before it: 25 idle') for x in out2)):
            bad.append(f'another reset hold: exit {rc} by the clock, {rc2} from the first 6502 cycle, {out2[2:5]}')
        # a gap (clocks only one trace has), and one trace longer
        rc, out = run(A, write(d / 'gap.trace', base[:100] + base[110:250]))
        if (rc != 1 or not any('10 differ (missing 10)' in x for x in out)
                or 'A goes on for 60 records more: not compared' not in out):
            bad.append(f'a gap and a shorter trace: exit {rc}, {out[2:6]}')
        # --limit: what lies past it isn't looked at; a trace that ends before it fails
        S = write(d / 'short.trace', base[:100])
        C = write(d / 'shortcut.trace', base[:100], end=False)
        rc, out = run(A, write(d / 'same2.trace', one), limit=200)
        rc2, out2 = run(A, S, limit=300)
        rc3, out3 = run(A, C, limit=300)
        rc4, out4 = run(A, S, limit=100)
        want = '--limit 300: only the first 100 clocks compared: B ended there'
        if (rc != 0 or rc2 != 1 or rc3 != 1 or rc4 != 0 or want not in out2 or want not in out3
                or not any('100 clocks (--limit 100): 100 the same, 0 differ' in x for x in out4)):
            bad.append(f'--limit: exit {rc} (a difference past it), {rc2} and {rc3} (B ends at 100 of 300, with '
                       f'and without its end mark), {rc4} (B ends at the limit): {out2[2:4]}')
        # a repeated clock: the reader takes it as a jump of 2^32; flagged
        g = bytearray(A.read_bytes())
        hl = struct.unpack_from('<H', g, 10)[0]
        g[hl + 8 * 100:hl + 8 * 100 + 4] = g[hl + 8 * 99:hl + 8 * 99 + 4]
        (d / 'rep.trace').write_bytes(g)
        rc, out = run(A, d / 'rep.trace')
        if rc != 1 or not any(x.startswith(f'B: the clock jumps {1 << 32} from 99 to {(1 << 32) + 99}') for x in out):
            bad.append(f'a repeated clock: exit {rc}, {[x for x in out if "jump" in x]}')
        # no end mark; not a trace
        rc, out = run(A, write(d / 'cut.trace', base, end=False))
        if rc != 1 or 'B has no end mark: cut short' not in out:
            bad.append(f'no end mark: exit {rc}, {out[2:]}')
        (d / 'not.trace').write_bytes(b'not a trace, but long enough for a header')
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
            rc = cyclecompare.main([str(A), str(d / 'not.trace')])
        if rc != 2 or 'not a cycle trace' not in err.getvalue():
            bad.append(f'not a trace: exit {rc}, {err.getvalue()!r}')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


# ---- the lockstep (the plan's Task 6) ----

# ls-link's stand-in for the bus sim: it reads the pipe's bytes itself (the
# header by the format's table, 8-byte records), answers each record that
# asks by STAND_ANSWER's rule, and at the end mark writes what it got to
# its standard error. A record at address $DEAD: it answers out of step;
# at $DEAF: it ends without answering.
STAND_IN = r"""
import json, os, struct, sys, time
def need(k):
    b = b''
    while len(b) < k:
        m = os.read(0, k - len(b))
        if not m:
            return None
        b += m
    return b
if sys.platform == 'win32':
    import msvcrt
    msvcrt.setmode(0, os.O_BINARY); msvcrt.setmode(1, os.O_BINARY)
magic, ver, size, rlen, machine, video, hold, nlen = struct.unpack('<8sHHHBBIH', need(22))
name = need(size - 22)[:nlen].decode()
recs, end = [], None
while True:
    r = need(8)
    if r is None:
        break
    lo, addr, data, f = struct.unpack('<IHBB', r)
    if f & 0x30 == 0x30:
        end = lo
        break
    recs.append([lo, addr, data, f])
    if f & 0x40:
        if addr == 0xDEAF:
            sys.exit(3)
        if addr == 0xDEAE:
            time.sleep(600)
        fl = (1 if addr & 1 else 0) | (2 if addr & 2 else 0) | (4 if addr & 4 else 0) | (8 if addr & 8 else 0) | (16 if addr & 16 else 0)
        os.write(1, bytes([(lo + (1 if addr == 0xDEAD else 0)) & 0xFF, (addr ^ lo) & 0xFF, fl, 0]))
json.dump({'magic': magic.decode(), 'ver': ver, 'rlen': rlen, 'machine': machine, 'video': video, 'hold': hold,
           'name': name, 'recs': recs, 'end': end, 'eof': need(1) is None}, sys.stderr)
"""


def link_run(machine, feed, hold=777, name='stand-in.car', wait=None):
    """A PicoLink to the stand-in, fed by feed(link); (what the stand-in
    got, feed's own result or the error it raised). wait: PicoLink's, the
    stand-in stopped when it hangs."""
    import cycles
    with tempfile.TemporaryFile() as err:
        p = subprocess.Popen([sys.executable, '-c', STAND_IN], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=err, bufsize=0)
        wr = os.dup(p.stdin.fileno())
        p.stdin.close()
        link = cycles.PicoLink(wr, p.stdout.fileno(), machine, hold, name, every=64, wait=wait, on_hang=p.kill)
        try:
            res = feed(link)
            link.close()
        except RuntimeError as e:
            res = e
            link.cut()
        p.wait(30)
        p.stdout.close()
        err.seek(0)
        text = err.read().decode()
    try:
        return __import__('json').loads(text), res
    except ValueError:
        return {'error': text[-300:], 'exit': p.returncode}, res


def check_ls_link():
    """ls-link: the pipe's framing (cycles.PicoLink), against a stand-in."""
    import cycles
    bad = []
    rnd = random.Random(6)
    for machine in ('ras', 'xl'):
        sent, asked = [], []

        def feed(link):
            n, got = 0, []
            for i in range(3000):
                n += 1 if i % 500 else 70000            # (gaps too: the clock, not the count)
                a = rnd.choice((0x0600, 0x7FFF, 0x8000, 0x9FFF, 0xA000, 0xBFFF, 0xC000, 0xD013, 0xD500, 0xD5FF,
                                0xD600, 0xFFFF)) ^ (rnd.randrange(32) if i % 3 else 0)
                rw, d, who = rnd.randrange(2), rnd.randrange(256), rnd.choice(('cpu', 'cpu', 'dma', 'idle'))
                if rnd.randrange(4) == 0 and who != 'idle' and a not in (0xDEAD, 0xDEAF):
                    ans = link.ask(n, a, rw, d, who == 'dma')
                    asked.append((n, a))
                    got.append(ans)
                    sent.append([n & 0xFFFFFFFF, a, d, rw | (0x10 if who == 'dma' else 0) | 0x40])
                    link.sink(cycles.Cycle(n, a, rw, d ^ 0x55, who))   # (the bus hands it over after: not sent again)
                else:
                    link.sink(cycles.Cycle(n, a, rw, d, who))
                    sent.append([n & 0xFFFFFFFF, a, d, rw | cycles.WHO.index(who) << 4])
            return n, got
        seen, res = link_run(machine, feed)
        if isinstance(res, Exception) or 'recs' not in seen:
            bad.append(f'{machine}: {res!r}; the stand-in: {str(seen)[:300]}')
            continue
        last, got = res
        # the selects on the pipe: by the address alone, on both machines
        for r in sent:
            s4, s5, cctl = cycles.selects(r[1], 'ras')
            r[3] |= (cycles.F_S4 if s4 else 0) | (cycles.F_S5 if s5 else 0) | (cycles.F_CCTL if cctl else 0)
        if (seen['magic'], seen['ver'], seen['rlen'], seen['machine'], seen['video'], seen['hold'], seen['name']) != (
                'A8CYCTRC', 1, 8, cycles.MACHINES.index(machine), 0, 777, 'stand-in.car'):
            bad.append(f'{machine}: the header the stand-in got: { {k: v for k, v in seen.items() if k != "recs"} }')
        if seen['recs'] != sent:
            k = next((i for i, (x, y) in enumerate(zip(seen['recs'], sent)) if x != y), min(len(sent), len(seen['recs'])))
            bad.append(f'{machine}: record {k}: the stand-in got {seen["recs"][k:k + 1]}, sent {sent[k:k + 1]} '
                       f'({len(seen["recs"])} of {len(sent)})')
        if seen['end'] != (last + 1) & 0xFFFFFFFF or not seen['eof']:
            bad.append(f'{machine}: the end mark {seen["end"]} (the last clock {last}), the pipe closed after it: {seen["eof"]}')
        want = [cycles.Answer(((a ^ n) & 0xFF) if a & 1 else None, bool(a & 2), bool(a & 4), bool(a & 8), bool(a & 16))
                for n, a in asked]
        if got != want:
            k = next((i for i, (x, y) in enumerate(zip(got, want)) if x != y), None)
            bad.append(f'{machine}: answer {k} to {asked[k]}: {got[k]}, not {want[k]}')
        if len(asked) < 300:
            bad.append(f'{machine}: only {len(asked)} asked')
    # out of step, and a bus sim that has gone: an error that says so
    for addr, word in ((0xDEAD, 'out of step'), (0xDEAF, 'has gone')):
        def feed(link, addr=addr):
            link.sink(cycles.Cycle(0, 0x1234, 1, 0, 'cpu'))
            link.ask(1, 0xA001, 1, 0)
            link.ask(2, addr, 1, 0)
            return 'no error'
        seen, res = link_run('ras', feed)
        if not isinstance(res, RuntimeError) or word not in str(res):
            bad.append(f'an answer for ${addr:04X}: {res!r}, not a RuntimeError with "{word}"')
    # a bus sim that hangs (no answer): stopped after PicoLink's wait, an error that says so

    def feed(link):
        link.ask(1, 0xA001, 1, 0)
        link.ask(2, 0xDEAE, 1, 0)
        return 'no error'
    t0 = time.time()
    seen, res = link_run('ras', feed, wait=1)
    if not isinstance(res, RuntimeError) or 'hung' not in str(res) or time.time() - t0 > 20:
        bad.append(f'a bus sim that hangs: {res!r} after {time.time() - t0:.1f} s, not a RuntimeError with "hung" '
                   'within 20 s')
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else ''


# The lockstep's runs (ls-l1-*, ls-l2-*, ls-late): sim.py --pico with the real firmware, the fork's bus sim
# and Node. Minutes each (about a wall minute an Atari second), so they run only when named. Their files:
#   A8PICOCART       the A8PicoCart fork's root (its tests/sim/bus_sim.mjs)
#   LS_UF2, LS_MAP   the firmware and its map (default: the one .uf2 in the fork's build/fw, and NAME.elf.map)
#   LS_CAR, LS_FS    the diag cartridge and a flash image holding it alone, made by the fork's
#                    tests/mkflashfs.c (default: the fork's build/cosim/diag-cart-8mbit.car and
#                    flashfs-diag.img, the replay's: its tests/README.md, "The replay")
#   LS_KEEP          a folder: each run's output and trace are kept there
RET = '0C'                                  # RETURN's KBCODE
# when the menu has its list up, and RETURN is pressed (s): the list is drawn by 0.77 s on a 400/800 and
# 1.95 s on an XL/XE (ls-l1's runs)
LS_KEY = {'ras': 0.9, 'xl': 2.1}


def ls_files():
    root = os.environ.get('A8PICOCART')
    if not root or not (Path(root) / 'tests' / 'sim' / 'bus_sim.mjs').is_file():
        raise FileNotFoundError("the lockstep's runs need A8PICOCART, the A8PicoCart fork's root, in the environment")
    root = Path(root)
    uf2s = sorted((root / 'build' / 'fw').glob('*.uf2'))
    uf2 = os.environ.get('LS_UF2') or (str(uf2s[0]) if len(uf2s) == 1 else None)
    if not uf2:
        raise FileNotFoundError(f'LS_UF2: the firmware ({len(uf2s)} .uf2 files in {root / "build" / "fw"})')
    f = {'uf2': Path(uf2), 'map': Path(os.environ.get('LS_MAP') or uf2[:-4] + '.elf.map'),
         'car': Path(os.environ.get('LS_CAR') or root / 'build' / 'cosim' / 'diag-cart-8mbit.car'),
         'fs': Path(os.environ.get('LS_FS') or root / 'build' / 'cosim' / 'flashfs-diag.img')}
    for k, p in f.items():
        if not p.is_file():
            raise FileNotFoundError(f'the lockstep\'s {k}: no file {p}')
    return f


def ls_run(name, xl, until, *more, trace=True, picoopt='s5writes'):
    """sim.py --cycles --pico in a process of its own: (what it printed, its
    exit status, its cycle trace's path or None, the folder to remove)."""
    f = ls_files()
    keep = os.environ.get('LS_KEEP')
    d = Path(keep) if keep else Path(tempfile.mkdtemp(prefix='ls-'))
    d.mkdir(parents=True, exist_ok=True)
    tr = d / f'{name}.trace'
    cmd = [sys.executable, str(TOOLS / 'sim.py'), str(f['car']), '--cycles', '--osrom', str(sysrom(OSXL if xl else OS800)),
           *(['--xl'] if xl else []), '--pico', str(f['uf2']), '--picomap', str(f['map']), '--picofs', str(f['fs']),
           '--picoopt', picoopt, '--until', str(until), *(['--cycletrace', str(tr)] if trace else []),
           *map(str, more)]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (d / f'{name}.out').write_text(' '.join(cmd) + '\n' + p.stdout)
    return p.stdout, p.returncode, tr if trace else None, None if keep else d


def ls_done(d):
    if d is not None:
        __import__('shutil').rmtree(d, ignore_errors=True)


def ls_verdict(out):
    m = re.search(r"^pico: (\d+) cycles asked; the bus sim's verdict: (\S+) \(exit (\S+)\)", out, re.M)
    return (int(m[1]), m[2], m[3]) if m else (0, 'no verdict line', '?')


def ls_speed(out):
    m = re.search(r'^pico: lockstep: ([\d.]+) Atari s in ([\d.]+) wall s: ([\d.]+) Atari s per wall s', out, re.M)
    return f'{m[1]} Atari s in {m[2]} wall s: {m[3]} Atari s per wall s' if m else 'no speed line'


def ls_fights(out):
    m = re.search(r"the 6502's writes to the cartridge's ROM: (\d+); the cart drove D0-D7 in (\d+) of them", out)
    return f'the cart drove {m[2]} of the 6502\'s {m[1]} writes to its ROM (s5writes)' if m else 'no ROM writes'


def ls_trace(path):
    """What a lockstep run's trace holds for the checks: memory as the bus
    carried it (every write, and every read from $8000 up: the screen's
    RAM, and the cartridge's bytes as the Pico gave them), the menu's commands
    [(clock, command, its sequence number at $D5DE)], the $D5xx reads
    after each [(address, byte)], and whether it has its end mark."""
    import cycles
    mem, cmds, seq = bytearray(0x10000), [], 0
    with cycles.TraceReader(path) as r:
        for c in r:
            if c.who == 'idle':
                continue
            a = c.addr
            if not c.rw or a >= 0x8000:
                mem[a] = c.data
            if a & 0xFF00 == 0xD500:
                if not c.rw and a == 0xD5DE:
                    seq = c.data
                elif not c.rw and a == 0xD5DF:
                    cmds.append([c.n, c.data, seq, {}])
                elif c.rw and cmds:
                    cmds[-1][3][a] = c.data          # (the last byte read at each address after it)
        return mem, cmds, r.complete


def ls_screen(mem):
    """The screen from memory as the bus carried it: the display list the
    OS's shadow names (SDLSTL), its text lines (ANTIC modes 2-7) as text,
    upper and lower case, inverse shown plain."""
    dl, addr, rows = mem[0x230] | mem[0x231] << 8, 0, []
    for _ in range(240):
        op = mem[dl]
        if op & 0x0F == 1:
            break
        if op & 0x0F == 0:
            dl += 1
            continue
        if op & 0x40:
            addr, dl = mem[dl + 1] | mem[dl + 2] << 8, dl + 3
        else:
            dl += 1
        m = op & 0x0F
        n = 20 if m in (6, 7) else 40 if m < 8 or m > 12 else 10 if m < 10 else 20
        if m < 8:
            rows.append(''.join(chr(k + 32) if k < 64 else chr(k) if k >= 96 else '.'
                                for k in (x & 0x7F for x in mem[addr:addr + n])).rstrip())
        addr += n
    return rows


def check_ls_l1(xl):
    """ls-l1-ras, ls-l1-xl: from power-on to the menu's list."""
    def check():
        bad, name = [], 'ls-l1-xl' if xl else 'ls-l1-ras'
        car = ls_files()['car']
        out, code, tr, d = ls_run(name, xl, LS_KEY['xl' if xl else 'ras'])
        try:
            asked, verdict, rc = ls_verdict(out)
            if code or verdict != 'PASS':
                bad.append(f'sim.py exit {code}, the bus sim {verdict} (exit {rc}): {out.strip()[-600:]}')
                return False, bad[0]
            mem, cmds, complete = ls_trace(tr)
            if not complete:
                bad.append('the trace has no end mark')
            # the OS started the menu: its commands, the first the bus scan, each taken by the cart: the
            # sequence number the menu wrote at $D5DE comes back at $D5DD, with $11 at $D500
            codes = [c[1] for c in cmds]
            if codes[:1] != [0x30] or 0x01 not in codes:
                bad.append(f'the menu\'s commands {" ".join(f"{c:02X}" for c in codes)}: not the bus scan first, then READ_CUR_DIR')
            late = [f'{c[1]:02X} at clock {c[0]}' for c in cmds[:-1]
                    if c[3].get(0xD500) != 0x11 or c[3].get(0xD5DD) != c[2]]
            if late:
                bad.append(f'commands not echoed ($D500 = $11, $D5DD = the sequence number): {late[:4]}')
            # READ_CUR_DIR's echoes: status 0, the entries; the list on the screen has that many names, the
            # image's cartridge among them
            rd = next((c for c in cmds if c[1] == 0x01), None)
            rows = ls_screen(mem)
            top = next((i for i, r in enumerate(rows) if r.strip()), 0)
            end = next((i for i, r in enumerate(rows) if r.startswith('Ret=Run')), len(rows))
            names = [r.strip() for r in rows[top:end] if r.strip()]
            if rd is None or rd[3].get(0xD501) != 0 or rd[3].get(0xD502) != len(names) or not names:
                bad.append(f'READ_CUR_DIR: $D501 {rd and rd[3].get(0xD501)}, $D502 {rd and rd[3].get(0xD502)}; '
                           f'the screen lists {names}')
            if car.name not in names:
                bad.append(f'the screen\'s list {names} has no {car.name}; the screen: {rows}')
            if not any(r.startswith('Ret=Run') for r in rows):
                bad.append(f'the screen has no help line (Ret=Run ...): {rows}')
            # the bus scan: a 400/800's settles (its $D5D0 reads $A5, the cart's map has its choice, the
            # sample point is set); an XL/XE's ends at once
            scan = cmds[0][3].get(0xD5D0) if cmds else None
            smap = re.search(r'the scan\'s map \(\$D560\): "(.*)"', out)
            delay = re.search(r'sample delay (\d+)', out)
            if scan != 0xA5 or not smap or (not xl and ('*' not in smap[1] or not delay or int(delay[1]) == 0)):
                bad.append(f'the bus scan: $D5D0 read {scan}, the map {smap and smap[1]!r}, {delay and delay[0]}')
            if xl and smap and 'XL/XE' not in smap[1]:
                bad.append(f'an XL/XE\'s scan map: {smap[1]!r}')
            m = re.search(r"outside the bus scan: right (\d+) \(ANTIC's: (\d+)\), wrong (\d+), late (\d+), not driven (\d+)", out)
            if not m or int(m[1]) < 100000 or any(int(x) for x in m.groups()[2:]):
                bad.append(f'the bus sim\'s reads: {m and m[0]}')
            why = (f'{len(names)} listed: {", ".join(names)}; commands {" ".join(f"{c:02X}" for c in codes)}; '
                   f'scan map "{smap[1].strip() if smap else ""}", {delay[0] if delay else ""}; '
                   f'{m[1] if m else "?"} reads right; {ls_fights(out)}; {ls_speed(out)}')
        finally:
            ls_done(d)
        for b in bad:
            print('  ' + b)
        return not bad, f'{len(bad)} differ' if bad else why
    return check


def final_screen(out):
    m = re.search(r'^--- final screen\n(.*?)(?=^[A-Za-z]|\Z)', out, re.M | re.S)
    return m[1].rstrip() if m else None


LIVE = 'INPUT  KEY $--  CONSOL -  STICKS $--'   # the dead test's live row (stagea.asm's s_live)


def unlive(screen):
    """(The screen with the live row's numbers as dashes, the live row.) The
    dead test writes that row's numbers again every frame, from KBCODE,
    CONSOL and PORTA (framemac.asm's LIVEB; HEX2 keeps the byte itself in
    the second digit's place while it makes the first): where a run stops
    in it is chance, and KBCODE is the last key (RETURN, after the menu)."""
    out, live = [], None
    for ln in screen.splitlines():
        if ln[3:].startswith(LIVE[:12]):
            live = ln[3:]
            ln = ln[:3] + ''.join('-' if LIVE[i:i + 1] == '-' else ch for i, ch in enumerate(ln[3:]))
        out.append(ln)
    return '\n'.join(out), live


def check_ls_l2(xl):
    """ls-l2-ras, ls-l2-xl: the diag cartridge opened from the menu, to the
    dead test's first results screen."""
    def check():
        bad, name = [], 'ls-l2-xl' if xl else 'ls-l2-ras'
        car, key = ls_files()['car'], LS_KEY['xl' if xl else 'ras']
        # sim.py alone with the image: to 0.05 s after its first result (the reporter's first sound: the
        # results screen is up)
        alone = subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(car), '--cycles', '--osrom',
                                str(sysrom(OSXL if xl else OS800)), *(['--xl'] if xl else []), '--seconds', '0.05',
                                '--until', '8'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
        want = final_screen(alone)
        t1 = re.search(r'^first result at ([\d.]+) s', alone, re.M)
        if not want or not t1 or float(t1[1]) == 0 or 'DEAD TEST' not in want.upper():
            return False, f'sim.py alone: no first results screen: {alone.strip()[-400:]}'
        # the lockstep: RETURN on the menu's first item once its list is up
        out, code, tr, d = ls_run(name, xl, 16, '--kb', f'{RET}:{key}', '--seconds', '0.05', trace=False)
        try:
            asked, verdict, rc = ls_verdict(out)
            if code or verdict != 'PASS':
                bad.append(f'sim.py exit {code}, the bus sim {verdict} (exit {rc}): {out.strip()[-900:]}')
                return False, bad[0]
            cm = re.search(r'the menu\'s commands \(\$D5DF\): ([0-9a-f ]+);', out)
            codes = cm[1].split() if cm else []
            if codes[-2:] != ['00', 'ff']:
                bad.append(f'the menu\'s commands {codes}: not OPEN_ITEM then ACTIVATE at the end')
            run = re.search(r'^pico: the cartridge runs at ([\d.]+) s', out, re.M)
            t2 = re.search(r'^first result at ([\d.]+) s', out, re.M)
            if not run or not t2 or float(t2[1]) <= float(run[1]):
                bad.append(f'the cartridge\'s start ({run and run[0]}) and its first result ({t2 and t2[0]})')
            got = final_screen(out)
            (g, glive), (w, wlive) = unlive(got or ''), unlive(want)
            if g != w or glive is None:
                bad.append('the first results screen differs from sim.py alone\'s:\n--- the lockstep\n'
                           f'{got}\n--- sim.py alone\n{want}')
            m = re.search(r"outside the bus scan: right (\d+) \(ANTIC's: (\d+)\), wrong (\d+), late (\d+), not driven (\d+)", out)
            if not m or int(m[2]) < 1000 or any(int(x) for x in m.groups()[2:]):
                bad.append(f'the bus sim\'s reads (ANTIC\'s of the cartridge too): {m and m[0]}')
            sw = re.search(r'the image from clock \d+ \([\d.]+ s: the read loop running\); \d+ bank switches, \d+ off', out)
            why = (f'the cartridge runs at {run[1] if run else "?"} s, first result at {t2[1] if t2 else "?"} s '
                   f'(alone: {t1[1]} s); the screen as sim.py alone\'s ({len(want.splitlines())} rows; the live '
                   f'row "{glive}", alone "{wlive}"); '
                   f'{m[1] if m else "?"} reads right, {m[2] if m else "?"} ANTIC\'s; {sw[0] if sw else ""}; '
                   f'{ls_fights(out)}; {ls_speed(out)}')
        finally:
            ls_done(d)
        for b in bad:
            print('  ' + b)
        return not bad, f'{len(bad)} differ' if bad else why
    return check


def check_ls_late():
    """ls-late: the Pico answers one read late (the bus sim's lateat=): the
    miss is logged, the 6502 read the empty bus's byte, and the run went on."""
    bad = []
    AT = 600000                  # (335 ms: the menu is served by 202 ms; the OS's cartridge check is near 364 ms)
    out, code, tr, d = ls_run('ls-late', False, 0.45, picoopt=f's5writes lateat={AT}')
    try:
        asked, verdict, rc = ls_verdict(out)
        logged = re.findall(r'^pico: late read at (\d+) \$([0-9A-F]{4}): the empty bus read, \$([0-9A-F]{2})$', out, re.M)
        d5 = re.search(r'^pico: d5none: (\d+) ', out, re.M)
        if code != 3 or len(logged) != 1 or not d5 or re.search(r'^pico: late read at \d+ \$D5', out, re.M):
            return False, f'sim.py exit {code}; late reads logged (a byte after its time): {logged}: {out.strip()[-600:]}'
        n, a, v = int(logged[0][0]), int(logged[0][1], 16), int(logged[0][2], 16)
        tot = re.search(r'^pico: late reads: (\d+) \(the byte after its time: (\d+);', out, re.M)
        none = re.search(r'with its RD line high: (\d+)\)', tot[0] + out[tot.end():tot.end() + 200]) if tot else None
        if n < AT or not tot or int(tot[2]) != 1 or not none or int(tot[1]) != 1 + int(none[1]):
            bad.append(f'the late read at clock {n} (lateat={AT}); the totals: {tot and tot[0]}')
        # the bus sim: that read late, its byte there in time (lateat's own line), and its verdict FAIL
        la = re.search(r'lateat: clock (\d+), the read of \$([0-9a-f]{4}): \$([0-9a-f]{2}) was there', out)
        if not la or int(la[1]) != n or int(la[2], 16) != a or verdict != 'FAIL' or ', late 1,' not in out:
            bad.append(f'the bus sim: {la and la[0]}; verdict {verdict}')
        # the trace: that cycle carried the empty bus's byte (a 400/800: the address's high byte), not the
        # Pico's; and the run went on to its end
        import cycles
        rec, after = None, 0
        with cycles.TraceReader(tr) as r:
            for c in r:
                if c.n == n:
                    rec = c
                elif c.n > n:
                    after += 1
            complete = r.complete
        if rec is None or rec.addr != a or not rec.rw or rec.data != a >> 8 or v != a >> 8:
            bad.append(f'the trace\'s cycle {n}: {rec}; logged ${v:02X}; the empty bus there is ${a >> 8:02X}')
        if la and int(la[3], 16) == a >> 8:
            bad.append(f'the Pico\'s own byte there is the empty bus\'s (${a >> 8:02X}): the check shows nothing')
        if not complete or after < 100000:
            bad.append(f'the run after it: {after} cycles, the end mark {complete}')
        why = (f'clock {n}, ${a:04X}: the Pico\'s ${la[3].upper() if la else "?"} late, the 6502 read ${v:02X}; '
               f'{after} cycles more; the bus sim {verdict}; {ls_speed(out)}')
    finally:
        ls_done(d)
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else why


LS_STAND_IN = r"""
// ls-report's stand-in for the bus sim: every asked cycle answered "nothing driven, RD4 and RD5 low" (no
// cartridge). standfail: its verdict FAIL (exit 1). goneat=CLOCK: after that cycle's answer it closes its
// end of the pipe and stays for 2 s more.
import { readSync, writeSync, closeSync } from 'fs';
const opts = process.argv.slice(2);
const goneat = Number((opts.find((x) => x.startsWith('goneat=')) || '=-1').split('=')[1]);
writeSync(2, 'stand-in: started\n');
const buf = Buffer.alloc(65536);
let have = Buffer.alloc(0);
const need = (n) => {
	while (have.length < n) {
		let k = 0;
		try { k = readSync(0, buf, 0, buf.length, null); } catch (e) { if (e.code === 'EAGAIN') continue; if (e.code !== 'EOF') throw e; }
		if (!k) return false;
		have = Buffer.concat([have, buf.subarray(0, k)]);
	}
	return true;
};
let asks = 0, last = -1, end = false;
if (need(12) && need(have.readUInt16LE(10))) {
	have = have.subarray(have.readUInt16LE(10));
	while (need(8)) {
		const n = have.readUInt32LE(0), f = have[7];
		have = have.subarray(8);
		if ((f & 0x30) === 0x30) { end = true; break; }
		if (!(f & 0x40)) continue;
		asks++; last = n;
		writeSync(1, Buffer.from([n & 255, 0, 0, 0]));
		if (n === goneat) {
			closeSync(0);
			writeSync(2, `stand-in: gone after clock ${n}\n`);
			Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 2000);
			process.exit(0);
		}
	}
}
writeSync(2, `stand-in: ${asks} asks, the last at clock ${last}; end mark ${end}\n  => ${opts.includes('standfail') ? 'FAIL' : 'PASS'}\n`);
process.exit(opts.includes('standfail') ? 1 : 0);
"""


def check_ls_report():
    """ls-report: sim.py --pico's exit status and the bus sim's report on the
    paths where it could be lost, against a stand-in bus sim (Node, no
    firmware)."""
    bad, why = [], []
    d = Path(tempfile.mkdtemp(prefix='lsr-'))
    try:
        (d / 'standin.mjs').write_text(LS_STAND_IN)

        def run(*more, car=DIAG):
            p = subprocess.run([sys.executable, str(TOOLS / 'sim.py'), str(car), '--cycles', '--osrom', str(sysrom(OS800)),
                                '--ram', '16', '--pico', str(DIAG), '--picofs', str(DIAG), '--picomap', str(DIAG),
                                '--picosim', str(d / 'standin.mjs'), *map(str, more)],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
            return p.stdout, p.returncode
        # the verdict is the exit status: PASS 0, FAIL 3, with the report printed either way
        out, code = run('--until', 0.45)
        m = re.search(r'^pico\| stand-in: (\d+) asks, the last at clock (\d+); end mark true$', out, re.M)
        if code != 0 or not m or "the bus sim's verdict: PASS (exit 0)" not in out:
            return False, f'the stand-in\'s PASS: sim.py exit {code}: {out.strip()[-500:]}'
        last = int(m[2])
        out, code = run('--until', 0.45, '--picoopt', 'standfail')
        if code != 3 or "the bus sim's verdict: FAIL (exit 1)" not in out or '--- final screen' not in out:
            bad.append(f'the stand-in\'s FAIL: sim.py exit {code}, not 3 (or its lines are missing): {out.strip()[-300:]}')
        why.append(f'exit 0 on PASS, 3 on FAIL ({m[1]} asks, the last at clock {last})')
        # the bus sim gone after its last answer: the end mark's write fails in link.close()
        out, code = run('--until', (last + 4000) / (15.7 * 1000 * LINE), '--picoopt', f'goneat={last}')
        if (code != 1 or f'pico| stand-in: gone after clock {last}' not in out
                or 'sim.py: the lockstep: the bus sim has gone (writing to it' not in out):
            bad.append(f'the bus sim gone before the end mark: sim.py exit {code}; its report lost?: {out.strip()[-400:]}')
        why.append('the report printed when the end mark can\'t be written')
        # PicoLink() itself failing (a name over 255 bytes of UTF-8): the report still printed, the process ended
        long = d / ('\u00e9' * 130 + '.car')
        try:
            long.write_bytes(DIAG.read_bytes())
        except OSError:
            long = None
            why.append('(a file name over 255 bytes can\'t be made here: PicoLink()\'s failure not run)')
        if long is not None:
            out, code = run('--until', 0.1, car=long)
            if code == 0 or 'pico| stand-in: started' not in out or 'not 255 at most' not in out:
                bad.append(f'PicoLink() failing: sim.py exit {code}; the bus sim\'s line lost?: {out.strip()[-400:]}')
            why.append('the report printed when PicoLink() fails')
    finally:
        __import__('shutil').rmtree(d, ignore_errors=True)
    for b in bad:
        print('  ' + b)
    return not bad, f'{len(bad)} differ' if bad else '; '.join(why)


LS_RUNS = {'ls-report': check_ls_report, 'ls-l1-ras': check_ls_l1(False), 'ls-l1-xl': check_ls_l1(True), 'ls-l2-ras': check_ls_l2(False),
           'ls-l2-xl': check_ls_l2(True), 'ls-late': check_ls_late}


CHECKS = {'cyc-opcodes': check_opcodes, 'cyc-selects': check_selects,
          **{f'cyc-dma-mode{m:X}': check_dma(m) for m in range(2, 16)},
          'cyc-dma-pm': check_dma_pm, 'cyc-dma-dmactl': check_dmactl, 'cyc-wsync': check_wsync,
          'cyc-nmi-vbi': check_nmi, 'cyc-irq': check_irq, 'cyc-reset-hold': check_reset_hold,
          'cyc-os-cold': check_os_cold, 'cyc-car': check_car, 'cyc-vcount-top': check_vcount_top,
          'cyc-vcount-top-code': check_vcount_top_code, 'cyc-run': check_run,
          'cyc-options': check_options, 'cyc-trace-roundtrip': check_trace_roundtrip,
          'cyc-trace-stream': check_trace_stream, 'cyc-compare': check_compare,
          'cyc-poweron': check_poweron, 'ls-link': check_ls_link}


def main():
    names = sys.argv[1:] or list(CHECKS)     # (the lockstep's runs only when named: LS_RUNS)
    CHECKS.update(LS_RUNS)
    for n in names:
        if n not in CHECKS:
            sys.exit(f'{n}: no such check ({", ".join(CHECKS)})')
    bad = 0
    for n in names:
        try:
            ok, why = CHECKS[n]()
        except Exception as e:            # (a check that can't run fails)
            traceback.print_exc()
            ok, why = False, f'{type(e).__name__}: {e}'
        print(f'{n}: {"PASS" if ok else "FAIL"}' + (f'   ({why})' if why else ''))   # (the suites' form)
        sys.stdout.flush()
        bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
