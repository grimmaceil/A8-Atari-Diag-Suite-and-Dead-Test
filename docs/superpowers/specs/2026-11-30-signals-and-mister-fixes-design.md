# One signal grammar, and the fixes from the MiSTer fault run

Design, 2026-11-30. **Revision 2: XL/XE mode and Mike's answers.** Nothing here is built. Mike ran the fault core `Atari800_Faults_20261128b` against the v0.16 cartridge and reported what each fault did. He closed with: "The audible and color code system could be improved with long short rising and falling sounds and beep counts more distinct tones or combos. With a careful double check and consolidation. I guess the no ram good this good that is only necessary there like we decided before. All speaking should be console speaker and sound voice, colors and tones. do some research and make it more logical and be sure to carefull match the documentation."

**What Revision 2 changes.**
- Mike's answers are recorded as decisions ("Mike's decisions"). The answered questions are closed; the open ones are at the end.
- Every fault-core option was run again in the simulator, on an XL/XE as Mike's session had it and on a 400/800 (225 runs). The machine each pick was made on is not known ("Which machine Mike ran"), so every fix is checked on both.
- FX1, FX2, FX5 and FX6 are corrected. Six new fixes, FX8-FX13. None is dropped.
- New colours: one per part, beside the status colours (Mike's answer 12). The "no new colours" non-goal is gone.
- `PASS` everywhere; v0.16's sounds kept as named alternates; the speech experiment is a go.

**Revision 2.1 (2026-11-30): the plan reviews.** Two reviews of the plan (`docs/superpowers/plans/2026-11-30-d3-fixes-and-signals.md`, its calls P10-P15) checked this design against the code. What changed here, each checked against the code:
- FX2: the fail path is the show round, not the ROM phase: the ROM phase can't speak with RAM present (FX2, "On a fail").
- FX3: with VCOUNT stuck there is no picture, so `NO FRAME CLOCK` can't be read there; the user gets the sound (FX3, point 3).
- FX5: the cartridge's bank 0 has no `vsync`; `chipchk` counts its own frames. Its PIA probe now also covers Mike's "two undetected faults" (codes 22 and 23).
- FX6: the kit's README is a file on the SD card, not in the core repo.
- FX7: the cost is about 570 bytes of stage A's RAM code, not 180; stage A's limit goes from $F00 to $1700 (FX7, point 6).
- FX9: the check sits before `detect` in every format, reads the control registers before it writes them, and test 1 checks port B as a live port rather than reading back what it wrote (FX9, the fix).
- FX10: SELECT and OPTION come from the sticks too; the words are still cut by the word player's own key test (FX10, the fix).

The evidence is in `.superpowers/sdd/2026-11-30-mister-findings/` (on disk, not in git):
- `REPORT.md`: one row per thing Mike reported, first reproduced on a 400/800. Its "Revision 2" section corrects its rows and carries the two deep dives below;
- `mike-answers.md`: Mike's answers, verbatim, and how they are read;
- `xl-mode.md`: which machine, OS ROM and empty-read setting the core had (from the MiSTer's saved settings);
- `matrix-xl.md`: every Chip-menu option and the `.flt` files, XL/XE and 400/800, with and without RAM and a key;
- the POKEY/GTIA and PIA deep dives on the XL/XE: their files (`findings-pokey-xl.md`, `findings-pia-xl.md`) **were not written** (the tool refused them). Their results came back as text and are summarised in `REPORT.md` Revision 2. Their scratch logs are in the session's scratchpad (`pokey-xl\`, `pia-xl\`);
- `signals-inventory.md`, `signals-research.md`, `mike-addendum.md`, as before.

Code citations from today's runs (the `matrix-xl.md` and deep-dive results) are carried from those results. The ones this revision leans on were read again: `src/deadtest/frame.asm:50`, `:142-144`, `:207-225`; `src/deadtest/show.asm:94-95`, `:292`, `:383-386`, `:519-547`, `:727-744`, `:790-791`, `:904-910`, `:972`; `src/deadtest/stagea.asm:183-189`; `src/deadtest/chips.asm:209-217`, `:259-277`; `src/deadtest/ramcode.asm:24-50`; `src/deadtest/romid/logic.asm:210-221`; `src/deadtest/romid/turn.asm:1-30`; `src/deadtest/framemac.asm:160-194`; `src/common/hw.asm:57-77`; `src/common/report.asm:40-90`; `src/common/boot.asm:53-68`, `:198-263`; `src/system/t_rom.asm:406-414`; `tools/build.py:406`; `tools/docshots.py:22`, `:208-215`; the fault core's `docs/faults-design.md:1180-1238`, `docs/TEST-SCRIPT.txt`, `docs/FAULTS-MENU.md:34-41`, `:345-355`.

Names used here: **D3** is the phase 0 fix-up plan, **D4** tree phase 1, **D7** tree phase 2, **D11** the deeper chip checks (N2), all from `docs/superpowers/plans/2026-11-29-gap-roadmap.md`. **fs** is the fault-suite design, **tree** the tree design, **more** the dead-test-more design. T1-T8 are fs's rules (fs section 5). "Rev 3" is the XE OS rev 3, CRC 29F133F7 (`'--xl', '--osrom', '@29F133F7'` in a check table: without it `--xl` gets rev 2, `tools/carttest.py:35`, `:570`).

## Mike's decisions (2026-11-30)

The chat put 17 questions: A 1-4 (the D3 decisions), B 5-8 (his run), C 9-12 (ears and eyes), D 13-17 (choices).

| # | Question | Mike, verbatim | Decided | Where |
|---|---|---|---|---|
| A 1-4 | R39; the hand-over gate in D3; the CRC-8 pass now; with `ANTIC BAD`, a key still goes on | "yes 1-4 your picks, yes when findings land start building." | all four as recommended: R39 reversed (timer 4 dead is a fault); FX2's gate in D3 (until phase 1, a bad PIA means no key goes on); FX7 built now; a key goes on from `ANTIC BAD`, made safe by FX3 and FX5 | FX1, FX2, FX7, FX3/FX5 |
| 5 | which options | "that is those options in order the second with the keyword or a chip or function." | his ordinals are menu order (`Atari800.sv:213`). The evidence fits that for some picks and not others: "Which machine Mike ran" | FX1, FX2 |
| 6 | PIA A1 | "0 red, ram pass, "rom bad", pia bad on screen not spoken; 1 "pia bad" rom and ram pass." | replaces the green screen and the boxes (REPORT C1). It is, word for word, what **PIA A0** at 0 and at 1 give on an XL/XE | FX8, FX9; open question 2 |
| 7 | VCOUNT stuck | ""antic bad" 7 o, long, short high long low, screen flashing and rolling; 200 same as 0 slightly different roll in screen." | the dead test's round works as designed. Whether a key came before the earlier "freeze" is still open | FX3; FX4 waits |
| 8 | overvoltage | "black screen with sound and buzzing. I shut it off seems bad. mister, tets on mister!" | after the chirp: black, sound and buzzing. The mode wasn't given | FX2, FX13 |
| 9 | chip codes | "marker" | today's numbers (1, 4, 6, 7) with the two-blip chip marker | "Every code" |
| 10 | listening | "it's good just scratchy, same sound almost, completely fine." | the speaker's sound is fine. The listening list proper waits for a build with the new codes | open question 8 |
| 11 | words on the speaker | "that has been working more fun with a real console speaker." | go: the experiment build, both outputs at once | "Both outputs at once" |
| 12 | colours | "red green yellow are good status indicators. other color could be special indicators. a distinct additional color per chip,  additional error code colors." | red, green, yellow stay the status (and the reds stay `$34`/`$38`); one more colour per part; the part's colour on its code | "The colours" |
| 13 | PASS or OK | "pass, ok can go." | `PASS` everywhere; `OK` goes, the with-RAM chips' row too | "The words" |
| 14 | the notice | "sure, yes." | long, short, long, level, for "not complete" | row 7 |
| 15 | the changed sounds | "ok, preserve the jingles to put back maybe." | the new sounds, and v0.16's kept as named alternates a build switch puts back | "Keeping v0.16's sounds" |
| 16 | finding codes | "same 4 is consistent." | phase 1's finding codes in groups of four | G5 |
| 17 | pictures | "sounds good. ultracode" | a page of pictures, one per fault, in the fault core's doc, linked from the guide; "ultracode" taken as go | the doc changes |

Also: "put damage disclaimer in readme, brief" (done, `f547612`), and "I just test scripted. You can do more extensive testing too": his run was the fault core's `docs/TEST-SCRIPT.txt`, and `matrix-xl.md` is the wider run.

## Which machine Mike ran

`mike-answers.md` read his mode as XL/XE (130XE), since the core's Machine option defaults to XL/XE (`Atari800.sv:120`). The MiSTer's own saved settings don't support that (`xl-mode.md` section 1):

- The fault core's settings file (`config\ATARI800_v90.CFG`, saved six minutes after the test kit landed) says **400/800, RAM 800 16K**, NTSC, CPU 1x; RAM XL 64K.
- The script starts on a 400/800 (`docs/TEST-SCRIPT.txt:19`, which asks for 48K), switches to XL/XE at step 11 (`:51`) and step 25 (`:98`), and never switches back. Mike's addendum: "screen rolls on xl/xe too".
- His XL/XE was a 64K XL. The core counts only XL/XE with RAM XL 128K as the 130XE (`Atari800.sv:646`).
- The OS ROMs were the OSD's remembered loads: XE OS rev 3 (29F133F7) and 400/800 rev B NTSC (0E86D61D). Not rev 2, as the kit's `FAULTS-MENU.md:38-41` assumes.

The machine decides what an empty read gives with a fault on (`fault_inject.vhd:782-784`; `fault_config.vhd:165-166`): **random** on a 400/800 and on the 130XE setting, **$FF** on an XL/XE at 64K. Several faults behave quite differently on the two:

| Fault | XL/XE 64K ($FF) | 400/800 or 130XE (random) |
|---|---|---|
| PIA out | calm: `ZERO PAGE BAD`, `STACK BAD`, banks `NO RAM`, `PIA BAD` at about 40 s; never goes on | "crazy": the rows flicker, the screen comes and goes, nothing spoken; a key goes on, even with no RAM |
| `overvolt.flt` | calm; never goes on (60-120 s) | goes on by itself (GTIA out's random START is the key) |
| `gtia-out.flt` (scratch model) | the round and the words, as the script expects | goes on by itself at about 2 s |
| PIA A0 at 0 | the machine taken for a 400/800, "rom bad" | bank 1 `NO RAM` (16K), then `PIA BAD: REGISTER SELECT` |

What fits Mike's reports:

| Mike | Fits | Doesn't fit |
|---|---|---|
| "first pia": "crazy, kept restarting, stack and page flashing" | PIA out on a random bus | the DDR fault: calm on every machine; nothing in the RTL makes it crazy |
| "second pia": "OK, OK but bank empty, eventually pia bad" | PIA DDRs read FF, either machine | PIA out on a 64K XL (`ZERO PAGE BAD`, `STACK BAD`) |
| answer 6, "rom bad" with PIA BAD unspoken / "pia bad" | PIA A0 at 0 / at 1 on an XL/XE | PIA A1, either machine: a dark screen and one endless note |
| "second bad pokey": "fail on screen but played happy song" | timer 4 dead (code 10), either machine; or code 9 **after a key** (the suite's `ALL PASSED`) | code 9 with no key: a plain fault on every machine |
| overvoltage: the suite's chirp | a random bus; or booting the `.atr` that step 28 asks for (`docs/TEST-SCRIPT.txt:115`) | the dead test on a 64K XL |

So by menu order (answer 5) his "first pia" is the DDR fault and "second" is PIA out, but by behaviour it is the other way round. One set-up fits all his reports: XL/XE with RAM XL 128K (the 130XE setting: random bus, XL OS). The saved file says 64K. **The rule for this design: every fix is checked on both machines** (XL/XE 64K with rev 3, and the 400/800 with rev B on the random bus), and on the 130XE setting where the bus decides. No fix depends on which reading is right. Open questions 1-5 ask Mike.

## Intent

The fault run showed three kinds of trouble.

1. **Plain bugs.** The screen says `POKEY BAD` while the speaker plays the pass tune. A key, or GTIA out's random START, can take a machine with bad RAM on to the tests. A key with ANTIC's line counter stuck leads to a blank screen that never ends. On an XL/XE a PIA that can't reach port B is reported as a bad OS ROM. A good OS chip is called `WRONG SET` when its partner is out.
2. **Known gaps, met in person.** The PIA is used as a store before it is proved, so a PIA that is out makes the dead test thrash. With POKEY out the round stops at one line. Phase 1 already owns these. This design adds rules and the checks that match what Mike saw.
3. **The signals have grown by accretion.** Two codes share a rhythm. A pass re-uses a fault's beep. One chirp has two meanings. ANTIC and GTIA share a code. On the suite's speaker every beep has one pitch. The guide is off in places.

So this design does two things: it fixes what must be fixed before v0.16 ships, and it sets **one grammar** for the four outputs (POKEY's sound, the console speaker, the colours, the serial text), with every code in one table that the code and the guide are both built from.

Mike: "do some research and make it more logical."

## Goals

1. **Every bug in "The bug fixes" is fixed, each with a check that fails first** (or, where a fix is words only or a cover check, says so).
2. **No signal contradicts another.** If any line on the screen says `BAD`, the border is red and the opener is doom, on every output (fs rule T2).
3. **One grammar** (rules G1-G14) that every code follows: the dead test's, the suite's, the loaders'. The images with no room for all of it are named ("Which images carry what").
4. **Every code is readable by rhythm alone**, since the suite's speaker has one pitch and a colour-blind eye can't tell red from green by hue.
5. **Both sound outputs carry every signal** where the code can do it, words included (the experiment build). Mike: "All speaking should be console speaker and sound voice."
6. **Good-news words only with no RAM**, as decided before. With RAM the voice says the fault, or "dead test pass" once.
7. **One source file for the signals.** The tone tables in the code, the tables in the guide and the checks' expectations are all made from it, and the build stops when they differ. Mike: "be sure to carefull match the documentation."
8. **A flaky OS chip is called `UNSTABLE` with RAM too**, by a second pass with CRC-8 (FX7, decided).
9. **After a fault, the round still reports every other part it can.**
10. **The no-RAM rules hold** for everything the dead test gains.
11. **Red, green and yellow are the status; one more colour names each part** (Mike's answer 12).
12. **Every fix holds on an XL/XE and on a 400/800**, with each one's real OS and empty bus.

## Non-goals

- **No new tests.** The deeper chip checks stay with D11; the suite's PIA test stays with D11 and the burn-in. FX5 runs the dead test's own quick chip probes a second time, in the cartridge's suite; FX8 and FX9 run the dead test's existing PIA cross-check earlier. None adds a probe.
- **No phase 1 work done early**, except FX2's gate and FX8's order (the PIA checked before the machine test in stage A). Both are interim and differ from fs branches 4a and 8e until phase 1. FX4 (the display lists) is not in D3.
- **No change to the tree's elimination order:** the CPU, the bus and the cartridge, RAM, the store (the PIA), the ROMs, the chips, the outputs, going on (fs section 1).
- **No change of a status colour's meaning.** Red, green and yellow keep theirs; the reds keep `$34` and `$38`. (The "no new colours" non-goal of Revision 1 is gone: Mike's answer 12.)
- **No renumbering of the tests** (0 RAM, 1 ROMs, 4 PIA's family, 6 POKEY, 7 GTIA/ANTIC). Mike chose the marker (answer 9).
- **No byte-shaving of tested code** to make room. Where a format has no room (the 8K tapes, the standalone 8K dead test), it keeps what it has and the guide says so.
- **No fault-core RTL change.** The core did what its menu says in every case examined. Not checked: that the bitstream on Mike's MiSTer is built from the RTL read (open question 2).
- **Never a step that asks the user to pull or swap a chip.**

## The bug fixes

Each fix names the check that proves it. A check is written first and must fail on v0.16. "`-xl`" after a check's name means its twin with `'--xl', '--osrom', '@29F133F7'`.

| FX | What | Status (Revision 2) | Step | The check that fails first on v0.16 |
|---|---|---|---|---|
| FX1 | `POKEY BAD` with the pass tune (timer 4 dead) | changed: the proof's pitch; what the screen shows | D3 | `spk-t4dead-fault`, `-xl` |
| FX2 | a hand-over with bad RAM when the PIA is out | changed: wider (no RAM at all; no key; XL/XE select faults; the keys row); safe on an XL/XE | D3 | `go-nopia-noise`, `go-overvolt`, `c-pia-a0-key-xl`, `go-pia-late-800` |
| FX3 | the suite hangs on a stuck VCOUNT | unchanged; XL/XE twins | D3 | `vc-stuck0`, `vc-stuck200`, `vc-stuck0-final`, `-xl` |
| FX4 | display lists that never end | unchanged: waits on open question 6 | D4 Task 3, if at all | `wait-vc0-closed` (needs the simulator's ANTIC walk) |
| FX5 | `ALL PASSED` after the dead test called a chip bad | changed: POKEY out, timer 4, the PIA, XL/XE twins | D3 | `ho-gtiadead`, `ho-vctop128`, `ho-pokeydead`, `ho-nopokey`, `ho-t4dead`, `ho-xl-piaa0h`, `-xl` |
| FX6 | the fault core's doc rows | changed: the cited lines were wrong; rows per machine; more rows | D3 (the diag side); the roadmap's step F1 (the fault core's doc) | none (words); a grep |
| FX7 | the with-RAM CRC-8 second pass | unchanged; decided (A 3) | D3 | `a-romflaky-e`, `a-romflaky-d`, `a-nochip-e-noise`, `a-xl-romflaky-c` |
| FX8 | XL/XE: a PIA select fault reported as a bad OS ROM | **new** | D3 | `a-xl-pia-a0` |
| FX9 | the suite blames the machine and the OS for a PIA fault | **new** | D3 | `t1-xl-pia-a1h-30` |
| FX10 | GTIA out: the dead test goes on by itself | **new** (a scratch model's result) | D3, after a MiSTer look | `go-gtiaout-noise` |
| FX11 | `WRONG SET` for a good chip whose partner is out or flaky | **new** | D3 | `rid8-nochip-f` |
| FX12 | PIA A1 with no RAM: the PIA named once, then the round stops | **new** | the docs in D3; the cure in D4 Task 2b | phase 1's `rid-pia-a1-round` |
| FX13 | the suite's low-RAM test keeps its own state in the RAM it tests | **new** | deferred (gap roadmap) | none while FX2 holds; a static rule |

### FX1. `POKEY BAD` with the pass tune (timer 4 dead)

**Which option Mike saw.** By his menu order (answer 5) his "second bad pokey" is code 9, "POKEY RANDOM+T1 dead". The two candidates behave the same on every machine tried (XL/XE rev 3, the 130XE setting, the 400/800 at 16K and 48K):

| Option | What v0.16 does | Fits "said fail on screen but played happy song"? | Fixed by |
|---|---|---|---|
| 9, RANDOM+T1 dead | row 12 `POKEY BAD`, `DEAD TEST -- FAULT`, red, doom, six long, one short, "pokey bad", serial. No charge, ever, with no key. After a key: the suite's `FAILURES: 0`, `ALL PASSED` and the charge at 39.86 s | only after a key | FX5 |
| 10, timer 4 dead | the title and `POKEY BAD: BEEPS ON THE SPEAKER` over a **green** border; the charge on the speaker from 2.49 s (XL/XE; 1.89 s on a 400/800), every 3.94 s; no words, no serial | yes, with no key | FX1 |

The core's code 9 matches `sim.py --pokeydead` on everything the cartridge reads (RANDOM: `fault_inject.vhd:822` against `sim.py:664-665`; timer 1: `:920` against `sim.py:722-724`). So no model gap turns code 9 into the charge. Either way both are fixed: FX1 for code 10, FX5 for code 9 and a key. Which one he saw is open question 3. FX1 stays: code 10's contradiction is reproduced on both machines, and Mike decided R39's reversal.

**Today.** With POKEY's timer 4 dead and good RAM, the screen shows `POKEY BAD: BEEPS ON THE SPEAKER` over a green border while the speaker plays the charge. The line comes from the show bank's probes (`src/deadtest/show.asm:94-95`). The tune and the border come from `ISFAULT` (`src/deadtest/framemac.asm:137-158`), which reads the RAM results and stage A's `R_ROMBAD` only. Stage A tests POKEY by its first probe, RANDOM and timer 1 (`src/deadtest/chips.asm:135-157`), never timer 4. Ruling R39 left `P_TIMER` out of stage A for v0.16 (the phase 0 ledger, `progress.md:268`; `final-rereview.md:33`; written down as accepted in `docs/DEVELOPMENT.md:529-531` and `:1812-1814`). It breaks T2.

**The fix.** Reverse R39 with a new ruling (Mike: "yes 1-4 your picks").
1. Stage A runs `P_TIMER ch_pb` after `P_POKEY0 ch_pb` (`chips.asm:135`). The probe file is already in stage A (`stagea.asm:191`); stage A's RAM code has room for its 108 bytes (360 bytes free of $F00, `ramcode.asm:331-333`; with FX7 and FX8 too it doesn't: see FX7, point 6).
2. A guard for a POKEY that dies after stage A: on the way into the speaker loop with the RAM passed, set `R_ROMBAD` bit 3. `R_ROMBAD` is in the page of RAM stage B passed, and is read only when the RAM passed, as `ISFAULT` reads it today. So the speaker's screen can never be green or play the charge.
3. **What the user sees then.** The show still takes the speaker's screen (`show.asm:94-95`), which is the title and one line (`show.asm:972`), and the speaker loop sends no serial. So the change is: the border red, and doom, POKEY's code and the closer on the speaker in place of the charge. (Revision 1 said the chips' row and `DEAD TEST -- FAULT` would show. They don't, until phase 1's plain show.)

**Proof.**
- `spk-t4dead-pass` (`tools/deadtest.py:1002-1009`) is rewritten as `spk-t4dead-fault`: a red border; doom and POKEY's code on the speaker; **the charge's other notes, 392, 527 and 786 Hz, never**, or its four-note sequence never. Not "no 659 Hz": POKEY's own code ends on 659 Hz, the charge's third note (`F_RSHORT` = `F_J2` = 47, `src/common/hw.asm:73`, `:77`; the speaker loop plays both with one routine, `sq_t47`, `show.asm:797`, `:803`, `:904`, and the build insists they match, `:910`). Revision 1's "no charge pitch at any time" would fail its own fixed build. Fails on v0.16. `spk-t4dead-fault-xl` the same.
- A static rule in `tools/deadtest.py --static`: no path from `spk_loop` reaches the charge's kinds.
- (Revision 2.1) Step 2's guard alone covers a timer 4 dead from power-on: the show's own `P_TIMER` sends it to the speaker loop. Step 1's stage A `P_TIMER` is seen only when timer 4 fails early and recovers by the show's probes; `a-t4early` proves it with a simulator timer 4 dead only until a set time (`--pokeyt4until`), and a static rule keeps `P_TIMER` after `P_POKEY0` in stage A.
- `a-pokeydead` and `a-pokeydead-xl` (the real OS, RAM good, `--pokeydead`): the chips' row, `DEAD TEST -- FAULT`, the tone counts, the words "pokey", "bad", the serial line `POKEY BAD`. **These are cover checks: they pass on v0.16** in every mode tried. They close the hole that `--pokeydead` is used only with `--ram 0` today (`tools/deadtest.py:946`, `:1650`), and that no check runs `--pokeydead` or `--pokeyt4dead` with RAM on an XL/XE.

**Docs.** `docs/DEVELOPMENT.md:529-531` and `:1812-1814`; the guide's "With POKEY out" (`docs/USER-GUIDE.md:359-362`: drop "the charge on a pass"); more `:1876-1877`; fs branch 6g; the new ruling in the ledger; `faults-design.md:1210`.

**As built (D3 Task 2).**
- Stage A: `P_TIMER ch_pb` straight after `P_POKEY0 ch_pb` (`chips.asm`). The RAM code starts with `jmp rstart`, then `crcnew` and `crcpg` (plan P10); its limit is $1700 (B+$500-$1BFF), and one `.error` at `rend` covers `crcpg` and `mxl`'s switch (to `mx_st`) below $5000 in the bank-2 build (since FX7 the switch is the macro `STREAD`, which checks each use itself, and the `.error` covers the CRC routines). Measured: 3,591 bytes of RAM code (was 3,480; 2,297 under $1700); in the bank-2 build `crcpg` ends at $4568 and the switch at $4A6C (2,712 and 1,428 under $5000); each stage A ROM bank 1,289 bytes free before its font (was 1,411: the template's 111 more and one more copy page, 11); the show bank 813 (was 613).
- The show bank: `spk_loop` starts `RAMOK sq_pk`, then `sq_pk` sets `$0400+$413` bit 3 (`lda`, `ora #8`, `sta`) before its first `ISFAULT`; `spk_note` loses the four `SPKK` lines for `T_J1` to `T_J1+3` and `sq_t81`, `sq_t60`, `sq_t40` (`sq_t47` stays, `T_RSHORT`'s). The standalone's md5 is unchanged; of the images only the 8 Mbit's banks 6-9 changed.
- Checks: `spk-t4dead-fault`, `-xl` (they replace `spk-t4dead-pass`); `a-t4early`, `-xl`; `a-pokeydead`, `-xl` (cover); `--static`'s store rule, its charge rule and the stage A rule. Row 12 reads `POKEY BAD PIA OK`, one space (`BADAT` writes three columns over `OK `), as `c-antic`'s `ANTIC BAD GTIA --` does.
- Stage A now reaches its POKEY check a frame earlier (1.819 s against 1.836 s on a 400/800): the CRC tables moved, and `crcpg`'s table reads cross fewer pages ahead of the GTIA check's frame waits. So `a-t4early`'s T is the middle of the measured window, 1.836 s (2.437 s on the XL/XE); later stage A work (FX8, FX7) moves it.
- `sim.py`: the OS's reset entry (its cold-start hook) counts only when it is in the OS ROM. With `--swapchips` the rev B vector reads $0DF0, inside stage A's RAM code, and the moved code has an instruction there (LINE 2's `CALL hex`): `sim-swap` went to the suite at 1.72 s until this.
- As built later (the flow-first plan's Task 11, 2026-12-13): with RAM that passed the speaker's screen is the results page (`DEAD TEST -- FAULT`, the chips' row `POKEY BAD PIA OK`, `POKEY      BAD: TIMER 4`, the keys line: revision 1's "the chips' row and `DEAD TEST -- FAULT` would show" now holds), the keyboard goes on where C5 trusts it, and "pokey timer four bad" is spoken at the code's first pause; the guard is unchanged and still the speaker's one store to stage A's results.
- Mutants: with the guard out, `--static`'s store rule fails, but `spk-t4dead-fault` passes, since stage A's `P_TIMER` sets the same bit for a timer 4 dead from power-on; with the guard and stage A's `P_TIMER` both out it fails (a green border, and the speaker silent: no tones for the charge). With stage A's `P_TIMER` out, `a-t4early`, `-xl` and the stage A rule fail. The guard's own case, POKEY lost after stage A passed it, had no simulator mode at Task 2; `--nopokeyat` (Task 10) reaches it: `spk-pokeylate-fault`, `-xl` (the whole-D3 review's R68: POKEY out at 2.27 s / 3.07 s, between the console bank's entry and the show's probes) take the speaker with R_ROMBAD $08 from the guard alone, and with the guard out both fail (green, no POKEY code, R_ROMBAD $00).

### FX2. A hand-over with bad RAM when the PIA is out

**Today.** The gate "the RAM passed" reads its answer from the PIA: `RAMOK` reads DDRA and bit 0 of PACTL and PBCTL (`framemac.asm:160-178`); `sd_ff` reads PBCTL and PACTL bit 1 (`show.asm:609-618`). Where empty reads are random, every one of those reads is a random byte. On an XL/XE at 64K they read $FF, which fails `RAMOK`, so nothing goes on.

| Case | 400/800 or 130XE (random bus) | XL/XE 64K ($FF) |
|---|---|---|
| PIA out, RAM good, a key | goes on in 4 of 4 seeds; the suite then says `ALL PASSED` | never |
| PIA out, **no RAM at all**, a key | goes on at 25.01 s; the suite wanders back into the show bank at 26.07 s | never |
| `overvolt.flt`, **no key** | goes on in every random-bus run of the PIA dive (9 of 9, at 60-98 s); 2 of 3 within 90 s in the POKEY dive; at 6-10 s with the matrix's model. The three scratch GTIA-out models differ; all go on. GTIA out's random START and fire are the key (`framemac.asm:183-194`) | never (60-120 s) |
| PIA A0 or A1 select fault, RAM good, a key | never on the 16K machine run (a 16K's missing bank 2 lands in the PIA's results and fails `RAMOK`); 48K not run | goes on at 12.01 s under all four; under A0 at 0 and A1 the suite then says `FOUND: 400/800  RAM 48K` and `ALL PASSED` (FX9) |

This is gap TR-03 (`gap-roadmap.md:207`), and it breaks T8: a press must never go on with bank 1, zero page or the stack bad. The select-fault row is a hand-over with the PIA bad and the RAM unproved.

Mike's overvoltage report (answer 8): after the chirp, "black screen with sound and buzzing". Two readings. (a) The dead test went on by itself, which needs a random bus. After it the simulator's suite gives its three stuck-stick beeps and the start of its chirp, then sits silent at PC $A1DF in its low-RAM test (FX13); Mike heard sound and buzzing, which the simulator doesn't show. (b) Step 28 asked him to "boot an .atr, Load XEX, and load a cartridge" with the file active (`docs/TEST-SCRIPT.txt:115`), on the XL/XE of step 25. The boot disk is the suite, and it starts with the chirp. Not checked: what the boot disk does under `overvolt.flt` (the plan's Task 5 records a simulator run of it). FX2 stands either way: the simulator shows the hand-over on every random-bus machine.

**The fix (small, for D3): one gate, at the `handover` label.** Seven places in the show bank jump to `handover`: `show.asm:129` (a key on a fault), `:416` (the pass hold ends by itself), `:433`, `:618` (`sd_ff`), `:842`, `:891` and `:931` (the speaker loop). The pass's own hand-over at `:416` needs no key, and it too rests on PIA reads, through `ISFAULT`. So the gate goes in once, as the first thing at the label (`src/deadtest/main.asm:203`), and every way in passes it.

- **The check is the no-RAM round's PIA turn, as it stands** (`src/deadtest/romid/chips.asm:172-236`): DDRA and DDRB are given $55 and $AA, read back, then swapped. The control registers are **read only**. Nothing is written to a control register, so the cassette motor, the SIO command line and the bits that hold the zero-page, stack and flow flags are not touched.
- **Registers.** That check keeps DDRA and DDRB in X and Y and puts them back on every way out (`romid/chips.asm:189-190`, `:226-235`). At `handover` A, X and Y are all free (`main.asm:203-212`).
- **It keeps the no-RAM rules:** no RAM, no stack, straight-line code with no loop to count, and the store's two registers put back.
- **On a fail: no hand-over, and back to the show round** (Revision 2.1; Revision 2 sent it to the no-RAM round, `rid_go`, with this as the fallback). The code settles it: with RAM present the ROM phase can't speak. A word bank hands Y back to the show bank's `spk_n` (`speak.asm:111-112`), which sends a node to the speech bank only with PACTL bit 1 set and DDRA, DDRB and S all non-zero; with the RAM good DDRA is 0, so the turn's node plays as one of the show bank's own phrases and the round goes back. The PIA's turn is the last of 7 or 8 (`romid/common.asm:126-136`), so it is never reached; and a turn's display bank shows stage A's rows whenever DDRA is 0 (`OSROW`, `frame.asm:27-42`). So the gate goes back to `show`: the probes, then the round from its start, with the keys row saying the PIA is bad. After FX8 the PIA is the round's first fault on an XL/XE select fault, so its code and phrase are the PIA's.
- **The keys row.** Today, with RAM good and `PIA BAD`, row 22 says `ANY KEY=GO ON` (the XL/XE's A0 at 0). Under the gate no key goes on, so with `R_ROMBAD` bit 4 set the row says so (a new keys line, picked in blank row 21 as today's two are, `frame.asm:207-222`).
- **Is it safe on an XL/XE, where port B is the MMU?** Yes. A port B pin is the output register where DDRB is 1, else 1 (`pia.vhdl:420-427`). The output register is $FF at the hand-over: stage B writes it (`stageb.asm:86-88`), and the machine test's $FE and the self-test's $7F are put back (`machtest.asm:74-79`, `ramcode.asm:117-123`). So DDRB's $55 and $AA change no pin, and the OS ROM, BASIC and the self-test ROM stay as they are. The read-backs are DDR or control reads with no side effect (`pia.vhdl:268-275`). A port of the core's PIA run through the gate from the hand-over state: port B's pins stayed $FF in every case. With A1 at 1 the gate's DDRA write lands in PACTL ($55: CA2 an input, CA1's interrupt enabled) and is put back; interrupts are off, and stage A's check does the same today. Not checked: a real 130XE's port B pull-ups (the gate and stage B both rely on inputs reading 1).
- **Does it stop the overvoltage case?** Yes. On a random bus 0 of 200,000 seeds passed the gate; on the $FF bus it fails at its first read. It blocks every PIA fault in the menu: DDRs read FF (`romid/chips.asm:204-205`), PIA out (`:193-199`), A0 at 0 and 1 (`:202-203`), A1 at 0 and 1 (`:197-198`).

**This is an interim rule, and it differs from the fault-suite design.**
- fs branch 4a says "any key still runs the tests" and, after phase 1, "a fresh press goes on" (`2026-11-29-fault-suite-design.md:197`).
- fs branch 8e, "The PIA dead", says "a fresh press goes on; with no press it never does" (`:262`).
- fs rule T8 says a press goes on "exactly where the branch table says" (`:369`).

FX2 says instead: with the PIA bad at the press, never go on, even for a select-line fault with good RAM. Until phase 1 the RAM results live in the PIA, so with the PIA bad the RAM is not proved. When phase 1 stops storing them there (D4 Tasks 2a and 2b), the gate goes and 4a and 8e hold as written. Mike accepted the interim rule ("yes 1-4 your picks").

**Proof.**
- First the simulator: `--nopia` reads the machine's own empty bus: $FF with `--xl`, random with `--xe` and on a 400/800 with a fault on. Stock reads a fixed $D3 (`tools/sim.py:641-642`), and `--emptyread` is refused with `--xl`/`--xe` (`sim.py:1706-1707`). And a "GTIA not there" model: its page reads the empty bus and its writes are lost (`fault_inject.vhd:814`, `:926-930`); sim.py has none. Both are phase 1 Task 2a step 1 and D2 work, pulled forward (gaps M0-23, FM-N13, FM-N6).
- `go-nopia-noise` (RAM good, RAM bad, and `--ram 0`; the 400/800's random bus and `--xe`; 12 seeds; a key held, and keys pressed fresh): no `hand-over at` line. Fails on v0.16.
- `go-nopia-pass` (the same, no key, RAM good): the pass's own hand-over at `show.asm:416` doesn't happen.
- `go-overvolt` (12 seeds; PIA out on a random bus, GTIA out, `--stuck 0000-10000:4:0`, `--romflaky E000-F000:1`, no key, 120 s; a 400/800 and `--xe`): no hand-over. Fails on v0.16 (every seed).
- `go-xl-pia-a0`, `-a0h`, `-a1`, `-a1h` (`--xl --osrom @29F133F7`, the select flag, `--key 12`): no hand-over. Each fails on v0.16 (12.01 s). (Built as `c-pia-{a0,a0h,a1,a1h}-key-xl`, the same runs: the twin rule's names.)
- `keys-pia-bad` (`-xl`, `--piaa0 0`): row 22 never says `ANY KEY=GO ON`. Fails on v0.16.
- `go-pia-ok`: with a good PIA and a chip fault, a fresh key still goes on (the gate doesn't shut the working case).
- `c-pia-a0`, `c-pia-a1`, `c-pia-a1h` (`tools/deadtest.py:1094-1102`), run again with a key, and their `-xl` twins (none exist today): none hands over. For A0 that is a change from fs 4a; the checks and the fs rows say "interim, until phase 1".
- A static rule: every `jmp handover` lands on the gate, nothing jumps past it, and the dead test reaches `$BFE0` only through `handover`.

This is the gate only. The whole cure is phase 1's: the PIA proved before the RAM test, and nothing stored in a PIA that fails. Phase 1's `P_PIA` replaces the gate.

**As built (D3 Task 5).**
- `probe.asm`'s macro `P_PIAX ok, sel, bad[, yok, ysel, ybad]` is the PIA turn's check, its three ways out each a jump with DDRA and DDRB put back; the optional values go into Y before the jump. The PIA turn (`romid/chips.asm`) is `P_PIAX rid_sh, rid_sh, rid_sh, RT_PIA_OK, RT_PIA_RS, RT_PIA_BAD`: its display bank (20) is byte-identical (md5 as before), and every ROM-phase bank, the standalone, the tapes and the disks keep theirs; only the 8 Mbit's banks 5-9 changed.
- `handover` (`main.asm`) opens with `P_PIAX ho_go, ho_pia, ho_pia`; `ho_go` is the old code. The show bank's `ho_pia` (`show.asm`) ends in `jmp show`: the probes, then the round from its start, Y bit 7 clear. (Task 5 assembled `handover` in every program bank, each other bank's `ho_pia` a switch to the show bank's phase 0, though none jumps there; ruling R52 keeps it in the show bank alone.)
- Row 22: with `RAMOK` and `$0400+$413` bit 4, `DT_KEYS_PIA`, `NO GO ON (PIA) SELECT=TONES OPTION=FLASH` (`text.txt`), picked in blank row 21 after the `RAMOK` (no new register write). The line is the show bank's alone: `build.py`'s `rid_texts` leaves it out of the turns' banks (as `SPK`), whose kernels assemble none of the new code (`.ifndef RIDTURN`: they never have the RAM passed), and `mkdtext.py --std` leaves it out of the standalone. That keeps bank 20's bytes, which the plan asks for; `build.py` is one more file than the plan's list.
- The cost: `P_PIAX` 115 bytes; free before the font, the show bank 785 -> 606, stage A's banks 479 -> 357, the first dead bank 2,673 -> 2,551 (Task 5); after R50-R52 the show bank 606 (R50's 48 bytes came out of a `NOCROSS` page padding in the speaker's tones), stage A's banks 504 and the first dead bank 2,698 (no `handover`, `ho_go`'s 25 bytes with it). A good PIA's way through is 103 cycles: `go-pia-ok` and `-xl` hand over at 20.0-20.5 s, `stagea-time` and `show-pass` unmoved.
- `deadtest.py --static`'s hand-over rule: only the show bank's labels have `HANDOVER` (R52); `HANDOVER` is `LDX $D300`; the gate uses no stack, zero page or RAM and its JMPs are `ho_go`, `ho_pia`, `ho_pia`; `ho_pia` is R50's bytes; `ho_go` to `JMP $BFE0` as before; and from the listings every jump into `handover` lands on the gate and no dead bank has another `JMP $BFE0`. Its store rule (R50): every write below $A000 in the show bank's listing is a named one, and the only ones to stage A's results are FX1's in `spk_loop` and R50's in `ho_pia`, each behind a `RAMOK`.
- **Since the flow-first plan's Task 6 (c254f76 and its fix round 1):** `P_PIAX` is the suite's `piachk`'s alone (until that plan's Task 7). The PIA turn is `P_PIAF rid_sh, rid_sh, rid_sh, RT_PIA_OK, RT_PIA_RS, RT_PIA_BAD` and `handover` opens with `P_PIAF ho_go, ho_pia, ho_pia` (`HANDOVER` is `LDX $D303`): the same three ways out, but reads first, `$D301` alone written, $00 and $04 only, and the one register it changed put back, so no select fault can move an XL/XE's port B pins on either reset (the PIA write table's section 6.3; `docs/DEVELOPMENT.md`, "The PIA first"). `P_PIAF` is 161 bytes. The 8 Mbit's round runs it before the RAM test and stores nothing in a PIA that fails it (`sbns`).
- **Since the flow-first plan's Task 7:** `piachk` (the tapes', the disks' and the cartridge's chips bank's) is its reads first, $38, `P_PIAF`, $3C; `P_PIAX` is gone. The cartridge's bank 0 no longer has `piachk`: its boot runs `P_PIAF` itself, after the RAM size and before anything but `entry`'s PACTL $3C is written to the PIA, and only its ok way gets the set-up and `MACHTEST` (`boot.asm`; `docs/DEVELOPMENT.md`, "The suite's boot writes the PIA failsafe"). The boot disk's `dchain` writes PORTB $FF only where PORTB and PBCTL read differently (`NOPBCHK`: its ROM piece and RAM8, no room).
- **Since the flow-first plan's Task P1:** `P_PIAF` reads twice what it reads first, PBCTL (bits 0-5) and, with its bit 2 clear, DDRB (the store its ok way puts back), and a pair that differs is its bad way with nothing written: read once, one misread was put back as the round's result (a false `DEAD TEST -- PASS` where it cleared bank 2's bad bit; `docs/DEVELOPMENT.md`, "A probe that fails mid-round"). 167 bytes (151 after Task 9's fix round 1).
- Checks: `go-nopia-noise-{800,xe}-{good,bad,none}-s1..12`, `go-overvolt-{800,xe}-s1..12`, `keys-pia-bad` (and `-800`), `c-pia-{a0,a0h,a1,a1h}-key` and `-xl` (Task 5 had `go-xl-pia-*` as well, the same runs as the `-xl` twins: dropped), `ho-pia-names` (and `-800`; on A0 at 1 until FX8), `go-pia-late-800` and `-xl` (R50), the covers `go-nopia-pass-{800,xe}-s1..12` (R51), `go-pia-ok`, `-xl`. RED on v0.16 (seeds 1-3): the select-fault, overvolt, keys and names checks all; `go-nopia-noise` 11 of 18 (the others never handed over in 45 s); `go-nopia-pass` none (no seed's chance pass came by 60 s). On the gate build all 12 seeds of the three sweeps PASS, on both buses.
- The boot disk under the overvolt model's PIA and GTIA out: see the ledger (Task 5, Step 4; open question 7).
- **Rulings R50-R52 (Task 5's review).** R50: the gate's refusal names the PIA. Before it, a PIA that failed after stage A passed it (a contact that lets go, `--piaaat`) was refused with nothing to say so: row 22 is picked from stage A's `R_ROMBAD` bit 4, set at power-on or not, so the pass replayed `DEAD TEST -- PASS` with a blank keys row and the charge every 15 s, for ever (fs rules T1 and T2). Now `ho_pia`, behind a `RAMOK`, sets `R_ROMBAD` bit 4 (`$0400+$413`) and writes `BAD` over row 12's `PIA OK` (`$0400+120+33`, where stage A's `BADAT 33` writes) before its `jmp show`: A only, straight-line, into stage A's page alone. The screen, the serial console's next send of the row, the verdict, row 22, the code and the phrase then name the PIA (`go-pia-late-800`: the refusal at 17.45 s, "pia bad" at 24.3 s; `-xl` 18.20 s and 25.0 s). With no RAM passed it writes nothing (the no-RAM round has its PIA turn). Cost if wrong: two more stores into proved RAM behind a `RAMOK`; a chance `RAMOK` with the PIA out writes into RAM that may be bad, harmless as nothing goes on. R51: `go-nopia-pass-*` are covers (a chance pass needs stage B's S at 0, about 1 seed in 256, then four clean reads), and `go-pia-late-*` is the pass path's discriminating check. R52: `handover` is assembled in the show bank alone, as no other bank reaches it.
- Interim until phase 1, like the gate itself: fs branches 4c and 8a carry R50 as such.
- **Ended by the flow-first plan's Task 8** (its call C11; R31): the gate, `ho_pia` with R50's stores, `DT_KEYS_PIA` (`NO GO ON (PIA)`) and its `mkdtext.py --std` entry are gone. Since that plan's Task 6 nothing is stored in a PIA that fails the round's probe, and since Task 8 a bad PIA's round runs in its own banks (`NOPIABK`, `SPKNPBK`) reading nothing of it: bank 1 by S alone (the store-free RAM test's), banks 2 and 3 `NOT CHECKED (PIA)`. So a fresh press goes on exactly when this round's RAM test proved bank 1, the PIA good or bad, and the suite names the PIA at its boot (`FOUND: ? (PIA BAD)`). The checks above were rewritten to that: `c-pia-*-key*` and `go-nopia-noise-*-good-*` go on, `keys-pia-bad*` show `ANY KEY=GO ON`, `ho-pia-names*` name the PIA and then go on, `go-pia-late-*` stay (no key) with `go-pia-late-key-*` beside them (on), `go-nopia-pass-*` never a pass, never on, `go-overvolt-*` never on (`docs/DEVELOPMENT.md`, "The bad-PIA round").
- Measured on A0 (`--piaa0 1 --piaaat 5`). A1 letting go is not named on the screen: the sticks' read already gets DDRA or PACTL, up and down held, so the screen is off and the code begins again every frame, as with A1 from power-on (`c-pia-a1`). With A1 at 0 from 5 s the gate still refuses at 17.45 s and sets `R_ROMBAD` bit 4 (`$10` at the end), unseen; with A1 at 1 the pass turns into that dark fault at 5.5 s and the gate is never reached.
- Not checked: a PIA that lets go during a fault round with another fault already found. Row 12 and row 22 then name the PIA, but the code and the phrase stay the first fault's (`skr` speaks `R_ROMBAD`'s lowest set bit).

### FX3. The suite hangs on a stuck VCOUNT

**Today.** With ANTIC's VCOUNT stuck and RAM good, any key goes on from the chip fault (Mike decided it still should: A 4). The suite's frame wait has no count (`src/system/common.asm:134-142`):

```
vsync	lda VCOUNT
	cmp #124
	bcc vsync
vs_2	lda VCOUNT
	cmp #124
	bcs vs_2
	rts
```

Stuck at 0 it never leaves the first loop, stuck at 200 never the second. Confirmed on the XL/XE: the hand-over at 25.18 s, the suite blind, then the end inside `vsync` at PC $B67D (stuck at 0) and $B684 (200); on a 400/800 $B67A and $B684. Callers: `t_kb.asm:90`, `t_con.asm:19`, `t_joy.asm:25`, `t_pad.asm:29` and `:123`, `common.asm:172` and `:620`, `cart/hello.asm:105`. Other bare VCOUNT waits: `tape2/main.asm:610-613`, `:1277`, `:1306-1309`; `t_gtia.asm:87`, `:102`, `:123`; `t_gtia2.asm:116`, `:133`. The suite's own picture check fails too (`src/common/display.asm:38-50`, `:76-83`), so it runs with no picture: borders and beeps only.

Mike's answer 7 ("'antic bad' 7 o, long, short high long low, screen flashing and rolling") is the dead test's round working: nine rounds in 120 s, no freeze, on both machines.

**The fix.**
1. `vsync` gets a count, paced by WSYNC as the dead test's `WAITVC` is (`framemac.asm:43-60`): at most 256 tries of two lines on each side, then on, with a flag that says the frame clock is missing.
2. The other bare waits get the same count (and the ROM map cartridge's `dmaon`, `src/rommap/main.asm:323-327`). The GTIA/ANTIC test's waits are raster-timed on one exact VCOUNT value (`t_gtia.asm:87-89`), so there the bare poll stays, inside a two-byte count with no WSYNC; test 7 is skipped with no picture (`t_gtia.asm:35-37`) and is Mike's to try.
3. With the flag set, a test that needs frames fails with its sound; it never waits for ever. (Revision 2.1) **With VCOUNT stuck there is no picture**: the suite's display check needs VCOUNT under 10 and up to 100 or more (`display.asm:73-78`), so `DISPOK` is 0 and ANTIC stays off (`tape1/main.asm:144`, `system/common.asm:37`). The user gets each test's fault sound and a fault at the end. `NO FRAME CLOCK` on the result line is read only where the picture is up and the clock missing (VCOUNT topping out between 100 and 123), and goes in where the image has room.
4. This is the suite, with RAM: a counter in RAM is fine. Each format carries the change only where it has the code and the room.

**Proof.** New checks `vc-stuck0` and `vc-stuck200` and their `-xl` twins (`--vcountstuck 0` and `200`, keys at 25, 100, 110, 120 s): the suite's sound after 100 s (doom on POKEY, the speaker's beeps), not a hang in `vsync`. All fail on v0.16 (it writes until about 95.8 s, then sits in `vsync`). `vc-top110` (`--vcounttop 110`): the picture is up and the result line says `NO FRAME CLOCK`. A static rule: no loop in `src/system`, `src/common`, `src/tape2`, `src/cart` or `src/rommap` reads VCOUNT without a counter in the loop.

**As built (D3 Task 8).**
- `vsync` (`system/common.asm`): each side 256 tries, read at once and then every second line (two WSYNCs), as `WAITVC`; a side that runs out sets `NOCLK` (`vars.asm`, BSS+$EC, among the system tests' bytes $E0-$F3; cleared with the BSS page at the suite's entry) and returns. Uses A only, X kept on the stack. Assembled only where something waits on frames (`NEEDVS`, `system/main.asm`: the tests below, `yesno`, the menu), so the ROM test's tape, its boot disk piece, the results piece and the video tape no longer carry it.
- `tframe` (`NEEDNC`: tests 2-5 and the "hello"'s wait for its answer, `cart/hello.asm`; `t_pad`'s `potscan` too): `vsync`, then with `NOCLK` set `tnoclk`: S back to $FF (it is $FF at every test's top), IRQEN 0 (t_kb's BREAK latch, the "hello"'s keys), item 8 (`NCITEM`, bit 7) in `BADMASK[TEST]`, `tend`. Item 8 is no other test's but paddle 8's on a 400/800 (test 5 fails at its first frame, before the open-input check, so with the clock missing it is the clock's). `tline` says `TEST n FAIL, NO FRAME CLOCK` for item 8 with `NOCLK` set, in place of the numbers; the menu and the results page show `fail 8`. `yesno` and the menu keep plain `vsync`: they wait for a press anyway.
- Test 7: the five raster-timed waits (`gt_lp`, `gt_w`, `gt_z`, `gm_lp`, `gm_w`) keep their bare poll in a two-byte count, X and Y (each site loads both again after: confirmed for all five; at `gm_w` only `gwave` and `joyc` use Y, each loading it), 64K tries, no WSYNC: the match a few cycles later at most. Not run in the simulator: its bands on a good machine, to be looked at on hardware, go on Mike's D3 list.
- `src/tape2`: `rwait` (the refresh check, BOUNCE builds) counts each side of its frame with `RWCNT` (`CLKVC`'s byte, set again after; X and Y are its frames and seconds), WSYNC-paced; `swframe` as `vsync` (Y, which `tick` uses anyway); `sw_vb` a two-byte count round its bare poll (the match a few cycles later at most: still in the blank). The ROM map's `dmaon`: X, WSYNC-paced, 256 tries (with `--vcountstuck 100` it now makes its passes: PASS 7 by 30 s, a scratch run).
- No room: `diag-8k-03-input` (2 bytes free) and `diag-8k-memtest` (7). build.py gives them `BAREVC`: v0.16's waits, byte for byte (both images' bytes compared with v0.16's build: only the patched sum differs, as ever), `tframe` = `vsync`, and `frame_report` prints them with the images whose tests fail with `NO FRAME CLOCK` (every other with tests 2-6: the 8k ports tape, the 16k system and hello tapes, the controls tape, the 32k+ tape, the disk set's 16K sound disk, the boot disk's INPUT, PORTS and SOUND, the cartridge's banks 1 and 2). Room left: the cartridge's banks 1 and 2, 338 and 262 bytes; `diag-8k-02-rom` 34 (it lost `vsync`).
- Checks (`deadtest.py`, call P3): `vc-stuck0`, `vc-stuck200` and their `-xl` twins (`--vcountstuck`, a key at 25 s, START at 100, 110 and 120 s): the hand-over at 25.0 s; tests 2, 3 and 4 fail in turn, the doom on POKEY (AUDF1 121) and 15 beeps of 981 Hz on the speaker from 100 to 125 s (their doom twice, twice, once); 1,000 writes or more from 110 to 125 s (`carttest.writes`); `NOCLK` 1 at the end (`--bss 0x0800 --peek EC-EC`, its place checked in `cart8m-sysa.lab`). The final result isn't reached by 125 s with these presses, so `vc-stuck0-final` and `-xl` (fix round 1 of the task review) press on: START every 5 s from 100 s (tests 2-5 fail in turn, each with its doom), at 120 s test 6, its four voices answered yes at 122-128 s, then the "hello" plays (its speaker word at 131.4 s) and its answer's wait gives up from inside `hello` (`tnoclk` at depth 2: S back to $FF, `tend`), so test 6 fails (doom at 134.8 s, none before); START at 140 s test 7, skipped with no picture, passes (green, no doom); START at 144 s the final result, a fault (red, the doom, 6 beeps of 981 Hz by 152 s), the writes going on; at the end `BADMASK` $80 (item 8 alone) for tests 2-6, `TEST` 8 (the final's) and `NOCLK` 1. RED on 985ba66's build: every part after the hand-over. Mutant: `hello`'s wait on plain `vsync` (no fail there): both fail (no doom for test 6, the press at 140 s answers the "hello", no final). The check can't see the stack reset itself: with `tnoclk`'s `ldx #$FF`/`txs` made NOPs both still pass, since nothing after `tnoclk` returns past the test's top (each test's flow goes on by `JMP`s) and the 2-4 bytes a fail leaves are far from filling page 1 in one walk; it pins the exit from depth 2 to `tend`, the next tests and the final. `vc-top110` and `-xl` (`--vcounttop 110`): ANTIC bad in stage A (`R_ROMBAD` bit 1), the hand-over at 25 s, the suite's picture and `TEST 1 PASS`, START at 98 s to the menu, START at 103 s to test 2: `TEST 2 fail, NO FRAME CLOCK`. `--static`'s `static_suite_vcount`: 42 loops read VCOUNT, each with a counter but five under `BAREVC` and the ROM map's main loop and window (not waits), named. RED on v0.16: the four `vc-stuck` checks failed every part but the hand-over (no doom, no beep, no write after 100 s; no `NOCLK`), the two `vc-top110` only the text (v0.16 sat in the menu's `vsync`, $B67A), `--static` named 13 loops. Mutant (`vsync`'s count taken out: each side a `JMP` back): `vc-stuck0`, `-xl`, `vc-stuck200`, `vc-top110` and `--static` fail.

### FX4. Display lists that never end (waits; not in D3)

Unchanged from Revision 1, and still waiting: Mike's answer 7 doesn't say whether a key came before the earlier "freeze" (open question 6). No freeze with no key was seen in 46-120 s on either machine.

**Today.** The frame kernel points ANTIC at a row fragment at each row. A fragment is four bytes (`$42 lo hi $00`), back to back, with no end of its own: ROM fragments at $B600-$B64F are followed by an unused table (`01 E0 04`, which ANTIC reads as "jump to $04E0"); stage A's RAM fragments at $07C0-$07D7 are followed by leftover bytes that send ANTIC to $2322 and from there into the OS font. With VCOUNT stuck the kernel re-points ANTIC only every 25 to 40 lines, so ANTIC can run off the end and read RAM, the font and chip registers as a display list. Any ANTIC fetch in $D500-$D5FF sets the MaxFlash bank or switches the cartridge off under the CPU (`cart_logic.vhd:621-628`; `address_decoder.vhdl:710-714`).

**Not a proved cause.** The simplest reading of "freezes" is FX3: a key after "antic bad" hands over and the suite's `vsync` never returns. The fault changes only what the CPU reads at $D40B (`fault_inject.vhd:799-800`, `:822-829`), a byte walk never reached $D5xx, and the simulator has no ANTIC fetches.

**The fix, if the answer points here** (he pressed nothing and it still froze). With D4 Task 3, where the frame probe drops to the plain show when ANTIC's clock is out:
1. Every row fragment, in ROM and in stage A's RAM rows, ends with a jump-and-wait to a blank list in ROM (six bytes a fragment, not four).
2. The pointer's two bytes are written where a fetch between them is harmless.
3. The simulator walks ANTIC's display list each frame as bus reads: a fetch outside ROM and proved RAM is reported, and one in $D5xx switches the bank.

**Proof.** A static check, **for a good PIA only**: from every pointer the dead test writes to DLISTL/DLISTH, every byte ANTIC can reach is a display-list byte in ROM or in stage A's proved page, and none is in $D500-$D5FF. (With a bad PIA, `OSROW` points ANTIC into a page chosen by a PIA read, `frame.asm:28-41`: FX2's and phase 1's.) New `wait-vc0-closed` and `wait-vc200-closed`: 110 s, no stray fetch. On the MiSTer: VCOUNT stuck at 0 and at 200, no key, two minutes each, the words still coming.

### FX5. `ALL PASSED` after the dead test said a chip is bad

**Today.** After the dead test calls a chip bad, a key (or START, on the speaker's screen) goes on and the suite's RAM summary says `FAILURES: 0`, `ALL PASSED`, with the charge. Confirmed on the XL/XE after `GTIA BAD`, `ANTIC BAD` (VCOUNT tops at 128, and stuck), `POKEY BAD` (code 9), `PIA BAD` (A0 at 1), and after POKEY out and timer 4 dead with START (`ALL PASSED` and the charge at 39.86 s). After an OS fault test 1 names the chip later; after a chip fault nothing does. The suite's own picture check wants only a VCOUNT minimum under 10 and a maximum of 100 or more (`src/common/display.asm:76-83`).

**The fix.** A chip the dead test called bad is a fault in the suite too: red, doom, the chip's code (G10, fs rule T2).

**How the suite knows.** Not by a carried byte (the bank's tail at $BFE0 loads X and uses A, `src/cart/romsum.asm:11`, and the suite's own RAM test runs first). **The cartridge's suite runs the dead test's quick chip probes again**, after its RAM test and before its summary: GTIA's collision; VCOUNT's top; POKEY's `P_POKEY0`, the RANDOM-change check, timer 1 and `P_TIMER`; the PIA's cross-check. Answered by running the probe again, never by a remembered flag. Cartridge only; the RAM formats keep what they have and the guide says so.

With a probe failed:
- the summary's last line reads `RAM PASSED  POKEY BAD` (the part's name), never `ALL PASSED`;
- the border is red and the sound is doom, the chip's code (rows 26-29) and the closer; never the charge, never the notice;
- the final result is a fault.

The PIA probe names the PIA, but on an XL/XE with port B out of reach the suite's machine line is still wrong: that is FX9.

(Revision 2.1) The probes run in the cartridge's bank 0, which has no `vsync` (it is in the system banks), so they count their own frames as stage A's `FRAMES` does; bank 0 has 837 bytes before its font, and a bank of its own if that is not enough. GTIA's collision probe is skipped with no picture or with ANTIC bad, as stage A skips it. The PIA probe is the suite's `piachk` (FX9), which reads the control registers before it writes them: with A1 at 0 a write meant for PBCTL would land in port B's latch, the XL/XE's MMU. It also answers Mike's "two faults went undetected", "PIA A1 at 0/1 from 30s" (codes 22 and 23): they start in the suite's RAM test, before its summary.

**Proof.** A key or START at 20-25 s: `ho-gtiadead`, `ho-vctop128`, `ho-pokeydead`, `ho-nopokey`, `ho-t4dead`, `ho-xl-piaa0h` (`--xl --piaa0 1`), and `-xl` twins of the first five; `ho-nopokey` on the 130XE setting's random bus; `ho-pia-a1-30` and `ho-pia-a1h-30` (no key, both machines). The summary never contains `ALL PASSED`, the border is red, doom and the part's code play, the charge's rhythm never plays, the part is named. All fail on v0.16. A twin with no fault: `ALL PASSED` and the charge, as today. Not checked: whether a 16K 400/800's summary comes before 30 s.

**As built (D3 Task 10; rulings R53-R55).**
- `chipchk` (`src/common/chipchk.asm`), in the 8 Mbit's bank 0 only (since R58, below: the chips' bank; `stage2.asm` with `ROM`: `CHIPCK`), runs after `xebanks` (the RAM test's last bank) whether or not there is a picture, and returns `R_ROMBAD`'s bits: ANTIC (2) by stage A's VCOUNT rule (12 x 256 reads, top 130 or 155 and a wrap, three tries); GTIA (4) by player 0's collision (stage A's `chips.asm:100-120`; GRAFP0 at column 13, under the title bar's inverse text; skipped, not `BAD`, with `DISPOK` 0 or ANTIC bad); POKEY (8) by `P_POKEY0`, `P_TIMER`, RANDOM changing in 16 reads and timer 1 across two frames; the PIA (16) by `piachk`. Frames are counted by its own `ck_frames` (stage A's `FRAMES`: bank 0 has no `vsync`). IRQEN goes back to $40 (the S latch) and AUDCTL to 0. Its work bytes are zero page $86-$8B.
- `piachk` (`src/common/piachk.asm`), made here as Task 9's Interfaces say: PACTL and PBCTL read first (`AND #$3F` = $3C, else carry set and nothing written: P13), then $38, `P_PIAX`, $3C. At `chipchk` port B's latch is $FF (`boot.asm`; `underos` and `xebanks` put PORTB back).
- The result is kept in the suite's own results (R55) as `CHIPBAD` = `BADMASK+0`, the RAM test's own entry (test 0's). Not a bit of `BADMASK+8`: its eight bits are the RAM's banks 1-8 (all used on a 130XE), and test 1's RAM rule (`ramstate`) reads any of them as a RAM fault, which would take test 1's verdict away (R55: "test 1 passed").
- With a part bad: the summary's row 16 `RAM PASSED ` and the parts (`putparts`, `info.asm`, the tree's order), `FAILURES` counting each; `fin` to `report`, which plays the first part's code after the banks' (`report.asm`'s `CHIPCK`, as a ninth bank): `T_RLONG` x 7 (ANTIC, GTIA), 6 (POKEY) or 4 (the PIA), one `T_RSHORT`, `T_END`; doom first, red, never the charge or the notice. The summary goes on as a fault's does (a press, or after three codes). In the system banks the final takes `CHIPBAD` as a fault (doom, red) and the results page's line 0 names the parts (`0 RAM, BANKS      GTIA BAD`); test 1 still passes with its own tune.
- Measured (the simulator): T, the summary's red, 35.20-35.27 s on the 400/800 and 39.91-39.96 s on the XL/XE with a key or START at 20 s; with no key (the PIA's cases) 32.68 s and 38.14 s, and 33.45 s on the XL/XE with A1 at 1 from 30 s (`underos`'s switch reaches PBCTL then: bank 4 not found). Codes 22 and 23 (A1 at 0 or 1 from 30 s) are caught on both machines: `RAM PASSED  PIA BAD`; with A1 at 0 on the XL/XE `piachk` writes nothing, so `FOUND: XL/XE` and `TEST 1 PASS` (96 s) hold. A 16K 400/800's summary time against 30 s is still not checked.
- Bank 0: 730 bytes used, 107 left before the font (`chipchk` 400 with `ck_frames`, `piachk` 156, the library's `putparts` and the report's code 109). The system banks: 242 and 171 bytes free.
- Checks (`deadtest.py`, P3): `ho-gtiadead`, `ho-vctop128`, `ho-pokeydead`, `ho-nopokey`, `ho-t4dead`, `ho-pia-a1-30`, `ho-pia-a1h-30`, each with `-xl`; `ho-xl-piaa0h`, `ho-piaa0h-800`; `ho-gtiadead-final`, `-xl` (measured presses on to the final, R55); `ho-nopokey-noise-s1..6` and `ho-nopokey-xe-s1..6` (R53: POKEY out from just before `chipchk` by `sim.py --nopokeyat`, `CHIPBAD` read from BSS; from power-on a random SKSTAT reads as S and skips the RAM test, gap row FX5-S, D4); `ho-none`, `-xl` (covers). The tone count is `notecount()`: voice 1's notes by AUDC1's on-writes with AUDF1 as it is then (R54). Mutant (`chipchk` returning 0): every chip check fails.

**As built (D3 Task 10's follow-up; rulings R56-R58).**
- R58: `chipchk` is in a bank of its own, the chips' bank (`src/cart/chipbank.asm`, `CHIPBK` 115: the first after the word banks, so no other bank's number moved; `build.py` works it out from the layout, and the checks read it, and test 1's count, from the build's labels). Bank 0's `stage2.asm` calls it by `chips`: a 10-byte stub copied to low RAM ($0600, as `undercart` runs from there) writes $D500+`CHIPBK`, JSRs the bank's $A006 and writes $D500 (A, the result, kept). The bank carries the suite's font, characters 0-63, at $BC00 as bank 0 does: the RAM test's screen stays up while it is in, and GTIA's probe needs the title bar's characters lit (with $FF bytes there an inverse character is unlit). Test 1's self-check covers its CRC32, the last of 88 banks. Bytes: bank 0 602 free before its font (107 before), the chips' bank 6,525 free before its font copy; the system banks 130 and 73 bytes free (242 and 171 before: R57's lines and the self-check's bank).
- R56: GTIA's probe can't be passed by a random bus: its PAL flag agrees with VCOUNT's top (stage A's rule, `chips.asm`'s PAL test), then P0PF `AND #$0F` is 4 (PF2's bit alone: ANTIC mode 2 is hi-res, whose lit pixels GTIA reports as PF2, Altirra's `gtia.cpp` and the fault core's `gtia.vhdl` alike) on 8 reads running, then 0 on 8 reads running after player 0 is off and HITCLR; still skipped, not `BAD`, with `DISPOK` 0 or ANTIC bad. A random byte meets it about 1 time in 2^67 (the one read each way before, 1 in 256). The simulator's collisions read PF2 ($04, not $0F), and `--nogtiaat SECS` takes GTIA out from SECS on (from power-on a random CONSOL presses START and the dead test hands over at once). RED: a scan of the simulator's draws found 13 seeds in 1-3000 where the old probe passes GTIA out (seed 145 the first); seeds 145, 335, 475 and 521 each ran on 1c88b5d's build on `BUS800` and on `XE3` with `CHIPBAD` 0 at the end, and seeds 1 and 2 with 4.
- R57: with only a chip bad the menu's line 0 says `FAIL`, never `PASS`. With the RAM failed and a chip bad too, the summary names the parts on a row of their own (15, over the RAM's detail): `RAM FAILED  GTIA BAD`; the results page's line 0 puts them after the RAM's items (`0 RAM, BANKS      fail 2 GTIA BAD`) when the line has room for them (`partcols`), else on row 12 (`0 OTHER CHIPS` and the parts). The code plays the RAM's codes first, then the first chip's (as Task 10 built it).
- The copied logic is one copy: `probe.asm`'s `FRAMESX` (the counted frame wait: stage A's `FRAMES` is `LDX #n` and it, `chipchk`'s `ck_frames` calls it) and `P_POKEY1` (RANDOM changing and timer 1, after `P_POKEY0` and `P_TIMER`: stage A's `chips.asm` and `chipchk` both). Every dead-test image is byte-identical: the standalone `763fc278...`, the 8 Mbit's banks 5-114 `ae60e089...` (their md5, as at 1c88b5d).
- Checks: `ho-nogtia-noise-s1..6`, `ho-nogtia-xe-s1..6` and `ho-nogtia-noise-old`, `-xe-old` (seed 145: RED on 1c88b5d's build); `ho-ramgtia`, `-xl` (R57: a bank bad and GTIA dead, walked to the results page); `ho-ramchips-row12`, `-xl` (two banks bad, GTIA and POKEY: line 0 full, the parts on row 12); `ho-gtiadead-final` wants the menu's `fail`; `self-poke-chip`; `--layout` the chips' bank's entries, CRC32 and font; `--static` the simulator's `--nogtiaat` and its PF2. The review's gaps: every chip check wants no green ($C8, $CC) in its code's round; `ho-t4pia`, `-xl` (two parts: POKEY's code, not the PIA's); `ho-none`'s charge in the summary's own window; `ho-pia-a1-30-xl`'s `FOUND: XL/XE` looked for from T on. Mutant: `piachk`'s reads first taken out fails `ho-pia-a1-30-xl`.

**As built (D3 Task 12's fix wave; ruling R67).** `ho-nogtia-xl` (`deadtest.py`): GTIA out from power-on on XL3's $FF bus, the machine and fault Mike ran, where the PAL gate passes ($FF reads as NTSC) and the 8 collision reads decide: stage A's `R_ROMBAD` bit 2, a key at 20 s hands over (20.01 s; CONSOL reads no key on $FF), `chipchk` at 39.79 s, `RAM PASSED  GTIA BAD`, never `ALL PASSED`, GTIA's 7 long (AUDF1 96) at 42.89-47.69 s, never AUDF1 81, `CHIPBAD` 4; no border or speaker assertions (GTIA's writes are lost). A cover (0ca65d3 does it). `a-nogtia-noise`'s XE3 twin, `a-nogtia-xe-s1..12` (the 130XE's bus varies too): bit 2 on every seed, the hand-over at 2.92-3.02 s.

### FX6. Doc rows that promise what the default core doesn't do

Words only. In the fault core's `docs/faults-design.md` section 11.3 (the roadmap's step F1) and its test kit. Revision 1's line numbers were wrong (`:1204` is "OS $D800 chip out", not PIA out; there is no "from 30 s" row at `:1227`; VCOUNT is `:1216` and `:1237`). Corrected, with the rows the XL/XE runs add:

| Where | Says today | Should say |
|---|---|---|
| 11.3's opening (`:1187-1190`) | the empty-read settings for a sim match | add: "Like hardware" gives a random byte on a 400/800 and on the 130XE setting, and $FF on an XL/XE at 64K (`fault_inject.vhd:782-784`; `fault_config.vhd:165-166`); several rows differ by machine |
| OS $E000 / $D800 chip out, with RAM (`:1203-1204`) | `NOT THERE`, "ROM not there" | 400/800 only: no effect on an XL/XE (`fault_inject.vhd:811`). With "Like hardware", `UNKNOWN`, "ROM bad" (after FX7: `UNSTABLE`); `NOT THERE` only with "Last bus byte" |
| the same, no RAM (`:1225-1226`) | `NOT THERE` | `UNSTABLE` on the random bus; and, until FX11, the good partner chip reads `WRONG SET` |
| OS $D800 / $F000 bit flaky | no row | a row each: with RAM `unknown`, "rom bad" (FX7: `UNSTABLE`); no RAM `UNSTABLE`, the partner `WRONG SET` until FX11. $F000 needs the OS's own reset path to get through it, which the simulator doesn't run |
| XL/XE, OS $C000 bit flaky (`:1207`, `:1228`) | the `OS XL/XE` line not a pass; no RAM: $C000 `UNSTABLE`, $F000 `UNKNOWN` | with RAM `OS XL/XE unknown` and `OS $C000 unknown`, "rom bad"; no RAM $C000 `UNSTABLE` and **$D800, $E000 and $F000** `UNKNOWN` (one chip, judged whole, `USER-GUIDE.md:437-441`) |
| POKEY timer 4 dead (`:1210`) | "the pass's charge on the speaker; START goes on" | after FX1: a red border, doom and POKEY's code on the speaker |
| PIA DDRs read FF (`:1211`) | `PIA BAD`, four long, one short, at the first look | `ZERO PAGE OK`, `STACK OK`, every bank `NO RAM`; the PIA named by the no-RAM round about 41 s (400/800) or 47-53 s (XL/XE) later; the same on every machine |
| PIA out (`:1212`) | "`PIA BAD`; the bank rows may be wrong" | XL/XE 64K: calm, `ZERO PAGE BAD`, `STACK BAD`, banks `NO RAM`, `PIA BAD` at about 40 s, never goes on. 400/800 or 130XE: the rows flicker, the screen comes and goes, nothing is named, and a key goes on (until FX2) |
| PIA A0 pin at 0 (`:1213`) | "banks 1 and 2 share one result" | XL/XE: the machine read as a 400/800 and its OS as three unknown chips, "rom bad", `PIA BAD` shown, never spoken (until FX8); a key goes on to `FOUND: 400/800  RAM 48K` (until FX2, FX9). 400/800 16K: bank 1 `NO RAM` (bank 2's absence lands in bank 1), then `PIA BAD: REGISTER SELECT` |
| PIA A1 pin at 0 or 1 (`:1214`) | "no hand-over" | true with no key. On an XL/XE a key goes on from the dark screen (until FX2), and the suite says `FOUND: 400/800  RAM 48K`, `ALL PASSED` |
| PIA A1 at 0 / at 1 from 30 s | no with-RAM row | the dead test passes and hands over at about 17 s (17.39 s on a 400/800, 17.72 s on an XL/XE), so it never meets the fault. On a 400/800 nothing shows. On an XL/XE "at 1" gives the suite's `7 BANK 4 $C000-$FFFF NOT FOUND`, then test 1 fails the OS (until FX9). To see it in the dead test: "RAM fault: Bank missing, All" as well |
| VCOUNT stuck at 0 / 200 (`:1216`, `:1237`) | "the rows out of place" | junk in mixed modes; after a key the suite has no picture (until FX3: it hangs) |
| PIA out, no RAM (`:1233`) | the OS lines, `ANTIC OK`, then `PIA BAD` | that only on the quiet bus. 400/800, random bus: the ROM phase never comes and the PIA is never named in 75 s. XL/XE 64K: the OS lines, then `PIA BAD` at about 40 s, only C, D and the PIA spoken |
| PIA A1 pin at 0, no RAM (`:1235`) | "the PIA's line never comes" | it comes once (`PIA BAD: REGISTER SELECT`, "pia bad", 41 s on a 400/800, 47 s on an XL/XE); then the next round stops (FX12). (Task 11, R64: so on the core's buses, random or $FF; where missing RAM reads the last address byte, the first round stops and the PIA is never named) |
| `FAULTS-MENU.md:345-355`, `TEST-SCRIPT.txt:61-63` (gtia-out.flt, step 14) | "the words are still spoken" | true on an XL/XE at 64K. On a 400/800 or the 130XE setting the dead test goes on by itself at about 2 s, before any word (a scratch model's result: FX10, open question 5) |
| `FAULTS-MENU.md:38-41`, the kit's README | the OS from `games/ATARI800/boot0.rom` (rev 2) and `boot2.rom` | the OS is the one loaded last in the OSD (Hardware & OS), remembered in `config\ATARI800.f4` and `.f6`; Mike's XL/XE ran XE OS rev 3 (29F133F7). Say how to check which. (Revision 2.1: the kit's README is `_faultcore\README.txt` on the SD card, `:5`, and not in the core repo. The corrected text goes into the core repo as a tracked file, and Mike copies it to the SD card and the NAS himself) |
| `overvolt.flt` (no row) | - | per machine: calm, never goes on, on the 64K XL; goes on on the 400/800 and the 130XE setting (until FX2) (`matrix-xl.md:84`) |
| PIA A0 pin at 1 (no row) | - | `PIA BAD`, "pia bad", the OS fine, on both (`matrix-xl.md:80`) |
| `gtia-out.flt`, no RAM, random bus | - | one held note, nothing named (until D4: G12, fs 6f; `matrix-xl.md:354`) |

**As built.** The core's rows: Task C1, in the core repo (local), every row above and the three added. The diag's side (D3 Task 11): `docs/DEVELOPMENT.md`'s "The MiSTer fault core" says what the D3 cartridge does there, by machine (the empty bus of each setting, and each fault whose result the machine or a D3 fix changes); not the guide (Mike's docs rule keeps the MiSTer out of the user docs). The sources list cites the core's public repo for the FX rows.

### FX7. The with-RAM CRC-8 second pass

Mike: "crc32 should also do a 2 pass crc8 to report unstable like the no ram, sounds, lines exist." **Decided: built now, in D3** ("yes 1-4 your picks"). Two things stay true and go in the ledger:
1. **The code lives one phase.** It adds about 180 bytes of ROM-verdict code that rests on RAM, which his rule 9 removes in phase 1 (`2026-11-29-fault-suite-design.md:123-125`).
2. **The method is not the no-RAM reader's.** That reader finds `UNSTABLE` by reading each byte twice in a row (`romid/logic.asm:113-121`). Two CRC passes are about a quarter of a second apart, so a fault that changes slowly could get one name with RAM and another with none, until phase 2 (D7) reads every 2K twice.

**Today.** With RAM, stage A reads each OS chip once into a CRC32 (`src/deadtest/ramcode.asm:52-84`, the loop at `:199-229`). A chip whose CRC matches nothing is `UNKNOWN`; there is no "unstable" result (`:249-253`). Confirmed on the XL/XE: $C000, $D800 or $E000 flaky reads `OS XL/XE unknown`, "rom bad" with RAM; `UNSTABLE` with none; and test 1 says `OS XL/XE unstable` after a key (about 95 s).

**The design.**
1. On the first read of a chip, a CRC-8 is worked out beside the CRC32, from the same bytes.
2. Then a second read of the same chip, by CRC-8 only.
3. If the two CRC-8s differ, the chip's name number is a new one, `$FD`, **unstable**, and the CRC32 is not looked up or shown.
4. `$FD` shows `OS $E000   UNSTABLE`, letter for letter the no-RAM line (`romtext.txt:150`, `:167`, `:194`); serial sends the row as shown (`conbank.asm:77-93`); the voice says the part's letter and "unstable" (`words.txt:35`); the code is row 25's. On an XL/XE the chip is one, so its `OS XL/XE` line says `UNSTABLE`.
5. **Unstable is found before not there.** A chip out on a random bus then reads `UNSTABLE`, which matches the no-RAM line for the same fault.
6. Cost: about +0.25 s on a 400/800 and +0.5 s on an XL/XE. (Revision 2.1) About 570 bytes of stage A's RAM code, not 180: a CRC-8 routine, a second pass for each chip and the XL's halves, and an `UNSTABLE` row in each of the six `LINE` expansions (`stagea.asm:73-113`). With FX1's `P_TIMER` (108 bytes) and FX8 (about 115) that is about 790, against 360 free under $F00. So stage A's limit goes to $1700: stage B passed the whole bank, and the code then ends by B+$1BFF ($1FFF in bank 1, all an 8K machine has; $5BFF and $9BFF in banks 2 and 3). The CRC-8 table (256 bytes) is read from the cartridge's ROM, out of each stage A bank's 1,411 free.
7. All state is in the page stage B passed, in the four free work bytes RB+$420-$423 (`chips.asm:9-15` holds $424-$42A). In the bank-2 build every byte that runs with the self-test ROM in stays below $5000 (`ramcode.asm:231-233`): the CRC routines move to the front of the RAM code, and the `.error` covers them and `mxl`'s switch (`ramcode.asm:117-123`).
8. Two CRC-8s of random data agree 1 time in 256, so a chip out on a random bus reads `UNSTABLE` almost always, not always.

**Proof.** `a-romflaky-e` and `a-romflaky-d` (the real OS, RAM good, `--romflaky E000-F000:1` and `D800-E000:1`): the row says `UNSTABLE` with no CRC, the words are the letter and "unstable", the other chips are named right, the verdict is a fault. `a-xl-romflaky-c` (`--xl --osrom @29F133F7 --romflaky C000-D000:1`): `OS XL/XE` `UNSTABLE`. `a-nochip-e-noise` (12 seeds): `UNSTABLE` every seed; `go-noE000` (`tools/deadtest.py:667-670`) still hands over. `a-nochip-e-quiet`: `NOT THERE` still. A twin with a steady bad byte (`--rompoke`): still `UNKNOWN` (T5). A timing check on each machine.

**As built (D3 Task 4).**
- **The reads.** `crcpg` makes the CRC-8 `R_C8` (RB+$420) beside the CRC32 from the same reads: polynomial $07, init 0, crc = table[crc EOR byte], the no-RAM reader's table (`romid.asm`'s `rid_t1`, which stage A's banks assemble by its `RID_NEED_RID_T1` guard: read from ROM). The byte waits in an operand of the routine (15 bytes). `crc8pg` (35 bytes), beside it inside the widened `.error`, reads pages into `R_C8` alone. `R_C8S` (RB+$421-$423) keeps each slot's first CRC-8. On a 400/800 each chip's second read follows its first. On an XL/XE the 16K image is read again, with the self-test ROM switched in again for $5000-$57FF (the same switch: `mxl`'s two are one macro, `stagea.asm`'s `STREAD routine`, whose `.if` after the switch back checks each use below $5000 in the bank-2 build; fix round 1); the chip is one, so the halves' slots keep the image's first CRC-8 too, and all three idents say unstable or none (the halves' rows stay blank under an unstable image, as under a known one).
- **`ident`** returns `$FD` when the slot's two CRC-8s differ, before its `R_FLT` test (point 5). It reads them with A and X, and takes A back from `R_A`, where `CALL` keeps it. Both verdicts already took `$FD` as a fault (`ROM_REPL` and up), so `R_ROMBAD` bit 0 needed no change.
- **The row** is one routine, `unst`, which each of the six `LINE` expansions calls (28 bytes each, `unst` 15): `UNSTABLE` (`s_unst`), no CRC32, letter for letter `romtext.txt`'s line.
- **The words.** `R_IDS` alone can't give the letter: slot 0 is D on a 400/800 and C on an XL/XE. So `unst` keeps the first unstable chip's part (`LINE`'s new third argument, 0-3 for C, D, E, F) in a fifth work byte, `R_UNST` (RB+$42C, $FF from `rstart`). The show bank's `spkf` reads it first under `R_ROMBAD` bit 0 (`$0400+$42C`, with the RAM passed, as it reads `R_IDS`) and speaks `st_unst`'s phrase, the letter then "unstable" (`build.py`'s `speech_asm`, 12 nodes), ahead of "ROM not there" and "ROM bad".
- **The work bytes' check:** `WORKSPAN label, n, next` at `rend` (the macro in `stagea.asm`), every work label of `ramcode.asm` and `chips.asm` in the page's order, each ending by the next's start (RB+$42B, Task 17's `R_PCOL`, the one gap). With `R_C8S` moved to RB+$422 (a scratch mutant, not committed) the build stops there.
- **Measured.** RAM code 4,114 bytes (was 3,591: 523 more, not the plan review's 570: the 400/800's second reads 102, the XL/XE's 160, the six `LINE` branches 168 and `unst` 15, `crcpg` 15, `crc8pg` 35, `ident` 20, `crcnew` 3, `rstart` 5); 1,774 under $1700. In the bank-2 build `crc8pg` ends at $459D, and the code the first `STREAD` runs with the self-test ROM in ends at $4B60, the second's at $4C69 (919 under $5000). Each stage A ROM bank has 479 bytes free before its font (was 1,289: the template's 523, the table's 256, two more copy pages, 22, and `s_unst`, 9); the show bank 785 (was 813). Of the images only the 8 Mbit's changed (banks 6-9); the standalone, the tapes and the disks keep their md5.
- **Time.** A good machine hands over at 17.45 s on the 48K 400/800 (was 17.19 s: +0.26 s), 18.20 s on `XL3` and on the 130XE setting (was 17.70 s: +0.50 s), 17.64 s on a 16K 400/800 (was 17.39 s). `a-t4early`'s T moves from 1.836 s to 2.103 s (2.437 s to 2.938 s on the XL/XE).
- **Checks.** As in the proof, plus `a-unstable-b2page` and `a-xl-unstable-b2page` (bank 1 bad: stage A in bank 2's page) and `stagea-time`, `-xl` (`handed()` in the measured windows). `sim-romflaky` (`--romflaky E000-F000:3`) expected `unknown` from the dead test and now expects `UNSTABLE`. All 12 noise seeds read `UNSTABLE`: no seed was swapped. The windows the shift broke, each moved by it: `self-xl`'s look (`SELFXL`) 87.0 s to 87.5 s and the game checks' (`GAMET`) 87.5 s to 88.0 s, and `carttest.py`'s START press in `t1-skip-held` and `t1-skip-startstuck` 65.4 s to 65.9 s (test 1 now starts by itself at 65.5 s), all on an XL/XE (+0.50 s); `show-pass`, the `go-*` checks and the 400/800's windows held.
- **`sim.py`** (outside the brief's files): its text screen of a frame whose display-list pointer was written now leaves blank a row drawn with DMACTL's display-list DMA off, as its `--shot` pictures already did. Stage A's GTIA check sets the pointer and turns the screen on in one frame; with FX7 that frame came at about 2.0 s, where `memtest-noE000`'s `--auto` looks read the old pointer's junk there (characters $40-$7F) and `--font` called it not the suite's font. On a real ANTIC nothing is fetched with that DMA off.
- **Mutant** (the second read skipped: `crc8pg` returns at once and each second read starts from the first's CRC-8): the 17 `UNSTABLE` checks fail, and `a-nochip-e-quiet`, `a-rompoke-e`, `a-800` and `a-xl` pass.

### FX8. XL/XE: a PIA select fault reported as a bad OS ROM (new)

**Today.** On an XL/XE with the PIA's A0 pin at 0, $D301 is $D300, so port B is out of reach. Stage A's machine test (`rstart`, `src/deadtest/ramcode.asm:30-40`, calling `MACHTEST`) writes PB0 = 0 to switch the OS out (`src/common/machtest.asm:32-33`); the write lands on port A, no RAM shows under the OS, and the XL/XE is taken for a 400/800. Its 16K OS is then read as three 400/800 chips, all `unknown`, and `R_ROMBAD` bit 0 is set; the PIA check sets bit 4 later (`chips.asm:171-205`). The round speaks and beeps only the first set bit, the PIA last (`show.asm:292-312`, `:519-547`). So the user sees red, all RAM `OK`, three `unknown` OS rows, `PIA BAD` in row 12, and hears doom, one long, three short and "rom bad". The PIA is never spoken. A1 at either level does the same to the machine test, but the dark screen hides it. That is Mike's answer 6, word for word, at A0 at 0; at A0 at 1 (port A out of reach) the machine is told right and he hears "pia bad".

A false ROM fault outranks the true PIA fault. No fix in Revision 1 named it.

**The fix.** In stage A, the PIA check runs **before** the machine test. With the PIA bad, the OS is not judged: `MACHTEST` and the OS reads are skipped, `R_ROMBAD` bit 0 stays clear, and the OS rows say `OS        NOT CHECKED` (the voice's "not checked"), so the words and the code are the PIA's. The rule is the same on a 400/800, where the machine test happens to come out right: no OS verdict from a test that went through a failed PIA. Stage A's check keeps its values in RAM (`chips.asm:171-174`), which is fine there. D4 Task 2b writes the rule into the tree: PIA proved first.

**Proof.** `a-xl-pia-a0` (`tools/deadtest.py`: `'--xl', '--osrom', '@29F133F7', '--piaa0', '0'`): no row with `unknown`, no serial `UNKNOWN`, the first word bank the PIA's (99), not the ROM's (95), the code four long, one short. Today: three `unknown` rows and bank 95, so it fails on v0.16. The twin `a-xl-pia-a0h` (`--piaa0 1`) passes before and after. `c-pia-a0`'s expectations gain the `NOT CHECKED` OS rows.

**Docs.** The guide's "The PIA's register selects" (`USER-GUIDE.md:544-556`): on an XL/XE a select fault can show as an OS fault until FX8; `faults-design.md:1213`.

**As built (D3 Task 3; approvals 7 and 9).**
- **The order.** `rstart`: `R_UNST` $FF, `R_ROMBAD` 0 (cleared here only: `m800` and `mxl` now OR in bit 0 rather than storing the byte), then `CALL ch_pia`: the PIA check moved from the end of `chips.asm` to its top as a routine, unchanged but for its `jmp (R_RET)`. With bit 4 set, `onchk`: no `MACHTEST`, no OS read; row 9 `OS` (`lbl_os`) at column 0 and `NOT CHECKED` (`s_nchk`) at column 10, the row as this design writes it (the other OS rows put the name at column 11); rows 10 and 11 blank (`BLANKLINE`); bit 0 clear; then `chips` (ANTIC, GTIA, POKEY, rows 12-14). Otherwise `MACHTEST` and `m800` or `mxl`, as before. The serial console sends row 9 as shown and nothing for the blank rows. The same on both machines: with A0 at 1 on an XL/XE (port A out of reach) the machine was told right before, and its OS row now says `NOT CHECKED` too.
- **Measured.** RAM code 4,293 bytes (179 more, not the plan's 115: `onchk` 144, its three `BLANKLINE`s 75, two `DEST`s 20, two `puts` calls 46 and the `jmp chips`; `rstart`'s clear, call and skip 34; `ch_pia`'s return 3; `m800`'s OR 2 fewer); 1,595 under $1700. In the bank-2 build the two `STREAD` switches back end at $4B80 and $4C89 (887 under $5000). Each stage A ROM bank has 310 bytes free before its font (was 504: the 179 and the two strings); the show bank 606 and bank 5 2,698, unchanged. Of the images only the 8 Mbit's changed (banks 7-9); the standalone (763fc278...), the tapes and the disks keep their md5.
- **Time.** Stage A reaches its POKEY check a frame sooner (the template's growth moves the CRC tables again, as Task 2 found): a good machine hands over at 17.44 s (was 17.45 s), 18.19 s on `XL3` and `XE3` (was 18.20 s), 17.64 s on a 16K 400/800 (unchanged); `stagea-time`'s windows hold. `a-t4early`'s T from 2.103 s to 2.086 s (2.938 s to 2.921 s on the XL/XE): stage A's `P_TIMER` 2.0696-2.0777 s, the show bank's 2.0869-2.0952 s (2.9040-2.9122, 2.9214-2.9297); at the old T timer 4 is dead through the show's probes too and the check fails. With the PIA bad stage A is over at 1.44 s on both machines.
- **Checks.** `a-xl-pia-a0` (`XL3`, A0 at 0): `OS        NOT CHECKED`, no `unknown` on the screen by 20 s, no `UNKNOWN` in the output (the serial line), "pia bad" and never "rom bad" by 25 s, and four long beeps (AUDF1 96) at least and at most in 1-11 s, the first round (its long ones at 3.47-5.92 s; the second round's from 13.4 s). Its 400/800 twin is `c-pia-a0`, which gains the `NOT CHECKED` row. `a-xl-pia-a0h` (A0 at 1) is a cover. `ho-pia-names` and `-800` moved from A0 at 1 to A0 at 0, Mike's case (Task 5's note). RED on the base build (0ae71ab): `a-xl-pia-a0` FAIL (no `NOT CHECKED`, one long beep, `UNKNOWN` and `unknown`, never "pia bad", "rom bad"), `c-pia-a0` FAIL (no `NOT CHECKED`), `ho-pia-names` FAIL (never "pia bad" after the key); `a-xl-pia-a0h` and `ho-pia-names-800` PASS.
- **Since the flow-first plan's Task 6 (c254f76 and its fix round 1):** `ch_pia` and its two work bytes (B+$428, B+$429) are gone. Stage A makes no PIA check of its own: the round's `P_PIAF` (`main.asm`, before the RAM test) has the verdict, and stage A is entered with Y = 1 (the PIA passed) or Y = 2 (it failed); `rstart` clears `R_UNST` and `R_ROMBAD` as before and on Y = 2 sets `R_ROMBAD` bit 4 and goes to `onchk`, the rest as above. With the PIA bad the RAM test before it is the store-free one (`stageb.asm`'s `sbns`: bank 1 alone, its verdict in S, nothing written to the PIA), and stage A runs only when that proved bank 1. `a-xl-pia-a0`, `a-xl-pia-a0h` and `c-pia-a0` pass unchanged.
- **Since the flow-first plan's Task 8:** with the PIA bad the round's code and phrase are stage A's own fault, `R_ROMBAD`'s lowest set bit (the PIA's last), played by the bad-PIA round's `NOPIABK`: the OS still `NOT CHECKED`, its rows read from $0400 with bank 1 proved, and the ROM phase's lines follow the round (the OS read region by region, as with no RAM). `a-xl-pia-a0`, `c-pia-a0` pass (with `NOPICK`: `sim.py`'s START at 1 s falls in that round's tune, from 0.75 s, and would go on).
- **Since the flow-first plan's Task 9 (call C4, the PIA last):** the PIA's code and phrase are no longer the round's: `NOPIABK` plays stage A's fault without the PIA's bit (another part's code, or none: the results held in quiet, 3.6 s then, about 6 s since task MR, Mike's ruling of 2026-12-13), and the PIA's own turn, the round's last, plays its code after its line (on POKEY's voice and the console speaker, counted) and hands "P I A bad" to `NOPIABK`. `a-xl-pia-a0` and `c-pia-a0` judge the code and the words there (their windows moved to the turn).
- **Mutant** (the PIA check back in its old place, after `MACHTEST`, the OS reads and POKEY): `a-xl-pia-a0`, `c-pia-a0` and `ho-pia-names` FAIL. A second mutant, the check after `MACHTEST` but still before the OS reads, with the skip, passes every check: in the simulator `MACHTEST` through A0's fault puts DDRA back (its DDRB writes are DDRA's), so nothing shows. Read from the code, not checked: with A1 at 0 (PBCTL is DDRB) `MACHTEST`'s PBCTL `AND #$FB` clears bank 2's result bit 2, which the order as built never runs.

### FX9. The suite blames the machine and the OS for a PIA fault (new)

**Today.**
- The suite's machine test (`src/common/boot.asm:53-68`, `MACHTEST` at `:64`) meets the same trap as FX8: with port B out of reach on an XL/XE it says `FOUND: 400/800  RAM 48K`. On the cartridge that follows a key under A0 at 0 or A1 (until FX2); the RAM formats start the suite from the OS, with no dead test before it.
- "PIA A1 at 1 from 30 s" on an XL/XE: PORTB writes land on PBCTL, so the suite's summary lists `7 BANK 4 $C000-$FFFF NOT FOUND` under `FOUND: XL/XE  RAM 64K` with `ALL PASSED`, and test 1 can't switch the self-test ROM in (`src/system/t_rom.asm:406-414`) and fails the OS: `OS XL/XE unknown`, `TEST 1 fail, ITEMS 3`. On a 400/800 the same option stays silent, as Mike saw.

**The fix.**
1. The suite runs the dead test's PIA cross-check (DDRA and DDRB given different values, read back, swapped: `chips.asm:171-205`) before its machine line. Failed: the machine line names the PIA and says the machine isn't known, instead of calling it a 400/800; the RAM test sizes the RAM by what answers. (Revision 2.1) **Where:** just before `jsr detect` (`boot.asm:391`), in every format. Not before the cartridge's `MACHTEST` (`boot.asm:39-70`): that block is the cartridge's only, has no stack and runs before BSS is cleared (`:110-114`), and the tapes and disks have no `MACHTEST` (their machine is `detect`'s). **Reads first:** the check must select the direction registers, a control write; with A1 at 0 a write to PBCTL reaches port B's latch, the XL/XE's MMU. So it first reads PACTL and PBCTL and needs them to read as the suite left them ($3C, bits 0-5); a select fault reads a port there, and it fails with nothing written.
2. Test 1 checks port B as a live port at each switch (`t_rom.asm:406-414` and the other PORTB writes, `:645-681`, `:887-910`, `:952-999`, `:1063-1082`): before it, the bits it changes read their known values (PORTB `AND #$81` = $81 before the self-test switch); after it, the changed bit reads its new value. A switch that fails either is the PIA's fault: the part behind it is "not checked (PIA)", never an OS fail. The RAM test's bank 4 likewise (`xlram.asm:46-49`, `:105-108`): its summary row says `NOT CHECKED`, never `NOT FOUND`. (Revision 2.1: a read-back of the value written misses the proof's own case, A1 at 1: `lda PORTB` reads PBCTL, $3C, `and #$7F` leaves $3C, and the write and the read-back both go to PBCTL. The before-check catches A1 at 1, the after-check A0 at 0.)
3. Where the RAM formats have room for the cross-check (about 60-80 bytes); the signals file's image column says which.

**Proof.** `t1-xl-pia-a1h-30` (`carttest.py`: `'--xl', '--osrom', '@29F133F7', '--piaa1', '1', '--piaaat', '30'`, 120 s): never `OS XL/XE unknown`, never `TEST 1 fail` for the OS, and never the bank 4 row's `NOT FOUND`; the PIA named. Fails on v0.16. A twin with no fault: `TEST 1 PASS` as today. `found-xl-pia-a0` and `found-800-pia-a0` (the 32K tape, or the boot disk if the tape can't load): `FOUND: ? (PIA BAD)`. Not checked: whether the tape or the boot disk loads with a PIA select fault.

**As built (D3 Task 9; approval 7).**
- **The boot.** `boot.asm`, every image with `PIACHK` (`build.py`'s `PIA`): `jsr piachk`, then its carry to `PIABAD` (`vars.asm`: `AIABAD+$0F`, an entry only `merr` writes, by bank; no byte of the BSS page is free in every program), then `jsr detect`. `detect` with `PIABAD` reads no port B (no PBCTL write) and leaves `MACHINE` 0, so the size probe, `underos`, `xebanks` and test 1's XL/XE reads make no PORTB write; `machinfo` prints `FOUND: ? (PIA BAD)  RAM 48K  NTSC` (main RAM, as it answered). `piachk`'s precondition, port B's latch $FF at the call: on the cartridge `entry`'s; on a tape or a disk the XL OS's cold start writes PORTB $FF (rev 2 and rev 3 alike, $C4F3-$C4FC) and changes only bit 1 (BASIC), which `lr_pass` sets again; the simulator, which runs no OS cold start for a tape, starts the latch at $FF and reads $FF there on XL OS rev 2 and rev 3, PACTL and PBCTL $3C (the 32K tape, the boot disk, the 8K ROM tape). `piachk`'s labels were renamed (`pia_*`: `t_pok.asm` has `pk_ok`); the chips' bank is byte for byte as before.
- **Test 1** (`t_rom.asm`): the self-test switch (`osread`), BASIC's (the cartridge's `bw_src`, the tapes' `br_xl`) and the game's (`xg_src`, the tapes' `gameread`) each read their bits before (PORTB `AND #$81` = $81; bit 1 = 1; bits 1 and 6 = 1) and after (bit 7, 1, 6 at 0). A failed one writes nothing (before) or puts PORTB back (after); the part's name number is `RN_PIA` ($FD), its line `NOT CHECKED (PIA)` with no CRC (`romline`), no item; `ROMHAVE`'s `RH_NP` (bit 5) makes test 1's result partial (`tresult`, through a new `T1PART`: MADS's `.if .def A .or .def B` reads as false) and the final's. With `PIABAD` the OS isn't read: its lines (three, `MACHINE` 0) `NOT CHECKED (PIA)`. The result line still says `TEST 1 PASS`, on yellow, as the RAM-not-tested case does.
- **Bank 4** (`xlram.asm`'s `osoff`, for `underos` and the long test's `osout`): bit 0 = 1 before, 0 after; failed, `OSRAM` 3 and the summary's `7 BANK 4 $C000-$FFFF      NOT CHECKED` (`stage2.asm`). `xebanks` is as before.
- **Room** (about 190 bytes in a boot image, 170 in test 1's, not the 60-80 this design guessed). Without it (`build.py`'s `NOPIA`, printed by `pia_report`; they keep v0.16's way): `diag-8k-01-ram` (and the disk set's copy), `diag-8k-02-rom`, `diag-8k-03-input`, `diag-8k-06-video`, `diag-8k-memtest`, the boot disk's RAM8, and the cartridge's long memory test (its image would need a second bank, its font being 1K-aligned, and every bank number after it would move). The cartridge's bank 1 had 130 bytes and the change took 173: test 2 (the keyboard) moved to a system bank of its own, `KBBK` 116, after the chips' bank (`mkcar.py --kbbank`; the thunks go by a table, `xgobk`; test 1's self-check counts 89 banks). Bytes free: bank 1 1,143, bank 2 31, test 2's 2,994; bank 0 354 before its font; the boot disk's ROM piece 14.
- **Checks.** `t1-xl-pia-a1h-30` (also `BASIC` and `GAME      NOT CHECKED (PIA)`, yellow written, never the charge) and the cover `t1-xl-30-none`; `found-xl-pia-a0` and `found-800-pia-a0` on the 32K tape (it loads with A0 at 0: the OS's cassette boot needs no port B), with test 1's `OS $D800   NOT CHECKED (PIA)` and never `TEST 1 fail`; the covers `found-xl-good`, `found-800-good`. `--static`'s `static_suite_piachk`: `JSR PIACHK`, `LDA #0`, `ROL`, `STA PIABAD`, `JSR DETECT` in a row in each of the 12 images with it, none in the 8 without. All RED on 57e307e's build except the covers. Mutant (the before-reads taken out of `osread` and `osoff`): `t1-xl-pia-a1h-30` FAILs on both, `OS XL/XE unknown` and `TEST 1 fail` and bank 4 `NOT FOUND`.

**As built (D3 Task 12's fix wave; rulings R65, R66).**
- **R65: the PIA found bad at the boot is a fault on the RAM formats** (G10). `stage2.asm`'s `RAMPIA` (`PIACHK` without `CHIPCK`: the tapes' and the boot disk's RAM tests; the cartridge's chip probes name the PIA in `CHIPBAD`): `fin` takes `PIABAD` to `report` (red, the doom; the tapes' reporter has no chip codes, so no part's code follows), and the summary's row 16 says `RAM PASSED  PIA BAD`, never `ALL PASSED` (`FAILURES` counts the PIA, as the cartridge's chips are counted). The system's `final` (`common.asm`, `PIACHK` without `ROM`) takes `PIABAD` as a fault; with `L0PART` the menu's line 0 says `FAIL` and the results page's line 0 `PIA BAD` (in place of `PASS`), as the cartridge's `CHIPBAD` does (R57). Every image with `PIACHK` has the room: each stage 2 one page longer (`diag-16k-01-ram` to $2300, the 32k+ tape's to $2500, the boot disk's RAM16 to $2700), `diag-16k-02-system` 1,735 bytes free (was 1,740), the 32k+ tape 13,137 (was 13,436), the boot disk's ROM piece 14 as before; the cartridge's images and the standalone byte-identical.
- **R66: bank 4 `NOT CHECKED` is not a pass** (fs rule T5: not the RAM's fault, so not red). With `OSRAM` 3 the summary's row 16 says `RAM PASSED  BANK 4 NOT CHECKED (PIA)` (and the next tape on the 16k tape, as `CARTIN`'s notice), never `ALL PASSED`, and `fin` goes to `notdone`: the system tests' "not every test ran" (`partial`: steady yellow and one chirp; the notice since signals Task 13), then rounds of yellow; with the menu next it goes on by itself after three, as `pass` does. (Not `cartend`: its white and typing mean a cartridge in the way.)
- **Checks** (`carttest.py`): `found-xl-pia-a0`, `found-800-pia-a0` gain `RAM PASSED  PIA BAD`, `FAILURES: 1`, never `ALL PASSED`, red at the summary (15.4 s), never green ($C8, $CC) or AUDF1 81 after it; `found-xl-pia-a0-final`, `found-800-pia-a0-final` press on (START at 45 s, 8 at 52 s): the menu's line 0 `fail`, the results page's `0 RAM, BANKS      PIA BAD`, the final red with the doom, never green or the charge; `t1-32k-xl-pia-a1h-8` (the 32K tape, XL3, A1 at 1 from 8 s: after the boot's `piachk`, before the bank 4 test): bank 4 `NOT CHECKED`, the notice, never `ALL PASSED`, the looks yellow at the summary, never red, green or the charge, and test 1's `OS XL/XE   NOT CHECKED (PIA)` after it goes on by itself. All RED on 0ca65d3's build (`ALL PASSED`, green and the charge; line 0 `PASS` on both pages; the final yellow).
- Not changed by the fix wave (outside R65's four places): the long memory test (`tape2`, `diag-16k-memtest` and the boot disk's) still ended `ALL PASSED` and green under `FOUND: ? (PIA BAD)`. Task 12b closed it (below).

**As built (D3 Task 12b; ruling R72).**
- **The long memory test with the PIA found bad is a fault** (G10), wherever `PIACHK` is assembled in it (`diag-16k-memtest`, its disks, the boot disk's `disk-mem`; the cartridge's has no `PIACHK`, R63, and keeps v0.16's way). The passes and the log are as before. `logpass`'s `lc_set` (also `mtinit`'s first border) makes `BCOL` red with `PIABAD`, whatever the log says; `endpass`'s pulse (heard with no picture only) is the red flash and the doom's first note (`T_DM1`), never the green flash and the charge's first note (`T_J1`); `stop` takes `PIABAD` to `report` (red, the doom, no part's code), never `pass`; the summary's row 21 says `RAM PASSED  PIA BAD` for `ALL PASSED` (no RAM error). Found while building it: `mtagain` (R at the end) cleared `PIABAD`, so the next run named the machine `FOUND: 400/800` on an XL/XE and went green. Its loop (`bpl`, X from $8F) ran once and stored BSS+$CF alone, so it cleared none of the results its comment named either (found by the task's review; the first build only moved that store to $CE). It now clears the results and first errors, BSS $40-$CE (`bne`, X $8F down to 1), and keeps `PIABAD`, as it keeps what the boot found. The cartridge's long test keeps the old loop, never run there (`CART`: R doesn't go to `mtagain`), so the cartridge stays byte-identical. Room: `diag-16k-memtest` one page longer (to $25FF, its screen block still $2800), `disk-mem` the same pages; the cartridge and the standalone byte-identical.
- **Checks** (`carttest.py`): `mem-xl-pia-a0`, `mem-800-pia-a0` (the 16K memtest tape, A0 at 0 from power-on: it loads, as the 32K tape does; a key at 40 s, two passes; R at 80 s): red from the first pass (1.9 s), never green ($C8, $CC) or the charge (AUDF1 81); `RAM PASSED  PIA BAD`, never `ALL PASSED`; the doom (AUDF1 121); after R still `FOUND: ? (PIA BAD)`, never `FOUND: 400/800`. `mem-xl-pia-a0-nopic`, `mem-800-pia-a0-nopic` (`--vcounttop 90`, no picture): the pass's end red with AUDF1 121, never $CC or AUDF1 81, then the doom. Covers: `mem-xl-good`, `mem-800-good` (`ALL PASSED`, green, the charge, never red). RED on b15cc2b's build; a build without `mtagain`'s change fails the first two on R alone. `mem-800-retest`, `mem-xl-retest` (a stuck bit at $B000-$B0FF, bank 3; R after the first pass's summary): copy B's BSS $40-$CE all 0 just after R, before the new pass reaches $B000; RED on e6ebdc4's build (bank 3's entries kept); a mutant clearing $40-$CF passes them and fails `mem-*-pia-a0`. And `t1-32k-xl-pia-a1h-8` now pins `notdone`'s chirp (AUDF1 80 at 15.41 s): a silent-hold mutant of `notdone` fails it.

### FX10. GTIA out: the dead test goes on by itself (new)

**Today.** With GTIA not there, its page reads the empty bus (`fault_inject.vhd:814`). Stage A calls `GTIA BAD`, and then `ANYKEY` reads CONSOL bit 0 and TRIG0 from that same GTIA (`framemac.asm:180-194`). On a random bus "START held" comes up about half the time, so one released frame and one pressed frame go on (`show.asm:117-129`). A scratch GTIA-out model went on with no key at 1.85-2.47 s in 7 of 7 runs (six 400/800 seeds, one 130XE), before any word, and the suite then ran blind on random console keys. On a 64K XL/XE ($FF) the round runs and the words come, as the script expects. The RAM is good here, so it is not FX2's danger; it is a hand-over nobody asked for. fs branch 6f ("START and fire are out") plans the cure for phase 1.

This is a scratch model's result: GTIA out is not in sim.py, and the model doesn't blank the picture. So it is checked on the MiSTer first (open question 5: script step 14 on the 400/800).

**The fix.** Once stage A has called GTIA bad (`R_ROMBAD` bit 2, read only when the RAM passed), the key test reads the keyboard only (SKSTAT), not CONSOL or TRIG0. The keys row says `KEY=GO ON` (a keyboard key) then. With no RAM nothing goes on anyway. (Revision 2.1) **And SELECT and OPTION come from the sticks only**, in the kernel show and the speaker loop. With GTIA out CONSOL reads the empty bus: a 400/800's $D0 says START is down for ever (so no release is seen and no key ever goes on), its bit 2 turns the screen off and its bit 1 restarts the code every frame (`tick`, `show.asm:117-162`; `spk_k`). A random bus does the same half the time. Without this the round never passes doom's first note.
- **Still open:** the word player's own key test reads CONSOL bit 0 and TRIG0 on every sample (`speak.asm:64-71`), and a key ends the phrase. So on a 400/800 with GTIA out the words are cut at their first sample; the round, the screen and the beep code carry it. Whether the show bank should leave the words out when CONSOL doesn't answer as a GTIA (a new probe; not checked what a real GTIA's CONSOL bits 4-7 read) is for after Mike's look at step 14.

**Proof.** With FX2's GTIA-out model: `go-gtiaout-noise` (400/800 and `--xe`, RAM good, no key, 12 seeds, 30 s): no `hand-over at`. Fails on v0.16 (if the MiSTer agrees). `go-gtiaout-key` (the 400/800's default bus): a keyboard key goes on; fails on v0.16 (START reads down for ever). `go-gtiaout-800-round`: the round plays GTIA's code and never hands over. (Revision 2.1) Whether stage A's GTIA check can pass by chance on a random bus: the plan's `a-nogtia-noise` runs it over 12 seeds. **Answered (D3 Task 1, ruling R45):** it can't; stage A's `R_ROMBAD` has GTIA's bit set on all 12 seeds (`a-nogtia-noise-s1..12`, read from the simulator's hand-over line, since on v0.16 the random START hands over before row 12 shows).

**As built (superseded by the flow-first plan's Task 13, v0.16.21).** Not
by stage A's bit, which only a RAM page keeps, but by a probe of GTIA's
console port each frame (`probe.asm`'s `P_GTIA`: CONSOL 7, the lines read
0 on 8 reads; CONSOL 0, one comes up within 8; asked by the frame kernel
in row 21, its answer carried in V to `tick` and a turn's `rdisp`; asked at
each look in the speaker's `spk_k`, the plain show's `PS_KEYS` and between
a phrase's words). Failing, no START, fire, SELECT or OPTION is read: a
keyboard key goes on (where POKEY's keyboard is trusted), the stick gives
SELECT and OPTION, the keys row says `KEY=GO ON  SELECT=TONES
OPTION=FLASH`; the words were already safe (Task 12's C7). With POKEY's
keyboard untrusted too, a stick left or right goes on (the last resort).
Checks: `in-nogtia-{800,xe}-s1..12` (no hand-over), `in-nogtia-key`,
`-800`, `-xl`, `in-nogtia-keys-row-xl`, `in-nogtia-noram`, `-xe` (the round
comes round), `in-nogtia-down`, `in-nogtia-plain`, `nopress-nogtia-*`,
`noreset-nogtia-*`, `wd-nogtia-words`, `-xe`; `--static`'s
`static_inputs`.

### FX11. `WRONG SET` for a good chip whose partner is out or flaky (new)

**Today.** With no RAM on a 400/800, the $E000 and $F000 turns end in `R8WSET` (`src/deadtest/romid/logic.asm:210-221`): with this chip named as Atari set k, the other socket's CRC-8 is compared with set k's, and anything else is `WRONG SET`. With the $E000 chip out or flaky, the good $F000 chip reads `REV B NTSC      WRONG SET`, "f wrong set"; with $F000 flaky, the good $E000 chip does. On both buses. The guide's meaning is a mixed board, "the other one is from another set" (`USER-GUIDE.md:428`); here the board isn't mixed.

**The fix.** On a mismatch, `R8WSET` looks the other socket's CRC-8 up in the other socket's list of Atari sets (the table it already reads). `WRONG SET` only if it matches another set's chip; otherwise line k, `PASS`, and the other socket's own turn names its fault. Registers only; the read banks are free on the 8 Mbit.

**Proof.** `rid8-nochip-f` (`--ram 0 --nochip E000`): `OS $F000   REV B NTSC      PASS`. Fails on v0.16 (`WRONG SET`). `rid8-flaky-f` (`--ram 0 --romflaky E000-F000:1`): the same. `rid8-wset` (`tools/deadtest.py:1205-1208`, a real mixed board) still says `WRONG SET`.

**As built (D3 Task 6; approval 7).**
- **The code.** `R8WSET T, O` (`src/deadtest/romid/logic.asm`): `cmp r8_O_1,y` (Y = k) as before; on a miss X counts from the last Atari set down to 0 (`RT_T_SWAP0-RT_T_WSET0` of them, the count `R8KEY2` uses: 4 today, rev A and B, NTSC and PAL) over `r8_O_1,x`. A hit: `WRONG SET` (line `RT_T_WSET0` + k). None: line k, `PASS`. A holds the p1 and Y holds k all through (nothing to put back); the scan is counted by X; no store. 27 bytes and the 6-byte table (was 15 and 6); its room in `build.py`'s `RIDREAD` 32 to 48. Only read banks 72 and 81 changed (the turns' last); the standalone (763fc278...), the tapes and the disks are unchanged.
- **What changed beside the two cases.** An Atari chip whose other socket holds a replacement (`NOT ATARI`) or an unlisted chip now says `PASS` too (it said `WRONG SET`): the other socket's own line says what is there (`rid8-mix-repl`: OSN's $E000 chip beside rev B's $F000; RED on the base build). No ROM in `_sysroms` is such a mix (`--all-roms`' expectations are told the same way and none moved).
- **Chance.** The lookup is by p1 alone. A random p1 is set k's 1 time in 256 (`PASS` either way) and another set's 3 in 256: then the line says `WRONG SET` for that round. The default bus's empty-socket p1 is no candidate's (`mkromid.py --check`, "floating and blank regions match no candidate"). No seed was swapped: `rid8-nochip-f-noise`, `rid8-flaky-f` and `rid8-flaky-e` pass on the simulator's default seed. A scratch run of Mike's 800 board with the $E000 socket empty (`--ram 0 --sockets E=- --emptyread noise --fight flaky`, the more design's case): `OS $F000   REV B NTSC      PASS`, never `WRONG SET` in 60 s.
- **Checks.** `rid8-nochip-f` (`--nochip E000`), `rid8-nochip-f-noise` (with `BUS800`), `rid8-flaky-f` (`--romflaky E000-F000:1`): `OS $F000   REV B NTSC      PASS` in 10-45 s and no `WRONG SET` line by 60 s. `rid8-flaky-e` (`--romflaky F000-10000:1`): the same for `OS $E000`. RED on the base build (2e41ef6): all four FAIL (never the `PASS` line; `WRONG SET` seen). `rid8-wset`, `rid8-nochip` and `rid8-flaky` pass before and after. No `XL3` twin: an XL/XE has one chip and no `WRONG SET` line.
- **Mutants.** The lookup always "found" (`bmi rw_w`): the four new checks FAIL, `rid8-wset` passes (`rid8-mix-repl` was added after it, and is RED on the base build). The lookup never found (`beq rw_sh`): `rid8-wset` FAILs, `rid8-nochip-f` passes.

### FX12. PIA A1 with no RAM: the PIA named once, then the round stops (new)

**Today.** With A1 broken (from power-on or from 30 s) and no RAM, v0.16 shows banks `BAD` and "zero page bad", the OS and chip lines, then `PIA BAD: REGISTER SELECT` and "pia bad" (41 s on a 400/800, 47 s on an XL/XE). The next round starts and stops for good: a static screen, the red flash colour, one doom note held, no words. The guide (`USER-GUIDE.md:549-556`), `tools/deadtest.py:1050-1058` and `faults-design.md:1235` say the PIA's line never comes.

**The fix.** D3: the docs say what happens (the line comes once, then the round stops). The cure is phase 1's (D4 Task 2b): the PIA proved first and nothing stored in it, so the round goes on.

**Proof.** D3: `rid-pia-a1-noram` (`--ram 0 --piaa1 0`): the PIA's line by 50 s and "pia bad". It passes on v0.16: it proves the new words, not a fix. Phase 1: `rid-pia-a1-round`, two rounds each naming the PIA; fails on v0.16.

**As built (D3 Task 11; ruling R64).** The proof as written failed: on `sim.py`'s default bus the PIA is never named. What stage B leaves in DDRA, where PACTL's writes land with A1 at 0, depends on what missing RAM reads. The matrix's 41 s and 47 s were not on the default bus (`O15-800-c` ran `--emptyread noise --floatnoise`; `O15-xl-c` a scratch wrapper reading $FF for missing RAM, the core's 64K XL). So the words, everywhere (the guide's register-select paragraph and its PIA-missing one, `deadtest.py`'s A1 comment, `DEVELOPMENT.md`, fs 4d, p1): with no RAM the PIA is named at most once.
- **Where the empty bus reads anything** (random, or $FF): `dead: ddra=$F9`; the PIA's line once, from 41.5 s on a 400/800 and 47.5 s on an XL/XE; then the next round (its console bank at 46.94 s, 53.11 s) stops at its first screen.
- **Where it holds the last address byte** (`sim.py`'s default, the address's high byte, on every machine): `ddra=$39`; the first round stops at its first screen (the console bank at 1.58 s, the show bank at 1.65 s, no bank switch after), and the PIA is never named.
- **Either way:** the RAM rows (zero page, the stack and banks 1 and 2 `BAD`, bank 3 `NO RAM`; with A1 at 1 bank 3 `BAD` too), `DEAD TEST -- FAULT`, `NO RAM`'s keys row, COLBK $38 (the red flash colour) and AUDF1 121 (doom's first note) held, no word, until phase 1. A1 at 1 does the same (scratch runs).
- **Checks (covers):** `rid-pia-a1-noram` on `BUS800`, the line and "pia bad" by 50 s, then `still(47.5, 60)`; `-xl` on `XL3` and `-xe` on `XE3`, each with `--floatnoise` (it stands in for the core's $FF: `sim.py` reads missing RAM as the address's high byte even with `--xl` or `--xe`), by 56 s, then `still(53.5, 60)`; `rid-pia-a1-noram-quiet` and `-xl` on the default bus: never the line by 60 s, the first screen still from 2 s (`still()`, a new `deadtest.py` helper: every look's rows and COLBK as the first look's, and no change of AUDF1, AUDC1 or COLBK). Each passes on fda241c's build; each fails on the other bus (scratch runs: the quiet expectations on `BUS800` see the line and the round moving; the named ones on the default bus never see the line).

### FX13. The suite's low-RAM test keeps its own state in the RAM it tests (new; deferred)

**Today** (read from the code and the end PC, not traced step by step). The suite's low-RAM test keeps `BADMASK+1` in the RAM under test (`src/common/boot.asm:203-205`, `:223`; `src/common/vars.asm:105`), so a bit stuck at 0 in all of low RAM reads back 0 there and hides itself; and `PTR+1` can never read 8 with D3 stuck (`boot.asm:260-263`; `vars.asm:119`). The simulator's suite sits silent at about PC $A1DF after the overvoltage hand-over.

**Status: deferred** to the gap roadmap. It is reachable only through FX2's wrong hand-over (or RAM that goes bad after it), and on the RAM formats the OS can't load the suite on such a machine. **Proof:** no check can reach it on v0.16 without FX2's bug. A static rule when it is fixed: the low-RAM test keeps no state in the range it tests.

## The signal grammar

### The rules

| # | Rule | Why |
|---|---|---|
| G1 | **Rhythm carries the message. Pitch and colour repeat it.** Every code can be read from counts and lengths alone | the suite's speaker has one pitch (`src/common/report.asm:63-83`); pitch alone is the ear's weakest cue; hue alone fails a colour-blind eye |
| G2 | **No two messages share a rhythm** | today "1 long 3 short" is bank 1 bit D2 and also "an OS chip" (`show.asm:209-225`, `:304-306`) |
| G3 | **Rising is good. Falling is a fault. Level is a notice** (not complete; look at the screen). A fast downward glide, the pew, is an input held | the convention users know: this project's own charge and doom |
| G4 | **One sentence for every code:** the opener (the verdict), **where** in long low beeps, **what** in short high beeps, the closer, a long silence, again | IBM's long and short; Apple's long gap |
| G5 | **No count above 4 in one run.** A bigger number is played in fours with a gap: 7 is four, a gap, three. Phase 1's finding codes too (Mike: "same 4 is consistent.") | counting falls off past 4; today POKEY is six long beeps and ANTIC seven |
| G6 | **Three lengths for the counted beeps, 1 : 3 : 6** (0.2 s short, 0.6 s long, 1.2 s closer) and **three gaps, 1 : 3 : 7** (0.2 s inside a group of four, 0.6 s between groups of four inside one number, 1.4 s between where and what, before the closer, and after doom). The tunes have lengths of their own; the 1.4 s gap fences them off from the counts | Morse's spacing; a 1.2 s closer can't be taken for a "where" beep at one pitch |
| G7 | **Every sound on both outputs at once, where the code can do it:** POKEY and the console speaker, words too (the experiment build) | Mike's words, and answer 11; today the dead test with POKEY good never touches the speaker (`show.asm:373-390`) |
| G8 | **One word for one result** on the screen, in the voice and on serial: `PASS`, everywhere | Mike: "pass, ok can go." |
| G9 | **Good-news words only with no RAM.** With RAM the voice says the faults, or "dead test pass" once. Good results stay on the screen and silent | Mike: "only necessary there like we decided before" |
| G10 | **A fault is never green and never plays the charge.** A line that says `BAD` means a red border and doom, on every output | FX1; fs rule T2 |
| G11 | **One file makes the code's tables, the guide's tables and the checks' expectations**, and the build stops when they differ | Mike: "carefully match the documentation" |
| G12 | **Every failed part is signalled, not just the first** (see "Loop the other chip tests after a fault") | Mike: "report what it can"; fs rule T1 |
| G13 | **Several faults: each is a whole item with its own closer.** Doom once, then for each item: marker (if any), where, what, the closer. The 0.6 s gap is used only inside one number. The suite plays at most four items a round; the screen has the rest | today the suite plays every bad bit and every bad bank 0.8 s apart (`report.asm:150-268`) |
| G14 | **Red, green and yellow are the status; every other colour names a part.** The steady border is always the status. A part's colour shows on its code's marker and "what" beeps and on its line, never as a verdict | Mike: "red green yellow are good status indicators. other color could be special indicators." |

### The alphabet

| Element | POKEY (voice 1) | Console speaker | Length | Used as |
|---|---|---|---|---|
| Short | 888 Hz (RAM), 666 Hz (chips) | a short beep | 0.2 s | "what", counted |
| Long | 438 Hz (RAM), 330 Hz (chips) | a long beep | 0.6 s | "where", counted |
| Closer | 220 Hz | a very long beep | **1.2 s** (v0.16: 0.6 s) | the end of a code |
| Blip | 780 Hz | a tick | **0.1 s** | the chip marker (two blips) |
| The charge | 390, 524, 666, 780 Hz | four beeps, three short and one long | 0.11, 0.11, 0.11, 0.33 s | a pass |
| Doom | 262, 262, 185 Hz | two medium beeps and a long one | 0.24, 0.24, 0.90 s, then **1.4 s of silence** (v0.16: 0.41 s) | a fault |
| The notice (dah-di-dah) | 524 Hz, level | long, short, long | 0.6, 0.2, 0.6 s | a notice: not complete |
| The chirp | a rising sweep, 395 Hz to 1.45 kHz | three ticks | 0.15 s | alive |
| The pew | a falling glide, 1.9 kHz to 250 Hz, three times | three falling buzzes | each quicker | an input held |
| The typing | nine noise clicks, unevenly spaced | nine clicks | | a cartridge in the way |

The dead test's own speaker loop keeps the tune's pitches (`show.asm:766-803`), so there pitch is a second cue on the speaker too. The suite's speaker stays at one pitch, about 980 Hz; G6's lengths make that enough.

**One pitch, two meanings, on purpose.** The chips' short beep (659 Hz, `F_RSHORT`) is the charge's third note (`F_J2`): `hw.asm:73`, `:77`, and the build insists on it (`show.asm:910`; since the signals' Task 14a, `src/common/signals.txt` gives `rshort` and `charge.3` both AUDF 47). The rhythm tells them apart (G1): the charge is three quick notes rising and a long one; a chip's "what" is 0.2 s beeps after 1.4 s of silence. A check that looks for the charge looks for its other notes or its sequence, never for 659 Hz alone (FX1).

**As built (signals Task 13; plan call P5).** The table data: the closer 1.2 s (74 units), 1.4 s of quiet after doom (86), the per-bank pass beep G5 for 0.2 s (`F_J3`, 12 units, gap 12; `T_GBEEP`, was `T_GLONG`), and the notice as three new kinds (`T_N1`-`T_N3`: `F_J1` at 37, 12 and 37 units, gaps 12, 12 and 86; flashed in yellow itself, black between, as every tone is when the border isn't held steady; since ruling R73 the notice holds its yellow through its gaps: "One file for the signals", As built).
- **The suite** (`report.asm`): table data only; its `delay` times any length. The notice is one macro, `NOTICE` (`defs.asm`: arm, steady yellow, the three kinds), which `system/common.asm`'s `partial` and stage 2's `notdone` each play before their own waits (`notdone` its `AUTON` rounds, `partial` its loop): the carry from the whole-D3 review's R66/R70. `RPNOTE` puts the kinds in the table only where an image has either. `diag-8k-03-input` has no room (2 bytes free; the kinds and the macro take 7 more): `NONOTE`, the start-up chirp kept there, `build.py`'s `note_report` prints it and stops the build if an image with a "not complete" result has neither. Room taken elsewhere: the cartridge's bank 1 7 bytes (1,136 free), `diag-8k-02-rom` 7 (27), the boot disk's ROM piece 7 (7 left); the 32k+ tape 5 bytes more free (13,142: one table in, two chirps out).
- **The dead test** (`show.asm`, not the standalone): `sk_ctl` gives each note's AUDCTL, $08 but the closer's $09 (15 kHz: `F_ENDQ` 35, 218.1 Hz; its count 74 x 256 - 1 scan lines), written before the note's AUDF1 and AUDC1; every gap at 15 kHz (units x 256 - 1); `TIMERX` no longer writes AUDCTL. That also mends v0.16's first doom note after the fault round's 15 kHz wait (`sd_w`), which began at a quarter of its pitch for a few dozen cycles (read as 64 Hz). Measured (`--stuck 2:5:0`): the closer 1.218 s at 218.1 Hz, the quiet after doom 1.419 s (it ends on a frame).
- **The speaker loop:** the closer at `F_ENDS` (149: 213.7 Hz measured, 256 periods 1.196 s), `spk_sil` in half units (`SPK_HK` 247 turns of 59 cycles: 14,590 of 14,592), `sp_gq` and the pause in half units.
- **The standalone** keeps v0.16's tables and `TIMERX` under `.ifdef STANDALONE` (md5 763fc278... unchanged).
- **Later times moved** (measured): with no RAM the ROM phase comes 1.6 s later each round (the code before it 1.6 s longer); the cartridge's test 1, on by itself from the RAM summary, 3.6 s sooner on a 48K 400/800 and 4.9 s on an XL/XE (the short pass beeps); a press in a code is taken 1.0 s later. The checks whose windows broke, or whose press landed elsewhere, moved by those amounts (`DEVELOPMENT.md`'s checks).
- **Checks:** `carttest.py`'s `notes()` (voice 1's notes: each Hz from AUDF1 at AUDCTL bit 0's clock, its length AUDC1 on to off; within 5% and 2 frames; a volume-only write, the words, is no note) and `notegap()`; `beep-closer`, `beep-doomgap`, `spk-closer` (each with `-xl`), `rep-closer`, `rep-passbeep` (each with `-xl`), `rep-notice`; `t1-32k-xl-pia-a1h-8` pins the notice. The plan's `spk-closer` window (0-14 s) took in the second round's doom (13.0 s): 0-12.5 s. The plan's mutant guess (`sk_ctl` all $08: "the count runs out at 1.02 s") assumed a 64 kHz count; with the count in scan lines the closer plays 0.30 s at 888 Hz, and `beep-closer` fails either way.

### Every code, in one table

"Sp" is the console speaker. "Ser" is the serial text, the dead test's only (the suite has no console). A row's colour is the border's status; the part colours (G14) are in "The colours".

**Fixed signals.**

| # | Meaning | Sound (POKEY and Sp) | Colour | Words | Ser | Who | Change from v0.16 |
|---|---|---|---|---|---|---|---|
| 1 | Alive: the program runs | the chirp | green, then yellow | - | `DEAD TEST Vx.xx` (dead test) | suite and loaders. The dead test makes no sound at start and this design adds none | the speaker's three ticks added |
| 2 | Testing | silent | steady yellow | - | - | suite | none |
| 3 | A pass | the charge (twice for the final pass) | green, bright flash per note | "dead test pass" once (dead test) | `DEAD TEST -- PASS` | all | none |
| 4 | That many passed, after the charge | one **short high** beep per bank or test (780 Hz, 0.2 s) | bright green flash | - | - | suite | was a 438 Hz 0.6 s beep, the fault's "where" beep. The notice (row 7) is long, short, long so the two can't be mixed up at one pitch |
| 5 | A fault: a code follows | doom | red, bright flash per note | the fault's phrase after the code (dead test) | `DEAD TEST -- FAULT` | all | none |
| 6 | The end of a code | the closer, 1.2 s | bright red flash | - | - | all | was 0.6 s |
| 7 | Not complete: nothing failed, but not every test ran, or a count was skipped. Never used when a chip is bad (FX5) | the notice: long, short, long, level | steady yellow | - | - | suite | was the chirp, which meant "alive" too (Mike: "sure, yes.") |
| 8 | A cartridge in the way | the typing | white flash per click, steady white | - | - | suite | the speaker's clicks added |
| 9 | An input held at start | three pews | orange flash, near black between | - | - | suite; the dead test in phase 1 | the speaker added in the dead test's |
| 10 | Waiting for an answer | the sound being asked about, or none | purple; black after the answer | - | - | suite | none |
| 11 | Too little RAM for this tape | 220 Hz, 0.6 s on and 0.6 s off, for ever | red | - | - | tapes | the speaker where the format has room |
| 12 | A disk sector won't read | 220 Hz, steady, until a key | red | - | - | boot disk | the speaker where there is room |
| 13 | The menu | silent | black | - | - | suite | none |
| 14 | A memory-test pass finished | the charge's first note | green flash, then green, yellow (an intermittent error seen) or red (a solid one) | - | - | memory test | none |

**Codes.** Each is: doom, 1.4 s, [marker], where, 1.4 s, what, 1.4 s, the closer. With several faults, each is an item with its own closer (G13). The dead test then speaks the phrase, waits, and plays the round again. "4+2" is four long beeps, 0.6 s, two more. Mike chose the marker with today's numbers (answer 9: "marker").

| # | Fault | Marker | Where (long) | What (short) | Phrase (dead test) | Screen line | Ser line | Change from v0.16 |
|---|---|---|---|---|---|---|---|---|
| 20 | RAM bank n, bit Dd | none | n (1-3; the suite 1-8, above 4 as 4+n) | d + 1, in fours (D4 is 4+1) | "bank n bit d bad" | `BANK n ... BAD`, a box on the digit | `RAM: BANK n BAD, BIT d` | the grouping; in the suite each bad bit is its own item (G13) |
| 21 | Bank 1, no RAM | none | 1 | **none**: the closer follows at once | "bank one no RAM" | `BANK 1 ... NO RAM` | `NO RAM` | was 1 long 1 short, the same as D0 bad. Shares its rhythm with rows 24 and 31 on purpose (below) |
| 22 | Zero page bad | none | 1 | its bit + 1 | "zero page bad" | `ZERO PAGE  BAD` | `RAM: ZERO PAGE BAD` | the grouping only |
| 23 | Stack page bad | none | 1 | its bit + 1 | "stack bad" | `STACK      BAD` | `RAM: STACK BAD` | the grouping only |
| 24 | The loaded image failed its checksum | none | 1 | none | - | - | - | the quiet before the closer 1.4 s (G6; ruling R83, signals Task 16b; `V16CODES` v0.16's 1.0 s). Shares its rhythm with row 21 on purpose |
| 25 | An OS chip | blip-blip | 1 | **the part:** 1 $C000, 2 $D800, 3 $E000, 4 $F000 | with RAM: "ROM bad", "ROM not there", "E unstable"; no RAM: the part's letter and its result | `OS $E000   UNKNOWN`, `NOT THERE`, `UNSTABLE`, ... | the row as shown | was 1 long 3 short for any part |
| 26 | The PIA | blip-blip | 4 | 1 | "P I A bad" | `PIA BAD` (no RAM: `PIA  BAD: REGISTER SELECT` where it applies) | the row | the marker |
| 27 | POKEY | blip-blip | 4+2 | 1 | "pokey bad" | `POKEY BAD`; on the speaker's screen `POKEY BAD: BEEPS ON THE SPEAKER` | the row (none when POKEY can't send) | grouped; the marker |
| 28 | ANTIC | blip-blip | 4+3 | **1** | "antic bad" | `ANTIC BAD` | the row | grouped; the marker |
| 29 | GTIA | blip-blip | 4+3 | **2** | "G T I A bad" | `GTIA BAD` | the row | was the same code as ANTIC |
| 30 | Test 1 (the suite's ROM test), item i | blip-blip | 1 | i, in fours | - | `TEST 1 FAIL, ITEMS ...` | - | the marker. Shares row 25's shape (below) |
| 31 | The final result, RAM: bank n bad | none | **n** (above 4 as 4+n) | **none**: the closer follows at once | - | the results page | - | was one long, then each bad bank's number in shorts. One item per bad bank (G13) |
| 32 | Tests 2-7 failed | - | doom only, no code | | - | the test's result | - | none |

The marker is two blips, 0.1 s each, 0.1 s apart, 0.4 s before the first long beep. It says "a chip, not RAM". It is the only thing between the PIA's "4 long, 1 short" and the suite's "bank 4, bit D0", and between POKEY or ANTIC and banks 6 and 7, so it is on Mike's listening list once the codes are built (open question 8). The part colour (G14) flashes on it too, as a second cue.

**Rows that share a rhythm on purpose.** G2's check lists these as one message each and fails on any other match.
- **Rows 21, 24 and 31 (for bank 1): "n long, no short, the closer"** means "all of n is bad, no bit named". They never play in the same program.
- **Rows 25 and 30: marker, 1 long, n short** means "the ROM test, item n". That holds only if the signals file gives both the same numbering. Whether test 1's item numbers match the parts 1 to 4 was not checked; if they don't, row 30 needs a different "where" count and the check will say so.
  - **As built (signals Task 16a): they don't match, so row 30's where is two long.** Test 1's items (`t_rom.asm`'s head): 1 the OS reads differently twice, 2 BASIC matches no revision, 3 an OS ROM matches no known revision, 4 the character set reads differently twice (5 OS chips of mixed revisions, 6 the self-check, 7 the XEGS's game); row 25's parts: 1 $C000 (an XL/XE's one chip), 2 $D800, 3 $E000, 4 $F000. Marker, 1 long, 2 short would be "$D800" from the dead test and "BASIC" from test 1. Row 30 is the marker, **two** long, the item's number short: the marker's codes are then 1 long (an OS part), 2 (a test 1 item), 4, 4+2, 4+3 (the chips), each its own. The `G2_SHARED` entry for 25 and 30 went with it.

**What G2's check must try,** besides every pair of rows: bit D4 alone against bits D3 and D0; every set of two bad banks; the PIA, POKEY and ANTIC against the suite's banks 4, 6 and 7 bit D0 with the marker taken out (it must then fail, which proves the marker is what tells them apart); "n passed" for n from 1 to 8 against the notice; doom and one long against two longs.

**As built (signals Task 14b: G2's check).** `tools/mksignals.py --g2`, run by `build.py` (it stops the build) and by `deadtest.py --static`, on the file as it is (no alternate: the release's).
- **A rhythm** is a message's notes' lengths in order, in table units: G1's "counts and lengths", pitch, colour and the quiet between notes aside. So the suite's 0.8 s between groups makes no rhythm of its own (which is why its several faults in one item clash, below).
- **A message** is a code row with its parameters (the same row and values in both programs is one message), or two faults of one row played together: `[codes]`' shapes gained `{...}`, how a program plays several faults (the suite's RAM report `doom {long*n +0.8 {short*d+1 +0.8} closer +0.8}`, test 1's `doom rlong +0.8 {rshort*i +0.8} closer +0.8`, the final's `doom long +0.8 {short*n +0.8} closer +0.8`; no braces, one fault a round: the dead test), and every set of two is tried (2,072 of them: a bank's two bits, two banks, two items, two banks in the final). Rows 5 and 6, doom alone and the closer alone, are parts, not messages (doom alone is row 32's). 2,186 messages, 1,924 rhythms.
- **The lists.** Two messages may share a rhythm only on a list's entry, one message on each side, both saying the same. A side is a list of selectors: a row's messages with the parameter values the selector fixes (`S('31', n=1)`, row 31 for bank 1; `ROW*`, the row's several faults), and what each says, `L:S`, its long and short beeps counted from its own parameters (`'1:d+1'`; several faults: their longs, one bank, and their shorts summed). So a shape that loses or gains a count, and so plays one message's rhythm for another's, is a clash on no list. An entry allows pairs across rows only; two messages of one row (a row and its several faults) share only on an entry marked `OWN`, which allows nothing across rows. `G2_SHARED`, for good: rows 21, 24 and 31 for bank 1; rows 25 and 30 with the same count (row 25 says v0.16's 3 for every part until Task 15 gives it its part; the entry then checks the numbering, as "Rows that share a rhythm on purpose" asks). `G2_V16`, v0.16's own clashes, each with the task that ends it: bank 1 with no RAM as bank 1 D0, and the OS chip's 1 long 3 short as bank 1 D2 (Task 15); ANTIC and GTIA (Task 15); the PIA, POKEY, ANTIC and GTIA with no marker against the suite's banks 4, 6 and 7 D0 (the dead test's in Task 15, the suite's chip probes' in Task 16a); test 1's item i and the final's bad bank n as bank 1's D(n-1) (Task 16a); several faults in one item, told from their sum only by the 0.8 s gaps, against another row's message and, `OWN`, within their own row (a bank's two bits as one bit of that bank, test 1's two items as one item, the final's two banks as one bank, or as two others; Task 16a, G13). And one the design doesn't name: bank 1's bit d (n=1), zero page's and the stack's are one code (rows 20, 22 and 23 keep it so; the screen and the words tell them apart): listed "until a ruling", for the coordinator. The lists are checked against the file: a row, a parameter or a count it doesn't have stops the build. Every one of today's 798 sharing pairs is on a list; a list entry that no pair uses is printed "no longer: take it off".
- **The tries** are run and printed every time: bit D4 alone against bits D3 and D0 (today the same: on `G2_V16`, Task 16a); every set of two bad banks (1,820 sets, among the messages); rows 26, 27 and 28 with their marker taken out against the suite's banks 4, 6 and 7 D0 must be the same rhythm, so that only the marker tells them apart (the marker's notes are `MARKER`'s, `marker` and `blip`: none yet, Task 15's); "n passed", n = 1 to 8, against the notice (differ); doom's last note and one long against two longs (0.90 s against 0.60 s: differ).
- **The positions** (`--positions`, the same runs): every dead-test code within 31 tune positions (Y bits 1-5); the longest is bank 3 D7's 18. The build stops past 31.
- Mutants: row 27's dead shape `rlong*6` made `rlong*4` (POKEY's code the PIA's): `G2: FAIL`, rows 26 and 27 on no list (and the marker try fails), and the build stops. A count lost inside a row: row 31's `{short*n +0.8}` made `short +0.8` (every bank one rhythm), row 30's `{rshort*i +0.8}` made `rshort +0.8`, row 20's dead `short*d+1` made `short`: `G2: FAIL`, 31 against 31, 30 against 30, 20 against 20 on no list, with `G2_V16` as it is and emptied (as after Task 16a); the build stops on row 31's. A count one off, row 22's `short*d+2` (zero page's bit d then plays bank 1's bit d+1): `G2: FAIL`, the two saying different counts. Row 20's dead `pause*3` made `pause*17` (bank 3 D7 then 32 positions): the build stops. The lists are two-sided (one message on each side), so the chips' entry against the suite's banks doesn't let two chips share.

**As built (signals Task 15: the dead test's codes; Mike's answers 9 and 16, GTIA apart from ANTIC).**
- **The file:** rows 20-29's dead shapes are the sentence (G4): `doom long*n/4 g7 short*d+1/4 g7 closer15 pause*3` (row 20); row 21 `doom long g7 closer15 pause*3`; rows 22 and 23 bank 1's; row 25 `dead p=1..4: doom marker rlong g7 rshort*p/4 g7 closer15 pause*3` (p the part: 1 an XL/XE's one chip, 2 $D800, 3 $E000, 4 $F000); rows 26-29 `doom marker rlong*L/4 g7 rshort*S g7 closer15 pause*3`, L 4, 6, 7, 7 and S 1, 1, 1, 2. A shape's `NAME*k/4` is in fours (G5): `g3`'s quiet after each fourth note with more after it. The marker is a tune of its own, `marker.1` and `marker.2` (780 Hz, AUDF 40, 0.1 s; 0.1 s and 0.4 s after), its speaker pitch 780 Hz. `g3` and `g7` are the codes' gaps alone now: doom's and the notice's 1.4 s are written as `1.4` (the same tables), so `grouping.v16` can make the codes' gaps 0.2 s without touching them. The suite's shapes in rows 20 and 26-29 are as before (Task 16a's).
- **The tables:** the gaps are kinds, not positions. `mksignals.py`'s `DEAD` is v0.16's 14 kinds (`DEAD_STD`, the standalone's whole table) and 8 more: the marker's two (`T_MK1`) and `ELEMENT/GAP` kinds, an element with another gap after it (`long/g7`, `short/g3`, `short/g7`, `rlong/g3`, `rlong/g7`, `rshort/g7`: `T_ALONG7`, `T_BSHORT3`, `T_BSHORT7`, `T_RLONG3`, `T_RLONG7`, `T_RSHORT7`), made after the codes are expanded. `--positions` also checks that every note a dead-test code plays has its kind (its element with its quiet). The longest code: 18 positions (bank 3 D7; GTIA's too: 3 + 2 + 7 + 2 + 1 + 3).
- **The code** (`show.asm`'s `skind`): `SKLONG n` (a bank's long beeps, the last `T_ALONG7`); `sk_k` (its short ones, X = the bit + 1: the fourth of 5-8 `T_BSHORT3`, the last `T_BSHORT7`); `sk1n` (bank 1 with no RAM: its long beep, then the closer); `skr` works out the position past doom and the marker once (the marker's blips `T_MK1`, `T_MK1+1`), keeps it in X while A finds the chip from `R_ROMBAD`'s lowest bit, then X = the short count and `SXLONG L` (the fourth with more after it `T_RLONG3`, the last `T_RLONG7`) and `sk_kr` (the last `T_RSHORT7`). An OS chip's part: 1 when row 9's line says `OS XL/XE`, else the 400/800's first slot whose `R_IDS` is `OSREPL` (= `romtab.asm`'s `ROM_REPL`; `--static`'s `static_os_part`) or more. A, X and the flags only; no new loop (the short beeps' count is v0.16's loop, at most 8 turns); the worst path (bank 3 D7's last short beep: the bit's 8 turns, the short beeps' 7, then `skret` and `TIMERX`) is about 300 cycles (v0.16's about 280), in the frame's tail before `WAITVC 124` (row 23 ends some 20 lines, 2,000 cycles and more, before it). The speaker plays every kind (`SG_SPKK`); the marker's blips have their own tone block, `sq_t40`, never the charge's kind (P2: `static_spk_charge` still passes); `spk_note`'s jump to the gap is a `jmp` now (the longer `SG_SPKK` put it out of a branch's reach). The show bank: 206 bytes free before the font (was 606).
- **v0.16's codes, kept:** `chipcodes.v16` (rows 25-29's shapes: no marker, the OS three short, GTIA ANTIC's; `V16_CHIP`), `grouping.v16` (`g3` and `g7` 0.2 s: every count straight, one gap for every job; `V16_GROUP`: no last or fourth kind), `bank1noram.v16` (row 21 as bank 1 D0; `V16_NORAM`). Each keeps v0.16's code under its flag, and each takes its own rows or gaps, so any set of them makes the expectations the code plays (`chipcodes.v16`'s shapes keep `/4` and `g7`). The 8K standalone takes all three (`mksignals.py`'s `STANDALONE`, its flags `SG_STD_*`, an `.error` if one is missing) and its image is byte-identical (763fc278).
- **G2:** the dead test's entries left `G2_V16`; rows 21, 25, 28-29 now differ (row 21 joins the shared "n long, no short" entry; row 25's entry with row 30 says its part, `1:p`). Ruling R78: bank 1's bit d, the zero page's and the stack's (rows 20 with n=1, 22, 23) are one code on purpose, on `G2_SHARED` (both sides all three, so the zero page and the stack share too, as the ruling says all three do). What stays on `G2_V16` is the suite's (Task 16a): its chip probes' ANTIC and GTIA and their codes with no marker, test 1's items, several faults in one item. A message is now one a program where the two programs play a row apart (rows 26-29: the dead test's marker), with `prog=dead` or `prog=suite` among its parameters, and a selector may fix it (`S('28', prog='suite')`): before, the suite's ANTIC/GTIA entry (by row) also let the dead test's two share a rhythm, so the plan's mutant (GTIA's "what" set to 1) passed G2; now `--static`'s G2 fails on it (`rows 28 prog=dead and 29 prog=dead share a rhythm, on no list`).
- **Checks:** `code-b2d4`, `-b3d7`, `-b1noram`, `-zp`, `-os-e`, `-os-xl`, `-pia` (XL3), `-pia-800`, `-pokey`, `-antic`, `-gtia`, with `-xl` twins of `b2d4`, `pokey`, `antic`, `gtia`: each code's notes from the file over the first round, every note's Hz and length and the quiet after it (`notes(..., quiet=True)`, within 2 frames), the window from the file (`round1`: its length, `sig_span`, plus 3 s). `spk-code-b2d4`, `-xl`, `spk-code-pokey`: the speaker's beeps in order with their lengths and quiet (`spknotes`). RED on Task 14b's images: all 18 fail; GREEN after. `spk-t4dead-fault` and `-xl` were rewritten first (green on both builds): the charge's four notes in order never (`nocharge`), not "786 Hz never", which the marker's blips break; so were the speaker's POKEY checks' windows (`spk-pokeylate-fault`, `spk-nopokey-noise-ram-s*`). The carry from Task 14b: `beep-b2d4`, `beep-closer`, `spk-closer` and the others' windows come from the file (`round1`), `rep-passbeep`'s window and its AUDF1 72 pin from the file (`sig_span`, `sig_audf`: no pin where the pass beep is the long's pitch), `rep-notice` and `-xl` and `t1-32k-xl-pia-a1h-8` want the chirp's AUDF1 79 where `notcomplete.v16` took the notice out (`sig_sound`). `go-pia-late-800` and `-xl` pinned the PIA's code by AUDF1 counts and "never the charge" by AUDF1 81, 60 and 40: now row 26's notes from the file and the charge's first two notes' AUDF (40 is the marker's too). The longer codes moved later times, measured against Task 14b's build: with no RAM the ROM phase 0.8 s later a round (the round 47.3 to 48.1 s, 53.4 to 54.3 s on an XL/XE), 2.4 s where the RAM rows read bank 1's D0 (no PIA, A1 at 0); bank 3 D4's code 2.86 s longer: `rid-hold`, `rid-hold-select`, `rid-hold-option`, `rid-nopia`, `rid-pia`, `rid-keyword`, `rid-keyword-0`, `rid-pia-a1-noram`, `-xl`, `-xe`, `con-fault-start`'s START (14 to 16.9 s) moved by that.
- **Run once** (`build.py --signals v16 --nodeploy`; the standalone 763fc278, the 8 Mbit 97375e41): with that build's own expectations, `beep-b2d4`, `beep-pass`, `beep-closer`, `beep-doomgap`, the 18 `code-*` and `spk-code-*`, `spk-nopokey-b2d4`, `spk-closer`, `spk-t4dead-fault`, `spk-pokeylate-fault`, `go-pia-late` (each with its twins: 33) and `rep-passbeep`, `rep-closer`, `rep-notice` (each with `-xl`), `t1-32k-xl-pia-a1h-8`, `sig-json` all pass: v0.16's codes, lengths and sounds as the file says them. Each of Task 15's alternates alone (`--signal chipcodes=v16`, `grouping=v16`, `bank1noram=v16`) builds (the standalone 763fc278 each time) and passes the 18 code checks against its own expectations. Then the default rebuilt: md5-identical to the tested build (edc889f5), only the show bank changed against Task 14b's.

**As built (signals Task 16a: the suite's codes; G5, G6, G13, rows 4, 20, 26-31).**
- **The file:** the suite's shapes are the sentence too, each fault an item (G13): row 20 `doom {long*n/4 gs short*d+1/4 gs closer gs}`, row 30 `doom {marker rlong*2 gs rshort*i/4 gs closer gs}` (two long: the note on rows 25 and 30, above), row 31 `doom {long*n/4 gs closer gs}`, rows 26-29 the dead test's with the suite's closer and gaps (`doom marker rlong*L/4 gs rshort*S gs closer gs`: L 4, 6, 7, 7, S 1, 1, 1, 2), row 4 `passbeep*n/4` (G5: "that many passed" in fours too). `gs` is a gap of the suite's own, 1.4 s (G6), so `grouping.v16` can give the suite back v0.16's 1 s (its 0.8 s wait after a note's 0.2) where it gives the dead test 0.2 s. Row 24 (a bad load) is as it was (`doom long +0.8 closer`: the design's "none"); row 32 too. Rows 26-29 now play alike in both programs (the same rhythm: the closer and `closer15` are both 1.2 s), so their messages are one a row again (R79's `prog` selectors went with `G2_V16`).
- **The code** (`report.asm`): the doom, then for each bad bit of each bad bank an item (`ri_one`), its where, what and closer each a run (`run`, through a third return vector, `RET3`: kind X's tone `RNUM` times in fours, `SG_SU_G3L` scan lines more quiet after each fourth with more to come, then `SG_SU_GSL` more after the run: the file's `g3` and `gs` less the note's own 0.2 s, in scan lines, so the quiet is the file's to the table unit); test 1's items (bank 1 in the system tests: the marker, `T_RLONG` twice, the item's number in `T_RSHORT`), the final's banks (bank 8: the bank's number in `T_ALONG`, no short), the chips as a ninth bank (`ri_chip`: the marker, 4, 4+2 or 4+3 long, one short, GTIA two). The marker is two new kinds, `T_MK1` (16, 17: after the notice's, `RPMARK`, which brings `RPNOTE`'s: the kinds are numbered in order), whose quiet goes black (`tone`'s hold range, `SG_TT_HOLD` to `SG_TT_HOLDE`). At most four items a round (`RITEM`), then the round's pause; each round plays the same four. `pass` plays its per-bank beeps through `run` (bit 7: no quiet after), so in fours. The run's count is passed in `RNUM`, not A (`NCALL` takes A: the first build played every run from its return address's high byte, caught by the new checks). New BSS bytes: `RET3`, `RNUM`, `RWHAT`, `RITEM`, BADMASK's entries 10-14, which no bank uses.
- **Three ways an image takes** (`build.py`'s `codes_report`): the items; `RPDOOM`, a system program whose report no code can reach (no test 1, no final with the RAM's results), the doom alone; `V16CODES`, no room, v0.16's code byte for byte ("Which images carry what", As built). The alternates take v0.16's back row by row: `grouping.v16` (a RAM bank's bits one item, `rp_grp`; every item a round; `gs` 1.0 s and `g3` 0.2 s), `chipcodes.v16` (no marker, GTIA ANTIC's one short, test 1's items one item), `final.v16` (new: row 31's one long and each bank's number short); with all three the suite's codes are v0.16's to the table unit.
- **Room** (bytes free, before and after): the cartridge's bank 0 354 to 230, bank 1 1,132 to 1,020, bank 2 31 to 145 and test 2's bank 2,994 to 3,108 (`RPDOOM`), `diag-16k-02-system` 1,724 to 1,618, the 32k+ tape 13,142 to 12,886 (two records longer: its RAM summary comes 0.2 s later on a 400/800, 1.0 s on the 130XE), `diag-8k-01-ram`'s first part 82 to 22, the disk set's 75 to 15, `diag-8k-03-input` 2 to 116, `-04-ports` 442 to 556, `-06-video` 130 to 246 (`RPDOOM`); the boot disk's RESULTS 576 to 464 (fix round 1: two sectors longer, its final 0.22 s later).
- **G2:** `G2_V16` is empty; `G2_SHARED` keeps rows 21, 24 and 31 for bank 1, and ruling R78's bank 1, zero page and stack. The try "bit D4 alone against bits D3 and D0" now differs (each bit an item with its own closer). 2,189 messages, 27 pairs share a rhythm, all on `G2_SHARED`.
- **Checks** (`carttest.py`; the simulator's `--stuck` now repeats, so a bank can have several bad bits, or main RAM and a 130XE bank both: the 32K tape's RAM faults keep to bank 3, $5000-$7FFF and the extended banks, never zero page or the stack under the loaded program): `rep-items-3`, `-xl` (bank 3's D4, D5, D6: three items, each with its closer, in fours, the quiet as the file says), `rep-items-3-spk` (the same on the speaker, `--nopokey`), `rep-items-cap` (XE3, bank 3 and the four extended banks' D4: banks 3, 5, 6, 7 in the first round, never bank 8's), `rep-final-banks` (banks 2 and 3 at the final: 2 long and the closer, 3 long and the closer), `rep-t1-code`, `-xl` (the marker, two long, item 3's three short), `rep-passbeep-xe` (the 130XE's eight in fours); the boot disk's `rep-final-banks-disk` and `rep-t1-final-disk` (each with `-xl`; fix round 1: its final, RESULTS, plays rows 30 and 31's new codes, and test 1's own result, the ROM piece's `V16CODES`, v0.16's, `sig_items_v16codes`: the file with `grouping.v16`, `chipcodes.v16` and `final.v16` taken; RED with `V16CODES` on RESULTS, which is also the mutant); `deadtest.py`'s `ho-*` chip checks (the marker, the fours and GTIA's two short in each part's code, by `notes()` or on the speaker `spknotes()`, now `carttest.py`'s). `sig_items` gives several faults' notes from the file. RED on 2031a19's images: all of them; GREEN after.
- **Mutant** (the items' own closers dropped: `ri_cl`'s closer run taken out, `--nodeploy`): `rep-items-3`, `-xl` and `-spk` fail (no closer between the items); restored and rebuilt, the images as tested.
- **Run once** (`build.py --signals v16 --nodeploy`, the standalone 763fc278): with that build's own expectations `rep-items-3`, `-xl`, `-spk`, `rep-final-banks`, `rep-t1-code-xl`, `rep-closer`, `-xl`, `rep-passbeep`, `sig-json` and the `ho-*` chip checks pass: v0.16's suite codes as the file says them; two keep a time set for the default build's and miss there (`rep-t1-code`'s screen look, `rep-passbeep-xe`'s window: the v16 images' timing), and `rep-items-cap` wants the default's four a round. Each of the three alone (`--signal grouping=v16`, `chipcodes=v16`, `final=v16`) builds and passes its own expectations (`rep-items-3`, `-spk`, `rep-closer`, `rep-t1-code`, `-xl`, `rep-final-banks`, the `ho-*` chip checks). The first v16 build stopped: with `grouping.v16` the 8K RAM tape had the bit items' code and `rp_grp` both and no room (`display.asm`'s "no screen block fits in 8K"); each way's code is now assembled only where a bank plays it (`RPITEM`, `RPGR_R`, `RPGR_S`). Then the default rebuilt: md5-identical to the tested build.
- **Later times moved** by the longer codes (measured): the RAM summary's code with GTIA's after the RAM's (`ho-ramgtia`, `ho-ramchips-row12`, each with `-xl`) now checks every note from the file and presses START after its first round (`presses()`: 66 s / 71 s and 78 s / 83 s, were 58 s / 63 s and 68 s / 73 s); `go-pia-ok-xl`'s test 1 after three rounds of GTIA's code from 118.5 s (its look 110 to 122 s); the long memory test's first pause after its code 50.7 s / 58.1 s (`mem-*-retest`'s peek 50 to 52.5 s, 58 to 60 s); `rep-closer`'s window from the file.

**The phase 1 finding codes** (more "The sound": families up to 11; the phase 1 plan's 12 long and 1 short for the CPU, and "n long and 9 short" for RAM that forgets) follow G5: twelve is three groups of four, nine is 4+4+1 (Mike, answer 16).

### The colours

Mike: "red green yellow are good status indicators. other color could be special indicators. a distinct additional color per chip,  additional error code colors."

**The status colours: no change.** Red, green and yellow keep every meaning in the guide's table. The steady border is always the status. The reds stay `$34` steady and `$38` flash (Revision 1's question on the red flash is closed by this answer).

**The part colours: new.** One colour per part. A part's colour says which part, never good or bad.

| Part | Colour | Its flash (Atari value, RGB) | Brightness (0-14) | Its line's text (COLPF2; the text at `C_LUM`) |
|---|---|---|---|---|
| The OS ROM (every OS chip) | white | `$0E` `#F2EAF7` | 14 | `$00`: grey `#CBC3D0`, as today |
| The PIA | cyan | `$AC` `#5DD8FF` | 12 | `$A0`: `#5DD8FF` |
| POKEY | pink | `$4A` `#FD7FB6` | 10 | `$40`: `#FEA3DB` |
| ANTIC | blue | `$86` `#3E5CD7` | 6 | `$80`: `#B2C1FF` |
| GTIA | violet | `$68` `#B060DF` | 8 | `$60`: `#FDABFE` |
| RAM | red: the status, as today | `$38` `#D15D57` | 8 | its rows keep their status colours (green, red, grey) |

The RGB values are from the MiSTer's NTSC palette, `ntsc.act`, the file `tools/docshots.py` makes the guide's swatches from (`docshots.py:22`, `:208-215`). So they match the guide's existing RGB column.

**What was decided, and why.**
- **The OS as one part, not one colour per chip.** After red, green and yellow, and the colours that already mean something (orange `$28`, the stuck stick, `src/common/stuck.asm:19`; purple `$56`, waiting; white `$0E`, a cartridge in the way; grey `$04`, a bank with no RAM), the palette has about five hues that don't look like a status. In this palette the low steps of hues `$2x`-`$4x` look red and of `$Bx`-`$Fx` look green. Which OS chip is the code's "what" count and the line's address.
- **RAM keeps red.** Its rows are the status rows already, its bank is the "where" count, and its bit is the box. One colour per bank (three in the dead test, eight in the suite) can't be told apart, and a sixth part brightness doesn't exist (below).
- **Two clashes accepted.** The OS's white is the suite's "cartridge in the way" white, which comes with the typing sound; the dead test never shows that. GTIA's violet is near the suite's purple "waiting for you", which is a steady border, never a flash in a code.

**Where they show.** The border keeps red, green and yellow as the status.
1. **The border's flash during a code** (the "error code colours"). The marker's two blips and the "what" (short) beeps flash in the part's colour. Doom, the "where" (long) beeps and the closer flash red, and between notes the border is the status, red. So a chip's code reads, in colour: red (doom), the part (marker), red (where), the part (what), red (closer). RAM's codes stay red throughout. This is in the dead test with RAM, the suite's chip codes (FX5) and test 1's code, and in phase 1 every line's code in the round.
2. **The part's line.** In the no-RAM round each turn's line (row 9) is drawn in its part's colour; in phase 1, with or without RAM, every part's line. The OS lines are grey, which is the OS's colour. With RAM before phase 1, row 12 holds all four chips in one row, and mode 2 gives one hue a row: it stays grey.
3. **The speaker's screen** (POKEY out, or its timer dead) in POKEY's pink, title and line, until phase 1 removes it.
4. **Not** on the steady border, the RAM rows or the verdict row: those are the status.

**Brightness, for a black-and-white set.** The brightness steps already in use: black 0 (the suite's gaps between beeps: "its pause, black and silent", `src/common/report.asm:88-89`), steady red 4, the red flash 8, steady green 8, the green flash 12, yellow 12. The parts' flashes are 14, 12, 10, 6 and 8. Over a fault's steady red (4), the OS, the PIA, POKEY and ANTIC each flash at a brightness no other flash in a fault code has. GTIA shares the red flash's 8, so on a black-and-white set GTIA's code looks as every code looks today. Why not step 2: the suite's gaps are black, so a step-2 flash is lost there. With 0, 4 and 8 taken, five parts need five of 2, 6, 10, 12 and 14, and 2 doesn't work. GTIA takes the shared step because it is the chip that makes the colours: when it fails, its colour is the least to be trusted anyway. Its count (4+3, then 2 short) and its line name it. The line text is the same brightness for every part (`C_LUM`, `src/deadtest/main.asm:28`), as today: on a black-and-white set the words name the part.

**When GTIA or ANTIC is the bad chip.**
- **GTIA** makes every colour: the border, the rows and the boxes are its registers. With GTIA bad any colour can be wrong, the status colours included; with GTIA out the core blanks the picture and nothing shows. Nothing depends on a colour (G1): the sound and the words carry every code. "GTIA collisions dead" leaves the colours working, so its violet shows. The guide says: with `GTIA BAD`, trust no colour; listen and read.
- **ANTIC** draws the rows. With its counter stuck the kernel is out of step (REPORT B5), so a line and its colour land together wherever ANTIC puts them. The border's flash doesn't depend on ANTIC's rows: it is written into GTIA at a note's start, between frames (`show.asm:383-386`), timed by POKEY. So with VCOUNT stuck the flashes stay right. With ANTIC not there there is no picture; the sound carries it.

**The no-RAM rules.**
- **A, X and Y only.** A colour is an immediate or a table read (`lda tbl,x`). Nothing is stored for it.
- **No flag in a chip.** No colour or part number is kept in the PIA or POKEY.
- **Where the part comes from.**
  - The no-RAM round: each turn has its own display bank, assembled for that turn (`src/deadtest/romid/turn.asm:1-3`; the turns, `tools/build.py:406`). So its colour is an assemble-time constant, `ROW9COL`, put in row 9's existing `lda #0` (`frame.asm:143`), from the signals file. The show bank defines it as 0, so its row 9 is unchanged.
  - The show bank with RAM: the part is the first set bit of `R_ROMBAD`, in the page stage B passed, the byte `skr` reads to pick the code (`show.asm:292`). Stage A leaves the part's flash colour beside it (one byte), so a chip note's start reads one byte. Chip notes are played only when the RAM passed.
  - Phase 1's linear round: from a table by the round's position (the item's position in Y's bits 1-5), never stored.
- **The frame kernel's row timing.** The line's colour is the row's existing COLPF2 write with a different immediate: the same two bytes and two cycles (`frame.asm:142-144`), no new write. The flash is written at a note's start, after the frame's last row (row 23, `frame.asm:224-225`) and before the next frame's `WAITVC 124` (`frame.asm:50`): about 40 lines of slack, not row-timed. The speaker loop's flash is the same (`show.asm:790-791`).
- **The position limit** (Y's bits 1-5) is unchanged: colours add no position.

**As built (the flow-first plan's Task 3, which took this table first:
the breadcrumbs).** `signals.txt`'s `[colours]` has the parts' rows
(`part NAME flash crumb`): the flashes above and each part's crumb, its
hue at brightness 4 (OS $04, PIA $A4, POKEY $44, ANTIC $84, GTIA $64;
RAM $30, the darkest red, as $34 is a fault: the plan's question to
Mike, its recommendation for now). `build/signals.asm` has `PC_<PART>`
and `CRUMB_<PART>`. Each test paints the border with its part's crumb
as it starts (Mike: "change the screen color for each test then if it
gets stuck we know where"), and a result's status or the code's
flashes take it back; no crumb is a status colour (`mksignals.py
--crumbs`, `deadtest.py --static`). Not built yet (this design's Task
17 keeps them): the flash on a part's marker and short beeps,
`ROW9COL`, `R_PCOL`, the suite's `PARTCOL`, the swatches; so G14's
"the steady border is always the status" now holds between tests, not
while one runs.

**Which images carry them.**

| Image | Part colours |
|---|---|
| the 8 Mbit cartridge (the dead test, the no-RAM round, the suite) | all of them |
| the standalone 8K dead test (`carts/diag-deadtest.car`) | none: it shows no OS or chip lines (`frame.asm`'s STANDALONE build) and has no room (`show.asm:19-21`; `framemac.asm:7-9`). It keeps v0.16's colours |
| the 8K tapes and the 8K disk set | none: no room. They keep v0.16's |
| the boot disk, the 16K and 32K tapes | test 1's code in the OS's white, where the image still fits with no tested code shaved (a five-byte table and a lookup). The signals file's column says which |

**The guide's colour table** (`docs/USER-GUIDE.md:743-767`) is made from the signals file (G11). Every row gets a brightness column. Under the status rows, a group "Part colours", one row each: the swatch (`tools/docshots.py`'s swatches, extended), the name, the RGB, the brightness, and "flashes on the marker and the short beeps of this part's code; this part's lines are in this colour". Its lines: "Red, green and yellow say how it went. The other colours say which part. On a black-and-white or mistuned set, read the brightness, the words and the beeps." And: "With `GTIA BAD`, trust no colour."

### The words

Mike: "pass, ok can go." `PASS` is the one word for a good result, on the screen, in the voice and on serial.

| Result | Screen today | Voice today | All outputs |
|---|---|---|---|
| A chip line passed (no RAM) | `OK` (`romtext.txt:213-220`) | "pass" | `PASS`. No new word file |
| The with-RAM chips' row | `OK` (`stagea.asm:183`) | silent (G9) | `PASS` (layout below) |
| A RAM row passed | `OK` (`text.txt:7-20`: zero page, stack, banks) | silent | `PASS`: `ZERO PAGE  PASS`; `BANK 1 $0000-$3FFF  PASS      76543210` (the digits stay in columns 30-37, under the boxes) |
| A chip not checked | `--` | "not checked" (`words.txt`, the word `skipped`) | `NOT CHECKED` on the no-RAM line (`GTIA       NOT CHECKED`); `--` stays in the with-RAM row, which has no room; the guide says `--` is "not checked" |
| A fault | as now | as now | none |

**The with-RAM chips' row, in 40 columns.** Today (`stagea.asm:183`, copied to the row by `chips.asm:209-217`, 40 bytes):

```
column   0         1         2         3
         0123456789012345678901234567890123456789
today    ANTIC OK  GTIA OK  POKEY OK  PIA OK
PASS     ANTIC PASS GTIA PASS POKEY PASS PIA PASS
faults   ANTIC BAD  GTIA --   POKEY BAD  PIA PASS
```

- Today: 35 characters and five blanks. `BAD` goes at columns 6, 15, 25 and 33 (`BADAT`, `chips.asm:259`, `:263`, `:273`, `:277`); `--` at 15-16 (`chips.asm:268-269`).
- With `PASS`: exactly 40 characters, single spaces; the five padding blanks go. The results sit at 6-9, 16-19, 27-30 and 36-39.
- `BADAT` goes to columns 6, 16, 27 and 36, and writes four characters, `BAD` and a blank, so no `S` is left behind. `--` goes to 16-17, with 18-19 blank.
- Column 39 is used for the first time on this screen (row 14's tries sit at column 38, `chips.asm`'s `R_LINES+200+38`). Column 0 is in use today, so a TV that cuts the edges cuts both alike.
- Serial sends the row as shown (`conbank.asm:77-93`), so it reads the same. With RAM good results are not spoken (G9).
- The suite's own result screens: not checked here; the builder greps them for `OK` as a result word.

The tree design's goal 1 says "Every result is shown and spoken, every round, on every machine" (`2026-11-26-deadtest-tree-design.md:97`). It gains a line: "with RAM, good results are shown, not spoken."

### Both outputs at once

| What | How | Cost and risk |
|---|---|---|
| The suite's beeps | already on both | none |
| The dead test's beeps, POKEY good | in phase 1's plain show the CPU is free during a note: the counted tone loop the speaker loop has today sets POKEY's tone and flips the speaker at the same pitch. In the kernel show the flip can come only at row syncs: a rough buzz, good for counting | phase 1's sound steps change from a fallback chain (words, then tones, then the speaker: gap T1-5) to "always both" |
| The dead test's words | in the word player's page loop, after each sample goes to AUDC1, its top bit goes to CONSOL: two instructions a sample, A only | about 10 bytes a page loop, about 6 KB over the 26 word banks; each bank's free room is checked by the build |
| Quiet between syllables | the word files are made with near-middle samples pinned to 7, so the top bit doesn't chatter in a silence | a tool change (`tools/mkwords.py`) and new word files |
| Words when POKEY is out | the word player is timed by ANTIC's line sync (`speak.asm:49-78`), not by POKEY. So the plain show can speak on the speaker alone | phase 1's plain show |
| On an XL/XE | both outputs at once, as on a 400/800 (Mike's pick). The speaker is mixed into the TV sound with POKEY there, so the one-bit copy roughens the voice | if it is worse in the listening, a build switch makes it the 400/800 only, or only when POKEY's probe fails |

**The speech experiment: a go.** Mike, on the speaker's sound: "it's good just scratchy, same sound almost, completely fine." On words there: "that has been working more fun with a real console speaker." The experiment build (the gap roadmap's D20, pulled forward): the top-bit write and the pinned word files, both outputs, every machine. Then Mike listens on the 800 and the 800XL. If the letters can't be told apart on the speaker ("C", "D", "E", "bit", "bad" differ mostly in consonants), the fallback is "charlie, delta, echo, fox" for C, D, E, F. If the speech is dropped later, the beep code is the speaker's whole message, which is why every code above is complete by rhythm alone.

**As built (the flow-first plan's Task 12, 2026-12-14; d3's Task 19 moved there): the dead test's words on both outputs, always (F7).**
- **The player** (`src/deadtest/speak.asm`'s `WPAGE` and `WPAGEQ`): after each sample's AUDC1 write, `and #8` / `sta CONSOL`, A only: 6 cycles, 10 bytes a page loop (90 with the key look below; 80 without the speaker). On every machine, POKEY good or not. `build.py --nospkwords` (`SPKWORDS` 0: d3's P8) builds POKEY alone, its banks packed for that loop; its build stays in `build/`.
- **The pin** (`tools/mkwords.py`): the levels are rounded straight to 16, so silence sat on the 7/8 line and every faint stretch flickered across it, a chatter on the speaker (8,191 of 60,812 changes where the word is under 1/25 of full scale). Every stretch of 16 samples (1 ms) or more within levels 7-8 is made 7, and the ramps go to and from 7 (the speaker's rest): 7 such changes left. On POKEY 11.4% of the samples move by one level, all in the faint stretches: the old gate's rule (Task W's, left off) at 7, so the gate went. 12% fewer bytes: 22 word banks in place of 24.
- **A key stops a word only on SKSTAT reading exactly $FB three reads running** (call C7, Mike's F2): START and fire are read between words. So GTIA out, reading START or fire down at random, no longer cuts the words.
- **POKEY out** speaks on the speaker alone: at the code's end (`spkbank2.asm`, a second speaker bank, after the out rule and `P_WSYNC`, VCOUNT stepping by WSYNC: the voice probe with POKEY out, C6), and, with no RAM, every ROM-phase line (`romid/turn.asm`'s `rd_v`: `P_POKEY0` and `P_LINE`, or `P_WSYNC`).
- **Not built (no listening yet):** the 400/800-only switch the table names ("if it is worse in the listening"): Mike listens on the 800 and the 800XL first; the letters' fallback ("charlie, delta, echo, fox") likewise.
- **Checks:** `deadtest.py`'s `wd-spk`, `-xl` (CONSOL bit 3 changes 200 times or more in each word, 484 at the fewest), `wd-spk-quiet` (none in a word's first and last 8 ms: its ramps), `wd-nopokey`, `-xl` (the PIA's line on the speaker alone, no RAM), `wd-nopokey-ram`, `-xl` ("pokey bad" at the code's end), `wd-start-noskip`, `-xl`, `wd-fire-noskip` (the word whole), `wd-key-stops`, `-xl` (cut); `--words` (each sample's top bit on its scan line, the pin, one SKSTAT read a plain byte). `wd-nogtia-words`, `-xe` wait on the flow-first plan's Task 13 (the tune restarts on SELECT's noise with GTIA out: known gaps). The review's fix round: `wd-wsync-turbo` (`P_WSYNC` alone from every bank's bytes: a good ANTIC passes from starts across the frame's end, no ANTIC and VCOUNT stuck fail), `wd-turns-*` (POKEY out, no RAM: the code's end's phrase and every line of the round spoken), `wd-noantic*`, `wd-vc0*` (no ANTIC, VCOUNT stuck: no word, every turn).

**As built (signals Task 16b): the fixed signals on the speaker too (G7).** The suite's codes, the charge, the doom and the notice were on both already (`report.asm`'s `delay`). Four fixed signals POKEY played alone (rows 1, 8, 11 and 12) now sound on the console speaker at the same time, each writing CONSOL with its key bits (0-2) clear. (The suite's stuck-stick pews, row 9, `stuck.asm`, are still POKEY's alone: the row's change is the dead test's, in phase 1, and this task's list is rows 1, 8, 11 and 12.)
- **Row 1, the chirp** (`boot.asm`'s `ch_tick`): three ticks, on the chirp's steps whose AUDF's low four bits are 4 (68, 52, 36: 0.03, 0.07 and 0.11 s in, 0.04 s apart), each 10 flips of the speaker's bit at Y's bit 2 inverted (about 2 kHz, 2.3 ms); POKEY's sweep is timed as before.
- **Row 8, the typing** (`report.asm`'s `typing`): each of the nine clicks also 10 flips at X's bit 3 inverted (about 980 Hz, as the OS's keyclick, 4.6 ms).
- **Row 11, too little RAM** (`boot.asm`'s `rm_tone`, registers only): on, 256 flips, one every 36 scan lines (218 Hz, 0.59 s; POKEY's note 0.59 s now too, was 0.60); off, 0.6 s. `AUD_ON` and `AUD_OFF` differ only in bit 3, the speaker's, so the register that holds AUDC1's value flips it.
- **Row 12, a sector that won't read** (`dload.asm`'s `dl_spk`, in `dl_in`, which `dl_err`'s loops call): the speaker's bit is VCOUNT's bit 4 (32-line halves, about 240 Hz, not 220): 9 bytes, nothing counted, and steady through the OS's VBI, which runs during the loader and sets the bit each frame at the frame's line 248 (VCOUNT 124, where bit 4 sets it too). A counted 36-line half took 17 bytes; the RAM pieces' loader had 14 to page 7's end.
- **No room, v0.16's (POKEY's alone)**, `build.py`'s `speaker_report`: the chirp's ticks (`NOTICKS`, 24 bytes) on `diag-8k-01-ram` (22 bytes free before the typing's 8 took them to 14), the disk set's copy, `diag-8k-02-rom` (23) and `diag-8k-memtest` (7); the sector tone (`NOSPKERR`, 9) in the boot disk's ROM piece (3), so its own copy of the loader, as it loads the next piece, sounds on POKEY alone. The typing and the too-little-RAM tone fit everywhere they are.
- **Checks:** `rep-chirp-spk`, `rep-typing-spk`, `rep-needram-spk` (each `-xl`) and `disktest.py`'s `disk-sector-spk` (`-xl`) and `disk-sector-spk-menu`. The guide's table of them, "the fixed signals on the speaker", comes from the file (`[guide]`'s `speaker`).

### One file for the signals (G11)

A new source, `src/common/signals.txt` (the name is the builder's), one row per signal and code: its id, meaning, element list, status colour, part colour, phrase, screen text, serial text, which images carry it, and its v0.16 alternate. From it the build makes:
- the tone tables (`tt_frq`, `tt_col`, `tt_len`, `tt_gap` in `src/common/report.asm:44-60` and the dead test's copy, `src/deadtest/show.asm:38-53`), and the part colour table and `ROW9COL`s;
- the guide's "Colours" and "The beep code" tables and the dead test's code table, between markers in `docs/USER-GUIDE.md`;
- the expectations `tools/deadtest.py` and `tools/carttest.py` test the sounds and colours against.

A build check fails when the guide's tables differ from what the file gives, and a static check proves G2: no two rows have the same rhythm, except the pairs named above.

**As built (signals Task 14a: the file's first half; plan call P7).** `src/common/signals.txt` and `tools/mksignals.py` (`--asm`, `--json`); `build.py` runs it before anything is assembled (`signals()`, also from `mads()`, so `disktest.py`'s own builds have it).
- **The file:** `[elements]` one note a row (name, Hz, clock 64 or 15 kHz, AUDF, the dead test's speaker pitch or `-`, length s, flash colour, and the quiet after it: a gap's name or seconds, the one column P7 didn't list, which the tables' `tt_gap`/`sk_gp*` need per kind); a tune is `name.1`, `name.2`, ... (`charge`, `doom`, `notice`). The two closers are two elements, `closer` (the suite's, 220 Hz at 64 kHz) and `closer15` (the dead test's at 15 kHz, P5; 213 Hz on its speaker). `[gaps]`: `g1`, `g3`, `g7`, and the tunes' own, `gc` (0.03 s) and `gd` (0.1 s). `[colours]`: name, value, RGB, brightness (checked against the value). `[codes]`: rows 1-14 and 20-32, `|` columns, each shape as built today (rows 20-32 still v0.16's codes with Task 13's lengths: Tasks 15 and 16a change them), `dead: ...; suite: ...` where the programs differ, parameters before the colon (`dead n=1..3 d=0..7: doom long*n short*d+1 closer15 pause*3`), `+0.8` for the suite's `WAITMS 800` between groups, `(...)` for a sound no table makes (the chirp, the typing, the pews, rows 11, 12 and 14's tones). No `[alternates]` rows yet (Task 14b).
- **`build/signals.asm`:** every table Task 13 left by hand, as macros `report.asm` and `show.asm` include: `tt_*`, `sk_frq`, `sk_ctl`, `sk_col`, `sk_lnl/h`, `sk_gpl/h`, `sp_gq`, the speaker's `SPKK` lines (`SG_SPKK`) and its pause (`SG_SPK_PAUSE`). The layout (which elements, in the kinds' order, which under `RPSYS`/`RPNOTE`) is the generator's (`SUITE`, `DEAD`); an `.error` pins the code's `T_*` numbers to it. The speaker's tone blocks are named for their AUDF (`sq_t149 SPKTONE 149`), so a pitch the file names with no block stops the build; `hw.asm`'s `F_ENDQ` and `F_ENDS` went (the file's `closer15`). No `SG_<NAME>_V16` flags yet (no alternates). The standalone keeps v0.16's tables by hand under `.ifdef STANDALONE` (Task 14b's alternates are to make them).
- **`build/signals.json`:** the elements, gaps and colours; every code expanded per program and parameter value to its notes `[Hz, s, quiet after]`, the speaker's (the suite's at its one pitch, 981 Hz), and the dead test's positions (notes and pauses: b3d7's 18, the longest); the file's md5.
- **The checks:** `carttest.py`'s `sig_notes(code, prog, **params)`, `sig_speaker`, `sig_beeps`; `beep-b2d4`, `beep-pass`, `beep-closer`, `beep-doomgap`, `spk-nopokey-b2d4`, `spk-closer`, `spk-t4dead-fault`, `spk-pokeylate-fault`, `spk-nopokey-noise-ram-s*`, `rep-passbeep`, `rep-closer`, `rep-notice`, `t1-32k-xl-pia-a1h-8` take their sounds from it; `sig-json` (no run) wants the JSON made from the file as it is, with every row.
- **Proof:** every image md5-identical to Task 13's (the 30 release files, the standalone 763fc278, the 196 images in `build/`). Mutant: the file's `closer15` 1.2 s made 1.3 (one unit of the file's tenths; 80 table units, not 74): the 8 Mbit image's md5 differs (443c163e, not ebf85814), and `beep-closer` and `-xl` on it fail against the file as it is (the closer 1.32 s, not 1.21). One table unit (1.22 s, 75 units) changes the md5 too (a12bfe96), but its 16 ms is inside `notes()`'s 2 frames (the dead test's notes end on a frame): the checks pass, so a length is checked to about 2 units.
- `show.asm`'s guard that `F_RSHORT` is `F_J2`'s pitch (its shared tone block) went with the blocks' names: the file gives `rshort` and `charge.3` both AUDF 47, and the block is `sq_t47`.
- **R73 (a commit of its own, after the identity proof): the notice is steady yellow,** as row 7 says. Before, with no confirmed picture (`QUIET` 0: the RAM summary's `notdone`), `tone` wrote black between its notes and for 1.4 s after the last (`t1-32k-xl-pia-a1h-8`: black at 16.02, 16.41 and 17.21 s). `[elements]` got a ninth column, the border in the quiet after the note in the suite: `black`, or its flash colour held (the notice's `yellow`; `-` for the dead test's own, whose border goes back to its status). The generator gives `SG_TT_HOLD`, the first suite kind that holds (13, the notice's; those must be the table's last), and `tone` skips its black write for them, assembled only where the table has them (+4 bytes: the boot disk's ROM piece 7 to 3 free, `diag-8k-02-rom` 27 to 23, the cartridge's bank 1 1,136 to 1,132). Every other image's `tone` is byte for byte as before: `diag-8k-03-input` (`NONOTE`), the 8K RAM tape, the memory tests, BASCRC and the standalone are md5-identical. Checks: the pin "no black border write during the notice" in `rep-notice`, its new twin `rep-notice-xl` (XL3: test 1 by itself, START at 70 s in its count, the notice from 70.26 s) and `t1-32k-xl-pia-a1h-8`; the two cartridge pins are covers (its suite runs with the picture confirmed, so the border was already steady there), the tape's failed before (3 black writes) and passes after. Mutant: the notice's quiet set back to `black` in the file: `SG_TT_HOLD` 256, the 32K tape byte-identical to before R73 (63281a65), and `t1-32k-xl-pia-a1h-8` fails.

**As built (signals Task 14b: the file's second half; plan call P7).**
- **The guide's tables** come from the file's sixth section, `[guide]` (one row a line: the table's name and its cells, as the guide shows them; values from the file in `{...}`: `{long.length}`, `{doom.3.after}`, `{green.rgb}`, `{long.hz~440}`, the guide's round figure for an Hz, within 1%, `{25.dead.rshort}`, a count from a row's shape, `{20.dead.n}`, a parameter's range). Three tables, `colours`, `beepcode` and `deadcode`, between `<!-- signals: NAME -->` and `<!-- /signals: NAME -->` in `docs/USER-GUIDE.md` (a blank line inside each marker, so no renderer takes one for a row). Made first from the guide's own tables, letter for letter: the generated text is the guide's text as it was. `build.py` stops when one differs (`mksignals.py --guide docs/USER-GUIDE.md --check`; `--write` rewrites them). P7 named five sections; the guide's text needed a place in the file, so `[guide]` is a sixth, as R74 grew the columns.
- **The 8K standalone's tables** (`show.asm` under `STANDALONE`) are made too: `SG_STD_*`, from the alternates it always takes (`mksignals.py`'s `STANDALONE`: `closer.v16`, `doomgap.v16`, `passbeep.v16`), every count at 64 kHz (units x 1042 - 1, as its `TIMERX`). No tone table is written by hand anywhere now. Its md5 stays 763fc278.
- **`defs.asm` includes `build/signals.asm`** (`report.asm` takes its macros from there), so every part of a one-load image sees the alternates' flags; `show.asm` includes it once, before its two branches.
- **The tables as built (ruling R75):** `deadtest.py --static`'s `static_tables` compares them unit for unit with `build/signals.json`: the suite's four tables in every image `build.py` assembled (`build/assembled.txt`: 35 of them have one), the show bank's `sk_*`, `sk_ctl`, `sp_gq` and `SPKK` lines, the standalone's `sk_*` (the JSON gained `standalone`, `tables`, `taken` and `alternates`). A one-unit drift (16 ms, inside `notes()`' 2 frames) fails there. Mutant: `closer15`'s count one unit long in the generated tables alone (75 x 256 - 1, the JSON's 74): the 8 Mbit image's md5 differs (e3646390...) and `--static` fails on the show bank's `sk_lnh` (74, not 73): 16 ms more, inside `notes()`' 2 frames (Task 14a's one-unit try passed `beep-closer`).
- **Proof:** every image md5-identical to Task 14a's (245 files: the release files and `build/`'s images, the standalone 763fc278); the guide's tables identical text.

### Keeping v0.16's sounds (Mike's answer 15)

Mike: "ok, preserve the jingles to put back maybe." The new sounds are the default; v0.16's are kept in the signals file as **named alternates**, so any can be put back by a build switch.

| Alternate | v0.16's sound | New default |
|---|---|---|
| `closer.v16` | the closer at 0.6 s | 1.2 s |
| `doomgap.v16` | 0.41 s after doom | 1.4 s |
| `passbeep.v16` | the per-bank pass beep: 438 Hz, 0.6 s | 780 Hz, 0.2 s |
| `notcomplete.v16` | the start-up chirp | the notice: long, short, long |
| `bank1noram.v16` | bank 1 no RAM: 1 long, 1 short | 1 long, no short |
| `final.v16` | the final result: 1 long, then each bad bank's number in shorts | n long per bad bank |
| `chipcodes.v16` | the OS: 1 long, 3 short for any part; the PIA, POKEY, ANTIC/GTIA: 4, 6, 7 long and 1 short, no marker, ANTIC and GTIA alike; test 1 one long, its items one code, no marker | the marker, the part, GTIA's 2 short; test 1's marker and two long, each item its own (as built: the groups of four are `grouping.v16`'s, ruling R81) |
| `grouping.v16` | counts played straight, no fours; one gap for every job | G5, G6, G13 |
| `colours.v16` | every flash red or green; chip lines grey | the part colours |

**How a switch works.**
- `tools/build.py --signals v16` takes every alternate; `--signal closer=v16` (repeatable) takes one.
- An alternate that is only table data (a length, a pitch, a colour) changes the generated tables and nothing else.
- An alternate that changes a code's shape (the marker, the groups, the items' own closers) sets an assembler flag in the generated `build/signals.asm`, and the code keeps both paths under `.if`. Each path is in the cartridge's free banks; where an image has no room for both, the signals file's image column says which it carries.
- The checks' expectations come from the same file with the same switch, so a v16 build is checked against v16's sounds.
- So the alternates don't rot: the static check assembles the v16 tables and flags on every build (not a whole second build).

**As built (signals Task 14b).** `src/common/signals.txt`'s `[alternates]`: one value a row (the alternate, what it replaces: an element's column, a code's, or `code`, where the code keeps v0.16's way; v0.16's value). Task 13's four:
- `closer.v16`: the suite's `closer` 0.6 s; the dead test's `closer15` 220 Hz at 64 kHz (AUDF 144), 0.6 s, its speaker AUDF 144's pitch; `code`: `show.asm`'s speaker tone block `sq_t144` in `sq_t149`'s place (`.if SG_CLOSER_V16`).
- `doomgap.v16`: doom's last note's quiet 0.41 s.
- `passbeep.v16`: the pass beep per bank 438 Hz (AUDF 72), 0.6 s.
- `notcomplete.v16`: row 7 the start-up chirp; `code`: `defs.asm`'s `NOTICE` plays the chirp (its other way, `NONOTE`'s too, byte for byte v0.16's; `partial` now plays `NOTICE` in every image) and `report.asm` leaves the notice's kinds out (no `RPNOTE`).
- Task 15's three, the dead test's codes ("Every code, in one table", As built: signals Task 15): `chipcodes.v16` (rows 25-29's shapes; `code`, `show.asm`'s `V16_CHIP`), `grouping.v16` (a gap's seconds, a new target: `g3` and `g7` 0.2 s; `code`, `V16_GROUP`), `bank1noram.v16` (row 21's shape; `code`, `V16_NORAM`). The 8K standalone takes these three too, six in all.
- Task 16a's, the suite's codes ("Every code, in one table", As built: signals Task 16a): `final.v16` (row 31's shape: one long, each bad bank's number short; `code`, `report.asm`'s `rp_grp`), and the suite's part of two of Task 15's: `chipcodes.v16` (rows 26-29's suite shapes with no marker and GTIA ANTIC's; row 30's: test 1 one long, its items one code; `code`, `report.asm`), `grouping.v16` (`gs` 1.0 s, the suite's v0.16 gap; row 20's shape, a RAM bank's bits one code; `code`, `report.asm`: and every item a round). Eight in all.

`build.py --signals v16` takes every one, `--signal NAME=v16` one (repeatable); `mksignals.py` takes the same switches. `build/signals.asm` holds the build's tables and its flags (`SG_<NAME>_V16 = 0|1`, every alternate), and under `.ifdef SG_ALT` every alternate's. The checks' expectations (`build/signals.json`) follow the switch; G2 and the guide stay the release's. **The rot check:** every build assembles the show bank and the cartridge's bank 1 with `SG_ALT` (into `build/scratch/v16-dead6` and `v16-cart8m-sysa`; since signals Task 16b its bank 0 too, `v16-cart8m-ram`, the RAM's report with the chips, `RPRAM` and `CHIPCK`: `grouping.v16`'s `rg_ram` into `rp_grp`, which bank 1 doesn't assemble), and the standalone takes its three anyway; an alternate that no longer assembles stops the build. Mutant: `sq_t144` renamed: the default build's show bank assembles, the rot check's doesn't (`Undeclared label SQ_T144`), and the build stops.

**Run once** (`build.py --signals v16 --nodeploy`): the four sounds come back, the standalone still 763fc278. Task 13's checks with the default's expectations (`beep-closer`, `beep-doomgap`, `spk-closer`, `rep-passbeep`, `rep-closer`, each with `-xl`, `rep-notice`, `rep-notice-xl`, `t1-32k-xl-pia-a1h-8`) all fail, each on v0.16's sound: the closer (220, 0.62), 0.417 s after doom, no 213 Hz closer on the speaker, the pass beeps (438, 0.60), the chirp's AUDF1 79 in place of the notice. The 52 checks Task 13 rewrote, in their form before it (72d0227's `deadtest.py` and `carttest.py`), all pass (48 in `deadtest.py`, 4 in `carttest.py`). With the v16 expectations (that build's own `build/signals.json`), the checks whose sounds come from the file pass on it (`beep-closer`, `beep-doomgap`, `rep-closer`, each with `-xl`, and `beep-pass`); four keep a window or a pin set by hand for the new lengths and fail there: `beep-b2d4` (its window ends before the new closer starts, and v0.16's comes inside it), `spk-closer` and `-xl` (their window takes in the next round's doom), `rep-passbeep` and `-xl` (a pin on AUDF1 72, v0.16's pass beep's pitch; the `-xl` twin's window holds four beeps), `rep-notice` (no table can say the chirp: `sig_expand` now gives a code whose sound an alternate took out of the tables notes no run plays, so that check fails and the checks still load).

### Which images carry what

The standalone 8K dead test (`carts/diag-deadtest.car`) shares the tone logic but has no speaker and no words (`show.asm:19-21`), and no room even for counted waits (`framemac.asm:7-9`). The 8K tapes are as tight. The rule for them:
- they take what is table data (the closer's length, the 1.4 s gaps, a code's counts) if the image still fits with no tested code shaved;
- what needs new code (the marker, the groups of four, the part colours) they don't get, and they keep v0.16's for that row.

The signals file's "which images carry it" column says so per code. The guide prints a line from it ("on the standalone dead test and the 8K tapes: ..."), and `README.md:23` ("the same tests, screens, colours and beeps") is reworded if any image differs.

**As built (signals Task 16a).** The suite's codes need code, not only data (each fault an item, the fours, the marker), and `report.asm` is in every suite image, so `build.py` gives `V16CODES` where there is no room: `diag-8k-02-rom` (23 bytes free; and its disk in the disk set), `diag-8k-memtest` (7; and its disk), and the boot disk's RAM8 (an 8K machine's RAM piece: its new code would end past $1BFF) and ROM (3 bytes free; the new codes take 112 more). Those keep v0.16's code byte for byte (the boot disk's pieces differ from 2031a19's only in the disk table, `DTSL`/`DTSH`/`DTCNT`, which the other pieces' new sizes move). The boot disk's RESULTS has the room, so it plays the new codes (Task 16a's fix round 1, by this rule: the first build gave it `V16CODES` too, so that test 1's code would sound the same at its own result and at the final, and the review found no ruling for that): on the boot disk test 1's own result (ROM) plays v0.16's code and the final (RESULTS) the new one, and the final's bad banks (row 31) and pass beeps (row 4) are the new ones there; the guide says so. Freeing 112 bytes in the ROM piece instead (so both pieces take the new codes) would take more than dropping its CRC-8 rider (21 bytes) and no tested code is shaved: not done. A system program whose report no code can reach (`RPDOOM`: no test 1 and no final with the RAM's results) plays the doom alone and leaves the codes' own code out, so `diag-8k-03-input` (2 bytes free before) fits the marker's table bytes it doesn't need: it has none (`RPMARK` only where a code plays the marker). `build.py`'s `codes_report` prints the three lists; signals.txt's images column (rows 4, 20, 30, 31) and the guide's beep code say which images keep v0.16's. `README.md:23` and the guide's opening reworded.

**As built (signals Task 16b).** The speaker's copies of the fixed signals (rows 1, 8, 11, 12) need code, so the same rule: the chirp's three ticks are in every image with the chirp but `diag-8k-01-ram` (and the disk set's copy), `diag-8k-02-rom` and `diag-8k-memtest` (`NOTICKS`: v0.16's chirp, POKEY's alone; each stops at "no screen block fits in 8K" with them); the sector tone in every copy of the disk loader but the boot disk's ROM piece's (`NOSPKERR`); the typing's clicks and the too-little-RAM tone everywhere they are. `build.py`'s `speaker_report` prints the lists, signals.txt's images column (rows 1 and 12) and the guide say so.

## Loop the other chip tests after a fault

Mike: "It should loop the other chip tests to report what it can."

**Today.**
- **POKEY out or its timer dead:** the speaker's screen has two rows, the title and one line. With RAM good, stage A's results are in RAM but the screen doesn't point at them. With no RAM the OS and chip turns never start, because they are timed on POKEY (`show.asm:727-748`, `:972`, `:343-364`). Confirmed on the XL/XE.
- **POKEY good, RAM good:** the chips are checked once, at power-on, by stage A. Each round repeats one fault's code and phrase only, in this order: RAM bank 1, 2, 3, the ROMs, ANTIC or GTIA, POKEY, the PIA (`show.asm:209-312`, `:519-547`). A second bad chip is on the screen but never beeped or spoken. (FX8 is the case where that order hides the true fault.)

**The rule (G12).** Every round, every part the dead test can still reach is checked again, and **every** failed part gets its own line on every output that still works: its screen line in its part's colour, its serial line, its code and its phrase. A part that can't be checked because another failed says so (`NOT CHECKED`), and never `BAD` (T5). The order is the tree's.

**Who builds it.** Phase 1 (D4), which already plans it:
- Task 4, the plain show: `spk_loop` goes; with POKEY out the round reaches every OS and chip line, counted, with each line's code on the speaker (`2026-11-29-deadtest-tree-phase1.md:611-660`; gaps B-6g, B-7f, T1-5).
- Stage A is not run any more, so with RAM good the chips are checked every round by the same turns the no-RAM round uses.

**What this design adds to phase 1's plan:**
1. **With RAM, the round plays one code and one phrase per failed part, in the tree's order,** not the first only. The position is where the code is in the linear round: no counter, no flag in a chip.
2. **Each line's code is row 20-29's**, so the no-RAM lines, which have no code today, gain one, with its part colour on the flash.
3. **G9 holds:** with RAM the good lines are shown and sent to serial but not spoken.

**Proof (phase 1's checks, named here so they match what Mike saw).**
- `plain-nopokey-ram` and `plain-nopokey-noram` (`--nopokey`, `--pokeyt4dead`; RAM good and `--ram 0`; and `-xl`): every OS line and chip line shows each round; `NO RAM` shows when there is none; each line's code is on the speaker.
- `round-two-chips` (`--pokeydead --gtiadead`, RAM good): both codes and both phrases each round, in the tree's order.
- `nopia-noise-round` (RAM good, PIA out on the machine's own bus, several seeds): the PIA is named and the round goes on; the zero page and stack rows never flicker.
- `pia-a1-power` (phase 1's own): `RAM: SEE THE PIA LINE`, `PIA  BAD: REGISTER SELECT` shown and spoken; `rid-pia-a1-round` (FX12).

## The doc changes

So the guide matches the code exactly. "M" numbers are the inventory's mismatches (`signals-inventory.md`, part 4).

| Doc | Where | Change |
|---|---|---|
| `docs/USER-GUIDE.md` | "Colours" (`:743-767`) and "The beep code" (`:769-817`) | both tables made from the signals file (G11); the part colours and a brightness column. Until that is built, by hand: |
| | `:779-781` (M1) | the suite beeps on the console speaker too, at one pitch, so there the lengths are the code |
| | `:794-795` (M2) | the ROM test's short beeps **count the failed item's number**, not "one per failed item" |
| | `:804` (M3) | the final result: as row 31 |
| | `:751`, `:773-781` (M4) | the per-bank pass beep is listed, with its new sound (row 4) |
| | `:812-815` (M5) | a bad image checksum is doom, one long, the closer |
| | `:766`, `:771` (M6) | "every colour comes with a sound" is not true of yellow "testing", purple, or black: say which do |
| | `:319-320` (M7) | the dead test's code table becomes rows 20-29 |
| | new, after the code table (M8) | which faults are beeped and spoken in a round, and in what order (G12) |
| | `:359-362` (M9) | "With POKEY out": drop "the charge on a pass" (FX1) |
| | `:444`, `:455` (M10) | one word, `PASS`, for a chip line; `NOT CHECKED` |
| | `:288-291`, `:449-450` | VCOUNT stuck: the picture can be junk in other modes; after a key the suite has no picture (until FX3: it hangs) |
| | `:373-376` | the speaker's screen and the lines, once phase 1 builds them |
| | `:322` | "Bank 1 with no RAM beeps as bank 1, D0" becomes row 21: one long, no short |
| | `:787-789` (M13) | the pass flashes: the first round comes 2 s after the charge, later ones every 5 s (`report.asm:324-340`) |
| | `:330-336` | the keys on a fault: with `ANTIC BAD` a key still goes on (Mike's A 4); until phase 1, "with `PIA BAD` no key goes on" (FX2); with `GTIA BAD`, a keyboard key only (FX10) |
| | `:428` | `WRONG SET` only when the other chip is known to be from another set (FX11) |
| | `:544-556` (M11, the PIA's register selects) | Revision 1 left this for Mike's answer on the boxes; his answer 6 replaced the boxes. A0 on an XL/XE can show as an OS fault until FX8; A1 with no RAM names the PIA once, then the round stops (FX12); A1 with RAM, a dark screen and one note, as now |
| | "The dead test", near `:251-254` | three `NO RAM` rows on a machine known to have RAM point at the PIA (until phase 1) |
| | "Where to read more" | the research's new sources, with their URLs; a link to the fault core's picture page (Mike's answer 17) |
| | the planned "Nothing at all?" foreword | the $F000 chip: with it out or flaky nothing can run, so nothing reports it (D2, then D9) |
| `docs/DEVELOPMENT.md` | `:529-531`, `:1812-1814` | FX1: timer 4 dead is a fault |
| | `:1476-1500` (M14) | the tone table from the signals file; `delay` drives the speaker at one pitch; the v0.16 alternates and the switch |
| | the simulator's options | `--nopia` on each machine's empty bus; GTIA out; ANTIC's fetches |
| `src/common/hw.asm:81-82` (M12) | | the unused "siren" pitches go, or are used |
| `tools/deadtest.py` | `:1050-1058` (the A1 comment) | the PIA's line comes once with no RAM (FX12) |
| tree design | goal 1 (`:97`) | "with RAM, good results are shown, not spoken" |
| more design | `:1876-1877`; "The sound" | FX1; the sound steps become "always both"; G5 for the families |
| fs design | branches 4a, 4d, 6f, 6g, 6h, 8e; rules T2 and T8 | today's and the planned expectations; 4a and 8e marked "interim until phase 1: with the PIA bad no press goes on" (FX2); 6f: FX10's interim |
| `README.md` | `:23`; `:71-72` | "the same ... colours and beeps": reworded if any image differs; the part colours. "Long beeps say where, short beeps say what" stays true |
| `CHANGELOG.md` | 0.16 | the fixes, the new sounds and colours, R39 reversed, `PASS` |
| `docs/ROADMAP.md` | "Next: Mike's MiSTer fault run" | FX1-FX13 and the signals work, each with its step (done in this revision) |
| the sources list | (its file was not looked for) | the same new sources as the guide's "Where to read more" |
| phase 1 plan | `:633-638`, Task 4; Task 2b | no charge on the speaker under the speaker's line; one code per failed part; FX8's rule (PIA proved before the machine test); FX12's round |
| the ledger | after R40 | a ruling that replaces R39; the rulings for FX2's interim rule and FX8 |
| gap roadmap | the gap table | new rows: the suite's counted waits (FX3), closed display lists (FX4), the suite's chip probes (FX5), the suite's PIA check (FX9), the low-RAM test's state (FX13), ANTIC's fetches and GTIA out in the simulator, the signals file |
| fault core `docs/faults-design.md`, `FAULTS-MENU.md`, `TEST-SCRIPT.txt`, the kit's README | section 11.3; as in FX6 | FX6's rows |
| the pictures | the fault core's docs (Mike's answer 17), linked from the guide | a page of pictures, one per fault, from the simulator's `--shot` (or Altirra), each machine where they differ; the guide's colour swatches and beep-code pictures in `docs/img/` remade when the tables change |

Before "done": grep the guide, README, DEVELOPMENT and the designs for "7 / 6 / 4", "1 long", "3 short", "the charge on a pass", "rows out of place", "start-up chirp", " OK" as a result word, "never comes" and "boot0.rom".

## The no-RAM rules

Everything the dead test gains keeps them.

- **No RAM, no stack, no zero page.** The FX2 gate, the marker, the groups of four, the word player's speaker write, FX11's lookup and the part colours use A, X and Y only. FX1's guard, FX7's CRC-8 pass, FX8's order, FX10's key rule and the show bank's part byte are stage A's, or read stage A's page, which is used only when stage B passed it.
- **Every wait counted.** Speaker tones and gaps are counted loops in A and X (`show.asm:815-898`). The suite's `vsync` gains the count the dead test's waits already have.
- **No flow state in a chip under test.** No fix here adds a flag to the PIA or POKEY. "Which output" and "which part" are answered by running the probe again, by the round's position or by the bank's own constant, never by a remembered flag. (The flow flags that are in the PIA today come out in phase 1, T1-2.)
- **The position limit.** The tune's position lives in Y's bits 1-5: 31 positions at most (`show.asm:83-85`). Today's longest code uses 18. The marker and the groups add positions; a 12-long family in fours adds more; colours add none. The build fails if any code in the signals file needs more than 31.
- **The frame kernel's rows.** No fix adds a write to a row: the part colour of row 9 replaces an immediate (`frame.asm:143`), and the keys line is picked in blank row 21, as today's are (`frame.asm:207-222`).
- **The elimination order is unchanged.** The codes are numbered by what they name, not by the order they are found in.

## Order

1. **D3, before v0.16 ships** (Mike: "yes when findings land start building"): FX1, FX2 (with the simulator's `--nopia` on each machine's empty bus and a GTIA-out model), FX3, FX5, FX6, FX7, FX8, FX9, FX10 (after the MiSTer look), FX11, FX12's docs; the guide's hand fixes (M1-M8, M13, and the rows this revision adds). Every check on both machines. FX4 and FX13 are not here.
2. **Table data, one small release step:** the closer at 1.2 s, the 1.4 s after doom, the per-bank pass beep, the notice for "not complete". Each changes what the `beep-*` and `spk-*` checks expect; the checks are rewritten first.
3. **The codes, with the signals file (G11) and v0.16's sounds kept as named alternates:** groups of four, items with their own closer (G13), bank 1 no RAM with no shorts, the final result's "n long", the marker, the OS part and ANTIC against GTIA. Then Mike's listening list (open question 8).
4. **The part colours:** the flash table, the show bank's part byte, the turns' `ROW9COL`, the speaker's screen, the suite's codes; the guide's colour table.
5. **`PASS`:** the no-RAM lines, the with-RAM chips' row, the RAM rows, `NOT CHECKED`.
6. **The speech experiment build:** both outputs; then Mike listens.
7. **D4, phase 1:** G12, the plain show, both outputs at once for beeps, every line's code and colour in the round, FX8's rule made general (Task 2b), FX12's cure, FX2's gate comes out, FX10's interim gives way to fs 6f, FX4 with Task 3 if open question 6 points there.

## Approaches considered

**The chip codes.** Mike chose the marker (answer 9).
- **Keep the numbers, add a marker (chosen).** 1, 4, 6 and 7 stay the suite's test numbers; two blips say "a chip". The longest count is 4+3.
- **Renumber, no marker.** Shorter, but 4, 6 and 7 no longer match the test numbers.
- **Two small digits per code, Phoenix style.** Throws away "long is where, short is what".
- **A bare count per fault (AMI style).** Rejected: the numbers mean nothing.

**The part colours.**
- **One colour per part: the OS as one, RAM kept red, shown on the code's marker and "what" flashes and on the part's line (chosen).** Five hues the palette can keep apart, and four of them apart in brightness too.
- **One colour per OS chip, and per RAM bank:** rejected. The palette has about five hues that don't look like a status, and three to eight more can't be told apart.
- **The part's colour on the steady border:** rejected. The steady border is the status (Mike: "red green yellow are good status indicators").
- **A band behind the part's line at a mid brightness:** rejected. Mode 2's text takes its hue from the band and its brightness from COLPF1, so a bright band hides the text on a black-and-white set. The chosen line colour keeps the band at step 0.
- **GTIA's flash at step 2:** rejected. The suite's gaps are black, so it is lost there.

**The with-RAM chips' row with `PASS`.**
- **One row, 40 columns, single spaces (chosen).** Fits exactly.
- **Two rows:** rejected. Row 13 is the live input row.
- **`PASS` only with no RAM, `OK` with RAM:** rejected. Mike: "pass, ok can go."

**Keeping v0.16's sounds.**
- **Per-sound named alternates and a switch (chosen):** one can be put back without the rest.
- **A whole v16 set only:** simpler, but all or nothing.

**Words on the speaker on an XL/XE.**
- **Both outputs everywhere (Mike's pick).**
- **The speaker only when POKEY fails, or both only on a 400/800:** the fallback, a build switch, if the listening says so.

**The speaker's pitch in the suite.**
- **Lengths only (chosen).** No code; works on every format.
- **Three pitches from the tone table.** A few bytes in every RAM image; the 8K tapes may have no room.

**"Not complete".** The notice: long, short, long, level (chosen; Mike: "sure, yes."). Da-da is "two passed" at one pitch; one long note is the closer; the chirp has two meanings.

**The final result's RAM code (row 31).** n long, no short, one item per bad bank (chosen; Mike: "ok"). The research's "1 long, the bank's number in shorts, with the marker" is rejected: the marker means "a chip, not RAM".

**The with-RAM unstable result.** Two passes by CRC-8 (decided). Each byte read twice in a row misses a slow fault; the CRC32 twice is slowest; waiting for D4 and D7 was Mike's option, and he chose now.

**The wrong hand-over (FX2).** A PIA check at the `handover` label (decided). A check at each press site: Y is in use there and seven sites are seven chances to miss one. Waiting for phase 1: v0.16 would ship able to run the suite in RAM it has just called bad.

**A PIA select fault reported as the OS (FX8).**
- **The PIA checked before the machine test, the OS not judged when it fails (chosen).** The true fault first, as the tree orders it.
- **Run the machine test and the OS reads anyway, and only reorder the words:** rejected. The OS rows would still show three unknown 400/800 chips on an XL/XE.

**The suite after `ANTIC BAD`.** Go on, counted and blind, with the fault found again by the suite's own probes (decided: A 4).

**The suite after a chip fault (FX5).** Run the quick probes again in the suite (chosen). A carried byte isn't shown to work; a yellow "not complete" breaks G10.

**The display lists (FX4).** Wait for Mike's answer, then close every fragment with D4 Task 3 (chosen).

## Open questions for Mike

Only these are open. The rest are answered ("Mike's decisions"). Questions 2, 3 and 4 have since been answered by the GHDL whole-core bench (each below; D3 Task 11).

1. **Which machine for which pick?** The saved settings say 400/800 with RAM 800 16K; the script asked for 48K and switched to XL/XE at steps 11 and 25. Were the Chip-menu picks (the PIA ones above all) on the 400/800 or the XL/XE? Was RAM XL 64K or 128K? (The suite's `FOUND:` line, or bank rows 2 and 3 `NO RAM` on a good 16K machine, tell.) Memory (2026-11-29) says the fault core is for the 130XE configuration, which is 128K. Asked at the plan's pre-flight: the MiSTer lists are written for the answer.
2. **Answer 6 was "PIA A1". Was it the "PIA A0" rows?** Your words are exactly what A0 at 0 and at 1 give on an XL/XE. A1 gives a dark screen and one endless note on both machines, in the simulator and in a copy of the core's PIA. A MiSTer photo of "PIA A1 pin at 0" settles it (or the GHDL whole-core bench). **Answered by the GHDL whole-core bench** (the core's own RTL, `.superpowers/sdd/2026-11-30-mister-findings/REPORT.md`, "Revision 3"): A1 at 0 and at 1 give the red border, ANTIC's DMA off and one note (AUDF1 121) held, as `sim.py` has it; A0 at 0 and at 1 give a fault round. So his answer-6 words fit the A0 rows: his "A1" picks were A0's (or the menu was read a row off).
3. **"Second bad pokey":** was the screen one line under the title (`POKEY BAD: BEEPS ON THE SPEAKER`, green border, no words), or the full results screen with `DEAD TEST -- FAULT` and "pokey bad"? Did you press a key before the happy song? **Answered by the bench** (REPORT.md, "Revision 3"): code 9 (POKEY RANDOM+T1 dead) with no key is a plain fault on every machine (red, doom); code 10 (timer 4 dead) gives green flashes, `POKEY BAD: BEEPS ON THE SPEAKER` and the speaker's tune. His "fail on screen, happy song" was code 10 (FX1, built) or code 9 after a key (FX5, built).
4. **"First pia" (crazy) and "second pia" (OK, OK, bank empty):** in menu order the first is "PIA DDRs read FF", but nothing in the core makes that one crazy; "PIA out" on a 400/800 is crazy. Could the first have been "PIA out"? **Answered by the bench** (REPORT.md, "Revision 3"; 400/800 16K): "PIA DDRs read FF" is calm (`TESTING THE RAM`, then doom, serial `NO RAM`); "PIA out" is red from 1.72 s with one note held, ANTIC's display list broken, serial `RAM: BANK 1 BAD, BIT 4`. "Crazy" was PIA out, as the random bus has it; he read the two in the other order.
5. **`gtia-out.flt` at step 14, on the 400/800:** were the words spoken, or did it go straight on to the tests (a black screen, then the suite's chirp)? (And was this the "first gtia" before "second gtia bad was ok"?)
6. **VCOUNT stuck, the earlier "freeze":** did you press a key, START or fire before it froze?
7. **The overvoltage chirp:** did it come from the cartridge by itself, or from booting the `.atr` at step 28? And on which machine?
8. **The listening list,** once the codes are built, on the 800's speaker and the 800XL's TV sound, with POKEY's sound off: the PIA's code (blip-blip, 4 long, 1 short) against bank 4 bit D0 (4 long, 1 short); "two passed" against the notice; doom and one long against two longs; bit D4 (four, a gap, one) against bits D3 and D0 as two items.

## For Mike to approve

Each in a word.

1. The part colours: the OS white, the PIA cyan, POKEY pink, ANTIC blue, GTIA violet; RAM stays red?
2. GTIA's flash shares the red flash's brightness on a black-and-white set?
3. The OS's white shares the suite's "cartridge in the way" white (that one comes with typing)?
4. `PASS` on the RAM rows too (`ZERO PAGE  PASS`, `BANK 1 ... PASS`)?
5. The with-RAM chips' row uses all 40 columns?
6. `NOT CHECKED` on the no-RAM line for a part that couldn't be checked?
7. FX8-FX11 in D3?
8. FX10 waits for your look at step 14 first?
9. With a PIA select fault, the OS rows say `NOT CHECKED` (FX8)?
10. v0.16's sounds kept as named alternates behind a build switch?
11. The speech experiment on an XL/XE: both outputs?
