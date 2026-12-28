; held (ramscreen; the cartridge's after the font in bank 0, where the
; bank's room is, $BE28-$BEFF: the flow-first plan's Task 17; a tape's and
; a disk's RAM test, its Task 19): the RAM test's row 21 HELD: and every
; input the start found held, or a wait for release since (report.asm's
; waitrel, wrdrop.asm: rulings T9b-1, FW-1) found still down (F4, C18's line; common/
; insamp.asm, the cartridge's test 2 bank's inboot, a tape's or disk's
; inset): the keys seen down, INOK bits 3-7 START, SELECT, OPTION, FIRE,
; KEY (fire is named and no more: it acts on no prompt, so one held drops
; no console key, ruling FR-2; test 4 finds it); the sticks by INSTAT's
; held bits, STK1 and STK2 (bits 6, 7: each port).
; ROM (the cartridge's: the dead test's hand-off, the three-ways plan's
; Task 2b, ruling T2b-2: a group it found held is dropped though let go
; since, and is named all the same; a tape's or disk's start test makes
; INSTAT afresh, so there a held group is one seen down): KEY by INSTAT's
; bit 4 too, and for the console keys (bit 5) with none of them seen down
; now CONSOLE (the dead test names which, its row 13; only the group's bit
; is handed over). The row's longest is 38 columns (HELD: SELECT OPTION
; FIRE KEY STK1 STK2: all three console keys down is P_GTIA failing, none
; of them read, and no press to waitrel); the board's name of the
; screen, at the row's right edge, goes under one that reaches it. None
; held: nothing. Uses A, X, Y and INB (inputs' byte: none is read
; meanwhile).
held	lda INOK
	lsr
	lsr
	lsr
	sta INB			; bits 0-4: START SELECT OPTION FIRE KEY
	.ifdef ROM
	lda INSTAT
	and #$10		; the keyboard held (INSTAT bit 4): KEY, bit 4
	ora INB
	sta INB
	.endif
	lda INSTAT
	lsr
	and #$60		; the sticks (INSTAT bits 6, 7): bits 5, 6
	ora INB
	sta INB
	.ifdef ROM
	and #7
	bne hh_c
	lda #$20		; the console keys' group held, none of them
	bit INSTAT		; seen down: bit 7
	beq hh_c
	lda INB
	ora #$80
	sta INB
	.endif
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
	cpx #hh_hi-hh_lo
	bne hh_lp
	.ifdef RAMBOARD
hh_e	lda CUR			; into the screen's name: the names of what is held win, the rest of the row blank (CUR's low
	cmp #<[21*40+BN_RAM]	; byte is the block's place: SCRPG is a 1K block's)
	bcc hh_x
	cmp #<[22*40]
	bcs hh_x
	lda #0
	jsr putc
	bne hh_e		; (always: putc's INC of CUR)
	.endif
hh_x	rts
	.ifdef ROM
hh_lo	.byte <s_hst, <s_hse, <s_hop, <s_hfi, <s_hke, <s_hsk, <s_hs2, <s_hsf
hh_hi	.byte >s_hst, >s_hse, >s_hop, >s_hfi, >s_hke, >s_hsk, >s_hs2, >s_hsf	; (the
				; names cross a page in some images)
	.else
hh_lo	.byte <s_hst, <s_hse, <s_hop, <s_hfi, <s_hke, <s_hsk, <s_hs2
hh_hi	.byte >s_hst, >s_hse, >s_hop, >s_hfi, >s_hke, >s_hsk, >s_hs2
	.endif
s_held	dta d'HELD:',$FF
s_hst	dta d' START',$FF
s_hse	dta d' SELECT',$FF
s_hop	dta d' OPTION',$FF
s_hfi	dta d' FIRE',$FF
s_hke	dta d' KEY',$FF
s_hsk	dta d' STK1',$FF
s_hs2	dta d' STK2',$FF
	.ifdef ROM
s_hsf	dta d' CONSOLE',$FF
	.endif
