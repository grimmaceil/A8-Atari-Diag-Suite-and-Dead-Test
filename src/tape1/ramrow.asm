; The RAM test's page, the board's (common/board.asm, rows.txt's RAM screen; docs/DEVELOPMENT.md, "The
; RAM test's page"): one page from the first second to the result. Lines 3 to 7 and 14, each filled as its
; test ends; at the end the verdict, the first fault's detail and the keys. In the library (lib.asm, RAMBOARD),
; so both stages of a one-load image have it. Needs low RAM passed; with no display it draws to nowhere
; and still works out the results.
;   ramstart  the page at work: names, keys, ZERO PAGE and STACK (low RAM passed, or nothing gets here)
;   ramrow    X = a row, its place in DTRES (1 ZERO PAGE ... 5 BANK 3, 14 BANK 4): its result, its line
;   ramdone   every row, the verdict (RVERD), the detail, the keys
;   ramskip   the test skipped (S): the banks a fault was found in, before the menu; the others stay as they were
;   ramdraw   the finished page from nothing (REDRAWV: the flashes, then the text again)
	.if [RS_B4_128K<>1] .or [RS_B1_8K<>1] .or [BD_ZP<>3] .or [BD_B4<>14]
	.error "ramrow.asm: rows.txt's numbers or lines moved"
	.endif

ramstart lda #BS_RAM
	jsr bpage
	.ifndef SKIPKEY		; (no skip here: the table's key for it off)
	lda #22
	jsr clrrow
	.endif
	ldx #1
	jsr ramrow
	ldx #2

; ramrow: what the dead test, or this test before, found in a row is never made better: BAD stays, with its bits, and
; new ones are added; CAN'T TEST stays till the row is BAD; an OK stays where this test can't reach (above a bank with no RAM), and is BAD where the RAM itself is gone. The bits go back to BADMASK too, for
; the code (report). Uses A, X, Y, MTMP and bline's.
ramrow	lda #0			; its bad bits, and Y its result with none
	tay
	cpx #3
	bcc rr_m
	cpx #14
	beq rr_4
	lda rr_pg-3,x		; a bank: its first page
	ldy #RS_NONE
	cmp RAMTOP
	lda #0
	bcs rr_m
	tay
	lda RAMTOP
	cmp #$21
	bcs rr_b
	iny			; (8K: bank 1's alone)
rr_b	lda BADMASK-2,x
	cpx #3
	bne rr_m
	ora BADMASK+LDRIDX	; (bank 1: this program's own RAM too)
	jmp rr_m
rr_4	ldy OSRAM		; bank 4: under the OS, and a 130XE's four with it (XERAM 1)
	lda rr_os,y
	clc
	adc XERAM
	tay
	lda BADMASK+4
	ora BADMASK+5
	ora BADMASK+6
	ora BADMASK+7
	ora BADMASK+8
rr_m	sta MTMP
	lda DTRES,x
	bmi rr_n		; ($FF: none yet)
	cmp #RS_CANT
	bcc rr_q
	cmp #RS_BAD
	bcs rr_o
rr_n	lda MTMP
	beq rr_s
	cpx #4			; bank 2 bad on an XL/XE with a bad PIA: that puts the self-test's
	bne rr_k		; ROM or a 130XE's bank there, so not the RAM's fault (rows.txt's NEEDS)
	lda PIABAD
	and MACHINE
	beq rr_k
	ldy #RS_CANT
	lda #0
	sta BADMASK+2
	beq rr_s
rr_q	cpy #RS_NONE		; OK or NONE by the dead test, and no RAM here now:
	bne rr_n
	tay			; what it was stays: NONE, or the OK of a bank above the one where this test's RAM
	cpy #RS_NONE		; ends (the sizing stops at the first gap), as the menu and the dead test's page have it.
	beq rr_n
	lda RAMTOP		; But the RAM ends at this bank's own first page: it answered the dead test and doesn't now (a
	cmp rr_pg-3,x		; board that lost contact as it warmed): all eight bits, BAD: NO RAM. (BANK 4, OK before the test
	bcc rr_n		; was run again: rr_pg+11 is a 14 of rr_row, under any RAMTOP: BAD too)
	dec MTMP		; ($FF: it was 0)
	bne rr_n		; (always)
rr_o	lda DTMASK-1,x		; BAD already: its bits stay
	ldy MTMP
	bne rr_p
	cpx #14			; (BANK 4, good now: the code's and the menu's entry too)
	bne rr_p
	sta BADMASK+4
rr_p	ora MTMP
	sta MTMP
rr_k	lda MTMP
	sta DTMASK-1,x		; (bank 4's: DTMASK+13, $035D)
	sta BADMASK-2,x		; (bank 4's place there: run's count, RNUM, set before each use)
	ldy #RS_RAM_NORAM	; all eight: NO RAM
	cmp #$FF
	beq rr_s
	ldy #RS_RAM_BIT0-1
rr_l	iny			; one: its own number; more: the mask says them
	lsr
	bcc rr_l
	beq rr_s
	ldy #RS_RAM_ANY
rr_s	tya
	sta DTRES,x
	inx			; the line: its place + 2, bank 4's 14 both
	inx
	cpx #16
	bne rr_d
	ldx #BD_B4
rr_d	jmp bline
rr_pg	.byte 0,$40,$80
rr_os	.byte RS_NONE, RS_NONE, RS_OK, RS_CANT	; by OSRAM

rr_row	.byte 3,4,5,14,14,14,14,14,3	; the results' entries, 1 to LDRIDX: their row

	.ifdef SKIPKEY
ramskip	ldx #LDRIDX
rk_lp	lda BADMASK,x
	beq rk_n
	stx RBIT
	lda rr_row-1,x
	tax
	jsr ramrow
	ldx RBIT
rk_n	dex
	bne rk_lp
	rts
	.endif

ramdraw	lda #BS_RAM
	jsr bpage
ramdone	lda #0
	.ifdef CARTRAM
	ldx CARTIN		; (a cartridge over 8K of the RAM: not all tested)
	beq rd_c
	lda #RS_NONE
rd_c
	.endif
	sta RVERD
	ldx #14			; from the last up, so the first BAD is the one kept
rd_lp	stx RBIT
	jsr ramrow
	ldx RBIT
	lda DTRES,x
	cmp #RS_BAD
	bcs rd_b
	cmp #RS_CANT
	bcc rd_n
	lda RVERD
	bne rd_n
	lda #RS_NONE
	bne rd_v		; (always)
rd_b	stx RBANK
	lda #RS_BAD
rd_v	sta RVERD
rd_n	cpx #14
	bne rd_1
	ldx #6
rd_1	dex
	bne rd_lp
	ldx RVERD
	bne rd_2
	lda #<bv_pass
	ldy #>bv_pass
	bne rd_w		; (always)
rd_2	cpx #RS_BAD
	bne rd_3
	ldx RBANK		; (its line: ramrow's sum)
	cpx #BD_B4
	beq rd_l
	inx
	inx
rd_l	jsr bfault
	jmp rd_k
rd_x	rts
rd_3	lda #<bv_notall
	ldy #>bv_notall
rd_w	jsr bverd
rd_k	lda DISPOK
	beq rd_x
	lda #BK_DONE
	jsr bkeys
	lda #21			; (HELD's)
	jsr clrrow
	.ifndef SKIPKEY		; a tape's end: nothing to go on to
	lda #22
	jsr clrrow
	PRINT 22, 0, s_rt22
	PRINT 20, 0, s_next
	.endif
	.ifdef CARTRAM
	lda CARTIN
	beq rd_nc
	PRINT 19, 0, s_cartln
rd_nc
	.endif
	lda RVERD
	cmp #RS_BAD
	bne rd_x
	ldx #0			; the detail: the first entry with errors of the bank the verdict names
rd_f	inx			; (none: only an earlier test found it bad)
	cpx #LDRIDX+1
	beq rd_x
	lda rr_row-1,x
	cmp RBANK
	bne rd_f
	lda ECNTLO,x
	ora ECNTHI,x
	beq rd_f
	icl '../common/detail.asm'
	.ifndef SKIPKEY
s_rt22	dta d'R/START/',ARB+3,d'=RETEST',$FF
	.ifdef ONE16
s_next	dta d'NEXT: DIAG-16K-02-SYSTEM',$FF
	.else
s_next	dta d'NEXT: DIAG-8K-02-ROM',$FF
	.endif
	.endif
