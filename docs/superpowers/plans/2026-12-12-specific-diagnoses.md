# Specific diagnoses, and over-voltage first: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The dead test names what failed in each chip, and says first, on screen and in words, that
several faults at once mean "check the power supply". Row 22 with bank 1 bad says why nothing goes
on.

**Architecture:**
- Each chip check in stage A (`src/deadtest/chips.asm`, with RAM) already sets its chip's bit in
  `R_ROMBAD`. It also keeps which part failed, in a byte of its own in stage A's results page.
- A ROM-phase chip turn (`src/deadtest/romid/chips.asm`, no RAM) works out the same parts again where
  its line is chosen, so its line number names them.
- The over-voltage verdict is worked out where the verdict row is drawn, from the parts that failed.
  With no RAM it is worked out from a fresh probe of each chip at that point (F5: no state in a bad
  chip, none in RAM that wasn't proved).

**Tech Stack:** MADS 2.1.9 (6502), Python (`tools/sim.py`, `tools/deadtest.py`, `tools/build.py`,
`tools/mkdtext.py`, `tools/mkwords.py` / the word banks).

**Spec:** `docs/superpowers/specs/2026-12-12-specific-diagnoses-design.md` (approved by Mike,
2026-12-12).

## Global Constraints

- **Mike:** "overvolt should be first and most important on screen and talking". The verdict row
  (20) reads `MANY FAULTS: CHECK THE POWER SUPPLY`, and its words are spoken before any other, every
  round.
- **Mike:** "The faults are more specific so the diagnosis should be too".
- **The parts to name:**
  - POKEY: not there / RANDOM stuck / timer 1 / timer 2 / timers 3+4 (timer 4). Serial out dead
    can't be seen: the guide says so.
  - ANTIC: VCOUNT stuck / VCOUNT tops early / the frame or line clock missing.
  - GTIA: not there / collisions dead.
  - The PIA: register select (exists) / its DDRs read $FF / not there.
- **Text:** 40 columns at most, in the existing style (`POKEY      BAD: TIMER 4`). Mike may reword.
- **One fault alone never raises over-voltage.** A PIA fault that makes RAM read bad counts as one.
- **The fault core's `overvolt.flt`** (simulator: `--nopia --nogtia --stuck 0000-10000:4:0
  --romflaky E000-F000:1`) raises it on both buses.
- **Work on `rom-id`, after the flow-first plan's Task 7 is committed.** Never alongside another
  implementer on this branch.
- **Plain builds only;** the coordinator deploys each task as the next v0.16.N.
- **Whole suites only through `python tools/bench.py --build`,** which shares the bench through
  `~/.atari-bench/runs.log`. Never run anything in a bench machine's shared folders.
- **No push.** Commit locally, staging only your own files.
- **The known gaps stay known gaps.** A new miss is a FAIL. The standalone keeps
  `static_standalone_masked`.
- **Banks are free:** if the word banks grow, the later banks move, and the checks read bank numbers
  from the build's labels (call C15).

## Review Focus

1. **A single fault that reads as several:** the PIA out on a 400/800's varying bus makes RAM and
   GTIA's reads look bad. That must not raise over-voltage. Task D1, `ov-not-pia-*`.
2. **POKEY out on an XL's $FF bus:** "not there" and the timer parts must not both be named.
   Task D2, `pd-out-xl`.
3. **Two faults in one chip,** for example RANDOM and timer 1 (the core's "RANDOM+T1 dead"): both
   named, within 40 columns. Task D2, `pd-random-t1`.
4. **No RAM:** the turn's part line and the over-voltage verdict without stage A's page.
   Tasks D1 and D2, the `-noram` twins.
5. **Room:** the console, show and turn banks are near their floors (the XL/XE display banks have
   about 573 bytes free). Every task reports room.

---

### Task D1: Over-voltage first

**Files:**
- `src/deadtest/frame.asm` and the speaker bank's screens (row 20);
- the console bank (the serial verdict line);
- `show.asm` / `spkbank.asm` (the words first);
- `src/deadtest/text.txt` (the line);
- the word list (`check the power supply`);
- `tools/deadtest.py`;
- `docs/USER-GUIDE.md` (a section "Many faults at once: check the power supply first"), DEVELOPMENT,
  CHANGELOG.

**Interfaces:**
- **`OVERVOLT` (a macro, or a routine in each bank that needs it):** given this round's results, it
  says whether two or more unrelated parts are bad. With stage A's page those are the RAM banks and
  `R_ROMBAD`'s chip bits; with no RAM, a fresh probe of each chip.
- **The builder settles the rule,** and writes it as a table in DEVELOPMENT, so that the cases
  below hold.

- [ ] **Step 1: Write the checks.**
  - `ov-{800,xl}-s{1,2,3}`, the overvolt.flt pattern: row 20 reads
    `MANY FAULTS: CHECK THE POWER SUPPLY`, and the first words are "check the power supply".
  - `ov-not-pia-{800,xe}` (`--nopia` alone) and `ov-not-single-*`: one check each for a single RAM
    fault, GTIA out, POKEY out and ANTIC (`--vcountstuck 0`). None of them reads `MANY FAULTS`.
  - `ov-noram`: `--ram 0` plus two chips out. It reads `MANY FAULTS`.
- [ ] **Step 2: Run them on Task 7's build.** Expected: the `ov-*` checks that expect it FAIL; the
  `ov-not-*` ones PASS (covers).
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the checks, then the bench.** Expected: all PASS, 0 FAIL, the known gaps as
  before.
- [ ] **Step 5: Mutant:** the rule at one fault. The `ov-not-*` checks FAIL.
- [ ] **Step 6: Docs, room, commit:** `0.16: several faults at once: CHECK THE POWER SUPPLY, first, on
  screen and in words`.

### Task D2: POKEY's parts named

**Files:**
- `src/deadtest/chips.asm` (stage A's POKEY check keeps its parts in `R_POKPARTS`, a byte in the
  results page);
- the results page's detail row;
- `src/deadtest/romid/chips.asm` (`T_POK`: its line by part);
- `src/deadtest/romtext.txt` (`RPOK` lines L02...);
- the words;
- the console bank;
- `tools/deadtest.py`;
- the docs.

**Interfaces:**
- **`R_POKPARTS` bits:** 0 not there, 1 RANDOM, 2 timer 1, 3 timer 2, 4 timers 3+4.
- The turn's line is picked from the same bits, worked out again in the turn.

- [ ] **Step 1: Write the checks.**
  - `pd-out-{800,xl}`: `POKEY      BAD: NOT THERE` on the turn and the page; no timer named.
  - `pd-t4{,-xl}` (`--pokeyt4dead`): `BAD: TIMER 4`.
  - `pd-random-t1` (`--pokeydead`): `BAD: RANDOM, TIMER 1`.
  - Each has a `-noram` twin for the turn's line.
  - The words: "pokey timer four bad" and so on.
- [ ] **Step 2: RED on D1's build.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: GREEN, then the bench.**
- [ ] **Step 5: Mutant:** the part bits not kept. The `pd-*` checks FAIL.
- [ ] **Step 6: Docs (the guide says serial out dead can't be seen), room, commit:** `0.16: POKEY's
  fault named by part`.

### Task D3: ANTIC's, GTIA's and the PIA's parts named

The same shape as D2, for each chip:
- **`R_ANTPARTS`:** VCOUNT stuck / tops early / clock missing.
- **`R_GTIPARTS`:** not there / collisions dead.
- **`R_PIAPARTS`:** register select / DDRs read $FF / not there.

Checks:
- `ad-vc0`, `ad-vc200`, `ad-top128`;
- `gd-out`, `gd-coll`;
- `ia-a0`, `ia-a1`, `ia-ddrff`, `ia-out`;
- each with its `-noram` twin where the chip has a turn.

Commit: `0.16: ANTIC's, GTIA's and the PIA's faults named by part`.

### Task D4: Row 22 with bank 1 bad

- [ ] **Step 1: The check.** `keys-b1bad`: with `--stuck 1:5:0`, row 22 reads
  `BANK 1 BAD: NO GO ON  SELECT=TONES` (or Mike's wording), never `NO RAM` while banks 2-3 show `OK`.
  Its twin: with `--ram 0`, row 22 still reads `NO RAM ...`.
- [ ] **Step 2: RED, implement (`frame.asm`'s row 22 choice), GREEN, the bench.**
- [ ] **Step 3: Commit:** `0.16: row 22 with bank 1 bad says why nothing goes on`.
