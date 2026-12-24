; The ROM phase's speech bank (romid/common.asm; build.py's RIDSPEECH,
; RIDSP): the turns' spoken phrases, with no RAM; after its code, the
; suite's "hello" as data (at the end, below). A turn's display bank
; starts its own phrase when its time is up (turn.asm's rd_n: its first
; word, Y the node after it); each word bank (speak.asm) hands Y back to the
; show bank, whose spk_n sends it on to here in the ROM phase (PACTL bit 1
; set, no RAM anywhere). That is POKEY's pass; the speaker's (Task PO: each
; phrase on POKEY, then on the console speaker) walks the same pages from
; the speaker's second bank (spkbank2.asm's sw_w, its SWPAGE), started by
; the display bank at the line's end (turn.asm's ri_h). Node Y (build.py's
; rid_speech_asm: build/
; rspeech.asm):
;   RIDN0 on          the page's (below): to bank rsw. A word (rsw a word
;                     bank, RIDWB on): its bank, with A = rsn, its entry
;                     there (wordbank.asm), and Y the next node, the one
;                     after. A line's last node (turn T, line r): T's
;                     display bank, with Y = rsn = $80 + r: the hold
;                     (turn.asm's rid_hd), the line on the screen again
;   RIDD0 + T         turn T is over (its hold's end, from its display
;                     bank): on to the next turn's first bank with Y = 0
;                     (rid_nx) and A = its number (rid_nt: a ROM turn's
;                     first bank is the go bank, the seven's one, which
;                     picks the turn by A), after the last RIDEND (the
;                     next round:
;                     the RAM test again, then the tune)
;   1                 a key without SHIFT stopped the word (node 1 says
;                     it: speak.asm, since the flow-first plan's Task 8 no
;                     PBCTL bit). Bank 1 proved (S 0): the phrase's mark
;                     out (R_TPG); a key held at the round's start (R_STUCK:
;                     a stuck or chattering one) is no press, the next
;                     round; else SPACE alone goes on to the suite
;                     (common.asm's GOON: the three ways, as the show
;                     bank's sd_ff; KBCODE keeps the key that stopped it;
;                     a key down while a turn's phrase plays is a fresh
;                     press, as its display bank starts none with one
;                     held: the flow-first plan's Task 9, review I5), and
;                     any other key the ROM phase from its first turn, no
;                     PIA bit written (RIDGO 0), as with no RAM. Bank 1
;                     not proved: the page out of the PIA, and the ROM
;                     phase from its first turn (RIDGO), as nothing goes
;                     on without bank 1; the page goes out, and RIDGO's
;                     flag in, only with the PIA's probe passing (P_PIAF;
;                     ruling F5: no write to a bad PIA), as after the last
;                     turn (rv_e).
; (0 is never sent: the show bank's phase 0.) Entered only at $A003, by
; XBANK, as every ROM-phase bank; assembled from src/deadtest on its own.
;
; The pages. A phrase's last node must say which turn and which line, so
; every line has nodes of its own: more than Y holds. They are in up to
; four pages of nodes RIDN0-255, a turn's all in one, and the page of the
; phrase now playing is, with bank 1 proved (S 0), in bank 1's page: R_TPG,
; the page + 1 (framemac.asm; ruling T12-6, task AT1: the turns talk with
; the RAM good and with the PIA bad, no PIA register asked: rv_r); with it
; not proved in the PIA (common.asm's RIDPGSET, set by the turn's display
; bank): bit 0 = PACTL bit 4 clear, bit 1 = PBCTL bit 4 clear. A node the
; page hasn't (rsw 0: never sent) ends the ROM phase (RIDEND, the page out
; of the PIA first) rather than go to bank 0. The display bank reads the
; PIA's page back before it starts a phrase (turn.asm's rd_n), so a PIA
; that isn't there or doesn't keep the bits gets no phrase, not another
; page's.
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
DDRA	= $D300			; (probe.asm's P_PIAF)
DDRB	= $D301
	icl '../../build/ridbanks.asm'
	icl '../../build/signals.asm'	; (CRUMB_OS: common.asm's RIDGO)
	icl 'romid/common.asm'
	icl 'framemac.asm'		; (RAMOK)
	icl 'probe.asm'			; (P_PIAF: the flow-first plan's Task 9)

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
	bcs rv_pg
	jmp rv_end		; (out of a branch's reach)
rv_pg	tsx			; the page: bank 1 proved, R_TPG's (the page + 1),
	beq rv_r		; no PIA asked (T12-6)
	lda PBCTL		; else the PIA's: PBCTL bit 4 clear, pages 2 and 3
	and #$10
	beq rv_23
	lda PACTL		; PACTL bit 4 clear: page 1
	and #$10
	beq rv_1
rv_0	RVPAGE 0
rv_1	RVPAGE 1
rv_23	lda PACTL
	and #$10
	beq rv_3
rv_2	RVPAGE 2
rv_3	RVPAGE 3
rv_r	ldx R_TPG
	dex
	beq rv_0
	dex
	beq rv_1
	dex
	beq rv_2
	bne rv_3
rv_w	iny			; a word: the node after it
	jmp XBANK
rv_t	SETDL DTOPAT		; turn Y - RIDD0's hold is over (turn.asm's rd_x,
				; the screen off): ANTIC at the title row alone,
				; at its one address in every display bank and
				; plain bank (build.py's DTOPAT), for the next
				; turn's first frame (a bank move from rd_x, Task
				; PO: the XL/XE display banks at their floor)
	ldx rid_nx-RIDD0,y	; the next turn
	beq rv_e
	lda rid_nt-RIDD0,y	; and its number, for its first bank
	ldy #0
	jmp XBANK
rv_e	P_PIAF rv_eg,rv_eb,rv_eb	; (after the last; or no such node: the page
rv_eg	RIDPG0			; out of the PIA first, as the show bank reads
rv_eb	RIDEND			; port A; only with its probe passing: F5)
rv_end	cpy #1
	beq rv_k
	jmp rv_t
rv_k	tsx			; a key stopped the word. Bank 1 proved: the mark
	bne rv_kp		; out (X 0),
	stx R_TPG
	lda R_STUCK		; a key held at the round's start is no press (F4):
	and #STK_KEY		; the next round, not the turns again, which a
	bne rv_eb		; chattering key would never let end
	lda KBCODE		; and SPACE alone goes on (the three ways; KBCODE
	and #$3F		; keeps the key that stopped the word, C7's own
	cmp #$21		; probe: no bus gives its $FB three reads running)
	beq rv_on
rv_1b	RIDGO 0			; any other: the turns again, no PIA bit set (the
				; PIA may be the fault: F5; rv_kp's bad way too)
rv_on	GOON			; (common.asm: by the console bank's routing)
rv_kp	P_PIAF rv_1g,rv_1b,rv_1b	; not proved: the PIA's probe (no write to a
rv_1g	RIDPG0			; bad one): the page out of the PIA,
	RIDGO			; the turns again

rid_nx	RIDNXT			; the turn list
rid_nt	RIDNTT			; (the same, as turn numbers)
	icl '../../build/rspeech.asm'	; the phrases' nodes: rsw<p>, rsn<p>

	.if RIDN0<>RIDD0+RIDTN
	.error "rspeak.asm: a turn's end node for each turn, then the words"
	.endif
RS_END				; (build.py: the room left before the "hello")

; The suite's "hello" (cart/hello.asm: build.py's hello_pak, HELLOPG pages),
; from HELLOADR (build.py's, given here and to bank 2) to this bank's end:
; data the suite's test 6 plays from low RAM with this bank in (HELLOBK =
; RIDSP; the bank-budget study's BB1: it had a bank of its own). Never run,
; and inside this bank's CRC32, as the code is.
	.if *>HELLOADR
	.error "the speech bank runs into the hello (HELLOADR)"
	.endif
	:HELLOADR-* dta $FF
RS_HELLO
	ins '../../build/hello-pak.bin'
	.if *>$BF00
	.error "the speech bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
