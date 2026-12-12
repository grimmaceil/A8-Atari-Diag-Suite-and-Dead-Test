# A build number on every deploy (v0.16.N) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every deploy to `_diag` gets the next build number, v0.16.N. The number shows on every
title row and in every release file's name. A plain build no longer deploys.

**Architecture:** `VERSION` in `tools/build.py` (`'0.16.N'`) stays the one source. Its third part
feeds the assembler's `VPAT`, which the title code prints. `build.py --deploy` raises N, builds and
deploys. It puts the old number back if the build fails, and it never puts different bytes under a
number already on the share.

**Tech Stack:** MADS 2.1.9 (6502), Python 3 (`tools/build.py`, `tools/bench.py`, the checks in
`tools/deadtest.py`, `tools/carttest.py`, `tools/rommaptest.py`).

**Spec:** `docs/superpowers/specs/2026-12-12-build-number-design.md` (approved by Mike, 2026-12-12:
"yes, deploy it as v0.16.1").

## Global Constraints

- The first deployed number is **v0.16.1** (Task 6's build after its fix round, e4ed5e6).
- The number shows on the title row and in the file names: `-v0.16.N` (Mike, 2026-12-12).
- Only `--deploy` deploys and raises the number (D1). A plain `build.py` and `bench.py --build` build
  only. `--nodeploy` is still accepted and does nothing.
- The standalone's check masks the title row's version field (D2). Its other bytes stay md5
  `763fc278` (computed with the mask).
- **No push** until Mike tests and says push. Commit locally, staging only your own files by name.
  Never commit the build's deletion of the tracked `-v0.15` files.
- **Suites only on the bench** (`python tools/bench.py --build`, about 5 minutes). Single checks may
  run here.
- Text on the Atari: 40 columns. VPAT is 1 to 99.

## Review Focus

1. **A build that fails after the number was raised.** The old number must come back; no gap and no
   lost number. Task 2, `deploy-fail-restores`.
2. **Two builds under one number.** `--deployonly` at a number the share already holds, with
   different bytes, must refuse and change nothing. Task 2, `deploy-same-number-refuses`.
3. **Two-digit numbers (v0.16.10 and up).** Every title must show them or leave the version out,
   never print a garbled digit. Task 1, `title-v2digit`.
4. **`bench.py --build` with neither flag.** It must not deploy; before this plan it did. Task 2,
   `bench-no-deploy`.
5. **The longest titles (the 16K tapes).** With the patch digits they leave the version out, and the
   title text stays whole. Task 1, `title-v2digit` on the 16K tape's title.

---

### Task 1: The number on every title row and in every file name

**Files:**
- Modify: `tools/build.py:56-57` (`VERSION`, `VDEFS`)
- Modify: `src/common/screen.asm:251-270` (`s_ver`, `VERLEN`: VPAT 1-99)
- Modify: `src/deadtest/screen0.asm:9-16` (the dead test's title bar)
- Modify: `src/deadtest/conram.asm:7-11` (the serial line's title, `ca`; the 256-byte rule kept)
- Modify: `src/rommap/main.asm:1026-1033` (the ROM map's title)
- Modify: `tools/deadtest.py` (`TITLE`, the md5 pin's mask), `tools/carttest.py`,
  `tools/rommaptest.py` (any title or file name written `v0.16`)
- Docs: `docs/DEVELOPMENT.md` (the version: where it shows), `README.md` and `docs/USER-GUIDE.md`
  (file names written `-v0.16.N` where they name a file)

**Interfaces:**
- Produces: `VERSION = '0.16.N'`, matched by `^VERSION = '(\d+)\.(\d+)\.(\d+)'$` (Task 2 rewrites
  this line). `VDEFS = {'VMAJ': '0', 'VMIN': '16', 'VPAT': 'N'}`. File names `<stem>-v0.16.N<ext>`.
- Every title reads `V0.16.N`: two digits after the second point when N > 9.

- [ ] **Step 1: Write the failing checks** in `tools/deadtest.py`, with the version read from
  `build.py`:
  - `title-ver`: the dead test's row 0 ends `v0.16.1` (the summary's lower-case inverse) at 1 s, and
    the serial's first line is `DEAD TEST V0.16.1`.
  - `static_standalone_masked`: `build/diag-deadtest.car` with row 0's 30 bytes after ` DEAD TEST`
    set to `$80` has the md5 recorded from e4ed5e6's build, with the same mask.

  In `tools/carttest.py`: `suite-title-ver`, the suite's title bar shows `V0.16.1` (a title with room).
  In `tools/rommaptest.py`: `rommap-title-ver`, row 0 ends `v0.16.1`.
- [ ] **Step 2: Set `VERSION = '0.16.1'`. Run** `python tools/build.py --nodeploy`, then
  `python tools/deadtest.py title-ver static_standalone_masked`,
  `python tools/carttest.py suite-title-ver` and `python tools/rommaptest.py rommap-title-ver`.
  Expected: `title-ver`, `suite-title-ver` and `rommap-title-ver` FAIL, since the titles still say
  `v0.16`. `static_standalone_masked` PASSes (a cover: the mask hides the change to come).
- [ ] **Step 3: Implement** the patch digits in the four title sources. In `screen0.asm` and
  `main.asm` the fill (`:26`, `:28`) gets shorter by the extra characters, so row 0 stays 40. In
  `screen.asm`, `VERLEN` is 7 for a one-digit N and 8 for two digits. The 16K tapes leave the
  version out as today. `VDEFS` takes the third part.
- [ ] **Step 4: Run the four checks again.** Expected: PASS. The release folders hold `-v0.16.1`
  files only.
- [ ] **Step 5: `title-v2digit`:** build once with `VERSION = '0.16.12'` (`--nodeploy`). Row 0 ends
  `v0.16.12` on the dead test, the ROM map and the suite. The 16K tape's title is whole, with no
  version. Then set `VERSION` back to `'0.16.1'` and rebuild.
- [ ] **Step 6: The bench:** `python tools/bench.py --build --nodeploy`. Expected: every suite
  0 FAIL, 11 KNOWN GAP. Fix any check that wrote `v0.16` by hand so it reads `VERSION`.
- [ ] **Step 7: Commit** (the sources, the tools, the docs):
  `0.16.1: the build number on every title row and in the file names`.

### Task 2: Only `--deploy` deploys, and it raises the number

**Files:**
- Modify: `tools/build.py` (the arguments near `:1677-1690`, `deploy()` near `:1766`)
- Modify: `tools/bench.py` (the arguments near `:147`, the deploy step near `:163`)
- Docs: `docs/DEVELOPMENT.md` ("The bench, quick start", the build's flags), `CHANGELOG.md`

**Interfaces:**
- Consumes: Task 1's `VERSION` line format.
- Produces:
  - `build.py --deploy`: raise N in `build.py`'s `VERSION` line, build, deploy, then print the known
    gaps (`KNOWN GAPS (n): name ...`, from `deadtest.KNOWN_GAPS`) and `v0.16.N deployed`. If the
    build fails, put the old line back and exit non-zero.
  - `build.py` with no flag: build only, then print `not deployed (python tools/build.py --deploy)`.
  - `build.py --deployonly`: as today, but refuse (exit 2, nothing copied) when the share holds a file
    of this number with different bytes.
  - The environment variable `ATARI_DEPLOY_DIR` names the deploy folder in place of the share (for
    the checks).
  - `bench.py --build --deploy`: run `build.py --bumponly` here (the number raised, no build), sync,
    build on the hub, then `build.py --deployonly` here. Without `--deploy`, no deploy.

- [ ] **Step 1: Write the checks** in a new `tools/buildtest.py`. Each runs `build.py` with
  `ATARI_DEPLOY_DIR` set to a scratch folder, saves `build.py`'s `VERSION` line before it, and puts
  it back after:
  - `plain-no-deploy`: `build.py --nodeploy` and `build.py` copy nothing.
  - `deploy-bumps`: from `0.16.1`, `--deploy` leaves `VERSION = '0.16.2'`, every release file
    `-v0.16.2` in the folder, and prints `KNOWN GAPS (11)`.
  - `deploy-fail-restores`: with a deliberate assembly error, `--deploy` exits non-zero and the line
    is still `'0.16.1'`. Make the error with a scratch copy of the source tree, never the real `src/`.
  - `deploy-same-number-refuses`: one byte changed in a release file, `--deployonly` exits 2 and the
    folder is unchanged.
  - `bench-no-deploy`: `bench.py`'s argument handling with `--build` alone plans no deploy step
    (tested on its step list, with no ssh).
- [ ] **Step 2: Run** `python tools/buildtest.py`. Expected: all FAIL (no `--deploy`, no
  `ATARI_DEPLOY_DIR`).
- [ ] **Step 3: Implement** the interfaces above.
- [ ] **Step 4: Run** `python tools/buildtest.py`. Expected: all PASS, and `build.py`'s `VERSION`
  still `'0.16.1'`.
- [ ] **Step 5: Docs:**
  - DEVELOPMENT.md: the build's flags (`--deploy` raises the number; a plain build doesn't deploy);
    the bench quick start's lines.
  - `CHANGELOG.md`: a "Build numbers" note at the top of 0.16's entry.
- [ ] **Step 6: Commit:** `tools: only --deploy deploys, raising the build number; a number never
  holds two builds; the known gaps printed with each deploy`.

### Task 3 (the coordinator): Deploy v0.16.1

- [ ] **Step 1:** Task 6's re-review is clean (or its fixes are in). `python tools/bench.py --build`
  shows every suite 0 FAIL, 11 KNOWN GAP.
- [ ] **Step 2:** `python tools/build.py --deployonly`: Task 1 already set `VERSION = '0.16.1'` and
  the bench built it, and nothing holds that number on the share, so no raise is needed. From
  v0.16.2 on, deploys use `--deploy`.
- [ ] **Step 3:** Check the share: the md5s of `diag-cart-8mbit-v0.16.1.car` and `.bin` match
  `carts/`; row 0 of the dead test reads `v0.16.1` in a simulator run of the share's file.
- [ ] **Step 4:** `CHANGELOG.md` line `v0.16.1 (2026-12-12): Task 6 (the failsafe PIA probe, the
  store-free RAM test) and its fixes; 11 known PIA gaps`. Commit with the docs.
- [ ] **Step 5:** Tell Mike: the file names; what to look for (the PIA select faults' rows; RAM with
  the PIA bad; the title's `v0.16.1`); the 11 known gaps in plain words.
