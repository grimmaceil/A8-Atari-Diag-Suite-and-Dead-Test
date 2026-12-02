# Start prompt for the next session

Paste this into a new Claude Code session opened in `C:\Users\you\atari-diag-cassettes`.

---

Continue the Atari diag project on branch `rom-id` (local only; never push unless I say push). I have hardware test results to give you.

Read first, in this order:
1. **Memory:** the index, then the `next-session` memory.
2. **`.superpowers/results/README.md`:** every saved test result. **Compare my results with these files; don't re-run the simulator to find out what I should have seen.** My items (M1-M14, R1-R2, L1-L12) map to saved reference runs in `.superpowers/results/2026-12-01-reference-runs/INDEX.md`.
3. **`docs/ROADMAP.md`**, the section "Next: Mike's MiSTer fault run": D3 built, the signals so far, the listening list, and my D3 check list.
4. **The plan's ledger,** `.superpowers/sdd/2026-11-30-d3-fixes-and-signals/progress.md`, from its end ("Resume here" and the last Task lines; rulings R41-R85). Trust it and `git log` over memory.

Then:
- **Take my results item by item** against the saved runs. A difference is a finding: say whether it is the code, the simulator's model or the MiSTer core, then fix it as a fix round of the task that built it.
- **My listening answers (L1-L5, L11, L12)** go in the ledger before Task 17 starts. A sound I want back is a `--signal NAME=v16` or a fix round of Task 15 or 16a.
- **Then Tasks 17-20** of `docs/superpowers/plans/2026-11-30-d3-fixes-and-signals.md` (the part colours, `PASS`, the words on the speaker, the final review), subagent-driven as the ledger shows (the `sdd-task` workflow script is named in its Execution log). Task 7 (FX10) only after my look at the test script's step 14.

My rules (all in memory):
- **Models:** Fable for reviewers and the tough tasks; Opus for routine implementers; Haiku only for suite runs. My Fable limit is hit until Dec 6, 5 pm: Opus until then.
- **Deploy before testing.** Every build deploys to `_diag` on the NAS share; test `diag-cart-8mbit-v0.16.car`, not the old 1 Mbit `diag-cart-v0.16.car` there.
- **Suites:** all at once (`tools/allsuites.py`); `disktest` alone.
- **Hardware:** never suggest pulling or swapping chips.
- **Docs:** keep every doc and citation current; MiSTer material only in DEVELOPMENT.md.
- **Commits:** local only; stage only your own files by name (the build deletes the tracked `-v0.15` release files from the working tree: never commit that).
- **Save results durably:** new test results go in `.superpowers/results/`, with its README updated, so nothing is run twice.
