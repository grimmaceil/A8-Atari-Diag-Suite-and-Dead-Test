# Start prompt for the next session

Paste this into a new Claude Code session opened in this repo's folder.

---

Continue the Atari diag cartridge work on branch `rom-id` (no push until I have tested and say push; then only software and a description of the workflow: never details of my machines or my setup's own scripts). That work is the goal of this session.

Read first, in this order:
1. **Memory:** the index, then the `next-session` memory, then `bench-hub`, `bench-lessons`, `maxflash-programmer` and `mister-fault-core`.
2. **The ledgers** (trust them and `git log` over memory), each from its end:
   - the three ways: `.superpowers/sdd/2026-12-19-three-ways/progress.md` (plan `docs/superpowers/plans/2026-12-19-three-ways.md`; the final review's rulings FR-1..FR-4 and the fix wave's FW-1..FW-3; the parked minors N1, N2, N4-N6);
   - the main line: `.superpowers/sdd/2026-12-01-flow-first/progress.md` (plan `docs/superpowers/plans/2026-12-01-flow-first.md`; rulings F1-F16, R1-R12; the 2026-12-15 session audit, A1-A6);
   - the specific diagnoses: `.superpowers/sdd/2026-12-12-specific-diagnoses/progress.md` (plan `docs/superpowers/plans/2026-12-12-specific-diagnoses.md`).
3. **`.superpowers/results/README.md`:** every saved result. Compare my reports with these; don't re-run to find what I should see.

Where things stand at the hand-off (2026-12-23; nothing running):
- **The repo:** branch `rom-id`, the deploy's commit `263c65c`, docs commits after it; nothing pushed. The ledgers and `.superpowers/results/` are on disk only (not in git).
- **On `_diag`:** v0.16.29 (`.car` md5 `f4ce2238`, `.bin` `094ee683`), deployed 2026-12-21: the three-ways plan, all of it (Tasks 0-9b and the final fix wave, reviewed; one bench pass, 4,087 checks, 0 failed; 0 known gaps). Every prompt answers to one key, one console key and one stick direction, each read once its chip answers; the dead test hands its input status to the suite and reaches it with any chip out but bank 1; an input still down 8 s after its press is dropped with the friendly warning; six of the 8k tapes load in two parts. v0.16.27 and v0.16.28 are beside it, with `TEST-LIST-v0.16.29.md`; every older build is in `_diag/old/` (nothing deleted).
- **My MaxFlash** has v0.16.29 (flashed 2026-12-23).
- **The fault core's part 1** (the inputs, GTIA and ANTIC not there, the chip-out pairs; repo `C:/Users/you/source/mister-atari800-faults`, branch `faults`) is on the MiSTer's SD card: `_faultcore/Atari800_Faults_20261219.rbf` beside the older cores, its 37 `.flt` files (also in `games/ATARI800/faults/`), its `README.txt` and the test list.
- **My testing is pending.** I report against the test list `.superpowers/results/three-ways/mike-test-list.md` (on the share as `TEST-LIST-v0.16.29.md`): A-H by format, FC1-FC24 the fault core's steps, HW1-HW7 hardware only, section 6 the rulings to confirm, section 7 the wording. Its top says what to do first. The last build I gave feedback on was v0.16.27 ("sounds rough on the MiSTer"), as far as the ledger knows.

Next, in this order:
1. **My v0.16.29 results** and my calls on the rulings and the wording (the test list's sections 6 and 7). Fix what I report, each change round deployed as the next v0.16.N.
2. **The parked minors** (the three-ways ledger's end): N1, with the keyboard and both sticks out a fast finish of test 3's three keys drops the console keys early; N2, a chattering console key is dropped unnamed; N5, row 13 runs to 44 columns with seven inputs held (with my wording call). N4 and N6 are check hygiene.
3. **The fault core's part 2:** the rest of the scout `docs/superpowers/specs/2026-12-19-fault-core-scout.md`, after my look at part 1 (repo `C:/Users/you/source/mister-atari800-faults`, branch `faults`).
4. **The 6-bit audio study:** 45 cartridge banks are free now (83-127).
5. **D3 of the specific diagnoses** (ANTIC's, GTIA's and the PIA's faults named by part; the plan's Task D3): not built; D1, D2 and D4 are deployed. I kept its word list as planned (2026-12-13); it waits on my look at the new words' wording (the words' gate is gone: Task 12's pin replaced it, and I chose the pin on both outputs). The room that held it up is no longer short (45 banks free). Queued beside it in that ledger: `PIA FLAKY` (a one-off PIA misread named: design first).
6. **The flow-first plan's Tasks 20-22** (Tasks 1-19 are done and deployed; Task 19's open question was settled by the three ways' Tasks 1 and 7): 20, test 1 with the PIA bad names a 400/800's OS; 21, the suite's picture needs GTIA, GTIA named with no picture; then the audit's fix task; 22, all suites, the review, the deploy, my lists.
   - **The audit's items** (`session-audit-2026-12-15.md`; the ledger's "Session audit" entry): no commit since the audit fixes any of them, so all are open. A1, a ROM turn's clock probe proves timer 2 alone (timer 1 dead with no RAM: the first turn never ends). A2, the way out by hand can't be reached with GTIA out, the PIA bad, no RAM and timer 4 dying. A3, the speaker's second bank and the bad-PIA round's two banks are outside test 1's self-check. A4, the suite's question gates (yesno, gans) have no failing check: look first at what the three ways' matrix now covers. A6, ruling T12-2's follow-up task (the turns' lines spoken with POKEY out and RAM good) and my note of it: look first at what ruling T12-5 changed. A5 is the push scrub (item 8).
   - The flow-first ledger's minors marked OPEN for the coordinator (Tasks 16-18: the read spread, the hint rows that name dropped keys, a wait with no stick plugged in): check each against the three ways before Task 21.
7. **The co-sim** (the Pico version of the diag is IN ADDITION to the Atarimax one):
   - Tasks 1-7 are done and reviewed.
   - **Next: the plan's final whole-branch review** over both repos (the diag worktree `C:/Users/you/source/atari-diag-cosim`, branch `cosim`, its ledger `.superpowers/sdd/2026-12-12-atari-pico-cosim/progress.md`, plan `docs/superpowers/plans/2026-12-12-atari-pico-cosim.md`; the fork worktree `C:/Users/you/source/A8PicoCart/A8PicoCart-branches/A8PicoCart-cosim`, branch `cosim-replay`), with the deferred minors in its ledger. Three are flagged for the final review: pollchange's width, judge()'s bank-3 gate, PicoLink's leaked pipe end.
   - **Then merge `cosim` into `rom-id`** (Mike: "merge after next session"). Both changed `tools/sim.py`: a deliberate merge, then the bench.
   - **The fork** is under the A8PicoCart session's feature freeze: nothing goes to bigcart-all or main until that session says its release is out. Its reference UF2 (v0.2.23, ruling R10) may move after the release.
8. **Before ANY push** (only when I say push): the audit's push scrub (`.superpowers/sdd/2026-12-01-flow-first/session-audit-2026-12-15.md`, A5: machine names, local paths and the share's name in tracked files, this prompt's included), and Mark Watson's non-commercial licence on `tools/ghdl/*.vhd` (noted in LICENSE and README).

Process: subagent-driven (`superpowers:subagent-driven-development`): an implementer, then a Fable reviewer per task; fix rounds resume the implementer; every finding and ruling goes in the ledger.

My rules (all in memory):
- **Suites run on the bench, never all on this notebook** (it runs out of memory): `python tools/bench.py --build` builds on the bench's hub and runs every suite across the bench's machines (4,087 checks, about 36 minutes). Single checks while working may run here.
- **ONE bench pass per batch of changes:** tasks run single checks; the batch gets one pass; break it down only on a FAIL. Never a run for timing alone: the regular runs are the measure. One bench run at a time.
- **Bench slots = each machine's physical cores minus one, longest checks first** across all suites, by the last run's times (the three-ways plan's Task 0).
- **The bench is shared** with the A8PicoCart repo's bench (its tests/bench.py, started from this same notebook) on the same three machines. Both write `~/.atari-bench/runs.log`: a START line when a run starts (with its ETA) and an END line when it ends. Each waits while the other's run is open: a START with no END, not stale (stale once now > eta + (eta - start)). The ETA is the length of the last run of that repo and suite that ran through (a numeric rc). DEVELOPMENT.md's bench section has it.
  - Run the suites on the bench ONLY through tools/bench.py: it logs. A direct allsuites.py run with the hosts file isn't logged and collides with a cart run. Single checks on this notebook are fine.
  - Ctrl-C while following writes no END (the run goes on on the hub): finish it with `python tools/bench.py --attach`, which writes the END.
  - Test anything about the log with ATARI_BENCH_RUNLOG pointing at a temporary file, never the real log. Never edit or delete its lines.
  - A collision doesn't change results (both simulators count cycles), but it multiplies both runs' wall time, and the cart's Altirra cases on bench1 run at the Atari's real speed and time out under load.
  - Leave the cart's folders on the bench machines alone: atari-bench/cart, cart-dev, node, and on bench1 also Altirra-4.40 and a8pc-roms.
- **Models:** Fable is available: Fable for reviewers and the tough tasks; Opus for routine implementers; Haiku only for suite runs. When a Fable call fails on the limit, fall back to Opus and say so (the weekly limit resets Sunday, 5 pm). Tell me where we stand on usage.
- **Commit trailers name the model that really wrote each commit** (Fable, Opus or Sonnet, with its version), not the session's default.
- **Deploy before testing:** each change round as the next v0.16.N, only by `python tools/build.py --deploy` (`--deployonly` when VERSION is already raised; from a clean detached worktree while an agent edits `rom-id`). Tell me each number and what to look for. A review may follow the deploy when I'm waiting, and its fix goes out as the next number.
- **My MaxFlash:** flash it with Maxflash Cartridge Studio through the scripts in `Atarimax/studio-scripts/` (untracked; their `README.txt`: a fresh Studio, "Programmer connected", command 73, the `.bin`, then "Programming Cycle Complete"; never dump after). When the programmer loops connect/disconnect, or the Studio reads its firmware as 00000001, it is not a firmware fault (never run the update for it): close the Studio and ask me to unplug and replug the programmer.
- **The fault core's `.rbf` names carry a date stamp:** `_faultcore/Atari800_Faults_YYYYMMDD.rbf` on the SD card, beside the older ones, so I can find the new one.
- **Hardware:** never suggest pulling or swapping chips.
- **Docs:** keep every doc and citation current; MiSTer material only in DEVELOPMENT.md.
- **Commits:** stage only your own files by name (the build deletes the tracked `-v0.15` release files from the working tree: never commit that). No push until I test and say push.
- **Save results durably** in `.superpowers/results/`, README updated.
