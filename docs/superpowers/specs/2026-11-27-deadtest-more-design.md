# More in the no-RAM dead test, and every failure a branch: design

Design, 2026-11-27. The companion of the diagnostic-tree design
(`2026-11-26-deadtest-tree-design.md`, "the tree design" below), which is
approved and not yet built. This document extends it. It uses its words
(round, line, turn, finding, spine, walk, page, section, fresh press) and
its rules. Where it changes one of its rules, "Where this changes the tree
design" says which and why. For the 8 Mbit cartridge first, then the 16K
standalone, on branch `rom-id`, version 0.16.

It is planned from the research digest
(`.superpowers/sdd/2026-11-27-deadtest-more/research-digest.md`). Nothing
in it has been run in the simulator or on hardware yet.

Every choice Mike did not make himself is marked **(my call)**. Every
hardware claim that is reasoned and not read from a source is marked
**(inferred)**; one not yet measured is **(unverified)**.

## What Mike asked for

1. "provide as much useful information as is possible in the dead test on
   a very sick machine."
2. "What we are doing now is moving parts as we can to the dead test
   specifically to run under the no ram constraint."
3. "The diag has become more of a proving test than a diag test compared
   to dead test. Some redundancy is ok as one helps with a sick machine
   and then the second stage goes on to prove it is good."
4. **The central rule:** "Is as much as possible running without ram or
   other sick chips, each failure would create a new branch in the
   diagnostic tree to still be able to test as much without it."

So the dead test is the diagnosis and the full diag is the proof. A check
may be in both.

## What Mike has decided

| # | Mike | So |
|---|---|---|
| 1 | "In the dead test we continue even with no ram we just are unable to continue in to the current diag tests." | With no RAM the round still runs, every check in it. Only the hand-over is out |
| 2 | "after dead test it should cycle ram and chips too not just notifications but tests too." | Every round runs the tests again, as the tree design has it. Nothing is shown from an earlier round |
| 3 | "if we have a fault. continue should be an option except for no ram." | The tree design's "Going on to the full diag" table is kept as it is. This design adds one thing to it: a held or dead input no longer takes the option away (see "The keys") |
| 4 | Test 1: "in crc32 it should also check stability crc8 is sufficient but if it's faster do the crc32 twice instead to check stability since we have some ram." | Every ROM test 1 names is read twice. The faster of the two ways, per format. See "Test 1" |
| 5 | He likes test 1's lines: "crc32 break down which does id one chip just 'bad'" | Test 1 keeps one line a chip; `UNSTABLE` is a chip's own word on its own line |
| 6 | "Everything sound excellent! All are good ideas." | Every candidate in the digest is in: see "The new checks". They are ordered by use on a very sick machine; the proving kind is last |
| 7 | "One caution is that the cart check takes a lot of time so it should have a skip." | Test 1's cartridge self-check can be skipped; its line then says `SKIPPED`. The dead test's own cartridge check reads one bank and takes half a second |
| 8 | The branching rule covers the ROM chips: "... and rom tests too" | A failed, unstable or missing ROM chip or region does not stop or spoil the judging of the others. Each chip is judged on its own reading. On his 800 with the $E000 chip out he expects `OS $D800 PASS`, `OS $E000 UNSTABLE`, `OS $F000 PASS`. See "The ROM chips are branches too" |
| 9 | "rom should be tested for pass/unknown/unstable all without ram, crc32 only if ram is stable." | In the dead test every ROM verdict comes from the no-RAM reader, on every machine, with RAM or without. Test 1's CRC32 gives verdicts only when the RAM is proven stable. See "CRC32 only with stable RAM". Until phase 1 retires stage A's CRC32 rows, D3's FX7 (built) gives them a CRC-8 second pass, `UNSTABLE` with RAM (`2026-11-30-signals-and-mister-fixes-design.md`): it lives one phase and is retired with them in D4 |
| 10 | Earlier rulings | They stand as the tree design has them: one voice, 4-bit, 15.7 kHz; a dead PIA does not block going on; the XL/XE ROM lines on one screen; the pass page held 15 s in all; never chip swapping; easiest and visual first; "R T F M" and `RTFM <section>`; the guide cites the manuals; a stuck input is a friendly orange signal with pew beeps; each format carries only code it can run |
| 11 | His answers to the coordinator's eight questions, 2026-11-27: "1 thru 8 look good" | See "Mike's answers (2026-11-27)". His SIO2PC remark adds the serial console, check 26 |

## The design in one page

- **Every check says what it needs:** which chips, RAM, the picture, the
  sound, the keys, a clock.
- **A need is probed where it is used.** There is no RAM to remember that
  a chip failed, so a check asks again, in a few instructions, in
  registers, with a counted limit. The answer is which copy of the code
  runs next. Nothing is kept in a chip.
- **A check whose need is out says so:** `NOT TESTED: POKEY BAD`. It never
  says `BAD` for another chip's fault, and it never waits.
- **Every wait has a limit.** A counted loop or counted code, never a
  chip's answer alone.
- **Each channel has a second way:**

  | Channel | First | Then | Then |
  |---|---|---|---|
  | the time a line stays | POKEY's timer, with the frame kernel | a counted loop, with a plain screen | |
  | sound | the words (POKEY and ANTIC's line clock) | POKEY's tones, counted | the console speaker (GTIA), counted |
  | picture | ANTIC and GTIA | sound only | |
  | going on | the keyboard (POKEY) | START or fire (GTIA) | stick left or right (PIA), only when both others are out |
  | the text log (a PC) | the SIO port's DATA OUT (POKEY) | none: with POKEY bad it just stops | |

- **The ROM chips are branches too (Mike).** Each chip is judged on its
  own reading. A neighbour that is gone can keep nothing from `PASS` but
  itself.
- **Every ROM verdict in the dead test is the no-RAM reader's (Mike).**
  Test 1's CRC32 judges only when the RAM is proven stable.
- **The walk needs none of this.** In the spine every check sits below
  everything it needs, so the walk only reaches a check when its needs
  passed a moment before. One finding a round, the first fault, as in the
  tree design.
- **A round has two parts (my call):** the diagnosis (the tree design's
  round, with the new checks in its lines) and then the things to look at
  and listen to. The finding still comes after about a minute.
- **The proving kind** (modes, players by DMA, artifacts, the light pen,
  the CPU's name, the 130XE's banks, the cassette motor) is last in the
  round, last in the build, and only in a round that passed **(my call)**:
  the walk ended at the pass page, at a friendly finding (H1, P1) or at
  spine 7 (`NOT ATARI`, `WRONG SET`). Never after a fault finding.
- **Test 1** reads every ROM twice, and its cartridge count can be
  skipped with START or fire (Mike).
- **Phase 0** is six small changes to today's code, for Mike to test
  first. The last is the serial console: every line out of the SIO port
  as text, for a PC.

## Goals

1. A very sick machine gets every result its working parts can give. One
   dead chip takes away only the checks that need it.
2. No fault of one chip stops the round or silences it. With POKEY dead
   there is still a sound; with ANTIC dead the sound still carries the
   results.
3. Every line that could not be tested says so and names why.
4. The dead test tells more: held inputs, the video standard, the SIO
   port, the memory switching, the cartridge port, what only eyes and
   ears can judge, and a text log for a PC.
5. Nothing new uses RAM, zero page or the stack.
6. Going on stays an option with any fault but bad RAM (Mike).
7. Test 1 never passes a ROM that read differently twice, and never
   judges a ROM with RAM that is not proven.
8. One ROM chip's fault never changes another ROM chip's line.
9. A machine with no picture still gives a PC every result, as text out
   of the SIO port (Mike's idea).

## Non-goals

- Repeating the tree design. Its reader, its board rules, its findings
  and its 16K plan stand.
- BASIC and the XEGS game in the dead test. They sit behind the
  cartridge; switching it off removes the running code (AHRM p 36; XLFSM
  1-13). Test 1 reads them, with RAM.
- Real interrupts. IRQ, NMI and BRK go through RAM vectors. NMIST and
  IRQST are polled.
- Anything remembered across a round: a key map, a paddle's range, an
  answer.
- Judging colour or sound by machine. Those are by eye and by ear, and
  never a finding.
- The crystal's frequency. Everything runs from the one crystal (digest).
- Serial input with no device, the PROCEED and INTERRUPT levels, and the
  SIO clocks: POKEY has no loop-back, and SALT used a jumper plug. Mike's
  "loopback dongles" idea stays on the roadmap.
- Naming a RAM chip. That waits for the RAM chip map, as before.

## Anti-goals

- **A check that reports its neighbour's fault.** `GTIA BAD` because
  ANTIC is dead is wrong advice.
- **A wait with no limit.**
- **Flow state in a chip under test** (the tree design's rule). A probe's
  answer is used at once and dropped.
- **A fault signal for something friendly.** A held key, a plugged-in
  paddle, no disk drive: orange and pew beeps, or plain words. Never red,
  never the low tones.
- **A longer wait for the finding.** The new by-eye pages come after it.
- **Chip swapping,** as before.
- **Byte-shaving tested code.** Phase 0 changes tested code only where it
  is wrong.

## Constraints

Those of the tree design, and:

- **Storage is unchanged.** S, DDRA, DDRB and the two bit 0s hold the RAM
  results. A, X, Y, the flags and which code runs are all there is.
- **A check that must use DDRB as a direction register** (anything that
  drives PORTB on an XL/XE) parks DDRB's value in a register first and
  puts it back, as the PIA check does.
- **PORTB on an XL/XE:** bits 4 and 5 are never driven low (the 130XE's
  bank switches), outside the 130XE check itself.
- **Three kinds of code touch RAM on purpose,** and the static check
  lists them by bank and address: the RAM test, the machine test's write
  at $C000, and the new cell probes (the OS-off check, the 130XE check).
  Each puts back what it changed.
- **The decimal flag** is set on purpose only in the CPU check's bank.
- **PACTL and PBCTL bit 3** (the cassette motor, the SIO command line)
  are written low only inside the SIO turn and the motor turn, and are
  back at $3C, with bit 0 as it was, before the turn ends. The
  serial console writes neither: COMMAND stays high.
- **One wait cannot be given a limit:** a write to WSYNC on an ANTIC that
  holds the CPU's RDY line low for ever. The CPU stops and no code runs.
  The guide's A1 section says so, and the round's life sign (below) tells
  it from a dead machine **(inferred; what a dead ANTIC does to RDY is
  unverified)**.
- **Round time.** The finding or the pass page comes within about 75 s of
  the round's start. See "The round".
- **Banks.** About 30 are free after the tree build. See "The bank
  budget".

## Where this changes the tree design

| Tree design | Here | Why |
|---|---|---|
| "With one held, the round runs silent and nothing goes on" | A held input group is ignored. The other groups still go on. The round has no words but has beeps | Mike: "continue should be an option except for no ram" |
| "PACTL and PBCTL are only ever written with bits 5, 4 and 3 set" | The SIO turn and the motor turn write bit 3 low, and put it back | the SIO command line and the motor are what they test |
| The finding's page: "No frame kernel" | The page is still ANTIC's own. A small kernel of counted WSYNCs only switches PRIOR for the bars below it, and is left out when ANTIC's clock is out | the bars cost no round time there |
| GTIA shows `--` when ANTIC is bad | GTIA is judged as far as it can be without ANTIC; the rest says `NOT TESTED: ANTIC BAD` | the central rule |
| A mixed PAL and NTSC set reads `GTIA BAD`, finding G1 | finding V1 | neither chip is bad |
| Spine check 0: the running bank's CRC, once | read twice; C2 is new | the cartridge port's contacts |
| "Later turns": inputs, the self-test row, the life sign | built here, in phases N1 and N4 | Mike: all in |
| A press goes on when "seen on POKEY or GTIA" | and the chip that saw it must pass its short probe at that moment | a dead POKEY's bus can read as a press |
| The round is about a minute | the diagnosis is about 75 s; the whole round about 85 s with a finding | the new checks |
| `OS $F000` rule 1: "same set as the $E000 chip (or that chip not read)" | kept, and made the general rule: a set is compared only when both chips are HOME. Stated for every line and for the walk | Mike: "and rom tests too" |
| XL/XE: `PASS` "only when every chunk agrees"; a good part of a bad chip is `OK HERE` | the same for a one-chip image. For an image listed as a 1200XL's, the two 8K halves are two chips (U12, U13) and each passes on its own | the same rule: a missing U12 must not spoil U13 |
| XL/XE: the chain reads on from $C000 and a match is "the image, good that far" | each chunk's CRC-16 starts from a fixed start (a restart per chunk), with a table for each chunk **(my call)** | each region is judged on its own: a bad or missing chunk cannot spoil another's line. It costs tables; see the cut order in "The bank budget" |

Nothing else in the tree design changes.

## Approaches considered

### How the work is ordered

| | Approach | For | Against |
|---|---|---|---|
| **A** | **One design, folded into the tree build: phase 0, the tree's phases 1-4 with the branching rule, the new turns, the 16K, the proving extras (chosen; the coordinator's call)** | the round's time, the banks and the findings list are planned once; phase 1 is written once | a longer road before the last pages |
| B | New turns on today's dead test first | Mike sees new checks soonest | the tree's phase 1 rewrites the round, so every new turn would be written twice |
| C | A separate project after the tree | the tree build is not disturbed | the round time, the banks and the findings list depend on each other; the tree's lines would be built without the branching rule and then reopened |

### How a branch is chosen with no RAM

| | Approach | For | Against |
|---|---|---|---|
| **1** | **Probe the need at the point of use; the answer is which code runs (chosen)** | no memory; a chip that fails only sometimes is caught each time; the tree design already "works out again" | each probe costs time (the longest is one frame) |
| 2 | Keep a "bad chips" mask in the PIA or POKEY | one probe a round | flow state in a chip under test; the PIA may be the dead chip |
| 3 | A copy of the whole round for each set of dead chips | no probes | 16 sets of chips; does not fit |
| 4 | The mask in two CPU flags | no chip | the chains and the word player need the flags, and two bits are not four chips |

### How a line is timed when POKEY's timer is out

| | Approach | For | Against |
|---|---|---|---|
| **a** | **A plain screen (the title and the line, drawn by ANTIC alone) and a counted loop (chosen, my call)** | the tested frame kernel stays; the same branch serves a dead ANTIC; the CPU is free to beep on the speaker | with POKEY bad the RAM rows are not above the line; the RAM result is one line of its own |
| b | Rewrite the frame kernel to count its rows by WSYNC and its frames in X | one clock; the full screen with POKEY bad; no POKEY in the flow at all | rewrites tested, hardware-proven display code in every display bank, with cycle-exact rows. Kept as the fallback if Mike wants the full screen with POKEY bad. New kernels (the bars, the keys page) are built this way from the start |
| c | Count frames in a spare register under today's kernel | smallest | there is none: the kernel uses A and X, and Y is the line |

### Where the new checks show

| | Approach | For | Against |
|---|---|---|---|
| i | A spoken line for each new check | every result heard | about 6.5 s and 0.8 bank a word each; the round passes three minutes |
| **ii** | **Silent checks inside the existing lines; a line of their own only on failure; spoken lines only for SIO and the video standard (chosen; the digest's advice)** | the round grows by about 15 s | a silent check that passes is not seen. The guide lists what each line covers |
| iii | A second cartridge mode, picked by a key at power-on | the round stays short | a sick machine may have no working key |

## The branching model

### The rules

| # | Rule |
|---|---|
| B1 | Every check has a row in "What each check needs". The build stops when a check has none |
| B2 | A need is probed at the point of use. The probe is a macro: registers only, a counted limit, two ways out. Its answer picks the code that runs next and is kept nowhere |
| B3 | A line whose need is out shows `NOT TESTED: <chip> BAD` and says "<name>, not checked" (the word is there already). It is never `BAD` |
| B4 | Every wait is counted. No loop ends only on a chip's answer |
| B5 | A channel that is out falls to the next one in its row of the table in "The design in one page" |
| B6 | No flow state in a chip under test (the tree design's rule, unchanged) |
| B7 | In the spine a check sits below everything it needs. So the walk never has to ask whether a need is out: it would have stopped there |
| B8 | A check never changes what a later check needs without putting it back: DDRA, DDRB, PACTL, PBCTL, SKCTL, AUDCTL, PORTB |

### The probes

Each is run where a channel is about to be used. All are new macros in
`src/deadtest/probe.asm` **(my call)**. Times are estimates.

| Probe | Asks | How | Limit | Time |
|---|---|---|---|---|
| `P_FRAME` | does ANTIC count lines and frames? | VCOUNT must change, pass 100 and come back under 8, inside a counted loop | counted in X and Y | under 1 frame when it passes; about 40 ms when it fails |
| `P_LINE` | does WSYNC give the line clock? | read VCOUNT, two WSYNCs, VCOUNT must differ; four times running | 8 WSYNCs | 0.5 ms |
| `P_TIMER` | does POKEY's timer run? | timers 3 and 4 joined, a short count, STIMER: IRQST bit 2 must read 1 at once, 0 inside a counted loop, and 1 again after IRQEN is cleared | counted in X | 2 ms |
| `P_POKEY` | is POKEY there at all? | with SKCTL 0, RANDOM must read $FF 8 times in a row (AHRM p 103), read from 9 cycles after the write or later (p 112: 1s fill it a bit a cycle); then with SKCTL 3 it must change within 8 reads. SKCTL is put back to 3 | 8 + 8 reads | 0.2 ms |
| `P_GTIA` | does GTIA's console port answer? | write 7 to CONSOL: bits 0-2 must read 0. Write 0 again (AHRM p 158, 436) | none needed | 0.1 ms |
| `P_PIA` | does the PIA hold what is written? | the PIA check, with DDRA and DDRB parked in X and Y (the tree design's, with phase 0's fix) | none needed | 0.2 ms |
| `P_XL` | is this an XL/XE? | the machine test, as built | as built | as built |

- The **clock probe** for a kernel screen is `P_FRAME` then `P_TIMER`.
  Both pass: the kernel show. Either fails: the plain show.
- The **voice probe** for a phrase is `P_LINE`, `P_POKEY`, and no input
  held. All pass: the words. Else `P_POKEY` and `P_TIMER`: POKEY's tones.
  Else the speaker.
- A probe that passes proves the channel for that moment only. A chip
  that dies in the middle of a line is caught by rule B4: the kernel's
  waits are counted (phase 0), and the kernel show checks POKEY once a
  frame and drops to the plain show when it fails **(my call)**.
- **The full `P_POKEY` never runs inside the kernel (my call).** Its
  SKCTL reset would stop the keyboard scan and the serial output for a
  moment every frame. It runs once, where a line or phrase starts. Once a
  frame the kernel only checks that the line's own timer behaves: IRQST
  bit 2 must still be 1 before the count can be up, and must fall by the
  counted limit. A varying bus can fake that check for a while, but then
  the line's time is only wrong, never endless, because the limit is
  counted.
- **Every probe must fail on a varying bus (my call).** A dead chip's
  bus can read anything, and a varying one can meet a rule that one
  reading meets. So each probe has a pass rule that a varying bus can't
  meet, and each must give the right answer (fail) on the simulator's
  `--emptyread noise` and `--nopia` runs. `P_POKEY` is the pattern: a
  fixed value 8 times in a row, then a change. The builder writes the
  others the same way.

- **As built (the flow-first plan's Task 10, v0.16.2).** `P_FRAME`,
  `P_LINE`, `P_TIMER2` are in `probe.asm`; `docs/DEVELOPMENT.md`, "The
  ROM phase", has each one's rule.
  - `P_LINE` times WSYNC on POKEY's timers 1+2 at 15 kHz, not on VCOUNT
    (p1's call P3, the flow-first plan's C6): a stuck VCOUNT keeps its
    words.
  - The kernel show's once-a-frame look is a heartbeat (timer 4) read
    before the line's time (timers 1+2): `KBEAT`.
  - The plain show is in banks of its own (`romid/plain.asm`), not in
    each display bank: an XL/XE turn's display bank has no room for it.

### The clocks

| Clock | Comes from | Used for |
|---|---|---|
| POKEY's timers 3 and 4, polled | POKEY | how long a kernel screen stays (as built: `rid_sh`) |
| the line clock, WSYNC | ANTIC | the words' samples (15.7 kHz); a kernel's rows |
| the frame clock, VCOUNT | ANTIC | the chip checks' waits; the new kernels' frames |
| a counted loop | the CPU and the cartridge | every limit; a plain screen's time; the speaker's beeps; the tones' lengths in the no-words branch |

- A counted loop runs 1% slower on a PAL machine and a few per cent
  slower while ANTIC draws text. No time here needs to be closer.
- **VCOUNT cannot time today's kernel screens.** Counting frames needs a
  register, and the kernel has none free. That is why the second clock
  for a line is the counted loop with a plain screen, not VCOUNT.

### The two ways to show a line

| | The kernel show | The plain show |
|---|---|---|
| Screen | the RAM rows and the line in row 9, as built | the title row and the line, from a display list in ROM that ANTIC runs by itself |
| CPU | the frame kernel | free: a counted loop in A and X, Y the line |
| Time from | POKEY's timer | the counted loop |
| Needs | ANTIC's frame and line clocks, POKEY's timer, GTIA for colour | nothing. With no ANTIC nothing is drawn and the loop still ends |
| Keys | once a frame | once a turn of the outer loop |
| Sound meanwhile | none | the speaker or tones can beep: ANTIC keeps the picture |

- Each display bank gets a display list for the plain show of each of its
  lines (about 14 bytes a line) and one copy of the loop.
- **The RAM screen in the plain show** is one line: the first RAM fault,
  as the beep code tells it. `RAM PASS`, `NO RAM`, `ZERO PAGE BAD`,
  `STACK BAD`, or `BANK n BIT b BAD`: 28 ready-made lines, picked from the
  PIA and S **(my call)**. With the PIA bad as well, the line is `RAM:
  SEE THE PIA LINE`.

### The sound

| Step | Sound | Needs | What it carries |
|---|---|---|---|
| 1 | the words | POKEY voice 1, ANTIC's line clock, no input held | every line and the finding |
| 2 | POKEY's tones, lengths counted | POKEY | the RAM code as now, and the finding's beep code |
| 3 | the console speaker, CONSOL bit 3 toggled in a counted loop with bits 0-2 written 0 (AHRM p 436) | GTIA | the same two codes |
| 4 | none | | the picture alone |

- **Always both (D3's signals design,
  `2026-11-30-signals-and-mister-fixes-design.md`, "Both outputs at
  once", rule G7).** Steps 2 and 3 are no longer a chain, the speaker
  only when POKEY fails (gap T1-5): every tone plays on POKEY and the
  speaker at once, where the code can do it. In phase 1's plain show the
  counted tone loop sets POKEY's tone and flips the speaker at the same
  pitch. A step drops out only when its own chip is out: with POKEY out
  the speaker carries the codes alone, with GTIA out POKEY does. The
  words (step 1) go on both outputs too, in the speech experiment build.
- On a 400/800 the speaker is inside the machine, so step 3 needs no TV
  (SM 4-1). On an XL/XE it is mixed into the TV's sound (XLFSM 1-7;
  XESAMS 1731-1736).
- **The finding's beep code (my call).** Used only in steps 2 and 3, once
  a round, after the finding's page. Long beeps for the family, short
  beeps for the number, in the lower pair of tones so it is not taken for
  the RAM code:

  | Family | C | R or X | I | M | A | G | K | Z | W | V | S | H, P |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Long beeps | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | pews, no code |

  So K1 with POKEY dead is seven long clicks (four, a gap, three) and
  one short on the speaker. The guide has the table. `tree.txt` holds
  each finding's two counts; `mktree.py` makes them.
- **Counted in fours (the signals design's G5; Mike's answer 16: "same
  4 is consistent").** No run of beeps is longer than four: a bigger
  count plays in fours, with the 0.6 s gap between the fours and the
  0.2 s one inside them. So nine is four, four, one, twelve is three
  fours, and the families from 5 to 11 long play that way; a finding's
  short beeps the same.
- **The lines have no beep code.** In steps 2 and 3 a line is shown and
  not heard; the RAM code and the finding's code are heard.
- **The life sign (my call):** three soft ticks on the speaker at the
  start of every round, before the first WSYNC of the round. A machine
  that ticks and then does nothing more has stopped in a wait the CPU
  cannot leave.
- **Words on the speaker in one bit** are an experiment, in the last
  phase. See "The new checks", 25.

### The console: the fourth output channel

The picture, the words, the speaker and the console are the four output
channels. The console is every line again as text out of the SIO port,
for a PC (check 26). It has no second way: it needs POKEY, and with POKEY
bad it just stops and never waits uncounted. It never changes what the
other three do.

### The keys

The tree design's "Going on to the full diag" table stands. Four things
are added.

| Group | Inputs | Chip | Its short probe |
|---|---|---|---|
| keyboard | any key (SKSTAT bit 2) | POKEY | `P_POKEY` |
| console | START (CONSOL bit 0), fire (TRIG0) | GTIA | `P_GTIA` |
| restart | SELECT, stick down | GTIA, PIA | `P_GTIA`; the stick only with `P_PIA` |

1. **Each group is fresh by itself.** A group counts only after it was
   seen up in the same line or page. A group that is never up is held: it
   is ignored, and the other groups still work. Three bits carry "seen
   up": Y bit 7 and the overflow and decimal flags, inside one line or
   page only, as the tree design's one bit is. The static check proves
   the show loops have no `adc`, `sbc`, `bit`, `clv`, `sed` or `cld`
   between setting and reading them **(my call)**. If the proof fails,
   the fallback is the tree design's one shared rule: each group being
   fresh by itself then drops, and Mike is told **(my call)**.
2. **A press counts only if its chip passes its probe at that moment.** A
   dead POKEY's SKSTAT can read as a key going down and up. This is the
   tree design's rule for the PIA, made general.
3. **The last resort (my call; Mike accepted it, "1 thru 8 look
   good"):** when `P_POKEY` and `P_GTIA` both fail
   and `P_PIA` passes, stick left or right, fresh, goes on. With all
   three out nothing goes on; RESET and the power switch are left.
4. **OPTION or SELECT held from power-on (my call)** shows as a held
   input, friendly like any other (check 6). OPTION's screen-off and
   SELECT's restart act only on a fresh press, so a held one does
   nothing.

- A held group stops the words, as now: the word player ends on any of
  the three inputs, and its 609 page loops cannot each have a copy for
  every held set. The sound drops to step 2. The held-input line (N1)
  says why.
- With the RAM bad nothing goes on, as before (Mike). The keys are free
  then, and the keys page uses them.


**As built (the flow-first plan's Task 13, v0.16.21).** Each group is read
only after its chip's probe passed at that frame or look: the keyboard
after `P_POKEYQ` (with `P_TIMER2`, or a kernel show's heartbeat: call C5),
START and fire on either stick (TRIG0, TRIG1) and SELECT and OPTION after
`P_GTIA` (GTIA's console port: CONSOL 7 reads 0, CONSOL 0 comes up), the
sticks after `P_PIAF`; the last resort, a stick left or right, only where
the keyboard and the console both fail (the speaker's round: POKEY there,
its keyboard untrusted), never with POKEY out (F14). Point 1's three
fresh bits are not built: Y bit 7 is the go-on groups' one (as the tree
design's), Y bit 6 SELECT's and OPTION's (a fresh press only); in the
speaker's round with GTIA failing bit 7 goes out (the beeps' looks read
nothing) and bit 6 serves every input left. A group never seen up is held
by it, not ignored: that is the flow-first plan's Task 14 (a stuck input
dropped). The static proof is `deadtest.py --static`'s `static_inputs`.

**As built (the flow-first plan's Task 15, v0.16.23): going on by itself.**
Every way to the next round passes one door (the first dead bank's phase;
its answer in the speaker's second bank, `s2_dr`), and with the round's
bank 1 proved: no go-on group left (the keyboard held or untrusted, the
console held or GTIA's port not answering, no last resort), on after the
one play (Mike's F1); GTIA's port not answering with a key or the last
resort left, the code three times (the count in bank 1's page, `R_PLAYS`),
then on (ruling F6). Never with POKEY out (F14), never with bank 1 not
proved. Row 22 then: `NO KEYS: IT GOES ON BY ITSELF` (the show bank and
NOPIABK).
### What each check needs

"Line" is the screen line it reports on. A blank need means the CPU and
the cartridge only.

| Check | Needs to run | Also needs, for part of it | When the need is out |
|---|---|---|---|
| the RAM test | | | |
| the cartridge's own bank, twice | | | |
| the ROM lines | | | |
| the machine test | | | |
| PIA: registers, selects | | | |
| PIA: port A pins | PIA, no stick held | | `PORT A NOT TESTED: STICK HELD` |
| the RAM rows on the screen | PIA | | `RAM: SEE THE PIA LINE` |
| XL/XE: OS ROM off and on, the self-test ROM, the 1200XL's lights | PIA, XL/XE | | `NOT TESTED: PIA BAD` |
| ANTIC: VCOUNT, NMIST | | | |
| ANTIC: DMA cycles | ANTIC's frame clock | | folded into `ANTIC BAD` |
| the video standard | | GTIA for its half | `GTIA'S: NOT TESTED` |
| GTIA: console lines out and back, the PAL flag steady | | | |
| GTIA: player to player | ANTIC's frame clock | | `REST NOT TESTED: ANTIC BAD` |
| GTIA and ANTIC: player to playfield, the picture's address lines | ANTIC, GTIA | | `NOT TESTED: <chip> BAD` |
| POKEY: RANDOM, the timers | | ANTIC's line clock, for counting POKEY's clocks | `CLOCKS NOT TESTED: ANTIC BAD` |
| SIO: idle line, sender | POKEY | | `NOT TESTED: POKEY BAD` |
| SIO: drive 1 | POKEY, PIA | | `DRIVE NOT TESTED: PIA BAD` |
| paddle lines | POKEY | | `NOT TESTED: POKEY BAD` |
| inputs held | | each group's chip | that group is left out of the line |
| the four voices | POKEY | | the turn is left out |
| bars, the ROM by eye, the modes and player pages | ANTIC's frame clock | | the page is shown without its bands, or left out |
| the keys page | ANTIC's frame clock, bad RAM | each row's chip | that row says `NOT TESTED` |
| the CPU's name | | | |
| the 130XE's banks | PIA, XL/XE, bank 2 good | | no line |
| the cassette motor | PIA | | no line |
| the serial console | POKEY (`P_POKEY`) | | it just stops, and never waits uncounted |

### What still runs: the table

"Words", "tones", "speaker" are the sound steps above. "Kernel" and
"plain" are the two shows.

| Bad | Still runs | Says `NOT TESTED` | Shown and said | Goes on | Finding |
|---|---|---|---|---|---|
| nothing | everything | | kernel; words | any group | none, or W1 |
| **no RAM** | every check | | kernel; words | nothing (Mike) | M1 or M2. The keys page joins the round |
| **PIA** | ROM, ANTIC, GTIA, POKEY, SIO's line and sender, paddles, video, bars, voices | the RAM rows, XL/XE switching, the drive probe, port A, the motor, the sticks | kernel, the RAM rows marked; words | keyboard or console (the tree design: a dead PIA does not block) | I1 |
| **ANTIC** | RAM, ROM, PIA, POKEY's RANDOM and timers, GTIA's console lines and PAL flag, SIO, paddles, held inputs | GTIA's collisions, the picture path, POKEY's clock count, every by-eye page | plain show (nothing may be drawn); tones | any group | A1 |
| **GTIA** | RAM, ROM, PIA, ANTIC, POKEY, SIO, paddles | collisions, the picture path, START and fire, the speaker | kernel (the colours may be wrong); words | keyboard | G1 |
| **POKEY** | RAM, ROM, PIA, ANTIC, GTIA, XL/XE switching, bars, the ROM by eye | SIO, paddles, the keyboard, the four voices | plain show; speaker | console | K1 |
| **the cartridge reads unsteady** | everything, but no result is sure | | as it can | as the table says | C2 |
| **an input group held** | everything | | kernel; tones (the words stop on a held input) | the other groups | the first real fault; else H1 |
| ANTIC and GTIA | RAM, ROM, PIA, POKEY, SIO, paddles | all picture checks | plain; tones | keyboard | A1 |
| ANTIC and POKEY | RAM, ROM, PIA, GTIA's console lines | SIO, paddles, voices, collisions | plain; speaker | console | A1 |
| GTIA and POKEY | RAM, ROM, PIA, ANTIC | SIO, paddles, voices, collisions | plain; **no sound: the picture alone** | stick left or right | G1 |
| PIA and no RAM answers | as "PIA" | as "PIA" | as "PIA" | a fresh press hands over; the suite's RAM test is the judge (the tree design) | I1 |
| ANTIC, GTIA, POKEY and the PIA | RAM, ROM, the cartridge check | everything else | plain; the speaker is tried | nothing | Z1 |

- "One finding a round, for the first fault; the other faults still on
  their own lines" holds in every row. The finding's page uses the same
  show and sound as the lines of that round.
- Z1 stays the tree design's reading: one cause is more likely than four.
  Its section starts with the supply.
- The serial console runs in every row where POKEY is not bad, with no
  picture and no ANTIC or GTIA needed. In a row with POKEY bad it just
  stops.

### The ROM chips are branches too

Mike: the branching rule covers the ROM tests too. A failed, unstable or
missing ROM chip or region must not stop or spoil the judging of the
other chips.

| # | Rule |
|---|---|
| RB1 | A chip's line comes from its own chunks: where its data is read, steady or not, listed or not |
| RB2 | Another chip's reading is used for one thing only: the set. `WRONG SET` needs **both** chips HOME, in their own places, and from different sets. If the other chip is UNSTABLE, ODD, MOVED or not read at all, there is no set to be wrong: the chip that is HOME says `PASS` (or `NOT ATARI`) |
| RB3 | No chip's line is `UNKNOWN`, `UNSTABLE` or `BAD` because of a neighbour. The two inferred lines of the tree design (`LIKELY IN AN OS SOCKET`, `UPPER HALF DISTURBED`) stay: they are readings of that chip's own place, explained by a neighbour, and they say so |
| RB4 | The reading of one chip never stops the reading of the next. The tree design's "a miss ends the reading there" ends that asker's chain; the next line starts its own. The phase 3 model must show every line of the table below with each other chip HOME, UNSTABLE, ODD and MOVED |
| RB5 | The walk gives the finding for the first chip that is not right. W1 (`WRONG SET`) is reached only with both chips HOME |

**400/800,** each line with its neighbours gone:

| Line | Its own chunks | The other OS chip is | The line |
|---|---|---|---|
| `OS $D800` | $D800 HOME | anything | name + `PASS` |
| `OS $E000` | $E000, $E800 HOME | HOME (the cartridge started on it), same set | `PASS` |
| `OS $E000` | $E000, $E800 HOME | HOME, another set | `WRONG SET` |
| `OS $F000` | $F000, $F800 HOME | HOME, same set | `PASS` |
| `OS $F000` | $F000, $F800 HOME | HOME, another set | `WRONG SET` |
| `OS $F000` | $F000, $F800 HOME | UNSTABLE, ODD, MOVED, or in the math socket | **`PASS`** |

So Mike's 800 with the $E000 chip out reads `OS $D800 PASS`, `OS $E000
UNSTABLE`, `OS $F000 PASS`, finding R2: the tree design's arrangement 5.
The code before D3 gave `WRONG SET` there in the simulator and gave
`UNKNOWN` on his 800. The first was this rule not yet built: D3's FX11
(built, `2026-11-30-signals-and-mister-fixes-design.md`) says `WRONG
SET` only when the other socket reads as another Atari set's chip, so
the $F000 line now says `PASS` there (`rid8-nochip-f`, `-noise`; finding
R2 and rules RB1-RB5 stay phase 3's). The second is the open hardware
question below, recorded and not waited for. If his 800 really reads
the $F000 chip differently with the $E000 chip out, the `OS $F000` line
honestly says `UNKNOWN CHIP HERE`.

**XL/XE:** each row is judged on its own chunks. A row whose chunks are
the image's is never `BAD HERE`, `UNKNOWN` or `UNSTABLE` because another
row is. For a one-chip image it says `OK HERE`: the chip is not a pass,
and this row is not where the fault is. For an image listed as a
1200XL's, the `OS $C000` and `OS $D800` rows are U12 and the `OS $E000`
and `OS $F000` rows are U13, and each pair says `PASS` on its own **(my
call; it follows Mike's "... and rom tests too")**. The image is named from whichever chunks are steady and listed.
When $C000 names nothing, the name comes from the first chunk that does,
and the rows that match it are judged against it.
Each chunk's CRC-16 starts from a fixed start value (the chain restarts
at each chunk), with a table of listed values for each chunk, so each
region is judged on its own and a bad chunk cannot spoil the next one
**(my call)**. This is not the tree design's chain that reads on from
$C000. It costs tables: if the banks run short, see the cut order in
"The bank budget".

**The test for this rule** is in "The checks": every chip pulled,
unsteady and replaced by an unlisted one, in turn, and the other chips'
lines must not change by a letter.

### What a branch looks like in code

A chip line, with the rule built in (the shape, not the code):

```
POKEY's turn, entered with Y = 0
  the POKEY check                     registers only, every wait counted
    passes -> Y = line "POKEY PASS"
    fails  -> Y = line "POKEY BAD: <part>"
  the clock probe (P_FRAME, P_TIMER)
    both   -> the kernel show, Y the line
    else   -> the plain show,  Y the line
  the voice probe (P_LINE, P_POKEY, nothing held)
    all    -> the phrase, then the hold: the turn again, marked "hold" in Y
    else   -> no phrase; the hold
  the next turn
```

SIO's turn, which needs POKEY:

```
SIO's turn
  P_POKEY, P_TIMER
    fail -> Y = line "SIO  NOT TESTED: POKEY BAD"; show; next turn
  the idle line, the sender           every wait counted
  P_PIA
    fail -> Y = line "SIO  LINE OK. DRIVE NOT TESTED: PIA BAD"
    pass -> the drive probe; Y = its line
  show, speak, hold, next turn
```

The probes run again in the hold, because the hold works the line out
again (the tree design). A chip that changed its answer between the two
gives a different line in the hold; that is a true reading of a chip that
fails sometimes.

## The new checks

Ordered by use on a very sick machine. "Phase" is where it is built (see
"Implementation phases"). Short names for the sources:

| Name | Is |
|---|---|
| SM | `.superpowers/refs/400-800-service-manual/sm-text/sm.txt` |
| FSM83 | `.superpowers/refs/schematics/400800-fsm1983-txt/` |
| XLFSM | `.superpowers/refs/schematics/800xl-fsm-txt/` |
| 600FSM, 12FSM | the 600XL and 1200XL field service manuals' texts, same folder |
| 12TS | `.superpowers/refs/schematics/1200xl-testspec` |
| XESAMS | `.superpowers/refs/schematics/130xe-sams-*` (by line number) |
| XEFSM | `.superpowers/refs/schematics/xe-fsm/Atari_XE_Field_Service_Manual.pdf` |
| AHRM | https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf |

The board labels (digest, "Board labels"):

| Chip | 400 | 800 | 600XL | 800XL, 130XE | 1200XL |
|---|---|---|---|---|---|
| POKEY | A101 | A101 | U20 | U22 | U24 (inferred) |
| PIA | A102 | A102 | not found | U23 | U23 |
| GTIA | A301 | A301 | U17 | U17 | U19 (inferred) |
| ANTIC | A302 | A302 | not found | U7 | not found |
| CPU | A303 | A303 | not found | U8 | not found |
| MMU | | | not found | U3 | U14 |

The 600XL's and 1200XL's missing labels need their page images read
before the guide names them. Until then the guide's steps say "the PIA"
with no label for those machines.

### Summary

| # | Check | Kind | User | Line | Finding | Phase | Banks | Round time |
|---|---|---|---|---|---|---|---|---|
| 1 | every wait counted | fix | nothing | | | 0 | 0 | 0 |
| 2 | PIA register selects | fix | nothing | PIA's | I1 | 0 | 0 | 0 |
| 3 | the speaker when POKEY is bad | fix | listen | | | 0 | 0 | 0 |
| 4 | the life sign | sound | listen | | | 1 | 0 | 0.2 s |
| 5 | the cartridge's bank, twice | silent | nothing | only when bad | C1, C2 | 4 | 1 | 0.5 s |
| 6 | inputs held | line when held | look | `INPUT HELD` | H1 | N1 | 1 | 0; 5 s when held |
| 7 | the video standard | on two lines | look, listen | ANTIC's, GTIA's | V1 | N1 | 0 | 1 s |
| 8 | GTIA without ANTIC | silent | nothing | GTIA's | G1, A2 | N2 | 0 | 0.2 s |
| 9 | ANTIC deeper | silent | nothing | ANTIC's | A1, A2 | N2 | 1 | 0.5 s |
| 10 | POKEY deeper | silent | nothing | POKEY's | K1 | N2 | 0 | 0.5 s |
| 11 | PIA port A pins | silent | nothing | PIA's | I2 | N2 | 0 | 0 |
| 12 | SIO and drive 1 | spoken line | listen | `SIO` | S1 | N3 | 1 | 7 s |
| 13 | paddle lines | line when not open | look | `PADDLE LINE` | P1 | N3 | 0 | 0; 5 s when shown |
| 14 | XL/XE: OS ROM off and on, self-test ROM, lights | row and silent | look | the XL/XE screen | X7, X8 | N4 | 1 | 0.3 s |
| 15 | grey and colour bars | by eye | look | on the pages | B1 | N5 | 1-2 | 0 |
| 16 | the four voices | by ear | listen | `SOUND` | B2 | N5 | 0 | 3 s |
| 17 | the OS font and the ROM as a picture | by eye | look | a page | B3 | N5 | 1 | 4 s |
| 18 | the keys page (RAM bad) | live | press | a page | B4 | N6 | 1 | 10 s |
| 19 | the RESET key | guide text | | | N1 text | N1 | 0 | 0 |
| 20 | the CPU's name, DMA cycles | proving | look | the facts page | | P1 | 1 | 4 s |
| 21 | the 130XE's banks | proving | look | the facts page | M5 | P1 | 0 | 0.1 s |
| 22 | the light pen | proving | look | the facts page | | P1 | 0 | 0 |
| 23 | the cassette motor | proving | listen | `MOTOR` | | P1 | 0 | 1 s |
| 24 | modes, scrolling, artifacts; players by DMA | proving | look | two pages | B5, B6 | P2 | 2 | 10 s |
| 25 | words on the speaker, one bit | experiment | listen | | | P3 | about 5 | 0 |
| 26 | the serial console | output | nothing; a PC on an SIO2PC adapter, optional | every line, as text out of the SIO port (cartridge dead test only) | | 0 (last) | 0 | 0 |

Check 26 is numbered last because it came last. It is built in phase 0,
as that phase's last item.

### 1. Every wait counted (fix)

- **The fault:** `lda #n / cmp VCOUNT / bne *-3` in `frame.asm` (line
  46) and `framemac.asm`'s WAITROW never ends if VCOUNT never reads that
  value: an ANTIC that is partly dead, or an XL/XE's steady empty bus
  **(inferred)**. The round stops at the first screen. `chips.asm`'s
  WAITFR has the same loop.
- **The fix:** WAITROW counts its tries in X and falls through when they
  run out (256 tries, about 40 scan lines; a row is 8). The rows that
  carried a colour in X across the wait work it out after the wait
  instead; there are two scan lines of room. The wait for the frame's top
  counts two WSYNCs a try (512 lines; a PAL frame is 312). WAITFR counts
  in Y, which is free in the GTIA and POKEY checks at that point.
- A frame drawn after a wait ran out is wrong on the screen. ANTIC is the
  fault then, and its own line says so; the round goes on.
- No RAM, no stack: `ldx #`, `dex`, `bne`, `cmp`, `beq`.
- **As built (Phase 0, Task 1):** every counted VCOUNT wait paces its
  tries so one that runs out takes about the time it would have (the
  ledger's ruling R1). The frame's top (`WAITVC 124`) is followed by a
  second counted wait to VCOUNT 8 (line 16): WAITROW's 256 tries cover
  about 25 lines with the screen off, and from line 248 to row 0 is 44
  (NTSC) or 94 (PAL). The verdict's colour waits in the V flag (no
  register is free across row 20's wait). Stage A's `FRAMES` is counted
  as WAITFR is. The 8K standalone keeps its uncounted waits: it has 10
  bytes of room left and the count costs about 160; the 16K standalone
  gets them (phase 5).

### 2. PIA register selects (fix)

- **The fault:** `romid/chips.asm` lines 157-182 write the same value to
  DDRA and DDRB. With A0 not reaching the PIA (its RS1, pin 35, open or
  stuck) the two registers are one,
  the check still passes, and the RAM results in DDRA (bank 1) and DDRB
  (bank 2) write over each other.
- **The fix:** $55 in DDRA with $AA in DDRB, read both; then swapped.
  PACTL must still read $3C (with its bit 0 as it was) while DDRA is
  written: that is A1 (its RS0, pin 36).
- **Catches:** A0 or A1 not reaching A102 (400/800) or U23 (800XL, 130XE,
  1200XL): A0 goes to the PIA's RS1, pin 35, and A1 to its RS0, pin 36
  (ruling R15; first named here by RS pin, swapped).
- **Line:** `PIA  BAD: REGISTER SELECT`. **Finding:** I1, whose section
  gains the step "the address lines A0 and A1 at the PIA's pins" at the
  METER level.
- **As built (Phase 0, Task 2):** both checks (stage A's `chips.asm`, the
  ROM phase's `romid/chips.asm`) write DDRA $55, then PACTL AND #$2C must
  read $28 (bits 2, 3 and 5 as `SB_CTL` leaves them; nothing after stage
  B changes 3 or 5; bits 0, 1, 4, 6 and 7 are in use or IRQ flags), then
  DDRB $AA, both read back; then DDRB $55 (PBCTL the same), DDRA $AA, both
  read back. The ROM phase's line is `BAD: REGISTER SELECT` (`RT_PIA_RS`,
  spoken "pia bad") only for the two signatures: one direction register
  reading the other's value (A0), or a control register reading the
  $55 (A1, $04 under the mask); any other wrong read stays `BAD`, so no
  PIA at all (the bus's $D3) is `BAD`. Stage A's row 12 says `PIA BAD`.
  The PIA's turn speaks from node page 0 (`build.py`'s `RIDPG0_TURNS`):
  an A0 fault makes PACTL and PBCTL one register, so only pages 0 and 3
  read back, and no PIA reads as page 0. The pins are checked on the
  schematics (FSM83 Figure 2-2A: A102's RS1, pin 35, traced to A0, RS0,
  pin 36, to A1; the 800XL FSM's schematic, scan pages 35-36, and the XE
  FSM's Figure 2-1: U23's pin 35 drawn as A0, pin 36 as A1; the 800's
  motherboard schematic not on disk). The simulator's options go by
  address line: `--piaa0`, `--piaa1` (a level, 0 or 1, required),
  `--piaaat`.
- **The Phase 0 limit (ruling R17):** a contact that lets go after the
  start is caught (with no RAM the round checks the PIA again each time;
  `sim.py --piaaat` starts the fault after stage B, so the ROM phase's
  check is tested). An A0 fault from power-on is caught too. An A1 fault
  from power-on is not: it spoils stage B's results before any check
  runs, so with no RAM it shows as RAM faults (banks 1 and 2, or all
  three, look bad, never "no RAM"), and the PIA is named once at most:
  where missing RAM reads anything (random, or $FF) the round names it
  once and the next round stops; where it reads the last address byte
  the first round stops and the ROM phase never comes (D3's FX12,
  ruling R64, in `2026-11-30-signals-and-mister-fixes-design.md`). With
  RAM it shows as a dark screen with one note held (stage A finds it,
  but the sticks' read, port A through PACTL bit 2, gets a direction or
  control register: up and down held, so the screen is off and the code
  begins again every frame). The guide says so. Phase 1: a select-line
  check before stage B; stage B not storing its results in a PIA that
  fails it; no stick reads with the PIA bad (docs/ROADMAP.md).

### 3. The speaker when POKEY is bad (fix)

- **The fault:** beeps, tunes and words are all POKEY's. With POKEY dead
  there is no sound, and the RAM screen's tune is timed on POKEY, so the
  screen hangs or flashes by.
- **Phase 0's fix, kept small:** at the RAM screen's start, `P_POKEY`
  and `P_TIMER`. When either fails, the show bank runs a new loop in
  place of the tune: the title row and one ready-made line, `POKEY BAD:
  BEEPS ON THE SPEAKER`, drawn by ANTIC alone; the RAM code (or the
  charge, as four rising beeps) on the console speaker by counted loops;
  the keys looked at between beeps. With the RAM good a fresh press goes
  on. With no RAM it stays there, round after round: today's ROM lines
  are timed on POKEY and are not entered in this branch until phase 1
  gives them the plain show.
- **Parts:** GTIA pin 15 is the speaker line (XLFSM Fig 1-5). On a
  400/800 it drives the speaker inside the case (SM 4-1, lines
  1403-1405).
- **As built (Phase 0, Task 3):** `src/deadtest/probe.asm` holds
  `P_POKEY0` (`P_POKEY`'s first half: SKCTL 0, RANDOM $FF 8 reads
  running, SKCTL back to 3; the second half is check 10's) and
  `P_TIMER` (IRQEN 0, voices 3+4 joined at 64 kHz, 64 ticks, STIMER, then
  IRQEN bit 2: IRQST bit 2 reads 1 x 16, falls within 256 tries of 56
  cycles, 0 x 8, then 1 x 8 with IRQEN cleared; IRQEN and AUDCTL back to
  0). `show` runs both first. `P_POKEY0`'s first read waits 87 cycles: in
  init mode 1s fill RANDOM from the left a bit a cycle, $FF only from 9
  POKEY cycles after the write (AHRM p 112). The first build read it
  after 6: good POKEYs on Mike's real 800 and 800XL took the speaker
  (Altirra's 800 read $FC); the simulator now models the fill. Review
  round 1: `P_TIMER` set IRQEN bit 2 before STIMER, and from the dead
  test's start AUDF3/AUDF4 are 0, so timer 4 underflows every tick until
  STIMER loads the count: one that fell between the two writes latched
  bit 2 and failed step 1 (Altirra's 800, stage B straight to the show
  bank: IRQST $F3 on the first read). Now STIMER first (ruling R18; the
  simulator latches the worst case). The waits have room for the
  MiSTer's turbo (ruling R19): step 2's 256 tries are 56 cycles each, 8
  times the count at 1x, twice at 4x; `P_POKEY0`'s 87 cycles are 21.75
  POKEY cycles at 4x. A bus that reads steady $FF (an XL/XE's pull-ups) passes
  `P_POKEY0` and fails `P_TIMER`; one whose bit 2 varies at random passes
  `P_TIMER` about 1 time in 2^32 (the plan said 2^40: its 16 + 8 + 8
  reads are 32 bits), and a bus varying in every bit passes both about 1
  time in 2^96. The speaker loop (`spk_loop`) shows the title and
  `DT_SPK` from its own display list (`sp_dl`), and plays the tune's code
  by the tune's own position logic: `skind` with Y bit 6 clear, its three
  ways out (`skret`, the pauses, `sdone`) checking that bit, so there is
  one copy of which beep comes when. A pass's charge repeats with three
  pauses. Each AUDF value has its tone loop (`SPKTONE`: a half period 28 x
  (AUDF + 1) cycles; a long beep's 256 periods at most, 0.58 s), the
  quiet is quarter units (`spk_sil`), all in A and X and each in one page
  (a branch to another page costs a cycle). A fresh START or fire is
  looked at once a period and once a quarter unit; keys between beeps
  as the tune's (SELECT or down, OPTION or up). The keyboard isn't read
  (SKSTAT is POKEY's). Only the cartridge: the 8K standalone has no
  room. The line is in the show bank only (`build/dtextshow.asm`); the
  ROM phase's banks and the standalone are byte for byte as before.
  `sim.py --nopokey` reads the empty bus there and keeps nothing; R2's
  model (a good POKEY's RANDOM $FF with SKCTL 0, from 9 cycles after the
  write; its timers frozen meanwhile, p 103) and `--seed` are in;
  `--static` checks both, and `spk-goodpokey*` that a good POKEY never
  takes the speaker.
- **As built (the flow-first plan's Task 11, 2026-12-13):** with RAM that
  passed, the speaker's screen is a results page the console bank builds
  in that RAM (`conbank.asm`'s `PGB`: the title, the verdict, SPKLINE, the
  RAM's line, stage A's rows 9-15, the keys line; its display list and a
  marker at B+$380 and B+$3BF), so every result is on screen while the
  code plays. With POKEY there and its timer 4 dead, the keyboard is read
  where C5 trusts it (`P_POKEYQ`, `P_TIMER2`), the first pause speaks the
  fault (the show bank's `spkf`, entered with A `SPK_PICK`), and with no
  RAM the lines follow the words (`spdone`'s `P_TIMER`) or, with POKEY
  out, the code's second pause. The show bank's waits on POKEY carry a
  heartbeat (timer 2: `HBEAT`, `KBEAT`), so a POKEY lost mid-round starts
  the round again within a frame. `docs/DEVELOPMENT.md`, "The rest of
  Task 11".

### 4. The life sign

Three soft ticks on the speaker at each round's start. It needs GTIA
only. A 400/800 user hears "the machine runs" with nothing connected. On
an XL/XE, ticks heard and no words heard points at POKEY's audio pin 37
or the first audio stage (800XL U22 and U1, XLFSM 3-1; 130XE U22 pin 37
to U1 pin 1): the guide's K1 section says so.

### 5. The cartridge's own bank, twice

- **What:** the spine's check 0. A bank made for it reads its own code
  pages twice, a page at a time, with the stability check's CRC-8 loop.
  Each page's two CRCs are compared with each other and with the build's
  table.
- **Catches:** dirty or bent contacts at the cartridge port (the 800's
  J108 and J109, SM 4-13). Bank switching already proves the port's CCTL,
  R/W and clock lines.
- **Time:** about 0.5 s (8K, twice, 53 cycles a byte). This is the dead
  test's only cartridge read. It is never the 86-bank count.
- **Line:** none when it passes. `CARTRIDGE  NOT READ RIGHT` or
  `CARTRIDGE  UNSTABLE`. **Findings:** C1 (steady, wrong) and C2 (not
  steady). Both sections start: push the cartridge home; clean its
  contacts.
- With C2 every other line of the round is still shown. The finding's
  page adds `NO OTHER RESULT IS SURE`.

### 6. Inputs held

- **What:** a key, START, SELECT, OPTION, a stick direction or a fire
  button that is down the whole time the RAM screen shows. The show
  loops already watch each group's "seen up" bit; a group never seen up
  by the end of the RAM screen is held.
- **Reads:** SKSTAT bits 2 and 3, KBCODE, CONSOL bits 0-2, PORTA (and
  PORTB on a 400/800), TRIG0-TRIG3. TRIG3 is not judged on an XL/XE (it
  is the cartridge sense), nor TRIG2 on an XEGS (AHRM p 39, 158).
- **Today** a held input silences the round and nothing says why.
- **Line:** shown only when something is held: `INPUT HELD:` and under it
  the name, from ready-made rows (64 key names by KBCODE; `START`,
  `SELECT`, `OPTION`; `STICK 1 UP` and so on; `FIRE 1`). Orange, three
  pew beeps (on the speaker if POKEY is out). **No words (my call):** the
  word player stops on a held key, START or fire, so it cannot say so.
- **Finding:** H1, a friendly page (orange, pews), only when nothing else
  failed. Its section: unplug the sticks; look for a key stuck down; then
  the keyboard's 4051s and jack (400 Z101, Z102, J105; 800 Z103, Z104,
  J106; 800XL U24, U25; 130XE J8), the console keys at GTIA pins 12-14
  (R134-R136 on a 130XE, XESAMS 1797-1804), the sticks at the PIA's port
  A and the fire buttons at GTIA's triggers (FSM83 lines 1964-2004).
- **A group whose chip is out** is left off the line; that chip's own
  line reports it.
- **OPTION or SELECT held from power-on (my call)** shows as a held
  input, friendly like any other. OPTION's screen-off and SELECT's
  restart act only on a fresh press, so a held one does nothing.
- **As built** (the flow-first plan's Task 14, F4, C8, C18; v0.16.22):
  the groups the dead test reads, each sampled only where its chip
  answers (a key: P_POKEYQ and P_TIMER2; START and fire: P_GTIA; stick 1:
  P_PIAF; nothing with POKEY out, F14), at each round's start (`main.asm`'s
  `rd_in`: one held plays the orange and the three pews, on POKEY and the
  speaker, about 0.75 s) and again after stage A where bank 1 is proved
  (`spkbank2.asm`'s `s2_hd`: `R_STUCK`, and row 13, the live input row,
  `HELD: START FIRE KEY STICK`, those held, C18's wording: no key names,
  no `INPUT HELD:` line of its own, no finding page). The held groups are
  dropped for the round (any other input goes on; row 22 says which); a
  held SELECT or OPTION is no finding (a fresh press only, the turns too).
  No words, as designed: a held key stops every word (C7).

### 7. The video standard

- **What:** ANTIC's line carries the frame it makes; GTIA's carries its
  flag. `ANTIC  PASS  NTSC` (VCOUNT's top 130) or `PAL` (155). `GTIA
  PASS  NTSC CHIP` or `PAL CHIP` (the PAL register).
- **Spoken** on ANTIC's line only: "antic, N T S C, pass".
- **Why:** it is the first thing to check for a rolling or
  black-and-white picture, and such a user cannot read the screen.
- **Finding V1:** `ANTIC AND GTIA ARE NOT THE SAME STANDARD`, where
  today's check says `GTIA BAD`. Spoken with words that are there:
  "antic, G T I A, wrong set". Its section: read the two part numbers.
  No chip is called bad.

### 8. GTIA without ANTIC

| Part | Needs | Catches |
|---|---|---|
| console lines out and back: write 7, bits 0-2 read 0; write 0, they read 7 with no key down, after a frame or a counted 20 ms (AHRM p 158, 436). Left out when a console key is held | GTIA | GTIA's port; pins 12-14 |
| the PAL flag reads the same 16 times | GTIA | a floating register |
| player 0 over player 1 sets P0PL; HITCLR clears it. No playfield DMA | GTIA, ANTIC's sync | GTIA's own collision logic |
| player 0 over a lit title row sets P0PF (today's check) | GTIA, ANTIC's DMA | the picture data from ANTIC to GTIA |

- With ANTIC bad: `GTIA  CONSOLE OK. REST NOT TESTED: ANTIC BAD`.
- Players collide and the playfield does not: neither chip alone is
  shown bad. Finding A2, `NO PICTURE DATA FROM ANTIC TO GTIA`: its
  section looks at both chips and the three lines between them.

### 9. ANTIC deeper

| Part | How | Catches |
|---|---|---|
| NMIST | from a display list in ROM with a DLI bit: bits 7 and 6 set with NMIEN 0, cleared by NMIRES (AHRM p 75, 468). Polled | the interrupt side of ANTIC, which the OS needs to start |
| DMA cycles | a counted loop between two VCOUNT wraps, screen off, then on with a known display list. Each count is compared with ranges in ROM (an NTSC and a PAL range) | the HALT line: a CPU that is not stopped for DMA counts the same both times. A count far above both ranges is a fast CPU, shown on the facts page |
| the picture's address lines **(inferred design)** | a one-clock player over a mode D row; LMS addresses one bit apart; the collision says which byte ANTIC fetched | ANTIC's address drivers A0-A12, inside the cartridge's 8K |

Lines: `ANTIC  BAD: VCOUNT`, `BAD: NMI STATUS`, `BAD: DMA`. One finding,
A1: the user's steps are the same. The address-line part needs GTIA, so
it sits below GTIA in the spine and reports as A2.

### 10. POKEY deeper

| Part | How | Catches |
|---|---|---|
| timers 2 and 4 | IRQST bits 1 and 2, polled, counted | a dead divider |
| the joined timers and the 1.79 MHz and 15 kHz clocks | counted against WSYNC lines. Needs ANTIC's line clock | a wrong clock select; also the timer the lines are timed on |
| RANDOM's bits | the OR, then the AND, of 256 reads (two passes: X the result, Y the count) | a stuck bit |
| SKCTL 0 | RANDOM then reads $FF (AHRM p 103); SKCTL back to 3 | the reset of the serial and keyboard side |

Lines: `POKEY  BAD: TIMER 4`, `BAD: RANDOM BIT 3`, `BAD: CLOCKS`. One
finding, K1.

### 11. PIA port A pins

- **What:** with DDRA parked in X: DDRA $FF, port A written $55 then $AA
  and read back. Port A reads its pins (AHRM p 34), so a pin that does
  not follow is shorted or loaded.
- **Only when** port A read $FF as an input just before (nothing held).
  **Never on port B of an XL/XE:** it is the memory switch.
- **Control bits:** PACTL and PBCTL bit 1 written and read back. Bits 3,
  4 and 5 are left set.
- **Catches:** a stick-port pin shorted (jacks J101-J104, SM 4-7).
- **Line:** `PIA  BAD: PORT A PIN n`. **Finding I2:** unplug everything
  from the stick ports first; then the jacks; then the PIA.

### 12. SIO and drive 1

| Part | How | Result |
|---|---|---|
| the idle line | SKSTAT bit 4 must read 1 (AHRM p 115; jack J1 pin 3, XLFSM Fig 1-9) | `SIO  DATA IN LINE HELD LOW`, finding S1 |
| POKEY's sender | 19200 baud; a byte to SEROUT; IRQST bits 4 and 3 polled, counted (AHRM p 113) | `POKEY  BAD: SERIAL OUT`, finding K1 |
| drive 1's status **(inferred design)** | COMMAND low (PBCTL $34, its bit 0 kept); the frame $31 $53 $00 $00 $84; COMMAND high; then ACK $41, COMPLETE $43, four bytes and a checksum. The sum in X, the time-out in Y, both counted loops | `SIO  DRIVE 1 ANSWERS` or `SIO  NO DRIVE ANSWERS` |

- **No drive is never a fault.** Its words: "S I O, drive, okay" or "S I
  O, drive, not there".
- SKCTL goes back to 3, AUDCTL and PBCTL to what they were.
- No drive costs one 50 ms time-out. The walk runs the first two parts
  only.
- **Finding S1's section:** unplug every SIO device; run again. Then the
  jack's pin 3 and POKEY's serial-in pin with a meter.
- One command frame goes out on the SIO bus each round. A drive answers
  a status command without moving its head **(inferred)**.
- **How it is verified (Mike):** "I can only verify a drive with an sio2pc
  adapter, I can also connect it here. That could potentially enable
  serial console out too." So the drive-1 probe is verified on his
  hardware with an SIO2PC adapter that emulates drive 1: his PC
  software, or `tools/siocon.py --drive1` (check 26). The serial console
  is a new check, 26.

### 13. Paddle lines

- **What:** POTGO, a counted 20 ms, then POT0-POT7 must read 228
  (`t_pad.asm`'s rule). An XL/XE is judged on POT0-POT3 only: the
  1200XL's jumpers sit on POT4-POT7 (AHRM p 39). The fast scan stays off.
- **A plugged-in paddle reads the same as a fault.** So the signal is
  friendly: a line only when a pot is not open, orange, pews:
  `PADDLE LINE n NOT OPEN` / `A PADDLE PLUGGED IN?`.
- **Finding P1,** friendly, only when nothing else failed. Its section:
  unplug the paddles; run again; then the stick jack and POKEY's pot pin.

### 14. XL/XE: the memory switching

Run only when the machine test says XL/XE and `P_PIA` passes. DDRB waits
in Y; PORTB's other bits stay high.

| Part | How | Result |
|---|---|---|
| the OS ROM off (PORTB bit 0 low) | two pairs of ROM bytes, the reset vector one of them, are held in A and X with the ROM on and compared with the ROM off. They must differ | `OS ROM DOES NOT SWITCH OFF`, finding X7 |
| the OS ROM on again | the same bytes must be back | `OS ROM DID NOT COME BACK`, finding X7 |
| the self-test ROM (bit 7 low, read at $5000) | the tree design's fifth row, built here | `OS SELF TEST` row; finding X8 when it does not come in |
| the 1200XL's two lights (bits 2 and 3; 12FSM Fig 1-8 p 1-10) | blinked once while DDRB is parked | by eye; on other XL/XEs nothing shows |

- **Catches:** the PIA's PB0 or PB7, or the MMU's ROM-enable input, stuck
  (1200XL REN U14 pin 9, 12TS sheet 19; 800XL and 130XE U3).
- Interrupts are off, so the missing vectors do no harm for the 0.1 s
  the ROM is out. RESET pressed in that window restarts the machine as
  any RESET does.
- **BASIC's switch (bit 1) cannot be seen:** the cartridge covers BASIC.
  Test 1 checks it.

### 15. Grey and colour bars (by eye)

- **Where:** the lower half of the pass page and of every finding's
  page. No round time.
- **Bands:** eight grey bars; a 16-shade band (mode F with PRIOR $40,
  labelled `GTIA ONLY`: an early CTIA shows stripes there); 16 colours
  (PRIOR $C0), with colours 1 and 15 side by side.
- **These are SALT's Gray Bar and Color Bar tests** (FSM83 p 3-8; SM
  5-10, 5-11).
- **What to look for (section B1):** a missing shade is a dead LUM line
  (800 A301 with A103, A104; 400 A111; 800XL U17 with U20; 600XL U17 with
  U19; FSM83 6-1, XLFSM 3-1). No colour or wrong colour: the 800's R309
  and its colour delay circuit (FSM83 7-14); the 800XL's R38, U17, U20,
  Q1, Q3, CR2, CR3, Y1 (XLFSM 3-1). Colour 15 is the one most moved by
  the colour pot (AHRM p 143-144).
- **How:** the page is ANTIC's own. A small kernel of counted WSYNCs,
  with its frames in X, writes PRIOR at each band. It needs ANTIC's frame
  clock; without it the page is shown plain, no bands.
- Never a finding. The page's last line gains `BARS: RTFM B1`.

### 16. The four voices (by ear)

- **What:** four rising beeps, one on each voice, then a hiss, about 3 s.
  The words use voice 1 only, so voices 2-4 are never heard today.
- **Line:** `SOUND: 4 BEEPS, THEN A HISS`, in the plain show, timed by
  counted loops. With POKEY out the turn is left out.
- **Parts (section B2):** 400/800 A101, R160, R161, R166, R170, C164,
  C179, C184, Q105 (FSM83 6-1); 800XL U22, U1.

### 17. The OS font and the ROM as a picture (by eye)

- **What:** one page, about 4 s. Two rows of text in the cartridge's
  font, the same two through CHBASE = $E0. Under them three bands in mode
  F, each a window on the ROM itself: $D800 (an XL/XE: $C000), $E000,
  $F000; and one on RAM at $0000.
- **What to look for (section B3):** a data bit stuck in $E000-$E3FF is
  one pixel column in every letter of the OS rows. An unstable chunk
  shimmers. An empty one is blank or striped.
- The windows never cross $D000-$D7FF: ANTIC would read the chips'
  registers.
- Needs ANTIC's frame clock for the CHBASE change.

### 18. The keys page (when the RAM is bad)

- **Why only then:** with the RAM bad nothing goes on (Mike), so the keys
  have no job and can be shown.
- **What:** about 10 s after the finding. Rows picked every frame
  straight from the registers, as the kernel picks the RAM rows: the key
  held, by name; SHIFT; CONTROL; BREAK (IRQST bit 7); START, SELECT,
  OPTION; stick 1 and 2; the fire buttons.
- **It remembers nothing.** A map of keys already pressed needs 64 bits.
  A key shows while it is down.
- Its kernel is new, so it counts its own frames (see "Approaches", b)
  and needs ANTIC only. A row whose chip is out says `NOT TESTED`.
- SELECT and OPTION are shown here and do nothing else. The page ends by
  time.

### 19. The RESET key

Guide text only, in a new paragraph of N0 and in the keys page's section:
on a 400/800 RESET is an NMI through ANTIC's RNMI pin; on an XL/XE it is
a true reset. The dead test starts again on both, so "RESET does nothing"
on a 400/800 points at ANTIC or the key's line.

### 20-23. The facts page (proving)

One page, about 4 s, only in a round that passed. Its rows are ready-made
and picked once, by probes that add up an index in X.

| Row | From | Says |
|---|---|---|
| the CPU | the decimal-mode flags only: after `sed`, `clc`, `lda #$99`, `adc #1` a 6502 leaves Z clear and a 65C02 sets it (AHRM p 43). No undocumented opcodes, so nothing else is tried **(my call)** | `CPU 6502` or `CPU 65C02 OR LATER` (a 65C816 in its start-up mode acts as a 65C02 here, **inferred**); with `FAST` when the DMA count says so. A CMOS CPU points at an accelerator. Never a fault |
| the 130XE's banks | with bank 2 good and DDRB parked: one cell at $4000 written with a different value in each of the four banks and in the main one, read back, put back | `130XE: 4 BANKS ANSWER`; no row on other machines. Two banks that are one: finding M5 |
| the light pen | PENH and PENV read in two frames | `LIGHT PEN SEEN` when they move. Where it points cannot be shown: a number on the screen needs RAM |

**The 130XE's banks cannot be tested well with no RAM:** the bank test
needs every register, and its result has nowhere to wait. What is done
instead is the cell probe above: the banks are there and are five
different places. Test 2 of the full diag proves them.

**The cassette motor:** PACTL bit 3 low for one second under the line
`CASSETTE MOTOR ON NOW`. By ear, with a recorder plugged in and PLAY
down. There is no relay: CA2 drives a transistor (Q7 on a 130XE, PIA pin
39, jack J1 pin 8; XESAMS).

### 24. Modes and players (proving)

Two pages, about 5 s each, only in a round that passed. Both are by eye,
and test 7 of the full diag is the fuller version.

- **Modes (section B5):** one row of each ANTIC mode 2 to F from a
  display list and data in ROM; the three GTIA modes; a band that scrolls
  (HSCROL and VSCROL from the frame count in X); a band of alternating
  pixels for the artifact colours.
- **Players (section B6):** PMBASE points at a page of shapes in the
  cartridge's ROM, so ANTIC fetches the players by DMA with no RAM. Four
  players and four missiles.

### 25. Words on the speaker, in one bit (experiment)

Each sample's top bit to CONSOL bit 3. It needs ANTIC's line clock, as
the words do, and a second player in every word bank: about 60 bytes a
page, 609 pages, about 5 banks **(inferred)**. Whether clipped speech
through the speaker can be understood is for Mike's ears. It is built
last, on its own, and dropped if he says no. Until then a dead POKEY
gets beep codes.

### 26. The serial console (Mike's idea)

Mike: "I can only verify a drive with an sio2pc adapter, I can also
connect it here. That could potentially enable serial console out too."

- **What:** every line the dead test shows is also sent as text out of
  the SIO port's DATA OUT: the ROM lines, the chip lines, the finding,
  and the RAM results as ready-made text lines. 9600 baud (Mike: "I was
  already thinking 9600 is the next standard and plenty fast. 1200 or
  2400 would be fine if they match closer"), 8N1, COMMAND left high (not
  asserted).
  - SIO devices act only on a command frame sent with COMMAND low, so a
    drive ignores the text **(inferred; the builder confirms it with an
    SIO2PC and a real drive if Mike has one)**.
  - Plain ASCII, each line ended with CR LF ($0D $0A), so Mike can read
    it in PuTTY directly: "so I can just putty to it?" A PC on an SIO2PC
    adapter logs it with any serial terminal. The new `tools/siocon.py`
    is optional.
- **Where (Mike):** "serial output would be limited to the cart dead
  test which does not use the disk drive." So the console is the
  cartridge dead test's only: the 8 Mbit, and the 16K standalone only as
  it fits, under the 16K rule. The full diag, the boot disk, the disk set
  and the tapes never send it.
- **Why:**
  - The cartridge dead test doesn't use the disk drive, so the SIO port
    is free while it runs, and a PC logger can hold the COM port with no
    disk emulation running. `--drive1` is only for checking the drive-1
    status probe.
  - On a very sick machine with no picture (a dead GTIA, ANTIC or video
    circuit, or no TV), the PC still gets every result.
  - Every hardware test of the later phases leaves a text log that can
    be read directly instead of described by hand. Mike's rule: read
    text, not screenshots.
- **How, with no RAM:**
  - `tools/build.py` stores an ASCII copy of every line next to its
    screen line in the display bank, with inverse video dropped (bit 7
    cleared). The sender sends that copy, so there is no conversion code
    on the Atari. Cartridge banks are free for the copies; the builder
    prints their size. X indexes, A carries.
  - Write SEROUT, then a delay counted in A (no IRQST poll), so nothing
    can hang. End each line with CR LF ($0D $0A).
  - POKEY setup: AUDCTL $28 (3+4 joined, channel 3 at 1.79 MHz), AUDF3
    86 ($56), AUDF4 $00, SKCTL for async output with key scanning kept.
    The builder checks the constants against the Altirra Hardware
    Reference Manual (AHRM).
  - The rate is the clock / (2 x (AUDF + 7)): 1789790 / 186 = 9,623 baud
    on an NTSC machine (+0.2%), 1773447 / 186 = 9,535 on a PAL one
    (-0.7%). One value serves both, well inside a UART's tolerance.
    19200 would have been 19,040 (-0.8%) and 18,866 (-1.7%). 2400 (AUDF
    366) matches NTSC better (-0.03%), but PAL no better (-1.0%), at
    175 ms a line.
  - About 44 ms a line (42 bytes of 10 bits). A byte is 1,860 CPU
    cycles. The sender's counted delay in A needs a padded turn (7
    cycles x 256 = 1,792 is short), so that one byte takes at least
    2,000 cycles.
  - AUDCTL and SKCTL are put back (rule B8).
- **Its conflict, and when it sends (my call):** today's lines are timed
  on POKEY's timers 3+4 (`romid/turn.asm`, `rid_sh`), and the baud rate
  uses channels 3+4 too. A line (44 ms) is longer than a frame (16.7
  ms), so it is never sent while the kernel show runs. It is sent in the
  dark moment before its line is shown: between turns, where the screen
  is already black for 0.1-0.2 s (ruling R19). Then the timers are set
  for the line. The finding and the RAM lines go the same way, before
  their page.
- **Needs:** POKEY (`P_POKEY`). With POKEY bad there is no console: it
  just stops, and never waits uncounted.
- **The branching model:** the console is the fourth output channel,
  beside the picture, the words and the speaker.
- **The user's part:** nothing on the Atari; a PC with an SIO2PC
  adapter, optional. PuTTY settings: Connection type Serial; the
  adapter's COM port; speed 9600; 8 data bits, no parity, 1 stop bit;
  flow control None. Close the disk-emulation program first, since it
  holds the port. Session > Logging > "All session output" saves a log
  file.
- **Words, finding:** none. **Cost:** a short macro (about 60 bytes) in
  each display bank, or one shared routine, and 40 bytes of ASCII a
  line in the banks; 0 s visible.
- **The PC tool `tools/siocon.py` (optional; my call):** PuTTY is
  enough to read the console. The tool adds timestamps, and `--drive1`
  answers drive 1's status request, so the SIO probe can be tested
  without other software. pyserial; `--port COMn`, `--log FILE`. It tells a command frame from text by the adapter's COMMAND
  pin (which pin depends on the adapter; the builder checks). pyserial
  is a developer dependency and goes in `docs/DEVELOPMENT.md` at build
  time (not now).
- **Simulator:** `sim.py` writes each SEROUT byte to a serial output
  stream. The checks compare the stream's ASCII with the screen lines, and
  a model of drive 1 answers the status command (merged with the SIO
  models already listed).
- **Guide:** a new section, "Logging the dead test on a PC (SIO2PC)".
- **Phase:** Phase 0, as its last item (0f). Then every later phase's
  hardware test leaves a log. On today's code it covers the ROM lines
  and chip lines, with the RAM screen as one ready-made line.

**As built (Phase 0, Task 6).**

- **The code:** `src/deadtest/console.asm` (macros), `conbank.asm` (the
  console bank, bank 88, the ROM phase's last) and `conram.asm` (its
  text). The sender is inline in each bank that sends: the console bank
  (a round's lines) and the 11 display banks of the ROM phase (each its
  own line).
- **The port,** each value checked against the AHRM's section 5.6 and
  Altirra 4.40's `pokey.cpp`: SKCTL `$23` (the send clock is timer 4, the
  mode SIO sends in: p 115), AUDCTL `$28`, AUDF3 86, AUDF4 0 (93 cycles
  a run-out, p 105; a bit is two, p 115: 9,623 baud NTSC, 9,535 PAL),
  AUDC3/AUDC4 `$A0`, then STIMER. The PIA isn't written: COMMAND stays
  high.
- **A byte:** SEROUT, then 240 turns of 9 cycles counted in A: 2,178 CPU
  cycles a byte at least, against 1,860 on the wire and 2,046 at the
  latest from the write to the stop bit's end (POKEY loads at its next
  bit clock, up to 186 cycles on: p 119). IRQST is never read.
- **After a line:** SKCTL back to 3, and timers 3 and 4 loaded with
  their longest count, so the next IRQEN-before-STIMER set-up can't meet
  the baud count running out (the deferred minor from Task 3's review,
  not made worse). AUDCTL is the next set-up's own.
- **The text:** ASCII copies without trailing blanks, each ended CR, LF
  and a 0 (the loop's end, not sent). The display banks' copies are made
  by `build.py`'s `rid_ascii`, in pages of 256 bytes at most, a compare
  chain picking the page's loop: 7,290 bytes in all. The 8 Mbit only:
  the standalone has no room.
- **What is sent** (two changes from the table above: the verdict,
  ruling R33, and stage A's rows, ruling R32):
  - a round's lines, by the console bank: `DEAD TEST V0.16`; the RAM
    line (`RAM PASS`, `NO RAM`, `RAM: ZERO PAGE BAD`, `RAM: STACK BAD`
    or `RAM: BANK n BAD, BIT b`, picked as the beep code picks); where a
    bank passed, rows 9-14 of the screen (stage A's lines: the OS chips
    with their CRC32s, the chips' row, the live input row, what ANTIC
    and GTIA measured), read from the good page stage A ran in, screen
    codes to ASCII, trailing blanks and blank rows left out; and the
    verdict, row 20's text, `DEAD TEST -- PASS` or `DEAD TEST -- FAULT`.
    - Why the verdict: on a machine with no picture, `RAM PASS` alone
      would read as a pass when a chip is at fault.
    - The rows need RAM, which ruling R31 allows there: the page passed
      the RAM test and stage A ran in it. One byte of it is written (a
      row's length). With no good page nothing in RAM is touched.
  - each ROM line and chip line of the ROM phase, when `rid_sh` first
    shows it (not for its hold).
- **When** (ruling R35: lines go out in a dark gap that is there
  anyway):
  - a pass: once, before the results' first frame (0.35 s);
  - no RAM: the title, the RAM line and the verdict at each round's
    start (0.05 s), then each line in the dark gap before it shows;
  - a fault with RAM: every round, at the start of the dark spell its
    words make (the show bank's `spk_c`, before the phrase's first
    word), which grows by 0.36 s (2.74 s with bank 3's D4 stuck). No
    send at the round's start and no dark gap of the console's own; the
    first lines come with the first words, about 6.5 to 11 s after
    power-on.
- **How the console bank is reached with no return address:** every jump
  to the show bank's phase 0 goes through it with Y = 0 (`SHOW0`,
  `RIDEND`) and it goes on to the show bank's phase 0; `spk_c` goes
  through it with Y the phrase's first node and it goes on to the show
  bank's `spk_n`. It makes the POKEY probes itself on the Y = 0 way.
- **Time:** 2,178 cycles a byte; a ROM line or chip line 0.02 to 0.05 s.
  A 400/800's no-RAM round is 0.3 s longer (45.7 s). The pass's hold is
  14.98 s from the results' first frame (15.00 before: its parts end on
  frames).
- **The simulator:** `serial port:`, `serial: <text>` per line, and the
  flags `serial: OVERRUN`, `serial: BADCLOCK`, `serial: COMMAND LOW`
  (`sim.py`'s docstring). Checks: `con-*` (23; `con-len-bound`: a row's send ends at
  column 40 whatever its length byte reads, `cpx #40`), `deadtest.py --static`'s
  `static_serial` and `static_conbank`.
- **`tools/siocon.py`** is not built: PuTTY reads the console (the
  plan's call; `--drive1` waits for phase N3).
- **Not yet on hardware:** only Mike's real 800 or 800XL through the
  SIO2PC into PuTTY can show it (not the MiSTer).

## Test 1: every ROM read twice

Test 1 is the full diag's ROM test (`src/system/t_rom.asm`), with RAM.

### CRC32 only with stable RAM (Mike)

"rom should be tested for pass/unknown/unstable all without ram, crc32
only if ram is stable."

- **In the dead test** every ROM verdict (`PASS`, `NOT ATARI`, `WRONG
  SET`, `UNKNOWN CHIP HERE`, `UNSTABLE` and the rest) comes from the
  no-RAM reader only: the CRC-8 double read and the CRC-16 chains, in
  registers. That holds on every machine, whether the RAM passed or not.
  The tree design already takes the CRC32 lines off the dead test's
  screen; this is the rule behind it.
- **In test 1** the CRC32 needs RAM: its sum, its pointers, the stack,
  and on the cartridge its 1K table at $0400. A verdict worked out in
  RAM that failed its test is not a verdict.

**"Stable" (my call):** the full diag's own RAM test ran in this run and
found no fault in any RAM it tested, the start's low-RAM check included.
The dead test's result is not carried over: the hand-over is a cold
start, and the suite's RAM test is the judge (the tree design). Test 1
reads the suite's own record: `BADMASK`'s RAM items and `SKIPRAM`.

**On the separate-load formats (Mike, 2026-11-28).** The 8K and 16K tape
sets and the disk set run the RAM test on one load and test 1 on another,
so test 1 could never see a pass, and a good machine would never go green.
- Mike first chose to carry the RAM pass forward in memory ("b"). Then:
  "Power cycle is likely so ram pass state in ram won't work, just
  ignore".
- So these formats ignore the rule (ruling R23). Test 1 there runs as
  before Task 4: CRC32 always, no `RAM NOT TESTED` note, and a good
  machine can go green.
- The rule holds wherever the RAM test runs in the same load as test 1:
  the cartridge, the 32k+ tape, and the boot disk (Task 4b).

| The RAM test | Test 1 |
|---|---|
| ran, no fault | CRC32, read twice, every line as designed below |
| ran, found a fault, and the user went on | **no CRC32 verdict.** Each ROM line says `NOT JUDGED: RAM FAULT`. No ROM item is set. The result is "not every test ran" (yellow). The page's last row says `THE DEAD TEST JUDGES THE ROM WITH NO RAM` |
| skipped with S | **(my call, the coordinator's suggestion, Mike to confirm)** CRC32 runs and judges; the page carries `RAM NOT TESTED`, and the result cannot be better than "not every test ran" |

- The cartridge's self-check of its own banks follows the same row: it
  uses the same table and readers.
- The double read below sits inside this rule: it runs only where the
  CRC32 runs.
- On a tape or a disk the program itself is in the RAM that failed. The
  rule is the same; the RAM fault's own screen has already said so.
- The 8K and 16K RAM tapes have no test 1 and are not touched.

**As built (Phase 0, Task 4).** `t_rom.asm`'s `ramstate` (0 stable, 1 a
fault, 2 not tested) reads `BADMASK+8` (BSS+$48, the RAM's items as
`tomenu` and the 32k+ image's start make them; any bit is a fault, one
found before S too) and then `SKIPRAM` (BSS+$FE). The state goes into
`ROMHAVE` bits 7 (not judged) and 6 (not tested), so the results page
shows it too.

- **A fault:** no ROM read, no bank count; each ROM line (the OS chips or
  the XL/XE image, the self-check, BASIC) `NOT JUDGED: RAM FAULT`; row 20
  `THE DEAD TEST JUDGES THE ROM WITH NO RAM`; no item. The test ends at
  `tendnr`, not counted as run, and its `MRUN` bit cleared first (an
  earlier run's PASS or FAIL goes too: the RAM test run again from the
  menu can find a fault after test 1 passed). So its line is `TEST 1 NOT
  JUDGED: RAM FAULT` (never PASS), the menu's and the results' `-`, its
  result `partial` (yellow, the start-up chirp), and the final red for
  the RAM.
- **Not tested:** the CRC32 runs, row 20 `RAM NOT TESTED`, and a pass is
  `partial` at test 1's result and at the final (`SKIPRAM`).
- **Where (`RAMRULE`):** the cartridge, the 32k+ tape and the boot disk,
  where the RAM test runs in the same load. The separate-load builds
  (`diag-8k-02-rom`, its disk in the disk set, `diag-16k-02-system`)
  ignore the rule (ruling R23, above): their test 1 is as before Task 4,
  byte for byte.
- **The boot disk (Task 4b, ruling R22).** Its ROM piece ($0900-$1BFF,
  for an 8K machine) had 47 bytes free, and the rule takes 199 (the
  cartridge's bank 1: 348 free before, 149 after). So the results page
  and `final` moved to a piece of their own, `RESULTS` (`RESPC`: the
  results page, `final`, and `t_rom.asm`'s ROM lines without its
  readers); XREQ 9 loads it, and the other pieces' `final` is a thunk.
  The move left the ROM piece 495 bytes free; the rule took 261 there
  (the 199, and `partial` for test 1's own yellow, which went with
  `final`): 234 free. `RESULTS`: 827 free, 681 with the rule. The disk
  set and the separate-load tapes are unchanged, byte for byte.
- **The checks** (`carttest.py`): `t1-ramfault`, a fault the dead test
  passes and the suite's RAM test finds (bank 4, the RAM under an XL/XE's
  OS: ruling R3); `t1-ramfault-dt`, bank 3 through the dead test's fault,
  which a fresh START goes on from (R3's premise, that it halts, did not
  hold); `t1-skipram`; on the 32k+ tape, whose RAM record its own start
  makes, `t1-32k-ramfault` and `t1-32k-skipram`; test 1 run again after
  the RAM test run again found a fault, `t1-32k-rerun` and `t1-rerun`
  (the cartridge's path); and, for R23, `rom-8k-norule` and
  `rom-16k-norule` (no note, a good machine green with the charge). The
  boot disk's (`disktest.py`, an XL with OS rev 2): `t1-ramfault` (bank
  2 D4 straight away: the disk has no dead test; test 1's page, the
  menu's `-`, the results page from the new piece, red), `t1-skipram`,
  `t1-rerun` (the RAM test run again from the menu through the RAM
  piece, `xram`) and `results8k` (the results piece on an 8K 400/800).

### The rule (Mike)

- Every ROM test 1 names is read twice: the OS chips, BASIC, the XEGS
  game.
- A chip whose two reads differ says `UNSTABLE` on its own line, in
  place of its name, even if one of the reads matched a listed chip.
- Before Task 5 only an unknown OS chip was read again (`tr_rd`,
  `tr_flk`); a known one was read once.

### Which way, per format

Mike: "crc8 is sufficient but if it's faster do the crc32 twice". The
figures are worked out from the code's own cycle counts (52 cycles a
byte for the cartridge's table CRC32, about 280 for the tapes' bit by
bit, 53 for a bit-by-bit CRC-8), not yet measured.

| Format | Reader today | The second read | 400/800 OS (10K) | XL/XE OS (16K) | BASIC or the game (8K) |
|---|---|---|---|---|---|
| the cartridge | table CRC32 | **the CRC32 again.** The other way (CRC-8 twice more) would be 106 cycles a byte against 52 | 0.29 s more | 0.47 s more | 0.23 s more each |
| tapes and disks | bit-by-bit CRC32 | **a CRC-8 in the same pass as the CRC32, then a CRC-8 alone.** The two CRC-8s are compared | 0.6 s more (CRC32 twice: 1.6 s) | 0.95 s more (CRC32 twice: 2.6 s) | 0.5 s more (CRC32 twice: 1.3 s) |

- On the cartridge, test 1 grows by about 1 s on an XL/XE with BASIC,
  beside a 20 s cartridge count.
- **On tapes and disks the CRC-8 rides the CRC32's pass (my call),** so
  the read that gave the CRC32 is itself one of the two compared. Three
  separate reads would cost the same time and could call a chip `UNKNOWN`
  when it was unstable.
- **Room.** The CRC-8 costs about 60 to 80 bytes on a tape. The fullest
  tape has 2 bytes left. Where a build has no room, it reads the CRC32
  twice: that is today's re-read made unconditional, and costs no bytes
  **(my call)**. The build prints which way each image went, and the
  guide's timing for that image says so.

### The lines and the items

| Chip | Line when the reads differ | Item (as now) |
|---|---|---|
| a 400/800 OS chip | `OS $E000   UNSTABLE` on that chip's line; the other chips keep theirs | 1 |
| the XL/XE OS | `UNSTABLE`; with the halves' lines when only one half differs (a 1200XL's two chips) | 1 |
| BASIC | `BASIC   UNSTABLE` | 2 |
| the XEGS game | `GAME    UNSTABLE` | 7 |

- The beep codes do not change. Item 1 already means "the OS reads
  differently twice".
- A chip that reads the same twice and matches nothing is `UNKNOWN`, as
  now.
- The game's eight looks stay as they are; they find the ROM, they are
  not this check.

### The skip (Mike)

"One caution is that the cart check takes a lot of time so it should
have a skip." Read as: the cartridge self-check (`selfchk`: `CHECKING
CARTRIDGE: BANK n OF m`, 87 banks then, 88 since D3's chips' bank, about 20 s) can be skipped. Mike has
not contradicted that reading.

- **The key: START, or the fire button (my call).**
  - START is "go on" everywhere in the suite, and the fire button stands
    in for it on every screen.
  - It is read from GTIA, so it works with a bad keyboard and on an XEGS
    with no keyboard.
  - A keyboard key is not taken: the digit just pressed at the menu, or a
    key that bounces, must not skip a check.
- **Fresh only.** START counts after it was seen up once since the count
  began. START held from before, or stuck, never skips.
- **Each key on its own (rulings R28, R29).** START, fire on stick 1 and
  fire on stick 2 (TRIG1: a stick in port 1 or 2 is the console keys on
  every screen) are each armed once seen up; one held or stuck keeps no
  other from skipping. After a skip the wait is for the key that skipped
  only (ruling R30).
- It is looked at between banks, every 0.23 s. Interrupts are off there,
  so CONSOL, TRIG0 and TRIG1 are read directly.
- **Shown:** the row under the counter says `START SKIPS THIS CHECK`. The
  result line says `CARTRIDGE  SKIPPED AT BANK n`. **(Superseded:** as
  built it is `DIAG CART  SKIPPED AT BANK n`, the self-check line's own
  label: ruling R24.)
- **A skipped check is not a pass.** Test 1's result is then the suite's
  "not every test ran" (steady yellow, the start-up chirp), unless
  something failed.
- After a skip the test waits for START to come up before its result
  screen, so the same press does not also leave that screen.
  **(Superseded:** as built it waits for the key that skipped, that one
  only, counted: rulings R28-R30, in the As built below.)
- **The same rule for the dead test:** any cartridge read longer than 2 s
  must have this skip. The design has none: its one read is 0.5 s.

**As built (Phase 0, Task 5).**

- **Room first (ruling R27).** The cartridge's bank 1 (tests 1-3) had 149
  bytes free and Task 5 takes 198 there (the double read 67, the skip
  131): 49 over. Test 3 (the console keys) moved to bank 2, `yesno` with
  it (bank 1 had no other test that asks), as its own commit: bank 1 697
  free, bank 2 772 -> 435. Test 3 runs as before from either bank's menu
  (its page 0.2 s later from bank 1's: bank 2's own sum first).
- **The double read** is `crcid`'s: every reader runs twice, the first
  read's CRC32s kept at `CRC1` (TSCR+$14, slot n at +4n), and `crcid`
  compares a slot's two reads before it looks one up; they differ: the
  name number `RN_UNST` ($FE). `romline` prints `UNSTABLE` (inverse) for
  it, with the second read's CRC32; the items are those of an unknown
  chip (the OS 1, BASIC 2, the game 7). The XL/XE's halves show when the
  whole image is unknown or unstable, each named or `UNSTABLE` (ruling
  R25). A cartridge or a game found by the first read and not the second
  is `UNSTABLE` too.
- **Which way:** CRC32 twice on every build (`C32TWICE`; `build.py`'s
  `twice_report` prints it). Task 5b puts the CRC-8 rider where it fits.
- **The skip:** in `sk_show`, before each bank: `sk_keys` gives START,
  fire on stick 1 and fire on stick 2 a bit each (1 up); each key seen
  up is armed (`SKUP`), and an armed key down skips (`ss_sk`, fix round
  1: rulings R28, R29; the first build armed START and fire together):
  sk_show's return dropped, `SKAT` (T3D+$1D) the banks checked,
  `ROMHAVE` bit 0 (`RH_SK`), then a counted wait for the key that
  skipped to come up, that one only (R30; 65,536 loops of a scan line or
  two each, the second where ANTIC's DMA takes enough of the first: about
  4 to 8 s at most on hardware, 4.2 s in the simulator, which has no
  DMA). Row 6 says `START SKIPS THIS
  CHECK`; the line `DIAG CART  SKIPPED AT BANK n` (ruling R24: the
  self-check line's own label, not `CARTRIDGE`), on the results page
  too; test 1's result and the final partial (ruling R26).
- **Times, measured** (the simulator, test 1's page to its result line;
  before and after): the cartridge 20.4 -> 20.7 s on a 400/800, 21.1 ->
  22.0 s on an XL/XE with BASIC, 21.3 -> 22.5 s on an XEGS; the tapes
  and disks, bit by bit, 3.1 -> 5.2 s on a 400/800 (`diag-8k-02-rom`)
  and, on an XL/XE with BASIC, 7.7 -> 14.4 s (`diag-8k-02-rom`, its disk,
  the boot disk), 8.9 -> 15.6 s (`diag-16k-02-system`), 9.3 -> 15.8 s
  (`diag-32k-xl-xe`). The table above guessed 1.6 to 2.6 s more for a
  second CRC32 on the tapes; an XL/XE with BASIC takes 6.7 s more (the
  XL/XE reader reads $E000-$FFFF twice in each pass, for its halves):
  Task 5b wins it back (below).
- **Room** (bytes free, before Task 5 / after): `diag-8k-02-rom` 100 /
  55, `diag-16k-02-system` 2363 / 2302, `diag-32k-xl-xe` 13847 / 13786,
  the boot disk's ROM piece 234 / 189 and its RESULTS piece 681 / 664,
  the cartridge's bank 1 149 / 697 after the move / 476 (499 before fix
  round 1's keys each on their own), bank 2 772 / 435.
- **The checks** (`carttest.py`): `t1-unstable-os` (the $E000 chip
  flaky on a 400/800: `OS $E000 UNSTABLE`, the other two named, items 1
  and 4), `t1-unstable-basic` (`--basicflaky`, new in `sim.py`: `BASIC
  UNSTABLE`, item 2), `rom-8k-unstable`, `rom-8k-settle` (the $D800 chip
  wrong on its first read only: `UNSTABLE`, never its name; before,
  `UNKNOWN` with the right CRC32), `rom-32k-unstable` (the XL/XE's $C000
  half: the image and that half `UNSTABLE`, the $E000 half `REV 2`),
  `rom-16k-unstable`; `t1-skip` (START in the count: the line, yellow,
  the count stopped, the result still up 3 s on, the results page's
  line), `t1-skip-held` (START down from before the count) and
  `t1-skip-fire` (fire held): no skip, SELF-CHECK OK, green;
  `t1-skip-key` (a keyboard key in the count: no skip);
  `t1-skip-firestuck`, `t1-skip-startstuck` and `t1-skip-fire2` (each
  key on its own, stick 2's fire); `rom-8k-steady` and `t1-steady` (a
  chip steady but unlisted: `UNKNOWN`, item 3, never `UNSTABLE`). `disktest.py`:
  `t1-stable` (a good XL/XE: PASS, green, no note) and `t1-unstable`
  (the lines on test 1's page and on the RESULTS piece's page).
  `deadtest.py`'s `go-noE000` and `go-noD800` (a chip out, the socket
  read as noise) now expect `UNSTABLE`, as this design's table does.

**As built (Phase 0, Task 5b).**

- **The $E000 half only when shown** (Task 5's review): `osread` went
  over $E000-$FFFF twice in each read on an XL/XE, for the whole image
  and again for the $E000 half, though the halves show only when the
  whole is unknown or unstable. `osids` now reads that half (`or_e0`)
  twice in that branch only, the first read kept at `CRC1+8`; the $C000
  half is the whole's CRC so far. 15 bytes on every image. Test 1 on an
  XL/XE with BASIC, before / after (the simulator): `diag-8k-02-rom` 14.4
  / 11.0 s, `diag-16k-02-system` 15.6 / 12.3 s, `diag-32k-xl-xe` 15.8 /
  12.4 s, the boot disk 14.1 / 11.1 s, the cartridge 22.0 / 21.6 s.
  Checks: `rom-8k-xl-quick`, `t1-quick` (RED before), `rom-8k-xlsteady`;
  retimed: `deadtest.py`'s `SELFXL` and `GAMET`, and `carttest.py`'s
  `32k-cartres` (by presses now: `--auto` left the results page about a
  second after it showed, between two 2 s looks once test 1 ended
  sooner).
- **Room, printed:** `build.py`'s `twice_report` gives each test-1
  image's free bytes with its way (`t1_room`: a tape to its screen
  block's limit, a disk piece to $1BFF, the cartridge's bank to
  `CODEMAX`).
- **The CRC-8 rider** (`C8RIDE`, `build.py`'s flag) on every tape and
  disk image test 1 runs in: each had room (after the half read: 40,
  2287, 13771 and 174 bytes free; after the rider 19, 2280, 13764 and
  153). The cartridge keeps the CRC32 twice (`C32TWICE`). As designed
  above: the first read gives the CRC32 and, from the same bytes (each
  read once), a CRC-8, polynomial $07; the second read is the CRC-8
  alone; `crcid` compares the two (`CRC1`+4n, +4n+1). Built a byte at a
  time with no table (t EOR t<<1 EOR t<<2, then $09 for t's bit 7 and
  $07 for its bit 6): about 30 cycles, so the second read is about 50 a
  byte against the CRC32's 280 to 375; checked for every (CRC-8, byte)
  pair against the bit-by-bit CRC-8. A cartridge or a game gone by the
  second read leaves the first's complement in the second's place:
  `UNSTABLE`. The CRC32 shown is the first read's. Bytes: 21 on the 8K
  ROM tape and the disk's ROM piece, 7 with the game (the save loops and
  the 4-byte compare go). Times (CRC32 twice / rider): on an XL/XE with
  BASIC `diag-8k-02-rom` 11.0 / 7.5 s, `diag-16k-02-system` 12.3 / 8.7
  s, `diag-32k-xl-xe` 12.4 / 8.8 s, the boot disk 11.1 / 7.3 s; a
  400/800 on `diag-8k-02-rom` 5.2 / 3.8 s. Checks: `rom-8k-crc8` and
  `rom-8k-crc8-xl` (the CRC-8s in zero page against Python's: RED
  before), `rom-8k-xl-quick` and `t1-quick` tightened (RED before), and
  the verdicts as before on the 8K ROM tape and the boot disk (the plan's
  step 2: `rom-8k-unstable-basic`, the disk's `t1-unstable-os` and
  `t1-unstable-basic` new; Task 5's checks kept).

## The round

```
0  the life sign                                0.2 s
1  the RAM test; the cartridge's bank, twice    1.5 s, dark
2  the RAM screen: tune or code                 as now. The groups' "seen up" bits are watched
   (a group never up: the INPUT HELD line, pews)
3  the ROM lines                                as the tree design
   XL/XE: the self-test row; the switch check   silent unless bad
4  ANTIC (with the standard), GTIA, POKEY, PIA  the deeper checks inside each
   SIO                                          spoken
   (a pot not open: the PADDLE LINE, pews)
5  the walk                                     dark
6  the finding's page, or the pass page         with the bars
---------------------------------------------   the diagnosis ends here
7  the four voices; the ROM by eye              3 s, 4 s
   RAM bad: the keys page                       10 s
8  a round that passed: the facts page, the
   motor, the modes page, the players page      about 15 s
   -> 0
```

- **Each round runs every test again** (Mike). Nothing is carried over.
- **A fresh press goes on at any point,** steps 7 and 8 included, by the
  tree design's table.
- **SELECT starts the round again,** so it also leaves steps 7 and 8. A
  fresh press only: SELECT held from power-on is a held input.
- **Steps 7 and 8 come after the finding (my call),** so the new pages
  never delay it.
- **Step 8 only in a round that passed (my call):** the walk ended at
  the pass page, at a friendly finding (H1, P1) or at spine 7 (`NOT
  ATARI`, `WRONG SET`). Not after a fault finding. A sick machine's
  round stays short, and proving is for a machine with nothing wrong.

### The time budget

Estimates, from the tree design's figures and the digest's "about 6-7 s
a spoken line". To be measured in each phase and written into the guide.

| Part | 400/800 | XL/XE |
|---|---|---|
| the tree design's lines (today's 45.8 and 52.0 s, the double reads) | 47 s | 54 s |
| the life sign, the cartridge twice, the deeper checks | 2 s | 2.5 s |
| "N T S C" on ANTIC's line | 1 s | 1 s |
| SIO's line | 7 s | 7 s |
| the walk | 1.5 s | 2 s |
| the finding's page (12 s) or the pass page (15 s) | 12-15 s | 12-15 s |
| **the diagnosis** | **about 72 s** | **about 80 s** |
| the four voices, the ROM by eye | 7 s | 7 s |
| **a round with a finding** | **about 80 s** | **about 87 s** |
| a round that passed, with step 8 | about 98 s | about 105 s |
| RAM bad, with the keys page | about 90 s | about 97 s |

- In the plain show a line has no words, so a round with POKEY or ANTIC
  out is shorter: about 50 s.
- **Limits the build checks (my call):** the finding's page starts within
  85 s of the round's start; a round with a finding is under 95 s; a
  round that passed is under 2 minutes.

## The findings and the guide

### New findings

In the tree design's style. All others stand.

| Code | Machine | Finding (the page's first lines) | Spoken keywords |
|---|---|---|---|
| C2 | all | THE CARTRIDGE READS DIFFERENTLY EACH TIME / NO OTHER RESULT IS SURE | "cartridge, unstable" |
| X7 | XL/XE | THE OS ROM DOES NOT SWITCH OFF AND ON / PORTB BIT 0, OR THE MMU | "ROM, switch, bad" |
| X8 | XL/XE | THE SELF TEST ROM DOES NOT COME IN / PORTB BIT 7, OR THE MMU | "self test, switch, bad" |
| I2 | all | PIA PORT A PIN n DOES NOT FOLLOW / UNPLUG THE STICKS | "P I A, port, bad" |
| M5 | 130XE | TWO OF THE EXTRA BANKS ARE ONE | "bank, switch, bad" |
| A2 | all | NO PICTURE DATA FROM ANTIC TO GTIA | "antic, G T I A, bad" |
| V1 | all | ANTIC AND GTIA ARE NOT THE SAME STANDARD | "antic, G T I A, wrong set" |
| S1 | all | SIO: THE DATA IN LINE IS HELD LOW / UNPLUG THE SIO DEVICES | "S I O, bad" |
| H1 | all | AN INPUT IS HELD DOWN (friendly: orange, pews) | none: the pews |
| P1 | all | A PADDLE LINE IS NOT OPEN (friendly: orange, pews) | none: the pews |

37 findings with the tree design's 27. Every spoken finding ends "R T F
M"; every page ends `RTFM` and its code. H1 and P1 are pages with pews
and no words.

### The spine, with the new checks

The tree design's order, with the new rows marked.

| # | Check | Finding |
|---|---|---|
| 0 | the cartridge's own bank: right, and the same twice (new) | C1, C2 |
| 1 | the ROM board or OS chip | R1-R10, X1-X6 |
| 2 | the PIA: registers and selects (fixed) | I1 |
| 2a | the PIA's port A pins (new) | I2 |
| 3 | the RAM | M1-M4 |
| 3a | XL/XE: the OS ROM off and on; the self-test ROM (new) | X7, X8 |
| 4 | ANTIC: VCOUNT, NMIST, DMA cycles (deeper) | A1 |
| 5 | GTIA: console lines, PAL flag, player to player (deeper) | G1 |
| 5a | ANTIC with GTIA: the standards agree; player to playfield; address lines (new) | V1, A2 |
| 6 | POKEY: RANDOM, timers, clocks, serial out (deeper) | K1 |
| 6a | SIO's idle line (new) | S1 |
| 7 | the ROM readable but not a pass | W1 |
| 8 | friendly: an input held; a paddle line (new) | H1, P1 |
| - | none failed | the pass page |

- Rule B7 holds: 2a and 3a need the PIA (2); 5a needs 4 and 5; 6a needs
  6.
- The tree design's combinations stay (Z1, M3, M1). Z1 is still tried
  first when all four chips fail.
- M5 is found on the facts page, after the walk, and has no place in the
  spine: it is shown there with `RTFM M5` **(my call)**.

### New guide sections

One for each new finding, in the tree design's shape (what it read; the
steps LOOK, OPEN, METER, PART; what to expect next; where to read more),
and:

| Section | For |
|---|---|
| B1 | the bars: what each band should look like, and the parts behind a missing shade or colour |
| B2 | the four voices |
| B3 | the OS font and the ROM as a picture |
| B4 | the keys page |
| B5, B6 | the modes page, the players page |
| "When a chip is bad" | the table of "What still runs", in the user's words: which sound to listen for, what `NOT TESTED` means, which key still goes on |
| "The beep codes" | the finding's long and short counts |
| N0, added | the life sign; the RESET key; ticks and then nothing |
| "Logging the dead test on a PC (SIO2PC)" | the serial console: the adapter, 9600 baud 8N1, PuTTY's settings and its log, optional `tools/siocon.py`, reading the log |

- Every part number and pin above goes into its section with its source,
  under "Where to read more". The guide's sources list gains the 130XE
  Sams, the XE and 600XL manuals and the AHRM pages used here, each with
  its URL from `docs/design/atari-rom-sockets.md` "Sources".
- `mktree.py`'s checks cover the B sections too: a page that says `RTFM
  B1` needs a section B1.
- The guide's G1 section says a mixed set now reads V1.

## The words

| Word | For |
|---|---|
| N T S C, pal | ANTIC's line |
| S I O, drive | SIO's line, S1 ("okay" and "not there" are there) |
| switch | X7, X8, M5 |
| self test | X8 and the self-test row |
| port | I2 |

Seven, at about 0.8 bank each: 5.6 banks. With the tree design's 49 that
is 56 words. `NOT TESTED` is spoken with the word that is there: "not
checked". The held input and the paddle line have pews, no words.

## The bank budget (8 Mbit)

14 banks are free now; about 30 after the tree build (the tree design,
"The bank budget"). To be read again from `build/ridbanks.asm` when each
phase is planned.

| For | Banks |
|---|---|
| the plain show's display lists and loop | 0 (in each display bank) |
| the serial console's macro | 0 (as built: one new bank, the console bank, 2,152 bytes; 5 bytes in the show bank; in each display bank the sender and its lines' ASCII copies, 7,290 bytes of copies in all) |
| the cartridge's own check | 1 |
| inputs held, with the key names | 1 |
| ANTIC's deeper check (its rows of data) | 1 |
| SIO, paddles, the four voices | 1 |
| XL/XE switching, the lights | 1 |
| the bars (once in each bank that has pages) | 1-2 |
| the ROM by eye | 1 |
| the keys page | 1 |
| the 10 new findings' pages | 0-1 |
| the 7 new words | 6 |
| **through phase N6** | **about 15** |
| the facts page (CPU, 130XE, light pen), the motor | 1 |
| the modes page, the players page | 2 |
| **through phase P2** | **about 18** |
| words on the speaker (the experiment) | about 5 |
| **left of 30** | **about 7** |

**The tree design's fallback** (a second set of chains, 21 to 28 banks)
is decided by its phase 3 model, before any new turn is built. If banks
run short, by that or by the per-chunk tables of the XL/XE regions (see
"The ROM chips are branches too"), what goes is, in this order **(my
call)**: the proving extras first (the facts page, the modes and players
pages, the motor); then the 1-bit speaker words; then the by-eye pages
(the ROM by eye, then the bars). The sick-machine checks are protected:
the branching rule, the fixes, the console, inputs held, SIO, the
switching check, the keys page.

## The 16K standalone

The tree design's 16K is nearly 4K over before this. So **(my call)**:

| In the 16K | |
|---|---|
| the three fixes | yes, first |
| the speaker when POKEY is out (fix 3) | yes, with the fixes; it has no words, so tones and speaker are its only sound |
| the branching rule: probes, the plain show, `NOT TESTED` | only as they fit, decided at phase 5 with measured sizes, and never at the cost of the tree design's own 16K content **(my call)** |
| the life sign; the serial console | only as they fit, in the same way |
| the cartridge's own check | no: it has one 16K image and no bank to spare; a short sum of its header page instead, if room |
| inputs held; the video standard on the two lines | if room, in that order |
| everything else | no. The guide says the 8 Mbit has it |

The build prints the 16K's room. The tree design's 16K is already about
4K over, so it has cuts of its own at its phase 5. This design cuts
nothing from it, and each addition here goes in only after that content,
as it fits.

## The simulator

### Models `tools/sim.py` lacks

| Model | For |
|---|---|
| VCOUNT stuck at a value; WSYNC that returns at once (a dead ANTIC that does not hold RDY) | fix 1; `P_FRAME`, `P_LINE`; the plain show |
| a POKEY that is not there: every read floats, fixed or varying; no timer runs. Today's `--pokeydead` is RANDOM $FF and timer 1 only | `P_POKEY`, `P_TIMER`; the speaker branch; the keys |
| one POKEY timer dead; one RANDOM bit stuck; SKCTL 0 giving $FF | POKEY deeper |
| a GTIA that is not there. Today's `--gtiadead` is the collisions only | `P_GTIA`; the keys |
| CONSOL as a port: bits written 1 read 0; the speaker bit's writes logged with their times, and turned into tones as POKEY's are | GTIA's console check; hearing the speaker codes |
| GTIA's PAL flag set apart from ANTIC's frame | V1 |
| player to player collisions; player to playfield from the pixels really drawn; players by DMA from ROM | GTIA and ANTIC deeper; the players page |
| NMIST and NMIRES; ANTIC's DMA stealing cycles, and a HALT that does nothing; an ANTIC address line stuck | ANTIC deeper |
| a key, a console key, a stick direction or a trigger held from before power-on for the whole run; TRIG1-3 and stick 2 | inputs held; the keys |
| the PIA with A0 not reaching it (its RS1: DDRA and DDRB one register); A1 not reaching it (its RS0); a port A pin stuck; port A reading its pins and port B its latch | fix 2; I2 |
| PBCTL's CB2 as the SIO command line; PACTL's CA2 as the motor, logged | SIO; the motor |
| SIO at POKEY's level: SKSTAT bit 4, SEROUT, SERIN, IRQST bits 3-5 with their timing; the data-in line held low; a drive that answers a status command, one that says NAK, one that is silent; every SEROUT byte written to a serial output stream (the console's). Today's `siov` works at the OS call | SIO; the serial console |
| POT0-7 with a paddle plugged in; POTGO's scan time | paddles |
| an XL/XE with the OS ROM out by PORTB bit 0 (to be checked: part may be there), RAM or nothing under it; PORTB driven only where DDRB says; bit 0 or bit 7 stuck; bits 2 and 3 logged | X7, X8, the lights |
| a cartridge byte that reads differently each time. Today's `--carpoke` is steady | C2 |
| a 65C02 (the decimal flags are enough) | the CPU's name |
| PENH and PENV | the light pen |
| a wait that never ends, reported with where it is and for how long | rule B4, in every check |

Each model goes into `sim.py` in the phase that first needs it, with a
check that the model itself does what it says.

### The checks

In the suites' style (`tools/deadtest.py`), each shown RED on the build
before its phase.

| Check | Proves |
|---|---|
| every model above that kills a chip, alone and in the pairs of the table "What still runs", RAM good and no RAM, 200 s | the round comes round at least twice; no wait runs over its limit |
| each row of "What still runs" | the lines that must show, each `NOT TESTED` line with its reason, the sound step used, the finding |
| the same rows: a fresh press on each group | goes on exactly where the table says, and never with bad RAM |
| a dead POKEY whose bus reads as a key going down and up | never goes on by the keyboard |
| each group held from power-on; OPTION or SELECT held | the other groups go on; the `INPUT HELD` line names it; no words, the finding's beep code; OPTION's screen-off and SELECT's restart do not act |
| each probe on a varying bus (`--emptyread noise`) and with `--nopia` | the probe fails, every time; a probe that passes there is RED |
| VCOUNT stuck at each of several values; WSYNC returning at once | every screen is left inside its limit |
| the PIA with A0 not reaching it, with A1 not reaching it | `PIA BAD: REGISTER SELECT`, I1 (passes today: RED) |
| POKEY not there | the RAM code on the speaker's log, with the right counts (silent today: RED) |
| S, DDRA, DDRB, the two bit 0s, PACTL, PBCTL, SKCTL and PORTB at the end of every line and page | as the RAM test left them (rule B8) |
| every finding's beep code on tones and on the speaker | its long and short counts |
| the model of drive 1 that answers the status command, one that does not, a NAK, the line held low | the four SIO lines; S1 only for the line |
| the console: every line of a round, then POKEY not there | the serial stream's ASCII equals the screen lines (inverse dropped), the RAM screen as one line; COMMAND never low; with POKEY not there nothing is sent and no wait runs over its limit |
| a paddle plugged in | the friendly line and P1; never a fault colour |
| an XL/XE with bit 0 stuck each way; bit 7 stuck | X7, X8; the ROM is back in every case that can come back |
| a 400/800 | no XL/XE check runs; PORTB is never driven |
| a mixed set | V1, not G1 |
| the cartridge byte that varies; one that is steady and wrong | C2; C1 |
| the round's times | inside the three limits of "The time budget" |
| `deadtest.py --static` over every new bank, with the list of allowed RAM writes, the one `sed` bank and the bit 3 writes | nothing else touches RAM, the decimal flag or the motor and command lines |
| each 400/800 chip in turn pulled (`--sockets`), unsteady (`--romflaky`) and replaced by an unlisted dump; each XL/XE chunk in turn unsteady, filled and unlisted; a 1200XL image with each half gone | the other chips' lines are the same, letter for letter, as with every chip good; never `WRONG SET` or `UNKNOWN` for a neighbour's fault |
| Mike's 800 with the $E000 chip out (`--sockets E=- --emptyread noise --fight flaky`) | `OS $D800 PASS`, `OS $E000 UNSTABLE`, `OS $F000 PASS`, R2 (`WRONG SET` before D3's FX11, RED then; since FX11 the $F000 line says `PASS`, R2 itself is phase 3's) |
| test 1 after a RAM fault and a press to go on; after S | `NOT JUDGED: RAM FAULT` on every ROM line, yellow; after S the CRC32 lines with `RAM NOT TESTED` |
| test 1, each format: a chip that reads differently the second time (`--romflaky`), known and unknown | `UNSTABLE` on that chip's line only; never its name |
| test 1 on the cartridge: START fresh during the count; START held from the menu; a keyboard key | `SKIPPED AT BANK n` and a yellow result; no skip; no skip |

Broken builds, each to fail its checks once before they are trusted: a
probe that always passes; a wait with its count removed; the plain show's
loop count zero; the PIA check writing the same value twice; a `NOT
TESTED` line swapped for `BAD`; DDRB not put back after the switch
check; the second read left out of test 1; the skip taking a held START.

Then Mike, on hardware. See the next section for what only his machines
can say.

## Open hardware question (recorded, not decided)

- **What Mike saw:** his real 800, no RAM, the $E000 chip pulled: `OS
  $D800 PASS`, `OS $E000 UNSTABLE`, `OS $F000 UNKNOWN`. He expected
  PASS, UNSTABLE, PASS.
- **What the simulator gives** with that board (`--sockets E=-
  --emptyread noise --fight flaky`): `OS $F000 REV B NTSC WRONG SET`
  before D3; since D3's FX11, `OS $F000 REV B NTSC PASS` (the
  `WRONG SET` was the other socket's random reading taken for another
  set: `2026-11-30-signals-and-mister-fixes-design.md`, FX11).
- **What the code does:** it says `UNKNOWN` only when the $F000 chip's
  own 4K matches no list. So on his 800, pulling the $E000 chip changed
  what $F000-$FFFF reads. That is not explained.
- **Withdrawn (Mike):** the ROM map reading with the $E000 chip pulled.
  Mike doesn't want chips pulled for tests, and the coordinator should
  not have asked.
- **So:** phase 3 builds rules RB1-RB5 by default, and nothing waits for
  that reading any more. If his 800 really reads the $F000 chip
  differently with the $E000 chip out, that chip's own chunks are not
  HOME, and the `OS $F000` line honestly says `UNKNOWN CHIP HERE`. A
  reading is used only if Mike happens to make one.

## The hand-over with no OS ROM routine (Mike, 2026-11-27)

Mike's 800, one ROM chip out, RAM in: "v0.16 dead test with one non
critical rom removed does not continue after any key. The screen turns
black and halts." Then: "don't use the roms use your own routines".

**Why it halts.** `handover` is `jmp ($FFFC)` (`src/deadtest/main.asm`): the
OS's whole cold start runs, then starts the cartridge. On a rev B 400/800
that start needs the $E000 chip: its vectors, handlers, character set and
interrupt handlers. With the chip out the start dies. `sim.py` skips the
OS's start at the hand-over, so no check ever saw it.

**What the full diag needs from the OS (audit, 2026-11-27):** no OS
routine is called, and no shadow register is used: the suite writes the
chips itself and polls with interrupts masked. Four things remain:

| Dependency | Where | Replaced by |
|---|---|---|
| the OS cold start as the way in | `deadtest/main.asm` `handover` | the dead test's own bank tail: `jmp $BFE0` switches to bank 0 and runs `$A000` (`jmp entry`), the same entry the OS's start reaches today |
| the PIA as the OS leaves it (DDRA, DDRB, PACTL, PBCTL, PORTB) | `common/display.asm` `detect` (an XL/XE seen by DDRB = $FF, set by the OS); every PORTB switch | `entry` sets the PIA itself. The machine is told by what XL/XE means, not by the OS's PIA: whether port B bit 0 switches the OS ROM. With DDRB $FF and PB0 = 0, 12 of 16 bytes from $F000 (a missed byte moves the rest 16 on, $F04F at most) toggle 6 or more bits between a $55 and an $AA write (RAM under the OS, even with a stuck bit: ruling R13), or the bytes read $FF steadily where PB0 = 1 shows ROM (a 600XL). Either way it's an XL/XE (DDRB $FF, PORTB $FF); else a 400/800 (DDRB 0). **(Ruling R11, after review:** the $C000 test first specified here took an 800 with an OS chip in the math socket for an XL, and an XL with a flaky OS ROM for a 400/800. The ROM phase's own machine test had already learned that $C000 alone can't decide.) Stage A's machine test shares it |
| the OS ROM's font at $E000 | `common/screen.asm` `scr_on` (CHBASE $E0); `system/t_gtia.asm` (the ATARI letters); `common/xlram.asm` (the font copied while the OS is out) | the suite's own 1K font (the dead test's, `tools/mkfont.py`), in ROM in every bank that shows text where it fits, else copied once to RAM at `entry` (**my call**: ROM first, since a RAM copy rests on RAM not yet tested). The `CHAR ROM` line still sums $E000-$E3FF as data: that is a test of the OS chip, kept |
| the long memory test's clock: the OS's NMI handler, `VVBLKI` and `XITVBV $E462` | `src/tape2/main.asm` (`vbios`, `nmiraw`) | a clock polled from VCOUNT at the march's safe points, every frame counted, on every format it runs on if it fits (else the cartridge's) **(my call)**. No NMI is enabled |

**What still needs the OS, and can't be helped:**
- **Power-on.** The 6502's vectors are in the $F000 chip. The rev B OS starts a diagnostic cartridge from $F125 with only that chip's lower 2K.
- **RESET.** On a 400/800 the RESET key is an NMI through the ROM's own vector. With a chip out, RESET may not recover: switch off and on. The guide says so. On an XL/XE, RESET is the CPU's reset, through the OS too.
- `cart/ldmem.asm` keeps setting `COLDST` and `GINTLK`, so RESET after the long memory test cold-starts as now.

**Proof (simulator).**
- A new `sim.py --romtrap` reports any instruction fetched from $C000-$FFFF after the dead test's hand-over, with its address. That covers an NMI or IRQ taken through the ROM's vectors.
- A check runs the cart with each OS chip out (`--nochip D800`, `E000`; a varying bus) and RAM in. A key goes on, and the full diag reaches its menu with readable text.
- `--romtrap` reports nothing, on a 400/800 and an XL/XE.

**As built (Phase 0, Task 8).**
- `handover`: the screen off, $033D-$033F cleared, GTIA cleared (the
  OS's start used to; player 0 drew the bit boxes), `jmp $BFE0`.
- `entry` (`boot.asm`, the cartridge only: tapes and disks are loaded by
  the OS, which sets the PIA): port B's latch $FF first, DDRA 0, then the
  machine by ruling R11 (fix round 1; stage A's $C000 test, as first
  built, took Mike's 800 with the $E000 chip in the math socket for an
  XL/XE and an 800XL with a flaky OS bit for a 400/800): with DDRB $FF,
  PB0 = 0; 12 of 16 bytes there whose readings after $55 and after $AA
  differ in 6 bits or more (RAM under the OS, a stuck bit or two
  allowed: ruling R13, fix round 2), or 16 bytes at $F000 reading $FF
  twice with PB0 = 0 and not all $FF with PB0 = 1 (a 16K 600XL), are an
  XL/XE; else a 400/800. PB0 back to 1 at once. One macro,
  `common/machtest.asm`'s `MACHTEST`, in `entry` and stage A's `rstart`.
  Then DDRB ($FF or 0), PACTL and PBCTL $3C. `detect` reads DDRB as
  before.
- **The font (my call):** bank 0 has 1K free (about 1.7K): its font is in
  ROM at $BC00, characters 0-63, all its screens use. Banks 1 and 2 have
  362 and 787 bytes free, and test 1 reads other banks and BASIC with the
  screen on, which a ROM font in the bank couldn't survive: their font is
  a RAM copy. Not made at `entry`: the RAM test that follows would write
  over it. Bank 0 makes it once in `tomenu`, its one way on to the system
  banks, after the RAM test, in the 1K block next to the screen block (in
  its 16K bank, so on RAM just tested). The keyboard test's arrows ($5C-$5F)
  and bar ($7C) are new characters of the font, our own design. The long
  memory test (the cartridge's only, `OWNFONT`) has the font in its image,
  1K-aligned: it moves with the copy and is tested with the image.
- **The clock (my call):** polled (`POLLCLK`) wherever it fits: the 16k
  tape, the boot disk's and the cartridge's (every `BOUNCE` build). The
  8k tape has 7 bytes free and the polled clock needs about 22 more, so it
  keeps the OS's VBI: it is loaded by the OS anyway. The looks at every
  page and every error keep one at least once a frame. No NMI: the RAM
  under an XL/XE's OS is now tested to $FFFF.
- **Proof:** `deadtest.py`'s `go-noE000`, `go-noD800` (a 400/800, the
  chip out, a varying bus: `FOUND: 400/800` readable, test 1's line for
  the chip `UNKNOWN`), `go-xl-romtrap` (the menu), `memtest-romtrap` and
  `memtest-noE000` (the long memory test from the menu on an XL/XE, and
  on a 400/800 with the $E000 chip out: the clock within a tenth of the
  simulated time): no `romtrap:` and no `font:` line (`sim.py --font`:
  every text character on the screen checked against the suite's font).
  `sim.py` shows a font in an empty socket as `?`: before this task,
  `go-noE000`'s screens were all `?`, and every check's `romtrap:` named
  the OS's reset entry ($F125 on a 400/800, $C2AA on an XL/XE).
  `--static` checks that the hand-over ends in `JMP $BFE0`.

## The final review's fixes

**As built (Phase 0, the final whole-branch review, 2026-11-28).**
- **Stage A's POKEY check** (`chips.asm`) starts with `P_POKEY0`. Its
  older checks alone gave a dead POKEY on a varying bus a pass half the
  time with the RAM good (6 of 12 `--seed`s: green, the charge). Checks
  `spk-nopokey-noise-ram-s1` to `-s12`. `P_TIMER` was not added there
  (ruling R39: `spk-t4dead-pass` stayed a pass with the speaker's line).
  D3 reverses that (FX1, ruling R41, in
  `2026-11-30-signals-and-mister-fixes-design.md`): `P_TIMER` follows
  `P_POKEY0` in stage A, the speaker loop sets stage A's POKEY bit with
  the RAM good, and a dead timer 4 is a fault (`spk-t4dead-fault`).
- **A test run again and left with X has no result** (`common.asm`'s
  `mr_t` clears the test's `MRUN` bit with its `BADMASK`): a failed test
  3, run again and skipped, read PASS on the menu and the results page
  before. Check `t3-xskip`. In every MENU build (11 bytes each); no 8K
  tape has `mr_t`.
- **A skipped cartridge count reads SKIPPED** (ruling R38; Mike: 'say
  "skipped"'), not PASS: `TEST 1 SKIPPED` on the result line, `1 ROMS
  SKIPPED` on the menu and the results page (`putpass`, the cartridge's
  banks 1 and 2, 14 bytes each: 436 and 410 free). Yellow and the chirp as before (R26).
  `RAM NOT TESTED` keeps its yellow PASS: the CRC32 ran. Not spoken and
  not on the serial console: the suite has neither (the words and the
  console are the dead test's). Checks `t1-skip`, `t1-skip-menu`,
  `t1-skip-firestuck`, `t1-skip-startstuck`, `t1-skip-fire2`.
- **The suites:** a simulator run that doesn't end (exit status, no
  `--- final screen` line) is a miss in `carttest.py` and `disktest.py`,
  and the 13 checks that asked only for things not to be seen each ask
  for something seen too.
- **Left for later plans:** the simulator's PIA start state and
  `os_out()` with DDRB (ruling R36: the first step of the tree's phase
  1).

## Implementation phases

Every phase ends with a build deployed to `_diag` before it is called
done; Mike tests each on his 800, 800XL and MiSTer before the next. All
suites run at once (`tools/allsuites.py`). The docs change in the same
phase as the behaviour. The tree design's phases keep their numbers.

### Phase 0: six small changes to today's code

**Goal.** Quick for Mike to test, and each is right whatever comes
after.

| # | Change | Files |
|---|---|---|
| 0a | every wait counted (check 1) | `src/deadtest/frame.asm`, `framemac.asm`, `romid/chips.asm` |
| 0b | the PIA's select check (check 2) | `romid/chips.asm` (and `chips.asm`'s copy, while the second stage is still built) |
| 0c | the speaker for the RAM code when POKEY is out (check 3) | `src/deadtest/show.asm`, `text.txt` |
| 0d | test 1: CRC32 only with stable RAM; every ROM read twice | `src/system/t_rom.asm`; the tape and disk builds' flags in `tools/build.py` |
| 0e | test 1: START or fire skips the cartridge count | `src/system/t_rom.asm` |
| 0f | the serial console, last (check 26) | `src/deadtest` (a macro in each display bank), `tools/build.py` (the ASCII copies), new optional `tools/siocon.py` |

Also `tools/sim.py` (VCOUNT stuck, WSYNC at once, POKEY not there, A0
not reaching the PIA, the speaker's log, the serial output stream), `tools/deadtest.py`,
`docs/USER-GUIDE.md`, `docs/DEVELOPMENT.md` (pyserial, at build time).

0f is last so every later phase's hardware test leaves a text log. On
today's code it sends the ROM lines and the chip lines, with the RAM
screen as one ready-made line. Each later phase sends its new lines out
the console too, and its checks compare them with the screen.

What Mike can test: the 800 with all chips in must look and sound as
v0.16 does now. Test 1 on the cartridge: press START or fire in the count. With
a chip that he knows reads badly, if he has one in a machine as it
stands: `UNSTABLE`. No chip is pulled for this. The console: a PC on an
SIO2PC adapter logs the lines (PuTTY, or any terminal; `tools/siocon.py` is optional), and
with a real drive on the bus the drive must ignore the text.

Deploys: every image test 1 is in; `diag-cart-8mbit`; the dead test's own
cartridge images, for the console.

### Phases 1 to 4: the tree design's, with the branching rule

| Phase | The tree design's goal | Added here |
|---|---|---|
| 1 | the loop for every case | `probe.asm`; the plain show in every display bank; the kernel show's once-a-frame timer check (the full `P_POKEY` only where a line or phrase starts); the sound steps for the RAM code; the three groups, each fresh by itself, and the probe at a press; the life sign; the PIA's select lines (A0, A1) checked before stage B, no results kept in a PIA that fails it, and no stick read with the PIA bad (rulings R14, R17: phase 0's limit for a select line broken from power-on); the check that the round goes on, with the RAM screen and its fault, on such a board. Phase 0c's own loop goes: the plain show replaces it |
| 2 | the CRC-8 double read | nothing |
| 3 | CRC-16 chains and the new ROM lines | rules RB1-RB5 in the model and the lines; the 1200XL images' halves as two chips; each XL/XE chunk with its own CRC-16 start and table. It waits for no reading of Mike's (see the open hardware question). Its model also settles whether the second set of chains is taken, and so the bank budget here |
| 4 | the tree | the spine with rows 0 (twice) and the fixed 2; C2; `NOT TESTED` lines and "not checked"; the finding's beep code; the table "What each check needs" as a build check (rule B1) |

Phase 1's checks are the tree design's and the first six rows of "The
checks" above.

### Phases N1 to N6: the new turns, most useful first

| Phase | What | Checks |
|---|---|---|
| N1 | inputs held (H1); the video standard and V1; N0's RESET text | 6, 7, 19 |
| N2 | the deeper chip checks: GTIA without ANTIC, ANTIC, POKEY, the PIA's port A (A2, I2) | 8-11 |
| N3 | SIO with the drive probe (S1); paddle lines (P1) | 12, 13 |
| N4 | XL/XE: the OS ROM off and on, the self-test row, the lights (X7, X8) | 14 |
| N5 | by eye and ear: the bars on the pages, the four voices, the ROM by eye | 15-17 |
| N6 | the keys page | 18 |

Each has its simulator models, its checks, its words, its guide
sections, and a measured round time.

### Phase 5: the 16K standalone (the tree design's phase 5)

As the tree design, with "The 16K standalone" above.

### Phases P1 to P3: the proving kind

| Phase | What |
|---|---|
| P1 | the facts page: the CPU's name, the DMA count's `FAST`, the 130XE's banks (M5), the light pen; the cassette motor |
| P2 | the modes page; the players page |
| P3 | words on the speaker, for Mike's ears; kept or dropped on his word |

The tree design's last later turn, the A0-A10 tables, comes after these.

## What is left to the builder

- Where each probe's limit lies, in cycles, measured in the simulator.
- Where the three "seen up" bits live, proved by the static check; if
  the proof fails, the tree design's one shared rule, and Mike told.
- Each probe's pass rule, one a varying bus can't meet, shown on
  `--emptyread noise` and `--nopia`.
- The console's POKEY constants (AUDCTL $28, AUDF3 $28, AUDF4 $00, SKCTL)
  against the AHRM; whether to send a line before the timers are set or
  after; and that a drive ignores the text, with an SIO2PC and a real
  drive if Mike has one.
- The plain show's loop counts for 1.5 s, 3 s, 6 s and 15 s, with ANTIC
  drawing and not.
- Whether the 28 RAM lines of the plain show fit the show bank.
- The bars' kernel: its WSYNC counts on NTSC and PAL.
- The SIO turn's baud divisors and time-outs, against the SIO timing in
  the AHRM.
- Which two pairs of ROM bytes the switch check holds.
- Which tape and disk images have room for the CRC-8, measured.
- The 600XL's and 1200XL's board labels, from the manuals' page images.
- The speaker's tick length and beep pitch, by ear in the simulator's
  sound, then by Mike's.

## Calls I made (Mike to check)

Mike's answers of 2026-11-27 accept calls 8, 10, 19, 20, 23 and 24 (see
"Mike's answers"). They stay listed. The others are still for him to
check.

1. The round has two parts; the by-eye pages come after the finding.
2. The proving pages show only in a round that passed.
3. A line's second clock is a counted loop with a plain screen (the
   title and the line). With POKEY bad the RAM rows are not above the
   line; the RAM result is one line.
4. The kernel show checks POKEY once a frame and drops to the plain
   show.
5. The probes, and their file `probe.asm`.
6. The finding's beep code: long beeps the family, short the number,
   only when the words cannot play. The lines have none.
7. Three ticks on the speaker at every round's start.
8. The input groups (keyboard; START and fire; SELECT and stick down),
   each fresh by itself; a held group is ignored. This changes the tree
   design's "nothing goes on with one held".
9. A press counts only if its chip passes a short probe at that moment.
10. Stick left or right goes on when POKEY and GTIA are both out and the
    PIA is good.
11. Inputs held and the paddle line have pews and no words.
12. Silent checks inside the four chip lines; one finding a chip family
    unless the user's steps differ.
13. V1 for a mixed set, in place of G1.
14. The video standard is spoken on ANTIC's line, not on a line of its
    own.
15. The new finding codes, and B1-B6 for the by-eye sections.
16. M5 is shown on the facts page, outside the spine.
17. Test 1 on tapes and disks: the CRC-8 rides the CRC32's pass; a build
    with no room reads the CRC32 twice.
18. Test 1's items and beep codes do not change for `UNSTABLE`.
19. START or fire skips the cartridge count; not the keyboard. A skipped
    count makes the result "not every test ran" (the suite's existing
    rule).
20. The round's three time limits.
21. What is cut first if the banks run short (the second set of chains
    or the XL/XE per-chunk tables): the proving extras, then the 1-bit
    speaker words, then the by-eye pages. The sick-machine checks are
    protected.
22. What the 16K gets: the three fixes first; the rest only as it fits
    (see 29).
23. "Stable RAM" for test 1 is the full diag's own RAM test, all of it,
    with no fault. After a fault test 1 gives no ROM verdict and says
    `NOT JUDGED: RAM FAULT`.
24. After S, test 1's CRC32 runs and is marked `RAM NOT TESTED` (the
    coordinator's suggestion).
25. `WRONG SET` needs both chips HOME; the inferred lines `LIKELY IN AN
    OS SOCKET` and `UPPER HALF DISTURBED` stay.
26. A 1200XL image's two halves pass each on its own; a one-chip image's
    good rows stay `OK HERE`.
27. The exceptions to the tree design's rules: bit 3 of PACTL and PBCTL
    in two turns; the RAM cell probes; `sed` in one bank; a small kernel
    under the pages for the bars.
28. The serial console (Mike's idea, limited by him to the cartridge dead
    test): 9600 baud (Mike), 8N1, COMMAND left high; every
    line sent; built in phase 0 as its last item; plain ASCII with CR LF,
    read in PuTTY; the build stores the ASCII copies; `tools/siocon.py`
    optional.
29. The 16K: the three fixes go in first. The probes and `NOT TESTED`
    lines go in only as they fit, decided with measured sizes at phase 5,
    never at the cost of the tree design's own 16K content. The tree's
    16K is already about 4K over.
30. If the static proof that Y bit 7 and the V and D flags are free
    fails, the fallback is the tree design's one shared rule. Each group
    being fresh by itself then drops, and Mike is told.
31. Every probe must fail on a varying bus (`--emptyread noise`,
    `--nopia`). `P_POKEY` passes only if RANDOM reads $FF 8 times in a
    row with SKCTL 0, then changes within 8 reads with SKCTL 3.
32. OPTION or SELECT held from power-on shows as a held input
    (friendly). OPTION's screen-off and SELECT's restart act only on a
    fresh press.
33. XL/XE regions are each judged on their own: each chunk's CRC-16
    starts from a fixed start, with a table for each chunk. The cut
    order is in 21.
34. "A round that passed" (for the proving pages): the walk ends at the
    pass page, at a friendly finding (H1, P1) or at spine 7 (`NOT
    ATARI`, `WRONG SET`). Not after a fault finding.
35. The CPU is named by the decimal-mode flags only (AHRM p 43). No
    undocumented opcodes.

## Mike's answers (2026-11-27)

Mike answered the coordinator's eight questions: "1 thru 8 look good".

| # | The question | His answer |
|---|---|---|
| 1 | A held input group | Reported (friendly) and ignored; the other groups still go on. Call 8: accepted |
| 2 | The last resort | Stick left or right goes on when POKEY and GTIA are both out. Call 10: accepted |
| 3 | The round's length | About 80-87 s with a finding, accepted as designed. The SIO line stays spoken |
| 4 | The SIO probe | The status command to drive 1 every round: accepted |
| 5 | The cassette motor | On for 1 s in every round that passed: accepted, kept |
| 6 | The skip key | START or fire for the cartridge count. A skipped count is yellow, "not every test ran" (the suite's existing rule) |
| 7 | Test 1 after S | Test 1's CRC32 runs, marked `RAM NOT TESTED`: accepted |
| 8 | Test 1 after a RAM fault | No CRC32 verdict after any RAM fault: accepted |

**Withdrawn.** The ROM map reading with the $E000 chip pulled. Mike
doesn't want chips pulled for tests, and the coordinator should not
have asked. Phase 3 builds rules RB1-RB5 by default. If his 800 really
reads the $F000 chip differently with the $E000 chip out, the $F000 line
honestly says `UNKNOWN CHIP HERE`. A reading is used only if Mike
happens to make one. Nothing waits for it (see "Open hardware question"
and phase 3).

**Settled without asking.**

- POKEY bad: the plain show (call 3), with the kernel rewrite as the
  fallback.
- A 1200XL with one OS chip gone: the other chip's rows say `PASS`. That
  follows Mike's rule "... and rom tests too".
- What dead chips really do: learned from boards as they turn up. The
  design holds for each case.

**Mike's new information (Mike):** "I can only verify a drive with an
sio2pc adapter, I can also connect it here. That could potentially
enable serial console out too."

- The drive-1 probe is verified on his hardware with an SIO2PC adapter
  that emulates drive 1: his PC software, or `tools/siocon.py --drive1`
  (check 26).
- The serial console is a new check: check 26.
