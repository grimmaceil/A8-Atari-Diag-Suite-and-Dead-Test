; The RAM test's detail, lines 16 to 18 (tape1/ramrow.asm runs into it): entry X's first error, their count
; and what the bad bits of the line (RBANK) say. A 130XE's extra bank is named here (40 columns): the
; line has BANK 4 for all of them.
	stx CURBANK
	lda #16
	ldx #0
	jsr at
	ldx CURBANK		; (puts, putc and puthex keep X)
	cpx #5
	bcc fd_f
	cpx #LDRIDX
	bcs fd_f
	lda #<s_xb
	ldy #>s_xb
	jsr puts
	txa
	ora #$10
	jsr putc
	lda #16
	ldx #8
	jsr at
	ldx CURBANK
fd_f	lda #<s_first
	ldy #>s_first
	jsr puts
	lda EADRHI,x
	jsr puthex
	lda EADRLO,x
	jsr puthex
	lda #<s_w
	ldy #>s_w
	jsr puts
	lda EWROTE,x
	jsr puthex
	lda #<s_r
	ldy #>s_r
	jsr puts
	lda EREAD,x
	jsr puthex
	PRINT 17, 0, s_errs
	ldx CURBANK
	lda ECNTLO,x
	sta DVAL
	lda ECNTHI,x
	sta DVAL+1
	jsr putdec
	lda #18
	ldx #0
	jsr at
	ldx CURBANK
	ldy MBAD,x		; an address line: the march found nothing, or all eight bits
	beq fd_ad		; (each cell written twice) and the address test fewer: the
	iny			; line's own bit of the address
	bne fd_lp
	ldy AIABAD,x
	beq fd_lp
	iny
	bne fd_ad
fd_lp	inx			; another bank on this line bad too: not one chip (BANK 1's
	cpx #LDRIDX		; second entry, the loader area, is the same bank)
	bcs fd_mk
	lda rr_row-1,x
	cmp RBANK
	bne fd_lp
	lda BADMASK,x
	beq fd_lp
	bne fd_sv		; (always)
fd_mk	ldx RBANK
	lda DTMASK-1,x
	jsr popcnt
	dex
	beq fd_1
	cpx #7
	beq fd_8
fd_sv	lda #<s_hsev
	ldy #>s_hsev
	bne fd_p		; (always)
fd_ad	lda #<s_haddr
	ldy #>s_haddr
	bne fd_p
fd_1	lda #<s_hone
	ldy #>s_hone
	bne fd_p
fd_8	lda #<s_hall
	ldy #>s_hall
fd_p	jmp puts

s_xb	dta d'BANK ',$FF
s_first	dta d'FIRST $',$FF
s_w	dta d'  WROTE $',$FF
s_r	dta d'  READ $',$FF
s_errs	dta d'ERRORS ',$FF
s_haddr	dta d'ADDRESS TEST: ADDRESS LINE OR MIRROR',$FF
s_hall	dta d'ALL BITS: BOARD, SLOT OR DECODER',$FF
s_hone	dta d'ONE BIT: ONE RAM CHIP',$FF
s_hsev	dta d'SEVERAL BITS: CHIPS OR DATA BUS',$FF
