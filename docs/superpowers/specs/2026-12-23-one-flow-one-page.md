# One flow, one page (2026-12-23): a plan, nothing built

Mike, 2026-12-23: "Replan the flow and be logical. The idea is the most clear diagnostic info, not a confusing
inconsistent maze." "Run what you can with the faults that are detected in a smart order." "Every damn page looks
different, make it more consistent."

It replaces the flow of the earlier specs and plans where they differ. Detection stays: the probes and the RAM and ROM
reads work. The order, the pages and the words change. **Approved by Mike with three changes, 2026-12-24** (they
outrank anything below that says otherwise):

1. "It doesn't necessarily need to be one flow as the broken pieces may cause issue but it should at least look the same,
   so use the same code if you need multiple no ram paths! The no ram code is fine to check everything except crc32."
   So: a second path only where a broken part forces it; every path has the same look and runs the same code. The no-RAM
   code does every check; CRC32 alone needs RAM.
2. "Any fault triggers the speaking of all tests on the tv and console, once each pass or fail. Skip if everything passes
   and say 'dead test pass' as it does." So: with any fault every row is spoken once, pass or fail, on the TV's sound and
   on the console speaker; with none, "dead test pass" alone.
3. The fault core gets a second Chip line with the same options (the core's repo, task C2).

## Mike's rules after v0.16.30 (2026-12-24): they outrank everything else here

"Make every chip and feature have a position pass or fail and stop moving shit around on every screen, make one consistent
layout"; "hilght pass items in green and failed in red"; "It does not need to say bad chips on any test screens, just dead
test and menu".

1. **One board, 24 lines, on every screen.** A part has one line, the same on the dead test, the menu and its own test's
   screen, on every machine, good or bad:

   | Line | What | Line | What |
   |---|---|---|---|
   | 0 | title, machine | 12 | GTIA |
   | 1 | verdict | 13 | POKEY |
   | 2 | PIA | 14 | BANK 4 (and the 130XE's banks) |
   | 3 | ZERO PAGE | 15 | BASIC (the XEGS's game) |
   | 4 | STACK | 16 | KEYBOARD |
   | 5-7 | BANK 1, 2, 3 | 17 | CONSOLE |
   | 8-10 | OS $D800, $E000, $F000; or OS, SELF-TEST, blank | 18 | JOYSTICKS |
   | 11 | ANTIC | 19 | PADDLES |
   | 22-23 | keys | 20, 21 | SOUND, PICTURE |

   The dead test shows lines 2-13. The menu shows them all, so several faults are several red lines. A test's screen
   shows only its own lines, where they always are; what it draws besides (the keyboard, the colours) goes in the lines
   that are free.
2. **Colour:** OK green, BAD red, the whole line; not run yet, NONE and CAN'T TEST neither.
3. **A chip's fault is named on the dead test and the menu only.** A test's screen says its own result. What it can't do
   without a bad chip reads CAN'T TEST, with no chip named there; the menu's red line says why.
4. **RAM is spoken in the fault round,** pass or fail, like every other row.
5. **Test 1 reads the ROMs whatever the PIA does.** A match is OK. The PIA only switches an XL/XE's ROMs in and out; it has
   nothing to do with a CRC32, nor with a 400/800's ROMs at all.
6. **His next cartridge** has the dead test, the menu, the RAM test and test 1 on this board. No patches to the old screens.

7. **Red is for faults only,** on every screen: "Red is also a bad color to use for ram test and should only be used for
   faults". A test at work (its border, its bars) never uses red or anything near it.
8. **Less code.** "Consistency should reduce code because you're not doing the same thing different ways." One drawing
   routine and one table for every screen; the extra messages go, with their code. Each task reports its lines and
   bytes, before and after.

9. **One working colour,** dark blue ($84), for every border while a test runs or waits (Mike: "yes just reserve red for
   errors"). It replaces the colour for each part.
10. **The CRC32 needs good RAM, nothing else.** With a RAM bank really bad, the CRC32 lines read CAN'T TEST, and so do BASIC
   and the XEGS's game, which only test 1 reads. The OS and SELF-TEST lines keep the dead test's result: it read them with
   no RAM. A bad PIA is no reason to skip a ROM that can be read.

## The flow, for every machine and every fault

1. **Detect.** Probe the PIA, POKEY, ANTIC and GTIA.
2. **Run** every row of the table below, top to bottom. A row is skipped only if a part it needs is bad.
3. **Show** the page: the same rows, in the same places, in the same order.
4. **Say:** all good, "dead test pass". Any fault: its code, then every row once in the page's order, pass or fail, on the
   TV and on the console speaker (Mike's change 2).
5. **Again**, until SPACE, START or a stick's right goes on (bank 1 good), as in v0.16.29.

| Row | Needs | Why it is at this place |
|---|---|---|
| PIA | - | the one part that can spoil others: on an XL/XE it switches ROM and RAM in and out |
| ZERO PAGE, STACK, BANK 1, 2, 3 | - | the tests after it need RAM |
| OS (400/800: $D800, $E000, $F000) | - | read it and compare with every known OS; a match is good whatever the PIA does |
| SELF-TEST (XL/XE) | PIA | |
| ANTIC | - | |
| GTIA | ANTIC | |
| POKEY | - | |
| *The suite, the same list going on:* | | |
| BANK 4 (under the OS), the 130XE's banks | PIA | |
| BASIC, the XEGS's game | PIA | |
| KEYBOARD | POKEY | |
| CONSOLE KEYS | GTIA | |
| STICKS / FIRE | PIA / GTIA | one bad: the other is still tested |
| PADDLES / their buttons | POKEY / PIA | the same |
| SOUND / the console speaker | POKEY / GTIA | the same |
| PICTURE | ANTIC, GTIA | |

**Where results are kept: in RAM that passed, never in the PIA.** Bank 1 is tested first with nothing stored
(`stageb.asm`'s `sbns` does it now), then bank 2, then bank 3, until one passes; that bank holds everything after.
With no good RAM nothing can hold a page's results, so each row is tested, shown in its own place and said, then the next.

**Blame.** A fault that a bad part above can cause isn't blamed on the row: with the PIA bad on an XL/XE, a bank 2 bad
only where the self-test ROM or the 130XE's banks can appear, or an OS that matches nothing, is `CAN'T TEST: PIA BAD`.

## The page, one for the dead test, the suite, the menu's results and the serial log

```
DEAD TEST V0.16.xx               800XL
FAULT: PIA

PIA        BAD: NOT THERE
ZERO PAGE  OK
STACK      OK
BANK 1     OK
BANK 2     OK
BANK 3     OK
OS         OK   REV 2
SELF-TEST  CAN'T TEST: PIA BAD
ANTIC      OK
GTIA       OK
POKEY      OK

SPACE/START/>=GO ON
T/SELECT=TONES  F/OPTION=FLASH
```

- Title, then the verdict (`TESTING`, `PASS`, `FAULT: <the first>`), then the rows, then the keys in the last two rows.
- The part at column 0, its result at column 11. One font, one colour for each result, on every page.
- Four results, nowhere any other: `OK`; `BAD: <what>`; `NONE` (not fitted, no fault); `CAN'T TEST: <part> BAD`.
  They replace NOT PROVED, NOT CHECKED, NOT CHECKED (PIA), NOT TESTED, `--` and blank rows.
- A test's own screen (keyboard, sticks, sound ...) keeps the title, the verdict row and the keys rows in these places.
- The suite's RAM test shows RAM alone; bad chips are on the results page (Mike's RM-1).

## What went wrong before (don't do it again)

- **Every fault got a route of its own:** normal, PIA bad, no RAM, POKEY out, ANTIC out; each with its own screens, order,
  words, timing and keys, and second copies of banks (`NOPIABK`, `SPKNPBK`).
- **The PIA was the notebook** for the RAM results and the words' place, so a bad PIA stopped tests that never use it.
- **A round contradicts itself:** with the PIA bad the page says `OS NOT CHECKED`, then the lines after it read the OS
  part by part and can pass it.
- **Each report of Mike's was answered with one more branch and one more ruling;** nothing old was taken out. On
  2026-12-23: 23 silent or garbled cases behind 15 gates (`alwaystalk-inventory.md`), a guide of 3,460 lines.

So: when a case doesn't fit, change the table or take a path out. Never add a route for one fault.

## Build it

1. Mike says yes to the table and the page. (Yes, 2026-12-24, with the three changes at the top.)
2. Settle by measuring: the RAM test's time with two passes (bank 1 alone, then all); whether the words can keep their
   place with no RAM and the PIA bad.
3. Draw the one page, from RAM and from ROM (no RAM). Then the flow through it, then the suite's pages.
4. Take out what it replaces: `NOPIABK`, `SPKNPBK`, the lines after a round with good RAM, the PIA as a store, the
   old words. The guide's dead test chapter becomes the table, the page and the codes.
5. Checks: each row's part bad alone, on a 400/800 and an XL/XE, with RAM and without: the page and the words follow the
   table. Then Mike's machines.

## The tree on 2026-12-23, evening

- `rom-id` at fe1e394 (v0.16.29, deployed) with **uncommitted work of task AT1** (`src/deadtest`, `tools/deadtest.py`,
  docs). Another session was working there. Don't discard it: ask Mike whether it is finished or dropped, as this plan
  replaces most of what AT1 and AT2 patch.
- Worktree `atari-diag-ramresults`, branch `ram-results`: task RM (bad chips off the RAM test). It fits this plan.
- Nothing is pushed: no push until Mike has tested and says so.
