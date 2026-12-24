# A8 Atari Diag Suite

By **Michael Grimm**, written with Claude (Anthropic's AI). Free to use,
copy, change and share under the [MIT license](LICENSE); please keep the
credit when you pass it on. Two development files are not MIT: the GHDL
testbench in `tools/ghdl/` (`tb_cycledump.vhd`, `cyc_probe_pkg.vhd`) is
derived from Mark Watson's Atari800 core and under his terms,
non-commercial use only (see [LICENSE](LICENSE)).

Diagnostics for every Atari 8-bit computer: the 400, 800, 1200XL, 600XL,
800XL, 65XE, 800XE, 130XE and XE Game System. They test the RAM, the
ROMs, the keyboard, the console keys, the joystick and paddle ports, the
sound chip (POKEY) and the video chips (GTIA and ANTIC), and there is a
long memory test (burn-in) for faults that come and go.

It reports by **border colour and beeps** first, so it works even when the
picture doesn't. Text appears on screen once the screen itself has been
checked. Every result waits for you, for as long as you like, except the
RAM summary where the ROM test comes next: it plays its code three times
and goes on by itself, so a machine left alone runs on to the ROM test.

![The boot disk's menu](docs/img/disk-01-menu.png)

## Ways to run it

All of them show the same tests, screens and colours, and play the
same beeps but where an image has no room for the newer sounds and
keeps the older ones: the 8K standalone dead test and four 8K tapes
(see the guide's [beep
code](docs/USER-GUIDE.md#the-beep-code)); the border's colour while a
test runs ([the crumbs](docs/USER-GUIDE.md#the-crumbs)) is missing from
the standalone dead test. **The
cartridge is the best test:** it runs from its own ROM, so it needs the
least RAM and nothing loads: plug it in and switch on. It takes an
8 Mbit MaxFlash flash cartridge (Atarimax), which you
may have already. The disks and the cassettes are the free ways, and the
way in when the cartridge port itself is bad: **the boot disk** is the
most convenient of them; the disk set has one test to a disk, for a
machine the boot disk can't get far on; the cassettes need no disk drive
at all.

| | File | Needs | What it is |
|---|---|---|---|
| **Cartridge** | `carts/diag-cart-8mbit.bin` (the raw 1 MB image, for the MaxFlash's flasher), `carts/diag-cart-8mbit.car` (the same as a `.car`, for emulators and the MiSTer) | any Atari (8K); an 8 Mbit MaxFlash cartridge | the best test: a dead test first that needs no RAM at all, then every test on one menu, run from its own ROM: no loading, and it works when the RAM is too sick to load a program into |
| **Dead test on its own** | `carts/diag-deadtest.car` (standard 8K), `carts/diag-deadtest.rom` (raw 8K, for an EPROM) | any Atari; any 8K cartridge | the dead test alone: the RAM tested with no RAM, its screen and beeps |
| **Boot disk** | `disks/diag-disk.atr` | any Atari (8K) with a disk drive or an SIO adapter (SIO2PC, SIO2SD, FujiNet) | the most convenient free way: the cartridge's menu from a disk you boot: no DOS; each test loads as you pick it; the long test and the "hello" with 16K |
| **Disk set** | `disk-set/diag-8k-01-ram.atr` to `diag-8k-06-video.atr`, `diag-8k-memtest.atr` | any Atari (8K) with a disk drive or an SIO adapter | the 8k tapes as disks, the same programs: one test to a disk, no menu, no DOS. With 16K or more the RAM disk tests the rest by itself, the sound disk adds the "hello", and the memtest disk runs `diag-16k-memtest` |
| **Memory test disk** | `disks/diag-16k-memtest.atr` | 16K; a disk drive or an SIO adapter | boots straight into the long memory test (`diag-16k-memtest`) |
| **BASCRC disk** | `disks/diag-bascrc.atr` | the BASIC cartridge in (or an XL/XE's built-in BASIC); a disk drive or an SIO adapter | boots to the BASIC check on its own (BASCRC), no DOS; on it for DOS too: `BASCRC.XEX`, the same check, and `BASCRC.LST`, the BASIC listing |
| **Cassette** | the 8k set: `diag-8k-01-ram` to `diag-8k-06-video` | 8K: every Atari | six small tapes, about 3 minutes each (the sound tape 2); long test `diag-8k-memtest` (400/800). Each but the sound tape loads in two parts, both in its one file; the `-part2` files (and the RAM tape's `-part3`, its 16K part) are those parts alone, for when one didn't load |
| | the 16k set: `diag-16k-01-ram`, `diag-16k-02-system`, `diag-16k-03-hello` | 16K | about 2.5-3.5 minutes each; long test `diag-16k-memtest` |
| | `diag-32k-xl-xe` | 32K | one tape, about 5 minutes: the RAM test, then every test with the menu |
| | `diag-controls` | 16K | keyboard, joysticks and paddles only: goes with Atari's SALT disks, no test harness needed |
| | `diag-bascrc` | BASIC cartridge in | BASCRC as a BASIC listing (`ENTER "C:"`); also on the BASCRC disk as `BASCRC.LST`, for `ENTER "D:"` |

A cassette boot needs only the computer, its OS and the first few K of
RAM, so the tapes still load on a machine too sick to boot a disk. Tape is
slow (about 3K a minute), so they come in sets by RAM size: the more RAM,
the fewer tapes.

Version 0.16. Every file has its version in its name
(`diag-disk-v0.16.N.atr`) and every screen shows it at the right of the
title bar (`V0.16.N`). N is the build number: it goes up with every test
build of 0.16. The names here leave the `-v0.16.N` out.

## Get started

1. Pick a way: the cartridge if you have a flash cartridge (the best:
   nothing to load); otherwise the boot disk if you have a disk drive or
   an SIO adapter (any Atari with 8K or more); otherwise the tapes for the
   machine's RAM (a machine that won't get through its own set: the 8k
   set). A tape that needs more RAM than the machine has stops at
   once: red border, a low tone on and off.
2. Load it: plug the cartridge in and switch on; for the boot disk, put
   it in drive 1 (or mount it as D1:) and switch on; for a tape, hold
   START, switch on, start the tape and press a key when it beeps. With a
   disk or a tape, take any cartridge out, BASIC too: the 8K of RAM under
   it can't be tested while it's in (a 48K 800 shows `RAM 40K`; the RAM
   test says `CART IN WAY`), and out, it can't be the cause of a fault. Check a BASIC cartridge on its own
   with BASCRC (its own disk or tape).
3. Watch and listen: green is good, red plus beeps is a fault. Long beeps
   say where (the RAM bank), short beeps say what (the data bit or the
   item), and a very long low beep ends each fault's code; two quick
   blips first say a chip or the ROM test, not RAM, and a count above
   four plays in fours.

Keys at every prompt, in every format, the dead test's too: each
function three ways, one keyboard key, one console key and one stick
direction (either port), so a dead chip never traps you. **SPACE**,
START or right goes on; **Y**, START or right is yes, **N**, SELECT or
down no; **T**, SELECT or down plays the tones (in the dead test the
code) again; **F**, OPTION or up the full-screen flashes (in the dead
test the screen off while held); **R**, START or right re-tests at an
end with nothing to go on to; **S**, SELECT or left skips (the RAM test
on the boot disk, the cartridge and the 32k+ tape; test 1's count of the
cartridge's banks; test 5's open-input check). Nothing else acts: not
any key, not fire. Each screen's bottom rows name its ways
(`SPACE/START/→=GO ON`), and the guide's [Keys](docs/USER-GUIDE.md#keys)
has the table and the few places where three can't be. Each way is
read only once its chip answers. A key, console key, fire button or
stick held from switch-on gets three "pew" beeps and orange flashes as
the program starts and is then ignored (`HELD:` on the RAM test's
screen; each stick by itself, so a worn one in port 1 leaves port 2's;
a fire button is named and nothing else is ignored for it). One that
sticks later gets the same warning about eight seconds after its press
was taken and is ignored from then on.
The 8 Mbit cartridge's dead test does the same at each round's start,
and the other ways still go on; what it found goes with it to the full
diagnostic. With none left that could go on, or with GTIA out (no
picture), it goes on to the full diagnostic by itself (bank 1 of the RAM
good, also with POKEY out when bank 1 is proved, by START or the stick's
right, or by itself with no way left; with bank 1 not proved it loops). Every tape and disk runs the same check of
the keys as it starts (the 8k tapes but the sound one load in two parts
to have the room for it).

**Dirty contacts cause a lot of "faults".** An unpaid recommendation from
the author: DeoxIT contact cleaner (CAIG Laboratories) on the cartridge
port, the cartridge's own contacts, the SIO and joystick connectors, and
an 800's RAM and OS board edges. Clean, reseat, and test again before
blaming a chip.

**[The user guide](docs/USER-GUIDE.md)** explains every screen, the colours
and beeps, loading from a disk drive or a PC, and what to do when something
fails. It has a table of every test and the files that have it.

## Status

Tried on a real 800 and a real 800XL over SIO2PC with AspeQt: the boot
disk, and the executables (`.xex`) up to 0.11. The joystick and paddle
ports get their real test there. The cartridge on an 8 Mbit MaxFlash in a
real 48K 800: every test, straight from power-on; its dead test (0.15)
in that 800 (with its first RAM board out too: the fault, round after
round) and in a real 800XL. In 0.16 the dead test's naming of the OS
chips, ANTIC, GTIA, POKEY and the PIA with no RAM at all has run in that
800 with no RAM, and the speaker's part in the 800 and the 800XL. Not on
a real machine yet: the three ways of every prompt and the 8k tapes in
parts (v0.16.29), test 1's skip and repeated reads, the serial console,
the dead test's newer checks with RAM (the PIA before the OS chips, and
the round of its own with the PIA bad; an OS chip read 16 times for
`UNSTABLE`), the
cartridge's check of the chips after its RAM test (its GTIA check rests
on emulators alone), the PIA checked before the machine line on the
tapes and disks, and the frame waits counted by the processor when the
frame clock stops.
Every format has also
run on the author's development set-up, the MiSTer's Atari800 core, as a
400/800 and as an XL/XE (64K, and a 128K 130XE). Not tried yet: a
physical disk drive, and
the cassettes on a real machine. Reports from other machines are
welcome.

## New in 0.16 (in work, not yet released)

The cartridge is now the 8 Mbit one only (`carts/diag-cart-8mbit.car`
for emulators and the MiSTer, `.bin` for the MaxFlash); the 128K is no
longer made.

- **Every prompt takes three ways** (every format): one keyboard key,
  one console key and one stick direction, either port, for each
  function, each read only once its chip answers, so a dead chip never
  traps you; fire and other keys act on no prompt. Each stick is looked
  at by itself: a held or worn one is dropped alone. The dead test hands
  what it found (a chip out, an input held) to the full diagnostic, and
  goes on to it with any chip out but bank 1 of the RAM. Every tape and
  disk checks the keys as it starts; the 8k tapes but the sound one load
  in two parts for the room.
- **The dead test names every ROM and chip with no RAM at all** (the
  cartridge): each OS chip by its region, then ANTIC, GTIA, POKEY and the
  PIA, each on its own line, shown and spoken, round after round, on a
  machine with no working RAM. The words are clearer (15.7 kHz, no
  clicks), each phrase on POKEY's voice and then on the console speaker
  (never both at once), so a machine with POKEY out still talks. A pass is
  held 15 s so it can be read.
- **Many faults at once: check the power supply first** (the
  cartridge): when two or more unrelated parts fail in one round, the
  mark of a supply whose 5 V has gone high, the dead test says "check
  the power supply" before anything else, every round, and its verdict
  reads `MANY FAULTS: CHECK THE POWER SUPPLY`. One fault alone never
  does.
- **POKEY's fault named by part** (the cartridge): not there, its random
  numbers stuck, timer 1, 2 or 4, or several at once
  (`POKEY      BAD: RANDOM, TIMER 1`), on the screen, in the words
  ("pokey timer four bad") and on the serial console, with RAM and
  without.
- **The keys rows say why nothing goes on** (the cartridge): with bank
  1 bad row 22 reads `NO GO (BANK 1)` over the ways that still work,
  also on a 16K machine and under good banks 2 and 3; `NO RAM` only when
  there is no RAM anywhere.
- **The dead test loops** (the cartridge): every round tests the RAM,
  the OS chips and the other chips again and shows and sounds what it
  found, so a fault that starts once the machine is warm (a contact that
  lets go) is caught on a later round. A good machine holds its pass
  15 s each round and loops until you press SPACE, START or a stick's
  right; a RAM
  fault still never goes on.
- **If it stops, the border says where:** each test paints the border
  with its part's colour (a dark shade: the RAM darkest red, the OS dark
  grey, the PIA dark cyan, POKEY dark pink, ANTIC dark blue, GTIA dark
  violet) while it runs, and the result's colour takes it back. Every
  test of the dead test on the cartridge, and the suite's RAM test, ROM
  test and chip checks (not the boot disk's ROM test, nor the standalone
  dead test: no room).
- **It doesn't stop on a sick chip.** Every wait is counted: a stuck
  ANTIC line counter scrambles the screen but the test goes on and says
  `ANTIC BAD`. With POKEY out, the beep code plays on the console speaker
  (`POKEY BAD: BEEPS ON THE SPEAKER`), and a floating bus can't pass for
  a POKEY. With POKEY out the dead test reads no key, since any may read
  as pressed, and shows every test on its own screen by itself, round
  after round, every result on screen while its code plays where RAM
  passed; with bank 1 of the RAM good START or a stick's right goes on to
  the tests while the code beeps and from the test screens after it
  (SELECT or down the next round, OPTION or up the screen off), and with
  bank 1 not proved nothing goes on (`POKEY OUT: NO KEYS, IT LOOPS BY
  ITSELF`). With
  bank 1 good it goes on with any one or two of POKEY, GTIA, the PIA and
  ANTIC out, and the tests say `NOT TESTED` for what the missing chip
  holds; with only POKEY's timer 4 dead the
  keyboard and the words still work; with POKEY's timer or ANTIC's frame
  clock out the no-RAM lines still come, on a plain screen. A PIA whose address lines A0 or A1 don't reach it is caught,
  and with RAM it is checked before the OS: with the PIA bad the OS row
  says `NOT CHECKED`, so a select fault on an XL/XE isn't blamed on its
  OS. With the PIA bad the round keeps nothing in it and reads nothing
  from it: bank 1 is tested on its own (banks 2 and 3 `NOT CHECKED
  (PIA)`), and SPACE or START goes on when bank 1 passed. Then every OS
  part and chip still gets its line, round after round, the PIA's last,
  with its code and "P I A bad"; SPACE or START goes on from those lines
  too when bank 1 passed.
- **Going on with an OS chip missing:** from the dead test the cartridge
  starts its tests with no routine from the OS ROM, in its own font.
- **A chip the dead test called bad is a fault in the suite too** (the
  cartridge): SPACE, START or a stick's right still goes on, and after its RAM test the suite checks
  ANTIC, GTIA, POKEY and the PIA again: its menu and results page say
  `DEAD TEST         POKEY BAD`, and
  the final result is a fault, with the chip's code (the RAM test's own
  summary is about the RAM alone). It also catches a PIA that lets go after
  the dead test.
- **The dead test's beep codes read as one sentence** (the cartridge): the
  doom, then for a chip two quick blips (the marker), the long beeps,
  1.4 s, the short beeps, 1.4 s, the closer; counts above four in fours
  (POKEY's six long beeps are four, a gap, two). An OS chip's short beeps
  name its part, GTIA's code is no longer ANTIC's, and bank 1 with no
  RAM is one long beep. The 8K standalone keeps 0.15's codes.
- **The chirp, the typing and the loaders' tones on the console speaker
  too:** the start-up chirp's ticks, the typing (a cartridge in the
  way), the too-little-RAM tone and the boot disk's sector tone now
  sound on the speaker with POKEY, as the suite's codes already did, so
  a machine whose POKEY is out still beeps.
- **A serial console:** every dead-test line goes out of the SIO port as
  text at 9600 baud, for PuTTY on a PC with an SIO2PC adapter. It helps
  most on a machine with no picture, and it leaves a log.
- **Test 1 (ROMs):**
  - every ROM is read again, the OS chips 16 times where there is room
    (the cartridge, the 16k and 32k+ tapes), each read after its own
    wait, BASIC and the game twice, and a chip whose reads differ says
    `UNSTABLE`;
  - where the RAM test runs in the same load (the cartridge, the boot
    disk, the 32k+ tape), the checksum is only trusted on RAM that
    passed: after a RAM fault the lines say `NOT JUDGED: RAM FAULT`;
  - the cartridge's count of its own banks shows a counter, and S,
    SELECT or a stick's left skips it. The result then reads `TEST 1 SKIPPED`, on
    yellow: a skip is not a pass;
  - the XE Game System's whole 32K chip is checked, Missile Command too.
- **A test left with X has no result:** test 3 (console keys) failed,
  run again and left with X used to read PASS; its line now shows `-`.
- **The ROM map** (`diag-rommap.car`): what every ROM page from
  $C000 to $FFFF reads, for sorting out an 800's ROM board.
- **A 130XE's bad extended bank 5** is caught by the RAM test.

The full list is in [CHANGELOG.md](CHANGELOG.md).

## New in 0.15 (2026-11-20)

- **The dead test:** the cartridge starts in the OS's diagnostic mode,
  before any RAM is used, and tests the machine with no RAM at all: the
  RAM ($0000-$9FFF, zero page and the stack on their own lines), every
  OS chip (named, or `NOT THERE` when pulled), ANTIC, GTIA, POKEY and the
  PIA, the keys live. Its own font and screen, every result in colour,
  bit boxes and the beep code, and on the 8 Mbit cartridge spoken
  ("bank two bit four bad"). A pass goes straight on to the tests as
  before. Also on its own, for any 8K cartridge or an EPROM.
- **The 1 Mbit MaxFlash:** `carts/diag-cart-1mbit.bin` is the AtariMax
  128K cartridge as a raw image, which Maxflash Cartridge Studio loads
  (it takes `.bin`, not `.car`): Cartridge, Program, Maxflash 1Mbit Flash
  Cartridge. Not tried on a real one yet.

## New in 0.14 (2026-11-19)

- **A cartridge in the way:** a cartridge (BASIC or any other) switches
  off the 8K of RAM under it, so with one in, the RAM test can't test it
  all. It now says so: white flashes and a sound like typing, then it
  tests the RAM it can reach, and with no fault it never says PASS: bank
  3 and the menu's line 0 say `CART IN WAY`. Take the cartridge out to
  test all of the RAM.
- **The cartridge on the 8 Mbit MaxFlash:** `carts/diag-cart-8mbit.bin`
  is a raw 1 MB image for Maxflash Cartridge Studio's Cartridge, Program:
  the cartridge holds only the diag tests and starts them at power-on, no
  Maxflash menu. Tried in a real 800: every test, and the 8K under the
  cartridge tested (48K shown).
- **Fixes from a code review of 0.13:** test 1 on a 400/800 with 40K or
  less and an empty slot could take the empty bus for a cartridge (`BASIC
  UNKNOWN`); the long memory test could show false bank 8 errors on a
  130XE whose screen had moved to $7C00, and could crash on a 16K 600XL.

Every version, in full: [CHANGELOG.md](CHANGELOG.md).

## For developers

Everything is built from source with the MADS assembler and a few Python
tools; a cycle-timed simulator runs the programs without an Atari.
[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) covers the environment,
building, the source layout, the simulator, how each format is put
together, the rules the code keeps (byte budgets, no timeouts, two keys for
everything) and the lessons learned along the way.
[Atari-diag-cassette-scope.md](docs/design/Atari-diag-cassette-scope.md)
is the design and the ROM table;
[Atari-diag-boot-disk-scope.md](docs/design/Atari-diag-boot-disk-scope.md)
the boot disk's, and
[Atari-diag-disk-scope.md](docs/design/Atari-diag-disk-scope.md) the disk
set's.

Contributions are welcome: issues and pull requests on GitHub are the way
to reach the author (email isn't checked). A report from real hardware is
as useful as code: say which machine, OS and RAM, which file, and what the
screen and the beeps said.

## Disclaimer

- **No warranty.** It is provided as is, with no warranty of any kind,
  as the [MIT license](LICENSE) says.
- **Use at your own risk.** The authors are not responsible for any
  damage or loss: to a machine, its chips, a cartridge, disks, data or
  anything else. A sick machine can get worse while it runs, and opening
  one up or checking inside it is at your own risk too.
- **Trademarks.** Atari is a trademark of its owners. This project is not
  affiliated with or endorsed by them.

## Credits

- **Michael Grimm:** the author. He directs the work, reviews it and tests
  it on hardware, and wrote BASCRC, the BASIC cartridge check.
- **Claude** (Anthropic's AI): wrote the code, the tools and the
  documents, under his direction.
- **Other people's work** this builds on (details in
  [DEVELOPMENT.md](docs/DEVELOPMENT.md#attributions)):
  - [MADS](https://github.com/tebe6502/Mad-Assembler), the assembler, by
    Tomasz Biela (Tebe);
  - [py65](https://github.com/mnaberez/py65), the 6502 core in the
    simulator, by Mike Naberezny; [Pillow](https://python-pillow.org/) for
    the pictures;
  - the ROM tables: the [atari800](https://github.com/atari800/atari800)
    emulator, [MAME](https://github.com/mamedev/mame) and Freddy Offenga's
    *Atari 8-bit Operating Systems* (OSROMS.TXT);
  - the "hello" recording: `En-us-hello.ogg` by Dvortygirl, Wikimedia
    Commons, public domain;
  - the dead test's spoken words: the voice af_heart of
    [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) by hexgrad
    (its weights and the `kokoro` library Apache-2.0), with its G2P
    [misaki](https://github.com/hexgrad/misaki) (Apache-2.0) and spaCy's
    `en_core_web_sm` (MIT): tools used once, on a PC, to make the words'
    recordings (`tools/mkvoice.py`); none of them is in the release files;
  - the [MiSTer Atari800 core](https://github.com/MiSTer-devel/Atari800_MiSTer)
    and [AspeQt](https://sourceforge.net/projects/aspeqt/), which the
    testing relies on;
  - prior art: Atari's SALT and Super SALT diagnostic disks, and Sys-Check.

No Atari ROM code is included. The simulator and the pictures used the
author's own ROM files, which are not distributed here.

## Authorship

The author has programmed 6502 machine language and assembler since
childhood. Even so, all of the code and documents here are, for now, 100%
written by AI (Claude, by Anthropic). The author directs the work, reviews
it and tests it on hardware.
