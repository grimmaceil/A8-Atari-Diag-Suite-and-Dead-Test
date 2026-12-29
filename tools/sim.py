#!/usr/bin/env python3
"""Run a boot image under py65 with a minimal Atari model and decode the
beep/flash code it produces.

Model: RAM from $0000 to --ram (a floating bus above it reads the address high
byte, as the real bus does after an abs or (zp),Y fetch), hardware registers
logged, WSYNC = one scanline. No ANTIC/GTIA/POKEY beyond that.

Real hardware faults can be simulated, independent of the FAULT build flag:
  --stuck BANK:BIT:LEVEL   e.g. 2:5:0 = bank 2 ($4000-$7FFF), D4 stuck low
                           (bank 4: $C000-$FFFF, the RAM under an XL/XE's
                           OS, read with the OS switched out)
  --stuck LO-HI:BIT:LEVEL  e.g. 0200-0400:1:1 = D0 stuck high in $0200-$03FF
  --stuck xN:BIT:LEVEL     the same in 130XE extended bank N (0-3, --xe)
                           (--stuck may be given more than once: each bit
                           sticks, so a bank can have several bad bits, or
                           main RAM and an extended bank both)
  --stuckat SECS[:UNTIL]   --stuck's bit (main RAM, not xN) sticks only
                           from SECS seconds on (to UNTIL): a fault that comes
                           after the RAM test passed, or goes
  --mirror                 bank 3 aliases bank 2 (a missing address line)
  --ramalias LO-HI:LINE    address line A<LINE> (decimal) reads 0 at the RAM
                           in the range: e.g. 2000-4000:8 = each odd page of
                           $2000-$3FFF answers as the page below it (reads
                           and writes; may be given more than once)
  --leak LO-HI:SECS        e.g. 8000-9000:3 = a refresh fault: a page there
                           forgets (reads $00) once SECS pass with no CPU
                           access to it (any access refreshes its row)
  --axlon core|cfff|d7xx   a 400/800's Axlon-type card: a byte written to its
                           register puts one of 256 banks of 16K at
                           $4000-$7FFF, and lands in the RAM there too. core:
                           the MiSTer core's (address_decoder.vhdl), the
                           register at $CFC0-$CFFF and, its "low copy", at
                           $0FC0-$0FFF, in main RAM; bank 0 at power-on, and
                           bank 0 is the card's, not main RAM's. cfff: the
                           Incognito's (its CPLD's equations), $CFFF alone, bank
                           $FF at power-on, bank 0 main RAM. An axlon: line
                           gives the writes and the bank at the end. --stuck
                           ax:BIT:LEVEL: a bit of the card, in every bank.
                           d7xx: a write to any of $D700-$D7FF, no read back,
                           no RAM there, never cleared (RESET neither); two
                           banks by bit 0, 0 main RAM: Buchholz's 64K 400
                           (his article's fig. 8:
                           archive.org/details/Atari40048KUpgrade), or by
                           --axbanks. mosaic: a Mosaic 64K RAM Select (its
                           manual: archive.org/details/mosaic-64-k-select-ram-
                           owners-manual-with-updates-and-insert): 48K, and 4K
                           banks at $C000-$CFFF by a write of anything to $FFC0
                           + the bank, any other write to $FFxx none; bank 0 in
                           at power-on; a read of $FFxx is the OS's. With --xl,
                           core and cfff: $CFFF alone, only with the OS in (the
                           core's RAM XL 4MB(Axlon))
  --axstart N              the register at power-on (that 400's flip-flop has
                           no reset: 0 or 1)
  --axstuck BIT:LEVEL      a bit of that register (0-7) held where the card's
                           decoder reads it, an Incognito's too: 2:1 is the
                           fault core's "Bank select stuck" (address_decoder's
                           axlon_bank, incognito.vhd's r(2): bank n is bank
                           n + 4, and an Incognito's 0, main RAM, is 4)
Cartridges and the empty bus:
  --basic FILE --slot      the 8K ROM is a cartridge in the slot on an XL/XE
                           too: TRIG3 reads 1 and PORTB bit 1 can't switch it
                           out (without --slot, an XL/XE's --basic is built in)
  --xegs                   an XE Game System: an XL/XE (--xl) whose one 32K
                           ROM (C101687) holds Missile Command, BASIC and the
                           OS, in that order. $A000-$BFFF reads, first that
                           applies: a cartridge (the .car while it is on,
                           --slot); BASIC (PORTB bit 1 = 0); the game (PORTB
                           bit 6 = 0); RAM. --osrom takes the 32K file, or
                           the 16K OS with --basic and --game, the parts
  --game FILE              --xegs: the 8K game ROM, when --osrom is a 16K OS
  --basicflaky LO-HI:BIT   a bit (1-based) of the --basic ROM (built in, a
                           cartridge, or the XEGS's) reads inverted half the
                           reads there ($A000-$BFFF addresses), as --romflaky
                           does the OS's
  --gamepoke ADDR=VAL,...  --xegs: game ROM bytes changed (hex, $A000-$BFFF)
  --dmabus                 400/800: an empty address at $A000-$BFFF reads $00
                           while ANTIC's DMA is on (DMACTL nonzero: the last
                           byte it fetched, a blank screen's), its high byte
                           while it is off
  --floatnoise [MASK]      an address below $C000 with no RAM and no ROM (above
                           --ram: a 16K machine's $4000-$BFFF) reads a random
                           byte each read, not the address's high byte: an
                           empty bus that isn't steady; with MASK (24: hex) those
                           bits alone are random
  --hole LO-HI             no RAM there (a pulled board): reads float, writes
                           are lost; more than one --hole may be given. Main
                           RAM's: a 130XE's extended banks still answer there
  --nochip D800|E000       a 400/800 OS chip pulled: its range reads as an
                           empty socket (--emptyread: a floating bus)
  --nochip D000            an XL/XE's self-test ROM never comes in: the RAM
                           stays at $5000-$57FF
GTIA's collisions are an approximation (the dead test's GTIA check and the
cartridge suite's chipchk): every collision register reads 0 after a
HITCLR write; a player's playfield collisions (P0PF-P3PF) read $04, PF2,
once that player's GRAFPn is written nonzero while ANTIC's DMA is on: over
a text screen's lit pixels, as every screen here is (ANTIC mode 2 is
hi-res, whose lit pixels GTIA reports as PF2: Altirra's gtia.cpp, the
SpriteState Detect with its hires mask, and the fault core's gtia.vhdl,
its high-res case's active_pf2_collision_live). Bits 4-7 read 0.
  --rompoke ADDR=VAL,...   OS ROM bytes changed (a bad chip)
  --romstuck LO-HI:BIT:LEVEL  an OS ROM data line stuck (BIT 1-based, 4 = D3)
  --romfill LO-HI:VAL      OS ROM bytes there all read VAL (hex)
  --romflaky LO-HI:BIT     that bit (1-based) reads inverted, half the reads
  --romflaky LO-HI:BIT:N   that bit reads inverted on the first N reads there,
                           then right (a bit that settles: no chance in it)
  --romflaky LO-HI:BIT:P   inverted with chance P (a decimal point: 0.1) a read
  --romflaky LO-HI:BIT:@MS a slow flaky bit, as real chips have one (the
                           MiSTer diffs' section 1: a marginal bit can hold a
                           value for seconds): its value held MS ms at a time,
                           each MS-ms stretch of the clock inverted or not on
                           a fair coin (romrand), the same for every read in
                           it (the flow-first plan's Task 16)
  --romalias LO-HI:LINE    address line A<LINE> (decimal) reads 0 in the range
  --swapchips              400/800: $E000-$EFFF reads the $F000 chip, and back
  --romchip ADDR=FILE      400/800: the chip at D800, E000 or F000 comes from
                           another 10K OS image (a mixed set)
  (the --rom* faults apply to OS ROM bytes, after --nochip)
The 400/800's ROM board (the service manual's Fig 4-10; not with --xl):
  --sockets D=C,E=C,F=C    which chip sits in which socket: C is FP (the math
                           chip, C012399), E (C012499), F (C014599) or - (none);
                           a socket not named holds its own chip, and the
                           default, each in its own, reads as the OS image.
                           Every socket gets A0-A10, A11 on pin 18 and A12 on
                           pin 21; pin 20 is S6 ($C000-$DFFF, as Mike's 800
                           reads: not $D000-$DFFF) on socket D, S7
                           ($E000-$FFFF) on sockets E and F. FP answers with
                           pins 18 and 21 high (its 2K at a & $7FF), E with
                           pin 21 low (A11 on pin 18; its 4K at a & $FFF), F
                           with pin 21 high (its 4K at a & $FFF). So in
                           socket D: FP at $D800-$DFFF, E at $C000-$CFFF, F
                           at $D800-$DFFF (its upper 2K), and where none
                           answers, $C000-$CFFF with FP at home too, an
                           empty read. ($D000-$D7FF stays the I/O chips': a
                           ROM there, F in socket D, isn't modelled.)
  --fight and|flaky        two chips answering at once read as the AND of
                           their bytes (and), or the AND with each bit they
                           differ in random per read (flaky)
  --emptyread addr|ff|noise  a selected socket where no chip answers (and
                           --nochip's range) reads the address high byte (addr,
                           the default), $FF, or a random byte per read (noise)
  (a real 800 reads varying data in every bit for both, an empty read and a
  fight: --emptyread noise --fight flaky. The defaults stay addr and and.)
  (--romalias acts on the address before the board; --swapchips swaps the E
  and F chips' bytes, data only, wherever they sit; --romchip, --rompoke and
  the other --rom* faults go with each chip's bytes, at its image's addresses)
The other chips' faults (the dead test's chip checks):
  --palflag                GTIA's PAL register reads PAL while the frame is NTSC's
  --vcounttop N            ANTIC's VCOUNT stops counting at N: it reads the
                           line / 2 up to N, then N (the frame goes on)
  --vcountstuck N          ANTIC's VCOUNT always reads N, while the beam's own
                           timing goes on (WSYNC still ends a line, the frames
                           still come): a wait for a VCOUNT value that never
                           comes must give up (the dead test's wait-vc checks)
  --vcountat SECS[:UNTIL]  --vcountstuck only from SECS seconds on (to UNTIL)
  --vcountbit B=V          ANTIC's VCOUNT reads with bit B (0-7) stuck at V
                           (0 or 1), on every read (with --vcountstuck and
                           --vcounttop too: after them), while the count and
                           the frames go on: a dead output bit of the chip's,
                           on VCOUNT's reads alone (its other registers read
                           as they are). Repeatable (B=V,B=V or the option
                           again).
                           Each turns some lines' value into another's: bit 0
                           stuck at 1 makes NTSC's 130 read 131, bit 1 stuck
                           at 1 its 129 (the ANTIC checks' one-cycle top, the
                           specific-diagnoses plan's Task V1: such a fault
                           reads it on every read of two lines)
  --gtiadead               GTIA's collision logic dead: P0PF-P3PF always read 0
  --pokeydead              POKEY's polynomial counter stopped (RANDOM always
                           reads $FF) and timer 1 dead (IRQST bit 0 never set);
                           timer 2, and timers 3 and 4 (the dead test's clock),
                           still count
  --nopokey                no POKEY at all: every read of $D200-$D2FF is the
                           machine's own empty bus (below: a chip not
                           there); writes there are kept nowhere and logged
                           nowhere (no sound comes of them), and no timer
                           runs
  --nopokeyat SECS         as --nopokey, from SECS seconds on (POKEY answers
                           before): a chip that goes out late, after the
                           suite's RAM test has read its keys (the
                           cartridge's chip probes after it, FX5)
  --seed N                 the seed of the random empty bus's bits
                           (--emptyread noise, --fight flaky, a 130XE's chip
                           not there; 9 if not given); given, it reseeds
                           --romflaky's and --basicflaky's bits too (5 +
                           104729 N) and --floatnoise's bytes (11 + 7919 N);
                           not given, those stay at 5 and 11. With --cycles
                           it seeds RANDOM's numbers (13 + 6997 N; 13 if
                           not given), so a run is the same each time; a
                           plain run's RANDOM is Python's own global
                           generator, as it always was
  --pokeyt4dead            POKEY's timer 4 never runs out (IRQST bit 2 never
                           set), while RANDOM and timer 1 work: a real fault
                           that passes a check of timer 1 and fails a
                           P_TIMER of timer 4
  --pokeyt2dead            POKEY's timer 2 never runs out (IRQST bit 1 never
                           set, alone or joined with timer 1), while RANDOM
                           and timers 1, 3 and 4 work (the flow-first plan's
                           Task 11: the show bank's heartbeat is timer 2)
  --pokeyt4until SECS      with --pokeyt4dead: timer 4 dead from power-on
                           only until SECS seconds, then working (a fault
                           that clears: an early P_TIMER meets it, a
                           later one doesn't)
  --pokeyt4from SECS       timer 4 never runs out from SECS seconds on (IRQST
                           bit 2 never falls from then; RANDOM and timers 1
                           and 2 work): a timer that dies in the middle of
                           a round
  --realline               ANTIC's line timing as the chip has it, for WSYNC
                           and VCOUNT alone (the default is a line's start
                           for both): a WSYNC write lets the CPU go on at
                           cycle 105 of the line (the next line's, written
                           from cycle 104 on), and VCOUNT's line counter
                           steps at cycle 111, three cycles before the
                           line's end; a read of VCOUNT is taken on the
                           instruction's fourth cycle. (The MiSTer core's
                           antic.vhdl:1024, hcount $D2, "cycle 105 - reset
                           wsync"; :1038, $DE, "Increment vcount
                           immediately before cycle 111"; $E3 the wrap
                           after 227 half cycles. Altirra's kernel,
                           Shared/vbi.s:367, "ANTIC halts CPU until cycle
                           105", and :468, "the incremented value starting
                           on cycle 111".) The CPU isn't held at once
                           (antic.vhdl:1695-1698, "wsync write takes 1.5
                           cycles to assert rdy - i.e. next cycle runs as
                           normal then it pauses": the write is latched at
                           ANTIC's next cycle and holds the CPU from the
                           one after): the CPU cycles between the write
                           and the second ANTIC cycle after it run before
                           the wait, 1 at the chip's own speed and, with
                           --turbo N (shared_enable.vhdl: the CPU's
                           enable N times in an ANTIC cycle), N to 2N - 1.
                           So at 1x the instruction after the store has
                           its first cycle before the wait and its second
                           at cycle 105: a VCOUNT read right after a WSYNC
                           is taken at cycle 107, before the step, and one
                           eight cycles later at 115, after it (v0.16.2's
                           P_FRAME; the review of the plain show). With
                           --turbo 4, 8 or 16 a second WSYNC store right
                           after the first runs before the first one's
                           wait, and the two are one line sync. A write
                           cycle is never held (cpu.vhd:118, "not_rdy <=
                           not(rdy) and not(we)"): a store whose write
                           falls on a wait's first cycle goes through, and
                           the wait starts on the read after it (at 2x the
                           second of two WSYNC stores, when the first one's
                           write fell on an ANTIC cycle's first CPU cycle:
                           one line sync then, else two). (A
                           write whose hold would begin after cycle 105
                           waits for the next line's: at 1x a store's
                           write from cycle 104 on. ANTIC's DMA is not
                           counted, nor the cycles the core stretches on a
                           memory wait (shared_enable.vhdl:151-152): N
                           whole CPU cycles to an ANTIC cycle here.)
  --noantic                no ANTIC at all (the fault suite's N14): every
                           read of $D400-$D4FF is the machine's own empty
                           bus (VCOUNT too), writes there are kept nowhere
                           and logged nowhere: a write to WSYNC returns at
                           once (RDY is never held), no DMA, no NMI, no
                           picture (the screen reads "(ANTIC DMA off)")
  --turbo N                the CPU N times as fast (2, 4, 8 or 16: the
                           MiSTer's turbo, its Atari800.sv:118), ANTIC,
                           GTIA and POKEY as they are: a scan line is 114 x
                           N CPU cycles, WSYNC waits for its end, and
                           RANDOM's init-mode fill counts POKEY cycles
  --piadead                the PIA's direction registers dead: DDRA and DDRB
                           (PACTL/PBCTL bit 2 = 0) read $FF whatever is
                           written (the ports and control registers work)
  --nopia                  no PIA at all: $D300-$D3FF read the machine's own
                           empty bus (below) and keep nothing
  --piaglitch SECS[:WHAT]  one misread (a PIA with an intermittent contact),
                           once, at or after SECS seconds; every other read
                           as written. A pia glitch: line gives its time,
                           bank and PC. WHAT:
                           back (the default): the first read of DDRB
                           ($D301, PBCTL bit 2 = 0) within 40 CPU cycles of
                           a write of $04 to it (the dead test's PIA probe's
                           test value, probe.asm's P_PIAF: its read-back, a
                           few instructions on; never a read of a result
                           kept there, even a $04 one) reads $00 (the
                           flow-first plan's Task 9, fix round 2: a probe
                           that fails once in a PIA-good round);
                           store: P_PIAF's first read of the store, DDRB
                           (pf_d's LDX: the CPU's opcode an LDX absolute, as
                           no other dead-test read of it is), holding
                           anything but $00, reads $00 (bank 2's bad bits
                           lost: Task P1);
                           ctl: P_PIAF's first read of PBCTL (pf_r's LDX)
                           with its bit 2 clear (DDRB selected: the store)
                           reads it set (Task P1)
  --nogtia                 no GTIA at all: $D000-$D0FF read the machine's own
                           empty bus (CONSOL, TRIG0-3, the collisions, PAL)
                           and writes there are lost (no colour logged, the
                           speaker silent). The text screen here still
                           draws; the fault core's goes blank
  --nopiaat SECS[:UNTIL]   as --nopia, from SECS seconds on (to UNTIL; the PIA answers
                           before: the flow-first plan's Task 17, a PIA lost
                           after the dead test's hand-over)
  --nogtiaat SECS          as --nogtia, from SECS seconds on (GTIA answers
                           before): a chip that goes out after the suite's
                           RAM test, so a random CONSOL can't press START
                           first (the cartridge's chip probes, FX5)
  --conbounce KEY:SECS:MS[:UP]
                           a console key's contact bouncing (START, SELECT
                           or OPTION): for MS ms from SECS, each CONSOL read
                           finds its line the other way from the read
                           before (down first), so two reads a few cycles
                           apart disagree; after, as --con has it (the
                           flow-first plan's Task 14, review I1: rdisp took a
                           SELECT down at one read and up at the next for a
                           go-on press). UP: the first read finds it up (the
                           other phase: a reader's one read a frame after
                           P_GTIA's nine then finds it down: the three-ways
                           plan's Task 5)
  --joybounce PORT:MS      a worn stick in port PORT (1 or 2), as the fault
                           core's: a pressed contact (--joy) opens at
                           random, each of the port's four lines for itself,
                           the choice new every MS ms (a power of two, 1 to
                           128); a worn stick never presses by itself. The
                           choice comes from the time alone (no generator's
                           state: a run's other noise is as without it).
                           The three-ways plan's Task 2 (the fault scout's
                           IN11, IN12: stick 2 answers for a worn stick 1)
  --on COND ACTIONS        a press when the screen says so, not at a time
                           (given again: each waits for the one before to
                           have fired, so a walk is a list of them). COND is
                           [~][!]TEXT[&&[!]TEXT..][@SECS]: each TEXT in the
                           screen's text at three looks running (0.1 s apart:
                           the reader has started; !TEXT: not there), no sound write (a
                           voice's AUDC with a volume, the speaker's bit) and
                           no screen-off write (DMACTL 0) in the second
                           before (so what comes after is the press's; ~: not
                           asked, a press into words), and SECS more if
                           given. ACTIONS: KB:CODE, CON:KEY or JOY:DIR as
                           --kb, --con and --joy name them, each [:HOLD]
                           (0.5 s), several with commas (together), HALT:SECS
                           (the CPU held that long, ANTIC going on: the MiSTer
                           core's pause while right Alt, its Atari key, is down),
                           or - (none: a place the walk passes). Each prints
                           'on N: SECS s COND' and the screen then and 1 s
                           later ('--- screen at' as --snap's, to 1 ms).
                           Ruling T2-2 of the three-ways plan (tools/
                           controls.py's checks: no measured times)
  --onend SECS             stop SECS after the last --on has fired
  --pot VAL                POT0-7 read VAL (0-228), a paddle in every port,
                           not 228 (nothing plugged in): test 5's open-input
                           check then finds them (the check and its skip
                           told apart: controls.py's S14)
  --kbdead                 the keyboard dead, POKEY answering (its cable
                           out, the scout's IN3): no --kb, --key or --auto
                           press ever comes (SKSTAT, KBCODE and IRQST as
                           with no key)
  --condead                the console keys dead, GTIA answering (IN5): no
                           --con or --pick press comes; fire is not theirs
  --piaa0 LEVEL           address line A0 doesn't reach the PIA (its RS1,
                           pin 35, open or stuck): the pin is at LEVEL, 0 or
                           1, whatever A0 is, so $D300 = $D301 and $D302 =
                           $D303: port A's registers and port B's are one
                           (the ports, the direction registers and the
                           control registers)
  --piaa1 LEVEL            A1 doesn't (its RS0, pin 36): $D300 = $D302 and
                           $D301 = $D303. LEVEL 0: the control registers
                           can't be written; from power-on they stay as the
                           PIA's reset leaves them, 0 (the direction
                           registers selected), so $D300-$D303 are DDRA,
                           DDRB, DDRA, DDRB. LEVEL 1: they are PACTL, PBCTL,
                           PACTL, PBCTL (the direction and port registers
                           can't be reached)
  --piaaat SECS            --piaa0/--piaa1 from SECS seconds on, wired
                           before (a contact that lets go after the start):
                           the registers keep what was written, the control
                           registers too (no reset). From power-on an A1
                           fault spoils stage B's results before any check
                           can see it; this lets the page's PIA row
                           meet one. SECS ho: from the dead test's
                           hand-over on (a .car: the first instruction
                           of the suite's bank 0, after the hand-over's
                           gate passed: the flow-first plan's Task 7)
  --ctllog                 log the PIA's control registers (the ctl log,
                           below)
  --pialog                 log the CPU's writes to the PIA (the PIA write
                           log, below)
  --piareset core|real     the PIA at power-on, as a cartridge meets it
                           (the dead test runs before any OS code writes
                           the PIA): core (the default), port B's latch
                           and DDRB $FF, as the fault core's reset leaves
                           them (pia.vhdl:151-153; the control registers
                           read $3C here, as the OS leaves them, where the
                           core's are 0: only A1 at 0 from power-on keeps
                           them 0, above); real, a 6520's reset: ORA,
                           DDRA, CRA, ORB, DDRB and CRB all 0 (the R6520
                           data sheet, p 4), port B all inputs, its pins
                           the board's pull-ups. A .car only: a tape, a
                           disk or an executable starts as the OS's cold
                           start leaves the PIA, and the OS's own writes
                           under a select fault aren't modelled
Port A (PORTA, PACTL bit 2 = 1) reads its pins, as the 6520's port A does
(port B reads its output register where DDRB is 1): an output pin driving 1
has only a pull-up, which a stick's switch to ground overrides, so a held
--joy direction reads 0 whatever DDRA and the output register hold; an
output driving 0 reads 0; the rest read 1.
A chip not there (--nopia, --nopokey, --nogtia) reads the machine's own
empty bus: on a 400/800 --emptyread's (the address's high byte, $D3, $D2
or $D0, by default; $FF with ff; a random byte per read with noise), on an
XL/XE $FF (its data bus's pull-ups), on a 130XE (--xe) a random byte per
read (--seed's). The fault core's empty read with a fault on
(fault_inject.vhd:782-784, :809-815) is $FF on the 64K XL/XE, and random
on the 130XE setting (fault_config.vhd:165-166) and on the 400/800 ("Like
hardware": --emptyread noise, the checks' BUS800). The 400/800's default
here, the address's high byte, is the simulator's own floating bus, kept
from before.
Port B on an XL/XE: each pin is the latch's bit where DDRB's bit is 1, else
1 (pia.vhdl:420-427 in the core); the pins switch the OS ROM (bit 0),
BASIC (1), a 130XE's bank (2-4), the XEGS's game (6) and the self-test ROM
(7), and a PORTB read (PBCTL bit 2 set) gives them: the latch where DDRB
is 1, the pin elsewhere. The latch and DDRB start at $FF, as the core's
PIA resets them (pia.vhdl:146-153) and as the OS leaves them; a real
6520's reset puts both at 0 (--piareset real): every pin an input, pulled
up to 1 (the Altirra Hardware Reference Manual, pp 36-37: the OS ROM in,
BASIC and the self-test out, a 130XE's main RAM), and a 1 then written to
DDRB drives that pin low, the latch's 0.
The pin log (an XL/XE, --xl, --xe or --xegs; the flow-first plan's Task
5): after the dead: line, a line for port B's pins at power-on,
  portb pins: 0.000 s $FF at power-on (MACHINE; RESET: DDRB $xx, the latch $xx)
(MACHINE XL, 130XE or XEGS; RESET the core's reset or a 6520's reset),
then one for each change of the pins, in time order:
  portb pins: T s $xx (DDRB $xx, the latch $xx)
(T to the ms, the instruction's start). carttest.py's pb_safe reads it. A
400/800 has none (its port B is joystick ports 3 and 4).
The ctl log (--ctllog; the flow-first plan's Task 7): the PIA's control
registers as written, bits 0-5 (6 and 7 are the interrupt flags, read
only), where a write lands as the PIA decodes it under --piaa0/--piaa1:
after the pin log, a line at power-on,
  pia ctl: 0.000 s CRA $xx CRB $xx at power-on
then one for each change of either, in time order:
  pia ctl: T s CRA $xx CRB $xx
carttest.py's ctl_safe reads it (no interrupt enabled, CA2 and CB2 never
driven low: the PIA write table's rules R2 and R3).
The PIA write log (--pialog; the flow-first plan's Task 9): every write the
CPU makes to $D300-$D3FF, as the CPU addresses it (before --piaa0/--piaa1
decode it; with --nopia too, where nothing keeps it), gathered by its site:
the cartridge's bank (off: none in), the instruction's address and the
register; after the ctl log, a line for each site, in the order of its
first write,
  pia write: bank B $PPPP $D30r: N, seconds S1,S2,...
(N the writes there, the S the whole seconds of the run they fell in, each
once). deadtest.py's pia_writes reads it (ruling F5: in a bad-PIA round the
only PIA writes are P_PIAF's).
A good POKEY's RANDOM reads $FF while SKCTL bits 0 and 1 are both 0 (init
mode: its polynomial counters held in reset; the Altirra Hardware
Reference Manual, p 103), but only from 9 CPU cycles after init mode is
entered: 1s come in from the left a bit a cycle (p 112; the bits not yet
reached read 0 here, the worst case); and a random byte otherwise. In init
mode the 64 kHz and 15 kHz clocks are frozen, so timers using them don't
count (p 103). Timer 4 with its AUDF 0 when last loaded (by STIMER; from
power-on, and after the dead test's start clears every AUDF) underflows on
every 64 kHz tick, and new AUDF values take only at its next reload
(p 109), so IRQEN bit 2 set before STIMER may meet a tick and latch IRQST
bit 2 at once: the model latches it every time (the worst case, while no
STIMER has loaded a longer count since); clearing IRQEN bit 2 releases it,
STIMER doesn't (p 123). The same for any timer bit (0, 1 or 2) that has
fallen: a STIMER after it restarts the count but leaves the bit down until
its IRQEN bit is cleared (STIMER fires nothing, pp 108-109). Timer 4's
count runs out from the later of STIMER and IRQEN bit 2's setting (0 to
1), as timers 1 and 2's do: a write of IRQEN that keeps bit 2 set restarts
nothing (the IRQEN register only enables the status latch, the core's
pokey.vhdl:872; before the flow-first plan's Task 11 any IRQEN write
restarted it here, and the RAM screen's heartbeat, which rewrites IRQEN
at every look with timer 4 the time, never ended a note).
Timers 1 and 2 (the AHRM's POKEY chapter; the MiSTer core's pokey.vhdl,
its clock selection and reloads): from STIMER, timer 1 runs AUDF1 + 1
ticks of the 64 kHz clock (28 POKEY cycles) or the 15 kHz one (114:
AUDCTL bit 0), or AUDF1 + 4 cycles on the 1.79 MHz clock (bit 6); timer 2
AUDF2 + 1 ticks; joined (bit 4) timer 2 counts timer 1's underflows,
AUDF2:AUDF1 + 1 ticks (+ 7 cycles with timer 1 at 1.79 MHz), timer 1
underflowing after AUDF1 + 1 ticks and then every 256 within it. Each
reloads and runs again when it runs out. IRQST bit 0 (timer 1) and bit 1
(timer 2) fall when it runs out with that IRQEN bit set, from the later of
STIMER and the bit's setting, and stay down (latched) until the IRQEN bit
is cleared, a STIMER meanwhile or not. The counts are AUDCTL, AUDF1 and
AUDF2 as they are when IRQST is read (a program writes them before its
STIMER). The race above is
modelled for them as for timer 4: IRQEN bit 0 or 1 set while that timer is
on a 1-tick period (AUDF1, or AUDF2 or with bit 4 AUDF2:AUDF1, 0 at the
last STIMER, or none since power-on) latches its bit at once.
IRQST's other bits: bit 3 (serial output complete) is not latched and
not masked by IRQEN: it reads 1 while a byte goes out (here a byte's time
at 9600 baud, SER_BYTE, from its SEROUT write) and 0 when the port is
idle (the core's IRQST read: serout_active); bits 4 and 5 (the serial
port's interrupts, not modelled) read 1; bits 6 and 7 the keyboard's and
BREAK's (above). So IRQEN 0 and the port idle read $F7.
GTIA's speaker (CONSOL bit 3, $D01F) is in the sound log: each write that
changes CONSOL is an event (--events), and the speaker: line at the end
gives the beeps it made (changes of bit 3 no more than 10 ms apart are one
beep; its pitch from their count over its length).
A cartridge's bank switch is an event too, $D500 (CCTL) with the bank or
$80 for off, at its scan line (the cartridge: line's, to the line: the
checks' word spans, the flow-first plan's Task 12).
POKEY's serial output (SEROUT, $D20D) is a stream: every byte written
there is kept, and at the end each line of it (ended CR LF) is printed as
"serial: <text>", in the order sent, a byte that isn't printable ASCII (or
is a backslash) as \\xNN; bytes after the last CR LF: "serial (cut):
<text>". Before them, "serial port:" gives the rate the first byte went
out at, the byte and line counts and each line's time; nothing is printed
when nothing was sent. Three flags follow the lines, each once, with its
first case:
  serial: OVERRUN      two SEROUT writes under 1,860 POKEY cycles apart
                       (a byte at 9600 baud: 10 bits of 186), or AUDCTL,
                       AUDF3, AUDF4 or SKCTL changed, or STIMER written
                       (it starts the timers' count again), under 1,860
                       cycles after one (the byte still going out)
  serial: BADCLOCK     a byte written with the port not set to send at
                       9600 baud within 2%: SKCTL bits 6-4 = 010 (the
                       send clock is timer 4; the OS's SIO send value,
                       $23) and bits 0-1 not both 0, AUDCTL bits 3 and 5
                       (timers 3 and 4 joined, timer 3 on the 1.79 MHz
                       clock), the rate the clock / (2 x (AUDF4:AUDF3 +
                       7)): the Altirra Hardware Reference Manual's
                       serial port chapter
  serial: COMMAND LOW  a byte written with the SIO COMMAND line low (the
                       PIA's CB2: PBCTL bits 5-3 = 110): a drive would
                       take the bytes for a command frame
No receiver is modelled, and --nopokey sends nothing. A byte written in
init mode (SKCTL bits 0 and 1 both 0) is never sent: init mode resets the
serial output's state, and leaving it drops a byte still waiting (so the
0 the dead test's start writes to every POKEY register isn't in the
stream).
The dead test (a .car whose start bank's $BFFD bit 7 is set) is entered at
($BFFE) with nothing set up; at its hand-over or at the end, the dead: line
gives its results as the PIA and the stack pointer hold them, and every
value written to PORTB until then. The hand-over is a dead bank's (its
$BFFD bit 7 clear) tail run at $BFE0, which switches to bank 0 and jumps
to its $A000: no OS routine runs, and nothing is set up for the suite; the
simulator does no more than the hardware would. (Up to 0.16's first
build it was a jump to the OS's reset entry, ($FFFC): with a real
--osrom the simulator skipped the OS's cold start there, clearing the
chips' registers, setting the PIA as the OS does and filling low RAM, then
ran the cartridge at ($BFFA). That path is kept for older images.)
"low RAM preserved" compares low RAM with what the suite found there: at
the hand-over, or at the start.
  --romtrap                after the hand-over, every instruction fetched
                           from ROM at $C000-$FFFF (not RAM there: an
                           XL/XE's OS switched out, --ramc000) is a
                           romtrap: line, the first 8 as they come with
                           their address, then a count at the end. An NMI
                           with the OS in counts too, at the address its
                           vector ($FFFA) names: the CPU takes it through
                           the ROM, though the simulator only models the
                           OS's handler (a jump to VVBLKI)
An XL/XE with its OS switched out (PORTB bit 0 = 0) and no RAM under it
(--ram below $C000: a 16K 600XL) reads $FF there, as an XL's data bus,
with its pull-ups, does where nothing answers (the project's record,
from Altirra's help: DEVELOPMENT.md; up to 0.16's Task 8 fix: the
address's high byte); writes there are lost.
A font in an empty socket: a screen whose font (CHBASE) is in a 400/800 OS
chip that isn't there (--nochip, or no chip answering on --sockets) or
under an XL/XE's OS switched out with no RAM there is unreadable: the
text screen shows every character as '?'.
  --font FILE              the suite's own font (1K, tools/mkfont.py's
                           build/sfont.bin): where the screen's font isn't
                           the OS ROM's (CHBASE below $C0, or the OS out),
                           every character shown on a text line (ANTIC
                           mode 2; not test 7's bitmaps) whose glyph there
                           differs from FILE's is a font: line (once a
                           code): a font copy gone wrong, or a character
                           the font doesn't have. With the cartridge off
                           (its long memory test: its font is characters
                           0-63, and its sweep shows inverted bytes) only
                           characters 0-63
  --cpustop @LABEL         the CPU stops at LABEL's first fetch (the
  --cpustop [BANK:]ADDR    flow-first plan's Task 3: where a test hangs): a .car's dead
                           bank's label (build/dead<N>.lab next to the
                           image: in the bank it is in), or an address (hex;
                           with BANK, only while that cartridge bank is in).
                           From there nothing runs, and time goes on (a
                           cpustop: line says when): the registers keep what
                           was last written, so the border holds its colour
The cycle layer (tools/cycles.py; the co-sim plan's Tasks 1 to 4):
  --cycles                 the machine's bus cycle by cycle, from power-on,
                           each handed to the Atari's cycle_sink as a
                           cycles.Cycle (n, addr, rw, data, who), one for
                           every clock:
                           - the reset hold: idle cycles (--resethold);
                           - the 6502's (who cpu): its reset through
                             ($FFFC), so the real OS's cold start runs
                             (--osrom is needed, and a .car: the OS finds
                             the cartridge itself); each read and write
                             of an instruction, the dummy ones of the
                             published table (64doc: cycles.py) in place;
                             an NMI or an IRQ as its 7-cycle sequence
                             through the OS's vector;
                           - ANTIC's (who dma): the display list, the
                             screen's and the characters' bytes, the
                             players and missiles, and refresh, each at
                             its cycle of its scan line (the Altirra
                             Hardware Reference Manual's chapter 4:
                             cycles.py's Antic).
                           A WSYNC write halts the 6502 to the line's
                           cycle 105, VCOUNT steps at cycle 111, a DLI or
                           the VBI is pulled at cycle 8 of its line and
                           NMIST tells them apart. The clock moves on by
                           one a bus cycle (so DEC abs takes its 6, where
                           py65 counts 3), and a dummy read is a read (at
                           $D5xx it switches the cartridge's bank, of
                           RANDOM it takes a number: RANDOM's numbers
                           come from a generator seeded by --seed, so the
                           same command gives the same trace, byte for
                           byte). The simulator's
                           shortcuts are off (the .car's cold start, the
                           VBI's, XITVBV's), but SIOV's, which makes no
                           cycles (the clock skips its time). At power-on
                           the PIA is as a 6520's reset leaves it and no
                           register is written. A cycles: line at the end
                           counts the cycles. It runs with --xl, --osrom,
                           --ram, --stuck, --resethold and --corereset
                           (the machine),
                           --pick, --con, --key, --kb and --joy (the
                           keys), --until, --seconds, --snap, --events,
                           --cycletrace, --seed, --pico with its --picofs,
                           --picomap, --picoopt and --picosim, and -v;
                           any other option is refused. NTSC only.
                           Without --cycles none of it runs: py65's own
                           6502, as before
  --resethold MS           --cycles: how long the 6502 is held in reset
                           at power-on, ms: 35 by default on a 400/800
                           (the design's 30-40 ms), 300 on an XL/XE. The
                           XL's is worked out, not measured: the 800XL
                           Field Service Manual's schematic has 56 K
                           (R39) charging 47 uF (C49) into an LS14 (U19),
                           whose input, while low, feeds the capacitor
                           too (the SN74LS14 data sheet: 0.14 mA typical
                           at its rising threshold, 1.6 V typical; 0.4 mA
                           at most at 0.4 V). With the typical figures
                           the threshold comes after about 0.3 s; with
                           the most current and the lowest threshold
                           (1.4 V) after about 0.15 s; with no input
                           current and the highest (1.9 V) after 1.3 s.
                           The default is the typical figure, at the
                           short end: a longer hold would hide a
                           cartridge that is late to come up
  --corereset              --cycles: the chips at the reset's end as the
                           MiSTer fault core's reset leaves them, where
                           that isn't a real chip's (the cross-check
                           against the core: tools/cyclecompare.py):
                           - the PIA's port B latch and DDRB $FF
                             (pia.vhdl:151-153; a 6520's reset: 0);
                           - GTIA's CONSOL latch all ones (gtia.vhdl:677),
                             so CONSOL reads 0 until it is written (a
                             GTIA has no reset: its latch wakes as it
                             will; here 0 without this);
                           - the 6502's reset two cycles, the vector's
                             (a 6502's: seven), S $FF;
                           - ANTIC reset with the 6502: the frame's line
                             0 starts a cycle after the vector's first,
                             its first scan line has six refresh cycles
                             more (1, 5, ..., 21), the first frame's
                             display list starts on scan line 16, not 8,
                             and its players and missiles are fetched on
                             lines 1-7 too (cycles.py's Antic.core_reset
                             has the lines of antic.vhdl)
  --cycletrace FILE        --cycles: every bus cycle written to FILE as
                           the run goes, the cycle trace (its format:
                           docs/design/cycle-trace-format.md): a header
                           (the machine, NTSC, the reset hold in clocks,
                           the .car's file name), then 8 bytes a cycle:
                           the clock, the address, the data, R/W, S4, S5
                           and CCTL as the machine decodes them (an
                           XL/XE's S5 only while the cartridge is on),
                           who; an end mark when the run's cycles end
                           (a run that ends early, on an error, leaves
                           its records so far and no end mark).
                           A reader can follow it while it grows (the
                           co-sim's replay and lockstep: tools/cycles.py's
                           TraceReader). About 14.3 MB an Atari second
  --pico UF2 --picofs IMG  --cycles: the lockstep. The cartridge port holds
                           the purple Pico's Fu 9000 running that firmware
                           (a .uf2) with that flash image (the fork's
                           tests/mkflashfs.c makes one), emulated by the
                           A8PicoCart fork's bus sim (tests/sim/bus_sim.mjs
                           lockstep), started here as a child process:
                           every bus cycle goes to it as it is made (the
                           cycle trace's records on a pipe), and for each
                           access the cartridge has a say in, this side
                           waits for its answer: the byte the Pico drove,
                           RD4 and RD5, late or not (docs/design/
                           cycle-trace-format.md, "The lockstep's pipe").
                           The Pico's power-on is the Atari's, clock 0.
                           - $8000-$BFFF: RD4 and RD5 as the Pico holds
                             them in that cycle say who answers (high: the
                             cartridge, the RAM off; low: the machine's
                             own). A read the cartridge answers gets the
                             byte it drove.
                           - $D5xx reads get its byte; an XL/XE's TRIG3
                             reads RD5.
                           - a byte that is late or missing: the 6502 (or
                             ANTIC) reads the machine's empty bus (a
                             400/800's address high byte, an XL/XE's $FF),
                             the run goes on, and each kind's first 8 are
                             printed, 'pico: late read at <clock> <addr>'
                             ('(nothing driven)' when no byte came at
                             all), with the totals at the end. A $D5xx
                             read with no byte is no late read (the menu's
                             polls of $D500 while the cart works, a
                             cartridge's own $D5xx accesses): 'pico:
                             d5none at <clock> <addr>', counted apart.
                             So is a poll of $D500 by the menu in whose
                             cycle the cart's answer began or changed
                             (the menu polls again): 'pico: d5edge'.
                             The exit status is 3 when the bus sim's
                             verdict isn't PASS.
                           - a bus sim that hangs (no answer, or a pipe
                             write that doesn't go, in 300 wall s:
                             PICO_WAIT) is stopped, and the run ends with
                             its report and 'the bus sim hung'.
                           The .car named is the image in IMG that the
                           menu opens (the bus sim's model, and this
                           side's for the hand-over and cartridge: lines
                           once the Pico's read loop runs it; no byte the
                           machine reads comes from it). It may be of any
                           type the firmware runs: this side has a bank
                           model of types 1, 41, 42 and 75 only, and
                           prints no bank lines for another. The menu is
                           worked with --kb (RETURN is 0C), --joy and
                           --con; --pick's key is pressed only if given.
                           'first result' is counted from the cartridge's
                           start. At the end: the bus sim's own report
                           (pico| lines), its verdict, the fights (D0-D7
                           driven by the cart in a write, or with its RD
                           line low) and the speed, Atari seconds per
                           wall second.
  --picomap MAP            the firmware's linker map (default: the .uf2's
                           name with .elf.map)
  --picoopt 'OPT ...'      more options for the bus sim, before this
                           side's (its first of a name counts): s5writes
                           (the menu loop's bus fight in the OS's writes
                           to $A000 let off), lateat=CLOCK (a control),
                           tads=, td=, ...; this side gives reset=por,
                           fs=, bigcart=, bcimg=, settle=20 s5clean xip=7
                           and tads=180 td=148 rd5by=1 readyby=300 (a
                           400/800) or tads=140 (an XL/XE)
  --picosim FILE           the fork's tests/sim/bus_sim.mjs (default:
                           under the folder the environment's A8PICOCART
                           names, the fork's root)
"""
import argparse
import struct
from pathlib import Path
import os
import random
import re
import sys

from py65.devices.mpu6502 import MPU
from share import SHARE

LINES_PER_MS = 15.7
# --xram: (port B's bank bits, high to low; ANTIC by its own bit 5, or with the CPU's bit 4; the lowest four values are main
# RAM's own blocks; the window always open): address_decoder.vhdl's sizes of the MiSTer core, and the 256K Rambo (ICD's manual:
# its $8x group). newell4128: Newell's 4 MB (its sheet, MEG XL 1-4 MB rev C): all eight bits the bank, for ANTIC too, $FF the one
# in at the start, main $4000-$7FFF never; port B's lines cut from the ROMs' selects: the OS always in, BASIC and the self-test
# out. newell4128sw: its PB7 switch closed, as Atari's OS wants it at power-up: the self-test in with bit 7 low. A name's number is the machine's K (48K, no RAM under the OS, and 255 banks more)
XRAM = {'rambo256': ((6, 5, 3, 2), False, True, False), 'rambo320': ((6, 5, 3, 2), False, False, False),
        'compy320': ((7, 6, 3, 2), True, False, False), 'rambo576': ((6, 5, 3, 2, 1), False, False, False),
        'compy576': ((7, 6, 3, 2, 1), True, False, False), 'meg1088': ((7, 6, 5, 3, 2, 1), False, False, False),
        'newell4128': (tuple(range(7, -1, -1)), False, False, True), 'newell4128sw': (tuple(range(7, -1, -1)), False, False, 'sw')}
SER_BYTE = 1860                 # a byte at 9600 baud, POKEY cycles: 10 bits of 186
SER_BAUD = 9600                 # the console's rate (BADCLOCK: 2% off it)

# The 400/800's ROM board (--sockets): each chip's image home and address
# mask, and the (pin 21, pin 18) = (A12, A11) values (a >> 11 & 3) its mask
# answers to
CHIPS = {'FP': (0xD800, 0x7FF, (3,)),       # C012399: pins 18 and 21 high
         'E': (0xE000, 0xFFF, (0, 1)),      # C012499: pin 21 low, A11 on pin 18
         'F': (0xF000, 0xFFF, (2, 3))}      # C014599: pin 21 high
HOME = {'D': 'FP', 'E': 'E', 'F': 'F'}      # each chip in its own socket


def board(sockets):
    """{socket: chip or '-'} as {a >> 11: [(home, mask), ...]} for
    $C000-$CFFF and $D800-$FFFF: the chips that answer in each 2K. S6
    selects socket D ($C000-$DFFF, as Mike's 800 reads with the E chip in
    it; its $D000-$D7FF is the I/O chips', not in the table), S7 sockets E
    and F."""
    return {k: [CHIPS[c][:2] for s, c in sockets.items()
                if c != '-' and (s == 'D') == (k < 0xE000 >> 11) and k & 3 in CHIPS[c][2]]
            for k in range(0xC000 >> 11, 0x10000 >> 11) if k != 0xD000 >> 11}


class Atari:
    """Time comes from the CPU cycle count: 114 cycles per scanline, and a
    WSYNC write skips to the start of the next line. (No DMA cycle stealing.)"""

    def __init__(self, ramtop, stuck, mirror, xl, pal, keys, xe=False, xstuck=None):
        self.ram = bytearray(0x10000)
        self.xe = xe             # 130XE: 4 x 16K at $4000 when PORTB bit 4 = 0
        self.ext = bytearray(0x10000)
        self.xstuck = [] if xstuck is None else [xstuck] if isinstance(xstuck, tuple)             else list(xstuck)    # [(bank, andmask, ormask)] in extended RAM
        self.xealias = False
        self.xgone = set()       # --xgone: extra banks that aren't there (a read is random; what is written stays unread)
        self.pband, self.pbor = 0xFF, 0      # --pbstuck: port B's bits as the MMU sees them (mpb)
        self.mmufight = ()       # --mmufight: the ROMs that answer with the RAM beneath while they are out
        self.bankw = 0
        self.incogw = False
        self.axband, self.axbor = 0xFF, 0    # --axstuck: the register's bits as the card's decoder sees them
        self.axlon = None        # --axlon: core or cfff; the bank in; the writes to its register
        self.axbank = self.axn = 0
        self.d7n, self.d7v = 0, 0            # the writes to $D700-$D7FF, whatever is there, and the last one's byte
        self.axsel = self.axmask = 0xFF     # the register's bits that open the window (0 in all: main RAM), and that pick the bank
        self.xram = None         # --xram: a port B expansion (XRAM's row)
        self.incog = None        # --incog: an Incognito board: its two bytes at $D383 and $D384
        self.flaky = None        # (lo, hi, mask, probability, from line): --flaky
        self.leak = None         # (lo, hi, lines): --leak, a refresh fault
        self.ltouch = {}         # --leak: page -> the line of its last access
        self.nmis = 0
        self.irqen = 0
        # IRQST's key (bit 6) and BREAK (bit 7) latch a press from the line their IRQEN bit
        # went from 0 to 1: only a 0 written lets the status go (the AHRM, p 123, as the
        # timers' below); a 1 written over a 1 keeps a press latched (fix round 2 of the
        # three-ways plan's Task 3: before, any IRQEN write let it go, which hid C1)
        self.irq_on = {0x40: 0, 0x80: 0}
        self.stimer = None
        self.presses = []        # (start_line, end_line, kind, value)
        self.kbcode = 0xFF
        self.ramtop = ramtop
        self.stuck = [] if stuck is None else [stuck] if isinstance(stuck, tuple)             else list(stuck)     # [(lo, hi, andmask, ormask)]: --stuck, each given
        self.stuckline = 0, 1 << 60      # --stuckat: stuck from this line to that
        self.mirror = mirror
        self.ramalias = []       # --ramalias: (lo, hi, address mask)
        self.xl = xl
        self.pal = self.palflag = pal
        self.frame_lines = 312 if pal else 262
        self.keys = keys         # [(start_line, end_line)] a key is held
        self.kbagain = []        # lines at which a key still held is a press once more (kbscan)
        self.mpu = None
        self.events = []         # (line, reg, value)
        self.regs = {}
        self.romover = {}       # --forge: stand-in ROM bytes replaced
        self.osrom = None        # --osrom: a real OS image (10K or 16K)
        self.basic = None        # --basic: a real 8K BASIC (or cartridge)
        self.game = None         # --xegs: the 8K game ROM (PORTB bit 6 = 0)
        self.pm = {}            # GRACTL, PMBASE: for the P/M color mask in screen()
        self.car = None          # .car: an AtariMax 128K (16 x 8K at $A000) or 1 MB (128)
        self.carbank, self.caron = 0, False
        self.carlog = []         # (line, 'bank n' / 'off')
        self.carwr = []          # (line, bank, the byte written): a bank switched in
                                 # by a write (XBANK's sta $D500,x: the byte is A)
        self.carrd = None        # --cycles: (the instruction's clock, bank) of a bank a
                                 # read switched in (_carsel)
        self.ddrb = 0xFF if xl else 0x00   # PIA port B direction, as the OS sets it
        self.ddra = 0x00                   # PIA port A direction (the dead test's storage)
        self.pinlog = None       # XL/XE: [(line, pins, DDRB, the latch)], port B's pins
                                 # at power-on and at each change (pins_seen)
        self.ctllog = None       # --ctllog: [(line, CRA, CRB)], the PIA's control
                                 # registers at power-on and at each change (ctl_seen)
        self.pialog = None       # --pialog: {(bank, pc, reg): [count, {second}]}, the
                                 # CPU's writes to the PIA by site (__setitem__)
        self.dlw = []            # (line, register, value): DLISTL/DLISTH writes, the
                                 # last few frames (a display list chosen row by row)
        self.dmaw = []           # (line, value): DMACTL writes, the last few frames
        self.dma0 = 0            # (DMACTL before the oldest of them): a row of such
                                 # a frame drawn with the display list's DMA off is
                                 # blank (_screen_rewritten), as --shot draws it
        self.holes = []          # --hole: (lo, hi), no RAM there
        self.nochip = []         # --nochip: (lo, hi), a 400/800 OS chip pulled
        self.romstuck = []       # --romstuck: (lo, hi, andmask, ormask)
        self.romfill = []        # --romfill: (lo, hi, value)
        self.romflaky = []       # --romflaky: (lo, hi, mask, chance a read)
        self.romslow = []        # --romflaky ...:@MS: [lo, hi, mask, lines a stretch,
                                 # the stretch last drawn, inverted in it]
        self.basicflaky = []     # --basicflaky: (lo, hi, mask), the --basic ROM's
        self.romsettle = []      # --romflaky ...:N: [lo, hi, mask, reads left]
        self.romalias = []       # --romalias: (lo, hi, address mask)
        self.swapchips = False   # --swapchips
        self.romchip = {}        # --romchip: chip address -> 10K image
        self.romrand = random.Random(5)
        self.board = board(HOME)   # --sockets: {a >> 11: [(home, mask)]}, a 400/800's
        self.fight = 'and'       # --fight: two chips answering at once
        self.emptyread = 'addr'  # --emptyread: no chip answering
        self.boardrand = random.Random(9)   # --fight flaky's bits, --emptyread noise
        self.pfcoll = [0, 0, 0, 0]   # P0PF-P3PF (see the docstring)
        self.busnoise = False    # an idle bus reads back anything (a real 800)
        self.vtop = None         # --vcounttop: VCOUNT stops there (a bad ANTIC)
        self.vstuck = None       # --vcountstuck: VCOUNT always reads this (a bad ANTIC)
        self.vstuckline = 0, 1 << 60     # --vcountat: from this line to that
        self.vand, self.vor = 0xFF, 0x00   # --vcountbit: VCOUNT's read, bits forced (AND, then OR)
        self.gtiadead = False    # --gtiadead, --pokeydead, --piadead (the docstring)
        self.pokeydead = False
        self.pokeyt4dead = False # --pokeyt4dead: timer 4 never runs out
        self.pokeyt2dead = False # --pokeyt2dead: timer 2 never runs out
        self.t4until = None      # --pokeyt4until: dead only until this line
        self.t4from = None       # --pokeyt4from: timer 4 dead from this line on
        self.noantic = False     # --noantic: no ANTIC, $D400-$D4FF the empty bus
        self.realline = False    # --realline: WSYNC lets go at cycle 105, VCOUNT steps at 111
        self.wshalt = []         # --realline: WSYNC waits to come, (from, to) in CPU cycles
        self.t4fast = True       # timer 4's counter on a 1-tick period (its AUDF 0
                                 # at the last STIMER, or none since power-on)
        self.t4latch = False     # IRQST bit 2 latched by IRQEN set while it was
        self.t12fast = [True, True]     # timers 1 and 2 the same (the docstring)
        self.t12latch = [False, False]  # IRQST bits 0 and 1 latched so
        self.irqen_on = [0, 0]   # the CPU cycle IRQEN bit 0, bit 1 was last set
        self.turbo = 1           # --turbo: CPU cycles to a POKEY/ANTIC cycle
        self.nopokey = False     # --nopokey: no POKEY, $D200-$D2FF the empty bus
        self.nopokeyline = 0     # --nopokeyat: from this line on (0: power-on)
        self.nogtialine = 0      # --nogtiaat: the same for GTIA
        self.nopialine = 0       # --nopiaat: the same for the PIA, to nopiaend
        self.nopiaend = 1 << 60
        self.piadead = False
        self.conbounce = None    # --conbounce: [first line, end line, the key's bit, down now]
        self.pot = 228           # --pot: what POT0-7 read
        self.joybounce = None    # --joybounce: (lines a choice holds, the port's PORTA shift: 0 or 4)
        self.deadin = ()         # --kbdead, --condead: the kinds of press that never come
        self.piaglitch = None    # --piaglitch: the line from which its one misread comes
        self.piaglitchk = 'back'     # (and which read: back, store or ctl)
        self.ddrb4 = None        # (--piaglitch: the CPU cycle of DDRB's last write of $04)
        self.nopia = False       # --nopia, --nogtia: the chip not there (iobus())
        self.nogtia = False
        self.amask = 0           # --piaa0, --piaa1 (piaa()): the address bits
        self.aset = 0            # the PIA doesn't see, and the levels its pins see
        self.aline = 0           # in their place, from this line on (--piaaat)
        self.ramc000 = False     # --ramc000: a 400/800 with RAM at $C000-$CFFF
        self.slot = False        # --slot: --basic is a cartridge in the slot (XL/XE too)
        self.dmabus = False      # --dmabus: $A000-$BFFF's empty bus reads $00 with DMA on
        self.floatnoise = 0      # --floatnoise: the empty bus below $C000 reads anything
        self.floatrand = random.Random(11)
        self.randomrand = None   # --cycles: RANDOM's own generator, seeded (main); None: Python's
                                 # global one, as a plain run has always read RANDOM
        self.skctl = 0x13        # SKCTL as an OS load leaves it (main: 3 for a .car)
        self.skinit = None       # the CPU cycle init mode (SKCTL bits 0-1 both 0) was entered
        self.initspan = (None, None)   # its last spell, CPU cycles (entered, left: None, not yet)
        self.stimer_cyc = 0      # the CPU cycle of the last STIMER, and of the last
        self.irqen_cyc = 0       # IRQEN bit 2 last set (0 to 1): timer 4's count
                                 # runs out from the later of it and STIMER (_ran); a
                                 # write that keeps bit 2 set restarts nothing (the
                                 # flow-first plan's Task 11: KBEAT's looks rewrite
                                 # IRQEN with timer 4 the time)
        self.mute34 = []         # (line, AUDC, value): voice 3 or 4 turned on while
                                 # SKCTL bit 4 (async receive) holds it silent
        self.ser = []            # the serial stream: (POKEY cycle, line, byte) per SEROUT write
        self.ser_flags = {}      # OVERRUN, BADCLOCK, COMMAND LOW: the first case's text
        self.ser_port = None     # the first byte's rate and registers (serial port:)
        self.handed = False      # the dead test has handed over to the suite
        self.romtraps = None     # --romtrap: [the count]
        self.ownfont = None      # --font: the suite's own font (1K), to check the screens by
        self.fontbad = set()     # (the codes check_font has reported)
        self.cycle_sink = None   # --cycles: takes each bus cycle (cycles.Cycle)

    def piaa(self, a0, a1, at=None):
        """--piaa0, --piaa1: address line A0 (the PIA's RS1, pin 35) or A1
        (its RS0, pin 36) not reaching the PIA, whose pin is at that level,
        0 or 1 (None: wired), whatever the address is; from at seconds on
        (--piaaat), or from power-on. From power-on with A1's pin at 0 the
        control registers can't be written: they stay as the PIA's reset
        leaves them, 0 (the direction registers selected). at 'ho': from
        the dead test's hand-over (main() sets aline then: never before)."""
        self.amask = (a0 is not None) | (a1 is not None) << 1
        self.aset = (a0 or 0) | (a1 or 0) << 1
        self.aline = (0 if at is None else 1 << 62 if at == 'ho'
                      else int(at * 1000 * LINES_PER_MS))
        if a1 == 0 and at is None:
            self.regs[0xD302] = self.regs[0xD303] = 0

    def trap(self, a):
        """--romtrap: an instruction fetched from ROM at a after the hand-over
        (the first 8 printed as they come, the rest counted)."""
        if self.romtraps is None or not self.handed:
            return
        self.romtraps[0] += 1
        if self.romtraps[0] <= 8:
            print(f'romtrap: ${a:04X} at {self.line / LINES_PER_MS / 1000:.2f} s')

    def is_rom(self, a):
        """a, $C000-$FFFF, as the CPU sees it now is ROM (or an empty socket,
        or I/O), not RAM: an XL/XE's OS switched out with RAM there, or a
        400/800's --ramc000, is RAM."""
        if a < 0xC000:
            return False
        if self.os_out():
            return not (self.ramtop >= 0xC000 and not 0xD000 <= a < 0xD800)
        return not ((self.ramc000 or self._ext(a) is not None) and not self.xl and a < 0xD000)

    def font_empty(self):
        """The text font (CHBASE, chars 0-63) reads an empty socket: a
        400/800 OS chip not there (--nochip, or no chip on --sockets), or
        an XL/XE's OS switched out with no RAM under it."""
        chb = self.regs.get(0xD409, 0xE0) & 0xFC
        if chb < 0xC0:
            return False
        if self.os_out():
            return self.ramtop < 0xC000
        if self.xl:
            return False
        for a in range(chb << 8, (chb << 8) + 0x200, 0x100):
            if any(lo <= a < hi for lo, hi in self.nochip):
                return True
            if a >= 0xD800 and not self.board.get(a >> 11):
                return True
            if a < 0xD000 and not (self.ramc000 or self._ext(a) is not None or self.board.get(a >> 11)):
                return True
        return False

    def check_font(self, codes):
        """--font: each character shown (internal codes, inverse bit off, and whether a / is before it)
        whose glyph, as ANTIC reads it at CHBASE, isn't the suite's font's,
        a font: line (once a code). Not for the OS ROM's font (CHBASE $C0
        and up with the OS in): a tape's or disk's, or the cartridge's before
        0.16."""
        chb = self.regs.get(0xD409, 0xE0) & 0xFC
        if self.ownfont is None or chb >= 0xC0 and not self.os_out():
            return
        # (the cartridge off: its long memory test, whose sweep inverts rows, so any code shows: 0-63,
        # and a key's arrow, the code after a /)
        for c in sorted({c for c, arrow in codes if self.caron or c < 64 or arrow} - self.fontbad):
            g = bytes(self.peek((chb << 8) + c * 8 + r) for r in range(8))
            if g != self.ownfont[c * 8:c * 8 + 8]:
                self.fontbad.add(c)
                print(f'font: ${c:02X} at CHBASE ${chb:02X} at {self.line / LINES_PER_MS / 1000:.1f} s '
                      f"isn't the suite's font's ({g.hex()})")

    def font_bytes(self, osfont):
        """The 1K font ANTIC reads at CHBASE: the cartridge's or RAM's below
        $C000, RAM under an XL/XE's OS switched out, else osfont (the OS
        ROM's, from --osrom)."""
        chb = self.regs.get(0xD409, 0xE0) & 0xFC
        if chb < 0xC0 or self.os_out():
            return bytes(self.peek((chb << 8) + i) for i in range(0x400))
        return osfont

    def _carsel(self, a, v=None):
        """AtariMax 128K: an access to $D500-$D50F selects bank n, $D510-$D51F
        switches the cartridge off. 1 MB (the 8 Mbit MaxFlash): $D500-$D57F
        bank n, $D580-$D5FF off."""
        if self.car is None or len(self.car) == 0x2000:    # (a plain 8K: no banks)
            return
        big = len(self.car) > 0x20000
        if big or a & 0xFF < 0x20:
            on, bank = (not a & 0x80, a & 0x7F) if big else (not a & 0x10, a & 0x0F)
            if (on, bank) != (self.caron, self.carbank):
                self.carlog.append((self.line, f'bank {bank}' if on else 'off'))
                # (and in the events, CCTL's: the bank, $80 off, to the scan
                # line: the checks' word spans, the flow-first plan's Task 12)
                self.events.append((self.line, 0xD500, bank if on else 0x80))
                if on and v is not None:
                    self.carwr.append((self.line, bank, v))
                elif on and self.cycle_sink is not None:   # (--cycles: a read switched it
                    self.carrd = (self.mpu.memory.opn, bank)   # in; the instruction's clock)
            elif (on and v is not None and self.carrd is not None
                  and self.carrd == (self.mpu.memory.opn, bank)):
                # --cycles: the write of an instruction whose own dummy read
                # (sta $D500,x's read of the address, a cycle before) had
                # just switched this bank in, as on the machine: the write
                # the cartridge A: line is for
                self.carwr.append((self.line, bank, v))
                self.carrd = None
            self.caron = on
            if on:
                self.carbank = bank

    def _ran(self, start):
        """POKEY cycles (CPU cycles / --turbo) its 64 kHz and 15 kHz clocks
        ran from CPU cycle start to now: not while in init mode (SKCTL bits
        0 and 1 both 0: the clocks are frozen, so the timers using them
        don't count; the Altirra Hardware Reference Manual, p 103). The
        last spell in it is left out."""
        now = self.mpu.processorCycles
        a, b = self.initspan
        t = now - start
        if a is not None:
            t -= max(0, min(now if b is None else b, now) - max(a, start))
        return t // self.turbo

    def _t4cycles(self):
        """Timer 4's period in POKEY cycles: AUDF4, or AUDF4:AUDF3 with
        voices 3 and 4 joined (AUDCTL bit 3), + 1 ticks of the 64 kHz clock,
        28 cycles a tick (the 15 kHz clock with AUDCTL bit 0: 114; the
        AHRM, p 105). The model's count runs its whole period from the later
        of STIMER and the IRQEN write (the clock's phase can make it up to a
        tick shorter on the chip)."""
        ctl = self.regs.get(0xD208, 0)
        n = self.regs.get(0xD206, 0)
        if ctl & 8:
            n = n << 8 | self.regs.get(0xD204, 0)
        return (n + 1) * (114 if ctl & 1 else 28)

    def _t12(self, b):
        """Timer 1 (b 0) or timer 2 (b 1), as the docstring has them: (its
        underflows in one period, POKEY cycles from the period's start; the
        period; whether it counts on the 1.79 MHz clock, which init mode
        doesn't freeze)."""
        ctl = self.regs.get(0xD208, 0)
        f1, f2 = self.regs.get(0xD200, 0), self.regs.get(0xD202, 0)
        tick = 114 if ctl & 1 else 28
        hi = bool(ctl & 0x40)            # timer 1 on the 1.79 MHz clock
        if not ctl & 0x10:               # each alone
            p = (f1 + 4 if hi else (f1 + 1) * tick) if b == 0 else (f2 + 1) * tick
            return [p], p, hi and b == 0
        n = f2 << 8 | f1                 # joined: timer 2 counts timer 1's underflows
        p = n + 7 if hi else (n + 1) * tick
        if b == 1:
            return [p], p, hi
        return ([f1 + 4 + 256 * k for k in range(f2)] + [p] if hi
                else [(f1 + 1 + 256 * k) * tick for k in range(f2 + 1)]), p, hi

    def _t12out(self, b):
        """IRQST bit b (0: timer 1, 1: timer 2) latched: an underflow (_t12)
        from the later of STIMER and IRQEN bit b's setting up to now, or the
        race's latch (the docstring). The caller has seen IRQEN bit b set."""
        if self.t12latch[b]:
            return True
        if self.stimer is None:
            return False
        offs, period, hi = self._t12(b)
        start = max(self.stimer_cyc, self.irqen_on[b])
        if hi:
            now = (self.mpu.processorCycles - self.stimer_cyc) // self.turbo
            frm = (start - self.stimer_cyc) // self.turbo
        else:
            now = self._ran(self.stimer_cyc)
            frm = now - self._ran(start)
        return any(max(0, -((o - frm) // period)) * period + o <= now for o in offs)

    def _timers_down(self):
        """IRQST's timer bits down now, as a mask (bit 0 timer 1, bit 1 timer
        2, bit 2 timer 4): each with its IRQEN bit set and its count run out
        (_t12out, _t4cycles), or latched (the docstring). --pokeydead: timer
        1 dead; --pokeyt4dead (to --pokeyt4until's line) and --pokeyt4from
        (from its line on): timer 4."""
        down = 0
        for b in (0, 1):
            if (self.irqen & (1 << b) and not (b == 0 and self.pokeydead)
                    and not (b == 1 and self.pokeyt2dead)
                    and self._t12out(b)):
                down |= 1 << b
        t4dead = (self.pokeyt4dead and (self.t4until is None or self.line < self.t4until)
                  or self.t4from is not None and self.line >= self.t4from)
        if (self.irqen & 4 and not t4dead and (self.t4latch or (
                self.stimer is not None
                and self._ran(max(self.stimer_cyc, self.irqen_cyc)) >= self._t4cycles()))):
            down |= 4
        return down

    def ser_baud(self):
        """The rate a byte written to SEROUT now goes out at, or None when
        the port isn't set to send from timer 4 with timers 3 and 4 joined
        on the 1.79 MHz clock (the docstring's BADCLOCK)."""
        ctl = self.regs.get(0xD208, 0)
        if self.skctl & 0x70 != 0x20 or not self.skctl & 3 or ctl & 0x28 != 0x28:
            return None
        n = self.regs.get(0xD206, 0) << 8 | self.regs.get(0xD204, 0)
        return (1773447 if self.pal else 1789790) / (2 * (n + 7))

    def _serout(self, v):
        """A byte written to SEROUT: into the stream, with the docstring's
        flags. (Not one written in init mode: the docstring.)"""
        if not self.skctl & 3:
            return
        cyc = self.mpu.processorCycles // self.turbo
        at = f'at {self.line / LINES_PER_MS / 1000:.2f} s'
        if self.ser and cyc - self.ser[-1][0] < SER_BYTE:
            self.ser_flags.setdefault('OVERRUN', (
                f'two bytes {cyc - self.ser[-1][0]} cycles apart {at}'))
        baud = self.ser_baud()
        rate = 'no send clock' if baud is None else f'{baud:.0f} baud'
        regs = (f'AUDCTL ${self.regs.get(0xD208, 0):02X} AUDF3 ${self.regs.get(0xD204, 0):02X} '
                f'AUDF4 ${self.regs.get(0xD206, 0):02X} SKCTL ${self.skctl:02X}')
        if baud is None or abs(baud - SER_BAUD) > SER_BAUD * 0.02:
            self.ser_flags.setdefault('BADCLOCK', f'{rate} ({regs}) {at}')
        if self.regs.get(0xD303, 0x3C) & 0x38 == 0x30:
            self.ser_flags.setdefault('COMMAND LOW', (
                f'PBCTL ${self.regs.get(0xD303, 0x3C):02X} {at}'))
        if self.ser_port is None:
            self.ser_port = f'{rate}, 8N1 ({regs})'
        self.ser.append((cyc, self.line, v))

    def serial_lines(self):
        """The serial stream as the lines to print (the docstring): the
        serial port: line, a serial: line per CR LF-ended line sent, the
        cut-off rest, the flags. Nothing sent: no lines."""
        if not self.ser:
            return []

        def text(b):
            return ''.join(chr(c) if 0x20 <= c < 0x7F and c != 0x5C else f'\\x{c:02X}'
                           for c in b)
        data = bytes(v for _, _, v in self.ser)
        parts = data.split(b'\r\n')
        starts, i = [], 0
        for part in parts[:-1]:
            starts.append(self.ser[i][1])
            i += len(part) + 2
        out = [f'serial port: {self.ser_port}, {len(data)} bytes, {len(parts) - 1} lines at '
               + (' '.join(f'{ln / LINES_PER_MS / 1000:.2f}' for ln in starts) or '-') + ' s']
        out += [f'serial: {text(part)}' for part in parts[:-1]]
        if parts[-1]:
            out.append(f'serial (cut): {text(parts[-1])}')
        out += [f'serial: {k}: {why}' for k, why in self.ser_flags.items()]
        return out

    def peek(self, a):
        """What ANTIC sees: the cartridge ROM where it is mapped, else RAM."""
        a &= 0xFFFF
        if self.caron and 0xA000 <= a < 0xC000:
            return self.car[self.carbank * 0x2000 + a - 0xA000]
        x = self._ext(a, True)       # (an Axlon-type card decodes the bus, whoever drives it; port B's by its kind)
        return self.ram[a] if x is None else self.ram[~x] if x < 0 else self.ext[x]

    def _glitch_ldx(self):
        """--piaglitch SECS:store or SECS:ctl: its misread is due (SECS
        reached, not yet taken) and this read is an LDX absolute's (the
        CPU's opcode, read with no side effect: py65's pc is past it during
        the operand's read). P_PIAF's step 1 reads PBCTL and then DDRB, the
        store, with LDX (probe.asm's pf_r, pf_d); no other dead-test code
        reads either so (the suite's display.asm detect reads PBCTL so,
        after the dead test), and its second read of each is not an LDX."""
        return (self.piaglitch is not None and self.line >= self.piaglitch
                and self.peek(self.mpu.pc - 1) == 0xAE)

    def _glitch_say(self, reg, got, held, kind):
        """--piaglitch: the misread taken (once) and its pia glitch: line."""
        self.piaglitch = None
        print(f'pia glitch: {reg} read ${got:02X} (holds ${held:02X}) at '
              f'{self.line / LINES_PER_MS / 1000:.3f} s (bank '
              f'{self.carbank if self.caron else "-"}, ${self.mpu.pc:04X}): '
              f"P_PIAF's first read of {'the store' if kind == 'store' else 'PBCTL'} ({kind})")

    def active(self, kind):
        ln = self.line
        out = []
        for st, en, k, v in self.presses:
            if k == kind and st <= ln < en:
                out.append(v)
                if k == 'KB':
                    self.kbcode = v
        return out

    def kbscan(self):
        """SKCTL bit 1 back on: the key scan starts from its state 0, so a key still
        held is found down and debounced again: KBCODE, and the keyboard's IRQ, up to
        two scans (128 lines, 8 ms) later (the AHRM, SKCTL and the scan algorithm).
        Off again before then, it isn't. (The first press itself: IRQST's read.)"""
        ln = self.line
        if any(s <= ln and ln + 128 < e for s, e in self.keys + [p[:2] for p in self.presses if p[2] == 'KB']):
            self.kbagain.append(ln + 128)

    def press(self, at, kind, value=None, secs=0.25):
        if kind in self.deadin:  # --kbdead, --condead: the contact never makes
            return
        self.presses.append((at, at + int(secs * 1000 * LINES_PER_MS), kind, value))

    @property
    def line(self):
        return self.mpu.processorCycles // (114 * self.turbo)

    def _map(self, a):
        if self.mirror and 0x8000 <= a < 0xC000:
            return a - 0x4000
        for lo, hi, m in self.ramalias:      # (none: no loop)
            if lo <= a < hi:
                a &= ~m
        return a


    def empty(self, a):
        """A selected socket where no chip answers (--emptyread)."""
        if self.emptyread == 'ff':
            return 0xFF
        if self.emptyread == 'noise':
            return self.boardrand.randrange(256)
        return a >> 8            # addr: a floating bus

    def iobus(self, a):
        """A chip that isn't there (--nopia, --nopokey, --nogtia, --noantic): its page
        reads the machine's own empty bus: a 400/800's --emptyread (the
        address's high byte by default, the simulator's own floating bus),
        an XL's $FF (its data bus's pull-ups), a 130XE's (--xe) a random
        byte per read. The fault core's empty read with a fault on
        (fault_inject.vhd:782-784, :809-815) is $FF on the 64K XL/XE, and
        random on the 130XE setting (fault_config.vhd:165-166) and on the
        400/800 ("Like hardware": --emptyread noise)."""
        if self.xe:
            return self.boardrand.randrange(256)
        if self.xl:
            return 0xFF
        return self.empty(a)

    def pins(self):
        """Port B's pins on an XL/XE (pia.vhdl:420-427 in the fault core):
        the latch's bit where DDRB's is 1 (an output), else 1 (an input,
        nothing driving it). They switch the OS ROM (bit 0), BASIC (1), a
        130XE's bank (2-4), the XEGS's game (6) and the self-test ROM (7),
        and a read of PORTB gives them."""
        return (self.regs.get(0xD301, 0xFF) | ~self.ddrb) & 0xFF

    def pins_seen(self):
        """The pin log (XL/XE: self.pinlog, the docstring's portb pins:
        lines): pins() changed since its last entry is a new entry, with
        the time, DDRB and the latch. Called wherever DDRB or the latch
        can change."""
        if self.pinlog is not None and self.pins() != self.pinlog[-1][1]:
            self.pinlog.append((self.line, self.pins(), self.ddrb, self.regs.get(0xD301, 0xFF)))

    def ctls(self):
        """The control registers as written, bits 0-5 (CRA, CRB: 6 and 7 are
        the interrupt flags, read only; the default $3C, as the OS leaves
        them)."""
        return (self.regs.get(0xD302, 0x3C) & 0x3F, self.regs.get(0xD303, 0x3C) & 0x3F)

    def ctl_seen(self):
        """The ctl log (--ctllog: self.ctllog, the docstring's pia ctl:
        lines): ctls() changed since its last entry is a new entry, with the
        time. Called after each write that lands in a control register."""
        if self.ctllog is not None and self.ctls() != self.ctllog[-1][1:]:
            self.ctllog.append((self.line, *self.ctls()))

    def reset6520(self):
        """--piareset real: the PIA as a 6520's reset leaves it, every
        register 0 (ORA, DDRA, CRA, ORB, DDRB, CRB: its reset input clears
        every internal register, the Rockwell R6520 data sheet, p 4):
        both ports inputs, the direction
        registers selected, CA2 and CB2 inputs, no interrupt enabled. Port
        B's pins are then the board's pull-ups, 1 (the Altirra Hardware
        Reference Manual, pp 35-37). Where the core's reset (the default)
        starts port B's latch and DDRB at $FF (pia.vhdl:151-153 in the
        fault core), a 6520's starts both at 0: a 1 written to DDRB then
        drives that pin low."""
        for r in range(0xD300, 0xD304):
            self.regs[r] = 0
        self.ddra = self.ddrb = 0

    def seed(self, n):
        """--seed N: boardrand's seed (--emptyread noise, --fight flaky, a
        130XE's empty bus), 9 if None; and given, --romflaky's and
        --basicflaky's (romrand, 5 + 104729 N) and --floatnoise's
        (floatrand, 11 + 7919 N) too, as the MiSTer findings' scratch
        runs reseeded them. Not given, those stay at 5 and 11."""
        self.boardrand = random.Random(9 if n is None else n)
        if n is not None:
            self.romrand = random.Random(5 + 104729 * n)
            self.floatrand = random.Random(11 + 7919 * n)

    def rom_byte(self, a):
        """An OS ROM byte as the CPU reads it at a: --romalias's address, then
        on a 400/800 the ROM board (board()): each chip that answers gives
        its byte (chip_byte; --swapchips: the E and F chips' bytes swapped),
        two at once fight (--fight), none is an empty read (--emptyread)."""
        bus = a
        for lo, hi, m in self.romalias:
            if lo <= a < hi:
                a &= ~m
        if self.xl or a < 0xD800 <= bus:   # XL/XE: one chip (and an alias below $D800)
            if self.swapchips and a >= 0xE000:
                a ^= 0x1000
            return self.chip_byte(a)
        vals = []
        for home, mask in self.board.get(a >> 11, ()):
            if self.swapchips and home >= 0xE000:
                home ^= 0x1000
            vals.append(self.chip_byte(home | a & mask))
        if not vals:
            return self.empty(bus)
        lo = hi = vals[0]
        for v in vals[1:]:
            lo, hi = lo & v, hi | v
        if self.fight == 'flaky' and lo != hi:
            lo |= self.boardrand.getrandbits(8) & (hi ^ lo)
        return lo

    def chip_byte(self, a):
        """The OS image's byte at a (--forge/--rompoke, --romchip, --osrom or
        the stand-in), then the --rom* data faults there."""
        if a in self.romover:
            v = self.romover[a]
        else:
            chip = next((img for c, img in self.romchip.items()
                         if c <= a < c + (0x800 if c == 0xD800 else 0x1000)), None)
            src = chip if chip is not None else self.osrom
            if src is not None:
                v = src[a - (0xC000 if len(src) == 0x4000 else 0xD800)]
            else:
                v = ((a * 31) ^ (a >> 3)) & 0xFF    # stand-in ROM bytes
        for lo, hi, v2 in self.romfill:
            if lo <= a < hi:
                v = v2
        for lo, hi, am, om in self.romstuck:
            if lo <= a < hi:
                v = (v & am) | om
        for f in self.romsettle:
            if f[0] <= a < f[1] and f[3]:
                f[3] -= 1
                v ^= f[2]
        for lo, hi, m, p in self.romflaky:
            if lo <= a < hi and self.romrand.random() < p:
                v ^= m
        for f in self.romslow:
            if f[0] <= a < f[1]:
                w = self.line // f[3]
                if w != f[4]:            # a new stretch: its coin
                    f[4], f[5] = w, self.romrand.random() < 0.5
                if f[5]:
                    v ^= f[2]
        return v

    def _wsync(self, k=0, write=False):
        """--realline: a WSYNC wait whose start this instruction's cycle k
        (0: its first, the opcode's read) has reached is taken: the
        clock goes on to cycle 105, the cycles past the wait's start
        after it. With write (cycle k a write: a store's last) a wait
        that starts on that cycle lets it through and starts on the next,
        a read: the core holds no write cycle (cpu.vhd:118, "not_rdy <=
        not(rdy) and not(we)")."""
        while self.wshalt and self.mpu.processorCycles + k >= self.wshalt[0][0]:
            frm, to = self.wshalt[0]
            if write and self.mpu.processorCycles + k == frm:
                self.wshalt[0] = (frm + 1, to)
                break
            self.wshalt.pop(0)
            self.mpu.processorCycles += max(to - frm, 0)

    def __getitem__(self, a):
        if isinstance(a, slice):
            return [self[i] for i in range(*a.indices(0x10000))]
        if self.wshalt:
            self._wsync()
        if (self.nopia and 0xD300 <= a < 0xD400 and self.nopialine <= self.line < self.nopiaend
                or self.nopokey and 0xD200 <= a < 0xD300
                and self.line >= self.nopokeyline or self.nogtia and 0xD000 <= a < 0xD100
                and self.line >= self.nogtialine or self.noantic and 0xD400 <= a < 0xD500):
            return self.iobus(a)     # the chip not there: the machine's empty bus
        if 0xD380 <= a < 0xD400 and self.incog:      # the board's half page: its own two bytes (incognito.vhd's q), else
            return {0xD383: 0xA1, 0xD384: self.incog}.get(a) or self.iobus(a)       # nothing of the motherboard answers
        if 0xD304 <= a < 0xD400:
            a = 0xD300 | a & 3           # the PIA again, every four (its two register selects alone are decoded)
        if 0xD000 <= a < 0xD800:
            if self.amask and 0xD300 <= a < 0xD304 and (not self.aline
                                                      or self.line >= self.aline):
                a = a & ~self.amask | self.aset     # --piaa0/1: as the PIA decodes it
            if 0xD004 <= a < 0xD008:     # P0PF-P3PF
                return 0 if self.gtiadead else self.pfcoll[a - 0xD004]
            if 0xD000 <= a < 0xD004 or 0xD008 <= a < 0xD010:
                return 0         # the other collision registers
            if a == 0xD01F:      # console keys, 0 = pressed
                v = 0x0F
                for bit in self.active('CON'):
                    v &= ~bit
                b = self.conbounce       # --conbounce: the key's line flips at each read
                if b and b[0] <= self.line < b[1]:
                    b[3] ^= 1
                    v = v & ~b[2] if b[3] else v | b[2]
                # CONSOL as a port (the flow-first plan's Task 13, P_GTIA): a 1 in
                # GTIA's latch pulls its line low, so it reads 0 (the fault core's
                # gtia.vhdl:2081, not(CONSOL_IN) and not(consol_output_reg); the
                # AHRM pp 158, 436), bit 3, the speaker's, too
                return v & ~self.regs.get(0xD01F, 0) & 0x0F
            if self.cycle_sink is not None and 0xD012 <= a < 0xD01F and a not in (0xD013, 0xD014):
                # --cycles (the bytes a dummy read puts on the bus): TRIG2, nothing
                # plugged in; $D015-$D01E, no register: $0F (Altirra 4.40's gtia.cpp,
                # ReadByte; the fault core's gtia.vhdl the same)
                return 1 if a == 0xD012 else 0x0F
            if a == 0xD209:      # KBCODE: the last key pressed
                ln = self.line
                last = [e for e in self.presses if e[2] == 'KB' and e[0] <= ln]
                if last:
                    self.kbcode = max(last)[3]
                return self.kbcode | (0x80 if self.active('CONTROL') else 0)   # (--kb CONTROL)
            if a == 0xD20A:
                if self.pokeydead:
                    return 0xFF
                if not self.skctl & 3:
                    # init mode: RANDOM shifts right a bit a cycle, 1s coming
                    # in from the left, so it reads $FF only from 9 cycles
                    # after init mode was entered (the AHRM, p 112). Its
                    # other bits are the counter's old ones: read here as 0,
                    # the worst case, so a read too soon fails every time
                    # (on the chip, most times: Altirra reads $FC 6 cycles in)
                    k = (99 if self.skinit is None
                         else (self.mpu.processorCycles - self.skinit) // self.turbo)
                    return 0xFF if k >= 9 else (0xFF00 >> min(k, 7)) & 0xFF
                return (self.randomrand or random).randrange(256)
            if a == 0xD40B:
                if self.vstuck is not None and self.vstuckline[0] <= self.line < self.vstuckline[1]:
                    return self.vstuck & self.vand | self.vor
                ln = self.line
                if self.realline:    # (the read's cycle, its fourth, in CPU cycles;
                    self._wsync(3)   # the step at 111, three ANTIC cycles early)
                    ln = ((self.mpu.processorCycles + 3 + 3 * self.turbo)
                          // (114 * self.turbo))
                v = (ln % self.frame_lines) // 2
                return (v if self.vtop is None else min(v, self.vtop)) & self.vand | self.vor
            if a == 0xD014:
                return 0x01 if self.palflag else 0x0F
            if a == 0xD013:      # TRIG3: XL/XE, 1 = a cartridge in the slot (the
                if self.xl:      # diag cartridge while it is on); 400/800: stick
                    return int(self.car is not None and self.caron or self.slot)   # 4's button,
                return 1         # not pressed
            if a == 0xD300:      # PORTA: sticks 1 and 2, 0 = pressed (--joy)
                if not self.regs.get(0xD302, 0x3C) & 4:
                    return 0xFF if self.piadead else self.ddra   # PACTL bit 2 = 0: DDRA
                v = 0xFF
                for bit in self.active('JOY'):
                    v &= ~bit
                b = self.joybounce       # --joybounce: the worn port's pressed contacts open
                if b:                    # at random, the choice from the time alone
                    v |= ((self.line // b[0]) * 2654435761 >> 13 & 15) << b[1]
                # port A by its pins (the docstring): a held direction reads 0
                # whatever DDRA and the output register hold; an output
                # driving 0 reads 0
                ora = self.regs.get(0xD300, 0xFF)
                return v & (ora | ~self.ddra) & 0xFF
            if a == 0xD010:      # TRIG0: fire on stick 1, 0 = pressed (--joy)
                return 0 if self.active('FIRE') else 1
            if a == 0xD011:      # TRIG1: fire on stick 2 (--joy FIRE2)
                return 0 if self.active('FIRE2') else 1
            if a in (0xD302, 0xD303):   # PACTL/PBCTL: bits 0-5 as written (the
                v = self.regs.get(a, 0x3C) & 0x3F   # IRQ flags, 6-7: none)
                if (a == 0xD303 and self.piaglitchk == 'ctl' and not v & 4
                        and self._glitch_ldx()):
                    self._glitch_say('PBCTL', v | 4, v, 'ctl')   # --piaglitch SECS:ctl
                    return v | 4
                return v
            if a == 0xD301:
                if not self.regs.get(0xD303, 0x3C) & 4:
                    if (self.piaglitchk == 'back' and self.piaglitch is not None
                            and self.line >= self.piaglitch
                            and self.ddrb4 is not None and self.ddrb == 0x04
                            and self.mpu.processorCycles - self.ddrb4 < 40 and not self.piadead):
                        self.piaglitch = None        # --piaglitch: once
                        print(f'pia glitch: DDRB read $00 (holds $04) at '
                              f'{self.line / LINES_PER_MS / 1000:.3f} s (bank '
                              f'{self.carbank if self.caron else "-"}, '
                              f'${self.mpu.pc:04X})')
                        return 0x00
                    if (self.piaglitchk == 'store' and self.ddrb and not self.piadead
                            and self._glitch_ldx()):
                        self._glitch_say('DDRB', 0x00, self.ddrb, 'store')   # --piaglitch
                        return 0x00                                         # SECS:store
                    return 0xFF if self.piadead else self.ddrb   # PBCTL bit 2 = 0: DDRB
                if not self.xl:
                    return 0xFF          # 400/800: joystick ports 3 and 4, nothing in
                return self.pins()       # the latch where DDRB is 1, the pins (1) elsewhere
            if 0xD500 <= a < 0xD600:
                self._carsel(a)
                return 0xFF
            if a == 0xD20E:      # IRQST: bit 6 latches a keypress while the
                ln = self.line   # keyboard IRQ is enabled (masked or not),
                v = 0xFF         # bit 7 BREAK, bits 0-2 timers 1, 2 and 4, bit 3 the
                sending = (self.ser and   # serial output: 0 when no byte goes out
                           self.mpu.processorCycles // self.turbo - self.ser[-1][0] < SER_BYTE)
                if not sending:
                    v &= ~0x08
                k0, b0 = self.irq_on[0x40], self.irq_on[0x80]
                if self.irqen & 0x40 and (any(k0 <= s <= ln for s, e in self.keys)
                                          or any(k0 <= e[0] <= ln
                                                 for e in self.presses if e[2] == 'KB')
                                          or any(k0 <= at <= ln for at in self.kbagain)):
                    v &= ~0x40
                if self.irqen & 0x80 and any(b0 <= e[0] <= ln
                                             for e in self.presses if e[2] == 'BREAK'):
                    v &= ~0x80
                return v & ~self._timers_down()    # timers 1, 2 and 4
            if 0xD200 <= a < 0xD208:
                return self.pot  # POTn: 228, nothing plugged in (--pot: a paddle's value)
            if a == 0xD20F:      # SKSTAT: bit 2 low while a key is held, 3 SHIFT
                ln = self.line
                v = 0xFF
                if any(s <= ln < e for s, e in self.keys) or self.active('KB'):
                    v &= ~4
                if self.active('SHIFT'):
                    v &= ~8
                return v
            return 0xFF
        if a >= 0xC000 and self.os_out():
            if self.ramtop < 0xC000:
                return 0xFF      # e.g. a 16K 600XL: nothing under the OS, and an
                                 # XL's data bus has pull-ups (the docstring)
            if 'os' in self.mmufight:
                return self.ram[a] & self.rom_byte(a)    # (--mmufight os: out, and still answering with the RAM)
        elif a >= 0xC000:
            if self.xl or a >= 0xD800:
                if any(lo <= a < hi for lo, hi in self.nochip):
                    return self.empty(a)   # --nochip: the chip pulled, an empty socket
                return self.rom_byte(a)
            if self.ramc000 and a < 0xD000:
                return self.ram[a]   # --ramc000: an upgrade's RAM there
            x = self._ext(a)
            if x is not None:
                return self._extread(x)      # (a Mosaic's bank)
            if self.board[a >> 11]:
                return self.rom_byte(a)   # a chip in socket D that answers there
            if self.busnoise:
                return random.randrange(256)
            return self.empty(a)   # 400/800: socket D selected, no chip answering
        if (self.xl and self.osrom is not None and len(self.osrom) == 0x4000
                and 0x5000 <= a < 0x5800 and (self.rpb() & 0x81 == 0x01 or 'self' in self.mmufight and self.rpb() & 1)
                and not (self.xram and 7 in self.xram[0] and self.xram[3] != 'sw' and self._ext(a) is not None)     # (bit 7 a bank's: no self-test in the window)
                and (0xD000, 0xD800) not in self.nochip):
            v = self.chip_byte(a + 0x8000)      # the self-test ROM (PORTB bit 7 = 0)
            return v & self.ram[a] if self.mpb() & 0x80 else v      # (--mmufight self: out, and still answering with the RAM)
        if 0xA000 <= a < 0xC000:
            if self.caron:
                return self.car[self.carbank * 0x2000 + a - 0xA000]
            pb = self.rpb()
            if self.basic is not None and (not self.xl or self.slot or not pb & 0x02 or 'basic' in self.mmufight):
                v = self.basic[a - 0xA000]  # BASIC (XL/XE: PORTB bit 1 = 0) or a cartridge
                for lo, hi, m in self.basicflaky:
                    if lo <= a < hi and self.romrand.random() < 0.5:
                        v ^= m
                if self.xl and not self.slot and pb & 0x02:
                    v &= self.ram[a]         # (--mmufight basic: out, and still answering with the RAM)
                return v
            if self.game is not None and not pb & 0x40 and not self.slot:
                return self.game[a - 0xA000]   # the XEGS's game (PORTB bit 6 = 0): below BASIC
        if self.holes and any(lo <= a < hi for lo, hi in self.holes) and self._ext(a) is None:
            return a >> 8        # --hole: floating bus
        if self.ramtop <= a < 0xC000:
            if self.dmabus and a >= 0xA000 and self.regs.get(0xD400, 0):
                return 0x00      # --dmabus: ANTIC's last fetch, with its DMA on
            if self.floatnoise:
                return (self.floatrand.randrange(256) & self.floatnoise   # --floatnoise: not steady
                        | a >> 8 & ~self.floatnoise)
            return a >> 8        # floating bus
        x = self._ext(a)
        if x is not None and x < 0:
            return self.ram[~x]          # (a 256K Rambo's main RAM through the window)
        if x is not None:
            return self._extread(x)
        a = self._map(a)
        if self.leak:
            self._leak(a)
        v = self.ram[a]
        if self.stuck and self.stuckline[0] <= self.line < self.stuckline[1]:
            for lo, hi, am, om in self.stuck:
                if lo <= a < hi:
                    v = (v & am) | om
        if (self.flaky and self.flaky[0] <= a < self.flaky[1] and self.line >= self.flaky[4]
                and random.random() < self.flaky[3]):
            v ^= self.flaky[2]
        return v

    def _extread(self, x):
        """The extended RAM's byte at the offset x (_ext's), with the bits stuck in its bank."""
        if x >> 14 in self.xgone:
            return random.randrange(256)
        v = self.ext[x]
        for bank, am, om in self.xstuck:      # (none: no loop)
            if bank in (x >> 14, 'ax'):
                v = (v & am) | om
        return v

    def __setitem__(self, a, v):
        if 0xD380 <= a < 0xD400 and self.incog:      # its set-up registers: nothing of ours may ever write there
            print(f'incog: WRITE ${v:02X} to ${a:04X} at {self.line / LINES_PER_MS / 1000:.3f} s (pc ${self.mpu.pc:04X})')
            self.incogw = True
            return
        if 0xD304 <= a < 0xD400:
            a = 0xD300 | a & 3           # (the PIA's mirrors)
        self.bankw += a == (0xD301 if self.xl else 0xCFFF)      # (--snapram's count: the writes to the bank register)
        if a >> 8 == 0xD7:
            self.d7n, self.d7v = self.d7n + 1, v
        if self.axlon and (a >> 8 == 0xFF if self.axlon == 'mosaic' else a >> 8 == 0xD7 if self.axlon == 'd7xx' else a == 0xCFFF and not self.os_out()
                           or self.axlon == 'core' and not self.xl and a & 0x3FC0 == 0x0FC0 and a >> 14 in (0, 3)):
            self.axbank = v if self.axlon != 'mosaic' else a - 0xFFC0 & 0xFF     # (a Mosaic's: the address, not the byte; its RAM out: any above)
            # (and on: the RAM at that address gets the byte too)
            self.axn += 1
        if self.pialog is not None and 0xD300 <= a < 0xD400:     # (the PIA write log)
            k = (self.carbank if self.caron else None, self.mpu.pc - 1 & 0xFFFF, a)
            e = self.pialog.setdefault(k, [0, set()])
            e[0] += 1
            e[1].add(int(self.line / LINES_PER_MS / 1000))
        if (self.nopia and 0xD300 <= a < 0xD400 and self.nopialine <= self.line < self.nopiaend
                or self.nopokey and 0xD200 <= a < 0xD300
                and self.line >= self.nopokeyline or self.nogtia and 0xD000 <= a < 0xD100
                and self.line >= self.nogtialine or self.noantic and 0xD400 <= a < 0xD500):
            return               # the chip not there: nothing keeps it (nor logs it, nor a sound;
                                 # --noantic: WSYNC waits for nothing)
        if 0xD000 <= a < 0xD800:
            if self.amask and 0xD300 <= a < 0xD304 and (not self.aline
                                                      or self.line >= self.aline):
                a = a & ~self.amask | self.aset     # --piaa0/1: as the PIA decodes it
            if a == 0xD20D:
                self._serout(v)
            elif a in (0xD204, 0xD206, 0xD208, 0xD209, 0xD20F) and self.ser:
                cur = self.skctl if a == 0xD20F else self.regs.get(a, 0)
                gap = self.mpu.processorCycles // self.turbo - self.ser[-1][0]
                if a == 0xD209 and gap < SER_BYTE:     # STIMER: any write restarts the count
                    self.ser_flags.setdefault('OVERRUN', (
                        f'STIMER written {gap} cycles after a byte '
                        f'at {self.line / LINES_PER_MS / 1000:.2f} s'))
                elif a != 0xD209 and v != cur and gap < SER_BYTE:
                    self.ser_flags.setdefault('OVERRUN', (
                        f'${a:04X} changed ${cur:02X} to ${v:02X} {gap} cycles after a byte '
                        f'at {self.line / LINES_PER_MS / 1000:.2f} s'))
            if a == 0xD20E:
                # IRQEN bit 2 set while timer 4 is still on a 1-tick period
                # (its AUDF 0 when last loaded, no STIMER since its new AUDF
                # writes: it underflows on every 64 kHz tick) latches IRQST
                # bit 2 at once, the worst case of a race on the chip; only
                # clearing IRQEN bit 2 lets it go (STIMER doesn't)
                if v & 4 and not self.irqen & 4 and self.t4fast:
                    self.t4latch = True
                if not v & 4:
                    self.t4latch = False
                for b in (0, 1):             # timers 1 and 2: the same race, and
                    m = 1 << b               # when each IRQEN bit was set
                    if v & m and not self.irqen & m:
                        self.irqen_on[b] = self.mpu.processorCycles
                        self.t12latch[b] = self.t12fast[b]
                    if not v & m:
                        self.t12latch[b] = False
                if v & 4 and not self.irqen & 4:
                    self.irqen_cyc = self.mpu.processorCycles
                for b in (0x40, 0x80):
                    if v & b and not self.irqen & b:
                        self.irq_on[b] = self.line
                self.irqen = v
            if a == 0xD209:
                # STIMER restarts the counts and lets no IRQST bit go that has
                # already fallen: only clearing its IRQEN bit does (the AHRM,
                # p 123; STIMER fires nothing, pp 108-109). A bit down now is
                # latched (timers 1, 2 and 4).
                down = self._timers_down()
                for b in (0, 1):
                    if down & (1 << b):
                        self.t12latch[b] = True
                if down & 4:
                    self.t4latch = True
                self.stimer = self.line
                self.stimer_cyc = self.mpu.processorCycles
                ctl = self.regs.get(0xD208, 0)   # STIMER loads AUDF3/AUDF4
                n = self.regs.get(0xD206, 0)
                if ctl & 8:
                    n = n << 8 | self.regs.get(0xD204, 0)
                self.t4fast = n == 0
                f1, f2 = self.regs.get(0xD200, 0), self.regs.get(0xD202, 0)
                self.t12fast = [f1 == 0, (f2 << 8 | f1 if ctl & 0x10 else f2) == 0]
            if a in (0xD01D, 0xD407):
                self.pm[a] = v
            if a == 0xD20F:
                if v & 2 and not self.skctl & 2:
                    self.kbscan()
                elif not v & 2 and self.kbagain and self.kbagain[-1] > self.line:
                    self.kbagain.pop()                # (off before it was debounced)
                if not v & 3 and self.skctl & 3:      # init mode entered
                    self.skinit = self.mpu.processorCycles
                    self.initspan = (self.skinit, None)
                elif v & 3 and not self.skctl & 3 and self.initspan[0] is not None:
                    self.initspan = (self.initspan[0], self.mpu.processorCycles)   # and left
                self.skctl = v
            # POKEY's async receive mode (SKCTL bit 4, as SIO leaves it) holds
            # timers 3 and 4 until a start bit: those voices make no sound
            if a in (0xD205, 0xD207) and v & 0x0F and self.skctl & 0x10:
                self.mute34.append((self.line, a, v))
            if 0xD500 <= a < 0xD600:
                self._carsel(a, v)
            if a == 0xD301 and not self.regs.get(0xD303, 0x3C) & 4:
                self.ddrb = v
                self.ddrb4 = self.mpu.processorCycles if v == 0x04 else None
                self.pins_seen()
                return
            if a == 0xD300:
                if not self.regs.get(0xD302, 0x3C) & 4:
                    self.ddra = v
                else:
                    self.regs[a] = v     # port A's output register
                return
            if a == 0xD303:
                self.regs[a] = v
                self.ctl_seen()
            if a == 0xD01E:      # HITCLR
                self.pfcoll = [0, 0, 0, 0]
            if 0xD00D <= a < 0xD011 and v and self.regs.get(0xD400, 0):
                self.pfcoll[a - 0xD00D] = 0x04     # PF2: a text screen's lit pixels (hi-res)
            if a in (0xD402, 0xD403):
                self.dlw.append((self.line, a, v))
                if len(self.dlw) > 400:      # (each register's last write before the cut kept,
                    cut = self.line - 3 * self.frame_lines   # at line 0, as dmaw's dma0: else
                    last = {r: (0, r, x) for ln, r, x in self.dlw if ln <= cut}   # _dl_at fell
                    self.dlw = list(last.values()) + [w for w in self.dlw if w[0] > cut]
                    # back to the pointer now, a frame kernel's later row's: a turn's first
                    # frame drawn from its line table's list, the all-* checks: Task 9b)
            if a == 0xD400:
                self.dmaw.append((self.line, v))
                if len(self.dmaw) > 400:
                    old = self.line - 3 * self.frame_lines
                    self.dma0 = next((x for ln, x in reversed(self.dmaw) if ln <= old), self.dma0)
                    self.dmaw = [w for w in self.dmaw if w[0] > old]
            if a == 0xD40A and self.realline:
                # the write (the store's fourth cycle) holds the CPU from
                # the second ANTIC cycle after it (antic.vhdl:1695-1698)
                # to cycle 105: the CPU cycles until then run first
                # (_wsync; this write too, if a wait starts on it). A
                # hold that would begin after cycle 105 is the next
                # line's; one that would begin after an earlier write's
                # wait ended is a wait of its own, else the two are one
                self._wsync(3, write=True)
                n = self.turbo
                h = (self.mpu.processorCycles + 3) // n + 2
                to = h - h % 114 + 105 + (114 if h % 114 > 105 else 0)
                if not self.wshalt or h > self.wshalt[-1][1] // n:
                    self.wshalt.append((h * n, to * n))
            elif a == 0xD40A:
                self.mpu.processorCycles = (self.line + 1) * 114 * self.turbo
            elif a in (0xD01A, 0xD200, 0xD201, 0xD01F, 0xD40E, 0xD400,
                       0xD402, 0xD403, 0xD302, 0xD301, 0xD017, 0xD018,
                       0xD012, 0xD013, 0xD014, 0xD015, 0xD401, 0xD409,
                       0xD016, 0xD019, 0xD01B, 0xD404, 0xD405,
                       0xD000, 0xD001, 0xD002, 0xD003, 0xD008, 0xD009, 0xD00A, 0xD00B,
                       0xD00D, 0xD00E, 0xD00F, 0xD010, 0xD011,
                       0xD202, 0xD203, 0xD204, 0xD205, 0xD206, 0xD207, 0xD208):
                if self.regs.get(a) != v:
                    self.events.append((self.line, a, v))
                self.regs[a] = v
                if a == 0xD301:          # port B's latch: the pin log
                    self.pins_seen()
                elif a == 0xD302:        # CRA: the ctl log
                    self.ctl_seen()
            return
        if a >= 0xC000 and self.os_out():
            if self.ramtop >= 0xC000:
                self.ram[a] = v
            return
        if self.ramc000 and not self.xl and 0xC000 <= a < 0xD000:
            self.ram[a] = v
            return
        x = self._ext(a)
        if a >= 0xC000 and x is None or 0xC000 > a >= self.ramtop or self.caron and 0xA000 <= a < 0xC000:
            return
        if self.holes and any(lo <= a < hi for lo, hi in self.holes) and x is None:
            return
        if x is not None:
            if x >> 14 not in self.xgone:
                (self.ram if x < 0 else self.ext)[~x if x < 0 else x] = v
            return
        if self.leak:
            self._leak(self._map(a))
        self.ram[self._map(a)] = v

    def _leak(self, a):
        """--leak: a page in the range that no CPU access touched for too
        long has lost its contents (refresh never reached its row). ANTIC's
        reads aren't modelled: keep the screen block out of the range."""
        lo, hi, n = self.leak
        if lo <= a < hi:
            p, ln = a >> 8, self.line
            last = self.ltouch.get(p)
            if last is not None and ln - last > n:
                self.ram[p << 8:(p + 1) << 8] = bytes(256)
            self.ltouch[p] = ln

    def _ext(self, a, antic=False):
        """The extended RAM offset for a, or None: a 130XE's by port B's pins (bit 4
        = 0: the CPU's $4000-$7FFF in bank bits 2-3; ANTIC's by bit 5), a port B expansion's
        (--xram: XRAM's bits; ~ the main RAM address, below 0, for a 256K Rambo's main group),
        an Axlon's (--axlon: the register's axsel bits all 0 is main RAM, but the core's), a Mosaic's 4K at $C000."""
        if self.axlon == 'mosaic':           # (its 4K banks 16K apart here, so a bank's number is the offset's top bits as the others')
            n = self.axbank & self.axband | self.axbor
            return n * 0x4000 + a - 0xC000 if 0xC000 <= a < 0xD000 and n <= self.axmask else None
        if not 0x4000 <= a < 0x8000:
            return None
        if self.axlon:
            n = self.axbank & self.axband | self.axbor
            return (n & self.axmask) * 0x4000 + a - 0x4000 if n & self.axsel or self.axlon == 'core' else None
        if self.xe or self.xram:
            pb = self.mpb()
            bits, apart, main, opened = self.xram or ((3, 2), True, False, False)
            if not opened and pb & (0x20 if antic and apart else 0x10):
                return None
            bank = sum((pb >> b & 1) << n for n, b in enumerate(reversed(bits)))
            if self.xealias and bank & 3 == 3:
                bank -= 1        # a stuck bank-select line
            if main and bank < 4:
                return ~(bank * 0x4000 + a - 0x4000)
            return bank * 0x4000 + a - 0x4000
        return None

    def os_out(self):
        return self.xl and not self.rpb() & 1

    def rpb(self):
        """Port B as the ROMs' selects see it: a Newell 4 MB has them cut from it, pulled up (bit 7 by a switch)."""
        return self.mpb() | (0x7F if self.xram[3] == 'sw' else 0xFF) if self.xram and self.xram[3] else self.mpb()

    def mpb(self):
        """Port B as the MMU sees it: the pins, with --pbstuck's bits."""
        return self.pins() & self.pband | self.pbor

    def __len__(self):
        return 0x10000

    def render(self, path, palette, font, scale=2):
        """The last whole frame as a PNG: border (COLBK), the GRAPHICS 0 text
        (COLPF2 background, COLPF1 luminance), inverse video, the P/M color
        mask, and every color as it was on each scan line (WSYNC color bars
        and ramps too). palette: 768 bytes of RGB; font: the 1K ROM font.
        A display list with more than GRAPHICS 0 text (test 7's modes page)
        is drawn by tools/antic.py instead."""
        from PIL import Image
        import antic
        fl = self.frame_lines
        f0 = (self.line // fl - 1) * fl          # the last complete frame
        regs = (0xD01A, 0xD017, 0xD018, 0xD012, 0xD013, 0xD014, 0xD015, 0xD401, 0xD400,
                0xD016, 0xD019, 0xD01B, 0xD404, 0xD405, 0xD00D, 0xD000, 0xD008)
        cur = {r: 0 for r in regs}
        per = []                                   # register values per scan line
        ev = sorted((e for e in self.events if e[1] in regs), key=lambda e: e[0])
        k = 0
        for ln in range(f0, f0 + 248):
            while k < len(ev) and ev[k][0] <= ln:
                cur[ev[k][1]] = ev[k][2]
                k += 1
            per.append(dict(cur))
        dl = self.regs.get(0xD402, 0) | self.regs.get(0xD403, 0) << 8
        rewritten = any(f0 + 8 < ln < f0 + fl for ln, _, _ in self.dlw)
        if not rewritten and any(p[0xD400] & 0x20 for p in per) and any(
                m != 2 for m, _, _, _ in antic.lines(self.peek, dl, per).values()):
            img = antic.draw(self.peek, dl, per, palette, font)
            img.resize((384 * scale, 240 * scale), Image.NEAREST).save(path)
            return
        rgb = lambda c: tuple(palette[(c & 0xFE) * 3:(c & 0xFE) * 3 + 3])
        W, H = 384, 240                            # scan lines 8-247, 32 px border
        img = Image.new('RGB', (W, H))
        px = img.load()
        rows = {}                                  # scan line -> (text address, row in char)
        font = self.font_bytes(font)               # a font in the cartridge or in RAM
        if rewritten:                              # (the dead test's rows)
            for scan, addr in self._rows_rewritten(f0):
                for r in range(8):
                    rows[scan + r] = (addr, r)
        elif per[-1][0xD400] & 0x20 or any(p[0xD400] & 0x20 for p in per):
            dl = self.regs.get(0xD402, 0) | self.regs.get(0xD403, 0) << 8
            addr, scan = 0, 8
            for _ in range(64):
                op = self.peek(dl)
                if op == 0x41:
                    break
                if op & 0x0F == 0:
                    dl += 1
                    scan += (op >> 4 & 7) + 1
                    continue
                if op & 0x40:
                    addr = self.peek(dl + 1) | self.peek(dl + 2) << 8
                    dl += 3
                else:
                    dl += 1
                for r in range(8):
                    rows[scan + r] = (addr, r)
                addr += 40
                scan += 8
        pmb = self.pm.get(0xD407, 0) << 8 if self.pm.get(0xD01D, 0) == 3 else None
        for y in range(H):
            sl = y + 8
            p = per[sl]
            bk = rgb(p[0xD01A])
            for x in range(W):
                px[x, y] = bk
            if sl not in rows or not p[0xD400] & 0x20:
                continue
            addr, r = rows[sl]
            pf1, pf2 = p[0xD017], p[0xD018]
            for c in range(40):
                code = self.peek(addr + c)
                bits = font[(code & 0x7F) * 8 + r]
                if code & 0x80 and p[0xD401] & 2:
                    bits ^= 0xFF
                bg = pf2
                if pmb is not None:
                    yb = sl // 2
                    if c < 32:
                        on = self.ram[pmb + 0x200 + (c >> 3) * 0x80 + yb] & 0x80 >> (c & 7)
                        n = c >> 3
                    else:
                        m = c - 32
                        on = self.ram[pmb + 0x180 + yb] & 1 << (2 * (m >> 1) + 1 - (m & 1))
                        n = m >> 1
                    if on:
                        bg = p[0xD012 + n]
                fg = (bg & 0xF0) | (pf1 & 0x0E)
                cb, cf = rgb(bg), rgb(fg)
                for b in range(8):
                    px[32 + c * 8 + b, y] = cf if bits & 0x80 >> b else cb
                if p[0xD00D] and not self.pm.get(0xD01D, 0):   # player 0, written directly:
                    w = (1, 2, 1, 4)[p[0xD008] & 3]            # in front, the text keeps
                    for b in range(8):                         # PF1's brightness over it
                        cc = 48 + c * 4 + b // 2               # (this pixel's color clock)
                        k = (cc - p[0xD000]) // w
                        if 0 <= k < 8 and p[0xD00D] & 0x80 >> k:
                            on = bits & 0x80 >> b
                            pc = p[0xD012]
                            px[32 + c * 8 + b, y] = rgb((pc & 0xF0) | (pf1 & 0x0E) if on else pc)
        img.resize((W * scale, H * scale), Image.NEAREST).save(path)

    def screen(self):
        """The GRAPHICS 0 screen as text (inverse letters shown lowercase)."""
        if not self.regs.get(0xD400, 0) & 0x20:
            return '(ANTIC DMA off)'
        dl = self.regs[0xD402] | self.regs[0xD403] << 8
        fl = self.frame_lines
        f0 = (self.line // fl - 1) * fl        # the last whole frame
        if any(f0 + 8 < ln < f0 + fl for ln, _, _ in self.dlw):
            return self._screen_rewritten(f0)
        rows, addr, scan = [], 0, 8
        unreadable = self.font_empty()          # (the docstring: a font in an empty socket)
        codes = set()                           # (--font: the characters shown)
        # SIM_PMKEEP=1: show the mask even after P/M is switched off (the auto
        # responder finishes the keyboard test before most snapshot times)
        pmb = self.pm.get(0xD407, 0) << 8 if self.pm.get(0xD01D, 0) == 3 or os.environ.get('SIM_PMKEEP') and 0xD407 in self.pm else None
        for _ in range(64):
            op = self.peek(dl)
            if op == 0x41:
                break
            if op & 0x0F == 0:
                dl += 1
                scan += (op >> 4 & 7) + 1
                continue
            if op & 0x40:
                addr = self.peek(dl + 1) | self.peek(dl + 2) << 8
                dl += 3
            else:
                dl += 1
            row = ''
            for i, c in enumerate(cells := [self.peek(addr + i) for i in range(40)]):
                if op & 0x0F == 2:              # (--font: text lines only, not bitmaps)
                    codes.add((c & 0x7F, i > 0 and cells[i - 1] == 0x0F))
                ch = c & 0x7F
                ch = chr(ch + 32) if ch < 64 else '^v[]'[ch - 0x5C] if 0x5C <= ch < 0x60 else '~'
                row += '?' if unreadable else ch.lower() if c & 0x80 and ch.isalpha() else (
                    '#' if c & 0x80 and ch == ' ' else ch)
            row = row.rstrip()
            if pmb is not None:     # double-line P/M: columns with color behind them
                y = scan // 2
                cols = ''.join('=' if self.ram[pmb + 0x200 + (c >> 3) * 0x80 + y] & 0x80 >> (c & 7)
                               else ' ' for c in range(32))
                cols += ''.join('=' if self.ram[pmb + 0x180 + y] & 1 << (2 * (m >> 1) + 1 - (m & 1))
                                else ' ' for m in range(8))
                if cols.strip():
                    row += '\n  |' + cols.rstrip()
            rows.append(row)
            addr += 40
            scan += 8
        self.check_font(codes)
        return '\n'.join(f'{i:2d}|{r}' for i, r in enumerate(rows))


class PicoAtari(Atari):
    """--pico (the lockstep: the docstring): the machine with the purple
    Pico's Fu 9000 in its cartridge port, run by the A8PicoCart fork's bus
    sim on the other end of a pipe (pico: cycles.py's PicoLink). The
    cartridge's side of every access is asked of it, cycle by cycle:
      $8000-$BFFF  a read or a write: RD4 ($8000-$9FFF) or RD5 says who
                   answers. High: the machine's RAM (and BASIC) is off
                   there, and a read gives the byte the Pico drove; with
                   none, or a late one, the machine's empty bus (iobus()),
                   and the miss is logged. Low: the machine's own, as
                   with no cartridge.
      $D500-$D5FF  a read: the Pico's byte, or the empty bus (logged).
      TRIG3        an XL/XE's: RD5.
    Nothing here knows the cartridge's bytes: car stays None until the
    bus sim says its big cart's read loop runs; then the image is the
    model (car, caron, carbank, switched by the $D5xx accesses as without
    --pico) for the run's own lines (the hand-over, cartridge:), never
    for a byte read. peek() (the screen as text) gives the last byte the
    Pico gave at an address while its RD line is high."""

    def __init__(self, *a, **k):
        Atari.__init__(self, *a, **k)
        self.pico = None         # the PicoLink
        self.pdma = False        # ANTIC has the bus (main wraps Antic.dma)
        self.prd4 = self.prd5 = False   # RD4, RD5 as the last answer had them
        self.pbyte = bytearray(b'\xFF' * 0x4000)   # $8000-$BFFF: the last byte the Pico gave there
        self.pcar = None         # (the image, its start bank): the model, once it runs
        self.pnomodel = False    # a type this side has no bank model of: no cartridge: lines after its start
        self.pat = None          # the line the big cart's read loop was first seen running
        self.pmiss = {'late': 0, 'none': 0, 'd5none': 0, 'd5edge': 0}   # the misses, by kind
        self.pfight = {'write': 0, 'rdlow': 0}   # D0-D7 driven in a write, or with RD low

    def _pans(self, ans):
        self.prd4, self.prd5 = ans.rd4, ans.rd5
        if ans.engine and self.pat is None:
            self.pat = self.line
            self.car, self.carbank = self.pcar
            self.caron = True
            self.carlog.append((self.line, f'bank {self.carbank}'))
            print(f'pico: the cartridge runs at {self.line / LINES_PER_MS / 1000:.3f} s '
                  f'(clock {self.mpu.processorCycles}): the big cart\'s read loop')

    def _carsel(self, a, v=None):
        if not self.pnomodel:
            Atari._carsel(self, a, v)

    def _miss(self, n, a, late, v):
        k = 'late' if late else 'd5none' if a & 0xFF00 == 0xD500 else 'none'
        if late and a == 0xD500 and self.pat is None:
            k = 'd5edge'         # (the menu's poll of $D500 met the instant the cart's answer began or changed)
        self.pmiss[k] += 1
        if self.pmiss[k] <= 8:
            if k == 'd5none':    # (no answer by design: not a late read, not K5's)
                print(f'pico: d5none at {n} ${a:04X}: the empty bus read, ${v:02X}')
            elif k == 'd5edge':
                print(f'pico: d5edge at {n} ${a:04X}: the empty bus read, ${v:02X}')
            else:
                print(f'pico: late read at {n} ${a:04X}' + ('' if late else ' (nothing driven)')
                      + f': the empty bus read, ${v:02X}')

    def __getitem__(self, a):
        if type(a) is not int or not (0x8000 <= a < 0xC000 or a & 0xFF00 == 0xD500
                                      or a == 0xD013 and self.xl):
            return Atari.__getitem__(self, a)
        n = self.mpu.processorCycles
        if a == 0xD013:          # TRIG3: RD5, as the Pico holds it now
            ans = self.pico.ask(n, a, 1, int(self.prd5), self.pdma)
            self._pans(ans)
            return int(ans.rd5)
        if a >= 0xD500:
            base = self.iobus(a)
            if self.car is not None:
                self._carsel(a)
            ans = self.pico.ask(n, a, 1, base, self.pdma)
            self._pans(ans)
            if ans.data is None or ans.late:
                self._miss(n, a, ans.late, base)
                return base
            return ans.data
        on, self.caron = self.caron, False
        base = Atari.__getitem__(self, a)   # what the machine has there by itself
        self.caron = on
        ans = self.pico.ask(n, a, 1, base, self.pdma)
        self._pans(ans)
        if ans.rd5 if a >= 0xA000 else ans.rd4:
            if ans.data is None or ans.late:
                v = self.iobus(a)
                self._miss(n, a, ans.late, v)
            else:
                v = ans.data
            self.pbyte[a - 0x8000] = v
            return v
        if ans.data is not None or ans.late:
            self.pfight['rdlow'] += 1
        return base

    def __setitem__(self, a, v):
        if not 0x8000 <= a < 0xC000:
            return Atari.__setitem__(self, a, v)   # ($D5xx: the model's bank, _carsel)
        ans = self.pico.ask(self.mpu.processorCycles, a, 0, v, self.pdma)
        self._pans(ans)
        if ans.data is not None or ans.late:
            self.pfight['write'] += 1
        if ans.rd5 if a >= 0xA000 else ans.rd4:
            return               # the cartridge holds the line: no RAM there
        on, self.caron = self.caron, False
        Atari.__setitem__(self, a, v)
        self.caron = on

    def peek(self, a):
        a &= 0xFFFF
        if 0x8000 <= a < 0xC000 and (self.prd5 if a >= 0xA000 else self.prd4):
            return self.pbyte[a - 0x8000]
        return self.ram[a]


def _dl_at(hw, t):
    """The display-list pointer as the CPU had last written it by line t."""
    lo = hi = None
    for ln, r, v in hw.dlw:
        if ln > t:
            break
        if r == 0xD402:
            lo = v
        else:
            hi = v
    lo = hw.regs.get(0xD402, 0) if lo is None else lo
    hi = hw.regs.get(0xD403, 0) if hi is None else hi
    return lo | hi << 8


def _rows_rewritten(self, f0):
    """The text rows (scan line, address) of the frame from line f0 when the
    CPU rewrote the display-list pointer while it was drawn (the dead test
    picks each row's line that way): ANTIC fetches each instruction at its
    row's first line, from wherever the pointer was last set before then."""
    p = _dl_at(self, f0 + 7)
    out, scan, last, addr = [], 8, f0 + 7, 0
    for _ in range(64):
        t = f0 + scan
        if any(last <= ln < t for ln, _, _ in self.dlw):    # (a write in a row's first line
            p = _dl_at(self, t - 1)     # is after ANTIC's fetch there: from the next row on. With
            #                             last < ln it was never taken: SETDL and DMA on in one
            #                             line, a turn's first frame drawn from the list before)
        last = t
        op = self.peek(p)
        if op in (0x41, 0x01) or scan >= 248:
            break
        if op & 0x0F == 0:
            p += 1
            scan += (op >> 4 & 7) + 1
            continue
        addr = self.peek(p + 1) | self.peek(p + 2) << 8 if op & 0x40 else addr
        p += 3 if op & 0x40 else 1
        out.append((scan, addr))
        addr += 40
        scan += 8
    return out


def _dma_at(hw, t):
    """DMACTL as the CPU had last written it by line t."""
    v = hw.dma0
    for ln, x in hw.dmaw:
        if ln >= t:             # (written in line t: after ANTIC's fetch there, Task 9b)
            break
        v = x
    return v


def _screen_rewritten(self, f0):
    """_rows_rewritten's rows as text; a row whose first line came with the
    display list's DMA off (DMACTL bit 5) blank, as --shot draws it: ANTIC
    fetched nothing there (a check may turn its screen on in the
    frame it writes the pointer, the pointer before that leading nowhere)."""
    rows = []
    unreadable = self.font_empty()
    codes = set()
    for scan, addr in _rows_rewritten(self, f0):
        if not _dma_at(self, f0 + scan) & 0x20:
            rows.append('')
            continue
        row = ''
        for i, c in enumerate(cells := [self.peek(addr + i) for i in range(40)]):
            codes.add((c & 0x7F, i > 0 and cells[i - 1] == 0x0F))
            ch = c & 0x7F
            ch = chr(ch + 32) if ch < 64 else '^v[]'[ch - 0x5C] if 0x5C <= ch < 0x60 else '~'
            row += '?' if unreadable else ch.lower() if c & 0x80 and ch.isalpha() else (
                '#' if c & 0x80 and ch == ' ' else ch)
        rows.append(row.rstrip())
    self.check_font(codes)
    return '\n'.join(f'{i:2d}|{r}' for i, r in enumerate(rows))


Atari._screen_rewritten = _screen_rewritten
Atari._rows_rewritten = _rows_rewritten


def forge(hw, spec):
    """--forge ADDR=CRC,...: make the stand-in ROM chip at ADDR (D800, E000 or
    F000, 400/800 sizes) hit that CRC32, by solving for its last 4 bytes
    (CRC32 is affine over GF(2)), so tape 3's ROM names can be tested
    without real ROM images."""
    import zlib
    size = {0xD800: 0x800, 0xE000: 0x1000, 0xF000: 0x1000}
    for item in spec.split(','):
        addr, want = (int(x, 16) for x in item.split('='))
        body = bytes(hw[a] for a in range(addr, addr + size[addr] - 4))
        base = zlib.crc32(body + bytes(4))
        cols = [zlib.crc32(body + (1 << i).to_bytes(4, 'little')) ^ base for i in range(32)]
        rows = [(cols[i], 1 << i) for i in range(32)]     # (crc effect, x bits)
        x, need = 0, base ^ want
        for bit in range(32):                              # Gaussian elimination
            piv = next(k for k in range(bit, 32) if rows[k][0] >> bit & 1)
            rows[bit], rows[piv] = rows[piv], rows[bit]
            for k in range(32):
                if k != bit and rows[k][0] >> bit & 1:
                    rows[k] = (rows[k][0] ^ rows[bit][0], rows[k][1] ^ rows[bit][1])
        for bit in range(32):
            if need >> bit & 1:
                x ^= rows[bit][1]
        tail = x.to_bytes(4, 'little')
        assert zlib.crc32(body + tail) == want
        for i, v in enumerate(tail):
            hw.romover[addr + size[addr] - 4 + i] = v


SIOV = 0xE459
XITVBV = 0xE462


def push(mpu, hw, v):
    hw.ram[0x100 + mpu.sp] = v & 0xFF
    mpu.sp = (mpu.sp - 1) & 0xFF


def pull(mpu, hw):
    mpu.sp = (mpu.sp + 1) & 0xFF
    return hw.ram[0x100 + mpu.sp]


def vbi(mpu, hw):
    """A VBI NMI. With the OS in, do what its NMI handler does before
    JMP (VVBLKI): push A, X, Y. With the OS out (XL/XE), the CPU takes the
    vector from RAM at $FFFA. A VVBLKI still pointing into the OS (its own
    VBI) isn't modelled: those NMIs are skipped."""
    if hw.os_out():
        vec = hw.ram[0xFFFA] | hw.ram[0xFFFB] << 8
        regs = ()
    else:
        hw.trap(hw[0xFFFA] | hw[0xFFFB] << 8)   # (--romtrap: through the ROM's handler)
        vec = hw.ram[0x222] | hw.ram[0x223] << 8
        regs = (mpu.a, mpu.x, mpu.y)
        if vec >= 0xC000:
            # the OS's own VBI (the disk loader runs with it): its frame count
            # (stage 1, every frame: RTCLOK $12-$14, low byte $14 first; ATRACT
            # $4D up as that wraps: the loader's retry by itself waits on $14,
            # dload.asm's dl_wp) and its shadow copies, the screen and the
            # border as they will look
            for a in (0x14, 0x13, 0x12):
                hw.ram[a] = (hw.ram[a] + 1) & 0xFF
                if a == 0x14 and not hw.ram[a]:
                    hw.ram[0x4D] = (hw.ram[0x4D] + 1) & 0xFF
                if hw.ram[a]:
                    break
            for reg, sh in ((0xD01A, 0x2C8), (0xD017, 0x2C5), (0xD018, 0x2C6),
                            (0xD400, 0x22F), (0xD402, 0x230), (0xD403, 0x231),
                            (0xD409, 0x2F4), (0xD401, 0x2F3)):
                hw[reg] = hw.ram[sh]
            return
    push(mpu, hw, mpu.pc >> 8)
    push(mpu, hw, mpu.pc)
    push(mpu, hw, mpu.p & ~mpu.BREAK)
    mpu.p |= mpu.INTERRUPT
    for r in regs:
        push(mpu, hw, r)
    mpu.pc = vec
    hw.nmis += 1


def xitvbv(mpu, hw):
    mpu.y = pull(mpu, hw)
    mpu.x = pull(mpu, hw)
    mpu.a = pull(mpu, hw)
    mpu.p = pull(mpu, hw) | mpu.UNUSED
    lo = pull(mpu, hw)
    mpu.pc = lo | pull(mpu, hw) << 8


def cas_records(path):
    import struct
    d, p, out = open(path, 'rb').read(), 0, []
    while p < len(d):
        ln = struct.unpack('<H', d[p + 4:p + 6])[0]
        if d[p:p + 4] == b'data':
            out.append(d[p + 8:p + 8 + ln])
        p += 8 + ln
    return out


def siov(mpu, hw, stream, disk=None, diskerr=None, taperr=None):
    """Stand-in for the OS's SIOV, held to what the OS listing says the call
    needs. Cassette reads: the cassette DCB as RBLOK builds it, short gaps;
    taperr [N, the tape then]: the Nth record read fails (a timeout, $8A),
    once, and the tape is played again from where SIOV's first read found
    it (the later part's own -partN file, put in by hand).
    Disk reads (an .atr, drive 1): command R, 128 bytes, about 0.11 s a
    sector (an 810); diskerr {sector: times} fails a sector that often
    ($90, the drive's error). Both need interrupts running (VBI timers,
    serial IRQs). Anything else is a timeout ($8A)."""
    m = hw.ram
    hw.skctl = 0x13          # the OS's SIO ends in its receive mode, SKCTL $13
    irq_ok = not mpu.p & mpu.INTERRUPT and hw.regs.get(0xD40E, 0) & 0x40
    if disk is not None and m[0x300] == 0x31:
        sec = m[0x30A] | m[0x30B] << 8
        buf = m[0x304] | m[0x305] << 8
        ok = (m[0x301] == 1 and m[0x302] == 0x52 and m[0x303] == 0x40
              and m[0x308] | m[0x309] << 8 == 128)
        if not ok or not irq_ok:
            status = 0x8A
            print(f'SIOV timeout ({"DCB" if not ok else "interrupts off"})')
        elif not 1 <= sec <= len(disk) // 128 or diskerr.get(sec, 0) > 0:
            if sec in diskerr:
                diskerr[sec] -= 1
            status = 0x90
        else:
            for k in range(128):
                hw[buf + k] = disk[(sec - 1) * 128 + k]
            status = 1
        mpu.processorCycles += int(0.11 * 1.79e6)
        m[0x303] = status
        mpu.y = status
        mpu.p = (mpu.p & ~(mpu.NEGATIVE | mpu.ZERO)) | (mpu.NEGATIVE if status & 0x80 else 0)
        lo = m[0x100 + ((mpu.sp + 1) & 0xFF)]
        hi = m[0x100 + ((mpu.sp + 2) & 0xFF)]
        mpu.sp = (mpu.sp + 2) & 0xFF
        mpu.pc = ((hi << 8) | lo) + 1
        return
    dcb_ok = (m[0x300] == 0x60 and m[0x302] == 0x52 and m[0x303] == 0x40 and
              m[0x304] | m[0x305] << 8 == 0x3FD and m[0x308] | m[0x309] << 8 == 131
              and m[0x30B] & 0x80)
    if taperr and dcb_ok and irq_ok:
        taperr[1] = taperr[1] or list(stream)
        taperr[0] -= 1
    if taperr and not taperr[0] and dcb_ok and irq_ok:
        stream[:] = taperr[1]
        status = 0x8A
        print(f'SIOV timeout (--taperr) at {hw.line / LINES_PER_MS / 1000:.1f} s')
    elif dcb_ok and irq_ok and stream:
        rec = stream.pop(0)
        m[0x3FD:0x3FD + 131] = rec[:131]
        status = 1
        mpu.processorCycles += int((132 * 10 / 600 + 0.26) * 1.79e6)
    else:
        status = 0x8A
        why = 'DCB' if not dcb_ok else 'interrupts off' if not irq_ok else 'tape end'
        print(f'SIOV timeout ({why})')
    m[0x303] = status
    mpu.y = status
    mpu.p = (mpu.p & ~(mpu.NEGATIVE | mpu.ZERO)) | (mpu.NEGATIVE if status & 0x80 else 0)
    lo = m[0x100 + ((mpu.sp + 1) & 0xFF)]
    hi = m[0x100 + ((mpu.sp + 2) & 0xFF)]
    mpu.sp = (mpu.sp + 2) & 0xFF
    mpu.pc = ((hi << 8) | lo) + 1


KEYCODES = [0x00, 0x01, 0x02, 0x05, 0x06, 0x07, 0x08, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E,
            0x0F, 0x10, 0x12, 0x15, 0x16, 0x17, 0x18, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E,
            0x1F, 0x20, 0x21, 0x22, 0x23, 0x25, 0x26, 0x27, 0x28, 0x2A, 0x2B, 0x2C,
            0x2D, 0x2E, 0x2F, 0x30, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39,
            0x3A, 0x3C, 0x3D, 0x3E, 0x3F]   # every key all machines have


WALK = [0x1F, 0x1E, 0x1A, 0x18, 0x1D, 0x1B, 0x33]   # keys 1-7: the menu order


class Auto:
    """Answers tape 3's prompts as a person would, from the screen text.
    deny: prompt words to answer No to; skip: keys to leave unpressed."""
    PROMPTS = ['HEARD ALL', 'PRESS EVERY KEY', 'PRESS START, SELECT AND OPTION',
               'PRESS START, SELECT, OPTION', 'HEARD IT?',
               'MOVE EACH STICK', 'UNPLUG ALL PADDLES', 'TURN EACH', 'LOOKS RIGHT?',
               'LOOKS OK?']        # (the three-ways plan's rows: LOOKS OK?)

    def __init__(self, hw, deny, skip, menuwalk=False, walk=None, skiponce=False):
        self.hw, self.deny, self.skip, self.seen = hw, deny, skip, set()
        self.menuwalk, self.walk = menuwalk or bool(walk), 0
        self.keys = walk or WALK          # the menu keys, in turn
        self.skiponce = skiponce

    def check(self):
        text = self.hw.screen()
        # the menu: its key line at a row's start (the RAM tapes' page test
        # shows the program's own pages, strings and all, as a jumble on top)
        if '|START=RUN  SELECT=DOWN' in text or '|SPACE/START/]=RUN' in text:   # (rows are 'NN|text';
            # the three-ways plan's menu: its stick's right arrow read as ']')
            sel = [l for l in text.splitlines() if any(c.islower() for c in l[3:])]
            sig = 'MENU|' + '|'.join(sel)
            if '|zp ' in sig:                  # (the first test's line: after the last test, the end)
                return
            if sig not in self.seen:
                self.seen = {x for x in self.seen if x.startswith('MENU|')}
                self.seen.add(sig)          # (a test run again is answered again)
                when = self.hw.line + int(1000 * LINES_PER_MS)
                if self.menuwalk and self.walk < len(self.keys):   # a test by its key
                    self.hw.press(when, 'KB', self.keys[self.walk])
                    self.walk += 1
                else:                         # START: the highlighted line (the
                    self.hw.press(when, 'CON', 1)            # next test, then the results)
            return
        if 'DEAD TEST -- PASS' in text:      # the dead test's pass loops until a press
            return                           # (the flow-first plan's C14): left alone,
                                             # as a person watching it would (GO8M presses)
        if ('START = GO ON' in text or 'START=GO ON' in text or 'ANY KEY=GO ON' in text or 'ANY OTHER KEY=GO ON' in text
                or 'ANY OTHER KEY=MENU' in text or re.search(r'\|SPACE/START/.=(GO ON|MENU)', text)):
            # a result that waits (the three-ways plan's row 22: SPACE/START/right, the arrow any
            # glyph: bank 0's own font has it where this reads '~'): one
            ln = self.hw.line        # press, as a person would (a tap during a tone
            lines = text.splitlines()  # counts, and a second could leak into the next test)
            sig = 'GOON|' + lines[0] + '|' + '|'.join(l for l in lines if 'TEST ' in l or 'PASS' in l)
            if sig not in self.seen and not any(e > ln for st, e, k, v in self.hw.presses if k == 'CON'):
                self.seen.add(sig)
                self.hw.press(ln + 4000, 'CON', 1)
            return
        for p in self.PROMPTS:          # at a row's start (test 7's page 2: column
            if f'|{p}' not in text and f'| {p}' not in text:   # 1), not inside the
                continue                # page test's jumble of the program's bytes
            lines = text.splitlines()         # the header names the test; a
            sig = p + '|' + lines[0] + '|' + '|'.join(  # result line is no new prompt
                l for l in lines if 'VOICE' in l)
            if sig in self.seen:
                continue
            self.seen.add(sig)
            self.answer(p, text)

    def answer(self, p, text):
        hw, t = self.hw, self.hw.line
        step = int(0.35 * 1000 * LINES_PER_MS)
        if p == 'PRESS EVERY KEY':
            codes = KEYCODES[:len(KEYCODES) - self.skip]
            if self.skiponce:
                self.skip = 0
            for i, c in enumerate(codes):
                hw.press(t + (i + 1) * step, 'KB', c | (0x80 if c == 0x3F else 0))
            n = len(codes) + 1
            hw.press(t + n * step, 'SHIFT')
            hw.press(t + (n + 1) * step, 'BREAK')
            hw.press(t + (n + 3) * step, 'CON', 1)
        elif p.startswith('PRESS START'):
            for i, bit in enumerate((1, 2, 4)):
                hw.press(t + (i + 1) * 2 * step, 'CON', bit)
        else:
            yes = not any(d in text for d in self.deny)
            when = t + int(2.5 * 1000 * LINES_PER_MS)
            if p in ('HEARD IT?', 'LOOKS RIGHT?', 'LOOKS OK?', 'HEARD ALL'):
                if hw.nopokey:                  # (no keyboard: START, SELECT)
                    hw.press(when, 'CON', 1 if yes else 2)
                else:
                    hw.press(when, 'KB', 0x2B if yes else 0x23)
            else:
                hw.press(when, 'CON', 1)        # START


def tones(events):
    """AUDC1 on/off pairs -> [(start_ms, len_ms, audf, colbk)]."""
    out, audf, col, on = [], 0, 0, None
    for line, reg, v in events:
        if reg == 0xD200:
            audf = v
        elif reg == 0xD01A:
            col = v
        elif reg == 0xD201:
            if v & 0x0F and on is None:
                on = (line, audf, col)
            elif not v & 0x0F and on is not None:
                out.append((on[0] / LINES_PER_MS, (line - on[0]) / LINES_PER_MS,
                            on[1], on[2]))
                on = None
    return out


SPK_GAP = 10            # ms: changes of the speaker's bit further apart are two beeps


def speaker(events):
    """GTIA's speaker line (CONSOL bit 3, $D01F; each write that changes
    CONSOL is an event) -> its beeps, [(start_ms, len_ms, hz)]: changes of
    bit 3 no more than SPK_GAP ms apart are one beep (four changes at
    least: one or two are a click), its pitch its periods (changes / 2)
    over its length."""
    bit, edges = 0, []
    for line, reg, v in events:
        if reg == 0xD01F and v & 8 != bit:
            bit = v & 8
            edges.append(line)
    out, run = [], []
    for ln in edges + [None]:
        if run and (ln is None or ln - run[-1] > SPK_GAP * LINES_PER_MS):
            if len(run) >= 4:
                n = (run[-1] - run[0]) / LINES_PER_MS
                out.append((run[0] / LINES_PER_MS, n, (len(run) - 1) / 2 / n * 1000))
            run = []
        if ln is not None:
            run.append(ln)
    return out


NAMES = {72: 'L', 35: 'S', 144: 'E', 60: 'J', 47: 'J', 40: 'J'}


def decode(ts):
    """Tones -> code string like 'L2 S5 E | L2 S5 E', groups split on >500 ms
    gaps, report repeats on >2 s gaps."""
    s, prev_end, grp = [], None, []
    def flush():
        if grp:
            s.append(f'{grp[0]}{len(grp)}' if grp[0] in 'LS' else
                     ''.join(grp) if grp[0] == 'J' else grp[0] * len(grp))
    for start, ln, f, col in ts:
        n = NAMES.get(f, '?')
        if n == '?':
            continue            # the alive chirp is a sweep, not a code tone
        gap = None if prev_end is None else start - prev_end
        if gap is not None and (gap > 500 or n != grp[0]):
            flush()
            grp = []
            if gap > 2000:
                s.append('|')
        grp.append(n)
        prev_end = start + ln
    flush()
    return ' '.join(s)


_TRACE = [None]                 # --cycletrace's writer, while its run is on
PICOFAIL = 3                    # --pico: the exit status when the bus sim's verdict isn't PASS
PICO_WAIT = 300                 # --pico: wall s a pipe write or an answer may take; past it the bus
                                # sim hangs and is stopped (cycles.PicoLink's wait): an answer
                                # takes milliseconds, a pipe's worth of records under a second
_PICO = [None]                  # --pico: (the link, the bus sim's process), while its run is on


def main():
    """The run (_main), and however it ends (an error, a sys.exit before
    its loop is done) --cycletrace's records so far written and its file
    closed: the trace then has no end mark, it was cut short. A run that
    ends as it should has written its end mark by then. --pico the same:
    the pipe closed with no end mark, the bus sim's own lines printed; and
    a bus sim that went first (PicoLink's RuntimeError) ends the run with
    that as its message."""
    gone = None
    try:
        _main()
    except RuntimeError as e:
        if not str(e).startswith('the lockstep:'):
            raise
        gone = str(e)
    finally:
        trace, _TRACE[0] = _TRACE[0], None
        if trace is not None:
            trace.cut()
        pico, _PICO[0] = _PICO[0], None
        if pico is not None:               # (--pico: the run ended early: the pipe closed, the bus sim's
            if pico[0] is not None:        # last words kept)
                pico[0].cut()
            else:                          # (PicoLink() failed: the pipe's ends are still the process's)
                for f in (pico[1].stdin, pico[1].stdout):
                    try:
                        f.close()
                    except Exception:
                        pass
            try:
                pico[1].wait(30)
            except Exception:
                pico[1].kill()
                pico[1].wait()
            pico[2].seek(0)
            for ln in pico[2].read().decode('utf-8', 'replace').splitlines():
                print('pico| ' + ln.encode('ascii', 'backslashreplace').decode())
    if gone:
        sys.exit('sim.py: ' + gone)


def _main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tape', help='a .cas (boot stage, then later stages read via SIOV), '
                    'an .xex, a .car, an .atr (the boot disk) or a raw boot .bin')
    ap.add_argument('--ram', type=lambda x: int(x, 0), default=0xC000)
    ap.add_argument('--memlo', type=lambda x: int(x, 0), default=0x1CFC,
                    help='.xex: MEMLO as DOS leaves it (DOS 2.5: $1CFC)')
    ap.add_argument('--stuck', action='append', default=[],
                    help='BANK:BIT:LEVEL, LO-HI:BIT:LEVEL, xN:BIT:LEVEL or ax:BIT:LEVEL (repeatable)')
    ap.add_argument('--axlon', choices=('core', 'cfff', 'd7xx', 'mosaic'),
                    help="a 400/800's Axlon-type RAM card: the MiSTer core's, or the Incognito's; d7xx: its register at $D700-$D7FF, 2 banks; "
                         "mosaic: a Mosaic 64K's 4K banks at $C000, by a write to $FFC0 up. core and cfff with --xl: $CFFF, the OS in")
    ap.add_argument('--axstart', type=int, help="--axlon: the register's byte at power-on (core, d7xx 0; cfff 255; a Mosaic's bank 0, 255 none in)")
    ap.add_argument('--axbanks', type=int, choices=(2, 4, 8, 16, 32, 36, 64, 128, 256),
                    help='--axlon cfff, d7xx, mosaic (4; 36 three boards): a card of so many banks; the register\'s bits above them are not decoded, and bank 0 is main RAM')
    ap.add_argument('--xram', choices=sorted(XRAM),
                    help='an XL/XE with a port B RAM expansion (the MiSTer core\'s decode, address_decoder.vhdl): the bank bits, ANTIC with the '
                         'CPU or by bit 5, a 256K Rambo\'s $8x group main RAM; --stuck xN:BIT:LEVEL a bit of its bank N (from 0)')
    ap.add_argument('--incog', choices=('colleen', 'colleen-axlon', 'xl1088'),
                    help='an Incognito board (incognito.vhd): $D383 and $D384 read its bytes, and a write to $D380-$D3FF fails the run '
                         '(incog: WRITE). colleen: an 800\'s map, its extra RAM off (48K, as the core starts); colleen-axlon: its 1 MB on, '
                         '64 banks by $CFFF, 0 main RAM; xl1088: its XL/XE map, 1088K')
    ap.add_argument('--snapram', metavar='BANK:LO:HI',
                    help='all main RAM ($0000-$FFFF as RAM, under the ROMs too) and every extra bank as the CPU first fetches at LO in '
                         'cartridge bank BANK (hex addresses), against the same when it first fetches at HI after that: one line, '
                         '"snapram: the same" or "snapram: DIFFER" with the first places, and the writes to the bank register between '
                         'the two ($D301, a 400/800\'s $CFFF). Not compared: pages 0, 1 and 6 (xr.asm\'s scratch, the stack, its '
                         'copy) and $0361-$0362, $0366, its two counts and its register (a walk of the banks puts every byte back)')
    ap.add_argument('--pbstuck', metavar='BIT:LEVEL', action='append', default=[],
                    help="a port B bit as the MMU sees it (a select line stuck: the bank decoder's, and the OS's, bit 0, BASIC's, 1, "
                         "the game's, 6, the self-test's, 7; a read of port B still gives the latch)")
    ap.add_argument('--xgone', type=int, action='append', default=[], metavar='N',
                    help='extra bank N (from 0) is not there and the empty bus is random, as the fault core\'s One extra bank with its Empty reads')
    ap.add_argument('--axstuck', metavar='BIT:LEVEL', action='append', default=[],
                    help="--axlon's and --incog colleen-axlon's: a bit of the bank register as the card's decoder sees it (the fault "
                         "core's Bank select stuck: 2:1)")
    ap.add_argument('--mmufight', action='append', default=[], choices=('os', 'self', 'basic'),
                    help='that ROM switched out still answers, together with the RAM beneath it: each bit reads low if either '
                         'has it low (the fault suite\'s N18); writes reach the RAM')
    ap.add_argument('--stuckat', metavar='SECS[:UNTIL]',
                    help="--stuck's bit (main RAM) sticks only from SECS seconds on (to UNTIL)")
    ap.add_argument('--mirror', action='store_true')
    ap.add_argument('--ramalias', action='append', default=[],
                    help='LO-HI:LINE, address line A<LINE> reads 0 at the RAM there')
    ap.add_argument('--seconds', type=float, default=40,
                    help='simulated time to run after the tests finish')
    ap.add_argument('--xl', action='store_true',
                    help="ROM at $C000 (XL/XE); port B's latch and DDRB start at $FF, as "
                    "the fault core's PIA resets them (a real 6520's reset, 0: --piareset real)")
    ap.add_argument('--xe', action='store_true', help='130XE: --xl plus 64K extended RAM')
    ap.add_argument('--xealias', action='store_true', help='extended bank 3 is bank 2')
    ap.add_argument('--xejunk', action='store_true',
                    help='130XE: extended RAM holds random bytes at power-on, as real RAM does')
    ap.add_argument('--pal', action='store_true')
    ap.add_argument('--kb', default='', help='CODE:SECS[:HOLD],...  a key by its KBCODE (hex), e.g. BE:2:8 = CTRL+S from 2 s for 8 s; '
                    'SHIFT, CONTROL or BREAK for CODE: that key alone (SKSTAT bit 3; bit 7 of the '
                    "KBCODE that comes meanwhile; IRQST's BREAK bit, at its press)")
    ap.add_argument('--busnoise', action='store_true',
                    help='400/800: $C000-$CFFF (nothing there) reads back random bytes')
    ap.add_argument('--key', default='', help='seconds at which a key is pressed, e.g. 3,30')
    ap.add_argument('--snap', default='', help='seconds at which to print the screen')
    ap.add_argument('--shot', default='', help='SECS:FILE.png,... : save the screen as a picture')
    ap.add_argument('--shoton', action='append', default=[],
                    help='TEXT@SECS@FILE.png : a picture SECS after TEXT first shows on screen (^TEXT: at a row start)')
    ap.add_argument('--osrom', help='a real OS ROM file (10K 400/800 or 16K XL/XE; --xegs: '
                    "the XEGS's 32K too) instead of the stand-in")
    ap.add_argument('--xegs', action='store_true',
                    help='an XE Game System: --xl with the game ROM at $A000 (PORTB bit 6 = 0)')
    ap.add_argument('--game', help="--xegs: the 8K game ROM (not with the 32K --osrom, which has it)")
    ap.add_argument('--gamepoke', default='',
                    help='--xegs: ADDR=VAL,... (hex, $A000-$BFFF): game ROM bytes changed')
    ap.add_argument('--basic', help='a real 8K BASIC ROM: XL/XE built in, or a 400/800 cartridge')
    ap.add_argument('--slot', action='store_true',
                    help='with --basic: a cartridge in the slot, on an XL/XE too (TRIG3 = 1)')
    ap.add_argument('--nochip', action='append', default=[],
                    help='D800 or E000: that 400/800 OS chip pulled (reads float); D000: no self-test ROM')
    ap.add_argument('--rompoke', default='',
                    help='ADDR=VAL,... (hex): OS ROM bytes changed (a bad chip)')
    ap.add_argument('--romstuck', action='append', default=[], help='LO-HI:BIT:LEVEL (hex range, BIT 1-based)')
    ap.add_argument('--romfill', action='append', default=[], help='LO-HI:VAL (hex)')
    ap.add_argument('--romflaky', action='append', default=[],
                    help='LO-HI:BIT (1-based), inverted half the reads; LO-HI:BIT:N, '
                    'inverted on the first N reads there, then right; LO-HI:BIT:P (0.1), '
                    'inverted with chance P a read; LO-HI:BIT:@MS, held MS ms a stretch, '
                    'each stretch inverted on a fair coin')
    ap.add_argument('--romalias', action='append', default=[], help='LO-HI:LINE, address line A<LINE> reads 0')
    ap.add_argument('--basicflaky', action='append', default=[],
                    help='LO-HI:BIT (1-based): that bit of the --basic ROM inverted half the reads')
    ap.add_argument('--swapchips', action='store_true', help='400/800: the $E000 and $F000 chips swapped')
    ap.add_argument('--romchip', action='append', default=[], help='ADDR=FILE: that 400/800 chip from another 10K image')
    ap.add_argument('--sockets', default='D=FP,E=E,F=F',
                    help='400/800: SOCKET=CHIP,... which chip (FP, E, F or -) sits in socket D, E, F')
    ap.add_argument('--fight', choices=('and', 'flaky'), default='and',
                    help='400/800: two chips answering at once: the AND of their bytes, '
                    'or with the bits they differ in random per read')
    ap.add_argument('--emptyread', choices=('addr', 'ff', 'noise'), default='addr',
                    help='400/800: no chip answering ($C000-$CFFF too) reads the address '
                    'high byte, $FF or a random byte')
    ap.add_argument('--carpoke', default='',
                    help='BANK:ADDR=VAL,... (hex address and value): a .car byte changed')
    ap.add_argument('--palflag', action='store_true', help="GTIA's PAL register reads PAL, the frame NTSC's (a bad or a PAL GTIA)")
    ap.add_argument('--dtres', type=lambda h: (bytes.fromhex(h.split(':')[0]).ljust(21, b'\0'), int(h.split(':')[1], 16) if ':' in h else None),
                    metavar='HEX[:MM]',
                    help="a .car: the dead test's results for the suite (DTRES, $0340, a number a row as the suite has them: the "
                         "dead test's rows in rows.txt's order but the MMU's; then the RAM rows' masks, 0 if not given; the MMU's, "
                         "DT_MMU, MM, or as the dead test leaves a good machine's: OK on an XL/XE, none on a 400/800; the extra "
                         "banks' two not run, as it leaves them), put in RAM at power-on and over the dead test's own at the hand-over; none: "
                         'what is there')
    ap.add_argument('--vcounttop', type=int, default=None,
                    help='VCOUNT stops at this value (a bad ANTIC; the frame goes on)')
    ap.add_argument('--vcountstuck', type=int, default=None,
                    help='VCOUNT always reads this value (a bad ANTIC; WSYNC and the frames go on)')
    ap.add_argument('--vcountat', metavar='SECS[:UNTIL]', help='--vcountstuck only from SECS seconds on (to UNTIL)')
    ap.add_argument('--vcountbit', action='append', default=[], metavar='B=V',
                    help="VCOUNT's reads with bit B (0-7) stuck at V (0 or 1): a bad ANTIC output, VCOUNT's alone "
                         "(repeatable; B=V,B=V too)")
    ap.add_argument('--gtiadead', action='store_true', help="GTIA's collisions never report")
    ap.add_argument('--pokeydead', action='store_true',
                    help='RANDOM reads $FF, timer 1 never runs out')
    ap.add_argument('--nopokey', action='store_true',
                    help="no POKEY: $D200-$D2FF read the machine's empty bus (400/800: "
                    '--emptyread, $D2 by default; XL/XE: $FF; 130XE: anything) and keep nothing')
    ap.add_argument('--nopokeyat', type=float, default=None, metavar='SECS',
                    help='as --nopokey from SECS seconds on (POKEY answers before)')
    ap.add_argument('--pokeyt4dead', action='store_true',
                    help='timer 4 never runs out (RANDOM and timer 1 alive)')
    ap.add_argument('--pokeyt2dead', action='store_true',
                    help='timer 2 never runs out (RANDOM and timers 1, 3, 4 alive)')
    ap.add_argument('--pokeyt4until', type=float, default=None, metavar='SECS',
                    help='with --pokeyt4dead: timer 4 dead only until SECS seconds, then working')
    ap.add_argument('--pokeyt4from', type=float, default=None, metavar='SECS',
                    help='timer 4 never runs out from SECS seconds on (RANDOM, timers 1 and 2 alive)')
    ap.add_argument('--realline', action='store_true',
                    help="WSYNC lets the CPU go on at cycle 105 and VCOUNT steps at cycle 111 "
                    "(the chip's line timing; the default: both at a line's start)")
    ap.add_argument('--noantic', action='store_true',
                    help="no ANTIC: $D400-$D4FF read the machine's empty bus and keep nothing; "
                    'WSYNC returns at once, no DMA, no NMI, no picture')
    ap.add_argument('--turbo', type=int, default=1, choices=(1, 2, 4, 8, 16),
                    help="the CPU N times as fast (the MiSTer's turbo); the chips as they are")
    ap.add_argument('--seed', type=int, default=None,
                    help="the seed of --emptyread noise's, --fight flaky's and a 130XE's empty "
                    "bus's random bits (9 if not given); given, --romflaky's, --basicflaky's "
                    "and --floatnoise's too (5 and 11 if not); with --cycles, RANDOM's numbers "
                    "(13 + 6997 N, 13 if not given)")
    ap.add_argument('--piadead', action='store_true', help='DDRA and DDRB read $FF')
    ap.add_argument('--piaglitch', default=None, metavar='SECS[:WHAT]',
                    help="one misread at or after SECS s, once (a pia glitch: line); WHAT: "
                    "back (the default): a DDRB read while it holds $04 (the PIA probe's "
                    "test value) reads $00; store: the probe's first read of DDRB (its LDX: "
                    "the store), not $00, reads $00; ctl: its first read of PBCTL (its LDX), "
                    "bit 2 clear, reads it set")
    ap.add_argument('--nopia', action='store_true',
                    help="no PIA: $D300-$D3FF read the machine's empty bus (400/800: "
                    '--emptyread, $D3 by default; XL/XE: $FF; 130XE: anything) and keep nothing')
    ap.add_argument('--nogtia', action='store_true',
                    help="no GTIA: $D000-$D0FF read the machine's empty bus (as --nopia) and "
                    "writes there are lost (the speaker too; the screen still draws here, "
                    "the core's goes blank)")
    ap.add_argument('--nopiaat', default=None, metavar='SECS[:UNTIL]',
                    help='as --nopia from SECS seconds on (the PIA answers before)')
    ap.add_argument('--nogtiaat', type=float, default=None, metavar='SECS',
                    help='as --nogtia from SECS seconds on (GTIA answers before)')
    ap.add_argument('--conbounce', default=None, metavar='KEY:SECS:MS[:UP]',
                    help="a console key's contact bouncing: for MS ms from SECS each CONSOL "
                    'read finds its line flipped from the read before (down first; UP: up first)')
    ap.add_argument('--joybounce', default=None, metavar='PORT:MS',
                    help='a worn stick in port PORT (1 or 2): a pressed contact opens at random, '
                    'the choice new every MS ms (a power of two, 1 to 128); it never presses by itself')
    ap.add_argument('--on', action='append', nargs=2, default=[], metavar=('COND', 'ACTIONS'),
                    help="a press when the screen says so: COND [~][!]TEXT[@SECS] (TEXT on the screen, "
                    "!: not; quiet for a second, ~: not asked; SECS more), ACTIONS KB:CODE, CON:KEY, "
                    "JOY:DIR each [:HOLD], HALT:SECS, with commas, or -; given again: in turn")
    ap.add_argument('--pot', type=int, default=228, metavar='VAL',
                    help='POT0-7 read VAL, a paddle in every port (228: nothing plugged in)')
    ap.add_argument('--onend', type=float, default=None, metavar='SECS',
                    help='stop SECS after the last --on has fired')
    ap.add_argument('--kbdead', action='store_true',
                    help='the keyboard dead, POKEY answering: no key press ever comes')
    ap.add_argument('--condead', action='store_true',
                    help='the console keys dead, GTIA answering: no --con or --pick press comes')
    ap.add_argument('--piaa0', type=int, default=None, choices=(0, 1), metavar='LEVEL',
                    help="A0 doesn't reach the PIA (its RS1, pin 35, at LEVEL 0 or 1): "
                    '$D300 = $D301, $D302 = $D303')
    ap.add_argument('--piaa1', type=int, default=None, choices=(0, 1), metavar='LEVEL',
                    help="A1 doesn't reach the PIA (its RS0, pin 36, at LEVEL 0 or 1): "
                    '$D300 = $D302, $D301 = $D303')
    ap.add_argument('--piaaat', type=lambda s: s if s == 'ho' else float(s), default=None,
                    metavar='SECS', help='--piaa0/--piaa1 from SECS seconds on (wired before); '
                    "ho: from the dead test's hand-over on (a .car)")
    ap.add_argument('--ctllog', action='store_true',
                    help="log the PIA's control registers (pia ctl: lines)")
    ap.add_argument('--pialog', action='store_true',
                    help="log the CPU's writes to the PIA by site (pia write: lines)")
    ap.add_argument('--ramlog', metavar='LO-HI',
                    help='log the writes to RAM at LO-HI (hex) by site (ram write: BANK PC COUNT at the end; -1: no bank)')
    ap.add_argument('--piareset', choices=('core', 'real'), default='core',
                    help="the PIA at power-on (a .car only): core, the fault core's reset (port "
                    "B's latch and DDRB $FF); real, a 6520's (every register 0: port B's pins "
                    "the pull-ups, a 1 written to DDRB drives its pin low)")
    ap.add_argument('--floatnoise', nargs='?', const=0xFF, default=0, metavar='MASK', type=lambda s: int(s, 16),
                    help='no RAM and no ROM below $C000 reads a random byte each read (MASK: those bits alone, hex)')
    ap.add_argument('--ramc000', action='store_true',
                    help='400/800: RAM at $C000-$CFFF (a 64K upgrade)')
    ap.add_argument('--hole', action='append', default=[],
                    help='LO-HI (hex): no RAM there; reads float, writes are lost')
    ap.add_argument('--dmabus', action='store_true',
                    help='400/800: $A000-$BFFF with nothing there reads $00 while DMACTL is on')
    ap.add_argument('--palette', default=SHARE + '/ntsc.act',
                    help='768-byte RGB palette for --shot (the MiSTer core palette)')
    ap.add_argument('--flaky', help='BANK:BIT:P[:FROM]  a bit (1-based) of RAM bank BANK '
                    '(1-3: 16K each from $0000) that reads wrong with chance P per read; from FROM '
                    'seconds on (0: from the start): a fault that comes after the RAM test passed')
    ap.add_argument('--leak', help='LO-HI:SECS  a refresh fault: a page there reads $00 once '
                    'SECS pass with no CPU access to it')
    ap.add_argument('--insert', nargs=2, metavar=('SECONDS', 'CAS'),
                    help='start playing another tape (e.g. a -part2.cas) at that time')
    ap.add_argument('--auto', action='store_true', help="answer tape 3 prompts (the suite's "
                    "waits; not the dead test's pass, which loops until a press)")
    ap.add_argument('--until', type=float, help='stop at this simulated time (s)')
    ap.add_argument('--deny', default='', help='with --auto: answer No where the screen shows these (comma list)')
    ap.add_argument('--skip', type=int, default=0, help='with --auto: leave this many keys unpressed')
    ap.add_argument('--walk', help='with --auto: menu digits to press in turn, e.g. 22')
    ap.add_argument('--skiponce', action='store_true', help='--skip only the first keyboard test')
    ap.add_argument('--menuwalk', action='store_true',
                    help='with --auto: run the menu tests one at a time by their keys')
    ap.add_argument('--peek', help='LO-HI: print these BSS bytes (hex offsets) at the end')
    ap.add_argument('--forge', help='ADDR=CRC32,...: stand-in 400/800 OS chips with these CRCs')
    ap.add_argument('--pick', default='START:1',
                    help='.car: the console key pressed at the menu, and when (s): START or SELECT')
    ap.add_argument('--con', default='',
                    help='console keys pressed, e.g. START:52,SELECT:60 (seconds)')
    ap.add_argument('--joy', default='',
                    help='joystick 1, e.g. DOWN:52,FIRE:60 (UP, DOWN, LEFT, RIGHT, FIRE; seconds[:hold]); '
                    "FIRE2: stick 2's fire (TRIG1); S2UP, S2DOWN, S2LEFT, S2RIGHT: stick 2 "
                    "(PORTA bits 4-7)")
    ap.add_argument('--diskerr', default='',
                    help='.atr: SECTOR[:TIMES],... sectors that fail to read (once, or TIMES times)')
    ap.add_argument('--taperr', type=int, metavar='N',
                    help='.cas: the Nth record a later part\'s loader reads (SIOV) fails once, a '
                    'timeout; the tape is then played again from that first read\'s place (the '
                    'part\'s own -partN file)')
    ap.add_argument('--bss', type=lambda x: int(x, 0),
                    help='where the program keeps its BSS page, for the end report (the 32k+ image: its BSS label)')
    ap.add_argument('--bssb', type=lambda x: int(x, 0),
                    help="the long memory test's copy B's BSS page: --peek prints it too (BSSB)")
    ap.add_argument('--events', help='write every logged register write (line, register, value) to this '
                    'file; a bank switch as $D500, the bank ($80 off)')
    ap.add_argument('--font', help="the suite's own font (1K, tools/mkfont.py's build/sfont.bin): "
                    'a font: line for every character shown whose glyph differs from it '
                    "(where the screen's font isn't the OS ROM's)")
    ap.add_argument('--romtrap', action='store_true',
                    help="after the dead test's hand-over: every instruction fetched from ROM at "
                    '$C000-$FFFF (an NMI through the ROM too) as a romtrap: line')
    ap.add_argument('--cpustop', metavar='@LABEL|[BANK:]ADDR',
                    help="the CPU stops at LABEL's first fetch (a dead bank's, from "
                         "build/dead<N>.lab next to the .car) or at ADDR (hex; BANK: only "
                         "while that cartridge bank is in): nothing runs from there, time goes on")
    ap.add_argument('--cycles', action='store_true',
                    help="the 6502 cycle by cycle (tools/cycles.py): its every bus cycle, "
                         "the dummy reads and writes too, and a cycles: line at the end")
    ap.add_argument('--resethold', type=float, default=None, metavar='MS',
                    help='--cycles: the reset hold at power-on, ms (35 on a 400/800, 300 on '
                         'an XL/XE)')
    ap.add_argument('--corereset', action='store_true',
                    help="--cycles: the PIA, GTIA's CONSOL latch, the 6502 and ANTIC at the reset's "
                         "end as the fault core's reset leaves them (the cross-check against it)")
    ap.add_argument('--pico', metavar='UF2',
                    help="--cycles: the lockstep: the Fu 9000's firmware in the cartridge port, "
                         "run by the A8PicoCart fork's bus sim (with --picofs)")
    ap.add_argument('--picofs', metavar='IMG', help="--pico: the Pico's flash file system image")
    ap.add_argument('--picomap', metavar='MAP', help="--pico: the firmware's map (default: UF2 with .elf.map)")
    ap.add_argument('--picoopt', default='', metavar='OPTS', help='--pico: more bus sim options (s5writes, lateat=N, ...)')
    ap.add_argument('--picosim', metavar='FILE',
                    help="--pico: the fork's tests/sim/bus_sim.mjs (default: under $A8PICOCART)")
    ap.add_argument('--cycletrace', metavar='FILE',
                    help='--cycles: every bus cycle written to FILE as the run goes, the cycle '
                         'trace (docs/design/cycle-trace-format.md)')
    ap.add_argument('-v', action='store_true')
    a = ap.parse_args()
    if a.cycles:                           # (the docstring's --cycles: what works with it)
        ok = {'tape', 'cycles', 'resethold', 'corereset', 'cycletrace', 'xl', 'osrom', 'ram', 'stuck', 'until',
              'seconds', 'snap', 'events', 'v', 'pick', 'con', 'key', 'kb', 'joy', 'palette', 'seed',
              'pico', 'picofs', 'picomap', 'picoopt', 'picosim'}
        given = sorted('--' + k for k, v in vars(a).items()
                       if k not in ok and v != ap.get_default(k))
        if given:
            ap.error(f'--cycles: not with {", ".join(given)} (the machine: --xl, --osrom, '
                     '--ram, --stuck, --resethold, --corereset; the keys: --pick, --con, --key, --kb, '
                     '--joy; the run: --until, --seconds, --snap, --events, --cycletrace, --seed, -v; '
                     'the lockstep: --pico, --picofs, --picomap, --picoopt, --picosim)')
        if not a.osrom or not a.tape.lower().endswith('.car'):
            ap.error('--cycles: a cartridge (.car) and --osrom, the real OS it starts from')
        if a.pico:
            if not a.picofs:
                ap.error("--pico: with --picofs IMG, the Pico's flash file system image")
            if a.corereset:
                ap.error("--pico: not with --corereset (the Pico's power-on is a real one)")
            a.picosim = a.picosim or (os.environ.get('A8PICOCART')
                                      and str(Path(os.environ['A8PICOCART']) / 'tests' / 'sim' / 'bus_sim.mjs'))
            if not a.picosim or not Path(a.picosim).is_file():
                ap.error("--pico: --picosim FILE, the A8PicoCart fork's tests/sim/bus_sim.mjs "
                         '(or A8PICOCART, its root, in the environment)')
            a.picomap = a.picomap or (a.pico[:-4] if a.pico.lower().endswith('.uf2') else a.pico) + '.elf.map'
            for f in (a.pico, a.picofs, a.picomap):
                if not Path(f).is_file():
                    ap.error(f'--pico: no file {f}')
        elif a.picofs or a.picomap or a.picoopt or a.picosim:
            ap.error('--picofs, --picomap, --picoopt, --picosim: with --pico')
    elif a.pico or a.picofs or a.picomap or a.picoopt or a.picosim:
        ap.error('--pico: with --cycles')
    elif a.resethold is not None:
        ap.error('--resethold: with --cycles')
    elif a.corereset:
        ap.error('--corereset: with --cycles')
    elif a.cycletrace:
        ap.error('--cycletrace: with --cycles')
    cpustop = None                         # (bank or None, address): --cpustop
    if a.cpustop:
        if a.cpustop.startswith('@'):      # a dead bank's label: its bank's .lab
            name = a.cpustop[1:].upper()
            found = []
            for f in Path(a.tape).resolve().parent.glob('dead*.lab'):
                if not f.stem[4:].isdigit():
                    continue
                for ln in open(f, encoding='latin-1'):
                    q = ln.split()
                    if len(q) == 3 and q[2] == name:
                        found.append((int(f.stem[4:]), int(q[1], 16)))
            if len(found) != 1:
                sys.exit(f'--cpustop {a.cpustop}: {len(found)} dead banks have the label '
                         f'(build/dead<N>.lab next to {a.tape}): one, please')
            cpustop = found[0]
        else:
            bk, _, ad = a.cpustop.rpartition(':')
            cpustop = (int(bk) if bk else None, int(ad, 16))
    stopped = False

    stuck, xstuck = [], []                 # (--stuck, each given)
    for spec in a.stuck:
        if spec.startswith(('x', 'ax:')):
            bank, bit, lvl = spec.lstrip('x').split(':')
            m = 1 << (int(bit) - 1)
            xstuck.append((bank if bank == 'ax' else int(bank), 0xFF if int(lvl) else 0xFF ^ m, m if int(lvl) else 0))
            continue
        where, bit, lvl = spec.split(':')
        bit, lvl = int(bit), int(lvl)
        m = 1 << (bit - 1)
        if '-' in where:                   # an address range: LO-HI
            lo, hi = (int(x, 16) for x in where.split('-'))
        else:
            lo, hi = (int(where) - 1) * 0x4000, int(where) * 0x4000
        stuck.append((lo, hi, 0xFF if lvl else 0xFF ^ m, m if lvl else 0))

    stream = []                            # records left on the tape
    xex = car = disk = None
    if a.tape.lower().endswith('.xex'):
        # Load it as DOS does: segment by segment, INITAD after any segment
        # that sets it, RUNAD at the end (xex_next, in the main loop). The
        # image is the biggest segment; it runs at $0800.
        raw = open(a.tape, 'rb').read()
        assert raw[:2] == b'\xff\xff', 'not an Atari binary file'
        xex, i = [], 2
        while i < len(raw):
            if raw[i:i + 2] == b'\xff\xff':
                i += 2
            st, en = struct.unpack('<HH', raw[i:i + 4])
            xex.append((st, raw[i + 4:i + 5 + en - st]))
            i += 5 + en - st
        img = max((d for _, d in xex), key=len)
    elif a.tape.lower().endswith('.car'):
        # The OS's cold start finds the cartridge and runs it (CARTRUN at
        # $BFFA, in the bank it starts in: 0; an older 8 Mbit MaxFlash,
        # type 42, starts in 127); RAMTOP stops below it. A diag
        # cartridge ($BFFD bit 7) is entered at ($BFFE) before any of that.
        raw = open(a.tape, 'rb').read()
        ctype = struct.unpack('>I', raw[4:8])[0]
        # (--pico: any type the firmware runs. Every byte and both RD lines
        # are the Pico's, and this side's model, for the cartridge: lines
        # only, is kept for the four types it knows: nomodel)
        nomodel = bool(a.pico) and ctype not in (1, 41, 42, 75)
        assert raw[:4] == b'CART' and (nomodel or ctype in (1, 41, 42, 75)), 'not a .car of type 1, 41, 42, 75'
        car = bytearray(raw[16:])
        assert nomodel or len(car) == {1: 0x2000, 41: 0x20000}.get(ctype, 0x100000)
        for kv in (x for x in a.carpoke.split(',') if x):
            bk, rest = kv.split(':')
            ad, v = rest.split('=')
            car[int(bk) * 0x2000 + int(ad, 16) - 0xA000] = int(v, 16)
        carstart = 127 if ctype == 42 else 0
        img = bytes(6)                     # (the image: whichever the menu copies)
    elif a.tape.lower().endswith('.atr'):
        # The OS's disk boot: sector 1's header says how many sectors and
        # where; it loads them there and calls load+6 (as a tape boot).
        raw = open(a.tape, 'rb').read()
        assert raw[:2] == bytes([0x96, 0x02]), 'not an .atr'
        disk = raw[16:]
        img = disk[:disk[1] * 128]
    elif a.tape.lower().endswith('.cas'):
        recs = cas_records(a.tape)
        nrec = recs[0][4]
        img = b''.join(r[3:131] for r in recs[:nrec])
        stream = recs[nrec + 1:]           # the OS boot also reads the EOF
    else:
        img = open(a.tape, 'rb').read()
    load = img[2] | img[3] << 8
    to_line = lambda t: int(float(t) * 1000 * LINES_PER_MS)
    keys = [(to_line(t), to_line(t) + to_line(0.25)) for t in a.key.split(',') if t]
    snaps = sorted(to_line(t) for t in a.snap.split(',') if t)
    snapram = [int(x, 16 if i else 10) for i, x in enumerate(a.snapram.split(':'))] + [None] if a.snapram else None     # (bank, LO, HI, the first)
    hw = (PicoAtari if a.pico else Atari)(a.ram, stuck, a.mirror, a.xl or a.xe or a.xegs, a.pal, keys,
                                          a.xe, xstuck)
    if a.ramlog:
        lo, hi = (int(x, 16) for x in a.ramlog.split('-'))
        ramcls, ramwr = type(hw), {}

        def logged(self, ad, v):
            if type(ad) is int and lo <= ad < hi:
                k = (self.carbank if self.caron else -1, self.mpu.pc - 1 & 0xFFFF)
                ramwr[k] = ramwr.get(k, 0) + 1
            ramcls.__setitem__(self, ad, v)
        hw.__class__ = type("RamLog", (ramcls,), {'__setitem__': logged})
        import atexit
        atexit.register(lambda: print(*(f'ram write: {b} {pc:04X} {n}' for (b, pc), n in sorted(ramwr.items())), sep='\n'))
    hw.busnoise = a.busnoise
    hw.vtop = a.vcounttop
    hw.palflag |= a.palflag
    hw.vstuck = a.vcountstuck
    if a.vcountat is not None:
        if a.vcountstuck is None:
            ap.error('--vcountat needs --vcountstuck')
        at, _, to = a.vcountat.partition(':')
        hw.vstuckline = to_line(at), to_line(to) if to else 1 << 60
    for t in (t for x in a.vcountbit for t in x.split(',') if t):
        m = re.fullmatch(r'([0-7])=([01])', t.strip())
        if not m:
            ap.error(f'--vcountbit {t}: B=V, a bit 0-7 and 0 or 1')
        b = 1 << int(m[1])
        hw.vand, hw.vor = (hw.vand & ~b & 0xFF, hw.vor & ~b) if m[2] == '0' else (hw.vand, hw.vor | b)
    hw.gtiadead, hw.pokeydead, hw.piadead = a.gtiadead, a.pokeydead, a.piadead
    if a.piaglitch is not None:
        m = re.fullmatch(r'(\d+(?:\.\d*)?)(?::(back|store|ctl))?', a.piaglitch.strip())
        if not m:
            ap.error(f'--piaglitch {a.piaglitch}: SECS[:WHAT], WHAT back, store or ctl')
        hw.piaglitch = int(float(m[1]) * 1000 * LINES_PER_MS)
        hw.piaglitchk = m[2] or 'back'
    hw.nopokey = a.nopokey or a.nopokeyat is not None
    if a.nopokeyat is not None:
        if a.nopokey:
            ap.error('--nopokeyat: POKEY out from SECS on; --nopokey is from power-on')
        hw.nopokeyline = to_line(a.nopokeyat)
    hw.pokeyt4dead = a.pokeyt4dead
    hw.pokeyt2dead = a.pokeyt2dead
    if a.pokeyt4until is not None:
        if not a.pokeyt4dead:
            ap.error('--pokeyt4until needs --pokeyt4dead')
        hw.t4until = to_line(a.pokeyt4until)
    if a.pokeyt4from is not None:
        hw.t4from = to_line(a.pokeyt4from)
    hw.noantic = a.noantic
    hw.realline = a.realline
    hw.turbo = a.turbo
    hw.seed(a.seed)
    hw.nopia, hw.nogtia = a.nopia or a.nopiaat is not None, a.nogtia or a.nogtiaat is not None
    if a.nopiaat is not None:
        if a.nopia:
            ap.error('--nopiaat: the PIA out from SECS on; --nopia is from power-on')
        at, _, to = a.nopiaat.partition(':')
        hw.nopialine, hw.nopiaend = to_line(at), to_line(to) if to else 1 << 60
    if a.nogtiaat is not None:
        if a.nogtia:
            ap.error('--nogtiaat: GTIA out from SECS on; --nogtia is from power-on')
        hw.nogtialine = to_line(a.nogtiaat)
    hw.pot = a.pot
    if a.joybounce:
        port, ms = a.joybounce.split(':')
        if port not in ('1', '2') or int(ms) not in (1, 2, 4, 8, 16, 32, 64, 128):
            ap.error('--joybounce PORT:MS: PORT 1 or 2, MS a power of two, 1 to 128')
        hw.joybounce = (to_line(int(ms) / 1000), {'1': 0, '2': 4}[port])
    hw.deadin = ('KB', 'SHIFT', 'CONTROL', 'BREAK') * a.kbdead + ('CON',) * a.condead
    if a.kbdead:
        hw.keys.clear()                    # (--key's)
    if a.conbounce:
        key, at, ms, *up = a.conbounce.split(':')
        if up not in ([], ['UP']):
            ap.error('--conbounce KEY:SECS:MS[:UP]')
        hw.conbounce = [to_line(at), to_line(at) + to_line(float(ms) / 1000),
                        {'START': 1, 'SELECT': 2, 'OPTION': 4}[key.upper()], len(up)]
    if a.piareset == 'real':               # (the docstring: a cartridge's power-on;
        if car is None:                    # a tape, a disk or a program starts as the OS
            ap.error('--piareset real: a .car only (a tape, a disk or an executable starts '
                     "after the OS's cold start, which sets the PIA: not modelled here)")
        hw.reset6520()
    if a.piaaat == 'ho' and car is None:
        ap.error("--piaaat ho: a .car only (the dead test's hand-over)")
    hw.piaa(a.piaa0, a.piaa1, a.piaaat)
    hw.ramc000 = a.ramc000
    if a.ramc000:                    # its power-on contents: anything
        hw.ram[0xC000:0xD000] = bytes((i * 7 + 3) & 0xFF for i in range(0x1000))
    hw.slot = a.slot
    hw.holes = [tuple(int(x, 16) for x in h.split('-')) for h in a.hole]
    hw.nochip = [{'D000': (0xD000, 0xD800), 'D800': (0xD800, 0xE000), 'E000': (0xE000, 0xF000)}[c.upper()]
                 for c in a.nochip]
    for kv in (x for x in a.rompoke.split(',') if x):
        k, v = kv.split('=')
        hw.romover[int(k, 16)] = int(v, 16)
    rng = lambda w: tuple(int(x, 16) for x in w.split('-'))
    for spec in a.romstuck:
        w, bit, lvl = spec.split(':')
        m = 1 << (int(bit) - 1)
        hw.romstuck.append((*rng(w), 0xFF if int(lvl) else 0xFF ^ m, m if int(lvl) else 0))
    for spec in a.romfill:
        w, val = spec.split(':')
        hw.romfill.append((*rng(w), int(val, 16)))
    for spec in a.romflaky:
        w, bit, *n = spec.split(':')
        m = 1 << (int(bit) - 1)
        if not n:
            hw.romflaky.append((*rng(w), m, 0.5))
        elif n[0].startswith('@'):           # held MS ms a stretch
            hw.romslow.append([*rng(w), m, max(1, round(float(n[0][1:]) * LINES_PER_MS)), -1, False])
        elif '.' in n[0]:                    # chance P a read
            hw.romflaky.append((*rng(w), m, float(n[0])))
        else:                                # the first N reads
            hw.romsettle.append([*rng(w), m, int(n[0])])
    for spec in a.basicflaky:
        w, bit = spec.split(':')
        hw.basicflaky.append((*rng(w), 1 << (int(bit) - 1)))
    for spec in a.romalias:
        w, line = spec.split(':')
        hw.romalias.append((*rng(w), 1 << int(line)))
    for spec in a.ramalias:
        w, line = spec.split(':')
        hw.ramalias.append((*rng(w), 1 << int(line)))
    hw.swapchips = a.swapchips
    for spec in a.romchip:
        k, f = spec.split('=', 1)
        hw.romchip[int(k, 16)] = Path(f).read_bytes()
        assert len(hw.romchip[int(k, 16)]) == 0x2800, '--romchip: a 10K 400/800 image'
    socks = dict(HOME)
    for kv in (x for x in a.sockets.split(',') if x):
        s, _, c = kv.upper().partition('=')
        if s not in HOME or c not in (*CHIPS, '-'):
            sys.exit(f'--sockets {a.sockets}: SOCKET=CHIP,... (socket D, E or F; chip FP, E, F or -)')
        socks[s] = c
    if hw.xl and (socks != HOME or a.fight != 'and' or a.emptyread != 'addr'):
        sys.exit('--sockets, --fight and --emptyread: a 400/800 only (no --xl or --xe)')
    hw.board, hw.fight, hw.emptyread = board(socks), a.fight, a.emptyread
    hw.dmabus = a.dmabus
    hw.floatnoise = a.floatnoise
    if a.romtrap:
        hw.romtraps = [0]
    if a.font:
        hw.ownfont = Path(a.font).read_bytes()
        assert len(hw.ownfont) == 0x400, '--font: a 1K font (tools/mkfont.py)'
        # the ROM fonts' arrows (the three-ways plan's Task 4: the dead banks' and bank 0's
        # font, $BC00) at $40-$43 are the suite's $5C-$5F (deadtest/main.asm, tape1's ARB);
        # sfont.bin, the RAM copy's, has them blank there: a RAM-font screen showing $40-$43
        # still gets its font: line (Task 9b)
        hw.ownfont = hw.ownfont[:0x200] + hw.ownfont[0x2E0:0x300] + hw.ownfont[0x220:]
    if car is not None:
        hw.skctl = 0x03                    # no SIO before a cartridge: the OS's 3
    for k in (x for x in a.kb.split(',') if x):
        c, t, *h = k.split(':')
        if c.upper() in ('SHIFT', 'CONTROL', 'BREAK'):     # that key alone (active()'s kinds)
            hw.press(to_line(t), c.upper(), None, float(h[0]) if h else 0.25)
            continue
        hw.press(to_line(t), 'KB', int(c, 16), float(h[0]) if h else 0.25)
    if a.osrom:
        hw.osrom = Path(a.osrom).read_bytes()
        if len(hw.osrom) == 0x8000:        # the XEGS's one chip: the game, BASIC, the OS
            if not a.xegs or a.basic or a.game:
                sys.exit("a 32K --osrom is the XEGS's: with --xegs, without --basic and --game")
            hw.game, hw.basic, hw.osrom = hw.osrom[:0x2000], hw.osrom[0x2000:0x4000], hw.osrom[0x4000:]
        assert len(hw.osrom) in (0x2800, 0x4000), 'an OS ROM is 10K or 16K (--xegs: or 32K)'
    if a.basic:
        hw.basic = Path(a.basic).read_bytes()
        assert len(hw.basic) == 0x2000, 'a BASIC ROM is 8K'
    if a.game:
        if not a.xegs:
            sys.exit("--game: the XEGS's (--xegs)")
        hw.game = Path(a.game).read_bytes()
        assert len(hw.game) == 0x2000, 'a game ROM is 8K'
    if a.xegs and (hw.game is None or hw.basic is None or hw.osrom is None or len(hw.osrom) != 0x4000):
        sys.exit('--xegs: --osrom with the 32K file, or the 16K OS with --basic and --game')
    if a.gamepoke:
        if hw.game is None:
            sys.exit("--gamepoke: the XEGS's game ROM (--xegs)")
        hw.game = bytearray(hw.game)
        for kv in a.gamepoke.split(','):
            k, v = kv.split('=')
            hw.game[int(k, 16) - 0xA000] = int(v, 16)
    shots = sorted((to_line(t), f) for t, f in (x.split(':', 1) for x in a.shot.split(',') if x))
    if shots:
        palette = Path(a.palette).read_bytes()
        if hw.osrom is None:
            sys.exit('--shot needs --osrom (the screen font comes from it)')
        font = hw.osrom[0x2000:0x2400] if len(hw.osrom) == 0x4000 else hw.osrom[0x800:0xC00]
    when = [[x, to_line(d), f, None]   # [text, delay, file, due line]
            for x, d, f in (t.split('@', 2) for t in a.shoton)]
    if when and not shots:
        palette = Path(a.palette).read_bytes()
        if hw.osrom is None:
            sys.exit('--shoton needs --osrom (the screen font comes from it)')
        font = hw.osrom[0x2000:0x2400] if len(hw.osrom) == 0x4000 else hw.osrom[0x800:0xC00]
    next_look = 0
    # --on: [[(text, absent)], quiet, more lines, actions] in turn; on_n the one waited for, on_ok
    # its looks running with the text right, on_at the line it fired at, on_snap the looks due
    ons = [[[(t.lstrip('!'), t[:1] == '!') for t in c.lstrip('~').split('@')[0].split('&&')], c[:1] != '~',
            to_line(c.split('@')[1]) if '@' in c else 0, acts] for c, acts in a.on]
    on_n = on_ok = on_look = on_since = 0
    on_at, on_snap = None, []
    JOYBIT = {'UP': 1, 'DOWN': 2, 'LEFT': 4, 'RIGHT': 8, 'FIRE': 1, 'FIRE2': 1,
              'S2UP': 0x10, 'S2DOWN': 0x20, 'S2LEFT': 0x40, 'S2RIGHT': 0x80}
    if a.forge:
        forge(hw, a.forge)
    hw.xealias = a.xealias
    if a.xejunk:
        hw.ext[:] = random.Random(7).randbytes(0x10000)
    if a.incog:
        if hw.xl != (a.incog == 'xl1088') or a.axlon or a.xram:
            ap.error('--incog: colleen and colleen-axlon a 400/800, xl1088 with --xl; no --axlon or --xram with it')
        hw.incog = 0x80 if hw.xl else 0x90       # ($D384: 1, m36, 0, Colleen, 0000)
        a.axlon, a.xram = 'cfff' * (a.incog == 'colleen-axlon'), 'meg1088' * hw.xl
    if a.xram:
        if not hw.xl or a.xe:
            ap.error('--xram: with --xl')
        hw.xram = XRAM[a.xram]
        hw.ext = bytearray(random.Random(7).randbytes(0x4000 << len(hw.xram[0])))
    hw.mmufight = tuple(a.mmufight)
    for b, lv in (x.split(':') for x in a.pbstuck):
        hw.pband, hw.pbor = hw.pband & ~(1 << int(b)), hw.pbor | int(lv) << int(b)
    hw.xgone = {*a.xgone}
    for b, lv in (x.split(':') for x in a.axstuck):
        hw.axband, hw.axbor = hw.axband & ~(1 << int(b)), hw.axbor | int(lv) << int(b)
    if a.axlon:
        if hw.xl and (a.xe or a.xram or a.axlon not in ('core', 'cfff')):
            ap.error('--axlon: a 400/800 only; core and cfff with --xl too, no --xe or --xram')
        hw.axlon, hw.axbank = a.axlon, (0xFF if a.axlon == 'cfff' else 0) if a.axstart is None else a.axstart
        if a.incog:
            hw.axmask = 0x3F                     # (all eight bits open the window, six pick the bank: $40, $80, $C0 are bank 0)
        elif a.axlon == 'mosaic':
            hw.axmask = (a.axbanks or 4) - 1
        elif a.axbanks or a.axlon == 'd7xx':
            hw.axsel = hw.axmask = (a.axbanks or 2) - 1
        hw.ext = bytearray(random.Random(7).randbytes(256 * 0x4000))      # (4 MB; at power-on: anything)
    if a.flaky:
        bank, bit, prob, *at = a.flaky.split(':')
        random.seed(1)
        hw.flaky = ((int(bank) - 1) * 0x4000, int(bank) * 0x4000, 1 << (int(bit) - 1),
                    float(prob), to_line(at[0]) if at else 0)
    if a.stuckat is not None:
        if not stuck:
            ap.error('--stuckat needs --stuck BANK or LO-HI')
        at, _, to = a.stuckat.partition(':')
        hw.stuckline = to_line(at), to_line(to) if to else 1 << 60
    if a.leak:
        where, secs = a.leak.split(':')
        lo, hi = (int(x, 16) for x in where.split('-'))
        hw.leak = (lo, hi, to_line(secs))
    for i in range(0x800):                 # OS state that must survive
        hw.ram[i] = (i * 7 + 3) & 0xFF
    # RAMTOP ($6A), as the OS sized it at power-on: the RAM, up to $C000,
    # and $A000 with BASIC or a cartridge in (the tapes' NEEDPG check)
    hw.ram[0x6A] = min(a.ram, 0xC000, 0xA000 if hw.basic or car else 0xC000) >> 8
    lowram_before = bytes(hw.ram[:0x800])
    tally = trace = link = None
    pfail = False                          # (--pico: the bus sim's verdict wasn't PASS)
    antic = None
    if a.cycles:                           # (the docstring's --cycles)
        import cycles
        hw.cycle_sink = tally = cycles.Tally()
        # RANDOM's numbers from a generator of its own, seeded (--seed N: 13 + 6997 N, 13 if not
        # given), so the same command gives the same trace, byte for byte
        hw.randomrand = random.Random(13 if a.seed is None else 13 + 6997 * a.seed)
        holdcyc = round((a.resethold if a.resethold is not None else 300 if hw.xl else 35)
                        * LINES_PER_MS * 114)
        if a.cycletrace:
            # the cartridge's RD4 and RD5 for the XL/XE's S4 and S5: the
            # .car types here are all 8K at $A000 (RD4 low), RD5 high while on
            # (--pico: as the Pico held them in its last answer)
            trace = cycles.TraceWriter(a.cycletrace, 'xl' if hw.xl else 'ras', holdcyc,
                                       Path(a.tape).name,
                                       rd=(lambda: (hw.prd4, hw.prd5)) if a.pico
                                       else lambda: (False, hw.caron))
            _TRACE[0] = trace               # (main() cuts it short if the run ends early)
            sink = trace.sink

            def both(c):
                tally(c)
                sink(c)
            hw.cycle_sink = both
        if a.pico:
            # the lockstep (the docstring's --pico): the bus sim, a child
            # process; its standard input the cycles, its standard output the
            # answers, its report (the standard error) kept for the end
            import subprocess
            import tempfile
            import time
            plog = tempfile.TemporaryFile()
            pcmd = ['node', '--max-old-space-size=4096', a.picosim, a.pico, 'xl' if hw.xl else 'ras',
                    'expect-pass', a.picomap, 'lockstep', *a.picoopt.split(), 'reset=por',
                    f'fs={a.picofs}', f'bigcart={ctype}', f'bcimg={a.tape}', 'settle=20', 's5clean', 'xip=7',
                    *(['tads=140'] if hw.xl else ['tads=180', 'td=148', 'rd5by=1', 'readyby=300'])]
            pproc = subprocess.Popen(pcmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=plog, bufsize=0)
            pwall = time.time()
            _PICO[0] = (None, pproc, plog)   # (main() prints its report if PicoLink() itself fails)
            pwr = os.dup(pproc.stdin.fileno())
            pproc.stdin.close()
            try:                           # (PICO_WAIT: a bus sim that hangs is stopped)
                hw.pico = link = cycles.PicoLink(pwr, pproc.stdout.fileno(), 'xl' if hw.xl else 'ras', holdcyc,
                                                 Path(a.tape).name, wait=PICO_WAIT, on_hang=pproc.kill)
            except BaseException:          # (the dup'd end closed too, so the bus sim sees its input end)
                os.close(pwr)
                raise
            _PICO[0] = (link, pproc, plog)
            inner, psink = hw.cycle_sink, link.sink

            def withpico(c):
                inner(c)
                psink(c)
            hw.cycle_sink = withpico
        antic = cycles.Antic(hw, 'xl' if hw.xl else 'ras')
        if link is not None:               # (who has the bus: ANTIC's cycles are its dma()'s)
            adma = antic.dma

            def pdma():
                hw.pdma = True
                try:
                    adma()
                finally:
                    hw.pdma = False
            antic.dma = pdma
        mpu = cycles.CycleMPU(memory=hw, antic=antic)
    else:
        mpu = MPU(memory=hw, pc=load + 6)
    hw.mpu = mpu
    mpu.sp = 0xF0
    if hw.xl:                              # port B's pins, the MMU: the pin log
        hw.pinlog = [(0, hw.pins(), hw.ddrb, hw.regs.get(0xD301, 0xFF))]
    if a.ctllog:                           # the control registers: the ctl log
        hw.ctllog = [(0, *hw.ctls())]
    if a.pialog:                           # the CPU's PIA writes: the PIA write log
        hw.pialog = {}
    # The OS's reset entry (a real --osrom only): a jump there with a
    # cartridge in (the dead test's hand-over) is the cold start again.
    # Only an entry in the OS ROM: --swapchips's vector reads the other
    # chip's bytes, $0DF0 on rev B NTSC, an address in RAM,
    # and an instruction that begins there is no cold start.
    reset_pc = hw[0xFFFC] | hw[0xFFFD] << 8 if a.osrom else None
    if reset_pc is not None and not hw.is_rom(reset_pc) or antic is not None:
        reset_pc = None                    # (--cycles: the real cold start runs there)
    dead = []                              # the dead test's results at its hand-over

    def dead_line():
        portb = sorted({v for ln, r, v in hw.events if r == 0xD301})
        return (f'dead: ddra=${hw.ddra:02X} ddrb=${hw.ddrb:02X} s=${mpu.sp:02X} '
                f'pactl=${hw.regs.get(0xD302, 0x3C):02X} pbctl=${hw.regs.get(0xD303, 0x3C):02X} '
                f'portb={",".join(f"{v:02X}" for v in portb) or "-"}')

    def car_cold():
        """The OS's cold start with the cartridge in, as far as it matters
        here: a diag cartridge ($BFFD bit 7, in the bank that is in) is
        entered at ($BFFE) before the OS sets anything up; otherwise the
        chips cleared, RAM as the OS leaves it for a cartridge (low RAM,
        RAMTOP) and CARTRUN at ($BFFA)."""
        b = hw.carbank * 0x2000 if len(car) > 0x2000 else 0
        if car[b + 0x1FFD] & 0x80:
            mpu.pc = car[b + 0x1FFE] | car[b + 0x1FFF] << 8
            return
        hw.regs.clear()
        if a.piaaat is None:               # (A1's pin at 0 from power-on: the
            hw.piaa(a.piaa0, a.piaa1)      # OS can't set them either)
        hw.ddrb = 0xFF if hw.xl else 0x00
        hw.ddra = 0x00
        hw.pins_seen()                     # (as the OS leaves them: $FF)
        for i in range(0x800):
            hw.ram[i] = (i * 7 + 3) & 0xFF
        hw.ram[0x6A] = min(a.ram, 0xA000) >> 8
        mpu.sp = 0xF0
        mpu.p |= mpu.INTERRUPT
        mpu.pc = car[b + 0x1FFA] | car[b + 0x1FFB] << 8
    XSENT = 0x0700                         # where the "DOS" loader would be
    if xex is not None:
        hw.ram[0x2E7], hw.ram[0x2E8] = a.memlo & 0xFF, a.memlo >> 8
        lowram_before = bytes(hw.ram[:0x800])

        def xex_next():                    # load on to the next INITAD or the end
            while xex:
                st, d = xex.pop(0)
                for k, v in enumerate(d):
                    hw[st + k] = v         # (RAM that isn't there keeps nothing)
                if st == 0x2E2:
                    push(mpu, hw, (XSENT - 1) >> 8)
                    push(mpu, hw, (XSENT - 1) & 0xFF)
                    mpu.pc = d[0] | d[1] << 8
                    return
            mpu.pc = hw.ram[0x2E0] | hw.ram[0x2E1] << 8
            print(f'xex loaded at {hw.line / LINES_PER_MS / 1000:.1f} s, run ${mpu.pc:04X}')
        xex_next()
    elif car is not None:
        hw.car, hw.caron, hw.carbank = car, True, carstart
        if a.pico:                         # (the image is the model only once the Pico runs it)
            hw.car, hw.caron, hw.pcar = None, False, (car, carstart)
            hw.pnomodel = nomodel
        if antic is None:
            car_cold()
        else:
            # --cycles: power-on. The PIA as its reset leaves it (a 6520's:
            # every register 0), no register written yet, then the reset
            # hold and the 6502's reset: the OS's own cold start from
            # ($FFFC), which finds the cartridge
            hw.regs.clear()
            hw.reset6520()
            if a.corereset:
                # the fault core's reset, where it isn't a real chip's: the PIA's port B
                # latch and DDRB $FF (pia.vhdl:151-153), GTIA's CONSOL latch all ones
                # (gtia.vhdl:677: CONSOL reads 0 until it is written); the 6502's and
                # ANTIC's in power_on()
                hw.regs[0xD301] = hw.ddrb = 0xFF
                hw.regs[0xD01F] = 0x0F
            hw.pinlog = [(0, hw.pins(), hw.ddrb, hw.regs[0xD301])] if hw.xl else None
            mpu.power_on(holdcyc, a.corereset)
        if not a.pico or a.pick != ap.get_default('pick'):   # (--pico: only a --pick given)
            key, at = a.pick.split(':')
            hw.press(to_line(at), 'CON', {'START': 1, 'SELECT': 2}[key.upper()])
    else:
        hw.ram[load:load + len(img)] = img
    for kv in (x for x in a.con.split(',') if x):
        key, at, *h = kv.split(':')        # KEY:SECS[:HOLD]
        hw.press(to_line(at), 'CON', {'START': 1, 'SELECT': 2, 'OPTION': 4}[key.upper()],
                 float(h[0]) if h else 0.25)
    for kv in (x for x in a.joy.split(',') if x):
        key, at, *h = kv.split(':')        # KEY:SECS[:HOLD]
        key = key.upper()
        hw.press(to_line(at), key if key in ('FIRE', 'FIRE2') else 'JOY',
                 {'UP': 1, 'DOWN': 2, 'LEFT': 4, 'RIGHT': 8, 'FIRE': 1, 'FIRE2': 1,
                  'S2UP': 0x10, 'S2DOWN': 0x20, 'S2LEFT': 0x40, 'S2RIGHT': 0x80}[key],   # stick 2: bits 4-7
                 float(h[0]) if h else 0.25)
    taperr = [a.taperr, None] if a.taperr else None
    diskerr = {}
    for kv in (x for x in a.diskerr.split(',') if x):
        sec, *n = kv.split(':')
        diskerr[int(sec)] = int(n[0]) if n else 1
    limit = None
    seen, aud_on = 0, -1                   # events looked at; the last voice-1 sound in them
    steps = 0
    entered = set()
    lowblock = False                   # SIOV was called from low RAM (an 8K tape in parts)
    lowsnap = None
    insert_at = to_line(a.insert[0]) if a.insert else None
    frame = 0
    halted = 0                             # --on's HALT: the CPU held to this line
    p1_s = p1_cur = None                   # the lowest S while test 1's readers were in page 1
    auto = Auto(hw, [d for d in a.deny.split(',') if d], a.skip, a.menuwalk,
                [0x32 if c == '0' else 0x35 if c == '8' else 0x30 if c == '9' else WALK[int(c) - 1]
                 for c in a.walk] if a.walk else None,
                a.skiponce) if a.auto else None
    next_auto = 0
    def dtput():                           # (page.asm's pg_on)
        hw.ram[0x340:0x340 + len(a.dtres[0])] = a.dtres[0]
        mm = (0 if hw.xl else 0xFF) if a.dtres[1] is None else a.dtres[1]
        hw.ram[0x35E:0x361], hw.ram[0x363:0x365] = bytes((mm, 0xFF, 0xFF)), bytes(2)
    if a.dtres:                            # (a run that starts in the suite: deadtest.py's SUITE)
        dtput()
    while True:
        if auto and hw.line >= next_auto:
            next_auto = hw.line + 8000
            if hw.regs.get(0xD400, 0) & 0x20:
                auto.check()
        f = (hw.line - 248) // hw.frame_lines      # VBI at line 248
        if f != frame and antic is None:           # (--cycles: ANTIC's NMI, on its cycle)
            frame = f
            if hw.regs.get(0xD40E, 0) & 0x40:
                vbi(mpu, hw)
        # The dead test's hand-over (the docstring): a dead bank's tail at
        # $BFE0, or (older images) the jump to the OS's reset entry
        if car is not None and not hw.handed and hw.caron and (
                mpu.pc == reset_pc or mpu.pc == 0xBFE0 and car[0x1FFD] & 0x80
                and not car[hw.carbank * 0x2000 + 0x1FFD] & 0x80):
            hw.handed = True
            notrun = f'{hw.ram[0x34E]:02X} {hw.ram[0x34F]:02X}'    # (DTRES 14 and 15, BANK 4's and BASIC's: the dead test's own)
            if a.dtres:
                dtput()
            dead.append(dead_line())
            if a.piaaat == 'ho':           # --piaaat ho: the select fault from here on
                hw.aline = max(hw.line, 1)
            if mpu.pc != reset_pc:           # (the OS's cold start fills low RAM again)
                lowram_before = bytes(hw.ram[:0x800])
                print(f'hand-over at {hw.line / LINES_PER_MS / 1000:.2f} s, bank {hw.carbank}, not run: {notrun}')
        if hw.romtraps is not None and hw.handed and hw.is_rom(mpu.pc):
            hw.trap(mpu.pc)
        if mpu.pc == XITVBV and antic is None:     # (--cycles: the OS's own, at $E462)
            xitvbv(mpu, hw)
            continue
        if insert_at is not None and hw.line >= insert_at:
            stream[:] = cas_records(a.insert[1])
            insert_at = None
            print(f'tape {a.insert[1]} started at {hw.line / LINES_PER_MS / 1000:.1f} s')
        if xex is not None and mpu.pc == XSENT:
            xex_next()
            continue
        if mpu.pc == SIOV:
            # (an 8K tape in parts: its loader is in low RAM, low.asm, $0480-$07FF)
            lowblock |= 0x480 <= (hw.ram[0x100 + ((mpu.sp + 1) & 0xFF)]
                                  | hw.ram[0x100 + ((mpu.sp + 2) & 0xFF)] << 8) < 0x800
            if lowblock and lowsnap is None:    # (the block as it loads its first part)
                lowsnap = bytes(hw.ram[0x480:0x800])
            siov(mpu, hw, stream, disk, diskerr, taperr)
            if antic is not None:          # (the shortcut skipped time: no cycles for it)
                antic.sync()
            continue
        if car is not None and mpu.pc == reset_pc and hw.caron:
            if not dead:
                dead.append(dead_line())
            car_cold()
            print(f'cold start at {hw.line / LINES_PER_MS / 1000:.2f} s, bank {hw.carbank}')
            continue
        if mpu.pc == 0x2006 and 0x2006 not in entered and xex is None and car is None:   # (not .xex: its program has code there)
            entered.add(0x2006)
            print(f'stage 2 entered at {hw.line / LINES_PER_MS / 1000:.1f} s')
        if not stopped and cpustop is not None and mpu.pc == cpustop[1] and (
                cpustop[0] is None or car is not None and hw.caron and hw.carbank == cpustop[0]):
            stopped = True
            print(f'cpustop: ${mpu.pc:04X}'
                  + (f' (bank {hw.carbank})' if cpustop[0] is not None else '')
                  + f' at {hw.line / LINES_PER_MS / 1000:.2f} s')
        if stopped or hw.line < halted:    # (--cpustop, HALT: nothing runs, time goes on)
            mpu.processorCycles += 114 * hw.turbo     # (a scan line a turn)
        else:
            mpu.step()
        steps += 1
        if car is not None:
            # The cartridge's test 1 runs its bank readers in the bottom of
            # the stack page (t_rom.asm's BWAT): the lowest S from the first
            # instruction run there to the last (the counter's lines between
            # the banks included).
            if 0x100 <= mpu.pc < 0x200:
                p1_s = p1_cur = min(mpu.sp, p1_cur if p1_cur is not None else 0xFF)
            elif p1_cur is not None and mpu.sp < p1_cur:
                p1_cur = mpu.sp
        if shots and hw.line >= shots[0][0]:
            hw.render(shots.pop(0)[1], palette, font)
        if when and hw.line >= next_look:
            next_look = hw.line + 2000
            text = hw.screen()
            for w in when:
                if w[3] is None and (w[0] in text if not w[0].startswith('^') else
                                     '|' + w[0][1:] in text):
                    w[3] = hw.line + w[1]
                if w[3] is not None and w[3] >= 0 and hw.line >= w[3]:
                    hw.render(w[2], palette, font)
                    print(f'shot {w[2]} at {hw.line / LINES_PER_MS / 1000:.1f} s')
                    w[3] = -1
        if on_n < len(ons) and hw.line >= on_look:      # --on: a look every 0.1 s
            on_look = hw.line + 1570
            texts, quiet, more, acts = ons[on_n]
            scr = hw.screen()
            on_ok = on_ok + 1 if all((t in scr) != absent for t, absent in texts) else 0
            if on_ok == 1:
                on_since = hw.line
            loud = False
            if quiet and on_ok >= 3:       # (the last second's writes, from the log's end)
                for ln, r, v in reversed(hw.events):
                    if ln < hw.line - 15700:
                        break
                    if (r in (0xD201, 0xD203, 0xD205, 0xD207) and v & 15 or r == 0xD01F and v & 8
                            or r == 0xD400 and not v):
                        loud = True
                        break
            if on_ok >= 3 and not loud and hw.line >= on_since + more:
                now = hw.line / LINES_PER_MS / 1000
                print(f'on {on_n}: {now:.3f} s {a.on[on_n][0]}')
                for act in (x for x in acts.split(',') if x != '-'):
                    kind, val, *h = act.split(':')
                    kind, val = kind.upper(), val.upper()
                    if kind == 'HALT':
                        halted = hw.line + to_line(val)
                    elif kind == 'KB':
                        hw.press(hw.line, *((val, None) if val in ('SHIFT', 'CONTROL', 'BREAK')
                                            else ('KB', int(val, 16))), float(h[0]) if h else 0.5)
                    elif kind == 'CON':
                        hw.press(hw.line, 'CON', {'START': 1, 'SELECT': 2, 'OPTION': 4}[val],
                                 float(h[0]) if h else 0.5)
                    else:
                        hw.press(hw.line, val if val in ('FIRE', 'FIRE2') else 'JOY', JOYBIT[val],
                                 float(h[0]) if h else 0.5)
                on_snap = sorted(on_snap + [hw.line, hw.line + 15700])
                on_n, on_ok, on_at = on_n + 1, 0, hw.line
        if on_snap and hw.line >= on_snap[0]:
            print(f'--- screen at {on_snap.pop(0) / LINES_PER_MS / 1000:.3f} s'
                  f'  COLBK ${hw.regs.get(0xD01A, 0):02X}')
            print(hw.screen())
        if a.onend is not None and on_n == len(ons) and on_at is not None \
                and hw.line > on_at + to_line(a.onend):
            if limit is None:
                t_done = 0
            break
        if snapram and mpu.pc == snapram[1 if snapram[3] is None else 2] and hw.caron and hw.carbank == snapram[0]:
            now = (bytes(hw.ram), bytes(hw.ext), hw.bankw)
            if snapram[3] is None:
                snapram[3] = now
            else:
                skip = lambda k, i: k == 0 and (i >> 8 in (0, 1, 6) or i in (0x360, 0x361, 0x362, 0x366, 0x367, 0x818, 0x81D))     # (the last two: MTMP, CNT, ramat's)
                d = [f"main ${i:04X}" if k == 0 else f'bank {i >> 14} ${0x4000 + (i & 0x3FFF):04X}'
                     for k in (0, 1) for i, (x, y) in enumerate(zip(snapram[3][k], now[k])) if x != y and not skip(k, i)]
                print(f"snapram: {'DIFFER: ' + str(len(d)) + ' bytes, ' + ', '.join(d[:4]) if d else 'the same'} "
                      f"({len(hw.ext) >> 14} extra banks, {now[2] - snapram[3][2]} writes to the bank register, "
                      f"{snapram[3] and hw.line / LINES_PER_MS / 1000:.3f} s)")
                snapram = None
        if snaps and hw.line >= snaps[0]:
            print(f'--- screen at {snaps.pop(0) / LINES_PER_MS / 1000:.1f} s'
                  f'  COLBK ${hw.regs.get(0xD01A, 0):02X}')
            print(hw.screen())
        # The tests are over once the reporter starts its first flash.
        base = 4000                    # .car: from when the cartridge handed over
        if hw.carlog and hw.carlog[-1][1] == 'off':
            base += hw.carlog[-1][0]
        if link is not None:           # (--pico: from the cartridge's start; the menu comes first)
            base = float('inf') if hw.pat is None else max(base, hw.pat + 4000)
        # (Only the new events each step: test 7's page 2 logs thousands of
        # color and scroll writes, and reading all of them each step never ended.)
        while seen < len(hw.events):
            ln, r, v = hw.events[seen]
            seen += 1
            if r == 0xD201 and v & 0x0F:
                aud_on = max(aud_on, ln)
        if limit is None and aud_on > base:
            limit = hw.line + a.seconds * 1000 * LINES_PER_MS
            t_done = hw.line / LINES_PER_MS / 1000
        if limit is not None and hw.line > limit:
            break
        if a.until and hw.line > a.until * 1000 * LINES_PER_MS:
            if limit is None:
                t_done = 0
            break
        if steps > 800_000_000:          # (every result waits now: long --auto runs need more)
            sys.exit('runaway: no report produced')

    if trace is not None:                  # (--cycletrace: the end mark, as the run's cycles end)
        trace.close()
    if link is not None:                   # (--pico: the end mark; the bus sim's report and verdict)
        link.close()                       # (if this fails, main() still has _PICO[0]: the report is printed)
        try:
            prc = pproc.wait(120)
        except subprocess.TimeoutExpired:
            pproc.kill()
            pproc.wait()
            prc = 'none: it did not end, and was stopped'
        pwall = time.time() - pwall
        pproc.stdout.close()
        plog.seek(0)
        ptext = plog.read().decode('utf-8', 'replace').splitlines()
        _PICO[0] = None
        plog.close()
        for ln in ptext:               # (the firmware's own lines can hold any byte)
            print('pico| ' + ln.encode('ascii', 'backslashreplace').decode())
        m = hw.pmiss
        print(f"pico: late reads: {m['late'] + m['none']} (the byte after its time: {m['late']}; nothing driven "
              f"at $8000-$BFFF with its RD line high: {m['none']}); the first 8 of each kind are above")
        print(f"pico: d5none: {m['d5none']} ($D5xx reads the cart gave no byte, by design: the menu's polls of "
              f"$D500 while the cart works, a cartridge's own $D5xx accesses; not late reads); the first 8 are above")
        print(f"pico: d5edge: {m['d5edge']} (the menu's polls of $D500 in whose cycle the cart's answer began or "
              f'changed: the menu polls again; not late reads)')
        print(f"pico: the cart drove D0-D7 in {hw.pfight['write']} writes to $8000-$BFFF, and in "
              f"{hw.pfight['rdlow']} reads there with its RD line low")
        verdict = next((ln.split('=>')[1].strip() for ln in reversed(ptext) if ln.strip().startswith('=>')), 'none')
        print(f"pico: {link.asks} cycles asked; the bus sim's verdict: {verdict} (exit {prc})")
        pfail = verdict != 'PASS' or prc != 0   # (the exit status at the end: PICOFAIL)
        psecs = mpu.processorCycles / (LINES_PER_MS * 114 * 1000)
        print(f'pico: lockstep: {psecs:.3f} Atari s in {pwall:.1f} wall s: '
              f'{psecs / pwall:.4f} Atari s per wall s ({pwall / psecs:.0f} wall s an Atari s)')
    if a.events:
        Path(a.events).write_text(''.join(f'{ln} {r:04X} {v:02X}\n' for ln, r, v in hw.events))
    if hw.mute34:
        ln, r, v = hw.mute34[0]
        print(f'POKEY: voice {(r - 0xD201) // 2 + 1} turned on (AUDC ${v:02X}) at '
              f'{ln / LINES_PER_MS / 1000:.1f} s while SKCTL is ${hw.skctl:02X} or like it: '
              f'held silent ({len(hw.mute34)} times in all)')
    ts = tones(hw.events)
    if a.v:
        for t in ts:
            print(f'{t[0]:9.0f} ms {t[1]:5.0f} ms audf {t[2]:3d} colbk ${t[3]:02X}')
    sp = speaker(hw.events)
    if sp:                               # GTIA's speaker (CONSOL bit 3): its beeps
        print(f'speaker: {len(sp)} beeps from {sp[0][0] / 1000:.2f} s:',
              ', '.join(f'{t / 1000:.2f} s {f:.0f} Hz {n:.0f} ms' for t, n, f in sp[:None if a.v else 12]))
    for ln in hw.serial_lines():         # POKEY's serial output (the docstring)
        print(ln)
    if car is not None:
        print(dead[0] if dead else dead_line())
    if hw.pinlog is not None:            # port B's pins (the docstring's pin log)
        machine = '130XE' if hw.xe else 'XEGS' if a.xegs else 'XL'
        reset = "a 6520's reset" if a.piareset == 'real' or a.cycles else "the core's reset"
        for i, (ln, p, ddrb, latch) in enumerate(hw.pinlog):
            print(f'portb pins: {ln / LINES_PER_MS / 1000:.3f} s ${p:02X} '
                  + (f'at power-on ({machine}; {reset}: ' if not i else '(')
                  + f'DDRB ${ddrb:02X}, the latch ${latch:02X})')
    if hw.ctllog is not None:            # the control registers (the docstring's ctl log)
        for i, (ln, cra, crb) in enumerate(hw.ctllog):
            print(f'pia ctl: {ln / LINES_PER_MS / 1000:.3f} s CRA ${cra:02X} CRB ${crb:02X}'
                  + (' at power-on' if not i else ''))
    if hw.pialog is not None:            # the CPU's PIA writes (the docstring's PIA write log)
        for (bank, pc, reg), (n, secs) in hw.pialog.items():
            print(f'pia write: bank {"off" if bank is None else bank} ${pc:04X} ${reg:04X}: '
                  f'{n}, seconds {",".join(map(str, sorted(secs)))}')
    if hw.romtraps is not None and hw.romtraps[0]:
        print(f'romtrap: {hw.romtraps[0]} instructions fetched from ROM after the hand-over')
    if car is not None:                  # the image the menu copied to $0800
        print('cartridge:', ', '.join(f'{ln / LINES_PER_MS / 1000:.2f} s {w}' for ln, w in hw.carlog))
        # (each bank a write switched in, and the byte written: XBANK's A, a
        # word bank's word: deadtest.py's said)
        print('cartridge A:', ', '.join(f'{ln / LINES_PER_MS / 1000:.2f} s bank {b} A={v}'
                                        for ln, b, v in hw.carwr))
        img = bytes(hw.ram[0x801] * 128)
        load = 0x0800
    bss = load + len(img)
    if car is not None and hw.caron:     # the tests run from ROM: BSS is at $0800
        bss = 0x0800
    if a.bss is not None:
        bss = a.bss
    elif 0x2006 in entered:                # stage 2's BSS follows its image
        bss = 0x2000 + hw.ram[0x2001] * 128
    elif lowblock:                         # an 8K tape in parts: their one BSS page
        bss = 0x1B00                       # (vars.asm's PBSSPG)
    bad = [hw.ram[bss + 0x40 + b] for b in range(10)]
    if hw.incogw:
        print('incog: FAIL, a write to $D380-$D3FF')
    if hw.axlon:
        print(f'axlon: {hw.axn} writes to its register, bank {hw.axbank} in at the end')
    if hw.d7n:
        print(f'd7xx: {hw.d7n} writes to $D700-$D7FF, ${hw.d7v:02X} the last')
    print(f'first result at {t_done:.1f} s, {steps} steps, {hw.nmis} VBIs, '
          f'ended at {hw.line / LINES_PER_MS / 1000:.0f} s, PC ${mpu.pc:04X}, PORTB ${hw.regs.get(0xD301, 0xFF):02X}')
    print('--- final screen'); print(hw.screen())
    if os.environ.get('SIM_DUMP'):       # LO-HI (hex): memory at the end, for checks
        lo, hi = (int(x, 16) for x in os.environ['SIM_DUMP'].split('-'))
        print(f'dump ${lo:04X}:', ' '.join(f'{hw.ram[i]:02X}' for i in range(lo, hi + 1)))
    if os.environ.get('SIM_IMGDIFF') and car is None:   # the image's bytes changed in RAM
        diff = [load + i for i in range(len(img)) if hw.ram[load + i] != img[i]]
        print(f'image bytes changed in RAM: {len(diff)}',
              ' '.join(f'${x:04X}:{img[x - load]:02X}>{hw.ram[x]:02X}' for x in diff[:24]))
    if a.peek:                           # BSS offsets, e.g. E0-F3
        lo, hi = (int(x, 16) for x in a.peek.split('-'))
        print(f'BSS ${bss:04X} +{lo:02X}:', ' '.join(f'{hw.ram[bss + i]:02X}' for i in range(lo, hi + 1)))
        if a.bssb is not None:           # (which copy runs: the end line's PC; controls.py's _stopreq)
            print(f'BSSB ${a.bssb:04X} +{lo:02X}:', ' '.join(f'{hw.ram[a.bssb + i]:02X}' for i in range(lo, hi + 1)))
    print('BADMASK[1..9]', ' '.join(f'${b:02X}' for b in bad[1:]),
          ' RAMTOP $%02X00' % hw.ram[bss + 0x12], ' NBANKS', hw.ram[bss + 0x11])
    print('DT_T[2..7]', ' '.join(f'{b:02X}' for b in hw.ram[0x357:0x35D]))     # (the menu's rows: vars.asm)
    for b in range(1, 10):
        if bad[b]:
            r = lambda o: hw.ram[bss + o + b]
            print(f'  bank {b}: first ${r(0x80):02X}{r(0x70):02X} wrote ${r(0x90):02X}'
                  f' read ${r(0xA0):02X} count {r(0x50) | r(0x60) << 8}')
    # Low RAM must come through intact, apart from what the stage itself
    # uses once low RAM has passed: zero page $80-$FF (pointers, the system
    # tests' data) and the stack page.
    # SIO's control block, the cassette buffer and the display shadows are
    # written on purpose for the stage 2 load; burn-in sets VVBLKI and keeps
    # its log in $0500-$06FF.
    sio = set(range(0x300, 0x30C)) | set(range(0x3FD, 0x480)) | {0x22F, 0x230, 0x231,
          0x2C5, 0x2C6, 0x2C8, 0x2F3, 0x2F4, 0x4D, 0x222, 0x223} | set(range(0x500, 0x700))
    sio |= set(range(0x380, 0x3C0)) | {0x3C4, 0x3C5}    # the board's: ROWCOL and what PAINT reads around it; BSCR, BSENT
    if xex is not None:                  # the loader's RUNAD/INITAD; the mover's COLDST
        sio |= {0x2E0, 0x2E1, 0x2E2, 0x2E3, 0x244}
    if lowblock:                         # an 8K tape in parts: its block in low RAM, the
        sio |= set(range(0x480, 0x800)) | set(range(0x3C0, 0x3C4)) | {0x12, 0x13, 0x14}   # retry's
        #                                  masks, and the OS's frame count (its VBI ran as it loaded)
    if car is not None:                  # the cartridge's COLDST, GINTLK, message line, trampoline
        sio |= {0x244, 0x3FA} | set(range(0x600, 0x700))
    if p1_s is not None:                 # its test 1 ran (its readers did): the CRC32 table,
        sio |= set(range(0x400, 0x800))  # $0400-$07FF (t_rom.asm's crctab)
        print(f'test 1: the readers ran in page 1, the lowest S ${p1_s:02X}')
    keep = [i for i in range(0x800) if not (0x80 <= i < 0x100 or 0x100 <= i < 0x200
                                            or i in sio)]
    if lowsnap is not None:              # "low block:" the block at the end against itself as
        # it loaded its first part: intact where the program still calls it (the RAM tape, at
        # every test again and for its part 3); the others' tests use that RAM (test 1's
        # tables, test 7's players, the memory test's log) once their start test has run
        # (but its own variables: low.asm's, by the labels beside the image, build/low-tape.lab
        # or low-disk.lab: the page asked for and the entry's, the count, the retry's last look,
        # the sectors)
        lab = Path(a.tape).parent / ('low-disk.lab' if a.tape.lower().endswith('.atr') else 'low-tape.lab')
        at = {p[2]: int(p[1], 16) for p in (ln.split() for ln in lab.read_text(encoding='latin-1').splitlines())
              if len(p) == 3 and len(p[1]) == 4} if lab.exists() else {}
        own = {at[n] + k for n, ks in (('LN_PG', (1,)), ('LN_GO', (2,)), ('LN_CNT', (0,)), ('LN_FUP', (0,)),
                                       ('LN_SEC', (0, 1)), ('LN_CUR', (0, 1))) if n in at for k in ks}
        wr = [0x480 + i for i, v in enumerate(lowsnap) if hw.ram[0x480 + i] != v and 0x480 + i not in own]
        print('low block:', 'intact' if not wr else 'written ' + ' '.join(f'${i:04X}' for i in wr[:8]))
    changed = [i for i in keep if hw.ram[i] != lowram_before[i]]
    print('low RAM preserved:', not changed,
          ' '.join(f'${i:04X}' for i in changed[:12]) if changed else '')
    print('code:', decode(ts))
    if tally is not None:
        print(tally.line())
    if pfail:                              # (--pico: the bus sim's verdict is the run's)
        sys.stdout.flush()
        sys.exit(PICOFAIL)


if __name__ == '__main__':
    main()
