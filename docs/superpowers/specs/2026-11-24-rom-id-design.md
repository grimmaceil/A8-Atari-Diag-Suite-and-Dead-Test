# ROM identification with no RAM: design

Design, 2026-11-24. The restart after 0.16 (abandoned; branch `attempt-0.16`),
from Mike's scope `Atari_ROM_Identification_Project_Scope.md` (v2.0, in his
Downloads) and his answers since. Built on v0.15 (tag `v0.15`, b63a30f).

## Intent

When a machine has no working RAM at all, v0.15's dead test can still read
the OS ROM, but all it says is "known", "unknown" or "not there" for each
chip, from a CRC-8 taken in an odd byte order, with no names. Mike wants the
dead test to say, with no RAM and no stack, **which ROM is in each place,
whether it is a genuine Atari production chip, and if not, what it is or
what is wrong with it**, shown and spoken region by region.

Mike's rules:

- **PASS = a genuine Atari production chip set.** Any other chip is "failed
  or unknown".
- If a chip is not an Atari match, try the **top 16 replacement chips** and
  name it (still not a pass).
- No RAM, no zero page, no stack. Long, repeating, straight-line code is
  expected; the cartridge's banks are free to use.
- **RAM pass → on to the diag tests** (as v0.15; with enough good RAM the
  ROMs are checked there by CRC32). **RAM fail → the CRC-8 ROM check, and
  always halt on it** (Mike: "the diag cannot run without ram").
- The CRC32 checks that run with RAM (the dead test's stage A, the suite's
  test 1) use **the same ROM list**.
- BASIC is not part of this step. Prototypes are never in the list.

## The flow

```
power on -> stage B: the RAM test with no RAM (as v0.15)
  RAM pass (bank 1, zero page, stack good)
       -> stage A (CRC32, the updated list) -> the diag tests     (as v0.15)
  some RAM, but not enough for the diag (e.g. bank 1 bad, bank 2 good)
       -> stage A in the good page (CRC32 ROM check, as v0.15)
       -> HALT on its results (v0.15 handed over here: no more)
  no RAM anywhere
       -> the fault round: RAM results shown, beeped, spoken (as v0.15)
       -> the NEW CRC-8 ROM check, one region at a time, then ANTIC,
          GTIA, POKEY and the PIA, each shown and spoken, round and
          round: HALT, no key goes on (replaces rphase and v0.15's
          "OTHER CHIPS NEED RAM")
```

The new check takes the place of v0.15's chip phase (`rphase` and its
`C8PAGES`/`C8RES` in `show.asm`, the tables in `romcrc8.asm`). It is
started the same way (the fault round's pause, when DDRA, DDRB and S all
show a fault) and never hands over: the diag tests can't run without RAM,
so v0.15's START/fire hand-over from this state goes.

**Going on.** The RAM result stays in DDRA, DDRB, S and PACTL/PBCTL bit 0
the whole time (v0.15), so the decision needs no new storage: the
hand-over happens only when bank 1, zero page and the stack passed.
Where the RAM-pass path waits to go on (a chip fault: v0.15's 30 s), **any
key** goes on (Mike): a keyboard key, START, SELECT, OPTION or a joystick
button. A key held from before doesn't count until released (as v0.15's
START-released bit), so a stuck key can't skip a result. The timings stay
v0.15's (3 s on a pass, 30 s on a chip fault, a RAM fault halts).

## Goals

1. Each region gets one of these results:

   | Result | Meaning |
   |---|---|
   | **PASS** + the rev | an Atari production ROM, and the rest of the chip (or set) agrees |
   | **the name** + NOT ATARI | one of the replacement chips in the list (not a pass) |
   | **SWAP** + which chip | (400/800) the chip that belongs in another socket |
   | **BAD BIT n** | a data bit that never changes in the region (stuck) |
| **UNSTABLE** | a byte read twice in a row gave two values |
   | **UNKNOWN** | reads the same every time but matches nothing in the list |
   | **NOT THERE** | the floating bus (no chip), as v0.15 |

2. A damaged Atari chip must never show PASS or a replacement's name. The
   odds of a fault passing anyway (computed from the real ROMs):

   | Fault | 400/800 | XL/XE |
   |---|---|---|
   | in one region (a few bad cells) | 1 in 65,536 (two CRCs) | 1 in 65,536 |
   | the whole chip (dead, a stuck line, the wrong chip) | 1 in 65,536 | far below 1 in a million |

3. One ROM list drives everything: the CRC-8 tables, the CRC32 table
   (`romtab.asm`), the names on screen and the spoken words.

## Non-goals

- BASIC (later). `tab_bas` stays as it is.
- The 128K cartridge and the standalone 8K: no room. The 128K keeps v0.15's
  chip phase as it is; the standalone has none (as now). (Since
  2026-11-26 the 128K is no longer built, and that chip phase went with
  it: the cartridge is 8 Mbit only.)
- The XL/XE self-test ROM ($D000-$D7FF) in the no-RAM check: reading it
  needs PORTB bit 7 low, which needs DDRB as an output, and DDRB holds a RAM
  result. Stage A still reads it with RAM, as now.
- A stored 4-bit result word (the scope's bits 0-3): S holds a RAM result in
  this path, so each region's line carries its own pass/swap result instead
  (Mike: "display each region"). See "Calls".

## Anti-goals

- Any instruction that touches RAM, zero page or the stack in the new code
  (no JSR/RTS/PHA/PLA/PHP/PLP/RTI, no zero-page or RAM operand).
- Changing what v0.15 does when RAM works, or its screens, beeps, speech,
  banking and hand-over, beyond the updated list and the going-on rules
  above (no hand-over without enough RAM; any key where it waits).
- Byte-shaving tested code (Mike's standing rule).

## Constraints

- **Storage in this path:** S = bank 3's RAM result, DDRA = bank 1's,
  DDRB = bank 2's, PACTL/PBCTL bit 0 = zero page/stack bad, PACTL bit 1 =
  START released (all from v0.15, kept). Free: A, X, Y, the program counter
  (which code is running), and the V and D flags inside the new code only
  (the frame kernel or the word player may use BIT or ADC: the builder
  checks before carrying anything in them across those).
- **The frame kernel** uses A and X; Y carries the state between frames
  (v0.15). **The word player** uses Y for its node chain.
- **Space:** 8 Mbit MaxFlash, 128 banks of 8K; banks 0-31 used today
  (suite 0-4, dead test 5-9, words 10-31); **32-127 are free (96)**. Every
  bank keeps the tail (power-on jump, sum, switch, CRC32) and, if the screen
  is on while it runs, the font at $BC00.
- NMIs off, IRQs off (as v0.15).

## The ROM list

A new list in the repo (one line per ROM, by CRC32: its class, its display
name, its spoken words), read by the build tools, with the bytes taken from
`//TRUENAS/Media/games/ATARI800/_sysroms` by the CRC32 in each file's name
(as `carttest.py` does). Every CRC32 below is in `_sysroms` and checked.

**Atari production (PASS):**

| Machine | ROMs |
|---|---|
| 400/800 (FP $D800 + $E000 + $F000 chips) | rev A NTSC C1B3BB02, rev A PAL 72B3FED4, rev B NTSC 0E86D61D, rev B PAL 0C913DFC |
| XL/XE (one 16K chip) | rev 1 643BCC98, rev 2 1F9CD270, rev 3 29F133F7, rev 4 1EAF4002, 1200XL rev 10 C5C11546, rev 11 1A1D7B1B, Arabic rev 59 45F47988, rev 59A F0A236D3 |

**Replacements (named, NOT ATARI):**

| Machine | ROMs |
|---|---|
| 400/800 | Newell FastChip D54388A0 (FP), Newell OSN 6.01 6B787243, AltirraOS 3.44 306064D2 |
| XL/XE (the top 16) | Omnimon XL BFA09B66, Ramrod XL 64B77137, Omniview XE 5 E4BF5B98, QMEG-OS 3.2 8CD48719, QMEG-OS 4.3 BE2242DA, APE Warp+ OS 820C9819, Hias high-speed rev 2 BBBCD15C, ARGS OS 3.0 5B1EADF3, Speeder+ 1.33N A991769B, Ultra Speed OS 5CBDC47B, High Chip XL 41BB4047, Bibomon A01830AD, XL Fix 138EEE5E, Oldrunner 10ABFD80, MyIDE 4.3e 2E2C0630, AltirraOS 3.44 2EEE705F |

Everything else in `_sysroms` (the other 32-in-1 banks, the OS-B NTSC fix,
Rev 5 and the 1450XLD prototypes, ...) is a test case that must come out
UNKNOWN.

**The CRC32 side** (`src/common/romtab.asm`, made from the list instead of
by hand): the prototypes come out (0D477AA1, D425A9CF, 0E000B99: Mike, "skip
prototypes"), rev B PAL goes in, "59 (3B?)" becomes "59" (rev 3B is the
revision byte $3B = 59), and the replacements go in with their names. Test 1
and stage A treat a replacement as they treat an unknown chip (not a pass),
but show its name. The 1200XL halves tables stay.

## The regions

| Machine | Regions (each its own CRC) |
|---|---|
| 400/800 | $D800-$DFFF (FP chip), $E000-$EFFF, $F000-$FFFF: three chips |
| XL/XE | $C000-$CFFF, $D800-$DFFF, $E000-$EFFF, $F000-$FFFF: one chip |

The machine is told as v0.15 does (`rp_m`: RAM at $C000, or page $C0
floating = a 400/800).

## The reads

Every read is in normal byte order (as the ROM file), so the tables are
plain CRCs of the files' bytes.

1. **CRC-8/SMBUS** (poly $07, init $00, check $F4): `crc = table[crc EOR
   byte]`.
2. **A second CRC-8** with another polynomial (each of $1D, $2F, $9B, $31
   gives no collisions in the list; the builder picks one and the build
   re-checks it). It confirms the match (1 in 256 becomes 1 in 65,536),
   catches a chip that reads differently from one moment to the next, and
   separates the one 400/800 clash: rev B NTSC's $E000 chip and rev A PAL's
   $F000 chip both give $AC with the first CRC alone.
3. **OR and AND reads:** every bit of real code is both 0 and 1 somewhere
   in 2-4K, so the OR of a region must be $FF and the AND $00. Anything else
   is BAD BIT n (a stuck data line or a blank chip), whatever the CRCs say.
4. **The floating bus** gives its own CRC-8 (as v0.15's `C8FL_*`): NOT
   THERE.
5. **The double read:** each byte read twice in a row (`LDA addr,Y / CMP
   addr,Y / BNE`): two values = UNSTABLE (a failing chip or a bad contact).
   It runs first in each turn, when nothing has to be kept yet, so it is a
   small loop. (A floating data line reads the same twice; the CRCs and the
   OR/AND reads catch that.)

**Identifying:**

- **XL/XE:** CRC-8 of $C000 (parked in Y), then of $F000: the pair names
  the chip. Checked: the pair is different for all 24 chips in the list,
  Atari and replacements. Atari's entries come first. Then $D800 and $E000
  must match that chip, then the second CRC of all four regions. If any
  disagrees: a damaged chip (BAD BIT n if the OR/AND reads say so, else
  UNKNOWN), never another name: no replacement shares 3 of its 4 regions
  with an Atari ROM.
- **400/800:** each chip by its own CRCs (all different within each socket's
  list, and across sockets with both CRCs). **SWAP** when a chip matches the
  list of another socket. PASS needs the set to agree: the $E000 and $F000
  chips from the same production OS, and the production FP. Note: Atari's
  mask ROMs pick their own address, so swapped mask ROMs show up as NOT
  THERE or UNKNOWN, not SWAP; SWAP is for EPROM replacements.

Each turn of the loop reads everything it needs again (about 0.25 s per
turn: the ROM doesn't change, so nothing is stored between regions), then
shows its one region.

## The other chips with no RAM

v0.15 checks ANTIC, GTIA, POKEY and the PIA in stage A, keeping its
working values in the good RAM page (`chips.asm`); with no RAM it only says
"OTHER CHIPS NEED RAM". In the new loop every turn starts from nothing and
keeps what it needs in A, X and Y, so the same checks run with no RAM, as
turns after the ROM regions (stage A's, with RAM, stay as they are):

| Chip | Check (as `chips.asm`, in registers) |
|---|---|
| **ANTIC** | VCOUNT reaches 130 (NTSC) or 155 (PAL) and wraps, up to three tries |
| **GTIA** | its PAL flag agrees with ANTIC's frame; player 0 over a text row sets its playfield collision and HITCLR clears it; "--" when ANTIC is bad |
| **POKEY** | RANDOM gives more than one value in 16 reads; timer 1 runs out (IRQST polled, interrupts off) |
| **PIA** | DDRA and DDRB read back $55 and $AA: their RAM results go to X (DDRA) and Y (DDRB) first and are written back after; S keeps bank 3's; the result is carried by which code runs |

Writing DDRB is safe on an XL/XE: ORB is $FF (v0.15), so a bit turned to
an output keeps the OS ROM on and BASIC and the self-test off, as stage B
already relies on. The lines and words are v0.15's ("ANTIC OK", "POKEY
BAD", ...; the words antic, G T I A, pokey, P I A, pass, bad exist).

## Code shape (approach A)

- During a read: **A** = the CRC (or the OR/AND), **X** = the table index;
  **Y** holds what must be kept (the parked CRC, the chip found, the region
  and where to go next).
- A read during which nothing must be kept (the first read of a turn, the
  OR/AND reads) is a small loop, **Y** counting the bytes, one copy of the
  loop body per page (as `C8PAGES`, but in byte order).
- A read during which Y must keep a value is **unrolled byte by byte**:
  `EOR $hhll / TAX / LDA table,X` for every ROM byte (7 bytes of code per
  ROM byte), so no index register is needed.
- No JSR: a read shared by several paths ends by testing Y (or V) to pick
  where to go next. Which region and which result is on screen is carried in
  Y as v0.15 does, or by which copy of the show code runs.
- The scope's "stream the area, compute its CRC-8, compare with its table,
  then with the other areas' tables" is this, per region.

**Space:** not a constraint (Mike: "space is not an issue, stack and RAM
constraints are"). Estimate: about 45 banks for the reads (the unrolled
ones: XL ~24K of ROM bytes, 400/800 ~20K, at 7 bytes each, plus the loops
and tables), about 40 for new words, a few for the show code and the chip
checks: about 90 of the 96 free. It must fit the 1 MB cartridge (Mike: "we
have 1MB on the cart"); the build checks it.

Approved by Mike, 2026-11-24 ("Design is correct").

## Screen and speech

Row 9, one region at a time, about 1.5 s each, round and round (as v0.15's
chip phase; the lines come from `text.txt`). For example:

```
 OS $C000   REV 2           PASS
 OS $E000   REV B NTSC      PASS
 OS $E000   OMNIMON XL      NOT ATARI
 OS $F000   SWAP: E000 CHIP REV B
 OS $D800   BAD BIT 3
 OS $C000   UNKNOWN
 OS $F000   NOT THERE
```

Each region is spoken as it comes up: "C zero zero zero, rev two, pass";
"E zero zero zero, omnimon x l, not atari"; "D eight zero zero, bad bit
three". New words (espeak-ng, same voice and settings as `words.txt`): the
letters A-F, "eight", "rev", "N T S C", "pal", "ten", "eleven", "fifty
nine", "unknown", "not atari", "swap", and one word per replacement name.
START and fire stop a word as today.

## Testing

In the simulator (`tools/deadtest.py`, no RAM), with each ROM from
`_sysroms`:

- every Atari production ROM: PASS on every region, the right rev;
- every replacement in the list: its name, NOT ATARI;
- every other ROM in `_sysroms`: UNKNOWN (never PASS, never a wrong name);
- made-up faults from each production ROM: a stuck data bit (BAD BIT n), a
  stuck address line (half the chip repeated), a blank chip ($FF, $00),
  a few flipped bytes in one region: never PASS;
- no chip (floating bus): NOT THERE;
- 400/800 EPROMs swapped ($E000 <-> $F000): SWAP; a mixed set (rev A
  $E000 + rev B $F000): not PASS;
- no RAM anywhere: no key leaves the ROM check; bank 1 bad but bank 2
  good: stage A's results stay (no hand-over); RAM pass with a chip fault:
  any key (keyboard, START, SELECT, OPTION, fire) goes on, a key held from
  before does nothing until released;
- with no RAM: ANTIC, GTIA, POKEY and the PIA lines (OK, and each made to
  fail in the simulator as `deadtest.py` does for stage A); the RAM results
  in DDRA, DDRB and S are the same after the PIA check as before it;
- `deadtest.py --static` extended over the new code: no RAM or stack
  instruction;
- the existing checks (`deadtest.py`, `carttest.py`, `disktest.py`) still
  pass; test 1 and stage A show the new names.

Then Mike on hardware (his 800 and 800XL, chips pulled and swapped).

The docs follow the change (Mike's standing rule): the user guide's dead
test section (the new lines and words), DEVELOPMENT.md's dead test section
and bank table, and the ROM list's place in the build.

## Approaches

A. **Unroll the reads that must keep a value (chosen).** S, DDRA, DDRB keep
   every RAM result; costs about 45 banks.
B. **Small loops everywhere, S given up.** Fits the 128K too, but bank 3's
   RAM detail is dropped from the halt screen ("bad" only).

Mike didn't pick; A is my call (it keeps every RAM result on screen and
uses the banks he said are free).

## Left to the builder

- The second polynomial (one of $1D, $2F, $9B, $31; re-checked by the build).
- How the reads are split across banks, and whether the screen is off
  during the reads.
- The format of the ROM list file and the tool that makes the tables,
  `romtab.asm`, the text lines and the phrases from it.
- Whether V/D can carry anything across the frame kernel and the player.
- Packing several words in a bank if the space runs short.

## Calls I made (Mike to check)

1. Approach A (Mike didn't choose between A and B).
2. No stored 4-bit result word; each region's line shows its own result.
3. The 400/800's replacement list: FastChip, Newell OSN 6.01, AltirraOS
   3.44; and the XL/XE top 16 as listed.
4. A replacement chip counts as "unknown" (not a pass) in test 1 and stage
   A, but shows its name.
5. The self-test region is left out of the no-RAM check.
6. The double read of each byte runs as a loop at the start of each turn
   (UNSTABLE).
7. Replacement names are spoken.
8. ANTIC, GTIA, POKEY and the PIA are checked with no RAM too, as turns
   after the ROM regions, with v0.15's checks; the PIA's RAM results wait
   in X and Y while it is checked.

## As built (2026-11-26)

Built on branch `rom-id` (the plan:
`docs/superpowers/plans/2026-11-24-rom-id.md`); the user guide and
DEVELOPMENT.md describe it. Where it differs from the design above:

- **Speech: the letter and the result.** Each region is spoken as its
  letter and its result ("C pass", "E not atari", "D bad bit three", "E
  swapped", "F wrong set"), a chip as its name and its result ("antic
  pass", "pokey bad", "G T I A not checked"), not as the example above
  ("C zero zero zero, rev two, pass"). **Names are not spoken**: the rev
  and a replacement's name are on screen only (Mike's OK on the plan), so
  no "eight", "rev", "N T S C", "pal", "ten", "eleven", "fifty nine" or
  name words: 10 new words, 32 in all.
- **SELECT and OPTION keep their jobs** (the code or the tune again; the
  screen off while held) and never go on, with RAM or without; "any key"
  is a keyboard key, START or fire. In the no-RAM loop nothing goes on.
- **XL/XE identified by (p1, p2) of $C000**, not by the ($C000, $F000)
  pair: both CRC-8s of $C000 alone tell all 24 candidates apart, so the
  reads after it are shared by the four XL/XE turns (`XSH`), and every
  region gets both CRCs. Any region that disagrees: `UNKNOWN` on every
  region whose own reads (NOT THERE, UNSTABLE, BAD BIT n) say nothing more.
- **NOT THERE needs a region that is not full** (OR not $FF or AND not
  $00) as well as the floating bus's CRC-8: an unlisted chip in
  `_sysroms` matched the floating bus's CRC-8 by chance. A full region
  with that CRC goes on as any chip.
- **The machine is told by the $F000 chip first**, not as v0.15 does
  ($C000 alone): a real 800 reads varying data at $C000-$CFFF, and a chip
  in the math socket answers there. Before the first turn, every round,
  the `MCH` chain takes p1 and p2 of $F000-$F7FF (the half a 400/800's
  start runs in): a listed XL/XE image's is an XL/XE. Else a 400/800
  only when $C000-$CFFF reads RAM, the address, data unsteady in all
  eight bits (a real 800's floating bus), or a listed $E000 chip's 4K
  with $F000-$F7FF a listed 400/800 $F000 chip's lower half (that chip
  in the math socket). Anything else is an XL/XE: steady $FF (an XL/XE's
  read where nothing answers), other steady data, data unsteady in some
  bits (any difference between two reads that isn't in all eight bits
  goes straight to XL/XE: such data never reaches the $E000 chip's
  CRC-8s, which read each byte once: closed 2026-11-27, with the hold).
  So an XL/XE whose chip holds a 400/800 OS (a translator ROM) is an
  XL/XE, and every wrong guess lands on the XL/XE's lines, which
  can't say PASS for it. The 128K kept v0.15's test (until it was
  dropped, 2026-11-26).
- **Each display bank starts its own turn's phrase** (its first word,
  then the speech bank), so the speech bank never has to tell the
  machine again.
- **The hold (Mike, 2026-11-26): after its words, each turn's line is on
  the screen again for about 3 s**, then the next turn: 1.5 s, the words
  (dark), 3 s. A round is 45.8 s on a 400/800 and 52.0 s on an XL/XE in
  the simulator (24.7 and 27.9 s before). To come back to the line, the
  phrase must end knowing its turn and its line, and a word leaves only
  Y. So every line has its own nodes, the last one sending the speech
  bank to the turn's display bank with Y = $80 + r; the 546 nodes are in
  pages of 243, a turn's all in one, and while a phrase plays its page
  is in two PIA control bits, PACTL bit 4 and PBCTL bit 4. With bits 5
  and 3 set (stage B's $38) a clear bit 4 leaves CA2 and CB2 high (the
  cassette motor off, the SIO command line idle): a strobe that would
  go low only on a read of port A or a write to port B, and neither
  happens while words play. The hold sets both bits again before it
  reads the sticks, and so does every other way out of a phrase. The
  display bank reads the page back from the PIA before it starts a
  phrase: with no PIA (the floating bus) or a bit that doesn't hold,
  there is no phrase and the line just holds, so such a machine still
  gets every line and its `PIA BAD`, silently (the fault phrase is left
  out there too: the ROM phase's flag, PACTL bit 1, can't be cleared). SELECT or down and OPTION or up work in the hold as
  before the words. (0.16, the PIA's register selects: 548 nodes, and
  the PIA's turn's phrases first, in page 0, which no PIA, or one that
  A0 doesn't reach, still reads back: its line is spoken there. The
  2026-11-27 deadtest-more design, check 2.)
- **A press during a word restarts the turns** from the first (no RAM:
  nothing goes on); **an input already held when a turn would speak skips
  that turn's phrase**, so a stuck key, fire button or START can't hold
  the turns on one turn. With one held, the turns run silent (the fault's
  phrase before them too), each line staying the same 4.5 s on
  the screen: its 1.5 s and then the hold's 3 s, with no dark gap.
- **The screen is dark** while each turn's words play (about 0.9-2.1 s a
  turn) and, between region turns, while the next region is read (about
  0.15-0.3 s: a read bank has no display list, and there is no RAM to
  hold one).
- **Test 1's self-check covers the ROM phase's banks** (83 dead banks on
  the 8 Mbit, 86 with the suite's three). A bit at a time that took 139 s
  (its line at about 186 s from power-on in the simulator; about 178 s
  before the machine test's five banks). Since 2026-11-27 the cartridge
  takes its CRC32s from a table in low RAM and counts the banks on the
  screen as it goes: 20 s, its line at 65 s (78 s since the pass's
  hold, below).
- **A pass holds 15 s** (Mike, 2026-11-27: "dead test pass should pause
  on results screen for 6 seconds", then "Also hold the dead test pass
  15s total"; v0.15's pass went on after about 3 s, the results on the
  screen for 1 s of them): 15.0 s from the results' first frame to the
  suite: 1 s while the charge plays, 1.3 s dark while "dead test pass"
  is spoken, then 12.7 s more (13.7 s on the screen in all), and on to
  the suite at 16.9 s from power-on. A fault's timing and its keys are
  as they were.
- **The 8K ROM tape and the boot disk's ROM piece** leave the 16 XL/XE
  replacements out of their CRC32 table (`NOXLREPL`: no room); there an
  XL/XE replacement shows `UNKNOWN`, still not a pass.
- **A 400/800 line is its own chip's**: the $E000 and $F000 chips need
  each other's set for PASS (else WRONG SET); the FP chip at $D800 is
  judged on its own line (it is the same in every set).
- **Banks** (8 Mbit): 10-20 the display banks (one per turn), 21-86 the
  read banks (82-86 the machine test's), 87 the speech bank, 88-113 the
  word banks, 114-127 free (14).
- **The words** (2026-11-27, Mike: "pack several words per bank", "the
  audio is not as clear as the 'hello'", "audio is clicking at begining
  and end of samples"): 15.7 kHz, a sample a scan line, 4 bits on one
  voice (twice v0.15's rate); packed one after another into 26 banks
  (they were 32, a word each), a word that doesn't fit a bank's rest
  going on in the next; and every word starts and ends at level 0 with a
  5 ms ramp, the player never stepping the level itself, so nothing
  clicks. One byte a sample on two voices (31 levels, as the "hello")
  needs 38 to 39 banks for the samples alone and 48 to 50 with the
  player's loops,
  of 40 to be had: it waits for the tree build's free banks
  (DEVELOPMENT.md, "The words").
