# Dead test, tree phase 1: the loop for every case — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** every machine goes round the same loop, round after round: the life sign, the CPU check, the PIA proved, the RAM test, the RAM screen, today's ROM lines and the four chip lines. A good machine loops until a fresh press goes on. Each failure is a branch, and no flow state sits in a chip under test.

**Architecture:**
- The 8 Mbit's dead test stays registers-only code: A, X, Y, the flags, S, and which code runs. Each round starts in the stage-B bank (`DEADBK`) and ends in the ROM phase's last turn, which starts the next round.
- Each line is shown by the kernel show or the plain show, and heard by words, tones or the speaker, as the probes allow at that moment. A press goes on only if it is fresh, its chip passes its probe, and S says this round's RAM test proved bank 1, zero page and the stack (ruling R31; call P1, question 9).
- `tools/sim.py` gets the models each task needs and `tools/deadtest.py` the checks. Each task flips its rows in the fault suite's catalogue from "known gap" to green.

**Tech Stack:** 6502 assembly with MADS (`tools/bin/mads.exe`; `tools/build.py` line 2, "assemble with MADS"). The brief said ca65: not found in this repo. Python 3: `tools/build.py`, `tools/sim.py` on py65, `tools/mkwords.py` with espeak-ng. `tools/allsuites.py` runs the suites at once.

**Spec:**
- `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md`, "Phase 1: the loop for every case", with "Going on to the full diag" and "State and bits".
- Where they bind: `docs/superpowers/specs/2026-11-27-deadtest-more-design.md`, "Phases 1 to 4" row 1, "The branching model", "The keys", "The sound" and checks 1-4.
- `docs/superpowers/specs/2026-11-29-fault-suite-design.md`: section 4's known gaps for phase 1, and design gaps G1 and G3.
- The CPU check: `.superpowers/sdd/2026-11-28-fault-suite/chip-id-section.md` section 8, "Phases". It puts "the bracket, the check, `CPU BAD` on every output, `P_CPU`" in phase 1, so Tasks 9 and 10 build it.
- The ledger: `.superpowers/sdd/2026-11-27-deadtest-more-phase0/progress.md` (rulings R0-R31).
- The gap list: `docs/superpowers/plans/2026-11-29-gap-roadmap.md`, row D4.

Short names below: **tree**, **more**, **fs**, **chip-id**, **ledger**, **roadmap** (the gap roadmap), **guide** (`docs/USER-GUIDE.md`), **dev** (`docs/DEVELOPMENT.md`).

## Base and order

- This plan runs after the roadmap's D1, D2 and D3 (roadmap, "The plans, in order", row 7):
  - D1: phase 0's Tasks 5b, 6 (the serial console) and 7;
  - D2: the fault suite Part A1, with its catalogue, its runner and the simulator models N6, N10, N12, N13 and N14;
  - D3: the phase 0 fix-up.
- One implementer in the repo at a time; the tasks run in order: 1, 2a, 2b, 3, 4, 5a, 5b, 5c, 6a, 6b, 6c, 7, 8, 9, 10, 11, 12. Tasks 2, 5 and 6 are split so that each part is one implementer's work.
- It absorbs the roadmap's D5 (the CPU check), because chip-id places it in phase 1. The roadmap's D5 row then has nothing left.

## Pre-flight (the coordinator, before Task 1)

1. Record the base commit. Run `python tools/build.py`, then `python tools/allsuites.py`: expect every suite to PASS. Record the md5 of every file in `carts/`, `cassettes/`, `disks/` and `disk-set/`.
2. Confirm D1's serial console:
   - `CONSEND` in `src/deadtest/console.asm`;
   - the simulator's `serial:` lines, and its `serial: OVERRUN` flag;
   - `console_matches(t1)` in `tools/deadtest.py`.
   If any is missing, stop: Tasks 3-10 send lines on it.
3. Map D2's models to the names this plan uses. Record the map in the ledger; every check below then uses D2's names. A model D2 didn't build is added by the first task that needs it (its row below says which).

   | Model (fs "New fault models") | This plan's name | First used |
   |---|---|---|
   | N6, GTIA not there | `--nogtia` | Task 6a |
   | N10, a RAM fault that starts warm | `--flaky BANK:BIT:P:FROM` (FROM in seconds; today's `--flaky` is `BANK:BIT:P`, `tools/sim.py` line 1443) | Task 1 |
   | N12, RDY held after a WSYNC write | `--rdyhold SECS` (from the first WSYNC write at or after SECS) | Task 7 |
   | N13, empty reads by machine | `--nopia` reading the machine's empty bus (a 400/800: `--emptyread`'s) | Task 2a |
   | N14, ANTIC not there | `--noantic` | Task 3 |

4. Record in the ledger D2's catalogue file and the command for its every-build set.
5. Confirm D3's bank-number reader (gap M0-14: the checks read `SHOWBK` and the dead banks from the build's labels). If it is not there, Task 1 adds it: `DEADBK` and `SHOWBK` read from `build/dead<n>.lab`.
6. Record each dead bank's free bytes, as `build.py` prints them, and each display bank's (Tasks 2b and 5b add a second kernel copy there).
7. Ask Mike the questions below. Tasks 1, 2a, 5a, 7, 8, 9 and 10 each wait for their own answer.

## Questions for Mike (asked at pre-flight)

1. **The fault-suite design with G1 and G3 in phase 1** (roadmap question 1; fs is "draft for Mike's approval", commit 44b5e86). Tasks 7 (G1) and 8 (G3) wait for this.
2. **The RAM screen says "RAM pass".** The ROM and chip lines now come after the RAM screen, so its row 20 becomes `RAM -- PASS` / `RAM -- FAULT`, and a pass is spoken "RAM pass". The word "RAM" is brought forward from phase 4's word list (tree "The words": "cartridge, RAM, chips"). Saying "dead test pass" there would claim checks not yet run (fs rule T2). Task 1 waits for this. If Mike says no: a pass plays the charge and no words.
3. **The decimal flag as a node-page bit.** tree "State and bits" puts a phrase's node page in the V and D flags. more "Constraints" says "The decimal flag is set on purpose only in the CPU check's bank". This plan's reading:
   - D is set for arithmetic only in the CPU check's banks (Task 9);
   - D is set as a page bit only from a phrase's first word to its end;
   - the simulator's `decimal:` line proves that no other ADC or SBC runs with it set.

   Task 5a waits for this. If Mike says no: the node page is V alone, and the build stops if the phrases need more than two pages.
4. **The CPU check as chip-id gives it** (chip-id question 2, the bracket): ticks, a short pip, a tone that never stops on a crash, a tock on the speaker. Also:
   - "C P U bad" is not spoken in phase 1 (chip-id question 4: no new word);
   - U1's beep code is 12 long and 1 short (more "The sound" gives families 1-11).

   Task 9 waits for this.
5. **`P_CPU`'s opcodes against more call 35** ("No undocumented opcodes"). chip-id's three safe tests use `$1A` (an undocumented NOP on an NMOS 6502) and `JMP ($xxFF)`, and `$C2`/`$E2` once CMOS is known. Task 10 waits for this. If Mike holds call 35: the decimal Z flag alone, `CPU 6502` or `CPU 65C02 OR LATER`.
6. **G1's serial line every round.** fs G1: the console sends `STOPPED AT ANTIC'S WSYNC  RTFM A1` before the round's first WSYNC. On a machine that doesn't stop, the round's lines follow it at once. Task 7's serial half waits for this. If he says no: the screen half only.
7. **G3's line, words and code:**
   - the bank's row says `FORGETS`;
   - the plain show and the console say `RAM FORGETS: BANK n`;
   - it is spoken with words already there, "bank n unstable";
   - its RAM code is n long beeps and 9 short (no bit has 9).
   - **Where G3's answer is kept (call P10).** fs G3 says "the answer rides in which code runs". The RAM screen comes many frames after the read-back, so code alone can't carry it there. This plan keeps the bank's number in PACTL bit 1 and PBCTL bit 1, as result data beside the masks (Task 5a empties both bits of flow state first). It is written only where `P_PIA` passed before the RAM test, and read only where `P_PIA` passes at that frame.
   - **With the PIA out** there is no store. Banks 2 and 3 are not read back that round, and nothing names a forgetting bank 2 or 3. A forgetting bank 1 still keeps the gate shut (the no-store test's S = $FF). The screen says `RAM: SEE THE PIA LINE`, never `FORGETS`.

   Task 8 waits for this.
8. **MORE-CALLS.** Confirm the calls phase 1 builds on (roadmap row MORE-CALLS):
   - more calls 3, 4, 5, 7, 9, 27 (the `sed` bank), 30, 31, 32 and 35;
   - tree calls 1, 13, 15 and 17.

   Tree call 14 (a dead PIA hands over with no RAM look) is replaced by ruling R31, Mike's own words. A call he rejects changes its task before that task is dispatched.
9. **The gate in S, not V (call P1, ruling R31).** R31 names the V flag, with "a bit of S" as its fallback. tree "Constraints", "Storage" keeps bank 3 in S. This plan takes S, and moves bank 1 there:
   - V can't last a round. Every ADC, SBC, BIT or CLV between the test and the press changes it, and the words' page uses it (Task 5a). R31 itself says a stale V "lets the RAM branch run on unproved RAM".
   - With bank 1 in S, S = 0 alone says bank 1, zero page and the stack passed this round's RAM test (`src/deadtest/stageb.asm`, `CHECK $00,$20,DDRA`: zero page and the stack are inside bank 1's mask). The gate reads no PIA.
   - Bank 3 moves to DDRA. Every reader changes (Task 2a).

   Tasks 2a and later wait for this. If Mike holds V: the coordinator stops the plan before Task 2a, and Tasks 2a, 2b, 6b, 8 and 9 are rewritten.
10. **Builds deployed mid-phase.** Every build deploys to `_diag` (Mike's rule: deploy before testing). Until Task 6c, a press goes on only in some places: the RAM screen and a word, not a line or the plain show. Ask him: build with `--nodeploy` until Task 6c, or deploy each task with a note in the ledger and in ROADMAP "Now" that those builds are not for the go-on check? If he doesn't answer: deploy (his rule), and send the note.

**Tell Mike (no wait):** the plan's calls P2-P14 below.

## Global Constraints

**The dead test's code** (tree "Constraints", more "Constraints", ledger):
- No RAM, no stack, no zero page. No `jsr`, `rts`, `pha`, `pla`, `php`, `plp`, `rti`, and no operand below $0100 in any dead-test bank. `deadtest.py --static` covers every new bank.
- **Code that touches RAM on purpose** in phase 1. Each puts back what it changed (more "Constraints" names one more, the cell probes, which come in phase N4):
  - the RAM test: stage B, the no-store RAM test `sbns`, G3's read-back `sbrb`, and `sbdone`'s $3F00 probe (`src/deadtest/main.asm`, `sbdone`);
  - **the frame kernel's $3F00 probe** (`src/deadtest/frame.asm`, row 5, before `WAITLAST 5`). In every frame of every kernel show, in the show bank and every display bank, when bank 1 reads good it writes $55, then $AA, to $3F00, to tell an 8K machine (the `OK8` row). Today it leaves $AA there. From Task 2a it puts back $C0, stage B's last value there (pass 1: byte 0 of page $3F, $00 EOR $3F EOR $FF). So does any $3F00 probe the plain RAM screen gets (Task 4). The kernel must keep the probe: Task 2a's `b-8k` and `b-16k` have the same store, and only it tells them apart on the screen;
  - the machine test's write at $C000 (more "Constraints").

  `--static` lists every instruction in a dead-test bank that writes below $A000, and checks each is one of these (Task 2a).
- **Storage (this plan's form, call P1, question 9).** S = bank 1's bad bits (from Task 8: or the bits it forgot); DDRA = bank 3's; DDRB = bank 2's; PACTL bit 0 = zero page bad; PBCTL bit 0 = the stack bad; PACTL bit 1 and PBCTL bit 1 = G3's code (Task 8, call P10).
  - Only the RAM test writes them; every probe puts them back.
  - A, X, Y, the other flags and which code runs are free.
  - Not one bit of flow state goes in a chip under test (tree "Constraints"; more rule B6).
- **The hand-over's gate is S = 0** (ruling R31: "a CPU-held bit says 'RAM proved this round'").
  - Stage B checks zero page and the stack inside bank 1's mask (`src/deadtest/stageb.asm`, `CHECK $00,$20,DDRA`), so S = 0 means bank 1, zero page and the stack all passed this round's RAM test.
  - Nothing writes S between the end of this round's RAM test and the next round's start.
  - At the round's start the CPU check (Task 9) tests TXS and TSX, and leaves S = $FF on every way out: "not proved" until the RAM test writes it.
  - No key is read from the round's start to the end of its RAM test: the CPU banks, the bracket, the `CPU BAD` show and G1's stop line read none (`--static`, Task 9).
  - `--static` proves no `txs` in any dead, display, read, speech or word bank outside stage B, `sbns`, `sbrb`, `sbdone` and the CPU banks (Task 2a; the list grows with Tasks 2b, 8 and 9).
- Every wait is counted (more rule B4). The one allowed stop is a WSYNC write on an ANTIC that holds RDY (more "Constraints"; fs rule T3), and it comes after the life sign.
- PACTL and PBCTL are written only with bits 5, 4 and 3 set (tree "State and bits").
- **The decimal flag:**
  - it is set for arithmetic only in the CPU check's banks (Task 9);
  - it is set as a node-page bit only from a phrase's first word to its end (question 3);
  - no ADC or SBC runs with it set anywhere else.
- **The V flag:** the page's bit 1 only during a phrase (Task 5a); the hold's mark through a turn's read banks (Task 5b); the console group's "seen up" bit outside phrases (Task 6b, call P6). `PGCLR` clears V and D at every way out of a phrase, so these never meet.
- Interrupts stay off. Every bank keeps its tail. A bank that shows a screen keeps the font.
- Every probe fails on a varying bus (more call 31): `--emptyread noise`, `--nopia`, `--nopokey`, `--nogtia`, `--noantic`.
- **Rulings that bind:**
  - R0: work in place on `rom-id`.
  - R1: a wait that times ANTIC is paced by WSYNC (Task 3 narrows it, gap M0-09).
  - R7: the 8K standalone keeps its uncounted waits.
  - R15: PIA faults are named by address line.
  - R18: STIMER before IRQEN.
  - R19: room for the MiSTer's 2x and 4x turbo.
  - R21: the console runs at 9600.
  - R31.
- **The 8K standalone** (`diag-deadtest`) stays byte for byte as the base. Every change to a shared file (`stageb.asm`, `show.asm`, `frame.asm`, `framemac.asm`, `main.asm`) is fenced with `.ifdef STANDALONE`. It is replaced in phase 5 (tree "Phase 5").
  - `probe.asm` is shared too, but not with the standalone: `show.asm` includes it only outside `STANDALONE` (`.ifndef STANDALONE` / `icl 'probe.asm'`). So it needs no fence. A change to it is re-checked in every bank that includes it: phase 0's `spk-*` checks and the `--static` probe walk.

**Process** (phase 0's plan, "Global Constraints"):
- Build with `python tools/build.py`. It deploys to `_diag` (Mike's rule: deploy before testing; question 10 for the builds before Task 6c). Run nothing else while it builds.
- After every build, every tape and disk and the 8K standalone keep their pre-flight md5s.
- The build rewrites the tracked release files. Before every commit, run `git checkout -- carts cassettes disks disk-set`, and leave the untracked `-v0.16` files alone.
- `disktest.py` runs alone; `allsuites.py` handles that.
- Each task ends with these all PASS:
  - `python tools/deadtest.py`, `--static`, `--layout` and `--words`;
  - `python tools/carttest.py`;
  - the fault suite's every-build set.

  Task 12 ends with `python tools/allsuites.py`.
- Each task's new checks are shown RED on the build before the task, then GREEN.
- Each task names one broken build ("mutant") that its checks must catch; the result goes in the ledger (tree "How vacuity is avoided").
- Local commits only; never push. End every commit message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Models: Opus for implementers and reviewers, Haiku for suite-only agents (ledger, "Models").

**Content:**
- Keep the docs current in the task that changes behaviour, with citations and their URLs:
  - guide "The dead test", "With no RAM at all" and "The PIA's register selects";
  - dev "The dead test" and "The ROM phase (8 Mbit, no RAM)";
  - the tree and more designs' As-built notes;
  - fs's catalogue rows.
- A code the screen or the console names (`RTFM A1`, `RTFM U1`, `RTFM U2`) gets a short guide entry in the task that first sends it, easiest checks first, marked "to be filled out in phase 4" (Tasks 7 and 9).
- Hardware steps for Mike never ask him to pull, swap or burn a chip.
- Each format carries only code it can run. Don't byte-shave tested code; cartridge banks are free. If a dead bank overflows, the new code goes to a new dead bank after the last one, and `DEADN` grows (`tools/build.py`, `DEADN = 5`; Task 9 adds two, and its bank numbers move up past any added before it).
- Friendly signals (orange, pews) are for friendly things only; held inputs are phase N1's.

## Review Focus

1. **A dead chip's bus read as a press** must never go on, at any point of the round:
   - POKEY's SKSTAT on a varying bus;
   - GTIA's CONSOL and TRIG;
   - the PIA's PORTA.

   Tasks 6b and 6c's `nopress-*` checks run each dead chip with noise on five seeds, 200 s, no press.
2. **RAM that goes bad after a round that passed** must refuse the next round's press (R31's stale-bit risk). Task 2a's `gate-warm` and `gate-warm-early`.
3. **POKEY dying in the middle of a kernel line or the RAM screen on an XL/XE.** Its pull-ups read $FF, so IRQST reads 1 for ever. The line or the screen must leave the kernel show. Task 3's `beat-xl-pokeyat`; Task 4's `beat-ram-xl-*`.
4. **A PIA that passes at the round's start and fails at the press** must neither block a good machine nor hand over on unproved RAM. Task 2b's `gate-piadie-ram` and `gate-piadie-zp`.
5. **The decimal flag left set into counted code** (P_TIMER's `sbc`, `CONSEND`'s delay, the plain show's sound) silently changes a count. Task 5a adds the simulator's `decimal:` line and pins it absent in the broad checks, with a mutant shown failing. Each `decimal-*` check also asserts D was set at least once (`dset`), and `decimal-press` presses a key inside a word whose page sets D.
6. **S after the CPU check, and no key before this round's RAM test.** The check uses TXS and TSX; a key read before the RAM test would see that S. Task 9: S = $FF on every way out of the check; `--static`'s no-keys proof over the CPU banks and `DEADBK`'s round start; `cpu-bad-key`.
7. **G3 never names an absent or bad bank, and a bad bank never hides a forgetting one for more than a round.** Task 8: `forgets-noram`, `forgets-16k`, `forgets-8k`, `forgets-b2d4`, `forgets-hole2`, `forgets-warm`, `forgets-b3-b2bad`, `forgets-none*`.
8. **No `OK` for a dead chip on a varying bus,** now that every chip turn runs with POKEY out (rule T2; more call 31). Task 4's `pok-noise-*`; Task 6a's `gti-noise-*`.
9. **The console's last byte not cut** (phase 0's Review Focus 3), for each new `CONSEND`: G1's line (Task 7); `CPU CHECK`, followed at once by the tone's SKCTL and AUDCTL writes; `CPU BAD`; `CPU 6502 PASS` (Task 9). `stop-wsync`, `cpu-pass` and every `cpu-bad-*` assert `!serial: OVERRUN`.
10. **A dropped press never stalls or shortens the round.** Tasks 6b and 6c: every `nopress-*` check asserts `rounds(2, 200)`, the PIA's line (the round's last) and `least_on(10, 200, 4.0)`.

## Calls this plan makes (for the reviewer; tell Mike)

- **P1. Bank 1 moves to S, bank 3 to DDRA** (tree "Constraints", "Storage", said S = bank 3). **Asked: question 9.**
  - Then S alone proves bank 1, zero page and the stack, so the gate needs no PIA read.
  - It is unambiguous in both odd cases: a PIA that dies after the RAM test, and one that comes back after the no-store test.
  - The alternatives (V, or a value of S kept beside bank 3's mask) can't last a round or can be faked (ledger R31's "Fallback: a bit of S").
- **P2. The no-store RAM test.** When the PIA fails its check before the RAM test:
  - the RAM test writes as stage B does and reads back only $0000-$3FFF;
  - its verdict is which code runs, ending as S = $00 (proved) or $FF (not proved);
  - an 8K machine whose $3F00 takes neither $55 nor $AA counts as $0000-$1FFF proved, as `sbdone`'s 8K rule does;
  - the RAM screen then says `RAM: SEE THE PIA LINE`, with no charge and no words: `sbns` proves only $0000-$3FFF, and "RAM pass" would claim banks 2 and 3 (rule T2). It holds as a pass does (Task 2b).
- **P3. P_LINE times WSYNC against POKEY's 15 kHz timer, not VCOUNT** (more "The probes" said VCOUNT). A stuck VCOUNT then still lets the words play (the `wait-vc*` checks prove the words; ledger R8). It runs only after `P_POKEY0` and `P_TIMER` pass, as the voice probe needs POKEY anyway.
- **P4. The kernel show's once-a-frame check is a heartbeat** (more call 4; "The probes": "IRQST bit 2 must still be 1 ... and must fall by the counted limit"):
  - in a line: timers 1+2 joined at 15 kHz time the line (IRQST bit 1); timer 4 alone runs a 160-tick heartbeat (IRQST bit 2);
  - in the RAM screen: timers 3+4 time the notes, the hold and the quiet, as today (`show.asm`, `TIMERX`, `ph_t`, `sd_w`); timer 2 alone, silent, is the heartbeat (IRQST bit 1);
  - each frame reads the heartbeat first: it must have fired since the last frame, and must release when its IRQEN bit is cleared;
  - only then the time: "up" only when its bit reads 0 on 8 reads running and 1 again once its IRQEN bit is cleared. So a varying bus can't end a line at once.

  The design's frame count needs a register the kernel doesn't have.
- **P5. The hold is which code runs** (tree "State and bits": "marked 'hold' in Y"):
  - a display bank is entered with Y bit 6 set for the hold, and runs a second copy of the kernel's end and of the plain show;
  - the bit is then free;
  - a ROM turn's hold re-reads its region with V set, carried through its read banks to the line's choice.
- **P6. The input groups' "seen up" bits:**
  - keyboard: Y bit 7;
  - console (START, fire on stick 1 or 2): the V flag;
  - restart (SELECT, stick down): Y bit 6;
  - OPTION and stick up share the restart bit.

  D is not used for them (more call 30's static proof is then on Y and V only). To keep V and Y free for them:
  - In the RAM screen, Y bits 0-5 are the tune's place: bit 0 the note or its gap, bits 1-5 the position, the pass's hold at positions 16 on (bit 5 set). Every compare on the place masks first (`tya` / `and #$3F` / `cmp`): `ph_n`'s `cpy #$61+2*[PASSN-1]` becomes a compare with `$21+2*[PASSN-1]`. The build stops if the longest code's place passes $3E, so `iny` never carries into bit 6. Today's Y bit 6 (the sound's tick, `show.asm`, "Y carries the state") goes: the speaker's code is its own code from Task 4.
  - In the show bank `skind` runs at every note, with `adc` and `sbc` (`sk_pj adc #T_J1`, `sbc #3`, `sk_k`), and `P_TIMER`'s delay is `sbc #1` (`probe.asm`, `pt_2d`). Both change V. Task 6a rewrites `skind`'s position logic with no ADC or SBC (CMP against per-bank tables indexed by X, ORA, INX and DEX; cartridge only, fenced), and `P_TIMER`'s delay as `lda #1` / `asl` / `bne` (8 turns of 5 cycles, as `PT_D` x 5 today).
  - `CONSEND` (its delay has `sbc`) runs only at a line's or screen's start, before any "seen up" bit is set there.
- **P7. The plain show's RAM lines use the console's wording** (phase 0 plan, Task 6: `RAM PASS`, `NO RAM`, `RAM: ZERO PAGE BAD`, `RAM: STACK BAD`, `RAM: BANK n BAD, BIT b`), so the screen and the console agree letter for letter. more "The two ways to show a line" had `BANK n BIT b BAD`. Also `RAM: SEE THE PIA LINE`, and with POKEY out the phase 0 line `POKEY BAD: BEEPS ON THE SPEAKER` under it.
- **P8. A word stopped by a press hands back node 1 (a keyboard key) or node 2 (START or fire).** The speech bank then probes that chip: the word player knows which input stopped it, and nothing is kept in a chip (tree "State and bits": "the player hands back node 1").
  - Node 2 is today turn 0's end (`build.py` line 635, `RIDD0 = 2`; `rspeak.asm`, `rv_t`). Task 5c moves `RIDD0` to 3.
  - A press dropped at node 1 or 2 starts the lines again from the first turn (`RIDGO`): the node holds neither the turn nor the line. This can't repeat for ever: a phrase starts only when the voice probe (`P_POKEY0`, `P_LINE`, and from Task 6b `P_GTIA`) has just passed with no input held. A chip that then fails the press's probe fails the next voice probe too, so no more phrases start to be cut.
  - So with GTIA out, no phrase starts in phase 1: the word player would stop on the console's false reads. fs row 6f's "words carry it" waits for a word player with no console look (not in this plan; a known gap kept in fs's row 6f).
- **P9. POKEY's chip turn times timer 1 against a CPU-counted wait,** not `WAITFR` (gap M0-09). POKEY's line never rests on ANTIC (fs rule T5). From Task 4 the turn starts with `P_POKEY0` and `P_TIMER`: a fail is `POKEY BAD` (rule T2).
- **P10. G3's code in PACTL bit 1 and PBCTL bit 1,** as result data beside the masks (fs G3 said "which code runs"). Asked with question 7.
- **P11. `CPU CHECK` is sent with no probe before it** (chip-id section 4, "No POKEY probe before the tone"). `CONSEND` polls nothing, so it can't hang, and with POKEY out its bytes go nowhere. It is the one `CONSEND` that runs before POKEY's timer has run this round (phase 0 plan, Task 6, "Needs POKEY").
- **P12. The CPU check leaves S = $FF on every way out,** and no key is read before this round's RAM test.
- **P13. `handover` in every bank but the standalone's** (`src/deadtest/handover.asm`, from `main.asm`). Today only the non-ROM-phase dead banks have it (`main.asm`: `.if [.not .def STANDALONE] .and [.not .def RIDTURN]`), and the speech bank has none.
- **P14. The plain show's time is which code runs:** its outer turns are copies, not a count, so a press's probe (A and X) can't lose it (Task 6c).

## The simulator models and check helpers (made in the task that first needs them)

| Model or helper | What | Task |
|---|---|---|
| `...`, `DB` | in the checks below, `...` stands for `'diag-cart-8mbit.car'`, and `DB` for `DEADBK` read from the build's labels | 1 |
| `rounds(n, t1)` | the cartridge log (`cartridge:` line) enters `DEADBK` at least n times after its first, by t1 | 1 |
| `shown(lo, hi, span, end)` | as today's, its span ending at the bank named `end` (a `build/ridbanks.asm` symbol, read at check time; default bank 0, the hand-over) | 1 |
| `GO8M`, `T_GO` | `['--kb', f'3F:{T_GO}:0.1']`: a fresh key inside a pass's 15 s hold. `T_GO` is the base build's `hand-over at` time on `skel-8m`, less 0.1 s, so the full diag's times stay within 0.1 s of today's in every later task | 1 |
| `T_RS1`, `T_RS1XL`, `T_R2` | 0.5 s into round 1's RAM screen on a good 400/800 and XL/XE; 3 s into round 2's. Measured on the built image from `rounds()`'s entries and the show bank's; named, with a comment | 1 |
| `--storewatch BANK` | armed on each switch from BANK (`DEADBK`) to the show bank: `store set: ddra=$xx ddrb=$xx s=$xx pactl=$xx pbctl=$xx m3f00=$xx` (`m3f00=--` where no RAM answers at $3F00). Disarmed on any entry to BANK, so the round's start (the CPU banks, which change S, Task 9) is never watched. While armed, at each bank switch, if one differs from the last `store set:` (PACTL and PBCTL bits 0 and 1 only): `store: changed at T s (bank b): <old> -> <new>` (the first 8) | 2a |
| `--nopia` reads the machine's empty bus (N13, gap TR-05) | if D2 didn't: on a 400/800, `--emptyread`'s bus, not a fixed $D3 (`tools/sim.py` line 546) | 2a |
| `absent(t0, t1, pattern)` | no screen from t0 to t1 matches pattern | 2b |
| `plainshow(t0, t1)`, `kernelshow(t0, t1)` | every screen from t0 to t1 that shows an OS or chip line has no `ZERO PAGE` row; has one. Each check pairs them with an `ever(...)` of a line in the same window, so neither passes on a blank run | 3 |
| `least_on(t0, t1, secs)` | from the `cartridge:` log: each ROM turn that starts between t0 and t1 - secs lasts at least secs (its line, words and hold) before the next turn's first bank. It reads no screen, so it works with GTIA or ANTIC out | 3 |
| `--nopokeyat SECS` | `--nopokey` from SECS on | 3 |
| `first_note_len(f)` | the first AUDC1 note after the show bank starts lasts at least f of its table length (`sk_lnl`/`sk_lnh`, at 64 kHz) | 4 |
| `ctl543(t1)` | every PACTL and PBCTL write (`$D302`, `$D303` events) after the first has bits 5, 4 and 3 set | 5a |
| the `decimal:` line, `dset(t1)` | the simulator prints `decimal: <opcode> at $pppp, bank b` for every ADC or SBC run with D set, outside `--decimalok BANK:LO-HI,...`; and at the run's end `sed run: N`, the SEDs run outside the CPU banks. `dset` asserts N ≥ 1 | 5a |
| `nobanks(turns, t1)` | the cartridge never enters those turns' display banks (`RIDTB_<T>`) by t1 | 5a |
| `enters(t, dt, sym)` | the cartridge enters the bank named sym (a `build/ridbanks.asm` symbol) within dt after t | 5b |
| CONSOL as a port (SM-GTIA's first half) | a CONSOL read is $0F less the keys held and less bits 0-2 last written 1 (a written 1 drives its line low). Today `tools/sim.py` line 558 returns $0F less the keys, whatever was written, so a good GTIA would fail `P_GTIA`. Self-check: write 7, read 0 with no key; write 0, read 7. The roadmap's SM-GTIA row is split: this half here, collisions and players stay D11 and D19 | 6a |
| `--joy` on stick 2, PORTA by its pins (gap SM-STICK) | `UP2`, `DOWN2`, `LEFT2`, `RIGHT2`, `FIRE3` (TRIG2), `FIRE4` (TRIG3, 400/800 only); a held direction reads 0 at PORTA whatever DDRA and the output register hold (today PORTA returns the output register with DDRA $FF: triage, Task 6) | 6a |
| `roundat(t, dt)`, `no_restart(t0, t1)` | the cartridge enters `DEADBK` within dt after t; it doesn't from t0 to t1 | 6b |
| `ticks(t0, t1, n)` | exactly n speaker beeps (`sim.speaker(events)`) shorter than 10 ms at the life sign's pitch (a half period of 448 CPU cycles, ±10%), starting t0 to t1. Other pitches, such as Task 9's tock, are not counted | 7 |
| `ticks_each_round(n)`, `serial_last(text)` | n ticks (as `ticks` counts them) within 0.4 s of each `DEADBK` entry; the run's last `serial:` line is text | 7 |
| `tock_after_ticks()`, `no_tock()` | a beep at the tock's pitch (Task 9 names it: lower than the ticks) within 0.5 s after the round's three ticks; none within 1 s | 9 |
| `pip(lo, hi)` | on a pass, the bracket's tone (its AUDF1 on AUDC1) is on lo to hi seconds, then AUDC1's volume is 0 | 9 |
| `tones_code(l, s)`, `speaker_code(l, s)` | after the `CPU BAD` line, l long and s short beeps: on POKEY voice 1 (AUDC1/AUDF1 events, as `beep-*` read them); on the speaker (`sim.speaker`) | 9 |
| `tone_on_at_end()` | AUDC1's last write in the run has a volume above 0 | 9 |
| `--cpufault GROUP` | chip-id section 8: one group's instruction made wrong (`FLAGS`, `BRANCH`, `REGISTERS`, `COUNT`, `COMPARE`, `ADD`, `LOGIC`, `SHIFT`, `INDEX`). The wrong result applies only to instructions fetched between `CK_BEG` and `CK_END`, two `cpuchk.asm` labels read from the CPU banks' `.lab` files; the same opcode anywhere else runs right. The run's first line says `cpufault: <GROUP> (made up)` | 9 |
| `--cpustop SECS` or `--cpustop @LABEL` | the CPU stops at SECS, or the first time it fetches LABEL (a `cpuchk.asm` label, from the `.lab` files); the run prints `cpustop: at $pppp` | 9 |
| SEROUT with POKEY out | if D1 didn't: with `--nopokey` (and after `--nopokeyat`'s time) SEROUT writes send nothing, so no `serial:` line | 9 |
| `--cpu nmos\|65c02\|65816\|mixed` | chip-id section 8: the class switch, the 65C02's decimal flags fixed (py65 lacks it: chip-id section 1), REP and SEP on a 65C816 (any other new opcode is a failure), the mixed model | 10 |

Each model gets a docstring line and a self-check in `deadtest.py --static`, as phase 0's did. `unspoken(words, t1)` exists today (`tools/deadtest.py` line 125).

## Where each gap goes

| Task | Gaps |
|---|---|
| 1 | T1-1, B-3h, B-5m, B-8a (no hand-over by itself), RBU-1, M0-01, M0-03, M0-04, MR-1 (stage A's RAM branch gone) |
| 2a | RBU-2, TR-05, T1-6 (the store) |
| 2b | B-4d, RBU-3, T1-7, MR-1 (the hand-over) |
| 3 | T1-4, B-6b, B-7f (the turns), M0-09, M0-33 (`rid_sh`), TR-10 |
| 4 | T1-5, B-6g, B-7f (the RAM screen), M0-28, M0-29, M0-33 (`TIMERX`, `ph_t`, `sd_w`) |
| 5a | T1-2 (the page), TR-04, B-7b, B-4a (spoken), TR-16, T1-6 (PACTL/PBCTL bits) |
| 5b | T1-2 (the hold) |
| 5c | T1-2 (the key bit), TR-19 (the word player's) |
| 6a | SM-STICK, SM-GTIA (CONSOL as a port), M0-02, B-6f (`GTIA BAD` on a varying bus) |
| 6b | T1-3, B-6k, B-6l, B-8a, B-8e, B-4a (going on), TR-01, TR-03, TR-08 |
| 6c | B-6f (the keyboard half), B-8f, TR-02, TR-21, TR-10 (keys in a turn) |
| 7 | B-7h, G1, B-0d |
| 8 | G3 |
| 9 | G5, MR-2 (pulled in from the roadmap's D5 by chip-id) |
| 10 | CID-1, SM-65C02 (from D5) |
| 11 | RBU-4, MR-1 (the suite's font after S) |
| 12 | MORE-CALLS (answers recorded), TR-19 (`docshots`, margins), the phase's deploy and Mike's check |

---

### Task 1: The round loops for every case

Today a good bank sends `sbdone` into stage A, which copies code into RAM (`src/deadtest/main.asm`, `sbdone`). The ROM phase runs only with no RAM anywhere (`src/deadtest/romid/common.asm`, header). Its end goes back to the tune (`RIDEND`). A pass hands over by itself after 15 s (`show.asm`, `spdone`). Stage B runs once, at power-on (fs section 1, "Today", row 3).

**Files:**
- Modify: `src/deadtest/main.asm`
  - `DEADBK`'s `phase`: Y = 0 is `round`, the next round's start;
  - `sbdone`: always to the show bank; stage A's branch goes. Its banks `DEADBK+2`-`+4` stay built and are never entered (tree "Phase 1", "Not run any more").
- Modify: `src/deadtest/show.asm`
  - `spdone`, `sdone` and `ph_n`: a pass's hold, then `RIDGO`; a fault's code once, its words, the ~2 s quiet (`sd_w`), then `RIDGO`, on every machine;
  - the pass phrase;
  - `skr`, `sf_r` and their tune go: they read stage A's results at `$0400+$410`-`$413` (`R_ROMBAD`), which nothing writes any more.
- Modify: `src/deadtest/framemac.asm` (`ISFAULT` without stage A's `$0400+$413` read; `OSROW` and `LIVE` go)
- Modify: `src/deadtest/frame.asm` (rows 9-14 blank in the show bank)
- Modify: `src/deadtest/romid/common.asm` (`RIDEND` to `DEADBK` with Y = 0; the header: the ROM phase runs on every machine)
- Modify: `src/deadtest/text.txt` (`VERDICT PASS RAM -- PASS`, `VERDICT FAULT RAM -- FAULT`)
- Modify: `src/deadtest/words/words.txt` (`ram: RAM`), via `tools/mkwords.py ram`
- Create: `src/deadtest/words/ram.bin`
- Modify: `tools/build.py` (the pass phrase's nodes: `ram`, `pass`)
- Test: `tools/deadtest.py`, `tools/carttest.py` (`GO8M` on every 8 Mbit check that reaches the full diag on a machine that passes: nothing hands over by itself any more)

**Interfaces:**
- Produces:
  - `round`: `DEADBK`'s `$A003` with Y = 0. It sets the chips as `cold` does, then runs stage B.
  - `RIDEND`: `ldx #DEADBK` / `ldy #0` / `jmp XBANK`.
  - The words: `RIDW_ram` and `RIDWI_ram` in `build/ridbanks.asm`.
- Produces (helpers): `rounds(n, t1)`; `shown(lo, hi, span, end)`; `GO8M` and `T_GO`, in `carttest.py`, imported by `deadtest.py`; `T_RS1`, `T_RS1XL` and `T_R2`.

- [ ] **Step 1: Write the failing checks** in `tools/deadtest.py`, in `CHECKS`:

```python
# tree phase 1: every machine comes round, and nothing hands over by itself
'loop-good': ('diag-cart-8mbit.car', [], [rounds(2, 150), ('out', '!hand-over at', 150)]),
'loop-xl': ('diag-cart-8mbit.car', ['--xl'], [rounds(2, 160), ('out', '!hand-over at', 160)]),
'loop-noram': ('diag-cart-8mbit.car', ['--ram', '0'], [rounds(2, 150)]),
'loop-b2d4': ('diag-cart-8mbit.car', ['--stuck', '2:5:0'], [rounds(2, 150), ('out', '!hand-over at', 150)]),
# fs branch 3h: each round's rows are that round's (N10 from 30 s)
'ram-warm': ('diag-cart-8mbit.car', ['--flaky', '2:5:1:30'],
             [(3, 8, 'BANK 2 $4000-$7FFF  OK'), (30, 200, 'BANK 2 $4000-$7FFF  BAD')]),
# fs branch 5m, Mike's rule 9: with RAM, every ROM verdict is the no-RAM reader's
'rom-ram-800': ('diag-cart-8mbit.car', [],
                [ever(re.escape(line('OS $F000', 'REV B NTSC', 'PASS')), 60),
                 ever(re.escape(chipline('PIA', 'OK')), 80), never(r'\$[0-9A-F]{8}', 80)]),
'rom-ram-xl': ('diag-cart-8mbit.car', ['--xl'],
               [ever(re.escape(line('OS $C000', 'REV 2', 'PASS')), 60), never(r'\$[0-9A-F]{8}', 80)]),
'rom-ram-nochip': ('diag-cart-8mbit.car', ['--nochip', 'E000'],   # the line rid8-nochip expects, with RAM
                   [ever(re.escape(line('OS $E000', 'NOT THERE')), 60)]),
# the pass: RAM only, held 15 s as built, then the ROM lines (tree phase 1's pass row)
'show-pass': ('diag-cart-8mbit.car', [],
              [(4, 'RAM -- PASS'), spoken(['ram', 'pass'], 8), ('out', '!hand-over at', 40),
               shown(13.4, 14.6, 15.0, end='RIDFB_MCH')]),
'go-pass-key': ('diag-cart-8mbit.car', ['--kb', '3F:9'], [handed(9, 10)]),
```

  - Retire every check that reads stage A's screen (`a-*`, the `c-*` that run with RAM, `c-live`). Each gets a with-RAM ROM-phase check of the same case, `rid-*-ram` (today's `rid-*` args without `--ram 0`). The commit message lists the pairs.
  - Add `GO8M` to the args of every check that reaches the full diag on a machine that passes:
    - in `deadtest.py`: `skel-8m`, `skel-old8m`, `go-xl-romtrap`, `memtest-*`, `go-board-*`, `go-xl-*`, `go-600xl`, `self-*`, `game-*`;
    - in `carttest.py`: every `diag-cart-8mbit.car` check.

    A check that already presses its own key keeps it.
  - Keep green: `go-b2d4-key`, `go-b2d4-held`, `go-noram`, `go-hole1`, `go-noE000`, `go-noD800`, `go-xl-romtrap`, every `rid-*`, `spk-*`, `speak-*` and `beep-*`.

- [ ] **Step 2: Run them on the base build.**
  - Run: `python tools/deadtest.py loop-good loop-xl loop-noram loop-b2d4 ram-warm rom-ram-800 rom-ram-xl rom-ram-nochip show-pass go-pass-key`
  - Expected: FAIL: hand-overs; stage A's CRC32 rows; one round only.
- [ ] **Step 3: Make the word.** Run `python tools/mkwords.py ram` (espeak-ng 1.52.0, `words.txt`'s settings). If espeak-ng is missing, stop and ask: don't record a stand-in.
- [ ] **Step 4: Implement.**
  - `round` and `RIDEND` as in Interfaces.
  - `sbdone` goes to `DEADBK+1` with Y = 0 on every path. Its 8K rule stays.
  - A pass's hold (`PASSN` = 4, `T_PASSH` = 49750, today's values) ends in `RIDGO`, not `handover`.
  - A pass reads the keys as a fault does (`tick`'s `ANYKEY`, `RAMOK`, Y bit 7): a fresh press with the RAM passed goes on. Today's rule moves; it is rewritten in Task 6b.
  - Rows 9-14 are blank in the show bank. `skr`, `sf_r` and their tune go.
- [ ] **Step 5: Run the checks again.**
  - Build: `python tools/build.py`.
  - Run Step 2's command, then `python tools/deadtest.py`, `python tools/deadtest.py --static`, `--layout`, `--words`, `python tools/carttest.py`.
  - Measure and name `T_RS1`, `T_RS1XL` and `T_R2` on this build.
  - Expected: all PASS. Mutant: `RIDEND` back to the show bank; `loop-*` and `ram-warm` must FAIL.
- [ ] **Step 6: Docs, the catalogue and the commit.**
  - guide "The dead test": one loop on every machine; with RAM the OS chips are named with no RAM (test 1 still gives each chip's CRC32); a pass says "RAM pass", holds 15 s, then the lines; nothing goes on by itself. Re-measure the round's time and give it.
  - The same section: a key during "RAM pass" now goes on at once. The guide's old sentence that a key during "dead test pass" shortens the 15 s (gap TR-19, roadmap question 9) goes: the question no longer arises.
  - dev "The dead test": the loop; stage A not run (its banks leave in phase 3).
  - tree "Phase 1": an As-built line.
  - Flip fs catalogue rows 3h and 5m to green.
  - Restore the release files, then commit: `0.16: the dead test loops for every case: the RAM test every round, then the ROM lines`.

### Task 2a: `P_PIA`, the store in its new places, and its readers

Today stage B stores its results in the PIA before any PIA check (fs section 1, "three places", 1; ledger R17). The hand-over reads them from a PIA not checked at the press (`framemac.asm`, `RAMOK`). Waits for question 9.

**Files:**
- Modify: `src/deadtest/probe.asm` (new `P_PIA fail, rs`)
- Modify: `src/deadtest/stageb.asm`:
  - bank 1 first, into DDRA (lower 8K) and DDRB (upper 8K), then to S;
  - banks 2 and 3 into DDRB and DDRA.
- Modify: `src/deadtest/main.asm` (`sbdone`'s 8K rule on the new layout; its $3F00 probe puts back $C0, `$3F00`'s pass 1 value)
- Modify: `src/deadtest/frame.asm`:
  - row 5 from S, row 7 from DDRA;
  - row 5's $3F00 probe puts back $C0 (`.ifndef STANDALONE`: the standalone keeps its bytes).
- Modify: `src/deadtest/framemac.asm` (`ISFAULT`, `RAMOK` = S is 0, `MASKCOL` and `PICK3` callers)
- Modify: `src/deadtest/show.asm` (`skind`, `spkf`, D1's RAM console line: bank 1 from S, bank 3 from DDRA)
- Modify: `src/deadtest/romid/chips.asm` (`T_PIA` uses `P_PIA`)
- Modify: `tools/sim.py` (`--storewatch`; `--nopia`'s bus, if D2 didn't)
- Test: `tools/deadtest.py` (checks; `--static`: the RAM-writing list and the `txs` list of the Global Constraints)

**Interfaces:**
- Produces `P_PIA fail, rs` (macro, `probe.asm`):
  - uses A and X only (Y carries a line);
  - parks DDRA in X: writes DDRB EOR $FF to DDRA, and DDRB reading that same value is A0 (to `rs`);
  - $55 to DDRA, then `PACTL AND #$2C` must read $28 (it reads $04, DDRA's $55, for A1: to `rs`);
  - DDRA reads $55, then $AA after $AA; `stx DDRA`;
  - the same for DDRB with PBCTL;
  - any other wrong read goes to `fail`;
  - X's value is put back on every way out.

  The signatures are today's (`romid/chips.asm`, `T_PIA`, lines 172-237; more check 2, As built).
- Produces the store of the Global Constraints (call P1).
- Produces `RAMOK target`: `tsx` / `txa` / `bne` past / `jmp target`.
- Produces: no $3F00 probe leaves anything but $C0.
- Consumes: Task 1's `round`.

- [ ] **Step 1: Add `--storewatch BANK` to `sim.py`,** and `--nopia`'s varying bus if the pre-flight found it missing. Each gets a self-check in `--static`.
- [ ] **Step 2: Write the failing checks.** `DB` is `DEADBK`, read from the labels.

```python
# the store (call P1): bank 1 in S, bank 3 in DDRA; the first round's, as stage B leaves it; $3F00 put back
'b-good': (..., ['--storewatch', DB], [('out', 'store set: ddra=$00 ddrb=$00 s=$00 pactl=$38 pbctl=$38 m3f00=$C0')]),
'b-zp': (..., ['--storewatch', DB, '--stuck', '0000-0100:4:1'], [('out', 'store set: ddra=$00 ddrb=$00 s=$08 pactl=$39 pbctl=$38 m3f00=$C0')]),
'b-stack': (..., [..., '--stuck', '0100-0200:1:0'], [('out', 'store set: ddra=$00 ddrb=$00 s=$01 pactl=$38 pbctl=$39 m3f00=$C0')]),
'b-noram': (..., [..., '--ram', '0'], [('out', 'store set: ddra=$FF ddrb=$FF s=$FF pactl=$39 pbctl=$39 m3f00=--')]),
'b-16k': (..., [..., '--ram', '0x4000'], [('out', 'store set: ddra=$FF ddrb=$FF s=$00 pactl=$38 pbctl=$38 m3f00=$C0'),
                                          ever(re.escape('BANK 1 $0000-$3FFF  OK'), 20)]),
'b-8k': (..., [..., '--ram', '0x2000'], [('out', 'store set: ddra=$FF ddrb=$FF s=$00 pactl=$38 pbctl=$38 m3f00=--'),
                                         ever(re.escape('BANK 1 $0000-$1FFF  OK'), 20)]),   # only the kernel's probe tells 8K
'b-hole1': (..., [..., '--hole', '0000-4000'], [('out', 'store set: ddra=$00 ddrb=$00 s=$FF pactl=$39 pbctl=$39 m3f00=--')]),
'b-hole2': (..., [..., '--hole', '2000-4000'], [('out', 'store set: ddra=$00 ddrb=$00 s=$FF pactl=$38 pbctl=$38 m3f00=--')]),
'b-b2d4': (..., [..., '--stuck', '2:5:0'], [('out', 'store set: ddra=$00 ddrb=$10 s=$00 pactl=$38 pbctl=$38 m3f00=$C0')]),
# T1-6, fs rule T7: the store and $3F00 as the RAM test left them at every bank switch, a good machine and a sick one
'store-intact': (..., ['--storewatch', DB], [('out', 'store set:'), ('out', '!store: changed', 150)]),
'store-intact-xl': (..., ['--storewatch', DB, '--xl', '--stuck', '2:5:0'], [('out', '!store: changed', 160)]),
# R31: the gate is S, this round's RAM test
'gate-warm': (..., ['--flaky', '1:3:1:30', '--kb', f'3F:{T_R2}'], [('out', '!hand-over at', T_R2 + 30)]),
'gate-warm-early': (..., ['--flaky', '1:3:1:30', '--kb', '3F:9'], [handed(9, 10)]),
```

  - Every press here lands in a RAM screen: until Task 6b, a turn ignores the keys, and a press there would prove nothing.
  - `gate-warm-early` is the control that shows the gate isn't simply shut.
- [ ] **Step 3: Run them on Task 1's build.**
  - Run: `python tools/deadtest.py b-good b-zp b-stack b-noram b-16k b-8k b-hole1 b-hole2 b-b2d4 store-intact store-intact-xl gate-warm gate-warm-early`
  - Expected: FAIL on the layout and on `m3f00` (the kernel leaves $AA).
- [ ] **Step 4: Implement `P_PIA`, the stage B order, the $3F00 put-backs and every reader.** Keep the standalone's code as it is (`.ifdef STANDALONE`). Add the `--static` lists: every instruction that writes below $A000 is one of the Global Constraints' RAM-touching code; no `txs` outside stage B and `sbdone`.
- [ ] **Step 5: Run the checks again.**
  - Build, then run Step 3's command, `python tools/deadtest.py`, `--static`, `--layout`, `python tools/carttest.py`.
  - Expected: all PASS, with the standalone's md5 unchanged.
  - Mutants: `RAMOK` reading DDRA (`gate-warm` must FAIL); `P_PIA` not putting DDRA back (`store-intact` must FAIL); the kernel's $3F00 probe left at $AA (`store-intact` and `b-good` must FAIL).
- [ ] **Step 6: Docs, the catalogue and the commit.**
  - guide "The keys on a fault": the RAM test of this round decides.
  - dev: the store, the gate in S, the $3F00 put-backs.
  - tree "Constraints", "Storage": an As-built note (P1).
  - Restore the release files, then commit: `0.16: bank 1 in S, the hand-over's gate (R31); P_PIA; $3F00 put back`.

### Task 2b: The PIA proved before the RAM test; the no-store test; the PIA-see screen

With A1 broken from power-on, stage B's results go into a PIA that can't hold them, and they show as RAM faults. With the PIA dead, tree call 14 hands over with no RAM look; Mike's R31 replaces that.

**Files:**
- Modify: `src/deadtest/stageb.asm` (the no-store RAM test `sbns`)
- Modify: `src/deadtest/main.asm` (`round` and `cold`: `P_PIA` before the RAM test, a fail to `sbns`)
- Modify: `src/deadtest/frame.asm`: a second copy of the kernel, assembled from the same source with `NOPIA` defined. It reads no PIA register:
  - row 2 `RAM: SEE THE PIA LINE`; rows 3-7 blank;
  - row 20 blank: neither `PASS` nor `FAULT`;
  - row 22 the keys row by S alone (`KEYS` with S = 0, else `KEYS NORAM`).
  The show bank and every display bank include both copies. Each frame's top runs `P_PIA` (A and X are free there) and draws this frame with one copy or the other. Both end at the same `rdisp`.
- Modify: `src/deadtest/show.asm`:
  - the show's start runs `P_PIA` after the sound probes. A pass: the RAM screen from the store. A fail: the PIA-see screen (Interfaces);
  - once a frame's `P_PIA` fails in a RAM screen, the rest of that screen is the PIA-see screen (which code runs), even if the PIA reads good again: `skind`, the tune and the hold read the store and must not read a dead PIA;
  - the sticks are read only after `P_PIA` passed at that moment.
- Modify: `src/deadtest/romid/turn.asm` (`rdisp`: the sticks only after `P_PIA`)
- Modify: `src/deadtest/text.txt` (`PIASEE - RAM: SEE THE PIA LINE`)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces `sbns`: the no-store RAM test (call P2). It first writes DDRA = DDRB = $FF and PACTL/PBCTL bit 0 = 1, so a PIA that holds after all shows no false OK. It ends in `sbdone` with S = $00 or $FF.
- Produces the PIA-see screen (the kernel show; Task 4 adds its plain form):
  - the `NOPIA` kernel copy;
  - no charge, no tune and no words. `sbns` proves only $0000-$3FFF, and "RAM pass" would claim banks 2 and 3 (rule T2). The PIA's own line, later in the round, is spoken;
  - the console's RAM line `RAM: SEE THE PIA LINE`;
  - a hold of `PIASN` parts of `T_PASSH` on timers 3+4 at 15 kHz, as the pass's hold (`show.asm`, `ph_t`), named in `show.asm`. It is long enough that the checks' presses at 9 s and 12 s land in it (`PASSN` = 4 parts is 12.7 s; the builder measures, and names the count);
  - the keys as a pass's (Task 1's rule until Task 6b); then `RIDGO`.
- Produces: a PIA that dies after the RAM test turns the rows to the PIA line at the next frame, in the RAM screen and in a line.
- Consumes: Task 2a's `P_PIA`, the store and `RAMOK`.

**D3's additions** (the signals design, `docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`; written in by D3's Task 11):
- **FX8's rule made general.** D3's stage A checks the PIA before its machine test and, with the PIA bad, judges no OS: `OS        NOT CHECKED` (ruling R43). Here it is the tree's rule: `P_PIA` runs first, and nothing read through a PIA that failed it (the machine test, port B's switches, the RAM results) gets a verdict; such a line says it wasn't checked, never `BAD` (rule T5).
- **`P_PIA` replaces FX2's gate.** D3's hand-over opens with `P_PIAX ho_go, ho_pia, ho_pia` (`main.asm`'s `handover`, ruling R42); its refusal names the PIA (`show.asm`'s `ho_pia`, R50); row 22 says `NO GO ON (PIA)` (`DT_KEYS_PIA`). With `P_PIA` proved before the RAM test and R31's gate these go: the gate, `ho_pia`, `DT_KEYS_PIA` and its `mkdtext.py --std` entry, and `--static`'s `static_handover` rules with them. The checks that pin the interim (`c-pia-*-key`, `keys-pia-bad`, `ho-pia-names`, `go-pia-late-*`, `go-nopia-noise-*`, `go-overvolt-*`) are rewritten to R31's expectations, and fs 4a, 8e and T8 lose their "interim until phase 1".
- **FX12's round.** D3 only says what happens (ruling R64): with A1 broken from power-on and no RAM the PIA is named once at most, then the round stops: once where the empty bus reads anything (random or $FF), never where it holds the last address byte (covers `rid-pia-a1-noram`, `-xl`, `-xe`, `rid-pia-a1-noram-quiet`, `-xl`). Here the PIA is proved before stage B stores anything in it, so the round goes on. `rid-pia-a1-round` (with `--ram 0 --piaa1 0`; on `BUS800`, on `XL3` with `--floatnoise`, and on the default bus): two rounds, each naming the PIA (`PIA        BAD: REGISTER SELECT` and "pia bad" twice). It fails on the D3 build; D3's covers fail then too and are folded into it.
- **`nopia-noise-round`** (the design's phase 1 checks): RAM good, the PIA out on the machine's own bus (`BUS800`, `XE3`, several seeds): the PIA named, the round goes on, the zero page and stack rows never flicker.

- [ ] **Step 1: Write the failing checks.**

```python
# fs branch 4d, R17: A1 broken from power-on, the PIA named first, no RAM row blamed
'pia-a1-power': (..., ['--piaa1', '0'],
                 [ever('RAM: SEE THE PIA LINE', 10), never(r'\$[0-9A-F]{4}-\$[0-9A-F]{4}  BAD', 120),
                  ever(re.escape(chipline('PIA', 'BAD: REGISTER SELECT')), 120), rounds(2, 200)]),
'pia-a1-power-key': (..., ['--piaa1', '0', '--kb', '3F:9'], [handed(9, 10)]),
'pia-a1-power-noram': (..., ['--piaa1', '0', '--ram', '0', '--kb', '3F:9,3F:60'], [('out', '!hand-over at', 90)]),
# R31: with the PIA out, the gate is this round's no-store RAM test (call P2)
'gate-nopia-ram': (..., ['--nopia', '--emptyread', 'noise', '--kb', '3F:9'], [handed(9, 10)]),
'gate-nopia-noram': (..., ['--nopia', '--emptyread', 'noise', '--ram', '0', '--kb', '3F:9,3F:60'], [('out', '!hand-over at', 90)]),
'gate-nopia-zp': (..., ['--nopia', '--emptyread', 'noise', '--stuck', '0000-0100:4:1', '--kb', '3F:9'], [('out', '!hand-over at', 30)]),
# the PIA passes before round 1's RAM test, dies at 6 s, the press at 12 s in the same RAM screen
'gate-piadie-ram': (..., ['--piaa1', '1', '--piaaat', '6', '--kb', '3F:12'], [handed(12, 13)]),
'gate-piadie-zp': (..., ['--piaa1', '1', '--piaaat', '6', '--stuck', '0000-0100:4:1', '--kb', '3F:12'], [('out', '!hand-over at', 40)]),
# the PIA-see screen: no claim about banks 2 and 3 (rule T2), up while the presses land
'pia-see': (..., ['--nopia', '--emptyread', 'noise'],
            [(T_RS1, 'RAM: SEE THE PIA LINE'), (12, 'RAM: SEE THE PIA LINE'), never('RAM -- ', 20),
             unspoken(['ram', 'pass'], 20), ('out', 'serial: RAM: SEE THE PIA LINE', 10)]),
# a PIA dying after the RAM test turns the rows to the PIA line
'pia-dies-rows': (..., ['--piaa1', '1', '--piaaat', '6'],
                  [(T_RS1, 'BANK 1 $0000-$3FFF  OK'), (8, 'RAM: SEE THE PIA LINE'),
                   ('fn', 14, absent(7, 14, r'BANK [123] \$'))]),
```

  - 6 s and 12 s must fall in round 1's RAM screen, after its words. The builder checks this on the built image; if not, the times move, each with a comment.
- [ ] **Step 2: Run them on Task 2a's build.**
  - Run: `python tools/deadtest.py pia-a1-power pia-a1-power-key pia-a1-power-noram gate-nopia-ram gate-nopia-noram gate-nopia-zp gate-piadie-ram gate-piadie-zp pia-see pia-dies-rows`
  - Expected: FAIL on `pia-a1-power*`, `gate-nopia-ram`, `gate-piadie-zp`, `pia-see` and `pia-dies-rows`.
- [ ] **Step 3: Implement `P_PIA` before the RAM test, `sbns`, the `NOPIA` kernel and the PIA-see screen.** Keep the standalone's code as it is. `--static`: `sbns` joins the RAM-writing and `txs` lists.
- [ ] **Step 4: Run the checks again.**
  - Build, then run Step 2's command, `python tools/deadtest.py`, `--static`, `--layout`, `python tools/carttest.py`.
  - Expected: all PASS, with the standalone's md5 unchanged.
  - Mutants: `sbns`'s verdict always $00 (`gate-nopia-zp` must FAIL); the frame's `P_PIA` dropped (`pia-dies-rows` must FAIL); the PIA-see screen playing the charge (`pia-see` must FAIL).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - guide "The PIA's register selects": A1 from power-on is named now, and no RAM row is blamed (the R17 paragraph goes).
  - guide "The keys on a fault": with the PIA dead a press still goes on only when this round's RAM test proved bank 1, zero page and the stack; the screen then says `RAM: SEE THE PIA LINE`.
  - dev: `sbns`, the `NOPIA` kernel, R31's gate with the PIA out.
  - Flip fs row 4d. Rows 8e and 4a stay known gaps until Task 6b.
  - Restore the release files, then commit: `0.16: the PIA proved before the RAM test; the no-store test; RAM: SEE THE PIA LINE`.

### Task 3: The probes and the plain show in the ROM phase's turns

Today every turn is timed on POKEY (`romid/turn.asm`, `rid_sh`) and drawn by the frame kernel. With POKEY's timer or ANTIC's clock out, the turns can't run (fs branches 6b, 7f).

**Files:**
- Modify: `src/deadtest/probe.asm` (new `P_FRAME fail`, `P_LINE fail`)
- Create: `src/deadtest/lineshow.asm`: written once, included by the show bank and every display bank (gap TR-10: `rid_sh`, `rdisp`, `C_NONE` and `PMCOL` are written twice today). It holds:
  - `KSETUP`, the kernel show's chip set-up (`turn.asm` lines 71-85, `show.asm` lines 94-108 today);
  - `KTIMER lo, hi`, the line's time and the heartbeat (call P4);
  - `KBEAT plain, hb, tm`, the once-a-frame check;
  - `PSHOW`, the plain show;
  - `C_NONE`, `PMCOL`;
  - the `ROW9` comment, moved beside its macro (triage, Task 5: it sat after the old `rphase` `.endif`).
- Modify: `src/deadtest/romid/turn.asm` (`rid_sh`, `rdisp`: the clock probe; `KSETUP`, `KTIMER`, `KBEAT`; the plain show)
- Modify: `src/deadtest/romid/chips.asm` (`T_POK`'s wait counted in CPU cycles, call P9)
- Modify: `tools/build.py`:
  - `build/rtext.asm` gains `rpl`/`rph`, each line's plain display list (the title row, then the line in row 9, in ROM: about 14 bytes a line, more "The two ways to show a line");
  - the chip turns' set defined once: `turn.asm` reads `RIDCHIP_<T>` from `build/ridbanks.asm`;
  - the build stops if `dtop` differs between the display banks' `.lab` files.
- Modify: `tools/sim.py` (`--nopokeyat`; `--noantic` if D2 didn't build it)
- Test: `tools/deadtest.py` (`least_on`)

**Interfaces:**
- Produces `P_FRAME fail` (A, X):
  - 8 pairs of back-to-back VCOUNT reads equal, a differing pair restarting the count, 32 pairs at most;
  - then, two WSYNCs a try and 512 tries at most, VCOUNT steps by 0 or +1, reaches 100 or more, then reads under 8.
- Produces `P_LINE fail` (A, X): run only after `P_POKEY0` and `P_TIMER` pass (call P3):
  - timers 3+4 joined at 15 kHz (AUDCTL $09), a count of 40, STIMER, then IRQEN bit 2;
  - after 32 WSYNCs IRQST bit 2 still reads 1; after 16 more it reads 0;
  - IRQEN and AUDCTL go back to 0.
- Produces the clock probe: `P_FRAME`, then `P_TIMER`. Both pass: the kernel show. Either fails: the plain show.
- Produces `KTIMER lo, hi`:
  - AUDCTL $11 (timers 1+2 joined, 15 kHz);
  - the line's count on AUDF1/AUDF2 (`T_SHOW` 23549, `T_HOLD` 47099, `turn.asm`'s);
  - AUDF4 = 159, the heartbeat (10.2 ms; the first look comes at least 14 ms after STIMER, which is written right before `frame`'s top wait);
  - STIMER, then IRQEN $06 (R18's order).
- Produces `KBEAT plain, hb, tm` (hb, tm: IRQST masks; a line's are hb = 4, timer 4, and tm = 2, timers 1+2; Task 4 uses hb = 2, tm = 4 in the RAM screen), after each frame:
  1. **the heartbeat first:** IRQST `hb` reads 0 (it fired since the last frame); IRQEN without `hb`, then `hb` reads 1; IRQEN as it was;
  2. **then the time:** `tm` reads 1: not up, another frame. `tm` reads 0: it must read 0 on 8 reads running, then, with IRQEN without `tm`, read 1: the time is up;
  3. anything else is a miss: a jump to `plain` with the line's rest counted.

  On a varying bus step 1 passes about 1 frame in 4, and step 2's "up" about 1 time in 2^9, so a line can't end early by chance.
- Produces `PSHOW` (Y the line):
  - the title and line Y from `rpl`/`rph`, drawn by ANTIC alone;
  - counted in A as an 8-bit LFSR (`asl` / `bcc` / `eor #$1D`, period 255) and in X: no ADC or SBC, so the counts hold with D set;
  - **outer turns as code** (call P14): `PS_N1` and `PS_N2` copies of one outer turn (about 0.19 s each, A and X its inner counts) for the line's 1.5 s and 3 s; the time is the number of copies, never a register;
  - the counts measured in the simulator, with ANTIC drawing and not, and written beside the constants;
  - after each copy, a place for the keys (Task 6c fills it in).
- Produces: `T_POK` times timer 1 against a CPU-counted wait (call P9).
- Consumes: Task 2a's `P_PIA`.

- [ ] **Step 1: Add `--nopokeyat SECS`** (and `--noantic`, if missing) with self-checks, and the `least_on` helper.
- [ ] **Step 2: Write the failing checks.**

```python
# fs branch 6b, 7f: ANTIC's clock out, every turn in the plain show, the round goes on
'plain-vc0-noram': (..., ['--ram', '0', '--vcountstuck', '0'],
                    [ever(re.escape(line('OS $D800', 'REV A/B, ANY', 'PASS')), 90),
                     ever(re.escape(chipline('PIA', 'OK')), 150), plainshow(10, 150), rounds(2, 220)]),
'plain-noantic': (..., ['--ram', '0', '--noantic'],
                  [('out', 'serial: ' + chipline('ANTIC', 'BAD'), 220), rounds(2, 220),
                   ('out', 'serial: ' + chipline('POKEY', 'OK'), 220)]),            # M0-09, call P9
'plain-noantic-noise': (..., ['--ram', '0', '--noantic', '--emptyread', 'noise'], [rounds(2, 220), least_on(10, 220, 4.0)]),
# call P4: POKEY gone in a kernel line; an XL/XE's $FF reads IRQST at 1 for ever
'beat-xl-pokeyat': (..., ['--xl', '--ram', '0', '--nopokeyat', '20'],
                    [rounds(2, 240), plainshow(25, 240), ever(re.escape(chipline('PIA', 'OK')), 240), least_on(25, 240, 4.0)]),
# the same on a varying bus: the heartbeat read first, the time's end confirmed, so no line ends early
'beat-800-pokeyat': (..., ['--ram', '0', '--nopokeyat', '20', '--emptyread', 'noise'],
                     [rounds(2, 240), least_on(25, 240, 4.0), ever(re.escape(chipline('PIA', 'OK')), 240)]),
# a good POKEY never drops to the plain show, at 1x, 2x and 4x (R19)
'beat-good': (..., ['--ram', '0'], [kernelshow(10, 150), ever(re.escape(chipline('PIA', 'OK')), 150)]),
'beat-good-turbo2': (..., ['--ram', '0', '--turbo', '2'], [kernelshow(10, 150), ever(re.escape(chipline('PIA', 'OK')), 150)]),
'beat-good-turbo4': (..., ['--ram', '0', '--turbo', '4'], [kernelshow(10, 150), ever(re.escape(chipline('PIA', 'OK')), 150)]),
```
- [ ] **Step 3: Run them on the base build.** Run: `python tools/deadtest.py plain-vc0-noram plain-noantic plain-noantic-noise beat-xl-pokeyat beat-800-pokeyat beat-good beat-good-turbo2 beat-good-turbo4`. Expected: FAIL on everything but `beat-good*`, which must already PASS.
- [ ] **Step 4: Implement** `P_FRAME`, `P_LINE`, `lineshow.asm`, the clock probe in `rid_sh` (Y the line, as now), `KBEAT` in `rdisp`, and `T_POK`'s counted wait. `rid_sh`'s set-up writes STIMER before IRQEN (gap M0-33). The voice probe in `rd_n` (a phrase only after `P_POKEY0`, `P_LINE`, and no input held) is the words' gate from now on.
- [ ] **Step 5: Run the checks again.**
  - Build, then run Step 3's command, `python tools/deadtest.py`, `--static`, `--layout`, `--words`.
  - Rewrite the `wait-vc*` and `rid-antic` checks for the plain show: the words still heard (call P3), the lines seen in the plain show. Their comments say why.
  - Expected: all PASS.
  - Mutants: `KBEAT` always passing (`beat-xl-pokeyat` must FAIL); `KBEAT`'s time read once, before the heartbeat (`beat-800-pokeyat` must FAIL); `P_FRAME`'s pairs rule dropped (`plain-noantic-noise` must FAIL).
- [ ] **Step 6: Docs, the catalogue and the commit.**
  - guide "With no RAM at all": the two shows; with ANTIC or POKEY out each line shows plain, for a counted time, unspoken.
  - dev "The ROM phase": `lineshow.asm`, the probes, the heartbeat, P9, P14.
  - more "The probes": As built.
  - Flip fs rows 6b and 7f (the turns' half).
  - Restore, then commit: `0.16: the probes and the plain show: every turn goes on with ANTIC or POKEY out`.

### Task 4: The RAM screen's two shows, its heartbeat and its sound steps

Today, with POKEY out, the show bank runs `spk_loop` round after round and never reaches the ROM lines with no RAM (`show.asm`, "The speaker"; guide "With POKEY out"; fs branch 6g). The RAM screen is always the kernel. Its notes, the 15 s hold and the quiet wait on timers 3+4 (`show.asm`, `TIMERX`, `snd`, `ph_t`, `sd_w`) with no heartbeat: POKEY dying there on an XL/XE ($FF) leaves `snd` waiting for ever. Phase 1 makes the round reach POKEY's chip turn with POKEY out, where `T_POK` passes when RANDOM varies in 16 reads and IRQST bit 0 reads 0 once (`romid/chips.asm`, `T_POK`): on a varying bus that is `POKEY OK` about one round in two.

**Files:**
- Modify: `src/deadtest/show.asm`:
  - `show`'s start: `P_POKEY0`, `P_TIMER`, then the clock probe (`P_FRAME`, `P_TIMER`);
  - the plain RAM screen: one line (call P7), with `RAM: SEE THE PIA LINE` when `P_PIA` fails, and the speaker's line under it when the sound is on the speaker;
  - the RAM code by tones or the speaker in counted loops, the tune's position logic shared (`skind`), then `RIDGO`;
  - the heartbeat (Interfaces): timer 2 alone, beside `TIMERX`, `ph_t` and `sd_w`; `KBEAT` in `snd`'s and `rsnd`'s place;
  - `spk_loop` goes;
  - `TIMERX`, `ph_t`, `sd_w` write STIMER before IRQEN (M0-33);
  - if the plain RAM screen tells an 8K machine by $3F00, its probe puts back $C0 (Global Constraints).
- Modify: `src/deadtest/lineshow.asm` (the plain show's sound loop: kind X on POKEY voice 1 or on CONSOL bit 3)
- Modify: `src/deadtest/romid/chips.asm` (`T_POK` starts with `P_POKEY0` and `P_TIMER`; a fail is `RT_POK_BAD`, call P9)
- Modify: `src/deadtest/text.txt` (the RAM lines of call P7, as `RAMP` variants)
- Modify: `tools/deadtest.py` (`static_speaker` walks from the plain show's start label to its end label, `PS_END`, gap M0-29)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces the sound steps for the RAM code (more "The sound"; gap T1-5):

  | When | The RAM screen gives |
  |---|---|
  | `P_PIA` failed before the RAM test (`sbns` ran) | no tune and no words: the PIA-see screen's quiet hold (Task 2b), in the kernel show or, with POKEY or the clock out, the plain show counted |
  | `P_POKEY0`, `P_LINE` and no input held all pass | the tune, then the words |
  | only POKEY passes | the tune alone; a counted tune in the plain show |
  | POKEY fails | the code on the speaker: a fault's code, never the charge under the speaker's line (D3's FX1, ruling R41: `spk_note` has no tones for the charge kinds; the plain show's sound loop keeps that, and `--static`'s `static_spk_charge` walks it) |

  The POKEY rows play on the speaker too: the more design's "The sound", as D3 amended it, is "always both" (the signals design's G7).

- Produces the RAM screen's heartbeat (call P4):
  - timer 2 alone, silent (AUDC2 0): AUDF2 = 255 at 64 kHz while a note or gap runs (`TIMERX`'s AUDCTL $08: 4.0 ms); AUDF2 = 159 at 15 kHz in the hold and the quiet (`ph_t`, `sd_w`: AUDCTL $09, 10.2 ms). Both are under a frame. Voice 1 keeps the tune's note;
  - IRQEN $06; `KBEAT` with hb = 2 (timer 2, IRQST bit 1) and tm = 4 (timers 3+4, IRQST bit 2) after each frame;
  - a miss: the rest of the RAM screen in its plain form, counted (the POKEY-fails row: the code on the speaker; a pass's line held), then `RIDGO`.
- Produces: the plain show's beep lengths taken from `sk_lnl`/`sk_gpl`'s units by named constants. The assembler stops (`.error`) if one differs (gap M0-28).
- Produces `T_POK` (call P9, rule T2): `P_POKEY0`, then `P_TIMER`; either fails: `POKEY BAD`. Then today's RANDOM and timer 1 checks, with Task 3's counted wait.
- Consumes: Task 3's `P_FRAME`, `P_LINE`, `PSHOW` and `KBEAT` (with the RAM screen's timers, not `KTIMER`); Task 2b's PIA-see screen.

**D3's additions** (the signals design's "Loop the other chip tests after a fault"; written in by D3's Task 11):
- **One code per failed part** (its point 1, rule G12). With RAM the round plays one code and one phrase per failed part, in the tree's order, not the first only. The position is where the code sits in the linear round: no counter, no flag in a chip. (D3 plays the first only: `show.asm`'s `skr` takes `R_ROMBAD`'s lowest set bit.)
- **Each no-RAM line gains a code** (point 2): its row 20-29 code (the design's "Every code, in one table"), with its part colour on the flash.
- **G9 holds** (point 3): with RAM, the good lines are shown and sent to serial, not spoken.
- **The checks the design names**, beside Step 1's: `plain-nopokey-ram` (`--nopokey`, and `--pokeyt4dead`, RAM good; with `-xl`): every OS line and chip line shows each round, each line's code on the speaker, never the charge; `round-two-chips` (`--pokeydead --gtiadead`, RAM good): both codes and both phrases each round, in the tree's order. (`plain-nopokey-noram` is in Step 1; `pia-a1-power` and `nopia-noise-round` are Task 2b's.)

- [ ] **Step 1: Write the failing checks.**

```python
# fs branch 6g: POKEY out with no RAM: the ROM and chip lines still come, plain; the code on the speaker
'plain-nopokey-noram': (..., ['--ram', '0', '--nopokey'],
                        [(10, 'NO RAM'), (10, SPKLINE), toggles(2, 15, 200),
                         ever(re.escape(line('OS $D800', 'REV A/B, ANY', 'PASS')), 90),
                         ever(re.escape(chipline('POKEY', 'BAD')), 150), rounds(2, 260)]),
'plain-nopokey-xl': (..., ['--xl', '--ram', '0', '--nopokey'], [ever(re.escape(line('OS $C000', 'REV 2', 'PASS')), 90), rounds(2, 260)]),
# P9, rule T2: a dead POKEY on a varying bus is never OK (its turn now runs with POKEY out). No serial: POKEY is out
**{f'pok-noise-s{n}': (..., ['--ram', '0', '--nopokey', '--emptyread', 'noise', '--seed', str(n)],
                       [ever(re.escape(chipline('POKEY', 'BAD')), 260), never(re.escape(chipline('POKEY', 'OK')), 260),
                        ('out', '!serial: ' + chipline('POKEY', 'OK'), 260), rounds(2, 260)]) for n in range(1, 6)},
# the RAM screen plain with VCOUNT stuck: the line, the tune counted, the words still heard (call P3)
'ram-plain-vc0': (..., ['--ram', '0', '--vcountstuck', '0'], [(10, 'NO RAM'), spoken(['no_ram'], 25)]),
'ram-plain-b2d4-vc0': (..., ['--stuck', '2:5:0', '--vcountstuck', '0'], [(10, 'RAM: BANK 2 BAD, BIT 4')]),
'ram-plain-pia': (..., ['--nopia', '--emptyread', 'noise', '--vcountstuck', '0'], [(10, 'RAM: SEE THE PIA LINE')]),
# call P4 in the RAM screen: POKEY gone there on an XL/XE ($FF: IRQST reads 1 for ever)
'beat-ram-xl-pass': (..., ['--xl', '--nopokeyat', str(T_RS1XL)], [rounds(2, 260), ('out', '!hand-over at', 260)]),
'beat-ram-xl-b2d4': (..., ['--xl', '--stuck', '2:5:0', '--nopokeyat', str(T_RS1XL)], [rounds(2, 260)]),
'beat-ram-xl-noram': (..., ['--xl', '--ram', '0', '--nopokeyat', str(T_RS1XL)], [rounds(2, 260)]),
# M0-33: the tune's first note full length after the probes (sd_w, ph_t, TIMERX STIMER-first)
'tune-first-note': (..., ['--stuck', '2:5:0'], [('fn', 10, first_note_len(0.9))]),
```

  Keep `spk-*` green, rewritten where they expected `spk_loop`'s screen: their speaker counts (`beeps`) stay as they are.
- [ ] **Step 2: Run them on the base build.** Run: `python tools/deadtest.py plain-nopokey-noram plain-nopokey-xl pok-noise-s1 pok-noise-s2 pok-noise-s3 pok-noise-s4 pok-noise-s5 ram-plain-vc0 ram-plain-b2d4-vc0 ram-plain-pia beat-ram-xl-pass beat-ram-xl-b2d4 beat-ram-xl-noram tune-first-note`. Expected: FAIL.
- [ ] **Step 3: Implement** the show bank's two shows, the heartbeat, the sound steps, `T_POK`'s probes and the shared beep-length constants.
- [ ] **Step 4: Run the checks again.**
  - Build, then run Step 2's command, `python tools/deadtest.py`, `--static`, `--layout`, `--words`.
  - Expected: all PASS.
  - Mutants: the plain show's loop count zero (more "The checks", broken builds; `plain-nopokey-noram`'s `toggles` must FAIL); `T_POK` without its probes (`pok-noise-*` must FAIL on at least one seed); the RAM screen's heartbeat always passing (`beat-ram-xl-*` must FAIL).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - guide "With POKEY out": the round now goes on to every line, plain, with the code on the speaker each round.
  - dev: the RAM screen's two shows and its heartbeat.
  - more check 3: As built (phase 0c's loop replaced).
  - Flip fs rows 6g and 7f.
  - Restore, then commit: `0.16: the RAM screen's two shows, its heartbeat and its sound steps; POKEY out no longer stops the round`.

### Task 5a: No flow state in the PIA: the node page in V and D

Today a phrase's node page is in PACTL and PBCTL bit 4 (`romid/common.asm`, `RIDPGSET`), "in the ROM phase" in PACTL bit 1 (`RIDGO`), and "a key stopped the word" in PBCTL bit 1 (`speak.asm`). With no PIA most lines aren't spoken (guide "With no RAM at all"; fs branch 4a, 7b). The word player's `sp_key` uses `sbc #1` (`speak.asm`, `sp_key`), which would run with D set. Waits for question 3.

**Files:**
- Modify: `src/deadtest/romid/common.asm` (`RIDPGSET` and `RIDPG0` become `PGSET` and `PGCLR`, on V and D; `RIDGO` and `RIDEND` write no PIA bit)
- Modify: `src/deadtest/romid/rspeak.asm`:
  - the page from V, then D via `PGREAD`;
  - the RAM screen's phrases join its node space;
  - node 1 (a press stopped a word): `RAMOK` → `handover`, else `RIDGO`. No PIA bit. (No probe yet: Task 6b.)
- Create: `src/deadtest/handover.asm`: `handover`, moved from `main.asm` as it is. `main.asm` includes it where it was; `rspeak.asm` includes it (call P13).
- Modify: `src/deadtest/speak.asm`:
  - `sp_key` without `sbc`: X counts the level down, `sta WSYNC` unrolled `WRAMP` = 10 times a step;
  - no PBCTL bit; `sp_back` goes to the speech bank (every phrase through it).
- Modify: `src/deadtest/show.asm` (`spk_n`, `spkf`, `sd_ff`: no PIA bit; every phrase through the speech bank)
- Modify: `tools/build.py` (`rid_speech_asm`: the RAM screen's phrases in the pages)
- Modify: `tools/sim.py` (the `decimal:` line, `--decimalok`, the `sed run:` line)
- Test: `tools/deadtest.py` (`--static`: the word banks and the speech bank have no `bit`, `adc`, `sbc`, `clv`, `sed`, `cld`, `plp` or `rti` outside `PGREAD`, `PGSET` and `PGCLR`)

**Interfaces:**
- Produces `PGSET`: the page's bit 1 to V (`bit` on a ROM byte with bit 6 set, or `clv`) and bit 0 to D (`sed` or `cld`). It runs right before a phrase's first word. D is set for pages 1 and 3.
- Produces `PGREAD lo1, hi1`:
  - first `bvs`;
  - then D through `lda #$09` / `clc` / `adc #$01` / `cmp #$10` (decimal $10, binary $0A);
  - then V put back as it was;
  - the only ADC run with D set outside the CPU check's banks (`--decimalok` lists it).
- Produces `PGCLR`: `cld` and `clv` at every way out of a phrase.
- Produces: PACTL and PBCTL written only with bits 5, 4 and 3 set; bits 1 and 4 hold no flow state.
- Consumes: Task 3's `KBEAT`; Task 4's RAM screen.

- [ ] **Step 1: Add the `decimal:` line, `--decimalok` and `sed run:` to `sim.py`,** with a self-check (a hand-made `sed` / `adc` prints it).
- [ ] **Step 2: Write the failing checks.** `T_ODDWORD` is a time inside a word of the first turn whose `RIDPG` (`build/rtext.asm`) has bit 0 set, on a good 400/800 with RAM, measured from the cartridge log. It is a named constant with that turn's name in its comment. If no page has bit 0 set, D is never a page bit: `dset` and `decimal-press` say so, and the coordinator decides.

```python
# fs branch 4a, 7b: every line spoken with no PIA (the page no longer in it)
'speak-nopia-noram': (..., ['--ram', '0', '--nopia', '--emptyread', 'noise'],
                      [said(line('OS $D800', 'REV A/B, ANY', 'PASS'), ['d', 'pass'], 60),
                       said(chipline('PIA', 'BAD'), ['pia', 'bad'], 160), nobanks(['XC0', 'XD8', 'XE0', 'XF0'], 160)]),  # TR-16
'speak-nopia-xl': (..., ['--xl', '--ram', '0', '--nopia'], [said(line('OS $E000', 'REV 2', 'PASS'), ['e', 'pass'], 80)]),
'speak-piaa0': (..., ['--ram', '0', '--piaa0', '0'], [said(chipline('ANTIC', 'OK'), ['antic', 'pass'], 120)]),
# T1-6, TR-04: PACTL and PBCTL written only with bits 5, 4 and 3 set; bit 4 never cleared
'ctl543-good': (..., [], [ctl543(150)]),
'ctl543-noram': (..., ['--ram', '0'], [ctl543(150)]),
'ctl543-xl': (..., ['--xl', '--stuck', '2:5:0'], [ctl543(160)]),
# Review Focus 5: no ADC or SBC with D set, anywhere in a round; and D was set as a page bit
'decimal-good': (..., [], [('out', '!decimal:', 150), dset(150)]),
'decimal-noram': (..., ['--ram', '0'], [('out', '!decimal:', 150), dset(150)]),
'decimal-nopia': (..., ['--ram', '0', '--nopia'], [('out', '!decimal:', 150), dset(150)]),
# a key inside a word whose page sets D, RAM good: the stop runs with no ADC or SBC under D, and goes on
'decimal-press': (..., ['--kb', f'3F:{T_ODDWORD}'], [('out', '!decimal:', T_ODDWORD + 2), handed(T_ODDWORD, T_ODDWORD + 1)]),
```

  - Rewrite `rid-nopia` and `ridx-nopia` with `nobanks`.
  - Retire `nobit1` (bit 1 is no longer flow state): `ctl543` replaces it.
- [ ] **Step 3: Run them on Task 4's build.** Run: `python tools/deadtest.py speak-nopia-noram speak-nopia-xl speak-piaa0 ctl543-good ctl543-noram ctl543-xl decimal-good decimal-noram decimal-nopia decimal-press`. Expected: FAIL on the speech, `ctl543` and `dset`.
- [ ] **Step 4: Implement.**
- [ ] **Step 5: Run the checks again.**
  - Build, then run Step 3's command, `python tools/deadtest.py`, `--static`, `--layout`, `--words`.
  - Expected: all PASS.
  - Mutants: a `sed` left before `P_TIMER` (`decimal-*` must FAIL); `PGSET` writing PACTL bit 4 (`ctl543-*` must FAIL); `PGSET` never setting D (`dset` must FAIL).
- [ ] **Step 6: Docs, the catalogue and the commit.**
  - guide "With no RAM at all": every line is spoken with no PIA too (the paragraph that said most are not goes).
  - dev "The ROM phase": the pages in V and D, `PGREAD`, `handover.asm`.
  - tree "State and bits": As built (the page).
  - Flip fs row 7b; row 4a's spoken half.
  - Restore, then commit: `0.16: no flow state in the PIA: a phrase's page in V and D`.

### Task 5b: The hold worked out again

Today the hold rests on the node page and the turn's end node (tree "State and bits", "the line to show again for the 3 s hold").

**Files:**
- Modify: `src/deadtest/romid/turn.asm` (the hold, call P5: Y bit 6 at entry; a second copy of the kernel's end and of `PSHOW`; a chip turn's check run again)
- Modify: `src/deadtest/romid/logic.asm` (each read chain's end reads V before any `adc`; V set means Y bit 6 into the display bank)
- Modify: `src/deadtest/romid/rspeak.asm` (a line's last node: the hold, V set, to the turn's first bank)
- Test: `tools/deadtest.py` (`enters`; `--static`: the read banks have none of `adc`, `sbc`, `bit`, `clv` before their end macro)

**Interfaces:**
- Produces: a display bank entered with Y bit 6 set is the hold, and runs its hold copies. Inside, Y = the line only (bits 6 and 7 free for Task 6b).
- Produces: a chip turn's hold runs its check again; a ROM turn's hold reads its region again.
- Consumes: Task 3's `PSHOW` and `KBEAT`; Task 5a's `PGCLR` (V clear at the phrase's end, then set for the hold).

- [ ] **Step 1: Write the failing checks.** `T_POKWORD` and `T_POKWORDXL`: a time inside POKEY's line's phrase on a 400/800 and an XL/XE with no RAM, measured on the built image from the `cartridge:` log. Named constants, with a comment. `FIRSTBK`: the first turn's first bank, from `build/ridbanks.asm`.

```python
# P5: the hold works the line out again (POKEY gone between the line and its hold).
# An XL/XE: its $FF bus reads SKSTAT bit 2 as 1, no key, so the word plays out
'hold-recheck': (..., ['--xl', '--ram', '0', '--nopokeyat', str(T_POKWORDXL)],
                 [(T_POKWORDXL - 2, T_POKWORDXL, chipline('POKEY', 'OK')),
                  (T_POKWORDXL, T_POKWORDXL + 8, chipline('POKEY', 'BAD'))]),
# its 400/800 twin: the empty bus ($D2) reads SKSTAT bit 2 as 0, a key. The word stops (node 1), no RAM:
# the lines start again from the first turn, and the round goes on
'hold-recheck-800': (..., ['--ram', '0', '--nopokeyat', str(T_POKWORD)],
                     [('fn', T_POKWORD + 2, enters(T_POKWORD, 1.0, FIRSTBK)), rounds(2, T_POKWORD + 260),
                      ever(re.escape(chipline('POKEY', 'BAD')), T_POKWORD + 260)]),
```

- [ ] **Step 2: Run them on Task 5a's build.** Expected: `hold-recheck` FAILs (the hold shows the line's old result).
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again.**
  - Build, then the new checks, `python tools/deadtest.py`, `--static`, `--layout`, `--words`.
  - Expected: all PASS.
  - Mutant: the hold reusing the line's result instead of reading again (`hold-recheck` must FAIL).
- [ ] **Step 5: Docs and the commit.**
  - guide "With no RAM at all": the hold shows the line read again.
  - dev "The ROM phase": the hold as code (P5).
  - tree "State and bits": As built (the hold).
  - Restore, then commit: `0.16: the hold reads its line again`.

### Task 5c: The word player: node 1 and node 2

Today any key, START or fire stops a word as node 1 (`speak.asm`, `WPAGE`: SKSTAT, CONSOL bit 0, TRIG0). Node 2 is turn 0's end (`tools/build.py` line 635, `RIDD0 = 2`; `rspeak.asm`, `rv_t`: `ldx rid_nx-RIDD0,y`).

**Files:**
- Modify: `src/deadtest/speak.asm` (the stopping input picks node 1 (SKSTAT bit 2, a keyboard key) or node 2 (CONSOL bit 0, TRIG0, TRIG1), call P8)
- Modify: `src/deadtest/romid/rspeak.asm` (node 2 as node 1 until Task 6b)
- Modify: `tools/build.py`:
  - `RIDD0` = 3; `RIDN0` moves with it (`rspeak.asm` already stops if `RIDN0` isn't `RIDD0 + RIDTN`);
  - the build stops if node 1 or 2 is any turn's end node or any page's node;
  - `W_*` sizes generated, not hand-kept.
- Test: `tools/deadtest.py` (TR-19's items below)

**Interfaces:**
- Produces: a word stopped by a press hands back Y = 1 (keyboard) or Y = 2 (START or fire) to the speech bank.
- Consumes: Task 5a's speech bank and `handover.asm`.

- [ ] **Step 1: Write the failing checks.** `T_WORD`: a time inside OD8's first word on a good 400/800 with RAM, measured on the built image, named with a comment (gap TR-21).

```python
# P8: a key stops a word as node 1, START or fire (TRIG0, TRIG1) as node 2; node 2 is no turn's end
'go-key-word': (..., ['--kb', f'3F:{T_WORD}'], [handed(T_WORD, T_WORD + 1)]),
'go-start-word': (..., ['--con', f'START:{T_WORD}'], [handed(T_WORD, T_WORD + 1)]),
'go-fire2-word': (..., ['--joy', f'FIRE2:{T_WORD}'], [handed(T_WORD, T_WORD + 1)]),
```

- [ ] **Step 2: Run them on Task 5b's build.** Expected: `go-fire2-word` FAILs (TRIG1 isn't read).
- [ ] **Step 3: Implement.** The word-player items of gap TR-19 go in with the rewrite:
  - a key cut at a bank seam ends at level 0 (a `quiet()` check across a seam word);
  - the seam's 100-cycle limit shown to bite by one mutant;
  - `--words`' ramp check over `steps[:RAMP-1]`;
  - the "7.85 kHz" comments corrected to 15.7 kHz.
- [ ] **Step 4: Run the checks again.**
  - Build, then the new checks, `python tools/deadtest.py`, `--static`, `--layout`, `--words`.
  - Expected: all PASS.
  - Mutants: `RIDD0` left at 2 with node 2 sent (`go-start-word` must FAIL: turn 1 starts instead); the seam's mutant (TR-19).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - dev "The ROM phase": node 2 (P8), `RIDD0` 3.
  - tree "State and bits": As built (the key bit gone).
  - Restore, then commit: `0.16: the word player hands back which input stopped it; RIDD0 3`.

### Task 6a: The simulator's inputs, `P_GTIA`, and no V in the kernel or the tune

Today the kernel keeps the verdict's colour in V (`frame.asm`, `bit dtop`: gap M0-02; ledger R10). `skind` and `P_TIMER` change V (call P6). The simulator's CONSOL doesn't act as a port (`tools/sim.py` line 558), so a good GTIA would fail `P_GTIA`. `T_GTI` can pass on a varying bus (`romid/chips.asm`, `T_GTI`: the PAL bits, then P0PF set and clear).

**Files:**
- Modify: `tools/sim.py` (CONSOL as a port; SM-STICK, as in the table above; `--nogtia` if D2 didn't build it)
- Modify: `src/deadtest/probe.asm` (new `P_GTIA fail`; `P_TIMER`'s delay as `lda #1` / `asl` / `bne`)
- Modify: `src/deadtest/frame.asm` (row 20's colour worked out after `WAITLAST 20`, as the other rows'; no `bit dtop`, no V; fenced)
- Modify: `src/deadtest/show.asm` (`skind`'s position logic with no ADC or SBC: CMP against per-bank tables indexed by X, ORA, INX, DEX; fenced)
- Modify: `src/deadtest/romid/chips.asm` (`T_GTI` starts with `P_GTIA`; a fail is `RT_GTI_BAD`)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces `P_GTIA fail` (A only):
  - CONSOL 7, then `CONSOL AND 7` reads 0 on 8 reads running;
  - CONSOL 0, then `CONSOL AND 7` is nonzero within 8 reads;
  - CONSOL bit 3 written 0 both times.
- Produces: no `adc`, `sbc`, `bit` or `clv` in the cartridge's kernel, `skind`, `P_TIMER`, `P_GTIA`, `P_PIA` or `P_POKEY0` (`--static`).
- Produces: `skind` gives the same kind at every place as today's, for each first bad bank 1-3, its lowest bit 0-7, and a pass.

- [ ] **Step 1: Add CONSOL as a port, SM-STICK and `--nogtia`** with self-checks. Note in the roadmap that its SM-GTIA row is split (this half here).
- [ ] **Step 2: Write the failing checks.**

```python
# rule T2, more call 31: a dead GTIA on a varying bus is never OK (the console carries it: POKEY is good)
**{f'gti-noise-s{n}': (..., ['--ram', '0', '--nogtia', '--emptyread', 'noise', '--seed', str(n)],
                       [('out', 'serial: ' + chipline('GTIA', 'BAD'), 220), ('out', '!serial: ' + chipline('GTIA', 'OK'), 220),
                        rounds(2, 220)]) for n in range(1, 6)},
'gti-good': (..., ['--ram', '0'], [ever(re.escape(chipline('GTIA', 'OK')), 150)]),
```

  - `--static` gains `code-table`: the show bank's `skind` run in `deadtest.py`'s own 6502 runner (as `--words` runs the word banks), at every place 0-31, for each first bad bank 1-3, its lowest bit 0-7, and a pass. The kinds must equal today's table, computed once from the base build and pinned in `deadtest.py`.
- [ ] **Step 3: Run them on Task 5c's build.** Expected: `gti-noise-*` FAIL on some seeds; `gti-good` PASSes only with the CONSOL model.
- [ ] **Step 4: Implement.**
- [ ] **Step 5: Run the checks again.**
  - Build, then the new checks, `python tools/deadtest.py`, `--static` (with `code-table`), `--layout`, `--words`.
  - Expected: all PASS, every `beep-*`, `spk-*` and `tune-first-note` included, and the standalone's md5 unchanged.
  - Mutants: `P_GTIA`'s first rule dropped (`gti-noise-*` must FAIL); one entry of `skind`'s bank 2 table off by one (`code-table` must FAIL).
- [ ] **Step 6: Docs and the commit.**
  - dev: `P_GTIA`, `skind`'s tables, the CONSOL model.
  - Flip fs row 6f's `GTIA BAD` half.
  - Restore, then commit: `0.16: P_GTIA; GTIA's turn never OK on a varying bus; no V in the kernel or the tune`.

### Task 6b: The input groups and the press's probe, in the kernel show and the words

Today a stuck SELECT or stick down sends every turn to the tune (`romid/turn.asm`, `rd_s`; triage "Important-class"). Any input held silences the round (more check 6, "Today"). `handover` is assembled only outside ROM-phase banks (`main.asm`: `.if [.not .def STANDALONE] .and [.not .def RIDTURN]`).

**Files:**
- Modify: `src/deadtest/lineshow.asm` (`KEYS` for the kernel's `rdisp`; `PRESS` at a press)
- Modify: `src/deadtest/show.asm` (`tick` uses `KEYS` and `PRESS`; the RAM screen's Y as call P6 gives it; `ph_n` and every place compare masked)
- Modify: `src/deadtest/romid/turn.asm` (`rdisp`: `KEYS` and `PRESS`; the voice probe gains `P_GTIA`)
- Modify: `src/deadtest/romid/rspeak.asm` (node 1 and node 2 go to `PRESS`; a dropped press: `RIDGO`)
- Modify: `src/deadtest/main.asm` (`handover.asm` included in every bank but the standalone: the guard becomes `.ifndef STANDALONE`, call P13)
- Modify: `src/deadtest/text.txt` (`KEYS -  ANY KEY=GO ON  SELECT=AGAIN  OPTION=OFF`; `KEYS NORAM NO RAM  SELECT=AGAIN  OPTION=OFF`; row 22 shown whenever S is 0 or not, pass or fault)
- Test: `tools/deadtest.py` (`roundat`, `no_restart`; the static proof of P6)

How each bank reaches `handover`: the show bank, every display bank and every dead bank by its own copy (`main.asm`); the speech bank by its own (`rspeak.asm`, since Task 5a). Each copy ends at its own bank's tail at $BFE0 (`main.asm`, `handover`).

**Interfaces:**
- Produces the groups (more "The keys"; call P6), each fresh by itself, inside one line or page:

  | Group | Inputs | Seen up in | Its probe at a press |
  |---|---|---|---|
  | keyboard | SKSTAT bit 2 | Y bit 7 | `P_POKEY0`, `P_TIMER` |
  | console | START, TRIG0, TRIG1 | V | `P_GTIA` |
  | restart | SELECT, stick 1 or 2 down | Y bit 6 | `P_GTIA`; the sticks only after `P_PIA` |
  | screen off | OPTION, stick up | Y bit 6 (shared) | the same |
  | last resort | stick left or right | Y bit 6 (shared) | `P_PIA`, only when `P_POKEY0`/`P_TIMER` and `P_GTIA` both fail (Task 6c) |

- Produces `PRESS group`:
  - the group's probe;
  - the keyboard, console and last-resort groups then go to `handover` only when `RAMOK` (S = 0), else (no RAM) the lines start again from the first turn (`RIDGO`);
  - restart goes to `round`;
  - screen off sets DMACTL 0 while held.
- Produces where a dropped press goes on (call P8, Review Focus 10):
  - the kernel show, a line or the RAM screen: a dropped console, restart or screen-off press changes no timer (`P_GTIA` and `P_PIA` use A and X only; Y holds the line or the place): the next frame. A dropped keyboard press means `P_POKEY0` or `P_TIMER` failed, and `P_TIMER` has rewritten the timers: the show takes its miss path (the plain show, the rest counted), as `KBEAT`'s miss does;
  - a word (node 1 or 2): `RIDGO`, the lines from the first turn (call P8).
- Produces: the voice probe is `P_POKEY0`, `P_LINE`, `P_GTIA` and no input held (call P8).
- Produces: no stick is read unless `P_PIA` passed at that moment (gap T1-7, R14).
- Consumes: Task 2a's `RAMOK`; Task 2b's `P_PIA` at the frame; Task 5b's Y bits 6 and 7 free; Task 5c's nodes 1 and 2; Task 6a's `P_GTIA` and V-free kernel and tune.

- [ ] **Step 1: Write the failing checks.** `T_LINE` and `T_HOLD` are times inside OD8's line and its hold on a good 400/800 with RAM, measured on the built image and named with a comment (gap TR-21). `T_LINE` is 0.5 s into the line, under 1 s: its words start at 1.5 s, so the words' own DMACTL 0 can't fall in `option-fresh`'s window.

```python
# tree phase 1: a fresh press goes on with RAM good, in each part of the round, from each group
'go-key-screen': (..., ['--kb', '3F:6'], [handed(6, 7)]),
'go-start-line': (..., ['--con', f'START:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
'go-fire-word': (..., ['--joy', f'FIRE:{T_WORD}'], [handed(T_WORD, T_WORD + 1)]),
'go-fire2-hold': (..., ['--joy', f'FIRE2:{T_HOLD}'], [handed(T_HOLD, T_HOLD + 1)]),
'go-start-hold': (..., ['--con', f'START:{T_HOLD}'], [handed(T_HOLD, T_HOLD + 1)]),
'go-key-xl-line': (..., ['--xl', '--kb', f'3F:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
# held from power-on: that group never goes on, every line shows, the other groups still go on (more call 8)
'held-key': (..., ['--kb', '3F:0:999'], [('out', '!hand-over at', 160), ever(re.escape(chipline('PIA', 'OK')), 150)]),
'held-key-start': (..., ['--kb', '3F:0:999', '--con', f'START:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
'held-start-key': (..., ['--con', 'START:0:999', '--kb', f'3F:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
'held-fire-key': (..., ['--joy', 'FIRE:0:999', '--kb', f'3F:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
# fs branch 6l, TR-01: SELECT or stick down held, no RAM: every line still shows
'held-select': (..., ['--ram', '0', '--con', 'SELECT:0:999'], [ever(re.escape(chipline('PIA', 'OK')), 150), rounds(2, 220)]),
'held-down': (..., ['--ram', '0', '--joy', 'DOWN:0:999'], [ever(re.escape(chipline('PIA', 'OK')), 150), rounds(2, 220)]),
'held-option': (..., ['--ram', '0', '--con', 'OPTION:0:999'], [ever(re.escape(chipline('PIA', 'OK')), 150)]),   # the screen stays on
# fresh SELECT restarts the round; fresh OPTION turns the screen off (more call 32); the control, unpressed
'select-fresh': (..., ['--ram', '0', '--con', f'SELECT:{T_LINE}'], [roundat(T_LINE, 1.0)]),
'option-fresh': (..., ['--ram', '0', '--con', f'OPTION:{T_LINE}:2'], [('ev', T_LINE, T_LINE + 0.3, 0xD400, 0x00, 'min', 1)]),
'option-none': (..., ['--ram', '0'], [('ev', T_LINE, T_LINE + 0.3, 0xD400, 0x00, 'max', 0)]),
# no RAM: no press ever goes on (TR-08: keyboard, START and fire)
'go-noram-all': (..., ['--ram', '0', '--kb', '3F:9', '--con', 'START:20', '--joy', 'FIRE:30'], [('out', '!hand-over at', 60)]),
'go-hole1-all': (..., ['--hole', '0000-4000', '--kb', '3F:9', '--con', 'START:20', '--joy', 'FIRE:30'], [('out', '!hand-over at', 60)]),
# fs branch 8e, TR-03: the PIA dead, no press never goes on, and the round is neither stalled nor cut (Review Focus 1, 10)
**{f'nopress-nopia-s{n}': (..., ['--nopia', '--emptyread', 'noise', '--seed', str(n)],
                          [('out', '!hand-over at', 200), rounds(2, 200), ever(re.escape(chipline('PIA', 'BAD')), 200),
                           least_on(10, 200, 4.0)]) for n in range(1, 6)},
'go-nopia-key': (..., ['--nopia', '--emptyread', 'noise', '--kb', f'3F:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
'go-nopia-start': (..., ['--nopia', '--emptyread', 'noise', '--con', f'START:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
# fs branch 8f, more call 9: a dead GTIA's bus is never a press, and no phrase starts to be cut (call P8)
**{f'nopress-nogtia-s{n}': (..., ['--nogtia', '--emptyread', 'noise', '--seed', str(n)],
                           [('out', '!hand-over at', 200), rounds(2, 200), ('out', 'serial: ' + chipline('PIA', 'OK'), 200),
                            least_on(10, 200, 4.0)]) for n in range(1, 6)},
# fs branch 6f: GTIA out: the keyboard goes on, START doesn't
'go-nogtia-key': (..., ['--nogtia', '--kb', f'3F:{T_LINE}'], [handed(T_LINE, T_LINE + 1)]),
'go-nogtia-start': (..., ['--nogtia', '--con', f'START:{T_LINE}'], [('out', '!hand-over at', T_LINE + 30)]),
# R14, T1-7: with A1 broken from power-on the sticks are not read
'pia-a1-sticks': (..., ['--piaa1', '0', '--joy', 'DOWN:9:3'], [rounds(2, 200), ('fn', 12, no_restart(9, 12))]),
```

  `go-key-word`, `go-start-word` and `go-fire2-word` (Task 5c) stay green, now through `PRESS`.
- [ ] **Step 2: Run them on Task 6a's build.**
  - Run: `python tools/deadtest.py` with the names above.
  - Expected: FAIL on `held-select`, `held-down`, `nopress-nopia-*`, `nopress-nogtia-*`, `go-nogtia-key`, `select-fresh`, `pia-a1-sticks`, and the presses in a line or hold.
  - Keep every FAIL line of this run in the ledger (gap TR-08: the old go-on checks' RED lines were lost to `| tail`).
- [ ] **Step 3: Implement** `KEYS`, `PRESS`, the RAM screen's Y layout, the voice probe's `P_GTIA`, `handover` in every bank, and the static proof of call P6: from the point where each group's bit is set to where it is read, no `adc`, `sbc`, `bit`, `clv`, `plp` or `rti` touches V, and nothing but `KEYS`, the tune's place (`iny`, bounded: the build stops if the longest code's place passes $3E) and the hold's entry writes Y bits 6-7. `CONSEND` sits on no such path. (A `--static` part.)
  - If the proof can't be met: the tree design's one shared rule (more call 30). Stop and tell the coordinator, who tells Mike.
  - `rid-held-*`, `rid-select`, `rid-hold-select` and `rid-hold-option` stay as they are; one that breaks here is rewritten with `T_LINE`, `T_WORD` or `T_HOLD`, and Task 6c retires the rest.
- [ ] **Step 4: Run the checks again.**
  - Build, then run all the new checks, `python tools/deadtest.py`, `--static`, `--layout`, `python tools/carttest.py`.
  - Expected: all PASS.
  - Mutants: the fresh-press rule dropped (the `held-*` checks must FAIL); the press's probe skipped (`nopress-nopia-*` must FAIL); `P_GTIA` left out of the voice probe (`nopress-nogtia-*`' `least_on` must FAIL).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - guide "The keys on a fault" and "With no RAM at all": the three groups, each fresh by itself; a held group is ignored, the others still work; SELECT starts the round again and OPTION turns the screen off, on a new press only.
  - guide "With no RAM at all" (gap TR-08): a key during a word stops the word, and with the RAM bad the lines start again from the first. With GTIA out the lines are not spoken (call P8).
  - dev: `KEYS`, `PRESS`, the bits (P6), `handover` in every bank (P13).
  - more "The keys": As built.
  - Flip fs rows 6k, 6l, 8a, 8e and 4a.
  - Restore, then commit: `0.16: the input groups: each fresh by itself, the press's chip probed; a dead PIA goes on only with this round's RAM proved`.

### Task 6c: The plain show's keys, the last resort, and TR-21's windows

**Files:**
- Modify: `src/deadtest/lineshow.asm` (`PSHOW`: `KEYS` and `PRESS` after each outer-turn copy)
- Modify: `src/deadtest/romid/turn.asm` (the plain show's hold copy the same)
- Modify: `src/deadtest/show.asm` (the plain RAM screen: a press acted on between beeps)
- Test: `tools/deadtest.py` (`rid-held-*`, `rid-select`, `rid-hold-select`, `rid-hold-option` replaced by checks on Task 6b's windows, gap TR-21)

**Interfaces:**
- Produces where a dropped press goes on (Review Focus 10):
  - the plain show: any group's dropped press goes on at the next outer-turn copy; the line's time is the number of copies (call P14);
  - the plain RAM screen's speaker code: a press seen inside a beep ends that beep, as the word player's key does; `PRESS` runs between beeps, and a dropped press goes on at the next beep (Y holds the place).
- Produces the last resort (more call 10): stick left or right, `P_PIA`, only when `P_POKEY0`/`P_TIMER` and `P_GTIA` both fail.
- Consumes: Task 3's `PSHOW` (its copies); Task 6b's `KEYS` and `PRESS`.

- [ ] **Step 1: Write the failing checks.** `T_LINEP`: 0.5 s into OD8's line in the plain show (VCOUNT stuck at 0), measured and named.

```python
# the plain show: a fresh press in a line goes on
'go-key-plain': (..., ['--vcountstuck', '0', '--kb', f'3F:{T_LINEP}'], [handed(T_LINEP, T_LINEP + 1)]),
'go-start-plain': (..., ['--vcountstuck', '0', '--con', f'START:{T_LINEP}'], [handed(T_LINEP, T_LINEP + 1)]),
# fs branch 8f, more call 9: a dead POKEY's bus is never a press; the plain show's time is kept (Review Focus 1, 10)
**{f'nopress-nopokey-s{n}': (..., ['--nopokey', '--emptyread', 'noise', '--seed', str(n)],
                            [('out', '!hand-over at', 200), rounds(2, 200), ever(re.escape(chipline('PIA', 'OK')), 200),
                             least_on(10, 200, 4.0)]) for n in range(1, 6)},
# more call 10: the last resort
'go-lastresort': (..., ['--nopokey', '--nogtia', '--joy', 'LEFT:20'], [handed(20, 21.5)]),
'go-lastresort-pokeyok': (..., ['--nogtia', '--joy', 'LEFT:20'], [('out', '!hand-over at', 50)]),
```

- [ ] **Step 2: Run them on Task 6b's build.** Expected: FAIL on `go-key-plain`, `go-start-plain` and `go-lastresort`.
- [ ] **Step 3: Implement.** Retire `rid-held-*`, `rid-select`, `rid-hold-select` and `rid-hold-option`, each replaced by a check on `T_LINE`, `T_WORD` or `T_HOLD` that names it in its comment.
- [ ] **Step 4: Run the checks again.**
  - Build, then the new checks, `python tools/deadtest.py`, `--static`, `--layout`, `python tools/carttest.py`.
  - Expected: all PASS.
  - Mutants: `PSHOW`'s copies replaced by a count in A that a press's probe overwrites (`nopress-nopokey-*`' `least_on` or `rounds` must FAIL); the last resort taken with POKEY good (`go-lastresort-pokeyok` must FAIL).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - guide "The keys on a fault" and "With no RAM at all": stick left or right goes on when POKEY and GTIA are both out; a press works in the plain show too.
  - guide "Keys", lines 73-75 (gap TR-02): a stuck SELECT or stick down doesn't hold the dead test up.
  - dev: the plain show's keys (P14).
  - Flip fs rows 6f (the keyboard half) and 8f.
  - Restore, then commit: `0.16: the plain show's keys and the last resort`.

### Task 7: The life sign, and a stop that names itself (G1)

Today nothing sounds before the round's first WSYNC. A CPU stopped there leaves the start-up screen, `TESTING THE RAM` (`src/deadtest/screen0.asm`), which points at the RAM, wrongly (fs G1). Waits for question 1 (and 6 for the serial half).

**Files:**
- Modify: `src/deadtest/main.asm` (`cold` and `round`: the life sign right after the chips are set)
- Modify: `src/deadtest/show.asm` (G1 at `show`'s start: after `P_POKEY0` and `P_TIMER`, before `P_FRAME`, the round's first WSYNC)
- Modify: `src/deadtest/text.txt` (`STOP - STOPPED AT ANTIC'S WSYNC  RTFM A1`, in a display list of its own with the title row)
- Modify: `tools/sim.py` (`--rdyhold`, if D2 didn't build it)
- Modify: `docs/USER-GUIDE.md` (a short section under the code A1)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces `LIFESIGN` (macro, in `lineshow.asm`):
  - three ticks on CONSOL bit 3 (bits 0-2 written 0, AHRM p 436);
  - a tick is 16 half periods of 448 CPU cycles (2 kHz, 4 ms), the ticks 60 ms apart;
  - counted in A and X, no WSYNC, about 0.13 s (more "The time budget": 0.2 s);
  - the length and pitch to be tuned by ear (more "What is left to the builder"). If the pitch moves, `ticks`' half period moves with it.
- Produces G1:
  - ANTIC pointed at the stop line (DLISTL/DLISTH, DMACTL $22);
  - `CONSEND` of the same line where `P_POKEY0` and `P_TIMER` passed;
  - no key is read while it stands;
  - the next screen replaces it.
- Consumes: D1's `CONSEND`.

- [ ] **Step 1: Write the failing checks.**

```python
# fs branch 7h: three ticks at each round's start, GTIA alone
'life-sign': (..., [], [ticks(0, 0.4, 3), ('fn', 150, ticks_each_round(3))]),
'life-sign-nopokey': (..., ['--ram', '0', '--nopokey'], [ticks(0, 0.4, 3)]),
# fs branch 0d, G1: RDY held at the first WSYNC: the ticks, then the stop line on screen and serial, its last byte whole
'stop-wsync': (..., ['--rdyhold', '0'],
               [ticks(0, 0.4, 3), (5, "STOPPED AT ANTIC'S WSYNC  RTFM A1"),
                ('out', "serial: STOPPED AT ANTIC'S WSYNC  RTFM A1", 10), ('fn', 10, serial_last("STOPPED AT ANTIC'S WSYNC  RTFM A1")),
                ('out', '!serial: OVERRUN', 10)]),
'stop-wsync-r2': (..., ['--rdyhold', str(T_R2START)], [('fn', 160, ticks_each_round(3)), ('fn', 160, serial_last("STOPPED AT ANTIC'S WSYNC  RTFM A1"))]),
```

  `T_R2START` is round 2's `DEADBK` entry, measured on the built image: the first WSYNC after it is that round's first, where G1's line stands.
- [ ] **Step 2: Run them on the base build.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again.** Build, then the new checks, `python tools/deadtest.py`, `--static`, `--layout`. Expected: all PASS. Mutant: the ticks after the first WSYNC (`stop-wsync` must FAIL).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - guide "The dead test": the ticks; "ticks and then nothing", and the stop line.
  - guide, a short section **A1** (the tree design's A1, "The findings": "ANTIC BAD"; fs G1: ANTIC holds the CPU's RDY at a WSYNC write): what the stop line means, and the checks easiest first, as the tree design and fs G1 give them. Marked "to be filled out in phase 4".
  - dev: `LIFESIGN`, G1.
  - fs G1: As built.
  - Flip fs rows 7h and 0d.
  - Restore, then commit: `0.16: the life sign, and a stop at ANTIC's WSYNC that names itself`.

### Task 8: RAM that forgets (G3)

Today stage B writes before it reads, so RAM that loses its pattern between tests is never seen (fs G3, research M7). From Task 1, between two rounds' RAM tests, nothing writes $0000-$9FFF but the two $3F00 probes, `sbdone`'s and the frame kernel's (`frame.asm`, row 5). From Task 2a both put back $C0, stage B's last value there (Global Constraints). Waits for questions 1 and 7.

**Files:**
- Modify: `src/deadtest/stageb.asm`:
  - `sbrb`, the read-back, in a round entered by `round` (never `cold`), after `P_PIA` passed, before stage B's first write;
  - stage B's bank 1 part ends with bank 1's verdict (below), not a plain move to S;
  - its PACTL/PBCTL writes keep bit 1;
  - `sbns` folds bank 1's read-back into its verdict.
- Modify: `src/deadtest/main.asm` (`sbdone`: the code's check, step 4 below)
- Modify: `src/deadtest/frame.asm` and `framemac.asm` (a bank's row variant `FORGETS`, red, when G3's code names it; `ISFAULT`: a code is a fault)
- Modify: `src/deadtest/show.asm` (the plain line and the console line `RAM FORGETS: BANK n`; the phrase "bank n unstable"; the RAM code n long, 9 short)
- Modify: `src/deadtest/text.txt` (`B1 FORGETS`, `B2 FORGETS`, `B3 FORGETS`; the three `RAMP` lines)
- Modify: `tools/build.py` (the phrase's nodes)
- Test: `tools/deadtest.py`

**Interfaces:**
- **The rule** (fs G3: `RAM FORGETS: BANK n`, "apart from `BAD`"): **a bank is `FORGETS` only when it read back changed and this round's write/read test of it then passes.** A bank that fails its write/read test is `BAD`, as today; a bank with no RAM is `NO RAM`.
- Produces `sbrb` (registers only; it reads $0000-$9FFF and writes only $3F00's probe, put back):
  1. **Banks 2 and 3 first,** each only when last round's store says it passed: DDRB = 0 for bank 2, DDRA = 0 for bank 3. Nothing has written them since (Task 2a's `store-intact`). So a bank that was absent, a hole or bad last round is not read back. Each byte is compared with stage B's last value, X EOR P EOR $FF (`stageb.asm`, header). The lowest bank that changed is the candidate, 2 or 3, written as G3's code: PACTL bit 1 = its bit 0, PBCTL bit 1 = its bit 1. None changed: 0.
  2. **Then bank 1, every round:** $0000-$1FFF, and $2000-$3FFF only when $3F00 keeps a $55/$AA probe ($3F00 itself is read first; the probe puts back $C0). This is `sbdone`'s 8K rule, so an 8K machine's empty upper half, or a hole there, is never read back. DDRA is cleared and the differences are ORed into it, as stage B's bank 1 check does; zero page and the stack are inside it. Then DDRA's value goes to S: bank 1's read-back bits.
  3. **Stage B's bank 1 part** then runs as Task 2a built it (into DDRA and DDRB from 0), and ends with bank 1's verdict:
     - its own bits 0, its bit 0s clear, and S = 0: S = 0;
     - its own bits 0, its bit 0s clear, and S not 0: **bank 1 forgets.** S keeps the read-back bits: the gate stays shut every round it forgets, and the row's boxes show the bits that forgot. G3's code becomes 1;
     - its own bits not 0, or a bit 0 set: **bank 1 is bad.** S = its own bits, as without `sbrb` ("rows as before"). The code stays as step 1 left it.
  4. **At `sbdone`,** after banks 2 and 3: a code of 2 or 3 whose bank's mask isn't 0 this round (`BAD` or `NO RAM`) is cleared to 0. `BAD` wins.
- **How the code is picked when a lower bank is bad or absent:**
  - a bank that was bad or absent last round is skipped in step 1, so a standing bank 2 fault never hides bank 3;
  - a bank 2 that goes bad this very round hides bank 3's forgetting for that round only (the code holds one bank); the next round skips bank 2;
  - a forgetting bank 1 takes the code and hides banks 2 and 3 for that round: bank 1 is the bank the gate rests on.
- **With the PIA out** (`sbns`, question 7): no store, so banks 2 and 3 are not read back and no code is kept. Bank 1 is read back as in step 2, the 8K rule included, and which code runs carries the answer: a byte that changed sends the rest of `sbns` to its second copy, which writes and reads as the first but ends with S = $FF (not proved). The screen says `RAM: SEE THE PIA LINE`, never `FORGETS`.
- G3's code is result data beside the masks (call P10): written only where `P_PIA` passed before the RAM test; read only where `P_PIA` passes at that frame (Task 2b).
- Consumes: Task 2a's layout and $3F00 put-backs; Task 2b's `sbns`; Task 1's `round`.

- [ ] **Step 1: Write the failing checks.**

```python
'forgets-b3': (..., ['--leak', '8000-9000:3'],
               [(3, 8, 'BANK 3 $8000-$9FFF  OK'), (60, 200, 'BANK 3 $8000-$9FFF  FORGETS'),
                ('out', 'serial: RAM FORGETS: BANK 3', 200), spoken(['bank', 'd3', 'unstable'], 200)]),
'forgets-b2': (..., ['--leak', '4000-5000:3'],
               [(60, 200, 'BANK 2 $4000-$7FFF  FORGETS'), ('out', 'serial: RAM FORGETS: BANK 2', 200)]),
'forgets-b1': (..., ['--leak', '2000-3000:3', '--kb', '3F:100'],
               [(60, 200, 'BANK 1 $0000-$3FFF  FORGETS'), ('out', '!hand-over at', 130)]),
'forgets-none': (..., ['--storewatch', DB], [never('FORGETS', 200), ('out', '!store: changed', 200)]),
'forgets-none-xl': (..., ['--xl'], [never('FORGETS', 200)]),
'forgets-nopia': (..., ['--nopia', '--emptyread', 'noise', '--leak', '2000-3000:3', '--kb', '3F:100'],
                  [('out', '!hand-over at', 130), never('FORGETS', 200)]),
# fs G3 "apart from BAD": an absent or bad bank is never FORGETS, and its rows are as before (200 s: many rounds)
'forgets-noram': (..., ['--ram', '0'], [never('FORGETS', 200), (60, 200, 'BANK 1 $0000-$3FFF  NO RAM')]),
'forgets-16k': (..., ['--ram', '0x4000'], [never('FORGETS', 200), (60, 200, 'BANK 2 $4000-$7FFF  NO RAM')]),
'forgets-8k': (..., ['--ram', '0x2000'], [never('FORGETS', 200), (60, 200, 'BANK 1 $0000-$1FFF  OK')]),
'forgets-b2d4': (..., ['--stuck', '2:5:0'], [never('FORGETS', 200), (60, 200, 'BANK 2 $4000-$7FFF  BAD')]),
'forgets-hole2': (..., ['--hole', '2000-4000'], [never('FORGETS', 200), (60, 200, 'BANK 1 $0000-$3FFF  NO RAM')]),
# a bank 1 bit that goes bad between rounds is BAD, not FORGETS (its write/read test fails too)
'forgets-warm': (..., ['--flaky', '1:3:1:30'], [never('FORGETS', 200)]),
# a standing bank 2 fault doesn't hide a forgetting bank 3
'forgets-b3-b2bad': (..., ['--stuck', '2:5:0', '--leak', '8000-9000:3'],
                     [(60, 200, 'BANK 3 $8000-$9FFF  FORGETS'), (60, 200, 'BANK 2 $4000-$7FFF  BAD')]),
```

- [ ] **Step 2: Run them on Task 7's build.** Expected: FAIL on the `FORGETS` rows and the press in `forgets-b1`; the never-`FORGETS` checks pass there (nothing says `FORGETS` yet) and must stay green.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks again.**
  - Build, then the new checks, `python tools/deadtest.py`, `--static` (`sbrb` reads only $0000-$9FFF and writes only $3F00, put back; `sbrb` joins the `txs` list), `--layout`.
  - Expected: all PASS.
  - Mutants: `sbrb` comparing against pass 0's value (`forgets-none` must FAIL); `sbdone`'s or the kernel's $3F00 not put back (`forgets-none` must FAIL); step 1's skip dropped (`forgets-b3-b2bad` must FAIL); step 3's own-bits test dropped (`forgets-warm` must FAIL); step 2's 8K rule dropped (`forgets-8k` must FAIL).
- [ ] **Step 5: Docs, the catalogue and the commit.**
  - guide "The dead test": `FORGETS` against `BAD`; the beep-code table gains its row; with the PIA out, a forgetting bank is not named.
  - dev: `sbrb`, the rule, G3's code.
  - fs G3: As built.
  - The catalogue gains G3's branch, green.
  - Restore, then commit: `0.16: RAM that forgets between rounds is named (G3)`.

### Task 9: The CPU check: the bracket, the check, `CPU BAD` on every output

The dead test has no CPU check (fs section 1, "Today", row 1; chip-id section 1). Mike: "set sound and just let it play steady tone". chip-id section 4 places it after the life sign and before the RAM test, and S is free there. Waits for questions 4 and 8.

**Files:**
- Create: `src/deadtest/cpuchk.asm`: the check, assembled into two new dead banks; `DEADN` becomes 7 in `tools/build.py`. These are the only banks with `sed` for arithmetic.
  - `DEADBK+5` is entered from `cold` and returns to `cold`'s rest;
  - `DEADBK+6` is entered from `round` and returns to `round`'s rest, where G3's read-back runs (Task 8).
  - Which bank runs carries "first round or not" across a check that uses every register and flag.
- Modify: `src/deadtest/main.asm` (`cold` and `round`: after `LIFESIGN`, to their CPU bank; back to `DEADBK` for `P_PIA` and the RAM test)
- Modify: `src/deadtest/text.txt` (the check's line, the nine `CPU BAD: <GROUP>` lines)
- Modify: `tools/build.py` (the bank, its ASCII copies)
- Modify: `tools/sim.py` (`--cpufault`, `--cpustop`; SEROUT with POKEY out, if D1 didn't)
- Modify: `docs/USER-GUIDE.md` (short sections under U1 and U2)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces the bracket (chip-id section 4, "The bracket"):
  1. the screen: ANTIC at `CPU CHECK. A TONE THAT STAYS: RTFM U2`;
  2. `CONSEND` `CPU CHECK`, **with no probe first** (call P11; chip-id section 4: a probe "would be more code run by a CPU nobody has checked"). `CONSEND` polls nothing, so it can't hang; with POKEY out its bytes go nowhere. Its last byte's wait comes before the tone's writes;
  3. the tone: SKCTL 3, AUDCTL 0, AUDF1 and AUDC1, no probe first, a pitch apart from the RAM code's and the finding code's (the builder picks AUDF1 and records it);
  4. a counted 0.1 s;
  5. the check;
  6. the tone off (the pip);
  7. a tock: one click on the speaker at its own pitch, lower than the ticks (a half period of 896 CPU cycles, 1 kHz; the builder may tune it by ear, and records it);
  8. `P_POKEY0` and `P_TIMER` (the CPU is checked now), then `CONSEND` `CPU 6502 PASS` (Task 10 names the class);
  9. ANTIC to `TESTING THE RAM`.
- Produces the check, registers only (chip-id section 4, "What the check tests"): the groups `FLAGS`, `BRANCH`, `REGISTERS` (TXS and TSX included), `COUNT`, `COMPARE`, `ADD` (binary, and decimal A and carry only), `LOGIC`, `SHIFT`, `INDEX`. Each group leaves by its own branch.
  - **Every way out, pass or any group's fail, ends with `cld`, `clv` and `ldx #$FF` / `txs`** (call P12). S then says "not proved" until this round's RAM test writes it.
  - `CK_BEG` and `CK_END` bound the check, for `--cpufault`. `CK_ADD` is a label inside the `ADD` group, for `--cpustop @CK_ADD`.
- Produces `CPU BAD`:
  - `CPU BAD: <GROUP>` in the plain show for 6 s, counted;
  - U1's code, 12 long and 1 short (question 4), on tones, or on the speaker with POKEY out;
  - `CONSEND` `CPU BAD: <GROUP>  RTFM U1` where `P_POKEY0` and `P_TIMER` pass;
  - then on to the RAM test: the round goes on.
- Produces: **no key is read** in the CPU banks, in the bracket, in the `CPU BAD` show, or in `DEADBK` from `cold` or `round` to the RAM test's end. `--static` proves no read of SKSTAT, KBCODE, CONSOL, TRIG0-3 or PORTA there (Review Focus 6).
- Records a ruling in the ledger: `CPU CHECK` is the one `CONSEND` sent before POKEY's timer has run this round (phase 0 plan, Task 6, "Needs POKEY"), for chip-id's reason.

- [ ] **Step 1: Add `--cpufault` and `--cpustop`** with self-checks: each group's fault changes the instruction it names inside `CK_BEG`-`CK_END`, and the same opcode outside that range gives the right result; `--cpustop @LABEL` stops at the label's address. Add SEROUT with POKEY out if D1 didn't, with a self-check.
- [ ] **Step 2: Write the failing checks.** Constants, measured on the built image and named with a comment:
  - `T_CPUSTOP`: the bracket's tone-on (its AUDC1 write, from the events log) plus 0.05 s: inside the 0.1 s hold, after `CPU CHECK`'s last byte;
  - `T_CPUBAD2`: 1 s into round 2's `CPU BAD` show with `--cpufault ADD`. Round 2, because round 1 left S = 0 on this good RAM.

```python
'cpu-pass': (..., [], [('out', 'serial: CPU CHECK', 10), ('out', 'serial: CPU 6502 PASS', 10),
                       ('fn', 1, tock_after_ticks()), ('fn', 1, pip(0.08, 0.15)), ('out', '!serial: OVERRUN', 10)]),
**{f'cpu-bad-{g.lower()}': (..., ['--cpufault', g],
                            [ever(f'CPU BAD: {g}', 15), ('out', f'serial: CPU BAD: {g}  RTFM U1', 15),
                             ('fn', 30, tones_code(12, 1)), rounds(2, 230),
                             ever(re.escape(chipline('PIA', 'OK')), 220), ('out', '!serial: OVERRUN', 30)])
   for g in ['FLAGS', 'BRANCH', 'REGISTERS', 'COUNT', 'COMPARE', 'ADD', 'LOGIC', 'SHIFT', 'INDEX']},
# Review Focus 6: no key before this round's RAM test; a key in round 2's CPU BAD show never goes on
'cpu-bad-key': (..., ['--cpufault', 'ADD', '--kb', f'3F:{T_CPUBAD2}:0.1'], [('out', '!hand-over at', T_CPUBAD2 + 7)]),
# chip-id 1f: a wrong answer with one output out
'cpu-bad-nopokey': (..., ['--cpufault', 'ADD', '--nopokey'], [ever('CPU BAD: ADD', 15), ('fn', 30, speaker_code(12, 1))]),
'cpu-bad-nogtia': (..., ['--cpufault', 'ADD', '--nogtia'],
                   [('fn', 30, tones_code(12, 1)), ('out', 'serial: CPU BAD: ADD  RTFM U1', 15), ('out', '!serial: OVERRUN', 30)]),
'cpu-bad-noantic': (..., ['--cpufault', 'ADD', '--noantic'],
                    [('fn', 30, tones_code(12, 1)), ('out', 'serial: CPU BAD: ADD  RTFM U1', 15), ('out', '!serial: OVERRUN', 30)]),
# chip-id 1e: the CPU stops in the bracket's hold, and inside the check
'cpu-stop': (..., ['--cpustop', str(T_CPUSTOP)],
             [(5, 'CPU CHECK. A TONE THAT STAYS: RTFM U2'), ('fn', 10, tone_on_at_end()),
              ticks(0, 0.4, 3), ('fn', 10, no_tock()), ('fn', 10, serial_last('CPU CHECK'))]),
'cpu-stop-in': (..., ['--cpustop', '@CK_ADD'],
                [(5, 'CPU CHECK. A TONE THAT STAYS: RTFM U2'), ('fn', 10, tone_on_at_end()),
                 ticks(0, 0.4, 3), ('fn', 10, no_tock()), ('fn', 10, serial_last('CPU CHECK'))]),
# chip-id 1f: a stop with POKEY out: ticks with no tock, the check line stays, no tone and no serial
'cpu-stop-nopokey': (..., ['--cpustop', str(T_CPUSTOP), '--nopokey'],
                     [(5, 'CPU CHECK. A TONE THAT STAYS: RTFM U2'), ticks(0, 0.4, 3), ('fn', 10, no_tock()),
                      ('out', '!serial:', 10)]),
```

- [ ] **Step 3: Run them on the base build.** Expected: FAIL.
- [ ] **Step 4: Implement.** `--static`: `sed` in `DEADBK+5` and `DEADBK+6` only (and `PGSET`'s, Task 5a); no RAM, stack or zero page there; the CPU banks join the `txs` list; the no-keys proof above.
- [ ] **Step 5: Run the checks again.**
  - Build, then the new checks, `python tools/deadtest.py`, `--static`, `--layout`. Every earlier check's times move by about 0.15 s (chip-id section 8): re-pin only the checks that measure a window, each with a comment. `ticks(0, 0.4, 3)` still counts 3: the tock is at its own pitch.
  - Expected: all PASS.
  - Mutants: one group's `bne` to its exit made `beq` (that group's `cpu-bad-*` must FAIL); the check's exits leaving S at the TXS test's last value 0, with `KEYS` read in the `CPU BAD` show (`cpu-bad-key` must FAIL; `--static`'s no-keys proof alone catches the `KEYS`); the tone never turned off on a pass (`pip` must FAIL).
- [ ] **Step 6: Docs, the catalogue and the commit.**
  - guide "The dead test": the pip and the tock; a tone that never stops; `CPU BAD`.
  - guide, short sections **U1** and **U2** (chip-id section 4, "Two findings, one new family"): U1's steps easiest first (the power light and the supply; the cartridge pushed home; a cold start, then a warm one: the same line each time?; an upgrade board's speed-up off; only then the CPU in its socket), and U2's "ticks, then a tone that never stops" with the same steps. Each marked "to be filled out in phase 4".
  - dev: `cpuchk.asm`, `DEADN` 7, the two CPU banks, S = $FF on the way out.
  - fs G5 and chip-id: As built.
  - The catalogue gains branches 1d, 1e and 1f (chip-id section 8, "New branches").
  - Restore, then commit: `0.16: the CPU check: registers only, a steady tone while it runs (Mike)`.

### Task 10: The CPU's class, never called bad (`P_CPU`)

A 65C02 or a 65C816 must never be called bad (CID-1; fs rule T5). py65's 65C02 class doesn't fix the decimal flags (chip-id section 1), so the model is new (SM-65C02). Waits for question 5.

**Files:**
- Modify: `src/deadtest/cpuchk.asm` (`P_CPU`; the check's decimal part on A and carry only)
- Modify: `tools/sim.py` (`--cpu`)
- Modify: `tools/build.py` (the `JMP ($xxFF)` bytes: the vector's low byte at `$xxFF`, the NMOS high byte at `$xx00`, the CMOS one at the next page's `$00`; the build checks all three, chip-id section 3)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces `P_CPU` (chip-id section 3, "The order"):
  - the three safe tests: `$1A`; `JMP ($xxFF)`; `sed` / `clc` / `lda #$99` / `adc #$01` / `cld`, Z;
  - all three agree, or `CPU NOT KNOWN`;
  - CMOS only: `sec` / `$C2 $01` / `bcc`, then `clc` / `$E2 $01` / `bcs`: both mean 65C816, neither 65C02.
  - Its answer is which code runs: the bracket's last serial line is `CPU 6502 PASS`, `CPU 65C02 PASS`, `CPU 65C816 PASS` or `CPU ? INCA=a JMPFF=b DEC=c`.
  - If Mike holds more call 35 (question 5): the decimal Z alone, `CPU 6502 PASS` or `CPU 65C02 OR LATER PASS`.
  - Every way out still ends with `ldx #$FF` / `txs` (Task 9).
- Consumes: Task 9's bracket.

- [ ] **Step 1: Add `--cpu`** with self-checks: each class's answer to the three tests; a 65C816 running any new opcode but REP or SEP prints `cpu: opcode $xx at $pppp`.
- [ ] **Step 2: Write the failing checks.**

```python
'cpu-65c02': (..., ['--cpu', '65c02'], [('out', 'serial: CPU 65C02 PASS', 10), never('CPU BAD', 200), rounds(2, 200)]),
'cpu-65816': (..., ['--cpu', '65816'], [('out', 'serial: CPU 65C816 PASS', 10), ('out', '!cpu: opcode', 200), never('CPU BAD', 200)]),
'cpu-mixed': (..., ['--cpu', 'mixed'], [('out', 'serial: CPU ? INCA=1 JMPFF=1 DEC=0', 10), ('out', '!cpu: opcode', 200), never('CPU BAD', 200)]),
```

- [ ] **Step 3: Run them on Task 9's build.** Expected: FAIL.
- [ ] **Step 4: Implement.**
- [ ] **Step 5: Run the checks again.** Build, then the new checks, `python tools/deadtest.py`, `--static`, `--layout`. Expected: all PASS. Mutant: `P_CPU` running `$C2` before the three tests agree (`cpu-mixed` must FAIL with `cpu: opcode`).
- [ ] **Step 6: Docs, the catalogue and the commit.**
  - guide: the console names the CPU; another class is never a fault (the line on the screen is phase N1's, chip-id section 8).
  - dev; chip-id As built.
  - The catalogue's branches 1b and 1c.
  - Restore, then commit: `0.16: the CPU's class named on the console, never called bad`.

### Task 11: The suite's font after S, on RAM just marched (RBU-4)

After CTRL+S skips the cartridge's RAM test, `tomenu` copies the font to the 1K block next to the screen block, which no test has passed (`src/tape1/stage2.asm`, `tomenu`: "unless S skipped it"; `src/common/screen.asm`, `fontpg`; ledger Task 8 minor). Mike's rule: RAM is validated before it is used (Mike 3).

Since Task 2a the hand-over needs bank 1 proved seconds before. So the font block is untested only when the screen block moved to another bank, because the first candidate failed `findscr`'s march (`src/common/display.asm`, `findscr`, `scrcand`). That is RAM that changed after the dead test.

**Files:**
- Modify: `src/tape1/stage2.asm` (`tomenu`: with `SKIPRAM` set, the font's block is marched first)
- Modify: `tools/sim.py` (`--stuck LO-HI:BIT:LEVEL[:FROM]`: from FROM seconds on; `--stuck` may be given more than once)
- Modify: `tools/carttest.py` (`SFONT` moves here from `tools/deadtest.py` line 308; `deadtest.py` uses `carttest.SFONT`, as it does `GO8M`: `deadtest.py` already imports `carttest`, line 49)
- Test: `tools/carttest.py`

**Interfaces:**
- Produces: with `SKIPRAM` nonzero, `tomenu` runs `findscr`'s march (`src/common/display.asm`: `RNGS` = `fontpg`, `RNGE` = `fontpg` + 4, `RNGN` = 1, `march2`) before the copy.
  - Its errors count against the block's bank (`ECNTLO`/`ECNTHI`, `BADMASK`), so test 0's results name the fault.
  - Then the copy, as today.
- Consumes: nothing from earlier tasks.

- [ ] **Step 1: Add `:FROM` and the repeat to `--stuck`,** with a self-check. Move `SFONT`.
- [ ] **Step 2: Write the failing checks** in `tools/carttest.py`. Three constants, read once on the built image with `--peek` (`SCRPG`) and named with a comment:
  - `SCRA`: the screen block's range `findscr` picks on a good 48K 400/800;
  - `SCRB`: the one it picks with `SCRA` bad;
  - `FONTB`: `fontpg`'s 1K beside `SCRB`, and `FBANK`, its bank.

  `SCRA` goes bad right after the hand-over (so the dead test passed it). `FONTB` is steadily bad in a bank whose fault doesn't block the hand-over.

```python
'font-skipram-bad': ('diag-cart-8mbit.car',
                     ['--kb', f'3F:{T_GO}:0.1,BE:22:1', '--stuck', f'{SCRA}:3:0:{T_GO + 0.05}',
                      '--stuck', f'{FONTB}:5:0'],
                     [ever(rf' 0 RAM +fail [0-9 ]*{FBANK}', 120)]),   # the font block's bank named
'font-skipram-good': ('diag-cart-8mbit.car', ['--kb', f'3F:{T_GO}:0.1,BE:22:1', *SFONT],
                      [(60, 'RAM NOT TESTED'), ('out', '!font:', 120)]),
```

- [ ] **Step 3: Run them on the base build.** Run: `python tools/carttest.py font-skipram-bad font-skipram-good`. Expected: `font-skipram-bad` FAILs (the bank is never named).
- [ ] **Step 4: Implement.**
- [ ] **Step 5: Run the checks again.**
  - Build, then the new checks, `python tools/carttest.py`, `python tools/deadtest.py`.
  - Expected: all PASS; every tape and disk md5 unchanged (the change is `.ifdef ROM`).
  - Mutant: the march's errors not counted (`font-skipram-bad` must FAIL).
- [ ] **Step 6: Docs and the commit.**
  - guide "Keys", the S line: after S, the 1K the font goes to is still tested.
  - dev: `tomenu`.
  - Restore, then commit: `0.16: after S, the suite's font goes only on RAM just tested`.

### Task 12: Phase 1 done: all suites, deploy, Mike's hardware check

- [ ] **Step 1:** `python tools/build.py`. Expected: `deployed ...` lines for the 8 Mbit `.bin` and `.car`. Every other image keeps its pre-flight md5: the tapes, the disks, the disk set and the 8K standalone. Task 11's change is inside the 8 Mbit.
- [ ] **Step 2:** `python tools/allsuites.py`. Expected: every suite PASS. Then the fault suite's full proof, alone on the cores (fs Goal 8: about half an hour). Expected:
  - every phase 1 row green;
  - no red;
  - the report's difference from the last run lists only rows flipped by this plan.
- [ ] **Step 3: The round's times.** Measure a good 400/800 and XL/XE round, one with no RAM, one with POKEY out and one with ANTIC out, from `rounds()`'s entries. Write them into guide "The dead test" and into the ledger, against more "The time budget".
- [ ] **Step 4: TR-19's leftovers.**
  - `tools/docshots.py`'s cart shot made again, and every dead-test picture in `docs/img/` re-shot (`dead-01-pass.png` and the rest: `RAM -- PASS`);
  - the thin "not yet" margins (`self-xl`, `self-ok`) and `DIAGCART_T` given 0.5 s or more;
  - `deadtest.py`'s indentation at the old line 867.
- [ ] **Step 5: `docs/ROADMAP.md` "Now":** phase 1 built, with what Mike checks. Nothing is pulled, swapped or burned.
  - **His 800 and 800XL, everything in, RAM in:**
    - the ticks, the pip and tock, the RAM screen's "RAM pass", then every line spoken, round after round;
    - a fresh keyboard key, START and fire each go on, in the RAM screen and in a line;
    - SELECT starts the round again; OPTION turns the screen off.
  - **The MiSTer's current core, CPU turbo off, RAM in, its Faults menu's "Chip" item** (`mister-atari800-faults/docs/faults-design.md`, section 6):
    - "PIA out": every line spoken, `RAM: SEE THE PIA LINE`, a fresh key goes on;
    - "POKEY out": every line plain, the code on the speaker, START or fire goes on;
    - "PIA A1 at 0 from 30s": the first round as normal, then `PIA BAD: REGISTER SELECT`, and a key still goes on;
    - "VCOUNT stuck at 0": every line plain and still spoken.
  - **The serial log of each,** on the real 800 and 800XL only (Mike 2): the SIO2PC on COM3 into PuTTY, 9600 8N1.
- [ ] **Step 6:** Record Mike's answers to the pre-flight questions and MORE-CALLS in the ledger and in the more design's "Calls I made". Update the memory notes `project-status` and `next-session`. Restore the release files, then commit: `docs: roadmap: tree phase 1 built; what Mike checks on hardware`.

## Not found, and what disagrees

**Not found:**
- ca65 in this repo: it is MADS (`tools/build.py`).
- D2's sim models and catalogue (planned, not built). The pre-flight maps their names.
- `src/deadtest/console.asm` and `CONSEND` (D1, planned in phase 0's plan, Task 6; not built). The pre-flight confirms them.
- `tools/siocon.py`; this plan doesn't need it.

**Disagreements:**
- tree "Phase 1" checks: "`--nopia`, RAM bad: a fresh key hands over". R31 and Mike 3 replace it: never with bank 1, zero page or the stack bad (Tasks 2b, 6b).
- ledger R31 names the V flag, with S as the fallback; this plan takes S (call P1, question 9).
- more "Constraints" (the decimal flag only in the CPU bank) against tree "State and bits" (the node page in D) and more "The keys" (D a seen-up bit): question 3, and call P6 (D not used for keys).
- more call 35 against chip-id's `P_CPU` opcodes: question 5.
- more "The probes" gives `P_LINE` by VCOUNT; this plan uses POKEY's timer (call P3).
- fs G3 says G3's answer "rides in which code runs"; this plan keeps it in PACTL/PBCTL bit 1 (call P10, question 7).
- phase 0's console rule ("Needs POKEY: the sender runs only where POKEY's timer already ran this round") against chip-id's bracket (no probe before `CPU CHECK`): this plan follows chip-id (call P11).
- fs row 6f says the words carry a missing GTIA; in phase 1 no phrase starts with GTIA out (call P8). The serial console and the keyboard carry it.
- The roadmap places the CPU check in D5; chip-id section 8 places it in phase 1. This plan follows chip-id, as its brief says.
- The roadmap's SM-GTIA row (D11) holds "CONSOL as a port"; `P_GTIA` needs it in phase 1, so Task 6a takes that half.
