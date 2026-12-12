# A build number on every deploy: v0.16.N (short design)

Date: 2026-12-12. Branch `rom-id`.

## Why

Mike, 2026-12-12: "where is the new build? Are you incrementing the v0.16.xx xx number with changes?"
Every build is named and titled `v0.16`, so two different builds on `_diag` (Dec 2's Task 4 and
Task 6 builds, for example) can only be told apart by their md5. Mike needs to see at a glance which
build he is testing and whether a new one has landed.

## What Mike picked

The build number shows **on the title row and in the file names** (2026-12-12). It goes up by one on
every deploy to `_diag`. The share keeps the older numbers. The first is **v0.16.1**: Task 6's build
after its fix round.

## Approaches

- **The number on the title row and in every release file's name.** Picked. Unmistakable. Each deploy
  adds new files to the share, and Mike picks the new file on the MiSTer.
- **The number on the title row only,** file names staying `-v0.16`. Not picked: a new build overwrites
  the old under the same name.
- **A commit hash on screen.** Not offered: too long for the title row, and hashes have no order.

## The design

- **One number, set in one place:** `VERSION` in `tools/build.py` becomes `'0.16.N'`. It already feeds
  the file names (`-v0.16.N`) and the assembler's `VMAJ`, `VMIN` and `VPAT`.
- **Every title shows it:**
  - the suite's title bar (`src/common/screen.asm`: it already prints a one-digit patch where there is
    room; widened to two digits);
  - the dead test's title bar (`src/deadtest/screen0.asm`) and its serial line (`conram.asm`);
  - the ROM map's title (`src/rommap/main.asm`).

  Where a title has no room (the longest titles on the 16K tapes), the version is left out, as
  `screen.asm` does today.
- **Every release file's name carries it:** the cartridges, tapes, disks, the disk set and the ROM map
  on the share.
- **The number goes up only on a deploy (D1, my call):**
  - `python tools/build.py --deploy`, or `python tools/bench.py --build --deploy`, raises N, builds
    and deploys. The new `VERSION` is committed with the deploy.
  - A plain build no longer deploys. This replaces "every build deploys". Otherwise every build of a
    task's work in progress would take a number and land on the MiSTer.
- **With every deploy, Mike gets told:**
  - a `CHANGELOG.md` line `v0.16.N: <what changed>`;
  - a message with what to look for;
  - the list of known gaps (the dead test's `KNOWN_GAPS`), printed by the deploy. This is the review's
    I4: a deploy is never silent about them.
- **The standalone dead test** (`diag-deadtest-v0.16.N.car`) gets the number too. Its title row's fill
  gets shorter, so no bytes are added, but its md5 changes with each number. The checks that pin md5
  `763fc278` to prove the standalone untouched compare it with the version's bytes masked out instead
  (D2, my call).

## Goals, non-goals, anti-goals

- **Goal:** the title row and the file name say which build is running; a new deploy always has a new
  number.
- **Non-goals:**
  - The release itself (v0.16 to v0.17) is unchanged.
  - No number goes on GitHub until Mike tests and says push.
- **Anti-goals:**
  - A number that changes without a deploy.
  - Two different builds under one number.
  - Something on `_diag` that `CHANGELOG.md` doesn't describe.

## Left to the builder

- How `--deploy` writes the new number (an edit to `build.py`'s `VERSION` line) and how `bench.py`
  passes it to the hub before building.
- The guide's and README's file names: written as `v0.16.N` where they name a file.
