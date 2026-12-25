; The frame kernel's set-up and its look at its clock (show.asm; the flow-first
; plan's Task 10): macros and numbers only, no bytes of its own.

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

; The heartbeat's count: a timer alone at 15 kHz (a tick a scan line), KB_HB + 1
; lines: 10.2 ms, under a frame.
KB_HB	= 159

; KBEAT miss, hb, tm, again: the show bank's look at its clock, once a
; frame (hb, tm: IRQST's masks for the heartbeat and the time; the show
; bank's are 2, timer 2, and 4, timers 3+4).
;   1. The heartbeat first: its bit reads 0 (it fired since the last
;      look); with IRQEN's bit cleared it reads 1 (it lets go); IRQEN as it
;      was, so it fires again before the next look.
;   2. Then the time: its bit reads 1: not up, a jump to again (another
;      frame). It reads 0: it must read 0 on 8 reads running and, with its
;      IRQEN bit cleared, 1: the time is up, on through the macro's end.
;   3. Anything else is a miss: a jump to miss.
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
