; Stage B: the RAM test with no RAM, $0000-$9FFF (the cartridge covers
; $A000-$BFFF). Nothing here reads or writes RAM but the bytes under test,
; and nothing uses the stack, zero page or the OS ROM (tools/deadtest.py
; --static checks SBBEG-SBEND): the CPU's registers, the V flag, and the
; PIA's direction registers hold everything.
;
; Two passes (V clear, then set). Pass 0 writes byte X of page P with X EOR
; P, pages in rising order; pass 1 X EOR P EOR $FF, pages in falling order.
; Every bit is seen as 0 and as 1; a byte's own address bits catch faults
; inside a page; the page number catches pages that answer for each other,
; and since a pass writes all 160 pages before any is read back, in both
; orders, both pages of such a pair read wrong (the one written last wins
; in each pass). Then each byte is read back: (read EOR expected) ORed into
; its bank's mask. One X loop per block, its body unrolled across the
; pages: without RAM there is no pointer, so every page needs its own
; instructions.
;
; The results, the store (the flow-first plan's call C1, Task 4; framemac.asm
; reads it by B1MASK-B3MASK; PACTL/PBCTL bit 2 = 0, so $D300/$D301 are the
; direction registers):
;   S     bank 1's bad bits ($0000-$3FFF), zero page and the stack inside
;   DDRB  bank 2's ($4000-$7FFF)
;   DDRA  bank 3's ($8000-$9FFF)
;   PACTL bit 0 = 1: zero page bad; PBCTL bit 0 = 1: the stack page bad
; A mask of $FF: no RAM there (nothing reads back). Bank 1's in S, a CPU
; register, so the gate that lets the RAM go on (RAMOK: S is 0) reads no
; PIA. S can only take a whole byte while X is free, so bank 1 is done
; first (both passes: its lower 8K into DDRA, its upper 8K into DDRB),
; moved to S, and banks 2 and 3 follow (two more passes, into DDRB and
; DDRA). Bank 1's upper 8K ($2000-$3FFF) is left out when nothing answers
; there (an 8K machine, or a hole: main.asm's sbdone tells them apart),
; else its bad bits join the lower 8K's. ORA and ORB are
; $FF first, so a direction register's bits change nothing outside: an
; output driving 1 is what an input pulled up reads (on the XL/XE PORTB
; stays $FF: the OS in, BASIC and the self-test out, the 130XE's main RAM).
; The standalone (STANDALONE) keeps its own order, its md5 763fc278: bank
; 3 first (into DDRA, then S), with bank 1's upper 8K (into DDRB), then
; banks 2 and 1 (DDRB, DDRA): DDRA bank 1's, DDRB bank 2's, S bank 3's.
; With the PIA bad (the 8 Mbit's round: its probe, probe.asm's P_PIAF,
; failed; the flow-first plan's Task 6, call C13) nothing is written to
; the PIA (ruling F5), so nothing is kept there: sbns, below.
SB_CTL	= $38			; PACTL/PBCTL: the direction registers, motor off,
				; command line high; +1: zero page / stack bad

; WRITE lo, hi: A = the pass's value for byte X; each page lo to hi-1, in
; rising order, gets it EOR the page number.
.macro WRITE
	eor #:1
	.rept :2-:1
	sta.w $100*[:1+.r],x
	eor #[[:1+.r]^[:1+.r+1]]
	.endr
.endm

; WRITED lo, hi: the same, pages hi-1 down to lo.
.macro WRITED
	eor #[:2-1]
	.rept :2-:1
	sta.w $100*[:2-1-.r],x
	eor #[[:2-1-.r]^[:2-2-.r]]
	.endr
.endm

; CHECKNS lo, hi: each page's byte X as the pass wrote it (A = the pass's
; value for byte X), else straight to sbns's fail way, sn_f: no mask kept
; (sbns, the PIA bad). Y is used.
.macro CHECKNS
	eor #:1
	.rept :2-:1
	tay
	eor.w $100*[:1+.r],x
	beq *+5
	jmp sn_f
	tya
	eor #[[:1+.r]^[:1+.r+1]]
	.endr
.endm

; CHECK lo, hi, mask: each page's bad bits for byte X ORed into mask (a
; direction register); a bad zero page also sets PACTL bit 0, a bad stack
; page PBCTL bit 0. A = the pass's value for byte X; Y is used.
.macro CHECK
	eor #:1
	.rept :2-:1
	tay
	eor.w $100*[:1+.r],x
	.if [:1+.r]=0
	beq *+13
	ora :3
	sta :3
	lda #SB_CTL+1
	sta PACTL
	.elseif [:1+.r]=1
	beq *+13
	ora :3
	sta :3
	lda #SB_CTL+1
	sta PBCTL
	.else
	beq *+8
	ora :3
	sta :3
	.endif
	tya
	eor #[[:1+.r]^[:1+.r+1]]
	.endr
.endm

SBBEG
stageb	lda #$FF		; the output registers $FF (PACTL/PBCTL $3C: the
	sta PORTA		; port registers selected)
	sta PORTB
	lda #SB_CTL		; then the direction registers, cleared: the masks
	sta PACTL
	sta PBCTL
	lda #0
	sta DDRA
	sta DDRB
	clv			; pass 0
	ldy #0			; Y: what follows the writes: 0 the first check
	jmp wrall		; (bank 1's; the standalone's bank 3's), 1 the second

; wrall: every page written, rising in pass 0, falling in pass 1.
wrall	ldx #0
	bvc wa1
	jmp wd1
wa1	txa
	WRITE $00,$A0
	inx
	beq wa2
	jmp wa1
wa2	jmp wdone
wd1	txa
	eor #$FF
	WRITED $00,$A0
	inx
	beq wdone
	jmp wd1
wdone	cpy #0
	.ifdef STANDALONE
	beq chk3
	jmp chk21
	.else
	beq chk1
	bpl wd_23		; (Y 1: banks 2 and 3)
	jmp cns			; (Y $80: sbns's bank 1, no store)
wd_23	jmp chk23
	.endif

	.ifdef STANDALONE
; chk3: bank 3, into DDRA, and bank 1's upper 8K, into DDRB; after pass 1
; bank 3's mask to S, and banks 2 and 1 begin.
chk3	ldx #0
c3a	txa
	bvc c3b
	eor #$FF
c3b	CHECK $80,$A0,DDRA
	txa
	bvc c3c
	eor #$FF
c3c	CHECK $20,$40,DDRB
	inx
	beq c3d
	jmp c3a
c3d	bvs c3s
	bit sbv40		; pass 1
	ldy #0
	jmp wrall
c3s	ldx DDRA		; bank 3's mask to S
	txs
	lda DDRB		; bank 1's upper 8K: nothing there ($FF) is left
	cmp #$FF		; out; else its bad bits start bank 1's mask
	bne c3u
	lda #0
c3u	sta DDRA
	lda #0
	sta DDRB
	clv			; pass 0 again, for banks 2 and 1
	ldy #1
	jmp wrall

; chk21: bank 2 into DDRB, bank 1's lower 8K into DDRA.
chk21	ldx #0
c21a	txa
	bvc c21b
	eor #$FF
c21b	CHECK $40,$80,DDRB
	txa
	bvc c21c
	eor #$FF
c21c	CHECK $00,$20,DDRA
	inx
	beq c21d
	jmp c21a
c21d	bvs sbfin
	bit sbv40		; pass 1
	ldy #1
	jmp wrall
	.else
; chk1: bank 1, its lower 8K into DDRA and its upper 8K into DDRB; after
; pass 1 bank 1's mask to S, and banks 2 and 3 begin.
chk1	ldx #0
c1a	txa
	bvc c1b
	eor #$FF
c1b	CHECK $00,$20,DDRA
	txa
	bvc c1c
	eor #$FF
c1c	CHECK $20,$40,DDRB
	inx
	beq c1d
	jmp c1a
c1d	bvs c1s
	bit sbv40		; pass 1
	ldy #0
	jmp wrall
c1s	lda DDRB		; bank 1's upper 8K: nothing there ($FF) is left
	cmp #$FF		; out; else its bad bits join the lower 8K's
	bne c1u
	lda #0
c1u	ora DDRA
	tax			; bank 1's mask to S
	txs
	lda #0
	sta DDRA
	sta DDRB
	clv			; pass 0 again, for banks 2 and 3
	ldy #1
	jmp wrall

; chk23: bank 2 into DDRB, bank 3 into DDRA.
chk23	ldx #0
c23a	txa
	bvc c23b
	eor #$FF
c23b	CHECK $40,$80,DDRB
	txa
	bvc c23c
	eor #$FF
c23c	CHECK $80,$A0,DDRA
	inx
	beq c23d
	jmp c23a
c23d	bvs sbfin
	bit sbv40		; pass 1
	ldy #1
	jmp wrall
	.endif
sbfin
	.ifdef STANDALONE
SBEND
	.endif
	jmp sbdone		; (main.asm: on to the results)
	.ifndef STANDALONE

; sbns: the RAM test with the PIA bad (main.asm's round: P_PIAF failed;
; the flow-first plan's Task 6, call C13): nothing written to the PIA,
; nothing kept there. Every page written as stage B writes it ($0000-
; $9FFF, wrall, both passes: a page that answers for one of bank 1's
; still spoils it), then bank 1 alone read back ($0000-$3FFF). Its upper
; 8K is left out only where no bit of $3F00 stores (the 8K rule, ruling
; F15: nothing answers there on an 8K machine: $55 and $AA written, each
; read twice, the reads not steady or the same for both; sbdone's test of
; banks 2 and 3 for a hole needs their results, which this doesn't keep).
; Some bits storing and others not is RAM that answers and is bad (a dead
; bit across $2000-$3FFF: the fail way), every bit storing the read-back
; of $2000-$3FFF. A wrong byte ends it on its
; fail way, sn_f (which code runs is the result): S $FF, bank 1 not
; proved; both passes right, S 0 (zero page and the stack inside it).
; Then sbdone_np (main.asm). Banks 2 and 3 are not tested (call C13: NOT
; CHECKED (PIA)).
sbns	lda #CRUMB_RAM		; the RAM test's crumb (Task 3's scheme)
	sta COLBK
	clv			; pass 0
	ldy #$80		; Y $80: wrall on to cns
	jmp wrall

; cns: bank 1's bytes read back after a pass's writes.
cns	ldx #0
cn_a	txa
	bvc cn_b
	eor #$FF
cn_b	CHECKNS $00,$20
	inx
	beq cn_c
	jmp cn_a
cn_c	lda #$55		; the 8K rule (ruling F15): the upper 8K is left
	sta $3F00		; out only where no bit of $3F00 stores (nothing
	lda $3F00		; there). $55, then $AA, each read twice:
	cmp $3F00
	bne cn_h		; not steady (a real 800's empty bus): nothing there
	tay			; (Y: $55's read)
	lda #$AA
	sta $3F00
	lda $3F00
	cmp $3F00
	bne cn_h		; not steady: nothing there
	tax			; (X: $AA's read)
	tya
	eor $3F00		; the bits that followed the write
	beq cn_h		; none (a bus that holds a byte): nothing there
	cmp #$FF
	beq cn_k		; all of them: RAM, read back below
	txa			; some: RAM answers there and is bad, if $AA's
	cmp $3F00		; read is still steady (else nothing there)
	bne cn_h
	jmp sn_f
cn_h	jmp cn_d
cn_k	lda #$3F		; it does: $3F00 its pass's byte again (byte 0 of
	bvc cn_e		; page $3F: $3F, $C0 in pass 1), and the upper 8K
	eor #$FF		; read back
cn_e	sta $3F00
	ldx #0
cn_f	txa
	bvc cn_g
	eor #$FF
cn_g	CHECKNS $20,$40
	inx
	beq cn_d
	jmp cn_f
cn_d	bvs sn_ok		; both passes right: bank 1 proved
	bit sbv40		; pass 1
	ldy #$80
	jmp wrall
sn_ok	ldx #$00		; S 0
	txs
	jmp sbdone_np
sn_f	ldx #$FF		; a byte wrong: S $FF
	txs
	jmp sbdone_np
SBEND
	.endif

sbv40	dta $40			; BIT sets V from this byte's bit 6
