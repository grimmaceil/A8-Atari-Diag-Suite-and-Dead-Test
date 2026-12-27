; The board (docs/DEVELOPMENT.md, "The board"): the one routine that draws every line of the
; suite's screens, from the table, build/board.asm. The includer sets IN_<screen> = 1 for each
; screen it has, and ARB; it has screen.asm, and low RAM has passed.
;   bpage  A = the screen (BS_*): cleared, its title, the machine, TESTING, its lines' names, its
;          keys while at work. Nothing without a display
;   bkeys  A = BK_WORK or BK_DONE: the keys, rows 22 and 23
;   bline  X = the line (BD_*), A = its result (RS_*), a RAM row's bad bits in MTMP: name, text, colour
;   bfault X = the line: line 1 says FAULT and its name
;   bverd  A/Y = the verdict (bv_*), X = a result of its colour (RS_OK, RS_NONE grey, RS_BAD):
;          line 1. CUR is left after it: FAULT's name goes there (puts)
; The colour is only noted, in ROWCOL: PAINT (defs.asm) shows it in every wait. What comes next may
; be a march with no wait in it, so bline and bverd leave the background black: a finished line then
; has no colour until the next wait, and no other line has its colour.
; Use A, X, Y, PTR, CUR, SPTR, DVAL, MTMP, RROW.
	icl '../../build/board.asm'
	.if [RC_WORK<>C_WORK] .or [RC_TEXT<>C_TEXTBG]
	.error "board: rows.txt's WORK and TEXT are not the suite's (hw.asm, defs.asm)"
	.endif
BSCR	= $03C4			; the screen shown (BS_*); after vars.asm's DLANY, away from what PAINT reads (defs.asm)
BSENT	= BSCR+1		; its entry in bs_tab
BSLEN	= 11			; (an entry: its number, five texts)
BK_WORK	= 2			; the keys' places in it, from the title's
BK_DONE	= 6

bpage	ldx DISPOK
	beq bp_x
	sta BSCR
	jsr scr_on		; (no line has a colour)
	ldx #0
bp_f	lda bs_tab,x
	cmp BSCR
	beq bp_t
	txa
	clc
	adc #BSLEN
	tax
	bcc bp_f		; (always)
bp_t	stx BSENT
	lda #0
	jsr btext		; the title
	jsr mname
	.if .def bv_testing	; (the menu alone: no TESTING, its verdict comes at once)
	PRINT 1, 0, bv_testing
	.endif
	lda #BK_WORK
	jsr bkeys
	ldx #256-BDLEN
bp_r	jsr bnext
	beq bp_x
	lda BSCR		; its own lines; the menu every one
	.ifdef IN_MENU
	cmp #BS_MENU
	beq bp_n
	.endif
	cmp bd_tab+1,x
	bne bp_r
bp_n	jsr bname
	jmp bp_r
bp_x	rts

bkeys	clc
	adc BSENT
	tax
	lda #22
	jsr btext
	lda #23
; btext: row A blanked, then bs_tab's text at X (from an entry's title); X to the next.
btext	stx DVAL+1
	jsr brow
	ldx DVAL+1
	lda bs_tab+1,x
	ldy bs_tab+2,x
	inx
	inx
	jmp puts

; brow: row A blank, CUR at its start, RROW it.
brow	sta RROW
	jsr clrrow
	lda RROW
	ldx #0
	jmp at

; bnext: X to the table's next row on this machine, A its line; Z: no more.
bnext	txa
	clc
	adc #BDLEN
	tax
	lda bd_tab,x
	cmp #$FF
	beq bn_x
	ldy MACHINE		; N: a row of the other machine's (BDF_800 bit 7, BDF_XL bit 6)
	bne bn_m
	asl
bn_m	tay
	bmi bnext
	lda bd_tab,x
	and #$1F		; (2 to 21)
bn_x	rts

; bname: row X's name on its line, and on the menu its test's digit. Keeps X.
bname	lda bd_tab,x
	stx DVAL+1
	.ifdef IN_MENU
	and #BDF_KEY
	beq bm_n
	lda BSCR
	cmp #BS_MENU
	bne bm_n
	lda bd_tab,x
	and #$1F
	ldx #39
	jsr at
	ldx DVAL+1
	lda bd_tab+1,x
	ora #$10
	jsr putc
bm_n	lda bd_tab,x
	.endif
	and #$1F
	ldx #0
	jsr at
	ldx DVAL+1
bn_p	lda bd_tab+2,x
	ldy bd_tab+3,x
	jmp puts

bline	sta DVAL
	txa
	jsr brow
	ldx #256-BDLEN
bl_f	jsr bnext
	cmp RROW
	bne bl_f
	jsr bname
	lda bd_tab+4,x		; its results
	sta PTR
	lda bd_tab+5,x
	sta PTR+1
	lda RROW
	ldx #11
	jsr at
	lda DVAL		; the last whose number isn't above it
bl_r	iny			; (at: Y 0)
	iny
	iny
	cmp (PTR),y
	bcs bl_r
	dey
	lda (PTR),y
	sta SPTR+1
	dey
	lda (PTR),y
	sta SPTR
	jmp bl_p

bfault	txa
	pha
	ldx #RS_BAD
	lda #<bv_fault
	ldy #>bv_fault
	jsr bverd
	pla
	sta RROW
	ldx #256-BDLEN
bf_l	jsr bnext
	cmp RROW
	bne bf_l
	beq bn_p		; (always)

bverd	stx DVAL
	sta SPTR
	sty SPTR+1
	lda #1
	jsr brow
bl_p	ldy #0
bl_t	lda (SPTR),y
	iny
	cmp #$FD
	bcs bl_e
	jsr putc
	jmp bl_t
bl_e
	.ifdef IN_MENU		; $FD: the bad part's name, the menu's alone
	bne bl_m
	lda BSCR
	cmp #BS_MENU
	beq bl_t
	bne bl_c
bl_m
	.endif
	lsr			; $FE: a RAM row's bad bits
	bcs bl_c
	ldx #$10
bl_b	lsr MTMP
	bcc bl_n
	lda #0
	jsr putc
	txa
	jsr putc
bl_n	inx
	cpx #$18
	bne bl_b
bl_c	ldy RROW		; the colour, by the number's range
	lda DVAL
	ldx #RC_OK
	cmp #RS_NONE
	bcc bl_o
	ldx #RC_NONE		; (CAN'T TEST's too)
	cmp #RS_BAD
	bcc bl_o
	ldx #RC_BAD
bl_o	txa
	sta ROWCOL,y
	lda #C_TEXTBG
	sta COLPF2
	rts
	.if RC_NONE<>RC_CANT
	.error "board: one grey for NONE and CAN'T TEST"
	.endif
