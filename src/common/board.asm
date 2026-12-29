; The board (docs/DEVELOPMENT.md, "The board"): the one routine that draws every line of the
; suite's screens, from the table, build/board.asm. The includer sets IN_<screen> = 1 for each
; screen it has, and ARB; it has screen.asm, and low RAM has passed.
;   bpage  A = the screen (BS_*): cleared, TESTING, its lines' names, its keys while at work.
;          Nothing without a display
;   bkeys  A = BK_WORK or BK_DONE: rows 21 to 23: the screen's name (no title line: at the right edge of row 21, HELD's row on the
;          RAM test, which goes), the keys, and at the right edge of row 22 the machine, or its board's name, with all its RAM
;          (Mike, v0.16.36: "short ram test did not recognize the incognito"): 400/800 48K, 800 INCOGNITO 1072K. The menu has
;          no name, and the machine on row 23. The sizes are the start's (RAMK, X4, NXB), before any screen;
;          the 8K RAM tape's part 3 has none: the name alone
;   bline  X = the row (BD_*: its line, and from bit 5 which of the line's fields), A = its result
;          (RS_*), a RAM row's bad bits in MTMP: name, text, colour. A field's (ZP, STACK and BANK 1
;          share line 2): its own columns alone, the line red with any field bad, green with the
;          last one's result
;   bfault X = the row: line 0 says FAULT and its name (the long one)
;   bverd  A/Y = the verdict (bv_*), X = a result of its colour (RS_OK, RS_NONE grey, RS_BAD):
;          line 0. CUR is left after it: FAULT's name goes there (puts)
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
BFLD	= BSCR+2		; bline's row: bd_tab's field byte (0: a whole line)
BMY	= BSCR+5		; bl_j: the text's place kept ($03C9, after screen.asm's HDT)
BSLEN	= 10			; (an entry: its number, its name's column, four texts)
BK_WORK	= 0			; the keys' places in it
BK_DONE	= 4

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
	.if .def bv_testing	; (the menu alone: no TESTING, its verdict comes at once)
	PRINT 0, 0, bv_testing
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

bkeys	pha
	lda #21
	jsr brow
	lda #22
	jsr brow
	ldx BSENT
	lda bs_tab+1,x
	tax
	lda #21			; (the name, and on from row 21's end into row 22 the keys: one text)
	jsr at
	pla
	clc
	adc BSENT
	tax
	jsr btext
	lda #23
	stx DVAL+1
	jsr brow
	ldx DVAL+1
	jsr btext
	ldx #22
	.ifdef IN_MENU
	lda BSCR
	cmp #BS_MENU
	bne *+3
	inx
	.endif
	jmp bmach
; btext: bs_tab's text at X (from an entry's first), at CUR; X to the next.
btext	lda bs_tab+2,x
	ldy bs_tab+3,x
	inx
	inx
	jmp puts
	.if [.not .def IN_RAM] .or [.not .def ROM]	; (the cartridge's RAM test: in the extra banks' bank, by lib.asm's bmach: no room)
	icl 'machine.asm'
	.endif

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
	ldy DVAL+1
	ldx bd_tab+7,y		; (a field's column; 0)
	jsr at
	ldx DVAL+1
bn_p	lda bd_tab+2,x
	ldy bd_tab+3,x
	jmp puts

bline	sta DVAL
	stx RROW
	ldx #256-BDLEN
bl_f	jsr bnext
	lda bd_tab+6,x
	cmp RROW
	bne bl_f
	and #$1F
	sta RROW		; (the line: the colour's place)
	stx DVAL+1
	lda bd_tab+8,x
	sta BFLD
	and #$7F
	beq bl_w
	lda bd_tab+7,x		; a field: its own columns blank, its name, a blank; CUR at its result
	tax
	lda RROW
	jsr at
	ldx DVAL+1
	lda BFLD
	and #$7F
	tay
	lda #0
bl_k	jsr putc
	dey
	bne bl_k
	jsr bname
	lda #0
	jsr putc
	bne bl_a		; (always: putc ends on its INC of CUR, never 0 in a screen)
bl_w	lda RROW
	jsr brow
	ldx DVAL+1
	jsr bname
	lda RROW
	ldx #11
	jsr at
bl_a	ldx DVAL+1
	ldy #0
	lda bd_tab+4,x		; its results
	sta PTR
	lda bd_tab+5,x
	sta PTR+1
	lda DVAL		; the last whose number isn't above it
bl_r	iny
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
	lda bd_tab+6,x
	cmp RROW
	bne bf_l
	lda bd_tab+8,x		; a field's name is its short one, and the part's own follows it: FAULT:
	bne *+5			; names the part in full
	jmp bn_p
	lda bd_tab+2,x
	sta SPTR
	lda bd_tab+3,x
	sta SPTR+1
	ldy #$FF
bf_s	iny
	lda (SPTR),y
	cmp #$FF
	bne bf_s
	tya
	sec			; (past the $FF)
	adc SPTR
	ldy SPTR+1
	bcc *+3
	iny
	jmp puts

bverd	stx DVAL
	sta SPTR
	sty SPTR+1
	lda #0
	sta BFLD
	jsr brow
bl_p	ldy #0
bl_t	lda (SPTR),y
	iny
	cmp #$F7
	bcc bl_q
	bne bl_6
	ldx #256-5		; $F7: "BAD: ", every fault's text's first five in one byte (103 texts on the menu)
bl_5	lda bt_bad-251,x
	jsr putc
	inx
	bne bl_5
	beq bl_t		; (always)
bt_bad	dta d'BAD: '
bl_6
	.ifdef BMARKS
	cmp #$FC
	bcc bl_j
	.endif
	jmp bl_e
bl_q	jsr putc
	jmp bl_t
	.ifdef BMARKS
; An in-line mark, lines 12 and 13's (rows.txt's {off}, {size}, {bank}, {bits}), then on with the text:
;   $F8  ": OFF IN SET-UP" on an Incognito in its 800 map (XNOFF): no expansion found, its extra RAM is off
;   $F9  the expansion's size, NXB banks of 16K, a Mosaic's 4K (XRU)
;   $FA  its first bad bank's value, two hex digits (XBV)
;   $FB  after BIT: the bad bits in MTMP, " 4" or "S 06"
; (BMARKX: an image with line 13's results, the first three; the 8K RAM tape's part 3 has line 12's alone)
bl_j	sty BMY
	.ifdef BMARKX
	cmp #$FA
	beq bj_h
	bcs bj_b
	lsr
	bcs bj_k
	ldx XNOFF		; (0: no such board; else 1, xr.asm's xrun0)
	beq bj_x
	dex
bj_o	lda bt_off,x
	bmi bj_x		; ($FF)
	jsr putc
	inx
	bne bj_o
bj_k	lda NXB
	sta DVAL
	lda #0
	ldx XRU
bj_m	asl DVAL
	rol
	dex
	bne bj_m
	sta DVAL+1
	jsr putdec
	jmp bj_x
bj_h	lda XBV
	jsr puthex
	jmp bj_x
	.endif
bj_b	lda MTMP
	tax
	dex
	txa
	and MTMP
	beq bj_1
	lda #$33		; S
	jsr putc
bj_1	lda #0
	jsr putc
	ldx #$10
bj_d	lsr MTMP
	bcc bj_n
	txa
	jsr putc
bj_n	inx
	cpx #$18
	bne bj_d
bj_x	ldy BMY
	jmp bl_t
	.endif
bl_e	cmp #$FC		; $FC, n: a field's bad bits, as digits alone, n at most: with more the
	bne bl_d		; last is a +
	lda (SPTR),y
	tay
	ldx #$10
bl_g	lsr MTMP
	bcc bl_h
	dey
	bne bl_i
	lda MTMP		; (the last place, and more bits follow)
	beq bl_i
	lda #0
	sta MTMP
	lda #$0B		; (+)
	dta $24			; (BIT zp: over the txa)
bl_i	txa
	jsr putc
bl_h	inx
	cpx #$18
	bne bl_g
	beq bl_c		; (always)
bl_d
	.ifdef IN_MENU		; $FD: the bad part's name, the menu's alone
	cmp #$FD
	bne bl_m
	lda BSCR
	cmp #BS_MENU
	bne bl_c
	jmp bl_t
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
bl_o	lda BFLD		; a field: red stays, and green comes with the line's last
	beq bl_s
	cpx #RC_BAD
	beq bl_s
	asl
	bcc bl_u
	lda ROWCOL,y
	cmp #RC_BAD
	beq bl_u
bl_s	txa
	sta ROWCOL,y
bl_u
	lda #C_TEXTBG
	sta COLPF2
	rts
	.if RC_NONE<>RC_CANT
	.error "board: one grey for NONE and CAN'T TEST"
	.endif
