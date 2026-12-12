# POKEY out first (for Mike's next MiSTer run) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** With POKEY out, the dead test stays and loops its tests one per screen, by itself, reading
no input. This build goes to Mike's MiSTer as v0.16.2.

**Architecture:**
- The flow-first plan's Task 10 (the plain show: screens drawn by ANTIC from ROM display lists,
  timed by counted loops, not POKEY) comes first, as written there.
- Then a cut-down rewrite of its Task 11, per the approved design: the out rule, no hand-over, no
  input, and the ROM phase's turns after the code with RAM good too.
- The words on the console speaker (Task 12) and stage A's results page (C16) come later.

**Tech Stack:** MADS 2.1.9 (6502), Python (`tools/sim.py`, `tools/deadtest.py`, `tools/build.py`).

**Spec:**
- `docs/superpowers/specs/2026-12-11-pokey-out-cycle-design.md` (approved by Mike, 2026-12-12:
  "approve the POKEY-out design too. come on do the pokey out for my next test run on mister").
- The flow-first plan `docs/superpowers/plans/2026-12-01-flow-first.md`: its Global Constraints, the
  rulings F1-F7, its calls C5, C6 and C9, and Task 10's text.

## Global Constraints

- **Order (Mike, 2026-12-12):** this plan runs now, before the flow-first plan's Tasks 7-9. Task 10's
  "Run them on Task 9's build" reads "on the current build (v0.16.1)". Where Task 10 names a bad-PIA
  bank (`NOPIABK`, `SPKNPBK`) that doesn't exist yet, skip it and note it for Tasks 8-9.
- **Every input may read as pressed with POKEY out** (Mike): a POKEY-out round reads none.
- **Deploy:** only the coordinator deploys, with `python tools/build.py --deploy` (v0.16.2), after
  the review. Implementers use plain builds, which no longer deploy.
- **Whole suites only on the bench:** `python tools/bench.py --build`. One bench run at a time: the
  hub's copy of the repo is shared.
- **No push.** Commit locally, staging only your own files by name.
- **The known gaps** (13 after v0.16.1) stay known gaps. A new miss is a FAIL.
- **The standalone** keeps its masked md5 (`static_standalone_masked`).

## Review Focus

1. **A 400/800's varying bus with POKEY out, across seeds.** Never a hand-over, a skip, a restart or a
   blank screen. `pk-out-noise-s{1,2,3}` (Task P2).
2. **Every input held from power-on with POKEY out.** The same screens at the same times.
   `pk-out-allheld*` (Task P2).
3. **POKEY's other faults still go on** (timer 4 dead; RANDOM and timer 1 dead). `pk-t4-key*`,
   `pk-pokeydead-go` (Task P2).
4. **POKEY lost mid-run.** The next round never hands over. `pk-late-*` (Task P2).
5. **ANTIC out or VCOUNT stuck,** with POKEY good or out: the plain show's loop still ends.
   `pl-noantic*`, `pl-vc0` (Task P1).

---

### Task P1: The plain show (the flow-first plan's Task 10, as written)

Implement Task 10 of `docs/superpowers/plans/2026-12-01-flow-first.md`: its files, interfaces, checks,
mutants and docs. That covers `P_FRAME`, `P_LINE`, `P_TIMER2`, `lineshow.asm` (`KSETUP`, `KTIMER`,
`KBEAT`, `PSHOW`, `PS_KEYS`), `T_POK`'s timer, and `sim.py`'s `--noantic` and `--pokeyt4from`.
The order note in the Global Constraints applies.

- **Produces** for P2:
  - `P_TIMER2 fail` (A, X);
  - `PSHOW` (a turn's line on the plain show: Y the line);
  - `PS_KEYS` (the key reads after each outer turn: P2 adds a "no input" way);
  - `PS_N1` and `PS_N2` (the outer turns' counts, measured).
- **Commit:** `0.16: the ROM lines go on with POKEY's timer or the frame clock out (the plain show)`.

### Task P2: POKEY out loops by itself, reading no input (cut-down Task 11)

**Files:**
- `src/deadtest/probe.asm`: `P_POKEYOUT`, the out rule.
- `src/deadtest/show.asm`: `show`'s probes.
- `src/deadtest/spkbank.asm`: `spk_k`, `spk_end`.
- `src/deadtest/romid/turn.asm` and `lineshow.asm`: `PS_KEYS`, the hold.
- `src/deadtest/romid/common.asm` and `show.asm`: the ROM phase's "no RAM anywhere" gate.
- `src/deadtest/frame.asm` / the plain show's display lists: row 22.
- `tools/sim.py`, if a model is missing.
- `tools/deadtest.py`.
- Docs: `docs/USER-GUIDE.md` ("With POKEY out: beeps on the speaker"), `docs/DEVELOPMENT.md`,
  `CHANGELOG.md`.

**Interfaces** (the design's D1, D2, D4, D5, D7-D10):
- `P_POKEYOUT out` (A, X):
  - out when `P_POKEY0` fails;
  - also out when `P_POKEY0` passes, RANDOM reads the same 16 times with SKCTL 3, `P_TIMER` fails
    and `P_TIMER2` fails;
  - otherwise falls through (POKEY is there).
- **A POKEY-out round:**
  - the RAM test; stage A where a page passed; the code on the console speaker (`SPKBK`, as
    today); then the ROM phase's turns, RAM good or not (the machine test, then the OS regions,
    ANTIC, GTIA, POKEY and the PIA);
  - each turn on the plain show (title, line, row 22): ~1.5 s, then the hold ~3 s;
  - then `round`.
  - **No input is read anywhere in it:** not `spk_k`'s START, fire, SELECT or sticks; not
    `PS_KEYS`; not the stuck sample. It never goes to `handover`.
  - Row 22: `POKEY OUT: NO KEYS, IT LOOPS BY ITSELF`.
  - The speaker bank's screen while the code plays shows the RAM's line: `RAM PASS`, `NO RAM` or the
    first fault (the 2026-11-27 design's "The RAM screen in the plain show"), or keeps today's one
    line where that doesn't fit. Say which.
- **POKEY there but faulty** (the out rule falls through): today's flow is unchanged. Timer 4 dead
  still goes on at a key (`pk-t4-key`); this task doesn't build Task 11's keyboard rule (C5).
- **Not in this task:** the words on the console speaker (Task 12), stage A's results page (C16),
  F4's warnings. The turns are silent apart from the code.

- [ ] **Step 1: Write the checks:**
  - `pk-out`, `pk-out-xl`, `pk-out-xe`: no `hand-over at` in 150 s; every turn's line in order on
    the plain show, each held about 4.5 s; two rounds; row 22's line.
  - `pk-out-allheld`, `-xl`, `-noram`: POKEY out, with START, SELECT, OPTION, fire and every stick
    direction held from 0 s. The same lines at the same times (±0.5 s) as `pk-out` / `pk-noram`. No
    blank screen (DMACTL never 0 in a turn). No hand-over.
  - `pk-out-start` (a cover): START at 30 s changes nothing.
  - `pk-out-noise-s{1,2,3}` (`BUS800`, seeds): as `pk-out`.
  - `pk-t4-key`, `-xl` (`--pokeyt4dead`, a key at 25 s): handed over.
  - `pk-pokeydead-go` (`--pokeydead`, a key): handed over.
  - `pk-late-pass-xl` (`--nopokeyat 6`): no hand-over in 120 s, with START at 40 s.
  - `two-none-alone`, `-xl`, if they exist: expect no hand-over.
- [ ] **Step 2: Run them on Task P1's build.** Expected: FAIL all but the covers and `pk-t4-key*` and
  `pk-pokeydead-go` (they go on today).
- [ ] **Step 3: Implement** the interfaces above.
- [ ] **Step 4: Run the checks again**, then `python tools/bench.py --build`. Expected: every suite
  0 FAIL, the 13 known gaps. Re-measure any check the change re-times, and say which.
  - Mutants: `spk_k`'s `handover` left in (`pk-out-start` FAILs); SELECT read in a turn
    (`pk-out-allheld` FAILs); the out rule as `P_TIMER` alone (`pk-t4-key` FAILs).
- [ ] **Step 5: Docs and commit.**
  - The guide, plainly: with POKEY out it never goes on to the diag; every test on its own screen,
    about 4.5 s each, round after round, by itself; no key does anything (every input may read as
    pressed); no serial; no words yet.
  - `DEVELOPMENT.md`, `CHANGELOG.md` (v0.16.2).
  - Commit: `0.16.2: with POKEY out the dead test stays and loops its tests by itself, reading no
    input (F14)`.

### Task P3 (the coordinator): review and deploy v0.16.2

- [ ] A Fable review of P1 and P2, then fix rounds as needed.
- [ ] `python tools/build.py --deploy` gives v0.16.2. Tell Mike what to look for with POKEY out on
  the MiSTer fault core (400/800 and XL settings), and that words come later.
