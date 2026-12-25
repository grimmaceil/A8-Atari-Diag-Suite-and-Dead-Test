; The OS chips' tests, macros alone: row.asm's rows include them, and xosbank.asm.
; NOTEK (store.asm) is in every one that is long: a look at the keys, 40 ms apart at most.
; r_id[n] = n (a compare or an AND with Y or X); os_x takes the result in Y.
; OSREAD row, address, pages, halves: an OS chip, by reads alone: A = its sum and Y =
; its CRC-8 when it is a steady chip whose every bit has been 0 and 1; else to os_x
; with Y the result, in this order:
;   - every byte read twice, 4 cycles apart, Y the bits that ever differ (ORA r_id,y
;     is an OR with Y). Some: UNSTABLE; but NOT THERE when it is all eight and 8 or
;     more of the first 16 pairs differ: a 400/800's floating bus (Mike's 800 reads so),
;     where a chip that answers is wrong now and then (RT_PIA's rule).
;   - the CRC-8 (polynomial $07, os_t1) into S; the AND of all bytes. $FF: nothing
;     answers (an XL/XE's bus has pull-ups); a bus that holds the address's high byte
;     (its CRC-8, and its high bits never 0): NOT THERE.
;   - the AND not 0, or the OR not $FF: the lowest bit that never changes: BIT n.
; halves 1: an XL/XE's chip, 56 pages in one, $D000-$D7FF left out (the self-test isn't
; there, the chips are); its 8K halves' ANDs and ORs are taken each by itself (X
; $C000's, Y $E000's), and one alone not there or with such a bit is named: a 1200XL has a
; chip for each (ruling OP-15). S holds the CRC-8, then OSSAME's k: no stack here.
.macro OSREAD
	ldx #0
	ldy #0
	.rept :3
	.if [.r&7]=0
	NOTEK
	.endif
	lda :2+.r*$100+[.r>15]*$800,x
	eor :2+.r*$100+[.r>15]*$800,x
	ora r_id,y
	tay
	inx
	bne *-11
	.endr
	tya
	beq os_1
	cmp #$FF
	bne os_u
	ldx #15
	ldy #0
os_p	lda :2,x
	eor :2,x
	beq *+3
	iny
	dex
	bpl os_p
	cpy #8
	ldy #RS_:1_GONE
	bcs *+4
os_u	ldy #RS_:1_UNSTABLE
	jmp os_x
os_1	OSCRC :2,:3
	tax
	txs
	.if :4
	OSBITS and,$FF,$C000,24
	tax
	OSBITS and,$FF,$E000,32
	tay
	and r_id,x
	.else
	OSBITS and,$FF,:2,:3
	cmp #0
	.endif
	beq os_2
	cmp #$FF
	beq os_g
	tsx
	cpx #OSFL_:1
	bne os_b
os_g	ldy #RS_:1_GONE
	jmp os_x
os_b	ldy #RS_:1_BIT0-1	; (A's lowest bit that is 1)
os_n	iny
	lsr
	bcc *-2
	jmp os_x
	.if :4
os_c	ldy #RS_:1_CBIT0-1	; one half's: $FF not there, else its bit
	bne *+4
os_e	ldy #RS_:1_EBIT0-1
	cmp #$FF
	bne os_n
	tya
	clc
	adc #RS_:1_CGONE-RS_:1_CBIT0+1
	tay
	jmp os_x
os_2	txa
	bne os_c
	tya
	bne os_e
	OSBITS ora,0,$C000,24	; (Y 0)
	eor #$FF
	tax
	OSBITS ora,0,$E000,32
	eor #$FF
	tay
	and r_id,x
	beq *+5
	jmp os_b
	txa
	bne os_d
	tya
	beq os_3
	ldy #RS_:1_EBIT0-1
	jmp os_n
os_d	ldy #RS_:1_CBIT0-1
	jmp os_n
	.else
os_2	OSBITS ora,0,:2,:3
	eor #$FF
	bne os_b
	.endif
os_3	tsx
	txa
	tay
	OSSUM :2,:3
.endm

; OSBITS and or ora, A's start, address, pages: A = that of every byte. Y 0, before and
; after; X kept.
.macro OSBITS
	NOTEK
	lda #:2
ob_1	.rept :4
	:1 :3+.r*$100+[:3=$C000]*[.r>15]*$800,y
	.endr
	iny
	beq *+5
	jmp ob_1
.endm

; OSCRC address, pages: A = the bytes' CRC-8 (polynomial $07, os_t1). Y 0.
.macro OSCRC
	lda #0
	tay
	.rept :2
	.if [.r&7]=0
	tax
	NOTEK
	txa
	.endif
	eor :1+.r*$100+[.r>15]*$800,y
	tax
	lda os_t1,x
	iny
	bne *-8
	.endr
.endm

; OSSUM address, pages: A = a second signature that needs only A: byte x of every
; page, an even page's added, an odd one's EORed (mkromid.py's ossum). Y kept, X 0; a
; look at the keys a turn, X in S.
.macro OSSUM
	lda #0
	tax
	clc
su_1	.rept :2
	.if .r&1
	eor :1+.r*$100+[.r>15]*$800,x
	.else
	adc :1+.r*$100+[.r>15]*$800,x
	.endif
	.endr
	inx			; (this and the look keep the carry)
	beq su_2
	txs
	tax
	NOTEK
	txa
	tsx
	jmp su_1
su_2	adc #0
.endm

; OSSAME row, address, pages, not: X = k, the row's known chip whose CRC-8 and sum these
; are: on with X = k if a third signature is its too, else to not. (Two are 16 bits over
; up to 14K, and the sum is weak where the CRC-8 is: a REV 3 with a data bit low where
; A10 is 1 read as a REV 11.) The same CRC-8 in the sum's order, byte y of every page;
; mkromid.py --check has the faults it is held to. 0.02 s for 2K, 0.11 s for 14K.
.macro OSSAME
	txs
	lda #0
	tay
co_1	tax
	NOTEK
	txa
	.rept :3
	eor :2+.r*$100+[.r>15]*$800,y
	tax
	lda os_t1,x
	.endr
	iny
	beq *+5
	jmp co_1
	tsx
	cmp os_:1_3,x
	beq *+5
	jmp :4
.endm

; OSFIND row, found: A = a chip's sum, Y = its CRC-8: to found with X = k if it is
; the row's known chip k; else on, A and Y as they were.
.macro OSFIND
	ldx #OSN_:1-1
of_1	cmp os_:1_2,x
	bne of_2
	tya
	cmp os_:1_1,x
	beq :2
	lda os_:1_2,x
of_2	dex
	bpl of_1
.endm

; OSONE row, address, pages, halves: an OS chip that has no other to be mixed up
; with: its name, or UNKNOWN.
.macro OSONE
	OSREAD :1,:2,:3,:4
	OSFIND :1,oo_k
oo_u	ldy #RS_:1_UNKNOWN
	jmp os_x
oo_k	OSSAME :1,:2,:3,oo_u
	txa
	tay
os_x	jmp os_z
	icl 'ostab.asm'
	icl 'crc8tab.asm'
os_z
.endm
