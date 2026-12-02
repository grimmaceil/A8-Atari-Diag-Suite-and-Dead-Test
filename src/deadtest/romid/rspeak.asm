; The ROM phase's speech bank (romid/common.asm; build.py's RIDSPEECH,
; RIDSP): the turns' spoken phrases, with no RAM. A turn's display bank
; starts its own phrase when its time is up (turn.asm's rd_n: its first
; word, Y the node after it); each word bank (speak.asm) hands Y back to the
; show bank, whose spk_n sends it on to here in the ROM phase (PACTL bit 1
; set, no RAM anywhere). Node Y (build.py's rid_speech_asm: build/
; rspeech.asm):
;   RIDN0 on          the page's (below): to bank rsw. A word (rsw a word
;                     bank, RIDWB on): its bank, with A = rsn, its entry
;                     there (wordbank.asm), and Y the next node, the one
;                     after. A line's last node (turn T, line r): T's
;                     display bank, with Y = rsn = $80 + r: the hold
;                     (turn.asm's rid_hd), the line on the screen again
;   RIDD0 + T         turn T is over (its hold's end, from its display
;                     bank): on to the next turn's first bank with Y = 0
;                     (rid_nx), after the last RIDEND (the next round:
;                     the RAM test again, then the tune)
;   1                 a key (keyboard, START or fire) stopped the word: PBCTL
;                     bit 1 (speak.asm's "a key stopped it") cleared, the
;                     page out of the PIA, and the ROM phase from its first
;                     turn (RIDGO), as nothing goes on with no RAM
; (0 is never sent: the show bank's phase 0.) Entered only at $A003, by
; XBANK, as every ROM-phase bank; assembled from src/deadtest on its own.
;
; The pages. A phrase's last node must say which turn and which line, so
; every line has nodes of its own: more than Y holds. They are in up to
; four pages of nodes RIDN0-255, a turn's all in one, and the page of the
; phrase now playing is in the PIA (common.asm's RIDPGSET, set by the
; turn's display bank): bit 0 = PACTL bit 4 clear, bit 1 = PBCTL bit 4
; clear. A node the page hasn't (rsw 0: never sent) ends the ROM phase
; (RIDEND, the page out of the PIA first) rather than go to bank 0. The
; display bank reads the page back before it starts a phrase (turn.asm's
; rd_n), so a PIA that isn't there or doesn't keep the bits gets no
; phrase, not another page's.
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
	icl '../../build/ridbanks.asm'
	icl '../../build/signals.asm'	; (CRUMB_OS: common.asm's RIDGO)
	icl 'romid/common.asm'

; RVPAGE p: node Y of page p: to its bank: a word's (the last banks),
; A its entry and Y the next node; or the line's display bank for its
; hold, Y its rsn.
.macro RVPAGE
	ldx rsw:1,y
	beq rv_e		; (no such node)
	lda rsn:1,y
	cpx #RIDWB
	bcs rv_w
	tay
	jmp XBANK
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp rv_go		; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

rv_go	cpy #RIDN0
	bcc rv_end
	lda PBCTL		; the page: PBCTL bit 4 clear, pages 2 and 3
	and #$10
	beq rv_23
	lda PACTL		; PACTL bit 4 clear: page 1
	and #$10
	beq rv_1
	RVPAGE 0
rv_1	RVPAGE 1
rv_23	lda PACTL
	and #$10
	beq rv_3
	RVPAGE 2
rv_3	RVPAGE 3
rv_w	iny			; a word: the node after it
	jmp XBANK
rv_end	cpy #1
	bne rv_t
	lda PBCTL		; a key stopped the word: the flag cleared (bit 0,
	and #$FD		; the stack's result, kept) and the page out of
	ora #$10		; the PIA (as RIDPG0), the turns again
	sta PBCTL
	lda PACTL
	ora #$10
	sta PACTL
	RIDGO
rv_t	ldx rid_nx-RIDD0,y	; turn Y - RIDD0's phrase is over: the next turn
	beq rv_e
	ldy #0
	jmp XBANK
rv_e	RIDPG0			; (after the last; or no such node: the page out
	RIDEND			; of the PIA first, as the show bank reads port A)

rid_nx	RIDNXT			; the turn list
	icl '../../build/rspeech.asm'	; the phrases' nodes: rsw<p>, rsn<p>

	.if RIDN0<>RIDD0+RIDTN
	.error "rspeak.asm: a turn's end node for each turn, then the words"
	.endif
	.if *>$BF00
	.error "the speech bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
