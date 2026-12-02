# The dead test as a diagnostic tree: design

Design, 2026-11-26, revised through 2026-11-27 with Mike's answers, the
ROM map's readings of his 800 and what has been built since. **Ready to
plan from: see "Implementation phases".** For the 8 Mbit cartridge and the 16K
standalone, on branch `rom-id`. It builds on the ROM identification with no RAM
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
| 1 | "no ram is the best!" | No RAM-based second stage. Every verdict comes from the no-RAM loop |
| 2 | "go with crc16!" | The ROM is read once, with CRC-16/CCITT-FALSE: the checksum the ROM map cartridge uses. The CRC-8 reader and its tables leave the 8 Mbit |
| 3 | Spoken advice is keywords only, and "all should end in rtfm". Later: "What happened to rtfm?" | The spoken finding is a few keywords and then the letters "R T F M". Every finding's page ends `RTFM` and the guide's section code. The full steps are in the user guide |
| 4 | ROM lines: "just the physical or standard mapped atari divisions" | One line for each chip on a 400/800, the standard divisions on an XL/XE. The 2K chunks are internal |
| 5 | "I don't think the cart can work, the jump off vector is in that rom" | Verified (below). The rules cover only the arrangements that can start |
| 6 | The cartridge is 8 Mbit only | The 128K (1 Mbit) build is dropped. A separate task removes it |
| 7 | The standalone becomes a 16K standard cartridge, with the no-RAM ROM check and chip checks, on screen, no speech: "more accessible" | See "The 16K standalone" |
| 8 | "A double check even crc8 can check the 2k or at least 256 bytes twice for stability and still diagnose. I would prefer the full 2k or whole chip though." And: "That's why I suggested crc8." | Every 2K chunk a chip belongs in is read twice more, page by page, every round, with a CRC-8: steady or not. See "The stability check" |
| 12 | "after each spoken test leave the results on the screen for 3 seconds longer" (built) | Every line comes back for 3 s after its words. The tree build keeps it |
| 13 | "dead test pass should pause on results screen for 6 seconds", then: "Also hold the dead test pass 15s total" | The pass is held 15 s in all, its words included. In the tree build that is the pass page, every round |
| 16 | Words: "yes one voice 4 bit" | One voice, 4-bit, 15.7 kHz, as built (04e0a9f). Two voices leave the plan |
| 17 | A dead PIA: "go on as much as possible, use the tree" | A fresh press still goes on with the PIA dead. The tree reports the PIA and says the RAM rows cannot be trusted |
| 18 | An XL/XE's four ROM lines on one screen, read once: "yes" | As designed |
| 14 | "keep urls for citing... reference the site list in the diagnostic explanation where applicable" | Each guide section has "Where to read more", from the guide's sources list |
| 15 | "If 16k can do the 2k then do it" | The 16K reads the full 2K twice; one page only as the last resort |
| 11 | "Unstable could mean a few things but generally we should assume some of the address space bus is stable for our cart code to execute. Could be bad or swapped roms." | `UNSTABLE` points at the ROM chips in that range, not at the bus: placement and seating first, then the chip. A listed chip that reads unstable never passes |
| 9 | Sockets are named by the labels printed on the board. One screen lists every machine's socket labels | On the 800: A402 is ROM D (the math chip), A403 ROM E, A401 ROM F. See "The sockets screen" |
| 10 | A generic 16K cartridge can't switch itself off | The 16K does not test $8000-$9FFF; the 8 Mbit does |

## What is built now (the base the tree build starts from)

On branch `rom-id`, with every suite green (`tools/allsuites.py` runs them
all at once):

| Built | Commit | For the tree build |
|---|---|---|
| The machine test: $F000-$F7FF first, then $C000. A 400/800 needs RAM at $C000, the address pattern, all 8 bits unsteady, or a listed $E000 chip there; anything else is an XL/XE | fccf8c2 | kept as it is. **Confirmed on Mike's 800 with no RAM:** the three chips PASS, and ANTIC, GTIA, POKEY and the PIA pass. His 800XL reads as XL OS rev 2 |
| The 3 s hold after each line's words | 61f5850, d7e6f0b | kept; how it is done changes (see "State and bits") |
| The simulator's `--nopia`, `--sockets`, `--fight`, `--emptyread`, `--floatnoise` | | used by the checks below |
| Test 1: a table CRC32 (139 s to 20 s), a bank counter, the XEGS's game | 389fb5d, 9aecdd3, e2cac50, 8696da9 | fewer read banks shorten it again |
| The cartridge is 8 Mbit only: the `.car` (type 75) and the raw `.bin` | 47e4cac, 4affa4a | nothing keeps v0.15's 128K |
| The 130XE's bank 5 | 9288e21 | none |
| The words packed several to a bank: one voice, 4-bit, 15.7 kHz, no clicks (26 banks for the 32 words, 14 free). The pass held 15 s (being built) | 04e0a9f | the bank budget below starts from it |

The ROM lines today are the 4K regions read by CRC-8 chains (66 read
banks). The tree build replaces them.

## The design in one page

- **One path for every machine.** After the RAM test, every other check
  runs in registers only, whether the RAM passed or not.
- **A round** is: the RAM test, the RAM screen with its tune or beep code,
  the ROM lines, the four chip lines, then one **finding**: the first
  thing to check, with its section in the user guide. Then the round
  starts again. Nothing times out.
- **Going on:** with bank 1, zero page and the stack good, a fresh press of
  a keyboard key, START or a fire button goes on to the full diag, at any
  point in the round. With them bad, nothing goes on, as now.
- **Each 2K chunk is first read twice with a CRC-8** (steady or not), and
  the steady ones are then named by **unrolled CRC-16 chains**.
- **UNSTABLE is a chip fault:** the cartridge is running, so the bus
  works; look at the ROM chips in that range first.
- **The board rules use only what is recognised.**
- **The tree** is a text file, turned by a build tool into tables in ROM:
  a fixed list of checks in dependency order, and a **finding** for each
  way a check can fail. The first check that fails picks the finding.
- **A finding** is a short code, a page that ends `RTFM` and the code,
  and a spoken phrase: a few keywords, then "R T F M". The user guide has
  a section with the same code, with every step, easiest first.
- **No flow state in a chip under test.** Where the loop is, and what it
  is saying, never rests on the PIA, POKEY, GTIA or ANTIC.
- **Two cartridges:** the 8 Mbit (all of this, with speech) and a 16K
  standard cartridge (the same checks and findings on screen, no speech,
  with a small looped reader of its own).

## Goals

1. Every result is shown and spoken, every round, on every machine, so a
   user with no picture or no sound still gets it. With RAM, good results
   are shown, not spoken (the signals design's G9,
   `2026-11-30-signals-and-mister-fixes-design.md`): the voice says the
   faults, or "dead test pass" once; with no RAM every line is spoken,
   a pass too.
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

- The 128K (1 Mbit) cartridge. It is dropped; a separate task removes its
  build.
- BASIC ROMs. Test 1 checks them, as now. (Test 1 is getting a table
  CRC32 of its own; fewer read banks also shorten its self-check. Not
  this design's.)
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
  **As built (the flow-first plan's Task 4, its call C1: phase 1's call
  P1, R31's fallback):** S holds bank 1's result (zero page and the stack
  inside it), DDRB bank 2's, DDRA bank 3's; the bit 0s as above. Bank 1
  is tested first and moved to S, so the gate that lets the RAM go on
  (`RAMOK`) is S = 0: it reads no PIA. Every reader takes a bank's mask
  by `framemac.asm`'s `B1MASK`-`B3MASK`. The 8K standalone keeps the old
  order (its md5).
- **No JSR, RTS, PHA, PLA, PHP, PLP, RTI; no zero-page or RAM operand**
  in any loop bank. The static check covers every new bank.
- **All tables in ROM.**
- **The 8 Mbit cartridge:** 128 banks of 8K. **The 16K standalone:**
  $8000-$BFFF, no banking.
- **No flow state in a chip under test** (the rule from the 3 s hold's
  review). The PIA, POKEY, GTIA and ANTIC may hold nothing that decides
  where the loop goes or what it says next. Such state rides in which
  code is running, in a register, in a CPU flag, or is worked out again.
  The RAM results stay in the PIA (they are data, and the PIA line says
  when they cannot be trusted), but they are read for a decision only
  after the PIA check has passed at that moment (see "Going on").
- **Every path with no PIA must hold against a bus that varies.** A real
  800's empty address reads differently each time (measured), not a
  fixed $D3. The checks run `--nopia` with a varying bus.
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
3 the ROM lines                             each: read, shown, spoken,
    400/800: $D800, $E000, $F000              then shown 3 s more
    XL/XE:   $C000, $D800, $E000, $F000
4 ANTIC, GTIA, POKEY, PIA                   each: shown, spoken, 3 s more
5 the tree walk                             about 1 s, screen dark
6 the finding's page (shown 6 s, spoken,   or the pass page (15 s in
  3 s more)                                   all, its words included)
  |
  +--> back to 1
```

- **Each round runs the RAM test again (my call).** It costs about a
  second, it catches RAM that fails only sometimes, and the RAM results
  are fresh in every round.
- **The 3 s hold** (Mike, built): after a line's words the line is on the
  screen for 3 s more. In the tree build the line is **worked out again**
  for the hold (the reads take well under a second), so nothing has to
  remember it while the words play.
- **The pass held 15 s** (Mike: "hold the dead test pass 15s total").
  Today that is 15 s from the pass results first showing to the
  hand-over, the dark word time included. In the tree build nothing
  hands over by itself, so it applies to the pass page **(my call)**:
  from the pass page first showing to the next round's start is 15 s,
  its words ("dead test pass, press a key") included, in every round. A
  fresh press still goes on at once.
- **The finding comes once a round, for the first fault in dependency
  order.** The other faults are still shown and spoken on their own
  lines.

Round times: today's built rounds are 45.8 s (400/800) and 52.0 s
(XL/XE) with no RAM. The tree build adds about 1.5 s of double reads and the finding's page
(about 12 s) or the pass page (15 s): about a minute a round. A fresh press ends it at any point on a good
machine.

### Going on to the full diag

| State, at the moment of the press | What goes on |
|---|---|
| The PIA holds what is written to it, and bank 1, zero page and the stack are good | a fresh press of a keyboard key, START or fire, at any point of the round |
| The PIA holds, and any of them is bad | nothing: the tests can't run |
| **The PIA does not hold** | **a fresh press goes on** (Mike: "go on as much as possible") |

- **Fresh press.** While a line or a page is on the screen, a key counts
  only after all three inputs were seen up during that same line or page.
  While words play, a press stops the word and counts as fresh, because a
  phrase never starts with an input held.
- **An input already held when a phrase would start** skips that phrase,
  as now. With one held, the round runs silent and nothing goes on.
- **With the RAM bad,** a press during a word restarts the lines from the
  first ROM line, as now.
- **SELECT or stick down** starts the round again, **as a fresh press
  too:** it counts only after it was seen up during the same line or
  page. Today a stuck SELECT or a stick held down sends every line to the
  tune and no result is ever shown; this ends that. **OPTION or stick
  up** turns the screen off while held. Neither goes on.
- **A dead PIA does not block the tests** (Mike). How it works, with no
  RAM:
  - **How the dead test knows, at that moment.** A fresh press first runs
    the PIA check there and then: DDRA and DDRB are parked in X and Y,
    $55 and $AA are written and read back, and the results are put back.
    A few instructions, registers only. It is the same check as the PIA
    line's, and it is run again here because nothing remembers that
    line's answer.
  - **The PIA holds:** the RAM results in it are read, and the first two
    rows of the table apply.
  - **The PIA does not hold:** the RAM results are not read at all (they
    would be whatever the bus floats to). The press hands over.
  - **What "as much as possible" runs:** the hand-over is the same one:
    the OS's own start, then the suite from its first test, the RAM
    test, which tests the RAM again by itself and does not use the PIA.
    The tests that need the PIA (the joysticks and paddles, and on an
    XL/XE the memory switching behind the self-test ROM and BASIC) fail
    or are skipped there, and say so. If the RAM is in fact bad too, the
    suite does not start; switching off and on brings the dead test
    back. Nothing is harmed either way.
  - Without a press nothing changes: the round goes on, the PIA line
    says `BAD`, the finding is I1.
  - Today's code can read "RAM good, key seen" off a floating bus with
    no press at all and hand over. That ends: only a fresh press, seen
    on POKEY or GTIA, goes on.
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
| The XL/XE self-test ROM read | moves into the loop (phase 6) | X is free in the new reader, so DDRB can wait in it |

### The other builds

- **The 128K (1 Mbit) cartridge is dropped** (Mike). Nothing in this
  design keeps v0.15's behaviour for it.
- **The standalone** becomes a 16K cartridge with the same loop on screen.
  See "The 16K standalone".

## The reader: CRC-16 chains

### The checksum

CRC-16/CCITT-FALSE: polynomial $1021, start $FFFF, not reflected, check
value $29B1. It is the ROM map cartridge's checksum, so the tables come
from the same generator (`tools/build.py`'s `crc16`), moved to where
`mkromid.py` can share it.

One pass and 16 bits replace two CRC-8 passes.

### A byte of the chain

```
        eor $hhll        ; A = CRC high EOR the ROM byte
        tax              ; the table index
        tya              ; A = CRC low
        eor crchi,x      ; A = the new high byte
        ldy crclo,x      ; Y = the new low byte
```

- 11 bytes of code and about 15 cycles for each ROM byte.
- **A** = the CRC's high byte, **Y** = its low byte, **X** = the index.
- It is unrolled: one copy for every ROM byte, as today's chains are. A
  loop cannot do it: the byte counter would need a fourth register.
- **The chain crosses banks between bytes:** XBANK uses only X, and keeps
  A and Y.
- **Reads:** $C000-$CFFF and $D800-$FFFF, 14K, in seven 2K chunks. **One
  set of chains serves both machines:** they read the same addresses.
- **Time:** about 0.12 s for all 14K. A ROM line's dark time is shorter
  than today's.

### It uses no RAM, no stack and no zero page

| Instruction | Reads | Writes |
|---|---|---|
| `eor $hhll` | the OS ROM, absolute address | A |
| `tax`, `tya`, `txa`, `tay` | nothing | a register |
| `eor crchi,x`, `ldy crclo,x` | a table in the same bank, absolute address | A or Y |
| `cmp tab,x`, `cpy tab,x`, `cpx #n`, `ldx #n`, `ldx $hhll` | a table in the same bank, or the OS ROM | flags or X |
| `bvs`, `bvc`, `bcs`, `bcc`, `beq`, `bne`, `jmp $hhll` | nothing | the program counter |
| `sec`, `clc`, `clv`, `sed`, `cld`, `bit $hhll` (a ROM byte) | nothing, or a ROM byte | flags |
| `lda #n`, `adc #n` | nothing | A, flags |
| `ldx #bank` / `jmp XBANK` (`sta $D500,x`) | nothing | the bank register |

No `jsr`, `rts`, `pha`, `pla`, `php`, `plp`. No operand below $0100. S is
never changed. `deadtest.py --static` proves it on the built code of
every chain and line bank, and is shown failing on a build with a `pha`
put in.

### Identifying: 16-bit compares

At the end of a chunk A and Y hold its CRC. X is free there. A search
leaves A and Y as they are:

```
        ldx #n-1
next    cmp tabhi,x  /  bne no  /  cpy tablo,x  /  beq found
no      dex  /  bpl next
```

### Remembering across a chunk

Inside a chain no register is free. This is the part of the design with
the least room, so it is stated as rules, and **proved by a model before
any assembly is written** (see "Implementation phases", phase 3)
**(my call)**.

1. **Steady first.** The CRC-8 double read (below) runs before any chain.
   It uses loops, so its answers ride in which code runs and in two
   flags. **Only steady chunks are ever chained.**
2. **A chained chunk either matches a table or ends the reading there.**
   A steady chunk in no table is ODD: the line says `UNKNOWN CHIP HERE`,
   or the walk gives finding R9, for that chunk, at once. So nothing
   found before a miss is ever needed after it.
3. **What has been found so far rides in the CRC.** The next chunk is
   read without starting the CRC again, so one match proves and names
   everything read so far. Which chunks were unsteady rides there too:
   the chains start from a start value that stands for that pattern.
   The tables hold the CRCs of the combinations:

   | Read, without starting again | The table holds | A match says |
   |---|---|---|
   | $E000 then $E800 | each listed $E000 chip (4K) | that chip, both halves |
   | $E000, $E800, $F000, $F800 | each $E000 chip with each $F000 chip (36) | both chips, and whether they are one set |
   | $F000, $F800, $E000, $E800 | the same, the other way round (36) | the same, for the `OS $F000` line |
   | $C000 then $C800 (400/800) | each listed $E000 chip | that chip is in the math socket |
   | $C000 up to any chunk (XL/XE) | each image's CRC up to there (24 for each of 7 stops) | the image, good that far |
   | $C000 then a chunk, against the image's other chunks | 24 x 6 for each place | the wrong 2K was given: an address line |

4. **The flags carry only who is asking.** The chain's five instructions
   and XBANK never change the carry, overflow or decimal flags: 8
   values. A miss needs to know only which line or walk to go back to:

   | Asker | |
   |---|---|
   | 400/800: the `OS $D800`, `OS $E000`, `OS $F000` lines, the walk | 4 |
   | XL/XE: the ROM lines, the walk | 2 |

   Six of eight. The asker also says which machine, so the machine is
   never worked out again inside a chain. The XL/XE's four lines are one
   asker: see "The XL/XE lines".
5. The decimal flag is always cleared on the way out of the chains, and
   the static check proves no `adc` or `sbc` runs while it is set.

**The fallback,** if the model shows a case these rules cannot carry: a
second set of chains (one for the lines, one for the walk). It costs 21
to 28 banks; the budget below has them.

### The stability check

Mike asked for a double check with a CRC-8: every 2K chunk read twice,
the whole of it, every round. It is separate from the CRC-16 naming.

**The check, a page at a time:**

```
        lda #0  /  ldy #0
r1      eor page,y  /  (asl / bcc +2 / eor #$07) 8 times  /  iny  /  bne r1
        tax                  ; X = the first read's CRC-8
        lda #0
r2      eor page,y  /  (asl / bcc +2 / eor #$07) 8 times  /  iny  /  bne r2
        cmp ident,x          ; the second read's against the first's
        bne unstable
```

- A bit-by-bit CRC-8, with no table, so X is free to hold the first
  read's CRC. **A** = the CRC, **Y** = the byte, **X** = the first read.
- `cmp ident,x` is the compare with X: the 6502 has no "compare A with
  X", so `ident` is 256 bytes in ROM that each hold their own number (the
  ANTIC check uses the same table today).
- The whole 2K is read twice: 8 pages, each compared. One page that
  differs makes the chunk **UNSTABLE**.
- All 8 pages of an empty, varying chunk reading alike by chance: about
  1 in 256 to the 8th.
- No RAM, no stack, no zero page: `lda #`, `ldy #`, `eor abs,y`, `asl`
  (A), `bcc`, `eor #`, `iny`, `bne`, `tax`, `cmp abs,x`.

**The polynomial: $07 (my call).** Both $07 and $1D catch every single
changed bit and every run of changes up to 8 bits long in a page. $07
(x^8+x^2+x+1) has x+1 as a factor, so it also catches every odd number
of changed bits; $1D does not. And $07 is the polynomial the 16K's
reader uses, so the 16K has one constant.

**Where it runs: before the chains, and its answer picks where the
chains start.** During a page all three registers are in use (the CRC,
the byte, the first read), so nothing else is held then:

1. A ROM line's turn starts with nothing to remember. It first checks
   its own chunks. Between chunks an answer waits in the overflow flag,
   which the check never touches, the next in the decimal flag; past two
   answers, in which copy of the check runs.
2. Then it enters the chains at the place, and with the start value,
   that fits the answers. An unsteady chunk is never chained.
3. The steady bit is **never carried through a chain** in a register or
   a chip.

**The tree walk** does the same for the chunks its rules need ($D800,
$E000, $E800, $F800, and $C000 with $C800 when the $E000 chip's place is
unsteady; all seven on an XL/XE): the double reads first, then the
chains from the entry that fits.

**The cost:**

| | |
|---|---|
| time, one chunk (2K read twice) | about 0.12 s (53 cycles a byte, 4,096 bytes) |
| time, a ROM line | 0.12 s for one chunk, 0.25 s for two, with the screen dark |
| time, a round, 400/800 | about 0.6 s in the three lines and 0.6 s in the walk: about 1.2 s |
| time, a round, XL/XE | about 0.85 s in the four lines and 0.85 s in the walk: about 1.7 s |
| code, one page | about 100 bytes (two loops of 46, and the compare) |
| code, one chunk | about 0.8K |
| code, the 8 Mbit | seven chunks are 5.6K: one bank. The lines and the walk enter the same copies, with who is asking in the two flags. Two banks for the two machines' lines and walks, a third if the plan needs more copies |

The round grows by about a second. The chunks on a 400/800 where no chip
belongs ($C000, $C800) are checked only when the `OS $E000` line needs
them: they vary on a healthy 800, and that is not a fault.

### After the stability check

A steady chunk that matched nothing gets the OR and the AND of its
bytes: a bit that is never 1 or never 0 is `BAD BIT n`; every byte the
same is `EMPTY`. These loops run in the line's own bank too.

## The 2K chunks (internal)

### Which chunks

| Machine | Chunks | Count |
|---|---|---|
| 400/800 | $C000, $C800, $D800, $E000, $E800, $F000, $F800 | 7 |
| XL/XE | the same | 7 |
| XL/XE, phase 6 | the self-test ROM (read at $5000 with PORTB bit 7 low) | +1 |

The 400/800 reads $C000 and $C800 because a chip in the math socket can
answer there (see "The board").

The chunks are never listed on the screen. Each ROM line reads the chunks
it needs and shows one result.

### A chunk's class

| Class | Reading | Means |
|---|---|---|
| **HOME** | steady; its CRC-16 is a listed half's, in its own place | the chip that belongs here |
| **MOVED** | steady; its CRC-16 is a listed half's that belongs somewhere else (and which) | a chip in the wrong place |
| **ODD** | steady; in no table | an unlisted or damaged chip answers here |
| **UNSTABLE** | not steady | an empty socket, two chips answering at once after a swap, or a bad chip |

**What UNSTABLE points at (Mike).** The cartridge's own code is running,
so the address and data bus work well enough. An unstable chunk points at
the ROM chips in that range, not at the bus or the motherboard. The
advice goes in that order: where the chips are and how they sit, by
looking; then the chip itself.

**A listed chip whose chunk reads unstable never passes** (Mike). It is
UNSTABLE, not HOME.

ODD and UNSTABLE get different advice: ODD has a chip that answers, to be
read and identified; UNSTABLE has a socket and its chip to look at.

Mike's 800 shows `BITS VARY 0-7` wherever no chip answers: UNSTABLE. An XL
should show $FF there (Altirra's help), which is steady: ODD, shown as
`EMPTY`.

### What replaces NOT THERE

`NOT THERE` claimed to know why nothing was read. Now:

| A chip's own place reads | The line says | |
|---|---|---|
| UNSTABLE, and the chip is seen nowhere else | `UNSTABLE` | an empty socket, a swap (two chips answering), not pressed home, the wrong way round, a bad chip |
| ODD | `UNKNOWN CHIP HERE` | a chip answers, but it is in no list or is damaged |
| ODD, every byte the same | `EMPTY` | (an XL's $FF) |
| ODD, a bit never changes | `BAD BIT n` | |

### The machine test

As built and confirmed on Mike's 800 (fccf8c2), kept:

1. **$F000-$F7FF decides first.** A listed 400/800 $F000 chip's lower
   half: on to step 2 as a likely 400/800. A listed XL/XE image's: an
   XL/XE.
2. **Then $C000-$CFFF.** A 400/800 only on a sure sign there: RAM (it
   takes a write), the address pattern, all 8 bits unsteady (a real
   800's empty bus), or a listed $E000 chip (one in the math socket).
   **Anything else is an XL/XE:** steady $FF or other steady data, or
   unsteady in only some bits.
3. Every wrong guess lands on `UNKNOWN`, never on `PASS`.

In the tree build the first step compares the chunk's CRC-16, and the
test runs once at the start of the ROM lines and once at the start of
the walk. Its answer picks which lines and which askers run, so it never
has to be worked out inside a chain.

## The tables

Made by `tools/mkromid.py` from `src/common/roms.txt`, as now, and
committed. The CRC-8 tables for the 8 Mbit go; the 16K standalone gets
CRC-8 tables of its own from the same list.

### 400/800

| Table | Entries |
|---|---|
| every 2K half of every listed chip | 27 |
| every listed $E000 chip and $F000 chip, whole | 12 |
| each $E000 chip with each $F000 chip, both orders | 72 |

### XL/XE

| Table | Entries |
|---|---|
| each image's CRC from $C000 up to each chunk | 24 x 7 |
| each image's $C000 chunk with one other chunk | 24 x 6 |
| the same against the image's other chunks, for each place | 24 x 6 x 5 |

### Distinctness, computed from the dumps

| Checked | Result |
|---|---|
| the 27 halves' CRC-16s | all 27 different |
| the 12 whole chips' | all 12 different, and none equals a half's |
| the 72 pairs of chips | all 72 different, and none equals a chip's or a half's |
| every XL/XE chunk (24 images x 7) | 127 different byte contents, 127 different CRC-16s: no two different chunks share one |
| the $C000 chunk | different for all 24 images |
| the CRC up to each chunk | 24 different at every one of the 7 stops |
| $C000 with one other chunk | 144 values, no two different contents share one |
| 400/800 halves against XL/XE chunks | the only shared values are identical bytes (the three math chips, and rev A PAL's $E000 upper half), none of them an $F000 half |
| the address's high byte, in any chunk | matches nothing listed |
| all $00 | matches nothing |
| all $FF | matches only Bibomon's and Oldrunner's blank self-test area, where it is right |
| the math chip ANDed or ORed with any $F000 upper half (36) | matches nothing |

ARGS OS 3.0's two chunks that shared a CRC-8 pair have different
CRC-16s.

The build re-checks every row whenever the list changes, and stops if one
fails.

### What could match by chance

Steady junk matches one of the 27 halves 27 times in 65,536 (1 in 2,400)
on a 400/800. A false match on one chunk cannot make a false `PASS`: that
needs a whole chip, or two, right.

**A real fight is not a clean AND.** Mike's 800 starts with the reset
vector inside the fight ($F800-$FFFF, the math chip on top of the $F000
chip); a plain AND there would give $D100, not $F125. So no "two chips at
once" entries go in the tables. A fight that varies is UNSTABLE; one that
happened to read steady would be ODD.

## The board: 400/800

### The model, corrected by Mike's 800

From the service manual's Fig 4-10 and the ROM map's reading:

| Socket | Selected at | |
|---|---|---|
| A402, ROM D (the math chip's) | **$C000-$DFFF** | corrected: it was taken as $D000-$DFFF |
| A403, ROM E, and A401, ROM F | $E000-$FFFF | wired alike |

Below, "the math socket" is A402 (ROM D) and "an OS socket" is A403 (ROM E)
or A401 (ROM F), as printed on the 800's board.

| Chip | Answers, in a selected socket, where | So in the math socket | In an OS socket |
|---|---|---|---|
| math | A11 and A12 high | $D800-$DFFF | $F800-$FFFF |
| $E000 | A12 low | **$C000-$CFFF** | $E000-$EFFF |
| $F000 | A12 high | $D000-$DFFF | $F000-$FFFF |

The proof is Mike's 800, read by the ROM map in three steps:

| Step | Chips | The ROM map showed |
|---|---|---|
| 1 | $E000 chip in the math socket, math chip out | $C000-$CFFF the $E000 chip; $D800-$EFFF `BITS VARY 0-7` |
| 2 | $E000 chip home, math socket empty | $C000-$CFFF and $D800-$DFFF vary; the $E000 and $F000 chips at home |
| 3 | all three home | $C000-$CFFF `BITS VARY 0-7`; then the three chips |

So on a real 800 an address no chip answers reads with every bit
varying.

So "the $E000 chip is missing" and "the $E000 chip is in the math socket"
now read differently, and the tree can tell them apart.

The $F000 chip in the math socket would answer at $D800-$DFFF, and at
$D000-$D7FF on top of ANTIC, GTIA, POKEY and the PIA **(unverified)**,
and nowhere in $C000-$CFFF. That arrangement cannot start, so the tree
never sees it.

The simulator's `board()` has this range now (commit d652eba).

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
| `OS $D800` (the math chip) | $D800; $F800 | `PASS`, `NOT ATARI`; `LIKELY IN AN OS SOCKET`; `UNSTABLE`; `UNKNOWN CHIP HERE` |
| `OS $E000` | $E000, $E800; $C000, $C800; $F000 for the set | `PASS`, `NOT ATARI`, `WRONG SET`; `IN THE MATH SOCKET`; `UNSTABLE`; `HALF OF IT BAD`; a NONE kind |
| `OS $F000` | $F000, $F800; $E000 for the set | `PASS`, `NOT ATARI`, `WRONG SET`; `UPPER HALF DISTURBED`; `HALF OF IT BAD`; `UNKNOWN CHIP HERE` |

The rules for each line, in order:

**`OS $D800`**

| # | Reading | Line |
|---|---|---|
| 1 | $D800 HOME | name + `PASS` or `NOT ATARI` |
| 2 | $D800 MOVED | `IS <which chip's half>` |
| 3 | $D800 UNSTABLE, and $F000 HOME but $F800 UNSTABLE | `LIKELY IN AN OS SOCKET` |
| 4 | $D800 UNSTABLE otherwise | `UNSTABLE` |
| 5 | $D800 ODD | `UNKNOWN CHIP HERE` (or `EMPTY`, `BAD BIT n`) |

**`OS $E000`**

| # | Reading | Line |
|---|---|---|
| 1 | $E000 and $E800 HOME, same set as the $F000 chip | name + `PASS` or `NOT ATARI` |
| 2 | $E000 and $E800 HOME, another set | name + `WRONG SET` |
| 3 | $C000 is an $E000 chip's lower half and $C800 its upper | `IN THE MATH SOCKET` |
| 4 | $E000 or $E800 MOVED | `IS <which chip's half>` |
| 5 | one of $E000, $E800 HOME, the other not | `HALF OF IT BAD` |
| 6 | both UNSTABLE, nothing of it at $C000 | `UNSTABLE` |
| 7 | either ODD | `UNKNOWN CHIP HERE` (or `EMPTY`, `BAD BIT n`) |

**`OS $F000`**

| # | Reading | Line |
|---|---|---|
| 1 | $F000 and $F800 HOME, same set as the $E000 chip (or that chip not read) | name + `PASS` or `NOT ATARI` |
| 2 | both HOME, another set | name + `WRONG SET` |
| 3 | $F000 or $F800 MOVED | `IS <which chip's half>` |
| 4 | $F000 HOME, $F800 UNSTABLE, and $D800 UNSTABLE | `UPPER HALF DISTURBED` |
| 5 | $F000 HOME, $F800 ODD, or $F800 UNSTABLE with $D800 HOME | `HALF OF IT BAD` |
| 6 | anything else | `UNKNOWN CHIP HERE`, `UNSTABLE`, `EMPTY` or `BAD BIT n` |

`PASS` keeps Mike's rule: only a genuine Atari production chip, and for
the $E000 and $F000 chips the same set. `IS <half>` covers copies on
EPROMs, which answer wherever they are selected (the old `SWAP`).

Examples (row 9, 40 columns):

```
 OS $D800   REV A/B, ANY    PASS
 OS $D800   LIKELY IN AN OS SOCKET
 OS $E000   IN THE MATH SOCKET
 OS $E000   UNSTABLE
 OS $F000   UPPER HALF DISTURBED
 OS $F000   REV B NTSC      PASS
```

### What the seven arrangements show, and their finding

| # | `OS $D800` | `OS $E000` | `OS $F000` | Finding |
|---|---|---|---|---|
| 1 | PASS | PASS | PASS | none |
| 2 | UNSTABLE | PASS | PASS | R1 |
| 3 | LIKELY IN AN OS SOCKET | IN THE MATH SOCKET | UPPER HALF DISTURBED | R4 |
| 4 | LIKELY IN AN OS SOCKET | UNSTABLE | UPPER HALF DISTURBED | R5 |
| 5 | PASS | UNSTABLE | PASS | R2 |
| 6 | UNSTABLE | IN THE MATH SOCKET | PASS | R3 |
| 7 | UNSTABLE | UNSTABLE | PASS | R6 |

### What is certain and what is not

| Reading | Certain | Open (the guide's section says so) |
|---|---|---|
| `IN THE MATH SOCKET` | yes: its data is read at $C000-$CFFF, where only the math socket answers | nothing |
| `UNSTABLE` | its place does not read the same twice, and its data is read nowhere else | the socket empty, another chip answering on top of it, the chip not pressed home or the wrong way round, a bad chip |
| `LIKELY IN AN OS SOCKET` | the math chip is not read at $D800, and something spoils the $F000 chip's upper half | it is inferred, not read. The other case: the math chip is out and the $F000 chip's upper half is failing |
| the two OS chips in each other's sockets | nothing is wrong: they read the same | nothing to say |

**What the stability check changes in the advice:**

| At a chip's place | Before | Now |
|---|---|---|
| steady, in no table | "not answering" | `UNKNOWN CHIP HERE`, finding R9: a chip is there and answers. Read its number: is it an OS chip at all, an EPROM copy, a chip from another machine? |
| not steady | "not answering" | `UNSTABLE`. Look at the ROM chips in that range: each in the socket its label says (A401, A402, A403), the notch, bent pins, pressed home. Then the chip. Not the bus: the cartridge is running on it |
| $F800 with $D800 not read | "upper half disturbed" either way | not steady: two chips at once, so the math chip is likely in an OS socket. Steady but wrong: the $F000 chip itself is damaged (`HALF OF IT BAD`) |

Wording rules:

- A line states the reading. "LIKELY" marks the one inference.
- The guide's section starts with the check that settles it for free:
  read the part numbers on the chips against the sockets.
- "OR" joins open cases; never more than two on a line.

The 400 is taken to be wired like the 800 **(unverified)**.

## The XL/XE lines

Four lines, as now: `OS $C000`, `OS $D800`, `OS $E000`, `OS $F000` **(my
call: these are the standard divisions; the self-test area joins them in
phase 6)**. One 16K chip (two 8K chips in a 1200XL). The chunks do not
find a chip's place; they find where in the chip the fault is.

**One reading, four rows (Mike: yes).** An XL/XE's OS is one chip (two in
a 1200XL, one 32K chip in an XEGS), so its four lines come from one
reading and are shown together, on four rows of one screen, then spoken
one after another. That is one asker in the chains instead of four.

The reading takes all seven chunks as one CRC, checked against the
image's CRC at every stop. A match at the end names the image and proves
the whole chip. A miss at a stop places the fault in that chunk; the
rows before it are `OK HERE`, and the address-line table is tried on the
chunk that missed.

Each row names its socket as the sockets screen does: `U5` on an 800XL
or XE, `U3` on a 600XL, `U12` (the $C000 and $D800 rows) and `U13` (the
$E000 and $F000 rows) on a 1200XL, `U7` on an XEGS. The cartridge cannot
tell these machines apart, so the rows say `OS $C000` and the sockets
screen says which chip that is on each machine.

| # | Reading | The line |
|---|---|---|
| 1 | every chunk is the same Atari image's | name + `PASS` |
| 2 | every chunk is the same listed replacement's | name + `NOT ATARI` |
| 3 | one of this line's chunks reads as another chunk of the same image; the two places differ in one address bit | `ADDRESS LINE A12` (A11, A12 or A13) |
| 4 | the same bit stuck in every chunk | `DATA LINE D3` |
| 5 | this line's chunk not the image's, the rest right | `BAD HERE` (with `$E800-$EFFF` when one 2K of a 4K line) |
| 6 | this line's chunks right, another line's not | name + `OK HERE` |
| 7 | $C000, $C800 and $D800 UNSTABLE or `EMPTY`, $E000 up right | `UNSTABLE` on the first two lines |
| 8 | $C000 names nothing | `UNKNOWN` (with `LIKE REV 2` if the second key names one) |

`PASS` is still the whole chip's: a line shows it only when every chunk
agrees. `OK HERE` is new: this part is the named ROM's, but the chip is
not a pass.

A stuck address line **inside** a chunk (A0-A10) makes every chunk ODD.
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
what "no RAM" costs: under a second. It also lets the walk look at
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
| R1 | 400/800 | MATH CHIP (A402): UNSTABLE / EMPTY, SWAPPED OR BAD | "math chip, unstable" |
| R2 | 400/800 | $E000 CHIP: UNSTABLE / EMPTY, SWAPPED OR BAD | "E chip, unstable" |
| R3 | 400/800 | $E000 CHIP IS IN THE MATH SOCKET / MATH CHIP UNSTABLE | "E chip, math socket" |
| R4 | 400/800 | $E000 CHIP IS IN THE MATH SOCKET / MATH CHIP LIKELY IN AN OS SOCKET | "math chip, E chip, wrong socket" |
| R5 | 400/800 | MATH CHIP LIKELY IN AN OS SOCKET / $E000 CHIP UNSTABLE | "math chip, wrong socket" |
| R6 | 400/800 | ONLY THE $F000 CHIP ANSWERS | "math chip, E chip, unstable" |
| R7 | 400/800 | A CHIP'S DATA IS IN THE WRONG PLACE | "ROM, wrong socket" |
| R8 | 400/800 | HALF OF A CHIP IS NOT READ | "ROM, half bad" |
| R9 | 400/800 | AN UNKNOWN CHIP ANSWERS AT $xxxx | "ROM, unknown" |
| R10 | 400/800 | A KNOWN CHIP READS UNSTABLE AT $xxxx | "ROM, unstable" |
| X1 | XL/XE | OS CHIP: ADDRESS LINE A11, A12 or A13 | "ROM, address line, twelve" |
| X2 | XL/XE | OS CHIP: DATA LINE Dn | "ROM, data line, three" |
| X3 | XL/XE | OS CHIP: LOW 8K UNSTABLE OR EMPTY | "C, D, unstable" |
| X4 | XL/XE | OS CHIP: BAD IN ONE PART | "ROM, half bad" |
| X5 | XL/XE | OS CHIP: UNKNOWN, OR DAMAGED ALL OVER | "ROM, unknown" |
| X6 | XL/XE | OS CHIP: READS DIFFERENTLY EACH TIME | "ROM, unstable" |
| I1 | all | PIA BAD. THE RAM ROWS CAN'T BE TRUSTED / ANY KEY STILL RUNS THE TESTS | "P I A, bad" |
| M1 | 400/800 | NO RAM BOARD ANSWERS | "no RAM" |
| M2 | all | BANK 1, ZERO PAGE OR STACK BAD | as now: "bank one bit four bad", "zero page bad" |
| M3 | all | THE SAME BIT BAD IN EVERY BANK | "RAM, data line, three" |
| M4 | all | BANK 2 OR 3: BITS BAD | as now |
| A1 | all | ANTIC BAD | "antic, bad" |
| G1 | all | GTIA BAD | "G T I A, bad" |
| K1 | all | POKEY BAD | "pokey, bad" |
| Z1 | all | ALL FOUR CHIPS READ BAD | "chips, bad" |
| W1 | all | OS ROM: NOT ATARI'S, OR A MIXED SET | "ROM, not atari" or "ROM, wrong set" |

Every spoken finding then ends with "R T F M".

### How a finding is spoken

Mike: keywords only, and all end in "rtfm".

- After the page: the keywords, then the clip **"R T F M"**, spoken as
  letters. Nothing else.
- **"Finding" means the round's one finding (my call).** The result lines
  before it keep their short phrases ("E, unstable"; "pokey, bad")
  with no closing clip, so it is heard once a round.
- The pass page says "dead test pass, press a key": no closing clip.

### How a finding is shown

A ready-made page: a display list in ROM that points at each line where
it lies. ANTIC draws it by itself; the CPU only watches the keys and the
timer. No frame kernel, no RAM.

```
 A8 DEAD TEST            FINDING

 $E000 CHIP IS IN THE MATH SOCKET
 MATH CHIP LIKELY IN AN OS SOCKET

 RTFM  R4

 ANY KEY=GO ON
```

- **The finding, then `RTFM` and the guide's section code** (Mike). No
  steps on the screen: the guide has them **(my call)**.
- Background: dark blue **(my call)**. The pass page is green.
- It stays about 6 s, then it is spoken with the screen dark, then the
  next round.
- **No stepping.** There is one page. SELECT starts the round again.

### The guide's sections

The user guide gets a chapter, "What the dead test found", with one
section for each code above, and one more that the cartridge cannot name:

| Section | For |
|---|---|
| **N0: nothing happens at power-on** | the cartridge never starts: no picture and no sound from the dead test |
| C1 ... W1 | each finding in the table above (27 sections) |

Every section has the same shape:

1. What the dead test read, and what that proves and does not.
2. The steps, in level order. The build's check on the source keeps the
   order.
3. What to expect on the next run.
4. **Where to read more** (Mike, 2026-11-26: "keep urls for citing, also
   useful for diagnostic so reference the site list in the diagnostic
   explanation where applicable"): the manual, schematic or page that
   backs a step, with its figure or page, from the guide's sources list.
   That list keeps every URL of docs/design/atari-rom-sockets.md's
   "Sources" (the service manuals, schematics and parts lists). A section
   cites only where a source really helps the step; it never cites for
   the sake of it.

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
| 6 | OPEN | 400/800: the ROM board. The $F000 chip (C014599 †) must be in A401 or A403 (ROM F or ROM E), pressed home, the right way round. The cartridge cannot start without it |
| 7 | OPEN | Rev A: the $E000 chip too |
| 8 | OPEN | XL/XE: the OS chip, if socketed, pressed home |
| 9 | METER | 5 V at the OS chip and the CPU |
| 10 | PART | Last: a known good $F000 chip or OS chip |

Hardware details marked † must be checked against the service manual
before the text is final.

### The sockets screen (one for every machine)

Mike: sockets are named by the labels printed on the board, and one
screen lists every machine's, instead of a page for each machine.

- One ready-made page, the same in both cartridges. It follows the page
  of any ROM finding.
- Its lines come from `docs/design/atari-rom-sockets.md`, now complete:

```
 ROM SOCKETS, AS PRINTED ON THE BOARD

 400    A105 MATH  A104 $E000  A103 $F000
 800    A402 MATH  A403 $E000  A401 $F000
 600XL  U3   OS
 800XL  U5   OS            XE     U5  OS
 1200XL U12  $C000,$D800   U13 $E000-$FFFF
 XEGS   U7   OS, BASIC AND GAME IN ONE
```

- A finding's page and its guide section name a socket the same way:
  "A402 (ROM D)".
- `mktree.py` reads the labels from one table in `tree.txt`; a build
  check compares that table with the document's.

### Where to read more

Mike: every guide section cites its sources, from a sources list that is
kept current.

- The user guide gets a **sources list**: every URL in
  `docs/design/atari-rom-sockets.md`'s "Sources" (the service manuals,
  schematics, parts lists), each with a short name.
- Each section ends with "Where to read more": the manual or schematic
  that backs a step, with its figure or page, by that short name.
- A section cites only where a source really helps the step.
- `mktree.py` stops the build when a section cites a name that is not in
  the list, and when a pin or part number in a section has no citation.

### I1: the PIA, written out

What it read: DDRA and DDRB did not give back what was written to them.

What that means: the dead test keeps the RAM test's results in the PIA.
With the PIA bad, the zero page, stack and bank rows on the screen are
not the RAM's results: ignore them. The RAM may be perfectly good.

| # | Level | Step |
|---|---|---|
| 1 | LOOK | Press a key: the tests still run. The first is the RAM test, which does not use the PIA: its result is the one to trust for the RAM |
| 2 | LOOK | Expect the joystick and paddle tests to fail, and on an XL/XE the self-test ROM and BASIC not to be found: those go through the PIA |
| 3 | LOOK | Unplug everything from the joystick ports. Run again |
| 4 | OPEN | Power off. Find the PIA (the sockets screen's source list names it for each machine †). If it is in a socket: notch, bent pins, press it home |
| 5 | METER | 5 V at the PIA's supply pins † |
| 6 | PART | Last: a known good PIA |

A click from a cassette recorder while the dead test runs can come from
a bad PIA too.

### What every UNSTABLE section says, in this order

R1, R2, R5, R6, R10, X3 and X6 share their first steps (Mike's order):

| # | Level | Step |
|---|---|---|
| 1 | OPEN | Power off. Find the ROM chips for that range (the sockets screen names them: on an 800, A402, A403, A401) |
| 2 | OPEN | Is there a chip in each socket? Is each chip in the socket its label says? Two chips that answer in one range read unstable |
| 3 | OPEN | Each notch the same way as the others. No pin bent under or out of the socket |
| 4 | OPEN | Press each chip home |
| 5 | METER | 5 V at the chip's supply pins † |
| 6 | PART | Last: the chip itself. A known good one, once |

Each section says first: the cartridge is running, so the bus and the
motherboard are working well enough; look at these chips.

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
| 3 | OPEN | The math chip goes in A402 (ROM D). The other two go in A403 (ROM E) and A401 (ROM F); they read the same either way round |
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
| half bad, disturbed, okay | lines ("unstable" is there already) |
| address line, data line, eleven, twelve, thirteen | the XL/XE findings |
| cartridge, RAM, chips | C1, "RAM pass", M3, Z1 |
| press a key | the pass page |
| R T F M | the closing clip |

17, with the 32 there are: 49. The phrases share today's node space
while they fit (216 of 243 nodes used); past that, a second speech bank
with its own space.

### The bank budget (8 Mbit)

Re-based on the cartridge as it stands with the words packed (the
working tree as this is written; to be read again from
`build/ridbanks.asm` when the plan is made).

A 2K chunk is 22.5K of chain: 3 banks if 683 ROM bytes fit a bank with
the two 256-byte tables, else 4. Today's layout holds about 672, so the
budget takes 4. Each chunk starts at a bank's start, because a bank has
one entry.

| Banks | Now | Tree build |
|---|---|---|
| the suite | 5 | 5 |
| the dead test's own | 5 | 5 |
| line, page and speech banks | 12 | about 16 |
| read banks | 66 (CRC-8 chains, with the machine test's 5) | 28 (CRC-16 chains: 7 chunks x 4; 21 if 3 fit) |
| the double reads | 0 | 3 to 4 |
| words, one voice (32 now, 50 then) | 26 | about 40 |
| free | 14 | about 30 |

- **A second set of chains** (the fallback for the state rules) takes 21
  to 28 of the free 30.
- **The words stay one voice, 4-bit, 15.7 kHz** (Mike), as built: 26
  banks for today's 32 words, so about 40 for 50. Two voices would be
  about 80 banks and do not fit beside the chains; they are noted under
  "Later turns" only.
- Test 1's self-check of the dead banks covers about 53 code banks
  instead of 83.

## The 16K standalone

Mike: the standalone becomes a 16K standard cartridge, with the no-RAM
ROM check and chip checks, on screen, no speech. Everything below that he
has not said is **(my call)**.

### What it is

- A standard 16K cartridge at $8000-$BFFF, no banking: a `.car` and a raw
  `.rom` for two 8K EPROMs or one 16K.
- It starts as the dead test does (the diagnostic flag at $BFFD).
- The same round: the RAM test, the RAM screen with its beep code, the
  ROM lines, the four chip lines, the finding's page. Round after round.
- **No speech. No hand-over:** it has no suite to go on to, so no key
  goes on. SELECT starts the round again; OPTION turns the screen off
  while held.
- **Bank 3 ($8000-$9FFF) is not tested** (Mike): a generic 16K cartridge
  cannot switch itself off, and it sits there. Its row says `CARTRIDGE
  HERE`. The 8 Mbit MaxFlash can switch off, and tests it.

### Its reader

154K of chains cannot fit, and a looped CRC-16 needs a fourth register.
So: **a looped CRC-8, worked out bit by bit**, as designed before the
CRC-16 decision:

```
        eor chunk+page,y     ; A = CRC, Y = the byte
        asl / bcc +2 / eor #$07      (8 times)
        iny / bne
```

- A = the CRC, Y = the byte, **X free**: it carries what the rules need
  from chunk to chunk. No flags trick is needed here.
- No RAM, no stack, no zero page: `eor abs,y`, `asl`, `bcc`, `eor #`,
  `iny`, `bne`, and compares against tables in the cartridge.
- About 46 bytes of code a page: 2.6K for the 14K, one polynomial ($07).
- About 61 ms a chunk.

**One CRC-8 a chunk, and chips recognised whole.** A second polynomial
would cost another 2.6K. Instead:

| Chip | Recognised by | Bits |
|---|---|---|
| a 400/800 $E000 or $F000 chip, at home or in the math socket | both its halves, in order | 16 |
| the math chip (2K) | its chunk, with a second polynomial ($1D) for this chunk only (0.4K) | 16 |
| an XL/XE image | all seven chunks | 56 |

So the 16K has no `IS <half>` line for a single half that shows
somewhere odd: 8 bits would call junk a chip one time in ten. A whole
chip in the wrong place is still named.

**Its tables** come from the same `roms.txt` by `mkromid.py`: the CRC-8
of each half and chunk (about 0.5K).

### Its screen

With no RAM a line cannot be put together from pieces, and the 8 Mbit's
ready-made lines (one for every chip and result) are about 10K. So a ROM
line on the 16K is **three short rows** from small tables: the chip
(`OS $E000`), the name (`REV B NTSC`), the result (`PASS`). About 2.5K.

If the space runs short, a replacement OS shows as `NOT ATARI` without
its name.

### Its findings

The same walk, the same findings, the same codes. A finding's page is
what the 8 Mbit's is, without the words:

```
 A8 DEAD TEST            FINDING

 $E000 CHIP IS IN THE MATH SOCKET
 MATH CHIP LIKELY IN AN OS SOCKET

 RTFM  R4
```

The finding and `RTFM` with the section code are enough: the steps are
in the guide for both cartridges. The same `tree.txt` makes both.

### Its stability check

The same check as the 8 Mbit's: every chunk, the whole 2K read twice,
page by page. X is free in it, as in the 16K's reader, so the 16K's state
in X is not disturbed.

- Time: about 0.12 s a chunk.
- Code: about 0.8K a chunk, 5.6K for the seven. **That does not fit the
  16K** (see "Its room").
- **Mike (2026-11-27): "If 16k can do the 2k then do it, if space is that
  tight we might need to have fable review to tighten it and keep it
  running ram free."** So the 16K gets the full 2K read twice. The order
  of attack:
  1. **The fuller check for nothing:** the 16K's reader already takes a
     CRC-8 of each whole chunk. Running that same code twice and
     comparing checks the whole 2K at no cost in code; X holds the 16K's
     state there, so the plan must find where the state waits meanwhile
     (the flags, or a code path per state).
  2. **If it still doesn't fit:** a Fable review pass whose only job is to
     tighten the 16K's new code (shared routines, tables, text) while
     keeping it RAM-free and passing `--static`. This is new code, so
     tightening it is allowed; v0.15's tested code is still not
     byte-shaved.
  3. **Only if both fail:** one page read twice per chunk (about 0.7K for
     the seven, 15 ms a chunk), the earlier fallback, and Mike is told.

### Its room

| Piece | About |
|---|---|
| today's standalone (the RAM test, its screen, the beeps, the font) | 7.8K |
| the looped reader | 3.0K |
| the stability check, one page a chunk | 0.7K |
| the CRC-8 tables | 0.5K |
| the ROM lines' rows | 2.5K |
| the chip checks (in registers, as the 8 Mbit's) | 1.5K |
| the rules and the walk | 1.0K |
| the findings' pages (27, two lines each) | 2.1K |
| the sockets screen | 0.5K |
| **total** | **19.7K of 16K** |

That is nearly 4K over before any work. Where it comes back from, in the
order Mike agreed:

| Cut | Saves |
|---|---|
| the findings' second lines | 1.0K |
| the replacements' names (every replacement shows as `NOT ATARI`) | 0.6K |
| bank 3's rows and its part of the RAM test (it is not tested) | to be measured |
| the one sockets screen in place of per-machine wording in the findings | already counted |

The plan measures today's standalone and each piece first; these figures
are estimates.

## State and bits

No flow state in a chip under test. What today's build keeps in the PIA,
and where it goes:

| State | Today | Tree build |
|---|---|---|
| which line is on the screen | Y | Y, as now |
| "the inputs were seen up" | PACTL bit 1 while words play; Y bit 7 on the RAM screen | Y bit 7, inside one line or page only. A phrase never starts with an input held, so a press that stops a word is fresh by itself |
| "a key stopped the word" | PBCTL bit 1, set by the player | the player hands back node 1, as it already does. The bit goes |
| "in the lines, not the RAM screen" | PACTL bit 1 | gone: every phrase, the RAM screen's too, goes through the one speech bank |
| the phrase's node page (which 256 nodes) | PACTL bit 4 and PBCTL bit 4 | **the overflow and decimal flags**, set before the first word. The word player must not touch them: it uses no `bit`, `adc`, `sbc`, `clv`, `sed` or `cld`, and the static check proves it |
| the line to show again for the 3 s hold | the node page and the turn's end node | **worked out again:** the turn's bank is entered a second time, marked "hold" in Y; it reads, shows the line 3 s, and does not speak |
| the RAM results | DDRA, DDRB, the two bit 0s, S | the same. They are data. They are read for a decision only when the PIA check has just passed; with the PIA dead they are not read, and a fresh press goes on |

- PACTL and PBCTL are only ever written with bits 5, 4 and 3 set (the
  cassette motor off, the SIO command line idle). Bit 4 is never cleared
  again, so the hold no longer rests on it.
- **With no PIA at all** (`--nopia`, the bus varying): every line still
  shows and is spoken, because nothing about the words is in the PIA any
  more. The RAM rows cannot be trusted and the PIA line says `BAD`;
  the finding is I1; a fresh press still goes on to the tests.
- A PIA whose bit 4 is stuck at 0 strobes its CA2 line (the cassette
  motor) when port A is read. Software cannot stop that. It is not a
  fault of the loop; I1's guide section mentions the click.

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
| **A** | **Unrolled CRC-16 chains, one set, state in the CRC and three flags (chosen; CRC-16 is Mike's)** | one pass; 16 bits; the ROM map's checksum; fast (0.12 s for 14K) | 21-28 banks; no free register, so the flags carry the state: 8 states a chunk's end, just enough |
| B | CRC-16 chains, and a PIA bit or two for the state | simpler ends | the flow would hang on the PIA, which may be the dead chip |
| C | CRC-16 chains, a set for each asker | no state to carry | several times the banks; does not fit |
| D | A looped bit-by-bit CRC-8, X free | tiny; state in X | two passes; 8-bit tables; Mike chose CRC-16. It is the 16K's reader |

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
| **b** | **Keywords and "R T F M"; the steps in the guide (Mike)** | short rounds; one place for the steps; pictures possible | the user needs the guide |
| c | A code only | smallest | says nothing by itself |

## Testing

### Simulator: the models

`tools/sim.py` has the math socket at $C000-$DFFF already. Still needed
(changed separately; this design changes no file):

| Model | What |
|---|---|
| an EPROM-style chip | answers wherever its socket is selected |
| XL/XE: part of the OS chip not answering | `EMPTY` and X3 |
| a 16K standard cartridge at $8000-$BFFF | the standalone |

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
| an empty socket that varies (`--emptyread noise`) | `UNSTABLE` on its line |
| an empty socket that reads steady (`--emptyread ff`, `addr`) | ODD: `EMPTY` or `UNKNOWN CHIP HERE` |
| a listed chip with one bit flaky in one page (`--romflaky`), each page of each chunk in turn | `UNSTABLE`, never `PASS`: all 8 pages are compared |
| an unlisted dump in a socket | `UNKNOWN CHIP HERE`, finding R9 |
| each chip made to fail; all four at once; the PIA dead | its finding; Z1; the round still goes round |
| RAM faults: each bank, one bit in all banks, none | M1-M4 |
| the keys: a fresh press in each part of the round, RAM good and bad; each input held from before | goes on only when it should |
| S, DDRA, DDRB and the two bits, read at the end of every line and page | unchanged since the RAM test |
| `deadtest.py --static` over every new bank | no RAM, zero-page or stack instruction |
| every finding's page read from the screen; its phrase heard | its lines, ending `RTFM` and the code; its keywords, then "R T F M" |
| the machine test with a chip's data at $C000 on a 400/800 | still a 400/800 |

### What Mike's 800 has shown, and what is still needed

| Reading | Status | Decides |
|---|---|---|
| the $E000 chip in the math socket reads at $C000-$CFFF | **shown** | the math socket's range; `IN THE MATH SOCKET` |
| an address no chip answers: `BITS VARY 0-7` | **shown** | an empty socket on a 400/800 is UNSTABLE |
| an empty $C000-$CFFF varies too | **shown** | the machine test cannot rest on $C000 |
| the machine starts with the vector in a fight | **shown** | a fight is not a clean AND |
| what $F800-$FFFF reads with the math chip in an OS socket: does it differ from an empty address? | open | whether `LIKELY IN AN OS SOCKET` can become certain |

The open reading changes no rule, only one word. No chip is moved to get
it: it waits until the chips are that way round for another reason.

The XL's $FF comes from Altirra's help, not from a reading. It stays
**unverified**; the rules do not lean on it.

### How vacuity is avoided

Each check is shown failing on a build broken on purpose, once, before it
is trusted:

| Broken build | Checks that must fail |
|---|---|
| one table entry changed (a listed half's CRC-16, low byte) | that ROM's lines |
| one byte's copy left out of a chain | every ROM line |
| a state's flag not set before a chunk (the carry, say) | the lines and findings that pass through that state |
| the decimal flag left set on the way out | the build's static check (no `adc` or `sbc` may follow a chain with it set) |
| the $C000 chunks not read on a 400/800 | arrangements 3 and 6 |
| `OS $D800`'s rules 3 and 4 swapped | arrangements 2, 3 and 4 |
| the MOVED rule removed | every EPROM swap |
| the outcome table shifted by one | every finding check |
| "R T F M" left off one phrase, or `RTFM` off one page | that finding's phrase check |
| a guide section removed | the build itself |
| the fresh-press rule dropped | the held-input checks |
| the RAM-good test inverted | the go-on checks, both ways |
| a `pha` put in a line bank | the static check |
| the PIA check not putting DDRA back | the storage check |
| the stability check's second read left out | the flaky-chip checks, and the empty socket that varies |
| the stability check stopped after the first page (8 Mbit) | the flaky-chip check for pages 2 to 8 |
| the check's polynomial constant changed in one of its two loops | every line: nothing is steady |
| a chain entered for a chunk the check found unsteady | the varying-socket checks |
| the machine test resting on $C000 alone | an 800 with $C000 varying, and one with a chip's data there |

The list of broken builds and what each failed is kept with the plan's
ledger.

Then Mike, on hardware. His 800 as it stands is the first real test of
R4.

## Held items from earlier reviews

**Absorbed by the tree build** (each has a check in its phase):

| Held item | Where it is settled |
|---|---|
| A stuck SELECT or stick-down sends the no-RAM loop to the tune every turn (`turn.asm` `rd_s`) | "Going on": SELECT is a fresh press. Phase 1 |
| No PIA with good RAM: `sd_ff` reads PBCTL/PACTL bit 1 set on a floating bus and hands over | "Going on": only a fresh press, seen on POKEY or GTIA, goes on; the two bits go. Phase 1 |
| The no-PIA paths rest on the bus reading a fixed $D3 | the constraint, and `--nopia` with a varying bus in every phase's checks |
| A PIA with bit 4 stuck at 0 strobes CA2 on the port A read | "State and bits": bit 4 is never cleared again; the rest cannot be helped in software. Phase 1 |
| Dead bytes: the `romcrc8` table in the 8 Mbit show bank | removed with the old ROM phase. Phase 3 |
| Dead bytes: the `NEEDRAM` line in the standalone | removed when the standalone is rebuilt. Phase 5 |
| The standalone's keys row says `ANY KEY=GO ON` though no key goes on | the 16K's keys row. Phase 5 |

**Out of scope here** (they stay on the ledger for the final review):

- `boot.asm`'s extended-RAM probe reading "extended" when $4000 does not
  hold a byte; the tapes' `gameread`/`basread` writing over `PBSAVE`.
- Test 1's XEGS game check: the eight looks are not a steadiness test;
  the results page's corner with an unknown OS.
- The suites' timing-tight checks (`rid-held-*`, `rid-select`): the tree
  build re-measures every window it moves, and replaces these checks
  with its own.
- The user guide's small wording items from the ROM identification's
  review; the release's README and CHANGELOG entries.
- The RAM chip map.

## Implementation phases

A plan can be written straight from this. Every phase ends with a build
that is deployed to `_diag` **before** it is called done, because Mike
tests each one on his 800 and 800XL. Every check is in the suites' style
(`tools/deadtest.py`: an image, the simulator's options, what must be on
the screen or heard and when), is shown RED on the build before the
phase, and all suites run at once (`tools/allsuites.py`). The static
check covers every new bank in every phase. The docs change in the same
phase as the behaviour.

### Phase 1: the loop for every case (today's lines)

**Goal.** The flow, with nothing new read: every machine goes round the
RAM screen, today's ROM lines and the four chip lines; a good machine
loops until a fresh press; no flow state in the PIA. Mike can test it on
his 800 the same day: RAM boards in, it must loop and speak, and a key
must go on to the tests.

| | |
|---|---|
| Files | `src/deadtest/show.asm`, `stageb.asm`, `main.asm`, `framemac.asm`, `romid/turn.asm`, `romid/rspeak.asm`, `romid/common.asm`, `speak.asm` (and the packed word player), `tools/build.py`, `tools/deadtest.py`, `tools/sim.py` (the varying bus with `--nopia`), `docs/USER-GUIDE.md`, `docs/DEVELOPMENT.md` |
| Depends on | the word packing (04e0a9f) and the 15 s pass being in |
| Not run any more | the RAM-based second stage (`stagea.asm`, `ramcode.asm`, `chips.asm` stay in the tree until phase 3 removes their banks) |

Checks:

| Check | Proves |
|---|---|
| good RAM, good ROM, no key, 150 s | the round comes round at least twice; never hands over |
| good RAM: a key, START, fire, each pressed in the RAM screen, in a line, during a word, in the hold | hands over each time |
| good RAM: each of those held from power-on | never hands over; every line still shows |
| SELECT held from power-on; stick down held | every line still shows (RED today) |
| no RAM: every press | never hands over |
| bank 1 good, bank 2 bad | loops, and a key goes on |
| `--nopia` with good RAM, the bus varying, no key, 150 s | never hands over (RED today); every line shows and is spoken; `PIA BAD` |
| `--nopia`, the bus varying, RAM good and RAM bad: a fresh key, START, fire | hands over each time; a key held from power-on does not |
| the PIA holding, RAM bad: a fresh key | never hands over (the PIA check passed, so the RAM results count) |
| `--nopia` with no RAM, the bus varying | the same, and no XL/XE line on a 400/800 |
| a pass | each line 3 s after its words; the pass held 15 s in all, as built (it moves to the pass page in phase 4) |
| PACTL and PBCTL, every write in the run | bits 5, 4 and 3 set |
| S, DDRA, DDRB and the two bit 0s at the end of every line | as the RAM test left them |
| the word player's code | no instruction that changes the overflow or decimal flag |

Deploys: `diag-cart-8mbit` (`.bin` and `.car`).

**As built (the loop: the flow-first plan's Task 2,
`docs/superpowers/plans/2026-12-01-flow-first.md`, which supersedes the
tree's phase 1 plan for it).** Every round runs the RAM test (stage B),
then, unlike this phase's table, stage A where a page passed (its CRC32
screen kept: Mike's answer F3, "keep stage A's CRC screen"; the no-RAM
ROM lines still run only with no good page), the console bank's lines and
the show bank (or SPKBK with POKEY out), then the next round: `DEADBK`'s
phase with Y = 0 is `round` (`main.asm`, the cold start's code), reached
from a pass's hold's last part (`show.asm`'s `ph_n`), a fault's quiet
(`rn_e`), the speaker's code (`spkbank.asm`'s `spk_end`) and the ROM
phase's end (`romid/common.asm`'s `RIDEND`). A pass is held 15 s each
round, reads the keys as a fault does, and its row 22 says `ANY KEY=GO
ON ...`; a good machine loops until a fresh press. Not yet as this phase
has it: the PIA's flags (stage A's `R_ROMBAD` and the PIA-good round's
PACTL/PBCTL bits stay until the plan's Tasks 4-9), stuck inputs (Tasks
13-15). Round times in the simulator, `DEADBK` to `DEADBK`: a pass 17.44 s
(an XL/XE 18.19 s), bank 2 D4 17.84 s (18.57 s), POKEY out 18.13 s
(18.99 s), no RAM 49.69 s (55.82 s). With the PIA's A1 broken from
power-on and no RAM the PIA is named every round where the empty bus
varies or reads $FF (D3's FX12 named it once, then a still screen); an
A1 that lets go in a pass's hold darkens the screen, one note held (the
plan's Task 13). Checks: `loop-good`, `loop-noram`,
`loop-b2d4`, `loop-late-b2`, `loop-late-a0`, `go-pass-key` (each with
`-xl`); `show-pass` (the hold, then the next round).

### Phase 2: the CRC-8 double read

**Goal.** Every 2K chunk a chip belongs in is read twice, on today's
lines: a region that is not steady says `UNSTABLE` and never `PASS`.
Mike can test it with a chip out: its line says `UNSTABLE`.

| | |
|---|---|
| Files | new `src/deadtest/romid/steady.asm`, `romid/logic.asm`, `romid/turn.asm`, `src/deadtest/romtext.txt` (through `tools/mkromid.py`), `tools/build.py`, `tools/deadtest.py`, the docs |
| Depends on | phase 1 |

Checks:

| Check | Proves |
|---|---|
| every listed ROM | still `PASS` or its name; the round's time, measured |
| `--emptyread noise` on each socket | `UNSTABLE` |
| `--romflaky` on one bit in each of the 8 pages of each chunk, in turn | `UNSTABLE`, never `PASS` |
| the second read left out (a broken build) | the two above fail |
| the dark time of each line | measured, and in the user guide |

Deploys: `diag-cart-8mbit`.

### Phase 3: CRC-16 chains and the new ROM lines

**Goal.** The 2K chunks named by CRC-16; the 400/800's three chip lines
with the board rules; the XL/XE's four rows; the old CRC-8 chains and the
second stage's banks gone. Mike can test it on his 800 as it stands and,
when the chips are that way round again for his own reasons, on the math
chip in an OS socket.

Step one is on paper and in Python, before any assembly: **a model of
the state rules** (`tools/treemodel.py`): every placement of the three
chips, every unsteady pattern and every listed ROM, run through the
askers, the start values and the tables; it must give each line and
finding of this document, and it reports the most flag values any chunk
end needs. If it needs more than 8, the fallback (a second set of
chains) is taken then, not later.

| | |
|---|---|
| Files | `tools/mkromid.py` (the CRC-16 tables; `crc16` shared with `tools/build.py`), `tools/mkrread.py` (the chain generator, 11 bytes a ROM byte, chunks at bank starts), new `tools/treemodel.py`, `src/deadtest/romid/logic.asm` (the chunk ends), `romid/turn.asm`, `romid/common.asm`, `romtext.txt`, `src/common/roms.txt` (read only), `tools/build.py` (the bank list; `stagea.asm`, `ramcode.asm`, `chips.asm`, `romcrc8.asm` leave the 8 Mbit), `tools/deadtest.py`, the docs |
| Depends on | phase 2 |

Checks: those under "Testing" for the lines: every listed ROM; every
other dump never `PASS`; the 14 placements that can start, under every
empty model and both fight models; the 20 that cannot; EPROM-style
swaps; each made-up XL/XE fault; an unlisted dump in a socket; the
machine test with a chip's data at $C000; `mkromid.py --check`'s
distinctness rows; the model's lines against the built cartridge's for
every case; the decimal flag clear at every exit.

Deploys: `diag-cart-8mbit`.

### Phase 4: the tree

**Goal.** The walk, the findings' pages ending `RTFM` and the code, the
sockets screen, the spoken keywords and "R T F M", the pass page, and
the user guide's chapter with its sources list.

| | |
|---|---|
| Files | new `src/deadtest/tree.txt`, new `tools/mktree.py`, new `src/deadtest/romid/walk.asm` and `page.asm`, `romid/rspeak.asm`, `src/deadtest/words/words.txt` (18 new words), `tools/mkwords.py`, `tools/build.py`, `tools/deadtest.py`, `docs/USER-GUIDE.md` (the chapter "What the dead test found", N0, 27 sections, the sources list), `docs/DEVELOPMENT.md` |
| Depends on | phase 3; `docs/design/atari-rom-sockets.md` |

Checks: each finding reached by its fault and by no other (the table
under "The findings"); its page's lines, ending `RTFM` and its code; its
keywords heard, then "R T F M"; the sockets screen after a ROM finding
and not after another; the combinations (all four chips, one bit in
every bank, no RAM board, the PIA); the pass page 15 s in all from first showing to the next round, "dead test pass,
press a key"; `mktree.py`'s own stops (a finding with no section, a
section out of level order, a banned word, a citation not in the sources
list), each shown stopping the build.

Deploys: `diag-cart-8mbit`.

### Phase 5: the 16K standalone

**Goal.** The same round and findings on a standard 16K cartridge, on
screen, no speech, with the looped CRC-8 reader and the full 2K double
read.

| | |
|---|---|
| Files | `src/deadtest/main.asm` and `show.asm` (the `STANDALONE` build, now 16K), new `src/deadtest/romid/loopread.asm`, `tools/mkromid.py` (its CRC-8 tables), `tools/mktree.py` (its pages), `tools/mkcar.py` (a 16K `.car` and `.rom`), `tools/sim.py` (a 16K cartridge at $8000-$BFFF), `tools/build.py`, `tools/deadtest.py`, the docs |
| Depends on | phase 4 |

Checks: the 8 Mbit's line and finding checks, on the 16K image, less
speech and going on; bank 3's row says `CARTRIDGE HERE`; no key goes on;
the image is 16,384 bytes with its room measured and printed by the
build; if the double read had to drop to one page, the build says so in
its output and the guide says so.

Deploys: `diag-deadtest` (`.car` and `.rom`).

### Phase 6: later turns

Each is its own small phase, after Mike has run the others on hardware:
the XL/XE self-test ROM as a fifth row; the A0-A10 tables; the inputs
turn; the life sign. Two-voice words only if room ever appears (Mike
chose one voice).

## Calls I made (Mike to check)

1. The RAM test runs again every round.
2. The state rules: steady first, a miss ends the reading, the CRC
   carries what was found, the flags carry who is asking; a model proves
   it before assembly; a second set of chains is the fallback.
3. The stability check's polynomial is $07.
4. On a 400/800, $C000 and $C800 are double-read only when the `OS
   $E000` line needs them.
5. The pass's 15 s applies to the pass page, every round.
6. A ROM line's `PASS` is as now; `OK HERE` is new for a good part of a
   bad XL/XE chip.
7. `NOT THERE` becomes `UNSTABLE` (not steady) or `UNKNOWN CHIP HERE`
   (steady, unlisted).
8. No "two chips at once" entries in the tables.
9. One walk a round; one finding, the first in dependency order; "R T F
   M" once a round.
10. The spine's order, with the cartridge's own check first.
11. A finding's page is the finding and `RTFM` with the code; no steps,
    no stepping; dark blue, the pass page green.
12. The finding codes, the tree's source format and its build checks.
13. No flow state in the PIA: the node page in two CPU flags, the hold's
    line worked out again, the key bits gone.
14. With the PIA dead, a fresh press hands over with no look at the RAM
    results and no RAM probe of its own; the suite's RAM test is the
    judge.
15. SELECT and stick-down count only as fresh presses.
16. The 16K: one CRC-8 a chunk with chips recognised whole; lines as
    three rows; no key goes on.
17. The life sign is optional.

## Questions for Mike

None open. The last three were answered (one voice; a dead PIA does not
block the tests; the XL/XE's four rows on one screen) and are in "What
Mike has decided since".
