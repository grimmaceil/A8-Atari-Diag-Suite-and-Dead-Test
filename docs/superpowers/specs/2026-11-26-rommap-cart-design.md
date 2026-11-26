# ROM map cartridge: what a machine reads, page by page

Design, 2026-11-26. Short design (a small, separate tool).

## Why

Mike's 800 (no RAM, the math chip and the $E000 chip swapped) showed
UNKNOWN, UNSTABLE, UNSTABLE where he expected PASS, SWAP, SWAP. The 800's
ROM board schematic (Atari 400/800 Service Manual, Fig 4-10) explains it:

- Every ROM socket gets A11 on pin 18 and A12 on pin 21. Pin 20 is S6 for
  the $D800 socket and S7 for the $E000 and $F000 sockets (as read from the
  scan).
- Each Atari mask ROM decides in its mask what pins 18 and 21 mean:
  - the math chip (C012399) answers only with A11 and A12 high;
  - the $E000 chip (C012499) takes A11 on pin 18 and answers only with A12
    low;
  - the $F000 chip (C014599) answers only with A12 high.
- So, in Mike's 800 as it is:
  - $D800-$DFFF: no chip answers;
  - $E000-$EFFF: no chip answers;
  - $F000-$F7FF: the $F000 chip alone;
  - $F800-$FFFF: the $F000 chip and the math chip both answer (they fight).

The dead test told the truth. What we don't know is what a real 800
reads where no chip answers: the dead test expects NOT THERE, the 800 gave
UNKNOWN and UNSTABLE. Mike doesn't want more chip swapping. So this tool
measures the machine as it stands, with one RAM board put back in its slot
(a board, not a chip).

This is the first step toward Mike's bigger aim: the dead test as a
**diagnostic tree**. It turns what it reads into what to check ("no chip
answers at $E000: is a chip in the $E000 socket, seated, the right way
round?"). The tree needs to know what each fault really reads like on the
hardware, and this tool measures that.

## What it does

A separate cartridge build, not part of the diag:

- **Start:** like the dead test, by the cartridge's diagnostic flag
  ($BFFD bit 7). The OS's reset code jumps to the cartridge before it uses
  anything else. No OS routine is used after that, and the tool carries its
  own font (the dead test's), because the OS font may be missing (it is, on
  Mike's 800).
- **Needs:** RAM from $0000 (one RAM board) for its screen and work space.
- **Reads:** every 256-byte page from $C000 to $FFFF except the I/O chips
  ($D000-$D7FF). It reads each page several times.
- **Says, for each page, one of:**

  | Result | Meaning |
  |---|---|
  | a chip and where in it | the page matches a page of a listed ROM: the chip's name and the page's offset in it (by a per-page checksum) |
  | THE ADDRESS | every byte reads the page's own high byte (what the simulator assumes a floating bus reads) |
  | ALL $nn | every byte reads the same value $nn |
  | BITS VARY | some reads differ: which bits |
  | UNKNOWN | steady, but no listed ROM page |

- **Screen:** runs of pages with the same result are merged into one line,
  for example `$F000-$F7FF  F000 CHIP REV B NTSC` or `$E000-$EFFF  BITS
  VARY 0-7`. A pass counter shows it is still reading. It loops for ever,
  and no key is needed.

## The simulator

The simulator gets a model of the 800's ROM board:

- which chip sits in which socket (default: each chip in its own);
- each socket's selects (pins 18, 20, 21), and each chip's own selects;
- two chips answering at once: they read as the AND of their bytes, and
  optionally some bits flaky;
- what an empty read gives (the address high byte, a constant, or noise).

Checks:

- **This tool:** a normal 800 shows every page as its chip; Mike's 800 as
  modelled shows $D800-$DFFF and $E000-$EFFF as no chip, $F000-$F7FF as the
  $F000 chip, and $F800-$FFFF as unknown or varying.
- **The current dead test:** on the same model, it gives lines that agree
  with what Mike saw, for at least one choice of empty-read model.

## As found on Mike's 800

Mike ran the cartridge on his real 800 (one RAM board; math chip
C012399B, $E000 chip C012499B-01, $F000 chip C014599B). Its readings
bind over the model above and over the checks listed there.

| Step | Math socket | OS sockets | The map |
|---|---|---|---|
| 0 | $E000 chip | math chip, $F000 chip | `$C000-$CFFF  E000 CHIP REV B NTSC`, `$D800-$EFFF  BITS VARY 0-7`, `$F000-$F7FF  F000 CHIP REV B NTSC`, `$F800-$FFFF  BITS VARY 0-7` |
| 1 | $E000 chip | empty, $F000 chip | `$C000-$CFFF  E000 CHIP REV B NTSC`, `$D800-$EFFF  BITS VARY 0-7` ($F000-$FFFF not reported) |
| 2 | empty | $E000 chip, $F000 chip | `$C000-$CFFF  BITS VARY 0-7`, `$D800-$DFFF  BITS VARY 0-7`, `$E000-$EFFF  E000 CHIP REV B NTSC`, `$F000-$FFFF  F000 CHIP REV B NTSC` |
| 3 | math chip | $E000 chip, $F000 chip | `$C000-$CFFF  BITS VARY 0-7`, `$D800-$DFFF  D800 CHIP REV A/B, ANY`, `$E000-$EFFF  E000 CHIP REV B NTSC`, `$F000-$FFFF  F000 CHIP REV B NTSC` |

What they prove:

- **The math socket's select (S6) covers $C000-$DFFF,** not $D000-$DFFF
  as first taken from Fig 4-10. The $E000 chip answers where A12 is low,
  so from the math socket it shows at $C000-$CFFF. In that socket the
  math chip answers at $D800-$DFFF. The $F000 chip would answer at
  $D800-$DFFF with its upper 2K, and at $D000-$D7FF on top of the I/O
  chips (not read on the 800, not modelled).
- **An empty socket and two chips at once read the same on a real 800:**
  data that varies in every bit (`BITS VARY 0-7`), not the address and
  not a steady AND. The emulator Altirra's help agrees: a 400/800's and
  an XE's data bus floats; an XL's has pull-ups and reads $FF.
- **A normal 800 reads `BITS VARY 0-7` at $C000-$CFFF:** the math socket
  is selected there and its chip doesn't answer.

The simulator follows: `board()` selects socket D at $C000-$DFFF. Its
defaults stay `--emptyread addr --fight and` (the dead test's older
checks); a real 800 is `--emptyread noise --fight flaky`, which
`rommaptest.py`'s `map-800` and `map-mike-0` to `map-mike-3` pass.

## Builds

- A standard 8K cartridge (`diag-rommap.car`, and raw `.rom`).
- A raw 1 MB image for the 8 Mbit MaxFlash (`diag-rommap-8mbit.bin`; the
  program in bank 0).
- All are deployed to `_diag` like every build. Nothing else changes; every
  other image stays byte for byte the same.

## Approaches considered

1. **A separate RAM-using tool (chosen):** quick to build. It reads every
   page many times and shows plain facts, which is exactly what is missing.
2. **Teach the no-RAM dead test first:** what it should say for an empty
   socket depends on the very facts this tool measures. Building it first
   would guess.
3. **More chip swaps:** ruled out by Mike.

## Left to the builder (my calls; Mike can correct)

- The checksum per page: CRC-16 over 256 bytes, tables built from
  roms.txt's ROMs (the 400/800 chips and the XL/XE images).
- How many reads per page: enough to catch flaky bits in a second or two
  per pass.
- Layout of the screen lines.
