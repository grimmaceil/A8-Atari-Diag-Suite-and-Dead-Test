# The dead test as a diagnostic tree: design

Design, 2026-11-26. For the 8 Mbit cartridge, on branch `rom-id`. It builds
on the ROM identification with no RAM
(`2026-11-24-rom-id-design.md`, as built) and on the ROM map cartridge
(`2026-11-26-rommap-cart-design.md`), whose readings from Mike's 800 are
still to come.

Every choice Mike did not make himself is marked **(my call)**. Every
hardware claim that is not yet measured or read from a schematic is marked
**(unverified)**.

## What Mike asked for

1. **A diagnostic tree.** The dead test turns what it reads into what the
   user should check. It assumes the user has checked nothing. The easiest
   checks and the visual ones come first. Tools and parts come only when
   needed. An alternative is offered only where one really applies. No
   chip swapping as a test method.
2. **2K chunks with custom tables.** The OS ROM is read in 2K pieces, each
   compared with a table of every 2K half of every listed chip, so a chip
   in the wrong socket can be named.
3. **The no-RAM loop for every case.** RAM good or bad, the dead test goes
   round and round, showing and speaking every result, with no RAM and no
   stack. A good machine loops until a key or a click goes on to the full
   diag. More tests should run this way.

## The design in one page

- **One path for every machine.** After the RAM test, every other check
  runs in registers only, whether the RAM passed or not. The RAM-based
  second stage (the CRC32 ROM lines and the chip checks that keep their
  work in a RAM page) is not run on the 8 Mbit cartridge any more
  **(my call)**.
- **A round** is: the RAM test, the RAM screen with its tune or beep code,
  the ROM line, the four chip lines, then one **advice page**: what to
  check first. Then the round starts again. Nothing times out.
- **Going on:** with bank 1, zero page and the stack good, a fresh press of
  a keyboard key, START or a fire button goes on to the full diag, at any
  point in the round. With them bad, nothing goes on, as now.
- **The ROM is read in 2K chunks** by a new small reader: a CRC-8 worked
  out bit by bit in A, with Y counting the bytes and **X left free**. That
  one free register is what makes 2K chunks, the board rules and the tree
  fit with no RAM. The generated read chains (61 banks today) are retired
  **(my call)**.
- **The board rules use only what is recognised.** A chunk is "this chip's
  half, at home", "this chip's half, in the wrong place", or "no listed
  chip's data". The rules never depend on what an empty socket reads,
  because Mike's 800 has already shown three different empty readings.
- **The tree** is a text file, turned by a build tool into tables in ROM:
  a fixed list of checks in dependency order, and for each way a check can
  fail a **leaf**: a short list of things to do, easiest first. The first
  check that fails picks the leaf. A leaf is a ready-made screen page in
  ROM and a chain of spoken clips.
- The 128K cartridge and the standalone 8K dead test keep v0.15's
  behaviour.

## Goals

1. Every result is shown and spoken, every round, on every machine, so a
   user with no picture or no sound still gets it.
2. A chip in the wrong socket on a 400/800 is named: which chip's data
   shows where.
3. On an XL/XE, a fault in the one OS chip is placed: which 2K, or which
   address line.
4. Each round ends with one clear "check this first" list, ordered from
   looking, to opening, to a meter, to parts.
5. Nothing in the loop uses RAM, zero page or the stack. The RAM results
   stay where they are kept now.
6. A good machine is not held up: one fresh key press goes on at any time.

## Non-goals

- The 128K cartridge and the standalone 8K: no change. They have no ROM
  identification and no room for this **(my call: argued under "The
  flow")**.
- BASIC ROMs. Test 1 checks them, as now.
- Naming a RAM chip on a board. That waits for the RAM chip map.
- A repair manual. A leaf is five to ten short lines. The user guide
  carries the longer text and the pictures.
- Faults the cartridge cannot see because it cannot start: no power, a
  dead CPU, no reset vector. Those go in the printed tree in the user
  guide (see "The tree on paper").

## Anti-goals

- **Advice to swap chips** between sockets or machines as a test. A spare
  part appears only as the last step of a leaf, after every check that
  costs nothing.
- **Advice the readings don't support.** A leaf never names a chip as bad
  when the reading has a cheaper explanation still open (seating, the
  socket, a neighbour holding the bus).
- **Alarming signals for advice.** The advice page is not red and has no
  low tones. Red and the fault tones stay with the result lines.
- **A second code path for good RAM.** One path, tested once.
- **A forced alternative on every step.**
- Any instruction that touches RAM, zero page or the stack in the loop.
- Byte-shaving tested code. The reader is replaced as a whole, for a
  stated reason; nothing else that is tested is squeezed.

## Constraints

- **Storage.** S holds bank 3's RAM result, DDRA bank 1's, DDRB bank 2's,
  PACTL bit 0 zero page bad, PBCTL bit 0 the stack bad. They are written
  only by the RAM test and put back by the PIA check. Free: A, X, Y, the
  flags, and which code is running.
- **No JSR, RTS, PHA, PLA, PHP, PLP, RTI; no zero-page or RAM operand**
  in any loop bank. The static check covers every new bank.
- **All tables in ROM.** Text, display lists, tree tables, CRC tables.
- **The 1 MB cartridge.** 128 banks of 8K. Budget below.
- **A dead PIA must not trap the loop.** No flow decision may hang on a
  PIA bit alone (see "State and bits").
- Interrupts stay off. Every bank keeps its tail. A bank that shows a
  screen keeps the font.
- Local commits only; never push. The docs are updated with the change.

## The flow

### A round

```
power on (or RESET)
  |
  v
1 RAM test, with no RAM (as now)            about 1 s, screen dark
2 RAM screen: zero page, stack, banks 1-3
    pass:  the charge, "RAM pass"
    fault: the beep code, the spoken fault (as now)
3 ROM line                                  read about 1 s, then shown, spoken
    not a pass: one line per 2K chunk, each shown and spoken
4 ANTIC, GTIA, POKEY, PIA                   one line each, shown and spoken
5 the tree walk                             about 2 s, screen dark
6 the advice page(s) for the first fault,   shown, then spoken
  or the pass page
  |
  +--> back to 1
```

- **Each round runs the RAM test again (my call).** It costs about a
  second, it catches RAM that fails only sometimes, and it means the RAM
  results are fresh in every round. The RAM test is the cold start's own
  code, entered again.
- **One ROM line when the ROM passes; the chunk lines only when it does
  not (my call).** A good machine's round stays short. A faulty one gets
  the detail. See "Questions for Mike".
- **The advice comes once a round, for the first fault in dependency
  order**, not after every failing line. A tree gives one next thing to
  do. The other faults are still shown and spoken on their own lines.

Rough round times (to be measured in the simulator):

| Machine state | A round |
|---|---|
| all good | about 20 s |
| one fault, a one-page leaf | about 40 s |
| 400/800 ROM board fault and no RAM (Mike's 800 as it stands) | about 70 s |

### Going on to the full diag

| State | What goes on |
|---|---|
| Bank 1, zero page and the stack good | a fresh press of a keyboard key, START or fire, at any point of the round |
| Any of them bad | nothing: the tests can't run |

- **Fresh press.** While a line or a page is on the screen, a key counts
  only after all three inputs were seen up during that same line or page.
  While words play, a press stops the word and counts as fresh, because a
  phrase never starts with an input held.
- **An input already held when a phrase would start** skips that phrase,
  as now, so a stuck key cannot hold the round or silence only part of it.
  With one held, the round runs silent and nothing goes on.
- **With the RAM bad,** a press during a word restarts the lines from the
  ROM line, as now.
- **SELECT or stick down** starts the round again. **OPTION or stick up**
  turns the screen off while held. Neither goes on. As now.
- **No timer goes on.** A good machine loops until a press (Mike: "until
  key or click"). This replaces the 3 s pass and hand-over on the 8 Mbit.
- **Going on with a faulty OS ROM** is allowed, as now, when the RAM is
  good. The hand-over runs the OS's own start, so it may not arrive. The
  advice page for a ROM fault says so in its last line.

### What happens to v0.15's RAM-pass path

| v0.15 piece | On the 8 Mbit | Why |
|---|---|---|
| The RAM test with no RAM | kept, run every round | it is the base of everything |
| The second stage's chip checks (in a RAM page) | **not run (my call)** | the register-only checks are the same checks; one path |
| The second stage's CRC32 ROM lines | **not run (my call)** | the 2K chunk reads replace them here; test 1 still shows every chip's CRC32 and name, with RAM, a few seconds after going on |
| The live `INPUT` row | gone from the dead test | it needs RAM for its digits; see "Later turns" |
| Pass: 3 s, then on | gone: loops until a press | Mike's words |
| Chip fault: waits for any key | the same rule, now for every case | |
| RAM fault: halts, round after round | the same | |
| The XL/XE self-test ROM read | moves into the loop as a chunk (phase 3) | X is free in the new reader, so DDRB can wait in it |

What is lost: the CRC32 of an OS chip on the dead test's own screen. What
is gained: the dead test's verdict on the ROM and the chips no longer
depends on RAM that passed a three-second test.

### The 128K cartridge and the standalone 8K

No change. Reasons:

- Neither has the ROM identification. The 128K has 16 banks, all in use.
- The standalone is one 8K bank: the RAM test, its screen and its beeps.
- Mike has only the 8 Mbit on hardware; the 128K is untested there. A
  change that cannot be tested on a real machine should not go into it.

They keep the 3 s pass, the any-key rule on a fault, and the halt on a RAM
fault. The user guide says which cartridge does what.

## The new reader

### Why the reader changes

Today a region's CRC-8 comes from a table (`crc = table[crc EOR byte]`).
A loop of that needs A, X and Y. To keep a value in Y the code is unrolled,
7 bytes of code for each ROM byte: 61 banks.

With 2K chunks there are more turns, and the board rules need a value
carried across five chunks. Counted with today's method: about 77 read
banks, plus the rules, plus more words. That is over 128 banks. It does
not fit.

### The reader

The same two CRC-8s (polynomials $07 and $1D, the ROM's own byte order),
worked out bit by bit:

```
        eor chunk+page,y     ; A = CRC, Y = the byte
        asl / bcc +2 / eor #poly     (8 times)
        iny / bne
```

- **A** = the CRC. **Y** = the byte index. **X is free.**
- No table. About 46 bytes of code a page, about 370 a chunk.
- The values are the same as today's, so `mkromid.py`'s numbers and its
  checks carry over.
- **Cost:** about 53 cycles a byte: a 2K chunk takes about 61 ms for one
  CRC, against about 11 ms now. A turn's dark time grows from 0.15-0.3 s
  to about 0.5 s. The whole-ROM read for the ROM line takes
  about 1 s. (Figures to be measured.)

Every ROM turn fits in its own bank. The 61 read banks go. That frees the
room for the tree's words.

### How values are kept, in registers

One chunk, both CRCs, then the table:

```
p1 of the chunk            -> A        (Y counts)
tax                        ; X = p1
p2 of the chunk            -> A        (X kept)
search: Y = candidate      cmp p2tab,y / bne next / cpx p1tab,y / beq found
```

A value that must cross several chunks rides in X, packed. Where 8 bits
are not enough, the chunks are read in two passes, each with a simpler
question, or the last step has two copies of its code. The examples under
"The board rules" show that 8 bits and two passes are enough.

## The 2K chunks

### Which chunks

| Machine | Chunks | Count |
|---|---|---|
| 400/800 | $D800, $E000, $E800, $F000, $F800 | 5 |
| XL/XE | $C000, $C800, $D800, $E000, $E800, $F000, $F800 | 7 |
| XL/XE, phase 3 | the self-test ROM (read at $5000 with PORTB bit 7 low) | +1 |

On screen a chunk is `OS $E800`. Spoken it is the letter and "low" or
"high": "E high". $D800 is just "D".

### The readings of one chunk

Each chunk turn reads its chunk about nine times:

| Read | What for |
|---|---|
| each byte twice in a row | fast changes |
| each byte "asked two ways" | is anything driving the bus? (below) |
| p1 | kept in X |
| the OR and the AND | a bit that never changes; one value everywhere |
| p1 again, compared with X | slow changes |
| p1 and p2 | the table |

### Steady or not

A chunk is **steady** when no byte differs between its two reads in a row
**and** its two p1s, taken some reads apart, agree. Otherwise it is `UNSTABLE`.

- This widens today's `UNSTABLE` (the two reads in a row) by the second
  p1, taken about 0.1 s later.
- The number of passes is a build constant. Two is the start **(my
  call)**. The ROM map reads each page 8 times and lists the bits that
  vary; if it shows a floating chunk can read alike twice, the count goes
  up.
- The round repeats for ever, so a reading on the edge shows as a line
  that changes from round to round. The user guide says so.

### Asked two ways (my addition, unverified)

A data bus with nothing driving it keeps, for a moment, the last byte that
was on it. A plain `lda $D800,y` has the address's high byte on the bus
just before the read. So an empty address can read **steadily** as its own
high byte. Mike's 800 did exactly that at $C000: the dead test took it for
a 400/800, which it does only when page $C0 reads as $C0 256 times, or as
RAM.

So the chunk is also read a second way: through the page before it
(`lda $D7FF,y`, Y from 1). The CPU then reads the wrong page first and the
right address after, so a different byte is on the bus before the read.

- A chip that drives the bus gives the same byte both ways.
- A bus with nothing on it gives a different byte.

A chunk that is steady the plain way but differs when asked the second way
is **not driven**: `EMPTY`. This is a positive test for "nothing answers",
and it does not depend on what the emptiness looks like.

It needs A, X and Y at once, so it runs early in the turn, when nothing is
kept yet. Whether a real 800 behaves this way is for hardware to show (see
"Testing"). The design does not lean on it: without it, such a chunk comes
out `UNKNOWN`, which the board rules treat the same way.

### The results of one chunk

Judged in this order:

| # | Result | Reading | Spoken |
|---|---|---|---|
| 1 | `UNSTABLE` | not steady | "E high unstable" |
| 2 | name + `OK` | steady; an Atari chip's own half, in its own place | "E high okay" |
| 3 | name + `NOT ATARI` | steady; a listed replacement's half, in its own place | "E high not atari" |
| 4 | `IS` + which half | steady; a listed half that belongs somewhere else | "E high moved" |
| 5 | `EMPTY` | steady, and all one value, or the address's high byte, or not driven | "E high empty" |
| 6 | `BAD BIT n` | steady; bit n is never 1, or never 0 | "E high bad bit three" |
| 7 | `UNKNOWN` | steady, driven, in no table | "E high unknown" |

- **`OK`, not `PASS` (my call).** A chunk line says only that this 2K is
  that chip's. `PASS` is kept for the whole ROM, on the ROM line: Mike's
  rule that only a genuine Atari production set passes.
- **A table match comes before `EMPTY`.** Two listed replacements
  (Bibomon and Oldrunner) have a self-test area that is all $FF.
- **`NOT THERE` goes from the chunk lines.** A chunk cannot know why
  nothing answers. The ROM line says what it means for the chip.

Examples (row 9, 40 columns):

```
 OS $E800   REV B NTSC      OK
 OS $D800   IS $E000 CHIP, HIGH HALF
 OS $F800   UNSTABLE
 OS $C800   EMPTY
 OS $E000   BAD BIT 3
```

### What replaces NOT THERE

The floating-bus facts (Altirra 4.40's help, and Mike's 800):

| Machine | An address nothing answers | Comes out as |
|---|---|---|
| 400/800, XE | floats: may vary, may hold the last byte | `UNSTABLE`, or `EMPTY` by "asked two ways" |
| XL | pull-ups: $FF | `EMPTY` (all one value) |

Mike's 800, with no chip expected at $D800, $E000 or $E800 by the board
model, read three ways in one sitting:

| Where | Read as | So |
|---|---|---|
| $C000 (nothing selected) | the address's high byte, steady | holds the last byte |
| $D800 | steady, every bit both 0 and 1, in no table | something drives it, or steady junk |
| $E000 | two reads in a row differ | varies |

So "empty" has no single face. `UNSTABLE`, `EMPTY` and `UNKNOWN` together
mean **"no listed chip's data here"**, and the rules below treat them as
one class. Which of the three it was only tunes the wording.

### The machine test

Today a 400/800 is told from an XL/XE by $C000: RAM there, or page $C0
reading as the floating pattern. A 400/800 whose empty $C000 varies would
be taken for an XL/XE. The new test: RAM at $C000, or the $C000 chunk not
steady, or `EMPTY`, means a 400/800; listed or unknown steady data means
an XL/XE. A wrong guess is still safe: it shows the XL/XE lines, all
`UNSTABLE`.

## The custom tables

Made by `tools/mkromid.py` from `src/common/roms.txt`, as now, and
committed.

### 400/800

Every 2K half of every listed chip, one table, 27 entries:

| Halves | From |
|---|---|
| the math chip (3) | Atari's, the FastChip, AltirraOS's |
| $E000 chip low and high (12) | 4 Atari sets, Newell OSN, AltirraOS |
| $F000 chip low and high (12) | the same |

For each: p1, p2, which half it is (math, E low, E high, F low, F high),
its chip's name and its set. Any chunk is looked up in the whole table, so
a half is recognised wherever it shows.

Computed from the dumps for this design:

- All 27 halves have different (p1, p2) pairs.
- p1 alone has one clash (rev B PAL's F low and AltirraOS's F high), so
  both CRCs are always compared.
- Every listed half has every bit both 0 and 1, so `BAD BIT` and `EMPTY`
  never fire on a good listed chunk.

### XL/XE

For each of the 24 listed images: p1 and p2 of each chunk.

- The $C000 chunk names the image: its pair is different for all 24. (p1
  alone has two clashes, so both are used.)
- Every other chunk is compared with that image's entry for its place:
  `OK` or `NOT ATARI`.
- A chunk that fails is compared with that image's **other** chunks. A
  match means the chip gave the wrong 2K: an address line (see "The XL/XE
  rules").
- If the $C000 chunk names nothing, a second key ($F800: 22 different
  pairs of 24) gives a likely name for the wording only; nothing passes.
- One listed replacement (ARGS OS 3.0) has the same pair at $E000 and
  $F000 with different bytes. It can only confuse a replacement with
  itself, and a replacement never passes. The build reports it.

### What a fight or a floating read could match

| Reading | Could it match a listed half? |
|---|---|
| varies | never reaches the table: `UNSTABLE` first |
| the address's high byte, any chunk | no: computed, no clash |
| all $FF or all $00, 400/800 | no: computed |
| all $FF, XL/XE | only the two blank self-test areas, where it is right |
| two chips at once, read as the AND or the OR of both (math chip with any F high, 18 pairs) | no: computed, none clashes |
| steady junk | 27 in 65,536 a chunk on a 400/800 (1 in 2,400); 1 in 65,536 for an XL/XE chunk in its place |

A false `OK` on one chunk cannot make a false `PASS`: that needs every
chunk right.

The build re-checks every line of this table whenever the list changes,
and stops if one fails.

Mike ran the diag's CRC32 check twice with the chips swapped and got
different CRC32s each time. So a real fight does not read as a clean AND.
No "two chips at once" entries go in the table **(my call)**. If the ROM
map shows a fight that is steady, they can be added: the numbers are
already computed.

## The board rules: 400/800

### The model

From the service manual's Fig 4-10, as built into the simulator
(`sim.board()`):

- Sockets E and F are wired alike. Socket D is selected at $D000-$DFFF.
- The math chip answers only where A11 and A12 are high.
- The $E000 chip answers only where A12 is low.
- The $F000 chip answers only where A12 is high.

I ran `sim.board()` over all 34 placements of the three chips (each in at
most one socket, or missing). They give **15** different chunk patterns.
(The project notes say 16; my count is 15. The list is below, so it can be
checked.)

"Boots" means the dead test can start at all: the reset vector and the
start-up code are in the $F000 chip (rev B).

| # | $D800 | $E000 | $E800 | $F000 | $F800 | Placements (D/E/F sockets; `-` empty) | Boots |
|---|---|---|---|---|---|---|---|
| 1 | math | E low | E high | F low | F high | FP/E/F, FP/F/E | yes |
| 2 | none | E low | E high | F low | F high | -/E/F, -/F/E | yes |
| 3 | math | none | none | F low | F high | FP/F/-, FP/-/F | yes |
| 4 | none | none | none | F low | F high | E/F/-, E/-/F, -/F/-, -/-/F | yes |
| 5 | none | none | none | F low | F high + math | E/FP/F, E/F/FP, -/FP/F, -/F/FP | maybe |
| 6-15 | | | | not F low | | the $F000 chip in socket D or missing | no |

Pattern 5 is Mike's 800. Under a plain AND of the two chips, the reset
vector there would read $D100 instead of $F125, and the machine would not
start. His starts. So the $F000 chip wins that fight at least some of the
time **(unverified: which bits, how often)**.

Patterns 6-15 cannot show on the screen if the model is right, because the
dead test never starts. The rules still cover them, because the model may
be wrong for socket D (below), and because copies on EPROMs answer
wherever they are selected.

### Each chunk's class

For the rules, a chunk is one of three:

| Class | Meaning |
|---|---|
| **HOME** | a listed half, in its own place |
| **MOVED** | a listed half that belongs elsewhere (and which) |
| **NONE** | no listed chip's data: `UNSTABLE`, `EMPTY`, `BAD BIT` or `UNKNOWN` |

### The rules, in order

The first rule that fits gives the ROM line.

| # | Reading | ROM line | Leaf |
|---|---|---|---|
| 1 | any chunk MOVED | `<CHIP> DATA SHOWS AT $xxxx` | chips in the wrong sockets |
| 2 | all five HOME, the E and F chips one Atari set, Atari's math chip | `REV B NTSC      PASS` | none |
| 3 | all five HOME, some chip a listed replacement | name + `NOT ATARI` | not Atari (last in the tree) |
| 4 | all five HOME, Atari, but two sets | `WRONG SET` | mixed set |
| 5 | only $D800 NONE | `MATH CHIP NOT ANSWERING` | one chip not answering |
| 6 | $E000 and $E800 NONE, the rest HOME | `$E000 CHIP NOT ANSWERING` | one chip not answering |
| 7 | $D800, $E000, $E800 NONE; $F000, $F800 HOME | `ONLY THE $F000 CHIP ANSWERS` | two chips not answering |
| 8 | $D800, $E000, $E800 NONE; $F000 HOME; $F800 NONE | `MATH CHIP IN AN OS SOCKET` | Mike's 800 (worked example below) |
| 9 | one half of a chip HOME, its other half NONE | `$E000 CHIP: HALF OF IT BAD` | a failing chip or a bad pin |
| 10 | anything else | `CHIPS NOT READ RIGHT` | the general ROM board leaf |

Rule 1 covers the swaps the old `SWAP` line covered (EPROMs in each
other's sockets: E low showing at $F000), and anything else that shows
where it should not.

### Ambiguous patterns and their wording

The rules say only what the reading proves. Where two placements read
alike, the line names what is certain and the leaf lists the cases,
cheapest check first.

| Reading | What is certain | What is open (the leaf says so) |
|---|---|---|
| E and F chips swapped (Atari's own) | nothing is wrong: they read the same | nothing to say; `PASS` |
| rule 6 | no $E000 data anywhere; the math socket holds the math chip | the $E000 chip is out, not pressed home, the wrong way round, or dead |
| rule 7 | only the $F000 chip is read | the other two are out; or the $E000 chip is in the math socket and the math chip is out |
| rule 8 | the $F000 chip's top half is disturbed, and nothing else is read | the math chip is in an OS socket (it answers on top of the $F000 chip's top half); the $E000 chip is in the math socket or missing. Less likely: a failing $F000 chip with the other two out |

Wording rules for ambiguity:

- The ROM line states the reading, not a guess: "ONLY THE $F000 CHIP
  ANSWERS", not "TWO CHIPS MISSING".
- The leaf starts with the check that settles it for free: read the part
  numbers on the chips against the socket each should be in.
- "OR" joins the open cases; never more than two on a line.

### A note on socket D (unverified)

The model says the $E000 chip in the math socket never answers, so $D800
and $E000 should read alike on Mike's 800. They did not: $D800 read
steady, full, unlisted data, and $E000 varied. One explanation is that the
$E000 chip does answer in the math socket, with one of its halves. If so,
the 2K table will say so at once: `OS $D800   IS $E000 CHIP, HIGH HALF`,
and rule 1 fires with a plainer line. This is Mike's idea paying for
itself, and the ROM map will show which it is. The rules are right either
way.

### How the ROM line is worked out, in registers

- **Pass 1, MOVED:** each chunk in turn: p1 (X = p1), p2, search the 27.
  A listed half out of its place ends the pass at once with the line for
  that chunk and half. Nothing is carried from chunk to chunk.
- **Pass 2, HOME:** each chunk in turn: p1, then X = the HOME bits so far
  (up to 5 bits) with the candidate's number (3 bits, from a 256-byte
  table by p1); p2 confirms. After the fifth chunk, X's five bits pick the
  line from a 32-entry table.
- **The set** (rules 2-4): when all five are HOME, one more pass names the
  E low chunk's set in X and compares the other three E and F chunks with
  it.

About 1 s in all, with the screen dark, once a round, and once more in the
tree walk.

The 400 is taken to be wired like the 800 **(unverified)**. Its lines are
the same until a reading says otherwise.

## The XL/XE rules

One 16K chip (two 8K chips in a 1200XL). The chunks do not find a chip's
place; they find where in the chip the fault is.

| # | Reading | ROM line | Points at |
|---|---|---|---|
| 1 | every chunk `OK`, one Atari image | `REV 2           PASS` | |
| 2 | every chunk the same listed replacement | name + `NOT ATARI` | not Atari (last in the tree) |
| 3 | a chunk reads as another chunk of the same image; the two places differ in one address bit | `ADDRESS LINE A12` (A11, A12 or A13) | that pin of the OS chip: bent, not in the socket, or its track |
| 4 | the same bit `BAD BIT` in every chunk | `DATA LINE D3` | that pin of the OS chip |
| 5 | $C000, $C800 and $D800 not read, $E000 up `OK` | `LOW 8K NOT ANSWERING` | a 1200XL's $C000 chip; on others the chip's top address line |
| 6 | one chunk bad, the rest `OK` | `BAD AT $E800-$EFFF` | the chip itself failing (or a worn EPROM) |
| 7 | several chunks bad, no pattern | `SEVERAL PARTS BAD` | seating and the socket first, then the chip |
| 8 | $C000 names nothing | `UNKNOWN` (with `LIKE REV 2` if the second key names one) | another OS, or a badly damaged chip |

A stuck address line **inside** a chunk (A0-A10) makes every chunk
`UNKNOWN`: rule 7. Phase 3 can add generated tables of what each Atari
image reads with each of those lines stuck (computed for this design: 906
different pairs for the 8 Atari images), to name the line. Whether a bent
pin reads as cleanly stuck is not known **(unverified)**, so it waits.

In registers: the image's number rides in X (5 bits) while each chunk is
checked; a bad chunk's number replaces it (the chunk lines already show
the name).

## The diagnostic tree

### Its structure

Three kinds of thing, all static, all in ROM:

| Thing | What it is | Where the state is |
|---|---|---|
| **The spine** | the checks, in a fixed order; each either passes or ends the walk with an outcome | which code is running |
| **A leaf** | one outcome's advice: a finding and a list of steps | the leaf's page number, in Y |
| **A step** | one line of text (up to 36 characters), one spoken clip, one level | shared between leaves |

**The walk** runs once a round, after the chip lines. It runs the checks
again, in order, with the same macros the lines use, and stops at the
first one that fails. That check's outcome picks the leaf. If none fails:
the pass page.

Running the checks again, rather than remembering the lines' results, is
what "no RAM" costs: about 2 s. It also lets the walk look at
combinations, which single lines cannot.

### The spine

Dependency order: a check comes before the checks whose readings it could
spoil.

| # | Check | Why here |
|---|---|---|
| 0 | the cartridge reads its own bank right (a CRC of the running bank) **(my call)** | a dirty cartridge port spoils everything, and reseating a cartridge is the easiest check there is |
| 1 | the ROM board or OS chip (the rules above; only faults that disturb the bus: rules 1, 5-10 on a 400/800; 3-8 on an XL/XE) | chips answering in the wrong place can upset every other reading |
| 2 | the PIA | the RAM results are kept in it |
| 3 | the RAM (from S, DDRA, DDRB and the two bits: no new read) | nothing runs without it |
| 4 | ANTIC | GTIA's check needs it |
| 5 | GTIA | |
| 6 | POKEY | |
| 7 | the ROM is readable but not a pass (`NOT ATARI`, `WRONG SET`) | the machine works; said last |
| - | none failed | the pass page |

**Combinations the walk checks** (each a leaf of its own):

| Reading | Leaf says |
|---|---|
| ANTIC, GTIA, POKEY and the PIA all bad | not four dead chips: look at power, the cartridge and the ROM board first |
| the same single bit bad in banks 1, 2 and 3 | a shared data line, not three RAM boards |
| every bank no RAM, zero page and stack bad, on a 400/800 | no RAM board answers: boards in, slot 1 filled, seated |
| the PIA bad, and the RAM results odd | fix the PIA first; the RAM rows can't be trusted |

### The levels of a step

Every step has a level. A leaf lists its steps in level order; the build
stops if one is out of order.

| Level | Name | What the user needs | Examples |
|---|---|---|---|
| 0 | LOOK | nothing; the case stays shut | cartridge pushed home, cable, TV input, power light |
| 1 | OPEN | hands (an 800's lid and boards) or a screwdriver (a 400, an XL/XE) | right chip in the right socket, the notch the right way, bent pins, press it home, clean the board's edge |
| 2 | METER | a multimeter | 5 V at the chip's supply pins, a track end to end |
| 3 | PART | a spare | a known good chip or board, last, once |

- "POWER OFF FIRST" heads every page that has a level 1 step or higher.
- An **alternative** is a step marked as such, shown as `OR:` under the
  step it replaces. It is written only where it is real. Example: on an
  800, moving one RAM board to another slot shows whether the fault
  follows the board, with no tools. Boards, not chips.
- A PART step never says "swap". It says what part, and that it is the
  last thing to try.

### The source and the build

`src/deadtest/tree.txt`, one leaf after another **(my call on the
format)**:

```
leaf ROM8-MATHOS  machine=800
found  MATH CHIP IN AN OS SOCKET
found  $E000 CHIP MISPLACED OR MISSING
say    math_chip wrong_socket
1 OPEN  lid          LIFT THE LID. FIND THE ROM BOARD
1 OPEN  numbers      READ THE NUMBER ON EACH CHIP
...
```

Each step line: level, the step's name (which is also its clip's name),
its text. A step used in several leaves is written the same way each time;
the tool makes it once.

`tools/mktree.py` makes, and checks:

| Output | Check (the build stops) |
|---|---|
| each step's text line, in ROM | over 36 characters; a character not in the font |
| each leaf's display list (a static page: every line by its own address) | over 2 pages; a line crossing a 4K boundary |
| the outcome-to-leaf table | an outcome with no leaf; a leaf no outcome reaches |
| each leaf's clip chain | a step with no clip; a clip over 1.3 s |
| | steps out of level order; a level 3 step that isn't last |
| | a banned word: SWAP, EXCHANGE, TRY ANOTHER |
| | a pin number or part number with no `source:` note (the schematic and page it came from) |

### How advice is shown

A leaf is a **ready-made page**: a display list in ROM that points at
each line where it lies. ANTIC draws it by itself. The CPU only watches
the keys and the timer. No frame kernel, no RAM.

```
 A8 DEAD TEST            WHAT TO CHECK

 FOUND: MATH CHIP IN AN OS SOCKET
        $E000 CHIP MISPLACED OR MISSING

 POWER OFF FIRST. THEN, IN THIS ORDER:

 1 LIFT THE LID. FIND THE ROM BOARD
 2 READ THE NUMBER ON EACH CHIP
 3 C012399 BELONGS IN THE MATH SOCKET
 4 C012499 AND C014599 IN THE OTHER TWO
 5 EACH NOTCH THE SAME WAY AS THE REST
 6 PRESS EACH CHIP HOME. NO BENT PINS

 PAGE 1 OF 1          ANY KEY=GO ON
```

- Up to 8 steps a page, up to 2 pages a leaf.
- Background: dark blue **(my call)**. Not red: the fault was already
  signalled on its own line.
- A page stays about 2 s for each line, at least 6 s. Then it is spoken,
  with the screen dark (the word player needs the screen off). Then the
  next page, or the next round.
- The keys row is the round's: `ANY KEY=GO ON` with the RAM good, `NO
  RAM` without.

### How advice is spoken

- The finding is spoken on its ROM or chip line already ("ROM, math chip,
  wrong socket").
- Then, after the page: "check", and one clip a step, in order.
- **A clip is up to 1.3 s: two to four words.** The clip is the step's
  short form, not its line read out: line `PRESS EACH CHIP HOME. NO BENT
  PINS`, clip "press chips home".
- Advice clips are their own banks with their own player copy, which
  hands back to the advice bank. So the advice has its own space of
  phrase nodes, and the result phrases' space (216 of 243 used) is not
  touched.

### Stepping through with no RAM

**There is no stepping (my call).** The page shows every step at once, and
the round brings it back. Reasons:

- With the lid off or a chip in hand the machine is switched off. The
  user reads the list, switches off, works, switches on. Nothing is
  gained by holding a place.
- A place would have to be kept somewhere, and there is nowhere.
- The dead test takes no input but "go on" and "again" (Mike's rule for
  it).

SELECT starts the round again, which is also "show me that again".

### The word budget

Result words (played through the show bank, as now):

| New word | For |
|---|---|
| low, high | "E low", "F high" |
| okay | a chunk's `OK` |
| empty, moved | chunk results |
| math chip, wrong socket, not answering, half bad | 400/800 ROM lines |
| address line, data line, eleven, twelve, thirteen | XL/XE ROM lines |
| cartridge, RAM | spine check 0; "RAM pass" |
| press a key | the pass page |

17, with the 32 there are: 49.

Advice clips: about 35 for the leaves planned (the worked examples below
use 21). Steps are shared, so the count grows slowly.

Bank budget:

| Banks | Today | Planned |
|---|---|---|
| the suite | 5 | 5 |
| the dead test's own | 5 | 5 (the second stage's three stay for now: the 128K shares the source) |
| line, page and speech banks | 12 | about 26 (5 + 7 chunk lines, 2 ROM lines, 4 chips, the walk, the pages, 2 speech banks) |
| read banks | 61 | 0 |
| words and clips | 32 | about 85 |
| free | 13 | about 7 |

It is tight but it fits, and only because the read banks go. If the clips
outgrow it, two short clips can share a bank (a build change, no design
change).

A side effect: test 1's self-check of the dead banks covers about 31 code
banks instead of 78, so its line comes sooner than today's 178 s.

## Worked examples

Hardware details marked † must be checked against the service manual
before the text is final.

### 1. Mike's 800: the math chip in an OS socket

Outcome: 400/800 rule 8. Spoken on the ROM line: "ROM, math chip, wrong
socket".

| # | Level | Line | Clip |
|---|---|---|---|
| 1 | OPEN | `LIFT THE LID. FIND THE ROM BOARD` | "lift the lid" |
| 2 | OPEN | `READ THE NUMBER ON EACH CHIP` | "read chip numbers" |
| 3 | OPEN | `C012399 BELONGS IN THE MATH SOCKET` † | "math chip, math socket" |
| 4 | OPEN | `C012499 AND C014599 IN THE OTHER TWO` † | "the other two" |
| 5 | OPEN | `EACH NOTCH THE SAME WAY AS THE REST` | "notches alike" |
| 6 | OPEN | `PRESS EACH CHIP HOME. NO BENT PINS` | "press chips home" |

No meter step and no part step: this reading is explained by placement
alone. If the next run still fails, the reading will be a different one,
with its own leaf.

Which socket is the math socket, as the user sees the board, must come
from the board itself (see "Questions for Mike").

### 2. A 400/800: every bank NO RAM, zero page and stack bad

Outcome: the combination "no RAM board answers".

| # | Level | Line | Clip |
|---|---|---|---|
| 1 | OPEN | `LIFT THE LID. FIND THE RAM BOARDS` | "lift the lid" |
| 2 | OPEN | `THE FIRST RAM SLOT MUST BE FILLED` † | "first slot filled" |
| 3 | OPEN | `PRESS EACH BOARD DOWN FIRMLY` | "press boards down" |
| 4 | OPEN | `CLEAN THE BOARDS' GOLD EDGES` | "clean the edges" |
| - | OPEN | `OR: TRY ONE BOARD ALONE IN SLOT 1` | "one board alone" |
| 5 | METER | `5 V AND 12 V AT THE BOARD'S EDGE` † | "measure the supply" |
| 6 | PART | `LAST: A KNOWN GOOD RAM BOARD` | "last, a spare" |

The `OR:` line is a real alternative here: it needs no tools, and it tells
a bad board from a bad slot.

### 3. An XL/XE: one address line

Outcome: XL/XE rule 3, `ADDRESS LINE A12`. Spoken: "ROM, address line
twelve".

| # | Level | Line | Clip |
|---|---|---|---|
| 1 | LOOK | `PUSH THE CARTRIDGE HOME. RUN AGAIN` | "reseat the cartridge" |
| 2 | OPEN | `OPEN THE CASE. FIND THE OS CHIP` | "open the case" |
| 3 | OPEN | `IN A SOCKET? PRESS IT HOME` | "press chips home" |
| 4 | OPEN | `LOOK FOR A PIN BENT UNDER THE CHIP` | "look for bent pins" |
| 5 | METER | `A12: OS CHIP PIN 2 TO CPU PIN 22` † | "measure the line" |
| 6 | PART | `LAST: A KNOWN GOOD OS CHIP` | "last, a spare" |

Step 5's pins differ by line, so each of A11, A12 and A13 has its own
line; the rest of the leaf is shared.

### 4. POKEY bad, everything before it good

| # | Level | Line | Clip |
|---|---|---|---|
| 1 | LOOK | `UNPLUG EVERYTHING FROM THE SIO PORT` | "unplug S I O" |
| 2 | LOOK | `RUN AGAIN. STILL BAD? GO ON` | "run again" |
| 3 | OPEN | `OPEN THE CASE. FIND POKEY: C012294` † | "open the case" |
| 4 | OPEN | `IN A SOCKET? PRESS IT HOME` | "press chips home" |
| 5 | METER | `5 V: PIN 17. GROUND: PIN 1` † | "measure five volts" |
| 6 | PART | `LAST: A KNOWN GOOD POKEY` | "last, a spare" |

Step 1 is there because it is free and POKEY drives the SIO port. Whether
a device on that port can really spoil POKEY's random numbers or timer is
**unverified**; if it cannot, the step goes.

### 5. All four chips read bad

Outcome: the combination. Finding, two lines: `ALL FOUR CHIPS READ BAD` and
`ONE CAUSE IS MORE LIKELY THAN FOUR`.

| # | Level | Line | Clip |
|---|---|---|---|
| 1 | LOOK | `PUSH THE CARTRIDGE HOME. RUN AGAIN` | "reseat the cartridge" |
| 2 | LOOK | `CLEAN THE CARTRIDGE'S CONTACTS` | "clean the contacts" |
| 3 | OPEN | `400/800: CHECK THE ROM BOARD FIRST` | "check the ROM board" |
| 4 | METER | `5 V AT ANY OF THE FOUR CHIPS` † | "measure five volts" |

Step 3: by the board model, the $F000 chip in the math socket would also
answer at $D000-$D7FF, on top of the four chips **(unverified; the
simulator does not model a ROM there)**.

### 6. The pass page

```
 A8 DEAD TEST            ALL PASS

 RAM, ROM, ANTIC, GTIA, POKEY, PIA: OK

 PRESS ANY KEY FOR THE FULL TESTS
```

Green. Spoken: "dead test pass, press a key".

### The tree on paper

The cartridge cannot give advice when it cannot start, or when there is
no picture and no sound. That part of the tree goes in the user guide,
under "When something fails", as the tree's root:

| What you see and hear | Go to |
|---|---|
| nothing at all | power light, power supply, a 400/800's cartridge door shut (it switches the power †), the cartridge pushed home, then the machine without the cartridge |
| the tune and the words, no picture | the video cable, the TV's input and channel; the words tell you the rest |
| a picture, no sound | the TV's volume, the cable; the screen tells you the rest |
| a picture and sound | the advice page |

This is why the loop speaks and shows everything in every case: the
cartridge cannot know which of these rows the user is in.

**A life sign (my call, optional).** At the start of each round, a few
soft ticks on the console speaker line. A 400/800 has its own speaker, so
its user can tell "the machine runs, the cable or TV is the trouble"
with nothing connected. Soft ticks, not a buzz.

## State and bits

- Which line is on the screen: Y, as now.
- "The inputs were seen up": Y bit 7 inside a line or page bank (a turn
  has fewer than 128 lines). Not kept between lines; the fresh-press rule
  does not need it to be.
- "A key stopped the word": PBCTL bit 1, set by the player and used at
  once, as now.
- "In the lines, not the RAM screen": PACTL bit 1, as now. **A dead PIA
  must not trap the loop:** every place that tests one of these two bits
  must still move on if the bit reads wrong. The simulator's dead-PIA
  fault proves the round still goes round.

## Later turns (not in this design's build)

Mike asked for more tests to run this way. Each fits the same frame: a
line, a spoken result, an outcome for the tree.

- **Inputs:** a key, START, SELECT, OPTION, a stick or a fire button
  held at switch-on, shown by a box drawn straight from the register (as
  the RAM rows' bit boxes are). It replaces the live `INPUT` row and
  explains a silent round.
- **The XL/XE self-test ROM** as an eighth chunk (phase 3 below).
- **A0-A10 on the XL/XE OS chip**, by generated tables (above).

## Approaches considered

### The reader

| | Approach | For | Against |
|---|---|---|---|
| A | Keep the unrolled table chains; add 2K chunks to them | tested generator; fastest reads | about 77 read banks plus the rules: over 128 banks with the words; a value across five chunks needs yet more copies |
| **B** | **The bit-by-bit reader; one bank a turn (my pick)** | X free; fits; 61 banks back for words; fewer code banks for test 1 to check | retires tested generated code; reads about 5 times slower (about half a second a line) |
| C | Leave today's 4K lines alone; add only a board line and the tree, with reader B for the new part | least change now | two vocabularies on one screen (4K lines and 2K rules); the XL/XE gains nothing; the old banks stay, so the words don't fit for long |

B, because the other two run out of banks, and because one free register
is what every later no-RAM test will want too.

### The flow

| | Approach | For | Against |
|---|---|---|---|
| **1** | **One loop for every case; the RAM-based second stage not run (my pick)** | one path; verdicts never rest on barely-tested RAM; what Mike asked for | the CRC32 lines leave the dead test's screen (test 1 has them) |
| 2 | The loop for every case, and the second stage too when RAM is good | CRC32 on the first screen | two ROM verdicts that can disagree; two chip checks; a longer round |
| 3 | The tree only where there is no RAM; the pass path as v0.15 | smallest change | not what Mike asked for |

### Where advice goes

| | Approach | For | Against |
|---|---|---|---|
| a | An advice page after every failing line | no second read | long rounds; no "first"; no combinations |
| **b** | **One walk a round, the first fault's leaf (my pick)** | one next thing to do; combinations; dependency order | the checks run twice a round (about 2 s) |
| c | Advice only in the user guide, by a code on screen | no words, no pages | the user must have the guide; nothing for a user with no picture |

## Testing

### Simulator: the models

New in `tools/sim.py` (the builder adds them; this design changes no
file):

| Model | What it does |
|---|---|
| empty read `last` | an address nothing answers reads the last byte that was on the data bus. It makes "asked two ways" testable |
| XL/XE empty read | $FF where the OS chip does not answer (pull-ups); `last` for an XE |
| `--romhole LO-HI` | part of an XL/XE's OS chip does not answer |
| per-socket seating | a 400/800 chip present but with one named pin open |

Kept: `--sockets`, `--fight and|flaky`, `--emptyread addr|ff|noise`,
`--romstuck`, `--romfill`, `--romflaky`, `--romalias`, `--romchip`.

### Simulator: the checks

| Check | Proves |
|---|---|
| every listed ROM, each machine | every chunk `OK` or `NOT ATARI`; the ROM line `PASS` only for Atari production sets |
| every other dump | never `PASS`, never a wrong name |
| all 34 placements, under each empty model (`addr`, `ff`, `noise`, `last`) and both fight models | the ROM line and the leaf expected for the pattern. The expected line comes from a separate table in the test, written from the pattern list in this document, not from the cartridge's rules |
| EPROM-style chips (answer wherever selected), each swap | rule 1, the right chunk and half named |
| each made-up XL/XE fault: A11, A12, A13 stuck each way; one data bit stuck; one chunk filled; the low 8K gone | its rule's line and leaf |
| a chunk that reads alike twice, then differently | `UNSTABLE` by the second p1 |
| each chip made to fail; all four at once; the PIA dead | its leaf; the combination leaf; the round still goes round |
| RAM faults: each bank, one bit in all banks, none | the leaf; the combination leaf |
| the keys: a fresh press in each part of the round, RAM good and bad; each input held from before | goes on only when it should; a held input never goes on and never stops the round |
| S, DDRA, DDRB and the two bits, read at the end of every line and page | unchanged since the RAM test |
| `deadtest.py --static` over every new bank | no RAM, zero-page or stack instruction |
| every leaf's page read from the screen | its lines, in level order |

### What the ROM map's readings from Mike's 800 must confirm

Before the 400/800 leaves' wording is final. The machine as it stands,
one RAM board back in; no chip moved.

| # | Reading | Decides |
|---|---|---|
| 1 | $C000-$CFFF: `THE ADDRESS`, steady? | whether the bus holds its last byte; the machine test; whether "asked two ways" is worth building |
| 2 | $D800-$DFFF: any page named as the $E000 chip's? Or unknown, or varying? | whether the $E000 chip answers in the math socket (the board model for socket D); rules 7 and 8's wording |
| 3 | $E000-$EFFF: `BITS VARY`: which bits, on every pass? | how many passes "steady" needs |
| 4 | $F000-$F7FF: the $F000 chip, clean? | the model's base |
| 5 | $F800-$FFFF: which bits vary; are some pages steady; is the page with the reset vector right? | the wording for a fight; whether steady "two chips at once" entries are worth adding |
| 6 | do the readings change between passes and between power-ups? | whether a leaf may say "likely" or must say "or" |

Later, when Mike next has the chips at home for his own reasons: one run
for the baseline (every page named). No swap is asked for.

The XL's $FF comes from Altirra's help, not from a reading. A healthy XL
has no empty address in the ROM map's range, so it stays **unverified**
until a faulty XL turns up. The rules do not lean on it: all one value is
`EMPTY`, whatever the value.

### How vacuity is avoided

Each check is shown failing on a build broken on purpose, once, before it
is trusted. The broken builds are small, named changes:

| Broken build | Checks that must fail |
|---|---|
| one table entry changed (a listed half's p2) | that ROM's lines |
| the second p1 removed | the "alike twice, then differently" check |
| "asked two ways" removed | the `last`-model placements that expect `EMPTY` |
| rules 7 and 8 swapped | Mike's placement, and pattern 4's |
| rule 1 moved below rule 10 | every EPROM swap |
| the outcome-to-leaf table shifted by one | every leaf check |
| a leaf's steps in the wrong order | the build itself (the level check) |
| the fresh-press rule dropped | the held-input checks |
| the RAM-good test inverted | the go-on checks, both ways |
| a `pha` put in a line bank | the static check |
| the PIA check not putting DDRA back | the storage check |

The list of broken builds and what each failed is kept with the plan's
ledger.

Then Mike, on hardware. His 800 as it stands is the first real test of
rule 8.

## Phasing

### Phase 1: now, before the readings

Nothing here depends on what an empty socket reads.

1. The simulator's new models.
2. The bit-by-bit reader, proved against today's values on every listed
   ROM.
3. `mkromid.py`: the 2K tables, with the checks listed under "The custom
   tables".
4. The chunk lines, both machines, with results 1-7 ("asked two ways"
   behind a build flag).
5. The loop for every case: the round, the going-on rules, the RAM test
   every round, the second stage not run.
6. The ROM line: the XL/XE rules, and the 400/800 rules 1-4, 9 and 10
   (those that rest on recognised data only).
7. The tree's machinery: `tree.txt`, `mktree.py`, pages, clips, the walk.
8. The leaves that are sure today: the cartridge, the RAM leaves, the
   chip leaves, the XL/XE ROM leaves, the pass page, "not Atari" and
   "wrong set".
9. The docs: the user guide's dead test section and the tree on paper;
   DEVELOPMENT.md; this document's "As built".

### Phase 2: after the ROM map's readings

1. The number of passes for "steady".
2. "Asked two ways": kept or dropped.
3. The machine test.
4. 400/800 rules 5-8 and their leaves, in final words, with the socket
   positions and part numbers as the user sees them.
5. Whether a fight gets its own table entries.

### Phase 3: after Mike has run phases 1 and 2 on hardware

1. The self-test ROM as an XL/XE chunk.
2. A0-A10 tables for the XL/XE OS chip.
3. The inputs turn; the life sign.

## Calls I made (Mike to check)

1. The RAM-based second stage is not run on the 8 Mbit; test 1 keeps the
   CRC32 lines.
2. The bit-by-bit reader replaces the generated read chains.
3. The RAM test runs again every round.
4. One ROM line on a pass; chunk lines only on a fault.
5. Chunk lines say `OK`; only the ROM line says `PASS`.
6. `NOT THERE` leaves the chunk lines; `EMPTY`, `UNSTABLE` and `UNKNOWN`
   count as one class in the rules.
7. "Steady" is two reads in a row plus a second p1; two passes to start.
8. "Asked two ways" as a test for an undriven bus.
9. No "two chips at once" entries in the table for now.
10. One walk a round; advice for the first fault only.
11. The spine's order, with the cartridge's own check first.
12. No stepping through advice; pages of up to 8 steps, up to 2 a leaf.
13. Advice is spoken as one short clip a step.
14. The advice page is dark blue, the pass page green.
15. The tree's source format and its build checks, the banned words among
    them.
16. The 128K and the standalone stay as v0.15.
17. The life sign on the console speaker (optional).

## Questions for Mike

1. **May the dead test on the 8 Mbit drop the RAM-based second stage?**
   Then every ROM and chip verdict comes from the no-RAM loop, and the
   CRC32 of each OS chip is shown by test 1 only, after going on, not on
   the dead test's screen. (I designed it this way. The other way keeps
   both, with two ROM verdicts on one machine.)

2. **May the new bit-by-bit reader replace the generated read chains (61
   banks of tested code)?** Without that, 2K chunks, the board rules and
   the advice words do not fit in the cartridge together. The cost: a ROM
   line takes about 0.5 s to read instead of 0.15-0.3 s.

3. **How much of the advice should be spoken?** I designed one short clip
   for each step (about 35 new clips; a faulty machine's round runs 40 to
   70 s). The alternatives: speak only the finding and the first step, or
   speak only the finding and leave the steps to the screen.

4. **On a good machine, should a round show one ROM line or every 2K
   chunk?** I designed one line (`REV B NTSC  PASS`), with the chunk
   lines only when the ROM is not a pass: about 20 s a round. Every chunk
   every round is about 35 s on a 400/800 and 45 s on an XL/XE.

5. **How does a user tell the 800's three ROM sockets apart, and what is
   printed on your three chips?** The advice has to say "this number goes
   in that socket" in words that match what is on the board: a printed
   label, or left, middle, right seen from the front. And is a 400's ROM
   area laid out the same way?
