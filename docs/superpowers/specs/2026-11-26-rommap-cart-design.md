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
