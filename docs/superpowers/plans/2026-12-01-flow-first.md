# Flow first: no dead ends after a fault — Implementation Plan (revision 3)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** after any fault, every test that doesn't need the bad part runs and shows its result, and the run goes on to the suite, which runs everything it can; only what needs the bad part says NOT TESTED / NOT CHECKED. No dead ends, no lock-ups, no wait on an input the fault makes impossible (ruling R86).

**Architecture:**
- The dead test becomes a loop: each round re-runs the RAM test, stage A (the OS chips' CRC32s, the chips) and the round's sounds, so a fault that starts late is caught on a later round (p1 Task 1, the dead-test half of a burn-in). A good machine loops until a fresh press. Every test paints the border with its part's colour as it starts, so a hang shows where.
- A failsafe PIA probe runs first and silently: its writes can't move an XL/XE's or a 130XE's memory controller whichever PIA register they land in; it decides only whether the RAM test may store its results in the PIA. The PIA's verdict is shown and sounded last in the round.
- A round with a bad PIA runs in second assemblies of the show and speaker banks that read no PIA and keep no state in it (F5). Every input is trusted only after its chip's probe; a stuck input is a friendly finding, never a block (F4); with no input left the run goes on by itself (F1, F6). The words also go to the console speaker (F7).
- The suite gets one input-trust byte set by chip probes and a stuck-input sample at its boot; every wait counts only the inputs that can end it; tests that need a failed part say NOT TESTED; test 1 reads a 400/800's OS with the PIA bad; the picture check includes GTIA. The OS chips are read 16 times with RAM.

**Tech Stack:** 6502 assembly (MADS via `tools/build.py`), Python 3 (`tools/sim.py` on py65, `tools/deadtest.py`, `tools/carttest.py`, `tools/disktest.py`, `tools/allsuites.py`, `tools/mksignals.py`, `tools/mkdtext.py`, `tools/mkwords.py`, `tools/mkrread.py`).

**Spec (read with this plan):**
- R86 and Mike's words: `.superpowers/sdd/2026-11-30-d3-fixes-and-signals/progress.md`, "Mike, 2026-12-01 evening".
- The dead ends, ranked: `.superpowers/results/2026-12-01-flow-audit/FLOW-AUDIT.md` (**audit**; "audit #n" is its row).
- Mike's MiSTer run: `.superpowers/results/2026-12-01-mike-mister/README.md` (**mister**); its four differences investigated: `.superpowers/results/2026-12-01-mister-diffs/DIFFS.md` (**diffs**; sections 1 and 4 landed, sections 2 and 3 pending).
- The reviews this revision answers: `.superpowers/sdd/2026-12-01-flow-first/plan-review.md` (**review**: C1-C2, I1-I15; and "Re-review (revision 2)": R1-R9).
- The ledger: `.superpowers/sdd/2026-12-01-flow-first/progress.md` (F1-F7; rulings go on from R87).
- The branching model: `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md` (**tree**), `docs/superpowers/specs/2026-11-27-deadtest-more-design.md` (**more**).
- D3 and the signals: `docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md` (**signals**), `docs/superpowers/plans/2026-11-30-d3-fixes-and-signals.md` (**d3**).
- The tree's phase 1 plan: `docs/superpowers/plans/2026-11-29-deadtest-tree-phase1.md` (**p1**).

Short names: **guide** `docs/USER-GUIDE.md`, **dev** `docs/DEVELOPMENT.md`, **Sources** `docs/design/atari-rom-sockets.md` "## Sources".

## What changed

- **Revision 2** answered the first review (C1, C2, I1-I15) and Mike's MiSTer requests: the failsafe PIA probe, the breadcrumb colours, the words on the speaker (d3 Task 19 moved in), GTIA bad going on, 16 ROM passes, "a PIA fault can show as RAM BAD", the looping round (p1 Task 1 moved in).
- **Revision 3** answers the re-review:
  - R1: F4 in the suite (Task 17).
  - R2: the PIA write rules made consistent (no IRQ enable, CA2/CB2 inputs allowed), the suite's boot added, a gate on the A0 halt (Tasks 5-7).
  - R3: `in-a1-late` pinned after the fault (Task 13).
  - R4: F1 per wait (Tasks 17-18).
  - R5: `np-nostate` moved to the task that can pass it (Task 9).
  - R6: F6's count in the proved RAM (Task 15).
  - R7: 16 passes with RAM only (Task 16, which also takes diffs section 1).
  - R8: stuck inputs sampled only from chips that pass (Task 14).
  - R9: Tasks 4 and 10 split (now 5-7 and 13-15); the breadcrumbs moved to Task 3.
  - The minors: `--auto` taught to leave a pass alone (C14), XEGS PB6, "a key without SHIFT", "plug a joystick in", `SPKBK`'s font.
  - Q1 and Q3 are ruled (F6, F7); one question is left.

## Mike's answers and the coordinator's rulings (recorded; they bind every task)

- **F1 (Mike):** with no working input left the run goes on by itself: the dead test after one play of the code, only with bank 1 proved; the suite after a sound or question plays three times (the RAM summary's AUTON rule), a yes/no question counting as not answered. "No working input" is judged per wait: the inputs that can end this wait, less what the test is testing (ruling on R4).
- **F2 (Mike):** only a probed keyboard key stops a spoken word; START and fire act between words.
- **F3 (Mike):** with RAM good keep stage A's CRC screen; the no-RAM ROM lines don't also run each round (they run where stage A can't read the OS: no good page, or the PIA bad).
- **F4 (coordinator):** a stuck input (a button or key held from power-on) is a finding shown with the friendly warning (orange flash, three "pew" beeps, never red or the buzz), and is dropped from the press groups; it never blocks going on. With no other input left, F1 applies. **In the suite too** (ruling on R1): at its boot, after the probes, a held group clears its `INOK` bit and plays the friendly warning; no `waitrel` waits on a group that is held or untrusted.
- **F5 (coordinator, Mike's standing rule):** a round with a bad PIA keeps no state in the PIA: its flow state is which code runs (the bank sequence; cartridge banks are free) or the CPU's registers, flags and S. No "page read back" scheme.
- **F6 (coordinator, Mike: "bad gtia could go on to diag too"):** with GTIA out (its console probe fails: no picture) and bank 1 proved, the dead test goes on by itself after three plays of the code. The count lives in the proved RAM (F6 applies only with bank 1 proved).
- **F7 (coordinator, approval 11 "both outputs"):** the words play on POKEY and the console speaker always; `build.py --nospkwords` keeps POKEY only.
- **The 16 passes (ruling on R7):** in stage A (with RAM) and the suite's test 1 only (Mike: "harden the redundant crc8 test in the first pass of the dead test and in the diag later"). The no-RAM turns keep their byte-twice check, and the loop reads every ROM again each round.
- **Earlier, still binding:** the pass is held 15 s in every round and a fresh press goes on at once (Mike's answer 4 of 2026-11-27); a dead PIA doesn't block going on where this round's RAM test proved bank 1 (answer 2); "halt on RAM failure" (R31).

---

## Base and order

- **Branch `rom-id`, local, work in place.** Base e78f114 (code 43e99c7). Its allsuites (10 of 10, 801 PASS) is saved in `.superpowers/results/` and stands.
- **This plan runs before d3's Tasks 17-20.** It takes d3 Task 7 (superseded by Task 13), d3 Task 19 (moved in as Task 12) and the colour table of d3 Task 17 (Task 3).
- **It supersedes p1's plan for:** Task 1 (Task 2, stage A kept: F3), 2a (Task 4), 2b (Tasks 5-9), 3 (Task 10), 4 (Task 11), and the probe, simulator, keys and last-resort parts of 6a-6c (Tasks 13-15). p1's text for those is not executed.
- **Left in p1 for later:** 5a-5c (the PIA-good round's remaining PIA flags and node page), 6a's V-free `skind`, 7 (life sign), 8 (G3), 9-10 (the CPU check), 11 (the suite's font after S), 12. A suite burn-in (the suite looping its tests, a PIA check per test: diffs section 4) is later scope.
- **Tasks, one implementer at a time:** 1 room and the simulator's timers; 2 the loop; 3 the breadcrumbs; 4-9 the PIA (the audit's worst rows and Mike's lock-ups); 10-12 POKEY; 13-15 the dead test's inputs; 16 ROM stability; 17-21 the suite; 22 done.

### Where each finding goes

| Finding | Task |
|---|---|
| audit #1 PIA A1 from power-on (mister: "red blank tone frozen") | 4-9, 13 |
| audit #2, #2b PIA out (mister: "halt after reporting ram") | 4-9 |
| mister: "the pia test locks up and is not failsafe"; the A0-at-1 halt | 5 (the table, the gate on diffs section 2), 6, 7 |
| audit #3 POKEY out; audit #4 timer 4 dead | 10-12; the suite 17 |
| audit #5 GTIA out; mister: "bad gtia could go on to diag too" | 13, 15 (F6); the suite 17, 18, 21 |
| audit #6 PIA A0: OS NOT CHECKED, never on | 8, 9 |
| audit #6s test 1 with the PIA bad | 20 (400/800); the XL/XE deferred (C17) |
| audit #7 VCOUNT stuck: suite tests 2-6 `fail 8` | 18 |
| audit #8 GTIA out: the suite's menu with no picture | 21 |
| audit #9 FX5-S | 17 |
| review C1, C2; re-review R1, R4: no input left, tests 2 and 4, stuck keys in the suite | 11, 13-15; 17, 18 |
| mister: late faults undetected; "a looping burnin is needed" | 2 |
| mister: a colour per test | 3 |
| mister: "unstable roms are passing crc" (diffs section 1) | 16 |
| mister: "PIA can also trigger ram bad" | 6 (docs) |
| the BAREVC tapes hang with VCOUNT stuck | 19 |

## Pre-flight (the coordinator, before Task 1)

1. Record the base. `python tools/build.py`: exit 0, nothing new to deploy. Record every release file's md5 and `build/diag-deadtest.car`'s (expected `763fc278…`).
2. Record each bank's bytes free: `build.py` prints the console, system and word banks'; for the others FONTAT ($BC00) less the code's end from the bank's `.lab` (the ledger's method; the review's reads 19 higher on every bank, say which). Expected: the show bank 206, DEADBK about 2,698, stage A's banks 310, the console bank about 5.5K, cartridge bank 0 354, the system banks 130 and 73, KBBK 2,994, the display banks 3K or more.
3. In the ledger: the model rule (step 5), the Global Constraints as `global-constraints.md`.
4. Ask Mike the one question; give him the calls and "Waiting on information". Nothing waits on the question (Task 3 builds with the recommended value; his answer changes one row).
5. Models: Opus implementers and reviewers until **Dec 6, 5 pm**; then Fable for task reviewers and for Tasks 5, 6, 8 and 15's implementers; Opus for the rest; Haiku for suite-only agents. On a Fable limit, Opus (R49).

## Question for Mike

1. **The RAM test's breadcrumb colour.** Each test paints the border with its part's colour while it runs (Task 3). RAM's part colour is red, but a red border means FAULT ($34). **Recommended:** RAM's crumb is the darkest red, $30, while the RAM test runs; the fault red ($34) and its flash stay the status. The other parts take d3 Task 17's colours at luminance 4.

**Waiting on information (not decisions):**
- Whether tonight's MiSTer runs were the 64K XL or the 130XE (asked).
- Diffs sections 2 and 3 (the A0-at-1 halt and scramble; A1 at 0 with no RAM). Task 5's Step 1 takes section 2's result.
- Whether each fault pick was in force (F10 after the pick: diffs section 1).

**Phase 1's pre-flight questions:** none was answered. Q9 (the gate in S) is call C1 (R31's own fallback). Q1-Q8 stay with p1's later tasks. Q10 is answered by Mike's deploy rule.

## Calls this plan makes (tell Mike; the reviewer checks them)

- **C1. Bank 1's mask in S, bank 3's in DDRA** (p1 call P1; R31's fallback). `RAMOK` is "S is 0".
- **C2. The speaker section and a copy of `skind` move to `SPKBK`** (review I6): the show bank gains 1,105 bytes; Y bit 6 is free in both banks.
- **C3. A bad-PIA round runs in `NOPIABK` and `SPKNPBK`,** second assemblies of the show and speaker banks, not in a second kernel inside the show bank (the kernel is 1,706 bytes). Which code runs carries the PIA's state (F5).
- **C4. The PIA probe that decides storage runs first, silent and failsafe; the PIA's verdict comes last.** Stage A takes the round's verdict from its entry and no longer probes the PIA (`ch_pia` goes). The PIA's code and words come from its ROM-phase turn, the round's last. If diffs section 2 shows a probe-first order can't explain or prevent Mike's A0 halt, the coordinator asks Mike before Task 6 is built (Task 5's gate).
- **C5. The keyboard is trusted after `P_POKEYQ` (IRQST's unlatched bits read 1) and `P_TIMER2` (timer 2 alone runs out)** (review C1). One rule for the keys row, the last resort, F1 and the suite's `INOK` bit 0.
- **C6. `P_LINE` times WSYNC on timers 1+2; `P_WSYNC` (VCOUNT steps once per two WSYNCs, counted) gates the speaker's words with POKEY out.**
- **C7. A word stops only on SKSTAT reading exactly $FB on three reads running** (F2): a key without SHIFT, on a working POKEY. A held SHIFT, or a latched serial error bit, stops no word; the guide says "a key without SHIFT".
- **C8. Stuck inputs (F4) are sampled only from groups whose chip passed its probe** (re-review R8): at each round's start in the dead test; with a good page stage A samples again and records them (`R_STUCK`, a result in proved RAM); at the suite's boot (`INOK`).
- **C9. A ROM-phase turn shows the title, its line and the keys row** (rows 2-7, 10-14 and 20 blank in the turn banks).
- **C10. In a bad-PIA round no turn speaks its own phrase** (F5); the PIA's turn hands its phrase to `NOPIABK` (`NP_PIA`, a phrase in that bank's own table), so "P I A bad" is still spoken, last.
- **C11. The FX2 gate and R50's naming end** (R42 was "until phase 1"; answer 2 of 2026-11-27).
- **C12. The console bank routes by the PIA probe;** DEADBK+1's `spk_n` forwards a returning word the same way.
- **C13. The store-free RAM test proves bank 1 only** (p1 call P2); banks 2 and 3 say `NOT CHECKED (PIA)`.
- **C14. A pass's row 22 says `ANY KEY=GO ON ...`** (it loops now); the simulator's `--auto` is taught to leave a dead-test pass alone, and checks that reach the suite on a passing machine press inside the pass's hold (`GO8M`) (re-review minor).
- **C15. New banks go after the last one** (`KBBK` 116): `SPKBK`, `SPKNPBK`, `NOPIABK`. If the word banks grow, `CHIPBK` and `KBBK` move; checks read every bank number from the build's labels.
- **C16. The results page with POKEY out** is built in the good page by the console bank (display data in RAM the round proved), with a marker byte.
- **C17. Test 1 with the PIA bad names a 400/800's OS ($F000 a listed chip); an XL/XE stays `NOT CHECKED (PIA)`** (review I8). The dead test's ROM lines name the XL/XE OS by region in the same round.
- **C18. The wording** (40 columns at most; Mike may reword):

  | Where | Text |
  |---|---|
  | keys: all trusted | `ANY KEY=GO ON SELECT=TONES OPTION=FLASH` (today's) |
  | keys: the keyboard untrusted (C5) | `START=GO ON  SELECT=TONES  OPTION=FLASH` |
  | keys: GTIA's probe failed (SELECT, OPTION by the stick) | `KEY=GO ON  SELECT=TONES  OPTION=FLASH` |
  | keys: both failed, the sticks there | `STICK LEFT OR RIGHT=GO ON` |
  | keys: no input left (F1, F6) | `NO KEYS: IT GOES ON BY ITSELF` |
  | a stuck input (F4): stage A's row 13; the suite's warning line | `HELD: START FIRE KEY STICK` (those held) |
  | the PIA bad: bank 1 | `BANK 1 $0000-$3FFF  OK` / `BANK 1 $0000-$3FFF  NOT PROVED` |
  | the PIA bad: banks 2, 3 | `BANK 2 $4000-$7FFF  NOT CHECKED (PIA)` |
  | the RAM line, the PIA bad (serial, the results page) | `RAM: BANK 1 PASS, 2-3 NOT CHECKED (PIA)` / `RAM: BANK 1 NOT PROVED (PIA BAD)` |
  | suite test lines | `TEST 2 NOT TESTED (POKEY)`, `TEST 3 NOT TESTED (GTIA)`, `TEST 4 NOT TESTED (PIA)`, `TEST 7 NOT TESTED (NO PICTURE)` |
  | suite machine line, the PIA bad, $F000 a listed 400/800 chip | `FOUND: 400/800 (PIA BAD)  RAM nnK ...` |

## Global Constraints

**The dead test's code:**
- No RAM, no stack, no zero page: A, X, Y, the flags, S and which code runs; except stage A, the named writes below, and F6's count. No `jsr`, `rts`, `pha`, `pla`, `php`, `plp`, `rti`. `deadtest.py --static` walks every new bank.
- **No flow state in a chip under test.** A bad-PIA round keeps none in the PIA (F5). New code adds none. A probe that fails at any point of a PIA-good round makes the rest of that round a bad-PIA round: after it nothing reads DDRB or DDRA as a result, but the ROM phase's turns, which can't tell a PIA-good round's lines from a bad-PIA round's and read them only after a probe that passed in the same frame or for the same phrase (row 22's D4 rule, `rd_vp`): there a turn's own failed probe leaves DDRB for the rest of the lines at its $00, read as RAM in bank 2 (`rd_vp`: no words; row 22's `NO GO (BANK 1)`: what a bad-PIA round's lines show), or at its $04, read as bank 2's bit 2 bad (the words go on: `rd_vp` reads bank 3's, DDRA, which the probe doesn't write; row 22's `NO GO (BANK 1)`), or, where its first reads differed (Task P1), as it was (ruling I-N1, Task 9's fix rounds 2 and 3: the failed probe's bad way leaves DDRB at its own $00 or $04). The PIA-good round's existing PIA flags stay until p1 5a; no bad-PIA path reads or writes them.
- **Every PIA write is failsafe** (Mike; re-review R2), in the dead test and in the suite's boot. Wherever a select fault (A0 or A1 stuck at 0 or 1) lands it, on a 64K XL and a 130XE, on the core's reset and a 6520's:
  - port B's pins keep PB0, PB1 and PB7 at 1 (the OS ROM in, BASIC and the self-test out);
  - on the 130XE, PB4 and PB5 at 1 (no extended access);
  - PB6 at 1, or the table shows that the cartridge in the slot overrides the XEGS's built-in game;
  - CA2 and CB2 may be inputs while a probe runs, are never driven low, and are put back after (on a probe's bad way, see below, an input left so);
  - no value that can land in CRA or CRB sets bit 0 or bit 3 (no interrupt enabled: the loaders run with `cli`, `loader.asm:89`, `dload.asm:154`);
  - nothing is written to $D301 or $D303 with bits 0, 1, 4, 5 or 7 set until A1 is proved;
  - everything a probe changes is put back on its ok and sel ways, where its reads are proved, and what it puts back is read twice alike first (a pair that differs is its bad way, nothing written yet: Task P1, the coordinator's ruling P1, where one misread put back was the round's truth); on its bad way nothing read from the PIA is written back (a read there is no evidence of what the register held), each register keeps the probe's own last write, and the two bullets above (the pins at 1, no bit 0 or 3 in CRA or CRB) rule instead (ruling M-a, Task 9's fix round: a 6520 whose direction registers read $FF after a real reset got $FF put back into DDRB, the OS ROM out).
  Tasks 5-7's `pb_safe` checks prove it, and Task 9's `np-piadead-real-*`.
- Every wait is counted (more rule B4).
- **Writes below $A000, each named by `--static`:**
  - stage A's code and page (with `R_STUCK` and F6's `R_PLAYS`);
  - FX1's store; `LIVE`'s numbers; the 8K check at $3F00;
  - `ho_go`'s $033D-$033F (in every bank that hands over);
  - the console bank's results page (B+$280-$3BF of the good page; it was B+$100-$23F until the specific-diagnoses plan's Task D2 put row 15, the detail row, at B+$0F0-$117);
  - F6's count, behind `RAMOK`;
  - the show bank's counts' watchdog, B+$40C of bank 1's page, behind `RAMOK` (Task 11's fix round 1, ruling T11-3).
  R50's stores go (Task 8).
- **"Halt on RAM failure":** nothing hands over unless this round's RAM test proved bank 1, zero page and the stack (from Task 4, S = 0).
- **Every new test paints its part's crumb at its start** (Task 3's scheme).
- **The 8K standalone** keeps md5 `763fc278…`: shared files fenced `.ifdef STANDALONE`; a new `text.txt` line joins `mkdtext.py --std`'s left-out list (`mkdtext.py:57`).
- Stage A's RAM code within $1700, its self-test window's code below $5000 in the bank-2 build (d3 P10).
- The tune's position is Y bits 1-5, 31 positions at most.
- Bracket every compound `.if` (`.if [.def A] .or [.def B]`): MADS assembled the unbracketed form as false (d3 Task 9).

**Both machines:** every behaviour check runs on a 400/800 and on `XL3` (`['--xl', '--osrom', '@29F133F7']`); where the empty bus decides, also `BUS800` (`['--emptyread', 'noise', '--floatnoise']`) and `XE3` (`['--xe', '--osrom', '@29F133F7']`). `X-xl` and `X-xe` are the twins; a sweep is `...-sN` (12 seeds, `--seeds 3` in a task's own runs). A check with no twin says why.

**Content:**
- `src/common/signals.txt` is the one source for sounds and colours; v0.16's sounds stay as alternates (`build.py --signals v16 --nodeploy` builds).
- Each format carries only code it can run. Cartridge banks are free. Where an image has no room it keeps v0.16's way, `build.py` prints which, and the guide says so. No byte-shaving of tested code.
- Docs change in the task that changes behaviour: the guide, README, dev, `CHANGELOG.md`'s 0.16 entry, the designs' As-built notes, the Sources list and the guide's "Where to read more" (with URLs) for every manual or data sheet a task rests on. MiSTer and fault-core material only in dev. Before "done", grep for the names the task made stale.
- Hardware steps never ask Mike to pull, swap or burn a chip. On the MiSTer the CPU turbo is off.

**Process:**
- `python tools/build.py` deploys (Mike: deploy before testing). Nothing else runs while it builds. `--nodeploy` only for mutants and alternate builds.
- A task's suites run on the bench, never all on this PC (it runs out of memory; Mike, 2026-12-06): `python tools/bench.py --build --nodeploy` builds on the bench's hub and runs every suite across the bench's machines (about 5 minutes; the results in `build/suites/`, the build copied back here). While iterating, single checks may run here (`python tools/deadtest.py NAME ...`, a few at a time), never a `--seeds` run or a whole suite. `tools/bench.py --attach` follows a run again after this PC restarts. Deploy: never until Task 9 empties KNOWN_GAPS (F13); from then, `python tools/bench.py --build` deploys from here.
- `deadtest.py` and `carttest.py` take exact names; sweeps are listed with Git Bash braces, e.g. `np-out-800-good-s{1,2,3}`.
- RED first: each new check FAILs on the build before the task (a "cover" PASSes before and after, and says so). The ledger records RED and GREEN. Each task names a mutant its checks catch (`--nodeploy`, then restored).
- At most 12 simulators at a time per agent.
- **Commits:** local only, never push. Stage only the task's files by name: never `git add -A` or `.`, never the tracked `-v0.15` deletions, never the untracked `-v0.16` release files, never `Atarimax/`. End each message with the attribution lines the committing agent's instructions give.

## Room (review I6)

Free = FONTAT less the code's end. Each task records its banks' figures; a task that would leave a bank under its floor stops and tells the coordinator.

| Bank | Free now | Task 1 | Later (estimates) | Floor |
|---|---|---|---|---|
| the show bank (DEADBK+1) | 206 | +1,105 (the speaker section out) +277 (`romcrc8.asm`'s unread table): about 1,588 | 2: -40; 3: -20; 8: gate out +210, `spk_n`'s forward -90; 11: heartbeat, `spdone` -250; 13-15: inputs, keys rows -400 | 300 (d3 17, 18) |
| `NOPIABK`, `SPKBK`, `SPKNPBK` | new | `SPKBK` about 2K | each about the show bank's or the speaker's size | 1K |
| DEADBK (stage B) | 2,698 | | 2: -30; 3: -20; 6: `P_PIAF`, `sbns` -700; 14: stuck sample and warning -150 | 1K |
| stage A's banks 7-9 | 310 | | 3: -20; 6: `ch_pia` out +80; 14: `R_STUCK`, row 13 -40; 15: `R_PLAYS` -10; 16: 16 passes -100 | 100 (d3 17's `R_PCOL`) |
| the console bank | about 5.5K | | 8: routing -100; 11: results page -400 (it took -2,000) | 2K (ruling T11-2: was 3K; no later task here touches it) |
| a turn's display bank | 3K+ | | 3: -20; 9: `P_PIAF`, the PIA's code -300; 10: `lineshow.asm` -500; 13: -150 | 1K; the four XL/XE display banks (`RIDTB_XC0`-`RIDTB_XF0`) 600 (ruling T12-1: a bank move only if Tasks 13-15 need more than ~150 there) |
| the word banks | (full) | | 12: +5 bytes a page; C7's stop is today's size | if they grow, `CHIPBK` and `KBBK` move (C15) |
| cartridge bank 0; the system banks; KBBK | 354; 130, 73; 2,994 | | 7, 17-21: move code to new banks rather than shave | |

`conram.asm`'s ASCII page holds 256 bytes (`conram.asm:23-25`; 186 used): only lines that go out on serial live there.

## Review Focus

1. **A dead chip's bus read as a press, a restart, a screen-off or a stuck input** (POKEY's SKSTAT, GTIA's CONSOL and TRIG, the PIA's PORTA; a random bus and a steady one): never, in the round or the suite. Tasks 13, 14, 17: `nopress-*`, `noreset-*`, `si-*-noise-*`, `in-stuck-noise-*`.
2. **A good chip passes every new probe** at 1x, 2x and 4x turbo (R19), and each simulator model matches the AHRM and the core. The probes: `P_PIAF`, `P_GTIA`, `P_POKEYQ`, `P_TIMER2`, `P_LINE`, `P_WSYNC`, the heartbeat, C7's stop. The models: CONSOL as a port, IRQST's idle bits, SKSTAT idle $FF. Covers: `pb-safe-good-*` (Task 6), `pl-good*` (Task 10), `in-good*` (Task 13), `si-good*` (Task 17); Mike's real 800 and 800XL (Task 22).
3. **No select fault moves port B** (the OS ROM, BASIC, the self-test, the 130XE's banks), on either reset, in the dead test or the suite's boot. Tasks 6, 7: `pb-safe-*`.
4. **A PIA or RAM fault that starts late** (A0 or A1 from 6 s or 30 s; a RAM bit going bad warm): caught on a later round, never a hand-over on unproved RAM, never a dark screen that can't go on. Tasks 2, 8, 13: `loop-late-*`, `np-die-*`, `in-a1-late*`.
5. **Two or three faults at once, and a stuck input with a fault** (POKEY and GTIA; POKEY and the PIA; all three; the overvolt model; START held with GTIA out), on both machines: never a wait forever, never a random go-on. Tasks 11, 13-15, 17, 18: `two-*`, `si-stuck-*`.

## The simulator models and check helpers (made in the task that first needs them)

| Model or helper | What | Task |
|---|---|---|
| timers 1 and 2 | from AUDF1/AUDF2, alone or joined (AUDCTL bit 4), at 64 kHz, 15 kHz (bit 0) or 1.79 MHz (bit 6 for timer 1); IRQST bits 0 and 1 fall while IRQEN's bit is set (sim.py `:812-813` fires timer 1 at a fixed ~4 ms and has no timer 2); windows that move are moved by measure | 1 |
| IRQST's idle bits | bit 3 (serial output complete, unlatched) 0 while the serial port is idle; bits 4-7 1 while their IRQEN bits are 0 (the AHRM's POKEY chapter; sim.py `:803` reads bit 3 as 1) | 1 |
| `enters(t, dt, sym)` | the `cartridge:` line enters the bank named sym (a `build/ridbanks.asm` symbol) within dt after t | 1 |
| `rounds(n, t1)` | the `cartridge:` line enters `DEADBK` at least n times after its first by t1 | 2 |
| `--flaky BANK:BIT:P:FROM` | a RAM bit wrong with chance P per read from FROM s (p1's N10) | 2 |
| `--auto` leaves a dead-test pass alone | it presses at `GO ON` only on a screen without `DEAD TEST -- PASS` (C14) | 2 |
| `GO8M`, `T_GO` | `['--kb', f'3F:{T_GO}:0.1']`, a key in a pass's hold (p1), in `carttest.py`, imported by `deadtest.py`; `T_GO` re-measured by each task that moves the pass (Tasks 2, 16) | 2 |
| `--cpustop @LABEL`, `crumbs`, `last_colbk` | the CPU stops at LABEL's first fetch; the COLBK writes include each part's crumb in order; the run's last COLBK write | 3 |
| `--storewatch BANK` | armed on the first switch out of BANK: `store set: ddra=$xx ddrb=$xx s=$xx pactl=$xx pbctl=$xx`, then `store: changed at T s (bank b): <old> -> <new>` (PACTL/PBCTL bit 0 only) | 4 |
| PORTA by its pins (SM-STICK) | a held direction reads 0 at PORTA whatever DDRA and the output register hold | 4 |
| `--piareset real` | a 6520's reset (ORA, DDRA, CRA, ORB, DDRB, CRB all 0); today the core's (port B's latch and DDRB $FF, `pia.vhdl:146-153` in core) | 5 |
| port B pin log, `pb_safe(t0, t1)` | sim.py prints `portb pins: T s $xx` at each change of `pins()`; `pb_safe` FAILs if PB0, PB1, PB6 or PB7 (and with `--xe` PB4, PB5) is ever 0 at the pins from t0 to t1, and if no pin log line at all came (a vacuity guard) | 5 |
| `pia_writes(t0, t1, allow)` | the events log's writes to $D300-$D303 t0-t1 are only those `allow` names (F5) | 9 |
| `--noantic`, `--pokeyt4from SECS` | ANTIC not there (fs N14); timer 4 never runs out from SECS | 10 |
| `least_on`, `plainshow`, `kernelshow` | p1's: turns that last their time; DLIST pointers into a plain list or `dtop` | 10 |
| CONSOL as a port | a CONSOL read is $0F less the keys held and less bits 0-2 last written 1 (the core's `gtia.vhdl:2081`; the AHRM pp 158, 436) | 13 |
| `--romflaky LO-HI:BIT:P`, `--romflaky LO-HI:BIT:@MS` | a bit inverted with chance P a read; or one that holds each value for MS ms (a slow flaky chip, as real ones are: diffs section 1) | 16 |
| `SUITEPEEK` | `['--bss', '0x0800', '--peek', LO-HI]` for every `suitebss` check | 17 |
| `noclk_nofail(a, b, t1)` | no item 8 in tests a-b's `BADMASK` entries at t1 | 18 |

Every time constant a check names (`T_PG`, `T_NP`, `T_TURN`, `T_WORD`, `T_LONG`, `T_SUM`, `T_R2` (round 2's start), `T_HO` 17.44 s and `T_HO_XL` 18.19 s (d3's hand-over; after Task 2 the time `GO8M` presses at), the press lists `WALK_*` and `VC0KEYS`) is measured on the built image by the task that adds it, and written beside its name with how. OS line texts are shapes: take each exact text from the existing `rid8-*`, `ridx-*`, `a-*` checks for that machine and ROM. Presses in the speaker's round hold 1.6 s or more. Existing helpers: `said`, `spoken`, `unspoken`, `never`, `ever`, `beeps`, `spknotes`, `round1`, `toggles`, `handed`, `suitebss`, `rombad`, `still`, `noclk`, `sig_speaker`, `sig_beeps`, `chipline`, `line`; constants `XL3`, `XE3`, `BUS800`, `KEYS4`, `SPKLINE`, `B2D4`, `FOUND48`.

---

### Task 1: Room in the show bank; the simulator's timers 1-2 and IRQST

The show bank has 206 bytes free; Tasks 2-15 need about 1,100 there. The speaker section (`show.asm`, `spk_loop` $A8BE to `sp_dl`'s end $AD0F, 1,105 bytes) needs no frame kernel, and `romcrc8.asm`'s 277-byte table is unread (`main.asm:153`). The simulator has no timer 2 and fires timer 1 at a fixed time (review I7).

**Files:**
- Create `src/deadtest/skind.asm` (`skind` through `skret`'s position logic, moved unchanged; included by `show.asm`, whose `skret` plays the tune, and `spkbank.asm`, whose `skret` plays the speaker).
- Create `src/deadtest/spkbank.asm`: the speaker section (`spk_loop` .. `sp_dl`, FX1's store, `NOCROSS`, `SPKK`, `SPKTONE` and the tone blocks), `skind.asm`, `framemac.asm`, `probe.asm`, the font at FONTAT, `scr` (`screen0.asm`), the speaker's text line `DT_SPK_L` (`build/dtextshow.asm`'s), and its own `handover` (R52 becomes "every bank that can go on").
- Modify `src/deadtest/show.asm`: the section out; every way to `spk_loop` becomes `ldx #SPKBK / ldy #0 / jmp XBANK`; `skret` and `sdone` lose their Y bit 6 tests.
- Modify `src/deadtest/main.asm` (`romcrc8.asm` out; `handover` where `HANDOVER` is defined); `tools/build.py` (`SPKBK` after the last bank, in `build/ridbanks.asm`); `tools/sim.py` (timers 1-2, IRQST's idle bits); `tools/deadtest.py` (`static_speaker` walks `SPKBK`; `static_handover`, `static_show_stores` list it; `enters`).

**Interfaces:** `SPKBK` entered at $A003 with Y = 0: the speaker's round as today. Y bit 6 free in both banks (C2).

- [ ] **Step 1: Add the timers and IRQST's idle bits to `sim.py`,** each with a `--static` self-check: timer 2 alone at 64 kHz with AUDF2 255 (IRQST bit 1 falls 4.0 ms after STIMER, within a line); timers 1+2 joined at 15 kHz with a count of 40; IRQST idle $F7 with IRQEN 0.
- [ ] **Step 2: Write the failing checks:**

```python
'spkbk-enter': (..., ['--nopokey'], [('fn', 6, enters(0, 6, 'SPKBK'))]),
'spkbk-enter-xl': (..., XL3 + ['--nopokey'], [('fn', 6, enters(0, 6, 'SPKBK'))]),
```

  Every `spk-*`, `code-*`, `beep-*`, `speak-*` and `ho-*` check stays as it is.
- [ ] **Step 3: Run them on the base build:** `python tools/deadtest.py spkbk-enter spkbk-enter-xl`, `python tools/deadtest.py --static`. Expected: FAIL.
- [ ] **Step 4: Implement.** Move the windows the timers move (stage A's POKEY check, `T_POK`, `chipchk`, `a-t4early`'s T) by measure, each with a comment.
- [ ] **Step 5: Run the checks again**, then the task's suite with `--words`. Expected: all PASS; the standalone's md5 unchanged; the show bank 1,500 or more free.
  - Mutant: `SPKBK`'s `handover` taken out: `ho-nopokey-*` and every check that goes on from the speaker FAIL.
- [ ] **Step 6: Docs, deploy, commit.** dev: the speaker bank, `skind.asm`, the room, the simulator's timers. Commit: `0.16: the speaker's round in a bank of its own (room); the simulator's timers 1 and 2`.

**Model:** Opus.

### Task 2: The round loops for every case (p1 Task 1, stage A kept)

Today the RAM test runs once at power-on (`main.asm:58-95`), a pass hands over by itself after 15 s (`show.asm` `ph_n`), a fault repeats its code on results from power-on (`sd_f`, `rn_e`), and the ROM phase ends in `RIDEND` -> CONBK -> `show` (`romid/common.asm:189-198`). A fault that starts after power-on is never seen ("pia a1 0/1 at 30 goes undetected"; "a looping burnin is needed").

**Files:**
- `src/deadtest/main.asm`: DEADBK's `phase` with Y = 0 is `round` (the chips set as `cold` does, no OS, then stage B).
- `src/deadtest/show.asm`:
  - `ph_n` after the pass's last part -> `round`;
  - `rn_e` after a fault's quiet -> `round`;
  - `tick` reads the keys on a pass as on a fault;
  - row 22 on a pass says the keys (C14).
- `src/deadtest/spkbank.asm`: `spk_end` after the code's pauses -> `round`.
- `src/deadtest/romid/common.asm`: `RIDEND` -> `ldx #DEADBK / ldy #0 / jmp XBANK`.
- `tools/sim.py`: `--flaky`'s FROM; `--auto` leaves a dead-test pass alone.
- `tools/carttest.py`: `GO8M`, `T_GO`.
- `tools/deadtest.py`:
  - `rounds`;
  - `GO8M` on every check that reaches the full diag on a passing machine: p1 Task 1's list (`skel-8m`, `skel-old8m`, `go-xl-romtrap`, `memtest-*`, `go-board-*`, `go-xl-*`, `go-600xl`, `self-*`, `game-*`) and every `diag-cart-8mbit.car` check in `carttest.py`.

**Interfaces:** `round`, DEADBK's $A003 with Y = 0. Every round: the RAM test, stage A where a page passed, the console bank's lines, the show (or `SPKBK`), then the next round. A pass holds 15 s each round. A fresh press with the RAM passed goes on at any time.

- [ ] **Step 1: Add `--flaky`'s FROM, `--auto`'s rule and the helpers.**
- [ ] **Step 2: Write the failing checks:**

```python
**{f'loop-good{x}': (..., m, [rounds(2, 60), ('out', '!hand-over at', 60), (5, 'ANY KEY=GO ON')]) for x, m in (('', []), ('-xl', XL3))},
'loop-noram': (..., ['--ram', '0'], [rounds(2, 150)]),
'loop-b2d4': (..., ['--stuck', '2:5:0'], [rounds(2, 90), ('out', '!hand-over at', 90)]),
**{f'loop-late-b2{x}': (..., m + ['--flaky', '2:5:1:30'],
                        [(5, 'BANK 2 $4000-$7FFF  OK'), ever(re.escape('BANK 2 $4000-$7FFF  BAD'), 120)])
   for x, m in (('', []), ('-xl', XL3))},
**{f'loop-late-a0{x}': (..., m + ['--piaa0', '0', '--piaaat', '30'], [ever('PIA BAD', 120)]) for x, m in (('', []), ('-xl', XL3))},
'go-pass-key': (..., ['--kb', '3F:9:0.2'], [handed(9, 10)]),
```

  Rewrite `show-pass` (held 15 s, then the next round) and `stagea-time`, `-xl` (on by `GO8M`).
- [ ] **Step 3: Run them on Task 1's build:** `python tools/deadtest.py loop-good loop-good-xl loop-noram loop-b2d4 loop-late-b2 loop-late-b2-xl loop-late-a0 loop-late-a0-xl go-pass-key`. Expected: FAIL all.
- [ ] **Step 4: Implement**; measure and name the round's time (good 400/800, XL3, no RAM, a fault).
- [ ] **Step 5: Run the checks again**, then the task's suite (with `GO8M`). Expected: all PASS; the standalone's md5 unchanged.
  - Mutant: `RIDEND` back to CONBK: `loop-noram` FAILs.
- [ ] **Step 6: Docs, deploy, commit.** guide "The dead test": each round re-runs the RAM test, the OS chips and the chips; a good machine loops, its pass held 15 s each round, until a key, START or fire; a fault that starts late shows on a later round; the round's times; a suite burn-in is later work. dev; tree "Phase 1" As built; `CHANGELOG.md`. Commit: `0.16: the dead test loops: every round re-runs its tests, a good machine loops until a press`.

**Model:** Opus.

### Task 3: The breadcrumb colours (Mike; with d3 Task 17's colour table)

Mike: "It could change the screen color for each test then if it gets stuck we know where better." Today the border is black until a result shows. Built here, early, so his MiSTer runs show where a hang happens while the rest is built (re-review R9). Mike's answer to the question changes one row; nothing waits.

**Files:**
- `src/common/signals.txt` `[colours]`: the parts' rows from d3 Task 17's table (OS $0E, PIA $AC, POKEY $4A, ANTIC $86, GTIA $68; RAM red), with columns `flash` (d3 Task 17's) and `crumb` (the hue at luminance 4: OS $04, PIA $A4, POKEY $44, ANTIC $84, GTIA $64; RAM $30, the question).
- `tools/mksignals.py`: `PC_<PART>` and `CRUMB_<PART>` in `build/signals.asm`; a `--static` rule that no crumb equals a status colour ($C8, $1C, $34, $28, $56).
- Each test's start (Interfaces).
- `tools/sim.py` (`--cpustop`); `tools/deadtest.py` (`crumbs`, `last_colbk`); `tools/build.py` (images with no room: printed).

**Interfaces:** `lda #CRUMB_<PART> / sta COLBK` as each test starts, today's tests:
- stage B (RAM);
- stage A: its PIA check, the OS reads (OS), and its ANTIC, GTIA and POKEY checks;
- the show bank's probes (POKEY);
- each ROM turn's first bank (its part; the machine test OS);
- the word player's phrase start (POKEY);
- the suite: `chipchk` (each part), test 1's reads (OS) and the RAM test (RAM), where the image has room.

Later tasks paint their new tests' crumbs (Global Constraints). The status colours and the code's flashes take the border back when a result shows. This takes d3 Task 17's `[colours]` file item and its generation; d3 Task 17 keeps the marker and short beeps' flash, row 9's band, `R_PCOL`, the suite's `PARTCOL`, the swatches and pictures.

- [ ] **Step 1: Write the failing checks** (each with an `-xl` twin):

```python
'crumb-order': (..., [], [('fn', 6, crumbs(0, 6, ['RAM', 'PIA', 'OS', 'ANTIC', 'GTIA', 'POKEY', 'POKEY']))]),
'crumb-order-noram': (..., ['--ram', '0'], [('fn', 60, crumbs(0, 60, ['RAM', 'POKEY', 'OS', 'ANTIC', 'GTIA', 'POKEY', 'PIA']))]),
'crumb-stop-ram': (..., ['--cpustop', '@SBBEG'], [('ev', 0, 5, 0xD01A, CRUMB_RAM, 'min', 1), ('fn', 5, last_colbk(CRUMB_RAM))]),
```

  The order is today's; Tasks 6, 9 and 14 update it (the PIA probe first, the PIA's verdict last, the stuck sample).
- [ ] **Step 2: Run them on Task 2's build.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the task's suite and `disktest.py` alone (the suite's crumbs). Expected: all PASS; `--static`'s colour rule.
  - Mutant: one turn's crumb left out (`crumb-order-noram` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide "Colours" (the generated table: each part's colour and crumb; "if it stops, the border's colour says where"); dev; `CHANGELOG.md`. Commit: `0.16: each test paints the border with its part's colour while it runs`.

**Model:** Opus.

### Task 4: Bank 1's result in S; the hand-over's gate on S (p1 Task 2a)

Today bank 1's mask is in DDRA, bank 3's in S (`stageb.asm:18-24`), and `RAMOK` reads the PIA (`framemac.asm:163-178`).

**Files:**
- `src/deadtest/stageb.asm` (`:85-171`): bank 1 first, both passes (lower 8K into DDRA, upper into DDRB); then S = bank 1's mask, leaving out the upper 8K when nothing answers there; then banks 2 and 3 into DDRB and DDRA. The standalone is fenced.
- `main.asm`: `sbdone`'s 8K rule; stage A's page by S, DDRB, DDRA.
- `framemac.asm`: `ISFAULT`; `RAMOK` = S is 0; `LIVE`'s page.
- `frame.asm`: `OSROW`'s page; row 5 from S; row 7 from DDRA.
- `skind.asm` (`skf`, `sk1n`), `show.asm` (`spkf`), `conbank.asm` and `console.asm` (`GOODPG`, `CONRAM1`).
- `tools/sim.py` (`--storewatch`, PORTA by its pins); `tools/deadtest.py`.

**Interfaces:**
- The store (C1): S = bank 1's bad bits, with zero page and the stack inside; DDRB = bank 2's; DDRA = bank 3's; PACTL bit 0 = zero page bad; PBCTL bit 0 = the stack bad.
- `RAMOK target`: `tsx` / `bne` past / `jmp target`.

- [ ] **Step 1: Add `--storewatch` and PORTA by its pins** with `--static` self-checks.
- [ ] **Step 2: Write the failing checks** (`DB` is `DEADBK` from the labels):

```python
'b-good': (..., ['--storewatch', DB], [('out', 'store set: ddra=$00 ddrb=$00 s=$00 pactl=$38 pbctl=$38')]),
'b-zp': (..., ['--storewatch', DB, '--stuck', '0000-0100:4:1'], [('out', 'store set: ddra=$00 ddrb=$00 s=$08 pactl=$39 pbctl=$38')]),
'b-stack': (..., ['--storewatch', DB, '--stuck', '0100-0200:1:0'], [('out', 'store set: ddra=$00 ddrb=$00 s=$01 pactl=$38 pbctl=$39')]),
'b-noram': (..., ['--storewatch', DB, '--ram', '0'], [('out', 'store set: ddra=$FF ddrb=$FF s=$FF pactl=$39 pbctl=$39')]),
'b-16k': (..., ['--storewatch', DB, '--ram', '0x4000'], [('out', 'store set: ddra=$FF ddrb=$FF s=$00'), ever(re.escape('BANK 1 $0000-$3FFF  OK'), 20)]),
'b-8k': (..., ['--storewatch', DB, '--ram', '0x2000'], [('out', 'store set: ddra=$FF ddrb=$FF s=$00'), ever(re.escape('BANK 1 $0000-$1FFF  OK'), 20)]),
'b-hole1': (..., ['--storewatch', DB, '--hole', '0000-4000'], [('out', 'store set: ddra=$00 ddrb=$00 s=$FF pactl=$39 pbctl=$39')]),
'b-hole2': (..., ['--storewatch', DB, '--hole', '2000-4000'], [('out', 'store set: ddra=$00 ddrb=$00 s=$FF')]),
'b-b2d4': (..., ['--storewatch', DB, '--stuck', '2:5:0'], [('out', 'store set: ddra=$00 ddrb=$10 s=$00')]),
'b-b3d2': (..., ['--storewatch', DB, '--stuck', '3:3:0'], [('out', 'store set: ddra=$04 ddrb=$00 s=$00')]),
'store-intact': (..., ['--storewatch', DB], [('out', 'store set:'), ('out', '!store: changed', 150)]),
'store-intact-xl': (..., XL3 + ['--storewatch', DB, '--stuck', '2:5:0'], [('out', '!store: changed', 160)]),
'store-intact-noram': (..., ['--storewatch', DB, '--ram', '0'], [('out', '!store: changed', 150)]),
'gate-b1': (..., ['--stuck', '1:5:0', '--kb', '3F:20:0.2'], [('out', '!hand-over at', 40)]),
'gate-b2': (..., ['--stuck', '2:5:0', '--kb', '3F:20:0.2'], [handed(20, 20.6)]),            # cover
```

  Rewrite today's `b-*` (`deadtest.py:872-891`), listing them in the commit.
- [ ] **Step 3: Run them on Task 3's build** (the names above). Expected: FAIL on the layout; `gate-*` PASS (covers).
- [ ] **Step 4: Implement**; every reader by label (grep `DDRA`, `tsx` in `src/deadtest/`).
- [ ] **Step 5: Run the checks again**, then the task's suite. Expected: all PASS; the standalone's md5 unchanged.
  - Mutants: `RAMOK` reading DDRA (`gate-b1` FAILs: it goes on); the PIA turn not putting DDRA back (`store-intact-noram` FAILs).
- [ ] **Step 6: Docs, deploy, commit.** dev: the store, the gate on S; tree "Storage": As built. Commit: `0.16: bank 1's result in S; the hand-over's gate reads no PIA (R31's fallback)`.

**Model:** Opus.

### Task 5: The PIA write table, its sources and the simulator's PIA models (no dead-test code); a gate on the A0 halt

Mike: "the pia test locks up and is not failsafe. Maybe a safer test or as a last test in the dead loop." "pia tests can lock machine right after reporting bad." On his MiSTer run PIA A0 at 1 halted after the RAM report where the 64K simulator doesn't (mister; diffs section 2, pending). On an XL/XE port B is the memory controller: PB0 the OS ROM, PB1 BASIC, PB7 the self-test; on the 130XE PB2-3 the bank, PB4 CPU and PB5 ANTIC extended access; on the XEGS PB6 its game. With A0 or A1 stuck, a write meant for port A, DDRA or PACTL lands on port B, DDRB or PBCTL.

**Files:**
- Modify `tools/sim.py`: `--piareset real`; the port B pin log.
- Modify `tools/deadtest.py`: `pb_safe(t0, t1)`.
- Modify `docs/design/atari-rom-sockets.md` Sources: the 6520 data sheet's register-select table (the builder finds, reads and cites it with its URL); the AHRM's PIA and memory-map pages; the XE FSM's and the 130XE Sams' PORTB; the XEGS's PB6.
- Create `.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`: the table.

**Interfaces:**
- **The table:**
  - It lists every PIA write the dead test makes, from the cold start through stage B and every probe (`P_PIAX`, `ch_pia`, the stick reads' PACTL toggles, `RIDPGSET`, `sp_key`).
  - It also lists the suite's boot writes: the cartridge (`boot.asm:49-70`, MACHTEST's PORTB writes, `piachk`), the tapes' and the disks' set-ups.
  - It takes each write against {A0 at 0, A0 at 1, A1 at 0, A1 at 1, no PIA} × {the core's reset, a 6520's} × {64K XL, 130XE}.
  - For each it gives the register the write lands in (the 6520's select: RS1 RS0 = 00 port A or DDRA by CRA bit 2, 01 CRA, 10 port B or DDRB by CRB bit 2, 11 CRB; on every Atari board RS1 is A0 and RS0 is A1: Sources, the 400/800 FSM fig 2-2A, the 800XL FSM pp 35-36, the XE FSM fig 2-1) and its effect at port B's pins and on CA2, CB2 and the interrupt enables.
  - Today's writes first, then the new design's (Task 6) against the Global Constraint's rules.
- **The gate (C4):** the table must explain diffs section 2's A0-at-1 halt (and scramble) or show that today's code can't cause it. If it does neither, stop: the coordinator asks Mike whether "probe first" stands before Task 6.
- Produces `--piareset real` and `pb_safe` for Tasks 6 and 7.

- [ ] **Step 1: Read diffs section 2 when it lands** (and section 3), the Sources, and the code's PIA writes; write the table.
- [ ] **Step 2: Add `--piareset real`, the pin log and `pb_safe`,** with self-checks (`pb_safe` on a hand-made image: PB0 driven low -> FAIL; no pin log -> FAIL).
- [ ] **Step 3: Run today's build against the table:** `pb_safe` runs of each fault, each reset and each machine (`mdruns.py`-style, saved to `.superpowers/results/<date>-pia-table/`), each row of the table marked "seen" or "code".
- [ ] **Step 4: Report** the table, the runs, and the gate's outcome to the coordinator. Commit (the simulator, the helper, the Sources, the table): `tools: a 6520 reset model and port B's pins in the simulator; the PIA write table`.

**Model:** Opus (Fable from Dec 6, 5 pm).

### Task 6: A failsafe PIA probe before the RAM test; the store-free RAM test; stage A told (p1 Task 2b, part 1)

Today the cold start and stage B write the PIA before any check (`main.asm:73-75`, `stageb.asm:86-94`), stage B stores its results there, and stage A, the PIA turn and the gate probe it with `$55` and `$AA` (`chips.asm`'s `ch_pia`, `probe.asm`'s `P_PIAX`). Waits on Task 5's gate.

**Files:**
- `src/deadtest/probe.asm`: `P_PIAF ok, sel, bad` (A, X; Y untouched) replaces `P_PIAX`.
- `main.asm`: `cold` and `round`'s PIA writes by Task 5's table; `P_PIAF` before stage B; `sbdone_np`; stage A entered with Y = 1 or 2.
- `stageb.asm`: stage B's set-up by the table; `sbns`.
- `stagea.asm`, `chips.asm`, `ramcode.asm`: `ch_pia` goes; `rstart` takes the verdict from its entry.
- `romid/chips.asm`: the PIA turn uses `P_PIAF rid_sh, rid_sh, rid_sh, RT_PIA_OK, RT_PIA_RS, RT_PIA_BAD`.
- `tools/deadtest.py`.

**Interfaces:**
- `P_PIAF`: three ways out as `P_PIAX` (A0's signature, A1's, any other wrong read). It follows the Global Constraint's rules: reads first; test values $00 and $04 only; nothing with bits 0, 1, 4, 5 or 7 to $D301 or $D303 before A1 is proved; no bit 0 or 3 into a control register; CA2 and CB2 never driven low; everything put back (on its ok and sel ways; on its bad way nothing read is written back: Task 9's fix round, ruling M-a). Exact reads reject a random bus about 1 time in 2^32.
- `sbns` (C13):
  - stage B's writes of $0000-$9FFF (`wrall`, both passes), then a read-back of $0000-$3FFF only; a wrong byte goes to its fail copy (which code runs);
  - $2000-$3FFF is read back only when $3F00 keeps a $55/$AA probe (the 8K rule);
  - its PIA writes follow the table;
  - it ends `ldx #$00`/`#$FF`, `txs`, `jmp sbdone_np`.
- `sbdone_np`: S = 0 -> stage A from $0400 with Y = 2; else `SHOW0`.
- Stage A entered with Y = 1 (the PIA passed) or Y = 2 (it failed: `R_ROMBAD` bit 4, FX8's `OS NOT CHECKED`, no second probe: C4).
- The crumbs: PIA at `P_PIAF`, RAM at `sbns`; `crumb-order*` updated (the PIA first).
- Consumes: Task 5's table and models; Task 4's store; Task 2's `round`.

- [ ] **Step 1: Write the failing checks:**

```python
# no select fault moves port B, on either reset, over the whole run
**{f'pb-safe-{f}-{v}-{m}-{r}': (..., mach + ['--pia' + f, v] + reset, [pb_safe(0, 90), rounds(1, 90)])
   for f in ('a0', 'a1') for v in '01' for m, mach in (('xl', XL3), ('xe', XE3))
   for r, reset in (('core', []), ('real', ['--piareset', 'real']))},
**{f'pb-safe-good-{m}': (..., mach + ['--piareset', 'real'], [pb_safe(0, 40)]) for m, mach in (('xl', XL3), ('xe', XE3))},   # covers
**{f'pb-safe-out-{m}': (..., mach + ['--nopia'], [pb_safe(0, 60)]) for m, mach in (('xl', XL3), ('xe', XE3))},
# p1 2b: A1 broken from power-on: nothing stored in the PIA; sbns proved bank 1; stage A told
**{f'np-store-a1-{v}{x}': (..., m + ['--storewatch', DB, '--piaa1', v], [('out', ' s=$00 ', 20), rombad(4, 30)])
   for v in '01' for x, m in (('', []), ('-xl', XL3))},
'np-sbns-zp': (..., BUS800 + ['--nopia', '--stuck', '0000-0100:4:1', '--storewatch', DB], [('out', ' s=$FF ', 20)]),
'np-sbns-8k': (..., BUS800 + ['--nopia', '--ram', '0x2000', '--storewatch', DB], [('out', ' s=$00 ', 20)]),
```

  The RED list comes from Task 5's table and runs (the re-review: the A0-at-1 rows may pass today; the A1-at-0 `-real` rows should fail on the cold start's `$3C`). Keep `rid-pia-*` and `c-pia-a0` green.
- [ ] **Step 2: Run them on Task 5's build** (Git Bash): `python tools/deadtest.py --jobs 12 pb-safe-{a0,a1}-{0,1}-{xl,xe}-{core,real} pb-safe-good-xl pb-safe-good-xe pb-safe-out-xl pb-safe-out-xe np-store-a1-{0,1} np-store-a1-{0,1}-xl np-sbns-zp np-sbns-8k`. Expected: FAIL as Task 5's table predicts, and `np-*`; PASS the covers.
- [ ] **Step 3: Implement.** `--static`: `sbns` joins the RAM-writing and `txs` lists; every PIA write in the dead-test banks is one the table lists.
- [ ] **Step 4: Run the checks again**, then the task's suite and both `--check`s. Expected: all PASS; the standalone's md5 unchanged; record DEADBK's and stage A's room.
  - Mutants: `P_PIAF` writing $55 to DDRB before A1 is proved (a `pb-safe-*-real` row FAILs, per the table); `sbns`'s verdict always $00 (`np-sbns-zp` FAILs).
- [ ] **Step 5: Docs, deploy, commit.**
  - guide "The PIA's register selects": the PIA is checked first, by writes that can't switch the OS ROM, BASIC, the self-test or a 130XE's banks whichever register they reach; with it bad, bank 1 is tested without storing anything in the PIA.
  - **A PIA fault can show as RAM BAD** (Mike): a select fault that reaches port B can switch the self-test ROM over $5000-$57FF or, on a 130XE, extended RAM over $4000-$7FFF, so the RAM test reads something else there; before this version the results were kept in the PIA itself. What to check: the PIA's line, at the round's end.
  - dev: the table, `P_PIAF`, `sbns`, stage A's entry; `CHANGELOG.md`.
  - Commit: `0.16: a failsafe PIA probe before the RAM test; nothing stored in a bad PIA`.

**Model:** Opus (Fable from Dec 6, 5 pm).

### Task 7: The suite's boot and `piachk` failsafe (cartridge, tapes, disks)

The suite's cartridge boot writes PBCTL $3C, PORTB $FF, DDRB $FF and runs MACHTEST's PORTB writes before `piachk` (`boot.asm:49-70`). With A1 at 0 on a 6520's reset those land in DDRB with the latch at 0: the OS ROM out, the self-test at $5000 (a false RAM BAD), a 130XE's extended banks in. `piachk`'s stated precondition, port B's latch at $FF (`piachk.asm:20-23`, `boot.asm:438-441`), is then false (re-review R2). The tapes and disks have their own set-ups.

**Files:** `src/common/boot.asm` (`:49-70`, `:430-450`), `src/common/piachk.asm`, `src/common/machtest.asm` where the suite uses it, the tapes' and disks' set-ups (`tape1/main.asm`, `disk/dload.asm` where they write the PIA); `tools/build.py` (images with no room: printed); `tools/carttest.py`, `tools/disktest.py`.

**Interfaces:** the suite's PIA writes follow the table's rules; `piachk` uses `P_PIAF`; MACHTEST runs only after `piachk` passes (with the PIA bad, `PIABAD` and no machine test, as FX9 already does for `detect`).

- [ ] **Step 1: Write the failing checks** (with a window after the hand-over):

```python
**{f'pb-safe-suite-{f}-{v}-{m}-{r}': (..., mach + GO8M + ['--pia' + f, v, '--piaaat', str(t)] + reset, [pb_safe(t, t + 60)])
   for f in ('a0', 'a1') for v in '01' for m, mach, t in (('xl', XL3, T_HO_XL), ('xe', XE3, T_HO_XL))
   for r, reset in (('core', []), ('real', ['--piareset', 'real']))},
```

  In `carttest.py` and `disktest.py`: `pb-safe-tape32-*`, `pb-safe-disk-*` (A1 at 0 and A0 at 1 from power-on, both resets, XL3 and XE3).
- [ ] **Step 2: Run them on Task 6's build.** Expected: FAIL as the table predicts.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the task's suite and `disktest.py` alone. Expected: all PASS; images without a change keep their md5.
  - Mutant: `piachk`'s reads-first block taken out (`pb-safe-suite-a1-0-*-real` FAIL).
- [ ] **Step 5: Docs, deploy, commit.** guide "When the PIA doesn't switch"; dev; `CHANGELOG.md`. Commit: `0.16: the suite's boot writes the PIA failsafe too`.

**Model:** Opus.

### Task 8: The bad-PIA round: its own banks, the console bank's routing, no state in the PIA; the gate goes (p1 Task 2b, part 2)

After Task 6 a bad PIA's round still reaches DEADBK+1, whose rows, `skind`, `spkf`, `LIVE` and sticks read the PIA, and the FX2 gate refuses every press (`main.asm:215-227`, R42).

**Files:**
- `tools/build.py`: `NOPIABK` (`main.asm` with `NOPIA=1`: `show.asm`, `frame.asm`, `skind.asm`) and `SPKNPBK` (`spkbank.asm` with `NOPIA=1`), after the last bank.
- `src/deadtest/show.asm`, `frame.asm`, `framemac.asm`, `skind.asm`, `spkbank.asm`: the `NOPIA` fences.
- `src/deadtest/conbank.asm` (`cb_go` `:66-96`), `console.asm` (the S-only RAM line).
- `src/deadtest/show.asm`: `spk_n` (`:856-878`) forwards on `P_PIAF` failing; `ho_pia`, `hp_pia` (`:215-226`) and R50's stores go. `main.asm`: `handover` without its gate.
- `src/deadtest/speak.asm`: `sp_key` writes no PBCTL bit (node 1 itself says a key stopped the word). `show.asm`'s `spk_n` and `spdone` read node 1 by Y.
- `src/deadtest/romid/common.asm`: `RIDEND` writes no PIA bit (the console bank clears PACTL bit 1 on its PIA-good way). `RIDGO`'s bit 1 is set only by DEADBK+1.
- `src/deadtest/text.txt` (C18's rows); `DT_KEYS_PIA` and its `mkdtext.py --std` entry go.
- `tools/deadtest.py` (`static_handover`, `static_show_stores`; checks).

**Interfaces:**
- **The console bank's routing (C12):** at `cb_go`, `P_PIAF`.
  - Passes: today's ways to DEADBK+1.
  - Fails, Y = 0: send the title, the S-only RAM line and, with S = 0, stage A's rows and the verdict; then `ldx #NOPIABK`.
  - Fails, a phrase from `NOPIABK` (Y > 0): send its lines; back to `NOPIABK`.
  - Fails, a phrase from DEADBK+1: drop it; on to `NOPIABK` with Y = 0.
- **`NOPIABK`:**
  - rows: 2 `ZERO PAGE  OK` and 3 `STACK      OK` with S = 0, else blank; 5, bank 1 by S (`OK`, the 8K `OK`, `NOT PROVED`); 6 and 7 `NOT CHECKED (PIA)`; 9-14 stage A's from $0400 with S = 0; 20 `DEAD TEST -- FAULT`; 22 the keys by S;
  - `skind`: S not 0, bank 1's no-RAM code; else stage A's fault without the PIA's bit (C4);
  - its phrase: bank 1's, stage A's other part's, or none;
  - no PIA access but `P_PIAF`'s; no PORTA;
  - its pause runs `rid_go`; `handover` with S = 0.
- **`SPKNPBK`:** `SPKBK` with the same fences.
- **DEADBK+1's `spk_n`:** `P_PIAF` fails -> `ldx #NOPIABK / jmp XBANK`, Y as it came.
- Consumes: Task 6's `P_PIAF`, `sbns`; Task 4's `RAMOK`; Task 1's speaker bank.

- [ ] **Step 1: Write the failing checks.** `T_NP`: 3 s into the first bad-PIA screen, `--piaa1 0`, RAM good, measured.

```python
**{f'np-a1-{v}{x}': (..., m + ['--piaa1', v],
                     [(T_NP, 'BANK 1 $0000-$3FFF  OK'), (T_NP, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)'),
                      (T_NP, 'PIA BAD'), never(r'\$[0-9A-F]{4}-\$[0-9A-F]{4}  BAD', 120), rounds(2, 300)])
   for v in '01' for x, m in (('', []), ('-xl', XL3))},
**{f'np-out-{b}-{r}-s{n}': (..., bus + ['--nopia', '--seed', str(n)] + ram,
                             [never(r'(ZERO PAGE|STACK) +BAD', 120), (T_NP, want), rounds(2, 300)])
   for b, bus in (('800', BUS800), ('xe', XE3))
   for r, ram, want in (('good', [], 'BANK 1 $0000-$3FFF  OK'), ('none', ['--ram', '0'], 'BANK 1 $0000-$3FFF  NOT PROVED'))
   for n in range(1, 13)},
'np-out-xl': (..., XL3 + ['--nopia'], [(T_NP, 'BANK 1 $0000-$3FFF  OK')]),
'np-out-key': (..., BUS800 + ['--nopia', '--kb', f'3F:{T_NP}:0.3'], [handed(T_NP, T_NP + 1)]),
'np-out-zp-key': (..., BUS800 + ['--nopia', '--stuck', '0000-0100:4:1', '--kb', '3F:20:0.3,3F:60:0.3'], [('out', '!hand-over at', 90)]),
'np-die-ram': (..., ['--stuck', '2:5:0', '--piaa0', '1', '--piaaat', '6', '--kb', '3F:30:0.3'], [handed(30, 31)]),
'np-die-zp': (..., ['--stuck', '0000-0100:4:1', '--piaa0', '1', '--piaaat', '6', '--kb', '3F:30:0.3'], [('out', '!hand-over at', 60)]),
```

  Rewrite to C11 and R31: `c-pia-*-key*` (on), `keys-pia-bad*` (never `NO GO ON (PIA)`), `ho-pia-names*`, `go-pia-late-*` (on; the suite's summary `PIA BAD`), `go-nopia-noise-*`, `go-nopia-pass-*`, `go-overvolt-*` (every bank's D3 stuck: never on).
- [ ] **Step 2: Run them on Task 7's build:** `python tools/deadtest.py --seeds 3 --jobs 12 np-a1-{0,1} np-a1-{0,1}-xl np-out-{800,xe}-{good,none}-s{1,2,3} np-out-xl np-out-key np-out-zp-key np-die-ram np-die-zp`, then the rewritten checks. Expected: FAIL all but `np-out-zp-key`, `np-die-zp` (covers).
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the suite with `--words`. Expected: all PASS; record the four banks' room.
  - Mutant: the console bank's `P_PIAF` skipped (`np-a1-*` FAIL).
- [ ] **Step 5: Docs, deploy, commit.** guide "The dead test" (`:262-275`), "The keys on a fault" (a fresh key goes on with bank 1 proved; R42's interim and R50's naming go). dev: `NOPIABK`, `SPKNPBK`, the routing; fs 4a, 4d, 8e, T8; signals FX2, FX8, FX12: As built; `CHANGELOG.md`. Commit: `0.16: a bad PIA's round reads no PIA; a proved bank 1 goes on`.

**Model:** Opus (Fable from Dec 6, 5 pm).

### Task 9: The ROM lines in the bad-PIA round; the turns' screen; a press in a turn; the PIA last; no state in the PIA (p1 Task 2b, part 3)

`NOPIABK`'s pause runs the ROM phase, but the turns:
- read the sticks through the bad PIA every frame (`romid/turn.asm:121-144`: a random "down" is `RIDEND`: review I15);
- show rows that read it;
- start phrases from a node page kept in it (`rd_n`, `RIDPGSET`; `rd_b`, `turn.asm:172`, and the speech bank's `rv_e`, `rspeak.asm:89`, write PACTL and PBCTL: re-review R5);
- can't go on (no `handover`; node 1 restarts the turns: review I5).

**Files:**
- `src/deadtest/frame.asm`: in `RIDTURN` builds rows 2-7, 10-14 and 20 blank (C9); row 22 by S.
- `romid/turn.asm`:
  - `rdisp`: `P_PIAF` each frame before the sticks;
  - `rd_n`: a phrase only after `P_PIAF` passes, then the page as today;
  - `rd_b` and `RIDPG0` reached only after `P_PIAF` passed;
  - a fresh press with S = 0 -> the console bank's routing with a "go on" Y;
  - Y bit 6 the turn's fresh bit, `ROW9` masking it.
- `romid/rspeak.asm`: node 1 with S = 0 goes on; `rv_e`'s `RIDPG0` only on the PIA-good way.
- `romid/chips.asm`: the PIA turn, on a fault, plays its code (counted, on voice 1 and the speaker), then, where `P_PIAF` fails, sends node `NP_PIA` to `NOPIABK`.
- `show.asm` (the "go on" entry: `handover` with `RAMOK`); `tools/build.py` (`NP_PIA` in `NOPIABK`'s table: "P I A bad", ending in the round's end); `tools/deadtest.py` (`pia_writes`, `last_turn`).

**Interfaces:**
- The turns' screen (C9).
- A fresh, probed press in a turn with S = 0 goes on.
- The PIA last (C4): the PIA turn is the round's last turn. On a fault it plays the PIA's code (`signals.txt` row 29, counted lengths) and, in a bad-PIA round, its phrase through `NOPIABK`. In a PIA-good no-RAM round its phrase is as today (page 0). It paints the PIA crumb; `crumb-order*` updated.
- F5: in a bad-PIA round the only PIA accesses are `P_PIAF`'s.
- Consumes: Task 8's banks and routing; Task 6's `P_PIAF`.

- [ ] **Step 1: Write the failing checks.** `T_TURN`: 1 s into OD8's line in the bad-PIA round with `--piaa0 0`, measured.

```python
**{f'np-rom-{f}{x}': (..., m + [flag, '0'],
                      [ever(os1, 120), said(chipline('PIA', 'BAD: REGISTER SELECT'), ['pia', 'bad'], 150),
                       ('fn', 150, last_turn('PIA'))])
   for f, flag in (('a0', '--piaa0'), ('a1', '--piaa1'))
   for x, m, os1 in (('', [], re.escape(line('OS $F000', 'REV B NTSC', 'PASS'))),
                     ('-xl', XL3, re.escape(line('OS $C000', 'REV 3', 'PASS'))))},
**{f'np-rom-out-{b}-s{n}': (..., bus + ['--nopia', '--seed', str(n)], [ever(os1, 120), least_on(60, 200, 4.0)])
   for b, bus, os1 in (('800', BUS800, re.escape(line('OS $F000', 'REV B NTSC', 'PASS'))),
                       ('xe', XE3, re.escape(line('OS $C000', 'REV 3', 'PASS'))))
   for n in range(1, 13)},
# re-review R5: no state in the bad PIA over a whole round with its turns
**{f'np-nostate{x}': (..., m + ['--piaa1', '0'], [pia_writes(5, 150, 'P_PIAF')]) for x, m in (('', []), ('-xl', XL3))},
'np-nostate-key': (..., ['--piaa1', '0', '--kb', f'3F:{T_TURN}:0.3'], [pia_writes(5, 150, 'P_PIAF')]),
'np-turn-key': (..., ['--piaa0', '0', '--kb', f'3F:{T_TURN}:0.3'], [handed(T_TURN, T_TURN + 1)]),
'np-turn-key-noram': (..., ['--ram', '0', '--kb', '3F:60:0.3'], [('out', '!hand-over at', 90)]),       # cover
**{f'np-a1-noram{x}': (..., m + ['--ram', '0', '--piaa1', '0'], [rounds(2, 300), ever(re.escape(chipline('PIA', 'BAD: REGISTER SELECT')), 300)])
   for x, m in (('', BUS800), ('-xl', XL3 + ['--floatnoise']), ('-def', []))},
```

  `last_turn(T)`: T's turn bank is the last turn bank before each `DEADBK` entry. `rid-pia-a1-noram*` fold into `np-a1-noram*`.
- [ ] **Step 2: Run them on Task 8's build:** `python tools/deadtest.py --seeds 3 --jobs 12 np-rom-{a0,a1} np-rom-{a0,a1}-xl np-rom-out-{800,xe}-s{1,2,3} np-nostate np-nostate-xl np-nostate-key np-turn-key np-turn-key-noram np-a1-noram np-a1-noram-xl np-a1-noram-def`. Expected: FAIL all but `np-turn-key-noram`.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the suite with `--words` and both `--check`s. Expected: all PASS.
  - Mutants: `rdisp`'s `P_PIAF` dropped (`np-rom-out-*` FAIL); `rd_b` reached with the PIA bad (`np-nostate` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide "With no RAM at all", "The PIA's register selects": with the PIA bad the OS and chips are named every round, the PIA last, spoken; a key in a line goes on with bank 1 proved. dev; `CHANGELOG.md`. Commit: `0.16: the bad-PIA round names the OS and the chips, the PIA last; a press in a line goes on`.

**Model:** Opus.

### Task 10: The ROM phase's lines with POKEY's timer or the frame clock out: the plain show (p1 Task 3)

Today a turn is timed on timers 3+4 and waits on IRQST bit 2 (`romid/turn.asm:98-117`, `:145-148`); with POKEY out on an $FF bus it never ends. POKEY's own turn times timer 1 across `WAITFR 2` (`romid/chips.asm:138-170`), so with ANTIC out POKEY is called bad.

**Files:**
- `src/deadtest/probe.asm`: `P_FRAME`, `P_LINE`, `P_TIMER2`.
- Create `src/deadtest/lineshow.asm`: `KSETUP`, `KTIMER`, `KBEAT`, `PSHOW`, `PS_KEYS`.
- `romid/turn.asm` (`rid_sh`, `rdisp`, `rd_n`); `show.asm` (`KSETUP`, byte-identical); `romid/chips.asm` (`T_POK`).
- `tools/build.py`: `rpl`/`rph` in `build/rtext.asm`; the build stops if `dtop` differs between display banks.
- `tools/sim.py` (`--noantic`, `--pokeyt4from`); `tools/deadtest.py` (`least_on`, `plainshow`, `kernelshow`).

**Interfaces** (p1 Task 3's, with C6's timers):
- `P_FRAME fail` (A, X): 8 equal back-to-back VCOUNT pairs (32 at most); then, two WSYNCs a try and 512 tries at most, VCOUNT steps by 0 or +1, reaches 100 or more, then reads under 8.
- `P_LINE fail` (A, X): timers 1+2 joined at 15 kHz (AUDCTL $11), a count of 40, STIMER, IRQEN bit 1. After 32 WSYNCs IRQST bit 1 still reads 1; after 16 more it reads 0. IRQEN and AUDCTL back to 0.
- `P_TIMER2 fail` (A, X): `P_TIMER`'s four rules on timer 2 alone (AUDCTL $00, AUDF2 63, IRQEN bit 1, IRQST bit 1).
- The clock probe: `P_FRAME`, then `P_TIMER`.
  - Both pass: the kernel show. `KTIMER`: timers 1+2 joined at 15 kHz count the line; timer 4 alone is the 10.2 ms heartbeat; STIMER before IRQEN $06. `KBEAT plain, 4, 2` after each frame.
  - Either fails: `PSHOW`: the title and line Y from `rpl,y`/`rph,y`, drawn by ANTIC alone; time in an 8-bit LFSR in A and X, no ADC or SBC; `PS_N1`/`PS_N2` outer-turn copies, measured; `PS_KEYS` after each.
- The voice probe at `rd_n`: `P_POKEY0`, `P_LINE`, no key held.
- `T_POK`: `P_POKEY0`, `P_TIMER` (a fail is `RT_POK_BAD`); then RANDOM; then timer 1 against a CPU-counted wait (p1 P9).

- [ ] **Step 1: Add `--noantic`, `--pokeyt4from`** (self-checks) and the helpers.
- [ ] **Step 2: Write the failing checks:**

```python
**{f'pl-pokeyat{x}': (..., m + ['--ram', '0', '--nopokeyat', '20'],
                      [rounds(1, 120), plainshow(25, 100), least_on(25, 100, 4.0), ever(re.escape(chipline('PIA', 'OK')), 120)])
   for x, m in (('', BUS800), ('-xl', XL3), ('-xe', XE3))},
**{f'pl-good{x}': (..., m + ['--ram', '0'] + t, [kernelshow(10, 150), ever(re.escape(chipline('PIA', 'OK')), 150)])   # covers
   for x, m, t in (('', [], []), ('-xl', XL3, []), ('-turbo2', [], ['--turbo', '2']), ('-turbo4', [], ['--turbo', '4']))},
'pl-vc0': (..., ['--ram', '0', '--vcountstuck', '0'], [plainshow(10, 220), rounds(2, 220), said(chipline('PIA', 'OK'), ['pia', 'pass'], 220)]),
'pl-noantic': (..., ['--ram', '0', '--noantic'], [rounds(2, 220), ('out', 'serial: ' + chipline('POKEY', 'OK'), 220)]),
'pl-noantic-noise': (..., BUS800 + ['--ram', '0', '--noantic'], [rounds(2, 220), least_on(10, 220, 4.0)]),
**{f'pl-t4from{x}': (..., m + ['--ram', '0', '--pokeyt4from', '20'], [plainshow(25, 100), said(chipline('PIA', 'OK'), ['pia', 'pass'], 100)])
   for x, m in (('', []), ('-xl', XL3))},
**{f'pl-pok-noise-s{n}': (..., BUS800 + ['--ram', '0', '--nopokeyat', '20', '--seed', str(n)],
                          [ever(re.escape(chipline('POKEY', 'BAD')), 120), never(re.escape(chipline('POKEY', 'OK')), 120)])
   for n in range(1, 13)},
```

  Rewrite `wait-vc*` and `rid-antic` for the plain show.
- [ ] **Step 3: Run them on Task 9's build:** `python tools/deadtest.py --seeds 3 pl-pokeyat pl-pokeyat-xl pl-pokeyat-xe pl-good pl-good-xl pl-good-turbo2 pl-good-turbo4 pl-vc0 pl-noantic pl-noantic-noise pl-t4from pl-t4from-xl pl-pok-noise-s{1,2,3}`. Expected: FAIL all but `pl-good*`.
- [ ] **Step 4: Implement** (STIMER before IRQEN in `rid_sh`: M0-33).
- [ ] **Step 5: Run the checks again**, then the suite with `--words` and both `--check`s. Expected: all PASS.
  - Mutants: `KBEAT` always passing (`pl-pokeyat-xl` FAILs); `KBEAT`'s time read once before the heartbeat (`pl-pokeyat` FAILs on a seed); `P_LINE` on timers 3+4 (`pl-t4from` FAILs).
- [ ] **Step 6: Docs, deploy, commit.** guide "With no RAM at all": plain lines with POKEY's timer or the frame clock out; with ANTIC out POKEY is no longer called bad. dev; more "The probes"; `CHANGELOG.md`. Commit: `0.16: the ROM lines go on with POKEY's timer or the frame clock out (the plain show)`.

**Model:** Opus.

### Task 11: POKEY out and its timer dead: the results page, the ROM lines after the code, the keyboard, the words where POKEY's voice works (p1 Task 4)

With POKEY out the speaker's round shows one line, stage A's results sit unseen, and with no RAM the ROM lines never come. With only timer 4 dead the keyboard and the words are refused (audit #3, #4). An XL/XE's $FF bus passes `P_POKEY0` (review C1).

**Done before this task** (keep it; don't redo or undo it):
- **POKEY out:** the cut-down Task 11, the POKEY-out plan's P2 (v0.16.2): the out rule (`P_POKEYOUT`), no input, no hand-over, the ROM lines after the code with the RAM good too, row 22's notice.
- **Timer 4 dead with no RAM** (the specific-diagnoses plan's Task D2, 2026-12-12): `spkbank.asm`'s `spk_end` goes to the ROM phase's turns after the code (`sq_eo`: `P_PIAF`, then `RIDGO`) when no bank passed, as with POKEY out. The turns run on the plain show (the clock probe's `P_TIMER` fails) and are spoken (`P_LINE` is on timers 1+2), then the next round.
  - So `pk-t4-noram` (Step 1) passes on the build before this task: a cover, not RED.
  - D2's checks hold the route: `spk-t4dead-noram` (the code, then the turns on the plain show, POKEY's line, the next round), `pd-t4-noram`, `pd-t4-xl-noram`, `pd-three-noram`.
  - This task's "pauses 2 and 3, with no RAM anywhere, run `rid_go`" moves the route from the code's end to its second pause. If it does, re-time those checks and keep them passing. The route's mutant is then the jump at its new place; on D2's build it is `spk_end`'s no-RAM jump, whose loss fails the four checks above.
- **POKEY's phrase names its parts** (D2): `pk-t4`'s `spoken(['pokey', 'bad'], 40)` (Step 1) is `pokwords(8)` since D2: "pokey timer four bad" (the show bank's `st_pok`).

**Files:**
- `src/deadtest/probe.asm`: `P_POKEYQ`.
- `conbank.asm`, `console.asm`: `WRAM1`, the page's list, its marker; the keys lines outside `conram.asm`'s page.
- `spkbank.asm`: `sq_go`'s page; the pauses; `spk_k`'s keyboard by C5.
- `show.asm`:
  - `spdone`'s `P_TIMER`;
  - the RAM screen's heartbeat in `TIMERX`, `ph_t`, `sd_w`, `snd`, `rsnd`; a miss -> `SHOW0`;
  - the phase entry `SPK_PICK` (as built: A $5C at the phase 0 entry, Y 0: the node space is full; and `SPK_OV`, fix round 1).
- `ramcode.asm`: `WORKSPAN` reserves B+$280-$3BF (it ends where `R_FRAG`, B+$3C0, begins).
- `tools/build.py`: `SPK_PICK` is a node no phrase uses. (As built: not a node, the node space being full since D2 and Task 9; A $5C with Y 0 at the show bank's phase 0, whose two ways in both set A: no `build.py` change.)

**Interfaces:**
- `P_POKEYQ fail` (A, X): IRQST OR #$0F reads $FF on 8 reads running.
- The keyboard is trusted after `P_POKEYQ` and `P_TIMER2` (C5); the keys line follows the same rule.
- **The results page (C16):** the console bank builds it on its Y = 0 way when `P_POKEY0` or `P_TIMER` fails and a page passed. In the good page B:
  - B+$280 the title; B+$2A8 the RAM line (`WRAM1`); B+$2D0 the verdict; B+$2F8 the speaker line; B+$320 the keys line;
  - the display list at B+$380 (inside the page's 1K, as ANTIC's list counter needs);
  - B+$3BF = $A5, the marker.

  Moved up from B+$100-$23F (2026-12-12): the specific-diagnoses plan's Task D2 put stage A's row 15, the detail row (POKEY's parts by name), at B+$0F0-$117, which overlapped B+$100-$117. B+$118-$27F stays free for more detail rows (D3, D4). The page's list can take stage A's rows 9-15 (B+$000-$117) where it shows stage A's results.
  `SPKBK`'s `sq_go` shows the page where the marker is there, else `sp_dl` (review I4).
- The speaker's pauses: pause 1 speaks the fault's words when `P_POKEY0` and `P_LINE` pass (the show bank's `spkf` through `SPK_PICK`). Pauses 2 and 3, with no RAM anywhere, run `rid_go`.
- `spdone` after a phrase: `P_TIMER`. Fails: no RAM anywhere -> `rid_go`, else -> `round`. Passes: as today.
- The RAM screen's heartbeat (p1 P4): timer 2 alone, silent, under a frame; `KBEAT` in `snd` and `rsnd`; a miss -> `ldx #CONBK / ldy #0 / jmp XBANK`.
- Consumes: Task 10's `P_LINE`, `P_TIMER2`, `KBEAT`, the plain show; Task 1's `SPKBK`; Task 2's `round`.

- [ ] **Step 1: Write the failing checks.** `T_PG`: 1 s into the speaker's first round with `--nopokey`, measured.

```python
**{f'pk-out{x}': (..., m + ['--nopokey'],
                  [(T_PG, 'DEAD TEST -- FAULT'), (T_PG, SPKLINE), (T_PG, 'RAM PASS'),
                   (T_PG, 'ANTIC OK  GTIA OK  POKEY BAD PIA OK'), ever(osre, 10),
                   (T_PG, 'START=GO ON  SELECT=TONES  OPTION=FLASH'), ('out', '!hand-over at', 45)])
   for x, m, osre in (('', [], r'OS \$F000 .*[0-9A-F]{8}'), ('-xl', XL3, r'OS XL/XE .*[0-9A-F]{8}'))},
**{f'pk-out-start{x}': (..., m + ['--nopokey', '--con', 'START:30:1.6'], [handed(30, 31.6)]) for x, m in (('', []), ('-xl', XL3))},   # covers
'pk-out-b2d4': (..., ['--nopokey', '--stuck', '2:5:0'], [(T_PG, 'RAM: BANK 2 BAD, BIT 4')]),
**{f'pk-noram{x}': (..., m + ['--ram', '0', '--nopokey'], [(10, SPKLINE), ever(re.escape(chipline('PIA', 'OK')), 200), plainshow(15, 260), rounds(2, 260)])
   for x, m in (('', BUS800), ('-xl', XL3), ('-xe', XE3))},
**{f'pk-t4{x}': (..., m + ['--pokeyt4dead'], [spoken(['pokey', 'bad'], 40), (T_PG, 'ANY KEY=GO ON SELECT=TONES OPTION=FLASH')])
   for x, m in (('', []), ('-xl', XL3))},
**{f'pk-t4-key{x}': (..., m + ['--pokeyt4dead', '--kb', '3F:25:1.6'], [handed(25, 26.6)]) for x, m in (('', []), ('-xl', XL3))},
'pk-t4-noram': (..., ['--ram', '0', '--pokeyt4dead'], [said(chipline('PIA', 'OK'), ['pia', 'pass'], 260), rounds(2, 260)]),
**{f'pk-late-{c}-xl': (..., XL3 + a + ['--nopokeyat', '6'], [(9, SPKLINE), ever('RAM PASS', 12)])
   for c, a in (('pass', []), ('b2d4', ['--stuck', '2:5:0']))},
'two-pia-pokey': (..., BUS800 + ['--nopia', '--nopokey'], [(T_PG + 3, 'RAM: BANK 1 PASS, 2-3 NOT CHECKED (PIA)'), ('out', '!hand-over at', 60)]),
```

  Re-measure the `spk-*` windows (the page draws about 12 rows: more DMA, longer tones).
- [ ] **Step 2: Run them on Task 10's build:** `python tools/deadtest.py pk-out pk-out-xl pk-out-start pk-out-start-xl pk-out-b2d4 pk-noram pk-noram-xl pk-noram-xe pk-t4 pk-t4-xl pk-t4-key pk-t4-key-xl pk-t4-noram pk-late-pass-xl pk-late-b2d4-xl two-pia-pokey`. Expected: FAIL all but the covers.
- [ ] **Step 3: Implement.** Confirm IRQST's idle bits in the AHRM's POKEY chapter and the core's `pokey.vhdl`; cite the AHRM.
- [ ] **Step 4: Run the checks again**, then the suite with `--words`. Expected: all PASS; record the show, speaker and console banks' room.
  - Mutants: `sq_go` left on `sp_dl` (`pk-out` FAILs); `spdone`'s `P_TIMER` dropped (`pk-t4-noram` FAILs); the keys line by `P_POKEY0` (`pk-out-xl` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide "With POKEY out: beeps on the speaker": every result on screen while the code plays; with no RAM, every OS and chip line after it; with only timer 4 dead, the words and the keyboard too; no serial (its clock is timer 4); hold a key until it goes on. dev; more check 3; signals FX1: As built; `CHANGELOG.md`. Commit: `0.16: POKEY out shows every result while its code plays, then the ROM lines; timer 4 dead keeps the keyboard and the words`.

**Model:** Opus.

### Task 12: The words on the console speaker (d3 Task 19, moved in; F7)

Mike: "if pokey is bad can you still talk in the console instead". The word player plays on POKEY's voice 1 only (`speak.asm:49-78`) and stops on any key, START or fire (`:64-71`).

**Files:**
- `src/deadtest/speak.asm` (`WPAGE`): after each sample's AUDC1 write, `and #8` / `sta CONSOL` (the speaker); the stop test is C7's (F2).
- `tools/mkwords.py`: samples near the middle pinned to 7; regenerate `src/deadtest/words/*.bin`.
- `tools/build.py`: `--nospkwords` (`SPKWORDS = 0`, POKEY only); `W_PAGE` follows `SPKWORDS`; each word bank's room printed.
- `src/deadtest/probe.asm` (`P_WSYNC`); `spkbank.asm` and `romid/turn.asm` (with POKEY out the voice probe is `P_WSYNC`).

**Interfaces:**
- Each sample goes to both outputs (F7).
- With POKEY out the phrases play on the speaker: at the code's end (SPKBK2), and the turns' lines with no RAM (ruling T12-2: with the RAM good the turns' lines are not spoken; a follow-up task designs it).
- A word stops only on C7's read; START and fire are read between words.
- `P_WSYNC fail` (A, X): VCOUNT steps once per two WSYNCs on 16 tries, counted.

- [ ] **Step 1: Write the failing checks:**

```python
**{f'wd-spk{x}': (..., m + ['--ram', '0'], [('fn', 60, spk_in_words(200))]) for x, m in (('', []), ('-xl', XL3))},
'wd-spk-quiet': (..., ['--ram', '0'], [('fn', 60, spk_ramps_quiet(0.02))]),
**{f'wd-nopokey{x}': (..., m + ['--ram', '0', '--nopokey'], [('fn', 260, spk_in_words(200, turn='PIA'))]) for x, m in (('', BUS800), ('-xl', XL3))},
'wd-nopokey-ram': (..., ['--nopokey'], [('fn', 60, spk_in_words(200, phrase='pokey bad'))]),
'wd-start-noskip': (..., ['--ram', '0', '--con', f'START:{T_WORD}:0.3'], [('fn', T_WORD + 2, word_whole(T_WORD))]),
'wd-key-stops': (..., ['--ram', '0', '--kb', f'3F:{T_WORD}:0.3'], [('fn', T_WORD + 2, word_cut(T_WORD))]),
'wd-nogtia-words': (..., BUS800 + ['--ram', '0', '--nogtia'], [said(chipline('GTIA', 'BAD'), ['gtia', 'bad'], 260)]),
```

  The new helpers:
  - `spk_in_words(n, ...)`: CONSOL bit 3 toggles n or more times inside each spoken word's span;
  - `spk_ramps_quiet(s)`: no toggle in a word's first and last s;
  - `word_whole`, `word_cut`: the word bank's span is its full length / ends within 50 ms.

  `T_WORD`: inside OD8's first word, measured. Keep `spk-goodpokey*` green; `--words` checks the rate and the pinned samples.
- [ ] **Step 2: Run them on Task 11's build.** Expected: FAIL all.
- [ ] **Step 3: Implement.** If the word banks grow, `CHIPBK` and `KBBK` move (C15).
- [ ] **Step 4: Run the checks again**, then the suite with `--words`. `build.py --nospkwords --nodeploy` builds and `spk-*` pass on it. Expected: all PASS.
  - Mutant: the CONSOL write dropped in one bank (`wd-spk` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide: the words on the speaker too, and with POKEY bad on the speaker alone; a key without SHIFT stops a word. dev; signals "Both outputs at once": As built; the roadmap: D20 pulled forward; `CHANGELOG.md`. Commit: `0.16: the dead test's words on the console speaker too: POKEY bad still talks`.

**Model:** Opus.

### Task 13: The dead test's inputs: each read only after its chip answers; the last resort (p1 6a-6c; d3 Task 7 superseded)

Today these read SKSTAT, CONSOL, TRIG0 and PORTA with no probe and one "seen up" bit: `ANYKEY` (`framemac.asm:183-194`), `tick` (`show.asm:230-283`), the speaker's `spk_k` and the turns' `rdisp`. The results:
- GTIA out goes on by itself on a random bus (audit #5);
- POKEY and GTIA out together on the XL/XE wait for ever (review C1);
- a PIA failing late darkens DEADBK+1 (review I2).

**Files:**
- `src/deadtest/probe.asm`: `P_GTIA`.
- `framemac.asm`: `PRESS` and `SEENUP` replace `ANYKEY`; `LIVE`'s sticks after `P_PIAF`.
- `show.asm` (`tick`: per frame `P_POKEYQ`, `P_GTIA`, `P_PIAF` before the sticks; Y bit 6 the restart/screen-off fresh bit); `spkbank.asm` (`spk_k`: the same, with `P_TIMER2` for the keyboard each time); `frame.asm` (row 22 by the groups); `romid/turn.asm` (`rdisp`, `PS_KEYS`); `text.txt` (C18's rows); `tools/sim.py` (CONSOL as a port).

**Interfaces:**
- `P_GTIA fail` (A): CONSOL 7, then CONSOL AND 7 reads 0 on 8 reads running; then CONSOL 0 (bit 3 at this program's rest: the dead test's 0, the suite's 8), and CONSOL AND 7 nonzero within 8 reads.
- The groups, each read only after its probe passes at that frame or that beep:
  - keyboard (C5);
  - console: START, TRIG0, TRIG1 (`P_GTIA`);
  - sticks: down = SELECT, up = OPTION, left/right = the last resort (`P_PIAF`; never in `NOPIABK`/`SPKNPBK`).
  The last resort applies only when the keyboard and console are both untrusted.
- `SEENUP`: Y bit 7 set (with `RAMOK`) when every trusted group reads up. `PRESS`: a trusted group down with Y bit 7 set -> `handover`. SELECT and OPTION act on a fresh press only (Y bit 6).
- Row 22 by the groups (C18). The crumbs: each probe its part's.
- Consumes: Task 12's C7 stop; Task 11's `P_POKEYQ`; Task 10's `P_TIMER2`; Task 8's banks; Task 1's free Y bit 6.

- [ ] **Step 1: Write the failing checks.** `T_LONG`: inside the first round's long beeps with GTIA out and RAM good, where doom isn't due, measured. `T_R2`: round 2's start with `--stuck 2:5:0`, measured.

```python
**{f'in-nogtia-{b}-s{n}': (..., bus + ['--nogtia', '--seed', str(n)], [('out', '!hand-over at', 45)])
   for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
**{f'in-nogtia-key{x}': (..., m + ['--nogtia', '--kb', '3F:20:0.5'], [handed(20, 20.6)]) for x, m in (('', []), ('-800', BUS800), ('-xl', XL3))},
'in-nogtia-keys-row-xl': (..., XL3 + ['--nogtia'], [(10, 'KEY=GO ON  SELECT=TONES  OPTION=FLASH')]),
**{f'in-nogtia-noram{x}': (..., m + ['--ram', '0', '--nogtia'], [rounds(2, 260)]) for x, m in (('', BUS800), ('-xe', XE3))},
'in-nogtia-down': (..., ['--nogtia', '--joy', f'DOWN:{T_LONG}:0.3'], [('ev', T_LONG, T_LONG + 1, 0xD200, 121, 'min', 1)]),
**{f'in-last{x}': (..., m + ['--nopokey', '--nogtia', '--joy', 'LEFT:30:1.6'], [handed(30, 31.6)]) for x, m in (('', []), ('-xl', XL3))},
'in-last-pokeyok': (..., ['--nogtia', '--joy', 'LEFT:30:1.6'], [('out', '!hand-over at', 60)]),
# re-review R3: A1 failing late in a fault round: pinned after the fault
**{f'in-a1-late{x}': (..., m + ['--stuck', '2:5:0', '--piaa1', '1', '--piaaat', '6'],
                      [(12, 'BANK 2 $4000-$7FFF  BAD'), (20, 'BANK 2 $4000-$7FFF  BAD'),
                       ('ev', 8, 20, 0xD200, 121, 'max', 2), (T_R2 + 3, 'BANK 2 $4000-$7FFF  NOT CHECKED (PIA)')])
   for x, m in (('', []), ('-xl', XL3))},
**{f'nopress-{c}-{b}-s{n}': (..., bus + [flag, '--seed', str(n)], [('out', '!hand-over at', 45)])
   for c, flag in (('nopokey', '--nopokey'), ('nogtia', '--nogtia'), ('nopia', '--nopia'))
   for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
**{f'noreset-{c}-{b}-s{n}': (..., bus + ['--ram', '0', flag, '--seed', str(n)], [rounds(2, 260), least_on(10, 260, 4.0)])
   for c, flag in (('nopokey', '--nopokey'), ('nogtia', '--nogtia'), ('nopia', '--nopia'))
   for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
**{f'in-good{x}': (..., m + ['--stuck', '2:5:0', '--con', 'START:20:0.5'] + t, [handed(20, 20.6)])   # covers
   for x, m, t in (('', [], []), ('-xl', XL3, []), ('-turbo2', [], ['--turbo', '2']), ('-turbo4', [], ['--turbo', '4']))},
```

- [ ] **Step 2: Run them on Task 12's build:** `python tools/deadtest.py --seeds 3 --jobs 12 in-nogtia-{800,xe}-s{1,2,3} in-nogtia-key in-nogtia-key-800 in-nogtia-key-xl in-nogtia-keys-row-xl in-nogtia-noram in-nogtia-noram-xe in-nogtia-down in-last in-last-xl in-last-pokeyok in-a1-late in-a1-late-xl nopress-{nopokey,nogtia,nopia}-{800,xe}-s{1,2,3} noreset-{nopokey,nogtia,nopia}-{800,xe}-s{1,2,3} in-good in-good-xl in-good-turbo2 in-good-turbo4`. Expected: FAIL the GTIA, last-resort and `in-a1-late*` checks. PASS `in-good*`, `in-last-pokeyok`, and the sweeps Tasks 8-11 made safe (name them).
- [ ] **Step 3: Implement.** `--static`: no read of SKSTAT, CONSOL bits 0-2, TRIG0-1 or PORTA in a dead-test bank except after its probe on that path.
- [ ] **Step 4: Run the checks again**, then the suite with `--words`. Expected: all PASS; the standalone's md5 unchanged.
  - Mutants: `P_GTIA`'s first rule dropped (`in-nogtia-*-s*` FAIL on a seed); the last resort taken with POKEY good (`in-last-pokeyok` FAILs); `tick`'s `P_PIAF` dropped (`in-a1-late` FAILs at 12 s).
- [ ] **Step 5: Docs, deploy, commit.** guide "Keys", "The keys on a fault", "With no RAM at all":
  - a key counts only when its chip answers;
  - GTIA bad: a keyboard key goes on, and the stick gives SELECT and OPTION;
  - POKEY bad: START or fire;
  - both bad: stick left or right ("plug a joystick in": with GTIA out there is no picture to say so).

  dev; more "The keys"; fs 6f, 8f; signals FX10 (superseded here): As built; `CHANGELOG.md`. Commit: `0.16: the dead test reads a key only after its chip answers`.

**Model:** Opus.

### Task 14: Stuck inputs in the dead test: shown, dropped, never a block (F4)

Today a key, START or fire held from power-on blocks every press, and a held SELECT restarts the code for ever (more call 8, review I13).

**Files:**
- `src/deadtest/main.asm` (`round`: the round-start probes, then the stuck sample and the friendly warning, before the RAM test).
- `stagea.asm`, `chips.asm`: `R_STUCK` and row 13's `HELD: ...`.
- `show.asm`, `spkbank.asm`, `romid/turn.asm`: `R_STUCK`'s groups dropped.
- `src/common/signals.txt`: row 9's warning gains its dead-test shape (the three pews and the orange flash, on POKEY or the speaker).
- `tools/deadtest.py`.

**Interfaces:**
- **The round-start sample (C8, re-review R8):** `round` runs the groups' probes (registers only) and samples only the groups that pass. Any of them down plays the friendly warning: orange $28 and three pews, about 1 s counted, never red or the buzz.
- **Stage A:** samples the trusted groups again; writes `R_STUCK` (a bit per group) and row 13's `HELD: ...` (C18).
- **The show, speaker and turn banks:** drop `R_STUCK`'s groups, read behind `RAMOK`.
- **No RAM:** nothing goes on, and SELECT and OPTION act only on a fresh press (Task 13's Y bit 6).
- The crumbs: the sample paints its parts' colours; `crumb-order*` updated.
- Consumes: Task 13's groups and probes.

- [ ] **Step 1: Write the failing checks:**

```python
**{f'in-stuck-start{x}': (..., m + ['--stuck', '2:5:0', '--con', 'START:0:999', '--kb', '3F:20:0.5'],
                          [('ev', 0, 3, 0xD01A, 0x28, 'min', 1), ever('HELD: START', 10), handed(20, 20.6)])
   for x, m in (('', []), ('-xl', XL3))},
**{f'in-stuck-key{x}': (..., m + ['--stuck', '2:5:0', '--kb', '3F:0:999', '--con', 'START:20:0.5'], [handed(20, 20.6)])
   for x, m in (('', []), ('-xl', XL3))},
'in-stuck-select-noram': (..., ['--ram', '0', '--con', 'SELECT:0:999'], [rounds(2, 260), ever(re.escape(chipline('PIA', 'OK')), 200)]),
# re-review R8: a dead chip's bus is never a stuck finding
**{f'in-stuck-noise-{c}-{b}-s{n}': (..., bus + [flag, '--seed', str(n)], [never('HELD:', 120), ('ev', 0, 120, 0xD01A, 0x28, 'max', 0)])
   for c, flag in (('nogtia', '--nogtia'), ('nopia', '--nopia'), ('nopokey', '--nopokey'))
   for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
```

- [ ] **Step 2: Run them on Task 13's build:** `python tools/deadtest.py --seeds 3 --jobs 12 in-stuck-start in-stuck-start-xl in-stuck-key in-stuck-key-xl in-stuck-select-noram in-stuck-noise-{nogtia,nopia,nopokey}-{800,xe}-s{1,2,3}`. Expected: FAIL the first five; the noise sweeps PASS today (covers: nothing samples yet), and their mutant proves them.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the suite. Expected: all PASS.
  - Mutants: `R_STUCK` ignored (`in-stuck-start` FAILs); the sample taken raw (`in-stuck-noise-nogtia-*` FAIL on a seed).
- [ ] **Step 5: Docs, deploy, commit.** guide "A stuck joystick" becomes "A key or button held down": shown (`HELD:`, the orange flash, the pews) and ignored; any other input goes on. dev; `CHANGELOG.md`. Commit: `0.16: a key or button held from power-on is shown and skipped, never a block`.

**Model:** Opus.

### Task 15: Going on by itself when no input is left (F1) and with GTIA out (F6)

**Files:**
- `show.asm`, `spkbank.asm`: at `sdone` and `spk_end`.
- `stagea.asm`: `R_PLAYS`, cleared each round.
- `frame.asm`: row 22's `NO KEYS: IT GOES ON BY ITSELF`.
- `tools/deadtest.py`.

**Interfaces:**
- **F1:** at the code's end, with S = 0: if no trusted, unstuck go-on group is left (Task 13's probes, Task 14's `R_STUCK`), `handover`.
- **F6:** with `P_GTIA` failing (GTIA out) and S = 0, the round plays its code three times, then `handover`. A key still goes on at once.
  - The count is `R_PLAYS`, a byte in stage A's page: stage A clears it each round; the show and speaker banks raise it behind `RAMOK` (a named write, as FX1's store).
  - F6 applies only with bank 1 proved, so the proved RAM may hold it (ruling on R6).
- Consumes: Tasks 13 and 14.
- **Carried in** (ruling T11-4): cure `pk-t4from-noram`, `-xl` (`KNOWN_GAPS`): with bank 1 not proved, `KBEAT`'s wait on timer 4 (`show.asm`'s `snd`, `rsnd`) needs a stateless bound (rulings T11-3, T11-4, F5; Task 11's fix round 1 bounds it in frames only with bank 1 proved, `wd_go`/`wd_in`).

- [ ] **Step 1: Write the failing checks:**

```python
**{f'two-none-alone{x}': (..., m + ['--nopokey', '--nogtia', '--nopia'], [('out', 'hand-over at', 120)]) for x, m in (('', []), ('-xl', XL3))},
'in-stuck-all': (..., ['--stuck', '2:5:0', '--con', 'START:0:999', '--kb', '3F:0:999', '--joy', 'FIRE:0:999,LEFT:0:999'], [('out', 'hand-over at', 120)]),
**{f'in-nogtia-alone{x}': (..., m + ['--nogtia'], [('fn', 150, plays_then_on(3))]) for x, m in (('', BUS800), ('-xl', XL3))},
'in-nogtia-alone-noram': (..., ['--ram', '0', '--nogtia'], [('out', '!hand-over at', 200)]),       # cover: never with no RAM
```

  `plays_then_on(n)`: the hand-over comes after the n-th play of the code's doom and before an (n+1)-th.
- [ ] **Step 2: Run them on Task 14's build:** `python tools/deadtest.py two-none-alone two-none-alone-xl in-stuck-all in-nogtia-alone in-nogtia-alone-xl in-nogtia-alone-noram`. Expected: FAIL all but the cover.
- [ ] **Step 3: Implement.** `--static`: `R_PLAYS`'s writes named, behind `RAMOK`.
- [ ] **Step 4: Run the checks again**, then the suite. Expected: all PASS.
  - Mutant: `R_PLAYS` not cleared by stage A (`in-nogtia-alone` FAILs on round 2).
- [ ] **Step 5: Docs, deploy, commit.** guide "The keys on a fault": with nothing that can be pressed, it goes on by itself after one code; with GTIA out (no picture) after three. dev; `CHANGELOG.md`. Commit: `0.16: with no key left, or GTIA out, the dead test goes on by itself`.

**As built (2026-12-15).**
- One place, not `sdone` and `spk_end`: every way to the next round passes the first dead bank's
  phase (the door), which with S 0 asks the speaker's second bank (`s2_dr`: a bank move). `R_PLAYS`
  is set 0 by `s2_hd` (stage A's sample in SPKBK2: no byte in stage A's banks) and raised at the door.
  F6's second and third plays skip the RAM test (the count is in RAM).
- `two-none-alone` (POKEY, GTIA and the PIA out) expects **no** hand-over: the POKEY-out design's
  line for this task (F14). Its F1 form is `two-t2-alone` (timer 2 dead, GTIA and the PIA out).
- The carried-in gap has no automatic cure: no stateless bound exists for `KBEAT`'s wait on timer 4
  with bank 1 not proved (dev, "Going on by itself: the next round's door").
- **Fix round 1 (ruling T15-1, 2026-12-15):** its way out is by hand. With bank 1 not proved (S not
  0) SELECT or stick down in the tune is the next round, not the code alone (`show.asm`'s `tk_s`:
  `tsx`, `bne rn_e`; the show bank and NOPIABK). `pk-t4from-noram`, `-xl` press SELECT at 8 s and
  pass: off `KNOWN_GAPS` (none left). With the RAM passed SELECT is as before (`in-select-ram`).
- **Fix round 2 (review 1, 2026-12-15):** the door's last resort is the speaker's round's own mark,
  `R_ROMBAD` bit 6 (SPKBK's `spk_loop`, `ora #$48`), not stage A's bit 3 (any POKEY part bad, whose
  round can be the show bank's, which reads no stick): with POKEY a part bad and START and a key
  held the run came round for ever (`in-stuck-pokeydead`, `-xl`, `in-nogtia-pokeydead-key`).
  Checks added for NOPIABK's `tk_s` with no RAM, the two bad-PIA marks (`np-glitch-door`, `-spk`)
  and the door's RAMOK with no RAM (`nodoor`).

**Model:** Opus (Fable from Dec 6, 5 pm).

### Task 16: ROM stability: 16 passes with RAM

Mike: "The 'unstable' roms are passing crc ... harden the redundant crc8 test in the first pass of the dead test and in the diag later. for roms only maybe more passes ... 10 seconds a chip or 30 seconds total is acceptable probably enough for 16 passes."

**The investigation's outcome (diffs section 1; this replaces revision 2's placeholder):**
- The core inverts the flaky bit on a fair coin per CPU read (seen on the GHDL bench: 32,943 of 65,826 reads); stage A's two reads agree only 1 time in 256.
- On an XL/XE a flaky $C000 part breaks the OS's own reset path (and a flaky $F000 at times), so the cartridge never starts: a black screen, nothing the diag can show.
- A "pass" with the fault in force is otherwise the 1-in-256 miss. Mike's passes more likely came from a pick not latched (no F10 after it) or a 400/800 setting, where $C000 has no ROM.
- **Real chips differ:** a marginal bit can hold one value for seconds, so reads spread in time catch what two quick reads miss. That is the reason for the 16 passes.
- The loop (Task 2) already reads every ROM again each round.

**The ruling (R7):** 16 passes in stage A (with RAM) and the suite's test 1 only; the no-RAM turns keep their byte-twice check (16 passes there would take about 528 banks).

**Files:**
- `src/deadtest/ramcode.asm` (`crc8pg`, FX7's second read: N passes);
- `src/system/t_rom.asm` (`C8RIDE`: N passes);
- `src/common/defs.asm` (`STABN = 16` and the delays);
- `tools/sim.py` (`--romflaky`'s P and @MS forms);
- `tools/build.py` (images with no room keep two reads: printed).

**Interfaces:**
- `STABN` = 16 CRC-8 passes of every OS part. Pass k comes after a counted delay of k × 2.3 ms (each pass at a different time), and each pass's CRC-8 is compared with the first's; any difference is `UNSTABLE`.
- Budget: 30 s at most for a round's OS reads (10 s a chip), measured and given in the guide.
- `T_GO` and every `GO8M` window re-measured (stage A takes longer).

- [ ] **Step 1: Write the failing checks:**

```python
**{f'st-slow-{c}': (..., m + ['--romflaky', f'{r}:1:@300'], [ever(want, 120)])
   for c, r, want, m in (('d', 'D800-E000', r'OS \$D800 +UNSTABLE', []), ('e', 'E000-F000', r'OS \$E000 +UNSTABLE', []),
                         ('f', 'F000-10000', r'OS \$F000 +UNSTABLE', []), ('d-xl', 'D800-E000', r'OS XL/XE +UNSTABLE', XL3))},
'st-budget': (..., [], [('fn', 60, os_reads_within(30.0))]),
'st-budget-xl': (..., XL3, [('fn', 60, os_reads_within(30.0))]),
```

  `os_reads_within(s)`: the OS crumb's spans in one round add to at most s. In `carttest.py`: `t1-slow-*` for test 1. A bit that holds each value 300 ms passes two reads 0.25 s apart most of the time, and fails 16 spread over seconds.
- [ ] **Step 2: Run them on Task 15's build.** Expected: FAIL `st-slow-*` on most seeds, `st-budget*` PASS (covers).
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the suite and `disktest.py` alone. Expected: all PASS.
  - Mutant: `STABN` = 2 (`st-slow-*` FAIL).
- [ ] **Step 5: Docs, deploy, commit.**
  - guide: "Every chip read twice" becomes "Every chip read 16 times (with RAM)", with the times; with no RAM each byte is read twice and every round reads it again.
  - guide: a flaky OS chip on an XL/XE can stop the machine before the cartridge starts (a black screen).
  - dev; `CHANGELOG.md`.
  - Commit: `0.16: with RAM every OS chip is read 16 times, each after a different wait`.

**As built (2026-12-15).**
- `STABN` and the wait (`STWAIT`, k x 256 x 15 cycles) are in `hw.asm`, not `defs.asm`: the dead
  test includes `hw.asm` but not `defs.asm` (whose `signals.asm` it includes itself).
- Stage A: `c8pass` (the wait, then the CRC-8 from 0) before `crc8pg`; a 400/800 chip's 15 passes
  by `stagea.asm`'s `PASSES`, an XL/XE's around its whole image (`mx_p`); the first pass that
  differs ends them (`ident` unchanged). Room: `s_nchk` and rows 12-14's texts moved after the font
  (`detail.asm`): stage A's banks 69/71/71 -> 108/110/110 (their 100 floor met).
- Test 1: `build.py`'s `PASSES` where it fits (the cartridge, the 16k system tape, the 32k+ tape);
  the 8K ROM tape, its disk and the boot disk's ROM piece keep two reads (`twice_report`). The
  passes end at the first that differs (a 400/800's other chips then have that many reads).
- `--romflaky`'s `@MS`: each MS-ms stretch's value on a coin (the plan's "passes two reads 0.25 s
  apart most of the time"). Measured: the rounds give two reads six tries in 120 s, so the plan's
  `st-slow-*` fail on BASE only for $D800 (the others covers); `st-each-xl` (every round, an XL/XE),
  `st-round1-e`, `-f` (the $E000 and $F000 chips in the first round, seed 3: the review's I2, fix
  round 1) and test 1's `t1-slow-d`, `-xl`, `rom-16k-slow`, `-xl`, `rom-32k-slow` are RED on BASE.
- With the plan's k x 2.3 ms waits a 400/800 chip's 16 reads span 0.8-1.3 s (an XL/XE's 4.7 s):
  one round finds a 300 ms bit 63-92% of the time there (two reads 29-54%), 100% on an XL/XE.
- Every RAM-good round's events after stage A 2.618 s (3.204 s) later, test 1 4.4 s (7.0 s) longer:
  `T_GO` stays inside both holds; the checks after them re-timed by `SA16`, `SA16XL`, `T1X`, `T1XXL`.

**Model:** Opus.

### Task 17: The suite's inputs: read only after their chip answers, stuck groups dropped, F1 per wait

The suite reads SKSTAT, KBCODE, CONSOL, TRIG and PORTA with no probe at these sites:
- `report.asm:956-1015` (`inputs`, `joyc`) and `:1022-1024` (`waitrel`);
- `system/common.asm:231-280` (`yesno`), `:727-760` (the menu), `:1287-1296`;
- `tape1/main.asm:362-380` (`skipchk`), `tape1/stage2.asm:361-371` (`skip2`);
- `t_rom.asm:929-935` (test 1's skip);
- `common/stuck.asm:22-23`; `cart/hello.asm:133-148`; `report.asm:176`;
- TRIG3 in `cartchk` (`tape1/main.asm:410`, `t_rom.asm:1023`, `:1100`);
- the PAL flag (`display.asm:32`).

The results:
- FX5-S (audit #9);
- GTIA out answers at random (audit #5);
- POKEY and GTIA out wait for ever;
- a START or key held from power-on hangs the first `waitrel` for good (re-review R1).

**Files:**
- `src/common/boot.asm` (after `piachk`, `:430-450`): the probes, `INOK`, the stuck sample and its warning, IRQEN $40 again after `P_TIMER2`.
- `src/common/vars.asm`: `INOK`, a BSS byte `mtagain` leaves alone.
- `src/common/chipchk.asm`: clears `INOK`'s bits for parts it finds bad.
- Every read site above.
- `display.asm` (with `INOK` bit 1 clear, PAL/NTSC from VCOUNT's top); `stuck.asm` (after the probes); `src/common/report.asm` (`NOIN`).
- `tools/deadtest.py`.

**Interfaces:**
- **`INOK`:**
  - bit 0, the keyboard: on the cartridge, `P_POKEY0` and `P_TIMER2` (C5; a dead timer 4 keeps it);
  - bit 1, the console keys and fire: `P_GTIA`;
  - bit 2, the sticks (and PORTB's sticks 3-4): `PIABAD` clear.

  `chipchk` clears bit 0 for POKEY, bit 1 for GTIA (only when its probe ran), bit 2 for the PIA.
- **F4 in the suite (ruling on R1):** at the boot, after the probes, each trusted group is sampled. A group that is down is stuck: its `INOK` bit clears, and the friendly warning plays with its `HELD:` line (`signals.txt` row 9). `waitrel`, `inputs` and `hold` then ignore it; no `waitrel` waits on a held or untrusted group.
- **The reads:** each site reads only what `INOK` trusts. With bits 0 and 1 clear and bit 2 set, stick left or right is "go on".
- **F1 per wait (ruling on R4):** each wait names the inputs that can end it, less what its test is testing. When none of those is trusted, the wait goes on by itself after its sound or question has played three times (`NOIN`, AUTON's count made general); a yes/no question is not answered (its test NOT TESTED); the menu runs the tests in order.
- Consumes: Task 13's `P_GTIA`, the CONSOL model; Task 10's `P_TIMER2`.

- [ ] **Step 1: Write the failing checks** (every `suitebss` check carries `SUITEPEEK`):

```python
**{f'si-nopokey-{b}-s{n}': (..., bus + SUITEPEEK + ['--nopokey', '--seed', str(n), '--con', 'START:30:1.6'],
                             [handed(30, 31.6), (T_SUM, 'RAM PASSED  POKEY BAD'), never('RAM NOT TESTED', 150),
                              never('TEST [2-7] ', 150), suitebss(150, {'INOK': 0x06})])
   for b, bus in (('800', BUS800), ('xe', XE3)) for n in range(1, 13)},
**{f'si-nogtia-{b}-s{n}': (..., bus + SUITEPEEK + GO8M + ['--nogtiaat', str(t), '--seed', str(n)],
                            [never('TEST 3 PASS', 200), never('TEST 7 PASS', 200), never(re.escape('DIAG CART  SKIPPED'), 200),
                             suitebss(200, {'INOK': 0x05})])
   for b, bus, t in (('800', BUS800, T_HO), ('xe', XE3, T_HO_XL)) for n in range(1, 13)},
**{f'si-t4-key{x}': (..., m + SUITEPEEK + ['--pokeyt4dead', '--con', 'START:25:1.6'], [suitebss(80, {'INOK': 0x07})]) for x, m in (('', []), ('-xl', XL3))},
# re-review R1: a START or key held from power-on: the dead test goes on by another input; the suite never hangs
**{f'si-stuck-{k}{x}': (..., m + ['--stuck', '2:5:0'] + held + go, [ever('HELD:', 60), ever('TEST 1 ', 200)])
   for k, held, go in (('start', ['--con', 'START:0:999'], ['--kb', '3F:20:0.5']),
                       ('key', ['--kb', '3F:0:999'], ['--con', 'START:20:0.5']))
   for x, m in (('', []), ('-xl', XL3))},
**{f'two-sticks{x}': (..., m + GO8M + ['--nopokeyat', str(t), '--nogtiaat', str(t), '--joy', 'LEFT:60:0.5,LEFT:90:0.5'], [ever('TEST 1 ', 150)])
   for x, m, t in (('', [], T_HO), ('-xl', XL3, T_HO_XL))},
**{f'two-alone{x}': (..., m + GO8M + ['--nopokeyat', str(t), '--nogtiaat', str(t), '--nopiaat', str(t)], [ever('TEST 1 ', 300)])
   for x, m, t in (('', [], T_HO), ('-xl', XL3, T_HO_XL))},
**{f'si-good{x}': (..., m + SUITEPEEK + GO8M, [suitebss(60, {'INOK': 0x07})]) for x, m in (('', []), ('-xl', XL3))},   # covers
```

  `--nopiaat SECS`: the PIA out from SECS (added here, as `--nogtiaat`).
- [ ] **Step 2: Run them on Task 16's build:** `python tools/deadtest.py --seeds 3 --jobs 12 si-nopokey-{800,xe}-s{1,2,3} si-nogtia-{800,xe}-s{1,2,3} si-t4-key si-t4-key-xl si-stuck-start si-stuck-start-xl si-stuck-key si-stuck-key-xl two-sticks two-sticks-xl two-alone two-alone-xl si-good si-good-xl`. Expected: FAIL all but `si-good*`.
- [ ] **Step 3: Implement** (the cartridge's images; Task 19 does the tapes and disks).
- [ ] **Step 4: Run the checks again**, then the suite. Expected: all PASS.
  - Mutants: `inputs` reading SKSTAT whatever `INOK` says (`si-nopokey-*` FAIL on a seed); the boot's stuck sample dropped (`si-stuck-*` FAIL).
- [ ] **Step 5: Docs, deploy, commit.**
  - guide "Keys", "RAM test (line 0)", "A key or button held down":
    - a key is read only when its chip answers;
    - with POKEY out the keyboard is ignored (S can't skip the RAM test);
    - with GTIA out the keyboard and the sticks drive it; with both out, a stick;
    - a key held at the start is shown and skipped;
    - with nothing to press, it goes on by itself.
  - dev: `INOK`, F1 per wait; Sources: the AHRM pages; `CHANGELOG.md`.
  - Commit: `0.16: the suite reads a key only after its chip answers, skips held keys, and never waits on a key that can't come`.

**As built (2026-12-15).**
- The probes, `INOK`, the sample and the warning are test 2's bank's `inboot` (`chipchk.asm`),
  called from `boot.asm` right after the PIA's probe by a stub in low RAM, as stage 2 calls
  `chipchk`: bank 0 had 171 bytes. Bit 0 by C5's rule (`P_POKEYQ` and `P_TIMER2`, the dead test's),
  not "`P_POKEY0` and `P_TIMER2`". `INOK` is BSS $D7 (`S2PAGES`' place: the 8k tapes' loader alone).
- The sample waits up to 2 s for a group to come up: the dead test hands over on the press, still
  down at the boot (0.86 s on), and the plan's own `si-nopokey`/`si-t4-key` hold START 1.6 s
  there. Held names: C18's START FIRE KEY STICK and SELECT, OPTION (a held SELECT or OPTION also
  kept every `hold` from arming); the RAM test's row 21 (bank 0's `held`, after its font).
- `chipchk` clears bit 1 by `P_GTIA` (the console port), not by its collision check: a GTIA whose
  collisions fail keeps a working START (`ho-gtiadead-final`, `ho-ramgtia`, `ho-ramchips-row12`).
- F1 per wait: `arm` sets `AUTON` 3 with no input left (`RPAUTO` now in the cartridge's system
  banks; `partial` counts too); `yesno` leaves an unanswered question by `tskip`; the menu runs
  the highlighted line. The "hello" needs none (test 6's voices ask first).
- The TRIG3 sites: `cartchk` is the tapes' and disks' only (Task 19); `basread` and `gameread` are
  on the cartridge too (bank 1), read raw (fix round 1, the review's M2: the cartridge is the one
  in the slot, and with GTIA out a random TRIG3 costs nothing, as the cartridge covers $A000
  either way: `BASIC NONE`, `TEST 1 PASS` on a 130XE, six seeds).
- Bank 2's room (142 bytes; the reads take 202): the long memory test's loader moved to bank 1.
- The checks as built: `si-nopokey-*` take POKEY out just after GO8M's hand-over (F14: POKEY out
  from power-on never reaches the suite), `never('##menu#')` added (the plan's mutant hid behind
  the menu's own gate); `si-t4-key*` START at 8 s (the plan's 25 s fell between rounds);
  `si-stuck-*` the go-on press at 10 s (the plan's 20 s fell in the second round's RAM test) and
  `HELD:` on row 21 after the hand-over (the dead test's row 13 says it too); one `T_HO`, 17.44 s,
  for both machines (GO8M hands over at 17.35 s on both).
- Fix round 1 (the review's C1, I1-I3): an unanswered question from the menu moves its line on (as
  `tend`), so with no input the tests run on in order; the sample's lines are also 80 counted
  cycles each (with ANTIC out WSYNC holds nothing: 1.4 s at 1x); checks `two-sticks*` (two waits
  only the stick ends), `two-alone*` (past test 3), `si-chk-*` (`chipchk`'s clears),
  `si-noantic-start*`; the results page with no input (`two-alone-final*`) is a known gap until
  this plan's Task 18 (test 5's "press a key" on a 400/800 and test 2's ending on an XL wait for
  their own keys: its R4 and C2 lines).

**Model:** Opus.

### Task 18: The suite's tests with a part out: an ending that works, NOT TESTED, a counted frame, timer 4, test 7

These tests can't end, or can't run, with a part out:
- test 2 ends only on fire or a console key (`t_kb.asm:146-153`): with GTIA out it never ends (review C2);
- test 4 ends only on START or a key (`t_joy.asm:36-42`), and test 5's trigger half the same (`t_pad.asm:108-111`): with POKEY and GTIA out neither ends (re-review R4);
- with no frame clock, tests 2-6 fail at once (`system/common.asm:191-213`);
- test 2 is `fail 2` with POKEY out;
- test 6 checks timer 1 only (`t_pok.asm:14-35`);
- test 7 PASSes with no picture (`t_gtia.asm:35-37`).

**Files:**
- `src/system/t_kb.asm` (`:73`, `:94-106`, `:133`, `:146-153`, `:269`), `t_con.asm` (`:22`, `:47-50`), `t_joy.asm` (`:36-63`), `t_pad.asm` (`:108-111`, `:129`, `:203-212`), `t_pok.asm`, `t_gtia.asm`;
- `src/cart/hello.asm`;
- `src/system/common.asm` (`tframe`, `tnoclk`, `tline`); `src/common/report.asm` (NOT TESTED and its notice);
- `tools/deadtest.py`.

**Interfaces:**
- **Each test's parts:**

  | Test | Needs | Note |
  |---|---|---|
  | 2 | the keyboard (`INOK` bit 0) | |
  | 3 | the console keys (bit 1) | |
  | 4 | the sticks (bit 2) | its fire part bit 1 |
  | 5 | POKEY's POT (bit 0) | its triggers bit 2; only the triggers say `NOT TESTED (PIA)` |
  | 6 | POKEY | POKEY's own test: it runs and fails, with `P_TIMER` for timer 4 |
  | 7 | the picture | `DISPOK` 0 gives `NOT TESTED (NO PICTURE)` |

- A test whose part failed says `TEST n NOT TESTED (PART)` (yellow, the notice), never an item.
- **Every wait ends by an input the fault leaves (F1 per wait):**
  - test 2: a console key or fire; else a stick direction; else `NOIN`;
  - test 4 and test 5's triggers: START or a key; else `NOIN` (the sticks are what they test);
  - every other "go on" by the same rule.
- `tframe` with `NOCLK`: a CPU-counted frame (review I11), never a fail.
- Consumes: Task 17's `INOK`, `NOIN`.
- **Carried in** (Task 17's fix round 1, its review's C1): cure `two-alone-final`, `-xl`
  (`KNOWN_GAPS`): with no input at all (POKEY, GTIA and the PIA out after the hand-over) the
  suite's own waits go on, but test 5's "press a key" on a 400/800 (its $D2 bus: a key down for
  ever) and test 2's ending on an XL (CONSOL $FF) wait for good, so the results page never comes.

- [ ] **Step 1: Write the failing checks.** The press lists `WALK_*` are measured; `--auto` presses START and Y, which POKEY or GTIA out loses.

```python
'st-t2-nopokey-xl': (..., XL3 + ['--nopokey'] + WALK_NOPOKEY_XL, [ever(re.escape('TEST 2 NOT TESTED (POKEY)'), 250), never('TEST 2 FAIL', 250)]),
'st-t5-nopokey-xl': (..., XL3 + ['--nopokey'] + WALK_NOPOKEY_XL, [ever(re.escape('TEST 5 NOT TESTED (POKEY)'), 300)]),
'st-t6-t4-xl': (..., XL3 + ['--pokeyt4dead'] + WALK_T4_XL, [ever('TEST 6 FAIL', 300), never('TEST 6 PASS', 300)]),
'st-t3-nogtia': (..., GO8M + ['--nogtiaat', str(T_HO)] + WALK_NOGTIA, [ever(re.escape('TEST 3 NOT TESTED (GTIA)'), 250)]),
**{f'st-t2-ends-nogtia{x}': (..., m + GO8M + ['--nogtiaat', str(t)] + w, [ever('TEST 7 ', 400)])
   for x, m, t, w in (('', [], T_HO, WALK_NOGTIA), ('-xl', XL3, T_HO_XL, WALK_NOGTIA_XL))},
# re-review R4: POKEY and GTIA out: tests 4 and 5 end, the run reaches the final result
**{f'st-t4-ends-two{x}': (..., m + GO8M + ['--nopokeyat', str(t), '--nogtiaat', str(t)], [ever(FINAL_RE, 600)])
   for x, m, t in (('', [], T_HO), ('-xl', XL3, T_HO_XL))},
'st-t4-piabad': (..., GO8M + ['--piaa0', '0', '--piaaat', str(T_HO)] + WALK_PIA, [ever(re.escape('TEST 4 NOT TESTED (PIA)'), 250)]),
**{f'st-vc0{x}': (..., m + SUITEPEEK + ['--vcountstuck', '0'] + VC0KEYS, [noclk_nofail(2, 6, 260)]) for x, m in (('', []), ('-xl', XL3))},
'st-t7-nopic': (..., ['--vcountstuck', '0'] + VC0KEYS, [ever(re.escape('TEST 7 NOT TESTED (NO PICTURE)'), 300), never('7 GTIA/ANTIC PASS', 300)]),
```

  `FINAL_RE`: the final result's line (as `vc-stuck0-final` reads it). Rewrite `vc-stuck0`, `vc-stuck200`, `vc-top110`, `vc-stuck0-final` and their twins.
- [ ] **Step 2: Run them on Task 17's build:** `python tools/deadtest.py --jobs 12 st-t2-nopokey-xl st-t5-nopokey-xl st-t6-t4-xl st-t3-nogtia st-t2-ends-nogtia st-t2-ends-nogtia-xl st-t4-ends-two st-t4-ends-two-xl st-t4-piabad st-vc0 st-vc0-xl st-t7-nopic`. Expected: FAIL all.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again**, then the suite and `disktest.py` alone. Expected: all PASS.
  - Mutants: test 2's stick ending removed (`st-t2-ends-nogtia` FAILs); test 4's `NOIN` removed (`st-t4-ends-two` FAILs); `tframe` failing on `NOCLK` (`st-vc0` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide: the tests' sections (2-7), "Failed item numbers", the ANTIC paragraph of "The dead test" (`:325-340`); with GTIA out, test 2 ends by a stick ("plug a joystick in"). dev; signals FX3: As built; `CHANGELOG.md`. Commit: `0.16: every test ends by an input that works; a test that needs a failed part says NOT TESTED; tests 2-6 run with no frame clock`.

**As built (2026-12-15).**
- The cartridge only (`ROM`): every tape, disk and the standalone byte-identical; Task 19 carries
  the same to the tapes and disks where they have room (its Carried-in line).
- Each test's part (`ntpart`, by `INOK`): a held key or console key keeps its test running (it
  finds it), so tests 2 and 5 are out when bit 0 is clear and no key was held (bit 7), test 3
  when bit 1 is clear and no console key or fire was held (bits 3-6); test 4 by the PIA itself
  (`PIABAD` or `chipchk`'s PIA bit: a held stick leaves it proved). Test 5's triggers
  `TRIGGERS NOT TESTED (PIA)` on row 6, the pots tested as ever.
- `NOIN` in a test's own wait (`tnoin`): 256 frames (about 4 s: AUTON's byte, which `waitrel`
  leaves 0), counted from the wait's start; the "plays three times" rule has no sound to count
  there. Test 5's "press a key" with nothing left skips the open-input check (nobody can say the
  paddles are out). Test 7's questions likewise (`gans`: 3, then `tnoans`).
- `tnoans` (yesno's and test 7's unanswered question): an item already found is the test's
  result (`tend`), else no result (`tskip`): test 6 with POKEY out and no input fails on its
  timer rather than vanish.
- The counted frame is `vsync`'s (`vs_cpu`, once `NOCLK` is set), not `tframe`'s alone: the
  questions and the menu keep their pace too (with no ANTIC, WSYNC holds nothing).
- Test 6's timer 4 is item 8 (the old no-clock item's bit; item 7 is the "hello").
- Room: test 7 moved to a bank of its own, `SYSCBK` (116, after SPKBK2: C15), which test 1's
  self-check reads in place of the chips' bank's second read of test 2's bank (the count and its
  time unchanged). Moving test 4 to test 2's bank instead left bank 2 156 bytes short.
- The checks as built: every plan check with an `-xl` twin (and a 400/800 one where the plan has
  XL3 alone); GO8M's key inside the walks' `--kb` (sim.py takes one `--kb`); `never('TEST 2
  fail')` (FAIL is inverse: the simulator shows it lower case); `st-t4-ends-two*` press LEFT
  every 6 s (INOK 4: the sticks go on everywhere but test 4, Task 17's design; the plan's check
  pressed nothing), results by 400 s (about 250 s), test 4's own run 3 s or more by the looks
  (`lasts()`: its result not at once, as BASE's on the 400/800); `st-t7-nopic*` by test 7's notice,
  no charge and `MRUN` (with no picture its line can't be seen); `st-vc0*` and `st-t7-nopic*` on
  `vc0keys()`'s START and Y walk. The review's fix round 1 added `st-t4-nogtia*`,
  `st-t3-nopokey*`, `st-t5-nopia*` (each test reads another chip's input only while `INOK`
  trusts it: test 4's fire, test 3's key, test 5's triggers; RED by the review's mutants X, Y, Z
  on the 400/800, the XL3 twins covers) and `vc-stuck0-final*`'s "hello" on the speaker again
  (M5).
- Carried in and done: Task 17's review 2 m1 (`two-sticks*` at 150/160 s), round 1's M6
  (`partial`'s notice each `NOIN` round). Round 1's M4 (the hint rows naming dropped keys) is
  not here: see the ledger.

**Model:** Opus.

### Task 19: The suite on tapes and disks

Tapes and disks loaded through POKEY, so their keyboard bit is set. GTIA can be out on any of them, a key can be held, and they have little room. These read inputs with no probe (review I10):
- `disk/dload.asm:243-262` (`dl_in`) and its retry wait (`:222-224`);
- tape 2's memory test's IRQST bit 6 stop (`tape2/main.asm:592-595`).

The BAREVC images (`diag-8k-03-input`, `diag-8k-memtest`) still hang with VCOUNT stuck; `diag-8k-03-input` now has 92 bytes free (R85).

- **Carried in** (Task 18, built for the cartridge alone): its test-level changes where the tapes and disks have room: `NOT TESTED (PART)` and the notice (`ntpart`, `putnr`, `ntchk`; `partial` and `RPNOTE` where an image lacks them), the tests' endings by an input the fault leaves (`tnoin`), the counted frame (`vsync`'s `vs_cpu`), test 6's timer 4 (`P_TIMER`, item 8), test 7 `NOT TESTED (NO PICTURE)` (a tape's or disk's test 7 still passes with no picture); `frame_report` names the cartridge's way.

**Files:** the tapes' and disks' `INOK` (GTIA's probe and the stuck sample where there is room); `disk/dload.asm`; `tape2/main.asm`; `diag-8k-03-input`'s counted waits; `tools/build.py` (`input_report`: images keeping v0.16's reads, `NOINOK`; `frame_report` updated); `tools/carttest.py`, `tools/disktest.py`.

- [ ] **Step 1: Write the failing checks** in `carttest.py` and `disktest.py`:
  - `si-tape32-nogtia`, `si-disk-nogtia`: never `TEST 3 PASS`;
  - `si-tape32-stuck`, `si-disk-stuck`: START held from power-on, reaches `TEST 1`;
  - `si-tape-memtest-nopokeyat`: the memory test isn't stopped by POKEY's bus;
  - `vc-stuck0-8k03`: the image's result by 120 s;
  - covers: `si-tape-good`, `si-disk-good`.
- [ ] **Step 2: Run them on Task 18's build.** Expected: FAIL all but the covers.
- [ ] **Step 3: Implement**; images with no room print in `input_report` and the guide's images paragraph.
- [ ] **Step 4: Run the checks again**, `disktest.py` alone, `carttest.py`. Expected: all PASS; unchanged images keep their md5. Mutant: `dl_in` reading CONSOL whatever `INOK` says (`si-disk-nogtia` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide "Which tapes for which machine" and the images paragraph; dev; `CHANGELOG.md`. Commit: `0.16: the tapes and disks read a key only after its chip answers, where they have room`.

**As built (2026-12-15).**
- One define, `INOKS` (`defs.asm`; build.py's `NOINOK` for no room), takes Tasks 17-18's `.ifdef
  ROM` code to every program: the cartridge assembles byte for byte as before. `NTTST` (tests 2-5
  or 7 here) and `NEEDNT` put `ntpart`/`putnr`/`ntchk`/`tnoin`/`partial` only where they run.
- `INOK` on a tape or disk: `inset` (`common/inset.asm`, from `display.asm`; `boot.asm` after its
  PIA check): bit 0 set (POKEY loaded it), bit 2 by `PIABAD`, bit 1 by `P_GTIA`, then the
  cartridge's sample and warning (`common/insamp.asm`, out of `inboot`). `stuck.asm` only under
  `NOINOK`; the boot disk's boot sectors' short check gone; RAM8 has no room, so the menu's
  piece sets `INOK` at its power-on start on an 8K machine.
- `dl_in`: two page-7 bytes (`dl_okc`, `dl_okk`) `dchain` sets from `INOK` (5 bytes to spare in
  the longest loader); `tape2`'s `tick`: the keyboard only while IRQST's disabled bits read 1
  (8 reads; once not, `INOK` bit 0 cleared); `rwait` by bit 1; `cartchk`'s TRIG3 by bit 1.
- The counted frame (`vs_cpu`) everywhere: `CLKFAIL`, `tnoclk`, `NO FRAME CLOCK` gone; `BAREVC`
  off `diag-8k-03-input` (its waits counted: `vc-stuck0-8k03`), left on `diag-8k-memtest`.
- Room: `NOINOK` on `diag-8k-01-ram`, `-02-rom`, `-03-input`, `-04-ports`, `-06-video`,
  `diag-8k-memtest`, the disk set's `diag-8k-01-ram`, the boot disk's RAM8 and ROM piece (173
  bytes for 69), the cartridge's long memory test (4 pages more would move every bank after it).
  Test 3 on the boot disk is a piece of its own (`CONSOLE`, `mkatr.py`'s 12th: INPUT 142 bytes
  short with both); a disk piece carries only its own tests' names but the menu's and the
  results'.
- The checks as built: `si-tape32-*` and `si-disk-*` with `-xl` twins; `si-tape32-nogtia*` and
  `si-disk-nogtia` walk on to test 3 by `3` every 10 s and want `NOT TESTED (GTIA)` (the plan's
  `never TEST 3 PASS` alone passed with the run stopped short); `si-disk-nogtia` on the XL/XE
  only (the 400/800's bus holds the ROM piece's test 1 result: the report's question);
  `si-tape-memtest-nopokeyat` on `diag-16k-memtest` (the 8K one has no room); the plan's mutant
  (`dl_in` reading CONSOL whatever `INOK` says) is caught by `si-disk-err-nogtia` (a disk error
  on a varying bus with GTIA out), which `si-disk-nogtia` can't reach (no disk error in it).
- Bench 1's findings: `tk_pq` counted in X (`ps_lr` counts its ticks in X): the long test's low
  RAM step ran on for good (`mem-*`); fixed (Y), and the keyboard asked again after a press it
  read. Re-timed by measure: `t1-skipram`, `t1-rerun`, `cartskip` (S tapped at 10 s: held through
  RAM16's boot it is a key held), `stuckfire` (a stuck fire drops START with it: a key goes on),
  `rep-items-3-spk` (POKEY's bus read as a key held at the boot: 2.56 s later); bench 2:
  `mem-xe-scr7c`'s stuck range from $2A00 (the image two pages longer: its BSS at $2800).

**Model:** Opus.

### Task 20: Test 1 with the PIA bad names a 400/800's OS

With `PIABAD` test 1 reads no OS (`t_rom.asm:234-240` -> `tr_np`, `:278-282`), on a 400/800 too (audit #6s). The XL/XE stays `NOT CHECKED (PIA)` (C17).

**Files:** `src/system/t_rom.asm`; `src/common/info.asm` (`machinfo` reads a flag set by the guess; `detect` unchanged); `tools/deadtest.py`.

**Interfaces:**
- With `PIABAD`, the CRC32 of $F000-$FFFF is checked against the listed 400/800 $F000 chips.
  - A match: it is a 400/800. $D800, $E000 and $F000 are read 16 times and named (Task 16); the machine line says `FOUND: 400/800 (PIA BAD)`.
  - No match: every OS line says `NOT CHECKED (PIA)`.
- Never a false PASS.

- [ ] **Step 1: Write the failing checks:**

```python
't1p-800-a0': (..., GO8M + ['--piaa0', '0', '--piaaat', str(T_HO)] + WALK_PIA,
               [ever(re.escape('FOUND: 400/800 (PIA BAD)'), 140), ever(r'OS \$F000 .*[0-9A-F]{8}', 220)]),
't1p-800-out': (..., BUS800 + ['--nopia', '--kb', f'3F:{T_NP}:0.3'] + WALK_PIA, [ever(r'OS \$F000 .*[0-9A-F]{8}', 220)]),
't1p-xl-a0': (..., XL3 + GO8M + ['--piaa0', '0', '--piaaat', str(T_HO_XL)] + WALK_PIA,                  # cover: C17
              [ever(re.escape('NOT CHECKED (PIA)'), 220), ever(re.escape('FOUND: ? (PIA BAD)'), 140)]),
```

- [ ] **Step 2: Run them on Task 19's build:** `python tools/deadtest.py t1p-800-a0 t1p-800-out t1p-xl-a0`. Expected: FAIL `t1p-800-*`; PASS `t1p-xl-a0`.
- [ ] **Step 3: Implement.** The boot disk's ROM piece (3 bytes free) keeps the whole-OS skip, printed.
- [ ] **Step 4: Run again**, then the suite and `disktest.py` alone. Mutant: the guess skipped (`t1p-800-a0` FAILs).
- [ ] **Step 5: Docs, deploy, commit.** guide "When the PIA doesn't switch"; dev; `CHANGELOG.md`. Commit: `0.16: test 1 names a 400/800's OS chips with the PIA bad`.

**Model:** Opus.

### Task 21: The suite's picture needs GTIA; GTIA named with no picture

`DISPOK` needs only VCOUNT's sweep and a screen block (`display.asm:47-85`), so with GTIA out a real machine has no video while the suite shows a menu nobody can see (audit #8). And `chipchk` skips GTIA when `DISPOK` is 0 (`chipchk.asm:89-90`), so once GTIA out sets `DISPOK` to 0 the summary would stop naming GTIA (review I9).

**Files:** `src/common/display.asm` (`dprereq`: `P_GTIA` joins `DISPOK`); `src/common/chipchk.asm` (GTIA bad from `P_GTIA` when its picture check can't run); `tools/build.py` (images with no room: printed); `tools/deadtest.py`, `tools/carttest.py`.

- [ ] **Step 1: Write the failing checks:**

```python
**{f'pic-nogtia{x}': (..., m + SUITEPEEK + GO8M + ['--nogtiaat', str(t)], [suitebss(60, {'DISPOK': 0}), (T_SUM, 'RAM PASSED  GTIA BAD')])
   for x, m, t in (('', [], T_HO), ('-xl', XL3, T_HO_XL))},
**{f'pic-good{x}': (..., m + SUITEPEEK + GO8M, [suitebss(60, {'DISPOK': 1})]) for x, m in (('', []), ('-xl', XL3))},   # covers
```

  In `carttest.py`: `pic-nogtia-disk`.
- [ ] **Step 2: Run them on Task 20's build:** `python tools/deadtest.py pic-nogtia pic-nogtia-xl pic-good pic-good-xl`, then `python tools/carttest.py pic-nogtia-disk`. Expected: FAIL `pic-nogtia*`.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run again**, then the suite and `disktest.py` alone. Mutant: `chipchk` skipping GTIA with `DISPOK` 0 (`pic-nogtia` FAILs on `GTIA BAD`).
- [ ] **Step 5: Docs, deploy, commit.** guide "Starting up", "Colours": with GTIA out there is no picture; the suite runs every test by sound and names GTIA. dev; `CHANGELOG.md`. Commit: `0.16: the suite's picture needs GTIA; without it every test runs by sound and GTIA is named`.

**Model:** Opus.

### Task 22: Done: all suites, the review, deploy, Mike's lists

- [ ] **Step 1:** `python tools/build.py`: `deployed ...` lines.
- [ ] **Step 2:** `python tools/allsuites.py`: 10 of 10. Re-run the audit's runs (`flowruns.py`) into `.superpowers/results/<date>-flow-first/`, with the "What Mike will see" row beside each. Re-run tonight's MiSTer items too (mister's table), each marked same, fixed or open.
- [ ] **Step 3: The whole-plan review** (Opus until Dec 6, 5 pm; Fable after): four lenses (the dead test's flow, the suite's flow, the simulator and checks, the docs), one fix wave, a scoped re-review.
- [ ] **Step 4: Docs.**
  - Read the guide through against "What Mike will see".
  - Grep the guide, README, dev and the designs for stale names: `NO GO ON (PIA)`, the speaker's "one line", `fail 8`, `NOT CHECKED (PIA)` on a 400/800 OS line, "goes on by itself" for a pass, d3's FX10 interim, "read twice".
  - Read `CHANGELOG.md`'s 0.16 entry through.
- [ ] **Step 5: `docs/ROADMAP.md` "Now"** and the ledger: "What Mike will see" becomes his MiSTer list (marked by setting) and his 800/800XL list (as they stand; nothing pulled, swapped or burned). It replaces d3 Task 20's M1, M3, M4, M5, M9, M11 and M12.
- [ ] **Step 6:** Update the memory notes `project-status` and `next-session`. Commit: `docs: roadmap: flow first built; what Mike will see after each fault`.

**Model:** the coordinator; Haiku for the suites.

---

## What Mike will see (after Task 22)

**How to read the table:**
- **800:** his 400/800, or the MiSTer's 400/800 setting (random empty bus); the 130XE setting behaves the same unless marked.
- **XL:** his 800XL, or the MiSTer's 64K XL ($FF empty bus).
- **RAM good:** bank 1, zero page and the stack good.
- Every round re-runs the tests (each ROM again: with RAM 16 reads of each chip, with no RAM each byte twice). While each test runs, the border shows its part's colour, so a stop shows where.

| Fault | Machine | Dead test, RAM good | Dead test, no RAM | The suite (after a press, or by itself) |
|---|---|---|---|---|
| none | both | the pass, held 15 s, round after round, until a key, START or fire | — | as today |
| POKEY out | both | every result as text (RAM line, each OS chip with its CRC32, the chips, the verdict, `START=GO ON ...`); POKEY's code on the speaker; "pokey bad" spoken on the speaker; START or fire goes on | bank 1's code on the speaker, then every OS and chip line, spoken on the speaker; never goes on | the RAM test runs (S can't skip it): `RAM PASSED  POKEY BAD`; test 1 with every CRC32; tests 2 and 5 `NOT TESTED (POKEY)`; 3, 4 and 7 run by START, SELECT and the sticks; 6 fails |
| POKEY timer 4 dead | both | as POKEY out, with the words on both outputs, and a keyboard key goes on; no serial | the code, then every line plain and spoken | as today; test 6 fails (timer 4) |
| PIA out | 800 | no lock: `BANK 1 OK`, banks 2-3 `NOT CHECKED (PIA)`, the chips' row, other faults' codes; then every OS and chip line, the PIA last with its code and "P I A bad"; a fresh key or START goes on | `BANK 1 NOT PROVED`, bank 1's code, then every line, the PIA last; never goes on | `FOUND: 400/800 (PIA BAD)`; test 1 names every OS chip; test 4 `NOT TESTED (PIA)` |
| PIA out | XL | as the 800 | as the 800 | `FOUND: ? (PIA BAD)`; the OS, BASIC and bank 4 `NOT CHECKED (PIA)`; test 4 `NOT TESTED (PIA)` |
| PIA A0 or A1 at 0 or 1 from power-on | both | as PIA out: no dark screen, no held note, no lock; port B never moved (the A0-at-1 halt as Task 5 finds it) | as PIA out | as PIA out; the suite's boot moves no port B pin |
| PIA A0 or A1 from 30 s | both | the pass loops; a later round shows `PIA BAD` and plays the PIA's code last | as PIA out from that round | as PIA out |
| GTIA out | both | no picture on hardware. Never goes on by chance. GTIA's code and "G T I A bad" play on POKEY and the speaker. A keyboard key goes on; stick down = SELECT, up = OPTION. With no key it goes on by itself after three codes | the code, then every line spoken (words no longer cut) | no picture: every test by sound, GTIA named; console keys and fire ignored; test 3 `NOT TESTED (GTIA)`, test 7 `NOT TESTED (NO PICTURE)`; the keyboard and sticks drive it; test 2 ends by the stick |
| VCOUNT stuck at 0 or 200 | both | `ANTIC BAD`; a key goes on | each line plain (clean), spoken | no picture: tests 2-6 run; test 7 `NOT TESTED (NO PICTURE)`; never a `NO FRAME CLOCK` fail |
| OS bit flaky | both | `UNSTABLE` (16 reads spread in time; on an XL/XE a flaky $C000 can stop the machine before the cartridge starts) | `UNSTABLE` in its line | test 1 `UNSTABLE` |
| a key or button held from power-on | both | the orange flash and three pews, `HELD: ...`; any other input goes on | the same; SELECT or OPTION held does nothing | the warning at its start; the held one ignored; the run never hangs |
| POKEY and GTIA out | both | the results page and the speaker code; stick left or right goes on | as POKEY out | the sticks drive it; tests 4 and 5 end; with nothing to press it goes on by itself |
| POKEY, GTIA and the PIA out (RAM good) | both | on by itself after one code | never goes on | on by itself at each wait |

**On his real 800 and 800XL, as they stand:**
- the pass loops until a key;
- a keyboard key, START and fire each go on after a fault. This proves `P_POKEYQ`/`P_TIMER2`, `P_GTIA` and `P_PIAF` pass on real chips; if START stops going on, the CONSOL rule is wrong for his GTIA or CTIA;
- the words come from the 800's own speaker too;
- a key without SHIFT stops a word; START doesn't;
- the border changes colour as each test runs.

## What this plan changes in d3's Tasks 17-20

- **Task 7 (FX10):** superseded by Task 13; Mike's step-14 look is no longer needed for it.
- **Task 17 (part colours):**
  - Task 3 takes its `[colours]` table and the table's generation, and adds the crumbs.
  - Task 17 keeps the marker and short beeps' flash, row 9's band, `R_PCOL` (in `WORKSPAN` beside Task 11's B+$280-$3BF), the suite's `PARTCOL`, the swatches and the pictures.
  - Its `col-spk` check reads the results page's screen.
- **Task 18 (`PASS` for `OK`):** the new rows (C18) and this plan's `chipline(..., 'OK')` checks join its rewrite.
- **Task 19:** moved in as Task 12; its listening item L10 stays Mike's.
- **Task 20:** its MiSTer list takes "What Mike will see"; its final review covers this plan's code.

## Not in this plan

- p1 5a-5c, 6a's `skind` rewrite, and 7-12.
- A suite burn-in: the suite looping its tests, with a PIA check per test (diffs section 4).
- 16 passes in the no-RAM turns (ruling on R7).
- A code for each no-RAM line other than the PIA's.
- Test 1 naming an XL/XE's OS with the PIA bad (C17).
- FX4: display lists that never end.
- A serial console with timer 4 dead (its baud clock is timer 4).
- A slow-flaky option in the fault core (diffs section 1 suggests one; that is the core repo's work).
