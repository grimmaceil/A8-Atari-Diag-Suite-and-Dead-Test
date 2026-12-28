; The RAM rows' test (docs/superpowers/plans/2026-12-24-one-page.md, Task 4): ZERO
; PAGE, STACK, BANK 1, BANK 2 and BANK 3, with no RAM, no stack and nothing in the
; PIA. One bank, assembled once for each store the results can be in (STORE 0, 1, 2:
; bank 1, 2, 3), which the test then neither writes nor reads; for none (3, no bank
; good); and to find one (4). RAMBK + STORE (build.py). A store is 2K from $0400, $4000
; or $8000: clear of $5000, which the SELF-TEST row writes.
;
; The patterns are stage B's (stageb.asm), as they were right on real machines: byte x
; of page p gets x EOR p, every page in rising order; then x EOR p EOR $FF, falling.
; Every bit is seen 0 and 1; a byte's own address catches faults inside a page, the
; page's number pages that answer for each other; and the row's pages are read only
; after everything but the store was written, so in one pass or the other the wrong
; one of such a pair was written last. Each read comes at least as long after its write
; as stage B's (PACE), so a bit that fades shows too.
;
; Entered at $A003, Y the row (4 times its place among the RAM rows: RQ_*); left to the
; bank that has the row's line, A RA_LINE and Y the line's index (row.asm).
;   S   the bad bits so far
;   Y   the row while the pages are written; the byte while they are read
;   V   set: nothing answers in the upper half, $2000-$3FFF or $6000-$7FFF (BANK 1, 2 leave
;       it out: an 8K, a 24K machine?); in bank 2's and 3's judges, bank 3
;   C   in bank 2's and 3's judges, clear: bank 2's lower half is good RAM, the upper empty
;   A, X free: the value; the byte, and S on its way through A
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'
	icl '../../build/rows.asm'	; (ROW_*, RP_*, RX_*)
	icl 'probe.asm'
	icl 'store.asm'
XBANK	= $BFF0
DDRA	= $D300
DDRB	= $D301
RA_LINE	= 1			; (row.asm's)
RQ_ZP	= 0
RQ_STACK = 4
RQ_B1	= 8
RQ_B2	= 12
RQ_B3	= 16
PACE	= 1350			; cycles a byte's turn through a row's pages takes at
				; least: stage B's 96 pages of 13, ANTIC's share with them
FIND	= [STORE=4]
	.if STORE=0
SP	= $04			; the store's first page, of eight
	.elseif STORE<3
SP	= $40*STORE
	.else
SP	= $F0			; (none)
	.endif

; RLOOK: a look at the keys, LK cycles of a turn: in store 1 (NOTEK); while there is none yet
; (NOTED); none with bank 1 bad, where it would write into the bank under test.
	.if STORE=0
LK	= 22
	.elseif FIND
LK	= 18
	.else
LK	= 0
	.endif
.macro RLOOK
	.if STORE=0
	NOTEK 1
	.elseif FIND
	NOTED
	.endif
.endm

; AXBANK0 next: 0 to $CFFF right after page $0F, on every turn, then A the next page's byte.
; An Axlon-type RAM card (an 800's; the MiSTer core's 4MB) puts one of its banks at
; $4000-$7FFF by a byte written to $CFC0-$CFFF, and Axlon's own $0FC0-$0FFF too (A14, A15
; not decoded): page $0F's 64 bytes then switched the bank between a turn's writes, and
; BANK 2 of a good card read BAD: NO RAM. Before the turn's first write from $4000 up,
; so all of BANK 2's bytes are in bank 0, whatever bank the card woke in.
; It hides no fault: a decoder that lands $CFFF on RAM the row tests ($0FFF, $4FFF, $8FFF)
; leaves a 0 there that one of the two passes finds. Elsewhere: a stock 400/800 has nothing
; there; a 52K one RAM that no row tests (page $CF never can be, for this); an XL/XE its OS
; ROM; an Incognito or Ultimate 1MB in XL/XE mode its flash, where a lone 0 is no command
; (those start $AA at $555). An OS in battery RAM with its write switch on loses that byte.
; 8 cycles a turn; X (the byte), S and V kept.
.macro AXBANK0
	lda #0
	sta $CFFF
	txa
	eor #:1
.endm

; WROTE pass: every page is written: on to the row's own reading, 8 ms later: stage B's
; writes had ANTIC's share with them (1,100 cycles a frame), these don't. (V kept.)
.macro WROTE
	lda #$80		; (X 0)
wr_1	nop
	dex
	bne wr_1
	lsr
	bne wr_1
	.if FIND=0
	cpy #RQ_ZP
	bne *+5
	jmp c:1_zp
	cpy #RQ_STACK
	bne *+5
	jmp c:1_st
	.endif
	cpy #RQ_B1
	bne *+5
	jmp c:1_b1
	cpy #RQ_B2
	bne *+5
	jmp c:1_b2
	jmp c:1_b3
.endm

; READ from, to, invert: byte Y of pages from to to-1: its wrong bits into S, by way
; of r_id, as there is no RAM to OR with.
.macro READ
	.rept :2-:1
	.if [[:1+.r]<SP] .or [[:1+.r]>=SP+8]
	tya
	eor #[:1+.r]^:3
	eor.w $100*[:1+.r],y
	beq *+8
	tsx
	ora r_id,x
	tax
	txs
	.endif
	.endr
.endm

; READS from, to, invert, row, next, pace: a row's reading, paced (what is left of pace
; beside its pages' 11 cycles each and the look), then on to next with Y the row.
.macro READS
	ldy #0
re_1	RLOOK
	ldx #[:6-LK-11*[:2-:1]]/7
	nop
	dex
	bne *-2
	.if [:2-:1]=$40
	READ :1,[:1+$20],:3
	bvc *+10
	ldx #11*$20/5		; (left out: as long as reading it)
	dex
	bne *-1
	jmp re_2
	READ [:1+$20],:2,:3
re_2
	.else
	READ :1,:2,:3
	.endif
	iny
	beq *+5
	jmp re_1
	ldy #:4
	jmp :5
.endm

; EMPTY page, to: to, if no RAM answers there, by stage B's rule for a bank: all eight bits
; went wrong. The page is read against pass 1's bytes, 256 of them, each bit 128 times 0
; and 128 times 1: a bus with nothing on it, steady or with any bits noisy, gets every
; bit wrong; RAM with an unsteady or a dead bit has seven right. Never a page in a
; store. Uses A, X, Y and S (C and V kept); Z clear when it goes on.
.macro EMPTY
	ldx #0
	txs
	ldy #0
em_1	READ :1,:1+1,$FF
	iny
	bne em_1
	tsx
	inx
	beq :2
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never
	jmp rr_go
	rts			; $A006: the OS's init
rr_v	dta $40			; (BIT: V from bit 6)

	.if FIND
rr_go	tax			; A 0: RFIND; 1: a row (row.asm's RT_RAM), to the bank for the store there is
	beq rr_f0
	FINDST rr_s0,rr_s1,rr_s2
	ldx #RAMBK+3
	bne rr_sx
rr_s0	ldx #RAMBK
	bne rr_sx
rr_s1	ldx #RAMBK+1
	bne rr_sx
rr_s2	ldx #RAMBK+2
rr_sx	jmp XBANK
st_m	dta $A9,$3C,$E6,$51	; (store.asm's mark)
rr_f0
	.else
rr_go
	.endif
	ldx #0
	txs
	clv
rr_1	RLOOK
	txa			; pass 0: x EOR p, rising
	.rept $A0
	.if [.r<SP] .or [.r>=SP+8]
	sta.w $100*.r,x
	.endif
	.if .r=$0F
	AXBANK0 $10
	.else
	eor #[.r^[.r+1]]
	.endif
	.endr
	inx
	beq *+5
	jmp rr_1
	WROTE 0
rr_2	ldx #0			; pass 1: x EOR p EOR $FF, falling
rr_3	RLOOK
	txa
	eor #$60		; ($9F EOR $FF)
	.rept $A0
	.if [[$9F-.r]<SP] .or [[$9F-.r]>=SP+8]
	sta.w $100*[$9F-.r],x
	.endif
	.if .r=$90		; (page $0F)
	AXBANK0 $F1		; ($0E EOR $FF)
	.else
	eor #[[$9F-.r]^[$9E-.r]]&$FF
	.endif
	.endr
	inx
	beq *+5
	jmp rr_3
	WROTE 1
	.if FIND=0
c0_zp	READS 0,1,0,RQ_ZP,rr_2,PACE
c1_zp	READS 0,1,$FF,RQ_ZP,n1_zp,PACE
c0_st	READS 1,2,0,RQ_STACK,rr_2,PACE
c1_st	READS 1,2,$FF,RQ_STACK,n1_zp,PACE
	.endif
; BANK 1's upper half by itself first: all eight bits wrong, nothing is there (stage B's
; rule: an 8K machine, or a hole), and it is left out from here on. The lower half needs no
; pace: it is read that much later.
c0_b1	READS $20,$40,0,RQ_B1,c0_b1u,PACE
c0_b1u	tsx
	inx
	bne c0_b1l
	txs			; (X 0)
	bit rr_v
c0_b1l	READS 0,$20,0,RQ_B1,rr_2,LK+11*$20+7
c1_b1	READS 0,$40,$FF,RQ_B1,n1_b1,PACE
	.if FIND
c0_b2	READS $40,$80,0,RQ_B2,rr_2,PACE	; (half a bank 2 is no store)
	.else
c0_b2	READS $60,$80,0,RQ_B2,c0_b2u,PACE	; BANK 2 the same way
c0_b2u	tsx
	inx
	bne c0_b2l
	txs			; (X 0)
	bit rr_v
c0_b2l	READS $40,$60,0,RQ_B2,rr_2,LK+11*$20+7
	.endif
c1_b2	READS $40,$80,$FF,RQ_B2,n1_b2,PACE
c0_b3	READS $80,$A0,0,RQ_B3,rr_2,PACE
c1_b3	READS $80,$A0,$FF,RQ_B3,n1_b3,PACE

; The judges: S the row's bad bits. BANK 1 good with nothing at $2000-$3FFF: an 8K
; machine if banks 2 and 3 are empty too; RAM above a hole is a fault, NO RAM.
n1_b1	bvc n1_zp
	tsx
	bne n1_zp
	EMPTY $7F,rj_1
	bne rj_h1		; (always)
rj_1	EMPTY $9F,rj_8
rj_h1	ldy #RQ_B1
	lda #$FF
	jmp rr_f
rj_8	ldy #RQ_B1
	lda #RX_B1_8K
	jmp rr_x
	.if FIND
n1_b2
n1_b3
	.endif
n1_zp	tsx
	txa

; A = the mask, Y the row: the bank that has its line, and its index there (RP_1-3: a
; RAM row's 256 lines are in four). rr_x: A an index in the row's first bank (RX_*).
	.if FIND=0
rr_f	cmp #RP_1
	bcc rr_x
	iny
	sbc #RP_1		; (C set)
	cmp #RP_2-RP_1
	bcc rr_x
	iny
	sbc #RP_2-RP_1
	cmp #RP_3-RP_2
	bcc rr_x
	iny
	sbc #RP_3-RP_2
rr_x	ldx rr_b,y
	tay
	lda #RA_LINE
	jmp XBANK
rr_b	.rept 5,#
	dta ROWB+ROW_ZP+:1,ROWX+3*:1,ROWX+3*:1+1,ROWX+3*:1+2
	.endr
	.else
; RFIND: the first bank that passes: to its page's bank, to make the page (PAGEBK + 0, 1,
; 2); none: to the first row. (Entered with A 0, Y RQ_B1.)
rr_f	cmp #0
	beq rr_x
	:4 iny
	cpy #RQ_B3+4
	beq rr_x
	jmp rr_f0
rr_x	cpy #RQ_B3+4		; (the page's bank reads D: NOTED)
	bne *+3
	cld
	ldx rr_s-RQ_B1,y
	lda #0			; (PA_NEW, RA_TEST)
	jmp XBANK
rr_s	dta PAGEBK,0,0,0,PAGEBK+1,0,0,0,PAGEBK+2,0,0,0,ROWB
	.endif

	.if FIND=0
; BANK 2 on an XL/XE: a bad PIA may have put the self-test's ROM or a 130XE's bank there:
; asked now, as nothing remembers it.
n1_b2	bvs *+5			; (half of it, good or not, isn't OK)
	tsx
	beq rj_m
	MACH
	bne rj_2
	jmp rj_p
; All bits bad: not fitted, no fault, when nothing answers there nor above it and bank 1
; is there (a 16K or 32K machine). Else NO RAM. The upper half alone empty: the lower one's
; bad bits, or good, by the same rule OK 8K (a 24K 400/800, or a 32K one with an 8K board dead:
; nothing tells them apart); no XL/XE had 24K: NO RAM there (rj_x).
rj_2	tsx
	cpx #1			; (C clear: good)
	bcc rj_e
	inx
	bne rj_m
rj_e	clv
	EMPTY $7F,rj_3
	bne rj_h		; (always)
n1_b3	tsx
	inx
	bne rj_m
	bit rr_v
	sec
rj_3	EMPTY $9F,rj_4
	bne rj_h		; (always)
rj_m	jmp n1_zp
rj_4	EMPTY $0F,rj_h
	lda #RX_B2_NONE
	bcs rj_y
	lda #RX_B2_8K
	bne rj_y		; (always)
rj_h	lda #$FF
rj_y	ldy #RQ_B2
	bvc *+4
	ldy #RQ_B3
	cmp #$FF
	bne *+5
	jmp rr_f
	jmp rr_x
rj_p	P_PIAF rj_x,rj_c,rj_c
rj_x	tsx
	bne *+6
	clv			; (V is bank 3's in rj_y)
	jmp rj_h
	jmp rj_2
rj_c	lda #RX_B2_CANT
	jmp rr_x
	.if RX_B2_NONE<>RX_B3_NONE
	.error "ramrow.asm: banks 2 and 3's NONE"
	.endif
	.endif

	.align $100
r_id	:256 dta #		; r_id[n] = n: an OR with X
	.if *>$BF00
	.error "ramrow.asm: over the bank"
	.endif
