# D3 fixes and one signal grammar: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** fix what Mike's MiSTer fault run found before v0.16 ships (D3: FX1-FX3 and FX5-FX12), then give the sounds, colours and words one grammar from one source file. The signal steps are the table data; the codes, with the signals file, G11 and v0.16's jingles kept; the part colours; `PASS` for `OK`; and the speech-on-the-speaker experiment.

**Architecture:**
- The dead test stays registers-only: A, X, Y, the flags, S and which code runs; no RAM, stack or zero page. The exceptions are stage A and the code that reads stage A's page after stage B passed it. Each fix goes in at one place:
  - stage A: FX1, FX7, FX8;
  - the hand-over: FX2;
  - the show bank's keys: FX10;
  - the ROM phase's read banks: FX11.
- The suite runs with RAM. It gets:
  - counted frame waits (FX3);
  - a PIA cross-check before its machine test (FX9);
  - on the cartridge, the dead test's quick chip probes run again before its summary (FX5).
- Then `src/common/signals.txt` and `tools/mksignals.py` make:
  - the tone and colour tables;
  - the guide's tables;
  - the checks' expectations.
  v0.16's sounds stay as named alternates behind `build.py --signals v16` / `--signal NAME=v16`.
- `tools/sim.py` gets each machine's own empty bus for PIA out and POKEY out, a GTIA-not-there model, port B's pins, and a timer 4 that dies only for a while. The checks go in `tools/deadtest.py` and `tools/carttest.py`. Every one runs on the XL/XE of the MiSTer's saved settings (64K, XE OS rev 3) and on the 400/800, and on the 130XE setting (the one Mike uses the fault core for) where the empty bus decides.

**Revision 1.1 (2026-11-30): the two plan reviews applied** (the no-RAM review and the coverage review; the ledger's "Plan review" lists each finding and what was done). The main changes: stage A's room ($F00 to $1700, call P10); FX2's fail path is the show round (P11); FX9's check sits before `jsr detect` in every format, and test 1 checks port B as a live port (P13); FX10 takes SELECT and OPTION from the sticks too (P14); `NO FRAME CLOCK` only where the picture is up (P12); Tasks 4 and 10 no longer wait on approvals; Tasks 14 and 16 split; a listening checkpoint (16c) before the colours.

**Tech Stack:**
- 6502 assembly: MADS, `tools/bin/mads.exe`, through `tools/build.py`.
- Python 3: `tools/build.py`, `tools/sim.py` on py65, and `tools/mkwords.py` with espeak-ng.
- The suites run at once with `tools/allsuites.py`.

**Spec:** `docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`, Revision 2.1 (Revision 2 with the plan reviews' changes).
- Evidence (on disk, not in git) in `.superpowers/sdd/2026-11-30-mister-findings/`: `REPORT.md` with its Revision 2 section, `mike-answers.md`, `xl-mode.md`, `matrix-xl.md`, and `signals-research.md` (its "Sources" list).
- The ledger is `.superpowers/sdd/2026-11-30-d3-fixes-and-signals/`.

**Short names:**
- **design** is the spec; **FXn** and **Gn** are its fixes and grammar rules; **row n** is a row of its "Every code, in one table".
- **guide** is `docs/USER-GUIDE.md`; **dev** is `docs/DEVELOPMENT.md`.
- **fs**, **tree** and **more** are the fault-suite, tree and dead-test-more designs.
- **p1** is `docs/superpowers/plans/2026-11-29-deadtest-tree-phase1.md`; **roadmap** is `docs/superpowers/plans/2026-11-29-gap-roadmap.md`.
- **ledger0** is `.superpowers/sdd/2026-11-27-deadtest-more-phase0/progress.md` (rulings R0-R40).
- **core** is the fault core's repo (the A8 MiSTer Fault Test Core), branch `faults`.

## Base and order

- **This plan runs before the roadmap's D2 (the fault suite), although the roadmap put D2 first.** Mike: "yes when findings land start building". D3 needs two of D2's simulator models: fs N6 (GTIA not there) and N13 (the empty read by machine). Task 1 builds them, under p1's names (`--nogtia`, `--nopia`), so that D2 and p1 find them.
- **One code writer in the diag repo at a time, in this order:** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 (D3), then 13, 14a, 14b, 15, 16a, 16b, 16c, 17, 18, 19, 20 (the signals).
- **The core repo has one code writer at a time too.** C1 runs at any time. C2 runs inside Task 20, after the final review's fix wave. Mike's go ("yes when findings land start building") also started a **GHDL whole-core simulation bench** around `atari800top.vhd` in the core repo (`mike-answers.md:15`; memory `next-session`). It is a separate core plan with its own writer, not this plan's; it takes turns with C1 and C2. It would show what the whole core's RTL does under "PIA A1 pin at 0" (open question 2); it can't show that the bitstream on Mike's SD card was built from that RTL (design, Non-goals). No task here waits for it.
- **When a task waits on Mike's word, the coordinator runs the next task that doesn't.** Inside D3 the order is free, except:
  - Tasks 2, 3 and 4 share stage A. Task 2 comes first. Task 4 (FX7, decided) may run before Task 3 when approval 7 or 9 lags (order 2, 4, 3); Task 3 then re-measures stage A's room and the hand-over time;
  - Tasks 5 and 7 need Task 1;
  - Task 10 needs Task 8 only. `src/common/piachk.asm` is made by whichever of Tasks 9 and 10 runs first, as Task 9's Interfaces say; the other uses it.
- **If approval 7 is no:** Tasks 3, 6, 7 and 9 move to D4 (the roadmap's rows say so), Task 10 makes `piachk`, and Task 11's rows for FX8-FX11 say "until D4".
- **A D3 task still waiting when Task 11 starts** (Task 7 above all: open question 5) doesn't hold Task 11 up. Task 11 depends on the D3 tasks that are built or dropped. A late task carries its own docs (each task's Step 5 already does), then gets a short checkpoint: build (it deploys), the `deadtest.py` and `carttest.py` suites, and its MiSTer item to Mike (Task 7: M9).

## Pre-flight (the coordinator, before Task 1)

1. Commit the design's Revision 2.1, `docs/ROADMAP.md` (both modified in the tree) and this plan, locally, staging only those three files: `docs: D3 and the signals: the design's Revision 2.1, the roadmap, the plan`. Record the commit as the base in the ledger.
2. Run `python tools/build.py` (it deploys), then `python tools/allsuites.py`. Expect 10 of 10 suites PASS (457 checks at 2a543a2); record the count.
   - Record the md5 of every file in `carts/`, `cassettes/`, `disks/` and `disk-set/`, and of `build/diag-deadtest.car` (the standalone).
3. Record the free bytes. `build.py` prints only the console bank (`tools/build.py:877-886`), the system banks (`:383-388`) and test 1 (`:1139`), so measure the rest from the `.lab` files and the image's `$FF` runs. Measured on v0.16 (`build/`, the plan review):
   - stage A's RAM code: 3,480 bytes (`build/dead7.lab` `RA.RSTART` $0900, `RA.REND` $1698), 360 under v0.16's $F00 (`src/deadtest/ramcode.asm:330-333`); in the bank-2 build `crcpg` ends at $4EA9 (`build/dead8.lab` `RA.CP_END`), 343 bytes under $5000;
   - stage A's ROM banks 7-9: 1,411 bytes each before the font at $BC00; the show bank (6): 613; the stage B bank (5): 2,673;
   - the cartridge's bank 0 (the suite's RAM program): 837 before its font at $BC00 and 216 after (`IMGEND` $BE28); `sysa` 436, `sysb` 410;
   - not measured yet: the standalone (10 bytes free, Global Constraints), each 8K tape, and the boot disk's pieces: measure them here.
4. Ask Mike the approvals below, and open question 1 (which machine, 64K or 128K: Task 12's and Task 20's MiSTer lists are written for his answer). Record his answers.
5. Tell Mike: the design step published the design `.md` as a private artifact by mistake (https://claude.ai/artifact/ESfBnpDyryfYmJKsa2ZJp7). It is deleted only on his word.

## Mike's word before some tasks

The numbers are the design's "For Mike to approve" list.

| Approval | Tasks that wait |
|---|---|
| 7. FX8-FX11 in D3 | 3, 6, 7, 9 |
| 8. FX10 waits for his look at script step 14 (open question 5) | 7 |
| 9. With a PIA select fault the OS rows say `NOT CHECKED` | 3 |
| 10. v0.16's sounds kept as named alternates | 14b |
| 1-3. The part colours, GTIA's shared brightness, the OS's white | 17 |
| 4-6. `PASS` on the RAM rows, the 40-column chips' row, `NOT CHECKED` on a no-RAM line | 18 |
| 11. The speech experiment with both outputs on the XL/XE | 19 |

- Open questions 1-4, 6 and 7 block no task: every fix is checked on both machines. Open question 1 is asked at pre-flight all the same: the MiSTer lists (Tasks 12 and 20) are written for his answer.
- Open question 5 gates Task 7.
- Open question 8 (the listening list) is checkpoint 16c's, after the new codes and before the colours (design, "Order", step 3).

## Global Constraints

**The dead test's code:**
- No RAM, no stack, no zero page: A, X, Y and the flags.
- S holds bank 3's RAM result. DDRA, DDRB and PACTL/PBCTL bit 0 hold the others. PACTL bit 1 means "in the ROM phase". PACTL and PBCTL bit 4 hold a phrase's page.
- **Exceptions:**
  - stage A's RAM code and its page;
  - code that reads stage A's page, `$0400+$413` (`R_ROMBAD`) and its neighbours, only after `RAMOK` or `ISFAULT` showed that stage B passed it;
  - FX1's one store there (call P1), and R50's in `ho_pia` (`R_ROMBAD` bit 4 and row 12's PIA field), each behind `RAMOK`; the show bank's other stores below $A000 are v0.16's (`LIVE`'s rows, the 8K check, `ho_go`), all named by `--static`'s `static_show_stores`.
  - `deadtest.py --static` lists each exception.
- Never keep flow state in a chip under test (ruling R34). Each fix answers "which output" or "which part" by running the probe again, by the round's position or by the bank's own constant.
- **Every wait is counted.** No loop may wait on a chip's answer alone.
- **The tune's position is Y's bits 1-5: 31 positions at most** (`src/deadtest/show.asm:83-85`).
  - Gaps and lengths are kinds, not positions.
  - From Task 14b on, the build stops if a code needs more than 31.
- **The frame kernel's rows:** no new write in a row. A part colour replaces an immediate (`src/deadtest/frame.asm:143`). The keys lines are picked in blank row 21 (`frame.asm:207-222`).
- **The standalone** (`build/diag-deadtest.car`, 10 bytes free) keeps its md5 unless a task says otherwise (Task 18 does: `PASS`). Every change to a shared file is fenced with `.ifdef STANDALONE`. `src/deadtest/text.txt` has no fence: the standalone takes every line but the ones `tools/mkdtext.py --std` leaves out (`mkdtext.py:57`), so a task that adds a line there adds its name to that list.
- **Stage A's RAM code stays within $1700** (call P10; v0.16's `.error` at `ramcode.asm:331` says $F00). Every byte that runs while the XL's self-test ROM is in (PORTB $7F: `crcpg`, the new `crc8pg`, and `mxl`'s switch, `ramcode.asm:117-123`) stays below $5000 in the bank-2 build; the `.error` at `ramcode.asm:231-233` is widened to cover all of it.

**Both machines (design, "Which machine Mike ran"):**
- Every behaviour check runs on a 400/800 and on the XL/XE: `XL3` (`'--xl', '--osrom', '@29F133F7'`; 64K, XE OS rev 3, $FF on the empty bus), as the MiSTer's saved settings had it (`xl-mode.md` section 1).
- Where the empty bus decides, it also runs on the 400/800's random bus (`BUS800`) and on the 130XE setting (`XE3`), which is the setting Mike uses the fault core for (memory `mike-test-hardware`, 2026-11-29; open question 1). Task 1 defines these names.
- A check named `X-xl` is check `X` with `XL3` added; `X-xe` with `XE3`.
- A check that has no twin says why in its comment (e.g. the 32K tape's checks run on the XL/XE already; a 400/800-only part).

**Process:**
- **The release files:** the build writes the untracked `-v0.16` files (`tools/build.py:44`: `VERSION = '0.16'`); and it **deletes the tracked `-v0.15` files from the working tree** (seen at pre-flight). The risk at a commit is staging those deletions or the untracked files: stage only the files the task names (never `git add -A` or `git add .`), and leave the `-v0.16` release files and `Atarimax/` out.
- **The build:**
  - `python tools/build.py` deploys to `_diag` (Mike's rule: deploy before testing). `--nodeploy` is only for experiment builds (Tasks 14b and 15's v16 builds).
  - Run nothing else during `build.py`.
  - `disktest.py` builds its own images and runs alone (`allsuites.py` handles that).
- **A task's suite:**
  - `python tools/deadtest.py`, `--static` and `--layout`;
  - `--words` when a word bank changes;
  - `python tools/carttest.py`;
  - `python tools/mkromid.py --check` and `python tools/mkrread.py --check` when `romid/` changes;
  - `disktest.py` (alone) when a RAM format's image changes;
  - `python tools/rommaptest.py` when `src/rommap/` changes (Task 8).
  - Task 20 ends with `python tools/allsuites.py`: 10 of 10.
- **Seed sweeps** (12 seeds; about 160 runs of 40-120 s in all): every sweep's checks are named `...-sN`. Task 1 gives `deadtest.py` and `carttest.py` a `--seeds N` that skips a check `...-sK` with K above N (default: all). A task's own runs and its suite use `--seeds 3`; Tasks 12 and 20 and `allsuites.py` run every seed.
- **RED first:**
  - Each new check runs on the build before the task's code change, and FAILs there. The exception is a check marked "cover", which PASSes before and after.
  - The ledger records RED and GREEN.
  - Each task names one mutant build that its checks must catch.
- **Simulator runs:** 12 at a time at most per agent (other agents share the cores). `deadtest.py` and `carttest.py` take `--jobs 12`.
- **Commits:**
  - Local only; never push.
  - End every message with the attribution line the committing agent's own instructions give (in this session: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`). Fable agents only review here; they don't commit.
  - In the core repo, give it as a second `-m` (core ledger, `global-constraints.md`).
- **Models:** Opus is the default for implementers and task reviews. Fable is used sparingly, for:
  - Task 5's review (the subtlest no-RAM change);
  - the final whole-branch review.
  Haiku runs the agents that only run suites.
- **Bank numbers:** if a bank overflows and the bank numbers move, the task first makes the checks read them from the build's labels (roadmap gap M0-14). It doesn't edit the numbers by hand.

**Content:**
- The serial console is the cartridge dead test's only. Tapes, disks and the full diag never send it.
- Hardware steps for Mike never ask him to pull, swap or burn a chip. On the MiSTer, the CPU turbo is off.
- **Each format carries only code it can run.** No byte-shaving of tested code. Cartridge banks are free. Where an image has no room, it keeps v0.16's behaviour; `build.py` prints which, and the guide says so.
- **The docs change in the task that changes the behaviour:** the guide, dev, the designs (each FX's "As built"), `CHANGELOG.md`'s 0.16 entry, and the citations with their URLs.
  - The sources list is `docs/design/atari-rom-sockets.md` "## Sources".
  - The guide's "Where to read more" lists start with Task 14b.
- **Before "done",** grep the guide, the README, dev and the designs for the stale names in the design's list (`:664`) that the task touched.

## Review Focus

1. **A random bus must never pass the FX2 gate or a suite probe.** On a real 800 or the core's 400/800 and 130XE settings, a dead chip's page reads a varying byte.
   - Task 5: `go-nopia-noise-*` and `go-overvolt-*`, 12 seeds each, `BUS800` and `XE3`.
   - Task 10: `ho-nopokey-noise-s1..6` and `ho-nopokey-xe-s1..6`.
2. **On an XL/XE, port B is the MMU.** The gate's DDRB writes must change no pin: the OS ROM, BASIC and the self-test stay as they were. And the suite's `piachk` must write no control register before it knows the control registers answer (P13): with A1 at 0 a write meant for PBCTL lands in port B's latch.
   - Task 1 models the pins by DDRB.
   - Task 5's `go-pia-ok-xl` needs `FOUND: XL/XE` and `TEST 1 PASS` after a hand-over through the gate.
   - Task 9's `found-xl-good` keeps the suite's own cross-check honest; Task 10's `ho-pia-a1-30-xl` runs `piachk` with A1 at 0.
3. **A good machine passes and hands over on time,** with every probe, gate and pass added (FX7 adds about 0.25 s on a 400/800 and 0.5 s on an XL/XE).
   - Task 4 measures the shift once and moves only the windows it breaks, by the measured amount.
   - `show-pass` and `go-pia-ok` pin it.
4. **A part called `BAD` never comes with the charge or a green border, on any output** (G10).
   - Task 2: `spk-t4dead-fault` and its static rule.
   - Task 10: every `ho-*` check needs "never the charge after the summary".
5. **Stage A's code must stay inside its good page** in the bank-1, bank-2 and bank-3 builds, with FX1, FX8 and FX7 all in (P10: within $1700, and the self-test window's code below $5000).
   - Task 4: `a-unstable-b2page` and `a-xl-unstable-b2page`.
   - The build's `.error` lines, and the work bytes' overlap check (Task 4).

## Calls this plan makes (for the reviewer; tell Mike)

- **P1. FX1's guard is a store in the show bank.** On the way into `spk_loop` with `RAMOK` true, it sets `R_ROMBAD` bit 3 at `$0400+$413` (design FX1, step 2).
  - `static_speaker` allows exactly this one store, and nothing else that writes below $A000.
- **P2. The speaker loop loses the charge's tone blocks.** With FX1 it never plays a pass. The four `SPKK` lines for kinds `T_J1` to `T_J1+3` in `spk_note` and their `SPKTONE` blocks go: `show.asm:795-798`, and `sq_t81`, `sq_t60`, `sq_t40`. `sq_t47` stays: it is `F_RSHORT`'s (`show.asm:909-911`). (Cite `show.asm` by label from here on: its lines move with every task.)
  - A missing kind falls to `spk_nd`, so the speaker can't sound the charge, and `--static` can prove it.
- **P3. FX3's and FX5's checks go in `tools/deadtest.py`,** not `carttest.py` as the design says: they start in the dead test, and they need `beeps()` and `handed()` (`deadtest.py:529-560`). `carttest.py` gains only the shared helpers `writes()` and `notes()`.
- **P4. `ho-xl-piaa0h` starts the fault at 20 s** (`--piaaat 20`), after the pass's own hand-over at about 17.7 s. With FX2, a key never goes on with the PIA bad.
- **P5. The design's "table data" step is not table data alone in the dead test.**
  - POKEY's joined 16-bit count at 64 kHz ends at 1.02 s (`sk_lnl`/`sk_lnh`, `show.asm:42-47`: 37 units x 1042 = 0.6 s; 61 x 1042 is the most).
  - The speaker's period count ends at 256 (the `SPKK` macro), and its quiet count at 255 quarter units (1.05 s, `spk_sil`).
  - So, in Task 13:
    - the closer's note is timed at 15 kHz (AUDCTL $09), with its pitch an AUDF at that clock (35: 218 Hz);
    - every gap is timed at 15 kHz, which is safe because voice 1 is silent then;
    - the speaker's closer is 213 Hz (256 periods = 1.2 s);
    - the speaker's quiet counts half units.
  - The suite's units are bytes of 16 ms (`src/common/report.asm:51-56`), so there it is table data.
  - The standalone keeps v0.16's lengths (no room).
- **P6. The plan's own wording** (40 columns at most; Mike may reword):

  | Where | Text |
  |---|---|
  | FX2's keys row | `NO GO ON (PIA) SELECT=TONES OPTION=FLASH` |
  | FX10's keys row | `KEY=GO ON  SELECT=TONES  OPTION=FLASH` |
  | FX9's machine line | `FOUND: ? (PIA BAD)  RAM nnK ...` |
  | FX9's test 1 lines | `NOT CHECKED (PIA)` |
  | FX9's bank 4 row in the summary | `7 BANK 4 $C000-$FFFF      NOT CHECKED` (the result starts at column 26, as `5 BANK 3 $8000-$BFFF      PASS`: `NOT CHECKED (PIA)` would need 43 columns; the machine line names the PIA) |
  | FX5's summary | `RAM PASSED  <parts> BAD`, the parts in the tree's order |
  | FX3's result line, where the picture is up and the image has room | `NO FRAME CLOCK` (P12) |

- **P7. The signals file's form, its tools and the guide's markers** are fixed in Task 14a's Interfaces.
- **P8. The speech switch is on or off** (`--nospkwords`). A "400/800 only" switch would need the machine known in the word player, which no-RAM code can't keep without flow state. It waits for Mike's listening (design, "Both outputs at once").
- **P9. Task 1 models port B's pins by DDRB** (`pia.vhdl:420-427` in core): the latch where DDRB's bit is 1, else 1. One `pins()` feeds the OS, BASIC and self-test switches, the 130XE's bank select (`sim.py:916-923`, `_ext`) and the XEGS game switch (`sim.py:770`). A read of PORTB is the latch where DDRB is 1 and the pins elsewhere (today it is the latch, `sim.py:701-706`). Without this no check can catch a gate that switches the MMU (ledger0, Task 8 minor: `os_out()`, `sim.py:925-926`, reads the latch whatever DDRB is).
  - Not modelled, and said in the help and in dev: the core's PIA resets port B's latch and DDRB to $FF (`pia.vhdl:146-153` in core); a real 6520 resets both to 0. So on a real XL/XE with A1 at 0 from power-on, stage B's DDRB results can drive 0 on port B's pins (v0.16 already). The gate still refuses there. Not checked on real hardware.
- **P10. Stage A's RAM code may grow to $1700** (it was $F00). Stage A can't take FX1, FX8 and FX7 in 360 bytes: by the plan review's count they need about 790 (`P_TIMER` inline is 108 bytes, `probe.asm:81-131`; FX8's skip and rows about 115; FX7 about 570, of which an `UNSTABLE` branch in each of the six `LINE` expansions is about 180-190, `stagea.asm:73-113`). Stage B passed the whole bank, so the code may run to B+$1BFF: bank 1's $0900-$1FFF is the lower 8K, which is all an 8K machine has and is enough for bank 1 to pass (`main.asm:100-122`); bank 2's $4500-$5BFF and bank 3's $8500-$9BFF are inside $4000-$7FFF and $8000-$9FFF (stage B tests $0000-$9FFF, `stageb.asm:1`). `ramcode.asm:12`'s "B+$13FF at most" was a choice, not a wall.
  - The second wall stays: in the bank-2 build nothing that runs with the self-test ROM in may sit in $5000-$57FF. So the RAM code starts with a `jmp rstart`, then `crcnew`, `crcpg` and `crc8pg`, and the `.error` covers their end and the code at `ramcode.asm:117-123`.
  - The ROM side: each stage A bank has 1,411 bytes before its font; the template grows by the RAM code's growth, plus the CRC-8 table (256) and the gate (about 85, Task 5). Tasks 2-4 and 17 record both figures.
- **P11. FX2's fail path is the show round, not the ROM phase.** Entering `rid_go` with RAM present can't name the PIA: a word bank hands Y back to the show bank's `spk_n` (`speak.asm:111-112`), which sends a node to the speech bank only with PACTL bit 1 set and DDRA, DDRB and S all non-zero (`show.asm`, `spk_n`); with the RAM good DDRA is 0, so the turn's node plays as one of the show bank's phrases and the round goes back (`sp_v`, `spdone`). The PIA's turn is the last of 7 or 8 (`romid/common.asm:126-136`), so it is never reached. And in a turn's display bank `OSROW` shows stage A's rows whenever DDRA is 0 (`frame.asm:27-42`). So `ho_pia` goes back to `show`: the probes, then the round from its start, with row 22's `DT_KEYS_PIA` (the design's fallback, now the design).
- **P12. With VCOUNT stuck the suite has no picture,** so `NO FRAME CLOCK` can't be read there. The suite's display check wants VCOUNT under 10 and up to 100 or more (`display.asm:73-78`); stuck at 0 or 200 fails it, `DISPOK` stays 0 and ANTIC stays off (`tape1/main.asm:144`; `system/common.asm:37`). What the user gets is the sound: each frame-timed test fails with its fault sound, the final result is a fault, and keys are still answered. The text shows only where the picture is up and the frame clock missing: VCOUNT topping out between 100 and 123 (`--vcounttop 110`: `DISPOK` 1, and `vsync`'s 124 never comes; v0.16's suite runs with a picture there, a scratch run in the plan review: `FOUND: 400/800  RAM 48K`, the summary and test 1 all on screen). It goes in only where the image has room.
- **P13. The suite's `piachk` reads before it writes, and test 1 checks port B as a live port.**
  - `piachk` must write PACTL and PBCTL to select the direction registers. With A1 at 0, a write to $D303 reaches $D301 with the ports selected: port B's latch, the MMU (`sim.py:801-804` decodes writes as the PIA does; `os_out()` then reads the latch). So `piachk` first reads PACTL and PBCTL, `AND #$3F`, and needs $3C from both, as the suite left them (`boot.asm:35`, `:66-69`; on a tape or disk the OS's: the implementer confirms $3C at each call site). With A1 at 0 those reads are port A and port B (sticks $FF, port B $FF): bad, and no write at all.
  - Test 1 can't compare a read-back with the value it wrote: with A1 at 1, `lda PORTB` reads PBCTL ($3C), `and #$7F` leaves $3C, the write lands in PBCTL and reads back $3C (`t_rom.asm:406-409`). So before each switch the bits it changes must read their known values (PORTB `AND #$81` = $81 before the self-test switch; bit 0 = 1 before the OS-out switch), and after it the changed bit must read its new value. With A1 at 1 the first fails ($3C); with A0 at 0 the second does (port A's inputs keep bit 7 at 1). The bank 4 test (`xlram.asm:46-49`, `:105-108`) does the same.
- **P14. FX10 takes SELECT and OPTION from the sticks too,** not only the key from SKSTAT. With GTIA out CONSOL reads the empty bus: on a 400/800's `$D0` bit 0 says START is down for ever (`ANYKEY`, `framemac.asm:183-194`), bit 2 turns the screen off and bit 1 restarts the code every frame (`tick`, `show.asm:117-162`; the speaker loop reads the same bits in `spk_k`). On a random bus SELECT reads down on half the frames. Either way the round never gets past doom's first note and nothing is spoken (the plan review's scratch GTIA model, 400/800 rev B, 31 s). On the XL's $FF bus none of this happens.
  - **Not covered by P14, and open:** the word player's own key test reads CONSOL bit 0 and TRIG0 on every sample (`speak.asm:64-71`), and a key stops the word and ends the phrase (`sp_key`). So on a 400/800 with GTIA out each word stops at its first sample: FX10 with P14 gives the round, the screen and the code, not the words. Task 7's checks expect that. Whether to go further (the show bank leaves the words out when a CONSOL probe fails; not checked what a real GTIA's CONSOL bits 4-7 read) is the coordinator's to rule, with Mike's look at step 14.
- **P15. `--nopokey` reads random with `--xe`** (Task 1), as the core does: one empty-read rule for POKEY, PIA, GTIA and ANTIC out (`fault_inject.vhd:782-784`, `:809-815`), and "Like hardware" is random on the 130XE setting (`fault_config.vhd:165-166`). This replaces the plan's earlier "`--nopokey` keeps its rule; D2's N13 decides it".

## Not in this plan

- **D4 (p1):**
  - G12, every failed part signalled each round;
  - the plain show, and both outputs for the dead test's beeps with POKEY good;
  - every line's code and colour in the round;
  - FX8's rule made general (p1 Task 2b);
  - FX12's cure;
  - FX2's gate coming out when `P_PIA` lands (p1 Tasks 2a, 2b);
  - FX10's interim giving way to fs 6f;
  - phase 1's finding codes in fours (G5);
  - `antic-out.flt` with no RAM also says "pokey bad" (no WSYNC, so POKEY's probe fails): a false `BAD` (fs rule T5; `matrix-xl.md:50`, `:363`);
  - `gtia-out.flt` with no RAM on a random bus: one held note, nothing named (G12, fs 6f; `matrix-xl.md:354`).
- **The GHDL whole-core bench** (core repo): its own plan (Base and order).
- **FX4 (closed display lists):** D4 Task 3, and only if open question 6 points there.
- **FX13 (the low-RAM test's state):** deferred in the roadmap; unreachable once FX2 is in.
- **The roadmap's other D3 rows:** P0-7q, M0-06 to M0-45, TR-06, TR-13, TR-17 and TR-18 are not here. The exceptions are M0-06 and M0-25, whose paragraphs Tasks 8 and 11 rewrite anyway. A later D3b plan, or the final review, takes the rest.
- **D2, the fault suite:** only its two models (Task 1). Its guide foreword, "Nothing at all?" (the $F000 chip out or flaky: nothing can report it), stays D2's and D9's.
- **The dead test's pews for an input held** (row 9): N1 (D10).

## Check vocabulary

- **Images:** `...` below is `'diag-cart-8mbit.car'`.
- **Constants (Task 1, in `carttest.py`, imported by `deadtest.py`):**

  | Name | Is |
  |---|---|
  | `XL3` | `['--xl', '--osrom', '@29F133F7']` |
  | `XE3` | `['--xe', '--osrom', '@29F133F7']` |
  | `BUS800` | `['--emptyread', 'noise', '--floatnoise']` |
  | `KEYS4` | `['--kb', '3F:20:0.2,3F:25:0.2,3F:30:0.2,3F:35:0.2']` |

- **Existing helpers:** `said`, `spoken`, `unspoken`, `never`, `ever`, `beeps`, `toggles` and `handed` (`deadtest.py:75-560`); `chipline` and `line` (`tools/mkromid.py:119-124`); `('ev', t0, t1, reg, val, 'min'|'max', n)` and `('out', text, t)` (`carttest.py:591-605`). The registers: AUDF1 $D200, AUDC1 $D201, COLPF2 $D018, COLBK $D01A, CONSOL $D01F.
- **New helpers:**

  | Helper | Is | Task |
  |---|---|---|
  | `writes(t0, t1, n)` | at least n logged register writes from t0 to t1 s | 8 |
  | `notes(t0, t1, want)` | POKEY voice 1's notes in order, each as (Hz from AUDF1 and AUDCTL bit 0 as they are when AUDC1 goes on, seconds from AUDC1 on to off), each within 5% and 2 frames of want's. (Task 13 writes a note's AUDCTL before its AUDC1, so the two agree) | 13 |
  | `sig_notes(code)`, `sig_beeps(code)` | that code's expected notes and `{Hz: count}`, from `build/signals.json` | 14a |

---

## D3: the fixes

### Task 1: The simulator: each machine's empty bus, GTIA not there, port B's pins, timer 4 for a while, the seeds

**Files:**
- Modify `tools/sim.py`:
  - `Atari.__getitem__` (`:641-644` `--nopia` and `--nopokey`; the GTIA page, `:645-660`; the PORTB read, `:701-706`);
  - `__setitem__` (`:797-800`);
  - `os_out()` (`:925-926`), `_ext()` (`:916-923`, the 130XE's bank select), the XEGS game switch (`:770`), and the BASIC and self-test switches: all through one `pins()`;
  - the timer 4 rule (`:725`) for `--pokeyt4until`;
  - the random generators (`:324`, `:350`);
  - the options (`:1530-1534`, `:1663`, `:1706-1708`) and the docstring (`:95-130`).
- Modify `tools/carttest.py`: the constants, after `OSXL` (`:35`); `--seeds N` in its runner.
- Modify `tools/deadtest.py`: `static_bus()`, called from `static()` (`:1890`); the module docstring's `--static` list; `--seeds N`.

**Interfaces:**
- **`--nopia`:** $D300-$D3FF read the machine's own empty bus; writes are kept nowhere.
  - on a 400/800, `self.empty(a)` (`--emptyread`: `addr` reads $D3, as today; `ff`; `noise`);
  - with `--xl`, $FF;
  - with `--xe`, a random byte per read from `boardrand`.
- **`--nopokey` follows the same rule** (P15): with `--xe` a random byte per read (today $FF: `sim.py:644`; `--xe` sets `xl`, `:1654`). Its `--xl` and 400/800 rules stay.
- **`--nogtia`** (new; fs N6, p1's name): $D000-$D0FF read the same bus, and writes there are lost (`fault_inject.vhd:814`, `:926-930` in core). That covers CONSOL, TRIG0-3, the collisions and PAL.
  - The sim's screen still draws; the core blanks it. The help says so.
- **Port B on an XL/XE** (P9): each pin is the latch's bit where DDRB's bit is 1, else 1. One `pins()` feeds the OS, BASIC, self-test, 130XE bank and XEGS game switches. A PORTB read (PBCTL bit 2 set) is the latch where DDRB is 1 and the pin elsewhere. The help says the core's reset values ($FF) are modelled, not a real 6520's (0).
- **`--pokeyt4until SECS`** (new, with `--pokeyt4dead`): timer 4 dead from power-on until SECS, then working. It lets Task 2 prove stage A's own `P_TIMER` (`a-t4early`).
- **`--seed N`, when given,** also reseeds `romrand` with `Random(5 + 104729*N)` and `floatrand` with `Random(11 + 7919*N)`, as `simx.py`'s `SIMSEED` does (`scratchpad/matrix-xl/simx.py`). Not given, they stay at 5 and 11. No existing check uses `--seed` with `--romflaky` or `--floatnoise` (`deadtest.py:1017`, `:1032`), so none changes.
- **`--seeds N`** in `deadtest.py` and `carttest.py` (Global Constraints, "Seed sweeps").
- **The constants:** `XL3`, `XE3`, `BUS800` and `KEYS4` (Check vocabulary).

- [ ] **Step 1: Write `static_bus()`.** Build the machines as `static_pokey()`'s `atari()` does (`deadtest.py:2161`), then check:
  - $D300 read 16 times reads:
    - $D3 on a 400/800 by default;
    - not one value with `emptyread='noise'`;
    - $FF every time with `xl`;
    - not one value with `xe`.
  - **`--nogtia`:**
    - $D01F reads $D0 on a 400/800 by default, and $FF with `xl`;
    - a write to $D01A leaves the model's GTIA register as it was.
  - **`--nopokey`:** $D20A read 16 times reads not one value with `xe`, and $FF every time with `xl`.
  - **Port B** (`xl`):
    - DDRB $00 and the latch $FE: the OS is in;
    - DDRB $FF and the latch $FE: the OS is out;
    - DDRB $55 and the latch $FF: the OS is in;
    - DDRB $0F and the latch $00: PORTB reads $F0;
    - (`xe`) DDRB $00 and the latch $E3: main RAM at $4000 (bit 4 reads 1).
  - **`--pokeyt4until 2`:** IRQST bit 2 never falls before 2 s, and does after.
  - **The seed:** with `--romflaky E000-F000:1`, the first 64 reads of $E000 differ between seeds 1 and 2, and are today's with no seed.
- [ ] **Step 2: Run `python tools/deadtest.py --static`.** Expected: FAIL (the new models aren't there).
- [ ] **Step 3: Implement the models, `--seeds` and the constants.**
- [ ] **Step 4: Run the checks.** Run `--static` (PASS), then `rid-nopia`, `ridx-nopia`, `b-xe` and every check that uses `--nopokey` with `--xe` or `--xegs` (grep the two check tables). Then the suites: `deadtest.py --jobs 12`, `carttest.py --jobs 12`, and `disktest.py` alone.
  - Expected: all PASS.
  - `ridx-nopia` now reads $FF. If it moves, re-measure it against the design's FX6 row: the OS lines, then `PIA BAD` at about 40 s, only C, D and the PIA spoken. Record the old and new windows in the ledger.
  - Report any other check that moves to the coordinator; don't change it.
  - **A cover check, `a-nogtia-noise-s1` .. `-s12`** (`BUS800 + ['--nogtia', '--seed', n]`, RAM good): row 12 says `GTIA BAD` every seed. It answers the design's "Not checked: whether stage A's GTIA check can pass by chance on a random bus" (FX10). A seed that passes is a finding for the coordinator, not a check to loosen. **As built (R45):** row 12 can't be seen on v0.16 (the random START hands over at about 1.85 s), so the checks read stage A's `R_ROMBAD` from the sim's hand-over line: bit 2 set on all 12 seeds. The row-12 form comes with Task 7 (FX10).
  - Mutant: put `--nopia` back to $D3 on `--xl`; `static_bus()` must FAIL.
- [ ] **Step 5: Docs.**
  - dev, "The simulator": the models, `--pokeyt4until`, `--seeds`, and what isn't modelled (P9's reset values).
  - `sim.py`'s docstring.
  - The roadmap's rows FM-N6 and FM-N13: "simulator: built in D3 Task 1"; a new gap row for the port B pin model (P9), built.
  - Commit (only this task's files): `0.16: sim.py: PIA, POKEY and GTIA out read each machine's empty bus; port B's pins by DDRB; timer 4 dead for a while; --seed reseeds the ROM and RAM noise`.

**Model:** Opus.

### Task 2: FX1, a dead timer 4 is a fault (R39 reversed)

**Files:**
- Modify `src/deadtest/chips.asm`: `:135`, after `P_POKEY0 ch_pb`.
- Modify `src/deadtest/ramcode.asm`: the $1700 limit (`:331-333`), the CRC routines to the front behind a `jmp rstart`, the widened `.error` (`:231-233`) (P10).
- Modify `src/deadtest/show.asm`: `spk_loop` and `spk_note` (call P2).
- Modify `tools/deadtest.py`: `spk-t4dead-pass` (`:1007-1009`), `static_speaker` (`:2041`), and a stage A rule in `--static`.

**Interfaces:**
- Stage A sets `R_ROMBAD` bit 3 when POKEY fails any of `P_POKEY0`, the RANDOM and timer 1 check, or `P_TIMER`. `P_TIMER` comes right after `P_POKEY0`; stage A already includes `probe.asm` (`src/deadtest/stagea.asm:191`).
- `spk_loop`, with the RAM passed, sets `R_ROMBAD` bit 3 before its first `ISFAULT` (call P1). So the speaker's screen is always a fault:
  - a red border;
  - doom, POKEY's code (six long, one short) and the closer;
  - never the charge.
- A fresh START still goes on (the PIA is good).

- [ ] **Step 1: Write the checks.**
  - **`'spk-t4dead-fault'`** (replaces `spk-t4dead-pass`): `(..., ['--pokeyt4dead', '--con', 'START:20'], ...)`, expecting:
    - `(4, SPKLINE)`;
    - `ever(r'COLBK \$3[48]', 8)` and `never(r'COLBK \$C[8C]', 20)`;
    - `beeps(0, 12, {263: 2, 185: 1, 331: 6, 669: 1, 221: 1})` (the charge's 392, 527 and 786 Hz then can't pass);
    - `handed(20, 20.5)`.
  - **`'spk-t4dead-fault-xl'`:** the same with `XL3`.
  - **`'a-pokeydead'`** (cover), `(..., ['--pokeydead'], ...)`, expecting:
    - `(4, 'ANTIC OK  GTIA OK  POKEY BAD  PIA OK')` and `(4, 'DEAD TEST -- FAULT')`;
    - `('ev', t0, t1, 0xD200, 96, 'min', 6)` and `('ev', t0, t1, 0xD200, 96, 'max', 6)` over the first round's window (measured);
    - `spoken(['pokey', 'bad'], 20)`;
    - `('out', 'serial: ANTIC OK  GTIA OK  POKEY BAD  PIA OK', 15)`.
  - **`'a-pokeydead-xl'`:** the same with `XL3`.
  - **`'a-t4early'`** (stage A's own `P_TIMER`; Task 1's `--pokeyt4until`): `(..., ['--pokeyt4dead', '--pokeyt4until', T], ...)`, T between stage A's POKEY check and the show bank's probes, measured on the base build from the log (the cartridge's bank switches: stage A's bank, then the console bank, then the show bank). Timer 4 is dead in stage A and runs again by the show's probes, so the show takes the kernel's screen. Expecting:
    - `(4, 'ANTIC OK  GTIA OK  POKEY BAD  PIA OK')` and `(4, 'DEAD TEST -- FAULT')`;
    - `never(r'COLBK \$C[8C]', 20)` (no green flash: no charge).
    - v0.16 has no stage A `P_TIMER`, so it shows `POKEY OK` and the pass: RED.
  - **`'a-t4early-xl'`:** the same with `XL3` (its own T).
  - **`static_speaker` gains two rules:**
    - `spk_note` has no `SPKK` for kinds `T_J1` to `T_J1+3`;
    - the store P1 describes comes before the first `ISFAULT` after `spk_loop`, behind a `RAMOK`, and it is the speaker loop's only store below $A000.
  - **A stage A rule in `--static`:** `chips.asm` has `P_TIMER ch_pb` straight after `P_POKEY0 ch_pb`.
- [ ] **Step 2: Run them.** Expected:
  - FAIL: `spk-t4dead-fault`, `a-t4early`, their `-xl` twins, and `--static` (a green border and the charge; no stage A `P_TIMER`);
  - PASS (cover): `a-pokeydead` and `a-pokeydead-xl`.
- [ ] **Step 3: Implement.**
  - Add `P_TIMER ch_pb` in `chips.asm`.
  - Add the guard in `spk_loop`.
  - Remove the charge's `SPKK` lines and tone blocks (P2). Keep `.if F_J2<>F_RSHORT` (`show.asm:909-911`).
  - Raise `ramcode.asm:331`'s limit to $1700 and its message to B+$500-$1BFF (P10). Move `crcnew` and `crcpg` to the front of the RAM code behind a `jmp rstart`, and widen the `.error` at `:231-233` to the self-test window's code (P10). These are layout only: every image but stage A's banks keeps its md5.
- [ ] **Step 4: Run the new checks and the task's suite.** Expected: all PASS.
  - Record stage A's RAM code bytes (against $1700) and each stage A bank's ROM bytes free.
  - The standalone's md5 is unchanged: it has no speaker loop (`show.asm:19-21`).
  - Mutants: (a) the guard taken out of `spk_loop`: `spk-t4dead-fault` and `--static`'s store rule must FAIL; (b) stage A's `P_TIMER` taken out: `a-t4early` and the stage A rule must FAIL. Record both, then restore.
  - (The guard alone covers a timer 4 dead from power-on: the show's own `P_TIMER` sends it to the speaker loop. Stage A's `P_TIMER` is for a timer 4 that fails early and recovers, and keeps row 12's text true then.)
- [ ] **Step 5: Docs.**
  - dev `:529-531`, `:1812-1814`: timer 4 dead is a fault.
  - guide "With POKEY out" (`:359-362`): drop "the charge on a pass"; the speaker's screen is red, with POKEY's code.
  - more `:1876-1877`; fs branch 6g's expectation; the design's FX1 "As built".
  - `CHANGELOG.md`, 0.16.
  - The ledger: ruling R41.
  - Commit (only this task's files): `0.16: a dead timer 4 is a fault: stage A runs P_TIMER, and the speaker never plays the charge (FX1; R39 reversed)`.

**Model:** Opus.

### Task 3: FX8, the PIA before the machine test in stage A

Waits for approvals 7 and 9. May run after Task 4 (Base and order); then it re-measures stage A's room and `stagea-time`.

**Files:**
- Modify `src/deadtest/ramcode.asm`:
  - `rstart` (`:30-50`);
  - `m800`'s `R_ROMBAD` start (`:85-94`): `R_ROMBAD` is cleared first now, at `rstart`;
  - `mxl`.
- Modify `src/deadtest/chips.asm`: the PIA check (`:171-205`) moves to run first.
- Modify `src/deadtest/stagea.asm`: the strings at `:175-189` gain `s_nchk dta d'NOT CHECKED',$FF` and the `OS` label.
- Modify `tools/deadtest.py`: `c-pia-a0` (`:1094`) and the new checks.

**Interfaces:**
- **Stage A's order:**
  1. `R_ROMBAD` = 0.
  2. The PIA check, as today's, setting bit 4.
  3. With bit 4 set: no `MACHTEST`, and no OS read. Row 9 is `OS        NOT CHECKED`; rows 10 and 11 are blank; bit 0 stays clear.
  4. Otherwise: the machine test and the OS chips, as today.
  5. Then ANTIC, GTIA and POKEY.
- This rule is the same on both machines.
- The serial console sends the rows as shown (`conbank.asm:77-93`).

- [ ] **Step 1: Write the checks.**
  - **`'a-xl-pia-a0'`:** `(..., XL3 + ['--piaa0', '0'], ...)`, expecting:
    - `(4, 'OS        NOT CHECKED')`;
    - `never(r'unknown', 20)` (an inverse word reads lowercase in the sim) and `('out', '!UNKNOWN', 20)` (serial);
    - `spoken(['pia', 'bad'], 25)` and `unspoken(['rom', 'bad'], 25)`;
    - `('ev', t0, t1, 0xD200, 96, 'min', 4)` and `'max', 4` over the first round's window.
  - **`'a-xl-pia-a0h'`** (cover: true before and after): `XL3 + ['--piaa0', '1']`, expecting `never(r'unknown', 20)` and `spoken(['pia', 'bad'], 25)`.
  - **`c-pia-a0`:** add `(4, 'OS        NOT CHECKED')`.
- [ ] **Step 2: Run them.** Expected: FAIL `a-xl-pia-a0` (three `unknown` rows, "rom bad") and `c-pia-a0`; PASS `a-xl-pia-a0h`.
- [ ] **Step 3: Implement the order and the line.**
- [ ] **Step 4: Run the new checks and the task's suite.** Expected: all PASS.
  - Record stage A's free bytes.
  - Mutant: the PIA check moved back after `MACHTEST`; `a-xl-pia-a0` must FAIL.
- [ ] **Step 5: Docs.**
  - guide "The PIA's register selects" (`:544-556`): with the PIA bad the OS rows say `NOT CHECKED`, on both machines; on an XL/XE the select fault no longer shows as an OS fault.
  - dev: stage A's order. The design: FX8 "As built". fs: the PIA rows, "OS not judged through a failed PIA".
  - `CHANGELOG.md`. The ledger: R43.
  - Commit (only this task's files): `0.16: stage A checks the PIA before the machine test; with the PIA bad the OS is not judged (FX8)`.

**Model:** Opus.

### Task 4: FX7, a second pass with CRC-8: `UNSTABLE` with RAM

Decided (Mike, A 3); waits on no approval. Runs after Task 2, before or after Task 3.

**Files:**
- Modify `src/deadtest/ramcode.asm`:
  - the work map (`:13-26`): FX7's bytes at RB+$420-$423, the only free bytes there: `R_CRCS` (RB+$414) is 12 bytes, to $41F, and `chips.asm:9-15` holds RB+$424 to RB+$42A (`R_VTOP` to `R_TRY`). Four are enough for the CRC-8 being made and the three first-pass CRC-8s; if FX7 needs more, they go from RB+$42C (Task 17's `R_PCOL` is RB+$42B);
  - a build check (`.error`, or a `--static` rule over the `.lab`) that no two work labels of `ramcode.asm` and `chips.asm` overlap;
  - `crcpg` (`:199-229`), at the front of the RAM code since Task 2 (P10);
  - a new `crc8pg`, beside it, inside the widened `.error`;
  - `ident` (`:248-283`);
  - the lines.
- Modify `src/deadtest/stagea.asm`: `s_unst dta d'UNSTABLE',$FF`, and a CRC-8 table read from ROM (poly $07, the no-RAM reader's).
- Modify the show bank's phrases: a part letter, then "unstable" (`words.txt`'s `c`, `d`, `e`, `f`, `unstable`).
- Modify `tools/deadtest.py`.

**Interfaces:**
- `crcpg` also makes a CRC-8 of the same bytes. A second read of the chip, `crc8pg`, makes a CRC-8 only.
- **`ident`:** if the two CRC-8s differ, it returns `$FD`, "unstable". This comes before its `R_FLT` "not there" test (design FX7, point 5).
- **A `$FD` row is exactly the no-RAM line** (`src/deadtest/romtext.txt:150`, `:167`, `:194`):
  - `OS $E000   UNSTABLE`, with no CRC;
  - `R_ROMBAD` bit 0 set;
  - spoken as the part's letter, then "unstable".
- **On an XL/XE:** `OS XL/XE   UNSTABLE`, spoken "c unstable" (the chip is part 1).
- Every byte is in the page stage B passed. The bank-2 build's second read stays below $5000 (P10).
- **The cost is about 570 bytes of RAM code, not the design's 180** (the plan review's count: `crc8pg` about 35, the CRC-8 in `crcpg` 15, the 400/800's three second passes about 156, the XL's with the PORTB switch about 160, and an `UNSTABLE` branch in each of the six `LINE` expansions about 30 each). It fits only under P10's $1700. The implementer may write the `UNSTABLE` row as one routine that each `LINE` calls (new code, so not a byte pass on tested code); either way it records the bytes.
- **Chance:** two CRC-8s of random data agree 1 time in 256, so one of 12 fixed seeds shows `unknown` about 4.6% of the time. If a seed fails for that reason, swap the seed and say so in the ledger; don't touch the code. The guide says "almost always" for a chip out on a random bus.

- [ ] **Step 1: Write the checks.** Each expects `DEAD TEST -- FAULT` unless it says otherwise.

  | Check | Args | Expects |
  |---|---|---|
  | `a-romflaky-e` | `['--romflaky', 'E000-F000:1']` | the row exactly `OS $E000   UNSTABLE`; `spoken(['e', 'unstable'], 25)`; `OS $D800   REV A/B, ANY` and `OS $F000   REV B NTSC` named |
  | `a-romflaky-d` | `['--romflaky', 'D800-E000:1']` | the same for $D800 and "d" |
  | `a-xl-romflaky-c` | `XL3 + ['--romflaky', 'C000-D000:1']` | `OS XL/XE   UNSTABLE`; "c unstable" |
  | `a-nochip-e-noise-s1` .. `-s12` | `['--nochip', 'E000', '--emptyread', 'noise', '--seed', str(n)]` | `OS $E000   UNSTABLE` every seed |
  | `a-nochip-e-quiet` | `['--nochip', 'E000']` | `OS $E000   NOT THERE` (cover) |
  | `a-rompoke-e` | `['--rompoke', 'E123=00']` | `OS $E000   unknown` (a steady bad byte: fs rule T5; cover) |
  | `a-unstable-b2page` | `['--stuck', '1:1:0', '--romflaky', 'E000-F000:1']` | `OS $E000   UNSTABLE` (stage A in bank 2's page) |
  | `a-xl-unstable-b2page` | `XL3 + ['--stuck', '1:1:0', '--romflaky', 'C000-D000:1']` | `OS XL/XE   UNSTABLE` |

  `go-noE000` (`deadtest.py:667-671`) must stay green.
- [ ] **Step 2: Run them.** Expected:
  - FAIL: the `UNSTABLE` checks (today `unknown`);
  - PASS: `a-nochip-e-quiet` and `a-rompoke-e`.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Measure the shift.**
  - Measure a good machine's pass hand-over on a 400/800 and on `XL3`, on the base build first, then on this one. The design expects about +0.25 s and +0.5 s. v0.16 hands over at about 17.20 s on the simulator's default 48K 400/800 (`sim.py:1459`, `--ram` 0xC000; `REPORT.md:95`) and 17.72 s on `XL3` (`matrix-xl.md:24`); 17.39 s is the 16K 400/800's.
  - Move only the windows the shift breaks (`show-pass`, `deadtest.py:624-628`, and any `go-*` or `T_*` window), each by the measured amount.
  - Record the old and new values in the ledger. Add `stagea-time` and `stagea-time-xl`: `handed()` in the new windows.
- [ ] **Step 5: Run the task's suite.** Expected: all PASS.
  - Record stage A's RAM code bytes (must be within $1700, P10) and each stage A bank's ROM bytes free (the template and the 256-byte CRC-8 table come out of the 1,411).
  - Mutant: compare the two CRC-8s with the second pass skipped; the `UNSTABLE` checks must FAIL.
- [ ] **Step 6: Docs.**
  - guide, stage A's rows: `UNSTABLE` with RAM, letter for letter as with none ("almost always" for a chip out on a random bus: the CRC-8's 1 in 256). Say that the two methods differ until D7 (design FX7, point 2).
  - dev; the design's FX7 "As built"; more: B-5m, "lives one phase" (fs rule 9).
  - `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: stage A reads each OS chip a second time by CRC-8: UNSTABLE with RAM too (FX7)`.

**Model:** Opus.

### Task 5: FX2, one PIA gate at the hand-over

**Files:**
- Modify `src/deadtest/probe.asm`: the new macro `P_PIAX`.
- Modify `src/deadtest/romid/chips.asm`: `T_PIA` (`:172-236`) uses `P_PIAX`.
- Modify `src/deadtest/main.asm`: `handover` (`:203-212`).
- Modify `src/deadtest/show.asm`: `ho_pia` goes back to `show` (P11).
- Modify `src/deadtest/frame.asm`: the keys row (`:207-222`).
- Modify `src/deadtest/text.txt`: `KEYS PIA`.
- Modify `tools/mkdtext.py`: `DT_KEYS_PIA` joins the `--std` list (`:57`): the standalone never goes on and has 10 bytes free (a line is 44).
- Modify `tools/deadtest.py`: the checks, and `static_handover` (`:1927`).

**Interfaces:**
- **`P_PIAX ok, sel, bad`** (probe.asm) is today's `T_PIA` check:
  - DDRA and DDRB get $55 and $AA, are read back, then swapped;
  - after each $55, `PACTL` (then `PBCTL`) `AND #$2C` must read $28;
  - DDRA and DDRB are kept in X and Y and put back on every way out;
  - **no control register is written**; uses A, X and Y.
  - Three ways out: on through `ok`; a select fault to `sel`; anything else to `bad`.
  - `T_PIA` with it must be byte-identical: `mkrread.py --check`, and the PIA turn bank's md5 against pre-flight.
- **`handover`** opens with `P_PIAX ho_go, ho_pia, ho_pia`; `ho_go` is today's code.
  - `ho_pia` is `jmp show` in the show bank (P11): the probes, then the round from its start.
  - Any other bank assembles `ho_pia` as a switch to the show bank's phase 0 (`XBANK SHOW0`); no bank but the show bank jumps to `handover` (the static check proves it).
  - After FX8 (Task 3) the PIA is the only set bit of `R_ROMBAD` on an XL/XE with a select fault, so the round's code and phrase are the PIA's. Before Task 3 lands, `ho-pia-names` on the A0-at-0 case hears "rom bad" (`skr` speaks the first set bit): it runs on `--piaa0 1` until then.
- **The keys row:** with `RAMOK` and `$0400+$413` bit 4 set, row 22 is `DT_KEYS_PIA`: `NO GO ON (PIA) SELECT=TONES OPTION=FLASH` (P6).
- **Interim until phase 1** (R42): with the PIA bad at the press, nothing goes on, even for a select fault with good RAM.

- [ ] **Step 1: Write the checks.**

  | Check | Args | Expects |
  |---|---|---|
  | `go-nopia-noise-800-{good,bad,none}-s1` .. `-s12` | `BUS800 + ['--nopia', '--seed', n, '--con', 'START:5:10'] + KEYS4`; bad adds `['--stuck', '1:5:0']`, none adds `['--ram', '0']` | `('out', '!hand-over at', 45)` |
  | `go-nopia-noise-xe-...` | the same with `XE3` in place of `BUS800` | the same |
  | `go-nopia-pass-800-s1` .. `-s12`, `go-nopia-pass-xe-...` | RAM good, no key | `('out', '!hand-over at', 60)` |
  | `go-overvolt-800-s1` .. `-s12`, `go-overvolt-xe-...` | `['--nopia', '--nogtia', '--stuck', '0000-10000:4:0', '--romflaky', 'E000-F000:1', '--seed', n]` with `BUS800` or `XE3`; no key | `('out', '!hand-over at', 120)` |
  | `go-xl-pia-a0`, `-a0h`, `-a1`, `-a1h` (as built: dropped, the same runs as `c-pia-*-key-xl`; R50-R52 follow-up) | `XL3 + ['--piaa0' or '--piaa1', '0' or '1', '--kb', '3F:12:0.2']` | `('out', '!hand-over at', 40)` |
  | `keys-pia-bad` | `XL3 + ['--piaa0', '0']` | `never('ANY KEY=GO ON', 20)`; `ever('NO GO ON (PIA)', 20)` |
  | `go-pia-ok` | `['--gtiadead', '--kb', '3F:20:0.2']` | `handed(20, 20.5)`; `(45, FOUND48)` |
  | `go-pia-ok-xl` | `XL3` + the same | `handed`; `(45, 'FOUND: XL/XE')`; `(110, 'TEST 1 PASS')` |
  | `c-pia-a0-key`, `c-pia-a0h-key`, `c-pia-a1-key`, `c-pia-a1h-key`, and `-xl` twins | `c-pia-*`'s args (`c-pia-a0h`: `['--piaa0', '1']`, new) + `['--kb', '3F:12:0.2']` | `('out', '!hand-over at', 40)` |
  | `ho-pia-names` | `XL3 + ['--piaa0', '0', '--kb', '3F:12:0.2']` (`--piaa0 1` until Task 3 is in) | `keys-pia-bad`'s screen after the key (`ever('NO GO ON (PIA)', 40)`); `spoken(['pia', 'bad'], 60)` in the round after the key; `('out', '!hand-over at', 70)` |

  **`static_handover` gains four rules:**
  - every bank's `handover` begins with `P_PIAX`'s first instruction;
  - every `jmp handover` lands on it;
  - only the show bank has a `jmp handover`;
  - no `jmp $BFE0` comes but `ho_go`'s own.
- [ ] **Step 2: Run them.** Expected:
  - FAIL: `go-nopia-noise-*-good` and `-none` (4 of 4 seeds hand over today), `go-overvolt-*` (every seed), `go-xl-pia-*` (at 12.01 s), `keys-pia-bad`, `ho-pia-names`, the `c-pia-*-key` checks and `--static`;
  - PASS (cover): `go-pia-ok` and its `-xl` twin.
- [ ] **Step 3: Implement `P_PIAX`, the gate and the keys row.** (The fail path is P11's; the plan's earlier trial of `rid_go` is dropped: the code settles it.)
- [ ] **Step 4: Record, with no expectation, for open question 7:** the boot disk (`disktest.py`, its own run) with `BUS800 + ['--nopia', '--nogtia']`, and with `XL3` + the same, for 60 s: does it boot, chirp, and what then? (The design's "Not checked: what the boot disk does under `overvolt.flt`", FX2.) Into the ledger.
- [ ] **Step 5: Run the new checks and the task's suite,** with `mkromid.py --check` and `mkrread.py --check`. Expected: all PASS.
  - Mutant: the gate's `sel` exit going on to `ho_go`; `go-xl-pia-a0` must FAIL.
- [ ] **Step 6: Docs.**
  - guide:
    - "The keys on a fault" (`:330-336`): until phase 1, with `PIA BAD` no key goes on, and what row 22 says;
    - "The dead test", near `:251-254`: three `NO RAM` rows on a machine known to have RAM point at the PIA (until phase 1);
    - "The PIA's register selects".
  - dev: `P_PIAX`, the gate.
  - fs: branches 4a (`:197`) and 8e (`:262`), and rule T8 (`:369`), each marked "interim until phase 1: with the PIA bad no press goes on".
  - The design: FX2 "As built".
  - `CHANGELOG.md`. The ledger: R42.
  - Commit (only this task's files): `0.16: the hand-over checks the PIA first: with it bad nothing goes on until phase 1 (FX2)`.

**Model:** Opus implementer; **Fable** reviewer (the subtlest no-RAM change: the MMU's port, and the show round entered again from the gate).

### Task 6: FX11, `WRONG SET` only for a real mixed board

Waits for approval 7.

**Files:**
- Modify `src/deadtest/romid/logic.asm`: `R8WSET` (`:210-221`).
- Modify `tools/mkrread.py` only if a count constant is needed.
- Modify `tools/deadtest.py`.

**Interfaces:**
- **`R8WSET T, O, next`:** A is the other socket's p1, Y is k (an Atari set).
  - When `cmp r8_O_1,y` misses, look A up in `r8_O_1` over the Atari sets: k from 0 to the set count less 1 (the count `R8FIND` uses: `RT_T_SWAP0-RT_T_WSET0`).
  - Found: `WRONG SET`. Not found: line k (`PASS`), and the other socket's own turn names its fault.
  - Registers only. The scan is counted by the set count, and k is put back for the line.
  - **Chance:** the lookup is by p1, a CRC-8, so a flaky or missing chip's random p1 matches some Atari set's about (sets)/256 of the time, and then still says `WRONG SET`. The guide says "almost always" (`PASS`). Not checked: how many Atari sets the table holds (the implementer records it). A seeded check that fails for this reason swaps its seed and says so in the ledger.

- [ ] **Step 1: Write the checks.** Times are measured: E000's turn comes before F000's.

  | Check | Args | Expects |
  |---|---|---|
  | `rid8-nochip-f` | `['--ram', '0', '--nochip', 'E000']` | `line('OS $F000', 'REV B NTSC', 'PASS')`; `never('WRONG SET', 60)` |
  | `rid8-nochip-f-noise` | `+ BUS800` | the same |
  | `rid8-flaky-f` | `['--ram', '0', '--romflaky', 'E000-F000:1']` | the same |
  | `rid8-flaky-e` | `['--ram', '0', '--romflaky', 'F000-10000:1']` | `line('OS $E000', 'REV B NTSC', 'PASS')` |

  `rid8-wset` (`deadtest.py:1205-1208`, a real mixed board), `rid8-nochip` and `rid8-flaky` stay as they are.
- [ ] **Step 2: Run them.** Expected: FAIL (`WRONG SET`).
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new checks and the task's suite,** with both `--check`s. Expected: all PASS.
  - Mutant: the lookup always "found"; `rid8-nochip-f` must FAIL.
- [ ] **Step 5: Docs.**
  - guide `:428`: `WRONG SET` only when the other chip is known to be from another set.
  - dev: the ROM phase. The design: FX11 "As built". `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: no-RAM ROM lines: WRONG SET only when the other socket holds another Atari set's chip (FX11)`.

**Model:** Opus.

### Task 7: FX10, with GTIA bad only a keyboard key goes on (conditional)

**Gate:** Mike's look at `TEST-SCRIPT.txt` step 14 (`gtia-out.flt`) on the 400/800 (open question 5).
- If it went on by itself: build this task.
- If the words came and nothing went on:
  - drop FX10;
  - check `--nogtia` against `fault_inject.vhd:814`, and fix the model if it differs;
  - record it.

**Files:**
- Modify `src/deadtest/framemac.asm`: `ANYKEY` (`:180-194`).
- Modify `src/deadtest/show.asm`: `tick` (its key test, and its OPTION and SELECT reads), `sd_ff`, and `spk_k` (its START and fire read, its "seen up" bit, and its OPTION and SELECT reads at `sq_sl`).
- Modify `src/deadtest/frame.asm`: the keys row.
- Modify `src/deadtest/text.txt`: `KEYS KB`.
- Modify `tools/mkdtext.py`: `DT_KEYS_KB` joins the `--std` list (`:57`).
- Modify `tools/deadtest.py`.

**Interfaces (P14):**
- With `RAMOK` and `$0400+$413` bit 2 (GTIA bad), the kernel show's key test reads SKSTAT only, and OPTION and SELECT come from the sticks only (port A: up and down, as `tick` reads them today), not from CONSOL.
- The speaker loop then never sets Y bit 7, so no START or fire goes on, and its OPTION and SELECT come from the sticks only. The tone loops stay byte- and cycle-identical (`SPK_KEY`).
- `sd_ff`'s START path doesn't go on.
- Row 22 is `DT_KEYS_KB`: `KEY=GO ON  SELECT=TONES  OPTION=FLASH` (the sticks' up and down still work as OPTION and SELECT; the guide says so).

- [ ] **Step 1: Write the checks.**

  | Check | Args | Expects |
  |---|---|---|
  | `go-gtiaout-noise-800-s1` .. `-s12`, `-xe-...` | `BUS800` or `XE3`, `+ ['--nogtia', '--seed', n]`; no key | `('out', '!hand-over at', 30)` |
  | `go-gtiaout-key` | `['--nogtia', '--kb', '3F:20:0.2']` (the 400/800's default bus: CONSOL reads $D0) | `handed(20, 20.5)`. **RED on v0.16:** CONSOL bit 0 reads START down for ever, so no release is seen and nothing goes on (the plan review's scratch model: every screen `(ANTIC DMA off)`, AUDF1 written once) |
  | `go-gtiaout-800-round`, `-noise-s1..3` | `['--nogtia']`, and `BUS800 + ['--nogtia', '--seed', n]`; no key | `('out', '!hand-over at', 40)`; GTIA's code on POKEY in the first round (its long and short notes' AUDF1 counts, `'min'` and `'max'`, window measured, as `a-pokeydead`'s are); `spoken(['gtia'], 40)` (the phrase starts; the words are cut by the word player's key test: P14's open item). RED on v0.16 (the round restarts every frame) |
  | `go-gtiaout-xl` | `XL3 + ['--nogtia']` | `spoken(['gtia', 'bad'], 40)` (cover: the $FF bus) |

- [ ] **Step 2: Run them.** Expected: FAIL `go-gtiaout-noise-*` (it goes on at about 2 s), `go-gtiaout-key` and `go-gtiaout-800-round*`; PASS `go-gtiaout-xl` (cover).
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new checks and the task's suite.** Expected: all PASS.
  - Mutant: SKSTAT's branch taken away; `go-gtiaout-key` must FAIL.
- [ ] **Step 5: Docs.**
  - guide `:330-336`: with `GTIA BAD`, a keyboard key only; SELECT and OPTION by the stick. With GTIA out on a 400/800 the beep code names it and the words are cut short (unless the coordinator's ruling on P14's open item changes that).
  - dev: the keys with GTIA bad (`ANYKEY`, `tick`, `spk_k`).
  - fs 6f: FX10's interim. The design: FX10 "As built". `CHANGELOG.md`.
  - If Task 7 lands after Task 11 (Base and order): its short checkpoint, and M9 to Mike.
  - Commit (only this task's files): `0.16: with GTIA bad only a keyboard key goes on (FX10)`.

**Model:** Opus.

### Task 8: FX3, the suite's frame waits counted

**Files:**
- Modify `src/system/common.asm`: `vsync` (`:134-142`).
- Modify `src/common/vars.asm`: `NOCLK`, cleared at the suite's entry (`src/common/boot.asm`).
- Count the other bare VCOUNT waits, each with a comment:
  - `src/tape2/main.asm:610-613`, `:1277`, `:1306-1309`;
  - `src/system/t_gtia.asm:87`, `:102`, `:123`;
  - `src/system/t_gtia2.asm:116`, `:133`;
  - `src/rommap/main.asm:323-327` (`dmaon`: it gets out for VCOUNT stuck at 0 or 200, and loops for ever for values 4 to below `VBLVC`). Its image changes, so `rommaptest.py` runs.
- Modify `t_kb.asm`, `t_con.asm`, `t_joy.asm` and `t_pad.asm` (the result lines: they fail with `NOCLK`), and, where the image has room, the system texts (`NO FRAME CLOCK`, P12).
- Modify `tools/carttest.py` (`writes()`) and `tools/deadtest.py` (the checks and `static_suite_vcount()`).

**Interfaces:**
- `vsync` keeps its name, its caller contract and its registers.
  - It makes at most 256 tries of two WSYNC lines on each side, as the dead test's `WAITVC` does (`framemac.asm:43-60`).
  - When a side runs out, it sets `NOCLK` = 1 and returns.
- A test that times by frames (tests 2-5, and `cart/hello.asm:105`'s wait) with `NOCLK` set:
  - fails, with its fault sound;
  - never waits for ever;
  - says `NO FRAME CLOCK` on its result line where the picture is up and the image has room (P12). With VCOUNT stuck at 0 or 200 there is no picture (`DISPOK` 0), so what the user gets is the sound: each frame-timed test's fault sound, and a fault at the end. Keys are still answered.
- **Test 7's waits are raster-timed** (an exact VCOUNT value, then the bands cut with WSYNC: `t_gtia.asm:87-89`), so `vsync`'s scheme would move where in the line the match is seen. Keep the bare poll and put a two-byte count around it (X and Y: free at each site, which loads them after the wait; the implementer confirms all five), about 64K tries, no WSYNC: the match moves by at most a few cycles and the next WSYNC takes it up. Test 7 is skipped with `DISPOK` 0 (`t_gtia.asm:35-37`), so with VCOUNT stuck these waits are never met; the count is for the "every wait is counted" rule and odd VCOUNT faults. No check runs test 7: "test 7's bands unchanged on a good machine" goes on Mike's D3 list (test 7 is his).
- Each RAM image carries this where it fits; `build.py` prints the images that don't.

- [ ] **Step 1: Write the checks** (P3).
  - **`'vc-stuck0'`:** `(..., ['--vcountstuck', '0', '--kb', '3F:25:0.2', '--con', 'START:100,START:110,START:120'], ...)`, expecting:
    - `handed(25, 25.5)`;
    - the suite's sound after 100 s: doom on POKEY (`('ev', 100, 125, 0xD200, <doom's first AUDF>, 'min', 1)`) and the speaker's beeps (`beeps(100, 125, ...)`, counts measured): the frame-timed tests failing and the final result, not a hang in `vsync`;
    - `NOCLK` = 1 at the end, read with `--bss` and `--peek` as `rom-8k-crc8` reads BSS (`carttest.py:529`; its offset from the build's `.lab`).
  - **`'vc-stuck200'`:** the same with 200. Add `-xl` twins of both.
  - **`'vc-top110'`** (where the build prints that the image has the text): `['--vcounttop', '110', '--kb', '3F:25:0.2']` plus the keys that reach a frame-timed test (measured): the dead test calls ANTIC bad and the key goes on; the suite has its picture (in a scratch run in the plan review v0.16 showed `FOUND: 400/800  RAM 48K`, the summary and test 1 there); then `NO FRAME CLOCK` on that test's result line. RED on v0.16: `vsync`'s `cmp #124` never passes (where it stops: not checked; the implementer records it).
  - **`static_suite_vcount()`** (in `--static`): no backward-branch loop in `src/system`, `src/common`, `src/tape2`, `src/cart` or `src/rommap` reads VCOUNT without a counter decremented in the same loop.
- [ ] **Step 2: Run them.** Expected: FAIL. On v0.16 the suite keeps writing until about 95.8 s (test 1's cartridge check), then sits in `vsync` ($B67D stuck at 0, $B684 at 200): no write in 110-125 s.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new checks and the task's suite,** `rommaptest.py`, and `disktest.py` alone. Expected: all PASS.
  - Mutant: `vsync`'s count taken out; `vc-stuck0` must FAIL.
- [ ] **Step 5: Docs.**
  - guide `:288-291`, `:449-450`: with VCOUNT stuck, the picture can be junk in mixed modes; after a key the suite runs blind, with no picture: each test that needs frames fails with its sound, and the result is a fault (`NO FRAME CLOCK` shows only where there is a picture). Add M0-06's clause in the same paragraph: the 8K standalone still stops at its first screen.
  - dev; the design: FX3 "As built"; the roadmap: a new gap row for the suite's counted waits.
  - `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the suite's frame waits are counted: with VCOUNT stuck the frame-timed tests fail with their sound, and it never hangs (FX3)`.

**Model:** Opus.

### Task 9: FX9, the suite's PIA check before its machine line; test 1 checks port B as a live port

Waits for approval 7. (`piachk` itself may come from Task 10, if it runs first.)

**Files:**
- Create `src/common/piachk.asm` (unless Task 10 made it).
- Modify `src/common/boot.asm`: `jsr piachk` just before `jsr detect` (`:391`), in every format. The stack is proved there (`lr_pass`, `:325`), BSS is cleared (`:110-114`), and `:335-337` has set port B's bit 1. Not before the cartridge's `MACHTEST` (`:39-70`): that block is `.ifdef ROM` only, has no stack (`:13`, `:48`), and runs before BSS is cleared, so a result kept there is lost; and the tapes and disks have no `MACHTEST` (their machine is `detect`'s, which reads DDRB: `display.asm:14-24`). On the cartridge FX2 blocks every hand-over with the PIA bad, so the cartridge's `MACHTEST` stays as it is.
- Modify `src/common/vars.asm`: `PIABAD`.
- Modify the `FOUND:` line's printer (`detect`'s caller), and the RAM size probe after it (`boot.asm:392` on: no PORTB write with `PIABAD`).
- Modify the bank 4 test (`src/common/xlram.asm:46-49`, `:105-108`) and the summary's bank 4 row (`src/tape1/stage2.asm:691`).
- Modify `src/system/t_rom.asm`: the PORTB writes at `:406-414`, `:645-681`, `:887-910`, `:952-999` and `:1063-1082`.
- Modify `tools/build.py`: print, per image, whether `PIACHK` is in.
- Modify `tools/carttest.py`, and `tools/deadtest.py --static` (the call site rule).

**Interfaces:**
- **`piachk`** (`jsr`): uses A, X and Y. Carry clear: the PIA answers as a PIA; carry set: bad.
  - **First, reads only** (P13): PACTL `AND #$3F` and PBCTL `AND #$3F` must both read $3C. If not: carry set, and nothing written.
  - Then it selects the direction registers ($38), runs `P_PIAX`'s order of writes and reads, puts DDRA and DDRB back, and selects the ports ($3C).
  - **Precondition: port B's latch is $FF** (so no DDRB value can move the MMU). At `boot.asm:391` it is on the cartridge (`:52`, `:335-337`); on a tape or disk it is the OS's value with bit 1 set by `:335-337`: the implementer reads it there in the simulator on XL OS rev 2 and rev 3 and records it (and asks the coordinator if it isn't $FF). Each call site has a comment that says so.
- **At boot:** `PIABAD` = `piachk`'s carry.
  - With `PIABAD` set, the machine line is `FOUND: ? (PIA BAD)  RAM nnK ...` (P6), never a guess.
  - The RAM size probe then makes no PORTB write (no RAM under the OS, no extended banks), and sizes main RAM by what answers.
- **Test 1** (P13: never a compare with the value just written):
  - With `PIABAD`, its OS lines say `NOT CHECKED (PIA)`, add no OS item, and the result is "not complete".
  - Before each PORTB switch, the bits it changes must read their known values (PORTB `AND #$81` = $81 before the self-test switch; bit 0 = 1 before the OS-out switch); after it, the changed bit must read its new value. A switch that fails either makes the part behind it `NOT CHECKED (PIA)`, never an OS fail.
- **The bank 4 test** follows the same rule; its summary row then says `7 BANK 4 $C000-$FFFF      NOT CHECKED` (P6), never `NOT FOUND`.
- Each RAM image carries this where about 60-80 bytes fit; `build.py` prints which.

- [ ] **Step 1: Write the checks** (`carttest.py`).

  | Check | Image, args | Expects |
  |---|---|---|
  | `t1-xl-pia-a1h-30` | cart, `XL3 + ['--piaa1', '1', '--piaaat', '30']` | `(120, '!OS XL/XE   unknown')`; `(120, '!TEST 1 fail')`; `(120, 'NOT CHECKED (PIA)')`; `(120, '!7 BANK 4 $C000-$FFFF  NOT FOUND')` (the summary as v0.16 spaces it: the implementer copies its exact spacing); the bank 4 row's `NOT CHECKED` |
  | `t1-xl-30-none` | cart, `XL3` | `(120, 'TEST 1 PASS')`; the bank 4 row `PASS` (cover) |
  | `found-xl-pia-a0` | `diag-32k-xl-xe.cas`, `XL3 + ['--piaa0', '0']` | `(60, 'FOUND: ? (PIA BAD)')`; `(60, '!FOUND: 400/800')` |
  | `found-800-pia-a0` | `diag-32k-xl-xe.cas`, `['--piaa0', '0']` (a 48K 400/800) | `(60, 'FOUND: ? (PIA BAD)')` |
  | `found-xl-good` | `diag-32k-xl-xe.cas`, `XL3` | `(60, 'FOUND: XL/XE')` (cover) |
  | `found-800-good` | `diag-32k-xl-xe.cas`, no fault | `(60, 'FOUND: 400/800')` (cover) |

  **If the tape can't load with A0 at 0** (the OS's cassette boot uses the PIA): use the boot disk in `disktest.py` for `found-*-pia-a0`. If that doesn't run either, a static check proves that every image calls `piachk` just before `jsr detect`; record it in the ledger. (The plan's earlier second fallback, the cart with `--piaaat` between the hand-over and the suite's boot, is dropped: the window is a few ms.)
  - **`--static`:** in every image's listing, `jsr piachk` comes just before `jsr detect`.
- [ ] **Step 2: Run them.** Expected: FAIL `t1-xl-pia-a1h-30` (`7 BANK 4 ... NOT FOUND`, `OS XL/XE unknown`, `TEST 1 fail, ITEMS 3`), `found-xl-pia-a0` (`FOUND: 400/800  RAM 48K`), `found-800-pia-a0` and `--static`.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new checks and the task's suite,** and `disktest.py` alone. Expected: all PASS.
  - Mutant: the live-port check before the switch taken out (test 1's and bank 4's); `t1-xl-pia-a1h-30` must FAIL on both lines.
- [ ] **Step 5: Docs.**
  - guide: test 1's `NOT CHECKED (PIA)`; the bank 4 row; the `FOUND:` line; the images without the check (from `build.py`'s print).
  - dev: boot, `piachk` (its reads first, P13). The design: FX9 "As built". `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the suite checks the PIA before its machine line, and test 1 checks port B as a live port (FX9)`.

**Model:** Opus.

### Task 10: FX5, the cartridge's suite runs the quick chip probes again

Depends on Task 8 only. If Task 9 isn't in yet, this task makes `src/common/piachk.asm` exactly as Task 9's Interfaces say (P13's reads first included), and Task 9 then uses it. Its PIA checks here are `ho-xl-piaa0h`, `ho-piaa0h-800` and `ho-pia-a1*-30`.

**Files:**
- Create `src/common/chipchk.asm`, for the 8 Mbit's bank-0 RAM program only (the define `build.py`'s `cart8m-ram` build sets). It includes `../deadtest/probe.asm` and uses `piachk`.
  - **Not `vsync`:** bank 0 has none (`build/cart8m-ram.lab` has `ENTRY`, `DETECT`, `REPORT`, no `VSYNC`; it is in the system banks, `cart8m-sysa.lab` $B67A, `cart8m-sysb.lab` $B39E). `chipchk` has its own counted frame wait, as stage A's `FRAMES` (`stagea.asm:122-141`).
  - **Room:** bank 0 has 837 bytes before its font at $BC00 (and 216 after, to `IMGEND` $BE28). The plan review's count for FX5 and FX9's part there is about 650-700. The task records the bytes used; if they don't fit, `chipchk` goes to a bank of its own (cartridge banks are free), and the bank-number rule applies.
- Modify `src/tape1/stage2.asm`: the summary (`:540-570`), and the final result.
- Modify `src/common/report.asm` if the chip's code needs an entry point.
- Modify `tools/deadtest.py` (P3).

**Interfaces:**
- **`chipchk`** (`jsr`) returns A with `R_ROMBAD`'s bits:
  - 2, ANTIC: VCOUNT's top, by stage A's rule;
  - 4, GTIA: player 0's collision, by stage A's rule (`chips.asm:100-120`); skipped (not `BAD`) with `DISPOK` 0 or ANTIC bad, as stage A skips it with ANTIC bad (`chips.asm:62-65`);
  - 8, POKEY: `P_POKEY0`, RANDOM changing, timer 1, and `P_TIMER`;
  - 16, the PIA: `piachk`.
  It runs after the RAM test's last bank and before the summary. Every probe and every wait is counted.
- **IRQEN:** `P_TIMER` leaves IRQEN 0 (`probe.asm:117`, `:126-128`); the suite arms IRQEN $40 for the S-skip key (`boot.asm:19-21`). `chipchk` puts IRQEN and AUDCTL back as the suite had them; the implementer checks what the summary and the tests after it need (not checked by the reviews).
- **With A ≠ 0:**
  - the summary's last line is `RAM PASSED  <parts> BAD`, with the parts in the tree's order (`RAM PASSED  POKEY PIA BAD`), never `ALL PASSED`;
  - the border is red;
  - the sound is doom, then the first part's code as the dead test plays it in v0.16 (PIA 4 long 1 short, POKEY 6+1, ANTIC and GTIA 7+1, at the ROM test's tones), then the closer;
  - never the charge, and never the notice;
  - the final result is a fault.
- The RAM formats keep what they have; the guide says so.

- [ ] **Step 1: Write the checks.** A key or START at 20 s; `T` is the summary's time, measured on the build; expect up to 70 s.
  - **The chip checks:**

    | Check | Args |
    |---|---|
    | `ho-gtiadead` | `['--gtiadead', '--kb', '3F:20:0.2']` |
    | `ho-vctop128` | `['--vcounttop', '128', '--kb', ...]` |
    | `ho-pokeydead` | `['--pokeydead', '--kb', ...]` |
    | `ho-nopokey` | `['--nopokey', '--con', 'START:20']` |
    | `ho-t4dead` | `['--pokeyt4dead', '--con', 'START:20']` |
    | `ho-xl-piaa0h` | `XL3 + ['--piaa0', '1', '--piaaat', '20']`, no key (P4) |
    | `ho-piaa0h-800` | `['--piaa0', '1', '--piaaat', '20']`, no key (the 400/800's twin) |
    | `ho-pia-a1-30`, `ho-pia-a1h-30` | `['--piaa1', '0' or '1', '--piaaat', '30']`, no key: Mike's "two faults went undetected", menu codes 22 and 23 (`REPORT.md:90-101`). The fault starts in the suite's RAM test, before the summary (about 40 s on the 48K default) |

    Add `-xl` twins of the first five and of `ho-pia-a1-30` and `ho-pia-a1h-30`; `ho-nopokey-noise-s1` .. `-s6` (`BUS800 + ['--nopokey', '--seed', n, '--con', 'START:20']`); and `ho-nopokey-xe-s1` .. `-s6` (`XE3` in place of `BUS800`: P15).
  - **For `ho-pia-a1*-30`:** measure the windows on the build; pin `RAM PASSED  PIA BAD`, or record in the ledger why not. `ho-pia-a1-30-xl` is the one where `piachk`'s reads-first rule (P13) matters: with A1 at 0 a PBCTL write would switch the MMU; it must end with `FOUND: XL/XE` still right and test 1 still `TEST 1 PASS` (port B itself answers with A1 at 0: only the control registers are lost, `REPORT.md:96`). Not checked: when the summary comes on a 16K 400/800 (it may come before 30 s).
  - **Each expects:**
    - `(70, '!ALL PASSED')`;
    - `(70, 'RAM PASSED  GTIA BAD')`, or the part named;
    - `('ev', T, 70, 0xD01A, 0x34, 'min', 1)`;
    - the part's code: AUDF1 = 96 written its count of times after `T` ('min' and 'max'), or, with POKEY out, `beeps(T, T+12, {...})` on the speaker;
    - `('ev', T, 70, 0xD200, 81, 'max', 0)` (the charge's first note never).
  - **`ho-none` and `ho-none-xl`** (no fault; the pass hands over by itself): `ALL PASSED` and the charge, as today (cover).
- [ ] **Step 2: Run them.** Expected: FAIL every chip check (`ALL PASSED`, and the charge at about 39.9 s); PASS `ho-none` and `ho-none-xl`.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new checks and the task's suite.** Expected: all PASS.
  - Record bank 0's bytes free (or `chipchk`'s own bank).
  - Mutant: `chipchk` returning 0; every chip check must FAIL.
- [ ] **Step 5: Docs.**
  - guide: the suite's summary and "The beep code". A chip the dead test called bad is a fault in the suite too, on the cartridge only; the RAM formats keep what they have.
  - dev: `chipchk`. The design: FX5 "As built". fs: the after-hand-over rows (6g and the others it names).
  - `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the cartridge's suite runs the dead test's quick chip probes again: never ALL PASSED with a bad chip (FX5)`.

**Model:** Opus.

### Task 11: D3's words: FX12, FX6's diag side, the guide's hand fixes, the rows

Depends on Tasks 2, 4, 5, 8 and 10, and on every other D3 task built or dropped (Base and order: a task still waiting lands later with its own docs and a short checkpoint).

**Files:**
- `docs/USER-GUIDE.md`, `docs/DEVELOPMENT.md`, `README.md` (`:147`, R40), `CHANGELOG.md`.
- `tools/deadtest.py`: the A1 comment (`:1040-1058`) and one check.
- tree, more and fs designs; p1; the roadmap; ledger0; `docs/design/atari-rom-sockets.md`.

**Interfaces:** none (words).

- [ ] **Step 1: Write the check** `'rid-pia-a1-noram'`: `(..., ['--ram', '0', '--piaa1', '0'], [said(chipline('PIA', 'BAD: REGISTER SELECT'), ['pia', 'bad'], 50)])`, with an `-xl` twin by 56 s.
  - Run them. Expected: PASS on v0.16 (they prove the new words, not a fix).
- [ ] **Step 2: FX12.** The PIA's line comes once with no RAM (41 s on a 400/800, 47 s on an XL/XE); then the next round stops (a static screen, one doom note, no words) until phase 1. Write that into:
  - guide `:544-556`, with M0-25's "results land in the PIA's control registers" (`:472-473`) made the pin-at-1 case only;
  - `deadtest.py:1040-1058`'s comment.
- [ ] **Step 3: The guide's hand fixes, describing what the D3 build does.** The signal steps change them later.
  - M1 (`:779-781`): the suite beeps on the console speaker too, at one pitch.
  - M2 (`:794-795`): the ROM test's short beeps count the failed item's number.
  - M3 (`:804`): the final result as it plays today.
  - M4 (`:751`, `:773-781`): the per-bank pass beep is listed.
  - M5 (`:812-815`): a bad image checksum is doom, one long, the closer.
  - M6 (`:766`, `:771`): say which colours come with a sound.
  - M7 (`:319-320`): the dead test's code table, as built.
  - M8: a new note after the code table: which faults are beeped and spoken in a round, and in what order.
  - M13 (`:787-789`): the pass flashes: the first round 2 s after the charge, then every 5 s.
  - The PIA-missing paragraph (`:462-467`): "The PIA's own line is still spoken" holds only on a quiet or $FF bus. On a 400/800's random bus with no RAM the PIA is never named (`matrix-xl.md:66`, the matrix's bug 10).
  - And the revision's rows: `:288-291` (if Task 8 didn't); `:330-336`, all three clauses: with `ANTIC BAD` a key still goes on (Mike's A 4), with `PIA BAD` none until phase 1 (Task 5), with `GTIA BAD` a keyboard key only (Task 7); and `:428` (if Task 6 didn't).
- [ ] **Step 4: FX6's diag side.** dev "The MiSTer fault core" (`docs/DEVELOPMENT.md:2093`) only, per machine, as C1's rows say. Not the guide: Mike's docs rule keeps MiSTer material out of the user docs (memory `mike-test-hardware`, 2026-11-17); the guide gets only Task 20's link to the picture page (Mike's answer 17).
- [ ] **Step 5: The rows elsewhere.**
  - tree goal 1 (`:97`): "with RAM, good results are shown, not spoken".
  - more `:1876-1877` (if Task 2 didn't).
  - more's "The sound": phase 1's finding codes in fours (G5; Mike's answer 16: "same 4 is consistent"). Twelve is three groups of four; nine is 4+4+1. And its sound steps become "always both" (design, "Both outputs at once"; doc changes table, the more design's row).
  - fs: branches 4d and 6h, if their expectations moved; rule T2 as the design's doc table gives it.
  - p1:
    - Task 4 (`:633-638`): no charge under the speaker's line;
    - Task 4: one code per failed part;
    - Task 2b: FX8's rule made general, and `P_PIA` replaces FX2's `P_PIAX` gate;
    - Task 2b: FX12's round (`rid-pia-a1-round`);
    - the design's phase 1 additions ("Loop the other chip tests after a fault", points 2 and 3): each no-RAM line gains its row 20-29 code and its part colour; G9 holds (with RAM, good lines shown and sent, not spoken);
    - the phase 1 checks the design names: `plain-nopokey-ram`, `round-two-chips`, `nopia-noise-round` (p1 has `plain-nopokey-noram` and `pia-a1-power` already).
  - The roadmap's gap table: new rows for the suite's counted waits (FX3, built), closed display lists (FX4, D4), the suite's chip probes (FX5, built), the suite's PIA check (FX9, built), the low-RAM test's state (FX13, deferred), ANTIC's fetches in the simulator, and the signals file.
  - ledger0, after R40: "R39 is reversed by R41; FX2's interim rule is R42; FX8's is R43: see `.superpowers/sdd/2026-11-30-d3-fixes-and-signals/progress.md`".
  - README `:147`: drop `carts/` from the ROM map's path (R40).
  - The sources list: core's public repo, https://github.com/grimmaceil/A8-Mister-Fault-Test-Core, cited for the FX rows.
- [ ] **Step 6: Grep.** Search the guide, the README, dev and the designs for "the charge on a pass", "rows out of place", "never comes" and "boot0.rom". Every hit is fixed or is history.
  - Commit (only this task's files): `docs: D3: the guide's beep code and colours as built, FX12's PIA A1 words, FX6's diag side, the plans' and designs' rows`.

**Model:** Opus.

### Task 12: D3 checkpoint: suites, deploy, Mike's D3 list

- [ ] **Step 1: `python tools/build.py`.** Expected: `deployed ...` lines for the 8 Mbit and every image Tasks 8-10 changed.
- [ ] **Step 2: `python tools/allsuites.py`** (a Haiku agent). Expected: `10 of 10 suites PASS`. Record the count.
- [ ] **Step 3: A whole-D3 review** (Opus) on base..HEAD. Fix its findings as fix rounds of the owning task.
- [ ] **Step 4: Mike's D3 list**, written into the ledger and `docs/ROADMAP.md` "Next". It is the MiSTer half of Task 20's list (items M1-M12 and M14, test 7's bands: Task 8 counted its waits, and test 7 is his), set up for the machine open question 1's answer gives; M13 (the kit's README to copy) if C1 is in; plus R1, and R2 with v0.16's words (`OK`: `PASS` comes in Task 18), on his 800 and 800XL. R3 and R4 wait for Task 20.
- [ ] **Step 5: Update the memory notes** `project-status` and `next-session`.
  - Commit (only this task's files): `docs: roadmap: D3 built; what Mike checks on the MiSTer and his 800 and 800XL`.

**Model:** the coordinator; Haiku for the suites.

---

## The signals

### Task 13: The table data: the closer, the quiet after doom, the pass beep, the notice

**Files:**
- Modify `src/common/report.asm` (`tt_*`, `:44-60`):
  - the closer (kind 2) at 74 units (1.2 s);
  - doom's last gap (kind 10) at 86 units (1.4 s);
  - the per-bank pass beep (kind 7): `F_J3`, 12 units, gap 12;
  - three new kinds for the notice: `F_J1` (523 Hz) at 37, 12 and 37 units, with gaps 12, 12 and 86.
- Modify `src/common/defs.asm` (the kinds' numbers) and `src/common/hw.asm`:
  - `F_ENDQ = 35`, the closer at 15 kHz;
  - `F_ENDS = 149`, the speaker's closer;
  - the unused siren pitches `F_SIRH` and `F_SIRL` (`:81-82`, M12) go: nothing reads them.
- Modify the "not complete" call sites. They play the start-up chirp today; grep its callers where the result is partial, e.g. `src/system/common.asm` `partial`. They play the notice instead; the chirp stays "alive".
- Modify `src/deadtest/show.asm`: `sk_*`; `TIMERX` with a per-kind AUDCTL table `sk_ctl`; the note's start (`skret`'s `sta AUDF1` / `sta AUDC1`); `spk_note`; `sp_gq`; `spk_sil` in half units. (By label: P2.)
- Modify `tools/carttest.py` (`notes()`) and the `beep-*`, `spk-*` and suite sound checks.

**Interfaces (P5):**
- **The dead test's POKEY tune:**
  - `sk_ctl,x` is $08 for every kind but the closer, which is $09 (15 kHz). The closer's AUDF is 35 (218 Hz); its length is in scan lines (74 x 256).
  - Every gap is timed with AUDCTL $09, in scan lines (units x 256; voice 1 is silent then).
  - **A note's AUDCTL is written before its AUDC1.** Today the note's `sta AUDF1` and `sta AUDC1` come before `TIMERX` writes AUDCTL (`show.asm:376-387`), so after a 15 kHz gap each note would start at a quarter of its pitch for a few dozen cycles: not heard, but `notes()` would read it. So `sk_ctl,x` goes to AUDCTL ahead of the note's `sta AUDF1`.
- **The speaker loop:** the closer at `F_ENDS` (213 Hz: 256 periods = 1.2 s), and quiet counted in half units of 128 lines.
- **The standalone** keeps v0.16's tables and `TIMERX` (`.ifdef STANDALONE`; its md5 is unchanged).
- **The 8K tapes** take the table bytes if they still fit; `build.py` prints which don't.
- No position is added.

- [ ] **Step 1: Write `notes()` and the checks.**

  | Check | Image, args | Expects |
  |---|---|---|
  | `beep-closer`, `-xl` | dead test, `['--stuck', '2:5:0']` | `notes()` over the first round: doom, two long, five short, then the closer `(218, 1.2)` |
  | `beep-doomgap` | the same | 1.4 s (±2 frames) of quiet from doom's last note to the first long |
  | `spk-closer`, `-xl` | `['--stuck', '2:5:0', '--nopokey']` | `beeps(0, 14, {262: 2, 185: 1, 438: 2, 888: 5, 213: 1})` |
  | `rep-passbeep`, `-xl` | `diag-32k-xl-xe.cas`, a good 48K 800 | after the charge, the per-bank beeps at 780 Hz for 0.2 s; none at 438 Hz |
  | `rep-notice` | `t1-skip`'s image and args | `(523, 0.6), (523, 0.2), (523, 0.6)` after the result; no chirp sweep then |
  | `rep-closer`, `-xl` | `diag-32k-xl-xe.cas`, `--stuck 3:5:0` (bank 3, as the 32K tape's RAM-fault checks keep to: `carttest.py:308`, `:328`) | the suite's closer at 1.2 s |

  Rewrite the existing checks that pin v0.16's lengths (the `beep-*` and `spk-*` checks, `spk-nopokey-b2d4`'s 220 Hz) to the new values.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new checks and the task's suite,** and `disktest.py` alone. Expected: all PASS; the standalone's md5 unchanged.
  - Mutant: `sk_ctl` all $08; `beep-closer` must FAIL (the count runs out at 1.02 s).
- [ ] **Step 5: Docs.**
  - guide "The beep code" (by hand; Task 14b generates it): the closer, the quiet after doom, the pass beep, the notice.
  - dev: `report.asm`, `TIMERX`, the speaker.
  - The design's "As built" (P5). `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: signals: the closer 1.2 s, 1.4 s of quiet after doom, a short high pass beep, the notice for "not complete"`.

**Model:** Opus.

### Task 14a: One file for the signals (G11): the file, its generator, the tables

The task was split in two by the coverage review (too much for one implementer). Task 14a makes the tables from the file with every image md5-identical; Task 14b adds the guide's markers, the G2 and position rules, and the alternates. The Interfaces below are both tasks'.

**Files (14a):**
- Create `src/common/signals.txt` and `tools/mksignals.py` (`--asm`, `--json`).
- Modify `tools/build.py`: it runs `mksignals` first.
- Modify `src/common/report.asm` and `src/deadtest/show.asm`: their tables come from `build/signals.asm`.
- Modify `tools/carttest.py` (`sig_notes`, `sig_beeps`).

**Files (14b):**
- Modify `tools/mksignals.py` (`--guide`, `--g2`, `--positions`, `--signals v16`, `--signal NAME=v16`) and `tools/build.py` (`--signals v16`; `--signal NAME=v16`, repeatable; the guide check; the alternates' rot check).
- Modify `docs/USER-GUIDE.md`: markers around the colour table (`:743-767`), the beep code table (`:769-817`) and the dead test's code table (`:319-320`).
- Modify `tools/deadtest.py` (`--static`: G2 and the positions).

**Interfaces (P7):**
- **`signals.txt`:** text, `#` comments, and five sections, one row each:
  - `[elements]`: name, POKEY Hz, clock, AUDF, speaker Hz, length s, flash colour;
  - `[gaps]`: g1 0.2, g3 0.6, g7 1.4;
  - `[codes]`: id (the design's rows 1-14 and 20-32), meaning, shape (e.g. `doom g7 marker where=4 g7 what=1 g7 closer`), status colour, part, phrase, screen text, serial text, images;
  - `[colours]`: name, value, RGB, brightness;
  - `[alternates]`: name, what it replaces, v0.16's value. The design names nine: `closer.v16`, `doomgap.v16`, `passbeep.v16`, `notcomplete.v16`, `bank1noram.v16`, `final.v16`, `chipcodes.v16`, `grouping.v16`, `colours.v16`. Each is added by the task that changes its sound: the first four in Task 14b, the rest in Tasks 15, 16a and 17.
- **`mksignals.py`:** `python tools/mksignals.py [--signals v16] [--signal NAME=v16 ...] [--asm FILE] [--json FILE] [--guide FILE --check|--write] [--g2] [--positions]`. It exits 1 on:
  - a guide table that differs;
  - a G2 clash not on the known list;
  - a dead-test code over 31 positions.
- **`build/signals.asm`:** every table Task 13 left hand-written (`tt_*`, `sk_*`, `sk_ctl`, `sp_gq`, the `SPKK` lengths), and the flags `SG_<NAME>_V16 = 0|1`.
- **`build/signals.json`:** the elements; every code expanded to `[[Hz, secs, gap], ...]`; its positions; its images.
- **The guide's markers:** `<!-- signals: NAME -->` ... `<!-- /signals: NAME -->`, with NAME one of `colours`, `beepcode`, `deadcode`. `build.py` stops when a table differs (`--check`); `--write` rewrites them.
- **`--static`'s G2 rule:** no two codes share a rhythm, except the pairs the design names (rows 21, 24 and 31; rows 25 and 30), plus v0.16's own clashes listed as "until Tasks 15 and 16a" (e.g. 1 long 3 short: bank 1 D2 and an OS chip; ANTIC and GTIA). It tries everything in the design's list (`:449`).
- **The alternates' rot check:** `build.py` assembles the v16 tables and flags into `build/scratch/` on every build (not a whole second build).

**Task 14a's steps** (no approval needed):
- [ ] **Step 1: Write the file** from Task 13's tables and the design's rows (no `[alternates]` rows yet). Write `mksignals.py`'s `--asm` and `--json`, and `sig_notes` and `sig_beeps`.
  - Convert the code-sound checks (`beep-*`, `spk-*`, Task 13's) to `sig_notes`.
- [ ] **Step 2: Run the converted checks on Task 13's build.** Expected: PASS (same values). A check `sig-json` (in `carttest.py`): `build/signals.json` exists and holds every code row 1-14 and 20-32: FAIL before Step 3.
- [ ] **Step 3: Wire `build.py` and the tables. Build.**
  - Expected: every image md5-identical to Task 13's. This is the proof that the tables are made exactly.
- [ ] **Step 4: Run the task's suite.** Expected: all PASS.
  - Mutant: one length in `signals.txt` changed by one unit; an image's md5 must differ and its `sig_notes` check must FAIL.
- [ ] **Step 5: Docs.**
  - dev "The signals file": its form and its generator.
  - The design's "As built" (G11, the file's first half).
  - `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: one file for the signals: the tone tables and the checks' expectations from src/common/signals.txt`.

**Model:** Opus.

### Task 14b: The guide's tables from the file, G2 and the positions, v0.16's sounds kept

Waits for approval 10 (the alternates). Files and Interfaces: Task 14a's section above.

- [ ] **Step 1: Write `--guide`, `--g2` and `--positions`,** the `[alternates]` rows for Task 13's four sounds (`closer.v16`, `doomgap.v16`, `passbeep.v16`, `notcomplete.v16`), and `--signals v16` / `--signal NAME=v16`.
- [ ] **Step 2: Run `--static` on Task 14a's build.** Expected: FAIL (no G2 or position rules yet; the guide has no markers).
- [ ] **Step 3: Put in the guide's markers, wire `build.py`'s guide check and the rot check. Build.** Expected: every image md5-identical to Task 14a's.
- [ ] **Step 4: Run `python tools/build.py --signals v16 --nodeploy`.** Expected: the four Task 13 sounds come back.
  - Task 13's new checks FAIL on that build.
  - The checks Task 13 rewrote PASS there with their old expectations (from Task 12's `deadtest.py`).
  - Record this in the ledger, then rebuild the default (it deploys).
- [ ] **Step 5: Run the task's suite.** Expected: all PASS.
  - Mutant: a guide table edited by hand; `build.py` must stop.
- [ ] **Step 6: Docs.**
  - dev "The signals file": the guide's markers, the switches, the alternates, the rot check.
  - guide: the generated tables (identical text). "Reading the results" ends with a "Where to read more" list of `signals-research.md`'s sources, with their URLs.
  - The sources list (`docs/design/atari-rom-sockets.md`): a new block, "### The signals (added 2026-11-30)".
  - The design's "As built" (G11, G2, "Keeping v0.16's sounds"). `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the guide's signal tables made from src/common/signals.txt; G2 and the positions checked; v0.16's sounds kept as named alternates`.

**Model:** Opus.

### Task 15: The dead test's codes: the marker, counts in fours, GTIA apart from ANTIC, the OS part, bank 1 no RAM

**Files:**
- Modify `src/deadtest/show.asm`: `skind`, `skr`, `SXPOS` and `SXLONG` (`:240-320`), and the speaker loop's kinds.
- Modify `src/common/signals.txt`: rows 20-29's shapes, and `chipcodes.v16`, `grouping.v16` and `bank1noram.v16`.
- Modify `tools/deadtest.py`.

**Interfaces** (the design's rows 20-29, G4-G6):
- **The marker:** two blips at 780 Hz, 0.1 s each, 0.1 s apart, 0.4 s before the first long beep. It is a **new kind with its own tone block** in the speaker loop, never `T_J1+3` (the charge's 780 Hz note, whose `SPKK` and `sq_t40` Task 2 took out and `--static` keeps out: P2).
- **`spk-t4dead-fault` changes here:** its "786 Hz never" can't hold once POKEY's code has the marker's blips, so it becomes "the charge's four-note sequence (390, 524, 666, 780 Hz, short, short, short, long) never plays". Rewrite it (and its `-xl` twin) before the code (RED first does not apply: it must stay green on Task 14b's build and on this one).
- **"Where":** in fours, 0.2 s inside a group, 0.6 s between groups.
- **1.4 s** after doom, between "where" and "what", and before the closer.
- **The codes:**

  | Part | Marker | Long | Short |
  |---|---|---|---|
  | PIA | yes | 4 | 1 |
  | POKEY | yes | 4+2 | 1 |
  | ANTIC | yes | 4+3 | 1 |
  | GTIA | yes | 4+3 | 2 |
  | OS chip | yes | 1 | its part: 1 $C000 (an XL/XE's one chip), 2 $D800, 3 $E000, 4 $F000 |
  | RAM bit d | no | the bank | d + 1, in fours (D4 = 4+1) |
  | bank 1 with no RAM | no | 1 | none; the closer follows at once |

- **Gaps and the "last of a group" are kinds,** not positions. The build prints the longest code's positions and stops above 31.
- **Each v16 flag keeps v0.16's path under `.if`.** The standalone builds with all three v16 flags (no room) and keeps its md5.

- [ ] **Step 1: Write the checks.** Each is `sig_notes()` against its code's expansion, over the first round.

  | Check | Args |
  |---|---|
  | `code-b2d4` | `['--stuck', '2:5:0']` |
  | `code-b3d7` | `['--stuck', '3:8:0']` |
  | `code-b1noram` | `['--hole', '0000-4000']` |
  | `code-zp` | `['--stuck', '0000-0100:4:1']` (`b-zp`'s, `deadtest.py:594`) |
  | `code-os-e` | `['--nochip', 'E000']` |
  | `code-os-xl` | `XL3 + ['--romflaky', 'C000-D000:1']` |
  | `code-pia`, `code-pia-800` | `XL3 + ['--piaa0', '1']`; the 400/800 with `['--piaa0', '1']` |
  | `code-pokey` | `['--pokeydead']` |
  | `code-antic` | `['--vcounttop', '128']` |
  | `code-gtia` | `['--gtiadead']` |

  Add `-xl` twins of `code-b2d4`, `code-pokey`, `code-antic` and `code-gtia`. Add `spk-code-b2d4` and `spk-code-pokey` (the speaker, `--nopokey`): `sim.speaker` beeps in the same order and lengths, and an `-xl` twin of `spk-code-b2d4`.
- [ ] **Step 2: Run them.** Expected: FAIL (v0.16's codes).
- [ ] **Step 3: Implement.** Remove the dead test's entries from the G2 known-clash list.
- [ ] **Step 4: Run the task's suite.** Expected: all PASS, including `--static`'s G2 and positions.
  - Run `build.py --signals v16 --nodeploy` once: v0.16's `beep-*` expectations hold; record it, then rebuild the default.
  - Mutant: GTIA's "what" set to 1; `--static`'s G2 must FAIL.
- [ ] **Step 5: Docs.**
  - guide: the generated code tables; `:322` (row 21).
  - dev: the tune's position logic. The design's "As built". `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the dead test's codes: the chip marker, counts in fours, GTIA apart from ANTIC, the OS part, bank 1 no RAM`.

**Model:** Opus.

### Task 16a: The suite's codes: each fault an item, at most four a round, the final result, test 1's marker

**Files:**
- Modify `src/common/report.asm`: its items (`:150-268`) and the pass flashes (`:324-340`).
- Modify test 1's code, at its `t_rom.asm` and `common.asm` callers.
- Modify FX5's chip codes (`stage2.asm`, `chipchk`): the marker.
- Modify `src/common/signals.txt`: rows 4, 7 and 30-32; `final.v16`; `grouping.v16` for the suite; each image's column.
- Modify `tools/carttest.py`.

**Interfaces** (G13, rows 30-31):
- Doom once, then each item: [the marker], "where", "what", the closer. At most four items a round.
- **The final result:** per bad bank, n long and the closer (above 4 as 4+n).
- **Test 1:** the marker, 1 long, item i in fours.
- **The suite's speaker** stays at one pitch, with G6's lengths.
- The 8K tapes keep v0.16's codes where the image has no room; the images column says so.
- **First,** read test 1's item numbers (`t_rom.asm`) against the OS parts 1-4. If rows 25 and 30 then clash in a way the design doesn't name, move row 30's "where" count, and record it (design `:447`).

- [ ] **Step 1: Write the checks.** Each is `sig_notes()` or the speaker's lengths.
  - **No stuck bit in zero page or the stack while the OS loads the tape** (the tape may never boot): the 32K tape's RAM-fault checks keep to bank 3 (`carttest.py:308`, `:328`). So the many-item checks use `--stuckat` (`sim.py:1463`) after the load, measured, or banks 2-3 plus the 130XE's extended banks. The ledger says which.

  | Check | Image, args | Expects |
  |---|---|---|
  | `rep-items-3`, `-xl` | `diag-32k-xl-xe.cas`, `['--stuck', '0000-C000:5:0', '--stuckat', T]` (T after the load, measured) | doom once, then three items, each n long, 4+1 short, the closer |
  | `rep-items-cap` | `diag-32k-xl-xe.cas`, `XE3 + ['--stuck', '0000-10000:5:0', '--stuckat', T]` | four items in the first round |
  | `rep-final-banks` | `diag-32k-xl-xe.cas`, `['--stuck', '4000-C000:5:0', '--stuckat', T]` (banks 2 and 3) | the final result: n long and the closer per bank |
  | `rep-t1-code`, `-xl` | cart, `['--rompoke', 'E123=00']` (test 1's `OS $E000 unknown`, item 3, as `t1-steady`, `carttest.py:510`); the `-xl` twin pokes the XL's OS (`C123=00`: `OS XL/XE unknown`) | the marker, 1 long, its item |
  | `rep-items-3-spk` | `rep-items-3` with `--nopokey` | the same rhythm at one pitch |
  | `ho-pokeydead` (Task 10) | | the marker is now in POKEY's code |

  For `rep-items-cap`: the stuck bit reads through the $4000 window, so the 130XE's extended banks fail too (eight items), if the simulator applies `--stuck` there (the core doesn't fault the extended banks: `xl-mode.md:128`). The implementer confirms this; else they pick another way to five items, and the ledger says which.

- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Empty the G2 known-clash list.
- [ ] **Step 4: Run the task's suite,** and `disktest.py` alone. Expected: all PASS; `--static`'s G2 passes with no known clash left.
  - Mutant: the items' own closers dropped; `rep-items-3` must FAIL.
- [ ] **Step 5: Docs.**
  - guide: the generated tables (M1-M5 now from the file).
  - README `:23` and `:71-72`: "the same ... beeps" reworded if any image differs.
  - dev: `report.asm`. The design's "As built" (G13, rows 30-32). `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the suite's codes: each fault an item with its own closer, at most four a round; the final result's n long; test 1's marker`.

**Model:** Opus.

### Task 16b: The speaker gets the fixed signals that are POKEY's alone today

Split from 16a by the coverage review: it touches every RAM image.

**Files:** `src/common/boot.asm` (the chirp, `:118` on; the too-little-RAM tone, `NEEDPG`, `:72-96`), `src/common/report.asm` (`typing`, `:397-404`), the boot disk's sector tone (`src/disk/dload.asm:212`, its `F_END` tone); `src/common/signals.txt` (each image's column); `tools/carttest.py` and `tools/disktest.py`.

**Interfaces** (G7; the design's rows 1, 8, 11 and 12, "Change from v0.16"), where the format has room:
- the chirp's three ticks (row 1);
- the typing's clicks (row 8);
- the too-little-RAM tone (row 11, the tapes; no RAM, no stack: X and Y only, as `rm_tone` is, `boot.asm:84-96`);
- the sector tone (row 12, the boot disk).
- Row 9's pews in the dead test are phase 1's (D4, N1). `build.py` prints the images that keep v0.16's (no room).

- [ ] **Step 1: Write the checks:** `rep-chirp-spk` (the suite's start, with `--nopokey`: three ticks on the speaker), `-xl`; `rep-typing-spk` (a cartridge in the way: `carttest.py`'s cartridge-over-RAM checks' set-up, with `--nopokey`: nine clicks); `rep-needram-spk` (a 32K tape on a 16K machine: the tone on the speaker as on POKEY); `disk-sector-spk` (`disktest.py`: a sector that won't read).
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the task's suite,** and `disktest.py` alone. Expected: all PASS.
  - Mutant: the chirp's speaker write dropped; `rep-chirp-spk` must FAIL.
- [ ] **Step 5: Docs.** guide: the fixed signals' table (from the file); dev; the design's "As built" (G7's fixed signals). `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the chirp, the typing and the loaders' tones on the console speaker too`.

**Model:** Opus.

### Task 16c: Listening checkpoint (the design's open question 8)

The design orders Mike's listening list after the new codes and before the colours, PASS and speech ("Order", step 3), so his answers can change them before Tasks 17-19 build on top.

- [ ] **Step 1: `python tools/build.py`** (it deploys).
- [ ] **Step 2: The `deadtest.py` and `carttest.py` suites** (`--seeds 3`), and `disktest.py` alone.
- [ ] **Step 3: Give Mike L1-L5, L11 and L12** (Task 20's listening list, for the codes and the speaker's new sounds), set up for his machine (open question 1).
- [ ] **Step 4: Record his answers in the ledger** before Task 17 starts. A sound he wants back is a `--signal NAME=v16` or a fix round of Task 15 or 16a.

**Model:** the coordinator; Haiku for the suites.

### Task 17: The part colours

Waits for approvals 1-3, and for checkpoint 16c's answers.

**Files:**
- Modify `src/common/signals.txt` `[colours]`, from the design's table:

  | Part | Flash | Text band |
  |---|---|---|
  | OS ROM | $0E | $00 |
  | PIA | $AC | $A0 |
  | POKEY | $4A | $40 |
  | ANTIC | $86 | $80 |
  | GTIA | $68 | $60 |

  Also `colours.v16`.
- Modify `build/signals.asm` (generated): `PC_*`, and one `ROW9COL_<T>` per turn in `RIDTURNS` (`tools/build.py:406`).
- Modify `src/deadtest/frame.asm:143`: `lda #0` becomes `lda #ROW9COL` (0 in the show bank and the standalone).
- Modify `tools/build.py`: each turn's display bank is assembled with its `ROW9COL`.
- Modify stage A: `R_PCOL`, the first part's flash colour, at RB+$42B (the byte after `chips.asm`'s `R_TRY`, RB+$42A; Task 4's overlap check covers it).
- Modify `src/deadtest/show.asm`:
  - the marker and short kinds' flash reads `R_PCOL`, only after `RAMOK`;
  - the speaker's screen: COLPF2 $40 and POKEY's flash.
- Modify the suite's `report.asm`: `PARTCOL` for the marker and "what" kinds (FX5's codes; test 1's in white). The boot disk and the 16K and 32K tapes get test 1's white where it fits.
- Modify `tools/docshots.py`: part swatches and a brightness column.

**Interfaces** (the design's "The colours"):
- **No-RAM rules:**
  - the colour is an immediate or `lda tbl,x`;
  - no colour is kept in a chip;
  - row 9's write keeps its two bytes and two cycles;
  - the flash is written at a note's start, between frames.
- The status colours don't change.

- [ ] **Step 1: Write the checks.**
  - **`col-row9-<T>`** for each turn: COLPF2's row-9 write (a `$D018` event) is the turn's band while its line shows. The XL/XE turns (`XC0`, `XD8`, `XE0`, `XF0`) run with `XL3 + ['--ram', '0']`; the 400/800's (`OD8`, `OE0`, `OF0`) with `['--ram', '0']`; the chips' turns (`ANT`, `GTI`, `POK`, `PIA`) on both (`tools/build.py:406`: `RIDTURNS`).
  - **`col-flash-pia`** (`XL3 + ['--piaa0', '1']`): COLBK $AC during the marker and the short beep; $38 during doom, the longs and the closer.
  - **`col-flash-pokey`, `-antic`, `-gtia`, `-os`:** their args as in Task 15.
  - **`col-spk`** (`['--nopokey']`): COLPF2 $40 on the speaker's screen.
  - **`col-ram`** (`['--stuck', '2:5:0']`): no part colour ever.
  - **A `--static` rule over `signals.txt`:** each part's flash brightness differs from the red flash's 8, except GTIA's (design: GTIA shares 8).
  - The standalone's md5 is unchanged.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the task's suite.** Expected: all PASS.
  - Record stage A's RAM code bytes (within $1700, P10) and each stage A bank's ROM bytes free.
  - Mutant: an XL/XE turn's `ROW9COL` swapped with a 400/800 turn's (one of each kind); both their `col-row9` checks must FAIL.
- [ ] **Step 5: Docs.**
  - guide: the generated colour table, with a brightness column and the "Part colours" group, and the design's lines, among them "With `GTIA BAD`, trust no colour". Remake the swatches and the dead-test pictures that show a part line (`python tools/docshots.py --only ...`; not test 7's).
  - README; dev. The design's "As built". `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: one colour per part, on its code's marker and short beeps and on its line; red, green and yellow stay the status`.

**Model:** Opus.

### Task 18: `PASS` for `OK`

Waits for approvals 4-6.

**Files:**
- Modify `tools/mkromid.py` (`line`, `chipline` and the result names): `OK` becomes `PASS`. Regenerate `src/deadtest/romtext.txt` (`RANT`, `RGTI`, `RPOK`, `RPIA` `L00`). `RGTI L02` becomes `GTIA       NOT CHECKED`, as does every other `--` on a no-RAM line.
- Modify `src/deadtest/text.txt` `:7-20`: the zero page, stack and bank rows say `PASS`; the digits stay in columns 30-37. **The standalone shows these rows** (`mkdtext.py --std` takes every line but two, `:57`), so its md5 changes here (`PASS` there too: Mike's "pass, ok can go"). The lines keep their 40 columns, so its size doesn't. Record its new md5 in the ledger.
- Modify `src/deadtest/stagea.asm:183`: `s_chips` becomes exactly 40 columns: `ANTIC PASS GTIA PASS POKEY PASS PIA PASS` (and the `:5 dta 0` padding after it, `:184`, goes).
- Modify `src/deadtest/chips.asm:259-277`:
  - `BADAT` at columns 6, 16, 27 and 36, writing four characters (`BAD` and a blank);
  - `--` at 16-17, with 18-19 blank.
- Modify the suite's result words: `OK` as a result word becomes `PASS` where the image fits (grep `src/` for `OK` on a result line); `build.py` prints any image that keeps `OK`.
- Modify every check that expects `OK` as a result.

- [ ] **Step 1: Rewrite the checks.**
  - Change `chipline(..., 'OK')` and the rows' strings to the new text.
  - **`pass-row-40`** (a good machine): row 12 is exactly the 40-column string.
  - **`pass-row-faults`** (`['--vcounttop', '128', '--pokeydead']`): `ANTIC BAD  GTIA --   POKEY BAD  PIA PASS`.
  - **`pass-ram-rows`:** `ZERO PAGE  PASS`, and `BANK 1 $0000-$3FFF  PASS      76543210`.
  - **`notchecked-noram`** (`['--ram', '0', '--vcounttop', '128']`): `GTIA       NOT CHECKED`, spoken "g t i a not checked" (`words.txt`'s `skipped`).
  - **`-xl` twins** of `pass-row-40`, `pass-row-faults`, `pass-ram-rows` and `notchecked-noram` (the XL/XE has its own `OS XL/XE` row and turns).
  - `console_matches` over each.
- [ ] **Step 2: Run them on Task 17's build.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the task's suite,** with both `--check`s, and `disktest.py` alone. Expected: all PASS.
  - The standalone's new md5 recorded (above); every other image that has no `OK` keeps its md5.
  - Mutant: `BADAT` writing three characters; `pass-row-faults` must FAIL (a stray `S`).
- [ ] **Step 5: Docs.**
  - guide: `:444`, `:455` (M10), and every result `OK` (grep; the design's list `:664`, " OK" as a result word).
  - The pictures (`docshots`). dev. The design's "As built" ("The words"). `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: PASS is the one word for a good result, on the screen, in the voice and on serial`.

**Model:** Opus.

### Task 19: The dead test's words on the console speaker too (the experiment build)

Waits for approval 11.

**Files:**
- Modify `src/deadtest/speak.asm` (the page loop, `:49-78`): after each sample's AUDC1 write, `and #8` / `sta CONSOL`. This uses A only: 5 bytes a write, 10 a page loop (the cycle budget holds: about 57 of 105 a line).
- Modify `tools/mkwords.py`: samples near the middle are pinned to 7, so the top bit doesn't chatter in a silence. Regenerate `src/deadtest/words/*.bin`.
- Modify `tools/build.py`: `--nospkwords` sets `SPKWORDS = 0`, the v0.16 player (P8). Each word bank's free room is printed and checked. **`word_layout` packs by a hard-coded page size** (`build.py:581`: `W_PAGE = 60 + 256`): it follows `SPKWORDS` (70 + 256 with the speaker write, 60 + 256 without), so `--nospkwords` keeps v0.16's packing.
- **The word banks will likely grow by one or two** (about 25 pages a bank), and the bank numbers after them move. By the plan's bank-number rule, the checks first read the word banks' numbers from `build/ridbanks.asm` (they already read `RIDW_*` there, `said()`; any hard-coded bank number goes first).

**Interfaces:** the speaker carries each word's sample's bit 3. POKEY's word is unchanged. The sample rate is unchanged: the loop is timed by ANTIC's line sync (`speak.asm:49-78`).

- [ ] **Step 1: Write the checks.**
  - **`words-spk-noram`** (`['--ram', '0']`): CONSOL bit 3 toggles at least N times inside each spoken word's span (the word bank's span in the cartridge log). N is measured on the first word.
  - **`words-spk-quiet`:** no toggle in a word's first and last 20 ms (the ramps).
  - **`words-spk-xl`** (`XL3 + ['--ram', '0']`).
  - **`--words`:** the rate check, and the pinned samples.
  - Keep `spk-goodpokey*` green.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the task's suite,** with `--words`. Expected: all PASS.
  - Mutant: the CONSOL write dropped in one bank; `words-spk-noram` must FAIL.
- [ ] **Step 5: Docs.**
  - guide: the words on the speaker (the 800's own speaker; the XL/XE's TV sound, with POKEY's).
  - dev: `speak.asm`, `mkwords`' pinning, and `word_layout`'s page size. The roadmap: D20 pulled forward. The design's "As built" ("Both outputs at once"). `CHANGELOG.md`.
  - Commit (only this task's files): `0.16: the dead test's words on the console speaker too (the experiment build)`.

**Model:** Opus.

### Task 20: Done: all suites, the final review, deploy, Mike's lists

The docs come before the final review, so the review sees them; C2 comes after the fix wave, so its pictures show what ships.

- [ ] **Step 1: `python tools/build.py`.** Expected: `deployed ...` lines.
- [ ] **Step 2: `python tools/allsuites.py`.** Expected: `10 of 10 suites PASS`.
- [ ] **Step 3: Docs.**
  - guide: a link to C2's picture page, `docs/FAULT-PICTURES.md` in the core (Mike's answer 17; the path is fixed in C2's Interfaces, so the link can come first). Say it shows on the public repo once Mike pushes the core.
  - The design's grep list (`:664`), in full.
  - `CHANGELOG.md`'s 0.16 entry read through.
- [ ] **Step 4: The final whole-branch review** (Fable reviewers by area, as phase 0's A-D), over the code and Step 3's docs. Run one fix wave and a re-review.
- [ ] **Step 5: Task C2** (core repo): its pictures and rows from this build. If the fix wave changed behaviour after C2 began, re-run C2's shots and rows.
- [ ] **Step 6: Build and run `allsuites` again:** 10 of 10.
- [ ] **Step 7: Mike's lists, into `docs/ROADMAP.md` and the ledger.**
  - **On the MiSTer:**
    - The fault core `Atari800_Faults_20261128b.rbf`, as he runs it, by his answer to open question 1. By default the 130XE setting he uses the fault core for: Machine XL/XE, **RAM XL 128K**, XE OS rev 3, NTSC, CPU turbo off, Empty reads "Like hardware" (random there, as on the 400/800: `fault_config.vhd:165-166`).
    - The new `diag-cart-8mbit` `.car` from `_diag`.
    - Where the machine decides (marked "each"), the same pick again on Machine 400/800 (RAM 800 48K, OS rev B), and on the 64K XL (RAM XL 64K: $FF on the empty bus) where its expectation differs; each row says what each shows.
    - Each item is one fault at a time; "Chip fault: None" between them.

    | # | Fault, set-up | What he should see and hear |
    |---|---|---|
    | M1 | POKEY timer 4 dead | the speaker's screen with a red border; doom, POKEY's code and the closer on the speaker; never the happy song. START goes on: the suite says `RAM PASSED  POKEY BAD`, red, doom |
    | M2 | POKEY RANDOM+T1 dead | `POKEY BAD`, "pokey bad"; a key goes on, and the suite never says `ALL PASSED` |
    | M3 | PIA A0 pin at 0 | `OS NOT CHECKED`, `PIA BAD`, "pia bad", never "rom bad"; row 22 `NO GO ON (PIA)`; a key never goes on: the round starts again from the top, with the same row 22 (P11) |
    | M4 | PIA A0 pin at 1 | "pia bad"; a key never goes on |
    | M5 (each) | PIA out, and `overvolt.flt` | never goes on, with or without a key. On the 130XE setting and the 400/800 (random bus) the screen can still flicker (until phase 1); on the 64K XL it is calm |
    | M6 | VCOUNT stuck at 0, and at 200 | "antic bad"; a key goes on; then no picture: the suite keeps going blind, each test that needs frames fails with its sound, the end is a fault, and it still answers keys (never a hang) |
    | M7 | OS $C000 bit flaky | `OS XL/XE   UNSTABLE`, "c unstable", with RAM |
    | M8 (400/800) | OS $E000 chip out, with "RAM fault: Bank missing, All" | `OS $F000   REV B NTSC      PASS`, not `WRONG SET` (almost always: Task 6's chance note) |
    | M9 (400/800, and the 130XE setting) | `gtia-out.flt`, if Task 7 was built | never goes on by itself; a keyboard key goes on; GTIA's beep code plays (the words are cut short: P14) |
    | M10 | PIA A1 pin at 1 from 30 s | the summary's bank 4 row `NOT CHECKED`, never `NOT FOUND`; test 1 says `NOT CHECKED (PIA)`, never an OS fail |
    | M11 | PIA A1 pin at 0, with "Bank missing, All" | the PIA's line once, "pia bad", then the round stops (until phase 1) |
    | M12 (each) | PIA A1 pin at 0 from 30 s, and at 1 from 30 s (menu codes 22 and 23: "two faults went undetected") | the dead test passes and hands over; the suite's summary says `RAM PASSED  PIA BAD`, red, the PIA's code, never `ALL PASSED` (as Task 10's `ho-pia-a1*-30` pin it) |
    | M13 | (no fault) the kit's README | copy `docs/kit/README.txt` from the core repo (Task C1) over `_faultcore\README.txt` on the SD card, and its copy on the NAS, by hand: agents never write either |
    | M14 | test 7 (his own) | its bands and colours as before: Task 8 counted its five VCOUNT waits |

  - **On his real 800 and 800XL, as they stand** (no chip pulled):

    | # | What |
    |---|---|
    | R1 | the pass, the charge and the hand-over at about 17 s; the suite's `FOUND:` line right; `ALL PASSED` |
    | R2 | the SIO2PC on COM3 into PuTTY at 9600, 8N1, no flow control: the dead test's lines arrive, with `PASS` (at Task 12: with v0.16's `OK`) |
    | R3 | on the 800, the words come from the speaker inside the machine as well as the TV |
    | R4 | the chips' row (row 12) on the 800's and the 800XL's TV: columns 0 and 39 both in view (`ANTIC PASS` at the left, `PIA PASS` ends at column 39, used for the first time) |

  - **The listening and looking list** (design open question 8 and "The colours"; each by a MiSTer pick). L1-L5, L11 and L12 go to Mike at checkpoint 16c; the rest here. **The speaker alone** (open question 8's "with POKEY's sound off"): for the RAM picks in L1-L4, also set Chip fault "POKEY out" (the one Chip slot; the RAM slot is the other): the dead test's speaker screen comes up and START goes on, and the suite plays on the speaker only. The suite then also names POKEY (FX5), an item after the RAM's.

    | # | What | Set up by |
    |---|---|---|
    | L1 | the PIA's code (blip-blip, 4 long, 1 short) against bank 4 bit D0 (4 long, 1 short) | "PIA A0 pin at 1"; then "RAM fault: stuck at 0, bank 4, D0", which the suite finds (and that again with "POKEY out") |
    | L2 | "two passed" against the notice | a 32K 400/800, against test 1 skipped by START (each also with "POKEY out") |
    | L3 | doom and one long against two longs | "RAM fault: missing, bank 1" against "stuck at 0, bank 2, D0" (each also with "POKEY out") |
    | L4 | bit D4 (four, a gap, one) against bits D3 and D0 as two items | "stuck at 0, bank 2" at D4, then D3, then D0 (each also with "POKEY out"). The core has one RAM slot, so two bits can't be set at once: he listens whether D4 could be heard as D3 then D0 |
    | L5 | the closer at 1.2 s, and the 1.4 s quiets: long enough, or too slow? | any RAM fault |
    | L6 | each part's colour on its code, and its line | M1-M4's picks; "RAM fault: Bank missing, All" for the lines |
    | L7 | the same on a black-and-white set, or with colour turned down: the brightness steps | L6's picks |
    | L8 | GTIA's violet against the purple "waiting" | "GTIA collisions dead"; then a suite question (purple) |
    | L9 | the OS's white against the "cartridge in the way" white | "OS $E000 chip out" on the 400/800; then the boot disk with a cartridge loaded |
    | L10 | the words on the speaker: are "C", "D", "E", "bit" and "bad" told apart? If not, the fallback is "charlie, delta, echo, fox" | the 400/800 with "Bank missing, All" (every turn speaks); "dead test pass" on his real 800's own speaker |
    | L11 | v0.16's jingles: any to put back (`--signal NAME=v16`)? | L1-L5 |
    | L12 | the speaker's new sounds (Task 16b): the chirp's three ticks, the typing's clicks | any boot of the suite with "POKEY out"; the boot disk with a cartridge loaded |

- [ ] **Step 8: Update the memory notes** `project-status` and `next-session`.
  - Commit (only this task's files): `docs: roadmap: D3 and the signals built; Mike's MiSTer, 800 and 800XL lists and the listening list`.

**Model:** the coordinator; Fable for the final review; Haiku for the suites.

---

## The fault core repo (beside the diag tasks)

### Task C1: FX6, the fault core's doc rows per machine (words only)

**Files** (in the fault core's repo (the A8 MiSTer Fault Test Core)):
- `docs/faults-design.md`, section 11.3 (`:1180-1241`).
- `docs/FAULTS-MENU.md`: `:38-41`, `:345-355`.
- `docs/TEST-SCRIPT.txt`: `:61-63`.
- `README.md`: its fault-core section, wherever it names `boot0.rom`.
- **Create `docs/kit/README.txt`:** the kit's README, corrected. The kit's README is not in the core repo: it is `_faultcore\README.txt` on Mike's SD card (`\\mister\sdcard\_faultcore\README.txt:5`: "boot0.rom (Atari XL/XE OS rev 2, 16K, CRC 1F9CD270)"; read only), and the core's `git ls-files` has no `README.txt` (Part B's `task-8b-report.md:75`: it was already in both `_faultcore` folders). C1 starts from a copy read from the SD card (read only), fixes its OS lines as FX6's last row says, and tracks it. Mike copies it to the SD card and the NAS himself (Task 20's M13); agents never write either.

**Interfaces:** none.

- [ ] **Step 1: Apply the design's FX6 table, row by row,** and these rows the matrix adds, each per machine:
  - `overvolt.flt` (no row today; `matrix-xl.md:84`, `FAULTS-MENU.md:330-343`, the core's `README.md:139`): calm and never goes on on the 64K XL; on the 400/800 and the 130XE setting it goes on (until FX2);
  - PIA A0 pin at 1 (`matrix-xl.md:80`): `PIA BAD`, "pia bad", the OS fine, on both;
  - `gtia-out.flt` with no RAM on a random bus (`matrix-xl.md:354`): one held note, nothing named (until D4).
  - It describes v0.16's cartridge, marked "until FXn (D3)" where D3 changes it.
  - The opening of 11.3 says how "Like hardware" differs by machine: random on a 400/800 and on the 130XE setting; $FF on an XL/XE at 64K (`fault_inject.vhd:782-784`, `fault_config.vhd:165-166`).
- [ ] **Step 2: Grep `docs/` and `README.md`.** Expected:
  - no "the rows out of place";
  - no "never comes" for A1 with no RAM;
  - `boot0.rom` only with "the OS loaded last in the OSD" beside it (`docs/kit/README.txt` too).
- [ ] **Step 3: Commit, locally in core; never push.** `docs: faults: section 11.3 and the kit's docs per machine (the MiSTer fault run, the diag's FX6); the kit's README tracked`, with `-m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"`. One writer in the core repo at a time (the GHDL bench's plan takes turns).

**Model:** Opus.

### Task C2: The doc carry, and a page of pictures per fault

Runs inside Task 20, as its Step 5: after the final review's fix wave, so its pictures and rows show what ships. (If the fix wave changes behaviour once C2 has begun, its shots and rows are made again.)

**Files** (in core):
- `docs/faults-design.md` 11.3 and `docs/FAULTS-MENU.md`: the "until FXn" clauses turned into what was built; the new sounds, colours and `PASS` in the expectations.
- Create `docs/FAULT-PICTURES.md` and `docs/img/faults/*.png`.

**Interfaces:** the picture page's path, `docs/FAULT-PICTURES.md`, which Task 20 links.

- [ ] **Step 1: Copy the cartridge.** Copy `build/diag-cart-8mbit.car` from the diag repo to the scratchpad (never run a simulator from `build/` while a build runs).
- [ ] **Step 2: Make one picture per fault** with the diag's `tools/sim.py ... --shot SECS:FILE.png`, with the 130XE setting's (`XE3`), `XL3`'s or the 400/800's set-up as the row says, each where they differ.
  - The page gives each picture's fault, machine and time, and what it shows.
  - Test 7's pictures are not made.
- [ ] **Step 3: Update the rows.**
- [ ] **Step 4: Commit, locally; never push.** `docs: faults: the rows as the D3 build does them; a page of pictures, one per fault`, with the `-m` Co-Authored-By line.

**Model:** Opus.
