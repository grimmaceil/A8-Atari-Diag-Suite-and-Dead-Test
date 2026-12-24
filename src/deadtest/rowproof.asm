; What only the checks read, in no image; build.py's rowproof assembles it on every
; build. With BUILT: row.asm as a RAM row's three banks (Task 4 writes their tests),
; its test here only the mask it is given in Y, so op-line-index drives the engine
; over all 256. Without: build/rows.asm's blocks alone, at a bank's place (op-rows-asm).
	.ifdef BUILT
	.macro RT_B2
	tya
	RPART
	.endm
	.macro RT_OD8
	ldx #0
	ldy #RS_OK
	.endm
	.macro RT_XOS
	ldx #0
	ldy #RS_OK
	.endm
	icl 'row.asm'
	.else
	opt h-f+
	org $A000
r_lines
	icl '../../build/signals.asm'
	icl '../../build/rows.asm'
	.endif
