# Fault-core scout: every fault condition, for Mike's review (2026-12-19)

Mike, 2026-12-19: "Also note all of these conditions and those prior as a scout to add later to
the fault core. Add to fault core before using it for simulation, let me review first." And:
"some chips are critical and the machine would never run, in such case don't bother to test,
test for stuck input only."

**Nothing has been added to the fault core.** This is the list to review. The three-ways plan
(`docs/superpowers/plans/2026-12-19-three-ways.md`, Task 2) reads the never-run list at the end
into `controls.NEVER`.

**Sources.** The fault core (mister-atari800-faults, branch `faults`, at 6f700b5):
`rtl/common/a8core/fault_inject.vhd` (**fi**), `rtl/common/a8core/atari800core.vhd` (**core**),
`rtl/fault_config.vhd` (**cfg**), `docs/FAULTS-MENU.md`, `docs/faults-design.md`. `tools/sim.py`
(identical on rom-id and romloop). The ledgers: flow-first, specific-diagnoses, D3 fixes,
`.superpowers/results/2026-12-01-mister-diffs/DIFFS.md`, the three-ways inventory (section 5).
Pins: the 800XL Field Service Manual's Figs 1-3 to 1-7 (`.superpowers/refs/schematics/800xl-fsm-txt`),
the 6520's standard pin-out, the Atari joystick port.

**Columns.**
- *Core today:* **menu** = the OSD's Faults page (its entry named); **file** = a `.flt` field only
  (FAULTS-MENU.md, "The fields"); **-** = not there. Line numbers are the files above.
- *sim.py:* the flag; **-** = not modelled.
- *To add:* one line, where in the RTL. "In place" = nothing to add.
- *Runs?* **yes** = the dead test runs and reports. **no go** = runs, never goes on to the suite
  (bank 1 not proved, R31). **cart** = the cartridge runs; tapes and disks never load.
  **never** = the dead test never starts: don't test it, test held inputs only.
- *Pri:* **1** now (three ways, the input hand-off, plan Tasks 2b-2c and the bench matrix);
  **2** next (the diag already handles it; on the core Mike's MiSTer witnesses it); **3** later;
  **-** never runs or not a fault.

## CPU and bus

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| C1 | CPU dead or not clocked | 6502 (6502C on the XL), Ø0 in from ANTIC: nothing at all | - | - | none | never | - |
| C2 | RDY held low | ANTIC's RDY (pin 15) to the CPU's RDY (pin 2): the CPU stops at its next read; black, silent | file FLAGS1 $02, `rdy.flt` (fi:770-779, :934) | partly: `--cpustop` stops at a point | in place | never | - |
| C3 | A data line stuck on every read | a shorted D line or bus buffer: every fetch wrong | file BUS_STUCK0/1 (fi:889-890) | - | in place | never | - |
| C4 | The empty bus (a read nothing answers) | 400/800 and 130XE float (bits vary); the 64K XL/XE's pull-ups read $FF. Decides whether a chip out reads as "no press" ($FF) or as random presses | menu `Empty reads`; file EMPTY (fi:782-784; the 130XE cfg:165-166) | `--emptyread addr\|ff\|noise`, `--floatnoise`, `--busnoise`, `--dmabus`, `--xe` | in place. sim's 400/800 default `addr` is not the core's random: matrix runs take `--emptyread noise` | yes | 1 |
| C5 | An address line open (aliasing) | an A line not reaching a RAM or ROM: two addresses, one cell; bank 3 = bank 2 | - | `--ramalias`, `--romalias`, `--mirror`, `--xealias` | the address into the decoder (core's PBI_ADDR_INT) with A<n> forced 0 inside a range; range fields | yes | 3 |

## RAM

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| R1 | A bit stuck at 0 or 1, bank 2-4 | a DRAM's output stuck: the bank's row BAD at the bit | menu `RAM fault: Bit stuck at 0/1` + bank + data bit; file RAM_STUCK_AT/0/1 (fi:804, :849-856) | `--stuck BANK:BIT:LEVEL`, `LO-HI:BIT:LEVEL` | in place | yes | 2 |
| R2 | A bit stuck in bank 1, or in every bank (one 64Kx1 chip, 800XL) | zero page and the stack bad | menu, bank 1 or All | `--stuck 1:...`, `--stuck 0000-10000:...` | in place | no go | 1 |
| R3 | Several bits at once (a 16Kx4 or 64Kx4 chip, 600XL) | the bank's row BAD at each bit | file RAM_STUCK0/1 masks (N1) | `--stuck` given again | in place | yes (bank 1: no go) | 3 |
| R4 | A bank missing (2-4), a smaller machine, a hole | an 800 RAM board out; RAS/CAS open | menu `Bank missing` + bank; file RAM_MISSING (fi:803, :809); RAM size in the OSD | `--ram`, `--hole LO-HI` | in place (16K banks only; another size needs a range) | yes | 2 |
| R5 | Bank 1 missing (the 800's first board out) | no zero page, no stack: `NO RAM` | menu `Bank missing`, bank 1 | `--hole 0000-4000`, `--ram 0` | in place | no go | 1 |
| R6 | A bit that sticks from N s (after the RAM test passed) | a chip failing warm | - (a flaky one from N s: R7) | `--stuckat SECS` | stuck_hit (fi:804) ANDed with a seconds compare (as ram_warm_r, fi:674) on a start byte | yes | 3 |
| R7 | A flaky bit (chance per read, from N s) | a marginal DRAM | file RAM_FLAKY_AT/FLAKY/FLAKY_START (N10, fi:840): chance 1/2 only | `--flaky BANK:BIT:P[:FROM]` | a chance field in warm_hit: n LFSR bits all 0, as NOISE (fi:841) | yes | 3 |
| R8 | A refresh fault (a page forgets when left alone) | ANTIC's refresh (REF, pin 8) or the DRAM: a page reads $00 after N s untouched | - | `--leak LO-HI:SECS` | needs a last-access time per page: a memory, which the full block RAM rules out (FR4): not planned | yes | 3 |
| R9 | 130XE extended RAM: a bit stuck, a bank alias | an extended bank's DRAM; PB2-PB4's banking | - | `--stuck xN:...`, `--xealias` | an extended-RAM READ_SOURCE tag in address_decoder (SRC_RAM is the base 64K only), then the stuck masks on it | yes | 3 |

## OS ROM, cartridge, BASIC

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| O1 | 400/800 OS chip out: $D800 (C012399) or $E000 (C012499) | an empty socket: its range floats | menu `OS $D800 chip out`, `OS $E000 chip out`; file OS_OUT (fi:811) | `--nochip D800\|E000`, `--sockets` | in place | yes | 2 |
| O2 | 400/800 $F000 chip out (C014599) | the reset vector and the jump to the cartridge are in it: nothing at all | menu `OS $F000 chip out` | `--sockets F=-` | in place | never | - |
| O3 | XL/XE OS ROM out (PB0 held low, the MMU, the 16K ROM dead) | the reset vector comes from RAM: silent, no picture | file FLAGS1 $08, `pb0.flt` (fi:938) | - | in place | never | - |
| O4 | An OS bit flaky, half the reads | | menu `OS $C000/$D800/$E000/$F000 bit flaky` + data bit; file OS_FLAKY_AT/FLAKY (fi:839) | `--romflaky LO-HI:BIT` | in place | yes; XL $C000 or $F000 can jam the OS's reset path (DIFFS 1): may never start | 2 |
| O5 | An OS bit flaky the slow way: held for stretches, settling after N reads, or chance P | a marginal bit holds a value for seconds (DIFFS 1; Task 16's 16 passes) | - (the core inverts per read) | `--romflaky LO-HI:BIT:@MS`, `:N`, `:P` | flaky_hit (fi:839) takes a register loaded from the LFSR every MS ms (a ms divider beside sec_div, fi:735-750) in place of lfsr(8) | yes | 2 |
| O6 | An OS data line stuck | | file OS_STUCK0/1, on every OS read (N2; fi:850, :854) | `--romstuck LO-HI:BIT:LEVEL` | a range mask (as OS_FLAKY_AT) on clr_m/set_m's OS arm | whole OS: never; one 400/800 chip ($D800/$E000): yes | 3 |
| O7 | ROM contents: a byte changed, filled, a mixed set, $E000/$F000 swapped, a replacement chip, the XEGS game | | an OS image loaded in the OSD (design 5.5): no RTL | `--rompoke`, `--romfill`, `--romchip`, `--forge`, `--swapchips`, `--gamepoke` | none: a made image | yes | 3 |
| O8 | 400/800 ROM board: chips in the wrong sockets, two answering at once | | - (design 5.5) | `--sockets`, `--fight and\|flaky` | the board's chip selects are the decoder's: decoder work, not a tap | yes | 3 |
| O9 | Cartridge: a byte that varies, a data line open or stuck | a dirty cartridge contact | menu `Cart byte varies`; file CART_BYTE, CART_OPEN, CART_STUCK0/1 (fi:817, :848, :851, :855) | partly: `--carpoke` (a fixed change) | in place | yes (a code byte: may crash) | 3 |
| O10 | XL/XE cartridge not seen | RD5 to GTIA's TRIG3 (pin 11): BASIC or the self-test boots with the cartridge in | file FLAGS1 $04, `trig3.flt` (fi:834) | - | in place | never (the cartridge); tapes and disks run | - |
| O11 | BASIC ROM flaky (XL built in, or the 400/800 cartridge) | | - | `--basicflaky LO-HI:BIT` | a READ_SOURCE tag for BASIC's reads, then the flaky group on it | yes | 3 |

## ANTIC

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| A1 | ANTIC not there (its registers) | no picture, no VBI/DLI NMI, VCOUNT floats; the CPU runs (the core keeps the clock and refresh) | file FLAGS1 $01, `antic-out.flt` (N14; fi:815, :927, :934) | `--noantic` | on the menu: chip code 24 (spare) in menu_to_wide and Atari800.sv's Faults list | yes, dark (words on POKEY and the speaker) | 1 |
| A2 | ANTIC dead with its clock | no Ø0 to the CPU (ANTIC pin 34, from FØ0 on pin 35), or RDY/HALT held: silent | - (design 16.7: "a real dead ANTIC may also stop the clock or hold the CPU") | - | none | never | - |
| A3 | VCOUNT stuck (at 0, 200, any N) | ANTIC's line counter | menu `VCOUNT stuck at 0`, `VCOUNT stuck at 200`; file VCOUNT 1, 2 (fi:825, :829-830) | `--vcountstuck N` | any N: A5's masks (clear $FF, set N) | yes; the picture rolls; the suite's NO FRAME CLOCK | 2 |
| A4 | VCOUNT tops early (128, any N) | | menu `VCOUNT tops at 128`; file VCOUNT 3 (fi:835, :894) | `--vcounttop N` | in place (128 covers the case) | yes | 2 |
| A5 | A VCOUNT bit stuck (VCOUNT's reads alone) | a dead output bit of the chip | - | `--vcountbit B=V` | two masks (bits to 0, bits to 1) on vc_hit reads through keep/flip, as the stuck masks (fi:886-887) | yes | 2 |

## GTIA

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| G1 | GTIA not there (its registers) | no picture; CONSOL, TRIG0-3, the collisions and PAL float; the speaker silent; sync stays (core) | file FLAGS0 $80, `gtia-out.flt` (N6; fi:814, :926, :928, :930) | `--nogtia` | on the menu: chip code 25 (spare) | yes, dark (POKEY's words); on a random bus CONSOL and TRIG read as presses until P_GTIA gates them | 1 |
| G2 | GTIA dead with its clock | GTIA makes FØ0 (pin 29) from OSC (pin 28): ANTIC and the CPU stop | - | - | none | never | - |
| G3 | GTIA lost later (a contact letting go) | | - | `--nogtiaat SECS` | a chip-late seconds byte gating gtia_out_r, as pia_a1_r (fi:723-724) | yes | 2 |
| G4 | The collisions dead | | menu `GTIA collisions dead` (fi:833, :873-875) | `--gtiadead` | in place | yes | 2 |
| G5 | The console speaker dead alone | S3 (pin 15) or the speaker's circuit: the speaker's copy of each phrase and the POKEY-out beeps lost | - (only with G1, or PK9's total mute) | - | SPEAKER_OUT (fi:928) forced 0 by a new flag | yes | 2 |
| G6 | The video output dead, the chips working | GTIA's luma and colour lines, or the video buffer | file FLAGS1 $20 (N9; fi:717, :930) | - (the screen is still decoded) | in place | yes, dark | 1 |

## POKEY

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| PK1 | POKEY not there | no sound, timers, keyboard, IRQs or serial; its page floats (random on a 400/800 or 130XE: "the keyboard goes crazy") | menu `POKEY out`; file FLAGS0 $01 (fi:812, :916) | `--nopokey` | in place | cart (START or the stick goes on: F14-2) | 1 |
| PK2 | POKEY lost later | | - | `--nopokeyat SECS` | the chip-late byte gating pokey_out_r | yes | 2 |
| PK3 | RANDOM stuck and timer 1 dead | | menu `POKEY RANDOM+T1 dead` (fi:822, :920) | `--pokeydead` | in place | yes | 2 |
| PK4 | RANDOM alone stuck, or timer 1 alone dead | D2 names each part | - | - (only `--static`'s static_pokparts) | the one flag split: RANDOM's use_const (fi:822) and IRQEN bit 0's mask (fi:920) on two bits | yes | 2 |
| PK5 | Timer 2 dead | the turns' and the suite's heartbeat (P_TIMER2) | - | `--pokeyt2dead` | POKEY_DATA_OUT(1) masked on IRQEN writes (fi:919), as timer 1 (:920) and timer 4 (:918) | yes | 2 |
| PK6 | Timer 4 dead | | menu `POKEY timer 4 dead` (fi:918) | `--pokeyt4dead` | in place | yes | 2 |
| PK7 | Timer 4 dying mid-round, or dead until N s | | - | `--pokeyt4from SECS`, `--pokeyt4until SECS` | pokey_t4_r gated by a seconds compare (as fi:723-724); the tap acts on IRQEN writes, so "from" takes at the next one | yes | 2 |
| PK8 | POKEY's sound dead alone (its probes pass) | AUDIO (pin 37) or its mixer: POKEY's words and tones lost, undetectable (T12-4) | - | - | POKEY_DATA_OUT(3:0) masked to 0 on AUDC1-4 writes ($D2x1/3/5/7): volume 0, nothing else touched | yes (the speaker's copy carries the words) | 2 |
| PK9 | All sound dead (the audio path) | | file FLAGS1 $10 (N8; cfg:174) | - | in place | yes, mute | 3 |
| PK10 | Serial out dead | SOD (pin 28) | file FLAGS0 $08 (N7; fi:939) | - | in place | cart | 3 |
| PK11 | A disk sector that won't read | the drive or the medium, not a chip | - (the MiSTer's drive) | `--diskerr SECTOR[:TIMES]` | none: a damaged .atr | yes | 3 |
| PK12 | A paddle line stuck or open | POT P0-P7 (pins 8-15) | - (Mike's MiSTer has no paddles) | - (POT reads 228: nothing plugged) | POT_IN into pokeym (core:482) forced | yes | 3 |

## PIA

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| PI1 | The PIA not there | the sticks, the SIO command (CB2, pin 19) and the tape motor (CA2, pin 39) dead; an XL/XE's port B floats high, so the OS ROM stays in | menu `PIA out`; file FLAGS0 $10, `pia-out.flt` (fi:813, :921-922) | `--nopia` | in place | cart (disks: no command line; tapes: no motor) | 1 |
| PI2 | The PIA lost later (pialost, I-N1) | | - | `--nopiaat SECS` | the chip-late byte gating pia_out_r | yes | 2 |
| PI3 | The DDRs read $FF | | menu `PIA DDRs read FF` (fi:823-824) | `--piadead` | in place | yes | 2 |
| PI4 | A0 held at 0 or 1 | the PIA's RS1 (pin 35) | menu `PIA A0 pin at 0/1`; file PIA_SEL (fi:923) | `--piaa0 0\|1` | in place | yes | 2 |
| PI5 | A1 held at 0 or 1 | RS0 (pin 36) | menu `PIA A1 pin at 0/1` (fi:924) | `--piaa1 0\|1` | in place | yes | 2 |
| PI6 | A0 or A1 letting go later (from N s, or from the hand-over) | | menu `PIA A1 at 0/1 from 30s`; file PIA_LATE, A1 only (fi:723-724) | `--piaaat SECS\|ho` | A0: pia_a0_r (fi:720) gated as A1 is; "from the hand-over" has no time base in the core: N s after it | yes | 2 |
| PI7 | One misread (an intermittent contact: the planned PIA FLAKY) | | - | `--piaglitch SECS[:back\|store\|ctl]` | a one-shot: after N s the first DDRB read (page_d3, $D301 with pbctl2 0, fi:823) gives $00 once; a done bit cleared at reset | yes | 2 |

## Inputs and controllers

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| IN1 | A key held (any of the 64 matrix codes; HELP on an XL/XE) | POKEY K0-K5 (pins 23-18) and KR1 (pin 25) low at that code's scan | - | `--kb CODE:SECS[:HOLD]` | KEYBOARD_RESPONSE(0) into pokeym (core:481) forced '0' while not KEYBOARD_SCAN = the code (ps2_to_atari800.vhdl's own matrix rule) | yes | 1 |
| IN2 | SHIFT, CONTROL or BREAK held | KR2 (pin 16) low in scan groups 10, 11, 00 | - | partly: SHIFT and BREAK presses exist inside (`--auto`), no option; CONTROL only with a key (KBCODE bit 7) | KEYBOARD_RESPONSE(1) forced '0' while KEYBOARD_SCAN(5:4) = "10", "11" or "00" (ps2_to_atari800.vhdl's rule) | yes | 1 |
| IN3 | The keyboard dead, POKEY answering | the keyboard's cable out: KR1/KR2 never low; POKEY's probes pass, no key ever comes (inventory case 4) | - | - | KEYBOARD_RESPONSE forced "11" | yes | 1 |
| IN4 | START, SELECT or OPTION held (each) | GTIA S0-S2 (pins 12-14), CONSOL bits 0-2 | - | `--con KEY:SECS[:HOLD]` | CONSOL_IN(k) (core:777) forced '1' ('1' is pressed: gtia.vhdl:2081 reads not CONSOL_IN) | yes | 1 |
| IN5 | The console keys dead | the console board's cable: S0-S2 never low | - | - | CONSOL_IN(2:0) forced "000" | yes | 1 |
| IN6 | Fire 1 held | GTIA T0 (pin 8); port 1 pin 6 | - | `--joy FIRE:SECS[:HOLD]` | GTIA_TRIG_MERGED(0) (core:770, :773) forced '0' | yes | 1 |
| IN7 | Fire 2 held | T1 (pin 9); port 2 pin 6 | - | `--joy FIRE2:SECS[:HOLD]` | GTIA_TRIG_MERGED(1) forced '0' | yes | 1 |
| IN8 | The triggers dead (no fire ever) | | - | - | GTIA_TRIG_MERGED(1:0) forced '1' | yes | 2 |
| IN9 | Stick 1 held up, down, left or right (each) | PIA PA0-PA3 (pins 2-5); port 1 pins 1-4 (left and right are also the paddle triggers) | - | `--joy UP\|DOWN\|LEFT\|RIGHT:SECS[:HOLD]` | PORTA_IN(k) into pia1 (core:527) forced '0': k 0 up, 1 down, 2 left, 3 right (atari800core_simple_sdram.vhd:241's order) | yes | 1 |
| IN10 | Stick 2 held up, down, left or right (each) | PA4-PA7 (pins 6-9); port 2 | - | **- (`--joy` is stick 1 and FIRE2 only)** | PORTA_IN(4+k) forced '0'. sim.py first: stick 2's directions on PORTA bits 4-7 (sim.py:1379-1388) | yes | 1 |
| IN11 | Stick 1 worn (contacts making and breaking at random) | a worn stick: a direction comes and goes, with or without a hand on it | - | - (`--conbounce` is the console keys' only) | PORTA_IN(3:0) AND NOT (the worn mask AND a random level held a few ms at a time, loaded from fi's LFSR). sim.py: `--joybounce DIR:SECS:MS`, as `--conbounce` (sim.py:1329-1332) | yes | 1 |
| IN12 | Stick 2 worn | the same on PA4-PA7 | - | - | the same, bits 7:4 | yes | 1 |
| IN13 | A console key bouncing | its contact flips between two reads | - | `--conbounce KEY:SECS:MS` | CONSOL bit k flipped on alternate $D01F reads for MS ms from N s (the read path, as trig3_hit, fi:834) | yes | 2 |
| IN14 | 400/800 ports 3-4 held (sticks 3-4, TRIG2/3) | PIA PB0-PB7 (pins 10-17), GTIA T2/T3 (pins 10-11) | - | - (port B reads the latch; TRIG3 reads 1) | PORTB_IN into pia1 (core:530) and GTIA_TRIG_MERGED(3:2), as IN9 and IN6 (400/800 only) | yes | 3 |
| IN15 | SYSTEM RESET held | XL/XE: the CPU's RES held; 400/800: ANTIC's RNMI (pin 6), one NMI per press (design 16.7) | - | - | none | XL/XE never; 400/800 yes | - |

## Power and clock

| ID | Condition | Real hardware: chip, pins, symptom | Core today | sim.py | To add to the core | Runs? | Pri |
|---|---|---|---|---|---|---|---|
| PW1 | Over-voltage: several parts killed at once (RAM, OS ROM, PIA, GTIA) | D1's MANY FAULTS, "check the power supply" | file profile `overvolt.flt` (FLAGS0 $90, OS_FLAKY $E000 D0, RAM D3 stuck in every bank) | the flags together: `--nopia --nogtia --stuck 0000-10000:4:0 --romflaky E000-F000:1` | in place | no go | 2 |
| PW2 | Supply noise (a bit flips on a read now and then) | a sagging or noisy supply | file NOISE n (N11; fi:841, :844) | - | in place; sim.py a `--noise N` to compare | yes at low rates | 3 |
| PW3 | The clock dead | the crystal into GTIA's OSC, FØ0 to ANTIC, Ø0 to the CPU (800XL FSM Figs 1-3 to 1-5) | - | - | none | never | - |
| PW4 | CPU turbo (the MiSTer's 2x-16x; not a hardware fault) | at 8x-16x the dead test's POKEY probes fail and it loops as POKEY out (R11) | the OSD's CPU speed | `--turbo N` | none | yes | 3 |

## Counts

74 conditions. In the core today: 36 (20 on the menu, 14 in a `.flt` only, O7 by an OS image,
PW4 the OSD's speed). Not in it: 38, of which 5 never run (C1, A2, G2, PW3, IN15) and 1 is no
chip (PK11): **32 to add** (14 of them the inputs, IN1-IN14). sim.py models 48, 3 in
part (C2, O9, IN2), 23 not. Priority: 19 at 1, 27 at 2, 18 at 3, 10 never run.

## Room in the core for the new faults

- The `.flt` body has 12 reserved bytes (28-39, "must be 0") and FLAGS1 bit 7 free: the new
  fields fit, as file version 2 (a version-1 core refuses a non-zero reserved byte: right).
- The menu has no free status bit (design section 14, answer 6), only chip codes 24-31: ANTIC
  and GTIA not there take two; held inputs come by `.flt` files, one sample per input
  (`sim/flt.py make`).
- One block: `fault_inject.vhd` gains the input ports (it already holds the LFSR, the seconds
  counter and the registered fields); `atari800core.vhd` wires them at :481 (KEYBOARD_RESPONSE),
  :527 (PORTA_IN), :530 (PORTB_IN, 400/800), :770/:773 (GTIA_TRIG_MERGED), :777 (CONSOL_IN).
- The fields, one layout: 28 sticks held (PA0-PA7); 29 sticks worn (PA0-PA7); 30 GTIA's inputs
  (0-2 START/SELECT/OPTION held, 3 console dead, 4-5 TRIG0/1 held, 6 triggers dead, 7 console
  bounce); 31 key held (7 on, 5:0 the code); 32 KR2 (0 SHIFT, 1 CONTROL, 2 BREAK held, 3
  keyboard dead); 33 inputs from N s; 34 stretch ms (the worn stick's and the slow OS bit's);
  35 chip-out from N s (FLAGS0/FLAGS1's out bits); 36 parts (0 timer 2, 1 RANDOM alone, 2 timer
  1 alone, 3 timer 4 from byte 35, 4 POKEY sound, 5 speaker, 6 A0 late by PIA_LATE); 37/38
  VCOUNT bits to 0 / to 1; 39 the PIA's one misread at N s. FLAGS1 bit 7: the OS flaky bit by
  stretches.

## Add to the core first

1. **The input taps** (one block, the wiring above): every key held (IN1), SHIFT/CONTROL/BREAK
   (IN2), START/SELECT/OPTION (IN4), fire 1 and 2 (IN6, IN7), each direction of stick 1 and
   stick 2 (IN9, IN10); the keyboard and the console keys dead with their chip answering
   (IN3, IN5).
2. **Worn sticks** (IN11, IN12): stick 2 as the fallback for a worn stick 1.
3. **ANTIC and GTIA not there on the menu** (A1, G1: chip codes 24, 25), and a sample `.flt`
   for every chip-out pair below: no RTL (FLAGS0 and FLAGS1's out bits already add up).
4. **A chip lost later** (PK2, PI2, G3): one seconds byte.
5. **POKEY's parts**: timer 2 (PK5), RANDOM and timer 1 apart (PK4), timer 4 from or until N s
   (PK7), POKEY's sound alone (PK8); the speaker alone (G5).
6. Then VCOUNT bits (A5), the slow flaky OS bit (O5), the PIA's one misread (PI7), the triggers
   dead (IN8), a console key bouncing (IN13). The rest (priority 3) later.

sim.py needs, before Task 2's generated checks can run them: stick 2's directions (IN10), worn
sticks (IN11, IN12), SHIFT/CONTROL/BREAK held as options (IN2), the keyboard, console keys and
triggers dead (IN3, IN5, IN8).

## Two-chip input combinations worth simulating

Each with bank 1 proved, on both buses (the 64K XL/XE's $FF, and the 400/800's or 130XE's
random), plus each chip out alone (POKEY, GTIA, PIA, ANTIC). The inputs-dead rows (IN3, IN5,
IN8) make the same pairs with the chip answering, once sim.py has them.

| Pair out | Inputs left | Output left | Formats |
|---|---|---|---|
| POKEY + PIA | the console keys | picture, the speaker | cartridge only (no SIO) |
| POKEY + GTIA | the sticks | **none** (no picture, no sound) | cartridge only; the sim checks the flow has no dead end; nothing for a user |
| GTIA + PIA | the keyboard | POKEY's sound | cartridge only |
| ANTIC + POKEY | the console keys, the sticks | the speaker | cartridge only |
| ANTIC + GTIA | the keyboard, the sticks | POKEY's sound | cartridge (tapes and disks: the OS's VBI is ANTIC's NMI: not run) |
| ANTIC + PIA | the keyboard, the console keys | POKEY and the speaker | cartridge only |

**Left out (`controls.NEVER`):**
- Never runs, any format (held inputs only): C1, C2, C3, O2 (400/800), O3 (XL/XE), O6 on the
  whole OS, A2, G2, PW3, IN15 (XL/XE).
- The cartridge never starts: O10 (XL/XE).
- Tapes and disks never load: PK1, PK10, PI1, and any pair with POKEY or the PIA out.
- No go (the dead test's loop only, never the suite, R31): bank 1 bad or missing (R2, R5),
  PW1, and any pair with them.
- Three input chips out: Mike asked for two at most.
