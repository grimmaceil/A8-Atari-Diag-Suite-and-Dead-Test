; build/rows.asm's blocks alone, at a bank's place: build.py's rowproof assembles
; them on every build, deadtest.py's op-rows-asm reads the bytes. In no image.
	opt h-f+
	org $A000
	icl '../../build/rows.asm'
