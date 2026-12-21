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
;                     CPU: PSON, PSTURN and WAYS3 (its keys), in a plain bank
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

; The turns' three ways (ruling R-3W, the three-ways plan's Task 5; the
; mapping and the functions' lines: framemac.asm): a ROM-phase turn takes
;   go on (bank 1 proved)       SPACE   START    right
;   the next round              T       SELECT   down
;   the screen off while held   F       OPTION   up
; on its kernel show (romid/rkeys.asm, the reader's bank) and on its plain
; show (romid/plain.asm), by WAYS3 below: no other input acts (not any key,
; not fire, not left).
;
; FNACT go, next[, stale]: one group's lines in A (port A's form, 0 down:
; bits 3 and 7 go on, 1 and 5 the next round, 0 and 4 the screen off) act:
; go on: a jump to go, only with bank 1 proved (S 0: RAMOK's rule, R31; else
; its lines count as up); the next round: a jump to next; the screen off: V
; set (the caller writes DMACTL once every group is read: bit dtop, whose
; first byte, $70, has bit 6). With stale (the kernel show) only on a fresh
; press: Y bit 6 clear and a line down: a jump to stale, nothing acts.
; Uses A and X; C kept (the plain show carries timer 2's verdict in it), V
; only set.
.macro FNACT
	tsx
	beq fa_p
	ora #$88		; (bank 1 not proved: nothing goes on)
fa_p	ora #$44		; (left: no function)
	eor #$FF		; (1: down)
	beq fa_x
	tax
	.if :0>2
	tya			; one down: as none, unless fresh
	and #$40
	bne fa_f
	jmp :3
fa_f
	.endif
	txa
	and #$88
	beq fa_n
	jmp :1
fa_n	txa
	and #$22
	beq fa_o
	jmp :2
fa_o	bit dtop
fa_x
.endm

; WAYS3 go, next[, stale]: a turn's look at its three ways, the console keys,
; then the keyboard, then the sticks, each read only after its chip answers
; at this look and each acting by FNACT (so two functions pressed at once on
; two groups: the first group's). With bank 1 proved (S 0) a group held at
; the round's start is not read (R_STUCK, R_STKM: the flow-first plan's Task
; 14, F4; each stick by itself). After it V set: a screen-off input is down
; (the caller's DMACTL). Uses A and X; Y kept.
;   The kernel show (three arguments; romid/rkeys.asm): V in, GTIA's console
;   port answered in this frame's row 21 (frame.asm's P_GTIA); the keyboard
;   after the caller's P_POKEYQ, with the heartbeat (C5); the sticks after
;   P_PIAF here.
;   The plain show (two; romid/plain.asm, after each outer turn, every 0.38
;   s, so a 0.5 s tap is seen; a press acts as read: no fresh bit, Y is the
;   line and the count): its own probes, P_GTIA, P_PIAF, and for the keyboard
;   P_POKEYQ and P_TIMER2 (C5: no heartbeat here). Those two first, their
;   verdict in C across the console keys (P_TIMER2's SBC takes V; P_GTIA and
;   FNACT keep C): with POKEY out, or its timers the reason for the plain
;   show, no key is read (a 400/800's bus fails P_POKEYQ at its first read;
;   an XL/XE's passes it, never P_TIMER2: 8 ms a look there, its 256
;   tries, 0.1 s a turn; a timer that runs: 1.2 ms). The plain show's
;   old rule, nothing written to the PIA, gave way to the standard probe:
;   P_PIAF's failsafe writes, then PACTL bit 2 for the read and back.
.macro WAYS3
	.if :0<3
	P_POKEYQ w3_t
	P_TIMER2 w3_t
	clc
	bcc w3_g
w3_t	sec
w3_g	clv
	P_GTIA w3_k
	.else
	bvc w3_k
	clv			; (V from here: the screen off)
	.endif
	tsx
	bne w3_c
	lda R_STUCK		; a console key held at the round's start: their
	and #STK_CON		; group not read
	bne w3_k
w3_c	ldx CONSOL		; the console keys' lines (framemac.asm's fnc)
	lda fnc,x
	.if :0<3
	FNACT :1,:2
	.else
	FNACT :1,:2,:3
	.endif
w3_k
	.if :0<3
	bcs w3_s		; (no POKEY, or its timer 2 dead)
	.endif
	tsx
	bne w3_r
	lda R_STUCK		; a key held at the round's start: the keyboard not
	and #STK_KEY		; read
	bne w3_s
w3_r	ldx #0
	KFN			; (framemac.asm: X 1 SPACE, 2 T, 3 F; V kept)
	lda fnk,x
	.if :0<3
	FNACT :1,:2
	.else
	FNACT :1,:2,:3
	.endif
w3_s	P_PIAF w3_p,w3_e,w3_e	; (failing: port A not read, nothing more written)
w3_p	lda PACTL		; the sticks, both ports (PACTL bit 2 for the read,
	ora #4			; then back: $D300 is DDRA, the store, the rest of
	sta PACTL		; the time)
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	txa
	tsx
	bne w3_n
	ora R_STKM		; (bank 1 proved: a held stick's lines up)
w3_n
	.if :0<3
	FNACT :1,:2
	.else
	FNACT :1,:2,:3
	.endif
w3_e
.endm
