# Three ways: every prompt answered by the keyboard, a console key and the stick (ruling R-3W)

Mike, 2026-12-19: "Every prompt will need 3 options, that ensures we can get more
diagnostics. This is for the deadtest and the diag suite. We do this on the diag menu
for sure as well." And: "Only map one key, one console key and one joy for each
function. Joy can even take an extra step where needed but probably not needed."
"No, joystick only. Joystick is common and other controllers would be silly."
No room: "make room: split pieces / move code". Tape ends: "retest by all three".
"Hold your suite and my testing until this is incorporated."

Source of the facts: `.superpowers/sdd/2026-12-01-flow-first/three-ways-inventory.md`
(every control and prompt as built at v0.16.28, IDs D1-D10 for the dead test, S1-S17
for the suite, room per image).

## The rule

Each function a prompt offers is answered by exactly three inputs, one per chip:
one keyboard key (POKEY), one console key (GTIA), one stick direction on either port (the PIA).
Each is read only once its chip answers (the dead test's per-frame probes
`P_POKEYQ`, `P_GTIA`, `P_PIAF`; the suite's `INOK` bits 0, 1, 2). No other input
acts on a prompt: not "any key", not fire, not the paddles.

## Added 2026-12-19 (Mike, later the same day)

"The dead test needs to hand off to the diag suite the input status and the diag able to
ignore bad inputs as part of the goal. I'm not opposed to both joy 1 and 2 ... Joy 1 could
be worn out, but reading both increases the chance of an issue. Reading joy 2 seems like a
good compromise. Hopefully we can go to diag suite with any of the chips out except bank 1
ram of course. ... The test bench should try each of the 3 input chips missing then the
input ignored. Even up to two can be ignored. ... some chips are critical and the machine
would never run, in such case don't bother to test, test for stuck input only, check stuck
input on all."

- **The hand-off.** The dead test passes its input status to the suite in bank 1's page
  (proved RAM, F5): per group (keyboard, console, stick 1, stick 2) trusted or not, held or
  not. The suite starts from it (`INOK`), ANDed with its own boot probe, and never reads an
  input the dead test found bad or held. Tapes and disks have no dead test before them: each
  tape's start (and a further part's) and the boot disk's start run the same input test
  (the chips' probes, the held sample of every input, both sticks per port) and fill the same
  status (Mike: "disk and cassette could employ a similar test at the beginning of each tape
  and the start of the disk version").
- **Both sticks, each on its own.** A prompt's stick way is either port's direction; each port
  has its own held check, so a worn or held stick 1 is dropped alone and stick 2 still answers
  (and the reverse). Fire stays off prompts.
- **On to the suite with any chip out but bank 1 RAM.** POKEY out (F14-2, built), GTIA out,
  the PIA out, ANTIC out (no picture): with bank 1 proved the dead test always has a way on
  (an input left, or by itself, F1/F6), and the suite runs what it can (`NOT TESTED (PART)`).
- **The bench's matrix.** Each input chip out alone, and every pair, with that chip's inputs
  ignored and the rest answering every prompt; a held input on every input (each key,
  START, SELECT, OPTION, fire 1, fire 2, each direction of both sticks) in every format.
  Combinations where the machine can never run (from the fault scout:
  `docs/superpowers/specs/2026-12-19-fault-core-scout.md`) are left out; for them only the
  held inputs are checked.
- **Later (a plan of its own, after this one):** on the cartridge the suite speaks with the
  dead test's words, so it works with display faults: the menu's lines by their numbers
  (words for 8 and 9 added), test 1's CRC32 results with the ROM phase's phrases, the long
  memory test's result with the dead test's pass and fault phrases.
- **The fault core** gets the scout's faults only after Mike reviews the list.

## The mapping (one table for the dead test, the suite and the menu)

| Function | Key | Console | Stick (1 or 2) |
|---|---|---|---|
| go on: a hold, a result, the next test, back to the menu, run the menu's line, test 3's "one dead" | SPACE | START | right |
| yes | Y | START | right |
| no | N | SELECT | down |
| tones (suite) / the code again (dead test) / the next round (dead test, bank 1 not proved; the ROM turns) | T | SELECT | down |
| flash (suite) / screen off while held (dead test) | F | OPTION | up |
| retest, at an end (nothing to go on to) | R | START | right |
| menu down / up | (a digit runs its line) | SELECT / OPTION | down / up |
| skip (the RAM test's S; test 1's count; test 5's open-input check; test 3's X) | S (X in test 3) | SELECT | left |

- Fire acts on no prompt (one joy per function; the joy is a direction so a GTIA
  fault leaves the PIA's way). Fire is still tested (test 4) and sampled as held.
- Either stick answers; each port has its own held check (a worn or held one is dropped alone).
- Left and right are joystick directions only (Mike: joystick only); the paddle
  triggers sharing those lines are not considered.

## Where three can't be (inherent, documented, checked)

- The input under test: test 2 (the keyboard) ends by START or right; test 3 (the
  console keys) goes on by SPACE or right, skips by X or left; test 4 (stick 1, fire,
  every port) ends by SPACE or START (and its 4 s no-input end); test 5 (paddles in
  the ports) ends by SPACE or START.
- Words playing: a key without SHIFT stops a word (C7); START and right act at the
  phrase's end (F2, PO). Words are not prompts.
- No RAM (bank 1 not proved): nothing goes on (R31); the next round and screen off
  only, by their three ways.
- POKEY out: the keyboard is never read (F14-2); START and right go on. POKEY out with bank 1 not
  proved: the round loops by itself and reads nothing (F14).

- One screen has four functions for three console keys: the 8K RAM tape's stage 1 summary on a
  16K+ machine (go on, tones, flash, retest): retest takes R, OPTION and left; flash there takes
  F and up only.
- A short tap (0.5 s) must be taken at every prompt, as a held press is; one exception: with bank 1
  not proved the speaker's round's beeps have no look (no RAM for a latch), so a press there must
  last to the beep's end (1.4 s at most).

- The 8K standalone dead test (one 8K image, no bank to move to): its stick is gated by a read-only
  probe (no PIA write over its store), its keyboard by P_POKEYQ alone (P_TIMER2 would restart the
  tune's own timers every frame and needs ~90 B of its 30), and its row 22 is one fixed line naming its functions'
  ways (it has no go-on).

- The boot sectors' own loader and the disk set's two-program boot run before any piece can test
  the inputs: they read SPACE, START and right raw (a floating console bus can only lose a way or
  retry a sector by itself, never load wrongly).

- Hint rows: the dead test's rows name only the ways read now (they are its only word on what is
  dropped); the suite's rows name each function's three ways, and its HELD row names what is dropped.
- Fire acts on no prompt: a held fire is named on the HELD row but drops no console key; test 4
  always reads the triggers.
- With bank 1 proved and no go-on way left (POKEY out included), the dead test goes on to the suite
  by itself after one play (F1).
- A free stick is a way left (ruling T4-1): with the keyboard and the console keys dropped and the
  PIA good, F1 waits for a stick's right, a joystick plugged in or not.
- Two of the dead test's results pages keep one fixed pick of rows (ruling T4-7): the bad-PIA
  round's (its stick is never read, its console keys depend on GTIA) and a bank 2 or 3 page with
  bank 1 not proved (nothing goes on there).
- Every wait for release is bounded (rulings T9b-1 and FW-1, 2026-12-21): an input still down about
  8 s after its press was taken is stuck, or its chip went after the start test: the friendly
  warning plays, and only the group that is down (a stick: its own port) is dropped and named on
  the HELD row. (The start test's own wait for release stays 2 s: T2b-3.) All three console keys down, and a stick's left with its right or up with
  its down, are never a press (a chip gone, not a hand). The loaders' retry waits for no release:
  a SPACE stuck down tries again by itself.

## Room

Every image that today reads raw (NOINOK) or has no room gets the gates and the
mapping by moving code, never by dropping a test:
- the cartridge's long memory test: a bank of its own more (banks are free);
- the 8K tapes (diag-8k-01-ram, -02-rom, -03-input, -04-ports, -06-video,
  diag-8k-memtest) and their disk-set copies: a further load part where 8K won't hold
  it (as diag-8k-01-ram's part 2);
- the boot disk: RAM8's code into a piece with room; test 1's result into CONSOLE
  (Task 19's option (a)); the page-7 loader's retry by moving bytes out of page 7;
- the 8K standalone dead test: its T/F/SELECT/OPTION/up/down with gates; its md5 pin
  re-based (STD_MASKED) on purpose.

## The hint rows

Each prompt names its three ways in at most two rows of 40 columns, using the suite's own
font's arrow glyphs for the stick where it has them (else `<` `>` `^` `v`); e.g. row 22
`SPACE/START/> = GO ON` and row 23 `T/SELECT/v=TONES  F/OPTION/^=FLASH` (Mike rules the
wording).
