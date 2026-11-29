# Start prompt for the next session

Paste this into a new Claude Code session opened in `C:\Users\you\atari-diag-cassettes`.

---

Continue the Atari diag project on branch `rom-id` (local only; never push unless I say push).

Read first, in this order:
1. **Memory.** Your memory index, then the `next-session` memory: the handoff from 2026-11-28.
2. **`docs/ROADMAP.md`**, the section "Now: Phase 0 of the dead test, more". It has the state of each task, the final review's fix wave, my decisions, and the fault-core side project.
3. **The two SDD ledgers,** each from its "Resume here" note at the end. Trust them and `git log` over memory.
   - Phase 0: `.superpowers/sdd/2026-11-27-deadtest-more-phase0/progress.md`.
   - The fault core: `C:\Users\you\mister-atari800-faults\.superpowers\sdd\2026-11-29-faults-partB\progress.md` (Part B; the first plan's ledger is `2026-11-27-atari800-faults` beside it).

Then:
- **First, my MiSTer fault run (2026-11-30):** read `.superpowers/sdd/2026-11-30-mister-findings/REPORT.md` and `questions-for-mike.md`, and the draft design `docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`. Bring me the questions I haven't answered and the design to approve. Then write the fix plan (D3, plus the signal redesign) and run it, one code writer at a time.
- **Phase 0, in `atari-diag-cassettes`:** phase 0 is built: every task (1, 8, 2, 3, 4, 4b, 5, 5b, 6, 7) is done and reviewed, the final whole-branch review is done, and its fix wave is in (`final-fix-report.md` in the ledger's folder). Next is the final review's close: the scoped re-review of the fix wave if the ledger shows it open, and my hardware check (the roadmap's list). Then the gap roadmap's plans D2 and D3 (`docs/superpowers/plans/2026-11-29-gap-roadmap.md`), and the tree's phase 1 plan (D4; the simulator's PIA start state is its first step, ruling R36). Work subagent-driven, as the ledger shows.
- **The fault core, in `C:\Users\you\mister-atari800-faults`:** it builds on Quartus 25.1 (no 17.0.2 reinstall). The first plan and Part B's Tasks 1-8 are done; `Atari800_Faults_20261128b.rbf` is on my MiSTer with its test files. Open: Part B's Task 9, my hardware steps (`TEST-SCRIPT.txt` in `_faultcore`).

My rules (all in memory):
- **Models:** Opus by default for implementers and reviewers; Fable sparingly, for the hardest work only ("don't over use fable", 2026-11-30); Haiku only for agents that just run suites.
- **Deploy before testing.** Every build deploys to `_diag`; I test on my real 800 and 800XL (disks via SIO2PC), and the MiSTer.
- **Suites:** run all at once (`tools/allsuites.py`). `disktest` runs alone.
- **Hardware:** never suggest pulling or swapping chips.
- **Docs:** keep every doc and citation current.
- **Commits:** local only. Restore the release files (`git checkout -- carts cassettes disks disk-set`) before committing.
- **Concurrency:** never commit a file an implementer may be editing; stage only your own files.
