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
python tools/build.py --deploy     # the build number raised (v0.17.N), the same build, then the release files to the MiSTer share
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

The version is `VERSION` in `tools/build.py`, `'0.17.N'`: the release
(0.17) and the build number N, 1 to 99, which goes up by one with each
deploy to the share (the build-number design,
`docs/superpowers/specs/2026-12-12-build-number-design.md`). `VDEFS` gives
the assembler its three parts (`VMAJ`, `VMIN`, `VPAT`). It goes into every
release file's name (`cassettes/diag-...-v0.17.N.cas`; `build/` keeps the
plain names, which the simulator examples below use) and onto every title
row: `screen.asm`'s header (`V0.17.N` in seven columns, eight from
v0.16.10, `VERLEN`; a title longer than 33 columns, 32 from v0.16.10,
leaves the version out: test 3 on `diag-16k-02-system`, say), the dead
test's (`screen0.asm`, the 8 Mbit's and the standalone's: its fill
shorter by the version's columns, so the row stays 40 and nothing after
it moves), its serial title line (`conram.asm`'s `ca`, `DEAD TEST
V0.17.N`) and the ROM map's (`main.asm`'s `title`). The build number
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

Only `--deploy` copies the release files to the share's `_diag` folder.
**The share** is one folder: `_sysroms/` (the ROM dumps), `ntsc.act` and
`pal.act` (the palettes), `_diag/` (the deploys). `tools/share.py` is the one
place that reads where it is: the environment variable `ATARI_SHARE`, or else
`tools/share.local`, one line with its path, such as `//nas/share/ATARI800`
(keep it out of git: list it in `.git/info/exclude`). A plain build needs
neither; what does need the share fails with `NO ROM SHARE` and what to set.
For a deploy the environment variable `ATARI_DEPLOY_DIR` names another folder, as
`tools/buildtest.py`'s checks do. A deploy raises the build number first (it
rewrites `build.py`'s `VERSION` line: commit that with the deploy and its
`CHANGELOG.md` line), builds, copies, and then prints the dead test's known
gaps (`KNOWN GAPS (n): name ...`, `deadtest.py`'s `KNOWN_GAPS`: a deploy
is never silent about them) and `v0.17.N deployed`. A build that fails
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
(`diag-rommap-v0.17.N.car`), but isn't one yet: it stays out of `carts/`.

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
| `system` | `diag-8k-02-rom` ... `-06-video`, `diag-16k-02-system`, `diag-16k-03-hello`, `diag-controls` | `src/system/main.asm`; the `WANT_*` defines pick the tests, `MENU` adds the menu, `TAPENO`/`SETNO` the names and the "next tape" line. The 8k ones in parts (`PART2`) |
| `build_one16` | `diag-16k-01-ram` | stage 1 (`ONE16`) with stage 2 inserted into the same image at the address it was built for, one load |
| `build_one32` | `diag-32k-xl-xe` | stage 1 (`ONE32`), stage 2 and the system tests in one image; the addresses depend on the sizes, so a few rounds settle them |
| `tape2` | `diag-8k-memtest` | `src/tape2/main.asm` with `OWNTEST` (page-tests its own RAM), `NOXL`; in parts (`PART2`) |
| `build_bounce` | `diag-16k-memtest` | the same source with `BOUNCE`: two copies that take turns, each testing the other's RAM; a relocation bitmap made by assembling at $0800 and $0C00, checked byte for byte against both. Copy B is at $8000 on an XL/XE and a 48K 400/800 (`BOFFXL`). `BOUNCE` sets `XSWEEP`: one March C- over a range list of all the RAM the copy reaches, cut at the bank edges so each range's errors go to its own bank (`ramtest.asm`'s `rngbank`), the RAM under an XL/XE's OS in the same sweep (`xlram.asm`'s `osout`); no address test on main RAM. Then, in copy A's half, the refresh check (`retain`, `rwait`): the list filled with $00 and with $FF, each left 5 s with the screen and NMIs off and the CPU in a frame-counting loop, then read back; the 130XE banks' cross-bank values wait the same 5 s |

**An 8K tape in parts** (`PART2` in its `TAPES` defines: every 8K tape,
the sound tape since the board's `PAINT` took its last 38 bytes; the three-ways plan's Task 8, [The 8K tapes in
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
| RESULTS | `src/system/main.asm` with `DISK` and `RESPC`: the results page and the final, with test 1's ROM lines (`t_rom8.asm`'s `rominfo`, not its readers; `NOXLREPL` as the ROM piece, for the same name numbers) | $0900, at most $1BFF | 38 |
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
parts: its later parts as `build/` has them; the 16K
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
| `diag-8k-05-sound`, `diag-8k-memtest` | boot (4), the 8K program, the 16K one (`mkatr.choice`) | `src/disk/setboot.asm`: RAMTOP under $40 the tape's program (its start part, `DSKAT` 5, then its program behind it), else the 16K one, loaded by `dload.asm`'s DLBOOT from `build/settab.asm` (`SETTAB`: each program's first part) and entered at $0806. The 16K sound program is `system` with `HELLO16` (`SAMPLED` with the recording in the image, as `diag-16k-03-hello`), named as the 8k sound tape; the 16K memtest is `diag-16k-memtest`'s |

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
the cartridge off (`undercart`, `ldmem`, `t_rom`'s `t1_win`), and `mkcar.py` gives all 128 banks the tail (the dead
test's banks run from bank 5, test 2's (`KBBK`), with the
chip probes, test 7's (`SYSCBK`), the extra banks' (`XRBK`: [The room, the board's name and the
count](#the-room-the-boards-name-and-the-count-2026-12-28)) and the menu's (`MENUBK`) after them; the rest hold the tail alone: the bank
table, below)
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
  off from a routine in low RAM; since 2026-12-28 that code is in the extra
  banks' bank, `XRBK`, with `xr.asm`, and bank 0 calls it there by `XBGO`:
  it had no room for the extra banks' test). Its screens' font is the suite's own,
  in this bank at $BC00. After the RAM test's last bank it runs the
  dead test's quick chip probes again, in test 2's bank (`chipchk`: see
  [The chips again (D3's FX5)](#the-chips-again-d3s-fx5)); 136 bytes are
  left before the font (171 before the flow-first plan's Task 17, 96 before
  the three-ways plan's Task 2b, 54 before its Task 3), and 40
  after it (`held`, the RAM test's `HELD:` row: [The cartridge's
  inputs](#the-cartridges-inputs-inok-the-flow-first-plans-task-17)).
- **Banks 1 and 2, the system tests:** `system/main.asm` twice, with test
  1 and tests 3-6 (and test 2 in a bank of its own, below, and test 7 in
  another, `SYSCBK`, after test 2's: the
  flow-first plan's Task 18 moved it out of bank 2, which had 29 bytes and
  needed about 300 for the tests' endings and `NOT TESTED`; bank 2 has
  1,089 now, test 7's bank 2,160). Each has the
  tests only: the menu, and with it the suite's start and its end, has a bank of its
  own (`MENUBK`, `system/main.asm` with `MENUBANK`: [The menu](#the-menu-menuasm)). A test in
  another bank is a thunk that sets
  `XREQ` and switches to the bank `xgobk` names (`KBBK` for test 2, `SYSCBK`
  for test 7, `MENUBK` for $80; the long memory
  test's loader, 8, is bank 1's). Their font is the copy in RAM bank 0 makes
  as it goes on to them (`tomenu`). Test 3 (the console keys) was in bank
  1 up to 0.16's Task 5: it moved to bank 2, `yesno` with it (test 3 was
  bank 1's only test that asks), to make room in bank 1 for test 1's
  double read and its skip (the coordinator's ruling R27; the cartridge's
  banks are free: a whole test moved, no tested code trimmed). Test 2
  (the keyboard) moved out of bank 1 in D3's FX9, for the same reason:
  test 1's live-port checks took more than bank 1 had (see [The machine,
  the PIA and the chips' results](#the-machine-the-pia-and-the-chips-results)).
- **From bank 3:** the long memory test's image (`CARMEMBK`, built with
  `OWNFONT`: its font in the image; two banks, 35 pages, since the
  three-ways plan's Task 6: [The long memory test and the standalone:
  three ways](#the-long-memory-test-and-the-standalone-three-ways-the-three-ways-plans-task-6)), which
  `src/cart/ldmem.asm` copies to $0800 before switching the cartridge off;
  at its end it switches bank 0 back in and the cartridge skips straight
  to the menu (two marker bytes at $07FE). After it, from bank 5
  (`DEADBK`, by its label), the dead test (below). The "hello" sample (`hello_pak`, test 6's) has a
  bank of its own (`HELLOBK`: `hellobk.asm`), from `HELLOADR` ($B000),
  played from low RAM.
- **Test 2's bank** (`KBBK`: the first after the word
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
  chips' bank and as test 2's (BB1 kept the count as it was);
  since the flow-first plan's Task 18 test 7's bank (`SYSCBK`)
  took the chips' bank's place in the count; since the join the count is every bank in use, each once. Bytes free (this build): bank 1 392, bank 2 1,089,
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

The cartridge's banks from `DEADBK` (5) on are the dead test (`src/deadtest/`; the plan
`docs/superpowers/plans/2026-12-24-one-page.md`, Mike's rules
`docs/superpowers/specs/2026-12-23-one-flow-one-page.md`; what was there before, with its
history, is in git: this file at 92d378d). Every other bank's
tail carries the OS's diagnostic flag ($BFFD = $80) and an init address
($BFE8) that selects bank `DEADBK` and jumps to its $A000; the dead banks carry an
ordinary header (init: the `rts` at $A006). So at power-on, in whichever
bank the cartridge starts, the OS jumps to the dead test before it reads
RAM or sets a chip (checked in all seven OS ROMs: rev B's $F125 path writes
one zero-page byte and two stack bytes, reads none).

**One flow.** A round is: the start (`start.asm`), a store for the page (`ramrow.asm`'s
`RFIND`), every row's test in the page's order (`row.asm`), the page judged, shown and said
(`page.asm`), and again until a key goes on. There is one path: a bad PIA, POKEY or ANTIC
changes what a row says, never where the round goes. The one split is the store: with no RAM
bank good for the page each row is tested, shown in its place and said by itself.

| Bank | What |
|---|---|
| 0-2 | the suite's code |
| 3-4 | the long memory test's image |
| 5 | each round's start (`start.asm`, `DEADBK`) |
| 6 | the suite's "hello" (`hellobk.asm`, `HELLOBK`: data, test 6 plays it) |
| 7-22 | the rows (`row.asm`, `ROWB` + the row's number, 0 the PIA to 14 POKEY, an XL/XE's MMU the eleventh: [the page's rows](#the-pages-rows-rowasm)); the last holds only two phrases, by r: the good round's and "check the power supply" (`ROW_GOOD`, 15: a word comes back by Y's four bits, 16 rows; the page's own numbers for the two are `ROW_GOOD` and `ROW_SUPPLY`, 16) |
| 23 | the XL/XE's OS row's test (`xosbank.asm`, `XOSBK`) |
| 24-28 | the RAM rows' test (`ramrow.asm`, `RAMBK` + where the results are: bank 1, 2, 3, nowhere; the last finds that) |
| 29-43 | the RAM rows' other lines (`row.asm` with `PART` 1 to 3, `ROWX`, three banks a row) |
| 44-46 | the page (`page.asm`, `PAGEBK` + the store: its RAM addresses are fixed in each) |
| 47 | the fault's code (`code.asm`, `TONEBK`) |
| 48-90 | the words (`WORDB`, `WORDN` of them: `wordbank.asm`; "M M U" made the forty-third) |
| 91 | the suite's test 2 bank (`KBBK`) with the chip probes (`chipchk`) |
| 92 | the suite's test 7 bank (`SYSCBK`) |
| 93 | the extra banks' bank (`cart/xrbank.asm`, `XRBK`: `xr.asm`'s count, short test and MMU test, `undercart.asm`; the suite's font at $BC00, as bank 0's) |
| 94 | the menu's bank (`system/main.asm` with `MENUBANK`, `MENUBK`; its font the copy in RAM), the last one test 1's own CRC32 check reads (it reads them all, from 0) |
| 94-127 | free (34) |

The numbers are the build's (`build/ridbanks.asm`): every check reads them there, never from
this table. Every dead bank has the entries `$A000` (cold), `$A003` (from `XBANK`, the tail's
bank switch: X the bank, A and Y kept) and `$A006` `rts`.

**The start** (`start.asm`). Interrupts off, GTIA, POKEY and ANTIC set, the one working colour on
the border (`RC_WORK`, $84), then the PIA's probe, before anything else is written to it. An input held (a key,
START, SELECT, OPTION, fire, a stick), each group asked only once its chip answers, gets the
friendly warning, three "pew" shots.

**`P_PIAF ok, sel, bad`** (`probe.asm`; A and X). On an XL/XE port B is the memory controller,
and with a register select not reaching the PIA (its RS1, pin 35; RS0, pin 36) a write meant
for one register lands in another, so nothing is written before this, and it writes only what is
harmless in any of them (the PIA write table,
`.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`, on disk, not in git). `$D303` is
read twice (bits 0-5 alike), and where its bit 2 is clear `$D301` too: a pair that differs is
bad, with nothing written. Then `$D301` alone is written, $04 and $00 (no bit of PB0, PB1,
PB4-PB7), and `$D303` $00 once where its bit 2 was set. `$D303` following `$D301` is A1,
`$D300` following it is A0 (sel); `$D301` must read each value back twice. What X kept goes back
on the ok and sel ways alone: on the bad way a read is no evidence of what a register held. A
random bus passes about 1 time in 2^34. `deadtest.py --static` holds every PIA write in the
dead banks to a listed site, and `pb-safe-*` hold port B's pins over whole runs, each select
fault, both resets.

**The store** (`store.asm`; Mike, 2026-12-24: every row tested first, then one page). Bank 1,
else 2, else 3, whichever passes `RFIND`'s march; 2K from $0400, $4000 or $8000: the page's
screen, its font, each row's result and bad bits, the display list, the page's own bytes. No
register says which bank it is: it carries a mark, four bytes, and `FINDST` asks for that. `RFIND`
has written over every bank first, so a mark is this round's. A store that goes away in mid-round
(a bad PIA moving a 130XE's bank 2) is no store: the rows go on as with none, and a page that is up
is left for the next round at once (`KEYS` asks for the mark every frame). What a round's course hangs on is in registers, and a line is
copied by code in ROM (`PUTLINE`), so no cell of the store that goes bad can stop it.

**The page** (`page.asm`). It is drawn before the tests (`PA_NEW`), the verdict TESTING, and
each row puts its line in its place as it is tested, uncoloured: 7.4 s on an XL/XE, 7.2 s on a 400/800. Then
(`PA_END`) it is judged: every bad line red, every other green (NONE and CAN'T TEST grey), all in one
frame, and the verdict with the border: `PASS` (every line OK or NONE), `FAULT: <part>`, or `MANY FAULTS: CHECK THE POWER
SUPPLY` for two parts or more of the PIA, RAM, the OS, ANTIC, GTIA and POKEY (ruling OP-31; an OS chip that is UNKNOWN, SWAPPED or of the
WRONG SET doesn't count: it answers, so it is no sign of a bad supply; `rows.txt`'s PART).
**No line blames a chip whose own line is OK:** a PIA or an ANTIC that was good in its row and not when another row needed it (that row's CAN'T TEST)
is `BAD: UNSTABLE` itself (`UNSTAB`). So a CAN'T TEST has its red line, and `NOT ALL TESTED` is the suite's alone. A bad page zero or stack with bank 1 bad is bank 1's (ruling OP-18). A bank that `RFIND` passed over was bad then: if its row
reads OK since, it is `BAD: UNSTABLE` (`UNSTAB`), and nothing goes on with bank 1; bank 2 so only with the PIA good, whose probes may have moved it.
**Nor a part that a bad part explains:** with an XL/XE's self-test in bank 2's place (the MMU's line `SELF-TEST STAYS IN` or `AND RAM`) BANK 2's fault
becomes `CAN'T TEST: MMU BAD`, grey, its bits forgotten (`je_m`, the page of store 1 alone: with no other is the MMU tested), and the verdict is the MMU's. The rows' colours are
the CPU's, a write a row, each frame; the text is ANTIC's own display list. With ANTIC bad there is no frame to
go by: the CPU counts, and ANTIC draws the page, in one colour, where it can.
Then the page goes out on the serial console, a line a row, once a round.

**The words.** All good: "dead test pass" on the TV, then on the console speaker, then what is
left of 15 s. Anything else: a look at the page (3 s), the fault's code, "check
the power supply" where the faults are many, then every row in the page's order, pass or fail, the RAM's
too, each on the TV and then on the speaker, the page up for 2 s between two (Mike's page is to be read; a good round keeps its 15 s). (ANTIC's DMA is off while a word
plays: it would make the samples come unevenly.) With POKEY out, on the speaker alone. Then the
next round, from the chips up, so a fault that comes and goes is seen. Measured, 400/800 and XL/XE: all
good 15.1 and 15.2 s (`--cycles`); one part bad, POKEY, 74 s on an XL/XE with its code's 13 s (the plain simulator's 71.0 and its
tests' 2.4 s it is too quick by; a code is 8% short there); no RAM 86 and 79 s in the plain simulator.

**The code** (`code.asm`, one bank, `TONEBK`; the one-page plan's Task 7). A round with a fault plays the code of
the verdict's row, the first bad one, once, between the page's first look and the words: doom, a chip's marker, the long beeps
(where), the short ones (what), the closer, as `signals.txt`'s rows 20 to 29 have them and as the suite plays its
own. A RAM row's is its bank's, with the lowest bad bit + 1 short (page zero's and the stack's are bank 1's); with no bit
to name (NO RAM, UNSTABLE) no short at all (row 21). An OS row's short beeps are its chip (1 an XL/XE's, its SELF-TEST row too,
2 $D800, 3 $E000, 4 $F000). Many faults: the first bad row's all the same.

- **Both outputs at once, by the CPU's count.** POKEY's voice 1 is turned on at the note's AUDF, and the same loop
  moves the console speaker at the note's pitch, half a period high and half low (`CTONE`); the border flashes
  (`redflash`) with each beep and is the fault's red between. No timer, no frame, no line sync: with POKEY out it
  plays on the speaker, with GTIA out on POKEY, with ANTIC out on both. The screen is off all through, as for the
  words (the bank itself puts it off, `cd_go`, whoever starts it), so ANTIC takes its refresh alone, 9 cycles of a line's 114, and the waits count the other 105
  (`HALF`, `QUIET`). Cycle by cycle (`op-code-b1-cycles`, `-b2-cycles`, and with no store `-noram-cycles`, `-nostore-bit-cycles`) a note's length and the speaker's pitch are
  the file's own; with no ANTIC at all nothing is taken, and a code is 8% short and its speaker's pitch that much high.
- **Nothing written by hand.** `mksignals.py`'s `codeseq` expands each code's row and makes the kinds of notes (an
  element with the quiet after it: a `CNOTE` line each, a block of code a kind: its pitch and length are
  immediates, as A and X are all the loop has) and the codes as strings of kinds: a code's own start (`cs_pre`, 16
  bytes a code) and the end that the count of short beeps picks (`cs_wt`, `cs_wh`). The bank is entered with A the
  code (`CD_*`) and Y the count in its high four bits; Y's low four bits count the notes of the start, and from $90
  on Y is the place in the end's string. S is never touched.
- **The keys in it.** After each note and its quiet the bank goes to the page's (`PA_NOTE`), whose `KEYS` looks
  and comes back, the code in S: so a way on, or the code's own keys, act within a note (2.3 s at the most, doom's
  last note and its quiet). Inside a note `NOTEK` notes them, every period, and every 8 ms of quiet. A store that is
  gone when the bank asks for it (S is the page's code, under $80) ends the round; with no store S is a row's $80 | r.
- **Again: T, SELECT or a stick's down; F, OPTION or its up** (row 23, `T/SELECT/v=TONES  F/OPTION/^=FLASH`: a key, a
  console key and a stick for each, as everywhere; the down arrow is the dead test's own character, `DFONT`). The
  player gives the tones and the flash together, so both start the same thing: the code from its start, then the
  phrases from the first. A console key or a stick is let go first (256 reads running, 14 ms), so one press is one
  code; one still down after a second: the console keys and the sticks count no more, each until it is let go, and
  what the hold noted is dropped then (`V_EAT`; the same for a chip that didn't answer for a moment). T and F are POKEY's latch, as SPACE; POKEY's row notes the key
  itself (`SB_KS`: its code). A good page has no code: its keys do nothing, and row 23 is not on it (`rows.txt`,
  `[screens]`), nor while the tests run.
- **In the dark** (a word, a note, a quiet) `NOTEK` notes the console keys where each store's cell would be, so a
  SELECT or OPTION tap is kept with bank 1 bad too; T and F are POKEY's; a stick's note is in store 1 alone, so
  with bank 1 bad a stick counts only while down at the page's look.
- **No store.** Nothing remembers a row's fault, and no bank is good: the round's code is bank 1's, by its own row's
  result, between that row's look and its words (`row.asm`'s `rs_x`). While any row's line shows (row 23 is on the
  screen then) T, F, SELECT, OPTION or a stick's down or up go back to bank 1's row: its test, its line, the code, its words, and on
  from there (`rs_k`). With nothing to keep a look in: a key is POKEY's latch, emptied as the look begins and read
  only where IRQST reads as POKEY's own (bits 7, 5 and 4 high, eight reads); SELECT, OPTION and the sticks count once none was
  down in the look's first 16 frames (S bit 7, the line's index being under 128: the one bit there is, so one of them
  held stops the others for that look); the sticks only where PACTL reads the $3C a proved PIA was given, eight times running. Not while a word plays.
- **Noise is no press.** A chip that is out leaves its page to the bus, and a 400/800's bus reads anything. The odds that pure noise passes, in
  the 2^31 frames of a year: with no store the sticks with the PIA out 1 frame in 2^42 (one read of PACTL was 1 in 128: a round with
  no RAM and no PIA went back to bank 1 for ever, `op-noram-nopia-*`), the latch with POKEY out 1 in 2^38, SELECT and OPTION with GTIA out 1
  look in 2^32. With a store the page asks each chip when it has judged, and again at every look, before that look's keys (`KEYS`: GTIA by
  `P_GTIA`, 1 in 2^24, the PIA by the same $3C, 2^40, POKEY by the same IRQST, 2^32), as it may go in between
  (`op-late-noise-*`); one that doesn't answer is no way on till it is seen let go again, which noise never is.
  The suite still gets it as trusted (`V_ARM` keeps it, `V_EAT` stops it): START, SELECT and OPTION all down at once read as no GTIA (`op-keys-three*`), and the suite's
  own probes and sample drop a chip that is really gone (`op-keys-late-*`) or a key still down.

**On to the suite.** SPACE, START or a stick's right, at any moment of the round: one taken in the
tests acts when they are over and the page is judged. Never with bank 1, page zero or the stack bad: row 22 then says `NO GO ON: BANK 1 BAD`
(or which). Each way counts only once its chip answers (the keyboard with POKEY there, the
console keys with GTIA there, the sticks with the PIA good; asked again at every look), and only once it has been seen let go at
16 looks running (0.27 s): a key held or chattering is never a press; one held from power-on and then let go is one.

- **The console keys and the sticks** are looked at everywhere (`NOTEK`, `store.asm`: 22 cycles), 35 ms apart at most, and what was down is kept (`SB_KC`: 1 START, 2
  SELECT, 4 OPTION, as the last look with one down had them, in each store's place; `SB_K1`, `SB_K2`, in store 1: 8 right, 2 down, 1 up, and stick 2's $80, $20, $10; $FF none. A look only writes, and each value is seven bits from $FF, so a bit of bank 1 that slips for a moment is no press)
  until it goes on: in every long loop of the rows' tests, after each byte of the serial page, each frame of a look (`KEYS`), and in a word at each page's
  and each hold's end (`speak.asm`).
- **SPACE** (and T and F: the code) is POKEY's own latch (IRQST bit 6), on since the round's start; POKEY's row, which needs IRQEN, notes the key before and after it (`SB_KS`).
- **Before there is a store** (the warning, `RFIND`, which writes over all the RAM) START and right are the D flag (`NOTED`), so no ADC or SBC there but
  of one figure. It can't say which, so it acts once the console keys and both sticks count: with GTIA or the PIA bad, or one of
  them held, a tap in that first 0.6 s (or in the 0.75 s of the warning) is lost.
- **No way on is left** when none counts by the round's end: POKEY, GTIA and the PIA each out, or held. Then it goes on by itself, the round once
  shown and said, by the same exit; with bank 1 bad the rounds go on.
- A row's words alone (no store) can't be cut: there is nowhere to go on to.

**The hand-over** (`pg_on`) runs no OS ROM routine (Mike, 2026-11-27: with the
$E000 chip out, a key after the dead test gave a black screen and a halt;
"don't use the roms use your own routines"). It writes, there and nowhere before:

- **`DTRES`, $0340, 16 bytes:** each row's result (0-26 OK, 27 NONE, 28 and 29 CAN'T TEST, 30-127 BAD; $FF: not on
  this machine) by the suite's number for the row, which is the row's own (`ROW_*`, `build/rows.asm`) but from the
  MMU's on: the MMU's, the dead test's row 11, goes to **`DT_MMU`, $035E** (the menu has the line before the RAM test
  ran), and ANTIC's, GTIA's and POKEY's are 11, 12 and 13 there as ever; 14 and 15, BANK 4's and BASIC's, $FF: not run.
- **`DTMASK`, $0350, 5 bytes:** the RAM rows' bad bits, ZERO PAGE, STACK, BANK 1, 2, 3; $FF: NO RAM. A BAD row always has them: the
  one without, a RAM row's UNSTABLE, never leaves the dead test (bank 1 is bad with it, and nothing goes on). The PIA's and ANTIC's UNSTABLE do, in `DTRES`, BAD as any.
- **`INSTAT`** ($0800 + `INSTATO`): the ways trusted, and those held since power-on ([the
  input status](#the-input-status-instat-the-three-ways-plans-task-2b)).

  Both tables are in low RAM. A write log of the whole run on the cartridge (SPACE on the page of a fault) has the
  hand-over's writes (21 then, before the MMU's line was its too) at 7.007 s and after them one writer of $0340-$0354: bank 0's test of low RAM, which writes every
  byte and puts it back (420 writes, 7.381-7.387 s); the values at the end of the log are those handed over. So
  a suite screen may read them until something of its own is put there. The long memory test's image is no
  such promise: it lies over what it likes.

Then the screen is off, $033D-$033F are 0 (the XL/XE OS's warm-start marks, for a
RESET later), GTIA is cleared, and the bank's tail at $BFE0 switches to bank
0 and runs its $A000, `jmp entry`. What
the OS used to set, the suite sets itself:

- **The PIA** (`boot.asm`, `ROM` only: tapes and disks are loaded by the
  OS, which sets it; since the flow-first plan's Task 7 not at `entry`
  but after the RAM size, just before `detect`, and only once `probe.asm`'s
  `P_PIAF` has proved the PIA: see [The suite's boot writes the PIA
  failsafe (the flow-first plan's Task 7)](#the-suites-boot-writes-the-pia-failsafe-the-flow-first-plans-task-7)):
  port B's output latch $FF (an XL/XE's
  OS ROM in, BASIC and the self-test ROM out, a 1200XL's lights off),
  DDRA 0, DDRB by the machine (told before it by `MACH`, no PIA in it:
  [The machine, the PIA and the chips' results](#the-machine-the-pia-and-the-chips-results)).
  (`MACHTEST`, which switched PB0 to tell the machine, is gone: no image used it any more.) DDRB stays $FF on an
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
  memory test (`OWNFONT`, the cartridge's only) has it in its image, the arrows at $40 (`AR_UP`) as in bank 0,
  1K-aligned (`MFONT`, after the bitmap): it moves with the copy, so it
  needs no RAM of its own and is tested with the image. `scr_on` sets
  CHBASE by these (`SFONTIN`, `SFONTRAM`, `OWNFONT`; tapes and disks keep
  the OS's, $E0), `t_gtia.asm`'s letters come from the same font, and
  `xlram.asm` copies no font while the OS is out where the font isn't the
  OS's. `dprereq` still sums $E000-$E3FF, as data, for test 1. `build.py` prints where the font is (`font_report`).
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

**POKEY's parts.** Every POKEY fault names its part (Mike, 2026-12-12). `RT_POKEY` asks them all: `P_POKEY0`
(RANDOM $FF with SKCTL 0) failing is NOT THERE and nothing else is asked; then RANDOM (one value on 16
reads), timer 1, timer 2 (`P_TIMER2`), timers 3+4 (`P_TIMER`, named "timer 4"). RANDOM, timer 2 and timers 3+4 all
dead is NOT THERE too: an XL/XE's bus reads $FF. The wording is `mkromid.py`'s `pokey_text` and
`pokey_words`; `static_pokparts` holds the row to it, for each set of dead parts. Serial out
can't be seen: nothing in the machine reads it back.

**The 8K standalone** (`carts/diag-deadtest.car`/`.rom`, CAR type 1; `mkcar.py --std8k`):
`main.asm` with `stageb.asm`, `show.asm` (its tune and its codes' positions, v0.16's: what `kinds.asm` and `skind.asm` held is in it,
without the 8 Mbit's branches), `frame.asm`, `framemac.asm`, `lineshow.asm`, `screen0.asm` and `text.txt` (`mkdtext.py`),
its own older program, byte for byte as it was (`static_standalone_masked`) until the one-page plan's Task 9. Its
RAM test keeps its results with no RAM: S bank 3's bad bits, DDRA bank 1's, DDRB bank 2's, PACTL and
PBCTL bit 0 page zero and the stack bad. No words, no chips' rows, no hand-over.

#### The page's rows (row.asm)

`rows.txt` is every
screen's table ([the board](#the-board-rowstxt-boardasm)); `row.asm` is the dead test's one
engine, assembled once a row (`ROW`, bank `ROWB` + the row). A row's bank
tests its part (`RT_<row>`, a macro that ends with the line's index in the
row's table in Y) and hands the line to the page: into the store, and on to the
next bank. With no store it sends its line on the serial
console, shows it in its own place on the page for 3 s (180 frames: 3.6 s on
PAL), says it on the TV and again on the console speaker, and goes on to the
next bank; the last row's goes to the start, the next round. The page has a row said by the same code (`RA_FROM`,
S = $80 | its result). A row not on this machine's page (`ROWOFF`) is passed over.

- **No RAM.** S = $80 | r, the result, for the whole row; Y = the row, the
  pass and the place in the phrase while a word plays; nothing else is kept,
  and nothing in the PIA. A round with no store shows `FAULT: RAM` and `NO GO ON: BANK 1 BAD`.
- **A line is picked by its index**, one way for every row (`rl_*`,
  `mkrows.py`): the display-list fragment, the address, the colour and r, the
  result's number for the words, which takes the index's place in S only when
  the line has been shown. A chip's index is its r; a RAM row's is the mask of
  its bad bits, in four banks, `PART` 0-3, of the same source: no
  bank holds 256 lines. A part's bank only sends and shows the line.
- **Keys:** the page's alone ([the dead test](#the-dead-test)): with no store nothing goes on.
- **To add a row:** its `RT_<row>` macro in `row.asm`; its lines, words and
  machine are `rows.txt`'s, and the build finds the macro. Sixteen row banks are all Y's four bits name: fifteen
  rows and the verdicts' one (`build.py`'s `ROWN`; the page's `pg_cd`, `pg_cm`, `pg_part`, `pg_only`, `pg_vl`,
  `pg_vh` have an entry a row, and `pg_on` puts the rows where the suite has them).
- **An XL/XE's MMU** (`RT_MMU`, row 11, line 7; Mike, 2026-12-28: "MMU test should be part of deadtest but not
  cause it to halt"): `common/mmu.asm`, the RAM test's own test of the ROMs' selects and Atari's four banks, as copies at $0200 (bank 1,
  under the store), with page zero and the rows' one JSR: BASIC and an XEGS's game are under the cartridge, which
  must go off for the look. So only with the store in bank 1 (`FIND1 $0400`: `RFIND` proved the bank this round,
  page zero and the stack with it); with any other store or none `CAN'T TEST: BANK 1 BAD` (nothing goes on there
  anyway, and the result never leaves the dead test: no text for it in the suite, rows.json's `deadonly`), with the
  PIA bad `CAN'T TEST: PIA BAD`. Port B is made all outputs at $FF for it and inputs again after, as the round has
  it. A fault is the line's alone: its code the fail tune by itself (`signals.txt`'s row 32: no number in the
  scheme), "M M U bad" and the ROM where the voice has its name, and the round and the way on as with any other
  line. 0.1 s where BASIC's place is RAM (a 4K search for a ROM's byte, twice, a look at the keys a page).
- **The border** is `RC_WORK`, $84, while any row's test runs (Mike: red for faults
  alone), and red with a no-store row's bad line.
- **The PIA's line is row 2,** under the verdict: its pointer goes in the verdict's row,
  so its colour comes with `rl_c`, with no text colour between.
- **The picture.** The names' page is a display list ANTIC runs by itself, one
  for each machine; each frame the CPU turns ANTIC to the result's line in the
  row above it and back in it.
- **The machine** (`MACH`) is told from the OS's own bytes, with no PIA: bit 5
  of the NMI vector's high byte (0: an XL/XE), and for a 400/800 OS made for an
  XL/XE, which keeps that bit, two bytes: $E6E7 AND $17 is $02, three times alike
  ($EA a NOP, $02 port A), where the 400/800's writes port B ($8D, $01), and $E6E8
  AND $C6 is $C2. Two, as they are in a chip under test: with one address line of
  it wrong $E6E7 alone can read as an XL/XE's (`mkromid.py --check`: 1,673 faults of
  the known $E000 chips, none does with the pair). Tried on
  every OS dump there is, in `roms.txt` or not. Two 16K dumps, 537B7D48 and
  FEFAF2C8, are a 400/800 set byte for byte from $D800 up, so they get its page; so does 8D208898 (an Ultimate
  1MB's, rev B with 3 bytes changed), which `roms.txt` therefore lists as a 400/800 set (`800`: of a 16K file its last 10K).
- **ANTIC bad: words alone,** but for ANTIC's own row, which has a list with
  its bad line in it that ANTIC runs by itself, with no colours, for about 3 s
  by the CPU's count: seen wherever ANTIC still draws. Each row asks for itself. "ANTIC out" is the
  fault core's, or an ANTIC that makes the CPU's clock and answers no read; a
  pulled ANTIC stops the CPU, on an XL/XE too, and the cartridge never runs.
- **The PIA** (`RT_PIA`): `P_PIAF`; a wrong read that is no select line's is
  NOT THERE where $D303 varies (8 of 16 pairs of reads or more) or reads $FF
  or $D3, a bus with nothing on it, else REGISTERS.
- **The RAM** (`RT_RAM`: `ramrow.asm`, a bank of its own). Stage B's
  patterns: byte x of page p gets x EOR p, all 160 pages rising, then its
  complement, falling; after each the row's own pages are read, each byte's
  wrong bits into S (`ORA r_id,X`: no RAM). Every read is paced to stage B's
  time after its write (`PACE`), so what fades still shows. 0.73 s a row (screen
  off), BANK 1 and BANK 2 0.78 s. One bank for each store the results can be in: that one never
  writes nor reads the store's 2K ($0400, $4000, $8000). The fifth finds the
  store (`RFIND`) and goes on to its page, or with no bank good to the first row.
- **An Axlon-type RAM card** (an 800's; the MiSTer core's 4MB) takes its bank at $4000-$7FFF from a byte written to
  $CFC0-$CFFF, and Axlon's own and the core's from $0FC0-$0FFF too: page $0F's pattern switched the bank under BANK 2
  (NO RAM on a good card, up to v0.16.34). `AXBANK0`: 0 to $CFFF after page $0F on every turn of both loops, no
  detection (every turn: only after the turns that switch leaves the bank it woke in). The Incognito's register
  (JED 2.0) is $CFFF alone and wakes at $FF; bank 0 is its main RAM. The long test does the same after page $0F
  (`ramtest.asm`'s `ax0`), and its copy B is at $8000 on a 48K 400/800 as on an XL/XE: from $3400 up it lay in the
  card's window, and its first $FF to $0FC0 took its next instruction away. Not cured: such a card with less than
  48K, or with a BASIC in, where copy B has no room at $8000. The RAM test and the 8K memory test
  set no bank: their own writes to page $0F leave any in (the Incognito's $CFFF they never write: the bank it woke in),
  and that one is tested. Checks: `op-axlon-*`, `op-suite-ram-axlon`, `mem-axlon*`, `ram*-axlon*`, `mem8k-axlon*`,
  `mem-page0f`.
- **An empty bank** is stage B's: all eight bits went wrong. $2000-$3FFF is
  read by itself first, and $6000-$7FFF in BANK 2's row; for the other banks one page is read against pass 1's
  bytes (`EMPTY`). A bus with nothing on it, steady or noisy, gets every bit
  wrong; RAM with an unsteady bit has seven right. Bank 1 with nothing at
  $2000-$3FFF is OK 8K if banks 2 and 3 are empty too, else NO RAM; bank 2 or 3 with every bit bad, empty, nothing
  above it and bank 1 there is NONE, else NO RAM.
- **Half of bank 2:** nothing at $6000-$7FFF and $4000-$5FFF good is OK 8K, by NONE's rule: a 24K 400/800. A 32K
  one with that 8K board dead reads the same on the bus, so the line says the size and its owner sees what is missing.
  Bad bits in the lower half are BAD by their bits, whatever is above. RAM in bank 3 above the gap, or an XL/XE (none
  was sold with 24K): NO RAM. It is no place for the results (`RFIND`). The RAM test says the same (`rr_8k`), and
  NO RAM on the cartridge if the 8K goes after the dead test (`op-ram-24k*`, `op-suite-ram-24k-gone`, `size-24k*`).
- **Bank 2 on an XL/XE** when it isn't OK: the PIA is asked again (`P_PIAF`);
  bad, it may have put the self-test or a 130XE's bank there: CAN'T TEST: PIA
  BAD. The PIA is asked nowhere else in a RAM row.
- **The OS chips** (`RT_OD8`, `RT_OE0`, `RT_OF0` on a 400/800; `RT_XOS`, one
  chip, on an XL/XE; `RT_SELF`, its $D000-$D7FF seen at $5000). One macro,
  `OSREAD` (`osmac.asm`), reads every byte twice and keeps two signatures: the
  CRC-8 (polynomial $07) and `OSSUM`, a sum that adds the even pages and EORs
  the odd ones (with adding alone two of Atari's $F000 chips were one). A chip
  that has a known one's two is asked for a third, that one's alone: `OSSAME`,
  the CRC-8 again with byte y of every page before byte y + 1. `ostab.asm` has
  all three for every chip in `roms.txt` (`mkromid.py`). 0.07 s for 2K, 0.15 s
  for 4K, 0.46 s for the XL/XE's 14K (NTSC, screen off). In this order: every bit
  differs between the two reads and 8 or more of the first 16 pairs do, or all
  $FF, or the address's high byte: NOT THERE; bits differ else: UNSTABLE; a bit
  the same in every byte: BIT n; known: OK and its name; the other socket's
  chip: SWAPPED; $E000 and $F000 of two different Atari sets: WRONG SET; else
  UNKNOWN. `mkromid.py --check` holds them to 110,365 faults (address lines
  stuck, shorted or crossed, data lines shorted or crossed, a data line stuck in
  part of the chip) on every known chip: 30 have a known chip's first two
  signatures, none its third.
- **An XL/XE's OS by its halves.** A 1200XL has a chip for each 8K, so when one
  half alone isn't there or has a bit that never changes, the line and the words
  name it: `BAD: $C000 NOT THERE`, `BAD: $E000 BIT 6`. The row's 48 lines leave its
  bank no room for that, so the test is in a bank of its own, `XOSBK`
  (`xosbank.asm`), and comes back with the line's index.
- **SELF-TEST NONE:** BIBOMON and OLDRUNNER have a blank self-test, so a blank
  one is no fault with them (`OSBLANK`, a byte only they have there).
- **What needs the PIA.** Port B puts an XL/XE's OS and self-test in. With
  the PIA bad a match is still OK (it can only be the ROM); anything else is
  CAN'T TEST: PIA BAD, and SELF-TEST always is. Port B goes back to $FF on
  every way out. While the rows run PBCTL selects port B's direction register
  ($38, all inputs): a register select that falls low then can't make the next
  probe write the latch, and it reads REGISTER SELECT.
- **GTIA NOT THERE** (`RT_GTIA`, first): bits 4-7 of its collision
  registers, which always read 0, are not 0 (four looks).
- **Checks** (`deadtest.py`; what they expect is `rows.json`, never text or a line number of their own):
  `op-{800,xl}-good-line*`, `-cycles`, `op-{800,xl}-<part>-line*` and `op-fault-*` (two and three parts at once
  too): a whole round: the page's text, its place and colours, no red but a bad line's, which output plays each word and in what order,
  the serial page, the verdict, 15 s for a good one;
  `op-store-{1,2,3}-*`: the page in each bank; `op-*-noram`: no store;
  `op-keys-*`: each way on, on the page, in a line, in a word, a tap and a hold, from power-on, with its chip out, never with bank 1 bad; and
  every row's result, the bad bits and `INSTAT` as the suite's RAM has them after;
  `op-os-<CRC32>`, every chip in `roms.txt` through its row alone (py65);
  `op-{800,xl}-os-*`, each finding on the page;
  `op-line-index`, the engine over all 256 masks;
  `op-ram-{zp,stack,b1,b2,b3}-{bit,pair,none}`, `-8k`, `-16k`, `-32k`, `-hole`,
  each also `-xl` and `-nopia`: the RAM's rows on the page; `op-ram-mask`,
  `-cell`, `-find`, `-store`, `-nopia`, `-unsteady` (a bit wrong 1 read in 2,
  10, 100), `-empty` (a bus with 0, 1, 2, 8 noisy bits): `ramrow.asm`'s banks alone (py65);
  `op-mach`, the machine told on every OS dump;
  `op-row-regs` (no stack; no RAM but what is tested and the store); `op-word-regs` (every word played from the build's
  banks, sample for sample).

#### The board (rows.txt, board.asm)

Mike's rules after v0.16.30 (`docs/superpowers/specs/2026-12-23-one-flow-one-page.md`):
a part has one line, the same on the dead test, the menu and its own test's screen, on
every machine, green for a pass, red for a fault, grey for NONE and CAN'T TEST ($04).
`rows.txt` holds it all: the rows (line, name, the screens that show it, what it needs),
each row's results, the screens (title, the menu's digit, the keys at work and after), the
verdicts and the colours. The pictures are in
`docs/superpowers/specs/2026-12-24-board-pictures.md`.

- **A result is one number,** the same on every screen: 0-26 OK, 27 NONE, 28 and 29 CAN'T
  TEST for the row's first need and its second, 30-127 BAD. A RAM row has its mask of bad
  bits beside it.
- **With a RAM bank bad** the OS and SELF-TEST lines keep the dead test's result (it read
  them with no RAM), on the menu and on test 1's screen (ruling OP-23). A tape has no dead test: there test 1
  reads them, with good RAM, and with a bank bad they are CAN'T TEST, `RAM BAD` on the menu. BASIC's line (the XEGS's
  game too), which test 1 alone reads, is CAN'T TEST, its second need RAM; so are the CRC32 lines,
  test 1's own drawing, which makes its verdict NOT ALL TESTED. The PIA and RAM are BASIC's needs on an
  XL/XE alone: a 400/800's BASIC is NONE whatever else is bad.
- **A line two chips serve is OK only with both halves tested:** JOYSTICKS (PIA, GTIA), PADDLES (POKEY,
  PIA), SOUND (POKEY, GTIA). With one chip bad the other's half still is: BAD, or CAN'T TEST where it is good.
- **A bad chip is named on the dead test and the menu alone:** `CAN'T TEST: PIA BAD` there,
  `CAN'T TEST` on a test's screen.
- **The verdict:** TESTING while a test's screen has a line with no result; then FAULT: CARTRIDGE (its own
  CRC32 wrong, on test 1 and the menu alone: no line has it, only test 1's drawing), MANY FAULTS
  (two parts), FAULT, NOT ALL TESTED (a CAN'T TEST; on the menu a line not run too), PASS; over
  the screen's own lines alone.
- **`build/board.asm`** (`mkrows.board()`, whose notes give its form) is the suite's: `BD_<row>`,
  `BS_<screen>`, `RS_*`, `RC_*`, and tables and texts for the screens the includer names
  (`IN_RAM`, `IN_T1` ... `IN_MENU` = 1), no others. `ARB` is the includer's font's first arrow. `src/common/board.asm`
  draws from it (below). Bytes for a screen alone: the menu 3,224, the RAM test 369, test 1
  1,806 (the known OSes' names and an XL/XE's 24 stuck-bit lines), tests 2 to 7 216 to 325.
- **`src/common/board.asm` draws it** (S2; about 370 bytes, in an image once its screen takes the
  board: the RAM test's, below): `BPAGE` (A = the screen) the title, every row's name in grey and the keys;
  `BLINE` (X = the line, A = the result's number) a name, its text and its colour; `bkeys` the two
  keys lines, at work or done; `bverd` line 1, `bfault` (X = the line) the same with `FAULT:` and that line's
  name. `src/common/boardproof.asm` is it alone with
  `screen.asm`, a file a screen (`build/rowproof/suite-*`), for the checks.
- **The colours** (`defs.asm`'s `ROWCOL` and `PAINT`): `ROWCOL`, 24 bytes at $0384, has each line's COLPF2.
  $0380-$03BF (the OS's IOCBs 4 to 7; no CIO here) is all that `PAINT` can read, VCOUNT/4 being 0 to 63: `scr_on` clears the 64 and no
  other byte is kept there (`BSCR` and `BSENT` are $03C4 and $03C5), so outside the rows the text's background is black, with the CPU
  stopped there or VCOUNT stuck there too. `PAINT` waits a line and gives COLPF2 the
  row's colour, inside the left margin; every wait runs it (`delay`, `vsync`, `waitrel`, the pews, the typing), so there
  is no interrupt to trust. While the CPU is busy with the RAM or a ROM, finished lines may have
  no colour yet; a result on show always has. The looks at the inputs (2 to 3 lines) are made below the
  rows (`below`, for `hold`, `waitrel` and `vsync`; `delay` has its own), so they cost no row its colour, but
  for `rpkey`'s, one after each tone of a code: up to 6 scan lines, one frame, have the colour of the row
  above. (Its look moved below the rows, the quiet's length kept to the line, was tried in S4: 13 such frames in 20
  tones, not 18, on NTSC, and 20, not 9, on PAL: `delay`'s own start, two to four lines with no `PAINT`, does it too.) `NOROWS` (the long memory test; the boot
  disk's RAM8 and VIDEO pieces, no room and no coloured line yet) leaves the colour out.
- **One working colour**: `C_WORK`, blue $84, the border from the load to the result, a question
  too. Green, red and yellow are a result's; a held key's pews have no
  flash.
- **`mkrows.page(machine, results, screen)`** is a screen's 24 lines; a test's own drawing is
  not in it.
- **Checks:** `op-page-text` (the pictures, and their document's list of every result's text
  and words; every result of every row on every screen; no chip named on a test's; no red but BAD's), `op-board-asm` (`board.asm`'s bytes, each screen alone and all
  together, read as its notes say, against `page()`), `op-rows-asm` (the dead test's banks').
  The drawing's: `op-suite-text` (`board.asm` run: every screen's text and row colours),
  `op-suite-rows` (`PAINT`'s colour on every row of the picture, in `delay`, the other waits and the pews, NTSC and PAL),
  `op-suite-tones` (each tone and gap as long as before, `WAITMS`, a tap with no picture, `waitrel`'s
  time-out), `op-suite-colours` (static: no load of a hue 2 to 5 right before a colour's store, outside
  test 7, but a fault's), `op-suite-work*` (the border in a run of each format to its last screen, and
  `sim.py --ramlog LO-HI`'s list of what wrote `ROWCOL`); `wr-stuck-*` and `wr-held-*` a stuck
  input's three pews with no orange. `suitestart()` starts the cartridge in its suite with no dead test.

#### The RAM test's page

One page from the first second to the result (`src/tape1/ramrow.asm`, in the library, so both stages of a
one-load image have it): the cartridge, the 16k RAM tape, the 32k+ tape, the boot disk at 16K and up, and the
8k RAM tape's part 3. There is no summary page.

- **`ramstart`** the page at work, with ZERO PAGE and STACK (low RAM passed, or nothing gets here); row 21 is
  `HELD:` and, at its right edge, the page's name (what is held wins where it reaches the name: `held.asm`). **`ramrow`** (X = the row's place in `DTRES`) a row's result and its line: a bank's as its march
  ends. **`ramdone`** every row again (the address test, the loader area and bank 4 come after the banks), the
  verdict (`RVERD`, BSS+$DB: 0 a pass, 27 not all tested, 30 a fault: the ending's sound and border follow it),
  the keys, and with a fault rows 16 to 18 (`detail.asm`): the first error, count and hint of the bank the verdict
  names; none where only an earlier test found it. A 130XE's extra bank is named on row 16 (`BANK 7  FIRST $4000`).
  `ONE BIT` only for one bit of one bank; an address line where the address test found errors and the
  march none, or the march all eight bits and the address test fewer. **`ramskip`** (the test skipped) writes the banks a fault was found in, no other:
  the rest stay $FF. In stage 2 S is looked for between the parts and after each of a 130XE's four banks.
  **`ramdraw`** the finished page from nothing (the flashes, then the text again).
- **The results stay in `DTRES`** ($0340 + the row's place: ZERO PAGE $0341, STACK $0342, BANK 1 to 3 $0343 to
  $0345, BANK 4 $034E) **with the bad bits in `DTMASK`** ($0350 to $0354 the first five, **BANK 4's at $035D**,
  `DTMASK`+13), for the menu. A mask counts only where the result is BAD, and a BAD row has one bit at least: `ramrow` counts them (the hand-over's to keep).
- **What was found before is never made better:** a BAD in `DTRES` (the dead test's, or this test's own the time
  before) stays, with its bits, and new bits are added; CAN'T TEST stays until the row is BAD. BANK 4's too:
  its row must come as $FF (not run) at the suite's entry, as the dead test never tests it: `dprereq`
  writes that on a tape or disk, the hand-over on the cartridge. (Which extra bank is not kept: a BANK 4 bad
  before and good now plays bank 4's code.) A tape's or disk's start clears them all, so a test again starts afresh there.
- **BANK 4** is the RAM under an XL/XE's OS (`OK   64K`), on a 400/800 the RAM at $C000 where a board has it
  (`OK   52K`), else NONE, as a 16K 600XL's; a 130XE's four banks are line 12's, an expansion's line 13's ("The
  room, the board's name and the count", below). CAN'T TEST with the PIA bad (`OSRAM` 3) or the MMU's line (4). BANK 2 bad on an XL/XE with the PIA bad is CAN'T
  TEST too (another ROM or bank may be in there), as on the dead test.
- **The loader area** (what a one-load image ran in) has no line: its faults are BANK 1's. Each page is saved
  in the font copy's block (`FONT`, tested RAM), so the screen shows no jumble.
- **Their own lines:** a cartridge over the RAM, row 19 (NOT ALL TESTED); a tape with no menu, row 20 the next
  tape and row 22 the test again.
- **Not on the board:** the 8k RAM tape's program (its first results) and the boot disk's 8K pieces, RAM8 and
  SUM8: no room.
- **`ramhand`** (the boot disk) still folds the banks into `BADMASK+8`: its old menu's
  and results' line 0 and the old test 1's RAM rule read that. `tomenu` copies the font's arrows to $40-$43 too, where bank
  0's own font has them, so the page stays right until the next screen (`memtest-noE000`).
- **Checks:** `op-suite-ram-*` (every look at the page against `mkrows.page()`: at the start, half way and at the
  end, its rows' colours, the border), `op-suite-ramkept-*` (what the dead test found kept, and made worse;
  a test skipped, and run again from the menu; `disktest.py` has the disk's skip). Theirs and test 1's
  (`op-suite-rom-*`) hold the page still (`board_still`): every look from its first to the next screen has it,
  line 1 TESTING or the verdict; one line may be blank in one look of the whole run; after the verdict nothing changes.

#### The machine, the PIA and the chips' results

The suite's boot (`boot.asm`), in every image, in this order, before anything writes port B:

- **`MACHINE`** (0 a 400/800, 1 an XL/XE) by `MACH`, the dead test's own macro
  (`deadtest/probe.asm`: the OS ROM's bytes, no PIA). It is at the right of every page's title row
  (`screen.asm`'s `mname`, which `board.asm` uses too), which has the page's name and nothing else.
- **`PIABAD`** (`AIABAD+$0F`), 1 if the PIA failed: a tape's or a disk's by `piachk`, the
  cartridge's by `P_PIAF`. With it set nothing writes port B: BASIC stays as it is, `boot.asm` counts
  main RAM alone, `osoff` gives `OSRAM` 3 (BANK 4 `CAN'T TEST`), `xebanks` finds none, test 1 reads
  what needs no port B (the old one, `t_rom8.asm`, no XL/XE ROM). Every image has the check (there was a
  `PIACHK` flag for those with the room; what made it: no machine line, and in RAM8 the number
  printers it never called).
- **`DTRES`, $0340**, 16 bytes: a result number a row in `rows.txt`'s order, $FF for a row
  not run or that this machine hasn't (27 is NONE: looked for and not there); **`DTMASK`, $0350**, 5: the RAM rows' bad bits (BANK 4's $035D: the RAM test's page, above). The cartridge's are the dead test's,
  written at its hand-over (the one-page plan's Task 6; a check that needs others gives `sim.py` a
  `--dtres`). `vars.asm`'s `DT_*` are the four chips' bytes and `DR_*` the numbers
  (`op-suite-dtnums` holds them to the table). On a tape or a disk `dprereq` writes them from what
  the start asked: the PIA (`piachk`: REGISTERS), ANTIC (VCOUNT), GTIA (its console port: NOT THERE),
  POKEY (keyboard and timer 2: TIMER 2), the other rows $FF, not run; `DTMASK` isn't written.
  `DT_BASIC` (`DTRES`+15) and `DT_OWN` (`DTMASK`+6) are test 1's own ([below](#test-1-on-the-board-t_romasm)),
  tests 2 to 7's are at `DT_T` ([The menu](#the-menu-menuasm)).
- **`chipchk`** (after the RAM test, the cartridge) can only turn an OK into BAD (`ck_bad`). The PIA
  bad at bank 0's boot (`PIABAD`) or here is both, `PIABAD` and its row: what no test may use, the
  menu names (`op-suite-piabad`).
- **The boot disk's loader** (`dload.asm`) puts port B at $FF for the OS's SIO, but with `PIABAD` set.
- **A chip is named on the dead test and the menu alone** (`menu8.asm`'s old menu and results: `chipln`,
  `BAD CHIPS` and the names; `nchip`: the next BAD one in the codes' order). A bad one makes the final a fault, in every
  format; the cartridge plays its code. A test whose chip is out says `NOT TESTED`.
- **`WRLOW`** is at $0108-$01A7, the bottom of the stack's page, as `DTRES` has the IOCBs' room.
- **Checks:** `op-suite-mach-{cart,tape}-{xl,800}-*` (the PIA out six ways: the machine right, the
  title row's too, no chip named on a test's page, nothing but the probe writes $D301),
  `op-suite-dtres-{32k,8k}-*` (what a tape's start leaves), `op-suite-dtres-cart-*`,
  `op-suite-badchips`, `disktest.py`'s `op-suite-mach-disk-xl`; `--static`'s `static_suite_piachk` (the check before any port B write).

#### The menu (menu.asm)

Mike on v0.16.30's: "what about multiple fault display on menu?" The menu is the board, all 20 lines
of it, and the only results page: the results page, the final page, `BAD CHIPS`, line 0's own words and key 8 are gone.
It is one bank of the cartridge (`MENUBK`), and part of the 32k+ tape; the 16k system tape and the
boot disk keep the old menu and results (`menu8.asm`) until they have the room (the board's menu needs
about 3,200 bytes for its texts alone; they have 411 and 847 free).

- **Where the results are**, page 3, so the RAM test and the long memory test leave them:

| Address | Whose |
|---|---|
| $0340-$034F, `DTRES` | the first 16 rows of `rows.txt`, a result's number each (BANK 4 $034E, BASIC $034F, `DT_BASIC`) |
| $0350-$0354, `DTMASK` | ZERO PAGE to BANK 3's bad bits |
| $0356, `DT_OWN` | test 1's own find: 30 the program's CRC32 wrong, 28 not all read, 0 done |
| $0357-$035C, `DT_T`+test | tests 2 to 7: KEYBOARD, CONSOLE, JOYSTICKS, PADDLES, SOUND, PICTURE |
| $035D, `DTMASK`+13 | BANK 4's bad bits |

  $FF is not run: the name alone, and `NOT ALL TESTED`. Tests 2 to 7 write theirs in `tend`: OK, the
  one item that failed (item n is the row's nth BAD), or the row's `MORE` for several. A test left with X, or not run for its
  chip, leaves what was there: the result it had, or $FF.
- **`trun`** (from the RAM test): the first time every result of the tests goes to $FF and test 1 runs. `KEEP`,
  set by the menu's 0 and by the long memory test, keeps them all and opens the menu. With no picture there is no menu:
  the tests in order, the end's sound, and any press there, whatever it means on the menu, starts all of it again from the RAM test.
- **`mdraw`** is one loop over the rows (`bd_menu`, `mkrows.board()`'s): the row's result; `NONE` for a
  400/800's BANKS 5-8 and BASIC by `MACHINE`, run or not (mkrows.py's `NONE8`); `CAN'T TEST` where a chip the row needs is BAD and the row's
  own result isn't. It counts the bad parts (a row's `PART`: two chips are two, `MANY FAULTS`; two banks are one, the RAM, `FAULT:` and the first's name), and
  leaves what the end plays in `BADMASK`: the RAM banks in +8, test 1's items in +1.
- **The verdict:** `FAULT: CARTRIDGE`, `MANY FAULTS`, `FAULT:` and the first bad line's name, `NOT ALL TESTED`, `PASS`.
- **The keys** (`mn_lp`): `rows.txt`'s, one way of each kind. The chosen test is `MSEL`; `mhl` draws its
  first line's name and its number inverse. MOVE goes round 0 to 7 and then the long memory test (`MSEL` 8, its words on row 23
  inverse: with POKEY out no 9 can be typed); `final` comes in with the same 8 and leaves the loop 0. 9 does nothing under 16K, its
  words aren't shown and MOVE goes round 0 to 7; the tape has none.
- **The end** (`final`, past test 7, or test 7 run alone) is the same page with `msound`: the charge twice, the notice, or
  the doom and the codes. Once, its border staying, as the page is up to read; with no picture, again and again. A press ends it and is the menu's
  (`RPMENU` in `report.asm`). ZERO PAGE, 0, is chosen: START there runs the RAM test again.
- **A press as a result's page comes** (`WRARM`, the cartridge and the 32k+ tape): `tresult`, the RAM test's end and the menu call
  `waitrel` before the page, so whatever was held before is up (or dropped, after 8 s) when row 22 names the way on. `waitrel`
  sets `HARMED`, and `arm` then keeps what is down or latched since. Before, `arm` took anything down at its one look for held,
  and the next look, after a whole note, threw the tap away: START right after test 1's skip did nothing (`op-suite-press`).
  The other programs' results still have the old `arm`.
- **Checks:** `op-suite-menu-rows` (each row's every result, the needs, one part and several, on both machines, by the menu's code
  alone), `-keys` (every digit, key, console key and stick, MOVE's whole round each way, and with no picture), `-long-{800,xl}`
  (POKEY out: to the long test, ended and left by a stick's right, every glyph the suite's own), `-items` (what `tend` leaves for each test's every item),
  `-{good,new,pia,three}-{800,xl}` and one machine each of `notall`, `os`, `own`, `banks`, `antic`, `basic`, `gtia` and `items` (whole runs: the page at every look
  against `mkrows.page()`, the end's sound once and no other menu's), `-skip-800` (START a quarter of a second after a skipped test 1's page comes), `-kept-*` (after a test, a skip, the RAM test and the long memory test), `-tape`.

#### The room, the board's name and the count (2026-12-28)

Mike on v0.16.35: "the top line isn't needed and the machine type can be incorporated in the bottom two lines with
complete control information", then "zero page stack and bank one should be checked and spoken as they are but the
line could show all three together". The design and what of it is built: `.superpowers/results/ram-expansions/`
(`design-every-bank.md`, `build-every-bank-diag-report.md`). Built: the room, the board's name, the count, lines 7
(`MMU`), 12 and 13 (`BANKS 5-8`, `EXP. RAM`) with their tests, a 400/800's `BANK 4`, the long test's size, bank
and expansion march. Not built: ANTIC's own access to a bank (design step 6), a verdict on the long test's row 0,
a beep code for the expansion's and the MMU's faults.

- **No title line.** Row 0 is the verdict on every screen, rows 22 and 23 the keys, a part's line one to three
  higher than at v0.16.35 (`rows.txt`'s LINE: PIA 1, the three of row 2, BANK 2 3, BANK 3 4, the OS's 5 to 7,
  ANTIC 8, GTIA 9, POKEY 10, BANK 4 11, BANKS 5-8 12, EXP. RAM 13, BASIC 14, KEYBOARD 15 to PICTURE 20, 21 empty;
  an XL/XE's MMU on 7, where a 400/800 has its OS $F000).
- **A line of fields** (`rows.txt`'s FIELD: the short name, its column, its result's width): ZP, STACK and BANK 1
  share row 2. A field's result is the short form, `mkrows.ftext`: `OK`, `OK 8K`, `NO RAM`, `UNSTBL`, `BAD` and the
  bad bits as digits, with more than fit the first and a `+` (ZP two digits, the others three: 40 columns, column 38
  blank before the menu's 0). The dead test's rows are still 14 with their own tests, phrases and codes: `ROW_*`
  doesn't move. With a store `STPUT` writes a field's columns alone (`RFCOL`, `RFLEN`) and the line's colour: red at
  once with any field bad, green with the last one's result (`RFLAST`) and none bad, so the line is black while
  bank 1 is marched. With no store the row's ROM line has the other two names and no result for them. In the suite
  `BD_<row>` is the line plus 32 x the field's place on it, `bline`'s and `bfault`'s X; `bd_tab` is 9 bytes a row
  (the field's column and its columns in all, $80 on the line's last), `bd_menu` as long (one index for both), and
  a field's bad bits are the mark `$FC, n` in its text. `FAULT:` names the part in full (the field's second name).
- **A screen's name** (`rows.txt`'s [screens] NAME) is at the right edge of row 21 on the board's pages (on row 22
  up to v0.16.36: the short test on an Incognito didn't say so, the menu did); the menu has none. `bs_tab` has its
  column, and its text runs on into row 22's keys. **The machine and all its RAM** are at the right edge of row 22, on the
  menu's 23 (its row 22 is full): `common/machine.asm`'s `bmach`, called by `bkeys`, so on every page of the board. The
  cartridge's bank 0 has no room for it and calls the extra banks' bank by `XBGO`. The 8K RAM tape's part 3 has no count:
  the name alone. `mkrows.keys()` makes the three rows; what doesn't fit is a build error, and so is a dead test's name
  that reaches NO GO ON's 21 columns. The dead test's, on row 22, is `{machine} V{version}`. A test not yet on the board (2 to 7, the long test, the 8K tapes' pages, `menu8.asm`)
  calls `header` (`screen.asm`), which writes its name on row 22 in inverse with an inverse blank before it and keeps
  it in `HDT` ($03C7): `clrrow` of row 22 writes it again (and so uses SPTR and moves CUR), only with a display
  (`DISPOK`: with none nothing clears `HDT`, and its text's end is looked for; the 32k+ tape with GTIA out hung there). `HDT`
  never outlives its text: `scr_on` forgets it, and so does every load of the next piece or part (dload.asm's
  `dl_go`, lscreen.asm; RAM8, full to the byte, leaves it to its summary's piece, `r8sum`): the boot disk's test 1
  result is the CONSOLE piece's, which drew the ROM piece's address as its own text (`t1-skipram`'s row 22), so
  `tshow` names the screen anew each time and CONSOLE has test 1's name (`T1RES`). The 8K RAM tape's
  summary and the boot disk's 8K one while it counts fill row 22 with their keys, the name gone; test 7's modes page, whose row 22 is a bitmap, has its name on
  its own first line. Test 1's own lines are under BASIC's now: the CRC32s on 16 to 18 (an XL/XE's game 19), its
  own copy on 20.
- **The board's name** (`rows.txt`'s [boards], `common/boardid.asm`'s `BOARDID`): an Incognito, by two reads of
  bytes its logic always drives (`incognito.vhd`'s `q` in the fault core: $D383 bits 4-0 = 00001, $D384 =
  1x0C0000, C its 800 map), with PBCTL's own mirror ruled out; never a write to $D380-$D3FF. The dead test's page
  with a store puts `INCOGNITO V..` over the machine's name (`vd_bINCOG`, from `VDB_COL`); with no store the lists
  are ROM, two machines'. The suite's pages print `bm_tab`'s name
  (`build/machines.asm`) by `BOARDID`, right-aligned before the size.
  An Ultimate 1MB is not named: its document gives only zeros to read.
- **The extra banks** (`common/xr.asm`; in a one-load image's library, `XR`; the cartridge has it in a bank of its
  own, below). A value of the bank register (an XL/XE's port B with bit 0 high and bit 4 low; a 400/800's $CFFF,
  or $D7FF, below, every value; and "Three more boards") is a real bank when it is not main RAM, no value with one more bit set is the same bank and its
  cell keeps a byte (rule 3: a dead bank's every value passes the first two, 64 "banks" on a 130XE; Atari's four
  on an XL/XE stay banks without it, for line 12 to call BAD); "the
  same" is asked with the cell $7FFF, turned over through one value and read through the other, put back at once, then asked the other way round, and only two yeses are one (a bus that is random passes for a changed
  cell 1 time in 256); rule 3 is asked twice
  (rule 1 on an XL/XE with bits 3 and 2 made 01: a 256K Rambo's main group). The code is copied to page 6 (`XRAT`;
  page 7 in the long test, whose log is in pages 5 and 6) and runs there. `xcount` at every start, after `ucsize`:
  `X4` ($0361) counts $E3 $E7 $EB $EF, `NXB` ($0362) every other; kept to the menu beside `DTRES`; a tape's or
  disk's start zeroes them (`dprereq`). No walk: an XL/XE's PIA bad or its port B no live port (`xlive`: osoff's
  two reads), no RAM at $7FFF, the 32k+ tape on a 400/800 (its program is in the window, in a bank that $CFFF
  can't tell). It ends on main RAM's value, 0 on a 400/800; a 52K board's byte at $CFFF gets its own back (with a
  card, `NXB` not 0, the register stays 0), and with no bank found nothing walks again (`xrun0`'s `XPH` $FF, the
  long test's `xpand`: `xr-cfff-52k`). The cell is read once more
  after the put-back: a bank that isn't there on a random bus (the fault core's "One extra bank" with its random empty
  reads, `--xgone`) read as changed, and so as the same as every other: `X4` was 3 up to v0.16.38 (`xr-count-xe-gone`).
- **The register at $D7FF** (`xcount`; Mike, 2026-12-29: "yes add the extra 16K check to the diag"): a 400/800 that is
  no Incognito (`BOARDID`), with no bank at $CFFF, is walked once more, about 30 ms, with the register there. `XRG`
  ($0366) is the register's number (0 port B, 1 $CFFF, 2 $D7FF, 3 a Mosaic's), by which `xrset` sets up the copy, so both tests
  and the total work from the one found. Two boards have it: Buchholz's 64K 400 (<https://archive.org/details/Atari40048KUpgrade>,
  "Suggestions for a 64K modification", fig. 8: the 400's I/O decoder Z105, its eighth output with the late R/W, clocks bit 0 of any write
  to $D700-$D7FF into a flip-flop; 1 is the extra 16K at $4000-$7FFF, 0 main RAM; bits 1 to 7 aren't wired, so the bank's
  value is $FF; no read back, no reset: it wakes with either) and Byrd's Atari 800 Plus 256K (48K + 15 banks, 0 main RAM: 240K;
  which bits it decodes is not in our notes, the low four taken). A stock 400/800, an Axlon, a Mosaic have nothing at
  $D7xx. The walk ends on 0, main RAM. Not told: the select dead, a 48K board. The dead test writes nothing there: its
  BANK 2 is the 16K that woke in, and a bad bit of the extra one is then BANK 2's, for good (the same chip on Buchholz's
  board, one set of eight). `sim.py --axlon d7xx --axstart 0|1`; `xr-count-d7-*`, `op-d7-*`, `op-suite-ram-x-d7-*`,
  `op-join-d7`, `mem-d7*`, `ram16k-d7`, and `d7_wrong`: no write to $D7xx on an XL/XE, an Incognito or with a card at $CFFF.
- **Three more boards** (`xcount`, `xrset`; Mike, 2026-12-29: the popular RAM boards; checks `xr-count-{mosaic,xl-axlon,newell}*`,
  `op-suite-ram-x-{mosaic,xl-axlon,newell}*`, `mem-{mosaic,xl-axlon,newell}*`, `ram16k-{mosaic,xl-axlon}`, `op-mosaic`,
  `op-mmu-good-{newell,xl-axlon}`, `op-mmu-newell-pb2`, `op-mmu-menu-{newell,mosaic}`, `op-suite-rom-newell-xl`). Their
  documents: `docs/design/atari-rom-sockets.md`.
  - **A Mosaic 64K RAM Select** (400/800, `XRG` 3, asked last): 4K at $C000-$CFFF, the bank by the ADDRESS of a write, $FFC0 + n, any
    byte. The copy's one selection routine starts with a store to its own next store's low byte, so the value is that
    byte: $C0-$C3 (more boards to $E3), "main RAM" $E4, the manual's own "off". The cell is $CFFF, the window's pages `XRP0`
    and `XRP1`, a bank 2^`XRU` K (4, else 16). Asked only where RAM answers at $C000 once $FFC0 is written: on a stock 48K
    machine that is one write to ROM; a 52K board's RAM is the same by every value, no bank, and stays BANK 4's 52K. A
    walk that finds banks ends on $FFE4, so `b4c0`, the long test's size and the total see no RAM at $C000: one
    thing is said, EXP. RAM 16K. Either select bit dead (`XNO` & 3 not 0) is BANK SWITCH. Not found: a board strapped
    as the second and alone ($FFD0). An Incognito is never asked: $FFxx is its flash there, its own Mosaic mode's too.
  - **$CFFF on an XL/XE** (`XRG` 1, after port B found nothing): written with the OS in, which on a stock machine changes nothing
    (the RAM beneath is deselected, and holds nothing of ours). An Ultimate 1MB has flash there, where a lone byte is no command.
  - **Newell's 4 MB**: `xrset` asks two questions of port B: is the window open with bit 4 high ($FF against bit 2 low: two
    banks), and does bit 4 choose a bank too ($FF against $EF)? Two yeses, and all 255 values are walked (`XRA` 0), main RAM's own $FF
    the start, down and round to it: $00 is a bank, so `XR_NEXT`'s end is Z by `XRM`, no longer 0. The second question keeps a
    130XE whose PB4 is stuck low out of it. Bits 0, 1 and 7 switch no ROM on this board; the code is in page 6.
    Its PB7 switch closed (the sheet: at power-up with Atari's OS; `newell4128sw`) puts the self-test over $5000-$57FF of the 128 banks with bit 7
    low, each a good bank called BAD: `xrset` asks once, a byte at $5000 through $7F that doesn't stay, and those are tested from
    $5800 up (`XRPS`), by both tests (`op-mmu-good-newell-sw`, `op-suite-ram-x-newell-sw*`; the long test only by a run by hand).
  - **What was wrong with it, a good board called bad:** `mmu.asm` read `OS STAYS IN` (`mm_go` now asks `common/pbtwo.asm` whether bit
    0 chooses a bank, with bit 4 low, so that Newell's 1 MB wired by its third way passes too), the dead test's `RT_SELF` `NOT THERE` and test
    1's `UNKNOWN` (bit 7 a bank's: NONE). `pbtwo` turns a cell over through the other value, which must keep it while the first's stays: an empty bus or one cell never
    says two. Not cured: the old ROM test (`t_rom8.asm`: the 8k ROM tape, the 16k system tape, the boot disk) sums the self-test's 2K
    into the OS, unknown there, and the 16k tape has 52 bytes left; the 32k+ tape's program lies in the window, and dies at the first look at bit 0.
- **A 400/800's dead select bit** (`xcount`; Mike, 2026-12-28, the fault core's "Bank select stuck": "no error
  detected"): `XNO` keeps the AND of every real bank's value. A value is the highest of its bank's, so a bit the card
  doesn't decode is 1 in all of them, and so is one that is stuck. Every $CFFF card with a document (Axlon 128K, the
  Newell and CCP boards, SuperRAM, Magna, the 512K and 1056K ones, Mega 4) takes the bank from the byte's low bits:
  a smaller card drops the high ones. 1s over 0s is a size; a 1 under a 0 is `RS_XRAM_SWITCH` in `DT_XRAM`, there and
  then, so the menu has it with the RAM test skipped; `xrow` leaves it. An Incognito's 64 banks make it $C0, and
  nothing else will do. Not told: a plain card's highest bit (half the size), and a 4-bank card with one of its two
  dead (a 2-bank card); a bigger port B board's bits 1, 5, 6 and 7, each lost one another documented size.
- **The short test** (`xrun0`, `xstep`; stage2.asm's loop looks for S between two banks): it writes every
  byte of a bank with (its page EOR the bank's value) + its place in the page, every real bank, then
  reads every one (`XR_RW`, `XPH` 0 and 1): 15 and 16 cycles a byte, 0.28 s a bank for both. A miss in one of Atari's four, all four
  there, goes to its bank's entry (5 to 8); any other to the expansion's, `XRIDX` (10), with the first bad bank's
  value and bits kept (`XBV`, `DT_XRAM`+15) and how many were bad (`XMORE`: 0, 1, more). `XNOFF`: no expansion on a
  board `BOARDID` reads as an Incognito in its 800 map. Line 13 shows `WRITE n OF N`, `READ n OF N` meanwhile. A
  screen block in the window (`SCRPG` $40-$7F: the 32k+ tape's always, any format's with the blocks below bad):
  DMACTL 0 from `xrun0`, its walk too, to `xstep`'s end or S (`skip2`); the long test's `xpand` (`xp_d`, its
  walk's looks too) and xlram.asm's `xesel`/`xemain` the same, bank by bank, row 6 showing between two (carttest.py's `x-dark-tape32`, `x-dark-mem`: no write opens the window
  with DMACTL not 0, on a 256K Rambo, whose ANTIC follows the CPU). `xebanks` (xlram.asm) is the 8K RAM
  tape's part 3 and the long test's alone now; the 8K tape has line 12 from it and no line 13 (`XRONLY` in
  mkrows.py: the MMU's and the expansion's rows and texts only where `XR` is).
- **Lines 7, 12 and 13** (`rows.txt`: MMU, B58, XRAM; results at `DTRES`+30, +31, +32, mkrows.py's `AT`;
  ramrow.asm's `xrow`). `BANK 4` (line 11) is the main 64K's last part alone: `underos` on an XL/XE, on a 400/800
  `b4c0`, the same march over $C000-$CEFF where `ramat` finds RAM (`OK   52K`; page $CF is the Axlon register's).
  A text's runtime parts are in-line marks, `board.asm`'s `bl_j`: $F8 `{off}`, $F9 `{size}`, $FA `{bank}`, $FB
  `{bits}`; $F7 is every fault text's `BAD: ` in one byte (103 texts: the menu's bank had 44 bytes left without it).
- **The MMU test** (`common/mmu.asm`, the one test: `xr.asm`'s `mmu` runs its copy at `XRAT`, before bank 4, and the
  cartridge's dead test in the MMU's row, `row.asm`'s `RT_MMU`, at $0200 with page zero $86-$8E and the one JSR of
  the rows, only where the store says bank 1 is good; what the dead test found BAD stays, else the RAM test asks
  again; `mm_go` copies and runs it in two pieces, a page doesn't hold both): for the OS (bit 0; $C000 and $E000), the self-test
  (bit 7, $5000), BASIC (bit 1) and an XEGS's game (bit 6; both $A000, the diag cartridge off, not with another
  cartridge in: `CARTIN`): a byte of the ROM that is no $00 or $FF (sixteen pages looked through: the game starts
  with 2K of zeros), then with the ROM out $00 and $FF written and read, the byte put back: both as written is
  RAM beneath, both the ROM's byte `STAYS IN`, $00 and the ROM's byte `AND RAM`, anything else no RAM beneath.
  Then the banks (`mb_src`, 0.3 ms and 0.9 for its copy; up to v0.16.38 `X4` of 1 to 3, the RAM test's alone): a mark at $7FFF through
  $E3 $E7 $EB $EF and last through main RAM's $FF, each read again through its own value. Another's mark is another's
  bank: none (four banks) or all four (main RAM: a 64K machine) is good, one to three `BANK SWITCH`: PB2 or PB3 stuck,
  or PB4 low, where main RAM is one of the four. No mark, or not the same byte twice: a dead bank or none, its own
  line's to call. The marks are four bits apart or more. The bytes go back in the opposite order. With the screen
  block in the window the picture is off (`xdark`). With the line BAD stage 2 tests neither bank 4 nor an extra bank
  (`OSRAM` 4, `xrow`: `RS_CANT`+1, the menu's `CAN'T TEST: MMU BAD` by rows.txt's NEEDS), and BANK 2's fault with
  the self-test in its place is `CAN'T TEST: MMU BAD` too (`ramrow`'s `rr_d`, asked again by `ramdone`: a tape's
  MMU test comes after bank 2's). In the dead test's copy the search for a ROM's byte looks at the keys a page
  (`MMLOOK`: `NOTEK`), 100 ms in all where BASIC's and the game's place is RAM with no such byte (two searches of 4K).
  FREDDIE has no register: nothing is claimed.
- **The long test** (tape2/main.asm, `XR` with `BOUNCE`): `showsize` writes row 7 (`800 INCOGNITO 1072K: 48K +
  EXP. 1024K`); `xebprog` and `xpand` name the bank on row 6; `xpand`, in copy A's half after `xebanks`, marches
  each real bank that is not one of Atari's four with `march2` (the bank in by `XR_SEL`, main RAM after), its
  misses to the log's entry 10 (`LOGN` 80), shown as `X$E5 D4` (`X$E5+`: `XMORE`). `DT_XRAM`'s
  `BANK SWITCH` is the log's first line from the start (a pass can take twenty minutes), counted solid by `logcnt`:
  red, never `NO ERRORS`, the end the doom alone. Not in the refresh check. The
  images are three or four pages longer.
- **The cartridge's bank for it** (`cart/xrbank.asm`, `XRBK`, between test 7's bank and the menu's; `build_car`):
  xr.asm, undercart.asm with ramat.asm, screen.asm for line 13's progress, the font at `SFONT` with the keys' arrows at `SFONTX` (the RAM
  test's page is up while the bank is in: `op-suite-ram-x-font`). Bank 0 calls it by `XBGO` ($A006: `sta $D500+XRBK`; the bank has `jsr` its entry
  and `sta $D500` at the next addresses, and bank 0's `rts` follows): lib.asm's `xcount`, `xrun0`, `xstep`, `mmu`,
  `ucsize`, `undercart`, `bmach` are `ldy #n` and a jump there. A, X, Y and the flags come back. Bank 0 has 103 bytes
  left, the menu's 2.
- **The total** is `mtotal` (common/mtotal.asm; the board's pages and the boot disk's older menu): `RAMK` + 64 with `X4` = 4 + 2^`XRU` (16, a Mosaic's 4) x `NXB`; `RAMK` no longer
  holds a 130XE's 64K where `XR` is (boot.asm's probe of it is the 8K formats' alone), and a 400/800 with RAM at
  $C000 adds 4. menu8.asm (the boot disk, the 16k system tape) names the board by `BOARDID`; the total on the
  disk alone (the 16k system tape is a load of its own, with no count).
- **The simulator** (`sim.py`): the PIA again at $D304-$D3FF (reads and writes); `--incog colleen|colleen-axlon|
  xl1088` ($D383 $A1, $D384 $90 or $80, the rest of $D380-$D3FF the empty bus; a write there prints `incog: WRITE`
  and fails the run; 64 banks by $CFFF, $40 and $80 bank 0, only 0 main RAM); `--axstuck BIT:LEVEL` (a bit of that register or an Axlon's
  held where the card reads it: 2:1 is the fault core's "Bank select stuck"; an XL/XE's is `--pbstuck 2:1`); `--axbanks N` (a card of N banks,
  the register's higher bits not decoded, bank 0 main RAM); `--xram rambo256|rambo320|compy320|rambo576|compy576|
  meg1088|newell4128|newell4128sw` (the MiSTer core's `address_decoder.vhdl`, and Newell's 4 MB: the bank bits, ANTIC by bit 5 or with the CPU, no self-test
  in a window whose bit 7 is a bank's; the 256K's $8x group main RAM's four blocks); `--stuck xN:BIT:LEVEL` (a bit
  of extra bank N of any of them); `--pbstuck BIT:LEVEL` (port B as the MMU sees it: the banks', the OS's, bit 0,
  BASIC's, 1, the game's, 6, the self-test's, 7; a read of port B still gives the latch); `--mmufight os|self|
  basic` (that ROM, out, still answers with the RAM beneath: each bit low if either has it low); `--snapram
  BANK:LO:HI` (all 64K of main RAM and every bank as the CPU first fetches at LO in that cartridge bank, against
  the same at HI: not pages 0, 1, 6, the two counts, `XRG`, `XRU` and `ramat`'s two; with the number of writes to the bank register between).
- **Checks** (`deadtest.py`): every page check has the new rows (`mkrows.kinds`, the lines' colours; `mkrows.states`,
  a line as its fields come); `op-name-incog-{800,axlon,xl}` the dead test's page with the board's name and no
  write to its registers; `op-join-incog-{800,xl}`, `op-join-xe` and every `op-join-*` the menu's row 23;
  `xr-count-*` (`XRCOUNT`'s machines: `X4`, `NXB`, `--snapram` between `xcount`'s entry and its end: every byte of main RAM
  and of every bank the same, the register written where there is a walk and not where there is none);
  `op-suite-ram-x-*` (the RAM test's page on a 52K 800, an Incognito on, off and with a bad bank, an Axlon card
  of 8 banks good and with two bad, 256K, 576K, 1088K, a bad bank of an expansion and one of Atari's four on a
  1088K board), `op-suite-ram-mmu-*` (each MMU text by its fault, an XEGS, a machine with and without BASIC),
  `op-suite-ram-axlon` (255 banks); the board's pictures 38 to 45. `sim.py`'s `--auto` knows the end's menu by its
  first test's line chosen (`zp`, inverse). The RAM page's looks may catch one line half written in a run, and the
  look that has the verdict first may be before the keys (`board_still`, `op_suite_ram`).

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
those are (`diag-rommap-v0.17.N.car`), but not copied to `carts/`: that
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
  76 for any unknown page: 858 different CRC-16s in the table). A page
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
  XL/XE image (all 64 pages), 44 chips; for each its socket's high byte (0
  for an XL/XE image), pages, where they start in `etab` and its name;
  `etab` holds each page's CRC-16 (CRC-16/CCITT-FALSE: polynomial $1021,
  from $FFFF, `build.py`'s `crc16`), 1976 entries; and the CRC-16 table.
  They end 255 bytes before the font at $BC00; the map's texts and display list are behind it.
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
4. **The RAM size** (`ramat.asm`, one look per 4K at 16 bytes, $A5 and
   $5A in each: no RAM is all eight bits read wrong somewhere in them,
   the dead test's rule for a bank; RAM with up to seven dead bits
   counts, and is tested and BAD; an empty bus, steady or noise, doesn't.
   The RAM under an XL/XE's OS and under the cartridge by the same
   routine. Checks: `size-*`, `op-suite-ram-*-noise`, `ram8-noise`), the machine (`MACH`, the OS ROM's
   bytes) and the PIA (`piachk`), both before it: see [The machine, the
   PIA and the chips' results](#the-machine-the-pia-and-the-chips-results),
   the RAM under an XL/XE's OS
   and a 130XE's extra banks.
5. **The display prerequisites** (`display.asm`): VCOUNT counts, the
   character set reads the same twice, and a 1K screen block that tests
   good. Only then does text appear; without them the program reports by
   beeps and the border alone.

The programs with the ROM test also check themselves: see
[The ROM test's self-check](#the-rom-tests-self-check).

### The shared library and one-load images

`src/common/lib.asm` is the code every program shares: the reporter
(`report.asm`), the text screen (`screen.asm`) and the RAM test engine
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
waits for the picture's end, VCOUNT 112, giving the board's rows their colour
on the way (`PAINT`), and out of the last frame's end first. Before D3's FX3 it had no count, so with ANTIC's VCOUNT
stuck (0 or 200 on the MiSTer's fault core) a key after the dead test's
`ANTIC BAD` went on to a suite that sat in it for good, blind. Now each
side is counted, 256 tries (to the picture's end twice 256, below), then on, with `NOCLK`
(`vars.asm`, BSS+$EC, among the system tests' bytes; cleared with the BSS
page at the suite's entry) set to 1. It uses A and Y (X kept on the
stack).

(Twice: on the MiSTer right Alt is the Atari key, KBCODE $27, and the core's `halt_request` too, so Main stops the CPU while it is
down and ANTIC goes on. A stop at line 200 that ended at line 50 had 200 of the 256 tries spent and 174 to go: `NOCLK`, for good.
From then `vsync` painted nothing, and every key's click, in `delay`, left COLPF2 at whatever line it ended on, in the blank a byte
that was no row's: the whole screen in it till the next key, once in the letters' own brightness (Mike, v0.16.33, tests 2 and 3).
Those bytes are 0 now, `ROWCOL` above, so a stop holds black in those tests; on the board it holds the colour of the row it came in.
`op-suite-pause`, `sim.py --on`'s `HALT:SECS`; `op-suite-pause-vc`, VCOUNT stuck below the rows.)

What a missing clock means is the caller's:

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
  `CLKVC`'s byte, set again after; its masks out of its code again at the
  end, as the image must sum as it did in pass 1: `mem-600xl*`) and the
  sweep's (`swframe`), counted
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
  test 7 is `NOT TESTED`, as the checks above say. The tapes
  and disks the same since Task 19 (see [The tapes' and disks' inputs and
  tests](#the-tapes-and-disks-inputs-and-tests-the-flow-first-plans-task-19)).

### The chips again (D3's FX5)

The dead test hands over to the suite on a press even after it called a
chip bad (Mike's A 4: with `ANTIC BAD` a key still goes on), and the suite
used to know nothing of it: the RAM summary (up to v0.16.30) said `ALL PASSED` with the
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
  without a picture), before the page's verdict, by `chips`: a 10-byte stub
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
  FX9). Its checks run with RAM and the stack,
  the work bytes in zero page ($86-$8B, `CK*`): ANTIC (2): VCOUNT's top
  over 12 x 256 reads, 130 or 155, a read of 131 or 156 above it counted
  and 4 such at most ([VCOUNT's one-cycle top](#vcounts-one-cycle-top)),
  and a wrap, up to three tries (bad with a top of 160 or more, VCOUNT is
  the empty bus, ANTIC not there: `DISPOK` 0 too, [the three-ways plan's
  Task 2c](#on-to-the-suite-with-any-chip-out-the-three-ways-plans-task-2c));
  GTIA
  (4): a rule a random bus can't meet (ruling R56: a GTIA that isn't there
  reads a varying byte on a real 800 and on the fault core's 400/800 and
  130XE settings): its PAL flag agrees with ANTIC's frame (PAL `AND #$0E` 0 with a top of 155, $0E with 130), then
  player 0 (GRAFP0 written directly, at column 13, under the title bar's
  inverse text) gives P0PF `AND #$0F` = 4, PF2's bit alone, on 8 reads
  running (ANTIC mode 2 is hi-res, whose lit pixels GTIA reports as PF2:
  Altirra's `gtia.cpp`, the fault core's `gtia.vhdl`), and with player 0
  off and HITCLR, 0 on 8 reads running, each read two frames on (skipped,
  not `BAD`, with `DISPOK` 0 or ANTIC bad). A random byte meets it about
  1 time in 2^67; the one read each way before it, 1 in 256. POKEY (8):
  `probe.asm`'s `P_POKEY0`, `P_TIMER` and `P_POKEY1` (RANDOM changing in
  16 reads, then timer 1 across two frames); the PIA (16): `piachk`. A =
  the parts found bad, a bit each. Its frames are counted by
  `ck_frames`, `probe.asm`'s `FRAMESX`. It puts IRQEN
  back to $40 (the keyboard latch for S, `boot.asm`) and AUDCTL to 0:
  `P_TIMER` leaves IRQEN 0, `P_POKEY1` 1. Every probe, read loop and wait
  is counted.
- `src/common/piachk.asm` (`jsr`; carry clear: the PIA answers as a PIA;
  uses A and X), for a tape's or a disk's `boot.asm` too ([The
  machine, the PIA and the chips' results](#the-machine-the-pia-and-the-chips-results)); not the cartridge's
  bank 0, whose boot runs `P_PIAF` itself:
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
- Its results: `DTRES` ([The machine, the PIA and the chips'
  results](#the-machine-the-pia-and-the-chips-results)).
- Every way to the menu runs the probes, at one place, `no_os` in
  `stage2.asm`: the RAM test's end, the test skipped (S, SELECT or left:
  stage 1's `skipchk` by `entry2`, stage 2's `skip2` by `SKIPTO`), first or
  from the menu's line 0, and the long memory test's way back (`BACKMK`).
  With `SKIPRAM` set it goes on to `tomenu` with no result. The GTIA probe
  needs lit text at columns 13-14 (the working page's row 22): on the long test's
  way back stage 1 draws the RAM test's page for it (`ramstart`). Up to v0.16.29 those ways left no line, and
  the final "not complete".
- The RAM test's page (`ramrow.asm`) reads none of it (Mike, 2026-12-23: "The
  failures from the dead test shouldn't show up in the ram test in the
  diag suite but in the menu results!"): its rows, verdict, border and
  sound are the RAM's alone. Up to v0.16.29 it said `RAM PASSED  GTIA BAD`, counted the parts,
  went red and played the part's code, and line 0 said `FAIL` (ruling R57,
  superseded).
- The menu has the chips' own lines (the boot disk's and the 16k system tape's, `menu8.asm`'s `chipln`:
  `BAD CHIPS` and the names, row 15, and row 12 of the results page).
- The end (`menu.asm`'s `msound`; `menu8.asm`'s `final`) takes a chip BAD in `DTRES` as a fault (the doom, red), and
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
  `ho-pia-a1-30-xl` also the machine and
  `TEST 1 PASS` (piachk wrote nothing).
  `ho-nopokey-noise-s1..6` (`BUS800`) and `ho-nopokey-xe-s1..6` (`XE3`):
  POKEY out on a random bus from just before `chipchk` (`sim.py
  --nopokeyat`, ruling R53: from power-on a random SKSTAT reads as S and
  the RAM test is skipped, the roadmap's gap row FX5-S), POKEY BAD
  in `DTRES`. `ho-nogtia-noise-s1..6` and `ho-nogtia-xe-s1..6` (ruling R56):
  GTIA out from just before `chipchk` (`sim.py --nogtiaat`: from power-on
  a random CONSOL presses START and the dead test hands over at once),
  GTIA BAD; `ho-nogtia-noise-old` and `-xe-old`, seed 145, which the
  one-read probe before R56 passed on both buses (a scan of the
  simulator's draws found 13 such seeds in 1-3000, each one run).
  `ho-nogtia-xl` (ruling R67, a cover): GTIA out from power-on on XL3's
  $FF bus, where the PAL gate passes ($FF reads as NTSC) and the 8
  collision reads decide: GTIA's row bad, a key at 20 s hands
  over (CONSOL reads no key), GTIA BAD; no border or speaker assertions
  (GTIA's writes are lost). `ho-t4pia` and `-xl`: two parts, POKEY and the
  PIA. (On to the menu and the end: `carttest.py`'s `rm-*`, `op-suite-menu-*`.) `ho-none` and `-xl` (covers): `ALL
  PASSED` and the summary's own charge (T to T + 1.5 s). `self-poke-chip`:
  a byte of the chips' bank's font copy changed, test 1's self-check
  fails. The simulator's collisions read PF2 ($04), as both GTIA models
  do over a text screen (`--static`'s `static_bus` checks it and
  `--nogtiaat`).

#### VCOUNT's one-cycle top

On the frame's last scan line VCOUNT reads one past its end for one
cycle, cycle 111, and 0 from cycle 112: 131 on NTSC (scan line 262 / 2),
156 on PAL (312 / 2). `chipchk`'s ANTIC check reads VCOUNT with no line sync, so now and
then a read lands there: a good chip. A read of 131 or 156 above the top so far isn't taken as a top: it
is counted (`CKCNT`), the count from 0 again at every new top, and a try needs a top of exactly 130 or 155 with a
wrap and a count no more than its frames and one (rulings V1-1, V1-2): the real one-cycle top is read once a frame
at most, a stuck data bit's on every read of two lines. The dead test's row (`VTRY`) reads VCOUNT past the
line's end, every second line, from a 0 on: each must be one more than the last, up to 130 or 155, and then 0, so no stuck bit passes (`op-vcount-bits`), and the one-cycle top is never met; every wait takes such a read as one more that isn't its line.

- **The sources** agree: the Altirra Hardware Reference Manual (2026-01-02 edition), section 4.10, "End-of-frame
  anomaly", p 78; Altirra 4.40's `antic.cpp` (`ATAnticEmulator::ReadByte`); the fault core's `antic.vhdl`
  (:771, :778, :1038). `cycles.py` (`Antic.read`) models it; the plain simulator doesn't.
- **Still a fault:** any other top, a VCOUNT stuck at any value (no wrap), GTIA's flag against the frame, and
  the four stuck bits that meet the one-cycle top (NTSC bit 0 or 1 at 1, PAL bit 0 or 1 at 0).
- **The check:** `cyclestest.py`'s `cyc-vcount-top-code`: `chipchk`'s own code alone on `cycles.Antic` with the suite's
  screen up, started at every 3rd line pair of the frame and 5 offsets in it (NTSC, and PAL as 312 lines): every start passes in one
  try, some read 131 (156), and each of the four stuck bits is ANTIC bad at every start.

### Port B as a live port (D3's FX9)

Test 1's switches of port B (the self-test ROM, BASIC, the XEGS's game) and
the bank 4 test's (the OS out) don't trust the port: with A1 at 1 a PORTB
read is PBCTL ($3C), so the self-test never came in and the OS failed, and
bank 4 read `NOT FOUND`. (The PIA's check at the start, `PIABAD`: [The
machine, the PIA and the chips' results](#the-machine-the-pia-and-the-chips-results).)

- **Test 1, port B as a live port** (`t_rom8.asm`, and `t_rom.asm` its own way, `t1_win`; P13: never a compare
  with the value just written): before each switch the bits it changes
  read their known values (PORTB `AND #$81` = $81 before the self-test's;
  bit 1 = 1 before BASIC's; bits 1 and 6 = 1 before the game's), after it
  the changed bit its new value. With A1 at 1 the before-read fails
  ($3C), with A0 at 0 the after-read (port A's inputs). A failed switch
  writes nothing (before) or puts PORTB back (after) and leaves the part
  not checked: its name number `RN_PIA` ($FD, above every name, as
  `RN_UNST`), so `romline` prints `NOT CHECKED` with no CRC; no
  item; `ROMHAVE`'s `RH_NP` (bit 5) makes the result partial (`tresult`,
  through `T1PART`, and `final`). On the cartridge `bw_src` and `xg_src`
  (in low RAM, the cartridge off) report it as `BWHAVE` $FF; `bs_np` and
  `gm_np` set the line. The OS's: `osread` sets `RH_NP`, and `t_rom` then
  names no OS (`tr_np`).
- **The bank 4 test** (`xlram.asm`'s `osoff`, for `underos` and the long
  test's `osout`): before, bit 0 = 1; after, bit 0 = 0. Failed: `OSRAM` 3,
  the page's line `BANK 4     CAN'T TEST` (`ramrow.asm`),
  never `NONE`, and the verdict `NOT ALL TESTED`,
  `notdone`'s steady yellow and notice, on by itself after three rounds.
- **The checks** (`carttest.py`): `t1-xl-pia-a1h-30` (the cartridge, A1 at 1
  from 30 s: test 1's BASIC line and bank 4 `CAN'T TEST`,
  never an OS fail) and its twin with no fault, `t1-xl-30-none`;
  `t1-32k-xl-pia-a1h-8` (the 32K tape's, with the notice);
  `found-*-pia-a0` (A0 at 0 from power-on) and their `-final` twins (the
  menu's line, the end red), `found-16k-pia-a0`.
- **The long memory test** says the RAM alone: with the PIA bad an XL/XE's
  is `RAM PASSED  BANK 4 NOT CHECKED` too, the same `notdone`
  (`notdone.asm`), a 400/800's `ALL PASSED` (`mem-*-pia-a0`). `mtagain` (R) clears the results and first errors, BSS
  $40-$CD, and keeps `INSTAT` and `PIABAD` ($CE, $CF), what the boot found:
  `mem-800-retest`, `mem-xl-retest`.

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
  $FF before DDRB), DDRB by the machine (told by `MACH`, so no switch of the
  OS here since Task S3), PBCTL $3C;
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
- **`dchain`**: PORTB $FF only with `PIABAD` 0 (it compared PORTB and PBCTL until the one page's
  Task S3).
- `probe.asm`'s `P_PIAX` is gone (no user left).
- **Room** (bytes free, before -> after): the cartridge's bank 0 199 ->
  206 before its font (`P_PIAF` inline, 161, for `piachk`, 157, its call
  and `lr_pass`'s BASIC-out write), 178 with fix round 1's reads first
  (28); the chips bank 6,505 -> 6,459
  (`P_PIAF` 46 more than `P_PIAX`); the tapes and disks with `piachk`, 46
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

### Test 1 on the board (t_rom.asm)

`t_rom.asm` is the cartridge's test 1 and the 32K tape's (`main.asm`'s `T1B`). The 8K ROM tape and
its disk, the 16K system tape and the boot disk's pieces have no room for `board.asm` and its texts
(1.8K: the 16K tape about 800 to 1,000 bytes over, the 8K one 500) and keep the test before it,
`t_rom8.asm`, whose sections follow this one's. The build prints which has which (`t1_report`).

- **One page** from the first second to the result, `board.asm`'s (`IN_T1`), and test 1's own rows in
  the lines the table leaves blank: 12 to 14 and 18 to 20 the CRC32s, 17 the program's own copy
  (`CARTRIDGE` or `TAPE`). `t1show` finishes it: the verdict and the go-on keys.
- **The slots** (`t1_ofs` and the tables after it), one ROM each, in the order read: 0-2 a 400/800's
  three chips; 3-6 an XL/XE's OS, the 14K at $C000-$CFFF and $D800-$FFFF, its self-test, BASIC, the
  XEGS's game. `t1_slot` does them all: a read, and after the last the name, the result, the lines. A pass goes over
  every slot not done with (`T1DN`), so a chip's reads are seconds apart, then its own wait (`STWAIT`):
  `STABN` (16) for the OS, one less for the self-test (the OS's number goes by its result), two for BASIC
  and the game. A read that differs from the first is `UNSTABLE`.
- **The rows are the dead test's** (`DTRES`), shown at once; a CRC32 can only turn an OK into BAD
  (`ts_put`). A tape has no dead test, so its rows start at $FF, not known yet; it judges a 400/800's
  `WRONG SET` itself. BASIC's row is `DT_BASIC`, this test's alone.
- **`DT_OWN`**, what has no row: $FF at work, 0 all done, 28 the CRC32s not all run or the count
  skipped, 30 the program's own copy bad (`FAULT: CARTRIDGE`). BAD wins. The menu's verdict needs it
  (mkrows.py's `'OWN'`). `T1NOT` nonzero (zero page, every bank) is the yellow result.
- **A bad PIA** stops only the slots port B switches (4-6): CAN'T TEST. The 14K is read without it; if it
  then matches no OS it is CAN'T TEST too, as which bank port B has in isn't known. Port B is a live
  port: `t1_win` reads the bits it needs at 1, writes, and reads its own bit at 0.
- **The CRC32 lines' names** stand from the first second, on every path; one done with and not read says
  CAN'T TEST (NONE where its row does). Only the game's line is an XEGS's alone, once it is read.
- **A bad RAM bank** (a RAM row of `DTRES` BAD: the dead test's or the RAM test's; $FF, not run, isn't bad): no ROM is read; the CRC32 lines, BASIC and
  the game are CAN'T TEST. The cartridge's banks are still counted.
- **The CRC32 shown** is the first read's; for an XL/XE OS in the list its file's, all 16K,
  unless the self-test is BAD (then the 14K's as read), from `t1tab.asm` (`tools/mkromid.py`: a table a slot, in the order of the board's names). `--check` holds
  each table's CRC32s all different, so the 14K names one OS only.
- **The self-test and a missing ROM.** BASIC and the game: the window's last 16 bytes are compared with
  the RAM's under them; the same is no ROM (a 1200XL). The game is looked for only with RAM at $A000
  (`GAMEK`): a 600XL's empty bus isn't steady. A tape with a cartridge in the slot: BASIC NONE.
- **The items** that play as beeps: 3 an OS chip or the self-test, 2 BASIC or the game, 6 the own copy.
- **The skip:** S, SELECT or left (`sk_look`, rdfn's `KD_GO`), looked at between the reads and between the
  banks. The test starts with `waitrel`, so one held from before is let go first, or its way dropped, and
  never skips. It stops the count of the banks, never the ROMs.
- **Low RAM:** the readers (`t1_low` to `t1_lend`) run at `BWAT` = $0100 on the cartridge, below
  `BWTOP`; the CRC32's table is at $0400-$07FF (next section).
- **Bank 1 has no menu:** its room went to the board. `menu` and `trun` there go to bank 2's (`XREQ` $80
  and 0).
- **Checks** (`deadtest.py`): `op-suite-rom-{good,badchip,pia,b2,dead,cart,slow,skip}-{800,xl}` and
  `-{ramskip,rerun}-800`, `-{basic,ramfault,xegs,gamebad,selfbad,nobasic,600xl}-xl`: they start in the suite, and every
  line, colour, look at work and border is `mkrows.page()`'s (at work no line is ever blank or goes back, and the count
  rises to `SKBANKS`); `self-poke*` (each kind of bank counted). `carttest.py`: `t1-32k-*` (`-mixed`: the tape's own `WRONG SET`), `rom-32k-*`,
  `rom-replxl`, `rom-xegs*`, `rom-rev4-slot` (the tape).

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
table in 8K). `t_rom.asm`, on the cartridge and the 32K tape, takes it a byte at a time from a 1K
table: 52 cycles a byte, 0.23 s a bank of the cartridge's where it was 1.62 s. The CRC32s are the same ones.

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
- **The readers** (`t1_low`) go to `BWAT` = $0100, the bottom of the stack page, since the table
  has $0600: the stack starts at $01FF and, with interrupts off, is about 15 bytes deep at most while
  a reader runs (the simulator prints the lowest S, and `op-suite-rom-*` check it: `S_LOW`, $EF),
  and the build stops if the readers reach $01C0 (`BWTOP`).
- **The counter** is row 20: `CARTRIDGE  BANK n OF m` before each bank is read (m = `SKBANKS` = `MENUBK` + 1:
  every bank the image uses, 0 to the menu's, in order: the suite's, the long memory test's image, the dead
  test's with its words, test 2's, test 7's, the menu's; `mkcar.py` gives each its CRC32). Not read: a bank's
  last 256 bytes (the tail, where the CRC32 itself is) and the free banks after the menu's (the tail alone).

The simulator's `low RAM preserved` line leaves $0400-$07FF out once the
cartridge's test 1 has run (its readers ran in page 1).

### Test 1 only on stable RAM

(This and the sections down to the ROM list are `t_rom8.asm`'s, the test before the board. Where they
speak of the cartridge or the 32k+ tape, or of `t_rom.asm`, they are how it was up to v0.16.30.)

Mike (2026-11-27): "rom should be tested for pass/unknown/unstable all
without ram, crc32 only if ram is stable". The CRC32 is worked out in RAM
(its sum, its pointers, the stack, and on the cartridge its table at
$0400), so test 1 (`t_rom8.asm`) first asks how the suite's own RAM test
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
  bytes free: `t1_report`): the cartridge reads the CRC32 twice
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
rides it (`C8RIDE`, t_rom8.asm):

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
  disk's ROM piece; `t1_report` prints each image's way and its bytes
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
system part) test 1 reads the OS chips `STABN` (16) times, not twice. BASIC and the game stay twice.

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
  and its disk (15 bytes free), the boot disk's ROM piece (0). `t1_report`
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

### The ROM list

`src/common/roms.txt` is every ROM the programs name, a line each: its
CRC32, its kind (`atari`, a production ROM: a pass; `repl`, a
replacement: named, never a pass), where it fits (`800`, `fp`, `xl`,
`basic`, `game`), its name in the dead test's ROM phase and its name in
test 1. Atari's production OS ROMs (the 400/800's four sets and the FP
chip, the XL/XE's eight), BASIC A-C, the XE Game System's built-in game
(Missile Command, `game`: see [The XEGS's game](#the-xegss-game)), and
the replacements: 4 for the 400/800 and 19 for the XL/XE (the top 16, and
the three in the flash of an Incognito and an Ultimate 1MB). No
prototypes (Mike: "skip prototypes").
Those boards' four images aren't on the share: their 16K slots, cut from the
makers' 512K files (from $70000), go in `.superpowers/sysroms`, named as the
share's dumps are. It is outside git, so copy it into a new worktree with
`bench-hosts.json`; `bench.py` sends it along. Without them a build uses the committed tables,
and `mkromid.py` and the checks that need the dumps stop and name what is missing.
`tools/mkromid.py` makes every table from it, run by hand with the ROM
dumps (`//nas/share/ATARI800/_sysroms`, each file named by its
CRC32); its outputs are committed, so the build never needs the dumps:

| Output | What |
|---|---|
| `src/common/romtab.asm` | test 1's CRC32 tables and names where it isn't on the board yet (`t_rom8.asm`); the replacements' name numbers from `ROM_REPL` (inverse, no `REV`; item 3, never item 5); the game's table (`tab_game`), name and number, the last one, only where `ROMGAME` is defined |
| `src/system/t1tab.asm` | test 1's known CRC32s on the board, a table a slot, and the known XL/XE OSes' files' |
| `src/deadtest/ostab.asm` | the OS rows' tables: each chip's CRC-8 and sum, by row |
| `src/deadtest/crc8tab.asm` | the CRC-8's table (`os_t1`: the OS rows') |
| `src/deadtest/romtext.txt` | the OS rows' results in the read's own order (`mkrows.py` makes their lines and words) |

`python tools/mkromid.py --check` checks the list against the dumps
(every CRC32 there; the XEGS's 32K chip is the game, BASIC rev C and OS
rev 4 in that order, each in the list; the FP chip in every Atari set; the XL/XE candidates
told apart by $C000's (p1, p2) alone, the 400/800 chips by their own
across all three sockets; no candidate taken for a floating or blank
region; the machine test's two lists share no pair, and none is a
floating or blank 2K's; no prototype) and that the committed files are up to date. Its
`line()` and `chipline()` make every ROM-phase line, and `deadtest.py`'s
checks use them too. `NOXLREPL` leaves the 19 XL/XE replacements out of a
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

Test 1 on the board reads it as slot 6 (`t1_win`). The old one where `ROMGAME` is defined (`t_rom8.asm` defines it unless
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
(`partial`: `system/common.asm`'s `HASPART`; `notdone`: stage 2 and
the long memory test); a one-load image's parts play stage 1's table. An image with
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

One result goes on by itself: the RAM test's where the ROM test follows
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
  `PIABAD` is its 15); the dead test's is `$0800+INSTATO`
  (`page.asm`). The
  cartridge's BSS is $0800, so they are the same byte (`vars.asm` stops the
  build otherwise): bank 1's RAM, proved, or nothing goes on.

  | Bit | Group | |
  |---|---|---|
  | 0 | the keyboard | trusted |
  | 1 | the console keys (not fire: ruling FR-2) | trusted |
  | 2 | stick 1 (PORTA bits 0-3) | trusted |
  | 3 | stick 2 (PORTA bits 4-7) | trusted |
  | 4-7 | the same four | held at a sample |

  A group is trusted where its chip's probe passed and nothing of it was
  held; held where one was; neither where its chip did not answer.
- **The dead test writes it at the hand-over** (`page.asm`'s `pg_on`), once, from what its keys saw
  over the whole page: a group is trusted when its chip answers and it was seen let go at 16 looks
  running; held when its chip answers and it never was.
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
  is `P_GTIA` failing, so none of them is read or named). The dead test names no input: an input
  held at a round's start gets its friendly warning alone. R at the RAM test's results (`again`, `tape1/main.asm`,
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
  sample), test 7's 2,209 -> 2,193. A tape or disk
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

| Out | The ways on left | The suite |
|---|---|---|
| POKEY | START, a stick's right | tests 2, 5 `NOT TESTED`; 6 runs and fails |
| GTIA | SPACE, a stick's right | test 3 `NOT TESTED` |
| the PIA | SPACE, START | test 4 `NOT TESTED`, test 5's triggers |
| ANTIC | any (no picture: words on both outputs) | no menu (`DISPOK` 0, `trun`): its tests in order, test 7 `NOT TESTED` |
| two of them | the ways both leave; none: once round, then on by itself | each one's |

The dead test's side is [its keys](#the-dead-test), one reader for all of them.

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
  test whose part is out `NOT TESTED` on it (`NTMENU`: `putnr`'s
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
  console keys off for the call); test 2 `KD_NONE` bit 0 (and, since the build after v0.16.37, its own count in
  place of `tnoin`: `kbcm`, START not read, `INOK` bit 1 clear, and a stick dropped, `INSTAT` bits 2 and 3, or
  none read, `INOK` bit 2: 15 s, `ISPAL`'s 50 or 60 frames each (the click's 30 ms one of them), row 16 and `click` a second, again at 15 from
  `kb15` at a key seen for the first time; `3w-count-*`); test 3 `KD_RUN`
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
  calls rdfn with `KD_NONE` (0) once a frame, at VCOUNT 112 (below the board's
  rows; with no picture, `DISPOK` 0, every 256 lines too: VCOUNT may stand still),
  once STACKOK, ORed into `SLATCH`: the console keys' and the sticks'
  bits are every prompt's, so a tap anywhere in a code is taken at the next
  look (about 2 lines a frame: +0.8% on every suite tone and gap,
  inside the checks' 2 frames; `op-suite-tones` holds their lengths); its old START-only latch every 8 lines is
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
  (POKEY) and 3 (GTIA) run (before: `NOT TESTED` with POKEY there).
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
  `3w-nopicture-S7v-<way>-<chip>` (diag-16k-03-hello: that way alone
  answers test 6's four voice questions; with ANTIC out the working border);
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
code. `mkcar.py` writes it, `patch_boot`). 25 banks free.

Its start test (`inset`) trusts a group only if the suite that loaded it
did (`INSTKP`, above: `tya / and INSTKP / tay`, `CART` without `DISK`),
so a key or stick the dead test found held or bad is not read in the
long test, and the PIA's is its own `piachk`'s too. A group found held before is not told again there (its held bit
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
at the probe's value. A bus reading $FF or the address's high byte fails the $3C;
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
  (`SKIPRAM`), else shows `results` (rows 22-23: the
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
  with each tape's own defines: `NORAMK`, test 1's
  font sum): `boot.asm` whole (alive, its own sum, low RAM, the RAM's
  size, the machine, the PIA, the start test),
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
  `NOTICKS`, `NOXLREPL`, `NONOTE`, `BAREVC`): the programs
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
  `mkdtext.py` reads them). 71 rows, the widest 40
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
  font copy's last page (RAM stage 1 proved; characters $60-$7F, which no line of this part shows, so they
  aren't copied) and put back (`ram8k-again`, `3w-S3.*8k01x-retest-*`). It was the page above its BSS until
  the board's longer program put that page on the font copy itself: the test again hung.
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
  `RPAUTO`'s alone): `WR_N` (232) x 256 pairs of lines, a look
  only below the rows (`below`), or after 256 lines with none (VCOUNT stands still). 8.7 s under
  a text screen, 7.7 s with it off, 6.1 to 6.5 s with no ANTIC, by what the bus reads (measured on the simulator's
  cycles, bank 1, NTSC). (The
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
  - **in low RAM, `WRLOW` ($0108-$01A7**, the bottom of the stack's page,
    far under what the calls here reach; $0320 until `DTRES` took the
    IOCBs' room): `common/wrlow.asm`, assembled with the BSS page its
    callers share. The boot disk's sectors copy `wrlow-disk.bin` down (`disk/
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
    rows while a press was down in bank 0's wait, the
    `font:` line in the wave's first bench pass).
  Room made besides, by leaving out what an image can't run: the boot
  disk's VIDEO piece and the 8K video tape take `ntpart`'s test 7 alone
  (`NT7`); a tape's or disk's `held` reads no dead-test hand-off (`ROM`
  only: `INSTAT`'s bits 4 and 5, the `CONSOLE` name); the system tapes'
  start test doesn't sample fire (`NOFIRES`, below).
  `wr-stuck-start`, `-key`, `-stick` (no dead test before; stuck from 18 s, at the RAM summary:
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
- **Fire is no group's** (FR-2). A held fire is named (`STK_FIRE`:
  the suite's `INOK` bit 6, row 21, with the friendly warning) and drops
  no console key: `insamp.asm`'s `ib_look` no longer adds it to the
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
  `carttest.py`'s `rm-gtia`, `rm-ram`), bit 2 for the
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
- **The simulator:** `--nopiaat SECS[:UNTIL]` (the PIA out from SECS, as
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
  (its number in `DTRES`: a held stick leaves it OK); test 7 the picture (`DISPOK`); tests 1 and 6 none (6 is
  POKEY's own test: it runs and fails). A test whose part is out leaves at
  its page's title (`ntchk`, S from its top): no item, not counted as run
  (`tendnr`), its line `TEST n NOT TESTED` (`tline`, `putnr`),
  the notice (`tresult`'s `partial`: `HASPART` and the
  notice's kinds, `RPNOTE`, now in every system bank). The board's menu
  says `CAN'T TEST` and the chip for a test whose part is out, the old menu and
  results page `NOT TESTED` (`-` for one just not run).
  The final result counts such a test as not run (partial,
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
  `TRIGGERS NOT TESTED`, no `T`; the paddles are tested as ever.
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
  is the keyboard's (`INOK` bit 0: tests 2 and 5 `NOT TESTED`).
- **`partial`'s notice each round** (Task 17's M6): with `NOIN` (`AUTON`
  counting) the notice plays again each of its three rounds (not when
  quiet: the text on screen says it), as `pass` and `report` play theirs
  (`NOTICET`: `NOTICE` without its `arm`, defs.asm).
- **Room: test 7 in a bank of its own** (`SYSCBK`, 116: banks are free).
  Bank 2 had 29 bytes; moving test 4 into test 2's bank left it 156 short
  (and shifted `chipchk` a page: test 2's bank 356). Test 7
  (`t_gtia.asm`, `t_gtia2.asm`, `gans`, `gwave`: about 1.6 K) went to a new
  system bank after test 2's, placed by `mkcar.py`'s `--sysbank`,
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
  `NOT TESTED`), `st-t6-t4` (timer 4 dead: `TEST 6 FAIL, ITEMS 8`),
  `st-t3-nogtia` (`NOT TESTED`), `st-t2-ends-nogtia` (test 2 ends
  by the stick, not before; the run on to test 7), `st-t4-ends-two` (POKEY
  and GTIA out: test 4 ends by its `NOIN`, 3 s or more after its page,
  `lasts()`; the results page),
  `st-t4-piabad` (`NOT TESTED`), `st-vc0` (VCOUNT stuck: tests 2-6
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
  live part, row 6 `TRIGGERS NOT TESTED` and no `T` on the paddles'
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
  `PIABAD`, bit 1 by `P_GTIA`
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
  `TEST 3 NOT TESTED`, never `PASS`), `si-tape32-stuck`, `-xl`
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
that row's change is the dead test's):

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
file's, a G2 clash on no list, a code of the 8K standalone past its 31
positions and one the 8 Mbit dead test's strings can't hold (below).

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
  bits: checked).
- `[codes]`, columns split by `|`: the design's rows 1-14 and 20-32 (id,
  meaning, shape, status colour, part, phrase, screen text, serial text,
  images). The shape is what plays, as built: element and tune names in
  order (`long*n`, `short*d+1`; `short*d+1/4`, in fours, G5: `g3`'s quiet
  after each fourth note with more after it); a gap's name, the quiet
  after the note before it in its place; `+0.8`, that much more quiet (the suite's
  `WAITMS 800` after a bad image's long beep, row 24); `pause`, the 8K
  standalone's silent position (its alternates' shapes).
  `dead: ...; suite: ...` where the dead test (`code.asm`) and the suite
  (`report.asm`) play it differently, a program's parameters before its
  colon (`dead n=1..3 d=0..7: doom long*n/4 g7 short*d+1/4 g7 closer15`).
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
  includes, and `SG_TT_HOLD` and `SG_TT_HOLDE`, the first
  of the suite's kinds whose quiet keeps its colour and the one past the
  last (one run: `tone` compares the kind with them), and `SG_SU_G3L` and
  `SG_SU_GSL`, `run`'s quiet beyond a note's own (scan lines: `g3`'s and
  `gs`'s units less `g1`'s, x 256); none of them is written by hand. Which
  elements the suite's table holds, in the order its code numbers the
  kinds, and which only under `RPSYS`, `RPNOTE` or `RPMARK` (each with
  the ones before it), is the layout, `mksignals.py`'s `SUITE`; the first
  table macro checks the code's `T_*` numbers against it (`.error`).
  The 8 Mbit dead test's codes (`code.asm`; [the dead test](#the-dead-test),
  "The code") have no layout by hand: `codeseq` expands each code's
  `[codes]` row (`CODES`: its name, its row, the parameters that are its
  own) and numbers the kinds of notes it meets, an element with the quiet
  after it, each a `CNOTE` line in `SG_CODE_NOTES` (AUDF, AUDCTL's bit 0,
  the speaker's Hz, the note's and the quiet's units); the codes are
  strings of those numbers, `SG_CODE_PRE` (a code's start, 16 bytes),
  `SG_CODE_WT` and `SG_CODE_WH` (the ends, by the count of short beeps);
  `CD_<code>` and `CM_<chip>` name them for `page.asm`, `SG_CODE_FLASH`
  is the beeps' one flash. A code with more notes than a string holds
  stops the build.
  The 8K standalone's tables (`SG_STD_*`, `show.asm`) are made from the
  file too, with the alternates it always
  takes, `mksignals.py`'s `STANDALONE`: `closer.v16`, `doomgap.v16`,
  `passbeep.v16`, `chipcodes.v16`, `grouping.v16` and `bank1noram.v16`
  (no room for the longer closer's code or the new codes), in
  `DEAD_STD`'s table (its first macro checks `show.asm`'s `T_*`), every
  note and gap at 64 kHz (x 1042 - 1, as its
  `TIMERX` counts), its flags `SG_STD_<NAME>_V16` (all 1: `show.asm` is
  v0.16's code and stops the build otherwise); no table is written by hand anywhere now. `hw.asm`'s `F_*` names stay for the code that
  plays a tone itself (`boot.asm`, the disk loader, the keyboard test's
  click). `defs.asm` includes the file (`report.asm` takes its macros
  from there), so every part of a one-load image sees the alternates'
  flags (`NOTICE`), not only the part with the table.
- `build/signals.json`: the elements, the gaps, the colours, and every
  code expanded for each program and parameter value: its notes,
  `[Hz, s, quiet after it]` (POKEY's), the speaker's (the dead test's
  at its pitches, with POKEY's; the suite's at its one pitch, about 981
  Hz), and a dead-test code's count of notes and pauses (`positions`);
  with the file's md5, the alternates this build takes (`taken`) and the
  file's (`alternates`), the suite's table's layout (`tables`: each kind's
  element and condition), and the 8K standalone's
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
- The positions: every code of the 8K standalone (the file with its
  alternates) within its 31 tune positions (Y bits 1-5, notes and pauses:
  `show.asm`'s `skind`); the longest is printed (18: bank 3, D7). And every
  note it plays has its kind in `DEAD_STD`'s table, its element with its
  quiet. (The 8 Mbit's player has no positions: its strings are checked as
  they are made.)

**The alternates** (`[alternates]`; the signals' Task 14b).
- `python tools/build.py --signals v16 --nodeploy` takes every one,
  `--signal closer=v16` one (repeatable). The tables, the flags and
  `build/signals.json` follow (so the checks expect v0.16's sounds there:
  "a v16 build is checked against v16's sounds"); G2 and the guide stay
  the release's. The build prints what it takes (`signals_report`).
- `build/signals.asm` holds this build's tables and flags,
  `SG_<NAME>_V16 = 0|1` for every alternate, and under `.ifdef SG_ALT`
  every alternate's. A table-only alternate changes the tables alone;
  one that changes code keeps both ways under its flag:
  `notcomplete.v16`'s chirp (`defs.asm`'s `NOTICE`, its other way, also
  `NONOTE`'s now: `partial` plays `NOTICE` in every image; `report.asm`
  leaves the notice's kinds out, no `RPNOTE`; `note_report` prints the
  chirp everywhere). The 8 Mbit dead test's codes follow the tables with
  no code of their own (its strings are made from the shapes taken); the
  standalone's `show.asm` is v0.16's code alone.
- **The rot check:** every build assembles the
  cartridge's banks 1 and 0 with `SG_ALT` (`build.py`'s `rot()`, into
  `build/scratch/v16-cart8m-sysa` and `v16-cart8m-ram`:
  two programs, not a second build; bank 0, since the signals' Task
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
against the bytes MADS shows), and the standalone's `sk_*`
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
  each is in parts ([The 8K tapes in
  parts](#the-8k-tapes-in-parts-three-ways-the-three-ways-plans-task-8)):
  its start part has the boot, its program everything else, and the block
  in low RAM ($0480-$07FF: 838 of 896 bytes a tape's, 865 a disk's) the
  start test and the next part's loader. The programs' room, bytes free:
  `diag-8k-01-ram` 86, `-02-rom` 576, `-03-input` 273, `-04-ports` 917,
  `-06-video` 504, `diag-8k-memtest` 84 (before
  `PAINT`; their `.error`s stop the build when one runs into the BSS page). Ways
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
  RAM16's and SOUND's, 252 of its 254 bytes) are close too. The
  boot disk's ROM piece has 695 bytes free since the three-ways plan's
  Task 7 (test 1's result is CONSOLE's; `NOXLREPL` is all it keeps).
  `diag-8k-01-ram`, `diag-8k-02-rom` and `diag-8k-memtest` are built
  without the chirp's ticks on the speaker (`NOTICKS`, 24 bytes: they had
  no room while they were one part; their start parts have it now, as the
  ROM, input and video programs have for the new codes and the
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
| `src/common/` | shared: `boot.asm` (alive, checksum, low RAM, size probe), `part1.asm` (an 8K tape's start part), `low.asm` (its block for low RAM: the next part's loader and the start test) and `lscreen.asm` (the screen's shadows before that loader), `ramat.asm` (is there RAM at a page: the one rule), `dsum.asm` (a later part's or a disk piece's own sum), `display.asm` (screen prerequisites), `report.asm` (the reporter and keys), `screen.asm`, `ramtest.asm`, `pagetest.asm` (a program's own RAM, page by page), `xlram.asm` (RAM under the OS, 130XE banks; `osoff`, the OS out with port B checked as a live port: D3's FX9), `chipchk.asm` and `piachk.asm` (the cartridge's chip probes after its RAM test, in the chips' bank, test 2's since BB1: D3's FX5; `piachk` also at a tape's or a disk's boot: FX9; the cartridge's boot runs `P_PIAF` itself: the flow-first plan's Task 7), `inset.asm` and `insamp.asm` (a tape's or disk's start test of its inputs, and the sample of the held ones it shares with the cartridge's `inboot`: `INSTAT`, `INOK`), `p2entry.asm` (a later part's entry: the block in low RAM there and its own sum, else the bad load's code), `vars.asm`, `defs.asm`, `hw.asm`, `lib.asm` |
| `src/tape1/` | the RAM test: stage 1 and stage 2 |
| `src/tape2/` | the memory test (`diag-8k-memtest`, `diag-16k-memtest`, the cartridge's) |
| `src/system/` | tests 1-7: `main.asm` builds a program from the tests `WANT_*` picks; one file per test (`t_rom`, or `t_rom8` where the board has no room, `t_kb`, `t_con`, `t_joy`, `t_pad`, `t_pok`, `t_gtia` and `t_gtia2`, its video modes page); `common.asm` the flow, the menu and the end of a tape; `tlist.asm` the order; `kbmap.asm` the keyboard map (`tools/gen_kbmap.py`) |
| `src/cart/` | the cartridge: `romsum.asm` (bank layout, sums), `ldmem.asm` (the long test's loader), `undercart.asm` (the RAM under it), `hello.asm` and `audio/` (the sampled "hello", made by `tools/mkhello.py`) |
| `src/deadtest/` | the dead test (see [The dead test](#the-dead-test)): `start.asm` (each round's start), `rows.txt` (every screen's table), `row.asm` (a row's bank), `ramrow.asm`, `xosbank.asm` and `osmac.asm` (the RAM's and the OS's tests), `store.asm`, `page.asm`, `waits.asm` (the frame's waits), `console.asm` (the serial console's macros), `wordbank.asm` and `speak.asm` (the word banks), `probe.asm` (the probes: `P_POKEY0`, `P_TIMER`, `P_TIMER2`, `P_GTIA`, `P_PIAF` ...: the suite's `piachk`, `chipchk` and boot use it too), `font.txt`, `words/` (each word's recording, `.wav`, and its bytes, `.bin`; `words.txt`); `code.asm` (the fault's code); the 8K standalone alone: `main.asm`, `stageb.asm`, `show.asm`, `frame.asm`, `framemac.asm`, `lineshow.asm`, `screen0.asm`, `text.txt`; made by `mkromid.py`: `ostab.asm`, `crc8tab.asm`, `romtext.txt` |
| `src/rommap/` | the ROM map (see [The ROM map](#the-rom-map)): `main.asm`; `pagetab.asm`, its tables, made by `build.py`'s `rommap_tab` |
| `src/common/roms.txt` | the ROM list: every ROM the programs name (see [The ROM list](#the-rom-list)) |
| `src/common/signals.txt` | the signals: every sound and colour, and every code, one row each; the tone tables and the checks' expectations are made from it (see [The signals file](#the-signals-file)) |
| `src/common/romtab.asm` | the known ROMs' CRC32s and names (test 1), from `roms.txt` |
| `src/disk/` | the boot disk's boot sectors (`boot.asm`), loader (`dload.asm`) and the RAM pieces' hand-over to the menu's piece (`ramhand.asm`: RAM16's stage 2 and SUM8, RAM8's summary); the disk set's two-program boot (`setboot.asm`) |
| `src/basic/` | BASCRC: the BASIC listing and the machine code (its disk's boot, and its executable) |
| `tools/` | `build.py`, `mkcas.py`, `mkcar.py`, `mkatr.py` (the disks), `mkbasic.py`, `mkhello.py`, `sim.py`, `controls.py` ([the three ways' checks](#the-three-ways-checks-toolscontrolspy)), `antic.py` (the simulator's picture of a screen with more than text: test 7's modes page), `cycles.py` (`sim.py --cycles`: the 6502 and ANTIC cycle by cycle, the cycle trace's writer and reader, and the lockstep's pipe to the A8PicoCart fork's bus sim, `sim.py --pico`, see [Cycle-exact mode](#cycle-exact-mode)), `cyclestest.py` (its checks), `cosimproof.py` and `cosimtable.py` (the lockstep run against the A8PicoCart fork's hardware log, row by row, on the bench, and its table: [the proof](#cycle-exact-mode)), `cyclecompare.py` (two cycle traces compared cycle for cycle) and `ghdl/` (the MiSTer fault core's cycle dump in GHDL and its runs on a bench server: the cross-check `sim.py --cycles` was held against; its two `.vhd` files, `tb_cycledump.vhd` and `cyc_probe_pkg.vhd`, are derived from Mark Watson's Atari800 core and are under his terms, non-commercial use only, not the MIT license: `LICENSE` has his notice), `disktest.py` (the boot disk's checks), `carttest.py` (a cartridge over RAM, the slot read, the long test's fixes), `deadtest.py` (the dead test's checks), `rommaptest.py` (the ROM map's), `suitepool.py` (the suites' checks several at once), `allsuites.py` (every suite at once), `simpool.py` and `simremote.py` (the bench's shared slots, here and on other machines), `bench.py` (the suites on the bench's hub), `mkfont.py`, `mkdtext.py`, `mkromid.py` (the ROM list's tables), `mkrows.py` (every screen's rows, from `rows.txt`), `mksignals.py` (the tone tables and the checks' expectations, from `signals.txt`), `mkvoice.py` (the words' recordings, Kokoro's: outside the build), `mkwords.py` (the words' bytes), `docshots.py`, `gen_kbmap.py` |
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
- an Axlon-type RAM card at $4000-$7FFF of a 400/800 (`--axlon core`: the MiSTer core's, 256 banks, the register at
  $0FC0-$0FFF and $CFC0-$CFFF, bank 0 the card's own; `cfff`: the Incognito's, $CFFF alone, awake in bank $FF, bank 0
  the main RAM; `d7xx`: any write to $D700-$D7FF, two banks by bit 0 or `--axbanks`, 0 the main RAM, `--axstart` its byte at
  power-on; `mosaic`: 4K banks at $C000 by a write to $FFC0 up, `--axbanks` 4 or 36; `core` and `cfff` with `--xl`: $CFFF, the OS in); a `d7xx:` line counts the writes there on any machine; the card's last line says how often the register was written and the bank at the end
- RAM faults: stuck bits (`--stuck`, given more than once for several:
  a bank's two bits, or main RAM and a 130XE bank, `xN`; `ax`: every bank of an Axlon-type card), flaky bits (`--flaky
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
a screen turned on in the frame its pointer is set,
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
- `cyc-vcount-top-code`: the suite's ANTIC check's one-cycle
  top (131, 156) read and counted, a good chip all the same, and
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
cure, and runs the mechanism on checks with no image. None now.

Four suites run built images in the simulator: `disktest.py`,
`carttest.py`, `deadtest.py` and `rommaptest.py`.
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
- `carttest.py`, `deadtest.py --static`, `--layout`,
  `--words`, `mkromid.py --check` and
  `cyclestest.py` write nothing there.

No suite may run while `build.py` does: every image is written in place.

`tools/allsuites.py` is the one command for all of it: `build.py` if asked
(`--build`; it never deploys), then `disktest.py --images` by
itself, then nine suites started together, each its own process:
`deadtest.py`, `deadtest.py --static`, `--layout`,
`--words`, `rommaptest.py`, `carttest.py`, `disktest.py --noimages`,
`mkromid.py --check` and `cyclestest.py` (the
cycle layer's default checks, one process). Each suite's output goes to
`build/suites/<name>.txt`; a line per suite is printed as it ends (`PASS`
or `FAIL` by its exit code, its `PASS` and `FAIL` lines counted, its
time), then the totals; exit 1 if any suite failed. The cores are shared
out among the four that run the simulator in many checks by their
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

**A part of the suites.** `python tools/bench.py --build --only 'op-*' deadtest-static` runs only the
checks, of any suite, and the one-process suites that the names or patterns match, on every
machine's slots: 236 of the dead test's checks take a little over two minutes. `--only` is always
the last option. A pattern that matches nothing stops the run. The shared run log has it as `diag part`,
so that its length is never a full run's ETA; its own ETA is a full run's, since a part can be any length. `mkromid-check` needs numpy on the hub.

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
  same output) with `ATARI_SHARE` naming its copy of the ROM share (it wins
  over `tools/share.local`, which goes along with `tools/`: `share.py`).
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
`rid-keyword-0` among them) each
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
`run`, a look every 0.5 s). The page's are `op-*` ([the page's rows](#the-pages-rows-rowasm)),
judged against `rows.txt` alone; the others are what the suite does after the dead test (the chips again,
`ho-*`; the inputs, `si-*`, `in-*`; VCOUNT stuck, `vc-*`; test 1's self-check, `self-*`), port B's pins
(`pb-safe-*`), the serial console, the standalone, and `3w-*` from `controls.py`. Those that walk to the suite by a press at a fixed
time (`GO8M`, 17.34 s) were timed on the dead test before the page and wait for the one-page plan's Task 8, which times
them again.
`carttest.py`'s `notes()` reads voice 1's notes from the `--events` log, each
as its Hz, from AUDF1 at AUDCTL bit 0's clock, and its length, AUDC1 on
to off, within 5% and 2 frames; `spknotes()` the speaker's; `sig_items` what a code should be,
from the signals file. The other modes:

- `--static`: what needs no run of the cartridge. The standalone's stage B: no stack, no
  zero-page or indirect use, no RAM operand but its test's own. The simulator's models:
  `--vcountstuck` (VCOUNT reads N on every line of two frames while each WSYNC still ends a line);
  `--piaa0`, `--piaa1`, `--piaaat` ($D300-$D303 as the PIA decodes them with a select's pin at 0 or 1); POKEY
  (RANDOM's fill after SKCTL 0, timer 4 in init mode and latching, `--pokeyt4dead`, `--pokeydead`, `--turbo`),
  its timers 1 and 2 (`static_timers`), `--nopokey` and `--nopokeyat`; each machine's empty bus for a chip not there (`static_bus`:
  `--nopia`, `--nogtia`, `--nogtiaat`, `--conbounce`, `--gtiadead`, port B's pins, `--seed`); the pin log and `pb_safe`
  (`static_pb_safe`); the serial port (`static_serial`). POKEY's row for every set of dead parts
  (`static_pokparts`). Every PIA write in the dead banks at a listed site, and `P_PIAF`'s own values
  (`static_pia_writes`). `static_suite_vcount` (D3's FX3): every loop in `src/system`,
  `src/common`, `src/tape2`, `src/cart` and `src/rommap` that reads
  VCOUNT decrements a counter in it, but the loops under `.ifdef BAREVC` (the images with no room) and
  the ROM map's main loop and window. The signals ([the signals file](#the-signals-file)): `static_signals` and
  `static_tables`, the tone tables as built, unit for unit. The hint rows' width.
- `--layout`: every bank's tail in the 8 Mbit image (the diag tail's
  $BFE8 selecting `DEADBK`), the dead banks a run from `DEADBK`, each with its CRC32 in its tail; the chips' bank test 2's and
  bank 0's stub calling its `chipchk` (`STA $D500+KBBK`, `JSR CHIPCHK`,
  `STA $D500`, `RTS`); the font in bank 0, test 2's bank, the rows' and the page's;
  and the `.car` type 75 with the `.bin`'s 1 MB after its
  header.
- `--words`: every word's file decoded (its holds by `mkwords.py`'s
  rules): its samples whole pages, its first and last level 0,
  its ramps stepping by 1. The player is `op-word-regs`: every word played from the build's banks
  (py65), POKEY's pass and the speaker's: a write for each sample of the file and no other, each on its scan line,
  through the bank changes inside it.

The simulator's options for it: `--hole LO-HI` (no RAM there), `--nochip
D800|E000`, `--rompoke`, `--carpoke BANK:ADDR=VAL`, `--vcounttop N`
(VCOUNT stops there: a bad ANTIC), `--vcountbit B=V` (VCOUNT's reads
with bit B stuck at V, the count going on: a dead output driver; the
`c-vc-bit*` checks), `--vcountstuck N` (VCOUNT always reads
N while WSYNC and the frames go on: every wait must give up; the
`wait-vc*` checks, and `--static` checks the model; the suite's waits
too, `vc-stuck*`, and with `--vcounttop 110` its picture with no frame
clock, `vc-top110*`), `--ramc000` (a 400/800 with RAM at
$C000-$CFFF, holding power-on junk); for the OS chips `--romstuck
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
every register 0; a `.car` only), `--stuckat SECS[:UNTIL]` (`--stuck`'s bit in main RAM sticks only from
SECS on, or to UNTIL: a fault that comes after the RAM test passed, or goes); and in carttest's and deadtest's checks, `@<CRC32>` names a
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
serial port: 9623 baud, 8N1 (AUDCTL $28 AUDF3 $56 AUDF4 $00 SKCTL $23), <n> bytes, <n> lines at <s> s
serial: FAULT: BANK 3
serial: BANK 3     BAD: BIT 4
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
compares with what the suite found there.
(A jump to the
OS's reset entry, the hand-over up to 0.16's first build, still runs as a
cold start with the chips cleared and the PIA set as the OS sets them;
only an entry in the OS ROM counts: with `--swapchips` the reset vector
reads the other chip, $0DF0 on rev B NTSC, an address in RAM.)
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
last written, so the border keeps its colour.
`deadtest.py`'s `memtest-romtrap` and `memtest-noE000` use all three, and
check the long memory test's clock against the simulated time (`clock()`).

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
Mike's four readings) pass the two options.

`--romalias` acts on the address before the board; `--swapchips` swaps
the E and F chips' bytes (data only) wherever they sit; `--romchip`,
`--rompoke` and the other `--rom*` faults go with each chip's bytes, at
its image's addresses. The rows' findings on them are `op-800-os-*`.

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
  table. `PROMPTS`: the prompt places (D10, the standalone's, and the suite's S1-S17; the
  page's keys are `op-keys-*`), each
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
  and `-noram` the loop: [On to the suite with any chip out](#on-to-the-suite-with-any-chip-out-the-three-ways-plans-task-2c)).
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

- **The faults.** Its Faults page in the OSD takes one RAM fault and two
  chip faults at a time: stuck RAM bits, a bank missing, OS chips out or
  flaky, POKEY, PIA, GTIA, ANTIC and MMU faults, a flaky cartridge byte, a RAM
  expansion's banks, bank select and supply ("Exp"). It has the popular RAM
  boards and an Incognito to put them in (v0.10; its `docs/FAULTS-MENU.md`). A
  48-byte `.flt` faults file sets any number at once and adds more:
  several RAM bits, bits stuck on OS, cartridge or all reads, GTIA or
  ANTIC not there, PORTB bit 0 low, TRIG3 low, RDY held, supply noise. A
  loaded file is remembered across core loads, and a "Faults file ACTIVE"
  popup shows at each reset while it is in force.
- **How the dead test is checked with it.** The core's
  `docs/TEST-SCRIPT.txt` is the step-by-step run on a MiSTer with
  the newest `diag-cart-8mbit-v0.17.N.car` (v0.16.29 at part 1; the
  `.bin` beside it is the MaxFlash's), genuine OS ROMs and CPU speed 1x. Each
  step picks a fault on the Faults page or loads one of the sample files
  in its `faults/` (47 in v0.10), presses F10, and says what the dead test should
  show and say: "VCOUNT stuck at 0" gives `ANTIC      BAD: VCOUNT`,
  `pia-out.flt` gives `PIA        BAD: NOT THERE`, `bad-version.flt` must be
  refused. To end a file's
  faults: load `none.flt`, then F10. Its `sim/flt.py` writes new `.flt`
  files.
- **Where a fault locks the machine:** a run that freezes on the blue
  working border ($84) stopped in a test. A black border at a round's
  start is the cold start's.
- **The CPU's turbo: off (1x).** The page's row colours are written by the
  CPU, line by line; at 2x they landed a line below their text (seen on the
  core as a 130XE, 2026-11-27, on the page before this one). POKEY's checks
  have room for a CPU four times as fast; at 16x a good POKEY is taken for
  out. The serial bytes come faster than POKEY can send them.
- **By machine (D3's FX6, the diag's side).** "Empty reads: Like
  hardware", the default and every sample file's, reads a random byte on
  a 400/800 and on the 130XE setting (RAM XL 128K), and $FF on an XL/XE
  at 64K (`fault_inject.vhd:782-784`; `fault_config.vhd:165-166`); a
  missing RAM bank reads the same. In the checks: `BUS800`, `XE3` (with
  it `--nopia`, `--nopokey` and `--nogtia` read random) and `XL3`
  (`carttest.py`). So several faults differ by machine. The list is
  history: what the D3 build did, in the old screens' words (a line's words now
  are `rows.txt`'s). What the D3
  cartridge did (the core's `docs/faults-design.md` 11.3 has every row,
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
    `BAD CHIPS         PIA` (FX5), and on an XL/XE "at 1" bank 4 and test
    1's lines say `NOT CHECKED` (FX9; v0.16: bank 4 `NOT FOUND`, `OS
    XL/XE unknown`). Before Task 2 the dead test handed over first
    (17.44 s on a 48K 400/800, 18.19 s on an XL/XE): Mike's "pia a1 0/1
    at 30 goes undetected" on the core.
  - **VCOUNT stuck at 0 or 200:** junk in mixed modes (the MiSTer
    flashes and rolls); after a key the suite runs with no picture, by
    its sounds (FX3; v0.16 hung).
  - **ANTIC, GTIA, POKEY or the PIA found bad, then a key:** the suite's
    menu and results page `BAD CHIPS         <part>`, the final result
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
own: the page is the same.) The dead test's three pictures (`dead-01` to `dead-03`)
and their runs are of the page before the board: the guide shows the page as
text, and the runs wait for words it no longer has.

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
  by stage 1's results, the RAM test's page and the menu's line 0.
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
  back is `march2`'s to report (`xe-bank5`, `xe-bank5-hi`). It then asked
  main RAM's $4000 to be good: one bit stuck there, or main bank 2 dead,
  hid the four banks and BANK 4 said `OK 64K`. Since 2026-12-26 the byte is
  compared with what main RAM read before, not with $5A; with no main RAM
  there (`ramat`), RAM that answers with bank 0 in is the proof
  (`op-suite-ram-130xe-b2-*`; none on a 16K 600XL's noise:
  `op-suite-ram-600xl-noise`). Every RAM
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
