; The row engine (docs/superpowers/plans/2026-12-24-one-page.md, Task 3): one
; bank a row of the page, ROW (0 the PIA to 13 POKEY: rows.txt's order), all
; from this source: test the part, show its line in its own place on the page,
; say it on the TV (POKEY) and then on the console speaker, and go on to the
; next row's bank. No RAM, no stack, nothing kept in the PIA or in POKEY.
;
; What is kept, across the banks too:
;   S   $80 | r, r the row's result (rows.asm's RS_*): no store. (0, 1, 2, a
;       store in bank 1, 2, 3: Task 6.) No stack while S is a value: no JSR,
;       IRQs and NMIs off (main.asm's round).
;   Y   while the words play: the row << 4, the pass << 3 (0 the TV, 1 the
;       speaker), the place in the phrase. Free else: the row is the bank's
;       own number, so Y is made again from it.
;   A, X free: the word player has them.
; Entered at $A003 alone, by XBANK, with A what to do (RA_*):
;   RA_TEST the row from its start; X, Y and S anything
;   RA_WORD a word is over (speak.asm's sp_back), Y and S as they went out
; It leaves by RA_TEST to bank ROWB + ROW + 1; the last row, back to the
; first dead bank (phase 2: main.asm). It expects the chips as round sets
; them: CHBASE (FONTAT, the same in every bank), CHACTL 2, COLPF1.
;
; To add a row: its test, RT_<row>, a macro that ends with Y = its RS_*; it may
; use A, X, Y and the chips, and puts back what the page needs (GRAFP0 0).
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
P0PF	= $D004
RA_TEST	= 0
RA_WORD	= 3			; (speak.asm's)
LOOK	= 180			; a line's frames before its words: 3 s (PAL 3.6)

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp r_go
	rts			; $A006: the OS's init

r_lines				; the row's lines, then their fragments, rl_dl
ROWNAMES = 1			; (and the page's names: nb_*)
	icl '../../build/rows.asm'

; A row without its test yet (the RAM's: Task 4; the OS's: Task 5): on to the
; next. A as it came.
	.if [ROW>ROW_PIA] .and [ROW<ROW_ANTIC]
r_go	ldx #ROWB+ROW+1
	jmp XBANK
	.else

; The page's display list, one for each machine (they differ in the title and
; the OS rows' names): every row its name, this row's too, so ANTIC draws a
; whole page by itself, and the CPU turns it aside for this row alone (rs_f).
; dr*: the rest, from the row after this one. Text pointers are given where a
; block starts and at dr*. The 400/800's list is 64 bytes after the XL/XE's.
; RDL from, to, os: the list's rows from-to, a pointer at the first and at each
; block's (the names' rows 1-8, 9-11, 12-23), os the machine's rows 9-11.
.macro RDL
	.rept :2-:1+1
	.if .r=0 .or :1+.r=9 .or :1+.r=12
	dta $42
	.if :1+.r<9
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
	.align $80
dlx	dta $70,$70,$70,$42,a(nb_tx)
	RDL 1,RLINE,nb_ox
drx	RDL [RLINE+1],23,nb_ox
	dta $41,a(dlx)
	.align $40
dl8	dta $70,$70,$70,$42,a(nb_t8)
	RDL 1,RLINE,nb_o8
dr8	RDL [RLINE+1],23,nb_o8
	dta $41,a(dl8)
	.if dl8<>dlx+$40
	.error "row.asm: the two lists are not 64 bytes apart"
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
; signature: there at all? An empty bus varies (PBCTL's bits 0-5 on 17 reads;
; 6-7 are its IRQ flags), or it reads $FF (an XL/XE's) or $D3, the address's
; high byte (a 400/800's): a PIA that answers has just been written $00 or $04.
.macro RT_PIA
	P_PIAF pi_x,pi_x,pi_b,RS_OK,RS_PIA_SELECT,RS_PIA_REGS
pi_b	ldx #16
pi_1	lda PBCTL
	eor PBCTL
	and #$3F
	bne pi_n
	dex
	bne pi_1
	lda PBCTL
	cmp #$FF
	beq pi_n
	cmp #$D3
	bne pi_x
pi_n	ldy #RS_PIA_GONE
pi_x
.endm

; RT_ANTIC: VCOUNT alone: it reaches the frame's top and wraps.
.macro RT_ANTIC
	P_ANTIC at_b
	ldy #RS_OK
	beq at_x		; (always)
at_b	ldy #RS_ANTIC_VCOUNT
at_x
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
; ANTIC: with it bad GTIA isn't judged.
.macro RT_GTIA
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
gt_x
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
cp_x
.endm

; The row. The border has the part's crumb while its test runs, so a machine
; that stops shows where; black after it.
r_go	cmp #RA_WORD
	bne rt_0
	jmp rw_b
rt_0
	.if ROW=ROW_PIA
	lda #CRUMB_PIA
	sta COLBK
	RT_PIA
	.elseif ROW=ROW_ANTIC
	lda #CRUMB_ANTIC
	sta COLBK
	RT_ANTIC
	.elseif ROW=ROW_GTIA
	lda #CRUMB_GTIA
	sta COLBK
	RT_GTIA
	.else
	lda #CRUMB_POKEY
	sta COLBK
	RT_POKEY
	.endif
	tya			; r, with no store
	ora #$80
	tax
	txs
	lda #0
	sta COLBK

; RSEND: the line out on the serial console, its 40 characters and CR LF (50 ms,
; the screen off). Which line is known only by r, and with no RAM there is no
; pointer: its page number picks one of a run of loops, one a page, X its place
; there; a line that goes on in the next page runs on into the next loop. Y
; counts. (SEROUT with POKEY out goes nowhere.)
	CONON
	tsx
	txa
	asl
	asl
	tax
	ldy rl_dl+2,x
	lda rl_dl+1,x
	tax
RSP	= [rl_dl-1]/256-r_lines/256	; (the lines' last page, from their first)
	.rept RSP+1,#
	cpy #r_lines/256+:1
	bne *+7
	ldy #40
	jmp rc_:1
	.endr
	.rept RSP+1,#
rc_:1	lda $100*:1+[r_lines&$FF00],x
	clc
	adc #$20		; (a screen code, 0-63, as ASCII)
	CONBYTE
	dey
	bne *+5
	jmp rc_x
	inx
	bne rc_:1
	.endr
rc_x	lda #13
	CONBYTE
	lda #10
	CONBYTE
	CONOFF

; RSHOW: the line in its place on the page, LOOK frames. With ANTIC bad there is
; no picture: words alone. (Asked here in every row, as nothing remembers it.)
; A frame: the list set below the screen; row 1's colour; then in the row above
; this one's, on its second scan line, ANTIC's pointer to the result's line, and
; in this row, on its second, to the rest of the list. So ANTIC has read each
; row's instruction (its first scan line) before the pointer moves.
	P_ANTIC rs_x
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
	tsx
	txa			; ($80 | r) * 4: r's fragment, all in one page
	asl
	asl
	clc
	adc #<rl_dl
	sta DLISTL
	lda #>rl_dl
	sta DLISTH
	WAITLAST RLINE
	tsx			; the colour by r's size (rows.asm)
	lda #RC_BAD
	cpx #$80+RS_BAD
	bcs rs_c
	lda #RC_CANT
	cpx #$80+RS_CANT
	bcs rs_c
	lda #RC_NONE
	cpx #$80+RS_NONE
	bcs rs_c
	lda #RC_OK
rs_c	sta WSYNC
	sta COLPF2
	sta WSYNC
	PAGEDL drx
	WAITROW [RLINE+1]
	lda #RC_TEXT
	sta COLPF2
	dey
	beq rs_x
	jmp rs_f
rs_x

; RSAY: the phrase (rows.asm's pw0, pw1 ...: a column a place, by r), on the TV,
; then again on the speaker, a word at a time: its number in A to the first word
; bank, which finds it and comes back here. The screen stays off in between.
	ldy #ROW*16
rw_0	tsx
	lda pw0-$80,x
rw_w	ldx #WORDB
	jmp XBANK
rw_b	tya			; back: the row's words are over, by a key or
	and #$0F		; by the speaker's 8th word: Y's low four bits 1,
	cmp #$0F		; asked first
	beq rw_x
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
	ldy #ROW*16+8
	bne rw_0		; (always)
rw_x
	.if ROW=ROW_POKEY
	ldx #DEADBK
	ldy #2
	.else
	ldx #ROWB+ROW+1
	lda #RA_TEST
	.endif
	jmp XBANK

r_id	:256 dta #		; r_id[n] = n: a compare with Y

	.if *>FONTAT
	.error "row.asm: the row's code runs into its font"
	.endif
	org FONTAT
	ins '../../build/dtfont.bin'
	.endif
