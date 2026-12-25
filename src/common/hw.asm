; Atari 8-bit hardware registers used by the diag tapes.
; Shadow registers are deliberately absent: interrupts are off, so the OS
; never copies shadows to hardware. Everything here writes the chips directly.

; GTIA
COLBK	= $D01A		; border/background; shown even with ANTIC DMA off
PAL	= $D014		; bits 1-3: %000 = PAL, %111 = NTSC
CONSOL	= $D01F		; read: START/SELECT/OPTION (0 = pressed); write bit 3: speaker
TRIG0	= $D010		; joystick fire, 0 = pressed
TRIG1	= $D011
COLPF0	= $D016		; playfield 0
COLPF1	= $D017		; GRAPHICS 0 text luminance
COLPF2	= $D018		; GRAPHICS 0 text background
COLPF3	= $D019		; playfield 3; the fifth player's color (PRIOR bit 4)
HPOSP0	= $D000		; P/M horizontal positions: P0-P3 $D000-3, M0-M3 $D004-7
SIZEP0	= $D008		; player widths, P0-P3 (3 = quadruple)
SIZEM	= $D00C		; missile widths, 2 bits each
COLPM0	= $D012		; player/missile colors, P0-P3 $D012-5 (missile n: COLPMn)
PRIOR	= $D01B		; 1 = players in front of the playfield
GRACTL	= $D01D		; 3 = take players and missiles from DMA

; POKEY
AUDF1	= $D200
AUDC1	= $D201
AUDCTL	= $D208
POT0	= $D200		; read: paddle values, 0-228 (POT0-POT7)
STIMER	= $D209		; write: restart the POKEY timers
RANDOM	= $D20A
POTGO	= $D20B		; write: start a pot scan
KBCODE	= $D209
SKCTL	= $D20F		; write 3 = normal keyboard/serial operation
SKSTAT	= $D20F
IRQEN	= $D20E
IRQST	= $D20E		; read: 0 bits = interrupt pending (latched even with SEI)

; PIA
PORTA	= $D300
PORTB	= $D301
PACTL	= $D302		; bit 3: cassette motor ($34 = on, $3C = off)
PBCTL	= $D303		; bit 2 = 0: $D301 is port B's direction register

; ANTIC
DMACTL	= $D400
CHACTL	= $D401		; 2 = show inverse characters
DLISTL	= $D402
DLISTH	= $D403
HSCROL	= $D404		; fine scroll: color clocks right (DL bit 4 lines)
VSCROL	= $D405		; fine scroll: scan lines up (DL bit 5 regions)
CHBASE	= $D409		; font page; $E0 = OS ROM font
PMBASE	= $D407		; P/M memory page (1K-aligned for double-line resolution)
WSYNC	= $D40A		; any write halts the CPU until the next horizontal blank
VCOUNT	= $D40B
NMIEN	= $D40E

; Colors (hue/lum). Hues shift a little between NTSC and PAL; these stay
; readable as green/yellow/red on both.
C_GREEN	= $C8
C_YELLOW = $1C
C_RED	= $34
C_WORK	= $84			; the suite at work: its one working border
C_BLACK	= $00
C_WHITE	= $0E		; a cartridge in the way (report.asm's typing)

; POKEY pure tone, volume 8 / volume 0
AUD_ON	= $A8
AUD_OFF	= $A0
AUD_NOISE = $88		; white noise (the 17-bit polynomial counter), volume 8

; POKEY AUDF values (AUDCTL=0, 64 kHz clock): f = 63921 / (2 * (N + 1)).
; The tone tables (report.asm's, show.asm's, the 8K standalone's too) take
; theirs from src/common/signals.txt (tools/mksignals.py: the signals'
; G11); of these names only the code that plays a tone itself uses any
; (boot.asm and the disk loader F_END, the keyboard test's click F_SHORT):
; the rest name the file's pitches.
F_LONG	= 72		; ~440 Hz  group A (where)
F_SHORT	= 35		; ~880 Hz  group B (which bit)
F_RLONG	= 96		; ~330 Hz  the ROM test's code: group A
F_RSHORT = 47		; ~659 Hz  and group B
F_END	= 144		; ~220 Hz  end of list: the closer
F_J0	= 81		; ~390 Hz  pass: the charge, G4 C5 E5 G5
F_J1	= 60		; ~523 Hz  (and the notice: not complete)
F_J2	= 47		; ~659 Hz
F_J3	= 40		; ~784 Hz  (and the pass beep, one per bank)
F_D1	= 121		; ~262 Hz  fail: impending doom, C4 C4 F#3 (the tritone)
F_D2	= 172		; ~185 Hz
; (The dead test's closer, 1.2 s, is longer than POKEY's joined count can
; time at 64 kHz, 1.02 s, so it plays with AUDCTL bit 0 set: every voice on
; the 15 kHz clock, f = 15700 / (2 * (N + 1)), AUDF 35 for 218 Hz; and on
; its speaker, whose tone is 256 periods at most, at 213 Hz, AUDF 149:
; signals.txt's closer15.)

; The OS chips' stability (the flow-first plan's Task 16, ruling R7; Mike:
; "harden the redundant crc8 test in the first pass of the dead test and in
; the diag later. for roms only maybe more passes ... 10 seconds a chip or
; 30 seconds total is acceptable"): with RAM every OS chip is read STABN
; times, in the dead test's stage A (ramcode.asm) and in test 1 (t_rom.asm;
; t_rom8.asm where the image has room: build.py's PASSES), each read after the first
; against the first. A real chip's marginal bit can hold a value for
; seconds (the MiSTer diffs' section 1), so reads spread in time catch what
; two quick ones miss. The no-RAM reader keeps its byte-twice check (16
; there would take about 528 banks), and every round reads again.
STABN	= 16
; STWAIT: pass k's counted wait before its read (Y = k, 1 to STABN-1): k x
; 256 x 15 cycles, about k x 2.3 ms on a 1.79 MHz 6502 with ANTIC's refresh
; taking 9 of a line's 114 cycles (longer with its DMA on), so no two
; passes start at one point of anything periodic. Uses X and Y, both left
; 0, Z set; A kept.
.macro STWAIT
sw_o	ldx #0
sw_i	nop
	nop
	nop
	nop
	nop
	dex
	bne sw_i
	dey
	bne sw_o
.endm

; INSTATO: the input status byte's place in the page above low RAM (the
; three-ways plan's Task 2b; Mike: "the dead test needs to hand off to the
; diag suite the input status"): the one equate both sides use. The dead
; test's page there is stage A's work page, bank 1's, proved before anything
; goes on (framemac.asm's INSTAT, $0800 + this: past its work bytes, $42F,
; and below its RAM code, $500; ruling F5: state only in proved RAM); the
; suite's is its BSS (vars.asm's INSTAT, BSS + this: the cartridge's BSS is
; $0800, the same byte). AIABAD's entry 14, which no bank uses (1-9).
; Bit 0 the keyboard trusted, 1 the console keys and fire, 2 stick 1, 3
; stick 2; bits 4-7 the same four held (or, a stick, worn) at the sample.
INSTATO	= $CE
; INSTKP: the cartridge's suite's status kept across its long memory test
; (the three-ways plan's Task 6), whose image lies over the suite's BSS page
; ($0800 up): the loader (cart/ldmem.asm) leaves INSTAT here, in low RAM
; (tested, and every low RAM test puts each byte back), the long test's
; start test takes its trusted groups from it (inset.asm: it never reads a
; group the dead test or the suite found bad or held), and back in the
; cartridge the boot starts from it (boot.asm), as from the dead test's
; hand-over. Under tape2's backcart's two marks ($07FE, $07FF).
INSTKP	= $07FD
