# Gap roadmap: every open gap, in plans, one implementer at a time

Written 2026-11-28 for Mike's "fix all the gaps one agent at a time". It
collects every open gap from the designs, the ledgers and Mike's new
rules, and orders them into implementation plans. It is a roadmap only:
each plan below still gets its own plan file before an implementer starts.

## Short names

| Name | Is |
|---|---|
| tree | `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md` |
| more | `docs/superpowers/specs/2026-11-27-deadtest-more-design.md` |
| fs | `docs/superpowers/specs/2026-11-29-fault-suite-design.md` (§ = its section "The suite as the proof of the diagnostic tree", sub-sections 1-7) |
| p0 | `docs/superpowers/plans/2026-11-27-deadtest-more-phase0.md` |
| ledger | `.superpowers/sdd/2026-11-27-deadtest-more-phase0/progress.md` (rulings R0-R30, "Resume here", the `minor (deferred)` lines) |
| triage | `.superpowers/sdd/final-review-triage.md` (the earlier ledgers' held items) |
| roadmap | `docs/ROADMAP.md` |
| guide | `docs/USER-GUIDE.md` |
| fcd, fcp, fcl | in the fault core's repo (the A8 MiSTer Fault Test Core): `docs/faults-design.md`, `docs/superpowers/plans/2026-11-27-atari800-faults.md`, `.superpowers/sdd/2026-11-27-atari800-faults/progress.md` |
| Mike 1-4 | Mike's four quotes as given for this roadmap (1: the tree and "the most helpful path"; 2: the MiSTer and PuTTY; 3: RAM first, the CPU checks, the chip list; 4: "fix all the gaps one agent at a time") |
| D1-D22 | plans in this repo |
| F1-F4 | plans in the fault core's repo (the A8 MiSTer Fault Test Core) |

## How the order is chosen

- **One implementer in a repo at a time.** The diag plans (D) run one
  after another, in the order below. The fault core plans (F) run beside
  them in their own repo.
- **Each plan ends with a build deployed to `_diag`** that Mike can check
  on his 800, 800XL or MiSTer. No check asks him to pull, swap or burn a
  chip. The plans that can't end with a new image say so in their row:
  D2 (the fault suite's own rule is no 6502 changes, fs §4 "Should the
  suite's plan contain 6502 changes? No."), D6 (it deploys faults files
  and a checklist), F1 (docs; Mike already has the core), F2 (Mike's own
  hardware run) and F3 (Part B's first build waits for Mike's basic check
  of the current core, fs Part B "Timing").
- **The no-RAM, no-stack rule holds in every dead-test plan.** Each one
  ends with `deadtest.py --static` over every bank. Only the RAM test,
  the machine test's $C000 write and the cell probes touch RAM, and each
  puts back what it changed (more "Constraints"). The decimal flag is
  set on purpose only in the CPU check's bank (more "Constraints"). No
  flow state sits in a chip under test (tree "Constraints").
- **The fault suite comes right after phase 0** (D2), so it measures
  every later plan. From D4 on, each plan flips its catalogue rows from
  "known gap" to green and uses the suite's case as its RED check
  (fs §4). A red found by the suite goes to D3 at once (fs §4).
- **Phase 1 takes Mike's RAM rule, branch 3h, G1 and G3 together** (D4).
- **Sick-machine work comes before proving work** (more "The design in
  one page": "the proving kind ... is last"). The tree (D4-D9), then the
  new turns N1-N6 (D10-D15), then the 16K standalone (D16), then the
  proving pages (D17-D20), as more "Implementation phases" orders them.
- **Mike's CPU check comes straight after phase 1** (D5): the CPU is
  step 1 of the elimination order (fs §1, "As the tree design intends").

## The plans, in order

"Ends with" is what Mike checks on hardware. The gap ids are the rows of
the gap table below.

| # | Plan | Repo | What it does | Gaps | Depends on | Ends with |
|---|---|---|---|---|---|---|
| 1 | **D1. Phase 0 finish** | diag | p0's Task 5b (in progress), Task 6 (the serial console at 9600) and Task 7 | P0-5b, P0-5b-doc, P0-6, P0-7, P0-7q, P0-7t, M0-34, B-7e | none (5b dispatched, base b5c4967) | every test-1 image and the 8 Mbit on `_diag`. The 800 and 800XL as they stand look and sound as before; test 1's skip by START or fire; an SIO2PC on COM3 into PuTTY at 9600 8N1 shows the dead test's lines as text |
| 2 | **F1. Fault core Task 7, closed** | fault core | Task 7's as-built doc updates and every doc carry; the 25.1 build notes; the small test-tool minors | FC-T7, FC-T7b, FC-T7c, FC-T7m | none (runs beside D1) | no new core: Mike already has `Atari800_Faults_20261128.rbf` (fcl FR15, FR16) |
| 3 | **F2. Fault core Task 8** (Mike's hardware) | fault core | fcp Task 8 steps 1-12, plus "PIA out" in XL/XE mode; the coordinator writes fcd 11.5 Results | FC-T8, FC-T8x | F1 | Mike runs the dated rbf on the MiSTer, CPU turbo off |
| 4 | **F3. Part B: design and simulation** | fault core | the faults file and the new faults, written as a design and plan, built in RTL and proved in GHDL | FM-N1, FM-N2, FM-N3, FM-N4, FM-N5, FM-N6, FM-N7, FM-N8, FM-N9, FM-N10, FM-N11, FM-N12, FM-N13, FM-N14, FS-0, PB-1, PB-2 | F1; FS-0 (Mike approves fs) | GHDL testbenches green. No core yet (fs Part B "Timing") |
| 5 | **D2. Fault suite Part A1** | diag | the catalogue, the per-run record, rules T1-T8, the classes, the runner, the report, the simulator's fault models N1-N14, the foreword "Nothing at all?" | M0-05, M0-18, M0-21, M0-22, M0-23, TR-11, TR-15, B-0a, B-0b, B-0c, B-2c, SM-WAIT, FM-N1, FM-N2, FM-N3, FM-N4, FM-N5, FM-N6, FM-N7, FM-N8, FM-N9, FM-N10, FM-N11, FM-N12, FM-N13, FM-N14, FS-0, PA-1, PA-2, PA-3, PA-4, PA-5, PA-6, PA-7, PA-8, PA-9, PA-10, PA-11 | D1 (serial built); FS-0 | no image changes; the images rebuilt byte-identical and redeployed; the first report. Mike reads the foreword's LOOK steps against his own 800 and 800XL |
| 6 | **D3. Phase 0 fix-up** | diag | every red from D2's first report; the deferred minors in code no later plan rewrites (test 1, the suite, the sim, the docs) | P0-7q, M0-06, M0-07, M0-10, M0-11, M0-12, M0-13, M0-14, M0-15, M0-16, M0-17, M0-19, M0-20, M0-24, M0-25, M0-26, M0-30, M0-31, M0-32, M0-35, M0-36, M0-37, M0-38, M0-39, M0-40, M0-41, M0-42, M0-43, M0-44, M0-45, TR-06, TR-13, TR-17, TR-18, FX3, FX5, FX9, SIG | D2 | the cart, the boot disk and the tapes on `_diag`; test 1 on his 800 and 800XL |
| 7 | **D4. Tree phase 1** | diag | the loop for every case; the PIA proved before stage B stores in it; RAM tested every round and proved before any branch into RAM; RAM that forgets (G3); a stop names itself (G1); the life sign; the plain show; the sound steps; the input groups | M0-01, M0-02, M0-03, M0-04, M0-09, M0-28, M0-29, M0-33, TR-01, TR-02, TR-03, TR-04, TR-05, TR-08, TR-10, TR-16, TR-19, TR-21, B-0d, B-3h, B-4a, B-4d, B-5m, B-6b, B-6f, B-6g, B-6k, B-6l, B-7b, B-7f, B-7h, B-8a, B-8e, B-8f, G1, G3, MR-1, RBU-1, RBU-2, RBU-3, RBU-4, T1-1, T1-2, T1-3, T1-4, T1-5, T1-6, T1-7, MORE-CALLS, SM-STICK, FX4, FX5-S, SIM-FETCH | D3 (and D2's models N6, N10, N12, N14) | the 8 Mbit. His 800 and 800XL with everything in loop and speak, and a fresh key goes on. On the MiSTer's current core: PIA out, POKEY out, PIA A1 from 30 s, VCOUNT stuck. The serial log of each |
| 8 | **D5. Phase 1b: the CPU check** | diag | G5 with Mike's steady tone: a registers-only CPU check at the round's start, after the life sign; the CPU variant, so a variant is never called bad | B-1a, G5, MR-2, MR-4, CID-1, SM-65C02 | D4 (G1's stop line, the life sign) | the 8 Mbit: the ticks, the steady tone, then the round, on his 800, 800XL and MiSTer |
| 9 | **D6. Fault suite Part A2** | diag | `tools/mkfaults.py` and the MiSTer checklist | PA-12, PA-13 | D5 (repo order); F3 (the file format); D2 | the `.flt` files and the checklist on `_diag`, for F4 |
| 10 | **F4. Part B build and the MiSTer list** | fault core | the Part B core on Quartus 25.1; Mike runs tier 1 (at most 20) with the latest 8 Mbit | B-0b, B-0c, PB-3, PB-4, FC-T7q | F2 steps 1-7 passed; F3; D6 | Mike's tier 1 list on the MiSTer (screen, words, speaker), with the 130XE configuration and PIA out on an XL/XE |
| 11 | **D7. Tree phase 2** | diag | every 2K chunk read twice by CRC-8 on today's lines | TR-12, B-5d, B-5e, T2-1 | D6 (repo order); D4 | the MiSTer's "OS $E000 bit flaky" code shows `UNSTABLE` (replaces tree phase 2's "with a chip out") |
| 12 | **D8. Tree phase 3** | diag | `treemodel.py`, CRC-16 chains, the 400/800 chip lines with the board rules, the XL/XE rows, the old banks gone | M0-04, TR-14, TR-22, B-0b, B-5d, B-5f, B-5g, B-5h, B-5i, B-5j, B-5k, T3-1, T3-2, T3-3, T3-4, T3-5, T3-6, SM-EPROM, SM-XLPART, SM-OSPATH | D7 | his 800 as it stands; the MiSTer's chip-out codes, for example `OS $D800 PASS`, `OS $E000 UNSTABLE`, `OS $F000 PASS` |
| 13 | **D9. Tree phase 4** | diag | the walk, the findings and their pages, the words and "R T F M", the sockets screen, the pass page, the guide chapter with N0 | TR-04, TR-19, B-0a, B-2a, B-2b, B-3bcd, B-3g, B-4a, B-5c, B-5d, B-5f, B-6b, B-6j, B-7g, B-7i, B-8a, G4, T4-1, T4-2, T4-3, T4-4, T4-5, T4-6, T4-7, T4-8, MC-T | D8 | every finding page and phrase his machines and the MiSTer's fault codes can reach |
| 14 | **D10. N1** | diag | inputs held (H1), the video standard and V1, N0's RESET text | B-6d, B-6k, CID-2, MC-19, SM-PAL | D9 | a stick held: orange, pews; "N T S C" on ANTIC's line; the MiSTer in PAL |
| 15 | **D11. N2** | diag | the deeper chip checks: GTIA without ANTIC, ANTIC, POKEY, the PIA's port A | B-4e, B-6c, B-6f, B-6i, CID-3, SM-ANTIC, SM-DMA, SM-POKEY, SM-GTIA, SM-PORTA | D10 | his good chips pass every deeper check; the MiSTer's GTIA, POKEY and PIA codes |
| 16 | **D12. N3** | diag | SIO and drive 1 (S1), the paddle lines (P1), `tools/siocon.py --drive1`; G2 if Mike agrees | B-6i, B-6m, B-6n, G2, SM-CB2, SM-SIO, SM-POT | D11 | the SIO2PC as drive 1 (his PC software or `siocon.py`); a paddle plugged in: orange, pews |
| 17 | **D13. N4** | diag | XL/XE: the OS ROM off and on, the self-test row, the lights (X7, X8) | B-5l, SM-PORTB | D12 | his 800XL; the MiSTer's 130XE configuration |
| 18 | **D14. N5** | diag | by eye and ear: the bars, the four voices, the ROM by eye | MC-15, MC-16, MC-17 | D13 | by eye and ear on his 800 and 800XL |
| 19 | **D15. N6** | diag | the keys page when the RAM is bad | MC-18 | D14 | the MiSTer's RAM faults, then the keys |
| 20 | **D16. Phase 5: the 16K standalone** | diag | the tree's 16K: the same round and findings on screen, no speech, every wait counted | M0-08, TR-09, T5-1, SM-16K | D15; D9 | the 16K `.car` on the MiSTer (and the 800, if he has a 16K cartridge board) |
| 21 | **D17. P1** | diag | the facts page: the CPU's name, DMA `FAST`, the 130XE's banks (M5), the light pen; the cassette motor | B-1a, B-3i, CID-4, MC-20, MC-22, MC-23, SM-PEN | D16; D5 | the facts page on his 800, 800XL and the MiSTer's 130XE |
| 22 | **D18. The diag's CPU test and chip page** | diag | Mike's opcode test as the menu's last item, with RAM and the stack; the chips identified with RAM | MR-3, CID-5 | D17; `chip-id-section.md` | the cart's and boot disk's menus on his 800 and 800XL |
| 23 | **D19. P2** | diag | the modes page and the players page | MC-24, SM-GTIA | D18 | by eye |
| 24 | **D20. P3** | diag | words on the speaker, one bit: kept or dropped on Mike's word. **Pulled forward and built** in the flow-first plan's Task 12 (2026-12-14; F7: both outputs always; `build.py --nospkwords` keeps POKEY alone) | MC-25 | D19 | Mike listens |
| 25 | **D21. Tree phase 6** | diag | the A0-A10 tables for the XL/XE OS chip | T6-1 | D20 | his 800XL as it stands |
| 26 | **D22. Final review and release prep** | diag | the held whole-branch review (every deferred minor left, the triage list, the flags for Mike); the release notes; local only, never pushed without Mike's word | M0-27, TR-07, TR-20, LS-1, LS-2 | D21; F4 | the release candidate |

### Notes on some plans

- **D1.** Its Task 7 asks Mike the wording call on "TEST 1 PASS" after a
  skip (P0-7q) and tells him Task 2's deviation 2 (P0-7t). Serial is
  checked on the real 800 and 800XL, not the MiSTer (Mike 2).
- **D2** changes tools, the catalogue and the docs only (fs "Order and
  dependencies"). The every-build set joins `tools/allsuites.py`. Serial
  is recorded from the start, since D1 builds it. Models that a phase
  needs and fs doesn't list come with that phase (PA-11, the SM rows).
- **D3** is a phase-0-style fix plan: fs §4 sends every red "to the
  phase 0 ledger at once, as a fix task". It also takes the deferred
  minors in files no later plan rewrites, so they aren't written twice.
- **D4: what "RAM proved before use" means after it.** The dead test
  itself uses no RAM any more: stage A is not run (tree Phase 1, "Not
  run any more"). The only branch into RAM is the hand-over. It goes
  only when, at the press, the PIA check passes there and then, and this
  round's RAM test (G3's read-back included) found bank 1, zero page and
  the stack good. With the PIA dead, see question 2. D4 also revisits
  ruling R1 for an ANTIC whose WSYNC returns at once (M0-09, with D2's
  model N14), and confirms with Mike the more design's calls it builds
  on (MORE-CALLS).
- **D5: the CPU check.** Registers only, straight-line code; the answer
  rides in which code runs. First ANTIC is pointed at a ready-made line
  that says what a stop there means (G1's way), and a steady POKEY tone
  is started, so a CPU that stops in the check is heard as a tone that
  never ends (Mike 3). A wrong answer is its own line and code, and the
  round goes on to the RAM test (every failure a branch). A known variant
  is named, never called bad (CID-1). Its finding page and code join the
  walk in D9.
- **D6 and F4** wait for F3's file format. If F3 is done sooner, D6 can
  move up to any free slot in the diag repo after D3.
- **D7.** Tree phase 2's goal says "Mike can test it with a chip out".
  Mike never pulls chips, so the check uses the MiSTer's flaky-chip codes
  and his machines as they stand (T2-1).
- **D18.** The more design's call 35 ("No undocumented opcodes") is read
  here as the dead test's rule. Mike's opcode test lives in the diag,
  with RAM and the stack, as the menu's last item. The dead test never
  carries it.
- **Chip identification** (MR-4, CID-1 to CID-5) is placed provisionally.
  Its design, `chip-id-section.md`, is being written by another agent and
  was not found. When it lands, each CID row is checked against it.

### Where each design gap and fault model lands

| Item | Lands in |
|---|---|
| G1, a stop names itself | D4 |
| G2, pulses on the SIO COMMAND line | D12, if Mike agrees (question 5) |
| G3, RAM that forgets | D4 |
| G4, M3 for several bits | D9, if Mike agrees (question 6) |
| G5, the CPU check | D5 (Mike asked for it: MR-2) |
| N1 four bits, N2 stuck bit by source, N3 cartridge varying, N6 GTIA not there, N8 sound path, N9 video buffer, N10 warm RAM fault, N11 supply noise, N12 RDY held, N13 empty reads by machine | simulator: D2; core: F3, built in F4 |
| N7 SEROUT dead | simulator: D2 (after D1's serial stream); core: F3, F4 |
| N4 cartridge not seen, N5 PORTB bit 0 low | simulator: documented only, in D2's catalogue and foreword (the sim enters $BFFE directly) until SM-OSPATH in D8; core: F3, F4 |
| N14 ANTIC not there | simulator: D2 ("add now", fs §6 row 9); core: F3 if Mike agrees (question 7) |

## The gaps

Every open gap, one row each: 241 rows. "Repo" is diag, fault core, or
both. A "known gap" is one of fs §4's table. Where a row names two plans,
each does its part. "—" means no dependency beyond the plan's own order.

| ID | Gap | Source | Repo | Plan | Depends on |
|---|---|---|---|---|---|
| P0-5b | Task 5b: on tapes and disks a CRC-8 rides the first CRC32 read where it fits; the XL/XE $E000 half is read twice only in `osids`'s unknown or unstable branch (14.4 s back to about 11 s) | p0 Task 5b; ledger "Resume here" | diag | D1 | — |
| P0-5b-doc | 5b's doc carries: the skip wait is about 6-7 s on hardware, not "4.2 s at most"; cart bank 1 has 476 bytes free, "131 more" is now 154; DEVELOPMENT's test 1 check list gains `rom-8k-steady` and `t1-steady`; the spec's lines :1300 and :1304, the plan's :221 | ledger Task 5 minor (deferred → 5b) | diag | D1 | P0-5b |
| P0-6 | Task 6: the serial console. Every dead-test line as ASCII out of SIO at 9600 (AUDF3 86, 8N1, COMMAND high); `CONSEND`; the sim's `serial:` stream and OVERRUN flag; checks `con-noram`, `con-ram`, `con-bank3` (R4), `con-xl`, `con-nopokey`; the guide's "Logging the dead test on a PC (SIO2PC)" | p0 Task 6; ledger R4, R21; more check 26 | diag | D1 | P0-5b |
| P0-7 | Task 7: build, `allsuites.py` 10 of 10, deploy, Mike's hardware check, ROADMAP and the memory notes | p0 Task 7 | diag | D1 | P0-6 |
| P0-7q | Ask Mike the wording call: after a skip, the words still say "TEST 1 PASS" and "1 ROMS PASS" on a yellow result | ledger Task 5 minor; "Resume here" | diag | D1 (ask); D3 (change it, if he wants) | P0-7 |
| P0-7t | Tell Mike: with no PIA, "pia bad" is now spoken and the round is about 1.3 s longer (Task 2's deviation 2). Whether he was told: not found in the ledger | ledger Task 2 review | diag | D1 | P0-7 |
| M0-01 | Stage A's timing depends on where its CRC32 tables fall in a page (`deadtest.py:252` SELFXL) | ledger Task 1 minor | diag | D4 (closed: stage A stops running) | T1-1 |
| M0-02 | `bit dtop` relies on `dtop`'s first byte having bit 6 set (`frame.asm:199`, `:227`); a guard or a $40 byte | ledger Task 1 minor | diag | D4 | — |
| M0-03 | No `wait-vc200-ram` check (stage A's `FRAMES` first-half run-out, `stagea.asm:120-138`) | ledger Task 1 minor | diag | D4 (closed with stage A) | T1-1 |
| M0-04 | `WAITFR` and `FRAMES` are twins (`romid/chips.asm:15-40`, `stagea.asm:120-138`) | ledger Task 1 minor | diag | D4 (`FRAMES` stops running; its bank leaves in D8) | T1-1 |
| M0-05 | `_spoken` repeats `_said`'s parsing (`deadtest.py:73-112`) | ledger Task 1 minor | diag | D2 (the record's words capture) | PA-2 |
| M0-06 | The guide (about line 241) should say the 8K standalone still stops at its first screen with VCOUNT stuck (R7) | ledger Task 1 minor, R7 | diag | D3 (closed: Task 8, in the guide's VCOUNT paragraph) | — |
| M0-07 | The `ANTIC BAD` screen check by 60 s rests on one look (`deadtest.py:451-453`; widen to 80 s); its comment's looks (`:449-450`) | ledger Task 1 minors | diag | D3 | — |
| M0-08 | R7: the 8K standalone keeps its uncounted waits; the 16K replaces it with counted ones | ledger R7 | diag | D16 | T5-1 |
| M0-09 | Ruling R1 must be revisited for an ANTIC whose WSYNC returns at once: paced waits then take about 45 lines, and the POKEY timer check could blame POKEY | ledger Task 1, "Note for a later phase" | diag | D4 | FM-N14 |
| M0-10 | A stale comment, `src/tape2/main.asm:83` (BURNIN, xlram) | ledger Task 8 minor | diag | D3 | — |
| M0-11 | The `--romtrap` docstring and the more design (line 1483) overclaim: only the VBI NMI and BRK are modelled (`sim.py:118`) | ledger Task 8 minor | diag | D3 | — |
| M0-12 | No `--font` check for `fontpg`'s below-the-screen path (`screen.asm:100-107`) | ledger Task 8 minor | diag | D3 | — |
| M0-13 | The memtest clock check is loose (`deadtest.py:311`); frames lost while printing; CLKVC stale after the allowances | ledger Task 8 minor | diag | D3 | — |
| M0-14 | The cart memtest image fills its bank (31 of 31 pages); checks hard-code bank numbers (SHOWBK 6, carpoke 9, 87/86; also `deadtest.py:390`) | ledger Task 8 minor; triage rom-id Task 7 | diag | D3 (read the numbers from the build's labels) | — |
| M0-15 | An XL with a stuck bit under the OS: the FOUND line still says RAM 48K (`boot.asm`'s size probe) | ledger Task 8 minor | diag | D3 | — |
| M0-16 | DEVELOPMENT.md:274 and the more design's As built (about 1490-1500) give MACHTEST's 12-of-16 rule but not its reach to $F04F | ledger Task 8 minor | diag | D3 | — |
| M0-17 | `deadtest.py:468` cites "d652eba's" $C000 test; check the hash | ledger Task 8 minor | diag | D3 | — |
| M0-18 | `sim.py` `os_out()` (:665) takes PB0 from the latch whatever DDRB is; the sim's $FF also applies to `--xe` with `--ram` under $C000 | ledger Task 8 minor | diag | the first half built in D3 Task 1 (SM-PBPINS); the second D2 (with FM-N13) | FM-N13 |
| M0-19 | The free bytes for banks 1-2 disagree (DEVELOPMENT about line 296: 348/772; the more design: 362/787) | ledger Task 8 minor | diag | D3 | — |
| M0-20 | `c-pia-rs1` and `-rs1h` prove only "no pass" (`deadtest.py:768-773`); add a positive signal | ledger Task 2 minor | diag | D3 | — |
| M0-21 | No check that the round goes on after the select-fault line (`deadtest.py:743-754`) | ledger Task 2 minor | diag | D2 (rule T3, two rounds) | PA-4 |
| M0-22 | No XL/XE register-select checks (MACHTEST's PORTB writes under an A0 fault) | ledger Task 2 minor | diag | D2 (branches 4b and 4c on an 800XL) | PA-1 |
| M0-23 | A missing PIA on a noisy bus could read $04 under the mask by chance; no `--nopia` plus noise check | ledger Task 2 minor | diag | D2 (every probe on a varying bus, branch 2c) | PA-1 |
| M0-24 | The sim's PIA address remap is written twice (`sim.py:481`, `:616`); `--piaaat` alone silently does nothing | ledger Task 2 minor | diag | D3 | — |
| M0-25 | USER-GUIDE:472-473, "results land in the PIA's control registers", is the pin-at-1 case only | ledger Task 2 minor | diag | D3 | — |
| M0-26 | The PIA figure citations (FSM83 Fig 2-2A, 800XL n36, XE FSM Fig 2-1) are not in a sources list | ledger Task 2 minor | diag | D3 | — |
| M0-27 | The phase 0 plan still says `--piars0` and RS0 (the historical brief, left as is) | ledger Task 2 minor | diag | D22 (accepted; confirm) | — |
| M0-28 | The speaker's beep lengths are copied as literals (`show.asm:775-797` against `sk_lnl`, `sk_gpl`) | ledger Task 3 minor | diag | D4 (the sound steps) | T1-5 |
| M0-29 | `static_speaker` walks to `SP_DL` (`deadtest.py:1714`); end it at a label | ledger Task 3 minor | diag | D4 (the plain show replaces `spk_loop`) | T1-5 |
| M0-30 | Citations differ: the guide's "SM section 4.2 / XLFSM section 1" against the design's "SM 4-1 / XLFSM Fig 1-5, 1-7"; the SM has no URL | ledger Task 3 minor | diag | D3 | — |
| M0-31 | The sim's IRQST latch rule over-fires after a 0-count STIMER (`sim.py:705`, `713-718`); the standalone's first doom note is cut to about a frame | ledger Task 3 minor | diag | D3 | — |
| M0-32 | The `spk-goodpokey-turbo*` checks assert only absences | ledger Task 3 minor | diag | D3 | — |
| M0-33 | TIMERX, `ph_t`, `sd_w` and `rid_sh` set IRQEN before STIMER; one note may be cut short | ledger Task 3 minor ("for phase 1 or the final review") | diag | D4 | — |
| M0-34 | `sim.py:1149/1165`: load time with `--turbo` on .cas and .atr; the timer 1 model in cycles. "allsuites at the phase end will cover it" | ledger Task 3 minor | diag | D1 (Task 7's allsuites) | P0-7 |
| M0-35 | Line 0's precedence: SKIPRAM first in the menu and results, BADMASK+8 first in `ramstate` (`common.asm:998-1007`) | ledger Task 4 minor | diag | D3 | — |
| M0-36 | Test 1 at NOT JUDGED: no check proves the chirp or `!COLBK $34`; `tline`'s NJUDGE arm repeats `!MENU` (`common.asm:451-458`); T=TONES does nothing; the CHAR ROM line; a stale row 20 | ledger Task 4 minors | diag | D3 | — |
| M0-37 | USER-GUIDE:829 (coming back from line 9 also gives RAM NOT TESTED); :831-833, the "Run again" bullet | ledger Task 4 minor | diag | D3 | — |
| M0-38 | `tskip` (`common.asm:86-99`) leaves MRUN set: a failed test run again and skipped with X shows PASS (pre-existing) | ledger Task 4 minor | diag | D3 | — |
| M0-39 | 197 bytes of unused romtab in RESULTS; no assert that the P_ numbers match the PIECES order; `t_rom.asm:1024`'s `.endif` has no comment | ledger Task 4b minor | diag | D3 | — |
| M0-40 | 4b's M2: `build_disk` asserts OSID, BASID, ROMHAVE and ROM_REPL equal in `disk-rom.lab` and `disk-results.lab`. Carried into Task 5; done: not found | ledger Task 4b minor | diag | D3 (check, then add) | — |
| M0-41 | An unstable chip hides item 3 for another chip (`tr_flk` sets item 1 only) | ledger Task 5 minor | diag | D3 | — |
| M0-42 | BASIC and the game get no second read when the first finds nothing | ledger Task 5 minor | diag | D3 | — |
| M0-43 | Test gaps: the game's UNSTABLE (no flaky game ROM in `sim.py`); "gone the second time" (`t_rom.asm:223`, `245`); a failed bank, then a skip | ledger Task 5 minor | diag | D3 | — |
| M0-44 | Nothing stops the name numbers reaching RN_UNST ($FE); an assert in `mkromid.py` | ledger Task 5 minor | diag | D3 | — |
| M0-45 | A START tap shorter than one bank look (0.23 s) can be missed; `t1-skip-fire2` and `-startstuck` don't check that the result stays up | ledger Task 5 minor | diag | D3 | — |
| FX3 | The suite's frame waits counted (`vsync`, test 7's, tape2's, the ROM map's `dmaon`; a test that times by frames fails with no frame clock, `NO FRAME CLOCK` where there is a picture): built in D3 Task 8. Left open: `diag-8k-03-input` and `diag-8k-memtest` have no room (`BAREVC`: the old waits; with VCOUNT stuck the input tape stops at its first frame wait, and the memtest's waits run only with a picture, so a VCOUNT short of 124 holds them); test 7's bands with their counted waits on a good machine, on hardware (Mike's D3 list) | design FX3; MiSTer findings, answer 7 | diag | D3 (built: Task 8); the two 8K images: a plan that makes them room | — |
| FX5 | The cartridge's suite runs the dead test's quick chip probes again after its RAM test (`chipchk`, `piachk`; `RAM PASSED  <part> BAD`, the part's code, the final a fault): built in D3 Task 10, and its follow-up (rulings R56-R58): GTIA's probe a random bus can't pass, every failed part named (the menu's line 0 `FAIL`; with the RAM failed too, on the summary and the results page), `chipchk` in a bank of its own (115, the chips' bank: bank 0 has 602 bytes left before its font for FX9). Left open: the RAM formats have no chip check after their RAM test (the guide says so); S skips the RAM test and the probes with it (the final is "not complete", yellow, never the charge) | design FX5; MiSTer findings, Mike's fault run | diag | D3 (built: Task 10); bank 0's room: Task 9 | — |
| FX5-S | The cartridge's suite with POKEY out on a random bus (a real 800's, the fault core's 400/800 and 130XE settings): SKSTAT and KBCODE read keys at random, so S skips the RAM test within a second (no summary, no chip probes) and every pause takes a random key; the probes themselves never pass a random bus (`ho-nopokey-noise-*`, `-xe-*`, POKEY out from just before them: ruling R53). Known gap | ruling R53; design FX5 | diag | D4 (with fs 6g) | B-6g |
| FX4 | Display lists that never end: the frame kernel's row fragments (in ROM at $B600-$B64F, stage A's RAM rows at $07C0-$07D7) have no end of their own, so with VCOUNT stuck ANTIC can run off one into RAM, the font or $D500-$D5FF (a MaxFlash bank switch). Each fragment to end with a jump-and-wait to a blank list in ROM; a static check from every pointer the dead test writes; `wait-vc0-closed`, `wait-vc200-closed`. Not a proved cause: only if open question 6 says the earlier freeze came with no key | design FX4; MiSTer findings A4 | diag | D4 (Task 3) | SIM-FETCH |
| FX9 | The suite's PIA check before its machine line (`piachk` just before `jsr detect`: `FOUND: ? (PIA BAD)`), and test 1's and the bank 4 test's port B switches read before and after (`NOT CHECKED (PIA)`, `NOT CHECKED`): built in D3 Task 9 (rulings R62, R63; test 2 moved to bank 116). Left open: the images with no room keep v0.16's way (`build.py`'s `NOPIA`: `diag-8k-01-ram` and its disk, `-02-rom`, `-03-input`, `-06-video`, `diag-8k-memtest`, the boot disk's RAM8, and the cartridge's long memory test, which a second bank would give room, moving the bank numbers after it); `xebanks` still switches port B unchecked. (Closed by D3 Task 12's fix wave, rulings R65 and R66: a tape's or a disk's RAM summary said `ALL PASSED` with the PIA bad at the boot, or above a bank 4 `NOT CHECKED` row; now `RAM PASSED  PIA BAD`, a fault, and not complete, yellow. Closed by D3 Task 12b, ruling R72: the long memory test (`tape2`: `diag-16k-memtest`, its disks, the boot disk's) ended `ALL PASSED`, green with the charge, under `FOUND: ? (PIA BAD)`, and R cleared the PIA's result; now red from the start, `RAM PASSED  PIA BAD` and the doom, and R keeps it) | design FX9; rulings R62, R63; Task 9's minors | diag | D3 (built: Task 9); the long memory test's bank and the rest: D4 | — |
| FX13 | The suite's low-RAM test keeps its own state in the RAM it tests (`BADMASK+1`, `PTR+1`: `boot.asm:203-205`, `:223`, `:260-263`), so a bit stuck at 0 in all of low RAM hides itself. Reachable only through a wrong hand-over (FX2 closed that) or RAM that fails after it. A static rule when fixed: no state in the range it tests | design FX13 | diag | deferred (no plan yet) | — |
| SIM-FETCH | The simulator has no ANTIC fetches: it draws the display lists the CPU writes but doesn't walk them as bus reads, so a fetch outside ROM and proved RAM, or in $D500-$D5FF, is never seen (FX4's step 3: each frame's list walked as bus reads, a stray fetch reported, one in $D5xx switching the bank). GTIA out is modelled (`--nogtia`, D3 Task 1) | design FX4; the design's doc changes ("the simulator's options") | diag | D4 (Task 3, with FX4) | — |
| SIG | The signals: one file, `src/common/signals.txt`, makes the tone and colour tables, the guide's "Colours" and "The beep code" tables and the checks' expectations, the build stopping when they differ (G11); v0.16's sounds kept as named alternates; then the codes (the marker, fours, GTIA apart from ANTIC), the part colours, `PASS` for `OK`, and the words on the speaker (the experiment). Until it lands the guide's tables are by hand (D3 Task 11: M1-M8, M13) | design "The signal grammar"; Mike's answers 9-17 | diag | D3 (the plan's signal tasks, 13 to 20) | — |
| TR-01 | Stuck SELECT or stick down sends every turn to the tune (`turn.asm:90-94`, `rd_s`): no result is ever shown (Important-class) | triage "Important-class"; tree "Held items" | diag | D4 | B-6l |
| TR-02 | The guide doesn't describe stuck SELECT or stick down (USER-GUIDE :369-370, :73-75) | triage Task 10 | diag | D4 | TR-01 |
| TR-03 | No PIA with good RAM: `sd_ff` (`show.asm:596`) reads bit 1 set on a floating bus and hands over | triage "3 s hold"; tree "Held items" | diag | D4 | B-8e |
| TR-04 | A PIA with bit 4 stuck at 0 strobes CA2 on the port A read | triage "3 s hold"; tree "State and bits" | diag | D4 (bit 4 never cleared again); D9 (I1's guide text) | T1-2 |
| TR-05 | The no-PIA paths rest on a fixed $D3; a real 800's empty bus varies | triage "3 s hold"; tree "Constraints" | diag | D4 | — |
| TR-06 | `boot.asm:376-401`'s extended-RAM probe reads "extended" when $4000 doesn't hold; the tapes' `gameread` and `basread` write over PBSAVE | triage Task B | diag | D3 | — |
| TR-07 | Flags held for Mike: R4 (NOXLREPL), R19 (the dark gap between turns), R21 (the read banks in DEADCODE), R24 (EDB3D369 passes as REV 2 with no RAM). The Warpcopy flag is moot: the 128K is dropped | triage "Flags for Mike" | diag | D22 (or sooner: question 8) | — |
| TR-08 | rom-id Task 4 minors: `go-noram` and `go-hole1` press only START; RED lines lost; a key cuts a word when the RAM failed (guide); NOBIT1 lists $00-$3F only | triage Task 4 | diag | D4 (phase 1's go-on checks replace them) | T1-3 |
| TR-09 | The 8K standalone shows ANY KEY=GO ON but never goes on (`framemac.asm:117-118`) | triage Tasks 4, 10; tree "Held items" | diag | D16 | T5-1 |
| TR-10 | ROM-phase code minors in files phase 1 rewrites: the ROW9 comment (`show.asm` about 2216); `rid_sh`, `rdisp`, C_NONE and PMCOL written twice (`turn.asm`, `show.asm`); the chip-turn set defined twice; no OPTION, stick or keyboard check in a turn; `dtop` not asserted across the display banks | triage Tasks 5, 6, 9 | diag | D4 | T1-1 |
| TR-11 | `_said` reads `build/ridbanks.asm` at check time, so an older image can FAIL spuriously | triage Task 9 | diag | D2 | PA-2 |
| TR-12 | No XL UNSTABLE check (RXGO `rg_un`); no check of an own-region result in a non-key XL region | triage rom-id Task 8 | diag | D7 | B-5e |
| TR-13 | Guide and README wording from rom-id Task 10 (USER-GUIDE :293-295, :312, :315, :347-348, :358-359, :373-376; README :74-78; DEVELOPMENT :812) | triage Task 10 | diag | D3 | — |
| TR-14 | The machine test: a residual false PASS about 6 in 65,536 a round on a translator XL with $C000 partly unsteady (`logic.asm:475-481`); "every wrong guess lands on the XL/XE side" wording | triage "Machine-test fix" | diag | D8 | T3-3 |
| TR-15 | Parallel-suite minors: a worker exception aborts a suite; `--jobs N<5`; the RESULT regex; `disktest`'s flag pair; Ctrl-C leaves children running | triage "Parallel suites" | diag | D2 (the runner) | PA-6 |
| TR-16 | 3 s hold minors: `rid-nopia`'s "no XL/XE line" checks only `!OS $C000`; the guide (about 365-368) on which no-PIA lines are spoken | triage "3 s hold" | diag | D4 | — |
| TR-17 | Test 1 and suite minors from Tasks A, B, D: the stack figure 8, not 9; the sim's low-RAM proxy; the XEGS results-page corner; the eight looks are not a steadiness test; the DMA-off wording; the $4000 $5A need; the 130XE bank-5 sentence and case | triage Tasks A, B, D | diag | D3 | — |
| TR-18 | ROM map cartridge and sim minors (rom-id Tasks 1, 2): `board-mike` pins only never(PASS); `board-home`; D=F and `-`; `--nochip`'s help; `--sockets` takes one chip twice; partial BITS VARY; `rommaptest`'s substring match; the name guard; a stale `pagetab.asm`; `setlms`' torn frame; `map-*` on sim defaults; `--busnoise`'s overlap; the socket table's model-only cell | triage Tasks 1, 2 (rommap) | diag | D3 | — |
| TR-19 | Words and pass minors: key cuts at seams; the seam mutation; the ramp check; the 7.85 kHz comments; the W_* sizes; the DIAGCART_T margin; a key during "dead test pass" shortens the 15 s (Mike's call, question 9); `docshots`' cart shot; thin margins | triage "Added at the break" | diag | D4 (the word player and the pass change; the 15 s moves to the pass page in D9) | T1-2 |
| TR-20 | The release: a version number, README "New in", CHANGELOG, `git rm` the two old 128K files, add the 8 Mbit `.car`, the GitHub About text. Never pushed without Mike's word | roadmap "Then" | diag | D22 | — |
| TR-21 | The timing-tight `rid-held-*` and `rid-select` checks: the tree build re-measures each window and replaces them | triage Task 9; tree "Held items" | diag | D4 | T1-3 |
| TR-22 | ROM-phase tool minors in files phase 3 rewrites: `mkrread` and `mkromid --check` in no suite; R8GO's hand-counted branches (`logic.asm:44-79`); `build.py:574-576`'s duplicate rows; `build.py:520`, `:543` StopIteration; `build.py:386`'s RXCMP rewrite; `--all-roms`' KeyError | triage Tasks 7, 8, 9 | diag | D8 | T3-2 |
| B-0a | Nothing at power-on: N0's steps (the power light, the door, the cartridge, the cable, then 5 V); silent on purpose (rule T4). N0 in the guide: not found | fs §2 step 0; tree "The guide's sections" | diag | D2 (the foreword); D9 (N0 in the chapter) | PA-8 |
| B-0b | The OS can't reach the cartridge: N0's steps 6-8; an XL/XE stays reddish-brown | fs §2 step 0; tree "What the cartridge needs to start" | both | D2 (foreword); D8 (SM-OSPATH); F4 (the core: silent, N5) | FM-N5 |
| B-0c | The cartridge isn't seen: the OS's own screen comes up as if healthy | fs §2 step 0 | both | D2 (foreword); F4 (the core, N4) | FM-N4 |
| B-0d | The CPU stops mid-round: the ticks first, then the stop line; "ticks and then nothing" in N0 | fs §2 step 0 | diag | D4 | G1, B-7h, FM-N12 |
| B-1a | The CPU's name (`CPU 6502` or `CPU 65C02 OR LATER`), never a fault | fs §2 step 1; more check 20 | diag | D17 (the row); D5 (the variant logic, CID-1) | CID-1, SM-65C02 |
| B-2a | The cartridge reads steady and wrong: C1, `CARTRIDGE  NOT READ RIGHT` | fs §2 step 2; more check 5 | diag | D9 | FM-N2 |
| B-2b | The cartridge reads unsteady: C2 first, every other line still shown, no PASS page | fs §2 step 2; more check 5 | diag | D9 | FM-N3 |
| B-2c | An empty bus is never taken for a chip (built); add the XE's varying bus on an XL/XE | fs §2 step 2 | diag | D2 | FM-N13 |
| B-3bcd | The RAM findings on their pages: M4 (3b), M2 (3c), M1 (3d). The rows are built | fs §2 step 3 | diag | D9 | T4-1 |
| B-3g | The same bits bad in every bank: M3, one cause, not three | fs §2 step 3 | diag | D9 | G4, FM-N1 |
| B-3h | The RAM tested every round; each round's rows are that round's. Known gap: stage B runs once, at power-on | fs §2 step 3, §4; tree "A round" (call 1) | diag | D4 | FM-N10 |
| B-3i | The 130XE's extra banks: M5 on the facts page | fs §2 step 3; more check 21 | diag | D17 | — |
| B-4a | The PIA doesn't hold: every line spoken and a fresh press goes on (phase 1); I1 (phase 4). Known gap | fs §2 "the store", §4 | diag | D4; D9 (I1) | T1-2 |
| B-4d | A1 broken from power-on: the PIA named before stage B stores in it, no RAM row blamed. R17: the select check first, no results in a PIA that fails it, no stick read with it bad; a check that the round goes on. Known gap | fs §2 "the store", §4; ledger R17; more "Phases 1 to 4" row 1 | diag | D4 | — |
| B-4e | A port A pin doesn't follow: I2 | fs §2 "the store"; more check 11 | diag | D11 | SM-PORTA |
| B-5c | A mixed set: finding W1 | fs §2 step 4 | diag | D9 | — |
| B-5d | A chip out: the new words, `UNSTABLE` or `EMPTY` | fs §2 step 4 | diag | D7; D8; D9 | — |
| B-5e | The whole 2K read twice, page by page (CRC-8) | fs §2 step 4; tree Phase 2 | diag | D7 | — |
| B-5f | An unknown chip or a stuck bit: findings R9, X2, X5 | fs §2 step 4 | diag | D8; D9 | — |
| B-5g | A neighbour's fault changes no other chip's line, letter for letter. Known gap: `OS $F000` said `WRONG SET` with the $E000 chip out; D3's FX11 (built, D3 Task 6) says `WRONG SET` only when the other socket reads as another Atari set's chip, so it now says `PASS`. The rest of the rule (RB1-RB5) stays D8's | fs §2 step 4, §4; more "The ROM chips are branches too" | diag | D8 | T3-3 |
| B-5h | A chip in the wrong socket: the 14 placements that can start | fs §2 step 4; tree "The board: 400/800" | diag | D8 | SM-EPROM |
| B-5i | Half of a chip bad: `HALF OF IT BAD`, R8, X4 | fs §2 step 4 | diag | D8 | — |
| B-5j | An address line at the OS chip: X1, `ADDRESS LINE A12` | fs §2 step 4 | diag | D8 | — |
| B-5k | The XL/XE's low 8K gone: X3 | fs §2 step 4 | diag | D8 | SM-XLPART |
| B-5l | The OS ROM doesn't switch; the self-test ROM doesn't come in: X7, X8 | fs §2 step 4; more check 14 | diag | D13 | SM-PORTB |
| B-5m | With RAM, the ROM rows by CRC32 in RAM: retired (Mike's rule 9). Known gap. D3's FX7 (built, D3 Task 4) gives those rows a CRC-8 second pass (`UNSTABLE` with RAM); it lives one phase, retired with them in D4 | fs §2 step 4, §4; more "What Mike has decided" 9; design FX7 | diag | D4 | T1-1 |
| B-6b | ANTIC gives no frame or line clock: the plain show and tones (phase 1); A1 (phase 4) | fs §2 step 5 | diag | D4; D9 | FM-N14 |
| B-6c | ANTIC deeper: `BAD: NMI STATUS`, `BAD: DMA`; A2 | fs §2 step 5; more check 9 | diag | D11 | SM-ANTIC |
| B-6d | ANTIC and GTIA of different standards: V1, not `GTIA BAD`. Known gap | fs §2 step 5, §4; more check 7 | diag | D10 | SM-PAL |
| B-6f | GTIA not there: the words and serial carry it; START and fire are out, the keyboard goes on (phase 1); deeper (N2) | fs §2 step 5; more check 8 | diag | D4; D11 | FM-N6 |
| B-6g | POKEY out with no RAM: the ROM and chip lines still come, on the plain show. Known gap | fs §2 step 5, §4; guide "With POKEY out" | diag | D4 | T1-5 |
| B-6i | POKEY deeper: `BAD: TIMER 4`, `BAD: RANDOM BIT 3`, `BAD: SERIAL OUT` | fs §2 step 5; more check 10 | diag | D11; D12 | FM-N7, SM-POKEY |
| B-6j | All four chips read bad: Z1, start with the supply | fs §2 step 5 | diag | D9 | — |
| B-6k | A key, START or fire held: the groups (phase 1); `INPUT HELD:`, orange, pews, H1 (N1) | fs §2 step 5; more check 6 | diag | D4; D10 | — |
| B-6l | SELECT or stick down held with no RAM: every line still shows. Known gap | fs §2 step 5, §4 | diag | D4 | SM-STICK |
| B-6m | SIO's data-in held low; drive 1: S1 | fs §2 step 5; more check 12 | diag | D12 | SM-SIO |
| B-6n | A paddle line not open: P1, friendly | fs §2 step 5; more check 13 | diag | D12 | SM-POT |
| B-7b | The words with no PIA for their place | fs §2 step 6 | diag | D4 | T1-2 |
| B-7e | The serial console: the stream equals the screen lines, no overrun, nothing sent with POKEY out | fs §2 step 6 | diag | D1 | P0-6 |
| B-7f | The plain show for every line when POKEY's timer or ANTIC's clock is out | fs §2 step 6 | diag | D4 | T1-4 |
| B-7g | The finding: its page, its phrase and "R T F M", its beep code | fs §2 step 6 | diag | D9 | T4-1 |
| B-7h | The life sign: three ticks before the round's first WSYNC | fs §2 step 6; more check 4 | diag | D4 | — |
| B-7i | `NOT TESTED: <chip> BAD`, never `BAD` for a neighbour's fault | fs §2 step 6 | diag | D9 | — |
| B-8a | A pass goes on only by a fresh press (no 15 s hand-over); the 15 s moves to the pass page | fs §2 step 7; tree "A round" | diag | D4; D9 | T1-3 |
| B-8e | The PIA dead: a fresh press goes on, and with no press it never does. Known gap | fs §2 step 7, §4 | diag | D4 | RBU-3 |
| B-8f | The press's chip is probed; stick left or right is the last resort | fs §2 step 7; more calls 9, 10 | diag | D4 | T1-3 |
| G1 | A stop names itself: before a step that can't have a limit, ANTIC shows a ready-made ROM line (`STOPPED AT ANTIC'S WSYNC  RTFM A1`) and serial sends it; two register writes | fs §4 "Design gaps proposed" | diag | D4 | FM-N12, P0-6 |
| G2 | A last output on the PIA: the RAM code and the finding's code as slow pulses on CB2 (SIO COMMAND), seen by `siocon.py` on a status pin. Inferred, not measured | fs §4 | diag | D12, if Mike agrees | B-6m, SM-CB2 |
| G3 | RAM that forgets: from the second round, the RAM test first reads back what its last pass left; `RAM FORGETS: BANK n`, apart from `BAD` | fs §4 | diag | D4 | B-3h |
| G4 | M3 for the same bits, one or more, in every bank | fs §4 | diag | D9, if Mike agrees | FM-N1 |
| G5 | A registers-only CPU check at the round's start (flags, add and subtract both ways, shifts, each branch both ways, the index modes against a ROM table), with its own code on every output | fs §4 | diag | D5 | G1, MR-2 |
| MR-1 | RAM is validated before any branch that uses RAM | Mike 3 | diag | D4 | RBU-1, RBU-2, RBU-3, RBU-4 |
| RBU-1 | `sbdone` branches into stage A (code copied into RAM) on DDRA, DDRB and S read back from the PIA, before any PIA check | `src/deadtest/main.asm` `sbdone` (lines 95-129); fs §1 step 3 | diag | D4 (stage A not run; the PIA checked first) | B-4d |
| RBU-2 | The hand-over (`RAMOK`, `framemac.asm:160`) trusts RAM results from the power-on test, read from a PIA not checked at the press | fs §1 step 6; tree "Going on" | diag | D4 (this round's RAM test, and the PIA check at the press) | B-3h, B-8e |
| RBU-3 | With the PIA dead, tree call 14 hands over with no RAM check at all. That conflicts with MR-1 (question 2) | tree "Going on", "Calls I made" 14; Mike 3 | diag | D4 (on Mike's word) | MR-1 |
| RBU-4 | After S, the suite's font copy goes to RAM no test passed (`screen.asm:100-107`) | ledger Task 8 minor | diag | D4 | — |
| MR-2 | A no-RAM CPU check with a steady tone ("set sound and just let it play steady tone") | Mike 3 | diag | D5 | G5 |
| MR-3 | A CPU opcode test as the diag menu's last item (documented opcodes, decimal mode, undocumented opcodes, "if that adds any value"). The menu's last line today is 9, the memory test (`src/system/tlist.asm`; guide "Every test, and where to find it"). "opcode", "65C02", "6510", "undocumented" in `src/` and the guide: not found | Mike 3 | diag | D18 | CID-5 |
| MR-4 | Chip identification: "a reasonable list of chips that may have carried the tests this far" (CPU variants first: "6510, 85xx ... or just 6502 variants"). Its design, `chip-id-section.md`: not found | Mike 3; this roadmap's brief | diag | D5 (the CPU); the parts are CID-1 to CID-5 | — |
| CID-1 | The CPU variant, with no RAM, decided inside the CPU check, so a variant is never called bad (rule T5) | MR-4; more call 35 | diag | D5 | SM-65C02 |
| CID-2 | ANTIC's and GTIA's standard (NTSC, PAL) named on their lines | MR-4; more check 7 | diag | D10 | SM-PAL |
| CID-3 | Other chip variants the deeper probes can tell (provisional) | MR-4 | diag | D11 | — |
| CID-4 | The facts page lists what was identified, in a round that passed | MR-4; more checks 20-22 | diag | D17 | CID-1 |
| CID-5 | Chip identification with RAM and the stack, in the diag, beside the opcode test | MR-4 | diag | D18 | MR-3 |
| T1-1 | One loop for every case: the RAM screen, today's ROM lines, the four chip lines, round after round; a good machine loops until a fresh press; stage A not run | tree Phase 1 | diag | D4 | — |
| T1-2 | No flow state in the PIA: the node page in the V and D flags; the hold's line worked out again; the key bits gone; the word player touches neither flag (a static check) | tree "State and bits" | diag | D4 | — |
| T1-3 | Fresh presses: three groups, each fresh by itself; a press counts only if its chip passes a short probe at that moment; SELECT restarts the round on a fresh press; OPTION's screen-off on a fresh press | tree "Going on"; more "The keys", calls 8, 9, 32 | diag | D4 | — |
| T1-4 | `probe.asm` in every bank (`P_FRAME`, `P_LINE`, `P_TIMER`, `P_POKEY`, `P_GTIA`); the kernel show checks the timer once a frame and drops to the plain show | more "Phases 1 to 4" row 1; calls 4, 5 | diag | D4 | — |
| T1-5 | The sound steps for the RAM code: the words, then tones, then the speaker; phase 0c's own loop goes | more "Phases 1 to 4" row 1 | diag | D4 | — |
| T1-6 | PACTL and PBCTL written only with bits 5, 4 and 3 set; S, DDRA, DDRB and the two bit 0s as the RAM test left them at every line's end (rule T7) | tree Phase 1 checks; fs §5 T7 | diag | D4 | — |
| T1-7 | R14: a select line broken from power-on misreads the sticks as held; re-probe the PIA before reading the sticks, with a check | ledger R14 | diag | D4 | B-4d |
| T2-1 | Tree phase 2's hardware step says "Mike can test it with a chip out". Mike never pulls chips: use the MiSTer's flaky-chip codes and his machines as they stand | tree Phase 2 "Goal"; Mike's standing rules | diag | D7 | — |
| T3-1 | `tools/treemodel.py`: the state rules in Python before any assembly; it settles the second set of chains. Not found today | tree Phase 3 | diag | D8 | — |
| T3-2 | The CRC-16 chains (`mkrread.py`, 11 bytes a ROM byte) and tables (`mkromid.py`); `crc16` shared with `build.py` | tree Phase 3 | diag | D8 | T3-1 |
| T3-3 | The 400/800's three chip lines with the board rules; RB1-RB5 by default (the open hardware question needs no reading) | tree "The board: 400/800"; more "The ROM chips are branches too", "Open hardware question" | diag | D8 | T3-1 |
| T3-4 | The XL/XE rows: each chunk's CRC-16 from a fixed start with its own table; a 1200XL image's halves as two chips (U12, U13) | more "Where this changes the tree design" | diag | D8 | T3-2 |
| T3-5 | The old CRC-8 chains and stage A's banks (`stagea.asm`, `ramcode.asm`, `chips.asm`, `romcrc8.asm`) leave the 8 Mbit; `romcrc8`'s dead bytes go | tree Phase 3; tree "Held items" | diag | D8 | T1-1 |
| T3-6 | The bank budget read again from `build/ridbanks.asm`; the cut order if banks run short | more "The bank budget (8 Mbit)" | diag | D8 | T3-1 |
| T4-1 | `tree.txt`, `tools/mktree.py` (it stops on a finding with no section, a section out of level order, a banned word, a citation not in the sources), `walk.asm`, `page.asm`. `mktree.py`: not found today | tree Phase 4 | diag | D9 | — |
| T4-2 | The findings' pages ending `RTFM` and the code, dark blue; the pass page green, 15 s, "dead test pass, press a key" | tree "How a finding is shown"; tree Phase 4 | diag | D9 | — |
| T4-3 | The sockets screen, one for every machine, by the labels printed on the board | tree "The sockets screen" | diag | D9 | — |
| T4-4 | The tree's 18 new words and "R T F M" (`mkwords.py`). The more design's 7 words come with D10-D13 | tree Phase 4; more "The words" | diag | D9 | — |
| T4-5 | The guide chapter "What the dead test found": N0, the 27 sections (more's 10 as each phase lands), "When a chip is bad", "The beep codes", the sources list | tree "The guide's sections"; more "New guide sections" | diag | D9 | PA-8 |
| T4-6 | More's phase 4: the spine with rows 0 (twice) and the fixed 2; "What each check needs" as a build check (rule B1) | more "Phases 1 to 4" row 4 | diag | D9 | — |
| T4-7 | N0's details marked † checked against the service manual before the text is final | tree "The guide's sections" | diag | D9 | — |
| T4-8 | The 600XL's and 1200XL's board labels, from the manuals' page images | more "The new checks" (board labels); "What is left to the builder" | diag | D9 | — |
| T5-1 | The 16K standalone: the same round and findings on screen, no speech; the looped CRC-8 reader; the full 2K twice; the 16K `.car` and `.rom`; the three fixes first, the rest as it fits | tree Phase 5; more "The 16K standalone" | diag | D16 | SM-16K |
| T6-1 | The A0-A10 tables on the XL/XE OS chip | tree Phase 6; more "Phases P1 to P3" | diag | D21 | — |
| MC-15 | Grey and colour bars on the pages (B1) | more check 15 | diag | D14 | — |
| MC-16 | The four voices, by ear (B2) | more check 16 | diag | D14 | — |
| MC-17 | The OS font and the ROM as a picture (B3) | more check 17 | diag | D14 | — |
| MC-18 | The keys page when the RAM is bad (B4) | more check 18 | diag | D15 | — |
| MC-19 | The RESET key in N0's text (on a 400/800, RESET is an NMI through the ROM's vector) | more check 19; ledger (Task 8, "Hardware limit to document") | diag | D10 | — |
| MC-20 | DMA cycles (`FAST`) on the facts page; the CPU's name is B-1a | more check 20 | diag | D17 | SM-DMA |
| MC-22 | The light pen | more check 22 | diag | D17 | SM-PEN |
| MC-23 | The cassette motor, on 1 s in a round that passed | more check 23; more "Mike's answers" 5 | diag | D17 | SM-CB2 |
| MC-24 | Modes, scrolling, artifacts; players by DMA (B5, B6) | more check 24 | diag | D19 | SM-GTIA |
| MC-25 | Words on the speaker, one bit (an experiment; Mike keeps or drops it): built, the flow-first plan's Task 12 | more check 25 | diag | D20 | — |
| MC-T | The round's three time limits as build checks: the finding within 85 s, a round with a finding under 95 s, a passed round under 2 minutes | more "The time budget" | diag | D9 (then each later plan) | — |
| MORE-CALLS | The more design's calls still for Mike to check (all but 8, 10, 19, 20, 23, 24): each plan confirms the calls it builds on, D4 first | more "Calls I made (Mike to check)" | diag | D4 (and each later plan) | — |
| SM-STICK | A stick direction or trigger held from before power-on; TRIG1-3 and stick 2 (today the sim's PORTA returns ORA with DDRA $FF) | more "Models `sim.py` lacks"; triage Task 6 | diag | D4 | — |
| SM-WAIT | A wait that never ends, reported with where and for how long (rule B4) | more "Models `sim.py` lacks" | diag | D2 | — |
| SM-65C02 | A 65C02 (the decimal flags) | more "Models `sim.py` lacks" | diag | D5 | — |
| SM-PAL | GTIA's PAL flag apart from ANTIC's frame | more "Models `sim.py` lacks" | diag | D10 | — |
| SM-ANTIC | NMIST and NMIRES; a HALT that does nothing; an ANTIC address line stuck | more "Models `sim.py` lacks" | diag | D11 | — |
| SM-DMA | ANTIC's DMA stealing cycles. Today there is no DMA model, so the sim's skip wait is shorter than the 6-7 s on hardware | more "Models `sim.py` lacks"; ledger Task 5 and Task 8 minors | diag | D11 | — |
| SM-POKEY | One POKEY timer dead; one RANDOM bit stuck; SKCTL 0 giving $FF (`--pokeyt4dead` exists for timer 4) | more "Models `sim.py` lacks" | diag | D11 | — |
| SM-GTIA | CONSOL as a port (bits written 1 read 0); player to player and player to playfield collisions from the pixels drawn; players by DMA | more "Models `sim.py` lacks" | diag | D11 (players: D19) | — |
| SM-PORTA | A port A pin stuck; port A reads its pins and port B its latch | more "Models `sim.py` lacks" | diag | D11 | — |
| SM-CB2 | CB2 as the SIO command line and CA2 as the motor, logged | more "Models `sim.py` lacks" | diag | D12 | — |
| SM-SIO | SIO at POKEY's level: SKSTAT bit 4, SERIN, IRQST bits 3-5 with their timing; the data-in line held low; a drive that answers, one that NAKs, one that is silent | more "Models `sim.py` lacks" | diag | D12 | P0-6 |
| SM-POT | POT0-7 with a paddle plugged in; POTGO's scan time | more "Models `sim.py` lacks" | diag | D12 | — |
| SM-PORTB | An XL/XE with the OS ROM out by PB0 (RAM or nothing under it); PORTB driven only where DDRB says (built: SM-PBPINS); bit 0 or 7 stuck later in the run | more "Models `sim.py` lacks"; fs "New fault models" | diag | D13 | M0-18 |
| SM-PBPINS | Port B's pins by DDRB on an XL/XE: the latch's bit where DDRB's is 1, else 1 (`pia.vhdl:420-427` in the core), into the OS, BASIC, self-test, 130XE bank and XEGS game switches and the PORTB read; a real 6520's reset (latch and DDRB 0) not modelled, the core's $FF is | the D3 plan's call P9; ledger Task 8 minor (M0-18) | diag | built in D3 Task 1 (`sim.py` `pins()`) | — |
| SM-PEN | PENH and PENV | more "Models `sim.py` lacks" | diag | D17 | — |
| SM-EPROM | An EPROM-style chip that answers wherever its socket is selected | tree "Simulator: the models" | diag | D8 | — |
| SM-XLPART | Part of an XL/XE OS chip not answering | tree "Simulator: the models"; fs "New fault models" | diag | D8 | — |
| SM-OSPATH | The sim runs the OS's own power-on path to the cartridge (today it enters $BFFE), so "the 20 placements that cannot start", N4 and N5 can be run | tree "Simulator: the checks"; fs §2 branch 0b | diag | D8 | — |
| SM-16K | A 16K standard cartridge at $8000-$BFFF | tree "Simulator: the models" | diag | D16 | — |
| FM-N1 | Four bits at once (16Kx4, 64Kx4): `--stuck` takes a mask | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N2 | A stuck bit by read source (cartridge, OS, all) | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N3 | A cartridge line open, or a byte varying | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N4 | The cartridge not seen (TRIG3 reads 0): documented only in the sim; the core's TRIG3 bit 0 reads 0 | fs "New fault models" | both | D2 (documented row); F3 (core) | — |
| FM-N5 | PORTB bit 0 held low: documented only in the sim; the core's MMU sees PB0 = 0 | fs "New fault models" | both | D2 (documented row); F3 (core) | — |
| FM-N6 | GTIA not there: every register empty, no picture, no speaker | fs "New fault models" | both | simulator: built in D3 Task 1 (`--nogtia`; its picture still drawn); F3 (core) | — |
| FM-N7 | SEROUT dead (the serial text lost) | fs "New fault models" | both | D2 (sim); F3 (core) | P0-6 |
| FM-N8 | The XL/XE sound path dead (an output switch) | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N9 | The video buffer dead (an output switch) | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N10 | A RAM fault that starts warm: `--flaky` with a start time | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N11 | Supply noise: rare random flips on every read | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N12 | RDY held after a WSYNC write (the CPU stops) | fs "New fault models" | both | D2 (sim); F3 (core) | — |
| FM-N13 | Empty reads by machine: an XL's bus $FF, an XE's varying (`--nopia` gave $D3 on an XL) | fs "New fault models"; `.superpowers/sdd/2026-11-28-fault-suite/pia-out-xlxe.md` | both | simulator: built in D3 Task 1 (`--nopia`, `--nopokey`, `--nogtia`: a 400/800's `--emptyread`, an XL/XE's $FF, a 130XE's random); F3 (core) | — |
| FM-N14 | ANTIC not there: WSYNC returns at once, no DMA, no NMI, VCOUNT empty ("add now") | fs "New fault models"; fs §6 row 9 | both | D2 (sim); F3 (core, if Mike agrees: question 7) | — |
| FS-0 | Mike approves the fault-suite design (commit 44b5e86, "draft for Mike's approval") | `git log`; fs | diag | D2 (a gate; F3 waits on it too) | — |
| PA-1 | The catalogue: keyed by the 65 branches; each row has today's and the planned expectation with its phase, the machines, the sim options, the core fields, the outputs it takes away, and whether the dead test can see it. A catalogue file: not found today | fs Goals 1, 2; §2; §6 rows 6, 7 | diag | D2 | FS-0 |
| PA-2 | One record per run: the screen text and row colours, the words (phrase IDs and tone codes from POKEY), the speaker's beep codes (CONSOL), the serial lines | fs Goal 5 | diag | D2 | P0-6 |
| PA-3 | Output availability: each fault's lost outputs; the working outputs of a combination; "expected silent" | fs Goal 6 | diag | D2 | PA-1 |
| PA-4 | Rules T1-T8 as code, with the deadlines per output | fs §5; "Left to the builder" | diag | D2 | PA-2 |
| PA-5 | The four classes: green, known gap (phase n), red, design gap; a red goes to D3 at once | fs §4 | diag | D2 | PA-4 |
| PA-6 | The runner: the every-build set (one driver per built branch, one round, about 45 runs, about 5 min, beside `allsuites.py`); the full proof (Sets A1-A4, B, C and the singles: about 400 runs, two rounds, about 30 min on all the cores); fixed seeds | fs Goals 3, 8; §3 | diag | D2 | PA-1 |
| PA-7 | The report: the 65 branch rows in the elimination order, with drivers, class and the difference from the last run; then the combinations by set; the outputs used; the rule results | fs Goal 7; §6 row 7 | diag | D2 | PA-5 |
| PA-8 | The foreword: the guide's dead test section opens with "Nothing at all?" (N0). LOOK steps first, the chip table after them (its "No" rows kept), then what only one output can tell; the citations in "Where to read more" and the sources list | fs Goal 10; "The chips that can come out"; §6 row 11 | diag | D2 | FC-T8x (its PIA row) |
| PA-9 | Every rule and model shown failing on a broken build or model | fs "Non-goals and anti-goals" | diag | D2 | — |
| PA-10 | Images and machines: the 8 Mbit (everything); the standalone (singles; its rows are step 3's until phase 5); a 400/800 rev B NTSC, an 800XL, a 130XE, a 600XL; PAL, the XEGS and the 1200XL for their own faults | fs "Images and machines"; §6 row 13 | diag | D2 | — |
| PA-11 | The more design's missing models listed as "model comes with phase n", so their branches show as known gaps | fs "New fault models" | diag | D2 | — |
| PA-12 | `tools/mkfaults.py`: one `<scenario>.flt` per core-capable scenario, from the catalogue. Not found today | fs Part B | diag | D6 | PB-1 |
| PA-13 | The MiSTer checklist: tier 1 (at most 20: one driver per built branch the core can make, Set C, the silent 0b and 0c; always the 130XE configuration and PIA out on an XL/XE), tier 2; per-witness expectations; three outputs (serial only on the real 800 and 800XL) | fs Goal 9; §6 row 12; Mike 2 | diag | D6 | PA-1 |
| PB-1 | The faults file: a remembered "Load faults" entry (the `FC` kind), reloaded at every core start, visible when active; empty or missing means no faults; versioned, with a magic number, so a wrong file is refused | fs Part B | fault core | F3 | FS-0 |
| PB-2 | The new faults in the core as independent fields: N1-N3, N5-N13 and N4 (N14: question 7); registers and logic only (block RAM 553 of 553, fcl FR4); no new menu options; the HPS paths stay raw | fs Part B | fault core | F3 | PB-1 |
| PB-3 | The Part B build on Quartus 25.1 from clean copies with `pll_q25.qip` (fcl FR14); timing as FR15 and FR16 | fs Part B | fault core | F4 | FC-T8, PB-2 |
| PB-4 | The MiSTer list run with the latest 8 Mbit; each disagreement a question for the manuals (fcd 11.4) | fs "Order and dependencies" | fault core | F4 | PB-3, PA-12, PA-13 |
| FC-T7 | Task 7 step 6: fcd sections 10, 5.1, 5.2, 5.3, 6, 12 and 14.4 as built; step 7's commit | fcp Task 7 | fault core | F1 | — |
| FC-T7b | The 25.1 build notes: `pll_q25.qip` copied from `pll_q17.qip` in the build copy only (fcd 12 forbids `sys/` edits); the rewritten qsf has no final newline; FR14-FR16 | fcl Task 7 | fault core | F1 | — |
| FC-T7c | The doc carries from Tasks 3, 4 and 6: the Axlon bank-2 note; fcd 5.2's 3 bits and 39 lines; the plan's `fault_ok` rule (decision 5, Task 4's interface); "from the cold reset" on an XL/XE; `fault_config.vhd:43`'s wording; fcp Task 8 step 3's 10 s wait; fcd 6's widest value; fcp :522; the fcd 6 and 9 snippets | fcl Tasks 3, 4, 6 | fault core | F1 | — |
| FC-T7m | Test and tool minors: `run.py` shows only the last 20 lines; the bank 0 offset literal; CART_OFFSET's upper bits; `check_static`'s exact anchors and USES; ANTIC reads and PORTB bit 5 untested; old patch labels; PAGE6's `hdP6`; `menu_mask_order`'s AttributeError; Task 0's doc minors | fcl Tasks 0-6 | fault core | F1 | — |
| FC-T7q | LAST_QUARTUS_VERSION is 17.0.2 while the builds run on 25.1; a release build may be redone on 17.0.2 (FR14's cost) | fcl FR14 | fault core | F4 (decide before a release build) | — |
| FC-T8 | Task 8: Mike's hardware steps 1-12; the coordinator's fcd 11.5 Results | fcp Task 8 | fault core | F2 | FC-T7c |
| FC-T8x | Added to Task 8: "PIA out" in XL/XE mode. Does the OS go on to the cartridge? It settles the foreword's PIA row | fs "The chips that can come out"; Goal 9 | fault core | F2 | — |
| LS-1 | A system burn-in beyond memory: the same checks for hours (step 10); drivers N10 and `--piaaat`; branch 3h extended to many rounds. Not designed | fs §7; Mike 1 | diag | D22 (ask whether to design it next) | — |
| LS-2 | The roadmap's "Later": loopback dongles, idle stuck-bit checks, XE and U1MB extended banks, more video screens, Mike's own voice recordings. Not designed | roadmap "Later (Mike's ideas)" | diag | D22 (ask) | — |

## Questions for Mike

1. **The fault-suite design** (commit 44b5e86) is a draft for your
   approval. D2, F3 and every later use of the suite wait on it. Approve
   it, with G1 and G3 added to phase 1?
2. **Your new RAM rule and a dead PIA.** The tree design's call 14 hands
   over with a dead PIA and no RAM check at all. Proposal: at the press,
   re-run the zero page, stack and bank 1 part of the RAM test, with its
   verdict in which code runs (not in the PIA), and hand over only on a
   pass. Yes?
3. **The CPU check:** before the RAM test, right after the life sign (the
   design's place and the elimination order), with a failure still going
   on to the RAM test? And the steady tone on POKEY, which keeps sounding
   if the CPU stops?
4. **CPU variants:** which should the dead test name, and which the
   diag's opcode test (NMOS 6502, the 6502C, a 65C02, a 65816)? A 6510
   or 8500 has a different pinout: can it be in an Atari at all? In the
   diag, is an undocumented opcode that answers differently a fault, or
   only a fact? (`chip-id-section.md` may answer this.)
5. **G2** (pulses on the SIO COMMAND line when GTIA and POKEY are both
   out): build it in N3, or drop it? It is inferred, not measured. Does
   your SIO2PC adapter show COMMAND on a status pin?
6. **G4** (the same bits bad in every bank, one or more, as one cause):
   add it to phase 4?
7. **N14 in the fault core:** fs's model table gives "ANTIC not there" a
   core column, but Part B's list of new faults leaves it out. Add it?
8. **When:** the final review and the v0.16 release after phase 0 and
   D3, or after the tree as the ROADMAP says? And the held flags (R4,
   R19, R21, R24): tell you now or then?
9. **The 15 s pass:** a key during the spoken "dead test pass" shortens
   it to about 13.7 s. Reword the guide, or make up the time?

## Not found, and what disagrees

Not found:
- `chip-id-section.md`, anywhere in the author's files. The CID rows are
  provisional.
- N0, or "Nothing at all?", in `docs/USER-GUIDE.md`.
- `tools/mkfaults.py`, `tools/siocon.py`, `tools/treemodel.py`,
  `tools/mktree.py`, and a scenario catalogue.
- A CPU check in `src/deadtest/` (fs §1 says the same). "opcode",
  "65C02", "6510" and "undocumented" in `src/` and the guide.
- A plan for the fault suite's Part A or Part B, in either repo.
- Whether Mike was told Task 2's deviation 2 (P0-7t), and whether 4b's
  M2 was done (M0-40).

Disagreements:
- fs Part B lists its new faults as "N1-N3 and N5-N13 ..., with N4", but
  its model table gives N14 a core column (question 7).
- The ledger's "Resume here" puts the final review right after Task 7;
  the ROADMAP puts it after the tree's phases 1-4 (question 8).
- Tree phase 2's goal says "Mike can test it with a chip out"; Mike never
  pulls chips (T2-1).
- Tree call 14 (no RAM look with a dead PIA) against Mike's new RAM rule
  (RBU-3, question 2).
- More call 35 says "No undocumented opcodes"; Mike's opcode test is for
  the diag menu. Read here as: none in the dead test (D18).
- The ROADMAP's "Now" says rulings R0-R27; the ledger has R0-R30. D1's
  Task 7 updates the ROADMAP.
- fs §2 counts phase 1 as 9 branches with 6b in it and 6f under N2.
  Both have a phase 1 part here (B-6b, B-6f).
