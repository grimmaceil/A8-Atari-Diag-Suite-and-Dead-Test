; The speaker's second bank (SPKBK2, the 8 Mbit cartridge: build.py puts it
; after SPKNPBK, build/ridbanks.asm's number): the end of the speaker's
; round (SPKBK, spkbank.asm), in a bank of its own (the flow-first plan's
; Task 12, ruling T11-2: SPKBK's 1K floor stands for new work, so its
; code's end moved here, a bank move), and with POKEY out the fault's words
; there first, on the console speaker alone (Task 12, F7). Entered only at
; $A003, by XBANK, with the screen off (no display list here), from:
;   Y = 0   SPKBK's spk_end, past the code's end (its three pauses in it),
;           or its second pause with no RAM anywhere (sk_p2);
;   Y = 1   the show bank's spdone after a phrase whose POKEY timer failed,
;           a RAM page good (sd_nt: the words above, or POKEY's voice at
;           SPKBK's first pause with its timer 4 dead, or POKEY's timer
;           lost while the show bank's words played).
; And since the flow-first plan's Task 13 (ruling T11-5: a bank move, out of
; the show bank to give it room; A as XBANK keeps it, 0 from the two above):
;   A = SPK_PICK   a fault's phrase, picked here (spkf.asm): the show
;           bank's first pause (sk_pf, Y its state) and its sh_ovp, and
;           SPKBK's first pause (sk_go, Y 0); POKEY out's at the code's end
;           comes here from s2_v;
;   A = SPK_SHOW   the show bank's round-start probes (show, Y 0).
; Then by the out rule (probe.asm's P_POKEYOUT, asked here, kept nowhere:
; the POKEY-out design's D1):
;   - POKEY out, Y = 0: its words first, if ANTIC's line sync paces them
;     (P_WSYNC: the voice probe with POKEY out, call C6): the show bank's
;     phase 0 with A = SPK_PICK (its spkf: the fault's phrase from the
;     results, through the console bank, which sends nothing with POKEY
;     out), or SPK_OV in an over-voltage round ("check the power supply"
;     first: Mike's D1, ruling T11-1). They play on POKEY's voice and the
;     speaker (speak.asm), so with POKEY out on the speaker alone; the show
;     bank's spdone finds POKEY's timer out (P_TIMER) and comes back here
;     with Y = 1 (no RAM anywhere: straight to the ROM phase, its rid_go).
;     Here, at the code's end, not at its first pause as POKEY's voice
;     speaks (sk_pa): so that the code's pauses stay as they were (with no
;     RAM in an over-voltage round the RAM's screen, Task D1), and the
;     voice is asked in one place.
;   - POKEY out (after its words, or with no line sync): the ROM phase's
;     turns after the code (sq_eo), with the RAM good too (F14); their
;     lines are spoken too, on the speaker (romid/turn.asm's rd_v).
;   - POKEY there, a part of it bad (its timer 4 dead, say): with no RAM
;     anywhere the turns too, as the show bank's fault with no RAM goes to
;     them (show.asm's rid_go; the specific-diagnoses plan's Task D2, so
;     that POKEY's turn names the part with no RAM); else the next round
;     (main.asm's round: the RAM test again).
; (In SPKBK the end had a pass's three pauses too: since FX1's guard,
; spkbank.asm's spk_loop, the speaker's round is always a fault, and the
; show bank's pass whose timer failed in its words went to the next round
; already, as it does here: so no pass way.)
; No stack, no zero page, and no RAM but OVERVOLT's look at stage A's
; R_ROMBAD and R_UNST with bank 1 proved (deadtest.py --static walks it).
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
DDRA	= $D300			; (the store: framemac.asm's B1MASK-B3MASK;
DDRB	= $D301			; probe.asm's P_PIAF)
	icl '../../build/ridbanks.asm'
	icl '../../build/signals.asm'	; (CRUMB_OS: common.asm's RIDGO)
	icl 'romid/common.asm'		; (RIDGO)
	icl 'framemac.asm'		; (B1MASK-B3MASK, OVERVOLT, SPK_PICK, SPK_OV)
	icl 'probe.asm'			; (P_POKEYOUT, P_WSYNC, P_PIAF)

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp s2_go		; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

s2_go	cmp #SPK_PICK		; A SPK_PICK: a fault's phrase (spkf, below: the
	bne s2_s		; flow-first plan's Task 13, out of the show bank)
	jmp spkf
s2_s	cmp #SPK_P1		; A SPK_P1: the speaker's bank's first pause (sk_p1n,
	beq s2_1		; Y its state): POKEY's voice there, and its line
	jmp s2_h		; clock (timers 1+2: the turns' voice probe,
s2_1	P_POKEY0 s2_nv
	P_LINE s2_nv		; romid/turn.asm): the fault's phrase (its timer 4
	OVERVOLT s2_ov,1	; dead, say), over-voltage's "check the power supply"
	ldy #0			; first (D1, ruling T11-1); else the phrase alone,
	jmp spkf		; picked here (Y 0: the START-released bit not carried)
s2_nv	OVERVOLT s2_nvo,1	; no voice: back to the pause (Y as it came), the
	lda #SPK_NV		; screen chosen again in an over-voltage round
	bne s2_nb
s2_nvo	lda #SPK_NVO
s2_nb	ldx #SPKBK
	jmp XBANK
s2_h	cmp #SPK_SHOW		; A SPK_SHOW: the show bank's round-start probes
	beq s2_p		; (show.asm's show; framemac.asm: Task 13, out of the
	jmp s2_g		; show bank): POKEY there, its timer (timers 3+4)
s2_p	P_POKEY0 s2_spk
	P_TIMER s2_spk		; and its timer 2 (the tune's heartbeat, HBEAT: with
	P_TIMER2 s2_spk		; it dead every look would miss, the flow-first
	lda #SPK_TUNE		; plan's Task 11): all pass, back to the show bank,
	ldy #0			; its tune (main.asm's phase: sh_tune)
	ldx #DEADBK+1
	jmp XBANK
s2_spk	ldy #0			; one fails: the speaker's round (spkbank.asm, SPKBK:
	ldx #SPKBK		; show.asm's sh_spk), from its start
	jmp XBANK
s2_g	P_POKEYOUT s2_o		; POKEY out: below
	B1MASK			; POKEY there: no RAM anywhere, the turns too
	beq sq_rd
	B2MASK
	beq sq_rd
	B3MASK
	beq sq_rd
	jmp sq_eo
sq_rd	ldx #DEADBK		; a RAM page passed: the next round
	ldy #0
	jmp XBANK
s2_o	cpy #0			; POKEY out: after its words (Y 1), the turns
	beq s2_v
	jmp sq_eo
s2_v	P_WSYNC sq_eo		; the code's end: its words, if the line sync paces
	OVERVOLT s2_ov,1	; them (over-voltage: "check the power supply" first)
	ldy #0			; (the phrase alone: picked here, spkf)
	jmp spkf
s2_ov	lda #SPK_OV
	ldy #0
	ldx #DEADBK+1
	jmp XBANK

; sq_eo: the ROM phase's turns (the POKEY-out design: one test a screen, on
; the plain show, by itself). Each turn's display bank finds POKEY's timer
; out (or its timer 4 dead) and goes to its plain bank, which asks
; P_POKEYOUT again and reads no input with POKEY out; after the last turn
; the next round (RIDEND), never the suite. Only with the PIA good
; (P_PIAF): RIDGO and the turns keep flags in it, and a bad-PIA round keeps
; none there (F5): then the next round. (The bad-PIA round's speaker,
; SPKNPBK, keeps its own end: spkbank.asm with NOPIA.)
sq_eo	P_PIAF rid_go,sq_rd,sq_rd
rid_go	RIDGO

	icl 'spkf.asm'		; (spkf, spk_c: a fault's phrase, the flow-first plan's
				; Task 13: out of the show bank, ruling T11-5)
s2_end				; (deadtest.py --static: the code ends here)
	icl '../../build/speech.asm'	; (ST_*, the st_ tables: spkf's)

	.if *>$BF00
	.error "the speaker's second bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
