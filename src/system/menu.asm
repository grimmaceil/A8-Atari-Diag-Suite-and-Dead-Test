; The menu, the one results screen (rows.txt's MENU, docs/DEVELOPMENT.md, "The menu"): the cartridge's
; own bank (MENUBANK) and the 32K tape. All 20 lines, always, from where the tests leave their results:
; the dead test's and the RAM test's at DTRES, test 1's at DT_BASIC and DT_OWN, tests 2 to 7's at DT_T (vars.asm).
;   trun   the suite's start, from the RAM test: test 1; the RAM test having run again from here, or the
;          long memory test (KEEP): the menu, every result kept (with a picture)
;   final  past the last test: the menu, and the end's sound with it (msound)
;   menu   SPACE, START, right run the chosen line, the inverse one (MSEL); SELECT, down the next, OPTION,
;          up the one before; 0-7 that test at once, 9 the long memory test: MOVE's stop between 7 and 0 (MSEL
;          8, its words on row 23), as with POKEY out there is no 9. It waits as long as it takes
MPART	= BSS+$E3		; the bad parts, a bit each (bd_menu's), for MANY FAULTS
MFLT	= BSS+$E4		; the first bad row's line, 0 none
MNOT	= BSS+$E5		; nonzero: something not tested
MRES	= BSS+$E6		; a row's result
MROW	= BSS+$E7		; its entry in bd_tab, and in bd_menu
MLINE	= BSS+$E8		; its row on the board (BD_*)
MVER	= BSS+$E9		; the verdict's kind: RS_OK, RS_NONE (not all tested), RS_BAD

trun
	.ifndef ROM		; (the cartridge: each test's bank)
	jsr tinit
	.endif
	inc MSEL		; (from the RAM test, 0: on to test 1)
	lda DISPOK
	bne tu_p
	sta KEEP		; no picture: no menu, all of them in order, then final; from its RAM
	inc MMODE		; test all of them again
tu_p	lda KEEP
	bne tu_k
	ldx #7
	lda #$FF
tu_l	sta DT_T,x		; (1: DT_OWN)
	dex
	bne tu_l
	beq mgo			; (always)
tu_k	dec KEEP
	beq menu		; (always)

; mgo: the chosen test, its old result kept till it has a new one; 0, the RAM test, from its start (its rows are its own).
mgo	jsr waitrel
	sta ENDING		; (waitrel: A 0)
	jsr mclr
	lda MSEL
	bne mg_t
	inc KEEP
	jmp RAMAGAIN
mg_t	tax
	lda #$FF
	eor bitn-1,x		; its "ran" bit goes (tresult: not run is no pass)
	and MRUN
	sta MRUN
	dex
	txa
	asl
	sta TIDX
	jsr tnextv
	jmp (NEXTVEC)

; mclr: no test's items (BADMASK 1-9), nor what the end plays. A 0, X 0.
mclr	lda #0
	ldx #9
mc_l	sta BADMASK,x
	dex
	bne mc_l
	rts

final	lda #8
	sta MSEL
menu	lda #0
	sta MMODE
	sta COLBK		; (C_BLACK)
	jsr waitrel		; (before the page: a tap as it comes is taken)
	lda #$80
	sta ENDING		; report.asm: its presses are the menu's
	lda MSEL
	pha
	and #7
	sta MSEL
	jsr mdraw
	pla
	cmp #8
	bne mn_lp

; msound: the end's sound, by the verdict: the charge twice; the doom, then the bad RAM banks', the ROMs' and
; the first bad chip's codes (mdraw's BADMASK); the notice. Once with the text up, and its border stays;
; with no picture again and again. Any press ends it and acts, in the menu's loop (report.asm's RPMENU).
msound	lda #8			; (report.asm: the end's codes)
	sta TEST
	lda #7
	sta NBANKS
	lda #<mn_lp
	sta CONTVEC
	lda #>mn_lp
	sta CONTVEC+1
	lda MVER
	bne ms_n
	jmp pass
ms_n	cmp #RS_BAD
	beq ms_b
	jmp partial
ms_b	jmp report

mn_lp	jsr vsync
	lda INOK		; no input left: the chosen line runs, so the tests in order; then the end,
	and #7			; again and again
	bne mn_in
	lda MSEL
	bne mn_go
	beq msound
mn_in	jsr inputs		; (and a press that ended the sound)
	ora SLATCH
	ldx #0
	stx SLATCH
	ldx DISPOK		; no picture: whatever is pressed, line 0 (the end's)
	bne mn_p
	tax
	beq mn_lp
	bne mn_go		; (always)
mn_p	lsr
	bcs mn_go
	lsr
	ldy #1
	bcs mn_mv
	lsr
	ldy #$FF
	bcs mn_mv
	and #$10>>3		; another key: a digit?
	beq mn_lp
	lda KBCODE
	and #$3F
	ldx #9
mn_d	cmp mn_key,x
	beq mn_dg
	dex
	bpl mn_d
	bmi mn_lp		; (always)
mn_dg	cpx #9
	.ifdef LONGT
	bne mn_t
	lda RAMTOP		; (the long memory test copies itself to RAM: 16K or more)
	cmp #$40
	bcc mn_lp
mn_9	jsr waitrel
	jmp xmem
	.else
	beq mn_lp
	.endif
mn_t	stx MSEL
mn_go
	.ifdef LONGT
	lda MSEL
	cmp #8
	beq mn_9
	.endif
	jmp mgo
mn_mv	tya
	pha
	lda #0
	jsr mhl
	ldx #7			; the last stop: 7, or 8
	.ifdef LONGT
	lda #$3F
	cmp RAMTOP
	bcs mn_m
	inx
mn_m
	.endif
	pla
	clc
	adc MSEL
	sta MSEL
	cpx MSEL
	bcs mn_mx
	asl			; past it: the first; $FF, up from the first (C set): the last
	bcs mn_ml
	ldx #0
mn_ml	stx MSEL
mn_mx	lda #$80
	jsr mhl
	jsr waitrel
	jmp mn_lp
mn_key	.byte $32, $1F, $1E, $1A, $18, $1D, $1B, $33, $FF, $30	; KBCODEs of 0-7 and 9

; mdraw: the page: each row's result, or its name alone; what of it the end plays, in BADMASK; the verdict.
mdraw	jsr mclr
	sta MPART
	sta MFLT
	sta MNOT
	lda #BS_MENU
	jsr bpage
	BOARDID			; row 23's right edge: the machine, or the board that it is, and all its RAM:
	beq md_bm		; 400/800 48K, 800 INCOGNITO 1072K
	and #$10
	beq *+4
	lda #3
	adc #5			; (C set, BOARDID's match: bm_tab's 6 its XL/XE map, 9 an 800's)
	bne md_bn
md_bm	lda MACHINE
	asl
	adc MACHINE
md_bn	sta MROW
	tay			; (bm_tab: its column with a size of two digits; one left for each more)
	lda NXB			; all its RAM, in K: the main RAM, 64 with Atari's four banks, 16 a bank of an expansion
	sta DVAL		; (xr.asm's count: X4, NXB)
	lda #0
	ldx #4
md_bx	asl DVAL
	rol
	dex
	bne md_bx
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
	ldx bm_tab,y
	lda DVAL
	cmp #100
	lda DVAL+1
	sbc #0
	bcc md_bc
	dex
	lda DVAL
	cmp #<1000
	lda DVAL+1
	sbc #>1000
	bcc md_bc
	dex
md_bc	lda #23
	jsr at
	ldx MROW
	lda bm_tab+1,x
	ldy bm_tab+2,x
	jsr puts
	lda #0
	jsr putc
	jsr putdec
	lda #$2B		; K
	jsr putc
	.ifdef LONGT
	lda RAMTOP
	cmp #$40
	bcs md_t
	.endif
	lda #BL_ROW		; no long memory test: its key's words blank
	ldx #BL_COL
	jsr at
	ldx #BL_LEN
md_9	lda #0
	jsr putc
	dex
	bne md_9
md_t	ldx #256-BDLEN
md_r	jsr bnext
	bne md_w
	jmp md_v
md_w	lda bd_tab+6,x		; (BD_*: the line, and which of its fields)
	sta MLINE
	stx MROW
	ldy bd_menu,x
	lda DTRES+15,y		; (a RAM row's bad bits)
	sta MTMP
	lda DTRES,y
	bpl md_a
	ldy MACHINE		; not run; a 400/800 has no BANK 4 and no BASIC to run
	bne md_a
	ldy bd_menu+1,x
	bpl md_a
	lda #RS_NONE
md_a	sta MRES
	cmp #$FF		; OK, or not run, and a chip it needs is BAD: not tested
	beq md_n
	cmp #RS_NONE
	bcs md_s
md_n	ldy bd_menu+3,x
	lda DTRES,y
	sec
	sbc #RS_BAD
	bmi md_2		; (0-29 and $FF)
	lda #RS_CANT
	bne md_c		; (always)
md_2	ldy bd_menu+4,x
	lda DTRES,y
	sec
	sbc #RS_BAD
	bmi md_s
	lda #RS_CANT+1
md_c	sta MRES
md_s	lda MRES
	bmi md_nr
	cmp #RS_CANT
	bcc md_d
	cmp #RS_BAD
	bcs md_b
	inc MNOT
	bne md_d		; (always)
md_b	cmp bd_menu+2,x		; does it count as a bad part?
	bcs md_p
	lda bd_menu+1,x
	and #$7F
	ora MPART
	sta MPART
md_p	lda MFLT
	bne md_e
	lda MLINE
	sta MFLT
md_e	lda bd_menu+5,x		; $80: test 1's item, else a RAM bank
	asl
	bcs md_o
	lsr
	ora BADMASK+8
	sta BADMASK+8
	bcc md_d		; (always)
md_o	lsr
	ora BADMASK+1
	sta BADMASK+1
md_d	ldx MLINE
	lda MRES
	jsr bline
	jmp md_x
md_nr	inc MNOT
md_x	ldx MROW
	jmp md_r

md_v	lda DT_OWN		; the program's own CRC32, and all the ROMs read
	bmi md_vn
	cmp #RS_CANT
	bcc md_vm
	cmp #RS_BAD
	bcc md_vn
	lda #$20		; (test 1's item 6)
	ora BADMASK+1
	sta BADMASK+1
	ldx #RS_BAD
	stx MVER
	.ifdef ROM
	lda #<bv_cart
	ldy #>bv_cart
	bne md_bv		; (always)
	.else
	lda #<bv_fault
	ldy #>bv_fault
	jsr bverd
	PUTSTR s_own
	jmp md_h
	.endif
md_vn	inc MNOT
md_vm	ldx #RS_BAD
	lda MPART		; two bits or more?
	sec
	sbc #1
	and MPART
	beq md_v1
	lda #<bv_many
	ldy #>bv_many
	bne md_bv		; (always)
md_v1	stx MVER
	ldx MFLT
	beq md_v0
	jsr bfault
	jmp md_h
md_v0	ldx #RS_NONE
	lda MNOT
	.ifndef ROM
	ora CARTIN		; (a cartridge hid 8K of the RAM)
	.endif
	beq md_ok
	lda #<bv_notall
	ldy #>bv_notall
	bne md_bv		; (always)
md_ok	ldx #RS_OK
	lda #<bv_pass
	ldy #>bv_pass
md_bv	stx MVER
	jsr bverd
md_h	lda #$80

; mhl: A = $80: the chosen test's first line's name, and its key, inverse; 0: as they were. MSEL 8: the
; long memory test's words, where the page has them (rows.txt's PICK).
mhl	sta INV
	.ifdef LONGT
	lda MSEL
	cmp #8
	bne mh_t
	lda #BL_ROW		; (mkrows.py, from PICK)
	ldx #BL_COL
	jsr at
	ldy #BL_LEN-1
mh_9	lda (CUR),y
	and #$7F
	ora INV
	sta (CUR),y
	dey
	bpl mh_9
	bmi mh_x		; (always)
mh_t
	.endif
	ldx #256-BDLEN
mh_l	jsr bnext
	lda bd_tab,x
	and #BDF_KEY
	beq mh_l
	lda bd_tab+1,x
	cmp MSEL
	bne mh_l
	jsr bname
mh_x	lda #0
	sta INV
	rts

	.ifdef ROM
IN_BOARD = 1
IN_MENU	= 1
ARB	= AR_UP			; (the arrows in the cartridge's copy in RAM)
	icl '../common/board.asm'
	.endif
