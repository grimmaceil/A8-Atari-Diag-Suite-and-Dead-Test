# Start prompt for the next session

Paste this into a new Claude Code session opened in this repo's folder.

---

Continue the Atari diag cartridge on branch `rom-id`: tests 2 to 6 on the board.

Read first:
1. **Memory:** the index, then what it says to read first.
2. **The rules:** `docs/superpowers/specs/2026-12-23-one-flow-one-page.md`, "Mike's rules after v0.16.30".
3. **The pictures:** `docs/superpowers/specs/2026-12-24-board-pictures.md`, 26 to 37 for tests 2 to 7.
4. **The ledger,** from its end: `.superpowers/sdd/2026-12-24-one-page/progress.md`, and `suite-board.md` beside it (tasks S7 to S9). On disk only, not in git.

Where things stand (2026-12-27):
- **On the board:** the dead test, the menu, the RAM test and test 1. I tested them as v0.16.33 on the MiSTer, set as a 400/800 and as an XL/XE: passed.
- **v0.16.34** has the fixes for what I found: the long RAM test's arrow, the menu's arrows for MOVE, MOVE reaching `9=LONG RAM TEST`, the text's colours after the MiSTer core's pause key. I haven't tested it yet. My results come first; fix what I report.
- **Still on their old screens:** tests 2 to 7, the tapes and the disks.

Next, in this order:
1. **S7, tests 2 to 6.** With it: `sim.py`'s low RAM look skips $0380-$03BF and $03C4-$03C5 also for images with no board; narrow it.
2. **S8, test 7.** Text and rows only: its colours are mine to judge.
3. **S9, the tapes and disks.** With it: the 32K tape's garbage from about 11.6 to 16 s while it loads; a tape or disk that stops at the first gap in the RAM and says PASS.

My rules:
- One path, the simplest. Never a route, a page or a word for one fault.
- Tight code, dense comments.
- Suites run on the bench, through `tools/bench.py` only, one run at a time; single checks may run here. Rerun only what failed.
- Each round for me to test is the next v0.16.N, by `build.py --deploy`. Tell me the number and what to look for.
- An implementer, then a reviewer, for each task; findings and rulings go in the ledger.
- Docs change with the code. Stage files by name: a build removes the tracked `-v0.15` release files from the tree; never commit that.
- No push until I have tested and say push. No machine names, addresses or local paths in tracked files.
- Never ask me to pull or swap a chip.
