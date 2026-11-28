# Roadmap

Where the project stands, what is next, and what comes later. Updated
2026-11-27. The decision log for the work in progress is the SDD ledger in
`.superpowers/sdd/` (on disk, not in git).

## Released

**v0.15** (main = origin, tag `v0.15`): the dead test in front of the
cartridge (diag mode, no RAM), spoken results on the 8 Mbit, the standalone
8K dead test, the boot disk, the disk set and the cassettes.

## Version 0.16, in progress (branch `rom-id`, local)

- **The version is 0.16 from 2026-11-27.** Builds are named `-v0.16` from then on, so a new
  build can't overwrite the `-v0.15` images on `_diag` that Mike tested.
- **The build Mike tested and called good** is tagged `known-good-2026-11-27` (b2a9b6c). Its
  images on `_diag` are the `-v0.15` ones from 10:35. The first v0.16 build is the same
  program with the new number.
- **The abandoned 0.16 attempt** (2026-11-22/23) is the branch `attempt-0.16`. Two of its
  files on `_diag` are stale: `diag-cart-1mbit-v0.16.bin` and `diag-cart-v0.16.car`
  (128K, no longer made). Every other `-v0.16` file there matches the new build.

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

| The spoken words at 15.7 kHz (one voice), with no clicks: each word ramps in and out from silence. They're packed into 26 banks (was 32), and 14 banks are free. A preview is in `build/words-preview.wav`. | `src/deadtest/speak.asm`, `wordbank.asm`, `tools/mkwords.py` |
| The dead test's pass is held for 15 s in all, from the results first showing to the hand-over, with the dark time while the words play counted in (about 13.7 s visible). A good machine reaches the RAM test about 17 s after power-on. | `src/deadtest/show.asm` (`T_PASSH`) |

**At the break (2026-11-27):** everything above is built and reviewed, and the image on `_diag` (10:35) is the final one. Mike should check on the 800:
- for any tick at the 25 places where a word crosses from one bank to the next (none is expected: the timing was measured even);
- the 8 Mbit `.car` on the MiSTer (type 75).

## Next: the dead test as a diagnostic tree

Design: `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md`.

**Added 2026-11-27 (Mike's new scope):** `docs/superpowers/specs/2026-11-27-deadtest-more-design.md`,
the tree design's companion, awaiting Mike's approval.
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
   It also checks the PIA's select lines (A0 and A1) before stage B keeps anything in the PIA. Stage B doesn't store its results in a PIA that fails that check, and the sticks aren't read with the PIA bad. Phase 0 left this open: an A1 fault from power-on is never named. With no RAM it shows as RAM faults; with RAM, as a dark screen with one note (ruling R17).
   It gives the no-RAM lines the plain show (timed by a counted loop, not POKEY). Phase 0 left this open too: with POKEY out and no RAM, the speaker plays the RAM code round after round and the lines never come.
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
- **The held final whole-branch review,** which triages `.superpowers/sdd/final-review-triage.md`.
- **The release:**
  - a version number;
  - README "New in" and CHANGELOG;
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
