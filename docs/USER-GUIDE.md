# A8 Atari Diag Suite: User Guide

By **Michael Grimm**, written with Claude (Anthropic's AI). Free to use,
copy, change and share under the [MIT license](../LICENSE); please keep
the credit when you pass it on.

Version 0.16. Every file has its version in its name
(`diag-disk-v0.16.N.atr`), and every screen at the right of its title bar
(`V0.16.N`). N is the build number: it goes up by one with every test
build of 0.16, so the newest file has the highest. If the two don't
match, the file is an older one. (A title too long to leave room, as on
some of the 16K tapes' screens, shows no version.) This guide leaves the
`-v0.16.N` out of the names. (The pictures here show `V0.16.28`: they
were made while v0.16.29 was built, before its deploy raised the number,
with the three ways' rows. One, the video test's first page, is older.)

These programs test any Atari 8-bit computer: the 400, 800, 1200XL, 600XL,
800XL, 65XE, 800XE, 130XE and XE Game System. They report by colour and
beeps first, and with text once the screen itself has been checked, so
they still help when the picture is bad. No programming is needed. There
are four ways to run them, all with the same screens and colours, and the
same beeps but where an image has no room for the newer sounds (see [The
beep code](#the-beep-code)).
**The cartridge is the best test:** it runs from its own ROM, so it needs
the least RAM and nothing loads: plug it in and go. It takes an 8 Mbit
MaxFlash flash cartridge (Atarimax), which you may
have already. The disks and the cassettes are the free ways (and the way
in when the cartridge port is bad); of those, start with the boot disk:

| Way | File | Needs | What it is |
|---|---|---|---|
| **The cartridge** | `carts/diag-cart-8mbit.bin` (for the 8 Mbit MaxFlash's flasher) and `carts/diag-cart-8mbit.car` (for emulators and the MiSTer) | 8K; an 8 Mbit MaxFlash cartridge | the best test: every test on one menu, run from its own ROM: nothing to load, so it works when the RAM is too sick to load a program. See [From the cartridge](#from-the-cartridge) |
| **The boot disk** | `disks/diag-disk.atr` | 8K; a disk drive or an SIO adapter (SIO2PC, SIO2SD, FujiNet); no DOS | the most convenient free way: every test on one menu, each loaded from the disk as you pick it. See [From the boot disk](#from-the-boot-disk) |
| **The disk set** | `disk-set/diag-8k-*.atr` | 8K; a disk drive or an SIO adapter | the 8k tapes as disks, one test to a disk, no menu: for a machine the boot disk can't get far on. See [The disk set](#the-disk-set) |
| **Cassettes** | `cassettes/*.cas` | a cassette recorder, or a PC playing the tape | no disk drive needed: a tape still loads where a disk won't boot. See [Cassettes](#cassettes) |

With a disk or a tape, take any cartridge out, BASIC too: the RAM under
it can't be tested while it's in, and out, it can't be the cause of a
fault. Check a BASIC cartridge on its own with BASCRC, from its own disk
or tape (see [BASCRC](#bascrc-the-basic-check-on-its-own)). The ROM test
still reads a cartridge left in (see [BASIC cartridges](#basic-cartridges)).

## Contents

1. [Keys](#keys)
2. [Starting up: the boot disk, the cartridge and its dead test, its log on a PC, a key or button held down](#starting-up)
3. [Every test, and where to find it](#every-test-and-where-to-find-it)
4. [Reading the results: the screen, colours, beeps, items, where to read more](#reading-the-results)
5. [The tests, screen by screen](#the-tests-screen-by-screen)
6. [When something fails, and the ROM map](#when-something-fails)
7. [Other ways to run it: the disk set and cassettes](#other-ways-to-run-it)
8. [Questions](#questions)

## Keys

Every prompt in the diagnostic takes each of its functions three ways: one
keyboard key (POKEY), one console key (GTIA) and one stick direction, on
either stick (the PIA). So a dead chip never traps you: the other two still
answer. Nothing else acts on a prompt: not "any key", not fire, not the
paddles. Every format takes them the same way: the cartridge, its dead
test on its results and on its lines one at a time (see [The keys on a
fault](#the-dead-test)), the boot disk, the disk set and every tape; and
the 8K standalone dead test for its two functions, the code again and
the screen off (it has nothing to go on to). One table for all of them:

| Function | Key | Console | Stick (1 or 2) |
|---|---|---|---|
| go on: a hold, a result, the next test, back to the menu, run the menu's line, test 3's "one dead" | SPACE | START | right |
| yes | Y | START | right |
| no | N | SELECT | down |
| the tones again (the beep code or the pass tune); in the dead test the code again, and with bank 1 not proved (and on its lines with no RAM) the next round | T | SELECT | down |
| full-screen flashes on and off (easier to see when the picture is garbled); in the dead test the screen off while held | F | OPTION | up |
| re-test, at an end with nothing to go on to (the last screen of a tape without a menu, the RAM tapes' summary, the memory test's summary) | R | START | right |
| menu down / up | (a number key runs its line) | SELECT / OPTION | down / up |
| skip (the RAM test, test 1's count of the cartridge's banks, test 5's open-input check; test 3) | S (X in test 3) | SELECT | left |

Fire acts on no prompt: it is still tested (test 4), and looked at as
held at the start: a fire button held is warned of and named (`HELD:
FIRE`) and costs you no other key (since v0.16.29;
before, START, SELECT and OPTION were ignored with it); the joystick test
fails it as stuck.

**Let go of a key once it has acted.** After a press is taken the
diagnostic waits for the key, console key or stick to be let go before it
shows the next screen. It waits about eight seconds at most (five with
the screen off; since v0.16.29; before, for ever, so a key
that stuck, or a chip that died, in the middle of a run stopped
everything). An input still down then is taken for stuck: you get the
same friendly warning as at the start (the screen orange, three "pew"
beeps), and only what is down is ignored from then on (the keyboard; the
console keys; the stick in that port), the other ways still answer, and
the RAM test's row 21 names it (`HELD: KEY`, `HELD: SELECT`, `HELD: STK1`)
the next time that screen shows. The tests of those inputs (2, 3 and 4)
still run, and find the stuck one. Switch off and on to have everything
read afresh. Two things no real hand does are
never a press at all: START, SELECT and OPTION all down together, and a
stick's left with its right or up with its down (that is a chip that
stopped answering, not a press).

Each screen's bottom rows name its three ways, the
stick's as an arrow (for example `SPACE/START/→=GO ON` and
`T/SELECT/↓=TONES  F/OPTION/↑=FLASH`). The dead test's rows name only the
ways it reads right now: a chip that doesn't answer, or an input held at
the round's start, leaves its names out.

Where three ways can't be:
- **the input under test**: the keyboard test (2) ends by START or right;
  the console key test (3) goes on by SPACE or right and is skipped by X
  or left; the joystick test (4: every direction and fire) ends by SPACE
  or START, and the paddle test (5) by SPACE or START;
- **one screen with four functions** (the 8K RAM tape's first summary on a
  machine with 16K or more: go on, tones, flash and re-test): re-test
  there is R, OPTION or left, and the flashes F or up
  (`SPACE/START/→=GO ON  R/OPTION/←=RETEST`, `T/SELECT/↓=TONES  F/↑=FLASH`);
- **the dead test's words** (the 8 Mbit cartridge): a key without SHIFT
  stops a word (SPACE, with the RAM good, goes on with it); START and a
  stick's right don't stop one, and act once it has ended. Words aren't
  prompts;
- **no RAM** (the dead test with bank 1 not proved): nothing goes on, so
  there is no go-on way; the next round and the screen off take their
  three. There the code's beeps on the console speaker (a POKEY timer
  bad) can't keep a tap: hold the press to the end of a beep (1.4 s at
  most);
- **POKEY out**: the keyboard is never read; START and a stick's right go
  on (bank 1 proved; with neither left, START held or GTIA out and no
  stick to read, the dead test goes on by itself after one play, since
  v0.16.29). With bank 1 not proved as well, the round loops by
  itself and reads nothing;
- **the 8K standalone dead test**: its row 22 is one fixed line,
  `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`, whatever answers (8K has no room
  for a row for each set of ways); its sticks are trusted by a lighter
  check than the cartridge's (the PIA's control register read back), its
  keyboard by POKEY's status alone;
- **the boot disk's first load and the disk set's two-program disks**
  (sound, memory test): they run before anything has asked the chips, so
  they read SPACE, START and right as they are (a chip that's out can
  only lose its way there, or retry a sector by itself, never load
  wrongly).

S, SELECT or a stick's left skips the RAM test on the boot disk, the
cartridge and the 32k+ tape while it runs (`S/SELECT/←=SKIP` on its
bottom row; line 0 then shows `SKIPPED`). S also counts as a tap any time
from switching on; held down through the start it is a key held and
ignored (see [A key or button held down](#a-key-or-button-held-down)). S,
SELECT or left skips the cartridge's count of its own banks in test 1
(`S/SELECT/← SKIPS THIS CHECK`: see [From the
cartridge](#from-the-cartridge)); each of the three skips on its own
once it was seen up as the count began, so one held or stuck keeps no
other from skipping. The memory test stops after its pass on SPACE,
START or right.

**A short tap counts** as a prompt shows, and while its sound plays: a
tap of any of the three ways inside a beep code's notes and gaps, the
console speaker's tone in test 3 or a "hello" in test 6 is kept and taken
at the next pause.

**The sticks**: a direction counts as a new press only: a stick held down,
or a stuck one, counts once and never holds anything up (see [A key or
button held down](#a-key-or-button-held-down)). Each port is looked at by
itself: a stick found held or worn as the program starts is dropped
alone, and the one in the other port is still read (so with a worn stick
in port 1, plug a good one into port 2). Left and right are the stick's:
a paddle's button, on the same lines, is not considered.

**Nothing moves on by itself**, with one exception: the RAM summary where
the ROM test comes next (the boot disk, the cartridge and the 32k+ tape).
It plays its code three times, about half a minute, then goes on (its row
22 says so), so a machine left alone runs on to the ROM test. SPACE,
START or right goes on at once; T, SELECT, down, F, OPTION or up stops
the count, and then it waits. Every question
waits too, with a purple border, and a test that asks about a sound keeps
playing it until you answer.

**A key counts only when its chip answers** (every format: the
cartridge; the tapes and disks since version 0.16.27, the last of them
since v0.16.29, below). As the suite
starts it asks each chip once: the keyboard is read only if POKEY answers
(its keyboard status and a timer: a POKEY with only its timer 4 dead
still counts; a tape or disk asks the same since the three ways' work:
loading through POKEY proves its serial port, not its keyboard), START,
SELECT and OPTION only if GTIA's console port answers, the sticks only if
the PIA does, each port then by itself. A chip that doesn't answer reads
as random presses or a key held for ever, so its keys are left alone, and
the other two ways of every function answer:
- with POKEY out the keyboard is ignored: S can't skip the RAM test
  (SELECT or left still can);
- with GTIA out there is no picture (GTIA makes the video signal), as with
  ANTIC out: no menu, the tests run in order, test 7 says `NOT TESTED
  (GTIA)`, and the keyboard and the sticks drive it;
- a key or button held down as the suite starts is shown and skipped
  (see [A key or button held down](#a-key-or-button-held-down));
- with nothing left to press, each result plays its sound three times and
  goes on by itself, a question goes unanswered (its test has no result,
  `-`, as if you had pressed X, or, with an item it already found bad,
  that fail) and the next test follows, and the menu runs the tests in
  order;
- a test with nothing left to end it goes on by itself after about four
  seconds;
- a test whose own part is out doesn't run: its line says `TEST n NOT
  TESTED (PART)`, with the notice (yellow): tests 2 and 5 with POKEY out
  (`POKEY`), 3 with GTIA's console port out (`GTIA`), 4 with the PIA bad
  (`PIA`), 7 with no picture (`GTIA`, or `NO PICTURE` with ANTIC out).
  The menu and the results page say the same. A key or button held at
  the start isn't a part out: that test runs and finds it.
The cartridge's chip check before the RAM summary asks again, and drops
the keys of a chip it finds bad from then on (with no picture GTIA's
console port not answering is GTIA BAD); the memory test stops reading
the keyboard once POKEY stops answering (so a POKEY lost in a pass
doesn't stop it). The cartridge's memory test reads only the keys the
cartridge trusted when it was started (a key or stick the dead test found
held or bad stays ignored there), and back at the menu the same ones are
still ignored. Every program does this since v0.16.29.
Up to v0.16.28 six of the 8k tapes and their disks had no room for it
(`diag-8k-01-ram`, `diag-8k-02-rom`, `diag-8k-03-input`,
`diag-8k-04-ports`, `diag-8k-06-video` and `diag-8k-memtest`) and read
their keys as in version 0.16.26: any key went on, fire was START, a
stick's down and up were SELECT and OPTION, and a 400/800 with GTIA out
read START held there, so the screen waited. Each of them now loads in
two parts to make the room (see [Cassettes](#cassettes)). The boot disk
had one such part too: every screen of it takes the three ways, on an 8K
machine too, and a key or button held from switch-on never stops it (up
to v0.16.28 it stopped for good at test 1's result).

## Starting up

### From the boot disk

`disks/diag-disk.atr` is a disk image you boot, on any Atari with 8K or
more; it needs no DOS. Mount it as D1: on an SIO adapter (AspeQt,
RespeQt, SIO2SD, FujiNet), or write it to a single-density disk (90K,
which every drive reads: 810, 1050, XF551) with a PC tool or a disk
copier. Take any cartridge out, BASIC too (see
[BASIC cartridges](#basic-cartridges)). You don't need to hold OPTION on
an XL/XE. Switch on with it in drive 1:

1. The RAM test starts at once. Its summary plays its code three times
   and goes on by itself (SPACE, START or a stick's right goes on at
   once; T, SELECT, down, F, OPTION or up stops the count).
2. The ROM test loads and runs; then its result loads (`LOADING...` on
   row 23 under the test's page, a few seconds more: the result's keys
   are in the part that has test 3) and waits.
3. The menu:

![Boot disk menu](img/disk-01-menu.png)

1. `0 RAM`: the RAM test again; its summary comes back to the menu (by
   itself after three codes, or at SPACE, START or right). The other tests keep their
   results. Its line says `PASS`, `FAIL`, `SKIPPED` (S) or `CART IN WAY`
   (see [A cartridge in the way](#a-cartridge-in-the-way)).
2. Tests 1 to 7.
3. `8`: the results and the final code.
4. `9 LONG RAM TEST`: the memory test, pass after pass until SPACE, START or right. It
   needs 16K (on less, the line says `NEEDS 16K`). SPACE, START or right
   at its end goes back to the menu, through the start-up without the RAM
   test (line 0 shows `SKIPPED`); the other results are gone, as on the
   cartridge.
5. The keys: SPACE, START or a stick's right runs the highlighted line,
   SELECT or down and OPTION or up move it, 0-9 run a line directly.
   After a test the next line is highlighted (here test 2, after the
   start-up's RAM and ROM tests), so START, START... runs them all.

Each test loads from the disk when you pick it, and the menu loads again
after it: a few seconds each on an 810 or 1050, with `LOADING...` on row
23 meanwhile.

- **The RAM test** tests the RAM it runs in too, page by page, as the
  memory test does. With 16K or more it is one part, the 16k RAM tape's
  program, summary and all (the RAM under an XL/XE's OS and a 130XE's
  banks included). Under 16K (only ever a 400 or 800) it is a smaller one
  in two parts: the test, then its summary, which loads after it
  (`LOADING...`, a few seconds; since v0.16.29: one part
  had no room to ask the chips and read the three ways). Its results have
  an `OWN RAM $0800-$1BFF` line; a fault there beeps as bank 1. It starts
  with the same input test as every other start (see [A key or button
  held down](#a-key-or-button-held-down)), `HELD:` on row 21, and S,
  SELECT or a stick's left skips it while it runs.
- **The "hello"** (POKEY item 7) needs 16K; with less it is left out.
- **A disk error** (a bad sector, the drive door open): red border, a low
  tone (on the console speaker too, a little higher: see [The beep
  code](#the-beep-code)) and `DISK ERROR. SPACE/START/→=AGAIN` on row
  23. SPACE, START or a stick's right reads it again (either port's
  stick; each only while its chip answers and unless it was held at
  switch-on; fire and the other keys do nothing, since
  v0.16.29). With none of the three left (all held, or their chips
  out) it reads the sector again by itself within about 4 seconds (5 on
  a PAL machine). A SPACE that is down already (stuck since the disk
  started) reads it again at once, over and over until it reads: before
  v0.16.29 the error waited for SPACE to be let go first,
  for ever.
  Before the RAM test has started (the first part's load) nothing has
  been asked yet and the three are read as they are.

The title bar says `DIAG-DISK`, and the ROM test's self-check line `DIAG
DISK`.

### From the cartridge

`carts/diag-cart-8mbit.bin` is the cartridge: a raw 1 MB image for an
8 Mbit MaxFlash flash cartridge (see [On an 8 Mbit
MaxFlash](#on-an-8-mbit-maxflash) for writing it).
`carts/diag-cart-8mbit.car` is the same cartridge as a `.car` file (type
75, the same 1 MB after a 16-byte header): the one to load in an emulator
or on the MiSTer; the MaxFlash's flasher takes the `.bin`. On the
MiSTer, run it with the core's CPU turbo off (1x). The dead test times
each row's colour to the scan line, and at 2x the colours land one line
below their text (seen on the Atari800 core as a 130XE, 2026-11-27). Its
POKEY checks still pass at 2x and 4x: each counts its wait for POKEY with
room for a CPU up to four times as fast. At 8x that is too close to
call, and at 16x they fail: a good POKEY is then taken for out, and
the dead test with POKEY out goes on to the tests only by START or a
stick's right (by itself only with no way left), so a good machine can
loop in the POKEY-out screens (its beeps
higher and shorter by the turbo's factor) until START or a stick's right
is pressed while the code beeps. Turn the turbo off (1x) for the dead
test. The image for
the smaller 1 Mbit (128K) MaxFlash is no longer made: the cartridge is
8 Mbit only. The cartridge holds only
the diag tests, with no Maxflash menu in front. The tests run from the
cartridge itself, not from RAM, so it works on any Atari, an 8K 400
included, and on a machine whose RAM is too sick to load a program.
Switch on with it in:

1. The dead test runs first, with no RAM needed (see [The
   dead test](#the-dead-test)). On a good machine it shows `DEAD TEST --
   PASS` and holds its results for 15 s, then tests again, round after
   round, until you press SPACE, START or a stick's right (a round is about 20 s,
   21 s on an XL/XE); on a fault it says what is wrong, round after
   round too.
2. The RAM test starts (green border and a chirp, then darkest red, the
   RAM's crumb, while it tests: see [The crumbs](#the-crumbs)) and ends
   on the RAM summary, which plays its code three times
   and then goes on by itself, as on the boot disk. Just before the
   summary it checks ANTIC, GTIA, POKEY and the PIA again, as the dead
   test does: a chip that fails is a fault here too (see [RAM test (line
   0)](#ram-test-line-0)).
3. The ROM test runs next and waits on its result. SPACE, START or a
   stick's right goes to the menu.

The menu is the boot disk's, with `DIAG-CART` in the title bar (the lines
are explained under [From the boot disk](#from-the-boot-disk)):

![Cartridge menu](img/cart-01-menu.png)

- **The RAM under the cartridge.** A cartridge switches off the 8K of RAM
  it sits over ($A000-$BFFF), which is why a 48K machine with a BASIC
  cartridge shows 40K. This one switches itself off for a moment at every
  start to look for that RAM, so the machine shows its real size (48K, or
  64K on an XL/XE) even when the RAM test is skipped, and the RAM test
  tests that 8K too, with a fault there reported in bank 3.
- **Line 9, the memory test,** copies itself into RAM and switches the
  cartridge off while it runs, so it tests all of the RAM. SPACE, START
  or a stick's right ends it after the pass in progress (the bottom row
  says `ENDING AFTER PASS` at the pass's next step); at its summary
  SPACE, START or right switches the cartridge back on and returns to the
  menu (T, SELECT or down the tones; F, OPTION or up the flashes). The earlier results are gone by then (the test used that RAM), and
  line 0 shows `SKIPPED`.
- **The ROM test's `DIAG CART` line** is the cartridge checking each of
  its program banks (the suite's five: the RAM test's, the ROM test's,
  tests 3-6's, the keyboard test's with the chip check, the video
  test's; and the dead test's) against the CRC32 stored in it. On an
  XL/XE it also checks the built-in BASIC, switching itself off for the
  moment it takes to read it. It checks the dead test's no-RAM banks
  too, the bank with its speaker round (POKEY out) and the banks of the
  plain screens (the ROM and chip lines with POKEY out) among them (50
  banks in all; 35 before v0.16.29).
  While it checks, the screen counts them: `CHECKING CARTRIDGE: BANK 12
  OF 50`. That takes about 11 s; then the ROM lines take the counter's
  place.
- **S, SELECT or a stick's left skips that count** (Mike: "the cart check takes a lot
  of time so it should have a skip"; the three ways of a skip). The row under the counter says
  `S/SELECT/← SKIPS THIS CHECK`. The count stops after the bank it is on, and
  the line says `DIAG CART  SKIPPED AT BANK 12` (the banks it checked).
  Hold the key for a moment: the keys are looked at between two banks,
  about four times a second, so a very quick tap can be missed.
  A skipped check is not a pass, and it says so (Mike: 'say "skipped"'):
  the result line reads `TEST 1 SKIPPED`, and the menu and the results
  page show `1 ROMS  SKIPPED` where a pass shows `PASS`. Test 1's result,
  and the final one, are steady yellow and the notice (long, short, long:
  not every test ran). If something failed, the line says `FAIL` and its items as
  ever, red. The word isn't spoken, and it isn't on the serial console:
  only the dead test speaks and sends its lines, and the tests after it
  show their results on the screen. S, SELECT and a stick's left (either
  port) each work on their own: one counts once it has been seen up
  since the count began, so one held from before, or stuck, never skips,
  and it doesn't keep the others from skipping (a stuck stick is common
  on a sick machine). After a skip the test waits for you to
  let go of the key that skipped (a few seconds at most) before its
  result, so the same press doesn't also leave it.

#### On an 8 Mbit MaxFlash

`carts/diag-cart-8mbit.bin` is a raw 1 MB image: write it whole, as it
is, so the cartridge starts the tests itself. With the Atarimax USB
programmer and Maxflash Cartridge Studio: **Cartridge, Program, Maxflash
8Mbit Flash Cartridge**, and pick the `.bin` (don't add it to a workbook:
that puts the Maxflash menu in front of it). The log ends `Programming
Cycle Complete`. Things to know, from a 2.64 Studio:

- The Studio may want newer programmer firmware first ("Firmware update
  required to perform this operation"): **Tools, Update Programmer
  Firmware, Automatic Upgrade to Minimum Required Version** does it.
- If the programmer starts dropping off USB and coming back over and over
  (the log repeats `Programmer disconnected`, `Programmer connected`),
  close the Studio, unplug the programmer and plug it back in. Reading
  the cartridge back (Dump) right after programming set this off; the
  real check is the Atari itself: switch on, and the RAM test starts.

The title bar says `DIAG-CART`. The cartridge's 1 MB has room for the
dead test's spoken results, and for its naming of the OS ROM
with no RAM at all (see [With no RAM at all](#with-no-ram-at-all)).

### The dead test

The cartridge starts in the OS's diagnostic mode: at power-on the OS jumps
to it before it uses any RAM, so the dead test runs on a machine with no
working RAM at all, with its own font and its own screen, both in the
cartridge. All it needs is the CPU, the cartridge slot, and the OS chip
the machine starts from (on a 400/800 with OS rev B the $F000 chip, with
rev A the $E000 and $F000 chips; on an XL/XE its one OS chip): the reset
vector and the jump to the cartridge are in it.

With no RAM to keep them in, the dead test keeps the RAM test's results
in the processor and in the PIA (the chip behind the joystick ports). On
the 8 Mbit cartridge the PIA is checked first, every round, by writes
that can't upset the machine wherever a broken register select lands
them; a PIA that fails (a select line broken, or no PIA at all) is given
nothing to keep, and the round runs its own way, reading nothing from it:
bank 1 is tested on its own (`BANK 1 $0000-$3FFF  OK`, or `NOT PROVED`
when a byte reads wrong), banks 2 and 3 say `NOT CHECKED (PIA)`, the
sticks aren't read, and SPACE or START goes on when bank 1 passed (see
**The keys**, below, and [The PIA's register selects](#the-pias-register-selects)).
Then each OS part and chip gets its line, the PIA's last, with its code
and words.

The 8K standalone dead test keeps all three results in the PIA (no room
for the check), so there a PIA that isn't there (or doesn't keep what is
written to it) makes of them what the machine reads where nothing
answers (its empty bus): where that reads $FF (an XL: its bus has
pull-ups) all three banks `NO RAM`, with zero page and the stack `BAD`;
where it varies (a 400/800, an XE) the RAM rows can read anything, even a
pass. On a machine you know has RAM, check the PIA first then.

![The dead test: a pass](img/dead-01-pass.png)

It tests, in about three seconds, and on the 8 Mbit cartridge again every
round (see **Round after round**, below):

- **The RAM, $0000-$9FFF, with no RAM:** every page, each bit seen as 0 and
  as 1, pages that answer for each other caught. Zero page and the stack
  page get their own lines (much else needs them), then the banks as the
  RAM test numbers them: bank 1 $0000-$3FFF, bank 2 $4000-$7FFF, bank 3
  $8000-$9FFF (the cartridge covers $A000-$BFFF; the RAM test after it
  tests that 8K). A bank's row is green when it is good, red when bits are
  bad, with a dark box at each bad bit's digit (`76543210`), and grey with
  `NO RAM` when nothing answers there at all: a 16K or 32K machine is
  fine, so that isn't a fault, except in bank 1, which everything needs.
  An 8K machine shows bank 1 as `$0000-$1FFF OK`: its upper 8K is empty,
  which isn't a fault either; RAM above an empty $2000-$3FFF is (bank 1
  `NO RAM`, red).
- **The OS ROM chips:** with any good RAM page (anywhere: zero page may be
  the bad one), each chip's CRC32 and its name, as the ROM test shows
  them; a chip that reads as an empty socket is `NOT THERE`. Each chip is
  read 16 times, each read after a short wait of its own, and one whose
  reads don't all agree is `UNSTABLE`, with no CRC32, letter for letter as
  with no RAM: `OS $E000   UNSTABLE`, and on an XL/XE, whose OS is one
  chip, `OS XL/XE   UNSTABLE`. That is a failing chip or a bad contact. A
  failing chip's bit can hold one value for a while and then the other,
  so two reads close together can agree; reads spread in time catch it.
  The 16 reads take about 3.3 s on a 400/800 (its three chips: the
  $D800 chip's reads spread over about 0.8 s, the $E000 and $F000 chips'
  over 1.3 s) and 4.7 s on an XL/XE (its one chip's over all of it), in
  every round, before the round's screen comes up. A chip pulled from a
  real 800 almost always reads `UNSTABLE` too, as its empty socket reads
  a different byte each time (a read agrees with the first by chance about
  1 time in 256, and if all of them do it is `UNKNOWN`); a socket that
  reads the same every time is `NOT THERE`. An unknown, unstable or
  missing chip is a fault, and so is a known replacement OS: its name
  shows in inverse, as `UNKNOWN` does. The two ways of finding `UNSTABLE`
  aren't the same: with no RAM each byte is read twice in a row (16 reads
  there would take far more of the cartridge than it has), and every round
  reads every chip again; with RAM the whole chip is read 16 times as
  above. So a fault that comes and goes slowly can read `UNSTABLE` one way
  and not the other, until a later version reads every 2K twice with no
  RAM too (D7 on the roadmap). With no
  good RAM at all, see [With no RAM at all](#with-no-ram-at-all). The PIA
  is checked before the OS chips, and with the PIA bad they aren't read:
  the row says `OS        NOT CHECKED` (see
  [The PIA's register selects](#the-pias-register-selects)).
- **ANTIC, GTIA, POKEY and the PIA:** the frame and its line count, the
  PAL/NTSC flag against it, a player's collision with the text, POKEY's
  random numbers and its timers, the PIA's registers (two given different
  values at once, so a PIA that takes one for the other is caught: see
  [The PIA's register selects](#the-pias-register-selects)). `BAD` beside
  a chip is a fault; with ANTIC bad, GTIA shows `--` (both its checks need
  ANTIC).
  The row under it shows what ANTIC and GTIA measured: VCOUNT's
  top (130 on NTSC, 155 on PAL), GTIA's PAL/NTSC flag, and the tries ANTIC
  took (up to three, so a glitch right after a quick power off and on
  isn't taken for a bad chip). On the frame's last line VCOUNT reads one
  past its end (131, or 156 on PAL) for a single cycle before it starts
  again at 0, and the check reads it often enough to land on that cycle
  at times: that is a good ANTIC, and the row still shows the frame's top
  with `TRIES 1`. A VCOUNT that reads 131 (156) more often than that, on
  whole lines (a stuck output bit), is `BAD`, and the row shows that top.
  The 8K standalone dead test doesn't check ANTIC or the other chips at
  all (it tests the RAM alone: see the standalone dead test, below), so
  it never shows this row, `TRIES` or `ANTIC BAD`, and the one-cycle top
  can't make it show a fault. (Up to version 0.16.15 this guide said the
  standalone could show `TRIES 2` or `ANTIC BAD` on a good ANTIC: it
  never could.) On the 8 Mbit cartridge, an ANTIC whose
  line counter (VCOUNT) is stuck doesn't stop the dead test: the picture
  is scrambled (junk in mixed modes), the test goes on, and ANTIC's line
  says `BAD`. SPACE, START or a stick's right still goes on with the RAM good, but the tests after
  it run blind, with no picture (their own display check needs VCOUNT to
  sweep the frame). Each test that times by frames (2 to 5, and the
  sampled "hello" in 6) counts a frame with the processor instead, about
  a frame's time, so every one of them runs, by sound, and takes its keys
  as ever: on the cartridge, and since version 0.16.27 on every tape and
  disk too (`diag-8k-03-input` included, which stopped at its first wait
  for a frame; before, a tape's or disk's test failed at once, `NO FRAME
  CLOCK`). Test 7 says `NOT TESTED (NO PICTURE)` (the notice, yellow:
  there is nothing to look at) where there is room (not `diag-8k-06-video`),
  and the final result is a fault on the cartridge (ANTIC). (`diag-8k-memtest`
  keeps its old waits, no room; they run only with a picture.) The 8K
  standalone dead test still stops at its first screen: it has no room for
  its own counts (see the standalone dead test, below).
- **POKEY's part** (the 8 Mbit cartridge; row 15, under what ANTIC and
  GTIA measured): with POKEY bad, the row names what failed, as POKEY's
  own line with no RAM does: `POKEY      BAD: NOT THERE` (nothing of
  POKEY answers), `RANDOM` (its random numbers stuck), `TIMER 1`, `TIMER
  2` or `TIMER 4` (timers 3 and 4, which run joined), or several at once:
  `POKEY      BAD: RANDOM, TIMER 1`, `POKEY      BAD: TIMERS 1, 4`. It is
  spoken the same way: "pokey random and timer one bad", "pokey timer four
  bad". Two parts of one chip are one fault: never
  [Many faults at once](#many-faults-at-once-check-the-power-supply-first).
  POKEY's serial output can't be checked from inside the machine (nothing
  reads it back): a POKEY whose serial port alone is dead says `OK`, and
  only the [serial console](#logging-the-dead-test-on-a-pc-sio2pc) stays
  silent.
- **The keys and sticks**, live, on the `INPUT` row while the results
  are up, a fault's or a pass's: the last key (its code), the console
  keys, the sticks. With one held down since the round started (the 8
  Mbit cartridge, v0.16.22) the row says `HELD:` and which instead (see
  **A key or button held down at the start**, below).

![The dead test: bank 2, bit 4 bad](img/dead-02-fault.png)

1. Zero page and the stack page. 2. The banks: green good, red bad (a
dark box at each bad bit's digit: here D4), grey no RAM. 3. The OS chips:
the name and the CRC32, as the ROM test shows them. 4. The other chips;
the live input row; what ANTIC and GTIA measured. 5. The verdict. 6. The
keys, two rows, the ways read now: on a fault, and on the 8 Mbit
cartridge on a pass too (it loops until a press).

The 8 Mbit cartridge also sends its results as text out of the SIO port,
for a PC to show and save: see [Logging the dead test on a PC
(SIO2PC)](#logging-the-dead-test-on-a-pc-sio2pc).

On a pass it shows `DEAD TEST -- PASS` and plays the charge. The 8 Mbit
cartridge then says "dead test pass", on POKEY and then on the console
speaker (the screen is dark for those 2.4 s), and shows the results
again, until 15 s after they first came up: time to read them (they are
on the screen for nearly 13 s of it). Then it
tests again: the next round (see **Round after round**, below). It
doesn't go on by itself (but with every key and button that could go on
held down: see **Going on by itself**, below): its two bottom rows say
`SPACE/START/→=GO ON` and `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`, and
SPACE, START or a stick pushed right goes on to the RAM test at once, any
time the results are up. A keyboard key pressed while "dead test pass" is
spoken only cuts the words short, and START or the stick then does
nothing (they don't stop a word); the next press goes on. (The
standalone dead test's pass stays on its screen, with no keys row.) On a
fault it turns red, plays its code and says it, round after round:

<!-- signals: deadcode -->

| The fault | Marker | Long beeps (in fours) | Short beeps (in fours) | Tones |
|---|---|---|---|---|
| A RAM bank (zero page and the stack: bank 1's) | none | the bank, 1-3 | its lowest bad bit + 1 (D0 = 1, D4 = 4 + 1) | the RAM test's: 440 Hz long, 880 Hz short |
| A RAM bank with no bit to name (no RAM there, or unstable) | none | the bank, 1-3 | none: the closer follows | the RAM test's |
| An OS chip (a fault on its row) | 2 blips | 1 | its part, 1-4: 1 an XL/XE's one chip (its OS row, or SELF-TEST), 2 $D800, 3 $E000, 4 $F000 | the ROM test's, lower: 330 Hz long, 660 Hz short |
| ANTIC | 2 blips | 4 + 3 | 1 | the ROM test's |
| GTIA | 2 blips | 4 + 3 | 2 | the ROM test's |
| POKEY | 2 blips | 4 + 2 | 1 | the ROM test's |
| The PIA | 2 blips | 4 | 1 | the ROM test's |

<!-- /signals: deadcode -->

Each code is one sentence: the fail tune and 1.4 s of quiet; for a chip,
the marker, two quick high blips (780 Hz, 0.1 s each, 0.1 s apart), which
say "a chip, not RAM", then 0.4 s; the long beeps (where); 1.4 s of quiet;
the short beeps (what); 1.4 s; and the closer, a low beep twice a long
one's length (1.2 s). A count above four plays in fours, 0.6 s of quiet
after each four: POKEY's six long beeps are four, a gap, two; bit D4's
five short beeps are four, a gap, one. So the marker is all that tells
the PIA's code (four long, one short) from RAM bank 4, D0's in the suite,
and POKEY's and ANTIC's from banks 6 and 7. An OS chip's short beeps say
which part is bad: 1 the XL/XE's one chip ($C000), 2 the 400/800's $D800
chip, 3 its $E000, 4 its $F000 (the first bad one). GTIA's code is
ANTIC's with two short beeps, not one. Bank 1 with no RAM is one long
beep and no short one (the closer follows), and a bad zero page or
stack page beeps as bank 1 and its bad bit: the screen and the words
tell them apart. (The 8K standalone dead test keeps version 0.15's codes
and lengths: no marker, every count played straight with 0.2 s between
beeps, an OS chip three short for any part, GTIA as ANTIC, bank 1 with no
RAM as D0, the closer 0.6 s and 0.4 s of quiet after the fail tune. It
has no room for the new ones.)

The 8 Mbit cartridge then says it: "bank two bit four bad", "bank one no
RAM", "zero page bad", "stack bad", "ROM bad", "ROM not there", "E
unstable" (an unstable OS chip, by its letter: D, E or F, C on an XL/XE;
the first one, and before "ROM not there"), "antic bad", "G T I A bad",
"pokey random and timer one bad" (POKEY by its parts: see **POKEY's
part**, above), "P I A bad". The voice is a natural one, recorded once
on a PC (Kokoro-82M's "Heart" voice) and played by POKEY as 4-bit sound,
at its own pace; "zero page" ends in the "j" of "page", made clear so
the Atari's 16 levels keep it.

**One fault a round.** A round beeps and speaks one fault, the first
that failed in this order: bank 1 (with zero page, the stack page, or no
RAM there), bank 2, bank 3; then, with the RAM good, an OS chip, ANTIC
or GTIA, POKEY, the PIA. Any other fault is on the screen (and on the
PC: see [Logging the dead test on a PC
(SIO2PC)](#logging-the-dead-test-on-a-pc-sio2pc)) but not heard: fix the
one you hear, and the next takes its place. With the PIA bad the OS chips
aren't read (`OS        NOT CHECKED`), so no OS chip's code plays, and the
PIA's own code and words come last, from its line after the round (the
round plays another chip's code if one is bad too, or holds its results
about 6 s in quiet and then says "P I A bad"). With no RAM, or with the PIA
bad, the lines that follow the round name each part in turn (see [With no
RAM at all](#with-no-ram-at-all)), and each line is spoken as it is shown
("d pass", "antic pass", "P I A bad"), on POKEY's voice and then on the
console speaker: with bank 1 of the RAM good with any chip out but ANTIC
(since the build after v0.16.29; before, with the RAM good only the PIA's
own line was heard), with it bad only while the PIA is good.

**Round after round** (the 8 Mbit cartridge). The dead test doesn't
test once and stop: each round tests the RAM again, then (with a good RAM
page) the OS chips and the other chips, or with none the lines of [With
no RAM at all](#with-no-ram-at-all); shows and sounds what it found; and
starts the next round. So a fault that starts after power-on (a chip
that fails once it is warm, a contact that lets go) shows on a later
round: a RAM bit that goes bad turns its bank's row red, a PIA that lets
go turns its line to `PIA BAD`. A round is about 20 s on a good 400/800
and 21 s on an XL/XE (the tests 5 s, 6.4 s on an XL/XE, then the pass's
15 s), about 22 s with a RAM fault (23 s on an XL/XE: its code, its words
on POKEY and then on the speaker, and 2 s of quiet), about 59 s with no
RAM (68 s on an XL/XE: the code, then a line for each part, each spoken
twice), about 68 s with the PIA bad and the RAM good (77 s on an
XL/XE: the results, then a line for each part, each spoken twice, the
PIA's last with its code), and with POKEY out about 63 s (75 s on an
XL/XE; 52 and 59 s with no RAM: the speaker's code, then a screen for
each test, each spoken on the speaker, see **With POKEY out** below).
Between rounds the title
shows for a second while the RAM is tested, then (with a good RAM page)
the screen is dark for about 4 s (5 s on an XL/XE) while the OS chips,
each read 16 times, and the other chips are read. A good machine loops
until you press SPACE, START or a stick's right;
nothing is read while the RAM is tested, so a press in that second
isn't seen: press again once the results are up. With the RAM bad it
never goes on. (The full tests after the dead test still run once each;
running them round after round too is later work.) The standalone dead
test tests once: it has no room for the loop.

**The border while it tests** (the 8 Mbit cartridge). Each test paints
the border with its part's crumb as it starts (see
[The crumbs](#the-crumbs)): the RAM test darkest red, the PIA's check
dark cyan, the OS chips' reads dark grey, ANTIC's check dark blue, GTIA's
dark violet, POKEY's check dark pink; then POKEY's probes before the
round's sounds, and a fault's words while they play, dark pink too (a
pass's words keep the border green: nothing on a good machine looks like
a fault). With no RAM
the lines take their turns the same way: the OS's regions dark grey, each
chip its own. The round's status takes the border back when the results
show (green, or red and the code's flashes), and so does each line of
[With no RAM at all](#with-no-ram-at-all) when it shows. So **if the
machine stops partway, the border's colour says in which test**: a
border that stays darkest red stopped in the RAM test. The standalone dead
test's border stays black while it tests (no room).

**The keys.** Whether a key can go on depends on the RAM:

- **Bank 1, zero page and the stack good** (a pass, or the fault is in
  bank 2 or 3, or a chip: an OS chip, ANTIC, GTIA, POKEY or the PIA):
  the tests can still run, so **SPACE, START or a stick pushed right**
  (either port) goes on to the RAM test. Row 22 says
  `SPACE/START/→=GO ON`, on a pass too. No other key goes on, nor a fire
  button (since v0.16.29: one key, one console key and one stick
  direction for each function, as in the tests). With `ANTIC BAD` too:
  the tests after it then run blind, by their sounds (see ANTIC, above).
  A key that was already down when the round's results came up counts
  only once it has been let go, so a stuck key can't skip a result. After a chip's
  fault the suite finds the chip again by itself: after its RAM test it
  checks the chips once more, and the menu and the results page name it on
  a line of its own, `DEAD TEST         GTIA BAD` (the chip's name; the
  RAM test's summary is about the RAM alone: see [RAM test (line
  0)](#ram-test-line-0)).
- **Bank 1, zero page or the stack bad:** nothing goes on, as the tests
  can't run without them, even with banks 2 and 3 good. On the 8 Mbit
  cartridge row 22 says why, `NO GO (BANK 1)`, over the ways that still
  work (`T/SELECT/↓=TONES  F/OPTION/↑=FLASH`); only with no RAM anywhere
  (all three banks `NO RAM`) it says `NO RAM`. So a 16K 400/800 whose bank
  1 is bad says `NO GO (BANK 1)`: it has RAM (bank 1's), and its banks 2
  and 3 read `NO RAM` because a 16K machine has none there. So does a
  machine with RAM in banks 2 and 3 but none in bank 1 (an 800 with its
  first RAM board out). With the PIA bad bank 1 is tested on its own
  and banks 2 and 3 aren't (below): bank 1 `NOT PROVED` then says `NO
  GO (BANK 1)` too.
- **The PIA bad** (the chips' row says `PIA BAD`, banks 2 and 3 `NOT
  CHECKED (PIA)`): with bank 1 proved (`BANK 1 $0000-$3FFF  OK`) SPACE
  or START goes on, as with any other chip (the sticks aren't read); with
  it `NOT PROVED` nothing does (`NO GO (BANK 1)` over
  `T/SELECT=TONES  F/OPTION=FLASH`). The dead test keeps
  nothing in a PIA that failed its check: bank 1's result is in the
  processor, so a bad PIA can't open the way on or shut it. The full
  diag checks the PIA again at its start and names it (its machine line
  `FOUND: ? (PIA BAD)`, its menu `DEAD TEST         PIA BAD`). SPACE or
  START works while the round's results are up and in the lines that follow
  them (each part's line, as with no RAM: see [With no RAM at
  all](#with-no-ram-at-all)), but not while the PIA's code plays at the
  last line (about 11 s): press once the next line or the next round's
  results show. A keyboard key while "P I A bad" is spoken stops it and
  starts the lines again from the first, where the next press goes on. (Up to
  version 0.16.12 a key in those lines did nothing.)
  A PIA whose select line lets go only after the round checked it (a
  contact that lets go once the machine is warm) is met at the fault's
  words (the round goes on without them, its own way, from its start) or
  by the next round's check: the chips' row turns to `PIA BAD`, on the
  screen and on the PC, a pass to `DEAD TEST -- FAULT`, and the PIA's
  code (four long, one short) and "P I A bad" come at its line, the
  round's last. Fix the PIA first (see [The
  PIA's register selects](#the-pias-register-selects)). (Up to version
  0.16.10 nothing went on with the PIA bad, even with the RAM good: the
  keys row said `NO GO ON (PIA)`.)

Going on works with an OS ROM chip missing or failing too (a row such as
`OS $E000   NOT THERE`): from the dead test the cartridge starts its tests
itself, with no routine from the OS ROM, in its own font (the dead
test's) and with its own clock, so the screens stay readable and the
tests run; test 1 then names the chip's fault again.

Either way, **T, SELECT** or a stick's down plays the code again from the
start, and **F, OPTION** or up turns the screen off while held (the whole
screen is the border's flashes); row 23 says `T/SELECT/↓=TONES
F/OPTION/↑=FLASH`. Neither ever goes on. On the 8 Mbit cartridge with
bank 1 not proved (row 22 says `NO GO (BANK 1)` or `NO RAM`) T, SELECT
or down while the tune plays starts the whole round again instead
(v0.16.23): the RAM test, a few seconds with the screen dark (with no RAM
a second or two; with another bank good, its OS reads too, about 3.5 s,
5 s on an XL/XE), then the code. Nothing is lost by it (nothing goes on there anyway), and it is the
way out of a note that hangs (see **With POKEY out**, below). On the
speaker's beeps it is the beeps again, as before. On the 8 Mbit cartridge
(v0.16.21) each acts on a new press only: one held from before, or stuck, does
nothing until it is let go (before, a held SELECT played the code's start
over and over, so it never finished). That holds for the results and the
code, and since v0.16.22 for the lines that follow with no RAM too (the
ROM phase's: before, a held SELECT ended each round's first line, so the
others never showed), but for the lines shown plainly (with ANTIC's or
POKEY's clock failing), which still take a held SELECT. Those lines take
the same three ways since v0.16.29 (see **The keys with
no RAM**, below): T, SELECT or down the next round, F, OPTION or up the
screen off, and with the RAM good SPACE, START or a stick's right goes
on from them too. On the 8 Mbit
cartridge a key without SHIFT on the keyboard also stops the spoken
fault at once (SPACE, with the RAM good, goes on with it; START or a
stick's right goes on between two of its words, on the TV's sound and on
the console speaker's turn alike): with the RAM good a new press then goes on (with the PIA
bad, a press in the next round's results: nothing is kept in a bad PIA,
so the round carries on as if the words had ended), with it bad the
round carries on as if the words had ended. A key held down stops each
word as it starts, so you hear nothing of it. START and the stick don't stop
a word (v0.16.20):
they act between words, so a GTIA that is out and reads START as
pressed can't cut the words short. Pressed during the fault's words, with
the RAM good, they go on at the end of the word (v0.16.21; a START held
since before the round's results only waits). With the PIA bad they wait
for the words' end.

**A key counts only when its chip answers** (the 8 Mbit cartridge,
v0.16.21). The keyboard is POKEY's, START, SELECT, OPTION and the fire
buttons are GTIA's, and the sticks come through the PIA: a chip that is
out reads as anything, so its keys could press themselves (before, a
400/800 with GTIA out went on by itself, or with no RAM played the code's
start over and over). So every frame the dead test checks each chip
first, and reads a key only when its chip answers:
- **GTIA bad** (its console port doesn't answer): the keyboard (SPACE, T,
  F) and the stick (right, down, up) still do all three. With GTIA out
  there is no picture to show it, but the keys work all the same;
- **POKEY bad** (its keyboard can't be trusted, but POKEY is there: its
  timer 2 dead, say): START or a stick's right goes on (see **POKEY
  there, a part of it bad**, below). With POKEY out the keyboard is never
  read; START or a stick's right goes on while the code beeps (see **With
  POKEY out**);
- **both bad** (POKEY's keyboard and GTIA's port): **plug a joystick in**,
  in either port, and push the stick **right**: that goes on. No screen
  says so: with GTIA out there is no picture;
- **the PIA bad**: the sticks aren't read: the keyboard and the console
  keys do all three (its rows name no stick).
A chip that answers again counts again at once; one that fails in the
middle of a round counts no more from that frame on, or while the code
beeps on the speaker from that beep on: nothing its bus then reads is
taken for a press (v0.16.21). Rows 22 and 23 name only the ways that are
read right now: with GTIA's port failing they say `SPACE/→=GO ON
T/↓=TONES  F/↑=FLASH`, with the PIA bad `SPACE/START=GO ON` over
`T/SELECT=TONES  F/OPTION=FLASH`, and so on for whatever is left.

**A key or button held down at the start** (the 8 Mbit cartridge,
v0.16.22) is a finding, never a block: a key, START, SELECT, OPTION, a
fire button or a stick, in port 1 or port 2, held as a round starts (stuck, shorted, or a
hand on it). At each
round's start, before the RAM test, the dead test checks each input's
chip (as above) and looks at the inputs whose chip answers; one held
down gets the friendly warning: the screen bright orange and three "pew"
beeps, on the TV's sound and the console speaker at once, each quicker
(about three quarters of a second), never red or the fault buzz. Then the
round runs as ever. With bank 1 of the RAM good, row 13 (the `INPUT` row)
says `HELD:` and which (`START`, `SELECT`, `OPTION`, `FIRE`, `KEY`,
`STK1` for port 1's stick, `STK2` for port 2's), on the PC's log
too, and that input's group is ignored for the round, so the other ways
still answer: with a key held, START, SELECT and OPTION and the sticks;
with START, SELECT or OPTION held, the keyboard and the sticks; with one
stick held, the other port's and the rest. A fire button held is named
and nothing is ignored for it (fire answers no prompt). Up to v0.16.28
only START was looked at of the three console keys, so a stuck SELECT or
OPTION took "the code again" or "screen off" away from every way and
nothing said so, and a held fire button took START, SELECT and OPTION
with it. Rows 22 and 23 then name only
what is still read (a key held: `START/→=GO ON` over `SELECT/↓=TONES
OPTION/↑=FLASH`; a console key held: `SPACE/→=GO ON  T/↓=TONES
F/↑=FLASH`; both sticks held: no arrows). Held means down at two looks about a
second apart (since v0.16.29): a key you tap while the dead test starts
is not taken for a stuck one, so it costs you nothing later. A key held
also stops each spoken word as it starts (above), so
nothing is heard while it is held. Let go: the next round looks again.
With no RAM nothing goes on anyway, and SELECT and OPTION act on a new
press only. (There T, SELECT or the stick's down starts the next round,
and the press is still down as that round begins: it gets the three pews
too. T and the stick always did; SELECT does since
v0.16.29, now that it is looked at.) With POKEY out the keyboard is never looked at (with POKEY
gone it reads as anything), so it is never warned of or shown held;
the console keys, fire and the sticks are, as here. With every input that could go on held, or
gone with its chip, the dead test goes on by itself (next).
What the dead test found goes with it to the full diagnostic: an input it
found held, or whose chip didn't answer, is not read there either, even
if it has been let go since (switch off and on to have it looked at
afresh).
See also [A key or button held down](#a-key-or-button-held-down).

**Going on by itself** (the 8 Mbit cartridge, v0.16.23). The dead test
waits for SPACE, START or a stick's right before it goes on to the full
diagnostic, and tests again round after round until then. Two machines
can't give it one, so there it goes on by itself, at a round's end, with
bank 1 of the RAM good:
- **no way on left**: the keyboard held, not to be trusted (POKEY's
  timer 2 dead, say) or gone with POKEY, a console key held or GTIA's
  console port not answering, and no stick to read (the PIA bad, or both
  sticks held).
  Row 22 says `NO KEYS: IT GOES ON BY ITSELF` (where there is a picture).
  It plays the fault's code once, says it, and goes on; a pass goes on
  after its 15 s. (Since v0.16.29 a stick is a way on in every round, so
  with a key and START stuck and the PIA good it waits for a stick's
  right, as it did where the code beeps on the speaker: plug a joystick
  into either port);
- **GTIA out** (its console port doesn't answer; no picture to say what to
  press) with the keyboard or a stick still left: it plays the code and
  its words **three times**, about a minute, then goes on. SPACE or a
  stick's right still goes on at once. The second and third times come
  with no RAM test between.
It never goes on with bank 1 of the RAM bad (nothing does). With POKEY
out (see **With POKEY out**) START or a stick's right goes on, and it
never goes on by itself while one of those two is left; with neither left
(START held or GTIA out, and the PIA bad or both sticks held) it goes on
by itself after the one play, as the first case above (since
v0.16.29; before, it came round for ever). The full diagnostic then
starts with its RAM test, as after a key.

**Any chip out but the RAM's bank 1: on to the full diagnostic** (the 8
Mbit cartridge). With bank 1 of the RAM good, the dead test always has a
way on to the full diagnostic with POKEY, GTIA, the PIA or ANTIC out, or
any two of them: the inputs the chips left, or by itself as above:
- POKEY out: START, or a stick's right (by itself only with neither left);
- GTIA out: SPACE or a stick's right, or by itself after three plays;
- the PIA out: SPACE or START;
- ANTIC out (no picture): any of the three, as ever;
- two out: what the other chips leave: POKEY and GTIA, a stick's right;
  POKEY and the PIA, START; GTIA and the PIA, SPACE (or by itself after
  three plays); ANTIC and another, as that one alone;
- all three of POKEY, GTIA and the PIA out: by itself, after one play.
The full diagnostic then runs what it can: a test whose chip is out says
`NOT TESTED (POKEY)` (tests 2 and 5), `NOT TESTED (GTIA)` (test 3) or
`NOT TESTED (PIA)` (test 4) on the menu and the results page. With ANTIC
out there is no menu: the tests come one after another, each answered as
ever, then the results (test 7 `NOT TESTED (NO PICTURE)`); on a 400/800
or a 130XE too, whose floating bus the full diagnostic took for ANTIC's
picture until the three ways' work (its menu drawn unseen). With GTIA out
there is no picture on the TV either, but the menu is there and waits for
its keys, unseen.

**The words on POKEY, then on the speaker** (the 8 Mbit cartridge,
v0.16.28). Every spoken phrase plays first on POKEY's voice (the TV's
sound), then the same words again on the console speaker (below): a
one-bit copy of it, rougher than POKEY's voice but still the words.
Never both at once: from v0.16.20 to v0.16.27 they played together,
which sounded rough where the two are mixed (an XL/XE's TV sound, the
MiSTer). On a 400 or 800 the speaker is inside the case; on an XL/XE it
is in the TV's sound. Each phrase takes twice as long, so a round with
no RAM is about 9 s longer than before; each line still stays 3 s after
its words, and a pass still holds its results 15 s in all. With POKEY
out its voice is skipped and the words are heard on the speaker alone.
A POKEY that answers every check but makes no sound (its sound output,
or the TV's or amplifier's audio, dead) can't be told from a good one:
the speaker's copy is the one you hear then, after a silence as long as
the phrase.

**With POKEY out: beeps on the speaker, then every test on its own
screen, by itself.** The tune and the timing of the screens are
POKEY's, the sound chip's. So before them
the cartridge's dead test checks that POKEY is there (its random-number
register held still reads $FF eight times running) and that its timer
runs (its flag up, then down in time, then up again). If either fails,
the screen shows the title and the line `POKEY BAD: BEEPS ON THE
SPEAKER`, and the code plays on the console speaker instead, round after
round, the border red and flashing with each beep as before. It is
always a fault's code, never the charge: with the RAM good, POKEY's (the
doom, the marker's two blips, four long beeps, a gap, two more, one
short, the closer), or, if the dead test
also found an OS chip, ANTIC or GTIA bad, that part's code in its place
(one part a round, as in the table above); with it bad, the RAM's. The
console speaker is:

- **On a 400 or 800** that is the small speaker inside the machine (the
  one the keys click on: the Atari 400/800 System Service Manual of
  April 1981, section 4.2.1,
  <https://archive.org/details/Atari400800SystemServiceManual1981-04>):
  no TV sound is needed.
- **On an XL/XE** it is mixed into the TV's sound (GTIA's pin 15; on an
  800XL GTIA is U17, as the keyboard click comes: the 800XL Field
  Service Manual, section 1, and Sams Computerfacts for the 130XE, whose
  sound check follows pin 15 through C23 and R5).

What happens then depends on whether POKEY is out altogether or only
partly bad (v0.16.2).

**POKEY out** (it isn't there, or nothing of it answers: its random
numbers stand still and neither its timer 4 nor its timer 2 runs): **the
keyboard is ignored** (the 8 Mbit cartridge, since
v0.16.29; Mike, 2026-12-19). The keyboard is POKEY's, and with POKEY gone
its keys read as anything (on a 400/800 a missing chip's bus reads at
random: the keys would press themselves). The other inputs are on other
chips and still work: with bank 1 of the RAM good, **START goes on** to
the full diagnostic (GTIA's, checked first), and so does **a stick pushed
right**, in either port (the PIA's, checked first), while the code beeps
on the speaker (step 2 below; the bottom rows say `START/→=GO ON` and
`SELECT/↓=TONES  OPTION/↑=FLASH`); the stick down replays the
code and up turns the screen off while held, as SELECT and OPTION do. A
fire button does nothing (since v0.16.29), nor the stick's left. A tap
is enough: the keys are looked at all through each beep and each gap. A key
with no job (any but SPACE, T and F where the keyboard is read) changes
nothing, in a beep or between them.
The diagnostic then runs with POKEY out: its tests that need POKEY say
`NOT TESTED (POKEY)`. One held from switch-on (stuck) is warned of
(orange, three pews) and ignored, as above. With no way left to go on by
(START held or GTIA's port out, and the PIA out or both sticks held) and
bank 1 of the RAM good, it goes on to the full diagnostic by itself after
the one play (since v0.16.29; before, it came round for
ever). With no RAM, or if nothing is pressed while a way is left,
it stays in the dead test and loops by itself, round after round:

1. `TESTING THE RAM`, as always.
2. The code on the console speaker (about 16 s with RAM, 7 s with none).
   With RAM that passed, every result is on screen while it plays: the
   title, `DEAD TEST -- FAULT` (or `MANY FAULTS: CHECK THE POWER SUPPLY`
   when another part is bad too: see [Many faults at once: check the
   power supply first](#many-faults-at-once-check-the-power-supply-first)),
   `POKEY BAD: BEEPS ON THE SPEAKER`, the RAM's line (`RAM PASS`, or the
   first fault, `RAM: BANK 2 BAD, BIT 4`: the same fault the code beeps),
   the OS chips with their CRC32s, the chips' row (`ANTIC OK  GTIA OK
   POKEY BAD PIA OK`), the input row, what ANTIC and GTIA measured,
   `POKEY      BAD: NOT THERE`, and at the bottom `START/→=GO ON` over
   `SELECT/↓=TONES  OPTION/↑=FLASH` (START or a stick's right goes on now).
   With no RAM the screen is the title, `POKEY BAD:
   BEEPS ON THE SPEAKER`, the RAM's line (`NO RAM`, `RAM: ZERO PAGE BAD`,
   `RAM: STACK BAD` or the first bad bit) and at the bottom `POKEY OUT: NO
   KEYS, IT LOOPS BY ITSELF` (nothing goes on, no key is read). (With
   no RAM and another part bad as well, `MANY FAULTS: CHECK THE POWER
   SUPPLY` comes first and the RAM's screen after the code's notes.)
3. The fault spoken, on the console speaker alone (v0.16.20; the screen
   is dark while the words play): with RAM, "pokey bad"; with no RAM,
   "bank one no ram" (or the first bad bit); with another part bad as
   well (no RAM with POKEY out is two parts) "check the power supply"
   first. They need the machine's line clock (ANTIC's): it is checked
   first, and with it bad there are no words.
4. Every other test on a screen of its own, about 4.7 s each: the OS
   ROM's parts (`OS $D800`, `OS $E000`, `OS $F000` on a 400/800; `OS
   $C000` to `OS $F000` on an XL/XE), then `ANTIC`, `GTIA`, `POKEY` (it
   says `BAD: NOT THERE`) and `PIA`. These are the lines of [With no RAM at
   all](#with-no-ram-at-all), and with POKEY out they come with the RAM
   good too. Each screen is the title, the line, and under it
   `POKEY OUT: START/→=GO ON` over `SELECT/↓=TONES  OPTION/↑=FLASH`:
   since v0.16.29 START or a stick's right goes on from
   these screens too (with bank 1 good), SELECT or down starts the next
   round and OPTION or up turns the screen off while held; the keyboard is
   still never read. They look about every 0.4 s, so a tap is enough.
   (Before, they read no key and said `POKEY OUT: NO KEYS, IT LOOPS BY
   ITSELF`: they still do, and say it, with bank 1 bad too.) The line
   shows 1.5 s, then is spoken on the speaker (the screen dark for its
   words), and stays 3 s more (5.5 to 6 s a line): with the RAM good too
   since the build after v0.16.29 (before, those lines were silent). With
   no RAM they start at the code's second pause, a few seconds sooner.
5. The next round. A round takes about 63 s on a 400/800 and 75 s on
   an XL/XE (about 52 s and 59 s with no RAM).

The words are on the speaker alone, and nothing goes out on the serial
console (POKEY is the serial port). To leave with the RAM bad, turn the
machine off. If the PIA is bad as
well, the round is the bad-PIA round's (see [The PIA's register
selects](#the-pias-register-selects)): with
bank 1 good the same results screen, its RAM line `RAM: BANK 1 PASS, 2-3
NOT CHECKED (PIA)` and the verdict `MANY FAULTS: CHECK THE POWER SUPPLY`
(two parts are bad), then the lines, the PIA's last; START goes on
there while the code beeps, the stick not (the PIA isn't read).

**POKEY there, a part of it bad** (its timer 4 dead, say, while its
random numbers or another timer still work): the code on the speaker,
and the keys work. With RAM that passed the screen is the same results
screen, its part named (`POKEY      BAD: TIMER 4`: see **POKEY's part** in
[The dead test](#the-dead-test)) and its two bottom lines the keys:
`SPACE/START/→=GO ON` over `T/SELECT/↓=TONES  F/OPTION/↑=FLASH` where
POKEY's keyboard can be trusted (its interrupt flags read as a POKEY's
and its timer 2 runs), else `START/→=GO ON` over `SELECT/↓=TONES
OPTION/↑=FLASH`. SPACE, START or a stick's right, once let go first, goes
on to the tests, T, SELECT or down plays the code again, F, OPTION or up
turns the screen off while held: a tap is enough (since v0.16.29 the keys
are looked at all through each beep and each gap, with bank 1 good;
before, once a beep: hold it a second or so). Each only when its chip
answers (v0.16.21, see **A key counts only when its chip answers**
above): with GTIA bad too SPACE goes on where POKEY's keyboard is
trusted, and a stick pushed right either way (plug a joystick in). After the code the fault is spoken, as with a good POKEY
("pokey timer four bad": its voice needs only its other timers), then the
next round; a keyboard key while the words play only stops them. With bank 1,
zero page or the stack bad it never goes on. With no RAM anywhere, after
the words come the lines of [With no RAM at all](#with-no-ram-at-all):
each on the plain screen, spoken, POKEY's naming its part, then the next
round. The serial console may stay silent: its
clock is timer 4 (the round's lines go out with the words where the chip's
timer 4 still counts and only its interrupt is lost). In a round where
another part is bad as well, the words begin with "check the power
supply" (see [Many faults at once: check the power supply
first](#many-faults-at-once-check-the-power-supply-first)). A POKEY whose
timer 2 is dead goes the same way (the
tune and the lines need it too), with `START/→=GO ON` (its keyboard isn't
trusted): "pokey timer two bad" is spoken after the code since the build
after v0.16.29 (before, that round had no words), and with no RAM its
lines too: the words need only the line clock, which the machine's line
counter proves.

A POKEY that goes out in the middle of a round is caught within a frame
when the round is timing a note, a pass's hold or a fault's quiet on it
(each count is watched by a second, quicker timer: when that stops
running out, POKEY has gone), and at the next press at the latest
otherwise: the round starts again as POKEY out's, on the speaker, with
the results screen. On that screen the chips' row is the round's own,
from before POKEY went: it can still say `POKEY OK` until the next round.
A timer 4 that dies alone in the middle of such a count (POKEY still
there) is caught after about 4 s with bank 1 good (the count is bounded
in frames, kept in bank 1's RAM): the round starts again on the speaker,
and the next round names `POKEY      BAD: TIMER 4`. With bank 1 not proved
there is nowhere to keep that count, and nothing ends the note by itself:
press **T, SELECT** or a stick's down (either port). There it starts the
whole round again (v0.16.23; the bottom rows name its ways): the note stops, the RAM is
tested again, and the round finds timer 4 dead and plays on the speaker,
its lines after it. (Up to v0.16.22 SELECT played the tune again there,
the first note hung the same way, and only switching off ended it.)

The beeps come out a little lower and longer than the tune's
(the speaker's are timed by counting, and the machine's own memory
refresh slows the count). The standalone dead test has no room for this:
with POKEY out it shows its screen with no sound, and its border's
flashes, timed on POKEY too, come wrong. (The speaker is CONSOL bit
3, toggled with bits 0-2 written 0: the Altirra Hardware Reference
Manual, <https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>,
p 436; RANDOM reads $FF while SKCTL is 0: p 103, but only from nine
cycles after SKCTL is written: p 112. The 800XL manual:
<https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984>;
the 130XE's Sams:
<https://archive.org/details/samscomputerfactstechnicalservicedataatarimodel130xecomputer1986sams>.)

#### Many faults at once: check the power supply first

When two or more unrelated parts fail in the same round, the 8 Mbit
cartridge's dead test says so before anything else:

- **It speaks first.** Each round begins with "check the power supply",
  before the tune and before any other word. The screen is dark for that
  second and a half. No key stops these words.
- **The verdict row reads `MANY FAULTS: CHECK THE POWER SUPPLY`** in
  place of `DEAD TEST -- FAULT`, on the results screen and on the
  screens of [With no RAM at all](#with-no-ram-at-all) that have the
  RAM rows (the plain ones, the title and one line, have no verdict
  row). The serial console's verdict line reads the same.
- **The rest is as before.** The rows still show each fault, the code
  still beeps the first one, and its words follow at the first pause.

Several parts failing together is the mark of a power supply whose 5 V
has gone high. The cartridge can't measure the supply; it judges by the
pattern. So do this first, before you change any chip:

1. **Turn the machine off and unplug the supply from it.**
2. **Measure the supply's 5 V with a meter,** best with a load on it (a
   supply can read right with nothing connected). An XL/XE's supply has
   +5 V on pins 1, 4 and 6 of its 7-pin plug and ground on pins 3, 5 and
   7 (pin 2 is the shield; the pinout:
   <https://www.atarimania.com/faq-atari-400-800-xl-xe-what-are-the-pinouts-for-the-various-connectors-on-the-atari_16.html>).
   The chips want 4.75 to 5.25 V. A 400 or 800 takes 9 V AC and makes
   its own 5 V on its power board: measure the 5 V there.
3. **If it reads high (over 5.25 V), or you can't measure it, stop
   using that supply.** Every minute on it can cost another chip.
   Replace it with a good 5 V supply before you test further.
4. **Then test again on the good supply** and read the faults one by
   one.

The 800XL's black, resin-filled supply (the "ingot", Atari part C061982)
is known for this: when its regulator fails, the 5 V rises, 8 to 9 V
have been measured, and it takes chips with it. The RAM chips usually go
first, then others. Owners' reports:
<https://forums.atariage.com/topic/293810-ingot-power-supply-garbage-can/>,
<https://forums.atariage.com/topic/217507-bad-power-supply/> and a
restoration that traced its bad RAM to the supply:
<https://classic-computers.org.nz/blog/2010-08-29-restoring-an-atari800XL.htm>.

**What counts as "many".** The parts are the RAM, the OS ROM, GTIA,
POKEY and the PIA. Two or more of them bad in one round is "many".

- ANTIC and the RAM count as one part: ANTIC refreshes the RAM, so a
  dead ANTIC can make good RAM read bad.
- With the PIA bad, only bank 1's RAM result counts. Banks 2 and 3
  aren't tested then, and their rows can read anything (see
  [The PIA's register selects](#the-pias-register-selects): a PIA fault
  can show as RAM BAD). That is one fault.
- The OS ROM counts only when a chip reads unsteadily (`UNSTABLE`). A
  chip that is unknown, missing or in the wrong socket is a question of
  which chips are fitted.
- With no usable RAM (bank 1, zero page or the stack bad), the RAM is
  one part already, and any chip out is the second: the PIA failing its
  check, GTIA not answering, or POKEY bad.

One fault alone never reads `MANY FAULTS`. It is a pattern, so it can
also be right for other causes that hit several parts at once: a data
line stuck on the whole bus, for one. The power supply is still the
first thing to check, because it is the cheapest check and the one that
keeps doing harm.

**With POKEY out too** the words come on the console speaker alone,
after the code (v0.16.20; before, none): "check the power supply", then
the first bad part. With RAM
that passed, the results screen of **With POKEY out** above has the
verdict under its title all round: `MANY FAULTS: CHECK THE POWER
SUPPLY`, then `POKEY BAD: BEEPS ON THE SPEAKER`, the RAM's line and the
rest. With no RAM the round's first screen is the verdict's: the title,
`MANY FAULTS: CHECK THE POWER SUPPLY`, `POKEY BAD: BEEPS ON THE SPEAKER`
and the bottom line, while the code beeps on the speaker; after its
notes the screen with the RAM's line follows, then the words ("check the
power supply", "bank one no ram"), and then every other test on a screen
of its own, each spoken. With POKEY there but a part of it bad, the
verdict is under the title all round too (the results screen with RAM,
the speaker's screen without), and after the code "check the power
supply" is spoken first, then the first bad part (POKEY's voice needs only
its other timers).

**With GTIA out** the console keys and the fire buttons count for nothing
(v0.16.21: see **A key counts only when its chip answers**, above): the
round plays through, its words whole. With the RAM good the code and its
words then play twice more and the dead test goes on to the full
diagnostic by itself (v0.16.23: see **Going on by itself**, above; with
bank 1 bad it comes round again, as ever). SPACE or a stick's right
still goes on at once (POKEY there, the RAM good), and T or a stick's
down plays the code again, F or up the screen off. (Before v0.16.21 a 400/800 or
a 130XE read its console keys at random: the screen flickered, and the
code started again and again, the machine taking SELECT for pressed.)

The standalone dead test doesn't have this.

#### With no RAM at all

With no good RAM page anywhere, the dead test has nowhere to keep a
result. It checks the rest of the machine with the chips' own registers
instead, a line at a time in row 9, in the pause after each round of the
code (on the 8 Mbit cartridge, after the spoken fault).

**The 8 Mbit cartridge** names the OS ROM a part at a time, then checks
ANTIC, GTIA, POKEY and the PIA, one line each:

- on an XL/XE: `OS $C000`, `OS $D800`, `OS $E000`, `OS $F000` (the four
  parts of its one OS chip; the self-test at $D000-$D7FF isn't read),
  then the four chips;
- on a 400/800: `OS $D800`, `OS $E000`, `OS $F000` (its three OS chips),
  then the four chips.

It tells the two apart by the OS itself: a known XL/XE chip is an XL/XE.
Otherwise it looks at $C000-$CFFF, where a 400/800 has no ROM. If it is
wrong, a 400/800 gets the XL/XE's four lines, and none of them says
`PASS`.

![The dead test with no RAM: the $E000 chip](img/dead-03-noram.png)

1. One line at a time: here the 400/800's $E000 chip. 2. The keys:
nothing goes on. Only the title, the line and the keys show (the round's
own screen before the lines has the RAM rows: zero page, the stack and
the banks, `NO RAM`).

Each line stays about 1.5 s, then it is spoken on POKEY and then on the
console speaker, then it comes back for about 3 s more so there is time
to read it, and the next comes. After the last, the next round: the RAM
test again, then the tune, the code, the spoken fault, the lines. A line
takes about 6.5 to 7.5 s in all, a round about 59 s (about 68 s on an
XL/XE).

| An OS line | Means |
|---|---|
| `REV B NTSC      PASS` | a genuine Atari chip of that revision, and the rest agrees: on an XL/XE every part of the chip; on a 400/800 the other chip ($E000 or $F000) isn't known to be from another Atari set (if the other chip is missing, bad or not Atari's, its own line says so). The only pass |
| `OMNIMON XL      NOT ATARI` | a well-known replacement OS (16 for the XL/XE, 3 for the 400/800), named. It may work well, but it isn't Atari's: never a pass |
| `REV A NTSC      WRONG SET` | (400/800, $E000 or $F000) an Atari chip, but the other one is known to be from another Atari set: a mixed board. A missing or failing other chip, a replacement or an unlisted one doesn't cause this: this chip almost always still says `PASS`, and the other chip's own line names its fault (about 1 time in 85 a failing chip's reading looks like another set's for one round) |
| `SWAP: $F000 CHIP REV B NTSC` | (400/800) this chip belongs in the other socket: $E000 and $F000 swapped. That is for copies on EPROMs: Atari's own chips answer only at their own address, so swapped they read `UNKNOWN` or `NOT THERE` |
| `UNKNOWN` | reads the same every time, but matches nothing in the list: another OS, a damaged chip, or (XL/XE) another part of the chip that doesn't agree |
| `NOT THERE` | nothing answers: an empty socket, or a chip not making contact. A chip with code in it is never taken for one |
| `UNSTABLE` | a byte read twice in a row gave two values: a failing chip or a bad contact |
| `BAD BIT n` | data bit n never changes in that part: a stuck data line, or a blank chip |

- **Only a genuine Atari production ROM passes.** A replacement, however
  good, and any other OS are not a pass.
- **An XL/XE's OS is one chip, judged whole.** Its $C000 part names the
  chip, and every other part must agree. If any part doesn't, every line
  says `UNKNOWN`, never `PASS` and never a name, except a part whose own
  reading says more (`NOT THERE`, `UNSTABLE`, `BAD BIT n`).
- **A 400/800's OS is three chips,** each on its own line: the OS is good
  when all three say `PASS`.

The other chips' lines say `OK` or `BAD`, by the same checks as with RAM
(ANTIC's frame, GTIA's PAL flag and a collision, POKEY's random numbers
and its timers, the PIA's registers, which hold the RAM results and get them
back after). With ANTIC bad, GTIA shows `--`: not checked. The PIA's line
can also say `BAD: REGISTER SELECT` (see
[The PIA's register selects](#the-pias-register-selects)). POKEY's line
names the part that failed, as row 15 does with RAM (**POKEY's part** in
[The dead test](#the-dead-test)): `POKEY      BAD: NOT THERE`, `BAD:
RANDOM`, `BAD: TIMER 4`, `BAD: RANDOM, TIMER 1` and so on. It
starts with the checks that tell whether POKEY is there at all, so a
POKEY that is out is always `BAD: NOT THERE` (before v0.16.2 a bus that reads
anything could pass about one time in two; an XL/XE's, which reads $FF
where nothing answers, makes its random numbers, timer 2 and timer 4 all
dead at once, which is `NOT THERE`, never the three parts), and its timers are timed by
the CPU alone, not across ANTIC's frames. An ANTIC whose line counter is
stuck scrambles the RAM screen while the code plays (junk in mixed
modes); its lines then come on the plain screen (below), and the turns
go on.

**With POKEY's timer or ANTIC's frame clock out, the lines still come,
on a plain screen** (v0.16.2). Before it shows a line the dead test asks
whether ANTIC counts its lines and frames and whether POKEY's timer
runs, and looks at the timer again every frame while the line is up. If
either fails, the line goes on a plain screen: the title row and the
line alone, drawn by ANTIC by itself, without the RAM rows above it,
for a time the processor counts. It stays about 1.5 s, is spoken if
the line clock works (timed on POKEY's timers, or, failing that, by
ANTIC's line counter: with POKEY out on the speaker alone), then stays
about 3 s more (about 4.7 s in all when it isn't spoken). That covers:

- POKEY going out in the middle of a round (the round starts again on
  the speaker, within a frame where it was timing a note or a hold on
  POKEY, else at the next round), or its timer 4 dying (with bank 1 good
  within about 4 s; with bank 1 not proved SELECT is the way out: see
  **With POKEY out** above); with POKEY out altogether these lines are every
  round's, and the keyboard is not read;
- an ANTIC whose line counter is stuck: the lines are readable now,
  and still spoken;
- no ANTIC at all: no picture, but every line still takes its time,
  goes out on the serial console, and the rounds go on.

On the plain screen the three ways work as on the full one (since
v0.16.29): T, SELECT or a stick's down starts the next round,
F, OPTION or up turns the screen off while held, and with bank 1 good
SPACE, START or a stick's right goes on to the tests. It looks about
every 0.4 s, so a tap is enough, and a press held from before counts
there (the full screen wants a new one). The two rows under the line
name the ways that work right now, as on the full screen: all three
(`SPACE/START/→=GO ON` over `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`), or
without a group whose chip doesn't answer or that was held at the
round's start; with bank 1 bad `NO GO (BANK 1)` in the first row and no
go-on way. They are chosen each time the line comes up (twice a line).
(On any line's screen, two different functions pressed at once on two
kinds of control go by the control: console keys first, then the
keyboard, then the stick.)
Each is read only when its chip answers at
that look: the console keys with GTIA's port (v0.16.21: with GTIA out
they do nothing; before, its noise ended lines early), the sticks with
the PIA's check passing (before this build the plain screen read no
stick and wrote nothing to the PIA), the keyboard with POKEY's.

Each line is spoken as the part's letter (C, D, E or F) and its result,
or the chip and its result: "C pass", "E not atari", "F wrong set", "E
swapped", "D unknown", "E not there", "E unstable", "D bad bit three",
"antic pass", "pokey random and timer one bad", "pokey timer four bad",
"pokey not there", "G T I A not checked" (and "P I A bad" for
`BAD: REGISTER SELECT` too). The names (a
revision, a replacement's name) are on the screen only. The screen goes
dark while the words play, on POKEY and then on the speaker, about 2 to
3 s a line, then the line is back for its 3 s. Between the OS lines the screen is dark for a moment more
(up to about 0.3 s) while the next part is read.

The words need the PIA to keep their place. With the PIA bad (missing,
not holding what is written to it, or taking one register for another)
the round reads nothing from it, on any machine's empty bus (see [The
dead test](#the-dead-test)): the round's own screen (bank 1 `NOT
PROVED`, banks 2 and 3 `NOT CHECKED (PIA)`, `MANY FAULTS: CHECK THE
POWER SUPPLY`, "check the power supply", bank 1's code and "bank one
bad"), then the lines, each for 4.5 s, unspoken, and the PIA's own line,
`BAD` or `BAD: REGISTER SELECT`, last: its code (four long, one short,
on POKEY and the console speaker together) and "P I A bad", then the
next round. With the RAM good the same lines follow the round's results,
with SPACE or START going on (see [The PIA's register
selects](#the-pias-register-selects)). The lines' screens read nothing
from the PIA: each shows the title, its line, the keys row and, with
several parts bad, `MANY FAULTS: CHECK THE POWER SUPPLY`; the sticks
aren't read while the PIA fails its check (they would read as held).

**The keys with no RAM.** Nothing goes on to the RAM test: the tests
can't run without RAM.

- A keyboard key (one without SHIFT) **while a line is being spoken**
  stops the word and starts the lines again from the first (one during
  the spoken fault stops it and goes straight to the first line). While
  a line is on the screen, before its words or after them, it does
  nothing: it works for the 1 to 2 s the words take. START and fire don't
  stop a word (v0.16.20; before, they did as a key).
- A keyboard key **already held down** when a line would be spoken leaves
  that line unspoken, and the lines go on: a stuck key can't hold them
  up. They still show, one by one, each for the same 4.5 s, and the tune
  still plays between rounds; the spoken fault is not heard. START or
  fire held down changes nothing: every line is spoken.
- **T, SELECT** or a stick's down, while a line is on the screen (before
  its words or after them), starts the round again (the RAM test, then the
  tune); while the tune plays, the round again too (v0.16.23; before, the
  tune alone from its start); while the speaker's beeps play, the beeps
  again (hold it to the end of a beep there: with no RAM the beeps can't
  remember a tap). **F, OPTION** or up turns the screen off while held.
  Either port's stick; T and F since v0.16.29. The bottom
  rows say `NO RAM` (or `NO GO (BANK 1)`) over `T/SELECT/↓=TONES
  F/OPTION/↑=FLASH`, and name only the ways read right now (a chip that
  doesn't answer: its names gone).
- Where these lines come with bank 1 good (after a round with the PIA bad,
  or with POKEY out) **SPACE, START** or a stick's right goes on to the
  tests from them, and the rows say so (`SPACE/START/→=GO ON`); any other
  key, a fire button and the stick's left do nothing (before, any key,
  START or fire went on). While a line is spoken they work too: SPACE at
  once, START or the stick at the end of the word (with the PIA bad no
  stick is read); any other key starts the lines again. One held since
  before the round's results is ignored: a stuck key that stops a word
  only starts the next round.

**On an 800 with its boards out:** pull the RAM boards and switch on:
with the first slot's board out, bank 1 reads `NO RAM` (a fault) and
zero page and the stack `BAD`; a board that is in but answers nothing
looks the same. Pull the OS board's $D800 or $E000 chip (rev B) and its
row reads `NOT THERE`. Which chip on a RAM board holds which bit is being
worked out ([the RAM chip map](design/ram-chip-map.md)); until it is
confirmed the result names the bank and the bit.

**Start from power-on.** The RESET key goes through the dead test too,
but with bad RAM a program that was running may leave an interrupt on that
fires before the dead test can stop it. On a 400/800 the RESET key works
through the OS ROM itself: with an OS chip missing or failing it may not
recover at all. Switch off and on instead. On the boot disk and the 8K
tapes, a RESET on an XL/XE now does a cold start (the disk boots again),
not a warm start: the diagnostic's code sits in low RAM where the OS keeps
its warm-start bytes.

**The standalone dead test**, `carts/diag-deadtest.car` (a standard 8K
cartridge) and `carts/diag-deadtest.rom` (the raw 8K, for an EPROM), is
the dead test on its own for any 8K cartridge: the RAM test with no RAM,
its screen and its beeps. It has no suite to go on to: it tests once and
stays on its result (a fault's code round after round), and no key goes
on. On a fault its row 22 says `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`: T,
SELECT or a stick's down (either port) plays the code again from its
start, and F, OPTION or up turns the screen off while held; each way is
read only while its chip answers, a held one acts once, and nothing else
acts (up to v0.16.28 the row said `ANY KEY=GO ON`, though nothing went
on, and no keyboard key did either). The row is one fixed line whatever
answers: 8K has no room for a row for each set of ways. A pass reads no
key. Its waits on ANTIC's line counter (VCOUNT)
aren't counted, as the 8 Mbit cartridge's are (it has no room): with
VCOUNT stuck the standalone still stops at its first screen and shows no
result. That is ANTIC's fault, or what feeds it, not a dead machine; the
8 Mbit cartridge's dead test goes on and says `ANTIC BAD`.

#### The PIA's register selects

The PIA picks each of its registers by two address lines: A0 goes to its
pin 35 (the PIA's RS1) and A1 to its pin 36 (its RS0). If one of them
doesn't reach it (a broken trace, a cracked joint, a socket contact), two
registers read as one, and a value meant for one lands in the other. On
an XL/XE that matters more than anywhere: the PIA's port B is its memory
controller (the OS ROM, BASIC, the self-test ROM, a 130XE's extended
banks), so a value that lands in the wrong register can switch the OS
ROM out from under the processor.

The dead test writes the PIA test values and checks that each register
keeps its own:

- With RAM, the chips' row says `PIA BAD` and the dead test stops on a
  fault. The PIA is checked first, before the OS chips: the test that
  tells an XL/XE from a 400/800, and the XL/XE's self-test ROM that its
  OS reading needs, go through the PIA's port B, so with the PIA bad the
  OS isn't judged, on any machine, and the row says
  `OS        NOT CHECKED`. So on an XL/XE an A0 fault shows as the
  PIA's, with its code (four long, one short) and "P I A bad", not as an
  OS fault (taken for a 400/800, its OS would read as three `UNKNOWN`
  chips, "rom bad"). On the 8 Mbit cartridge the round with the PIA bad
  keeps nothing in it and reads nothing from it: bank 1 is tested on its
  own (`BANK 1 $0000-$3FFF  OK`, or `NOT PROVED`), banks 2 and 3 say
  `NOT CHECKED (PIA)`, the sticks aren't read, and with bank 1 proved
  SPACE or START goes on (see **The keys**): the full diag then names the PIA at its
  start. The round's results play another chip's code if one is bad too
  (else they stay about 6 s in quiet); then each part's line follows, as
  with no RAM (the OS can't be read through a bad PIA, so its regions are
  read one by one), the PIA's last, round after round: its line, then its
  code (four long, one short, on POKEY and the console speaker together)
  and "P I A bad", then the next round. SPACE or START goes on from those lines
  too (bank 1 proved; a key already down when a line comes up is taken
  for one held from before and does nothing: let go and press again;
  none is read while the PIA's code plays), and their screens show only
  the title, the line and the keys row (and `MANY FAULTS: CHECK THE
  POWER SUPPLY` with several parts bad). An A0 or A1 that lets go after
  the start is met at the round's next words or by the next round's
  check: the row turns to `PIA BAD`. A PIA that fails a check during a
  round's results or its words, even once (a loose contact), makes the
  rest of that round the bad-PIA round: its screen (banks 2 and 3 `NOT
  CHECKED (PIA)`), its words, then the lines. The check reads the RAM
  results the round keeps in the PIA twice before it puts them back, so
  one misread there is a failed check too, never a bank's result
  (earlier 0.16 builds could turn a bad bank 2 into `DEAD TEST -- PASS`
  so). One that fails while the lines show is checked line by line,
  every frame: from there the lines' keys row may say `NO GO (BANK 1)`
  and the lines may go unspoken, as a bad-PIA round's lines do. The next
  round checks it again, so a PIA that comes and goes shows one way or
  the other round by round.
- With no RAM: bank 1 `NOT PROVED`, `MANY FAULTS: CHECK THE POWER SUPPLY`
  (bank 1 not proved and the PIA bad are two parts: see [Many faults at
  once](#many-faults-at-once-check-the-power-supply-first)) and "check the
  power supply", bank 1's code and "bank one bad"; then each part's line,
  unspoken (a line's words need the PIA), and the PIA's last,
  `PIA        BAD: REGISTER SELECT`, its code and "P I A bad"; then the
  next round, on any machine and any empty bus (with A1 broken too: up to
  version 0.16.12 the lines didn't come then, the sticks read through the
  PIA as held). `PIA        BAD` alone is any other fault: a PIA that
  doesn't keep what is written to it, or none there at all.
- **The full diag** checks the PIA too: just before its machine line,
  which then reads `FOUND: ? (PIA BAD)` (see [The top of every
  screen](#the-top-of-every-screen)), and on the cartridge again after
  the RAM test. The menu and the results page then name it on a line of
  its own (the cartridge `DEAD TEST         PIA BAD`, the boot disk and the
  32k+ tape `CHIPS             PIA BAD`), and the final result is a fault.
  An A1 or A0 that lets go while the
  suite runs shows where it next switches port B: the RAM under the OS
  reads `NOT CHECKED` (the summary is then not
  complete: yellow), and test 1's lines `NOT CHECKED (PIA)`, never an OS
  fault.

**A PIA fault can show as RAM BAD.** A select fault that reaches port B
can switch the self-test ROM in over $5000-$57FF or, on a 130XE, extended
RAM over $4000-$7FFF, so a RAM test reads something else there and calls
that RAM bad. On a real XL/XE with A1 stuck at 0 a value meant for a
control register lands in port B's direction register and can switch the
OS ROM out (with no RAM every OS line then reads `BAD BIT 0`) and, on a
130XE, extended RAM in. The machine's own OS can do the same on its way
up: by its code (not yet seen on a machine), a real XL/XE with A1 at 0
switches its own ROM out while it starts, so no tape or disk loads at
all (the cartridge's dead test starts before the OS touches the PIA).
So with a RAM fault in bank 2, or a machine that won't load anything,
read the PIA's line, at the round's end, before you change any RAM.

What to check, with a meter and the power off: A0 from the CPU to the
PIA's pin 35, and A1 to its pin 36. The PIA is A102 on a 400 or 800 (on
the console motherboard), U23 on an 800XL or 130XE. Checked on the
schematics: the 400's (the Atari 400/800 Field Service Manual, FD100001,
Figure 2-2A, page 2-4: A102's pin 35, RS1, joins A0 and pin 36, RS0,
joins A1:
<https://archive.org/details/atari400800fieldservicemanualmay1983>), the
800XL's (the 800XL Field Service Manual, FD100740, its schematic, scan
pages 35 and 36: U23's pin 35 is drawn as A0, pin 36 as A1:
<https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984>)
and the 130XE's (the Atari XE Field Service Manual, Figure 2-1: U23's
pin 35 A0, pin 36 A1:
<https://jsobola.atari8.info/DEREATARI/literatdere/Atari%20XE%20Field%20Service%20Manual.pdf>).
The 800's own motherboard schematic wasn't checked; its PIA answers at
the same addresses, which needs the same wiring.

The dead test keeps banks 2 and 3's results in the PIA (bank 1's is in
the processor), but on the 8 Mbit cartridge only once the PIA has passed
its check, the first thing in each round: a PIA that fails it is given
nothing to keep, only bank 1 is tested, and the round reads nothing from
it. A contact that lets go after the start is caught by the next round's
check, or at the round's next words. Earlier 0.16 builds, which kept the
results in a bad PIA, showed:

- **A0 not reaching the PIA:** banks 2 and 3 shared one result (bank 1's
  is in the processor), and with no RAM every line showed, but only the
  PIA's own was spoken (and on an XL/XE the C and D lines, by chance). In
  this build banks 2 and 3 say `NOT CHECKED (PIA)` and with no RAM the
  lines come, only the PIA's spoken.
- **A1 not reaching the PIA, from power-on:** a control register and a
  direction register are one. In this build the PIA's check finds it and
  nothing more is written to it; the round shows and comes round, and
  the lines after it come with no RAM too (up to version 0.16.12 they
  didn't: their screens read the sticks through the PIA, as held, and
  started the round again at the first line).
  Earlier 0.16 builds kept the RAM test's results in the PIA, so they and
  the dead test's own settings shared those registers: with the pin at 1
  the results landed in the PIA's control registers; at 0 the settings
  meant for the control registers landed on the results. With no RAM the
  screen showed RAM faults: zero page and the stack `BAD`, and the banks
  `BAD` instead of `NO RAM` (with the pin at 0, bank 2 `NO RAM` until the
  round's words had played). The round then got to the PIA's line about
  45 s after power-on on a 400/800 and 51 s on an XL/XE: `PIA        BAD:
  REGISTER SELECT`, "P I A bad"; and on the 8 Mbit cartridge again every
  round (about 51 s a round, 57 s on an XL/XE), whatever the machine read
  where there is no RAM (its empty bus: see [The dead test](#the-dead-test)).

  With RAM the screen went dark, a red border only, and one note
  sounded without end: its look at the sticks read the PIA's other
  registers, as up and down held. In this build the round with the PIA
  bad reads no stick, and the lines after a round check the PIA before
  every look at them; an A1 contact that lets go after the start, during
  a good round's results, still does that until the next round (a later
  version checks the PIA there too). So if the
  screen stays dark with one steady note, check A1 at the PIA's pin 36
  first.

### Logging the dead test on a PC (SIO2PC)

The 8 Mbit cartridge's dead test also sends its lines as plain text out
of the SIO port (the one the disk drive plugs into), so a PC with an
SIO2PC adapter can show and save them. You need nothing on the Atari,
and the dead test runs the same with nothing plugged in. It helps most
on a machine with no picture, and it leaves a log you can keep or send.

Only the cartridge's dead test sends it: "serial output would be limited
to the cart dead test which does not use the disk drive" (Mike). The
boot disk and the disk set load through that port, so it isn't free
there. The full tests after the dead test, the tapes and the standalone
8K dead test never send it either.

**Setting up PuTTY** (<https://www.chiark.greenend.org.uk/~sgtatham/putty/>),
or any serial terminal:

1. Close the disk-emulation program (AspeQt, RespeQt or another) first.
   It holds the adapter's COM port, and only one program can.
2. In PuTTY's Session page, set **Connection type: Serial**, **Serial
   line** to the adapter's COM port (`COM3`, say: Windows Device Manager
   lists it under Ports), and **Speed: 9600**.
3. Under Connection > Serial: **Data bits 8**, **Stop bits 1**, **Parity
   None**, **Flow control None**.
4. To save a log: Session > Logging > **All session output**, and a file
   name.
5. Click Open, then switch the Atari on with the cartridge in.

**What you get.** Each line ends with a carriage return and a line feed.
A good machine sends this about 5 s after power-on (6 s on an XL/XE),
and again each round:

```
DEAD TEST V0.16.1
RAM PASS
OS $D800   REV A/B, ANY      $6A5D766E
OS $E000   REV B NTSC        $D818F3E8
OS $F000   REV B NTSC        $C1690A9B
ANTIC OK  GTIA OK  POKEY OK  PIA OK
INPUT  KEY $--  CONSOL -  STICKS $--
VCOUNT TOP 130  GTIA FLAG NTSC  TRIES 1
DEAD TEST -- PASS
```

1. The title, with the version (the build number too: `V0.16.1` here).
2. The RAM result, one of:
   - `RAM PASS`;
   - `NO RAM` (nothing answers in bank 1);
   - `RAM: ZERO PAGE BAD`;
   - `RAM: STACK BAD`;
   - `RAM: BANK 2 BAD, BIT 4`: the first bad bank (1 to 3) and its
     lowest bad bit (0 to 7), the same one the beep code gives. The
     beep code counts a bit as its number plus 1, so bit 4 is five
     short beeps;
   - with the PIA bad, by bank 1 alone (the only bank tested then: see
     [The PIA's register selects](#the-pias-register-selects)): `RAM:
     BANK 1 PASS, 2-3 NOT CHECKED (PIA)` or `RAM: BANK 1 NOT PROVED (PIA
     BAD)`. Bank 1 proved, the lines come as a fault's with RAM (with
     the PIA the only part bad, when the round's results first show: its
     words are its own line's, after the round); not proved, as with no
     RAM at all (below).
3. Rows 9 to 15 of the screen, as they are there (a blank row is left
   out; text shown in inverse comes as plain text): the OS chips' lines
   with their CRC32s, the chips' row, the live input row, what ANTIC
   and GTIA measured, and with POKEY bad its part (`POKEY      BAD:
   RANDOM, TIMER 1`). They need one good RAM bank, so with no RAM at
   all they aren't sent.
4. The verdict, as row 20 of the screen has it: `DEAD TEST -- PASS`,
   `DEAD TEST -- FAULT` or, with two or more unrelated parts bad, `MANY
   FAULTS: CHECK THE POWER SUPPLY` (see [Many faults at once: check the
   power supply
   first](#many-faults-at-once-check-the-power-supply-first)).

**When they come:**

- **A pass:** every round, before its results first show. The screen
  is dark for a third of a second longer while they go out.
- **A fault with RAM** (a bad bank with another one good, a missing OS
  chip, a bad chip): every round, right before the fault is spoken. The
  screen is dark while the words play anyway; the lines go out at the
  start of that dark spell, which makes it a third of a second longer
  (2.7 s, say, where it was 2.4). So the first lines come about 14 s
  (an OS chip missing) to 16 s (a bad bank) after power-on, and again
  each round, about every 18 to 20 s (measured in the simulator). The
  screen never goes dark just for the console. No key is read while the
  lines go out: a tap that begins and ends inside that third of a second
  is missed, so press again.
- **No RAM at all:** the title, the RAM line and the verdict at the
  start of every round, then each line of [With no RAM at
  all](#with-no-ram-at-all) as its turn first shows it, exactly as on
  the screen:

```
DEAD TEST V0.16.1
NO RAM
DEAD TEST -- FAULT
OS $D800   REV A/B, ANY    PASS
OS $E000   REV B NTSC      PASS
OS $F000   REV B NTSC      PASS
ANTIC      OK
GTIA       OK
POKEY      OK
PIA        OK
```

Then the next round starts with the title again, about every 46
seconds on a 400/800.

**Good to know:**

- The screen is dark while lines go out, because the dead test can't
  draw it and send at once. With RAM that is always a moment it is dark
  anyway (before a pass's results; while a fault is spoken). With no
  RAM it is up to a twentieth of a second before each line, in the dark
  gap between two turns, and under a tenth at the start of a round.
- The rate is 9,623 baud on an NTSC machine and 9,535 on a PAL one, both
  close enough to 9600 for any PC.
- It needs POKEY: POKEY sends it. With `POKEY BAD: BEEPS ON THE SPEAKER`
  on the screen nothing is sent, nor on the screens that follow it with
  POKEY out. A POKEY that works only in part may
  send nothing or garbage, and the dead test goes on either way: it
  never waits for the port. A POKEY whose serial output alone is dead
  can't be seen at all from inside the machine (nothing reads the line
  back): the screen says `POKEY      OK` and the PC gets nothing.
- A disk drive left plugged in ignores the text. A drive acts only on a
  command sent with the port's COMMAND line low, and the dead test
  leaves that line high.
- It is for a real machine. On a MiSTer with the CPU turbo on, the
  bytes come faster than POKEY can send them, and some are lost.
- If you see nothing: check the COM port number, that the other program
  is closed, and that the adapter's cable is the SIO2PC kind (the PC
  receives on the Atari's DATA OUT, pin 5 of the SIO jack). If you see
  garbage, check 9600, 8 data bits, no parity.

(POKEY's serial port: the Altirra Hardware Reference Manual,
<https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>,
section 5.6: timers 3 and 4 joined on the 1.79 MHz clock run out every
AUDF + 7 cycles, p 105; the send clock is timer 4, at half its rate, p
115; a byte starts up to one bit's time after it is written, p 119; the
drives and the COMMAND line, p 118.)

### A key or button held down

A key, a console key or a joystick switch that sticks reads as a press that
never ends (a joystick switch connects its line to ground, so a pinched
cable or a bad port pin does the same). Nobody holds one while the machine
starts, so each program looks for one held then, and warns in the same
friendly way: three short "pew" beeps, like a toy ray gun, each with the
whole screen flashing bright orange, a little quicker each time. Never red,
never the fault buzz: it is a warning, not a fault.

The 8 Mbit cartridge's dead test does it at each round's start: a key,
START, SELECT, OPTION, a fire button or a stick (each port by itself), each only when its chip answers (not with
POKEY out), on the TV's sound and the console speaker together. With
bank 1 good, row 13 says `HELD:` and which, and that input is ignored for
the round while any other goes on (see **A key or button held down at the
start** under [The dead test](#the-dead-test)); with none left it goes on
by itself at the round's end (**Going on by itself**, there).

The cartridge's suite does it as it starts, after asking each chip (see
**A key counts only when its chip answers** under
[Keys](#keys)): a key, START, SELECT, OPTION, a fire button or a stick,
each only when its chip answers. It first waits, up to two seconds, for
every input to be let go (the key that left the dead test may still be
down), then looks 32 times in an eighth of a second, and an input down at
any of those looks is held: the same three pews
and orange flashes, the RAM test's row 21 says `HELD:` and which (`HELD:
START`, `HELD: KEY`, ...), and that key, or its group (the keyboard; the
console keys; the stick in that port), is ignored for the rest of
the run, so it never holds up a screen. A fire button held is warned of
and named (`HELD: FIRE`) and nothing is ignored for it: fire answers no
prompt, and the joystick test (4) then fails it as stuck (since
v0.16.29; before, START, SELECT and OPTION went with it and test 4
never read it, so it passed). Another key, or a stick, goes on;
with none left, each wait goes on by itself. The suite starts from what
the dead test found: an input held there, or on a chip that didn't answer
there, stays ignored though it has been let go. Each stick is looked at
by itself, so one held, or worn (its switch making and breaking: down at
any of the looks), is dropped alone and the stick in the other port is
still read (row 21 says `STK1` for port 1's, `STK2` for port 2's). An
input the dead test found held is named on row 21 and warned of like the
rest, let go or not (`KEY`, `STK1`, `STK2`; for a console key let go
since `CONSOLE`: the dead test's own row 13 said which).
An input that sticks later in the run is caught at the next wait for its
release: see **Let go of a key once it has acted** under [Keys](#keys).

The tapes and disks do the same since version 0.16.27, as each program
starts, after its PIA check (the boot disk: its RAM test's part, on an
8K machine too since v0.16.29). It is the dead test's input
test at the start of every tape and disk: each of the three chips is
asked first (POKEY for the keyboard, GTIA for the console keys and fire,
the PIA for the sticks; the sound, hello and controls tapes, which have
no RAM test screen to name it on, don't look at fire), then every input is looked at, each stick by
itself: the same pews and orange
flashes, `HELD:` on the RAM test's row 21 where there is one (the 16k and
32k+ RAM tapes, the boot disk), and the held key or group
ignored for the rest of the program. A key held while a tape loads is
let go by then. An 8k tape in two parts (every one but the sound tape)
does it twice: its first part before it loads the second (`HELD:` on its
`PART 1` screen), and the second as it starts, so a key or stick that got
stuck while it loaded is dropped too. The 8k RAM tape does it again at
each re-test, and its part 3.

Test 4 (joysticks) shows which line of a stick it is: it stays inverse
with your hands off, and the test fails with that port's number.

Don't hold a stick while switching on: that sets it off too, and so does a
controller that holds a line by itself (a driving controller, a
trackball).

## Every test, and where to find it

The boot disk and the cartridge have every test on their menu (above).
The tapes and the disk set have each one too. The columns are the RAM a
file needs, and each cell lists the cartridge, then the disks, then the
tapes. A machine can use everything in its own column and in the columns
to the left of it:

| Line | Test | 8K+ | 16K+ | 32K+ |
|---|---|---|---|---|
| 0 | RAM | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-01-ram.atr`, `diag-8k-01-ram.cas` | `diag-16k-01-ram.cas` | `diag-32k-xl-xe.cas` |
| 1 | ROMs (OS, BASIC, an XEGS's game, the program's self-check) | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-02-rom.atr`, `diag-8k-02-rom.cas` | `diag-16k-02-system.cas` | `diag-32k-xl-xe.cas` |
| 2 | keyboard | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-03-input.atr`, `diag-8k-03-input.cas` | `diag-16k-02-system.cas`, `diag-controls.cas` | `diag-32k-xl-xe.cas` |
| 3 | console keys | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-03-input.atr`, `diag-8k-03-input.cas` | `diag-16k-02-system.cas` | `diag-32k-xl-xe.cas` |
| 4 | joysticks | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-04-ports.atr`, `diag-8k-04-ports.cas` | `diag-16k-02-system.cas`, `diag-controls.cas` | `diag-32k-xl-xe.cas` |
| 5 | paddles | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-04-ports.atr`, `diag-8k-04-ports.cas` | `diag-16k-02-system.cas`, `diag-controls.cas` | `diag-32k-xl-xe.cas` |
| 6 | POKEY (sound) | `diag-cart-8mbit.bin`\*, `diag-disk.atr` and `diag-8k-05-sound.atr` (\* with 16K), `diag-8k-05-sound.cas` | `diag-16k-02-system.cas`, `diag-16k-03-hello.cas`\* | `diag-32k-xl-xe.cas` |
| 7 | GTIA/ANTIC (video) | `diag-cart-8mbit.bin`, `diag-disk.atr`, `diag-8k-06-video.atr`, `diag-8k-06-video.cas` | `diag-16k-02-system.cas` | `diag-32k-xl-xe.cas` |
| 8 | results and the final code | `diag-cart-8mbit.bin`, `diag-disk.atr` | `diag-16k-02-system.cas` | `diag-32k-xl-xe.cas` |
| 9 | memory test | `diag-8k-memtest.atr` (on 16K: the 16k one), `diag-8k-memtest.cas` (400/800 only) | `diag-cart-8mbit.bin`, `diag-disk.atr` (line 9 needs 16K), `diag-16k-memtest.atr`, `diag-16k-memtest.cas` | |

\* with the sampled "hello" (POKEY item 7); the others play every other
sound but that one.

Not on the menu: `diag-bascrc.atr` and `diag-bascrc.cas`, the BASIC check
on its own (see [BASCRC](#bascrc-the-basic-check-on-its-own)).

## Reading the results

### The top of every screen

The bar along the top names **what you loaded**, then the screen: for
example `DIAG-DISK  MENU`, `DIAG-CART  MENU`, or a tape's own name
(`DIAG-16K-02-SYSTEM  2 KEYBOARD`), with the version at the right.

The line below it is what the program **found**: `FOUND:`, the machine
type (400/800 or XL/XE), all the RAM it found (an 800XL shows 64K, a
130XE 128K), and PAL or NTSC. So the 32k+ tape on a 130XE shows
`DIAG-32K-XL-XE` on top and `FOUND: XL/XE  RAM 128K  NTSC` below.

The machine type is read through the PIA (an XL/XE's port B switches its
memory; a 400/800's is two joystick ports), so the program checks the PIA
first, just before it reads the machine, the way the dead test does: it
writes one register two values and reads back that one and the two it
could be mistaken for, with values that can't switch an XL/XE's memory
or start an interrupt whichever register a lost select line lands them
in. From a tape or a disk it reads the PIA's control registers before it
writes any. On the cartridge nothing at all is written to the PIA before
this check, so the test that tells an XL/XE from a 400/800 (it switches
the OS ROM out for a moment) runs only on a PIA that passed. With the
PIA bad the line names no machine, never a guess:

```
FOUND: ? (PIA BAD)  RAM 48K  NTSC
```

The RAM is what answers below $C000: with the PIA bad nothing switches
the OS out or a 130XE's banks in, so the RAM under the OS and the extra
banks aren't counted or tested, and test 1 doesn't read the OS (below).
On an XL/XE that is where a PIA select fault shows when you start from a
tape or a disk. It is a fault, but not the RAM's: the boot disk's and the
32k+ tape's menu and results page name it on a line of its own,
`CHIPS             PIA BAD`, and their final result is a fault (red, the
doom; no part's code: the tapes and disks have none), while the RAM
test's summary and its line 0 say what the RAM did. `diag-16k-01-ram` has
no menu, so its summary says it: `RAM PASSED  PIA BAD` in place of `ALL
PASSED` (`FAILURES` counts the PIA), red, the doom. So does the long
memory test of its own (`diag-16k-memtest`, its disks): its border is red
from the start, and with no RAM error it ends `RAM PASSED  PIA BAD` and
the doom (see [Memory test](#memory-test-line-9)). (From the cartridge the dead test
names the PIA first, round after round, and goes on only by SPACE or
START with bank 1 proved; see
[The PIA's register selects](#the-pias-register-selects). A select line
that lets go after that is caught here.)
Every program and disk has the check but these, which name the machine
as before: `diag-8k-01-ram`, `diag-8k-02-rom`, `diag-8k-03-input`,
`diag-8k-06-video` and `diag-8k-memtest` (tape or disk), the boot disk on
an 8K machine, and the cartridge's long memory test (line 9). The RAM
tape, the 8K memory test and the boot disk's 8K part have no room for
it; the ROM, input and video tapes have had the room since they load in
two parts, and get it in a later build; the cartridge's long memory test
goes by the cartridge's own start (see [Memory test](#memory-test-line-9)).

### Colours

The border colour tells you what's happening, even when the picture is
unreadable or the screen is switched off:

<!-- signals: colours -->

| | Colour | RGB (MiSTer NTSC) | Meaning |
|---|---|---|---|
| ![](img/color-green.png) | green | `#009B58` | alive (just after loading); everything passed |
| ![](img/color-green-flash.png) | bright green flash | `#4CE5AB` | a pass: the charge, then, 2 s later, one short high beep and flash per RAM bank or test that passed (in fours), again every 5 s |
| ![](img/color-yellow.png) | yellow | `#F0C55A` | testing (a test that paints its part's crumb shows that instead: see [The crumbs](#the-crumbs)). If it stays yellow and silent, the machine hung in that test. Memory test: an intermittent fault has been seen. At the end, with the notice (long, short, long, at one pitch): nothing failed, but not every test ran (or a cartridge hid some RAM). The same at test 1's result on the boot disk, the cartridge and the 32k+ tape when the RAM wasn't tested or had a fault (see [Only on RAM that passed](#only-on-ram-that-passed)), on the cartridge when its count of its banks was skipped (S, SELECT or left), there and at the end, and when the PIA didn't switch a ROM in (see [When the PIA doesn't switch](#when-the-pia-doesnt-switch)). `diag-8k-memtest` on an XL/XE: use `diag-16k-memtest` |
| ![](img/color-red.png) | red | `#891104` | a fault; the beep code follows |
| ![](img/color-red-flash.png) | bright red flash | `#D15D57` | a fault beep (see the beep code below) |
| ![](img/color-purple.png) | purple | `#AD3C9F` | waiting for you: a question to answer |
| ![](img/color-orange.png) | bright orange flash | `#C06A22` | at switch-on (the 8 Mbit dead test: at each round's start), with a "pew" beep: a key, button or joystick held down (see [A key or button held down](#a-key-or-button-held-down)) |
| ![](img/color-white.png) | white flash | `#F2EAF7` | with a sound like typing: a cartridge in the way, the RAM under it untested (see [A cartridge in the way](#a-cartridge-in-the-way)) |
| ![](img/color-black.png) | black | `#000000` | the short gap between two flashes, and the moment after you answer a question |
| ![](img/color-text.png) | light grey on black | `#CBC3D0` | the text screens |

<!-- /signals: colours -->

**Red border with a low tone on and off, straight after loading, and
nothing else:** the machine has less RAM than this tape needs. That isn't
a fault: use the set for its RAM (see
[Which tapes](#which-tapes-for-which-machine)).

#### The crumbs

Each part has a colour of its own, and each test paints the border with
its part's **crumb**, a dark shade of that colour, while it runs: **if it
stops, the border's colour says where.** When the result shows, its colour
(green, yellow, red, orange) or the code's flashes take the border back;
no crumb is ever one of those. The dead test on the 8 Mbit cartridge does
this for every test, every round (see **The border while it tests** in
[The dead test](#the-dead-test)); the suite does it for its RAM test,
test 1 and the cartridge's chip probes after its RAM test, wherever the
program has room (the boot disk's test 1 too since
v0.16.29). The standalone dead test has none: its border stays black
while it tests.

<!-- signals: parts -->

| Part | Its colour | Its crumb: the border while its test runs | The tests that paint it |
|---|---|---|---|
| RAM | red `$38` `#D15D57` (its codes) | darkest red `$30` `#290000` | the RAM test: the dead test's, every round, and the suite's |
| OS ROM | white `$0E` `#F2EAF7` | dark grey `$04` `#353336` | the dead test's OS reads (with no RAM: its machine test and each region's line); test 1 (the ROM test) |
| PIA | cyan `$AC` `#5DD8FF` | dark cyan `$A4` `#004875` | the dead test's PIA check (with no RAM: its line); the cartridge's chip probes after its RAM test |
| POKEY | pink `$4A` `#FD7FB6` | dark pink `$44` `#8B0A43` | the dead test's POKEY check (with no RAM: its line), its probes before each round's sounds, and a fault's words (from each phrase's start; a pass's words keep the border green); the cartridge's chip probes |
| ANTIC | blue `$86` `#3E5CD7` | dark blue `$84` `#0036AE` | the dead test's ANTIC check (with no RAM: its line); the cartridge's chip probes |
| GTIA | violet `$68` `#B060DF` | dark violet `$64` `#67219A` | the dead test's GTIA check (with no RAM: its line); the cartridge's chip probes |

<!-- /signals: parts -->

You never need colour to read a result: a result's colour comes with a
sound, and on a working screen with text as well. Each flash comes with
its sound (green and red a beep, white a click, orange a pew), steady
red comes with the doom, steady green with the charge, and steady yellow at a
result comes with the notice. Silent are: yellow while a test runs, the
crumbs, purple (unless the question is about a sound), black, and the
dead test's row colours (each row says its result in words). From the ROM
test on, with the picture confirmed, a code plays with the border
steady: the sound, no flash, until **F, OPTION** or a stick's up
switches to full-screen flashes.

### The beep code

Every flash comes with a sound, so you can read the code by eye or by ear.

<!-- signals: beepcode -->

| Sound | Flash | Meaning |
|---|---|---|
| the charge: four rising notes, da-da-da-DAH (twice for the final pass) | bright green | a pass |
| impending doom: three notes, dun dun DUNNN (C, C, then the F-sharp below: the tritone), then 1.4 s of quiet | bright red | a fail; any beep code follows |
| the notice: long, short, long, all at one level pitch (about 0.6, 0.2 and 0.6 s, 523 Hz) | steady yellow, no flash: yellow through its gaps too | not complete: the final result when nothing failed but not every test ran (skipped with X or S, or not run from the menu), or a cartridge hid some RAM: no pass yet. Test 1's own result too (the boot disk, the cartridge, the 32k+ tape), when the RAM wasn't tested or had a fault; and on the cartridge, test 1's and the final, when its count of its banks was skipped (test 1 then reads `SKIPPED`, not `PASS`). The RAM summary with bank 4 `NOT CHECKED` too (see [RAM test](#ram-test-line-0)) |
| typing: nine quick clicks, unevenly spaced | white | a cartridge in the way: at the start of the RAM test, and in place of the charge at its result (see [A cartridge in the way](#a-cartridge-in-the-way)) |
| long beep (about 0.6 s, 440 Hz) | bright red | group A: **where**, counted, in fours (6 is four, a gap, two). The RAM bank (1-4; the 130XE's extra banks are 5-8); after the marker, a chip or test 1 (see the codes below) |
| short beep (about 0.2 s, 880 Hz) | bright red | group B: **what**, counted, in fours. For RAM, the data bit, D0 = 1 up to D7 = 8 (D4 is 4 + 1); for test 1, the failed item's number |
| the marker: two quick high blips (about 0.1 s each, 780 Hz) | bright red | a chip or the ROM test, not the RAM: the code that follows is a part's or test 1's |
| the closer: a low, very long beep (about 1.2 s, 220 Hz) | bright red | the end of a code; with several faults, the end of each one's (each bad bit, each failed item, each bad bank is a code of its own, at most four a round) |
| short high beep (about 0.2 s, 780 Hz: the charge's last note) | bright green | after a pass, one per RAM bank or test that passed, in fours: 2 s after the charge, then again every 5 s |

<!-- /signals: beepcode -->

The pitches are POKEY's, on the TV's sound. The suite's beep codes and
these signals play on the console speaker too, at the same time (inside
a 400 or 800; mixed into the TV's sound on an XL/XE), so a machine
whose POKEY is out still beeps:

<!-- signals: speaker -->

| On POKEY (the TV's sound) | On the console speaker too | When |
|---|---|---|
| the start-up chirp: one rising sweep | three quick ticks in it | a program has started: it is running |
| typing: nine quick clicks, unevenly spaced | the same nine clicks | a cartridge in the way (see [A cartridge in the way](#a-cartridge-in-the-way)) |
| a low beep (220 Hz), on and off, 0.6 s each, for ever | the same, with it | straight after loading a tape: the machine has less RAM than the tape needs |
| a low tone (220 Hz), steady, until SPACE, START or a stick's right | a low tone (about 240 Hz), with it | the boot disk: a sector that won't read (see [From the boot disk](#from-the-boot-disk)); an 8k tape's or disk's second part that won't read (see [Cassettes](#cassettes)) |
| the codes, the charge, the doom, the notice | each beep at one pitch, about 980 Hz: the lengths are the code | the results (the tables above and below) |

<!-- /signals: speaker -->

On the speaker the codes' beeps are all at one pitch: there the lengths
are the code. The closer (1.2 s) is twice a long beep, so it can't be
taken for one there. Some images have no room for the start-up chirp's
ticks and play the chirp on POKEY alone, as version 0.15 did:
`diag-8k-01-ram`, `diag-8k-02-rom` and `diag-8k-memtest` (tapes, and
their disks in the disk set). (The dead test
uses the speaker only with POKEY out: see **With POKEY out** in [The
dead test](#the-dead-test).)

A fault plays as: the doom and 1.4 s of quiet, then the fault's code:
long beeps (where), 1.4 s, short beeps (what), 1.4 s, the closer. A count
above four comes in fours: four, a 0.6 s gap, the rest. Example: **doom,
long, long, short ×4, short, closer** = bank 2, bit D4. With several
faults, each is a code of its own with its own closer, 1.4 s after the
one before (each bad bit, each failed item of test 1, each bad bank in
the final result), at most four a round: the screen has the rest. A
chip's code and test 1's start with the marker, two quick high blips:
a part, not the RAM.

<!-- signals: suitecode -->

| The fault | Marker | Long beeps (in fours) | Short beeps (in fours) | Tones |
|---|---|---|---|---|
| A RAM bank's bad bit (each bad bit a code of its own) | none | the bank, 1-8 | the bit + 1 (D0 = 1, D4 = 4 + 1) | the RAM test's: 440 Hz long, 880 Hz short |
| Test 1, a failed item (each a code of its own) | 2 blips | 2 | the item's number, 1-8 (see [Failed item numbers](#failed-item-numbers)) | the ROM test's, lower: 330 Hz long, 660 Hz short |
| The final result: a bad RAM bank (each a code of its own) | none | the bank, 1-8 | none: the closer follows | the RAM test's |
| The final result, the cartridge: the PIA bad | 2 blips | 4 | 1 | the ROM test's |
| ... POKEY | 2 blips | 4 + 2 | 1 | the ROM test's |
| ... ANTIC | 2 blips | 4 + 3 | 1 | the ROM test's |
| ... GTIA | 2 blips | 4 + 3 | 2 | the ROM test's |
| A tape or disk that didn't load correctly (its checksum, straight after loading) | none | 1 | none: the closer follows | the RAM test's |

<!-- /signals: suitecode -->

The start-up chirp (one rising sweep, green, as a program starts) says
only that the program is running. Some images have no room for the
newer sounds and keep the older ones (as in version 0.15): the 8K
standalone dead test plays its closer 0.6 s long, with 0.4 s of quiet
after the doom, and version 0.15's codes (see [The dead
test](#the-dead-test)), and `diag-8k-03-input` (tape, and its disk in
the disk set) plays the start-up chirp, not the notice, when not every
test ran. `diag-8k-02-rom` and `diag-8k-memtest` (tapes, and their disks
in the disk set) play the codes as version 0.15 did: a bank's bad bits
as one code (its long beeps once, then each bit's short ones, a pause
after each, one closer), test 1's failed items as one code (one long
beep, each item's number in short ones, no marker), every count straight,
every code each round, the pass beeps straight, and a bad load's code
with 1 s before its closer, not 1.4 s. The boot disk plays the codes as
above everywhere since v0.16.29 (test 1's own result and
an 8K machine's RAM summary played the older ones up to v0.16.28); only
the 8K machine's RAM test's own bad load keeps the 1 s.
Version 0.15 also played the pass's beeps per bank long and at 440 Hz,
the fault's "where" beep.

Only the RAM and the ROMs have a beep code: they are what a machine with
no picture can still tell you about.
- **The RAM test** runs first, before anyone has said they can see the
  screen. A fail flashes the border with every beep, holds red for 3 s and
  plays again, over and over, until you go on (SPACE, START or a stick's
  right): each bad bit a code
  of its own (its bank's long beeps, its bit's short ones, the closer),
  the first four each round. A pass plays the
  charge, then, 2 s later, one short high beep and green flash per bank
  (in fours: a 130XE's eight are four, a gap, four),
  again every 5 s, until you go on. With
  a cartridge in the way and no fault: the typing, in white, instead.
- **The ROM test** (test 1) plays its code once, lower than the RAM's: for
  each failed item, the marker (two quick high blips), two long beeps
  (330 Hz), the item's number in short beeps (660 Hz: item 3 is three
  short), then the closer. Two long, not one: test 1's items aren't the
  dead test's OS chip parts, whose code is the marker, one long and the
  part (the table in [The dead test](#the-dead-test)).
  T, SELECT or a stick's down plays it again. On the boot disk, the
  cartridge and the 32k+ tape, with no fault but the RAM not tested, or
  after a RAM fault, its result is steady yellow and the notice,
  not the charge (see [Only on RAM that passed](#only-on-ram-that-passed)).
  So is the cartridge's with its count skipped (`TEST 1 SKIPPED`).
- **Every other test** only shows its result: a pass plays the charge, a
  fail the doom. Both wait for SPACE, START or a stick's right (green or
  red border).
- **The final result**, after any failed test, plays the doom, then a
  code only for ROM and RAM faults, each a code of its own ending with
  the closer: for each of test 1's failed items, the ROM test's (the
  marker, two long beeps at 330 Hz, the item's number in short beeps);
  for each bad RAM bank, its number in long beeps at the RAM's pitch
  (440 Hz; bank 6 is four, a gap, two) and no short ones; the first four
  codes. The other tests have no code
  there: a fail of one of them alone gives the doom alone. On the
  cartridge a chip that its check after the RAM test found bad makes the
  final result a fault too, and after the ROM's and RAM's codes (four a
  round in all) comes the chip's as the dead test plays it, at the ROM
  test's pitches: the marker, then four long beeps for the PIA, four and
  two for POKEY, four and three for ANTIC and GTIA, then one short (GTIA
  two), then the closer (the table above). Only the first bad chip's, in
  the order ANTIC, GTIA, POKEY, the PIA; the results page names them all.
- From the ROM test on the border stays steady and nothing repeats, until
  **F, OPTION** or up switches to full-screen flashes: the flashing and repeating
  come back while the text is off.

Two codes come straight after loading a tape, with no picture: the doom,
one long beep, then the closer means the tape didn't load into RAM
correctly (a bad image checksum; see [When something
fails](#when-something-fails)),
and only a low beep (220 Hz), on and off (on the console speaker too),
means it needs more RAM than the machine has; from the long memory test
(`diag-16k-memtest`, the cartridge's and the boot disk's line 9) it means
the page of RAM the test keeps its own notes in is bad (since
v0.16.29; before, it hung there, silent).

The test numbers are the same on every tape, disk and the cartridge: 0
RAM, 1 ROMs, 2 keyboard, 3 console keys, 4 joysticks, 5 paddles, 6 POKEY,
7 GTIA/ANTIC. (Before version 0.5, 4 was POKEY, 5 joysticks, 6 paddles,
and the RAM was 8.)

### Failed item numbers

A failed test shows `FAIL` and numbers: the items of that test that
failed. The results screen says `NUMBERS AFTER FAIL = FAILED ITEMS`.

| Test | Items |
|---|---|
| 0 RAM | the 16K bank: 1-3 main RAM, 4 the RAM under an XL/XE's OS, 5-8 a 130XE's extra banks |
| 1 ROMs | 1 the OS reads differently from one read to the next; 2 BASIC (a cartridge, or built in) matches no revision (failing, reads differently, or not BASIC); 3 an OS ROM matches no Atari revision (unknown, or a named replacement); 4 the character set reads differently twice; 5 OS chips from different revisions; 6 the program's own self-check failed (the tape, boot disk or cartridge); 7 an XE Game System's built-in game matches no known one, or reads differently twice |
| 2 Keyboard | 1 a key was already down at the start (stuck); 2 keys never pressed |
| 3 Console keys | 1 START, 2 SELECT, 3 OPTION never seen; 4 the speaker tone not heard |
| 4 Joysticks | the port, 1-4: a line was already active at the start (stuck) |
| 5 Paddles | the paddle, 1-8: it didn't read as unplugged in the open-input check |
| 6 POKEY | 1 timer 1's interrupt; 2 random numbers; 3-6 voice 1-4 (scale and hiss); 7 the sampled "hello" (cartridge; with 16K the boot disk and the disk set's sound disk; `diag-16k-03-hello`); 8 timer 4's interrupt (the timer the serial port's clock runs on, voices 3 and 4 joined) |
| 7 GTIA/ANTIC | 1 the ramps or the sprites look wrong; 2 the display modes look wrong |

A test that couldn't run because its part is out has no items: its line
says `NOT TESTED` and the part (see **A key counts only when its chip
answers** under [Keys](#keys)), and the
final result counts it as not run.

**No frame clock** (tests 2 to 6): the test times itself by frames,
counted by ANTIC's line counter (VCOUNT); when a frame never comes round
(ANTIC's fault, or what feeds it) the processor counts each frame instead
and the test runs: never a fail for the clock. (Up to version 0.16.26 a
tape's or disk's test failed then, item 8, `TEST n FAIL, NO FRAME CLOCK`,
and `diag-8k-03-input` waited for ever; item 8 of test 6 was that
there.)

### Where to read more

How the beeps and colours were chosen: what other machines' tests do, and
what is known about telling sounds and colours apart; and the chips' own
data sheets.

- **Other machines' beep codes.** IBM's, AMI's and the early Macs':
  <https://en.wikipedia.org/wiki/Power-on_self-test>. AMI's codes:
  <https://www.thomas-krenn.com/en/wiki/AMI_BIOS_Beep_Codes_Overview>.
  Award's: <https://www.ionos.com/digitalguide/server/know-how/bios-beep-codes/>
  and <https://kb.iu.edu/d/afzy>. Phoenix's beeps in groups:
  <https://forum-en.msi.com/faq/article/printer/bios-beeps-and-codes>.
- **Commodore.** The C64 dead test cartridge's flashes, one count per
  chip: Ray Carlsen's readme,
  <https://portcommodore.com/rcarlsen/cbm/misc%20info/diagcart/dead%20test%20cart/readme.txt>,
  and the manual (a scan):
  <https://ftp.funet.fi/pub/cbm/manuals/peripherals/C64_Dead_Test_Diagnostic_Manual_(1988-Jan).pdf>.
  The Amiga's colour per failing part:
  <https://ftp.fau.de/aminet/docs/hard/errormessages.txt> and
  <https://amigalove.com/viewtopic.php?p=1805>.
- **Atari.** The XL/XE's self-test, green good and red bad: the 800XL
  service manual,
  <https://ia800207.us.archive.org/25/items/Atari800XLServiceManual/Atari%20800XL%20Service%20manual_text.pdf>,
  and <https://atariage.com/forums/topic/277144-800xl-memory-test-all-green-but-only-40-boxes/>.
  The SALT cartridges:
  <https://forums.atariage.com/topic/121900-atari-400800-salt-diagnostic-cartridge-rev205>
  and <https://forums.atariage.com/topic/194736-super-salt-diagnostic-carts/page/4>.
- **Apple.** The chime against the chimes of death:
  <https://en.wikipedia.org/wiki/Macintosh_startup>. Later Macs' beeps in
  ones and threes with a long gap: <https://support.apple.com/en-us/102210>.
- **How the ear tells sounds apart.** Rhythm before pitch: Brewster's
  earcon guidelines, <https://www.dcs.gla.ac.uk/~stephen/earcon_guidelines.shtml>,
  and Brewster, Wright and Edwards, CHI 1993,
  <https://www.dcs.gla.ac.uk/~stephen/papers/CHI93.PDF>. Counting beeps
  in groups: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8255385/>.
  Morse's 1 : 3 lengths and 1 : 3 : 7 gaps (ITU-R M.1677):
  <https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-0-200405-S!!PDF-E.pdf>.
  Urgency (Patterson 1982):
  <https://www.pdn.cam.ac.uk/system/files/documents/AuditoryWarningSystems_CAA82017.pdf>.
- **Colour for colour-blind eyes.** Wong 2011:
  <https://www.nature.com/articles/nmeth.1618.pdf>. Safe palettes:
  <https://mk.bcgsc.ca/colorblind/palettes.mhtml>.
- **The PIA's registers.** The Rockwell R6520 data sheet (the 6520's
  second source: the same registers): how its two select pins pick each
  register, the control registers' bits, and its reset, which clears
  every register (so port B's latch starts at 0 on a real machine):
  <https://git.applefritter.com/Apple-2-HW/AppleIIMouse/raw/branch/master/6520.pdf>.
  Port B as the XL/XE's memory controller: the Altirra Hardware Reference
  Manual, pp 35-37,
  <https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>.
- **POKEY's parts.** The Altirra Hardware Reference Manual's POKEY
  chapter,
  <https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>:
  its random numbers held at $FF while SKCTL is 0 (p 103), from nine
  cycles after (p 112); its four timers, 3 and 4 joined, and their
  interrupt bits, which STIMER doesn't clear (pp 108-109, 123), and which
  read 1 while their interrupts are disabled (p 123: how the dead test,
  and the cartridge's suite as it starts, tell a POKEY's keyboard they
  can trust, with timer 4 dead, from a bus that reads anything; and how
  test 6 on the cartridge asks timer 4, item 8, as the dead test does); the serial port (section 5.6), whose output goes
  only out of the SIO jack, so the machine itself can't check it; the
  keyboard's status, SKSTAT ($D20F: bit 2 low while a key is down, bit 3
  while SHIFT is, the serial port's and the keyboard's error bits latched
  low), whose exact $FB, read three times running, is the only thing that
  stops a spoken word (a key without SHIFT; a bus with no POKEY reads $FF
  or anything).
- **GTIA's console keys.** CONSOL's bits 0-2 are a port: a 1 written
  there pulls the key's line low, so it reads pressed whatever the key,
  and a 0 lets it go (the Altirra Hardware Reference Manual, pp 158 and
  436,
  <https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>):
  how the dead test, and the cartridge's suite as it starts, check that
  GTIA answers before they read START, SELECT, OPTION or a fire button
  (its lines pulled low must read 0, let go one must come up; a bus with
  no GTIA does neither).
- **A key or button held down.** The dead test's `HELD:` reads the
  keyboard's "a key is down" bit (SKSTAT bit 2: POKEY's parts, above),
  START (CONSOL bit 0) and the
  triggers (TRIG0, TRIG1: pp 158 and 436, above), and both sticks as port
  A's pins, each port's four by itself (the R6520 data sheet, above: a
  port A read gives the pins, so a switch closed to ground reads 0
  whatever the port's register holds).
- **The power supply.** The 800XL's resin-filled supply ("ingot",
  C061982) failing high and taking chips with it, as owners report it:
  <https://forums.atariage.com/topic/293810-ingot-power-supply-garbage-can/>,
  <https://forums.atariage.com/topic/217507-bad-power-supply/> (8 to 9 V
  measured) and
  <https://classic-computers.org.nz/blog/2010-08-29-restoring-an-atari800XL.htm>
  (bad RAM traced to the supply). The supply plug's pins:
  <https://www.atarimania.com/faq-atari-400-800-xl-xe-what-are-the-pinouts-for-the-various-connectors-on-the-atari_16.html>.
  ANTIC refreshing the RAM: the Altirra
  Hardware Reference Manual's ANTIC chapter,
  <https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>.
- **ANTIC's line count.** VCOUNT reading one past its end (131 on NTSC,
  156 on PAL) on one cycle of the frame's last line, cycle 111, and 0 from
  the next: the Altirra Hardware Reference Manual's section 4.10, "End-of-
  frame anomaly" (p 78),
  <https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf>.
  Its line sync, WSYNC, lets the processor go on at cycle 105 of the line
  and VCOUNT steps at cycle 111 (the same manual; Altirra's own kernel
  notes it), so a read right after a sync sees the line's count: how the
  dead test checks the words' clock with POKEY out (VCOUNT standing and
  stepping by one, line after line).
- **The voice.** The spoken words are Kokoro-82M's voice af_heart (an
  open text-to-speech model, Apache-2.0):
  <https://huggingface.co/hexgrad/Kokoro-82M>; it turns text into sounds
  with misaki: <https://github.com/hexgrad/misaki>.
- **The one-bit speaker.** The Atari's keyboard speaker (ROM magazine,
  1984): <https://www.atarimagazines.com/rom/issue4/keyboard_speaker.php>.
  CONSOL bit 3, and the XL/XE's through the TV:
  <https://www.atariarchives.org/cfn/05/07/0018.php>. The PC speaker's
  one bit: <https://en.wikipedia.org/wiki/PC_speaker>. Speech cut to two
  levels (Licklider and Pollack 1948):
  <https://scilit.com/publications/ce7405bef9d9572218757c2983bfd8b7>,
  and a later review: <https://pmc.ncbi.nlm.nih.gov/articles/PMC2792325>.

## The tests, screen by screen

The pictures come from the project's simulator, with the MiSTer Atari800
core's NTSC palette and a real Atari OS font; a real TV or monitor may
differ a little. Most are from the tapes: the boot disk, the cartridge and
the tapes show the same test screens, only the name in the title bar
changes, and the cartridge shows them in its own font (the dead test's,
so it needs nothing from the OS ROM), not the OS's. The RAM test is where
they differ most: the boot disk on 16K or more runs the 16k tape's
one-load test (on less, see
[From the boot disk](#from-the-boot-disk)), and the boot disk and the
cartridge end it on a summary like the 32k+ tape's, which goes on to the
ROM test by itself (see [The 32k+ tape](#the-32k-tape-diag-32k-xl-xe)).

### RAM test (line 0)

There is no separate picture check: the RAM result screen is it. Its code
keeps flashing and beeping until you go on (SPACE, START or a stick's
right), and going on says you can see it.

**Testing.** Each 16K bank is tested in turn; the screen says which. On a
machine with a lot of RAM this takes a few minutes. On the cartridge, the
boot disk and the 32k+ tape, S, SELECT or a stick's left skips it (each
only while its chip answers: `S/SELECT/←=SKIP` on row 23), and row 21
says `HELD:` and which key or button was down as the suite started (see
[A key or button held down](#a-key-or-button-held-down)).

![RAM test running](img/ram-02-testing.png)

1. What the program found: the machine, its RAM and video standard, the
   character set's checksum and where it put the screen.
2. The bank being tested now.

**Result** (the 8k tape, and the 32k+ tape after the main RAM; the 16k
tape goes straight on to its summary). On the 8k tape with 16K and up,
SPACE, START or a stick's right goes on to the rest of the RAM test (its
part 3, `LOADING...`), and R, OPTION or left runs this part again; on an
8K machine it is the end (`PART 3: 16K ONLY. NEXT: DIAG-8K-02-ROM` on row
18), and R, START or right runs it again.

![RAM test passed](img/ram-03-pass.png)

1. How to read the code.
2. One line per 16K bank: PASS, FAIL, or NOT FOUND (no RAM there).
3. The overall result.
4. The keys (see [Keys](#keys)).

On an XL/XE the RAM under the OS is switched in through the PIA's port
B. The test first reads the port: the OS must read as in (bit 0 at 1),
and after the switch as out. If either isn't so, the port isn't
working as a port (the PIA lost a select line), and the summary's line
says so instead of guessing that there is no RAM there:

```
7 BANK 4 $C000-$FFFF      NOT CHECKED
```

The summary is then not complete: its last line
says `RAM PASSED  BANK 4 NOT CHECKED (PIA)`, never `ALL PASSED`, and the
result is steady yellow with the notice, long, short, long (as when not
every test ran), not red: the RAM isn't at fault. (On the cartridge
the chips' check after the last bank names the PIA for the menu, below.
`diag-8k-01-ram` doesn't have the
check: on its part 3 a switch that fails still reads `NOT FOUND`.)

When a bank fails, its line shows the bad data bits:

![RAM test failed](img/ram-05-fail.png)

1. How to read the code.
2. The failed bank and its bad bits. On an 800XL each data bit is one RAM
   chip; see [When something fails](#when-something-fails).
3. The overall result. The border flashes red with the code: here long ×1
   (bank 1), short ×5 (bit D4).
4. The keys, as on a pass.

**Summary** (machines with 16K or more). Next the tape tests the RAM it
ran in itself (the "loader area"), then on an XL/XE the RAM under the
operating system and, on a 130XE, the four extra banks. Then it shows
everything. The 8k tape's part 3:

![RAM summary, 8k tape](img/ram-04-summary.png)

1. Low RAM and the display checks.
2. Every bank, and the area the tape itself ran in. On an XL/XE also the
   RAM under the OS, and on a 130XE the extra banks.
3. The number of failures and the next tape.
4. R, START or a stick's right runs this part's tests again; T, SELECT or
   down plays the tones again; F, OPTION or up switches to the flashes.

**The chips again, on the cartridge.** After the last bank and before
the summary, the cartridge's suite checks the chips again as
the dead test does, so a chip the dead test called bad is found again even
when a key went on past it: ANTIC (VCOUNT counts to the frame's end),
GTIA (its PAL/NTSC flag must agree with the frame ANTIC makes, and a
player over the text must collide with the text, and with nothing once
cleared, on eight reads running each: a GTIA that isn't there, whose
registers read whatever is on the bus, can't pass it by chance; not
checked with no picture or with ANTIC bad), POKEY (its random number and
its timers) and the PIA (its registers answer as a PIA's; it reads them
before it writes any, so a PIA that has lost a select line can't switch
an XL/XE's memory around). The summary says nothing of them: it, its
border, its sound and its count of failures are the RAM's alone, and so is
line 0 on the menu and the results page. The chips found bad have a line
of their own there, under the tests, every one named in that order:

```
DEAD TEST         POKEY PIA BAD
```

With none bad there is no such line. The final result is then a fault,
with the first bad chip's code (see [The beep code](#the-beep-code));
test 1 still passes on its own (or isn't judged after a RAM fault, as
always). The check runs too when the RAM test is skipped, and on the way
back from the long memory test, so the line is there then as well. It runs
from a bank of
the cartridge's own; it takes about 0.15 s. The tapes and
the disks have no chip check after their RAM test: the boot disk and the
32k+ tape show what their PIA check at the boot found on the same line,
`CHIPS             PIA BAD`.

`diag-16k-01-ram` does it all in one load: it tests its own RAM page by
page, moving each page into the screen (the top rows show a jumble for a
moment), testing it and putting it back:

![RAM summary, 16K tape](img/16k-01-summary.png)

1. Low RAM and the display checks.
2. Every bank, and the area the tape itself ran in.
3. The number of failures and the next tape. A failure shows its first bad
   address and bits, with a hint (one bit: one RAM chip).
4. R, START or right runs the whole RAM test again; T, SELECT or down
   plays the tones again; F, OPTION or up the flashes.

### A cartridge in the way

A cartridge (BASIC, or any other) switches off the 8K of RAM it sits over,
$A000-$BFFF, and nothing can switch it back on. So when the RAM reaches
the cartridge (a 48K 400/800, or any XL/XE but a 16K 600XL), the RAM test
can't test all of it, and says so:
- at the start, white flashes and a sound like typing (on the console
  speaker too); then it tests the RAM it can reach.
- A fault there is reported as ever: red, the code, `FAIL`.
- With no fault it never says PASS. Bank 3's line says `CART IN WAY`, the
  result line `CARTRIDGE IN: $A000-$BFFF NOT TESTED` (a tape's summary
  still names the next tape below it), and the result plays the typing
  again, in white, instead of the charge.
- On the menu, line 0 says `CART IN WAY`, and the final code is the
  partial one (steady yellow and the notice).

![RAM summary with BASIC in](img/ram-06-cartway.png)

1. Bank 3: its top 8K sits under the cartridge.
2. The line in place of `ALL PASSED`, and the next tape.

Take the cartridge out and test again; check BASIC on its own with
[BASCRC](#bascrc-the-basic-check-on-its-own). (A 40K 800 with a
cartridge in gets the warning too: the test can't tell it from a 48K one.)
The diag cartridge never warns: it switches itself off to test the RAM
under it.

### ROMs (test 1)

The test reads every ROM chip, works out its CRC32 checksum and looks it
up in a table of Atari's own ROMs (published tables, see
[DEVELOPMENT.md](DEVELOPMENT.md), not any one machine's).

![ROMs on a 400/800](img/rom-01-400.png)

1. The 400/800's three OS chips, each named on its own, with its CRC32. A
   repaired board can have chips from different revisions; the test spots
   that (item 5). A known replacement chip (Newell's FastChip and OSN
   6.01, AltirraOS) shows its name in inverse, and counts as item 3.
2. The program checking itself against a CRC32 the build stored in it:
   the tape (or the boot disk's test) as it sits in RAM, or the
   cartridge's program banks. `SELF-CHECK FAILED` (item 6) means the copy
   in RAM has changed since it loaded (bad RAM under it), or the
   cartridge's ROM has.
3. BASIC: a BASIC cartridge, if one is in, and its revision (see
   [BASIC cartridges](#basic-cartridges)); `NONE` without one, and always
   on the diag cartridge, which takes the slot itself. Here one is in, so
   the `FOUND:` line says `RAM 40K`.
4. The character set's checksum.
5. The result and the keys. It waits, so you can read the names: on
   `diag-8k-02-rom` it is the end of the tape (R, START or right runs it
   again; T, SELECT or down the tones; F, OPTION or up the flashes);
   elsewhere SPACE, START or right goes on.

On an XL/XE the OS is one 16K chip, named as a whole:

![ROMs on an XL](img/rom-02-xl.png)

1. The OS. `UNKNOWN` (in inverse) means it matches no ROM in the table:
   a patched, failing or badly seated chip, or another OS. A well-known
   replacement OS (Omnimon XL, QMEG-OS, AltirraOS and others) shows its
   name instead, also in inverse: it isn't Atari's, so it counts as item
   3 too. `diag-8k-02-rom` (tape and disk) and the boot disk have no room
   for the XL/XE replacements' names: there they show `UNKNOWN`.
2. The self-check, as above.
3. BASIC, built into the XL/XE (or a cartridge in its slot), and its
   revision (A, B or C). `UNKNOWN` is a fault (item 2): the built-in ROM
   is always one of them. `NONE` on a 1200XL with no cartridge in.
4. The character set's checksum.
5. The result and the keys.

#### Every chip read 16 times (with RAM)

Mike: "in crc32 it should also check stability", and later: "harden the
redundant crc8 test ... for roms only maybe more passes". The test reads
each OS chip 16 times, each read after a short wait of its own (the
cartridge, the 16k system tape and the 32k+ tape; the 8K ROM tape, its
disk and the boot disk have no room for it and read the OS twice), and
BASIC and an XEGS's game twice. Reads that don't agree mean the chip
doesn't give the same bytes every time: a failing chip, a dirty or loose
socket, or a bad data line. A failing chip's bit can hold one value for a
second or more and then the other, so two reads close together can agree;
16 spread over several seconds catch it. With no RAM (the dead test) each
byte is read twice in a row instead, and every round reads again.

- That chip's line says `UNSTABLE` (in inverse) in place of its name,
  even when one of the reads matched a known ROM. The other chips keep
  their names, for example on an 800: `OS $D800   REV A/B, ANY`, `OS
  $E000   UNSTABLE`, `OS $F000   REV B NTSC`. The first read that
  doesn't agree ends the reads. The CRC32 shown is the last read's on the
  cartridge, the first read's on a tape or a disk (below).
- The items are the ones an unknown chip gets: an OS chip item 1, BASIC
  item 2, the game item 7. The beep codes don't change.
- On an XL/XE an unstable OS shows its two halves as well (`OS $C000` and
  `OS $E000`), each named or `UNSTABLE`: on a 1200XL they are its two
  chips, on the others they show which half the bad bytes are in.
- A cartridge that is there for the first read and gone for the second
  is `UNSTABLE` too: push it home and clean its contacts.
- A chip that reads the same twice but matches no ROM in the table is
  `UNKNOWN`, as before.

How each program reads again (the build prints it, with the bytes each
has free):

- **The cartridge reads the CRC32 again.** Its table makes the CRC32
  quick, so another one is the faster way.
- **The tapes and the disks** work the CRC32 out a bit at a time, which
  is slow. There the first read also makes a CRC-8 of the same bytes,
  and each later read makes only the CRC-8, in about a sixth of the
  time; the CRC-8s are compared (Mike: "crc8 is sufficient"). A CRC-8
  never misses one flaky bit, and misses a jumble of changes only once in
  256.

| Program, machine | Test 1, the OS read twice | Test 1 now |
|---|---|---|
| the cartridge (the CRC32 16 times), a 400/800 | 21.8 s | 26.2 s |
| the cartridge, an XL/XE with BASIC | 22.6 s | 29.6 s |
| the cartridge, an XEGS (its game too) | 23.1 s | 30.0 s |
| `diag-16k-02-system` (a CRC-8 riding the CRC32, 16 times), an XL/XE with BASIC | 8.9 s | 15.1 s |
| `diag-32k-xl-xe` (a CRC-8 riding the CRC32, 16 times), an XL/XE with BASIC | 9.0 s | 15.8 s |
| `diag-8k-02-rom` (tape or disk; a CRC-8 riding the CRC32, twice), a 400/800 | 3.8 s | 3.8 s |
| `diag-8k-02-rom`, an XL/XE with BASIC | 7.5 s | 7.5 s |
| the boot disk (a CRC-8 riding the CRC32, twice), an XL/XE with BASIC | 7.3 s | 7.3 s |

(Measured in the simulator, a good machine, from test 1's page to its
result line; a tape's or disk's own load is not in them. The OS reads are
under 10 s a chip and 30 s in all, Mike's limit. The 32k+ tape's screen
blinks off once for each of the XL/XE's reads, while it reads the
self-test part.)

The cartridge's 20 s is its own count (above), which S, SELECT or left skips
(the result then reads `TEST 1 SKIPPED`).

#### Only on RAM that passed

Mike's rule: "rom should be tested for pass/unknown/unstable all without
ram, crc32 only if ram is stable." The checksum is worked out in RAM, so
one made in RAM that failed its test proves nothing about the ROM. Test 1
looks at what the RAM test (line 0) found, where it runs in the same
load (the boot disk, the cartridge and the 32k+ tape):

| The RAM test | Test 1 |
|---|---|
| ran and passed | reads every ROM, as above |
| found a fault, and you went on | reads no ROM at all. Every ROM line says `NOT JUDGED: RAM FAULT`, row 20 says `THE DEAD TEST JUDGES THE ROM WITH NO RAM`, and the result line `TEST 1 NOT JUDGED: RAM FAULT`. Steady yellow and the notice: not every test ran. The menu shows test 1 as not run (`-`), and the final result plays the RAM's code. Fix the RAM first; the cartridge's dead test reads the ROMs with no RAM at all |
| skipped with S | reads every ROM and names them, and row 20 says `RAM NOT TESTED`. Even when every ROM matches, its result (and the final one) is steady yellow and the notice, not the charge. The line still reads `TEST 1 PASS`: this isn't a skip of test 1, whose checksums all ran (`SKIPPED` is only for the cartridge's count cut short) |

- **Run again:** test 1 run again from the menu after the RAM test, run
  again too (line 0), found a fault is NOT JUDGED as above, and its
  earlier result goes: its line on the menu and the results page is `-`.
- **The self-check** (`SELF-CHECK`: the cartridge's check of its own
  banks, the boot disk's and the 32k+ tape's of their own copy in RAM)
  follows the same row: after a RAM fault it isn't run either.
- **The separate-load tapes and disks** (`diag-8k-02-rom`, the tape and
  its disk in the disk set, and `diag-16k-02-system`) don't follow the
  table: the RAM tape before them ran in another load, and most likely
  in another power-on, so they can't know what it found. Their test 1
  reads every ROM, as above, and a good machine ends green. Run the RAM
  tape first, and fix any fault it finds before you trust test 1.
- **The boot disk** follows the table too: its RAM test runs at
  switch-on, in the same boot as test 1 (and again from the menu's line
  0). Its results page shows the same lines.

#### When the PIA doesn't switch

On an XL/XE test 1 switches ROMs in through the PIA's port B: the
self-test ROM (part of the OS chip), the built-in BASIC, and an XEGS's
game. Before each switch it reads the port and expects what it knows is
there (the self-test and BASIC out, the OS in); after it, the switched
bit must read its new value. It never just reads back what it wrote: a
PIA that has lost a select line can hand back the value from another of
its registers. If either read is wrong, the port isn't working as a port,
and the line of the part behind that switch says so, with no name and no
checksum:

```
OS XL/XE   NOT CHECKED (PIA)
DIAG CART  SELF-CHECK OK
BASIC      NOT CHECKED (PIA)
GAME       NOT CHECKED (PIA)
```

That is the PIA's fault, not the ROM's: it adds no failed item, and the
result is steady yellow and the notice (not every test ran; the
result line still reads `TEST 1 PASS`, as the RAM-not-tested case does),
and so is the final result when nothing failed. With the PIA found bad before the machine
line (`FOUND: ? (PIA BAD)`, above) test 1 doesn't read the OS at all and
its lines say `NOT CHECKED (PIA)`, on any machine. Check the PIA's select
lines (see [The PIA's register selects](#the-pias-register-selects)).
`diag-8k-02-rom` (tape or disk) has no room for this, and keeps the old
way: a switch that fails reads as an `UNKNOWN` OS.

The suite's own writes to the PIA when it starts are just as careful, so
a PIA with a lost select line can't switch the OS ROM out from under the
program, switch BASIC, the self-test ROM or a 130XE's banks in, or start
an interrupt, whichever register a write lands in:

- **The cartridge** checks the PIA before it writes anything to it (the
  dead test checked it too, but a select line can let go after that).
  Only a PIA that passes gets set up and the test that tells an XL/XE
  from a 400/800, which switches the OS ROM out for a moment; with it bad
  the machine line says `FOUND: ? (PIA BAD)` and nothing switches port B.
- **A tape or a disk:** its PIA check reads the control registers first
  and writes nothing unless they read as the OS left them, and its own
  test values can't switch anything. The boot disk's loader, between its parts,
  switches BASIC out only where port B and its control register read
  differently (with A1 lost they are one register): every part of it
  since v0.16.29 (up to then the ROM test's part and the
  8K machine's RAM test wrote port B as before, and with A1 stuck at 1
  that write could enable an interrupt as they loaded the next part).
- With A1 stuck at 0 on a real XL/XE the OS's own start-up switches its
  ROM out before anything of ours runs (its first writes to port B land
  in the wrong register), so no tape or disk can load: start from the
  cartridge, whose dead test checks the PIA before it writes anything to
  it.

#### On an XE Game System

The XEGS has one 32K ROM chip (U7) with three things in it: the OS (rev
4), BASIC (rev C) and its built-in game, Missile Command. The test reads
all three, so the whole chip is checked:

```
OS XL/XE   REV 4             $1EAF4002
DIAG CART  SELF-CHECK OK
BASIC      REV C             $7D684184
GAME       MISSILE COMMAND   $BDCA01FB
```

`GAME UNKNOWN` (in inverse) is a fault, item 7: that part of the chip
reads wrong. The OS and BASIC are in the same chip, so look at their
lines too.

- The cartridge reads the game, and so do `diag-16k-02-system` and
  `diag-32k-xl-xe`. The boot disk and `diag-8k-02-rom` (tape and disk)
  have no room for it: on an XEGS they show the OS and BASIC only. Use
  the cartridge for the whole chip.
- From a tape, take any cartridge out first: one in the slot covers the
  game (and BASIC), and the test then shows no `GAME` line at all.
- No other machine has a game ROM, so no other machine shows the line.
  The one exception: an XL/XE fitted with the XEGS's OS (rev 4) shows
  `GAME NONE`, which is not a fault there. On a real XEGS, `GAME NONE`
  means the chip gave no game when the test switched it in.
- An upgrade such as the Ultimate 1MB can put a game ROM of its own on
  the same switch (PORTB bit 6) in any XL/XE. The test reads it like the
  XEGS's, and shows `GAME UNKNOWN` (item 7) unless it is Missile Command.

### BASIC cartridges

Take BASIC out for the tests, and check it on its own with BASCRC
(below). With a cartridge in, the 8K of RAM under it can't be tested (a
48K 800 shows `RAM 40K`, and the RAM test says `CART IN WAY`: see
[A cartridge in the way](#a-cartridge-in-the-way)): nothing can switch a
plain cartridge out, on a 400/800 or an XL/XE. And with it out, it can't
be the cause of a fault.

If one is left in, a tape or a disk still runs: the OS boots the tape or
disk before it would start BASIC, and the tests never hand the machine
back to it. The ROM test then reads the cartridge ($A000-$BFFF) and names
it, as it does an XL/XE's built-in BASIC: `REV A`, `REV B` or `REV C`,
with its CRC32. `UNKNOWN` (item 2) means it matches no revision: a
failing BASIC cartridge, dirty contacts, or a cartridge that isn't BASIC
(see below). Clean the contacts (see
[When something fails](#when-something-fails)), reseat it, and test
again. The diag cartridge can't check a BASIC cartridge: it takes the
slot itself, so its ROM test shows `BASIC NONE` on a 400/800.

**Other 8K cartridges.** The ROM test reads any cartridge in the slot the
same way, but its table has only BASIC, so another one shows `UNKNOWN`
and fails item 2. Its CRC32 is still right: compare it with a good
copy's (the CRC32 of an 8K `.rom` dump, or of a `.car` file without its
16-byte header). Run the test twice: a CRC32 that changes means the
cartridge reads unreliably. It works only with an 8K cartridge at
$A000-$BFFF (of a 16K one, only the top 8K is read), and only when the
tape or disk still loads with it in: many cartridges start themselves, or
stop a disk from booting. As with BASIC, the RAM under it can't be tested
meanwhile.

### BASCRC: the BASIC check on its own

BASCRC checks a BASIC cartridge (or an XL/XE's built-in BASIC) and
nothing else: it works out the CRC32 of $A000-$BFFF and names the
revision, as the ROM test does. Check BASIC with it, then take the
cartridge out for the other tests.

**The BASCRC disk** (`disks/diag-bascrc.atr`), with a disk drive or an
SIO adapter: put it in drive 1 (or mount it as D1:), the cartridge in,
and switch on. It boots straight into the check, in machine code, with
no DOS, and prints the CRC32, the revision byte and `REV A: GOOD` (or B,
C), or `NO MATCH`. A key ends it: with BASIC there you get its `READY`.
On an XL/XE it switches the built-in BASIC in itself if it is off. It is
a DOS 2 disk too, with `BASCRC.XEX`, the same check to run from DOS (`L`,
then the name; a key goes back to DOS), and `BASCRC.LST`, the BASIC
program below as a listing.

**The BASIC program:**

1. Switch on with the BASIC cartridge in (no START held), to `READY`.
2. Load BASCRC, one of three ways:
   - **Tape** (`cassettes/diag-bascrc`): type `ENTER "C:"` and press
     RETURN (not `CLOAD`, which only reads a program saved with `CSAVE`:
     on this listing it stops with `ERROR- 21`). It beeps once: start the
     tape and press a key. It reads for about a minute, stopping between
     blocks. The tape has to be at its start for every try: after an
     error, or a CLOAD, rewind it.
   - **Disk:** with DOS booted, put the BASCRC disk in drive 1 (or copy
     `BASCRC.LST` onto your DOS disk) and type `ENTER "D:BASCRC.LST"`.
   - **Type it in** (below). Line 40 catches a typing mistake in the
     numbers before anything runs.
3. Type `RUN`.

It prints the CRC32 and `PEEK(43234)` (the byte that says the revision,
for a cross-check), then `REV A - GOOD`, `REV B - GOOD` or `REV C -
GOOD`. `NO MATCH - BAD OR UNKNOWN ROM` with a `PEEK(43234)` that names a
revision (162 A, 96 B, 234 C) points at the ROM or the cartridge's
contacts: clean them, reseat it, and run it again. A badly failing
cartridge may not get BASIC far enough to run it at all.

```
1 REM BASCRC: BASIC ROM CRC32 (A8 ATARI DIAG SUITE)
10 DIM H$(16),C$(8)
20 H$="0123456789ABCDEF":C$=""
30 FOR I=0 TO 108:READ B:POKE 1536+I,B:S=S+B:NEXT I
40 IF S<>15058 THEN PRINT "DATA TYPO - CHECK LINES 1000-1070":END
50 PRINT "CHECKING...":X=USR(1536)
60 FOR I=1779 TO 1776 STEP -1:B=PEEK(I)
70 D=INT(B/16):C$(LEN(C$)+1)=H$(D+1,D+1)
80 D=B-D*16:C$(LEN(C$)+1)=H$(D+1,D+1)
90 NEXT I
100 PRINT "CRC32: ";C$;"   PEEK(43234)=";PEEK(43234)
110 IF C$="4BEC4DE2" THEN PRINT "REV A - GOOD":END
120 IF C$="F0202FB3" THEN PRINT "REV B - GOOD":END
130 IF C$="7D684184" THEN PRINT "REV C - GOOD":END
140 PRINT "NO MATCH - BAD OR UNKNOWN ROM":END
1000 DATA 104,169,255,141,240,6,141,241,6,141,242,6,141,243
1010 DATA 6,169,0,133,203,169,160,133,204,160,0,177,203,77
1020 DATA 240,6,141,240,6,162,8,78,243,6,110,242,6,110
1030 DATA 241,6,110,240,6,144,32,173,243,6,73,237,141,243
1040 DATA 6,173,242,6,73,184,141,242,6,173,241,6,73,131
1050 DATA 141,241,6,173,240,6,73,32,141,240,6,202,208,207
1060 DATA 200,208,194,230,204,165,204,201,192,208,186,162,3,189
1070 DATA 240,6,73,255,157,240,6,202,16,245,96
```

The reference CRCs are MAME's (`hash/a800.xml`): A `4BEC4DE2`, B
`F0202FB3`, C `7D684184`.

### Keyboard and console keys (tests 2 and 3)

**Keyboard.** Press every key; START or a stick's right ends the test (no
key can: the keys are what it tests). Each
key on the map shows one of three states, without needing colour, so
this works on a black-and-white screen too:

![Keyboard test](img/input-01-keyboard.png)

1. The key map. Not pressed yet: normal. Done: inverse. Held down now:
   inverse, blinking. The four arrow keys are CONTROL with `-` `=` `+`
   `*`, so those keys carry the arrows. CONTROL lights only together with
   another key: the Atari can't see CONTROL on its own.
2. The legend.
3. How many keys are left. HELP (XL/XE) and F1-F4 (1200XL) show but
   aren't required.

If keys are missing, the result screen shows the pressed keys in inverse,
so the missing ones stand out:

![Keyboard test failed](img/input-04-fail.png)

1. The map: inverse = pressed, normal = never pressed.
2. The legend for this screen.
3. Keys left.
4. The result and the failed items (item 1: a key was already held at the
   start, a stuck key; item 2: keys never pressed).
5. The keys.

In every format, with POKEY's keyboard out the test doesn't run: `TEST 2
NOT TESTED (POKEY)`. With GTIA out START can't be read, so the stick's
right ends it: plug a joystick in (there is no picture then: the keys
click as you press them). With the sticks out too it ends by itself about
four seconds after it starts.

**Console keys.** Press START, SELECT and OPTION. Then the console speaker
plays a tone over and over until you answer.

![Console keys](img/input-02-console.png)

1. What to do. If one of the three keys is dead, SPACE or a stick's right
   goes on (and that key is marked failed); X or left skips the test (the
   console keys are what it tests, so none of them does either).
2. The keys seen so far, in inverse.
3. The question about the speaker: Y, START or right = yes, N, SELECT or
   down = no. The border is purple while it waits.

With GTIA's console port out the test doesn't run (every format):
`TEST 3 NOT TESTED (GTIA)`. SPACE goes on only while POKEY's keyboard
answers, right while a stick does; with neither left it goes on by itself
after about four seconds.

### Joysticks and paddles (tests 4 and 5)

**Joysticks.** Move each joystick and press its button. Each direction and
the button show inverse while active. SPACE or START ends the test (the
sticks and their buttons are what it tests).

![Joysticks](img/ports-01-joysticks.png)

1. One line per port: four on a 400/800, two on an XL/XE. Something
   already active at the start counts as stuck (item = port).

With the PIA bad the sticks can't be read (every format): `TEST 4 NOT
TESTED (PIA)`. The fire buttons are GTIA's: with its console port out
they aren't shown. They are read with a console key held at the start
too, and a fire button held no longer has the console keys ignored
(since v0.16.29), so a stuck fire button fails the test. With neither START nor SPACE left (POKEY and GTIA out:
the sticks are what it tests, so they can't end it) the test ends by
itself after about four seconds.

**Paddles.** First the screen asks you to unplug all paddles, then SPACE,
START or a stick's right checks: with nothing plugged in, every paddle
input must read 228 (S, SELECT or left skips this open-input check). Then
plug the paddles back in and turn each one. SPACE or START ends the test.

![Paddles](img/ports-02-paddles.png)

1. What to do.
2. The column headings: the value now, the lowest and highest seen (a full
   turn reaches about 1 and 228), and the jitter.
3. One line per paddle, with a bar. Here nothing is plugged in, so every
   one reads 228. Jitter is how much the value wobbles with the knob
   still: a large jitter means a dirty or worn paddle. A `T` at the end
   means the paddle's button is pressed.

With POKEY out the paddles can't be read (every format): `TEST 5 NOT
TESTED (POKEY)`. The buttons are the PIA's: with it bad, row 6 says
`TRIGGERS NOT TESTED (PIA)` and no `T` shows; the paddles are tested as
ever. With neither START nor SPACE left the test ends by itself after
about four seconds, and with nothing at all left the open-input check is
skipped (nobody can say the paddles are unplugged).

**The end of a tape.** The paddles are `diag-8k-04-ports`' last test, so
its screen stays up with the tape's results under it. Every tape without
a menu ends this way (the 8k tapes 02-06, `diag-16k-03-hello` and
`diag-controls`, and their disks): the last test goes straight there, and
the pass or fail sound plays once, for the whole tape.

![The end of a tape](img/ports-03-end.png)

1. A line for each test on the tape.
2. What to load next, then the keys: R, START or right runs the tape's
   tests again; T, SELECT or down plays the tones again; F, OPTION or up
   the flashes. Nothing needs a press: you can leave it here.

### Sound and video (tests 6 and 7)

**POKEY.** The sound chip's timer and random-number generator are checked
automatically. Then each of its four voices plays, one at a time, over and
over until you answer whether you heard it (items 3-6): first a rising
scale, eight notes from C to C, then noise, a steady hiss. The noise comes
from a part of the chip the pure tones don't use. A voice that plays some
notes wrong, or no hiss, counts as not heard.

![POKEY voices](img/av-01-pokey.png)

1. The automatic checks are done.
2. The voice playing now.
3. The question: Y, START or right = yes, N, SELECT or down = no.

The automatic checks ask timer 4 too (item 8, in every format): the timer
the serial port's clock runs on, voices 3 and 4 joined, read as the dead
test reads it. With POKEY out the test runs and fails (timer 4, and timer
1 or the random numbers as POKEY's empty bus reads); with no key left to
answer the voices, the fail it found is its result.

**"hello"** (item 7: the cartridge, `diag-16k-03-hello`, and with 16K the
boot disk and the disk set's sound disk): the word "hello", a short
recording, seven times. The first four plays use each voice's volume
control as a 4-bit sample player; the fifth uses the console speaker,
which is only on or off, so it sounds rougher; the last two use two voices
at once (1+2, then 3+4), which doubles the levels and sounds clearer.
Answer whether you heard them all (`HEARD ALL 7?`: Y, START or right =
yes, N, SELECT or down = no). The screen goes dark while it plays:
the video chip borrows the processor on every line it draws, which would
make the samples late and uneven. Every version plays the same recording
(a public-domain one; see [DEVELOPMENT.md](DEVELOPMENT.md#attributions)),
a sample every scan line (15.7 kHz), packed to half its size and unpacked
as it plays: the cartridge from a bank of its own,
the disks and the tapes from RAM, which is why they
need 16K for it.

**GTIA/ANTIC.** One screen: eight brightness steps, sixteen colours (in
bands bigger than the gray steps), and under them the sprites: the word
ATARI, made of the four players and the four missiles, with the letters
taken from the character ROM, scrolling from right to left in rainbow
colours that move down the letters. Each letter rides a wave up and down,
a little behind the one before, so the word snakes as it goes. Answer
whether it all looks right (item 1). Without a working screen the test is
skipped: its line says `TEST 7 NOT TESTED (NO PICTURE)` and the notice
plays (it used to pass; `diag-8k-06-video`, with no room, still passes it).
With no key,
console key or stick left to answer, each page's question is left after
about four seconds (the test has no result, `-`, or item 1 if page 1 was
answered no).

![GTIA](img/av-02-gtia.png)

This picture is from version 0.9, when the video test was on the tape
`diag-8k-05-av` (the simulator can't draw the moving sprites as they
look); the title bar has changed since, and row 23's question now reads
`LOOKS OK? Y/START/→=YES  N/SELECT/↓=NO`.

1. The video standard, PAL or NTSC, as the machine reports it.
2. Eight even steps from black to white.
3. Sixteen different colours.
4. ATARI, moving (the picture catches it at one moment).
5. The question: does it look right? Y, START or right = yes, N,
   SELECT or down = no.

**Page 2: the video modes** (`7 VIDEO MODES`) comes after a yes on page
1. Each mode has a line of text above it saying what it is:

![Video modes](img/av-03-modes.png)

1. `ANTIC 6` and `ANTIC 7`: big text, wide and white, then tall and green.
2. The bitmaps `ANTIC 8`, `A`, `B`, `D` and `F`, from coarse to fine: each
   is filled with even bars of its colours (the 4-colour modes: black, red,
   white, blue; the 2-colour ones: stripes). Each band should be even all
   the way across, the bars getting finer from one band to the next.
3. `GTIA 9, 10, 11`: three bands of the same line of 16 values: 16 shades
   of blue, then 9 colours, then 16 hues.
4. A line that slides from side to side (ANTIC's fine horizontal scroll,
   `HSCROL`) and one that moves up and down a scan line at a time (fine
   vertical scroll, `VSCROL`). The picture catches them at one moment.
5. The question, which stays still: Y, START or right = yes, N, SELECT
   or down = no.

Answer whether it all looks right (item 2).

### The tapes' menu (`diag-16k-02-system`, `diag-32k-xl-xe`)

On machines with 16K or more, all seven tests are on one tape, with a
menu:

![Menu](img/system-01-menu.png)

1. The tests, in order, with their state: `-` not run yet, PASS, or FAIL
   and the failed items.
2. The results and the final code.
3. The keys: SPACE, START or a stick's right runs the highlighted line
   (test 1 when the menu first appears), SELECT or down moves down,
   OPTION or up moves up, 1-8 run that line. After a test the next one is
   highlighted, so START again and again goes through them all.

Running a test again replaces its old result.

![Results](img/system-02-results.png)

1. Every test: PASS, FAIL and its items, or `-` if not run. Here test 7
   wasn't run, so the final result is yellow (nothing failed, but not
   everything was tested) with the notice.
2. The ROMs (see [ROMs](#roms-test-1)).
3. The keys: SPACE, START or right back to the menu; T, SELECT or down
   plays the final code again; F, OPTION or up the flashes.

### The 32k+ tape (`diag-32k-xl-xe`)

One tape, one load, for any machine with 32K or more:
1. The RAM test: everything above the program gets the full test.
2. The program's own RAM, page by page: each page is moved into the screen
   (the top rows show a jumble for a moment), tested, and put back.
3. On an XL/XE: the RAM under the OS and, on a 130XE, the four extra banks.
4. The RAM summary:

![32K RAM summary](img/32k-01-summary.png)

1. Low RAM and the display checks.
2. Every bank, the area the tape ran in, and here (an XL) the RAM under the
   OS as bank 4.
3. The result and what's next.
4. It goes on to the ROM test, then the menu: by itself after its code
   has played three times (`SPACE/START/→=GO ON OR WAIT 3 CODES`), or at
   once on SPACE, START or right. T, SELECT, down, F, OPTION or up stops the count.

5. The seven tests, with the menu:

![32K menu](img/32k-02-menu.png)

1. `0 RAM`: the whole RAM test again from the start, with the RAM result
   so far beside it. After the RAM summary (SPACE, START or right, or three codes) you are
   back at this menu, with the other tests cleared to `-`.
2. The tests.
3. The results: the page shown above, with one more line on top, test 0,
   the RAM. FAIL there lists the bad banks, and the final code plays one
   long beep, then short × bank.
4. The keys, as on every menu (0-8 run a line).

During the ROM test the screen goes blank for about a third of a
second, then for a moment fifteen times more: the test is reading the
XL/XE's self-test ROM (the OS is read 16 times, every read after the
first more quickly), which sits where this tape keeps its screen.

### Controls only (`diag-controls`)

The keyboard, joystick and paddle tests from above, on one tape for 16K
and up, with nothing else: no menu, no RAM or ROM test. They run in order,
and at the end R, START or right runs them again. It goes with Atari's SALT diagnostic
disks, whose controller tests need a test harness plugged in; this tape
doesn't.

### Memory test (line 9)

The memory test (a burn-in) repeats the RAM tests until you press SPACE,
START or a stick's right:
leave it running for an hour or a day to catch faults that only show when
the machine is warm. It keeps a clock (`diag-16k-memtest`, the
cartridge's and the boot disk's count the screen's frames themselves, with
no interrupt and nothing from the OS ROM, so the cartridge's runs with an
OS chip missing too), counts passes, and logs every bad
bit: in which pass it first failed, and in how many passes since. A bit
that failed every time is **solid**; one that only fails sometimes is
**intermittent**.

What each one covers:
- **`diag-16k-memtest`** (16K or more; also line 9 of the cartridge and
  the boot disk): all the RAM, that is main RAM, the RAM under an XL/XE's
  OS (all of it: up to 0.15 the last page, $FF00-$FFFF, held the test's
  own interrupt vectors and was left out) and a 130XE's extra RAM.
- **`diag-8k-memtest`** (8K or more): main RAM only, which is all the RAM
  a 400/800 has. It can't reach an XL/XE's extra RAM, so on an XL/XE it
  stops at once rather than run an incomplete test. It loads in two parts
  (as the other 8k tapes: see [Cassettes](#cassettes)) and takes the same
  three ways as the others, with the same
  [held-down](#a-key-or-button-held-down) check (up to v0.16.28 it took any
  key, and of a joystick only fire). At its end R, START or right starts
  it again (up to v0.16.28 that R played a bad load's code, one long beep
  and the closer, for good: its re-start summed a program its own first
  pass had changed).

![The 8K memory test on an XL/XE](img/memtest-04-xl.png)

1. An XL/XE (its main RAM only: this tape doesn't look further). The
   border is yellow.
2. Load `diag-16k-memtest` instead.

A pass, as the `NOW:` line shows it. **`diag-16k-memtest`:**
1. `LOW RAM`: $0000-$07FF, every byte saved, tested and put back.
2. `ALL THE RAM, ONE MARCH`: March C- over all the RAM at once, the RAM
   under an XL/XE's OS included: first with $00/$FF, then with $55/$AA.
   It finds stuck bits, bits that change their neighbours, and bad
   address lines.
3. `REFRESH CHECK: THE SCREEN GOES OFF`: the RAM is filled with $00, then
   the screen goes off (all of it shows the border colour) and the test
   leaves the RAM alone for 5 seconds (all but its own short wait loop),
   so only the machine's refresh keeps it;
   then it is read back, and the same again with $FF: about 12 seconds in
   all. Every read or write also refreshes the RAM, so the march can't see
   a refresh fault, such as a replacement RAM chip that needs more of the
   refresh than an older ANTIC gives. SPACE, START or right still ends
   the test after the pass.
4. `130XE BANKS 5-8`: each extra bank, then the banks against each other
   (with the same 5-second wait, so the screen goes off once more).

A pass takes about half a minute on a 48K 800.

**`diag-8k-memtest`:** `LOW RAM`, then the march on each 16K bank in turn
(`BANK 1`, 2 ...), then `ADDRESSES` over all of them: every byte given its
own address and checked, for bad address lines. There's no room in 8K for
the refresh check.

![Memory test running](img/memtest-01-running.png)

1. The passes done (`PASSES 0` during the first) and how long it has run.
2. What it's testing now (see the list above).
3. The log: bank (B1-B8; B9 is the memory test's own RAM, when it tests it
   page by page), bit, the first pass it failed in, and failed/passes.
   Here bit D2 of bank 2 has failed in all three passes: a solid fault.
4. SPACE, START or a stick's right ends the test after the pass in
   progress (`SPACE/START/→: END AFTER PASS`): the line then says
   `ENDING AFTER PASS`.

The border shows the state so far: green no errors, red solid errors only,
yellow if anything intermittent has been seen.

With the PIA found bad at the start of `diag-16k-memtest` (the machine
line says
`FOUND: ? (PIA BAD)`: see [The top of every screen](#the-top-of-every-screen))
the PIA is a fault, so the border is red from the start, whatever the log
says, and never green. The test still runs its passes and logs the RAM as
always. With no picture, each pass ends with a red flash and one low note
(the doom's first) in place of the green flash and the charge's first
note. At the end, with no RAM error, the summary says
`RAM PASSED  PIA BAD` in place of `ALL PASSED`, and the doom plays, never
the charge; R keeps the PIA's result for the next run. (The boot disk's
line 9 goes back to a menu that names the PIA, so its border and summary
are the RAM's alone. The cartridge's
long memory test has no PIA check of its own: it names the machine as
before, and reads the sticks only where the cartridge's own start found
the PIA good.)

![Memory test summary](img/memtest-02-summary.png)

1. The passes done, the time and the result.
2. The log.
3. What to do (`FIX SOLID FIRST`, or `ALL PASSED`; `RAM PASSED  PIA BAD`
   with the PIA found bad, above), then the keys: R, START or right
   starts the memory test again (the cartridge's and the boot disk's:
   SPACE, START or right back to the menu); T, SELECT or down plays the
   tones again; F, OPTION or up the flashes.

The memory test also tests the RAM it runs in:
- **`diag-8k-memtest`**, and **`diag-16k-memtest` on 16K:** each page of
  its own code is moved aside, tested and put back, every pass. While that
  happens the top of the screen shows the page being worked on, as a
  jumble of characters.
- **`diag-16k-memtest` on 32K and up:** it keeps two copies of itself that
  take turns, each testing the other's RAM, so the RAM it sits in gets the
  same full test as all the rest.

Every pass, both memory tests also test the screen's own RAM where you can
see it: an inverse bar runs down the screen, one row at a time. Each row
is inverted, held for two frames, checked, put back and checked again.

![The screen sweep](img/memtest-03-sweep.png)

1. The row being tested. A blank row shows as a row of arrows: that's what
   a space looks like with every bit flipped. The `NOW:` line is blank
   while the bar runs.

## When something fails

**Dirty contacts cause a lot of "faults".** An unpaid recommendation from
the author: DeoxIT contact cleaner (CAIG Laboratories) on the cartridge
port, the cartridge's own contacts, the SIO and joystick connectors, and
an 800's RAM and OS board edges. Clean, reseat, and test again before
blaming a chip.

- **Note the code** (or the screen). Long beeps say where, short beeps say
  which bit or item.
- **RAM:** a bad bit in one bank usually means one RAM chip. On an 800XL
  each data bit (D0-D7) is one chip, across all of the 64K. On a 400/800
  each 16K board has its own chips, so the bank tells you which board. The
  same bad bit in every bank points at something shared: a data line, a
  socket, or a buffer chip. The same bits bad in two banks: a select or
  address fault, not those chips.
- **Run the memory test** on a machine that passes but misbehaves, or
  after a repair. Intermittent faults often only show when the machine is
  warm.
- **Fall back to the 8k set** (tapes or the disk set) when a machine can't
  get through the boot disk or its own tapes. It only needs the first 8K
  of RAM. In particular:
  - no green chirp after loading: the RAM it loaded into is bad
  - the doom, one long beep, then the closer, with no picture: it
    didn't load into RAM correctly
  - a crash or a hang (the border stays yellow, or the crumb of the test
    it was in: see [The crumbs](#the-crumbs), and silent) partway through
- **Red border and the low tone on and off, right after loading:** not a
  fault. The tape needs more RAM than the machine has; use a smaller set.
  From the long memory test (`diag-16k-memtest`, or line 9 of the
  cartridge or the boot disk) on a machine that has the RAM it is a fault:
  the page just above the program (about $2A00 to $2C00), where the test
  keeps its own counts, has a bad bit, so it can't run there. Use `diag-16k-01-ram`
  (or the 8k RAM tape) to find the chip.
- **A tape or disk that won't load at all**, or a BOOT ERROR: first load
  it again (one failed load means nothing). If it fails every time, it
  points at the first part of RAM, or the cassette, disk or SIO
  connection.
- **An OS chip `UNKNOWN`, `NOT THERE` or `UNSTABLE`:** the ROM map
  (below) shows what the machine really reads there.
- **An XL/XE that shows nothing at all with the cartridge in** (a black
  screen, no sound): a flaky OS chip can stop the machine before the
  cartridge starts, as the OS's own start-up code runs from it (its
  $C000 part every time, its $F000 part at times). No program can run
  then; clean and reseat the OS chip and the cartridge first.

### The ROM map

The ROM map is a tool of its own, not part of the suite:
`diag-rommap.car` (a standard 8K cartridge), `diag-rommap.rom` (the raw
8K, for an EPROM) and `diag-rommap-8mbit.bin` (the 8 Mbit MaxFlash). It
shows what every ROM page from $C000 to $FFFF reads, as the machine
stands. Use it when the dead test or the ROM test can't name an OS chip:
it tells you which chip answers where, what an empty socket reads, and
what two chips answering at once read. No chip needs to come out.

It starts like the dead test, in the OS's diagnostic mode, and uses
nothing of the OS after that: it works with the OS chips missing or in
the wrong sockets. It needs RAM at $0000-$1FFF. On a 400/800, put one RAM
board in the first slot. Without it, the screen says `NEEDS RAM AT
$0000-$1FFF: ONE RAM BOARD`.

It reads each page 8 times ($C000-$CFFF and $D800-$FFFF: $D000-$D7FF is
the other chips'), with the screen switched off below its last line, so
the picture stays still. Then it shows a line for each run of pages with
the same result. A normal 800:

```
$C000-$CFFF  BITS VARY 0-7
$D800-$DFFF  D800 CHIP REV A/B, ANY
$E000-$EFFF  E000 CHIP REV B NTSC
$F000-$FFFF  F000 CHIP REV B NTSC
```

The first line is not a fault. A 400/800 has no ROM at $C000-$CFFF, and
where no chip answers, its data bus floats: each read gives something
else.

| Result | Means |
|---|---|
| a chip | the pages are a known ROM's, in order. A 400/800 chip is named by its own socket and set (`E000 CHIP REV B NTSC`: the $E000 chip of OS rev B NTSC), an XL/XE OS by its name (`REV 2`). `+$300` after it: the line starts that far into the chip. Two pages at least: one page alone could match by chance |
| `BITS VARY 0-7` | the 8 reads differ, in these bits (`2 5`: bits 2 and 5). A bit seen to vary once stays in the list. On a 400/800, all eight bits (`0-7`) is what an empty socket reads, and what two chips answering at once read. So it is normal at $C000-$CFFF. Anywhere else it points at no chip there, or two |
| `ALL $FF` | every byte reads the same value ($FF here). On an XL, $FF is what reads where no chip answers |
| `THE ADDRESS` | every byte reads its page's own address (the high byte): the bus keeps what was last on it. The real 800 never read this |
| `UNKNOWN` | the same every time, but none of the above: a damaged chip, or a chip that isn't in the list |

Row 1 counts the passes (one every 4 seconds or so); the lines are drawn
again after each. More lines than the screen holds go on a second screen
(`SCREEN 1 OF 2`): SELECT shows the next. No other key does anything. It
runs until you switch off.

On a 400/800 each OS chip decides by itself which addresses it answers.
Each socket is switched on for a range of addresses: the math socket for
$C000-$DFFF, the two OS sockets for $E000-$FFFF. So a chip in the wrong
socket may answer somewhere else, or nowhere:

| Chip | In the math socket | In an OS socket |
|---|---|---|
| math ($D800) | $D800-$DFFF | $F800-$FFFF |
| $E000 | $C000-$CFFF | $E000-$EFFF |
| $F000 | $D800-$DFFF (its upper half) | $F000-$FFFF |

A chip named at an address that isn't its own is a good chip in the
wrong socket. This is a real 800 with the math chip and the $E000 chip
swapped:

```
$C000-$CFFF  E000 CHIP REV B NTSC
$D800-$EFFF  BITS VARY 0-7
$F000-$F7FF  F000 CHIP REV B NTSC
$F800-$FFFF  BITS VARY 0-7
```

The $E000 chip is good, and it sits in the math socket. No chip answers
at $D800-$EFFF. At $F800-$FFFF two chips answer at once: the math chip
and the $F000 chip.

The same 800 with the $E000 chip back in its own socket and the math
socket empty:

```
$C000-$CFFF  BITS VARY 0-7
$D800-$DFFF  BITS VARY 0-7
$E000-$EFFF  E000 CHIP REV B NTSC
$F000-$FFFF  F000 CHIP REV B NTSC
```

Both OS chips read right. Only the math chip is missing.

Where no chip answers, a 400/800's data bus floats, and so does an XE's.
An XL's has pull-ups, and reads $FF (the emulator Altirra's help says
so). On the real 800 an empty socket and two chips at once read the same:
`BITS VARY 0-7`. The map can't tell them apart, but the lines around them
can: a chip that is named somewhere is not missing.

## Other ways to run it

The cartridge and the boot disk do everything on every machine. The disk
set has the 8k tapes' tests, one to a disk. The cassettes need no disk
drive and no flash cartridge, only a cassette recorder (or a PC playing
the tape) on the SIO port.

### The disk set

The `disk-set` folder holds the 8k tapes as disks:
`diag-8k-01-ram.atr` to `diag-8k-06-video.atr` and `diag-8k-memtest.atr`.
Each is named as its tape and holds the tape's own program, so it shows
the same screens. Switch on with one in drive 1 (or mounted as D1:), with
no DOS and no cartridge: the test starts as soon as it has loaded, a few
seconds, and its last screen names the next disk, for example
`DONE. NEXT: DIAG-8K-04-PORTS`. They are the tapes' programs
unchanged, so two lines still say tape: the ROM disk's self-check line
reads `DIAG TAPE`, and the video disk ends with `LAST 8K TAPE`.

They are for a machine the boot disk can't get far on. The boot disk
starts with the RAM test and keeps loading pieces from the disk as you go;
each disk in the set loads once and runs only its own test, as a tape
does, so a keyboard or joystick can still be tested when something else
is failing.

Like the tapes, every disk but the sound disk loads in two parts (a
`PART 1` screen first, then `LOADING...`), a few seconds in all: the
second part is on the same disk and loads by itself.

With 16K or more, three of them do more than their tapes:
- `diag-8k-01-ram.atr`: after its first result, SPACE, START or a stick's
  right goes on to part 3, read from the same disk by itself. Part 3
  tests the RAM the first parts sat in, and an XL/XE's extras. On 8K it
  ends with `PART 3: 16K ONLY. NEXT: DIAG-8K-02-ROM`, as the tape does.
- `diag-8k-05-sound.atr`: the sampled "hello" too (item 7), as on the boot
  disk.
- `diag-8k-memtest.atr`: it runs `diag-16k-memtest` instead (the title bar
  says so), which reaches all the RAM, an XL/XE's too.

If a disk won't read, the OS shows `BOOT ERROR` and tries again. The sound
and memory test disks pick their program after the boot: a sector that
won't read there turns the screen red with a low tone, and SPACE, START
or a stick's right tries again. A second part (or the RAM disk's third)
that won't read does the same, with `DISK ERROR. SPACE/START/→=AGAIN` on
the bottom row; there each of the three is read only while its chip
answers, and with none left, or with SPACE stuck down, it tries again by
itself.

The memory test has a disk of its own too, in the `disks` folder:
`diag-16k-memtest.atr` boots straight into it.

### Cassettes

**Why cassette.** A cassette boot needs only the computer, its OS ROM,
the first few K of RAM and the SIO port: no disk drive, no DOS, no flash
cartridge. So it runs on the smallest machine there is, a 400 with 8K,
and on a machine too sick to boot a disk. Each tape loads into the bottom
of RAM and tests everything else from there. The cartridge needs less
still (it loads nothing into RAM), and it and the boot disk are quicker
and do everything the tapes do; use the tapes when there's only a
cassette recorder (or a PC playing the tape), or when the machine is too
sick to boot a disk.

**Several sets, because tape is slow.** A cassette loads at 600 baud,
about 3K a minute, so the tests are split by how much RAM the machine has:
the more RAM, the fewer tapes. A set works on every machine with at least
that much RAM, whatever the model, so any Atari can run the 8k set and a
130XE all three; the bigger set is just quicker. Within each set, every
tape only relies on what an earlier one proved: RAM is tested before
anything else runs from it, and the keyboard before a test asks a yes/no
question.

### Which tapes for which machine

**Use the biggest set your machine has the RAM for**, in this order:
- **8K or more**, the 8k set: `diag-8k-01-ram` to `diag-8k-06-video`, six
  small tapes of about 3 minutes each (the sound tape 2), each but the
  sound tape in two parts that load one after the other by themselves;
  memory test `diag-8k-memtest` (400/800).
- **16K or more**, the 16k set: `diag-16k-01-ram`, `diag-16k-02-system`
  (and `diag-16k-03-hello`, the sound test with the sampled "hello"),
  about 2.5 to 3.5 minutes each; memory test `diag-16k-memtest`.
- **32K or more**, the 32k+ tape: `diag-32k-xl-xe`, one tape of about 5
  minutes; memory test `diag-16k-memtest`.

For the keyboard, joysticks and paddles only: `diag-controls` (16K or
more). **When a machine won't get through its own set**, use the 8k set:
it needs only the first 8K of RAM to work, so it's the fallback for every
machine. With a chip bad or a key held every set does the same: a key is
read only once its chip answers, a key held from the start is skipped,
and a test whose part is out says `NOT TESTED` (see **A key counts only
when its chip answers** under [Keys](#keys)). The 8k tapes do it since
v0.16.29, each in two parts for the room (below).

How much RAM the models came with (an upgraded machine counts what it has
now):

| Model | RAM |
|---|---|
| 400 | 8K or 16K |
| 800 | 8K to 48K |
| 600XL | 16K, or 64K with a 1064 memory module |
| 1200XL, 800XL, 65XE, 800XE, XE Game System | 64K |
| 130XE | 128K |

Not sure how much RAM there is? Load `diag-8k-01-ram`: it runs on every
Atari and shows the RAM it found. Or just try a bigger tape: one that
needs more RAM than the machine has stops at once with a red border and a
low tone, on and off.

All the tapes:

| Tape | Needs | Load time | Tests |
|---|---|---|---|
| `diag-8k-01-ram` | 8K | 3 min (two parts), then 2 min for part 3 | the display checks and all the RAM. Part 3 (machines with 16K or more): the RAM the tape itself used, the RAM under an XL/XE's OS and a 130XE's extra RAM |
| `diag-8k-02-rom` | 8K | 3 min (two parts) | test 1, the ROMs |
| `diag-8k-03-input` | 8K | 3 min (two parts) | tests 2 and 3, the keyboard and the console keys |
| `diag-8k-04-ports` | 8K | 3 min (two parts) | tests 4 and 5, the joysticks and the paddles |
| `diag-8k-05-sound` | 8K | 2 min | test 6, the sound (POKEY) |
| `diag-8k-06-video` | 8K | 3 min (two parts) | test 7, the video (GTIA/ANTIC), both pages |
| `diag-8k-memtest` | 8K | 3 min (two parts) | the memory test, until you stop it (a 400/800's RAM; on an XL/XE it stops at once: use `diag-16k-memtest`) |
| `diag-16k-01-ram` | 16K | 2.5 min | the whole RAM test in one load: all the RAM, the tape's own, under an XL/XE's OS, and a 130XE's extra RAM |
| `diag-16k-02-system` | 16K | 3.5 min | tests 1-7, with a menu |
| `diag-16k-03-hello` | 16K | 3 min | the sound test (test 6) with the sampled "hello" (item 7): too big for 8K |
| `diag-32k-xl-xe` | 32K | 5 min | the whole RAM test, then tests 1-7 with a menu, in one load |
| `diag-16k-memtest` | 16K | 2.5 min | the memory test, until you stop it (all the RAM) |
| `diag-controls` | 16K | 2 min | tests 2, 4 and 5 only: keyboard, joysticks, paddles |
| `diag-bascrc` | BASIC in | about 1 min | BASCRC, the BASIC check, as a listing for `ENTER "C:"` (see [BASCRC](#bascrc-the-basic-check-on-its-own)) |

**The 8k tapes are in two parts** (all but `diag-8k-05-sound`; since
v0.16.29). 8K of RAM doesn't hold a tape's test together with
the check of the keys at its start and the three ways of answering, so
the tape's first part is only the start: the green chirp, low RAM, the
check of the keys (`HELD:` if one is down), and a screen with the tape's
name, `PART 1` and `PART 2 FOLLOWS`. Then it loads the test itself over
the first part (`LOADING...` on the bottom row) and runs it. Both parts
are in the one `.cas` file, one after the other: leave the tape playing.
What to load:
- from a recorder, or a player that stops when the Atari stops the motor:
  just the tape's file, `diag-8k-02-rom.cas` and so on;
- `diag-8k-02-rom-part2.cas` and the other `-part2` files are the second
  parts as files of their own, for when the second part didn't load (the
  bottom row says `TAPE ERROR. SPACE/START/→=AGAIN`, red border, a low
  tone): play the `-part2` file (or wind the tape back to the second
  part's start, or to the tape's very start) and press SPACE, START or a
  stick's right. With none of those three working it tries again by
  itself every few seconds. These files load only after part 1: one
  booted by itself (START at switch-on) stops with a red border and the
  bad load's code, one long beep and a low one, over and over.
- `diag-8k-01-ram` has a third part, `diag-8k-01-ram-part3.cas` on its
  own: the rest of the RAM test, for a machine with 16K or more running
  the 8k set. A machine with 8K never loads it (the screen says `PART 3:
  16K ONLY. NEXT: DIAG-8K-02-ROM`). It loads when you go on from the first
  result (SPACE, START or right), the same way, with the same message if
  it won't read. (Up to v0.16.28 this was the tape's part 2, and its file
  `diag-8k-01-ram-part2.cas`.)

On an XL/XE, `diag-8k-01-ram`'s first result shows `RAM 48K`: the main RAM
it tests. The RAM under the OS and a 130XE's extra RAM are part 3's, on a
machine with 16K or more.

### Loading a tape

#### Starting the machine for a cassette boot

1. Turn the Atari off.
2. **Take out any cartridge**, except BASIC if you want the ROM test to
   check it. A tape boots with a cartridge in (START held), as a disk
   does, but a cartridge covers 8K of RAM, which the RAM test can't
   reach: a 48K 800 with BASIC in shows `RAM 40K`. An XL or XE's built-in
   BASIC doesn't matter: the tapes switch it off themselves.
3. Hold **START** and turn the Atari on, still holding START. It beeps
   once.
4. Start the tape, then press any key on the Atari.

When the tape has loaded, the border turns green and you hear a rising
chirp: the machine is running the test.

If a load fails (BOOT ERROR, or a crash before the green chirp), load it
again: turn the Atari off, rewind or reload the tape, and start over. A
load that works on the second try is fine; the tape is good. Only a load
that fails every time, at the same point, means something is wrong.

#### From a PC: USB-SIO interface and AspeQt

A USB-to-SIO interface (an "SIO2PC" cable; for example the SIO2PC-USB)
plugs into the Atari's SIO port (the one the disk drive and cassette
recorder use) and into a PC's USB port, where it shows up as a COM port.
The free program [AspeQt](https://sourceforge.net/projects/aspeqt/) can
then play a `.cas` file into the Atari as if it came from a cassette
recorder.

Setting up AspeQt (Tools > Options):
- **Serial port:** the COM port the interface uses (Windows Device Manager
  shows it).
- **Handshake:** the method your interface uses (its manual says which).
- **Cassette speed:** leave "Use custom baud rate for cassette emulation"
  off: the tapes are 600 baud, the normal speed.

AspeQt's manual recommends interfaces built on an FTDI USB chip, and says
the AtariMax "SIO2PC Universal Interface USB Edition" isn't supported.

To play a tape:
1. In AspeQt, choose **File > Playback cassette image** and pick the
   `.cas` file (or drag the file onto AspeQt). A dialog with instructions
   appears.
2. Do the cassette boot on the Atari (hold START, power on, wait for the
   beep).
3. Press a key on the Atari and confirm AspeQt's dialog at about the same
   time. The tape plays.

AspeQt can't rewind or pause a tape. An 8k tape's two parts follow each
other with 8 seconds between them, and the first part is ready for the
second within about 5, so they load in one go. If the second part is
missed all the same, the bottom row says `TAPE ERROR.
SPACE/START/→=AGAIN` (after up to 35 seconds of waiting): play the tape's
`-part2.cas` file and press SPACE or START on the Atari. On a machine
with 16K or more, `diag-8k-01-ram` has a **third part**: its RAM test runs
for a while before you go on to it, and by then AspeQt has played past
it. When the same message comes, play `diag-8k-01-ram-part3.cas` and
press SPACE or START: it tries again. The other tapes (the sound tape,
the 16k set, the 32k+ tape, `diag-controls`) are a single part.

#### From a real cassette recorder

The `.cas` files can be turned into audio (a `.wav` file) with a CAS-to-WAV
converter, and the audio recorded onto a tape for an Atari 410 or 1010
recorder. This hasn't been tried with these tapes yet.

## Questions

### Is this a substitute for the memory test?

No. The RAM tests check every byte with strong patterns, but only once. A
fault that only shows when warm, or now and then, needs the memory test
running for a while. Only the memory test (16K and up) checks the refresh
as well: see [Memory test](#memory-test-line-9).

### Does a pass prove the machine is good?

It proves what was tested: RAM, ROMs, the keyboard, the console keys, the
controller ports, and the sound and video chips as far as you could see
and hear them. The SIO port gets a workout just by loading. It doesn't
test a disk drive or a printer, and the cartridge slot only as far as the
ROM test reads a BASIC cartridge in it.

### What has it been tried on?

Real 800 and 800XL machines, over SIO2PC with AspeQt: the boot disk, and
the executables (`.xex`) up to 0.11. The joystick and paddle ports get
their real test there. The cartridge, on an 8 Mbit MaxFlash (0.14), in a
real 48K 800: every test, the results, the self-check, and the 8K under
it (48K shown). The dead test (0.15), on the same cartridge: in that 800
with its first RAM board out (the fault, round after round, with no zero
page or stack) and in a real 800XL. Its naming of the OS chips and of
ANTIC, GTIA, POKEY and the PIA with no RAM at all (0.16) has run in that
800 with no RAM: the three OS chips and the four chips all pass. The
speaker with POKEY's checks (0.16) is good in the 800 and the 800XL. Not
yet on a real machine in 0.16: test 1's skip and repeated reads, the
serial console, and the dead test's newer checks with RAM (the PIA
checked before a key goes on and before the OS chips are read, and an
OS chip read 16 times for `UNSTABLE`, in the dead test and test 1); the
cartridge's check of the chips
after its RAM test (its GTIA check rests on emulators alone: a good
machine showing `GTIA BAD` there would be the check's fault, not the
chip's); the PIA checked before the machine line on the tapes and disks;
and the frame waits counted by the processor when the frame clock stops
(on the cartridge since version 0.16.26, on the tapes and disks since
0.16.27: so far in the simulator only); and the three ways of every
prompt, with the 8k tapes in parts (v0.16.29: so far in
the simulator only).
Every format has also run on the
author's development set-up, the MiSTer's Atari800 core, as a 400/800
and as an XL/XE (64K and a 128K 130XE). Not tried yet: a physical disk
drive, the cassettes on a
real machine. The dead test's naming of a faulty or wrong OS chip with
no RAM is so far only in the simulator (with every ROM file the author
has); a good set is confirmed on the 800, as above.
