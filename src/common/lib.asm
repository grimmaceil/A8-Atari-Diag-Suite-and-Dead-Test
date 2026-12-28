; The library: the reporter, the text screen and the RAM
; test engine, the code the programs and their parts share.
;
; SHLIB, a one-load image (the 16k RAM tape, the 32k+ tape, the
; cartridge's RAM bank, the boot disk's RAM16): it is in the image once, in its first part
; (tape1/main.asm); the later parts (stage 2, the system tests) take its
; addresses from that part's label table (build.py writes build/shlib.asm
; from the labels between LIBBEG and LIBEND), and what differs between the
; parts is decided at run time (report.asm: SYSMODE, REDRAWV).
; NORAMT: without the RAM test engine (the system tests don't test RAM).
LIBBEG
	icl '../common/report.asm'
	icl '../common/screen.asm'
	.ifndef NORAMT
	icl '../common/ramtest.asm'
	.ifdef RAMBOARD
	icl '../tape1/ramrow.asm'	; (the RAM test's page; the includer has board.asm)
	.endif
	.ifdef XR
	.ifdef ROM			; the cartridge: in a bank of its own (cart/xrbank.asm), by XBGO (tape1/main.asm)
xcount	ldy #0
	.byte $2C
xrun0	ldy #2
	.byte $2C
xstep	ldy #4
	.byte $2C
mmu	ldy #6
	.byte $2C
ucsize	ldy #8			; (cart/undercart.asm: there too, for the room here)
	.byte $2C
undercart ldy #10
	.byte $2C
bmach	ldy #12			; (common/machine.asm: board.asm's, there for the room)
	jmp XBGO
	.else
	icl '../common/xr.asm'		; (every extra bank: the walk and the test's two passes; an XL/XE's MMU)
	.endif
	.endif
	.endif
LIBEND
