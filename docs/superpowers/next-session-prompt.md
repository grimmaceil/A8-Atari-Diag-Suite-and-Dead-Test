# Start prompt for the next session

Paste this into a new Claude Code session opened in `C:\Users\you\atari-diag-cassettes`.

---

Continue the Atari diag project on branch `rom-id` (local only; never push unless I say push).

Read first, in this order:
1. **Memory.** Your memory index, then the `next-session` memory: the handoff from 2026-11-28.
2. **`docs/ROADMAP.md`**, the section "Now: Phase 0 of the dead test, more". It has the state of each task, my decisions, and the fault-core side project.
3. **The two SDD ledgers,** each from its "Resume here" note at the end. Trust them and `git log` over memory.
   - Phase 0: `.superpowers/sdd/2026-11-27-deadtest-more-phase0/progress.md`.
   - The fault core: `C:\Users\you\mister-atari800-faults\.superpowers\sdd\2026-11-27-atari800-faults\progress.md`.

Then:
- **Phase 0, in `atari-diag-cassettes`:** Task 5 is done (test 1's double read and the skip; not yet on my hardware). Next is 5b (with the carries in the ledger's "Resume here"), then 6 (the serial console at 9600) and 7 (all suites, the deploy, my hardware check). Work subagent-driven, as the ledger shows.
- **The fault core, in `C:\Users\you\mister-atari800-faults`:** Tasks 0-6 are done. Next is the Quartus 17.0.2 update reinstall (COMODO took `quartus_map.exe`; I sign in to Altera and click the licence), then Task 7 (builds compared with the baseline) and Task 8 (my hardware steps on the MiSTer). Check that `quartus_map.exe` runs before any build.
- **After Phase 0:** write the next plan (the tree design's phase 1) with superpowers:writing-plans.

My rules (all in memory):
- **Models:** Opus implementers and reviewers by default; Fable as needed (final and hard reviews, design, research; my word 2026-11-29); Haiku only for agents that just run suites.
- **Deploy before testing.** Every build deploys to `_diag`; I test on my real 800 and 800XL (disks via SIO2PC), and the MiSTer.
- **Suites:** run all at once (`tools/allsuites.py`). `disktest` runs alone.
- **Hardware:** never suggest pulling or swapping chips.
- **Docs:** keep every doc and citation current.
- **Commits:** local only. Restore the release files (`git checkout -- carts cassettes disks disk-set`) before committing.
- **Concurrency:** never commit a file an implementer may be editing; stage only your own files.
