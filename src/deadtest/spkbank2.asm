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
;           SPKBK's first pause with its timer 4 or 2 dead, or POKEY's timer
;           lost while the show bank's words played).
; And since the flow-first plan's Task 13 (ruling T11-5: a bank move, out of
; the show bank to give it room; A as XBANK keeps it, 0 from the two above):
;   A = SPK_PICK   a fault's phrase, picked here (spkf.asm): the show
;           bank's first pause (sk_pf, Y its state) and its sh_ovp, and
;           SPKBK's first pause (sk_go, Y 0); POKEY out's at the code's end
;           comes here from s2_v;
;   A = SPK_SHOW   the show bank's round-start probes (show, Y 0).
; And (A SPK_HELD) stage A's sample of the held inputs (s2_hd: Task 14),
; (A SPK_DOOR: the flow-first plan's Task 15) the next round's door, where
; the run goes on by itself (s2_dr: F1, F6), and (A SPK_SWGO, SPK_SW: Task
; PO) the speaker's pass of each phrase (sw_go, sw_w, below).
; Then by the out rule (probe.asm's P_POKEYOUT, asked here, kept nowhere:
; the POKEY-out design's D1):
;   - POKEY out, Y = 0: its words first, if ANTIC's line sync paces them
;     (P_WSYNC: the voice probe with POKEY out, call C6): the show bank's
;     phase 0 with A = SPK_PICK (its spkf: the fault's phrase from the
;     results, through the console bank, which sends nothing with POKEY
;     out), or SPK_OV in an over-voltage round ("check the power supply"
;     first: Mike's D1, ruling T11-1). Each plays on POKEY, then on the
;     speaker (speak.asm; since Task PO never both at once), and with POKEY
;     out its POKEY words skip themselves (WSTART's out rule): the speaker
;     alone; the show
;     bank's spdone finds POKEY's timer out (P_TIMER) and comes back here
;     with Y = 1 (no RAM anywhere: straight to the ROM phase, its rid_go).
;     Here, at the code's end, not at its first pause as POKEY's voice
;     speaks (s2_1): so that the code's pauses stay as they were (with no
;     RAM in an over-voltage round the RAM's screen, Task D1).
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

; SWPAGE p: node Y of the speech bank's page p (rspeak.asm's RVPAGE, on the
; speaker): a word's bank (RIDWB on), its entry + $80, Y the next node
; (sw_rw); or the line's last node: its display bank, Y its $80 + r and A
; SPK_SWE (turn.asm's rid_in: the hold); or no such node (sw_x).
.macro SWPAGE
	ldx rsw:1,y
	beq sw_x
	lda rsn:1,y
	cpx #RIDWB
	bcs sw_rw
	tay
	lda #SPK_SWE
	jmp XBANK
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
s2_jv	jmp s2_go		; $A003: the only entry (XBANK; its $4C: s2_vo's V)
	rts			; $A006: the OS's init

s2_go	cmp #SPK_PICK		; A SPK_PICK: a fault's phrase (spkf, below: the
	bne s2_w		; flow-first plan's Task 13, out of the show bank)
	jmp spkf
s2_w	cmp #SPK_SW		; A SPK_SW: a word on the speaker is over (sw_w);
	bne s2_w1		; SPK_SWGO: a phrase on POKEY (sw_go: Task PO)
	jmp sw_w
s2_w1	cmp #SPK_SWGO
	bne s2_s
	jmp sw_go
s2_s	cmp #SPK_P1		; A SPK_P1: the speaker's bank's first pause (sk_p1n,
	beq s2_1		; Y its state): POKEY's voice there, and its line
	jmp s2_h		; clock (timers 1+2: the turns' voice probe,
s2_1	P_POKEY0 s2_nv
	P_LINE s2_1w		; romid/turn.asm): the fault's phrase (its timer 4
s2_1p	OVERVOLT s2_ov,1	; dead, say), over-voltage's "check the power supply"
	ldy #0			; first (D1, ruling T11-1); else the phrase alone,
	jmp spkf		; picked here (Y 0: the START-released bit not carried)
s2_1w	P_POKEYOUT s2_nv	; no line clock by POKEY: out (an XL/XE's $FF bus passes
s2_1y	P_WSYNC s2_nv		; P_POKEY0), its words at the code's end (s2_v); there,
	jmp s2_1p		; timer 1 or 2 dead, now all the same: its volume-only
				; voice needs no timer, ANTIC's line sync paces it (as a
				; turn's rd_vs: ruling T12-6, task AT1; before, the round
				; had no word on either output)
s2_nv	OVERVOLT s2_nvo,1	; no voice: back to the pause (Y as it came), the
	lda #SPK_NV		; screen chosen again in an over-voltage round
	ldx #SPKBK		; (s2_nvo, below)
	jmp XBANK
s2_h	cmp #SPK_SHOW		; A SPK_SHOW: the show bank's round-start probes
	beq s2_p		; (show.asm's show; framemac.asm: Task 13, out of the
	cmp #SPK_HELD		; show bank); A SPK_HELD: stage A's sample of the
	bne s2_hg		; held inputs (s2_hd, below: the flow-first plan's
	jmp s2_hd		; Task 14)
s2_hg	cmp #SPK_DOOR		; A SPK_DOOR: the next round's door (s2_dr, below:
	bne s2_hq		; the flow-first plan's Task 15)
	jmp s2_dr
s2_hq	jmp s2_g
s2_p	P_POKEY0 s2_spk		; POKEY there, its timer (timers 3+4)
	P_TIMER s2_spk		; and its timer 2 (the tune's heartbeat, HBEAT: with
	P_TIMER2 s2_spk		; it dead every look would miss, the flow-first
	lda #SPK_TUNE		; plan's Task 11): all pass, back to the show bank,
	ldy #0			; its tune (main.asm's phase: sh_tune)
	ldx #DEADBK+1
	jmp XBANK
; s2_spk: one fails: the speaker's round (spkbank.asm, SPKBK) from its start
; (Y 0); s2_nvo: the first pause of an over-voltage round with no voice, its
; screen chosen again (Y as it came: SPKBK's sq_p3). Both go to SPKBK's
; screen choice (sq_scr), whose POKEY-out screen hangs on the out rule
; (probe.asm's P_POKEYOUT): asked here, its answer in V, set for out (a bank
; move: SPKBK's own copy of the probe went to give that bank room for the
; flow-first plan's Task 14; nothing from XBANK to sq_scr's sq_np, where it
; is read, changes V: deadtest.py's static_spkbk2).
; First, with bank 1 proved and the results page in it (its marker: the
; console bank built it a moment ago, conbank.asm's cb_k1), the page's rows
; 22 and 23: the ways the speaker's round reads now, and only those (ruling
; T4-5: T4-2 on the results page; a bank move, the console bank is at its 2K
; floor): the groups in KR_G, a bit each: a stick (4: not both held, R_STKM;
; the PIA is good in this round), the console keys (2: P_GTIA, START and
; fire not held), the keyboard (1: P_POKEYQ and P_TIMER2, C5, no key held;
; never with POKEY out: its bus fails one of them). Then the rows from their
; pieces (krs: each name with its group and a / after it; a function's
; =GO ON, =TONES, =FLASH over its last /), row 22 go on's, row 23 the code
; again's and the screen off's: SPACE/START/right=GO ON over
; T/SELECT/down=TONES  F/OPTION/up=FLASH, less the groups not read. None
; read: the rows blank. KR_G and KR_X are two bytes of the page past its
; rows (the page is RAM this round proved). The bad-PIA round's page keeps
; the console bank's pick of SPKNPBK's lines (the keyboard read or not).
KR_G	= $0400+PG_KY+80
KR_X	= $0400+PG_KY+81
s2_spk	tsx
	beq s2_k0
	jmp s2_kx
s2_k0	lda $0400+PG_MK
	cmp #PG_MARK
	beq s2_k1
	jmp s2_kx
s2_k1	ldy #4			; a stick
	lda R_STKM
	cmp #$FF
	bne s2_k2
	ldy #0
s2_k2	sty KR_G
	P_GTIA s2_k3		; the console keys
	lda R_STUCK
	and #STK_CON
	bne s2_k3
	lda KR_G
	ora #2
	sta KR_G
s2_k3	P_POKEYQ s2_k4		; the keyboard
	P_TIMER2 s2_k4
	lda R_STUCK
	and #STK_KEY
	bne s2_k4
	inc KR_G
s2_k4	lda KR_G
	beq s2_kx		; (none read: blank rows)
	ldy #0			; Y: the column (row 23 from 40)
	ldx #0			; X: the item
s2_kl	lda krs,x		; its group (0: a function's end, over the last /)
	beq s2_ke
	and KR_G
	beq s2_kn
	bne s2_kc
s2_ke	dey
s2_kc	stx KR_X
	lda krs+1,x		; its text, to its 0, as screen codes
	tax
s2_kp	lda krp,x
	beq s2_kd
	sec
	sbc #$20
	sta $0400+PG_KY,y
	iny
	inx
	bne s2_kp
s2_kd	ldx KR_X
s2_kn	inx
	inx
	cpx #krs1-krs		; go on's row done: row 23
	bne s2_kq
	ldy #40
s2_kq	cpx #krse-krs
	bne s2_kl
s2_kx	ldy #0
s2_nvo	P_POKEYOUT s2_vo
	clv
	bvc s2_vb
s2_vo	bit s2_jv		; (V 1: s2_jv's JMP, $4C)
s2_vb	lda #SPK_NVO		; (Y 0: SPKBK's phase takes its round's start)
	ldx #SPKBK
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

; s2_hd: stage A's sample of the inputs held at the round's start (the
; flow-first plan's Task 14, F4, call C8; the round's own warning is
; main.asm's, before the RAM test): stage A's RAM code is over with bank 1
; proved (stagea.asm's sa_ret, its bank-1 build: A SPK_HELD, Y 0; a bank
; move, stage A's banks have 71 bytes, under their 100 floor), the screen
; off. Each group read only after its chip answers (Task 13's rule, and
; deadtest.py's static_inputs): stick 1 after P_PIAF, asked again here, but
; in a bad-PIA round (stage A's R_ROMBAD bit 4: the round's probe failed),
; which reads no PIA (F5); P_PIAF failing now makes the rest of the round a
; bad-PIA round (ruling I-N1: its bad way leaves DDRB, bank 2's result, at
; its own $00 or $04): NOPIABK after this, not SHOW0 (Y bit 7, R_STUCK's
; bit 7 meanwhile). POKEY, by stage A's own finding (its page, this round's:
; proved RAM): not there (R_POKPARTS bit 0, P_POKEYOUT's rule): no key read
; (Mike's ruling F14-2: its registers read the empty bus, keys at random);
; its timer 2 dead (bit 3): the keyboard untrusted, else after P_POKEYQ
; (C5). START, SELECT, OPTION and fire after P_GTIA, POKEY there or not. Kept in R_STUCK (framemac.asm: a bit each) for the
; readers, behind RAMOK; and with one held, row 13 (stage A's line 4, the
; live input row, which LIVE then leaves) says HELD: and their names (C18:
; HELD: START SELECT OPTION FIRE KEY STK1 STK2, those held), on the screen, the serial console
; and the results page alike. Then SHOW0 (the console bank), as stage A went
; before. No RAM but stage A's page: its R_POKPARTS and R_ROMBAD read,
; R_STUCK and row 13 written (deadtest.py --static, static_spkbk2).
; The hand-off (the three-ways plan's Task 2b; Mike, 2026-12-19: "the dead
; test needs to hand off to the diag suite the input status"): the same
; sample fills INSTAT (framemac.asm; the suite's byte, vars.asm) in that
; page, a group a bit: trusted (bits 0-3: the keyboard, the console keys,
; stick 1, stick 2) where its probe passed and nothing of it is held,
; held (bits 4-7) where one is; neither where its chip didn't answer. Each
; stick by its own port (stick 2: port A's bits 4-7, STK_STICK2, HELD:
; STK2), so one held is dropped alone (R_STKM: the readers' mask). Each input is looked at 256 times
; (ruling T2b-1, 2026-12-19: down at ANY look of the sample is held, so a
; contact that makes and breaks is caught): the sticks 100 cycles apart
; (14 ms: a worn switch's chatter), a key, the console keys and fire back to back
; (about 1.5 ms each); the round is 19 ms longer for it.
; Held is down at both of two looks 1.1 s apart (ruling T2c-2, the three-ways
; plan's Task 4: "a user tapping keys during the dead test must not lose the
; keyboard for the session"; the first look alone took a 0.5 s tap that fell
; on it for a held key, and the suite then never read the keyboard): the
; sample above is a look; with nothing down that is all (a good machine:
; no time added). With one down the look's findings wait in this page
; (R_STUCK, and its status in R_STKM's byte; R_PLAYS says which look this
; is), a counted 1.1 s passes (no timer: POKEY may be the fault), and the
; same look again: held, each input, where both saw it down (a tap is never
; at both; a stuck contact, or a worn one that makes and breaks, always is:
; each look is T2b-1's 256); a group trusted where its chip answered and
; either look saw it up; the PIA failing at either look, a bad-PIA round.
; (Not the round-start sample and this one, as the ruling sketched: nothing
; carries a finding across the RAM test between them, no register, no RAM,
; and the PIA's bits are stage B's store.)
s2_hd	lda #0
	sta R_PLAYS		; (the first look; and the round's plays with GTIA's
				; port not answering, none yet: s2_dr's count, the
				; flow-first plan's Task 15, F6; the RAM test left its
				; last pattern there)
	sta R_TPG		; (no turn's phrase in flight: T12-6, framemac.asm;
				; every round with bank 1 proved passes here before
				; any phrase)
s2_h0	ldy #0			; Y: the inputs down at this look (R_STUCK's bits)
	sty INSTAT		; (no group trusted yet)
	lda $0400+$413		; (R_ROMBAD) the bad-PIA round: no PIA access
	and #$10
	beq s2_ha
	jmp s2_hk
s2_ha	P_PIAF s2_hp,s2_hl,s2_hl
s2_hl	ldy #$80		; (failing: NOPIABK after, I-N1)
	bne s2_hk
s2_hp	lda PACTL		; stick 1 (port A: PACTL bit 2 for the read, as
	ora #4			; LIVE reads it)
	sta PACTL
	lda #$FF		; 256 looks, 100 cycles apart: A the lines never
	ldx #0			; seen down (Y the wait: 0 again after)
s2_hq2	and PORTA
	ldy #18
s2_hq3	dey
	bne s2_hq3
	dex
	bne s2_hq2
	tax
	lda PACTL
	and #$FB
	sta PACTL
	lda #$0C		; INSTAT: both sticks trusted,
	cpx #$F0
	bcs s2_h1
	lda #$84		; or stick 2 held (a bit of port A's 4-7 at 0),
	ldy #STK_STICK2
s2_h1	sta INSTAT
	txa
	and #$0F
	cmp #$0F
	beq s2_hk
	tya
	ora #STK_STICK
	tay
	lda INSTAT		; or stick 1: its trust (bit 2) to its held bit (6)
	eor #$44
	sta INSTAT
s2_hk	lda $0400+$428		; (R_POKPARTS) POKEY not there: no key read
	lsr
	bcs s2_hc
	and #4			; (bit 3: its timer 2 dead) the keyboard untrusted
	bne s2_hc
	P_POKEYQ s2_hc
	lda #4			; a key (SKSTAT bit 2 at 0), at any of 256 looks
	ldx #0
s2_hk2	and SKSTAT
	dex
	bne s2_hk2
	cmp #4			; (C set: none)
	lda #1			; INSTAT: the keyboard trusted,
	bcs s2_ht
	tya
	ora #STK_KEY
	tay
	lda #$10		; or held
s2_ht	ora INSTAT
	sta INSTAT
s2_hc	P_GTIA s2_hw
	lda #7			; START, SELECT, OPTION (CONSOL bits 0-2 at 0), each
	ldx #0			; at any of 256 looks (ruling FR-1; all three down
s2_hc3	and CONSOL		; is P_GTIA failing, above)
	dex
	bne s2_hc3
	eor #7			; (1: seen down) as R_STUCK's bits (s2_ct)
	tax
	tya
	ora s2_ct,x
	tay
s2_hf	lda #1			; fire on either stick, at any of 256 looks
	ldx #0
s2_hf2	and TRIG0
	and TRIG1
	dex
	bne s2_hf2
	lsr
	bcs s2_hv
	tya
	ora #STK_FIRE
	tay
s2_hv	tya
	and #STK_CON
	cmp #1			; (C set: one of them held; fire is no group's,
				; ruling FR-2: named, s_hd, and no more)
	lda #2			; INSTAT: the console keys trusted,
	bcc s2_hs
	lda #$20		; or held
s2_hs	ora INSTAT
	sta INSTAT
s2_hw	lda R_PLAYS		; the second look's?
	bne s2_h2
	tya			; the first: none down, none held
	and #$7F
	beq s2_h3
	sty R_STUCK		; one down: this look's findings and status kept,
	lda INSTAT
	sta R_STKM
	inc R_PLAYS
	lda #6			; 1.1 s (6 x 256 x 256 turns of 5 cycles),
	ldx #0
	ldy #0
s2_hz	dey
	bne s2_hz
	dex
	bne s2_hz
	sec
	sbc #1
	bne s2_hz
	jmp s2_h0		; and the look again
s2_h2	lda #0			; (s2_dr's count: none yet)
	sta R_PLAYS
	tya			; the PIA failed at either look (bit 7),
	ora R_STUCK
	and #$80
	tax
	tya			; an input held: down at both
	and R_STUCK
	and #$7F
	stx R_STUCK
	ora R_STUCK
	tay
	lda INSTAT		; a group trusted (bits 0-3): up at either look;
	ora R_STKM
	and #$0F
	tax
	lda INSTAT		; held (bits 4-7): at both
	and R_STKM
	and #$F0
	sta INSTAT
	txa
	ora INSTAT
	sta INSTAT
s2_h3	sty R_STUCK
	ldx #$44		; R_STKM (framemac.asm): the sticks' lines not read:
	tya			; left, and a held stick's
	and #STK_STICK
	beq s2_m1
	ldx #$4F
s2_m1	tya
	and #STK_STICK2
	beq s2_m2
	txa
	ora #$F0
	tax
s2_m2	stx R_STKM
	tya
	and #$7F
	beq s2_hx
	ldx #0			; row 13: the pieces (s_hd) whose bit is held, the
	ldy #0			; first (HELD:) always: each its bit, its text, $FF
s2_hp2	lda s_hd,x
	inx
	and R_STUCK
	beq s2_hn		; (not held: past it)
s2_hc2	lda s_hd,x
	inx
	cmp #$FF
	beq s2_he
	sta $0400+160,y
	iny
	bne s2_hc2
s2_hn	lda s_hd,x
	inx
	cmp #$FF
	bne s2_hn
s2_he	cpx #s_hde-s_hd
	bcc s2_hp2
	lda #0			; the rest of the row blank
s2_hb	sta $0400+160,y
	iny
	cpy #40
	bcc s2_hb
s2_hx	ldy #0
	lda R_STUCK
	bmi s2_hy
	ldx #CONBK		; on: SHOW0 (main.asm: the console bank)
	jmp XBANK
s2_hy	and #$7F		; (the PIA failed: bit 7 out again) NOPIABK from
	sta R_STUCK		; its round's start (Y 0), as the show bank's
	ldx #NOPIABK		; pialost
	jmp XBANK

; s2_dr: the next round's door (the flow-first plan's Task 15: Mike's F1,
; the coordinator's F6; a bank move, the first dead bank has its 1K floor).
; Every way to the next round passes main.asm's phase in the first dead
; bank, which comes here (A SPK_DOOR, Y 0, the screen off) when the round
; that just ended proved bank 1 (S 0: RAMOK's rule, R31: nothing goes on
; without it, and stage A's page, read and counted in here, is RAM that
; round's test proved). Nothing of that round is lost yet: its page, the
; PIA's store. No input is read here: only the probes (Task 13's rule) and
; what the round's own sample found held (R_STUCK, s2_hd: the groups the
; round's readers dropped).
; POKEY out (P_POKEYOUT, the out rule): no keyboard (Mike's ruling F14-2:
; START or a stick's right goes on by a press), and with one of those two
; left the round, always (ruling F14, the POKEY-out design: no F6, nothing
; goes on by itself while a way is left). With neither left F1 applies
; (ruling FR-3, 2026-12-21, the final review's I3: the spec's "always has a
; way on" with any chip out but bank 1's RAM; before, POKEY out with START
; held and both sticks held, or with GTIA and the PIA out too, came round
; for ever): on after the one play. (Bank 1 not proved never comes here:
; F14's loop stays, the spec's exception.)
; The go-on groups the round had, as its readers took them (show.asm's
; tick, spkbank.asm's spk_k, a turn's, lineshow.asm's WAYS3):
;   the keyboard     not held, and trusted now (P_POKEYQ and P_TIMER2: C5);
;                    never with POKEY out;
;   the console      START: GTIA's port answering now (P_GTIA), no console
;                    key held (STK_CON; fire is no way: ruling FR-2);
;   the sticks       a stick's right, either port (every round's reader
;                    takes it since the three-ways plan's Task 4; before, the
;                    speaker's round's last resort alone, its R_ROMBAD bit 6
;                    mark), with the PIA good and a stick not held (R_STKM).
; The PIA good: not a bad-PIA round (stage A's R_ROMBAD bit 4, the round's
; probe; bit 5, NOPIABK's and SPKNPBK's mark from their round's start: a
; PIA that failed any probe of the round, ruling I-N1) and P_PIAF passing
; now; Y bit 7. Y bit 0: the keyboard or a stick is left.
;   The console there: the round (a press goes on; with it held, the
;   keyboard or a stick does).
;   F1: none of the three left: on now, after the one play of the code (a
;   pass's hold alike): the hand-over, by the show bank's spk_n with SN_GO
;   (NOPIABK's in a bad-PIA round: the banks that go on, ruling R52; its
;   RAMOK again, then POKEY's gate).
;   F6: GTIA's port not answering (GTIA out: no picture to say what to
;   press) with the keyboard or a stick left: R_PLAYS counts the
;   plays (s2_hd set it 0 after this round's stage A): the third: on; else
;   the code again with no RAM test between (the count is in RAM; never
;   with POKEY out, Y bit 6: the round): the
;   console bank's routing (SHOW0, Y 0: its probes, then the show bank's or
;   the speaker's round, as hb_m's round again), or in a bad-PIA round
;   NOPIABK from its round's start (as pialost: never the routing again,
;   whose probe an intermittent PIA could pass, I-N1). A key (or the stick)
;   still goes on at once in any play.
s2_dr	ldy #0
	lda $0400+$413		; (R_ROMBAD) a bad-PIA round: no PIA access, no
	and #$30		; last resort
	beq s2_dp
	jmp s2_dk
s2_dp	P_PIAF s2_dg,s2_dk,s2_dk
s2_dg	ldy #$80		; the PIA good
	lda R_STKM		; a stick's right: one not held (R_STKM $FF: both)
	cmp #$FF
	beq s2_dk
	iny
s2_dk	P_POKEYOUT s2_do
	lda R_STUCK		; the keyboard: not held, trusted now
	and #STK_KEY
	beq s2_dq
	jmp s2_dc
s2_do	tya			; POKEY out: no keyboard (F14-2), and Y bit 6: no
	ora #$40		; F6 (ruling F14: the round, by itself)
	tay
	jmp s2_dc
s2_dq	P_POKEYQ s2_dc
	P_TIMER2 s2_dc
	tya
	ora #1
	tay
s2_dc	P_GTIA s2_d6		; the console: GTIA's port
	lda R_STUCK
	and #STK_CON
	beq s2_rn		; START there: the round
	tya			; held: the keyboard or a stick left: the
	lsr			; round; none: on (F1)
	bcc s2_on
s2_rn	ldx #DEADBK		; the round (main.asm's phase: Y 1, past the door)
	ldy #1
	jmp XBANK
s2_d6	tya			; GTIA's port not answering: none left: on (F1)
	lsr
	bcc s2_on
	and #$20		; (Y bit 6) POKEY out: the round (no F6)
	bne s2_rn
	inc R_PLAYS		; F6: the third play: on
	lda R_PLAYS
	cmp #3
	bcs s2_on
	ldx #CONBK		; the code again: SHOW0 (main.asm: the console
	tya			; bank), or the bad-PIA round's NOPIABK
	bmi s2_da
	ldx #NOPIABK
s2_da	ldy #0
	jmp XBANK
s2_on	ldx #DEADBK+1		; on: the show bank's spk_n, or the bad-PIA
	tya			; round's NOPIABK's, with SN_GO: its hand-over
	bmi s2_og
	ldx #NOPIABK
s2_og	ldy #SN_GO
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

; The speaker's pass (Task PO; Mike, 2026-12-18: each phrase on POKEY, then
; the same words again on the console speaker, never both at once; the
; mix of the two in the XL/XE's and the MiSTer's sound was rough). Each
; word's speaker entry is its POKEY one + $80 (speak.asm), and each comes
; back here (A SPK_SW), so this bank walks the phrase's nodes again, the
; same tables as the POKEY pass's walkers (build/speech.asm's nword and
; nwidx, the show bank's and NOPIABK's; build/rspeech.asm's pages, the
; speech bank's), and at its end goes where the POKEY pass's end went.
; The word player's own key stops a word (node 1: the walkers' way, to the
; show bank, as on POKEY); START and a stick's right act between the show
; bank's phrase's words (sw_s), else at the end (spdone, the hold, the
; turns' frames).
; sw_go: a phrase is over on POKEY (A SPK_SWGO: the show bank's or
; NOPIABK's spk_n, sp_e): Y its end node, whose nwidx is its first node
; (build.py's speech_asm), or the over-voltage line's SN_OV (the show
; bank's) or SN_OVNP (NOPIABK's): its one word, check_supply, Y kept. A
; turn's phrase starts on the speaker from its display bank (turn.asm's
; ri_h), as its POKEY pass does. (SN_GO, 254, never comes here.)
sw_go	cpy #SN_OVNP
	bcc sw_g1
	ldx #RIDW_check_supply
	lda #RIDWI_check_supply+$80
	jmp XBANK
sw_g1	lda nwidx,y		; the phrase's first node
	tay
	ldx nword,y
sw_sw	lda nwidx,y		; node Y's word: its entry + $80 (the speaker's),
	ora #$80		; Y the next node
	iny
	jmp XBANK
; sw_w: a word on the speaker is over (A SPK_SW: the word bank's sp_bs), Y
; the next node. Whose phrase, as the show bank's spk_n tells it: NOPIABK's
; own nodes (NPNODE to SN_OVNP: sw_n), or with bank 1 proved its round's
; mark (R_ROMBAD bit 5), with no PIA probe (Task 9's fix round 2, ruling
; I-N1); else the PIA's probe (P_PIAF; failing, NOPIABK from its round's
; start, Y 0, as the show bank's pialost: no flag read from a bad PIA, F5);
; then the show bank's over-voltage line (SN_OV: sw_ov); in the ROM phase
; with bank 1 not proved (PACTL bit 1 set) a turn's (the speech bank's
; pages, by the PIA's two bits: romid/rspeak.asm's rv_pg); else the show
; bank's own. With bank 1 proved a turn's by its mark (R_TPG, the page + 1:
; ruling T12-6, task AT1), the probe asked for the sticks' look alone (sw_s;
; failing, START's alone: sw_f), then its next node: sw_rm.
sw_w	cpy #NPNODE
	bcc sw_m
	cpy #SN_GO
	bcs sw_m
; sw_n: NOPIABK's phrase (no PIA read, ruling F5): its word, or at its end
; the PIA turn's phrase (NP_PIAE: the round's last) the next round, as
; NOPIABK's spdone does; any other, NOPIABK's spdone with node 1 (it keeps
; nothing there: node 1 goes the way its end node went); the over-voltage
; line's (SN_OVNP, past the tables) NOPIABK's sh_ovn, by SN_OV.
sw_n	cpy #SN_KNP
	bcs sw_no
	ldx nword,y
	bne sw_sw
	cpy #NP_PIAE
	bne sw_n1
	RIDEND
sw_n1	ldy #1
	bne sw_nx
sw_no	ldy #SN_OV
sw_nx	ldx #NOPIABK
	jmp XBANK
sw_m	B1MASK
	bne sw_p
	lda R_TPG		; a turn's (its mark: T12-6)
	bne sw_p
	lda $0400+$413		; (R_ROMBAD)
	and #$20
	bne sw_n
sw_p	P_PIAF sw_pg,sw_f,sw_f
sw_f	tsx			; failing: a turn's by its mark, START's look alone
	bne sw_f0
	lda R_TPG
	beq sw_f0
	jmp sw_sc
sw_f0	ldy #0
	ldx #NOPIABK
	jmp XBANK
; sw_ov: the show bank's over-voltage line is over on both: POKEY's timer
; for the tune (P_TIMER: this was the show bank's sh_ovn's, a bank move;
; P_TIMER2, its heartbeat); one failing (the speaker's bank's first pause,
; POKEY's voice working, its timer 4 or 2 dead), the fault's own phrase now (spkf, Y 0: no START-released
; bit), as sh_ovp did.
sw_pg	cpy #SN_OV
	beq sw_ov
	jmp sw_r		; (out of a branch's reach)
sw_ov	P_TIMER sw_ot
	P_TIMER2 sw_ot		; (and the tune's heartbeat, as spdone: task AT1)
	lda #SPK_OVE
	jmp sw_bk
sw_ot	ldy #0
	jmp spkf
sw_r	tsx			; bank 1 proved: the look (sw_s to sw_t)
	beq sw_s
	lda PACTL		; not proved: the ROM phase's flag, a turn's or the
	and #2			; show bank's own, no look (nothing goes on)
	beq sw_t1
	bne sw_rp
; The show bank's own phrase: START or a stick's right between its words on
; the speaker, as between its words on POKEY (show.asm's spk_n, the same
; look: the three-ways plan's Task 4, ruling T2-4: a tap during the
; speaker's pass was lost, the pass read nothing): with go on's lines let go
; since the round began (PACTL bit 1, spkf's flag) and bank 1 proved, a
; stick's right (the probe passed above, sw_p) or, GTIA's port answering,
; START: on, by the show bank's spk_n with SN_GO (its hand-over; this bank
; has none, ruling R52). The same in a turn's phrase with bank 1 proved, no
; flag asked (show.asm's sp_sr; task AT1's fix round 1).
sw_s	lda R_TPG
	bne sw_sr
	lda PACTL
	and #2
	beq sw_t
sw_sr	lda PACTL		; the sticks (port A; a held stick's lines up)
	ora #4
	sta PACTL
	lda PORTA
	ora R_STKM
	tax
	lda PACTL
	and #$FB
	sta PACTL
	txa
	and #$88		; right's lines
	eor #$88
	bne sw_on
sw_sc	lda R_STUCK		; (a console key held at the round's start: START
	and #STK_CON		; not read)
	bne sw_t
	P_GTIA sw_t
	lda CONSOL		; START
	lsr
	bcs sw_t
sw_on	ldy #SN_GO
	ldx #DEADBK+1
	jmp XBANK
sw_t	ldx R_TPG		; no press: a turn's node (its mark)
	bne sw_rm
sw_t1	ldx nword,y		; its word, or the phrase is over: the show bank's
	beq sw_e		; spdone (main.asm's phase 0)
	jmp sw_sw
sw_e	lda #SPK_E
sw_bk	ldy #0
	ldx #DEADBK+1
	jmp XBANK
sw_rp	lda PBCTL		; a turn's: its page (PBCTL bit 4 clear: pages 2
	and #$10		; and 3; PACTL bit 4 clear: 1 or 3)
	beq sw_23
	lda PACTL
	and #$10
	beq sw_1
sw_0	SWPAGE 0
sw_1	SWPAGE 1
sw_23	lda PACTL
	and #$10
	beq sw_3
sw_2	SWPAGE 2
sw_3	SWPAGE 3
sw_rm	dex			; (X: R_TPG, the page + 1)
	beq sw_0
	dex
	beq sw_1
	dex
	beq sw_2
	bne sw_3
sw_rw	ora #$80		; a turn's word: its speaker entry, Y the next node
	iny
	jmp XBANK
sw_x	RIDEND			; (no such node: the page moved under the phrase;
				; the next round sets the PIA afresh)

	icl 'spkf.asm'		; (spkf, spk_c: a fault's phrase, the flow-first plan's
				; Task 13: out of the show bank, ruling T11-5)
s2_end				; (deadtest.py --static: the code ends here)
; s2_hd's pieces of row 13 (after the code: data): each its R_STUCK bit
; (HELD:'s $FF, any), its text (screen codes), $FF
s_hd	dta $FF,d'HELD:',$FF
	dta STK_START,d' START',$FF
	dta STK_SELECT,d' SELECT',$FF	; (two of the three at most, P_GTIA: the
	dta STK_OPTION,d' OPTION',$FF	; longest row 38 columns, as the suite's)
	dta STK_FIRE,d' FIRE',$FF
	dta STK_KEY,d' KEY',$FF
	dta STK_STICK,d' STK1',$FF	; (the suite's HELD row's names: insamp.asm)
	dta STK_STICK2,d' STK2',$FF
s_hde
; s2_hd's console keys seen down (CONSOL's bits 0-2, 1 = down) as R_STUCK's bits
s2_ct	dta 0,STK_START,STK_SELECT,STK_START|STK_SELECT,STK_OPTION,STK_START|STK_OPTION
	dta STK_SELECT|STK_OPTION,STK_CON
; s2_spk's rows: krs, each item its group (KR_G's bit; 0: a function's end)
; and its text's place in krp (ASCII, the arrows $60-$63 for the font's
; $40-$43: up, down, left, right; a 0 after each)
krs	dta 1,kp_k1-krp,2,kp_c1-krp,4,kp_s1-krp,0,kp_e1-krp
krs1	dta 1,kp_k2-krp,2,kp_c2-krp,4,kp_s2-krp,0,kp_e2-krp
	dta 1,kp_k3-krp,2,kp_c3-krp,4,kp_s3-krp,0,kp_e3-krp
krse
krp
kp_k1	dta c'SPACE/',0
kp_c1	dta c'START/',0
kp_s1	dta $63,c'/',0
kp_e1	dta c'=GO ON',0
kp_k2	dta c'T/',0
kp_c2	dta c'SELECT/',0
kp_s2	dta $61,c'/',0
kp_e2	dta c'=TONES  ',0
kp_k3	dta c'F/',0
kp_c3	dta c'OPTION/',0
kp_s3	dta $60,c'/',0
kp_e3	dta c'=FLASH',0
	icl '../../build/speech.asm'	; (ST_*, the st_ tables: spkf's; nword, nwidx:
					; sw_go's and sw_w's)
	icl '../../build/rspeech.asm'	; (the speech bank's pages: sw_w's turns)

	.if *>$BF00
	.error "the speaker's second bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
