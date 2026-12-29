; The cartridge's bank for the extra banks and the MMU (XRBK, between test 7's bank and the menu's: build.py's
; build_car): common/xr.asm, the count of every extra bank, their short test and an XL/XE's MMU test, which bank
; 0, the RAM test's, has no room for (its 18 bytes left against 700: the bank-budget's way, a bank of its own;
; banks are free). Bank 0 comes here by its XBGO at $A006 with Y the entry (xb_t's), and this bank has the call
; and the way back at the next addresses: a bank is picked by the address written, the next instruction comes
; from the new bank. A, X, Y and the flags go back as the entry left them. The test of the RAM under the
; cartridge (undercart.asm) is here too, for the room: 44 bytes are left in bank 0 with it out. The RAM test's page is up meanwhile:
; its font is here too, at the address bank 0's is (SFONT, characters 0-63, and at SFONTX the keys' arrows), as test 2's
; bank has it for the chips' probes; the line 13's progress is written by this bank's own screen.asm.
; Everything else is RAM's: the results page (BSS, $0800), the board's results in page 3, xr.asm's copy in page 6.
	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/defs.asm'
SFONTIN	= 1
CARTOFF	= $D580			; (romsum.asm's: the cartridge off)
	opt h-f+
	org $A000
	jmp $BFE0		; (cold, warm: never; the tail's way to bank 0's start)
	jmp $BFE0
	sta $D500+XRBK		; (XBGO: bank 0's, never run from here)
	jsr xb_do
	sta $D500		; bank 0 back: its rts follows
xb_do	lda xb_t+1,y
	pha
	lda xb_t,y
	pha
	rts
xb_t	.word xcount-1,xrun0-1,xstep-1,mmu-1,ucsize-1,undercart-1,bmach-1
	.if xb_do<>$A00F
	.error "xrbank: XBGO's ten bytes are bank 0's too (tape1/main.asm)"
	.endif
	icl '../common/screen.asm'
	icl '../common/xr.asm'
	icl '../common/ramat.asm'
	icl '../common/machine.asm'	; (the machine and its RAM at the right of the page's row 22: the same)
	icl 'undercart.asm'		; (the RAM under the cartridge: here too, for bank 0's room)
CODEEND
	.if *>SFONT
	.error "the extra banks' bank runs into its font (SFONT)"
	.endif
	org SFONT
	ins '../../build/sfont.bin',0,$200
	ins '../../build/sfont.bin',+$2E0,$20	; and the keys' arrows, $40-$43, as bank 0's
BSS	= $0800
