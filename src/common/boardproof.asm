; What only the checks run, in no image (build.py's boardproof; op-suite-board): the suite's
; printer, board.asm, with the screens it is given, over a real bank's waits.
	icl 'hw.asm'
	icl 'vars.asm'
	icl 'faults.asm'
	icl 'defs.asm'
ARB	= AR_UP
BSS	= $0800
	opt h-
	org $4000
	icl 'screen.asm'
	icl 'board.asm'
