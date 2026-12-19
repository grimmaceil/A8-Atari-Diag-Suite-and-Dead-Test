; The speaker's bank (SPKBK, the 8 Mbit cartridge: build.py puts it after
; test 2's bank, build/ridbanks.asm's number; main.asm assembles it with
; DTBANK = SPKBK): the dead test's round with POKEY out, moved out of the
; show bank to give that bank room (the flow-first plan's Task 1, call C2;
; review I6). The show bank's probes (show: P_POKEY0, P_TIMER; since the
; flow-first plan's Task 13 asked in SPKBK2, its s2_spk) fail and it
; comes here, to $A003 with Y = 0 (show.asm's sh_spk), main.asm's phase
; then spk_loop: the round as it was in the show bank, the same code.
; (With Y not 0, SPKBK2's first-pause look comes back: sk_nv, sq_p3.)
; From here it goes on to the suite (main.asm's handover, with its POKEY
; gate: ruling R52, every bank that can go on carries it; its PIA gate
; went with the flow-first plan's Task 8); after the
; code the next round (spk_end: main.asm's round, the RAM test again; the
; flow-first plan's Task 2). It never comes back to the show bank.
; The code's end is in the speaker's second bank (SPKBK2: spkbank2.asm;
; the flow-first plan's Task 12, ruling T11-2: this bank's 1K floor stands
; for new work, so it moved, a bank move), which shows nothing: the screen
; off on the way. With POKEY out the fault's words are spoken there first,
; on the speaker alone (Task 12).
; Assembled again with NOPIA as SPKNPBK (the bad-PIA round's speaker, the
; flow-first plan's Task 8: NOPIABK's sh_spk): the same round reading no
; PIA (framemac.asm's NOPIA forms: the store by S alone, ISFAULT always a
; fault, OVERVOLTNP), no sticks, no RAM line on POKEY out's screen (no
; bank 2 or 3 result), and after the code always the ROM phase's turns
; (F3: stage A can't read the OS with the PIA bad), RIDGO setting no PIA
; flag.
; With POKEY out (probe.asm's P_POKEYOUT, the out rule; ruling F14, the
; POKEY-out plan's Task P2) the round never goes on by itself: after the
; code the ROM phase's turns, with the RAM good too (spk_end: SPKBK2's
; sq_eo, RIDGO), then the next round; and since the flow-first plan's Task
; 12 the fault's words before them, on the speaker alone (SPKBK2:
; P_POKEYOUT and P_WSYNC). Since Mike's ruling F14-2 (2026-12-19) a press
; goes on with bank 1 proved: the keyboard is never read (POKEY's registers
; read the empty bus), but START or fire (P_GTIA) and a stick's left or
; right (P_PIAF) are, between beeps (spk_k's sq_kb), with the results page
; on screen (row 22 START=GO ON: conbank.asm's KEYPICK). With bank 1 not
; proved nothing is read, F14's loop (its own screen, sq_o: the RAM's
; line, row 22's notice).
; "Out" is kept nowhere: each of those places asks the probe again. With
; over-voltage (POKEY and another unrelated part bad: framemac.asm's
; OVERVOLT) the verdict comes first (sq_m; with POKEY out its own screen,
; sq_mo, before the RAM's: Task D1). With nothing of POKEY's it needs
; no frame kernel: its screen is a display list ANTIC runs by itself
; (sp_dl), the title row (main.asm's scr, screen0.asm), one line (text.txt's
; SPK: build/dtextspk.asm) and the font (main.asm: FONTAT). Where a RAM page
; passed, the results page instead (the flow-first plan's Task 11, call
; C16: the console bank built it in that page, conbank.asm's PGB; sq_scr
; shows it, every result on screen while the code plays). POKEY there with
; a part bad (its timer 4 dead, say: the flow-first plan's Task 11): the
; keyboard read where C5 trusts it (spk_k: P_POKEYQ and P_TIMER2), and the
; first pause speaks the fault's phrase where POKEY's voice works
; (sk_pa). No RAM, no stack, no zero page, but stage A's results
; read with the RAM passed, the results page's marker (sq_scr), FX1's
; store, and ho_go's (deadtest.py --static walks it: static_speaker,
; static_handover, static_show_stores).
	icl 'framemac.asm'	; (ISFAULT, RAMOK, SETDL)
	icl 'probe.asm'		; (P_POKEYOUT: main.asm's handover, its POKEY gate;
				; P_PIAF: sq_o's; P_POKEY0, P_LINE: sk_pa's)
	icl 'kinds.asm'		; (the kinds' numbers, the signals' tables, V16_*)

; SPRBIT first: X = first + the lowest set bit's number in A (not 0): a
; bank's RAM line (sq_o). Uses A and X.
.macro SPRBIT
	ldx #:1
sb_l	lsr
	bcs sb_x
	inx
	bne sb_l
sb_x
.endm

; sk_col: each kind's flash colour (the border while its beep plays: as the
; tune's, build/signals.asm's; deadtest.py --static checks it).
sk_col	SG_SK_COL

; skind: kind X at Y's position (the show bank's position logic, the
; same file); sk_pa: a pause position (below).
; The first pause's note in an over-voltage round (framemac.asm's OVERVOLT;
; the specific-diagnoses plan's Task D1): the code is over, and the screen
; is chosen again (sq_p3, sq_scr with Y not 0): with POKEY out the RAM's
; screen follows the verdict's for the three pauses (sq_o).
	icl 'skind.asm'
; The pauses (the flow-first plan's Task 11). The first speaks the fault's
; phrase where POKEY's voice works (P_POKEY0 and P_LINE pass: POKEY there,
; its timer 4 dead, say): to the show bank's phase 0 with A SPK_PICK
; (framemac.asm; main.asm's phase: its spkf picks the phrase from the
; results, through the console bank to its spk_n), whose spdone after it
; finds POKEY's timer dead (P_TIMER): with no RAM anywhere the ROM phase,
; else the next round. In an over-voltage round (OVERVOLT: POKEY and
; another part, the RAM with no RAM) A SPK_OV instead: "check the power
; supply" first, then the fault's phrase (Mike's D1; the fix round's ruling
; T11-1). The START-released bit (Y bit 7) isn't carried: a
; key while the words play only stops them, and the next round's code
; reads the keys again. With no voice (POKEY out: its words come at the
; code's end, on the speaker alone, SPKBK2's; the flow-first plan's Task
; 12) it is a pause, and in an over-voltage round the screen is chosen
; again (sq_p3, below: with no RAM the RAM's screen for the pauses). The
; bad-PIA round's speaker (SPKNPBK) has no words (NOPIABK's phase 0 has
; many ways in: no SPK_PICK there). The second and third pauses, with no
; RAM anywhere, run the ROM phase's turns (spk_end: SPKBK2, its words first
; with POKEY out; SPKNPBK's own sq_eo), as the show bank's pauses do; with
; RAM they are pauses.
; Since the flow-first plan's Task 13 (ruling T11-2: this bank's 1K floor
; for new work, so a bank move) the first pause's look is SPKBK2's
; (spkbank2.asm's s2_1, A SPK_P1, Y the state): the screen off first (no
; display list there), and with no voice it comes back here (main.asm's
; phase, Y not 0): A SPK_NV, the pause plays, the screen on again (sk_nv);
; A SPK_NVO, an over-voltage round, the screen chosen again (sq_p3).
sk_pa	cmp #1
	beq sk_p1
	jmp sk_p2
sk_p1	tya
	lsr
	bcc sk_p1n
	jmp sk_pp		; (its gap)
sk_p1n
	.if [.def SPEECH] .and [.not .def NOPIA]
	lda #0			; the screen off: POKEY's voice is asked in SPKBK2
	sta DMACTL		; (its s2_1, Y the state), and the words keep it off
	lda #SPK_P1
	ldx #SPKBK2
	jmp XBANK
sk_nv	lda #$22		; (SPKBK2's A SPK_NV: no voice) the screen on again,
	sta DMACTL		; the pause plays
	jmp sk_pp
	.else
	OVERVOLT sq_p3,1
	jmp sk_pp
	.endif
sk_p2	tya
	lsr
	bcs sk_pp		; (its gap)
	B1MASK			; with no RAM anywhere: the turns now
	beq sk_pp
	B2MASK
	beq sk_pp
	B3MASK
	beq sk_pp
	.ifdef NOPIA
	jmp sq_eo
	.else
	jmp spk_end		; (SPKBK2: the turns, POKEY out's words first)
	.endif
sk_pp	ldx #T_PAUSE
	jmp skret

; The speaker (POKEY out: the show bank's probes failed; the design's
; check 3). In the tune's place, with nothing of POKEY's: the title row
; and one ready-made line (text.txt's SPK), from a display list ANTIC runs
; by itself (sp_dl; the results page, sq_scr); the code on GTIA's speaker,
; CONSOL bit 3, bits 0-2 written 0 (the Altirra Hardware Reference Manual, p
; 436). On a 400/800 that is the speaker inside the case; on an XL/XE it is
; in the TV's sound. Every beep and gap is a counted loop in A and X (no
; POKEY timer, no VCOUNT, no WSYNC). Which beep: the tune's own position
; logic (skind.asm, this bank's copy): skret plays kind X here (spk_note),
; a pause position is sk_pa's (the first pause's words; the second's turns
; with no RAM), and past the end (sdone) is spk_end. Y as the tune's: bit
; 7 every trusted go-on input seen up since the loop began, GTIA's console
; port answering at the last look (with the RAM passed only), bit 6 the
; fresh bit (spk_k: SELECT's and OPTION's, or with GTIA failing every
; input's), bits 1-5 the position, bit 0 the note (0) or the gap after it
; (1). A fresh press (START or fire with bit 7 set) is looked at once a
; period of a tone and once a half unit of quiet (stick 1's fire: their 17
; cycles; both sticks' at spk_k), and one read down cuts the beep short
; for spk_k's look, which asks GTIA again before it goes on (a GTIA that
; failed since the last look reads the bus there: Task 13's review I3).
; Between beeps (spk_k, after each note): the inputs, each read only after
; its chip answers (the flow-first plan's Task 13). With the RAM bad it
; never goes on: round after round.
; The tones: AUDF n's pitch, POKEY's 63921 / 2(n + 1) Hz, a half period of
; 28 x (n + 1) CPU cycles; the lengths: the tune's, in its units (256 scan
; lines, 16.3 ms), a tone's 256 periods at most (a long beep's 0.58 s, not
; 0.6; the closer's at 213 Hz, AUDF 149, lower than the tune's, so that
; its 256 periods are its 1.2 s: signals.txt's closer15). The quiet: half
; units (1.4 s after doom is 172).
; (On a real machine memory refresh and ANTIC's fetches take about one
; cycle in ten: the beeps come out that much lower and longer than the
; tune's.)
SPK_U	= 256*114		; a unit, in CPU cycles
SPK_IT	= 19			; a delay loop's turn (7 nops, sbc, bne), cycles
SPK_KEY	= 17			; the keys' look in a period, cycles
SPK_HK	= 247			; a half unit (14592 cycles): turns of 59 (27 nops)

; NOCROSS n: the next n bytes inside one page, with NOPs before them if
; not (a branch taken to another page costs a cycle more: a counted
; loop's time).
.macro NOCROSS
	.if [*&$FF]+:1>$100
	:[$100-[*&$FF]] nop
	.endif
.endm

; POKEY out is a fault (FX1, ruling R41; call P1): with the RAM passed,
; stage A ran from $0400, and its R_ROMBAD there gets bit 3, POKEY's, as
; stage A's own check would set it, before any ISFAULT: so the speaker's
; screen is red and plays POKEY's code (doom, six long, one short), never
; the charge. (The speaker loop's one store to RAM: deadtest.py --static
; checks it is this one, behind the RAMOK.) With the RAM bad its fault is
; the RAM's. With it bit 6, this round's own mark: the round that reads
; the last resort (spk_k's stick left or right), which the next round's
; door counts (spkbank2.asm's s2_dg: the flow-first plan's Task 15, review
; I1). Not bit 3: stage A sets that for any POKEY part bad (RANDOM stuck,
; timer 1 dead), whose round is the show bank's, and reads no stick.
spk_loop RAMOK sq_pk
	jmp sq_go
sq_pk	lda $0400+$413		; (R_ROMBAD)
	.ifdef NOPIA		; (SPKNPBK: with it the bad-PIA round's mark, bit 5,
	ora #$28		; as NOPIABK's show sets it: the next round's door
	.else			; reads it, spkbank2.asm's s2_dr: the flow-first
	ora #$48		; plan's Task 15, ruling I-N1; SPKBK: bit 6, above)
	.endif
	sta $0400+$413
sq_go	lda #0
	sta DMACTL
	sta GRACTL		; (no trigger latch: TRIG0 read as it is)
	sta GRAFP0
	sta COLPF2
	sta CONSOL		; (the speaker at rest, the console lines let go)
	lda #>FONTAT
	sta CHBASE
	lda #2			; inverse characters shown (the title)
	sta CHACTL
	lda #C_LUM
	sta COLPF1
	ISFAULT sq_lf		; the border: red on a fault (always, since FX1's
	lda #C_GREEN		; guard)
	bne sq_lc
sq_lf	lda #C_RED
sq_lc	sta COLBK
; sq_scr: the screen. First the results page (the flow-first plan's Task
; 11, call C16; review I4): POKEY's probes failed at the round's start
; and a RAM page passed, so the console bank built it there (its title,
; the verdict, SPKLINE, the RAM's line, stage A's rows 9-15, row 22's keys
; and the page's own display list at B+$380; the marker B+$3BF = $A5:
; conbank.asm's PGB): the first good bank's page (the store, as the
; console bank picked it; the bad-PIA round's only bank 1's, by S), its
; list where the marker is there. The RAM test rewrites every bank each
; round, so a marker is this round's. Else as before.
sq_scr	B1MASK
	bne sq_g2
	lda $0400+PG_MK
	cmp #PG_MARK
	bne sq_np
	SETDL [$0400+PG_DL]
	jmp sq_on
sq_g2
	.ifndef NOPIA
	B2MASK
	bne sq_g3
	lda $4000+PG_MK
	cmp #PG_MARK
	bne sq_np
	SETDL [$4000+PG_DL]
	jmp sq_on
sq_g3	B3MASK
	bne sq_np
	lda $8000+PG_MK
	cmp #PG_MARK
	bne sq_np
	SETDL [$8000+PG_DL]
	jmp sq_on
	.endif
sq_np				; POKEY out (the out rule): its own screen
	.ifdef NOPIA
	P_POKEYOUT sq_o
	.else
	bvs sq_o		; (asked in SPKBK2 as it came here, its answer in V:
	.endif			; spkbank2.asm's s2_spk, s2_nvo; the flow-first plan's
				; Task 14, a bank move to give this bank room)
	OVERVOLT sq_m,1		; over-voltage (below): the verdict over SPKLINE
	RAMOK sq_dp		; POKEY there, a part of it bad: the title and
	SETDL sp_dl		; SPKLINE; with the RAM passed stage A's detail row
	jmp sq_on		; under it, its parts by name (sp_dlp: Task D2)
sq_dp	SETDL sp_dlp
sq_on	lda #$22
	sta DMACTL
	cpy #0			; (the round's start: Y as the phase gave it)
	beq sq_c0
	jmp sk_pp		; the first pause (sq_p3): on with it
sq_c0	jmp skind		; the code from the start

; sq_o: POKEY out (probe.asm's P_POKEYOUT; the POKEY-out design, ruling
; F14): the round's screen while its code plays: the title, SPKLINE, the
; RAM's line in row 9 and in row 22 POKEY OUT: NO KEYS, IT LOOPS BY ITSELF
; (D5). The RAM's line is the first RAM fault as the code and the serial
; console tell it (console.asm's CONRAM1, the same order): bank 1 with no
; RAM, zero page, the stack, its lowest bad bit; else bank 2's; else bank
; 3's; else RAM PASS (build/dtextspk.asm: 28 ready-made lines, sp_rl and
; sp_rh their lists, SPR_<name> their numbers). With the PIA bad (P_PIAF,
; asked first: its writes are failsafe) banks 2 and 3's results are not to
; be read from it: the round goes on in SPKNPBK, the bad-PIA round's
; speaker, which has no RAM line (sp_dlo: the flow-first plan's Task 8;
; the hand-on, sq_pl, its Task 9's fix round 2).
; Over-voltage first (framemac.asm's OVERVOLT, with POKEY one part already:
; the specific-diagnoses plan's Task D1): POKEY bad and another unrelated
; part, and the verdict, MANY FAULTS: CHECK THE POWER SUPPLY, is the first
; line under the title, in the blank row's place: with POKEY there sp_dlm
; (the title, the verdict, SPKLINE), all round. With POKEY out the verdict
; has a screen of its own, the loop's first: sp_dvo (the title, the
; verdict, SPKLINE, row 22's notice) while the code plays, and then, from
; the code's first pause (sk_pa: sq_p3 comes round to sq_scr again, Y not
; 0), the RAM's screen as before for the three pauses (a RAM line's list
; has no room for the verdict too: 28 more lists don't fit this bank).
; Asked at the round's start and at that pause, and kept nowhere. The
; words, "check the power supply" first, come at the code's end, on the
; speaker alone (SPKBK2: the flow-first plan's Task 12).
sq_o	cpy #0			; the first pause: the RAM's screen (below)
	bne sq_o2
	OVERVOLT sq_mo,1	; the round's start: over-voltage, the verdict's
sq_o2
	.ifndef NOPIA		; (SPKNPBK, the bad-PIA round: no RAM line, no probe:
	P_PIAF sq_or,sq_pl,sq_pl	; which code runs says it, F5)
; sq_pl: the probe failed (the flow-first plan's Task 9, fix round 2,
; ruling I-N1): from here the round is a bad-PIA round. Its bad way left
; DDRB, bank 2's result, at its own $00 or $04 (M-a), and this bank reads
; the store with no probe (skind's skf, spk_end; sq_or at the next pause
; after a probe that passes), so it goes on in SPKNPBK, the bad-PIA round's
; speaker, from its round's start (Y 0): the screen off (this bank's
; display list) first.
sq_pl	lda #0
	sta DMACTL
	ldy #0
	ldx #SPKNPBK
	jmp XBANK
	.else
	SETDL sp_dlo
	jmp sq_on
	.endif
sq_m	RAMOK sq_mp		; (with the RAM passed the detail row too: Task D2)
	SETDL sp_dlm
	jmp sq_on
sq_mp	SETDL sp_dlmp
	jmp sq_on
sq_mo	SETDL sp_dvo
	jmp sq_on
; sq_p3: the first pause of an over-voltage round (sk_pa): the screen off
; while its list is changed (ANTIC must not fetch from a pointer half
; written), then the choice again, sq_scr (sq_on turns it on and goes on
; with the pause). With POKEY there it is sp_dlm again.
sq_p3	lda #0
	sta DMACTL
	jmp sq_scr
	.ifndef NOPIA
sq_or	B1MASK
	beq sq_r2
	cmp #$FF
	bne sq_r1
	ldx #SPR_NONE
	jmp sq_rs
sq_r1	lda PACTL
	and #1
	beq sq_r1s
	ldx #SPR_ZP
	jmp sq_rs
sq_r1s	lda PBCTL
	and #1
	beq sq_r1b
	ldx #SPR_ST
	jmp sq_rs
sq_r1b	B1MASK
	SPRBIT SPR_B1
	jmp sq_rs
sq_r2	B2MASK
	beq sq_r3
	cmp #$FF
	beq sq_r3
	SPRBIT SPR_B2
	jmp sq_rs
sq_r3	B3MASK
	beq sq_rp
	cmp #$FF
	beq sq_rp
	SPRBIT SPR_B3
	jmp sq_rs
sq_rp	ldx #SPR_PASS
sq_rs	lda sp_rl,x
	sta DLISTL
	lda sp_rh,x
	sta DLISTH
	jmp sq_on
	.endif

; spk_end: past the code's end (skind's sdone). A fault: its code is
; over (its three pauses are in it): in this bank the speaker's second
; (SPKBK2: the flow-first plan's Task 12, ruling T11-2), the screen off
; (its display list is this bank's): with POKEY out the fault's words on
; the speaker alone, then the ROM phase's turns after the code (its
; sq_eo); with no RAM anywhere (POKEY there, a part of it bad: its timer 4
; dead, say) the turns too, as the show bank's fault with no RAM goes to
; them (show.asm's rid_go: the specific-diagnoses plan's Task D2); else
; the next round (main.asm's round: the RAM test again, then this bank
; again while POKEY is out; the flow-first plan's Task 2). Since the
; flow-first plan's Task 11 a round with no RAM
; anywhere comes to the turns sooner: after the first pause's words (sk_pa,
; the show bank's spdone: P_TIMER fails) or at the second pause (sk_p2);
; this end's no-RAM way stays for a code with no pauses (none has: every
; fault's code ends in three). Since FX1's guard (spk_loop) the speaker
; never has a pass, and it has no tones for the charge (spk_note).
; The bad-PIA round's speaker (SPKNPBK) keeps its own end here: the turns
; always (F3: stage A can't read the OS with the PIA bad), a pass's three
; pauses (never: ISFAULT is always a fault with NOPIA).
sdone
spk_end
	.ifdef NOPIA		; (SPKNPBK, the bad-PIA round: the turns always,
	jmp sq_eo		; F3: stage A can't read the OS with the PIA bad)
sq_ef	ISFAULT sq_rd
	tya
	lsr
	and #$1F
	cmp #4+3
	bcs sq_rd
	ldx #T_PAUSE
	jmp spk_note
sq_rd	ldx #DEADBK
	ldy #0
	jmp XBANK

; sq_eo: the code over (its three pauses in it): the ROM phase's turns, the
; bad-PIA round's (SPKNPBK, NOPIA: the flow-first plan's Task 8) always,
; with no probe: its RIDGO sets no PIA flag (romid/common.asm), and no turn
; speaks with the PIA bad (romid/turn.asm's rd_v; the PIA's turn hands its
; phrase to NOPIABK). (SPKBK's: SPKBK2's sq_eo, its P_PIAF first.)
sq_eo
rid_go	RIDGO
	.else
	lda #0			; SPKBK: the end in SPKBK2 (Y 0), the screen off
	sta DMACTL
	tay
	ldx #SPKBK2
	jmp XBANK
	.endif

; SPKK kind, units, audf, tone: kind's beep, units long at AUDF audf's
; pitch: X its periods (0: 256), then the tone's loop.
.macro SPKK
	cpx #:1
	bne sk_n
	.if [:2*SPK_U+28*[:3+1]]/[56*[:3+1]]>=256
	ldx #0
	.else
	ldx #[:2*SPK_U+28*[:3+1]]/[56*[:3+1]]
	.endif
	jmp :4
sk_n
.endm

; spk_note: kind X at Y's position (skind's skret): its note (Y bit
; 0 clear: the border flashes its colour, as the tune's) or the gap after
; it (set). The kinds and lengths are the tune's, from signals.txt as its
; tables are (build/signals.asm: SG_SPKK, a SPKK line for each kind the
; file gives a speaker pitch, at that pitch's tone block sq_t<AUDF>; sp_gq;
; SG_SPK_PAUSE): the closer at its speaker pitch (213 Hz, AUDF 149), not
; the tune's 15 kHz one, as SPKTONE takes AUDF n's 64 kHz pitch; a count's
; last and fourth kinds (T_ALONG7 ...: the signals' Task 15) their note's
; pitch and their own quiet; and none for the charge's, T_J1 to T_J1+3
; (the file gives them none): the speaker never plays a pass (FX1's
; guard, spk_loop), so they have no SPKK (call P2), and one would fall to
; spk_nd, silent (deadtest.py --static checks it). The chip marker's
; blips, at the charge's last pitch (780 Hz, AUDF 40), are kinds of their
; own (T_MK1, T_MK1+1) with their tone block, sq_t40.
skret
spk_note tya
	and #1
	beq sq_n0
	jmp sq_gp		; (past SG_SPKK's lines: a branch can't reach)
sq_n0	cpx #T_PAUSE
	bne sq_nt
	ldx #SG_SPK_PAUSE	; a pause: as long as the tune's, quiet
	jmp spk_sil
sq_nt	lda sk_col,x
	sta COLBK
	SG_SPKK
	jmp spk_nd		; (no other kind comes)
sq_gp	lda sp_gq,x		; the gap: its half units (0: none)
	bne sq_g
	jmp spk_k
sq_g	tax
	jmp spk_sil
sp_gq	SG_SP_GQ
	.if *-sp_gq<>T_KINDS
	.error "sp_gq: one gap for each kind, as sk_gpl's"
	.endif

; spk_sil: X half units (128 scan lines' time, 8.2 ms) of quiet, a
; counted loop in A; a fresh press, looked at once a half unit, ends it at
; spk_k's look (sq_kn: GTIA asked again before START or fire goes on; from
; a gap or a pause alike, Y's bit 0 as it is). Then spk_k. Uses A and X.
; (In one page: SPK_SILN bytes.)
SPK_SILN = 55
spk_sil	NOCROSS SPK_SILN
sq_s0	sec			; (sbc #1 from 1 up never borrows: C stays set)
sq_q	lda #SPK_HK
sq_1	:27 nop
	sbc #1
	bne sq_1
	tya
	bpl sq_qn
	lda CONSOL		; START (bit 0) or fire: 0 when down
	and TRIG0
	lsr
	bcs sq_qn
	jmp sq_kn		; (one down: spk_k's look, P_GTIA first)
sq_qn	dex
	bne sq_q
	jmp spk_k
	.if *-sq_s0<>SPK_SILN
	.error "spk_sil: SPK_SILN is its size"
	.endif

; SPKTONE audf: the speaker's tone at AUDF audf's pitch, X periods (0:
; 256): CONSOL bit 3 high, then low, each half a counted loop in A
; (SPK_IT cycles a turn). After each period a fresh press is looked at (the
; keys' look takes SPK_KEY cycles of the low half): one down ends the note
; there (spk_nd: the border back, then spk_k's look, P_GTIA before START or
; fire goes on). Then spk_nd. Uses A and X. (In one page: SPK_TN bytes.)
SPK_TN	= 56
.macro SPKTONE
	.if [28*[:1+1]-7]/SPK_IT>255 .or [28*[:1+1]-12-SPK_KEY]/SPK_IT<1
	.error "SPKTONE: the pitch is out of the delay loop's range"
	.endif
	NOCROSS SPK_TN
st_0	sec			; (sbc #1 from 1 up never borrows: C stays set)
st_p	lda #8
	sta CONSOL
	lda #[28*[:1+1]-7]/SPK_IT
st_1	nop
	nop
	nop
	nop
	nop
	nop
	nop
	sbc #1
	bne st_1
	sta CONSOL		; (A 0: low)
	lda #[28*[:1+1]-12-SPK_KEY]/SPK_IT
st_2	nop
	nop
	nop
	nop
	nop
	nop
	nop
	sbc #1
	bne st_2
	tya			; a fresh press: the note over, spk_k's look
	bpl st_n
	lda CONSOL
	and TRIG0
	lsr
	bcs st_n
	jmp spk_nd
st_n	dex
	bne st_p
	jmp spk_nd
	.if *-st_0<>SPK_TN
	.error "SPKTONE: SPK_TN is its size"
	.endif
.endm
; The tone blocks: one for each speaker pitch signals.txt names (its
; [elements]' speaker column), sq_t<AUDF> at AUDF's pitch: SG_SPKK's lines
; jump to them by that name, so a pitch with no block here stops the build.
sq_t72	SPKTONE 72		; long
sq_t35	SPKTONE 35		; short
	.if SG_CLOSER_V16	; (closer.v16: v0.16's closer, 220 Hz for 0.6 s)
sq_t144	SPKTONE 144		; closer15
	.else
sq_t149	SPKTONE 149		; closer15 (213 Hz: its 256 periods are 1.2 s)
	.endif
sq_t47	SPKTONE 47		; rshort (the charge's third note's pitch)
sq_t121	SPKTONE 121		; doom.1, doom.2
sq_t172	SPKTONE 172		; doom.3
sq_t96	SPKTONE 96		; rlong
sq_t40	SPKTONE 40		; marker.1, marker.2 (the chip marker's blips)

; spk_nd: a note over: the border back (red on a fault, green on a
; pass), as the tune's; then spk_k.
spk_nd	ISFAULT sq_nf
	lda #C_GREEN
	bne sq_nc
sq_nf	lda #C_RED
sq_nc	sta COLBK

; spk_k: between beeps. After a note (Y bit 0 clear) the inputs, each read
; only after its chip answers at this look (the flow-first plan's Task 13;
; framemac.asm's groups; kept nowhere but Y): P_PIAF for the sticks (the
; bad-PIA round, NOPIA, reads none; failing, the rest of the round is a
; bad-PIA round: sq_pl, ruling I-N1); the out rule (P_POKEYOUT: POKEY out,
; no key read, sq_kb below: Mike's ruling F14-2); P_POKEYQ and P_TIMER2 for
; the keyboard (call C5: about 1 ms more a note), its answer in C, which
; P_GTIA keeps; P_GTIA for START, fire (either stick), SELECT and OPTION.
;   GTIA answers: a key (where trusted), START or fire down goes on with Y
;   bit 7 (PRESS; held while bit 7 is clear, the fresh bit 6 goes out too:
;   below); none down sets it (SEENUP).
;   GTIA fails: bit 7 goes out (so the tones' and the quiet's looks,
;   SPKTONE and spk_sil, read no CONSOL or TRIG0 until a look where GTIA
;   answers again), and bit 6 is the fresh bit of every input left: a key
;   (where trusted), else the last resort, a stick left or right (the
;   keyboard and the console both untrusted: POKEY there, its timer 2 dead,
;   say; with POKEY out, GTIA's port answering or not: sq_kb; never in
;   SPKNPBK), goes on with bit 6 set and the RAM passed. The
;   bit 6 it starts from is safe so: GTIA answering, bit 6 goes out
;   whenever a go-on input is held with bit 7 clear, so bit 6 set with bit
;   7 clear means none was held at the last look.
; A beep's own look that reads START or fire down (bit 7 set) comes in at
; sq_kn at once, the note or gap cut short, never to handover: a GTIA lost
; since this look last passed reads the bus there (a 400/800's START down
; every time), so P_GTIA is asked here before either goes on (Task 13's
; review I3; deadtest.py --static: static_inputs).
; Then SELECT (CONSOL, or a stick's down) plays the code again from the
; start, and OPTION (or up) turns the screen off while held, each on a
; fresh press only (Y bit 6: set when none is held, cleared by SELECT's
; restart; before, a SELECT held, or stuck, restarted the code at every
; note, review I13). Then the next position. (Before Task P2 the keys were
; read after the gap too.)
spk_k	tya			; after a gap (Y bit 0 set): on to the next note,
	lsr			; nothing looked at here: the keys are read once a
	bcc sq_kn		; position, after its note (the out rule's probe
	jmp sq_ko		; takes 17 ms on a bus that reads $FF: once, a gap
sq_kn				; keeps its length within a frame)
	.ifndef NOPIA
	P_PIAF sq_kp,sq_pl,sq_pl
sq_kp
	.endif
	P_POKEYOUT sq_kb	; POKEY out: no key read (sq_kb, below)
	P_POKEYQ sq_kq		; the keyboard (C5): C 1 where trusted
	P_TIMER2 sq_kq
	tsx			; and with bank 1 proved (RAMOK) not held at the
	bne sq_ky		; round's start (R_STUCK: the flow-first plan's Task
	lda R_STUCK		; 14, F4: a held one's group dropped, here and
	and #STK_KEY		; below)
	bne sq_kq
sq_ky	sec
	bcs sq_kg
sq_kq	clc
sq_kg	clv			; (V 0: no last resort; P_GTIA keeps C and V)
sq_kw	P_GTIA sq_ku		; GTIA's console port
	tsx			; START or fire held at the round's start (R_STUCK,
	bne sq_kz		; RAMOK): the console's group out, as GTIA's port
	lda R_STUCK		; failing (sq_ku: a key goes on, or with the keyboard
	and #STK_CON		; untrusted too the last resort)
	bne sq_ku
sq_kz	bcc sq_kc		; (the keyboard untrusted)
	lda SKSTAT		; a key
	and #4
	beq sq_kd
sq_kc	CONDOWN sq_kd		; START, or fire on either stick
	SEENUP sq_so		; none down: Y bit 7 (with the RAM passed)
sq_ku	tya			; GTIA failed: bit 7 out (the beeps' looks read
	and #$7F		; nothing)
	tay
	bcc sq_kl		; (the keyboard untrusted: the last resort)
	lda SKSTAT		; a key
	and #4
	beq sq_kv
	clc			; (none: on, GTIA failed)
	bcc sq_so
sq_kl
	.ifndef NOPIA		; (SPKNPBK: no stick, no last resort)
	bit sp_dl		; V 1 (sp_dl's first byte, $70): a stick left or
				; right goes on (sq_so); C 0
	.endif
	bcc sq_so		; (always)
sq_kv	tya			; one down: on, if fresh (bit 6) and the RAM passed
	and #$40
	beq sq_kx
	RAMOK handover
sq_kd	PRESS sq_kx		; one down: on, if Y bit 7 (clear here with GTIA
				; failing)
sq_kx	tya			; held, bit 7 clear: the fresh bit out too (above)
	and #$BF
	tay
	jmp sq_sn
sq_so				; SELECT and OPTION (C: GTIA answers)
	.ifdef NOPIA		; (SPKNPBK: port A not read, none held)
	ldx #$FF
	.else
	tsx			; stick 1 held at the round's start (R_STUCK, RAMOK):
	bne sq_sp		; not read (none held: no last resort either)
	lda R_STUCK
	and #STK_STICK
	beq sq_sp
	ldx #$FF
	bne sq_sx
sq_sp	lda PACTL		; the sticks (port A, the probe passed above): up =
	ora #4			; OPTION, down = SELECT; left, right
	sta PACTL
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	bvc sq_sx		; the last resort (V): left or right held, on
	txa
	and #$0C
	eor #$0C
	bne sq_kv
	.endif
sq_sx	txa			; the sticks' down and up ...
	and #3
	eor #3
	bne sq_h
	bcc sq_n
	lda CONSOL		; ... and CONSOL's
	and #6
	eor #6
	bne sq_h
sq_n	tya			; none held: a press from now is fresh (Y bit 6)
	ora #$40
	tay
sq_sn	lda #$22		; the screen on
	bne sq_dm
sq_h	tya			; one held: as none, unless fresh
	and #$40
	beq sq_sn
	txa
	and #2
	beq sq_st		; the stick's down: SELECT
	bcc sq_off		; (GTIA failed: so its up)
	lda CONSOL
	and #2
	beq sq_st
sq_off	lda #0			; OPTION or up: the screen off while held
sq_dm	sta DMACTL
	iny
	jmp skind
sq_st	tya			; SELECT or down: from the start, the fresh bit out
	and #$80
	tay
	jmp skind
; sq_kb: POKEY out at this look (P_POKEYOUT; Mike's ruling F14-2,
; 2026-12-19, which revised F14's "no input"): the keyboard is never read
; (its registers read the empty bus: keys at random), so C 0, as untrusted;
; START and fire after P_GTIA and the sticks after P_PIAF (above) as with
; POKEY there, and a stick's left or right goes on (V 1: the last resort's
; own way, here with GTIA's port answering too: with no keyboard the stick
; stands in for it). Only with bank 1 proved (S 0: RAMOK): with it not
; proved nothing would go on, so nothing is read, F14's loop as before
; (sq_ko; row 22 POKEY OUT: NO KEYS, IT LOOPS BY ITSELF), and Y bit 7 is
; never set there (SEENUP's RAMOK), so the beeps' own looks read nothing
; either. (The bad-PIA round's speaker, SPKNPBK, reads no stick: START and
; fire alone.)
sq_kb	tsx
	beq sq_kr
	jmp sq_ko
sq_kr	clc			; (the keyboard untrusted)
	.ifndef NOPIA
	bit sp_dl		; (V 1: sp_dl's first byte, $70)
	.endif
	jmp sq_kw
sq_ko	iny			; after a gap; or POKEY out with bank 1 not proved
	jmp skind		; (sq_kb): the next position, nothing read

; sp_dl: the speaker's screen: the title row, a blank row, the line.
; (ANTIC's display-list counter counts within 1K: kept inside one.) With
; POKEY out the screen is sq_o's: sp_dlo, or a RAM line's list
; (build/dtextspk.asm).
	.if [*&$3FF]>$3FF-11
	.align $400
	.endif
sp_dl	dta $70,$70,$70,$42,a(scr),$70,$42,a(DT_SPK_L),$41,a(sp_dl)
	.if [sp_dl^[*-1]]&$FC00
	.error "sp_dl crosses a 1K boundary"
	.endif
; sp_dlm: over-voltage with POKEY there (sq_m): the title row, the verdict
; in row 1, the line.
	.if [*&$3FF]>$3FF-18
	.align $400
	.endif
sp_dlm	dta $70,$70,$70,$42,a(scr),$42,a(DT_VERDICT_MANY_L),$42,a(DT_SPK_L),$41,a(sp_dlm)
	.if [sp_dlm^[*-1]]&$FC00
	.error "sp_dlm crosses a 1K boundary"
	.endif
; sp_dlp, sp_dlmp: sp_dl's and sp_dlm's screens with the RAM passed (RAMOK:
; bank 1 good, so stage A ran from $0400): under SPKLINE stage A's detail
; row, POKEY's parts by name (its line 6, row 15 of the results screen:
; chips.asm; the specific-diagnoses plan's Task D2), from RAM.
	.if [*&$3FF]+16>$400
	.align $400
	.endif
sp_dlp	dta $70,$70,$70,$42,a(scr),$70,$42,a(DT_SPK_L),$42,a($0400+240),$41,a(sp_dlp)
	.if [sp_dlp^[*-1]]&$FC00
	.error "sp_dlp crosses a 1K boundary"
	.endif
	.if [*&$3FF]+18>$400
	.align $400
	.endif
sp_dlmp	dta $70,$70,$70,$42,a(scr),$42,a(DT_VERDICT_MANY_L),$42,a(DT_SPK_L),$42,a($0400+240)
	dta $41,a(sp_dlmp)
	.if [sp_dlmp^[*-1]]&$FC00
	.error "sp_dlmp crosses a 1K boundary"
	.endif

; (ho_pia, the hand-over's PIA gate's refusal with R50's naming of the PIA,
; and its way back to the show bank, sq_show, went with the gate: the
; flow-first plan's Task 8, call C11. FX1's store in spk_loop is this
; bank's only write to stage A's results: deadtest.py --static.)

	icl '../../build/dtextspk.asm'	; (text.txt's SPK line: build.py)
