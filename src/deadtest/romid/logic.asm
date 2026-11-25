; The ROM phase's read steps (romid/common.asm; the 8 Mbit, no RAM anywhere):
; macros for the read banks that tools/mkrread.py makes from build.py's
; RIDREAD, each bank entered at $A003 only. Registers only: A, X and Y, and
; the chips; S, DDRA, DDRB and PACTL/PBCTL bit 0 keep the RAM test's results
; (never written here). Every step ends in its turn's display bank (RIDTB_<T>)
; with Y = r, the line to show, or in the next read bank by XBANK (A kept).
;
; A 400/800 ROM turn T (OD8, OE0, OF0; socket R: D8, E0, F0), its banks:
;   R8GO       its first bank: p1 (CRC-8, polynomial $07) of the socket in
;              the ROM's own byte order: a floating bus's (RFL_R) is NOT
;              THERE; every byte read twice: UNSTABLE if they differ; the OR
;              and the AND of the socket: BAD BIT n (the lowest bit never 1,
;              else the lowest never 0); then on with Y = p1, A = 0
;   the p2 chain  (mkrread: polynomial $1D, A the CRC, Y kept), ending in
;   R8KEY1/2   (p1, p2) names candidate k of the socket's list (romid.asm's
;              r8_R_*): line k, PASS or NOT ATARI; on OE0/OF0 a chip of the
;              other socket's list is SWAP; anything else UNKNOWN. OE0/OF0
;              with k an Atari set: on with Y = k, A = 0 to
;   the p1 chain of the other socket, ending in
;   R8WSET     the other socket holds set k's chip: PASS (line k); else
;              WRONG SET (set k).
; Each macro's last argument is the bank after it (mkrread adds it).

; RIDNEED table: this bank uses romid.asm's table (its label): define its
; guard, RID_NEED_<table>, once, so the bank's icl 'romid.asm' assembles it.
.macro RIDNEED
	.ifndef RID_NEED_:1
	.def RID_NEED_:1 = 1
	.endif
.endm

; R8GO T, R, address, pages, next: turn T's first bank (R its socket, at
; address, pages long).
.macro R8GO
	RIDNEED rid_t1
	lda #0			; the screen off: the display list is in the display
	sta DMACTL		; bank; ANTIC would show this bank's code as one
	ldy #0			; p1 of the socket (Y the byte index; A = 0)
	.rept :4
	eor :3+.r*$100,y
	tax
	lda rid_t1,x
	iny
	bne *-8
	.endr
	cmp #RFL_:2		; a floating bus's: NOT THERE
	bne rg_p1
	ldy #RT_:1_NONE
	jmp rg_sh
rg_p1	tax			; X = p1 from here on
	ldy #0			; every byte twice: UNSTABLE if they differ
	.rept :4
	lda :3+.r*$100,y
	cmp :3+.r*$100,y
	beq *+5
	jmp rg_un
	iny
	bne *-12
	.endr
	lda #0			; the OR: BAD BIT n, n the lowest bit never 1
	ldy #0
	.rept :4
	ora :3+.r*$100,y
	iny
	bne *-4
	.endr
	ldy #RT_:1_BIT0
rg_o	lsr
	bcs rg_o1
	jmp rg_sh
rg_o1	iny
	cpy #RT_:1_BIT0+8
	bne rg_o
	lda #$FF		; the AND: BAD BIT n, n the lowest bit never 0
	ldy #0
	.rept :4
	and :3+.r*$100,y
	iny
	bne *-4
	.endr
	ldy #RT_:1_BIT0
rg_a	lsr
	bcs rg_sh
	iny
	cpy #RT_:1_BIT0+8
	bne rg_a
	txa			; on to the p2 chain: Y = p1, A = 0
	tay
	lda #0
	ldx #:5
	jmp XBANK
rg_un	ldy #RT_:1_UNST
rg_sh	ldx #RIDTB_:1		; line Y
	jmp XBANK
.endm

; R8FIND p1tab, p2tab, n, found: A = p2 and Y = p1 of a socket: on to found
; with X = k if candidate k of the list (romid.asm's p1tab and p2tab, n of
; them) has both; else on, A and Y as they were.
.macro R8FIND
	RIDNEED :1
	RIDNEED :2
	ldx #:3-1
rf_k	cmp :2,x
	bne rf_n
	tya
	cmp :1,x
	bne rf_p
	jmp :4
rf_p	lda :2,x		; (A = p2 again: it matched)
rf_n	dex
	bpl rf_k
.endm

; R8KEY1 T, R, next: the end of turn T's p2 chain (A = p2, Y = p1 of socket
; R), a socket with no other (OD8): line k, else UNKNOWN.
.macro R8KEY1
	R8FIND r8_:2_1, r8_:2_2, R8_:2_N, rk_k
	ldy #RT_:1_UNK
	jmp rk_sh
rk_k	txa			; line k: PASS or NOT ATARI
	tay
rk_sh	ldx #RIDTB_:1
	jmp XBANK
.endm

; R8KEY2 T, R, O, next: the end of turn T's p2 chain (A = p2, Y = p1 of
; socket R; O the other socket, OE0's F0, OF0's E0): line k, an Atari set
; first on to next (the p1 chain of O) with Y = k; SWAP; else UNKNOWN.
.macro R8KEY2
	R8FIND r8_:2_1, r8_:2_2, R8_:2_N, rk_k
	R8FIND r8_:3_1, r8_:3_2, R8_:3_N, rk_s
	ldy #RT_:1_UNK
	jmp rk_sh
rk_s	txa			; the other socket's chip k: SWAP
	clc
	adc #RT_:1_SWAP0
	tay
	jmp rk_sh
rk_k	txa			; line k
	tay
	cpx #RT_:1_SWAP0-RT_:1_WSET0	; (the Atari sets: k below their count)
	bcs rk_sh		; a replacement: NOT ATARI
	lda #0			; an Atari set: is O's chip the same set's?
	ldx #:4
	jmp XBANK
rk_sh	ldx #RIDTB_:1
	jmp XBANK
.endm

; R8WSET T, O, next: the end of the p1 chain of turn T's other socket O (A
; = its p1, Y = k, an Atari set): set k's chip there, line k (PASS); else
; WRONG SET. (next: 0, the turn's last bank.)
.macro R8WSET
	RIDNEED r8_:2_1
	cmp r8_:2_1,y
	beq rw_sh
	tya
	clc
	adc #RT_:1_WSET0
	tay
rw_sh	ldx #RIDTB_:1
	jmp XBANK
.endm
