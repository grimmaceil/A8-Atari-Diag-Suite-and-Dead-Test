; A word bank (the 8 Mbit cartridge's spoken results): the word player
; (speak.asm), this bank's entries and its words' pages (build/wbank.asm,
; written for each bank by build.py's word_layout: the words packed into
; the banks one after another, a word that doesn't fit going on in the
; next bank). Entered only at $A003, by XBANK; no RAM, no font. build.py gives ROWB, the
; first row's bank: a word goes back to its row's.
	icl '../common/hw.asm'
	icl 'store.asm'		; (SB_KC, SB_KP)
XBANK	= $BFF0			; the tail's bank switch (mkcar.py)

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
