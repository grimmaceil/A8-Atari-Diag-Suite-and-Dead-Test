# Dead test, more: Phase 0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** small changes to today's dead test, test 1 and the hand-over, each right whatever comes after:
- every wait counted;
- the PIA's register-select check;
- GTIA's speaker when POKEY is out;
- test 1's CRC32 only on stable RAM;
- test 1 reading every ROM twice, and START or fire skipping its cartridge count;
- the serial console.

**Architecture:**
- The dead test stays registers-only code in the 8 Mbit cartridge: A, X and Y, the chips' registers, and which code runs. No RAM, stack or zero page.
- Test 1 stays the full diag's RAM program.
- The simulator (`tools/sim.py`) gets the fault models each change needs, and the suites (`tools/deadtest.py`, `tools/carttest.py`, `tools/disktest.py`) get the checks.
- Every image is deployed to `_diag` for Mike's hardware tests.

**Tech Stack:** 6502 assembly (MADS, `tools/bin/`), Python 3 (`tools/build.py`, `sim.py` on py65), the suites run at once with `tools/allsuites.py`.

**Spec:** `docs/superpowers/specs/2026-11-27-deadtest-more-design.md` (Phase 0 and checks 1, 2, 3, 26; "Test 1: every ROM read twice"). Its base is `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md`. Later phases get their own plans after Mike's hardware test of this one.

## Global Constraints

**The dead test's code:**
- No RAM, no stack, no zero page: A, X and Y only.
- S holds bank 3's RAM result. DDRA, DDRB and PACTL/PBCTL bit 0 hold the others. PACTL bit 1 means "in the ROM phase". PACTL and PBCTL bit 4 hold a phrase's page.
- Never keep flow state in a chip under test (ruling R34).
- **Every new wait is counted.** No loop may wait on a chip's answer alone.

**Process:**
- The build rewrites the tracked release files. Before every commit run `git checkout -- carts cassettes disks disk-set` and leave the untracked `-v0.16` files alone.
- `python tools/build.py` deploys to `_diag` by default (Mike's rule: deploy before testing). `--nodeploy` is only for experiments.
- Run nothing during `build.py`. `disktest.py` builds its own images and runs alone (`allsuites.py` handles that).
- Each task ends with its own suite green. The phase ends with `python tools/allsuites.py`: all 10 suites PASS.
- Local commits only. Never push. End every commit message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` (Claude Sonnet when a Sonnet agent commits).
- Models: Opus for implementers and reviewers (Mike, 2026-11-27: "Opus implimenters and reviewers"); Haiku for agents that only run suites. No Fable (Mike, 2026-11-27: credit).

**Content:**
- The console is the cartridge dead test's only (Mike: "serial output would be limited to the cart dead test which does not use the disk drive"). Tapes, disks and the full diag never send it.
- Hardware-test instructions for Mike never ask him to pull, swap or burn a chip.
- Each format carries only code it can run. Don't byte-shave tested code to make room.
- Keep the docs current in the task that changes behaviour: `docs/USER-GUIDE.md`, `docs/DEVELOPMENT.md`, the design docs, and the citations with their URLs.

## Review Focus

1. **A dead POKEY on a real 800 reads a varying bus.** The POKEY probe (Task 3) must never pass by chance. Task 3 tests it against `--nopokey`, with and without noise, across several seeds.
2. **START held or stuck from before test 1's cartridge count** must never skip it, and the press that skips must not also leave the result screen. Task 5 tests both.
3. **The console's last byte must not be cut** by the line's timer set-up right after it. Task 6's simulator flags any change to the serial clock less than a byte's time after the last SEROUT write, and a check requires no such flag.
4. **A RAM fault the user went on past, then test 1 on the cartridge,** must give `NOT JUDGED: RAM FAULT` and yellow, never PASS. Task 4 tests it.
5. **VCOUNT stuck below 15 or above the frame's top** must not freeze the round, and a stuck PIA RS1 must not pass. Tasks 1 and 2 test both.

---

### Task 1: Every wait counted (fix 0a)

**Files:**
- Modify: `src/deadtest/frame.asm` (the wait for the frame's top, ~line 46)
- Modify: `src/deadtest/framemac.asm` (`WAITROW`)
- Modify: `src/deadtest/romid/chips.asm` (`WAITFR`)
- Modify: `src/deadtest/stagea.asm` (`FRAMES`)
- Modify: `tools/sim.py` (new `--vcountstuck N`)
- Test: `tools/deadtest.py` (new checks)

**Interfaces:**
- Produces: `WAITROW r`, `WAITFR n` and `FRAMES n` keep their names, arguments and register use, and never loop for ever.
- Produces: `sim.py --vcountstuck N`: VCOUNT reads N always, while the beam's own timing (WSYNC, frames) goes on.

- [ ] **Step 1: Add `--vcountstuck N` to `sim.py`.** Model it next to `--vcounttop`'s (`self.vtop`), with its own line in the docstring. Write the model's self-check: a few lines in `deadtest.py`'s static checks, or a one-line sim run, showing VCOUNT reads N.
- [ ] **Step 2: Write the failing checks in `tools/deadtest.py`:**
  - `'wait-vc0-noram'`: `['--ram','0','--vcountstuck','0']`. Expect by 60 s `chipline('ANTIC','BAD')`, and the turns go on to the PIA line `chipline('PIA','OK')` by 90 s.
  - `'wait-vc200-noram'`: the same with `200`.
  - `'wait-vc0-ram'`: `['--vcountstuck','0']` with RAM. Expect the dead test to reach its RAM screen's verdict row and go on as `c-antic` does. Copy `c-antic`'s expectations, with ANTIC's line BAD.
- [ ] **Step 3: Run `python tools/deadtest.py wait-vc0-noram wait-vc200-noram wait-vc0-ram`.** Expected: FAIL (today the round stops at the first screen).
- [ ] **Step 4: Count every wait.**
  - `WAITROW`: tries counted in X, 256, then it falls through. Rows that carried a colour in X across the wait work it out after the wait, in the two scan lines of room.
  - The frame-top wait: each try is two `sta WSYNC`s, 256 tries.
  - `WAITFR`: counted in Y, which is free there. Check each caller.
  - `FRAMES` (stage A): counted the same way.
  - A frame drawn after a wait ran out may look wrong; the round goes on.
- [ ] **Step 5: Run the three checks.** Expected: PASS. Then `python tools/deadtest.py` (the whole suite) and `python tools/deadtest.py --static`. Expected: all PASS; timings unchanged on a good machine.
- [ ] **Step 6:** `DEVELOPMENT.md`: a line in the frame kernel's section, "every wait is counted"; the docstring for `--vcountstuck`. Run `git checkout -- carts cassettes disks disk-set`, then commit: `0.16: every wait in the dead test is counted: a stuck VCOUNT no longer stops the round`.

### Task 2: The PIA's register selects (fix 0b)

**Files:**
- Modify: `src/deadtest/romid/chips.asm` (the `T_PIA` check, lines ~157-182)
- Modify: `src/deadtest/chips.asm` (stage A's copy, ~lines 150-175)
- Modify: `tools/mkromid.py` (the new PIA line in the generated `romtext.txt`)
- Modify: `tools/sim.py` (`--piars0`, `--piars1`)
- Test: `tools/deadtest.py`

**Interfaces:**
- Produces: a third PIA line `RT_PIA_RS`, `PIA        BAD: REGISTER SELECT`, spoken with the existing phrase "pia, bad".
- Produces: `sim.py --piars0`: the PIA ignores A0, so $D300 = $D301 and $D302 = $D303 (both the ports and the direction registers). `--piars1`: it ignores A1, so $D300 = $D302 and $D301 = $D303.

- [ ] **Step 1: Add both sim options,** with docstring lines and their self-checks.
- [ ] **Step 2: Write the failing checks:**
  - `'rid-pia-rs0'` `['--ram','0','--piars0']`: expect `chipline('PIA','BAD: REGISTER SELECT')` and `said(..., ['pia','bad'])`.
  - `'rid-pia-rs1'`: the same with `--piars1`.
  - `'c-pia-rs0'` (with RAM): stage A's PIA verdict shows the fault, as `c-pia`-style checks already read it.
- [ ] **Step 3: Run them.** Expected: FAIL (today: `PIA OK`).
- [ ] **Step 4: Implement the check.** DDRA and DDRB are parked in X and Y as now.
  - Write $55 to DDRA and $AA to DDRB, then read both back. Then swap the values and read both back.
  - After the $55 write, `PACTL AND #$2C` must read `$28` (bits 2, 3 and 5 as stage B's `SB_CTL` leaves them; bits 0, 1 and 4 are in use). The same for PBCTL after its $55. That catches RS1.
  - The RS faults go to `RT_PIA_RS`; anything else that fails stays `RT_PIA_BAD`.
  - Put X and Y back either way. With a select fault the RAM results may already be spoiled; the line says the PIA is bad, which is the truth.
  - Stage A's copy gets the same order of writes, with its R_SV1/R_SV2 as now.
- [ ] **Step 5:** Generate the new line in `mkromid.py`. Run `python tools/mkromid.py --check`, the three checks, then `python tools/deadtest.py` and `--static`. Expected: all PASS.
- [ ] **Step 6:**
  - Guide: the PIA's section names the register-select fault (A0 and A1 at the PIA's pins: A102 on a 400/800, U23 on an 800XL or 130XE; the design's check 2 citations).
  - `DEVELOPMENT.md`: the check's order.
  - Restore the release files, then commit: `0.16: the PIA check sees a register-select fault (RS0, RS1)`.

### Task 3: GTIA's speaker when POKEY is out (fix 0c)

**Files:**
- Create: `src/deadtest/probe.asm` (the probe macros; included by the show bank now, and by every bank in later phases)
- Modify: `src/deadtest/show.asm` (phase 0's start: the probes, and the new speaker loop)
- Modify: `src/deadtest/text.txt` (the line `POKEY BAD: BEEPS ON THE SPEAKER`), with `tools/mkdtext.py` if the build needs it
- Modify: `tools/sim.py` (`--nopokey`, and the speaker shown in the sound log)
- Test: `tools/deadtest.py`

**Interfaces:**
- **`P_POKEY0 fail`** (macro): POKEY is there.
  - SKCTL 0, then RANDOM must read $FF 8 reads in a row; SKCTL goes back to the dead test's value. On a miss it jumps to `fail`.
  - Uses A and X.
  - This is the first half of the design's `P_POKEY`. The second half (RANDOM changing with SKCTL 3) is POKEY's own deeper check, phase N2.
  - **Plan's call:** a POKEY whose random counter stopped (`--pokeydead`) still keeps its words and tune. `rid-pokey` must stay green.
- **`P_TIMER fail`** (macro): timers 3+4 joined, a short count, STIMER, IRQEN bit 2 set. Then:
  - IRQST bit 2 must read 1 on 16 reads in a row before the count can be up;
  - then read 0 inside a counted loop;
  - then 0 on 8 more reads;
  - then IRQEN is cleared and it must read 1 on 8 reads.
  - It uses A and X, and puts IRQEN back to 0. A varying bus passes about 1 time in 2^40.
- **The speaker loop (`spk_loop`, show bank):**
  - The title row and one ready-made line, drawn by ANTIC alone.
  - The RAM code (the same doom, long and short beeps as the tune's positions), or the charge as four rising beeps, on CONSOL bit 3. Every beep and gap is a counted loop. CONSOL bits 0-2 are written 0.
  - The keys are looked at between beeps, read from GTIA (CONSOL, TRIG0) and PORTA.
  - With the RAM good, a fresh press goes on (today's hand-over). With no RAM it stays in the loop, round after round, and never enters the ROM lines (they are timed on POKEY).
- **`sim.py --nopokey`:** every read of $D200-$D2FF floats: steady at $D2, or varying with `--emptyread noise`. Writes are kept nowhere; no timer runs. **`--seed N`** sets the noise's seed (today `Random(9)`).
- **The sound log:** CONSOL bit 3's changes are in the `--events` log already. A helper in `deadtest.py` counts the speaker's toggles in a span.

- [ ] **Step 1: Add `--nopokey` and `--seed` to `sim.py`,** with docstring lines and self-checks (a POKEY read with `--nopokey` gives $D2, or varies with noise).
- [ ] **Step 2: Write the failing checks:**
  - `'spk-nopokey-ram'` `['--nopokey']`: by 15 s the screen shows `POKEY BAD: BEEPS ON THE SPEAKER`; CONSOL bit 3 toggles at least 200 times between 2 s and 15 s. With `--con START:20`, it hands over: the sim's `dead:` line, as the pass checks read it.
  - `'spk-nopokey-noram'` `['--ram','0','--nopokey']`: the same line by 15 s, and `never(r'OS \$')` to 60 s.
  - `'spk-nopokey-noise-sN'` for N in 1..5: `['--ram','0','--nopokey','--emptyread','noise','--seed',N]`: the speaker line every time.
  - Keep green: `rid-pokey` (`--pokeydead`) as it is, and every check that has POKEY working.
- [ ] **Step 3: Run them.** Expected: FAIL.
- [ ] **Step 4: Write `probe.asm`** with `P_POKEY0` and `P_TIMER`. Each macro's header comment gives its rule, its registers and its count limit.
- [ ] **Step 5: Wire them in.** At phase 0's start in `show.asm`, run `P_POKEY0`, then `P_TIMER`; either fail goes to `spk_loop`. The tune's position logic is reused for which beeps to play; the implementer picks how to share it without RAM (a second copy is fine).
- [ ] **Step 6: Run the new checks, then `python tools/deadtest.py`, `--static` and `--layout`.** Expected: all PASS, with no change on a good machine's round times.
- [ ] **Step 7:**
  - Guide: the RAM screen section gains "with POKEY out: beeps on the speaker". On a 400/800 that's the speaker inside the case; on an XL/XE, the TV's sound (the design's check 3 citations).
  - `DEVELOPMENT.md`: `probe.asm`.
  - Restore the release files, then commit: `0.16: POKEY out: the RAM code on GTIA's speaker, with no RAM`.

### Task 4: Test 1: CRC32 only on stable RAM (fix 0d, part 1)

**Files:**
- Modify: `src/system/t_rom.asm` (`t_rom`'s start and every ROM line's verdict)
- Modify: `src/system/common.asm` if the RAM record is read there
- Modify: the system texts (`NOT JUDGED: RAM FAULT`, `THE DEAD TEST JUDGES THE ROM WITH NO RAM`, `RAM NOT TESTED`)
- Test: `tools/carttest.py`, `tools/disktest.py`

**Interfaces:**
- **`ramstate`** (subroutine, RAM program, `t_rom.asm`): returns A.
  - 0: **stable.** The RAM test ran in this power-on and found no fault, the start's low-RAM check included.
  - 1: **fault.**
  - 2: **not tested.** `SKIPRAM` set, or no RAM test in this load (a tape or disk piece loaded without it).
  - It reads the suite's own record: `SKIPRAM`, and the RAM's entry as the system part keeps it ("the RAM (index 8, shown as test 0)", `system/common.asm` header; `STASH` while `KEEP` is set). The implementer pins the exact bytes from `final`'s `fi_lp`, which already reads "ROMs and the RAM".
- **The rule** (spec table "CRC32 only with stable RAM"):

  | `ramstate` | Test 1 does |
  |---|---|
  | 0 | runs as today |
  | 1 | no ROM read at all: every ROM line says `NOT JUDGED: RAM FAULT`; the page's last row says `THE DEAD TEST JUDGES THE ROM WITH NO RAM`; no ROM item is set; the test's result is "not every test ran" (yellow, the start-up chirp), unless something else failed |
  | 2 | runs, and the page carries `RAM NOT TESTED`; the result can't be better than "not every test ran" |

- The cartridge's self-check of its banks follows the same row.

- [ ] **Step 1: Write the failing checks.**
  - **carttest:** `'t1-ramfault'`: the cart with a RAM fault in bank 3 (`--stuck 3:5:0`); the user goes on (`--con START:t`, after the RAM fault screen). Test 1's page shows `NOT JUDGED: RAM FAULT` and the last-row text; the final result is not a pass.
  - **carttest:** `'t1-skipram'`: S at power-on (`--key`, as the existing S checks press it). The page shows `RAM NOT TESTED`, and the ROM lines name the chips.
  - **disktest:** the same two on the boot disk.
  - **Keep green:** every existing test 1 check, with stable RAM.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement `ramstate` and the rule.**
- [ ] **Step 4: Run the new checks, then `python tools/carttest.py` and `python tools/disktest.py` (alone).** Expected: all PASS.
- [ ] **Step 5:**
  - Guide: test 1's section gives the rule in Mike's words ("rom should be tested for pass/unknown/unstable all without ram, crc32 only if ram is stable") and the three cases.
  - Restore the release files, then commit: `0.16: test 1's CRC32 only on RAM the RAM test passed`.

### Task 4b: the boot disk: its results page and final in their own piece, and test 1's RAM rule there (ruling R22)

Task 4 found the boot disk's ROM piece (an 8K machine, limit $1BFF) with 47 bytes free; the rule costs 199 bytes there (191 at first; 199 with fix round 1's MRUN clear). Task 4 gated the rule off on DISK.

**Files:** `tools/build.py`, `tools/mkatr.py`, `src/system/main.asm` (tpiece), `src/system/common.asm` (RESPAGE, XFINAL), `src/system/t_rom.asm`, and `tools/disktest.py`.

- [ ] **Step 1: Write the failing checks.** In `disktest.py`, the boot disk's `t1-ramfault` (`--stuck` directly: the disk has no dead test) shows `NOT JUDGED: RAM FAULT`, and its `t1-skipram` shows `RAM NOT TESTED`. Run them: FAIL (the rule is gated off on DISK).
- [ ] **Step 2: Split the pieces.** Move the results page and final into their own piece, loaded when they're needed, as the other pieces are. Show that every existing disktest check stays green, and give the free bytes before and after.
- [ ] **Step 3: Remove the DISK gate.** Run the new checks, then `disktest` alone, then `carttest`. Expected: all PASS.
- [ ] **Step 4:** Update the guide's boot-disk test 1 lines and DEVELOPMENT.md's piece table. Restore the release files, then commit: `0.16: the boot disk's results page in its own piece; test 1's RAM rule on the boot disk`.

### Task 5: Test 1: every ROM read twice; START or fire skips the cartridge count (fix 0d part 2, fix 0e)

**Files:**
- Modify: `src/system/t_rom.asm` (`tr_rd`, `tr_flk`, `basread`'s and `gameread`'s callers; `selfchk`, `sk_show`)
- Modify: `tools/build.py` (prints, per image, which way its double read went)
- Modify: the texts (`UNSTABLE` on a chip's own line; `START SKIPS THIS CHECK`; `CARTRIDGE  SKIPPED AT BANK n`)
- Test: `tools/carttest.py`, `tools/disktest.py`, and the tape checks that run test 1 (`deadtest.py` holds some cart ones)

**Interfaces:**
- **The double read:** every ROM test 1 names (the OS chips, BASIC, the XEGS game) is read twice by the image's own CRC32 reader, and the two CRC32s are compared. They differ: that chip's line says `UNSTABLE` in place of its name, and its item is set as the spec's table says (OS 1, BASIC 2, game 7). Same twice and unknown: `UNKNOWN` as now.
  - **Plan's call:** CRC32 twice on every format in this task: it is the spec's own fallback, costs no bytes, and is the faster way on the cartridge. The CRC-8 rider for tapes and disks is Task 5b.
- **The skip:**
  - In `selfchk`'s bank loop, between banks: START (CONSOL bit 0 = 0) or fire (TRIG0 = 0) skips the rest.
  - It counts only after both were seen up at least once since the count began.
  - The row under the counter says `START SKIPS THIS CHECK`. A skip shows `CARTRIDGE  SKIPPED AT BANK n` and makes the result "not every test ran".
  - After a skip the test waits until START and fire are both up before its result screen.
  - **Superseded as built** (the spec's Task 5 As built has the rulings): the line is `DIAG CART  SKIPPED AT BANK n` (ruling R24); START, fire on stick 1 and fire on stick 2 (R29) are each armed on their own once seen up (R28), not "both"; after a skip the wait is for the key that skipped only (R30), counted (65,536 loops of a scan line or two: about 4 to 8 s at most).

- [ ] **Step 1: Write the failing checks.**
  - **carttest** `'t1-unstable-os'`: `--romflaky E000-F000:3` on a 400/800. `OS $E000` shows `UNSTABLE`, and the other two chips are named.
  - **carttest** `'t1-unstable-basic'`: a flaky bit in BASIC (add `--basicflaky LO-HI:BIT` to `sim.py`, the same as `--romflaky` for the BASIC image). `BASIC   UNSTABLE`.
  - **carttest** `'t1-skip'`: `--con START:T` with T inside the count (`CHECKING CARTRIDGE: BANK n OF 86` on the screen). `CARTRIDGE  SKIPPED AT BANK n`, the count stops, the result yellow. Test 1's result screen is still up 3 s after the press: the same press didn't also leave it.
  - **carttest** `'t1-skip-held'`: START held from before the count (`--con START:0:60`, or the joystick's FIRE held) never skips. The count reaches `86 OF 86`.
  - **Keep green:** every test 1 check on every format. The time each adds is printed in the commit message.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement the double read and the skip.**
- [ ] **Step 4: Run the new checks, then `carttest`, `disktest` (alone) and `deadtest`.** Expected: all PASS.
- [ ] **Step 5:**
  - Guide: test 1's lines (`UNSTABLE`); the skip and its key; test 1's new times per format.
  - Restore the release files, then commit: `0.16: test 1 reads every ROM twice; START or fire skips the cartridge count`.

### Task 5b: Test 1 on tapes and disks: the CRC-8 rider where it fits (fix 0d part 3)

**Files:**
- Modify: `src/system/t_rom.asm` (the bit-by-bit reader `crcpg`: a CRC-8, polynomial $07, kept beside the CRC32 in the same pass, then a CRC-8 pass alone; the two compared)
- Modify: `tools/build.py` (a flag, set only on the tape and disk images with room)
- Test: `tools/disktest.py` and the tape checks

**Interfaces:**
- Consumes: Task 5's double read.
- Produces: on the images with the flag, the second read is the CRC-8 rider, not a second CRC32. Same verdicts, same lines. Faster: the spec's table puts it at about 0.95 s more on an XL OS, against 2.6 s for a second CRC32.

- [ ] **Step 1:** Make `build.py` print each test-1 image's free bytes. The rider goes only where it fits; don't trim tested code to make room (Mike's rule).
- [ ] **Step 2:** The checks: Task 5's two `UNSTABLE` checks, run on the boot disk and on one tape that takes the rider. Expected: PASS before and after; they prove the verdicts don't change.
- [ ] **Step 3: Implement the rider.**
- [ ] **Step 4:** Run `disktest` alone, then `deadtest` and `carttest`. Expected: all PASS. `build.py`'s print lists each image's way.
- [ ] **Step 5:**
  - Guide: test 1's times per format, as `build.py` prints them.
  - Restore the release files, then commit: `0.16: test 1 on tapes and disks: a CRC-8 rides the first read where it fits`.

### Task 6: The serial console (fix 0f)

**Files:**
- Create: `src/deadtest/console.asm` (the sender macro `CONSEND`)
- Modify: `src/deadtest/romid/turn.asm` (`rid_sh`: send line Y, before the timers, not on the hold)
- Modify: `src/deadtest/show.asm` (phase 0's start: the round's first line, then the RAM line)
- Modify: `tools/mkromid.py` and/or `tools/build.py` and `tools/mkdtext.py`: the ASCII copies of every line a display bank can show, the RAM lines, and the round's first line
- Modify: `tools/sim.py` (SEROUT to a serial stream; the overrun flag)
- Test: `tools/deadtest.py`

**Interfaces:**
- **The wire format:** plain ASCII, inverse dropped (bit 7 cleared), each line ended with CR LF ($0D $0A).
  - 9600 baud (Mike): AUDF3 86 ($56), AUDF4 $00, AUDCTL $28, giving 9,623 baud NTSC and 9,535 PAL (spec check 26); 8N1; COMMAND left high.
  - SKCTL takes the OS's SIO send value while sending, then goes back. AUDC3/AUDC4 are silent ($A0) while sending.
  - The implementer checks every constant against the Altirra Hardware Reference Manual: https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf.
- **`CONSEND`:** sends the ASCII copy of line Y of this bank. Y is kept; A and X are used.
  - The copies sit in 256-byte pages, up to 6 lines a page, 42 bytes each.
  - `asc_off,y` gives a line's first byte within its page; `asc_pg,y` gives its page. A short compare chain on the page picks that page's loop.
  - Each loop: `lda ascP,x` / `sta SEROUT`, then a delay counted in A (a padded turn: `lda #D` / `nop`s / `sec` / `sbc #1` / `bne`), then the next byte, ending after the LF's delay.
  - **No IRQST poll, so nothing can hang.** D and the turn's padding make each byte at least 2,000 CPU cycles apart: one byte at 9600 is 10 bits x 186 cycles = 1,860. After the LF, one more byte's time passes before anything touches POKEY's channels 3 and 4.
  - The implementer may pick another no-RAM dispatch, if it keeps Y, uses only A and X, and has no uncounted wait.
- **What is sent, and when, in phase 0** (the screen is dark at each of these moments):

  | Line | When |
  |---|---|
  | `DEAD TEST V0.16` (the version from `VDEFS`) | each round's start |
  | the RAM line | before the tune |
  | each ROM line and chip line | as `rid_sh` first shows it, not on its 3 s hold |

  The RAM line is one of: `RAM PASS`, `NO RAM`, `RAM: ZERO PAGE BAD`, `RAM: STACK BAD`, or `RAM: BANK n BAD, BIT b` (n 1-3, b 0-7), chosen as the beep code chooses (the first bad bank, its lowest bad bit).
- **Needs POKEY:** the sender runs only where POKEY's timer already ran this round. In Task 3's speaker loop it is never called.
- **`tools/siocon.py` waits for phase N3 (plan's call).** PuTTY reads the console. The tool's one job PuTTY can't do, `--drive1` (answering drive 1's status request), is needed only when the SIO probe is built.
- **`sim.py`:**
  - Every SEROUT write goes to a serial stream. Each CR LF-ended line is printed as `serial: <text>`, with non-printables as `\xNN`.
  - `serial: OVERRUN` is printed when two SEROUT writes are under 1,860 CPU cycles apart, or when AUDCTL, AUDF3, AUDF4 or SKCTL change under 1,860 cycles after the last SEROUT write (9600 baud).
- **`deadtest.py`:** a `('fn', t, f)` helper `console_matches(t1)`. Every ROM and chip line that `chipline`/`line` sees on the screen by t1 is in the output as `serial: <same text>`, and `serial: OVERRUN` never appears.

- [ ] **Step 1: Add the serial stream and the overrun flag to `sim.py`,** with a self-check: a hand-written SEROUT burst prints one `serial:` line.
- [ ] **Step 2: Write the failing checks:**
  - `'con-noram'`: `['--ram','0']`. `('out','serial: DEAD TEST V0.16',5)`, `('out','serial: NO RAM',10)`, `console_matches(60)`.
  - `'con-ram'` (a good machine): `serial: RAM PASS`, and `console_matches` over the ROM and chip lines that machine shows.
  - `'con-bank3'`: `['--ram','0','--stuck','3:5:0']`, or the check that already makes a bank-3 fault. `serial: RAM: BANK 3 BAD, BIT 4`, the bit as the beep code numbers it.
  - `'con-xl'`: `['--xl','--ram','0']`: the XL/XE lines on the console.
  - `'con-nopokey'`: `['--ram','0','--nopokey']`. `never('serial:')`, and the speaker loop still runs.
- [ ] **Step 3: Run them.** Expected: FAIL.
- [ ] **Step 4: Generate the ASCII copies** in the build, next to each bank's screen lines. The build prints their total size.
- [ ] **Step 5: Write `console.asm`** and call `CONSEND` from `rid_sh` (Y bit 7 clear only) and from `show.asm`.
- [ ] **Step 6: Run the new checks, then `deadtest` (all), `--static`, `--layout`, `--words`, and `mkrread`/`mkromid --check`.** Expected: all PASS. The round's times on a good machine change by under 0.1 s per line.
- [ ] **Step 7: Docs.**
  - **`docs/USER-GUIDE.md`:** a new section, "Logging the dead test on a PC (SIO2PC)". PuTTY: Serial, the adapter's COM port, 9600, 8 data bits, no parity, 1 stop bit, no flow control. Close the disk-emulation program first. Session > Logging > "All session output" for a file. Say that the dead test on the cartridge only sends it, and why, in Mike's words.
  - **`docs/DEVELOPMENT.md`:** `console.asm`, the ASCII copies, the sim's `serial:` lines.
- [ ] **Step 8:** Restore the release files, then commit: `0.16: the dead test's serial console: every line as text out of the SIO port`.

### Task 8: The hand-over with no OS ROM routine (Mike: "don't use the roms use your own routines")

Mike's real 800, the $E000 chip out, RAM in: a key after the dead test gives a black screen and a halt. Spec section "The hand-over with no OS ROM routine".

**Files:**
- Modify: `src/deadtest/main.asm` (`handover`)
- Modify: `src/common/boot.asm` (`entry`: the PIA set by the suite itself)
- Modify: `src/common/display.asm` (`detect`: the machine told by ROM content)
- Modify: `src/common/screen.asm` (`scr_on`: CHBASE at the suite's own font)
- Modify: `src/system/t_gtia.asm` (the ATARI letters from the own font)
- Modify: `src/common/xlram.asm` (the font copy from the own font)
- Modify: `src/tape2/main.asm` (the long memory test's clock, polled)
- Modify: `tools/build.py`, `tools/mkcar.py`, `tools/mkfont.py`, `src/deadtest/font.txt` as needed (the font in the suite's banks)
- Modify: `tools/sim.py` (`--romtrap`; the hand-over seen without `jmp ($FFFC)`)
- Test: `tools/carttest.py`, `tools/deadtest.py`

**Interfaces:**
- **`handover`:** no `jmp ($FFFC)`. It jumps to its own bank's tail at `$BFE0`, which switches to bank 0 and jumps to `$A000` (`jmp entry`): the same entry the OS's start reaches today. It still zeroes `$033D-$033F`, as today.
- **`entry`** (`boot.asm`): after its chip set-up, it tells the machine by ROM content. $C000 reads the same twice, isn't just its page number, and doesn't take a write: that's an XL/XE (`deadtest/ramcode.asm`'s test). Then it sets the PIA: PACTL and PBCTL $3C; DDRA 0; on an XL/XE DDRB $FF and PORTB $FF, on a 400/800 DDRB 0. `detect` gives the same answers as today on every machine the suites run (400/800, XL, XE, XEGS, 1200XL).
- **The suite's font:** the dead test's own (`tools/mkfont.py`, `src/deadtest/font.txt`), extended to every character the suite's screens use (its own design, never a copy of the OS's). It sits in ROM, 1K-aligned, in every bank that shows text where it fits; else it's copied once to RAM at `entry`. The build prints which. The `CHAR ROM $xxxx` line still sums $E000-$E3FF as data.
- **The long memory test's clock:** polled. VCOUNT's wrap is counted at the march's safe points, at least once a frame, and no NMI is enabled. This applies on every format it runs on if it fits, else on the cartridge only. The build prints which.
- **`sim.py --romtrap`:** after the dead test's hand-over, any instruction fetched from $C000-$FFFF is printed as `romtrap: $xxxx` (the first 8, then a count). That covers an interrupt taken through the ROM's vectors. Keep the sim's `dead:` line working at the new hand-over.

- [ ] **Step 1: Add `--romtrap` to `sim.py`,** and keep the hand-over detection. Self-check: today's build, with `--romtrap`, prints fetches at the hand-over (`jmp ($FFFC)` lands at $F125).
- [ ] **Step 2: Write the failing checks** (carttest or deadtest, wherever the cart's go-on checks live):
  - `'go-noE000'`: `['--nochip','E000','--emptyread','noise','--romtrap']` plus the key the existing go-on checks press. Expected: the full diag's first screen with readable text (`FOUND: 400/800`), and test 1's lines by 100 s, including `OS $E000` with its fault. `('out','!romtrap:')`.
  - `'go-noD800'`: the same with `D800`.
  - `'go-xl-romtrap'`: `['--xl','--romtrap']`, a good XL. The menu reached, `!romtrap:`.
  - `'memtest-romtrap'`: the long memory test from the cart's menu (the existing memtest check's args plus `--romtrap`). Its clock runs (its time line advances) and `!romtrap:`.
  - **Keep green:** every carttest, deadtest and disktest check, `FOUND:` lines included.
- [ ] **Step 3: Run them.** Expected: FAIL (`romtrap:` lines; text unreadable with E000 out).
- [ ] **Step 4: Implement the hand-over, `entry`'s PIA set-up and `detect`.** Run the checks: the hand-over ones pass `!romtrap:` except the memtest.
- [ ] **Step 5: Implement the font, and the memory test's polled clock.** Run all four checks. Expected: PASS.
- [ ] **Step 6: Run `carttest`, `deadtest` (all), `--static`, `--layout`, and `disktest` alone.** Expected: all PASS.
- [ ] **Step 7:**
  - **Guide:** going on with a ROM chip out works. On a 400/800, RESET with a chip out may not recover: switch off and on.
  - **`DEVELOPMENT.md`:** the hand-over; the suite's own font; the polled clock; `--romtrap`.
  - Restore the release files, then commit: `0.16: the dead test hands over with no OS ROM routine; the suite's own font and clock`.

### Task 7: Phase 0 done: all suites, deploy, Mike's hardware check

- [ ] **Step 1: `python tools/build.py`** (deploys to `_diag`). Expected: `deployed ...` lines for the changed images.
- [ ] **Step 2: `python tools/allsuites.py`.** Expected: `10 of 10 suites PASS`.
- [ ] **Step 3: `docs/ROADMAP.md`:** Phase 0 built, with what Mike should check on hardware, none of it pulling a chip.
  - the 800 and 800XL with everything in look and sound as before;
  - test 1 on the cartridge: START or fire skips the count;
  - with the SIO2PC on COM3 and PuTTY at 9600, the dead test's lines arrive as text.
- [ ] **Step 4:** Update the memory notes `project-status` and `next-session`. Restore the release files, then commit: `docs: roadmap: phase 0 built; what Mike checks on hardware`.
