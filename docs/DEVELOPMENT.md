# A8 Atari Diag Suite: development

By **Michael Grimm**, written with Claude (Anthropic's AI). Free to use,
copy, change and share under the [MIT license](../LICENSE); please keep
the credit when you pass it on.

This is for anyone who wants to build the programs from source, change
them, or check how they work. To test a machine you only need the release
files (`carts/`, `disks/`, `disk-set/`, `cassettes/`) and the [user guide](USER-GUIDE.md).

## Contents

1. [Authorship and how the work is done](#authorship-and-how-the-work-is-done)
2. [Environment](#environment)
3. [Building](#building)
4. [The programs](#the-programs)
5. [How a program runs](#how-a-program-runs)
6. [The reporter and the keys](#the-reporter-and-the-keys)
7. [Memory and byte budgets](#memory-and-byte-budgets)
8. [The rules the code keeps](#the-rules-the-code-keeps)
9. [Source layout](#source-layout)
10. [The simulator](#the-simulator)
11. [The MiSTer fault core](#the-mister-fault-core)
12. [Documentation pictures](#documentation-pictures)
13. [Lessons learned](#lessons-learned)
14. [Contributing](#contributing)
15. [Attributions](#attributions)

## Authorship and how the work is done

The author has programmed 6502 machine language and assembler since
childhood. Even so, the code, tools and documents here are, for now, 100%
written by AI (Claude, by Anthropic). The author directs the work, reviews
it and tests it on hardware.

The project grew over many sessions in November 2026, with the author
trying each build and deciding what changes; the design moved a lot along
the way, and the documents describe where it ended up, not every step. The
version history in [CHANGELOG.md](../CHANGELOG.md) has the steps.

How a change is tested:
- **The simulator** (below) first, but only as much as the change needs:
  the assembler's own checks (sizes, `.error` guards), then one short run
  of the screen that changed. Long regression runs slowed the work down
  more than they caught.
- **The author's MiSTer** (Atari800 core): every build is copied to its
  share at once (see [Building](#building)), in the order cartridge, disk
  file, tape (the cartridge is quickest to try). It is the development
  set-up, not a machine anyone diagnoses: the user documents name only
  real machines as ways to run the tests.
- **Real hardware:** an 800 and an 800XL, with the disks over SIO2PC
  with AspeQt (the cassettes can't be played in that way; no physical
  disk drive yet). The joystick and
  paddle ports get their real test there; the MiSTer has no working
  paddle adapter.
- **The video test** (test 7: the ramps, the moving ATARI sprites, the
  video modes page) is judged by eye on the MiSTer by the author: the
  simulator can't draw sprite motion or the ANTIC/GTIA modes.

## Environment

| What | Version | Notes |
|---|---|---|
| Windows 11 | | any OS with Python and MADS works |
| [MADS](https://github.com/tebe6502/Mad-Assembler) (Mad-Assembler) | 2.1.9 | put `mads.exe` in `tools/bin/` (not in git) |
| Python | 3.12 | |
| [py65](https://github.com/mnaberez/py65) | 1.x | `pip install py65`: the 6502 core in the simulator |
| [Pillow](https://python-pillow.org/) | 13 | `pip install pillow`: the documentation pictures |
| [NumPy](https://numpy.org/), [soundfile](https://github.com/bastibe/python-soundfile) | | only `tools/mkhello.py` and `tools/mkwords.py`, to remake the "hello" sample and the words' bytes |
| [Kokoro](https://github.com/hexgrad/kokoro) (Kokoro-82M) | 0.9.4 | only `tools/mkvoice.py`, to remake the words' recordings: in a venv of its own, outside the repo (`pip install kokoro==0.9.4`: torch, misaki, spaCy; the weights from Hugging Face on first use) |
| MiSTer Atari800 core | | the hardware tests (with an SIO adapter for real machines) |

## Building

```
python tools/build.py              # everything: build/ (all output), and the releases in cassettes/, disks/, disk-set/, carts/; no deploy
python tools/build.py --deploy     # the build number raised (v0.16.N), the same build, then the release files to the MiSTer share
python tools/build.py --fault 2,5  # extra builds with a stuck bit 5 in bank 2, to hear a fail code
python tools/build.py --fast       # skip the $55/$AA march pass (quicker simulator runs); build/ only
python tools/build.py --signals v16     # v0.16's sounds back, every one kept (an experiment build)
python tools/build.py --signal closer=v16   # one of them (repeatable)
python tools/buildtest.py          # the deploy rules' checks (three builds, in scratch copies of the tree)
```

Before it assembles anything, the build makes the tone tables
(`build/signals.asm`) and the checks' expectations (`build/signals.json`)
from `src/common/signals.txt`, and checks G2, the dead test's tune
positions and the guide's tables against it ([The signals
file](#the-signals-file)).

The version is `VERSION` in `tools/build.py`, `'0.16.N'`: the release
(0.16) and the build number N, 1 to 99, which goes up by one with each
deploy to the share (the build-number design,
`docs/superpowers/specs/2026-12-12-build-number-design.md`). `VDEFS` gives
the assembler its three parts (`VMAJ`, `VMIN`, `VPAT`). It goes into every
release file's name (`cassettes/diag-...-v0.16.N.cas`; `build/` keeps the
plain names, which the simulator examples below use) and onto every title
row: `screen.asm`'s header (`V0.16.N` in seven columns, eight from
v0.16.10, `VERLEN`; a title longer than 33 columns, 32 from v0.16.10,
leaves the version out: test 3 on `diag-16k-02-system`, say), the dead
test's (`screen0.asm`, the 8 Mbit's and the standalone's: its fill
shorter by the version's columns, so the row stays 40 and nothing after
it moves), its serial title line (`conram.asm`'s `ca`, `DEAD TEST
V0.16.N`) and the ROM map's (`main.asm`'s `title`). The build number
costs every suite program 2 bytes (3 from v0.16.10): the boot disk's
ROM piece has 1 byte left at v0.16.1 and none from v0.16.10, and the
disk set's RAM disk none at v0.16.1, so from v0.16.10 its part 1 left
the version out (`NOVER2`; gone since the three-ways plan's Task 8 put
the 8K tapes in parts: the RAM disk's start part has the room). A
build removes the release files of other versions. The checks read the
version from `build.py` (`carttest.VER`; `titlerow`, a title row as the
simulator shows it): `title-ver` (the dead test's row and serial title),
`suite-title-ver`, `suite-title-long` (the 16K tape's test 3: no
version, the title whole), `rommap-title-ver`; `static_standalone_masked`
pins the standalone's other bytes: its md5 with the title row's 30 bytes
after ` DEAD TEST` set to $80 and the `.car` header's sum made again, as
e4ed5e6 built it (its whole md5 changes with each number: D2).

Only `--deploy` copies the release files to the share (`SHARE` in
`tools/build.py`: the author's MiSTer `_diag` folder; change it for yours;
the environment variable `ATARI_DEPLOY_DIR` names another folder, as
`tools/buildtest.py`'s checks do). It raises the build number first (it
rewrites `build.py`'s `VERSION` line: commit that with the deploy and its
`CHANGELOG.md` line), builds, copies, and then prints the dead test's known
gaps (`KNOWN GAPS (n): name ...`, `deadtest.py`'s `KNOWN_GAPS`: a deploy
is never silent about them) and `v0.16.N deployed`. A build that fails
puts the old number back (no gap, no number lost), and so does a deploy
that copies nothing. A number never holds two builds: where the share has
a file of this number with other bytes, nothing is copied (`REFUSED`, exit
2; `--deployonly` the same). A copy that fails prints `NOT deployed`. A
plain build deploys nothing and says so (`not deployed (python
tools/build.py --deploy)`); `--nodeploy` is still taken and changes
nothing. FAST and fault builds are never deployed. `--bumponly` raises the
number alone (`bench.py --build --deploy`, before the hub builds it), and
`--deployonly` copies what is built. `tools/buildtest.py` checks these
rules (`plain-no-deploy`, `deploy-bumps`, `deploy-fail-restores`, with an
assembly error in a scratch copy of `src/`, `deploy-same-number-refuses`
and `bench-no-deploy`, `bench.py`'s `plan()`). Each build it runs is in a
scratch copy of the tree (`build/scratch/buildtest/`), deploying to a
folder there, and only a `build.py` whose `DEPLOY` is that folder is run;
it isn't one of the suites (three builds): run it after a change to these
rules.
The ROM map (`build/diag-rommap.car`, `.rom`, `-8mbit.bin`: [The ROM
map](#the-rom-map)) is built and copied too, named as a release file
(`diag-rommap-v0.16.N.car`), but isn't one yet: it stays out of `carts/`.

## The programs

### The cassettes

`TAPES` in `tools/build.py` lists them, each with its builder and
defines. Each tape that needs more than 8K has `NEEDPG`, the RAM it needs
in pages ($40 = 16K, $80 = 32K): its boot code compares that with the OS's
RAMTOP ($6A) before it touches anything else, and halts below it (red
border, the low tone on and off).

| Builder | Tapes | How |
|---|---|---|
| `tape1` | `diag-8k-01-ram` | in parts (`PART2`, below): the start part, then `src/tape1/main.asm`, stage 1 (fits 8K), then `stage2.asm` as a third file on the tape, loaded through the OS's SIOV on 16K and up. `-part2.cas` is stage 1 alone and `-part3.cas` stage 2, for players that can't wait. |
| `system` | `diag-8k-02-rom` ... `-06-video`, `diag-16k-02-system`, `diag-16k-03-hello`, `diag-controls` | `src/system/main.asm`; the `WANT_*` defines pick the tests, `MENU` adds the menu, `TAPENO`/`SETNO` the names and the "next tape" line. The 8k ones but `-05-sound` in parts (`PART2`) |
| `build_one16` | `diag-16k-01-ram` | stage 1 (`ONE16`) with stage 2 inserted into the same image at the address it was built for, one load |
| `build_one32` | `diag-32k-xl-xe` | stage 1 (`ONE32`), stage 2 and the system tests in one image; the addresses depend on the sizes, so a few rounds settle them |
| `tape2` | `diag-8k-memtest` | `src/tape2/main.asm` with `OWNTEST` (page-tests its own RAM), `NOXL`; in parts (`PART2`) |
| `build_bounce` | `diag-16k-memtest` | the same source with `BOUNCE`: two copies that take turns, each testing the other's RAM; a relocation bitmap made by assembling at $0800 and $0C00, checked byte for byte against both. `BOUNCE` sets `XSWEEP`: one March C- over a range list of all the RAM the copy reaches, cut at the bank edges so each range's errors go to its own bank (`ramtest.asm`'s `rngbank`), the RAM under an XL/XE's OS in the same sweep (`xlram.asm`'s `osout`); no address test on main RAM. Then, in copy A's half, the refresh check (`retain`, `rwait`): the list filled with $00 and with $FF, each left 5 s with the screen and NMIs off and the CPU in a frame-counting loop, then read back; the 130XE banks' cross-bank values wait the same 5 s |

**An 8K tape in parts** (`PART2` in its `TAPES` defines: every 8K tape but
the sound tape; the three-ways plan's Task 8, [The 8K tapes in
parts](#the-8k-tapes-in-parts-three-ways-the-three-ways-plans-task-8)):
8K won't hold its tests with the start test and the three ways' reads, so
`build` makes a start part (`src/common/part1.asm`, one source for all,
with the tape's defines: `build/NAME.p1`), which the OS boots and which
has the block for low RAM in it (`src/common/low.asm`, `low_block`:
`build/low-tape.bin`), then the tape's program (`build/NAME`, as a
one-part tape's: the reports and the checks read its labels there), then
tape 1's stage 2 (`NAME.s2`). Each later part gets its sum as a boot
disk's piece does (`mkatr.patch_piece`: it checks itself, `dsum`).

`tools/mkcas.py` writes the `.cas`: FUJI and baud chunks, then the boot
records ($55 $55 sync, control byte $FC/$FA/$FE, 128 bytes, checksum),
with the boot header in the first record. Every file on a tape ends in an
EOF record: the OS boot reads one record past its count. A later part
(`--next`) follows after 8 s of leader (`NEXT_MS`: the start part is at
its first read 2.0 s after it loaded, 4.5 s with an input held, so a
player that doesn't stop with the motor is still before the part), and is
written as a tape of its own too, `NAME-partN.cas`.

Up to 0.11 the 32k+ image and the long memory test were executables too
(`.xex`: their design is `docs/design/Atari-diag-disk-scope.md` at the tag
`v0.11`); the boot disk does what they did, and 0.12 dropped them.

### The boot disk

`disks/diag-disk.atr` (single density, 720 sectors) is the cartridge
rebuilt for a disk: the same programs as its banks, each a "piece" loaded
from the disk when it is needed. Design and reasons:
[Atari-diag-boot-disk-scope.md](design/Atari-diag-boot-disk-scope.md).

| Piece | Built from | Load | Sectors (0.16, after the three-ways plan's Task 7: 524 of 720) |
|---|---|---|---|
| boot | `src/disk/boot.asm`: the RAM piece for this machine (its short check went in the flow-first plan's Task 19: the RAM piece's `inset` samples the held inputs) | $0600-$07FF | 1-4 |
| RAM8 | tape 1's stage 1 with `DISK` (no ONE16; `R8TEST`): the boot, the start test (`inset`), the RAM above it, then its own RAM page by page (`ownram`); then it loads SUM8 | $0900-$1BFF | 38 |
| RAM16 | tape 1 with `ONE16` and `DISK` (`build_one16(disk=True)`) | $0900-$2BFF | 70 |
| MENU, ROM, INPUT, PORTS, SOUND, VIDEO, CONSOLE | `src/system/main.asm` with `DISK` and the `WANT_*` of each (the menu: `MENUPC`; INPUT test 2, CONSOLE test 3 since the flow-first plan's Task 19, the 12th piece, and test 1's result since the three-ways plan's Task 7: `T1RES`, the ROM piece `T1OUT`) | $0900, at most $1BFF | 32-38 |
| HELLO | the recording packed (`build/hello-pak.bin`, `hello_pak`), data | $1C00-$2AFF | 30 |
| MEM | tape 2 with `BOUNCE`, `CART` and `DISK` | $0800 | 72 |
| RESULTS | `src/system/main.asm` with `DISK` and `RESPC`: the results page and the final, with test 1's ROM lines (`t_rom.asm`'s `rominfo`, not its readers; `NOXLREPL` as the ROM piece, for the same name numbers) | $0900, at most $1BFF | 38 |
| SUM8 | tape 1's stage 1 with `DISK` and `SUM8`: RAM8's summary (the results screen, the RAM's code, its wait by the three ways, `ramhand`), the 13th piece, since the three-ways plan's Task 7 | $0900-$16FF | 28 |

Every piece reads its inputs by `INOK` and the three ways since the
three-ways plan's Task 7: [The boot disk: three ways in every
piece](#the-boot-disk-three-ways-in-every-piece-the-three-ways-plans-task-7).

- Every piece but HELLO has the tape image's 6-byte header (mkatr reads
  its record count and load page) and is entered at LOAD+6 (a RAM piece's
  LOAD+9: the RAM test again from the menu). The results page (BSS) is
  $0800 for all of them, as on the cartridge; the RAM pieces put the
  screen where no later piece loads ($1C00 under 16K, $3C00 from 16K:
  `RAMPC` in `display.asm`).
- `src/disk/dload.asm`, in every piece: `dchain` (X = piece, A = entry
  offset) and `dfetch` (load and come back: HELLO) set up the OS's SIO
  control block, its VBI vectors and shadow registers, copy the loader to
  page 7 and jump there; it reads the sectors with SIOV, turns the
  interrupts off and enters the piece. A disk error waits for SPACE,
  START or a stick's right (`dl_in`, by the start test's masks) and
  reads the sector again. `build/disktab.asm` (written by
  `tools/mkatr.py`) gives each piece's first sector, count and load page.
  `dsum`: a system piece's own sum, checked at its entry. Each has only
  what it uses: `DLFETCH` (RAM16, which keeps the whole loader, and the
  sound piece, for HELLO) has `dfetch` and its way back; `DLBOOT`
  (the boot: no screen yet, the loader already in place at $0700, one
  way) has no messages, no copy, and none of the screen's or the VBI's
  set-up.
- No short check on the boot disk since the flow-first plan's Task 19
  (the boot sectors' one read the sticks' fire and the PIA's port raw;
  v0.16's `stuck.asm`, gone everywhere since the three-ways plan's Task
  8): the held inputs are sampled once their chips answer, by the RAM
  piece's boot (`inset`: RAM16's, and RAM8's since the three-ways plan's
  Task 7; the menu's piece did it for an 8K machine before).
- `XREQ` says why a piece was loaded, as on the cartridge (0 the menu, 1-7
  that test, 8 the long test, 9 the results, 10 test 1's result, `XT1RES`:
  the CONSOLE piece; $80 the RAM piece's power-on hand-over,
  `src/disk/ramhand.asm`). In `system/main.asm`, `SPLIT` makes
  the tests of other pieces thunks (`xgo`, `tpiece`); the menu screen and
  the power-on start are only in the menu's piece (`MENUCODE`,
  `NEEDTRUN`), the results page and the final only in the results' piece
  (`RESPC`: `RESPAGE`, and `ROMLINES` for test 1's lines; the others'
  `final` is a thunk, `XFINAL`). Up to 0.15 they were in the ROM test's
  piece; 0.16 moved them out to make room there for test 1's RAM rule
  (below), and the three-ways plan's Task 7 test 1's own result too
  (`tresult`, `tshow`, `tline`, `partial`: the CONSOLE piece's).
- `build_disk` builds every piece twice: the layout table's size is
  fixed, so the second round, with the real table, settles it; then the
  sums (`mkatr.patch_piece`) and the image.
- The long test's way back is the cartridge's: the mark $5A $A5 at
  $07FE, then the 16K+ RAM piece's power-on entry, which skips the RAM
  test and goes to the menu.

### The disk set

`disk-set/` holds the 8k tapes as disks (`build_diskset`), each named as
its tape and holding the tape's own program, byte for byte (a tape in
parts: its later parts as `build/` has them; the sound tape's and the 16K
programs': `mkatr.cas_image` takes them from the tape file, the $FC
records, as many as the header counts), so the title bars and `NEXT:`
lines name the disks (and test 1's `DIAG TAPE` and the video disk's `LAST
8K TAPE` still say tape). Only a tape in parts' start part is built again
for its disk (`part1`'s `DSKLD`, `build/NAME.d1`): the block for low RAM
in it reads sectors (`low-disk.bin`), from the sector after the part's
own (`LSEC`, which the start part sets: its sector count plus `DSKAT`).
A tape program boots from a disk unchanged: the OS's disk boot reads the
same 6-byte header (flags, sectors, load, init), loads the sectors to LOAD
and calls LOAD+6, as the cassette boot does, and the program sets up the
machine itself (`common/boot.asm`: POKEY, ANTIC, the motor).

| Disk | Sectors | How |
|---|---|---|
| `diag-8k-02-rom`, `-03-input`, `-04-ports`, `-06-video` | the start part from sector 1, then the program (`mkatr.plain`) | the start part booted by the OS; the program read by the block in low RAM (`low.asm`'s `DSKLD`: through SIOV, a sector at a time into the cassette buffer, from `LSEC` on) |
| `diag-8k-01-ram` | the start part, stage 1, stage 2 | the same; stage 2 (16K and up) from the sector after stage 1's last, where the block's `LSEC` stands by then |
| `diag-8k-05-sound`, `diag-8k-memtest` | boot (4), the 8K program, the 16K one (`mkatr.choice`) | `src/disk/setboot.asm`: RAMTOP under $40 the tape's program (the memory test's: its start part, `DSKAT` 5, then its program behind it), else the 16K one, loaded by `dload.asm`'s DLBOOT from `build/settab.asm` (`SETTAB`: each program's first part) and entered at $0806. The 16K sound program is `system` with `HELLO16` (`SAMPLED` with the recording in the image, as `diag-16k-03-hello`), named as the 8k sound tape; the 16K memtest is `diag-16k-memtest`'s |

`disks/diag-16k-memtest.atr` is `diag-16k-memtest`'s program the same way
(`mkatr.plain`).

### The cartridge

`carts/diag-cart-8mbit.bin` is the cartridge: an 8 Mbit MaxFlash (128
banks of 8K at $A000-$BFFF; a write to $D500+n selects bank n,
$D500-$D57F, and $D580-$D5FF switch the cartridge off), as the raw
1 MB image Maxflash Cartridge Studio writes (Cartridge, Program, Maxflash
8Mbit; its Load Cartridge Image takes `.BIN` and `.ATR` only). It is the
only cartridge the build makes: the 128K one (`diag-cart.car`,
`diag-cart-1mbit.bin`, v0.15's) is no longer made: the cartridge is
8 Mbit only (Mike, 2026-11-26). `CARTOFF` (`romsum.asm`) is $D580 for the writes that switch
the cartridge off (`undercart`, `ldmem`, `t_rom`'s `xg_src` and
`bw_src`), and `mkcar.py` gives all 128 banks the tail (the dead
test's banks run from bank 5 to bank 85, test 2's (`KBBK`), with the
chip probes, is 86, the dead test's speaker bank (`SPKBK`) 87, the
bad-PIA round's two (`NOPIABK`, `SPKNPBK`) 88 and 89, the speaker's
second (`SPKBK2`) 90 and test 7's (`SYSCBK`) 91 in this build; banks
92-127 hold the tail alone: the bank table, below)
and writes a `.car` of type 75 beside the `.bin`, the same
1 MB after a 16-byte header: a release file too (`carts/diag-cart-8mbit.car`,
deployed with the `.bin`), for emulators and the MiSTer, and what the
simulator runs (`deadtest.py --layout` checks its type and that the two
match). The tests run
from ROM, so they need 8K of RAM and no loading. `build_car` assembles the code banks with `ROM=1` and
`tools/mkcar.py` packs them (`src/cart/romsum.asm` has the layout):

- **Bank 0, the RAM test:** `tape1/main.asm` with `stage2.asm` in the same
  image, as the one-load 16k tape. `boot.asm`'s ROM variant doesn't change
  its own code, and sets the PIA itself (see the dead test's hand-over).
  It also looks for RAM under the cartridge at every start
  and tests it (`src/cart/undercart.asm`: the cartridge switches itself
  off from a routine in low RAM). Its screens' font is the suite's own,
  in this bank at $BC00. After the RAM test's last bank it runs the
  dead test's quick chip probes again, in test 2's bank (`chipchk`: see
  [The chips again (D3's FX5)](#the-chips-again-d3s-fx5)); 20 bytes are
  left before the font (171 before the flow-first plan's Task 17, 96 before
  the three-ways plan's Task 2b, 54 before its Task 3), and 40
  after it (`held`, the RAM test's `HELD:` row: [The cartridge's
  inputs](#the-cartridges-inputs-inok-the-flow-first-plans-task-17)).
- **Banks 1 and 2, the system tests:** `system/main.asm` twice, with test
  1 and tests 3-6 (and test 2 in a bank of its own, below, and test 7 in
  another, `SYSCBK`, 82 in this build, after the speaker's second: the
  flow-first plan's Task 18 moved it out of bank 2, which had 29 bytes and
  needed about 300 for the tests' endings and `NOT TESTED`; bank 2 has
  1,089 now, test 7's bank 2,160). Each has the
  menu and lists all seven; a test in another bank is a thunk that sets
  `XREQ` and switches to the bank `xgobk` names (`KBBK` for test 2, `SYSCBK`
  for test 7; the
  results, 9, are bank 1's, which has the ROM names; the long memory
  test's loader, 8, bank 1's too since the flow-first plan's Task 17,
  bank 2's before: bank 2's room for the inputs' reads). Their font is the copy in RAM bank 0 makes
  as it goes on to them (`tomenu`). Test 3 (the console keys) was in bank
  1 up to 0.16's Task 5: it moved to bank 2, `yesno` with it (test 3 was
  bank 1's only test that asks), to make room in bank 1 for test 1's
  double read and its skip (the coordinator's ruling R27; the cartridge's
  banks are free: a whole test moved, no tested code trimmed). Test 2
  (the keyboard) moved out of bank 1 in D3's FX9, for the same reason:
  test 1's live-port checks and the machine line's `FOUND: ? (PIA BAD)`
  took 173 bytes, and bank 1 had 130 (see [The PIA before the machine
  line (D3's FX9)](#the-pia-before-the-machine-line-d3s-fx9)).
- **From bank 3:** the long memory test's image (`CARMEMBK`, built with
  `OWNFONT`: its font in the image; two banks, 35 pages, since the
  three-ways plan's Task 6: [The long memory test and the standalone:
  three ways](#the-long-memory-test-and-the-standalone-three-ways-the-three-ways-plans-task-6)), which
  `src/cart/ldmem.asm` copies to $0800 before switching the cartridge off;
  at its end it switches bank 0 back in and the cartridge skips straight
  to the menu (two marker bytes at $07FE). After it, from bank 5
  (`DEADBK`, by its label), the dead test (below). The "hello" sample (`hello_pak`, test 6's) is in the
  ROM phase's speech bank (`HELLOBK` = `RIDSP`, 25 in this build), from
  `HELLOADR` ($B000) to the bank's end, after the speech bank's code
  (1,465 bytes free between them), played from low RAM. Up to v0.16.16 it
  had a bank of its own, 4, before the dead test's (the bank-budget
  study's BB1 moved it, and every bank after it down by one).
- **Test 2's bank** (`KBBK`: 77 in this build, the first after the word
  banks): `system/main.asm` a third time, with test 2 alone (`WANT_KB`),
  the menu and everything a system bank has, as banks 1 and 2 (`mkcar.py
  --kbbank`), and with `CHIPIN` the chip probes (`chipchk`: `CHIPBK` =
  `KBBK`), which bank 0's stage 2 calls after its RAM test through a stub
  in low RAM at `CHIPAT` (`chipchk`'s address there, from this bank's
  labels: `build_car` assembles this bank first; D3's FX5, ruling R58),
  with their copy of the font at $BC00. Up to v0.16.16 `chipchk` had a
  bank of its own (the chips' bank, `src/cart/chipbank.asm`, 120, entered
  at $A006); the bank-budget study's BB1 put it here, unchanged, at the
  place in its page it had there (`CHIPOFF`, $09), so its loops take the
  cycles they took. Test 1's self-check counted this bank twice, as the
  chips' bank and as test 2's (BB1 kept the count as it was), then the
  speaker's; since the flow-first plan's Task 18 test 7's bank (`SYSCBK`)
  takes the chips' bank's place in the count (35 banks since the ROM-loop
  task's three read banks, 50 since the three-ways plan's Task 5: the reader's bank and 14 plain banks more; 91 from Task 13's seventh plain bank to then). Bytes free (this build): bank 1 392, bank 2 1,089,
  test 2's 460 before the font, test 7's 2,160 (Task 18: test 7 out of bank
  2, `chipchk` a page on here; 711, 29 and 868 after Task 17). (It
  moves with the word banks: the build prints its number, and every check
  reads it from the build's labels.)

BSS is one page of RAM at $0800 shared by all the banks, so results travel
with a bank switch. Every bank ends with the same 32 bytes (mkcar's
`TAIL`; all 128, as the cartridge powers up in bank 0, or bank 127 on
older ones): the power-on jump to bank 0, the bank's sum at $BFEE, the switch
at $BFF0 (`sta $D500,x` / `jmp $A003`: the instruction after the write
comes from the new bank, which holds the same bytes), each code bank's
CRC32 at $BFF6, and the cartridge header.

### The dead test

The cartridge's banks from `DEADBK` (4; 5 up to v0.16.16, before the
bank-budget study's BB1 took the "hello"'s bank out) on are the dead test
(`src/deadtest/`, design `docs/superpowers/specs/2026-11-20-dead-test-design.md`,
plan `docs/superpowers/plans/2026-11-20-dead-test.md`). Every other bank's
tail carries the OS's diagnostic flag ($BFFD = $80) and an init address
($BFE8) that selects bank `DEADBK` and jumps to its $A000; the dead banks carry an
ordinary header (init: the `rts` at $A006). So at power-on, in whichever
bank the cartridge starts, the OS jumps to the dead test before it reads
RAM or sets a chip (checked in all seven OS ROMs: rev B's $F125 path writes
one zero-page byte and two stack bytes, reads none).

**The hand-over runs no OS ROM routine** (0.16; Mike, 2026-11-27: with the
$E000 chip out, a key after the dead test gave a black screen and a halt;
"don't use the roms use your own routines"). Up to 0.16's first build it
was `jmp ($FFFC)`, the OS's cold start, which on a rev B 400/800 needs the
$E000 chip (its vectors, handlers and font). Now `handover` has no gate
(POKEY's, F14's, went with Mike's ruling F14-2: with POKEY out START, fire
or the stick goes on, the keyboard never read; the PIA's, FX2, went with
the flow-first plan's Task 8: see the dead test's keys and "The bad-PIA
round"): `handover` (`ho_go`) turns the
screen off, clears $033D-$033F (the XL/XE OS's warm-start magic, for a
RESET later), clears GTIA (player 0 drew the bit boxes; the OS's start
used to) and jumps to its own bank's tail at $BFE0, which switches to bank
0 and runs its $A000, `jmp entry`: the entry the OS's start reached. What
the OS used to set, the suite sets itself:

- **The PIA** (`boot.asm`, `ROM` only: tapes and disks are loaded by the
  OS, which sets it; since the flow-first plan's Task 7 not at `entry`
  but after the RAM size, just before `detect`, and only once `probe.asm`'s
  `P_PIAF` has proved the PIA: see [The suite's boot writes the PIA
  failsafe (the flow-first plan's Task 7)](#the-suites-boot-writes-the-pia-failsafe-the-flow-first-plans-task-7)):
  port B's output latch $FF (an XL/XE's
  OS ROM in, BASIC and the self-test ROM out, a 1200XL's lights off),
  DDRA 0, then the machine (`common/machtest.asm`'s `MACHTEST`, which
  stage A's `rstart` uses too, so the two agree; the coordinator's ruling
  R11, R13): with DDRB $FF, PB0 = 0, and an XL/XE is a machine where that
  switches the OS ROM out: of 16 bytes there (from $F000, ROM in every
  listed OS), 12 or more like RAM, their readings after $55 and after $AA
  differing in 6 bits or more (ROM differs in none, or a bit or two if
  flaky; a dead RAM chip's stuck bit in every byte still leaves 7), or
  16 bytes at $F000 (none all $FF in any listed OS) each reading $FF twice
  (an XL's pull-ups, nothing under the OS: a 16K 600XL) while with PB0 = 1
  not all do. Anything else is a 400/800, whose PB0 switches no memory.
  PB0 goes back to 1 at once. DDRB stays $FF on an
  XL/XE, 0 on a 400/800; PACTL and PBCTL $3C. `detect` (`display.asm`)
  reads DDRB as it always has. Not by $C000: Mike's 800 with the $E000
  chip in the math socket reads steady ROM there and was taken for an
  XL/XE (port B then drove joystick ports 3 and 4), and an 800XL with a
  flaky OS bit there for a 400/800 (`go-board-mike`, `go-xl-flaky`;
  `go-600xl` the 16K 600XL; `go-xl-badram` an XL/XE with a bit stuck in
  the RAM under its OS, which the first read-back, exact, took for a
  400/800).
- **The font**: the suite's own, the dead test's (`font.txt`, with the
  keyboard test's arrows and bar added as `= $5C`-`= $5F` and `= $7C`;
  `tools/mkfont.py` writes `build/dtfont.bin`, characters 0-63, and
  `build/sfont.bin`, all 128). Bank 0 has it in ROM at `SFONT` ($BC00,
  1K-aligned; `defs.asm`), and after it at `SFONTX` the arrows and bar.
  Banks 1 and 2 have no 1K free (436 and 410 bytes), and test 1 reads
  other banks and BASIC with the screen on, so their font is a copy in
  RAM: `tomenu` (`stage2.asm`, bank 0's one way on to them) copies it,
  once, after the RAM test, to the 1K block next to the screen block
  (`screen.asm`'s `fontpg`: above it for $0C00, else below it, so in the
  same 16K bank, whose RAM the screen block's march passed). The long
  memory test (`OWNFONT`, the cartridge's only) has it in its image,
  1K-aligned (`MFONT`, after the bitmap): it moves with the copy, so it
  needs no RAM of its own and is tested with the image. `scr_on` sets
  CHBASE by these (`SFONTIN`, `SFONTRAM`, `OWNFONT`; tapes and disks keep
  the OS's, $E0), `t_gtia.asm`'s letters come from the same font, and
  `xlram.asm` copies no font while the OS is out where the font isn't the
  OS's. The `CHAR ROM` line still sums $E000-$E3FF, as data: a test of
  the OS chip. `build.py` prints where the font is (`font_report`).
- **The long memory test's clock** (`src/tape2`, `POLLCLK`: every `BOUNCE`
  build, the cartridge's, the boot disk's and the 16k tape's): polled
  (`clkpoll`): a frame is VCOUNT's wrap, looked for at every page of the
  march and the address test, at every error (`ramtest.asm`), and at every
  page of the 130XE banks' loops (`xlram.asm`), so at least once a frame;
  each frame is `tick`, which also looks for the stop press. No NMI is
  ever enabled, so the RAM under an XL/XE's OS is tested to $FFFF (page
  $FF held the NMI vector before). `diag-8k-memtest` has 7 bytes free and
  the polled clock needs about 22 more, so it keeps the OS's VBI (`vbios`):
  it is loaded by the OS anyway. `build.py` prints which builds poll
  (`clock_report`).

What can't be helped: the 6502's vectors are in the OS ROM ($F000 chip on
a 400/800), so power-on needs it (rev B starts a diagnostic cartridge from
$F125 with that chip's lower 2K), and so does RESET, which on a 400/800 is
an NMI through the ROM: with a chip out it may not recover. `ldmem.asm`
still sets `COLDST` and `GINTLK`, so RESET after the long memory test
cold-starts.

`main.asm` is assembled once per dead bank (`build.py`'s `build_dead`,
`DTBANK`): every bank has the entries `$A000` cold, `$A003` a phase (Y says
which; banks pass control through the tail's XBANK) and `$A006` `rts`, and
the font (`font.txt`, `tools/mkfont.py`: characters 0-63, our own) at
`$BC00`.

| Bank | What |
|---|---|
| 4 | each round's start (`DEADBK`): the PIA's probe (`probe.asm`'s `P_PIAF`), then stage B (`stageb.asm`): the RAM test with no RAM (with the PIA bad, `sbns`: bank 1 alone, nothing stored in the PIA) |
| 5 | the show bank (`show.asm`): the results, the beeps, the keys, the hand-over; the spoken phrases (`build/speech.asm`); the probes (`probe.asm`) and, with POKEY out, the speaker; every word comes back to its `spk_n` (with the PIA bad on to `NOPIABK`: the flow-first plan's Task 8) |
| 6, 7, 8 | stage A (`stagea.asm`, `ramcode.asm`, `chips.asm`), one per good page: $0400, $4000, $8000 |

(Each a bank lower than up to v0.16.16: the bank-budget study's BB1. The
checks take them from the build: `deadtest.py`'s `DEADBK`, `deadbk()`.)

After them come the ROM phase and the words (`ROMID`, `SPEECH`: every
dead bank of the cartridge is built with both; the standalone with neither)
(`build/ridbanks.asm` numbers them; `deadtest.py --layout` checks every
tail):

| Banks (8 Mbit) | What |
|---|---|
| 0-2 | the suite's code |
| 3-4 | the long memory test's image (35 pages, 31 to a bank: two banks since the three-ways plan's Task 6, its `INOK` reads) |
| 5-9 | the dead test (above) |
| 10-16 | the ROM phase's display banks, one per turn (`romid/turn.asm`, `RIDTB_<T>`) |
| 17 | the go bank (`RIDB_GO`, `mkrread.py`'s `gosource`): the first steps of all seven ROM turns, picked by A = the turn's number (BB2, below); `RIDFB_<T>` of each of them. 6,065 bytes, 1,871 free |
| 18-20 | its other read banks, R0-R2 (`tools/mkrread.py`: the ROM-loop task, below): the units of every ROM turn, the XL/XE turns' shared ones (`XSH`) and the machine test's (`MCH`, R0's first: RIDGO's way in), several to a bank, each picked by A = its number (`RIDB_<unit>` its bank, `RIDU_<unit>` its number; a unit `<T>_<i>`, from `<T>_1` after the go bank). 6,640, 6,190 and 6,736 bytes of 7,936 |
| 21 | its speech bank (`romid/rspeak.asm`, `RIDSP`), and after its code, from `HELLOADR` ($B000) to $BEFF, the suite's "hello" (`HELLOBK`: data, test 6 plays it) |
| 22 | the console bank (`conbank.asm`, `CONBK`): a round's lines on the serial console |
| 23 | the turns' key reader's bank (`romid/rkeys.asm`, `RIDKB`: the three-ways plan's Task 5; what a turn's kernel show reads after each frame, a copy a turn, picked by A = the turn's number; 6,247 bytes) |
| 24-42 | the plain banks (`romid/plain.asm`, `RIDPB_<n>`: the plain show of the turns' lines, the flow-first plan's Task 10; `build.py`'s `plain_banks`: the turns' lines in order, `PLAINLINES`, 11, to a bank, each line with a display list for every set of ways, `PLAINSETS`, 18: 19 banks). The ROM phase's last (`RIDN` counts them) |
| 43-56 | the row banks (`row.asm`, `ROWB` + the row's number: [the page's rows](#the-pages-rows-rowasm)), the last test 1's own CRC32 check covers (`DEADCODE`) |
| 57-70 | the rows' word banks (`WORDB`, `WORDN` of them: `wordbank.asm` with `ROWB`), the words the built rows say |
| 71-106 | the show bank's and the turns' word banks (`wordbank.asm`, `speak.asm`, `words/`): the 38 words packed one after another, stored with holds (run lengths: the specific-diagnoses plan's Task W), pinned for the console speaker (the flow-first plan's Task 12), 129,275 bytes in 522 pages (Kokoro's voice), in 36 banks (22 before Task PO: each page's loop for each output, and each start's out rule; 28 before the one-page plan's Task 2: the loops' own pace, about 88 bytes more a page, and three words; `RIDWN`; `RIDW_<name>` the bank a word starts in, `RIDWI_<name>` its entry there; `check_supply` is Task D1's, the last three, `random`, `timer` and `and`, Task D2's, and `os`, `self_test`, `cant_test` the one-page plan's, spoken by the rows alone) |
| 107 | the suite's test 2 bank (`system/main.asm` with `WANT_KB`, `KBBK`: D3's FX9; not a dead bank), with the chip probes (`CHIPIN`: `chipchk`, D3's FX5, `CHIPBK` = `KBBK`) and their font at $BC00: the first after the words |
| 108 | the dead test's speaker bank (`spkbank.asm`, `SPKBK`: POKEY out's round) |
| 109 | the bad-PIA round (`NOPIABK`: `main.asm` with `NOPIA`, the show bank's code reading no PIA: the flow-first plan's Task 8) |
| 110 | the bad-PIA round's speaker (`SPKNPBK`: `spkbank.asm` with `NOPIA`) |
| 111 | the speaker's second bank (`spkbank2.asm`, `SPKBK2`: the speaker's round's end, and with POKEY out its words there first; the flow-first plan's Task 12, ruling T11-2; since Task PO each phrase's speaker's pass, `sw_go`, `sw_w`, with copies of the phrase tables, 1,978 bytes free). No font, no display list: entered with the screen off |
| 112 | the suite's test 7 bank (`system/main.asm` with `WANT_GTIA`, `SYSCBK`: the flow-first plan's Task 18; a system bank as 1 and 2, its font the copy in RAM; `mkcar.py`'s `--sysbank`). Test 1's own CRC32 check reads it in the place of the chips' bank's second read (test 2's, read in its own place too: the count, 35 since the ROM-loop task, 50 with the reader's bank and the 21 plain banks) |
| 113-127 | free (15) |

The ROM-loop task (branch `romloop`) freed 56 banks. The ROM phase's
read banks held each ROM byte's read as its own three instructions,
`EOR $hhll / TAX / LDA table,X`, 7 bytes for one byte of ROM, 1,090 a
bank: 59 banks (21-79). A loop needs a register more than those three
take, and with no RAM all four are in use: A the CRC, Y what the turn
keeps (p1, a candidate k, turn and k), S bank 1's mask (the RAM test's,
read again by the turns and the next round), X the table's index. So the
loops run the CRC by its bits, A alone (`logic.asm`'s `RMCRC`, the
machine test's since D3: `eor page,x`, eight `asl / bcc / eor #poly`,
`inx / bne`), X the byte index, Y and S untouched: 46 bytes a 256-byte
page. The bits are the tables' CRC for any byte (`rid_t1`, `rid_t2` are
the bit-wise CRC of their index: `mkrread.py --check` compares all 256
entries of each), so every candidate's CRC-8s in `romid.asm` and every
line and word stay as they were. The cost is time: about 53 cycles a
byte against about 10, with the screen off as before: an XL/XE turn
reads 24K (its key region's p2 and the shared units' six) and its line
comes about 0.6 s later than it did (the round's four XL/XE turns 0.68,
1.26, 1.85 and 2.44 s later, simulator, XL3); a 400/800 turn 0.14-0.35 s
(BUS800). The units are packed several to a bank, so a bank is entered
with A = the unit's number there (XBANK keeps A): the end macros
(`R8GO`, `RXGO`, `R8KEY2`, `RXKEY`, `RXCMP`, `RMP1`, `RMKEY`) load
`RIDU_<next>` and `RIDB_<next>` where they loaded 0 and the next bank;
the machine test's first unit is R0's unit 0, entered by RIDGO with A = 0
as before. Test 1's self-check covers 35 banks (91 before): about 13 s
shorter (50 banks since the three-ways plan's Task 5, about 3.5 s of it back). A build for bench work can use a shorter ROM list
(`ATARI_ROMLIST=<file> python tools/mkromid.py`, then build; the
whole list's tables back by running it again without it, byte for byte,
before any commit or deploy).

The bank-budget study's BB1 freed three banks with no
change to what anything does: the "hello" went from bank 4 into the
speech bank, `chipchk` and its font from the chips' bank (120) into test
2's, and the plain banks from seven (OD8+OE0, OF0+ANT+GTI, POK+PIA) to
six; every bank from the dead test's on moved down (by one to the
console bank, two for the plain banks and the words, three for test 2's
and the three after it).

BB2 (the same study) freed six more. Each of the seven ROM turns had a
bank of its own for its first steps (`RIDB_<T>_0`: `R8GO` or `RXGO`, 740
to 1,290 bytes of 7,936); they are in one bank now, the go bank, with one
header and one `rid_t1`. A turn's first bank is entered with A = the
turn's number (`T_<T>`; XBANK keeps A, as Y), and the go bank's dispatch
picks its steps: `cmp #T_<T> / bne *+5 / jmp go_<T>` for six of them, the
seventh (OF0) what is left, its steps straight after the compares (42
bytes; no table to jump through: an indirect jump needs RAM; 5 cycles a
turn passed over, 32 at most, once a turn before its first read). Four
callers load A: `logic.asm`'s `RMKEY` (`rm_x`) and `RMC0` (`rm_8`,
`rm_x`), the machine test's ways to the first turn (`lda #RID1XLT`,
`#RID1800T`), and `rspeak.asm`'s `rv_t`, the way from one turn to the
next (`lda rid_nt-RIDD0,y`: `RIDNTT`, the turn list as turn numbers,
beside `rid_nx`).
No state is kept anywhere: A is a register, loaded from ROM each time
(F5). The steps themselves are the same instructions as before, moved
(their jumps into themselves, their reads of the tables after them and
one bank number each: the built banks compared instruction by
instruction); everything after them is in the turns' own banks as before.
Their cycles are not quite the same: each turn's steps sat at $A007 with
`rid_t1` straight after them, at a different place in its page for each
turn; in the go bank they sit one after another with one `rid_t1`
($B6B1), so some branches and `lda rid_t1,x` reads cross a page where
they didn't, or the other way round. Measured against v0.16.17 in the
simulator (32 runs, every register write and a look every 0.02 s): the
same banks in the same order, the same serial text and the same writes
in order everywhere; a turn's first write lands -6 to +14 scan lines
from where it did on a 400/800 (under 1 ms; every look's screen the
same), up to +47 on an XL/XE (3 ms), and there a turn whose line is
shown by the frame kernel can start one frame later (the 0.4 ms carries
the display bank's wait over a frame's edge): 0.02 to 0.05 s later by
the round's last turn. On the plain show the offset stays for the round.
The six banks out moved every later bank down by six; the six plain
banks were counted into test 1's self-check in the same task, so its
count (`DEADCODE` 84, 90 in all) and its time did not move. Checks:
`go-<T>` for each ROM turn (`go_hands()`: the turn's own bank entered
straight from the go bank, after the turn before it and before its own
line), `mkrread.py --check`'s go-bank case, `turns()` naming a go-bank
turn by the bank it hands on to. The banks move whenever the banks before them
change: every check reads their numbers from the build's labels
(`build/ridbanks.asm`'s `RIDWB`, `RIDWN`, `RIDSP`, `CONBK`, `RIDPB_<n>`,
`SPKBK`, `NOPIABK`, `SPKNPBK`; `deadtest.py`'s `deadbk()`, `chipbank()`,
`kbbank()`, `conbank()`), never from this table.

**Stage B** uses no instruction that touches RAM, the stack or the OS ROM
but the unrolled test's own (`tools/deadtest.py --static` checks
`SBBEG`-`SBEND`). Its results, **the store** (the flow-first plan's call
C1, Task 4; R31's fallback), stay in non-RAM storage until the hand-over:
the stack pointer S bank 1's bad bits (zero page and the stack are inside
bank 1, so their faults are in it too), DDRB bank 2's, DDRA bank 3's,
PACTL/PBCTL bit 0 zero page / stack bad (PACTL/PBCTL bit 2 = 0:
$D300/$D301 are the direction registers; ORA/ORB $FF first, so their bits
change nothing outside, PORTB included). `$FF` is no RAM. Bank 1 is
tested first, both passes (its lower 8K into DDRA, its upper 8K into
DDRB), its mask moved to S, then banks 2 and 3 (two more passes, into
DDRB and DDRA): S takes a whole byte only while X is free. Bank 1's upper
8K is left out when nothing answers there; `sbdone` then tells an 8K
machine (nothing above it either: DDRB and DDRA `$FF`) from a hole (RAM
above it: S becomes `$FF`, bank 1 no RAM) by writing $3F00, and the show
bank's row 5 makes the same test to show `$0000-$1FFF`. **The gate on
S:** `RAMOK` (`framemac.asm`: may a press go on? the RAM passed) is `TSX`,
`BNE`: S 0, which holds bank 1, zero page and the stack all good, read
from the CPU, never the PIA, so a PIA that goes bad after the RAM test
can't open it or shut it ("halt on RAM failure", R31, kept). The PIA
still carries bank 1's halves while the test runs, but only a PIA the
round's probe proved (below: since the flow-first plan's Task 6 a PIA
that fails it gets nothing stored, and the RAM test is `sbns`). Every
reader takes a bank's mask by
`framemac.asm`'s `B1MASK`, `B2MASK`, `B3MASK`, never by a register's
name (`ISFAULT`, `LIVE`, `OSROW`, the rows, `skind`, `spkf`, the console
bank's `GOODPG` and `CONRAM1`); `sbdone` picks stage A's page by S, DDRB,
DDRA. The standalone keeps its own order (bank 3 first, into S; DDRA
bank 1's, DDRB bank 2's), fenced `.ifdef STANDALONE` (its md5 was
763fc278 until the three-ways plan's Task 6 re-based it: its keys);
the macros give it its old instructions. `sim.py --storewatch DEADBK`
prints the store as the RAM test's bank is left (`store set:`) and any
change to it as another bank is left (`store: changed`): `deadtest.py`'s
`b-*` (the layout), `store-intact*` (never changed in 150 s, through
stage A's PIA check, the XL/XE's machine test, the show and the ROM
phase's PIA turn) and `gate-b1*`, `gate-b2*` (bank 1 bad never goes on;
bank 2 bad does).

**The PIA first; the RAM test without a store** (the flow-first plan's
Task 6, calls C4 and C13; Mike: "the pia test locks up and is not
failsafe. Maybe a safer test or as a last test in the dead loop"). On an
XL/XE port B is the memory controller (PB0 the OS ROM, PB1 BASIC, PB7
the self-test ROM, a 130XE's PB2-PB5 its banks, an XEGS's PB6 its game),
and with the PIA's A0 or A1 not reaching it (its RS1, pin 35; RS0, pin
36) a write meant for one register lands in another; a real 6520's reset
leaves port B's latch 0, so a 1 that reaches DDRB drives its pin low,
where the fault core's reset leaves the latch and DDRB $FF. The PIA write
table (`.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`, on
disk, not in git; from the Rockwell R6520 data sheet, the AHRM and the
FSMs: Sources) has every write under every fault: with A1 at 0 on a 6520
the cold start's $3C (into DDRB: the 130XE's PB4, PB5 low) and stage B's
$FF (the OS ROM out) moved the MMU at 0.000 s. So `round` (the 8 Mbit's)
writes nothing to the PIA before its probe, `probe.asm`'s `P_PIAF`, the
PIA's crumb on the border while it runs:
- **`P_PIAF ok, sel, bad[, yok, ysel, ybad]`** (A and X; Y and S
  untouched, so a caller's node or bank 1's result survives it): its
  reads first, `$D303`, whose bit 2 says what `$D301` reaches (wired
  CRB's select; A0 at 0 CRA; A0 at 1 CRB; A1 at 0 DDRB itself; A1 at 1
  CRB itself), read twice: its bits 0-5 alike (6-7 are its IRQ flags,
  which an edge on CB1 or CB2 may set between the two), and with bit 2
  clear `$D301` too, twice, all eight bits alike (what X keeps: on a good
  PIA mid-round DDRB, the store). A pair that differs takes the bad way
  before anything is written (the flow-first plan's Task P1, the
  coordinator's ruling P1; below). Bit 2 set (`$D301` would reach a
  port: sim.py's power-on $3C, or the core's DDRB $FF under A1 at 0):
  `$D303` gets $00 (a control
  register 0: the direction register selected, CA2/CB2 an input while it
  runs; no interrupt), its value kept in X; bit 2 clear: no control
  register written, and X keeps what `$D301` reaches. Then `$D301` alone
  is written, $04 and then $00 (DDRB-safe: no bit of PB0, PB1, PB4-PB7;
  $04 is a 130XE's bank bit, nothing while PB4 and PB5 are 1; in a
  control register an input mode), never `$D300` or `$D302` (A0 at 1
  lands them in port B and CRB). The reads: `$D303` AND $3F following
  `$D301` ($04, then $00) is A1; else its bit 2 must stay 0; `$D301`
  reads $04 and $00 back, each twice, exactly; `$D300` following it is
  A0 (a stuck select joins the two registers; a level isn't told apart).
  On the ok and sel ways (the reads proved) X goes back where it came
  from (the carry says which), and where X came from `$D303`, `$D301`'s
  register was never read and is left at the test's $00. On the bad way
  nothing read from the PIA is written back (the flow-first plan's Task 9
  fix round, ruling M-a): there a read is no evidence of what the
  register held. Before, X went back on the bad way too, and a 6520 whose
  direction registers read $FF after a real reset (its latch 0) got $FF
  in DDRB: every port B pin low at 0.000 s, the OS ROM out, and the ROM
  phase's machine test then read RAM for the OS (every bad-PIA round's OS
  lines `BAD BIT 0` on a good XL OS; with Task 9's per-frame probe in the
  turns the pins flickered every frame). Now each register keeps the
  probe's own last write (or, where the first reads differed, what it
  held before: nothing written at all), every one failsafe: `$D303` $00
  where step 2 wrote it (CB2 an input, never driven low; no interrupt);
  `$D301` the
  test's $00 (`pf_b0` writes it first where `$D303`'s bit 2 read clear
  and `$D301` didn't read its $04: a direction register there, where $00
  is safe by the table's 6.1), or $04 on the one way out that leaves it
  so: bad with `$D303`'s bit 2 reading set after the $04 (no PIA on a bus
  that reads $FF, or a control register that won't clear), where a $00
  to `$D301` could reach port B's latch and the core's DDRB $FF would
  drive it onto every pin. So after the bad way DDRB no longer holds bank
  2's result (a PIA-good round's store) but $00 or $04, which a reader
  would take for bank 2 good or its bit 2 bad (after the first reads
  differed it holds the store, from a PIA that has just read wrong): the
  callers see to it either way (fix round 2: **A probe that fails
  mid-round**, below),
  and the suite's boot (`piachk`, the cartridge's bank 0) writes no
  port B with the PIA bad (`PIABAD`). `np-piadead-real-xl`, `-xe`
  (`--piadead --piareset real`: port B's pins safe, never `BAD BIT 0` on
  an OS line).
  The table's section 6.3 writes both control registers $00 every time
  (its N2) and keeps four values for its put-back; with A and X alone one
  value can be kept, so the one control register written is the one
  kept, and the direction registers are written only where bit 2 was
  already 0, or (bit 2 set) left at $00 as the table's N5 leaves a
  direction register it never read: a variant that keeps every cell of
  its table (port B's pins $FF on both resets and both machines; no
  control-register value with bit 0, or bit 3 with bit 5 clear; CA2 and
  CB2 inputs only while it runs). A random bus meets its read-backs about
  1 time in 2^34 (two exact $04 reads, two exact $00 reads, the bit-2
  reads; the first reads' pairs make it rarer still); one that reads each
  address the same every time never. 167 bytes, 121 cycles on a good PIA
  mid-round (Task 6's 161 bytes and 105 cycles, 151 bytes after Task 9's
  fix round 1 took the bad way's put-back out; Task P1's second reads
  add 16 of each; `P_PIAX` was 115 bytes).
- **Passed:** the round's set-up as before, the latch before DDRB (the
  table's N6: `rd_set`'s $3C to PACTL and PBCTL, then stage B's $FF to
  both ports and $00 to both direction registers), then stage B with its
  store, `sbdone`, stage A with Y = 1.
- **Failed** (a select fault or any other wrong read): nothing more is
  written to the PIA (ruling F5), and the RAM test is `sbns`
  (`stageb.asm`, inside `SBBEG`-`SBEND`): every page written as stage B
  writes them (`wrall`, both passes, Y $80 its way on to `cns`), then bank
  1 alone read back by `CHECKNS` (`$0000`-`$1FFF`, then `$2000`-`$3FFF`
  by the 8K rule, `cn_c`; an 8K machine and a hole look alike without
  banks 2 and 3), the first wrong byte ending it (`sn_f`: which code runs
  is the result). The 8K rule (fix round 1, ruling F15; the review's I1):
  the upper 8K is left out only where no bit of `$3F00` stores. $55 is
  written and read twice, then $AA: reads that aren't steady (a real
  800's empty bus) or that are the same for both (a bus that holds a
  byte) are nothing there, an 8K machine; every bit following is RAM,
  the pass's byte written back and `$2000`-`$3FFF` read back; some bits
  following and others not is RAM that answers and is bad, `sn_f` (a
  fourth read of $AA's is checked against the first before that verdict;
  the third, the EOR's, isn't checked). Before F15 a `$3F00` that didn't keep both bytes was "an 8K
  machine", so a bit dead across `$2000`-`$3FFF` gave S 0, and Task 8,
  which hands over on S 0 in a bad-PIA round, would have gone on with bad
  RAM (against "halt on RAM failure").
  It ends `LDX #$00` or `#$FF`, `TXS`, `JMP sbdone_np` (`main.asm`): S 0
  is stage A from $0400 with Y = 2, else the results (`sb_n`, SHOW0).
  Banks 2 and 3 aren't tested (call C13). `sim.py --storewatch` shows
  `s=$00` or `s=$FF` and the PIA as the probe left it (`np-store-a1-*`,
  `np-store-a1-b2*`: bank 2 bad too, and no mask of it in DDRB;
  `np-sbns-zp`, `np-sbns-8k`; and, each with `-xl`, all S $FF:
  `np-sbns-up`, D4 stuck in `$3000`-`$30FF`; `np-sbns-up8k`, D4 stuck
  across `$2000`-`$3FFF`, F15's case, RED before it; `np-sbns-mirror`,
  A8 not reaching the RAM at `$2000`-`$3FFF`, `sim.py --ramalias
  2000-4000:8`; `np-sbns-pass1`, one cell, `$3100`'s D1 stuck low, which
  only the second pass's byte shows).
- Stage A takes the verdict from its entry: `main.asm`'s phase lets Y =
  1 or 2 into `stagea`, which keeps Y to `rstart`; Y = 2 sets `R_ROMBAD`
  bit 4 and goes to `onchk` (FX8's `OS        NOT CHECKED`). No second
  probe (C4): `chips.asm`'s `ch_pia` and its two work bytes (B+$428,
  B+$429) are gone.

The checks: `pb-safe-{a0,a1}-{0,1}-{xl,xe}-{core,real}` (`pb_safe(0, 90)`:
the 64K XL and the 130XE, each select fault, both resets; the A0 rows
also come round, `rounds(1, 90)`; RED on Task 5's build: A1 at 0 on a
6520, `$00` and `$C3` at 0.000 s), the covers `pb-safe-good-xl`, `-xe`
(`--piareset real`, `pb_safe_stagea`: power-on to stage A's entry, the
first switch into `DEADBK + 2`, since stage A's machine test switches PB0,
and its self-test read PB7, on purpose once the probe passed: ruling F12)
and `pb-safe-out-xl`, `-xe` (`--nopia`). `--static`: `static_deadbk` (the
first dead bank's writes below $A000 are stage B's 320, `sbdone`'s and
`sbns`'s `$3F00`s; its `TXS`s `c1u`'s, `sb_8f`'s and `sbns`'s two;
`sbns` inside `SBBEG`-`SBEND`, so `static()` walks it) and
`static_pia_writes` (every PIA write in every dead bank and the
standalone at a site the table lists, `PIA_SITES`; `P_PIAF` in the first
dead bank, the show bank, SPKBK and the PIA turn's display bank, its
writes `LDA #$00` or `#$04` then `STA`, and its put-back `STX`s). The
mutants: `P_PIAF`'s first `$04` made $55 (`pb-safe-a1-0-*-real` FAIL);
`sbns`'s verdict always 0 (`np-sbns-zp` FAILs); `cn_c jmp cn_d`, no
read-back of the upper 8K (`np-sbns-up`, `-up8k`, `-mirror`, `-pass1`
and their `-xl` FAIL); `cn_d jmp sn_ok`, one pass only (`np-sbns-pass1`,
`-xl` FAIL). The cost: the first dead
bank 2,684 -> 1,645 bytes free (`P_PIAF`'s 156, `sbns`'s 863), the show bank
1,763 -> 1,722, SPKBK 5,151 -> 5,110, the PIA turn's bank 3,729 ->
3,697 (`P_PIAF`, 41 more than `P_PIAX`), stage A's banks 285 -> 406
(`ch_pia` out: its RAM code 4,318 -> 4,201 bytes of $1700). Fix
round 1 (F15's 8K rule, 29 bytes; `P_PIAF`'s `pf_b0`, 5): the first dead
bank 1,645 -> 1,613, the show bank 1,722 -> 1,717, SPKBK 5,110 -> 5,105,
the PIA turn's bank 5 fewer, stage A's banks 406 as before.

**Deployed with known gaps** (ruling F16, 2026-12-12, in place of F13's
hold; these are on Mike's MiSTer). Task 6 stored nothing in a bad PIA,
but its bad-PIA round still ran in the old show bank, console bank and
ROM phase, which read banks 2 and 3's masks (`B2MASK`, `B3MASK`: DDRB,
DDRA), the ROM phase's flag (PACTL bit 1), the node page and the sticks
through that same PIA, and (the console bank) stage A's rows from the
first good bank's page whether stage A ran or not: banks 2 and 3 `OK`
unchecked, with no RAM and A0 the ROM phase never came and the PIA was
never named, with A1 the screen dark, one note held, one round; bank 1
bad under good banks 2 and 3 with A0 showed `BANK 1 ... NO RAM`, banks 2
and 3 `OK` and rows 9-15 the RAM test's bytes at $4000. Task 8's
bad-PIA round (below) cured most of it, and Task 9 (the turns after it,
below) the rest of the PIA's: of `deadtest.py`'s `KNOWN_GAPS` (see
[Running the suites](#running-the-suites), each with the task that cures
it and pinned to its misses, a new miss inside one a FAIL) one was left
after Task 9, `pk-late-pass-xl-nokey` (POKEY lost in an XL/XE pass's
hold, timed on POKEY), and the flow-first plan's Task 11 cured it (the RAM
screen's heartbeat). Task 11's fix round 1 pinned two new ones,
`pk-t4from-noram`, `-xl` (timer 4 dying in the middle of a count with
bank 1 not proved: see "The rest of Task 11"), for Task 15 to cure
(ruling T11-4); Task 15 found no bound that keeps nothing (see "Going on
by itself: the next round's door"), and its fix round 1 cured them by
hand (ruling T15-1: with bank 1 not proved SELECT is the next round). Task
17's fix round 1 pinned two, `two-alone-final`, `-xl` (no input left: the
suite's own waits go on, but test 5's "press a key" on the 400/800 and test
2's ending on an XL wait for their own keys), for Task 18 to cure (every
test's own wait ends by an input the fault leaves): it did (see [The
suite's tests with a part out](#the-suites-tests-with-a-part-out-the-flow-first-plans-task-18)),
and the list is empty.
Task 8 took `rid-pia-a0` and `rid-pia-a0h` off (they pass) and
`ridx-pia-a0` (its C and D turns' words rewritten to call C10: no turn
speaks its own phrase in a bad-PIA round). Task 9 took off the other
eleven: `rid-pia-a1-noram`, `-xl`, `-xe`, `-quiet`, `-quiet-xl`,
`rid-pia-a1h-noram`, `-xl` (A1 with no RAM: the turns' stick read
started the round again at their first frame) fold into `np-a1-noram*`
and `np-a1h-noram*`, which pass (`rdisp`'s probe); `rid-pia`'s store line
reads `s=$FF` alone now (the store with the PIA bad is S: a dead PIA's
DDRA and DDRB hold only `P_PIAF`'s own writes, never a result, so the
check's `ddra=$FF ddrb=$FF` was the old store's); `np-a0-b1bad`,
`np-a0-b2bad` and `np-turns-rows-xl` (the turns' screens read rows 2-7
and 10-14 through the PIA) pass with call C9's blank rows.

**The bad-PIA round** (the flow-first plan's Task 8; calls C3, C11, C12,
C18; ruling F5: a round with the PIA bad keeps no state in it, its state
is which code runs). Once the round's probe has failed, nothing of the
PIA is read or written by the round's own code: it runs in two banks of
its own after SPKBK (C15), assembled from the same sources with `NOPIA`:
- **`NOPIABK`** (`main.asm` with `NOPIA`, `DTBANK = NOPIABK`: `show.asm`,
  `frame.asm`, `skind.asm`, its lines `build/dtextnp.asm`: `rid_texts(
  nopia=True)`, the show bank's and `text.txt`'s `B1 NP`, `B2 NC`, `B3
  NC`). `framemac.asm`'s `NOPIA` forms: bank 1's mask is S alone
  (`sbns`'s: 0 proved, else not proved); `B2MASK` and `B3MASK` are `LDA
  #$FF`, a constant (not tested: no reader takes either for a good page
  or a fault); `ISFAULT` is a `JMP` (the PIA bad is a fault); `OVERVOLT`
  is `OVERVOLTNP` (the PIA one part by which code runs: bank 1 not proved
  is a second, so many; with bank 1 proved stage A's ANTIC, GTIA and
  POKEY bits and `R_UNST` count with it); `LIVE` writes bank 1's page
  alone and no sticks (their digits stay stage A's `--`). The rows: 2 and
  3 `ZERO PAGE  OK`, `STACK      OK` green with S 0, else blank and
  black (`NPCOL`); 5 bank 1 by S (`OK`, the 8K `OK`, `NOT PROVED`: never
  `NO RAM`, Task 6's review M6), no bit boxes; 6 and 7 `NOT CHECKED
  (PIA)`, black; 9-15 stage A's from $0400 with S 0 (`OSROW`); 20 always
  a fault (`DEAD TEST -- FAULT`, or over-voltage's line); 22 by S
  (`KEYS`, `ANY KEY=GO ON ...`, with S 0; else `KEYS B1`, `NO GO (BANK
  1) ...`). `tick` reads no sticks (`LDX #$FF`: none held), so A1's DDRA
  or PACTL, read as up and down held, no longer turns the screen off and
  begins the code again every frame. `skind`: S not 0, bank 1's no-RAM
  code (`sk1n`); S 0, stage A's fault, `R_ROMBAD`'s lowest set bit (the
  PIA's, bit 4, last: its code when no other part is bad; the plan put
  the PIA's code in its turn, Task 9, and until then the round plays it
  here, so the PIA is never unheard). Its phrase (`spkf`): S not 0 "bank
  1 bad" (`ST_B1NP`, `build.py`'s `speech_asm`: never "no ram", M6);
  else stage A's, as the show bank's (`sf_r`: "P I A bad" last). No PIA
  flag: `spkf` keeps no START-released bit, so a key that stops a word
  (node 1) only stops it, and its next fresh press goes on. Its pause
  runs the ROM phase (`rid_go`) with bank 1 proved too (F3: with the PIA
  bad stage A can't read the OS), its `RIDGO` setting no PIA bit
  (`romid/common.asm`). POKEY out: `SPKNPBK`. A fresh key with S 0 goes on
  (`handover`, no gate since F14-2).
- **`SPKNPBK`** (`main.asm` with `NOPIA`, `DTBANK = SPKNPBK`:
  `spkbank.asm`): SPKBK with the same fences: no sticks; POKEY out's
  screen with no RAM line (`sp_dlo`: no probe, no bank 2 or 3 result);
  after the code always the ROM phase's turns (`sq_eo`: `rid_go`, no
  probe); FX1's store as SPKBK's.
- **The console bank's routing** (C12; `conbank.asm`'s `cb_go`): every
  way in but NOPIABK's phrase asks `P_PIAF`. Passing: as before, on to
  the show bank. Failing with Y = 0 (a round's start): POKEY's probes;
  then with S not 0 the title, the RAM line by S alone (`console.asm`'s
  `CONRAMNP`: `RAM: BANK 1 NOT PROVED (PIA BAD)`, C18) and the verdict
  now, with S 0 nothing (the lines with its phrase, as a PIA-good
  round's fault: R35; so, as there, a key in NOPIABK's tune before its
  first pause hands over with no serial lines for that round); on to
  NOPIABK. Failing with Y > 0 (the show
  bank's phrase: the PIA let go since the round's probe): the phrase is
  dropped, on to NOPIABK with Y = 0. NOPIABK's phrase comes with A =
  `CB_NP` (`framemac.asm`; the show bank's `spk_c` gives A 0; XBANK keeps
  A) and isn't probed again: with S 0 its lines (the title, `RAM: BANK 1
  PASS, 2-3 NOT CHECKED (PIA)`, stage A's rows from $0400, the verdict by
  `OVERVOLTNP`), then back to NOPIABK, Y as it came. The text:
  `conram.asm`'s `cnp`.
- **The words** come back from every word bank to the show bank
  (`speak.asm`'s `sp_back`), whose `spk_n` now asks `P_PIAF` first:
  failing, on to NOPIABK's phase with Y as it came (its own `spk_n`: no
  probe, no ROM phase's node; `SN_OV` on to its tune). Since Task 9's fix
  round 2 NOPIABK's own words (their nodes, `SN_OVNP` for its
  over-voltage line, `SN_KNP` for a key) and, with bank 1 proved, its
  R_ROMBAD bit 5 mark go back to it before the probe (**A probe that fails
  mid-round**, below). `sp_key` sets no
  PBCTL bit any more: node 1 itself says a key stopped the word (the
  show bank's `spdone`: `CPY #1`, then PACTL bit 1, the PIA-good round's
  START-released flag, kept until p1 5a; `build.py`'s `W_FIXED` 39 ->
  31; the speech bank's node 1 puts the page back with `RIDPG0`).
- **The turns** in a bad-PIA round (NOPIABK's or SPKNPBK's `rid_go`):
  every word would come back through the show bank's `spk_n`, which
  sends it on to NOPIABK when the PIA fails, where a turn's node would be
  taken for NOPIABK's own; so a turn speaks only after `P_PIAF` passes
  (`romid/turn.asm`'s `rd_v`: Task 9's `rd_n` rule brought forward, and
  banks 2 and 3's masks read only after it), and with it failing the
  PIA's turn hands its phrase to NOPIABK (`NP_PIA`, call C10, a second
  "P I A bad" chain in `build/speech.asm`, `RIDNPPIA` in
  `build/ridbanks.asm`: with bank 1 not proved and POKEY's voice there),
  whose `spdone` at its end node (`NP_PIAE`) starts the next round
  (`RIDEND`: the PIA's turn is the round's last). Since Task 8 a
  RAM-good bad-PIA round reaches the turns too (before, its pause never
  ran them): Task 9 (below) made their screens, their keys and the PIA's
  turn read nothing else of the PIA.
Checks (`deadtest.py`; NOPICK in each with the RAM good: sim.py's START
at 1 s falls in NOPIABK's tune, from 0.75 s, and goes on):
`np-a1-{0,1}` and `-xl` (A1 from power-on: bank 1 `OK`, banks 2 and 3
`NOT CHECKED (PIA)`, `PIA BAD`, never a `BAD` RAM row, two rounds),
`np-out-{800,xe}-{good,none}-s*` (no PIA on a varying bus, the RAM good
or none: never a zero page or stack `BAD`, bank 1 by S, rounds),
`np-out-xl`, `np-out-key` (on at a key), `np-out-zp-key` (a cover: never
on), `np-die-ram` (A0 letting go at 6 s with bank 2 bad: the console
bank drops the phrase at 13.11 s, NOPIABK from its start, a key at 16 s
goes on), `np-die-zp` (a cover), `np-a1-real-key-xl`, `-xe` (the ledger's
carry S2: A1 at 0 from power-on on a real 6520's reset, a key and the
hand-over, `pb_safe` and `ctl_safe` through the suite's boot), `np-b1np`,
`-xl`, `-none` (M6: `NOT PROVED`, never `NO RAM`, `KEYS B1` on NOPIABK's
screens), `np-serial-good`, `-none` (the console's lines by S), and the
`pb-safe-a1-*` rows now come round too (`rounds(1, 90)`, carried from
Task 6; with NOPICK since the fix round, as every `pb-safe-{a0,a1}-*`
row and `pb-safe-out-*`: without it they went on at 1.02 s and judged
the suite, the review's I1). `--static`: `static_nopia` (no PIA register in NOPIABK or
SPKNPBK), `static_handover`, `static_show_stores`, `static_ybit6`,
`static_speaker`, `static_tables`, `static_os_part` take the two banks,
`static_pia_writes` the new `P_PIAF`s (the show bank's `spk_n`, the
console bank's routing, every display bank's `rd_v`), `static_rid` their
ways into the ROM phase, `static_conbank` CONRAMNP's rows, `--layout`
the two banks after SPKBK. Room (bytes free before the font): NOPIABK
2,086, SPKNPBK 1,953; the show bank 855 -> 942, SPKBK 805 -> 1,003, the
XL/XE display banks 194 -> 38 and the others 160 fewer (OD8 2,087 ->
1,927, OE0 869 -> 737, OF0 909 -> 741, ANTIC 2,560 -> 2,400, GTIA 2,375
-> 2,175, POKEY 1,588 -> 1,428, the PIA 2,761 -> 2,557: `rd_v`'s
`P_PIAF` and its reorder, and the PIA turn's `NP_PIA` way; Task 9 found
the room for `rdisp`'s probe in call C9's blank rows, below), the
console bank 5,258 -> 4,101 (the routing's `P_PIAF` and `CONRAMNP`), the
speech bank 5,692 -> 5,694; banks 125-127 free.

**The turns after a bad-PIA round; the PIA last; a press in a turn**
(the flow-first plan's Task 9; calls C4, C9, C12; ruling F5; the plan's
review I5 and I15, re-review R5). The turns' banks are shared by every
round (a PIA-good no-RAM round, a bad-PIA round, POKEY out's), so which
code runs can't say whether the PIA is bad there: each read of the PIA
asks `P_PIAF` first, and nothing else of the PIA is touched with it
failing.
- **The turns' screen** (C9; `frame.asm`'s `RIDTURN` form): the title,
  the turn's line (row 9: `ROW9`), row 20 and the keys row; rows 1-8,
  10-19 and 21 blank and black (`PLAIN`), so no RAM row, no stage A row
  (`OSROW`) and no FAULT or PASS verdict is read through the PIA (before,
  rows 2-7 read PACTL/PBCTL bit 0, DDRB and DDRA, and rows 9-15 the
  first good bank's page by them: with no PIA an XL's turns said `ZERO
  PAGE  BAD`, `STACK      BAD`, banks 2 and 3 `NO RAM`, and with bank 2
  bad its row `OK`). Row 20 is over-voltage's verdict alone (the
  specific-diagnoses plan's D1 kept on the turns: `MANY FAULTS: CHECK THE
  POWER SUPPLY`, else blank): `framemac.asm`'s `OVERVOLT` with bank 1 bad
  asks the fresh probes as before (`P_PIAF`, `P_GTIA0`), with it proved
  `OVNPPAGE`, `OVERVOLTNP`'s look (stage A's ANTIC, GTIA and POKEY bits,
  `R_UNST`, and the PIA as one part: a turn's kernel show with S 0 is a
  bad-PIA round's, as a PIA-good round with bank 1 proved never runs the
  turns and POKEY out's are the plain show). Row 22 by S (`RAMOK`:
  `KEYS`), else D4's rule with `P_PIAF` first: passing, `KEYS NORAM`
  when S, DDRB and DDRA are all $FF, else `KEYS B1`; failing, `KEYS B1`
  (Task 6's review M6, as NOPIABK's). The room this frees (the RAM rows'
  code, the `OSROW`s, row 20's `ISFAULT`) is what takes `rdisp`'s probe:
  no bank was needed (the XL/XE display banks had 38 bytes).
- **`rdisp`** (`romid/turn.asm`, after each kernel frame): `P_PIAF`,
  then the sticks only with it passing (`rd_pg`: PACTL bit 2 and PORTA;
  failing, `LDX #$FF`, none held): A1's DDRA or PACTL no longer reads as
  up and down held, which started the round again at every turn's first
  frame (review I15: with no RAM the PIA was never named). Then the keys:
  with bank 1 proved (`RAMOK`) a frame with no key, START or fire down
  (`ANYKEY`, the show bank's `tick` rule) sets Y bit 6, the turn's fresh
  bit, and one down with it set goes on (`common.asm`'s `GOON`: the screen
  off, Y = `SN_GO`, 254, A 0, to the console bank, whose routing, C12,
  asks `P_PIAF` and goes on to the show bank or NOPIABK with Y as it
  came; their `spk_n` takes `SN_GO` for "go on": `RAMOK` again, then
  `handover`). Bit 6 is clear at every way into the
  kernel show and goes out at every way from it (`rs_pl`, the time's
  end), so a key held from before a line, or across its words, never goes
  on until it is let go; `ROW9` masks it (Y's bits 0-5 in X). `SN_GO` is
  no phrase's node (`build.py`'s `speech_asm` and `rid_speech_asm` stop
  below it), and `static_ybit6` takes it by name (`YASK`).
- **The PIA last** (gone with the PIA's turn, the one-page plan's Task 3: the
  PIA is the page's first row; its code comes back in Task 7; C4;
  `romid/pcode.asm`, in the PIA turn's display bank
  alone, from `rd_v`): on a fault line (`BAD`, `BAD: REGISTER SELECT`),
  once it has shown, the PIA's code: signals.txt's row 26 (doom, the
  marker, four long, one short, the closer; its three pauses left out),
  the kinds by `pc_k` as `skind.asm`'s `skr` gives a PIA (`V16_CHIP`,
  `V16_GROUP` followed), each note on POKEY's voice 1 (`sk_frq`,
  `sk_ctl`) and on the console speaker at once (`SG_SPKK`'s periods,
  `PCTONE`: `SPKTONE`'s loop without its look at the keys), its quiet
  `SG_SP_GQ`'s half units, every length counted by the CPU (no timer, no
  VCOUNT: it plays with POKEY or ANTIC out), the screen the title and the
  line from a display list of its own (`pc_dlb`, `pc_dlr`). Then on at
  `rd_vn` whatever S: with bank 1 proved its own line, "P I A bad", as any
  turn's (`R_TPG`: [the turns always talk](#the-turns-always-talk-ruling-t12-6-task-at1)),
  its hold, then the next round; with it not proved and `P_PIAF` failing,
  `NP_PIA` to NOPIABK ("P I A bad", then the next round). So the PIA's
  verdict and its code come every round, last.
  NOPIABK no longer plays them: `skind.asm`'s `skr` (NOPIA) leaves the
  PIA's bit out (`R_ROMBAD` AND $0F): another part's code, or with none
  `NPHOLD` silent positions, 5 since task MR (the results held 6.0 s,
  measured: each `T_PAUSE`'s second with `T_ALONG`'s 0.2 s quiet after
  it; Mike chose "About 6 s", ruling MR-3; Task 9's 3, 3.6 s: `np-hold`,
  `-xl`, NOPIABK's first stay 5.7-6.3 s, RED on 29712c5's 3.61 s, and the
  checks timed after it moved 2.4 s later) and the first
  pause: its phrase, "P I A bad" since task AT1 (`spkf.asm`'s `sf_i`:
  `ST_PIA`, the show bank's nodes behind NOPIABK's mark, as another
  part's; on POKEY, then on the speaker, the screen dark for it; before,
  no phrase, and the round's results were silent), then the ROM phase
  (NOPIABK's `spdone`); the console bank sends that round's lines with the
  phrase, as any fault's with bank 1 proved (`cb_n0`, `cb_npf`: R35; before,
  at the round's start).
  (`T_PAUSE` three times gave 1 s and two frames: its zero quiet, then
  `TIMERX` setting IRQEN before STIMER, so timer 4's flag, latched by its
  64 kHz underflow at AUDF 0, ends the next pause at once. `sim.py` takes
  that from the Altirra Hardware Reference Manual's POKEY timers, so it is
  likely real hardware: every code's pauses 2-3 after its closer are cut
  to a frame the same way. Left for a later task; Task 9's review, m6.)
- **The speech bank** (`romid/rspeak.asm`): node 1 (a key stopped a
  turn's word: a fresh press, as a turn starts no phrase with one held)
  with S 0 takes the phrase's mark out (`R_TPG`), then SPACE alone goes on
  (`GOON`: the three ways, KBCODE as the show bank's `sd_ff` reads it) and
  any other key starts the turns again with no PIA bit written (`RIDGO 0`),
  as with no RAM (task AT1: a turn speaks with bank 1 proved since then;
  `at-key-turn`, `at-key-space`. Before, any key went on, and nothing ran
  it); else `RIDPG0` and `RIDGO`'s
  flag only with `P_PIAF` passing (`RIDGO 0`: no flag), and after the
  last turn (`rv_e`) `RIDPG0` only with it passing (re-review R5: a
  bad-PIA round's last turn, the PIA's with no phrase, came through
  there and wrote PACTL and PBCTL).
- **No state in the PIA** (F5): in a bad-PIA round the only writes to the
  PIA are `P_PIAF`'s (`np-nostate*`: `sim.py --pialog`'s PIA write log, every
  write by its bank and address, `deadtest.py`'s `pia_writes` naming each
  by the bank's labels). `rd_n` and `rd_b` (the node page, `RIDPGSET`,
  `RIDPG0`) were already reached only after `rd_v`'s `P_PIAF` (Task 8);
  `rid_hd`'s `RIDPG0` only after a phrase, which needs it.
- **What is bounded, not closed** (Task 8's review M3): a bad PIA that
  passes `P_PIAF` by chance (a random bus 1 time in 2^34 a probe; a flaky
  contact more often) is taken for good for that probe's use only: one
  frame's stick read (a stray SELECT, the round again, or OPTION, a frame
  dark), one row 22 read, a word's node read by the show bank's `spk_n`
  (wrong words, then that phrase's end: the next round or the turns), or,
  at `rd_vg` with bank 1 not proved, one phrase: `rd_n`'s node page written in
  (`RIDPGSET`: PACTL and PBCTL bit 4) and out again (`rd_b`, or the hold's
  `rid_hd` after the words); the next frame or word asks again. And
  since fix round 1's M-a (`P_PIAF`'s bad way writes back nothing it
  read), in the turns alone (fix round 2 hands every other bank's failed
  probe on: **A probe that fails mid-round**, below):
  a turn's probe that fails in a PIA-good round's lines leaves DDRB at its
  own $00 or $04 (where its first reads differed, the flow-first plan's
  Task P1, the store as it was: nothing lost), and the turns' readers,
  each after a probe that passed in the same frame, read bank 2's mask so
  for the rest of the round: row 22's D4 rule `NO GO (BANK 1)`. The lines'
  words go on once the probe passes again (since task AT1 they ask bank 1's
  mask alone, S; before, a $00 there silenced the rest). The next round's
  RAM test sets the store again; no dead end.
  Closing it would take the turns' banks twice over (a set built with
  `NOPIA`), or a bit that says "this round's PIA failed" carried through
  the turns, which have none free (Y: the line, the fresh bit, the hold;
  S: bank 1's result).
  GTIA's console port the same way (the flow-first plan's Task 13): one
  that passes `P_GTIA` by chance (a varying bus, 1 time in 2^24 a probe) is
  taken for good for that frame's or that look's reads only; one lost
  between two of the speaker's looks costs one beep, cut short at the
  beep's look that read the bus's START (since Task 13's review I3 that
  look asks `spk_k` first, never `handover`: **The speaker's round**, in
  the Task 13 section).
Checks (`deadtest.py`; NOPICK with the RAM good): `np-rom-a0`, `-a1` and
`-xl` (the RAM good, A0 or A1 at 0: the OS named, `PIA        BAD:
REGISTER SELECT` spoken "pia bad" right after it, before the next round,
`said(..., strict=True)`, and the PIA's display bank the last turn bank
before every round, `last_turn`), `np-rom-out-{800,xe}-s*` (no PIA on a
varying bus: every turn its 4 s at least, `least_on`), `np-nostate`,
`-xl`, `-key` (`pia_writes(5, 150, 'P_PIAF')`: the dead banks' PIA writes
from 5 s to the hand-over all `P_PIAF`'s), `np-turn-key` (a key 1 s into
OD8's line, `T_TURN`, `inbank`: on), `np-turn-key-noram` (a cover: never),
`np-turn-held` (a key held from the round's results into a line: never on),
their XL twins `np-turn-key-xl`, `np-nostate-key-xl`, `np-turn-held-xl`
(XC0's line from 7.33 s since task MR, 4.92 s before, `T_TURNXL`; the
fix round's m2: the XL/XE display banks are assemblies of their own),
`np-hold`, `-xl` (task MR: NOPIABK's results held 5.7-6.3 s, `stay`),
`go-nopia-noise-800-line`, `-xe-line`
(no PIA on a varying bus, START 1 s into the round's first line: on),
`np-piadead-real-xl`, `-xe` (the fix round's M-a: a 6520 whose direction
registers read $FF after a real reset, the RAM good: `pb_safe` from
power-on, never `BAD BIT 0` on an OS line, the OS named `REV 3 PASS`),
`np-a1-noram`, `-xl`, `-xe`, `-def`, `-def-xl`, `np-a1h-noram`, `-xl` (A1
with no RAM on each bus: two rounds, the PIA's line and "pia bad" each),
`np-turn-rows`, `-xl`, `-xe`, `-noram`, `-ov` (`turn_rows`: a turn's
screen has rows 0, 9, 20 (`MANY FAULTS` alone) and 22 only),
`np-pia-code`, `-xl`, `-noram` (the PIA's code after its line, voice 1 and
the speaker, `notes`, `spknotes`, `spkaspokey`; none in the round's
results), `crumb-order-np`, `-xl`, `-noram` (the PIA's crumb last);
`np-a0-b1bad`, `np-a0-b2bad`, `np-turns-rows-xl` off the known gaps.
`--static`: `static_rid` stops at the show banks' `handover` (spk_n's
`SN_GO`), `static_pia_writes` counts `P_PIAF` four times in each display
bank (row 20's `OVERVOLT`, row 22's, `rdisp`'s, `rd_v`'s; each instance's
put-back two `STX` per register since the fix round: none on the bad way), five in the
PIA turn's, twice in the speech bank, and takes `rdisp`'s sticks at
`RD_PG` and the speech bank's `RV_1G`, `RV_EG`; `static_ybit6` `SN_GO` by
name. `sim.py --pialog`: the PIA write log.

**A probe that fails mid-round** (Task 9's fix round 2, ruling I-N1: the
re-review's I-N1, which fix round 1's M-a caused). `P_PIAF`'s bad way
leaves DDRB at its own $00 or $04 (M-a: nothing read is written back), so
in a PIA-good round a failed probe takes bank 2's result away: b100eaa's
show bank went on reading DDRB with no probe after a failed one at row
20 (`OVERVOLT`, every frame of a fault with bank 1 not proved): `BANK 2
$4000-$7FFF  OK` on a bank with no RAM, rows 9-23 from $4000 (`OSROW`),
and no ROM lines that round (`sk_pa`, `spdone`); a misread at a word's
probe with bank 1 proved and bank 2 bad came out `DEAD TEST -- PASS`. The
rule now: a probe that fails at any point of a PIA-good round makes the
rest of that round a bad-PIA round, and after it nothing reads DDRB or
DDRA as a result but the turns (below: their leftover is a keys row's
text and unspoken lines, what a bad-PIA round's lines show, never a
wrong verdict):
- **The show bank** (`OVERVOLT` with `OVLOSTF`: framemac.asm): row 20's
  probe and `fr_ov`'s failing go to `pialost`: the screen and the voice
  off, NOPIABK from its round's start (Y 0), as the console bank's
  `cb_dr`. `sp_np` (a word's probe) already went there.
- **The console bank**: `CONRAM2`'s `OVERVOLT` failing goes to its
  `pialost`: the verdict line `MANY FAULTS: CHECK THE POWER SUPPLY` (bank
  1 and the PIA), the port off, NOPIABK from its round's start, the show
  bank's phrase dropped. `cb_pr` (every way in) already went there; its
  readers (`GOODPG`, `CONROWS`, `CONRAM1`) come after it in the same
  visit, before `CONRAM2`.
- **The speaker's bank** (SPKBK): `sq_o2`'s probe failing (the round's
  start or the first pause: the RAM line) goes to `sq_pl`: the screen
  off, SPKNPBK from its round's start; before, `sp_dlo` and SPKBK's own
  `skf` and `spk_end` read the store on.
- **The words come back to NOPIABK.** Every word bank hands back to the
  show bank's `spk_n` (speak.asm's `sp_back`), whose probe sent a
  bad-PIA round's word to NOPIABK only while it failed: an intermittent
  PIA that passes it took NOPIABK's own words (its "check the power
  supply", SN_OV then) into the PIA-good flow (the re-review's run:
  NOPIABK at 2.51 s, its word, then the show bank's tune with `BANK 2
  OK`). Now `spk_n` sends them back with no probe, by their nodes:
  NOPIABK's phrases are the node space's last (`ST_B1NP` on: build.py's
  `speech_asm`, `NPNODE` in build/ridbanks.asm), its over-voltage line
  comes back as `SN_OVNP` (253), a key that stops one of its words as
  `SN_KNP` (252: speak.asm's `sp_key` by the word's next node, 8 bytes in
  every word bank, `W_FIXED`), and the ROM phase's pages stop below
  `NPNODE` (`rid_speech_asm`). With bank 1 proved NOPIABK also speaks the
  show bank's own phrases (stage A's for another part, or the rest of one
  `sp_np` handed it): its `spk_n` marks the round in stage A's page,
  R_ROMBAD bit 5 (stage A writes R_ROMBAD afresh each round; nothing else
  reads bit 5; `static_show_stores` names the one write), and the show
  bank's `spk_n` asks that mark, with bank 1 proved, before its probe.
  With bank 1 not proved there is no RAM for a mark, so a word's probe
  that fails there (`sp_nf`) drops the show bank's phrase and starts
  NOPIABK from its round's start (Y 0), as `cb_dr`: before, NOPIABK
  played the rest, whose words came back through the probe (the
  misread run: the PIA-good `spdone`, `BANK 2 OK`, no ROM lines). A turn's
  word whose probe fails goes the same way (the lines again from
  NOPIABK's start).
- **Every node NOPIABK can be handed** (fix round 3, re-review 2's N1, a
  dead end fix round 2 opened): with bank 1 proved and two parts bad the
  show bank says "check the power supply" first, its next node `SN_OV`
  (255); a probe failing as it comes back hands Y = 255 on (`sp_nf`), and
  NOPIABK's `spk_n`, which since fix round 2 named only its own
  `SN_OVNP`, read past its `nword` table (252 entries) into `nwidx`: bank
  2, the suite's, at $A006, the cartridge off, the screen dark, no round
  again (c611747; any PIA that lets go during that word did it every
  time). NOPIABK's `spk_n` takes `SN_OV` as `SN_OVNP` now (on to its own
  tune: the same line), chosen over mapping 255 in the show bank's `sp_nf`
  because the bank that indexes the table is the one that must know every
  node past it, whoever hands it one. build.py's `nodeguard` stops the
  build unless NOPIABK's `spk_n` (its `CPY #`s from `SPK_N` to its `LDX
  nword,Y`, in its listing) names every node from the table's end to 255
  (252 `SN_KNP`, 253 `SN_OVNP`, 254 `SN_GO`, 255 `SN_OV`); without the
  new `CPY #SN_OV` it stops: `nodeguard: NOPIABK's spk_n doesn't name
  node 255`.
- **The turns** can't tell a PIA-good round's lines from a bad-PIA
  round's (shared banks, no free bit): their readers each ask the probe
  in the same frame (row 22's D4 rule) or for the same phrase (`rd_vg`;
  the show bank's `spk_n` for a ROM node), and what a failed probe there
  leaves is in **What is bounded, not closed** above.
- **The probe's own first reads** (found here, older than M-a; closed by
  the flow-first plan's Task P1, the coordinator's ruling P1): `P_PIAF`'s
  ok way puts back what its first reads took, the store (its first read
  of DDRB, `pf_d`) or PBCTL (`pf_r`, where bit 2 read set), and read once,
  a misread there was the truth for the rest of the round with no probe
  failing: sim.py's first `--piaglitch`, which misread any $04 read,
  turned a bank 2 mask of $04 into $00 this way (PASS); a misread of the
  store at the console bank's round-start probe (`cb_pr`, bank 1 proved:
  it decides the round) that clears bank 2's bad bit gave `BANK 2 OK` and
  `DEAD TEST -- PASS` all round (2b78aab), and a PBCTL misread with bit
  2 set took `pf_c`'s way (PBCTL $00, the store overwritten by the test)
  and put the misread back, `$D301` then port B (`BANK 2 NO RAM` all
  round). Now each first read is read twice and a pair that differs
  takes the bad way before anything is written (16 bytes an instance,
  16 cycles on the store's way, 10 on `pf_c`'s: PBCTL's bits 0-5 by
  `EOR` and `AND #$3F`, the IRQ flags left out; DDRB's by `CPX`; a
  `JMP` to the bad way, out of a branch's reach); the rest of the round
  is then a bad-PIA round, as for any failed probe (above), with nothing
  written, the store intact. Still open: a misread that comes alike in
  both reads (a contact bad for longer than the cycles between them, 6
  for PBCTL, 4 for DDRB), and a data line that stays wrong and passes
  the read-backs (Task 6's M1: every store read loses those bits
  anyway).
Checks: `np-glitch-noram`, `-xl`, `np-glitch-b1`, `-xl` (`--ram 0`, or
bank 1's D5 stuck low with RAM above: after the misread NOPIABK's rows,
`NOT PROVED`, `NOT CHECKED (PIA)`, `MANY FAULTS`, `NO GO (BANK 1)`, never
`BANK 2 ... OK` that round, the ROM lines, the next round's own results),
`np-glitch-con` (the console bank's `CONRAM2`), `np-glitch-word`, `-xl`
(bank 1 proved, bank 2 bad, the misread between its phrase's words:
never `BANK 2 ... OK` or `PASS`, the ROM lines), `np-glitch-phrase`,
`-xl` (`--ram 0`, the misread after the show bank's phrase's first word:
NOPIABK from its start), `pk-glitch` (POKEY out: SPKNPBK after the
misread, then its turns): RED on b100eaa, all ten. Fix round 3:
`ov-glitch`, `-xl` (GTIA and POKEY's parts bad, bank 1 proved, the
misread at the over-voltage word's probe: 2.5 s, the XL's 3.0 s) and
`ov-piaaat` (A0 at 0 from 2.5 s): NOPIABK's rows, the ROM lines that
round, the next round, never out of the dead test's banks (`in_dead`: no
bank below DEADBK, the cartridge never off, no hand-over), RED on c611747
(bank 2 at 3.64 s, 4.47 s on the XL, then off); `ov-piaaat-xl` a cover
(the XL's console bank meets the fault at the round's start).
`sim.py --piaglitch SECS`: the first read-back of DDRB within 40 cycles
of a write of $04 (`P_PIAF`'s), at or after SECS, reads $00, once, its
`pia glitch:` line with the time, bank and PC. Room: the show bank 946
-> 902 bytes free, NOPIABK 2030 -> 2014, the console bank 4100 -> 4049,
the words repacked (`W_FIXED` 41 -> 49), the ROM pages unchanged (their
last node 238, `NPNODE` 245).
Task P1: `np-glitch-store`, `-xl` (bank 2's D4 stuck, `--stuck 2:5:0`,
its mask $10; `--piaglitch 2:store`: the store read $00 at `cb_pr`) and
`np-glitch-ctl`, `-xl` (the RAM good; `--piaglitch 2:ctl`: PBCTL read
with bit 2 set at `cb_pr`), each pinned where it falls (`glitched`: the
`pia glitch:` line's text, time, bank `CONBK` and `CB_PR`'s first 32
bytes; since the flow-first plan's Task 14 the misread at 2 s meets
stage A's sample's probe first, SPKBK2's `S2_HA`, 3 ms before `cb_pr`,
and is pinned there; its fix round's `-cb` twins, `np-glitch-store-cb`,
`np-glitch-ctl-cb` and their `-xl`, take it 1.5 ms after that one, at
`cb_pr` again, so both probes keep a check): NOPIABK entered from that probe, its rows (`NOT CHECKED (PIA)`),
never `DEAD TEST -- PASS` nor `BANK 2 ... OK` (store), never a bank row
`NO RAM` or `BAD` (ctl), the next round's own results (`BANK 2 BAD` and
`FAULT`; `BANK 2 OK` and `PASS`); on the XL `pb_safe` from the probe to
18 s (a cover). RED on 2b78aab, all four; GREEN after; the mutants
(DDRB's second read dropped: the two store checks FAIL; PBCTL's: the two
ctl checks). `sim.py --piaglitch SECS[:WHAT]`: WHAT `back` (the
default, above), `store` (the probe's first read of DDRB, its `LDX`,
holding anything but $00, reads $00), `ctl` (its first read of PBCTL,
its `LDX`, bit 2 clear, reads it set); sim.py tells the probe's first
reads by their opcode, `LDX` absolute, which no other dead-test read of
either register uses.

**Stage A** runs when some bank passed: stage B goes to the bank built for
the first good bank's page B (`SABASE`); it copies `ramcode.asm` (assembled
for B+$500 with MADS's `org r:`) there and runs it, with no zero page and no
stack (calls through `R_RET`, pointers as self-modified operands). The
code may run to B+$1BFF, $1700 bytes (call P10; it was $F00): stage B
passed the whole bank, and bank 1's $0900-$1FFF is all an 8K machine
has. It starts with a `jmp rstart` and then the CRC routines (`crcnew`,
`crcpg`, `c8pass`, `crc8pg`), so that what runs while an XL/XE's self-test ROM
covers $5000-$57FF (those and both of `mxl`'s switches) stays below
$5000 in the bank-2 build: an `.error` at `rend` for the CRC routines,
and the switch is one macro, `stagea.asm`'s `STREAD routine`, whose own
`.if` checks each use where it is (a new use needs no new label). It
leaves in B: the OS rows' lines (B+$000), their display-list fragments
(B+$3C0), its results (B+$400: `R_ROMBAD` at +$413 is the verdict's: bit 0
an OS chip unknown, not there, unstable or a replacement (`ROM_REPL` on:
named, never a pass), 1-4 ANTIC, GTIA, POKEY, the PIA). On an XL/XE it reads the
self-test ROM for $D000-$D7FF as test 1 does (PORTB bit 7 low needs DDRB
an output: bank 2's result waits in B).

**Stage A's order** (FX8, D3 Task 3, ruling R43: no OS verdict from a
test that went through a failed PIA):
1. `rstart`: `R_UNST` $FF, `R_ROMBAD` 0 (each check sets its own bit:
   `m800` and `mxl` OR in bit 0).
2. The PIA's verdict, from the entry (since the flow-first plan's Task
   6: the round's own probe, `P_PIAF`, before anything was stored in the
   PIA; Y = 2 when it failed): bit 4. Up to Task 6 stage A checked the
   PIA itself here (`chips.asm`'s `ch_pia`, $55 and $AA into DDRA and
   DDRB, after the RAM test had stored its results in the PIA).
3. With bit 4 set: no `MACHTEST` and no OS read (`onchk`): row 9 is
   `OS        NOT CHECKED` (`lbl_os` and `s_nchk`, at columns 0 and 10),
   rows 10 and 11 blank, bit 0 clear, so the round's code and phrase are
   the PIA's. The same on both machines. Before FX8 the PIA came last:
   on an XL/XE with A0 at 0 port B is out of reach ($D301 is $D300), so
   `MACHTEST`'s PB0 write landed on port A, the XL/XE was taken for a
   400/800 and its OS read as three unknown chips, and the round spoke
   that first ("rom bad"), the PIA never (Mike's MiSTer answer 6).
4. Otherwise `MACHTEST`, then `m800` or `mxl`, as above.
5. Then `chips`: ANTIC, GTIA and POKEY, and rows 12-14.

Checks: `a-xl-pia-a0` (XL3, A0 at 0: `OS        NOT CHECKED`, no
`unknown` on the screen or `UNKNOWN` on the serial line, "pia bad" and
never "rom bad", four long beeps in the first round), its 400/800 twin
`c-pia-a0`, the cover `a-xl-pia-a0h` (A0 at 1), and `ho-pia-names` (now
on A0 at 0). Moving the check after `MACHTEST` but still before the OS
reads (with the skip) is the same in the simulator (`MACHTEST` puts
DDRA back through A0's fault), so the mutant that proves the order is
the check in its old place, after the OS and POKEY: `a-xl-pia-a0`,
`c-pia-a0` and `ho-pia-names` fail on it. The cost: 179 bytes of RAM
code (4,293; 1,595 under $1700), each stage A ROM bank 310 bytes free
before its font (was 504: the 179 and the two strings), the bank-2
build's second `STREAD` ending at $4C89 (887 under $5000), and a good
machine a frame sooner (17.44 s, 18.19 s on an XL/XE; `a-t4early`'s T
2.086 s and 2.921 s; with the flow-first plan's Task 3's crumbs stage A's
POKEY check is a frame later again, T 2.103 s and 2.937 s, and its RAM
code 4,318 bytes).

Each chip was **read twice** (FX7, D3 Task 4, Mike's A 3; 16 times since
the flow-first plan's Task 16: **Sixteen reads a chip**, below): `crcpg` makes
a CRC-8 (`R_C8`, B+$420: polynomial $07, init 0, crc = table[crc EOR
byte], with the no-RAM reader's table, `romid.asm`'s `rid_t1`, which
stage A's banks assemble by its `RID_NEED_RID_T1` guard) beside the
CRC32, from the same reads; it is kept by slot in `R_C8S` (B+$421-$423),
and `crc8pg` reads the chip again into a CRC-8 alone. `ident` compares
the two first: if they differ it returns `$FD`, unstable, before its
`R_FLT` "not there" test, so a chip out on a random bus reads `UNSTABLE`
as it does with no RAM (two CRC-8s of random data agree 1 time in 256:
"almost always"). On a 400/800 each chip's second read follows its first;
an XL/XE reads its 16K image again (the self-test ROM switched in again
for $5000-$57FF: `STREAD crc8pg`), and the halves' slots keep the image's
first CRC-8 too: the chip is one, so its halves are unstable with it,
and their rows stay blank then, as for a known image. A `$FD` row is the
no-RAM line letter for letter (`LINE`'s `unst`: `s_unst`, no CRC32), a
fault (`R_ROMBAD` bit 0); `unst` keeps the first unstable chip's part
(0-3 for C, D, E, F: `LINE`'s third argument) in `R_UNST` (B+$42C,
$FF none, set by `rstart`), and the show bank's `spkf` speaks that
part's letter and "unstable" (`st_unst`, `build.py`'s `speech_asm`)
ahead of "ROM not there" and "ROM bad". This rests on RAM, so it lives
one phase: Mike's rule 9 moves every dead-test ROM verdict to the
no-RAM reader in phase 1. Its method isn't that reader's (each byte read
twice in a row: `romid/logic.asm`'s `RGCHK`): here a byte's two reads
are up to a whole pass apart (a quarter of a second on a 400/800's 4K
chip, more than a second on an XL/XE's image), so a fault that changes slowly can get one
name with RAM and another with none, until D7 reads every 2K twice. The
cost: 4,114 bytes of RAM code (523 more; 1,774 under $1700), the
bank-2 build's `crc8pg` ending at $459D and the code the second
`STREAD` runs with the self-test ROM in at $4C69, each stage
A ROM bank 479 bytes free before its font (was 1,289: the template's
523, the table's 256, two more copy pages and `s_unst`), and the
hand-over 0.26 s later on a 400/800 (17.45 s), 0.50 s on an XL/XE
(18.20 s; FX8 then took a frame off: 17.44 s and 18.19 s). The work
map's bytes, here and in `chips.asm`, are checked in the page's order
at `rend` (`WORKSPAN`: none runs into the next; the gap
at B+$42B is Task 17's `R_PCOL`).

**Sixteen reads a chip** (the flow-first plan's Task 16, ruling R7; Mike:
"harden the redundant crc8 test in the first pass of the dead test and in
the diag later. for roms only maybe more passes ... 10 seconds a chip or 30
seconds total is acceptable"). Stage A reads each OS chip `STABN` (16,
`hw.asm`) times: the first as above (the CRC32 and its CRC-8), then 15
passes of the CRC-8 alone. `c8pass` waits pass k's `STWAIT` (`hw.asm`'s
macro: k x 256 x 15 cycles, about k x 2.3 ms, so no two passes start at
one point of anything periodic; `R_K`, B+$42F, counts the passes left, k
= 16 - `R_K`), starts `R_C8` from 0 and reads the first part; a 400/800
chip is one part (`stagea.asm`'s `PASSES`, three uses), an XL/XE's pass
goes on through `STREAD crc8pg` and the rest of its image (`mx_p`, past a
branch's reach: a `jmp`). After each pass its CRC-8 is compared with the
first's (the slot's `R_C8S`): the first that differs ends the passes and
stays in `R_C8`, so `ident`'s compare (unchanged) gives `$FD`.
- **Why:** the MiSTer diffs' section 1. The core's flaky bit is a fair coin
  each read, which two reads catch 255 times in 256; a real chip's
  marginal bit can hold one value for seconds, and two reads a fraction
  of a second apart then agree. Reads spread in time catch it. The no-RAM
  reader keeps its byte-twice check (16 there would take about 528
  banks), and every round reads again (Task 2's loop).
- **The time** (the simulator, which takes no DMA cycles; a real machine's
  refresh adds about 9%, ANTIC's DMA being off in stage A): the OS reads
  (the OS crumb's span) 3.29 s on a 400/800 (0.67 s before) and 4.71 s on
  an XL/XE (1.50 s). Every RAM-good round's timeline after stage A moves
  2.62 s and 3.20 s: a good 400/800's pass is up from 7.28 s and its hold
  ends (the next round) at 20.04 s (4.66-17.42 s before), an XL/XE's
  8.60-21.36 s (5.39-18.15 s). `T_GO` (17.34 s) is inside both holds, so
  `GO8M`'s hand-over is still at 17.35 s and no suite time moves.
- **How far apart a chip's reads are:** a 400/800's $D800 chip's 16 span
  about 0.8 s, its $E000 and $F000 chips' 1.3 s, an XL/XE's image's 4.7
  s. With `sim.py`'s slow flaky bit (`--romflaky ...:@300`: each 300 ms
  stretch's value on a coin) one round finds it, measured over six seeds
  of four rounds (`.superpowers/results/task16/adhoc/rounds-1.txt`): $D800
  63% (two reads 29%), $E000 92% (54%), $F000 83% (38%), the XL/XE's image
  100% (42%). Longer waits would spread a 400/800 chip's reads further
  (k x 23 ms: $D800's over about 3.5 s, the OS reads about 11 s a round,
  inside Mike's 30): the plan's k x 2.3 ms is built.
- **The cost:** 4,611 bytes of RAM code (86 more: `c8pass` 31, `PASSES`
  three times, `mx_p`; 1,277 under $1700), the bank-2 build's `cp_end` at
  $45BC and its second `STREAD` (in `mx_p`, $4C70-$4D0F) below $5000; each
  stage A ROM bank 108, 110 and 110 bytes free before its font (69, 71 and
  71 before: `s_nchk` and rows 12-14's texts, 136 bytes, moved after the
  font into `detail.asm`, which now fills $BE00-$BEFF).
- **The checks** (`deadtest.py`): `st-slow-d`, `-e`, `-f`, `-d-xl` (the slow
  bit `UNSTABLE` by 120 s; on the default seed two reads missed only
  $D800 in 120 s, the rounds giving them six tries: the others are covers),
  `st-each-xl` (each of the first three rounds: RED with two reads, rounds
  1 and 2 missed; no 400/800 twin, by the rates above), `st-round1-e`, `-f`
  (the $E000 and $F000 chips' own passes, the review's I2: on seed 3 the
  first two stretches a chip's reads meet hold one value and a later one
  the other, so `UNSTABLE` in the first round, 4.0 s and 4.5 s; two reads
  agree there: none in round 1, the first at 50.0 s and 68.0 s; seeds 1-12
  measured on four builds, `.superpowers/results/task16/f1/seeds-1.txt`:
  only seed 3 parts them on both chips), `st-budget`, `-xl` (the
  OS reads at most 30 s a round, `os_reads_within`: covers); test 1's in
  [The OS read 16 times](#the-os-read-16-times-the-flow-first-plans-task-16).
  The mutant `STABN = 2` fails `st-slow-d`, `st-each-xl`, `st-round1-e`,
  `-f` and test 1's `t1-slow-d`, `-xl`, `rom-16k-slow`, `-xl`,
  `rom-32k-slow`; the others pass as with two reads. The review's mutant
  (the $E000 and $F000 chips' passes cut to one, $D800's kept) fails only
  `st-round1-e`, `-f` of the stability checks (and stage A's clock:
  `stagea-time`, `show-pass`).
- **The checks' times:** every RAM-good round's events after stage A come
  `SA16` (2.618 s) or `SA16XL` (3.204 s) later each round (`deadtest.py`'s
  constants; `T_A`, `T_AXL` the first round's results; the POKEY-out cycles,
  `T_PG`, the `T_F1*` and `T_T4*` hand-overs re-timed by them, measured), and
  test 1 `T1X` (4.4 s) or `T1XXL` (7.0 s) longer (`carttest.py`); `T_GO`
  stays.

**The PIA's check before 0.16's flow-first Task 6** (stage A's `chips.asm`, `ch_pia`, run first: above; and, in the same order,
`probe.asm`'s macro `P_PIAX ok, sel, bad` that the ROM phase's PIA turn,
`romid/chips.asm`, and the hand-over's gate, `main.asm`, ran; since Task
6 all three are the round's `P_PIAF`, above, and `P_PIAX` was the
suite's `piachk`'s alone, until the plan's Task 7 gave that `P_PIAF` too
and took `P_PIAX` out): the two
RAM results saved (in B, or in X and Y), then DDRA $55, and PACTL AND
#$2C must read $28 (bits 2, 3 and 5 as stage B's `SB_CTL`, $38, leaves
them; nothing after stage B changes bit 3 or 5, only bits 0, 1, 2 and
4, which are masked out with
the IRQ flags, 6 and 7); DDRB $AA, and DDRA must read $55, DDRB $AA; then
swapped: DDRB $55 (PBCTL the same test), DDRA $AA, read back. A0 goes
to the PIA's RS1 (pin 35) and A1 to its RS0 (pin 36): on the Atari
PACTL, RS1:RS0 = 01, is at $D302 (the schematics: the 400's FSM Figure
2-2A, the 800XL's FSM scan pages 35-36, the XE FSM's Figure 2-1). With
A0 not reaching the PIA, DDRA and DDRB are one register, and one reads
the value the other was given; with A1 not reaching it, a control
register and a direction register are one, and PACTL reads the $55 ($04
under the mask). The ROM phase's line says `BAD: REGISTER SELECT`
(`RT_PIA_RS`) for those two signatures and `BAD` for any other wrong
read (no PIA at all reads neither); stage A's row 12 has room for `BAD`
only. The results go back either way. (Up to 0.16's Task 2 both
registers were given the same value, $55 then $AA: an A0 fault passed,
and an A1 fault at 0 too.) **A Phase 0 limit** (D3's FX12, words only;
phase 1's Task 2b cures it): an A1 fault from power-on spoils stage B's
results before any check runs. PACTL is DDRA (A1 at 0: the control
register's writes, the flow bits among them, land on the results) or
DDRA PACTL (at 1). Since the flow-first plan's Task 4 (bank 1's mask
moved into S once tested, so the flags' later writes don't reach it):
zero page, the stack and bank 1 `BAD` (S $39), bank 3 `BAD` (DDRA), bank
2 `NO RAM` at 0 until the round's words write PBCTL's flag into DDRB, and
`BAD` at 1; before it banks 1 and 2 looked bad and bank 3, in S, read
`NO RAM` at 0 and `BAD` at 1. With no RAM the round now reaches the ROM
phase and names the PIA (`PIA        BAD: REGISTER SELECT`, "pia bad",
from about 45 s on a 400/800 and 51 s on an XL/XE; 43 s and 49 s before
the flow-first plan's Task 2, 41 s and 47 s before the signals' Task
13's longer code), and since Task 2 again every round, each round
setting the chips as at power-on (`round`: 51.03 s a round, 57.20 s on
an XL/XE), on every empty bus sim.py models, at either level: a random
one (`BUS800`), $FF (the fault core's 64K XL/XE, which sim.py's
`--floatnoise` stands in for: sim.py reads missing RAM as the address's
high byte even with `--xl`) and the last address byte (sim.py's
default): `rid-pia-a1-noram` on `BUS800`, `-xl` and `-xe` with
`--floatnoise`, `rid-pia-a1-noram-quiet` and `-xl` on the default bus
(at 1: `rid-pia-a1h-noram`, `-xl`). Since the flow-first plan's Task 6
all seven were known gaps, the PIA never named ("Deployed with known
gaps", above); its Task 9 cured them (the turns read the sticks only
after the PIA's probe) and folded them into `np-a1-noram*` and
`np-a1h-noram*`.
Before Task 2 the next round stopped at its first screen (its console
bank at 48.54 s, 54.71 s). Before Task 4, where missing RAM holds the
last address byte, DDRA (then bank 1's mask) ended $39 and the first
round stopped there (the console bank at 1.58 s, the show bank at 1.65
s, and no bank switch after): the PIA was never named, the screen still
from then on, the RAM rows, COLBK $38 (the red flash's) and AUDF1 121
(doom's first note) held, no word (`still()`), at either level; it
depends on what stage B leaves in DDRA, so the real machines' buses may
differ: Tasks 5-9 keep the RAM test's store out of a bad PIA.
Before D3 this paragraph said the ROM phase never comes: true of the
quiet bus only, as the MiSTer fault run found. With RAM stage A sees it,
but the fault's screen stays dark, the tune's first note held: the
sticks' read
(PACTL bit 2, then port A) gets DDRA or PACTL, whose bits 0 and 1 read
0, up and down held (the screen off, the code begun again every frame).
A contact that lets go after the start is caught by the ROM phase's
next PIA turn. The flow-first plan's Task 6 checks the select lines
before stage B (above), so a bad PIA's round stores nothing in it; until
its Tasks 8 and 9 that round still runs in the show bank and the ROM
phase, which read banks 2 and 3, the ROM phase's flag, the node page and
the sticks through the PIA (deployed with its known gaps, above).
`P_PIAX` (0.16, D3's FX2) is the PIA turn's check made a macro, its
bytes in the turn's bank unchanged (the bank's md5 as before): A, X and
Y only, no RAM; DDRA and DDRB kept in X and Y and put back on each of
its three ways out, each a jump (`ok`; `sel`, A0's or A1's signature;
`bad`, any other wrong read), with the turn's line numbers loaded in Y
first when given (`yok`, `ysel`, `ybad`). It writes no control register,
only DDRA and DDRB (PACTL and PBCTL bit 2 at 0, as stage B and every
stick read leave them; with A1 stuck at 1 the DDRA store reaches PACTL
instead, and the `sel` way out puts it back); on an XL/XE port B is the
MMU, but a pin is the latch's bit where DDRB's is 1 and pulled up
elsewhere, and the latch is $FF (stage B writes PORTB $FF,
`stageb.asm`'s start, and stage A's `STREAD` puts it back after the
self-test switch), so no DDRB value moves a pin (the OS ROM, BASIC and
the self-test stay as they were; `go-pia-ok-xl`). A random bus meets its rule about 1
time in 2^38: four exact reads ($AA, $55, $AA, $55) and two 3-bit ones.

**The show bank** picks each row's line by pointing ANTIC at its fragment
(`DLISTL`/`DLISTH`) while the row before is drawn: the lines are
`text.txt` (`tools/mkdtext.py`: 40 columns and a 4-byte fragment each,
none crossing 4K or 1K); with a good page, rows 9-13 come from B. The
frame kernel (`frame.asm`, its row macros in `framemac.asm`: shared with
the ROM phase's display banks, which include both) uses A and X (and the
V flag); Y
carries the state between frames (bit 7 the go-on keys seen up; bits
1-5 the position, 31, past any code's end, being the quiet wait after
the spoken fault, `rsnd`; bit 6 free: the flow-first plan's call C2).
Notes are timed by POKEY's voices 3+4
joined, polled in IRQST (the macro `TIMERX`, a table's count for kind
X). The clock is the kind's (the signals' Task 13, plan call P5): the
joined count runs out at 1.02 s at 64 kHz, too short for the closer's
1.2 s and the 1.4 s of quiet after doom, so `sk_ctl` gives each note's
AUDCTL, $08 (64 kHz) but the closer's $09 (15 kHz, every voice: its
pitch is AUDF 35, 218 Hz there, `signals.txt`'s `closer15`; its count 74
x 256 scan lines; every table here is made from that file: [The signals
file](#the-signals-file)),
and every gap is timed at 15 kHz (units x 256 lines; voice 1 is silent
then). `skret` writes a note's AUDCTL before its AUDF1 and AUDC1, so a
note after a 15 kHz gap starts at its own pitch (v0.16 wrote the
tune's $08 after them: the doom's first note after the fault round's
wait, `sd_w`, at 15 kHz, began at a quarter of its pitch for a few
dozen cycles, which the checks' `notes()` read as 64 Hz). The standalone keeps v0.16's
`TIMERX` and sounds (64 kHz throughout, the closer 0.6 s, 0.41 s after
doom: no room), its tables made from the file's alternates (the
signals' Task 14b). **Every wait is counted**, so a VCOUNT that never
reads what a wait looks for (an ANTIC partly dead) never stops the round:
the frame is drawn wrong, ANTIC's own line says why, and the round goes
on. The frame's top (`WAITVC 124`, then `WAITVC 8`: row 0's own wait
counts about 25 lines, and the blank before it is 44 NTSC, 94 PAL) reads
VCOUNT every second line, 256 tries; each row's (`WAITROW`, `WAITLAST`)
counts 256 tries in X, so a row whose colour goes in X works it out after
the wait, in the row before's last line (the verdict's colour waits in
the V flag). The chip checks' `WAITFR` (ROM phase) and `FRAMES` (stage A)
count 256 tries a frame in Y, every second line, so one that gives up
has still taken about its frames' time (POKEY's timer is timed across
it). The 8K standalone keeps its uncounted waits: it has no room (five
bytes a row). With no RAM at all, the fault round's pause
(after the spoken fault) goes on to the ROM phase (`rid_go`, below).
v0.15's chip phase in its place (`rphase`: each OS chip by a CRC-8,
Atari's chips only) went with the 128K cartridge, the only build that
still had it; its table (`romcrc8.asm`, which `mkromid.py` still makes)
stayed in the show bank, unread, until 0.16's room (below: no image
assembles it now), and `text.txt`'s `NEEDRAM` line stayed in the
standalone's image for its md5 until the three-ways plan's Task 6 took it
out (`mkdtext.py --std`).

**The room: the speaker's bank** (0.16, the flow-first plan's Task 1,
call C2; its review's I6). The show bank had 206 bytes free before its
font, and the flow-first plan's later tasks need about 1,100 there. Its
speaker section (`spk_loop` to `sp_dl`, 1,105 bytes: POKEY out's round,
below) needs no frame kernel, so it went to a bank of its own,
`SPKBK` (`spkbank.asm`, assembled by `main.asm` with `DTBANK` =
`SPKBK`; after test 2's bank, 111 in this build: `build.py`'s
`build_car`, the plan's
C15, `build/ridbanks.asm`'s number, `mkcar.py`'s `--deadafter`: a dead
bank's tail and CRC32), with a copy of the tune's position logic: the
show bank's `skind` is now `skind.asm`, the same file in both banks (the
kinds' numbers and the codes this build takes, `V16_*`, in `kinds.asm`,
no bytes); each bank gives it its own `sk_pa`, `skret` and `sdone`, so
Y bit 6 no longer tells the speaker from the tune (the show bank's
`skret` and `sdone` lost that test). Since the task's fix round 1 bit 6
is free in both banks, as call C2 has it (the plan's Task 13 takes it):
the show bank tells the tune from the fault round's quiet wait, `rsnd`,
by Y's position, 31 (`RS_Y`, $3E with bit 7: no code reaches position
31, `mksignals.py --positions` stops the build past 31 positions, and
`skind` goes on to `sdone` past a code's end before any frame); the
pass's hold is positions 16 on with bit 6 clear (Y $20, was $60); and
the tune starts with bit 6 clear (`Y_TUNE` 0; the standalone's was $40,
read by nothing, until the three-ways plan's Task 6 made bit 6 its fresh
bit too). `--static` checks it
(`static_ybit6`: in the show bank and SPKBK no `LDY #` or `CPY #` of a
value with bit 6 set but a phrase's node before `JMP spk_n`, and after a
`TYA` nothing sets, flips or tests Y's bit 6). `romcrc8.asm`'s table (277 bytes) and
the speaker's line (`DT_SPK`, 44: `build/dtextspk.asm` now, SPKBK's only
line) went too. Bytes free before the font: the show bank 206 -> 1,643;
SPKBK 5,119 ($A000-$A800: the speaker section, its `skind`, its own
`handover` and `ho_pia`, its line and the title row; the font at
`FONTAT`); the other dead
banks as before (the first 2,698, stage A's 310). The standalone keeps
its bytes (763fc278...: `skind.asm` and `kinds.asm` are where its
`show.asm` had them). Test 1's count of the cartridge's banks
(`selfchk`, `SKBANKS`) takes SPKBK in last since the fix round (its
CRC32 is in its tail: `mkcar.py`'s `--deadafter`), so the cartridge's
self-test still covers POKEY out's round: 90 banks, 0.23 s more, 14
bytes in bank 1 (1,020 -> 1,006 free); `self-poke-spk` changes a byte
of it. (Freeing bit 6 changed no figure above: the show bank's 1,643
stay, the 4 bytes it saved taken by its lines' 4K alignment: no line may
cross a 4K boundary, so `DT_STACK_BAD_L` starts at $B000.)

**The codes: the tune's position logic** (`skind`, `skind.asm`: the show
bank's and SPKBK's; the signals' Task 15,
`signals.txt`'s rows 20-29, the design's G4-G6). Each frame that ends a
note or a gap, `skind` works out the kind X at Y's position (bits 1-5:
each note and each pause is a position) from the results alone (the
store, and with the RAM passed stage A's `R_ROMBAD` and rows at
$0400): no count is kept anywhere. A fault's code: positions 0-2 doom
(`T_DM1`-`T_DM3`); for a chip (`skr`) the marker, `T_MK1` and
`T_MK1+1` (two blips at 780 Hz, the charge's last pitch but kinds of
their own); the long beeps (where: `SKLONG` for a bank, its number 1-3;
`SXLONG` for a chip, the OS 1, the PIA 4, POKEY 6, ANTIC and GTIA 7);
the short ones (what: `sk_k`, X the bank's lowest bad bit + 1; `sk_kr`,
X the chip's count: the OS chip's part, GTIA 2, the others 1); the
closer (`T_END`); three pauses (`sk_pa`: the first speaks the fault,
with no RAM anywhere the ROM phase comes in their place). Bank 1 with no
RAM (its mask $FF) is `sk1n`: its one long beep, then the closer. **The gaps
are kinds, not positions:** a count's last beep is a kind whose quiet is
1.4 s (`T_ALONG7`, `T_BSHORT7`, `T_RLONG7`, `T_RSHORT7`: between where
and what, before the closer, G6), the fourth with more after it a kind
whose quiet is 0.6 s (`T_BSHORT3`, `T_RLONG3`: in fours, G5); every
other beep its element's 0.2 s. So a count of 8 is 8 positions, and the
longest code (bank 3 D7, or GTIA: 3 + 2 + 7 + 2 + 1 + 3) is 18 of the 31
(`mksignals.py --positions` prints it; the build stops past 31). The
fourth is found from the position: a RAM bit's count is 8 at most, so
only its fourth beep can end a four with more after it (`cmp #3`, `cpx
#5`), and a chip's long count is a constant (`SXLONG 7` tests the
fourth only where `n` is over 4); a chip's short count is 4 at most (no
four to end). An OS chip's part: 1 when row 9's line, stage A's, says
`OS XL/XE` (its fourth character), else the 400/800's first slot whose
`R_IDS` is `OSREPL` or more (unknown, not there, unstable or a
replacement: 2 $D800, 3 $E000, 4 $F000); `OSREPL` is `romtab.asm`'s
`ROM_REPL`, which neither bank assembles (`deadtest.py --static`'s
`static_os_part` checks it agrees in both). `skr` works out the
position past doom and the marker once, keeps it in X while A finds the
chip, then gives X the short count. The tables have 22 kinds (`T_KINDS`;
mksignals.py's `DEAD`: v0.16's 14, `DEAD_STD`, then the marker's and the
gap kinds, `ELEMENT/GAP`); the speaker plays every kind with a speaker
pitch (`SG_SPKK`), the marker at its own tone block, `sq_t40`. v0.16's
codes are kept under `V16_CHIP` (no marker, the OS three short for any
part, GTIA ANTIC's code: `SG_CHIPCODES_V16`), `V16_GROUP` (every count
straight, no last or fourth kind: `SG_GROUPING_V16`; the file's `g3` and
`g7` are 0.2 s then) and `V16_NORAM` (bank 1 with no RAM through bank 1's
bits, as D0: `SG_BANK1NORAM_V16`); the 8K standalone takes all three
(`SG_STD_*`, mksignals.py's `STANDALONE`: an `.error` if not) and its
image is byte-identical (763fc278...).

**A pass** (the cartridge): the charge with the results up (1.0 s),
"dead test pass" spoken with the screen off (1.2 s; espeak's 1.3 s),
then the hold (`spdone`, `ph_t`): the results again for 12.7 s, so the
next round starts 14.9 s after they first showed (Mike, 2026-11-27:
"hold the dead test pass 15s total", 15.0 s with espeak's words; 13.7 s
of it on the screen; held so in every round, his answer 4 of
2026-11-27): at 20.04 s from power-on in the simulator, 21.36 s on an
XL/XE, since the flow-first plan's Task 16's 16 reads a chip in stage A
(`SA16`, `SA16XL` later: the show bank from 5.08 s and 6.40 s); 17.35 s
and 18.09 s before (17.44 s and 18.19 s with espeak's words; until the
flow-first plan's Task 2 that was the hand-over's time; 17.45 s and 18.20 s before
FX8's order, a frame later;
17.19 s and 17.70 s before stage A's second reads, FX7; 16.87 s before
the serial console, whose nine lines go out first, 0.35 s; 4.17 s with
no hold, 9.18 s with the 6 s one of a commit before). The hold is
`PASSN` (4) parts of `T_PASSH` on POKEY's voices 3+4 at 15 kHz (one
count is 4.17 s at most), Y's positions 16 to 19 (bit 5 set: `sdone`
tells them from the tune's end; `ph_n` compares the position alone,
Y bit 7 being `tick`'s); each part ends with its frame, so `T_PASSH` is
set by measuring. A pass reads the keys as a fault does (`tick`): a
fresh press goes on (`handover`), any time the results are up; nothing
else does. `deadtest.py`'s `shown()` (in `show-pass`) adds up the time
the playfield is on from the show bank's start to the next round's (its
`end`, `DEADBK`), and checks the whole span; `stagea-time`, `-xl` time
stage A by the console bank's switch in (2.10 s, 2.94 s). The
standalone's pass stays on its screen for good (no keys, no hold, no
round).

**The round** (the cartridge; the flow-first plan's Task 2, the tree's
"Phase 1: the loop for every case"; Mike: "pia a1 0/1 at 30 goes
undetected ... This is why a looping burnin is needed"). The dead test
loops: `DEADBK`'s phase with Y = 0 is `round` (`main.asm`: the cold
start's code, every chip set as at power-on, no OS ROM routine, then
stage B), and every round's end goes there with `ldx #DEADBK` / `ldy #0`
/ `jmp XBANK`: a pass's hold's last part (`ph_n`), a fault's ~2 s quiet
(`rsnd`'s `rn_e`), the speaker's code (SPKBK's `spk_end`) and the ROM
phase's last turn or SELECT in a turn (`RIDEND`). So every round runs the
RAM test (stage B), stage A where a page passed (its OS CRC32s and the
chips: the tree's F3, its CRC screen kept), the console bank's lines and
the show (or SPKBK, POKEY out), with nothing kept from the round before:
a fault that starts late is caught on a later round (`loop-late-b2`, a
RAM bit wrong from 30 s, `sim.py --flaky BANK:BIT:P:FROM`; `loop-late-a0`,
the PIA's A0 at 0 from 30 s), and a good machine loops until a fresh
press (`loop-good`, `go-pass-key`). Y bit 7 (a release seen) starts clear
each round, so a key held across rounds goes on only once let go and
pressed again. A round, `DEADBK` to `DEADBK` in the simulator: a pass
20.04 s (XL3 21.36 s), bank 2 D4 20.32 s (21.66 s), POKEY out 55.15 s
(62.71 s: `deadtest.py`'s `OUT800`, `OUTXL`), no RAM 49.48 s (55.65 s),
measured since the flow-first plan's Task 16
(`.superpowers/results/task16/f1/roundlen.txt`; every round with the RAM
good is `SA16`, `SA16XL` longer, its stage A's 16 reads a chip; before:
17.35, 18.09, 17.70 and 18.45 s; with Kokoro's words, espeak's made them
17.44, 18.19, 17.84 and 18.57 s, no RAM 49.69 s and 55.82 s; POKEY out's
18.13 s and 18.99 s were Task 2's); each with its title screen for the RAM test
(1.26 s) and the screen off for stage A (to 4.73 s, 6.14 s on an XL/XE)
and the console. Every
check that reaches the full diag on a passing machine now presses a key
in the first round's hold, `GO8M` (`carttest.py`: `3F` at `T_GO` 17.34 s
for 0.1 s, the old hand-over less 0.1 s, with Kokoro's words the hold's
last frame on a 400/800 until the flow-first plan's Task 16, since then
2.7 s inside the hold, 7.28-20.04 s, 8.60-21.36 s on an XL/XE; the
hand-over at 17.35 s, and
the suite, its key still down for its first 0.1 s, 0.2-0.3 s slower to
its summary, so its times are about 0.1 s later than before on a 400/800
and 0.55 s sooner on an XL/XE; the checks that pressed at 20 s in a
fault's round press at `T_GO` too, as 20 s now falls in the next round's
RAM test, where nothing is read), and
`sim.py --auto` leaves a screen with `DEAD TEST -- PASS` alone (C14). A
burn-in of the suite (its tests looping, a PIA check per test) is later
work. The cost in room: the show bank 1,643 -> 1,723 bytes free (`tick`'s
and row 22's `ISFAULT`s and `rsnd`'s PACTL copy out, `ph_n`'s mask and
jump in), the first dead bank 2,698 -> 2,691, SPKBK 5,119 (the same
size), a turn's display bank 3,448 -> 3,496 (row 22's `ISFAULT` out).

**The breadcrumbs** (the flow-first plan's Task 3; Mike: "It could change
the screen color for each test then if it gets stuck we know where
better"). Each test paints the border with its part's crumb as it starts,
`lda #CRUMB_<PART>` / `sta COLBK` (two instructions, no RAM: the
registers-only code's rule), and the result's status colour or the code's
flashes take the border back: so a machine that stops shows in which test.
The crumbs are `signals.txt`'s part rows (below: [The signals
file](#the-signals-file)), `build/signals.asm`'s `CRUMB_<PART>`, which
`main.asm` includes in every dead bank (`kinds.asm` no longer does), the
read banks (`mkrread.py`'s sources) and the speech bank too. Where, today
(Task 6 put the PIA's probe first; Tasks 9 and 14 change the order
again: the PIA's verdict last, the stuck sample):
- the PIA's probe: `main.asm`'s `round`, before `P_PIAF`, every round
  (the flow-first plan's Task 6: the PIA first);
- stage B (RAM): `round`'s `rd_set` (the PIA proved), just before `jmp
  stageb`, and `sbns` (not proved), every round;
- stage A: `rmach` (OS: the machine test, then the chips'
  reads; not with the PIA bad, `onchk`), `chips` (ANTIC), `ch_g` (GTIA),
  before `P_POKEY0` (POKEY);
- the show bank: `show`, before its probes (POKEY); a fault's phrase's
  start, `spkf` (POKEY: the words); `spdone` puts the status back (green
  or red) when the words are over. Not the pass's phrase, `ST_PASS`
  (ruling F9, from Mike's friendly-signals rule: nothing on a good
  machine may look like a fault, and POKEY's crumb, $44, is next to the
  fault red, $34; it showed 1-2 s each passing round until the
  flow-first plan's Task 4): the border stays the pass's green through
  "dead test pass" (`pass-nocrumb`, `-xl`: no POKEY crumb from the
  charge's green to the next round's RAM crumb);
- the ROM phase: `RIDGO` (`romid/common.asm`: the machine test, OS), each
  ROM turn's first bank (`logic.asm`'s `RGCHK`, OS), a phrase's start
  (`rd_n`, POKEY); `rs_nc` puts the status back, red (the ROM phase runs
  only with no RAM), whenever a line shows (first, and in its hold).
Not SPKBK: it starts no test of its own (the hand-over's PIA gate, `P_PIAF`
since Task 6, paints none: `static_handover` pins its first instruction,
and Task 8 takes the gate out). Not the 8K standalone (no room in its one 8K image). A good
round's border (measured, a 48K 400/800): black, RAM's crumb for the RAM
test (1.29 s), the PIA's, the OS's (0.68 s), ANTIC's, GTIA's, POKEY's (into
the console bank's lines), the probes' POKEY, then the charge's green, and
green through the pass's words (F9); with
no RAM each line's crumb lasts its check (0.02-0.17 s) and the words' a
phrase (0.9-1.8 s), red between. A round with a good RAM page is a frame
longer (stage A's frame waits: a pass 17.45 s), the no-RAM round as
before (49.69 s). The
suite (`defs.asm`'s `CRUMB PART`, where the image has room; `NOCRUMB` keeps
v0.16's yellow: only the boot disk's ROM piece, 3 bytes free; `build.py`'s
`crumb_report` prints which): its RAM test (`tape1/main.asm`'s `ramtest`,
and `stage2.asm`'s entry, whose yellow became the crumb), test 1's reads
(`t_rom.asm`'s `tr_rd`, OS: the crumb lasts to test 1's result, the
cartridge's count of its banks included) and the cartridge's chip probes
(`chipchk.asm`: ANTIC, GTIA, POKEY, PIA). The checks: `crumb-order` (a good
round's crumbs in order), `crumb-order-noram` (the no-RAM round's: the RAM
test, the probes, the machine test and the OS turns, then each chip's
turn), `crumb-stop-ram` (`sim.py --cpustop @SBBEG`: the CPU stopped at stage
B's first instruction, a hang there, and the border's last write is RAM's
crumb) and `crumb-suite` (the cartridge's suite: RAM, ANTIC, GTIA, POKEY, PIA,
then the OS), each with its XL/XE twin; `deadtest.py`'s `crumbs` (the crumbs
in that order among the border's writes) and `last_colbk`. `--static` (and
the build) checks that no crumb is a status colour (`mksignals.py`'s
`STATUS`: green $C8, yellow $1C, red $34, orange $28, purple $56) and that
no two parts share one. Since the flow-first plan's Task 14 the round's
sample of the held inputs paints POKEY's and GTIA's crumbs between the
PIA's and RAM's (`crumb-order*` take them). The cost: the show bank 1,723 -> 1,683 bytes free,
the first dead bank 2,691 -> 2,686, stage A's banks 310 -> 285 (its RAM code
4,318 bytes of $1700), the chip turns' display banks 12-16 less, OD8's 47
less (`main.asm` now starts a title row, `scr`, that would cross a 4K
boundary at it, as OD8's did by 4 bytes); in the suite 5 bytes a crumb
site (stage 2's entry none: its yellow's immediate changed), so the
cartridge's bank 0 has 201 bytes before its font, bank 1 1,001 free,
`diag-8k-02-rom` 18.

**The keys** (Mike's going-on rules, every dead test): on a fault, and on
the cartridge on a pass too (it loops: `tick`), `ANYKEY`
(`framemac.asm`: a keyboard key, SKSTAT bit 2; START, CONSOL bit 0; fire,
TRIG0) goes on, `handover`, only when `RAMOK` (bank 1, zero page and the
stack good: S 0, read from the CPU, not the PIA: the flow-first plan's
Task 4) and only once every one
of them was seen up since the round's results began (Y bit 7). SELECT/down and
OPTION/up keep their jobs (the tune again; the screen off while held) and
never go on. The keys row (`frame.asm`) shows `DT_KEYS` (`ANY KEY=GO ON`)
with `RAMOK`, else (the cartridge) `DT_KEYS_NORAM` with no RAM anywhere
(S, DDRB and DDRA all $FF: every bank's row `NO RAM`) and `DT_KEYS_B1`
(`NO GO (BANK 1) ...`) with RAM somewhere (the specific-diagnoses plan's
Task D4: see "Row 22 with bank 1 bad"); on the cartridge on a pass too
(call C14: a pass has `RAMOK` and no PIA BAD), on the standalone on a
fault only (its bytes as they were). The standalone has no hand-over.
(`ANYKEY` was the standalone's alone from the flow-first plan's Task 13
and went with the three-ways plan's Task 6: the cartridge's banks read
each input only after its chip answers, below, and the standalone's
`tick` now does too; its row says `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`.)

**Each input read only after its chip answers** (the flow-first plan's
Task 13; p1's 6a-6c; d3's Task 7 superseded). Before it `tick`, the
speaker's `spk_k`, a turn's `rdisp` and the plain show's `PS_KEYS` read
SKSTAT, CONSOL, TRIG0 and port A with no probe: GTIA out on a random bus
went on by itself (audit #5) and with no RAM restarted the code every
frame on SELECT's noise (the known gaps `wd-nogtia-words`, `-xe`: cured);
a PIA whose A1 let go mid-round gave port A as PACTL, up and down held
(review I2: the screen off, the code restarting every frame). Now the
groups (`framemac.asm`), each read only after its probe passed at that
frame or that look:
- **the keyboard** (SKSTAT bit 2): `P_POKEYQ` (call C5), with `P_TIMER2`
  in the speaker's `spk_k`, or a kernel show's heartbeat (`KBEAT`, timer
  2's in the show bank, timer 4's in a turn) where the timers run the
  frames. `P_POKEYQ hb_m,1`'s second argument keeps IRQEN (the heartbeat
  and the count live in its bits 1-2; no dead-test code sets bits 4-7). In
  a kernel show a failing `P_POKEYQ` is POKEY lost: the show bank's round
  again from the console bank (`hb_m`), a turn's plain show (`rs_pl`);
- **the console**: START and fire on either stick (`CONDOWN`: CONSOL bit 0,
  TRIG0, TRIG1), SELECT and OPTION (CONSOL bits 1, 2): `P_GTIA` (probe.asm:
  CONSOL 7, then CONSOL AND 7 reads 0 on 8 reads; CONSOL 0, then nonzero
  within 8 reads; an XL's $FF bus fails the first rule, a bus that reads
  $D0 or $00 the second, a varying one passes about 1 time in 2^24; the
  AHRM pp 158, 436; the MiSTer core's `gtia.vhdl:2081`, `not(CONSOL_IN)
  and not(consol_output_reg)`, which `sim.py` now models always, not only
  under `--cycles`: CONSOL as a port, bit 3 too). It
  keeps C and V, so the callers carry its answer: the frame kernel asks it
  in row 21 (`frame.asm`, one look a frame) and leaves it in V for row
  22's line and for `tick` and `rdisp` after the frame;
- **the sticks**: up = OPTION, down = SELECT, and left or right as the last
  resort (since the three-ways plan's Task 4 right is go on, always, and
  left nothing; SPACE, T and F the keyboard's three, fire nothing:
  [The dead test's readers](#the-dead-tests-readers-three-ways-the-three-ways-plans-task-4)): `P_PIAF` (`tick`'s each frame: failing, `pialost`, the rest of
  the round a bad-PIA round, ruling I-N1; `spk_k`'s each look: `sq_pl`,
  SPKNPBK; `rdisp`'s as before). Never in NOPIABK or SPKNPBK.

A key, START or fire goes on with Y bit 7 (`PRESS`: seen up since, the RAM
passed); none down sets it (`SEENUP`, `tsx`/`bne` as `RAMOK`). SELECT and
OPTION act on a fresh press only: Y bit 6 (the show bank's and SPKBK's,
free since call C2) set when none of them is held, cleared by SELECT's
restart (else a held or stuck SELECT restarted the code for ever: more
call 8, review I13). A turn's `rdisp` had no free Y bit for it (bits 0-5
the line, 6 its go-on fresh bit, 7 the hold): SELECT and OPTION acted as
read there and in the plain show, so a held SELECT ended each round's first
turn at its first frame; since the flow-first plan's Task 14 its bit 6 is
the fresh bit of every input that acts there (below), the plain show's
`PS_KEYS` as before.

**The speaker's round** (`spk_k`, between beeps; SPKBK and SPKNPBK) carries
two modes in Y, because the beeps' own looks (`SPKTONE`, `spk_sil`: START
and stick 1's fire, 17 cycles, with Y bit 7 set) can't probe:
- GTIA answering: bit 7 the go-on bit (SEENUP), bit 6 SELECT's and
  OPTION's; a go-on input held with bit 7 clear takes bit 6 out too;
- GTIA failing: bit 7 out (the beeps' looks read nothing), and bit 6 the
  fresh bit of every input left: a key where the keyboard is trusted, else
  the last resort, a stick left or right (`bit sp_dl` sets V for it: the
  keyboard and the console both untrusted, POKEY there with its timer 2
  dead, say), goes on with bit 6 and `RAMOK`. The rule above makes bit 6
  set with bit 7 clear mean nothing was held at the last look, so the
  change of mode keeps it right. With POKEY out (`sq_kb`, Mike's ruling
  F14-2, which revised F14's "nothing read", the POKEY-out design's D9)
  the keyboard is never read (C 0) and a stick's left or right goes on
  whatever GTIA says (V 1: the last resort's own way, with no keyboard the
  stick stands in for it), START and fire as above, with bank 1 proved;
  with it not proved nothing is read (`sq_ko`, F14's loop).
A GTIA that dies between two of `spk_k`'s looks (bit 7 set at the last)
reads the bus at the beeps' own looks, a 400/800's START down every time
and a varying bus's 3 times in 4: before the fix round of Task 13's
review (I3) such a look went straight to `handover`, and the round went on
by itself (`--pokeyt4dead --nogtiaat 9`: at 9.01 s, every BUS800 seed and
the fixed bus; an XL's $FF reads START up). Now a look that reads START or
fire down jumps to `spk_k`'s look at once (`SPKTONE`'s to `spk_nd`, the
border back first; `spk_sil`'s to `sq_kn`, from a gap or a pause alike):
the note or gap cut short, `P_GTIA` asked, failing takes bit 7 out (the
next position: the code plays on, one beep shorter), answering goes on by
`CONDOWN` and `PRESS` as before (a real press about 1 ms later). The
looks keep their 17 cycles and their bytes (a jump's target, no room
taken). Checks `in-spk-gtia-late*` (BUS800 seeds 1-6, a 400/800's fixed
bus, XE3, XL3 a cover, and SPKNPBK's `-np`, `-np-800`): no hand-over and
the speaker bank's stay as a round whose code plays through (12.4-13.2 s;
SPKNPBK 15.3-16.2 s), which also catches a `spk_k` that kept bit 7 with
GTIA failing (every later beep cut at its first look: the stay ends near
9.1 s).

**Row 22 by the groups** (C18; in the show bank and NOPIABK replaced by
the three ways' rows 22 and 23, the same whichever group is dropped:
[The dead test's readers](#the-dead-tests-readers-three-ways-the-three-ways-plans-task-4); a turn's as here until Task 5): with the RAM passed `DT_KEYS` (`ANY
KEY=GO ON ...`) with GTIA's port answering, else `DT_KEYS_KEY` (`KEY=GO
ON  SELECT=TONES  OPTION=FLASH`: in the bad-PIA round's banks the sticks
aren't read, but with GTIA out there is no picture). The keyboard is
trusted wherever the kernel runs (a failing probe takes the round
elsewhere), so `START=GO ON` was the results page's alone (`conbank.asm`'s
`KEYPICK`, untouched: ruling T11-2) until the flow-first plan's Task 14:
the kernel's too, `DT_KEYS_START`, with a key held at the round's start
(below). The last resort's line, `STICK LEFT
OR RIGHT=GO ON`, has no screen: its round is the speaker's, whose screens
have no keys row but the results page, and with GTIA out no picture shows
(the guide says "plug a joystick in").

**START or fire between a phrase's words** (Task 12's review M4): the
show bank's `spk_n` reads them behind `P_GTIA` where PACTL bit 1 says START
was let go since the round began (spkf's flag: a fresh press, the RAM
passed): one down ends the phrase as a key's stop does (node 1: `spdone`
goes on). NOPIABK keeps no such flag (F5): there they wait for the
phrase's end. The turns' phrases go to the speech bank before it: as
before.

**`--static`'s `static_inputs`**: every dead bank but the standalone walked
from its entries along every path with what is known there (`K`, `G`, `P`:
each probe's ok way adds it, its fail and sel ways take it away, `FRAME`
and `SPK_K` forget all; V, C and Z where a set, a clear, a `BIT` of a known
byte or a load gives them, so a branch on a carried answer, or an
always-taken one, keeps only its own paths): each read of SKSTAT, CONSOL,
TRIG0-1 or port A ($D300 read as DDRA, the store, is no port A) needs its
fact on every path, but C7's look (a key without SHIFT: its own probe),
LIVE's console digit (shown, never acted on) and the beeps' looks (behind
Y bit 7, which the walk checks only G sets in SPKBK and SPKNPBK; and their
down way, the `JMP` after the look's `BCS`, marks the path `L`, which only
a `P_GTIA` asked since, its ok or its fail way, takes away: `L` at
`HANDOVER` fails, the review's I3, RED on 95efcdf in SPKBK and SPKNPBK).
And `GOON` (a turn's go-on: `LDY #SN_GO`, `LDX #CONBK`, `JMP`) is reached
on no path whose last input read is CONSOL or port A (SELECT, OPTION, the
sticks; a SKSTAT, TRIG0 or TRIG1 read, the go-on groups', `CONDOWN`'s
last, ends it): Task 14's review I1, RED on 86fa147 in the 11 display
banks (12 `GOON`s walked, the speech bank's `rv_on` too).
`static_ybit6`: bit 6 set, tested and cleared only in `tick` and `spk_k`.

**Room** (the bank moves: ruling T11-5 for the show bank, T11-2 for SPKBK;
banks are free): `spkf` and `spk_c` (`spkf.asm`) and the show bank's
round-start probes (`P_POKEY0`, `P_TIMER`, `P_TIMER2`: A `SPK_SHOW`, back
with `SPK_TUNE`) moved to SPKBK2, and SPKBK's first-pause voice look (A
`SPK_P1`; back with `SPK_NV` or `SPK_NVO`, `main.asm`'s phase with Y not 0)
too; the speech tables' `st_*` only where `spkf` is (`build.py`'s
speech_asm: `.if .def spkf`), `nword`/`nwidx` only where `spk_n` is; the
plain banks seven, not six (`PS_KEYS`'s twelve `P_GTIA`s: `OD8`+`OE0`,
`OF0`+`ANT`+`GTI`+`PIA`, `POK`), their hold and POKEY-out ways after
`dtop`. Bytes free, before -> after: the show bank 332 -> 483 (floor 300),
the XL/XE display banks 754 -> 634 (floor 600, ruling T12-1), SPKBK 1,040
-> 1,030 (floor 1K), NOPIABK 1,730 -> 1,606, SPKNPBK 1,805 -> 1,694, SPKBK2
7,302 -> 6,473 (the build's own line: `$BF00` less the bank's end, the
speech tables `st_*` after `s2_end` included); 12 banks free (was 13).

**Inputs held at the round's start: shown, dropped, never a block** (the
flow-first plan's Task 14, F4; calls C8, C5; re-review R8). Before it a
key, START or fire held from power-on kept Y bit 7 (`SEENUP`: every
trusted go-on input up) from ever being set, so no other press went on;
a stick held kept the fresh bit 6 out, so CONSOL's SELECT and OPTION never
acted; and with no RAM a SELECT held ended each round's first turn at its
first frame (`rdisp` read it as read), the other turns never shown. Now:
- **The round's sample** (`main.asm`'s `rd_in`, each round, before the
  RAM test): each group only where its chip answers, by the probes the
  readers ask (registers only): stick 1 (port A's bits 0-3, PACTL $3C)
  right after the round's `P_PIAF` passed, kept in Y with bit 7 (the PIA
  proved: then stage B; else `sbns`); then `P_POKEYOUT` (out: the keyboard
  not read, Mike's ruling F14-2; before it, F14, nothing more read), the
  keyboard (SKSTAT bit 2) after `P_POKEYQ` and `P_TIMER2`, START and fire
  (CONSOL bit 0, TRIG0, TRIG1) after `P_GTIA`, POKEY out or not. Each probe paints its crumb (PIA, POKEY, GTIA, then
  RAM's). One held: **the friendly warning** (`pw_go`; `signals.txt`'s row
  9, its dead-test shape; Mike's friendly signal: orange, the pews, never
  red or the buzz): three shots, each a glide down AUDF 16 to 127 (1.9 kHz
  to 250 Hz, the suite's start test's, `insamp.asm`, as v0.16's `stuck.asm`'s) on POKEY's voice 1 (a pure tone,
  volume 10) and, at about its pitch, the console speaker (a period a step:
  a half of 27 CPU cycles a count against AUDF n's 28(n + 1)), the border
  `SG_ORANGE` ($28, `mksignals.py` from the file's orange); the steps one,
  two and three AUDF a period (0.24, 0.12, 0.08 s: each quicker), each with
  0.1 s quiet, the border dark ($A0, as `insamp.asm`'s); about 0.75 s, counted
  (S the pitch, free until stage B or `sbns` sets it: `static_deadbk`
  names its two `TXS`, before `SBBEG`). Nothing is kept: no RAM yet.
- **Stage A's sample** (`spkbank2.asm`'s `s2_hd`, a bank move: stage A's
  banks have 71 bytes, under their 100 floor): stage A's RAM code with bank
  1 proved ends at its bank-1 build's `sa_ret` with A `SPK_HELD` (`$48`,
  `framemac.asm`'s; `stagea.asm` writes the same value and `static_spkbk2`
  holds the two together), Y 0, SPKBK2 then SHOW0 (from `$4000` and
  `$8000` stage A goes to SHOW0 as before: no bank 1, nothing goes on).
  There: stick 1 after `P_PIAF` asked again (not in a bad-PIA round:
  `R_ROMBAD` bit 4, F5; failing now, the rest of the round NOPIABK's, ruling
  I-N1: `R_STUCK` bit 7 meanwhile, cleared before the bank switch); POKEY
  by stage A's own finding (`R_POKPARTS` bit 0, not there: no key read,
  F14-2; before it, F14, nothing; bit 3, timer 2 dead: the keyboard
  untrusted, else `P_POKEYQ`); START and fire after `P_GTIA`. Kept in **`R_STUCK`** (`$0400+$42D`, `ramcode.asm`'s
  map: bit 0 START, 1 FIRE, 2 KEY, 3 STICK, and since the three-ways plan's
  Task 2b bit 4 STICK2, port 2's, with `INSTAT` beside it: [The input
  status](#the-input-status-instat-the-three-ways-plans-task-2b);
  `STK_CON` the console's two, since the fix wave its three keys, bits 0,
  5 and 6, fire named only; since its Task 4 held is down at two looks
  1.1 s apart and `R_STKM` is the sticks' mask: [The dead test's
  readers](#the-dead-tests-readers-three-ways-the-three-ways-plans-task-4)),
  and with one held row 13 (stage A's line 4, `R_LINES+160`, the live input
  row) is `HELD:` and the names (C18: `HELD: START FIRE KEY STK1 STK2`, those
  held; the pieces `s_hd`, each its bit, after `s2_end`), so the screen, the
  serial console (`CONROWS`) and the results page (`conbank.asm`'s list of
  stage A's rows) all say it.
- **The readers**, each behind `RAMOK` (S 0: `R_STUCK` is written every
  round bank 1 is proved): the frame kernel's row 21 (`frame.asm`, the show
  bank and NOPIABK) clears V where START or fire is held (the console's
  group out, as GTIA's port failing: a key goes on, the sticks give SELECT
  and OPTION; row 22 `DT_KEYS_KEY`), and row 22 says `DT_KEYS_START`
  (`START=GO ON  SELECT=TONES  OPTION=FLASH`, C18's line for the keyboard
  untrusted) where a key is held; NOPIABK with GTIA's port failing (or the
  console held) says `DT_KEYS_KEYNP` (`KEY=GO ON` alone: it reads no stick;
  Task 13's review M2). `tick` reads no key where one is held and no stick
  where stick 1 is (CONSOL's SELECT and OPTION fresh again). `LIVE` leaves
  row 13 while `R_STUCK` isn't 0 (bank 1's page: it writes its digits over
  the line). `spk_n`'s START-or-fire look between words (M4) and `spdone`'s
  "a key stopped the word: on" (`sd_ff`) skip the held groups (a held key
  stops every word, C7: that is no press). `spk_k` (SPKBK, SPKNPBK): a key
  held, the keyboard untrusted (C clear); START or fire held, `sq_ku` (as
  GTIA failing: bit 7 out, the key by its fresh bit, or with the keyboard
  untrusted too the last resort); stick 1 held, port A not read (no last
  resort either). A turn's `rdisp`: Y bit 6 is now the fresh bit of every
  input that acts there, set on a frame with nothing held: SELECT, OPTION,
  and with bank 1 proved a key, START or fire but the held groups; one down
  with it set acts (SELECT the round again, OPTION the screen off while
  held, a go-on input `GOON`), one down with it clear does nothing. With no
  RAM nothing goes on, so a SELECT held from the start never ends a turn
  (`in-stuck-select-noram`: RED on BASE, the PIA's line never shown).
  Which one acts is the read that found it, in A (the sticks' bits, or one
  CONSOL read's: SELECT bit 1, OPTION bit 2), and `GOON` stands on the
  key's and `CONDOWN`'s own way alone: the task's first build read CONSOL
  again to tell SELECT from OPTION and went on when that read found
  neither, so a SELECT contact bouncing, or a line let go between the
  reads, started the suite (its review's I1; `in-bounce-select`,
  `static_inputs`). (That build also lost the sticks to `TSX`, X = S = 0
  read as the stick's down: `in-stuck-np-key` caught it; nothing after the
  `TSX` needs X now.)
- **The bank move for SPKBK** (its 1K floor, ruling T11-2: 1,030 bytes,
  the drops and Task 13's review 2 m2 needed 38): SPKBK's round-start
  screen choice asked `P_POKEYOUT` (`sq_np`); SPKBK2 now asks it as it
  enters SPKBK (`s2_spk`, `s2_nvo`: the two ways to `sq_scr`) and hands the
  answer in V (set: out; `bit s2_jv`, the `JMP` at $A003, $4C); nothing from
  the bank switch to `sq_np`'s `BVS` changes V (`static_spkbk2` walks
  SPKBK's `PHASE`, `SPK_LOOP` to `SQ_NP` and `SQ_P3`). SPKNPBK keeps its own
  probe. And m2: a POKEY lost at `spk_k`'s look (`P_POKEYOUT`'s out way,
  `sq_kb`) takes bit 7 out too, so a START held then no longer cuts every
  later beep.

What is bounded, not closed: `R_STUCK` exists only with bank 1 proved (bank
1 bad: the warning, no `HELD:` row; nothing goes on anyway). The two
samples are about 2 s apart (the round's before the RAM test, stage A's
after it): an input pressed in between is taken as held for that round (no
warning), and one let go in between warns but isn't dropped. A key held
stops every word (C7): no words while it is held. With no RAM in the
speaker's round a held go-on input still keeps bit 6 out (the mode switch
needs it: Task 13's review M3), so SELECT and OPTION wait while it is held;
the plain show (`PS_KEYS`) still takes SELECT and OPTION as read (no Y bit
free there). The results page's row 22 (`conbank.asm`'s `KEYPICK`) doesn't
follow `R_STUCK` (the console bank stays untouched, ruling T11-2). With every
go-on group held or untrusted the round goes on by itself at its end (Task
15's F1, below). With
POKEY's timer 2 dead the round's sample reads no key (C5) and its warning
still comes for START, fire or the stick.

Room (bytes free, before -> after; FONTAT less the code's end): the first
dead bank 1,607 -> 1,048 (floor 1K: the sample's probes, `P_POKEYOUT` the
most, and the warning), the show bank 483 -> 363 (floor 300), NOPIABK 1,606
-> 1,438, SPKBK 1,030 -> 1,252 (floor 1K: the move), SPKNPBK 1,694 -> 1,657,
SPKBK2 6,473 -> 5,765 (the build's own line), stage A's bank-1 build 71 ->
69 (`sa_ret`'s `LDA #`; the other two 71), the display banks' `rdisp` 21
bytes more, 6 after the fix round's one CONSOL read (by this measure, the
screen's alignment in steps: OD8 2,555 -> 2,531 -> 2,547, OE0 and OF0
1,349 -> 1,309 -> 1,349, ANT 3,044 -> 3,020 -> 3,036, GTI 2,819 -> 2,779
-> 2,819, POK 2,032, PIA 2,409 -> 2,369; the XL/XE four 634, a 4K-boundary
fill before their lines taking it: T12-1's 600 floor); 12 banks free, as
before.

**Going on by itself: the next round's door** (the flow-first plan's Task
15; Mike's F1, the coordinator's F6; the POKEY-out design's line for it:
neither applies with POKEY out, F14). Before it a round with no go-on
input left (every one held, or gone with its chip), or with GTIA out and
no picture to say what to press, came round for ever. Now:
- **One place.** Every way to the next round is a jump to the first dead
  bank's phase with Y 0 (the show bank's `ph_n` and `rn_e`, SPKBK2's
  `sq_rd`, the turns' `RIDEND`, `hb_m`, `ho_out` until F14-2, `spk_n`'s refused
  `SN_GO`), and nothing between stage B and there moves S. So the door is
  `main.asm`'s `phase` in that bank: Y 0 and S 0 (the round that just ended
  proved bank 1: `RAMOK`'s rule, R31), the screen off (`sty DMACTL`), then
  the speaker's second bank with A `SPK_DOOR` (`$35`, `framemac.asm`'s;
  `main.asm` writes the same value, `static_spkbk2` holds the two and the
  door's bytes); bank 1 not proved, or Y 1 (the door's answer), `round`.
  A bank move: the first dead bank has its 1K floor, and the answer needs
  five probes. Nothing of the round is lost at the door: stage A's page
  (`R_STUCK`, `R_ROMBAD`, `R_PLAYS`) and the PIA's store are as the round
  left them (`round` itself clears the chips and sets the PIA up only
  after it).
- **The answer** (`spkbank2.asm`'s `s2_dr`). No input is read there: only
  the probes (Task 13's rule) and `R_STUCK`, the groups the round's own
  readers dropped. `P_POKEYOUT` first: out, the round, always (F14: nothing
  goes on by itself; since Mike's ruling F14-2 a press does, between the
  speaker's code's beeps, `spk_k`'s `sq_kb`; since ruling FR-3 POKEY out
  is asked at the keyboard's place and F1 applies with no way left: the
  fix wave). Then
  the go-on groups the round had: the keyboard (not `STK_KEY`, and
  `P_POKEYQ` and `P_TIMER2` passing now: C5), the console (`P_GTIA` passing
  now, not `STK_CON`), and the last resort, a stick left or right (since
  the three-ways plan's Task 4 a stick's right, in every round, with the
  PIA good and a stick not held, `R_STKM`; bit 6 gone: [The dead test's readers](#the-dead-tests-readers-three-ways-the-three-ways-plans-task-4)), which
  only the speaker's round reads (`R_ROMBAD` bit 6, set by SPKBK's
  `spk_loop` alone, with its FX1 bit 3: `ora #$48`, no byte more), with
  the PIA good and not `STK_STICK`. Not bit 3 (Task 15's review I1): stage
  A sets it for any POKEY part bad (RANDOM stuck, timer 1 dead), whose
  round is the show bank's, which reads no stick; with START and a key held
  there the door counted a last resort nobody read, and the run came round
  for ever under `NO KEYS: IT GOES ON BY ITSELF` (with GTIA out and a key
  held, three plays for F1's one). "The PIA good" is: not a bad-PIA
  round (`R_ROMBAD` bit 4, stage A's, or bit 5, the mark) and `P_PIAF`
  passing now (Y bit 7; Y bit 0: the keyboard or the last resort left).
  - The console there: the round. Held, with the keyboard or the last
    resort left: the round.
  - **F1**: none left: on, after the one play (a pass's hold alike).
  - **F6**: `P_GTIA` failing with the keyboard or the last resort left:
    `inc R_PLAYS`; 3: on; else the code again.
- **On** is the hand-over of a bank that has one (ruling R52): the show
  bank's phase with Y `SN_GO`, or in a bad-PIA round NOPIABK's: `spk_n`'s
  "go on" entry (Task 9's `GOON` node), which asks `RAMOK` again and then
  POKEY's gate. No new entry in either bank.
- **The code again** is the round from its results on, with no RAM test
  between (the count is in RAM, and the RAM test rewrites it): the console
  bank's routing (SHOW0, Y 0, as `hb_m`'s round again: its probes, the
  show bank or the speaker's round; a fault with a good page sends no
  serial lines there, they go with its words), or in a bad-PIA round
  NOPIABK from its round's start (Y 0, as `pialost`), never the routing
  again: its probe could pass an intermittent PIA, and the show bank would
  read the store a failed probe left at its own $00 or $04 (ruling I-N1).
  For that the mark, `R_ROMBAD` bit 5, is now set on every way into a
  bad-PIA round's start with bank 1 proved: NOPIABK's `show` (12 bytes,
  as its `spk_n`'s) and SPKNPBK's FX1 store (`ora #$28`: no byte more);
  before, only NOPIABK's `spk_n` set it, with a word.
- **`R_PLAYS`** (`$0400+$42E`, `ramcode.asm`'s map; `framemac.asm`): set 0
  by `s2_hd` each round bank 1 is proved (stage A's sample: no byte in
  stage A's banks, which are under their floor), raised and read only at
  `s2_d6`: the plan's named write, behind the door's `RAMOK`
  (`static_spkbk2`).
- **Row 22** (`frame.asm`, the show bank and NOPIABK; `text.txt`'s `KEYS
  NONE`, C18): `NO KEYS: IT GOES ON BY ITSELF` where the kernel's V is
  clear (GTIA's port failing, or START or fire held) and a key is held:
  those two banks read no last resort. The turns' rows and the results
  page (`KEYPICK`) don't have it (the XL/XE display banks are 34 bytes from
  their floor; the console bank untouched, ruling T11-2).
- The PIA-good show bank's `sh_spk` (no caller since Task 13) is under
  `.ifdef NOPIA` now (Task 14's review M3: 7 bytes).

Times (sim.py, this build): every input held with bank 2's D5 stuck, the
hand-over at the first round's end, 16.24 s (XL3 16.97 s); a pass with
START and a key held, 16.94 s; GTIA out, doom.3 at 2.82 s, 21.04 s and
39.26 s, the hand-over at 56.77 s (XL3 57.31 s); in the speaker's round
with timer 4 dead 53.62 s, with timer 2 dead (the last resort left) 54.31
s, and with stick 1 held too, F1, 20.24 s; timer 2 dead with GTIA and the
PIA out (nothing left), the bad-PIA round's end, 60.68 s (XL3 66.17 s);
GTIA and the PIA out with POKEY good, NOPIABK three times, 177.72 s;
POKEY a part bad (`--pokeydead`, the show bank's round) with START and a
key held, 18.56 s (XL3 19.31 s), and with GTIA out and a key held, 20.89
s (both F1's one play: review I1).

Checks (`deadtest.py`): `in-stuck-all`, `-xl`, `-pass`, `in-stuck-key-start`
(rewritten: Task 14 pinned its rounds), `two-t2-alone`, `-xl`,
`in-nogtia-alone`, `-xl` (`plays_then_on(3)`: the hand-over after the third
doom.3 on voice 1), `-t4`, `-t2`, `in-nogtia-t2-stick`, `-alone-nopia`
(`again()`: the door's three answers NOPIABK's): RED on BASE; covers:
`two-none-alone`, `-xl` (the plan's set-up, POKEY out with GTIA and the
PIA: no hand-over, by the POKEY-out design) and `in-nogtia-alone-noram`.
Task 14's review 2 m1: `np-option`, `nr-down`, `nr-up` (covers). `--static`:
`static_spkbk2` (the door's bytes, `SPK_DOOR`, `R_PLAYS`'s three
instructions), `static_show_stores` and `static_spk_guard` (NOPIABK's two
marks, SPKNPBK's `ORA #$28`, SPKBK's `ORA #$48`), `static_pia_writes`
(SPKBK2's third `P_PIAF`).
The review's round (I1, M1-M3): `in-stuck-pokeydead`, `-xl`,
`in-nogtia-pokeydead-key` (RED on 9c3ceba: no hand-over, or three plays);
`pk-t4from-noram-nopia` (NOPIABK's `tk_s` with no RAM: RED on 8d3a816);
`np-glitch-door`, `-spk` (one misread sends the rest of the round to
NOPIABK at its tick, or to SPKNPBK at SPKBK's `spk_k`; GTIA lost or out;
the door's P_PIAF passes, so only the mark, bit 5, makes F6's code again
NOPIABK's: before, `--static` alone held the two marks set on the ways
that speak nothing); `in-nogtia-alone-noram` gained `nodoor` (the door
never asked with bank 1 not proved) and `rounds`. A mutant with both
marks out and the door's RAMOK out (`tsx`, `bne` as three `nop`s) fails
all four, and `--static`.

What is bounded, not closed: the door goes by `R_STUCK`, the round's own
sample: a key held at the round's start and let go since still counts as
gone for that round. A way to the next round that cuts a play short (a
heartbeat miss in NOPIABK, SELECT in a bad-PIA round's line) passes the
door too: with no input left it goes on there, with GTIA out it counts a
play. A pass whose GTIA port stops answering during its hold shows its
results three times before it goes on (F6 asks the probe, not the
verdict). `--gtiadead` (GTIA's chip test failing, its console port
answering) is no F6: START still goes on. **No automatic way out of**
`pk-t4from-noram`, `-xl` (timer 4 dying in the middle of a count with
bank 1 not proved): ruling T11-4 gave it to this task as "a stateless
bound", and none exists: the look comes once a frame, a bound needs a
count of frames or a second long timer; with bank 1 not proved there is
no RAM, A and X are the kernel's each frame, Y's free bit 7 is one bit and
S is bank 1's mask; POKEY's only spare timer while a note sounds is 8 bits
(16 ms at most: voice 1 takes timer 1, the heartbeat timer 2, the count
timers 3+4; a second 16-bit count needs both pairs and leaves no voice);
and a count kept in a chip's latch is flow state in a chip under test
(the plan's constraint; the PIA's port A reads its pins, port B is the
XL's memory controller).

**The way out by hand** (fix round 1, the coordinator's ruling T15-1: a
fault is never a dead end, and a manual out is the only one F5 allows).
With bank 1 not proved (S not 0) SELECT, or stick 1 down, in the tune is
the next round, not the code alone: `show.asm`'s `tk_s` begins `tsx`, `bne
rn_e` (the show bank and NOPIABK, the same source), and `rn_e` is the
round's own end (DEADBK's phase with Y 0, where the door, S not 0, goes
straight to `round`). `round` clears POKEY, so the stuck voice stops; the
RAM is tested again; the round's `P_TIMER` finds timer 4 dead and the
speaker's round plays, its turns after it. Nothing is lost with S not 0:
no press goes on there, Y bit 7 is never set, and the ROM phase's lines
already take SELECT as the next round (`RIDEND`). The fresh bit holds as
before (Y is 0 at the next round's tune): a SELECT held is one round. With
S 0 the two instructions fall through to the code as it was: the code
alone. The speaker's rounds (SPKBK, SPKNPBK: `sq_st`) are untouched: no
count there waits on timer 4, and SELECT is the beeps again with or
without RAM.
- `rsnd` and `rn_e` moved up into `tick`, after `tk_s`'s `jmp skind`, for
  the branch's reach: 3 bytes, where a `jmp` would be 6. The show bank's
  room stays 303 (the 3 bytes came out of the 4-byte alignment before the
  `DT_` table, which was 3 and is 0: the next byte there costs 4), NOPIABK
  1,394; every other bank byte-identical (126 of 128; the two differ
  widely, by the move's addresses).
- Measured (sim.py, `--ram 0 --pokeyt4from 4`, SELECT at 8 s): no round
  before the press, the round at 8.01 s, the speaker's round from 9.60 s
  (its line by 10.0 s), the PIA's line at 55.0 s (XL3 61.0 s). Bank 1 bad
  under good RAM (`--stuck 1:5:0`): the round at 8.01 s. With the RAM
  passed (`--stuck 2:5:0`): doom.3 at 8.71 s and no round before the
  code's own at 23.53 s, the same on 8d3a816's image (screens, bank log
  and voice 1 identical).
- Checks: `pk-t4from-noram`, `-xl` (off `KNOWN_GAPS`: none left; they
  press SELECT: `roundsin()`, the speaker's line, the PIA's),
  `pk-t4from-noram-down`, `in-select-noram-held` (one round, then the code
  and no round by 50 s), `in-select-b1bad`, and the cover `in-select-ram`.
  Mutant: `tk_s` without the two instructions: the first five FAIL (no
  round at the press), the cover passes.

Room (bytes free, before -> after): the first dead bank 1,048 -> 1,035
(floor 1K), the show bank 363 -> 303 (floor 300: row 22's line, 44 bytes,
and its pick, less `sh_spk`), NOPIABK 1,438 -> 1,394, SPKBK2 5,765 -> 5,070
(the door: five probes), SPKBK 1,252, SPKNPBK 1,657, stage A's banks 69, 71,
71 and every display bank as before; 12 banks free, as before.

Checks: `in-stuck-start`, `-xl` (START held: the orange at 0-3 s, `HELD:
START` row 13 exactly, row 22 `KEY=GO ON ...`, a key at 10 s goes on),
`in-stuck-key`, `-xl` (`HELD: KEY`, row 22 `START=GO ON ...`, START at 10
s goes on), `in-stuck-spk-start`, `-key` and their `-xl` (the speaker's
round, POKEY's timer 4 dead), `in-stuck-np-key`, `-xl` (a bad-PIA round's
turn with bank 1 proved), `in-stuck-select-noram` (SELECT held, no RAM:
the turns go on, the PIA's line by 200 s), `np-nogtia-keys-row-xl` (M2),
`in-stuck-noise-{nogtia,nopia,nopokey}-{800,xe}-s1..12` (a dead chip's bus
is never a held input: no `HELD:`, never the orange; covers, the raw sample
their mutant), and Task 13's round-2 review's m1: `in-spk-gtia-late-tone`
(SPKBK, GTIA lost inside a tone) and `-np-pause` (SPKNPBK, inside a pause).
`crumb-order*` take the sample's crumbs (PIA, POKEY, GTIA, RAM). `c-live`
taps its key in the RAM test now (held from power-on it is `HELD: KEY`).
The task's fix round: `in-bounce-select`, `-xl` (a bad-PIA round's turn,
bank 1 proved, SELECT bouncing for 50 ms, `sim.py --conbounce`: the round
again, never the hand-over; RED on 86fa147, which went on at 9.03 s);
`in-stuck-stick`, `-xl` (stick 1 down held: the orange, `HELD: STICK`, row
22 `ANY KEY=GO ON ...`, START at 10 s goes on), `in-stuck-fire`, `-xl`
(`HELD: FIRE`, row 22 `KEY=GO ON ...`, a key goes on),
`in-stuck-stick-noram` (the orange, every line of the round, the next at
50 s: 9.8 s on BASE): RED with stick 1 never sampled and fire never kept
(the review's mutant C, which every check before passed);
`in-stuck-stick-spk` (the speaker's round: START goes on) and
`in-stuck-key-start` (both held: `HELD: START KEY`, no hand-over, the
rounds come round), covers. `kernelshow()` judges row 9 at two looks
running now, as `plainshow()` and `outcycle()` do: the shorter no-RAM
`rdisp` (two cycles a frame) put `pl-good-xl`'s 127.0 s look on XD8's
first frame (sim.py's picture of it the bank's text table, from the
pointer as it was; the next frames the kernel's).

**The hand-over's PIA gate** (0.16, D3's FX2; ruling R42, interim until
phase 1): **gone since the flow-first plan's Task 8** (call C11). It
checked the PIA at every press (`P_PIAX`, then `P_PIAF ho_go, ho_pia,
ho_pia`) because the RAM test's results passed through the PIA, so with
it bad `RAMOK`, `ISFAULT` and the round's code read whatever it gave
(Mike's MiSTer run with `overvolt.flt` went on to the suite with bad
RAM), and with it bad nothing went on, even a select fault with good RAM:
`ho_pia` sent the round back to its start, and with the RAM passed named
the PIA in stage A's results (ruling R50: `R_ROMBAD` bit 4 and `BAD`
over row 12's `PIA OK`), row 22 `NO GO ON (PIA)` (`DT_KEYS_PIA`). Since
Task 6 nothing is stored in a PIA that fails the round's probe (bank 1's
result is in S, `sbns`'s), and since Task 8 a bad PIA's round runs in its
own banks, reading nothing of it (see "The bad-PIA round" below), so the
gate, `ho_pia`, R50's stores, `DT_KEYS_PIA` and its `mkdtext.py --std`
entry went: every way to `handover` is a fresh press with `RAMOK` (S 0:
this round's RAM test proved bank 1, zero page and the stack: R31), the
PIA good or bad; the suite proves the PIA again at its boot (Task 7) and
names it there (`FOUND: ? (PIA BAD)`, the menu's `DEAD TEST` line). A PIA that
lets go after the round's probe is met by the console bank's probe at
the fault's phrase or by the show bank's `spk_n` between words (on in
`NOPIABK`), and by the next round's probe (`go-pia-late-*`: that round's
stage A names it, row 12 `PIA BAD`). Its checks were rewritten to C11 and
R31: `c-pia-*-key*` (a key in the bad-PIA round's tune goes on, the
suite's machine line `FOUND: ? (PIA BAD)`), `keys-pia-bad*` (`ANY
KEY=GO ON`, never `NO GO ON (PIA)`), `ho-pia-names*` (the PIA named and
spoken, then a key in the next round goes on), `go-pia-late-*` (named, no
key never on) and `go-pia-late-key-*` (on), `go-nopia-noise-*` (the RAM
good: on at START; bad or none: never), `go-nopia-pass-*` (never a pass:
row 20 and the serial line, since Task V1's fix round 2, whose timing
put a 0.5 s look 0.03 s after the console bank's start, where the
simulator walked the display list straight through the bank's text
table; never on with no key), `go-overvolt-*` (never on: every bank's D3 stuck),
the covers `go-pia-ok`, `go-pia-ok-xl`; `--static`'s `static_handover`
now checks that no bank has `HO_PIA`, `HP_PIA` or `SQ_SHOW` and that the
gate (`HANDOVER` to `HO_GO`, POKEY's alone) touches no PIA register.
Room: the show bank 855 -> 942 bytes free before its font (the gate's
`P_PIAF` and `ho_pia` out, `spk_n`'s `P_PIAF` in), SPKBK 805 -> 1,003.

**POKEY out: the speaker** (the cartridge; the standalone has no room).
`show` starts with the probes (`probe.asm`: macros, registers only, a
counted limit, a fail label; none touches S, DDRA, DDRB or PACTL/PBCTL
bits 0, 1 and 4): `P_POKEY0` (SKCTL 0, then RANDOM must read $FF 8 reads
running, the first 87 cycles after the write: the AHRM, p 103 and p 112:
in init mode 1s fill RANDOM from the left a bit a cycle, so $FF only
from 9 POKEY cycles on, and 87 CPU cycles are 21.75 of them with the
MiSTer's 4x turbo; v0.16's first build read it after 6, and on Mike's
real 800 and 800XL, good POKEYs both, took the speaker; SKCTL back to 3)
and `P_TIMER` (IRQEN 0, voices 3+4 joined at 64 kHz, a count of 64
ticks, STIMER, and only then IRQEN bit 2: set before STIMER, it can meet
the old count's underflow and latch at once, as the dead test's start
leaves AUDF3/AUDF4 0, a 1-tick period: the AHRM, p 109, 123, ruling R18;
then IRQST bit 2 must read 1 16 times, 0 inside 256 tries of 56 cycles
(8 times the count; twice at 4x turbo: ruling R19), 0 8 more times, and
1 8 times once IRQEN is cleared; IRQEN and AUDCTL back to 0). Their room
ends at 4x: at 8x `P_TIMER`'s tries are about the count itself (too
close to call), and at 16x both fail (87 cycles are 5.4 POKEY cycles,
and the tries half the count). A good POKEY is then taken for out, and
since v0.16.2 the dead test with POKEY out never goes on by itself, so
a good machine can loop in the POKEY-out screens (since F14-2 until START,
fire or the stick is pressed in the code): the guide says to run with
the turbo off. Their limits stay (fix round 3's ruling R11): they keep
the POKEY-out loop's timing on an XL/XE's $FF bus, where every gap
between beeps asks `P_POKEYOUT`. A steady bus fails
one or the other ($D2 the first, $FF the second); a varying one passes
both about 1 time in 2^96. Either fail goes to `sh_spk`, on to the
speaker's bank (SPKBK, `spkbank.asm`: its `$A003` with Y = 0,
`spk_loop`; above, the room): the title and `DT_SPK` (`POKEY BAD: BEEPS
ON THE SPEAKER`, from `build/dtextspk.asm`, `text.txt`'s line for that
bank only; the show bank takes `build/dtextshow.asm`, the ROM phase's
banks `build/dtextrid.asm`, both without it, and the standalone
`mkdtext.py --std`'s) from a display list ANTIC runs alone (`sp_dl`),
and the tune's code on GTIA's speaker, CONSOL bit 3 (bits 0-2 written 0:
AHRM p 436). Which beep is the tune's own position logic, `skind.asm`,
the bank's copy, whose three ways out are SPKBK's own (`skret` is
`spk_note`, which plays kind X; `sk_pa` makes a pause position a pause
and no more; `sdone` is `spk_end`: the code again). The speaker's
screen is always a fault (FX1, ruling R41: R39 reversed): with the RAM
passed, `spk_loop` first sets `R_ROMBAD` bit 3, POKEY's, at $0813
(behind a `RAMOK`, before its first `ISFAULT`: the speaker loop's one
store to RAM, call P1; with it bit 6, the round's own mark for the next
round's door, and in SPKNPBK bit 5, the bad-PIA round's: Task 15), so
its border is red and it plays doom, POKEY's code (the marker, 4 + 2 long, one short), or, if stage A also
found an OS chip, ANTIC or GTIA bad, that part's code in its place (one
part a round: `skr` plays `R_ROMBAD`'s lowest set bit's, so POKEY's
never follows), and the end; with the RAM bad, the RAM's code. It has
no tones for the charge (call P2: `spk_note` has no `SPKK` for kinds
`T_J1` to `T_J1+3`; one would fall to `spk_nd`, silent): the chip
marker's blips, at the charge's last pitch, are kinds of their own
(`T_MK1`, `T_MK1+1`) with their tone block (`sq_t40`). The tones
(`SPKTONE`, one per AUDF value: the tune's pitches, a half period of 28
x (AUDF + 1) cycles, 256 periods at most: so the closer, 1.2 s, is at
AUDF 149, 213 Hz, where its 256 periods are its length: `closer15`'s
speaker pitch in `signals.txt`; `SG_SPKK`'s lines jump to a block named
for its AUDF, `sq_t149`)
and the quiet (`spk_sil`, half units: doom's 1.4 s is 172 of them, past
a quarter count's 255) are counted loops in A and X,
each kept inside one page (`NOCROSS`: a branch to another page costs a
cycle); Y keeps the position. A fresh START or fire (Y bit 7, set between
beeps when none is down and `RAMOK`), looked at once a period and once a
half unit, ends the beep at `spk_k`'s look, which asks GTIA again before
it goes on (SPKBK's own `handover`; the flow-first plan's Task 13, its
review's I3). No RAM: after the code
the ROM phase's turns (`spk_end`, as with POKEY out: the specific-diagnoses
plan's Task D2, see [POKEY's parts named](#pokeys-parts-named); before it,
round after round, never the ROM phase, "its lines are timed on POKEY
until phase 1 gives them the plain show", which the flow-first plan's
Task 10 did).
`sim.py --nopokey` (with `--emptyread noise` and `--seed`) and the `spk-*`
checks test it (`spk-pokeylate-fault`, `-xl`: POKEY lost by
`--nopokeyat` after stage A passed it and before the show's probes, the
guard's own case: with the guard out they fail); `deadtest.py --static`
checks the model (a good POKEY's RANDOM reads $FC 6 cycles after SKCTL 0
and $FF from 9 on, its timers don't count in init mode, IRQEN bit 2 set
while timer 4 is on a 1-tick period latches, `--nopokey` reads the empty
bus and keeps nothing;
`spk-goodpokey*`: a good POKEY never takes the speaker); `sim.py`'s `speaker:` line gives the beeps.

**Stage A's POKEY check has the probe in front** (`chips.asm`; the final
review's fix). With the RAM good the verdict, the border and the code
come from stage A, not from the show bank's probes, and its two older
checks (RANDOM changing within 16 reads; timer 1's IRQST bit 0 down
after two frames) can be passed by a varying bus: the first always, the
second one time in two. `sim.py --nopokey --emptyread noise` gave a
green border and the charge on 6 of 12 seeds. So `P_POKEY0` runs first
(`stagea.asm` includes `probe.asm` for the macro; it assembles at the
RAM code's address like the rest), failing to `ch_pb`: row 12, the
verdict, the code and the console now agree with the speaker's line.
`P_TIMER` runs straight after it (FX1, ruling R41, which reverses R39:
a dead timer 4 is a fault), also failing to `ch_pb`: for a timer 4 dead
from power-on the speaker loop's guard (above) is enough, and stage A's
`P_TIMER` keeps row 12 true for one that fails in stage A and runs again
by the show's probes (`a-t4early`, `-xl`: `--pokeyt4until`).
`spk-nopokey-noise-ram-s1` to `-s12` check the probe; `deadtest.py
--static` that `P_TIMER ch_p4` follows `P_POKEY0 ch_po` in `chips.asm` (`ch_pb` both before Task D2).

**The serial console** (the cartridge; the design's check 26, Mike's
idea: "serial output would be limited to the cart dead test which does
not use the disk drive"). Every line the dead test shows goes out of
the SIO port's DATA OUT as text at 9600 baud, 8N1, each line ended CR
LF, for PuTTY on an SIO2PC adapter. `console.asm` has the macros; A
carries the byte, X indexes the text, Y is never touched. Two kinds of
bank send: the console bank (`conbank.asm`, `CONBK`: bank 81) a round's lines,
and each display bank of the ROM phase its own line.

- **The port** (`CONON`; each value checked against the AHRM's section
  5.6 and Altirra 4.40's `pokey.cpp`):
  - SKCTL `$23`: the send clock is timer 4 (bits 6-4 = 010, the mode SIO
    sends in: p 115), the keyboard scan stays on.
  - AUDCTL `$28`, AUDF3 86, AUDF4 0: timers 3 and 4 joined on the 1.79
    MHz clock run out every 86 + 7 = 93 cycles (p 105). A bit is two of
    those (p 115), 186 cycles: 9,623 baud NTSC, 9,535 PAL.
  - AUDC3 and AUDC4 `$A0` (volume 0), then STIMER, so the new count
    starts at once.
  - The PIA isn't touched: COMMAND (CB2) stays high, so a drive ignores
    the text (p 118).
- **No wait on the chip.** `CONBYTE` writes SEROUT, then counts a delay
  in A: 240 turns of 9 cycles. Bytes are 2,178 CPU cycles apart at
  least (`CON_CYC`), and a byte on the wire is 1,860. POKEY loads a byte
  at its next bit clock, up to 186 cycles after the write (p 119), so
  it is all out 2,046 cycles after the write: before the next byte, and
  before `CONOFF`. IRQST is never read, so a dead POKEY can't hang it.
  A CPU faster than POKEY's clock (the MiSTer's turbo) loses bytes: the
  console is for a real machine.
- **`CONOFF`** puts SKCTL back to 3 and loads timers 3 and 4 with their
  longest count (AUDF `$FF`, `$FF`, STIMER), so the next timer set-up
  (`rid_sh`'s, the tune's `TIMERX`: IRQEN before STIMER) can't meet the
  baud rate's count running out. AUDCTL is that set-up's own.
- **The screen is off** while a line goes out (`CONON` writes DMACTL 0):
  the frame kernel isn't running, and a line takes up to three frames.
- **The text** is ready-made ASCII in ROM: the screen line without
  trailing blanks, then CR, LF and a 0 that ends it (`CONLOOP` stops
  there; the 0 isn't sent). Stage A's rows are the exception (below).
  - The display banks: `build.py`'s `rid_ascii` writes each turn's
    copies into `build/rtext.asm`, in pages of 256 bytes at most
    (`asc0` on; a line is never split), with `asc_pg` and `asc_off`
    giving line r's page and its place there. `CONSEND` picks the
    page's loop by a compare chain (`CONPG`; `CONNP` pages, a build
    define; 8 at most). The build prints the size: 7,290 bytes in the
    11 display banks, 5 pages in an XL/XE turn's bank.
  - The console bank: `conram.asm`, 188 bytes (189 from v0.16.10: the
    build number in the title), all within one page of
    `ca`. A bank's line is `RAM: BANK n BAD, BIT `, then the bit's
    digit (`CONBIT`), then `ca_nl`.
- **A round's lines** (the console bank; rulings R32, R33, R35): the
  title (the version from `VMAJ`/`VMIN`/`VPAT`), the RAM line, stage A's rows
  9-15 where a bank passed (15: POKEY's parts, Task D2), and the verdict (row 20's, by `ISFAULT`).
  - `CONRAM1` sends the title and the RAM line. The RAM line is picked
    as `skf` and `spkf` pick the beeps and the words: bank 1 with no
    RAM, the zero page, the stack, its lowest bad bit; else bank 2's;
    else bank 3's; else `RAM PASS`, whatever stage A found.
  - `CONROWS base` sends stage A's six rows from the good page: `base`
    is `$0400` (S 0), `$4000` (DDRB 0) or `$8000` (DDRA 0), the page
    stage A ran in, where `OSROW` shows them from. A row is 40 screen
    codes at `base + 40k`; `CONROW` drops bits 7 and 6 (inverse video)
    and adds `$20` (the font's characters 0-63 are ASCII `$20`-`$5F`),
    leaves the trailing blanks out, and skips a blank row. The row's
    length is kept in one byte of that page, `base + $40F` (stage A's
    `R_A`, free once stage A is over): the only RAM the console writes,
    and only on that bank's own good result (ruling R31's RAM path).
    The send is counted on its own as well (`cpx #40` after the
    length's `cpx`): if that byte reads back wrong, the row still ends
    at column 40 (ruling R1; `con-len-bound`).
  - `CONRAM2` sends the verdict, then `CONOFF`.
- **When the console bank sends.** It is entered only by XBANK and
  always goes on to the show bank's `$A003` with Y as it came:
  - **Y = 0, a round's start.** Every jump to the show bank's phase 0
    after a round's RAM test comes through it: `SHOW0` (`main.asm`:
    `sb_n`; `stagea.asm`'s `sa_ret`; `RIDEND`, `romid/common.asm`, went
    here until the flow-first plan's Task 2, and now starts the next
    round, which comes here after its RAM test). It runs the probes
    itself first (`P_POKEY0`, `P_TIMER`: the show bank runs them again
    and takes the speaker if they fail), so nothing is sent without a
    POKEY whose timer runs. Then:
    - no good page (the ROM phase's machine): the title, the RAM line,
      the verdict;
    - a good page and no fault (a pass): all the lines, before the
      results' first frame;
    - a good page and a fault: nothing. Its lines go with its words.
  - **Y > 0, a fault's phrase about to play.** `spkf`'s ways out go to
    `spk_c` (`show.asm`), which goes to the console bank with Y the
    phrase's first node. With a good page it sends all the lines; with
    none, nothing. Back in the show bank, `phase` takes Y to `spk_n`
    as it would have gone. The screen goes off in the console bank and
    stays off through the words: one dark spell, 0.36 s longer than
    the words' alone (2.74 s with bank 3's D4 stuck; 2.38 before). So
    a fault with RAM has no dark moment of the console's own, and its
    first lines come with its first words, about 6.5 to 11 s after
    power-on (6.74 s measured with every OS chip unknown).
  - No return address is needed: the Y = 0 way in ends at `show`, as
    the jump it replaced did, and the Y > 0 way ends at `spk_n`.
  - With no display list of its own, the bank needs the screen off or a
    display list in RAM: `sb_n` turns the screen off first,
    and stage A leaves its own little screen (its display list is in
    the good page), which stays up through the probes.
- **A display bank's line:** `rid_sh` (`romid/turn.asm`), when a line
  is new (Y = r): `CONSEND`, then `con_x` (the label the chain's loops
  jump to) and `CONOFF`. The hold (Y = `$80` + r) sends nothing.
- **Not sent:** the speaker loop's line (no POKEY), anything after the
  hand-over, and anything from the standalone, the tapes and the disks.
- **Time:** 2,178 cycles a byte at least.
  - A pass's nine lines: 282 bytes, 0.35 s, before the results show.
    The hold is 14.89 s from the results' first frame (14.98 with
    espeak's longer "dead test"; 15.00 before the console: its four parts
    end on frames) and 13.68 s on the screen.
  - A fault with RAM: 0.36 s more of its words' dark spell, a round.
  - No RAM: the round's three lines 0.05 s, a ROM line or a chip line
    0.02 to 0.05 s (43 bytes at most). A 400/800's round is 0.3 s
    longer than before the console, 45.7 s.
- **Room:** the console bank holds 2,152 bytes of 7,936 (1,959 of code
  after its three entries, 186 of text). The show bank is as before the
  console but for `spk_c`'s 5 bytes: 613 bytes left below its font. In a
  display bank the sender is 62 bytes and 28 a page (202 with 5 pages);
  an XL/XE turn's display bank has 1,034 bytes left. One new bank, 88:
  the word banks moved up one, and 13 banks are free.
- **Checks:** `con-*` (below); `sim.py`'s `serial:` lines.

**The words** (`tools/mkwords.py`, from each word's recording,
`words/<name>.wav`: Kokoro-82M's voice af_heart, **The voice** below; a
recording of one's own may take a word's place) are 4-bit levels at 15.7
kHz (a sample a scan line; low-passed at 0.45 x that), stored with holds
(below). A word's samples are whole pages of 512 (33 ms), the padding at
level 0. `mkwords.py` also
writes `build/words-preview.wav`: every word as the Atari plays it,
decoded from the files. 36
words (`words/words.txt`, in the order they are packed): v0.15's 22, the ROM phase's 10 (the letters C-F, "not atari",
"unknown", "unstable", "swapped", "wrong set", "not checked"),
over-voltage's "check the power supply" (one word, `check_supply`: see
[Over-voltage first](#over-voltage-first)) and POKEY's parts' "random",
"timer" and "and" (see [POKEY's parts named](#pokeys-parts-named)).

- **The voice** (2026-12-14; espeak-ng 1.52.0 before, which Mike heard as
  "1970's texas instruments"): Kokoro-82M (hexgrad, Apache-2.0 weights and
  library; its G2P misaki, Apache-2.0, tags with spaCy's
  `en_core_web_sm`, MIT; every word is in misaki's dictionary, so its
  espeak-ng fallback is never used), the voice af_heart: Mike's pick by
  ear of seven, for clarity, through `mkwords.py`'s own chain (the
  "hello"'s was tried and not taken), plain (the gate off; since the
  flow-first plan's Task 12 pinned for the console speaker, below). The voice's
  own tempo (speed 1.0: "the tool makes the tempo, not us").
  `tools/mkvoice.py` makes the 44 recordings, `words.txt`'s 36 and D3's
  8 (in `words/`, not in `words.txt` until D3 speaks them), the same
  bytes every time (the seed 0 before every utterance; kokoro 0.9.4):
  run it under a Python with kokoro (a venv of its own, kept outside the
  repo: torch and the weights are about 1.4 GB), then `mkwords.py`.
  Three are made their own way: "zero page" from its phonemes
  (`[zero](/zˈɪɹO/) [page](/pˈAdʒ/)`: said as words, page's j is faint
  and the 4 bits cut it, "zero pay"; the d and the zh as two sounds are
  what Mike heard as "page"); "not atari" from "not" and "atari" each
  said alone, joined 40 ms apart (in the phrase the t of "not" flaps,
  "nadda-tari"; "atari" pinned to /ətˈɑɹi/); "six" cut from its first s
  to its last (Kokoro murmurs before and after it). The words are 0.1
  s shorter than espeak's as a rule (`check_supply` 0.39 s, "six" 0.23
  s; "not atari" 0.13 s longer), their bytes about the same: 137,529
  against 137,319, 24 banks either way (22 since the pin, the flow-first
  plan's Task 12: below).
- **No clicks.** Every word's own samples start and end at level 0, the
  level of a voice that is off, with a 5 ms ramp to and from level 7 (the
  middle before the flow-first plan's Task 12, 8: now 7, so the console
  speaker's bit stays clear through the ramps), as the "hello" does. The
  player sets AUDC1 to $10 (volume-only, level 0) before a word and leaves
  it there after: it never steps the level itself. A key that stops a
  word brings the level down a step every 10 scan lines from where it was
  (`sp_key`), the speaker at rest at once.
- **The holds** (run lengths; the specific-diagnoses plan's Task W,
  2026-12-12, which made room for D2-D3's words: 28 word banks to 22).
  Speech is mostly waiting: between a vowel's pulses and in a stop's
  closure the level sits still for 50 to 2,000 samples, and a word's
  padding is level 0. A word's file (`words/<name>.bin`) is bytes of two
  samples, high nibble first, or a hold: `$F0` (`WHOLD`: a step from
  level 15 to 0, which no word has; the largest step is 14, random's d), then a
  count, 1-255: the level stays that many scan lines. The samples that
  come out are the same as stored plain, one for one, on the same scan
  lines, and a word lasts exactly as long (its padding is kept, as
  holds), so no timed check moved. 108,324 of the 336,384 samples were in
  6,763 holds: 127,556 bytes where plain storage took 168,192 (espeak's
  33 words). Kokoro's 36: 60,398 of 317,952 samples in 4,376 holds,
  137,529 bytes for 158,976 plain (its quiet flickers between levels 7
  and 8); pinned (Task 12, below), 92,148 in 4,050 holds, 121,002 bytes:
  22 banks.
  `mkwords.py`'s `encode` writes the fewest bytes these rules allow, and
  `build.py`'s `word_holds` stops the build on a file that breaks one the
  player rests on:
  - a hold is 6 samples or more (`mkwords.py`'s own; the player plays
    any count but 0, which the build stops: it would be 256 scan lines);
  - a hold is never a page's last byte: its count would be the next
    page's first byte, out of its loop's reach. The pages are counted
    from the word's end;
  - a plain byte follows every hold, never another hold (the keys,
    below).
- **The pin** (the flow-first plan's Task 12, 2026-12-14; d3's design,
  "Both outputs at once": "the word files are made with near-middle
  samples pinned to 7, so the top bit doesn't chatter in a silence"). The
  player copies each sample's top bit to the console speaker (below). The
  levels are rounded straight to 16, so silence sits on the line between
  7 and 8, and every faint stretch (between a vowel's pulses, in a
  closure, a word's lead-in) flickers 7, 8, 7: on the speaker a chatter in
  every silence (8,191 of the 36 words' 60,812 changes of bit 3 came
  where the word is under 1/25 of full scale). So before the holds
  `mkwords.py` sets every stretch of 16 samples (1 ms) or more that stays
  within levels 7-8 to 7, and the ramps go to and from 7: 7 such changes
  are left. On POKEY 11.4% of the samples move by one level (the
  stretches' 8s, and the ramps' tops), none where the word is louder: its
  faint flicker goes quiet too. It is the old gate's rule (the
  specific-diagnoses plan's Task W: the same stretches made 8, built and
  left off, Mike taking the plain words, 2026-12-13) at 7, so the gate
  went (`# gate:` in `words.txt`, `--gate`, `--no-gate`). The bytes 12%
  fewer, 22 banks in place of 24. Previews for the ear: POKEY before and
  after, the speaker without and with the pin
  (`word-previews/speaker/`, not in git). `deadtest.py --words` checks
  it: the ramps under 8, no 8 in a stretch of 16 or more within 7-8.
- **The player** (`speak.asm`, in every word bank) runs with no RAM and
  the screen off: without a pointer every page of 256 bytes has its own
  loops (`WPAGE address,start,out,nokey`: X the index, a WSYNC before
  each sample, the key after each plain byte), one for each output: 80
  bytes for POKEY's, 75 for the speaker's, so a whole page costs 411
  bytes. A word's first page is the short one: its loops start X
  part-way, from an address that much before its bytes. A hold is the
  loop's `wp_h`: its count in A (no register is free: X the index, Y the
  next node, S bank 1's result), a WSYNC write for each scan line, the
  output untouched.
  **Two passes, never both outputs at once** (Task PO; Mike, 2026-12-18:
  "pokey only no console by default", then each phrase "alternating" on
  the two, the phrase straight after POKEY's, the delays as they were).
  From v0.16.20 to v0.16.27 (the flow-first plan's Task 12, F7) each
  sample went to both: its AUDC1 write, then `and #8` / `sta CONSOL`. In
  the XL/XE's TV sound and the MiSTer's the two are summed, and on the
  MiSTer the speaker (`GTIA_SOUND <= not CONSOL_OUT(3)`, +-5120, added
  raw, against POKEY's volume table, about 2,900 a level mid-range, and
  its DC blocker) is in opposite phase to POKEY's voice and about 3.5 of
  its levels tall: Mike heard it rough (previews:
  `word-previews/mix/`, not in git). Now each part of a word has two
  entries: POKEY's, n (each sample's level to AUDC1 volume-only, CONSOL
  never written), and the speaker's, $80 + n (each sample's top bit, a
  level of 8 or more, to CONSOL bit 3, bits 0-2 written 0, the console
  keys' lines let go: the AHRM, p 436; POKEY never written, its voice
  left at level 0, its timers counting on). A phrase is walked on POKEY
  as before (the show bank's `spk_n`, NOPIABK's, the speech bank's
  pages, a turn's first word from its display bank); at its end node the
  speaker's pass starts: from `spk_n` (its `sp_e`, A `SPK_SWGO`) in the
  speaker's second bank (`spkbank2.asm`'s `sw_go`: the end node's
  `nwidx` is the phrase's first node, `build.py`'s `speech_asm`; the
  over-voltage line's `SN_OV`, `SN_OVNP`: its one word), from a turn's
  display bank at its hold (`turn.asm`'s `ri_h`: its first word's
  speaker entry, Y `rtsp`'s node, the page still in the PIA). Every
  speaker's word comes back to SPKBK2 (`sp_bs`, A `SPK_SW`), whose `sw_w`
  walks the same tables (`build/speech.asm`'s `nword`/`nwidx`,
  `build/rspeech.asm`'s pages) and tells whose phrase it is as `spk_n`
  does (NOPIABK's own nodes, a turn's mark `R_TPG` or its round's mark, no
  PIA probe; else `P_PIAF`, failing: NOPIABK from its round's start; the
  ROM phase by PACTL bit 1 and bank 1 not proved), with no START look and no hand-over.
  At its end it goes where POKEY's end went: the show bank's phase 0 with
  A `SPK_E` (`spdone`) or `SPK_OVE` (the over-voltage line: `sh_ovn`, the
  tune; its `P_TIMER`, which was `sh_ovn`'s, is `sw_ov`'s now: a bank
  move, the show bank at its floor); NOPIABK with Y 1 (its `spdone`: it
  keeps nothing, the same as its end node) or `SN_OV` (its `sh_ovn`); the
  PIA turn's phrase (`NP_PIAE`) to the next round (`RIDEND`); a turn's
  line to its display bank with Y $80 + r and A `SPK_SWE` (under $80: on
  POKEY's end the speech bank's A is Y, $80 on), the hold. A key's node 1
  ends the phrase with no speaker's pass; a key in the speaker's pass
  (`sp_kes`: the speaker at rest at once) is node 1 too, to the show
  bank as on POKEY. The pass keeps its 15 s: its hold's parts are 0.30 s
  shorter each (`T_PASSH` 45302, was 50012: the speaker's 1.20 s,
  measured). Every other delay is as it was, after both passes: a no-RAM
  round is 8.7 s longer on a 400/800 (58.7 s, was 50.0), 9.6 s on XL3
  (67.7 s, was 58.1); a RAM fault round its phrase longer (bank 2 D3: 21.8
  s, was 19.5).
  **POKEY out: the speaker alone.** Each word's start on POKEY (`WSTART`)
  asks the out rule (`probe.asm`'s `P_POKEYOUT`, 265 bytes, 0.1 ms with
  POKEY there, about 17 ms on an XL/XE's empty bus, at once on a
  400/800's): out, the word is skipped, its node back to the walker at
  once, so POKEY's pass takes no time and the speaker's plays alone, as
  before. One rule wherever a phrase starts (the code's end in SPKBK2,
  the turns' `P_WSYNC` way, a POKEY lost in a round). A POKEY that
  answers its probes but makes no sound (its output, or the TV's audio)
  can't be told by the CPU: there POKEY's pass is a silence as long as
  the phrase, then the speaker's. `--nospkwords` (`SPKWORDS` 0) went: one
  path.
  **A key without SHIFT stops a word** (call C7; Mike's F2: only a probed
  keyboard key; START and fire act between words): SKSTAT read exactly
  $FB (a key down, no SHIFT, no serial error latched, the port idle) on
  three reads running (all three are made with no key down too, so the
  look always takes the same time). A bus with no POKEY on it
  can't give it: an XL/XE's reads $FF, a 400/800's floating one $D2 or
  anything (three $FB running about 1 time in 2^24 a look). A held SHIFT
  or a latched serial error stops no word. Before Task 12 the player
  stopped on a keyboard key, START or fire (`ANYKEY`'s inputs: GTIA out
  on a 400/800 cut every word at random). A stop ends the phrase with
  node 1 (Y = 1), which says it: no PIA bit since the flow-first plan's
  Task 8 (PBCTL bit 1 before).
  **A key during a hold is seen after it:** the key is looked at after
  a plain byte's two samples, so a key that goes down in a hold is seen
  when the hold is over and the plain byte after it is played, 257 scan
  lines (16 ms) later at most.
  `check_supply`'s pages are `WPAGE` with nokey 1, the same loops with no
  look at the keys (`build.py`'s `NOKEY_WORDS`): no key stops that word.
- **The packing** (`build.py`'s `word_layout`, which writes each bank's
  `build/wbank.asm`): the words one after another in `words.txt`'s order,
  by bytes, every bank filled; a word that doesn't fit what is left of a
  bank goes on in the next, between two of its pages (so the pages are
  the same wherever a bank ends). A bank's entries are numbered, each
  part twice: POKEY's n, the speaker's $80 + n; a word's start (on POKEY
  `WSTART`, then its pages) or, entry 0 and $80, a word going on from the
  bank before. The
  bank change inside a word is an ordinary XBANK to the next bank's $A003
  (`WNEXT`), and the next sample still comes on the next scan line.
- **The pace** (the one-page plan's Task 2): with ANTIC out STA WSYNC
  waits for nothing, and a word was over in 21% of its time, a chirp. So
  every way from one WSYNC write to the next now takes about 100 CPU
  cycles by itself: loops in A (`WWAIT`), and in a hold, where A counts,
  NOPs gone through twice. 104 at most, of a line's 105 with refresh off
  (`deadtest.py --words` and `op-word-regs` count them), so with ANTIC there WSYNC still sets
  every sample's line. ANTIC out, the 39 words last 86.7-88.3% of their
  length (`op-word-regs`), the same on NTSC and PAL and on every machine:
  it is cycles, not time. The count of each loop allows for a branch that
  crosses a page (6 cycles a turn, not 5).
- **The row banks' way in and out** (`ROWB`: the rows' own word banks): A =
  the word's number (`W_*`), Y = the row, the pass and the place; a bank
  without the word sends A on to the next; back to bank `ROWB` + the row, Y
  and S as they were. They look at no key and never write SKCTL: the row's
  bank does ([the keys](#the-pages-rows-rowasm)). `op-word-regs` plays them.
- **Where they start:** a bank's words start at
  $A100 or later (`W_CODEMIN`), so a short first page's address is never
  below the cartridge.
- **A node reaches its word** as a bank and an entry: XBANK
  (`sta $D500,x` / `jmp $A003`) keeps A, so the sender loads X = the
  bank, A = the entry, Y = the next node, and the word bank's `wgo`
  compares A down its entries. A phrase is a run of nodes (`build.py`'s
  `speech_asm`: `nword` the bank, `nwidx` the entry; the next node is the
  one after; a node with no bank ends the phrase): Y holds the node from
  bank to bank, and the word bank hands it back untouched.
- **The format's budget** (measured 2026-11-27, before the holds, 40
  banks to be had: the 32 a word a bank used and the 8 free). This format
  (Mike's option 2), stored plain:
  155,904 bytes of samples, 26 banks. One byte a sample on two voices
  (31 levels, as the "hello": his option 3) is twice that, 304,000 to
  312,000 bytes (by how the pages are padded): 38.3 to 39.3 banks of
  nothing but samples, and 48 to 50 with a 55-byte loop for each page
  (25 pages to a bank). It didn't fit; it will when the tree build frees
  its read banks.

#### Over-voltage first

The specific-diagnoses plan's Task D1
(`docs/superpowers/specs/2026-12-12-specific-diagnoses-design.md`; Mike,
2026-12-12: "overvolt should be first and most important on screen and
talking"). The cartridge can't measure the supply. Its sign of a supply
gone high is several unrelated parts bad in one round, as the fault
core's `overvolt.flt` has them: the PIA and GTIA out, RAM's D3 stuck in
every bank, the $E000 chip unsteady. The 8 Mbit only; the standalone has
no room and keeps its bytes.

**The rule** is `framemac.asm`'s `OVERVOLT many[, 1]`: two or more parts
bad. It uses A and X, keeps nothing, and is asked afresh wherever the
verdict is drawn, sent or spoken (ruling F5: no state in a bad chip, none
in unproved RAM). Which half runs depends on S alone (bank 1's mask, read
from the CPU):

| Part | Bank 1 passed (S 0): stage A's results at $0400 | Bank 1 bad (S not 0): fresh probes |
|---|---|---|
| The RAM | bank 2 or 3 neither good nor empty (`B2MASK`, `B3MASK`), read only with the PIA good | bad: one part already |
| The OS ROM | a chip read unsteady (`R_UNST` not $FF) | not judged (its turns do that later) |
| ANTIC | `R_ROMBAD` bit 1 | not asked: it counts with the RAM |
| GTIA | `R_ROMBAD` bit 2 (not judged with ANTIC bad) | not there: `P_GTIA0` fails |
| POKEY | `R_ROMBAD` bit 3 (stage A's, or the speaker's bank's FX1) | its probes failed: the round is the speaker's bank's (the macro's second argument: straight to many) |
| The PIA | `R_ROMBAD` bit 4 (this round's `P_PIAF`) | `P_PIAF` fails (a select fault or any other wrong read) |

What keeps a single fault at one:

- **ANTIC and the RAM are one part.** ANTIC refreshes the RAM, so a dead
  ANTIC can make good RAM read bad. With the RAM passed, a RAM fault sets
  ANTIC's bit in the count; with bank 1 bad ANTIC isn't asked.
- **With the PIA bad, banks 2 and 3 don't count.** They weren't tested
  (`sbns`), and DDRB and DDRA read anything: the rows may say `BAD`. Bank
  1's result is in S, tested without the PIA, and port B switches no
  memory below $4000 on any machine. So the PIA out alone, on any bus, is
  one part (`ov-not-pia-*`).
- **The OS ROM counts only when unsteady.** `UNKNOWN`, `NOT THERE`, a
  swap or a wrong set is a question of the chips fitted (Mike's 800 runs
  with chips pulled), not of the supply.
- **GTIA is not judged with ANTIC bad** (stage A's own rule), and
  `P_GTIA0` reads only: M0PF $00 (no missile is ever drawn) and PAL's
  bits 1-3 alike, four times running. A bus that reads steady $00 passes
  it; GTIA's collisions dead is not seen with bank 1 bad.

So with bank 1 bad, any chip out is over-voltage: the RAM and that chip.
With the RAM passed it takes two of the OS ROM, GTIA, POKEY, the PIA and
RAM-or-ANTIC. The count is two or more bits set in X (`ov_s`: the lowest
set bit shifted out, any left is a second part).

**Where it is asked, and what each place does:**

| Place | What |
|---|---|
| The show bank's `show`, after POKEY's probes (`sh_tune`) | over-voltage: "check the power supply" before the tune, every round (`sh_ovy`) |
| The frame kernel's row 19 (`frame.asm`'s `fr_ov`), every frame, in the show bank and in every turn's display bank | row 20 is `DT_VERDICT_MANY`, `MANY FAULTS: CHECK THE POWER SUPPLY`, in `DEAD TEST -- FAULT`'s place |
| The console bank's verdict line (`console.asm`'s `CONRAM2`) | the serial console's `MANY FAULTS: CHECK THE POWER SUPPLY` |
| The speaker's bank's round start (`spkbank.asm`'s `sq_scr`, `sq_o`; POKEY one part already) and its code's first pause (`sk_pa`) | the verdict the first line under the title (`sp_dlm`); with POKEY out on a screen of its own (`sp_dvo`), then the RAM's screen |

- **One copy in the show bank.** `show` asks the kernel's own copy:
  `ldy #OV_ASK`, `jmp fr_ov`. `OV_ASK` ($7F) is a Y no frame has (bit 6
  is never set there, call C2; position 31's gap is never reached), so
  the kernel's two ways out test it and answer at `sh_ovy` or `sh_ovn`.
  A second copy would cost about 250 bytes.
- **The kernel's time.** With the RAM passed the look is about 60 cycles.
  With bank 1 bad it is `P_PIAF` (121 cycles on a good PIA: 105 before
  the flow-first plan's Task P1, its second reads) and
  `P_GTIA0` (about 100), about 230, every frame, in row 19's last six
  scan lines (about 65 cycles each beside ANTIC's fetches). `P_PIAF`
  puts back what it wrote, so the store is as it was when the row ends
  (`store-intact*`).
- **A turn's display bank** assembles only the bank-1-bad half
  (`RIDTURN`): its kernel show runs with no RAM anywhere, and its
  POKEY passed the clock probe.
- **The plain show has no verdict row.** With POKEY out the verdict's
  screen is the loop's first (below); the turns' plain screens don't
  carry it.

**The words.** "check the power supply" is one word, `check_supply` (1.17
s, 7,556 bytes with its holds, Kokoro's; espeak's 1.57 s, 9,764 bytes).
Two things are its own:

- **No key stops it** (`build.py`'s `NOKEY_WORDS`; `speak.asm`'s
  `WPAGEQ`, `WPAGE` without the keys' look). With GTIA out CONSOL and
  TRIG0 read the bus, and on a 400/800 START reads pressed at random: an
  ordinary word stops in its first byte. `deadtest.py --words` plays it
  with a key down and wants every sample.
- **Its next node is `SN_OV`** (255: no phrase's node, here or in the ROM
  phase's pages; `speech_asm` and `rid_speech_asm` stop the build
  otherwise). The word bank hands it back to the show bank's `spk_n`,
  which tests for it first, before the ROM phase's flag (with no PIA
  that flag reads anything), and goes on to the tune (`sh_ovn`).

The fault's own phrase follows at the first pause as before (`spkf`:
"G T I A bad"). With POKEY out the code's end speaks, on the speaker
alone (the flow-first plan's Task 12): "check the power supply", then the
fault's phrase.

**The speaker's bank** (POKEY bad, so one part): with bank 1 bad always
over-voltage; with the RAM passed, any second bit. So POKEY out with any
RAM fault is over-voltage, and the RAM's line must stay on the screen.

- **POKEY there** (`sq_m`): `sp_dlm`, the title, the verdict, `SPKLINE`,
  all round.
- **POKEY out** (`sq_mo`): two screens. A RAM line's list has no room
  for the verdict too: 28 more lists (about 1,150 bytes) don't fit the
  bank's 1,249 free, and a list can't share its head (ANTIC's jump back
  must name the list's own start). So the verdict has the loop's first
  screen, `sp_dvo` (the title, the verdict, `SPKLINE`, row 22's
  notice), while the code plays. At the code's first pause (`sk_pa`:
  pause 1's note) `OVERVOLT` is asked again; over-voltage goes to
  `sq_p3`: the screen off (ANTIC must not fetch from a pointer half
  written), then `sq_scr` again with Y not 0, where `sq_o` skips the
  verdict and sets the RAM's screen as before, and `sq_on` goes on with
  the pause (Y is 0 only at the round's start). The RAM's screen shows
  for the three pauses, 3 s; then the turns.
- With POKEY out and the PIA bad the first screen is `sp_dvo` too (two
  parts), then `sp_dlo` as before.

**What it didn't cure** (when Task D1 was built): with GTIA or the PIA
out on a varying bus SELECT, OPTION and the sticks read pressed at
random. The screen was off three frames in four and the tune started
again and again, so the round never reached its pause or its next round
(`ov-800-*` look for row 20 for 60 s). The line was spoken once, at
power-on, and the fault core's GTIA-out screen is blank: there the words
are all there is. Cured since: the PIA's part by the flow-first plan's
Tasks 8-9 (a bad PIA's round reads no stick: NOPIABK), GTIA's by its
Task 13 (START, SELECT, OPTION and fire read only after `P_GTIA` passes
at that frame or look: the round plays through, `in-nogtia-*`,
`nopress-nogtia-*`, `noreset-nogtia-*`).

**Room** (bytes free before the font, before and after):

| Bank | Before | After |
|---|---|---|
| The show bank (6) | 1,447 | 1,111 |
| An XL/XE turn's display bank (10-13) | 554 | 314 |
| The 400/800 turns' (14, 15-16) | 2,487, 1,269 | 2,207, 1,029 |
| The chip turns' (17-20) | 2,739 to 3,192 | 2,499 to 2,932 |
| The console bank (88; no font: to $BEFF) | 5,782 | 5,490 |
| The speaker's bank (`SPKBK`: 125 then) | 1,249 | 916 |
| The first dead bank, stage A's banks, the standalone | 1,613, 406, 10 | the same |

`OVERVOLT` is about 255 bytes where it probes (`P_PIAF` 161 of them) and
about 60 in the speaker's bank. The plain banks' code is unchanged; their
`dtop` follows the display banks' (`DTOPAT`), 240 bytes higher, so the
room after it is that much less (1,745 to 1,526 in banks 89-92) and the
room before it that much more. The word banks were 28 with it (two
more), with two of the cartridge's 128 banks free; since the holds (Task
W: **The words**, above) they are 22, and with Task D2's three words and
its seventh plain bank 24, five free (123-127).

**Checks** (`deadtest.py`): `ov-800-s1..3`, `ov-xl-s1..3`, `ov-xe-s1..3`
(`overvolt.flt`'s flags on each bus: row 20, the word first and whole,
on the XL the serial line, a turn's screen and the second round's word);
`ov-noram`, `-xl`, `-800-s1`, `ov-noram-spk`; `ov-chips`, `-xl` (the RAM
good: stage A's bits, then "G T I A bad"); `ov-nokey` (START held);
`ov-pokeyout-gtia-*`, `-ram-*`, `-b2d4-*` (the verdict's screen, then the
RAM's, then the turns), `ov-pokeyt4` (POKEY there: the speaker's screen). One
fault alone, never: `ov-not-pia-{800,xe,xl}-s1..3` and
`ov-not-single-*` (18: RAM in bank 1, bank 2 and none, GTIA, POKEY,
ANTIC, the OS ROM, the PIA's faults), `ov-not-pass` (a cover). The mutant (the
rule at one part: `ov_s`'s `beq ov_n` out, and with bank 1 bad straight
to many) fails all 27 that have a fault.

#### POKEY's parts named

The specific-diagnoses plan's Task D2 (Mike, 2026-12-12: "the pokey
fault just says 'pokey bad' and should also show more specifically what.
this is on the one screen report, possibly single loop too. The faults
are more specific so the diagnosis should be too"). Every POKEY fault
names its part, on screen, in words and on the serial console.

- **The parts** (stage A's `R_POKPARTS`, RB+$428 in the results page):
  bit 0 not there, 1 RANDOM stuck, 2 timer 1, 3 timer 2, 4 timers 3+4
  (named "timer 4"); 0 all good. Stage A's check (`chips.asm`, from
  `ch_pok`):
  - `P_POKEY0` fails: not there, and nothing else is asked (a varying bus
    passes the older checks by chance: RANDOM "changes", IRQST bit 0 reads
    0 one time in two);
  - `P_TIMER` fails: timers 3+4 (`deadtest.py --static` keeps it
    straight after `P_POKEY0`);
  - RANDOM gives one value on 16 reads: RANDOM;
  - timer 1 (AUDF1 10, IRQEN bit 0) doesn't run out across two frames;
  - `P_TIMER2` fails: timer 2.

  Every part is asked, so two parts of one chip are both named (the
  fault core's "RANDOM+T1 dead": `--pokeydead`). RANDOM, timer 2 and
  timers 3+4 all dead is not there: `P_POKEYOUT`'s rule 2, the round's
  own "POKEY out" (an XL/XE's bus reads $FF: `P_POKEY0` passes and
  nothing else answers), so "not there" and the timers never both show,
  and the line agrees with the round. Any part sets R_ROMBAD bit 3: POKEY
  is one part to the over-voltage rule however many of its parts fail.
- **The wording, in one place:** `mkromid.py`'s `pokey_text` and
  `pokey_words` (with `POK_TIMERS`, `POK_NONE`, `pokey_out`). After the
  chip's name: `BAD: NOT THERE`, `BAD: RANDOM`, `BAD: TIMER 4`, `BAD:
  RANDOM, TIMER 1`, `BAD: TIMERS 1, 4` (one timer `TIMER n`, two or three
  `TIMERS n, m`: `TIMER 1, TIMER 2, TIMER 4` would take 41 columns). The
  words: "pokey", then "random", "timer" and its number (the timers'
  numbers after one "timer", as on screen), "and" before the last, then
  "bad": "pokey random and timer one bad", "pokey timer one and four
  bad"; or "pokey not there". Three new words, `random`, `timer`, `and`
  (`words.txt`'s last; the numbers are the digits' words).
- **Row 15, the detail row** (stage A's line 6, `R_LINES`+240, its
  fragment `R_FRAG`+24): blank with no part, else `POKEY      BAD: ` and
  the parts (`ch_6`: `PKPUT`'s pieces, `s_pk*`). The pieces are data
  after the font in stage A's banks (`detail.asm`, at $BE00: a dead
  bank's font is characters 0-63, $BC00-$BDFF, and its code may run to
  $BEFF): the code room was 406 bytes, the check and the row take 296.
  It shows in three places, all from the page:
  - the frame kernel's row 15 (`frame.asm`: `OSROW $3D8`, as rows 9-14;
    not in the standalone, whose bytes stay);
  - the serial console (`CONROWS`: rows 9-15; a blank row isn't sent);
  - the speaker's screen with the RAM passed and POKEY there (its timer
    4 dead): a list line from $04F0 under `SPKLINE` (`sp_dlp`; with
    over-voltage `sp_dlmp`), RAMOK first (stage A ran from $0400).
- **The words with RAM** (the show bank's `sf_p`): the phrase from
  `st_pok` by R_POKPARTS (`build.py`'s `speech_asm`). The show bank
  speaks only when its own probes passed, so timers 3+4 ran then: the
  parts it can come to speak have phrases of their own (`POK_SPOKEN`:
  RANDOM, timers 1 and 2, and timer 4 alone, one that failed in stage A
  and ran again by the probes: 48 nodes); any other byte is "pokey bad".
  The show bank's nodes now run to 244, of 254 at most (`SN_OV`, 255, is
  no phrase's): ten are left, and D3's and D4's phrases will need another
  way (a node that jumps, or pages as the ROM phase has them). (Since the
  flow-first plan's Task 8 the bad-PIA round's phrases follow, 245-251,
  and since its Task 9's fix round 2 252 and 253 are NOPIABK's `SN_KNP`
  and `SN_OVNP`, 254 `SN_GO`: the nodes stop at 251, `speech_asm`.)
- **POKEY's row** (`row.asm`'s `RT_POKEY`; the POKEY turn until the one-page
  plan's Task 3): the same
  checks in A, X and Y alone, the parts in Y (1 RANDOM, 2 timer 1, 4
  timer 2, 8 timers 3+4), the result by them (`r_pok`: NOT THERE for the out
  rule's values), `P_POKEY0` failing straight to NOT THERE.
- **Timer 4 dead with no RAM goes on to the turns** (`spkbank.asm`'s
  `spk_end`). The speaker's round with POKEY there played its code round
  after round and no line came: "its lines are timed on POKEY until phase
  1 gives them the plain show", which the flow-first plan's Task 10 did.
  Now with no RAM anywhere it goes to the turns after the code (`sq_eo`),
  as with POKEY out: each on the plain show (the clock probe's `P_TIMER`
  fails), its words played (the voice probe's `P_LINE` is on timers
  1+2), then the next round (about 53 s a round). With RAM nothing
  changed (the code, a key goes on). This is part of the flow-first
  plan's Task 11 (the ROM lines after the code with no RAM; its
  `pk-t4-noram`), done early: Task 11's text says what is done, which
  checks hold it (`spk-t4dead-noram`, `pd-t4-noram`, `-xl-noram`,
  `pd-three-noram`), and that its plan to start the turns at the code's
  second pause would move this route. A behaviour change Mike sees: such
  a machine now shows every test's line after the code. (Task 11 moved
  it: timer 4 dead with no RAM speaks the fault at the code's first pause
  and goes on to the turns from the words' end, `spdone`'s `P_TIMER`;
  POKEY out with no RAM at the second pause.)
- **Serial out can't be seen:** POKEY's serial output goes out of the
  SIO jack only, and nothing in the machine reads it back, so a dead one
  reads `OK`; the serial console is then silent. The guide says so.

**Checks** (`deadtest.py`): `pd-out-{800,xl}` and their `-noram` twins
(`--nopokey`: NOT THERE on the turn, on stage A's page read at the run's
end, `--peek`'s `PAGEPEEK`, and never a timer); `pd-t4`, `-xl` (the
speaker's detail row, the page), `pd-t4-noram`, `pd-t4-xl-noram` (the
turn's line after the code, and its words); `pd-random-t1`, `-xl`
(row 15, the words, the serial row) and their `-noram` twins (the turn's
line, its words, the serial line); `pd-three`, `pd-three-noram`
(RANDOM, timers 1 and 4); `spk-t4dead-noram` (the new flow);
`static_pokparts` (`--static`: stage A's check and the turn's, each run
alone on its bank's bytes over `sim.py`'s POKEY with each of the 16 sets
of dead parts made by a model of the check's own (`sim.py` has no option
for RANDOM or timer 2 alone), and POKEY out on each bus; stage A's
detail row for each of the 32 bytes; the show bank's phrase for each).
`a-pokeydead`, `rid-pokey`, `con-pokeydead` and the POKEY-out cycles'
POKEY line name the parts now; `a-t4early`'s time T measured again
(2.110 s, 2.927 s). The mutant (the parts not kept: stage A clears
`R_POKPARTS` once its R_ROMBAD bit is set, the turn keeps only "a part
bad") fails 13 of the 14 `pd-*` checks, and `static_pokparts`; not
`pd-out-800-noram` (P_POKEY0 fails there: no part bit to lose).

**Room** (bytes free before the font, before and after):

| Bank | Before | After |
|---|---|---|
| The show bank (6) | 1,111 | 931 |
| Stage A's (7-9) | 406 | 110 (its pieces after the font: 120 of $BE00-$BEFF's 256) |
| An XL/XE turn's display bank (10-13) | 314 | 274 |
| The 400/800 turns' (14; 15-16) | 2,207; 1,029 | 2,167; 949 |
| ANTIC's, GTIA's, the PIA's turns (17, 18, 20) | 2,684; 2,499; 2,901 | 2,644; 2,419; 2,853 |
| POKEY's turn (19) | 2,932 | 1,692 |
| The console bank (88, to $BEFF) | 5,490 | 5,259 |
| The plain banks, after `dtop` (89-92; 93; 94: OF0, ANT, GTI and before D2 POK, PIA; 95: POK, PIA) | 1,526; 930; 1,304 | 1,491; 860; 1,798; 3,201 |
| The speaker's bank (`SPKBK`: 122) | 916 | 805 |
| The first dead bank (5), the standalone | 1,613, 10 | the same |

The word banks are 24 (96-119; two more: 9,763 bytes of the three words,
40 pages of 256 with their loops), the plain banks 7 (one more): the
chips' bank is 120, test 2's 121, the speaker's 122, and five banks are
free (123-127). The words' last bank (119) starts its data at $A448:
the `W_CODEMIN` path (a small last bank, `org $A100`) isn't taken.

#### Row 22 with bank 1 bad

The specific-diagnoses plan's Task D4 (the design's "Row 22 with bank 1
bad", found while checking Mike's 2026-12-12 report: a 16K setting in
the fault core). With bank 1 bad the keys row read `NO RAM
SELECT=TONES  OPTION=FLASH` even under banks 2 and 3 `OK`. It means
"nothing can go on without bank 1", so it says that.

- **The choice** (`frame.asm`, in blank row 21 after `RAMOK` fails, so S
  is not 0: bank 1, zero page or the stack bad): `DT_KEYS_NORAM` only
  with no RAM anywhere, every bank's row `NO RAM` (S, DDRB and DDRA all
  $FF, read by `B1MASK`-`B3MASK` as rows 5-7 read them); else
  `DT_KEYS_B1`, `NO GO (BANK 1) SELECT=TONES OPTION=FLASH`. Nothing is
  kept (ruling F5): S is bank 1's result, held in the CPU, and DDRB and
  DDRA the RAM test's store, which rows 6-7, the pause's way to the ROM
  phase (`sk_pa`) and `spk_n` read too. With the PIA bad the store reads
  what the PIA gives (bank 1's result passed through it too), and row 22
  with it, as rows 5-7; but it only picks between two lines that both
  say nothing goes on, and no gate reads it. With the PIA out and no
  RAM: on an XL/XE's $FF bus every bank reads `NO RAM` and so does row
  22, as before; on a 400/800's varying bus banks 2 and 3 read `BAD`, so
  row 22 says `NO GO (BANK 1)` where it said `NO RAM` (`overvolt.flt`
  the same: `NO GO (BANK 1)` on the 400/800, `NO RAM` on the XL/XE). The kernel is the show bank's and every turn's
  display bank's, so a no-RAM round's turns show it too. 33 bytes of
  code: 20 for the choice, 13 for the second line's `SETDL` and `jmp`
  (`dtop` 33 bytes on); the line and its fragment 44 more.
- **What row 22 reads** (the simulator, `keys-b1bad*`):

  | Set-up | Rows 5, 6, 7 | Row 22 |
  |---|---|---|
  | a 48K 400/800, bank 1 D4 stuck (`--stuck 1:5:0`) | `BAD`, `OK`, `OK` | `NO GO (BANK 1) ...` |
  | the XL/XE (XL3) and the 130XE setting (XE3), the same | `BAD`, `OK`, `OK` | `NO GO (BANK 1) ...` |
  | a 16K 400/800 on its varying bus (Mike's MiSTer 800), the same | `BAD`, `NO RAM`, `NO RAM` | `NO GO (BANK 1) ...`, on the results and on every turn's screen (no bank good: the turns follow the code) |
  | a 32K 400/800, the same | `BAD`, `OK`, `NO RAM` | `NO GO (BANK 1) ...` |
  | bank 1 with no RAM under good banks 2 and 3 (`--hole 0000-4000`) | `NO RAM`, `OK`, `OK` | `NO GO (BANK 1) ...` (S $FF: S alone can't tell it from no RAM) |
  | no RAM anywhere (`--ram 0`): the 400/800 (its varying bus too), the XL/XE, the 130XE setting | `NO RAM` three times | `NO RAM  SELECT=TONES  OPTION=FLASH`, the turns' too |

  A 16K machine with bank 1 bad has RAM, so `NO RAM` there was wrong:
  its banks 2 and 3 read `NO RAM` because it has none there, and bank 1,
  which the tests need, is bad.
- **The wording** (`text.txt`'s `KEYS B1`, the one place; Mike may
  reword it): the design's example, `BANK 1 BAD: NO GO ON
  SELECT=TONES`, leaves `OPTION=FLASH` out, and OPTION (or up) still
  turns the screen off with bank 1 bad (`show.asm`'s `tick`, a turn's
  `rdisp`). With both keys a reason has 14 columns; `NO GO (BANK 1)` is
  the PIA's line's shape (`NO GO ON (PIA) SELECT=TONES OPTION=FLASH`,
  40, gone with the hand-over's PIA gate in the flow-first plan's Task 8)
  without its `ON`. Mike chose to match them (2026-12-13, task MR's
  ruling MR-2): a PIA line of that kind reads `NO GO (PIA)`. None shows
  now (since Task 8 a fresh key goes on with the PIA bad and bank 1
  proved), so nothing was renamed: `text.txt`'s note keeps the ruling, and
  `keys-pia-bad`, `-800` never see either form. The bad-PIA round
  (`NOPIABK`) shows `KEYS B1` with bank 1 not proved (S not 0), whatever
  banks 2 and 3 hold: they aren't
  read there, so `NO RAM` can't be told (Task 6's review, M6). The line is the cartridge's: the show bank's and
  the turns' display banks' (`rid_texts`); `mkdtext.py --std` leaves it
  out, and the standalone's kernel assembles none of the choice (no
  room: its row 22 is one fixed line since the three-ways plan's Task 6).
  The serial console sends no keys row.
- **Checks** (`deadtest.py`): `keys-b1bad` (a 48K 400/800), `-xl`,
  `-xe`, `-16k` (`BUS800`, `--ram 0x4000`: a turn's screen with the line
  too), `-hole`: rows 5-7 as the table says, row 22 `KEYS B1` by 6 s,
  never `KEYS NORAM` in 45 s; and the twins `keys-b1bad-noram`, `-xl`
  (`--ram 0`): `KEYS NORAM` on the results and on a turn's screen, never
  `KEYS B1`. They read both lines from `text.txt` (`DTEXT`), so a
  rewording needs no check changed; `b1keys_named` holds `KEYS B1` to
  `KEYS NORAM`'s keys in 40 columns. RED on v0.16.9's build: the five
  `keys-b1bad*` FAIL (row 22 `NO RAM`), the twins pass (covers). The
  mutants: `DT_KEYS_B1`'s `SETDL` made `DT_KEYS_NORAM` (row 22 `NO RAM`
  again) fails all five; the choice by S alone (`NO RAM` with S $FF)
  fails `-hole` alone.
- **Room** (bytes free before the font, v0.16.9 -> D4): the show bank
  (6) 931 -> 855; an XL/XE turn's display bank (10-13) 274 -> 194; the
  400/800 turns' (14; 15; 16) 2,167; 949; 949 -> 2,087; 869; 909;
  ANTIC's, GTIA's, POKEY's, the PIA's turns (17-20) 2,644; 2,419;
  1,692; 2,853 -> 2,560; 2,375; 1,588; 2,761; the plain banks (89-95:
  their `dtop` sits at the display banks', 33 bytes on, and their lists'
  alignment) 1,491 (89-92); 860; 1,798; 3,201 -> 1,456; 825; 1,763;
  3,181. Stage A's (7-9, 110), the console bank (88), the speaker's
  (122), the first dead bank (5) and the standalone as they were.

#### VCOUNT's one-cycle top

The specific-diagnoses plan's Task V1 (found by the co-sim's merge check:
`ls-l2-ras` read `TRIES 2` where `sim.py --cycles` alone read `TRIES 1`).
On the frame's last scan line VCOUNT reads one past its end for one
cycle, cycle 111, and 0 from cycle 112: 131 on NTSC (scan line 262 / 2),
156 on PAL (312 / 2). Stage A's ANTIC check (`ch_v`) reads VCOUNT about
every 30 cycles with no line sync, so now and then a read lands there;
before V1 its top had to be exactly 130 or 155, so such a try failed: on a
good machine `TRIES 2` (or 3), and with all three tries landing a false
`ANTIC BAD`.

**The count rule** (V1's review, I1, and ruling V1-1). A read of 131 or
156 above the top so far isn't taken as a top: it is counted (`R_VCNT`,
RB+$429; `chipchk`'s `CKCNT`, $8B, `CKRND`'s byte before POKEY's check
writes it), and the count starts from 0 again at every new top (so a PAL
frame's own 131s, lines 262-263, are dropped once its 132 comes). The try
needs a top of exactly 130 or 155 with a wrap, as before V1, and a count
no more than its frames and one (ruling V1-2, after the re-review's I2).
The real one-cycle top is read once a frame at most (the reads are 21 or
more cycles apart, it lasts one), and the read after it is the next
frame's 0: so the count can pass the try's frames by one only when the
blip was its last read, whatever the try's length or the DMA. A frame here
(`R_WRAP`, `CKWRAP`) is a read of 0 after one that wasn't. Before the fix
round it was any read below the one before, and that can't bound this
count: NTSC's bit 1 stuck at 1 steps down every 4 values (3 reads 2, 7
reads 6), 107 such steps a try (measured), against its 15 or more 131s.
Read as returns to 0, that fault has no frame at all (0 reads 2), and
fails on the wrap too. A chip that reads 131 (156) on more reads, a stuck
data bit or a frame that runs on, reads it on every read of two lines, 5
or more a frame, 10 or more in a try even when the first frame's are
dropped: the try fails, and row 14 shows 131 (156: `inc R_VTOP` on the
way out).

The try's length, measured on `cycles.Antic` (a good chip, starts across
the frame; the fix round's loop, ~21 cycles a read where VCOUNT isn't 0):
stage A (its DMA off, as it runs) 2.58-2.73 frames on NTSC, 2.17-2.32 on
PAL; `chipchk` with the RAM test's screen up (its 24 mode 2 rows' DMA:
`common/screen.asm`'s `scr_on`) 3.33-3.67 on NTSC, 2.65-2.89 on PAL
(2.36-2.51 on NTSC with DMA off). A good chip's count stayed at 1 or 0 in
all of them, at least 2 under its frames and one (3 in `chipchk` on
NTSC). The fix round's first loop (5ed9495: any step down a wrap, ~24
cycles a read) made `chipchk`'s try 3.90-4.04 frames with the screen, and
there it locked to the frame: a good chip read 131 in each of a try's 4
frames (40 of 420 starts read it twice or more), at the fixed bound of 4
then, with 2% of the try to spare before a 5th (the re-review's I2). The
frames-and-one bound holds there too, at any lock. The top kept is the frame's either way, so GTIA's
flag check compares 130 or 155 as before V1 and row 14 reads `VCOUNT TOP
130  GTIA FLAG NTSC  TRIES 1` on a good run whatever the reads met. A
VCOUNT stuck at 131 or 156 counts 255 reads, takes the 256th as its top,
and fails (no wrap), row 14 showing the value. The loop takes the wrap
first now (the read kept in `R_PREV`), then the top: 22 bytes more than
before V1, the verdict 14 more, the count's clearing 3 (stage A);
`chipchk` 29 in all. (V1's
first commit, ff1b78b, took 131/156 as a top and kept the frame's, `dec
R_VTOP`: it let through four stuck-bit faults, below.)

- **The sources** (all three agree): the Altirra Hardware Reference
  Manual (2026-01-02 edition), section 4.10, "End-of-frame anomaly", p 78:
  ANTIC takes one cycle more to see the count at the frame's end and
  clear it, so a read on exactly cycle 111 of the last line gives $83
  (NTSC) or $9C (PAL), $00 from cycle 112, the only cycle in the frame
  with that value (its reference page for VCOUNT, p 465, gives the range
  as 0-131 and 0-156; its "cycle 110" there predates the 2023-10-09
  fix of chapter 4's VCOUNT cycle numbers, pp 97-98). Altirra 4.40's
  `antic.cpp` (`ATAnticEmulator::ReadByte`, :1695-:1710): from cycle 111
  the line is one more, and from 112 a count at the frame's end reads 0.
  The fault core's `antic.vhdl` (the `faults` branch): the count steps at
  hcount `$DE`, "immediately before cycle 111" (:1038-:1039), and is
  cleared when it reads `$106` (NTSC, :778) or `$138` (PAL, :771), "Blip
  ... then wrap", on the next ANTIC cycle (the count's process, :735-:748,
  moves only on `antic_enable_179`); VCOUNT reads its bits 8-1 (:1783).
  So the MiSTer reads 131 (156) on that cycle, and a real 800 or 800XL
  does too (the manual's chapter is the chip's behaviour). `cycles.py`
  (`Antic.read`) models it; the plain simulator doesn't (its VCOUNT, with
  or without `--realline`, never reads past 130 or 155).
- **Every place that reads VCOUNT** (V1's search), and what a 131 does:

  | Where | Its reads | A read on cycle 111 of the last line | V1 |
  |---|---|---|---|
  | stage A's `ch_v` (`deadtest/chips.asm`) | every ~30 cycles, no line sync | top 131 / 156: the try failed | the count rule (above) |
  | stage A's GTIA flag (`ch_g1`, the same file) | `R_VTOP`, the passing try's top | 130 or 155: the one-cycle top is never a top | unchanged (130 with NTSC's flag, 155 with PAL's) |
  | the suite's `chipchk` (`common/chipchk.asm`), ANTIC and GTIA | every ~27 cycles, no line sync; `CKTOP` | the same as stage A's | the same as stage A's (`CKCNT`) |
  | the rows' `VTRY` (`row.asm`'s `P_ANTIC`) | after two line syncs: cycle 107 at the chip's speed (105-110.5 with the MiSTer's turbo: `probe.asm`'s note) | can't land | unchanged |
  | `P_FRAME` (`probe.asm`) | step 1: nine reads back to back; steps 2-3 after two line syncs | step 1: a miss, tried again (as any line's step between two reads); step 3's second read, if ever: taken as "stood", and the next try sees the wrap. No top is compared | unchanged |
  | `FRAMESX`, `WAITFR`, `WAITVC`, `WAITLAST` (the frame kernel, the turns, stage A's `FRAMES`) | wait for 0, or for one value (124 at most) | one more read that isn't it | unchanged |
  | `display.asm`'s `dprereq` | the range | `VCMAX` 100 or more: 131 passes as 130 does | unchanged |
  | the suite's `vsync`, tape 2's waits and clock, the ROM map's windows, the disk loader's tone | 124 or more, a fall (a new frame), bit 4 | the same as 130 | unchanged |

  The 8K standalone has no ANTIC check at all, so nothing there meets
  the one-cycle top but its frame kernel's waits (`WAITVC`, `WAITLAST`:
  one more read that isn't it, the row above). Task MR found this (Mike's
  ruling of 2026-12-13, "Yes, fix it", was to give the standalone V1's
  count rule): the standalone assembles `main.asm` with `DTBANK` =
  `DEADBK` = 0, so it includes `stageb.asm` and `show.asm` (with
  `frame.asm`) but never `stagea.asm`, which alone includes `ramcode.asm`
  and `chips.asm` (the dead banks `DEADBK`+2 to +4); its image (v0.15's
  too) has no `lda VCOUNT` and no compare with 130 or 155, and its screen
  shows the RAM rows, the verdict and the keys alone. V1's "the
  standalone keeps the exact two" rested on `.ifdef STANDALONE` blocks
  in `chips.asm` that no build assembled; task MR took them out
  (`chips.asm` now stops the build if `STANDALONE` is set), every image
  byte for byte the same, and `STD_MASKED` (`static_standalone_masked`)
  stays as it was: the standalone didn't change.
- **What still fails:** any top but 130 and 155 (a count that tops early
  or runs on; 131 and 156 are never a top that passes, only counted), a
  VCOUNT stuck at any value (no wrap), and GTIA's flag against the frame
  (a top of 130 with PAL's flag is GTIA's fault, as before). The fault core's VCOUNT
  faults (stuck at 0, at 200, topping at 128: `fault_inject.vhd`'s
  `F_VCOUNT`, which reads 128 for anything over it, 131 too) all fail as
  before. So do the four stuck data bits that meet the one-cycle top (the
  review's I1, its table of all 32 single-bit faults; `sim.py
  --vcountbit B=V`): NTSC bit 0 at 1 (130 reads 131: counted, the top
  129), NTSC bit 1 at 1 (129 reads 131, 7 or so a frame: counted, more
  than 4), PAL bit 0 at 0 (155 reads 154: the top 154, 156 counted) and
  PAL bit 1 at 0 (155 reads 153). On ff1b78b the two NTSC ones passed
  every time and the PAL ones on any try that landed on 156. Every other
  single stuck bit passes or fails as it did before V1 (a bit stuck at 0
  that 130 or 155 has at 0 leaves the top as it is, before V1 too). The
  fault core doesn't make these faults (it sticks data bits on the OS's,
  the cartridge's or the RAM's reads, or on every read, `F_BUS_STUCK0`/`1`,
  which the RAM test meets first; none on ANTIC's reads alone).
- **Checks** (`cyclestest.py`, the bench's `cyclestest` suite):
  `cyc-vcount-top`, the dead test from power-on with `--cycles` on the
  build's cartridge and the real OS, both machines, the reset hold moved a
  clock at a time (36 holds each: that moves `ch_v`'s reads against the
  frame; the runs that land come in clusters about 23 holds apart on the
  400/800 and 35 on the XL/XE), to its first results screen, its VCOUNT
  reads tapped (`Antic.read` in a `sim.py` run of its own: the PC of each
  read of 131): every run all four `OK` and `VCOUNT TOP 130  GTIA FLAG
  NTSC  TRIES 1`, and on each machine some run whose ANTIC check (`chips`
  to `ch_g`, any of stage A's banks) read 131. And `cyc-vcount-top-code`,
  the two checks' own code alone on `cycles.Antic`, each as it runs:
  stage A's RAM code (from its first bank's template) with DMA off, started 40
  clocks apart; `chipchk` (the chips' bank: test 2's since BB1, at the
  same place in its page) with the suite's screen up
  (`scr_on`'s list, DMACTL $22: the fix round 2, after the re-review's
  I2), started at every 3rd line pair of the frame and 5 offsets in it
  (220 starts on NTSC, 260 on PAL). NTSC and PAL (PAL: the same Antic
  with 312 lines). A good chip, every start: ANTIC passes in one try with
  the frame's top kept (130, 155) and GTIA's flag agreeing (the pass's
  label reached), and some start read 131 (156: the cycle sink's); its
  summary gives the highest count and its margin under the frames and one.
  Each of four stuck bits of VCOUNT's reads (NTSC's bit 0 or 1 at 1, at 4
  starts; PAL's bit 0 or 1 at 0, at 52, some reading 156), on both
  copies: every start ANTIC bad. Its runs share a process pool (about a
  minute here). And `deadtest.py`'s `c-vc-*` (the plain simulator, stage A's page
  read at 4 s): `--vcountbit 0=1` (ANTIC BAD, `VCOUNT TOP 129 ... TRIES
  3`), `1=1` and its XL/XE twin (`TOP 131`), the PAL ones' covers (`TOP
  154`, `153`: no one-cycle top here), `--vcountstuck 131` and, PAL, `156`
  (the review's M1: `TOP 131`, `156`, `TRIES 3`). RED on f6fe6ad's
  build (v0.16.11):
  `cyc-vcount-top`'s 400/800 at +6, +7, +8, +29, +31 `TRIES 2` and +30
  `TRIES 3`, its XL/XE at +7 to +11 `TRIES 2`; `cyc-vcount-top-code`'s
  stage A at starts 21-25 (NTSC) and 17, 30 (PAL), `chipchk` at 9, 17, 35
  and 15, 19, 41, all `TRIES 2`. GREEN: those read 131 and pass in one try
  (the XL/XE's now at +10 to +14: 16 bytes more of RAM code to copy move
  its phase), every run `TOP 130`. The mutants each fail their check:
  stage A's 131/156 branch taken out (`TRIES 2` and 3), its `dec R_VTOP`
  taken out (`GTIA BAD` beside `VCOUNT TOP 131 ... TRIES 1`: GTIA's exact
  flag check meets the one-cycle top), and the same two in `chipchk`.
  The fix round's: on ff1b78b's check code `c-vc-bit0-1`, `c-vc-bit1-1`
  and `-xl` FAIL (`ANTIC OK`, `TOP 130 ... TRIES 1`) and
  `cyc-vcount-top-code` FAILs all 8 fault groups (the NTSC ones passing
  in one try, the PAL ones on the starts that read 156); with the count
  rule they pass, and so do the good chip's runs (`cyc-vcount-top` every
  run `TRIES 1`, 131 read at the 400/800's +4, 8, 12, 21, 29 and the
  XL/XE's +5, 18, 27). The mutant "any top from 130 (155) on, with a
  wrap" fails `c-vc-bit1-1`, `-xl`, both PAL `c-vc-*` and six of
  `cyc-vcount-top-code`'s groups. The fix round 2's (the frames-and-one
  bound): a good chip's count at most 1 in every start of both copies,
  under its frames and one by 2 or more (`chipchk` on NTSC with the screen
  by 3). Its mutants: the fix round's first `chipchk` (fixed 4, ~24
  cycles a read, which locks to the frame) with a try 8% longer (`ldy
  #13`) fails `cyc-vcount-top-code` (two starts at line pair 120 read the
  blip 5 times in a try: `TRIES 2`), and the same with the frames and one
  passes the good chip; the bound with wraps counted as any step down
  (the ruling's literal counter) lets NTSC's bit 1 at 1 through (107
  steps a try): `c-vc-bit1-1`, `-xl` and both copies' groups of it in
  `cyc-vcount-top-code` fail. A fixed 4 on this round's loop can't be made
  to fail: with 2 to 6 cycles more a read its try is 3.9-4.6 frames, but
  no start read the blip more than twice (it doesn't lock to the frame).
  The lockstep `ls-l2-ras` (run by name) passes with V1's cartridge: its
  ANTIC check reads 131 in its first try, as v0.16.9's did, and row 14
  reads `VCOUNT TOP 130 ... TRIES 1` as `sim.py` alone's. (A first
  version that showed the top as read, its code the same up to the check,
  failed it on that row alone, `TOP 131` against 130: the top a passing
  try shows is the frame's, so a run's screen doesn't hang on where its
  reads fell.) With the count rule it passes again (row 14 `VCOUNT TOP
  130 ... TRIES 1`, the bus sim's PASS), and with the frames-and-one
  bound again (row 14 `TOP 130 ... TRIES 1`, the bus sim's PASS).
- **Room:** stage A's RAM code 4,486 -> 4,525 bytes (stage A's banks
  7-9, 110 -> 71 free before the font), the chips' bank 6,459 -> 6,430.

#### The page's rows (row.asm)

The one-page plan (`docs/superpowers/plans/2026-12-24-one-page.md`): the dead
test is one page, a line a part. `rows.txt` is its table; `row.asm` is its one
engine, assembled once a row (`ROW`, bank `ROWB` + the row). A row's bank
tests its part (`RT_<row>`, a macro that ends with the line's index in the
row's table in Y and the part of the table in X), sends its line on the serial
console, shows it in its own place on the page for 3 s (180 frames: 3.6 s on
PAL), says it on the TV and again on the console speaker, and goes on to the
next bank. A row not on this machine's page (`ROWOFF`) is passed over. So far the PIA's, ANTIC's,
GTIA's and POKEY's rows have tests; another's bank goes straight on. They run
at the start of every round, before the RAM test (`main.asm`'s `rd_go`; the
last comes back at phase 2, `ph_2`).

- **No RAM.** S = $80 | r, the result, for the whole row; Y = the row, the
  pass and the place in the phrase while a word plays; nothing else is kept,
  and nothing in the PIA. Until a store is chosen (Task 6) every line is the
  no-store page's: its names, its one line, `FAULT: RAM`, `NO GO ON: BANK 1
  BAD`, on a good machine too.
- **A line is picked by its index**, one way for every row (`rl_*`,
  `mkrows.py`): the display-list fragment, the address, the colour and r, the
  result's number for the words, which takes the index's place in S only when
  the line has been shown. A chip's index is its r; a RAM row's is the mask of
  its bad bits (`RPART`), in three banks, `PART` 0-2, of the same source: no
  bank holds 256 lines. A part's bank only sends and shows the line.
- **Keys.** A key pressed from the row's first word on ends its words, on both
  outputs, when the word it comes in is over; one held since before doesn't. It
  is POKEY's own latch (IRQEN bit 6, IRQST bit 6, the IRQ masked), so nothing is
  remembered. SKCTL = 0, how POKEY is asked whether it is there, restarts the
  key scan, and a held key then latches again within two scans (8.2 ms): so the
  row's bank asks once, before its words, waits 8.6 ms, and only then turns the
  latch on. With POKEY out the speaker's words alone.
- **To add a row:** its `RT_<row>` macro in `row.asm`; its lines, words,
  machine and crumb are `rows.txt`'s, and the build finds the macro.
- **The picture.** The names' page is a display list ANTIC runs by itself, one
  for each machine; each frame the CPU turns ANTIC to the result's line in the
  row above it and back in it.
- **The machine** (`MACH`) is told from the OS's own bytes, with no PIA: bit 5
  of the NMI vector's high byte, and for the four 400/800 OSes made for an
  XL/XE the NOPs at $E6E7. Tried on every OS in `roms.txt`.
- **ANTIC bad: words alone,** but for ANTIC's own row, which has a list with
  its bad line in it that ANTIC runs by itself, with no colours, for about 3 s
  by the CPU's count: seen wherever ANTIC still draws. Each row asks for itself. "ANTIC out" is the
  fault core's, or an ANTIC that makes the CPU's clock and answers no read; a
  pulled ANTIC stops the CPU, on an XL/XE too, and the cartridge never runs.
- **The PIA** (`RT_PIA`): `P_PIAF`; a wrong read that is no select line's is
  NOT THERE where $D303 varies (8 of 16 pairs of reads or more) or reads $FF
  or $D3, a bus with nothing on it, else REGISTERS.
- **GTIA NOT THERE** (`RT_GTIA`, first): bits 4-7 of its collision
  registers, which always read 0, are not 0 (four looks).
- **Checks:** `op-{800,xl}-{pia,antic,gtia,pokey,good,late}-line*`, each a whole
  round of rows: the page, the colours, which output plays each word, the serial
  line; `op-{800,xl}-on*`, the rows and then the way on to the suite;
  `op-line-index`, the engine over all 256 masks (`rowproof.asm`, in no image);
  `op-mach`, the machine told on every OS in `roms.txt`; `op-pia-there`;
  `op-{800,xl}-held*` (a key held from power-on: every word said);
  `op-rowkey-*` (a new press in each word, and between the passes);
  `op-row-regs` (no RAM, no stack); `op-word-regs`.

#### The ROM phase (8 Mbit, no RAM)

Design: `docs/superpowers/specs/2026-11-24-rom-id-design.md` (and its "As
built" note); plan: `docs/superpowers/plans/2026-11-24-rom-id.md`. With
no RAM anywhere (DDRA, DDRB and S all nonzero) the show bank, after the
spoken fault, goes to `rid_go`. The ROM
phase is a list of turns, each one region of the OS ROM (the chips' turns
went with the one-page plan's Task 3: [the page's rows](#the-pages-rows-rowasm)): its
line in row 9 for ~1.5 s, then spoken (the screen off), then the line
again for ~3 s (the hold); after the last turn, the next round (`RIDEND`:
`DEADBK`'s `round`, the RAM test again, then the console bank and the show
bank's tune; the flow-first plan's Task 2: it was the show bank's phase 0,
through the console bank). Nothing is kept between turns: each reads all
it needs again. A round takes 49.69 s on a 400/800 and 55.82 s on an
XL/XE in the simulator, `DEADBK` to `DEADBK` with the RAM test (45.8 and
52.0 s before Task 2 and the signals' tasks, without it; 24.7 and 27.9 s
before the hold).

- **Its state.** PACTL bit 1 set marks it (`RIDGO` sets it, the next
  round's cold start clears it): `spk_n` sends a word's node to the speech bank when it and
  DDRA, DDRB and S all say so. The RAM results stay in S, DDRA, DDRB and
  the PACTL/PBCTL bit 0s throughout (the PIA's check puts DDRA and DDRB
  back). A, X and Y are the working storage; which bank runs, and which
  copy of the code, carries the rest. Node 1 (Y = 1) is the word
  player's "a key stopped it" (PBCTL bit 1 until the flow-first plan's
  Task 8).
- **Banks.** A turn goes bank to bank through the tail's XBANK ($BFF0:
  `sta $D500,x` / `jmp $A003`; A and Y kept), always entering a bank at
  its $A003. `romid/common.asm` (in every ROMID bank: symbols and macros
  only) has the turn list (`RID1XL`, `RID1800`, `RIDNX_<T>`, and the turns'
  numbers for A, `RID1XLT`, `RID1800T`, `RIDNT_<T>`: the go bank's), `RIDGO`
  and `RIDEND`.
- **The machine test** runs before the first turn, every round: `RIDGO`
  goes to the `MCH` chain (read banks with no turn of their own:
  `RIDFB_MCH`): p1 and p2 of $F000-$F7FF, then `logic.asm`'s `RMKEY`
  (the $F000 chip) and `RMC0` ($C000-$CFFF, a bank of its own), which
  goes on to the machine's first turn (its first bank, with A = its
  number: for a ROM turn the go bank). It decides in this order:
  1. p1 and p2 of $F000-$F7FF are a listed XL/XE image's (`romid.asm`'s
     `rm_x_*`): an XL/XE, whatever $C000 reads.
  2. Else it is a 400/800 only when $C000-$CFFF reads one of:
     - RAM (the byte at $C000 takes a write and is put back: a 64K
       upgrade);
     - every byte its address's high byte (the simulator's default empty
       read);
     - unsteady in all eight bits, a real 800's floating bus (Mike's:
       the ROM map's `BITS VARY 0-7`). With no RAM there is nowhere to
       gather the bits, so `RMBIT` asks one question at a time, nine
       copies of a loop: first, does any byte of the 4K read differently
       twice at all (no: steady data, on to the next test); then for
       each bit, some byte must read differently twice in that bit. A
       bit that never does, after a difference was seen, is an XL/XE at
       once (unsteady in only some bits): such data never reaches the
       next test's CRC-8s, which read each byte once and would take it
       for a listed chip's about 6 times in 65536;
     - a listed $E000 chip's 4K (p1 and p2 by shifts in A, against
       `r8_E0_*`), and this only when $F000-$F7FF is a listed 400/800
       $F000 chip's lower half (`rm_8_*`): that chip in the math socket,
       the only one of Atari's three that answers at $C000-$CFFF.
  3. Anything else is an XL/XE: steady $FF (an XL/XE reads $FF where
     nothing answers), steady $00, other steady data, or data unsteady
     in only some bits. This holds whatever $F000-$F7FF is: an XL/XE
     whose 16K chip holds a 400/800 OS (a "translator" ROM: `_sysroms`
     has two, 537B7D48 and FEFAF2C8, neither in the list) has a 400/800
     chip's bytes there, and as a 400/800 its three lines would say PASS.

  $F000-$F7FF is the half a 400/800's start runs in (rev B starts at
  $F125 using only $F000-$F7FF and the vector; rev A also reads
  $E477-$E479), so a 400/800 that started the cartridge reads it right,
  and it is the clean half when a chip in the math socket fights the
  $F000 chip at $F800-$FFFF. No pair is in both lists (`mkromid.py
  --check`). Every wrong guess lands on the XL/XE side, where a machine
  that is not that listed XL/XE chip can't get a PASS: a 400/800 board
  whose $C000 reads none of step 2's (an unlisted chip in the math
  socket, a bus that reads steady $FF) shows the XL/XE's four lines,
  `UNKNOWN` or the region's own fault.

  $C000 alone (v0.15's `rp_m` test: RAM, or page
  $C0 its own number, = a 400/800) is wrong on a real 800: Mike's reads
  varying data at $C000-$CFFF with every chip at home, and the $E000
  chip's ROM there with that chip in the math socket. So v0.15's
  no-RAM chip phase took a real 800 for an XL/XE (one `OS XL/XE` line,
  `UNKNOWN`); in the simulator's default reads it did not show.
- **The turns** (`build.py`'s `RIDTURNS`; `T_<T>` their numbers): XL/XE
  `XC0 XD8 XE0 XF0` (turns 0-3: a turn's number goes in two bits of Y),
  400/800 `OD8 OE0 OF0`.
- **Each turn's table.** Turn T's lines r = 0, 1, ... are
  `romtext.txt`'s `R<T> L<r>` (`mkromid.py`; `romidsym.asm` numbers them,
  `RT_<T>_*`): a ROM turn's candidates k, Atari first (`PASS`, then
  `NOT ATARI`), then `UNKNOWN`, `NOT THERE`, `UNSTABLE`, `BAD BIT 0`-`7`,
  and on OE0/OF0 `WRONG SET` per Atari set and `SWAP` per candidate of
  the other socket. Each
  display bank holds its own turn's lines, `rtfl`/`rtfh` (row 9's
  fragment by r) and its phrases' start (`build/rtext.asm`).
- **A ROM turn's reads** (`romid/logic.asm`'s macros; p1 = the CRC-8 with
  polynomial $07, p2 with $1D, `crc = table[crc EOR byte]` in the ROM's
  own byte order). Its first steps (`R8GO`, `RXGO`, both through `RGCHK`;
  in the go bank, the seven ROM turns' one, picked by A: BB2)
  read its own region with small loops (Y the byte index): p1 a floating
  bus's, and the region not full (OR not $FF, or AND not $00: real code
  always is), `NOT THERE`; each byte read twice, `UNSTABLE` if they
  differ; the OR and the AND, `BAD BIT n` (the lowest bit never 1, else
  never 0). Then unrolled chains (`EOR $hhll / TAX / LDA table,X` a
  byte, Y kept) in banks of their own:
  - 400/800: p2 of the socket (Y = p1), then `R8KEY1`/`R8KEY2`: (p1, p2)
    names candidate k of the socket's list, or (OE0/OF0) of the other
    socket's (`SWAP`), else `UNKNOWN`; an Atari set k goes on to p1 of the
    other socket (Y = k), `R8WSET`: set k's chip there, `PASS`; else
    that p1 is looked up in the Atari sets' p1s (the socket's list's
    first entries, 4 today: `RT_<T>_SWAP0-RT_<T>_WSET0`, the count
    `R8KEY2` uses; X counts down, Y stays k): another set's, `WRONG SET`
    (a mixed board: `rid8-wset`); no set's (the socket empty, its chip
    bad, a replacement or unlisted), line k, `PASS`, and the other
    socket's own turn names it (FX11: `rid8-nochip-f`, `-noise`,
    `rid8-flaky-f`, `rid8-flaky-e`, `rid8-mix-repl`). The lookup is by p1 alone, one
    CRC-8: a random p1 is another set's 3 times in 256, and then the
    line still says `WRONG SET` for that round. The FP chip ($D800) is
    judged on its own.
  - XL/XE: p1 and p2 of $C000, the key region (both CRCs of $C000 alone
    tell the 24 candidates apart: `mkromid.py --check`), the turn's own;
    `RXKEY`: they name candidate k, and Y = turn<<5 | k goes on to the
    shared chains, `XSH` (the four turns'): p1 and p2 of $D800, $E000 and
    $F000, each ending in `RXCMP` (not candidate k's: Y bit 7 set); the
    last, `RXEND`, sends Y's turn's display bank line k, or `UNKNOWN` if
    bit 7 is set. So a chip with any region that disagrees is `UNKNOWN`
    on every region whose own reads say nothing more; no candidate:
    `UNKNOWN`.
- **A display bank** (`romid/turn.asm`, one per turn, `RIDTURN`) is
  entered with Y = r and runs the frame
  kernel with line r in row 9 for ~1.5 s (`rid_sh`; POKEY's timers 1+2
  joined at 15 kHz, `T_SHOW`: `lineshow.asm`'s `KTIMER`; before the
  flow-first plan's Task 10, voices 3+4). Then `rd_v`, the voice probe,
  and `rd_n`: ANTIC on the title
  row alone (`SETDL dtop`: the hold's first frame shows nothing stray),
  and the turn's phrase. The phrase's end brings the bank back in with
  Y = $80 + r: **the hold** (`rid_hd`), the same screen with line r for
  ~3 s (`T_HOLD`), then the turn's end node, `RIDTD`, to the speech bank:
  the next turn. Bit 7 of Y is all that tells the hold from the first
  showing (the timer's end goes by it); bit 6, while the kernel shows
  the line, is the turn's fresh bit (the flow-first plan's Task 9: `ROW9`
  reads the line's tables at Y's bits 0-5). In both, OPTION or up turns
  the screen off while held, SELECT or down goes to `RIDEND` (the round
  again: the RAM test, then the tune), the sticks only after `P_PIAF`
  passes (`rdisp`); with bank 1 proved a fresh key, START or fire goes on
  (`GOON`: see "The turns after a bad-PIA round" above), never without
  it. The screen (call C9): the title, line r in row 9, over-voltage's
  verdict in row 20, the keys row; no RAM row.
  With an input already held when the phrase would start (`ANYKEY`: the
  word player's own stops) there is no phrase: `rd_h` goes straight to
  the hold, the line still up (4.5 s in all, as a spoken line's), so a
  stuck key can't hold the turns on one turn.
- **The two ways to show a line** (the flow-first plan's Task 10, built
  as the POKEY-out plan's Task P1; the more design's "The two ways to
  show a line"; `lineshow.asm`, `probe.asm`). Before v0.16.2 a turn was
  timed on timers 3+4 and waited on IRQST bit 2: with POKEY gone on an
  XL/XE's $FF bus it never ended, and on a varying bus it ended in a
  frame or two.
  - **The clock probe**, in `rid_sh` before each show (the line's ~1.5 s
    and its hold): `P_FRAME`, then `P_TIMER` (and since the flow-first
    plan's Task 11 `P_TIMER2`: the line's time is timers 1+2).
    - `P_FRAME fail` (A, X): VCOUNT read nine times back to back, all
      equal (32 tries); a line sync, X = VCOUNT; then, two line syncs a
      try and one read of VCOUNT (256 tries where it stood; those where
      X follows are not counted), until X is 100 or more; then the same
      (256 tries) until the frame ends. A stuck VCOUNT, a bus that reads
      $D4 or $FF and a varying bus all fail. It takes up to 1.3 frames
      when it passes, 33 ms when VCOUNT is stuck, under 80 ms at
      worst.
      - **The single-read rule** (v0.16.4): a try reads VCOUNT once,
        with `inx / sta WSYNC / sta WSYNC / cpx VCOUNT`.
        - Equal (X + 1): X follows it.
        - More than X + 1: a miss.
        - X or less: it stood, and X goes back. In the last step a
          second read then goes into X: under 8, the next frame began
          (the pass); under 100, a miss; else X is that reading.
      - **Step 2's count** (v0.16.5; fix round 3, finding 1: the core
        offers 16x, `Atari800.sv:118`). From the frame's top the climb
        to 100 is 200 lines. From 4x on a try is one line, and at 16x
        sometimes none (its stores run before the last try's wait: the
        same line read again). Counting every try, 16x used up to 222
        of 256. Now only the tries where VCOUNT stood are counted (the
        borrow of an `sbc #0`: 0 bytes); the ones where X follows are
        100 at most. By the simulator's model, on a display bank's own
        bytes from starts across the frame, step 2 uses at most 0
        stands of 256 at 1x, 50 at 2x (two tries in three are one line
        there), 100 at 4x, 101 at 8x and 135 at 16x: 120 left at 16x,
        where 34 were. `pl-frame-turbo` wants a
        quarter (64) left at every speed. A stuck VCOUNT still fails
        after 256 tries (33 ms); a VCOUNT that climbs as slowly as it
        may and then stops takes up to 356 + 256 tries, under 80 ms.
      - **Why one read.** The CPU goes on from WSYNC at cycle 105 and
        VCOUNT steps at cycle 111 (the MiSTer core's `antic.vhdl:1024`
        and `:1038`; Altirra's kernel, `Shared/vbi.s:367` and `:468`).
        Two reads a try can fall on either side of the step.
        - v0.16.2 read at about cycles 107 and 115, and failed on
          about every second show of a good machine.
        - v0.16.3 waited six NOPs (`PFNOP`): cycles 5 and 13 of the
          next line at 1x. With the MiSTer's turbo the same NOPs put
          the reads at 111.0 to 111.5 and 115 at 2x (the first on the
          step's own cycle), 108 to 108.75 and 110 to 110.75 at 4x.
        - One read can't be split, and it comes right after the line
          syncs: by the simulator's model cycle 107 at 1x, 105.5 to
          106.5 at 2x, 105 to 105.75 at 4x, 107.4 to 109.5 at 8x, 105
          to 107.5 at 16x, all before the step. The NOPs are gone (21
          bytes back in each of the 11 display banks).
        - Where a try is one line (from 4x on; at 2x when the second
          store's write falls on the wait's first cycle) a read that
          fell after the step now and then would be X + 1 a try early
          and X the next try: no miss. Where a try is two lines (1x,
          the other tries at 2x) VCOUNT steps every try and such a
          read would be X + 2, a miss: there the margin is the
          safety, the reads 4 cycles or more before the step (fix
          round 3, M1).
      - **What it gives up.** Only A and X are free (Y is the line),
        and A is the count, so "X or less" can't be told from "X"
        without a second read. Where VCOUNT steps every try (two-line
        tries: 1x, a third of the tries at 2x) a low read leaves X behind and the next
        read is X + 2, a miss: nothing lost. A low read passes only
        where X can catch up: step 2 where tries are one line (VCOUNT
        stands every second try) and step 3, whose second read seeds
        X again (fix round 3, M3). One that ever reads high fails.
      - **The simulator.** `sim.py --realline` has the timing, with
        `--turbo` too: the core holds the CPU only from the second
        ANTIC cycle after the WSYNC write (`antic.vhdl:1695-1698`), so
        N to 2N - 1 CPU cycles run before the wait at N times
        (`shared_enable.vhdl:151`), 1 at 1x. From 4x on a second
        WSYNC store right after the first runs before the wait: the
        two are one line sync, and a try is one line. A write cycle is
        never held (`cpu.vhd:118`, `not_rdy <= not(rdy) and not(we)`):
        a store whose write falls on the wait's first cycle goes
        through and the wait starts on the next read (fix round 3, M2;
        `static_bus` pins it at 2x, where the second store's write
        lands there when the first one's fell on an ANTIC cycle's first
        CPU cycle). The model's limits (M5): it runs N whole CPU cycles
        to an ANTIC cycle, while the core stretches a CPU cycle on a
        memory wait (`shared_enable.vhdl:151-152`), and the release at
        cycle 105's exact clock is not pinned.
      - **The checks.** `pl-good-real`, `-xl-real`, `pl-vc0-real`, and
        at the turbo `pl-good-real-turbo2`, `-turbo4`, `-turbo8`,
        `pl-good-xl-real-turbo2` (the bank rule alone: the simulator's
        picture of the kernel's screen says nothing there; since fix
        round 3, M4, the rule fails on a log with no bank entered in its
        window, or a build with no plain banks: `static_bankrule`), and
        `pl-frame-turbo`: `P_FRAME` alone from a display bank's bytes at
        1x to 16x (above). There is no whole run at 16x: POKEY's probes
        reject a good POKEY there first, so the turns never reach
        `P_FRAME`, and the run, 16 times the CPU's steps, stops at
        `sim.py`'s step limit by 65 s. The turbo four are covers:
        v0.16.3's P_FRAME passes them on this model too, because a
        read on cycle 111.0 counts as after the step. With the step
        half a cycle later (tried by hand, not a check) v0.16.3's
        fails at 2x and v0.16.4's doesn't. The default (no
        `--realline`) still puts WSYNC and VCOUNT at a line's start.
      `P_POKEY0` runs before it
      (fix round 1, finding 3): a POKEY that isn't there, but whose
      timer bit reads as one that runs, never gets the kernel show,
      whose `rdisp` reads SELECT, OPTION and the sticks. No simulator
      model has such a bus, so no check runs it.
    - Both pass: **the kernel show**. `KSETUP` (the chips, the show
      bank's too: its bytes there are as they were), `KTIMER count`:
      timers 1+2 joined at 15 kHz count the line (IRQST bit 1), timer 4
      alone is a heartbeat of 160 lines, 10.2 ms (IRQST bit 2); all
      voices silent, STIMER before IRQEN $06 (gap M0-33). Then the
      frames, and after each `rdisp`: the keys, then `KBEAT rs_pl, 4,
      2, frame`: the heartbeat first (its bit reads 0, and 1 with its
      IRQEN bit cleared; IRQEN put back), then the time (1: another
      frame; 0 on 8 reads and 1 with its IRQEN bit cleared: up). Any
      other reading is a miss: the plain show, the line's time from its
      start. An XL/XE's $FF fails the heartbeat at the next frame; a
      varying bus passes the heartbeat one frame in four and then calls
      the time up about 1 time in 2^9, so a line never ends early.
    - Either fails: **the plain show** (`rs_pl`), in the turn's plain
      bank.
  - **The plain banks** (`romid/plain.asm`, by `main.asm` with
    `RIDPLAIN`; `build.py`'s `plain_banks`, `plain_asm`,
    `build/ptext.asm`; `RIDPB_<n>` in `build/ridbanks.asm`, after the
    console bank: banks 89-94, so the word banks, the chips' bank, test
    2's and SPKBK moved up by 6; 89-95 since the specific-diagnoses plan's
    Task D2; 28-48 now, after the reader's bank, packed `PLAINLINES` to a
    bank in the turns' order: the three-ways plan's Task 5, whose section
    has the lines' lists as they are now, one a set of ways, the line
    under the title). The plan put the plain show in each
    display bank (`rpl`/`rph` in `build/rtext.asm`); an XL/XE turn's
    display bank has 1.1K free, and its 35 lines' lists alone are 700
    bytes, so it has banks of its own (cartridge banks are free), each
    with its own copy of its turns' lines: `[XC0] [XD8] [XE0] [XF0]
    [OD8 OE0] [OF0 ANT GTI] [POK PIA]` (one XL/XE turn a bank: the
    POKEY-out plan's Task P2 adds a second list a line; POKEY's 15 lines,
    its parts', a bank with the PIA's since Task D2).
    - A line there was its 40 bytes and a 20-byte display list: three
      blank groups, the title row (`scr`), eight blank rows, the line in
      row 9, a jump back to its own start (since the three-ways plan's
      Task 5: 18 lists of 19 bytes, one a set of ways: the title, the
      line, a blank row, the set's two rows). Tables by g, the line's
      number in the bank (`RIDPOFF` + r, under 128): `pll`/`plh` the
      list, `plb` the turn's display bank, `plr` r.
    - Entered at $A003 with Y = g (bit 7: the hold). `PSON`, then
      `PS_N1` (4) or `PS_N2` (8) copies of `PSTURN`, each followed by
      `PS_KEYS`; then ANTIC on `dtop` (the title row alone, at the same
      address in every display bank and plain bank: `DTOPAT`; the build
      stops if the display banks' differ), and back to the display bank
      with Y = $40 + r (`rid_in`: the voice probe, `rd_v`) or $C0 + r
      (the hold is over: `rd_x`). So a turn has 64 lines at most
      (`rid_lines` stops the build).
    - `PSTURN`: X 256 times round an 8-bit shift register in A (`asl`,
      `eor #$1D` on a carry: 255 steps; no `adc` or `sbc`): 687,112
      cycles, 0.384 s. The time is the number of copies that run, never
      a register (p1's call P14). Measured in the simulator (which
      takes no cycles for ANTIC's fetches: the same with ANTIC drawing
      and with none): `PS_N1` 1.54 s, `PS_N2` 3.07 s; an unspoken turn
      4.69 s from its display bank's entry to the next turn's.
    - `PS_KEYS`: SELECT, `RIDEND`; OPTION, the screen off while held.
      The console keys only: a plain bank writes nothing to the PIA.
      (Since the three-ways plan's Task 5 the look is `WAYS3`, the three
      ways with their probes, the PIA's too, in a loop of four turns
      counted in Y's bits 4-7, and with bank 1 proved it goes on:
      [The turns' readers](#the-turns-readers-three-ways-the-three-ways-plans-task-5).)
    - **POKEY out** (the POKEY-out plan's Task P2): `pl_in` asks
      `P_POKEYOUT` first. Out: the line's other list (`pol`/`poh`: the
      same, then twelve blank rows and row 22's notice, `pkout`, the
      bank's copy of `text.txt`'s `KEYS OUT`; 35 bytes) and the same
      copies of `PSTURN` with no `PS_KEYS` (`pl_o`, `pl_oh`): which code
      runs is the "no input" way. (Since Task 5 only with bank 1 not
      proved; with it proved the ordinary looks, the keyboard unread by
      C5.)
  - **The voice probe** (`rd_v`, before a phrase): `P_POKEY0`, then
    `P_LINE` (or, either failing, `P_WSYNC`: Task 12, below), then no key
    without SHIFT held (C7's read; `ANYKEY` before Task 12), then where
    the phrase's state is kept (`rd_vf`): with bank 1 proved in its page
    (`R_TPG`, no PIA asked: [the turns always
    talk](#the-turns-always-talk-ruling-t12-6-task-at1)); with it not
    proved in the PIA, so only with the PIA good (`P_PIAF`, since the
    flow-first plan's Task 8: every word comes back through the show
    bank's `spk_n`, which sends it on to `NOPIABK` with the PIA bad, where
    a turn's node would be taken for its own; the PIA's turn hands its
    phrase to `NOPIABK` then, `NP_PIA`). (Until task AT1 a turn spoke with
    no RAM anywhere alone: fix round 1's finding 4, ruling T12-2.)
    `P_LINE fail`
    (A, X): timers 1+2 joined at 15 kHz, a count of 40 (41 lines),
    STIMER, IRQEN bit 1; after 32 line syncs IRQST bit 1 reads 1 (4
    reads), after 16 more 0 (4 reads). It times WSYNC on POKEY, not on
    VCOUNT (call C6), so a stuck VCOUNT still gets its words, and it is
    on timers 1+2, so a dead timer 4 does too. A miss: no phrase,
    straight to the hold.
  - `P_TIMER2 fail` (A, X): `P_TIMER`'s four rules on timer 2 alone
    (AUDCTL 0, AUDF2 63, IRQEN and IRQST bit 1). The out rule uses it.
- **POKEY out: the dead test stays and loops by itself, reading no
  input** (ruling F14; the design
  `docs/superpowers/specs/2026-12-11-pokey-out-cycle-design.md`, built
  cut down by the POKEY-out plan's Task P2, v0.16.2). With POKEY out the
  suite's keyboard reads the empty bus, and every input may read as
  pressed. **Revised by Mike's ruling F14-2** (2026-12-19, task POG on
  `romloop`: "with pokey out the floating buss makes the keyboard go
  crazy and can't go forward without checking that"): only the keyboard
  is never read; START and fire (GTIA's, behind `P_GTIA`) and the stick
  (the PIA's, behind `P_PIAF`) are, and with bank 1 proved a press goes
  on to the suite, which runs with POKEY out (its `inboot` trusts the
  keyboard only by C5: `INOK` 6; tests 2 and 5 `NOT TESTED (POKEY)`).
  Every way an input is read with POKEY out, as built:
  - **The round's start** (`main.asm`'s `rd_in`): `P_POKEYOUT rd_c`: out,
    no key read; START, fire (`P_GTIA`) and stick 1 (the round's `P_PIAF`)
    sampled as with POKEY there: one held, the friendly warning.
  - **Stage A's sample** (`spkbank2.asm`'s `s2_hd`, bank 1 proved):
    `R_POKPARTS` bit 0 (not there): `bcs s2_hc`, no key; START and fire
    after `P_GTIA`, stick 1 after `P_PIAF`, into `R_STUCK` and `HELD:`.
  - **The speaker's round** (`spkbank.asm`'s `spk_k`, between beeps):
    `P_PIAF` (the sticks), then `P_POKEYOUT sq_kb`: out, with bank 1
    proved, C 0 (the keyboard untrusted: no SKSTAT read) and V 1 (`bit
    sp_dl`: a stick's left or right goes on, the last resort's own way,
    GTIA answering or not), then `P_GTIA` as with POKEY there: START or
    fire goes on (`PRESS`, Y bit 7: seen up since), held ones dropped by
    `R_STUCK`; the stick's down and up SELECT and OPTION as before. With
    bank 1 not proved nothing is read (`sq_ko`: F14's loop, row 22's
    notice). SPKNPBK (the PIA bad) the same with no stick. The beeps' own
    looks need Y bit 7, which only a look where `P_GTIA` passed sets.
  - **The results page** (`conbank.asm`'s `KEYPICK`): bank 1 proved and
    POKEY out: C5 fails, so C18's `START=GO ON  SELECT=TONES
    OPTION=FLASH`; bank 1 not proved: `P_POKEYOUT`, out: F14's notice,
    there: `NO GO (BANK 1)`.
  - **The turns** (the plain show, `romid/plain.asm`'s `pl_o`): read
    nothing, as F14 had them, with its notice (`POKEY OUT: NO KEYS, IT
    LOOPS BY ITSELF`): a press goes on only in the code (the next round's,
    from the turns). `rd_vk`'s C7 look before a no-RAM phrase reads SKSTAT
    (three $FB running: about 1 time in 2^24 a look on a varying bus): a
    phrase left out, never a press.
  - **The words** (`speak.asm`'s `WPAGE`, the speaker's pass): C7's look
    after each plain byte reads SKSTAT on POKEY's bus: on a varying bus
    (a 400/800's, a 130XE's) three $FB running about 1 time in 2^24 a
    look, so now and then a word stops; with RAM that only cuts the
    phrase (`spdone`'s `P_TIMER` fails: `sd_nt`, no go-on), with no RAM a
    turn's stopped word starts the turns again (`rspeak.asm`'s `rv_k`):
    bounded, never a go-on; an XL/XE's $FF never. (The word banks have
    28-1,000 bytes free; a look of its own with POKEY out is a word-bank
    change, left for Mike's three-ways rule.)
  - **The hand-over** (`main.asm`): no gate (POKEY's went: no `ho_out`;
    `static_handover`). Every key read on the way there asks C5 at that
    look (an empty bus fails it: an XL/XE's $FF fails `P_TIMER2`, a varying
    one passes both about 1 time in 2^64, the out rule's own odds), the
    speaker's round the out rule before it.
  - **The door** (`s2_dr`): `P_POKEYOUT` first, the round always: nothing
    goes on by itself with POKEY out (no F1, no F6).
  - Checks: `pog-start`, `-fire`, `-left`, `-right` (and `-xl`: a press at
    10 s in the code goes on, RED on v0.16.28), `pog-held`, `-left` (START
    and fire held from power-on: the warning, `HELD: START FIRE`, no
    hand-over; the stick still goes on), `in-last` (GTIA out too, BUS800:
    the stick goes on), `pog-float-800-s1..3`, `-xe-s1..3` (the keyboard's
    bus, nothing pressed: no hand-over, no `HELD:`, no warning),
    `pog-nogtia-noise-s1..3` (GTIA out too, BUS800: no hand-over),
    `pog-none` (all three out: the loop), `pog-noram` (no RAM: the loop),
    `pog-suite-800-s1..3`, `-xe-s1..3` (the suite after it: `INOK` 6, no
    menu walked, no test run by the bus), `pk-out-start` (a press in a
    turn: nothing). Mutants: the keyboard read with POKEY out (`sq_kr`'s
    `clc` -> `sec`), START read before `P_GTIA` (`sq_kb` past it).
  - **The out rule** (`probe.asm`'s `P_POKEYOUT out`, A and X; call D1):
    out when `P_POKEY0` fails; out too when it passes but RANDOM reads
    the same 17 times with SKCTL 3, `P_TIMER` fails and `P_TIMER2`
    fails (an XL/XE's bus, steady $FF); otherwise POKEY is there and
    the macro falls through. `--nopokey` and `--nopokeyat` are out;
    `--pokeyt4dead` (RANDOM changes), `--pokeydead` (its timers run)
    and the two together (timer 2 runs) are not. It takes under 0.3 ms
    on a POKEY with RANDOM working and on a varying bus, up to 17 ms on
    a $FF bus (both timers' 256 tries). Nothing carries "out" from bank
    to bank: each place that needs it asks again, so a POKEY that comes
    and goes is judged where it matters.
  - **The round** (`spkbank.asm`): the show bank's probes fail as
    before and `SPKBK` takes the round. `sq_go` asks `P_POKEYOUT`:
    - there: `sp_dl` (the title and SPKLINE), the keys read, as before;
    - out: `sq_o`: `P_PIAF`, then the RAM's line picked as
      `console.asm`'s `CONRAM1` picks the serial's (`SPRBIT`; 28
      ready-made lines and their display lists in `build/dtextspk.asm`,
      `build.py`'s `spk_ram_asm`, `sp_rl`/`sp_rh`): the title, SPKLINE,
      the RAM line in row 9, row 22's notice. With the PIA bad, `sp_dlo`:
      no RAM line (banks 2 and 3's results are in the PIA).
    - `spk_k`, between beeps, asks `P_POKEYOUT` before any read: out,
      `sq_ko`, the next position, nothing read. Y bit 7 is then never
      set, so the beeps' own looks (SPKTONE, `spk_sil`) read nothing
      either. (A POKEY lost in the middle of a round keeps a bit 7 set
      before: a look that then reads START or fire down comes to `spk_k`
      since Task 13's review I3, whose `P_POKEYOUT` sends it to `sq_ko`,
      the beep cut and nothing read, so a START held there cuts each
      beep at its first look until it is let go; before, the look went to
      `handover`, whose gate sent it to the next round. The code's end
      asks again: SPKBK2.) (Y bit 6 stays free for Task 13, so "out" is
      not kept in Y: `static_ybit6`.) It asks, and reads the keys, once a position,
      after the note (before Task P2 the keys were read after the gap
      too): on a $FF bus the probe takes 17 ms, and twice a position it
      made each gap 35 ms longer, past `spknotes`' two frames
      (`spk-code-b2d4-xl`).
    - `spk_end` asks `P_POKEYOUT`: out, `sq_eo`: `P_PIAF`; good, `RIDGO`
      (the ROM phase's turns, with the RAM good too: an exception to F3
      for POKEY out); bad, the next round as before (F5: a bad-PIA round
      keeps no state in the PIA; its turns are Tasks 8-9's).
  - **The turns**: each display bank's clock probe fails (`P_TIMER`),
    so every line is on the plain show; the plain bank's `pl_in` asks
    `P_POKEYOUT` and reads nothing (above). `rd_v`'s voice probe fails
    before its `ANYKEY`, so no input is read there either; `rdisp`'s
    keys are the kernel show's, never reached. After the last turn
    `RIDEND`: the next round.
  - **The hand-over's gate** (until F14-2; `main.asm`'s `handover`, in
    the show bank, `SPKBK`, `NOPIABK` and `SPKNPBK`): `P_POKEYOUT ho_out`
    (the PIA's gate after it went with the flow-first plan's Task 8).
    `ho_out` was the next round, for a POKEY lost between the round's
    probes and a press (`pk-late-pass-xl`). Gone with Mike's ruling F14-2
    (above).
  - **A known gap until Task 11** (`pk-late-pass-xl-nokey`): on an
    XL/XE's $FF bus a POKEY lost in a pass's hold left the pass up until
    START or fire. Task 11's heartbeat cured it (below).
  - **Not built here:** a bad-PIA round's `RAM: SEE THE PIA LINE`; F4's
    warnings. (Stage A's results page, the RAM screen's heartbeat and the
    bad-PIA round's turns came with Tasks 8, 9 and 11; the words on the
    console speaker with Task 12, below.)
  - **The rest of Task 11** (the flow-first plan's; 2026-12-13):
    - **The results page** (call C16; review I4). `conbank.asm`, at a
      round's start (Y 0): POKEY's probes first now (`cb_go`:
      `P_POKEY0`, `P_TIMER`; before, after the PIA's probe); they fail
      (`cb_pk`): nothing sent (POKEY is the serial port, timer 4 its
      clock), and with a good page the page is built there (`PGB base,
      np, dl`): `KEYPICK` picks row 22 (bank 1 not proved: POKEY out by
      `P_POKEYOUT`, its notice, else `NO GO (BANK 1)`, since F14-2; before
      it POKEY out's notice whatever bank 1; the keyboard trusted
      by C5, `P_POKEYQ` and `P_TIMER2`: `ANY KEY=GO ON`; else C18's
      `START=GO ON  SELECT=TONES  OPTION=FLASH`), the verdict by
      `OVERVOLT x,1` (`OVERVOLTNP` with the PIA bad: MANY FAULTS or
      DEAD TEST -- FAULT) as Y bit 7, then `P_PIAF` as at every way in:
      good, the first good bank's page ($0400, $4000, $8000: three
      copies of `PGB`, no pointer without RAM); bad, `$0400` with bank 1
      proved (the RAM line C18's `RAM: BANK 1 PASS, 2-3 NOT CHECKED
      (PIA)`), then `NOPIABK`. `PGB` blanks B+$280-$3BF, keeps Y in the
      marker's byte meanwhile (every register is a copy's index), writes
      the title (`screen0.asm`'s `scr`, which the console bank now
      includes), the verdict, SPKLINE, the RAM's line (`WRAM1`: the
      serial console's pick, `conram.asm`'s text) and the keys (ASCII
      less $20: the font's characters 0-63 are ASCII $20-$5F; the
      page's own lines in `pgt`, outside `conram.asm`'s page), then its
      display list (`PGDL`: rows 0 title, 1 verdict, 2 SPKLINE, 4 the
      RAM's line, 9-15 stage A's from B+$000, 22 keys; 41 bytes at
      B+$380) and last the marker, B+$3BF = $A5 (`framemac.asm`'s
      `PG_*`; stage B's last pass leaves $47, $03 or $C3 there, so a
      marker is this round's). `ramcode.asm`'s `WORKSPAN` reserves the
      page (`R_PAGE`). `spkbank.asm`'s `sq_scr` shows it first: the first
      good bank's page by the store (the bad-PIA round's only $0400, by
      S), its list where the marker is there; else as before.
    - **The keyboard by C5** (`spk_k`): after `P_POKEYOUT`, `P_POKEYQ`
      (probe.asm: IRQEN 0, then IRQST OR $0F reads $FF 8 times: the
      AHRM's POKEY chapter, p 123; the core's `pokey.vhdl:872`, `:849`)
      and `P_TIMER2`, asked each time (Y bit 6 stays C2's), about 1 ms a
      note; both pass, a key down (SKSTAT bit 2) counts as START. Its
      look is once a note, as the console keys'; the tones' and the
      quiet's counted looks keep START and fire alone (their cycles).
    - **The first pause's words** (`sk_pa`): `P_POKEY0` and `P_LINE`
      pass (POKEY's voice works: its timer 4 dead, say), so the show
      bank's phase 0 with A `SPK_PICK` ($5C; `main.asm`'s phase sends it
      to `spkf`, not `show`). The plan's "SPK_PICK, a node no phrase
      uses" couldn't be: the node space is full (nodes 2-251 the
      phrases' since Task D2 and Task 9's fix round 2, 252-255 SN_KNP,
      SN_OVNP, SN_GO, SN_OV), so it is A with Y 0, as `CB_NP` is A for
      the console bank. The show bank's phase 0 has two ways in, this
      and the console bank's `cb_out`, which now loads A 0. `spkf` picks
      the phrase as for its own fault; Y bit 7 (START released) isn't
      carried, so a key during these words only stops them. Not in
      `SPKNPBK` (`NOPIABK`'s phase 0 has many ways in, A uncontrolled):
      the bad-PIA speaker stays wordless.
    - **`spdone`'s `P_TIMER`** (the PIA-good show bank): first after a
      phrase; failing (`sd_nt`), no RAM anywhere `rid_go`, else the next
      round (the hold and the wait are timed on timer 4). So a key that
      stops such a word doesn't hand over (PACTL bit 1 was never set).
    - **The second pause** (`sk_p2`): with no RAM anywhere, the turns
      (`sq_eo`), as the show bank's pauses: a POKEY-out round with no
      RAM reaches its lines one pause sooner; timer 4 dead with no RAM
      after the first pause's words (Task D2's route at `spk_end` stays
      for a code with no pauses: none has).
    - **The RAM screen's heartbeat** (p1's call P4): every count the
      show bank waits on POKEY for (`TIMERX`: the notes and gaps;
      `ph_t`: the pass's hold; `sd_w`: a fault's quiet) sets `HBEAT` too:
      timer 2 alone, voice 2 silent, `KB_HB` + 1 ticks of the clock
      AUDCTL has (10.2 ms at 15 kHz, 2.5 ms at 64 kHz: under a frame),
      STIMER before IRQEN $06 (R18; before, these counts set IRQEN bit 2
      first, safe only while the last STIMER had loaded timer 4 a long
      count: the show's new `P_TIMER2` leaves it on AUDF4 alone, 0, a
      1-tick period, and the first note then ended at once: the third
      bench run met it). `snd` and `rsnd` look with `KBEAT hb_m, 2,
      4, frame` (lineshow.asm's, the turns' look). A miss (`hb_m`): the
      voice and the screen off, and the round again from the console
      bank (`SHOW0`, Y 0), whose probes then find POKEY out. The
      standalone keeps its tune (its md5).
    - **Timer 2 in the probes.** The heartbeat makes the show bank's tune
      need timer 2, so `show`'s probes ask `P_TIMER2` after `P_TIMER`, and
      so does the console bank's round start (`cb_go`): failing, the
      speaker's round, the results page with `START=GO ON` (C5: the
      keyboard untrusted). Without it a POKEY with timer 2 dead would have
      missed at every look and started the round again for good. The
      turns' clock probe (`romid/turn.asm`'s `rid_sh`) asks it too: the
      kernel show's line time is timers 1+2, and with timer 2 dead a turn
      stayed on its line for good (older than this task: Task 10's; met
      once `sim.py` had `--pokeyt2dead`). Checks `pk-t2dead`, `-xl`,
      `pk-t2dead-noram`, `-xl`.
    - **`sim.py`'s timer 4** (a model fix): its count ran out from the
      later of STIMER and the *last* IRQEN write; a POKEY reloads its
      timers only on STIMER and their own underflows (the core's
      `pokey.vhdl:690-693`), and IRQEN only gates the status latch
      (`:872`, `:890`). The heartbeat's looks rewrite IRQEN with bit 2
      kept set, so in the simulator no note ever ended (the first bench
      run: 459 FAIL, every no-RAM tune and bad-PIA round). Now from the
      later of STIMER and bit 2's setting (0 to 1), as timers 1 and 2;
      `static_timers` checks it (RED on the old model).
    - **Room** (bytes free before the font; before -> after): the show
      bank 870 -> 487, `SPKBK` 1,003 -> 670, `NOPIABK` 2,010 -> 1,770,
      `SPKNPBK` 1,953 -> 1,805, the console bank 4,017 -> 2,018, the XL/XE
      display banks 914 -> 834, the 400/800's 2,843 -> 2,751 and 1,629 ->
      1,549, the chips' turns 80 to 128 fewer (the
      plan's floors: `SPKBK`'s 1K is passed, the console bank's floor is
      2K since the coordinator's ruling T11-2 (no later flow-first task
      touches it; `SPKBK`'s stands for new work, Task 12 to make room by a
      bank move). No bank taken (125-127 free). Fix round 1: the show bank
      332, `SPKBK` 559, `NOPIABK` 1,730, `SPKNPBK` 1,805, the console bank
      2,018.
    - **Fix round 1** (the review's I1, I3, M1, M3-M5; the coordinator's
      rulings T11-1 to T11-3):
      - **"Check the power supply" first** (T11-1; Mike's D1). The
        speaker's first pause with POKEY's voice asks `OVERVOLT x,1` first;
        many: the show bank's phase 0 with A `SPK_OV` ($6B), `sh_ovy`:
        the word, then SN_OV's way to `sh_ovn`, which now asks `P_TIMER`
        first (the PIA-good bank): failing, `sh_ovp` (`spkf`, Y 0: the
        fault's phrase, then `spdone` as for `SPK_PICK`); passing, the tune
        as before. Checks: `ov-pokeyt4` (`firstword('check_supply')`, then
        "gtia bad"), `ov-pokeyt4-noram`, `-xl` (then "bank one no ram").
        Such a round is 1.6 s longer (1.2 s with Kokoro's shorter
        word), so `ho-ramchips-row12`, `-xl` (GTIA dead and timer 4 dead)
        press at `T_T4OVGO`, 24.5 s.
      - **The counts' watchdog** (T11-3). The heartbeat is timer 2, so a
        timer 4 dying alone in the middle of a count left its wait for
        good (older than this task). Each count (`skret`'s notes and gaps,
        `ph_t`, `sd_w`) now goes on through `wd_go`, which with bank 1
        proved (`RAMOK`, as F6's count) zeroes a byte in its page
        (`WD_AT`, $080C: stage A's `R_N`, its scratch); `snd`'s and
        `rsnd`'s `KBEAT` take `wd_in` as their "not yet", which counts it
        and at 256 looks (4.3 s NTSC, 5.1 s PAL; the longest count 3.18 s)
        takes the miss's way (`hb_m`): the round again from the console
        bank, whose `P_TIMER` fails: the speaker's round, and the next
        round's stage A names `BAD: TIMER 4`. A named write below $A000
        (`static_show_stores`: `WDOG`). With bank 1 not proved there is no
        free state (Y the tune's, A and X the kernel's every frame): a
        known gap then, `pk-t4from-noram`, `-xl` (`--ram 0 --pokeyt4from
        4`), for the flow-first plan's Task 15 (ruling T11-4), which found
        no bound that keeps nothing; its fix round 1 gave it a way out by
        hand (ruling T15-1: SELECT there is the next round). Checks:
        `pk-t4from-pass`, `-xl` (`--pokeyt4from 6`, in the pass's hold).
      - `hb_m` in `NOPIABK` goes to the next round (DEADBK), not to the
        console bank's routing again, where an intermittent PIA could pass
        its probe in the middle of a bad-PIA round (the review's M1).
    - **Checks:** `pk-out`, `-xl`, `-xe` (the page at `T_PG`, 3.5 s, and
      `T_PGXL`, 4.5 s: 1 s into the speaker's round, on the 0.5 s looks),
      `pk-out-b2d4` (the RAM line and MANY FAULTS together from `T_PG`),
      `pk-out-start-xl` (a cover), `pk-t4`, `-xl` (the page's `ANY KEY=GO
      ON`, "pokey timer four bad", the next round), `pk-t4-kb`, `-xl` (a
      keyboard key at 25 s goes on), `pk-t4-noram` (a cover),
      `pk-late-pass-xl-nokey` (off `KNOWN_GAPS`), `pk-late-b2d4-xl`,
      `two-pia-pokey`; re-timed or rewritten for the page and the second
      pause: `pk-late-pass-xl`, `ov-pokeyout-*` (and `-noram-800`, `-xl`:
      the verdict's screen and the RAM's, now the no-RAM round's), `pd-t4`,
      `-xl`, `pd-three`, the no-RAM cycles `NORAM800`, `NORAMXL`,
      `NORAMXE`; and the timer-4-dead hand-overs (`spk-t4dead-fault`,
      `-xl`, `ho-t4dead`, `-xl`, `ho-t4pia`, `-xl`, `ho-ramchips-row12`,
      `-xl`): their START at `T_GO` (17.34 s) met the first pause's words
      or the next RAM test, so it is `T_T4GO` (22.5 s, the second round's
      code) and every time after it `DT4` (5.16 s) later; `outcycle()`'s
      row-9 rule at two looks running (a turn's first frame, its screen
      coming on mid-frame, can print the line at row 9 once). `--static`:
      `static_conbank` (the page's reads and writes
      in B+$27F-$3BF of each good page, written in all three),
      `static_speaker` (the marker's reads), `static_pia_writes` (three
      `P_PIAF` in the console bank).
  - **Measured** (the simulator, `turns()`; since fix round 1's
    `P_POKEY0` in `rid_sh`): a turn 4.66 to 4.82 s; a
    round, `DEADBK` to `DEADBK`: 400/800 with RAM 51.41 s (a varying
    bus 51.39 s), with none 44.16 s; XL/XE with RAM 58.47 s, with none
    50.24 s; 130XE 57.63 s and 49.55 s. Every input held from power-on:
    the same to the hundredth. (Since Task 11 the rounds with no RAM reach
    their turns at the code's second pause, about 2 s sooner: 42.19 s,
    48.26 s and 47.57 s, the first turn at 9.02 s, 9.38 s and 9.22 s; with
    RAM as before. Since Task 12, below, the code's end speaks first:
    with RAM 52.80 s, 59.77 s and 58.90 s, the first turn at 19.64 s,
    20.92 s and 20.53 s; with none, the lines spoken too, 52.25 s, 59.32 s
    and 58.56 s, the first turn at 11.67 s, 12.06 s and 11.86 s.)
  - **The words on the speaker** (the flow-first plan's Task 12, F7,
    2026-12-14; d3's Task 19 moved in; Mike: "if pokey is bad can you
    still talk in the console instead"). The word player writes each
    sample's top bit to the console speaker too (`speak.asm`: **The
    words**, its player and its pin, above), so where POKEY is out the words
    still play, on the speaker alone. Where they are spoken:
    - **The code's end** (`SPKBK2`, `spkbank2.asm`): with POKEY out (the
      out rule, `P_POKEYOUT`, asked there) and ANTIC's line sync (`P_WSYNC`,
      below) the show bank's phase 0 with A `SPK_PICK` (its `spkf`: the
      fault's phrase from the results; through the console bank, whose
      lines go to no POKEY), or `SPK_OV` in an over-voltage round ("check
      the power supply" first: with no RAM always, POKEY out and the RAM
      being two parts). The show bank's `spdone` then finds POKEY's timer
      out (`P_TIMER`): with no RAM anywhere the ROM phase (`rid_go`), else
      back to `SPKBK2` with Y 1 (`sd_nr`; before, the next round), whose
      out rule sends it on to the turns (F14), each line spoken on the
      speaker since task AT1. At the
      code's end, not at its first pause where POKEY's own voice speaks
      (`sk_pa`, unchanged): so the code's pauses stay as they were (with no
      RAM in an over-voltage round the RAM's screen, the specific-diagnoses
      plan's Task D1). A POKEY that is there with its timer 1 or 2 dead
      (`--pokeyt2dead`) speaks at the first pause, as with timer 4 dead,
      since task AT1 (before, no word on either output: [the turns always
      talk](#the-turns-always-talk-ruling-t12-6-task-at1)).
    - **The turns** (`romid/turn.asm`'s `rd_v`): POKEY's voice probe
      (`P_POKEY0`, `P_LINE`), or, either failing, `P_WSYNC`: the line clock
      by VCOUNT. Nothing after a turn's phrase waits on POKEY's timers, so
      there one rule serves POKEY out (the speaker alone) and a POKEY with
      its timers dead (its volume-only voice needs no timer). Then the key
      look before a phrase is C7's (a key without SHIFT, three reads), not
      `ANYKEY` (START and fire stop no word now, so they don't skip a
      phrase either). Until task AT1 with no RAM anywhere only (ruling
      T12-2: the show bank's `spk_n` couldn't tell a turn's node from its
      own phrases' with RAM); since it F14's turns with the RAM good are
      spoken too, by the mark in proved RAM that ruling asked for
      (`R_TPG`: [the turns always
      talk](#the-turns-always-talk-ruling-t12-6-task-at1)).
    - **`P_WSYNC fail`** (A, X; `probe.asm`; call C6): one line sync a try
      and VCOUNT read by the instruction right after it, before its step at
      cycle 111 (VCOUNT counts lines in twos, so from line to line it
      stands and steps by one in turn): a first sync to start from, the
      phase found in two or three more, then 16 stands and 16 steps of
      exactly one (at the frame's end 131 or 156 reads 0: that pair not
      counted), else fail; 38 syncs at most, 2.4 ms. A WSYNC that doesn't
      hold the CPU (no ANTIC), a stuck VCOUNT, a bus of $FF or $D4 fail; a
      varying one about 1 time in 2^256. One line a try at 1x, 2x and 4x
      (`sim.py --realline --turbo`; fix round 1, the review's I1). The core
      holds the CPU from the second ANTIC cycle after the WSYNC write
      (`antic.vhdl`), so 1 CPU cycle runs first at 1x, 2-3 at 2x, 4-7 at
      4x: at 1x and 2x the read comes after the wait, at cycle 105-107 of
      the sync's line; at 4x before it, on the line the store ran on, which
      is the line the last sync let go on only if a sync let go before the
      store (the first sync, read by nothing: its store may run anywhere in
      a line), the store writes 9 CPU cycles or more after the last one
      (5 cycles of code between them, the `nop`s: else the two are one
      sync), and the read starts within 20 CPU cycles of the wait's end
      (the frame's end arm, the longest, now 18: it was 23, past the
      step). Task 12's first build broke all three at 4x: a good ANTIC
      failed from 2,549 of 3,456 starts in `wd-wsync-turbo`, and in the
      flow XL3 lost XD8's line, a 400/800 the code's end and three lines.
      At 8x and up two stores can still be one sync (the dead test wants
      the turbo off, R11).
    - **The bank move** (ruling T11-2: `SPKBK`'s 1K floor stands for new
      work): the speaker's round's end (`spk_end`'s out rule and masks,
      `sq_eo`'s `P_PIAF`, `RIDGO`) went from `SPKBK` to `SPKBK2`, the
      bank after `SPKNPBK` (C15), with the speaker's words. `SPKBK`'s
      `spk_end` is now the screen off and XBANK to it (Y 0), and its second
      pause with no RAM goes there too. Its pass way (three pauses) went:
      the speaker's round is always a fault (FX1's guard). `SPKNPBK` keeps
      its own end, byte for byte. `SPKBK2` shows nothing (no font, no
      display list); `deadtest.py --static`'s `static_spkbk2` walks it.
    - **Room** (bytes free; before -> after): `SPKBK` 559 -> 1,040,
      `SPKBK2` 7,308 (276 instructions); the show bank 332 (one operand:
      `sd_nr`'s bank); the XL/XE display banks 834 -> 754, the 400/800's
      2,751 -> 2,683 and 1,549 -> 1,469, the chips' turns 40 to 80 fewer
      (`P_WSYNC`, C7's look); the word banks 24 -> 22 (the pin); banks free
      12 -> 13 (115-127). The XL/XE display banks were under the plan's 1K
      floor before (834). Fix round 1's `P_WSYNC` (6 bytes more a copy):
      `SPKBK2` 7,302, OD8's bank 2,679, ANTIC's 3,168, POKEY's 2,152 (the
      screen's alignment), the XL/XE display banks still 754.
    - **Measured** (above): every POKEY-out round is longer by its words
      (with no RAM by every line's: a turn 4.7 s and its words, 5.5 to 6.1
      s), so `outcycle()` takes a turn's words out of its length and its
      looks (the screen is off while they play), and the cycles `OUT800`,
      `OUT800N`, `OUTXL`, `OUTXE`, `NORAM800`, `NORAMXL`, `NORAMXE` were
      measured again.
    - **Checks:** `wd-spk`, `-xl` (CONSOL bit 3 changes 200 times or more in
      every word with no RAM: 484 at the fewest, "e"), `wd-spk-quiet` (none
      in a word's first and last 8 ms from its sound's start and end: the
      ramps; the speech starts 11.4 ms in at the soonest), `wd-nopokey`,
      `-xl` (the PIA's line on the speaker alone), `wd-nopokey-ram`, `-xl`
      ("pokey bad" at the code's end), `wd-start-noskip`, `-xl`,
      `wd-fire-noskip` (START or fire in the first ROM line's first word,
      `T_WORD` 11.45 s, `T_WORDXL` 11.65 s: the word whole), `wd-key-stops`,
      `-xl` (a key cuts it: covers); fix round 1's `wd-wsync-turbo`
      (`P_WSYNC` alone from every bank's own bytes at 1x, 2x and 4x, NTSC
      and PAL, from starts across the frame's end: it passes; no ANTIC and
      VCOUNT stuck fail it), `wd-turns-t2`, `-t4`, `-800-t2`, `-800-t4`,
      `-xl-t2`, `-xl-t4` (POKEY out, no RAM, `--realline --turbo`: the
      code's end's phrase and every line of the round spoken,
      `turnwords()`), `wd-noantic`, `-ram`, `-xl`, `wd-vc0`, `-ram`, `-xl`
      (POKEY out with no ANTIC or VCOUNT stuck: no word, every turn: covers);
      helpers `wordspans()` (a word's span
      to the scan line: `sim.py` logs every bank switch as a `$D500` event
      now), `spk_in_words()`, `spk_ramps_quiet()`, `word_whole()`,
      `word_cut()`, `spk_only_words()`; `carttest.py`'s `spkevents()` takes
      the words' CONSOL writes out of every `sim.speaker()` reader, so the
      beeps' checks see beeps alone. `wd-nogtia-words`, `-xe` were known
      gaps for Task 13 (with GTIA out on a varying bus the tune restarted on
      SELECT's noise before any turn; cured there). Re-measured, each with its reason in
      its comment: the cycles above, `ov-pokeyout-*` (their words; with
      GTIA out too `spoken()` alone: the speaker is GTIA's),
      `spk-goodpokey*` (CONSOL set only inside words), `pd-out-*-noram`
      (POKEY's line later), `rid-speak` (the middle level's writes, 8,053
      with the pin: 7,200 at least), `rid-keyword` (a keyboard key, not
      START), `rid-held-fire`, `-start` and `con-held` (every line spoken),
      `plainshow()` (row 9 at two looks running, as `outcycle()`: a turn's
      first frame). `--static`: `static_spkbk2`, `static_pia_writes`
      (`P_PIAF` once in `SPKBK`, once in `SPKBK2`), `dead_stems()`;
      `--layout`: `SPKBK2` after `SPKNPBK`, no font.
    - **Mutants** (`--nodeploy`, then restored): the CONSOL write dropped in
      one word bank (101's: d and e): `wd-spk`, `-xl` fail; the old key
      look back (START stopping a word): `wd-start-noskip` and `--words`
      fail.
  - Checks: `pk-out`, `-xl`, `-xe`, `pk-noram`, `-xl`, `-xe`,
    `pk-out-b2d4`, `pk-out-allheld`, `-xl`, `-noram`, `pk-out-start`,
    `pk-out-noise-s1` to `-s3`, `pk-t4-key`, `-xl`, `pk-dead-t4-key`,
    `pk-pokeydead-go`, `pk-late-pass-xl`; `deadtest.py`'s `outcycle()`.
    `--static`: the hand-over opened with POKEY's gate (until F14-2);
    `P_PIAF` three times in `SPKBK`.
  - A no-RAM round with everything good is 50.03 s on a 400/800 in the
    simulator (49.69 s before: each show waits for `P_FRAME` first).
  - Checks: `pl-pokeyat`, `-xl`, `-xe`, `pl-good`, `-xl`, `-turbo2`,
    `-turbo4`, `pl-vc0`, `pl-noantic`, `pl-noantic-noise`, `pl-t4from`,
    `-xl`, `pl-pok-noise-s1` to `-s12`; `deadtest.py`'s `plainshow()`,
    `kernelshow()`, `least_on()`.
- **The speech bank** (`romid/rspeak.asm`, `RIDSP`; the phrases are
  `build.py`'s `rid_speech_asm`, `build/rspeech.asm`). `rd_n` starts the
  phrase itself: its first word (bank `RIDW1`, entry `RIDW1I`: the
  region's letter) with Y = `rtsp[r]`, the node after
  it. A word bank hands Y back to the show bank, whose `spk_n` sends it on
  to the speech bank. There node Y from `RIDN0` (13) goes to bank
  `rsw[Y]`: a word (a word bank, `RIDWB` on: A = `rsn[Y]`, its entry
  there, and Y the node after), or a line's last node: its turn's
  display bank with Y = `rsn[Y]` = $80 + r, the hold. `RIDD0` + T (2 + T) ends turn T
  (from its hold): the next turn's first bank, Y = 0 (`rid_nx`) and A =
  its number (`rid_nt`: the go bank picks a ROM turn by it), or
  `RIDEND` after the last; node 1, a key that stopped the word: PBCTL
  bit 1 cleared and `RIDGO`, the turns from the first. A phrase is the
  first word, then `pass`, `not_atari`, `wrong_set`, `swap`, `unknown`,
  `not_there`, `unstable` or `bad bit d<n>`; the names are on
  screen only.
- **The node pages.** A word leaves only Y (the word player uses A and
  X), and the phrase must end knowing its turn and its line, so no two
  lines share a node: 548 nodes, more than Y holds. They are in pages of
  nodes 13-255 (`rsw0`/`rsn0` to `rsw3`/`rsn3`; three used: 178, 216 and
  154 nodes), a turn's phrases all in one (`RIDPG`, in the display
  bank's `build/rtext.asm`), the turns filling a page in order, the PIA's
  first (`build.py`'s `RIDPG0_TURNS`): page 0, both bits set, is the one
  that still reads back when the PIA's own faults spoil the bits (A0 not
  reaching it makes PACTL and PBCTL one register: only pages 0 and 3
  read back; no PIA reads both bits set), so the PIA's line is spoken
  then. While a
  phrase plays, its page is, with bank 1 proved, in bank 1's page
  (`R_TPG`, the page + 1: [the turns always
  talk](#the-turns-always-talk-ruling-t12-6-task-at1)), and with it not
  proved in the PIA: PACTL bit 4 clear for page bit
  0, PBCTL bit 4 clear for bit 1 (`RIDPGSET`, in `rd_n`); the hold's
  start and node 1 set both again (`RIDPG0`). With bits 5 and 3 set, as
  stage B leaves them ($38: CA2 and CB2 outputs held high, the cassette
  motor off and the SIO command line idle), a clear bit 4 makes the line
  a strobe: it stays high, and goes low for one cycle only after a read
  of port A (CA2) or a write to port B (CB2). Nothing does either while
  a phrase plays; `rdisp` reads port A, so the hold sets the bits first.
  Every other way out of a phrase sets them too (the speech bank's
  `RIDEND`, the show bank's `sp_v`). `rd_n` reads the page back from the
  PIA before it starts the phrase: if the two bits aren't the page's (no
  PIA: $D302 and $D303 read the floating bus; a stuck bit; A0), there is
  no phrase, as with a key held, and the turns go on with every line
  shown (page 0's, the PIA's turn's, still spoken).
  With no PIA the ROM phase's flag (PACTL bit 1) reads set from the
  start too, so `spk_n` would take the fault phrase's nodes for the ROM
  phase's: `spkf` reads the flag back after clearing it, and with it
  still set and bank 1 not proved (no RAM anywhere, until task AT1: `spk_n`
  asks the flag and bank 1's mask alone since) sends node 1 instead of the
  phrase (the ROM phase from its first turn).
  A node its page hasn't (`rsw` 0: never sent) ends the ROM phase
  (`RIDEND`). The build stops if a turn doesn't fit a page, if there are
  more than four pages, if a line has no phrase or a word is missing.
- **Test 1's self-check** covers the dead banks 4-88 (`DEADCODE` = 5 +
  `RIDN`: every bank of the dead test and its ROM phase, the plain
  banks, `RIDPB_0`-`RIDPB_6` (82-88), with them since BB2, which took six
  read banks out in the same task: 84 before and after, so its time and
  the looks of the fourteen checks timed after it stayed, `build_car`'s
  note; the flow-first plan's Task 13 made the plain banks seven:
  `DEADCODE` 85, one bank's time more, 0.23 s, and the bench passed with
  it; `self-poke-plain` changes a byte of the last plain bank;
  the words are data; the "hello" is in the speech bank since BB1, so
  inside its CRC32): 35 banks with the suite's three since the ROM-loop
  task, 50 since the three-ways plan's Task 5 (91 before: its 59 read banks are three now), the chips' bank
  (`CHIPBK`, D3's FX5: test 2's since BB1, 77 in this build, so read
  twice; test 7's in that place since Task 18),
  test 2's (`KBBK`, 77: D3's FX9) and the dead test's speaker bank
  (`SPKBK`, 78, the last checked: the flow-first plan's Task 1), about
  11.5 s since the three-ways plan's Task 5 (8 s from the ROM-loop task,
  20 s before)
  of them on the
  8 Mbit (its line from 76.15 s after power-on in the simulator,
  measured with SPKBK counted, before Task 13's seventh plain bank: a
  bank's 0.23 s later now), with
  the cartridge's
  table CRC32 and its bank counter (see
  [The ROM test's self-check](#the-rom-tests-self-check)).

`tools/mkrread.py` makes the read banks from `build.py`'s `RIDREAD`
(`MCH`, the machine test, first, then each ROM turn's steps, and `XSH`,
the XL/XE turns' shared units; `MCH` and `XSH` have no turn of their
own): `Go(macro)`, a ROM turn's first steps, all of them in the go bank
behind its dispatch (`gosource`; the turn's own units are numbered from 1
then); `U1(lo, hi)` and `U2(lo, hi)`, p1 or p2 of the ROM bytes lo..hi-1,
whole pages, a loop a page (`RMCRC`); `End(macro, room)`, a `logic.asm`
macro run after the unit's reads, room its bytes (its code and the tables
it names). A unit is a run of reads of one polynomial and its end step
(or an end step alone: `RMC0`), `<T>_<i>`; the units are packed in order,
as many to a bank as fit, `build/rread-R<j>.asm`, each bank's dispatch a
compare for each unit but its first. A change of polynomial needs an end
step between (A starts from $00 only after one); a bank must fit
$A000-$BEFF (`CODEMAX`, the self-check's range), or the build stops. Each
bank includes `romid.asm`, whose tables are each under a guard
(`RID_NEED_<label>`, set by `RIDNEED` in the macros), so it holds only
the tables its code names. `python tools/mkrread.py --check` tests the
splitting and packing rules on made-up turns, and the bits against both
tables.

**The standalone** (`STANDALONE`, `carts/diag-deadtest.car`/`.rom`, CAR
type 1): the 8 Mbit's banks 4 and 5 (stage B's and the show bank's) in
one, no stage A, no speech, no bank switching,
no hand-over (`mkcar.py --std8k`).

#### The turns always talk (ruling T12-6, task AT1)

Mike, on the fault core's Chip setting "PIA DDRs read FF" (v0.16.29): "The
PIA DDRs read FF is cycling the dead tests and displaying them but only
speaking the bad part not all of them. It should always talk." Seven lines
shown (eight on an XL/XE), only the PIA's spoken. It was the design as
built, two gates in a turn's `rd_v`: no words with bank 1 proved (ruling
T12-2), and no words with the PIA's probe failing (F5). Both had one
reason, where a phrase's state lives while its words play: a word bank
plays one word and hands back only Y, the next node, to the show bank's
`spk_n` (on the speaker's pass to `SPKBK2`'s `sw_w`), which must tell a
turn's node from a fault phrase's and pick one of four node pages. Both
facts were PIA bits (PACTL bit 1, the ROM phase's flag; PACTL and PBCTL
bit 4, the page), and with the RAM good PACTL bit 1 is the show bank's
"START released".

- **`R_TPG`** (`$0400+$434`, bank 1's page; `ramcode.asm`'s work map,
  `framemac.asm`): with bank 1 proved (S 0) a turn's phrase keeps its
  state there and never in the PIA: 0 no turn's phrase in flight, 1-4 its
  node page + 1. One byte is the flag and the page, so no walker needs
  the PIA for it with the RAM good: the PIA out, its direction registers reading $FF,
  A0 or A1 not reaching it, POKEY out with the PIA good (T12-2
  overturned), and both out, are one piece of code. It is RAM this round's
  test proved, the rule `R_ROMBAD` bit 5, `R_STUCK` and `R_PLAYS` keep
  (F5), read and written only behind a `TSX` and its branch.
  - set: the turn's display bank as its phrase starts (`turn.asm`'s
    `rd_vf`: `RIDPG` + 1, then `rd_ns`, the first word);
  - read: the show bank's `spk_n` (`sp_m`; at `sp_w` a turn's node, or a
    key's node 1, on to the speech bank), the speech bank's `rv_pg`
    (`rv_r`: the page), `SPKBK2`'s `sw_w` (`sw_m`, `sw_rm`: the page, on
    the speaker's pass);
  - cleared: the hold (`rid_hd`), a key that stopped a word (`rv_k`: then
    SPACE alone goes on, any other key starts the turns again, `RIDGO 0`),
    and each round `SPKBK2`'s `s2_hd` (every round with bank 1 proved
    passes it before any phrase; the RAM test leaves its last pattern in
    the byte).
- **Inputs during a turn's words**, bank 1 proved (fix round 1, ruling
  T2-4): between two words a turn's node passes the look a fault's phrase
  has (`sp_sr`, `sw_sr`): START behind `P_GTIA`, a stick's right behind
  `P_PIAF` (failing: START alone, `sp_sc`, `sw_sc`; the phrase goes on),
  less what was held at the round's start (`R_STUCK`, `R_STKM`). PACTL
  bit 1 isn't asked: a line down and not masked was pressed since. A key
  held at the round's start that stops a word (stuck, or chattering) is no
  press either: `rv_k` goes to the next round (`RIDEND`).
- **Bank 1 not proved**: the PIA's bits, as hardware-tested, behind
  `P_PIAF` (`rd_vg`, `rd_n`). With S not 0 PACTL bit 1 is never "START
  released" (the show bank's `tick` sets Y bit 7 behind `RAMOK` alone, and
  `spkf` copies only that into the flag), so the walkers' "no RAM
  anywhere" tests are bank 1's alone (`turn.asm`'s `rd_vg`, `show.asm`'s
  `sp_g`, `spkbank2.asm`'s `sw_r`, `spkf.asm`'s `sf_c`): bank 1 bad with
  bank 2 or 3 good and POKEY out, a double fault whose turns run (F14),
  is spoken too (`at-b1bad-nopokey`, `-xl`).
- **The PIA's turn** with bank 1 proved speaks its own line after its
  code, holds 3 s as any turn, then the next round (`rd_x`); `NP_PIA`
  (NOPIABK's "P I A bad" for it) is now bank 1 not proved's alone.
- **The bad-PIA round's results** with the PIA the only bad part say
  "P I A bad" at the first pause, after the 6 s (`spkf.asm`'s `sf_i`; they
  were silent, the first word of the round 35 to 55 s in), and the console
  bank sends that round's lines with it (`cb_n0`).
- **POKEY's timer 2 dead** (or 1 with 4, 2 with 4, all three): the
  speaker's round had no word on either output, as its first pause asked
  `P_LINE` (timers 1+2) alone. Now, `P_LINE` failing with POKEY there
  (`P_POKEYOUT`: an XL/XE's steady $FF bus passes `P_POKEY0`, and POKEY
  out keeps its words at the code's end), `P_WSYNC` as in a turn's `rd_vs`
  (`s2_1w`): "pokey timer two bad" on both outputs. After the words the
  show bank's `spdone` and the over-voltage line's end (`sw_ov`) ask
  `P_TIMER2` behind `P_TIMER`, on to the same ways as a dead timer 4 (the
  next round, or with no RAM the turns; the fault's own phrase): with timer
  4 running, the wait there would miss its heartbeat (timer 2) and play the
  code again for good, the RAM never tested again. About 1 ms on a good
  machine's pass.
- **The round** with every line spoken is longer: the bad-PIA round with
  the RAM good 67.9 s on a 400/800 and 76.9 s on an XL/XE (50.43 s and
  57.61 s before: the six or seven other lines' phrases on both outputs,
  the PIA line's hold, the results' phrase).
- **Still silent** (not built here): no RAM and the PIA bad (nothing
  survives a word but Y and S: the PIA's line alone, by NOPIABK); ANTIC
  out or VCOUNT stuck (the samples are paced by WSYNC); a PIA whose
  control bits don't keep the page, with no RAM; the speaker's round with
  the PIA bad (`SPKNPBK`: its code has no words, its lines have). The
  results page keeps one phrase a round.
- **The checks** (`deadtest.py`): `at-piadead`, `-xl`, `-xe` (Mike's
  report), `at-nopia-800-s1` to `-s3`, `-xe-s1` to `-s3`, `at-nopia-xl`,
  `at-piaa0`, `at-piaa0h`, `at-piaa1-xl`, `at-piaa1h-xl`,
  `at-nopokey-ram`, `-xl`, `-xe`, `at-nopokey-nopia-xl` (every line's
  words right after it shows, each phrase on POKEY then the speaker,
  `at_talks`), `at-round-piadead`, `-xl`, `at-key-turn`, `at-key-space`,
  `at-mark-clean`, `at-b1bad-nopokey`, `-xl`, `at-np-results`, `-xl`,
  `at-t2dead`, `-xl`, `-noram`, `-ov`; all RED on v0.16.29. Fix round 1:
  `at-start`, `at-start-spk`, `at-start-nopokey`, `at-right-nopokey`,
  `at-right2-nopokey` (a 0.5 s tap in a word goes on), `at-heldkey-space`,
  `at-heldkey-t`, `at-held-start`, `at-held-nopokey` (held is no press),
  each with its `-xl`, and `at-key-turn-xl`, `at-key-space-xl`.
  `--static`: `static_rid` checks `R_TPG`'s sites byte for byte (the S 0 side of a `TSX`, which its walk never takes),
  `static_spkbk2` names its `STA`, `LDA`s and `LDX`, the PIA write table's W17 is
  at `rh_p`.

### The ROM map

`src/rommap/main.asm` (design
`docs/superpowers/specs/2026-11-26-rommap-cart-design.md`, plan
`docs/superpowers/plans/2026-11-26-rommap-cart.md`) is a cartridge of its
own, not part of the suite: it shows what every page from $C000 to $FFFF
reads ($D000-$D7FF, the I/O chips', left out: 56 pages), to measure a
400/800's ROM board as it stands. `build_rommap` makes
`build/diag-rommap.rom` (the 8K, its diag header at $BFFA), `.car` (type
1) and `diag-rommap-8mbit.bin` (the 8 Mbit MaxFlash's raw 1 MB: the 8K in
all 128 banks, as the program never switches banks, so it starts whether
the cartridge powers up in bank 0 or, as older ones do, in bank 127). They are deployed with the release files, named as
those are (`diag-rommap-v0.16.N.car`), but not copied to `carts/`: that
waits for a release.

- **Start:** the diag flag ($BFFD = $80, init at `cold`), as the dead
  test. `cold` sets every chip, then checks $0000-$1FFF (zero page by
  `sta $00,x`, the rest through a zero-page pointer) before it uses RAM;
  without it a display list, line and font from ROM say `NEEDS RAM AT
  $0000-$1FFF`. No OS routine, font or vector after that; interrupts stay
  off. The display list, the screen and the font (the dead test's,
  `build/dtfont.bin`) are copied to RAM: display list $0200, title and
  pass rows $0240, per-page results $0300-$0437, the 8 copies $0800-$0FFF,
  font $1000, the lines $1400-$1DFF (4 screens of 16 rows).
- **Reads:** each page 8 times with DMACTL = 0, only where it doesn't
  show: the last row ends at line 183, so a read (`readcp`: a copy to RAM
  by `lda (src),y`, ~16 VCOUNT steps) may start from VCOUNT 92 up to
  `RLIMN` 114 (NTSC; `RLIMP` 139 PAL), and `dmaon` turns DMA back on, the
  display list pointer written again, in the vertical blank (VCOUNT 124 on,
  or 0-3; its wait counted since D3's FX3, as the suite's `vsync`: VCOUNT
  stuck between 4 and 123 held the map there for good, and now it goes
  on, a pass at a time). That is 2 reads a frame on NTSC, 3 on PAL; a pass takes ~3.9 s
  NTSC, ~3.5 s PAL. Between the windows, with the screen on, `chunk` looks
  at a copy: the first gets its CRC-16 and "all one value", each other is
  compared with it (the bits that differ, `vpass`). A piece of work starts
  only if it ends before the next window (`WORKVC`). The bits seen to vary
  are kept from pass to pass (`PVARY`).
- **Results** (`endpass`, after the last page; `clsfy` per page): `BITS
  VARY` with the bits; else, for a page not all one value, a chip (`best`):
  every `etab` entry with the page's CRC-16, each scored by the pages of
  its 4K that are that chip's in place (`extend`'s hits: the 4Ks are the
  400/800 sockets', so an XL/XE image that holds a 400/800 chip's pages,
  as XL FIX holds rev B's, never wins over the chip; and rev A and rev B,
  which share the $E000 chip's first pages, are told apart by the rest),
  on a tie the chip of the line before, else the first in the table; then
  followed on as far as its pages go in order (to $CFFF or $FFFF: an XL/XE
  image's $D800-$FFFF is one line). Fewer than 2 pages in a row is no
  chip: one page alone could be the CRC-16 matching by chance (about 1 in
  100 for any unknown page: 614 different CRC-16s in the table). A page
  all one value is `THE ADDRESS` (its own high byte) or `ALL $nn`, never
  the first page of a chip's line, but goes on one. Else `UNKNOWN`. Pages
  in a row with the same result (and key) are one line, never across
  $D000; `line` writes `$SSSS-$EEEE  result`, a chip as `E000 CHIP REV B
  NTSC +$300` (CHIP left out where it wouldn't fit 40 columns with an
  offset: a name over 11 characters) or an XL/XE image's own name.
- **Screens:** 16 lines a screen; SELECT (`keys`: a press after 3 frames
  up; during `endpass` only noted, `flipreq`) shows the next by the
  display list's LMS (`setlms`). Row 1: `PASS n` (BCD) and `SCREEN s OF
  n  SELECT=NEXT`.
- **Tables:** `src/rommap/pagetab.asm`, made by `build.py`'s `rommap_tab`
  from `mkromid.load()`: every chip that can be read at $C000-$FFFF, each
  400/800 socket's (`mkromid.socket`, the Atari chips first) then each
  XL/XE image (all 64 pages), 39 chips; for each its socket's high byte (0
  for an XL/XE image), pages, where they start in `etab` and its name;
  `etab` holds each page's CRC-16 (CRC-16/CCITT-FALSE: polynomial $1021,
  from $FFFF, `build.py`'s `crc16`), 1752 entries; and the CRC-16 table.
  Committed, as `mkromid.py`'s tables are: a build makes it again when the
  dumps are there (and writes it only if it changed), else uses it as it
  is.

### BASCRC

`src/basic/bascrc.bas` is the author's BASIC program that checks a BASIC
cartridge on its own (test 1 reads one too, but not from the diag
cartridge). `tools/mkbasic.py` makes it an ATASCII listing
(`build/bascrc.lst`) and a tape for `ENTER "C:"` (`cassettes/diag-bascrc`:
the cassette handler's $FC/$FA/$FE records, a 20 s leader and 3 s gaps, as
`LIST "C:"` writes them; the handler stops the motor between records when
BASIC reads that way).
`src/basic/bascrc.asm` is the same check in machine code, printing through
the OS screen editor, built twice (`build_bascrc`):
- with `BOOT`: boot sectors (5, at $0700). The OS calls $0706 at power-on
  with the screen editor open; the check runs, then returns (C clear) and
  the OS goes on to the cartridge (BASIC's `READY`) or DOSVEC. It sets
  MEMLO just past `b_init` (also DOSINI, for RESET), so BASIC keeps clear
  of the little that has to stay;
- without: `BASCRC.XEX`, an executable (loads at $2000) that returns to DOS.

`disks/diag-bascrc.atr` is both: the boot in sectors 1-5, and a DOS 2.0S
file system (`mkatr.py`'s `dos2`: the VTOC at 360, the directory at
361-368, each file a chain of 125-byte sectors) holding `BASCRC.XEX` and
`BASCRC.LST`. `dos2` reads its disk back as DOS would (`dos2_files`) and
stops the build if a file doesn't come back the same.

## How a program runs

`src/common/boot.asm` is the start of every program:

1. **Alive:** SEI, NMIEN = 0, the screen off, green border and a chirp,
   with three ticks on the console speaker in it (the signals' Task 16b:
   below). Until low RAM has passed, nothing uses the stack or zero
   page: calls go through `NCALL` (the return address in a BSS vector,
   one per call level).
2. **The image checksum.** A bad sum is the code long ×1, then the end
   tone, 1.4 s apart (`gs`: G6, ruling R83; `V16CODES` v0.16's 1.0 s):
   the RAM it loaded into is suspect.
3. **The low RAM test**, $0000-$07FF, non-destructive.
4. **The RAM size** (one probe per 4K; a block with a few dead bits still
   counts as RAM, an empty bus doesn't), the PIA (`piachk`, where the
   image has room: see [The PIA before the machine line (D3's
   FX9)](#the-pia-before-the-machine-line-d3s-fx9)), the machine (400/800
   or XL/XE by the direction of the PIA's port B, which the OS sets: an
   idle bus at $C000 can read back anything), the RAM under an XL/XE's OS
   and a 130XE's extra banks.
5. **The display prerequisites** (`display.asm`): VCOUNT counts, the
   character set reads the same twice, and a 1K screen block that tests
   good. Only then does text appear; without them the program reports by
   beeps and the border alone.

The programs with the ROM test also check themselves: see
[The ROM test's self-check](#the-rom-tests-self-check).

### The shared library and one-load images

`src/common/lib.asm` is the code every program shares: the reporter
(`report.asm`), the text screen (`screen.asm`, with the title-bar name from
`name.asm`), the machine line (`info.asm`) and the RAM test engine
(`ramtest.asm`). The macros and constants are in `defs.asm`.

A one-load image (the 16k RAM tape, the 32k+ tape, the
cartridge's RAM bank) has the library once, in stage 1 (`SHLIB`). Its
later parts are separate assemblies: build.py writes `build/shlib.asm` from
stage 1's label table, every label between `LIBBEG` and `LIBEND` except
the branch labels inside routines (`xx_yy`), and those parts include it
instead of the modules. What the parts do differently, the reporter
decides at run time: `SYSMODE` (the system tests: a beep code only for the
ROMs and the RAM) and `REDRAWV` (the screen OPTION brings back).

### The frame waits (D3's FX3)

Some tests time themselves by frames: `vsync` (`src/system/common.asm`)
waits for VCOUNT to reach the bottom of the frame (124: NTSC's top is 130,
PAL's 155) and come back. Before D3's FX3 it had no count, so with ANTIC's VCOUNT
stuck (0 or 200 on the MiSTer's fault core) a key after the dead test's
`ANTIC BAD` went on to a suite that sat in it for good, blind. Now each
side is counted as the dead test's `WAITVC` is: read at once, then every
second line (each value once), 256 tries, then on, with `NOCLK`
(`vars.asm`, BSS+$EC, among the system tests' bytes; cleared with the BSS
page at the suite's entry) set to 1. It still uses A only (X kept on the
stack). What a missing clock means is the caller's:

- (Up to v0.16.26 on the tapes and disks; the cartridge's since Task 18,
  everyone's since the flow-first plan's Task 19: see the last bullet.)
  `tframe`, the frame wait of tests 2-5 and of test 6's sampled "hello"
  (its wait for the answer): `vsync`, then with `NOCLK` set `tnoclk`: the
  stack back to $FF (S is $FF at every test's top: the boot, each bank's
  or piece's warm), the keyboard latches off, item 8 (`NCITEM`, bit 7) in
  the test's `BADMASK`, and `tend`. The test fails with its fault sound,
  never waits for ever, and the final result is a fault. `tline` says
  `FAIL, NO FRAME CLOCK` for item 8 with `NOCLK` set, in place of the
  item numbers (test 5's item 8 on a 400/800 is paddle 8 too).
- `yesno` and the menu keep `vsync` itself: they wait for a press anyway,
  more slowly.
- With VCOUNT stuck there is no picture (`display.asm` needs VCOUNT under
  10 and up to 100), so the doom is what the user gets; the text shows
  where VCOUNT counts but stops short of 124.
- Test 7's waits are raster-timed (an exact VCOUNT, then the bands cut
  with WSYNC), so each keeps its bare poll inside a two-byte count (X and
  Y, set again after each wait): 64K tries, then on. The match moves by a
  few cycles and the next WSYNC takes it up. Not run in the simulator
  (test 7 is Mike's to try): its bands on a good machine are on his D3
  list.
- `src/tape2`: the refresh check's frames (`rwait`; the count `RWCNT` is
  `CLKVC`'s byte, set again after) and the sweep's (`swframe`), counted
  as `vsync`; the sweep's wait for the blank (`sw_vb`), a two-byte count
  round the bare poll (the match a few cycles later at most: still in the
  blank). The ROM map's `dmaon`: counted as `vsync` (VCOUNT stuck from 4
  to below 124 held the map there for good).
- `system/main.asm`: `NEEDVS`, `vsync` only where something waits on
  frames (`NEEDNC`, tests 2-5 or the "hello"; a question; the menu);
  `CLKFAIL`, `tframe`'s fail and the text, where there is `NEEDNC` and
  room.
- `BAREVC`: `diag-8k-03-input` (2 bytes free) and `diag-8k-memtest` (7)
  have no room, so build.py gives them `BAREVC`, which keeps the old
  waits there byte for byte (`tframe` is `vsync`); their disks in the
  disk set are the same programs. `frame_report` prints them, and the
  images whose tests say `NO FRAME CLOCK`. Since the flow-first plan's
  Task 19 `diag-8k-03-input` counts its frames (`BAREVC` off it: the
  system programs have no `BAREVC` way now) and no test says `NO FRAME
  CLOCK`; `diag-8k-memtest`'s sweep keeps it.
- The checks (the cartridge's, as the flow-first plan's Task 18 rewrote
  them: the next bullet): `deadtest.py`'s `vc-stuck0`, `vc-stuck200` and
  their `-xl` twins (VCOUNT stuck, a key at 25 s, START at 50 s from the
  RAM summary's fault, START at 100 s: test 2 runs on with no clock until
  START at 104 s ends it, a fail for its keys not pressed (item 2, never
  8), its doom on POKEY and three beeps on the speaker, the writes going
  on, `carttest.writes`, and `NOCLK` 1 at the end, `--peek`),
  `vc-stuck0-final` and `-xl` (`vc0keys()`: START and Y in turn from 100
  s through tests 2-6, the "hello"'s word on the speaker, test 7 `NOT
  TESTED (NO PICTURE)` with its notice, the final a fault; at the end
  `BADMASK` $02 for test 2 and $07 for test 3, none with item 8, `MRUN`
  $3F, `TEST` 8 and `NOCLK` 1, read by `suitebss()`), `vc-top110` and
  `-xl` (`--vcounttop 110`: the picture up, test 2 runs, START ends it,
  `TEST 2 fail, ITEMS 2`, never `NO FRAME CLOCK`), and `--static`'s
  `static_suite_vcount`. Up to v0.16.25 they pinned the way the tapes and
  disks had until Task 19: tests 2-4 failing at their first
  frame (item 8, 15 beeps from 100 to 125 s), test 6 failing from inside
  `hello` (`tnoclk` at depth 2), test 7 skipped with no picture as a
  pass, `BADMASK` $80 for tests 2-6, `TEST 2 fail, NO FRAME CLOCK`.
- **The cartridge since the flow-first plan's Task 18** (see [The suite's
  tests with a part out](#the-suites-tests-with-a-part-out-the-flow-first-plans-task-18)):
  no `CLKFAIL`; `vsync` counts a frame by the CPU once `NOCLK` is set
  (`vs_cpu`), so tests 2-6 (and `yesno`, the menu) run on with no clock,
  test 7 is `NOT TESTED (NO PICTURE)`, as the checks above say. The tapes
  and disks the same since Task 19 (see [The tapes' and disks' inputs and
  tests](#the-tapes-and-disks-inputs-and-tests-the-flow-first-plans-task-19)).

### The chips again (D3's FX5)

The dead test hands over to the suite on a press even after it called a
chip bad (Mike's A 4: with `ANTIC BAD` a key still goes on), and the suite
used to know nothing of it: the RAM summary said `ALL PASSED` with the
charge. Nothing is carried over (the bank's tail at $BFE0 uses A, and
the suite clears its BSS page). The cartridge's suite finds the chip again
by running the probes, never by a remembered flag:

- `src/common/chipchk.asm`, in the chips' bank, `CHIPBK`: test 2's bank
  (`KBBK`, 112 in this build: `system/main.asm` with `CHIPIN`). Ruling R58
  moved it out of bank 0, which had 107 bytes left and gets FX9's boot
  changes, into a bank of its own (`src/cart/chipbank.asm`, 120 up to
  v0.16.16); the bank-budget study's BB1 into test 2's, unchanged, at the
  place in its page it had there (`CHIPOFF`: $B309 for $A009, so every
  branch crosses a page where it did and `cyc-vcount-top-code` measures
  the same). Bank 0's `stage2.asm` (with `ROM`)
  calls it after the RAM test's last bank (after `xebanks`, with or
  without a picture), before the summary, by `chips`: a 10-byte stub
  copied to low RAM ($0600, where `undercart` runs from), which writes
  $D500+`CHIPBK`, JSRs `chipchk` there (`CHIPAT`, from test 2's bank's
  labels; up to v0.16.16 the chips' bank's $A006, a `jmp chipchk`) and
  writes $D500 (A kept: a bank is picked by the address written). The
  bank carries a copy of the suite's font, characters 0-63, at $BC00
  where bank 0's is: the RAM test's screen stays up while it is in, and
  ANTIC fetches the title bar's characters from there, which GTIA's
  collision probe needs lit (`--layout` checks the copy; test 2's own
  screens use the copy in RAM, as banks 1 and 2). Test 1's self-check
  covers its CRC32 (as the chips' bank's, and again as test 2's bank's:
  FX9; the last of 90 is SPKBK's). Stage A's checks (`deadtest/chips.asm`) with RAM and the stack,
  the work bytes in zero page ($86-$8B, `CK*`): ANTIC (2): VCOUNT's top
  over 12 x 256 reads, 130 or 155, a read of 131 or 156 above it counted
  and 4 such at most ([VCOUNT's one-cycle top](#vcounts-one-cycle-top)),
  and a wrap, up to three tries (bad with a top of 160 or more, VCOUNT is
  the empty bus, ANTIC not there: `DISPOK` 0 too, [the three-ways plan's
  Task 2c](#on-to-the-suite-with-any-chip-out-the-three-ways-plans-task-2c));
  GTIA
  (4): a rule a random bus can't meet (ruling R56: a GTIA that isn't there
  reads a varying byte on a real 800 and on the fault core's 400/800 and
  130XE settings): its PAL flag agrees with ANTIC's frame (stage A's rule,
  `chips.asm`: PAL `AND #$0E` 0 with a top of 155, $0E with 130), then
  player 0 (GRAFP0 written directly, at column 13, under the title bar's
  inverse text) gives P0PF `AND #$0F` = 4, PF2's bit alone, on 8 reads
  running (ANTIC mode 2 is hi-res, whose lit pixels GTIA reports as PF2:
  Altirra's `gtia.cpp`, the fault core's `gtia.vhdl`), and with player 0
  off and HITCLR, 0 on 8 reads running, each read two frames on (skipped,
  not `BAD`, with `DISPOK` 0 or ANTIC bad). A random byte meets it about
  1 time in 2^67; the one read each way before it, 1 in 256. POKEY (8):
  `probe.asm`'s `P_POKEY0`, `P_TIMER` and `P_POKEY1` (RANDOM changing in
  16 reads, then timer 1 across two frames); the PIA (16): `piachk`. A =
  the parts found bad, `R_ROMBAD`'s bits. Its frames are counted by
  `ck_frames`, `probe.asm`'s `FRAMESX` (stage A's `FRAMES` is LDX #n and
  the same macro, and stage A's two older POKEY checks are `P_POKEY1`:
  one copy of each, every dead-test image byte-identical). It puts IRQEN
  back to $40 (the keyboard latch for S, `boot.asm`) and AUDCTL to 0:
  `P_TIMER` leaves IRQEN 0, `P_POKEY1` 1. Every probe, read loop and wait
  is counted.
- `src/common/piachk.asm` (`jsr`; carry clear: the PIA answers as a PIA;
  uses A and X), for FX9 too (a tape's or a disk's `boot.asm`, just
  before `detect`: [The PIA before the machine line (D3's
  FX9)](#the-pia-before-the-machine-line-d3s-fx9); not the cartridge's
  bank 0, whose boot runs `P_PIAF` itself: the flow-first plan's Task 7):
  first it only reads, PACTL and PBCTL `AND
  #$3F` must both be $3C (plan call P13: with A1 at 0 those addresses are
  port A and port B, and a write meant for PBCTL would land in port B's
  latch, an XL/XE's MMU), and with either wrong it writes nothing; then
  the direction registers ($38), `probe.asm`'s `P_PIAF` (since Task 7; it
  puts back what it changed on its ok and sel ways, and on its bad way
  writes back nothing it read, Task 9's fix round: `P_PIAX` before, whose
  $55 A1 at 1 landed in PACTL, an interrupt enabled), and the ports again
  ($3C). `P_PIAF` has
  no precondition on port B's latch (its values can't switch the MMU in
  DDRB or in a control register); the reads first are still needed, as
  its own first write (PBCTL $00 when PBCTL reads bit 2 set) would land in
  the latch under A1 at 0 with PBCTL's $3C in force (the table's 6.3, N2's
  note): `pb-safe-tape32-a1-0-late-*`, `pb-safe-disk-a1-0-late-*`,
  `pb-safe-suite-late-a1-0-*`. It defines `DDRA` and `DDRB`; its includer
  brings `probe.asm` first.
- `CHIPBAD` (`vars.asm`) = `BADMASK+0`, the RAM test's own entry in its
  results (test 0's; entry 8, the RAM's items, has a bit per bank, all
  eight on a 130XE, and any of its bits is a RAM fault to test 1's rule,
  `ramstate`, so a chip there would take test 1's verdict away). Cleared
  with the BSS page (the boot, `again`), left alone by `tomenu`, so the
  system banks read it.
- Every way to the menu runs the probes, at one place, `no_os` in
  `stage2.asm`: the RAM test's end, the test skipped (S, SELECT or left:
  stage 1's `skipchk` by `entry2`, stage 2's `skip2` by `SKIPTO`), first or
  from the menu's line 0, and the long memory test's way back (`BACKMK`).
  With `SKIPRAM` set it goes on to `tomenu` with no summary. The GTIA probe
  needs a text screen: on the long test's way back there was none yet, so
  the cartridge looks at `SKIPRAM` at `rl_go`, after stage 2 has drawn its
  own (`RAM TEST`). Up to v0.16.29 those ways left `CHIPBAD` 0: no line, and
  the final "not complete".
- The summary (`stage2.asm`) reads none of it (Mike, 2026-12-23: "The
  failures from the dead test shouldn't show up in the ram test in the
  diag suite but in the menu results!"): its rows, `FAILURES`, border and
  sound are the RAM's alone, and so is line 0 of the menu and the results
  page. Up to v0.16.29 it said `RAM PASSED  GTIA BAD`, counted the parts,
  went red and played the part's code, and line 0 said `FAIL` (ruling R57,
  superseded).
- The chips' line (`common.asm`, `chipln`, A = the row, nothing with no
  part bad): row 15 of the menu, row 12 of the results page, the same text
  at the same columns, `DEAD TEST` and from column 18 `putparts`
  (`info.asm`, the system banks only: the parts in the tree's order, a
  blank before each, then ` BAD`). At most three parts, 37 columns: with
  ANTIC bad and a picture `chipchk` doesn't judge GTIA. In the boot disk's
  and the 32k+ tape's (`RAM8`) the line is `CHIPS             PIA BAD`, by
  `PIABAD`: no dead test runs there.
- The final (`common.asm`) takes `CHIPBAD` as a fault (the doom, red), and
  the code (`report.asm`, `CHIPCK`: the system banks' library, `TEST` 8
  only) comes after bank 8,
  as a ninth bank (`RBANK` 9, one item: `ri_chip`), the first bad part's
  code as the dead test plays it (the design's rows 26-29; the signals'
  Task 16a), at the ROM test's tones: the marker (`T_MK1`, two blips),
  `T_RLONG` 4+3 times for ANTIC or GTIA, 4+2 for POKEY, 4 for the PIA,
  in fours, one `T_RSHORT` (GTIA two), then `T_END`, the suite's 1.4 s
  between; after the ROM's and the RAM's items (four a
  round in all). Up to v0.16.29 the summary played it and the final the
  doom alone. Test 1 is unchanged: its
  RAM rule reads `BADMASK+8` only, so it still passes, with its own tune.
- The checks of this (`carttest.py`'s `rm-*`, `disktest.py`'s `rm-pia`,
  `found-*-pia-a0*`): a good machine, the PIA, POKEY, GTIA, GTIA and the
  PIA, and GTIA with a bank bad; `rm-skip*`: the ways with no summary.
- The faults of the older checks (`deadtest.py`, call P3; what they expect
  of the summary, line 0 and the final is still v0.16.29's, to be brought to
  the above): `ho-gtiadead`, `ho-vctop128`,
  `ho-pokeydead`, `ho-nopokey` (the speaker's 11 beeps), `ho-t4dead`,
  `ho-pia-a1-30`, `ho-pia-a1h-30` (A1 letting go at 30 s, in the suite's
  RAM test: the fault core's codes 22 and 23), each with its `-xl` twin;
  `ho-xl-piaa0h` and `ho-piaa0h-800` (A0 at 1 from 20 s, after the pass's
  own hand-over: with the PIA bad no press goes on, FX2); the notes
  counted by `notecount()` (voice 1's: AUDC1's on-writes with AUDF1 as it is
  then, `voice1()`, ruling R54, the start of the plan's `notes()`).
  `ho-pia-a1-30-xl` also `FOUND: XL/XE` and
  `TEST 1 PASS` (piachk wrote nothing). `ho-gtiadead-final` and `-xl`:
  measured presses on to the final: test 1's own pass tune, the results
  page, the final a fault, `CHIPBAD` and `TEST` in BSS.
  `ho-nopokey-noise-s1..6` (`BUS800`) and `ho-nopokey-xe-s1..6` (`XE3`):
  POKEY out on a random bus from just before `chipchk` (`sim.py
  --nopokeyat`, ruling R53: from power-on a random SKSTAT reads as S and
  the RAM test is skipped, the roadmap's gap row FX5-S), `CHIPBAD` 8 in
  BSS. `ho-nogtia-noise-s1..6` and `ho-nogtia-xe-s1..6` (ruling R56):
  GTIA out from just before `chipchk` (`sim.py --nogtiaat`: from power-on
  a random CONSOL presses START and the dead test hands over at once),
  `CHIPBAD` 4; `ho-nogtia-noise-old` and `-xe-old`, seed 145, which the
  one-read probe before R56 passed on both buses (a scan of the
  simulator's draws found 13 such seeds in 1-3000, each one run).
  `ho-nogtia-xl` (ruling R67, a cover): GTIA out from power-on on XL3's
  $FF bus, where the PAL gate passes ($FF reads as NTSC) and the 8
  collision reads decide: stage A's `R_ROMBAD` bit 2, a key at 20 s hands
  over (CONSOL reads no key), `CHIPBAD` 4; no border or speaker assertions
  (GTIA's writes are lost). `ho-t4pia` and `-xl`: two parts, POKEY and the
  PIA. `ho-ramgtia` and `-xl`: a bank bad and GTIA dead, walked to the
  results page; `ho-ramchips-row12` and `-xl`: banks
  2 and 3 bad with GTIA and POKEY. `ho-none` and `-xl` (covers): `ALL
  PASSED` and the summary's own charge (T to T + 1.5 s). `self-poke-chip`:
  a byte of the chips' bank's font copy changed, test 1's self-check
  fails. The simulator's collisions read PF2 ($04), as both GTIA models
  do over a text screen (`--static`'s `static_bus` checks it and
  `--nogtiaat`).

### The PIA before the machine line (D3's FX9)

The machine line is read through the PIA: `detect` (`display.asm`) reads
port B's direction register through PBCTL, and a select fault (A0 or A1
not reaching the PIA) turns that into a guess: an XL/XE read as a
400/800, its OS then failed as three unknown chips. And test 1's switches
of port B (the self-test ROM, BASIC, the XEGS's game) and the bank 4
test's (the OS out) used to trust the port: with A1 at 1 a PORTB read is
PBCTL ($3C), so the self-test never came in and the OS failed, and bank 4
read `NOT FOUND`. `PIACHK` (`build.py`'s `PIA`, where it fits; its
`pia_report` prints which images have it):

- **At the boot** (`boot.asm`, every image's, before `jsr detect`): on a
  tape or a disk `jsr piachk`, its carry to `PIABAD` (`vars.asm`:
  `AIABAD+$0F`, AIABAD's entry 15, which only `merr` writes, by bank;
  cleared with BSS, the boot and `again`, and set again there). The stack
  is proved there, BSS cleared, and PACTL and PBCTL read $3C, `piachk`'s
  reads first: the XL OS's cold start (rev 2 and rev 3 alike: LDA #$3C,
  STA PBCTL, LDA #$FF, STA PORTB at $C4F3-$C4FC, then PBCTL $3C again)
  and `entry`'s PACTL; the simulator, which runs no OS cold start for a
  tape, starts them at $3C and port B's latch at $FF (D3 Task 9's
  report). On the cartridge (since the flow-first plan's Task 7) `P_PIAF`
  inline and the set-up and `MACHTEST` on its ok way, `INC PIABAD` on the
  others: [The suite's boot writes the PIA failsafe (the flow-first plan's
  Task 7)](#the-suites-boot-writes-the-pia-failsafe-the-flow-first-plans-task-7).
  (Before Task 7 the cartridge's `entry` made its set-up and `MACHTEST`
  with no RAM, and `piachk` came after them.)
- **With `PIABAD`:** `detect` reads no port B (no PBCTL write: plan call
  P13) and leaves `MACHINE` 0, so nothing after writes PORTB (the RAM size
  probe's RAM under the OS and extended banks need `MACHINE`; so do
  `underos`, `xebanks` and test 1's XL/XE reads); `machinfo` (`info.asm`)
  prints `FOUND: ? (PIA BAD)` and the RAM main RAM answered with; test 1
  reads no OS (its three lines `NOT CHECKED (PIA)`, `RN_PIA`).
- **Test 1, port B as a live port** (`t_rom.asm`; P13: never a compare
  with the value just written): before each switch the bits it changes
  read their known values (PORTB `AND #$81` = $81 before the self-test's;
  bit 1 = 1 before BASIC's; bits 1 and 6 = 1 before the game's), after it
  the changed bit its new value. With A1 at 1 the before-read fails
  ($3C), with A0 at 0 the after-read (port A's inputs). A failed switch
  writes nothing (before) or puts PORTB back (after) and leaves the part
  not checked: its name number `RN_PIA` ($FD, above every name, as
  `RN_UNST`), so `romline` prints `NOT CHECKED (PIA)` with no CRC; no
  item; `ROMHAVE`'s `RH_NP` (bit 5) makes the result partial (`tresult`,
  through `T1PART`, and `final`). On the cartridge `bw_src` and `xg_src`
  (in low RAM, the cartridge off) report it as `BWHAVE` $FF; `bs_np` and
  `gm_np` set the line. The OS's: `osread` sets `RH_NP`, and `t_rom` then
  names no OS (`tr_np`).
- **The bank 4 test** (`xlram.asm`'s `osoff`, for `underos` and the long
  test's `osout`): before, bit 0 = 1; after, bit 0 = 0. Failed: `OSRAM` 3,
  the summary's row `7 BANK 4 $C000-$FFFF      NOT CHECKED` (`stage2.asm`),
  never `NOT FOUND`. (`xebanks` is unchanged: it reads PORTB into
  `PBSAVE` and switches as before.)
- **Room:** about 190 bytes in a boot image (`piachk` 157, its call, the
  machine line) and 170 in test 1's. `build.py` gives `PIACHK` to every
  image but `diag-8k-01-ram` (and the disk set's copy), `diag-8k-02-rom`,
  `diag-8k-03-input`, `diag-8k-06-video`, `diag-8k-memtest`, the boot
  disk's RAM8 (each with under 150 bytes free) and the cartridge's long
  memory test (its image would take a second bank, its font being
  1K-aligned, and move every bank number after it); those keep v0.16's
  way (`NOPIA`; `pia_report` stops the build if an image's defines and
  `NOPIA` disagree). The cartridge's bank 1 had 130 bytes, so test 2 moved
  to a bank of its own (`KBBK`, above). Bytes free after: the boot disk's
  ROM piece 14, `diag-16k-02-system` 1,740, bank 0 354 before its font.
- **The checks** (`carttest.py`): `t1-xl-pia-a1h-30` (the cartridge, `XL3`,
  A1 at 1 from 30 s, after the hand-over: test 1's OS, BASIC and GAME
  lines `NOT CHECKED (PIA)`, never `unknown` nor `TEST 1 fail`, yellow
  and never the charge; bank 4 `NOT CHECKED`, never `NOT FOUND`) and its
  twin with no fault, `t1-xl-30-none` (a cover); `found-xl-pia-a0` and
  `found-800-pia-a0` (the 32k+ tape, A0 at 0 from power-on: the tape
  loads, as the OS's cassette boot needs no port B: `FOUND: ? (PIA BAD)`,
  test 1's `OS $D800   NOT CHECKED (PIA)`, never `TEST 1 fail`) and their
  covers `found-xl-good` and `found-800-good`. `deadtest.py --static`'s
  `static_suite_piachk`: in every image of `build.py`'s `PIABOOT` with
  `PIACHK`, `JSR PIACHK`, `LDA #0`, `ROL`, `STA PIABAD`, `JSR DETECT` in a
  row, each JSR to its label; none in `NOPIA`'s; the cartridge's bank 0
  by its own rule since the flow-first plan's Task 7 (`static_cart_pia`:
  below).
- **Where the result shows** (2026-12-23, Mike's word above): only
  `diag-16k-01-ram`, with no menu after it, still has it in its summary
  (`PIAFLT`: `PIACHK` without `GOMENU`). The boot disk and the 32k+ tape
  show `CHIPS             PIA BAD` (`chipln`) on the menu and the results
  page, their summary and line 0 the RAM's alone; the final is a fault as
  before. `OSRAM` 3's `BANK 4 NOT CHECKED (PIA)`, the notice and yellow,
  are about the RAM and stay, now on the cartridge too (`RAMPIA` is
  `PIACHK`): its summary would otherwise say `ALL PASSED` with bank 4 not
  read. The boot disk's long memory test, back to the menu, is the RAM's
  alone too (`tape2`'s `PIAFLT`: `PIACHK` without `CART`).
- **The result** (the whole-D3 review's rulings R65, R66; G10, fs rule
  T5). `diag-16k-01-ram` with `PIABAD`: `fin` goes to `report` (red, the
  doom; the tapes' reporter has codes for the RAM only, so no part's code
  follows) and the summary's row 16 says `RAM PASSED  PIA BAD`, never
  `ALL PASSED` (`FAILURES` counts the PIA). Every format with `RAMPIA`,
  with `OSRAM` 3 (bank 4 `NOT CHECKED`): row 16 says
  `RAM PASSED  BANK 4 NOT CHECKED (PIA)` (and the next tape where
  `CARTIN`'s notice names it, the 16k tape: `su_nx`), never `ALL PASSED`,
  and `fin` goes to `notdone`: the system tests' `partial` (steady yellow,
  one chirp; since the signals' Task 13 both play `defs.asm`'s `NOTICE`),
  then rounds of `hold` in yellow, SELECT the notice again, and
  with the menu next (`GOMENU`) on by itself after `AUTON`'s three rounds,
  as `pass` does; not `cartend`, whose white and typing mean a cartridge
  in the way. The system's `final` (`common.asm`, `PIACHK` without `ROM`)
  takes `PIABAD` as a fault. Checks (`carttest.py`): `found-16k-pia-a0`
  (the 16k tape's summary); `found-xl-pia-a0` and `found-800-pia-a0` (the
  32k+ tape's: `ALL PASSED`, `FAILURES: 0`, green, never red); their
  `-final` twins press on (START at 45 s, 8 at 52 s: line 0 `PASS` and
  `CHIPS             PIA BAD` on both pages, the final red with the
  doom); `t1-32k-xl-pia-a1h-8` (the 32K tape, A1 at 1 from 8 s: bank 4
  `NOT CHECKED`, the notice, yellow, and notdone's chirp, AUDF1 80 at
  15.41 s, so a silent hold fails; never red, green or the charge, test
  1 after it by itself; since the signals' Task 13 its sound is the
  notice, by `notes()`).
- **The long memory test** (D3 Task 12b, ruling R72; G10): `tape2` with
  `PIAFLT` (`diag-16k-memtest`, its disks; not the boot disk's `disk-mem`,
  above, nor the cartridge's, which has no `PIACHK`: R63). `PIABAD` makes its
  result a fault; the passes and the log are as before.
  `logpass`'s `lc_set` (also `mtinit`'s first border) gives `BCOL` red
  with `PIABAD` whatever the log says, so never green. `endpass`'s pulse
  (heard with no picture only: `QUIET` 0) is `T_DM1` (the red flash, the
  doom's first note) for `T_J1` (the green flash, the charge's first).
  `stop`'s `st_any` takes `PIABAD` to `st_bad`: `report`, red and the
  doom, no bank's code with the RAM passed (the reporter has none for a
  part). The summary's row 21 says `RAM PASSED  PIA BAD` for
  `ALL PASSED` under `RESULT: NO ERRORS` (with RAM errors
  `FIX SOLID FIRST`, as before). `mtagain` (R) clears the results and
  first errors, BSS $40-$CE (`ldx #PIABAD-[BSS+$40]`, `sta BSS+$3F,x`,
  `dex`, `bne`: X $8F down to 1), keeping `PIABAD` ($CF) as it keeps what
  the boot found. Its old loop (`ldx #$8F`, `sta BSS+$40,x`, `dex`, `bpl`)
  ran once, X being $80 or more after the `dex`: it stored BSS+$CF alone,
  so R cleared `PIABAD` (after it the machine line said `FOUND: 400/800`
  on an XL/XE and the run was green) and none of the results its comment
  named. (Task 12b's first build only moved that one store to $CE; the
  task's review found the loop.) R runs `mtagain` only on
  `diag-16k-memtest` and its disks: with `CART` (the cartridge's long
  test, the boot disk's) `stop` doesn't point `RETESTV` at it. The
  cartridge's long test, the one `BOUNCE` image without `PIACHK`, keeps
  the old loop, never run there, so the cartridge stays byte-identical.
  Room: `diag-16k-memtest` one page longer (copy A to $25FF, 222 bytes
  to spare; `TSTART` $27, its screen block still $2800), the boot disk's
  `disk-mem` the same pages (65 bytes to spare);
  the cartridge, its long test and the standalone byte-identical. Checks
  (`carttest.py`): `mem-xl-pia-a0`, `mem-800-pia-a0` (A0 at 0 from
  power-on: the tape loads as the 32K tape does; a key at 40 s, two
  passes, then R at 80 s): red from 1.9 s, never green ($C8, $CC) or the
  charge (AUDF1 81); the summary `RAM PASSED  PIA BAD`, never
  `ALL PASSED`, the doom (AUDF1 121 at 73.35 s); after R still
  `FOUND: ? (PIA BAD)`, never `FOUND: 400/800`. `mem-xl-pia-a0-nopic`,
  `mem-800-pia-a0-nopic` (`--vcounttop 90`: no picture, so the pulse is
  heard): the pass's end at 35.03 s red with AUDF1 121, never $CC or
  AUDF1 81, then the doom. The covers `mem-xl-good`, `mem-800-good`:
  `ALL PASSED`, green and the charge, never red. RED on b15cc2b's build
  (green throughout, `ALL PASSED` and the charge; after R `FOUND: 400/800`;
  with no picture the green pulse); a build without `mtagain`'s change
  fails the first two on R alone. `mem-800-retest`, `mem-xl-retest` (a
  stuck bit at $B000-$B0FF, bank 3, clear of copy B and the screen; a key
  at 20 s; R during the code's tones, taken at the first pause, 48.4 s /
  56.0 s): at the run's end, 50.5 s / 58.5 s, before the new pass's first
  error there (51.5-52.5 s / 59.5-60.5 s, measured), copy B's BSS $40-$CE
  all 0 (`--bss` from the build's labels, `membss`; `--peek 40-CE`). RED
  on e6ebdc4's build (bank 3's six entries kept after R); a mutant that
  clears $40-$CF passes them and fails `mem-*-pia-a0`.

### The suite's boot writes the PIA failsafe (the flow-first plan's Task 7)

Mike's rule (re-review R2): every PIA write is failsafe, in the dead test
and in the suite's boot. Wherever a stuck A0 or A1 lands a write, on the
64K XL and the 130XE, on the fault core's reset and a 6520's: port B's
pins keep PB0, PB1, PB6, PB7 (and a 130XE's PB4, PB5) at 1, no control
register gets an interrupt enable (bit 0, or bit 3 with bit 5 clear:
ruling F10), CA2 and CB2 are never driven low and are inputs only while a
probe runs. The PIA write table
(`.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`, section 3)
found the suite's boot short of it:

- **The cartridge** (bank 0, `boot.asm`): `entry` made the set-up
  (PBCTL $3C, PORTB $FF, the direction registers, DDRB $FF) and ran
  `MACHTEST` (PORTB $FE, then $FF) with no RAM, before `piachk`. A select
  fault present at power-on never gets there (the dead test's hand-over
  gate, `P_PIAF`, refuses it), but one that starts after the hand-over
  meets the PIA as the round left it (the latch $FF, the direction
  registers selected): A0 at 1 let `MACHTEST`'s PB0 switch through for
  real (the OS ROM out at 17.353 s, `pb-safe-suite-a0-1-*` RED), A1 at 1
  put the set-up's PORTB $FF in PBCTL (`$3F`, CB1's interrupt enabled:
  `pb-safe-suite-a1-1-*` RED).
- **`piachk`** (`P_PIAX` then): with A1 at 1 where its reads first pass
  (the control registers themselves, still $3C: a fault that lets go
  after the boot, at the cartridge's chips bank) its DDRA $55 lands in
  PACTL, CA1's interrupt enabled (`$55`, `pb-safe-suite-late-a1-1-*`
  RED). (At a tape's or a disk's boot A1 at 1 from power-on is caught by
  its reads first: `lr_pass`'s BASIC-out write has made PBCTL $3E.)
- **The boot disk's loader** (`dload.asm`'s `dchain`, in every piece but
  the boot's): PORTB $FF just before `cli`; with A1 at 1 it lands in PBCTL
  (CB1's interrupt enabled, and an IRQB flag no read of port B could clear
  there).

As built:

- **The cartridge's boot** (`boot.asm`, `ROM`): nothing written to the
  PIA before its probe but `entry`'s PACTL $3C (the motor off: $3C in CRA,
  CRB or DDRA moves no pin and enables nothing), and `lr_pass`'s BASIC-out
  write left out (`.ifndef ROM`: BASIC can't be in over the slot's
  cartridge, and the latch is the dead test's $FF). After the RAM size,
  just before `detect`, `probe.asm`'s `P_PIAF bp_ok, bp_no, bp_no`
  (inline; the dead test's own probe, its values $04 and $00 to $D301
  alone, after reading $D303); `bp_ok`: the set-up as before (the latch
  $FF before DDRB) and `MACHTEST`, DDRB by the machine, PBCTL $3C;
  `bp_no`: `INC PIABAD` (BSS cleared: 1), no PIA write. Bank 0 has no
  `piachk` now (`display.asm` includes `piachk.asm` only for the tapes
  and disks, and gives the cartridge `DDRA` and `DDRB`). Why not at
  `entry`: the verdict must reach `PIABAD`, and from `entry` to `lr_pass`
  there is no RAM and S was the short check's (`stuck.asm`, gone since
  the three-ways plan's Task 8); after the
  RAM size the stack is proved and BSS cleared. Before `P_PIAF`, the
  reads first where PBCTL reads bit 2 set (`bp_pf`, fix round 1: the
  review's I1): PACTL and PBCTL `AND #$3F` must both read $3C, else
  `jmp bp_no` with nothing written (`piachk`'s step 1). Bank 0's boot has
  three ways in. From the hand-over (`entry`) PBCTL is the round's $38,
  bit 2 clear, and `P_PIAF`'s step 1 writes no control register (`entry`'s
  PACTL $3C is what $D303 reads with A0 stuck at either level: at 1 it
  lands in CRB, $D303's own register; at 0 it lands in CRA, which $D303
  reads too then. Either way the reads first read one control register
  twice, $3C, and go on). But the RAM test
  again from the menu (tape1's `again`: `jmp lowram`, no `entry`) and the
  long memory test's way back (tape2's `backcart`: `jmp $A000`, `entry`)
  come with the set-up's PBCTL $3C in force, and with A1 at 0 from after
  the boot $D303 is then port B's latch: unguarded, `P_PIAF`'s step 2
  ($D303 $00) drove every pin low (DDRB $FF; `pb-safe-suite-again-*`,
  `pb-safe-suite-memback-a1-0-xl`: pins $00 at 48.973 s and 109.433 s on
  79b02ea's build). With A1 at 0 the reads first are port A's and port
  B's pins ($FF): bad, nothing written. 28 bytes.
- **`piachk`** (`piachk.asm`, the tapes, the disks and the cartridge's
  chips bank): the reads first as before, then $38, `P_PIAF`, $3C.
- **`dchain`**: `LDA PORTB`, `CMP PBCTL`, and PORTB $FF only where they
  differ (A1 lost, at 0 or 1, makes them one register; a good XL/XE's
  port B reads its pins, never $3C).
- `probe.asm`'s `P_PIAX` is gone (no user left).
- `build.py`'s `NOPBCHK`: the boot disk's ROM piece (1 byte free) and
  RAM8 (5) have no room for `dchain`'s 8 bytes and keep v0.16's PORTB $FF;
  `pbchk_report` prints which (a known limit: on those two, with A1 stuck
  at 1, the chain to the next piece still enables CB1's interrupt).
- **Room** (bytes free, before -> after): the cartridge's bank 0 199 ->
  206 before its font (`P_PIAF` inline, 161, for `piachk`, 157, its call
  and `lr_pass`'s BASIC-out write), 178 with fix round 1's reads first
  (28); the chips bank 6,505 -> 6,459
  (`P_PIAF` 46 more than `P_PIAX`); the tapes and disks with `PIACHK`, 46
  each (the free bytes before the image's sum: `diag-8k-05-sound` 234 ->
  188, `diag-16k-03-hello` 84 -> 38, `diag-controls` 92 -> 46,
  `diag-16k-memtest` 145 -> 93, the disk set's sound disk 76 -> 30;
  `diag-8k-04-ports` 18 -> 228 and `diag-16k-02-system` 25 -> 235, a page
  longer; stage 1 before its stage 2: `diag-16k-01-ram` 252 -> 206,
  `diag-32k-xl-xe` 109 -> 63, the boot disk's RAM16 213 -> 167); the boot
  disk's pieces with `dchain`'s check, 8 each (MENU 203 -> 195, RESULTS
  197 -> 189, INPUT 65 -> 57, PORTS 47 -> 39, SOUND 120 -> 112, VIDEO 18
  -> 10, RAM16's end 458 -> 450, MEM 258 -> 198 with its `piachk`).
  Unchanged: every dead-test bank, the system banks, the 8K standalone
  (md5 `c219bcc7`), and every image without `PIACHK` or `dchain`.
- **The simulator:** `--piaaat ho` (the select fault from the dead test's
  hand-over on: `hw.aline` is set where sim.py sees the hand-over, before
  bank 0's first instruction; a `.car` only) and `--ctllog` (the control
  registers' log: `pia ctl: T s CRA $xx CRB $xx`, at power-on and each
  change, bits 0-5 where the PIA decoded the write).
- **The checks** (`carttest.py`; `pb_safe` and the pin log's helpers
  moved there from `deadtest.py`, which imports them): `ctl_safe(t0, t1)`
  (no control register value with bit 0, or bits 5-3 001, 011, 100, 101
  or 110; an input, 000 or 010, back to an output within `CTL_IN`, 0.01
  s, unless it is the power-on state: A1 at 0 from power-on leaves both
  at the reset's 0 for good); `suite_safe(span, t1)`: `pb_safe` and
  `ctl_safe` from sim.py's `hand-over at` line to span s after;
  `bank_safe(bank, t, span, t1)` (and `chips_safe`, its chips bank's):
  `pb_safe` and `ctl_safe` from 0.01 s after the first switch into the
  bank after t s (the `cartridge:` line's
  times are to 0.01 s, the pin log's to 0.001 s: the bank 4 test's last
  switch back, PB0 in, can share the switch's printed hundredth).
  `pb-safe-suite-{a0,a1}-{0,1}-{xl,xe}-{core,real}` (`GO8M`, `--piaaat
  ho`, `suite_safe(60, ...)`: RED A0 at 1 and A1 at 1, as above; A0 at 0
  and A1 at 0 covers), `pb-safe-suite-late-{a1-0,a1-1}-{xl,xe}` (A1 from
  20 s, the boot's PBCTL $3C in force, `chips_safe(20, 3, ...)`: A1 at 1
  RED, as above; A1 at 0 a cover, the chips bank's `piachk` writing
  nothing; the bank 4 test's PB0 switch, about 4.8 s before it, made on purpose with
  the PIA proved at the boot, is outside the window; the 130XE's look at
  120 s, its RAM test the longer), `pb-safe-suite-again-a1-0-xl`, `-xe`
  and `pb-safe-suite-memback-a1-0-xl` (fix round 1: bank 0's other ways
  in, A1 at 0 from after the boot; `-again`: S at 22 s, START at 46, '0'
  at 48, the fault from 47 s, `pb_safe` and `ctl_safe` 47-55 s and
  `bank_safe(0, 47, 6, 55)`, so a run that never reaches `again` fails; `-memback`:
  the long test from the menu, a key at 80 s, its summary's key back to
  bank 0 at 108.61 s, the fault from 80 s, `bank_safe(0, 100, 3, ...)`:
  from the way back; no 130XE twin: its long test's pass runs past 180 s,
  and the way back is the same code, which `-again-xe` covers; RED on
  79b02ea's build, pins $00),
  `pb-safe-tape32-{a1-0,a0-1,a1-1,a1-0-late}-{xl,xe}` (the 32k+ tape,
  `pb_safe` and `ctl_safe` from power-on to 60 s; `-late`, A1 at 0 from
  0.01 s, after the OS's set-up; all covers) and `disktest.py`'s
  `pb-safe-disk-*`, the same four on the boot disk to 75 s (its RAM
  piece's chain to the menu's at about 44 s; `disktest.py` takes
  `('fnout', t, f)`, carttest's `'fn'` form). The plan's tape and disk
  rows were A1 at 0 and A0 at 1 from power-on on both resets: on a 6520
  with A1 at 0 the XL OS's own PORTB $FF lands in DDRB with the latch at
  0 (`$C4FA`) and switches its ROM out under itself, so no tape or disk
  boots, and with A0 at 1 its cold start reaches CRB before its PORTB, so
  it leaves the PIA as the core's reset does (the table's 3.2); sim.py
  refuses `--piareset real` for a tape or a disk (it doesn't run the OS's
  cold start), so those rows are the core's alone, and A1 at 1 and
  `-late` were added. `--static`'s `static_suite_piachk` takes the
  cartridge's bank 0 by `static_cart_pia`: the first `LDX PBCTL` (`P_PIAF`,
  at `BP_PF`) before every PIA write but `entry`'s `STA PACTL`; just
  before it the reads first, instruction by instruction (`LDA PBCTL`,
  `AND #4`, `BEQ BP_PF`, `LDA PACTL`, `AND #$3F`, `CMP #$3C`, `BNE BP_G`,
  `LDA PBCTL`, `AND #$3F`, `CMP #$3C`, `BEQ BP_PF`, `JMP BP_NO`: fix
  round 1, so the guard can't be dropped); its ways out `JMP BP_OK` and
  twice `JMP BP_NO`; `BP_NO` is `INC PIABAD`; no PIA write
  past the probe before `BP_OK` but the probe's own (DDRB, PBCTL); the
  set-up's `STA PORTB` at `BP_OK` or after; one `JSR DETECT`, after it
  all; no `JSR PIACHK`.

### The ROM test's self-check

The ROM test also checks the program it is part of (`selfchk`, item 6).
A tape or disk piece with the ROM test ends in the image sum and then 4
more bytes, `CRCFIX`. `mkcas.py`'s `patch_boot` puts there the CRC32 of the
image from `CRCAT` up to them, as it is in RAM once the boot has run (the
page operands boot.asm changes as it runs at their final values), so at
run time the CRC from `CRCAT` to the end leaves the register at the CRC32
residue, $DEBB20E3, whatever the program: there is no per-build constant
in the code. On the cartridge `mkcar.py` stores each code bank's CRC32 of
$A000-$BEFF at $BFF6 (a code bank's code must stay below $BF00), and the
ROM test switches each bank in from a routine in low RAM to compare.

**The CRC32** is the reflected one, polynomial $EDB88320, everywhere. A
tape or a disk piece takes it a bit at a time (`crcpg`: no room for a
table in 8K). The cartridge (`.ifdef ROM`) has 89
banks to check on the 8 Mbit, so it takes it a byte at a time from a 1K
table: 52 cycles a byte, 0.23 s a bank where it was 1.62 s, for the OS
and BASIC reads too. The CRC32s are the same ones.

- **The table** is made at the start of test 1, every time (`crctab`,
  from the polynomial, a twentieth of a second), at $0400-$07FF: four
  pages, entry n's bytes at `CRCT0`+n ($0700) down to `CRCT3`+n ($0400).
  That 1K is low RAM, so the boot has tested it before anything runs and
  a bad RAM test further up can't spoil it; it is the block test 7 has
  its players and display list in, nothing keeps anything there from one
  test to the next (`undercart`, `ldmem` and the hello's player copy
  themselves to $0600 each time they run), and it is nothing the
  cartridge uses of the OS's ($0400-$047F is the tail of its cassette
  buffer; its variables are in pages 0, 2 and 3). `CRCT0` is the page at
  $0700 so that $07FE/$07FF never read $5A, $A5, the mark for "back from
  the long test".
- **The readers** (`bw_src`, `bk_src` and a copy of `crcpg`, 144 bytes)
  go to `BWAT` = $0100, the bottom of the stack page, since the table
  has $0600: the stack starts at $01FF and, with interrupts off, is at
  most 7 bytes deep while a reader runs and 8 in the counter (the
  simulator prints the lowest S, and `self-xl` checks it: `S_LOW`,
  $F7), and the build stops if the readers reach $01C0 (`BWTOP`).
- **The counter** (`sk_show`): row 5 says `CHECKING CARTRIDGE: BANK n OF
  m` before each bank is read (m = `SKBANKS`: `CODEBK` + `DEADCODE` + 3, the
  chips' bank, test 2's and SPKBK; the chips' bank is test 2's since the
  bank-budget study's BB1, so that bank is read twice and m stays 90; the
  checks read it from the build's labels), row 6 `START
  SKIPS THIS CHECK` (see [The skip](#the-skip-the-cartridges-count)), and
  `t_rom` clears both rows for the ROM lines. Without a picture, no
  counter.

The simulator's `low RAM preserved` line leaves $0400-$07FF out once the
cartridge's test 1 has run (its readers ran in page 1).

### Test 1 only on stable RAM

Mike (2026-11-27): "rom should be tested for pass/unknown/unstable all
without ram, crc32 only if ram is stable". The CRC32 is worked out in RAM
(its sum, its pointers, the stack, and on the cartridge its table at
$0400), so test 1 (`t_rom.asm`) first asks how the suite's own RAM test
left the RAM in this power-on. The dead test's result is not carried
over: the hand-over is a cold start.

- **Where:** `RAMRULE` builds, where the RAM test runs in the same load
  as test 1 (`RAM8`): the cartridge, the 32k+ tape and the boot disk
  (its ROM piece and its results piece).
- **`ramstate`** returns 0 stable, 1 a fault, 2 not tested, from the record the
  menu and the results show as test 0: `BADMASK+8` (BSS+$48), one bit a
  bank as `tomenu` (`stage2.asm`, the cartridge) and the 32k+ image's
  start make it from the RAM test's entries (any bit: a fault, one found
  before S too), then `SKIPRAM` (BSS+$FE: S, or the long memory test's
  way back). Low RAM, the start's own check, halts the boot when it
  fails, so it never gets this far bad. `STASH` holds the results only
  while a failed test's code plays or (with `KEEP`) while the RAM test
  runs again from the menu, and test 1 runs in neither.
- **The separate-load builds ignore the rule** (`diag-8k-02-rom`, its
  disk in the disk set, `diag-16k-02-system`; ruling R23, Mike: "Power
  cycle is likely so ram pass state in ram won't work, just ignore"). The
  RAM tape ran in another load, most likely another power-on, so nothing
  in RAM can tell them what it found. Their test 1 is as before, byte
  for byte: CRC32 always, no note, and a good machine ends green.
- **The state is kept in `ROMHAVE`** (test 1's results in zero page, for
  the results page too): bit 7 `RH_NJ` not judged, bit 6 `RH_NT` the RAM
  not tested.
- **A fault:** no ROM is read at all, the cartridge's count of its banks
  neither. `romline` and the self-check's line print `NOT JUDGED: RAM
  FAULT` (BASIC's line too: `rs_have` sets its bit), row 20 `THE DEAD TEST
  JUDGES THE ROM WITH NO RAM`, no item is set, and `t_rom` ends at
  `common.asm`'s `tendnr`: the test isn't counted in `MRUN`, and its bit
  is cleared first, so an earlier run's PASS or FAIL goes too (the RAM
  test run again from the menu can find a fault after test 1 passed).
  So `tline`
  says `TEST 1 NOT JUDGED: RAM FAULT` (never PASS), the menu and the
  results `-`, and the final is partial unless something failed (the
  RAM's fault did: red, its code).
- **Not tested:** the CRC32 runs and judges as ever, row 20 says `RAM NOT
  TESTED`, and a pass is shown as `partial` (yellow, the notice; the
  start-up chirp before the signals' Task 13), not the charge: `tresult` for test 1 (the final is already partial:
  `SKIPRAM`).
- **Row 20** is below every ROM line, on test 1's page and on the results
  page (where the lines start at row 13 and end by row 19), and above the
  result line (21).
- **Room:** 199 bytes (the cartridge's bank 1: 348 bytes free before,
  149 after; the 32k+ tape). On the boot disk 261 in the ROM piece (the
  199, and `partial`, 62 bytes, for test 1's own yellow: the results
  piece has the final's) and 146 in the results piece (the lines' NOT
  JUDGED and row 20). None on the separate-load builds.
- **The boot disk:** its ROM piece must fit an 8K machine ($0900-$1BFF)
  and had 47 bytes free, so the results page and `final` went to a piece
  of their own (`RESULTS`, `RESPC`; see [The boot disk](#the-boot-disk)).
  The ROM piece: 47 bytes free before, 495 after the move, 234 with the
  rule; the results piece 827, then 681. The results piece shows the
  same lines from `ROMHAVE` (zero page, which the disk loader and the
  OS's SIO leave alone).

The ROM names come from the ROM list (below): published CRC32s (section
10 of the [design document](design/Atari-diag-cassette-scope.md) has the
sources), never the values of one machine.

### Every ROM read twice

Mike (2026-11-27): "in crc32 it should also check stability crc8 is
sufficient but if it's faster do the crc32 twice instead to check
stability since we have some ram." Test 1 reads every ROM it names twice:
the OS (each 400/800 chip; the XL/XE image and its halves), BASIC (a
cartridge or built in) and the XEGS's game; the OS chips 16 times where
the image has room, since the flow-first plan's Task 16 ([The OS read 16
times](#the-os-read-16-times-the-flow-first-plans-task-16)). Before 0.16's Task 5 only an
unknown OS was read again, and its line was named from the first read.

- **The reads:** each reader runs twice (`osread`, `basread`,
  `gameread`). On the cartridge (`C32TWICE`) the first read's CRC32s go
  to `CRC1` (TSCR+$14, 20 bytes: slot n at `CRC1`+4n, as at `OSCRC`), the
  second stays at `OSCRC` and is the one shown. The tapes and disks
  compare two CRC-8s instead: [The CRC-8 rider](#the-crc-8-rider-task-5b).
- **The verdict is `crcid`'s:** before it looks a CRC32 up it compares
  the slot's two reads; they differ: `RN_UNST` ($FE, above every name
  number; $FF is unknown), whatever either read matches. So every line
  (the OS chips, the XL/XE halves, BASIC, the game) gets it, and
  `romline` prints `UNSTABLE` (inverse) in place of the name, with the
  CRC32 (the cartridge's second read's; a tape's or disk's first, its
  only one). The results page (the boot disk's `RESULTS` piece
  too) shows the same.
- **The items** are the ones an unknown chip gets: the OS 1 (`tr_un`
  looks for `RN_UNST` first; else `osids`'s carry is item 3 as before),
  BASIC 2 and the game 7 (`cmp #RN_UNST; bcc`: a name number below it is
  a name). The beep codes don't change.
- **The XL/XE's halves** (ruling R25): `osids` shows them when the whole
  image is unknown or unstable, each named or `UNSTABLE` (a 1200XL's two
  chips, or the half the bad bit is in).
- **Gone the second time:** a cartridge (BASIC's slot) or a game that the
  first read found and the second didn't is `UNSTABLE` too (`CRC1`'s copy
  is changed, so the two differ; with the rider the first read leaves its
  CRC-8's complement where the second's goes).
- **Which way, per build** (`build.py` prints each image's, with its
  bytes free: `twice_report`): the cartridge reads the CRC32 twice
  (`C32TWICE`), the faster way with its table reader (52 cycles a byte);
  the tapes and disks, whose CRC32 is bit by bit (about 280), take the
  CRC-8 rider (`C8RIDE`, Task 5b, below).
- **Times** (Task 5's: the simulator, test 1's page to its result line,
  before and after): the cartridge 20.4 -> 20.7 s on a 400/800, 21.1 ->
  22.0 s on an XL/XE with BASIC, 21.3 -> 22.5 s on an XEGS;
  `diag-8k-02-rom` 3.1 -> 5.2 s on a 400/800; on an XL/XE with BASIC 7.7
  -> 14.4 s (`diag-8k-02-rom`, its disk, the boot disk), 8.9 -> 15.6 s
  (`diag-16k-02-system`), 9.3 -> 15.8 s (`diag-32k-xl-xe`). The XL/XE's
  reader then read $E000-$FFFF twice in each pass (the whole image, then
  its $E000 half), so a second CRC32 there was 24K at about 280 cycles a
  byte. Task 5b won most of it back: [The $E000 half only when
  shown](#the-e000-half-only-when-shown-task-5b).
- **Room** (Task 5's, bytes free, before / after): `diag-8k-02-rom` 100 /
  55, `diag-16k-02-system` 2363 / 2302, `diag-32k-xl-xe` 13847 / 13786,
  the boot disk's ROM piece 234 / 189 and its RESULTS piece 681 / 664
  (the line's `UNSTABLE`), the cartridge's bank 1 697 / 476 (after test
  3's move to bank 2, which made the room: 149 before it; see [The
  cartridge](#the-cartridge)); the double read is 45 bytes on the 8K ROM
  tape and the disk's ROM piece, 61 with the game, 67 on the cartridge,
  where the skip takes 154 more (131 at first, and 23 for each key on its
  own, fix round 1).
- **The guard:** `build_disk` stops if test 1's shared symbols
  (`T1SHARED`: `OSCRC`, `OSID`, `BASID`, `ROMHAVE`, `ROM_REPL`, the
  `RH_` bits, `RN_UNST`) differ between the ROM piece and the RESULTS
  piece: the ROM piece writes the results, the RESULTS piece shows them.
- **The checks** (`carttest.py`): `t1-unstable-os`, `t1-unstable-basic`,
  `rom-8k-unstable`, `rom-8k-settle` (the $D800 chip wrong on its first
  read only, then right: `UNSTABLE`, never its name), `rom-32k-unstable`
  (the halves), `rom-16k-unstable`; `rom-8k-steady` and `t1-steady` (the
  8K ROM tape and the cartridge: a chip steady but unlisted, `--rompoke
  E123=00`: `UNKNOWN`, item 3, never `UNSTABLE`); `disktest.py`'s
  `t1-unstable` (the RESULTS piece's page too) and `t1-stable` (a good
  XL/XE: PASS, green, no note).

### The $E000 half only when shown (Task 5b)

Task 5's review: `osread` went over $E000-$FFFF twice in each of its
reads on an XL/XE, once for the whole image and once more for the $E000
half on its own, though `osids` shows the halves only when the whole image
is unknown or unstable.

- **Now `osids` reads that half** (`or_e0`), twice, only in that
  branch: the first read kept at `CRC1+8`, as `t_rom` keeps `osread`'s,
  so `crcid` compares the two as for any slot. The $C000 half costs
  nothing: it is the whole image's CRC so far at $DFFF, in each of
  `osread`'s reads.
- **Bytes:** 15 on every image test 1 runs in (the cartridge too).
- **Times** (the simulator, test 1's page to its result line, before /
  after): on an XL/XE with BASIC, `diag-8k-02-rom` (tape and disk) 14.4
  / 11.0 s, `diag-16k-02-system` 15.6 / 12.3 s, `diag-32k-xl-xe` 15.8 /
  12.4 s, the boot disk 14.1 / 11.1 s (7.6 s with no BASIC, from 11.0),
  the cartridge 22.0 / 21.6 s (an XEGS 22.5 / 22.0 s). A 400/800 has no
  halves: unchanged.
- **The checks:** `rom-8k-xl-quick` (`carttest.py`: an XL/XE with BASIC
  on the 8K ROM tape, its result by 14 s: from 16.1 s before) and
  `t1-quick` (`disktest.py`: `t1-stable`'s case, by 44 s: from 45.0 s
  before) were RED before it (both tightened for the rider, below). The halves' lines stay as they were:
  `rom-32k-unstable` and the disk's `t1-unstable` (the $C000 half flaky:
  the $E000 half named), and `rom-8k-xlsteady` (new: the image steady but
  unknown, a byte of its international font changed: the $C000 half
  `UNKNOWN`, the $E000 half named, item 3).
- **Retimed:** `deadtest.py`'s `SELFXL` (87.0) and `GAMET` (87.5), test
  1's result on the cartridge now 0.4 s sooner; and `carttest.py`'s
  `32k-cartres` reaches the results page by presses, not `--auto`
  (`--auto` left the page about a second after it showed, so its 2 s
  looks caught it only by where test 1's end happened to fall).

### The CRC-8 rider (Task 5b)

Mike: "crc8 is sufficient but if it's faster do the crc32 twice". On the
cartridge a second CRC32 is the quicker way (its table reader, 52 cycles a
byte). A tape or a disk has no room for the 1K table and works its CRC32
out a bit at a time (`crcpg`, about 280 cycles a byte), so there a CRC-8
rides it (`C8RIDE`, t_rom.asm):

- **The first read** gives the CRC32 and, from the same bytes (each read
  once, `tax`), a CRC-8: polynomial $07, the high bit first, from $FF.
  `crcput` keeps the CRC-8 at `CRC1`+Y (slot Y/4's first read) and its
  complement at `CRC1`+Y+1.
- **The second read** (`C8ONLY` bit 7, set with `sec`/`ror` and cleared
  with `lsr` around each second read in `t_rom` and `osids`) is the CRC-8
  alone: `crcpg` skips the CRC32's bit loop, and `crcput` puts only the
  CRC-8, at `CRC1`+Y+1.
- **The verdict:** `crcid` compares `CRC1`+X with `CRC1`+X+1. A
  cartridge or a game gone by the second read leaves the first's
  complement there, so the two differ: `UNSTABLE` (the CRC32-twice
  builds change `CRC1`'s copy instead).
- **The CRC-8 a byte at a time, no table:** with t the CRC-8 EOR the
  byte, the new CRC-8 is t x^8 mod x^8+x^2+x+1: t EOR t<<1 EOR t<<2 (8
  bits), then $09 if t's bit 7 is set and $07 if its bit 6 is (x^8 = $07,
  x^9 = $0E). About 30 cycles; the second read about 50 a byte in all.
  Every (CRC-8, byte) pair was checked against the bit-by-bit CRC-8.
- **What it catches:** a CRC-8 misses no change of one bit, nor of any
  odd number of bits (x+1 divides the polynomial); a flaky bit's many
  changes are missed once in 256.
- **The CRC32 shown** is the first read's, the one read with a CRC32
  (the cartridge shows its second's).
- **Which images:** `build.py` gives `C8RIDE` to every tape and disk
  image test 1 runs in: `diag-8k-02-rom` (and its disk in the set),
  `diag-16k-02-system`, `diag-32k-xl-xe`'s system part and the boot
  disk's ROM piece; `twice_report` prints each image's way and its bytes
  free. The cartridge keeps `C32TWICE`.
- **Bytes:** 21 on `diag-8k-02-rom` and the boot disk's ROM piece (19 and
  153 left), 7 on `diag-16k-02-system` and `diag-32k-xl-xe` (the game's
  put through `crcput` too). Its save loops and the 4-byte compare give
  way to the pass flag and a 1-byte compare, so it costs less than the
  CRC-8 code itself (about 50 bytes).
- **Times** (the simulator, test 1's page to its result line, the CRC32
  twice / the rider): `diag-8k-02-rom` (tape and disk) 5.2 / 3.8 s on a
  400/800, and on an XL/XE with BASIC 11.0 / 7.5 s; `diag-16k-02-system`
  12.3 / 8.7 s; `diag-32k-xl-xe` 12.4 / 8.8 s; the boot disk 11.1 / 7.3
  s (no BASIC: 7.6 / 5.2 s). Before Task 5, with one read, these were
  3.1, 7.7, 8.9, 9.3 and 7.7 s.
- **The checks** (`carttest.py`): `rom-8k-crc8` (a 400/800's three
  chips) and `rom-8k-crc8-xl` (an XL/XE's whole image, its $C000 half and
  BASIC) read `CRC1` from zero page at the run's end (`sim.py --bss 0
  --peek D4-E7`) and want each slot's two bytes to be the CRC-8 of its
  bytes, worked out in Python: RED on the CRC32-twice build (`CRC1` held
  CRC32s), GREEN with the rider. `rom-8k-xl-quick` (by 10 s now) and the
  disk's `t1-quick` (by 40 s) were RED on the build before the rider.
  The verdicts as before, on the images it rides (the plan's step 2):
  `rom-8k-unstable`, `rom-8k-settle`, `rom-8k-steady`,
  `rom-8k-unstable-basic`, `rom-8k-xlsteady`, `rom-16k-unstable`,
  `rom-32k-unstable`, the `rom-xegs` checks; on the boot disk
  `t1-unstable-os` (an 800's $E000 chip flaky in its font), `t1-unstable-basic`,
  `t1-unstable`, `t1-stable`.
- **Not checked:** a cartridge or a game gone by the second read (the
  simulator can't take one out mid-test); by the code, its slot keeps the
  first read's complement, so `UNSTABLE`.

### The OS read 16 times (the flow-first plan's Task 16)

Ruling R7 (Mike: "harden the redundant crc8 test ... and in the diag
later. for roms only maybe more passes"): where it fits (`build.py`'s
`PASSES`: the cartridge's bank 1, `diag-16k-02-system`, `diag-32k-xl-xe`'s
system part) test 1 reads the OS chips `STABN` (16) times, not twice; the
dead test's stage A does the same ([Stage A](#the-dead-test), "Sixteen
reads a chip"). BASIC and the game stay twice.

- **The passes** (`t_rom`, after the first read: `CRC1` kept as before):
  pass k (`STK`, TSCR+$2C, 1 to 15) waits `STWAIT`'s k x 2.3 ms (`hw.asm`),
  calls `osread` the second read's way (the cartridge: the CRC32s again;
  `C8RIDE`: the CRC-8 alone), and compares: the cartridge the 12 bytes of
  `OSCRC` with `CRC1` (an XL/XE's slot 8, the $E000 half, `osids`' own,
  the same in both), the rider each slot `osread` fills, `CRC1`+n with
  `CRC1`+n+1 (an XL/XE: the image and its $C000 half; its slot 8 isn't
  `osread`'s). The first pass that differs ends them, left for `crcid`
  (`RN_UNST`), so a chip found unstable costs one more pass, not fifteen;
  on a 400/800 that also leaves the other chips that pass's reads.
- **The images with no room** read the OS twice, as before: `diag-8k-02-rom`
  and its disk (15 bytes free), the boot disk's ROM piece (0). `twice_report`
  prints both lists; `PASSES` takes 35 bytes on the cartridge (998 -> 963
  free), 45 on the tapes (1,508 -> 1,463; 12,881 -> 12,836).
- **Times** (the simulator, test 1's page to its result line, a good
  machine, two reads / 16): the cartridge 21.8 / 26.2 s on a 400/800, 22.6
  / 29.6 s on an XL/XE with BASIC, 23.1 / 30.0 s on an XEGS;
  `diag-16k-02-system` 8.9 / 15.1 s and `diag-32k-xl-xe` 9.0 / 15.8 s on an
  XL/XE with BASIC (`.superpowers/results/task16/adhoc/t1time-1.txt`; this
  way reads Task 5's 20.7, 21.6, 22.0, 8.7 and 8.8 s about 0.2 s longer).
  The cartridge's 20 s of it are its count of its banks. The 32k+ tape's
  screen goes off for each pass's self-test window (`osread`'s `CHAIN`
  switch): fifteen short blinks in place of one.
- **The checks** (`carttest.py`): `t1-slow-d`, `-e`, `-f`, `-xl` (the
  cartridge; `--romflaky ...:@300`), `rom-16k-slow`, `-xl`,
  `rom-32k-slow` (the tapes): `UNSTABLE`, item 1. RED with two reads on
  the default seed: `t1-slow-d`, `-xl` and every tape's (test 1 said PASS);
  `t1-slow-e`, `-f` covers (two reads 0.3 s apart caught those).

### The skip (the cartridge's count)

Mike: "the cart check takes a lot of time so it should have a skip." The
cartridge's count of its banks (`selfchk`, 50 banks, about 11.5 s, since the
three-ways plan's Task 5; 35, about 8 s, from the ROM-loop task; 91, about 20 s, before) stops at
S, SELECT or a stick's left, either port (the three-ways plan's Task 3:
the skip's three ways; START or fire, on a stick in port 1 or 2, before).
The rest of this section is as it was built; Task 3's section, [The
suite's readers](#the-suites-readers-three-ways-the-three-ways-plans-task-3),
has the reads as they are now (`sk_keys`: bit 0 SELECT, bit 1 S, bit 2
left by `rdfn`, each while its chip answers).

- **Where:** `sk_show`, before each bank. `sk_keys` reads the three keys
  directly (interrupts are off): bit 0 START (CONSOL bit 0), bit 1 fire on
  stick 1 (TRIG0), bit 2 fire on stick 2 (TRIG1: USER-GUIDE's promise
  that a stick in port 1 or 2 is the console keys on every screen, ruling
  R29). Row 6, under the counter, says `START SKIPS THIS CHECK` (`S/SELECT/← SKIPS THIS CHECK` since Task 3; `selfchk`
  prints it once; `tr_show` clears row 6 for the ROM lines).
- **Fresh only, each key on its own** (ruling R28): a key seen up since
  the count began is armed (`SKUP`, a bit a key, cleared at the count's
  start); an armed key down skips. A key held from before the count, or
  stuck, never skips, and it keeps no other key from skipping: a stuck
  joystick button, common on a sick machine, leaves START working, and a
  stuck START leaves fire. (Task 5's first build armed both together:
  "both seen up"; a stuck fire then kept START from skipping.)
- **The skip** (`ss_sk`): sk_show's return is dropped, so `selfchk`
  returns from there with its carry (a bank checked so far failed: item
  6, the line FAILED). The bank count so far goes to `SKAT` (T3D+$1D,
  zero page, for the results page too) and `ROMHAVE` bit 0 (`RH_SK`) is
  set. Then it waits for the key that skipped (`SKDN`) to come up, only
  that one (ruling R30: another key held or stuck costs nothing),
  counted: 65,536 loops at most (`ss_w`), each a scan line or two (its
  66 cycles after a WSYNC spill into a second line where ANTIC's DMA
  takes enough of the first; the simulator has no DMA and counts one), so
  about 4 to 8 s at most on hardware; the result's own hold
  waits for a release anyway (report.asm's `HARMED`), so a key stuck down
  after the skip only ends the wait.
- **Shown:** the self-check's line says `DIAG CART  SKIPPED AT BANK n`
  (ruling R24: the line's own label; n the banks checked), on test 1's
  page and on the results page.
- **Not a pass:** `tresult` gives test 1 `partial` (yellow, the notice;
  the start-up chirp before the signals' Task 13) for `RH_SK` as for
  `RH_NJ` and `RH_NT`, and `final` does too on
  the cartridge (ruling R26), unless something failed.
- **Its word is SKIPPED** (ruling R38; Mike: 'say "skipped"'):
  `common.asm`'s `putpass` (the cartridge only, `.ifdef ROM`) prints the
  word for a test with nothing failed: `PASS`, or `SKIPPED` for test 1
  with `RH_SK` set. `tline` (`TEST 1 SKIPPED`), the menu's line and the
  results page's (`1 ROMS  SKIPPED`) all call it, so the three agree. A
  failed item still says FAIL. `RAM NOT TESTED` (`RH_NT`) keeps its PASS
  on yellow: the CRC32s all ran. Bank 2 has the menu and no `t_rom.asm`,
  so `common.asm` gives it `ROMHAVE`'s address itself, and `build.py`
  stops the build if the two banks' labels differ. The word isn't spoken
  and isn't on the serial console: the suite has no word player and no
  console (both are the dead test's). 14 bytes in each of banks 1 and 2
  (with `mr_t`'s 11, below, they have 436 and 410 free).
- **The checks** (`carttest.py`): `t1-skip` (START in the count: the
  line, the bank n against the counter's last look, the count stopped,
  yellow and never the charge, the result still up 3 s after the press,
  the results page's line, `TEST 1 SKIPPED` and never `TEST 1 PASS`),
  `t1-skip-menu` (the same run: `1 ROMS  SKIPPED` on the menu and on the
  results page, never PASS there, line 0 still PASS),
  `t1-skip-held` (START down from inside the
  OS's two reads, before the count: no skip, SELF-CHECK OK, green),
  `t1-skip-fire` (fire held from the RAM summary on: the same),
  `t1-skip-key` (a keyboard key in the count: no skip),
  `t1-skip-firestuck` (fire held from the summary, START in the count:
  the skip, its line within 3 s, so no wait for fire),
  `t1-skip-startstuck` (START held from before the count, fire in it:
  the skip) and `t1-skip-fire2` (fire on stick 2: the skip). A broken
  build that arms the keys together fails `t1-skip-firestuck` and
  `t1-skip-startstuck`.

### The ROM list

`src/common/roms.txt` is every ROM the programs name, a line each: its
CRC32, its kind (`atari`, a production ROM: a pass; `repl`, a
replacement: named, never a pass), where it fits (`800`, `fp`, `xl`,
`basic`, `game`), its name in the dead test's ROM phase and its name in
test 1. Atari's production OS ROMs (the 400/800's four sets and the FP
chip, the XL/XE's eight), BASIC A-C, the XE Game System's built-in game
(Missile Command, `game`: see [The XEGS's game](#the-xegss-game)), and
the replacements: 3 for the 400/800 and the top 16 for the XL/XE. No
prototypes (Mike: "skip prototypes").
`tools/mkromid.py` makes every table from it, run by hand with the ROM
dumps (`//nas/share/ATARI800/_sysroms`, each file named by its
CRC32); its outputs are committed, so the build never needs the dumps:

| Output | What |
|---|---|
| `src/common/romtab.asm` | test 1's and stage A's CRC32 tables and names; the replacements' name numbers from `ROM_REPL` (inverse, no `REV`; item 3, never item 5); the game's table (`tab_game`), name and number, the last one, only where `ROMGAME` is defined |
| `src/deadtest/romcrc8.asm` | v0.15's no-RAM chip phase (`rphase`, no longer built): the Atari chips' CRC-8s in its byte order. No image assembles it now (0.16 took it out of the show bank, for room) |
| `src/deadtest/crc32tab.asm` | stage A's CRC32 table |
| `src/deadtest/romidsym.asm` | the 8 Mbit's ROM phase: its lines' numbers (`RT_<T>_*`), the floating bus's CRC-8s, the 400/800 candidate counts, the machine test's counts (equates only) |
| `src/deadtest/romid.asm` | its CRC-8 tables (p1, p2), each candidate's CRC-8s per region and the machine test's two lists (`rm_8_*`, `rm_x_*`: $F000-$F7FF of each 400/800 $F000 chip and of each XL/XE image), each table under its own `RID_NEED_<label>` guard (stage A's banks take p1, `rid_t1`, for its CRC-8: FX7) |
| `src/deadtest/romtext.txt` | its screen lines (`mkdtext.py`'s format) |

`python tools/mkromid.py --check` checks the list against the dumps
(every CRC32 there; the XEGS's 32K chip is the game, BASIC rev C and OS
rev 4 in that order, each in the list; the FP chip in every Atari set; the XL/XE candidates
told apart by $C000's (p1, p2) alone, the 400/800 chips by their own
across all three sockets; no candidate taken for a floating or blank
region; the machine test's two lists share no pair, and none is a
floating or blank 2K's; no prototype) and that the committed files are up to date. Its
`line()` and `chipline()` make every ROM-phase line, and `deadtest.py`'s
checks use them too. `NOXLREPL` leaves the 16 XL/XE replacements out of a
romtab: the 8K ROM tape (`diag-8k-02-rom`, and its disk) and the boot
disk's ROM piece, which have no room for them; there an XL/XE
replacement shows `UNKNOWN` (still not a pass).

### The XEGS's game

The XE Game System has one 32K ROM (C101687, CRC32 D50260D1), not an OS
chip and a BASIC chip. Its layout, as `mkromid.py --check` reads it from
the dump:

| In the chip | What | CRC32 | The CPU sees it at |
|---|---|---|---|
| $0000-$1FFF | Missile Command | BDCA01FB | $A000-$BFFF, PORTB bit 6 = 0 (and BASIC out) |
| $2000-$3FFF | BASIC rev C | 7D684184 | $A000-$BFFF, PORTB bit 1 = 0 |
| $4000-$7FFF | OS rev 4 | 1EAF4002 | $C000-$FFFF (the self-test at $5000-$57FF with bit 7 = 0) |

At $A000-$BFFF the first that applies is read: a cartridge, BASIC (bit 1
= 0), the game (bit 6 = 0), RAM. So the game needs bit 6 = 0 and bit 1 =
1, and no cartridge. The sources (the Altirra Hardware Reference Manual,
2.6 and appendix F; MAME's `xegs_state::portb_cb`) are in
[atari-rom-sockets.md](design/atari-rom-sockets.md).

Test 1 reads it where `ROMGAME` is defined (`t_rom.asm` defines it unless
`NOXLREPL` is: the same builds that have room for the replacements'
names). `gameread`, after BASIC:

- **It looks only where it can tell.** An XL/XE, with RAM at $A000-$BFFF
  (`RAMK` of 48 or more, `GAMEK`: the RAM the program found, not RAMTOP,
  which is $A0 with BASIC in), and on a tape no cartridge in the slot
  (TRIG3: it covers the game). An XEGS has 64K, so a 16K 600XL has no
  game; and its $A000 is an empty bus, which need not read the same
  twice. Not looked for: no line at all.
- **The compare, as `slotrom` reads.** ANTIC's DMA off; the 8K's last 16
  bytes ($BFF0-$BFFF, `GAMETAIL`) with BASIC and the game out (the RAM),
  then eight looks with the game in, each at another point of its scan
  line. A game ROM only if every look differs from the RAM. (The last
  16, a cartridge's tail: Missile Command's first 2K is all $00, as RAM
  nothing has written to can be. A write can't tell a ROM.)
- **A ROM:** the screen back on, the 8K's CRC32, looked up in
  `tab_game`: the line `GAME` (romline's slot 4) and, unknown, item 7.
- **No ROM:** no line, but under the XEGS's own OS (rev 4) `GAME NONE`:
  a rev 4 chip in another XL/XE, not a fault (the test can't tell that
  machine from an XEGS whose chip gives no game).

On the cartridge the reader runs in low RAM as BASIC's does (`xg_src` at
`BWAT`, with a copy of `crcpg` behind it, copied by `xgcopy`: 136 bytes
of the 192 below `BWTOP`), the cartridge off meanwhile.

| Program | The game |
|---|---|
| the cartridge | read |
| `diag-16k-02-system`, `diag-32k-xl-xe` | read (not with a cartridge in the slot: it covers the game) |
| `diag-8k-02-rom` (tape and disk), the boot disk's ROM piece | not read: no room (19 and 153 bytes free; it takes about 200, and the XL/XE replacements' names with it: `ROMGAME` needs them, for the name numbers) |

In those last two the zero-page results keep their old places (`OSID`,
`ROMHAVE`): with `ROMGAME` the game's CRC32 follows BASIC's, so that
romline's slots stay 4 bytes apart, and the name numbers move up.

BASIC (`basread`): a cartridge if one is in, else an XL/XE's built-in
ROM. The OS boots a tape (START held) or a disk with a cartridge in, and
enters the booted program (JSR load+6) before it would start the
cartridge (OS rev B's cold start, $F1E1-$F20F, and its boot loader,
$F301-$F37B), so the programs see a BASIC cartridge at $A000. They find
one as the OS does: on a 400/800 no RAM at $A000 (RAMTOP) and $BFFC zero
(an empty bus reads $BF there); on an XL/XE TRIG3 = 1. The diag
cartridge has the slot, so on a 400/800 it reports none.

## The reporter and the keys

`src/common/report.asm` turns results into border colours and beeps. The
tone table (`tt_frq`, `tt_col`, `tt_len`, `tt_gap`; lengths and gaps in
units of 256 scan lines, 16.3 ms, timed by `delay`; made from
`src/common/signals.txt`: [The signals file](#the-signals-file)) holds
every sound:
the long and short tones of a code and its closer (`T_END`: 220 Hz, 74
units, 1.2 s, twice a long tone), the charge (G4 C5 E5 G5) for a pass,
the per-bank pass beep (`T_GBEEP`: G5, 780 Hz, 12 units, with a green
flash), "impending doom" (C4 C4 F#3) before a fail, with 86 units (1.4
s) of quiet after it, the ROM test's lower pair (`RPSYS`), and the
notice (`RPNOTE`: `T_N1`-`T_N3`, C5 at 523 Hz for 37, 12 and 37 units,
then 12, 12 and 86 of quiet; its flash is yellow itself, and `tone`
keeps the yellow through its quiet too, where every other kind's goes
black: the kinds from `SG_TT_HOLD` on, the file's quiet column. So the
notice is steady yellow even where the border isn't held, `QUIET` 0, as
on the RAM summary: the design's row 7, ruling R73. Only an image whose
table has those kinds assembles the check, 4 bytes; the others' `tone`
is byte for byte as before). The signals'
Task 13 set those lengths (v0.16: the closer 37 units, doom's quiet
25, the pass beep a long tone at 440 Hz) and added the notice.

**The codes** (the signals' Task 16a; the design's G5, G6, G13 and rows
4, 20 and 26-31, as `signals.txt` says them): `report` plays the doom,
then each fault as an item of its own: `[the marker,] where, gs, what,
gs, the closer, gs`. Each part is a run (`run`, through `NCALL RET3`:
kind X's tone `RNUM` times, in fours, 0.6 s after each fourth with more
to come, then the suite's 1.4 s; `SG_SU_G3L` and `SG_SU_GSL`, the scan
lines of quiet beyond the note's own 0.2 s, come from the file's `g3` and
`gs`; `RNUM`'s bit 7: no quiet after, for `pass`'s beeps, which are in
fours too). An item a bad bit: the RAM's bank n long and bit d d+1
short (row 20); in the system tests (`RPSYS`) test 1's each failed item
(bank 1: the marker, two long, the item's number short, row 30) and the
final's each bad bank (bank 8: its number long, no short, row 31); the
chips as a ninth bank (row 26-29). At most four items a round
(`RITEM`): then the round's pause, and the next round plays the same
four (the screen has the rest). Row 30's where is two, not row 25's
one: test 1's items (1 the OS reads differently twice, 2 BASIC, 3 an OS
ROM unknown, 4 the character set, ...) aren't the OS chip's parts (1
$C000, 2 $D800, 3 $E000, 4 $F000), so the design's shared shape would
say two things (its note on rows 25 and 30). The reporter's own bytes
(`vars.asm`): `RET3`, `RNUM`, `RWHAT` (the item's what: 0 none),
`RITEM`, in BADMASK's entries 10-14, which no bank uses (tape 2 copies
its `EVER`, 0 there, over them before a code). The marker's kinds,
`T_MK1` (two, `RPMARK`), follow the notice's in the table (the kinds
are numbered in order, so `RPMARK` brings `RPNOTE`'s too), and `tone`
blacks their quiet: the kinds that hold their colour run from
`SG_TT_HOLD` to before `SG_TT_HOLDE`.
Three ways an image takes, which `build.py`'s `codes_report` prints:
the items (above); `RPDOOM`, a system program whose report no code can
reach (no test 1, and no final with the RAM's results: `XFINAL` or no
`RAM8`), the doom alone, the codes' own code not assembled (the
cartridge's bank 2 and test 2's bank, the boot disk's MENU, INPUT,
PORTS, SOUND and VIDEO, the 8K and 16K tapes without test 1); and
`V16CODES`, an image or piece with no room (`diag-8k-02-rom`,
`diag-8k-memtest`, the boot disk's RAM8, whose only code since the
three-ways plan's Task 7 is its own bad load's: 17 bytes free, the new
codes take 112; its summary, SUM8, and test 1's result, CONSOLE, play
the new ones, and the ROM piece is `RPDOOM`), v0.16's code byte for byte (a bank's
bits one item, counts straight, 0.8 s between groups, no marker, every
item a round, the pass beeps straight). The boot disk's RESULTS has
the room (464 bytes free after them), so it plays the new codes: on
the boot disk test 1's own result (ROM) plays v0.16's code and the
final (RESULTS) the new one (`carttest.py`'s `rep-t1-final-disk`; and
`rep-final-banks-disk` for row 31; `sig_items_v16codes` gives a
V16CODES piece's notes from the file: `V16CODES_ALTS`, the three code
alternates taken). The
alternates take v0.16's back a row at a time: `grouping.v16` a RAM
bank's bits one item (`rp_grp`) and no four a round (the gaps and the
fours are data: `gs` 1.0 s, `g3` 0.2 s); `chipcodes.v16` no marker,
GTIA ANTIC's one short, test 1's items one item; `final.v16` the
final's banks one item (one long, each bank's number short). Each way's
code is assembled only where a bank plays it (`RPGR_R`, `RPGR_S`:
`rp_grp`; `RPITEM`: an item a bit): with `grouping.v16` the 8K RAM
tape's banks are all `rp_grp`'s, and it has no room for both.
`pass`,
`report` (a fail), `cartend` (a cartridge in the way) and `partial` (the
final result when nothing failed but not every test ran:
`system/common.asm`) all end in `hold`, which waits, for as long as it
takes, on `inputs`. "Not complete" is one signal in one place, the macro
`NOTICE` (`defs.asm`): the controls armed, the border steady yellow and
the notice; `partial` and stage 2's `notdone` (bank 4 `NOT CHECKED`,
R66) each play it, then keep their own wait (`notdone` its `AUTON`
rounds, `partial` its loop). `RPNOTE` is set where an image has either
(`partial`: `system/common.asm`'s `HASPART`; `notdone`: stage 2's
`RAMPIA`); a one-load image's parts play stage 1's table. An image with
no room (`build.py`'s `NONOTE`: `diag-8k-03-input`) keeps v0.16's
start-up chirp there, and the build prints which (`note_report`, which
also stops the build if such a result has no notice in its table). The
start-up chirp itself (`boot.asm`) says only "alive". `hold` waits on
`inputs`:

| Bit | Inputs | Does |
|---|---|---|
| 0 | START, any other key, a joystick button | go on: `CONTVEC`; none set (the end of a tape): the tones again |
| 1 | SELECT or T | the tones again (`HSEL`) |
| 2 | OPTION or F | full-screen flashes on and off (`scrtoggle`; only with a working display) |
| 3 | R | re-test: `RETESTV`, where one is set |

A press only counts after all the inputs were seen released (`HARMED`), so
a stuck key never fires; a tap of START during a tone is latched
(`SLATCH`). `RETESTV` is set only where there is no menu: the RAM tapes'
summaries, the end of every tape without a menu (`trestart` runs its
tests again) and the memory test's summary. `ENDING` marks the end of a
program (2: the final results, the charge twice). `QUIET`: once the
picture is confirmed and the text is up, the border stays steady and a
code plays once.

One result goes on by itself: the RAM summary where the ROM test follows
(the cartridge and the 32k+ image: stage 2's `GOMENU`). Stage 2 sets
`AUTON` to 3; `pass` and `report` (`RPAUTO`, the shared library) count a
round at each pause and, at the third, jump to `CONTVEC` as a press would.
`waitrel` clears `AUTON`, so any press stops the count: T and OPTION then
leave it waiting. The 8k and 16k RAM tapes never set it.

**The joystick** (`joyc`, `src/common/report.asm`, in every build) stands
in for the console keys on every screen: fire = START, down = SELECT, up =
OPTION, in port 1 or 2 (left and right are the paddles' triggers). It
reports only presses since the last look (`JPREV`), so a stuck stick counts
once and never blocks `waitrel`; each place that polls it primes it first
with one call. `inputs` (every result, `waitrel`, the memory test's stop
check) ORs it into its bits, so the reporter takes down and up as SELECT
and OPTION too, and `rpkey` keeps a press it doesn't act on (one seen
after a tone) in `SLATCH` for the next pause: a stick's press is only seen
once. The menu, `yesno`, `gans` (test 7), the "hello"'s answer and the
keyboard and console key tests call `joyc` directly. `inputs` now uses Y,
so the memory test's clock look (`clkpoll`, from inside the march) saves X
and Y.
(This paragraph is v0.16's raw readers, `inputs`, `joyc` and
`diag-8k-memtest`'s `FIREONLY`: every program reads by `rdfn` now, [The
suite's readers](#the-suites-readers-three-ways-the-three-ways-plans-task-3),
and their source went with the three-ways plan's Task 8, fix round 1.)

**The short check** (v0.16's `src/common/stuck.asm`, gone since the
three-ways plan's Task 8 with the last image that had it: the held inputs
are sampled after the chips' probes, `insamp.asm`, which plays the same
shots; kept here for the sound's description): a joystick
line in port 1 or 2 already active at power-on was stuck (a switch shorts
its line to ground).
It gave a signal, not an alarm: three shots, each a pure-tone beep
falling from 1.9 kHz to 250 Hz with COLBK bright orange ($28), then a gap,
quiet and near black ($A0 in both AUDC1 and COLBK). Each shot and its gap
is one count of Y ($10-$7F the beep, AUDF1 = Y; $80-$FF the gap), a step
every S scan lines: S is 16, 12, then 8, so the shots get quicker and the
two gaps differ (0.13 s, 0.1 s); about half a second in all. Registers
only: no RAM has been tested yet, so the step lives in the stack pointer
(nothing is pushed until low RAM passes and `lr_pass` sets S). It is 62
bytes. The cartridge never ran it at its start: its inputs are read
only after their chips answer (`inboot`, below), which then plays the
same shots; nor, since the flow-first plan's Task 19, a tape or disk that
read by `INOK` (`inset`, the same sample), nor the boot disk's boot sectors.

### The input status (`INSTAT`; the three-ways plan's Task 2b)

Mike, 2026-12-19: "The dead test needs to hand off to the diag suite the
input status and the diag able to ignore bad inputs"; "joy 1 could be worn
out ... reading joy 2 seems like a good compromise"; "disk and cassette
could employ a similar test at the beginning of each tape and the start of
the disk version".

- **The byte.** `INSTAT`, one byte in the page above low RAM, at `INSTATO`
  ($CE, `src/common/hw.asm`: the one equate both sides use). The suite's
  is `BSS+INSTATO` (`vars.asm`: `AIABAD`'s entry 14, which no bank uses, as
  `PIABAD` is its 15); the dead test's is `$0800+INSTATO` (`framemac.asm`):
  bank 1's page, stage A's work page, past its work bytes ($42F) and below
  its RAM code ($500; `ramcode.asm`'s `WORKSPAN` lines keep it clear). The
  cartridge's BSS is $0800, so they are the same byte (`vars.asm` stops the
  build otherwise): proved RAM, ruling F5.

  | Bit | Group | |
  |---|---|---|
  | 0 | the keyboard | trusted |
  | 1 | the console keys (not fire: ruling FR-2) | trusted |
  | 2 | stick 1 (PORTA bits 0-3) | trusted |
  | 3 | stick 2 (PORTA bits 4-7) | trusted |
  | 4-7 | the same four | held at a sample |

  A group is trusted where its chip's probe passed and nothing of it was
  held; held where one was; neither where its chip did not answer.
- **The dead test fills it** each round in `s2_hd` (`spkbank2.asm`, SPKBK2:
  stage A's sample of the held inputs, bank 1 proved), with `R_STUCK`: the
  sticks after `P_PIAF` (not in a bad-PIA round), each port by itself
  (`STK_STICK2`, `R_STUCK` bit 4: row 13 says `HELD: ... STK2`); the
  keyboard by stage A's own POKEY finding and `P_POKEYQ` (C5); the console
  keys and fire after `P_GTIA`. The hand-over (`main.asm`'s `handover`, in
  four banks) writes nothing: every bank that goes on is entered after
  `s2_hd` in its round, and a chip lost since fails the suite's own probe.
  Each input is looked at 256 times (ruling T2b-1: down at any look is
  held): the sticks 100 cycles apart (14 ms), a key, START and fire back
  to back (about 1.5 ms each; fire 1.9 ms, its two reads): a round is 19 ms longer. SPKBK2 has 1,882
  bytes free (1,978 before).
- **The cartridge's suite starts from it.** `boot.asm` (`ROM`) carries the
  byte over its clear of BSS in Y; `inboot` (`chipchk.asm`) ANDs it with
  its own three probes: a group is trusted only if the dead test trusted it
  and its chip answers now, so the suite never reads one the dead test found
  bad or held, though it has been let go since. A group the dead test found
  held keeps its held bit while its chip answers, and the sample still
  looks at it, never to trust it again; let go since or not it is told
  (ruling T2b-2): the warning plays for any held bit, and `held`
  (`tape1/held.asm`, the RAM test's row 21) names it from `INSTAT`: `KEY`
  (bit 4), `STK1` and `STK2` (bits 6, 7), and for the console's group
  (bit 5) with none of its keys seen down `CONSOLE` (the cartridge alone;
  `START/FIRE` before the fix wave, when the dead test sampled those two) (`3w-handoff-key`, `-con`, `-stick1`, `-stick2` ask the
  row). The row's longest is 38 of its 40 columns (`HELD: SELECT OPTION
  FIRE KEY STK1 STK2`, `3w-start-32k-allheld`: all three console keys down
  is `P_GTIA` failing, so none of them is read or named). The dead test's
  own row 13 says `STK1` and `STK2` too since the three-ways plan's Task 4 (`STICK` and `STICK2` before). R at the RAM test's results (`again`, `tape1/main.asm`,
  which clears BSS but the system tests' bytes) keeps the byte on the
  cartridge: a group dropped at the first start stays dropped until the
  machine is switched off and on. Back from the long memory test
  (`backcart`'s mark at $07FE) the page is gone, the long test's image
  having lain over it: since the three-ways plan's Task 6 the loader
  (`ldmem`) leaves the byte in low RAM first (`INSTKP`, $07FD, `hw.asm`),
  the long test's start test trusts only the groups in it, and the boot
  starts from it (`LDY INSTKP`; `LDY #$0F`, none held, before).
- **A tape's and a disk's start test** (`inset`, `src/common/inset.asm`):
  the same three probes, then the same sample: the keyboard by `P_POKEYQ`
  and `P_TIMER2` (C5; before this the keyboard was trusted because POKEY
  had loaded the image, which proves its serial port only), the console
  keys by `P_GTIA`, the sticks by `PIABAD` (`piachk`). Run at each image's
  boot (`boot.asm`: the boot disk's RAM pieces', RAM8's too since the
  three-ways plan's Task 7; the menu's piece ran it for an 8K machine
  before); the boot disk's pieces carry the byte in their shared page
  ($0800). Not, at this task, in the images with no room (`NOINOK`:
  `diag-8k-01-ram` and its part 2, `-02-rom`, `-03-input`, `-04-ports`,
  `-06-video`, `diag-8k-memtest`, their disk-set copies): the three-ways
  plan's Task 8 made that room, each in parts, and every image runs it now
  (Task 6 made the cartridge's long memory test's, Task 7 the boot disk's
  RAM8's and ROM piece's).
- **The sample** (`insamp.asm`, shared by `inboot` and `inset`), two
  steps over one look (`ib_look`: the groups down now, by `INOK`'s bits).
  **The wait** (ruling T2b-3): until every input looked at is up, at most
  123 looks 256 scan lines apart (2.0 s; with no ANTIC each line is also 80
  counted cycles, 1.4 s; `ib_ln`): the dead test's go-on press, still down
  0.86 s after the hand-over, is let go in it (`3w-handoff-lean-key`,
  `-con`: held 1.0 s, its group trusted; `si-t4-key`, `si-noantic-start`);
  a good machine waits for nothing. **The 32 looks** (ruling T2b-1), 64
  lines apart (0.13 s; no ANTIC 0.09 s), always: a group with an input down
  at ANY of them is held. A stuck input is down after the wait; a contact
  that makes and breaks (a worn stick) ends the wait at a look where it is
  open and is down again in the 32. (Before: held only if down at every one
  of the 123 looks, so a worn contact open at one was missed.) In:
  `INSTAT`, and `INOK`'s bits 0-3 the groups to look at. Out: `INSTAT` less
  the groups seen down, their held bits set, and `INOK` from it (bit 0 the
  keyboard, 1 the console keys, 2 either stick; the names of the keys seen
  down in the 32 looks in bits 3-7). The warning plays for any held bit.
- **The readers.** `joyc` (`report.asm`, every prompt's stick) reads the
  sticks while `INOK` bit 2 is set, and each port only while its own
  `INSTAT` bit is: a held or worn stick is dropped alone, the other still
  answers. `held` (the RAM test's row 21) says `STK1` or `STK2` by the
  port's held bit. The long memory test's R (`mtagain`) clears BSS $40-$CD, keeping
  `INSTAT` and `PIABAD`.
- **Rooms** (bytes free, before -> after): the cartridge's bank 0 96 -> 54
  before its font (40 after it, 92 before: `held`'s names), bank 1 541
  -> 525, bank 2 1,146 -> 1,130, test 2's 612 -> 482 (`inboot`, the
  sample), test 7's 2,209 -> 2,193; SPKBK2 1,978 -> 1,882. A tape or disk
  image with the start test takes about 240 bytes more (`P_TIMER2` most of
  it; `diag-16k-02-system` 566 -> 326 free), which is one page more in each
  (`diag-8k-05-sound`, the 16k tapes, `diag-32k-xl-xe`, `diag-controls`,
  the disk set's 16K sound disk: a tape record, about 5 s of tape; the boot
  disk's RAM16, MENU and MEM pieces 2 sectors each, 496 of its 720 in use);
  a piece without it 16 (`joyc`).
- **Checks** (`tools/controls.py`'s `status`): `3w-handoff-key`, `-con`,
  `-stick1`, `-stick2` (the group held as the dead test samples it and let
  go at 8 s, before the hand-over: at the suite's RAM summary its way does
  nothing, another's plays the tones, the other stick's for a stick;
  `INSTAT` and `INOK` as handed); `3w-start-<image>` and `-gtiaout` for
  each image with the start test (stick 1 held, or GTIA out: `INSTAT` $4B
  or $0D, `INOK` $07 or $05); `3w-worn-stick1-held` in each format (stick
  1 worn, `--joybounce 1:4`: the period whose contact is open at the old
  first look in all three, measured; `INSTAT` $4B by the any-look rule);
  `3w-start-16kmem-retest` (R at the long test's end keeps the status: a
  mutant clearing through $CE fails it); `3w-handoff-again`, `-memback`;
  `3w-worn-stick1` (stick 2's way with stick 1 worn: green with the
  readers' tasks, as `3w-held-stick1` and `-stick2`).
  The mutant, `inboot` without its `AND INSTAT`: the four `3w-handoff-*`
  fail.

### On to the suite with any chip out (the three-ways plan's Task 2c)

Mike, 2026-12-19: "Hopefully we can go to diag suite with any of the chips
out except bank 1 ram of course." With bank 1 proved the 8 Mbit's dead test
reaches the suite with POKEY, GTIA, the PIA or ANTIC out, and with any two
of them (the fault scout's six pairs); with bank 1 not proved it loops
(R31). Each case's way on was already built; one thing in the suite was not
(ANTIC out on a random bus, below):

| Out | The way on (bank, reader; since the three-ways plan's Task 4: SPACE, START, a stick's right) | The suite |
|---|---|---|
| POKEY | START (after `P_GTIA`), a stick's right (after `P_PIAF`), in the speaker's round's code (SPKBK's `sq_kb`, ruling F14-2); never by itself (F14) | tests 2, 5 `NOT TESTED (POKEY)`; 6 runs and fails |
| GTIA | SPACE or a stick's right (the show bank's `tick`, the speaker's `spk_k`); none: on after the third play (SPKBK2's `s2_dr`, F6) | test 3 `NOT TESTED (GTIA)` |
| the PIA | SPACE or START in the bad-PIA round (NOPIABK, SPKNPBK: R52's hand-over) | test 4 `NOT TESTED (PIA)`, test 5's triggers |
| ANTIC | any, as ever (no picture: words on POKEY and the speaker) | no menu (`DISPOK` 0, `trun`): its tests in order, test 7 `NOT TESTED (NO PICTURE)` |
| POKEY, GTIA | a stick's right (`sq_kb`) | 2, 5 (POKEY), 3 (GTIA) |
| POKEY, the PIA | START (SPKNPBK's `sq_kb`) | 2, 5 (POKEY), 4 (PIA) |
| GTIA, the PIA | SPACE (NOPIABK); none: NOPIABK's third play (F6) | 3 (GTIA), 4 (PIA) |
| ANTIC and one | the other chip's row above | that chip's, in order, 7 (NO PICTURE) |

`DISPOK` is ANTIC's (VCOUNT sweeps, a screen block passes its march:
`display.asm`'s `dprereq`), so with GTIA out (no picture on the TV) the
suite still draws its menu and waits on it, unseen.

**ANTIC out on a random bus** (a 400/800's or a 130XE's; the review's I1,
fix round 1). `dprereq`'s sweep (VCOUNT under 10 and up to 100 or more)
took the floating bus for ANTIC's lines: `DISPOK` 1, so the suite drew its
menu, unseen, and ran test 7 with no picture (`3w-out-antic-gtia` and
`-antic-pia` on c7b545d: `MRUN` $69 and $77 at 420 s, test 7's $40 in
both; their XL3 twins, whose $FF bus fails the sweep, $29 and $37). Now
`chipchk` (test 2's bank, after the RAM test, before the summary and
`trun`) clears `DISPOK` when its ANTIC check fails with a top of 160 or
more: no frame has one (PAL's 155, 156 at its blip, 159 with bits 0-4 of
VCOUNT's reads stuck high; bits 5-7 stuck high already fail the sweep),
only the bus. Then no menu, the tests in order and test 7 `NOT TESTED (NO
PICTURE)`, as on the XL/XE. (Not in `dprereq`: it is in every system
bank and image, and only the cartridge runs with ANTIC out, the OS's VBI
being ANTIC's NMI.) Test 2's bank 482 -> 471 bytes free; bank 0's stub's
pointer to `inboot`, which follows `chipchk`, moved; every tape and disk
byte-identical. `cyclestest.py cyc-vcount-top-code` (chipchk's loop, its
place in the page kept) and `deadtest.py --static` pass.

- **Checks** (`tools/controls.py`'s `outs`, in `deadtest.py`): `3w-out-<chip>`
  and `3w-out-<chip>-<chip>`, ANTIC, POKEY, GTIA and the PIA alone and every
  pair, each on the 400/800's random bus (`--emptyread noise`) and XL3's $FF
  one (`-xl`): from 4 s, every 8 s, the ways the chips out leave are pressed
  in turn for 1 s each (SPACE, Y 2 s on, START, stick 1 right). The judge
  (`_suite`): the hand-over, then with a picture the suite's menu with each
  test whose part is out `NOT TESTED (PART)` on it (`NTMENU`: `putnr`'s
  line); with ANTIC out (no screen to read) BSS $E0-$F0 at 420 s: test 2
  over (`TEST` 3 or more: tests 3-6 wait on inputs these presses don't all
  give until the suite's readers take the three ways, Task 3; measured on
  c7b545d, every ANTIC set gets there, `antic` and `antic-pokey` stay in
  test 3, the others reach the results) and no test whose chip is out run
  (`MRUN`'s bits, `NTRUN`: POKEY 2 and 5, GTIA 3, the PIA 4, ANTIC 7).
  `3w-out-<chip>-noram` (one chip, `--ram 0`): no hand-over in 150 s. 24
  checks (12 before: no ANTIC, the results page).
- **RED/GREEN.** On c7b545d every one passes (the ways above predate the
  task); the mutants: POKEY out's way removed (`sq_kb` straight to the next
  position) fails `3w-out-pokey`, `-pokey-pia-xl` (no hand-over); the
  suite's `ntpart` saying every part can run fails `3w-out-gtia`, `-pia-xl`
  (no `NOT TESTED` line on the menu). Fix round 1: the ANTIC sets' judge
  above fails `3w-out-antic-gtia` and `-antic-pia` on c7b545d (test 7 ran)
  and passes with `chipchk`'s `DISPOK`; `ntpart` off then fails
  `3w-out-antic-pokey` and `-antic-gtia` (a test whose chip is out ran).

### The suite's readers: three ways (the three-ways plan's Task 3)

Spec: `docs/superpowers/specs/2026-12-19-three-ways-design.md` (its one
table). Every INOK image (`INOKS`) reads its prompts through one routine,
`report.asm`'s `rdfn`; NOINOK images (the 8K tapes; until Tasks 6 and 7
the cartridge's memory test and the boot disk's RAM8 and ROM pieces) kept
v0.16's `inputs` and `joyc`, byte for byte, until the plan's Task 8 (every
image reads by `rdfn` since; that source went with Task 8's fix round).

- **`rdfn`** (X: the prompt's kind, `defs.asm`'s `KD_*`; A: the functions,
  Z set none). Bit 0: START, right, the kind's first key (go on, yes, the
  test again, run, check); bit 1: SELECT, down, its second (tones, no, menu
  down); bit 2: OPTION, up, its third (flash, menu up); bit 3: SELECT, left,
  its fourth (skip; SELECT is the skip's console key too and no prompt has
  both). The console keys while `INOK` bit 1, the keyboard (held now,
  KBCODE less SHIFT/CONTROL) while bit 0, the sticks while bit 2 and each
  port by its `INSTAT` bit (2, 3): either stick. Keys and console keys count
  while held; a direction as a new press (`JPREV`, now in A's bits: a held
  or stuck one counts once). Fire and every other key act on nothing.
  Kinds (`rf_k0`-`rf_k3`, $FF none): `KD_GO` SPACE T F S (a result that
  goes on, the skips, test 5's check, the memory test's stop), `KD_END` R T
  F (an end: no `CONTVEC`; `inputs` picks it, so START and right re-test
  there, C3), `KD_YN` Y N, `KD_RUN` SPACE X (the menu, test 3), `KD_NONE`
  (test 2's end, `waitrel`). `waitrel` waits for rdfn's console keys and
  sticks and any key at all (8 s at most since ruling FW-1; the 2 s release wait before the start sample, T2b-3, stays: [the fix
  wave](#the-one-bench-pass-and-the-final-reviews-fix-wave-the-three-ways-plans-task-9b-and-after)). 48 bytes of tables, about 16 of code more
  than `inputs` and `joyc`.
- **The callers.** `hold` (bit 0 go on, or at an end the test again; bit 1
  tones; bit 2 flash; bit 3 nothing), `rpkey`, `arm` through `inputs`;
  `yesno`, `gans`, `hl_ans` (`KD_YN`); the menu (`KD_RUN`, `and #7`, its
  digits as before); `skipchk` and `skip2` (`KD_GO`'s bit 3, and POKEY's
  latch for an S tapped where nothing looks); `sk_keys` (test 1's count:
  SELECT, S and left each on its own, R28/R29: left by rdfn with the
  console keys off for the call); test 2 `KD_NONE` bit 0; test 3 `KD_RUN`
  with `INOK` bit 1 off for the call (its console keys under test), bit 0
  go on, bit 3 skip, NOIN on keys and sticks (`tnoin #5`); tests 4 and 5's
  live end SPACE (KBCODE $21) or START inline; test 5's question `KD_GO`
  bits 0 (check) and 3 (skip); the memory test's `tick` `KD_GO` bit 0 with
  X kept (its callers count in it) and its key latch SPACE only, `rwait`
  START and right by two immediates it writes before its loop (no RAM of its
  own read: its rows).
- **A short tap** (rulings T2-4, T3-1): the menu waits for release before
  it draws, not after, and no prime after a `waitrel` (waitrel's rdfn has
  primed the sticks: a prime after drawing ate a stick's tap as the prompt
  showed); `yesno` no longer waits at all (its callers wait before they
  print); the console speaker's tone runs in seven 0.1 s slices with a look
  between, the "hello"'s pause in four looks; a fault's first red second is
  `hold` where it was `WAITMS 1000`. `delay` (every tone, gap and WAITMS)
  calls rdfn with `KD_NONE` (0: X is 0 there and rdfn keeps it) every 256
  lines once STACKOK, ORed into `SLATCH`: the console keys' and the sticks'
  bits are every prompt's, so a tap anywhere in a code is taken at the next
  look (about 2 lines more per 256: +0.8% on every suite tone and gap,
  inside the checks' 2 frames); its old START-only latch every 8 lines is
  gone. A key: POKEY's latch (IRQEN bit 6), cleared and turned on by `arm`
  (a result: else a key latched before it, test 1's count's S or a SPACE
  tapped in a test, read as held for good and the result never armed:
  fix round 2's C1, `3w-latch-skip-s`, `-space-t1`), by `waitrel` after
  every press taken, and by `yesno` and the menu as they start; a result's
  pause not yet armed (something was down) calls `arm` again at each look,
  so a key latched while something was down goes too (re-review 2's I1:
  START held as the result armed, T tapped; `3w-latch-held-t`; it took the
  old not-armed lines' place, 9 bytes fewer); rdfn reads a key held now or
  latched since (`bit IRQST`: V, bit 6) with the prompt's own keys (test 2
  puts its $80, BREAK's, back after its waitrel). Readers that don't go
  through SLATCH OR it in (test 2's end, the memory test's tick): a right
  that delay took in a click or a tone counts there too, and the memory
  test's tick clears SLATCH while it isn't armed (re-review 2's M1: a
  START held through a pass's tone kept the stop from ever arming).
- **NOT TESTED's part** (`ntpart`): a group the dead test found held (INSTAT
  bits 4, 5) and let go since is dropped but its chip answered: tests 2, 5
  (POKEY) and 3 (GTIA) run (before: `NOT TESTED (POKEY)` with POKEY there).
- **Room**: bank 0's RAM test strings (`s_hram`, `s_skip`, `s_testing`) moved
  after its font (bank 0: 26 bytes before the font, 1 after it). The boot
  disk's RESULTS piece runs no test (the final alone): `tend`, `tendnr`,
  `tskip`, `tresult` left out there (`RESPC`).
- **Checks of the fix round**: `3w-held-stick1`/`-stick2` hold a stick's RIGHT
  and press the other stick's RIGHT (read with no gate the held one's right
  is in every look: the other's never a new press); noalias taps are 0.2 s
  (a key's alias to the tones replays after its release, inside the 0.5 s);
  `3w-nopicture-S4-<way>-<chip>` (the cartridge: ANTIC out key, con, s1;
  GTIA out key, s1; that way alone takes test 1's result on, no menu) and
  `3w-nopicture-S7v-<way>-<chip>` (diag-8k-05-sound: that way alone
  answers test 6's four voice questions; with ANTIC out the purple border);
  `3w-midcode-key`/`-s1` (a tap 2.5 s into the 32k+ tape's RAM fault code,
  inside the doom's last note or its quiet: the summary gone 3 s on);
  `_nopic`'s "results reached" is TEST 8 or MMODE 0 (with no picture the
  menu comes only after the results).
- **The hint rows**: `defs.asm`'s `AR_UP`-`AR_RT` (the font's arrows,
  $5C-$5F; bank 0's ROM font has them at SFONTX, $40-$43: tape1's and
  stage 2's `ARB`); results row 22 go on (or back to the menu), row 23
  tones and flash; a tape's end row 21 what next, 22 the re-test, 23 tones
  and flash (`tsend`: the tests' lines above, `tlist.asm`'s `NTT`).
- **GTIA out is no picture** (ruling T2c-1): `dprereq`'s `DISPOK` needs
  `INSTAT` bit 1 or 5 (GTIA's console port answered); `ntpart` names test 7's
  part GTIA then; `chipchk` with no picture calls GTIA bad by its port
  (the collisions can't be asked). The checks' walks can't run with GTIA
  out (no text): `controls.py`'s `DARK` leaves those variants out, and
  `3w-out-gtia` (tapes, disks, the cartridge) and the dead test's
  GTIA-after-hand-over checks judge by a peek (`_nopic`: TEST 8, every
  present part's test run, none of an out part's).
- **Checks**: one generated `3w-S*` check per prompt, RED on 1c7ed9d and
  GREEN after; `3w-both` (SPACE and down together at test 1's result: the
  menu, no tones). The judge's noalias window for a hand-over starts at its
  first press (the cartridge's own hand-over came before every suite
  prompt) and S16's own screen-off (`DARKS`) is no press's.

### The dead test's readers: three ways (the three-ways plan's Task 4)

The same table as the suite's, for the 8 Mbit's dead test: go on
SPACE/START/right; the code again (with bank 1 not proved the next round,
ruling T15-1) T/SELECT/down; the screen off while held F/OPTION/up; either
stick; no other input (not any key, not fire, not left). Not yet: the
standalone (Task 6: its image is byte for byte the same, md5 09129fe4).
(A ROM-phase turn's readers: [Task 5's](#the-turns-readers-three-ways-the-three-ways-plans-task-5).)

- **The functions' lines** (`framemac.asm`): one byte in port A's own form,
  0 down, both sticks' bits: 3 and 7 go on, 1 and 5 the code again, 0 and 4
  the screen off. `KFN` gives X the key's function (SKSTAT bit 2, then
  KBCODE less SHIFT and CONTROL: 1 SPACE, 2 T, 3 F; EOR, no CMP: C and V
  kept), `INLINES` the byte in A and X: port A (PACTL bit 2 for the read),
  ORed with `R_STKM` where bank 1 is proved (C clear: the caller's `TSX`,
  `CPX #1`), ANDed with the key's lines (`fnk,x`) and, where the console's
  port answers (V), the console keys' (`fnc`, by CONSOL's value). The
  tables are `FNTABS`, 20 bytes a bank. No RAM, no stack: A, X, C and V. The
  readers take a function from its two bits, whichever way pulled them
  down: `show.asm`'s `tick` (each frame, after `P_POKEYQ` and `P_PIAF`, V
  the kernel's row-21 `P_GTIA`) and `spkbank.asm`'s `spk_k` (each look, C
  the keyboard's probes, V `P_GTIA`). Go on is looked at first, so SPACE
  and down together go on (`3w-both`). Y bit 7 is go on's lines seen up
  since (RAMOK alone sets it), bit 6 the fresh bit of the other two.
- **`R_STKM`** (`$0400+$430`, bank 1's page; `ramcode.asm`'s `R_3W`): the
  sticks' lines not read, written each round by `s2_hd` with `R_STUCK`:
  $44 (left: no function, and the paddles' triggers' line), with $0F a held
  stick 1, $F0 a held stick 2. Each port by itself: a worn or held stick 1
  leaves stick 2 every way (`3w-held-stick1`, `3w-worn-stick1`).
- **The sample's second look** (ruling T2c-2: a tap during the dead test
  must not cost the group for the session). `s2_hd`'s sample is a look;
  with an input down it keeps the look's findings in the page (`R_STUCK`,
  `R_STKM`'s byte for `INSTAT`; `R_PLAYS` says which look), waits a counted
  1.1 s and looks again: held is down at both, a group trusted where it
  answered and was up at either, the PIA failing at either a bad-PIA round.
  A good machine with nothing down has one look, no time added; a round
  with a held input is 1.12 s longer (`deadtest.py`'s `T_LOOK2`). The
  ruling sketched "at the round-start sample and at `s2_hd`'s": nothing
  carries a finding across the RAM test between the two (no register: stage
  B takes them all; no RAM; the PIA's bits are its store), so both looks
  are `s2_hd`'s. `3w-tap-key`, `-con`, `-stick1`, `-stick2`: a 0.5 s tap
  at 4.5 s, on the first look, is no held input (RED on 7ffadf3: `INSTAT`
  $1E, $2D, $4B, $87). `main.asm`'s `rd_in` (the warning) looks at both
  sticks now (stick 2's nibble ANDed over stick 1's).
- **The speaker's beeps' looks** (`spkbank.asm`'s `LOOK`, in `SPKTONE` and
  `spk_sil`; ruling T2-4: a 0.5 s tap must be taken, and a closer is 1.2 s,
  a pause longer). Once a period and once a half unit of quiet: CONSOL,
  port A and SKSTAT, each ORed with its mask (`R_LC`, `R_LS`, `R_LK`,
  `$0831`-`$0833`), must read $FF, else the beep is cut short for `spk_k`'s
  look, which asks every chip again and reads which (so the look decides
  nothing: `static_inputs` checks its way is to `spk_nd` or `sq_qy` alone).
  Of the keys only SPACE, T and F cut a beep (KBCODE, after SKSTAT's look
  finds a key down): no unmapped input acts on a beep (`3w-D6-other-key`).
  `spk_k` writes the masks at each look with bank 1 proved: a trusted
  group's lines let through ($F8, `R_STKM`, $FB), $FF for a group whose
  chip didn't answer or one held, and $FF for all while a line is down (a
  held OPTION, its screen off, would cut every beep). Only with Y bit 7
  set (bank 1 proved: the masks are this round's); port A through PACTL bit
  2, on before the beep and off after it (`PAON`, `PAOFF`: the same gate).
  The look takes 43 cycles of a period's low half (31 in SPKNPBK, no port
  A; 17 before, START and stick 1's fire alone), counted in the pitch
  (`SPK_KEY`); a quiet's half unit is 26 cycles longer (0.18%). At the
  code's first look (position 0) a go-on input down goes on without Y bit 7:
  the round's sample, 20 ms before the first beep, found it up
  (`3w-D6-on-*-early`). With bank 1 not proved there is no look (nowhere
  for the masks): T, SELECT or down is read between beeps, as before.
- **Words.** A key without SHIFT stops a word as before (C7); only SPACE
  then goes on (`spdone`: KBCODE, the key C7's look took). START and a
  stick's right act between a phrase's words, on POKEY (`spk_n`, straight
  to the hand-over) and on the speaker's pass (`spkbank2.asm`'s `sw_s`, by
  the show bank's `spk_n` with `SN_GO`: SPKBK2 has no hand-over, R52),
  with spkf's flag (PACTL bit 1: go on's lines let go since the round
  began) and bank 1 proved. NOPIABK's phrases as before (no flag, F5).
- **The next round's door** (`s2_dr`): a stick's right is a way in every
  round (not the speaker's round's last resort alone: `spk_loop`'s
  `R_ROMBAD` bit 6 mark is gone), with the PIA good and a stick not held.
  So F1 (on by itself after the one play) needs the keyboard, the console
  and both sticks gone; with a key and START held and the PIA good the
  round comes again until a stick's right (as the speaker's round did).
  Row 22's `NO KEYS: IT GOES ON BY ITSELF` asks the same three
  (`frame.asm`'s `fr_ko`).
- **Rows 22 and 23** (`text.txt`'s `K3`, NOPIABK's `K3NP`: no stick). A
  variant `A+B` is a two-row fragment (`mkdtext.py`: `$42,L(A),$42,L(B)`,
  8-aligned): the kernel sets no row after row 22 and ANTIC reads on, so
  one row 23 (`T/SELECT/↓=TONES  F/OPTION/↑=FLASH`) serves every row 22
  (`SPACE/START/→=GO ON`, `NO RAM`, `NO GO (BANK 1)`, `NO KEYS: IT GOES ON
  BY ITSELF`). The arrows are the suite's font's four after the dead
  bank's 64 characters (`main.asm`: `sfont.bin`'s $5C-$5F at FONTAT+$200,
  screen codes $40-$43, as bank 0's `ARB`): no room taken before the font.
  The rows name only the ways read now (ruling T4-2: C18's per-group rows,
  with the stick a third way): `frame.asm`'s `fr_ko` counts the groups in X
  (the keyboard unless a key was held, `R_STUCK`; the console keys by V; a
  stick unless both are held, `R_STKM` $FF) and takes the set's fragment
  from `fr_ql`/`fr_qh` (`show.asm`'s `fq_*`, hand-made: two rows, or a row
  and a blank one, some starting inside a line): all three as above; the
  console out `SPACE/→=GO ON  T/↓=TONES  F/↑=FLASH`; the keyboard out
  `START/→=GO ON` over `SELECT/↓=TONES  OPTION/↑=FLASH`; no stick
  `SPACE/START=GO ON` over `T/SELECT=TONES  F/OPTION=FLASH` (NOPIABK's
  full set); one group left one row (`SPACE=GO ON  T=TONES  F=FLASH`,
  `START=GO ON  SELECT=TONES  OPTION=FLASH`, `→=GO ON  ↓=TONES
  ↑=FLASH`); none `NO KEYS: IT GOES ON BY ITSELF`. With bank 1 not proved
  `NO RAM` or `NO GO (BANK 1)` over row 23 by V. Twelve lines (`text.txt`'s
  `K3`, a point after the variant: no fragment of its own), five of them
  after the bank's font (`build.py`'s `K3TAIL`, `build/dtextshow2.asm`: 224
  bytes free there). `in-nogtia-keys-row-xl`, `np-nogtia-keys-row-xl` and
  `in-stuck-start`, `-key`, `-stick`, `-fire` pin the rows (each fails on a
  fixed legend). The results page's rows are the same rule (ruling T4-5):
  with bank 1 proved SPKBK2's `s2_spk`, on the way to the speaker's bank,
  writes them into the page from their pieces (`krs`, `krp`: each name with
  its group, a function's `=GO ON` over its last `/`), by the groups read
  (`KR_G`: a stick by `R_STKM`, the console keys by `P_GTIA` and
  `R_STUCK`, the keyboard by C5 and `R_STUCK`); a bank move, the console
  bank at its 2K floor (2,201 free now), whose `pgdl1` points at the page's
  own rows; `pg-row-nogtia`, `pg-row-key-held`. The bad-PIA round's page
  and a page in bank 2 or 3 (bank 1 not proved: nothing goes on) keep
  `KEYPICK`'s pick of the speaker's banks' ROM lines (`SPK3`). Mike rules
  the wording (Task 10).
- **The results page's rows 22 and 23** (this task's first build; since
  its fix round, ruling T4-5 above, only the bad-PIA round's page and a
  page with bank 1 not proved) are the speaker's banks' own
  lines, in ROM after their font at one address in SPKBK and SPKNPBK
  (`framemac.asm`'s `SPK3`, $BE20: five lines; a row can start inside the
  last, `START/→=GO ON`, and the blank row is its tail): the page's display
  list (`PGDL`) points ANTIC at them, `KEYPICK`'s pair's low bytes patched
  in (`pg_k`). A data move out of the console bank, which was at its 2K
  floor (2,016 -> 2,191 free), and the bad-PIA round's page names no stick.
- **Rooms** (bytes free before the font; the floors): show bank 479
  (659; 300), SPKBK 1,041 (1,522; 1K = 1,024: `spk_nd` and `sq_kb` sit
  between the tone blocks, in the 72 bytes of NOPs a page of two leaves:
  ruling T4-4, a layout move), NOPIABK 1,732 (1,624; 1K), SPKNPBK
  1,532 (1,927), SPKBK2 1,312 (1,882), DEADBK 1,028 (1,035; 1K), the
  console bank 2,201 (2,016; 2K). The turn, plain, stage A and speech banks
  are the same to their fonts' ends. No floor crossed: `spk_nd` and
  `sq_kb` moved byte for byte into SPKBK's NOP gaps (a layout move), and
  the results page's rows are written by new code in SPKBK2.
- **Checks** (`controls.py`): the generated `3w-D1`..`D6`, `D9` (D9's
  prompt is the results page's `=GO ON` row while the code plays: its
  turns, `plain.asm`'s `pl_o`, read nothing until Task 5; D1 and D9 are in
  `MOVES`: their screen goes off for the words by itself; the bad-PIA
  variants of D4, D5 and D1's tones are not made: that round speaks no
  phrase and plays no code); `dead()`: `3w-lost-pia` (the PIA out from 10
  s, in the pass's hold, on the random bus: no hand-over before SPACE at 13
  s, then the suite's RAM summary stays 5 s, `INOK` $03), `3w-lost-gtia`
  (a stick's right goes on), `3w-both`, `3w-tap-*`, `3w-D6-key-untrusted`
  (timer 2 dead: SPACE is no press, START goes on). Mutants, each FAIL:
  `spk_k`'s keyboard without `P_POKEYQ` and `P_TIMER2`
  (`3w-D6-key-untrusted`), Y bit 7 without RAMOK (`3w-D3-noalias`),
  `tick`'s sticks without `P_PIAF` (`3w-lost-pia`), the suite's `rdfn`
  reading the sticks with the PIA lost (`3w-lost-pia`; dropping `INOK`
  bit 2's test alone changes nothing: `INSTAT`'s two bits, ANDed with the
  boot's probe, drop the sticks first). `--static`: `PIA_SITES` W10
  (`INLINES`, `PAON`/`PAOFF`, the looks between words), `static_inputs`
  (KBCODE needs K; the looks by their patterns), `static_speaker` and
  `static_show_stores` (the masks' reads and stores), `static_spkbk2`.

### The turns' readers: three ways (the three-ways plan's Task 5)

A ROM-phase turn (the lines one at a time: with no RAM, after a bad-PIA
round, with POKEY out) takes the same table on both of its screens: go on
SPACE/START/right, with bank 1 proved only (R31); the next round
(`RIDEND`) T/SELECT/down; the screen off while held F/OPTION/up; either
stick; no other input. Before: on the kernel show any key, START or fire
went on and only SELECT/OPTION/stick 1 did the other two; the plain show
read SELECT and OPTION alone and never went on; with POKEY out it read
nothing.

- **One group at a time** (`lineshow.asm`'s `WAYS3` and `FNACT`): the
  console keys, then the keyboard, then the sticks, each read once, after
  its chip's probe at that look, as one byte in `INLINES`'s form (`fnc` by
  CONSOL's value; `fnk` by `KFN`'s X; port A, ORed with `R_STKM` where
  bank 1 is proved), and each acting by `FNACT`: go on only with S 0 (else
  its two bits count as up), the next round, or V set for the screen off
  (the caller writes DMACTL once, after the third group). Why not
  `INLINES`: here the PIA may be bad (the turns follow a bad-PIA round
  too), and every probe takes A and X, so three answers and the key can't
  be carried to one merge with no RAM; a group that acts where it is read
  needs none (V alone crosses the groups). The price: two functions
  pressed at once on two groups go by the group's order, not go on first
  (`tick`'s rule holds inside a group). With bank 1 proved a group held at
  the round's start is not read (`R_STUCK`, `R_STKM`).
- **The kernel show's reader is in a bank of its own** (`RIDKB`,
  `romid/rkeys.asm`; `build.py`'s `RIDKEYS`, after the console bank): the
  XL/XE display banks are at their floor (634 bytes), and the three ways'
  reader with its rows is more than the old one. `rdisp` (20 bytes) waits
  for row 23's last scan line (`WAITROW 24`: the row's text and font are
  the display bank's), then XBANK with A = the turn's number, Y its own
  (r, bit 6 the fresh bit, bit 7 the hold) and V GTIA's answer from the
  frame's row 21. The bank has a copy of the reader for each turn
  (`TKEYS`, 421 bytes; a compare chain picks it, as the go bank's): the
  copy is the bank to go back to, since no register is left for it. It
  comes back with Y `RK_T` ($3F: on to `rd_t`, the clock's look) or
  `RK_PL` ($7F: `P_POKEYQ` failed, the plain show) and A the turn's Y:
  line 63 of a turn, which none has (`rid_lines` stops at 63), because a
  read bank's A is whatever its last read left, so only Y can tell this
  way in from the others. ANTIC meanwhile reads its jump back to the top
  from the same bytes at the same place (`dtop` at `DTOPAT`); the reader
  is back in under ten scan lines. The fresh bit is as before: set on a
  frame with none of the acting lines down (with bank 1 not proved the
  go-on inputs don't count), so a press acts only when new.
- **The plain show looks in a loop** (`romid/plain.asm`): `PSTURN` (0.38
  s), then `WAYS3` with its own probes: `P_POKEYQ` and `P_TIMER2` first
  (C5: no heartbeat there), their verdict in C across `P_GTIA` and the
  console keys (`P_TIMER2`'s SBC takes V); then `P_PIAF` and port A. The
  look is 518 bytes, so not 12 copies but one: the count is Y's bits 4-7
  (`PSNEXT`; a plain bank's lines are under 16, `PLAINLINES`), and it
  starts as the entry's Y: 0 for the line (four turns, to 4), 8 for
  the hold (bit 7: eight turns, to the carry). A press acts as read
  (nothing is kept across a look); a look every 0.38 s sees a 0.5 s tap.
  The old rule, a plain bank writes nothing to the PIA, gave way to the
  standard probe (the plan's Step 3: Mike's list). A look costs 1.5 ms
  with POKEY's timer running; on an XL/XE with POKEY out 8 ms
  (`P_TIMER2`'s 256 tries on a bus that reads $FF): 0.1 s a turn; a
  400/800's bus fails `P_POKEYQ` at its first read: 2 ms a turn.
- **POKEY out** (`pl_o`): with bank 1 proved the same looks (F14-2: START
  or right goes on, SELECT/down, OPTION/up; the keyboard stays unread: C5
  fails on an empty bus at each look); with it not proved no look at all:
  the counted turns and the notice (ruling T4-8).
- **The rows.** A turn's kernel screen names the ways read now (ruling
  T4-2), by `frame.asm`'s row 21: `P_GTIA` (V), then `P_PIAF` (its answer
  in C), then, bank 1 proved, the groups as the show bank counts them
  (`fr_ql`), or, not proved, `NO RAM` / `NO GO (BANK 1)` over the next
  round's and the screen off's ways (`fr_nl`: six fragments, with or
  without the console keys and the sticks; `turn.asm`'s `fq_*`). The
  lines are text.txt's K3 (`TURNLINES` before the font: NORAM's six bytes
  right before BLANK, whose blanks are its row's rest; K and GO with
  blanks after them for the rows that start inside; `TURNTAIL`, five,
  after the font: no room taken). The old `KEYS` lines (KEY, START, KEYNP,
  NONE, NORAM, B1) are gone from text.txt.
- **The plain show's rows** (ruling T5-2: only the ways read, as the
  kernel's). ANTIC runs a plain line's list by itself, and its jump back
  must return to that line's own list, so nothing can be shared between
  lines or picked a frame: every line has a list for each set of ways
  (`PLAINSETS`, 18; 19 bytes: the title, the line, a blank row, the set's
  two rows, the jump back; the rows sit under the line, since twelve
  blank rows down to rows 22 and 23 would be 216 bytes a line more). The
  set is picked once, at the bank's entry (`pl_in` to `pl_set`), by the
  look's own probes and rules, their answers in Y's bits 4-6 (free there):
  the keyboard (`P_POKEYQ`, `P_TIMER2`), the console keys (`P_GTIA`), a
  stick (`P_PIAF`), each not with its group held at the round's start,
  and 8 with bank 1 proved; `plset` and `pll`/`plh` give the list. Sets
  0-7 (bank 1 not proved) are `NO GO (BANK 1)` over the next round's and
  screen off's ways (no go-on way named; the plain show says NO GO (BANK
  1) with no RAM anywhere too: it reads no store), 8-15 the kernel's
  eight; 16 the notice (POKEY out, bank 1 not proved: nothing read); 17
  `POKEY OUT: START/→=GO ON` over `SELECT/↓=TONES  OPTION/↑=FLASH` (POKEY
  out, bank 1 proved, the console keys and a stick read: V carries "POKEY
  out" over the pick; with one of those two out as well the set is the
  K-less one of 8-15, without the words POKEY OUT). A chip that fails
  between the pick and a look is not read at that look; its ways stay
  named until the next entry (twice a turn). A line is 40 + 18 x 19 + 36
  bytes, 418: 11 to a bank (`PLAINLINES`), the turns' lines one after
  another, so a turn's lines run across two to four banks and its display
  bank counts up to the right one (`rs_pl`: `RIDPB`, `RIDPOFF`, a loop of
  SBC `PLN`). 21 plain banks (7 before): ruling T5-2 reckoned about 8
  more; with the bank's code (1.5K) beside the lists it is 14.
- **Room** (bytes free before the font): the XL/XE display banks 634 (as
  before), OD8 2,547, OE0 and OF0 1,349, ANT 3,040, GTI 2,819, POK 2,032,
  PIA 2,365; the reader's bank 6,247 of 7,936; each plain bank 168 (five
  of its rows' lines sit after its font). Fifteen banks more in all: test
  1's self-check counts 50 (35), about 3.5 s longer; 46 banks free (61).
- **Times.** A turn's kernel timeline is BASE's to 0.01 s (`rid-hold`'s
  bank log against 5b3d99a's, 152 bank changes: the hold 14.66-17.69 s on
  both). The checks `rid-hold`, `ridx-hold`, `rid-hold-option` and
  `rid-select` fail on both builds alike (their time pins are older than
  Task PO's words: 9b's).
- **Checks** (`controls.py`): `D7` and `D8` (no RAM: the kernel show; the
  plain one, VCOUNT stuck), `D7g` and `D8g` (bank 1 proved: `--nopia`, the
  bad-PIA round's turns, so no stick), `D9t` (POKEY out on an XL/XE, the
  turns after the code: no keyboard). A turn's screen goes off for its
  words by itself, so its effects are the ones only a press brings:
  `restart` (the first dead bank entered within 1 s), `offnow` (DMACTL 0
  within 0.45 s) and the hand-over, the press 0.3 s after the line shows;
  a noalias check there fails on a round too. `dead()`: `3w-D7-nogo`,
  `3w-D8-nogo` (SPACE, START and both rights with no RAM: the console
  bank, the go-on's routing, is not entered), `3w-D6n-*` (ruling T4-8:
  the speaker's round with bank 1 not proved, each way of the code again
  and of the screen off held 1.5 s, the go-on's inputs nothing). Mutants:
  `WAYS3` reading port A without `P_PIAF`: `3w-D7g-on-key`,
  `3w-D7g-tones-con`, `3w-D8g-on-con`, `3w-D8g-noalias`,
  `3w-D8g-flash-key` FAIL, and `--static` twice (`P_PIAF`'s banks; port A
  read with no P); `FNACT` without its RAMOK: `3w-D7-nogo`, `3w-D8-nogo`.
  `--static`: `PIA_SITES` (`WAYS3`'s `P_PIAF` and its W10; a plain bank's pick's), `static_inputs`
  (V carried to the reader's bank: each display bank reaches `rdisp` with
  V known, and set only with G; a plain look forgets its facts at each
  counted turn; each `WAYS3` reads CONSOL, PORTA, SKSTAT and KBCODE once:
  the old rule, no `GOON` after a CONSOL or PORTA read, went with the old
  reader). `deadtest.py`'s own: the turns' rows (`turnkeys(K3NORAM)`,
  `K3B1`), `outcycle()`'s notice (`PLAINGO` with the RAM good),
  `pk-out-start` and `pk-late-pass-xl` (START in a POKEY-out turn goes on
  now), `pk-late-pass*`'s row; `pl-rows-*` (the plain show's rows: no RAM,
  GTIA out, the PIA out, a key held with it, POKEY out with the RAM good
  and with none: each the set's two rows and none of the ways not read;
  each FAILs on the build with one pair for every line); `in-bounce-select`
  (`--conbounce SELECT:9:50:UP`: the phase whose tenth CONSOL read of a
  frame, the reader's one, is down: the round again by 9.2 s; a reader
  with I1's fault, a second read to tell which and on when neither, hands
  over there: the check and `--static` FAIL, a mutant).

### The long memory test and the standalone: three ways (the three-ways plan's Task 6)

**The cartridge's long memory test** (`tape2/main.asm` with `CART`,
`build.py`'s `build_car`) is built without `NOINOK` now: `tick` and
`rwait` stop it by SPACE (POKEY's latch, `tk_pq` asking POKEY each
frame), START or a stick's right (`rdfn`'s `KD_GO`; `rwait`'s masks),
each by `INOK`, and its summary is the reporter's `hold` with `rdfn`
(SPACE/START/right back to the menu, T/SELECT/down the tones,
F/OPTION/up the flashes), as the boot disk's `MEM` piece has had them
since Task 3: the source was ready, only the room was missing. Its image
is 35 pages (31 before: `inset`, `insamp`, `rdfn`, and its 1K-aligned
font moving up 1K), two banks from `CARMEMBK` (31 pages to a bank,
`CARDATAPG`), so `DEADBK` and every bank after are one further on, each
by its label (`ldmem` copies `MEMPG` pages across banks as before; test
1's self-check starts at `DEADBK` and counts the same 50 banks: the long
test's image has its own sum, `boot.asm`'s `ck_go`, every byte from
$0800 to `IMGEND` less the sum's two, all 35 pages as `ldmem` copied
them from both banks, each time line 9 is run; a miss is `LOADERR`'s
code. `mkcar.py` writes it, `patch_boot`). 45 banks free.

Its start test (`inset`) trusts a group only if the suite that loaded it
did (`INSTKP`, above: `tya / and INSTKP / tay`, `CART` without `DISK`),
so a key or stick the dead test found held or bad is not read in the
long test, and the PIA's trust is the suite's `P_PIAF`'s (no `PIACHK`
here). A group found held before is not told again there (its held bit
is not carried in: the suite told it). The stop line: `s_stopping` is as
long as `s_stop` with its three ways (it left `AFTER PASS` twice on the
row in every `INOKS` build since Task 3). It still comes up only at the
pass's next step (`step`), up to a march later.

**The reporter's `pass`** (`report.asm`, every `INOKS` image, 5 bytes):
T, SELECT or down taken in the 2 s after the charge (its first `hold`)
plays the charge again at once (`lda HSEL / bne pass`). Before, nothing
read `HSEL` until `pa_hold`'s 5 s were over: the tones came 5 s late,
and with `QUIET` (the long memory test's summary: the picture confirmed)
in silence. The boot disk's VIDEO piece has 4 bytes left with it (9).

**The 8K standalone** (`show.asm`'s `tick` with `STANDALONE`): on a
fault T/SELECT/down plays the code again and F/OPTION/up turns the
screen off while held, by `framemac.asm`'s `KFN` and `FNTABS` (the
cartridge's lines; go on's are never looked at: there is no suite), each
on a fresh press (Y bit 6: a SELECT held restarted the code every frame
before; the code's own restart, `sd_f`, every 7.3 s, keeps the bit, so
a screen off held stays off through it: `3w-D10-flash-<way>-held`, 20 s
across two restarts). Its gates, each frame: `P_GTIA` for the console
keys (its answer in V), `P_POKEYQ` with IRQEN as it is for the keyboard
(no `P_TIMER2`, C5's second half: its 90 bytes don't fit the 30 free,
and it clears IRQEN and AUDCTL and restarts the timers, which are the
tune's running count, timer 4's; the cartridge's kernel shows have the
heartbeat in its place, no room for that either. An XL/XE's $FF bus
passes `P_POKEYQ` but reads SKSTAT with no key down), and for the sticks PACTL read back $3C with bit 2 set
(bits 1-5) and port A three times alike. Not `P_PIAF`: 170 bytes of the
image's 8K, and its bad way leaves DDRB, the standalone's bank 2 mask,
at the probe's value, which the cartridge answers by running the round
in NOPIABK. A bus reading $FF or the address's high byte fails the $3C;
a varying one passes about once in 2^21 frames. `ANYKEY` (any key, START
or fire, read with no chip asked and acting on nothing) is gone; a pass
reads nothing, as before. Row 22 on a fault is `T/SELECT/↓=TONES
F/OPTION/↑=FLASH` (`text.txt`'s `KEYS`; it said `ANY KEY=GO ON`): one
line whatever answers, not ruling T4-2's line a set of ways (six lines,
240 bytes: no room). The room: the arrows' 32 bytes after its font
(screen codes $40, $41, as the cartridge's banks), the tune's six tables
(84 bytes) moved after the start-up screen there, v0.15's `NEEDRAM` line
out; 30 bytes free before the font, 9 after. Its md5 pin
(`STD_MASKED`, `static_standalone_masked`) is re-based on purpose, the
reason in its comment.

**Checked** (`controls.py`): `3w-S16-*` and `3w-S5.cart9-*` (the
cartridge's long test and its summary: each way of each function,
`-noalias`; S16's effect is `stop`: `STOPREQ`, BSS + $E2, peeked at the
run's end in the page of the copy that runs then, `sim.py --bssb`, 1
after a stop's press and 0 after the noalias presses: the row's text
comes a march late, so by it a wrong stop was never seen and a press
inside a march failed falsely; with it `3w-S16.8kmem-noalias` FAILs, the
8k tape's any key: Task 7's), `3w-D10-*` (the standalone, on a fault: bank 2's D5 stuck;
its code plays round after round by itself, so the code again is told by
the doom's first note started in the code's middle, effect `top`),
`3w-handoff-memback` and `-memback-stick1` (stick 1 held at the dead
test's sample is still dropped on the menu after the long test: INSTAT
$4B), `3w-handoff-memin-stick1` (and not trusted in the long test: its
INSTAT $0B). `--static`: `PIA_SITES` has the standalone's `TK_L` and
`TK_PA` (W10). Mutants: the standalone's `tick` without `P_GTIA`
(`3w-D10-noalias-gtiaout`, `3w-D10-flash-key-gtiaout` FAIL), without the
PIA's read-back (`3w-D10-noalias-piaout`), without `P_POKEYQ`
(`3w-D10-noalias-pokeyout`), each the md5 pin too; the long test's
`inset` without `INSTKP` (`3w-handoff-memin-stick1`).
`judge`'s `off` no longer counts the dead test's own hand-over against a
suite prompt of the cartridge's image (it failed every flash check
there; none had been run).

### The boot disk: three ways in every piece (the three-ways plan's Task 7)

Up to here two pieces read raw (`NOINOK`: RAM8, 0 bytes free, and ROM, 65
of the 173 `INOK`'s reads take), and the page-7 loader's retry had no
stick way (0 bytes free in its longest copy). So a key, START or SELECT
held from switch-on, or GTIA out on a 400/800 (its bus reads the console
keys down), stopped the disk for good at test 1's result (the flow-first
plan's Task 19's review, I1): the ROM piece's `waitrel` never saw them
up. Room by moving code, no tested code shaved:

- **Test 1's result is the CONSOLE piece's** (Task 19's costed option
  (a)). The ROM piece (`T1OUT`) runs the test and leaves its page up; its
  `tend`/`tendnr` set `MRUN` and load CONSOLE with `XREQ` 10 (`XT1RES`;
  `tpiece`'s tenth entry). CONSOLE (`T1RES`) comes to `tendnr` from its
  `warm` (TEST 1, `TIDX` and `MRUN` as the ROM piece left them in the
  results page) and does the rest: `tnextv`, the menu's line, `tresult`
  with test 1's branch (`ROMHAVE`'s bits, `partial`), `tline`'s `NOT
  JUDGED`, the codes for test 1's items (it is no longer `RPDOOM`). It has
  `ROMHAVE` and the `RH_*` bits by hand (`common.asm`, under `T1RES`):
  `build.py`'s `t1_same` stops the build if they differ from the ROM
  piece's (`T1RESULT`). The ROM piece has no result's code at all
  (`tresult`, `tshow`, `tline`, `partial`, their strings; `NOPASS`:
  `report.asm`'s `pass`; `RPDOOM`: its report is only its own sum's
  fault, so no code's code and no `run`; `redraw` is `scr_on`), reads by
  `INOK`, and with 695 bytes free takes what it lacked: `NOSPKERR`,
  `NOCRUMB`, `NOPBCHK` and `V16CODES` are gone (its chain to CONSOLE
  happens by itself now, so its port B write needed the check: the
  `pb-safe-disk-*` window reaches it). `NOXLREPL` stays: RESULTS shows
  the same name numbers and has no room for the names.
  One load more in every run of test 1: ROM (34 sectors), CONSOLE (34),
  then MENU (32); `LOADING...` under test 1's page, about 3.7 s at the
  simulator's 0.11 s a sector. Test 1's own result plays the new codes
  now (the marker, two long, the item), as the final's always did.
- **RAM8 is two pieces.** `tape1/main.asm` with `DISK` and no `ONE16` is
  `R8TEST`: the boot with `inset` (the start test, where RAM16's is: the
  menu's piece no longer runs it for an 8K machine), the RAM test, with
  `skipchk` by `rdfn` (S, SELECT, left), and `ownram`, which looks for the
  skip after each page too (the 8K machine's bank test is over within a
  second of its screen: a tap after the text was never taken); then
  `tosum` draws the RAM test's screen again (`ownram` saved its pages in
  the screen block) and loads piece 13, SUM8 (the same source with `SUM8`): `r8sum`
  checks its own sum (`dsum`), goes straight to `ramhand` after a skip
  (`SKIPRAM`), else shows `results` (rows 22-23 as stage 2's summary: the
  three ways) and plays `pass` or `report` by `hold`, then `ramhand` to
  the menu's piece. Everything it shows is in the results page ($0800);
  `R8TOP` is `R8TEST`'s `TSTART` (`build.py`, from its labels) for the
  `OWN RAM` line. The pages SUM8 lies in are tested by `ownram` before it
  loads; a fault there fails its sum (`LOADERR`: one long and the
  closer), as one in RAM8's own code always did. `R8TEST` has no `pass`
  (`NOPASS`) and no `dfetch` (only the sound piece fetches, and "hello"
  needs 16K), keeps `V16CODES` (only its own bad load's code is left to
  it) and has the loader's port B check now: 17 bytes free in the release
  build, with the long test's way back (`BACKMK`: the mark at $07FE,
  which only RAM16 is ever loaded with) left out too. SUM8 plays the
  new codes.
- **The loader's retry** (`dload.asm`'s `dl_in`): SPACE, START, a stick's
  right; fire and the other keys do nothing. Page 7 got its room from the
  OS's control block: `dchain` puts the piece's first sector and page
  straight into `DAUX1` and `DBUFLO` and the loader steps them there
  (SIOV changes only `DSTATS`), so page 7's own copies and their four
  stores a sector are gone (28 bytes). START and right count as a new
  press (`dl_fup`), SPACE while held. Each way is gated by a mask ORed
  into its read, all ones a way never down: `DLOKK` (the key's code, $21
  or $FF), `DLOKC` (CONSOL: $FE or $FF), `DLOKS` (PORTA: bits 3 and 7
  clear for a trusted port's right), and `DLANY` (`INSTAT`'s four trusted
  bits: 0, no way left), four bytes of low RAM (`vars.asm`: $03C0-$03C3,
  the OS's printer buffer, which nothing here uses) that the start test
  makes from `INSTAT` once (`insamp.asm`, `DISK`: RAM8's, RAM16's and
  MEM's boot). Not the results page, where the commit's first build had
  them: MEM loads at $0800, over that page, from its second sector on,
  while the menu's loader still reads the masks (fix round 1's I1: a disk
  error in 70 of MEM's 72 sectors had no way; `3w-S17.diskerrmem-*`).
  `mkatr.py`'s `layout` stops the build if a piece loads under $0800,
  so `dchain` no longer makes `dl_okc` and `dl_okk` in every piece (17
  bytes less a piece: VIDEO 4 to 18 free, with the 13th piece's four
  table bytes paid). Not in page 7: test 1's CRC table and test 7's
  players lie there between loads. With no way left (`DLANY` 0) the
  loader tries the sector again by itself when the OS's frame count's low
  byte ($14) comes round to 0, within 256 frames (4.3 s at 60 Hz, 5.1 s
  at 50), the tone heard meanwhile
  (ruling T7-1: never a dead end; `si-disk-err-noway`; 7 of page 7's 9
  bytes: 252 of 254 in its longest copy).
  `sim.py`'s stand-in for the OS's VBI counts the frames too now (`RTCLOK`
  $12-$14, `ATRACT` as $14 wraps, as the OS's stage 1 does every frame).
  The boot's own loader (`DLBOOT`: before any piece, no start test yet)
  and the disk set's two-program boot read the three raw (ruling T7-2,
  the spec's exception: no room before any piece loads). What a bad chip
  does there: START and both rights share one "all up" bit (`dl_fup`), so
  a 400/800 with GTIA out (CONSOL reads the address's high byte, START
  down for good) leaves SPACE alone; a bus that varies tries the sector
  again at random; SPACE stuck from switch-on holds the wait. A way lost
  or a sector read again by itself, never a wrong load.

Rooms (bytes free, before and after): RAM8 0 / 17 (release; without
`dfetch` and the long test's way back, `BACKMK`, which only RAM16 can
run: the long test needs 16K); SUM8 new, 174 to its
page's end ($0900-$16FF); MENU 337 / 824; ROM 65 / 695; RESULTS 132 /
146; INPUT 417 / 431; CONSOLE 950 / 658; PORTS 477 / 491; SOUND 627 /
641; VIDEO 4 / 18; page 7 (longest copy) 0 / 2. The disk: 502 to 524
sectors of 720. The tapes, the cartridge, the standalone and the ROM map
build byte for byte as before; the disk set's two two-program disks
change in their boot sectors (the loader).

Checks (`tools/disktest.py`): `si-disk-stuck`, `-key`, `-select` (each
`-xl` too) require the menu after the held input's other way at test 1's
result; `si-disk-nogtia-800` the 400/800's run to the results page with
GTIA out; `si-disk8-sheld` an 8K machine's S held from switch-on (a key
held, never the skip); `si-disk-err-keyheld` (SPACE held),
`si-disk-err-nogtia` and `si-disk-err-wornstick` the retry's three
masks; `3w-start-diskram8` looks at 30 s (RAM8's own start test); the
generated `3w-S1.diskram8-*`, `3w-S2.diskram8-*`, `3w-S4.disk-*` and
`3w-S17-*` each way of each function. Fix round 1: `3w-S17.diskerrmem-*`
(a sector inside MEM, `@MEM+4`: `disktest.py`'s `@PIECE+N`) and
`3w-S17.diskerr8-*` (an 8K machine, SUM8's first sector) each way;
`si-disk-err-noway`; `t1-fail-tones-*` and `t1-fail-flash-*` (test 1's
FAIL result on the stand-in ROM, each way, after its code). `controls.py`'s boot disk walks
run with real OS ROMs now (`XL3`; the 400/800's rev B), as the
cartridge's: test 1 passes there, so its result is the charge and the
wait; on `sim.py`'s stand-in ROM it failed, and the flash's tap landed in
the fault's long code, where it is kept for the code's end (ruling
T3-1), never within the judge's second. Test 1's result comes 3.6 s
later (the CONSOLE piece's load: `t1-stable`'s from 42.8 s, `T1Q` 44).

### The 8K tapes in parts: three ways (the three-ways plan's Task 8)

Six 8K images read raw until here (`NOINOK`: `diag-8k-01-ram`, `-02-rom`,
`-03-input`, `-04-ports`, `-06-video`, `diag-8k-memtest`, and their
disk-set copies), each full to a few bytes of $1AFE. With `INOK`'s reads
and the start test they are 539 to 954 bytes over (the RAM tape 741, the
memory test 787). The spec's room rule: a further load part, never a test
dropped or tested code shaved. What a tape runs once is its boot, so the
split is the boot from the rest, and the rest loads over the boot:

- **The start part** (`src/common/part1.asm`, `PART1`; one source, built
  with each tape's own defines: its name, `NORAMK`, `PIACHK`, test 1's
  font sum): `boot.asm` whole (alive, its own sum, low RAM, the RAM's
  size, the PIA where the tape checks it, the start test, the machine),
  `dprereq` with the quick screen-block test, the library for a fault's
  code (`NOPASS`: no result waits there), a screen (the tape's name, `PART
  1`, the machine line, `HELD:`, `PART 2 FOLLOWS`), then `lscreen.asm`
  and `LNEXT`. 28 to 32 records.
- **The block in low RAM** (`src/common/low.asm`, assembled by itself at
  `LOWAT`, $0480, into `build/low-tape.bin` and, with `DSKLD`,
  `low-disk.bin`; the start part has it in its image and copies it down
  once low RAM passed, `boot.asm`'s `lw_cp`): what both parts need and
  neither holds, at a place no part loads over. $0480-$07FF is tested RAM
  above the cassette buffer's end that no OS call it makes uses. Three
  fixed places (`vars.asm`): `LNEXT`, the next part's loader; `LINSET`,
  the start test (`inset.asm` and `insamp.asm`, with `DISK` for the
  loader's retry masks `DLOKK`, `DLOKC`, `DLOKS`, `DLANY` at $03C0, as the
  boot disk's); `LSEC` (`DSKLD`), the next part's first sector.
  - `nextp` reads as the 8K RAM tape's old `loader.asm` did (the
    cassette's control block as the OS's RBLOK makes it, short gaps;
    `DSKLD` a sector), 128 bytes at a time through the cassette buffer,
    with the OS's VBI running from the shadows the caller set
    (`lscreen.asm`: no room for that in the block; the screen stays as it
    is, `LOADING...` on row 23). The first record is the part's header
    (flags 0, the record count, a page start, the page the caller asked
    for in A, else it is not the part); a record that is not $FC is the
    part before's EOF record (only the OS's boot reads that one):
    skipped. No sum there: each later part checks its own once in
    (`common/dsum.asm`, the boot disk's pieces' `dsum` in a file of its
    own; `LOADERR` and the bad load's code if wrong).
  - A read that fails, or a wrong header: the motor off, red, the low
    tone (the speaker's too), `TAPE ERROR. SPACE/START/→=AGAIN` (`DISK
    ERROR.`), then `ln_in`, `dload.asm`'s `dl_in` word for word: SPACE,
    START, a right, each by its mask, and with none left (`DLANY` 0) by
    itself at `RTCLOK`'s wrap. A try again starts the part over from its
    header (`DSKLD`: its first sector), so the part's own `-partN` file
    played then loads.
- **The programs** (`PART2`, given in `TAPES`; `PARTS` in the sources):
  the BSS page is fixed (`PBSSPG`, $1B: under the screen block), so what
  the start part found is the program's. Entered at LOAD+6 with the
  interrupts off (`common/p2entry.asm`; stage 2 its own copy): the block
  in low RAM must be there (`LNEXT`'s `jmp`) and `dsum` right, else the
  bad load's code. The block is missing when a part's own `-partN` file
  is booted by itself (its header is a boot's, the OS loads it; fix round
  1, the review's I2: it jumped into RAM the OS had cleared, no signal):
  for that way in the bad path turns the OS's VBI, its screen and the
  motor off and clears the BSS page before `report` (`part-alone-*`,
  seven checks). Then
  - `system/main.asm` (02, 03, 04, 06): `LINSET`, `trun`; no `boot.asm`,
    no `display.asm` (the probes' macros alone). Its tests may use low
    RAM after that (test 1's tables, test 7's players), as before.
  - `tape1/main.asm` (the RAM tape): `again`, its test again's way in:
    BSS cleared, low RAM, the size, `LINSET`, the machine, `dprereq` with
    the march, the RAM test (`boot.asm` under `PART2` begins at `lowram`).
    So each test again runs the start test afresh, as before, from the
    block, which every low RAM test puts back. Its go-on on 16K and up
    (`load2`: not with bank 1 bad) is `lscreen.asm` and `LNEXT` with page
    $20: stage 2, the tape's part 3, which checks its sum once (`e2_sum`:
    the test again comes in at `entry2` too) and runs `LINSET` at each
    entry, before it takes stage 1's BSS page over.
  - `tape2/main.asm` (the memory test): `LINSET`, `mtinit` without
    `dprereq`; of `boot.asm` only `lowram` for its passes (`LRONLY`).
    `mtagain` is in place, as the long test's (it was `LOAD+6`, the boot
    again, whose image sum no longer matched once `lowram` had changed its
    own operands: R at the 8K tape's end played the bad load's code for
    good; found here, `3w-S3.8kmem-retest-*`).
- **S2b, the one screen with four functions** (the RAM tape's stage 1
  summary on 16K and up: the spec's exception): `S2B` in `report.asm`.
  With `CONTVEC` set `rdfn` maps the console keys by `rf_c2` (OPTION bit
  3, SELECT bit 1 alone), `KD_GO`'s fourth key is R, and `hold`'s bit 3
  goes to `RETESTV`: go on SPACE/START/right, the test again
  R/OPTION/left, the tones T/SELECT/down, the flash F/up. `delay`'s latch
  maps the same way (it goes by `CONTVEC`, not the kind), so an OPTION
  tapped in a tone is the test again too. Rows 22-23 name them; the
  stage 2 line (`PART 3: ...`) moved to row 18.
- **The disk set**: the same parts, sector after sector (`mkatr.plain`);
  only the start part differs (`DSKLD`). The memory test's disk, a
  two-program disk: its 8K program is the start part (`DSKAT` 5) with
  the program behind it (`mkatr.settab` counts each program's parts).
- **Gone**: `NOINOK` and `FIREONLY` from every build, and (fix round 1)
  everything only they assembled: the `INOKS` switch itself (every
  `.ifdef INOKS` resolved, every `.ifndef INOKS` branch and `.else`
  removed: `report.asm`'s raw `inputs`, `joyc`, `waitrel` and `delay`'s
  START latch, the tests' old endings and rows), `common/stuck.asm` and
  `NOSHORT`, `NOVER2`, `common/loader.asm` and its variables (`S2LEFT`,
  `S2PAGES`, `L2STAT`), the disk set's `dset-ram` build. Every image's md5
  is the same before and after that removal. Not changed: what else these tapes lacked for room (`V16CODES`,
  `NOTICKS`, `NOXLREPL`, `NONOTE`, no `PIACHK`, `BAREVC`): the programs
  have the room now (above), a task of its own.
- **Cost**: the start part's records on every 8K tape but the sound
  tape, 75 to 85 s more (185 to 190 s of tape, from 101 to 111; the RAM
  tape with its part 3 299 s, from 211); a disk's load 3 s more.

Checks (`controls.py`): the 8K walks' first step waits `PARTLOAD` (150 s:
the program's records, 2.46 s each); `3w-start-<walk>` for each tape and
disk in parts (stick 1 held from power-on: `INSTAT` $4B, `INOK` $07),
`-gtiaout`, and `-part2`: stick 1 down only from after the start part's
start test (20 s into a tape's load, 3.5 s into a disk's) is held to the
program's, so the further part ran its own (`3w-start-8k01x-part3`: down
from the part 3's `LOADING`); walks `8k02err` (`sim.py --taperr 3`: the
program's third record times out, the tape played again) and `d8k02err`
(`--diskerr`), the loader's `3w-S17.8k02err-*`, and `-keyheld` (SPACE held
from power-on: START still tries again); `d8kmem8`, the memory test's
disk on an 8K machine; `3w-latch-yn-8k03` (a Y tapped before test 3's
speaker question is no answer to it: v0.16's raw `yesno` turned POKEY's
key latch on without clearing it); `part-alone-*` (`carttest.py`: a
part's own file booted by itself plays the bad load's code). `sim.py`
prints `low block: intact` (or the addresses written) for the block at
the run's end against itself as it loaded its first part: `ram8k-part2`
asks for it, through the RAM test and stage 2's load (the RAM tape calls
the block again at every test again; the other programs' tests use that
RAM once their start test has run). Two judgements widened for these
walks: a skip's `not` takes a tape's end (`DONE.`) under its last test's
screen as the prompt gone, and an 8K machine's RAM test again after an
early tap is not made to wait for "the code over" first (the test is over
inside that quiet second).

The older checks on these tapes (`carttest.py`: 22, on the RAM, ROM and
input tapes) keep their times as from the program's start; `PARTOFF`
there adds each image's load (95.4 s, 83.8 s, 89.1 s: the program's first
screen or result against the build before) to their asserts' and presses'
times (`_late`).

### No gap left, and the docs (the three-ways plan's Task 9)

- **The hint rows' width** (`deadtest.py --static`, `static_hintrows`):
  every screen row that names a way fits 40 columns. It reads every `dta`
  line of `src/` but the ROM map's whose text names a key, START, SELECT,
  OPTION, a `T/`-style key or an arrow (`AR_*`, `ARB+n`, $40-$43, $5C-$5F,
  $60-$63: a column each; no other byte counted; $FF ends a row), plus the
  column a `PRINT` puts it at; the dead test's `text.txt` lines (as
  `mkdtext.py` reads them); and SPKBK2's rows 22 and 23 put together from
  `krp`'s pieces with every group read. 71 rows, the widest 40
  (`hello.asm`'s `HEARD ALL 7?` row); a string made one character too
  long, or put at column 5, fails it. The known gaps: none.
- **The docs**: the guide's Keys section is the spec's one table, with
  every exception the spec lists; each prompt's description names its
  ways. The stale names of Tasks 2-8 (`loader.asm`, `stuck.asm`,
  `NOSHORT`, `NOVER2`, `FIREONLY`, `NOINOK`, `RIDPLAIN`'s groups, "its md5
  kept", the old bank numbers) are past tense or gone here.
- **The pictures** (`docshots.py`): the 8K tapes' runs wait for their
  start part (the program's first screen about 85-95 s in); the RAM
  tape's stage 1 goes on by SPACE (`--on RESULT:@4 KB:21`, after the
  pass's shot), the 8K memory test's sweep at 103.0 s (`PASSES 2`, the
  bar on row 14), the cartridge's walk by its suites' `GO8M` and `--on`
  presses, `--key 10` (a key of code $FF, which nothing reads now, and
  which could land in a start test's held sample) out; callouts on rows
  22 and 23 where the keys moved there. Every picture the simulator takes
  is remade from this build (`V0.16.28` in its title).

### The one bench pass and the final review's fix wave (the three-ways plan's Task 9b and after)

**Task 9b's fixes** (each RED in its bench pass, then GREEN):
- **A result with not every test run takes its tones** (`system/common.asm`'s
  `partial`: the results page, test 1's own): row 23 offered
  T/SELECT/down and nothing looked at `hold`'s `HSEL`; now the notice
  again, as stage 2's `notdone` (`3w-S5-tones-*`).
- **The 8K memory test's stop is armed from its start** (`tape2/main.asm`,
  PART2): its screen is up before `tick`'s first look, so START or right
  tapped as the text showed was taken for one held through (`TARM` 0).
  `TARM` 1 right after `LINSET`, whose release wait and sample drop what
  is really held (`3w-S16.8kmem-on-con-early`, `-s1-early`).
- **The 8K RAM tape's test again keeps stage 1's page** (`tape1/stage2.asm`,
  `S1KEEP`): its stage 2 (part 3) retook stage 1's BSS page at each entry,
  the test again's too, after its loader-area march had filled it: `XL/XE
  RAM 27K PAL, FAILURES: 9` on a good 48K 400/800. A copy is kept in the
  page above its BSS (RAM stage 1 proved) and put back (`ram8k-again`).
- **A ROM turn's screen comes on at its title row** (`romid/turn.asm`):
  `KSETUP` turned ANTIC on mid-frame with DLIST still the last list
  written, so every candidate's line showed for most of a frame. `SETDL
  dtop` first (10 bytes a display bank; `all-E386004E`, `all-C07687B2`;
  `sim.py`'s frame reconstruction reads a DLIST write as made).
- **The bench machines' `build/` is a mirror** (`simremote.py`): the untar
  at each sync removes every file under the machine's `build/` that the
  hub's lacks (stale `.lab` files of banks since renumbered gave
  `--cpustop @SBBEG` two banks). So sync only from a whole build: one
  from a half-built tree empties the machine's `build/` of what it lacks
  (not `suites/`, `scratch/`, `check-times/`, which are kept).

**The final review's fix wave** (2026-12-21; rulings T9b-1, T9b-2,
FR-1 to FR-4 in the plan's ledger):
- **Every wait for release is bounded** (T9b-1, and FW-1 on it: 8 s;
  `report.asm`'s `waitrel`). It loops on `rdfn` until the console keys,
  the sticks' directions (`JPREV`: of the ports it reads) and every key
  are up, as before, but counts its looks in `SLATCH` and `AUTON` (both 0
  at its end anyway; so `AUTON` is cleared in every image now, not
  `RPAUTO`'s alone): `WR_N` (208) x 256 looks of about 175 cycles, 5.2 s
  with the screen off or no ANTIC (and in the simulator, which steals no
  DMA cycles), 8 s under a text screen; no `WSYNC`, no frame clock. (The
  wave's first form was 2 s, as the start test's wait, T2b-3, which stays:
  too short for a hand that lingers.) It waits on a stick now (it didn't:
  a direction counts once), so a go-on by the stick comes at its release,
  as a key's does. At the time-out **`wrdrop`** (`common/wrdrop.asm`):
  only what is down is dropped and named for the RAM test's row 21: a
  stick by its own port (`INSTAT`'s trust bit 2 or 3 to its held bit 6 or
  7; `INOK` bit 2 off with neither port read), the console keys (`INOK`
  bit 1 off, the keys down in bits 3-5), the keyboard (bit 0 off, bit 7);
  then **the friendly warning** (`pew`: `insamp.asm`'s three shots).
  `ntpart` takes those names for held, not out, so tests 2, 3 and 4 still
  run and find the stuck input.
  Where it is (143 bytes; 49 was already too much for five images):
  - in the image, after `waitrel`: the cartridge's banks 1, 2, test 2's
    and test 7's;
  - **in low RAM, `WRLOW` ($0320-$03BF**: the OS's handler table and
    IOCBs, CIO's alone, which nothing here calls; below the retry's
    masks): `common/wrlow.asm`, assembled with the BSS page its callers
    share. On the boot disk and the 8K tapes this code sits where the
    OS's handler table and IOCBs are, which the diag never uses through the
    OS; so on an XL/XE a RESET during these programs now does a cold start
    (the OS finds $033D-$033F changed) instead of a warm start. The diag
    never relied on RESET re-entering it. The boot disk's sectors copy `wrlow-disk.bin` down (`disk/
    boot.asm`: its start moved behind the loader's table in page 7, for
    the room in page 6), and every piece but the long test calls it; an 8K
    tape's start part copies `wrlow-parts.bin` (`boot.asm`'s `lw_c3`) for
    its program (and the disk set's copies). The pieces and programs are
    28 bytes shorter than with the first form's drop in them: the 8K
    memory test's program has 28 free (0), VIDEO 63, RAM8 44; the start
    parts of `diag-8k-01-ram`, `-02-rom` and `-memtest` are two records
    longer (the ROM tape's program is back to 34: its 36 of the wave's
    first pass);
  - **`WRSAMP`**: where the start test is in the image (every one-part
    tape; the three long tests), the time-out runs the start test's sample
    again (`insamp.asm`'s `ib_go`, over the groups trusted now): the same
    drop, names and warning, 24 bytes for `wrdrop`'s 143, which made the
    16k system, 32k+ and controls tapes two records longer, the
    cartridge's long test a 1K block (its font's alignment), and didn't
    fit the 8K sound tape at all;
  - the cartridge's bank 0 (20 bytes free): its whole `waitrel` is a stub
    in low RAM (`$0600`, as `chips` and `inboot`) into test 2's bank's
    (`WRAT`, `build.py`), the same BSS. That bank's font copy has the hint
    rows' arrows now (they were $FF there: solid blocks on the summary's
    rows while a press was down in bank 0's wait, `go-xl-romtrap`'s
    `font:` line in the wave's first bench pass).
  Room made besides, by leaving out what an image can't run: the boot
  disk's VIDEO piece and the 8K video tape take `ntpart`'s test 7 alone
  (`NT7`); a tape's or disk's `held` reads no dead-test hand-off (`ROM`
  only: `INSTAT`'s bits 4 and 5, the `CONSOLE` name); the system tapes'
  start test doesn't sample fire (`NOFIRES`, below).
  `wr-stuck-start`, `-key`, `-stick` (stuck from 40 s, at the RAM summary:
  bank 0's stub; BASE: the wait for good, the stick going on undropped),
  `wr-stuck-start-t1` (bank 1's own), `wr-held-3s` (held 3 s and let go:
  nothing dropped, no warning), `wr-held-9s` (SELECT: dropped, warned,
  named alone); `disktest.py`'s `wr-stuck-start` (`WRLOW`).
- **All three console keys down, and a stick's left with its right or up
  with its down, are no press** (`rdfn`'s tables `rf_con`, `rf_c2`,
  `rf_dir`: those entries 0, no code). They are what a 400/800's empty
  bus reads when GTIA or the PIA goes after the boot's probe ($D0, $D3),
  and what port A reads with a select line gone ($3C): the RAM test's
  skip (SELECT, left) took them for a press, so `chipchk` never ran and
  `waitrel` then hung: 9b's five FAILs (`si-chk-gtia`, `si-chk-pia`,
  `ho-pia-a1h-30-xl`, `t1-xl-pia-a1h-30`, `t1-32k-xl-pia-a1h-8`), which
  pass again with their judges as they were: no false press at all (the
  ruling allowed one). All three keys down is `P_GTIA`'s own rule for a
  port that doesn't answer.
- **The loaders' retry has no wait for "all let go"** (the review's I6;
  `disk/dload.asm`'s `dl_wr`, `common/low.asm`'s `ln_wr`, gone): a SPACE
  stuck since the start test, or at the boot's own loader, held it for
  good, and the retry by itself behind it never ran. A SPACE down tries
  again at once, sector after sector, as with no way left
  (`si-disk-err-keystuck`). The retry by itself is within 256 frames: 4.3
  s at 60 Hz, 5.1 s at 50.
- **The dead test samples SELECT and OPTION too** (FR-1; `spkbank2.asm`'s
  `s2_hd`, `main.asm`'s `rd_in`): CONSOL's three bits at each of its 256
  looks, `R_STUCK` bits 5 and 6 (`STK_SELECT`, `STK_OPTION`; `STK_CON` is
  the three keys), row 13 `HELD: SELECT`, `OPTION`. One of them stuck was
  dropped nowhere: its line down at every look, the code again (or the
  screen off) answered by no way. A SELECT that starts the next round (no
  RAM) is down at that round's `rd_in`, so it gets the warning there, 0.75
  s, as T and the stick's down always did (`pk-t4from-noram-nopia`'s bank
  0.77 s later). `in-stuck-select`, `-option`;
  `controls.py`'s held checks ask every function now, not the first go-on
  alone (`3w-held-<input>-tones`, `-flash`: each by a way the held input
  leaves).
- **Fire is no group's** (FR-2). A held fire is named (`STK_FIRE`, row 13;
  the suite's `INOK` bit 6, row 21, with the friendly warning) and drops
  no console key: `s2_hd`'s `INSTAT` bit 5 and the readers' `STK_CON`
  don't count it, `insamp.asm`'s `ib_look` no longer adds it to the
  console's group. Test 4 reads the triggers while GTIA's port answers
  (`t_joy.asm`'s `jread`: `INOK` bit 1) and also where it answered at the
  start with a console key held (`INSTAT` bit 5), so a stuck console key
  doesn't hide a stuck trigger; never from a GTIA that isn't there, or
  that `chipchk` found gone since, whose bus reads every trigger down. A
  fire held alone fails it (`st-t4-fire-stuck`; BASE: the console keys
  dropped with it, fire never read, `TEST 4 PASS`). `ntpart`'s test 3 goes by
  START, SELECT and OPTION alone (`ntin` $3A). `NOFIRES` (`inset.asm`: a
  system tape, the sound, hello and controls tapes): no RAM test's row 21
  there to name it on, so their start test doesn't sample it (17 bytes
  the 8K sound tape needed). A console key the dead test found held and
  let go since is `CONSOLE` on row 21 (it was `START/FIRE`).
- **POKEY out with no way on left goes on by itself** (FR-3; `s2_dr`): the
  door asked `P_POKEYOUT` first and sent every POKEY-out round back. Now
  POKEY out is no keyboard and no F6 (Y bit 6), and F1 applies: START
  held or GTIA's port out, with the PIA bad or both sticks held: on after
  the one play (`pk-out-allheld`, `-xl`, `-xe`, `two-none-alone`). With a
  way left the round, as F14 has it; bank 1 not proved never comes to the
  door.
- **The suite keeps its legends** (FR-4): its hint rows name each
  function's three ways whatever `INOK` says, and row 21's `HELD:` says
  what is dropped; the dead test's rows name only the ways read now. No
  code.
- **The long test checks its own BSS page first** (T9b-2, and FW-2: the
  cartridge's and the boot disk's too, which get the halt's 40 bytes;
  `boot.asm`, `BOUNCE`; `mem-bss-bad`, `mem-bss-bad-cart`, `disktest.py`'s
  `mem-bss-bad`): the page above its image, which nothing had
  tested and the reporter keeps its return addresses in. Every byte takes
  $55 and $AA, no stack, no RAM; a miss is the tape's RAM halt
  (`signals.txt`'s row 11: red, the low tone on and off), not a silent
  hang (`mem-bss-bad`).
- **The cartridge's long test has no `mtagain`** (the review's M2): R is
  its menu's, and the branch it carried, never run, stored one byte where
  it meant $90.
- **The checks' judge** (`controls.py`, the review's I5): `next` is the
  next step's text new on the screen (or a piece loading); this prompt's
  text merely gone no longer passes a go-on that flashed, re-tested or
  skipped. `3w-S8*-noflash`: the inputs with no function at `HEARD ALL
  7?`, 0.3 s after its text, the screen-off judged (S8 is in `DARKS`: its
  own screen-off 3.0 s in hid a wrong flash alias from its noalias
  check).

### The cartridge's inputs (`INOK`; the flow-first plan's Task 17)

The suite read SKSTAT, KBCODE, CONSOL, TRIG0-1 and PORTA with no probe:
with POKEY out a random bus pressed S (the RAM test skipped: FX5-S, the
flow audit's #9) or walked the menu; with GTIA out a random CONSOL
pressed START; a bus that reads a key or START down for ever, or a START
or key held from power-on, hung the first `waitrel` for good (the
re-review's R1). On the cartridge (`ROM`; the tapes and disks since Task
19, where they have room: below) the suite's own reads (below)
now go by `INOK` (`vars.asm`, BSS $D7: `S2PAGES`' place, which only the 8k
tapes' loader used, gone since the three-ways plan's Task 8; the long
memory test's `mtagain` leaves it alone).
The tests' own reads since Task 18 (below: test 2's ending, tests 3-5's
keys and START, test 4's fire, test 5's triggers). Not: test 1's `basread` and `gameread` (bank 1), which read TRIG3
raw for "a cartridge in the slot" (on the cartridge that is this one, and
a random TRIG3 with GTIA out costs nothing: the cartridge covers $A000
either way, `BASIC NONE` and `TEST 1 PASS` on a 130XE with GTIA out, six
seeds, Task 17's review M2); the long memory test (tape 2's image: Task
19, below):

| Bit | Group | Trusted when |
|---|---|---|
| 0 | the keyboard (SKSTAT, KBCODE, IRQST's latch) | POKEY's IRQST reads its idle bits (`P_POKEYQ`) and timer 2 runs out (`P_TIMER2`): call C5, the dead test's rule (a dead timer 4 keeps it) |
| 1 | the console keys (CONSOL; fire, TRIG0-1, is named in bit 6 and is no group's since ruling FR-2) | GTIA's console port answers (`P_GTIA`, Task 13's) |
| 2 | the sticks (PORTA), either port | the PIA's boot probe passed (`PIABAD` 0); each port's own bit is `INSTAT`'s 2 and 3 (above) |
| 3-7 | held at the boot: START, SELECT, OPTION, FIRE, KEY | (a stick held: `INSTAT`'s bits 6 and 7) |

- **Set at the boot.** Bank 0's `boot.asm`, right after its PIA probe
  (`bp_x`), calls test 2's bank's `inboot` (`chipchk.asm`, where the
  probes are; `INBAT`, from that bank's labels, `build.py`) by a stub in
  low RAM ($0600), as stage 2's `chips` calls `chipchk` (bank 0 had 171
  bytes left; `KBBK` has the room). `inboot` asks the three chips, sets
  IRQEN $40 again (the keyboard latch for S: the probes leave it 0), then
  samples the trusted groups (F4; since the three-ways plan's Task 2b's
  rulings T2b-1 and T2b-3 a wait for every input to be up, 2 s at most,
  then 32 looks in 0.13 s, held if down at any: [The input status](#the-input-status-instat-the-three-ways-plans-task-2b);
  what follows is the rule until then, kept for its history: one down throughout was held): one down is read again every 256 scan
  lines, up to 123 times (2.0 s), and one still down then is held: its bit
  cleared, its names in bits 3-7, and the friendly warning plays
  (the three shots of v0.16's `stuck.asm`, now `insamp.asm`'s,
  signals.txt row 9, the step in `MTMP`: the stack is in use there). The 2 s are for the dead test's go-on press: it
  hands over on the press, still down as `inboot` runs (0.86 s after the
  hand-over, measured), so a press let go within 2.9 s of the hand-over is
  never taken for held. With no ANTIC, WSYNC holds nothing (123 x 256 bare
  stores took 0.16 s and the go-on press was held: Task 17's review, I1),
  so each line is also 80 counted cycles to the next store's write (with
  ANTIC they end inside the line: 105 for the CPU from the release, less
  refresh; a page crossing adds 14): 1.4 s at 1x, `inboot` 0.72 s after
  the hand-over there (2.1 s in all; `si-noantic-start`, `-xl`; a held
  START measured 1.47 s in test 2's bank, the warning in it). With ANTIC a
  look's first store comes a line later (its reads after the 80 cycles):
  257 lines a look, 8 ms more in all. Nothing before `inboot` reads an
  input (the start's short check was left out on the cartridge, `NOSHORT`;
  both gone since the three-ways plan's Task 8). `again` (the RAM test from the menu) and
  `backcart` (back from the long memory test) pass the boot again: a fresh
  `INOK` and sample (the menu's 0 or the key that left the long test is
  let go within the 2 s).
- **The held line.** The RAM test's screen (`ramscreen`) shows row 21
  `HELD: START SELECT OPTION FIRE KEY STICK` (those held; C18's line with
  the console keys' own names): bank 0's `held`, after its font
  ($BE28-$BEFF: the room before the font is 96 bytes).
- **Cleared by `chipchk`** for a part it finds bad: bit 0 when `inpok`
  (C5's rule) fails then (POKEY lost after the boot: `ho-nopokey-*`; its
  timer 4 dead keeps it), bit 1 when GTIA's console port fails then
  (`P_GTIA`, asked whatever the picture: its collision check, which needs
  the picture and ANTIC, can call GTIA bad while the port works, the
  simulator's `--gtiadead`, and START then still goes on:
  `ho-gtiadead-final`, `ho-ramgtia`, `ho-ramchips-row12`), bit 2 for the
  PIA.
- **The reads.** `inputs` (every result's `hold`, `rpkey`, `arm`,
  `waitrel`), `joyc` (fire by bit 1, the sticks by bit 2; with bits 0 and
  1 clear, left or right goes on: the only input left), `delay`'s START
  latch (`SLATCH`), `yesno`, the menu, `gans` (test 7), the "hello"'s
  answer (test 6), `skipchk` and `skip2` (S: bit 0), test 1's skip
  (`sk_keys`: bit 1, else all up) and the PAL flag (`detect`: bit 1, else
  `dprereq` takes PAL from VCOUNT's top, 155 against NTSC's 130). A held
  or untrusted group is never read, so `waitrel` never waits on it and
  `HARMED` (all released) comes.
- **F1 per wait (`NOIN`, ruling on R4).** A wait whose inputs are all
  untrusted or held (`INOK` AND 7 is 0) goes on by itself after its sound
  plays three times: `arm` sets `AUTON` to 3 (where `CONTVEC` is set), so
  `pass`, `report` and `partial` (its loop counts too now) go on as the
  RAM summary does (`RPAUTO`, now in the cartridge's system banks too);
  `yesno` counts its plays and leaves the question unanswered (`tskip`:
  the test has no result, as X leaves it; the stack from the test's top,
  as `tnoclk`) and, from the menu (`MMODE` 0), moves the menu's line on
  as `tend` does (fix round 1, the review's C1: the menu's `NOIN` ran test
  3 again for ever); the menu runs the highlighted line at once, so after
  each test the next runs (the tests in order, then the results). The
  tests' own endings (test 2 on a stick, tests 4 and 5 by `NOIN`, `NOT
  TESTED`) are Task 18's (below): with no input at all, test 5's "press a
  key" on a 400/800 (its $D2 bus reads a key down) and test 2's ending on
  an XL (CONSOL $FF) waited, so the results page was a known gap
  (`two-alone-final`, `-xl`) until then.
- **Room.** Bank 2 had 142 bytes and the reads take 202 there: the long
  memory test's loader (`HASLDR`, `ldmem`) moved to bank 1 (`xgobk`'s
  8th entry; a bank switch to it either way, so no time moves). Bytes free
  after (BASE): bank 0 96 before its font (171) and 92 after it (216);
  bank 1 711 (963); bank 2 29 (142; 37 before fix round 1's 8 for C1);
  test 2's bank 868 (1,560; 878 before fix round 1's 10 for I1: `chipchk`
  keeps its place in its page, `CHIPOFF`, so the growth before it moved it
  a page on).
- **The simulator:** `--nopiaat SECS` (the PIA out from SECS, as
  `--nogtiaat`). Checks (`deadtest.py`): `si-nopokey-*`, `si-nogtia-*`,
  `si-t4-key*`, `si-stuck-*`, `two-sticks*`, `two-alone*`, `si-good*`;
  fix round 1's `si-chk-pokey`, `-gtia`, `-pia` and their `-xl` twins (a
  part out at 25 s, between `inboot` and `chipchk`: `chipchk`'s clears),
  `si-noantic-start`, `-xl` (ANTIC out, a 1.2 s go-on press: `INOK` 7),
  `two-sticks*` rewritten (two waits only the stick ends: test 1's result
  and the menu), `two-alone` (test 4's result and test 5's title: past
  test 3's question), `two-alone-xl` (test 2's title), and the known gaps
  `two-alone-final`, `-xl` (the results page: Task 18);
  `SUITEPEEK` and `T_HO` (a part out just after GO8M's hand-over, 17.35
  s, before `inboot`, 18.21 s on both machines). POKEY out from power-on
  never reached the suite (F14), so `si-nopokey-*` take POKEY out after the
  hand-over (the POKEY-out design's Tasks 17-18 line); since Mike's ruling
  F14-2 a press in the dead test's code takes it there (`pog-suite-*`).

### The suite's tests with a part out (the flow-first plan's Task 18)

Tests 2-7 read their own inputs raw and timed by frames: test 2 ended
only on fire or a console key (GTIA out: never, review C2), tests 4 and 5
only on START or a key (POKEY and GTIA out: never, re-review R4), tests
2-6 failed at once with no frame clock, test 6 asked timer 1 alone, test
7 passed with no picture. On the cartridge (`ROM`; the tapes and disks
since Task 19, where they have room: below):

- **Each test's part** (`system/common.asm`'s `ntpart`, by `INOK`): tests
  2 and 5 POKEY's keyboard and POT (bit 0, unless a key was held at the
  boot, bit 7: test 2 finds a stuck key); test 3 GTIA's console port (bit
  1, unless a console key or fire was held, bits 3-6); test 4 the PIA
  (`PIABAD`, or `chipchk`'s PIA BAD, `CHIPBAD` bit 4: a held stick leaves
  the PIA proved); test 7 the picture (`DISPOK`); tests 1 and 6 none (6 is
  POKEY's own test: it runs and fails). A test whose part is out leaves at
  its page's title (`ntchk`, S from its top): no item, not counted as run
  (`tendnr`), its line `TEST n NOT TESTED (PART)` (`tline`, `putnr`: the
  names info.asm's `s_pokey`, `s_gtia`, `s_pia` past their blank, and
  `NO PICTURE`), the notice (`tresult`'s `partial`: `HASPART` and the
  notice's kinds, `RPNOTE`, now in every system bank). The menu and the
  results page show the same for a test not run whose part is out (`-`
  otherwise); `NOT TESTED (NO PICTURE)` is 23 columns, past the results
  page's 40 by one and the menu's by three, where neither is seen
  (`DISPOK` 0). The final result counts such a test as not run (partial,
  or a fault with a chip bad).
- **Every wait ends by an input the fault leaves (F1 per wait).** `tnoin`
  (A: the `INOK` bits whose inputs can end the wait, less what the test
  tests): one trusted, the wait goes on as ever; none, `NOIN`: 256 frames
  (`AUTON`, from the 0 `waitrel` leaves; about 4 s) and on. Test 2: a
  console key or fire (bit 1); else a stick up or down (`joyc`'s, bit 2:
  plug a joystick in); else `NOIN`. Test 3: all three console keys, fire,
  or a key (bit 0, gated now); else `NOIN`. Tests 4 and 5's live part:
  START (bit 1) or a key (bit 0); else `NOIN` (the sticks and the paddles'
  triggers are what they test). Test 5's "press a key": with nothing left
  (`NOIN`) the open-input check is skipped (nobody can say the paddles are
  out). Test 7's questions (`gans`: 3, not answered, after 256 frames):
  the sprites and the modes off, then `tnoans`. `tnoans` (yesno's too):
  out of the test from any depth, the keyboard latch off; an item already
  found is its result (`tend`: test 6's timer with POKEY out, a fail
  kept), else no result (`tskip`) and the menu's line on (Task 17's C1).
- **Fire and the triggers by their chip.** Test 4's `jread` shows fire
  only while GTIA's port answers (bit 1). Test 5's triggers (PORTA, the
  PIA's) aren't read with the PIA out (`PTNT`, `ntpart` of test 4): row 6
  `TRIGGERS NOT TESTED (PIA)`, no `T`; the paddles are tested as ever.
- **No frame clock** (review I11): `vsync` counts a frame by the CPU once
  `NOCLK` is set (`vs_cpu`: 24 x (256 x 5 + 7) cycles, about 30,900: an
  NTSC frame is 29,868), so every frame wait (`tframe` is `vsync` now:
  `CLKFAIL` is not the cartridge's, no `tnoclk`, no `NO FRAME CLOCK`)
  keeps about its pace, with VCOUNT stuck and with no ANTIC at all (WSYNC
  holds nothing there, so the old 256 tries a side took 2 ms). `NOCLK` is
  never cleared: once the clock was missed every frame is counted.
- **Test 6 asks timer 4** (item 8, the old no-clock item's bit): the dead
  test's `P_TIMER` (probe.asm, in `t_pok.asm`; voices 3 and 4 joined at
  64 kHz, IRQEN bit 2, IRQEN and AUDCTL left 0), after timer 1. A dead
  timer 4 fails test 6 as `chipchk` already calls POKEY bad; timer 2 dead
  is the keyboard's (`INOK` bit 0: tests 2 and 5 `NOT TESTED (POKEY)`).
- **`partial`'s notice each round** (Task 17's M6): with `NOIN` (`AUTON`
  counting) the notice plays again each of its three rounds (not when
  quiet: the text on screen says it), as `pass` and `report` play theirs
  (`NOTICET`: `NOTICE` without its `arm`, defs.asm).
- **Room: test 7 in a bank of its own** (`SYSCBK`, 116: banks are free).
  Bank 2 had 29 bytes; moving test 4 into test 2's bank left it 156 short
  (and shifted `chipchk` a page: test 2's bank 356). Test 7
  (`t_gtia.asm`, `t_gtia2.asm`, `gans`, `gwave`: about 1.6 K) went to a new
  system bank after `SPKBK2` (C15), placed by `mkcar.py`'s `--sysbank`,
  its CRC32 in its tail; test 1's own check reads it in the chips' bank's
  second place (`CHIPBK` = `KBBK` was read twice: the count, 91, and its
  time are as before). Bytes free (BASE -> HEAD): bank 0 96 before its
  font (its stub's `CHIPAT` and `INBAT` moved a page: 8 bytes differ);
  bank 1 711 -> 541; bank 2 29 -> 1,146; test 2's 868 -> 612 (`chipchk`
  a page on); test 7's 2,209; 11 banks free (117-127). Every tape, disk,
  disk-set disk and the standalone byte-identical; the 8 Mbit's banks 0,
  1, 2, 111 and 116 only (123 of 128 identical).
- **Checks** (`deadtest.py`; the walks `WALK_*`, `LEFTS`, `vc0keys()`
  measured on this build): `st-t2-nopokey`, `st-t5-nopokey` (POKEY out:
  `NOT TESTED (POKEY)`), `st-t6-t4` (timer 4 dead: `TEST 6 FAIL, ITEMS 8`),
  `st-t3-nogtia` (`NOT TESTED (GTIA)`), `st-t2-ends-nogtia` (test 2 ends
  by the stick, not before; the run on to test 7), `st-t4-ends-two` (POKEY
  and GTIA out: test 4 ends by its `NOIN`, 3 s or more after its page,
  `lasts()`; the results page),
  `st-t4-piabad` (`NOT TESTED (PIA)`), `st-vc0` (VCOUNT stuck: tests 2-6
  run, none with item 8, `noclk_nofail`), `st-t7-nopic` (test 7 not run,
  its notice, no charge: with no picture its line can't be seen),
  `st-noin-nopic` (no picture and START, a key and the stick held from
  power-on: every wait goes on by itself, tests 2-4 keep the fails they
  found, test 6's question unanswered, test 7's notice three times: nine
  tones, M6), each with its `-xl` twin; `self-poke-sysc` (test 7's bank in
  test 1's check). The review's fix round (I1: the gates of another chip's
  input had no failing check): `st-t4-nogtia` (GTIA out: test 4 ended by a
  key, `TEST 4 PASS`, never a fail: fire on the 400/800's $D0 bus read
  down on every port), `st-t3-nopokey` (POKEY out: test 3 by START,
  SELECT, OPTION and START's yes, `TEST 3 PASS`: a key on its $D2 bus
  read down at once, items 1-3), `st-t5-nopia` (the PIA out: test 5's
  live part, row 6 `TRIGGERS NOT TESTED (PIA)` and no `T` on the paddles'
  rows: its $D3 bus read paddles 1, 2, 5 and 6's buttons down), each with
  its `-xl` twin (XL3's $FF bus reads nothing down: covers), each RED
  under its gate taken out (the review's mutants X, Y, Z); and
  `vc-stuck0-final*`'s "hello" on the speaker again (M5: a beep of about
  783 Hz at S(137.42), alone from S(136.5) to S(138); RED with the
  "hello"'s speaker word played on POKEY's AUDF1 instead, silent, its
  timing as before, `hello.asm`'s `hl_md`). Mutants (whole builds): test 2's stick ending out
  (`st-t2-ends-nogtia*`), test 4's `NOIN` out (`st-t4-ends-two*`),
  `CLKFAIL` on the cartridge again (`st-vc0*`, `vc-stuck0`, `vc-top110`),
  `ntchk` a no-op (every `NOT TESTED` check, `two-alone-final`), test 6's
  `P_TIMER` out (`st-t6-t4*`), the self-check's slot back to `CHIPBK`
  (`self-poke-sysc`), `tnoans` keeping no item (`two-alone-final*`),
  `partial`'s replay out (`st-noin-nopic*`): each fails its checks. Rewritten: `vc-stuck0`, `-200` (test 2 runs on, ends by START
  as a fail, item 2), `vc-stuck0-final` (the walk to the final: test 7's
  notice, BADMASK $02 $07, MRUN $3F), `vc-top110` (test 2's page, its fail
  by START, never `NO FRAME CLOCK`), and their `-xl` twins;
  `two-sticks*`'s presses 150 s, 160 s (Task 17's review 2, m1: past three
  plays of test 1's result); `two-alone-final`, `-xl` off `KNOWN_GAPS`
  (the results page at 224 s on both: 300 s, was 600).

### The tapes' and disks' inputs and tests (the flow-first plan's Task 19)

Tasks 17 and 18 were the cartridge's alone (`ROM`). The tapes and disks
read SKSTAT, CONSOL, TRIG0-1 and PORTA with no probe (review I10): with
GTIA out a 400/800's bus ($D0) reads all three console keys held, so the
32k+ tape's and the boot disk's RAM summary never armed (a press stops
its count) and stopped there for good, and test 3 passed on the bus; a
START held from power-on did the same; the boot disk's loader (`dload.asm`'s
`dl_in`, on a sector that won't read) took a varying bus's fire or START
as a press; the long memory test's `tick` read IRQST's key latch and
SKSTAT, so POKEY lost in a pass stopped it on a 400/800's $D2 bus; and
`diag-8k-03-input` (`BAREVC`) waited for good at its first frame with
VCOUNT stuck. Now, one way, as on the cartridge:

- **`INOKS`** (`defs.asm`: every program but `NOINOK`'s; no switch any
  more since the three-ways plan's Task 8, fix round 1: every program, its
  conditionals resolved) takes Tasks 17
  and 18's code where it was `.ifdef ROM`: `report.asm`'s reads (`delay`'s
  START latch, `arm`'s `NOIN`, `inputs`, `joyc`; `RPAUTO` in the system
  programs, `[.def INOKS] .and [.def SYSCODES]`), `system/common.asm`'s
  (`yesno`, the menu, `gans`, `tnoin`, `ntchk`, `tnoans`, `ntpart`,
  `putnr`, `partial`'s round notice), the tests' (`t_kb`, `t_con`,
  `t_joy`, `t_pad`, `t_pok`'s timer 4, `t_gtia`'s `NOT TESTED (NO
  PICTURE)`), the "hello"'s answer, `display.asm`'s PAL flag, `skipchk`,
  `skip2`, and `held` (the RAM test's row 21). `NTTST` (tests 2-5 or 7 in
  the program: the tests that can be `NOT TESTED`) and `NEEDNT` (those, or
  the menu, or the results page) put `ntpart`, `putnr`, `tnoin`, `ntchk`,
  `HASPART` and `RPNOTE` only where they can run (each format carries only
  code it can run: test 6's programs and test 1's have none of them). The
  cartridge's banks assemble byte for byte as before (`INOKS` with `ROM`).
- **Set at the boot: `inset`** (`common/inset.asm`, from `display.asm`;
  `boot.asm` calls it after its PIA check, before `detect`): bit 0 the
  keyboard set (POKEY loaded the image: no probe), bit 2 the sticks by
  `PIABAD` (where the image has `PIACHK`; else set), bit 1 by `P_GTIA`
  (probe.asm, Task 13's); then `insamp.asm`, the cartridge's `inboot`'s
  sample and friendly warning, moved to a file both include (the
  cartridge's test 2 bank byte for byte as before). The start's short
  check (`stuck.asm`, which read the sticks' fire and PORTA raw) was
  left only under `NOINOK` (both gone since the three-ways plan's Task 8,
  every image in parts or with the room). The boot disk: RAM16's boot on 16K and up; RAM8 (an
  8K machine) has no room, so the menu's piece sets it at its power-on
  start (`XREQ` $80, `RAMTOP` under $40: `inset` included there with
  probe.asm's macros); the boot sectors' short check is gone (the sample
  is RAM16's or the menu's). The 32k+ tape's system tests and the boot
  disk's pieces take the BSS page's `INOK` from the part that set it.
- **The boot disk's loader** (`dload.asm`, `DLOK`: a piece's copy, not the
  boot's, where `INOK` isn't set yet): `dl_in` reads START and fire through
  `dl_okc` (1 or 0) and the keyboard through `dl_okk` (4 or 0), two bytes
  at the loader's end that `dchain` sets from `INOK`'s bits 1 and 0 (page
  7 had 5 bytes to spare in the longest loader, RAM16's and the sound
  piece's: an operand byte twice and the two bytes; the gates as
  branches took 14). With neither trusted no press retries a sector (a
  disk error with no input left: the report's concern).
- **The long memory test** (`tape2`'s `tick`): the keyboard (IRQST's latch,
  and `inputs`' SKSTAT) only while POKEY answers (`tk_pq`): IRQST's
  disabled bits 4, 5 and 7 (IRQEN holds only the key's, 6) read 1 on 8
  reads running (`P_POKEYQ`'s rule with the key's bit kept); once they
  don't, `INOK` bit 0 is cleared for the rest of the run; and asked again
  after a press the keyboard was read for, so a key read as POKEY went
  (between the look and `inputs`' SKSTAT: the check's POKEY out came at
  `rwait`'s end, where `tick` runs five times at once) is none. `tk_pq`
  counts in Y: `ps_lr` counts its ticks in X across `jsr tick` (bench 1:
  with X, `tick` returned X 0 and the low RAM step ran on for good; the
  long test's checks, `mem-*`, failed by the clock). `rwait`'s console
  keys and fire by bit 1.
- **The frame waits everywhere** (D3's FX3 finished): `vsync`'s count and
  `vs_cpu` in every system program, `CLKFAIL`, `tnoclk`, `NCITEM` and `NO
  FRAME CLOCK` gone, `BAREVC` off `diag-8k-03-input` (37 bytes left
  there); `diag-8k-memtest`'s sweep keeps `BAREVC` (4 bytes).
  `frame_report` stops the build if a test's program lacks `VS_CPU`.
- **`cartchk`** (tape 1, a cartridge over the RAM on an XL/XE): TRIG3 only
  with bit 1, else the slot judged by its ROM (`slotrom`), as on a 400/800.
- **The room** (`NOINOK`, `input_report` printed which; at this task: the
  three-ways plan's Tasks 6-8 made the room, none is left): the 8K tapes
  `diag-8k-01-ram` (6 bytes free), `-02-rom` (15), `-03-input` (37 after
  the frame count: `INOKS` takes about 400), `-04-ports` (523 to its limit;
  it takes about 600), `-06-video` (219), `diag-8k-memtest` (4), the disk
  set's `diag-8k-01-ram` (7), the boot disk's RAM8 (4) and ROM piece (it
  takes 173 bytes, it had 69 after the next bullet: test 1's result there
  reads as v0.16 did, so with GTIA out on a 400/800's bus it waits for
  good: the report's question), and until the three-ways plan's Task 6
  the cartridge's long memory test (its image grew 4 pages, its 1K-aligned
  font, past its bank: every bank after it moved by one).
  `diag-8k-05-sound` has it (401 bytes left).
- **The boot disk's pieces:** a piece without the menu or the results page
  carries only its own tests' names (`tnames`: `MENUCODE` or `RESPAGE` for
  the others), and test 3 is a piece of its own, `CONSOLE` (`mkatr.py`'s
  12th, after `RESULTS`, so no piece's number moved; `tpiece`'s test 3):
  INPUT with both tests took 142 bytes more than it had (INPUT 507 left,
  CONSOLE about 1K). RAM8 takes the 12th piece's four table bytes (4 left,
  0 now).
- **Checks** (`carttest.py`): `si-tape32-nogtia`, `-xl` (GTIA out from
  power-on: the summary goes on, test 1, then 3 every 10 s from 60 s:
  `TEST 3 NOT TESTED (GTIA)`, never `PASS`), `si-tape32-stuck`, `-xl`
  (START held from power-on: `HELD: START` on row 21 by 10 s, test 1's
  page by 50 s), `si-tape-good`, `-xl` (covers: `INOK` 7), `si-tape-memtest-nopokeyat`,
  `-xl` (diag-16k-memtest, POKEY out from 20 s: `PASSES 2`, never `ENDING
  AFTER PASS`; the XL's $FF bus a cover), `si-tape-memtest-nogtia` (GTIA
  out from power-on on a 400/800: the same; `rwait`'s gate, the review's
  I2), `vc-stuck0-8k03` (VCOUNT stuck: test 2's doom at 21.25 s, the
  final's from 56.25 s); `disktest.py`:
  `si-disk-nogtia` (an XL/XE: the 400/800 waits at the ROM piece's test 1),
  `si-disk-stuck`, `-xl`, `si-disk-good`, `-xl`, `-8k` (covers: `INOK` 7,
  the 8K one set by the menu's piece), `si-disk-err-nogtia` (the menu's
  piece's sector failing once on a varying bus with GTIA out: `DISK ERROR`
  until the key at 60 s, never a retry by the bus), `si-disk-err-keyheld`
  (the same sector with a key held from power-on: `DISK ERROR` until START
  at 60 s; `dl_okk`'s gate, the review's I2).
- **Re-timed by measure** (bench 1): `disktest.py`'s `t1-skipram`,
  `t1-rerun`, `cartskip` (S at 10 s for 1 s, in RAM16's RAM test from 9 s:
  S held from 2 s for 8 s, as before, is held through RAM16's boot, `HELD:
  KEY`, and never read), `stuckfire` (fire stuck from power-on drops the
  console keys with it, `INOK` bit 1, Task 17's M3: a key, A at 80 s and
  85 s, goes on from test 1's result to the menu, where `--auto`'s START
  did; `HELD: FIRE` on row 21); `carttest.py`'s `rep-items-3-spk` (the
  32k+ tape with POKEY out from power-on: the sample reads POKEY's bus as a
  key held, 2 s and the warning: the speaker's doom from 26.09 s, 23.53 s
  before, measured); bench 2: `mem-xe-scr7c` (the stuck range from $2A00,
  the page above `TSTART`: the image two pages longer put its BSS page at
  $2800, inside the old $2800-$3FFF).

### The fixed signals on the speaker too (the signals' Task 16b)

The design's G7, every sound on both outputs at once: the suite's codes,
the charge, the doom and the notice were already on the console speaker
too (`report.asm`'s `delay`, about 980 Hz). Four of the fixed signals
that were POKEY's alone now play there too, each with POKEY's and each
writing CONSOL with its key bits (0-2) clear, so no key reads pressed
(the suite's stuck-stick pews then, `stuck.asm`, gone since the
three-ways plan's Task 8, the design's row 9, were still POKEY's alone:
that row's change is the dead test's, phase 1):

| Signal (the design's row) | Where | On the speaker |
|---|---|---|
| the start-up chirp (1) | `boot.asm`, `ch_tick` | three ticks: on the chirp's steps whose AUDF's low four bits are 4 (68, 52, 36: 0.04 s apart), the bit is Y's bit 2 inverted for the step's 40 lines (10 flips, about 2 kHz, 2.3 ms); the chirp's POKEY timing unchanged |
| the typing (8) | `report.asm`, `typing` | each click: the bit is X's bit 3 inverted for the click's 80 lines (10 flips, about 980 Hz as the OS's keyclick, 4.6 ms) |
| too little RAM (11) | `boot.asm`, `rm_tone` | 256 flips, one every 36 lines (218 Hz, 0.59 s on; POKEY's note now 0.59 s too, was 0.60), then 37 x 256 lines off. A flips it: `AUD_ON` and `AUD_OFF` differ only in bit 3 (an `.error` keeps it so). Registers only, as before |
| a sector that won't read (12) | `dload.asm`, `dl_spk` (in `dl_in`, which `dl_err`'s two loops call) | the bit is VCOUNT's bit 4: 32-line halves, four periods a frame, about 240 Hz, 9 bytes, nothing counted. The OS's VBI, which runs during the loader and writes $08 to CONSOL each frame (`LDX #$08 / STX CONSOL`: $E80B in the 400/800's rev B OS, $C164 in the XL/XE's), does so at the frame's line 248, VCOUNT 124, where bit 4 is set too, so the tone stays steady; and puts the bit back after the press. A counted 36-line half (as `rm_tone`) needed 17 bytes, and the RAM pieces' loader (`DLFETCH`, 240 bytes) had 14 to page 7's end (`DMARK`); with it 249 |

Where an image has no room, it keeps v0.16's (POKEY's alone): `NOTICKS`
(24 bytes) on `diag-8k-01-ram` and the disk set's copy (14 and 7 bytes
free after the typing's 8), `diag-8k-02-rom` (23 free) and
`diag-8k-memtest` (7): each assembled without it stops at "no screen
block fits in 8K"; `NOSPKERR` on the boot disk's ROM piece (3 free:
"over $1BFF"), so its own copy of the loader, as it loads the next
piece, plays POKEY's alone. `build.py`'s `speaker_report` prints the
lists and stops the build if an image has the chirp or the loader with
neither the speaker's code nor the flag. The checks: `carttest.py`'s
`rep-chirp-spk`, `rep-typing-spk` (the 8k RAM tape; `-xl` the 16k one in
the slot), `rep-needram-spk` (each `-xl`; `spkticks`: n bursts of four
flips or more, each 10 ms at most; `spkaspokey`: a beep with each of
POKEY's notes, within 2 frames and 6%), and `disktest.py`'s
`disk-sector-spk` (`-xl`: the boot's loader on the stub disk) and
`disk-sector-spk-menu` (RAM16's loader, `DLFETCH`, loading the menu's
piece, whose first sector `@MENU` names from the disk's own table:
`piece_sector`; `sectortone`). `disktest.py` takes `('fn', time, f)` now
(the run's `--events`). The row 24 code's quiet before the closer, 1.4 s
(`gs`: ruling R83), is `rep-badload` (and `-xl`).

The new code moved the RAM test's (24 bytes in the cartridge's bank 0,
52 in the 32k+ tape's first part), and with it which of its branches
cross a page (a taken one that does costs a cycle; compared with the
listings of the build before): in bank 0 the march's `bvs mu_w` now
does, so the XL/XE cartridge's RAM summary comes 0.7 s later (test 1
by itself from 61.3 s, was 60.6 s); in the 32k+ tape `mu_w`'s two and
`mu_by`'s no longer do (`ac_by`'s and `ac_pg`'s now do), so a 130XE's
RAM test ends 0.86 s sooner. Measured and moved: `t1-skip-held`'s and
`t1-skip-startstuck`'s START (`T1SKD`, 61.7 s), `rep-passbeep-xe`'s
windows (the charge from 45.45 s) and `rep-items-cap`'s (`RICAP`, the
doom from 71.89 s).

### The signals file

`src/common/signals.txt` holds every sound and colour the programs give,
one row each: the signal grammar's G11, one file for the code's tables,
the guide's tables and the checks' expectations
(`docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`,
"One file for the signals"). `tools/mksignals.py` reads it. `build.py`
runs it before anything is assembled (`signals()`: from `main()`, and
from `mads()`, so a tool that assembles through `build.py`, as
`disktest.py` does, has it too); a row it can't read stops the build,
with the line and why, and so do a guide table that differs from the
file's, a G2 clash on no list and a dead-test code past 31 positions
(below).

**Its form.** Sections in brackets, one row a line; `#` and a blank start
a comment (an RGB value's `#` has none after it); `-` is "none". Lengths
and gaps are in seconds: the tables take the nearest whole unit (256 scan
lines, 16.3 ms).
- `[elements]`, one note a row: name, Hz (POKEY's voice 1), clock (64 or
  15 kHz: AUDCTL bit 0, the dead test's alone), AUDF, the dead test's
  speaker pitch (its speaker loop, POKEY out; `-` it never plays it),
  length, flash colour, the quiet after it (a gap's name, or seconds),
  and the border's colour in that quiet in the suite (`black`, or its
  flash colour held: the notice's `yellow`, R73; `-` for the dead test's
  own, whose border goes back to its status between notes). A
  tune's notes are `name.1`, `name.2`, ... (`charge`, `doom`, `notice`,
  and `marker`, the chip marker's two blips at 780 Hz: the signals' Task
  15), and a shape names the tune. The build checks each Hz against its clock
  and AUDF, and finds the speaker's AUDF for its pitch, each within 1%.
  The two programs' closers are two elements: `closer` (the suite's, 220
  Hz at 64 kHz) and `closer15` (the dead test's at 15 kHz, plan call P5;
  213 Hz on its speaker).
- `[gaps]`: G6's `g1` (0.2 s), `g3` (0.6) and `g7` (1.4), the suite's
  `gs` (1.4), and the tunes' own: `gc`, the charge's 0.03, and `gd`,
  doom's 0.1. `g3` and `g7` are the codes' (a shape's `/4` and its gaps
  between where and what and before the closer; the dead test's gap
  kinds); `gs` the suite's 1.4 s (between where and what, before the
  closer and after it: `report.asm`'s `run`), its own so `grouping.v16`
  can give the suite back v0.16's 1 s (its 0.8 s wait after a note's 0.2)
  where it gives the dead test 0.2 s; doom's 1.4 s after it and the
  notice's are their own (`1.4`), so `grouping.v16`, which makes `g3`
  and `g7` 0.2 s, leaves them.
- `[colours]`: name, Atari value, RGB (the MiSTer's NTSC palette, as the
  guide's swatches: `tools/docshots.py`), brightness (the value's low
  bits: checked). Then the parts' rows (the flow-first plan's Task 3, d3
  Task 17's table): `part NAME flash crumb`, two colour names each: the
  part's own colour (OS $0E, PIA $AC, POKEY $4A, ANTIC $86, GTIA $68, RAM
  the red flash) and its crumb, the border while its test runs (the
  flash's hue at brightness 4: OS $04, PIA $A4, POKEY $44, ANTIC $84,
  GTIA $64; RAM $30, the darkest red, as red $34 is a fault: the plan's
  question to Mike, its recommendation until he answers, one row).
  `build/signals.asm` gets `PC_<PART>` and `CRUMB_<PART>`, `signals.json`
  `parts`, the guide's "The crumbs" table `{PART.flash.value}`,
  `{PART.crumb.rgb}` and the like; `mksignals.py --crumbs` (the build;
  `deadtest.py --static`) stops on a crumb that is a status colour
  (`STATUS`: green, yellow, red, orange, purple) or another part's.
- `[codes]`, columns split by `|`: the design's rows 1-14 and 20-32 (id,
  meaning, shape, status colour, part, phrase, screen text, serial text,
  images). The shape is what plays, as built: element and tune names in
  order (`long*n`, `short*d+1`; `short*d+1/4`, in fours, G5: `g3`'s quiet
  after each fourth note with more after it); a gap's name, the quiet
  after the note before it in its place; `+0.8`, that much more quiet (the suite's
  `WAITMS 800` after a bad image's long beep, row 24); `pause`, the dead
  test's silent position.
  `dead: ...; suite: ...` where the dead test (`show.asm`) and the suite
  (`report.asm`) play it differently, a program's parameters before its
  colon (`dead n=1..3 d=0..7: doom long*n/4 g7 short*d+1/4 g7 closer15
  pause*3`).
  `(...)` is a sound no table makes yet (the chirp, the typing, the pews,
  the too-little-RAM and sector tones), `-` silence. `{...}` says how a
  program plays several faults of the row together (G2 tries them): what
  is inside plays once for each value of the parameters its own names
  use, in rising order, and what is outside once. The suite's RAM report,
  `doom {long*n/4 gs short*d+1/4 gs closer gs}`: doom, then each bad bit
  an item, its bank's long beeps, its short beeps, its closer (G13; the
  signals' Task 16a); test 1, `doom {marker rlong*2 gs rshort*i/4 gs
  closer gs}`; the final result, `doom {long*n/4 gs closer gs}`: each bad
  bank n long and its closer. A shape with none plays one fault a round
  (the dead test: the first).
- `[alternates]`, columns split by `|`: v0.16's sounds, kept by name
  (Mike's answer 15; the design's "Keeping v0.16's sounds"). One value a
  row, an alternate taking several: its name (`closer.v16`), what it
  replaces (an element's column, `closer15.length`; a code's, `7.shape`;
  a gap's, `g7.seconds`; or `code`, where the code keeps v0.16's way
  under the flag, which the value names) and v0.16's value. There are
  eight: Task 13's sounds, `closer.v16` (the closer 0.6 s; the dead
  test's back at 220 Hz on 64 kHz, its speaker's AUDF 144),
  `doomgap.v16` (0.41 s after doom), `passbeep.v16` (the pass beep per
  bank 438 Hz, 0.6 s) and `notcomplete.v16` (the start-up chirp for "not
  complete": `code`); and Task 15's dead-test codes, `chipcodes.v16`
  (rows 25-29's shapes with no marker, the OS three short for any part,
  GTIA ANTIC's: `code`, `show.asm`'s `V16_CHIP`), `grouping.v16` (`g3`
  and `g7` 0.2 s: every count straight, one gap for every job; `code`,
  `V16_GROUP`) and `bank1noram.v16` (row 21 as bank 1 D0: `code`,
  `V16_NORAM`). Each takes its own rows or gaps, so any set of them
  makes the expectations the code plays (`chipcodes.v16`'s shapes keep
  `/4` and `g7`, which `grouping.v16` makes straight). Task 16a's, the
  suite's: `chipcodes.v16` also takes rows 26-29's suite shapes (no
  marker, GTIA ANTIC's) and row 30's (test 1's items one item, one long:
  `report.asm`'s `rp_grp`); `grouping.v16` also takes `gs` (1.0 s) and
  row 20's shape (a RAM bank's bits one item; and no four a round);
  `final.v16` row 31's (one long, each bad bank's number short). The
  suite's shapes keep `/4` and `gs`, so with `grouping.v16` taken too
  they are v0.16's to the frame (`--signals v16`).
- `[guide]`, columns split by `|`: the guide's tables, one row a line:
  the table's name (`colours`, `beepcode`, `deadcode`, `suitecode`) and its cells as
  the guide shows them, the head first. A value in `{...}` comes from the
  sections above: `{long.length}`, `{doom.3.after}` (as written, a gap's
  seconds), `{long.hz~440}` (the guide's round figure: within 1% of the
  element's Hz, or the build stops), `{green.rgb}`, `{26.dead.rshort}`
  (how many of that element's notes the row plays in that program),
  `{27.dead.rlong/4}` (that count in fours, `4 + 2`) and `{20.dead.n}`
  (a parameter's range, `1-3`).

**What it makes.**
- `build/signals.asm`: the tone tables as MADS macros, which
  `report.asm` (`tt_frq SG_TT_FRQ`, and `tt_col`, `tt_len`, `tt_gap`)
  and `show.asm` (`sk_frq`, `sk_ctl`, `sk_col`, `sk_lnl`/`sk_lnh`,
  `sk_gpl`/`sk_gph`, `sp_gq`, the speaker's `SG_SPKK` lines and
  `SG_SPK_PAUSE`) include, and `SG_TT_HOLD` and `SG_TT_HOLDE`, the first
  of the suite's kinds whose quiet keeps its colour and the one past the
  last (one run: `tone` compares the kind with them), and `SG_SU_G3L` and
  `SG_SU_GSL`, `run`'s quiet beyond a note's own (scan lines: `g3`'s and
  `gs`'s units less `g1`'s, x 256); none of them is written by hand. Which
  elements each program's table holds, in the order its code numbers the
  kinds, and which only under `RPSYS`, `RPNOTE` or `RPMARK` (each with
  the ones before it), is the layout,
  `mksignals.py`'s `SUITE` and `DEAD`; each program's first table macro
  checks the code's `T_*` numbers against it (`.error`). A layout's
  `ELEMENT/GAP` is a kind of its own: that element with that gap after
  it (`long/g7`, `short/g3`: the dead test's gap kinds, the signals' Task
  15; made after the codes are expanded, so a shape names notes and gaps,
  never these). `DEAD` is v0.16's 14 kinds, `DEAD_STD`, then the
  marker's two and the six gap kinds. The speaker's
  lines jump to `sq_t<AUDF>`, the tone block `show.asm` keeps for each
  speaker pitch (`sq_t149 SPKTONE 149`): a pitch with no block stops the
  build. The dead test's lengths are the joined timer's counts at the
  note's clock (units x 1042 - 1 at 64 kHz, x 256 - 1 at 15 kHz), its
  gaps at 15 kHz (units x 256 - 1, none 0), the speaker's quiet half
  units. The 8K standalone's tables (`SG_STD_*`, `show.asm` under `.ifdef
  STANDALONE`) are made from the file too, with the alternates it always
  takes, `mksignals.py`'s `STANDALONE`: `closer.v16`, `doomgap.v16`,
  `passbeep.v16`, `chipcodes.v16`, `grouping.v16` and `bank1noram.v16`
  (no room for the longer closer's code or the new codes), in
  `DEAD_STD`'s table, every note and gap at 64 kHz (x 1042 - 1, as its
  `TIMERX` counts), its flags `SG_STD_<NAME>_V16` (`show.asm` takes
  v0.16's code by them); no table is written by hand anywhere now. `hw.asm`'s `F_*` names stay for the code that
  plays a tone itself (`boot.asm`, the disk loader, the keyboard test's
  click). `defs.asm` includes the file (`report.asm` takes its macros
  from there), so every part of a one-load image sees the alternates'
  flags (`NOTICE`), not only the part with the table.
- `build/signals.json`: the elements, the gaps, the colours, and every
  code expanded for each program and parameter value: its notes,
  `[Hz, s, quiet after it]` (POKEY's), the speaker's (the dead test's
  speaker loop at its pitches; the suite's at its one pitch, about 981
  Hz), and the dead test's positions (its notes and pauses, Y bits 1-5);
  with the file's md5, the alternates this build takes (`taken`) and the
  file's (`alternates`), the tables' layout (`tables`: each kind's
  element and condition, `SUITE` and `DEAD`), and the 8K standalone's
  elements with its alternates (`standalone`).
- The checks' expectations, by way of the JSON: `carttest.py`'s
  `sig_notes(code, prog, **params)` (`sig_notes(20, 'dead', n=2, d=4)`;
  with no program, either's where both play the same notes: `sig_notes(3)`,
  the charge), `sig_speaker` and `sig_beeps` (`{Hz: count}`, as
  `deadtest.py`'s `beeps()` counts the speaker), `sig_span` (a code's
  length, so a window follows the file: `deadtest.py`'s `round1`, the
  end of a window over a dead-test code's first round), `sig_audf`, and
  `sig_sound` (a code whose sound an alternate took out of the tables).
  The code-sound checks (`beep-*`, `code-*`, the `spk-*` that hear a
  code, `rep-*`, `t1-32k-xl-pia-a1h-8`) take theirs from it, never by
  hand. `sig-json`
  (`carttest.py`; a check with no run, `one()`'s image `None`) wants the
  JSON made from `signals.txt` as it is now, with every row.

The proof that the tables are made exactly: the build with them made
from the file gave every image md5-identical to the hand tables' build
(the signals' Task 14a: the 30 release files and 196 images in `build/`;
again in Task 14b, the standalone's tables from the alternates
included, 245 files, the standalone 763fc278).

**The guide's tables** (the signals' Task 14b). Three tables in
`docs/USER-GUIDE.md` are the file's `[guide]`, each between
`<!-- signals: NAME -->` and `<!-- /signals: NAME -->` (a blank line, the
table, a blank line, so no renderer takes a marker for a row): the
colours (`colours`), the beep code (`beepcode`) and the dead test's codes
(`deadcode`). `build.py` stops when one differs from what the file makes
(`mksignals.py --guide docs/USER-GUIDE.md --check`); edit the file, then
`python tools/mksignals.py --guide docs/USER-GUIDE.md --write`. Made
first from the guide's own tables, letter for letter. The guide is
checked against the file as it is, with no alternate: it describes the
release.

**G2 and the positions** (`mksignals.py --g2`, `--positions`; `build.py`
runs both, `deadtest.py --static` too).
- G2, "no two messages share a rhythm": a rhythm is a message's notes'
  lengths in order (G1: counts and lengths; pitch, colour and the quiet
  between notes aside); a message is a code row with its parameters (the
  same row and values in both programs is one where both play it alike;
  where they play it apart, one a program, `prog=dead` and `prog=suite`
  among its parameters: rows 26-29 since the signals' Task 15, the dead
  test's with the marker, and a selector may fix it, `S('28',
  prog='suite')`, so the suite's v0.16 clash can't excuse the dead
  test's), or two faults of a row
  with `{...}` played together (every set of two: 2,072 now, a bank's two
  bits, two banks, test 1's two items, the final's two banks). Rows 5
  and 6 (doom alone, the closer alone) are parts, not messages. Two may
  share only on a list's entry, one message on each side. A side is a
  list of selectors, `S(ROW, 'L:S', PARAM=VALUE...)`: a row's messages
  with the values it fixes (`S('31', n=1)`; `ROW*`, its several faults)
  and what each says, L long beeps and S short counted from its own
  parameters (`'1:d+1'`; several faults: their longs, one bank, and their
  shorts summed). The two must say the same, so a shape that loses or
  gains a count plays one message's rhythm for another's and is a clash
  on no list. An entry allows pairs across rows only; two messages of
  one row (a row and its several faults) share only on an entry marked
  `OWN`. The entries: `G2_SHARED`, the pairs on purpose (rows 21, 24
  and 31 for bank 1; and, ruling R78, bank 1's bit d with the zero
  page's and the stack's, rows 20 with n=1, 22 and 23: the zero page and
  the stack are bank 1's RAM, the screen and the words say which page),
  and `G2_V16`, v0.16's own clashes, each with the task that ends it:
  empty since the signals' Task 16a (Task 15 ended the dead test's; 16a
  the suite's: its chips' marker and GTIA's two short, test 1's marker,
  each fault an item with its own closer). Rows 25 and 30 no longer
  share: row 30's where is two (test 1's items aren't the OS parts). The
  lists are checked
  against the file: a row, a parameter or a count it doesn't have stops
  the build. An entry no clash uses is printed "no longer: take it off".
  The design's tries are run and printed: bit D4 alone against D3 and D0;
  every set of two bad banks; the PIA, POKEY and ANTIC with their marker
  taken out against the suite's banks 4, 6 and 7 D0 (they must match:
  only the marker tells them apart; `MARKER`'s tune, `marker`, two notes
  since the signals' Task 15); "n passed" against the notice; doom's
  last note and a long beep against two longs.
- The positions: every dead-test code within 31 tune positions (Y bits
  1-5, notes and pauses: `skind`); the longest is printed (18: bank 3,
  D7, and GTIA's). And every note a dead-test code plays has its kind in
  `DEAD`'s table, its element with its quiet (the gaps are kinds: a code
  that wants a gap no kind has stops the build).

**The alternates** (`[alternates]`; the signals' Task 14b).
- `python tools/build.py --signals v16 --nodeploy` takes every one,
  `--signal closer=v16` one (repeatable). The tables, the flags and
  `build/signals.json` follow (so the checks expect v0.16's sounds there:
  "a v16 build is checked against v16's sounds"); G2 and the guide stay
  the release's. The build prints what it takes (`signals_report`).
- `build/signals.asm` holds this build's tables and flags,
  `SG_<NAME>_V16 = 0|1` for every alternate, and under `.ifdef SG_ALT`
  every alternate's. A table-only alternate changes the tables alone;
  one that changes code keeps both ways under its flag: `closer.v16`'s
  speaker tone block (`sq_t144` in `sq_t149`'s place, `show.asm`) and
  `notcomplete.v16`'s chirp (`defs.asm`'s `NOTICE`, its other way, also
  `NONOTE`'s now: `partial` plays `NOTICE` in every image; `report.asm`
  leaves the notice's kinds out, no `RPNOTE`; `note_report` prints the
  chirp everywhere); the dead test's codes (`show.asm`'s `V16_CHIP`,
  `V16_GROUP`, `V16_NORAM`: `skr`, `SKLONG`, `sk_k`, `SXLONG`, `sk_kr`,
  `skf` keep v0.16's code under them, byte for byte the standalone's).
- **The rot check:** every build assembles the show bank and the
  cartridge's banks 1 and 0 with `SG_ALT` (`build.py`'s `rot()`, into
  `build/scratch/v16-dead6`, `v16-cart8m-sysa` and `v16-cart8m-ram`:
  three programs, not a second build; bank 0, since the signals' Task
  16b, for the RAM's report, `RPRAM` with `CHIPCK`: `grouping.v16`'s way
  into `rp_grp` from `rg_ram` and `rp_have`'s test for the chips, which
  bank 1 doesn't have), so an alternate that no longer assembles (a kind
  renumbered, a tone block gone) stops the build; the 8K standalone
  takes its six on every build anyway.
- Run once (the signals' Task 14b, on the v16 build): Task 13's checks
  (`beep-closer`, `beep-doomgap`, `spk-closer`, `rep-passbeep`,
  `rep-closer`, `rep-notice`, their `-xl` twins and
  `t1-32k-xl-pia-a1h-8`), with the default's expectations, all fail with
  v0.16's sounds; the 52 checks Task 13 rewrote, in their form before it
  (72d0227's `deadtest.py` and `carttest.py`), pass. With the v16 build's
  own expectations the checks whose sounds come from the file pass
  (`beep-closer`, `beep-doomgap`, `rep-closer`, with `-xl`, `beep-pass`);
  four keep a window or a pin set by hand for the new lengths and fail
  there (`beep-b2d4`'s window, `spk-closer`'s, `rep-passbeep`'s AUDF1 72
  pin, `rep-notice`). A code whose sound an alternate the build took
  makes no table (`notcomplete.v16`: row 7 the chirp) gets, from
  `sig_expand`, notes no run plays: that check fails, and the checks
  still load.
- Run again in the signals' Task 15, which took those windows and pins
  from the file too (`round1` and `sig_span` for the windows, `sig_audf`
  for `rep-passbeep`'s pin, `sig_sound` for `rep-notice`, `-xl` and
  `t1-32k-xl-pia-a1h-8`, which hear the chirp where `notcomplete.v16`
  took the notice out): on the `--signals v16` build every `beep-*`,
  `code-*`, `spk-code-*`, `spk-closer`, `spk-t4dead-fault`,
  `spk-pokeylate-fault`, `go-pia-late` and `rep-*` check passes with that
  build's own expectations, and each of Task 15's three alternates alone
  passes the 18 code checks with its own.

**The tables as built (ruling R75):** `deadtest.py --static`'s
`static_tables` reads them and compares them, unit for unit, with
`build/signals.json`: the suite's `tt_frq`, `tt_col`, `tt_len` and
`tt_gap` in every image `build.py` assembled (`build/assembled.txt`) that
has them (35: from each listing, the `SG_TT_*` expansion, its values
against the bytes MADS shows), and from the bytes the show bank's
`sk_*`, `sk_ctl`, `sp_gq` and `SG_SPKK` lines (each kind's periods by
`SPKK`'s sum, its jump to `sq_t<AUDF>`) and the standalone's `sk_*`
(against the JSON's `standalone` elements). A one-unit drift, which
`notes()`' 2 frames can't see, fails here.

## Memory and byte budgets

- **BSS** is one page right after the image (`src/common/vars.asm` has the
  map): untested by the RAM test, and the only RAM trusted before low RAM
  passes. The cartridge's is at $0800; the 32k+ image keeps it inside the
  image, below $4000.
- **The screen** is a 1K block (40×24 text at $000-$3BF, the display list
  at $3C0), found by testing candidates: just above the program, then the
  top 1K of each 16K bank.
- **8K images** (the 8k tapes, `diag-8k-memtest`, the 8k RAM tape's
  stage 1) load at $0800 and must end by $1AFE (the sum), with BSS at
  $1B00 and the screen at $1C00-$1FFF. Since the three-ways plan's Task 8
  each but the sound tape is in parts ([The 8K tapes in
  parts](#the-8k-tapes-in-parts-three-ways-the-three-ways-plans-task-8)):
  its start part has the boot, its program everything else, and the block
  in low RAM ($0480-$07FF: 838 of 896 bytes a tape's, 865 a disk's) the
  start test and the next part's loader. The programs' room, bytes free:
  `diag-8k-01-ram` 86, `-02-rom` 576, `-03-input` 273, `-04-ports` 917,
  `-06-video` 504, `diag-8k-memtest` 84 (their `.error`s stop the build
  when one runs into the BSS page); the sound tape, one part, 38. Ways
  that have made room before: shorter strings, inlining a routine called
  once, tail calls (`jmp` for `jsr`/`rts`), and leaving out of a format
  what it can't use. `diag-8k-memtest` builds with `BAREVC`: no room for
  the counted sweep (D3's FX3), so the old one stays there
  (`diag-8k-03-input` did until the flow-first plan's Task 19: its frames
  counted now). (`FIREONLY` and `NOSHORT`, which it had for want of room,
  are gone with Task 8.)
  The boot disk's RAM8 ($0900-$1BFF, 17 bytes left after the three-ways
  plan's Task 7 moved its summary out and its start test in: the next
  room there is `ownram` and `pagetest.asm`, 266 bytes, into SUM8), its
  VIDEO piece (18) and the page-7 loader (the longest copy, `DLFETCH`:
  RAM16's and SOUND's, 252 of its 254 bytes) are close too. Five 8K
  images and RAM8 have no room for D3's FX9 (`PIACHK`, about 190 bytes: `build.py`'s
  `NOPIA`); the cartridge's long memory test is built without it (two
  banks now, so room is no longer why: its PIA-bad end, R72, was never
  the cartridge's, and its sticks go by its suite's status, `INSTKP`); the
  boot disk's ROM piece has 695 bytes free since the three-ways plan's
  Task 7 (test 1's result is CONSOLE's; `NOXLREPL` is all it keeps).
  `diag-8k-01-ram`, `diag-8k-02-rom` and `diag-8k-memtest` are built
  without the chirp's ticks on the speaker (`NOTICKS`, 24 bytes: they had
  no room while they were one part; their start parts have it now, as the
  ROM, input and video programs have for `PIACHK`, the new codes and the
  notice: Task 8 changed only the reads).
- **The 130XE window:** a 130XE switches its extra banks in at
  $4000-$7FFF, so the code and BSS that test them must be below $4000.
- **The XL/XE self-test ROM** appears at $5000-$57FF when PORTB bit 7 is 0:
  a screen there must be off while the ROM test reads it.

## The rules the code keeps

These came from the author's direction over the sessions:
- **Colour and beeps first**, text only after the screen is proven. Every
  flash has a beep, so a result reads by eye or by ear.
- **No timeouts and no timers** after boot: every question and every
  result waits for as long as it takes. A sound being asked about repeats
  until the answer. The one exception (Mike's call, 2026-11-16): the RAM
  summary where the ROM test comes next goes on after its code has played
  three times, so a machine left alone runs on; a press stops the count.
- **Two keys for everything:** each action has a console key and a
  keyboard key (R, T/SELECT, F/OPTION, any other key), so one dead key
  never traps you. "Any key" means any key, START included.
- **R only where there is no menu:** a menu picks a test again, so it needs
  no re-test key.
- **Each format carries only the code it can run:** the RAM builds are as
  small as they can be; the cartridge may have extras (the RAM under it,
  the sampled "hello" in its own bank).
- **The same numbers everywhere:** 0 RAM, 1 ROMs, 2 keyboard, 3 console
  keys, 4 joysticks, 5 paddles, 6 POKEY, 7 GTIA/ANTIC, 8 the results, 9 the
  long memory test.
- **A test relies only on what was proven before it:** RAM before anything
  runs from it, the keyboard before a question is asked.
- **Comments say why**, not what the instruction does.

## Source layout

| Path | What |
|---|---|
| `src/common/` | shared: `boot.asm` (alive, checksum, low RAM, size probe), `part1.asm` (an 8K tape's start part), `low.asm` (its block for low RAM: the next part's loader and the start test) and `lscreen.asm` (the screen's shadows before that loader), `dsum.asm` (a later part's or a disk piece's own sum), `display.asm` (screen prerequisites), `report.asm` (the reporter and keys), `screen.asm`, `info.asm`, `ramtest.asm`, `pagetest.asm` (a program's own RAM, page by page), `xlram.asm` (RAM under the OS, 130XE banks; `osoff`, the OS out with port B checked as a live port: D3's FX9), `chipchk.asm` and `piachk.asm` (the cartridge's chip probes after its RAM test, in the chips' bank, test 2's since BB1: D3's FX5; `piachk` also before a tape's or a disk's machine line: FX9; the cartridge's boot runs `P_PIAF` itself: the flow-first plan's Task 7), `inset.asm` and `insamp.asm` (a tape's or disk's start test of its inputs, and the sample of the held ones it shares with the cartridge's `inboot`: `INSTAT`, `INOK`), `p2entry.asm` (a later part's entry: the block in low RAM there and its own sum, else the bad load's code), `vars.asm`, `defs.asm`, `hw.asm`, `name.asm` (the title-bar names), `lib.asm` |
| `src/tape1/` | the RAM test: stage 1 and stage 2 |
| `src/tape2/` | the memory test (`diag-8k-memtest`, `diag-16k-memtest`, the cartridge's) |
| `src/system/` | tests 1-7: `main.asm` builds a program from the tests `WANT_*` picks; one file per test (`t_rom`, `t_kb`, `t_con`, `t_joy`, `t_pad`, `t_pok`, `t_gtia` and `t_gtia2`, its video modes page); `common.asm` the flow, the menu and the end of a tape; `tlist.asm` the order; `kbmap.asm` the keyboard map (`tools/gen_kbmap.py`) |
| `src/cart/` | the cartridge: `romsum.asm` (bank layout, sums), `ldmem.asm` (the long test's loader), `undercart.asm` (the RAM under it), `hello.asm` and `audio/` (the sampled "hello", made by `tools/mkhello.py`) |
| `src/deadtest/` | the dead test (see [The dead test](#the-dead-test)): `main.asm`, `screen0.asm` (the start-up screen: in the standalone after the font), `stageb.asm`, `show.asm`, `spkbank.asm` (the speaker's bank, SPKBK: POKEY out's round), `skind.asm` and `kinds.asm` (the tune's position logic and its kinds, shared by those two), `lineshow.asm` (the two ways to show a ROM-phase line: `KSETUP`, `KTIMER`, `KBEAT`, the plain show's `PSTURN`, and a turn's three ways, `WAYS3` and `FNACT`), `romid/plain.asm` (a plain bank), `romid/rkeys.asm` (the turns' key reader's bank), `probe.asm` (the probes: `P_POKEY0`, `P_TIMER`, `P_TIMER2`, `P_FRAME`, `P_LINE`, `P_PIAF` (the suite's `piachk` and the cartridge's boot use it too); and the waits and checks stage A shares with the suite's `chipchk`: `FRAMESX`, `P_POKEY1`), `console.asm`, `conbank.asm` and `conram.asm` (the serial console: its macros, the console bank, its text), `framemac.asm` and `frame.asm` (the frame kernel), `stagea.asm`, `ramcode.asm`, `chips.asm`, `wordbank.asm` and `speak.asm` (the word banks), `font.txt`, `text.txt`, `words/` (each word's recording, `.wav`, and its bytes, `.bin`; `words.txt`); made by `mkromid.py`: `romcrc8.asm`, `crc32tab.asm`, `romidsym.asm`, `romid.asm`, `romtext.txt` |
| `src/deadtest/romid/` | the 8 Mbit's ROM phase (see [The ROM phase](#the-rom-phase-8-mbit-no-ram)): `common.asm` (the turn list, `RIDGO`, `RIDEND`), `logic.asm` (the read steps, the machine test), `turn.asm` (a display bank), `chips.asm` (the chip checks in registers), `rspeak.asm` (the speech bank; the suite's "hello" after its code since BB1) |
| `src/rommap/` | the ROM map (see [The ROM map](#the-rom-map)): `main.asm`; `pagetab.asm`, its tables, made by `build.py`'s `rommap_tab` |
| `src/common/roms.txt` | the ROM list: every ROM the programs name (see [The ROM list](#the-rom-list)) |
| `src/common/signals.txt` | the signals: every sound and colour, and every code, one row each; the tone tables and the checks' expectations are made from it (see [The signals file](#the-signals-file)) |
| `src/common/romtab.asm` | the known ROMs' CRC32s and names (test 1 and the dead test), from `roms.txt` |
| `src/disk/` | the boot disk's boot sectors (`boot.asm`), loader (`dload.asm`) and the RAM pieces' hand-over to the menu's piece (`ramhand.asm`: RAM16's stage 2 and SUM8, RAM8's summary); the disk set's two-program boot (`setboot.asm`) |
| `src/basic/` | BASCRC: the BASIC listing and the machine code (its disk's boot, and its executable) |
| `tools/` | `build.py`, `mkcas.py`, `mkcar.py`, `mkatr.py` (the disks), `mkbasic.py`, `mkhello.py`, `sim.py`, `controls.py` ([the three ways' checks](#the-three-ways-checks-toolscontrolspy)), `antic.py` (the simulator's picture of a screen with more than text: test 7's modes page), `cycles.py` (`sim.py --cycles`: the 6502 and ANTIC cycle by cycle, the cycle trace's writer and reader, and the lockstep's pipe to the A8PicoCart fork's bus sim, `sim.py --pico`, see [Cycle-exact mode](#cycle-exact-mode)), `cyclestest.py` (its checks), `cosimproof.py` and `cosimtable.py` (the lockstep run against the A8PicoCart fork's hardware log, row by row, on the bench, and its table: [the proof](#cycle-exact-mode)), `cyclecompare.py` (two cycle traces compared cycle for cycle) and `ghdl/` (the MiSTer fault core's cycle dump in GHDL and its runs on a bench server: the cross-check `sim.py --cycles` was held against; its two `.vhd` files, `tb_cycledump.vhd` and `cyc_probe_pkg.vhd`, are derived from Mark Watson's Atari800 core and are under his terms, non-commercial use only, not the MIT license: `LICENSE` has his notice), `disktest.py` (the boot disk's checks), `carttest.py` (a cartridge over RAM, the slot read, the long test's fixes), `deadtest.py` (the dead test's checks), `rommaptest.py` (the ROM map's), `suitepool.py` (the suites' checks several at once), `allsuites.py` (every suite at once), `simpool.py` and `simremote.py` (the bench's shared slots, here and on other machines), `bench.py` (the suites on the bench's hub), `mkfont.py`, `mkdtext.py`, `mkromid.py` (the ROM list's tables), `mkrread.py` (the ROM phase's read banks), `mksignals.py` (the tone tables and the checks' expectations, from `signals.txt`), `mkvoice.py` (the words' recordings, Kokoro's: outside the build), `mkwords.py` (the words' bytes), `docshots.py`, `gen_kbmap.py` |
| `cassettes/`, `disks/` (the boot disk, the 16k memtest's, BASCRC's), `disk-set/` (the 8k tapes as disks), `carts/` | the release files |
| `docs/design/Atari-diag-cassette-scope.md` | the design: constraints, feedback, sets, the ROM table, open items |
| `docs/design/Atari-diag-disk-scope.md` | the disk set's design (and, at the tag `v0.11`, the executables') |
| `docs/design/Atari-diag-boot-disk-scope.md` | the boot disk's design |
| `docs/design/cycle-trace-format.md` | the cycle trace's format (`sim.py --cycletrace`), byte by byte, for the co-sim's other side, and the lockstep's pipe (`sim.py --pico`): which cycles ask, and the answer |

## The simulator

`tools/sim.py` runs a program on a cycle-timed 6502 (py65), with 114
cycles a scan line and a floating bus. It models:
- the cassette boot, and later stages read through a stand-in for SIOV;
  a `.xex` loaded as DOS loads it (`--memlo`); a `.car` (AtariMax 1 MB:
  type 75 starts in bank 0, type 42 in bank 127; and the 128K of v0.15's
  cartridge, type 41, which the build no longer makes), with the bank
  switches and the cartridge switching itself off; an `.atr`
  (the OS's disk boot, disk reads through SIOV at an 810's pace, a sector
  that fails with `--diskerr SECTOR[:TIMES]` (a tape record a later part's
  loader reads: `--taperr N`, the Nth fails once, a timeout, and the tape
  is then played again from that loader's first read, as the part's own
  `-partN` file put in by hand), and the OS's own VBI doing
  its shadow copies)
- RAMTOP as the OS sizes it (`--ram`), XL/XE banking (`--xl`), the 130XE
  (`--xe`, `--xejunk` for extended RAM full of random bytes as at
  power-on), the self-test ROM
- RAM faults: stuck bits (`--stuck`, given more than once for several:
  a bank's two bits, or main RAM and a 130XE bank, `xN`), flaky bits (`--flaky
  BANK:BIT:P[:FROM]`: wrong with chance P a read, from FROM s on), mirrored
  banks (`--mirror`), an address line that doesn't reach the RAM in a
  range (`--ramalias LO-HI:LINE`: A<LINE> reads 0 there, so pages answer
  for each other), a refresh fault (`--leak LO-HI:SECS`: a page there
  reads $00 once SECS pass with no CPU access to it; keep the screen
  block out, ANTIC's reads aren't modelled)
- the VBI, the keyboard (`--key SECS`, `--kb CODE:SECS[:HOLD]`), console
  keys (`--con KEY:SECS[:HOLD]`), joystick 1 (`--joy UP|DOWN|LEFT|RIGHT|FIRE:SECS[:HOLD]`;
  `FIRE2`: stick 2's fire, TRIG1; port A read by its pins, as the
  6520's port A reads: a held direction reads 0 whatever DDRA and the
  output register hold, an output's pull-up losing to the stick's switch
  to ground, so the dead test sees the sticks with bank 3's mask in DDRA:
  the flow-first plan's Task 4; Altirra's `pia.cpp` reads it so, the
  Sources list in `docs/design/atari-rom-sockets.md`),
  paddles, POKEY's interrupt latches
- real OS and BASIC ROMs (`--osrom`, `--basic`), or made-up ROM bytes
  without them; `--forge` gives the made-up 400/800 OS chips chosen CRC32s;
  `--xegs` is an XE Game System, an XL/XE whose $A000-$BFFF reads a
  cartridge, else BASIC (PORTB bit 1 = 0), else the game (bit 6 = 0),
  else RAM: `--osrom` takes its 32K chip (`--xegs --osrom @D50260D1` in
  the checks), or the 16K OS with `--basic` and `--game`, the parts;
  `--gamepoke ADDR=VAL,...` changes game bytes; `--floatnoise` makes
  the empty bus below $C000 (above `--ram`) read a random byte each
  read;
  `--slot` puts `--basic` in an XL/XE's slot as a cartridge (TRIG3 = 1,
  PORTB can't switch it out); `--dmabus` makes the empty bus at
  $A000-$BFFF on a 400/800 read $00 while ANTIC's DMA is on
- the chips not there (`--nopia`, `--nopokey`, `--nogtia`; D3 Task 1):
  each one's page reads the machine's own empty bus: a 400/800's
  `--emptyread` (by default the address's high byte, $D3, $D2 or $D0), an
  XL/XE's $FF (its pull-ups), a 130XE's (`--xe`) a random byte each read,
  from `--seed`. The fault core's empty read with a fault on
  (`fault_inject.vhd:782-784`, `:809-815`) is $FF on the 64K XL/XE, and
  random on the 130XE setting (`fault_config.vhd:165-166`) and on the
  400/800 ("Like hardware": `--emptyread noise`, the checks' `BUS800`).
  The 400/800's default here, the address's high byte, is the simulator's
  own floating bus, kept from before. Writes there are kept and logged
  nowhere. `--nogtia` takes CONSOL, TRIG0-3, the collisions and the PAL
  flag, and the speaker is silent; the text screen still draws here,
  though the core's goes blank. `--nogtiaat SECS` (D3's FX5, ruling R56)
  is the same from SECS on: GTIA out after the suite's RAM test, so a
  random CONSOL can't press START first, as `--nopokeyat` for POKEY
- a console key's contact bouncing (`--conbounce KEY:SECS:MS`, the
  flow-first plan's Task 14, review I1): for MS ms from SECS each CONSOL
  read finds that key's line the other way from the read before (down
  first), so two reads a few cycles apart disagree; after, as `--con`
  has it (`in-bounce-select*`)
- the inputs the fault scout found unmodelled (the three-ways plan's Task
  2; `docs/superpowers/specs/2026-12-19-fault-core-scout.md`): stick 2's
  directions (`--joy S2UP|S2DOWN|S2LEFT|S2RIGHT:SECS[:HOLD]`, PORTA bits
  4-7); a worn stick, as the fault core's (`--joybounce PORT:MS`: a
  pressed contact of that port opens at random, each line for itself, the
  choice new every MS ms, a power of two from 1 to 128; it never presses
  by itself; the choice comes from the time alone, so a run's other noise
  is as without it); SHIFT, CONTROL or BREAK alone (`--kb
  SHIFT|CONTROL|BREAK:SECS[:HOLD]`: SKSTAT bit 3; bit 7 of the KBCODE that
  comes meanwhile; IRQST's BREAK bit at its press); the keyboard dead
  with POKEY answering (`--kbdead`: no key press ever comes) and the
  console keys dead with GTIA answering (`--condead`: no `--con` or
  `--pick` press; fire is not theirs)
- a press when the screen says so (`--on COND ACTIONS`, given again for
  each step of a walk, each waiting for the one before; the three-ways
  plan's ruling T2-2): COND is `[~][!]TEXT[&&[!]TEXT..][@SECS]`: each TEXT in the screen's
  text at three looks running, 0.1 s apart (`!`: not there), no sound
  write and no screen-off write in the second before (`~`: not asked),
  and SECS more; ACTIONS `KB:CODE`, `CON:KEY`, `JOY:DIR` each `[:HOLD]`
  (0.5 s), with commas, or `-` (a place the walk passes). Each prints `on
  N: SECS s COND` and the screen then and 1 s later; `--onend SECS` stops
  the run SECS after the last. `--pot VAL`: POT0-7 read VAL, a paddle in
  every port (test 5's open-input check and its skip told apart)
- GTIA's collisions: P0PF-P3PF read $04, PF2's bit, once that player's
  GRAFPn is written nonzero with ANTIC's DMA on (every screen here is
  ANTIC mode 2 text, which is hi-res: Altirra's `gtia.cpp`, its sprite
  `Detect` with the hires mask, and the fault core's `gtia.vhdl`, its
  high-res case's `active_pf2_collision_live`, both report a lit hi-res
  pixel as PF2); 0 after HITCLR; `--gtiadead` 0 always. Before D3's R56
  they read $0F (any nonzero did for the dead test's check)
- port B's pins on an XL/XE (`pins()`; the D3 plan's call P9): each pin
  is the latch's bit where DDRB's is 1, else 1, as the core's PIA drives
  them (`pia.vhdl:420-427`). The pins switch the OS ROM, BASIC, the
  self-test ROM, a 130XE's bank and the XEGS's game, and a PORTB read
  gives them, so a gate that switches the MMU with port B an input is
  seen. Two resets (the flow-first plan's Task 5): by default the
  core's, whose PIA resets the latch and DDRB to $FF (`pia.vhdl:146-153`),
  as the OS leaves them; with `--piareset real` (a `.car` only: a tape,
  a disk or a program starts after the OS's cold start set the PIA) a
  6520's, every register 0 (the R6520 data sheet, p 4), so port B's
  pins are the board's pull-ups and a 1 written to DDRB drives that pin
  low: on a real XL/XE with A1 at 0 from power-on stage B's DDRB writes
  do (the PIA write table, `.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`,
  on disk, not in git).
  The pin log: on an XL/XE a `portb pins: T s $xx` line at power-on
  (naming the machine and the reset) and at each change of the pins,
  with DDRB and the latch; `carttest.py`'s `pb_safe(t0, t1)` reads it
  (`deadtest.py` imports it). The ctl log (`--ctllog`, the flow-first
  plan's Task 7): a `pia ctl: T s CRA $xx CRB $xx` line at power-on and at
  each change of either, bits 0-5 where the PIA decoded the write;
  `carttest.py`'s `ctl_safe(t0, t1)` reads it. `--piaaat ho`: a select
  fault from the dead test's hand-over on. The PIA write log (`--pialog`,
  the flow-first plan's Task 9): every write the CPU makes to
  $D300-$D3FF, as it addresses it (before `--piaa0`/`--piaa1`, and with
  `--nopia` too), gathered by site, a `pia write: bank B $PPPP $D30r: N,
  seconds S1,S2,...` line each (its bank, the instruction's address, the
  register, the count, the whole seconds it wrote in); `deadtest.py`'s
  `pia_writes(t0, t1, allow)` names each site by the bank's labels.
  `--piaglitch SECS[:WHAT]` (Task 9's fix round 2: a PIA with an
  intermittent contact): one misread, at or after SECS, once. WHAT
  `back` (the default): the first read of DDRB within 40 CPU cycles of a
  write of $04 to it (`P_PIAF`'s read-back, never a result kept there)
  reads $00; a `pia glitch: DDRB read $00 (holds $04) at T s (bank B,
  $PC)` line says where it fell (`np-glitch-*`, `pk-glitch`, `ov-glitch*`).
  `store` and `ctl` (the flow-first plan's Task P1): `P_PIAF`'s first read
  of the store (DDRB, `pf_d`), holding anything but $00, reads $00, or its
  first read of PBCTL (`pf_r`), bit 2 clear, reads it set; sim.py tells
  those reads by the CPU's opcode, `LDX` absolute (read with no side
  effect: py65's PC is past it during the operand's read), which no other
  dead-test read of either register uses (the suite's `detect` reads
  PBCTL so, after the dead test); its `pia glitch:` line says `(holds
  $xx)` and which read (`np-glitch-store*`, `np-glitch-ctl*`).
  Not checked on real hardware
- a timer 4 that dies in the middle of a round (`--pokeyt4from SECS`:
  it never runs out from SECS on) and no ANTIC at all (`--noantic`, the
  fault suite's N14: $D400-$D4FF read the machine's empty bus, nothing
  written there is kept or logged, a WSYNC write returns at once, no
  NMI, no picture): the flow-first plan's Task 10, `static_bus`
- a timer 4 that dies for a while (`--pokeyt4dead --pokeyt4until SECS`:
  dead from power-on until SECS, then working), and `--seed N`, which,
  given, also reseeds `--romflaky`'s and `--basicflaky`'s bits (5 +
  104729 N) and `--floatnoise`'s bytes (11 + 7919 N); without it they
  stay at 5 and 11, as before

It prints the screen as text (`--snap`), decodes the beep code, and saves
pictures (`--shot`, `--shoton`). A frame in which the display-list pointer
was written (the dead test picks rows that way) is read row by row from
the pointer as it was at each row; a row whose first line came with
DMACTL's display-list DMA off is blank, as `--shot` draws it (D3 Task 4:
stage A's GTIA check turns its screen on in the frame it sets the pointer,
and the text, and `--font`'s look at it, read the old pointer's junk
there). `--auto` answers the prompts and presses
on at each result as a person would (not at the dead test's pass, which
loops until a press: the checks press `GO8M`); `--menuwalk` runs the menu's tests one
by one. For debugging, `SIM_IMGDIFF=1` lists the image bytes that changed
in RAM, and `SIM_DUMP=LO-HI` dumps memory at the end.

What it can't show: horizontal sprite positions and motion, and ANTIC
going astray when the memory under its display list changes. The other
ANTIC modes and fine scrolling it draws only as a still (`antic.py`, for
the guide's picture of test 7's page 2). Those need the MiSTer or a real
machine. py65 is pure Python, so a run takes minutes (the video test's
screens are slowest).

```
python tools/sim.py build/diag-8k-03-input.cas --auto --until 90
python tools/sim.py build/diag-8k-01-ram.cas --stuck 2:5:1 --until 200
python tools/sim.py build/diag-cart-8mbit.car --ram 0xC000 --kb 3E:1 --snap 14 --until 14
python tools/sim.py build/diag-disk.atr --ram 0x2000 --auto --until 200
```

### Cycle-exact mode

`sim.py --cycles` runs the machine's bus cycle by cycle from power-on, for
the co-sim with the purple-Pico cartridge, which watches every bus cycle
(the design: `docs/superpowers/specs/2026-12-12-atari-pico-cosim-design.md`;
its plan's Tasks 1 to 4, and Task 6's lockstep, below). Every clock is
one bus cycle: the 6502's, ANTIC's, or an idle one of the reset hold.

**The 6502.** Each read and write the CPU makes is one bus cycle, in
order, and so are the cycles a 6502 makes whose data it doesn't use:
- the next byte, read and thrown away, of the implied and accumulator
  modes and the stack's instructions, and the stack read of RTS, RTI,
  PLA, PLP and JSR;
- the zero-page operand, read while X or Y is added (zp,X, zp,Y and
  (zp,X));
- abs,X's, abs,Y's and (zp),Y's read of the address before the carry
  fixes its high byte: a read pays it only when a page is crossed, a
  write and a read-modify-write always;
- a read-modify-write's two writes: the byte as it was read, then the
  new one;
- a taken branch's read of the next instruction in line, and across a
  page its read in the old page;
- RTS's read of the address it pulled.

The table is 64doc ("Documentation for the NMOS 65xx/85xx Instruction
Set", John West and Marko Mäkelä, revision 1.8, 1994; its "6510
Instruction Timing": https://www.nesdev.org/6502_cpu.txt). `tools/cycles.py`
holds:
- `ACCESS`: each documented opcode's cycles, their kinds named in the
  module's docstring (`R fix* +x`: the unfixed address's read, only when
  a page is crossed);
- `Cycle`, the record: `n` (the clock from power-on), `addr`, `rw` (1 a
  read), `data` (the byte written, or the byte the bus carried), `who`
  (`cpu`, `dma` or `idle`);
- `selects(addr, machine)`: S4, S5 and CCTL as the machine decodes them.
  A 400/800 by the address alone (the 400/800 Service Manual's Tables 4-2
  and 4-3). An XL/XE's MMU gives S4 and S5 only while the cartridge holds
  RD4 or RD5 high: on the 800XL Field Service Manual's schematic RD4 and
  RD5 are inputs of the MMU (U3, each with a 1 K pull-down) and S4 and S5 its outputs (the Sources in
  `docs/design/atari-rom-sockets.md`);
- `CycleMPU`: py65's 6502 with every access made a cycle, and with an
  `Antic` its reset, NMI and IRQ sequences;
- `Antic`: ANTIC's cycles, WSYNC, VCOUNT, NMIST and the NMI.

Each cycle goes to the Atari's `cycle_sink` (`None` without `--cycles`).
`--cycles` on its own counts them, and prints a line at the end:

```
cycles: 5369516 bus cycles, clock 0 to 5369515: 5110279 reads, 259237 writes; cpu 4677025, dma 629848, idle 62643
```

**The cycle trace.** `--cycletrace FILE` (with `--cycles`) writes every
cycle to FILE as the run goes, for the co-sim's replay and lockstep and
the fault core cross-check. Its format, byte by byte, is
[docs/design/cycle-trace-format.md](design/cycle-trace-format.md):
- a header: a magic, the version (1), the machine, NTSC, the reset hold
  in clocks, and the `.car`'s file name;
- 8 bytes a cycle: the clock's low 32 bits, the address, the data, and
  R/W, S4, S5, CCTL and who in one byte. S4, S5 and CCTL are as the
  machine decodes them (`selects()`): on an XL/XE no S5 while the
  cartridge is switched off (its RD5 low), and never an S4 (the
  cartridges here are all 8K at `$A000`);
- an end mark when the run's cycles end. A trace without one was cut
  short (a run that ended on an error keeps its records up to there).

It is written every 8,192 cycles, and a reader can follow it while it
grows: `cycles.TraceReader(FILE, follow=True, alive=...)` gives the
`Cycle`s back (and `records()` the selects too). It is about 14.3 MB for
each second of Atari time: 115 MB for an 8 s run.

The clock moves on by one a bus cycle, where py65 adds an instruction's
count at its end. So:
- a register read sees the cycle it happens on;
- DEC abs takes its 6 cycles: py65 1.2.0 counts 3 (its `inst_0xce`), and
  a run without `--cycles` keeps py65's count;
- a dummy read is a read. At `$D5xx` it switches the cartridge's bank,
  since the AtariMax switches on any access there: an `STA $D500,X`
  switches it with its read a cycle before the write. The `cartridge A:`
  line (a bank switched in by a write, with the byte written) still
  lists it: the write of an instruction whose own dummy read just
  switched that bank in is logged. A dummy read of RANDOM takes a
  number.

An undocumented opcode runs as py65 runs it: its opcode fetch is its
only bus cycle, and py65 then steps over one more byte, so two bytes go
by in one cycle. Those are not a 6502's cycles for that opcode. Nothing
here runs one; a program that does isn't cycle-exact from there.

**Power-on and the OS.** The run starts at power-on:
- the reset hold: idle cycles (address `$FFFF`, a read, `$FF`: no select
  of the cartridge's). `--resethold MS` sets it: 35 ms by default on a
  400/800 (the design's 30-40 ms), 300 ms on an XL/XE. The XL's figure
  is worked out, not measured (below);
- the 6502's reset: 7 cycles, the last two `$FFFC` and `$FFFD`;
- the real OS's cold start (`--osrom`), which finds the cartridge
  itself. Rev B on a 400/800 reads `$BFFC`, does `INC $BFFC` (the
  cartridge sees two writes), reads `$BFFC` and `$BFFD`, and jumps
  through `($BFFE)` for a diagnostic cartridge, before it sizes RAM. For
  any other cartridge it sizes RAM (a write to the first byte of each 4K
  up to `$A000`, the cartridge's too), and runs its init and its start.
  Rev 2 on an XL/XE waits about 0.1 s first, reads TRIG3, `$BFFC` and
  `$BFFD`, and sizes RAM a page at a time from `$2800`.

**The XL/XE's reset hold: 0.15 to 1.3 s, 0.3 s typical.** The 800XL
Field Service Manual's schematic has R39 (56 K) charging C49 (47 uF)
into an LS14 (U19), which lets the reset go when the capacitor passes its
rising threshold. The LS14's input feeds the capacitor too while it is
low. The SN74LS14 data sheet (TI, SDLS049) gives:
- the rising threshold: 1.4 V at least, 1.6 V typical, 1.9 V at most;
- the input current at that threshold: 0.14 mA typical, out of the pin;
- the input current at 0.4 V: 0.4 mA at most.

R39 alone gives 0.09 mA at most, so the input's current decides it. Taking
the input as a resistor to about 4.65 V (22 K for the typical current,
10.6 K for the most):

| Case | Threshold | Input current | Hold |
|---|---|---|---|
| Typical | 1.6 V | 0.14 mA at 1.6 V | 0.30 s |
| Shortest | 1.4 V | 0.4 mA at 0.4 V | 0.15 s |
| Longest | 1.9 V | none | 1.26 s |

The default is the typical figure, 300 ms, at the short end of the range:
the co-sim asks whether the Pico is up when the reset ends, and a hold
that is too long would hide a Pico that is late. (The first figure here,
1000 ms, left the input's current out.) C49's own tolerance (an
electrolytic's, often -20% to +50%) moves it as well.

**To measure on a machine** (for Mike, when convenient; nothing here
waits for it):
- an XL's power-on reset hold: from +5 V up to the 6502's RES (pin 40)
  going high, or the Pico's own log of its first bus cycle against its
  boot;
- what the address bus carries on a refresh cycle on a 400/800 (the
  model has the count under a high byte of 0: no select), and during the
  reset hold.

`car_cold()`, `vbi()` and `xitvbv()` (the simulator's shortcuts) are off.
SIOV's stays: it makes no cycles, and the clock skips its time. The PIA
starts as a 6520's reset leaves it (every register 0), and no register is
written before the OS writes it.

**ANTIC** (`cycles.Antic`; NTSC). A scan line is 114 clocks. ANTIC takes:

| Cycle | What | When |
|---|---|---|
| 0 | the missiles' byte | player or missile DMA on (DMACTL bits 3, 2), lines 8-247 |
| 1 | a display list instruction | a mode line's first scan line (DMACTL bit 5) |
| 2-5 | the four players' bytes | player DMA on, lines 8-247 |
| 6, 7 | an LMS's or a jump's address | after its instruction |
| 10-105 | the playfield | below |
| 25-106 | refresh | nine a line, from cycle 25 every 4 |

- **The playfield.** Character names from clock 26, 18 or 10 (narrow,
  normal, wide), every 2 clocks (modes 2-5) or 4 (6, 7), on a mode line's
  first scan line. Each character's data comes 3 clocks after its name,
  on every scan line. A mapped mode's bytes come from clock 28, 20 or 12,
  every 8 (modes 8, 9), 4 (A-C) or 2 (D-F), on the first scan line. The
  fetches span 64, 80 or 96 clocks. None happens on cycle 106 or later
  (the screen address still counts). An instruction with horizontal
  scrolling fetches a width wider, HSCROL / 2 clocks late.
- **Refresh.** A refresh cycle the playfield blocks takes the next free
  cycle (106 at the latest); those blocked while one waits are dropped.
  So a normal mode 2 line's first scan line has one refresh, at cycle 98.
  ANTIC puts its refresh count on the address bus and nothing answers:
  here the count is the low byte under a high byte of 0 (no select of the
  cartridge's), and the data is the bus's last byte on a 400/800, `$FF`
  on an XL/XE.
- **A DMA cycle reads the machine** as the 6502 would: a fetch from
  `$D5xx` switches the cartridge's bank, as on the machine.
- **WSYNC.** The 6502 gets one more cycle after the write. Its next read
  is then held to cycle 105, and repeated on every cycle ANTIC leaves it
  until then (the cartridge sees those reads). A write isn't held. A
  write to WSYNC on cycle 104 or later waits for the next line's 105.
  When ANTIC has the cycle after the write, the next instruction starts
  over at 105.
- **VCOUNT** reads the next line's count from cycle 111. The task's brief
  had "about cycle 110" from memory: both sources say 111.
- **The NMIs.** A DLI on the last scan line of a mode line with bit 7,
  the VBI on line 248: NMIST's bit is set at cycle 7 whatever NMIEN has
  (a DLI clears the VBI's bit, the VBI the DLI's), and with NMIEN's bit
  ANTIC pulls NMI at cycle 8. The 6502 takes it at the first instruction
  boundary on cycle 10 or later, as its 7-cycle sequence through
  `($FFFA)`: the OS's own handler runs, and reads NMIST.
- **IRQ.** POKEY's, as the simulator counts IRQST and IRQEN: taken at an
  instruction boundary while I is clear, through `($FFFE)`. The timers
  are looked at every instruction; the keyboard's and BREAK's, which the
  simulator counts by the scan line, once a line and after an IRQEN
  write. A key or BREAK latches from the line its IRQEN bit went from 0
  to 1, and only a 0 written to that bit lets it go (the AHRM, p 123): a 1
  written over a 1 keeps it (before the three-ways plan's Task 3 fix
  round 2 any IRQEN write let it go, which hid `arm`'s held latch).

**Where each figure comes from:**

| Figure | The Altirra Hardware Reference Manual (2026-01-02 edition) | The fault core's `antic.vhdl` | Altirra 4.40's `antic.cpp` |
|---|---|---|---|
| WSYNC ends at cycle 105; one more cycle first; a write up to cycle 103 ends in its own line | 4.9, pp 77-78 (its first paragraph; "Deadline for writes to WSYNC"; "Bus activity during WSYNC" for the repeated read) | `:1024` (hcount `$D2`, cycle 105: the WSYNC latch reset) | `:1847`, `:2938` |
| VCOUNT's new value reads from cycle 111 | 4.10, p 78 (its second paragraph) | `:1038` (hcount `$DE`: the count stepped just before cycle 111) | |
| The frame's last line: cycle 111 reads one past the end (131), 0 from 112 (Task V1) | 4.10, p 78 ("End-of-frame anomaly") | `:778` (`$106`: cleared on the next ANTIC cycle) | `:1695`-`:1710` (`ReadByte`) |
| Missiles at 0, the instruction at 1, players at 2-5, the address at 6 and 7 | 4.13, pp 86-87 ("P/M DMA timing"); 4.14, p 87 ("Display list DMA") | `:950`-`:995` (its hcount is in half clocks) | `:2926`-`:2933` |
| The playfield's clocks: names from 26, 18 or 10, data 3 later, mapped bytes from 28, 20 or 12 | 4.14, p 88 ("Mapped mode playfield DMA", "Character mode playfield DMA"); 4.11, Table 7 (the rates) | its `antic_dma_clock` | `:2711`-`:2716`, `:3034`-`:3043` |
| Nothing on cycle 106 or later | 4.14, pp 87-88 ("Playfield DMA", "Virtual DMA cycles") | `:1027` | `:2901`-`:2904` |
| Refresh: nine from cycle 25 every 4, one deferred at a time; nothing drives the data bus | 4.14, p 87 ("Memory refresh DMA"); 2.3 ("Memory refresh") | `:1020`, `:1083`-`:1106` | `:2640`-`:2661` |
| The NMI at cycle 8, NMIST at 7, taken from cycle 10 | 4.8, pp 74-75 ("Enabling interrupts", "Reading interrupt status", "DLI timing") | `:1005`-`:1012` | `:2934`-`:2936` |
| Lines 8-247, the VBI on 248 | 4.8, p 74; 4.13, p 86 | `:1006` | |

The manual's DMA charts (its pp 90-96) are drawings; the figures here are
from its text. It isn't in `.superpowers/refs/` (read from
https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf);
Altirra's source is (`altirra/Altirra-4.40-src.7z`).

**Not modelled:** vertical scrolling (an instruction's bit 5), HSCROL
written in the middle of a line, the manual's abnormal playfield DMA
(4.12), the light pen, PAL, the 400/800's SYSTEM RESET key (ANTIC's reset
NMI), an IRQ taking over an NMI's sequence or losing it (4.8), and CLI's
one-instruction delay. A DMACTL write changes the rest of its own line
only by the manual's deadlines (the playfield's start 2 cycles or more
away; the players' cycles the same). The frame's line 0, cycle 0 is
power-on's clock 0 (the chip's counters wake anywhere).

**Chip registers a dummy read meets.** With `--cycles` a dummy read puts
a chip's byte on the bus, so three GTIA reads are the chip's here (a plain
run keeps its own):
- CONSOL (`$D01F`): a 1 in GTIA's latch pulls its line low, the speaker's
  bit 3 too. So it reads `$07` while the latch holds 8 (as the OS leaves
  it) and `$0F` with the latch at 0. A plain run reads `$0F` less the
  keys held.
- `$D015`-`$D01E` (no register) read `$0F`, and TRIG2 (`$D012`) 1.
  Altirra 4.40's `gtia.cpp` (`ReadByte`) and the fault core's
  `gtia.vhdl` agree.

**The cross-check against the fault core** (the plan's Task 3). The
MiSTer Atari800 fault core, run in GHDL, is the reference the cycle
layer was held against: the same OS ROM and cartridge, from the reset's
release, clock for clock.
- **Licence:** `tools/ghdl/`'s two `.vhd` files are not MIT: they are
  derived from Mark Watson's Atari800 core and under his terms,
  non-commercial use only (`LICENSE`, and each file's header).
- **The core's side:** `tools/ghdl/tb_cycledump.vhd`, the core's own
  whole-core bench top with a dump of its bus in the cycle trace format
  (one record a machine cycle: the access `address_decoder` made, its
  selects, or a refresh cycle), and `cyc_probe_pkg.vhd`, its read-only
  taps. `tools/ghdl/cycledump.py` builds and runs it on a bench server,
  on a scratch copy of the core's tree (`~/cosim-ghdl`): the core's repo
  and the servers' `~/faultcore` are not changed. `--zero` starts the
  6502's registers at 0, as the FPGA does; GHDL's `'U'` otherwise makes
  every `DEY` give zero, and the XL/XE OS's power-on delay falls through.
- **From here:** `python tools/ghdl/crosscheck.py --out DIR --host NAME`
  (NAME: a bench server with GHDL, by its name in the bench's hosts file,
  outside git) copies the files to the server, starts the runs detached
  (0.15 Atari s on the 400/800 and the XL setting by default), follows
  them, copies the traces back, runs `sim.py --cycles --corereset
  --resethold 0` for the same and compares (`DIR/compare-*.txt`). It writes the bench's shared run log
  (repo diag, suite ghdl: below, "The shared run log") and waits for an
  open run, as `bench.py` does. GHDL takes about 155 s to the reset's
  release, then about 6,300 s for each Atari second.
- **`--corereset`** puts `sim.py`'s chips in the state the core's reset
  leaves, where that isn't a real chip's: the PIA's port B latch and DDRB
  `$FF`, GTIA's CONSOL latch all ones, the 6502's reset two cycles (the
  vector's) with S `$FF`, and ANTIC reset with it: six refresh cycles
  more in its first scan line, the first frame's display list starting
  on scan line 16 (its row counter going round once), and player and
  missile DMA on that frame's lines 1 to 7 too (it isn't in its vertical
  blank). Without it `sim.py` starts as the chips do.
- **`tools/cyclecompare.py A B`** compares two traces: the first
  difference with 20 clocks before and after it, the count by kind (`cpu`,
  `dma`, `select`, `missing`) and by field, and the first of each.
  `--align cpu` or `--from AN:BN` pairs traces whose resets differ.
  `--explain` names rules for differences that are known and explained,
  counted apart: `refresh` (the core names address 0 on a refresh cycle
  and fetches nothing; `sim.py` has ANTIC's count there), `rdselect` (the
  core gates S4 and S5 by RD4 and RD5 on its 400/800 setting too; a
  400/800 doesn't), `readdata` with `--readdata` (registers the two don't
  model alike: POKEY's POT0-7 and SERIN before anything set them). It
  flags any clock jump of 2^31 or more: a repeated clock reads so.
- **The result** (2026-12-12; 0.15 Atari s from the reset's release,
  268,466 clocks, on the core's 400/800 and XL settings): **every clock
  is the same** in who drives the bus, the address, R/W, the data and the
  selects, but for the rules above.
  - The 8 Mbit diag cartridge (the OS's start, the dead test's RAM test
    with its mode 2 screen on): the 400/800 234,096 clocks the same,
    20,985 `refresh`, 13,376 `rdselect`, 9 `readdata`; the XL 247,411,
    21,046 `refresh`, 9 `readdata`.
  - The probe cartridge (`tools/ghdl/probecar.py`: every ANTIC mode, the
    three widths, players and missiles, scrolled lines, DLIs and the
    vertical blank's NMI through the OS, a WSYNC halt a scan line with
    VCOUNT read on cycles 103 to 113, WSYNC written on cycles 101 to
    105): no difference either, on both settings.
  - Not covered by either: an IRQ, vertical scrolling, a DMACTL or HSCROL
    write in the middle of a display line, the opcodes those programs
    don't run.
  - Found and fixed: the three GTIA reads above. Nothing in the 6502's or
    ANTIC's cycles needed a change.
  The runs, each explained difference and what was fixed are in
  `.superpowers/results/2026-12-12-cycle-crosscheck/README.md` (on disk,
  not in git).

**What runs with `--cycles`:** `--xl`, `--osrom` (needed), a `.car`
(needed), `--ram`, `--stuck`, `--resethold`, `--corereset`; the keys
(`--pick`, `--con`, `--key`, `--kb`, `--joy`); `--until`, `--seconds`,
`--snap`, `--events`, `--cycletrace`, `--seed`, `-v`; the lockstep's
`--pico` with `--picofs`, `--picomap`, `--picoopt` and `--picosim`. Every
other option is refused with a message: the fault options come later,
with the Pico diag. `--resethold`, `--corereset`, `--cycletrace` and `--pico` are
refused without `--cycles`, `--pico` without `--picofs` (and the other
way round), and `--pico` with `--corereset`.

**RANDOM** (`$D20A`) gives a `--cycles` run numbers from a generator of
its own, seeded by `--seed N` (13 + 6997 N; 13 when it isn't given), so
the same command gives the same trace, byte for byte, every time (a
program that reads RANDOM, as the dead test's POKEY check does, gave other
bytes on each run before). A plain run's RANDOM is Python's own global
generator, as it always was: plain runs are unchanged.

A `--cycles` run doesn't keep a plain run's times: ANTIC takes cycles and
the reset hold comes first. The 8 Mbit cartridge's dead test reaches its
first bank switch at 0.04 s and its results screen at 2.8 s on a 400/800,
where a plain run has 0.00 s and 2.5 s.

Without `--cycles` none of it runs: py65's own `MPU`, and every suite's
output as before, byte for byte, at the same speed. With it a run takes
about three times as long under CPython (here: the 8 Mbit cartridge for
8 s, 6.3 s against 19 s) and about twice as long under the bench's PyPy
(the hub: 5.2 s against 9.5 s), with the same output as CPython's. It
runs every clock now: a plain run skips a WSYNC's wait. `--cycletrace`
adds about 0.4 µs a cycle under CPython (the same 8 s run: about 1.4
times as long, to a file or to `NUL` alike) and about a quarter under the
hub's PyPy (7.4 s against 9.3 s). Its bytes are the same under both.

The checks are `tools/cyclestest.py`, a bench suite: `allsuites.py`
runs its default checks (33, below; not the lockstep's `ls-*` runs) as
its suite `cyclestest`, so every bench run guards `--cycles`. It takes
a few minutes (160 s on the bench: `cyc-vcount-top`'s 72 runs of the
dead test, 8 at a time, most of it), and needs the OS ROMs
(`ATARI_SHARE`'s `_sysroms`, as the suites) and the build:
- `cyc-opcodes`: every documented opcode in each mode, run alone, against
  64doc's rows cycle by cycle. It has 242 cases: a page crossed or not,
  the zero page's wraps, JMP ($xxFF), a branch not taken, taken, and taken
  across a page either way. It also checks the data, the clock, the work
  done (as py65's own 6502 does it) and `ACCESS`;
- `cyc-selects`: `selects()`;
- `cyc-dma-mode2` to `cyc-dma-modeF`: a frame of a screen of each ANTIC
  mode, narrow, normal and wide: every clock one bus cycle, ANTIC's as
  the manual's rules have them (written out in the check, apart from
  `cycles.py`'s), with each address and byte;
- `cyc-dma-pm`: player and missile DMA, and horizontal scrolling;
- `cyc-dma-dmactl`: DMACTL written on cycle 3, 16 and 17 of a line;
- `cyc-wsync`: the halt, its repeated reads, the deadline, and the
  cycle after the write taken by ANTIC;
- `cyc-nmi-vbi`: a DLI and the VBI on their cycles, NMIST, NMIEN;
- `cyc-irq`: a key's IRQ;
- `cyc-reset-hold`: the idle clocks, then the reset through `$FFFC`;
- `cyc-os-cold`: the real OS's cartridge check, RAM sizing, and the
  cartridge's start, on both machines;
- `cyc-car`: the 8 Mbit cartridge's bank log with `--cycles` and without;
- `cyc-vcount-top` and `cyc-vcount-top-code`: the ANTIC checks' one-cycle
  top (131, 156) read and counted, a good chip all the same, in the dead
  test from power-on and in stage A's and `chipchk`'s code alone, and
  four stuck bits of VCOUNT's reads caught there (see [VCOUNT's one-cycle
  top](#vcounts-one-cycle-top));
- `cyc-run`: a small loop in a cartridge, and the `cycles:` line: a
  cycle for every clock;
- `cyc-options`: the refusals (the lockstep's too: `--pico` without
  `--cycles` or without `--picofs`, its other options without it);
- `cyc-trace-roundtrip`: a trace written and read back equals the
  `Cycle`s: made-up ones (the select windows' edges, the clock across
  2^32 and a gap), with each record's selects as `selects()` gives them;
  a frame of ANTIC and the 6502; the format page's example, byte for
  byte; and `sim.py --cycletrace` on both machines with a cartridge that
  switches itself off and on (an XL/XE's S5 goes with it, a 400/800's
  doesn't);
- `cyc-trace-stream`: a reader keeps up with a writer still running: a
  trace written a few bytes at a time by another thread, and a 1 s
  `sim.py --cycletrace` read while it runs;
- `cyc-trace-roundtrip` also holds what the reader refuses (a bad magic,
  another version, a record length that isn't 8, a header or a record cut
  short), a trace with no end mark, and a `sim.py` run that ends early:
  its trace keeps every record before the error;
- `cyc-compare`: `cyclecompare.py` on made-up traces (below);
- `cyc-poweron`: what a cartridge reads of the PIA and GTIA 65 cycles
  after the reset, the reset's cycles, the next scan line's refresh and
  the display list's first fetch, as the chips do it and with
  `--corereset`.

The checks that run `sim.py` in their own process (`simrun()`) take its
cycles from its trace (`--cycletrace` to a file of the run's own).

```
python tools/cyclestest.py
python tools/sim.py build/diag-cart-8mbit.car --ram 0xC000 --osrom OS.rom --until 3 --cycles
python tools/sim.py build/diag-cart-8mbit.car --ram 0xC000 --osrom OS.rom --until 3 --cycles --cycletrace run.trace
```

**The lockstep** (the plan's Task 6): `--pico UF2 --picofs IMG` (with
`--cycles`) puts the purple Pico's Fu 9000 in the cartridge port, running
its real firmware. `sim.py` starts the A8PicoCart fork's bus sim
(`tests/sim/bus_sim.mjs lockstep`: rp2040js with both cores) as a child
process and sends it every bus cycle as it makes it, the cycle trace's
records on a pipe. For each access the cartridge has a say in, it waits
for the bus sim's answer: the byte the Pico drove, RD4 and RD5, late or
not. The framing is
[docs/design/cycle-trace-format.md](design/cycle-trace-format.md), "The
lockstep's pipe"; `cycles.py`'s `PicoLink` is this side of it, and
`sim.py`'s `PicoAtari` the machine with that port.

- **Clock 0** is the Atari's power-on and the Pico's. Nothing is
  scripted: the real OS finds the cartridge, the menu's own 6502 code
  sends its commands, and its bus scan runs against the real waveforms.
- **RD4 and RD5** are the Pico's. In each access to `$8000-$BFFF` they
  say who answers: high, the cartridge (the machine's RAM off there);
  low, the machine's own. An XL/XE's TRIG3 reads RD5. So they decide
  whether the OS finds a cartridge.
- **A byte that is late or missing** (the design's K5): the 6502 or
  ANTIC reads the machine's empty bus (`iobus()`: a 400/800's address
  high byte, an XL/XE's `$FF`), the run goes on, and the miss is logged,
  `pico: late read at <clock> <addr>` (`(nothing driven)` when no byte
  came at all). Each kind's first 8 are printed, the totals at the end.
  Misses that belong to a good run: a 400/800's OS reads `$BFFC` and
  `$A000` in the first 0.3 ms after its reset, some 165 ms before the
  menu is served (the bus floats there on the machine too); the bus
  scan's sample points on trial; the RAM probe's reads with RD4 held
  high.
- **A `$D5xx` read with no byte is no late read:** `$D500` polled while
  the cart works on a command, or a cartridge's own `$D5xx` accesses
  (an AtariMax's `sta $D500,x` reads the address first). They have
  their own word, `pico: d5none at <clock> <addr>`, and their own total,
  so the late reads' count is K5's alone. The same for a poll of `$D500`
  by the menu in whose cycle the cart's answer began or changed (it goes
  back to serving `$D5xx`, or sets its status, at an instant of its own;
  the menu's wait takes any byte but `$11` as "not yet" and polls again):
  `pico: d5edge`. The bus sim counts it late and fails the run unless
  `--picoopt pollchange` lets it off, by name.
- **The exit status** is 3 when the bus sim's verdict isn't PASS (it
  FAILed, gave none, or didn't end), after everything is printed.
- **A bus sim that hangs** is stopped: when an answer, or a write to the
  pipe, takes more than 300 wall seconds (`sim.py`'s `PICO_WAIT`, the
  `wait` of `PicoLink`; an answer takes milliseconds), a thread stops the
  bus sim and the run ends with its report and `the bus sim hung`.
- **Bus fights:** the menu loop answers every S5 cycle without looking
  at R/W, so it drives D0-D7 in the OS's writes to `$A000-$BFFF` (rev B:
  64 as it clears past its screen; XL/XE rev 2: 1 as it looks for RAM).
  Nothing the machine reads changes. `sim.py` counts them (`pico: the
  cart drove D0-D7 in N writes`), and the bus sim fails the run for them
  unless `--picoopt s5writes` lets them off, by name.
- **The `.car` named** is the image in IMG that the menu opens. It is the
  bus sim's model (its report compares every byte the Pico gave with it)
  and, once the Pico's read loop runs it, this side's for the
  `cartridge:` and hand-over lines. No byte the machine reads comes from
  it: `peek()` (the screen as text) gives the last byte the Pico gave at
  an address.
- **Keys:** `--kb 0C:SECS` is RETURN on the menu's item; `--pick`'s key
  is pressed only if given. `first result` counts from the cartridge's
  start.
- **At the end:** the bus sim's own report (`pico|` lines: the menu's
  commands, the reads right, wrong, late and not driven outside the bus
  scan, the scan's counts and map, the bus fights, the engines' state),
  its verdict, and the speed.
- **The speed** (printed at the end, Atari seconds per wall second), on
  this notebook under CPython: 0.019 to 0.024 while the menu runs (one
  core of the Pico: about 50 wall seconds an Atari second), and 0.010 and
  0.014 over the two whole runs to the dead test's first results screen
  (5.8 and 7.8 Atari seconds in 564 and 572 wall seconds: both cores
  under the big cart, and 0.5 to 0.7 million answers an Atari second
  waited for). The Pico's emulation is most of it: the fork's replay of
  the same cartridge, with no pipe, runs 12 to 15 Pico ms a wall second.

```
set A8PICOCART=<the A8PicoCart fork's root>
python tools/sim.py diag-cart-8mbit.car --cycles --osrom OS.rom --pico FW.uf2 --picofs flashfs-diag.img --picoopt s5writes --kb 0C:0.9 --seconds 0.05 --until 16
```

The lockstep's checks, in `cyclestest.py`:
- `ls-link` (with the others): `PicoLink` against a stand-in bus sim:
  the header and every record as sent, the ask bit, the selects by the
  address alone on both machines, each answer's fields, the end mark,
  and an error when the other side is out of step, gone, or hung (no
  answer in its `wait`, 1 s there: the stand-in stopped).
- Run by name (minutes each; they need `A8PICOCART`, Node, and the
  fork's `build/fw/*.uf2` with its map and `build/cosim/`'s
  `diag-cart-8mbit.car` and `flashfs-diag.img`, or `LS_UF2`, `LS_MAP`,
  `LS_CAR`, `LS_FS`; `LS_KEEP=DIR` keeps each run's output and trace):
  - `ls-l1-ras`, `ls-l1-xl`: from power-on the Fu 9000 boots and the OS
    starts its menu. Read from the run's cycle trace: the menu's
    commands (the bus scan first, READ_CUR_DIR among them), each echoed
    by the cart (`$D500` = `$11`, `$D5DD` = the sequence number the menu
    wrote at `$D5DE`); READ_CUR_DIR's status 0 and its count at `$D502`;
    the screen's text (from the display list in memory as the bus
    carried it) lists that many names, the image's cartridge among
    them, above the menu's help line; the scan ended (`$D5D0` = `$A5`),
    on a 400/800 with a sample point chosen in the cart's map.
  - `ls-l2-ras`, `ls-l2-xl`: RETURN on the menu's first item: OPEN_ITEM
    and ACTIVATE, the cartridge's start, and the dead test's first
    results screen, which must read as `sim.py --cycles` alone shows it
    with the same image; ANTIC's reads of the cartridge among the bus
    sim's right ones.
  - `ls-late`: the bus sim's `lateat=CLOCK` makes one answer late (the
    OS's `$BFFC` read at its cartridge check): the logged miss, the
    empty bus's byte in the trace at that clock, and the run going on.

  - `ls-report` (Node, no firmware: a stand-in bus sim written by the
    check): `sim.py`'s exit status is the verdict's (0 on PASS, 3 on
    FAIL), and the bus sim's report is printed on the two paths where
    it could be lost: the bus sim gone after its last answer, so the end
    mark can't be written, and `PicoLink()` itself failing.

```
python tools/cyclestest.py ls-report ls-l1-ras ls-l1-xl ls-l2-ras ls-l2-xl ls-late
```

**The proof against the hardware log: `tools/cosimproof.py`.** The
A8PicoCart fork's `docs/TEST-LOG.md` has what each firmware build did on
the real 800 and 800XL. `cosimproof.py` has those rows for the reference
build as a table (the machine, the image, the hardware result and the
log row it is from) and runs each in lockstep from power-on: the menu,
RETURN on the image (alone on the cart's drive), OPEN_ITEM's flash
check, ACTIVATE, the OS's cold start into the cartridge, and on to what
decides the row (a test image's screen, BIGRAND's first whole pass, the
dead test's results).

```
set A8PICOCART=<the fork's root>   COSIM_DRIVE=<a copy of the cart's drive>   COSIM_BIGRAND=<the older BIGRAND images>
python tools/cosimproof.py list
python tools/cosimproof.py prepare          # the images and their flash file systems, in build/cosim-proof
python tools/cosimproof.py run              # on the bench; --local: here, two at a time; --only ID,...
python tools/cosimproof.py table --out DIR  # table.md and each row's output
```

- **Any cartridge type the firmware runs:** with `--pico`, `sim.py`
  takes a `.car` of any type. Every byte and both RD lines are the
  Pico's, so this side needs no model of the type; it keeps its own bank
  model (the `cartridge:` lines) for types 1, 41, 42 and 75 only.
- **The machines:** `ras` (the 800: OS rev B, 48K), `ras32` (its third
  RAM card out: `--ram 0x8000`; the firmware's RAM probe then finds
  `$8000-$9FFF` free and turns bank 3's RAM on by itself, and the bus
  sim runs with `b3on`, its model of that RAM), `xl` (the 800XL: OS
  rev 2).
- **The bus sim's options** of every row: `s5writes` and `pollchange`
  (the two things let off by name: the menu loop's fight with the OS's
  writes, and a `$D500` poll that meets the edge of the cart's answer);
  `b3on` on `ras32`; a control row's own (`anticads=220`: ANTIC's
  address that late in its cycles).
- **The run's length:** to `--until`, set from the image's size (the
  flash check takes about 1.05 s a megabyte) and what decides the row;
  the diag cartridge stops 0.05 s after its first result, on the dead
  test's results screen.
- **The flash file system** of each image is made by the fork's
  `mkflashfs -w` (in WSL): every sector of the file gets a flash slot,
  as on the cart. Without `-w` a sector of zeros has none, and OPEN_ITEM
  refuses such an image (`Big cart: file not in flash`).
- **The bench:** each machine gets a scratch folder of this script's own
  (`COSIM_HOSTS`, default `.superpowers/cosim-hosts.json`: `dir`, and the
  machine's `python`, `pythonpath` for py65 and `node`, which are only
  read). `run` empties `dir` first, so it refuses one whose name doesn't
  begin with `cosim` (here and on the machine). A run is two processes,
  so `slots` is half the machine's physical cores. `run` waits for the
  shared run log and writes its own START and END there (repo `diag`,
  suite `cosim`).
- **A row's time limit:** 300 wall seconds an Atari second of its
  `--until`, and 600 more (the slowest row on the bench took 206 an
  Atari second). A run still going then is stopped with the bus sim it
  started (`bounded()`: the process group on Linux, the process tree on
  Windows), the row has no result (`NO RESULT`, its `.err` kept), and
  the run goes on to its END in the log.
- **The verdict** (`tools/cosimtable.py`): a hardware pass must show the
  cartridge started by the firmware, the bus sim's PASS with `sim.py`'s
  exit 0, and the cartridge's own screen. A `ras32` row must also show
  bank 3's RAM on (the bus sim's `b3on` line: writes and reads right
  above 0, none wrong, late or not driven), and no row may let off more
  than one `$D500` poll at the edge of the cart's answer (`pollchange`,
  `d5edge`). A hardware failure is reproduced or explained, row by row.
- Images stay out of git: `build/cosim-proof/` is the work folder.

### Running the suites

```
python tools/allsuites.py                      # every suite at once, on build/ as it is
python tools/allsuites.py --build              # tools/build.py first (no deploy)
python tools/deadtest.py                       # one suite: every check, one per core at once
python tools/deadtest.py --jobs 4 b-good       # 4 checks at once; only the named checks
python tools/deadtest.py --jobs 12 --seeds 3   # a seed sweep's checks (...-sK) only to seed 3
```

A seed sweep is a set of checks named `...-s1`, `-s2` and on, one per
`--seed`. `deadtest.py` and `carttest.py` take `--seeds N`: a sweep's
check `...-sK` with K above N is skipped, and a line says how many
(`carttest.seeds_arg`). Without it every seed runs, as `allsuites.py`
runs them. A task's own runs use `--seeds 3`.

**Known gaps** (`deadtest.py`'s `KNOWN_GAPS`, ruling F16): checks that
fail on purpose between two tasks, each entry naming the check, the task
that cures it and why it fails (and, where given, the only misses it may
have). `deadtest.py` prints a known gap that fails as `name: KNOWN GAP`
with its misses and doesn't count it (nor does `allsuites.py`, which
counts `PASS` and `FAIL` lines); one that passes is a `FAIL` ("known gap
now passes: take it off the list"), as is one with a miss outside its
only misses, so the list empties when its tasks are done. A line after
the checks names the known gaps that ran. `--static`'s
`static_known_gaps` checks that every entry is a check and names its
cure, and runs the mechanism on checks with no image. Since the
flow-first plan's Task 6: nine, since its fix round 1 eleven, and since
its re-review thirteen (A1 at 1 with no RAM), each pinned to its misses,
cured by Tasks 8 and 9 (see the PIA first, above); after Task 9 one was
left, `pk-late-pass-xl-nokey`, which Task 11 cured (the RAM screen's
heartbeat). Task 11's fix round 1 pinned two, `pk-t4from-noram`, `-xl`
(timer 4 dying in the middle of a count with bank 1 not proved), given to
the flow-first plan's Task 15 (the coordinator's ruling T11-4), which
found no stateless bound for them (its section above); its fix round 1
cured them by hand (ruling T15-1: the checks press SELECT, which with
bank 1 not proved is the next round).
Task 12 pinned two more, `wd-nogtia-words`, `-xe` (GTIA out with no RAM:
the tune restarted on SELECT's noise), which Task 13 cured (P_GTIA). Task
17's fix round 1 pinned `two-alone-final`, `-xl` (the run with no input
left reaches the results page), for Task 18 (tests 2 and 5's own waits),
which cured them: none now.

Four suites run built images in the simulator: `disktest.py`,
`carttest.py`, `deadtest.py` (and its `--all-roms`) and `rommaptest.py`.
Each runs its checks several at once (`tools/suitepool.py`: a pool of
processes, each check its own simulator), one per core unless `--jobs N`
says how many (`--jobs 1`: one by one, in the suite's own process). The
simulator counts time in CPU cycles, not by the clock, so a check's result
is the same however many run beside it. The output is as it was one by
one: a block per check (its `PASS` or `FAIL` line, a failed check's misses
and last screen), in the suite's order, each printed once it and those
before it are done; exit 1 if any check failed. On Windows each process of
a pool is a new Python that imports the suite again, so a function the
pool runs is at its module's top level, a check holds nothing a pickle
can't (`functools.partial` of a top-level function, as `said` and `never`
are, not a lambda), and the entry point is under `if __name__ ==
'__main__'`.

Which suite writes `build/`:

- **`disktest.py` builds images**: `build/disktest-stub.atr` and
  `build/diag-disk-fast.atr` (a FAST boot disk: `build.py`'s own
  `build_disk`, so the boot disk's pieces in `build/`, `disk-*.bin`,
  `hello-pak.bin`, `payload16.bin`, `shlib.asm` and `disktab.asm`, are
  written again, as FAST ones). It makes them first, each once, one after
  the other, and only then starts its checks. `--images` only makes them;
  `--noimages` runs the checks on the ones in `build/`. Nothing else may
  build while it does, and it must not run while `build.py` does. After
  it, `build/`'s `disk-*.bin` are the FAST disk's, not `diag-disk.atr`'s
  (the `.atr` itself is not touched).
- `deadtest.py` and `rommaptest.py` write only `build/scratch/old42.car`
  and `build/scratch/rommap-old42.car` (the 8 Mbit images as `.car` type
  42), before their checks.
- `carttest.py`, `deadtest.py --all-roms`, `--static`, `--layout`,
  `--words`, `mkromid.py --check`, `mkrread.py --check` and
  `cyclestest.py` write nothing there.

No suite may run while `build.py` does: every image is written in place.

`tools/allsuites.py` is the one command for all of it: `build.py` if asked
(`--build`; it never deploys), then `disktest.py --images` by
itself, then eleven suites started together, each its own process:
`deadtest.py`, `deadtest.py --all-roms`, `--static`, `--layout`,
`--words`, `rommaptest.py`, `carttest.py`, `disktest.py --noimages`,
`mkromid.py --check`, `mkrread.py --check` and `cyclestest.py` (the
cycle layer's default checks, one process). Each suite's output goes to
`build/suites/<name>.txt`; a line per suite is printed as it ends (`PASS`
or `FAIL` by its exit code, its `PASS` and `FAIL` lines counted, its
time), then the totals; exit 1 if any suite failed. The cores are shared
out among the five that run the simulator in many checks by their
simulated time in all (`SUITES` in `allsuites.py`), each given its part
as its own `--jobs`, so about one simulator per core runs in all: of 24,
`deadtest.py` 8, `--all-roms` 9, `disktest.py` 5, `carttest.py` 2,
`rommaptest.py` 1 (`cyclestest.py` is one process more).
`--jobs N` sets the number shared out. On the author's all the cores the ten
before `cyclestest.py` took about 19 minutes; one by one the five
simulator suites took about two and a half hours (`deadtest.py` 56 minutes, `disktest.py` 55, `carttest.py` 21,
`--all-roms` 11 at 8 at once, `rommaptest.py` 8). A suite by itself, one
check per core: `deadtest.py` 11 minutes, `disktest.py` 13 (its longest
checks run 400 simulated seconds), `carttest.py` 7, `--all-roms` 6,
`rommaptest.py` 1.

**The bench, quick start.** From this repo's folder on the build machine:

```
python tools/bench.py --build              build on the hub, then every suite on the bench
python tools/bench.py --build --deploy     the same, the build number raised first and the build deployed from here
python tools/bench.py --attach             follow a run again after this machine restarted
```

It builds on the hub, runs every suite on the machines in the hosts file
(`.superpowers/bench-hosts.json`, outside git), and copies the results back: a line per
suite as it ends, the totals at the end, each suite's output in
`build/suites/<name>.txt`, the built images in `carts/`, `cassettes/`, `disks/`,
`disk-set/` and `build/`. On the three bench machines every suite takes about 36 minutes
(2026-12-21: 4,087 checks, the three ways'; 16 minutes on 2026-12-19). A single check still runs here as before (`python tools/deadtest.py NAME`); every
suite at once needs a lot of memory (a notebook ran out). To leave a machine out, take
its entry out of the hosts file; one that doesn't answer is left out by itself. A
one-line script of your own can run the first command with a double-click.

**The shared run log.** The A8PicoCart repo's own bench (its `tests/bench.py`) uses the same
machines. So both write one log on the machine that starts the runs,
`~/.atari-bench/runs.log`, a line per event:
`<time> START <id> diag suites eta <time>` and `<time> END <id> diag suites rc <status> <n>s`.
Before it uses the machines, `bench.py` waits while another run is open: a START with no END, not
yet past twice its expected length. It prints one line while it waits. The ETA comes from the length of the
last diag run that ran through (its rc a number, not `failed`; 360 s with none). A run stopped while following (Ctrl-C) writes no END,
since it goes on on the hub; `--attach` writes the END when it sees the run done. Only `bench.py`
writes the log: `allsuites.py` run directly isn't covered. `tools/ghdl/crosscheck.py` (the fault
core's GHDL runs, on the same machines) writes its own START and END through `bench.py`'s
`run_begin()` and `run_end()`, as `diag ghdl`, with the ETA its arguments give.

**The bench.** The suites can run on other machines (a bench: one build machine may run
out of memory with every suite at once):

- **`tools/simpool.py`, one pool of slots.** With a hosts file
  (`.superpowers/bench-hosts.json`, outside git: each machine's name, ssh
  host, slots, its copy of the repo, its copy of the ROM share, its
  Python), `allsuites.py` starts a broker that owns every machine's slots,
  and every suite's checks take one per simulator run (`simpool.run` in
  place of `subprocess.run`, in `carttest.sim` and `disktest.sim`): no
  fixed shares, so no suite waits on its own few cores while others are
  idle. A remote slot runs `sim.py` there through ssh and
  `tools/simremote.py` (standard library only; it also unpacks the
  syncs and answers `isdir`, so a bench machine needs Python and an ssh
  server, nothing else: Linux or Windows; `sync` puts it in place first
  with a `python -c` one-liner): each path in the
  arguments is mapped to that machine's copies, a file that exists only
  here (a temporary image, `build/scratch/`) is sent with the job, and a
  file the run writes (`--events`) comes back. `allsuites.py` copies
  `tools/` and `build/` to each remote first. Without a hosts file, or
  with `--local`, it shares the cores out as above.
- **The slots come back on the socket's end:** the client shuts the
  socket down when its run is done. (The first version freed it with
  `close()` after reading through `makefile()`, which closes nothing
  while the file object lives: under PyPy, which frees objects late, the
  first slots never came back and every check waited.)
  `python tools/simpool.py --selfcheck` (more checks than slots, from a
  pool of processes) runs before every pooled run.
- **The least time: the longest first, each to the slot that finishes it
  soonest.** Every suite asks for its checks longest first, and each ask
  carries the check's work (`GET work tag/name`; `simpool.CHECK`, set by
  `suitepool.each`); the broker serves the longest waiting across every
  suite (ties: first come) and gives it the free slot that finishes it
  soonest: the fastest machine with one free (`allsuites.py` lists the
  machines by speed). A check's work is its time in the last bench run
  over its machine's slowness (`simpool.slowness`: that machine's median
  check over every check's median; every machine runs the same mix, since
  a check takes whichever slot frees, and the median leaves out the few
  longest, which start the run on the fastest machine). A check that run
  doesn't know is placed by its suite's own last time (`build/check-times/`,
  kept on the machine that runs the suites, the machine unknown: on average
  the same units); one never timed counts as the longest. At the end the
  broker writes each check's time and machine to `build/suites/durations.json`;
  `bench.py` keeps it as `.superpowers/bench-durations.json` (outside git and
  `build/`, beside the hosts file) and puts it on the hub before the next run.
  The run's end line, `makespan S s, idle I slot-min, per machine: NAME busy
  B s of S (slots, checks, mean s each), ...; all slots busy: T s; the
  longest check NAME s on MACHINE`, sets the makespan (the broker's start
  to its last slot back) against the work over the slots (T) and names the
  floor (the longest check). The simulator counts cycles, not the clock, so
  the order and the machine change no result.
- **`allsuites.py --verify`** runs every remote run here too and compares
  them (exit status, output, the files written) byte for byte: the
  simulator counts time in CPU cycles, not by the clock, so a check's
  output is the same on any machine and under any Python. 53 runs of 53
  compared the same (PyPy on the hub, CPython on the build machine).
- **`tools/bench.py`, the suites on the bench's hub.** It copies `tools/`,
  `src/`, `docs/` and the top's `README.md` and `CHANGELOG.md` to the hub
  (and `build/` unless `--build`); with `--build` it runs `build.py
  --nodeploy` on the hub and copies the release folders and `build/`
  back. Only with `--deploy` too does it deploy: `build.py --bumponly`
  here first (the number raised, so the hub builds it), then, after the
  hub's build, `build.py --deployonly` here; a hub build or a deploy that
  fails or is refused puts the number back (`plan()` lists the steps;
  `--nodeploy` is still taken and changes nothing).
  The hub's MADS is 2.1.9 compiled with Free Pascal 3.2.2 from the release
  commit (Mad-Assembler 7ced682, whose `bin/windows_x86_64/mads.exe` is
  this repo's `tools/bin/mads.exe` byte for byte; its Linux binary is
  still 2.1.7): every release file it builds is byte-identical to a
  Windows build's (29 of 29, 2026-12-11), in 21 s. It starts
  `allsuites.py` there
  **detached** (it goes on if this machine restarts or the network
  drops; `bench.py --attach` follows it again), follows its log, and
  copies its `build/suites/` back. The hub runs the simulator under PyPy
  (`"python"` in the hosts file; about twice CPython's speed there, the
  same output) with `ATARI_SHARE` naming its copy of the ROM share (the
  variable `carttest.py`, `disktest.py`, `mkromid.py` and `sim.py`'s
  `--palette` read in place of the share's network path).
- **Sizing the bench:** each machine's physical cores less one (one core left for
  the machine's own work: the hub's suites and ssh, the remotes' ssh; 2026-12-19:
  the fastest machine 15 of its 16, the hub 27 of 28, a virtual machine 19 of its 20).
  A simulator on a core shared by two threads runs at half speed, so extra
  hardware threads add nothing (and slow the fault core's GHDL runs). The slots
  are busy nearly all run long (98-99% in each run of 2026-12-15 to 12-19), so a
  run's length is its work over the slots' speed: the count is what moves it. A
  machine's slots move by one only on the end line's evidence: its mean seconds a
  check against its slots, run after run. The machines go in order of their measured
  speed; one not yet timed keeps its place in the hosts file (list the fastest
  first). A Windows machine works too (its OpenSSH
  server, PyPy for Windows, the same output); its CR LF comes back as LF, as a
  local run's (`simpool.remote`). A check's time (`build/check-times/`) is the
  time its simulators ran (`simpool.RUNTIME`), not its wait for a slot.
- `suitepool.MAXJOBS` is 61 on Windows only (its limit on one pool's
  processes); 512 elsewhere.

`tools/disktest.py` runs the boot disk's checks (a fast build of it, in
the simulator): the boot on 8K and 64K, a disk error, both RAM pieces and
a fault in RAM8's own RAM, the menu, each test from it, the results
page (its own piece, on 64K and on 8K: `results`, `results8k`), the
long test and back, 8K
without the "hello", a joystick button stuck from power-on (`stuckfire`)
and stick up on a result (`stickup`). The `t1-*` checks are test 1's
rule on stable RAM, with the real XL/XE OS rev 2 (`--osrom`: the
simulator's made-up ROMs fail test 1): a RAM fault straight away
(`t1-ramfault`: every line NOT JUDGED, the menu's `-`, the results page,
red), S (`t1-skipram`: `RAM NOT TESTED`, yellow, never green) and the RAM
test run again from the menu finding a fault (`t1-rerun`: the earlier
PASS gone). A check can ask for text between
two times (`(after, by, text)`), and any run where the simulator reports
a POKEY voice 3 or 4 turned on while SKCTL's serial mode holds it silent
fails. The `cart*` checks put a cartridge in the slot: line 0 `CART IN WAY`
on the menu and the results page, and S still `SKIPPED`. The `xe*`
checks run a 130XE (`--xe`): found as 128K and its four extended banks
tested and passed (`xe`, with `--xejunk`), and a stuck bit in an extended
bank (`--stuck xN:BIT:LEVEL`; `xe-bank6`, `xe-bank7`, `xe-bank8`): line 8 fails with
that bank, the detail names the bank and the bit, main RAM's bank 2 still
passes, and the menu's line 0 says `fail 7`. `xe-bank5` and `xe-bank5-hi`
are the first extended bank, a bit stuck each way (see [Lessons
learned](#lessons-learned)). One by one
they take about an hour, one per core about 13 minutes.

**A simulator that dies fails its check.** `carttest.py`'s and
`disktest.py`'s `sim()` hand back `suitepool.ended()`'s misses: the
simulator's exit status not 0, or no `--- final screen` line in its
output (with stderr's last line). Before the final review's fix a run
that never started (no image, a bad option, the ROMs' share away, an
exception) showed nothing, so a check that only asked for things not to
be seen passed on it. The checks that asked only that (`spk-goodpokey*`,
`c-pia-a1`, `c-pia-a1h`, `go-b2d4-held`, `c-noram`, `rid-keyword-0`) each
have something that must be seen as well.

`tools/carttest.py` runs the same kind of checks on the tapes and the
cartridge, with the real OS ROMs: `t3-xskip` (test 3 failed, run again
and left with X: its line is `-` on the menu and the results page, never
PASS: `mr_t` clears the test's `MRUN` bit with its old result), test 1's slot read (`--dmabus`, a BASIC
cartridge on a 400/800 and in an XL/XE's slot, built-in BASIC), the RAM
test with a cartridge over RAM (the warning counted in the `--events`
log, `CART IN WAY`, never the green charge; a fault still fails; R warns
again; no warning where nothing is hidden, nor on the diag cartridge,
`diagcart`: the 8 Mbit image, its bank 3 whole and `ALL PASSED`),
and the long test's two review fixes (`mem-xe-scr7c` takes minutes).

`tools/deadtest.py` runs the dead test's checks the same way (carttest's
`run`, a look every 0.5 s): the diag start on each cartridge (an older 8
Mbit as `.car` type 42 starts in bank 127), stage B's results on the
simulator's `dead:` line (no RAM, a hole, a stuck bit, zero page, the
stack, a mirror, a 130XE), the rows and verdicts, the beep codes (by
`carttest.py`'s `notes()`: voice 1's notes from the `--events` log, each
as its Hz, from AUDF1 at AUDCTL bit 0's clock, and its length, AUDC1 on
to off, within 5% and 2 frames; `notegap()` the quiet between two: the
signals' Task 13's `beep-closer` and `beep-doomgap`, `-xl`, and on the
speaker `spk-closer`, `-xl`; the suite's `rep-closer`, `rep-passbeep` and
`rep-notice` in `carttest.py`; the signals' Task 15's `code-*`, each
dead-test code's notes over its first round with the quiet after each,
`notes(..., quiet=True)`, its window from the file, `round1`, and on the
speaker `spk-code-*`, its beeps in order, `spknotes` (in `carttest.py`
since the signals' Task 16a); `nocharge`, the
charge's four notes in order never, for the speaker's fault checks,
whose old "786 Hz never" the marker's blips broke; the signals' Task
16a's suite codes, `rep-items-3` (and `-xl`, `-spk`), `rep-items-cap`,
`rep-final-banks`, `rep-t1-code` (each with `-xl`), `rep-passbeep-xe`,
the boot
disk's `rep-final-banks-disk` and `rep-t1-final-disk` (and `-xl`: its
final, RESULTS, the new codes; test 1's own, ROM, v0.16's), and the
`ho-*` chip checks, several faults' notes from the file by `sig_items`,
which plays a `{...}` shape as `mksignals.py` does). Task 13's longer code and shorter pass
beeps moved every later time, measured: with no RAM the ROM phase comes
1.6 s later each round; the cartridge's test 1, on by itself from the
RAM summary, 3.6 s sooner on a 48K 400/800 and 4.9 s on an XL/XE; a
press in a code is taken 1.0 s later. The windows that broke, or whose
press now landed elsewhere, moved by that: the `rid-*` turns' (and
their presses), `self-*`, `SELFXL`, `GAMET`, `t1-skip-held`,
`t1-skip-startstuck`, `t1-ramfault`, `vc-stuck0-final`, `beep-b2d4`;
`wait-vc200-noram` lost its screen look, which no 0.5 s look catches
by 130 s now: the console and the words prove its line. Task 15's codes
moved them again, measured against Task 14b's build: with no RAM the ROM
phase 0.8 s later a round (bank 1 with no RAM's long beep has 1.4 s
after it and no short beep follows; the no-RAM round 47.3 to 48.1 s,
53.4 to 54.3 s on an XL/XE), 2.4 s where the RAM rows read bank 1's D0
bad (no PIA at all, its A1 at 0); bank 3 D4's code 2.86 s longer.
`rid-hold`, `rid-hold-select`, `rid-hold-option`, `rid-nopia`,
`rid-pia`, `rid-keyword`, `rid-keyword-0`, `rid-pia-a1-noram`, `-xl`,
`-xe` (since the flow-first plan's Task 9 `np-a1-noram*`) and
`con-fault-start`'s START moved by that; `go-pia-late`'s PIA
code and its never-the-charge pins come from the file), the keys
(any key goes on only with the RAM good, a held one only once released;
never with no RAM), the OS chips (`--rompoke`, `--nochip`, a replacement),
the other chips, the speech, test 1's self-check (`--carpoke`; its time
and its bank counter, `self-*`), and the 8
Mbit's ROM phase (`rid-*`, `rid8-*` the 400/800, `ridx-*` the XL/XE):
every line kind on each machine, the whole-chip rule, a floating bus's
CRC-8 by chance on a full region (`ridx-p1float`), each chip made to fail,
SELECT, a key during a word restarting the turns (`rid-keyword`, with
`rid-keyword-0` its twin without the key), and an input held from before
skipping the phrases (`rid-held-key`, `-fire`, `-start`: the turns go on,
no word plays, each line up 4.5 s), the hold (`rid-hold`, `ridx-hold`:
the line again after its words, then the next; `rid-hold-select` and
`rid-hold-option`: the keys in it), a machine with no PIA (`rid-nopia`,
`ridx-nopia`: `--nopia`; every line and `PIA BAD`, unspoken where the
node page doesn't read back: all but page 0's, the PIA's own and an
XL/XE's first two), the PIA's register selects (`rid-pia-a0`, `-a0h`,
`ridx-pia-a0`, `rid-pia-a1`, `-a1h`: `--piaa0`, `--piaa1` with the pin
at 0 and 1, A1 from 30 s on, `--piaaat`; `BAD: REGISTER SELECT`, spoken
"pia bad"; A1 at 0 from power-on with no RAM, FX12's: `np-a1-noram`,
`-xl`, `-xe` where missing RAM reads anything, and `-def`, `-def-xl` on
the default bus (the last address byte; never named, the first screen
still, before the flow-first plan's Task 4), the PIA named every round,
and at 1 `np-a1h-noram`, `-xl` (the flow-first plan's Task 9: they were
`rid-pia-a1-noram*`, known gaps from its Task 6 to its Task 9); with RAM
`c-pia-a0`, row 12's `PIA BAD` and the OS row `NOT CHECKED`,
`a-xl-pia-a0` on an XL/XE: the OS row `NOT CHECKED`, no `unknown`, the
PIA's code and words, never "rom bad" (FX8), `-a0h` a cover; and
`c-pia-a1`,
`-a1h`: never a pass, its screen dark), POKEY out (`spk-nopokey-*`:
`--nopokey`; the speaker's line, the speaker's changes counted by
`toggles()`, its beeps by pitch by `beeps()`, a fresh START going on with
RAM, `handed()`, never the ROM phase with none; the bus steady at $D2, at
$FF on an XL/XE and with `--emptyread ff`, and varying over five
`--seed`s with no RAM and twelve with the RAM good
(`spk-nopokey-noise-ram-s*`: the speaker's line, never a green border,
the fault's beeps and no other, no hand-over); `spk-t4dead-fault`,
`-xl` and `spk-t4dead-noram`: `--pokeyt4dead`, timer 4 dead, RANDOM and
timer 1 working, so P_TIMER decides: with RAM a fault (FX1): a red
border, doom, POKEY's code and the end on the speaker, never the charge's
pitches or a green border, and START still goes on; with none the code,
then the turns on the plain show, POKEY's line naming its timer 4 (Task
D2); `a-t4early`, `-xl`
(timer 4 dead in stage A only, `--pokeyt4until`): the kernel's screen,
`POKEY BAD` and a fault; `a-pokeydead`, `-xl` (`--pokeydead` with the
RAM good, a cover check): row 12, the verdict, six long beeps, "pokey
random and timer one bad" (Task D2) and the serial line; stage A's second reads (FX7: `a-romflaky-e`,
`-d` and `a-xl-romflaky-c`, a flaky bit: the row `UNSTABLE` with nothing
after it, `exact()`, `R_ROMBAD` bit 0, the letter and "unstable", the
other chips named; `a-nochip-e-noise-s*`, the $E000 chip out on a random
bus, twelve seeds; `a-nochip-e-quiet` and `a-rompoke-e`, covers: `NOT
THERE` and `unknown` still; `a-unstable-b2page`, `a-xl-unstable-b2page`:
the same from bank 2's page; `stagea-time`, `-xl`: a good machine's
hand-over, `handed()`, in its measured window); `spk-goodpokey*`: a
good POKEY never takes the speaker, on an 800 and an XL, with RAM and
without, and with `--turbo 2` and `4`, and the console's title and
verdict are sent, which only a POKEY that passed both probes sends), GTIA
out on a 400/800's random bus (`a-nogtia-noise-s*`: `--nogtia` with
`BUS800`, twelve seeds, a cover check: stage A's `R_ROMBAD` on the
`dead:` line has GTIA's bit every seed, `rombad()`; row 12 can't be seen
on v0.16, as the random START hands over first; `a-nogtia-xe-s*`, the
same on the 130XE setting's bus, `XE3`, ruling R67), the serial console (`con-*`:
`console_is()` checks the first lines of `sim.py`'s `serial:` output in
order; `console_matches()` that every ROM line and chip line seen in row
9 with no RAM is there as the same text and no flag is;
`console_round()` that a round with RAM is the title, the RAM line,
rows 9-15 as a screen has them and the verdict; `console_first()` that
nothing is sent before a time; `dark_with_words()` that the screen is
never off but for a spell with words in it. `con-noram` and `con-xl` a
whole no-RAM round and the next one's start; `con-ram`, `con-pal`,
`con-xl-ram` and `con-16k` a pass with its rows; `con-bank3` and
`con-romfault` two rounds of a fault with RAM, no line before the
words, no dark gap of the console's own; `con-bank1`, `-bank2`, `-zp`,
`-stack` and `-hole1` each RAM line with the rows of the page stage A
ran in; `con-len-bound` that a row ends at column 40 when its length
byte reads back wrong (`--stuckat`: D7 of `$080F` stuck high from 5 s
on; `console_width()`: no line longer than 40, and three exactly 40);
`con-chipfault` the chips' row with `GTIA BAD`;
`con-fault-start` nothing more after START goes on; `con-nochip`,
`-antic` and `-pokeydead` no-RAM fault lines; `con-held` a key held;
`con-nopokey`, `-nopokey-ram` and `con-std` that nothing at all is
sent), and the machine test's rules
(`mach-*`; `mach-tr-c0e0-settle1` and `-settle3` pin "a difference seen,
not in all eight bits: an XL/XE" with a bit that reads wrong once and
then right, on `build/scratch/tr-e0c0.rom`, which `deadtest.py` makes).
The windows are the measured times of each line (the comment above the
`rid-*` checks lists a round's), so a change to the round's timing shows
as failures: measure again, and move them. `said(text, words)` checks which words a line is spoken
with, in order: the words started after the line shows, each a switch to
its bank with A its entry (the simulator's `cartridge A:` line; the
numbers from `build/ridbanks.asm`); every result's
word and every first word is checked somewhere. `spoken(words, t1)`
checks that a phrase started by then, whatever the screen showed: the
`wait-vc*` checks (VCOUNT stuck, `--vcountstuck` 0 or 200: the round
goes on with each frame scrambled, so a 0.5 s look catches a line only
now and then). `quiet(t0, t1)` checks
that nothing clicks: every run of volume-only AUDC1 writes starts and
ends at level 0, also where a key cuts a word (`rid-speak`,
`rid-keyword`, `speak-*`); `nolevel` that no word is heard at all (the
`rid-held-*` checks). The other modes:

- `--static`: stage B's code, and everything the ROM phase can reach
  (its banks, the word banks, the show bank's `rid_go` and `spk_n`): no
  stack, no zero-page or indirect use, no RAM operand, no write where RAM
  may be but the machine test's own (`RMC0`'s write test at $C000). The
  show bank's probes (`show` to `sh_tune`) and SPKBK's position logic
  and speaker loop (`skind` to `spk_loop`, `spk_loop` to `sp_gq`,
  `spk_sil` to `sp_dl`): no stack, no zero-page or indirect use, no
  operand but the chips, the cartridge, ISFAULT's `LDA $0813` (stage A's
  `R_ROMBAD`, read only with the RAM passed), `skr`'s reads of row 9 and
  `R_IDS` ($0403, $0810, $0811, the same) and FX1's one store. The
  console bank is walked twice: with the ROM phase's banks, as a machine
  with no RAM anywhere meets it (no RAM operand reached), and on its
  own, every instruction from `cb_go` to `cb_end` (`static_conbank`): no
  stack, no zero-page or indirect use, and in RAM only the 36 row reads
  (`LDA base+40k,X`), the 36 uses of the length byte (`STX` and `CPX
  base+$40F`) and ISFAULT's `LDA $0813`, with each length `CPX`
  followed by `BEQ`, `CPX #40`, `BNE` (the 18 hard bounds). And
  the simulator's `--vcountstuck` model: VCOUNT reads N on every line of
  two frames, NTSC and PAL, while each WSYNC still ends a line; and its
  `--piaa0`/`--piaa1`/`--piaaat` model: $D300-$D303 read back as the
  PIA decodes them with A0's or A1's pin at 0 or 1, from power-on or
  later; and its POKEY: a good one's RANDOM reads $FC 6 cycles after
  SKCTL 0 (1s coming in a bit a cycle) and $FF from 9 on, and varies with
  SKCTL 3, timer 4 doesn't count in init mode, IRQEN bit 2 set before
  STIMER with timer 4 on a 1-tick period latches at once and after it
  doesn't, `--pokeyt4dead` stops timer 4 alone, `--turbo 4` counts the
  fill in POKEY cycles, `--pokeydead`'s reads $FF both ways; and
  (`static_timers`, the flow-first plan's Task 1) timers 1 and 2: timer 2
  alone at 64 kHz with AUDF2 255 runs out (IRQST bit 1 down) 256 x 28 =
  7,168 cycles (4.0 ms) after STIMER, within a line; timers 1 and 2
  joined at 15 kHz with a count of 40, 41 x 114 cycles; timer 1 on the
  1.79 MHz clock with AUDF1 100, 104 cycles; IRQEN bit 1 set before
  STIMER on a 1-tick period latches at once, after it doesn't;
  `--pokeydead` stops timer 1, not timer 2; IRQST with IRQEN 0 and the
  serial port idle reads $F7 (bit 3, serial output complete, 1 only
  while a byte goes out); `--nopokey`
  reads $D2 on a 400/800 and $FF on an XL/XE everywhere in $D200-$D2FF
  and keeps nothing written there, varies with `--emptyread noise`, the
  same for the same `--seed`, and `--nopokeyat` only from its line (before
  it RANDOM varies and a write is kept and logged); and (`static_bus`) each machine's empty
  bus for a chip not there: `--nopia`'s $D300 reads $D3 on a 400/800,
  varies with `--emptyread noise`, reads $FF on an XL/XE and varies on a
  130XE, `--nopokey`'s RANDOM the same on an XL/XE and a 130XE,
  `--nogtia`'s CONSOL $D0 on a 400/800 and $FF on an XL/XE with a write
  to COLBK kept and logged nowhere, `--nogtiaat` only from its line
  (CONSOL $0F and a COLBK write kept and logged before it);
  `--conbounce` (its key's line flips at each read in its time, down
  first, as the presses have it outside); GTIA's
  collisions, PF2 ($04) with player 0 on, 0 after HITCLR, and
  `--gtiadead`'s 0; port B's pins (DDRB $00, the latch
  $FE: the OS in; DDRB $FF: out; DDRB $55, the latch $FF: in; DDRB $0F,
  the latch $00: PORTB reads $F0; a 130XE's DDRB $00 with the latch $E3:
  main RAM at $4000); `--pokeyt4until 2`: IRQST bit 2 never down before
  2 s and down after; `--seed 1` and `2` giving `--romflaky` and
  `--floatnoise` other reads, and no `--seed` the reads they gave before.
  And (`static_pb_safe`, the flow-first plan's Task 5) the pin log,
  `--piareset real` and `pb_safe` on a hand-made 8K cartridge
  (`build/scratch/pbsafe.car`: DDRB $01, about 0.11 s on DDRB $00, then
  PORTB $FE and DDRB $FF): on an XL with the core's reset (the latch
  $FF) the log reads $FF at power-on and until the last DDRB write, with
  a 6520's (the latch 0) PB0 at 0 already at DDRB $01; `pb_safe` FAILs
  both runs, PASSes the core's before its last write, and FAILs a
  400/800's run, which has no pin log (its vacuity guard); PB4 at 0 is a
  fault on a 130XE's log only; pins low and back within one printed time
  are a fault in a window that starts then or before (the pins in force
  at t0 are the last change before it).
  And (`static_suite_vcount`, D3's FX3) every loop in `src/system`,
  `src/common`, `src/tape2`, `src/cart` and `src/rommap` that reads
  VCOUNT (a backward branch or JMP, read from the source as MADS
  assembles it: a label defined in both halves of an `.ifdef` is each
  half's own) decrements a counter in it (DEX, DEY or DEC); named, not
  counted: the loops under `.ifdef BAREVC` (the images with no room) and
  the ROM map's main loop and window (`VCWORK`: not waits). And the
  signals (the signals' Task 14b; see [The signals file](#the-signals-file)):
  `static_signals`, the file's G2 with the design's tries, every
  dead-test code within 31 positions, and the guide's tables as the file
  makes them; `static_tables` (ruling R75), the tone tables as built, in
  every image, the show bank and the standalone, unit for unit as
  `build/signals.json` has them.
- `--layout`: every bank's tail in the 8 Mbit image (the diag tail's
  $BFE8 selecting `DEADBK`), the dead banks a run from `DEADBK` (4-111
  since the bank-budget study's BB2, 4-117 after its BB1, 5-119 before: the count is the
  build's, and each has its CRC32 in its tail) and the speaker's and the
  bad-PIA round's two after test 2's bank; the chips' bank test 2's and
  bank 0's stub calling its `chipchk` (`STA $D500+KBBK`, `JSR CHIPCHK`,
  `STA $D500`, `RTS`); the font in bank 0, test 2's bank and the dead
  program banks; and the `.car` type 75 with the `.bin`'s 1 MB after its
  header.
- `--words`: every word's file decoded (its holds by `mkwords.py`'s
  rules): its samples whole pages, its first and last level 0,
  its ramps stepping by 1; and every word played from the build's banks
  (py65, from its bank's $A003 with its entry in A, through the bank
  changes inside it): AUDC1 first $10, then a write for each sample of
  the file's plain bytes and no other, each on its sample's scan line
  (sample i after i + 1 WSYNC writes: a hold's lines pass with no write),
  as many scan lines in all as the file has samples, 104 cycles at most
  between two, the node handed back in Y, three key reads after each
  plain byte and no other; cut by a key: the level down a step at a
  time, PBCTL untouched (Task 8: it was bit 1 set), Y = 1; and cut by a
  key that goes down in the
  middle of the word's longest hold: the hold played out, the plain byte
  after it, then the same. `check_supply` reads no key and plays whole.
  Its mutants (2026-12-12), each a FAIL: a hold a scan line longer, and
  shorter (`WPAGE`); longer in `WPAGEQ`; a first page's start index one
  more, and one less.
- `--all-roms [all-<CRC32> ...]`: the ROM phase over every 10K and 16K
  OS ROM in `_sysroms`, listed or not (long, so not in the default
  run): a listed ROM's lines, any other file `UNKNOWN` (each
  400/800 socket on its own), never another line. A file equal to a listed
  XL/XE ROM everywhere but $D000-$D7FF (the self-test, not read with no
  RAM) reads as that ROM: a `NOTE` line names it every run.

The simulator's options for it: `--hole LO-HI` (no RAM there), `--nochip
D800|E000`, `--rompoke`, `--carpoke BANK:ADDR=VAL`, `--vcounttop N`
(VCOUNT stops there: a bad ANTIC), `--vcountbit B=V` (VCOUNT's reads
with bit B stuck at V, the count going on: a dead output driver; the
`c-vc-bit*` checks), `--vcountstuck N` (VCOUNT always reads
N while WSYNC and the frames go on: every wait must give up; the
`wait-vc*` checks, and `--static` checks the model; the suite's waits
too, `vc-stuck*`, and with `--vcounttop 110` its picture with no frame
clock, `vc-top110*`), `--ramc000` (a 400/800 with RAM at
$C000-$CFFF, holding power-on junk); for the ROM phase `--romstuck
LO-HI:BIT:LEVEL` (a data line stuck; BIT from 1, 4 = D3), `--romfill
LO-HI:VAL`, `--romflaky LO-HI:BIT` (a bit inverted half the reads; `LO-HI:BIT:N`: on
the first N reads there, then right), `--basicflaky LO-HI:BIT` (the same
for the `--basic` ROM: test 1's `UNSTABLE` BASIC),
`--romalias LO-HI:LINE` (address line A<LINE> reads 0), `--swapchips`
(the 400/800's $E000 and $F000 chips), `--romchip ADDR=FILE` (one
400/800 chip from another image), `--gtiadead`, `--pokeydead`,
`--nopokey` (no POKEY at all: $D200-$D2FF read the machine's empty bus,
$D2 on a 400/800, anything with `--emptyread noise`, $FF on an XL/XE,
anything on a 130XE; nothing written there is
kept or logged, no timer runs; a good POKEY's RANDOM reads $FF while
SKCTL bits 0-1 are 0, from 9 cycles after they were cleared, the bits not
yet filled reading 0 before that; its timers don't count meanwhile: the
AHRM, p 103 and p 112; timer 4 counts POKEY cycles, (N + 1) x 28 at 64
kHz, p 105, from the later of STIMER and IRQEN; IRQEN bit 2 set while
it is on a 1-tick period, AUDF 0 when STIMER last loaded it, as from
power-on, latches at once, the worst case of a race, p 109, 123;
timers 1 and 2 (the flow-first plan's Task 1; before it timer 1 ran out
a fixed 4 ms after STIMER and timer 2 never): AUDF1 + 1 and AUDF2 + 1
ticks of 64 kHz or 15 kHz (AUDCTL bit 0), AUDF1 + 4 cycles with timer 1
at 1.79 MHz (bit 6), joined (bit 4) AUDF2:AUDF1 + 1 ticks (+ 7 cycles at
1.79 MHz), IRQST bits 0 and 1 latched from the later of STIMER and their
IRQEN bit's setting, the race as timer 4's; a timer's bit (0, 1 or 2)
once down stays down through a later STIMER, which only restarts the
count, until its IRQEN bit is cleared (the AHRM, p 123; STIMER fires
nothing, pp 108-109; before the task's fix round 1 a STIMER let it go,
timer 4's too: `static_timers`); timer 4's count from the later of
STIMER and IRQEN bit 2's setting (0 to 1), a write that keeps bit 2 set
restarting nothing (the core's `pokey.vhdl:690-693`: only STIMER and the
timers' own underflows reload them; IRQEN only gates the status latch,
`:872`, `:890`; before the flow-first plan's Task 11 any IRQEN write
restarted timer 4 here, which the RAM screen's heartbeat, rewriting IRQEN
at every look with timer 4 the time, met at once: no note ever ended in
the simulator; `static_timers`); IRQST bit 3, serial output
complete, unlatched: 1 while a byte goes out, 0 idle, so IRQEN 0 reads
$F7: the MiSTer core's `pokey.vhdl`),
`--nopokeyat SECS` (as `--nopokey` from SECS on: POKEY answers
before; D3's FX5),
`--pokeyt4dead` (timer 4 never runs out; RANDOM and timer 1 work;
`--pokeydead` stops RANDOM and timer 1, timers 2-4 run),
`--pokeyt2dead` (timer 2 never runs out, alone or joined; the flow-first
plan's Task 11),
`--pokeyt4until SECS` (with `--pokeyt4dead`: dead only until SECS, then
working), `--pokeyt4from SECS` (timer 4 never runs out from SECS on),
`--noantic` (no ANTIC: $D400-$D4FF the empty bus, WSYNC returns at
once, no picture), `--realline` (the chip's line timing for WSYNC and
VCOUNT: the CPU is held from the second ANTIC cycle after the write and
goes on at cycle 105, VCOUNT steps at cycle 111; with `--turbo` the CPU
cycles before and after the wait are counted at the CPU's speed; a
write cycle is never held),
`--turbo N` (the CPU N times as fast as the chips, 2, 4, 8 or 16: the
MiSTer's turbo), `--seed N` (the noise's seed, 9 if not given; given, it
reseeds `--romflaky`, `--basicflaky` and `--floatnoise` too),
`--piadead`, `--nopia` (no PIA at all: $D300-$D3FF read the machine's
empty bus, as `--nopokey`'s, $D3 on a 400/800, and keep nothing),
`--nogtia` (no GTIA at all: $D000-$D0FF the same, writes lost, the
speaker silent; the screen still drawn), `--nogtiaat SECS` (as `--nogtia`
from SECS on; D3's FX5, ruling R56), `--piaa0 LEVEL` and `--piaa1 LEVEL` (A0 or A1 not reaching the
PIA: its RS1 or RS0 pin at LEVEL, 0 or 1, whatever the address is:
$D300 = $D301 and $D302 = $D303, or $D300 = $D302 and $D301 = $D303;
A1's pin at 0 from power-on leaves the control registers as the PIA's
reset does, 0, so all four are DDRA and DDRB), `--piaaat SECS` (either
from SECS on: a contact that lets go after the start, the registers
kept), `--piareset core|real` (the PIA a cartridge meets at power-on:
the core's reset, port B's latch and DDRB $FF, the default; or a 6520's,
every register 0; a `.car` only), `--stuckat SECS` (`--stuck`'s bit in main RAM sticks only from
SECS on: a fault that comes after the RAM test passed); and in carttest's and deadtest's checks, `@<CRC32>` names a
ROM in `_sysroms` (`--osrom @6B787243`). It starts a diag cartridge at ($BFFE), draws display lists the CPU rewrites
mid-frame (text and pictures) and fonts in the cartridge or RAM,
approximates GTIA's collisions, and logs each bank switch (`cartridge:`;
`cartridge A:` the banks switched in by a write, with the byte written:
XBANK's A), and gives GTIA's speaker's beeps (`speaker:`: CONSOL bit 3's
changes, those under 10 ms apart one beep, its pitch from their count).

**The serial output** is a stream: every byte written to SEROUT with
SKCTL out of init mode. At the end the simulator prints, only when
something was sent:

```
serial port: 9623 baud, 8N1 (AUDCTL $28 AUDF3 $56 AUDF4 $00 SKCTL $23), 122 bytes, 6 lines at 1.90 1.93 1.95 13.66 13.69 13.71 s
serial: DEAD TEST V0.16
serial: RAM: BANK 3 BAD, BIT 4
serial: DEAD TEST -- FAULT
```

- `serial port:` gives the rate and registers at the first byte, the
  counts, and each line's time.
- `serial: <text>` is one line as sent (ended CR LF), in order. A byte
  that isn't printable ASCII, and a backslash, is `\xNN`. Bytes after
  the last CR LF are `serial (cut): <text>`.
- Three flags follow the lines, each once with its first case:
  - `serial: OVERRUN`: two SEROUT writes under 1,860 POKEY cycles
    apart, or AUDCTL, AUDF3, AUDF4 or SKCTL changed, or STIMER written,
    under 1,860 cycles after one;
  - `serial: BADCLOCK`: a byte written with the port not set to send at
    9600 baud within 2%;
  - `serial: COMMAND LOW`: a byte written with PBCTL holding CB2 low.
- `--nopokey` sends nothing. No receiver is modelled. A byte written in
  init mode (SKCTL bits 0-1 both 0) isn't sent: init mode flushes it
  (the AHRM, p 118), so the 0 the dead test's start writes to every
  POKEY register isn't in the stream.
- `carttest.py`'s `sim()` keeps lines that start with `serial` out of
  the screens it collects, so a console line can't pass for a screen
  line.
- `deadtest.py --static` checks the model with hand-written bursts
  (`static_serial`).

The fault suite will read these lines as its fourth output
(`docs/superpowers/specs/2026-11-29-fault-suite-design.md`, goal 5):
keep `serial: ` plus the exact text.

**The dead test's hand-over** is a dead bank's tail run at $BFE0 (`hand-over
at` in the output; the `dead:` line is taken there): the simulator does
nothing for the suite, as the hardware wouldn't, and `low RAM preserved`
compares with what the suite found there. The `dead:` line's last field,
`R_ROMBAD=$NN`, is stage A's `R_ROMBAD` ($0400+$413 = $0813; bit 0 an OS
chip, 1 ANTIC, 2 GTIA, 3 POKEY, 4 PIA) when stage A ran from bank 1's page
(its RAM code at $0900 before the hand-over), else `R_ROMBAD=-`; with no
hand-over it is read at the end, as the rest of the line is (D3's ruling
R45: `deadtest.py`'s `rombad()`, for `a-nogtia-noise-s*`). (A jump to the
OS's reset entry, the hand-over up to 0.16's first build, still runs as a
cold start with the chips cleared and the PIA set as the OS sets them;
only an entry in the OS ROM counts: with `--swapchips` the reset vector
reads the other chip, $0DF0 on rev B NTSC, inside stage A's RAM code,
and since D3's Task 2 moved that code an instruction starts there.)
Three proofs that the suite needs nothing from the OS ROM after it:
- `--romtrap`: every instruction fetched from ROM at $C000-$FFFF after the
  hand-over is a `romtrap:` line (the first 8, then a count), RAM there
  (an XL/XE's OS switched out, `--ramc000`) not counted; so is an NMI with
  the OS in, at the address its vector names (the simulator models the
  OS's handler as a jump to VVBLKI). 0.16's first build's hand-over gave
  `romtrap: $F125`, the rev B OS's reset entry.
- A font in an empty socket (CHBASE in a 400/800 OS chip that isn't there,
  `--nochip` or `--sockets`, or under an XL/XE's OS switched out with no
  RAM there) makes the text screen all `?`: unreadable.
- `--font FILE` (`build/sfont.bin`): where the screen's font isn't the OS
  ROM's, each character shown on a text line (ANTIC mode 2) whose glyph
  differs from the suite's font is a `font:` line; with the cartridge off
  (its long memory test, whose font is characters 0-63 and whose sweep
  shows inverted bytes) characters 0-63 only.
A hang where a test runs: `--cpustop @LABEL` (a dead bank's label, looked
up in `build/dead<N>.lab` beside the `.car`, in the bank it is in) or
`--cpustop [BANK:]ADDR` stops the CPU at that instruction's first fetch
(a `cpustop:` line says when); time goes on and the chips keep what was
last written, so the border keeps the crumb the test painted
(`crumb-stop-ram`: the flow-first plan's Task 3).
The dead test's store (the flow-first plan's call C1: S, DDRB, DDRA,
PACTL/PBCTL bit 0): `--storewatch BANK` (`sim.py`'s `StoreWatch`, BANK
`DEADBK`, the RAM test's) looks at it each time the cartridge leaves a
bank: leaving BANK, a `store set: ddra=$xx ddrb=$xx s=$xx pactl=$xx
pbctl=$xx` line (each round's RAM test sets it again); leaving another
with it changed (DDRA, DDRB, S or a bit 0), `store: changed at T s (bank
b): <old> -> <new>`. A probe that puts it back before its bank is left
(`P_PIAF`) changes nothing; nothing before BANK is
first left, nothing after the hand-over (`b-*`, `store-intact*`).
`deadtest.py`'s `go-noE000`, `go-noD800`, `go-xl-romtrap`,
`memtest-romtrap` and `memtest-noE000` use all three (the last two also
check the long memory test's clock against the simulated time:
`clock()`), `--static` checks that only the show bank, SPKBK and the
bad-PIA round's NOPIABK and SPKNPBK have `handover` (every bank's
labels, `build/dead<N>.lab`, the banks this build makes: R52), that in
each it has no gate (`handover` is `ho_go`: POKEY's gate went with Mike's
ruling F14-2), that no bank has `ho_out`, `ho_pia`, `hp_pia` or `sq_show`
(the PIA's gate and R50's naming went with the flow-first plan's Task 8),
and that its code from `ho_go` ends in `JMP $BFE0` with no OS ROM read;
from the listings (`build/dead<N>.lst`) that every jump into `handover`
lands on its start, and that no dead bank has another `JMP $BFE0`; that
every write below $A000 in those four banks' listings is a named one (to
stage A's results only FX1's in the two speaker banks' `spk_loop`; the
others the two show banks' live input row's numbers, `LIVE`, their 8K
check's `$3F00`, and each `ho_go`'s `$033D`-`$033F`); that in those four
banks Y bit 6 is free (`static_ybit6`, call C2: no `LDY #` or `CPY #` of
a value with it set but a phrase's node or a named question, and after a
`TYA` nothing sets, flips or tests it); that NOPIABK and SPKNPBK touch no
PIA register at all (`static_nopia`); and `--layout` that the dead banks
are a run from `DEADBK` and SPKBK, NOPIABK and SPKNPBK after test 2's, each
with a dead bank's tail and CRC32, and that the font is where the
screens take it from (bank 0, the dead program banks, SPKBK, NOPIABK,
SPKNPBK).

**The 400/800's ROM board** (the service manual's Fig 4-10; not with
`--xl` or `--xe`, which keep their one 16K chip). Every socket gets
A0-A10, A11 on pin 18 and A12 on pin 21; pin 20 is S6 ($C000-$DFFF) on
socket D and S7 ($E000-$FFFF) on sockets E and F. (S6 was first taken as
$D000-$DFFF. Mike's 800 read the $E000 chip at $C000-$CFFF from socket D,
which only $C000-$DFFF explains.) Each Atari mask ROM
decides in its mask what pins 18 and 21 mean: the math chip (FP,
C012399) answers with both high (its 2K at a & $7FF), the $E000 chip (E,
C012499) with pin 21 low (A11 on pin 18; its 4K at a & $FFF), the $F000
chip (F, C014599) with pin 21 high (its 4K at a & $FFF). So in socket D
the FP answers at $D800-$DFFF, the E chip at $C000-$CFFF, and the F chip
at $D800-$DFFF with its upper 2K. `board()` makes from the sockets, for
each 2K of $C000-$CFFF and $D800-$FFFF, the chips that answer there;
$D000-$D7FF stays the I/O chips' (the F chip in socket D would answer
there too: not modelled). With each chip at home no chip answers at
$C000-$CFFF: an empty read. The options:

- `--sockets D=C,E=C,F=C`: which chip sits in which socket, C being `FP`,
  `E`, `F` or `-` (none); a socket not named holds its own chip, and the
  default, each in its own, reads exactly as the OS image. Mike's 800
  with the math and $E000 chips swapped is `--sockets D=E,E=FP,F=F`:
  the E chip at $C000-$CFFF, nothing answers at $D800-$EFFF, the F chip
  alone at $F000-$F7FF, the F and FP chips both at $F800-$FFFF.
- `--fight and|flaky`: two chips answering at once read as the AND of
  their bytes (`and`, the default), or the AND with each bit they differ
  in random per read (`flaky`).
- `--emptyread addr|ff|noise`: a selected socket where no chip answers
  (and `--nochip`'s range, and $C000-$CFFF) reads the address high byte
  (`addr`, the default), $FF, or a random byte each read (`noise`).

A real 800 is `--emptyread noise --fight flaky`: Mike's 800 read an empty
socket and two chips at once the same in the ROM map, `BITS VARY 0-7`.
The emulator Altirra's help agrees: a 400/800's and an XE's data bus
floats, an XL's has pull-ups and reads $FF (so the simulator's XL/XE with
its OS switched out and no RAM under it, a 16K 600XL, `--xl --ram 0x4000`,
reads $FF there: the address's high byte before 0.16's Task 8 fix
round). The defaults stay `addr` and
`and`, which the dead test's older checks were written with. The ROM
map's checks of a real machine (`map-800`, `map-mike-0` to `map-mike-3`:
Mike's four readings) pass the two options. The 8 Mbit dead test's
machine test reads the $F000 chip first, so it is right with them too
(`board-mike-real`, `board-home-real`); v0.15's, $C000 alone, was not.

`--romalias` acts on the address before the board; `--swapchips` swaps
the E and F chips' bytes (data only) wherever they sit; `--romchip`,
`--rompoke` and the other `--rom*` faults go with each chip's bytes, at
its image's addresses. `deadtest.py`'s `board-*` checks run the dead test
on it. `board-home` gives the same lines as `rid8-bntsc`. On Mike's
swapped board the $E000 chip answers at $C000-$CFFF, but $F000-$F7FF is
the $F000 chip's alone and the data at $C000 a listed $E000 chip's, so
the machine test says 400/800 and there is never an `OS $C000` line: `board-mike-real` (noise and flaky, as a real
800 reads) shows `UNSTABLE` at $D800, $E000 and $F000; `board-mike` (the
defaults) `NOT THERE` at $D800 and $E000 and `UNKNOWN` at $F000;
`board-mike-flaky` `UNSTABLE` at $F000. `board-home-real` is a good 800
whose empty reads vary: its three lines, all `PASS`. The `mach-*` checks
are the machine test's own: an XL/XE whose $C000-$CFFF reads $FF or
has a bit that varies is still an XL/XE (`mach-xl-ff`, `mach-xl-noise`),
and so is one whose chip holds the 400/800 OS, with $C000 its own data,
$FF or one unsteady bit (`mach-tr-*`, both translator ROMs: never a
PASS); a 400/800 board that reads steady $FF or an unlisted chip's data
at $C000 is taken for an XL/XE (`mach-800-ff`, `mach-c0-unlisted`: the
rule's cost, no PASS); and with the $F000 chip made unknown $C000 alone
decides (`mach-fb-noise`, `-addr`, `-ram`: a 400/800; `mach-fb-ff`,
`-xl`, `-xl-ff`, `-steady`: an XL/XE).

`tools/rommaptest.py` runs the ROM map's checks (carttest's `run`, a look
every 0.37 s: the map's reads turn the screen off below its last row, a
third of each frame, and a step of no whole number of frames keeps the
looks from all landing there): a normal 800 (NTSC and PAL), an XL/XE,
a 130XE (`map-xe`: `--xe --xejunk`, the XL OS at $C000-$CFFF and
$D800-$FFFF, both lines whole and nothing else named),
Mike's 800 as he read it in four steps (`map-mike-0` to `map-mike-3`,
with `--emptyread noise --fight flaky`; the $E000 chip named at
$C000-$CFFF) and with the simulator's other reads (`map-mike-addr`,
`-flaky`, `-noise`), the $F000 chip in the math socket (`map-f-in-d`,
from the model only), an empty socket reading
$FF on 8K of RAM, a changed byte and an address line (a chip's line
broken where its offsets break), more lines than a screen (SELECT), and
no RAM. The 8 Mbit image: `map-8mbit-layout` checks every bank is the
`.rom` (bank 127's header and vectors bank 0's), and `map-old8m` runs it
from bank 127 as an older 8 Mbit MaxFlash does (`.car` type 42, made
before the checks). Its own file, so the dead test's suite stays as it
was.

### The three ways' checks (`tools/controls.py`)

Ruling R-3W (`docs/superpowers/specs/2026-12-19-three-ways-design.md`):
every function a prompt offers is answered by one key, one console key and
one stick direction on either port. `tools/controls.py` holds that as one
table and makes the checks from it; `deadtest.py`, `carttest.py` and
`disktest.py` each add `controls.checks('<suite>')` to their `CHECKS`.

- `MAP`: function -> (KBCODE, CONSOL bit, PORTA nibble bit), the spec's
  table. `PROMPTS`: the inventory's 27 prompt places (D1-D10, S1-S17), each
  with the functions it offers, the effect a check looks for, and the ways
  the spec's "Where three can't be" leaves out. `NEVER`: the fault scout's
  never-run combinations (not simulated).
- `WALKS`: how a prompt is reached: an image, its simulator options and
  the steps to it, each (prompt, the text that says it is up, the function
  or digit that leaves it). No time is written or measured (ruling T2-2):
  every press is `sim.py --on` (below), made when the step's text is on
  the screen, each step after the one before, so a task that moves a
  prompt in time changes nothing here. A press is a 0.5 s tap (ruling
  T2-4: a short tap must be taken; a check that fails on it is a finding).
  The check's one look (`judge`) reads sim.py's `on N: T s` lines and its
  screens at T and T + 1 s: a walk that stopped says at which step.
  `python tools/controls.py --list` prints every prompt's walks and the
  checks counted by kind.
- The checks: `3w-<ID>[.<walk>]-<fn>-<way>` (one way of one function: the
  press and its effect within 1 s; way `key`, `con`, `s1`, `s2`);
  `...-<chip>out[-xl|-xe]` (another chip out, this way still acts: the
  400/800's random bus, `--emptyread noise`, and the XL/XE's $FF one; the
  image's first prompt only, the rest being the same code); `...-noalias`
  (every input the prompt has no function for: a plain key, SHIFT,
  CONTROL, BREAK, fire 1 and 2, the other console keys and directions
  together, then each other function's letter: nothing happens); `3w-held-<input>` (held from power-on, another chip's way
  still goes on; `stick1`, `stick2`: the other stick's); `3w-out-<chip>
  [-<chip>][-xl]` (the chips out from power-on, the ways left pressed in
  turn: a tape or a disk, the results page; the cartridge, the suite reached,
  and `-noram` the loop: [On to the suite with any chip out](#on-to-the-suite-with-any-chip-out-the-three-ways-plans-task-2c));
  the dead test's own, `dead()`: `3w-lost-pia`, `3w-lost-gtia`, the dead
  test's `3w-both`, `3w-tap-<group>`, `3w-D6-key-untrusted` ([The dead
  test's readers](#the-dead-tests-readers-three-ways-the-three-ways-plans-task-4)),
  `3w-D6n-*`, `3w-D7-nogo`, `3w-D8-nogo` ([The turns'
  readers](#the-turns-readers-three-ways-the-three-ways-plans-task-5)).
  The standalone's (`D10`, walk `dalone`: a fault, as its keys are read on
  one only) code again has the effect `top`: its code plays round after
  round by itself, so a sound after the press says nothing; the press is
  made 3.5 s after the text, in the code's beeps, and the doom's first
  note must start within 1 s ([The long memory test and the
  standalone](#the-long-memory-test-and-the-standalone-three-ways-the-three-ways-plans-task-6)).

## The MiSTer fault core

The [A8 MiSTer Fault Test Core](https://github.com/grimmaceil/A8-Mister-Fault-Test-Core)
(`Atari800_Faults.rbf`) is a fault-injection build of the MiSTer Atari800
core, made to check the dead test on sick machines without pulling chips.
It runs the cartridge on the core's own CPU, ANTIC, GTIA, POKEY and PIA,
cycle by cycle: a second opinion beside `tools/sim.py`. Both are models;
where they disagree, a real machine or the Altirra Hardware Reference
Manual decides.

- **The faults.** Its Faults page in the OSD takes one RAM fault and one
  chip fault at a time: stuck RAM bits, a bank missing, OS chips out or
  flaky, POKEY, PIA, GTIA and VCOUNT faults, a flaky cartridge byte. A
  48-byte `.flt` faults file sets any number at once and adds more:
  several RAM bits, bits stuck on OS, cartridge or all reads, GTIA or
  ANTIC not there, PORTB bit 0 low, TRIG3 low, RDY held, supply noise. A
  loaded file is remembered across core loads, and a "Faults file ACTIVE"
  popup shows at each reset while it is in force.
- **How the dead test is checked with it.** The core's
  `docs/TEST-SCRIPT.txt` is the step-by-step run on a MiSTer with
  the newest `diag-cart-8mbit-v0.16.N.car` (v0.16.29 at part 1; the
  `.bin` beside it is the MaxFlash's), genuine OS ROMs and CPU speed 1x. Each
  step picks a fault on the Faults page or loads one of the sample files
  in its `faults/` (37 since the scout's part 1), presses F10, and says what the dead test should
  show and say: "VCOUNT stuck at 0" gives `ANTIC BAD`, `pia-out.flt`
  gives `PIA BAD`, `bad-version.flt` must be refused. To end a file's
  faults: load `none.flt`, then F10. Its `sim/flt.py` writes new `.flt`
  files.
- **Where a fault locks the machine** (the flow-first plan's Task 3:
  Mike's request, from the fault runs that froze). Each test paints the
  border with its part's crumb as it starts (the guide's "The crumbs"
  table: RAM $30, the OS $04, the PIA $A4, POKEY $44, ANTIC $84, GTIA
  $64), and a result's status takes it back: a run that freezes on a
  dark border names the test it stopped in. Red, green, yellow and
  orange are a result's, never a crumb (`mksignals.py --crumbs`); a
  black border at a round's start is the cold start's, just before the
  RAM test's crumb.
- **By machine (D3's FX6, the diag's side).** "Empty reads: Like
  hardware", the default and every sample file's, reads a random byte on
  a 400/800 and on the 130XE setting (RAM XL 128K), and $FF on an XL/XE
  at 64K (`fault_inject.vhd:782-784`; `fault_config.vhd:165-166`); a
  missing RAM bank reads the same. In the checks: `BUS800`, `XE3` (with
  it `--nopia`, `--nopokey` and `--nogtia` read random) and `XL3`
  (`carttest.py`). So several faults differ by machine. What the D3
  cartridge does (the core's `docs/faults-design.md` 11.3 has every row,
  as the MiSTer fault run's v0.16 did it, each marked "until FXn"):
  - **OS $E000 or $D800 chip out, or a bit flaky:** the 400/800 only (an
    XL/XE ignores a chip-out pick, `fault_inject.vhd:811`). Like
    hardware gives `UNSTABLE` with RAM (FX7) and with none; `NOT THERE`
    only with "Last bus byte". With no RAM the good partner chip says
    `PASS` (FX11; v0.16 said `WRONG SET`).
  - **XL/XE, a part of its OS flaky:** the chip judged whole: with RAM
    `OS XL/XE   UNSTABLE` (FX7); with none the flaky part `UNSTABLE` and
    the other three `UNKNOWN`.
  - **POKEY timer 4 dead:** a red border, doom, POKEY's code and the end
    on the speaker (FX1; v0.16 played the charge on a green border).
  - **PIA DDRs read FF:** `ZERO PAGE OK`, `STACK OK`, every bank `NO
    RAM`; the no-RAM round names the PIA about 43 s later on a 400/800,
    49-55 s on an XL/XE (since the signals' Task 13: 1.6 s later). The
    same on every machine.
  - **PIA out:** on the 64K XL/XE calm: `ZERO PAGE BAD`, `STACK BAD`,
    every bank `NO RAM`, the no-RAM round's `PIA BAD` at about 42 s
    (only C, D and the PIA spoken), never on. On the 400/800 and the
    130XE setting the RAM rows flicker, one doom note is held and
    nothing is named: with RAM a key no longer goes on (FX2's gate,
    `go-nopia-noise-*`); with none the round never starts.
  - **PIA A0 at 0 or 1:** `PIA BAD`, "pia bad", the OS `NOT CHECKED`
    (FX8; v0.16 took an XL/XE with A0 at 0 for a 400/800 and its OS for
    three unknown chips), and nothing goes on (FX2). A 16K 400/800: bank
    1 `NO RAM` (bank 2's absence lands there), then the no-RAM round's
    `PIA BAD: REGISTER SELECT`.
  - **PIA A1 at 0 or 1 from power-on:** with RAM the dark screen, a red
    border and one note, on every machine, and no key goes on (FX2;
    v0.16's XL/XE went on to `FOUND: 400/800`, `ALL PASSED`). With no
    RAM, on the core's buses (random, or $FF), the PIA is named about
    45 s on a 400/800 and 51 s on an XL/XE, and since the flow-first
    plan's Task 2 again every round (FX12, above; before it the next
    round stopped: a still screen, one note held).
  - **PIA A1 at 0 or 1 from 30 s, with RAM:** since the flow-first plan's
    Task 2 the dead test no longer hands over by itself: a good machine
    loops, and its pass now reads the sticks every frame, so at 30 s (the
    second round's hold) the read gets the PIA's other registers, up and
    down held, as from power-on: the screen dark, one note held (the
    charge's first and the green flash on a 400/800 at 0, doom's and red
    on an XL/XE at 1), no round after it; a press meets the hand-over's
    PIA gate and doesn't go on (as `c-pia-a1-key`'s from power-on). Not
    yet named there: the plan's Task 13
    takes this case (`in-a1-late`). Gone on before 30 s (the checks'
    `GO8M`, 17.35 s), the suite's menu says
    `DEAD TEST         PIA BAD` (FX5), and on an XL/XE "at 1" bank 4 and test
    1's lines say `NOT CHECKED` (FX9; v0.16: bank 4 `NOT FOUND`, `OS
    XL/XE unknown`). Before Task 2 the dead test handed over first
    (17.44 s on a 48K 400/800, 18.19 s on an XL/XE): Mike's "pia a1 0/1
    at 30 goes undetected" on the core.
  - **VCOUNT stuck at 0 or 200:** junk in mixed modes (the MiSTer
    flashes and rolls); after a key the suite runs with no picture, by
    its sounds (FX3; v0.16 hung).
  - **ANTIC, GTIA, POKEY or the PIA found bad, then a key:** the suite's
    menu and results page `DEAD TEST         <part> BAD`, the final result
    a fault with the part's code (FX5; v0.16 said nothing of it).
  - **`overvolt.flt`:** calm on the 64K XL, never on; on the 400/800 and
    the 130XE setting one doom note held, and no longer on to the suite
    with the RAM bad (FX2, `go-overvolt-*`).
  - **`gtia-out.flt`:** the round in the dark on the 64K XL; on the
    400/800 and the 130XE setting the dead test goes on by itself at
    about 2 s, before any word (a scratch model; FX10 is not built: it
    waits for Mike's look at `TEST-SCRIPT.txt` step 14). With no RAM on
    a random bus: one held note, nothing named (until D4).
- **More:** its README (install, the Faults page, the build on Quartus
  Prime Lite 25.1) and `docs/faults-design.md` (section 11: what the dead
  test should show for each fault).

## Documentation pictures

`python tools/docshots.py` runs the simulator on the release builds (the
tapes, the cartridge, and for its menu picture the boot disk,
`build/diag-disk.atr`) and saves the screens in `docs/img/`. It needs
real ROMs (`--sysroms`) for the font and the ROM names, and the MiSTer
core's palette (`--palette`, `ntsc.act`), so the colours are the core's.
Neither is in this repository.

Each scenario in `RUNS` takes a picture a set time after some text first
shows on screen; a trigger that starts with `^` must start a screen row
(the RAM tapes' page test shows the program's own strings in the top
rows). With `--auto` the simulator presses on about 0.25 s after a result
appears, so those pictures use a short delay. `ANNOT` holds the numbered
callouts; `--annotate` redraws them without running anything. The raw
screens go to `docs/img/raw/` (not in git). The video test's first
picture (`av-02-gtia`) is left out of the runs: the simulator can't draw
its moving sprites as they really look. Its second page, the video modes
(`av-03-modes`), is drawn by `tools/antic.py`, which `sim.py`'s picture
hands any display list with more than GRAPHICS 0 text: the bitmap and
GTIA modes, the scrolls, and the registers as they were on each scan
line (no players or missiles). The 16k menu pictures walk tests 1-6 by
their keys and then open line 8, the results (`--walk 1234568`); test 7
shows there as not run. (The simulator's 32k+
menu doesn't take the number keys, so it has no results picture of its
own: the page is the same.) The dead test's pictures run the 8 Mbit
image: a pass, a fault (bank 2, D4), and with no RAM at all the ROM
phase's $E000 line (`dead-noram`).

## Lessons learned

Notes from the sessions, for whoever works on this next.

**MADS**
- Labels are case-insensitive: a macro or routine named like a variable
  (`DELAY`/`delay`, `chsum`/`CHSUM`) clashes.
- `.if .def X .or .def Y` doesn't do what it reads as: use `.ifdef X` /
  `.elseif .def Y` chains. A wrong one here once blanked the menu's names.

**The hardware**
- A 400/800 has nothing at $C000, and an idle bus reads back anything:
  tell the machines apart by the PIA port B direction, not by a byte.
- ANTIC's blank-line instructions ($x0, $70 included) have no address,
  even with bit 6 set: test the low nibble before taking bit 6 as LMS. A
  display list generator that got this wrong scrolled the whole page.
- A cartridge in a 400/800 disables the RAM under it in hardware: no
  program can see it (a 48K 800 with BASIC shows 40K). An AtariMax can
  switch itself off ($D580 on the 8 Mbit; $D510, the 128K one's, selects
  bank 16 there) and back on (a bank select), which is how the diag
  cartridge counts and tests that RAM. Every other RAM test can only
  say so: `CARTIN` (BADMASK's entry 15), set by tape 1's `cartchk`, read
  by stage 1's results, stage 2's summary and the menu's line 0.
- An empty address reads what was last on the bus, and with ANTIC
  fetching a blank screen that can be $00: the OS's own cartridge test
  ($BFFC = 0) took an empty 400/800 slot for a cartridge. `slotrom` reads
  it eight times with ANTIC's DMA off, at different points of the line.
- With a cartridge in, a 400/800 still boots a cassette (START held) or a
  disk (when the cartridge's $BFFD bit 0 asks for it, as BASIC's does):
  the OS's boot enters the program at load+6 before it would start the
  cartridge (OS rev B $F1E1-$F20F, $F301-$F37B, read from the ROM
  itself). An earlier note here said a cassette won't boot with one.
- Every read or write refreshes the DRAM row it touches, so a march (which
  touches every row all the time) can't see a refresh fault. The long
  test's refresh check leaves the RAM alone with the screen off; ANTIC's
  refresh counter is 7 or 8 bits depending on the chip (Altirra Hardware
  Reference Manual), and some later RAM chips need the 8.
- POKEY's fast pot scan can't read paddles: the counts are 114 times
  higher, and it turns off the transistors that empty the capacitors
  (Altirra Hardware Reference Manual, 5.9).
- The OS's cassette boot reads one record past the count it was given:
  every file needs its EOF record.
- The sampled sound plays with the screen off: ANTIC takes the processor
  on every line it draws, which makes the samples late and uneven.
- Anything a program changes in itself (the boot's page operands) must be
  at its final value in the CRC the build stores.
- Counting a RAM test's banks by "was there something to test above the
  program" misses bank 1 when the program sits above $4000 (the 32k+
  image): count the banks the RAM reaches.

**The MiSTer Atari800 core**
- Its "Boot Tape" holds START and boots the tape; "Load Tape" only mounts
  it (for a BASIC `ENTER "C:"`). It can't rewind: loading the image again
  starts it over. It pauses the tape while the motor is off, so a second
  stage loaded minutes later still works.
- Its built-in OS and BASIC are replacements, not Atari's (their CRC32s
  are in no table: `UNKNOWN` is right). A `.car` given as the BASIC ROM
  loads 16 bytes off (the header wraps): see section 10 of the design.

**Working on it**
- The simulator found real bugs in the pictures (a ramp over its label,
  lost key marks, a stale FAIL), so the pictures are worth regenerating
  after a screen changes.
- The 8K images are tight: check the free bytes (`build/*.lab`) before
  adding to one, and expect the `.error` guard rather than a crash.
- MADS reads `#>label+40` as `(>label)+40`, and an operand that starts with
  `[` as something else: write `#>[label+40]` and `$100*[n]`. It also turns
  `sta $0000,x` into zero page,X: `sta.w` keeps it absolute. `.rept`'s
  counter is `.r`; `@`, `@+`, `@-` are anonymous labels (macros included).
- With no RAM, storage is the CPU's registers, the stack pointer (TXS, as
  long as nothing pushes), the V flag, and the PIA's direction registers
  (ORA/ORB $FF first); every page needs its own instructions (no pointer),
  a "call" returns by a register (or, with a RAM page, through a vector
  there), and a sequence is a code path or a table walked by Y.
- Waiting on VCOUNT: `FRAMES n` (wait for 0, then not 0) is n-1 whole
  frames at least; begun as VCOUNT turns 0, its first is a line or two. A
  timer check that needs a frame takes `FRAMES 2`.
- Every wait on a chip is counted: a VCOUNT stuck at one value (an ANTIC
  partly dead) stopped the dead test's round at its first screen until
  each wait gave up after 256 tries. A wait that paces its tries with two
  WSYNCs reads VCOUNT every second line, each value once (read at once
  first: a wait begun on its value's second line would miss it, a frame
  lost), and one that gives up has still taken about the time it would
  have, which a timer check across it needs. The suite's own frame wait
  (`vsync`) had no count until D3's FX3: a key after `ANTIC BAD` went on
  to a suite that sat in it for good. The suite has RAM, so its counts
  may use it; and a test that can't time its frames fails rather than
  waits (`tframe`).
- A test RAM image of all zeros can hide a bug (a 256-byte count wrapped
  to 0): the simulator's extra RAM holds power-on junk.
- A CRC-8 is 1 in 256: an unlisted chip's region matched a floating
  bus's (a Supermon variant in `_sysroms`). The ROM phase calls a region
  `NOT THERE` only when it is also not full (some bit never 0 or never
  1): real code always is full, a floating bus never is.
- A press that restarts a loop must not trap it when held: a key, fire or
  START stuck down stopped every word at once and restarted the turns
  forever. The ROM phase now skips a turn's phrase when an input is
  already down (`rd_h`), and the turns go on.
- With no RAM, what must outlast a word has to fit Y or a chip's
  register. The hold needs the turn and the line after the words: the
  phrase's nodes say both, in pages chosen by two PIA control bits that
  change no pin (PACTL and PBCTL bit 4 with bits 5 and 3 set).
- State kept in a chip is only there if the chip is: read it back before
  trusting it. With no PIA, $D302 reads the floating bus ($D3): the node
  page read as page 0 and a 400/800's turns spoke the XL/XE's nodes, and
  never reached `PIA BAD`. `--nopia` in the simulator is that machine.
- Reading twice to see a bit change proves nothing once the bit is
  seen: a later single read may get either value. The machine test
  sends $C000 data with any difference seen, but not in all eight bits,
  straight to "XL/XE", and never on to a CRC of single reads.
- Before the screen goes off between banks, point ANTIC at a short list
  of the bank's own (`SETDL dtop`, the title row): the next display
  bank's first frame otherwise drew the old pointer's target in the new
  bank (every line of it, for one frame).
- A new check must fail on the build before the change, or on one broken
  on purpose; one that passes there proves nothing. Several did at first
  (the ROM phase's speech count, the key restart, the whole-chip rule).
- A probe for RAM must not ask the RAM it is looking for to be good.
  `xebanks` (`xlram.asm`) found a 130XE's extended RAM by writing $5A to
  main RAM's $4000, $B0 with extended bank 0 in, and wanting both back.
  With a bit of bank 0's $4000 stuck opposite to $B0 (D7, D5 or D4 low;
  D6 or D3-D0 high) the $B0 came back wrong, the machine was taken for
  one with no extended RAM, banks 5-8 were skipped without a word, and
  the summary said `ALL PASSED` under `FOUND: ... RAM 128K` (`boot.asm`'s
  probe, an inverted byte seen not to land in main RAM, still counted
  it). Any other stuck bit there was caught, as bank 5. Found 2026-11-27
  by the boot disk's first 130XE checks; fixed the same day: main RAM's
  $5A surviving the write is the proof of banking, and what bank 0 reads
  back is `march2`'s to report (`xe-bank5`, `xe-bank5-hi`). Every RAM
  test with `xlram.asm` had it: the RAM tapes, the 32k+ tape, the 16k
  memory test, the boot disk and the cartridge.

## Contributing

Issues and pull requests on GitHub are the way to reach the author (email
isn't checked). Reports from real hardware are as welcome as code: the
machine, OS revision and RAM, the file, and what the screen and the beeps
said.

To add a test to the system tapes:
1. A file `src/system/t_xxx.asm` with the test, ending through `tend`
   (the result: `BADMASK+test` holds the failed items as bits).
2. A `WANT_XXX` define, its `icl` in `system/main.asm`, its entry in
   `tlist.asm` and its name in `common.asm`'s `tnames`.
3. The tapes that get it in `TAPES` (`tools/build.py`); watch the 8K
   budgets.
4. A short simulator run (`--auto`), a picture in `docshots.py` if it has
   a screen, and its items in the user guide's item table.

Keep [the rules](#the-rules-the-code-keeps): no timers, two keys for
everything, the same test numbers everywhere.

## Attributions

- **ROM identification:** the CRC32 table combines these sources (the
  design document, section 10, records how they cross-check):
  - the [atari800 emulator](https://github.com/atari800/atari800)'s
    `src/sysrom.c`, for whole images;
  - [MAME](https://github.com/mamedev/mame)'s `src/mame/atari/atari400.cpp`
    and `hash/a800.xml`, per chip and for the BASIC cartridges;
  - Freddy Offenga's *Atari 8-bit Operating Systems* (OSROMS.TXT v3.3),
    for dates, systems and part numbers.
- **The "hello" recording:** `En-us-hello.ogg` by Dvortygirl, on
  Wikimedia Commons, public domain; prepared by `tools/mkhello.py`.
- **The spoken words' voice:** [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)
  by hexgrad, the voice af_heart (the weights and the
  [kokoro](https://github.com/hexgrad/kokoro) library, Apache-2.0), its
  G2P [misaki](https://github.com/hexgrad/misaki) (Apache-2.0) and
  spaCy's [en_core_web_sm](https://github.com/explosion/spacy-models)
  (MIT): generation-time tools only (`tools/mkvoice.py` makes
  `src/deadtest/words/<name>.wav` with them; nothing of theirs is in the
  release files). The words were espeak-ng's before 2026-12-14.
- **Tools:** [MADS](https://github.com/tebe6502/Mad-Assembler) by Tomasz
  Biela (Tebe); [py65](https://github.com/mnaberez/py65) by Mike
  Naberezny; [Pillow](https://python-pillow.org/).
- **Testing:** the [MiSTer Atari800 core](https://github.com/MiSTer-devel/Atari800_MiSTer),
  and its fault-injection build, the
  [A8 MiSTer Fault Test Core](https://github.com/grimmaceil/A8-Mister-Fault-Test-Core)
  ([The MiSTer fault core](#the-mister-fault-core));
  [AspeQt](https://sourceforge.net/projects/aspeqt/) (Fatih Aygün and
  contributors) for cassette playback over SIO2PC.
- **References:** *Mapping the Atari* (Ian Chadwick), the *Altirra Hardware
  Reference Manual* (Avery Lee), *De Re Atari*, Atari's OS and hardware
  manuals; for the 6502's cycles (`sim.py --cycles`), John West's and
  Marko Mäkelä's *Documentation for the NMOS 65xx/85xx Instruction Set*
  ([64doc](https://www.nesdev.org/6502_cpu.txt)); for ANTIC's, the
  *Altirra Hardware Reference Manual*'s chapter 4, Altirra's source and
  the MiSTer core's `antic.vhdl`. The hardware facts come
  from general Atari knowledge and these works; a line-by-line check
  against *Mapping the Atari* is still an open item.
- **The GHDL testbench:** `tools/ghdl/tb_cycledump.vhd` and
  `tools/ghdl/cyc_probe_pkg.vhd` are derived from Mark Watson's Atari800
  core ((c) 2013 mark watson) and are not under the MIT license: they are
  under his terms, non-commercial use only (his notice is in `LICENSE`
  and in each file's header; [Cycle-exact mode](#cycle-exact-mode), the
  cross-check against the fault core). `tools/ghdl/cycledump.py`'s patch
  anchors quote single lines of the core's own files, each under its own
  terms.
- **Prior art:** Atari's SALT and Super SALT diagnostic disks, and
  Sys-Check.
- The programs contain no Atari ROM code. The simulator and the pictures
  used the author's own ROM files, which are not distributed here.
