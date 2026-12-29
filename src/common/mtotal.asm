; mtotal: all the machine's RAM in K, in DVAL: every screen's of the board (board.asm) and the boot disk's older menu's
; (menu8.asm's row 22): the main RAM (RAMK), 64K with all four of Atari's banks, 16K a bank of an expansion, a Mosaic's 4K (xr.asm's
; count at the start: X4, NXB, XRU). Uses A and X.
mtotal	lda NXB
	sta DVAL
	lda #0
	ldx XRU
mt_x	asl DVAL
	rol
	dex
	bne mt_x
	sta DVAL+1
	lda X4
	cmp #4
	lda RAMK
	bcc *+4
	adc #63			; (C set)
	clc
	adc DVAL
	sta DVAL
	bcc *+5
	inc DVAL+1
	rts
