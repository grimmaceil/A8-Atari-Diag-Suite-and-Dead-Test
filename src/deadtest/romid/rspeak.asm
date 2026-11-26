; The ROM phase's speech bank (romid/common.asm; build.py's RIDSPEECH,
; RIDSP): the turns' spoken phrases, with no RAM. A turn's display bank
; starts its own phrase when its time is up (turn.asm's rd_n: its first
; word, Y the node after it); each word bank (speak.asm) hands Y back to the
; show bank, whose spk_n sends it on to here in the ROM phase (PACTL bit 1
; set, no RAM anywhere). Node Y (build.py's rid_speech_asm: build/
; rspeech.asm, one node space for both machines):
;   RIDN0 on          a word: to its bank (rsw), Y the next node (rsn)
;   RIDD0 + T         turn T's phrase is over: on to the next turn's first
;                     bank with Y = 0 (rid_nx), after the last RIDEND (the
;                     tune again)
;   1                 a key (keyboard, START or fire) stopped the word: PBCTL
;                     bit 1 (speak.asm's "a key stopped it") cleared, and the
;                     ROM phase from its first turn (RIDGO), as nothing goes
;                     on with no RAM
; (0 is never sent: the show bank's phase 0.) Entered only at $A003, by
; XBANK, as every ROM-phase bank; assembled from src/deadtest on its own.
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
	icl '../../build/ridbanks.asm'
	icl 'romid/common.asm'

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp rv_go		; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

rv_go	cpy #RIDN0
	bcc rv_end
	lda rsw,y		; a word: its bank, Y the next node
	tax
	lda rsn,y
	tay
	jmp XBANK
rv_end	cpy #1
	bne rv_t
	lda PBCTL		; a key stopped the word: the flag cleared (bit 0,
	and #$FD		; the stack's result, kept), the turns again
	sta PBCTL
	RIDGO
rv_t	ldx rid_nx-RIDD0,y	; turn Y - RIDD0's phrase is over: the next turn
	beq rv_e
	ldy #0
	jmp XBANK
rv_e	RIDEND			; (after the last)

rid_nx	RIDNXT			; the turn list
	icl 'romcrc8.asm'	; (MACHINE's crc8t and C8FL_C0: RIDGO)
	icl '../../build/rspeech.asm'	; the phrases' nodes: rsw, rsn

	.if RIDN0<>RIDD0+RIDTN
	.error "rspeak.asm: a turn's end node for each turn, then the words"
	.endif
	.if *>$BF00
	.error "the speech bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
