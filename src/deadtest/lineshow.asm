; The two ways to show a ROM-phase line (the flow-first plan's Task 10;
; docs/superpowers/specs/2026-11-27-deadtest-more-design.md, "The two ways
; to show a line"): macros and numbers only, no bytes of its own.
;
;   The kernel show   the frame kernel (frame.asm): the RAM rows and the
;                     line in row 9. A turn's display bank (romid/turn.asm)
;                     and the show bank (show.asm) set the chips for it with
;                     KSETUP; the display bank times a line with KTIMER and
;                     looks at the time once a frame with KBEAT.
;   The plain show    the title row and the line, from a display list in
;                     ROM that ANTIC runs by itself, the time counted by the
;                     CPU: PSON, PSTURN and PS_KEYS, in a plain bank
;                     (romid/plain.asm), which a display bank goes to when
;                     its clock probe (probe.asm's P_FRAME, then P_TIMER)
;                     fails or the kernel's heartbeat misses.
;
; The show bank, every display bank and every plain bank include this file.

C_NONE	= $04			; a bank with no RAM (not a fault above bank 1)
PMCOL	= 30			; the bit digits' first column (76543210)

; KSETUP: the chips as the frame kernel needs them: the font, player 0
; written directly (no P/M DMA: GRAFP0 from a bank's mask, a black box at
; each bad bit's digit, quadruple width, in front), the screen on. Uses A.
.macro KSETUP
	lda #>FONTAT
	sta CHBASE
	lda #0
	sta GRACTL		; players written directly, no DMA
	sta GRAFP0
	lda #3			; quadruple width: a bit to a column
	sta SIZEP0
	lda #48+PMCOL*4		; the digits' first column (a column = 4 clocks)
	sta HPOSP0
	lda #C_BLACK		; (on the BAD row's red: a dark gap)
	sta COLPM0
	lda #1			; players in front: the digit keeps PF1's
	sta PRIOR		; brightness over the box
	lda #$22
	sta DMACTL
.endm

; KTIMER count: a kernel line's two timers (p1's call P4). POKEY's timers
; 1 and 2 joined at 15 kHz (AUDCTL $11: a tick a scan line) count the
; line's time, count + 1 lines: IRQST bit 1 falls when it is up. Timer 4
; alone, on the same clock, is the heartbeat: KB_HB + 1 lines (10.2 ms:
; under a frame), IRQST bit 2. All voices silent. STIMER before IRQEN (a
; timer still on an old count can't latch its bit at once: ruling R18;
; gap M0-33). The first look (KBEAT) comes a frame later at least: the
; kernel's top wait and its rows. Uses A.
KB_HB	= 159
.macro KTIMER
	lda #0
	sta IRQEN
	sta AUDC1
	sta AUDC1+2
	sta AUDC1+6
	lda #$11
	sta AUDCTL
	lda #<:1
	sta AUDF1
	lda #>:1
	sta AUDF1+2
	lda #KB_HB
	sta AUDF1+6
	sta STIMER
	lda #6
	sta IRQEN
.endm

; KBEAT miss, hb, tm, again: the kernel show's look at its clock, once a
; frame (hb, tm: IRQST's masks for the heartbeat and the time; a line's are
; 4, timer 4, and 2, timers 1+2).
;   1. The heartbeat first: its bit reads 0 (it fired since the last
;      look); with IRQEN's bit cleared it reads 1 (it lets go); IRQEN as it
;      was, so it fires again before the next look.
;   2. Then the time: its bit reads 1: not up, a jump to again (another
;      frame). It reads 0: it must read 0 on 8 reads running and, with its
;      IRQEN bit cleared, 1: the time is up, on through the macro's end.
;   3. Anything else is a miss: a jump to miss (the plain show).
; POKEY gone in the middle of a line: an XL/XE's bus reads $FF, the
; heartbeat's bit never 0: a miss at the next look (the time's bit alone
; would read 1 for ever). A varying bus passes 1 about one look in four,
; and then calls the time up about 1 time in 2^9: a miss within a few
; frames, never a line that ends early. Uses A and X; leaves IRQEN = hb
; when the time is up (the caller clears it).
.macro KBEAT
	lda IRQST
	and #:2
	bne kb_m
	lda #:3
	sta IRQEN
	lda IRQST
	and #:2
	beq kb_m
	lda #[:2|:3]
	sta IRQEN
	lda IRQST
	and #:3
	beq kb_u
	jmp :4
kb_u	ldx #8
kb_1	lda IRQST
	and #:3
	bne kb_m
	dex
	bne kb_1
	lda #:2
	sta IRQEN
	lda IRQST
	and #:3
	bne kb_x
kb_m	jmp :1
kb_x
.endm

; The plain show's time: outer turns as code (p1's call P14): the time is
; the number of copies of PSTURN that run, PS_N1 for a line before its
; words (~1.5 s) and PS_N2 for its hold (~3 s), never a count in a register
; that a key's read could lose. One turn: X 256 times round an 8-bit shift
; register in A (asl, and eor #$1D when a 1 comes out: 255 steps back to
; its start; no adc, no sbc), 2,684 cycles a round: 687,112 cycles, 0.384 s
; on an NTSC machine (0.387 s on a PAL one; a few per cent more on a real
; machine, where ANTIC's fetches for the three text rows and the memory
; refresh take cycles; the simulator takes none: measured there, the same
; with ANTIC drawing and with none, pl-noantic: 1.54 s and 3.07 s).
PS_N1	= 4			; a line before its words: 1.54 s
PS_N2	= 8			; its hold: 3.07 s
PS_SEED	= 1
.macro PSTURN
	ldx #0
pt_o	lda #PS_SEED
pt_i	asl
	bcc pt_s
	eor #$1D
pt_s	cmp #PS_SEED
	bne pt_i
	dex
	bne pt_o
.endm

; PSON: the chips for the plain show: the font, no player, a black
; background, the screen on (the display list is the caller's). Uses A.
.macro PSON
	lda #>FONTAT
	sta CHBASE
	lda #0
	sta GRACTL
	sta GRAFP0
	sta COLPF2
	lda #$22
	sta DMACTL
.endm

; PS_KEYS again: the plain show's keys, after each outer turn (every 0.38
; s): SELECT, the round again (a jump to again); OPTION, the screen off
; while it is held. The console keys only (GTIA's CONSOL): no stick, so a
; plain bank writes nothing to the PIA. Uses A. With POKEY out no input is
; read (every input may read as pressed: the POKEY-out design's D2): the
; plain bank's turns for it are PSTURN alone, no PS_KEYS (romid/plain.asm's
; pl_o: which code runs is the "no input" way). The console keys only after
; GTIA's console port answers, at each look (probe.asm's P_GTIA: the
; flow-first plan's Task 13); failing, none is read: the screen on (before,
; GTIA out on a random bus ended a line at random on SELECT's noise). Uses
; A and X (PSTURN sets X afresh).
.macro PS_KEYS
	P_GTIA pk_1
	lda CONSOL
	and #2
	bne pk_2
	jmp :1
pk_2	lda CONSOL
	and #4
	beq pk_o
pk_1	lda #$22
	bne pk_d
pk_o	lda #0
pk_d	sta DMACTL
.endm
