# The cycle trace: its format (version 1)

The cycle trace is every bus cycle of a simulated Atari, in clock order,
from power-on. It is written as the run goes, and can be read while it
grows.

- **Written by:** `tools/sim.py --cycles --cycletrace FILE` (this repo's
  simulator, cycle by cycle: DEVELOPMENT.md's "Cycle-exact mode"), and by
  the fault core's GHDL testbench for the cross-check
  (`tools/ghdl/tb_cycledump.vhd`: "The fault core's dump", below).
- **Read by:** `tools/cycles.py`'s `TraceReader` (this repo:
  `tools/cyclecompare.py`, which compares two traces cycle for cycle, and
  the checks), and the A8PicoCart fork's bus sim,
  which plays it to the purple-Pico firmware (`tests/sim/bus_sim.mjs
  replay=`: its reader is that fork's `tests/sim/trace.mjs`). The
  lockstep's pipe carries the same records ("The lockstep's pipe", below).

The co-sim's design: `docs/superpowers/specs/2026-12-12-atari-pico-cosim-design.md`
(K6: the trace streams, with no size limit). This page is enough to write
a reader or a writer in any language.

## The layout

A header, then one 8-byte record a bus cycle, then the end mark. Every
number is unsigned and little-endian. There is no count of records: the
trace has no size limit.

```
header (24 bytes or more: a multiple of 8)
record   (8 bytes)    clock 0
record                clock 1
...
end mark (8 bytes)
```

## The header

| Offset | Size | Field | Value |
|---|---|---|---|
| 0 | 8 | magic | the ASCII bytes `A8CYCTRC` (`41 38 43 59 43 54 52 43`) |
| 8 | 2 | version | 1 |
| 10 | 2 | header length | in bytes: 22 + the name's length, rounded up to a multiple of 8. The first record starts here |
| 12 | 2 | record length | 8 |
| 14 | 1 | machine | 0: a 400/800 (`ras`: the cartridge's pin S is RASTIME; S4 and S5 by the address alone). 1: an XL/XE (`xl`: pin S is PHI2; S4 and S5 gated by RD4 and RD5) |
| 15 | 1 | video | 0: NTSC. A scan line is 114 clocks, a frame 262 lines, a second about 1,789,773 clocks. (1 would be PAL: nothing writes it yet, and a reader may refuse it) |
| 16 | 4 | reset hold | the clocks the 6502 is held in reset from power-on: the trace's first idle records |
| 20 | 2 | name length | in bytes, 0 to 255 |
| 22 | name length | name | the cartridge image's file name, in UTF-8, with no folders |
| 22 + name length | to the header length | padding | zeros |

A reader checks the magic and the version, and refuses a version it
doesn't know. It finds the first record at the header length. Version 1's
record length is always 8: a reader refuses a header that says anything
else (`TraceReader` raises `ValueError`, as it does for a machine or a
video it doesn't know, or a header length too short for the name).

## The record

| Offset | Size | Field | Value |
|---|---|---|---|
| 0 | 4 | clock | the cycle's clock (counted from power-on, clock 0): its low 32 bits |
| 4 | 2 | address | A0-A15 (the cartridge sees A0-A12) |
| 6 | 1 | data | D0-D7: the byte written, or on a read the byte the bus carried |
| 7 | 1 | flags | below |

The flags:

| Bit | Mask | Name | Set when |
|---|---|---|---|
| 0 | `0x01` | R/W | a read (the R/W line high). Clear: a write |
| 1 | `0x02` | S4 | S4 is asserted: the cartridge's `$8000-$9FFF` |
| 2 | `0x04` | S5 | S5 is asserted: the cartridge's `$A000-$BFFF` |
| 3 | `0x08` | CCTL | CCTL is asserted: `$D500-$D5FF` |
| 4-5 | `0x30` | who | 0: the 6502 (`cpu`). 1: ANTIC (`dma`). 2: nobody (`idle`: the reset hold). 3: the end mark |
| 6 | `0x40` | | 0 in a file. On the lockstep's pipe: ask (below) |
| 7 | `0x80` | | 0 (a reader ignores it) |

S4, S5 and CCTL are active low on the cartridge connector: a set bit
means the pin is low.

### The selects

They are the lines as the machine decodes them (`tools/cycles.py`'s
`selects()` is the reference):
- **A 400/800** decodes S4 and S5 from the address alone, whatever RD4
  and RD5 say (the 400/800 Service Manual's Tables 4-2 and 4-3).
- **An XL/XE's MMU** gives S4 only while the cartridge holds RD4 high,
  and S5 only while it holds RD5 high.
- **CCTL** is decoded from the address on both.

The cartridges `sim.py` runs are all 8K at `$A000` (a plain 8K, the
AtariMax 128K and 1 MB). RD4 is always low; RD5 is high while the
cartridge is switched on (a switched-off AtariMax pulls it low). So on an
XL/XE there is never an S4, and no S5 while the cartridge is off.

### The clock

Each record's clock is one more than the record before's, except where
the simulator skipped time: `sim.py`'s SIOV shortcut makes no cycles, and
the clock jumps by the time it skipped. The records are in clock order,
and no two have the same clock.

A record holds the clock's low 32 bits. A reader gets the whole clock
back:
- the first record's clock is its 32 bits as they are;
- each later record's clock is the first clock after the record before's
  whose low 32 bits are the record's.

So two records may be at most 2^32 clocks apart (about 40 minutes).

**A reader can't detect a clock that repeats or runs back.** A record
whose low 32 bits equal the record before's reads as 2^32 clocks later,
and one that is k lower as 2^32 - k later: the rule above has no other
reading. A writer must never do either. `tools/cyclecompare.py` flags
every jump of 2^31 clocks or more between two records (20 minutes: no
writer here skips that much), which is how such a trace shows.

```
hi = 0; prev = -1
for each record (lo, address, data, flags):
    n = hi + lo
    if n <= prev: hi += 2^32; n += 2^32
    if flags & 0x30 == 0x30: the end mark (its clock n); stop
    prev = n
```

### Who drives the bus

- **idle:** the reset hold. Nothing drives the bus: the address `$FFFF`,
  a read, the data `$FF`, no select. The trace's first records, as many
  as the header's reset hold. (`sim.py`'s model.)
  - This binds every writer for the hold its header gives: that many idle
    records first, and a reader may count on it.
  - A writer whose trace starts at the reset's release gives a hold of 0
    and writes none (the fault core's dump, below).
  - An idle record anywhere else is a clock in which nothing was on the
    bus. `sim.py` writes none; the fault core's dump does, for a cycle in
    which the core made no access.
- **cpu:** the 6502's cycles, its dummy reads and writes included (64doc's
  table). During a WSYNC halt, the held read is repeated on each cycle.
- **dma:** ANTIC's cycles: the display list, the screen's and the
  characters' bytes, players and missiles, and refresh. On a refresh
  cycle nothing answers. `sim.py` puts ANTIC's refresh count in the
  address's low byte, with a high byte of 0 (no select), and the data is
  the bus's last byte on a 400/800 and `$FF` on an XL/XE.

### The end mark

The last record has who 3. Its clock is the one after the last cycle's
(its low 32 bits, read back as above). Its address, data and other flag
bits are 0. Nothing follows it.

A trace without an end mark was cut short. Either its writer is still
running, or it stopped without finishing: `sim.py` ended on an error,
and its records up to then are there.

## Streaming

- **The writer** writes the header at once, then the records in batches,
  as the run goes. `sim.py` writes every 8,192 records (64 KB), and the
  end mark when the run's cycles end.
- **A reader of a file still being written:** at the end of the data it
  waits and reads again, until it reads the end mark. If the writer is
  gone (its process has ended) and nothing more comes, the trace was cut
  short. A reader may see part of a record (a write's bytes can show in
  pieces): it keeps the part until the rest comes. Only at the very end
  of a finished file is a part record an error.
- **A pipe** carries the same bytes, and ends after the end mark.

## The lockstep's pipe

`tools/sim.py --cycles --pico UF2 --picofs IMG` runs the Atari and the
purple Pico's Fu 9000 together, cycle by cycle (the lockstep). It starts
the A8PicoCart fork's bus sim (`tests/sim/bus_sim.mjs ... lockstep`) as a
child process, with two pipes:

- **The bus sim's standard input** is this trace, as the run makes it: the
  header, a record a cycle from clock 0 (the Atari's power-on, which is
  the Pico's too), and the end mark when the run ends. A pipe that closes
  with no end mark is a run that stopped early.
- **The bus sim's standard output** is its answers: 4 bytes for each
  record that asks for one, in order. (Its report goes to its standard
  error.)

`tools/cycles.py`'s `PicoLink` is this side; the fork's `tests/sim/trace.mjs`
reads the records from the stream, and `bus_sim.mjs`'s `makeLockstep` plays
them and answers.

### What differs from a trace in a file

| | In a file | On the pipe |
|---|---|---|
| Flags bit 6 (`0x40`, ask) | 0 | set: the bus sim answers this cycle |
| S4, S5 on an XL/XE | gated by RD4 and RD5 | by the address alone, as on a 400/800 |
| The data of a read that asks | the byte the bus carried | the byte the bus carries if the cart drives nothing (the RAM's, or the empty bus's) |

- **S4 and S5** depend on RD4 and RD5 on an XL/XE, and those are the
  Pico's to drive. So the MMU is on the bus sim's side of the pipe: it
  holds S4 and S5 inactive while the Pico's RD4 and RD5 pins are low, as
  they are at each instant of the cycle.
- **The data of a read** can't be known before the answer. The record has
  what the machine has there by itself, which is what the Pico's pins see
  when something else answers (a RAM read with the RD line low).
  `sim.py --cycletrace`, which can run beside `--pico`, writes the same
  cycle to its file with the byte the bus did carry and the selects gated
  by the RD lines as the answer gave them.

### Which cycles ask

`sim.py` sets the ask bit on every cycle in which the cartridge has a say:

- every access, read or write, the 6502's or ANTIC's, to `$8000-$BFFF`
  (RD4 and RD5 decide whether the machine's RAM or the cartridge is
  there, on both machines);
- every read of `$D500-$D5FF`;
- on an XL/XE, every read of TRIG3 (`$D013`), which is RD5.

Every other cycle streams with no answer: the reset hold, the OS's own
code, the I/O chips, RAM below `$8000`, and writes to `$D5xx` (the bus
sim sees them, as every cycle).

After a record that asks, `sim.py` writes everything it has kept and
waits. It sends nothing more until the answer has come, so the two sides
can't drift: the next cycle's address may depend on the byte.

### The answer

| Offset | Size | Field | Value |
|---|---|---|---|
| 0 | 1 | sync | the asked record's clock, its low 8 bits (a reader that finds another is out of step, and stops) |
| 1 | 1 | data | the byte the cart drove on D0-D7 (0 if none) |
| 2 | 1 | flags | below |
| 3 | 1 | | 0 |

| Bit | Mask | Name | Set when |
|---|---|---|---|
| 0 | `0x01` | driven | the cart drove all of D0-D7, with one byte, at the bus sim's two check points (70 ns before PHI2's fall and 5 ns after it): data is that byte. With late: data is the byte at the second point |
| 1 | `0x02` | RD4 | the Pico holds RD4 high (taken 70 ns before PHI2's fall) |
| 2 | `0x04` | RD5 | the Pico holds RD5 high |
| 3 | `0x08` | late | the byte was not on the bus at the first point and was at the second (driven is set too); or it was there and gone by the second; or only some lines were driven |
| 4 | `0x10` | engine | the big cart's read loop runs: the cartridge is the image the menu opened, no longer the menu |

The answer is sent once the cycle's second check point has passed, 5 ns
into the next cycle. The bus sim holds that cycle's start until it has
the next record: the last cycle's address is still on the bus then (it
holds for 20 ns after PHI2's fall).

### What sim.py does with it

- **RD4, RD5:** an access to `$8000-$9FFF` is the cartridge's while RD4
  is high, one to `$A000-$BFFF` while RD5 is high: the machine's RAM (and
  an XL/XE's BASIC) is off there, and a write is lost. With the line low
  the machine's own answers, as with no cartridge. An XL/XE's TRIG3 reads
  RD5. So RD4 and RD5 decide whether the OS finds a cartridge at power-on
  and at a reset.
- **The byte:** a read the cartridge answers gets data.
- **Late or missing** (the design's K5): driven clear, or late set, on a
  read the cartridge should answer (its RD line high, or `$D5xx`). The
  6502 (or ANTIC) reads the machine's empty bus (`sim.py`'s model: a
  400/800's address high byte, an XL/XE's `$FF`), the run goes on, and
  the miss is logged: `pico: late read at <clock> <addr>` (with
  `(nothing driven)` when no byte came at all). Each kind's first 8 are
  printed, and the totals at the end. A `$D5xx` read with nothing driven
  is the cart at work on a command (the menu polls `$D500` until it
  answers again) or a cartridge's own access to its bank register: no
  late read. It is logged with its own word, `pico: d5none at <clock>
  <addr>`, and counted by itself (`pico: d5none: N`). A poll of `$D500`
  by the menu (before the big cart's read loop runs) that is answered
  late, the cart's answer beginning or changing within the cycle, is
  `pico: d5edge`, counted by itself too: the menu polls again.
- **driven on a write, or with the RD line low:** a bus fight (the menu
  loop answers every S5 cycle without looking at R/W). It changes nothing
  the machine reads; both are counted and printed at the end, and the bus
  sim counts and judges them too (`s5writes`).
- **engine:** from the first answer with it, `sim.py`'s own lines
  (`cartridge:`, the hand-over, `first result`) take the `.car` named on
  its command line as the cartridge's model. No byte the machine reads
  comes from it.

## Size

8 bytes a clock: about 14.3 MB for each second of Atari time.
- the reset hold alone: 35 ms (a 400/800) 0.5 MB, 300 ms (an XL/XE) 4.3 MB;
- the diag cartridge to the dead test's first results screen (2.8 s on a
  400/800): about 40 MB;
- 8 s: 115 MB.

## An example

An XL/XE, the reset hold 536,940 clocks (300 ms), the image
`diag-cart-8mbit.car`, RD5 high. Five made-up cycles, the fourth with RD4
low. These are the bytes `tools/cyclestest.py`'s `cyc-trace-roundtrip`
checks.

**It isn't a real run.** It shows each field once: a real trace with this
header begins with 536,940 idle records (the rule under "Who drives the
bus"), its clocks run on from 0 one by one, and an XL/XE with this
cartridge never has RD4 high.

```
41 38 43 59 43 54 52 43   magic "A8CYCTRC"
01 00                     version 1
30 00                     header length 48
08 00                     record length 8
01                        machine: XL/XE
00                        video: NTSC
6c 31 08 00               reset hold 536,940
13 00                     name length 19
64 69 61 67 ... 61 72     "diag-cart-8mbit.car"
00 00 00 00 00 00 00      padding to 48

00 00 00 00  ff ff  ff  21   clock 0, $FFFF, $FF: R, who 2 (idle)
78 56 34 12  23 a1  5a  14   clock $12345678, $A123, $5A: W, S5, who 1 (dma)
79 56 34 12  ff 9f  00  03   clock $12345679, $9FFF, $00: R, S4, cpu
7a 56 34 12  00 80  80  00   clock $1234567A, $8000, $80: W, no S4 (RD4 low), cpu
05 00 00 00  ff d5  c3  09   clock $100000005 (past 2^32), $D5FF, $C3: R, CCTL, cpu
06 00 00 00  00 00  00  30   the end mark: who 3, clock $100000006
```

## Reading and writing it

**Python** (this repo):

```python
import cycles                                   # tools/cycles.py
with cycles.TraceReader('run.trace') as r:      # follow=True, alive=...: as it grows
    print(r.version, r.machine, r.video, r.hold, r.name)
    for c in r:                                 # Cycle(n, addr, rw, data, who)
        ...
    # r.records(): TraceRecord(n, addr, rw, data, who, s4, s5, cctl)
    # r.complete: the end mark was read; r.end: its clock
```

`cycles.TraceWriter(path or file, machine, hold, name, rd=...)` writes
one. Its `sink` is the cycle sink; `close()` writes the end mark.

**Node** (a whole file):

```js
const b = fs.readFileSync(path);
if (b.toString('latin1', 0, 8) !== 'A8CYCTRC' || b.readUInt16LE(8) !== 1) throw new Error('not a version 1 trace');
const head = b.readUInt16LE(10), machine = ['ras', 'xl'][b[14]], hold = b.readUInt32LE(16);
const name = b.toString('utf8', 22, 22 + b.readUInt16LE(20));
let hi = 0, prev = -1;
for (let o = head; o + 8 <= b.length; o += 8) {
  const lo = b.readUInt32LE(o), addr = b.readUInt16LE(o + 4), data = b[o + 6], f = b[o + 7];
  let n = hi + lo;
  if (n <= prev) { hi += 2 ** 32; n += 2 ** 32; }
  if ((f & 0x30) === 0x30) break;               // the end mark
  prev = n;
  const read = f & 1, s4 = f & 2, s5 = f & 4, cctl = f & 8, who = (f >> 4) & 3;
}
```

A JavaScript number holds the clock exactly (to 2^53).

**VHDL** (a testbench writing one, with GHDL). A file of `character`
writes each character as one byte:

```vhdl
type byte_file is file of character;
file trace : byte_file open write_mode is "core.trace";

procedure put8(v : natural) is
begin
  write(trace, character'val(v mod 256));
end procedure;

procedure put16(v : natural) is
begin
  put8(v mod 256); put8(v / 256);
end procedure;

procedure put32(v : unsigned(31 downto 0)) is
begin
  for i in 0 to 3 loop
    put8(to_integer(v(8 * i + 7 downto 8 * i)));
  end loop;
end procedure;
```

Then the header (the magic's 8 characters, `put16(1)`, the header
length, `put16(8)`, the machine, the video, the reset hold, the name and
its padding), and on each clock edge a record: the clock counter's low 32
bits, the address, the data, and the flags from the core's own R/W, S4,
S5 and CCTL (a set bit for a pin that is low) and who.
`tools/ghdl/tb_cycledump.vhd` does it so (GHDL 5.0.1 writes a `file of
character` one byte a character: its traces read back with `TraceReader`).
VHDL-93 has no flush: it closes the file and opens it again to append at
each heartbeat, so a reader following it sees the records in steps.

## The fault core's dump

`tools/ghdl/tb_cycledump.vhd` writes the MiSTer Atari800 fault core's bus
in this format, for `tools/cyclecompare.py` (DEVELOPMENT.md, "The
cross-check against the fault core"). What its records are:

- **The header:** the machine as the core is set (0 its 400/800 setting,
  1 its XL), NTSC, a reset hold of 0, the cartridge image's name.
- **The clock** counts machine cycles from the reset's release: the trace
  has no reset hold. One record a cycle, none skipped.
- **cpu, dma:** the access the core made in that cycle: `PBI_ADDR_INT`,
  the 6502's R/W, the byte written or `MEMORY_DATA`, and the emulated
  cartridge's selects as `address_decoder` decodes them.
- **A refresh cycle:** who dma, the address `$0000`, a read, the data
  `$FF`, no select. The core fetches nothing in it (and names address 0).
- **idle:** a cycle with no access that isn't a refresh cycle (the first
  cycles after the release, before the 6502's reset sequence starts).
- **The selects** are the core's own. On its 400/800 setting it gates S4
  and S5 by RD4 and RD5, as on its XL: a real 400/800 doesn't
  (`cyclecompare.py`'s `rdselect` rule).

## Versions

- **1** (2026-12-12): this page.

Any change to the header or the record gets a new version number, and a
reader refuses a version it doesn't know.

## Where it is in this repo

- `tools/cycles.py`: `TraceWriter`, `TraceReader`, `TraceRecord`,
  `selects()`, and `PicoLink` (the lockstep's pipe).
- `tools/sim.py`: `--cycletrace FILE` and `--pico UF2 --picofs IMG` (with
  `--cycles`).
- `tools/cyclecompare.py`: two traces compared cycle for cycle.
- `tools/ghdl/`: the fault core's dump (`tb_cycledump.vhd`,
  `cyc_probe_pkg.vhd`, `cycledump.py`, `crosscheck.py`).
- `tools/cyclestest.py`: `cyc-trace-roundtrip` (written and read back:
  made-up cycles, a frame, the bytes above, `sim.py` on both machines,
  what the reader refuses, a run that ended early), `cyc-trace-stream`
  (read while it is written) and `cyc-compare` (`cyclecompare.py`); the
  lockstep's `ls-link` (the pipe's framing, against a stand-in bus sim)
  and, run by name, `ls-l1-ras`, `ls-l1-xl`, `ls-l2-ras`, `ls-l2-xl` and
  `ls-late` (DEVELOPMENT.md, "The lockstep").
