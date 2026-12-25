; The RAM test's detail, lines 16 to 18 (tape1/ramrow.asm runs into it): bank X's first error, their count
; and what the bad bits say. Which bits: on the bank's own line.
	stx CURBANK
	PRINT 16, 0, s_first
	ldx CURBANK		; (puts and puthex keep X)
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
	lda MBAD,x
	beq fd_ad		; (the march found none)
	lda BADMASK,x
	jsr popcnt
	dex
	beq fd_1
	cpx #7
	beq fd_8
	lda #<s_hsev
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

s_first	dta d'FIRST $',$FF
s_w	dta d'  WROTE $',$FF
s_r	dta d'  READ $',$FF
s_errs	dta d'ERRORS ',$FF
s_haddr	dta d'ADDRESS TEST ONLY: ADDR LINE/MIRROR',$FF
s_hall	dta d'ALL BITS: BOARD, SLOT OR DECODER',$FF
s_hone	dta d'ONE BIT: ONE RAM CHIP',$FF
s_hsev	dta d'SEVERAL BITS: CHIPS OR DATA BUS',$FF
