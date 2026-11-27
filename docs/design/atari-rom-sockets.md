# Atari 8-bit ROM sockets: what the board says

What is printed on the board beside each OS ROM and BASIC ROM, per machine,
so the diagnostic tree can name a socket the way the owner sees it. Taken
from Atari's field service manuals, Sams Computerfacts and Jerzy Sobola's XE
schematics (sources at the end). Anything not seen in a source is marked
**(unconfirmed)**.

## The table

"Label" is the reference designator printed on the board. Atari's parts
lists write a socket as `X` + the label (`XU4` is the socket for `U4`).

| Machine | Label | What goes in it | Part numbers | Socketed? | Where |
|---|---|---|---|---|---|
| 400 | **A103** (schematic: ROM "F") | OS $F000-$FFFF, 4K | C014599 (A / B); PAL C015299 (unconfirmed which PAL number is which half) | Yes, 24-pin (parts list: sockets A103-105) | Main board ("400 MAIN"), beside the PIA (A102) |
| 400 | **A104** (ROM "E") | OS $E000-$EFFF, 4K | C012499 (A / B); PAL C015199 (unconfirmed, as above) | Yes | Next to A103 |
| 400 | **A105** (ROM "D") | Math chip $D800-$DFFF, 2K | C012399 (B) | Yes | Below A104, above POKEY (A101) |
| 800 | **A401** (ROM "F") | OS $F000-$FFFF, 4K | C014599 (A / B); PAL as the 400 | Yes, 24-pin (sockets A401-403) | 10K ROM personality board (module CA014090-01, board CA014803), in the slot closest to the keyboard. On the board: A401, A403, A402 in a row, A401 at the end away from the small chips |
| 800 | **A403** (ROM "E") | OS $E000-$EFFF, 4K | C012499 (A / B) | Yes | Middle of the three |
| 800 | **A402** (ROM "D") | Math chip $D800-$DFFF, 2K | C012399 (B) | Yes | Beside Z401 / Z403 |
| 1200XL | **U12** | "OS ROM A", 8K | C060617 (A = rev 10, B = rev 11) | Yes, 24-pin (XU12,13; board also takes 28-pin EPROMs with jumpers W11-W13) | Near the cartridge slot; white lettering |
| 1200XL | **U13** | "OS ROM B", 8K | C060616 (A = rev 10, B = rev 11) | Yes | Beside U12 |
| 600XL | **U3** | OS $C000-$FFFF, 16K (27128 pinout) | C061598 (rev 2 is C061598B); rev 1 C062024 (unconfirmed, not in the manual) | Yes, 28-pin (sockets U3,4) | Right of centre, between the cartridge slot and POKEY (U20) |
| 600XL | **U4** | BASIC $A000-$BFFF, 8K | C060302 (rev B is C060302A) | Yes | Next to U3, on the cartridge-slot side |
| 800XL | **U5** | OS $C000-$FFFF, 16K, 28-pin | C061598 (Sams: marked C061598B-22) | Yes (parts list: XU4,5; listed as 24-pin, though U5 is a 28-pin part) | Right rear, in front of the expansion edge connector; U5 is the one further from the rear |
| 800XL | **U4** | BASIC $A000-$BFFF, 8K, 24-pin | C060302 (Sams: marked C060302A-29) | Yes | Beside U5, nearer the rear edge |
| 65XE, 130XE, 800XE | **U5** | OS $C000-$FFFF, 16K | C061598B (rev 2, Sams 1986); C300717 (rev 3, later boards) | Not stated | Not determined |
| 65XE, 130XE, 800XE | **U4** | BASIC $A000-$BFFF, 8K | C024947A (rev C) | Not stated | Not determined |
| XEGS (board C100417) | **U7** | One 32K chip: OS, BASIC C, Missile Command | C101687-001 (chip in the photo: "C101687-001 (C) ATARI 1987 RP23256") | Unconfirmed; the photo shows no socket | Centre of the board, beside the cartridge connector |
| XEGS SECAM (board C100622) | **U5** | Same 32K chip | C101687 (drawn as "CO101607", a slip) | Not stated | Not determined |
| 1450XLD | not researched | | | | The only schematic found is a .zip (see "Not downloaded") |

### Does the 400 use the 800's ROM board?

No. The 400 has no personality board. Its three ROM chips sit in sockets
A103, A104, A105 on the main board. The chips are the same parts as the
800's (C014599, C012499, C012399), so the same chip can turn up under two
different labels:

| Chip | 400 | 800 |
|---|---|---|
| $F000 ("F"), C014599 | A103 | A401 |
| $E000 ("E"), C012499 | A104 | A403 |
| Math ("D"), C012399 | A105 | A402 |

### Two traps

- **800XL: U4 is BASIC and U5 is the OS.** The field service manual's parts
  list (page 5-5) has them the other way round (U4 "16K OS ROM" C061598, U5
  "8K ROM Rev B" C060302). The same manual's schematic (U5 = "16K X 8
  27128", U4 = "BASIC ROM 8K X 8"), its silkscreen (U5 is the longer,
  28-pin outline) and the Sams parts list all agree on U4 = BASIC, U5 = OS.
  The parts list is the slip.
- **600XL is the reverse of the 800XL**: U3 = OS, U4 = BASIC (parts list and
  schematic agree: U3 has A13, U4 has the 2764 jumpers).

### 1200XL: which socket is which half (unconfirmed)

The labels and part numbers are solid: the parts list, the chip drawing and
Tech Tips 18 / 18A all say U12 = C060617, U13 = C060616. Which one is the
$C000 half was not settled, because the scanned manual has no schematic:

- Our ROM list (and MAME's file names) put C060616 at $C000-$DFFF and
  C060617 at $E000-$FFFF. With the manual's labels, that makes
  **U13 = $C000 half, U12 = $E000 half**.
- The Atari Museum's 1200XL OS modification page says the opposite by
  implication: it puts the 400/800 math chip (C012399B, $D800) in U12 and an
  800XL OS in U13 after an MMU swap, which fits **U12 = lower select,
  U13 = upper select**.

The MMU itself is clear (manual Figure E; test spec C061217): pin 13 is the
lower select ($C000-$CFFF, $D800-$DFFF, and $5000-$57FF for the self test),
pin 15 is the upper select ($E000-$FFFF). What is missing is which socket
each pin goes to. A 1200XL schematic, or a look at a board, settles it.
Until then the cartridge should name both sockets together.

## Draft of the "all machines" screen

40 columns, 12 rows. Board labels only; part numbers stay in the guide.

```
ROM SOCKETS, AS PRINTED ON THE BOARD
        $E000 $F000 MATH
400     A104  A103  A105  MAIN BOARD
800     A403  A401  A402  ROM BOARD
        OS    BASIC
600XL   U3    U4
800XL   U5    U4
65XE 130XE 800XE
        U5    U4
1200XL  U12 + U13 (8K EACH, NO BASIC)
XEGS    U7 (OS, BASIC AND GAME)
400/800: BASIC IS A CARTRIDGE
```

Shorter, 9 rows, if the XE line is folded into the 800XL's:

```
ROM SOCKETS, AS PRINTED ON THE BOARD
       $E000 $F000 MATH
400    A104  A103  A105  BASIC: CART
800    A403  A401  A402  BASIC: CART
       OS    BASIC
600XL  U3    U4
800XL, 65XE, 130XE, 800XE:  U5    U4
1200XL U12 + U13 (TWO 8K), NO BASIC
XEGS   U7 (OS, BASIC AND GAME IN ONE)
```

(The 800XL/XE row is 37 columns; every row fits in 40.)

## Unconfirmed

- 1200XL: which of U12 / U13 holds $C000-$DFFF (see above).
- 400/800 PAL: which of C015199 / C015299 is the $E000 chip. The manuals
  seen list only the NTSC numbers; the pairing above follows the order in
  our ROM list.
- XL OS rev 1 part number (C062024): not in any source read here.
- 65XE / 130XE / 800XE: whether U4 and U5 are socketed, and where they sit.
  The schematics give only the labels.
- XEGS: whether U7 is socketed. One board photo shows the chip with no
  visible socket.
- The 130XE Sams sheet lists U5 as C061598B (rev 2); C300717 on later boards
  comes from the Sobola manual's self-test notes, not from a parts list.
- "Where" for the 600XL and 800XL is read off the silkscreen figures, which
  don't mark front or rear; the cartridge slot and connectors were used to
  orient them.
- 1450XLD: not researched.

## Sources

| Document | Where in it | URL |
|---|---|---|
| Atari 400/800 Home Computer Field Service Manual, FD100001 rev 02, May 1983 (2020 clean-up scan) | Fig 2-1 (400 main board silkscreen, p. 2-3); Fig 2-2A (400 schematic: ROM "F" A103, "E" A104, "D" A105); Fig 2-9 (800 personality board silkscreen, p. 2-14); Fig 2-10 (its schematic); parts lists p. 9-x (10K ROM module, sockets) | https://archive.org/details/atari400800fieldservicemanualmay1983 |
| Atari 400/800 Service Manual (already in the scratchpad) | Fig 4-10, PDF page 67 | (downloaded earlier) |
| Sams Computerfacts, Atari 400 | Parts list (A103-A105, C012399B) | https://archive.org/details/SamsComputerfactsAtari400B |
| Atari 1200XL Home Computer Field Service Manual, FD100217 rev 01, Feb 1983 | Parts list p. 5-4 (U12, U13, XU12,13); chip drawing "OS ROM A (CO60617) / OS ROM B (CO60616)"; Figure E (MMU); Tech Tips 18 and 18A | https://archive.org/details/Atari1200XLHomeComputerFieldServiceManualRev01 |
| 1200XL Test Specification, C061217 rev A, 23 Dec 1982 | 5.3.4 and 5.3.5 (MMU lower / upper ROM selects) | https://atarimuseum.ctrl-alt-rees.com/computers/8bits/1200xl/1200XL_Test_Spec-23DEC82.pdf |
| Atari Museum, 1200XL OS modifications (web page, read as text) | Steps naming U12 and U13 "in white letters ... near the cartridge slot" | https://atarimuseum.ctrl-alt-rees.com/computers/8bits/1200xl/1200OSMOD.html |
| Atari 600XL Computer Field Service Manual, FD100610 rev 1, Oct 1983 | Parts lists (U3, U4, sockets U3,4); schematic (scan page 64); Fig 5-1 silkscreen (scan pages 68-69) | https://archive.org/details/Atari600XLComputerFieldServiceManualRev1 |
| Atari 800XL Computer Field Service Manual, FD100740 rev 01, Feb 1984 | Parts list pp. 5-5, 5-6; silkscreen (scan page 34, board CA061854); schematic (scan page 35) | https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984 |
| Sams Computerfacts, Atari 800XL | Parts list (U4 NCR2364 C060302, U5 C061598) | https://archive.org/details/atari800xlsamscomputerfactstechnicalservice |
| Sams Computerfacts CC16, Atari 130XE (1986) | Semiconductors list (U4 C024947A, U5 C061598B); logic chart | https://archive.org/details/samscomputerfactstechnicalservicedataatarimodel130xecomputer1986sams |
| Atari XE Field Service Manual (compiled by Jerzy Sobola) | Figs 2-1 to 2-11 (130XE, 65XE, 800XE schematics: U5 "OS ROM", U4 "BASIC"); Fig 2-13 (XEGS C100417: U7); Fig 2-14 (XEGS board photo); Fig 2-15 (XEGS SECAM C100622: U5); p. 3-2 (C061598 and C300717) | https://jsobola.atari8.info/DEREATARI/literatdere/Atari%20XE%20Field%20Service%20Manual.pdf |

### Not downloaded

Jerzy Sobola's schematic page (https://jsobola.atari8.info/DEREATARI/schematy.htm)
has `1200xl.zip` and `1400xl.zip`. They are archives, not a PDF or an image,
so they were left alone. `1200xl.zip` would most likely settle the U12 / U13
question.
