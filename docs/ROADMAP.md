# Roadmap

Where the project stands, what is next, and what comes later. Updated
2026-12-31. The decision log for the work in progress is the SDD ledger in
`.superpowers/sdd/` (on disk, not in git).

## Released

**v0.15** (tag `v0.15`; `main` has 0.17's source since 2026-12-31, the release files are still 0.15's): the dead test in front of the
cartridge (diag mode, no RAM), spoken results on the 8 Mbit, the standalone
8K dead test, the boot disk, the disk set and the cassettes.

## Version 0.17, in progress (branch `rom-id`, and `main`)

- **0.17 from 2026-12-31** (Mike: "Bump to 0.17 for diag"): v0.17.1 is v0.16.42 with the new number. 0.16 was never released.

- **The version is 0.16 from 2026-11-27.** Builds are named `-v0.16` from then on, so a new
  build can't overwrite the `-v0.15` images on `_diag` that Mike tested.
- **The build Mike tested and called good** is tagged `known-good-2026-11-27` (b2a9b6c). Its
  images on `_diag` are the `-v0.15` ones from 10:35. The first v0.16 build is the same
  program with the new number.
- **The abandoned 0.16 attempt** (2026-11-22/23) is the branch `attempt-0.16`. Two of its
  files on `_diag` are stale: `diag-cart-1mbit-v0.16.bin` and `diag-cart-v0.16.car`
  (128K, no longer made). Every other `-v0.16` file there matched that build. (Since
  2026-12-23 every build before v0.16.27 is in `_diag/old/`.)

## Now (2026-12-31): one board on every screen

Mike's rules of 2026-12-24 (`docs/superpowers/specs/2026-12-23-one-flow-one-page.md`):
every part has one line, the same on every screen; green is a pass, red a
fault; a bad chip is named on the dead test and the menu only. The pictures
are `docs/superpowers/specs/2026-12-24-board-pictures.md`.

- **Done:** the dead test, the menu, the RAM test and test 1 (v0.16.31 to
  v0.16.33). Mike tested v0.16.33 on the MiSTer on 2026-12-27, set as a
  400/800 and as an XL/XE: all of it passed.
- **v0.16.34** (2026-12-27) has what he found: the long memory test's arrow,
  the menu's arrows for MOVE, MOVE reaching `9=LONG RAM TEST` (with POKEY out
  it couldn't be run), and the text's colours after the MiSTer core's pause key.
- **v0.16.35 to v0.16.42, RAM expansions** (2026-12-28 to 31): every extra bank counted and tested
  (`BANKS 5-8`, `EXP. RAM`), the MMU on the dead test, the Incognito named, the boards of the fault core v0.10 (Axlon,
  Mosaic, Claus, Byrd, Newell, Rambo, Compy, Hias). Mike ran them all on the MiSTer on 2026-12-31, both
  machines, good and with faults: as designed. Left to look at: "OS stays in" on a 128K XL/XE, and a
  good 4MB(Newell), on the dead test. No real expansion has been tried.
- **Known gaps there:** the tapes' and the boot disk's ROM test call a Newell 4 MB's OS unknown; the 32k+ tape
  doesn't look for a register at $CFFF on an XL/XE; an Incognito's Mosaic banks, a Mosaic strapped as the second
  board and ANTIC's own bank access are not tested.
- **Next, in this order:** tests 2 to 6 on the board; test 7; then the tapes
  and the disks. These still have their old screens.
- **For the tapes and disks:** the 32K tape shows garbage from about 11.6 to
  16 s while it loads; a tape or disk stops at the first gap in the RAM and
  says PASS (48K with the 8K at $6000 dead).
- **After that:** the fault core's part 2, the 6-bit audio study, the co-sim's
  final review and merge. The older lists below were written before the board:
  check each item against it first.

## Earlier: the three ways, deployed as v0.16.29 (2026-12-21)

Mike, 2026-12-19: "Every prompt will need 3 options." Every function of
every prompt, in the dead test, the suite and the menu, in every format,
answers to one keyboard key, one console key and one stick direction
(either port), each read only once its chip answers. Spec
`docs/superpowers/specs/2026-12-19-three-ways-design.md`, plan
`docs/superpowers/plans/2026-12-19-three-ways.md`.

- **v0.16.29** (on Mike's MaxFlash
  since 2026-12-23): all of the plan, reviewed, one bench pass for all of
  it (4,087 checks, 0 failed), 0 known gaps. It carries: the
  bench balanced by each suite's last time (0); the flow-first plan's
  Task 19 review fixes (1); the
  checks, one per prompt, function and way, each chip out alone and in
  pairs, a held input on every input, from one table (2, 2c); the dead
  test's input status handed to the suite, each stick on its own, the
  same start test on every tape and disk (2b); the suite's readers (3);
  the dead test's (4); its lines one at a time and the plain show's rows
  (5); the cartridge's long memory test and the 8K standalone (6); the
  boot disk (7); the 8K tapes in parts (8); the docs and pictures, and
  `--static`'s check of every hint row's width (9); the bench pass and its
  fixes (9b); the whole-branch review's fix wave (an input still down 8 s
  after its press dropped with the warning; SELECT and OPTION looked at
  as held; fire named when held, costing no other key; POKEY out with no
  way left going on by itself; the long memory tests checking their own
  page).
- **Left open then:** three parked minors (N1: with the keyboard and both sticks
  out, a fast finish of test 3 drops the console keys early; N2: a
  chattering console key dropped unnamed; N5: row 13 up to 44 columns
  with seven inputs held); the fault core's part 2; the 6-bit audio
  study (45 banks are free); D3 of the specific diagnoses (ANTIC's,
  GTIA's and the PIA's faults named by part: not built; it waits on
  Mike's listen to the words' gate and his look at the wording); the
  flow-first plan's Tasks 20-22, with the 2026-12-15 audit's fix task
  (its items A1-A4 and A6, all still open) before Task 22; the co-sim's
  final review and merge.
- **Side work:** the MiSTer fault core's part 1 (the inputs, GTIA and
  ANTIC not there, the chip-out pairs) is built and reviewed, and is on
  the MiSTer's SD card under a dated name, `Atari800_Faults_20261219.rbf`;
  part 2, the rest of the fault scout
  (`docs/superpowers/specs/2026-12-19-fault-core-scout.md`), after
  Mike's look at part 1.
- **Later (a plan of its own):** on the cartridge the suite speaks with
  the dead test's words, so it works with display faults: the menu's
  lines by their numbers (words for 8 and 9 added), test 1's CRC32
  results with the ROM phase's phrases, the long memory test's result
  with the dead test's pass and fault phrases.

## Earlier: the state on 2026-12-12, evening

- **On `_diag`:** v0.16.9 (deployed: D2); D4 is the next build. Every deploy now carries a build number: v0.16.N on the title row and in every file name. Only `build.py --deploy` deploys.
- **Done since 2026-12-11:**
  - flow-first Tasks 6 (with two fix rounds) and 7;
  - POKEY out loops by itself, one test per screen, reading no input (F14);
  - P_FRAME at any CPU speed.
- **Now:** the specific diagnoses (`docs/superpowers/plans/2026-12-12-specific-diagnoses.md`):
  - D1, over-voltage first ("MANY FAULTS: CHECK THE POWER SUPPLY"): done, v0.16.7;
  - Task W, room for D2-D3's words: the words stored with holds (run lengths): done, v0.16.8. The same samples on the same scan lines; the 33 words take 22 banks in place of 28, so 8 banks were free (120-127) where 2 were;
  - the gate (it quiets the faint flicker between a vowel's pulses: Kokoro's 36 words 22 banks in place of 24): built and off; Mike took the plain words with the voice (2026-12-13). Gone since the flow-first plan's Task 12: its pin does the same at level 7, for the console speaker;
  - D2, POKEY's fault named by part (`POKEY      BAD: RANDOM, TIMER 1`; "pokey timer four bad"): done, v0.16.9. Its three words and POKEY's plain bank took three banks: five are free (123-127);
  - D4, row 22 with bank 1 bad: done. The keys row says `NO GO (BANK 1) SELECT=TONES OPTION=FLASH` (the design's `BANK 1 BAD: NO GO ON  SELECT=TONES` had no room for `OPTION=FLASH`); `NO RAM` only with no RAM anywhere. A 16K machine with bank 1 bad says it too;
  - D3, ANTIC's, GTIA's and the PIA's faults named by part (after D4: its words and speech nodes wait on room).
  - BB1, room for the voice, D3's words and Task 12 (the bank-budget study, `.superpowers/sdd/2026-12-12-specific-diagnoses/bank-budget-findings.md`): done. Three relocations, nothing anyone sees or hears changes: the "hello" into the dead test's speech bank, the suite's chip probes into test 2's bank, the plain banks seven into six. Six banks are free (122-127), three more than before; the dead test starts at bank 4 now (was 5).
  - BB2, six more banks (the same study): done. The first steps of the seven ROM turns, each in a bank of its own until now, share one bank (the turn's number picks them); nothing anyone sees or hears changes. Twelve banks are free (116-127). Test 1's self-check now covers the plain screens' banks too, still 90 banks in the same time.
  - HW, a natural voice: the words remade with Kokoro-82M's af_heart (Mike: espeak "sounds like 1970's texas instruments. Do better!"), through the words' own filter, plain; "zero page" from its phonemes (Mike: "pay + d + zh works!"). Done: `tools/mkvoice.py` makes the 44 recordings (D3's 8 among them, not spoken yet) byte for byte; the 36 words take 24 banks as before, twelve still free (116-127).

  Then the flow-first plan's Tasks 8-22. Task 8, the bad-PIA round, is built:
  with the PIA bad the dead test's round reads nothing of it (bank 1 on its own, banks 2 and 3
  `NOT CHECKED (PIA)`, no sticks), a key goes on with bank 1 proved (the hand-over's PIA gate is
  gone), and its two banks take 123 and 124 (three free: 125-127). Task 9, the lines after a
  bad-PIA round, is built: every OS part and chip named with the PIA bad too,
  the PIA last (its code and "P I A bad"), the lines' screens and keys reading nothing of a bad
  PIA, and a key going on from a line with bank 1 proved; no bank taken (the room came from the
  lines' screens: no RAM rows there now), the known gaps 12 -> 1 (Task 11's).
- **Side mission:** the Atari and the purple-Pico cart simulated together (`docs/superpowers/plans/2026-12-12-atari-pico-cosim.md`):
  - the cycle-exact Atari (checked against the fault core in GHDL), the replay and the lockstep are done;
  - the proof against the Fu 9000's hardware results is running.

  It is the groundwork for a Pico version of the diag, in addition to the Atarimax one.

## Earlier: the flow-first plan (2026-12-01 on)

Mike, 2026-12-01: "Pokey out should tell me my ram is good or bad and my other chips are good or
bad, rom CRC, video tests in the diag suite even! It's not dead!" Ruling R86: after any fault,
every test that doesn't need the bad part runs and shows its result, and the run goes on to the
suite. A flow audit (eleven dead ends) and the plan `docs/superpowers/plans/2026-12-01-flow-first.md`
(22 tasks) followed; it runs before the D3 plan's Tasks 17-20 (the part colours, `PASS`, the
words on the speaker, the final review), and takes their colour table and the speaker words in.

- **Built:** Task 1 (room: the speaker's round in a bank of its own), 2 (the dead test loops: every
  round re-runs its tests, a good machine waits for a press), 3 (a border colour per test while it
  runs), 4 (bank 1's result in S: the hand-over reads no PIA), 5 (the PIA write table, from the 6520
  data sheet), 6 (a failsafe PIA probe before the RAM test; nothing stored in a bad PIA), 7 (the
  suite's boot writes the PIA failsafe too), 8 (the bad-PIA round in banks of its own, reading no
  PIA; a proved bank 1 goes on: the hand-over's PIA gate gone), 9 (the lines after a bad-PIA
  round: named every round, the PIA last; their screens and keys read no bad PIA; a key goes on
  from a line; it ended the last of the known gaps Task 6 opened: no-RAM select faults, ruling
  F13), P1 (the PIA's probe reads what it keeps there twice before it puts it back: one
  misread can't pass a bad bank 2 any more; deployed, v0.16.14), 11 (POKEY out shows every
  result while its code plays, then the lines; POKEY lost in a round's wait starts the round again
  at once, the last known gap; timer 4 dead keeps the keyboard and the words; deployed,
  v0.16.15), 12 (the words on the console speaker too, so POKEY out still talks: d3's Task 19
  and the gap roadmap's D20, pulled forward; only a keyboard key stops a word now, START and fire
  act between words; the words pinned so the speaker rests in a silence, 22 word banks in place
  of 24; the speaker's round's end in a second bank, room for Tasks 13-15; deployed, v0.16.20),
  13 (each input read only after its chip answers: GTIA out no longer goes on by itself or
  restarts the code on SELECT's noise, a keyboard key goes on and the stick gives SELECT and
  OPTION; POKEY's keyboard and GTIA both bad, a stick left or right goes on; a PIA that lets go
  mid-round is caught at the next frame, and a GTIA lost in the middle of the speaker's beeps at
  the next beep; SELECT and OPTION on a new press only; deployed, v0.16.21), 14 (a key, START,
  fire or the stick held at a round's start: the friendly warning, orange and three pews, row 13
  `HELD:` and which, and that input dropped for the round, so any other goes on; with no RAM
  SELECT and OPTION on a new press only in the lines too, each told by the one read that found
  it; deployed, v0.16.22), 15 (going on by itself, at the next round's door, with bank 1 good: no
  input left that could go on, after the one play of the code; GTIA out, after three; never with
  POKEY out; row 22 `NO KEYS: IT GOES ON BY ITSELF`; the no-RAM timer-4 gap it was to cure has no
  bound that keeps nothing, so by ruling T15-1 its way out is by hand: with bank 1 not proved
  SELECT or stick down starts the whole round again, not the tune alone; no known gap left;
  deployed, v0.16.23), 16 (with RAM every OS chip read 16 times, read k after a wait of k x 2.3
  ms, in the dead test and in test 1 where there is room: a bit that holds a value for a while
  is caught where two quick reads miss it; the dead test's rounds about 3 s longer, test 1 about
  4-7 s; deployed, v0.16.24), 17 (the cartridge's suite reads a key only after its chip
  answers: with POKEY out the keyboard is ignored, S can't skip the RAM test; with GTIA out the
  keyboard and the sticks drive it; with both out a stick, left or right going on; a key or
  button held as the suite starts is shown, `HELD:` on the RAM test's row 21, and skipped; with
  nothing to press each result goes on by itself after three plays, a question goes unanswered
  and the menu runs the tests in order (its fix round: past an unanswered question; the sample
  timed with ANTIC out too; tests 2 and 5's own waits are Task 18's, the known gaps
  `two-alone-final`, `-xl`; deployed, v0.16.25), 18 (every test ends by an input that works,
  the keyboard test by a stick with GTIA out, the joystick and paddle tests by themselves
  with neither START nor a key left; a test whose part is out says `NOT TESTED` with the
  notice; tests 2-6 run with no frame clock, a frame counted by the processor; test 6 asks
  timer 4 too, item 8; test 7 `NOT TESTED` with no picture, and in a bank of its own,
  116: no known gap left; deployed, v0.16.26), 19 (the tapes and disks read a key only after its
  chip answers, skip a key held from the start and say `NOT TESTED` with a part out, where they
  have room: the 16k and 32k+ tapes, `diag-8k-05-sound`, `diag-controls`, the memory test, the
  boot disk but its ROM test's piece; frames counted by the processor with no clock on every
  tape and disk; test 3 a disk piece of its own; deployed, v0.16.27).
  Task 10 was built early, as the POKEY-out plan's P1.
- **On `_diag` then:** v0.16.28 (branch `romloop`, Task PO: each phrase on POKEY, then on the
  console speaker, never both at once), on v0.16.27 (the ROM phase's loop). Task 19 is in both,
  and all of it in v0.16.29 (the three ways, above); `romloop` is merged into `rom-id`.
- **Branch `romloop`:** the ROM phase reads in a loop a page: 59 read banks are three (Mike's
  "It's a lookup table!", for the audio's room; v0.16.27); then Task PO (Mike, 2026-12-18, after
  v0.16.27 on the MiSTer sounded rough: the speaker's copy was mixed on top of POKEY's voice): every
  phrase on POKEY, then again on the speaker; the no-RAM rounds about 9 s longer (Mike's choice),
  the pass's 15 s kept; with POKEY out the speaker alone. 61 banks free. Reports
  `.superpowers/sdd/2026-12-01-flow-first/task-RL-report.md`, `task-PO-report.md` (in that
  worktree). The timed checks the longer rounds moved wait to be re-timed after Mike's listen.
  Then task POG (Mike's ruling F14-2, 2026-12-19; built and committed, not deployed, no bench:
  Mike holds the bench and his testing for his "three ways" rule, every prompt answerable by the
  keyboard, START/fire and the stick): with POKEY out the keyboard is never read, but START, fire
  or the stick left or right goes on from the code's beeps with bank 1 proved; the turns after the
  code still read nothing (for the three-ways design). Report `task-POG-report.md` (that worktree).
- **Next (since v0.16.29; the "For Mike's hands" notes below are as each task shipped: the v0.16.29 test list replaces them, and since the three ways the boot disk's test 1 result no longer waits):** Mike's listen comes with his v0.16.29 test (the words on POKEY,
  then on the speaker; "POKEY out": the speaker alone); the three ways' bench pass re-timed the
  checks that failed (0 fail now), and Task 19's review fixes are its Task 1. Then
  Tasks 20-22: test 1 with the PIA bad,
  the suite's picture and GTIA, done. For Mike's hands (Task 19, the tapes and disks; the
  MiSTer, or his 800 and 800XL by SIO2PC): the 32k+ tape with "GTIA out" on a 400/800 setting:
  the RAM summary goes on by itself (it stopped there), test 3 says `NOT TESTED`; the boot
  disk there: the RAM summary goes on, then test 1's result waits (its piece has no room: the
  coordinator's question); hold START from switching on (32k+ tape, boot disk): three pews and
  orange flashes, `HELD: START` on the RAM test's row 21, and the run goes on to test 1. For Mike's hands (Task 18, the cartridge): on the MiSTer with "POKEY
  out" after the dead test, tests 2 and 5 say `NOT TESTED` with the notice, 3, 4 and 7
  run by START, SELECT and the stick, 6 fails; with "GTIA out" (no picture) the keyboard test
  ends by a joystick pushed up or down; with "VCOUNT stuck" (no picture) tests 2-6 run by sound
  and answer their keys, never `NO FRAME CLOCK`, and test 7 plays the notice. For Mike's hands
  (Task 17, the cartridge on his 800 and 800XL): hold START, then a key, from switching on; the
  dead test goes on by the other, and the suite's RAM test shows `HELD: START` (or `HELD: KEY`)
  on row 21 after three pews and orange flashes, and runs on to the ROM test by itself; a short
  press of START or a key to leave the dead test is not taken for held (it is let go within 2 s).
  For Mike's hands
  (Task 16): the dead test with the RAM good comes up about 2.6 s later on a 400/800 and 3.2 s
  later on an XL/XE (its OS reads); test 1 takes about 4.4 s longer on the cartridge on a
  400/800, 7 s on an XL/XE; a chip found `UNSTABLE` only now and then before should be found
  more often; on the 32k+ tape (`diag-32k-xl-xe`) test 1's screen goes off for a moment at each
  of its 16 reads of the OS (twice before: the OS's self-test part is read where the tape's
  screen is): not a fault. For Mike's hands
  (Task 15): on the MiSTer
  with "GTIA out" and RAM good, the dead test plays its code three times (about a minute) and the
  full diagnostic starts by itself, a key still goes on at once; with START and a key held from
  switch-on, row 22 says `NO KEYS: IT GOES ON BY ITSELF` and it goes on after one round. And the
  one change to what he has tested (ruling T15-1): with no RAM (or bank 1 bad) SELECT or stick
  down while the tune plays starts the whole round again, a second or two dark for the RAM test,
  then the code, not the tune alone; with the RAM good SELECT is as before. Also by design: when
  GTIA's console port fails while the picture still shows (all three console keys held, or the
  port's lines dead), row 22 says `KEY=GO ON  SELECT=TONES  OPTION=FLASH`, and after three plays
  the full diagnostic starts by itself (the review's M4).
  For Mike's hands (Task 14): on the 800 and the 800XL, switch
  on with START held (or a key, or the stick): the orange and the three pews at once, `HELD: START`
  on row 13, and a key (or START) still goes on; the pews on the 800's own speaker and in the
  800XL's TV sound. For Mike's hands (Task 13): on the 800 and the
  800XL, the dead test's row 22 says `ANY KEY=GO ON SELECT=TONES OPTION=FLASH` (a good GTIA
  passes the new console-port check; `KEY=GO ON ...` there would mean a console line rises too
  slowly for it), and START, SELECT, OPTION, fire, the stick and a key still work; on the MiSTer
  with "GTIA out", a key goes on. For Mike's ear (Task 12): the words on the 800's own speaker and
  in the 800XL's TV sound with POKEY good and with "POKEY out" on the MiSTer (the pin stays on
  both: his ruling T12-3).
- **The bench (2026-12-06 to 12-11):** the build and every suite run on a pool of machines
  (`python tools/bench.py --build`: every suite in about 5 minutes, was 73; `--deploy` too to deploy),
  and the MiSTer fault core's GHDL simulation runs there too, many cases at once. See `docs/DEVELOPMENT.md`,
  "The bench".

## Phase 0 of the dead test, more: built (2026-11-28)

**Phase 0 is built.** Every task is done and reviewed, the final whole-branch review is done and its fix wave is in (below), all ten suites pass (457 checks, 0 failed, after the fix wave), and the build is on `_diag`. What is left is Mike's hardware check (below), then the tree's plans.

- **Design:** `docs/superpowers/specs/2026-11-27-deadtest-more-design.md`, the tree design's companion. Mike approved it. Its rule: as much as possible is tested with no RAM on a very sick machine, and every failure is a branch.
- **Plan:** `docs/superpowers/plans/2026-11-27-deadtest-more-phase0.md`.
- **Ledger** (rulings R0-R38, every review, every deferred minor): `.superpowers/sdd/2026-11-27-deadtest-more-phase0/progress.md`, on disk, not in git.
- **Checkpoint:** tag `good-2026-11-28` = ecd864d, the last build Mike called good (Tasks 1, 8, 2, 3, 4, 4b).
- **Since then:** Tasks 5, 5b, 6 and 7 and the final review's fix wave are done; they are on `_diag` but not yet tested on hardware.

| Task | What | State (commits) |
|---|---|---|
| 1 | every wait in the dead test counted: a stuck VCOUNT no longer stops the round | done (e31cd17, a58fb2e) |
| 8 | the hand-over with no OS ROM routine (Mike: "don't use the roms use your own routines"): the suite's own font, PIA set-up and polled clock; the machine told by whether PB0 switches the OS ROM | done (13d9229, 3e81f32, 788907c). **On Mike's 800 with the $E000 chip out it now goes on** |
| 2 | the PIA register-select check (A0 is the PIA's RS1, pin 35; A1 its RS0, pin 36) | done (8e36b15, 3d89ebd) |
| 3 | GTIA's speaker when POKEY is out; POKEY probes a varying bus can't fool | done (bde4e75, 75d8577). **Good on Mike's 800 and 800XL** (the 21:53 build) |
| 4 | test 1: CRC32 only on RAM the RAM test passed (the cartridge, the 32k+ tape) | done (179f05a, eb47580) |
| 4b | the boot disk's results page in its own piece, and the same rule on the boot disk | done (ecd864d) |
| 5 | test 1 reads every ROM twice (UNSTABLE per chip); START, stick 1's fire or stick 2's fire skips the cartridge count, each key on its own; test 3 moves to cartridge bank 2 for room (R27) | done (c5d16c0, 3193bf2, 04948ed); **not yet on hardware**. Task 5b brought XL/XE tapes and disks back to about 7.5 s |
| 5b | tapes and disks: a CRC-8 second read where it fits; the XL/XE $E000 half read only when it's needed | done (834550b, b70334a, b018445); **not yet on hardware**. Test 1 on an XL/XE with BASIC: 8K ROM tape 7.5 s, boot disk 7.3 s (were 14.4 and 14.1) |
| 6 | the serial console: every dead-test line as text out of the SIO port at 9600 baud, read in PuTTY on COM3 (Mike's SIO2PC). Each round: the title, the RAM line, rows 9-14 where there is good RAM (9-15 since D2's detail row), the verdict; with no RAM each ROM line and chip line too. A fault with RAM sends them as its words start (no dark gap of its own) | done (70e0cc5, c3f7bec); **not yet on hardware** (a real 800 or 800XL through the SIO2PC; not the MiSTer) |
| 7 | the review's last carries (a row's console send ends at column 40 whatever its length byte reads; the self-check's time window; stale bank numbers), all ten suites, the deploy, this page | done (89b9dd5, e9f0bb2); **Mike's hardware check is open** |
| final review | the whole branch, four reviewers (the no-RAM dead test, test 1 and the formats, the tools, the docs), then one fix wave | done (c369d6e, and the docs commit after it): see "The final review's fix wave" below |

**What Mike checks on hardware.** Nothing here needs a chip pulled or swapped.

1. **The 800 and the 800XL, the 8 Mbit cartridge:** everything looks and sounds as before: the dead test's screen and words, the pass held about 15 s, then the menu and the tests.
2. **Test 1 on the cartridge:** while `CHECKING CARTRIDGE: BANK n OF 90` counts, START skips the count, and so does the fire button of a stick in port 1 or port 2. The line then reads `DIAG CART  SKIPPED AT BANK n`, the result line `TEST 1 SKIPPED`, and the result is yellow. The menu and the results page (line 8) show `1 ROMS  SKIPPED`. Hold the key for a moment: a very quick tap between two banks can be missed.
3. **The serial console** (a real 800 or 800XL; not the MiSTer). The SIO2PC on COM3, AspeQt closed, PuTTY on COM3 at 9600 baud, 8 data bits, no parity, 1 stop bit, no flow control:
   - **a good machine** prints `DEAD TEST V0.16`, the RAM line (`RAM PASS`), the OS rows, the chips' row (`ANTIC OK  GTIA OK  POKEY OK  PIA OK`), the `INPUT  KEY $--  CONSOL -  STICKS $--` row and the `VCOUNT TOP 130  GTIA FLAG NTSC  TRIES 1` row (155 and PAL on a PAL machine; `TRIES 1` every time since Task V1: before it, VCOUNT's one cycle past the frame's end, 131, cost a try now and then, `TRIES 2`), then `DEAD TEST -- PASS`, in the first seconds;
   - **a fault with RAM** (any fault the machine already has, or the MiSTer fault core later) prints its lines about 6.5 to 11 s after power-on, while the words play, and again every round.
4. **Test 1's time on an XL/XE with BASIC, tape or disk:** about 7.5 s (the 8K ROM tape 7.5 s, the boot disk 7.3 s; they were 14.4 and 14.1 s after Task 5).

5. **Test 3 on the cartridge** (the fix wave): let it fail (press no console key, any key to go on, N to the speaker's question), run it again from the menu and leave with X. The menu's line 3 then shows `-`, not PASS.

The wording question is answered (ruling R38; Mike: 'say "skipped"'): a skipped cartridge count reads `TEST 1 SKIPPED`. After `RAM NOT TESTED` the line stays `TEST 1 PASS` on yellow: the CRC32s ran.

**The final review's fix wave (2026-11-28).** The reports and the fix report are in the ledger's folder (`final-review-A.md` to `-D.md`, `final-fix-report.md`).
- **A dead POKEY with good RAM no longer passes by chance.** Stage A's POKEY check starts with the show bank's own probe (`P_POKEY0`). Before, a real 800's varying bus passed it on half the power-ons (green, the charge). Twelve seeds of the simulator's noise now all give the fault.
- **A test run again and left with X has no result,** where it read PASS (test 3 is the only test with X).
- **`TEST 1 SKIPPED`** (R38), on the result line, the menu and the results page.
- **The suites:** a simulator that dies fails its check, and 13 checks that asked only for things not to be seen each ask for something seen.
- **The docs:** version 0.16 in the guide and the README, "New in 0.16", the CHANGELOG entry, the sources list's phase 0 rows.
- **Not in this wave:** the simulator's PIA start state (ruling R36: the first step of the tree's phase 1), and every deferred minor the triage gives a later plan (`final-review-D.md`'s table: 77 items, each with its plan).

**What `_diag` held then:**
- The 8 Mbit cartridge (`.car` and `.bin`), the boot disk, the 16k system tape and the 32k+ tape are the fix wave's build (built and deployed 2026-11-28 19:51).
- The disk set and the other tapes are Task 5b's (b018445): nothing since changed them.
- To rebuild the checkpoint: `git checkout good-2026-11-28`, then `python tools/build.py`.

**Mike's decisions this phase** (all in the design or the ledger):
- **Separate-load formats:** the 8K/16K tape sets and the disk set ignore test 1's RAM rule ("Power cycle is likely ... just ignore").
- **Skip key:** START or fire.
- **After S:** CRC32 still runs, marked `RAM NOT TESTED`.
- **Serial console:** 9600 baud.
- **MiSTer:** run the cartridge with CPU turbo off. At 2x the dead test's row colours land a line low; that is the core's turbo, not a bug.
- **Reviews:** Opus implementers and reviewers, no Fable (2026-11-27); Fable allowed again since (Mike: "you can start using fable again as needed").

**After Phase 0** (after Mike's hardware check; the final review is done):
- the tree design's phases 1-4, with the branching rule. Phase 1 also carries the PIA select-line check before stage B (R14, R17);
- then the new turns N1-N6, the 16K standalone and the proving extras P1-P3.

**The deferred minors:** all 100 (the ledger's `minor (deferred)` lines and `.superpowers/sdd/final-review-triage.md`) are triaged in `final-review-D.md`: 5 fixed in the fix wave, 18 need nothing, 77 go to a later plan of the gap roadmap (`docs/superpowers/plans/2026-11-29-gap-roadmap.md`), named there.

## Earlier: Mike's MiSTer fault run (2026-11-30)

Mike ran the fault core (Part B build) with the v0.16 cartridge, by its test script, and answered the 17 questions. The findings were reproduced in the simulator on both machines. The reports are on disk, not in git, in `.superpowers/sdd/2026-11-30-mister-findings/`: `REPORT.md` (with its "Revision 2" section), `mike-answers.md`, `xl-mode.md` and `matrix-xl.md` (every fault-core option, 225 runs). The design is `docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`, **Revision 2**: Mike's answers recorded, the fixes FX1-FX13, the part colours. Mike: "yes 1-4 your picks, yes when findings land start building."

- **Which machine:** not known per pick. The core's saved settings say 400/800, RAM 800 16K; the script switched to XL/XE (64K, XE OS rev 3). With a fault on, empty reads are random on a 400/800 and $FF on a 64K XL/XE, and several faults differ by machine. So every fix is checked on both.
- **D3, before v0.16 ships:**
  - **FX1, a dead timer 4 with good RAM:** POKEY BAD with the pass tune; stage A tests timer 4 (R39 reversed, decided).
  - **FX2, a hand-over with bad RAM when the PIA is out:** on a random bus a key, or GTIA out's random START, hands a bad-RAM machine to the suite, even with no RAM at all. One PIA check at `handover`; safe on an XL/XE. Until phase 1, a bad PIA means no key goes on (decided).
  - **FX3, the suite with VCOUNT stuck:** its frame wait never ends. Confirmed on the XL/XE. Built (Task 8): every frame wait counted; a test that times by frames fails with its sound, `NO FRAME CLOCK` where there is a picture; `diag-8k-03-input` and `diag-8k-memtest` have no room and keep the old waits (gap row FX3). Since the flow-first plan's Tasks 18-19 a frame counted by the processor instead, never a fail, on every image (`diag-8k-03-input` too); `diag-8k-memtest`'s sweep keeps its old wait.
  - **FX5, the suite after a dead-test chip fault:** it says ALL PASSED. Wider than first seen (POKEY out, timer 4, the PIA). Built (Task 10): the cartridge's suite runs the quick chip probes again after its RAM test, from a bank of their own; a bad one is named on a line of its own on the menu and the results page (`DEAD TEST         <part> BAD`; up to v0.16.29 in the RAM summary), and a fault at the end with its code; GTIA's probe can't be passed by a GTIA that isn't there; the RAM formats keep what they have (gap rows FX5, FX5-S).
  - **FX6, the fault core's docs:** rows that promise what the default core doesn't do, per machine.
  - **FX7, the with-RAM CRC-8 second pass** (decided: now).
  - **New:** FX8, on an XL/XE a PIA select fault is reported as a bad OS ROM (built, Task 3: stage A checks the PIA before the machine test, and with it bad the OS row says `NOT CHECKED`); FX9, the suite blames the machine and the OS for a PIA fault; FX10, with GTIA out the dead test goes on by itself (a scratch model's result: a MiSTer look first); FX11, a good OS chip called WRONG SET when its partner is out; FX12, PIA A1 with no RAM names the PIA once at most and stops (the docs now, written in Task 11; the cure in phase 1).
  - **Then, in order:** the table data (the closer, the gaps, the pass beep, the notice); the codes, with the signals file and v0.16's sounds kept as named alternates (Mike: "preserve the jingles to put back maybe"); the part colours; `PASS` everywhere; the speech-on-the-speaker experiment build (both outputs).
- **Waiting:** FX4 (display lists that never end) waits on whether a key came before VCOUNT's "freeze"; FX13 (the suite's low-RAM test keeps its state in the RAM it tests) is deferred, unreachable once FX2 is in.
- **Already planned (phase 1):** the PIA proved before it is used as a store, the other chip tests looped after a fault, a good machine looping until a key.
- **Simulator gaps:** built in D3 Task 1: each machine's own empty bus for PIA, POKEY and GTIA out (`--nopia`, `--nopokey`, `--nogtia`), port B's pins by DDRB, a timer 4 dead for a while (`--pokeyt4until`), `--seed` reseeding `--romflaky` and `--floatnoise` too, and `--seeds N` for the sweeps. Still open: ANTIC not there (its fetches).
- **Signals:** one grammar for beeps, tones, colours and words. Decided (Mike said yes to all eleven approvals): the chip marker; groups of four; the notice for "not complete"; `PASS`; red, green and yellow as the status with one more colour per part (Mike: "a distinct additional color per chip"); v0.16's sounds kept as alternates; pictures per fault in the fault core's doc, linked from the guide.

**D3 is built (2026-11-30):** FX1, FX2 (with a PIA that fails late named, and the gate in the show bank only), FX3, FX5, FX7, FX8, FX9, FX11 and FX12's words, plus the whole-D3 review's fixes (a bad PIA is a fault on the tapes and disks too, the long memory test included; a bank 4 `NOT CHECKED` row is "not complete"). FX6 is in the fault core's docs. FX10 (GTIA out going on by itself) waits for Mike's look at the test script's step 14. The plan is `docs/superpowers/plans/2026-11-30-d3-fixes-and-signals.md`; its ledger, with every ruling, is on disk in `.superpowers/sdd/2026-11-30-d3-fixes-and-signals/`.

**The signals, so far (2026-12-01, build 43e99c7, allsuites 801/0):** Tasks 13-16b of the plan are built and reviewed:
- the closer 1.2 s, 1.4 s of quiet after doom, a short high pass beep per bank, and the notice (long, short, long, on a steady yellow border) for "not complete";
- one file, `src/common/signals.txt`, makes the tone tables, the guide's tables (between markers; the build stops if they differ) and the checks' expectations; no two codes share a rhythm except the pairs named on purpose;
- the dead test's codes: the chip marker (two quick blips), counts in fours (POKEY 4+2 long, ANTIC 4+3 long and 1 short, GTIA 4+3 long and 2 short, the PIA 4 long and 1 short), the OS code naming its chip (1 $C000, 2 $D800, 3 $E000, 4 $F000), bank 1 with no RAM one long beep and no short;
- the suite's codes: each fault an item with its own closer, at most four a round; the final result n long beeps for bad bank n; test 1's marker;
- the chirp's ticks, the typing's clicks and the loaders' tones on the console speaker too;
- **v0.16's sounds are kept:** `python tools/build.py --signals v16` (or `--signal NAME=v16` for one: `closer`, `doomgap`, `passbeep`, `notcomplete`, `chipcodes`, `grouping`, `bank1noram`, `final`).

The exact codes are the guide's "The beep code" tables, made from the file. Images with no room keep v0.16's sounds, and `build.py` prints which: `diag-8k-03-input` keeps the chirp for "not complete"; the 8K tapes keep v0.16's codes (the boot disk's RAM8 and ROM pieces did until the three-ways plan's Task 7: only RAM8's own bad load still does); some 8K tapes have no speaker ticks.

**Next: the listening checkpoint (Task 16c), then Tasks 17-20.** Mike listens on the MiSTer with the new cartridge (each also with Chip fault "POKEY out", which leaves the console speaker alone):

| # | Listen for | Set up by |
|---|---|---|
| L1 | the PIA's code (blip-blip, 4 long, 1 short) against bank 4 bit D0 (4 long, 1 short) | "PIA A0 pin at 1"; then "RAM fault: stuck at 0, bank 4, D0" (the suite finds bank 4) |
| L2 | "two passed" (two short high) against the notice (long, short, long) | a good machine's RAM summary; test 1 skipped with START |
| L3 | doom and one long against two longs | "RAM fault: missing, bank 1"; "stuck at 0, bank 2, D0" |
| L4 | bit D4 (four, a gap, one) against D3 and D0 as two items | "stuck at 0, bank 2" at D4, then D3, then D0 |
| L5 | the 1.2 s closer and the 1.4 s quiets: right, or too slow? | any RAM fault |
| L11 | any of v0.16's jingles to put back | L1-L5 |
| L12 | the speaker's new sounds: the chirp's three ticks, the typing's clicks | the suite with "POKEY out"; the boot disk with a cartridge left in |

Then: Task 17, the part colours; 18, `PASS` for `OK`; 19, the words on the console speaker; 20, the final review and Mike's whole list. Task 7 (FX10) waits for Mike's look at the test script's step 14 (`gtia-out.flt` on the 400/800: were the words spoken, or did it go straight on?).

**Saved results (so nothing is run again to know what Mike should see):** on disk, not in git, in `.superpowers/results/` (its `README.md` first): every suite run's summary and every check's PASS line at 43e99c7; one reference run per check item below and per listening item (the screens every 0.5 s, POKEY's notes, the speaker, serial, pictures; `2026-12-01-reference-runs/INDEX.md`); the 225-run fault matrix; the GHDL runs of the fault core's own RTL.

**On the share:** `//nas/share/ATARI800/_diag/diag-cart-8mbit-v0.16.car` (1,048,592 bytes, md5 `a3dc120c...`, the flow-first plan's Task 4) is the current build, and `.bin` beside it for the MaxFlash. Since Task 2's build a good machine's dead test loops (its pass held 15 s each round, the RAM test and the chips again every round) until a key, START or fire, pressed while its results are up: it no longer goes on to the suite by itself. Since Task 3's each test paints the border with its part's colour while it runs (the RAM test darkest red). Since Task 4's the dead test keeps bank 1's RAM result in the processor, so its go-on check reads no PIA, and a pass's words ("dead test pass") keep the border green (they painted POKEY's dark pink, next to the fault red). The old `diag-cart-v0.16.car` there (131,088 bytes, 2026-11-23) is the eliminated 1 Mbit cartridge: not the one to test.

**What Mike checks for D3** (nothing here pulls or swaps a chip; the sounds are now the new codes above):

- **On the MiSTer:** the fault core `Atari800_Faults_20261128b.rbf` with the new `diag-cart-8mbit` cartridge from `_diag`; Machine as he runs it (XL/XE), NTSC, CPU turbo off, Empty reads "Like hardware". Where a row says "each", the same pick again on Machine 400/800 with RAM 800 **48K** (16K shows banks 2 and 3 `NO RAM` first) and OS rev B. One fault at a time, Chip fault None between them. (Since the three ways, v0.16.29, "a key goes on" below reads SPACE, START or a stick's right, with the PIA bad SPACE or START, and row 22 names the ways read: the guide's Keys.)

  | # | Fault | What he should see and hear |
  |---|---|---|
  | M1 | POKEY timer 4 dead | the speaker's screen with a red border, `POKEY      BAD: TIMER 4` under its line (since D2); doom, POKEY's code and the closer on the speaker; never the happy song. START goes on: the suite's menu and results page say `DEAD TEST         POKEY BAD`, the final result red, doom |
  | M2 | POKEY RANDOM+T1 dead | `POKEY BAD`, and since D2 row 15 `POKEY      BAD: RANDOM, TIMER 1` and "pokey random and timer one bad"; a key goes on, and the suite's menu says `DEAD TEST         POKEY BAD` |
  | M3 | PIA A0 pin at 0 | `OS        NOT CHECKED`, `PIA BAD`, "pia bad", never "rom bad"; row 22 `NO GO ON (PIA)`; a key never goes on (the round starts again). Since the flow-first plan's Task 8: banks 2 and 3 `NOT CHECKED (PIA)`, row 22 `ANY KEY=GO ON ...`, and a key in the round's results goes on (the suite's line `FOUND: ? (PIA BAD)`) |
  | M4 | PIA A0 pin at 1 | "pia bad"; a key never goes on; on the XL/XE the OS row says `NOT CHECKED` too (expected: approval 9). Since Task 8: as M3, a key goes on |
  | M5 (each) | PIA out, and `overvolt.flt` | never goes on, with or without a key. On the 400/800 the screen can still flicker (until phase 1); on the 64K XL it is calm. Since Task 8: PIA out with the RAM good goes on at a key (never by itself); `overvolt.flt` never (no bank 1); the rows never flicker (no PIA read) |
  | M6 | VCOUNT stuck at 0, and at 200 | "antic bad"; a key goes on; then no picture: the suite keeps going blind, each test that needs frames fails with its sound, the end is a fault, and keys are still answered (never a hang) |
  | M7 | OS $C000 bit flaky (XL/XE) | `OS XL/XE   UNSTABLE`, "c unstable", with RAM |
  | M8 (400/800) | OS $E000 chip out, with RAM fault "Bank missing, All" | `OS $F000   REV B NTSC      PASS`, not `WRONG SET` (almost always) |
  | M10 | PIA A1 pin at 1 from 30 s | the summary's bank 4 row `NOT CHECKED`, never `NOT FOUND`; test 1 says `NOT CHECKED (PIA)`, never an OS fail (since the loop, the flow-first plan's Task 2: press a key in the dead test's first pass, before 30 s, to reach the suite) |
  | M11 | PIA A1 pin at 0, with "Bank missing, All" | the PIA's line, "pia bad", every round since the loop (the flow-first plan's Task 2; it was once, then the round stopped with one held note) |
  | M12 (each) | PIA A1 pin at 0 from 30 s, and at 1 from 30 s ("two faults went undetected") | with a key in the dead test's first pass (before 30 s; since the loop it no longer hands over by itself): the suite's menu and results page say `DEAD TEST         PIA BAD`, and the final result is red with the PIA's code. Left alone, the loop meets the fault at 30 s in its pass's hold: the screen dark, one note held, no key goes on (the flow-first plan's Task 13 names it) |
  | M13 | (no fault) the kit's README | copy `docs/kit/README.txt` from the fault core repo over `_faultcore\README.txt` on the SD card and its NAS copy, by hand (it also names the build `20261128b`) |
  | M14 | test 7, on a good machine | its bands and colours as before (its five VCOUNT waits are now counted: the match can come a few cycles later) |

- **On his real 800 and 800XL, as they stand:**

  | # | What |
  |---|---|
  | R1 | the cartridge: the pass and the charge, its results held 15 s each round, then the next round (the title for a second while the RAM is tested); a key, START or fire while the results are up goes on to the suite (since the loop, the flow-first plan's Task 2, it no longer goes on by itself at about 17.4 s); the suite's `FOUND:` line right; the RAM summary **`ALL PASSED`**. If it says `GTIA BAD` on a good machine, the suite's new GTIA rule (PF2 alone, from two models, no real chip read yet) is wrong for real chips: tell Claude |
  | R1b | the boot disk: the `FOUND:` line right (never `? (PIA BAD)` on a good machine), `ALL PASSED` |
  | R2 | the SIO2PC on COM3 into PuTTY at 9600, 8N1, no flow control: the dead test's lines arrive (with v0.16's `OK`; `PASS` comes with the signals) |

## Side project: the MiSTer fault core (2026-11-28)

A separate repo, a fork of MiSTer-devel/Atari800_MiSTer, branch `faults`. Public as the **A8 MiSTer Fault Test Core**, <https://github.com/grimmaceil/A8-Mister-Fault-Test-Core> (pushed as `main`, remote `public`; never push to `origin`, which is upstream; v0.10 since 2026-12-31), with the release `.rbf`, the 47 sample `.flt` files and `docs/TEST-SCRIPT.txt`. The diag side's notes: `docs/DEVELOPMENT.md`, "The MiSTer fault core".

- **What it is:** `Atari800_Faults.rbf`, a separately named core with a Faults menu. It injects the dead test's faults, so Mike can test them with no chip pulling:
  - RAM stuck bits;
  - OS chips out;
  - POKEY, PIA, GTIA and ANTIC faults;
  - a flaky cartridge byte.
- **Design:** `docs/faults-design.md`, approved (Mike's answers in section 14).
- **Plan:** `docs/superpowers/plans/2026-11-27-atari800-faults.md`.
- **Ledgers:** `.superpowers/sdd/2026-11-27-atari800-faults/progress.md` (rulings FR1-FR16) and, for Part B, `.superpowers/sdd/2026-11-29-faults-partB/progress.md` (rulings PB1-PB33).
- **State:**
  - **The first plan, Tasks 0-7, done and reviewed:** the toolchain and baseline build, the fault block, the read-source tags, the settings latch, the wiring, the Faults menu page, and the builds compared with the baseline (no negative slack; the same memory blocks and DSPs).
  - **It built** on Quartus Prime Lite 25.1 (ruling FR14), not 17.0.2. The first core, `Atari800_Faults_20261128.rbf`, booted and ran the cartridge on Mike's MiSTer ("the core is passing the tests"); its menu was one row off, which Part B fixed.
  - **Part B** (plan `docs/superpowers/plans/2026-11-29-faults-partB.md` in that repo): fault sets loaded from `.flt` files, 14 more faults, the menu fix. **Tasks 1-8 are done and reviewed.**
  - **On Mike's MiSTer now:** `Atari800_Faults_20261128b.rbf` in `_faultcore` on the SD card, with nine test `.flt` files and `TEST-SCRIPT.txt`; copies on the NAS's `_faultcore`.
  - **Open:** Part B's Task 9, Mike's hardware steps (the test script).
- **Toolchain:** Quartus Prime Lite 25.1std, building from clean copies of the core's sources (that repo's design, section 10.1); GHDL 6.0.0. Quartus 17.0.2 is no longer needed.
- **No blocker.** The builds moved from Quartus 17.0.2 to 25.1 on 2026-11-28.

## Built on branch `rom-id` (local, not pushed)

All of these are reviewed, deployed to `_diag`, and checked in the simulator.
The first two are also confirmed on Mike's real hardware.

| What | Where |
|---|---|
| No-RAM ROM identification on the 8 Mbit cartridge. Each OS region and ANTIC, GTIA, POKEY and the PIA are shown and spoken, with no RAM, stack or zero page. **Confirmed on a real 800 with no RAM** (D/E/F PASS, the four chips pass). | spec `docs/superpowers/specs/2026-11-24-rom-id-design.md`, plan `…/plans/2026-11-24-rom-id.md` |
| The ROM map cartridge (`diag-rommap`). With one RAM board, it shows what every ROM page from $C000 to $FFFF reads. **Run on Mike's 800 and 800XL.** | spec `…/specs/2026-11-26-rommap-cart-design.md` |
| The simulator's 800 ROM-board model (`--sockets`, `--fight`, `--emptyread`), corrected by Mike's readings: the math socket's select covers $C000-$DFFF, and an empty socket varies in every bit. | `tools/sim.py` |
| The machine test: decided by the $F000 chip first, then $C000 (a real 800's empty $C000 varies). | `src/deadtest/romid/` |
| Each turn's line held 3 s after its words. A PIA that can't hold the place gives a silent hold. | `romid/turn.asm`, `rspeak.asm` |
| Every suite runs at once (`tools/allsuites.py`): about 19 min instead of about 2.5 h. | `tools/suitepool.py` |
| Test 1 on the cartridge: a table CRC32 (139 s to 20 s) and a bank counter. | `src/system/t_rom.asm` |
| Test 1 checks the XEGS's whole 32K chip, including Missile Command (CRC32 BDCA01FB). | `t_rom.asm`, `src/common/roms.txt` |
| The cartridge is 8 Mbit only: the `.car` (type 75, for emulators and the MiSTer) and the raw `.bin` (for the MaxFlash). The 128K is no longer made. | `tools/build.py` |
| A 130XE's extended RAM test catches a bad bank 5. | `src/common/xlram.asm` |
| Every Atari 8-bit's ROM sockets as printed on the board, with sources. | `docs/design/atari-rom-sockets.md` |

| The spoken words at 15.7 kHz (one voice), with no clicks: each word ramps in and out from silence. They're packed into 26 banks (was 32); 13 banks are free (the serial console's bank took one). A preview is in `build/words-preview.wav`. | `src/deadtest/speak.asm`, `wordbank.asm`, `tools/mkwords.py` |
| The dead test's pass is held for 15 s in all, from the results first showing to the hand-over, with the dark time while the words play counted in (about 13.7 s visible). A good machine reaches the RAM test about 17 s after power-on. | `src/deadtest/show.asm` (`T_PASSH`) |

**At the break (2026-11-27):** everything above is built and reviewed, and the image on `_diag` (10:35) is the final one. Mike should check on the 800:
- for any tick at the 25 places where a word crosses from one bank to the next (none is expected: the timing was measured even);
- the 8 Mbit `.car` on the MiSTer (type 75).

## Next: the dead test as a diagnostic tree

Design: `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md`.

**Added 2026-11-27 (Mike's new scope):** `docs/superpowers/specs/2026-11-27-deadtest-more-design.md`,
the tree design's companion. Mike approved it, and it is in work: its phase 0 is built (above).
- As much as possible is tested with no RAM on a very sick machine. Every failure is a branch: a
  check that can't run says `NOT TESTED`, and every wait is counted.
- 26 new checks from the schematics research.
- Test 1 reads every ROM twice, and START or fire skips its cartridge count.
- The serial console: every line as text out of the SIO port, read in PuTTY on a PC.
- Phase 0 (six small changes to today's code) comes before the tree's phases. The new turns N1-N6
  follow them, and the proving extras P1-P3 come last.

**What it does:**
- **One loop in every case:** the dead test runs the same no-RAM loop on every machine. A good machine loops until a fresh key goes on to the full diag.
- **Reading the ROM:** read in 2K chunks with CRC-16 chains, and every chunk read twice for steadiness (CRC-8). UNSTABLE is a chip fault.
- **Placing the chips:** the board rules say which chip is in which socket, using the board's own labels.
- **Findings:** each finding says what to check, easiest and visual first. It is spoken as keywords ending in "R T F M". Its page ends `RTFM <section>`, and the user guide has one section per finding, citing the manuals.
- **Everything without RAM.** No flow state is kept in a chip under test.

**Phases** (each deploys for Mike to test on hardware before the next):
1. The loop for every case, on today's lines. A good machine loops until a fresh press. This phase also removes the PIA-held flow state, fixes stuck SELECT, and stops a machine with no PIA from handing over.
   It also checks the PIA's select lines (A0 and A1) before stage B keeps anything in the PIA. Stage B doesn't store its results in a PIA that fails that check, and the sticks aren't read with the PIA bad. Phase 0 left this open: an A1 fault from power-on shows with no RAM as RAM faults, and the PIA is named once at most before the round stops (D3's FX12: once where the empty bus reads anything, never where it holds the last address byte); with RAM, as a dark screen with one note (ruling R17).
   It gives the no-RAM lines the plain show (timed by a counted loop, not POKEY). Phase 0 left this open too: with POKEY out and no RAM, the speaker plays the RAM code round after round and the lines never come.
   The loop is built (the flow-first plan's Task 2, `docs/superpowers/plans/2026-12-01-flow-first.md`, which takes the rest of this phase in its Tasks 3-15): every round runs the RAM test, stage A where a page passed (F3: its CRC screen kept) and the chips, then the next round; a good machine holds its pass 15 s each round and loops until a fresh key, START or fire; with A1 broken from power-on and no RAM the PIA is named every round where the empty bus varies or reads $FF. Task 3 paints each test's part colour on the border while it runs. Task 4 keeps bank 1's RAM result in the CPU's stack pointer S (banks 2 and 3 in the PIA for now), so the go-on gate (`RAMOK`: S is 0) reads no PIA; with it, A1 broken from power-on with no RAM names the PIA every round on every empty bus the simulator models (where the bus holds the last byte read, the round had stopped at its first screen).
2. The CRC-8 double read on today's lines: a region that isn't steady says UNSTABLE, never PASS.
3. CRC-16 chains and the new ROM lines. A Python model of the state plan comes first. Then the 400/800 chip lines with the board rules, and the XL/XE rows. The old chains are removed.
4. The tree: findings, the sockets screen, the spoken keywords plus "R T F M", the pass page, and the guide chapter with its sources.
5. The 16K standalone: the same findings on screen, no speech, the full 2K double read.
6. Later turns: the self-test row, address-line tables, an inputs turn, a life sign, and two-voice words if there's room.

**Mike's answers (2026-11-27), now in the design, which has no open questions:**
1. The words stay one voice, 4-bit, at 15.7 kHz.
2. A dead PIA doesn't block anything. A fresh key still goes on to the tests as far as they can run, and the tree reports the PIA ("go on as much as possible, use the tree").
3. An XL/XE's four ROM lines are on one screen, read once.
4. The pass is held 15 s in all. In the tree build that holds for the pass page every round, and a fresh press still goes on at once.

**Then:**
- **The final whole-branch review:** done for phase 0 (above), with the triage of `.superpowers/sdd/final-review-triage.md`.
- **The release:**
  - the version is 0.16; README "New in 0.16" and the CHANGELOG entry are written (the fix wave) and grow with each phase;
  - the guide's pictures remade so all show `V0.16`: done (the three-ways
    plan's Task 9, at v0.16.28's screens with the three ways' rows) for
    every one the simulator can take; `av-02-gtia` stays version 0.9's
    (its moving sprites);
  - `git rm` the two old 128K cart files, and `git add` the 8 Mbit `.car`;
  - the GitHub About text.

## Later (Mike's ideas)

From Mike's roadmap notes (`Downloads/A8-Atari-Diag-Suite-Roadmap.md`) and this session:
- Loopback dongles for SIO and the joystick ports.
- A burn-in mode.
- Idle stuck-bit checks.
- Extended-RAM banks for XE and U1MB.
- More video screens (test 7 is Mike's to test).
- More tests that run with no RAM and no stack: the dead-test style.
- Mike's own voice recordings for words. `mkwords.py` takes a WAV per word.
