; The fault's code (docs/superpowers/plans/2026-12-24-one-page.md, Task 7): the beeps of the
; first bad row, on POKEY's voice 1 and the console speaker at once, the border flashing with
; each. One bank (TONEBK), for the page (page.asm) and for a round with no store (row.asm, bank
; 1's row). Every note, quiet and string comes from src/common/signals.txt (build/signals.asm,
; tools/mksignals.py's codeseq): the suite's own pitches and lengths, nothing written here.
;
; Time is the CPU's own count, no timer, no frame and no line sync, so it plays the same with
; POKEY, GTIA or ANTIC out, on what is left. The screen is off all through, as for the words
; (cd_go: whoever starts it, and at each note again):
; ANTIC then takes 9 cycles of a line's 114 (its refresh), and HALF counts the other 105. With
; no ANTIC at all nothing is taken: a code is 8% short and its speaker's pitch that much
; high. POKEY's pitch is POKEY's own.
;
; In, at $A003: A the code (CD_*: signals.asm), Y its place: the count of its short beeps, m,
; in the high four bits, and 0. A code is its own start (cs_pre: doom, a chip's marker, the
; long beeps), where Y's low four bits count the notes, and then the string m picks (cs_wt,
; cs_wh), where Y is its place itself, from $90 on. After each note: with a store the page's
; bank, PA_NOTE, which looks at the keys and comes back with A and Y as they were (S is the
; page's, the code in it); with none on here, bank 1's code, the only one such a round has.
; At the end PA_CODE, or bank 1's row for its words (RA_SAY). A store that is gone when it is
; asked for (S under $80: the page's code, not a row's $80 | r): the next round. Uses A, X, Y;
; S is never written; START, SELECT, OPTION and the sticks are looked at every period of a note
; and every 8 ms of quiet (NOTEK).
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'
	icl '../../build/rows.asm'	; (ROW_B1, RC_BAD)
	icl '../../build/signals.asm'	; (CD_*, SG_CODE_*)
	icl 'store.asm'
XBANK	= $BFF0
RA_SAY	= 2			; (row.asm's)
HALF	= 105*15700/2		; the CPU's cycles in half a second: a note's half period is HALF / its Hz
QUIET	= 128*105		; a turn of the quiet: half a unit of the table's (128 scan lines, 8.2 ms)

	opt h-f+
	org $A000
	jmp *			; $A000: never
	jmp cd_go
	rts			; $A006: the OS's init

; CWAIT cycles, nops: about that many cycles (C set: SBC #1 from 1 up never borrows), a count in
; A of turns of 2 x nops + 5, one more where the branch crosses a page, then NOPs for what is
; left: within a cycle.
.macro CWAIT
cw_t	= 2*:2+5+[[[*+2]/256]<>[[*+6+:2]/256]]
	lda #[:1-1]/cw_t
	:[:2] nop
	sbc #1
	bne *-:2-2
	:[[[:1-1]-[[:1-1]/cw_t]*cw_t]/2] nop
.endm

; CTONE hz, periods (0: 256): the speaker's side of a note: CONSOL bit 3 high for half a period,
; low for the other, which has the look at the keys in it; bits 0-2 written 0, the console
; keys' lines let go (the Altirra Hardware Reference Manual, p 436).
.macro CTONE
	ldx #:2
ct_p	lda #8
	sta CONSOL
	CWAIT HALF/:1-6,7
	lda #0
	sta CONSOL
	NOTEK
	CWAIT HALF/:1-33,7
	dex
	bne ct_p
.endm

; CNOTE kind, AUDF, AUDCTL, the speaker's Hz, units, the quiet's units (signals.asm's lines):
; kind X's note: POKEY's voice on at its pitch, the border its flash, the speaker for the
; note's length, as whole periods (over 256: twice); then the quiet (cd_q), X its half units.
.macro CNOTE
	cpx #:1
	beq *+5
	jmp cn_x
	lda #:3
	sta AUDCTL
	lda #:2
	sta AUDF1
	lda #SG_CODE_FLASH
	sta COLBK
	lda #AUD_ON
	sta AUDC1
	sec
cn_p	= [:5*256*:4+7850]/15700
	.if cn_p>256
	CTONE :4,0
	CTONE :4,cn_p-256
	.else
	CTONE :4,cn_p&255
	.endif
	ldx #2*:6
	jmp cd_q
cn_x
.endm

cd_go	ldx #0			; the screen off: the CPU's count is the clock
	stx DMACTL
	cpy #$90		; from $90 on Y is the place in the string that ends the code
	bcs cd_w
	tax			; before it, in the code's own start, 16 bytes a code
	tya
	and #$0F
	ora cd_16,x
	tax
	lda cs_pre,x
	bpl cd_k
	and #$7F		; the start is over: its table of ends, 16 bytes too, by m
	tax
	tya
	lsr
	lsr
	lsr
	lsr
	ora cd_16,x
	tax
	ldy cs_wt,x
cd_w	lda cs_wh-$90,y
	bpl cd_k
	jmp cd_x		; ($FF: the code is over)
cd_k	tax
	SG_CODE_NOTES
	jmp cd_nx		; (no such kind: never)

; The quiet after a note, X half units: the voice off (the suite's $A0) and POKEY's clocks as
; everything else has them, the border the fault's own again, the speaker left low.
cd_q	lda #AUD_OFF
	sta AUDC1
	lda #RC_BAD
	sta COLBK
	lda #0
	sta AUDCTL
	txa
	beq cd_nx
cq_1	NOTEK
	CWAIT QUIET-27,24
	dex
	bne cq_1
cd_nx	iny
	TOPAGE PA_NOTE		; (a store: its page looks at the keys, and comes back here)
	tsx
	bpl cd_r		; (the page's code, and its store is gone)
	lda #CD_B1		; none: the code is bank 1's
	jmp cd_go

cd_x	TOPAGE PA_CODE		; over: the page's phrases; with no store bank 1's row's words
	tsx
	bmi *+7
cd_r	ldx #DEADBK
	jmp XBANK
	ldx #ROWB+ROW_B1
	lda #RA_SAY
	jmp XBANK

st_m	dta $A9,$3C,$E6,$51	; (store.asm's mark)
cd_16	dta 0,16,32,48,64,80,96,112,128	; (by the code, CD_*: nine; by a table of ends: eight at most)
cs_pre	SG_CODE_PRE
cs_wt	SG_CODE_WT
cs_wh	SG_CODE_WH
	.if CD_B1
	.error "code.asm: row.asm starts bank 1's code as 0"
	.endif
	.if *>$BF00
	.error "code.asm: over the bank"
	.endif
