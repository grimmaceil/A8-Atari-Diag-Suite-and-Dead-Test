# Three Ways (R-3W) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every prompt in the dead test, the diag suite and the menu, in every format, answers each of its functions by exactly one keyboard key, one console key and one stick direction (either port), each read only once its chip answers; the dead test hands its input status to the suite, and goes on to the suite with any chip out but bank 1 RAM. 

**Architecture:** One mapping table (the spec) drives both the 6502 readers and the checks: `tools/controls.py` lists every prompt (the inventory's IDs D1-D10, S1-S17) with its functions, and the three suites generate a check per prompt x function x way from it, plus the matrix: each input chip out alone and every pair (that chip's inputs ignored, the rest answering), and a held input on every input, leaving out the combinations the fault scout marks 'never runs'. The suite's readers change in their shared source (`report.asm`, `common.asm`); the dead test's in its banks, each after a bank move where a floor is near; NOINOK images get room by moving code (banks are free on the cartridge; tapes and disks get a further load part or piece).

**Tech Stack:** MADS 6502 assembler, `tools/build.py`, the cycle-counting simulator `tools/sim.py`, the suites `deadtest.py`, `carttest.py` (cartridge and tapes), `disktest.py`, run on the bench by `tools/bench.py`.

**Spec:** `docs/superpowers/specs/2026-12-19-three-ways-design.md`; the facts: `.superpowers/sdd/2026-12-01-flow-first/three-ways-inventory.md` (read both).

## Global Constraints

- One key, one console key, one stick direction (stick 1 or 2, each port with its own held check) per function: go on SPACE/START/right; yes Y/START/right; no N/SELECT/down; tones (the code again, the next round) T/SELECT/down; flash (screen off) F/OPTION/up; retest at an end R/START/right; menu down/up -/SELECT/OPTION/down/up with digits running a line; skip S (X in test 3)/SELECT/left.
- No other input acts on a prompt: not "any key", not fire, not paddles.
- The dead test's input status (per group: keyboard, console, stick 1, stick 2; trusted, held) goes to the suite in bank 1's page; the suite never reads an input the dead test found bad or held.
- With bank 1 proved the dead test always reaches the suite, whatever chip is out (POKEY, GTIA, PIA, ANTIC).
- Each way only once its chip answers: dead test `P_POKEYQ`, `P_GTIA`, `P_PIAF`; suite `INOK` bits 0 (keyboard), 1 (console), 2 (stick).
- The exceptions are only the spec's "Where three can't be" list (inputs under test, words, no RAM, POKEY out).
- No state in a bad chip or unproved RAM (F5); no RAM, nothing goes on (R31); a fault is never a dead end (R86).
- Timings Mike ruled on stay: the pass hold 14.96 s in all; the ROM turns' 3 s hold.
- Room floors: show bank 300 B, SPKBK 1K, console bank 2K, XL/XE display banks 600 B, DEADBK and NOPIABK 1K; a floor that would be crossed means a bank move first (banks are free), never a byte pass on tested code.
- Hint rows: at most two rows of 40 columns naming the three ways (the spec's example; Mike rules the wording at the end).
- Code: the fewest lines and layers; no wrappers for their own sake; no defensive checks the hardware can't produce; constants in ROM; dense comments (why, timing, hardware). Labels, never hard-coded bank numbers (C15).
- Commits: stage only the task's files by name; trailers name the model that wrote the commit (`Co-Authored-By: Claude <Model> <version> <noreply@anthropic.com>`) and `Claude-Session: https://claude.ai/code/session_012guqqzbkSjUtsTrd6K5KcH`. No push. No deploy before Task 10.
- ONE bench pass for all the tasks together (Mike: "all of the changes can be tested in one suite pass, only break it down if you have a fail. The simulation takes a lot of resources."): tasks run only the single checks their steps name, locally; the pass is Task 9b; a FAIL there is broken down to its task. Suites only through `python tools/bench.py --build --nodeploy` (never all suites on this notebook).

## Review Focus

- A stuck input from power-on in one group (a held SPACE, a held START, stick 1 held right): that group drops, the other two answer every prompt: `3w-held-<group>` per format (Task 2's generator; each owning task makes its own green).
- A chip that answers at the boot and fails later (`pialost`, GTIA lost mid-round): its way stops counting at the next look, no false press: `3w-lost-pia`, `3w-lost-gtia` in Task 4.
- Two ways at once (SPACE and down together): the prompt takes the first seen in its fixed order go on, then the rest; never both actions: `3w-both` in Task 3 and Task 4.
- The old ways must now do nothing: any other key, fire, stick 2, left where it isn't skip: `3w-<ID>-noalias` generated per prompt (Task 2).
- No picture (GTIA or ANTIC out): every prompt still answers by its live ways (purple border on questions): `3w-nopicture-<ID>` for S4, S6, S7 in Task 3.

---

### Task 0: The bench: the least time, the load even

Mike (2026-12-19): "the goal is to complete in the least time by distributing the load evenly and using the right number of processor cores at a time on each." Today: one broker (`tools/simpool.py`) owns 64 slots (bench1 16, bench2 28 as the hub's "local", bench3 20); each suite asks for slots up to its own `--jobs`; a run takes ~16 min; the last two runs used bench1 746 checks in 248 slot-min, bench2 576 in 437, bench3 364 in 310 (bench1 ~3x faster a check).

**Files:**
- Modify: `tools/simpool.py` (the broker's slot choice), `tools/allsuites.py` (the order checks are asked in), `tools/bench.py` (the report), `.superpowers/bench-hosts.json` (slots per machine: outside git); `docs/DEVELOPMENT.md`'s bench section.

**Interfaces:**
- Produces: `build/suites/durations.json` (each check's last wall time and machine, written by every run, read by the next); the run's end line `makespan S s, idle I slot-min, per machine: busy B s of S`.

- [ ] **Step 0:** After task POG is committed on `romloop`, fast-forward `rom-id` to it (`git -C <main tree> merge --ff-only romloop`); remove the worktree `C:/Users/you/source/atari-diag-romloop` (`git worktree remove`), keep the branch. All later work is in the main tree on `rom-id`.
- [ ] **Step 1:** Measure from logs only, no extra runs (Mike: "don't run specific tests for timing! just adjust and test with the regular needed tests"): from the last regular runs' logs each check's wall time per machine; each machine's physical cores and threads (`nproc`, `lscpu`, `Get-CimInstance Win32_Processor`); the run's per-machine busy time against the makespan; the longest single check (the floor on the makespan). Write `.superpowers/results/bench-balance/MEASURE.md`.
- [ ] **Step 2:** Slots per machine = its physical cores minus one (one core left for the machine's own work: Mike's rule), set in the hosts file; afterwards each regular run's per-machine figures (Step 4's end line) say whether a machine's count moves by one, and it moves only on that evidence.
- [ ] **Step 3:** Longest first across all suites: every suite asks for its checks in the order of `durations.json`, longest first (a new check counts as the longest); the broker gives a waiting check the free slot that finishes it soonest (its machine's speed from `durations.json`).
- [ ] **Step 4:** No run of its own: the next regular bench run (Task 9b's) is the test. Expected: the same PASS/FAIL as the run before it, check for check, apart from what Task 1 changes; the end line shows the makespan against total work / total capacity and each machine's busy time. Record before/after wall time in MEASURE.md.
- [ ] **Step 5:** Commit `bench: longest first, slots by cores less one: the least time` (the hosts file stays outside git). The cart repo's bench (its own `tests/bench.py`, the shared `runs.log`) is untouched.

### Task 1: Task 19's review fixes

**Files:**
- Modify: `tools/disktest.py`, `tools/carttest.py`, the four stale texts of task-19-review.md M4.

- [ ] **Step 1:** The checks `si-disk-err-keyheld` and `si-tape-memtest-nogtia` (RED by their mutants K and R, run singly), M4's four stale texts.
- [ ] **Step 2:** Commit `0.16: Task 19's review fixes`.

### Task 2: The mapping as one table, and the checks it generates

**Files:**
- Create: `tools/controls.py`
- Modify: `tools/deadtest.py`, `tools/carttest.py`, `tools/disktest.py` (import and generate); `tools/sim.py`: the inputs the scout found unmodelled (stick 2's four directions, `--joy` taking `S2UP` etc.; a worn stick: `--joybounce PORT:SECS`, its contacts opening at random; SHIFT, CONTROL, BREAK held; the keyboard or the console keys dead while their chip answers), each a few lines beside `--joy`/`--conbounce`.

**Interfaces:**
- Produces: `controls.MAP: dict[str, tuple[int|None, int|None, int|None]]` function -> (KBCODE, CONSOL bit, the direction as a PORTA nibble, read on stick 1 and stick 2), keys `on yes no tones flash retest down up skip`; `controls.PROMPTS: dict[str, Prompt]` with `Prompt(id, images, reach, functions, exceptions)` (reach: the sim arguments and the time that bring the prompt up; functions: the subset of MAP it offers; exceptions: function -> ways missing by the spec's list); `controls.checks(suite: str) -> dict[str, tuple]` returning check entries in that suite's own tuple format, named `3w-<ID>-<fn>-<way>`, `3w-<ID>-<fn>-<way>-<chip>out` (another chip out, this way still acts), `3w-<ID>-noalias`, `3w-held-<input>` (every key group, START, SELECT, OPTION, fire 1, fire 2, each direction of stick 1 and stick 2), `3w-out-<chip>` and `3w-out-<chip>-<chip>` (POKEY, GTIA, PIA alone and in pairs; the scout's never-run combinations left out, listed in `controls.NEVER`).
- Consumes: the inventory's prompt list and room table; `docs/superpowers/specs/2026-12-19-fault-core-scout.md`'s never-run combinations.

- [ ] **Step 1:** Write `controls.py` with MAP from the spec and PROMPTS for all 27 places (D1-D10, S1-S17) in every image the inventory lists.
- [ ] **Step 2:** Wire `checks('deadtest')`, `checks('carttest')`, `checks('disktest')` into each suite's CHECKS; each generated check asserts the function's effect (the screen or bank the action leads to) within 1 s of the press. The chip-out checks run with `--emptyread noise` on a 400/800 and the 64K XL/XE's $FF bus both (the scout: the core reads a random byte where sim.py's 400/800 default reads the address).
- [ ] **Step 3:** Run, singly, one generated check of each kind (a missing way, an already-three-way action, a `noalias`, a `held`, an `out`). Expected: FAIL, PASS, FAIL, FAIL, FAIL; the whole set runs in Task 9b's one pass.
- [ ] **Step 4:** Commit `0.16: the three ways as one table, and the checks it makes`.

### Task 2b: The input hand-off, and both sticks

**Files:**
- Modify: `src/deadtest/spkbank2.asm` (`s2_hd`: the status into bank 1's page), `src/deadtest/main.asm` (`handover`), `src/system/insamp.asm` and the cartridge's `inboot` (start from the dead test's status, ANDed with the boot probe), `src/system/report.asm` (`joyc`: each port with its own held bit), the status byte's address in `src/common/` (one equate both sides use).
- Test: `3w-handoff-<group>` (a group the dead test found bad or held is never read by the suite), `3w-start-<image>` (each tape, each further part and the boot disk run the input test at their start and fill `INSTAT`: a held or chip-out group is never read after), `3w-held-stick1` (stick 1 held: stick 2 answers every prompt), `3w-held-stick2`.

**Interfaces:**
- Produces: `INSTAT` (bank 1's page byte): bit 0 keyboard trusted, 1 console trusted, 2 stick 1 trusted, 3 stick 2 trusted, 4-7 the same four held; `INOK`'s stick bit split into stick 1 / stick 2.

- [ ] **Step 1:** Write the test families; run one of each singly. Expected: FAIL.
- [ ] **Step 2:** Write `INSTAT` at stage A's sample and the hand-over; the suite's boot ANDs it into `INOK`. Every tape (each tape's start, and a further part's start) and the boot disk's start run the same input test the dead test does (the three chips' probes, then the held sample of every input, both sticks per port: one shared routine in `src/system/insamp.asm`) and fill `INSTAT` the same way (Mike: "disk and cassette could employ a similar test at the beginning of each tape and the start of the disk version").
- [ ] **Step 3:** Run. Expected: PASS. Mutant: the suite ignoring `INSTAT` (`3w-handoff-*` FAIL). Commit `0.16: the dead test hands its input status to the suite; each stick on its own`.

### Task 2c: On to the suite with any chip out but bank 1

**Files:**
- Modify: the dead test's go-on rules (`spkbank2.asm` `s2_dr`, `show.asm`, NOPIABK's hand-over), `src/system` (the suite's start with GTIA, the PIA or ANTIC out).
- Test: `3w-out-<chip>` reach the suite's menu (or its NOIN run) for POKEY, GTIA, PIA, ANTIC out and each pair the scout keeps, with bank 1 proved; with bank 1 not proved: the loop (R31).

- [ ] **Step 1:** Run the `3w-out-*` checks. Expected: FAIL where today's flow stops short of the suite.
- [ ] **Step 2:** Give each a way on (an input left by the three ways, else by itself, F1/F6); the suite runs what it can (`NOT TESTED (PART)`).
- [ ] **Step 3:** Run. Expected: PASS. Commit `0.16: the dead test reaches the suite with any chip out but bank 1`.

### Task 3: The suite's readers (INOK images)

**Files:**
- Modify: `src/system/report.asm` (`hold`, `rpkey`, `inputs`, `joyc`), `src/system/common.asm` (`yesno`, `gans`, `menu`/`mn_lp`/`mgo`, `final`, `tresult`), `src/cart/hello.asm` (`hl_ans`), `src/tape2/main.asm` (`tick`, `rwait`), `src/system/t_rom.asm` (`sk_keys`), `t_kb.asm`, `t_con.asm`, `t_joy.asm`, `t_pad.asm` (their endings and skips), the hint-row texts.
- Test: the generated `3w-S*` checks for INOK images; `3w-both`, `3w-nopicture-S4`, `-S6`, `-S7`.

**Interfaces:**
- Consumes: `controls.MAP`, `controls.PROMPTS`.
- Produces: one reader per function in `report.asm` that later images reuse: `rdfn` (returns the function pressed, or none, from the INOK-gated ways; either stick, each port by its own held bit (Task 2b); fire ignored).

- [ ] **Step 1:** Run singly one generated `3w-S*` check per prompt of the cartridge banks 0, 1, 2, 61, 66 and the INOK tapes and boot-disk pieces. Expected: FAIL.
- [ ] **Step 2:** Implement `rdfn` and use it at every S prompt; retest at an end takes R/START/right (C3); test 1's count skip and test 5's open-input skip move to S/SELECT/left; test 3's skip X/left.
- [ ] **Step 3:** Run them. Expected: PASS. Mutants: fire acting as START (a `noalias` FAILs); a held stick 1 still read (`3w-held-stick1` FAILs); the INOK bit 2 gate dropped (`3w-*-stick-*out` with the PIA out FAILs).
- [ ] **Step 4:** Room: every touched image stays within its bytes (the build stops otherwise); record before/after per image.
- [ ] **Step 5:** Commit `0.16: the suite's prompts take one key, one console key and one stick way each`.

### Task 4: The dead test's readers (show bank, NOPIABK, the speaker's banks, the console page)

**Files:**
- Modify: `src/deadtest/show.asm` (`tick`, `tk_s`), `src/deadtest/spkbank.asm` (`spk_k`, `SPKTONE`, `spk_sil`), `src/deadtest/conbank.asm` (the results page's row 22), `src/deadtest/frame.asm` (row 22 texts), the POKEY-out path from task POG.
- Test: generated `3w-D1`..`3w-D3`, `3w-D6`, `3w-D9`; `3w-lost-pia`, `3w-lost-gtia`, `3w-both`.

**Interfaces:**
- Produces: `KFN` macro (in `framemac.asm`): reads KBCODE once `P_POKEYQ` passed and gives SPACE/T/F as the function bits the show bank already uses for START/SELECT/OPTION; the stick-1 right as go on beside down/up.

- [ ] **Step 1:** Bank moves first wherever the change would cross a floor (show bank 389 B now, floor 300): move code to SPKBK2 or a new bank, as BB2/T11-2 did; record rooms.
- [ ] **Step 2:** Run singly one generated check per prompt this task cures. Expected: FAIL.
- [ ] **Step 3:** Implement `KFN` and stick right; any other key, fire and stick 2 stop acting (`noalias`); no RAM keeps R31 (no go on).
- [ ] **Step 4:** Run. Expected: PASS. Mutants: SPACE read without `P_POKEYQ` (`3w-D1-on-key-pokeyout` FAILs); right read with bank 1 not proved (`3w-D3-...` FAILs).
- [ ] **Step 5:** Commit `0.16: the dead test's prompts take one key, one console key and one stick way each`.

### Task 5: The ROM turns and the plain show

**Files:**
- Modify: `src/deadtest/romid/turn.asm` (`rdisp`), `src/deadtest/romid/plain.asm`, `src/deadtest/lineshow.asm` (`PS_KEYS`), `tools/build.py` (the bank move).
- Test: generated `3w-D7`, `3w-D8`.

**Interfaces:**
- Consumes: Task 4's `KFN`.

- [ ] **Step 1:** Move the turns' key reader out of the 11 display banks into one shared bank reached by XBANK (the XL/XE display banks are 634 B against their 600 floor), as BB2 did for the first steps.
- [ ] **Step 2:** Run singly one generated check per prompt this task cures. Expected: FAIL.
- [ ] **Step 3:** The plain banks ask `P_PIAF` before reading the stick, as every other bank does (the plain show's old "no PIA write" rule gives way to the standard probe: listed for Mike in Task 10); bank 30 (221 B) gets room by a move.
- [ ] **Step 4:** Run. Expected: PASS; the turns' 3 s hold unchanged (`rid-hold` checks). Commit `0.16: the ROM turns and the plain show take the three ways`.

### Task 6: The cartridge's long memory test and the standalone

**Files:**
- Modify: `src/tape2/main.asm` (CART build), `tools/build.py` (`build_car`: the memtest's banks), `src/deadtest/show.asm` STANDALONE, `framemac.asm` `ANYKEY`, the standalone's md5 pin (`STD_MASKED` in `tools/deadtest.py`).
- Test: generated `3w-S16-cart`, `3w-S5-cart`, `3w-D10`.

- [ ] **Step 1:** Run singly one generated check per prompt this task cures. Expected: FAIL.
- [ ] **Step 2:** Give the cartridge's long memory test INOK and `rdfn` by a second bank (every bank after it by label); the standalone gets the gates and T/F, SELECT/OPTION, down/up; row 22 stops saying `ANY KEY=GO ON` where nothing goes on.
- [ ] **Step 3:** Run. Expected: PASS. Re-base the standalone's md5 pin with the reason in its comment.
- [ ] **Step 4:** Commit `0.16: the cartridge's long memory test and the standalone take the three ways`.

### Task 7: The boot disk

**Files:**
- Modify: `src/disk/` (the pieces' table, `dload.asm` page-7 loader), `src/tape1/` (RAM8's code), the ROM piece's test 1 result moved into CONSOLE (Task 19's option (a)), `tools/build.py` (the disk's pieces), `tools/disktest.py`.
- Test: generated `3w-*-bootdisk`, Task 19's `si-disk-stuck` made to require leaving the result screen, its 400/800 twin `si-disk-nogtia-800`.

- [ ] **Step 1:** Run singly one generated check per prompt this task cures. Expected: FAIL (including the held-key dead end of task-19-review.md I1).
- [ ] **Step 2:** Move test 1's result (`tresult`, `tline`, `partial`) into CONSOLE; give the ROM piece INOK; move RAM8's input code into a piece with room so RAM8 reads gated; the loader's retry gets its stick way by moving bytes out of page 7 into the piece that calls it.
- [ ] **Step 3:** Run. Expected: PASS; re-time the disk checks that move by their measured load times.
- [ ] **Step 4:** Commit `0.16: the boot disk takes the three ways in every piece`.

### Task 8: The 8K tapes and their disk-set copies

**Files:**
- Modify: `src/tape1/`, `src/tape2/` (8K builds), `tools/build.py` (a further load part per image where needed), `tools/mkcas.py`, `tools/carttest.py`, `tools/disktest.py`.
- Test: generated `3w-*-8k01`, `-8k02`, `-8k03`, `-8k04`, `-8k06`, `-8kmem`, and the disk-set copies.

- [ ] **Step 1:** Run singly one generated check per prompt this task cures. Expected: FAIL.
- [ ] **Step 2:** For each image: INOK and `rdfn`; where 8K won't hold them with its tests, a further load part as `diag-8k-01-ram-part2` does (its file name `-partN`); diag-8k-memtest reads the stick (FIREONLY goes).
- [ ] **Step 3:** Run. Expected: PASS. Commit `0.16: the 8K tapes take the three ways (further parts where 8K won't hold them)`.

### Task 9: No gap left; the docs

**Files:**
- Modify: `docs/USER-GUIDE.md` (one controls table, every prompt's ways), `docs/DEVELOPMENT.md`, `CHANGELOG.md`, `docs/ROADMAP.md`.

- [ ] **Step 1:** `--static`: every hint row within 40 columns; no known gap.
- [ ] **Step 2:** The guide's controls section is the spec's table; each prompt's own description names its three ways and its exception if any.
- [ ] **Step 3:** Commit `0.16: the three ways in every prompt: the docs`.

### Task 9b: The one bench pass

**Interfaces:**
- Consumes: Task 0's balanced bench; every task's commits.

- [ ] **Step 1:** Run the bench once (`python tools/bench.py --build --nodeploy`). Expected FAILs: only the timing ones listed in task-RL-report.md (59), task-PO-report.md (55), task-POG-report.md and those the three-ways tasks move, each with its measured cause.
- [ ] **Step 2:** Re-time each listed timing FAIL to its measured time, the reason in the check's comment; any other FAIL is broken down to its task and fixed there (single checks), never narrowed.
- [ ] **Step 3:** A second pass only if Step 2 changed code (checks' times alone are re-run singly). Expected: 11/11 suites, 0 FAIL, 0 known gaps. Commit `0.16: the round lengths re-timed (one pass)`.

### Task 10: Review and deploy for Mike's testing

- [ ] **Step 1:** Whole-branch review (Fable) of Tasks 1-9 against the spec and the inventory.
- [ ] **Step 2:** Fix round(s) as the review asks, proved by single checks; one more bench pass only if code changed.
- [ ] **Step 3:** `python tools/build.py --deploy` (the next v0.16.N); commit its VERSION line.
- [ ] **Step 4:** Mike's test list: per format, per prompt, the three ways and the exceptions; the rulings to confirm (the hint rows' wording; fire acts on no prompt; either stick answers, each dropped alone when held; skip moved to S/SELECT/left; the plain show's `P_PIAF`; the standalone's re-based pin).
