; held (ramscreen; the cartridge's after the font in bank 0, where the
; bank's room is, $BE28-$BEFF: the flow-first plan's Task 17; a tape's and
; a disk's RAM test, its Task 19): the RAM test's row 21 HELD: and every
; input group the start dropped as held (F4, C18's line; common/insamp.asm,
; the cartridge's test 2 bank's inboot, a tape's or disk's inset): the keys
; its sample saw down, INOK bits 3-7 START, SELECT, OPTION, FIRE, KEY; and
; by INSTAT's held bits (the three-ways plan's Task 2b, ruling T2b-2: a
; group the dead test found held is dropped though let go since, and is
; named all the same) KEY (bit 4), STK1 and STK2 (bits 6, 7: each port),
; and for the console's group (bit 5) with none of its keys seen down
; START/FIRE, the two the dead test samples. The row's longest is 38
; columns (HELD: SELECT OPTION FIRE KEY STK1 STK2: all three console keys
; down is P_GTIA failing, none of them read). None held: nothing. Uses A,
; X, Y and INB (inputs' byte: none is read meanwhile).
held	lda INOK
	lsr
	lsr
	lsr
	sta INB			; bits 0-4: START SELECT OPTION FIRE KEY
	lda INSTAT
	and #$10		; the keyboard held (INSTAT bit 4): KEY, bit 4
	ora INB
	sta INB
	lda INSTAT
	lsr
	and #$60		; the sticks (INSTAT bits 6, 7): bits 5, 6
	ora INB
	sta INB
	and #$0F
	bne hh_c
	lda #$20		; the console's group held, none of its keys
	bit INSTAT		; seen down: bit 7
	beq hh_c
	lda INB
	ora #$80
	sta INB
hh_c	lda INB
	beq hh_x
	PRINT 21, 0, s_held
	ldx #0
hh_lp	lsr INB
	bcc hh_n
	txa
	pha
	ldy hh_hi,x
	lda hh_lo,x
	jsr puts
	pla
	tax
hh_n	inx
	cpx #8
	bne hh_lp
hh_x	rts
hh_lo	.byte <s_hst, <s_hse, <s_hop, <s_hfi, <s_hke, <s_hsk, <s_hs2, <s_hsf
hh_hi	.byte >s_hst, >s_hse, >s_hop, >s_hfi, >s_hke, >s_hsk, >s_hs2, >s_hsf	; (the
				; eight names cross a page in some images)
s_held	dta d'HELD:',$FF
s_hst	dta d' START',$FF
s_hse	dta d' SELECT',$FF
s_hop	dta d' OPTION',$FF
s_hfi	dta d' FIRE',$FF
s_hke	dta d' KEY',$FF
s_hsk	dta d' STK1',$FF
s_hs2	dta d' STK2',$FF
s_hsf	dta d' START/FIRE',$FF
