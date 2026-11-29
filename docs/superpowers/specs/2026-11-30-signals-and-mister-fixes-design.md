# One signal grammar, and the fixes from the MiSTer fault run

Design, 2026-11-30. **A draft for Mike's approval: nothing here is built.** Mike ran the fault core `Atari800_Faults_20261128b` against the v0.16 cartridge and reported what each fault did. He closed with: "The audible and color code system could be improved with long short rising and falling sounds and beep counts more distinct tones or combos. With a careful double check and consolidation. I guess the no ram good this good that is only necessary there like we decided before. All speaking should be console speaker and sound voice, colors and tones. do some research and make it more logical and be sure to carefull match the documentation."

The evidence is in `.superpowers/sdd/2026-11-30-mister-findings/` (on disk, not in git):
- `REPORT.md`: one row per thing Mike reported (the coordinator saves it there; the synthesis step's tool refused to write a report file, so its text went back in that step's result);
- `signals-inventory.md`: every sound, colour, word and serial line the code makes today, with file and line;
- `signals-research.md`: what other machines' codes do and what the ear can tell apart, with its sources;
- `mike-addendum.md`: his second message.

Names used here: **D3** is the phase 0 fix-up plan, **D4** tree phase 1, **D7** tree phase 2, **D11** the deeper chip checks (N2), all from `docs/superpowers/plans/2026-11-29-gap-roadmap.md`. **fs** is the fault-suite design, **tree** the tree design, **more** the dead-test-more design. T1-T8 are fs's rules (fs section 5).

## Intent

The fault run showed three kinds of trouble.

1. **A few plain bugs.** The screen says `POKEY BAD` while the speaker plays the pass tune. A key can take a machine with bad RAM on to the tests when the PIA is out. A key with ANTIC's line counter stuck leads to a blank screen that never ends.
2. **Known gaps, met in person.** The PIA is used as a store before it is proved, so a PIA that is out makes the dead test thrash. With POKEY out the round stops at one line. Phase 1 already owns these. This design adds nothing to them but two rules and the checks that match what Mike saw.
3. **The signals have grown by accretion.** Two codes share a rhythm. A pass re-uses a fault's beep. One chirp has two meanings. ANTIC and GTIA share a code. On the suite's speaker every beep has one pitch. The guide is off in seven places.

So this design does two things: it fixes what must be fixed before v0.16 ships, and it sets **one grammar** for the four outputs (POKEY's sound, the console speaker, the colours, the serial text), with every code in one table that the code and the guide are both built from.

Mike: "do some research and make it more logical."

## Goals

1. **Every bug in section "The bug fixes" is fixed, each with a check that fails first.**
2. **No signal contradicts another.** If any line on the screen says `BAD`, the border is red and the opener is doom, on every output (fs rule T2).
3. **One grammar** (rules G1-G13) that every code follows: the dead test's, the suite's, the loaders'. The images with no room for all of it are named (see "Which images carry what").
4. **Every code is readable by rhythm alone**, since the suite's speaker has one pitch and a colour-blind eye can't tell red from green by hue.
5. **Both sound outputs carry every signal** where the code can do it: POKEY's voice and the console speaker. Mike: "All speaking should be console speaker and sound voice."
6. **Good-news words only with no RAM**, as decided before. With RAM the voice says the fault, or "dead test pass" once.
7. **One source file for the signals.** The tone tables in the code, the tables in the guide and the checks' expectations are all made from it, and the build stops when they differ. Mike: "be sure to carefull match the documentation."
8. **A flaky OS chip is called `UNSTABLE` with RAM too**, by a second pass with CRC-8. Mike asked for it, so it is built now unless he says "wait" (FX7, question 6).
9. **After a fault, the round still reports every other part it can.**
10. **The no-RAM rules hold** for everything the dead test gains (see "The no-RAM rules").

## Non-goals

- **No new tests.** The deeper chip checks stay with D11; the suite's PIA test stays with D11 and the burn-in. (FX5 runs the dead test's own quick chip probes a second time, in the cartridge's suite. It adds no new probe.)
- **No phase 1 work done early**, except one small gate (FX2) that closes a wrong hand-over. That gate is an interim rule and differs from fs branches 4a and 8e until phase 1: FX2 says how. FX4 (the display lists) is not in D3.
- **No change to the tree's elimination order:** the CPU, the bus and the cartridge, RAM, the store (the PIA), the ROMs, the chips, the outputs, going on (fs section 1).
- **No new colours** and no change of a colour's meaning.
- **No renumbering of the tests** (0 RAM, 1 ROMs, 4 PIA's family, 6 POKEY, 7 GTIA/ANTIC) unless Mike picks the alternative in "Approaches considered".
- **No byte-shaving of tested code** to make room. Where a format has no room (the 8K tapes), it keeps what it has and the guide says so.
- **No fault-core RTL change.** The core did what its menu says in every case examined.
- **Never a step that asks the user to pull or swap a chip.**

## The bug fixes

Each fix names the check that proves it. A check is written first and must fail on v0.16.

### FX1. `POKEY BAD` with the pass tune (timer 4 dead)

**Today.** With POKEY's timer 4 dead and good RAM, the screen shows `POKEY BAD: BEEPS ON THE SPEAKER` over a green border while the speaker plays the charge. The line comes from the show bank's probes (`src/deadtest/show.asm:94-95`). The tune and the border come from `ISFAULT` (`src/deadtest/framemac.asm:137-158`), which reads the RAM results and stage A's `R_ROMBAD` only. Stage A tests POKEY by its first probe, RANDOM and timer 1 (`src/deadtest/chips.asm:135-157`), never timer 4. Ruling R39 left `P_TIMER` out of stage A for v0.16 and sent timer 4 to N2 (the phase 0 ledger, `progress.md:268`; `final-rereview.md:33`). The behaviour is written down as accepted in `docs/DEVELOPMENT.md:529-531` and `:1812-1814`. The ruling's own text was not found in the ledger: R39 appears there once, in that one line. It breaks T2.

**The fix.** Reverse R39 with a new ruling.
1. Stage A runs `P_TIMER ch_pb` after `P_POKEY0 ch_pb` (`chips.asm:135`). The probe file is already in stage A (`stagea.asm:191`); stage A's RAM code has room (360 bytes free of $F00, `ramcode.asm:331-333`). The chips' row then says `POKEY BAD`, the verdict is `DEAD TEST -- FAULT`.
2. A guard for a POKEY that dies after stage A: on the way into the speaker loop with the RAM passed, set `R_ROMBAD` bit 3. `R_ROMBAD` is in the page of RAM stage B passed, and is read only when the RAM passed, exactly as `ISFAULT` reads it today. So the speaker's screen can never be green or play the charge.
3. The speaker's line and its code agree: doom, POKEY's code, the closer.

**Proof.**
- `spk-t4dead-pass` (`tools/deadtest.py:1002-1009`) is rewritten as `spk-t4dead-fault`: red border, doom, POKEY's code on the speaker, no charge pitch at any time.
- New static rule in `tools/deadtest.py --static`: no path from `spk_loop` reaches the charge's kinds.
- New `a-pokeydead` (the real OS, RAM good, `--pokeydead`): the chips' row, `DEAD TEST -- FAULT`, the tone counts, the words "pokey", "bad", the serial line `POKEY BAD`. This closes the cover hole: `--pokeydead` is used only with `--ram 0` today (`tools/deadtest.py:946`, `:1650`).

**Docs.** `docs/DEVELOPMENT.md:529-531` and `:1812-1814`; the guide's "With POKEY out" (`docs/USER-GUIDE.md:359-362`: drop "the charge on a pass"); more `:1876-1877`; fs branch 6g; the new ruling in the ledger.

### FX2. A hand-over with bad RAM when the PIA is out

**Today.** The gate "the RAM passed" reads its answer from the PIA: `RAMOK` reads DDRA and bit 0 of PACTL and PBCTL (`framemac.asm:163-178`); `sd_ff` reads PBCTL and PACTL bit 1 (`show.asm:609-618`). With the PIA out on a 400/800 every one of those reads is a random byte. A single simulator run (a scratch wrapper that gives `--nopia` the `--emptyread noise` bus; bank 1's bit 3 stuck at 0; OS $E000 flaky; a key held from 3 s; seed 3) handed over at 3.00 s, after the serial console had said `RAM: STACK BAD`. Seeds 1 and 2 stayed for 60 s. Mike's overvoltage file (PIA out, GTIA out, $E000 flaky, bit 3 stuck in every bank: fault core plan `2026-11-29-faults-partB.md:514`) "launched the validation suite". This is gap TR-03 (`gap-roadmap.md:207`) and it breaks T8: a press must never go on with bank 1, zero page or the stack bad.

**The fix (small, for D3): one gate, at the `handover` label.** Seven places in the show bank jump to `handover`, not two: `show.asm:129` (a key on a fault), `:416` (the pass hold ends by itself), `:433`, `:618` (`sd_ff`), `:842`, `:891` and `:931` (the speaker loop). The pass's own hand-over at `:416` needs no key, and it too rests on PIA reads, through `ISFAULT` (`framemac.asm:137-158`). So the gate goes in once, as the first thing at the label itself (`src/deadtest/main.asm:203`), and every way in passes it.

- **The check is the no-RAM round's PIA turn, as it stands** (`src/deadtest/romid/chips.asm:172-236`): DDRA and DDRB are given $55 and $AA, read back, then swapped. The control registers are **read only** (`PACTL AND #$2C` must be `$28`, and PBCTL the same). Nothing is written to a control register, so the cassette motor, the SIO command line and the bits that hold the zero-page, stack and flow flags are not touched.
- **Registers.** That check keeps DDRA and DDRB in X and Y and puts them back on every way out (`romid/chips.asm:189-190`, `:226-235`). At the press sites Y holds the frame state, with the "fresh press" bit (`show.asm:83-85`, `:122-129`), which is why the gate is not put there. At `handover` all three registers are free: the label loads A and X at once and never reads Y (`main.asm:203-212`). Stage A's version of the check is not the model: it keeps its values in RAM (`chips.asm:171-174`, `:203-206`).
- **It keeps the no-RAM rules:** no RAM, no stack, straight-line code with no loop to count, and the store's two registers put back.
- **On a fail: no hand-over.** The code goes to the no-RAM round (`rid_go`, `show.asm:677-680`), which already runs the PIA's turn and names the PIA on the screen, in words and on serial. The builder confirms that entering that round with RAM present is sound. If it is not, the fallback is to stay in the show round with the keys row saying the PIA is bad and no key goes on.
- **The odds.** A random bus passes only if six reads all match: two of three bits and four of eight bits, about one in 2^38.

**This is an interim rule, and it differs from the fault-suite design.**
- fs branch 4a says "any key still runs the tests" and, after phase 1, "a fresh press goes on" (`2026-11-29-fault-suite-design.md:197`).
- fs branch 8e, "The PIA dead", says "a fresh press goes on; with no press it never does" (`:262`).
- fs rule T8 says a press goes on "exactly where the branch table says" (`:369`).

FX2 says instead: with the PIA bad at the press, never go on, even for a select-line fault with good RAM. The reason: until phase 1 the RAM results live in the PIA, so with the PIA bad the RAM is not proved, and T8's other half ("never with bank 1, zero page or the stack bad") can be kept no other way. When phase 1 stops storing RAM results in the PIA (D4 Tasks 2a and 2b), the gate goes and 4a and 8e hold as written. Whether Mike accepts the interim rule is question 5.

This is the gate only. The whole cure is phase 1's: the PIA proved before the RAM test, and nothing stored in a PIA that fails. Phase 1's `P_PIA` replaces the gate.

**Proof.**
- First the simulator: `--nopia` reads the machine's empty bus, as `--nopokey` already does (`tools/sim.py:641-644`). This is phase 1 Task 2a step 1 (gaps M0-23, FM-N13), pulled forward.
- New `go-nopia-noise` (RAM good and RAM bad; `--nopia --emptyread noise`; 12 seeds; a key held, and keys pressed fresh): no `hand-over at` line in any seed.
- New `go-nopia-pass` (the same, no key, RAM good): the pass's own hand-over at `show.asm:416` doesn't happen either.
- New `go-pia-ok` twin: with a good PIA and a chip fault, a fresh key still goes on (so the gate doesn't shut the working case).
- The checks `c-pia-a0`, `c-pia-a1`, `c-pia-a1h`, run again with a key: under the interim rule none hands over. For the A0 case that is a change from fs 4a; the checks and the fs rows say "interim, until phase 1".
- A static rule: every `jmp handover` lands on the gate, nothing jumps past it to the code behind it, and the dead test reaches `$BFE0` only through `handover`.

### FX3. The suite hangs on a stuck VCOUNT

**Today.** With ANTIC's VCOUNT stuck and RAM good, any key goes on from the chip fault. The suite's frame wait has no count (`src/system/common.asm:134-142`):

```
vsync	lda VCOUNT
	cmp #124
	bcc vsync
vs_2	lda VCOUNT
	cmp #124
	bcs vs_2
	rts
```

Stuck at 0 it never leaves the first loop, stuck at 200 never the second. The simulator ends at PC $B67F and $B684, inside it. Callers: `t_kb.asm:90`, `t_con.asm:19`, `t_joy.asm:25`, `t_pad.asm:29` and `:123`, `common.asm:172` and `:620`, `cart/hello.asm:105`. Other bare VCOUNT waits: `tape2/main.asm:610-613`, `:1277`, `:1306-1309`; `t_gtia.asm:87`, `:102`, `:123`; `t_gtia2.asm:116`, `:133`. The suite's own picture check fails too (`src/common/display.asm:38-50`, `:76-83`), so it runs with no picture: borders and beeps only.

**The fix.**
1. `vsync` gets a count, paced by WSYNC as the dead test's `WAITVC` is (`framemac.asm:43-60`): at most 256 tries of two lines on each side, then on, with a flag that says the frame clock is missing.
2. The other bare waits get the same count. The GTIA/ANTIC test's waits are Mike's to try (test 7).
3. With the flag set, a test that needs frames says so on its result line (`NO FRAME CLOCK`) and fails; it never waits for ever.
4. This is the suite, with RAM: a counter in RAM is fine. Each format carries the change only where it has the code and the room.

**Proof.** New `carttest.py` checks `vc-stuck0` and `vc-stuck200` (`--vcountstuck 0` and `200`, keys at 25, 100, 110, 120 s): the suite reaches its end or a named stop, and the keys at 110 and 120 s are seen. A static rule: no loop in `src/system` or `src/common` reads VCOUNT without a counter in the loop.

### FX4. Display lists that never end (waits on Mike's answer; not in D3)

**Today.** The frame kernel points ANTIC at a row fragment at each row. A fragment is four bytes (`$42 lo hi $00`), back to back, with no end of its own: ROM fragments at $B600-$B64F are followed by an unused table (`01 E0 04`, which ANTIC reads as "jump to $04E0"); stage A's RAM fragments at $07C0-$07D7 are followed by leftover bytes that send ANTIC to $2322 and from there into the OS font. With VCOUNT stuck the kernel re-points ANTIC only every 25 to 40 lines, so ANTIC runs off the end and reads RAM, the font and chip registers as a display list. Any ANTIC fetch in $D500-$D5FF sets the MaxFlash bank or switches the cartridge off under the CPU (`cart_logic.vhd:621-628`; the core's decoder treats ANTIC's address as the CPU's, `address_decoder.vhdl:710-714`).

**This is not a proved cause, and it is not the simplest reading of Mike's "crashes" and "freezes".**
- **The simplest reading is FX3.** A key after "antic bad" hands over, and the suite's `vsync` never returns (`src/system/common.asm:134-142`). That is proved, at both stuck values. If Mike pressed a key before the freeze, his crash is FX3 and nothing here is needed to explain it (question 3).
- **ANTIC itself is not broken by the fault.** The fault changes only what the CPU reads at $D40B (`fault_inject.vhd:799-800`, `:822-829`). So stray fetches need the kernel to be late, not ANTIC to be wrong.
- The byte walk reached the PIA's and GTIA's pages within a few instructions but not $D5xx in 4,000 instructions with the rev B OS.
- The simulator has no ANTIC fetches, so it can't show it either way.

**The fix, if Mike's answer points here** (he pressed nothing and it still froze). It goes with D4 Task 3, where the frame probe drops to the plain show when ANTIC's clock is out. It is not a small gate: it changes every row fragment in ROM and in stage A's page, and it needs the simulator's ANTIC walk, which is D2 work.
1. Every row fragment, in ROM and in stage A's RAM rows, ends with a jump-and-wait to a blank list in ROM (six bytes a fragment, not four).
2. The pointer's two bytes are written where a fetch between them is harmless (both values' mixed address is inside the same closed table).
3. The simulator walks ANTIC's display list each frame as bus reads: a fetch outside ROM and proved RAM is reported, and one in $D5xx switches the bank.

**Proof.** A static check in `tools/deadtest.py`, **for a good PIA only**: from every pointer the dead test writes to DLISTL/DLISTH, every byte ANTIC can reach is a display-list byte in ROM or in stage A's proved page, and no address is in $D500-$D5FF. It can't be proved for a bad PIA: `OSROW` points ANTIC into RAM chosen by a PIA read (`frame.asm:28-41`), and with the PIA out that page may never have been filled. That case is FX2's and phase 1's (no row drawn from a page picked by an unproved PIA). New `wait-vc0-closed` and `wait-vc200-closed`: 110 s, the simulator's ANTIC walk reports no stray fetch. On the MiSTer: VCOUNT stuck at 0 and at 200, no key touched, 2 minutes each, the words still coming.

### FX5. `ALL PASSED` after the dead test said a chip is bad

**Today.** After `GTIA BAD`, `ANTIC BAD` (VCOUNT tops at 128) or `POKEY BAD`, a key goes on and the suite's RAM summary says `FAILURES: 0`, `ALL PASSED`, with the charge. The suite's own picture check wants only a VCOUNT minimum under 10 and a maximum of 100 or more (`src/common/display.asm:76-83`).

**The fix.** A chip the dead test called bad is a fault in the suite too: red, doom, the chip's code (G10, fs rule T2). An earlier draft showed `RAM PASSED  DEAD TEST: POKEY BAD` over a steady yellow border with the "not complete" notice. That broke G10 in the very fix meant to stop a false pass, so it is gone.

**How the suite knows.** Not by a carried byte. The bank's tail at $BFE0 loads X and uses A (`src/cart/romsum.asm:11`), and the suite's first act is its own RAM test, about 15 s under a yellow border (hand-over at 25.01 s, the charge at 40.2 s). Where a byte would live across that test was not confirmed. Instead **the cartridge's suite runs the dead test's four quick chip probes again**, after its RAM test and before its summary: GTIA's collision, VCOUNT's top, POKEY's RANDOM and timers, the PIA's cross-check. That is this design's own rule: answered by running the probe again, never by a remembered flag. Cartridge only: its banks are free; the RAM formats keep what they have and the guide says so.

With a probe failed:
- the summary's last line reads `RAM PASSED  POKEY BAD` (the part's name), never `ALL PASSED`;
- the border is red and the sound is doom, the chip's code (rows 26-29) and the closer; never the charge, never the notice;
- the final result is a fault.

**Proof.** `carttest.py`: `ho-gtiadead`, `ho-vctop128`, `ho-pokeydead` (a key at 25 s): the summary never contains `ALL PASSED`, the border is red, doom and the part's code play, the charge's rhythm never plays, the part is named. A twin with no fault: `ALL PASSED` and the charge, as today.

### FX6. Doc rows that promise what the default core doesn't do

Words only. In the fault core's `docs/faults-design.md` section 11.3 (the fault core's doc carry, which the gap roadmap calls step F1; this design's own fixes are FX1-FX7 so the two don't collide):

| Row | Says today | Should say |
|---|---|---|
| PIA out (`:1204`) | "PIA BAD; the bank rows may be wrong" | on a 400/800 with "Empty reads: Like hardware": the zero page and stack rows flicker, the code restarts, nothing is named, until phase 1 |
| OS $D800 / $E000 chip out | `NOT THERE`, "ROM not there" | that only with "Empty reads: Last bus byte"; with the default, `UNKNOWN`, "ROM bad" (with FX7 built: `UNSTABLE`) |
| OS $F000 bit flaky, OS $D800 bit flaky | no row | a row each; $F000 is silent on the core, as "chip out" is |
| PIA A1 at 0 / at 1 from 30 s (`:1227`) | the no-RAM result only | a with-RAM row: "the dead test passes and hands over at about 17 s, so nothing shows; set RAM fault: Bank missing, All to see it" |
| VCOUNT stuck at 0 / at 200 (`:1208-1209`) | "rows out of place" | junk in mixed modes; after a key the suite has no picture |

## The signal grammar

### The rules

| # | Rule | Why |
|---|---|---|
| G1 | **Rhythm carries the message. Pitch and colour repeat it.** Every code can be read from counts and lengths alone | the suite's speaker has one pitch (`src/common/report.asm:63-83`); pitch register alone is the ear's weakest cue; hue alone fails a colour-blind eye |
| G2 | **No two messages share a rhythm** | today "1 long 3 short" is bank 1 bit D2 and also "an OS chip" (`show.asm:209-225`, `:304-306`) |
| G3 | **Rising is good. Falling is a fault. Level is a notice** (not complete; look at the screen). A fast downward glide, the pew, is an input held | the convention users know: this project's own charge and doom |
| G4 | **One sentence for every code:** the opener (the verdict), **where** in long low beeps, **what** in short high beeps, the closer, a long silence, again | IBM's long and short; Apple's long gap |
| G5 | **No count above 4 in one run.** A bigger number is played in fours with a gap: 7 is four, a gap, three | counting falls off past 4; today POKEY is six long beeps and ANTIC seven |
| G6 | **Three lengths for the counted beeps, 1 : 3 : 6** (0.2 s short, 0.6 s long, 1.2 s closer) and **three gaps, 1 : 3 : 7** (0.2 s inside a group of four, 0.6 s between groups of four inside one number, 1.4 s between where and what, before the closer, and after doom). The tunes (the charge, doom, the notice, the chirp, the pew) have lengths of their own; the 1.4 s gap fences them off from the counts | Morse's spacing; a 1.2 s closer can't be taken for a "where" beep at one pitch; today doom's 0.9 s last note is 0.41 s from the first long beep, so at one pitch "doom, 1 long" can be counted as two longs |
| G7 | **Every sound on both outputs at once, where the code can do it:** POKEY and the console speaker | Mike's words; today the dead test with POKEY good never touches the speaker (`show.asm:373-390`) |
| G8 | **One word for one result** on the screen, in the voice and on serial | today the no-RAM screen says `OK` and the voice "pass" for the same chip line. With RAM the chips' row says `OK` too (`stagea.asm:183`); whether it changes with the rest is question 9 |
| G9 | **Good-news words only with no RAM.** With RAM the voice says the faults, or "dead test pass" once. The chips' good results stay on the screen and silent | Mike: "only necessary there like we decided before"; it is what the code does today |
| G10 | **A fault is never green and never plays the charge.** A line that says `BAD` means a red border and doom, on every output | FX1; fs rule T2 |
| G11 | **One file makes the code's tables, the guide's tables and the checks' expectations**, and the build stops when they differ | Mike: "carefully match the documentation" |
| G12 | **Every failed part is signalled, not just the first** (see "Loop the other chip tests after a fault") | Mike: "report what it can"; fs rule T1 |
| G13 | **Several faults: each is a whole item with its own closer.** Doom once, then for each item: marker (if any), where, what, the closer. The 0.6 s gap is used only inside one number. The suite plays at most four items a round; the screen has the rest | today the suite plays every bad bit and every bad bank 0.8 s apart (`report.asm:150-268`). With one gap for two jobs, bit D4 alone (4, gap, 1) would sound like bits D3 and D0 (4, gap, 1) |

### The alphabet

| Element | POKEY (voice 1) | Console speaker | Length | Used as |
|---|---|---|---|---|
| Short | 888 Hz (RAM), 666 Hz (chips) | a short beep | 0.2 s | "what", counted |
| Long | 438 Hz (RAM), 330 Hz (chips) | a long beep | 0.6 s | "where", counted |
| Closer | 220 Hz | a very long beep | **1.2 s** (today 0.6 s) | the end of a code |
| Blip | 780 Hz | a tick | **0.1 s** | the chip marker (two blips) |
| The charge | 390, 524, 666, 780 Hz | four beeps, three short and one long | 0.11, 0.11, 0.11, 0.33 s | a pass |
| Doom | 262, 262, 185 Hz | two medium beeps and a long one | 0.24, 0.24, 0.90 s, then **1.4 s of silence** (today 0.41 s) | a fault |
| The notice (dah-di-dah) | 524 Hz, level | long, short, long | 0.6, 0.2, 0.6 s | a notice: not complete |
| The chirp | a rising sweep, 395 Hz to 1.45 kHz | three ticks | 0.15 s | alive |
| The pew | a falling glide, 1.9 kHz to 250 Hz, three times | three falling buzzes | each quicker | an input held |
| The typing | nine noise clicks, unevenly spaced | nine clicks | | a cartridge in the way |

The dead test's own speaker loop keeps the tune's pitches (`show.asm:766-803`), so there pitch is a second cue on the speaker too. The suite's speaker stays at one pitch, about 980 Hz; G6's lengths make that enough.

### Every code, in one table

"Sp" is the console speaker. "Ser" is the serial text, the dead test's only (the suite has no console). A row's colour is the border.

**Fixed signals.**

| # | Meaning | Sound (POKEY and Sp) | Colour | Words | Ser | Who | Change from v0.16 |
|---|---|---|---|---|---|---|---|
| 1 | Alive: the program runs | the chirp | green, then yellow | - | `DEAD TEST Vx.xx` (dead test) | suite and loaders. The dead test makes no sound at start (inventory 3a) and this design adds none: its first sound is its verdict | the speaker's three ticks added |
| 2 | Testing | silent | steady yellow | - | - | suite | none |
| 3 | A pass | the charge (twice for the final pass) | green, bright flash per note | "dead test pass" once (dead test) | `DEAD TEST -- PASS` | all | none |
| 4 | That many passed, after the charge | one **short high** beep per bank or test (780 Hz, 0.2 s) | bright green flash | - | - | suite | was a 438 Hz 0.6 s beep, the fault's "where" beep. The suite repeats these every 5 s with no charge (`report.asm:333-353`), so "two passed" is two short beeps: the notice (row 7) is long, short, long so the two can't be mixed up at one pitch |
| 5 | A fault: a code follows | doom | red, bright flash per note | the fault's phrase after the code (dead test) | `DEAD TEST -- FAULT` | all | none |
| 6 | The end of a code | the closer, 1.2 s | bright red flash | - | - | all | was 0.6 s |
| 7 | Not complete: nothing failed, but not every test ran, or a count was skipped. Never used when a chip is bad (FX5) | the notice: long, short, long, level | steady yellow | - | - | suite | was the chirp, which meant "alive" too |
| 8 | A cartridge in the way | the typing | white flash per click, steady white | - | - | suite | the speaker's clicks added |
| 9 | An input held at start | three pews | orange flash, near black between | - | - | suite; the dead test in phase 1 | the speaker added in the dead test's |
| 10 | Waiting for an answer | the sound being asked about, or none | purple; black after the answer | - | - | suite | none |
| 11 | Too little RAM for this tape | 220 Hz, 0.6 s on and 0.6 s off, for ever | red | - | - | tapes | the speaker where the format has room |
| 12 | A disk sector won't read | 220 Hz, steady, until a key | red | - | - | boot disk | the speaker where there is room |
| 13 | The menu | silent | black | - | - | suite | none |
| 14 | A memory-test pass finished | the charge's first note | green flash, then green, yellow (an intermittent error seen) or red (a solid one) | - | - | memory test | none |

**Codes.** Each is: doom, 1.4 s, [marker], where, 1.4 s, what, 1.4 s, the closer. With several faults, each is an item with its own closer (G13). The dead test then speaks the phrase, waits, and plays the round again. "4+2" is four long beeps, 0.6 s, two more.

| # | Fault | Marker | Where (long) | What (short) | Phrase (dead test) | Screen line | Ser line | Change from v0.16 |
|---|---|---|---|---|---|---|---|---|
| 20 | RAM bank n, bit Dd | none | n (1-3; the suite 1-8, above 4 as 4+n) | d + 1, in fours (D4 is 4+1) | "bank n bit d bad" | `BANK n ... BAD`, a box on the digit | `RAM: BANK n BAD, BIT d` | the grouping; in the suite each bad bit is its own item (G13) |
| 21 | Bank 1, no RAM | none | 1 | **none**: the closer follows at once | "bank one no RAM" | `BANK 1 ... NO RAM` | `NO RAM` | was 1 long 1 short, the same as D0 bad. Shares its rhythm with rows 24 and 31 on purpose (below) |
| 22 | Zero page bad | none | 1 | its bit + 1 | "zero page bad" | `ZERO PAGE  BAD` | `RAM: ZERO PAGE BAD` | the grouping only |
| 23 | Stack page bad | none | 1 | its bit + 1 | "stack bad" | `STACK      BAD` | `RAM: STACK BAD` | the grouping only |
| 24 | The loaded image failed its checksum | none | 1 | none | - | - | - | none (it already has no "what"). Shares its rhythm with row 21 on purpose (below) |
| 25 | An OS chip | blip-blip | 1 | **the part:** 1 $C000, 2 $D800, 3 $E000, 4 $F000 | with RAM: "ROM bad", "ROM not there", "E unstable"; no RAM: the part's letter and its result | `OS $E000   UNKNOWN`, `NOT THERE`, `UNSTABLE`, ... | the row as shown | was 1 long 3 short for any part |
| 26 | The PIA | blip-blip | 4 | 1 | "P I A bad" | `PIA BAD` (no RAM: `PIA  BAD: REGISTER SELECT` where it applies) | the row | the marker |
| 27 | POKEY | blip-blip | 4+2 | 1 | "pokey bad" | `POKEY BAD`; on the speaker's screen `POKEY BAD: BEEPS ON THE SPEAKER` | the row (none when POKEY can't send) | grouped; the marker |
| 28 | ANTIC | blip-blip | 4+3 | **1** | "antic bad" | `ANTIC BAD` | the row | grouped; the marker |
| 29 | GTIA | blip-blip | 4+3 | **2** | "G T I A bad" | `GTIA BAD` | the row | was the same code as ANTIC |
| 30 | Test 1 (the suite's ROM test), item i | blip-blip | 1 | i, in fours | - | `TEST 1 FAIL, ITEMS ...` | - | the marker, so it differs from "bank 1 bit" by rhythm. Shares row 25's shape (below) |
| 31 | The final result, RAM: bank n bad | none | **n** (above 4 as 4+n) | **none**: the closer follows at once | - | the results page | - | was one long, then each bad bank's number in shorts, so bank 3 bad was "1 long 3 short", the same as row 20's bank 1 bit D2. Now long says where, as everywhere else. One item per bad bank (G13) |
| 32 | Tests 2-7 failed | - | doom only, no code | | - | the test's result | - | none |

The marker is two blips, 0.1 s each, 0.1 s apart, 0.4 s before the first long beep. It says "a chip, not RAM". (An earlier draft had 0.07 s blips, under the research's own floor of 0.08 s, `signals-research.md` 2.5.) The marker is the only thing between the PIA's "4 long, 1 short" and the suite's "bank 4, bit D0", and between POKEY or ANTIC and banks 6 and 7. So it is on Mike's listening list (question 15). If he can't hear it every time, the renumbered set in "Approaches considered" needs no marker.

**Rows that share a rhythm on purpose.** G2's check lists these as one message each and fails on any other match.
- **Rows 21, 24 and 31 (for bank 1): "n long, no short, the closer"** means "all of n is bad, no bit named". Row 21 is the dead test's, row 24 a loader's, row 31 the suite's final result. They never play in the same program.
- **Rows 25 and 30: marker, 1 long, n short** means "the ROM test, item n": the dead test's OS part and the suite's test 1. That holds only if the signals file gives both the same numbering. Whether test 1's item numbers match the parts 1 to 4 was not checked here. If they don't, row 30 needs a different "where" count and the check will say so.

**What G2's check must try,** besides every pair of rows: bit D4 alone against bits D3 and D0; every set of two bad banks; the PIA, POKEY and ANTIC against the suite's banks 4, 6 and 7 bit D0 with the marker taken out (it must then fail, which proves the marker is what tells them apart); "n passed" for n from 1 to 8 against the notice; doom and one long against two longs.

**The phase 1 finding codes** (more "The sound": families up to 11; the phase 1 plan's 12 long and 1 short for the CPU, and "n long and 9 short" for RAM that forgets) follow G5 when they are built: twelve is three groups of four, nine is 4+4+1. Whether they should become two small digits instead is an open question.

### The colours

Every colour and its meaning stay. Two small changes, and one thing left alone.

| Change | Why |
|---|---|
| The red flash stays `$38` and steady red `$34` (no change) | an earlier draft moved the flash to `$36`, so that no red shared a brightness with a green. That left the flash one brightness step above steady red, of 8 steps (`signals-research.md` 2.6): the hardest flash to see, just where a black-and-white or colour-blind viewer is told to read the flash. So the two-step flash stays. Steady green and the red flash still share brightness 8; that is accepted, since a flash is not taken for a steady colour. Mike looks at it on the 800. The other choice, if he wants the brightnesses apart: steady red `$32` with the flash at `$36` |
| The speaker's screen follows G10 | FX1 |
| The guide's colour table gains a brightness column and the line "on a black-and-white or mis-tuned screen, read the flash and the text, not the colour" | hue depends on the TV; brightness survives |

The dead test's rows already carry a word (`OK`, `BAD`, `NO RAM`) and a shape (the bit boxes), so none depends on colour alone.

### The words

| Result | Screen today | Voice today | Proposed, all outputs |
|---|---|---|---|
| A chip line passed (no RAM) | `OK` | "pass" | `PASS` on the screen and serial too. The ROM lines already say `PASS`; no new word file |
| A chip not checked | `--` | "not checked" | `NOT CHECKED` if the row has room, else `--` stays and the guide says what it means |
| A fault with RAM | as now | as now | none |
| Good results with RAM | on the screen | silent | none (G9) |

With RAM the chips' row says `OK` (`stagea.asm:183`). If `PASS` is the one word, that row changes too, if it fits: `ANTIC PASS GTIA PASS POKEY PASS PIA PASS` is 40 characters with single spaces, the whole width of the screen, so it is tight and the builder checks the real row. If Mike would rather keep `OK` there, then `OK` is the one word on every screen and the voice's "pass" is its spoken form. Question 9.

The tree design's goal 1 says "Every result is shown and spoken, every round, on every machine" (`2026-11-26-deadtest-tree-design.md:97`). It gains a line: "with RAM, good results are shown, not spoken."

### Both outputs at once

| What | How | Cost and risk |
|---|---|---|
| The suite's beeps | already on both | none. Optional later: three speaker pitches from the tone table; not needed with G6 |
| The dead test's beeps, POKEY good | in phase 1's plain show the CPU is free during a note: the counted tone loop the speaker loop has today sets POKEY's tone and flips the speaker at the same pitch. In the kernel show the flip can come only at row syncs: a rough buzz, good for counting | changes phase 1's sound steps from a fallback chain (words, then tones, then the speaker: gap T1-5) to "always both". The plan is edited before it is built |
| The dead test's words | in the word player's page loop, after each sample goes to AUDC1, its top bit goes to CONSOL: two instructions a sample, A only | about 10 bytes a page loop, about 6 KB over the 26 word banks; each bank's free room is checked by the build |
| Quiet between syllables | the word files are made with near-middle samples pinned to 7, so the top bit doesn't chatter in a silence | a tool change (`tools/mkwords.py`) and new word files; no code |
| Words when POKEY is out | the word player is timed by ANTIC's line sync (`speak.asm:49-78`), not by POKEY. So the plain show can speak on the speaker alone; its key check reads SKSTAT, which is skipped when POKEY failed its probe | phase 1's plain show |
| On an XL/XE | the speaker is mixed into the TV sound with POKEY, so the one-bit copy will roughen the voice | to be heard on the 800XL first. If worse: both only on a 400/800, or only when POKEY's probe fails |

**Is speech on a one-bit speaker realistic?** Probably understandable, certainly ugly. For it: speech cut to two levels kept 50 to 90% of its words in the classic tests; this is a closed list of 32 words printed in the guide; and the suite's fifth "hello" in test 6 already plays this way (`src/cart/hello.asm:184-195`). Against it: the 400/800's small speaker, and short words that differ mostly in consonants ("C", "D", "E", "bit", "bad"). The steps, cheapest first:
1. Mike listens to the fifth "hello" in test 6 on the 800 and the 800XL. No build.
2. One experiment build with the top-bit write and the pinned word files (the gap roadmap's D20, pulled forward).
3. If the letters can't be told apart on the speaker: "charlie, delta, echo, fox" for C, D, E, F.

**If Mike says no to speech on the speaker,** the beep code is the speaker's whole message. That is why every code above is complete by rhythm alone, down to which OS chip, and ANTIC against GTIA.

### One file for the signals (G11)

A new source, `src/common/signals.txt` (the name is the builder's), one row per signal and code: its id, meaning, element list, colour, phrase, screen text, serial text, and which images carry it. From it the build makes:
- the tone tables (`tt_frq`, `tt_len` in `src/common/report.asm:44-60` and the dead test's copy, `src/deadtest/show.asm:38-53`);
- the guide's "Colours" and "The beep code" tables and the dead test's code table, between markers in `docs/USER-GUIDE.md`;
- the expectations `tools/deadtest.py` and `tools/carttest.py` test the sounds against.

A build check fails when the guide's tables differ from what the file gives, and a static check proves G2: no two rows have the same rhythm, except the pairs named above as one message.

**Which images carry what.** The standalone 8K dead test (`carts/diag-deadtest.car`) shares the tone logic but has no speaker and no words (`show.asm:19-21`), and no room even for counted waits (`framemac.asm:7-9`). The 8K tapes are as tight. The rule for them:
- they take what is table data (the closer's length, the 1.4 s gaps, a code's counts) if the image still fits with no tested code shaved;
- what needs new code (the marker, the groups of four, if the builder finds they do) they don't get, and they keep v0.16's code for that row.

The signals file's "which images carry it" column says so per code. The guide prints a line from it ("on the standalone dead test and the 8K tapes: ..."), and `README.md:23` ("the same tests, screens, colours and beeps") is reworded if any image differs. "One grammar" then means one table with its exceptions named, not that every image plays every code.

## FX7. The with-RAM CRC-8 second pass

Mike: "crc32 should also do a 2 pass crc8 to report unstable like the no ram, sounds, lines exist."

**Status: built now, in D3, unless Mike says "wait".** He asked for it in so many words. "Wait for D4 and D7" is his option (question 6), and the CRC investigation recommended it. Two things he should know before choosing:
1. **The code lives one phase.** It adds about 180 bytes of ROM-verdict code that rests on RAM. fs lists exactly that as what his rule 9 removes in phase 1 (`2026-11-29-fault-suite-design.md:123-125`).
2. **The method is not the no-RAM reader's.** That reader finds `UNSTABLE` by reading each byte twice in a row (`romid/logic.asm:113-121`). Two CRC passes are about a quarter of a second apart. So a fault that changes slowly could be `UNSTABLE` with RAM and a wrong-CRC name with no RAM, and one that flickers fast but rarely could go the other way. Phase 2's double read of every 2K ends the difference.

**Today.** With RAM, stage A reads each OS chip once into a CRC32 (`src/deadtest/ramcode.asm:52-84`, the loop at `:199-229`). A chip whose CRC matches nothing is `UNKNOWN`; there is no "unstable" result (`:249-253`). So a flaky bit at $E000 is `UNKNOWN`, "ROM bad" with RAM; `UNSTABLE`, "E unstable" with no RAM (`romid/logic.asm:113-121`); and `UNSTABLE` in test 1 (`src/system/t_rom.asm:15-33`). A chip that is out, on the core's default random bus, is `UNKNOWN` too, where the fault core's doc promises `NOT THERE`.

**The design.**
1. On the first read of a chip, a CRC-8 is worked out beside the CRC32, from the same bytes.
2. Then a second read of the same chip, by CRC-8 only.
3. If the two CRC-8s differ, the chip's name number is a new one, `$FD`, **unstable**, and the CRC32 is not looked up or shown (it means nothing).
4. `$FD` shows `OS $E000   UNSTABLE`, letter for letter the no-RAM line (`romtext.txt:150`, `:167`, `:194`); serial sends the row as shown (`conbank.asm:77-93`); the voice says the part's letter and "unstable" with words already in the word banks (`words.txt:35`); the code is row 25's.
5. **Unstable is found before not there.** A chip out on a random bus then reads `UNSTABLE`, which is true of what the CPU sees and matches the no-RAM line for the same fault.
6. Cost: about +0.25 s on a 400/800 and +0.5 s on an XL/XE; about 180 bytes of stage A's RAM code, of 360 free (`ramcode.asm:331-333`). The CRC-8 table is read from the cartridge's ROM, not built in RAM (whether the no-RAM reader's table can be shared in stage A's bank is left to the builder; if not, a table-free CRC-8 costs time, not RAM).
7. All state is in the page stage B passed, as stage A's is today. In the bank-2 build the second read's loop stays below $5000 (`ramcode.asm:230-233`).

**How it ends.** Phase 1 stops running stage A, and the no-RAM reader names the ROMs with RAM too; phase 2 (D7) reads every 2K twice by CRC-8. This design's check stays through both: it is written against the outputs, not against stage A.

**Proof.**
- `a-romflaky-e` and `a-romflaky-d` (the real OS, RAM good, `--romflaky E000-F000:1` and `D800-E000:1`): the row says `UNSTABLE` with no CRC, the words are the letter and "unstable", serial has the row, the other two chips are named right, the verdict is a fault.
- `a-nochip-e-noise` (`--nochip E000 --emptyread noise`, 12 seeds): `UNSTABLE` every seed. `go-noE000` (`tools/deadtest.py:667-670`) still hands over.
- `a-nochip-e-quiet` (the quiet bus): `NOT THERE` still.
- A twin with a steady bad byte (`--rompoke`): still `UNKNOWN`, so a steady fault is never called unstable (T5).
- A timing check: stage A's time on each machine is under the new limit.

## Loop the other chip tests after a fault

Mike: "It should loop the other chip tests to report what it can."

**Today.**
- **POKEY out or its timer dead:** the speaker's screen has two rows, the title and one line. With RAM good, stage A's results are in RAM but the screen doesn't point at them. With no RAM the OS and chip turns never start, because they are timed on POKEY (`show.asm:727-748`, `:972`, `:343-364`). The screen never even says `NO RAM`.
- **POKEY good, RAM good:** the chips are checked once, at power-on, by stage A. Each round repeats one fault's code and phrase only, in this order: RAM bank 1, 2, 3, the ROMs, ANTIC or GTIA, POKEY, the PIA (`show.asm:209-312`, `:519-547`). A second bad chip is on the screen but never beeped or spoken.

**The rule (G12).** Every round, every part the dead test can still reach is checked again, and **every** failed part gets its own line on every output that still works: its screen line, its serial line, its code and its phrase. A part that can't be checked because another failed says so (`GTIA  --`, "not checked"), and never `BAD` (T5). The order is the tree's.

**Who builds it.** Phase 1 (D4), which already plans it:
- Task 4, the plain show: `spk_loop` goes; with POKEY out the round reaches every OS and chip line, counted, with each line's code on the speaker (`2026-11-29-deadtest-tree-phase1.md:611-660`; gaps B-6g, B-7f, T1-5).
- Stage A is not run any more, so with RAM good the chips are checked every round by the same turns the no-RAM round uses.

**What this design adds to phase 1's plan:**
1. **With RAM, the round plays one code and one phrase per failed part, in the tree's order,** not the first only. The position is where the code is in the linear round, as in the no-RAM round today: no counter, no flag in a chip.
2. **Each line's code is row 20-29's**, so the no-RAM lines, which have no code today (more: "The lines have no beep code"), gain one on the speaker.
3. **G9 holds:** with RAM the good lines are shown and sent to serial but not spoken.

**Before phase 1, only on Mike's word:** with RAM good, a second display list for the speaker's screen that also points at stage A's lines in RAM (`R_LINES`, `R_FRAG`, `ramcode.asm:13-14`), which ANTIC draws without POKEY. It is work on code phase 1 deletes, so it is not in D3 by default.

**Proof (phase 1's checks, named here so they match what Mike saw).**
- `plain-nopokey-ram` and `plain-nopokey-noram` (`--nopokey`, `--pokeyt4dead`; RAM good and `--ram 0`): every OS line and chip line shows each round; `NO RAM` shows when there is none; each line's code is on the speaker.
- `round-two-chips` (`--pokeydead --gtiadead`, RAM good): both codes and both phrases each round, in the tree's order.
- `nopia-noise-round` (RAM good, `--nopia --emptyread noise`, several seeds): the PIA is named and the round goes on; the zero page and stack rows never flicker.
- `pia-a1-power` (phase 1's own, for "PIA A1 pin at 0" from power-on): `RAM: SEE THE PIA LINE`, `PIA  BAD: REGISTER SELECT` shown and spoken.

## The doc changes

So the guide matches the code exactly. "M" numbers are the inventory's mismatches (`signals-inventory.md`, part 4).

| Doc | Where | Change |
|---|---|---|
| `docs/USER-GUIDE.md` | "Colours" (`:743-767`) and "The beep code" (`:769-817`) | both tables made from the signals file (G11). Until that is built, by hand: |
| | `:779-781` (M1) | say the suite beeps on the console speaker too, at one pitch, so there the lengths are the code |
| | `:794-795` (M2) | the ROM test's short beeps **count the failed item's number**, not "one per failed item" |
| | `:804` (M3) | the final result: short beeps counting each bad bank's number, a group per bank |
| | `:751`, `:773-781` (M4) | the per-bank pass beep is listed, with its new sound (row 4) |
| | `:812-815` (M5) | a bad image checksum is doom, one long, the closer |
| | `:766`, `:771` (M6) | "every colour comes with a sound" is not true of yellow "testing", purple, or black: say which do |
| | `:319-320` (M7) | the dead test's code table becomes rows 20-29; the lower tones are all the chips', not only the OS chip's |
| | new, after the code table (M8) | which faults are beeped and spoken in a round, and in what order (G12) |
| | `:359-362` (M9) | "With POKEY out": drop "the charge on a pass" (FX1) |
| | `:444`, `:455` (M10) | one word, `PASS`, for a chip line |
| | `:288-291`, `:449-450` | VCOUNT stuck: the picture can be junk in other modes, not only rows out of place; after a key the suite has no picture (until FX3: it hangs) |
| | `:373-376` | the speaker's screen and the lines, once phase 1 builds them |
| | `:322` | "Bank 1 with no RAM beeps as bank 1, D0 (one long, one short)" becomes row 21: one long, no short |
| | `:787-789` (M13) | the pass flashes: the first round comes 2 s after the charge, later ones every 5 s (`report.asm:324-340`); the guide says every 5 s |
| | `:330-336` | the keys on a fault: what a key does with `ANTIC BAD` (Mike's answer); and, until phase 1, "with `PIA BAD` no key goes on" (FX2's interim rule) |
| | "Where to read more" | the research's new sources, with their URLs (Brewster, ITU-R M.1677, Licklider and Pollack, and the rest of `signals-research.md` "Sources") |
| | "The dead test", near `:251-254` | three `NO RAM` rows on a machine known to have RAM point at the PIA (until phase 1) |
| | `:553-555` (M11) | left as it is until Mike's answer on the boxes |
| | the planned "Nothing at all?" foreword | the $F000 chip: with it out or flaky nothing can run, so nothing reports it (D2, then D9) |
| `docs/DEVELOPMENT.md` | `:529-531`, `:1812-1814` | FX1: timer 4 dead is a fault |
| | `:1476-1500` (M14) | the tone table from the signals file; say that `delay` drives the speaker at one pitch |
| | the simulator's options | `--nopia` on the empty bus; ANTIC's fetches |
| `src/common/hw.asm:81-82` (M12) | | the unused "siren" pitches go, or are used; no doc mentions them |
| tree design | goal 1 (`:97`) | "with RAM, good results are shown, not spoken" |
| more design | `:1876-1877`; "The sound" | FX1; the sound steps become "always both"; G5 for the families |
| fs design | branches 4a, 4d, 6g, 6h, 8e; rules T2 and T8 | today's and the planned expectations; a with-RAM row for 6h; 4a and 8e marked "interim until phase 1: with the PIA bad no press goes on" (FX2) |
| `README.md` | `:23`; `:71-72` | "the same ... colours and beeps": reworded if any image differs. "Long beeps say where, short beeps say what" stays true, and now of the final result too (row 31) |
| `CHANGELOG.md` | 0.16 | the fixes, the new sounds, R39 reversed |
| `docs/ROADMAP.md` | "Now" | FX1-FX7 and the signals work, each with its step |
| the sources list | (its file was not looked for here) | the same new sources as the guide's "Where to read more" |
| phase 1 plan | `:633-638`, Task 4 | no charge on the speaker under the speaker's line; one code per failed part |
| the ledger | after R40 | a ruling that replaces R39 |
| gap roadmap | the gap table | new rows: the suite's counted waits (FX3), closed display lists (FX4), the verdict carried (FX5), ANTIC's fetches in the simulator, the signals file |
| fault core `docs/faults-design.md` | section 11.3 | FX6's five rows |
| The pictures | `docs/img/` | the beep-code and colour pictures remade when the tables change; a page of `--shot` pictures per fault if Mike wants it |

Before "done": grep the guide, README, DEVELOPMENT and the designs for "7 / 6 / 4", "1 long", "3 short", "the charge on a pass", "rows out of place" and "start-up chirp".

## The no-RAM rules

Everything the dead test gains keeps them.

- **No RAM, no stack, no zero page.** The FX2 gate, the marker, the groups of four and the word player's speaker write use A, X and Y only. The CRC-8 pass and `R_ROMBAD` bit 3 are stage A's, which runs only in a page stage B passed.
- **Every wait counted.** Speaker tones and gaps are counted loops in A and X (`show.asm:815-898`). The suite's `vsync` gains the count the dead test's waits already have.
- **No flow state in a chip under test.** No fix here adds a flag to the PIA or POKEY. "Which output" is answered by running the probe again, never by a remembered flag. (The flow flags that are in the PIA today come out in phase 1, T1-2.)
- **The position limit.** The tune's position lives in Y's bits 1-5: 31 positions at most (`show.asm:83-85`). Today's longest code uses 18. The marker and the groups add positions; a 12-long family in fours adds more. The build fails if any code in the signals file needs more than 31.
- **The elimination order is unchanged.** The codes are numbered by what they name, not by the order they are found in.

## Order

1. **D3, before v0.16 ships:** FX1, FX2 (with the simulator's `--nopia` on the empty bus), FX3, FX5, FX6, the guide's hand fixes M1-M8 and M13, and FX7 (the CRC-8 pass) unless Mike says "wait". FX4 is not here: it waits on question 3.
2. **Table data, one small release step:** the closer at 1.2 s, the 1.4 s after doom, the per-bank pass beep, the notice for "not complete". Each changes what the `beep-*` and `spk-*` checks expect; the checks are rewritten first. The red values don't change.
3. **The codes:** groups of four, items with their own closer (G13), bank 1 no RAM with no shorts, the final result's "n long", the marker, the OS part and ANTIC against GTIA. With the signals file (G11), so the guide moves with the code.
4. **D4, phase 1:** G12, the plain show, both outputs at once for beeps; FX4 with Task 3 if question 3 points to it; FX2's gate comes out.
5. **After Mike's listening test:** words on the speaker.

## Approaches considered

**The chip codes.**
- **Keep the numbers, add a marker (chosen).** 1, 4, 6 and 7 stay the suite's test numbers; two blips say "a chip". The longest count is 4+3.
- **Renumber, no marker.** Banks 1-3 as now; 4 long is an OS chip (short: the part); 4+1 long is a support chip (short: 1 PIA, 2 ANTIC, 3 GTIA, 4 POKEY). Shorter and no count above 5, but 4, 6 and 7 no longer match the test numbers. Mike's choice.
- **Two small digits per code, Phoenix style.** Scales best to phase 1's findings, but throws away "long is where, short is what", which the suite, the guide and Mike's ear already have.
- **A bare count per fault (AMI style).** Rejected: the numbers mean nothing and run past what can be counted.

**The speaker's pitch in the suite.**
- **Lengths only (chosen).** No code; works on every format.
- **Three pitches from the tone table.** A few bytes in every RAM image; the 8K tapes may have no room. Offered as a nicety.

**"Not complete".**
- **The notice: long, short, long, level (chosen):** level is "neither good nor bad", and its rhythm is no count.
- **Da-da, two short level notes:** an earlier draft. Rejected: on the suite's one-pitch speaker it is the same as "two passed" (row 4).
- **One very long level note:** rejected, it is the closer, and the "too little RAM" tone.
- **Keep the chirp for both:** rejected, one sound with two meanings.

**The final result's RAM code (row 31).**
- **n long, no short, one item per bad bank (chosen):** long says where, as in every other code.
- **Keep "1 long, then the bank's number in shorts" and add the marker:** what the research file proposed (`signals-research.md` 3.3). Rejected: the marker means "a chip, not RAM", and this is RAM.

**The with-RAM unstable result.**
- **Two passes by CRC-8 (the default, in D3):** Mike's words, and phase 2's method.
- **Each byte read twice in a row:** the cheapest (+0.04 s) and the RAM code shrinks, but two reads a few cycles apart miss a fault that changes slowly.
- **The CRC32 twice:** the slowest, and no better than CRC-8 at telling "same" from "different".
- **Wait for D4 and D7 (Mike's option):** no code now, and none that phase 1 throws away; the with-RAM answer stays `UNKNOWN` until then.

**The wrong hand-over (FX2).**
- **A PIA check at the `handover` label (chosen for D3):** one place for all seven jumps, and it closes the dangerous case now. Its price: until phase 1, a PIA fault with good RAM can't go on either (against fs 4a and 8e).
- **A check at each press site:** rejected. Y is in use there, the pass's own hand-over has no press, and seven sites are seven chances to miss one.
- **Wait for phase 1:** the right cure, but v0.16 would ship able to run the suite in RAM it has just called bad.
- **Never go on when any PIA line failed in stage A:** not enough; with the PIA out and RAM bad, stage A never runs.

**The suite after `ANTIC BAD`.**
- **Go on, counted and blind, with the fault found again by the suite's own probes (chosen as the default, FX3 and FX5):** the user still gets the RAM test's beeps.
- **Stay in the dead test with ANTIC bad:** simpler to explain, but hides what the suite can still say by ear. Mike's call.

**The suite after a chip fault (FX5).**
- **Run the quick probes again in the suite (chosen):** nothing to carry; the suite is right even if the fault came after the hand-over.
- **Carry a byte from the dead test:** not shown to work: the tail uses A and X, and the suite's RAM test runs first.
- **A yellow "not complete" with the chip named:** rejected, a line that says `BAD` under a border that isn't red breaks G10.

**The display lists (FX4).**
- **Wait for Mike's answer, then close every fragment with D4 Task 3 (chosen):** the cause isn't proved, and FX3 may be all of it.
- **Close every fragment in D3:** two more bytes a fragment and a static proof, but it touches every row of tested code and needs simulator work first, for a cause not shown.

## Open questions for Mike

1. **Which options did "second bad pokey", "first / second pia" and "second gtia" mean?** Your ordinals don't line up with the menu three times, and the menu has only one GTIA option (`Atari800.sv:213`). By behaviour: "POKEY timer 4 dead", then "PIA out" and "PIA DDRs read FF". Did you walk the list in order, or load .flt files? Was "Empty reads" at "Like hardware"? And for "PIA A0 pin at 0 / at 1": did the RAM rows say all `OK` with `PIA BAD` in the chips' row, or `NO RAM` first, as the second PIA fault did?
2. **PIA A1 pin at 0 and at 1:** a screenshot of each, or the border's colour, which digits the boxes sit on (counted from the right), and whether anything was pressed. The simulator shows a dark red screen with no boxes; the guide's text for this fault waits for the answer.
3. **VCOUNT stuck:** did you press anything before it froze? What stayed on the screen, and did sound go on? If you pressed a key, the freeze is FX3 (the suite's wait), which is proved. Only if you pressed nothing is FX4 worth building.
4. **With `ANTIC BAD`, should a key go on to the suite at all?**
5. **FX2 in D3,** or leave the hand-over gate whole to phase 1? With it, until phase 1: **PIA bad means no key goes on, even with good RAM** (a select-line fault). That differs from fs 4a and 8e, which let a fresh press go on. Is that acceptable for v0.16, given the RAM isn't proved while its results live in the PIA?
6. **The CRC-8 second pass:** it is built now unless you say "wait". Against "now": the code is removed in phase 1 (your rule 9), and two CRC passes can name a slow fault differently from the no-RAM reader's byte-twice method.
7. **The chip codes:** the marker with today's numbers, or the renumbered set with no marker?
8. **Words on the console speaker:** first listen to the fifth "hello" in test 6 on the 800 and the 800XL. Clear enough to try the experiment build? On an XL/XE, both outputs at once, or the speaker only when POKEY is out?
9. **`PASS` or `OK`** as the one word for a good chip line? And should the with-RAM chips' row (`OK` today) change with it?
10. **The notice for "not complete"** (long, short, long, level): agreed, or another sound?
11. **Phase 1's finding codes:** groups of four on the planned families, or two small digits?
12. **The closer at 1.2 s, the short high pass beep, and the final result's RAM code as "n long" for bank n:** these change sounds you know from the suite. Agreed?
13. **A page of pictures, one per fault** (the simulator's `--shot`, or Altirra): in the fault core's doc, the guide, or both?
14. **Reversing R39** (timer 4 dead is a fault in v0.16): agreed?
15. **A listening list, on the 800's speaker and the 800XL's TV sound.** Can you tell these apart by ear, with the sound of POKEY off?
    - the PIA's code (blip-blip, 4 long, 1 short) from bank 4 bit D0 (4 long, 1 short);
    - "two passed" (two short) from the notice (long, short, long);
    - doom and one long from two longs, with the new 1.4 s after doom;
    - bit D4 (four, a gap, one) from bits D3 and D0 as two items.
16. **The red flash:** left at `$38` over steady `$34`. Look at it on the 800, in black and white if you can. Is the flash plain enough?
