; The RAM test's page, the board's (common/board.asm, rows.txt's RAM screen; docs/DEVELOPMENT.md, "The
; RAM test's page"): one page from the first second to the result. Lines 2 to 4, 7 (an XL/XE's MMU) and 11 to 13, each filled as its
; test ends; at the end the verdict, the first fault's detail and the keys. In the library (lib.asm, RAMBOARD),
; so both stages of a one-load image have it. Needs low RAM passed; with no display it draws to nowhere
; and still works out the results.
;   ramstart  the page at work: names, keys, ZERO PAGE and STACK (low RAM passed, or nothing gets here)
;   ramrow    X = a row, its place in DTRES (1 ZERO PAGE ... 5 BANK 3, 14 BANK 4, 30 MMU, 31 BANKS 5-8, 32 EXP. RAM): its result, its line
;   ramdone   every row, the verdict (RVERD), the detail, the keys
;   ramskip   the test skipped (S): the banks a fault was found in, before the menu; the others stay as they were
;   ramdraw   the finished page from nothing (REDRAWV: the flashes, then the text again)
	.if [RS_B4_52K<>1] .or [RS_B1_8K<>1] .or [RS_B2_8K<>1] .or [RS_MMU_SELFIN&1] .or [RS_MMU_SELFRAM<>RS_MMU_SELFIN+1]
	.error "ramrow.asm: rows.txt's numbers or lines moved"
	.endif

ramstart lda #BS_RAM
	jsr bpage
	.ifndef SKIPKEY		; (no skip here: the table's key for it off, the machine left)
	PRINT 22, 0, s_rtbl
	.endif
	ldx #1
	jsr ramrow
	ldx #2

; ramrow: what the dead test, or this test before, found in a row is never made better: BAD stays, with its bits, and
; new ones are added; CAN'T TEST stays till the row is BAD; an OK stays where this test can't reach (above a bank with no RAM), and is BAD where the RAM itself is gone. The bits go back to BADMASK too, for
; the code (report). Uses A, X, Y, MTMP and bline's.
ramrow	cpx #30			; (lines 7, 12 and 13: the MMU's and the extra banks')
	bcc *+5
	jmp xrow
	lda #0			; its bad bits, and Y its result with none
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
	cmp rr_8k-3,x
	bcs rr_b
	iny			; (OK 8K: half of bank 1, or of bank 2 ...
	cpx #4
	bne rr_b
	lda MACHINE
	beq rr_b
	lda #$FF		; ... but no XL/XE had 24K: NO RAM, as on the dead test)
	bne rr_m		; (always)
rr_b	lda BADMASK-2,x
	cpx #3
	bne rr_m
	ora BADMASK+LDRIDX	; (bank 1: this program's own RAM too)
	jmp rr_m
rr_4	ldy OSRAM		; bank 4, the main 64K's last alone: under an XL/XE's OS (OK 64K); a 400/800's RAM at
	lda rr_os,y		; $C000 (xlram.asm's b4c0: OK 52K)
	bne rr_4x
	ldy MACHINE
	bne rr_4x
	lda #RS_B4_52K
rr_4x	tay
	lda BADMASK+4
rr_m	sta MTMP
	.ifdef XR
	cpx #4			; BANK 2 with the self-test in its place (the MMU's line: SELF-TEST STAYS IN, or AND RAM) is
	bne rr_d		; not the RAM's to answer for: CAN'T TEST: MMU BAD, its bits forgotten, whatever was found
	lda DT_MMU		; before the MMU's test (a tape's or a disk's comes after bank 2's; ramdone asks again). The
	lsr			; dead test's page the same (page.asm's judge): a line never blames a part a bad part explains
	cmp #RS_MMU_SELFIN/2
	bne rr_d
	ldy #RS_CANT+1
	lda #0
	sta DTMASK+3
	beq rr_c		; (always)
rr_d
	.endif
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
rr_c	lda #0
	sta BADMASK+2
	beq rr_s
rr_q
	.ifdef ROM
	cpx #6			; (BANK 4 is whole or none)
	bcs rr_r
	cmp #RS_B2_8K		; the dead test's OK, and the RAM ends in that bank (OK 8K: or at its start alone): it answered
				; the dead test and doesn't now (a board, or one of an 800's 8K boards, that lost contact as it
	beq rr_h		; warmed): all eight bits, BAD: NO RAM. Not NONE. The cartridge's alone: elsewhere an OK is this
	bcs rr_r		; test's own, and half of BANK 3 a 40K machine's real size
	lda RAMTOP
	cmp rr_end-1,x		; (ZERO PAGE, STACK: 0, never under it)
	bcs rr_n
	cmp rr_pg-3,x
	bcc rr_r
	bcs rr_go		; (always)
rr_h	lda RAMTOP		; (BANK 1's $00 is never the end)
	cmp rr_pg-3,x
	bne rr_r
rr_go	lda #$FF
	sta MTMP
	bne rr_n		; (always)
	.endif
rr_r	cpy #RS_NONE		; no RAM here now: what it was stays, NONE, or the OK of a bank above the one where this test's
	bne rr_n		; RAM ends (the sizing stops at the first gap), as the menu and the dead test's page have it
	ldy DTRES,x
	jmp rr_n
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
	pha			; the row on the board (BD_*: the three of line 2 are its fields)
	jsr rr_ix
	pla
	jmp bline
; rr_ix: X, a row's place in DTRES (1 to 5, 14 bank 4's; 30 the MMU's, 31 and 32 the extra banks'), to its BD_*, in X. Uses A.
rr_ix	cpx #6
	bcc ri_x
	txa
	sbc #8			; (C set) 14: 6
	cmp #7
	bcc ri_t
	sbc #15			; 30, 31, 32: 7, 8, 9
ri_t	tax
ri_x	lda rr_bd-1,x
	tax
	rts
rr_bd	.byte BD_ZP,BD_STACK,BD_B1,BD_B2,BD_B3,BD_B4	; by the place in DTRES, 1 to 5; 6 bank 4's
	.byte BD_MMU,BD_B58,BD_XRAM
rr_pg	.byte 0,$40,$80
rr_8k	.byte $21,$61,0		; by bank: the RAM ends under it: half the bank (BANK 3's isn't said)
	.ifdef ROM
rr_end	.byte 0,0,$40,$80,$A0	; by row, from ZERO PAGE: where its bank ends (BANK 3's under the cartridge)
	.endif
rr_os	.byte RS_NONE, RS_NONE, RS_OK, RS_CANT, RS_CANT+1	; by OSRAM (3 the PIA's, 4 the MMU's fault: stage2.asm)

rr_row	.byte 3,4,5,14,31,31,31,31,3,32	; the results' entries, 1 to XRIDX: their row (Atari's four line 12's, the expansion's 13's)
	.ifdef XR
RRN	= XRIDX
	.else			; (the 8K RAM tape's part 3: xlram.asm's xebanks, Atari's four alone; line 13 has no result there)
RRN	= LDRIDX
	.endif

; xrow: line 7 (X 30), an XL/XE's MMU, as xr.asm's mmu left it (none: a 400/800, or a format without the test);
; line 12 (31), BANKS 5-8, or 13 (32), EXP. RAM, from what xr.asm's walk and test left: X4 and NXB, the errors'
; tables, the expansion's first bad bank (XBV, its bits DT_XRAM+15), or the count's own fault, BANK SWITCH (xr.asm's
; xcount), which stays. Atari's four are four or none, and with the MMU's line BAD neither line was tested: CAN'T TEST.
xrow	cpx #31
	bcs xw_e
	ldy DT_MMU
	bpl xw_0
	rts
xw_e	ldy #RS_CANT		; an XL/XE's PIA bad: no port B
	lda PIABAD
	and MACHINE
	bne xw_0
	iny			; the MMU's line BAD: its
	lda DT_MMU
	bmi xw_g		; ($FF: none, a 400/800)
	cmp #RS_BAD
	bcs xw_0
xw_g	ldy #RS_NONE
	cpx #32
	beq xw_x
	lda X4
	cmp #4
	bne xw_0
	ldy #RS_B58_BANK5-1
xw_b	iny			; the first bad one of the four: its number and its bits
	lda BADMASK+5-RS_B58_BANK5,y
	bne xw_s
	cpy #RS_B58_BANK5+3
	bne xw_b
	ldy #RS_OK
	beq xw_s		; (always: A 0)
xw_x	lda NXB
	beq xw_0
	ldy DT_XRAM
	cpy #RS_XRAM_SWITCH
	beq xw_0
	ldy #RS_OK
	lda XBV
	beq xw_s
	ldy #RS_XRAM_BAD
	lda XMORE
	beq *+3
	iny
	lda DT_XRAM+15
	bne xw_s		; (always)
xw_0	lda #0
xw_s	sta MTMP
	sta DTMASK-1,x		; (15 after the result, as every RAM row's)
	jmp rr_s
	.if [RS_B58_BANK5+3<>RS_B58_BANK8] .or [RS_XRAM_MORE<>RS_XRAM_BAD+1] .or [DT_B58<>DTRES+31] .or [DT_MMU<>DTRES+30]
	.error "ramrow.asm: rows.txt's numbers of lines 12 and 13"
	.endif

	.ifdef SKIPKEY
ramskip	ldx #RRN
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
	.ifdef XR
	ldx #32			; from the last up, so the first BAD is the one kept
	.else
	ldx #31
	.endif
rd_lp	stx RBIT
	jsr ramrow
	ldx RBIT
	lda DTRES,x
	bmi rd_n		; (the MMU's line with no test: no result)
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
rd_1	cpx #30
	bne *+4
	ldx #15
	dex
	bne rd_lp
	ldx RVERD
	bne rd_2
	lda #<bv_pass
	ldy #>bv_pass
	bne rd_w		; (always)
rd_2	cpx #RS_BAD
	bne rd_3
	ldx RBANK		; (its row on the board: ramrow's sum)
	jsr rr_ix
	jsr bfault
	jmp rd_k
rd_x	rts
rd_3	lda #<bv_notall
	ldy #>bv_notall
rd_w	jsr bverd
rd_k	lda DISPOK
	beq rd_x
	lda #BK_DONE		; (and HELD's row, 21, has the name alone)
	jsr bkeys
	.ifndef SKIPKEY		; a tape's end: nothing to go on to (over GO's 19 columns: the machine stays)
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
	cpx #RRN+1
	beq rd_x
	lda rr_row-1,x
	cmp RBANK
	bne rd_f
	lda ECNTLO,x
	ora ECNTHI,x
	beq rd_f
	icl '../common/detail.asm'
	.ifndef SKIPKEY
s_rt22	dta d'R/START/',ARB+3,d'=RETEST   ',$FF	; (GO's 19 columns)
s_rtbl	dta d'               ',$FF	; (15 blanks: over SKIP alone, the machine at the row's right stays)
	.ifdef ONE16
s_next	dta d'NEXT: DIAG-16K-02-SYSTEM',$FF
	.else
s_next	dta d'NEXT: DIAG-8K-02-ROM',$FF
	.endif
	.endif
