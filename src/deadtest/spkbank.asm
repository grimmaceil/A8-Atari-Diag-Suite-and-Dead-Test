; The speaker's bank (SPKBK, the 8 Mbit cartridge: build.py puts it after
; test 2's bank, build/ridbanks.asm's number; main.asm assembles it with
; DTBANK = SPKBK): the dead test's round with POKEY out, moved out of the
; show bank to give that bank room (the flow-first plan's Task 1, call C2;
; review I6). The show bank's probes (show: P_POKEY0, P_TIMER) fail and it
; comes here, to $A003 with Y = 0 (show.asm's sh_spk), main.asm's phase
; then spk_loop: the round as it was in the show bank, the same code.
; From here it goes on to the suite (main.asm's handover, with its PIA
; gate: ruling R52, every bank that can go on carries it), or, the gate
; refusing, back to the show bank's phase 0 (ho_pia, sq_show); after the
; code the next round (spk_end: main.asm's round, the RAM test again; the
; flow-first plan's Task 2). It never comes back to the show bank
; otherwise. With nothing of POKEY's it needs
; no frame kernel: its screen is a display list ANTIC runs by itself
; (sp_dl), the title row (main.asm's scr, screen0.asm), one line (text.txt's
; SPK: build/dtextspk.asm) and the font (main.asm: FONTAT). No RAM, no
; stack, no zero page, but stage A's results read with the RAM passed,
; FX1's store and R50's (ho_pia), and ho_go's (deadtest.py --static walks
; it: static_speaker, static_handover, static_show_stores).
	icl 'framemac.asm'	; (ISFAULT, RAMOK, SETDL)
	icl 'probe.asm'		; (P_PIAF: main.asm's handover, its PIA gate)
	icl 'kinds.asm'		; (the kinds' numbers, the signals' tables, V16_*)

; sk_col: each kind's flash colour (the border while its beep plays: as the
; tune's, build/signals.asm's; deadtest.py --static checks it).
sk_col	SG_SK_COL

; skind: kind X at Y's position (the show bank's position logic, the
; same file); sk_pa: a pause position is a pause, no more (the words and
; the ROM phase's lines are timed on POKEY).
	icl 'skind.asm'
sk_pa	ldx #T_PAUSE
	jmp skret

; The speaker (POKEY out: the show bank's probes failed; the design's
; check 3). In the tune's place, with nothing of POKEY's: the title row
; and one ready-made line (text.txt's SPK), from a display list ANTIC runs
; by itself (sp_dl); the code on GTIA's speaker, CONSOL bit 3, bits 0-2
; written 0 (the Altirra Hardware Reference Manual, p 436). On a 400/800
; that is the speaker inside the case; on an XL/XE it is in the TV's sound.
; Every beep and gap is a counted loop in A and X (no POKEY timer, no
; VCOUNT, no WSYNC). Which beep: the tune's own position logic (skind.asm,
; this bank's copy): skret plays kind X here (spk_note), a pause position
; is a pause and no more (sk_pa: the words and the ROM phase's lines are
; timed on POKEY), and past the end (sdone) is spk_end. Y as the tune's:
; bit 7 START or fire seen up since the loop began (with the RAM passed
; only), bits 1-5 the position, bit 0 the
; note (0) or the gap after it (1). A fresh press (START or fire with bit 7
; set) goes on (handover), looked at once a period of a tone and once a
; half unit of quiet. Between beeps (spk_k): bit 7; SELECT or down
; the code from the start; OPTION or up the screen off. With the RAM
; bad it never goes on: round after round.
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
; the RAM's.
spk_loop RAMOK sq_pk
	jmp sq_go
sq_pk	lda $0400+$413		; (R_ROMBAD)
	ora #8
	sta $0400+$413
sq_go	lda #0
	sta DMACTL
	sta GRACTL		; (no trigger latch: TRIG0 read as it is)
	sta GRAFP0
	sta COLPF2
	sta CONSOL		; (the speaker at rest, the console lines let go)
	SETDL sp_dl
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
	lda #$22
	sta DMACTL
	ldy #0			; the code from the start
	jmp skind

; spk_end: past the code's end (skind's sdone). A fault: its code is
; over (its three pauses are in it): the next round (main.asm's round: the
; RAM test again, then this bank again while POKEY is out; the flow-first
; plan's Task 2). A pass: three pauses (positions 4-6, kind T_PAUSE), then
; the next round; since FX1's guard (spk_loop) the speaker never has a
; pass, and it has no tones for the charge (spk_note).
sdone
spk_end	ISFAULT sq_rd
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
; counted loop in A; a fresh press goes on, looked at once a half unit.
; Then spk_k. Uses A and X. (In one page: SPK_SILN bytes.)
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
	jmp handover
sq_qn	dex
	bne sq_q
	jmp spk_k
	.if *-sq_s0<>SPK_SILN
	.error "spk_sil: SPK_SILN is its size"
	.endif

; SPKTONE audf: the speaker's tone at AUDF audf's pitch, X periods (0:
; 256): CONSOL bit 3 high, then low, each half a counted loop in A
; (SPK_IT cycles a turn). After each period a fresh press goes on (the
; keys' look takes SPK_KEY cycles of the low half). Then spk_nd. Uses A
; and X. (In one page: SPK_TN bytes.)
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
	tya			; a fresh press: on
	bpl st_n
	lda CONSOL
	and TRIG0
	lsr
	bcs st_n
	jmp handover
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

; spk_k: between beeps. START or fire down: with Y bit 7 set, on; none
; down, with the RAM passed, bit 7 (a press from then on is a fresh one).
; SELECT or down: the code again from the start; OPTION or up: the screen
; off while held. Then the next position.
spk_k	lda CONSOL
	and TRIG0
	lsr
	bcs sq_up
	tya
	bpl sq_sl
	jmp handover
sq_up	RAMOK sq_rl
	jmp sq_sl
sq_rl	tya
	ora #$80
	tay
sq_sl	lda PACTL		; the sticks (port A): up = OPTION, down = SELECT
	ora #4
	sta PACTL
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	txa
	and #1
	beq sq_off
	lda CONSOL
	and #4
	beq sq_off
	lda #$22
	bne sq_dm
sq_off	lda #0
sq_dm	sta DMACTL
	txa
	and #2
	beq sq_st
	lda CONSOL
	and #2
	beq sq_st
	iny
	jmp skind
sq_st	tya			; SELECT or down: from the start
	and #$80
	tay
	jmp skind

; sp_dl: the speaker's screen: the title row, a blank row, the line.
; (ANTIC's display-list counter counts within 1K: kept inside one.)
	.if [*&$3FF]>$3FF-11
	.align $400
	.endif
sp_dl	dta $70,$70,$70,$42,a(scr),$70,$42,a(DT_SPK_L),$41,a(sp_dl)
	.if [sp_dl^[*-1]]&$FC00
	.error "sp_dl crosses a 1K boundary"
	.endif

; ho_pia: the hand-over's gate (main.asm's handover, P_PIAF: FX2) found the
; PIA bad at a fresh press. Nothing goes on (ruling R42, until phase 1),
; as the show bank's ho_pia (show.asm): with the RAM passed the PIA named
; in stage A's results (ruling R50: R_ROMBAD bit 4, BAD over row 12's PIA
; OK), then back to the show bank's phase 0 (sq_show): its probes, then
; the round from its start (call P11), START's release to be seen again.
; (These stores and FX1's in spk_loop are this bank's only writes to stage
; A's results: deadtest.py --static.)
ho_pia	RAMOK hp_pia
	jmp sq_show
hp_pia	lda $0400+$413		; (R_ROMBAD)
	ora #$10
	sta $0400+$413
	lda #$22		; ('BAD')
	sta $0400+120+33
	lda #$21
	sta $0400+121+33
	lda #$24
	sta $0400+122+33
	jmp sq_show
sq_show	ldx #DEADBK+1		; the show bank's phase 0 (its show), Y = 0
	ldy #0
	jmp XBANK

	icl '../../build/dtextspk.asm'	; (text.txt's SPK line: build.py)
