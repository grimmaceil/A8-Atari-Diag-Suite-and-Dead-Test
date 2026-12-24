; The show bank (DEADBK+1; in the standalone, the same bank): the results
; on screen, with no RAM. Every line is ready-made in ROM (text.txt,
; tools/mkdtext.py), and the frame kernel picks each row's line by pointing
; ANTIC at its display-list fragment while the row before is drawn: the
; display list itself is never in RAM. The kernel also sets each row's
; background (COLPF2: green OK, red BAD, C_NONE for no RAM) and, on a bank's
; row, player 0 straight from the bank's mask (GRAFP0, no P/M DMA): a black
; box at each bad bit's digit (quadruple width: one bit a column), the digit
; still light on it, a gap in the BAD row's red.
;
; The kernel uses A and X (and the V flag); Y says where it returns to
; (rdisp): no stack.
; Rows: 0 title, 2 zero page, 3 stack, 5-7 banks 1-3, 20 the verdict, 22
; the keys (the cartridge: on a pass too, call C14; the standalone: on a
; fault, its two functions' three ways, text.txt's KEYS); the rest blank.
	icl 'framemac.asm'
	icl 'lineshow.asm'	; (C_NONE, PMCOL; KSETUP: the kernel's chip set-up,
				; shared with the ROM phase's display banks)
	icl 'probe.asm'		; (macros: the cartridge's probes; the standalone's
				; tick takes P_GTIA and P_POKEYQ, and has no room
				; for the speaker)
	.if [.not .def STANDALONE] .and [.not .def ROMID]
	.error "the show bank is the cartridge's (ROMID: the ROM phase) or the standalone's (STANDALONE)"
	.endif
	.if [.not .def STANDALONE] .and [.not .def NOPIA]
OVLOSTF	= 1			; (framemac.asm's OVERVOLT: a failed probe to pialost)
	.endif

; The tune's kinds (T_*), the signals' tables' macros (build/signals.asm)
; and the codes this build takes (V16_*): kinds.asm, shared with the
; speaker's bank (spkbank.asm).
	icl 'kinds.asm'
	.ifdef STANDALONE
; The 8K standalone has no room for the longer closer's code (sk_ctl, the
; 15 kHz count): its tables are v0.16's sounds, the file's alternates
; closer.v16, doomgap.v16 and passbeep.v16 (mksignals.py's STANDALONE),
; every note and gap at 64 kHz. (The tables themselves: after its font,
; main.asm, since the three-ways plan's Task 6: a move, to make room before
; the font for tick's gates.)

; TIMERX tlo, thi: POKEY's voices 3 and 4 joined, 64 kHz, counting table
; entry X (tlo,x and thi,x): IRQST bit 2 goes to 0 when it runs out (polled;
; interrupts stay off).
.macro TIMERX
	lda #$08
	sta AUDCTL
	lda :1,x
	sta AUDF1+4
	lda :2,x
	sta AUDF1+6
	lda #0
	sta AUDC1+4
	sta AUDC1+6
	sta IRQEN
	lda #4
	sta IRQEN
	sta STIMER
.endm
	.else
; The closer is 1.2 s and doom's quiet after it 1.4 s (the signal grammar's
; G6): longer than the joined count can time at 64 kHz (65536 counts:
; 1.02 s). So a note's clock is its kind's (sk_ctl: AUDCTL $08, 64 kHz,
; or $09, 15 kHz: the closer, at its AUDF there), and every gap is timed
; at 15 kHz (voice 1 is silent then, so its clock doesn't matter). The ROM
; phase's lines and the pass's hold time theirs at 15 kHz too.
; The tables: the file's [elements] long, short, closer15, the charge,
; passbeep, doom, pause, rlong, rshort (with the alternates this build
; takes: closer.v16 puts v0.16's 64 kHz closer back, sk_ctl $08).
sk_frq	SG_SK_FRQ
sk_ctl	SG_SK_CTL
sk_col	SG_SK_COL
sk_lnl	SG_SK_LNL
sk_lnh	SG_SK_LNH
sk_gpl	SG_SK_GPL
sk_gph	SG_SK_GPH
	.if sk_col-sk_ctl<>T_KINDS
	.error "sk_ctl: one AUDCTL for each kind, as sk_frq's"
	.endif

; TIMERX tlo, thi: POKEY's voices 3 and 4 joined, counting table entry X
; (tlo,x and thi,x) at the clock AUDCTL already has (the caller's: a note's
; sk_ctl, written before its AUDF1 and AUDC1, so the note starts at its
; pitch; a gap's $09): IRQST bit 2 goes to 0 when it runs out (polled;
; interrupts stay off). With it the heartbeat (HBEAT: timer 2 alone,
; silent, under a frame; snd's KBEAT looks at both once a frame: the
; flow-first plan's Task 11).
.macro TIMERX
	lda :1,x
	sta AUDF1+4
	lda :2,x
	sta AUDF1+6
	HBEAT
.endm

; HBEAT: the count AUDF3/AUDF4 hold now, on timers 3+4 (IRQST bit 2), and
; the heartbeat, timer 2 alone (IRQST bit 1): voice 2 silent, KB_HB + 1
; ticks of the clock AUDCTL has (bit 0: 15 kHz, 10.2 ms; else 64 kHz,
; 2.5 ms), both under a frame, so it runs out between two of snd's and
; rsnd's looks (KBEAT, lineshow.asm; p1's call P4: the frame kernel's
; heartbeat). Every count here waits on POKEY: the tune's notes and gaps,
; the pass's hold, a fault's quiet wait. With POKEY gone (an XL/XE's bus
; reads $FF, so IRQST bit 2 never falls and the count never ends) the
; heartbeat misses at the next look and the round starts again from the
; console bank (hb_m). STIMER before IRQEN (ruling R18: a timer still on
; an old count can latch its bit at once). Before the flow-first plan's
; Task 11 these counts set IRQEN bit 2 first, safe only while the last
; STIMER had loaded timer 4 a long count; the show's P_TIMER2 (timer 2
; alone, AUDCTL 0) now runs just before the tune, and its STIMER leaves
; timer 4 on AUDF4 alone, 0: a 1-tick period, so IRQEN bit 2 set before
; this STIMER latched the first note's end at once (the bench met it: the
; first doom note 0.02 s). Uses A.
.macro HBEAT
	lda #KB_HB
	sta AUDF1+2
	lda #0
	sta AUDC1+2
	sta AUDC1+4
	sta AUDC1+6
	sta IRQEN
	sta STIMER		; the counts loaded, and only then
	lda #6
	sta IRQEN
.endm
	.endif

; show (phase 0): stage B's results, from the PIA and S, with their sound:
; a pass plays the charge and holds its results (spdone); a fault plays its
; code (the
; suite's tones: doom, a long beep per the first bad bank's number, short
; beeps for its lowest bad bit's number + 1, the end tone, 3 s quiet) and
; its words, then waits ~2 s quiet (rsnd; with no RAM anywhere the ROM
; phase's lines in its place, rid_go); then (the cartridge) the next
; round (main.asm's round: the RAM test again, the flow-first plan's Task
; 2), round after round, until SPACE, START or a stick's right (after a
; release; with the RAM passed) goes on, on a pass as on a fault (tick: the
; three ways, the three-ways plan's Task 4; the standalone: a fault's code
; again, round after round, and a pass stays).
; T, SELECT or down plays the code again from the start; F, OPTION or up
; turns the screen off while held, so the whole screen is the border's
; flashes.
;
; Y carries the state from frame to frame: bit 7 go on's lines seen up
; since the round began, bits 1-5 the position in the tune (31, past any
; code's end: spdone's quiet wait, rsnd, RS_Y), bit 0 the note (0) or the
; gap after it (1). Bit 6 the fresh bit of the code again's and the screen
; off's lines (tick: the flow-first
; plan's Task 13; free before it, call C2; the standalone's too since the
; three-ways plan's Task 6).
; First (the cartridge) the probes (probe.asm): with POKEY out (not there,
; or its timer 4 not running, or its timer 2, the tune's heartbeat since
; the flow-first plan's Task 11) the tune and the words, timed on POKEY,
; can't run: the speaker's round instead, in its own bank (sh_spk: spkbank.asm,
; SPKBK). (Since the flow-first plan's Task 13 the PIA-good round asks them
; in SPKBK2, a bank move: framemac.asm's SPK_SHOW, SPK_TUNE.) That bank asks the out rule (P_POKEYOUT: the POKEY-out plan's
; Task P2): POKEY there with a part bad, the round as before, its keys
; read; POKEY out, the ROM phase's turns follow the code with the RAM good
; too (on the plain show, reading no input), and nothing goes on by
; itself; in the code, with bank 1 proved, START or a stick's right goes
; on, the keyboard never read (Mike's ruling F14-2; the three ways).
; (The serial console's lines are the console bank's, conbank.asm: every
; way to this phase 0 goes through it, SHOW0, and a fault's phrase does,
; spk_c.)
; The bad-PIA round (NOPIA: this file assembled again as NOPIABK, main.asm;
; the flow-first plan's Task 8, calls C3 and C12, ruling F5: which code runs
; is the PIA's state): the console bank's probe found the PIA bad, so the
; round runs here reading no PIA: the store by S alone (framemac.asm: banks
; 2 and 3 not tested, ISFAULT always a fault, OVERVOLTNP), no sticks
; (port A), no PACTL or PBCTL flag; the speaker's round is SPKNPBK; the
; pause runs the ROM phase (F3: stage A can't read the OS with the PIA bad),
; with bank 1 proved too; a fresh key goes on with S 0.
show
	.ifndef STANDALONE
	lda #CRUMB_POKEY	; the probes' crumb (the flow-first plan's Task 3:
	sta COLBK		; the tune's first note takes the border back)
	.ifdef NOPIA
; (NOPIABK's round's start, with bank 1 proved: its mark that the rest of
; the round is a bad-PIA round, R_ROMBAD bit 5 in stage A's page, as its
; spk_n sets it below (sp_n0), here for every way in: the console bank's
; routing, the show bank's pialost, SPKBK2's s2_hd. The next round's door
; reads it (spkbank2.asm's s2_dr: the flow-first plan's Task 15): a PIA
; that failed a probe in the round and passes the door's is still this
; round's bad PIA, ruling I-N1, and its code again is this bank's.)
	B1MASK
	bne sh_nm
	lda $0400+$413
	ora #$20
	sta $0400+$413
sh_nm	P_POKEY0 sh_spk
	P_TIMER sh_spk
	P_TIMER2 sh_spk		; (the tune's heartbeat, HBEAT: the flow-first
				; plan's Task 11; with timer 2 dead every look would
				; miss and start the round again, round after round)
	.else			; (the PIA-good round's: in SPKBK2, SPK_SHOW:
	lda #SPK_SHOW		; framemac.asm; the flow-first plan's Task 13,
	ldx #SPKBK2		; ruling T11-5: a bank move. It comes back with A
	jmp XBANK		; SPK_TUNE, main.asm's phase: sh_tune; or goes on
	.endif			; to SPKBK)
sh_tune				; (deadtest.py --static: the probes end here)
; Over-voltage first (the specific-diagnoses plan's Task D1; Mike: "overvolt
; should be first and most important on screen and talking"): two or more
; unrelated parts bad in this round (framemac.asm's OVERVOLT: the kernel's
; own copy, frame.asm's fr_ov, asked with Y = OV_ASK, which answers at
; sh_ovy or sh_ovn), and "check the power supply" is spoken before the
; tune, before any other word, every round: its word (check_supply: no key
; stops it, speak.asm's WPAGE with nokey: with GTIA out a 400/800's bus
; reads START pressed at random) with SN_OV for its next node, which the
; word bank hands back to spk_n: then the same word on the console speaker
; (sp_e: SPKBK2's sw_go) and on to the tune (sh_ovn). The screen is off
; while it plays (the word bank's), 1.2 s a pass. Then the results, whose
; row 20 says it (frame.asm), and the code; the fault's own phrase follows
; at the first pause as before (spkf).
	ldy #OV_ASK
	jmp fr_ov
sh_ovy	ldx #RIDW_check_supply
	lda #RIDWI_check_supply
	.ifdef NOPIA
	ldy #SN_OVNP		; (NOPIABK's own: spk_n sends it back here, no
	.else			; probe: Task 9's fix round 2)
	ldy #SN_OV
	.endif
	jmp XBANK
; sh_ovn: no over-voltage (fr_ov), or its line is over on both outputs
; (SPKBK2's sw_ov, A SPK_OVE: main.asm's phase 0; NOPIABK's spk_n with
; SN_OV): the tune. The speaker's bank also asks for the line (its first
; pause with POKEY's voice working and its timer 4 dead: main.asm's phase 0
; with A SPK_OV; the flow-first plan's Task 11, fix round 1, ruling T11-1:
; Mike's D1, "check the power supply" the first words): there the tune,
; timed on timer 4, can't come, so the line's end asks POKEY's timer
; (P_TIMER, failing: the fault's own phrase now, spkf, Y 0). Since Task PO
; that probe is SPKBK2's sw_ov (a bank move: this bank at its floor);
; fr_ov's way here has none (SPKBK2's s2_p asked it a moment before, and
; the tune's own looks catch a timer lost since).
sh_ovn
	.endif
	KSETUP			; (lineshow.asm: the font, player 0, the screen on)
	ldy #Y_TUNE		; the tune from the start
	jmp skind

; Y_TUNE: Y at the tune's start (show): 0. tk_s's restart (a press's) keeps
; bit 7 and clears bit 6, tick's fresh bit; sd_f's (the code's own) keeps bit
; 7, and in the standalone bit 6 too (a screen off held goes on through it).
Y_TUNE	= 0
	.ifndef STANDALONE
; OV_ASK: Y when show asks the kernel's OVERVOLT (frame.asm's fr_ov) before
; the tune: position 31's gap and bit 6, which no frame has (no position
; reaches 31's gap: RS_Y is position 31's note; tick's fresh bit, Y bit 6
; since the flow-first plan's Task 13, comes with a frame's position only).
OV_ASK	= $7F
	.endif

; (ho_pia, the hand-over's PIA gate's refusal, and its naming of the PIA
; in stage A's results, ruling R50, went with the gate: the flow-first
; plan's Task 8, call C11. A PIA that lets go after the round's probe is
; met by the console bank's probe at the fault's phrase, or by spk_n's
; between words, and the round goes on in NOPIABK; the next round's probe
; names it.)

; tick: after each frame: the keys, on a pass as on a fault (the
; cartridge: its pass loops, held 15 s a round, until a press; Task 2);
; the standalone's pass reads none (it never goes on).
	.ifdef STANDALONE
; The standalone's (the three-ways plan's Task 6; before it the keys were
; read as they are, no chip asked: its bytes of v0.15, md5 763fc278, given
; up on purpose, ruling R-3W). On a fault two functions, each by its three
; ways (framemac.asm's table: fnk, fnc), a way read only once its chip
; answers at this frame:
;   the code again              T       SELECT   down
;   the screen off while held   F       OPTION   up
; No go on: there is no suite here (SPACE, START and right do nothing: their
; lines, bits 3 and 7, are never looked at). The gates:
; - the console keys: P_GTIA (its answer in V across the rest: KFN and the
;   PIA's reads keep V);
; - the keyboard: P_POKEYQ with IRQEN as it is (the tune's count, bit 2).
;   No P_TIMER2 beside it (C5's second half: no room): an XL/XE's $FF bus
;   passes P_POKEYQ, and SKSTAT read from it has bit 2 up, no key down, so
;   nothing is taken from it; the tune's own count never ends there;
; - the sticks, both ports: PACTL, bit 2 set for the port (the rest of the
;   time $D300 is DDRA, bank 1's mask), must read its $3C back (bits 1-5:
;   bit 0 is zero page's flag, 6 and 7 its interrupt flags), and port A
;   three times alike. Not P_PIAF (170 bytes, and its bad way leaves DDRB,
;   bank 2's mask, at the probe's own value: the cartridge then runs the
;   round in NOPIABK, which the 8K has not): a bus that reads $FF or the
;   address's high byte fails the $3C at once, a varying one passes about 1
;   time in 2^21. The standalone's store is the PIA itself, never probed:
;   with the PIA out its rows read the bus anyway.
; Both act on a fresh press only (Y bit 6, set with none of their lines
; down, cleared by the restart: a SELECT held or stuck restarted the code
; every frame before). No other input acts. A pass reads none (it has
; nothing to play again and never goes on; row 22 is blank there).
tick	ISFAULT tk_f
	jmp snd			; (a pass: no keys)
tk_q	ldx #0			; (POKEY not answering: no key)
	beq tk_l
tk_f	clv			; V: GTIA's console port answers
	P_GTIA tk_g
	bit dtop		; (set: dtop's first byte, $70, has bit 6 set)
tk_g	P_POKEYQ tk_q,1		; (passed: X 0, KFN's none)
	KFN			; X: the key's function (fnk's index)
tk_l	lda PACTL		; the sticks: port A's register in,
	ora #4
	sta PACTL
	lda PACTL		; read back (the gate, above),
	and #$3E
	cmp #$3C
	bne tk_np
	lda PORTA		; the port three times alike
	cmp PORTA
	bne tk_np
	cmp PORTA
	beq tk_pa
tk_np	lda #$FF		; (the PIA not answering: no stick)
tk_pa	and fnk,x		; the key's lines with them
	tax
	lda PACTL		; DDRA back: the store
	and #$FB
	sta PACTL
	txa
	bvc tk_c
	ldx CONSOL		; the console keys' (V: P_GTIA passed)
	and fnc,x
tk_c	tax			; A and X: the functions' lines
	and #$33		; the code again's and the screen off's
	eor #$33
	bne tk_h
	tya			; none down: a press from now is fresh (Y bit 6)
	ora #$40
	tay
tk_on	lda #$22		; the screen on
	bne tk_od
tk_h	tya			; one down: as none, unless fresh
	and #$40
	beq tk_on
	txa
	and #$22
	eor #$22
	beq tk_of		; (not the code again: the screen off)
	ldy #Y_TUNE		; T, SELECT or down: the code again from the start,
	jmp skind		; the fresh bit out (until all are let go)
tk_of	lda #0			; F, OPTION or up: the screen off while held
tk_od	sta DMACTL
	jmp snd
fnk	FNTABS			; (framemac.asm's: a key's lines, the console keys')
fnc	= fnk+4
	.else
; The cartridge (the flow-first plan's Task 13: each input read only after
; its chip answers, at this frame; framemac.asm's groups). The probes, each
; frame: P_POKEYQ (IRQST's interrupt bits POKEY's own; IRQEN kept, its bits
; 1 and 2 the heartbeat's and the count's: call C5's keyboard, with the
; heartbeat snd's KBEAT looks at), failing: POKEY is lost, the round again
; from the console bank (hb_m, as a missed heartbeat; a frame sooner, so no
; key is read from a bus); P_PIAF for the sticks (the bad-PIA round, NOPIA,
; reads no port A), failing: the rest of the round is a bad-PIA round
; (pialost, ruling I-N1; before, A1 failing late read PACTL for port A, up
; and down held: the screen off and the code restarting every frame, the
; plan's review I2, re-review R3); GTIA's console port, P_GTIA, asked by
; the kernel in row 21 of this frame (frame.asm): its answer in V. Failing,
; no START, fire, SELECT or OPTION is read (before, GTIA out on a random bus
; went on by itself, audit #5, and with no RAM SELECT's noise restarted the
; code every frame).
; Then the three ways (ruling R-3W, the three-ways plan's Task 4;
; framemac.asm's KFN and INLINES: one byte, the functions' lines): SPACE,
; START or a stick's right goes on with Y bit 7 (PRESS: its lines seen up
; since, with the RAM passed), and all up sets it. T, SELECT or a stick's
; down plays the code again from the start, and F, OPTION or up turns the
; screen off while held, each on a fresh press only: Y bit 6, set when none
; of their lines is down (the 8 Mbit's show bank kept it free for this: call
; C2), cleared by the restart (else a SELECT held, or stuck, restarted the
; code for ever: more call 8, review I13). No other input acts: not any
; other key, not fire, not left. Go on is looked at first: SPACE and down
; together go on, never the code again too. With GTIA failing (V clear) the
; keyboard and the sticks give all three. Then the live row (LIVE: after V
; is read, its digits' ADC sets V). The probes take about 300 cycles, in the
; frame's blank.
tick	P_POKEYQ hb_m,1
	.ifndef NOPIA
	P_PIAF tk_o,pialost,pialost
	.endif
tk_o	tsx			; C: bank 1 not proved (nothing is known held: INLINES)
	cpx #1
	ldx #0			; (KFN's: no key)
	bcs tk_k
	lda R_STUCK		; a key held at the round's start (R_STUCK, read
	and #STK_KEY		; with bank 1 proved: the flow-first plan's Task 14,
	bne tk_l		; F4): the keyboard not read
tk_k	KFN			; the key's function (C5's keyboard, above)
tk_l	INLINES			; A and X: the functions' lines
	and #$88		; go on's
	eor #$88
	beq tk_u
	PRESS tk_so		; down: on, if Y bit 7
tk_u	txa			; up: Y bit 7, with the RAM passed (S: the lines in
	tsx			; A meanwhile)
	bne tk_v
	tax
	tya
	ora #$80
	tay
	txa
tk_v	tax
tk_so	txa			; the code again's and the screen off's
	and #$33
	eor #$33
	bne tk_h
	tya			; none down: a press from now is fresh (Y bit 6)
	ora #$40
	tay
tk_on	lda #$22		; the screen on
	bne tk_od
tk_h	tya			; one down: as none, unless fresh
	and #$40
	beq tk_on
	txa
	and #$22
	eor #$22
	beq tk_of		; (not the code again: the screen off)
; (Ruling T15-1, the flow-first plan's Task 15, fix round 1: with bank 1 not
; proved, S not 0, SELECT or down is the next round, rn_e, not the code alone.
; There the counts have no watchdog (wd_in: nowhere to count), so a note or
; gap whose timer 4 died in the middle of its count stays for good, the
; heartbeat, timer 2, still beating: this press is its way out by hand (a
; fault is never a dead end). The next round clears POKEY (main.asm's round:
; the stuck voice off), tests the RAM again, and its P_TIMER finds timer 4
; dead: the speaker's round. Nothing to lose with S not 0: no press goes on,
; Y bit 7 is never set, and the ROM phase's lines take SELECT the same way
; (romid/turn.asm, plain.asm: RIDEND). The fresh bit as before: Y is 0 at
; the next round's tune, so a SELECT held is one round, not round after
; round. rsnd and rn_e are here for the branch's reach: no jmp, 3 bytes, the
; show bank at its floor.)
tk_s	tsx
	bne rn_e
	tya			; T, SELECT or down: the code again from the start,
	and #$80		; the fresh bit out (until all are let go)
	tay
	jmp skind
; rsnd: spdone's ~2 s wait after a frame (and the keys; the heartbeat
; first, as snd's, hb_m): when the time is
; up, the next round (main.asm's round: the RAM test again, the code from
; its start; Task 2). Y's position meanwhile is RS_Y's, 31: no
; code reaches it (mksignals.py --positions: 31 positions at most, 0-30;
; skind goes on to sdone past a code's end before any frame), so tick
; tells the wait from the tune by it, not by a bit of its own (Y bit 6 is
; tick's fresh bit: the flow-first plan's Task 13).
RS_Y	= $3E			; (Y bits 0-5: position 31, the note)
rsnd	KBEAT hb_m,2,4,wd_in	; (the heartbeat first, then the time: snd's look)
rn_e	ldx #DEADBK		; done: the next round
	ldy #0
	jmp XBANK
tk_of	lda #0			; F, OPTION or up: the screen off while held
tk_od	sta DMACTL
	LIVE			; the live input row, with a good page (its sticks
				; after P_PIAF; its console digit as read: shown,
				; never acted on)
	tya			; on: the tune, or spdone's quiet wait (rsnd: Y's
	and #$3F		; position 31, past any code's end, its note bit 0)
	cmp #RS_Y
	bne tk_t
	jmp rsnd
tk_t	jmp snd
	.endif

; snd: the note or the gap still running: another frame; else on. The
; look (lineshow.asm's KBEAT: the heartbeat first, timer 2's, then the
; time, timer 4's; the flow-first plan's Task 11): the heartbeat missed,
; POKEY's timers are gone (hb_m: the round again from the console bank).
	.ifdef STANDALONE
snd	lda IRQST
	and #4
	beq sn_t
	jmp frame
	.else
snd	KBEAT hb_m,2,4,wd_in
	.endif
sn_t	tya
	and #1
	bne sn_g
	lda #0			; the note is over: silence, the border back
	sta AUDF1		; (0 between notes: each note's frequency is a
	lda #AUD_OFF		; new write)
	sta AUDC1
	ISFAULT sn_rf
	lda #C_GREEN
	bne sn_c
sn_rf	lda #C_RED
sn_c	sta COLBK
	iny			; the gap after it
	jmp skind
sn_g	iny			; the gap is over: the next note
	jmp skind

; skind: X = the kind at Y's position, then its note or gap (skret); past
; the code's end, sdone: skind.asm, the position logic this bank shares
; with the speaker's (spkbank.asm). The rest here is the tune's: sk_pa (a
; pause), skret and sdone.
	icl 'skind.asm'
sk_pa				; (A: the pause, 1-3)
	.ifdef SPEECH
	cmp #1			; the first pause: the fault, spoken
	bne sk_p0
	.ifdef NOPIA
	jmp spkf
	.else
	jmp sk_pf		; (spkf: SPKBK2's, below)
	.endif
sk_p0
	.endif
	.ifndef STANDALONE
	.ifndef NOPIA
	B1MASK			; a pause: with no RAM anywhere the ROM phase
	beq sk_p2		; in its place (rid_go)
	B2MASK
	beq sk_p2
	B3MASK
	beq sk_p2
	.endif
	jmp rid_go		; (NOPIA: always, bank 1 proved too: the PIA bad,
	.endif			; stage A can't read the OS; F3)
sk_p2	ldx #T_PAUSE
skret	tya
	and #1
	bne sk_gap
	.ifndef STANDALONE
	lda sk_ctl,x		; the note's clock, before its pitch and its
	sta AUDCTL		; start: from its first cycle at its own pitch
	.endif
	lda sk_frq,x		; the note: tone, the border's flash colour
	sta AUDF1
	lda #AUD_ON
	cpx #T_PAUSE
	bne skr1
	lda #AUD_OFF
skr1	sta AUDC1
	lda sk_col,x
	cpx #T_PAUSE
	beq skr2		; (a pause: the border as it is)
	sta COLBK
skr2	TIMERX sk_lnl,sk_lnh
	.ifdef STANDALONE
	jmp frame
	.else
	jmp wd_go		; (the count's watchdog, then the frames)
	.endif
sk_gap
	.ifndef STANDALONE
	lda #$09		; a gap: at 15 kHz (voice 1 silent)
	sta AUDCTL
	.endif
	TIMERX sk_gpl,sk_gph
	.ifdef STANDALONE
	jmp frame
	.else
	jmp wd_go
	.endif

; sdone: past the tune's end. A pass: its words, then its hold, then the
; next round (ph_n; the standalone stays, quiet); a fault plays its code
; again. (The speaker's: spkbank.asm's spk_end.)
sdone	ISFAULT sd_f
	.ifdef STANDALONE
	ldy #$7E		; (a position past the end: quiet frames)
	lda #0
	sta IRQEN		; (the timer never fires again)
	jmp frame
	.elseif .def SPEECH
	tya			; the pass's hold (spdone: position 16 on)?
	and #$20
	bne ph_n
	ldy #ST_PASS		; "dead test pass", then the hold, then the next
	jmp spk_n		; round. No crumb (ruling F9: nothing on a good
				; machine looks like a fault, and POKEY's is next
				; to the fault red): the border stays the pass's
				; green through its words
ph_n	tya			; a part of the hold is over (Y odd: its
	and #$3F		; position's gap; bit 7 tick's): the next part's
	cmp #$21+2*[PASSN-1]	; position, or after the last the next round
	bne ph_2		; (main.asm's round: the RAM test again)
	ldx #DEADBK
	ldy #0
	jmp XBANK
ph_2	iny
ph_t	lda #$09		; POKEY's voices 3 and 4 joined at 15 kHz (TIMERX's
	sta AUDCTL		; 64 kHz counts 1 s at most), polled as the notes
	lda #<T_PASSH		; are (snd: the kernel's frames meanwhile), with
	sta AUDF1+4		; the heartbeat (HBEAT: POKEY lost in the hold
	lda #>T_PASSH		; starts the round again, the flow-first plan's
	sta AUDF1+6		; Task 11)
	HBEAT
	jmp wd_go
	.else
	jmp handover
	.endif
sd_f	tya
	.ifdef STANDALONE	; (the code's own restart, every 7.3 s, keeps tick's
	and #$C0		; fresh bit: F, OPTION or up held keeps the screen
	.else			; off through it; Task 6's fix round 1: with it
	and #$80		; cleared the screen came back at the restart)
	.endif
	tay
	jmp skind

	.ifdef SPEECH
; The spoken results (8 Mbit): a phrase is a run of nodes (build.py's
; build/speech.asm: nword = the word's bank, nwidx = its entry there; the
; next node is the one after; a node with no bank, nword 0, ends it on
; POKEY, its nwidx the phrase's first node, for the same words again on
; the console speaker: sp_e, Task PO; node 1 ends it too: a key stopped the
; word). spk_n plays node Y's word: to
; its bank with A = its entry and Y = the next node, which the word bank
; (wordbank.asm) hands back (main.asm's phase). A fault's phrase is
; picked once (spkf), from the results; the START-released bit waits in
; PACTL bit 1 meanwhile (the words take Y). In the bad-PIA round (NOPIA:
; NOPIABK) nothing waits in the PIA (ruling F5): a key that stops a word
; there only stops it (spdone), and the next fresh press goes on.

; spkf, spk_c: a fault's phrase, picked (spkf.asm): NOPIABK's here; the
; PIA-good round's in the speaker's second bank (SPKBK2, the flow-first
; plan's Task 13, ruling T11-5: sk_pf below), out of this bank to give it
; room.
	.ifdef NOPIA
	icl 'spkf.asm'
	.endif

; spk_n: node Y's word, or (node 1) the phrase is over. A ROM-phase turn's
; node goes to the speech bank (romid/rspeak.asm), Y as it came, told two
; ways (ruling T12-6, task AT1: the turns always talk): with bank 1 proved
; by the phrase's mark in its page (R_TPG, framemac.asm: sp_m, before any
; probe, no PIA asked: the PIA may be the fault, and with the RAM good
; PACTL bit 1 is this bank's "START released"); with it not proved by the
; ROM phase's flag, PACTL bit 1 (sp_g, after the probe: with S not 0 no
; press sets it, tick's Y bit 7 is behind RAMOK, so bank 1's mask alone is
; asked, not banks 2 and 3's).
; Every word bank comes back here (speak.asm's sp_back), so first the PIA's
; probe (the flow-first plan's Task 8, call C12): failing, the round is a
; bad-PIA round (NOPIABK's own phrase, or this bank's with a PIA that let
; go since the console bank's probe): on to NOPIABK's phase with Y as it
; came, its spk_n there (no flag kept in the PIA, none read from it: F5);
; since Task 9's fix round 2 that with bank 1 proved alone, and with it not
; proved this bank's phrase is dropped, NOPIABK from its round's start
; (sp_nf). A turn with bank 1 not proved speaks only after the probe
; passed (romid/turn.asm's rd_vg); one whose PIA fails between its words
; goes the same way (its node is no NOPIABK node). One with bank 1 proved
; (its mark) asks the probe for the sticks alone (sp_sr): failing, START is
; still read and its phrase goes on. (NOPIABK's own spk_n: no probe,
; no ROM phase's node.) Before the probe (Task 9's fix round 2): NOPIABK's
; own words and, with bank 1 proved, any word after its mark go back to it
; with no probe (sp_n0 below): an intermittent PIA would pass the probe.
spk_n	cpy #SN_GO		; the "go on" entry (the flow-first plan's Task 9):
	bne sp_n0		; a fresh press in a ROM-phase turn, or one that
	RAMOK handover		; stopped a turn's word, with bank 1 proved
	ldx #DEADBK		; (romid/common.asm's GOON, by the console bank's
	ldy #0			; routing: no phrase's node, build.py): on, with
	jmp XBANK		; RAMOK asked again (R31; else the next round)
sp_n0
	.ifdef NOPIA
; (Task 9's fix round 2, ruling I-N1: with bank 1 proved a word NOPIABK
; plays can be of the show bank's own phrases: stage A's for another part,
; or the rest of one the show bank began, sp_np. They come back through the
; show bank's spk_n, so the round's mark that the rest of it is NOPIABK's
; goes in stage A's page, RAM proved this round: R_ROMBAD bit 5, which that
; spk_n asks before its probe. Stage A writes R_ROMBAD afresh each round,
; and nothing else reads bit 5. With bank 1 not proved NOPIABK speaks only
; its own phrases: their nodes say so.)
	B1MASK
	bne sp_nm
	lda $0400+$413
	ora #$20
	sta $0400+$413
sp_nm	cpy #SN_OVNP		; the over-voltage line is over on POKEY: its
	bne sp_m1		; speaker's pass (SPKBK2, which comes back with
	jmp sp_e		; SN_OV)
sp_m1	cpy #SN_OV		; (the speaker's pass over; or the show bank's own
	bne sp_o		; line, handed on by its sp_nf with bank 1 proved,
	jmp sh_ovn		; the probe failing as it came back: the same line,
				; so on to this bank's tune; Task 9's fix round 3:
				; build.py's nodeguard)
sp_o	cpy #SN_KNP		; a key stopped one of its own phrase's words
	bne sp_o1		; (speak.asm's sp_key): node 1
	ldy #1
sp_o1
	.else
; Back to NOPIABK with no probe (Task 9's fix round 2, ruling I-N1): a word
; of its own phrases (their nodes, NPNODE on, its over-voltage line's
; SN_OVNP, a key's SN_KNP: build.py), or with bank 1 proved its mark
; (R_ROMBAD bit 5: its spk_n) for a phrase of this bank's nodes. A probe that an
; intermittent PIA passes would take them into this bank's PIA-good flow,
; which reads DDRB as bank 2's result: a probe that failed this round left
; it at its own $00 or $04 (M-a).
; The probe failing (sp_nf): with bank 1 proved NOPIABK plays the rest of
; the phrase (its spk_n marks the round); with it not proved this bank's
; phrase is dropped and NOPIABK starts from its round's start (Y 0), as the
; console bank's cb_dr: there is no mark without RAM, and NOPIABK playing
; the rest would send its words back here, where the probe could pass.
	cpy #NPNODE
	bcc sp_m
	cpy #SN_GO		; (NPNODE to SN_OVNP; SN_GO went above, SN_OV is
	bcs sp_m		; this bank's own over-voltage line)
sp_np	ldx #NOPIABK
	jmp XBANK
sp_nf	B1MASK
	bne sp_n0p
	lda R_TPG		; a turn's phrase, the PIA bad: START's look alone,
	beq sp_np		; then its next word (sp_w)
	jmp sp_sc
sp_n0p	ldy #0
	beq sp_np		; (always: Y 0)
sp_m	B1MASK
	bne sp_p
	lda R_TPG		; a turn's node, or the key's node 1 that stopped
	bne sp_p		; its word (its mark: T12-6): the look first
	lda $0400+$413
	and #$20
	bne sp_np
sp_p	P_PIAF sp_g,sp_nf,sp_nf
sp_g
	.ifdef ROMID		; (deadtest.py --static walks this, up to sp_v)
	cpy #SN_OV		; the over-voltage line is over on POKEY (show's
	bne sp_o		; sh_ovy; no phrase has this node, build.py's
	jmp sp_e		; speech_asm and rid_speech_asm: asked first, as
sp_o				; with no PIA the flag below reads anything): its
				; speaker's pass, then the tune (SPKBK2's sw_ov)
	lda PACTL		; (bank 1 not proved: the ROM phase's flag)
	and #2
	beq sp_v
	B1MASK
	beq sp_v
	ldx #RIDSP
	jmp XBANK
sp_v	RIDPG0			; (not the ROM phase, or no more: its node page,
	.endif			; romid/common.asm, never left in the PIA)
; START or a stick's right between a phrase's words (the flow-first plan's
; Task 13, Task 12's review M4; F2: they act between words, a key stops one,
; C7; the three-ways plan's Task 4: the stick's right in fire's place, fire
; acts on no prompt): with go on's lines let go since the round began (PACTL
; bit 1, spkf's flag: a fresh press, the RAM passed), a stick's right (the
; probe passed above, sp_p; a held stick's lines up, R_STKM) or, GTIA's
; console port answering (P_GTIA), START: on (handover; before, by node 1
; and spdone, as a key's stop). One held from before the round's sample
; lets the phrase play. The same in a turn's phrase with bank 1 proved
; (R_TPG; task AT1's fix round 1, T2-4: a tap there was lost), where the
; flag isn't asked: a line down is a press since the round's start, one held
; from before it is masked here. Its PIA bad: START alone (sp_nf). (NOPIABK
; keeps no such flag, F5: there they wait for the phrase's end; a pass's
; phrase has none either: the next press goes on.)
	tsx			; (RAMOK, as bit 1's Y bit 7 had)
	bne sp_w
	lda R_TPG		; (a turn's: no flag asked)
	bne sp_sr
	lda PACTL
	and #2
	beq sp_w
sp_sr	lda PACTL		; the sticks (port A)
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
	bne sp_st
sp_sc	lda R_STUCK		; a console key held at the round's start (R_STUCK:
	and #STK_CON		; the flow-first plan's Task 14): START not read
	bne sp_w
	P_GTIA sp_w
	lda CONSOL		; START
	lsr
	bcs sp_w
sp_st	jmp handover
sp_w	tsx			; no press: a turn's node (its mark) on to the
	bne sp_x		; speech bank
	lda R_TPG
	beq sp_x
	ldx #RIDSP
	jmp XBANK
sp_x
	.endif
	cpy #1
	beq spdone
	ldx nword,y		; the word's bank (0: the phrase is over on POKEY)
	beq sp_e
	lda nwidx,y		; its entry there (XBANK keeps A)
	iny			; the next node
	jmp XBANK
; sp_e: a phrase is over on POKEY (Y its end node, or the over-voltage
; line's SN_OV, SN_OVNP): the same words again on the console speaker, in
; the speaker's second bank (spkbank2.asm's sw_go: Mike, 2026-12-18, each
; phrase on POKEY, then on the speaker, never both at once). It comes back
; to spdone (the PIA-good bank's phase 0, A SPK_E; NOPIABK's spk_n, node
; 1) or to the tune (A SPK_OVE; NOPIABK's, SN_OV). A key's node 1 has no
; speaker's pass: the phrase is over.
sp_e	lda #SPK_SWGO
	ldx #SPKBK2
	jmp XBANK

; spdone: first (the PIA good) POKEY's timer (P_TIMER: the flow-first
; plan's Task 11) and timer 2, its heartbeat (P_TIMER2: task AT1); one
; failing, sd_nt below: the hold and the wait are timed on them; then the screen back; a pass holds its results on it, then the next
; round; a fault, with no RAM anywhere, goes to the ROM phase (rid_go),
; else waits ~2 s quiet (rsnd's tick: then the next round).
; The pass's hold (Mike, 2026-11-27: "hold the dead test pass 15s total";
; 6 s on the screen before that, v0.15 none), in every round (Mike's answer
; 4 of 2026-11-27): 15 s from the results' first frame to the next round
; (deadtest.py's show-pass measures 14.96 s: where in a frame the hold
; begins). They show for 1.0 s while the charge
; plays, the screen is off while "dead test pass" is spoken, on POKEY and
; then on the console speaker (1.2 s each: Task PO, Mike's 2026-12-18
; ruling, the speaker's pass inside the 15 s), and then they stay 11.6 s
; more: PASSN parts of T_PASSH each (the timer counts 4.17 s at most), Y's
; positions 16 to 16 + PASSN - 1 (bit 5: past any note's; sdone tells them
; from the tune's end). A fresh SPACE, START or stick's right (tick: Y bit
; 7, a release seen with the RAM passed) ends the hold: on to the suite. A key
; while the words play only cuts them short (speak.asm), so the total can
; come up to 2.4 s under 15 s; the next press goes on.
PASSN	= 4			; the hold's parts (positions 16-31 at most)
T_PASSH	= 45302			; a part: 2.89 s at 15.7 kHz, to the end of its frame
				; (Task PO: 0.30 s less a part, the speaker's pass's
				; 1.20 s measured; before, 50012: 12.76 s in all)
	.if PASSN>16
	.error "the pass's hold: 16 parts at most (Y's positions 16-31)"
	.endif
; In the bad-PIA round (NOPIA): the PIA turn's phrase (NP_PIA: its turn
; can't speak its own, romid/turn.asm's rd_v) is the round's last: at its
; end (NP_PIAE) the next round, the screen still off (the turn's display
; list is not in this bank). Any other phrase's end, or a key that stopped
; a word (node 1: nothing says whether START was released before, F5), the
; ROM phase (rid_go: F3), with bank 1 proved too; a fresh key in the next
; round's tune goes on.
spdone
	.ifdef NOPIA
	cpy #NP_PIAE
	bne sd_np
	RIDEND
sd_np
	.else
	P_TIMER sd_nt		; POKEY's timer for what follows (below), and its
	P_TIMER2 sd_nt		; heartbeat (HBEAT; task AT1: timer 2 dead has its
				; words now, and every look would miss: hb_m, the code
				; again for good, the RAM never tested again)
	.endif
	lda #$22
	sta DMACTL
	ISFAULT sd_ff
	lda #C_GREEN		; the border's status (a pass's words paint no
	sta COLBK		; crumb, F9; a fault's paint POKEY's, spkf)
	ldy #$20		; (the hold's first part, position 16)
	jmp ph_t
sd_ff	lda #C_RED
	sta COLBK
	.ifdef NOPIA
	jmp rid_go
	.else
	cpy #1			; a key stopped the word (node 1: speak.asm, the
	bne sd_f0		; flow-first plan's Task 8): on, if START was
	lda PACTL		; released before (PACTL bit 1: the PIA-good
	and #2			; round's flag)
	beq sd_f0
	tsx			; but not a key held at the round's start (R_STUCK,
	bne sd_f0		; RAMOK: the flow-first plan's Task 14): it stops
	lda R_STUCK		; every word (C7), and is no press
	and #STK_KEY
	bne sd_f0
	lda KBCODE		; and only SPACE (the three ways: any other key stops
	and #$3F		; the word and no more; KBCODE keeps the key that
	cmp #$21		; stopped it, C7's own probe: no bus gives its $FB
	bne sd_f0		; three reads running)
	jmp handover
sd_f0	ldy #0
	lda PACTL
	and #2
	beq sd_f1
	ldy #$80
sd_f1	B1MASK
	beq sd_w
	B2MASK
	beq sd_w
	B3MASK
	beq sd_w
	jmp rid_go
; sd_nt: after a phrase, POKEY's timer doesn't run (probe.asm's P_TIMER,
; timers 3+4: the flow-first plan's Task 11; or timer 2, P_TIMER2): the pass's hold and the
; fault's quiet wait are timed on it, so neither comes. A phrase the
; speaker's bank picked (its first pause, POKEY's voice working with its
; timer 4 or 2 dead: spkbank.asm's sk_pa; or since the flow-first plan's Task
; 12 POKEY out's, on the speaker alone at its code's end: spkbank2.asm),
; or POKEY's timer lost while the words played: with no RAM anywhere the
; ROM phase (rid_go: its turns on the plain show, spoken: their voice
; probe is P_LINE, timers 1+2, or P_WSYNC), else the speaker's second bank
; with Y 1 (SPKBK2: POKEY out, its turns after the code, F14; else the
; next round, main.asm's round: the RAM test again, then the speaker's
; bank's code). The screen stays off (the words left it so; neither way
; has this bank's display list).
sd_nt	B1MASK
	beq sd_nr
	B2MASK
	beq sd_nr
	B3MASK
	beq sd_nr
	jmp rid_go
sd_nr	ldx #SPKBK2
	ldy #1
	jmp XBANK
sd_w	tya			; (the wait's position: RS_Y, tick's sign of rsnd)
	ora #RS_Y
	tay
	lda #$09
	sta AUDCTL
	lda #<31399
	sta AUDF1+4
	lda #>31399
	sta AUDF1+6
	HBEAT			; (with the heartbeat: rsnd's KBEAT)
	jmp wd_go
	.endif
	.endif

; rdisp: after a frame: tick (the keys, then the tune's note or gap, or
; spdone's quiet wait, rsnd: tick tells them apart by Y's position).
rdisp	jmp tick
	.ifndef STANDALONE
fnk	FNTABS			; (tick's: framemac.asm's)
fnc	= fnk+4
; Rows 22 and 23's fragments (frame.asm's fr_ko; text.txt's K3 lines; ruling
; T4-2: only the ways read now are named): two rows each, or a row and a
; blank one ($70), since the kernel sets no row after row 22 and ANTIC reads
; on; some start inside a line (the stick alone, the keyboard's code again
; and screen off). 8 bytes apart from a multiple of 8, so none crosses 1K.
; fr_ql, fr_qh: the fragment by the groups read, frame.asm's X (the show
; bank: bit 2 the keyboard, the console keys 2, a stick 1; NOPIABK,
; which reads no stick: the keyboard 2, the console keys 1).
	.align 8
	.ifdef NOPIA
fq_0	dta $42,a(DT_K3_NONE_L),$70,0,0,0,0
fq_c	dta $42,a(DT_K3_C_L),$70,0,0,0,0
fq_k	dta $42,a(DT_K3_K_L),$70,0,0,0,0
fq_kc	dta $42,a(DT_K3_KC_L),$42,a(DT_K3_KCTF_L),0,0
fq_b1	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_KCTF_L),0,0
fq_b1g	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_K_L+13),0,0	; (T=TONES  F=FLASH)
fr_ql	dta <fq_0,<fq_c,<fq_k,<fq_kc
fr_qh	dta >fq_0,>fq_c,>fq_k,>fq_kc
	.else
fq_0	dta $42,a(DT_K3_NONE_L),$70,0,0,0,0
fq_s	dta $42,a(DT_K3_S_L),$70,0,0,0,0
fq_c	dta $42,a(DT_K3_C_L),$70,0,0,0,0
fq_cs	dta $42,a(DT_K3_GO_L+6),$42,a(DT_K3_SO_L),0,0	; (START/right=GO ON)
fq_k	dta $42,a(DT_K3_K_L),$70,0,0,0,0
fq_ks	dta $42,a(DT_K3_KS_L),$70,0,0,0,0
fq_kc	dta $42,a(DT_K3_KC_L),$42,a(DT_K3_KCTF_L),0,0
fq_kcs	dta $42,a(DT_K3_GO_L),$42,a(DT_K3_TF_L),0,0
fq_nr	dta $42,a(DT_K3_NORAM_L),$42,a(DT_K3_TF_L),0,0
fq_nrg	dta $42,a(DT_K3_NORAM_L),$42,a(DT_K3_KS_L+15),0,0	; (T/down=TONES  F/up=FLASH)
fq_b1	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_TF_L),0,0
fq_b1g	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_KS_L+15),0,0
fr_ql	dta <fq_0,<fq_s,<fq_c,<fq_cs,<fq_k,<fq_ks,<fq_kc,<fq_kcs
fr_qh	dta >fq_0,>fq_s,>fq_c,>fq_cs,>fq_k,>fq_ks,>fq_kc,>fq_kcs
	.endif
	.endif

	.ifndef STANDALONE	; (the standalone has no room for it; rsnd and rn_e,
				; the wait after a round and the next round, are
				; in tick, next to tk_s's branch)
; hb_m: the heartbeat missed (snd's or rsnd's KBEAT: timer 2's bit didn't
; fall since the last look, or the time's bit read wrong): POKEY's timers
; are gone in the middle of a count (POKEY lost: an XL/XE's bus reads $FF,
; and a count on it never ends; the flow-first plan's Task 11, p1's call
; P4; before it a pass's hold stayed up for ever). The voice off, the screen
; off (the console bank has no display list), and the round again from
; the console bank (SHOW0, Y 0: its probes, then this bank's, which find
; POKEY out and go on to the speaker's bank: the code, the results page,
; the ROM phase's lines), with the RAM test's results as they are: no RAM
; test again, nothing kept.
hb_m	lda #AUD_OFF
	sta AUDC1
	lda #0
	sta DMACTL
	.ifdef NOPIA		; (NOPIABK: the next round, not the console bank's
	ldx #DEADBK		; routing again: its probe could pass an
	.else			; intermittent PIA in the middle of a bad-PIA round,
	ldx #SHOW0		; I-N1; the fix round's M1)
	.endif
	ldy #0
	jmp XBANK

; The counts' watchdog (the flow-first plan's Task 11, fix round 1, ruling
; T11-3: a fault is never a dead end). The heartbeat is timer 2, so a timer
; 4 that dies in the middle of a count (a note, a gap, the pass's hold, the
; fault's quiet) leaves its bit up and every look "not yet": the round
; stayed there for good (older than Task 11: the poll before it had the
; same wait). So each count also has a bound in frames, kept where this
; round's RAM test proved bank 1 (S 0, as F6's count: RAMOK): WD_AT in its
; page at $0400 (stage A's R_N, its scratch, free after it), set 0 as the
; count starts (wd_go) and counted at each look that finds the time not up
; (wd_in); at 256 (4.3 s on NTSC, 5.1 s on PAL: the longest count is the
; pass's hold's part, 3.18 s) the count never came: POKEY's timer 4 is
; taken as dead for the rest of the round, as a miss (hb_m: the round again
; from the console bank, whose P_TIMER then fails: the speaker's round).
; With bank 1 not proved there is nowhere to count (no register is free: Y
; the tune's state, A and X the kernel's each frame; no stateless bound
; exists, Task 15's finding): that wait has no end of its own, and its way
; out is by hand, SELECT or stick down: the next round (tick's tk_s, ruling
; T15-1; deadtest.py's pk-t4from-noram, -xl, -down). Uses X.
WD_AT	= $0400+$40C
wd_go	RAMOK wg_y
	jmp frame
wg_y	ldx #0
	stx WD_AT
	jmp frame
wd_in	RAMOK wi_y
	jmp frame
wi_y	inc WD_AT
	beq wi_x
	jmp frame
wi_x	jmp hb_m		; (256 looks: timer 4's count never came)

; sk_pf: the first pause's phrase, picked in the speaker's second bank
; (SPKBK2's spkf, spkf.asm: the flow-first plan's Task 13, ruling T11-5),
; with A = SPK_PICK and Y as it is (bit 7: START let go since the round
; began); the screen off first (this bank's display list isn't there; the
; console bank would turn it off for the words anyway).
	.ifndef NOPIA
sk_pf	lda #0
	sta DMACTL
	lda #SPK_PICK
	ldx #SPKBK2
	jmp XBANK
	.endif

; rid_go: with no RAM anywhere, in the fault round's pause, the ROM phase
; (romid/common.asm): the regions and the chips, a turn at a time, each in
; its own banks; it comes back to phase 0 (the code again).
rid_go	RIDGO

DT_NEEDRAM = DT_BLANK		; row 12 blank: the chips have their own turns

; ROW9: row 9's fragment (frame.asm): stage A's OS line, else (on into
; fr_n9) blank: the ROM phase shows its lines in its own banks.
.macro ROW9
	OSROW $3C0,fr_o9
.endm

; pialost: the kernel's over-voltage probe failed (framemac.asm's OVERVOLT,
; row 20 every frame of a fault with bank 1 bad, and fr_ov before the tune:
; P_PIAF there). The flow-first plan's Task 9, fix round 2, ruling I-N1: a
; P_PIAF that fails at any point of a PIA-good round makes the rest of
; that round a bad-PIA round. Its bad way writes back nothing it read
; (M-a), so DDRB, bank 2's result, holds the probe's own $00 or $04 now,
; which the kernel's rows 6 and OSROW and this bank's flow (sk_pa, spkf,
; spdone) would read as bank 2's mask (BANK 2 OK on a bank with no RAM,
; rows 9-23 from $4000, no ROM phase). So nothing here reads the store
; again: the screen off (this bank's display list), the voice off, and
; NOPIABK from its round's start (Y 0), as the console bank's cb_dr: its
; rows by S, the PIA's code and line last; the next round's probe asks
; again.
	.ifndef NOPIA		; (NOPIABK's OVERVOLT is OVERVOLTNP: no probe)
pialost	lda #0
	sta DMACTL
	lda #AUD_OFF
	sta AUDC1
	ldy #0
	ldx #NOPIABK
	jmp XBANK
	.endif

; sh_spk: POKEY out (show's probes failed; the design's check 3): the
; speaker's round, in a bank of its own (spkbank.asm: the flow-first plan's
; Task 1, call C2), from its start (Y = 0): the bad-PIA round's (NOPIA),
; SPKNPBK (Task 8). (The PIA-good round's probes are SPKBK2's since Task 13,
; its s2_spk: this bank's copy, with no caller since, went with Task 15:
; Task 14's review M3.)
	.ifdef NOPIA
sh_spk	ldx #SPKNPBK
	ldy #0
	jmp XBANK
	.endif

	.endif
	icl 'frame.asm'
