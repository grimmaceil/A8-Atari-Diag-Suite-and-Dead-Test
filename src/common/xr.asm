; xr: every extra bank found, one way for every machine (Mike, 2026-12-28: "the long ram test doeesn't even say how
; much ram it's testing"; the menu's total). No size is taken from a list.
;
; A bank is switched into $4000-$7FFF by a byte, its value, written to one register: an XL/XE's port B (bit 4 low
; opens the window; bits 2 and 3 a 130XE's four, 1, 5, 6 and 7 a bigger board's), a 400/800's $CFFF (an
; Axlon-type card's, an Incognito's in its 800 map). A value is a REAL BANK when
;   1. it is not main RAM (its cell changes nothing in main RAM's), and
;   2. no value with one more bit set is the same bank (so of the values that pick one bank the highest counts:
;      its unused bits are 1, on an XL/XE BASIC and the self-test out and ANTIC in main RAM).
; "The same bank" is asked with one cell, $7FFF: read through one value, turned over through the other, read
; again, put back at once. The cell is past a screen block's text at $7C00 and outside $5000-$57FF, where a low
; bit 7 brings the self-test in. Rule 1 on an XL/XE asks with the value's bits 3 and 2 made 01: a 256K Rambo's
; $8x group is main RAM's own four blocks, and that one is $4000-$7FFF itself, so the byte turned over there is
; main RAM's $7FFF and never one at $3FFF, $BFFF or $FFFF. An Incognito's $40 and $80 are its $C0 again, 64 banks
; of its 256 values; a real Axlon's unused high bits fold the same way.
; Atari's own four, $E3 $E7 $EB $EF, are X4: all four a 130XE's 64K; every other real bank is an expansion's
; (NXB), 16K each.
;
; The code is copied to XRAT, tested low RAM (page 6: never in the window, under the cartridge or under a ROM a
; value brings in), and runs there: the window can hold this program. Interrupts are off (the start's). It ends
; with main RAM in again, XRM: port B as found, or 0, on which an Axlon's register always ends. A 400/800 with
; RAM at $CFFF and no card (52K) has that one byte left 0. $D380-$D3FF is never touched.
;   xcount  the walk: X4 and NXB. None where there is no walk: an XL/XE's PIA bad (no port B), no RAM at $7FFF
;           and, the 32k+ tape on a 400/800, a program that lies in the window (it may be in a bank: $CFFF
;           can't be read, so it can't be put back)
xcount	lda #0
	sta X4
	sta NXB
	sta XRV
	ldx MACHINE
	.ifdef ONE32
	beq xc_x
	.else
	beq xc_r
	.endif
	lda PIABAD
	bne xc_x
xc_r	lda RAMTOP
	cmp #$80
	bcc xc_x
	ldx #xr_len-1
xc_c	lda xr_src,x
	sta XRAT,x
	dex
	bpl xc_c
	lda PORTB		; (an XL/XE's: bit 4 high, the window shut)
	ldx MACHINE
	bne xc_m
	lda #$FF		; a 400/800: the register is $CFFF, main RAM its 0
	sta XRAT+xr_sel-xr_src+1
	lda #$CF
	sta XRAT+xr_sel-xr_src+2
	txa
xc_m	sta XRM
xc_n	jsr XRAT+xr_next-xr_src
	beq xc_x
	ldx MACHINE		; one of Atari's four, $E3 $E7 $EB $EF on an XL/XE?
	beq xc_e
	and #$F3
	cmp #$E3
	bne xc_e
	inc X4
	bne xc_n		; (always)
xc_e	inc NXB
	bne xc_n		; (255 at most)
xc_x	rts

xr_src
xr_sel	sta PORTB		; (xcount: a 400/800's $CFFF)
	rts
; xr_same: are values A and Y one bank? NE: yes. Main RAM is in again after it. X, Y used.
xr_same	sta XRS
	sty XRW
	tya
	jsr XRAT
	lda XRCELL
	sta XRC
	lda XRS
	jsr XRAT
	lda XRCELL
	sta XRT
	eor #$FF
	sta XRCELL
	lda XRW
	jsr XRAT
	ldx XRCELL
	lda XRS
	jsr XRAT
	lda XRT
	sta XRCELL		; put back before anything else
	lda XRM
	jsr XRAT
	cpx XRC
	rts
; xr_next: the next real bank below XRV, in XRV and A; Z: none left.
xr_next	dec XRV
	beq xn_x		; (0 is no bank: main RAM's value, or with bit 0 low no value of an XL/XE's)
	lda XRV
	ldx MACHINE
	beq xn_g
	and #$11		; an XL/XE: the OS in, the window open
	cmp #$01
	bne xr_next
	lda XRV
	and #$F3		; (rule 1 with the window's own block of a 256K Rambo's main group)
	ora #$04
xn_g	ldy XRM
	jsr XRAT+xr_same-xr_src
	bne xr_next		; main RAM
	lda #$80
	sta XRB
xn_b	lda XRB
	bit XRV
	bne xn_k
	ora XRV
	tay
	lda XRV
	jsr XRAT+xr_same-xr_src
	bne xr_next		; a value above is this bank
xn_k	lsr XRB
	bne xn_b
	lda XRV
xn_x	rts
xr_len	= *-xr_src
	.if xr_len>128
	.error "xr: its copy's loop counts down from under 128"
	.endif
