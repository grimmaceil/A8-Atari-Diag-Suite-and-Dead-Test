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
; the keys on a fault; the rest blank.
C_NONE	= $04			; a bank with no RAM (not a fault above bank 1)
PMCOL	= 30			; the bit digits' first column (76543210)

	icl 'framemac.asm'
	.ifndef STANDALONE
	icl 'probe.asm'		; (the standalone has no room for the speaker)
	.endif
	.if [.not .def STANDALONE] .and [.not .def ROMID]
	.error "the show bank is the cartridge's (ROMID: the ROM phase) or the standalone's (STANDALONE)"
	.endif

; The tones (kinds T_ALONG 0 to T_DM3 10 as report.asm's tt_* tables,
; from the same file, src/common/signals.txt) and a silent one (T_PAUSE,
; ~1 s); lengths in POKEY timer counts with voices 3 and 4 joined:
; report.asm's units (256 scan lines, 16.3 ms) x 1042 at 64 kHz, or x 256
; at 15 kHz (a scan line a count).
T_ALONG	= 0			; (defs.asm's numbers: the table's order)
T_BSHORT = 1
T_END	= 2
T_J1	= 3
T_DM1	= 8
T_PAUSE	= 11
T_RLONG	= 12			; the ROM test's code (test 1, item 3): lower
T_RSHORT = 13			; tones, as report.asm's
; The signals' Task 15's (not the standalone's: its table ends at T_RSHORT,
; mksignals.py's DEAD_STD): the chip marker's two blips, and the kinds
; whose quiet is a code's other gaps (gaps are kinds, not positions: G5,
; G6): a count's last beep, with 1.4 s after it (between where and what,
; before the closer), and the fourth with more after it, 0.6 s (in fours).
T_MK1	= 14			; the marker: two blips, 0.1 s apart, 0.4 s
				; before the first long beep (T_MK1+1)
T_ALONG7 = 16			; long, short, ROM test long, ROM test short:
T_BSHORT3 = 17			; the last (7: 1.4 s after it), or the fourth
T_BSHORT7 = 18			; with more after it (3: 0.6 s)
T_RLONG3 = 19
T_RLONG7 = 20
T_RSHORT7 = 21
T_KINDS	= 22			; (the 8 Mbit's table: sk_ctl's and sp_gq's size)
OSREPL	= 16			; romtab.asm's ROM_REPL, the first replacement's
				; name number (skr: an OS chip's part; not
				; assembled here: deadtest.py --static checks it)
; The tables are made from src/common/signals.txt by tools/mksignals.py,
; which build.py runs first: build/signals.asm's macros, which also check
; the T_* numbers above against the layout. Not to be edited here: the
; signals' G11.
	icl '../../build/signals.asm'
; v0.16's codes, kept (signals.txt's [alternates]: build.py --signals v16,
; --signal NAME=v16): 1 takes v0.16's code (skind, below), as the 8K
; standalone always does (no room for the new: mksignals.py's STANDALONE,
; its flags SG_STD_*). V16_CHIP: no marker, the OS three short for any
; part, GTIA ANTIC's code (chipcodes.v16). V16_GROUP: every count played
; straight, no kind for a count's last or fourth (grouping.v16; its gaps
; are all 0.2 s then). V16_NORAM: bank 1 with no RAM as bank 1's D0
; (bank1noram.v16).
	.ifdef STANDALONE
V16_CHIP = SG_STD_CHIPCODES_V16
V16_GROUP = SG_STD_GROUPING_V16
V16_NORAM = SG_STD_BANK1NORAM_V16
	.if [V16_CHIP=0] .or [V16_GROUP=0] .or [V16_NORAM=0]
	.error "the 8K standalone has no room for the new codes: mksignals.py's STANDALONE takes chipcodes.v16, grouping.v16 and bank1noram.v16"
	.endif
	.else
V16_CHIP = SG_CHIPCODES_V16
V16_GROUP = SG_GROUPING_V16
V16_NORAM = SG_BANK1NORAM_V16
	.endif
	.ifdef STANDALONE
; The 8K standalone has no room for the longer closer's code (sk_ctl, the
; 15 kHz count): its tables are v0.16's sounds, the file's alternates
; closer.v16, doomgap.v16 and passbeep.v16 (mksignals.py's STANDALONE),
; every note and gap at 64 kHz.
sk_frq	SG_STD_FRQ
sk_col	SG_STD_COL
sk_lnl	SG_STD_LNL
sk_lnh	SG_STD_LNH
sk_gpl	SG_STD_GPL
sk_gph	SG_STD_GPH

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
; interrupts stay off).
.macro TIMERX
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
	.endif

; show (phase 0): stage B's results, from the PIA and S, with their sound:
; a pass plays the charge, holds its results (spdone) and hands over; a
; fault plays its code (the
; suite's tones: doom, a long beep per the first bad bank's number, short
; beeps for its lowest bad bit's number + 1, the end tone, 3 s quiet)
; round after round, until any key (after a release; with the RAM passed) goes on.
; SELECT or down plays the code again from the start; OPTION or up turns
; the screen off while held, so the whole screen is the border's flashes.
;
; Y carries the state from frame to frame: bit 6 set (rdisp: a sound
; tick), bit 7 START released since the fault began, bits 1-5 the position
; in the tune, bit 0 the note (0) or the gap after it (1).
; First (the cartridge) the probes (probe.asm): with POKEY out (not there,
; or its timer not running) the tune, the words and the ROM phase's lines,
; all timed on POKEY, can't run: the speaker loop (spk_loop) instead.
; (The serial console's lines are the console bank's, conbank.asm: every
; way to this phase 0 goes through it, SHOW0, and a fault's phrase does,
; spk_c; the hand-over's gate comes back here straight, ho_pia: its round's
; lines go with its phrase.)
show
	.ifndef STANDALONE
	P_POKEY0 spk_loop
	P_TIMER spk_loop
sh_tune				; (deadtest.py --static: the probes end here)
	.endif
	lda #>FONTAT
	sta CHBASE
	lda #0
	sta GRACTL		; players written directly, no DMA
	sta GRAFP0
	lda #3			; quadruple width: a bit to a column
	sta SIZEP0
	lda #48+PMCOL*4		; the digits' first column (a column = 4 clocks)
	sta HPOSP0
	lda #C_BLACK		; (on the BAD row's red: a dark gap)
	sta COLPM0
	lda #1			; players in front: the digit keeps PF1's
	sta PRIOR		; brightness over the box
	lda #$22
	sta DMACTL
	ldy #$40		; the tune from the start
	jmp skind

	.ifndef STANDALONE
; ho_pia: the hand-over's gate (main.asm's handover, P_PIAX: FX2) found the
; PIA bad at a press or at a pass's end. Nothing goes on (ruling R42, until
; phase 1): back to show, the probes and then the round from its start
; (call P11), START's release to be seen again (Y bit 7 clear). Not the
; ROM phase: with RAM its lines can't be spoken (spk_n sends a node to the
; speech bank only with DDRA, DDRB and S all nonzero), and its display
; banks show stage A's rows (OSROW) with DDRA 0.
; First, with the RAM passed (so stage A ran from $0400), the PIA is named
; as stage A's own check would name it (ruling R50): R_ROMBAD bit 4 set and
; BAD over row 12's PIA OK (chips.asm's BADAT 33: R_LINES+120+33, the page
; at $0400). A PIA that failed after stage A passed it (a contact that lets
; go: A0's; with A1's the sticks' read turns the screen off first, as from
; power-on) then has the fault's verdict, row 22's DT_KEYS_PIA (frame.asm),
; its code and phrase (skr: R_ROMBAD's lowest set bit), and row 12 on the
; screen and on the serial console (the phrase's lines, conbank.asm). A
; only, straight-line; each refusal writes the same. (These stores and
; FX1's in spk_loop are the show bank's only writes to stage A's results:
; deadtest.py --static.) With no RAM passed, none: the no-RAM round has
; the ROM phase's PIA turn.
ho_pia	RAMOK hp_pia
	jmp show
hp_pia	lda $0400+$413		; (R_ROMBAD)
	ora #$10
	sta $0400+$413
	lda #$22		; ('BAD')
	sta $0400+120+33
	lda #$21
	sta $0400+121+33
	lda #$24
	sta $0400+122+33
	jmp show
	.endif

; tick: after each frame.
tick	ISFAULT tk_f
	jmp snd			; (a pass: no keys)
tk_f	ANYKEY tk_sd		; any key: on, once released (noted only with the
	RAMOK tk_rl		; RAM passed, so a failed RAM never goes on)
	jmp tk_o
tk_rl	tya
	ora #$80
	tay
	jmp tk_o
tk_sd	tya
	bpl tk_o
	.ifndef STANDALONE
	jmp handover
	.endif
tk_o
	.ifndef STANDALONE
	LIVE			; the live input row, with a good page
	.endif
	lda PACTL		; the sticks (port A): up = OPTION, down = SELECT
	ora #4
	sta PACTL
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	txa
	and #1			; OPTION or up: the screen off while held
	beq tk_oo
	lda CONSOL
	and #4
	beq tk_oo
	lda #$22
	bne tk_od
tk_oo	lda #0
tk_od	sta DMACTL
	txa			; SELECT or down: the code again from the start
	and #2
	beq tk_s
	lda CONSOL
	and #2
	bne tk_c
tk_s	tya
	and #$80
	ora #$40
	tay
	jmp skind
tk_c
	.ifndef STANDALONE
	tya			; on: the tune, or the ROM phase (bit 6 clear)
	and #$40
	bne tk_t
	jmp rsnd
	.endif
tk_t	jmp snd

; snd: the note or the gap still running: another frame; else on.
snd	lda IRQST
	and #4
	beq sn_t
	jmp frame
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

; skind: X = the kind at Y's position; then the note (Y bit 0 clear) or
; its gap (set) starts. Past the tune's end: sdone. A pass: the charge
; (T_J1-T_J4). A fault: its code, the signal grammar's sentence (G4;
; src/common/signals.txt's rows 20-29): doom (T_DM1-T_DM3); for a chip the
; marker (T_MK1, T_MK1+1: two blips, "a chip, not RAM"); where, the long
; beeps (the first bad bank's number; a chip's count); what, the short
; ones (the bank's lowest bad bit's number + 1; the chip's); the closer
; (T_END); three silent pauses. A position (Y bits 1-5) is a note or a
; pause; the gaps are the kinds' (G5, G6): a count's last beep is a kind
; with 1.4 s after it (T_ALONG7, T_BSHORT7, T_RLONG7, T_RSHORT7: between
; where and what, before the closer), the fourth with more after it one
; with 0.6 s (T_BSHORT3, T_RLONG3: in fours), so the longest code, bank 3
; D7's or GTIA's, is 18 positions of Y's 31 (mksignals.py --positions: the
; build stops past 31). (V16_CHIP, V16_GROUP, V16_NORAM: v0.16's codes,
; kept: above.)
skind	ISFAULT skf
	tya
	lsr
	and #$1F
	cmp #4
	bcc sk_pj
	jmp sdone
sk_pj	adc #T_J1		; (C clear)
	tax
	jmp skret

; SKLONG n: bank n's long beeps (where: its number, 1-3, so never a four):
; past them on to its short ones (sk_k, X their count), else a long one,
; the last with 1.4 s after it (T_ALONG7: G6). (V16_GROUP: v0.16's, every
; one T_ALONG.)
.macro SKLONG
	.if V16_GROUP
	cmp #:1
	bcc sk_lg
	.else
	cmp #:1-1
	.if :1>1
	bcc sk_lg		; a long beep, more after it
	.endif
	beq sk_lg7		; the last
	.endif
	sbc #:1			; (C set) past them
	jmp sk_k
.endm
skf	lda DDRA		; the first bad bank, its mask in A
	beq skf2
	.if V16_NORAM=0
	cmp #$FF		; bank 1 with no RAM: one long beep and no short
	beq sk1n		; one (row 21; V16_NORAM: as bank 1, D0)
	.endif
	ldx #1			; bank 1: X = the lowest bad bit + 1
sk1b	lsr
	bcs sk1c
	inx
	bne sk1b
sk1c	tya
	lsr
	and #$1F
	cmp #3
	bcc sk_dm
	sbc #3
	SKLONG 1
skf2	lda DDRB
	beq skf3
	cmp #$FF
	beq skf3
	ldx #1			; bank 2
sk2b	lsr
	bcs sk2c
	inx
	bne sk2b
sk2c	tya
	lsr
	and #$1F
	cmp #3
	bcc sk_dm
	sbc #3
	SKLONG 2
skf3	tsx			; bank 3 (when it is the fault)
	txa
	beq skr
	cmp #$FF
	beq skr
	ldx #1
sk3b	lsr
	bcs sk3c
	inx
	bne sk3b
sk3c	tya
	lsr
	and #$1F
	cmp #3
	bcc sk_dm
	sbc #3
	SKLONG 3
sk_dm	adc #T_DM1		; doom (C clear)
	tax
	jmp skret
sk_lg	ldx #T_ALONG
	jmp skret
	.if V16_GROUP=0
sk_lg7	ldx #T_ALONG7		; a bank's last long beep: 1.4 s after it
	jmp skret
	.endif
	.if V16_NORAM=0
; sk1n: bank 1 with no RAM (row 21): doom, its one long beep and the
; closer, no short one ("all of bank 1": G2's rhythm shared with the
; suite's final result's bank 1 and a tape's bad checksum).
sk1n	tya
	lsr
	and #$1F
	cmp #3
	bcc sk_dm
	sbc #3
	bne @+			; (C set)
	ldx #T_ALONG7		; its long beep, 1.4 s before the closer
	jmp skret
@	sbc #1			; past it: the closer, the pauses (sk_kx)
	jmp sk_kx
	.endif

; skr: the RAM is fine: stage A's fault (R_ROMBAD, in $0400's page: the
; RAM passed), its lowest set bit (one fault a round): bit 0 an OS chip,
; 1 ANTIC, 2 GTIA, 3 POKEY, 4 the PIA. Each chip's code (rows 25-29): doom,
; the marker, its long beeps (where: the OS 1, the PIA 4, POKEY 4+2,
; ANTIC and GTIA 4+3), its short ones (what: the OS chip's part, GTIA 2,
; the others 1), the closer, the pauses; the ROM test's tones. (V16_CHIP:
; v0.16's: no marker, an OS chip test 1's code, one long and item 3's
; three short, ANTIC and GTIA test 7's, POKEY 6's, the PIA 4's, one short
; beep each.)
; SXLONG n: a chip's n long beeps (where), in fours: past them on to the
; short ones (sk_kr, X their count), or one of them: the fourth with more
; after it T_RLONG3 (0.6 s after it: G5), the last T_RLONG7 (1.4 s: G6),
; any other T_RLONG. (V16_GROUP: v0.16's, every one T_RLONG.)
.macro SXLONG
	cmp #:1
	.if V16_GROUP
	bcs xl_p
	jmp sk_rl
xl_p
	.else
	bcc xl_in
	.endif
	sbc #:1			; (C set) past them: the short ones
	jmp sk_kr
	.if V16_GROUP=0
xl_in	cmp #:1-1
	bne xl_n7
	jmp sk_rl7		; the last
xl_n7
	.if :1>4
	cmp #3			; the fourth, more after it
	bne xl_n3
	jmp sk_rl3
xl_n3
	.endif
	jmp sk_rl
	.endif
.endm
; SXPOS (V16_CHIP): past doom: the position in A, or one of doom's notes.
.macro SXPOS
	tya
	lsr
	and #$1F
	cmp #3
	bcs @+
	jmp sk_dm
@	sbc #3
.endm
	.if V16_CHIP
skr	lda $0400+$413
	lsr
	bcs sx_rom
	lsr
	bcs sx_7
	lsr
	bcs sx_7
	lsr
	bcs sx_6
	ldx #1			; the PIA
	SXPOS
	SXLONG 4
sx_rom	ldx #3
	SXPOS
	SXLONG 1
sx_7	ldx #1
	SXPOS
	SXLONG 7
sx_6	ldx #1
	SXPOS
	SXLONG 6
	.else
skr	tya			; past doom and the marker: the position in X
	lsr
	and #$1F
	cmp #3
	bcs @+
	jmp sk_dm
@	sbc #3
	cmp #2
	bcs @+
	adc #T_MK1		; the marker's blips (C clear)
	tax
	jmp skret
@	sbc #2
	tax
	lda $0400+$413		; the chip
	lsr
	bcs sx_rom
	lsr
	bcs sx_an
	lsr
	bcs sx_gt
	lsr
	bcs sx_pk
	txa			; the PIA: 4 long, 1 short
	ldx #1
	SXLONG 4
sx_pk	txa			; POKEY: 4+2 long, 1 short
	ldx #1
	SXLONG 6
sx_gt	txa			; GTIA: ANTIC's long beeps, two short (G2: the
	ldx #2			; two apart)
	bne sx_7l
sx_an	txa			; ANTIC: 4+3 long, 1 short
	ldx #1
sx_7l	SXLONG 7
; An OS chip: one long beep, then its part (row 25): 1 an XL/XE's one chip
; (row 9's line, stage A's LINE: OS XL/XE), else the 400/800's first chip
; not known (R_IDS: unknown, not there, unstable or a replacement, as
; stage A's mb_lp finds them; R_ROMBAD bit 0 says one is): 2 $D800, 3
; $E000, 4 $F000. Then the position again, from Y.
sx_rom	ldx #1
	lda $0400+3		; (row 9's fourth character: OS XL/XE's X)
	cmp #'X'-$20
	beq sx_rp
	inx
	lda $0400+$410
	cmp #OSREPL
	bcs sx_rp
	inx
	lda $0400+$411
	cmp #OSREPL
	bcs sx_rp
	inx
sx_rp	tya
	lsr
	and #$1F
	sec
	sbc #3+2		; past doom and the marker (seen above)
	SXLONG 1
	.endif
sk_kr	cmp #0
	beq sk_rs
	sec
	sbc #1
	dex
	bne sk_kr
	jmp sk_kx
sk_rl	ldx #T_RLONG
	jmp skret
	.if V16_GROUP=0
sk_rl3	ldx #T_RLONG3		; a chip's fourth long beep, more after it: 0.6 s
	jmp skret
sk_rl7	ldx #T_RLONG7		; its last long beep: 1.4 s
	jmp skret
	.endif
; (A chip's short beeps are four at most, the OS chip's part: never a
; four with more after it.)
sk_rs
	.if V16_GROUP=0
	cpx #1			; its last short beep (X: those left, this one
	bne @+			; too): 1.4 s before the closer
	ldx #T_RSHORT7
	jmp skret
@
	.endif
	ldx #T_RSHORT
	jmp skret
; sk_k: A = the position after the long beeps, X = the short beeps' count
; (the lowest bad bit + 1: 1-8, so at most one four with more after it).
; In fours: the fourth with more after it T_BSHORT3 (0.6 s after it: G5),
; the last T_BSHORT7 (1.4 s, before the closer: G6), any other T_BSHORT.
sk_k
	.if V16_GROUP=0
	cmp #3			; the fourth of a count of 5-8
	bne sk_kl
	cpx #5
	bcc sk_kl
	ldx #T_BSHORT3
	jmp skret
	.endif
sk_kl	cmp #0
	beq sk_sh		; still in the short beeps
	sec
	sbc #1
	dex
	bne sk_kl
sk_kx	cmp #0			; X ran out: A = past the short beeps
	beq sk_en
	cmp #4
	bcc sk_pa
	jmp sdone
sk_sh
	.if V16_GROUP=0
	cpx #1			; the last (X: those left, this one too)
	bne @+
	ldx #T_BSHORT7
	jmp skret
@
	.endif
	ldx #T_BSHORT
	jmp skret
sk_en	ldx #T_END
	jmp skret
sk_pa
	.ifndef STANDALONE
	tax			; (A: the pause, 1-3)
	tya			; the speaker (Y bit 6 clear): a pause, no more (the
	and #$40		; words and the ROM phase are timed on POKEY)
	beq sk_p2
	txa
	.endif
	.ifdef SPEECH
	cmp #1			; the first pause: the fault, spoken
	bne sk_p0
	jmp spkf
sk_p0
	.endif
	.ifndef STANDALONE
	lda DDRA		; a pause: with no RAM anywhere the ROM phase
	beq sk_p2		; in its place (rid_go)
	lda DDRB
	beq sk_p2
	tsx
	txa
	beq sk_p2
	jmp rid_go
	.endif
sk_p2	ldx #T_PAUSE
skret
	.ifndef STANDALONE
	tya			; the speaker (Y bit 6 clear): kind X there
	and #$40
	bne sk_tn
	jmp spk_note
sk_tn
	.endif
	tya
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
	jmp frame
sk_gap
	.ifndef STANDALONE
	lda #$09		; a gap: at 15 kHz (voice 1 silent)
	sta AUDCTL
	.endif
	TIMERX sk_gpl,sk_gph
	jmp frame

; sdone: past the tune's end. A pass goes on to the suite (the standalone
; stays, quiet); a fault plays its code again. (The speaker's: spk_end.)
sdone
	.ifndef STANDALONE
	tya			; the speaker (Y bit 6 clear)
	and #$40
	bne sd_tn
	jmp spk_end
sd_tn
	.endif
	ISFAULT sd_f
	.ifdef STANDALONE
	ldy #$7E		; (a position past the end: quiet frames)
	lda #0
	sta IRQEN		; (the timer never fires again)
	jmp frame
	.elseif .def SPEECH
	tya			; the pass's hold (spdone: position 16 on)?
	and #$20
	bne ph_n
	ldy #ST_PASS		; "dead test pass", then the hold, then the suite
	jmp spk_n
ph_n	cpy #$61+2*[PASSN-1]	; a part of the hold is over (Y odd: its
	bne ph_2		; position's gap): the next part's position, or
	jmp handover		; after the last on to the suite
ph_2	iny
ph_t	lda #$09		; POKEY's voices 3 and 4 joined at 15 kHz (TIMERX's
	sta AUDCTL		; 64 kHz counts 1 s at most), polled as the notes
	lda #<T_PASSH		; are (snd: the kernel's frames meanwhile)
	sta AUDF1+4
	lda #>T_PASSH
	sta AUDF1+6
	lda #0
	sta AUDC1+4
	sta AUDC1+6
	sta IRQEN
	lda #4
	sta IRQEN
	sta STIMER
	jmp frame
	.else
	jmp handover
	.endif
sd_f	tya
	and #$80
	ora #$40
	tay
	jmp skind

	.ifdef SPEECH
; The spoken results (8 Mbit): a phrase is a run of nodes (build.py's
; build/speech.asm: nword = the word's bank, nwidx = its entry there; the
; next node is the one after; a node with no bank, nword 0, ends it, and
; so does node 1: a key stopped the word). spk_n plays node Y's word: to
; its bank with A = its entry and Y = the next node, which the word bank
; (wordbank.asm) hands back (main.asm's phase). A fault's phrase is
; picked once (spkf), from the results; the START-released bit waits in
; PACTL bit 1 meanwhile (the words take Y).

; LOWBIT: X = the lowest set bit's number in A (not 0).
.macro LOWBIT
	ldx #0
@	lsr
	bcs @+
	inx
	bne @-
@
.endm

spkf	lda PACTL
	and #$FD
	sta PACTL
	.ifdef ROMID		; the flag won't clear (no PIA: PACTL reads the
	lda PACTL		; floating bus) and there is no RAM anywhere: spk_n
	and #2			; would take this phrase's nodes for the ROM
	beq sf_c		; phase's. No phrase then: node 1, which there
	lda DDRA		; starts the ROM phase from its first turn
	beq sf_c
	lda DDRB
	beq sf_c
	tsx
	txa
	beq sf_c
	ldy #1
	jmp spk_c
sf_c
	.endif
	tya
	bpl sf_0
	lda PACTL		; (bit 7 is only set with the RAM passed: with it
	ora #2			; failed, bit 1 stays clear: the ROM phase's flag)
	sta PACTL
sf_0	lda DDRA		; bank 1: no RAM, zero page, the stack, a bit
	beq sf_2
	cmp #$FF
	bne sf_1
	ldy st_none
	jmp spk_c
sf_1	lda PACTL
	and #1
	beq sf_1s
	ldy #ST_ZP
	jmp spk_c
sf_1s	lda PBCTL
	and #1
	beq sf_1b
	ldy #ST_STACK
	jmp spk_c
sf_1b	lda DDRA
	LOWBIT
	ldy st_ram,x
	jmp spk_c
sf_2	lda DDRB		; bank 2's lowest bit
	beq sf_3
	cmp #$FF
	beq sf_3
	LOWBIT
	ldy st_ram+8,x
	jmp spk_c
sf_3	tsx			; bank 3's
	txa
	beq sf_r
	cmp #$FF
	beq sf_r
	LOWBIT
	ldy st_ram+16,x
	jmp spk_c
sf_r	lda $0400+$413		; the RAM is fine: stage A's (R_ROMBAD)
	lsr
	bcc sf_a
	ldx $0400+$42C		; an OS chip unstable (FX7): its part's letter,
	bmi sf_rn		; then "unstable" (stage A's R_UNST: 0-3 for C to
	ldy st_unst,x		; F, $FF none)
	jmp spk_c
sf_rn	lda $0400+$410		; an OS chip: not there, or bad
	cmp #$FE
	beq sf_nt
	lda $0400+$411
	cmp #$FE
	beq sf_nt
	lda $0400+$412
	cmp #$FE
	beq sf_nt
	ldy #ST_ROM
	jmp spk_c
sf_nt	ldy #ST_ROMNT
	jmp spk_c
sf_a	lsr
	bcc sf_g
	ldy #ST_ANTIC
	jmp spk_c
sf_g	lsr
	bcc sf_p
	ldy #ST_GTIA
	jmp spk_c
sf_p	lsr
	bcc sf_i
	ldy #ST_POKEY
	jmp spk_c
sf_i	ldy #ST_PIA

; spk_c: a fault's phrase is picked (Y its first node): first, through the
; console bank (conbank.asm): with a good RAM page it sends the round's
; lines on the serial console (the screen off: the dark spell the words
; make starts here, a third of a second sooner), with none it sends
; nothing here; either way it comes back with Y as it is, to spk_n (this
; bank's phase).
spk_c	ldx #CONBK
	jmp XBANK

; spk_n: node Y's word, or (node 1) the phrase is over. In the ROM phase
; (ROMID: PACTL bit 1 set, no RAM anywhere) node Y is of its turns'
; phrases: to the speech bank (romid/rspeak.asm), Y as it came.
spk_n
	.ifdef ROMID		; (deadtest.py --static walks this, up to sp_v)
	lda PACTL
	and #2
	beq sp_v
	lda DDRA
	beq sp_v
	lda DDRB
	beq sp_v
	tsx
	txa
	beq sp_v
	ldx #RIDSP
	jmp XBANK
sp_v	RIDPG0			; (not the ROM phase, or no more: its node page,
	.endif			; romid/common.asm, never left in the PIA)
	cpy #1
	beq spdone
	ldx nword,y		; the word's bank (0: the phrase is over)
	beq spdone
	lda nwidx,y		; its entry there (XBANK keeps A)
	iny			; the next node
	jmp XBANK

; spdone: the screen back; a pass holds its results on it, then goes on to
; the suite; a fault, with no RAM anywhere, goes to the ROM phase (rid_go),
; else waits ~2 s quiet (rsnd's tick: then the code again).
; The pass's hold (Mike, 2026-11-27: "hold the dead test pass 15s total";
; 6 s on the screen before that, v0.15 none): 15 s from the results'
; first frame to the hand-over (deadtest.py's show-pass measures 14.98 s:
; where in a frame the hold begins). They show for 1.0 s while the charge
; plays, the screen is off while "dead test pass" is spoken (1.3 s), and
; then they stay 12.7 s more: PASSN parts of T_PASSH each (the timer
; counts 4.17 s at most), Y's positions 16 to 16 + PASSN - 1 (bit 5: past
; any note's; sdone tells them from the tune's end). No key ends the
; hold: a pass reads none (tick). A key while the words play only cuts
; them short (speak.asm), so the total can come up to 1.3 s under 15 s.
PASSN	= 4			; the hold's parts (positions 16-31 at most)
T_PASSH	= 49750			; a part: 3.17 s at 15.7 kHz, 3.18 s to the end of its
				; frame (measured: 12.69 s in all)
	.if PASSN>16
	.error "the pass's hold: 16 parts at most (Y's positions 16-31)"
	.endif
spdone	lda #$22
	sta DMACTL
	ISFAULT sd_ff
	ldy #$60
	jmp ph_t
sd_ff	lda PBCTL		; START or fire pressed while it spoke: on, if
	and #2			; START was released before (PACTL bit 1)
	beq sd_f0
	lda PBCTL
	and #$FD
	sta PBCTL
	lda PACTL
	and #2
	beq sd_f0
	jmp handover
sd_f0	ldy #0
	lda PACTL
	and #2
	beq sd_f1
	ldy #$80
sd_f1	lda DDRA
	beq sd_w
	lda DDRB
	beq sd_w
	tsx
	txa
	beq sd_w
	jmp rid_go
sd_w	tya
	ora #$0C
	tay
	lda #$09
	sta AUDCTL
	lda #<31399
	sta AUDF1+4
	lda #>31399
	sta AUDF1+6
	lda #0
	sta AUDC1+4
	sta AUDC1+6
	sta IRQEN
	lda #4
	sta IRQEN
	sta STIMER
	jmp frame
	.endif

; rdisp: after a frame: the sound's ticks or the ROM phase's (tick sorts
; them by Y bit 6 after the keys).
rdisp	jmp tick

	.ifndef STANDALONE	; (the standalone has no room for it)
; rsnd: spdone's ~2 s wait after a frame (and the keys): when the time is
; up, the code from the start.
rsnd	lda IRQST
	and #4
	beq rn_n
	jmp frame
rn_n	lda PACTL		; the START-released bit to PACTL bit 1 again
	and #$FD
	sta PACTL
	tya
	bpl rn_c
	lda PACTL
	ora #2
	sta PACTL
rn_c
rn_e	tya			; done: the code again
	and #$80
	ora #$40
	tay
	jmp skind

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

; The speaker (POKEY out: show's probes failed; the design's check 3).
; In the tune's place, with nothing of POKEY's: the title row and one
; ready-made line (text.txt's SPK), from a display list ANTIC runs by
; itself (sp_dl); the code on GTIA's speaker, CONSOL bit 3, bits 0-2
; written 0 (the Altirra Hardware Reference Manual, p 436). On a 400/800
; that is the speaker inside the case; on an XL/XE it is in the TV's sound.
; Every beep and gap is a counted loop in A and X (no POKEY timer, no
; VCOUNT, no WSYNC). Which beep: the tune's own position logic (skind),
; with Y bit 6 clear (the tune's is set): skret plays kind X here
; (spk_note), a pause position is a pause and no more (sk_pa: the words
; and the ROM phase's lines are timed on POKEY), and past the end (sdone)
; is spk_end. Y as the tune's: bit 7 START or fire seen up since the loop
; began (with the RAM passed only), bits 1-5 the position, bit 0 the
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
	ldy #0			; the code from the start (bit 6 clear: the speaker)
	jmp skind

; spk_end: past the tune's end (sdone, Y bit 6 clear). A fault: its code
; again (its three pauses are in it). A pass: three pauses (positions 4-6,
; kind T_PAUSE), then the code again; since FX1's guard (spk_loop) the
; speaker never has a pass, and it has no tones for the charge (spk_note).
spk_end	ISFAULT sq_rd
	tya
	lsr
	and #$1F
	cmp #4+3
	bcs sq_rd
	ldx #T_PAUSE
	jmp spk_note
sq_rd	tya
	and #$80
	tay
	jmp skind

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

; spk_note: kind X at Y's position (skret, Y bit 6 clear): its note (Y bit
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

	.endif
	icl 'frame.asm'
