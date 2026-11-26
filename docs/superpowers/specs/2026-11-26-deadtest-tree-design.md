# The dead test as a diagnostic tree: design

Design, 2026-11-26, revised the same day with Mike's answers and the
first reading of his 800 by the ROM map. For the 8 Mbit cartridge, on
branch `rom-id`. It builds on the ROM identification with no RAM
(`2026-11-24-rom-id-design.md`, as built) and on the ROM map cartridge
(`2026-11-26-rommap-cart-design.md`).

Every choice Mike did not make himself is marked **(my call)**. Every
hardware claim that is not yet measured or read from a schematic is marked
**(unverified)**.

## What Mike asked for

1. **A diagnostic tree.** The dead test turns what it reads into what the
   user should check. It assumes the user has checked nothing. The easiest
   checks and the visual ones come first. Tools and parts come only when
   needed. An alternative is offered only where one really applies. No
   chip swapping as a test method.
2. **2K chunks with custom tables,** so a chip in the wrong socket can be
   named.
3. **The no-RAM loop for every case.** A good machine loops until a key or
   a click goes on to the full diag. More tests should run this way.

## What Mike has decided since

| # | Mike | So |
|---|---|---|
| 1 | "no ram is the best!" | The RAM-based second stage is not run on the 8 Mbit. Every verdict comes from the no-RAM loop |
| 2 | The bit-by-bit reader: "if it can be done with no ram, sure" | It replaces the generated read chains. "The new reader" shows it uses no RAM, no stack and no zero page |
| 3 | Spoken advice is keywords only, and "all should end in rtfm" | The spoken finding is a few keywords and then a pointer to the manual. The full steps are in the user guide, one section for each finding |
| 4 | ROM lines: "just the physical or standard mapped atari divisions" | The screen shows one line for each chip on a 400/800, and the standard divisions on an XL/XE. The 2K chunks are internal |
| 5 | "I don't think the cart can work, the jump off vector is in that rom" | Verified (below). The rules cover only the arrangements that can start. The rest belongs to the manual |

## The design in one page

- **One path for every machine.** After the RAM test, every other check
  runs in registers only, whether the RAM passed or not.
- **A round** is: the RAM test, the RAM screen with its tune or beep code,
  the ROM lines (three on a 400/800, four on an XL/XE), the four chip
  lines, then one **finding**: the first thing to check, with its section
  in the user guide. Then the round starts again. Nothing times out.
- **Going on:** with bank 1, zero page and the stack good, a fresh press of
  a keyboard key, START or a fire button goes on to the full diag, at any
  point in the round. With them bad, nothing goes on, as now.
- **The ROM is read in 2K chunks** by a small reader: a CRC-8 worked out
  bit by bit in A, with Y counting the bytes and **X left free**. The 61
  generated read banks go.
- **The board rules use only what is recognised.** A chunk is "this chip's
  half, at home", "this chip's half, somewhere else", or "no listed
  chip's data". The rules never depend on what an empty socket or two
  chips at once read like.
- **The tree** is a text file, turned by a build tool into tables in ROM:
  a fixed list of checks in dependency order, and a **finding** for each
  way a check can fail. The first check that fails picks the finding.
- **A finding** is a short code, a page on the screen, and a spoken
  phrase: a few keywords, then "read the manual". The user guide has a
  section with the same code, with every step, easiest first.
- The 128K cartridge and the standalone 8K dead test keep v0.15's
  behaviour.

## Goals

1. Every result is shown and spoken, every round, on every machine, so a
   user with no picture or no sound still gets it.
2. A 400/800 chip in the wrong socket is named, wherever the reading
   proves it.
3. On an XL/XE, a fault in the one OS chip is placed: which part, or
   which address or data line.
4. Each round ends with one finding, and the user guide's section for it
   lists what to do: looking first, then opening, then a meter, then
   parts.
5. Nothing in the loop uses RAM, zero page or the stack.
6. A good machine is not held up: one fresh press goes on at any time.

## Non-goals

- The 128K cartridge and the standalone 8K: no change.
- BASIC ROMs. Test 1 checks them, as now.
- Naming a RAM chip on a board. That waits for the RAM chip map.
- Spoken steps. The words name the finding; the guide has the steps.
- Listing the 2K chunks on the screen.
- A machine that cannot start the cartridge. See "What the cartridge
  needs to start".

## Anti-goals

- **Advice to swap chips** between sockets or machines as a test. A spare
  part appears only as the last step of a section, after every check that
  costs nothing.
- **Advice the readings don't support.** A finding never names a chip as
  bad when a cheaper explanation is still open (seating, the socket, a
  neighbour on the bus).
- **Alarming signals for advice.** The finding's page is not red and has
  no low tones.
- **A second code path for good RAM.**
- **A forced alternative on every step.**
- Any instruction that touches RAM, zero page or the stack in the loop.
- Byte-shaving tested code.

## Constraints

- **Storage.** S holds bank 3's RAM result, DDRA bank 1's, DDRB bank 2's,
  PACTL bit 0 zero page bad, PBCTL bit 0 the stack bad. They are written
  only by the RAM test and put back by the PIA check. Free: A, X, Y, the
  flags, and which code is running.
- **No JSR, RTS, PHA, PLA, PHP, PLP, RTI; no zero-page or RAM operand**
  in any loop bank. The static check covers every new bank.
- **All tables in ROM.**
- **The 1 MB cartridge:** 128 banks of 8K.
- **A dead PIA must not trap the loop.**
- Interrupts stay off. Every bank keeps its tail; a bank that shows a
  screen keeps the font.
- Local commits only; never push. The docs are updated with the change.

## What the cartridge needs to start

Mike asked for this to be verified. It was, by tracing the real power-on
code (py65, the OS dumps as data):

| OS | The reset vector | What the power-on code reads before it jumps to the cartridge |
|---|---|---|
| rev B NTSC | $F125 | 15 instructions, all in $F125-$F253 (the $F000 chip's lower 2K), plus the vector at $FFFC/$FFFD |
| rev A NTSC | $E477 | 3 bytes at $E477-$E479 (the $E000 chip), then $F125-$F255, plus the vector |

No RAM, no math chip, and on rev B no $E000 chip.

So the dead test runs **only** when:

- the $F000 chip answers at $F000-$F7FF, and
- $FFFC and $FFFD read right, and
- on rev A, the $E000 chip answers at $E477.

On a 400/800 that means: **the $F000 chip is in one of the two OS
sockets** (they are wired alike), and whatever else answers at
$F800-$FFFF does not spoil the vector.

When the $F000 chip is missing, or in the math socket, or the vector is
spoiled, the cartridge never starts. The tree cannot speak then. That
case belongs to the user guide's section **N0: nothing happens at
power-on** (see "The guide's sections").

The board rules below cover the arrangements that can start, and no
others.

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
3 the ROM lines                             each read, shown, spoken
    400/800: $D800, $E000, $F000 (the three chips)
    XL/XE:   $C000, $D800, $E000, $F000
4 ANTIC, GTIA, POKEY, PIA                   one line each, shown and spoken
5 the tree walk                             about 2 s, screen dark
6 the finding's page, or the pass page      shown, then spoken
  |
  +--> back to 1
```

- **Each round runs the RAM test again (my call).** It costs about a
  second, it catches RAM that fails only sometimes, and the RAM results
  are fresh in every round.
- **The finding comes once a round, for the first fault in dependency
  order.** A tree gives one next thing to do. The other faults are still
  shown and spoken on their own lines.

Rough round times (to be measured in the simulator):

| Machine state | A round |
|---|---|
| all good, 400/800 | about 25 s |
| all good, XL/XE | about 28 s |
| a fault | about 35 s |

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
  as now. With one held, the round runs silent and nothing goes on.
- **With the RAM bad,** a press during a word restarts the lines from the
  first ROM line, as now.
- **SELECT or stick down** starts the round again. **OPTION or stick up**
  turns the screen off while held. Neither goes on. As now.
- **No timer goes on.** A good machine loops until a press. This replaces
  the 3 s pass and hand-over on the 8 Mbit.
- **Going on with a faulty OS ROM** is allowed, as now, when the RAM is
  good. The hand-over runs the OS's own start, so it may not arrive. The
  guide's ROM sections say so.

### What happens to v0.15's RAM-pass path

| v0.15 piece | On the 8 Mbit | Why |
|---|---|---|
| The RAM test with no RAM | kept, run every round | the base of everything |
| The second stage's chip checks (in a RAM page) | not run (Mike) | the register-only checks are the same checks |
| The second stage's CRC32 ROM lines | not run (Mike) | the chunk reads replace them; test 1 still shows every chip's CRC32 and name |
| The live `INPUT` row | gone from the dead test | it needs RAM for its digits; see "Later turns" |
| Pass: 3 s, then on | gone: loops until a press | Mike's words |
| Chip fault: waits for any key | the same rule, now for every case | |
| RAM fault: halts, round after round | the same | |
| The XL/XE self-test ROM read | moves into the loop (phase 3) | X is free in the new reader, so DDRB can wait in it |

### The 128K cartridge and the standalone 8K

No change **(my call)**. Neither has the ROM identification; the 128K's
16 banks are all in use; the standalone is one 8K bank. Mike has only the
8 Mbit on hardware, and a change that cannot be tested on a real machine
should not go into the others. They keep the 3 s pass, the any-key rule on
a fault, and the halt on a RAM fault.

## The new reader

### Why the reader changes

Today a region's CRC-8 comes from a table. A loop of that needs A, X and
Y. To keep a value in Y the code is unrolled, 7 bytes of code for each
ROM byte: 61 banks. With 2K chunks, and a value carried across seven of
them, that method needs more banks than the cartridge has.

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
  CRC, against about 11 ms now. A ROM line's dark time grows from
  0.15-0.3 s to about 0.5-0.8 s. (To be measured.)

### It uses no RAM, no stack and no zero page

Mike's condition. Every instruction the reader and its compares use:

| Instruction | Reads | Writes |
|---|---|---|
| `eor $hhll,y` | the OS ROM, absolute address | A |
| `asl` (A), `eor #n`, `lda #n`, `and #n`, `ora #n` | nothing | A |
| `bcc`, `bne`, `beq`, `jmp $hhll` | nothing | the program counter |
| `iny`, `dey`, `inx`, `dex` | nothing | Y or X |
| `tax`, `txa`, `tay`, `tya` | nothing | a register |
| `cmp $hhll,y`, `cpx $hhll,y`, `lda $hhll,x` | a table in the cartridge's ROM, absolute address | flags or A |
| `ldx #bank` / `jmp XBANK` (`sta $D500,x`) | nothing | the bank register |

- No `jsr`, `rts`, `pha`, `pla`, `php`, `plp`: the stack is never used.
  S itself is never changed: it holds a RAM result.
- No operand below $0100: zero page is never used.
- No store but the bank switch, and DMACTL to darken the screen.
- `deadtest.py --static` already proves this for the ROM identification's
  banks by reading the built code. It is extended over every new bank, and
  it must be shown failing on a build with a `pha` put in.

### How values are kept, in registers

One chunk, both CRCs, then the table:

```
p1 of the chunk            -> A        (Y counts)
tax                        ; X = p1
p2 of the chunk            -> A        (X kept)
search: Y = candidate      cmp p2tab,y / bne next / cpx p1tab,y / beq found
```

A value that must cross several chunks rides in X, packed. A ROM line
asks a small question of two to four chunks, so 8 bits are enough. Where
they are not, the chunks are read in two passes, each with a simpler
question.

## The 2K chunks (internal)

### Which chunks

| Machine | Chunks | Count |
|---|---|---|
| 400/800 | $C000, $C800, $D800, $E000, $E800, $F000, $F800 | 7 |
| XL/XE | the same | 7 |
| XL/XE, phase 3 | the self-test ROM (read at $5000 with PORTB bit 7 low) | +1 |

The 400/800 reads $C000 and $C800 because a chip in the math socket can
answer there (see "The board").

The chunks are never listed on the screen. Each ROM line reads the chunks
it needs and shows one result.

### The readings of one chunk

| Read | What for |
|---|---|
| each byte twice in a row | fast changes |
| p1 | kept in X |
| the OR and the AND | a bit that never changes; one value everywhere |
| p1 again, compared with X | slow changes |
| p1 and p2 | the table |

### Steady or not

A chunk is **steady** when no byte differs between its two reads in a row
**and** its two p1s, taken some reads apart, agree.

- The number of passes is a build constant. Two is the start **(my
  call)**. It is set from the ROM map's "errors" lines (see "Testing").
- The round repeats for ever, so a reading on the edge shows as a line
  that changes from round to round. The user guide says so.

### A chunk's class

| Class | Reading |
|---|---|
| **HOME** | steady; a listed half, in its own place |
| **MOVED** | steady; a listed half that belongs somewhere else (and which) |
| **NONE** | anything else: not steady, all one value, a bit stuck, or steady data in no table |

**The rules use only HOME and MOVED.** NONE is "no listed chip's data
here", whatever it looks like. So the rules hold whether Mike's "errors"
lines turn out to be varying bits, one value, the address, or steady
junk, and whether two chips at once read as one thing or another.

NONE's four kinds are kept for the wording of a line that has nothing
better to say: `UNSTABLE`, `EMPTY` (all one value), `BAD BIT n`,
`UNKNOWN`.

### What replaces NOT THERE

`NOT THERE` claimed to know why nothing was read. The facts:

| Machine | An address nothing answers (Altirra 4.40's help) |
|---|---|
| 400/800, XE | floats: the data varies |
| XL | pull-ups: $FF |

And on Mike's 800 the ROM map shows only "errors" where no chip answers
alone; their exact wording is still to come. So:

- A ROM line says **`NOT ANSWERING`** when none of the chip's data is
  recognised anywhere. That is what was read, not why.
- The guide's section lists the reasons, cheapest first: not there, not
  pressed home, the wrong way round, in the wrong socket, dead.

### "Asked two ways" (optional, unverified)

A bus with nothing on it can hold the last byte for a moment, so an empty
address can read steadily. A second read of each byte through the page
before it (`lda $D7FF,y`) puts a different byte on the bus first: a chip
gives the same data both ways, an empty bus does not. This would be a
positive test for "nothing drives this". Nothing in the rules needs it.
It is built only if the "errors" lines show empty addresses that read
steady.

### The machine test

Today a 400/800 is told from an XL/XE by $C000. That no longer works: a
400/800 can have a chip's data at $C000. The new test **(my call)**:

1. The $F000 chunk is a listed 400/800 $F000 chip's lower half: a
   400/800. It is a listed XL/XE image's: an XL/XE. (The dead test is
   running, so this chunk is being read. Checked: no 400/800 $F000 half
   has the pair of any XL/XE chunk.)
2. Otherwise, as now: RAM at $C000, or the $C000 chunk NONE or a 400/800
   chip's half, is a 400/800; anything else an XL/XE.

## The custom tables

Made by `tools/mkromid.py` from `src/common/roms.txt`, as now, and
committed.

### 400/800

Every 2K half of every listed chip, one table, 27 entries: the math chip
(Atari's, the FastChip, AltirraOS's), and the lower and upper half of
each $E000 and $F000 chip (4 Atari sets, Newell OSN, AltirraOS). For
each: p1, p2, which half it is, its chip's name and its set. Any chunk is
looked up in the whole table, so a half is recognised wherever it shows.

Computed from the dumps:

- All 27 halves have different (p1, p2) pairs.
- p1 alone has one clash, so both CRCs are always compared.
- Every listed half has every bit both 0 and 1.

### XL/XE

For each of the 24 listed images: p1 and p2 of each chunk.

- The $C000 chunk names the image: its pair is different for all 24.
- Every other chunk is compared with that image's entry for its place.
- A chunk that fails is compared with that image's **other** chunks. A
  match means the chip gave the wrong 2K: an address line.
- If the $C000 chunk names nothing, a second key ($F800: 22 different
  pairs of 24) gives a likely name for the wording only; nothing passes.
- A table match comes before "all one value": two listed replacements
  (Bibomon, Oldrunner) have a self-test area that is all $FF.
- One listed replacement (ARGS OS 3.0) has the same pair at $E000 and
  $F000 with different bytes. It can only confuse a replacement with
  itself. The build reports it.

### What a fight or an empty read could match

| Reading | Could it match a listed half? |
|---|---|
| varies | never reaches the table |
| the address's high byte, any chunk | no: computed |
| all $FF or all $00, 400/800 | no: computed |
| all $FF, XL/XE | only the two blank self-test areas, where it is right |
| two chips at once, read as the AND or the OR of both (math chip with any $F000 upper half, 18 pairs) | no: computed |
| steady junk | 27 in 65,536 a chunk on a 400/800 (1 in 2,400); 1 in 65,536 for an XL/XE chunk in its place |

A false match on one chunk cannot make a false `PASS`: that needs every
chunk right. The build re-checks this table whenever the list changes.

**A real fight is not a clean AND.** Mike's 800 starts with the reset
vector inside the fight ($F800-$FFFF, the math chip on top of the $F000
chip). A plain AND there would give $D100, not $F125, and it would not
start. And the diag's CRC32 of it differed from run to run. So no "two
chips at once" entries go in the table: a fight is NONE.

## The board: 400/800

### The model, corrected by Mike's 800

From the service manual's Fig 4-10 and the ROM map's reading:

| Socket | Selected at | |
|---|---|---|
| math (D) | **$C000-$DFFF** | corrected: it was taken as $D000-$DFFF |
| OS (E) and OS (F) | $E000-$FFFF | wired alike |

| Chip | Answers, in a selected socket, where | So in the math socket | In an OS socket |
|---|---|---|---|
| math | A11 and A12 high | $D800-$DFFF | $F800-$FFFF |
| $E000 | A12 low | **$C000-$CFFF** | $E000-$EFFF |
| $F000 | A12 high | $D000-$DFFF | $F000-$FFFF |

The proof: Mike's 800, with the $E000 chip in the math socket and the
math chip in an OS socket, reads the $E000 chip at $C000-$CFFF and the
$F000 chip at $F000-$F7FF; "the rest is errors".

So "the $E000 chip is missing" and "the $E000 chip is in the math socket"
now read differently, and the tree can tell them apart.

The $F000 chip in the math socket would answer at $D800-$DFFF, and at
$D000-$D7FF on top of ANTIC, GTIA, POKEY and the PIA **(unverified)**,
and nowhere in $C000-$CFFF. That arrangement cannot start, so the tree
never sees it.

**A dependency:** the simulator's `board()` still has the old range for
the math socket. Its correction comes separately, before any check below
is written.

### The arrangements that can start

All 34 placements of the three chips give 19 different readings by the
corrected model. Only these 7 can start the cartridge (the $F000 chip in
an OS socket). Each stands for two placements: the OS sockets either way
round.

"fight" is the math chip answering on top of the $F000 chip's upper half.

| # | Math socket | Other OS socket | $C000-$CFFF | $D800 | $E000-$EFFF | $F000 | $F800 |
|---|---|---|---|---|---|---|---|
| 1 | math | $E000 | - | math | $E000 chip | F low | F high |
| 2 | empty | $E000 | - | - | $E000 chip | F low | F high |
| 3 | $E000 | math | $E000 chip | - | - | F low | fight |
| 4 | empty | math | - | - | - | F low | fight |
| 5 | math | empty | - | math | - | F low | F high |
| 6 | $E000 | empty | $E000 chip | - | - | F low | F high |
| 7 | empty | empty | - | - | - | F low | F high |

All seven read differently. Number 3 is Mike's 800. Rev A starts only
with numbers 1 and 2.

Numbers 3 and 4 start only if the fight leaves the reset vector
readable. Mike's does.

### The three ROM lines

One line for each chip **(Mike: the physical divisions)**. Each reads the
chunks where its chip could show.

| Line | Reads | Results |
|---|---|---|
| `OS $D800` (the math chip) | $D800; $F800 | `PASS`, `NOT ATARI`; `LIKELY IN AN OS SOCKET`; `NOT ANSWERING`; a NONE kind |
| `OS $E000` | $E000, $E800; $C000, $C800; $F000 for the set | `PASS`, `NOT ATARI`, `WRONG SET`; `IN THE MATH SOCKET`; `NOT ANSWERING`; `HALF OF IT BAD`; a NONE kind |
| `OS $F000` | $F000, $F800; $E000 for the set | `PASS`, `NOT ATARI`, `WRONG SET`; `UPPER HALF DISTURBED`; `HALF OF IT BAD`; a NONE kind |

The rules for each line, in order:

**`OS $D800`**

| # | Reading | Line |
|---|---|---|
| 1 | $D800 HOME | name + `PASS` or `NOT ATARI` |
| 2 | $D800 MOVED | `IS <which chip's half>` |
| 3 | $D800 NONE, and $F000 HOME but $F800 NONE | `LIKELY IN AN OS SOCKET` |
| 4 | $D800 NONE otherwise | `NOT ANSWERING`, or the NONE kind if it is `BAD BIT n` |

**`OS $E000`**

| # | Reading | Line |
|---|---|---|
| 1 | $E000 and $E800 HOME, same set as the $F000 chip | name + `PASS` or `NOT ATARI` |
| 2 | $E000 and $E800 HOME, another set | name + `WRONG SET` |
| 3 | $C000 is an $E000 chip's lower half and $C800 its upper | `IN THE MATH SOCKET` |
| 4 | $E000 or $E800 MOVED | `IS <which chip's half>` |
| 5 | one of $E000, $E800 HOME, the other NONE | `HALF OF IT BAD` |
| 6 | both NONE, nothing of it at $C000 | `NOT ANSWERING` |

**`OS $F000`**

| # | Reading | Line |
|---|---|---|
| 1 | $F000 and $F800 HOME, same set as the $E000 chip (or that chip not read) | name + `PASS` or `NOT ATARI` |
| 2 | both HOME, another set | name + `WRONG SET` |
| 3 | $F000 or $F800 MOVED | `IS <which chip's half>` |
| 4 | $F000 HOME, $F800 NONE, and $D800 NONE | `UPPER HALF DISTURBED` |
| 5 | $F000 HOME, $F800 NONE, and $D800 HOME | `HALF OF IT BAD` |
| 6 | anything else | the NONE kind |

`PASS` keeps Mike's rule: only a genuine Atari production chip, and for
the $E000 and $F000 chips the same set. `IS <half>` covers copies on
EPROMs, which answer wherever they are selected (the old `SWAP`).

Examples (row 9, 40 columns):

```
 OS $D800   REV A/B, ANY    PASS
 OS $D800   LIKELY IN AN OS SOCKET
 OS $E000   IN THE MATH SOCKET
 OS $E000   NOT ANSWERING
 OS $F000   UPPER HALF DISTURBED
 OS $F000   REV B NTSC      PASS
```

### What the seven arrangements show, and their finding

| # | `OS $D800` | `OS $E000` | `OS $F000` | Finding |
|---|---|---|---|---|
| 1 | PASS | PASS | PASS | none |
| 2 | NOT ANSWERING | PASS | PASS | R1 |
| 3 | LIKELY IN AN OS SOCKET | IN THE MATH SOCKET | UPPER HALF DISTURBED | R4 |
| 4 | LIKELY IN AN OS SOCKET | NOT ANSWERING | UPPER HALF DISTURBED | R5 |
| 5 | PASS | NOT ANSWERING | PASS | R2 |
| 6 | NOT ANSWERING | IN THE MATH SOCKET | PASS | R3 |
| 7 | NOT ANSWERING | NOT ANSWERING | PASS | R6 |

### What is certain and what is not

| Reading | Certain | Open (the guide's section says so) |
|---|---|---|
| `IN THE MATH SOCKET` | yes: its data is read at $C000-$CFFF, where only the math socket answers | nothing |
| `NOT ANSWERING` | none of its data is read anywhere | out, not pressed home, the wrong way round, dead |
| `LIKELY IN AN OS SOCKET` | the math chip is not read at $D800, and something spoils the $F000 chip's upper half | it is inferred, not read. The other case: the math chip is out and the $F000 chip's upper half is failing |
| the two OS chips in each other's sockets | nothing is wrong: they read the same | nothing to say |

Wording rules:

- A line states the reading. "LIKELY" marks the one inference.
- The guide's section starts with the check that settles it for free:
  read the part numbers on the chips against the sockets.
- "OR" joins open cases; never more than two on a line.

The 400 is taken to be wired like the 800 **(unverified)**.

## The XL/XE lines

Four lines, as now: `OS $C000`, `OS $D800`, `OS $E000`, `OS $F000` **(my
call: these are the standard divisions; the self-test area joins them in
phase 3)**. One 16K chip (two 8K chips in a 1200XL). The chunks do not
find a chip's place; they find where in the chip the fault is.

Each line reads the $C000 chunk for the image's name, its own chunks, and
the rest for the whole-chip rule.

| # | Reading | The line |
|---|---|---|
| 1 | every chunk is the same Atari image's | name + `PASS` |
| 2 | every chunk is the same listed replacement's | name + `NOT ATARI` |
| 3 | one of this line's chunks reads as another chunk of the same image; the two places differ in one address bit | `ADDRESS LINE A12` (A11, A12 or A13) |
| 4 | the same bit stuck in every chunk | `DATA LINE D3` |
| 5 | this line's chunk not the image's, the rest right | `BAD HERE` (with `$E800-$EFFF` when one 2K of a 4K line) |
| 6 | this line's chunks right, another line's not | name + `OK HERE` |
| 7 | $C000, $C800 and $D800 NONE, $E000 up right | `NOT ANSWERING` on the first two lines |
| 8 | $C000 names nothing | `UNKNOWN` (with `LIKE REV 2` if the second key names one) |

`PASS` is still the whole chip's: a line shows it only when every chunk
agrees. `OK HERE` is new: this part is the named ROM's, but the chip is
not a pass.

A stuck address line **inside** a chunk (A0-A10) makes every chunk NONE.
Phase 3 can add generated tables of what each Atari image reads with each
of those lines stuck, to name the line.

## The diagnostic tree

### Its structure

| Thing | What it is | Where the state is |
|---|---|---|
| **The spine** | the checks, in a fixed order; each either passes or ends the walk with an outcome | which code is running |
| **A finding** | one outcome: a code, a page, a spoken phrase | the page's number, in Y |
| **A section** | the finding's steps, in the user guide | on paper |

**The walk** runs once a round, after the chip lines. It runs the checks
again, in order, with the same macros the lines use, and stops at the
first one that fails. Its outcome picks the finding. If none fails: the
pass page.

Running the checks again, rather than remembering the lines' results, is
what "no RAM" costs: about 2 s. It also lets the walk look at
combinations, which single lines cannot.

### The spine

Dependency order: a check comes before the checks whose readings it could
spoil.

| # | Check | Why here |
|---|---|---|
| 0 | the cartridge reads its own bank right (a CRC of the running bank) **(my call)** | a dirty cartridge port spoils everything, and reseating a cartridge is the easiest check there is |
| 1 | the ROM board or OS chip: a fault that disturbs the bus or stops the OS | chips answering in the wrong place can upset other readings |
| 2 | the PIA | the RAM results are kept in it |
| 3 | the RAM (from S, DDRA, DDRB and the two bits: no new read) | nothing runs without it |
| 4 | ANTIC | GTIA's check needs it |
| 5 | GTIA | |
| 6 | POKEY | |
| 7 | the ROM is readable but not a pass (`NOT ATARI`, `WRONG SET`) | the machine works; said last |
| - | none failed | the pass page |

Combinations the walk checks:

| Reading | Finding |
|---|---|
| ANTIC, GTIA, POKEY and the PIA all bad | Z1: one cause is more likely than four |
| the same single bit bad in banks 1, 2 and 3 | M3: a shared data line |
| every bank no RAM, zero page and stack bad, on a 400/800 | M1: no RAM board answers |
| the PIA bad | I1, and it says the RAM rows can't be trusted |

### The findings

Each has a code. The code is on the page and is the heading of its
section in the user guide.

| Code | Machine | Finding (the page's first lines) | Spoken keywords |
|---|---|---|---|
| C1 | all | THE CARTRIDGE IS NOT READ RIGHT | "cartridge, bad" |
| R1 | 400/800 | MATH CHIP NOT ANSWERING | "math chip, not answering" |
| R2 | 400/800 | $E000 CHIP NOT ANSWERING | "E chip, not answering" |
| R3 | 400/800 | $E000 CHIP IS IN THE MATH SOCKET / MATH CHIP NOT ANSWERING | "E chip, math socket" |
| R4 | 400/800 | $E000 CHIP IS IN THE MATH SOCKET / MATH CHIP LIKELY IN AN OS SOCKET | "math chip, E chip, wrong socket" |
| R5 | 400/800 | MATH CHIP LIKELY IN AN OS SOCKET / $E000 CHIP NOT ANSWERING | "math chip, wrong socket" |
| R6 | 400/800 | ONLY THE $F000 CHIP ANSWERS | "math chip, E chip, not answering" |
| R7 | 400/800 | A CHIP'S DATA IS IN THE WRONG PLACE | "ROM, wrong socket" |
| R8 | 400/800 | HALF OF A CHIP IS NOT READ | "ROM, half bad" |
| X1 | XL/XE | OS CHIP: ADDRESS LINE A11, A12 or A13 | "ROM, address line, twelve" |
| X2 | XL/XE | OS CHIP: DATA LINE Dn | "ROM, data line, three" |
| X3 | XL/XE | OS CHIP: LOW 8K NOT ANSWERING | "C, D, not answering" |
| X4 | XL/XE | OS CHIP: BAD IN ONE PART | "ROM, half bad" |
| X5 | XL/XE | OS CHIP: NOT READ RIGHT | "ROM, unknown" |
| I1 | all | PIA BAD. THE RAM ROWS CAN'T BE TRUSTED | "P I A, bad" |
| M1 | 400/800 | NO RAM BOARD ANSWERS | "no RAM" |
| M2 | all | BANK 1, ZERO PAGE OR STACK BAD | as now: "bank one bit four bad", "zero page bad" |
| M3 | all | THE SAME BIT BAD IN EVERY BANK | "RAM, data line, three" |
| M4 | all | BANK 2 OR 3: BITS BAD | as now |
| A1 | all | ANTIC BAD | "antic, bad" |
| G1 | all | GTIA BAD | "G T I A, bad" |
| K1 | all | POKEY BAD | "pokey, bad" |
| Z1 | all | ALL FOUR CHIPS READ BAD | "chips, bad" |
| W1 | all | OS ROM: NOT ATARI'S, OR A MIXED SET | "ROM, not atari" or "ROM, wrong set" |

Every spoken finding then ends with the closing clip (below).

### How a finding is spoken

Mike: keywords only, and "all should end in rtfm".

- After the page: the keywords, then the closing clip. Nothing else.
- **The closing clip: "read the manual" (my call, for Mike to
  confirm).** The other choice is the letters "R T F M". I chose the
  words because a user who does not know the letters learns nothing from
  them, and they are short enough for one clip (under 1.3 s).
- **"Finding" means the round's one finding (my call).** The result lines
  before it keep their short phrases ("E, not answering"; "pokey, bad")
  with no closing clip, so the manual is named once a round, not after
  every line.
- The pass page says "dead test pass, press a key": no closing clip.

### How a finding is shown

A ready-made page: a display list in ROM that points at each line where
it lies. ANTIC draws it by itself; the CPU only watches the keys and the
timer. No frame kernel, no RAM.

```
 A8 DEAD TEST            FINDING R4

 $E000 CHIP IS IN THE MATH SOCKET
 MATH CHIP LIKELY IN AN OS SOCKET

 FIRST: POWER OFF. LIFT THE LID.
 READ THE NUMBER ON EACH ROM CHIP.

 EVERY STEP: USER GUIDE, SECTION R4

 ANY KEY=GO ON
```

- The finding, the first thing to do, and the section. Not the whole
  list: the guide has it **(my call; see "Questions for Mike")**.
- Background: dark blue **(my call)**. The pass page is green.
- It stays about 8 s, then it is spoken with the screen dark, then the
  next round.
- **No stepping (my call).** There is one page. SELECT starts the round
  again.

### The guide's sections

The user guide gets a chapter, "What the dead test found", with one
section for each code above, and one more that the cartridge cannot name:

| Section | For |
|---|---|
| **N0: nothing happens at power-on** | the cartridge never starts: no picture and no sound from the dead test |
| C1 ... W1 | each finding in the table above (24 sections) |

Every section has the same shape:

1. What the dead test read, and what that proves and does not.
2. The steps, in level order. The build's check on the source keeps the
   order.
3. What to expect on the next run.

| Level | Name | What the user needs | Examples |
|---|---|---|---|
| 0 | LOOK | nothing; the case stays shut | cartridge pushed home, cable, TV input, power light |
| 1 | OPEN | hands (an 800's lid and boards) or a screwdriver (a 400, an XL/XE) | right chip in the right socket, the notch the right way, bent pins, press it home, clean a board's edge |
| 2 | METER | a multimeter | 5 V at the chip's supply pins, a track end to end |
| 3 | PART | a spare | a known good chip or board, last, once |

- An **alternative** is written only where it is real, as "Or:" under the
  step it replaces. Example: on an 800, one RAM board alone in the first
  slot tells a bad board from a bad slot, with no tools. Boards, not
  chips.
- A PART step never says "swap".

**N0** is the tree's root on paper. Its steps:

| # | Level | Step |
|---|---|---|
| 1 | LOOK | Is the power light on? If not: the power supply and its plug |
| 2 | LOOK | A 400/800's cartridge door shut (it switches the power †) |
| 3 | LOOK | The cartridge pushed home; its contacts clean |
| 4 | LOOK | The video cable; the TV's input and channel. The dead test speaks and beeps: is there sound? |
| 5 | LOOK | Without the cartridge: does the machine start by itself? |
| 6 | OPEN | 400/800: the ROM board. The $F000 chip (C014599 †) must be in one of the two OS sockets, pressed home, the right way round. The cartridge cannot start without it |
| 7 | OPEN | Rev A: the $E000 chip too |
| 8 | OPEN | XL/XE: the OS chip, if socketed, pressed home |
| 9 | METER | 5 V at the OS chip and the CPU |
| 10 | PART | Last: a known good $F000 chip or OS chip |

Hardware details marked † must be checked against the service manual
before the text is final.

### Three sections, written out

**R4: the $E000 chip is in the math socket; the math chip is likely in an
OS socket** (Mike's 800)

What it read: the $E000 chip's data at $C000-$CFFF, where only the math
socket answers. That part is certain. Nothing at $D800, and the $F000
chip's upper half disturbed: that is what the math chip does from an OS
socket.

| # | Level | Step |
|---|---|---|
| 1 | OPEN | Power off. Lift the lid. Find the ROM board |
| 2 | OPEN | Read the number on each chip: C012399 is the math chip, C012499 the $E000 chip, C014599 the $F000 chip † |
| 3 | OPEN | The math chip goes in the math socket. The other two go in the two OS sockets, either way round |
| 4 | OPEN | Each notch the same way as the others. Press each chip home. No bent pins |

No meter step and no part step: placement alone explains this reading.
Next run: all three lines `PASS`, or another finding.

**M1: no RAM board answers** (400/800)

| # | Level | Step |
|---|---|---|
| 1 | OPEN | Power off. Lift the lid. Find the RAM boards |
| 2 | OPEN | The first RAM slot must be filled † |
| 3 | OPEN | Press each board down firmly. Clean the boards' gold edges |
| | | Or: try one board alone in the first slot |
| 4 | METER | The supply at the board's edge † |
| 5 | PART | Last: a known good RAM board |

**X1: the OS chip, address line A12** (XL/XE)

What it read: one part of the chip gives another part's data, and the two
places differ only in A12.

| # | Level | Step |
|---|---|---|
| 1 | LOOK | Push the cartridge home. Run again |
| 2 | OPEN | Open the case. Find the OS chip. If it is in a socket, press it home |
| 3 | OPEN | Look for a pin bent under the chip |
| 4 | METER | A12 from the OS chip's pin 2 to the CPU's pin 22 † |
| 5 | PART | Last: a known good OS chip |

### The source and the build

`src/deadtest/tree.txt` **(my call on the format)**: for each finding its
code, its machine, its page lines and its keywords. `tools/mktree.py`
makes the pages, the outcome table and the phrases, and stops the build
on:

| Check |
|---|
| a page line over 38 characters, or with a character not in the font |
| an outcome with no finding; a finding no outcome reaches |
| a keyword with no clip; a clip over 1.3 s |
| a finding with no section of its code in `docs/USER-GUIDE.md`; a section with no finding (N0 apart) |
| a section whose steps are out of level order, or with a PART step that is not last |
| a banned word in a page or a section: SWAP, EXCHANGE, TRY ANOTHER |

### The words

New words (played as now):

| Word | For |
|---|---|
| math chip, E chip, math socket, wrong socket | the 400/800 findings and lines |
| not answering, half bad, disturbed, okay | lines |
| address line, data line, eleven, twelve, thirteen | the XL/XE findings |
| cartridge, RAM, chips | C1, "RAM pass", M3, Z1 |
| press a key | the pass page |
| read the manual | the closing clip |

18, with the 32 there are: 50. The phrases share today's node space
while they fit (216 of 243 nodes used); past that, a second speech bank
with its own space.

Bank budget:

| Banks | Today | Planned |
|---|---|---|
| the suite | 5 | 5 |
| the dead test's own | 5 | 5 |
| line, page and speech banks | 12 | about 16 (7 ROM lines, 4 chips, the walk, the pages, 2 speech) |
| read banks | 61 | 0 |
| words | 32 | 50 |
| free | 13 | about 52 |

A side effect: test 1's self-check of the dead banks covers about 21
code banks instead of 78, so its line comes much sooner than today's
178 s.

## State and bits

- Which line is on the screen: Y, as now.
- "The inputs were seen up": Y bit 7 inside a line or page bank. Not kept
  between lines; the fresh-press rule does not need it to be.
- "A key stopped the word": PBCTL bit 1, set by the player and used at
  once, as now.
- "In the lines, not the RAM screen": PACTL bit 1, as now.
- **A dead PIA must not trap the loop:** every place that tests one of
  these two bits must still move on if the bit reads wrong. The
  simulator's dead-PIA fault proves the round still goes round.

## Later turns (not in this design's build)

- **Inputs:** a key, START, SELECT, OPTION, a stick or a fire button held
  at switch-on, shown by a box drawn straight from the register. It
  replaces the live `INPUT` row and explains a silent round.
- **The XL/XE self-test ROM** as a fifth line.
- **A0-A10 on the XL/XE OS chip**, by generated tables.
- **A life sign (my call, optional):** a few soft ticks on the console
  speaker line at the start of each round. A 400/800 has its own speaker,
  so its user can tell "the machine runs, the cable or TV is the trouble"
  with nothing connected.

## Approaches considered

### The reader

| | Approach | For | Against |
|---|---|---|---|
| A | Keep the unrolled table chains; add 2K chunks to them | tested generator; fastest reads | more read banks than the cartridge has, with the words |
| **B** | **The bit-by-bit reader (chosen; Mike agreed)** | X free; fits; no RAM, stack or zero page; fewer code banks for test 1 to check | retires tested generated code; reads about 5 times slower |
| C | Leave today's lines alone; add only the board rules with reader B | least change now | two readers to keep; the old banks stay |

### The flow

| | Approach | For | Against |
|---|---|---|---|
| **1** | **One loop for every case; no RAM-based stage (chosen; Mike agreed)** | one path; verdicts never rest on barely-tested RAM | the CRC32 lines leave the dead test's screen (test 1 has them) |
| 2 | The loop, and the RAM-based stage too when RAM is good | CRC32 on the first screen | two ROM verdicts that can disagree |
| 3 | The tree only where there is no RAM | smallest change | not what Mike asked for |

### Where the advice lives

| | Approach | For | Against |
|---|---|---|---|
| a | Every step on the screen and spoken | nothing else needed | about 35 clips; long rounds; Mike chose otherwise |
| **b** | **Keywords and "read the manual"; the steps in the guide (Mike)** | short rounds; one place for the steps; pictures possible | the user needs the guide |
| c | A code only | smallest | says nothing by itself |

## Testing

### Simulator: the models

Needed in `tools/sim.py` (changed separately; this design changes no
file):

| Model | What |
|---|---|
| **the math socket selected at $C000-$DFFF** | the correction; first of all |
| an EPROM-style chip | answers wherever its socket is selected |
| XL/XE: part of the OS chip not answering | `EMPTY` and X3 |
| empty read `last` | only if "asked two ways" is built |

Kept: `--sockets`, `--fight and|flaky`, `--emptyread addr|ff|noise`,
`--romstuck`, `--romfill`, `--romflaky`, `--romalias`, `--romchip`.

### Simulator: the checks

| Check | Proves |
|---|---|
| every listed ROM, each machine | every line `PASS` or `NOT ATARI` as it should be |
| every other dump | never `PASS`, never a wrong name |
| the 14 placements that can start, under every empty model and both fight models | the three lines and the finding of the table above. The expected lines come from a separate table in the test, written from this document |
| the 20 placements that cannot start | the simulated machine never reaches the cartridge (so no rule is claimed for them) |
| Mike's 800 as placed | `LIKELY IN AN OS SOCKET`, `IN THE MATH SOCKET`, `UPPER HALF DISTURBED`, R4 |
| EPROM-style chips, each swap | `IS <half>`, R7 |
| each made-up XL/XE fault: A11, A12, A13 stuck each way; one data bit stuck; one chunk filled; the low 8K gone | its line and finding |
| a chunk that reads alike twice, then differently | NONE by the second p1 |
| each chip made to fail; all four at once; the PIA dead | its finding; Z1; the round still goes round |
| RAM faults: each bank, one bit in all banks, none | M1-M4 |
| the keys: a fresh press in each part of the round, RAM good and bad; each input held from before | goes on only when it should |
| S, DDRA, DDRB and the two bits, read at the end of every line and page | unchanged since the RAM test |
| `deadtest.py --static` over every new bank | no RAM, zero-page or stack instruction |
| every finding's page read from the screen; its phrase heard | its lines; its keywords, then the closing clip |
| the machine test with a chip's data at $C000 on a 400/800 | still a 400/800 |

### What Mike's 800 has shown, and what is still needed

| Reading | Status | Decides |
|---|---|---|
| $C000-$CFFF is the $E000 chip, rev B NTSC | **shown** | the math socket's range; `IN THE MATH SOCKET` |
| $F000-$F7FF is the $F000 chip | **shown** | the model's base |
| the machine starts with the vector in the fight | **shown** | a fight is not a clean AND |
| the exact "errors" lines at $D800-$EFFF and $F800-$FFFF: `BITS VARY` (which bits), `ALL $nn`, `THE ADDRESS` or `UNKNOWN` | **pending** | the number of passes for "steady"; which NONE kind a line shows; whether "asked two ways" is built |
| does $F800-$FFFF read differently from $D800-$EFFF? | pending | whether `LIKELY IN AN OS SOCKET` can become certain (a fight told from an empty address) |
| do the readings change between passes and power-ups? | pending | whether a section may say "likely" or must say "or" |

None of the pending readings changes a rule. They tune wording and one
constant.

The XL's $FF comes from Altirra's help, not from a reading. It stays
**unverified**; the rules do not lean on it.

### How vacuity is avoided

Each check is shown failing on a build broken on purpose, once, before it
is trusted:

| Broken build | Checks that must fail |
|---|---|
| one table entry changed (a listed half's p2) | that ROM's lines |
| the second p1 removed | the "alike twice, then differently" check |
| the $C000 chunks not read on a 400/800 | arrangements 3 and 6 |
| `OS $D800`'s rules 3 and 4 swapped | arrangements 2, 3 and 4 |
| the MOVED rule removed | every EPROM swap |
| the outcome table shifted by one | every finding check |
| the closing clip left off one phrase | that finding's phrase check |
| a guide section removed | the build itself |
| the fresh-press rule dropped | the held-input checks |
| the RAM-good test inverted | the go-on checks, both ways |
| a `pha` put in a line bank | the static check |
| the PIA check not putting DDRA back | the storage check |
| the old machine test put back | the machine-test check |

The list of broken builds and what each failed is kept with the plan's
ledger.

Then Mike, on hardware. His 800 as it stands is the first real test of
R4.

## Phasing

### Phase 1: now

Nothing here waits for the "errors" wording.

1. The simulator: the math socket's range, the EPROM-style chip.
2. The bit-by-bit reader, proved against today's values on every listed
   ROM, and the static check over it.
3. `mkromid.py`: the 2K tables and their checks.
4. The loop for every case: the round, the going-on rules, the RAM test
   every round, no RAM-based stage.
5. The new machine test.
6. The ROM lines for both machines, with all their rules.
7. The tree's machinery: `tree.txt`, `mktree.py`, the pages, the walk,
   the phrases with the closing clip.
8. The user guide's chapter: N0 and every section.
9. The other docs: DEVELOPMENT.md; this document's "As built".

### Phase 2: after the "errors" wording

1. The number of passes for "steady".
2. Which NONE kind each line shows on a real 800.
3. "Asked two ways": built or dropped.
4. `LIKELY IN AN OS SOCKET`: certain or not; R4's and R5's final words.
5. The sockets' and chips' names as the user sees them, in the pages and
   sections.

### Phase 3: after Mike has run phases 1 and 2 on hardware

1. The self-test ROM as an XL/XE line.
2. A0-A10 tables for the XL/XE OS chip.
3. The inputs turn; the life sign.

## Calls I made (Mike to check)

1. The RAM test runs again every round.
2. The XL/XE's lines are today's four; the self-test area joins later.
3. A ROM line's `PASS` is as now; `OK HERE` is new for a good part of a
   bad XL/XE chip.
4. `NOT THERE` becomes `NOT ANSWERING`; every unrecognised reading is one
   class in the rules.
5. "Steady" is two reads in a row plus a second p1; two passes to start.
6. No "two chips at once" entries in the table.
7. One walk a round; one finding, the first in dependency order.
8. The spine's order, with the cartridge's own check first.
9. The closing clip is "read the manual", spoken once a round, after the
   finding's keywords.
10. The finding's page shows the finding, the first step and the section;
    no stepping.
11. The page is dark blue, the pass page green.
12. The finding codes, the tree's source format and its build checks.
13. The new machine test.
14. The 128K and the standalone stay as v0.15.
15. The life sign and "asked two ways" are optional.

## Questions for Mike

1. **The closing clip: "read the manual", or the letters "R T F M"?** I
   put "read the manual", once a round, after the finding's keywords
   (for example: "math chip, E chip, wrong socket, read the manual").
   Say if you want the letters, or the clip after every failing line as
   well.

2. **What should the finding's page show?** I put the finding, the first
   thing to do, and the guide's section code. The other choices: the
   finding and the code only, or every step on the screen as well as in
   the guide.

3. **How does a user tell the 800's three ROM sockets apart, and what is
   printed on your three chips?** The pages and the guide have to say
   "this number goes in that socket" in words that match the board: a
   printed label, or left, middle, right seen from the front. And is a
   400's ROM area laid out the same way?
