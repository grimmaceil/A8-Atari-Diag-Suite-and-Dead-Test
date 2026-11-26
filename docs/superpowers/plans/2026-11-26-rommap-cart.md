# ROM map cartridge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A separate cartridge that, with one RAM board in, shows what every ROM page from $C000 to $FFFF really reads, plus a simulator model of the 800's ROM board to test it and the dead test against.

**Architecture:** The simulator (tools/sim.py) gets an 800 ROM-board model: sockets, their selects, each chip's own selects, fights and empty reads. The tool is a new 8K MADS program in src/rommap/. It is entered by the cartridge's diagnostic flag, uses RAM and its own font, and reads each page several times with ANTIC DMA off, as the dead test does. Then it shows merged runs of pages with one result each. build.py builds it as an 8K .car, a raw .rom and a 1 MB 8 Mbit MaxFlash .bin, and deploys all three.

**Tech Stack:** MADS 6502 assembler, Python 3 tools (build.py, sim.py, deadtest.py).

**Spec:** docs/superpowers/specs/2026-11-26-rommap-cart-design.md

## Global Constraints

- Nothing else changes: every existing image stays byte for byte the same (check the sha256 of every image in build/ before and after).
- The tool uses no OS routine and no OS font (the OS chips may be missing or swapped); it carries the dead test's font (src/deadtest/font.txt).
- Reads are made with ANTIC DMA off (DMACTL = 0), as the dead test's read banks make them.
- Only 400/800 machines use the ROM-board model; XL/XE and every existing simulator option behave exactly as before (--swapchips, --nochip, --romchip and the --rom* faults stay as they are).
- Commit locally, never push. Release files in carts/ cassettes/ disks/ disk-set/ are restored (`git checkout -- carts cassettes disks disk-set`) and never committed.
- Builds deploy to //TRUENAS/Media/games/ATARI800/_diag (build.py does it); use --nodeploy while iterating.

## Review Focus

1. A chip in a socket whose selects never match it reads as no chip, and the model never makes it answer anywhere.
2. Two chips answering one address: neither one's bytes alone; the AND (and flaky bits when asked).
3. Merging: a run of pages that are consecutive pages of the same chip is one line; a break in the chip's offsets starts a new line.
4. The tool still works on an XL/XE: its own $C000 ROM, no ROM-board model.
5. The screen fits 40 columns; more runs than rows are not dropped silently.

---

### Task 1: The 800 ROM-board model in the simulator

**Files:**
- Modify: `tools/sim.py`
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces:
  - `--sockets D=<c>,E=<c>,F=<c>`, where `<c>` is `FP`, `E`, `F` or `-` (empty): which chip of the 400/800 OS image sits in which socket. The default is each chip in its own socket, which reads exactly as today.
  - `--fight and|flaky`: how two answering chips read. `and` (the default) is the AND of their bytes; `flaky` is the AND with each differing bit random per read.
  - `--emptyread addr|ff|noise`: what a selected socket with no chip answering reads. `addr` is today's floating bus, the address high byte, and is the default.

The board, from the service manual's Fig 4-10:
- **Socket wiring:** every socket gets A0-A10, A11 on pin 18 and A12 on pin 21. Pin 20 is S6 ($D000-$DFFF) for socket D and S7 ($E000-$FFFF) for sockets E and F.
- **Each chip's own selects:**
  - FP (C012399): A0-A10; pin 18 high and pin 21 high; data at a & $7FF of the FP's 2K.
  - E (C012499): A0-A11, with pin 18 = A11; pin 21 low; data at a & $FFF of the E chip's 4K.
  - F (C014599): A0-A11; pin 21 high; data at a & $FFF of the F chip's 4K.
- **The I/O region:** $D000-$D7FF keeps the I/O chips. A ROM that would answer there is not modelled.

- [ ] **Step 1: Write the failing checks** (in deadtest.py's style; exact line texts from romtext/mkromid)
  - `board-home`: `--ram 0 --sockets D=FP,E=E,F=F` gives the same lines as `rid8-bntsc`.
  - `board-mike`: `--ram 0 --sockets D=E,E=FP,F=F` with `--emptyread addr` gives `OS $D800   NOT THERE` and `OS $E000   NOT THERE`, and never `OS $F000   ... PASS`.
  - `board-mike-flaky`: the same with `--fight flaky` gives `OS $F000   UNSTABLE`.
  - Try each `--emptyread` against Mike's reading (UNKNOWN, UNSTABLE, UNSTABLE). Report which, if any, matches it; add a check for one that does. If none does, say so; don't force it.

- [ ] **Step 2: Run them to see them fail** (the options don't exist yet).

- [ ] **Step 3: Implement the model in sim.py.** Then check that the default `--sockets` reads every address exactly as before: the full `python tools/deadtest.py` passes unchanged.

- [ ] **Step 4: Run** `python tools/build.py --nodeploy && python tools/deadtest.py && python tools/deadtest.py --static && python tools/carttest.py && python tools/disktest.py`. Expected: every line PASS.

- [ ] **Step 5: Commit** `tools/sim.py tools/deadtest.py`: "sim: the 800's ROM board, chips in any socket, fights and empty reads"

---

### Task 2: The ROM map cartridge

**Files:**
- Create: `src/rommap/main.asm` (and any include it needs under src/rommap/)
- Modify: `tools/build.py` (build it: `build/diag-rommap.car` (standard 8K), `build/diag-rommap.rom` (raw 8K), and `build/diag-rommap-8mbit.bin` (1 MB: the 8K in bank 0, the rest $FF). The per-page CRC-16 tables are made from mkromid.load()'s ROMs. Deploy the three like the other images.)
- Test: `tools/deadtest.py` (or a new `tools/rommaptest.py` if that keeps deadtest.py's suite unchanged; your call, say which)

**Interfaces:**
- Consumes: Task 1's `--sockets`, `--fight` and `--emptyread`; mkromid.load(); src/deadtest/font.txt.
- Produces: the screen lines.
  - A page run: `$SSSS-$EEEE  <result>`, at most 40 columns.
  - Results:
    - `<chip name> +$ooo`: the run's first page's offset in that chip, for a non-zero offset;
    - `THE ADDRESS`;
    - `ALL $nn`;
    - `BITS VARY <list>`: for example `0-7`, or `2 5`;
    - `UNKNOWN`.
  - A title row, and a pass counter row.

- [ ] **Step 1: Write the failing checks**
  - `map-800`: a normal 800, `--ram 48` (or the sim's RAM option): the lines show $D800-$DFFF as the FP chip, $E000-$EFFF as the E chip and $F000-$FFFF as the F chip, with the rev-B NTSC names.
  - `map-xl`: an XL/XE (`--xl`): $C000-$CFFF and $D800-$FFFF as the XL OS.
  - `map-mike`: `--sockets D=E,E=FP,F=F --emptyread addr`: $D800-$DFFF and $E000-$EFFF `THE ADDRESS`; $F000-$F7FF the F chip; $F800-$FFFF not the F chip (`UNKNOWN`).
  - `map-mike-flaky`: the same with `--fight flaky`: $F800-$FFFF `BITS VARY`.
  - `map-ff`: `--emptyread ff` with an empty socket: `ALL $FF`.

- [ ] **Step 2: Run them to see them fail.**

- [ ] **Step 3: Implement.**
  - Start by the diagnostic flag, as the dead test does.
  - The tool's own display list, screen and font, all in RAM; no OS routine.
  - Each page is read 8 times with DMACTL = 0, with the screen back on between passes.
  - A CRC-16 per page, looked up in the tables.
  - Runs merged; more runs than fit go on a second screen, with SELECT flipping between them.
  - It loops for ever.

- [ ] **Step 4: Run everything.** `python tools/build.py --nodeploy && python tools/deadtest.py && <the map checks> && python tools/deadtest.py --static && python tools/carttest.py && python tools/disktest.py`. Expected: every line PASS, and every existing image byte for byte the same as before this plan.

- [ ] **Step 5: Docs.**
  - `docs/USER-GUIDE.md`: a short section on the ROM map cartridge (what it is for, put one RAM board in, how to read its lines).
  - `docs/DEVELOPMENT.md`: the tool, its tables, the simulator's ROM-board model.

- [ ] **Step 6: The deploy build and commit.**
  - Run `python tools/build.py`; it deploys.
  - Restore the release files.
  - Run `git add src/rommap tools/build.py tools/deadtest.py docs`, then commit "ROM map cartridge: what each ROM page reads, page by page".
