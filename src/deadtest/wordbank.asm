; A word bank (the 8 Mbit cartridge's spoken results): the word player
; (speak.asm), this bank's entries and its words' pages (build/wbank.asm,
; written for each bank by build.py's word_layout: the words packed into
; the banks one after another, a word that doesn't fit going on in the
; next bank). Entered only at $A003, by XBANK, with A = the entry, Y = the
; phrase's next node (kept) and no RAM: the show bank's spk_n, the ROM
; phase's speech bank (romid/rspeak.asm) and a turn's display bank
; (romid/turn.asm) send a word's bank and entry (build/speech.asm,
; build/rspeech.asm, build/rtext.asm); a word bank sends on a word that
; goes on in the next. Assembled from src/deadtest on its own, as the
; speech bank: no cold start, no font.
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp wgo			; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

	icl 'speak.asm'
	icl '../../build/wbank.asm'	; wgo, the entries, WDATA and the pages

	.if *>$BF00
	.error "the word bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
