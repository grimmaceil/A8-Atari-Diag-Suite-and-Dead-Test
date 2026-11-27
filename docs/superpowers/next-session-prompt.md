# Start prompt for the next session

Paste this into a new Claude Code session opened in `C:\Users\grimm\atari-diag-cassettes`.

---

Continue the Atari diag project on branch `rom-id` (local only; never push unless I say push).

Read first, in this order:
1. Your memory index, then the `next-session` memory (the handoff, 2026-11-27).
2. `docs/ROADMAP.md`: what's built, what's in flight, what's next.
3. The tail of `.superpowers/sdd/2026-11-24-rom-id/progress.md` (the ledger). Check that the last tasks (packed 15.7 kHz click-free words, and the dead-test pass held 15 s in all, commit f433798) finished and were reviewed. If anything is open, finish it the same way: Fable implementer, Fable review, fix loop.
4. `docs/superpowers/specs/2026-11-26-deadtest-tree-design.md`, the diagnostic-tree design, including its "Implementation phases" and "Questions for Mike".

Then:
- Ask me only what the design still leaves to me.
- Write the plan for the diagnostic-tree build (superpowers:writing-plans) from that design.
- Execute it subagent-driven. Use Fable for design, coding, reviews and fix rounds, and a cheaper model only for agents that just run simulations.
- My rules:
  - Deploy every new image to _diag before testing it; I test on my real 800 and 800XL in parallel.
  - Run all the suites at once (`tools/allsuites.py`).
  - Never suggest chip swapping.
  - Keep every doc and citation current.
- When the tree build is done, run the held final whole-branch review (`.superpowers/sdd/final-review-triage.md` lists what it must triage), then ask me how to finish the branch.
