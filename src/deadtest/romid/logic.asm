; The ROM phase's read steps (romid/common.asm; the 8 Mbit, no RAM anywhere):
; macros for the read banks that tools/mkrread.py makes from build.py's
; RIDREAD, each bank entered at $A003 only. Registers only: A, X and Y, and
; the chips; S, DDRA, DDRB and PACTL/PBCTL bit 0 keep the RAM test's results
; (never written here). Every step ends in its turn's display bank (RIDTB_<T>)
; with Y = r, the line to show, or in the next read bank by XBANK (A kept).
;
; A 400/800 ROM turn T (OD8, OE0, OF0; socket R: D8, E0, F0), its banks:
;   R8GO       its first bank: p1 (CRC-8, polynomial $07) of the socket in
;              the ROM's own byte order: a floating bus's (RFL_R), with the
;              socket not full (OR $FF and AND $00: never a floating bus's,
;              always a chip's), is NOT THERE (RGCHK); every byte read
;              twice: UNSTABLE if they differ; the OR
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
;
; An XL/XE ROM turn T (XC0, XD8, XE0, XF0, turns 0-3; region R: C0, D8,
; E0, F0 of the one 16K chip), its banks:
;   RXGO       its first bank: R's own reads as R8GO's (RGCHK: NOT THERE,
;              UNSTABLE, BAD BIT n), then p1 of the key region, $C000;
;              on with Y = that p1, A = 0, to
;   the p2 chain of $C000, the turn's own (Y holds a CRC: the bank, not Y,
;              says which turn), ending in
;   RXKEY      (p1, p2) of $C000 names candidate k (romid.asm's rx_C0_*,
;              Atari first): on with Y = turn<<5 | k, A = 0, to the shared
;              chains (XSH, the four turns'); else UNKNOWN
;   XSH        p1 and p2 of $D800, $E000 and $F000, each ending in RXCMP:
;              not candidate k's (rx_<R>_<p>, entry Y), Y bit 7 set (bad);
;              the last, RXEND: the display bank of Y's turn, line k, or
;              UNKNOWN if bit 7 is set: a chip any region of which
;              disagrees is UNKNOWN on every region, never PASS.
; Each macro's last argument is the bank after it (mkrread adds it).

; RIDNEED table: this bank uses romid.asm's table (its label): define its
; guard, RID_NEED_<table>, once, so the bank's icl 'romid.asm' assembles it.
.macro RIDNEED
	.ifndef RID_NEED_:1
	.def RID_NEED_:1 = 1
	.endif
.endm

; RGOR address, pages: A = A OR every byte of the region; RGAND: AND.
; (Y the byte index, 0 at the end.)
.macro RGOR
	ldy #0
	.rept :2
	ora :1+.r*$100,y
	iny
	bne *-4			; (ora 3, iny 1)
	.endr
.endm
.macro RGAND
	ldy #0
	.rept :2
	and :1+.r*$100,y
	iny
	bne *-4
	.endr
.endm

; RGCHK T, R, address, pages: region R's own reads (at address, pages
; long; turn T's lines): NOT THERE (p1 a floating bus's, and the region
; not full: a floating bus never has every bit both 0 and 1, a chip's code
; always has), UNSTABLE, BAD BIT n. Falls through with X = p1 of R; a
; result goes on with Y = its line to rg_sh, or to rg_un (UNSTABLE): both
; are the using macro's, rg_sh within a branch of the end.
.macro RGCHK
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
	cmp #RFL_:2		; a floating bus's p1: NOT THERE, unless the region
	beq rg_fl		; is full (OR $FF, AND $00): then a chip whose p1
	jmp rg_p1		; is the floating bus's by chance, on as any chip
rg_fl	lda #0
	RGOR :3, :4
	cmp #$FF
	bne rg_nt
	RGAND :3, :4
	cmp #0
	bne rg_nt
	lda #RFL_:2		; (full: A = its p1 again)
	jmp rg_p1
rg_nt	ldy #RT_:1_NONE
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
	RGOR :3, :4
	ldy #RT_:1_BIT0
rg_o	lsr
	bcs rg_o1
	jmp rg_sh
rg_o1	iny
	cpy #RT_:1_BIT0+8
	bne rg_o
	lda #$FF		; the AND: BAD BIT n, n the lowest bit never 0
	RGAND :3, :4
	ldy #RT_:1_BIT0
rg_a	lsr
	bcs rg_sh
	iny
	cpy #RT_:1_BIT0+8
	bne rg_a
.endm

; R8GO T, R, address, pages, next: turn T's first bank (R its socket, at
; address, pages long).
.macro R8GO
	RGCHK :1, :2, :3, :4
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

; RXGO T, R, address, pages, key, kpages, next: XL/XE turn T's first bank
; (R its region, at address, pages long): RGCHK on R, then p1 of the key
; region (at key, kpages long: $C000, whose CRC-8s name the chip; R's own
; p1 if R is it), and on with Y = that p1, A = 0, to the key region's p2
; chain (RXKEY at its end).
.macro RXGO
	RGCHK :1, :2, :3, :4
	jmp rx_k
rg_un	ldy #RT_:1_UNST
rg_sh	ldx #RIDTB_:1		; line Y
	jmp XBANK
rx_k
	.if :3=:5
	txa			; (R is the key region: its p1 is in X)
	.else
	lda #0			; p1 of the key region (Y the byte index)
	ldy #0
	.rept :6
	eor :5+.r*$100,y
	tax
	lda rid_t1,x
	iny
	bne *-8			; (eor 3, tax 1, lda 3, iny 1)
	.endr
	.endif
	tay			; on to the key region's p2 chain: Y = p1, A = 0
	lda #0
	ldx #:7
	jmp XBANK
.endm

; RXKEY T, K, next: the end of XL/XE turn T's p2 chain of the key region K
; (A = its p2, Y = its p1): candidate k that has both (romid.asm's rx_K_2
; and rx_K_1, entry k; k = 0 to RT_T_UNK-1, the turn's lines before
; UNKNOWN, Atari first): on to the shared chains (RIDFB_XSH) with Y =
; T_T*32 + k, A = 0; no candidate: line UNKNOWN. (next: 0, the turn's last
; bank.)
.macro RXKEY
	RIDNEED rx_:2_1
	RIDNEED rx_:2_2
	.if [T_:1>3] .or [RT_:1_UNK>32]
	.error "RXKEY: Y = turn*32 + k needs turns 0-3 and up to 32 candidates"
	.endif
	.rept RT_:1_UNK
	cmp rx_:2_2+.r		; p2 of candidate .r
	bne *+12		; (cpy 3, bne 2, ldy 2, jmp 3: the next candidate)
	cpy rx_:2_1+.r		; and its p1
	bne *+7			; (ldy 2, jmp 3)
	ldy #T_:1*32+.r
	jmp rk_go
	.endr
	ldy #RT_:1_UNK		; no candidate's: UNKNOWN
	ldx #RIDTB_:1
	jmp XBANK
rk_go	lda #0
	ldx #RIDFB_XSH
	jmp XBANK
.endm

; RXCMP tab, next: the end of a shared chain (A = a region's CRC-8, Y =
; bad<<7 | turn<<5 | k): not candidate k's (tab, romid.asm's rx_<R>_<p>:
; entry y is candidate (y AND $1F)'s), bad: Y bit 7 set; on to next, A = 0.
.macro RXCMP
	RIDNEED :1
	cmp :1,y
	beq rc_on
	tya
	ora #$80
	tay
rc_on	lda #0
	ldx #:2
	jmp XBANK
.endm

; RXEND tab, next: the last shared chain's end: RXCMP's compare, then the
; display bank of Y's turn (bits 5-6) with line k (bits 0-4: PASS or NOT
; ATARI), or UNKNOWN if a region disagreed (bit 7). (next: 0.)
.macro RXEND
	RIDNEED :1
	.if [T_XC0<>0] .or [T_XD8<>1] .or [T_XE0<>2] .or [T_XF0<>3]
	.error "RXEND: the XL/XE turns must be turns 0-3 (build.py's RIDTURNS)"
	.endif
	cmp :1,y
	beq re_t
	tya
	ora #$80
	tay
re_t	tya			; the turn
	and #$60
	beq re_0
	cmp #T_XD8*32
	beq re_1
	cmp #T_XE0*32
	beq re_2
	RXSH XF0
re_0
	RXSH XC0
re_1
	RXSH XD8
re_2
	RXSH XE0
re_k	and #$1F		; line k
	tay
	jmp XBANK
.endm

; RXSH T: (RXEND) turn T's display bank in X; Y bit 7 set: line UNKNOWN,
; else on to re_k with A = Y.
.macro RXSH
	ldx #RIDTB_:1
	tya
	bpl re_k
	ldy #RT_:1_UNK
	jmp XBANK
.endm
