# The Atari and the purple-Pico cart simulated together: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Our Atari simulator, made cycle-exact, drives Mike's Fu 9000 firmware on an emulated dual-core
purple Pico. First by replaying a recorded trace, then in lockstep, until the Fu 9000 boots, its menu
works and the diag cartridge's dead test runs on it.

**Architecture:**
- **This repo (`tools/sim.py`):** a cycle layer behind `--cycles`. It produces every bus cycle from
  power-on and runs the real OS from the reset vector.
- **The fork's `tests/sim/bus_sim.mjs`:** turns each cycle into its nanosecond pin waveforms for the
  real UF2, on rp2040js with core 1 (vendored).
- **Between them:** a versioned binary record per bus cycle, written to a file (the replay) or
  streamed through a pipe (the lockstep).

**Tech Stack:**
- Python 3 / PyPy, py65 (`tools/sim.py`);
- Node, rp2040js 1.4.3 + PR #112 (vendored at the fork's `tests/sim/vendor/rp2040js/`);
- GHDL (the fault core's reference dump).

**Spec:** `docs/superpowers/specs/2026-12-12-atari-pico-cosim-design.md` (approved by Mike,
2026-12-12; calls K1-K6; Mike's test order).

## Global Constraints

- **Repos:**
  - This repo, branch `rom-id`.
  - The fork `C:\Users\you\source\A8PicoCart\A8PicoCart-400-800`: work in its own worktree, branched from
    `bigcart-all` after the dual-core vendoring has landed there.
  - The coordinator rebases and tells the A8PicoCart session ("A8PicoCart 800") before anything goes
    onto `bigcart-all`.
- **Order:** Task 1 starts after the POKEY-out plan's P1 and P2 (v0.16.2) are committed. Both change
  `tools/sim.py`.
- **`sim.py` without `--cycles`:** every existing check and suite gives the same output, byte for
  byte. The bench's 873 PASS stays 873 PASS.
- **The Fu 9000 firmware is never changed.** The reference UF2 is the newest build with a hardware
  result in the fork's `docs/TEST-LOG.md` (K2).
- **The purple Pico's GPIO map:**

  | GPIO | Signal |
  |---|---|
  | 0-12 | A0-A12 |
  | 13-20 | D0-D7 |
  | 21 | CCTL |
  | 22 | pin S |
  | 23 | R/W |
  | 24 | S4 |
  | 25 | S5 |
  | 26 | RD4 |
  | 27 | RD5 |

  Pin S is RASTIME on a 400/800 and PHI2 on an XL/XE. 250 MHz once running.
- **Machines:** a 400/800 (`ras`) and an XL (`xl`), NTSC. The reset hold at power-on: 35 ms on a
  400/800 (the design: 30-40 ms), and the XL's measured or documented value.
- **The bench is shared:**
  - Suites here only through `tools/bench.py`; the fork's through its `tests/bench.py`.
  - Test the run log only with `ATARI_BENCH_RUNLOG`.
  - Leave the cart's folders on the machines alone.
  - On this notebook, at most 2 Node processes at once and no whole suites.
- **No push** in either repo until Mike tests and says push. Commit locally, staging only your own
  files by name.
- **Images:** the Fu 9000 flash images and any game image stay local (`build/scratch/` or the fork's
  untracked test folders); none goes into a repo.

## Review Focus

1. **A run without `--cycles` changing at all.** The bench's suites, byte for byte (Task 1's and
   Task 2's step "unchanged").
2. **The 6502's page-crossing and read-modify-write cycles.** These are where a cart in `$A000-$BFFF`
   sees an extra or a missing read. Task 1's `cyc-opcodes`, with the table's dummy cycles.
3. **ANTIC's DMA from the cart window,** the display list and screen data at `$A000-$BFFF`, on the
   cycles where the real chip takes them. Task 2's `cyc-dma-*` and Task 3's dump comparison.
4. **The reset hold and the first cycles at power-on.** The Pico's pin-S measurement must see a clock
   from the start. Task 2's `cyc-reset-hold`, Task 6's L1.
5. **A late or missing byte in the lockstep:** the 6502 reads the empty bus, the run goes on, and the
   miss is logged (K5). Task 6's `ls-late`.

---

### Task 1: The 6502, cycle by cycle (this repo)

**Files:**
- Create: `tools/cycles.py` (the 6502 per-cycle access tables and the bus-cycle record)
- Modify: `tools/sim.py` (the `--cycles` option; the CPU's accesses routed through the cycle layer)
- Create: `tools/cyclestest.py` (the cycle layer's checks)
- Docs: `docs/DEVELOPMENT.md` (a "Cycle-exact mode" section)

**Interfaces:**
- **Produces:**
  - `cycles.Cycle`: `(n: int, addr: int, rw: int, data: int, who: str)`, where `who` is `'cpu'`,
    `'dma'` or `'idle'`.
  - `cycles.selects(addr, machine) -> (s4: bool, s5: bool, cctl: bool)`.
  - `cycles.ACCESS[opcode] -> list` of the per-cycle access kinds for every documented 6502 opcode,
    with the dummy reads and writes, branches taken and page-crossing variants.
- `sim.py --cycles`: each CPU access becomes one `Cycle`, in order, with the dummy cycles in place.
  `self.cycle_sink` is a callable that takes each `Cycle`; it is `None` without `--cycles`.

- [ ] **Step 1:** Write `cyc-opcodes` in `tools/cyclestest.py`. For each documented opcode and
  addressing mode, a run of that instruction alone gives the cycle count and access pattern of the
  published cycle-by-cycle table (name the source in the file; "6502_cpu.txt" / 64doc is the usual
  one), page crossing and branch cases included.
- [ ] **Step 2:** Run `python tools/cyclestest.py cyc-opcodes`. Expected: FAIL (no `--cycles`).
- [ ] **Step 3:** Implement `cycles.py` and the `--cycles` routing in `sim.py`. The approach is the
  implementer's: a py65 subclass, or a wrapper per opcode.
- [ ] **Step 4:** Run `cyc-opcodes`. Expected: PASS. Then the bench: `python tools/bench.py --build`.
  Expected: 873 PASS, 0 FAIL, 13 known gaps, outputs unchanged.
- [ ] **Step 5:** Commit: `tools: sim.py --cycles: the 6502 cycle by cycle (cycles.py, cyclestest.py)`.

### Task 2: ANTIC's DMA, the interrupts and the real OS from reset, cycle by cycle (this repo)

**Files:**
- Modify: `tools/cycles.py`, `tools/sim.py`, `tools/cyclestest.py`, `docs/DEVELOPMENT.md`

**Interfaces:**
- **Consumes:** Task 1's `Cycle`, `cycle_sink`.
- **Produces, under `--cycles`:**
  - ANTIC's DMA cycles (`who='dma'`) at their cycle within each line: display list, LMS, screen and
    character data for every mode the diag and the Fu 9000 menu use, players and missiles, refresh.
  - WSYNC halts the CPU to the line's cycle 105 (the Altirra Hardware Reference Manual's figure;
    cite it).
  - NMI (the VBI at line 248's start, a DLI at its line) and IRQ (POKEY's, as counted now) enter on
    their cycle.
  - Power-on: `idle` cycles for the reset hold (`--resethold MS`; 35 on a 400/800), then the reset
    vector of the real OS ROM. `car_cold()` and `vbi()`'s shortcuts are off.
  - The options that work with `--cycles`: `--xl`, the OS ROM, `--ram`, `--stuck`, the cart image.
    The others refuse with a message.

- [ ] **Step 1:** Write the checks:
  - `cyc-dma-mode2` (the frame's DMA pattern for a mode 2 screen) and one check per other mode used,
    each against the manual's DMA tables;
  - `cyc-wsync`;
  - `cyc-nmi-vbi`;
  - `cyc-reset-hold`: the first 35 ms are idle clocks, then the 6502 reads `$FFFC`/`$FFFD`;
  - `cyc-os-cold`: the real OS cold start reaches the cart's start vector with the diag cart, and
    the RAM sizing and cart check cycles are present.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run them. Expected: PASS. Bench: 873 PASS, outputs unchanged.
- [ ] **Step 5:** Commit: `tools: sim.py --cycles: ANTIC's DMA, WSYNC, NMI/IRQ on their cycle, the
  real OS from reset`.

### Task 3: The cross-check against the fault core (this repo; GHDL on the bench servers)

**Files:**
- Create: a testbench addition in the fault core's tree on the servers (`~/faultcore`) that dumps one
  record per bus cycle in Task 4's format: `tb_cycledump`, or a generic on `tb_core`.
- Create: `tools/cyclecompare.py` (two dumps, compared cycle for cycle).
- Save the results in `.superpowers/results/<date>-cycle-crosscheck/`.

**Interfaces:**
- **Consumes:** Task 4's record format. Write Task 4's format first if needed; the order inside the
  plan is the implementer's.
- `cyclecompare.py A B`: the first difference with 20 cycles of context, and a count by kind (CPU,
  DMA, select).

- [ ] **Step 1:** Run the fault core for 0.15 Atari s from power-on with the diag cart, on its
  400/800 and XL settings. That is about 1,000 s of GHDL each, one run per physical core. Then run
  `sim.py --cycles` for the same.
- [ ] **Step 2:** `cyclecompare.py`: every difference fixed in Tasks 1-2's code, or explained in the
  results README. An explained difference is one the real chip and the core are known to differ on.
- [ ] **Step 3:** Commit: `tools: cyclecompare.py; sim.py --cycles checked against the fault core,
  cycle for cycle`.

### Task 4: The cycle trace (this repo, documented in both)

**Files:**
- Modify: `tools/cycles.py` (`TraceWriter`, `TraceReader`), `tools/sim.py` (`--cycletrace FILE`)
- Create: `docs/design/cycle-trace-format.md`, which the fork links

**Interfaces:**
- **The header:** a magic, the version, the machine (`ras`/`xl`), NTSC, the reset hold in cycles,
  and the cart image's name.
- **One record per bus cycle:** A0-A15, R/W, S4, S5, CCTL, `who`, and the data (written, or what the
  bus carried on a read). Binary and streamed: written and readable as it grows, with no size limit
  (K6).
- `TraceReader` iterates `Cycle`s.

- [ ] **Step 1:** Write `cyc-trace-roundtrip`: a trace written and read back equals the `Cycle`s.
  Write `cyc-trace-stream`: a reader keeps up with a writer that is still running.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run them. Expected: PASS.
- [ ] **Step 5:** Commit: `tools: sim.py --cycletrace: the cycle trace (format in
  docs/design/cycle-trace-format.md)`.

### Task 5: The replay (the fork)

**Files** (the fork's worktree):
- Modify: `tests/sim/bus_sim.mjs` (`replay=FILE`)
- Create: `tests/sim/trace.mjs` (the reader)
- Docs: `tests/README.md`

**Interfaces:**
- **Consumes:** Task 4's format.
- **`bus_sim.mjs <uf2> <ras|xl> expect-pass <map> fs=<img> replay=<trace>`:**
  - It drives the pins cycle by cycle from the trace's power-on, with its existing waveform model
    and the standard `run_all.sh` parameters for `ras` and `xl` (K5).
  - On every cart read it checks that the Pico drove the trace's byte within its existing check
    window. Its existing scripted menu answers the commands (K1).
  - It prints the counts: reads right, wrong and late; the bus driven out of turn; and the Pico ms
    per wall second.

- [ ] **Step 1:** Make the traces with `sim.py --cycles --cycletrace` on both machines:
  1. the Fu 9000 menu ROM as an 8K cart, from power-on to the menu's first `$D5DF` command (Mike's
     shortest test);
  2. the diag 8 Mbit cart, from its start to the dead test's first results screen.
- [ ] **Step 2:** Write the replay cases in `run_all.sh`'s list: `replay-menu-{ras,xl}` and
  `replay-diag-{ras,xl}`, expecting PASS. Write `replay-menu-ras-wrongbyte` (the trace with one
  cart byte changed), expecting FAIL.
- [ ] **Step 3:** Implement `replay=`.
- [ ] **Step 4:** Run them here, one at a time. Expected: the four PASS, the control FAILs. Record
  the speed.
- [ ] **Step 5:** Commit in the fork: `tests: bus_sim replay=: a cycle trace from the Atari
  simulator, played to the firmware on both cores`.

### Task 6: The lockstep (both repos)

**Files:**
- This repo: `tools/sim.py` (`--pico UF2 --picofs IMG [--picomap MAP]`: starts the fork's bus sim as a
  child process); `tools/cycles.py` (the pipe's framing); `tools/cyclestest.py`.
- The fork: `tests/sim/bus_sim.mjs` (`lockstep`: Task 4's records on stdin, its answers on stdout).
- Docs: both repos.

**Interfaces:**
- **The pipe:**
  - `sim.py` sends each cycle's record. A cycle outside the cart's windows streams with no answer.
  - A cart read waits for the answer: `(data: int|None, rd4: int, rd5: int, late: bool)`. RD4 and
    RD5 changes are also piggy-backed on the next answer.
- `data None` or `late`: the 6502 reads the machine's empty bus (`sim.py`'s model), the run goes on,
  and `sim.py` logs `pico: late read at <cycle> <addr>` (K5).
- RD4 and RD5 decide whether the OS sees a cartridge at power-on and at a reset.

- [ ] **Step 1:** Write the checks in `tools/cyclestest.py`, each run once here:
  - `ls-l1-{ras,xl}`: from power-on the Fu 9000 boots, the OS starts its menu, the menu lists the
    flash image's directory, and on `ras` its bus scan settles. Read the screen's text and the menu's
    `$D5xx` echoes.
  - `ls-l2-{ras,xl}`: the diag cart opened from the menu (its `OPEN_ITEM`/`ACTIVATE` through the
    menu's keys) reaches the dead test's first results screen, which reads as `sim.py` alone shows it
    with the cart image.
  - `ls-late`: a bus sim option that makes the Pico answer late on one read. Expected: the logged
    miss and the empty bus's byte read.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement both sides.
- [ ] **Step 4:** Run them. Expected: PASS. Record the speed (Atari s per wall s).
- [ ] **Step 5:** Commit in each repo: `tools: sim.py --pico: the Atari and the Fu 9000 in lockstep`
  and `tests: bus_sim lockstep: the firmware driven by the Atari simulator, cycle by cycle`.

### Task 7: The proof against Mike's machines (both repos; the bench)

**Files:**
- `.superpowers/results/<date>-cosim-proof/` (README and a table)
- The fork: `docs/TEST-LOG.md` gets a "co-sim" column for the reference build.

- [ ] **Step 1:** List the reference build's TEST-LOG rows (K2): the menu, the 8K carts, the big
  carts that worked on the 800 and 800XL, and the recorded failures.
- [ ] **Step 2:** Run each in lockstep on the bench, through the fork's `tests/bench.py`, which logs
  in the shared run log.
- [ ] **Step 3:** Every hardware pass must pass. Every hardware failure is reproduced, or its
  difference is explained in the README.
- [ ] **Step 4:** Commit the results and the TEST-LOG column, and tell Mike the table.
