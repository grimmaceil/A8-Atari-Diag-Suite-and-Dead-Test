; The frame kernel's set-up (show.asm): macros and numbers only, no bytes of its own.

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
