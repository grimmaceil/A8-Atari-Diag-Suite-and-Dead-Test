; inset: a tape's or disk's INOK (vars.asm; the flow-first plan's Task 19,
; the cartridge's inboot's way), from boot.asm after its PIA check, before
; detect (the PAL flag) and anything that reads an input; and from the
; boot disk's menu piece at its power-on start on an 8K machine, whose RAM8
; has no room (system/main.asm). Bit 0 the keyboard (POKEY loaded this
; image, so it answers: no probe), bit 2 the sticks (the PIA: PIABAD 0,
; piachk's, where the image has it), bit 1 GTIA's console port (probe.asm's
; P_GTIA: its lines pulled low read 0, let go one comes up; a GTIA that
; isn't there reads the bus: the flow-first plan's Task 13). Then the
; groups held now (insamp.asm: the sample and the friendly warning). Uses
; A, X, Y, INB and MTMP.
inset	ldy #5
	.ifdef PIACHK
	lda PIABAD
	beq is_g
	ldy #1
is_g
	.endif
	P_GTIA is_t
	iny
	iny
is_t	sty INOK
	icl '../common/insamp.asm'	; (ends with rts)
