; The row engine (docs/superpowers/plans/2026-12-24-one-page.md, Task 3): one
; bank a row of the page, ROW (0 the PIA to 13 POKEY: rows.txt's order), all
; from this source: test the part, show its line in its own place on the page,
; say it on the TV (POKEY) and then on the console speaker, and go on to the
; next row's bank. No RAM, no stack, nothing kept in the PIA or in POKEY.
;
; A row's test ends with the line's index in the row's own table (Y) and the part
; that has it (X: 0, but for a RAM row, whose 256 lines take three banks). That
; bank, this source with PART, shows the line by the index, and only then does the
; table's r take the index's place, for the words (ruling OP-11). One way, every
; row: a chip's index is its r, a RAM row's the mask of its bad bits (RPART).
;
; What is kept, across the banks too:
;   S   while the line shows, its index; then $80 | r, r the row's result
;       (rows.asm's RS_*): no store. (0, 1, 2, a store in bank 1, 2, 3: Task 6.)
;       No stack while S is a value: no JSR, IRQs and NMIs off (main.asm's round).
;   Y   while the line shows, its frames; while the words play the row << 4, the
;       pass << 3 (0 the TV, 1 the speaker), the place in the phrase. Free else:
;       the row is the bank's own number, so Y is made again from it.
;   A, X free: the word player has them.
; Entered at $A003 alone, by XBANK, with A what to do (RA_*):
;   RA_TEST the row from its start; X, Y and S anything
;   RA_LINE (any part) show the line Y is the index of; X and S anything
;   RA_SAY  the line has been shown: its words, S $80 | r
;   RA_WORD a word is over (speak.asm's sp_back), Y and S as they went out
; It leaves by RA_TEST to bank ROWB + ROW + 1; the last row, back to the
; first dead bank (phase 2: main.asm). It expects the chips as round sets
; them: CHBASE (FONTAT, the same in every bank), CHACTL 2, COLPF1.
;
; To add a row: its test, .macro RT_<row>, here; nothing else names it (build.py's
; ROWS_BUILT reads this file; its crumb, lines, words and machine are rows.asm's). It
; ends with X and Y as above; it may use A, X, Y and the chips, and puts back what
; the page needs (GRAFP0 0).
	icl '../common/hw.asm'
	icl '../../build/signals.asm'	; (CRUMB_<PART>)
	icl '../../build/ridbanks.asm'	; (ROWB, WORDB, DEADBK's phase)
	icl 'probe.asm'
	icl 'framemac.asm'	; (WAITROW, WAITLAST, WAITVC, SETDL)
	icl 'console.asm'
XBANK	= $BFF0
FONTAT	= $BC00
DDRA	= $D300
DDRB	= $D301
GRAFP0	= $D00D
HITCLR	= $D01E
M0PF	= $D000
P0PF	= $D004
RA_TEST	= 0
RA_LINE	= 1
RA_SAY	= 2
RA_WORD	= 3			; (speak.asm's)
LOOK	= 180			; a line's frames before its words: 3 s (PAL 3.6)

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp r_go
	rts			; $A006: the OS's init

; A row without its test yet (the RAM's: Task 4; the OS's: Task 5): on to the
; next. A as it came.
	.if BUILT=0
r_go	ldx #ROWB+ROW+1
	jmp XBANK
	.else
r_lines				; the part's lines and their tables, rl_*
ROWNAMES = 1			; (and the page's names: nb_*)
	icl '../../build/rows.asm'

; The page's display list, one for each machine (they differ in the title and
; the OS rows' names): every row its name, this row's too, so ANTIC draws a
; whole page by itself, and the CPU turns it aside for this row alone (rs_f).
; dr*: the rest, from the row after this one. Text pointers are given where a
; block starts and at dr*. The 400/800's list is 64 bytes after the XL/XE's, both in
; one page (PAGEDL adds to the low byte alone).
; RDL from, to, os: the list's rows from-to, a pointer at the first and at each
; block's (the names' rows 1-8, 9-11, 12-14, 22-23; 15-21 are all row 2, blank), os
; the machine's rows 9-11.
.macro RDL
	.rept :2-:1+1
	.if .r=0 .or :1+.r=9 .or :1+.r=12 .or [[:1+.r>14] .and [:1+.r<23]]
	dta $42
	.if [:1+.r>14] .and [:1+.r<22]
	dta a(nb_1+40)
	.elseif :1+.r>21
	dta a(nb_22+40*[:1+.r-22])
	.elseif :1+.r<9
	dta a(nb_1+40*[:1+.r-1])
	.elseif :1+.r<12
	dta a(:3+40*[:1+.r-9])
	.else
	dta a(nb_12+40*[:1+.r-12])
	.endif
	.else
	dta $02
	.endif
	.endr
.endm
	.if [*&$FF]>$80
	.align $100
	.endif
dlx	dta $70,$70,$70,$42,a(nb_tx)
	RDL 1,RLINE,nb_ox
drx	RDL [RLINE+1],23,nb_ox
	dta $41,a(dlx)
	:[dlx+$40-*] dta 0
dl8	dta $70,$70,$70,$42,a(nb_t8)
	RDL 1,RLINE,nb_o8
dr8	RDL [RLINE+1],23,nb_o8
	dta $41,a(dl8)
	.if dl8<>dlx+$40
	.error "row.asm: the two lists are not 64 bytes apart"
	.endif
	.if ROW=ROW_ANTIC	; the page with ANTIC's bad line in it (rs_v)
	.if [*&$FF]>$80
	.align $100
	.endif
dvx	dta $70,$70,$70,$42,a(nb_tx)
	RDL 1,RLINE-1,nb_ox
	dta $42,a(rl_30)
	RDL [RLINE+1],23,nb_ox
	dta $41,a(dvx)
	:[dvx+$40-*] dta 0
dv8	dta $70,$70,$70,$42,a(nb_t8)
	RDL 1,RLINE-1,nb_o8
	dta $42,a(rl_30)
	RDL [RLINE+1],23,nb_o8
	dta $41,a(dv8)
	.if [dv8<>dvx+$40] .or [RS_ANTIC_VCOUNT<>30]
	.error "row.asm: the ANTIC row's own lists"
	.endif
	.endif

; MACH: the machine: A = 0 an XL/XE, $40 a 400/800 (the lists' distance), Z by
; it, by the OS's own bytes: with no RAM and maybe no PIA there is nothing to
; switch and nowhere to keep it, so it is asked wherever it is needed. The NMI
; vector: an XL/XE's points into $C000-$CFFF, a 400/800's to $E000 up, so its
; high byte's bit 5 says which (every OS in src/common/roms.txt but four; $FF,
; an XL/XE's empty bus, is an XL/XE too: the 1 added). The four are 400/800
; OSes made for an XL/XE (OMNIMON XL, RAMROD XL, OMNIVIEW XE 5, XL FIX): in
; those the 400/800's STA PORTB at $E6E7 is NOPs, as port B is the memory
; there. (An OS chip with that bit wrong can't start the machine: the reset
; vector beside it has the same high bits.) Uses A and X.
.macro MACH
	ldx $FFFB
	inx
	txa
	and #$20
	ldx $E6E7
	cpx #$EA
	bne ma_x
	cpx $E6E8		; (two: an empty socket's bus may read one)
	bne ma_x
	lda #0
ma_x	asl
.endm

; PAGEDL at: ANTIC goes on from at (dlx, drx) or the 400/800's same place.
.macro PAGEDL
	MACH
	clc
	adc #<:1
	sta DLISTL
	lda #>:1
	sta DLISTH
.endm

; VTRY next: one try of ANTIC's check: to next when it fails, else on with Y =
; VCOUNT's top. VCOUNT every second scan line (each value once) for 512 lines, a
; frame and more: its top must be 130 (NTSC, 262 lines) or 155 (PAL, 312), and
; it must wrap (read below the top so far). The top so far stays in Y, compared
; through r_id; the wrap is which copy of the loop runs. Uses A, X, Y.
.macro VTRY
	ldy #0
	ldx #0
vt_1	sta WSYNC		; not wrapped yet
	sta WSYNC
	lda VCOUNT
	cmp r_id,y
	bcc vt_2
	tay
	inx
	bne vt_1
	jmp :1			; it never wrapped
vt_2	sta WSYNC		; wrapped: the top still goes up
	sta WSYNC
	lda VCOUNT
	cmp r_id,y
	bcc vt_3
	tay
vt_3	inx
	bne vt_2
	cpy #130
	beq vt_ok
	cpy #155
	beq vt_ok
	jmp :1
vt_ok
.endm

; P_ANTIC bad: ANTIC good (Y VCOUNT's top), else to bad: up to three tries (one
; glitch after a quick power off and on isn't a bad chip). 33 ms good, 100 bad.
.macro P_ANTIC
	VTRY an_2
	jmp an_ok
an_2	VTRY an_3
	jmp an_ok
an_3	VTRY :1
an_ok
.endm

; RT_PIA: probe.asm's P_PIAF: $D301 alone given $04 and $00 and read back, $D303
; and $D300 read for a select line's signatures: writes that can't move an XL/XE's
; memory, wherever a stuck select lands them. A wrong read that is neither
; signature: there at all? An empty bus varies (PBCTL's bits 0-5: 8 pairs of reads
; or more of 16 differ; a PIA with a poor contact has a few: REGISTERS; bits 6-7 are
; its IRQ flags), or it reads $FF (an XL/XE's) or $D3, the address's high byte (a
; 400/800's): a PIA that answers has just been written $00 or $04.
.macro RT_PIA
	P_PIAF pi_x,pi_x,pi_b,RS_OK,RS_PIA_SELECT,RS_PIA_REGS
pi_b	ldx #16
	ldy #0
pi_1	lda PBCTL
	eor PBCTL
	and #$3F
	beq pi_2
	iny
pi_2	dex
	bne pi_1
	cpy #8
	bcs pi_n
	ldy #RS_PIA_REGS
	lda PBCTL
	cmp #$FF
	beq pi_n
	cmp #$D3
	bne pi_x
pi_n	ldy #RS_PIA_GONE
pi_x	ldx #0
.endm

; RT_ANTIC: VCOUNT alone: it reaches the frame's top and wraps.
.macro RT_ANTIC
	P_ANTIC at_b
	ldy #RS_OK
	beq at_x		; (always)
at_b	ldy #RS_ANTIC_VCOUNT
at_x	ldx #0
.endm

; WAITFR n: n frames (VCOUNT through 0 n times), VCOUNT read every second line,
; 256 tries a frame. Uses A, X, Y.
.macro WAITFR
	ldx #:1
wf_f	ldy #0			; (Z set: the first read at once)
	beq wf_0
wf_1	sta WSYNC
	sta WSYNC
wf_0	lda VCOUNT
	beq wf_2
	dey
	bne wf_1
	beq wf_e		; (the frame's tries over)
wf_2	sta WSYNC		; on past 0
	sta WSYNC
	lda VCOUNT
	bne wf_e
	dey
	bne wf_2
wf_e	dex
	bne wf_f
.endm

; RT_GTIA: its PAL flag agrees with the frame ANTIC makes (VCOUNT's top), and
; player 0 over the page's names (HPOS 100 is column 13: the title's and the
; keys' letters) sets its playfield collision, which HITCLR clears. Both need
; ANTIC: with it bad GTIA isn't judged. First, with no ANTIC in it: is it there? The
; collision registers' bits 4-7 always read 0 (the Altirra manual), and no bus
; without a GTIA gives that four times running: an XL/XE's reads $FF, a 400/800's
; $D0 or anything.
.macro RT_GTIA
	ldx #4
gt_t	lda P0PF
	ora M0PF
	and #$F0
	beq gt_u
	ldy #RS_GTIA_GONE
	jmp gt_x
gt_u	dex
	bne gt_t
	P_ANTIC gt_s
	lda PAL
	and #$0E
	beq gt_p
	cmp #$0E
	bne gt_f
	cpy #130		; NTSC
	beq gt_c
gt_f	ldy #RS_GTIA_PAL
	jmp gt_x
gt_s	ldy #RS_CANT
	jmp gt_x
gt_p	cpy #155		; PAL
	bne gt_f
gt_c	PAGEDL dlx
	lda #$22
	sta DMACTL
	lda #0			; player 0 written directly, normal width
	sta GRACTL
	sta SIZEP0
	lda #100
	sta HPOSP0
	sta HITCLR
	lda #$FF
	sta GRAFP0
	WAITFR 2
	lda P0PF
	beq gt_b
	lda #0
	sta GRAFP0
	sta HITCLR
	WAITFR 2
	ldy #RS_OK
	lda P0PF
	beq gt_x
gt_b	ldy #RS_GTIA_COLL
	lda #0
	sta GRAFP0
gt_x	ldx #0
.endm

; RT_POKEY: by part, the parts in Y (1 RANDOM, 2 timer 1, 4 timer 2, 8 timers
; 3+4), then the result by them:
;   - P_POKEY0 (RANDOM $FF with SKCTL 0) fails: not there, nothing else asked
;     (a varying bus passes the rest by chance).
;   - P_TIMER (timers 3+4) fails: 8.
;   - RANDOM gives one value on 16 reads: 1.
;   - Timer 1 (AUDF1 10 at 64 kHz, 308 cycles; STIMER before IRQEN, so an old
;     count can't latch the bit) isn't up in 256 turns of 13 cycles, counted
;     by the CPU so ANTIC has no part in it: 2.
;   - P_TIMER2 fails: 4.
; RANDOM and timers 2 and 3+4 all dead is not there: an XL/XE's empty bus.
.macro RT_POKEY
	P_POKEY0 cp_nt
	ldy #0
	P_TIMER cp_4
	jmp cp_r0
cp_4	ldy #8
cp_r0	ldx RANDOM
	lda #16
cp_r	cpx RANDOM
	bne cp_t
	sec
	sbc #1
	bne cp_r
	iny
cp_t	lda #0
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	sta STIMER
	lda #1
	sta IRQEN
	ldx #0
cp_w	nop
	nop
	nop
	nop
	dex
	bne cp_w
	lda IRQST
	and #1
	beq cp_2
	iny
	iny
cp_2	P_TIMER2 cp_2b
	jmp cp_l
cp_2b	tya
	ora #4
	tay
cp_l	lda r_pok,y
	tay
	bpl cp_x		; (always)
r_pok	dta RS_OK,RS_POKEY_P01,RS_POKEY_P02,RS_POKEY_P03
	dta RS_POKEY_P04,RS_POKEY_P05,RS_POKEY_P06,RS_POKEY_P07
	dta RS_POKEY_P08,RS_POKEY_P09,RS_POKEY_P10,RS_POKEY_P11
	dta RS_POKEY_P12,RS_POKEY_GONE,RS_POKEY_P14,RS_POKEY_GONE
cp_nt	ldy #RS_POKEY_GONE
cp_x	ldx #0
.endm

; OSREAD row, address, pages: an OS chip, by reads alone: A = its sum and Y = its
; CRC-8 when it is a steady chip whose every bit has been 0 and 1; else to os_x
; with Y the result, in this order:
;   - every byte read twice, 4 cycles apart, Y the bits that ever differ (ORA r_id,y
;     is an OR with Y). All eight: nothing answers, a 400/800's floating bus (Mike's
;     800 reads so): NOT THERE; some: UNSTABLE.
;   - the CRC-8 (polynomial $07, os_t1) into X; the AND of all bytes. $FF: nothing
;     answers (an XL/XE's bus has pull-ups); a bus that holds the address's high byte
;     (its CRC-8, and its high bits never 0): NOT THERE.
;   - the AND not 0, or the OR not $FF: the lowest bit that never changes: BIT n.
; An XL/XE's chip is 56 pages in one, $D000-$D7FF left out (the self-test isn't
; there, the chips are). Test to result (NTSC, screen off): 2K 0.06 s, 4K
; 0.12 s, 14K 0.38 s.
.macro OSREAD
	ldx #0
	ldy #0
	.rept :3
	lda :2+.r*$100+[.r>15]*$800,x
	eor :2+.r*$100+[.r>15]*$800,x
	ora r_id,y
	tay
	inx
	bne *-11
	.endr
	tya
	beq os_1
	ldy #RS_:1_GONE
	cmp #$FF
	beq *+4
	ldy #RS_:1_UNSTABLE
	jmp os_x
os_1	OSCRC :2,:3
	tax
	lda #$FF
os_a	.rept :3
	and :2+.r*$100+[.r>15]*$800,y
	.endr
	iny
	beq *+5
	jmp os_a
	cmp #0
	beq os_2
	cmp #$FF
	beq os_g
	cpx #OSFL_:1
	beq os_g
os_b	ldy #RS_:1_BIT0-1	; (A's lowest bit that is 1)
	iny
	lsr
	bcc *-2
	jmp os_x
os_g	ldy #RS_:1_GONE
	jmp os_x
os_2	.rept :3
	ora :2+.r*$100+[.r>15]*$800,y
	.endr
	iny
	beq *+5
	jmp os_2
	eor #$FF
	beq os_3
	jmp os_b
os_3	txa
	tay
	OSSUM :2,:3
.endm

; OSCRC address, pages: A = the bytes' CRC-8 (polynomial $07, os_t1). Y 0.
.macro OSCRC
	lda #0
	tay
	.rept :2
	eor :1+.r*$100+[.r>15]*$800,y
	tax
	lda os_t1,x
	iny
	bne *-8
	.endr
.endm

; OSSUM address, pages: A = a second signature that needs only A: byte x of every
; page, an even page's added, an odd one's EORed (mkromid.py's ossum). Y kept, X 0.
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
	inx			; (keeps the carry)
	beq *+5
	jmp su_1
	adc #0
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

; OSPAIR row, address, other row, its address: a 400/800's $E000 or $F000 chip: one of
; its known ones: OK, its name (but WRONG SET when it is one of Atari's and the other
; socket holds another Atari set's; whatever else is there is the other row's to
; say); one that belongs in the other socket: SWAPPED; else UNKNOWN.
.macro OSPAIR
	OSREAD :1,:2,16
	OSFIND :1,op_k
	OSFIND :3,op_s
	ldy #RS_:1_UNKNOWN
	jmp os_x
op_s	txa
	clc
	adc #RS_:1_SWAP0
	tay
	jmp os_x
op_k	txa
	tay			; r = k
	cpy #OSATARI
	bcs os_x
	OSSUM :4,16		; the other socket's: the same set's?
	cmp os_:3_2,y
	beq os_x
	ldx #OSATARI-1
op_1	cmp os_:3_2,x
	beq op_w
	dex
	bpl op_1
	bmi os_x		; (always)
op_w	tya
	clc
	adc #RS_:1_WSET0
	tay
os_x	ldx #0
	jmp os_z
	icl 'ostab.asm'
	icl 'crc8tab.asm'
os_z
.endm
.macro RT_OE0
	OSPAIR OE0,$E000,OF0,$F000
.endm
.macro RT_OF0
	OSPAIR OF0,$F000,OE0,$E000
.endm

; OSONE row, address, pages: an OS chip that has no other to be mixed up with: its
; name, or UNKNOWN.
.macro OSONE
	OSREAD :1,:2,:3
	OSFIND :1,oo_k
	ldy #RS_:1_UNKNOWN
	bne os_x		; (always)
oo_k	txa
	tay
os_x	ldx #0
	jmp os_z
	icl 'ostab.asm'
	icl 'crc8tab.asm'
os_z
.endm
.macro RT_OD8
	OSONE OD8,$D800,8
.endm

; RT_XOS: a known OS is itself whatever the PIA does; without a match, a bad PIA may
; have switched the ROM out (port B bit 0): not the chip's fault to say.
.macro RT_XOS
	OSONE XOS,$C000,56
	cpy #RS_BAD
	bcs *+5
	jmp xo_x
	P_PIAF xo_x,xo_b,xo_b
xo_b	ldy #RS_CANT
xo_x	ldx #0
.endm

; RT_SELF: the self-test, 2K of the OS chip at $5000 while port B bit 7 is low. Port B
; only with the PIA proved, its latch before its direction, bit 7 alone an output; back
; to $FF on every way out. A blank one ($FF: the last known), an empty bus (no RAM
; there either) and RAM still there (it keeps a byte; the RAM test comes later): it
; never came in.
.macro RT_SELF
	P_PIAF se_1,se_c,se_c
se_c	ldy #RS_CANT
	jmp se_x
se_1	lda #$3C
	sta PBCTL
	lda #$7F
	sta PORTB
	lda #$38
	sta PBCTL
	lda #$80
	sta DDRB
	OSCRC $5000,8
	tay
	OSSUM $5000,8
	OSFIND SELF,se_k
	cpy #OSFL_SELF
	beq se_n
	lda $5000
	eor #$FF
	sta $5000
	cmp $5000
	beq se_n
	ldy #RS_SELF_UNKNOWN
	bne se_o		; (always)
se_k	ldy #RS_OK
	cpx #OSN_SELF-1
	bne se_o
se_n	ldy #RS_SELF_GONE
se_o	lda #$3C
	sta PBCTL
	lda #$FF
	sta PORTB
se_x	ldx #0
	jmp os_z
	icl 'ostab.asm'
	icl 'crc8tab.asm'
os_z
.endm

; RPART: A = the mask of a RAM row's bad bits (0 OK, 255 no RAM): X the part that has
; its line, Y the line's index there. (Its other lines are part 0's: X 0, Y RX_*.)
.macro RPART
	ldx #0
	cmp #RP_1
	bcc rp_x
	inx
	sbc #RP_1		; (C set)
	cmp #RP_2-RP_1
	bcc rp_x
	inx
	sbc #RP_2-RP_1
rp_x	tay
.endm

r_go
	.if PART=0
	tax
	beq rt_0
	dex
	beq r_go1
	dex
	beq r_go2
	jmp rw_b
r_go1	jmp r_line
r_go2	jmp rw_1

; The row. One not on this machine's page (ROWOFF) goes on to the next. The border
; has the part's crumb while its test runs, so a machine that stops shows where.
rt_0	MACH
	cmp #ROWOFF
	bne rt_1
	jmp rw_x
rt_1	ROWTEST
	lda r_part,x
	tax
	lda #RA_LINE
	jmp XBANK
r_part	dta ROWB+ROW		; the parts' banks
	.rept ROWPARTS-1,#
	dta ROWX+:1
	.endr
	.endif

r_line	tya			; the line's index
	tax
	txs
	lda #0
	sta COLBK

; RSEND: the line out on the serial console, its 40 characters and CR LF (50 ms,
; the screen off). With no RAM there is no pointer: Y the line's page, asked for
; every character (a line is in one page), X its place there, to the $FF after it.
; (SEROUT with POKEY out goes nowhere.)
	CONON
	tsx
	ldy rl_pg,x
	lda rl_lo,x
	tax
rc_l	.rept [rl_end-1]/256-r_lines/256+1,#
	cpy #:1
	bne *+8
	lda $100*:1+[r_lines&$FF00],x
	jmp rc_c
	.endr
rc_c	cmp #$FF
	beq rc_x
	clc
	adc #$20		; (a screen code, 0-63, as ASCII)
	CONBYTE
	inx
	jmp rc_l
rc_x	lda #13
	CONBYTE
	lda #10
	CONBYTE
	CONOFF

; RSHOW: the line in its place on the page, LOOK frames. With ANTIC bad there is
; no picture: words alone, but for ANTIC's own row (rs_v). (Asked here in every row,
; as nothing remembers it.)
; A frame: the list set below the screen; row 1's colour; then in the row above
; this one's, on its second scan line, ANTIC's pointer to the result's line, and
; in this row, on its second, to the rest of the list. So ANTIC has read each
; row's instruction (its first scan line) before the pointer moves.
	.if ROW=ROW_ANTIC
	P_ANTIC rs_v
	.else
	P_ANTIC rs_x
	.endif
	ldy #LOOK
rs_f	WAITVC 124
	PAGEDL dlx
	lda #$22
	sta DMACTL
	WAITVC 10
	WAITROW 1		; the verdict's: with no store always a fault
	lda #RC_BAD
	sta COLPF2
	WAITROW 2
	lda #RC_TEXT
	sta COLPF2
	.if RLINE>3
	WAITVC 9+4*RLINE	; (WAITROW alone gives up after 25 lines)
	WAITROW [RLINE-1]	; (brackets: the macro multiplies the text it is given)
	.endif
	sta WSYNC
	tsx			; rl_dl + 4 * the index
	txa
	asl
	asl
	sta DLISTL
	txa
	.rept 6
	lsr
	.endr
	clc
	adc #>rl_dl
	sta DLISTH
	WAITLAST RLINE
	tsx
	lda rl_c,x
	sta WSYNC
	sta COLPF2
	sta WSYNC
	PAGEDL drx
	WAITROW [RLINE+1]
	lda #RC_TEXT
	sta COLPF2
	dey
	beq rs_x
	jmp rs_f

; rs_v: VCOUNT bad says nothing of ANTIC's picture, but a page can't be turned aside
; without it. ANTIC's own row has a list with its bad line in it, which ANTIC runs by
; itself (no colours), so it is seen wherever ANTIC draws. About 3 s by the CPU's
; count (2.2 with no ANTIC, which takes no cycles).
	.if ROW=ROW_ANTIC
rs_v	tsx
	cpx #RS_ANTIC_VCOUNT	; (bad only now: words alone)
	bne rs_x
	PAGEDL dvx
	lda #RC_TEXT
	sta COLPF2
	lda #$22
	sta DMACTL
	ldy #12
	ldx #0
	sec
rs_w	lda #0
	sbc #1
	bne *-2
	dex
	bne rs_w
	dey
	bne rs_w
	.endif
rs_x	tsx			; shown: r for the words, in part 0
	lda rl_r,x
	ora #$80
	tax
	txs
	ldx #ROWB+ROW
	lda #RA_SAY
	jmp XBANK

	.if PART=0
; RSAY: the phrase (rows.asm's pw0, pw1 ...: a column a place, by r), on the TV,
; then again on the speaker, a word at a time: its number in A to the first word
; bank, which finds it and comes back here. The screen stays off all through.
; A key pressed from the first word on ends the row's words when the word it
; comes in is over; one held since before doesn't (ruling OP-12). That is
; POKEY's own latch, so nothing is remembered: IRQEN bit 6 on, IRQST bit 6 falls
; at a new press and stays (the IRQ itself is masked: main.asm's SEI). But SKCTL =
; 0, how POKEY is asked whether it is there, restarts the key scan, and a key
; still held is then found down and debounced again, a new press to the latch: so
; POKEY is asked once, here, not at each word; then a wait of more than the two
; scans that takes (128 lines, 8.2 ms; 8.6 by the CPU's count, right with no ANTIC
; too), and only then the latch.
rw_1	lda #0
	sta DMACTL
	P_POKEYOUT rw_2		; out: the speaker's words alone
	ldy #12
	ldx #0
rw_k	dex
	bne rw_k
	dey
	bne rw_k
	sty IRQEN		; from here on a press is latched
	lda #$40
	sta IRQEN
	ldy #ROW*16
rw_0	tsx
	lda pw0-$80,x
rw_w	ldx #WORDB
	jmp XBANK
rw_b	lda IRQST		; back from a word. A new press: bit 6 low, and bit 3
	cmp IRQST		; (nothing being sent), three reads running, which
	bne rw_c		; no bus without a POKEY gives
	cmp IRQST
	bne rw_c
	cmp #$B7
	beq rw_x
rw_c	tya
	and #7			; the next place's word, 0 after the last (and
	tsx			; none after the last column)
	.rept PWN-1,#+1
	cmp #:1-1
	bne *+8
	lda pw:1-$80,x
	jmp rw_n
	.endr
	lda #0
rw_n	beq rw_p
	iny			; (only now: 7 + 1 would carry into the pass)
	bne rw_w		; (always)
rw_p	tya
	and #8
	bne rw_x
rw_2	ldy #ROW*16+8
	jmp rw_0
rw_x	lda #0
	sta IRQEN
	.if ROW=ROWN-1		; (the last)
	ldx #DEADBK
	ldy #2
	.else
	ldx #ROWB+ROW+1
	lda #RA_TEST
	.endif
	jmp XBANK

	.endif

r_end
	.if *>FONTAT
	.error "row.asm: the row's code runs into its font"
	.endif
	org FONTAT
	ins '../../build/dtfont.bin'
r_id	:256 dta #		; r_id[n] = n: a compare with Y
	.if [r_id&$FF] .or [*>$BF00]
	.error "row.asm: r_id"
	.endif
	.endif
