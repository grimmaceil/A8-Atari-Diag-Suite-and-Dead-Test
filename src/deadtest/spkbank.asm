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
; read the empty bus), but START (P_GTIA) and a stick's right (P_PIAF)
; are, between beeps and by the beeps' own looks (spk_k's sq_kb, LOOK), with
; the results page on screen (row 22 START/right=GO ON: conbank.asm's
; KEYPICK). With bank 1 not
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
; phrase where POKEY's voice works (P_POKEY0 passes, and P_LINE or, POKEY
; not out, P_WSYNC, since task AT1: POKEY there, its timer 4 or 2 dead, say): to the show bank's phase 0 with A SPK_PICK
; (framemac.asm; main.asm's phase: its spkf picks the phrase from the
; results, through the console bank to its spk_n), whose spdone after it
; finds POKEY's timer dead (P_TIMER, P_TIMER2): with no RAM anywhere the ROM phase,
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
; 7 go on's lines (SPACE, START, a stick's right: each where trusted) seen
; up since the loop began (with the RAM passed only), bit 6 the fresh bit of
; the code again's and the screen off's lines (spk_k), bits 1-5 the
; position, bit 0 the note (0) or the gap after it (1). The three ways'
; lines are looked at once a period of a tone and once a half unit of quiet
; (LOOK: through the masks spk_k's last look left, SPK_KEY cycles), and one
; down cuts the beep short for spk_k's look, which asks every chip again
; before anything acts (a GTIA that failed since the last look reads the
; bus there: Task 13's review I3). Between beeps (spk_k, after each note):
; the inputs, each read only after its chip answers (the flow-first plan's
; Task 13). With the RAM bad it never goes on: round after round.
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
; the charge. (The speaker loop's one store to stage A's results:
; deadtest.py --static checks it is this one, behind the RAMOK; its other
; stores are spk_k's looks' masks.) With the RAM bad its fault is the RAM's.
; (Bit 6 with it, the round's mark for the last resort, a stick's left or
; right, went with the three-ways plan's Task 4: every round reads a stick's
; right, spkbank2.asm's s2_dg.)
spk_loop RAMOK sq_pk
	jmp sq_go
sq_pk	lda $0400+$413		; (R_ROMBAD)
	.ifdef NOPIA		; (SPKNPBK: with it the bad-PIA round's mark, bit 5,
	ora #$28		; as NOPIABK's show sets it: the next round's door
	.else			; reads it, spkbank2.asm's s2_dr: the flow-first
	ora #$08		; plan's Task 15, ruling I-N1)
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
sq_nt	PAON			; (the note's looks' port A: LOOK)
	lda sk_col,x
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
fnk	FNTABS			; (spk_k's tables: framemac.asm's)
fnc	= fnk+4

; LOOK fire: a beep's own look (the three-ways plan's Task 4, ruling T2-4: a
; 0.5 s tap must be taken, and a closer is 1.2 s, a pause longer): once a
; period of a tone and once a half unit of quiet, every line of the three
; ways through its group's mask (framemac.asm's R_LC, R_LS, R_LK: CONSOL's
; START, SELECT and OPTION, port A's right, down and up on both sticks,
; SKSTAT's key, and of the keys SPACE, T and F alone, by KBCODE: any other
; key cuts no beep, no unmapped input acts on a prompt or a beep): one down,
; to fire: the beep is cut short for spk_k's look, which asks every chip
; again and reads which (so START, right or SPACE goes on at once, T, SELECT
; or down plays the code again). Only with Y bit 7 set: bank 1 proved (RAMOK alone sets
; it), so the masks are this round's, written by spk_k's last look: a group
; whose chip didn't answer there, or held at the round's start, has $FF, and
; all have while a line is down (a held OPTION would cut every beep). Port A
; is read through PACTL bit 2, which PAON sets before the beep and PAOFF
; clears after it ($D300 is DDRA, the store, the rest of the time), both
; with Y bit 7 too: the PIA answered at that last look (P_PIAF). SPK_KEY
; cycles with no key down, as the pitch counts them; C set after it (SEC),
; as the delay loops' SBC needs it. (SPKNPBK: no port A.) Uses A.
	.ifdef NOPIA
SPK_KEY	= 31
SPK_KB	= 41			; (its bytes)
	.else
SPK_KEY	= 43
SPK_KB	= 51
	.endif
.macro LOOK
	tya
	bpl lk_n
	lda CONSOL
	ora R_LC
	cmp #$FF
	bne :1
	.ifndef NOPIA
	lda PORTA
	ora R_LS
	cmp #$FF
	bne :1
	.endif
	lda SKSTAT
	ora R_LK
	cmp #$FF
	beq lk_n		; (no key down, or the keyboard not read)
	lda KBCODE		; a key: SPACE, T or F
	and #$3F
	cmp #$21
	beq :1
	cmp #$2D
	beq :1
	cmp #$38
	beq :1
lk_n	sec
.endm
; PAON, PAOFF: PACTL bit 2 for the looks' port A, and back (above). Use A;
; C kept.
.macro PAON
	.ifndef NOPIA
	tya
	bpl pn_x
	lda PACTL
	ora #4
	sta PACTL
pn_x
	.endif
.endm
.macro PAOFF
	.ifndef NOPIA
	tya
	bpl pf_x
	lda PACTL
	and #$FB
	sta PACTL
pf_x
	.endif
.endm

; spk_sil: X half units (128 scan lines' time, 8.2 ms) of quiet, a
; counted loop in A; a line down at its look (LOOK), once a half unit, ends
; it at spk_k's look (sq_kn: from a gap or a pause alike, Y's bit 0 as it
; is). Then spk_k. Uses A and X. (Its loop in one page: SPK_SILN bytes.)
SPK_SILN = 37+SPK_KB
spk_sil	PAON
	NOCROSS SPK_SILN
sq_s0	sec			; (sbc #1 from 1 up never borrows: C stays set)
sq_q	lda #SPK_HK
sq_1	:27 nop
	sbc #1
	bne sq_1
	LOOK sq_qy		; (a line down)
	dex
	bne sq_q
	.if *-sq_s0<>SPK_SILN
	.error "spk_sil: SPK_SILN is its size"
	.endif
sq_qx	PAOFF			; (C set: the quiet is over; clear: a line down)
	bcc sq_qf
	jmp spk_k
sq_qf	jmp sq_kn
sq_qy	clc
	bcc sq_qx

; SPKTONE audf: the speaker's tone at AUDF audf's pitch, X periods (0:
; 256): CONSOL bit 3 high, then low, each half a counted loop in A
; (SPK_IT cycles a turn). After each period the look (LOOK: SPK_KEY cycles
; of the low half): a line down ends the note there (spk_nd: the border
; back, then spk_k's look). Then spk_nd. Uses A and X. (In one page: SPK_TN
; bytes.)
SPK_TN	= 41+SPK_KB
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
	LOOK st_x		; a line down: the note over, spk_k's look
	dex
	bne st_p
st_x	jmp spk_nd
	.if *-st_0<>SPK_TN
	.error "SPKTONE: SPK_TN is its size"
	.endif
.endm
; The tone blocks: one for each speaker pitch signals.txt names (its
; [elements]' speaker column), sq_t<AUDF> at AUDF's pitch: SG_SPKK's lines
; jump to them by that name, so a pitch with no block here stops the build.
sq_t72	SPKTONE 72		; long
sq_t35	SPKTONE 35		; short
; (Between the tone blocks, in the room their pages leave: a block is 92
; bytes and stays in one page, NOCROSS, two to a page, 72 bytes of NOPs
; after them. spk_nd here and sq_kb after the next two: a layout move,
; ruling T4-4, the bank back over its 1K floor; no byte of code changed.)
; spk_nd: a note over: port A's read off (PAOFF), the border back (red on a
; fault, green on a pass), as the tune's; then spk_k's look (sq_kn).
spk_nd	PAOFF
	ISFAULT sq_nf
	lda #C_GREEN
	bne sq_nc
sq_nf	lda #C_RED
sq_nc	sta COLBK
	jmp sq_kn

	.if SG_CLOSER_V16	; (closer.v16: v0.16's closer, 220 Hz for 0.6 s)
sq_t144	SPKTONE 144		; closer15
	.else
sq_t149	SPKTONE 149		; closer15 (213 Hz: its 256 periods are 1.2 s)
	.endif
sq_t47	SPKTONE 47		; rshort (the charge's third note's pitch)
; sq_kb: POKEY out at this look (P_POKEYOUT; Mike's ruling F14-2,
; 2026-12-19, which revised F14's "no input"): the keyboard is never read
; (its registers read the empty bus: keys at random), so C 0, as untrusted;
; START, SELECT and OPTION after P_GTIA and the sticks after P_PIAF (above)
; as with POKEY there: START or a stick's right goes on. Only with bank 1
; proved (S 0: RAMOK): with it not proved nothing would go on, so nothing is
; read, F14's loop as before (sq_ko; row 22 POKEY OUT: NO KEYS, IT LOOPS BY
; ITSELF), and Y bit 7 is never set there, so the beeps' own looks read
; nothing either. (The bad-PIA round's speaker, SPKNPBK, reads no stick:
; START alone.)
sq_kb	tsx
	beq sq_kc
	jmp sq_ko
sq_kc	clc			; (the keyboard untrusted)
	jmp sq_kg
sq_ko	iny			; after a gap; or POKEY out with bank 1 not proved
	jmp skind		; (sq_kb): the next position, nothing read

sq_t121	SPKTONE 121		; doom.1, doom.2
sq_t172	SPKTONE 172		; doom.3
sq_t96	SPKTONE 96		; rlong
sq_t40	SPKTONE 40		; marker.1, marker.2 (the chip marker's blips)

; spk_k: between beeps. After a note (Y bit 0 clear), or where a beep's own
; look cut it short (LOOK: sq_kn), the three ways (ruling R-3W, the
; three-ways plan's Task 4; framemac.asm's groups, KFN and INLINES), each
; group read only after its chip answers at this look (the flow-first
; plan's Task 13; kept nowhere but Y and the looks' masks): P_PIAF for the
; sticks (the bad-PIA round, NOPIA, reads none; failing, the rest of the
; round is a bad-PIA round: sq_pl, ruling I-N1); the out rule (P_POKEYOUT:
; POKEY out, no key read, sq_kb below: Mike's ruling F14-2); P_POKEYQ and
; P_TIMER2 for the keyboard (call C5: about 1 ms more a note), its answer in
; C, which P_GTIA keeps; P_GTIA for START, SELECT and OPTION, its answer in
; V. A group held at the round's start (R_STUCK, with bank 1 proved: the
; flow-first plan's Task 14, F4) is dropped as one whose chip didn't answer.
; Then, with bank 1 proved, the looks' masks for the beeps that follow (each
; trusted group's lines let through: R_LC, R_LS, R_LK), and the functions'
; lines (INLINES):
;   go on        SPACE, START or a stick's right: with Y bit 7 (its lines
;                seen up since, bank 1 proved) the hand-over, and at the
;                code's first look (position 0: an input the round's sample
;                found up is down, a press); all up sets bit 7. With bank 1 not proved it never goes on: round after
;                round.
;   the code again   T, SELECT or down: from the start;
;   the screen off   F, OPTION or up: while held;
;                each on a fresh press only (Y bit 6: set when none of their
;                lines is down, cleared by the restart; before, a SELECT
;                held, or stuck, restarted the code at every note, review
;                I13).
; Go on is looked at first (SPACE and down together go on). No other input
; acts: not any other key, not fire, not left. A line down at this look hides
; every group from the beeps' looks ($FF in the masks) until a look finds
; all up: else a held OPTION, its screen off, would cut every beep short.
; Then the next position. (Before the three-ways plan the beeps' looks read
; START and stick 1's fire alone, behind Y bit 7 as GTIA's answer; a key or
; a stick tapped inside a beep was lost.)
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
	bne sq_ky		; round's start (R_STUCK)
	lda R_STUCK
	and #STK_KEY
	bne sq_kq
sq_ky	sec
	bcs sq_kg
sq_kq	clc
sq_kg	clv			; V 1 where the console's port answers (P_GTIA keeps
	P_GTIA sq_ku		; C and V)
	tsx			; and no console key held at the round's start
	bne sq_kz
	lda R_STUCK
	and #STK_CON
	bne sq_ku
sq_kz	bit sp_dl		; (V 1: sp_dl's first byte, $70)
sq_ku	tsx			; the looks' masks (bank 1 proved): a trusted
	bne sq_km		; group's lines let through
	lda #$FF
	bcc sq_m1
	lda #$FB
sq_m1	sta R_LK
	lda #$FF
	bvc sq_m2
	lda #$F8
sq_m2	sta R_LC
	.ifndef NOPIA
	lda R_STKM
	sta R_LS
	.endif
sq_km	bcc sq_k0		; the keyboard untrusted: no key (X 0)
	tsx
	cpx #1			; (C: bank 1 not proved, INLINES's)
	ldx #0
	KFN
	jmp sq_kr
sq_k0	tsx
	cpx #1
	ldx #0
sq_kr	INLINES			; A and X: the functions' lines
	tsx			; (A keeps them)
	bne sq_kv		; bank 1 not proved: nothing goes on
	cmp #$FF
	beq sq_kt
	tax			; a line down: no beep's look until all are up
	lda #$FF
	sta R_LC
	.ifndef NOPIA
	sta R_LS
	.endif
	sta R_LK
	txa
	and #$88		; go on's lines
	eor #$88
	beq sq_ks
	tya			; down: on, if seen up since (Y bit 7), or at the
	bmi sq_on2		; code's first look (its position 0's note: the
	and #$3F		; round's sample, 20 ms before its first beep, found
	bne sq_so		; this input up, so it is a press: a tap in the
sq_on2	jmp handover		; first beep, ruling T2-4. It rests on that sample,
				; s2_hd's: a held input never comes here, its group
				; masked by R_STUCK and R_STKM above; the code again
				; by T or SELECT and F6's second and third plays
				; come to position 0 with the same round's sample,
				; up to three plays old)
sq_kt	tax
sq_ks	tya			; go on's lines up: Y bit 7
	ora #$80
	tay
	bne sq_so		; (always)
sq_kv	tax
sq_so	txa			; the code again's and the screen off's
	and #$33
	eor #$33
	bne sq_h
	tya			; none down: a press from now is fresh (Y bit 6)
	ora #$40
	tay
sq_sn	lda #$22		; the screen on
	bne sq_dm
sq_h	tya			; one down: as none, unless fresh
	and #$40
	beq sq_sn
	txa
	and #$22
	eor #$22
	bne sq_st		; T, SELECT or down: the code again
	lda #0			; F, OPTION or up: the screen off while held
sq_dm	sta DMACTL
	iny
	jmp skind
sq_st	tya			; from the start, the fresh bit out
	and #$80
	tay
	jmp skind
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
