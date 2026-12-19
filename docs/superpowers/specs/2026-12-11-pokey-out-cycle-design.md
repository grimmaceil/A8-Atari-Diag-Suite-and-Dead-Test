# POKEY out: the dead test stays and cycles its tests (design)

Date: 2026-12-11. Branch `rom-id`. **Approved by Mike, 2026-12-12** ("approve the POKEY-out design too"); built first by `docs/superpowers/plans/2026-12-12-pokey-out-first.md`. This design amends the flow-first plan
(`docs/superpowers/plans/2026-12-01-flow-first.md`). It mostly changes Task 11, and it also touches
Tasks 12, 13, 15, 17 and 18. Ledger: `.superpowers/sdd/2026-12-01-flow-first/progress.md`.

**As built (v0.16.2, the POKEY-out plan's Tasks P1 and P2, 2026-12-12):**
the cut-down first build. `docs/DEVELOPMENT.md`, "The ROM phase", has the
code.
- Built: the out rule (D1, `P_POKEYOUT`); no input read (D2); no hand-over;
  the ROM phase's turns after the code with the RAM good too (approach 1);
  the plain show's row 22 (D5, D8); the RAM's line on the speaker's screen
  while the code plays, with RAM and without (the 2026-11-27 design's 28
  lines).
- "Out" is carried nowhere: each place asks `P_POKEYOUT` again (the
  speaker's screen, each gap between beeps, the code's end, each plain
  screen, the hand-over).
- Not yet: the words on the console speaker (Task 12); the results page
  (C16); the cycle with the PIA bad too (Tasks 8-9: such a round loops the
  RAM test and the code only); `RAM: SEE THE PIA LINE`; a model for "every
  timer dead, RANDOM working".
- A turn's screen is on for 4.6 s (1.54 s, then 3.07 s), a turn 4.7 s.

**Revised by Mike's ruling F14-2 (2026-12-19, task POG on `romloop`):**
D2 ("no input is read") now covers the keyboard alone: POKEY's registers
read the empty bus, so its keys are never read, but START and fire
(behind `P_GTIA`) and the stick (behind `P_PIAF`) are, and with bank 1
proved a press between the code's beeps goes on to the suite (a stick's
left or right whatever GTIA says: D9's last resort widened for POKEY
out); the results page's row 22 is C18's `START=GO ON  SELECT=TONES
OPTION=FLASH`; the hand-over's POKEY gate went. Unchanged: no RAM, or no
trusted input left, loops by itself; the turns read nothing; the door
never goes on by itself (no F1, no F6). docs/DEVELOPMENT.md, "POKEY out".

**As built later (the flow-first plan's Task 11, 2026-12-13):** the
results page (C16) while the code plays where RAM passed (D8's "with bank
1 good the results page shows stage A's rows"), row 22's notice on it
(D5); with no RAM the turns from the code's second pause; a POKEY lost in
the show bank's waits starts the round again within a frame (the
heartbeat); timer 4 dead keeps the keyboard (C5) and the words (the first
pause). The bad-PIA round's cycle came with Tasks 8-9.

## Why

Mike, 2026-12-11: "when pokey is out the input is triggered by the floating bus causing the tests to
advance in an unuseful maner. The best thing in only the pokey out fault not the other pokey faults
to stop at the dead test and cycle individual tests."

With POKEY out, the suite reads its keyboard (KBCODE, SKSTAT) from the empty bus:
- **400/800 (a varying bus):** random keys drive the suite. S skips the RAM test, and random keys
  walk the menu (paddles, video modes, the long RAM test). The keyboard test fills with noise. See
  the flow audit's #9 (FX5-S), `.superpowers/results/2026-12-01-flow-audit/FLOW-AUDIT.md`.
- **XL/XE (the bus reads $FF):** the suite runs, but its keyboard tests fail or wait.

Nothing the suite can do with POKEY out is worth more than what the dead test shows without it.

**Ruling F14 (Mike, 2026-12-11):** with POKEY out, the dead test never goes on to the suite. Instead
it cycles its tests, one test per screen, round after round. The other POKEY faults go on to the
suite as the plan has them.

Mike, later the same day: "start or fire can't continue it's always supposed to be a loop delay 3
secounds. Those functions depend on pokey and you have to test other hardware kepping in mind all
the inputs are triggered." So a POKEY-out round reads **no input at all**: every input may read as
pressed. The cycle runs by itself, about 3 s a screen, and every other test must give the right
verdict with every input reading as pressed.

## What Mike sees

Each round with POKEY out runs these steps:

1. `TESTING THE RAM` (as today).
2. **The code and the first screen.**
   - With bank 1's RAM good: stage A runs (the OS chips with CRC32, the chips). Then the round's
     code plays on the console speaker, with the results page (the plan's C16: stage A's rows in
     the proved page) on screen.
   - With no RAM: the code plays with the RAM's own screen: the plain show's RAM line, which names
     the first RAM fault as the code tells it (`NO RAM`, `ZERO PAGE BAD`, `STACK BAD`,
     `BANK n BIT b BAD`; the 2026-11-27 design's "The RAM screen in the plain show").
3. **The ROM phase's screens, one test each:**
   - the OS regions (XL/XE: $C000, $D800, $E000, $F000; 400/800: $D800, $E000, $F000);
   - ANTIC, GTIA, POKEY and the PIA.

   The machine test still runs first and has no screen (D7). Each screen is the plain show (the
   plan's Task 10): the title, the test's line and row 22's line. The line shows, its words play on
   the console speaker, and then it stays about 3 s (D10).
4. The next round. The suite is never reached.

The keys: none. With POKEY out, no input is read (D2): not START, SELECT, OPTION, fire, the sticks or
the keyboard. Every one of them may read as pressed. So:
- nothing goes on to the suite, skips a screen, restarts the round or turns the screen off;
- no input is reported as held (the plan's F4 warning would fire on all of them).

A turn's screen (the plain show: drawn by ANTIC from a display list in ROM, the CPU free to time it
and play the words):

```
 0|#dead#test#########################v0.16
 9|POKEY      BAD
22|POKEY OUT: NO KEYS, IT LOOPS BY ITSELF
```

## Which POKEY faults are "out"

This is call D1. The rule uses only checks that a bus can't pass:

- **POKEY is out when** `P_POKEY0` fails: after SKCTL 0, RANDOM doesn't hold $FF. That covers a
  400/800's varying bus and a stuck bus.
- **POKEY is also out when** `P_POKEY0` passes but nothing else of POKEY answers. All three of these
  must hold:
  - RANDOM never changes over 16 reads with SKCTL 3 (`P_POKEY1`'s first half);
  - `P_TIMER` fails (timers 3+4);
  - `P_TIMER2` fails (timer 2 alone; the plan's Task 10).

  This is an XL/XE's bus, which reads steady $FF.
- **Otherwise POKEY is there but faulty,** and the round follows the plan's flow. The keyboard is
  trusted by the plan's C5. A press goes on. The suite marks what needs the bad part NOT TESTED.

How the simulator's faults fall:

| Simulator fault | Out? |
|---|---|
| `--nopokey` (the 400/800 bus or the XL/XE $FF bus) | out |
| `--nopokeyat N` | out from the first round after N s |
| `--pokeyt4dead` (RANDOM, timers 1 and 2 work) | not out |
| `--pokeydead` (RANDOM steady $FF, timer 1 dead, timers 2-4 work) | not out |
| every timer dead, RANDOM working (no simulator model yet) | not out |

The round probes again each time, so a POKEY that comes and goes is judged afresh every round.

## Approaches

How the screens look (Mike picked B, 2026-12-11: "b, what I meant"):
- **A.** The round loops on its own, one page of results. This is the smallest change.
- **B.** One test per screen, stepping on its own. **Picked.** (My first sketch had START or fire to
  skip; Mike ruled that out: no input with POKEY out.)
- **C.** B, plus the suite's tests that don't need POKEY (the picture test, the long RAM test) moved
  into the cycle. This is later work: it needs RAM and more banks.

How B is built (Mike picked 1, 2026-12-11):
1. **The ROM phase for every POKEY-out round.** Its turns already show one test per screen. This adds
   the RAM-good case: stage A's results page while the code plays, then the turns. With RAM or
   without, it is the same cycle and the same code. **Picked.**

   Cost: with RAM good, the no-RAM OS lines run as well as stage A's CRC32s. That goes against F3
   ("with RAM good keep stage A's CRC screen; the no-RAM ROM lines don't also run each round"), as an
   exception for POKEY out only.
2. **Page through stage A's results in RAM,** with the ROM phase only with no RAM. Not picked: it
   means two cycles to build and check, and more display code.

## Goals

- With POKEY out, nothing goes on to the suite: no press, no going on by itself (F1, F6), no pass's
  hand-over.
- One test per screen, round after round. Every screen reads its part again each round.
- Every test that doesn't need POKEY shows its result:
  - the RAM (its own screen while the code plays);
  - with bank 1 good, stage A's OS CRC32s and chip rows (the results page);
  - the OS regions, ANTIC, GTIA, POKEY (BAD) and the PIA, each on its own screen with its words.
- No input is read with POKEY out. The cycle runs by itself, about 3 s a screen.
- Every other test's verdict is right with every input reading as pressed.
- The other POKEY faults keep the plan's flow: they go on to the suite, which marks NOT TESTED.

## Non-goals

- The suite's tests inside the cycle (the picture test, the long RAM test): option C, later.
- The 8K standalone. It has no POKEY probes and no ROM phase, so it is unchanged (md5 `763fc278…`).
- POKEY failing after the hand-over, inside the suite: the suite's own probes cover it (Tasks 17-18).
- The serial console with POKEY out: there is none, because POKEY is the serial port.

## Anti-goals

- A cycle that advances, restarts, blanks or warns because an input reads as pressed. With POKEY out
  nothing reads an input.
- A test of another chip that fails, passes or hangs because its inputs read as pressed (the GTIA
  and PIA turns, the results page's rows).
- A dead end (R86: "a fault is never a dead end"). The cycle never stops, and every round re-runs
  the tests.
- A cycle that waits for a press. It always goes on to the next screen by itself.

## Constraints

- **No RAM needed.** The turns run on registers, as the ROM phase does today. With bank 1 proved,
  they may use the proved page.
- **Nothing timed on POKEY.** The screens use the plan's Task 10 plain show (the frame clock or
  counted loops).
- **The words play on the console speaker** (the plan's Task 12; F7: both outputs).
- **F5: a bad-PIA round keeps no state in the PIA.** The ROM phase keeps its state in the PIA today:
  PACTL bit 1 says "in the ROM phase", and the page bits are PACTL and PBCTL bit 4. With the PIA bad
  as well, the cycle runs on the bad-PIA banks of Tasks 8-9.
- **Banks are free.** The show bank is tight.
- **Wording:** 40 columns at most. Mike may reword.
- **The suites run only on the bench** (`python tools/bench.py --build --nodeploy`).
- **F13:** no deploy to `_diag` until Task 9 empties the known gaps.

## How the plan changes

- **Task 11 (rewritten around F14):**
  - The out rule above (D1).
  - With POKEY out:
    - No input is read anywhere in the round (D2): the speaker round's `spk_k` (START, fire, SELECT,
      the sticks), the turns' key reads (`rdisp`, the plain show's `PS_KEYS`), the stuck-input
      sample (F4) and the results page's keys.
    - The round never hands over: not on a press, not after a pass.
    - After the code, the ROM phase runs with RAM good too. Its gate, "no RAM anywhere", opens for
      POKEY out.
    - The turns' words play with RAM good too. Today `spk_n` sends a node only when every bank's
      mask is nonzero.
  - The results page (C16) stays as planned, shown while the code plays.
  - Each turn: its line, its words, then about 3 s, then the next turn (D10).
  - The plain show's display lists gain row 22's line for these rounds (D5, D8).
  - The other POKEY faults keep Task 11's planned flow: timer 4 dead keeps the keyboard, the words
    and going on.
  - Checks:
    - `pk-out`, `pk-out-xl`: never hand over in 150 s; every turn's line comes in order, each held
      about 3 s after its words; two rounds.
    - `pk-out-allheld`, `-xl`, `-noram`: POKEY out with every input held from power-on (START,
      SELECT, OPTION, fire, every stick direction, the keyboard's random bus). The same lines, in
      the same order, at the same times as `pk-out`: no skip, no restart, no blank screen, no
      "HELD" warning, no hand-over. Every chip line the same as with no input held (GTIA, PIA OK).
    - `pk-out-start` becomes a cover: START at 30 s changes nothing.
    - `pk-noram*` stays.
    - `pk-t4*` and `pk-t4-key*` still go on.
    - New: `pk-pokeydead-go` goes on.
    - New: `pk-late-*` (POKEY lost at 6 s): the next round never hands over.
    - The 400/800 bus across seeds: never hands over, the same lines at the same times.
  - Mutants:
    - the hand-over left in `spk_k` (`pk-out-start` fails);
    - SELECT read in a turn (`pk-out-allheld` fails: the round restarts);
    - the out rule as `P_TIMER` alone (`pk-t4-key` fails);
    - the RANDOM check dropped from the rule (the every-timer-dead check fails, once the simulator
      has a model for it).
- **Task 12:** the words reach the cycle's turns with RAM good too.
- **Task 9:** unchanged. Its bad-PIA round with bank 1 proved and POKEY there still goes on at a
  press (`np-turn-key`): POKEY is there, so D2 doesn't touch it.
- **Task 13:** row 22 shows POKEY out's line. The last resort (`in-last`, `in-last-xl`: POKEY and
  GTIA out, stick left) goes: with POKEY out nothing is read (D9); its checks expect no hand-over.
- **Task 15:** F1 and F6 don't apply with POKEY out. `two-none-alone` (POKEY, GTIA and PIA out) now
  expects no hand-over. GTIA out alone still goes on by itself (F6).
- **Tasks 17-18:** the cartridge never reaches the suite with POKEY out.
  - Their work for an untrusted keyboard stays, because the other POKEY faults still reach the
    suite.
  - Their checks that drive `--nopokey` into the suite move to a POKEY fault that still goes on, or
    are dropped where they only covered POKEY out.
  - The flow audit's #9 (FX5-S) is answered by F14 for the cartridge.
- **Docs, in Task 11's docs step:**
  - the guide's "With POKEY out: beeps on the speaker" (the cycle by itself, no keys, no suite, no
    serial);
  - DEVELOPMENT, the tree design, CHANGELOG.
- **The ledger:** F14 and the calls below.

## Left to the builder

- Where "POKEY out" is carried from bank to bank: which code runs, the CPU's registers, or, with
  bank 1 proved, the proved page. With the PIA bad, never the PIA (F5).
- How the results page hands over to the first turn.
- How the RAM's line is picked for its screen with no RAM (from S and the PIA, as the 2026-11-27
  design has it; with the PIA bad, `RAM: SEE THE PIA LINE`).
- The round's time, measured with RAM good and with no RAM.
- A simulator model for "every timer dead, RANDOM working", if the RANDOM check is to have a mutant.

## The calls in this design (Mike can change them)

- **D1.** The out rule above. A POKEY with every timer dead but RANDOM working is "not out": its
  keyboard is real, so it goes on as the plan has it.
- **D2 (Mike's rule).** With POKEY out, no input is read: every input may read as pressed. Rounds
  with POKEY there keep their keys as the plan has them (a no-RAM round with POKEY there: SELECT,
  OPTION as today).
- **D3.** (Dropped: SELECT is not read with POKEY out.)
- **D4.** The round's code plays once a round, before the screens, as today.
- **D5.** Row 22 reads `POKEY OUT: NO KEYS, IT LOOPS BY ITSELF`, with RAM or without, and on the
  results page.
- **D7.** The machine test (400/800 or XL/XE) gets no screen of its own. The list of OS regions
  already tells which machine it found ($C000 is only on an XL/XE). A screen would need a new turn,
  its lines and words, and room in the full word banks.
- **D8.** The screens are the plain show (title, line, row 22), not the RAM rows with row 9.
  That is "one test per screen" as picked, and it is nearly free: Task 10 builds it, and with POKEY
  out nothing else can time a screen with no RAM. The RAM's result gets its own screen instead
  (while the code plays), and with bank 1 good the results page shows stage A's rows.
- **D9.** With POKEY and GTIA both out, Task 13's last resort (stick left or right) is not read.
- **D10 (from Mike's "loop delay 3 seconds").** A screen holds about 3 s after its words (the ROM
  phase's hold today), so a screen is on for its words plus 3 s. The ROM phase's 1.5 s before the
  words stays.
- **D6.** This lands as Task 11's rewrite, in the plan's order: after Task 6's fixes and Tasks 7-10.
  It needs Task 10's timing without POKEY, and nothing deploys before Task 9 anyway (F13).
