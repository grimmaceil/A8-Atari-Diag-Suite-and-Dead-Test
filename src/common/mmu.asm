; mm_go: an XL/XE's MMU, the one test, the dead test's row's (deadtest/row.asm's RT_MMU, bank 1 proved) and the RAM
; test's (xr.asm's mmu: every image's): the ROMs' selects (mm_src), and with them good the banks' (mb_src), each a copy
; of its own at XRAT (both don't go in one page). Out: Y and A the line's result (0: good), Z by it. Port B's bits must really switch each ROM out and in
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
; are under the cartridge: MMCART, the cartridge's bank that calls it: off for those two (as undercart), and on
; again, that bank, at the end; with none (a tape, a disk) another cartridge over them (CARTIN) and they are not
; looked at. The includer gives XRAT, MMZ (nine bytes of page zero, the first port B as it is: all outputs, the OS
; in, the others out) and rows.asm's or vars.asm's RS_MMU_*. Port B
; comes back as it was. Uses X. A few ms where a ROM's first page has a byte to tell it by; 35 ms an entry where its place
; is RAM with no such byte in 4K (a machine with no BASIC or no game: all $00 or $FF there).
MMM	= MMZ			; port B as found
MM0	= MMZ+2			; what $00 read back, and
MMP	= MMZ+3			; (2) the page looked at (its low byte 0)
MMI	= MMZ+5			; port B with the ROM in, and
MMO	= MMZ+6			; out
MMR	= MMZ+7			; r
MM1	= MMZ+8			; what $FF read back
mm_go	ldx #mm_len
mm_1	lda mm_src-1,x
	sta XRAT-1,x
	dex
	bne mm_1
	jsr XRAT
	beq mm_4
	cpy #RS_MMU_OSIN	; the OS stays in: right where bit 0 is a bank's (Newell's 4 MB; asked with bit 4 low, for its
	bne mm_2		; 1 Meg by method 3, whose window that opens): then on to the banks (no other ROM is switched there)
	lda #$EF
	ldy #$EE
	jsr pbtwo
	beq mm_4
	ldy #RS_MMU_OSIN
mm_2	tya
	rts
mm_4	ldx #mb_len
mm_3	lda mb_src-1,x
	sta XRAT-1,x
	dex
	bne mm_3
	jmp XRAT
PBT	= MM0
	icl 'pbtwo.asm'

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

; mb_src: Atari's four banks, port B $E3 $E7 $EB $EF: four different ones, none of them main RAM, or no bank at all (a 64K
; machine), else BANK SWITCH: PB2 or PB3 stuck, or the window open with PB4 high (main RAM is then $EF's bank). True of every
; board: PB2 and PB3 choose the bank on each one documented, the always open Newells too (their main RAM is $FF's bank, a
; fifth). One byte each, $7FFF: a mark through each value, main RAM's last, then each read again: another's mark there is
; another's bank. The marks are four bits apart or more, so no stuck data bit makes one of another; dead chips read no mark, or
; not the same byte twice (the empty bus of a 130XE is random: 1 in 16384 a bank): their bank's own line says those. Put back
; in the opposite order, so a byte with two values ends as it was. All four main RAM's: no bank. 0.3 ms, its copy 0.9.
mb_src	ldx #4
mb_1	lda XRAT+mb_pb-mb_src,x
	sta PORTB
	lda XRCELL
	pha
	lda XRAT+mb_mk-mb_src,x
	sta XRCELL
	dex
	bpl mb_1
	inx
	stx MMR			; how many have another's mark
mb_2	stx MMI
	lda XRAT+mb_pb-mb_src,x
	sta PORTB
	lda XRCELL
	cmp XRCELL
	bne mb_4
	ldy #4
mb_3	cmp XRAT+mb_mk-mb_src,y
	beq mb_5
	dey
	bpl mb_3
	bmi mb_4		; (always)
mb_5	cpy MMI
	beq mb_4
	inc MMR
mb_4	inx
	cpx #5
	bne mb_2
	ldx #0
mb_6	lda XRAT+mb_pb-mb_src,x
	sta PORTB
	pla
	sta XRCELL
	inx
	cpx #5
	bne mb_6
	lda MMM
	sta PORTB
	ldy #0
	lda MMR
	beq mb_7
	cmp #4
	beq mb_7
	ldy #RS_MMU_SWITCH
mb_7	tya
	rts
mb_pb	.byte $FF,$EF,$EB,$E7,$E3
mb_mk	.byte $5A,$33,$66,$99,$CC
mb_len	= *-mb_src
	.if [mm_len>255] .or [RS_MMU_OSRAM<>RS_MMU_OSIN+1] .or [RS_MMU_SELFRAM<>RS_MMU_SELFIN+1] .or [RS_MMU_BASRAM<>RS_MMU_BASIN+1]
	.error "mmu.asm: the copy is over a page; rows.txt's AND RAM is the number after its STAYS IN"
	.endif
