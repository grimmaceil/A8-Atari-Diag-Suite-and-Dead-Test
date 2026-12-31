# A8 Atari Diag Suite: User Guide

By **Michael Grimm**, written with Claude (Anthropic's AI). Free to use,
copy, change and share under the [MIT license](../LICENSE); please keep
the credit when you pass it on.

Version 0.16. Every file has its version in its name
(`diag-disk-v0.16.N.atr`), and the dead test's screen shows it at the right
of its bottom line, after the machine (`XL/XE V0.16.N`). N is the build number: it goes up by one with
every test build of 0.16, so the newest file has the highest. This guide leaves the
`-v0.16.N` out of the names. (The pictures here come from earlier builds:
they still have a title bar along the top, which no screen has any more, and where a screen has changed since,
the guide shows it as text.)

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
| **The cartridge** | `carts/diag-cart-8mbit.bin` (for the 8 Mbit MaxFlash's flasher) and `carts/diag-cart-8mbit.car` (for emulators) | 8K; an 8 Mbit MaxFlash cartridge | the best test: every test on one menu, run from its own ROM: nothing to load, so it works when the RAM is too sick to load a program. See [From the cartridge](#from-the-cartridge) |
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
2. [Starting up: the boot disk, the cartridge and its dead test, its log on a PC, an upgraded machine, a key or button held down](#starting-up)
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
test (see [How to go on](#how-to-go-on)), the boot disk, the disk set and every tape; and
the 8K standalone dead test for its two functions, the code again and
the screen off (it has nothing to go on to). One table for all of them:

| Function | Key | Console | Stick (1 or 2) |
|---|---|---|---|
| go on: a hold, a result, the next test, back to the menu, run the menu's line, test 3's "one dead" | SPACE | START | right |
| yes | Y | START | right |
| no | N | SELECT | down |
| the tones again (the beep code or the pass tune); in the dead test the code and then the spoken lines, from the start | T | SELECT | down |
| full-screen flashes on and off (easier to see when the picture is garbled); in the dead test the same as the tones, whose beeps flash the border | F | OPTION | up |
| re-test, at an end with nothing to go on to (the last screen of a tape without a menu, the RAM tapes' result, the memory test's summary) | R | START | right |
| menu down / up (on the cartridge's, 9 is the stop between 7 and 0) | (a number key runs its line) | SELECT / OPTION | down / up |
| skip (the RAM test, test 1's count of the cartridge's banks, test 5's open-input check; test 3) | S (X in test 3) | SELECT | left |

Fire acts on no prompt: it is still tested (test 4), and looked at as
held at the start: a fire button held is warned of and named (`HELD:
FIRE`) and costs you no other key; the joystick test fails it as stuck.

**Let go of a key once it has acted.** After a press is taken the
diagnostic waits for the key, console key or stick to be let go before it
shows the next screen. It waits about eight or nine seconds at most (six
with ANTIC out). An input still down then is taken for stuck: you get the
same friendly warning as at the start (three "pew" beeps, the border
unchanged), and only what is down is ignored from then on (the keyboard; the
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
`T/SELECT/↓=TONES  F/OPTION/↑=FLASH`). They are the same whatever is bad: if
one way does nothing, try the next.

Where three ways can't be:
- **the input under test**: the keyboard test (2) ends by START or right;
  the console key test (3) goes on by SPACE or right and is skipped by X
  or left; the joystick test (4: every direction and fire) ends by SPACE
  or START, and the paddle test (5) by SPACE or START;
- **one screen with four functions** (the 8K RAM tape's first summary on a
  machine with 16K or more: go on, tones, flash and re-test): re-test
  there is R, OPTION or left, and the flashes F or up
  (`SPACE/START/→=GO ON  R/OPTION/←=RETEST`, `T/SELECT/↓=TONES  F/↑=FLASH`);
- **no RAM** (the dead test with bank 1, zero page or the stack bad):
  nothing goes on, so there is no go-on way (`NO GO ON: BANK 1 BAD`);
- **POKEY out**: the keyboard is never read; START and a stick's right go
  on;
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
bottom row). On the menu the RAM is then not tested (the boot disk's line 0
says `SKIPPED`). It also skips the cartridge's count of its own banks in
test 1 (see [From the cartridge](#from-the-cartridge)). A tap of S is
enough. **Hold SELECT or left until the bank being tested ends:** they are
looked at only between two banks. A key held down through the start is
ignored (see [A key or button held down](#a-key-or-button-held-down)), and
each of the three skips on its own, so one held or stuck keeps no other from
skipping. The memory test stops after its pass on SPACE, START or right.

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

**Nothing moves on by itself**, with one exception: the RAM test's result where
the ROM test comes next (the boot disk, the cartridge and the 32k+ tape).
It plays its code three times, about half a minute, then goes on, so a machine left alone runs on to the ROM test. SPACE,
START or right goes on at once; T, SELECT, down, F, OPTION or up stops
the count, and then it waits. Every question
waits too, the border blue, and a test that asks about a sound keeps
playing it until you answer.

**A key counts only when its chip answers** (every format). As the suite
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
  ANTIC out: no menu, the tests run in order, test 7 says `NOT TESTED`,
  and the keyboard and the sticks drive it;
- a key or button held down as the suite starts is shown and skipped
  (see [A key or button held down](#a-key-or-button-held-down));
- with nothing left to press, each result plays its sound three times and
  goes on by itself, a question goes unanswered (its test has no result,
  `-`, as if you had pressed X, or, with an item it already found bad,
  that fail) and the next test follows, and the menu runs the tests in
  order;
- a test with nothing left to end it goes on by itself after about four
  seconds; the keyboard test (2) after a count of 15 seconds, also when
  START can't be read and a stick was dropped as stuck (see
  [Keyboard and console keys](#keyboard-and-console-keys-tests-2-and-3));
- a test whose own part is out doesn't run: its line says `TEST n NOT
  TESTED`, with the notice (yellow): tests 2 and 5 with POKEY out,
  3 with GTIA's console port out, 4 with the PIA bad, 7 with no picture.
  The cartridge's and the 32k+ tape's menu says `CAN'T TEST` and the bad chip; the old menu and
  results page, on the boot disk and the 16K system tape, say `NOT TESTED` too. A key or button held at
  the start isn't a part out: that test runs and finds it.
The cartridge's chip check before the RAM test's result asks again, and drops
the keys of a chip it finds bad from then on (with no picture GTIA's
console port not answering is GTIA BAD); the memory test stops reading
the keyboard once POKEY stops answering (so a POKEY lost in a pass
doesn't stop it). The cartridge's memory test reads only the keys the
cartridge trusted when it was started (a key or stick the dead test found
held or bad stays ignored there), and back at the menu the same ones are
still ignored. Six of the 8k tapes and their disks load in two parts to have
the room for this (see [Cassettes](#cassettes)).

## Starting up

### From the boot disk

`disks/diag-disk.atr` is a disk image you boot, on any Atari with 8K or
more; it needs no DOS. Mount it as D1: on an SIO adapter (AspeQt,
RespeQt, SIO2SD, FujiNet), or write it to a single-density disk (90K,
which every drive reads: 810, 1050, XF551) with a PC tool or a disk
copier. Take any cartridge out, BASIC too (see
[BASIC cartridges](#basic-cartridges)). You don't need to hold OPTION on
an XL/XE. Switch on with it in drive 1:

1. The RAM test starts at once. Its result plays its code three times
   and goes on by itself (SPACE, START or a stick's right goes on at
   once; T, SELECT, down, F, OPTION or up stops the count).
2. The ROM test loads and runs; then its result loads (`LOADING...` on
   row 23 under the test's page, a few seconds more: the result's keys
   are in the part that has test 3) and waits.
3. The menu:

![Boot disk menu](img/disk-01-menu.png)

1. `0 RAM`: the RAM test again; its result comes back to the menu (by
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

The ROM test's self-check line says `DIAG DISK`.

### From the cartridge

`carts/diag-cart-8mbit.bin` is the cartridge: a raw 1 MB image for an
8 Mbit MaxFlash flash cartridge (see [On an 8 Mbit
MaxFlash](#on-an-8-mbit-maxflash) for writing it).
`carts/diag-cart-8mbit.car` is the same cartridge as a `.car` file (type
75, the same 1 MB after a 16-byte header): the one to load in an emulator;
the MaxFlash's flasher takes the `.bin`. The image for
the smaller 1 Mbit (128K) MaxFlash is no longer made: the cartridge is
8 Mbit only. The cartridge holds only
the diag tests, with no Maxflash menu in front. The tests run from the
cartridge itself, not from RAM, so it works on any Atari, an 8K 400
included, and on a machine whose RAM is too sick to load a program.
Switch on with it in:

1. The dead test runs first, with no RAM needed (see [The
   dead test](#the-dead-test)). On a good machine it shows `PASS` for 15 s,
   then tests again, round after round, until you press SPACE, START or a
   stick's right; on a fault it shows, beeps and says what is wrong, round
   after round too.
2. The RAM test starts (green border and a chirp, then blue while it
   tests) and ends
   on the RAM test's result, which plays its code three times
   and then goes on by itself, as on the boot disk. Just before the
   result it checks ANTIC, GTIA, POKEY and the PIA again, as the dead
   test does: a chip that fails is a fault here too (see [RAM test (line
   0)](#ram-test-line-0)).
3. The ROM test runs next and waits on its result. SPACE, START or a
   stick's right goes to the menu.

#### The menu

One page has everything: all 20 lines (an XL/XE's `MMU` on the line where a
400/800 has its third OS chip), the same ones in the same places as on the
dead test and on the tests' own screens, each with its result.

![The menu](img/cart-01-menu.png)

1. **The verdict.** `PASS` only when every part was tested and is good.
   `NOT ALL TESTED`: nothing bad, but a line has no result yet, or can't be
   tested. `FAULT:` and the part, with one bad part; `MANY FAULTS: CHECK THE
   POWER SUPPLY` with two or more.
2. **The parts.** Green `OK`; red `BAD:` and what was found, as many red
   lines as there are bad parts; grey `NONE`, what this machine hasn't got (a
   400/800's `BANKS 5-8` and BASIC, an extra bank where there is none); grey
   `CAN'T TEST: PIA BAD`, a test whose chip is bad (`CAN'T TEST: MMU BAD` for the
   RAM an XL/XE's bad MMU switches); the name alone, not run yet. A chip is named here and on the dead test, on no
   test's screen.
3. **The number at the right** is the key that runs that line's test: 0 the RAM test,
   1 the ROM test, 2 to 7 the rest. The chosen test's first line is inverse.
4. **The keys.** SPACE, START or a stick's right runs the chosen test; SELECT or down
   and OPTION or up move it; 0 to 7 run a test at once; 9 is the long memory test
   (16K or more), and moving gets there too, between 7 and 0 (`9=LONG RAM` is
   then inverse): so it can be run with no keyboard. After a test the next one is chosen, so START again and
   again runs them all.
5. **The machine and all its RAM**, at the right of the last line: `400/800 48K`,
   `XL/XE 128K`, `800 INCOGNITO 1072K`. How the size adds up:
   [The top and the bottom of every screen](#the-top-and-the-bottom-of-every-screen).

A test run again replaces its own result and no other; left with X, it keeps the one
it had. The RAM test and the long memory test leave every other line as it was.

After the last test the menu is the end of the run: the same page, with the end's
sound once ([The beep code](#the-beep-code)). A key ends the sound and does what it says.
Test 7 run alone ends with that sound too, the sound of all the results, as a whole run does.
With no picture there is no menu: any key, console key or stick direction at the end runs
everything again.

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
  menu (T, SELECT or down the tones; F, OPTION or up the flashes). Every result is
  still there.
- **Test 1's `CARTRIDGE` line** is the cartridge checking every
  bank it uses, the dead test's and its words too, against the CRC32 stored in
  each.
  While it checks, the line counts them: `CARTRIDGE  BANK 12 OF 95`.
  That takes about 21 s; then it says `OK`, or `BAD` (the verdict
  `FAULT: CARTRIDGE`). To read an XL/XE's own ROMs the cartridge
  switches itself off for a moment.
- **S, SELECT or a stick's left skips that count** (Mike: "the cart check takes a lot
  of time so it should have a skip"; the three ways of a skip): `S/SELECT/←=SKIP`
  on row 22. A press counts any time since the test began; the ROMs are still
  read. The line keeps the bank it stopped after. A tap of S is
  enough; hold SELECT or left until the count goes up by one, as they are
  looked at between two banks, about four times a second. A skipped check is not a pass: the verdict is
  `NOT ALL TESTED`, on the menu too. Test
  1's result, and the end's, are steady yellow and the notice (long,
  short, long: not every test ran). If something failed, that is the verdict,
  red. S, SELECT and a stick's left (either
  port) each work on their own: one counts once it has been seen up
  since the test began, so one held from before, or stuck, never skips,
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

The cartridge's 1 MB has room for the
dead test's spoken results, and for its naming of the OS ROM
with no RAM at all (see [With no RAM at all](#with-no-ram-at-all)).

### The dead test

The cartridge starts in the OS's diagnostic mode: at power-on the OS jumps
to it before it uses any RAM. So the dead test runs on a machine with no
working RAM at all, with its own font and its own screen, both in the
cartridge. All it needs is the CPU, the cartridge slot and the OS chip the
machine starts from: on a 400/800 with OS rev B the $F000 chip, with rev A
the $E000 and $F000 chips; on an XL/XE its one OS chip.

It tests every part it can, shows them all on one page, says what it found,
and does it again, round after round, until you go on. A part that fails
only once the machine is warm shows in a later round.

#### What you see and hear

1. **The start.** The screen is dark with a dark blue border, the colour of
   work. If a key, a button or a stick is held down you hear three short
   "pew" beeps, a friendly warning (see
   [A key or button held down](#a-key-or-button-held-down)).
2. **The page fills in.** The part names come up with `TESTING` on the top line,
   and each result appears as its part is tested. There are no colours yet.
   This takes about 7 seconds.
3. **The result.** All lines take their colour at once: green is `OK`, red
   is `BAD`, grey is `NONE` or `CAN'T TEST`. The top line and the border turn
   green for a pass, red for a fault.
4. **The sound.** After 3 seconds:
   - on a pass, "dead test pass", on the TV and then on the console
     speaker. The page comes back until its 15 seconds are up;
   - on a fault, the beep code of the first bad line, once, on the TV and
     the console speaker together, the border flashing with each beep. Then
     every line is spoken in the page's order, good or bad ("P I A pass",
     "bank two bit three bad"), each on the TV and then on the speaker. The
     screen is dark while it beeps or speaks. Between two lines the page is
     back for about 2 seconds.
5. **The next round,** from the start.

A round takes about 15 seconds on a good machine. With a fault it takes a
little over a minute.

This is a good XL/XE:

```
PASS
PIA        OK
ZP OK     STACK OK      BANK 1 OK
BANK 2     OK
BANK 3     OK
OS         OK   REV 2
SELF-TEST  OK
MMU        OK
ANTIC      OK
GTIA       OK
POKEY      OK



SPACE/START/→=GO ON       XL/XE V0.16.N
```

And a 400/800 with a bad bit in bank 2:

```
FAULT: BANK 2
PIA        OK
ZP OK     STACK OK      BANK 1 OK
BANK 2     BAD: BIT 3
BANK 3     OK
OS $D800   OK   REV A/B
OS $E000   OK   REV B
OS $F000   OK   REV B
ANTIC      OK
GTIA       OK
POKEY      OK



SPACE/START/→=GO ON     400/800 V0.16.N
T/SELECT/↓=TONES  F/OPTION/↑=FLASH
```

The top line is the verdict: `PASS`, `FAULT:` and the bad part (the first one, if
there are two in the same part of the machine), or `MANY FAULTS: CHECK THE
POWER SUPPLY` (see [Many faults at
once](#many-faults-at-once-check-the-power-supply-first)). The same lines
stand in the same places on the menu. No screen has a title line: the bottom
lines have the keys, and at their right edge the machine and the version.

**Zero page, the stack and bank 1 share the third line.** They are still three
tests, with three results, three spoken phrases and bank 1's beep code: only
the line is one. `ZP` is zero page. Each has its own word: `OK`, `NO RAM`,
or `BAD` and its bad bits as digits (`BANK 1 BAD 4`: bit 4; `BAD 047`: bits 0, 4
and 7; a `+` at the end when there are more than fit: zero page has room for two,
the others for three). The line is red when any of the three is bad, and green
once the last of them is good; while bank 1 is still being tested it has no colour.
`UNSTBL` is `BAD: UNSTABLE`. On an 8K machine bank 1 reads `OK 8K`.

**An Incognito board is named** in place of the machine: `INCOGNITO V0.16.N`,
in an 800's map or its XL/XE one (the OS lines show which: three of them, or
`OS` and `SELF-TEST`). The dead test finds it by reading two bytes the board
always answers with, $D383 and $D384; it never writes there. With no good
RAM the page says `400/800` or `XL/XE` as on any machine.

#### How to go on

- **SPACE, START or a stick pushed right** (either port) goes on to the RAM
  test, at any moment, whatever else is bad. A press while it tests acts
  once the page is judged; a press in the first second can be missed, so
  press again.
- **With bank 1, zero page or the stack bad nothing goes on:** the tests
  can't run without them. The bottom of the page says which, `NO GO ON: BANK
  1 BAD`. Fix that first.
- **T, SELECT or a stick's down** plays the tones again. **F, OPTION or a
  stick's up** asks for the flashes. In the dead test they are the same
  thing: the code from its start, beeps and flashes together, then the
  spoken lines from the first. A good page has no code, so they do nothing
  there.
- **A press in a note** acts when the note and its quiet are over, 2.3
  seconds at most.
- **A key counts only while its chip answers,** and only once it has been
  seen let go. The keyboard is POKEY's, START, SELECT and OPTION are GTIA's,
  the sticks are the PIA's. So with one of them out, use another way. The
  bottom lines always name all three.
- **With no way left** (all three chips out, or their keys held down) the
  dead test goes on by itself after one whole round, if bank 1 is good.
- **With bank 1 bad** a stick plays the tones or the flash only while the
  page is up. SELECT, OPTION, T and F also count in the dark.
- **A worn stick, SELECT or OPTION contact** that closes by itself starts
  the beeps again each time, so the spoken lines may never come. Unplug the
  sticks first.

#### The beep code

The code says which part is bad to someone with no picture:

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
| An XL/XE's MMU | none | none | none | the fail tune alone: the screen and the words say what |

<!-- /signals: deadcode -->

Each code is the fail tune (dun dun DUNNN) and 1.4 s of quiet; for a chip,
the marker, two quick high blips; the long beeps (where); 1.4 s of quiet;
the short beeps (what); 1.4 s; and the closer, one very long low beep. A
count above four comes in fours: bit 4's five short beeps are four, a gap,
one. The marker is what tells the PIA's four long beeps from a RAM bank 4 in
the full tests. An XL/XE's MMU has no number of its own: its code is the
fail tune alone, as in the full tests, and the page and the words say the rest. Zero page and the stack beep as bank 1; the screen and the
words tell them apart. The table says a bank's lowest bad bit; the screen
shows every one.

#### What each line means, and what to check

Before anything else, with any fault: switch off, wait a few seconds and
switch on again. Take out everything that is plugged in but the cartridge
and the TV. Then work down this list, easiest first:

1. **The power supply** (see [Many faults at
   once](#many-faults-at-once-check-the-power-supply-first) for how to
   measure it).
2. **The cartridge's contacts,** and the slot's: clean and dry.
3. **What you can see:** boards not fully in, chips lifting out of their
   sockets, green or white corrosion, cracked joints at the connectors, a
   bent pin.
4. **The contacts of the part the line names.** With the power off and the
   supply unplugged, press a socketed chip or a RAM board firmly home, or
   lift it a little and push it back. A dirty contact is more common than a
   dead chip.
5. **The traces to it,** with a meter and the power off.

Only then think of a new chip.

| Line | What it says | What it means, and what to look at |
|---|---|---|
| `PIA` | `NOT THERE` | nothing answers: its socket or its power, then the chip |
| | `REGISTER SELECT` | one of its two address lines doesn't reach it (see [The PIA's register selects](#the-pias-register-selects)) |
| | `REGISTERS` | it answers but doesn't keep what is written: its socket, then the chip |
| | `UNSTABLE` | good in its own test, not when another part needed it: a loose contact |
| `ZP` (zero page), `STACK` | `BAD` and the bits' digits | the first two pages of bank 1, which everything needs: read it as `BANK 1`. The three share one line |
| `BANK 1` to `BANK 3` | `BIT n`, `BITS 0 2 5` | these data bits read wrong in $0000-$3FFF, $4000-$7FFF or $8000-$9FFF. One bit is one RAM chip or one line to it: see [When something fails](#when-something-fails) and the [RAM chip map](design/ram-chip-map.md). Many bits: a RAM board's contacts, a RAM chip select, the supply. With a RAM expansion fitted, `BANK 2` can be the expansion's RAM: see [On an upgraded machine](#on-an-upgraded-machine) |
| | `NO RAM` | nothing answers where RAM must be. On an 800, reseat the RAM boards, the first slot's most of all |
| | `UNSTABLE` | it passed one test and failed the next: contacts, then the supply |
| `OS $D800`, `$E000`, `$F000`; `OS` on an XL/XE | `NOT THERE` | nothing answers: an empty socket or a chip not making contact |
| | `UNSTABLE` | a byte read twice gave two values: a dirty socket or a failing chip |
| | `BIT n` | that bit never changes: a data line, a contact, or a blank chip |
| | `UNKNOWN` | it reads the same every time but matches no ROM in the list: an OS this list doesn't have, or a chip that has lost bits. If you know the machine has a standard OS, clean and reseat it |
| | `WRONG SET, REV x` | an Atari chip from another revision than its neighbour: a mixed board |
| | `SWAPPED, REV x` | the $E000 and $F000 chips are in each other's sockets |
| | `$C000 ...`, `$E000 ...` | (XL/XE) which half reads wrong. A 1200XL has a chip for each half |
| `SELF-TEST` | `NOT THERE`, `UNKNOWN` | (XL/XE) the self-test part of the OS chip doesn't come in, or reads wrong. With `OS` good, look at the PIA's port B and the MMU chip that switch it in |
| `MMU` | `OS STAYS IN`, `SELF-TEST STAYS IN`, `BASIC STAYS IN` | (XL/XE) the PIA's port B says "out" and the ROM is still there: the line from the PIA to the MMU (PB0 the OS, PB7 the self-test, PB1 BASIC, on an XE Game System PB6 the game, which reads as `BASIC` too), then the MMU. The voice says "M M U bad" and, for the first two, which ROM. The dead test goes on all the same |
| | `OS AND RAM`, `SELF-TEST AND RAM`, `BASIC AND RAM` | the ROM and the RAM beneath it answer together: the MMU selects both |
| | `CAN'T TEST: PIA BAD`, `CAN'T TEST: BANK 1 BAD` | the test switches through the PIA, and it runs in bank 1's RAM: fix that line first |
| `BANK 2` | `CAN'T TEST: MMU BAD` | (XL/XE) the self-test stays in, in bank 2's place at $5000: what the bank's test read there was the ROM, so the RAM is not blamed. Fix the `MMU` line, then this one gets its result |
| `ANTIC` | `VCOUNT` | its line counter is stuck or counts wrong: its socket and its clock, then the chip |
| | `UNSTABLE` | good in its own test, not when GTIA's needed it: a loose contact |
| `GTIA` | `NOT THERE` | nothing answers: its socket, then the chip |
| | `PAL FLAG` | it says PAL where ANTIC counts NTSC, or the reverse: chips of two kinds, or a bad one |
| | `COLLISIONS` | it doesn't see a player touch the text: the chip, or its lines from ANTIC |
| `POKEY` | `NOT THERE` | nothing answers: its socket, then the chip |
| | `RANDOM`, `TIMER 1`, `2`, `4`, or several | that part of it is dead: reseat it, then the chip |

Lines that are not faults:

- **`NONE`** is something this machine doesn't have: banks 2 and 3 on a 16K
  machine, bank 3 on a 32K one, the self-test in an OS that has none.
- **`OK   8K`** is half a bank, the last RAM in the machine: bank 1 on an 8K
  machine, bank 2 on a 24K 400/800. If yours should have more, the next 8K
  board isn't answering: reseat it.
- **`CAN'T TEST: PIA BAD`** (or `ANTIC BAD`) means the test needs a chip
  that is bad. The chip has its own red line. Fix it, and this line gets a
  result.
- **A named replacement OS** (Omnimon XL, QMEG-OS and others) is `OK` with
  its name.

A RAM line shows every bad bit, up to seven; all eight bad reads `NO RAM`. The
voice names up to three bits, or four when they are 0 to 3 or 4 to 7 (a RAM
chip four bits wide); with any others it says the bank is bad, and the bits are on
the page. Every bank has its own line, so faults in bank 1 and in others show
together. With bank 1, zero page or the stack bad nothing past the dead test
runs: fix that first.

RAM that shows up at two addresses at once can read as two bad bits, `BITS 6
7`: look for an address line first, not for two chips. The 8K at
$A000-$BFFF is under the cartridge; the RAM test after this one tests it.
POKEY's serial output can't be checked from inside the machine.

#### Dead chips, and what still works

- **ANTIC bad:** the only colour is the red border. If ANTIC still draws at
  all, the page is there without its colours. The words still come at the
  right speed. The tests after it run by their sounds.
- **GTIA out:** there is no picture at all, as GTIA makes the video signal.
  The beeps, the words, the keyboard and the sticks still work. Press SPACE
  or push a stick right to go on.
- **POKEY out:** there is no TV sound from it and no keyboard. The beeps and
  the words come from the console speaker alone. Press START or push a stick
  right.
- **The PIA bad:** the sticks aren't read. Press SPACE or START. Bank 2 and
  bank 3 are still tested. On an XL/XE bank 2, the OS, the self-test and the
  MMU can say `CAN'T TEST: PIA BAD`, because the PIA switches what is there.
- **An XL/XE's MMU bad:** nothing stops. The line is red, the round plays the
  fail tune and says "M M U bad", and SPACE, START or a stick goes on to the
  full tests, which leave out what the MMU switches (`BANK 4` and the extra
  banks: `CAN'T TEST: MMU BAD`). With bank 1 bad the MMU isn't tested (`CAN'T
  TEST: BANK 1 BAD`): its test must run in RAM, because BASIC lies under the
  cartridge.

The console speaker is inside a 400 or 800, so you need no TV sound (the
Atari 400/800 System Service Manual, section 4.2.1:
<https://archive.org/details/Atari400800SystemServiceManual1981-04>). On an
XL/XE it is mixed into the TV's sound (GTIA's pin 15: the 800XL Field Service
Manual,
<https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984>,
and the Sams Computerfacts for the 130XE,
<https://archive.org/details/samscomputerfactstechnicalservicedataatarimodel130xecomputer1986sams>).
Everything is said twice, on the TV and then on the speaker, so with one of
them silent you still hear it. A POKEY that passes its line but is silent on
the TV points at the sound output or the TV.

After you go on, the full tests run what they can. The menu names the bad
chip on its own line, and a test that needs it says `CAN'T TEST`.

#### Many faults at once: check the power supply first

With two or more unrelated parts bad, the top line says `MANY FAULTS: CHECK THE
POWER SUPPLY`, and after the beep code you hear "check the power supply"
before the lines. The parts are the PIA, the RAM, the OS, ANTIC, GTIA and
POKEY. Several bad banks are one part. An OS chip that is `UNKNOWN`,
`SWAPPED` or of the `WRONG SET` doesn't count: it answers, so it is a
question of which chip is fitted.

Several parts failing together is the mark of a supply whose 5 V has gone
wrong. The cartridge can't measure it; it goes by the pattern. So do this
before you touch any chip:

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
4. **Then test again on a good supply** and read the faults one by one.

The 800XL's black, resin-filled supply (the "ingot", Atari part C061982)
is known for this: when its regulator fails the 5 V rises, 8 to 9 V have
been measured, and it takes chips with it, the RAM usually first. Owners'
reports:
<https://forums.atariage.com/topic/293810-ingot-power-supply-garbage-can/>,
<https://forums.atariage.com/topic/217507-bad-power-supply/> and a
restoration that traced its bad RAM to the supply:
<https://classic-computers.org.nz/blog/2010-08-29-restoring-an-atari800XL.htm>.

If the supply is good, look for one cause that reaches several parts: a data
line stuck on the whole bus, or a bad connector between two boards.

#### With no RAM at all

With no good RAM bank there is nowhere to keep a page. So each line is
tested, shown alone in its own place for about 3 seconds, spoken, and then
the next one comes:

```
FAULT: RAM
PIA
ZP        STACK         BANK 1
BANK 2     BAD: NO RAM
BANK 3
OS $D800
OS $E000
OS $F000
ANTIC
GTIA
POKEY



NO GO ON: BANK 1 BAD    400/800 V0.16.N
T/SELECT/↓=TONES  F/OPTION/↑=FLASH
```

(On zero page's, the stack's or bank 1's own turn the third line shows that one's
result and the other two names: `ZP        STACK         BANK 1 NO RAM`.)

The border is red all through. Bank 1's beep code plays on its turn, before
its words. A round takes about a minute and a half. A name with nothing
beside it only waits for its turn; it isn't bad.

Nothing goes on to the full tests. T, SELECT or down, and F, OPTION or up, go
back to bank 1's line and its code, while a line is showing. SELECT, OPTION
or a stick that is already down as a line comes up is ignored until the
next one: let go and press again.

What to check: the supply first. On an 800, reseat the RAM boards; without
the first slot's board bank 1 reads `NO RAM`, and zero page and the stack are
bad with it. Then read the PIA's and ANTIC's lines before you suspect the RAM
chips: ANTIC refreshes the RAM, and a bad PIA can switch an XL/XE's memory
around. RAM chips rarely all die at once, unless a supply killed them.

**Start from power-on.** RESET goes through the dead test too, but a program
that was running may leave an interrupt on that fires before the dead test
can stop it, and a 400/800's RESET needs a working OS ROM. Switch off and on
instead.

#### The PIA's register selects

The PIA picks its registers by two address lines: A0 goes to its pin 35
(RS1) and A1 to its pin 36 (RS0). If one doesn't reach it, two registers
read as one and a value meant for one lands in the other. On an XL/XE the
PIA's port B is the memory controller, so that can switch the OS ROM out from
under the processor. The dead test checks the PIA first, with values that do
no harm wherever they land, and says `BAD: REGISTER SELECT`.

With the power off, measure A0 from the CPU to the PIA's pin 35 and A1 to its
pin 36. Look for a socket contact, a cracked joint or a broken trace. The PIA
is A102 on a 400 or 800 and U23 on an 800XL or 130XE. Checked on the
schematics: the 400's (the Atari 400/800 Field Service Manual, Figure 2-2A,
page 2-4: <https://archive.org/details/atari400800fieldservicemanualmay1983>),
the 800XL's (the 800XL Field Service Manual, linked above) and the 130XE's
(the Atari XE Field Service Manual, Figure 2-1:
<https://jsobola.atari8.info/DEREATARI/literatdere/Atari%20XE%20Field%20Service%20Manual.pdf>).
The 800's own schematic wasn't checked; its PIA answers at the same
addresses.

**A bad PIA can make good RAM look bad.** On a 130XE it can switch other RAM
in at $4000-$7FFF. So with the `PIA` line red, fix that before you change any
RAM. A real XL/XE with A1 stuck low also switches its own OS out as it
starts, so no tape or disk loads at all: use the cartridge, whose dead test
starts before the OS touches the PIA.

#### The standalone dead test

`carts/diag-deadtest.car` (a standard 8K cartridge) and
`carts/diag-deadtest.rom` (the raw 8K, for an EPROM) are for any 8K
cartridge. It is an older, smaller program: the RAM alone, with version
0.15's screen and beep codes and no words. It tests once and stays on its
result, and nothing goes on. On a fault T, SELECT or a stick's down plays the
code again, and F, OPTION or up turns the screen off while held. Its border
stays black while it tests.

Its codes have no marker, an OS chip's isn't among them, and every count
plays straight. It has no room to check the other chips, so with ANTIC's
line counter stuck it stops at its first screen, and with the PIA missing it
can call good RAM `NO RAM`. The 8 Mbit cartridge tells you which chip it is.

### Logging the dead test on a PC (SIO2PC)

The 8 Mbit cartridge's dead test also sends its page as plain text out
of the SIO port (the one the disk drive plugs into), so a PC with an
SIO2PC adapter can show and save it. You need nothing on the Atari,
and the dead test runs the same with nothing plugged in. It helps most
on a machine with no picture, and it leaves a log you can keep or send.

Only the cartridge's dead test sends it. The boot disk and the disk set
load through that port, so it isn't free there. The full tests, the tapes
and the standalone 8K dead test never send it either.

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

**What you get.** Once a round, as soon as the page has its result, the
page itself, a line for each line that isn't blank, and after them the keys'
first line, which has the machine and the version (the tones' keys are left out):

```
FAULT: BANK 2
PIA        OK
ZP OK     STACK OK      BANK 1 OK
BANK 2     BAD: BIT 3
BANK 3     OK
OS $D800   OK   REV A/B
OS $E000   OK   REV B
OS $F000   OK   REV B
ANTIC      OK
GTIA       OK
POKEY      OK
SPACE/START/>=GO ON     400/800 V0.16.N
```

Every line means what it means on the screen (see [What each line
means](#what-each-line-means-and-what-to-check)). With no RAM there is no
verdict and no keys' line: each line is sent by itself, just before it is shown,
all the way round and then again.

**Good to know:**

- The page takes about 0.4 s to send, with the screen dark. A key pressed
  meanwhile still counts.
- The rate is 9,623 baud on an NTSC machine and 9,535 on a PAL one, both
  close enough to 9600 for any PC.
- It needs POKEY: POKEY sends it. With POKEY out nothing is sent. A POKEY
  that works only in part may send nothing or garbage, and the dead test
  goes on either way: it never waits for the port. A POKEY whose serial
  output alone is dead can't be seen from inside the machine: the screen
  says `POKEY      OK` and the PC gets nothing.
- A disk drive left plugged in ignores the text. A drive acts only on a
  command sent with the port's COMMAND line low, and the dead test
  leaves that line high.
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

### On an upgraded machine

**An Incognito (800) or an Ultimate 1MB (XL/XE)** runs its own BIOS before
any cartridge. In that BIOS, before you start the diag:

- Turn **SpartaDOS X off**. While it is on, the board hides the cartridge
  slot.
- Turn the **internal BASIC off**. The diag looks at the RAM under the
  cartridge with the cartridge switched off, and an Incognito's own BASIC
  comes in there: a 48K machine then counts as 40K, and its top 8K isn't
  tested.
- **Start it as any cartridge, not with "Boot diagnostic cart".** That way
  the board keeps the cartridge's bank switching to itself, and this
  cartridge can't run without it.
- An Incognito in XL/XE mode: **nothing in joystick ports 3 and 4.** Their
  lines carry the XL/XE's memory switching then, and a stick there can look
  like a bad PIA.
- An OS in battery-backed RAM: **its write switch off.** The dead test
  writes one byte at $CFFF.

Take other cartridges and boxes out first, as on any machine.

**A black screen** there can mean dead main RAM. The BIOS needs RAM before
it can draw anything or start a cartridge, so the dead test may never get
its turn. It doesn't mean the cartridge is bad.

**The name and the size.** An Incognito is named at the right of the dead test's
bottom line (`INCOGNITO V0.16.N`), and at the right of the RAM test's, test 1's and
the menu's (`800 INCOGNITO 1072K`) with all the RAM that answers ([The top and the bottom of every
screen](#the-top-and-the-bottom-of-every-screen)). `800 INCOGNITO 48K` means its
extra RAM is off in its BIOS set-up.

**The RAM lines.** An Incognito has all its main RAM on one chip: a bad bank
or bit means that chip or the board, not a card you can swap. Its megabyte is
`EXP. RAM`'s, every one of its 64 banks tested by the RAM test and the long memory
test ([RAM test](#ram-test-line-0)): `EXP. RAM   OK   1024K`, or red with the bank
and the bit. With the extra RAM off in the BIOS the line is grey, `NONE: OFF IN
SET-UP`: nothing is wrong, turn it on there to have it tested. In its XL/XE mode
its 1088K is `BANKS 5-8` (64K) and `EXP. RAM` (960K), as any 1088K XL/XE's.
With its Mosaic RAM on and its Axlon RAM off, the count leaves the bank register
at whatever byte it read at $CFFF, and `BANK 4` shows the 4K at $C000 of the
Mosaic bank that is then in (`OK   52K`); an Incognito's Mosaic banks are not walked.

**An Axlon-type RAM card in an 800** is `EXP. RAM`: every bank it switches in at
$4000-$7FFF but the one that is main RAM (`BANK 2`), found by what answers and
each tested, by the RAM test and the long memory test. The dead test and the
8K memory test check the bank that is in. Up to v0.16.34 the dead test called a
good card `BANK 2     BAD: NO RAM` where it also takes its bank number at
$0FC0-$0FFF, as Axlon's own do, and the long memory test stopped on a blank
screen; the standalone dead test still says `NO RAM` for it. The long memory test
needs 48K, and no BASIC cartridge, with such a card.

**A Mosaic 64K RAM Select in a 400/800** is `EXP. RAM   OK   16K` and the total
`400/800 64K`: its four banks of 4K at $C000-$CFFF, chosen by a write of anything to $FFC0
to $FFC3 ([its manual](https://archive.org/details/mosaic-64-k-select-ram-owners-manual-with-updates-and-insert)).
`BANK 4` is `NONE`: the 4K are counted once, as the board's. A bad bit reads
`BAD: BANK $C1 BIT 3`, the bank that a write to $FFC1 brings in. More such boards in
one machine add 16K each. `BAD: BANK SWITCH`: one of the two select lines switches nothing. The
test leaves the board's RAM out, as a write to $FFE4 does, until the next power-on or
write to $FFC0. A board strapped as the second one ($FFD0 up) and alone isn't found.

**A bank register at $CFFF in an XL/XE** (the MiSTer core's "RAM XL 4MB(Axlon)", an
Antonia set so) is `EXP. RAM` too, looked for where port B switches no bank: `XL/XE 4144K`,
64K + 255 x 16K. The 32k+ tape doesn't look for it.

**Newell's 4 MB in an XL/XE** is `BANKS 5-8  OK   64K`, `EXP. RAM   OK   4016K` and `XL/XE
4128K`. All eight bits of port B are its bank's, and its window is always open, so
three lines read differently on a good one: `SELF-TEST  NONE` and `BANK 4     NONE` (port B
can't bring the self-test in or put the OS out), and test 1's BASIC is `NONE`. With the
board's PB7 switch closed, as Atari's OS wants it at power-up, `SELF-TEST` is `OK`, and
the self-test covers part of every bank with bit 7 low: their first 6K are then left
out, so open the switch for the whole test. Up to v0.16.40
the diag called it bad (`MMU        BAD: OS STAYS IN`, `SELF-TEST  BAD: NOT THERE`). Use the
cartridge: the 32k+ tape's program lies in that window and doesn't run with this board, and the ROM test of the
8k and 16k tapes and the boot disk calls the OS unknown.

All of these are from the boards' documents, the simulator and the MiSTer fault core,
where each was found, sized and tested right: none has been tried on a real one.

**An expansion's faults on the dead test.** It has no line for an expansion, but a bad
one can stop there:

- **`BANK 2     BAD`** (a bit, or `NO RAM`): on an Axlon-type card in an 800, a
  register at $CFFF in some XL/XEs (the MiSTer core's), a Newell 4 MB and a 64K 400, the RAM at $4000-$7FFF *is* the
  expansion's. Look at that board, its contacts and its 5 V before the machine's
  own RAM.
- **`MMU        BAD: BANK SWITCH`** (XL/XE): port B's bank bits don't reach the extra RAM.
  On an upgraded machine that is the expansion's wiring as well as the MMU's or the PIA's.

**A weak 5 V supply** is likelier with an expansion: every board takes its share of
it, and old supplies have little to spare. It shows as wrong bits that come and
go, in different places each time. The dead test and the RAM test mostly pass; the
long memory test finds it (`INTERMITTENT`). A memory-only board (48K, 52K) can fail in any bank
above the first 16K, `BANK 2` first.

**Compare the size with what the board should have.** A dead select line can look
like a smaller board, with nothing red: a 64K 400 as `48K`, a 128K Axlon as `96K`.

**A 400 with one set of eight 64K RAM chips** (Claus Buchholz's upgrade,
<https://archive.org/details/Atari40048KUpgrade>; other one-board 48K upgrades
are alike). To the diag the 48K version is a plain `400/800 48K`. Two things read
differently on it:

- **One chip is one bit of all three banks.** The same bad bit in `BANK 1`,
  `BANK 2` and `BANK 3` is that bit's one chip, not a data line; a bad bit in one
  bank alone is the same chip too. There is no 16K board to swap.
- **`BANK 3     NONE` and a total of `32K` is a fault there,** not a smaller
  machine: the board should have 48K. Look at the wires and the gate that select
  $8000-$BFFF.

His 64K version has 16K more, which a write to $D700-$D7FF puts in BANK 2's place.
It is `EXP. RAM   OK   16K` and the total `400/800 64K`; a bad bit in it reads
`BAD: BANK $FF BIT 3` (the article calls that bank 1). The board wakes with either
16K in, and the dead test tests the one that is in as `BANK 2`. If the select is
dead the line says `NONE` and the total `48K`: the diag can't tell that from the 48K
version, so on a board that should have 64K it is a fault. The 32k+ tape doesn't look for
it. An Atari 800 Plus 256K (Byrd's), whose register is there too, should show `240K`.
All this is from the article, the simulator and the MiSTer fault core: no such board has been tried.

**A RAM disk in an expansion is lost.** The RAM test and the long memory test
write every byte of every extra bank. (The count at each start writes one byte a
bank and puts it back.)

**The OS** can be any the board's flash holds. The ones these boards come
with are known by name; another reads `BAD: UNKNOWN`, which there needn't
be a fault. An Ultimate 1MB's `OS-B FOR XL` is the 400/800's OS, so the
machine shows the 400/800's page.

### A key or button held down

A key, a console key or a joystick switch that sticks reads as a press that
never ends (a joystick switch connects its line to ground, so a pinched
cable or a bad port pin does the same). Nobody holds one while the machine
starts, so each program looks for one held then, and warns in the same
friendly way: three short "pew" beeps, like a toy ray gun, each a little
quicker. Never red, never the fault buzz: it is a warning, not a fault.

The 8 Mbit cartridge's dead test does it at each round's start: a key,
START, SELECT, OPTION, a fire button or a stick, each only when its chip
answers, on the TV's sound and the console speaker together. Its page
doesn't name the input; the RAM test after it does (below). A held input is
never a press: it counts again once it has been let go for about a quarter
of a second, and all the others go on working. With none left the dead test
goes on by itself (see [How to go on](#how-to-go-on)).

The cartridge's suite does it as it starts, after asking each chip (see
**A key counts only when its chip answers** under
[Keys](#keys)): a key, START, SELECT, OPTION, a fire button or a stick,
each only when its chip answers. It first waits, up to two seconds, for
every input to be let go (the key that left the dead test may still be
down), then looks 32 times in an eighth of a second, and an input down at
any of those looks is held: the same three pews
(no flash), the RAM test's row 21 says `HELD:` and which (`HELD:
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
since `CONSOLE`).
An input that sticks later in the run is caught at the next wait for its
release: see **Let go of a key once it has acted** under [Keys](#keys).

The tapes and disks do the same since version 0.16.27, as each program
starts, after its PIA check (the boot disk: its RAM test's part, on an
8K machine too since v0.16.29). It is the dead test's input
test at the start of every tape and disk: each of the three chips is
asked first (POKEY for the keyboard, GTIA for the console keys and fire,
the PIA for the sticks; the sound, hello and controls tapes, which have
no RAM test screen to name it on, don't look at fire), then every input is looked at, each stick by
itself: the same pews (no
flash), `HELD:` on the RAM test's row 21 where there is one (the 16k and
32k+ RAM tapes, the boot disk), and the held key or group
ignored for the rest of the program. A key held while a tape loads is
let go by then. An 8k tape, in two parts,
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
| 8 | results and the final code (the cartridge's and the 32k+ tape's menu is that page itself) | `diag-disk.atr` | `diag-16k-02-system.cas` | |
| 9 | memory test | `diag-8k-memtest.atr` (on 16K: the 16k one), `diag-8k-memtest.cas` (400/800 only) | `diag-cart-8mbit.bin`, `diag-disk.atr` (line 9 needs 16K), `diag-16k-memtest.atr`, `diag-16k-memtest.cas` | |

\* with the sampled "hello" (POKEY item 7); the others play every other
sound but that one.

Not on the menu: `diag-bascrc.atr` and `diag-bascrc.cas`, the BASIC check
on its own (see [BASCRC](#bascrc-the-basic-check-on-its-own)).

## Reading the results

### The top and the bottom of every screen

No screen has a title bar. **The top line is the verdict** (or empty, on a
test that hasn't been put on the board yet). **The bottom two lines are the
keys**. At the right edge of the upper one the RAM test and test 1 have
**the machine and all its RAM**: `400/800 48K`, `XL/XE 128K`, `800 INCOGNITO 1072K`;
the menu has it at the right of its last line. The test's name (`RAM TEST`,
`TEST 1: ROM`) stands just above it. A test's older screen has its name, inverse
(`2 KEYBOARD`), at the right of the keys and no machine; the dead test has
**the machine and the version** there (`400/800 V0.16.N`). The boot disk's older menu has the same at the
left of the line with its name (`800 INCOGNITO 1072K` ... `MENU`); the 16k system
tape's the machine or the board alone (it is a load of its own and has no count). The
long memory test has it on a line of its own with the sum written out
(`800 INCOGNITO 1072K: 48K + EXP. 1024K`). The 8k tapes' screens don't
show the machine, but the RAM tape's part 3 has its name, without a size.

**All its RAM** is counted, not looked up: the main RAM (48K, 52K with RAM at $C000,
64K on an XL/XE with RAM under the OS), 64K more with a 130XE's four extra banks, and
16K more for every other bank that can be switched in at $4000-$7FFF: an Axlon-type
card's or an Incognito's in an 800 (by the byte at $CFFF; with no bank there, by the
one at $D7FF: a 400's own 64K upgrade; and with none there, 4K for each of a Mosaic's at $C000), a bigger XL/XE board's (by
port B; with no bank there, by the byte at $CFFF). So a 130XE is 64 + 64 = `128K`, a 1088K XL/XE 64 + 64 + 60 x 16, an Incognito
with its megabyte on 48 + 64 x 16 = `1072K`, the MiSTer's "4MB (Axlon)" 48 + 255 x 16 = `4128K`.
A bank counts when it is not main RAM, no other value of the switch byte is the same
bank and it keeps a byte, so a board of half the size, or one with a select line stuck, shows as the smaller
size it really gives. A 130XE's own four count even when they keep nothing (the window
opens: they are there, and `BANKS 5-8` calls them `BAD`). An Incognito with its extra RAM off in its BIOS set-up counts
`48K` (that is how the MiSTer core starts). The count writes one byte in each bank and
puts it back, a 52K 800's byte at $CFFF too (the RAM test and the long test leave it alone as well
when no card answered). It runs on the
cartridge, the boot disk (16K and up), the 16k RAM and memory test tapes and the 32k+
tape (that one on an XL/XE only), not with an XL/XE's PIA bad and not on a machine
with under 32K. With an XL/XE's PIA bad nothing behind port B can be reached, the RAM
under the OS included: the size is then the `48K` that is left.

**The three sizes on the page add up to it.** `BANK 4` is the main RAM's last part
(with banks 1 to 3: 48K, 52K or 64K); `BANKS 5-8` Atari's own extra 64K, a 130XE's;
`EXP. RAM` everything else, 16K a bank, a Mosaic's 4K. A 1088K XL/XE: 64K + 64K + 960K. An 800 with
an Incognito: 48K + 1024K = 1072K. The long memory test writes the sum out on its
seventh line.

**The machine** is `400/800` or `XL/XE`, or the board that it is: an Incognito,
`800 INCOGNITO` in its 800 map and `INCOGNITO` in its XL/XE one. An Ultimate 1MB is
not named (nothing it can be read by is sure), and shows as `XL/XE` with its size.

The machine is told from the OS ROM's own bytes, not through the PIA, so a
bad PIA can't name the wrong one. The PIA is checked next, the way the
dead test does it, before anything is written to port B (on an XL/XE that
port switches the memory): it writes one register two values and reads
back that one and the two it could be mistaken for, with values that can't
switch an XL/XE's memory or start an interrupt whichever register a lost
select line lands them in. From a tape or a disk it reads the PIA's
control registers before it writes any.

With the PIA bad port B isn't touched again: on an XL/XE built-in BASIC
stays in if it was in, the RAM under the OS and a 130XE's extra banks
aren't tested, and test 1's lines for the ROMs behind port B say `CAN'T
TEST` (`NOT CHECKED` on the older screens). It is a fault, but not the RAM's: the menu
names every bad chip, each on its own line (the boot disk and the 16k system tape on one,
`BAD CHIPS         PIA`), and the end is a fault. No test's screen names a chip. A program with no menu
(`diag-16k-01-ram`, the long memory test) says only what the RAM did.
(From the cartridge the dead test names the PIA first; see [The PIA's
register selects](#the-pias-register-selects). A select line
that lets go after that is caught here.)

### Colours

The border colour tells you what's happening, even when the picture is
unreadable or the screen is switched off:

<!-- signals: colours -->

| | Colour | RGB (MiSTer NTSC) | Meaning |
|---|---|---|---|
| ![](img/color-green.png) | green | `#009B58` | alive (just after loading); everything passed |
| ![](img/color-green-flash.png) | bright green flash | `#4CE5AB` | a pass: the charge, then, 2 s later, one short high beep and flash per RAM bank or test that passed (in fours), again every 5 s |
| ![](img/color-blue.png) | blue | `#0036AE` | at work: loading, testing, or waiting for your answer to a question. If it stays blue and silent, the machine hung in that test |
| ![](img/color-yellow.png) | yellow | `#F0C55A` | memory test: an intermittent fault has been seen. At the end, with the notice (long, short, long, at one pitch): nothing failed, but not every test ran (or a cartridge hid some RAM). The same at test 1's result on the boot disk, the cartridge and the 32k+ tape when the RAM wasn't tested or had a fault (see [Only on RAM that passed](#only-on-ram-that-passed)), on the cartridge when its count of its banks was skipped (S, SELECT or left), there and at the end, and when the PIA didn't switch a ROM in (see [When the PIA doesn't switch](#when-the-pia-doesnt-switch)). `diag-8k-memtest` on an XL/XE: use `diag-16k-memtest` |
| ![](img/color-red.png) | red | `#891104` | a fault; the beep code follows |
| ![](img/color-red-flash.png) | bright red flash | `#D15D57` | a fault beep (see the beep code below) |
| ![](img/color-white.png) | white flash | `#F2EAF7` | with a sound like typing: a cartridge in the way, the RAM under it untested (see [A cartridge in the way](#a-cartridge-in-the-way)) |
| ![](img/color-black.png) | black | `#000000` | the short gap between two flashes |
| ![](img/color-text.png) | light grey on black | `#CBC3D0` | the text screens |

<!-- /signals: colours -->

**Red border with a low tone on and off, straight after loading, and
nothing else:** the machine has less RAM than this tape needs. That isn't
a fault: use the set for its RAM (see
[Which tapes](#which-tapes-for-which-machine)).

You never need colour to read a result: a result's colour comes with a
sound, and on a working screen with text as well. Each flash comes with
its sound (green and red a beep, white a click), steady
red comes with the doom, steady green with the charge, and steady yellow at a
result comes with the notice. Silent are: blue (unless a question is
about a sound), black, and the
lines' colours (each line says its result in words). From the ROM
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
| the notice: long, short, long, all at one level pitch (about 0.6, 0.2 and 0.6 s, 523 Hz) | steady yellow, no flash: yellow through its gaps too | not complete: the final result when nothing failed but not every test ran (skipped with X or S, or not run from the menu), or a cartridge hid some RAM: no pass yet. Test 1's own result too, when the RAM had a fault or the PIA kept a ROM from being read (on the boot disk, when the RAM wasn't tested), or the cartridge's count of its banks was skipped: it reads `NOT ALL TESTED`, not `PASS`. The RAM test with bank 4 `CAN'T TEST` too (see [RAM test](#ram-test-line-0)) |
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
their disks in the disk set). (The dead test's codes play on both at once
too.)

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
  cartridge and the 32k+ tape, with no fault but not every part tested
  (after a RAM fault, say), its result is steady yellow and the notice,
  not the charge (see [Only on RAM that passed](#only-on-ram-that-passed)).
  So is the cartridge's with its count skipped (`NOT ALL TESTED`).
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
  the order ANTIC, GTIA, POKEY, the PIA; the menu names them all.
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
| 1 ROMs | the cartridge and the 32k+ tape: 2 BASIC, or an XEGS's game; 3 an OS chip or the self-test; 6 the program's own copy. The others: 1 the OS reads differently from one read to the next; 2 BASIC (a cartridge, or built in) matches no revision (failing, reads differently, or not BASIC); 3 an OS ROM matches no Atari revision (unknown, or a named replacement); 4 the character set reads differently twice; 5 OS chips from different revisions; 6 the program's own self-check failed (the tape, boot disk or cartridge); 7 an XE Game System's built-in game matches no known one, or reads differently twice |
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
- **A key or button held down.** The start-up look reads the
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
  dead test checks ANTIC's line count (VCOUNT standing and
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

**Which screens are the new ones.** The dead test, the RAM test, test 1 and
the menu show one line for each part, the same on all of them. Tests 2 to 7,
the 8K and 16K tapes and the boot disk still have their older screens: the
RAM test's page is the new one wherever 16K or more runs it.

The pictures come from the project's simulator, with an NTSC palette and a
real Atari OS font; a real TV or monitor may
differ a little. Most are from the tapes: the boot disk, the cartridge and
the tapes show the same test screens, and the cartridge shows them in its own font (the dead test's,
so it needs nothing from the OS ROM), not the OS's. The RAM test is where
they differ most: the boot disk on 16K or more runs the 16k tape's
one-load test (on less, see
[From the boot disk](#from-the-boot-disk)), and the boot disk and the
cartridge go on from its result, as the 32k+ tape does, to the
ROM test by itself (see [The 32k+ tape](#the-32k-tape-diag-32k-xl-xe)).

### RAM test (line 0)

There is no separate picture check: the RAM result screen is it. Its code
keeps flashing and beeping until you go on (SPACE, START or a stick's
right), and going on says you can see it.

**One page**, on the cartridge, the boot disk (16K and up), the 16k and
the 32k+ tape and the 8k tape's part 3: the same lines in the same places
from the first second to the result. Each line fills in as its part is
done, and `TESTING` on the top line becomes the result:

```
FAULT: BANK 2

ZP OK     STACK OK      BANK 1 OK
BANK 2     BAD: BIT 4
BANK 3     OK

MMU        OK

BANK 4     OK   64K
BANKS 5-8  OK   64K
EXP. RAM   OK   960K

                                RAM TEST
SPACE/START/→=GO ON          XL/XE 1088K
T/SELECT/↓=TONES  F/OPTION/↑=FLASH
```

(Each line is where it is on every screen: `MMU` on line 7, an XL/XE's alone,
`BANK 4` to `EXP. RAM` on 11 to 13; the test's name is at the right above the keys, and
the machine with all its RAM at the right of them: `800 INCOGNITO 1072K` on an Incognito.)

- A good line is green, a bad one red; a line not tested has no colour.
- `OK   8K`: half a bank, bank 1's on an 8K machine, bank 2's on a 24K one.
- **`BANK 4`** is the last part of the main RAM, alone: an XL/XE's RAM under
  the OS (`OK   64K`); on a 400/800 the RAM at $C000-$CEFF where a board has it
  (`OK   52K`; page $CF is left alone, an Axlon-type card's bank register is
  there), else grey `NONE`, with a Mosaic too: its 4K banks are `EXP. RAM`.
- **`BANKS 5-8`** is Atari's own extra 64K, a 130XE's four banks, numbered as
  the beep code and the long memory test number them: `OK   64K`, or
  `BAD: BANK 7 BIT 2`. Grey `NONE` on a machine without them. A bigger XL/XE
  board has these four too, and they stay on this line.
- **`EXP. RAM`** is every other bank that can be switched in at $4000-$7FFF:
  an Axlon-type card's or an Incognito's in an 800, the 16K more of a 400's 64K
  upgrade ([On an upgraded machine](#on-an-upgraded-machine)), a 256K to 4 MB board's
  in an XL/XE; and a Mosaic 64K's at $C000-$CFFF. `OK   1024K` is its size, 16K a bank, a Mosaic's 4K. Red, it names the first bad
  bank and its bits, `BAD: BANK $E5 BIT 4` (`BITS 06` for two; a `+` at the end:
  another bank is bad too). The bank's number is the byte that selects it,
  written to $CFFF on a 400/800 ($D7FF where nothing answers at $CFFF) and to port B ($D301) on an XL/XE ($CFFF where port B
  switches no bank), so you can switch it in by hand; a Mosaic's is the address, `$C1` a write to $FFC1. Grey `NONE` without one; `NONE: OFF IN SET-UP` on an
  Incognito whose extra RAM is off in its BIOS. `BAD: BANK SWITCH` there:
  a select bit of the card switches nothing, though a bit above it does (or an
  Incognito has fewer than its 64 banks, a Mosaic than four a board): the card's bank register or its
  wiring, not a RAM chip. The menu has it even when the RAM test was skipped,
  and the long memory test says it too, in red.
- **Each extra bank gets a short test**: every byte written with a value that
  holds its place in its page, its page and its bank, then every bank read
  back, a fraction of a second a bank each way. A bank or a page that answers
  for another reads wrong. While an expansion is tested the line says where it
  is (`WRITE 12 OF 64`, then `READ 12 OF 64`): a megabyte takes about 20 seconds,
  the MiSTer's "4MB (Axlon)" a minute and a half. S skips between two banks.
  The long memory test marches each bank in full. On the 32k+ tape the screen
  goes off meanwhile (its picture lies in the window the banks come in at; so it
  does on any format, and in the long test bank by bank, when bad RAM lower down
  has pushed the picture up to $7C00), and
  on a 400/800 that tape tests no extra bank (use the cartridge, the boot disk or
  the 16k tape). The 8k tape's part 3 tests a 130XE's four as before, a march
  and an address test, and has no line for an expansion.
- **A size smaller than the board's** means some banks are not there for the
  program: the board set to less, a bank of an expansion that keeps nothing at
  all (dead or pulled chips: it can't be told from no bank), or a select line
  stuck that looks like a smaller board: the highest one of a plain card in a
  400/800, or on a bigger XL/XE board any but PB2 and PB3. They are not counted
  and not called bad: compare the size with your board's. A 130XE's own four are always its four: dead,
  they are `BANKS 5-8  BAD: BANK 5 BITS 01234567`.
- **`MMU`** (an XL/XE): port B's bits really switch the OS, the self-test and
  BASIC (on an XE Game System the game too) out and in, with RAM beneath
  (Newell's 4 MB, whose port B is all the bank's, passes with the OS always in):
  `BAD: OS STAYS IN` (or `SELF-TEST`, `BASIC`: the ROM did not go: the line
  from the PIA to the MMU, or the MMU), `BAD: OS AND RAM` (the ROM and the RAM
  beneath both answer: the MMU's select of one of them), `BAD: BANK SWITCH` (Atari's
  four extra banks are not four different ones: a bank select line, PB2 or PB3,
  stuck, or the window open with PB4 high). With the MMU's line bad, `BANK 4` and the
  extra banks are not tested: `CAN'T TEST` (on the menu `CAN'T TEST: MMU BAD`):
  fix the MMU first. A self-test that stays in sits in bank 2's place: `BANK 2`
  is `CAN'T TEST` then too, grey, not red, and the `MMU` line says why. On the
  cartridge the dead test has asked all of this already, and the
  menu shows the line before the RAM test has run; the RAM test asks again.
  A window that is open all the
  time (PB4 stuck low at the MMU) is `BAD: BANK SWITCH` too: bank 2's place then
  changes with the bank select bits. What it can't tell: a window that
  never opens (PB4 stuck high) is a machine with no extra RAM. Not tested yet:
  whether ANTIC follows the CPU into a bank when PB5 says so (ANTIC's own
  access). A 400/800 has no MMU: that line is its `OS $F000`.
- `CAN'T TEST`: on an XL/XE the RAM under the OS and every extra bank are
  switched in through the PIA's port B. The test first reads the port back; if it
  isn't working, `MMU`, `BANK 4` and the two lines below say so instead of
  guessing. The result is then `NOT ALL TESTED`, steady yellow with the notice
  (long, short, long), not red: the RAM isn't at fault.
- With a fault, the lines below the banks show the first bad address, what
  was written and read, how many errors, and a hint (one bit: one RAM chip).
  For one of Atari's four they name the bank (`BANK 7  FIRST $4000`).
- A fault in `EXP. RAM` or the `MMU` has no beep code of its own: the end plays
  the fault's three tones alone, and the page says the rest.
- On the cartridge a bank found bad once stays bad, by the dead test or here,
  and the `MMU` line too, also when the test is run again from the menu: a fault that comes and goes
  is a fault. (A tape or the boot disk starts afresh each time.)
- The RAM the tape itself ran in is tested too, page by page; it is part of
  `BANK 1`.
- A tape with no menu names the next tape, and R, START or a stick's right
  runs the test again; elsewhere SPACE, START or right goes on. T, SELECT or
  down plays the tones again; F, OPTION or up switches to the flashes.

A machine with a lot of RAM takes a few minutes. On the cartridge, the
boot disk and the 32k+ tape, S, SELECT or a stick's left skips the test
(each only while its chip answers: `S/SELECT/←=SKIP`), and row 21
says `HELD:` and which key or button was down as the suite started (see
[A key or button held down](#a-key-or-button-held-down)).

**The 8k tape's own screen.** `diag-8k-01-ram`'s first part has no room for
that page:

![RAM test running](img/ram-02-testing.png)

1. What the program found: the machine, its RAM and video standard, the
   character set's checksum and where it put the screen.
2. The bank being tested now.

**Its result.** With 16K and up,
SPACE, START or a stick's right goes on to the rest of the RAM test (its
part 3, `LOADING...`), and R, OPTION or left runs this part again; on an
8K machine it is the end (`PART 3: 16K ONLY. NEXT: DIAG-8K-02-ROM` on row
18), and R, START or right runs it again.

![RAM test passed](img/ram-03-pass.png)

1. How to read the code.
2. One line per 16K bank: PASS, FAIL, or NOT FOUND (no RAM there).
3. The overall result.
4. The keys (see [Keys](#keys)).

The long memory test ends `BANK 4 NOT CHECKED` where the PIA's port isn't
working: it couldn't test bank 4, nor a 130XE's extra banks.

When a bank fails, its line shows the bad data bits:

![RAM test failed](img/ram-05-fail.png)

1. How to read the code.
2. The failed bank and its bad bits. On an 800XL each data bit is one RAM
   chip; see [When something fails](#when-something-fails).
3. The overall result. The border flashes red with the code: here long ×1
   (bank 1), short ×5 (bit D4).
4. The keys, as on a pass.

**The chips again, on the cartridge.** After the last bank and before
the result, the cartridge's suite checks the chips again as
the dead test does, so a chip the dead test called bad is found again even
when a key went on past it: ANTIC (VCOUNT counts to the frame's end),
GTIA (its PAL/NTSC flag must agree with the frame ANTIC makes, and a
player over the text must collide with the text, and with nothing once
cleared, on eight reads running each: a GTIA that isn't there, whose
registers read whatever is on the bus, can't pass it by chance; not
checked with no picture or with ANTIC bad), POKEY (its random number and
its timers) and the PIA (its registers answer as a PIA's; it reads them
before it writes any, so a PIA that has lost a select line can't switch
an XL/XE's memory around). The RAM test's page says nothing of them: it, its
border and its sound are the RAM's alone. The chips found bad are red on the menu,
each on its own line (the boot disk and the 16k system tape name them on one, `BAD CHIPS`).
The end is then a fault,
with the first bad chip's code (see [The beep code](#the-beep-code));
test 1 still passes on its own (or isn't judged after a RAM fault, as
always). The check runs too when the RAM test is skipped, and on the way
back from the long memory test. It runs
from a bank of
the cartridge's own; it takes about 0.15 s. The tapes and
the disks have no chip check after their RAM test: the boot disk and the
32k+ tape show what their start found on the same line.

### A cartridge in the way

A cartridge (BASIC, or any other) switches off the 8K of RAM it sits over,
$A000-$BFFF, and nothing can switch it back on. So when the RAM reaches
the cartridge (a 48K 400/800, or any XL/XE but a 16K 600XL), the RAM test
can't test all of it, and says so:
- at the start, white flashes and a sound like typing (on the console
  speaker too); then it tests the RAM it can reach.
- A fault there is reported as ever: red, the code, `FAIL`.
- With no fault it never says PASS. The result is `NOT ALL TESTED`, with
  `CARTRIDGE IN: $A000-$BFFF NOT TESTED` below the banks (`BANK 3` reads `OK`:
  the 8K that could be tested; the 8k tape's first part says `CART IN WAY`), and the result plays the typing
  again, in white, instead of the charge.
- On the menu the verdict is never `PASS` (the boot disk's line 0 says `CART IN WAY`), and
  the end is steady yellow and the notice.

Take the cartridge out and test again; check BASIC on its own with
[BASCRC](#bascrc-the-basic-check-on-its-own). (A 40K 800 with a
cartridge in gets the warning too: the test can't tell it from a 48K one.)
The diag cartridge never warns: it switches itself off to test the RAM
under it.

### ROMs (test 1)

The test reads every ROM chip, works out its CRC32 checksum and looks it
up in a table of known ROMs (published tables, see
[DEVELOPMENT.md](DEVELOPMENT.md), not any one machine's).

The cartridge and the 32k+ tape show it on **the board**: every part has
one line, the same on every screen, green for OK, red for BAD, grey for
NONE and CAN'T TEST. A 400/800, and an XL/XE:

```
PASS                                        PASS

OS $D800   OK   REV A/B                     OS         OK   REV 2
OS $E000   OK   REV B                       SELF-TEST  OK
OS $F000   OK   REV B

BASIC      NONE                             BASIC      OK   REV A

CRC32 $D800     $6A5D766E                   CRC32 OS        $1F9CD270
CRC32 $E000     $D818F3E8                   CRC32 SELF-TEST $F1EEEB9D
CRC32 $F000     $C1690A9B                   CRC32 BASIC     $4BEC4DE2

CARTRIDGE  OK                               CARTRIDGE  OK

                             TEST 1: ROM                                 TEST 1: ROM
SPACE/START/→=GO ON          400/800 48K    SPACE/START/→=GO ON            XL/XE 64K
T/SELECT/↓=TONES  F/OPTION/↑=FLASH          T/SELECT/↓=TONES  F/OPTION/↑=FLASH
```

- **The top line is the verdict:** `TESTING` while it reads, then `PASS`,
  `FAULT:` and the first bad part, or `NOT ALL TESTED`.
- **The OS lines** start with what the cartridge's dead test found, and
  this test can only add a fault to them. `BAD: UNKNOWN` matches no known
  ROM: a failing or badly seated chip, or another OS. A well-known
  replacement OS (Omnimon XL, QMEG-OS, AltirraOS and others) is `OK` and
  named. `BAD: WRONG SET` is a chip from another of Atari's revisions
  than the one beside it.
- **`BASIC`** is an XL/XE's built-in one, `REV A`, `B` or `C`; `NONE` on
  a 1200XL and on every 400/800, which has none of its own.
- **`CARTRIDGE`** (on the tape, `TAPE`) is this program checking itself
  against a CRC32 the build stored in it. `BAD` means the copy in RAM has
  changed since it loaded (bad RAM under it), or the cartridge's ROM has.
- **The CRC32 lines** are the checksums, to compare with published ones.
  An XL/XE's OS and self-test are one 16K chip: for an OS in the table the
  whole chip's published CRC32 is shown; for an unknown one, or with
  `SELF-TEST  BAD`, the 14K's without the self-test. A line whose ROM
  couldn't be read says `CAN'T TEST` (`NONE` where there is no BASIC).

The 8K ROM tape and its disk, the 16k system tape and the boot disk have
no room for the board and keep the older screen:

![ROMs on a 400/800](img/rom-01-400.png)

1. The OS chips, each named on its own, with its CRC32 (on an XL/XE the
   one 16K chip). A repaired board can have chips from different
   revisions; the test spots that (item 5). A replacement chip shows its
   name in inverse and counts as item 3; `diag-8k-02-rom` and the boot
   disk have no room for the XL/XE replacements' names and show
   `UNKNOWN`.
2. The program's check of itself, `SELF-CHECK OK` or `FAILED` (item 6).
3. BASIC: a cartridge, if one is in (see [BASIC
   cartridges](#basic-cartridges)), else the XL/XE's own; `NONE` without.
4. The character set's checksum.
5. The result and the keys. It waits, so you can read the names: on
   `diag-8k-02-rom` it is the end of the tape (R, START or right runs it
   again; T, SELECT or down the tones; F, OPTION or up the flashes);
   elsewhere SPACE, START or right goes on.

![ROMs on an XL](img/rom-02-xl.png)

#### Every chip read 16 times (with RAM)

Mike: "in crc32 it should also check stability", and later: "harden the
redundant crc8 test ... for roms only maybe more passes". The test reads
each OS chip 16 times, each read after a short wait of its own (the
8K ROM tape, its disk and the boot disk have no room for it and read the
OS twice), and BASIC and an XEGS's game twice. Reads that don't agree
mean a failing chip, a dirty or loose socket, or a bad data line. A
failing chip's bit can hold one value for a second or more and then the
other, so two reads close together can agree; 16 spread over several
seconds catch it. The dead test reads each byte twice in
a row instead, and reads it all again every round.

- That chip's line says `UNSTABLE` (`BAD: UNSTABLE` on the board, inverse
  on the older screen), even when one of the reads matched a known ROM.
  The other chips keep their names. The CRC32 shown is the first read's.
- The older screen shows an unstable or unknown XL/XE OS's two halves as
  well (`OS $C000` and `OS $E000`): on a 1200XL they are its two chips.
- A chip that reads the same every time but matches no ROM in the table
  is `UNKNOWN`.

The cartridge and the 32k+ tape read the CRC32 again, quickly, from a
table in RAM; the others make a CRC-8 instead, which never misses one
flaky bit. The OS reads take under 10 s a chip and 30 s in all, Mike's
limit.

#### Only on RAM that passed

Mike's rule: "rom should be tested for pass/unknown/unstable all without
ram, crc32 only if ram is stable." The checksum is worked out in RAM, so
one made in RAM that failed its test proves nothing about the ROM.

- **The cartridge and the 32k+ tape**, with a RAM bank bad: the CRC32
  lines and BASIC say `CAN'T TEST` and the verdict is `NOT ALL TESTED`,
  steady yellow with the notice. On the cartridge the OS lines stay, as
  the dead test read those ROMs with no RAM at all. Fix the RAM first.
- **The boot disk** reads no ROM then: its lines say `NOT JUDGED: RAM
  FAULT`, and the menu shows test 1 as not run (`-`). With the RAM test
  skipped (S) it reads every ROM, row 20 says `RAM NOT TESTED`, and its
  result is steady yellow.
- **The separate-load tapes and disks** (`diag-8k-02-rom`, the tape and
  its disk in the disk set, and `diag-16k-02-system`) can't know what the
  RAM tape before them found: they always read every ROM. Run the RAM
  tape first, and fix any fault it finds before you trust test 1.

#### When the PIA doesn't switch

A bad PIA never stops a ROM that can be read. A 400/800's three OS chips
need nothing from it, nor does the 14K of an XL/XE's OS. An XL/XE's
self-test, its BASIC and an XEGS's game are switched in by the PIA's port
B, so with the PIA bad those say `CAN'T TEST` and the verdict is `NOT ALL
TESTED`: steady yellow, no fault of the ROM's. (On the older screen an
XL/XE's lines all say `NOT CHECKED`.)

Before each switch the test reads the port and expects what it knows is
there (the self-test and BASIC out, the OS in); after it, the switched
bit must read its new value. It never just reads back what it wrote: a
PIA that has lost a select line can hand back the value from another of
its registers. Check the PIA's select lines (see [The PIA's
register selects](#the-pias-register-selects)).

The suite's own writes to the PIA when it starts are just as careful, so
a PIA with a lost select line can't switch the OS ROM out from under the
program, switch BASIC, the self-test ROM or a 130XE's banks in, or start
an interrupt, whichever register a write lands in:

- **The cartridge** checks the PIA before it writes anything to it (the
  dead test checked it too, but a select line can let go after that).
  Only a PIA that passes gets set up; with it bad nothing writes port B.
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
4), BASIC (rev C) and its built-in game, Missile Command. The cartridge,
the 32k+ tape and `diag-16k-02-system` read all three:

```
OS         OK   REV 4
CRC32 OS        $1EAF4002
BASIC      OK   REV C
CRC32 BASIC     $7D684184
CRC32 GAME      $BDCA01FB
```

- A game that matches no known one is `BASIC      BAD: GAME UNKNOWN` (the
  older screen: `GAME       UNKNOWN`, item 7): that part of the chip reads
  wrong.
- The boot disk and `diag-8k-02-rom` (tape and disk) have no room for it:
  on an XEGS they show the OS and BASIC only.
- From the 32k+ tape, take any cartridge out first: one in the slot covers
  the game and BASIC, and the line then says `BASIC      NONE`.
- No other machine has a game ROM, so no other machine shows its CRC32.
- An upgrade such as the Ultimate 1MB can put a game ROM of its own on
  the same switch (PORTB bit 6) in any XL/XE. The test reads it like the
  XEGS's, and calls it unknown unless it is Missile Command.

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
slot itself, so its ROM test shows `BASIC NONE` on a 400/800; nor does the
32k+ tape read one.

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
NOT TESTED`. With GTIA out START can't be read, so the stick's
right ends it: plug a joystick in (there is no picture then: the keys
click as you press them).

**The 15 second count.** When START can't be read (GTIA out, or a console
key held at the start) and a stick was dropped as stuck, or no stick is
read at all, there may be no way left to end the test. Then, and only
then, it ends by itself: a line under the map says `NO START OR STICK:
GOING ON IN 15` and counts down to 0, and each second ticks, as a key's
click does, on the TV and the console speaker, so it is heard with no
picture. A key you have not pressed before starts the count again at 15, so
a working keyboard can still be tested in full: keep pressing new keys. A
key that is held or stuck, or one pressed again, doesn't. A stick's right
in a good port still ends the test at once. After the count the test's result
plays and waits for a key or a stick, as after any test. On every other
machine the test waits for you, as before.

**Console keys.** Press START, SELECT and OPTION. Then the console speaker
plays a tone over and over until you answer.

![Console keys](img/input-02-console.png)

1. What to do. If one of the three keys is dead, SPACE or a stick's right
   goes on (and that key is marked failed); X or left skips the test (the
   console keys are what it tests, so none of them does either).
2. The keys seen so far, in inverse.
3. The question about the speaker: Y, START or right = yes, N, SELECT or
   down = no. The border stays blue while it waits.

With GTIA's console port out the test doesn't run (every format):
`TEST 3 NOT TESTED`. SPACE goes on only while POKEY's keyboard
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
TESTED`. The fire buttons are GTIA's: with its console port out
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
TESTED`. The buttons are the PIA's: with it bad, row 6 says
`TRIGGERS NOT TESTED` and no `T` shows; the paddles are tested as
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
skipped: its line says `TEST 7 NOT TESTED` and the notice
plays (it used to pass; `diag-8k-06-video`, with no room, still passes it).
With no key,
console key or stick left to answer, each page's question is left after
about four seconds (the test has no result, `-`, or item 1 if page 1 was
answered no).

![GTIA](img/av-02-gtia.png)

This picture is from version 0.9, when the video test was on the tape
`diag-8k-05-av` (the simulator can't draw the moving sprites as they
look); the title bar is gone since, and row 23's question now reads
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

### The 16k system tape's menu (`diag-16k-02-system`)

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
2. The program's own RAM, page by page: each page is copied to tested RAM,
   tested, and put back.
3. On an XL/XE: the RAM under the OS and, on a 130XE, the four extra banks.
4. The result, on [the RAM test's page](#ram-test-line-0). It goes on to the
   ROM test, then the menu: by itself after its code has played three times, or at
   once on SPACE, START or right. T, SELECT, down, F, OPTION or up stops the count.

5. The seven tests, with the menu:

![32K menu](img/32k-02-menu.png)

It is [the cartridge's](#the-menu), but for the long memory test: a tape has none, so no 9.
0 is the whole RAM test again from the start; after its result (SPACE, START or right, or
three codes) you are back here, with the other results as they were.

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
that failed in every pass since is a dead part or a broken line (`EVERY PASS`); one
that only fails sometimes is **intermittent** (`INTERMITTENT`): a weak supply, a
contact, or a chip about to go. One pass can't tell the two apart: let it run
several.

**The dead test and the RAM test (line 0) passing is not proof that the RAM is good.**
They look at each byte once or twice, in seconds. A supply that sags, or a chip that slips now
and then, mostly gets past them. To validate a machine, after a repair or
with a new RAM board, run this test: at least three passes, better half an hour, on a warm machine, and
only `NO ERRORS` counts.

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
4. `BANK 5, 1 OF 4` to `BANK 8, 4 OF 4`: each of a 130XE's extra banks, then
   `BANKS 5-8, ONE AGAINST ANOTHER` (with the same 5-second wait, so the screen
   goes off once more).
5. `EXP. RAM BANK $E5, 38 OF 64`: each bank of an expansion (an Axlon-type
   card, a Mosaic, an Incognito, a bigger XL/XE board), the same march, about 5 seconds a
   bank: 5 minutes more a pass for a megabyte, 20 for the MiSTer's 4 MB. They
   are not in the refresh check. A stop is taken at the pass's end, as ever.

**The line under `NOW:`** is the machine and what is being tested, written once:
`XL/XE 128K: 64K + 5-8 64K`, `800 INCOGNITO 1072K: 48K + EXP. 1024K`,
`400/800 48K: 48K`: the main RAM, Atari's own four banks and an expansion's, as
the RAM test's three lines have them.

In the log a line `X$E5 D4  FIRST 1  FAILED 2/2` is an expansion's: its first
bad bank by the byte that selects it, and the bit; `X$E5+`: another of its banks
failed too.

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
   Here bit D2 of bank 2 has failed in all three passes.
4. SPACE, START or a stick's right ends the test after the pass in
   progress (`SPACE/START/→=END AFTER PASS`): the line then says
   `ENDING AFTER PASS`.

The border shows the state so far: green no errors, red errors in every pass only,
yellow if anything intermittent has been seen.

With the PIA bad the test reaches main RAM only (see [The top and the bottom of every
screen](#the-top-and-the-bottom-of-every-screen)); its border and summary are the RAM's
alone.

![Memory test summary](img/memtest-02-summary.png)

1. The passes done, the time and the result: how many bits failed in `EVERY PASS`,
   and how many are `INTERMITTENT`.
2. The log: a line for each bad bit, 12 shown, then `+n MORE` for the rest (the
   test keeps up to 72: eight bits in each of nine banks).
3. What to do first: `CHECK 5V & CONTACTS FIRST` when any bit failed (measure the
   5 V, clean and reseat the boards and chips, run it again; a bit that then still
   fails in every pass is most likely a dead chip), or `ALL PASSED`. Then the keys: R, START or right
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
  each 16K board has its own chips, so the bank tells you which board (not
  where one board holds it all, such as an Incognito or a 48K board: see
  [On an upgraded machine](#on-an-upgraded-machine)). The
  same bad bit in every bank points at something shared: a data line, a
  socket, or a buffer chip (on a 400 upgraded with one set of eight chips: that
  bit's chip). The same bits bad in two banks: a select or
  address fault, not those chips.
- **Run the long memory test** (line 9) on a machine that passes but misbehaves, after a
  repair, and with any added RAM: the dead test and the RAM test miss faults that
  come and go. Those often only show when the machine is warm.
- **Fall back to the 8k set** (tapes or the disk set) when a machine can't
  get through the boot disk or its own tapes. It only needs the first 8K
  of RAM. In particular:
  - no green chirp after loading: the RAM it loaded into is bad
  - the doom, one long beep, then the closer, with no picture: it
    didn't load into RAM correctly
  - a crash or a hang (the border stays blue, and silent) partway through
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
- **`MANY FAULTS: CHECK THE POWER SUPPLY`:** do that first, before any chip
  (see [how](#many-faults-at-once-check-the-power-supply-first)).
- **A chip's own line red:** see [What each line
  means](#what-each-line-means-and-what-to-check).
- **An OS chip `UNKNOWN`, `NOT THERE` or `UNSTABLE`:** the ROM map
  (below) shows what the machine really reads there.
- **An XL/XE that shows nothing at all with the cartridge in** (a black
  screen, no sound): a flaky OS chip can stop the machine before the
  cartridge starts, as the OS's own start-up code runs from it (its
  $C000 part every time, its $F000 part at times). No program can run
  then; clean and reseat the OS chip and the cartridge first.

### FREDDIE (65XE, 130XE, 800XE, XE Game System)

FREDDIE has no register a program can read, so it has no line of its own and no
result here ever names it. It does two jobs, and its faults look like this:

- **The clock.** It buffers the crystal for the whole machine. With that side
  dead nothing runs: a black screen, and no test can say so.
- **The RAM's timing and addresses.** It makes the RAM chips' row and column
  strobes and their multiplexed address. With that side bad every bank reads
  `BAD` or `NO RAM`, pages answer for each other (the address test's
  `ADDRESS LINE OR MIRROR`), or the RAM forgets after a while, which only the
  long memory test's refresh check finds.
- **Not the `MMU` line's.** That line is the MMU's ROM selects and the bank
  select bits (the PAL beside FREDDIE in an XE). A 130XE whose main RAM is good
  and whose four extra banks are all bad has that chip row, or FREDDIE's strobe
  for it, to look at; `BAD: BANK SWITCH` is a select line, not FREDDIE.

So on an XE with every RAM line bad and the chips known good, or with a refresh
fault, FREDDIE is the next thing to look at (one owner's 130XE lost a RAM chip
first and FREDDIE weeks later). An XL and a 400/800 have 74LS158 multiplexers for
the addresses instead; pages that answer for each other mean those there.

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

Like the tapes, every disk loads in two parts (a
`PART 1` screen first, then `LOADING...`), a few seconds in all: the
second part is on the same disk and loads by itself.

With 16K or more, three of them do more than their tapes:
- `diag-8k-01-ram.atr`: after its first result, SPACE, START or a stick's
  right goes on to part 3, read from the same disk by itself. Part 3
  tests the RAM the first parts sat in, and an XL/XE's extras. On 8K it
  ends with `PART 3: 16K ONLY. NEXT: DIAG-8K-02-ROM`, as the tape does.
- `diag-8k-05-sound.atr`: the sampled "hello" too (item 7), as on the boot
  disk.
- `diag-8k-memtest.atr`: it runs `diag-16k-memtest` instead, which reaches all the RAM, an XL/XE's too.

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
  small tapes of about 3 minutes each, in two parts that load one after the other by themselves;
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
| `diag-8k-05-sound` | 8K | 3 min (two parts) | test 6, the sound (POKEY) |
| `diag-8k-06-video` | 8K | 3 min (two parts) | test 7, the video (GTIA/ANTIC), both pages |
| `diag-8k-memtest` | 8K | 3 min (two parts) | the memory test, until you stop it (a 400/800's RAM; on an XL/XE it stops at once: use `diag-16k-memtest`) |
| `diag-16k-01-ram` | 16K | 2.5 min | the whole RAM test in one load: all the RAM, the tape's own, under an XL/XE's OS, and a 130XE's extra RAM |
| `diag-16k-02-system` | 16K | 3.5 min | tests 1-7, with a menu |
| `diag-16k-03-hello` | 16K | 3 min | the sound test (test 6) with the sampled "hello" (item 7): too big for 8K |
| `diag-32k-xl-xe` | 32K | 5 min | the whole RAM test, then tests 1-7 with a menu, in one load |
| `diag-16k-memtest` | 16K | 2.5 min | the memory test, until you stop it (all the RAM) |
| `diag-controls` | 16K | 2 min | tests 2, 4 and 5 only: keyboard, joysticks, paddles |
| `diag-bascrc` | BASIC in | about 1 min | BASCRC, the BASIC check, as a listing for `ENTER "C:"` (see [BASCRC](#bascrc-the-basic-check-on-its-own)) |

**The 8k tapes are in two parts** (since v0.16.29; the sound tape after
v0.16.30). 8K of RAM doesn't hold a tape's test together with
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
press SPACE or START: it tries again. The other tapes (the 16k set, the 32k+ tape, `diag-controls`) are a single part.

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
with its first RAM board out, and in a real 800XL. In 0.16 its naming of the
OS chips and of ANTIC, GTIA, POKEY and the PIA with no RAM has run in that
800, and the console speaker in the 800 and the 800XL. Since then the dead
test, the RAM test's page, test 1's page and the menu have been made anew:
they passed on a MiSTer, set as a 400/800 and as an XL/XE (v0.16.33,
2026-12-27), and have not run on a real machine yet. The changes of v0.16.34
(the arrows of the long memory test and the menu, the menu's way to the long
test without a keyboard, the text's colours after the MiSTer core's pause)
have so far run in the simulator only. So have the 8k tapes in parts, test 1's skip and its repeated
reads, the serial log, the check of the chips after the RAM test (its GTIA
check rests on emulators alone: a good machine showing `GTIA BAD` there
would be the check's fault, not the chip's), the PIA checked first on the
tapes and disks, and the frames counted by the processor when the frame
clock stops. Not tried yet: a physical disk drive, and the cassettes on a
real machine.
