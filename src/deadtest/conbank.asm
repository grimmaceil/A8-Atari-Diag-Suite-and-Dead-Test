; The console bank (the 8 Mbit cartridge; build.py's RIDCON, CONBK: the ROM
; phase's last bank, after its speech bank): a round's lines on the serial
; console (console.asm: SIO DATA OUT, 9600 baud). Entered only at $A003, by
; XBANK, and it goes on to the show bank's $A003 (DEADBK+1) with Y as it
; came, or, the PIA's probe failing, to the bad-PIA round's NOPIABK (the
; routing, cb_go below: the flow-first plan's Task 8). With the PIA good:
;
;   Y = 0   on the way to the show bank's phase 0, a round's start (every
;           such jump comes here: main.asm's SHOW0, after each round's RAM
;           test and stage A). First POKEY's probes (probe.asm: the show bank makes
;           them again, and takes the speaker if they fail): with POKEY out
;           nothing is sent. Then:
;           - no good RAM page (the ROM phase's machine): the title, the
;             RAM line, the verdict. Its ROM lines and chip lines follow
;             from their display banks.
;           - a good page and no fault (a pass): the title, the RAM line,
;             stage A's rows 9-15, the verdict.
;           - a good page and a fault: nothing here. Its lines go out with
;             its words (ruling R35), so its results stay on the screen
;             until then.
;   Y > 0   a fault's phrase is about to play (the show bank's spk_c; Y
;           its first node, for spk_n): with a good page the title, the
;           RAM line, stage A's rows 9-15 and the verdict, every round;
;           with none, nothing. The screen is off from here to the
;           phrase's end: one dark spell, the words'.
;
; The good page is the one stage A ran in, the first good bank's: $0400
; (bank 1's mask, S, 0), $4000 (bank 2's, DDRB) or $8000 (bank 3's,
; DDRA: the store, framemac.asm's B1MASK-B3MASK). Only its rows are read, and
; one byte of it written (CONROWS: a row's length), and only on that
; bank's own good result: with no RAM anywhere this bank touches no RAM
; (deadtest.py --static walks it both ways). No stack, no zero page.
; No font and no display list. On the Y = 0 way in, the screen is off
; already where the display list was in the cartridge (main.asm's sb_n),
; and after stage A too: its own little screen, whose display list
; is in RAM, is turned off at the end of its GTIA check (chips.asm), before
; this bank is entered. The lines themselves go out with the screen off
; (CONON).
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
DDRA	= $D300			; PIA direction registers: stage B's results
DDRB	= $D301
	icl '../../build/ridbanks.asm'
	icl 'framemac.asm'	; (ISFAULT, B1MASK-B3MASK)
	icl 'probe.asm'
	icl 'console.asm'
OVLOSTF	= 1			; (OVERVOLT in CONRAM2: a failed probe to pialost)

; GOODPG target: to target (a jmp away) when a bank passed (its mask 0):
; stage A ran, its rows are there. Uses A and X.
.macro GOODPG
	B1MASK
	beq gp_y
	B2MASK
	beq gp_y
	B3MASK
	bne gp_n
gp_y	jmp :1
gp_n
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp cb_go		; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

; The routing (the flow-first plan's Task 8, call C12): every way in but
; NOPIABK's phrase asks the PIA's probe (probe.asm's P_PIAF: A and X, Y
; kept). It passes: the ways above, on to the show bank. It fails (ruling
; F5: from here the round is a bad-PIA round, which code runs its state,
; nothing kept in the PIA or read from it):
;   Y = 0   POKEY's probes as above (out: nothing sent); then with bank 1
;           not proved (S not 0: no good page) the title, the RAM line by S
;           alone (CONRAMNP: C18's NOT PROVED (PIA BAD)) and the verdict
;           now; with it proved, nothing here (its lines with its phrase,
;           as a PIA-good round's fault: ruling R35), but with the PIA the
;           only part bad (stage A's R_ROMBAD, bit 4 alone) NOPIABK has no
;           phrase (the PIA's is its turn's: the flow-first plan's Task 9),
;           so its lines now; on to NOPIABK.
;   Y > 0   the show bank's phrase (A 0: the PIA let go since this round's
;           probe): dropped; on to NOPIABK from its round's start (Y 0).
; NOPIABK's phrase (A = CB_NP, its spk_c: framemac.asm) is not probed again:
; with bank 1 proved its lines (the title, C18's BANK 1 PASS, 2-3 NOT
; CHECKED (PIA), stage A's rows from $0400, the verdict), then back to
; NOPIABK with Y as it came.
; Y = SN_GO (build/ridbanks.asm; A 0): a fresh press with bank 1 proved in
; a ROM-phase turn, or one that stopped a turn's word (romid/common.asm's
; GOON: the flow-first plan's Task 9): no lines, on by the probe, to the
; show bank (good) or NOPIABK (bad) with Y as it came, whose spk_n hands
; over (show.asm).
cb_go	cpy #0
	beq cb_pr
	cmp #CB_NP
	bne cb_pr
	jmp cb_npf		; NOPIABK's phrase: no probe
cb_pr	P_PIAF cb_pg,cb_bad,cb_bad
cb_bad	cpy #0
	beq cb_n0
	cpy #SN_GO		; a turn's fresh press (GOON): on to NOPIABK, its
	bne cb_dr		; hand-over (Y as it came)
	jmp cb_npx
cb_dr	lda #0			; the show bank's phrase, the PIA bad now: dropped
	sta DMACTL		; (the screen off: its display list is the show
	ldy #0			; bank's), NOPIABK from its round's start
	ldx #NOPIABK
	jmp XBANK
cb_n0	P_POKEY0 cb_npx		; a bad-PIA round's start: POKEY first
	P_TIMER cb_npx
	B1MASK
	bne cb_nps		; bank 1 not proved: its lines now
	lda $0400+$413		; bank 1 proved: its lines with its phrase (R35);
	and #$0F		; with the PIA the only part bad (R_ROMBAD's bit 4
	beq cb_nps		; alone) NOPIABK has none (its sf_i: the flow-first
	jmp cb_npx		; plan's Task 9, the PIA's phrase its turn's): now
cb_npf	lda #0			; NOPIABK's phrase: the screen off (the word bank
	sta DMACTL		; would: no display list here either)
	B1MASK
	beq cb_nps		; bank 1 proved: its lines now
	jmp cb_npx		; (not proved: sent at the round's start)
cb_nps	CONRAMNP		; the title, the RAM line by S, the rows, the verdict
cb_npx	ldx #NOPIABK		; on to NOPIABK, Y as it came
	jmp XBANK
cb_pg	cpy #0			; the PIA good: as before
	beq cb_st
	cpy #SN_GO		; a turn's fresh press (GOON): on to the show
	bne cb_w		; bank, its hand-over (no lines)
	jmp cb_out
cb_w	lda #0			; a fault's words: the screen off (the word bank
	sta DMACTL		; would: no display list here either)
	GOODPG cb_send		; with a good page, its lines
	jmp cb_out
cb_st	P_POKEY0 cb_out		; a round's start: POKEY first
	P_TIMER cb_out
	GOODPG cb_sg
	jmp cb_send		; no RAM: the title, the RAM line, the verdict
cb_sg	ISFAULT cb_out		; a fault with RAM: with its words
cb_send	CONRAM1
	B1MASK			; stage A's rows, from the first good bank's page
	beq cb_r1
	jmp cb_r2
cb_r1	CONROWS $0400
	jmp cb_v
cb_r2	B2MASK
	beq cb_r2y
	jmp cb_r3
cb_r2y	CONROWS $4000
	jmp cb_v
cb_r3	B3MASK
	beq cb_r3y
	jmp cb_v
cb_r3y	CONROWS $8000
cb_v	CONRAM2
cb_out	ldx #DEADBK+1		; on to the show bank, Y as it came
	jmp XBANK

; pialost: CONRAM2's over-voltage probe failed (framemac.asm's OVERVOLT:
; P_PIAF, bank 1 not proved). The flow-first plan's Task 9, fix round 2,
; ruling I-N1: from here the round is a bad-PIA round. Its bad way left
; DDRB, bank 2's result, at the probe's own $00 or $04 (M-a: nothing read
; is written back), so the show bank, which reads the store with no probe
; (its rows, OSROW, its flow), is not entered again this round: the
; verdict line as the PIA's failure makes it, two parts (bank 1 and the
; PIA: MANY FAULTS), the port off, then NOPIABK from its round's start
; (Y 0), the show bank's phrase dropped if one was about to play, as
; cb_dr. (Its lines with bank 1 not proved are sent at the round's start,
; so NOPIABK sends none: these are this round's.)
pialost	ldx #ca_vm-ca
	CONLOOP ca
	CONOFF
	lda #0
	sta DMACTL
	ldy #0
	ldx #NOPIABK
	jmp XBANK
cb_end				; (deadtest.py --static: the code ends here)

	icl 'conram.asm'

	.if *>$BF00
	.error "the console bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
