# The Atari and the purple-Pico cart, simulated together (design)

Date: 2026-12-12. It spans two repos:
- this repo (`rom-id`): the Atari side, `tools/sim.py`;
- Mike's A8PicoCart Fu 9000 fork (`C:\Users\you\source\A8PicoCart\A8PicoCart-400-800`, public as
  grimmaceil/A8PicoCart-Fu-9000): the Pico side, `tests/sim/bus_sim.mjs`.

## Why

Mike, 2026-12-12: "we are on a side mission here for two projects". The A8PicoCart and this diag
both need an Atari and a purple-Pico cart simulated together.

- **For the cart now:** to test the Fu 9000 firmware against real Atari software, cycle by cycle, on
  the 400/800 and XL/XE buses. "It should work with the a8picocart fu 9000 because that works on the
  machines."
- **The order of the first tests (Mike, 2026-12-12):** "Use cart suite deadtest itself is most
  comprehensive in short order. even shorter is booting the pico fu 9000 first and the menu works".
  1. **Shortest:** the Fu 9000 boots from power-on and its menu works.
  2. **Then:** the diag cartridge's dead test, the most thorough test in the least time.
- **For the diag later (not this design):** a phase where the diag also runs on the Pico cart
  itself, **in addition to the Atarimax version** (Mike: "this is in addition to the atarimax
  version, max accessibility"; the Atarimax version's fixes come first). The Pico serves the dead test and suite with the same steps and flow ("the new
  pico test would reuse all the steps and flow of the current cartridge"), and adds three things:
  - it watches the bus;
  - it logs to its own flash;
  - it changes the ROM screens live, as ANTIC and GTIA read them from the cart window.

  That phase can't be built or tested without this one.

## What Mike decided

- **Lockstep, with a replay as its first step** (2026-12-12).
- **The Pico side is the Fu 9000 firmware as it runs on his machines,** on both of the RP2040's
  cores. The emulator is rp2040js with core 1 (PR #112, merged onto 1.4.3; the spike passed). It is
  kept in the fork under `tests/sim/vendor/`, not in `node_modules`, so the fork's bench machines
  get it (that work is under way).
- **The Atari side is this repo's simulator, made cycle-exact.**
- **The board is the purple Pico.** Its header pins are the RP2040's GPIOs by number, as the firmware
  uses them:

  | GPIO | Signal |
  |---|---|
  | 0-12 | A0-A12 |
  | 13-20 | D0-D7 |
  | 21 | CCTL |
  | 22 | pin S: PHI2 on an XL/XE, RASTIME on a stock 400/800 |
  | 23 | R/W |
  | 24 | S4 |
  | 25 | S5 |
  | 26 | RD4 |
  | 27 | RD5 |

  16 MB of flash; 250 MHz once running.

## How the Fu 9000 synchronises (what the Atari side must give it)

From `atari_cart.c` (`measure_bus_timing`, the `CALL_ENGINE` loops), `bus_timing.h` and the fork's
README:

- **Start-up:**
  - At power-on the Pico runs its ring oscillator (about 6.5 MHz) through a deliberately tiny
    crt0, then goes to 250 MHz and raises RD5 first in `main()`.
  - A 400/800 lets the 6502 out of reset 30-40 ms after power-on (an RC into a CD4050), and the
    OS then looks for a cartridge at once.
- **Measuring pin S:**
  - Its low time and period are averaged over 128 bus cycles, timed with SysTick, and repeated
    until two measurements agree.
  - After a power-on it keeps measuring until 200 ms after the Pico's boot (deadline 250 ms).
  - A period of 112-170 core cycles is a bus. Low about half the cycle means PHI2; low under a
    third means RASTIME.
- **Each bus cycle:**
  - XL/XE: wait for PHI2 to rise, sample, answer, wait for the fall.
  - 400/800: a cycle starts at pin S's fall (PHI2's fall), and the bus is sampled about 200 ns into
    PHI1. Up to 30 core cycles more are allowed for a late select (the 800's CCTL).
  - At the menu's start on a 400/800, the firmware scans its sample point with the menu's echo and
    settles mid-window.

The firmware adjusts its own timing (the measurement, the scan). So the Atari side doesn't have to be
electrically exact: the fork's bus sim already models the nanosecond waveforms. **What the Atari side
must get exactly right is the cycle sequence:**
- every bus cycle, in order;
- each cycle's address, R/W, the cart's selects and the data;
- the 6502's extra cycles;
- ANTIC's DMA (display list, screen and character data, players and missiles, refresh);
- clock cycles from power-on, the reset hold included.

## Approaches

The Atari side (Mike picked 1):
1. **This repo's simulator, made cycle-exact.** Fast, and it keeps every fault model here (RAM, the
   PIA, POKEY, GTIA, the empty buses), which the Pico diag will need. Its cycle sequence is checked
   against the references below. **Picked.**
2. **Altirra.** Cycle-exact and fast, but none of our fault models, Windows only, and the fork's
   Altirra tests model the cart in a script, not with the real firmware.
3. **The MiSTer fault core in GHDL.** Exact, with our faults, but about 6,600 s per Atari second
   before the Pico is added. Kept as a reference.

The connection (Mike picked A, with B as its first step):
- **A. Lockstep.** The two simulators run together, one Atari bus cycle at a time. The Atari reads
  the byte the Pico drove.
- **B. Replay.** The Atari side records its cycles; the Pico side plays them and checks the
  cartridge's answers. No feedback.
- (A 6502 and a bare Atari written into the bus sim itself was dropped: it loses this repo's chips
  and faults.)

## Goals

1. **The cycle layer** (`tools/sim.py`, behind a new option): every bus cycle from power-on.
   - **Each cycle carries:**
     - the full address (A0-A12 are what the cart sees);
     - R/W;
     - S4 (`$8000-$9FFF`), S5 (`$A000-$BFFF`) and CCTL (`$D500-$D5FF`), as the machine decodes them;
     - who drives the bus (the 6502, ANTIC's DMA, or nothing during the reset hold);
     - the data, written or read.
   - **The 6502:** the exact access pattern of every opcode: its dummy reads and writes,
     read-modify-write's double write, branches and page crossings.
   - **ANTIC:** DMA steals cycles where ANTIC does: the display list, screen and character data for
     the modes the diag and the Fu 9000's menu use, players and missiles, and refresh. WSYNC's halt
     and the frame's lines are cycle-counted.
   - **Machines:** the 400/800 (pin S = RASTIME) and the XL/XE (pin S = PHI2), NTSC. The reset
     hold at power-on is a parameter, 30-40 ms on a 400/800.
2. **The checks of the cycle layer:**
   - every 6502 opcode's cycle count and access pattern, against a published cycle-by-cycle table;
   - the frame's DMA pattern for each ANTIC mode used, against the Altirra Hardware Reference
     Manual;
   - short runs, cycle for cycle, against a reference: the GHDL fault core's bus, dumped by its
     testbench, and Altirra where it can export a per-cycle trace.
   - **Without the new option,** every existing check and suite gives the same output, byte for
     byte.
3. **The replay (B), first:**
   - `sim.py` writes a cycle trace: a compact binary file, one record per bus cycle, its format
     documented in both repos.
   - The fork's bus sim plays it to the Fu 9000 firmware, both cores, from power-on. On every
     cartridge read it checks the byte the Pico drove, and when, against the byte `sim.py`'s own
     cartridge model served.
   - **First uses, in Mike's order, on a 400/800 bus and an XL bus:**
     1. power-on to the menu's first command: the menu ROM served while the OS starts it;
     2. the diag's 8 Mbit cartridge (CAR type 75, the Fu 9000's big cart), from its start to the dead
        test's first results screen.
4. **The lockstep (A), second:**
   - The two run together, joined by a pipe. Each bus cycle goes from the Atari side to the Pico
     side.
   - On a cartridge read the Atari side waits for the Pico's byte and uses it. Cycles outside the
     cart's windows stream without waiting.
   - RD4 and RD5 come back from the Pico and decide whether the Atari sees a cartridge, at power-on
     and on a reset.
   - The run starts at power-on on both sides, so the Pico's measurement and the menu's
     sample-point scan happen as on the machine.
   - **Its milestones, in Mike's order:**
     - **L1:** power-on, the Fu 9000 boots, and its menu works: commands answered, the directory
       listed, and the 400/800's bus scan settled.
     - **L2:** the diag cartridge opened from the menu, to the dead test's first results screen.
5. **The proof against hardware:** the co-sim reproduces the Fu 9000's recorded results on Mike's
   machines (the fork's `docs/TEST-LOG.md`): the menu and 8K carts start on a real 800, and the big
   carts that work on the 800 and 800XL. A case that works on the machine must work in the co-sim,
   or the difference is found and written down.

## Non-goals

- Electrical behaviour: voltage levels, ringing, bus fights, current.
- The Pico diag firmware itself (the later phase).
- The RP2040's PIO (the firmware doesn't use it), GDB on core 1, PAL (later).
- Replacing the fork's Altirra or rp2040js tests: this adds to them.

## Anti-goals

- **Changing the Fu 9000 firmware to suit the simulation.** The firmware is the UF2 that runs on the
  machines.
- **A co-sim that passes where the machine fails,** or fails where it works, left unexplained.
- **Slowing or changing this repo's suites.** The cycle layer is opt-in and costs nothing when off.

## Constraints

- **Repos:** `rom-id` here, the fork's line `bigcart-all` there. The fork's work goes in its own
  worktree and is rebased onto `bigcart-all` only after telling the A8PicoCart session, which checks
  its bench.
- **No push** in either repo until Mike tests and says push.
- **The bench is shared:**
  - Suites here only through `tools/bench.py`; the fork's through its `tests/bench.py`.
  - Both write `~/.atari-bench/runs.log`.
  - Leave the cart's folders on the machines alone.
- **Speed:** the Pico runs about 140 core cycles per Atari bus cycle (250 MHz), about 250 million per
  Atari second, on two emulated cores.
  - Measure it at the replay step.
  - Long runs go on the bench machines, one run per slot.
- **`sim.py` runs under PyPy on the bench:** the cycle layer must too, with the same output as
  CPython.

## Calls made after the builder's read (Claude's; Mike may change them)

- **K1. The replay starts when the cart starts.**
  - The Fu 9000's menu (`$D5DF` commands, `$D500` polls, the 400/800 bus scan) needs feedback, so
    the bus sim's existing scripted menu drives everything before `ACTIVATE`. The trace takes over
    from there.
  - "From power-on" belongs to the lockstep.
  - The replay checks the Pico's bytes against what `sim.py`'s cart model serves: the AtariMax 1 MB
    banking of the 8 Mbit diag cart (type 75), and a plain 8K cart.
- **K2. The reference firmware** is the newest Fu 9000 UF2 with a hardware result in the fork's
  `docs/TEST-LOG.md` (the build of Mike's 2026-12-05 report, which the log names). If Mike runs
  something else, he says so.
  - The flash image holds the first uses' images, kept local; nothing private goes in a repo.
  - **The proof set** is that build's TEST-LOG rows. Every recorded pass must pass. Every recorded
    failure is reproduced, or the difference is explained in writing.
- **K3. How exact the Atari side is:**
  - The cycle option runs the real OS from the reset vector: its cold start, RAM sizing and cart
    check, and the VBI and keyboard IRQ through the OS. `car_cold()` and `vbi()`'s shortcuts are
    off.
  - NMIs and IRQs arrive on their cycle: the VBI at line 248's start, a DLI at its line; POKEY's
    timers and keyboard as `sim.py` counts them now.
  - SIO keeps `sim.py`'s shortcut, since no first use needs it.
  - **What works with the cycle option now:** the machine, the RAM size, the cart image, and the RAM
    faults (`--ram`, `--stuck`). The other options come later, with the Pico diag.
- **K4. Where the fork's work starts:**
  - The co-sim branches from `bigcart-all` after the dual-core work (the vendored rp2040js, now on
    `sim-core1-spike`) has landed there.
  - The coordinator rebases it and tells the A8PicoCart session first.
- **K5. Timing:**
  - The bus sim's standard parameter sets in `run_all.sh`, for `ras` (400/800) and `xl`, stand for
    Mike's machines.
  - A cartridge read passes when the byte is right and on the bus within the bus sim's existing
    check window (the 6502's data setup).
  - **In the lockstep, a late or missing byte:** the 6502 reads the machine's empty bus (`sim.py`'s
    model: varying on a 400/800, `$FF` on an XL/XE). The run goes on, as on the machine, and the
    miss is logged.
- **K6. How far the first type-75 run goes:**
  - To the dead test's first results screen, a few Atari seconds; that runs locally.
  - A full round and the suite go on the bench later.
  - The trace streams (written and read as it goes), with no size limit.

## Left to the builder

- The 6502 cycle table's source and form; ANTIC's DMA rules beyond the modes named (the Altirra
  Hardware Reference Manual, `.superpowers/refs/`).
- The trace and pipe format (binary, versioned), and the pipe itself (stdin/stdout, a socket):
  batching, and how RD4/RD5 changes travel back.
- How the GHDL testbench dumps a per-cycle bus for the cross-check, and whether Altirra can export
  one.
- Where in each repo the new code lives, its names, and its checks' names.
- The order of the ANTIC modes, and which games or images join the replay set after the first uses.
