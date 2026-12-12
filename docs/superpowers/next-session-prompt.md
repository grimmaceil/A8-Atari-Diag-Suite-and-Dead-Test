# Start prompt for the next session

Paste this into a new Claude Code session opened in this repo's folder.

---

Continue the Atari diag cartridge work on branch `rom-id` (no push until I have tested and say push; then only software and a description of the workflow: never details of my machines or my setup's own scripts). That work is the goal of this session.

Read first, in this order:
1. **Memory:** the index, then the `next-session` memory, then `bench-hub`.
2. **The flow-first ledger,** `.superpowers/sdd/2026-12-01-flow-first/progress.md`, from its end ("Resume here (2026-12-11)"; rulings F1-F13). Trust it and `git log` over memory.
3. **The plan,** `docs/superpowers/plans/2026-12-01-flow-first.md` (22 tasks; it runs before the D3 plan's Tasks 17-20). Why it exists: R86, a fault is never a dead end: after any fault every test that doesn't need the bad part runs and shows its result, and the run goes on to the suite.
4. **`.superpowers/results/README.md`:** every saved result. Compare my reports with these; don't re-run to find what I should see.

Then:
- **Task 6's fix round first** (c254f76; its review is done: 4 important, `.superpowers/sdd/2026-12-01-flow-first/task-6-review.md`; I1 needs a coordinator ruling), its scoped re-review, then Task 7.
- **Then Tasks 7-22**, subagent-driven with the `sdd-task` workflow script (its path is in the D3 ledger's Execution log). Nothing deploys until Task 9 empties `KNOWN_GAPS` in `tools/deadtest.py` (F13); `_diag` holds Task 4's build (a3dc120c) until then.
- Tell me when each new version lands on `_diag` and what to look for.

My rules (all in memory):
- **Suites run on the bench, never all on this notebook** (it runs out of memory): `python tools/bench.py --build --nodeploy` builds on the bench's hub and runs every suite across the bench's machines, about 5 minutes. Single checks while working may run here. After Task 9, `bench.py --build` (no `--nodeploy`) deploys.
- **The bench is shared** with the A8PicoCart repo's bench (its tests/bench.py, started from this same notebook) on the same three machines. Both write `~/.atari-bench/runs.log`: a START line when a run starts (with its ETA) and an END line when it ends. Each waits while the other's run is open: a START with no END, not stale (stale once now > eta + (eta - start)). The ETA is the length of the last run of that repo and suite that ran through (a numeric rc). Here it's tools/bench.py (55ee756, 887896a); DEVELOPMENT.md's bench section has it.
  - Run the suites on the bench ONLY through tools/bench.py: it logs. A direct allsuites.py run with the hosts file isn't logged and collides with a cart run. Single checks on this notebook are fine.
  - Ctrl-C while following writes no END (the run goes on on the hub): finish it with `python tools/bench.py --attach`, which writes the END.
  - Test anything about the log with ATARI_BENCH_RUNLOG pointing at a temporary file, never the real log. Never edit or delete its lines.
  - A collision doesn't change results (both simulators count cycles), but it multiplies both runs' wall time, and the cart's Altirra cases on bench1 run at the Atari's real speed and time out under load.
  - Leave the cart's folders on the bench machines alone: atari-bench/cart, cart-dev, node, and on bench1 also Altirra-4.40 and a8pc-roms.
- **Models:** Fable for reviewers and the tough tasks; Opus for routine implementers; Haiku only for suite runs. Tell me where we stand on usage.
- **Deploy before testing** (except under F13's hold).
- **Hardware:** never suggest pulling or swapping chips.
- **Docs:** keep every doc and citation current; MiSTer material only in DEVELOPMENT.md.
- **Commits:** stage only your own files by name (the build deletes the tracked `-v0.15` release files from the working tree: never commit that). No push until I test and say push.
- **Save results durably** in `.superpowers/results/`, README updated.
