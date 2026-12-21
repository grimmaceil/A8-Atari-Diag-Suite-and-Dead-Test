; A plain bank of the ROM phase (the 8 Mbit cartridge; the flow-first
; plan's Task 10; build.py's plain_banks: main.asm assembles one for each
; PLN of the turns' lines, with build/ptext.asm its lines): the plain show
; (lineshow.asm; docs/superpowers/specs/2026-11-27-deadtest-more-design.md,
; "The two ways to show a line"). A turn's display bank (romid/turn.asm's
; rs_pl) comes here when its clock probe fails (ANTIC's frame clock or
; POKEY's timer out) or its kernel's heartbeat misses: the title row and
; the turn's line, from a display list in ROM that ANTIC runs by itself
; (no frame kernel, no VCOUNT, no WSYNC, no POKEY), for a time the CPU
; counts; with no ANTIC nothing is drawn and the time still ends. Then
; back to the display bank, which speaks the line or holds it, and goes on.
; The display banks have no room for it (an XL/XE turn's: 1.1K free), and
; cartridge banks are free: so banks of its own, with their own copy of
; the lines.
;
; Entered only at $A003 (main.asm's phase), by XBANK, with Y = the line's
; number in this bank, g (build/ptext.asm: PLN lines a bank, the turns' one
; after another; under 16), and bit 7 set for the hold. The way back:
;   Y = g         the line for PS_N1 outer turns (~1.5 s), then the turn's
;                 display bank (plb,g) with Y = $40 + r (plr,g)
;   Y = $80 + g   the hold: PS_N2 outer turns (~3 s), then the display bank
;                 with Y = $C0 + r
; Before the way back ANTIC is put on dtop, the title row alone: the list
; at the same address here as in every display bank (build.py's DTOPAT),
; so the screen never shows another bank's bytes as a display list. The
; border is as the display bank set it (the status, red).
; The time is counted in outer turns (lineshow.asm's PSTURN, 0.38 s), and
; after each a look at the three ways (WAYS3: the three-ways plan's Task 5;
; ruling R-3W): START, SPACE or a stick's right on to the suite with bank 1
; proved (pl_go: common.asm's GOON), never without it; SELECT, T or down the
; next round (pl_end: RIDEND); OPTION, F or up the screen off while held; no
; other input. A press acts as it is read (no fresh bit: nothing is kept
; across a look but Y), and a look every 0.38 s sees a 0.5 s tap. One copy
; of the look, its turns counted in Y's bits 4-7 (PSNEXT), which start as
; the entry's: 0 for the line, four turns to 4; 8 (bit 7, the hold) for the
; hold, eight turns to the carry. The look takes A and X and keeps Y.
; (Before, a copy of the turn and of the console keys' read for each of the
; 12: P14's count in code; the three ways' look, 518 bytes, has no room 12
; times.)
; The rows under the line name only the ways read (rulings T4-2 and T5-2),
; as a turn's kernel screen's. ANTIC runs the list by itself here, so no row
; can be picked a frame: every line has a list for each set of ways
; (build.py's PLAINSETS), and the set is picked once, at the entry (pl_k to
; pl_set: the look's own probes and rules, their answers in Y's bits 4-6,
; free there; no RAM): the keyboard (P_POKEYQ and P_TIMER2: C5; bit 6), the
; console keys (P_GTIA; bit 5), a stick (P_PIAF; bit 4), each not with its
; group held at the round's start (R_STUCK, R_STKM, bank 1 proved), and
; bank 1 proved (S 0: 8 more: a go-on way is named only then, else NO GO
; (BANK 1)). A chip that fails between the pick and a look is not read at
; that look; its ways stay named until the next entry (twice a turn).
; With POKEY out (probe.asm's P_POKEYOUT, asked at each entry: the
; POKEY-out design's D1, D2, D5, D8; ruling F14) and bank 1 not proved no
; input is read (ruling T4-8: the round loops by itself): the line with
; POKEY OUT: NO KEYS, IT LOOPS BY ITSELF under it (set 16), for the same
; counted time, with no look: pl_o, pl_q. With bank 1 proved (Mike's ruling
; F14-2) the line and its looks as with POKEY there, the keyboard not read
; (each look asks C5, which an empty bus fails: lineshow.asm) and not picked
; (V carries "POKEY out" over the pick: P_GTIA, P_PIAF and the rest keep
; it): START or right goes on, SELECT or down is the next round, OPTION or
; up the screen off; with the console keys and a stick both read the rows
; say POKEY OUT: START/right=GO ON (set 17), else the set's own.
; No RAM, no stack, no zero page. The PIA: the pick's and each look's
; P_PIAF, and with it passing PACTL bit 2 for port A's read and back (the
; plain show's old rule, nothing written to the PIA, gave way to the
; standard probe: Task 5; deadtest.py --static walks it); POKEY and GTIA:
; the probes' writes alone.
	icl 'framemac.asm'	; (SETDL; KFN, FNTABS, R_STUCK, R_STKM)
	icl 'probe.asm'		; (P_POKEYOUT, P_TIMER2, P_GTIA, P_POKEYQ, P_PIAF)
	icl 'lineshow.asm'	; (PSON, PSTURN, WAYS3; PS_N1, PS_N2)
	.if [PS_N1<>4] .or [PS_N2<>8] .or [PLN>16]
	.error "plain.asm: the count in Y: the line 0 to 4, the hold 8 to 16, the line's number under 16"
	.endif

; PSNEXT again: the count, Y's bits 4-7, one up: the hold's eighth turn
; (8 to 16: the carry) to pl_rh, the line's fourth (0 to 4) to pl_r, else to
; again.
.macro PSNEXT
	tya
	clc
	adc #$10
	tay
	bcc pn_1
	jmp pl_rh
pn_1	and #$F0
	cmp #$40
	bne pn_2
	jmp pl_r
pn_2	jmp :1
.endm

pl_in	P_POKEYOUT pl_o		; POKEY out: no key; no input but with bank 1 proved
	P_POKEYQ pl_k		; the keyboard read (C5)?
	P_TIMER2 pl_k
	tsx
	bne pl_k1
	lda R_STUCK
	and #STK_KEY
	bne pl_k
pl_k1	tya
	ora #$40
	tay
pl_k	clv			; (V: POKEY out, pl_o's; P_TIMER2's SBC took it)
pl_c	P_GTIA pl_t		; the console keys?
	tsx
	bne pl_c1
	lda R_STUCK
	and #STK_CON
	bne pl_t
pl_c1	tya
	ora #$20
	tay
pl_t	P_PIAF pl_t0,pl_set,pl_set	; a stick?
pl_t0	tsx
	bne pl_t1
	lda R_STKM
	eor #$FF
	beq pl_set		; (both held)
pl_t1	tya
	ora #$10
	tay
pl_set	tya			; A: the set (build.py's PLAINSETS): the three bits,
	lsr			; and 8 with bank 1 proved
	lsr
	lsr
	lsr
	and #7
	tsx			; (A kept)
	bne pl_s1
	ora #8
pl_s1	tax
	tya			; (the bits out: Y's 4-7 are the count's from here)
	and #$8F
	tay
	bvc pl_s2
	cpx #11			; POKEY out, the console keys and a stick read: its
	bne pl_s2		; own rows
	jmp pl_so
pl_s2	and #$0F		; the list: set X's, line g's
	clc
	adc plset,x
	tax
	lda pll,x
	sta DLISTL
	lda plh,x
	sta DLISTH
pl_on	PSON
pl_1	PSTURN
	WAYS3 pl_go,pl_end
	lda #$22		; (V: an off input down)
	bvc pl_1d
	lda #0
pl_1d	sta DMACTL
	PSNEXT pl_1
pl_r	tya			; the line's time is up (Y: g, the count 4)
	and #$0F
	tay
	SETDL dtop
	ldx plb,y
	lda plr,y
	ora #$40
	tay
	jmp XBANK
pl_so	and #$0F		; (set 17)
	tax
	lda plol,x
	sta DLISTL
	lda ploh,x
	sta DLISTH
	jmp pl_on

pl_rh	SETDL dtop		; the hold's time is up (Y: g)
	ldx plb,y
	lda plr,y
	ora #$C0
	tay
	jmp XBANK
pl_end	RIDEND			; the next round (the RAM test, the tune)
pl_go	GOON			; on to the suite (bank 1 proved: FNACT)
fnk	FNTABS			; (WAYS3's tables: framemac.asm's)
fnc	= fnk+4
; pl_o: POKEY out. Bank 1 proved (S 0): the pick from the console keys on,
; V set. Not proved: set 16, the notice, and the counted time with no look
; (no input read: the POKEY-out design's D2).
pl_o	tsx
	bne pl_on2
	bit dtop		; (V 1: dtop's first byte, $70)
	jmp pl_c
pl_on2	tya
	and #$0F
	tax
	lda plnl,x
	sta DLISTL
	lda plnh,x
	sta DLISTH
	PSON
pl_q	PSTURN
	PSNEXT pl_q
pl_x				; (deadtest.py --static: the code ends here)

; dtop: the title row alone, at the display banks' dtop's address (the way
; back leaves ANTIC on it, and so does a display bank before a phrase).
	.if *>DTOPAT
	.error "the plain bank's code runs into dtop (the display banks' address: DTOPAT)"
	.endif
	org DTOPAT
dtop	dta $70,$70,$70,$42,a(scr)
	dta $41,a(dtop)

