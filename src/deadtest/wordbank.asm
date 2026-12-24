; A word bank (the 8 Mbit cartridge's spoken results): the word player
; (speak.asm), this bank's entries and its words' pages (build/wbank.asm,
; written for each bank by build.py's word_layout: the words packed into
; the banks one after another, a word that doesn't fit going on in the
; next bank). Entered only at $A003, by XBANK, with A = the entry, Y = the
; phrase's next node (kept) and no RAM: the show bank's spk_n, the ROM
; phase's speech bank (romid/rspeak.asm) and a turn's display bank
; (romid/turn.asm) send a word's bank and entry (build/speech.asm,
; build/rspeech.asm, build/rtext.asm); a word bank sends on a word that
; goes on in the next; SPKBK2's speaker walk (spkbank2.asm) and a turn's
; display bank send a word's speaker entry ($80 + n: speak.asm's two
; passes). Assembled from src/deadtest on its own, as the speech bank: no
; cold start, no font. build.py gives DEADBK, SPKBK2 (the banks a word
; goes back to), NPNODE and SN_KNP; for the row banks' way in and out, ROWB
; alone (speak.asm: until Task 3 build.py's rowproof).
	icl '../common/hw.asm'
	icl 'probe.asm'		; (P_POKEYOUT: WSTART's out rule; macros alone)
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
SPK_SW	= $63			; (framemac.asm's, which the word banks don't
				; include: a speaker's word is over, sp_bs)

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
