; What only the checks read, in no image; build.py's rowproof assembles it on every
; build: build/rows.asm's blocks alone, at a bank's place (op-rows-asm).
	opt h-f+
	org $A000
r_lines
	icl '../../build/signals.asm'
	icl '../../build/rows.asm'
