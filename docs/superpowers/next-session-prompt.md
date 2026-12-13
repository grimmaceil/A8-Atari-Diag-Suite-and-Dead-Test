# Start prompt for the next session

Paste this into a new Claude Code session opened in this repo's folder.

---

Continue the Atari diag cartridge work on branch `rom-id` (no push until I have tested and say push; then only software and a description of the workflow: never details of my machines or my setup's own scripts). That work is the goal of this session.

Read first, in this order:
1. **Memory:** the index, then the `next-session` memory, then `bench-hub`, `pico-cart-sim` and `pico-diag-vision`.
2. **The three ledgers** (trust them and `git log` over memory):
   - the main line: `.superpowers/sdd/2026-12-01-flow-first/progress.md`, from its end (rulings F1-F16, R1-R12 in its 2026-12-12 sections);
   - the specific diagnoses: `.superpowers/sdd/2026-12-12-specific-diagnoses/progress.md` (plan `docs/superpowers/plans/2026-12-12-specific-diagnoses.md`, D1-D4);
   - the co-sim: in the worktree `C:/Users/you/atari-diag-cosim`, `.superpowers/sdd/2026-12-12-atari-pico-cosim/progress.md` (plan `docs/superpowers/plans/2026-12-12-atari-pico-cosim.md`, Tasks 1-7).
3. **`.superpowers/results/README.md`:** every saved result. Compare my reports with these; don't re-run to find what I should see.

Where things stood at the hand-off (2026-12-12, late; nothing was running):
- **On `_diag`:** v0.16.7 (`.car` 92e3871a). Each deploy is `python tools/build.py --deploy` and raises v0.16.N; v0.x is a pushed release, v0.16.x a local change round. Tell me each number and what to look for.
- **Main line (all reviewed):**
  - the flow-first plan's Tasks 1-7;
  - POKEY out loops (F14; plan `2026-12-12-pokey-out-first.md`);
  - P_FRAME at any CPU speed;
  - D1, over-voltage first (v0.16.7). My ruling: no usable RAM plus one bad chip raises MANY FAULTS.
- **Next, first: the cartridge has only 2 free banks (126-127).** D2-D4's part words ("random", "timer", "one"...) won't fit. Plan how to pack the word banks (or merge or drop words) before D2. Then D2, D3, D4 (plan `docs/superpowers/plans/2026-12-12-specific-diagnoses.md`).
- **Then:** the flow-first plan's Tasks 8-22. 8-9 cure the 14 known gaps, among them the SELECT-reads-pressed restart that hides `overvolt.flt` on the 400/800 and 130XE settings. 11's rest; 12, words on the speaker; 13-22.
- **Also queued:**
  - test 1's self-check over the six plain banks (re-time 14 checks);
  - the deferred minors in the ledgers.
- **Co-sim** (the Pico version of the diag is IN ADDITION to the Atarimax one):
  - Tasks 1-7 are done and reviewed.
  - **Next: the plan's final whole-branch review** over both repos (the diag worktree `C:/Users/you/atari-diag-cosim`, branch `cosim`; the fork worktree `C:/Users/you/source/A8PicoCart-cosim`, branch `cosim-replay`), with the deferred minors in its ledger. Three are flagged for the final review: pollchange's width, judge()'s bank-3 gate, PicoLink's leaked pipe end.
  - **Then merge `cosim` into `rom-id`** (Mike: "merge after next session"). Both changed `tools/sim.py`: a deliberate merge, then the bench.
  - **The fork** is under the A8PicoCart session's feature freeze: nothing goes to bigcart-all or main until that session says its release is out. Its Fu 9000 is getting tighter 800XL timings, so the reference UF2 (v0.2.23, ruling R10) may move after the release.
  - **Before any push:** `tools/ghdl/*.vhd` carry Mark Watson's non-commercial licence (noted in LICENSE and README on the cosim branch).
- **Process:** subagent-driven (`superpowers:subagent-driven-development`): an implementer, then a Fable reviewer per task; fix rounds resume the implementer; every finding and ruling goes in the ledger.

My rules (all in memory):
- **Suites run on the bench, never all on this notebook** (it runs out of memory): `python tools/bench.py --build --nodeploy` builds on the bench's hub and runs every suite across the bench's machines, about 5 minutes. Single checks while working may run here. After Task 9, `bench.py --build` (no `--nodeploy`) deploys.
- **The bench is shared** with the A8PicoCart repo's bench (its tests/bench.py, started from this same notebook) on the same three machines. Both write `~/.atari-bench/runs.log`: a START line when a run starts (with its ETA) and an END line when it ends. Each waits while the other's run is open: a START with no END, not stale (stale once now > eta + (eta - start)). The ETA is the length of the last run of that repo and suite that ran through (a numeric rc). Here it's tools/bench.py (55ee756, 887896a); DEVELOPMENT.md's bench section has it.
  - Run the suites on the bench ONLY through tools/bench.py: it logs. A direct allsuites.py run with the hosts file isn't logged and collides with a cart run. Single checks on this notebook are fine.
  - Ctrl-C while following writes no END (the run goes on on the hub): finish it with `python tools/bench.py --attach`, which writes the END.
  - Test anything about the log with ATARI_BENCH_RUNLOG pointing at a temporary file, never the real log. Never edit or delete its lines.
  - A collision doesn't change results (both simulators count cycles), but it multiplies both runs' wall time, and the cart's Altirra cases on bench1 run at the Atari's real speed and time out under load.
  - Leave the cart's folders on the bench machines alone: atari-bench/cart, cart-dev, node, and on bench1 also Altirra-4.40 and a8pc-roms.
- **Models:** Fable for reviewers and the tough tasks; Opus for routine implementers; Haiku only for suite runs. Tell me where we stand on usage.
- **Deploy before testing:** each change round as the next v0.16.N (`build.py --deploy`); a review may follow the deploy when Mike is waiting, and its fix goes out as the next number.
- **Hardware:** never suggest pulling or swapping chips.
- **Docs:** keep every doc and citation current; MiSTer material only in DEVELOPMENT.md.
- **Commits:** stage only your own files by name (the build deletes the tracked `-v0.15` release files from the working tree: never commit that). No push until I test and say push.
- **Save results durably** in `.superpowers/results/`, README updated.
