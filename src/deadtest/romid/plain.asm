; A plain bank of the ROM phase (the 8 Mbit cartridge; the flow-first
; plan's Task 10; build.py's RIDPLAIN: main.asm assembles one for each
; group of turns, with build/ptext.asm its lines): the plain show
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
; number in this bank, g (build/ptext.asm: the bank's turns' lines one
; after another; g = the turn's RIDPOFF + r, under 64: build.py's PLAINMAX),
; and bit 7 set for the hold. The way back:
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
; other input. A press acts as it is read (no fresh bit: Y has none free),
; and a look every 0.38 s sees a 0.5 s tap. One copy of the look a loop, its
; turns counted in Y's bits 6 and 7 (g is under 64, and the hold is which
; code runs): four turns a loop (ADC #$40 four times carries out and leaves
; Y = g), one loop for the line (pl_1), two for the hold (pl_2, pl_3). The
; look takes A and X and keeps Y. (Before, a copy of the turn and of the
; console keys' read for each of the 12: P14's count in code; the three
; ways' look, 518 bytes, has no room 12 times.)
; With POKEY out (probe.asm's P_POKEYOUT, asked at each entry: the
; POKEY-out design's D1, D2, D5, D8; ruling F14) and bank 1 not proved no
; input is read (ruling T4-8: the round loops by itself): the same line from
; its other list (pol, poh: the title, the line in row 9, and in row 22
; POKEY OUT: NO KEYS, IT LOOPS BY ITSELF), for the same counted time, with
; no look: pl_o, pl_oh. With bank 1 proved (Mike's ruling F14-2) the line
; and its looks as with POKEY there (pl_w): START or right goes on, SELECT
; or down is the next round, OPTION or up the screen off; the keyboard is
; not read (each look asks C5, P_POKEYQ and P_TIMER2, which an empty bus
; fails: lineshow.asm).
; No RAM, no stack, no zero page. The PIA: each look's P_PIAF, and with it
; passing PACTL bit 2 for port A's read and back (the plain show's old rule,
; nothing written to the PIA, gave way to the standard probe: Task 5;
; deadtest.py --static walks it); POKEY and GTIA: the probes' writes alone.
	icl 'framemac.asm'	; (SETDL; KFN, FNTABS, R_STUCK, R_STKM)
	icl 'probe.asm'		; (P_POKEYOUT; WAYS3's P_TIMER2, P_GTIA, P_POKEYQ,
				; P_PIAF)
	icl 'lineshow.asm'	; (PSON, PSTURN, WAYS3; PS_N1, PS_N2)
	.if [PS_N1<>4] .or [PS_N2<>8]
	.error "plain.asm: a loop is four turns, the line one loop, the hold two"
	.endif

; PSNEXT again: the loop's count: Y's bits 6 and 7 one up; not yet round
; (four turns), to again (a jump away); after the fourth Y is g once more.
.macro PSNEXT
	tya
	clc
	adc #$40
	tay
	bcs pn_x
	jmp :1
pn_x
.endm

pl_in	P_POKEYOUT pl_o		; POKEY out: no input but with bank 1 proved
pl_w	tya
	bpl pl_s
	jmp pl_h
pl_s	lda pll,y		; the line's list: the title, the line in row 9,
	sta DLISTL		; rows 22 and 23 its ways
	lda plh,y
	sta DLISTH
	PSON
pl_1	PSTURN
	WAYS3 pl_go,pl_end
	lda #$22		; (V: an off input down)
	bvc pl_1d
	lda #0
pl_1d	sta DMACTL
	PSNEXT pl_1
pl_r	SETDL dtop
	ldx plb,y
	lda plr,y
	ora #$40
	tay
	jmp XBANK
; The hold (Y = $80 + g): the same list, two loops (Y = g: bits 6 and 7 the
; count's), the second after dtop (no room before DTOPAT).
pl_h	and #$7F
	tay
	lda pll,y
	sta DLISTL
	lda plh,y
	sta DLISTH
	PSON
pl_2	PSTURN
	WAYS3 pl_go,pl_end
	lda #$22
	bvc pl_2d
	lda #0
pl_2d	sta DMACTL
	PSNEXT pl_2
	jmp pl_3

; dtop: the title row alone, at the display banks' dtop's address (the way
; back leaves ANTIC on it, and so does a display bank before a phrase).
	.if *>DTOPAT
	.error "the plain bank's code runs into dtop (the display banks' address: DTOPAT)"
	.endif
	org DTOPAT
dtop	dta $70,$70,$70,$42,a(scr)
	dta $41,a(dtop)

pl_end	RIDEND			; the next round (the RAM test, the tune)
pl_go	GOON			; on to the suite (bank 1 proved: FNACT)
fnk	FNTABS			; (WAYS3's tables: framemac.asm's)
fnc	= fnk+4
pl_3	PSTURN
	WAYS3 pl_go,pl_end
	lda #$22
	bvc pl_3d
	lda #0
pl_3d	sta DMACTL
	PSNEXT pl_3
pl_rh	SETDL dtop
	ldx plb,y
	lda plr,y
	ora #$C0
	tay
	jmp XBANK
; pl_o: POKEY out. Bank 1 proved (S 0): the line and its looks (pl_w). Not
; proved: pl_os, pl_oh: the line and row 22's notice, the counted time, no
; input read (no look: the POKEY-out design's D2); then as pl_r, pl_rh.
pl_o	tsx
	bne pl_on
	jmp pl_w
pl_on	tya
	bpl pl_os
	jmp pl_oh
pl_os	lda pol,y
	sta DLISTL
	lda poh,y
	sta DLISTH
	PSON
	.rept PS_N1
	PSTURN
	.endr
	jmp pl_r
pl_oh	lda pol-$80,y
	sta DLISTL
	lda poh-$80,y
	sta DLISTH
	PSON
	.rept PS_N2
	PSTURN
	.endr
	tya			; (pl_rh's Y is g)
	and #$7F
	tay
	jmp pl_rh
pl_x				; (deadtest.py --static: the code ends here)
