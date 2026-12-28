; mm_src: an XL/XE's MMU, the ROMs' selects: the one test, the dead test's row's (deadtest/row.asm's RT_MMU, bank 1
; proved) and the RAM test's (xr.asm's mmu: every image's). Port B's bits must really switch each ROM out and in
; with RAM beneath, no two at once: the OS (bit 0; a byte of $C000-$C0FF and one of $E000-$E0FF, a 1200XL's two
; chips), the self-test (bit 7 low, $5000), BASIC (bit 1 low, $A000) and an XEGS's game (bit 6 low, $A000). With
; the ROM in, a byte r of the page, or of the fifteen after it, that is no $00 or $FF and not the page's high byte
; (an empty bus reads that, in and out); with it out, $00 written and read, $FF written and read, the byte put back:
;   $00 and $FF            RAM beneath, and the ROM went: good (a page that is RAM both ways too: no such ROM)
;   r both times           the ROM did not go: STAYS IN
;   $00, then r            ROM and RAM answer at once, a low wins: AND RAM
;   anything else          no RAM beneath (a 16K 600XL): good, BANK 4 says NONE
; A ROM that never comes in is its own line's to say. The first fault found is the line's.
; It runs as a copy in low RAM, mm_len bytes at XRAT, called there (JSR: the stack too), since BASIC and the game
; are under the cartridge: MMCART, the cartridge's bank that runs it: off for those two (as undercart), and on
; again, that bank, at the end; with none (a tape, a disk) another cartridge over them (CARTIN) and they are not
; looked at. The includer gives XRAT, MMZ (nine bytes of page zero, the first port B as it is: all outputs, the OS
; in, the others out) and rows.asm's or vars.asm's RS_MMU_*. Out: Y and A the line's result (0: good), Z by it;
; port B as it was. Uses X. A few ms where a ROM's first page has a byte to tell it by; 35 ms an entry where its place
; is RAM with no such byte in 4K (a machine with no BASIC or no game: all $00 or $FF there).
MMM	= MMZ			; port B as found
MM0	= MMZ+2			; what $00 read back, and
MMP	= MMZ+3			; (2) the page looked at (its low byte 0)
MMI	= MMZ+5			; port B with the ROM in, and
MMO	= MMZ+6			; out
MMR	= MMZ+7			; r
MM1	= MMZ+8			; what $FF read back
mm_src	ldx #mm_n-1
mm_l	lda MMM			; port B with the entry's bit low, and high
	ora XRAT+mm_bit-mm_src,x
	sta MMI
	eor XRAT+mm_bit-mm_src,x
	sta MMO
	lda XRAT+mm_pg-mm_src,x
	cmp #$C0
	bcs mm_d		; (the OS's: in is the bit high. The others, in low: the two turned round)
	ldy MMI
	lda MMO
	sta MMI
	sty MMO
	lda XRAT+mm_pg-mm_src,x
	cmp #$A0
	bne mm_d
	.ifdef MMCART
	sta $D580		; under the cartridge: off (CARTOFF)
	.else
	ldy CARTIN		; another's over it: no telling
	bne mm_k
	.endif
mm_d	sta MMP+1
	ldy #0
	sty MMP
	lda MMI
	sta PORTB
mm_f	lda (MMP),y		; r
	beq mm_fn
	cmp #$FF
	beq mm_fn
	cmp MMP+1		; the page's high byte: an empty bus reads it (the last byte on it, (MMP),y's fetch of MMP+1:
	bne mm_g		; a 16K 600XL's $A000 with no game), in and out alike: no ROM's, or it is STAYS IN
mm_fn	iny
	bne mm_f
	.ifdef MMLOOK		; (the dead test's: a look at the keys a page, 2 ms: 4K of RAM with no such byte is 35 ms)
	NOTEK 1
	.endif
	inc MMP+1		; the next page, of sixteen (an XEGS's game starts with 2K of zeros)
	lda MMP+1
	and #$0F
	bne mm_f
	beq mm_k		; (always: nothing to tell a ROM by)
mm_g	sta MMR
	lda MMO
	sta PORTB
	lda (MMP),y
	pha
	lda #0
	sta (MMP),y
	lda (MMP),y
	sta MM0
	lda #$FF
	sta (MMP),y
	lda (MMP),y
	sta MM1
	pla
	sta (MMP),y
	lda MM1
	cmp MMR
	bne mm_k
	lda MM0
	beq mm_a		; $00, r: both at once
	cmp MMR
	bne mm_k
	clc			; r, r: it stays in
	.byte $24		; (bit zp: over the sec)
mm_a	sec
	lda XRAT+mm_res-mm_src,x
	adc #0
	tay
	bne mm_x		; (always)
mm_k	dex
	bmi *+5
	jmp XRAT+mm_l-mm_src
	ldy #0
mm_x	lda MMM
	sta PORTB
	.ifdef MMCART
	sta $D500+MMCART	; (the cartridge on again, this bank)
	.endif
	tya
	rts
mm_bit	.byte $40,$02,$80,$01,$01	; (from the last: the OS first)
mm_pg	.byte $A0,$A0,$50,$E0,$C0
mm_res	.byte RS_MMU_BASIN,RS_MMU_BASIN,RS_MMU_SELFIN,RS_MMU_OSIN,RS_MMU_OSIN
mm_n	= 5
mm_len	= *-mm_src
	.if [mm_len>255] .or [RS_MMU_OSRAM<>RS_MMU_OSIN+1] .or [RS_MMU_SELFRAM<>RS_MMU_SELFIN+1] .or [RS_MMU_BASRAM<>RS_MMU_BASIN+1]
	.error "mmu.asm: the copy is over a page; rows.txt's AND RAM is the number after its STAYS IN"
	.endif
