; bmach: the machine, or the board that it is, and all its RAM at the right edge of row X (board.asm's bkeys): 400/800 48K,
; 800 INCOGNITO 1072K. Its names: rows.txt's [boards], build/machines.asm. The cartridge's bank 0 has it in the extra banks'
; bank (cart/xrbank.asm), by XBGO. Uses A, X, Y, CUR, SPTR, DVAL, MTMP.
bmach	stx MTMP
	BOARDID			; A: $80 a board in its XL/XE map, $90 in an 800's: bm_tab's 6 and 9; 0: MACHINE's, 0 and 3
	beq ma_m
	and #$10
	beq *+4
	lda #3
	adc #5			; (C set, BOARDID's match)
	bne ma_b		; (always)
ma_m	lda MACHINE
	asl
	adc MACHINE
ma_b	tay
	pha
	.ifdef PARTS		; (the 8K RAM tape's part 3 counts no RAM: the name alone, where a size of two digits would end)
	lda bm_tab,y
	adc #4			; (C clear: a name's 36 columns at most, MACHINE's or BOARDID's sum)
	tax
	.else
	jsr mtotal
	ldx bm_tab,y		; its column with a size of two digits; one right for 8K, one left for each more
	lda DVAL
	cmp #10
	lda DVAL+1
	sbc #0
	bcs *+3
	inx
	lda DVAL
	cmp #100
	lda DVAL+1
	sbc #0
	bcc ma_c
	dex
	lda DVAL
	cmp #<1000
	lda DVAL+1
	sbc #>1000
	bcc ma_c
	dex
ma_c
	.endif
	lda MTMP
	jsr at
	pla
	tax
	lda bm_tab+1,x
	ldy bm_tab+2,x
	.ifdef PARTS
	jmp puts
	.else
	jsr puts
	lda #0
	jsr putc
	jsr putdec
	lda #$2B		; K
	jmp putc
	icl 'mtotal.asm'
	.endif
	icl '../../build/machines.asm'	; bm_tab
