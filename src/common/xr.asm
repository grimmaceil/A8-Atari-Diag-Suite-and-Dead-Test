; xr: every extra bank found and tested, one way for every machine (Mike, 2026-12-28: "Short test doesn't test
; bank 4 on 800 with aclon or incognito ... should the extra 64kb be banks 5 to 8? Then a line for third party
; ram expansions"; the RAM test's lines 12, BANKS 5-8, and 13, EXP. RAM: ramrow.asm's xrow).
;
; A bank is switched into $4000-$7FFF by a byte, its value, written to one register: an XL/XE's port B (bit 4 low
; opens the window; bits 2 and 3 a 130XE's four, 1, 5, 6 and 7 a bigger board's), a 400/800's $CFFF (an
; Axlon-type card's, an Incognito's in its 800 map). No size is taken from a list: a value is a REAL BANK when
;   1. it is not main RAM (its cell changes nothing in main RAM's), and
;   2. no value with one more bit set is the same bank (so of the values that pick one bank the highest counts:
;      its unused bits are 1, on an XL/XE BASIC and the self-test out and ANTIC in main RAM).
; "The same bank" is asked with one cell, $7FFF: read through one value, turned over through the other, read
; again, put back at once. The cell is past a screen block's text at $7C00 and outside $5000-$57FF, where a low
; bit 7 brings the self-test in. Rule 1 on an XL/XE asks with the value's bits 3 and 2 made 01: a 256K Rambo's
; $8x group is main RAM's own four blocks, and that one is $4000-$7FFF itself, so the byte turned over there is
; main RAM's $7FFF and never one at $3FFF, $BFFF or $FFFF. An Incognito's $40 and $80 are its $C0 again, 64 banks
; of its 256 values; a real Axlon's unused high bits fold the same way.
; Atari's own four, $E3 $E7 $EB $EF with all four there, are banks 5 to 8 as ever (X4); every other real bank is
; the expansion's (NXB), 16K each.
;
; The code is copied to XRAT, tested low RAM (page 6: never in the window, under the cartridge or under a ROM a
; value brings in), and runs there: the window can hold this program. Interrupts are off (stage 2's). Every
; entry ends with main RAM in again, XRM: port B as found, or 0, on which an Axlon's register always ends. A
; 400/800 with RAM at $CFFF and no card (52K) has that one byte left 0. $D380-$D3FF is never touched.
;   xrset   the copy, the machine's register in it; XRM. C set: no walk (an XL/XE's PIA bad; no RAM at $7FFF)
;   XR_NEXT the next real bank below XRV (0 to start), in XRV and A; Z: none left
;   XR_FILL bank XRV filled: a byte holds its place in its page, its page and its bank, so a bank or a page that
;           answers for another reads wrong. XR_READ the same read back: XRE the bank's bad bits, XRN how many
;           bytes, XRF the first: where, what was written, what it read. About 0.3 s a bank each (15, 16 cycles a byte)
xrset	lda MACHINE
	beq xs_r
	lda PIABAD
	bne xs_n
xs_r	lda RAMTOP
	cmp #$80
	bcc xs_n
	ldx #0
xs_c	lda xr_src,x
	sta XRAT,x
	inx
	bne xs_c
	lda PORTB		; (an XL/XE's: bit 4 high, the window shut)
	ldx MACHINE
	bne xs_m
	lda #$FF		; a 400/800: the register is $CFFF, main RAM its 0
	sta XR_SEL+1
	lda #$CF
	sta XR_SEL+2
	txa
xs_m	sta XRM
	clc
	rts
xs_n	sec
	rts

xr_src	jmp XRAT+xq_next-xr_src	; (XR_NEXT, XR_FILL, XR_READ: vars.asm's, for the image's other parts)
	jmp XRAT+xq_fill-xr_src
	jmp XRAT+xq_read-xr_src
xq_sel	sta PORTB		; (xrset: a 400/800's $CFFF)
	rts
; xr_same: are values A and Y one bank? NE: yes. X, Y used.
xr_same	sta XRS
	sty XRW
	tya
	jsr XR_SEL
	lda XRCELL
	sta XRC
	lda XRS
	jsr XR_SEL
	lda XRCELL
	sta XRT
	eor #$FF
	sta XRCELL
	lda XRW
	jsr XR_SEL
	ldx XRCELL
	lda XRS
	jsr XR_SEL
	lda XRT
	sta XRCELL		; put back before anything else
	jsr XRAT+xr_main-xr_src
	cpx XRC
	rts
xq_next	dec XRV
	beq xn_x		; (0 is no bank: main RAM's value, or with bit 0 low no value of an XL/XE's)
	lda XRV
	ldx MACHINE
	beq xn_g
	and #$11		; an XL/XE: the OS in, the window open
	cmp #$01
	bne xq_next
	lda XRV
	and #$F3		; (rule 1 with the window's own block of a 256K Rambo's main group)
	ora #$04
xn_g	ldy XRM
	jsr XRAT+xr_same-xr_src
	bne xq_next		; main RAM
	lda #$80
	sta XRB
xn_b	lda XRB
	bit XRV
	bne xn_k
	ora XRV
	tay
	lda XRV
	jsr XRAT+xr_same-xr_src
	bne xq_next		; a value above is this bank
xn_k	lsr XRB
	bne xn_b
	lda XRV
xn_x	rts
xq_fill	jsr XRAT+xr_in-xr_src
xf_p	lda PTR+1
	eor XRV
	tax
xf_b	txa
	sta (PTR),y
	inx
	iny
	bne xf_b
	inc PTR+1
	bpl xf_p
xr_main	lda XRM
	jmp XR_SEL
xr_in	lda XRV			; the bank in, PTR at its start, Y 0
	jsr XR_SEL
	ldy #0
	sty PTR
	lda #$40
	sta PTR+1
	rts
xq_read	jsr XRAT+xr_in-xr_src
	sty XRE
	sty XRN
	sty XRN+1
xd_p	lda PTR+1
	eor XRV
	tax
xd_b	txa
	eor (PTR),y
	beq xd_k
	pha
	lda XRN
	ora XRN+1
	bne xd_c
	sty XRF			; the first
	lda PTR+1
	sta XRF+1
	stx XRF+2
	lda (PTR),y
	sta XRF+3
xd_c	inc XRN
	bne xd_o
	inc XRN+1
xd_o	pla
	ora XRE
	sta XRE
xd_k	inx
	iny
	bne xd_b
	inc PTR+1
	bpl xd_p
	bmi xr_main		; (always)
xr_len	= *-xr_src
	.if [xr_len>256] .or [xq_sel-xr_src<>9]
	.error "xr: over its page of low RAM, or its entries moved (vars.asm)"
	.endif

; xcount: the walk: X4, how many of Atari's four are real banks, and NXB, the expansion's. At every start
; (tape1/main.asm: the menu's total needs them when the RAM test is skipped) and before the test (stage 2).
xcount	lda #0
	sta X4
	sta NXB
	sta XRV
	jsr xrset
	bcs xc_x
xc_n	jsr XR_NEXT
	beq xc_x
	jsr xfour
	bne xc_e
	inc X4
	bne xc_n		; (always)
xc_e	inc NXB
	bne xc_n		; (255 at most)
xc_x	rts
; xfour: is XRV one of Atari's four, $E3 $E7 $EB $EF on an XL/XE? Z: yes.
xfour	lda MACHINE
	eor #1
	bne xo_x
	lda XRV
	and #$F3
	cmp #$E3
xo_x	rts
