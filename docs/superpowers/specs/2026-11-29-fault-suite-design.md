# The fault suite: every fault, alone and together, must get a diagnosis out

Design, 2026-11-29. Mike asked for "a suite of faults ram, pia, gtia, pokey, antic, buss noise and make sure we get some diagnostic out... each seperate fault and combinations of faults", with "common known atari faults too". Research: `.superpowers/sdd/2026-11-28-fault-suite/common-faults.md` (48 faults, cited; on disk, not in git) and `pia-out-xlxe.md` beside it.

## Intent

The dead test exists for the very sick machine (see the tree design and the dead-test-more design). It has four outputs:
- the screen;
- the words, spoken through POKEY;
- the console speaker, GTIA's CONSOL bit 3;
- the serial text out of the SIO port (phase 0 Task 6, not built yet).

Today each output is checked fault by fault, wherever someone thought to write a check. Nothing proves that **every** fault, and every combination a sick machine really meets, still gets a diagnosis out of at least one output that's still working. Nothing proves either that the dead test never says PASS while a fault it can see is present.

The suite proves both, on two witnesses:
- **The PC simulator** (`tools/sim.py`): automatic, every case, every build.
- **The MiSTer fault core** (`Atari800_Faults.rbf`): the real core's logic, run by Mike for a short list of the riskiest cases. It catches simulator model mistakes, like the POKEY init-mode one that reached hardware.

Faults no program can report (no clock, a dead CPU, a held reset, no power, the cartridge never reached) are proved silent on purpose. They are written up at the front of the dead test's documentation, so the user knows to look at them first.

Mike: "Good software requires painful testing."

## Goals

1. **One scenario catalogue.** It lists every fault the suite can make, each with:
   - its name;
   - the machines it applies to (400/800, XL/XE, or both);
   - its simulator options;
   - its fault-core fields (when the core can make it);
   - the outputs it takes away;
   - whether the dead test can see it;
   - the expected result, for a single fault.
   The PC suite, the MiSTer faults files and the report all read this one catalogue.
2. **Branch coverage is the suite's main measure** (see "The suite as the proof of the diagnostic tree", section 2). The catalogue and the report are keyed by the tree's branches: 65 today, 31 built and 34 planned. Each row holds **today's** expectation and the **planned** one, with its phase. Faults are the drivers that take the machine into each branch.
3. **Combinations are chosen to ask questions of the tree** (section 3):
   - **Set A:** the order holds.
   - **Set B:** two faults that take away different outputs.
   - **Set C:** the real-world sets.
   That's about 280 runs, about 400 with the singles. It replaces a blind all-pairs product of about 900.
4. **The rules every run is judged by** are T1-T8 (section 5). They replace R1-R4 as first drafted: every visible fault keeps its own line; no branch reports healthy past a failed check; the round goes on, and a RAM fault stops only the hand-over; silent stays documented; no blame on a neighbour; the order; the store intact; going on only where the branch says.
   Holes are classed green, known gap (phase n), red, or design gap (section 4). Only red is a failure.
5. **Every output captured,** in one machine-readable record per run. The "words" output is POKEY's audio as a whole, words and tone codes both. Each record:
   - the screen text and its row colours (the existing screen dump);
   - the words (the phrase IDs spoken, from POKEY's volume-only samples);
   - the speaker (beep codes from the CONSOL events);
   - the serial lines (Task 6's `serial:` lines).
   Until Task 6 lands, serial is recorded as "not built", and the rules run on three outputs.
6. **Output availability.** Each fault in the catalogue says which outputs it takes away, for example:
   - GTIA not there: the screen and the speaker;
   - POKEY dead: the words and the serial text;
   - XL/XE sound path dead (K3): the words, plus the speaker, since an XL/XE mixes the speaker into the TV sound;
   - the video buffer dead (V2): the screen.
   For a combination, the working outputs are those that no active fault takes away. No outputs working means "expected silent".
7. **A report** after every suite run.
   - **Its rows are the 65 branches,** in the elimination order. Each row gives its drivers, its class and its difference from the last run. The combinations follow, by set.
   - **It shows every output each run used,** what was named, and the rule results.
8. **Speed** (my call, after the builder measured 60 simulated seconds at about 31 s on one core):
   - **The every-build set:** one driver for each built branch, one round each. About 45 runs, about 5 minutes, alongside `tools/allsuites.py`.
   - **The full proof:** every set, two rounds per run (branch 3h and rule T3 need two). About half an hour, alone on the cores (Mike: "You can run 12 or more builds at once").
   - **Seeds:** random models run on fixed seeds, so a rerun gives the same result.
9. **The MiSTer list.** The catalogue's core-capable scenarios produce one faults file each (Part B), plus a checklist.
   - **The checklist** gives, per scenario, the expected result on each output, and a space for "matches" or "what I saw".
   - **Tier 1, at most 20 runs:** one driver for each built branch the core can make, then Set C, then the silent ones. Always included: the 130XE configuration, and "PIA out" in XL/XE mode, which settles the foreword's PIA row.
   - **Tier 2:** the rest.
   - **The MiSTer checks three outputs** (Mike: "no not the mister" for serial). Serial is checked on the real 800/800XL through the SIO2PC into PuTTY.
   - **Per-witness expectations:** where the simulator can't be faithful, each witness has its own expectation. For example, the $F000 chip out is silent on the core, which runs the real OS, while the simulator enters ($BFFE) and reports it.
   Each disagreement is a question for the manuals, as the fault-core design's 11.4 says.
10. **The documentation:** the guide's "The dead test" section opens with **"Nothing at all?"**, the tree's N0, which isn't in the guide yet.
    - **The LOOK steps come first:** easiest and most visual first, assuming nothing has been checked. That covers the five silent faults and what the screen colour tells you (an XL/XE stays reddish-brown when the OS never ran).
    - **The chip table comes after them** (below). Pulling a chip is a later step. Its "No" rows (GTIA, ANTIC, the CPU, the MMU) keep a user from pulling a chip that carries the clock.
    - **Then what only one output can tell you,** for example a dead GTIA plus a dead POKEY.
    Citations go into the guide's "Where to read more" and the sources list.

## The suite as the proof of the diagnostic tree

Written with Fable from the tree design, the more design, the guide and the source (2026-11-29). Its section numbers are the ones the goals above cite.

Design pass, 2026-11-29, after Mike's answer 1. This section replaces the flat "singles plus pairs, judged by R1-R4" framing (Goals 2, 3, 4 and 7, "How combinations are judged", "The pair set") wherever that framing misses the tree. The catalogue, the two witnesses, the new fault models, Part B and the foreword stand, with the changes listed in "What in the current design works against the tree".

Short names used below:

| Name | Is |
|---|---|
| tree | `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md` |
| more | `docs/superpowers/specs/2026-11-27-deadtest-more-design.md` |
| guide | `docs/USER-GUIDE.md`, "The dead test" and its three sub-sections |
| dev | `docs/DEVELOPMENT.md`, "The dead test" and "The ROM phase" |
| research | `common-faults.md` beside this file (rows P1-V4, the combinations table, the silent risks) |
| phase 0 | `docs/superpowers/plans/2026-11-27-deadtest-more-phase0.md`; state from `docs/ROADMAP.md` "Now": Tasks 1, 8, 2, 3, 4, 4b and 5 done; 5b, 6 (the serial console) and 7 not yet |

### What the suite is for

The dead test is a process of elimination. It proves the cheapest thing first and uses a resource only after that resource has been proved, or it says the resource was not proved. Every failed check is a branch: the round goes on without the sick part. The suite's job is to drive the machine into every branch and check what comes out there.

So the unit the suite counts is **the branch**, not the fault. A fault is a way to reach a branch. A combination is a way to test that two branches stack in the right order.

Two orders exist, and both are right:

- **The test order** (in time): what the round runs first. The RAM test runs first, because it needs nothing but the CPU's registers.
- **The judging order** (the tree's spine, tree "The spine", more "The spine, with the new checks"): which failed check gives the round's one finding. The PIA is judged before the RAM there, because the RAM results are kept in the PIA.

The suite proves both: every check runs when it should, and the finding is the first failure in the spine's order.

### 1. The elimination order

"Stack" below means the stack page and S as a stack. S as an 8-bit store is allowed (it holds bank 3's result; bank 1's since the flow-first plan's Task 4).

#### Today, as built (v0.16, phase 0 through Task 5)

| Step | What runs (source) | May use | Outputs it has | Relies on |
|---|---|---|---|---|
| 0. Power, clock, reset, the OS's path to the cartridge | nothing of ours. The OS's diagnostic jump reaches `cold` (`main.asm`) | | none. Silent by nature (research, "What any output needs" 1-6) | |
| 1. The CPU | no check. It is proved only by the code running. "CPU check": not found in `src/deadtest/` | | none | step 0 |
| 2. Bus stability | no step of its own. Three partial readings later on: the ROM lines read each byte twice (`UNSTABLE`, dev "A ROM turn's reads"); the machine test's floating-bus tests (`RMC0`, `RMBIT`); the POKEY probes fail on an empty bus (`probe.asm`). The cartridge's own bytes are not checked in the dead test (test 1's self-check does it later, with RAM) | A, X, Y | the lines of step 5 | steps 0, 1 |
| 3. RAM with no stack | stage B (`stageb.asm`, `SBBEG`-`SBEND`): $0000-$9FFF, two passes, every bit both ways, pages that answer for each other. Run **once**, at power-on: a fault round returns to the show bank's phase 0 (`RIDEND`), not to stage B | A, X, Y, the V flag; DDRA, DDRB, S and PACTL/PBCTL bit 0 as the store | the start-up screen `TESTING THE RAM` (`screen0.asm`), drawn by ANTIC alone | **the PIA, which nothing has checked yet** (guide, "The PIA's register selects": the A1 limit) |
| 4a. Some bank good: stage A | `stagea.asm`, `ramcode.asm`, `chips.asm`, copied into the first good bank's page: the PIA first (D3's FX8, ruling R43), then the OS chips by CRC32 (not judged with the PIA bad: `OS        NOT CHECKED`), then ANTIC, GTIA, POKEY | **RAM** (no zero page, no stack) | the full results screen | step 3's result for one page |
| 4b. No bank good: the show bank, then the ROM phase | `show.asm`, then `rid_go`: the machine test, the ROM lines by two CRC-8s, the four chip lines (`romid/`), each "worked out again" | A, X, Y; PACTL bit 1, PACTL/PBCTL bit 4 hold flow state (dev "Its state", "The node pages") | row 9, one line at a time | POKEY's timer for every line's time; the PIA for the words' place |
| 5. The outputs | the show bank's first act: `P_POKEY0` and `P_TIMER`. Pass: the frame kernel, the tune, the words. Fail: `spk_loop`, the code on GTIA's speaker | A, X, Y | screen (kernel, or the title and one line); words; tones; speaker. Serial: not built (Task 6) | ANTIC and GTIA unproved when first used |
| 6. Going on | pass: by itself after 15 s. Fault: a fresh key, only with bank 1, zero page and the stack good (`RAMOK`, `ANYKEY`). `handover` uses no OS routine | | | the PIA's stored RAM results |
| 7. The diag | the suite from its RAM test on; test 1 gives no ROM verdict after a RAM fault (Task 4) | RAM, stack | the suite's screens | |

Three places where today's order is not an elimination order. All three are already assigned to a phase, so they are known gaps, not new findings:

1. **The store is used before it is proved.** Stage B writes its results into the PIA before any PIA check. An A1 fault from power-on shows as RAM faults and the PIA is never named (ruling R17; fixed in phase 1: more "Phases 1 to 4", row 1).
2. **With RAM, the ROM verdicts rest on RAM** (stage A's CRC32, and from D3 its CRC-8 second read, FX7's `UNSTABLE`). Mike's rule 9 (more "What Mike has decided") moves every dead-test ROM verdict to the no-RAM reader in phase 1, so FX7's code lives one phase (branch 5m).
3. **A dead POKEY cuts the tree short when there is no RAM.** The round stays in the speaker loop and never reaches the ROM or chip lines (guide, "With POKEY out"; fixed by the plain show in phase 1).

#### As the tree design intends (tree "A round", more "The round")

| Step | What runs | May use | Output paths | Relies on | Phase |
|---|---|---|---|---|---|
| 0. Power and clock | nothing. The guide's N0, "nothing happens at power-on", is the tree's root on paper | | none | | 4 (the guide chapter); the suite's foreword |
| 1. The CPU | the life sign: three ticks on the speaker before the round's first WSYNC (more check 4). No check of the CPU itself. The CPU's name is a proving row only (check 20) | A, X; GTIA's CONSOL | speaker | step 0 | 1; P1 |
| 2. Bus stability | spine 0: the cartridge's own bank read twice, page by page, against the build's table (more check 5): C1 steady and wrong, C2 unsteady. Every probe must fail on a varying bus (more "The probes") | A, X, Y | a line only when bad; the finding | steps 0, 1 | 4 |
| 3. RAM, no stack | stage B, **every round** (tree "A round", call 1). The PIA's select lines are checked before it, and no result goes into a PIA that fails (more phase 1) | as today | the RAM screen in the kernel show; one ready-made RAM line in the plain show | the PIA, now proved first; else `RAM: SEE THE PIA LINE` | 1 |
| 4. ROM by CRC-16, no RAM | each 2K chunk read twice by CRC-8 (steady or not), steady chunks named by unrolled CRC-16 chains; each chip judged on its own chunks (rules RB1-RB5) | A, X, Y, the carry, overflow and decimal flags, which code runs | the ROM lines; findings R1-R10, X1-X6, W1 | step 2: the cartridge's tables read right | 2, 3 |
| 5. The chips | PIA, ANTIC, GTIA, POKEY, each probed where it is used (rules B1-B8); a line whose need is out says `NOT TESTED: <chip> BAD` | registers only; every wait counted | each line; I1, I2, A1, A2, G1, V1, K1, S1, Z1 | each check sits below what it needs (rule B7) | 1, 4, N1-N4 |
| 6. The outputs | each channel has a second way (more "The design in one page"): kernel show, then plain show; words, then tones, then speaker; serial with no second way | | screen, words, tones, speaker, serial | the probe of the moment: `P_FRAME`, `P_LINE`, `P_TIMER`, `P_POKEY`, `P_GTIA` | 0 (serial), 1 |
| 7. The finding | the walk: the checks again in spine order; the first failure picks one finding, its page, its phrase and `RTFM <code>` | registers; the page number in Y | page, words then "R T F M", or the finding's beep code | everything above | 4 |
| 8. Going on | a fresh press, per input group, only if its chip passes its probe at that moment; never with bank 1, zero page or the stack bad; a dead PIA does not block | | | the PIA check run at the press | 1 |
| 9. The diag's system validation | the full suite: the proof, where the dead test was the diagnosis (more "What Mike asked for" 3) | RAM, stack | the suite's screens | step 3 | built |
| 10. Burn-in | later scope. See "The later scope" | | | | none |

### 2. Branch coverage is the suite's main measure

The catalogue is keyed by branch. Each branch row lists its drivers (faults from the research, by code), what the user should get there, and what the suite asserts. A fault with no branch is a hole in the tree. A branch with no driver is a hole in the suite. The report shows both.

"Outputs" names the paths the branch must use: S screen, W words, T tones, K speaker, C the serial console. Sim options are `tools/sim.py`'s; check names in backticks are `tools/deadtest.py`'s and show the branch has a check today.

**Status words:** *built* means the 8 Mbit does it today. *Planned (n)* means a design gives it to phase n. Where a built branch gains a finding later, the row says so.

#### Step 0: silent by nature (the branches on paper)

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 0a | Nothing at power-on | P1, P3, P4, P5 (CPU side), C1, C2, C3 (clock side), C4, C5 | the guide's N0: power light, the door, the cartridge, the cable; then the chips with 5 V. No output | documented only (rule T4). N0's steps exist and are in level order | planned (4, and the foreword). "N0": not found in the guide today |
| 0b | The OS can't reach the cartridge | R1 with the $F000 chip out (rev B), R3 in the reset path, R5/N5, B1 | N0 steps 6-8. On an XL/XE the screen stays reddish-brown (research note) | fault core: silent (code 3; N5). Simulator: documented only, since it enters ($BFFE) directly. The tree's own check "the 20 placements that cannot start" (tree "Simulator: the checks") needs the OS path in the simulator first | planned (4) |
| 0c | The cartridge isn't seen | R6 (S5, RD5), R7/N4 | N0 step 5: the machine starts as if healthy, so say it in the foreword | fault core only (N4): silent, and the OS's own screen comes up | planned (4) |
| 0d | The CPU stops in mid-round | C6/N12 (RDY held at a WSYNC write), P2/N11 (a crash) | the life sign first, then the last thing on the outputs. N0's added text "ticks and then nothing" | N12: the ticks are in the speaker log before the stop; nothing after; the run is marked "stops as designed" | planned (1). Today the stop comes on the start-up screen: see design gap G1 |

#### Step 1: the CPU

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 1a | The CPU's name | a 65C02 model (more "Models `sim.py` lacks") | `CPU 6502` or `CPU 65C02 OR LATER` on the facts page; never a fault | the row, only in a round that passed | planned (P1) |

No fault branch exists for a CPU that runs but computes wrong. See design gap G5.

#### Step 2: bus stability and the cartridge

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 2a | The cartridge reads steady and wrong | R6 (`--carpoke`), B3/N2 where the code still runs | C1, `CARTRIDGE  NOT READ RIGHT`; next check: push the cartridge home, clean its contacts. S W C | the line, C1 as the round's finding, ahead of any other | planned (4) |
| 2b | The cartridge reads unsteady | R6/N3, core code 21, P2/N11 | C2, `CARTRIDGE  UNSTABLE`, `NO OTHER RESULT IS SURE`; every other line still shown | C2 first; the other lines still present; no `PASS` page | planned (4) |
| 2c | An empty bus is never taken for a chip | N13; `--emptyread addr`, `ff`, `noise`; `--floatnoise`; `--nopia`, `--nopokey` | a missing chip says `BAD` or `NOT THERE`, never `OK` | every probe fails on every empty-read mode and seed; the machine test never gives a `PASS` to a wrong guess | built (`mach-fb-*`, `spk-nopokey-noise-s*`, `rid-nopia`). The XE's varying bus on an XL/XE: N13, new model |

#### Step 3: RAM, with no stack

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 3a | Every bank good | no fault | green rows, the charge, "dead test pass" | pass on S, W; hand-over only as step 8 says | built (`b-good`, `show-pass`) |
| 3b | Bank 2 or 3 has bad bits | M3 (`--stuck 2:5:0`), M5 in part | the bank and the bit: red row, dark box, n long and bit+1 short beeps, "bank two bit four bad". Next: the board or chip for that bank. A key still goes on | row, code, words; a fresh key goes on, a held one doesn't | built (`b-b2d4`, `show-b2d4`, `beep-b2d4`, `speak-b2d4`, `go-b2d4-key`, `go-b2d4-held`). Finding M4: phase 4 |
| 3c | Bank 1, zero page or the stack bad | M1, M2 on a 600XL, M3 in bank 1 | "zero page bad", "stack bad"; keys row `NO RAM` (since the specific-diagnoses plan's D4 `NO GO (BANK 1)`, and `NO RAM` only with no RAM anywhere); nothing goes on | the rows; never a hand-over | built (`b-zp`, `b-stack`). Finding M2: phase 4 |
| 3d | No RAM anywhere | P3, M4 (every board), M6, C3 (RAM side), B4 | `NO RAM` rows, then the no-RAM lines; on a 400/800 M1, "no RAM board answers": the first slot, the boards' edges | every ROM and chip line still comes; never a hand-over | built (`b-noram`, `show-noram`, `go-noram`). Finding M1: phase 4 |
| 3e | Less RAM is not a fault; a hole is | a 16K, 32K or 8K machine; M4 for one board; B4 (Z501) | grey `NO RAM` above bank 1 is fine; bank 1 `NO RAM` is red | 16K and 8K pass; a hole under RAM is a fault | built (`b-16k`, `b-8k`, `b-hole1`, `b-hole2`) |
| 3f | Pages answer for each other | M5, B4 (`--mirror`) | both banks' rows bad; next: the address multiplexers or buffers | both pages read wrong | built (`b-mirror`) |
| 3g | The same bits bad in every bank | M1 (one 4164), M2/N1 (a nibble), B3 on RAM reads | M3: one cause, not three. On an XL/XE that is one DRAM chip per bit | M3 as the finding, not M2 or M4 | planned (4). The rows are built. For more than one bit: design gap G4 |
| 3h | RAM that changes between rounds | M9/N10, P2, M4 (contacts), M5 | each round's rows are that round's; a fault that starts warm shows within one round | a fault started at time t is on the outputs by the end of the next round | planned (1). Today stage B runs once at power-on |
| 3i | The 130XE's extra banks | M8 (`--xealias`, `--stuck xN`) | M5, `TWO OF THE EXTRA BANKS ARE ONE`, on the facts page | the row; never in a round with a fault finding | planned (P1) |

RAM that forgets (M7) has no branch. See design gap G3.

#### Step 3, the store: the PIA

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 4a | The PIA doesn't hold, or isn't there | I1 (`--piadead`, `--nopia`), B2 | `PIA BAD`; I1: the RAM rows can't be trusted, any key still runs the tests (after phase 1; interim until then, below) | today: `PIA BAD`, every line still shown; with RAM the OS not judged through a failed PIA (D3's FX8, ruling R43): the OS row `OS        NOT CHECKED`, never an OS fault, so the code and phrase are the PIA's. After phase 1: every line also spoken, and a fresh press goes on. **Interim until phase 1** (D3's FX2, ruling R42): with the PIA bad no press goes on (the hand-over's gate; row 22 `NO GO ON (PIA)`) | built (`rid-nopia`, `ridx-nopia`; the gate: `go-nopia-noise-*`, `go-overvolt-*`, `c-pia-*-key` and `-xl`). I1 and the rest: phases 1 and 4. **As built (the flow-first plan's Task 8):** the interim ended. With the PIA bad the round runs in its own banks (`NOPIABK`, `SPKNPBK`), reading no PIA: bank 1 by the store-free RAM test alone (`OK`, the 8K `OK`, `NOT PROVED`), banks 2 and 3 `NOT CHECKED (PIA)`, no sticks; a fresh press goes on with bank 1 proved, never with it not proved (`c-pia-*-key*`, `go-nopia-noise-*`: on with the RAM good, never with it bad or none; `np-out-*`, `np-out-key`). **As built (the flow-first plan's Task 9):** every line comes after the round with the PIA bad too, the PIA's last with its code and "P I A bad" (call C4), and a fresh press with bank 1 proved goes on from a line; the lines' screens read nothing of the PIA (call C9: the title, the line, the keys row) and their sticks only after its probe (`np-rom-*`, `np-rom-out-*`, `np-turn-rows*`, `np-turn-key`, `np-pia-code*`, `np-nostate*`); I1 on a 6520's reset (`--piadead --piareset real`) names a good XL/XE OS right, the probe's failed way writing back nothing it read (Task 9's fix round, ruling M-a: `np-piadead-real-*`); a PIA that fails a probe mid-round (a loose contact: `sim.py --piaglitch`) makes the rest of that round a bad-PIA round, its words kept in NOPIABK (Task 9's fix round 2, ruling I-N1: `np-glitch-*`, `pk-glitch`) |
| 4b | A0 doesn't reach the PIA | I2 (`--piaa0`) | `PIA  BAD: REGISTER SELECT`; next: A0 at pin 35 with a meter | the line, "P I A bad". With RAM (D3's FX8, ruling R43): row 12 `PIA BAD`, the OS not judged through a failed PIA (`OS        NOT CHECKED`; on an XL/XE the machine test can't reach port B, and before FX8 took it for a 400/800, its OS three unknown chips, "rom bad": T5), the PIA's code and "P I A bad" | built (`rid-pia-a0`, `c-pia-a0`; with RAM on an XL/XE `a-xl-pia-a0`, the cover `a-xl-pia-a0h`) |
| 4c | A1 lets go after the start | I2 (`--piaa1 --piaaat`) | the same line; A1 at pin 36 | the line at the next PIA turn. **Interim until phase 1** (D3's FX2, ruling R50): with RAM, A0 letting go after stage A is named at the hand-over's gate (the pass's end or a press): row 12 `PIA BAD` on the screen and the serial console, row 22 `NO GO ON (PIA)`, and on a pass the PIA's fault, code and phrase. A1 letting go is not: the sticks' read gets DDRA or PACTL (up and down held), so the screen is off and the code begins again every frame, as with A1 from power-on (4d) | built (`rid-pia-a1h`; with RAM, A0 at 1 from 5 s: `go-pia-late-800`, `-xl`; **as built, the flow-first plan's Task 8:** the gate and R50's naming went; the next round's probe finds it, its stage A names it (row 12 `PIA BAD`) and the round is the bad-PIA round's, where a fresh key goes on: `go-pia-late-key-*`; a PIA that lets go before a fault's words is met by the console bank's probe there, the words dropped and the round on in `NOPIABK`: `np-die-ram`. A1 letting go in a PIA-good round's results still reads the sticks through it until the plan's Task 13). Letting go after the hand-over (the fault core's codes 22 and 23, from 30 s; A0 from 20 s): the cartridge's suite finds it after its RAM test (D3's FX5): `RAM PASSED  PIA BAD`, the PIA's code, the final a fault, never the charge (`ho-pia-a1-30`, `ho-pia-a1h-30`, `-xl`, `ho-xl-piaa0h`, `ho-piaa0h-800`) |
| 4d | A1 broken from power-on | I2 (`--piaa1`) | the PIA named, before the RAM test stores anything in it | the PIA line; no RAM row blamed | planned (1: p1 Task 2b, `rid-pia-a1-round`). Today (D3's FX12, ruling R64, words only): zero page, the stack and banks 1 and 2 read `BAD` (at 1, bank 3 too); with no RAM the PIA is named at most once: where the empty bus reads anything (random, or $FF) once, about 41 s on a 400/800 and 47 s on an XL/XE, then the next round stops; where it holds the last address byte the first round stops at its first screen and it is never named; either way a still screen, the red flash colour, one doom note held (covers `rid-pia-a1-noram`, `-xl`, `-xe`, `rid-pia-a1-noram-quiet`, `-xl`). With RAM a dark screen and one note, and no press goes on (D3's FX2: `c-pia-a1-key`, `-a1h-key`, `-xl`). **As built (the flow-first plan's Task 8):** with RAM the bad-PIA round's screen (no sticks read): bank 1 `OK`, banks 2 and 3 `NOT CHECKED (PIA)`, `PIA BAD`, never a `BAD` RAM row, round after round, and a fresh key goes on (`np-a1-*`, `c-pia-a1-key*`, `np-a1-real-key-*`); with no RAM: the plan's Task 9. **As built (the flow-first plan's Task 9):** with no RAM the round's screen (bank 1 `NOT PROVED`, `MANY FAULTS`), then every line, the PIA's last (`PIA        BAD: REGISTER SELECT`, its code, "P I A bad"), round after round on every bus (`np-a1-noram*`, `np-a1h-noram*`: the turns read the sticks only after the PIA's probe) |
| 4e | A port A pin doesn't follow | I3 | I2, `PIA  BAD: PORT A PIN n`; next: unplug the sticks | the line; not when a stick is held | planned (N2) |

#### Step 4: the ROM chips, by CRC, with no RAM

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 5a | Which machine: the fork | a 400/800 or an XL/XE, with each empty-bus model | the right set of lines; a wrong guess lands on `UNKNOWN`, never on `PASS` | the line set; no `PASS` on a wrong guess | built (`mach-*`) |
| 5b | A listed chip: `PASS` or `NOT ATARI` | every listed dump | the name and the verdict | `deadtest.py --all-roms` | built (`rid8-bntsc`, `ridx-rev2`, `ridx-omni`) |
| 5c | A mixed set | R2 (`--romchip`) | `WRONG SET`, only with both chips at home | the line on both chips | built (`rid8-wset`). W1: phase 4 |
| 5d | A chip out, or an empty socket | R1 (`--nochip`, `--sockets X=-`) | today `NOT THERE`, "ROM not there". Then `UNSTABLE` or `EMPTY`, R1, R2 or R6: is a chip in each socket, the notch, pressed home | its own line; the other chips' lines unchanged | built (`rid8-nochip`, `rid8-nochip-d8`). The new words: phases 2-4 |
| 5e | A chip that reads differently twice | R1 half-seated, R3 (`--romflaky`), `--fight flaky` | `UNSTABLE`, never `PASS`; R10 or X6 | `UNSTABLE` for a flaky bit in every page of every chunk | built for the bytes the lines read twice (`rid8-flaky`). The whole 2K twice: phase 2 |
| 5f | A steady chip in no list, or a stuck bit | R3 (`--rompoke`, `--romstuck`, `--romfill`) | `UNKNOWN`, `BAD BIT n`; R9, X2, X5: read the chip's number | the line; never a name | built (`rid8-stuck`, `rid8-blank`, `ridx-stuck`). Findings: phases 3-4 |
| 5g | A neighbour's fault changes no other chip's line | R1, R3 on one chip, with the others good | the good chips still say `PASS`; a 1200XL's two chips each on their own | letter for letter, the other lines as with every chip good (more "The checks", the RB rows) | planned (3). Before D3's FX11 `OS $F000` said `WRONG SET` with the $E000 chip out (now `PASS`); an XL/XE's every line `UNKNOWN` is still open |
| 5h | A chip in the wrong socket | R2 (`--sockets`, `--swapchips`) | `IN THE MATH SOCKET`, `LIKELY IN AN OS SOCKET`, `UPPER HALF DISTURBED`, `IS <half>`; R3, R4, R5, R7: read the part numbers against the sockets | the three lines and the finding for each of the 14 placements that can start | planned (3). Built today: `SWAP` (`rid8-swap`), and Mike's board never passes (`board-mike`) |
| 5i | Half of a chip bad | R3 in one 2K | `HALF OF IT BAD`, `BAD HERE`, `OK HERE`; R8, X4 | the half named; the good half not blamed | planned (3) |
| 5j | An address line at the OS chip | R4 (`--romalias`) | X1, `ADDRESS LINE A12`; next: the pin with a meter | the line number | planned (3). Today the line says `UNKNOWN` (`rid8-alias`) |
| 5k | The XL/XE's low 8K gone | B1 in part; a new model (tree "Simulator: the models") | X3, `UNSTABLE` or `EMPTY` on the first two rows; the upper rows unchanged | the two rows | planned (3) |
| 5l | The OS ROM doesn't switch; the self-test ROM doesn't come in | R5 later in the run, B1 | X7, X8: PORTB bit 0 or 7, or the MMU | the lines; the ROM back in every case | planned (N4) |
| 5m | With RAM: the ROM rows by CRC32, in RAM, each chip read twice (D3's FX7: a CRC-8 of each read) | any ROM fault with a good bank | the chip's CRC32 and name on the full screen; `UNSTABLE`, no CRC32, when the two reads differ, as the no-RAM line has it (a chip out on a random bus almost always: 1 in 256 agree) | the row per chip | built (`a-800`, `a-nochip`, `a-xl`; FX7: `a-romflaky-e`, `-d`, `a-xl-romflaky-c`, `a-nochip-e-noise-s*`). **Retired in phase 1** (Mike's rule 9): FX7's second read lives one phase |

#### Step 5: the chips

| # | Branch | Driven by | Most helpful information | The suite asserts | Status |
|---|---|---|---|---|---|
| 6a | ANTIC's line counter wrong | A2 (`--vcountstuck`, `--vcounttop`) | `ANTIC BAD`, GTIA `--`; the round goes on though the rows are out of place | the two lines; every wait ends; after a key the suite never calls it healthy: its summary `RAM PASSED  ANTIC BAD`, the code, the final a fault (D3's FX5, rule T2) | built (`c-antic`, `rid-antic`, `wait-vc*`; after a key `ho-vctop128`, `-xl`, and the suite's counted waits, `vc-*`) |
| 6b | ANTIC gives no frame or line clock | A1, B2; a new model (ANTIC not there, WSYNC returning at once) | the plain show, tones, A1 | every line shown plain; the RAM code and the finding's code on tones | planned (1, 4) |
| 6c | ANTIC deeper; no picture data to GTIA | A1, A2 in part | `BAD: NMI STATUS`, `BAD: DMA`; A2 names both chips | the line | planned (N2) |
| 6d | ANTIC and GTIA of different standards | A3; a new model | V1; read the two part numbers; no chip called bad | V1, not G1 | planned (N1). Today `GTIA BAD` |
| 6e | GTIA's collisions dead | G2 (`--gtiadead`) | `GTIA BAD` | the line; POKEY's line unchanged; after a key the suite's summary `RAM PASSED  GTIA BAD`, the code, and the final a fault (D3's FX5, rule T2) | built (`rid-gtia`; after a key `ho-gtiadead`, `-xl`, on to the final `ho-gtiadead-final`, `-xl`) |
| 6f | GTIA not there | G1/N6, B2 | words and serial carry it; START and fire are out, the keyboard goes on; with ANTIC bad, `REST NOT TESTED: ANTIC BAD` | G1 on W and C; never `GTIA BAD` for ANTIC's fault | the dead test built (the flow-first plan's Task 13: `P_GTIA` before every CONSOL and TRIG read; a key goes on, the stick gives SELECT and OPTION: `in-nogtia-*`, `nopress-nogtia-*`, `noreset-nogtia-*`); the suite planned (1, N2; the flow-first plan's Task 17) |
| 6g | POKEY out, or its timer dead | K1 (`--nopokey`), K2 (`--pokeyt4dead`, `--pokeyt4until`) | `POKEY BAD: BEEPS ON THE SPEAKER`; always a fault: a red border and, with the RAM good, POKEY's code on the speaker (doom, the chip marker's two blips, 4 + 2 long, one short, the end: the signals' Task 15), with it bad the RAM's; never the charge; START or fire goes on (FX1, ruling R41: R39 reversed) | the line, the code in the speaker log, never a green border or the charge's four notes in order (`nocharge`: the marker blips at the charge's last pitch), a good POKEY never takes the speaker; a timer 4 dead in stage A only: row 12 `POKEY BAD` and a fault | built (`spk-*`, `spk-goodpokey*`, `spk-t4dead-fault`, `a-t4early`). After START the cartridge's suite finds POKEY again after its RAM test (D3's FX5): `RAM PASSED  POKEY BAD`, POKEY's code (on the speaker with POKEY out), the final a fault (`ho-nopokey`, `ho-t4dead`, `-xl`; on a random bus the probes never pass, `ho-nopokey-noise-*`, `-xe-*`, but there the suite reads S and keys at random: gap FX5-S, D4). With no RAM the ROM and chip lines are not reached until phase 1 |
| 6h | POKEY's RANDOM or timer 1 dead, seen on its line | K2 (`--pokeydead`) | `POKEY BAD` | the line; the PIA's line unchanged; after a key the suite's summary `RAM PASSED  POKEY BAD`, the code, the final a fault (D3's FX5) | built (`rid-pokey`; after a key `ho-pokeydead`, `-xl`) |
| 6i | POKEY deeper; its serial sender | K2/N7 | `BAD: TIMER 4`, `BAD: RANDOM BIT 3`, `BAD: SERIAL OUT`; K1 | the line | planned (N2, N3) |
| 6j | All four chips read bad | B1, B2 | Z1: one cause is more likely than four; start with the supply | Z1, not four findings; RAM and ROM lines still come | planned (4) |
| 6k | A key, START or fire held | X1 (`--kb`), G2, I3 (`--con`, `--joy`) | a held input never skips a result and never goes on. Then `INPUT HELD:` with its name, orange, pews; H1 | no hand-over; every line shown | built (`go-b2d4-held`, `rid-held-key`, `rid-held-fire`, `rid-held-start`). The line, the groups and H1: phases 1, N1 |
| 6l | SELECT or stick down held | I3, X1 | the same as 6k | every line still shows | planned (1). Today no result is ever shown with no RAM (tree "Held items") |
| 6m | SIO's data-in held low; drive 1 | X2 in part | S1; unplug the SIO devices. No drive is never a fault | the four SIO lines | planned (N3) |
| 6n | A paddle line not open | a paddle plugged in | P1, friendly | orange, never a fault colour | planned (N3) |

#### Step 6: the outputs

| # | Branch | Needs | The suite asserts | Status |
|---|---|---|---|---|
| 7a | The kernel show | ANTIC's clocks, POKEY's timer | each line's row and colours, from the screen dump | built |
| 7b | The words | POKEY, ANTIC's line clock, no input held | the phrase IDs | built (`rid-speak`, `speak-b2d4`, `speak-pass`). Today they also need the PIA for their place |
| 7c | The tune's beep code | POKEY | the long and short counts | built (`beep-b2d4`, `beep-pass`) |
| 7d | The RAM code on the speaker | GTIA | the counts in the speaker log | built (Task 3) |
| 7e | The serial console | POKEY | the stream equals the screen lines; no overrun; nothing sent with POKEY out | planned (0, Task 6) |
| 7f | The plain show for every line | nothing | every line shown when POKEY's timer or ANTIC's clock is out | planned (1) |
| 7g | The finding: its page, its phrase and "R T F M", its beep code | per channel | the page ends `RTFM` and the code; the code's counts on tones and on the speaker | planned (4) |
| 7h | The life sign | GTIA | three ticks before the round's first WSYNC | planned (1) |
| 7i | `NOT TESTED: <chip> BAD` | | never `BAD` for a neighbour's fault | planned (4) |

#### Step 7: going on, and the diag

| # | Branch | The suite asserts | Status |
|---|---|---|---|
| 8a | A pass goes on | today by itself, 15 s after the results show. After phase 1 only on a fresh press. **Interim until phase 1** (D3's FX2, rulings R42 and R50): only through the hand-over's PIA gate; with the PIA failing by then it never goes on, and the round turns to the PIA's fault (row 12 `PIA BAD`, its code and phrase) | built (`show-pass`; the gate: `go-pia-late-800`, `-xl`); changed in phase 1 |
| 8b | A fault with bank 1, zero page and the stack good | a fresh key, START or fire goes on | built (`go-b2d4-key`) |
| 8c | Bank 1, zero page or the stack bad | nothing ever goes on | built (`go-noram`, `go-hole1`) |
| 8d | An OS chip missing or failing, RAM good | goes on with no OS routine; `romtrap:` never appears | built (`go-noE000`, `go-noD800`, `go-xl-romtrap`) |
| 8e | The PIA dead | a fresh press goes on; with no press it never does. **Interim until phase 1** (D3's FX2, ruling R42): with the PIA bad no press goes on | planned (1). Interim built (D3 Task 5): the hand-over's PIA gate, so neither a floating bus nor a press goes on (`go-nopia-noise-*`, `go-nopia-pass-*`, `go-overvolt-*`). **As built (the flow-first plan's Task 8):** the gate went; a fresh press goes on with this round's bank 1 proved (S: no PIA read), with no press never (the bad-PIA round is never a pass: `go-nopia-pass-*`), never with bank 1 not proved (`go-nopia-noise-*-bad`, `-none`, `go-overvolt-*`). **As built (the flow-first plan's Task 9):** a fresh press in the lines after the round goes on too, bank 1 proved (`np-turn-key`), never with no RAM (`np-turn-key-noram`) |
| 8f | The press's chip is probed; stick left or right as the last resort | goes on exactly where more's "What still runs" says | built in the dead test (the flow-first plan's Task 13: the keyboard after `P_POKEYQ`, the console after `P_GTIA`, the sticks after `P_PIAF`, each at that frame or look; the last resort in the speaker's round, where POKEY's keyboard and GTIA both fail, never with POKEY out: `in-last*`, `in-nogtia-t4key*`, `in-spk-nogtia-*`; `static_inputs`); the suite planned (the flow-first plan's Task 17) |
| 8g | The diag after a RAM fault | test 1 says `NOT JUDGED: RAM FAULT` | built (Task 4) |

**The count: 65 branches. 31 are built today, 34 are planned** (phase 0: 1; phase 1: 9; phases 2-3: 5; phase 4: 9; N1-N4: 8; P1: 2).

### 3. How combinations are chosen

A combination has to ask a question about the tree. There are three questions.

**Set A. The order holds: a fault early in the order plus one later.** The finding must be the earlier one's. The later fault must still have its own line, unless the branch table names the rule that takes it away.

| Set | What | Runs |
|---|---|---|
| A1, the RAM fork | every single that is not a RAM fault, run again with no RAM and with bank 2 bad. The RAM state picks the path (today stage A or the ROM phase; later one path, with the hand-over allowed or not), so this is the tree's widest fork. About 28 such singles on a 400/800 and 27 on an 800XL | about 110 |
| A2, ROM then chips | one ROM fault per machine (the $E000 chip out; an XL/XE's $E000 part flaky) with each of the four chips out, RAM good and no RAM | 16 |
| A3, the chips among themselves | the six pairs and all four, as the rows of more's "What still runs", RAM good and no RAM, on both machines | 28 |
| A4, the cartridge unsteady plus one of: a RAM bit, a ROM chip, POKEY | C2 must come first and the other line must still show | 6 |

The PIA with each RAM state (4a-4d) is inside A1. It is the pair that tests "the store is proved before it is used".

**Set B. Two faults that take away different outputs.** The diagnosis must move to the outputs that are left.

- The seven output takers: GTIA not there (screen, speaker), the video buffer (screen), ANTIC not there (screen; words drop to tones), POKEY out (words, serial), the XL/XE sound path (words, and the speaker on an XL/XE), SEROUT dead (serial), an input held (words).
- All 21 pairs of them, each with two carried faults (bank 2 bit bad, early in the order; an OS chip fault, later), on both machines: 84 runs.
- "One output left": the four triples that leave only the screen, only the words, only the speaker and only the serial text, with the same two carried faults: 16 runs.
- "None left": one run per machine. It must be silent on all outputs (rule T4), and the foreword says so.

**Set C. The real-world sets** from the research's combinations table, each on the machine it happened on: about 16 runs.

| Set | Faults | Machine |
|---|---|---|
| over-voltage | M1 + R3 + I1 + G1 | 800XL |
| RAM plus the MMU's effects | M1 + B1 (I/O not selected) | 800XL |
| a DRAM, then the clock | M1, then silence (documented) | 130XE |
| a regulator out | K1 + I1 + a RAM hole (P5) | 1200XL |
| POKEY and PIA sockets | K2 + I1 | 800XL |
| dirty fingers plus one 4116 | M4 (`--flaky` or `--hole`) + M3 | 800 |
| the -5 V gone | P3: no RAM at all | 800, 400 |
| the 74LS158 pair | M5 (`--mirror` + `--flaky`) | 800 |
| chips misplaced plus one out | R2 + R1 | 800 |
| ANTIC plus RAM | A1 + M1 | 130XE |
| GTIA plus POKEY | G1 + K1 | both |
| the delay line, then GTIA | M6, then R7 (documented; fault core) | 800XL |

**The total: about 280 combination runs, about 400 with the singles.** The blind product is the design's own "about 900" pairs. It tests the same fork many times and still misses the triples of Set B.

**Time,** by the builder's measure (60 simulated seconds in 31 s on one core): a run of two rounds is about 200 simulated seconds, so about 105 s. The whole proof is about half an hour on all the cores. The every-build set is one driver for each built branch, one round each: about 45 runs, about 5 minutes on the suite's 8 cores.

**Singles** stay, one or more per branch, as the drivers in the tables above.

### 4. How holes are classed

Every row of the report carries one of four classes. Only one of them is a failure.

| Class | What it is | How it is told | What happens |
|---|---|---|---|
| **Green** | the branch is built and gives what the table says | | nothing |
| **Known gap (phase n)** | a design plans the branch and the phase is not built, or the built behaviour is a limit that a design or a ruling already gives to a phase | the catalogue row names the phase and the design section | the scenario runs and is judged against **today's** expectation. Its **planned** expectation is recorded as not yet met. When the phase lands, its implementer flips the row; the suite's case is that phase's RED check, ready-made |
| **Red** | a branch that is built gives something other than the guide and the designs say, and no design or ruling excuses it | no phase named | a failure. It goes to the phase 0 ledger as a fix task, at once |
| **Design gap** | a fault that no branch covers, built or planned | the catalogue row has no branch | a proposal: the branch, where it sits in the order, and its phase. Mike decides |

A known gap is never accepted as a pass. The current design's "accepted list" does that for the A1 fault (see section 6).

**Known gaps found by reading, before any run** (each is named in a design already):

| Today | Branch | Phase |
|---|---|---|
| A1 broken from power-on: RAM rows `BAD`, the PIA named once at most (D3's FX12), then the round stops | 4d | 1 |
| RAM tested once at power-on, not every round | 3h | 1 |
| POKEY out with no RAM: the ROM and chip lines never run | 6g | 1 |
| SELECT or stick down held, no RAM: no result shown | 6l | 1 |
| no PIA with good RAM: a hand-over with no press | 8e | 1 |
| a PIA that can't hold: most lines not spoken | 4a | 1 |
| with RAM, the ROM verdicts rest on RAM | 5m | 1 |
| before D3's FX11 `OS $F000` said `WRONG SET` with the $E000 chip out (now `PASS`); an XL/XE's every line `UNKNOWN` is still open | 5g | 3 |
| a mixed set: `GTIA BAD` | 6d | N1 |

**Design gaps proposed.** Each keeps the rule: no stack, no RAM, no flow state in a chip under test.

| # | The fault no branch covers | The branch proposed | Where in the order | Phase |
|---|---|---|---|---|
| G1 | The CPU stops at a WSYNC write (C6), or crashes (P2). Today the screen that stays is the start-up one, `TESTING THE RAM` (`screen0.asm`): the first WSYNC is stage A's or the frame kernel's, after it. It points at the RAM, wrongly. The life sign helps only the ear | **A stop names itself.** Before a step that can't be given a limit, ANTIC is pointed at a ready-made line in ROM that says what a stop here means (`STOPPED AT ANTIC'S WSYNC  RTFM A1`), and the serial console sends the same line. When the step returns, the next screen replaces it. Two register writes; ANTIC draws it by itself if it still can | step 1, with the life sign, before the round's first WSYNC | 1 |
| G2 | GTIA and POKEY both out (the research's combination; silent risk 7). Screen, words, speaker and serial are all gone, though the CPU, ANTIC, the PIA, RAM and ROM may be fine. More's row says "the picture alone", which a dead GTIA doesn't give | **A last output on the PIA:** the RAM code and the finding's code as slow pulses on CB2, the SIO COMMAND line, which a PC's SIO2PC adapter sees on a status pin (more check 26 already has `siocon.py` read that pin). It widens the rule that PACTL/PBCTL bit 3 goes low only in the SIO and motor turns. Inferred, not measured: Mike's call | step 6, the last row of the sound steps | 1, or with N3's `siocon.py` |
| G3 | RAM that forgets (M7: refresh, a replacement DRAM). The current design calls this out of reach. It is not: in the tree build nothing touches RAM between two RAM tests, so the whole round is the wait | **The RAM test's first act, from the second round on, is to read back the pattern its last pass left.** A page that changed is `RAM FORGETS: BANK n`, apart from `BAD`. The answer rides in which code runs. `sim.py --leak` drives it. The machine test's $C000 write and the cell probes already put back what they change | step 3, before the first write | 1 (with "every round"), or its own small phase |
| G4 | Several bits bad in every bank (M2: a 64Kx4 or 16Kx4 chip, N1). The tree's M3 rule is "the same single bit" | **M3 for the same bits, one or more, in every bank.** Its guide section says what that means per machine: one DRAM chip per bit on an 800XL, one chip per nibble on x4 boards, a data line or buffer on a 400/800 | spine 3, unchanged | 4 |
| G5 | A CPU that runs but computes wrong. No research row reports one; it is here because every later result rests on it | **Optional:** a registers-only check at the round's start (flags, add and subtract both ways, shifts, each branch both ways, the index modes against a ROM table), with its own code on every output. Small. Mike's call whether it earns its place | step 1, after the life sign | 4 |

**Should the suite's plan contain 6502 changes? No.**

- The suite's plan changes `tools/`, the catalogue, the report and the docs. `src/deadtest/` keeps one writer at a time: the phase plans.
- Phase 1 rewrites the round. A fix made on today's round by the suite's plan would be written twice (more "How the work is ordered", approach B, rejected for that reason).
- Mike's goal is not held up by this. A **red** goes to phase 0 at once as a fix task, since phase 0's rule already allows a change "where tested code is wrong". A **known gap** is handed to its phase as a ready RED check. A **design gap** becomes an amendment to the tree or the more design, with a phase, after Mike's word. G1 and G3 fit phase 1 and cost little; they are the two worth asking for first.

### 5. Where R1-R4 still fit

The four rules stay as the judge for every run, singles and combinations. They are restated in the tree's terms, and four are added.

| Rule | Was | In the tree's terms |
|---|---|---|
| **T1, no silent branch** | R1, no silence | For every active fault the dead test can see, every output that is still working carries that fault's own line by the deadline, and the round's finding is the one the branch table gives. Not "one named fault is enough": a second fault loses its line only where the branch table names the rule that takes it (for example `NOT TESTED: POKEY BAD`) |
| **T2, no branch reports healthy past a failed check** | R2, no false pass | No `PASS` or `OK` for a part with a visible fault; no pass page and no charge; the proving pages (more step 8) never follow a fault finding; nothing goes on by itself; after going on, test 1 gives no ROM verdict on RAM that failed. A line that says `BAD` means a red border and doom on every output, never green or the charge (the signals design's G10, `2026-11-30-signals-and-mister-fixes-design.md`): D3 built it for POKEY's timer 4 (FX1: the speaker's screen red, POKEY's code, never the charge) and for the suite after a chip fault (FX5: `RAM PASSED  <part> BAD`, the part's code, the final a fault, never `ALL PASSED`) |
| **T3, the round goes on** | R3, no unexplained stop | The round comes round at least twice. Every wait ends inside its limit. A RAM fault stops only the hand-over, never the round. The one allowed stop is the WSYNC write on an ANTIC that holds RDY, and it must come after the life sign |
| **T4, silent stays documented** | R4 | Unchanged. A step 0 branch must be silent on every output, and the foreword and N0 must cover it. If it starts to speak, that is a change to look at |
| **T5, no blame on a neighbour** | "misled" under R1 | A line never says `BAD`, `UNKNOWN`, `WRONG SET` or `UNSTABLE` for another part's fault (more's anti-goal; rules B3, RB3). A blamed part outside the branch's list is a failure by itself, whatever else was named |
| **T6, the order** | new | The finding is the first failed row of the spine among the active faults. With the PIA bad, the RAM rows are marked as not to be trusted, and the OS is not judged through it (D3's FX8: `OS        NOT CHECKED`) |
| **T7, the store is intact** | new | Where the PIA is good: S, DDRA, DDRB and the two bit 0s read at the end of every line as the RAM test left them (tree "Simulator: the checks"). No flow state sits in a chip under test |
| **T8, going on** | new | A press goes on exactly where the branch table says: fresh only, never with bank 1, zero page or the stack bad. **Interim until phase 1** (D3's FX2, ruling R42): with the PIA bad no press goes on, even a select fault with good RAM. **As built (the flow-first plan's Task 8):** the interim ended: with the PIA bad a fresh press goes on with bank 1 proved. **Task 9:** from the lines after the round too (a turn's fresh bit, Y bit 6; the console bank's routing) |

"A diagnosis" is now the branch's expected output: the line, the finding's code, and the outputs used. The guide section for that code must exist and start with its easiest check; `mktree.py`'s build checks own that part (tree "The source and the build"), and the suite checks only that the code on the outputs is the branch's.

### 6. What in the current design works against the tree

| # | In the design | Why it works against the tree | Change |
|---|---|---|---|
| 1 | Goal 3: every pair from a combinable set; "about 900" | a blind product; it repeats one fork and has no triples | Sets A, B and C of section 3 |
| 2 | R1: "One named fault is enough in a combination" | Mike: every failure is a new branch, and as much as possible is still tested without the sick part | rule T1 |
| 3 | R1, R3, Goal 8: "A RAM fault that halts the round"; "RAM-halt cases end at the halt" | not so. Mike: "we continue even with no ram we just are unable to continue in to the current diag tests." Today the rows and lines still come; only the hand-over stops | rule T3; every run lasts two rounds |
| 4 | The accepted list takes "PIA A1 broken from power-on showing the banks `BAD`" as a diagnosis | it passes a wrong diagnosis: the store was used before it was proved | class it a known gap, phase 1 (branch 4d) |
| 5 | "A diagnosis ... names a part" | too weak for "the most helpful information": it ignores the finding, the next check and the order | the branch's line, finding code and outputs; rules T5, T6 |
| 6 | Goal 2: singles' exact results "written from the user guide" | the guide describes today. Phase 1 rewrites the round and phases 2-4 the ROM lines, so about 100 exact expectations would break at each phase | each catalogue row holds **today's** expectation and the **planned** one, with its phase |
| 7 | Goal 7: a table of singles and a grid of pairs | it hides which branches no fault reached | the report's rows are the 65 branches, in the order of section 1, each with its drivers, its class and its diff against the last run. The combinations come after, by set |
| 8 | Non-goals: refresh faults are out of reach of the dead test | true of today's single RAM test; not of a round that tests the RAM again | design gap G3 |
| 9 | New fault models N1-N13 | no model for: ANTIC not there (WSYNC returning at once), SELECT or a stick held from power-on, a mixed PAL and NTSC pair, PORTB bit 0 or 7 stuck later in the run, part of an XL/XE OS chip not answering, a port A pin stuck, the data-in line held low, a paddle. More's "Models `sim.py` lacks" has them | add "ANTIC not there" now (branches 6b, 6j and Set B need it). List the others in the catalogue as "model comes with phase n", so their branches show as known gaps and not as missing |
| 10 | Goal 8: "each run ends once R1-R3 can be judged, which is one round plus the hold" | branch 3h and rule T3 need two rounds | two rounds for the proof; one round for the every-build set |
| 11 | The foreword opens with "Which chips can come out to narrow a halt" | Mike: easiest and most visual first, and assume nothing checked. Pulling chips is an OPEN step | put the table inside N0, after its LOOK steps. Keep its "No" rows (GTIA, ANTIC, the CPU, the MMU): they stop a user from pulling a chip that carries the clock |
| 12 | The MiSTer's tier 1 is ranked by risk | the witness should prove branches too | tier 1: one driver for each built branch the core can make, then Set C, then the silent ones (0b, 0c). Still at most 20; the 130XE configuration and "PIA out" on an XL/XE stay in it (Mike's answer 2) |
| 13 | Images: the standalone "is the image for the sickest machines" | today's 8K standalone has only step 3's branches and the screen and tones; the 8 Mbit has the tree | say so; the standalone's rows are the step 3 branches until phase 5 |

Nothing changes in: the two witnesses, the catalogue as the one source, the capture of every output in one record, Part B and its faults file, the documented-only list, and the anti-goals.

### 7. The later scope

After the dead test's elimination comes the diag's system validation: the full suite proves, with RAM and the stack, what the dead test only diagnosed (more "What Mike asked for" 3). The fault suite judges it in one place only: after a fault, the hand-over and test 1 must not call the machine healthy (branches 8a-8g, rule T2). A system burn-in beyond memory is later scope and is not designed here. In the order it is step 10, after the diag: the same checks run for hours, for faults that come with heat and time (research M9, A2 warm, P2). Two things in this design are made ready for it and nothing more. The fault models that start late (N10, and `--piaaat` as the pattern) are the burn-in's drivers. Branch 3h, "the result of each round is that round's", is the rule a burn-in would extend from one round to many.

## The chips that can come out (for the foreword)

| Chip | Out to narrow a halt? | Why (source) |
|---|---|---|
| GTIA / CTIA | No | It makes the CPU's clock: 3.58 MHz OSC in, fast Φ0 out to ANTIC (400/800 FSM May 1983, CTIA pin list; Sams 400, oscillator at CTIA pin 28; 800XL FSM pin lists) |
| ANTIC | No | Φ0 to the CPU; RAM refresh on a 400/800 (400/800 FSM ANTIC pin list; 400/800 SM, the CPU board chip list) |
| CPU, MMU (XL/XE), Freddie (XE) | No | Clock, decoding, RAM timing (research C1-C4, B1) |
| POKEY | Yes | Not on the clock, reset or decode path; the dead test reports on the speaker |
| PIA, 400/800 | Yes | Sticks and SIO control lines only |
| PIA, XL/XE | The OS ROM is still selected and the OS starts. **Not yet proven that it goes on to the cartridge**; the fault core's "PIA out" in XL/XE mode is the test (MiSTer list) | 3K pull-ups hold port B high with the PIA out: 800XL R88 (PB0, OS on), R85 (PB1, BASIC off), R87 (PB7, self-test off), schematic sheet ov36; the XE service manual the same; Altirra's manual: the pull-ups guarantee the OS ROM at reset. 1200XL: PB0 and PB7 only (no BASIC). 130XE: the bank bits are held high too, so the extra banks are off. The joysticks, SIO COMMAND and motor lines are lost (`pia-out-xlxe.md`) |
| RAM | Yes | The dead test runs with no RAM |
| 400/800 OS ROMs | All but the reset-path chip ($F000 on rev B) | Mike's 800 with the $E000 chip out |

## New fault models

Each new model cites how the fault looks electrically: a manual, a datasheet, or Altirra. A fault that can't be modelled accurately is "documented only", never guessed. "Sim" means `tools/sim.py`; "core" means the fault core (Part B).

| Code | Fault | Sim | Core | Source rows |
|---|---|---|---|---|
| N1 | Four bits at once (the 16Kx4 and 64Kx4 DRAMs) | `--stuck` takes a bit mask, or may repeat | a data-bit mask in place of one bit | M2 |
| N2 | A bit stuck on cartridge reads (a held bus, a blown pin) | new: a stuck bit by read source (cartridge, OS, all) | the stuck bit takes a read source | B3 |
| N3 | A cartridge line open, or a byte varying | new: a varying byte, a floating line | the cartridge byte exists; add an open line | R6 |
| N4 | The cartridge not seen (TRIG3 reads 0 on an XL/XE) | documented only: the simulator enters ($BFFE) and never runs the OS's path | TRIG3 bit 0 reads 0 | R7 |
| N5 | PORTB bit 0 held low (the OS ROM switched out) | documented only (the same reason) | the MMU sees PB0 = 0 | R5 |
| N6 | GTIA not there (every register reads empty, no picture, no speaker) | new | GTIA reads the empty bus, video blanked, CONSOL out muted | G1 |
| N7 | SEROUT dead (the serial text lost) | new | POKEY's serial out held | K2 |
| N8 | The XL/XE sound path dead (the words and the speaker lost from the TV) | new: an output switch | audio out muted | K3 |
| N9 | The video buffer dead (no picture, the chips fine) | new: an output switch | video out blanked | V2 |
| N10 | A RAM fault that starts warm (minutes in) | `--flaky` with a start time | the flaky RAM bit after N seconds | M9 |
| N11 | Supply noise: rare random flips on every read | new, at a rate | read-source-wide flips from an LFSR | P2 |
| N12 | RDY held after a WSYNC write (the CPU stops) | new | RDY held | C6 |
| N13 | Empty reads by machine: an XL's bus is pulled up ($FF); an XE's floats (varying). Today `sim.py --nopia` gives $D3 on an XL, which is 400/800 behaviour | the empty-read mode follows the machine | "Like hardware" split into XL and XE | the table's note; `pia-out-xlxe.md` |
| N14 | ANTIC not there: WSYNC returns at once, no DMA, no NMI, VCOUNT empty (branches 6b and 6j, and Set B need it) | new | ANTIC reads empty, RDY never held, video blanked | A1; tree-proof section 6, row 9 |

The other models the more design lists as missing are named in the catalogue as "model comes with phase n", so their branches show as known gaps, not as missing: SELECT or a stick held from power-on, a mixed PAL and NTSC pair, PORTB bit 0 or 7 stuck later in the run, part of an XL/XE OS chip not answering, a port A pin stuck, the data-in line held low, and a paddle.

Also scenarios for the existing models: RAM (stuck bit, bank missing, aliasing, refresh leak), OS ROM (out, flaky, aliased, swapped, mixed), POKEY (dead, timer 4, RANDOM), PIA (dead, A0/A1), GTIA collisions, ANTIC VCOUNT, empty reads.

**Documented only** (silent by nature; T4 scenarios with no simulator run, written in the foreword): no clock (C1-C3), a dead CPU (C4), reset (C5), power (P1-P5), the cartridge not seen (N4) and the OS ROM out by PB0 (N5) in the simulator, ANTIC's or GTIA's clock stage (C2).

## MMU faults and the 130XE's banking (added 2026-11-30)

Mike: "We didn't do a faulty mmu on the 130xe".

- **The gap.** The research's B1 (the MMU, C061618) and M8 (the 130XE's extra-bank select) are only covered through their effects, one at a time: a chip not answering, RAM missing, PB0 low (N5). A failing MMU on its own, and the 130XE's banking, have no model in the core. The simulator has `--xealias` and `--stuck xN` only.
- **The MiSTer is the 130XE witness** (Mike's answer 2), so these belong in the core first.

| Code | Fault (failing part) | What the CPU sees | What the dead test should give | Sim | Core |
|---|---|---|---|---|---|
| N15 | The MMU doesn't select the OS ROM ($C000-$FFFF minus I/O) | Empty reads where the OS should be; the reset vector is garbage | Silent (branch 0b), as `pb0.flt`, but by a different path | Documented only (no OS path) | OS-ROM reads become empty reads at the decoder's read source |
| N16 | The MMU doesn't select the cartridge (S5) | $A000-$BFFF reads empty, so the OS sees no cartridge and boots BASIC or the self-test | Silent for the dead test (it never starts); the guide's N0 covers "the cartridge isn't seen" | Documented only | Cartridge reads become empty reads |
| N17 | The MMU doesn't select I/O ($D000-$D7FF) | All four chips read empty; writes are lost | Z1, "ALL FOUR CHIPS READ BAD" (a planned branch); today, each chip's own line | `--nopokey --nopia` and the planned ANTIC/GTIA "not there" together | The four chips "not there" at once (N6, N14, plus POKEY and PIA out) as one option |
| N18 | The MMU selects two things at once (a fight): OS ROM and RAM in $C000-$FFFF, or BASIC and RAM in $A000-$BFFF | The read is the AND of both drivers (TTL: low wins) | ROM lines UNKNOWN/UNSTABLE in the range; RAM rows BAD where RAM shows through | New: AND the two sources | Only if cheap: AND with the RAM byte at that address needs a second SDRAM read; otherwise documented only |
| N19 | BASIC or the self-test ROM select stuck (PB1 or PB7 at the MMU) | BASIC always in or always out; the self-test ROM over RAM at $5000-$57FF | The RAM test's bank 2 BAD at $5000-$57FF (self-test in); BASIC's line in test 1 | New | Force PB1/PB7 at the MMU input, as N5 does PB0 |
| N20 | 130XE: an extra-bank select bit stuck (PORTB bit 2 or 3 at the bank logic) | Two extra banks answer as one | Not the dead test ($0000-$9FFF only). The suite's memory test: M5, "TWO OF THE EXTRA BANKS ARE ONE" | `--xealias` | Force the bank bit at the decoder |
| N21 | 130XE: the CPU or ANTIC access bit stuck (PORTB bit 4 or 5) | Extra RAM always or never in the CPU's window at $4000-$7FFF | The suite's memory test; the dead test's bank 2 if extra RAM is mapped in from power-on | New | Force PB4/PB5 at the decoder |
| N22 | 130XE: a data bit stuck in one extra bank | One extra bank BAD in that bit | The suite's memory test | `--stuck xN` | Extend the RAM stuck-bit fault to the extra banks |

- **Owner:** a fault-core "Part C" plan (MMU and 130XE banking), after Part B's hardware run (Task 9), with the simulator models in Part A.
- **The MiSTer list:** gains a 130XE block (N20-N22, run with RAM XL = 128K), next to the existing 130XE configuration check.

## Part B: the fault core (repo `mister-atari800-faults`)

**Timing** (my call): Part B's design and its simulation work start now. Its first Quartus build waits until Mike's basic check of the current fault core (fault-core plan Task 8, steps 1-7) passes, so Part B doesn't build on a core with an unknown fault.

**The faults file replaces the 16-bit two-slot config** with an independent field for each fault, so sets such as the four-fault over-voltage one fit.

- **A faults file.** A new menu item, "Load faults", is a file entry that is remembered (the core's `FC` kind, like the OS ROM files). It loads a small binary file (`.flt`) that sets any number of faults at once.
  - Mike: no interaction, so the chosen file reloads at every core start.
  - The menu's own picks still clear at core load, as before.
  - The core makes it visible that a faults file is active: the builder chooses between an info popup at load and a menu line.
  - An empty or missing file means no faults.
- **The file's format** is the builder's call. The rules:
  - It is versioned.
  - It has a magic number, so a wrong file is refused, not half-applied.
  - The PC tool `tools/mkfaults.py`, in the diag repo, writes it from the scenario catalogue, one file per core-capable scenario: `<scenario>.flt`.
- **New faults:** N1-N3 and N5-N13 from the table, with N4 too, since the core runs the real OS.
- **Limits:**
  - Block RAM is full (553 of 553), so the file loads into registers or logic RAM.
  - The menu's status bits are full, so no new menu options: the file is the only way in for new faults.
  - Logic has room: 54% of ALMs are used.
- **Safety:** faults change only what the emulated chips see. The HPS paths (SD card, saves, downloads) stay raw, as in the fault-core design's section 8.
- **Builds:** Quartus 25.1 from clean copies, with `pll_q25.qip` made in the copy (ruling FR14). Timing as in FR15/FR16: every constraint met.

## Approaches considered

- **Where the suite judges** (Mike chose C):
  - A: the simulator only;
  - B: the MiSTer only, by hand;
  - **C: both**, the simulator for every case and the MiSTer for the risky list.
- **How the core holds combinations:**
  - presets in the 8 spare chip codes (cheap, only 8 fixed, a rebuild to change);
  - **a faults file**, picked by Mike's ask for "a simple config file with no interaction" and by the full menu.
  Remembered across loads, and visible when active (my call; it overrides the clear-at-load rule only for the file).
- **How combinations are judged:**
  - hand-written expectations for every pair: about 900 of them, which nobody would keep right;
  - the rules R1-R4 plus output availability, as first drafted;
  - **the tree's branches, the chosen sets A-C, and the rules T1-T8**, with today's and the planned expectations per branch. Mike: "a diagnostic test tree like a process of elimination".

## Non-goals and anti-goals

- **Non-goals:**
  - modelling analogue faults: colour drift, hum, the RF stage beyond on/off;
  - modelling the clock, the CPU or power, which are documented only;
  - making the dead test detect what it can't by design, such as a dead sound path with the chips fine. (Refresh faults were listed here; design gap G3 shows a round that tests the RAM again can catch them.)
- **Anti-goals:**
  - **A suite that passes because it checks too little.** Every rule and every new model is shown failing on a deliberately broken build or model, as the task reviews have done.
  - **A suite too slow to run.**
  - **A guessed model presented as real.**

## Order and dependencies

- **No 6502 changes in the suite's plan** (tree-proof section 4). `src/deadtest/` keeps one writer, the phase plans, and phase 1 rewrites the round, so a fix made here would be written twice.
  - A **red** goes to the phase 0 ledger at once, as a fix task.
  - A **known gap** goes to its phase as a ready-made RED check.
  - A **design gap** (G1-G5) becomes an amendment to the tree or the more design, with a phase, once Mike agrees.

- **Part B** (the fault core) runs now, in parallel with phase 0. It's a different repo.
- **Part A** (the simulator suite, `mkfaults.py`, the foreword) is in the diag repo, so it waits until phase 0's implementer is done.
  - Its first task can start once Task 7 ends, or between tasks if Mike prefers.
  - Serial comes in when Task 6 lands.
- **The MiSTer list** runs once Part B's core is built, with the latest diag cartridge.

## Images and machines (my call)

- **Images:** the 8 Mbit cartridge (singles and the full matrix) and the standalone dead-test cartridge `diag-deadtest`, singles only. It ships too, has no words, and is the image for the sickest machines.
- **Machines:**
  - a 400/800 (NTSC, OS rev B) and an 800XL, for everything;
  - a 130XE, for N13 and the XE-only faults;
  - a 600XL, for N1's 16Kx4 case;
  - PAL, the XEGS and the 1200XL for singles only where a fault is specific to them.

## Left to the builder

- **The catalogue:** its format and file (Python data or TOML), and the scenario names.
- **The report's layout.**
- **The deadlines per output** under T1.
- **The pair set:** which catalogue entries are combinable. Each output-killer joins every pair.
- **The faults file's binary layout,** and how the core shows that it's active.

## Mike's answers (2026-11-29)

1. **What the suite is for** (asked: does the suite only measure, or also fix the holes it finds?):
   > The deadtest is able to run without the stack as far as possible to diagnose bad ram, bus stability and crc16 on roms. That is an important feature not to be overlooked and explains the linear branching code. The idea was a diagnostic test tree like a process of elimination before using resources with multiple paths for diagnostic output, then the diag does a real system validation, it could have an actual system burnin besides memory in a later scope. but the goal is the most helpful path to give the most information about a sick machine.

   He asked for Fable to work this out. The suite is to be organised as the proof of that tree: a process of elimination run before any resource is used, with several output paths. The no-stack, no-RAM constraint stands for everything in the dead test. A system burn-in beyond memory is later scope.
2. **The MiSTer's role:**
   > no not the mister, only for simulated faults and 130xe configuration. The actual pc2sio to putty.

   - The MiSTer is for the simulated faults and for the 130XE configuration (Mike has no real 130XE). It checks three outputs: the screen, the words, and the speaker.
   - Serial is checked on the real 800/800XL through the SIO2PC into PuTTY, at the console's 9600 baud. Mike wrote "96000 bps", read here as 9600, the rate already decided.
