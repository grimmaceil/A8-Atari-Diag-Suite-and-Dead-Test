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
code](docs/USER-GUIDE.md#the-beep-code)). **The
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
| **Cartridge** | `carts/diag-cart-8mbit.bin` (the raw 1 MB image, for the MaxFlash's flasher), `carts/diag-cart-8mbit.car` (the same as a `.car`, for emulators) | any Atari (8K); an 8 Mbit MaxFlash cartridge | the best test: a dead test first that needs no RAM at all, then every test on one menu, run from its own ROM: no loading, and it works when the RAM is too sick to load a program into |
| **Dead test on its own** | `carts/diag-deadtest.car` (standard 8K), `carts/diag-deadtest.rom` (raw 8K, for an EPROM) | any Atari; any 8K cartridge | an older, smaller dead test: the RAM alone, tested with no RAM, its screen and beeps |
| **Boot disk** | `disks/diag-disk.atr` | any Atari (8K) with a disk drive or an SIO adapter (SIO2PC, SIO2SD, FujiNet) | the most convenient free way: the cartridge's menu from a disk you boot: no DOS; each test loads as you pick it; the long test and the "hello" with 16K |
| **Disk set** | `disk-set/diag-8k-01-ram.atr` to `diag-8k-06-video.atr`, `diag-8k-memtest.atr` | any Atari (8K) with a disk drive or an SIO adapter | the 8k tapes as disks, the same programs: one test to a disk, no menu, no DOS. With 16K or more the RAM disk tests the rest by itself, the sound disk adds the "hello", and the memtest disk runs `diag-16k-memtest` |
| **Memory test disk** | `disks/diag-16k-memtest.atr` | 16K; a disk drive or an SIO adapter | boots straight into the long memory test (`diag-16k-memtest`) |
| **BASCRC disk** | `disks/diag-bascrc.atr` | the BASIC cartridge in (or an XL/XE's built-in BASIC); a disk drive or an SIO adapter | boots to the BASIC check on its own (BASCRC), no DOS; on it for DOS too: `BASCRC.XEX`, the same check, and `BASCRC.LST`, the BASIC listing |
| **Cassette** | the 8k set: `diag-8k-01-ram` to `diag-8k-06-video` | 8K: every Atari | six small tapes, about 3 minutes each; long test `diag-8k-memtest` (400/800). Each loads in two parts, both in its one file; the `-part2` files (and the RAM tape's `-part3`, its 16K part) are those parts alone, for when one didn't load |
| | the 16k set: `diag-16k-01-ram`, `diag-16k-02-system`, `diag-16k-03-hello` | 16K | about 2.5-3.5 minutes each; long test `diag-16k-memtest` |
| | `diag-32k-xl-xe` | 32K | one tape, about 5 minutes: the RAM test, then every test with the menu |
| | `diag-controls` | 16K | keyboard, joysticks and paddles only: goes with Atari's SALT disks, no test harness needed |
| | `diag-bascrc` | BASIC cartridge in | BASCRC as a BASIC listing (`ENTER "C:"`); also on the BASCRC disk as `BASCRC.LST`, for `ENTER "D:"` |

A cassette boot needs only the computer, its OS and the first few K of
RAM, so the tapes still load on a machine too sick to boot a disk. Tape is
slow (about 3K a minute), so they come in sets by RAM size: the more RAM,
the fewer tapes.

Version 0.17. Every file has its version in its name
(`diag-disk-v0.17.N.atr`) and the dead test's screen shows it at the right
of its bottom line (`XL/XE V0.17.N`). N is the build number: it goes up with every test
build of 0.17. The names here leave the `-v0.17.N` out.

**The ready-made files in this repository are still 0.15's** (`-v0.15` in their names);
0.17 isn't released yet. This page and the guide describe 0.17: to run it, build it
([DEVELOPMENT.md](docs/DEVELOPMENT.md)).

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
down no; **T**, SELECT or down plays the tones again; **F**, OPTION or up the full-screen flashes (in the dead test both
play the code, beeps and flashes together, and then the words again); **R**, START or right re-tests at an
end with nothing to go on to; **S**, SELECT or left skips (the RAM test
on the boot disk, the cartridge and the 32k+ tape; test 1's count of the
cartridge's banks; test 5's open-input check). Nothing else acts: not
any key, not fire. Each screen's bottom rows name its ways
(`SPACE/START/→=GO ON`), and the guide's [Keys](docs/USER-GUIDE.md#keys)
has the table and the few places where three can't be. Each way is
read only once its chip answers. Hold SELECT or left to skip until the bank
being tested ends; a tap of S is enough. A key, console key, fire button or
stick held from switch-on gets three "pew" beeps as
the program starts and is then ignored (`HELD:` on the RAM test's
screen; each stick by itself, so a worn one in port 1 leaves port 2's;
a fire button is named and nothing else is ignored for it). One that
sticks later gets the same warning about eight seconds after its press
was taken and is ignored from then on.
The 8 Mbit cartridge's dead test gives the same warning at each round's
start, and the other ways still go on; what it found goes with it to the full
tests. With no way left it goes on by itself after one round. With bank 1 of
the RAM, zero page or the stack bad nothing goes on.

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
in that 800 (with its first RAM board out too) and in a real 800XL. In 0.16
the dead test's naming of the OS chips, ANTIC, GTIA, POKEY and the PIA with
no RAM has run in that 800, and the console speaker in the 800 and the
800XL. The dead test's new page and spoken lines and the new pages of the
RAM test, test 1 and the menu passed on a MiSTer, set as a 400/800 and as an
XL/XE (v0.16.33, 2026-12-27); they have not run on a real machine yet. The RAM
expansions passed there too, with the
[MiSTer fault core](https://github.com/grimmaceil/A8-Mister-Fault-Test-Core)
(v0.16.41, 2026-12-31): an Incognito and every RAM board that core has, on a
400/800 and on an XL/XE, was named, sized and tested right, and bad ones were
caught. No real RAM expansion has been tried. The 8k tapes in parts and the serial log have
so far run in the simulator only. Not tried yet: a physical disk drive, and the cassettes on
a real machine. Reports from other machines are welcome.

## New in 0.17 (in work, not yet released)

Against 0.15. Its test builds up to v0.16.42 were numbered 0.16, which was never
released.

The cartridge is now the 8 Mbit one only (`carts/diag-cart-8mbit.car`
for emulators, `.bin` for the MaxFlash); the 128K is no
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
- **One page for the dead test, the RAM test, test 1 and the menu** (the
  cartridge; the 32k+ tape but for the dead test; the RAM test's page on the
  boot disk and the RAM tapes too, with 16K): every part has one line, in the
  same place on each. Green is good, red is a fault, grey is `NONE` or
  `CAN'T TEST`. The dead test and the menu name the bad chip. Tests 2 to 7,
  the rest of the tapes and the boot disk's menu keep their older screens.
- **The dead test is one round for every machine** (the cartridge): it tests
  every part, shows the page, and on a fault beeps the first bad part's code
  and speaks every line, good or bad. Then the next round, so a fault that
  starts once the machine is warm is caught. It goes on when you press SPACE,
  START or a stick's right, whatever else is bad, but not with bank 1 of the
  RAM bad.
- **It says what is wrong with each part:** every bad bit of a RAM bank, an OS
  chip not there, unstable or in the wrong socket, which half of a 1200XL's
  OS, POKEY's timer 4, the PIA's register select. A bad PIA no longer hides
  the rest: banks 2 and 3 and an OS that reads right get their result.
- **It works with no RAM and with any of ANTIC, GTIA, POKEY or the PIA
  out:** each line is spoken on the TV and then on the console speaker. With
  no RAM each part is shown and spoken in turn.
- **Many faults at once: check the power supply first** (the cartridge): two
  or more unrelated parts bad are the mark of a failing supply, and the
  verdict and the words say so.
- **The menu is the results page** (the cartridge and the 32k+ tape): line 8
  and the separate results page are gone from it. The number at the right of
  a line runs its test. On the cartridge SELECT, OPTION and the stick reach the
  long memory test too, so it can be run with no keyboard.
- **Going on with an OS chip missing:** from the dead test the cartridge
  starts its tests with no routine from the OS ROM, in its own font.
- **A chip that lets go after the dead test** is caught too: the suite
  checks ANTIC, GTIA, POKEY and the PIA again after its RAM test, and the menu
  has each bad one red on its line.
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
- **A serial log:** the dead test's page goes out of the SIO port as
  text at 9600 baud once a round, for PuTTY on a PC with an SIO2PC adapter. It helps
  most on a machine with no picture, and it leaves a log.
- **Test 1 (ROMs):**
  - every ROM is read again, the OS chips 16 times where there is room
    (the cartridge, the 16k and 32k+ tapes), each read after its own
    wait, BASIC and the game twice, and a chip whose reads differ says
    `UNSTABLE`;
  - where the RAM test runs in the same load (the cartridge, the boot
    disk, the 32k+ tape), a checksum isn't worked out on RAM that
    failed its test: after a RAM fault the CRC32 lines say `CAN'T TEST` (the boot
    disk: `NOT JUDGED: RAM FAULT`);
  - the cartridge's count of its own banks (about 21 s) shows a counter,
    and S, SELECT or a stick's left skips it. The result then reads `NOT ALL TESTED`, on
    yellow: a skip is not a pass;
  - the XE Game System's whole 32K chip is checked, Missile Command too.
- **A test left with X has no result:** test 3 (console keys) failed,
  run again and left with X used to read PASS.
- **The ROM map** (`diag-rommap.car`): what every ROM page from
  $C000 to $FFFF reads, for sorting out an 800's ROM board.
- **A 130XE's bad extended bank 5** is caught by the RAM test.
- **Upgraded machines:** a good Axlon-type RAM card in an 800 passes, and
  the OSes an Incognito and an Ultimate 1MB come with are known by name. What to set in their BIOS first:
  [On an upgraded machine](docs/USER-GUIDE.md#on-an-upgraded-machine).
- **The machine and all its RAM** on the RAM test's, test 1's and the menu's
  screens (`XL/XE 128K`, `800 INCOGNITO 1072K`) and in the long memory test,
  with the bank it is in: counted bank by bank, a RAM expansion's too, and an Incognito named. No screen has a title line any more: the top
  line is the verdict, the bottom two the keys.
- **Every extra bank tested**, on three lines: `BANK 4` (the main RAM's
  last part), `BANKS 5-8` (a 130XE's own four) and `EXP. RAM` (an
  Axlon-type card, a Mosaic 64K, an Incognito, a 400's 64K upgrade, a 256K to 4 MB XL/XE board), with the
  bad bank and bit. An XL/XE has an `MMU` line: port B really switches
  the OS, the self-test and BASIC, and the bank select bits work. The
  cartridge's dead test tests the ROMs' part of it first, shows and says
  it, and goes on.
- **The long memory test proves the RAM, the quick ones don't.** A weak 5 V
  supply or a chip that slips now and then mostly gets past the dead test
  and the RAM test. Run the long one after a repair and with any added RAM:
  [Memory test](docs/USER-GUIDE.md#memory-test-line-9). Its summary says how many bits failed in
  `EVERY PASS`, how many are `INTERMITTENT`, and what to check first.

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
  - [AspeQt](https://sourceforge.net/projects/aspeqt/), which the testing
    relies on;
  - prior art: Atari's SALT and Super SALT diagnostic disks, and Sys-Check.

No Atari ROM code is included. The simulator and the pictures used the
author's own ROM files, which are not distributed here.

## Authorship

The author has programmed 6502 machine language and assembler since
childhood. Even so, all of the code and documents here are, for now, 100%
written by AI (Claude, by Anthropic). The author directs the work, reviews
it and tests it on hardware.
