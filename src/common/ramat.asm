; ramat: C clear if there is RAM at page A: the size (boot.asm), under an XL/XE's OS and under a
; 130XE's banks (xlram.asm), under the cartridge (undercart.asm's copy in low RAM: no address of its own in it). The dead test's rule for a bank
; (deadtest/ramrow.asm's EMPTY): no RAM is every one of the eight bits read wrong somewhere, here in 16 bytes,
; $A5 and $5A in each. A bus with nothing on it, steady (the same byte for both), a ROM or noise (a real 800:
; a bit right all 32 times, 1 in 2^32) gets every bit wrong; RAM with up to seven bits dead doesn't, and is
; found, tested and BAD. One byte and "4 of its 16 bits wrong or fewer" took the noise for RAM 1 time in 26.
; Every byte is put back: it can be the program's. X, Y used; PTR low 0.
ramat	sta PTR+1
	ldy #0
	sty PTR
	sty CNT			; the bits read wrong
	ldy #15
ra_by	lda (PTR),y
	sta MTMP
	lda #$A5
ra_pt	tax
	sta (PTR),y
	eor (PTR),y
	ora CNT
	sta CNT
	txa
	eor #$FF
	bpl ra_pt		; ($5A)
	lda MTMP
	sta (PTR),y
	dey
	bpl ra_by
	lda CNT
	cmp #$FF
	rts
	.if [ramat>=$2000 .and ramat<$A000] .and [[ramat&$FFF]<$10 .or [ramat&$F000]<>[[*-1]&$F000]]
	.error "ramat is in the 16 bytes it looks at"
	.endif
