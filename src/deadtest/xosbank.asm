; The XL/XE's OS chip's test, the bank after the rows' (XOSBK): row.asm's RT_XOS comes
; here and gets the line's index back (Y; RA_LINE in A). No RAM, no stack, as there.
; A known OS is itself whatever the PIA does; without a match, a bad PIA may have
; switched the ROM out (port B bit 0): not the chip's fault to say.
	icl '../common/hw.asm'
	icl '../../build/signals.asm'	; (CRUMB_*: probe.asm)
	icl '../../build/ridbanks.asm'	; (ROWB, XOSBK's own number)
	icl '../../build/rows.asm'	; (RS_*, ROW_XOS)
	icl 'probe.asm'
	icl 'osmac.asm'
XBANK	= $BFF0
DDRA	= $D300
DDRB	= $D301
	opt h-f+
	org $A000
	jmp *			; $A000: never
	jmp xo_go
	rts			; $A006: the OS's init
xo_go	OSONE XOS,$C000,56,1
	cpy #RS_BAD
	bcs *+5
	jmp xo_x
	P_PIAF xo_x,xo_b,xo_b
xo_b	ldy #RS_CANT
xo_x	lda #1			; (row.asm's RA_LINE)
	ldx #ROWB+ROW_XOS
	jmp XBANK
	.align $100
r_id	:256 dta #
	.if *>$BF00
	.error "xosbank.asm: past $BEFF"
	.endif
