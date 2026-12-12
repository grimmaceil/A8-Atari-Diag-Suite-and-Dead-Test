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
; after another; g = the turn's RIDPOFF + r, under 128), and bit 7 set for
; the hold. Y is kept all through (A and X count the time); the way back:
;   Y = g         the line for PS_N1 outer turns (~1.5 s), then the turn's
;                 display bank (plb,g) with Y = $40 + r (plr,g)
;   Y = $80 + g   the hold: PS_N2 outer turns (~3 s), then the display bank
;                 with Y = $C0 + r
; Before the way back ANTIC is put on dtop, the title row alone: the list
; at the same address here as in every display bank (build.py's DTOPAT),
; so the screen never shows another bank's bytes as a display list. The
; border is as the display bank set it (the status, red).
; The keys (PS_KEYS, after each outer turn): SELECT, the round again
; (RIDEND); OPTION, the screen off while held.
; No RAM, no stack, no zero page; nothing written to the PIA or POKEY
; (deadtest.py --static walks it).
	icl 'framemac.asm'	; (SETDL)
	icl 'lineshow.asm'	; (PSON, PSTURN, PS_KEYS; PS_N1, PS_N2)

pl_in	tya
	bpl pl_s
	jmp pl_h
pl_s	lda pll,y		; the line's list: the title, the line in row 9
	sta DLISTL
	lda plh,y
	sta DLISTH
	PSON
	.rept PS_N1
	PSTURN
	PS_KEYS pl_end
	.endr
	SETDL dtop
	ldx plb,y
	lda plr,y
	ora #$40
	tay
	jmp XBANK
pl_h	lda pll-$80,y		; the hold: the same list
	sta DLISTL
	lda plh-$80,y
	sta DLISTH
	PSON
	.rept PS_N2
	PSTURN
	PS_KEYS pl_end
	.endr
	SETDL dtop
	ldx plb-$80,y
	lda plr-$80,y
	ora #$C0
	tay
	jmp XBANK
pl_end	RIDEND			; SELECT: the next round (the RAM test, the tune)
pl_x				; (deadtest.py --static: the code ends here)

; dtop: the title row alone, at the display banks' dtop's address (the way
; back leaves ANTIC on it, and so does a display bank before a phrase).
	.if *>DTOPAT
	.error "the plain bank's code runs into dtop (the display banks' address: DTOPAT)"
	.endif
	org DTOPAT
dtop	dta $70,$70,$70,$42,a(scr)
	dta $41,a(dtop)
