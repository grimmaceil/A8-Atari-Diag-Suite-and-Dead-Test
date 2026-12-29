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
| 1200XL | **U12** | OS low half, 8K: $C000-$CFFF and $D800-$DFFF (and the self test at $5000-$57FF). Manual: "OS ROM A" | C060617 per the manual (A = rev 10, B = rev 11); see the note below | Yes, 24-pin (XU12,13; board also takes 28-pin EPROMs with jumpers W11-W13) | Near the cartridge slot; white lettering |
| 1200XL | **U13** | OS high half, 8K: $E000-$FFFF. Manual: "OS ROM B" | C060616 per the manual (A = rev 10, B = rev 11); see the note below | Yes | Beside U12 |
| 600XL | **U3** | OS $C000-$FFFF, 16K (27128 pinout) | C061598 (rev 2 is C061598B); rev 1 C062024 (unconfirmed, not in the manual) | Yes, 28-pin (sockets U3,4) | Right of centre, between the cartridge slot and POKEY (U20) |
| 600XL | **U4** | BASIC $A000-$BFFF, 8K | C060302 (rev B is C060302A) | Yes | Next to U3, on the cartridge-slot side |
| 800XL | **U5** | OS $C000-$FFFF, 16K, 28-pin | C061598 (Sams: marked C061598B-22) | Yes (parts list: XU4,5; listed as 24-pin, though U5 is a 28-pin part) | Right rear, in front of the expansion edge connector; U5 is the one further from the rear |
| 800XL | **U4** | BASIC $A000-$BFFF, 8K, 24-pin | C060302 (Sams: marked C060302A-29) | Yes | Beside U5, nearer the rear edge |
| 65XE, 130XE, 800XE | **U5** | OS $C000-$FFFF, 16K | C061598B (rev 2, Sams 1986); C300717 (rev 3, later boards) | Not stated | Not determined |
| 65XE, 130XE, 800XE | **U4** | BASIC $A000-$BFFF, 8K | C024947A (rev C) | Not stated | Not determined |
| XEGS (board C100417) | **U7** | One 32K chip: OS, BASIC C, Missile Command | C101687-001 (chip in the photo: "C101687-001 (C) ATARI 1987 RP23256") | Unconfirmed; the photo shows no socket | Centre of the board, beside the cartridge connector |
| XEGS SECAM (board C100622) | **U5** | Same 32K chip | C101687 (drawn as "CO101607", a slip) | Not stated | Not determined |
| 1450XLD | not researched | | | | The only schematic found is a .zip (see "Not downloaded") |

### The XEGS's 32K chip: what is where

One chip, C101687 (CRC32 D50260D1, 32,768 bytes). Its three parts, in the
chip's own order:

| In the chip | What | CRC32 of the part | Where the CPU sees it | Switched in by |
|---|---|---|---|---|
| $0000-$1FFF | Missile Command (the XEGS's version) | BDCA01FB | $A000-$BFFF | PORTB bit 6 = 0, with BASIC out (bit 1 = 1) and no cartridge |
| $2000-$3FFF | BASIC rev C | 7D684184 | $A000-$BFFF | PORTB bit 1 = 0, with no cartridge |
| $4000-$7FFF | OS rev 4 | 1EAF4002 | $C000-$CFFF, $D800-$FFFF; its $D000-$D7FF (the self-test) at $5000-$57FF | PORTB bit 0 = 1; the self-test with bit 7 = 0 too |

How this was settled:

- **The dump itself.** The file `... 32K XEGS - CRC D50260D1.rom` cut in
  8K pieces gives CRC32 BDCA01FB, 7D684184 (the BASIC rev C dump's), and
  for the last 16K 1EAF4002 (the OS rev 4 dump's). The first 8K ends in a
  cartridge header (start $A800, init $B194). `tools/mkromid.py --check`
  repeats this every run.
- **Altirra Hardware Reference Manual**, appendix F (firmware database),
  "Atari XEGS combined ROM": the chip holds Missile Command, BASIC rev C
  and the XEGS's OS, "in that order", and the database lists the same
  three CRC32s (the game as "Missile Command (XEGS)", BDCA01FB).
- **MAME**, `atari400.cpp`: `ROM_LOAD("c101687.rom", 0x8000, 0x8000,
  CRC(d50260d1))`, so the chip's first byte is at $8000 of its region and
  the OS at $C000; its $A000 bank is entry 0 or 1 of 8K from $8000 (0 the
  game, 1 BASIC).

**The PORTB rule.** At $A000-$BFFF the first of these that applies is
read: a cartridge (RD5); BASIC, if PORTB bit 1 = 0; the game, if PORTB bit
6 = 0; RAM. So bit 6 alone does not show the game while BASIC is in.

- Altirra Hardware Reference Manual, 2.6 (Bank switching): at
  $A000-$BFFF the cartridge comes first, then the BASIC ROM, then RAM; on
  the XEGS PORTB bit 6 = 0 enables the game ROM, which ranks below BASIC,
  so BASIC hides it when bit 1 is 0 too.
- MAME's `xegs_state::portb_cb` and `xegs_mem`: `game_rom = !BIT(data, 6)`,
  `basic_rom = !BIT(data, 1)`; either one maps the ROM bank, and the bank
  is BASIC whenever `basic_rom` is set; the cartridge's RD5 view sits
  above both.
- Altirra's help, "The XE Game System (XEGS)": the OS starts the game with
  the keyboard detached or SELECT held. (How the OS decides; test 1 sets
  the bits itself.)

Not checked on a real XEGS: the sources above are two emulators' authors'
accounts, which agree.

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

### 1200XL: U12 is the low half, U13 is the high half

Settled from Jerzy Sobola's 1200XL schematic (10 sheets, drawn 2002):

- Sheet 2 draws **U12 as "OS LOW"**, its chip select on U14 (MMU) pin 13,
  and **U13 as "OS HIGH"**, its chip select on U14 pin 15.
- Sheet 1's "ROM/EPROM selection" jumper table says the same a second time:
  "U14 pin 13" goes to U12, "U14 pin 15" goes to U13.
- Atari's own documents give the two pins their ranges (manual Figure E;
  test spec C061217, 5.3.4 and 5.3.5): pin 13 is the lower select,
  $C000-$CFFF and $D800-$DFFF (and $5000-$57FF for the self test); pin 15
  is the upper select, $E000-$FFFF.
- The Atari Museum's OS modification page agrees: it puts the 400/800 math
  chip (C012399B, $D800) in U12.

So: **U12 = $C000-$CFFF + $D800-$DFFF, U13 = $E000-$FFFF.**

One conflict is left, and it is about part numbers, not sockets. The
field service manual says U12 = C060617 and U13 = C060616 (parts list, chip
drawing, Tech Tips 18 and 18A, all the same). That would make C060617 the
$C000 half. Our ROM list, following MAME's file names, has C060616 as the
$C000 half. One of the two is the wrong way round, and nothing read here
says which. The cartridge names the socket by address, so it is not
affected; the guide should not print a 1200XL part number per half until
someone reads the labels on a real board.

## Draft of the "all machines" screen

40 columns, 12 rows. Board labels only; part numbers stay in the guide.
The 1200XL has no BASIC chip; its "$C000" chip also holds $D800-$DFFF.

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
1200XL  $C000: U12   $E000: U13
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
1200XL $C000: U12  $E000: U13
XEGS   U7 (OS, BASIC AND GAME IN ONE)
```

(The 800XL/XE row is 37 columns; every row fits in 40.)

## Unconfirmed

- 1200XL: which part number (C060616 or C060617) is the $C000 half. The
  sockets are settled (see above); the manual and our ROM list disagree on
  the part numbers.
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
| ATARI 400/800 System Service Manual (title page April 1981; `400_800sm.pdf` in `.superpowers/refs/`) | Fig 4-10, PDF page 67; section 4.2.1, page 4-1 (the motherboard drives the console speaker from the key-press signal) | https://archive.org/details/Atari400800SystemServiceManual1981-04 |
| Sams Computerfacts, Atari 400 | Parts list (A103-A105, C012399B) | https://archive.org/details/SamsComputerfactsAtari400B |
| Atari 1200XL Home Computer Field Service Manual, FD100217 rev 01, Feb 1983 | Parts list p. 5-4 (U12, U13, XU12,13); chip drawing "OS ROM A (CO60617) / OS ROM B (CO60616)"; Figure E (MMU); Tech Tips 18 and 18A | https://archive.org/details/Atari1200XLHomeComputerFieldServiceManualRev01 |
| 1200XL Test Specification, C061217 rev A, 23 Dec 1982 | 5.3.4 and 5.3.5 (MMU lower / upper ROM selects) | https://atarimuseum.ctrl-alt-rees.com/computers/8bits/1200xl/1200XL_Test_Spec-23DEC82.pdf |
| Atari Museum, 1200XL OS modifications (web page, read as text) | Steps naming U12 and U13 "in white letters ... near the cartridge slot" | https://atarimuseum.ctrl-alt-rees.com/computers/8bits/1200xl/1200OSMOD.html |
| Atari 600XL Computer Field Service Manual, FD100610 rev 1, Oct 1983 | Parts lists (U3, U4, sockets U3,4); schematic (scan page 64); Fig 5-1 silkscreen (scan pages 68-69) | https://archive.org/details/Atari600XLComputerFieldServiceManualRev1 |
| Atari 800XL Computer Field Service Manual, FD100740 rev 01, Feb 1984 | Parts list pp. 5-5, 5-6; silkscreen (scan page 34, board CA061854); schematic (scan page 35) | https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984 |
| Sams Computerfacts, Atari 800XL | Parts list (U4 NCR2364 C060302, U5 C061598) | https://archive.org/details/atari800xlsamscomputerfactstechnicalservice |
| Sams Computerfacts CC16, Atari 130XE (1986) | Semiconductors list (U4 C024947A, U5 C061598B); logic chart | https://archive.org/details/samscomputerfactstechnicalservicedataatarimodel130xecomputer1986sams |
| Atari XE Field Service Manual (compiled by Jerzy Sobola) | Figs 2-1 to 2-11 (130XE, 65XE, 800XE schematics: U5 "OS ROM", U4 "BASIC"); Fig 2-13 (XEGS C100417: U7); Fig 2-14 (XEGS board photo); Fig 2-15 (XEGS SECAM C100622: U5); p. 3-2 (C061598 and C300717) | https://jsobola.atari8.info/DEREATARI/literatdere/Atari%20XE%20Field%20Service%20Manual.pdf |

### The dead test, phase 0 (added 2026-11-28)

What the dead test's PIA check, POKEY probes, speaker and serial console
rest on. The guide and `docs/DEVELOPMENT.md` cite these where they use
them.

| Document | Where in it | URL |
|---|---|---|
| Atari 400/800 Home Computer Field Service Manual, FD100001 rev 02, May 1983 | Fig 2-2A, page 2-4 (the 400's schematic): the PIA, A102, pin 35 (RS1) joins A0 and pin 36 (RS0) joins A1. The 800's own motherboard schematic wasn't checked | https://archive.org/details/atari400800fieldservicemanualmay1983 |
| Atari 800XL Computer Field Service Manual, FD100740 rev 01, Feb 1984 | The schematic, scan pages 35 and 36: the PIA, U23, pin 35 drawn as A0, pin 36 as A1. Section 1: the keyboard click comes through GTIA (U17, pin 15) to the TV's sound | https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984 |
| Atari XE Field Service Manual (compiled by Jerzy Sobola) | Fig 2-1 (the 130XE's schematic): the PIA, U23, pin 35 A0, pin 36 A1 | https://jsobola.atari8.info/DEREATARI/literatdere/Atari%20XE%20Field%20Service%20Manual.pdf |
| Sams Computerfacts CC16, Atari 130XE (1986) | The sound check: GTIA's pin 15 through C23 and R5 | https://archive.org/details/samscomputerfactstechnicalservicedataatarimodel130xecomputer1986sams |
| ATARI 400/800 System Service Manual (April 1981) | Section 4.2.1, page 4-1: the 400/800's console speaker, driven from the key-press signal | https://archive.org/details/Atari400800SystemServiceManual1981-04 |
| Altirra Hardware Reference Manual, Avery Lee, 2026-01-02 edition | The speaker: p 436 (CONSOL bit 3, written with bits 0-2 at 0). CONSOL's bits 0-2 as a port: pp 158, 436 (a 1 written pulls the key's line low, read 0; the dead test's `P_GTIA`, the flow-first plan's Task 13, and the cartridge suite's `inboot`, Task 17). The bus with no chip answering: p 32 (an 800 keeps the last byte; pull-ups on an XL and some XEs). POKEY held in reset, its init mode, SKCTL bits 0-1 at 0: p 103 (RANDOM locks at $FF; the 15 kHz and 64 kHz timers don't count; a byte waiting to be sent is dropped) and p 112 (RANDOM fills with 1s a bit a cycle, so $FF only from 9 cycles after SKCTL is written). The timers: p 105 (two joined on the 1.79 MHz clock run out every AUDF + 7 cycles), p 108-109 (STIMER reloads them and fires nothing), p 123 (IRQEN and IRQST: clearing a bit of IRQEN resets its status bit; with every interrupt disabled bits 4-7 read 1, `P_POKEYQ`: the keyboard trusted in the dead test, Task 13, and in the cartridge's suite, `INOK`, Task 17). The serial port, section 5.6: p 115 (the send clock is timer 4, at half its rate), p 118 (the drives and the COMMAND line), p 119 (a byte starts up to one bit's time after it is written) | https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf |
| Altirra 4.40's source, `pokey.cpp` (the copy in `.superpowers/refs/altirra/`) | The serial port's values (SKCTL `$23`, AUDCTL `$28`) checked against its send path; RANDOM `$FC` 6 cycles after SKCTL 0 | https://www.virtualdub.org/altirra.html |
| PuTTY (Simon Tatham) | The serial settings by their own labels: Serial line, Speed, Data bits, Stop bits, Parity, Flow control; Session > Logging | https://www.chiark.greenend.org.uk/~sgtatham/putty/ |

Mike's own measurement is a source too: the first 0.16 build read RANDOM
6 cycles after SKCTL 0 and took the speaker on his real 800 and 800XL,
both with good POKEYs (2026-11-27).

### The dead test's store (the flow-first plan's Task 4; added 2026-12-02)

With bank 3's RAM result in DDRA, port A's lines can be outputs while the
dead test reads the sticks there: `tools/sim.py` reads port A by its pins,
as the emulator below does (a held stick reads 0 whatever DDRA holds), and
port B by its output register where DDRB is 1.

| Document | Where in it | URL |
|---|---|---|
| Altirra 4.40's source, `pia.cpp` (in `.superpowers/refs/altirra/`'s archive) | `ATPIAEmulator::DebugReadByte`, its case 0: "Port A reads the actual state of the output lines", `(mOutput \| ~mPortDirection) & ComputePortAInput()`; its case 1: port B reads the output register's bit where DDRB's is 1 | https://www.virtualdub.org/altirra.html |

### The PIA write table (the flow-first plan's Task 5; added 2026-12-02)

Where each PIA write lands when a register select (A0 or A1) is stuck,
and what it does to an XL/XE's memory controller (port B), CA2, CB2 and
the interrupt enables: `.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`
(on disk, not in git), and `tools/sim.py`'s `--piareset real` and port B
pin log. On every board the PIA's RS1 (pin 35) is A0 and RS0 (pin 36) is
A1: the 400/800 FSM's fig 2-2A, the 800XL FSM's scan pages 35-36 and the
XE FSM's fig 2-1 (above, "The dead test, phase 0").

| Document | Where in it | URL |
|---|---|---|
| Rockwell R6520 Peripheral Interface Adapter (PIA) data sheet, Document No. 29651N30, Order No. 2127, rev 4, June 1987 (a scan with an OCR text layer; the 6520's second source, the same register map) | p 3: Table 1, the control registers' bits (7, 6 the interrupt flags; 5-3 CA2/CB2; 2 the output register (1) or the direction register (0); 1 CA1/CB1's edge; 0 its interrupt enable); port A's passive pull-ups, still connected as an input. p 4: port B's buffers push-pull, high-impedance as inputs; the reset input clears every internal register. p 5: Table 2, the internal register addressing (RS1 RS0 = 00 ORA or DDRA by CRA bit 2, 01 CRA, 10 ORB or DDRB by CRB bit 2, 11 CRB); Table 3, IRQA/IRQB (bit 7 with bit 0, bit 6 with bit 3). pp 6-7: Figure 4, CA2 and CB2 (bit 5 = 0 an input, bit 4 its edge, bit 3 its interrupt enable; bit 5 = 1 an output: bit 4 = 1 the level is bit 3, bit 4 = 0 low after a read of ORA or a write of ORB, back high on the next cycle (bit 3 = 1) or on CA1/CB1 (bit 3 = 0)). p 8: a read of port B gives ORB's bits for its outputs | https://git.applefritter.com/Apple-2-HW/AppleIIMouse/raw/branch/master/6520.pdf |
| Altirra Hardware Reference Manual, Avery Lee, 2026-01-02 edition | 2.5, pp 34-36: the PIA at $D300-$D303; PACTL/PBCTL bits 3-5 110 a low line, 111 a high one ($34, $3C); CA1 SIO proceed, CB1 SIO interrupt, CA2 the motor, CB2 the command line; a reset clears every register (the 800 at power-on only, an XL/XE at its Reset key too); port B's unused bits float (600XL and 800XL bits 2-6, 130XE bit 6, XEGS bits 2-5); CA2/CB2 put back to an input can flag a spurious interrupt. 2.6, pp 36-37: PB0 the OS ROM (1 in), PB1 BASIC (0 in), PB7 the self-test ROM (0 in, with the OS in); pull-ups hold PB0, PB1 and PB7 at 1 as inputs, so a reset leaves the OS in and BASIC and the self-test out; at $A000-$BFFF the cartridge first, then BASIC, then RAM; the XEGS's game ROM (PB6 = 0) below BASIC. 2.7, pp 37-38: PB4 the CPU's and PB5 ANTIC's extended window at $4000-$7FFF (0 on, the 130XE), PB2-PB3 its bank; the bits used for memory pulled up; the self-test ROM over the window at $5000-$57FF. 14.1, p 415: the memory map. 14.5, pp 453-456: PORTA, PORTB (bit by model), PACTL, PBCTL bit by bit | https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf |
| Atari XE Field Service Manual (compiled by Jerzy Sobola) | Section 1, "Memory Management Unit (MMU)", p 1-9 by its footer (the contents say 1-11): the MMU's inputs include the ROM enable from the PIA. Fig 2-1, page 20 (the 130XE): U23 "PIA (6520)", PB0-PB7 on pins 10-17, RST on pin 34; the MMU U3's REN, MAP and BASIC pins | https://jsobola.atari8.info/DEREATARI/literatdere/Atari%20XE%20Field%20Service%20Manual.pdf |
| Sams Computerfacts CC16, Atari 130XE (1986) | The line definitions: PB0 through PB5 and PB7 (port B's bit 6 not used on the 130XE) | https://archive.org/details/samscomputerfactstechnicalservicedataatarimodel130xecomputer1986sams |
| MAME, `src/mame/atari/atari400.cpp` (copy read 2026-11-23) | `xegs_state::portb_cb`: the game ROM when PB6 is 0, BASIC when PB1 is 0, BASIC's bank first | https://github.com/mamedev/mame/blob/master/src/mame/atari/atari400.cpp |
| The A8 MiSTer Fault Test Core, `rtl/common/a8core/pia.vhdl` (branch `faults`) | Lines 146-154: its reset, port A's registers and both control registers 0, port B's latch and DDRB $FF; 164-165: CA2's and CB2's output registers 0; 409-412: CA2 and CB2 out from their output registers whatever their direction; 420-427: port B's pins, the latch where DDRB is 1, else 1; 431-432: IRQA and IRQB. `atari800core_simple_sdram.vhd` 234-237: the SIO command line is CB2, the motor CA2 | https://github.com/grimmaceil/A8-Mister-Fault-Test-Core |

### The cartridge suite's GTIA probe (D3's FX5, ruling R56; added 2026-11-30)

Which collision bit player 0 sets over a text screen: the suite's
`chipchk` (`src/common/chipchk.asm`) wants P0PF `AND #$0F` to be PF2's
bit alone, and `tools/sim.py` reads it so.

| Document | Where in it | URL |
|---|---|---|
| Altirra 4.40's source, `gtia.cpp` (the copy in `.superpowers/refs/altirra/`) | `ATGTIAEmulator::SpriteState::Detect` with its `hires` argument: in a hi-res line a lit pixel under a player sets `PF2` (`if (*hires) detect |= PF2`); `UpdatePlayfield320`: the hi-res line's playfield is PF2 | https://www.virtualdub.org/altirra.html |
| The MiSTer Atari800 core, `rtl/common/a8core/gtia.vhdl`, as the fault core's copy has it (A8 MiSTer Fault Test Core, branch `faults`; the line numbers are that copy's) | Lines 974-984: in high-res mode `active_pf2_collision_live <= an(2) and (an(1) or an(0))`, PF0, PF1 and PF3 0; lines 1583-1586: P0PF's bits 3-0 are PF3, PF2, PF1, PF0 | https://github.com/grimmaceil/A8-Mister-Fault-Test-Core (the copy the line numbers are from); upstream: https://github.com/MiSTer-devel/Atari800_MiSTer |

### The frame-clock probe's line timing (P_FRAME; added 2026-12-12)

Where in a scan line the CPU goes on after a WSYNC write and where
VCOUNT steps: `src/deadtest/probe.asm`'s `P_FRAME` reads VCOUNT once a
try because of it, and `tools/sim.py --realline` (with `--turbo`) has
it.

| Document | Where in it | URL |
|---|---|---|
| The MiSTer Atari800 core, `rtl/common/a8core/antic.vhdl`, as the fault core's copy has it (branch `faults`; the line numbers are that copy's) | Line 1024: hcount `$D2`, "cycle 105 - reset wsync so we process from 105 on". Line 1038: hcount `$DE`, "Increment vcount immediately before cycle 111". Line 1044: hcount wraps after 227 (114 cycles a line). Lines 1695-1698: "wsync write takes 1.5 cycles to assert rdy - i.e. next cycle runs as normal then it pauses" (a one-enable delay on ANTIC's own clock, `rtl/common/components/latch_delay_line.vhdl`); line 1717: the reset at cycle 105 wins over a write that lands with it | https://github.com/grimmaceil/A8-Mister-Fault-Test-Core (the copy the line numbers are from); upstream: https://github.com/MiSTer-devel/Atari800_MiSTer |
| The same core, `rtl/common/a8core/shared_enable.vhdl` | Lines 107-119 and 151: with the turbo the CPU's enable comes several times in one ANTIC cycle (`THROTTLE_COUNT_6502`), ANTIC's own enable (line 216) staying at 1.79 MHz. Line 152 (fix round 3, M5): a CPU cycle whose memory isn't ready gets an extra enable (`cpu_extra_enable_next`), so the core's cycles stretch on a memory wait; `sim.py` counts N whole CPU cycles to an ANTIC cycle | the same |
| Altirra 4.40's source, its kernel, `src/Kernel/source/Shared/vbi.s` (the copy in `.superpowers/refs/altirra/src/`) | Line 367: "ANTIC halts CPU until cycle 105". Line 468: VCOUNT "shows the incremented value starting on cycle 111" | https://www.virtualdub.org/altirra.html |
| The same core, `rtl/common/a8core/cpu.vhd` (added 2026-12-12, fix round 3) | Line 118: `not_rdy <= not(rdy) and not(we)`: RDY low holds a read cycle, never a write, so a store whose write falls on a WSYNC wait's first cycle goes through (`sim.py --realline`) | the same |
| The same core, `Atari800.sv` (fix round 3) | Line 118: the menu's "CPU speed,1x,2x,4x,8x,16x" (`sim.py --turbo 16`, `deadtest.py`'s `pl-frame-turbo`) | the same |
| The same core, `rtl/common/a8core/pokey_poly_17_9.vhdl` and `pokey.vhdl` (fix round 3) | `pokey_poly_17_9.vhdl`: in init mode a 0 shifts into bit 16 each POKEY cycle and `RAND_OUT` is `not(shift_reg(15 downto 8))`, so RANDOM fills with 1s a bit a POKEY cycle; `pokey.vhdl` lines 990 and 993: init mode is SKCTL bits 0-1 both 0, the counter clocked by `enable_179`. So `P_POKEY0`'s 87 CPU cycles are too few at 16x (5.4 POKEY cycles, 9 wanted) | the same |

### The MiSTer fault run's fixes (D3; added 2026-11-30)

What the D3 fixes (FX1 to FX13 in
`docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`)
and their doc rows rest on: the fault core Mike ran them on. The FX rows
in `docs/DEVELOPMENT.md` ("The MiSTer fault core") and the design cite
its files (the guide keeps the MiSTer out); line numbers are its branch
`faults` as the diag read it.

| Document | Where in it | URL |
|---|---|---|
| A8 MiSTer Fault Test Core (the MiSTer Atari800 core with fault injection; its public repo) | `rtl/common/a8core/fault_inject.vhd` lines 782-784 (what an empty read gives: the last bus byte, random, or $FF; "Like hardware" random only in 400/800 mode), 809-815 (a chip that is out reads it), 811 (an OS chip-out pick is the 400/800's only); `rtl/fault_config.vhd` lines 165-166 (the XE setting's default empty read is random); `docs/faults-design.md` section 11.3 (what the dead test shows for each fault, by machine: FX6); `docs/TEST-SCRIPT.txt`, `docs/FAULTS-MENU.md` (the run Mike made) | https://github.com/grimmaceil/A8-Mister-Fault-Test-Core |

### The signals (added 2026-11-30)

What the signal grammar (G1-G14 in
`docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`)
and its sounds and colours rest on: the signals research
(`.superpowers/sdd/2026-11-30-mister-findings/signals-research.md`,
"Sources"). The guide lists the same in "Where to read more" (under
"Reading the results").

| Document | Where in it | URL |
|---|---|---|
| Wikipedia, Power-on self-test | The IBM, AMI and Mac beep tables (long and short, counts of 1 to 3; AMI's plain counts to 11) | https://en.wikipedia.org/wiki/Power-on_self-test |
| Thomas-Krenn, AMI BIOS beep codes overview | AMI's codes, 1 to 11 short beeps | https://www.thomas-krenn.com/en/wiki/AMI_BIOS_Beep_Codes_Overview |
| IONOS, BIOS beep codes | Award's few long and short pairs | https://www.ionos.com/digitalguide/server/know-how/bios-beep-codes/ |
| Indiana University KB, "If your computer beeps and fails to boot" | Award's codes; there is no standard, so the table must be where the user is | https://kb.iu.edu/d/afzy |
| MSI forum FAQ, BIOS beeps and codes | Phoenix's groups of short beeps read as digits (1-2-3) | https://forum-en.msi.com/faq/article/printer/bios-beeps-and-codes |
| Ray Carlsen, C64 dead test cartridge readme | The screen flashes a count, 1 to 8, for the first bad RAM bit; one number, one chip, repeated | https://portcommodore.com/rcarlsen/cbm/misc%20info/diagcart/dead%20test%20cart/readme.txt |
| C64 Dead Test Diagnostic Manual (Jan 1988, a scan) | The same (not readable as text) | https://ftp.funet.fi/pub/cbm/manuals/peripherals/C64_Dead_Test_Diagnostic_Manual_(1988-Jan).pdf |
| Aminet, `errormessages.txt` | The Amiga's colour per failing part; the keyboard LED's blinks | https://ftp.fau.de/aminet/docs/hard/errormessages.txt |
| AmigaLove, boot colours | The Amiga's progress colours, dark grey to white | https://amigalove.com/viewtopic.php?p=1805 |
| Atari 800XL service manual (text) | The self-test: ROM bars and RAM squares, green good, red bad | https://ia800207.us.archive.org/25/items/Atari800XLServiceManual/Atari%20800XL%20Service%20manual_text.pdf |
| AtariAge, "800XL memory test all green but only 40 boxes" | The same, as users see it | https://atariage.com/forums/topic/277144-800xl-memory-test-all-green-but-only-40-boxes/ |
| AtariAge, SALT rev 2.05; Super SALT carts | Atari's and CPS's service cartridges (how they signal: not found) | https://forums.atariage.com/topic/121900-atari-400800-salt-diagnostic-cartridge-rev205 and https://forums.atariage.com/topic/194736-super-salt-diagnostic-carts/page/4 |
| Wikipedia, Macintosh startup | The chime against the "chimes of death" | https://en.wikipedia.org/wiki/Macintosh_startup |
| Apple Support 102210, "If your Mac beeps during startup" | Counts of 1 and 3 with a 5 s gap | https://support.apple.com/en-us/102210 |
| Brewster, earcon guidelines | Rhythm the strongest cue, register alone the weakest; notes no shorter than 0.08 s | https://www.dcs.gla.ac.uk/~stephen/earcon_guidelines.shtml |
| Brewster, Wright and Edwards, CHI 1993 | The same, tested | https://www.dcs.gla.ac.uk/~stephen/papers/CHI93.PDF |
| Anobile et al. 2021, "Groupitizing improves estimation of numerosity of auditory sequences" | Counts past 4 or 5 fall off; grouping by timing helps (G5) | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8255385/ |
| ITU-R M.1677 (Morse) | Dot to dash 1 : 3; 1, 3 and 7 units between elements, letters and words (G6) | https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-0-200405-S!!PDF-E.pdf |
| Patterson 1982, CAA Paper 82017, auditory warning guidelines | Urgency: rate, pitch and repeats | https://www.pdn.cam.ac.uk/system/files/documents/AuditoryWarningSystems_CAA82017.pdf |
| Wong 2011, Nature Methods 8, 441 | Never code by hue alone (G1, G14) | https://www.nature.com/articles/nmeth.1618.pdf |
| M. Krzywinski, colour-blind-safe palettes (Okabe and Ito's) | The same | https://mk.bcgsc.ca/colorblind/palettes.mhtml |
| ROM magazine issue 4 (1984), "The Atari keyboard speaker" | CONSOL bit 3; screen DMA bends the pitch | https://www.atarimagazines.com/rom/issue4/keyboard_speaker.php |
| atariarchives, "Sound" chapter | CONSOL bit 3; on an XL/XE through the TV | https://www.atariarchives.org/cfn/05/07/0018.php |
| Wikipedia, PC speaker | One-bit sound, RealSound's pulse-width trick | https://en.wikipedia.org/wiki/PC_speaker |
| Licklider and Pollack 1948, clipped speech (abstract) | Speech cut to two levels keeps 50 to 90% of its words | https://scilit.com/publications/ce7405bef9d9572218757c2983bfd8b7 |
| A later review citing the clipped-speech results (PMC2792325) | The same | https://pmc.ncbi.nlm.nih.gov/articles/PMC2792325 |

Edworthy, Loxley and Dennis 1991 (Human Factors 33, 205-231), on
urgency, was seen only through the papers that cite it.

### The XEGS's 32K chip (added 2026-11-27)

| Document | Where in it | URL |
|---|---|---|
| Altirra Hardware Reference Manual, Avery Lee, 2026-01-02 edition | 2.6 Bank switching ("BASIC ROM overlap", "Game ROM (XEGS only)"); appendix F, firmware database ("Atari XEGS OS version 4", "Atari XEGS combined ROM", "Missile Command (XEGS)") | https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf |
| MAME, `src/mame/atari/atari400.cpp` (copy read 2026-11-23) | `xegs_state::xegs_mem`, `xegs_state::machine_start`, `xegs_state::portb_cb`; `ROM_START( xegs )` | https://github.com/mamedev/mame/blob/master/src/mame/atari/atari400.cpp |
| Altirra 4.40's help (`Altirra.chm`, installed with the emulator) | "The XE Game System (XEGS)" (`systems-xegs.html`) | https://www.virtualdub.org/altirra.html |
| The chip's dump, `Atari XEGS ROM rev 4 - OS + BASIC C + Missile Command - 1987-05-07 - 32K XEGS - CRC D50260D1.rom` | Its three parts' CRC32s (`tools/mkromid.py --check`) | (Mike's `_sysroms`) |

### 1200XL schematic (added later)

| Document | Where in it | URL |
|---|---|---|
| Atari 1200XL schematic, redrawn by Jerzy Sobola, 31 Oct 2002, 10 GIF sheets (`1200xl.zip`, 184,429 bytes) | Sheet 1 (ROM/EPROM selection jumpers); sheet 2 (U12 "OS LOW", U13 "OS HIGH", MMU U14 C060609) | https://jsobola.atari8.info/DEREATARI/atarisch/1200xl.zip |

It is a redraw, not Atari's drawing C060586, which was not found. It did not
help with the PAL chip order, the XL rev 1 part number or XE socketing.

### The cycle layer (added 2026-12-12)

What `sim.py --cycles` (`tools/cycles.py`, DEVELOPMENT.md's "Cycle-exact
mode") rests on.

| Document | Where in it | URL |
|---|---|---|
| Documentation for the NMOS 65xx/85xx Instruction Set (64doc, `6502_cpu.txt`), John West and Marko Mäkelä, rev 1.8, 1994-06-03 | "6510 Instruction Timing": every addressing mode's cycles (`ACCESS`, and `cyclestest.py`'s `expect()`, row by row) | https://www.nesdev.org/6502_cpu.txt |
| ATARI 400/800 System Service Manual (`400_800sm.pdf` in `.superpowers/refs/`) | 4.3.2.4, Table 4-2 (the memory map decoder Z103: S4 and S5 from A13-A15 alone); 4.3.2.5, Table 4-3 (the I/O decoder Z105: Y5, "External Select", $D5xx: CCTL). Both are the 400's board; the manual describes the 800's by it (4.3.3) | https://archive.org/details/Atari400800SystemServiceManual1981-04 |
| The MiSTer Atari800 core's `rtl/common/a8core/address_decoder.vhdl` (the fault core's fork, read 2026-12-12) | `:1372`, `:1400`: S4 and S5 asserted only while the cartridge's RD4 or RD5 is high (the core does so on its 400/800 setting too, where the Service Manual's decoder doesn't) | https://github.com/MiSTer-devel/Atari800_MiSTer |

| Atari 800XL Field Service Manual FD100740 rev 01 (`schematics/800xl-fsm-pages/n35.jpg` in `.superpowers/refs/`) | The schematic: the MMU U3 takes RD4 and RD5 (pin 8), each with a 1 K pull-down (R13, R14), with A11-A15, /REF, REN and /MAP, and gives /S4 (pin 19) and /S5 (pin 12) to the cartridge connector J4. Its text (p 1-9) lists ANTIC's refresh signal among the MMU's inputs and the cartridge's selects among its outputs. The reset: R39 56 K and C49 47 uF into U19 (LS14) | https://archive.org/details/atari-800-xl-computer-field-service-manual-rev-01-feb-1984 |
| SN5414, SN54LS14, SN7414, SN74LS14 data sheet, Texas Instruments, SDLS049 | The LS14's rising threshold (1.4, 1.6, 1.9 V), its input current at that threshold (-0.14 mA typical) and at 0.4 V (-0.4 mA at most): the XL/XE's reset hold (DEVELOPMENT.md, "Cycle-exact mode") | https://www.ti.com/lit/gpn/sn7414 |
| Altirra Hardware Reference Manual, Avery Lee, the 2026-01-02 edition | Chapter 4 (ANTIC): 4.8 the NMIs, 4.9 WSYNC (cycle 105), 4.10 VCOUNT (cycle 111; its "End-of-frame anomaly", p 78: 131 or 156 on the last line's cycle 111, the specific-diagnoses plan's Task V1), 4.11 and 4.14 the playfield's and the refresh's cycles, 4.13 players and missiles; 2.3 "Memory refresh" (the MMU or decoder lets nothing answer a refresh cycle). DEVELOPMENT.md's "Cycle-exact mode" has each figure | https://www.virtualdub.org/downloads/Altirra%20Hardware%20Reference%20Manual.pdf |
| Altirra 4.40's `src/Altirra/source/antic.cpp` (`altirra/Altirra-4.40-src.7z` in `.superpowers/refs/`) | `UpdateDMAPattern`, `UpdatePlayfieldTiming`, `ATAnticSetRefreshCycles`: the manual's rules as code; `ReadByte` (`:1695`-`:1710`): VCOUNT one past the end on cycle 111 of the last line, 0 from 112 (Task V1) | https://www.virtualdub.org/altirra.html |
| The MiSTer Atari800 fault core run in GHDL (core commit b9e0f2c; `tools/ghdl/`, 2026-12-12) | The cross-check: `sim.py --cycles --corereset` against the core's bus, clock for clock from the reset's release, the 8 Mbit diag cartridge, 0.15 Atari s on its 400/800 and XL settings (DEVELOPMENT.md, "Cycle-exact mode"; the runs in `.superpowers/results/2026-12-12-cycle-crosscheck/`). Its reset where it isn't a chip's: `pia.vhdl:151-153`, `gtia.vhdl:677`, `cpu_65xx.vhd:1347`, `antic.vhdl:1100` and `:1176-1207`. Its S4 and S5 gated by RD4 and RD5 on the 400/800 setting too (`address_decoder.vhdl:1371`, `:1399`) | https://github.com/MiSTer-devel/Atari800_MiSTer |
| The MiSTer Atari800 core's `rtl/common/a8core/antic.vhdl` (the fault core's fork, read 2026-12-12) | `:949`-`:1046` the line's schedule (`:1024` WSYNC's end at cycle 105, `:1038` VCOUNT's step before cycle 111); `:771`, `:778` the count cleared at 312 (PAL) or 262 (NTSC) on the next ANTIC cycle, so it reads 156 or 131 for one cycle (Task V1); `:1083`-`:1106` refresh. Its refresh address is 0 (`:1076`) | https://github.com/MiSTer-devel/Atari800_MiSTer |

An XL/XE's MMU gating S4 and S5 with RD4 and RD5 (`selects()`): the
800XL's schematic has RD4 and RD5 going into the MMU and S4 and S5
coming out of it, and nothing else on the board takes RD4. The MMU's
equations aren't in the manual, so that S4 needs RD4 high is still read
from the wiring (and the core's model), not from a printed equation. The
fault core cross-check (the co-sim plan's Task 3) is where it meets a
second model.

### The extra 16K of a 400's 64K upgrade (added 2026-12-29)

What `xr.asm`'s second walk, the register at $D7FF, rests on (DEVELOPMENT.md, "The register at $D7FF").

| Document | Where in it | URL |
|---|---|---|
| Claus Buchholz's article on a 48K upgrade of the Atari 400 (one set of eight 64K chips) | "Suggestions for a 64K modification" and fig. 8: a write to $D700-$D7FF, bit 0 into a flip-flop, puts the extra 16K at $4000-$7FFF; no reset is drawn, and he had not built it then | https://archive.org/details/Atari40048KUpgrade |
| Atari 400/800 Home Computer Field Service Manual, FD100001 rev 02, May 1983 | Fig 2-2A (the 400's schematic): the I/O decoder Z105's eighth output, $D7xx, goes nowhere on a stock 400 | https://archive.org/details/atari400800fieldservicemanualmay1983 |

### Three more RAM boards (added 2026-12-29)

What `xr.asm`'s walks at $FFC0 and at an XL/XE's $CFFF and of all of port B rest on (DEVELOPMENT.md, "Three more boards").

| Document | Where in it | URL |
|---|---|---|
| Mosaic 64K RAM Select, owner's manual with updates and insert | 4K banks at $C000-$CFFF, a write to $FFC0 + the bank, any data; $FFE4 the RAM out; bank 0 at power-on; the straps for a second and third board | https://archive.org/details/mosaic-64-k-select-ram-owners-manual-with-updates-and-insert |
| Newell Industries, MEG XL 1-4 MB, rev C (its instruction sheet) | 4 MB: port B's eight lines all to the board, cut from the MMU; both its enables grounded | https://www.strotmann.de/~cas/Infothek/NewellOneToFourMegRAM/Newell_RD_1to4MB.pdf |
| Newell 1 Meg XL manual | the three ways to wire it: the second's window is always open, in the third bit 0 is a bank's too | http://atari.a8maestro.com/info/8ball/memory/wn1meg.htm |

### Not downloaded

`1400xl.zip` on the same page (https://jsobola.atari8.info/DEREATARI/schematy.htm)
was not needed and was left alone. The 1450XLD stays unresearched.
