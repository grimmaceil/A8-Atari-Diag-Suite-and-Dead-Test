; The ROM phase's read steps (romid/common.asm; the 8 Mbit, no RAM anywhere):
; macros for the read banks that tools/mkrread.py makes from build.py's
; RIDREAD, each bank entered at $A003 only. Registers only: A, X and Y, and
; the chips; S, DDRA, DDRB and PACTL/PBCTL bit 0 keep the RAM test's results
; (never written here). Every step ends in its turn's display bank (RIDTB_<T>)
; with Y = r, the line to show, or in the next unit by XBANK: X its bank,
; RIDB_<unit>, and A its number there, RIDU_<unit> (the ROM-loop task: the
; units, several to a read bank, each a loop a page, RMCRC; a "chain" below
; is a unit's reads, the CRC from $00 set by the unit itself).
;
; A 400/800 ROM turn T (OD8, OE0, OF0; socket R: D8, E0, F0), its banks:
;   R8GO       its first steps (in the go bank, the seven ROM turns' one,
;              picked there by A = the turn's number: mkrread.py's Go;
;              common.asm): p1 (CRC-8, polynomial $07) of the socket in
;              the ROM's own byte order: a floating bus's (RFL_R), with the
;              socket not full (OR $FF and AND $00: never a floating bus's,
;              always a chip's), is NOT THERE (RGCHK); every byte read
;              twice: UNSTABLE if they differ; the OR
;              and the AND of the socket: BAD BIT n (the lowest bit never 1,
;              else the lowest never 0); then on with Y = p1, A = the unit's number
;   the p2 unit (mkrread: a loop a page, RMCRC, polynomial $1D, A the CRC, Y kept), ending in
;   R8KEY1/2   (p1, p2) names candidate k of the socket's list (romid.asm's
;              r8_R_*): line k, PASS or NOT ATARI; on OE0/OF0 a chip of the
;              other socket's list is SWAP; anything else UNKNOWN. OE0/OF0
;              with k an Atari set: on with Y = k, A = the unit's number, to
;   the p1 chain of the other socket, ending in
;   R8WSET     the other socket holds set k's chip: PASS (line k); another
;              Atari set's (its p1 is one of theirs): WRONG SET (set k), a
;              mixed board; anything else (no chip, a bad or unlisted one):
;              line k too, and the other socket's own turn names it.
;
; An XL/XE ROM turn T (XC0, XD8, XE0, XF0, turns 0-3; region R: C0, D8,
; E0, F0 of the one 16K chip), its banks:
;   RXGO       its first steps (in the go bank): R's own reads as R8GO's
;              (RGCHK: NOT THERE,
;              UNSTABLE, BAD BIT n), then p1 of the key region, $C000;
;              on with Y = that p1, A = the unit's number, to
;   the p2 chain of $C000, the turn's own (Y holds a CRC: the bank, not Y,
;              says which turn), ending in
;   RXKEY      (p1, p2) of $C000 names candidate k (romid.asm's rx_C0_*,
;              Atari first): on with Y = turn<<5 | k, A = the unit's number, to the shared
;              chains (XSH, the four turns'); else UNKNOWN
;   XSH        p1 and p2 of $D800, $E000 and $F000, each ending in RXCMP:
;              not candidate k's (rx_<R>_<p>, entry Y), Y bit 7 set (bad);
;              the last, RXEND: the display bank of Y's turn, line k, or
;              UNKNOWN if bit 7 is set: a chip any region of which
;              disagrees is UNKNOWN on every region, never PASS.
;
;
; The machine test (MCH: no turn, RIDGO's way in; common.asm tells why and
; in what order), its banks:
;   the p1 chain of $F000-$F7FF (R0's unit 0: entered with A = 0), ending in
;   RMP1       on with Y = p1, A = the unit's number, to
;   the p2 chain of $F000-$F7FF, ending in
;   RMKEY      (p1, p2) a listed XL/XE image's: the XL/XE's first turn;
;              else on with Y = 1 (a listed 400/800 $F000 chip's lower
;              half) or Y = 0 (no listed chip's) to
;   RMC0       a bank of its own: what $C000-$CFFF reads, and the machine's
;              first turn.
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
; are the using macro's, rg_sh within a branch of the end. First the
; border in the OS's crumb: a ROM turn's first steps start its test (the
; flow-first plan's Task 3; its display bank puts the status back).
.macro RGCHK
	RIDNEED rid_t1
	lda #CRUMB_OS
	sta COLBK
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

; R8GO T, R, address, pages, next: turn T's first steps (R its socket, at
; address, pages long; next: the turn's own first bank, RIDB_<T>_1).
.macro R8GO
	RGCHK :1, :2, :3, :4
	txa			; on to the p2 unit: Y = p1, A = its number there
	tay
	lda #RIDU_:5
	ldx #RIDB_:5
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
	lda #RIDU_:4		; an Atari set: is O's chip the same set's?
	ldx #RIDB_:4
	jmp XBANK
rk_sh	ldx #RIDTB_:1
	jmp XBANK
.endm

; R8WSET T, O, next: the end of the p1 chain of turn T's other socket O (A
; = its p1, Y = k, an Atari set): set k's chip there, line k (PASS). Else A
; is looked up in the Atari sets' p1s (r8_O_1's first entries, as many as
; R8KEY2 counts: X from the last set down to 0, Y still k): another set's
; chip there, a mixed board: WRONG SET (set k). No set's (the socket empty,
; its chip bad, a replacement, unlisted): line k all the same: this chip is
; its set's, and O's own turn names what is in O. (The lookup is by p1
; alone, one CRC-8: a bad chip's or a random bus's p1 is another set's about
; (sets - 1) times in 256, and then this still says WRONG SET.) (next: 0,
; the turn's last bank.)
.macro R8WSET
	RIDNEED r8_:2_1
	cmp r8_:2_1,y
	beq rw_sh		; set k's: PASS
	ldx #RT_:1_SWAP0-RT_:1_WSET0-1	; (the Atari sets: R8KEY2's count)
rw_k	cmp r8_:2_1,x
	beq rw_w		; another set's
	dex
	bpl rw_k
	bmi rw_sh		; (always) no set's: line k
rw_w	tya			; WRONG SET (set k)
	clc
	adc #RT_:1_WSET0
	tay
rw_sh	ldx #RIDTB_:1
	jmp XBANK
.endm

; RXGO T, R, address, pages, key, kpages, next: XL/XE turn T's first steps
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
	tay			; on to the key region's p2 unit: Y = p1, A = its
	lda #RIDU_:7		; number there
	ldx #RIDB_:7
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
rk_go	lda #RIDU_XSH_0		; (the shared units' first)
	ldx #RIDB_XSH_0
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
rc_on	lda #RIDU_:2
	ldx #RIDB_:2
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

; RMP1 next: the end of the machine test's p1 chain (A = p1 of
; $F000-$F7FF): on to its p2 chain with Y = p1, A = 0.
.macro RMP1
	tay
	lda #RIDU_:1
	ldx #RIDB_:1
	jmp XBANK
.endm

; RMKEY next: the end of the machine test's p2 chain (A = p2, Y = p1 of
; $F000-$F7FF), the $F000 chip: the pair a listed XL/XE image's (romid.asm's
; rm_x_*): an XL/XE, on to its first turn's first bank (RID1XL) with Y = 0
; and A = its number (RID1XLT: the go bank's dispatch).
; Else on to next (RMC0) with Y = 1 if it is a listed 400/800 $F000 chip's
; lower half (rm_8_*), Y = 0 if no listed chip's. (No pair is in both
; lists: mkromid.py --check.)
.macro RMKEY
	R8FIND rm_x_1, rm_x_2, RM_X_N, rm_x
	R8FIND rm_8_1, rm_8_2, RM_8_N, rm_l
	ldy #0			; no listed chip's
	jmp rm_c
rm_l	ldy #1			; a listed 400/800 $F000 chip's
rm_c	lda #RIDU_:1		; (RMC0's unit: A its number, not the CRC)
	ldx #RIDB_:1
	jmp XBANK
rm_x	lda #RID1XLT		; an XL/XE
	ldx #RID1XL
	ldy #0
	jmp XBANK
.endm

; RMBITS poly: a CRC-8 step in A alone (no table: X and Y stay free), the
; byte already EORed in: eight shifts, the polynomial in at each bit out.
; The same CRC as the tables' (crc = table[crc EOR byte]: mkromid.py).
.macro RMBITS
	.rept 8
	asl
	bcc *+4			; (bcc 2, eor 2)
	eor #:1
	.endr
.endm

; RMCRC address, pages, poly: A = the CRC-8 (A the CRC so far, X = 0) of
; the region, in the ROM's own byte order; X the byte index, 0 at the end;
; Y kept.
.macro RMCRC
	.rept :2
	eor :1+.r*$100,x
	RMBITS :3
	inx
	bne *-44		; (eor 3, RMBITS 40, inx 1)
	.endr
.endm

; RMBIT mask, no: does the bit of mask (any of its bits) read differently
; twice somewhere in $C000-$CFFF? Every byte is read twice and the two
; EORed; a difference in that bit goes on below (X = 0); none in the whole
; 4K: to no. A and X only: which bit is being asked is which copy of this
; code runs (nine of them, RMC0), so nothing has to be kept; Y stays.
.macro RMBIT
	.rept 16
	lda $C000+.r*$100,x
	eor $C000+.r*$100,x
	and #:1
	beq *+5
	jmp rb_y		; this bit varies
	inx
	bne *-14		; (lda 3, eor 3, and 2, beq 2, jmp 3, inx 1)
	.endr
	jmp :2			; never: not a bus floating in every bit
rb_y	ldx #0
.endm

; RMC0 next: the machine test's last bank (Y = 1: $F000-$F7FF is a listed
; 400/800 $F000 chip's lower half; Y = 0: no listed chip's): the machine by
; $C000-$CFFF, and on to its first turn's first bank (RID1800 or RID1XL)
; with Y = 0 and A = its number (RID1800T or RID1XLT). (next: 0, the
; chain's last bank.) A 400/800 only when
; $C000-$CFFF reads one of these, asked in this order:
;   a. RAM (the byte at $C000 takes a write; it is put back): a 400/800
;      with a 64K upgrade. ROM takes no write, and an XL/XE has its ROM
;      here.
;   b. every byte its address's high byte: a floating bus that holds the
;      last byte put on it, the instruction's own (the simulator's default
;      empty read).
;   c. unsteady in all eight bits: a real 800's floating bus, as Mike's
;      800 reads where nothing answers (the ROM map's BITS VARY 0-7).
;      First any bit (RMBIT $FF): no byte of the 4K reads differently
;      twice: steady data, on to d. Else for each bit in turn (RMBIT,
;      eight more copies), some byte of the 4K must read differently
;      twice in that bit. One bit that never does: unsteady in only some
;      bits, an XL/XE at once, never d: d's CRC-8s read each byte once,
;      and unsteady data would pass for a listed chip's about 6 times in
;      65536.
;   d. with Y = 1 only: p1 and p2 of $C000-$CFFF (by shifts in A, Y
;      holding p1) a listed $E000 chip's (romid.asm's r8_E0_*): that chip
;      in the math socket, which is selected at $C000-$DFFF (of Atari's
;      three only the $E000 chip answers there, with A12 low; Mike's 800).
; Anything else is an XL/XE: steady $FF (an XL/XE reads $FF where nothing
; answers: its bus has pull-ups), steady $00, any other steady data (an
; XL/XE's $C000 is its own chip's), or data unsteady in only some bits (a
; bad chip). So an XL/XE whose 16K chip holds a 400/800 OS at $D800-$FFFF
; (a "translator" ROM: two such in _sysroms) is an XL/XE whatever its
; $C000-$CFFF reads but a to d, and a 400/800 board that reads none of a
; to d is taken for an XL/XE: every wrong guess lands on the XL/XE's
; lines, which can only say UNKNOWN (or a region's own UNSTABLE, BAD BIT)
; for it, never PASS.
; b comes before c so that the simulator's default reads take one pass;
; the CRC-8s of d run only where the $F000 chip says 400/800 and a to c
; say nothing.
.macro RMC0
	lda $C000		; a: RAM at $C000?
	tax
	eor #$FF
	sta $C000
	cmp $C000
	stx $C000
	bne rm_a
	jmp rm_8		; RAM: a 400/800
rm_a	ldx #0			; b: every byte its address's high byte?
	.rept 16
	lda $C000+.r*$100,x
	cmp #$C0+.r
	beq *+5
	jmp rm_v		; no
	inx
	bne *-11		; (lda 3, cmp 2, beq 2, jmp 3, inx 1)
	.endr
	jmp rm_8		; the address: a 400/800
rm_v	ldx #0			; c: unsteady at all? (any bit)
	RMBIT $FF, rm_e		; no: steady data, on to d
	RMBIT $01, rm_x		; yes: in all eight bits? (a bit that never is:
	RMBIT $02, rm_x		; unsteady in only some bits, an XL/XE)
	RMBIT $04, rm_x
	RMBIT $08, rm_x
	RMBIT $10, rm_x
	RMBIT $20, rm_x
	RMBIT $40, rm_x
	RMBIT $80, rm_x
	jmp rm_8		; every bit: a real 800's floating bus
rm_e	cpy #1			; d: the $F000 chip a listed 400/800's?
	beq rm_k
	jmp rm_x		; no: an XL/XE
rm_k	ldx #0			; is this a listed $E000 chip (in the math
	lda #0			; socket)? p1
	RMCRC $C000, 16, $07
	tay
	lda #0
	RMCRC $C000, 16, $1D	; p2 (Y = p1 kept)
	R8FIND r8_E0_1, r8_E0_2, R8_E0_N, rm_8
	jmp rm_x		; no: an XL/XE
rm_8	lda #RID1800T		; a 400/800
	ldx #RID1800
	ldy #0
	jmp XBANK
rm_x	lda #RID1XLT		; an XL/XE
	ldx #RID1XL
	ldy #0
	jmp XBANK
.endm
