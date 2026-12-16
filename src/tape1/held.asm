; held (ramscreen; the cartridge's after the font in bank 0, where the
; bank's room is, $BE28-$BEFF: the flow-first plan's Task 17; a tape's and
; a disk's RAM test, its Task 19): the RAM test's row 21 HELD: and the
; inputs the boot's sample found held (F4, C18's line; common/insamp.asm,
; the cartridge's test 2 bank's inboot, a tape's or disk's display.asm's
; inset): INOK bits 3-7 START, SELECT, OPTION, FIRE, KEY, and a stick
; (the sticks' bit clear with the PIA proved: so until chipchk, which may
; clear it for the PIA, after this screen). None held: nothing. Uses A,
; X, Y and INB (inputs' byte: none is read meanwhile).
held	lda INOK
	lsr
	lsr
	lsr
	sta INB			; bits 0-4: START SELECT OPTION FIRE KEY
	lda INOK
	and #4
	ora PIABAD
	bne hh_ns
	lda #$20		; bit 5: STICK
	ora INB
	sta INB
hh_ns	lda INB
	beq hh_x
	PRINT 21, 0, s_held
	ldx #0
hh_lp	lsr INB
	bcc hh_n
	txa
	pha
	lda hh_lo,x
	ldy #>s_hst
	jsr puts
	pla
	tax
hh_n	inx
	cpx #6
	bne hh_lp
hh_x	rts
hh_lo	.byte <s_hst, <s_hse, <s_hop, <s_hfi, <s_hke, <s_hsk
s_held	dta d'HELD:',$FF
s_hst	dta d' START',$FF
s_hse	dta d' SELECT',$FF
s_hop	dta d' OPTION',$FF
s_hfi	dta d' FIRE',$FF
s_hke	dta d' KEY',$FF
s_hsk	dta d' STICK',$FF
	.if >s_hst<>>[*-1]
	.error "held: its names in one page (hh_lo's low bytes, #>s_hst)"
	.endif
