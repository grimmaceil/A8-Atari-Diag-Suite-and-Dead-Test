; What only the checks read, in no image; build.py's rowproof assembles it on every
; build: build/rows.asm's blocks alone, at a bank's place (op-rows-asm); with BOARD
; build/board.asm, for the screens it is given, and build/machines.asm (op-board-asm).
	opt h-f+
	org $A000
r_lines
	.ifdef BOARD
ARB	= $5C
	icl '../../build/results.asm'
	icl '../../build/board.asm'
	icl '../../build/machines.asm'
	.else
	icl '../../build/rows.asm'
	.endif
