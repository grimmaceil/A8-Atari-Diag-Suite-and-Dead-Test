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
; The kernel uses A and X; Y says where it returns to (rdisp): no stack.
; Rows: 0 title, 2 zero page, 3 stack, 5-7 banks 1-3, 20 the verdict, 22
; the keys on a fault; the rest blank.
C_NONE	= $04			; a bank with no RAM (not a fault above bank 1)
PMCOL	= 30			; the bit digits' first column (76543210)

	icl 'framemac.asm'

; The tones (report.asm's tt_* tables, copied: kinds T_ALONG 0 to T_DM3
; 10) and a silent one (T_PAUSE, ~1 s); lengths in POKEY timer counts at
; 64 kHz with voices 3 and 4 joined: report.asm's units (256 scan lines,
; 16.3 ms) x 1042.
T_ALONG	= 0			; (defs.asm's numbers: the table's order)
T_BSHORT = 1
T_END	= 2
T_J1	= 3
T_DM1	= 8
T_PAUSE	= 11
T_RLONG	= 12			; the ROM test's code (test 1, item 3): lower
T_RSHORT = 13			; tones, as report.asm's
sk_frq	dta F_LONG, F_SHORT, F_END, F_J0, F_J1, F_J2, F_J3, F_LONG, F_D1, F_D1, F_D2, 0
	dta F_RLONG, F_RSHORT
sk_col	dta C_RED+4, C_RED+4, C_RED+4, C_GREEN+4, C_GREEN+4, C_GREEN+4, C_GREEN+4
	dta C_GREEN+4, C_RED+4, C_RED+4, C_RED+4, C_RED, C_RED+4, C_RED+4
sk_lnl	dta <[37*1042-1], <[12*1042-1], <[37*1042-1], <[7*1042-1], <[7*1042-1]
	dta <[7*1042-1], <[20*1042-1], <[37*1042-1], <[15*1042-1], <[15*1042-1]
	dta <[55*1042-1], <[61*1042-1], <[37*1042-1], <[12*1042-1]
sk_lnh	dta >[37*1042-1], >[12*1042-1], >[37*1042-1], >[7*1042-1], >[7*1042-1]
	dta >[7*1042-1], >[20*1042-1], >[37*1042-1], >[15*1042-1], >[15*1042-1]
	dta >[55*1042-1], >[61*1042-1], >[37*1042-1], >[12*1042-1]
sk_gpl	dta <[12*1042-1], <[12*1042-1], <[12*1042-1], <[2*1042-1], <[2*1042-1]
	dta <[2*1042-1], <[12*1042-1], <[12*1042-1], <[6*1042-1], <[6*1042-1]
	dta <[25*1042-1], 0, <[12*1042-1], <[12*1042-1]
sk_gph	dta >[12*1042-1], >[12*1042-1], >[12*1042-1], >[2*1042-1], >[2*1042-1]
	dta >[2*1042-1], >[12*1042-1], >[12*1042-1], >[6*1042-1], >[6*1042-1]
	dta >[25*1042-1], 0, >[12*1042-1], >[12*1042-1]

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

; show (phase 0): stage B's results, from the PIA and S, with their sound:
; a pass plays the charge and hands over; a fault plays its code (the
; suite's tones: doom, a long beep per the first bad bank's number, short
; beeps for its lowest bad bit's number + 1, the end tone, 3 s quiet)
; round after round, until any key (after a release; with the RAM passed) goes on.
; SELECT or down plays the code again from the start; OPTION or up turns
; the screen off while held, so the whole screen is the border's flashes.
;
; Y carries the state from frame to frame: bit 6 set (rdisp: a sound
; tick), bit 7 START released since the fault began, bits 1-5 the position
; in the tune, bit 0 the note (0) or the gap after it (1).
show	lda #>FONTAT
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
; (T_J1-T_J4). A fault: doom (T_DM1-T_DM3), a long beep per the first bad
; bank's number, short beeps for its lowest bad bit's number + 1, the end
; tone, three silent pauses.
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
skf	lda DDRA		; the first bad bank, its mask in A
	beq skf2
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
	cmp #1
	bcc sk_lg
	sbc #1
	jmp sk_k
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
	cmp #2
	bcc sk_lg
	sbc #2
	jmp sk_k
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
	cmp #3
	bcc sk_lg
	sbc #3
	jmp sk_k
sk_dm	adc #T_DM1		; doom (C clear)
	tax
	jmp skret
sk_lg	ldx #T_ALONG
	jmp skret
; skr: the RAM is fine: stage A's fault (R_ROMBAD, in $0400's page: the
; RAM passed): bit 0 an OS chip: test 1's code (one long), item 3 (three
; short); bits 1-2 ANTIC or GTIA: test 7; bit 3 POKEY: test 6; bit 4 the
; PIA: test 4 (its ports); one short beep each; the ROM test's tones.
.macro SXPOS
	tya
	lsr
	and #$1F
	cmp #3
	bcs @+
	jmp sk_dm
@	sbc #3
.endm

; SXLONG n: past n long beeps on to the short ones (sk_kr), or a long one.
.macro SXLONG
	cmp #:1
	bcs @+
	jmp sk_rl
@	sbc #:1
	jmp sk_kr
.endm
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
sk_kr	cmp #0
	beq sk_rs
	sec
	sbc #1
	dex
	bne sk_kr
	jmp sk_kx
sk_rl	ldx #T_RLONG
	jmp skret
sk_rs	ldx #T_RSHORT
	jmp skret
; sk_k: A = the position after the long beeps, X = the short beeps' count.
sk_k	cmp #0
	beq sk_sh		; still in the short beeps
	sec
	sbc #1
	dex
	bne sk_k
sk_kx	cmp #0			; X ran out: A = past the short beeps
	beq sk_en
	cmp #4
	bcc sk_pa
	jmp sdone
sk_sh	ldx #T_BSHORT
	jmp skret
sk_en	ldx #T_END
	jmp skret
sk_pa
	.ifdef SPEECH
	cmp #1			; the first pause: the fault, spoken
	bne sk_p0
	jmp spkf
sk_p0
	.endif
	.ifndef STANDALONE
	lda DDRA		; a pause: with no RAM anywhere the OS chips
	beq sk_p2		; are shown in its place (rphase; the 8 Mbit:
	lda DDRB		; the ROM phase, rid_go)
	beq sk_p2
	tsx
	txa
	beq sk_p2
	.ifdef ROMID
	jmp rid_go
	.else
	jmp rphase
	.endif
	.endif
sk_p2	ldx #T_PAUSE
skret	tya
	and #1
	bne sk_gap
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
sk_gap	TIMERX sk_gpl,sk_gph
	jmp frame

; sdone: past the tune's end. A pass goes on to the suite (the standalone
; stays, quiet); a fault plays its code again.
sdone	ISFAULT sd_f
	.ifdef STANDALONE
	ldy #$7E		; (a position past the end: quiet frames)
	lda #0
	sta IRQEN		; (the timer never fires again)
	jmp frame
	.elseif .def SPEECH
	ldy #ST_PASS		; "dead test pass", then the suite
	jmp spk_n
	.else
	jmp handover
	.endif
sd_f	tya
	and #$80
	ora #$40
	tay
	jmp skind

	.ifdef SPEECH
; The spoken results (8 Mbit): a phrase is a chain of nodes (build.py's
; build/speech.asm: nword = the word's bank, nnext = the next node; node 1
; ends it). spk_n plays node Y's word: to its bank with Y = the next node,
; which the word bank hands back (main.asm's phase). A fault's phrase is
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
	jmp spk_n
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
	jmp spk_n
sf_1	lda PACTL
	and #1
	beq sf_1s
	ldy #ST_ZP
	jmp spk_n
sf_1s	lda PBCTL
	and #1
	beq sf_1b
	ldy #ST_STACK
	jmp spk_n
sf_1b	lda DDRA
	LOWBIT
	ldy st_ram,x
	jmp spk_n
sf_2	lda DDRB		; bank 2's lowest bit
	beq sf_3
	cmp #$FF
	beq sf_3
	LOWBIT
	ldy st_ram+8,x
	jmp spk_n
sf_3	tsx			; bank 3's
	txa
	beq sf_r
	cmp #$FF
	beq sf_r
	LOWBIT
	ldy st_ram+16,x
	jmp spk_n
sf_r	lda $0400+$413		; the RAM is fine: stage A's (R_ROMBAD)
	lsr
	bcc sf_a
	lda $0400+$410		; an OS chip: not there, or bad
	cmp #$FE
	beq sf_nt
	lda $0400+$411
	cmp #$FE
	beq sf_nt
	lda $0400+$412
	cmp #$FE
	beq sf_nt
	ldy #ST_ROM
	jmp spk_n
sf_nt	ldy #ST_ROMNT
	jmp spk_n
sf_a	lsr
	bcc sf_g
	ldy #ST_ANTIC
	jmp spk_n
sf_g	lsr
	bcc sf_p
	ldy #ST_GTIA
	jmp spk_n
sf_p	lsr
	bcc sf_i
	ldy #ST_POKEY
	jmp spk_n
sf_i	ldy #ST_PIA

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
	lda nword,y
	tax
	lda nnext,y
	tay
	jmp XBANK

; spdone: the screen back; a pass goes on to the suite; a fault, with no
; RAM anywhere, shows the OS chips (rphase; with ROMID the ROM phase,
; rid_go), else waits ~2 s quiet (the ROM phase's tick with its last chip:
; then the code again).
spdone	lda #$22
	sta DMACTL
	ISFAULT sd_ff
	jmp handover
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
	.ifdef ROMID
	jmp rid_go
	.else
	jmp rphase
	.endif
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
	.ifndef ROMID		; (the 8 Mbit has the ROM phase instead: rid_go)
; rphase: with no RAM anywhere, in the fault round's pause: each OS chip in
; turn, ~1.5 s each, in row 9 by its CRC-8 (romcrc8.asm: known, unknown, or
; a floating bus: not there). While Y holds a CRC-8, the START-released bit
; waits in PACTL bit 1; then Y = that bit, bit 6 clear, the chip (bits
; 2-3: 0 $D800, 1 $E000, 2 $F000, 3 the XL/XE image) and its result (bits
; 0-1: 0 known, 1 unknown, 2 not there), which row 9's fragment comes from.
rphase	lda PACTL
	and #$FD
	sta PACTL
	tya
	bpl rp_m
	lda PACTL
	ora #2
	sta PACTL
rp_m	lda $C000		; the machine: RAM at $C000 (it takes a write)
	tax			; or page $C0 floating = a 400/800
	eor #$FF
	sta $C000
	cmp $C000
	stx $C000
	bne rp_mf
	jmp rpch0
rp_mf	ldy #0
	ldx #0
rp_c0	tya
	eor.w $C000,x
	tay
	lda crc8t,y
	tay
	inx
	bne rp_c0
	cpy #C8FL_C0
	beq rpch0
	jmp rpchx

; C8PAGES lo, hi: byte X of pages lo to hi-1 into the CRC-8 in Y.
.macro C8PAGES
	.rept :2-:1
	tya
	eor.w $100*[:1+.r],x
	tay
	lda crc8t,y
	tay
	.endr
.endm

; C8RES list, floating, chip: A = the result for the CRC-8 in Y (0 known,
; 1 unknown, 2 not there), with the chip number, to rp_show.
.macro C8RES
	ldx :1
@	tya
	cmp :1,x
	beq @+1
	dex
	bne @-
	cpy #:2
	bne @+
	lda #2
	jmp @+2
@	lda #1
	jmp @+1
@	lda #0
@	ora #4*:3
	jmp rp_show
.endm

rpch0	ldy #0
	ldx #0
rp0	C8PAGES $D8,$E0
	inx
	beq *+5
	jmp rp0
	C8RES c8_d8,C8FL_D8,0
rpch1	ldy #0
	ldx #0
rp1	C8PAGES $E0,$F0
	inx
	beq *+5
	jmp rp1
	C8RES c8_e0,C8FL_E0,1
rpch2	ldy #0
	ldx #0
rp2	C8PAGES $F0,$100
	inx
	beq *+5
	jmp rp2
	C8RES c8_f0,C8FL_F0,2
rpchx	ldy #0
	ldx #0
rpx	C8PAGES $C0,$D0
	C8PAGES $D8,$100
	inx
	beq *+5
	jmp rpx
	C8RES c8_xl,C8FL_XL,3

; rp_show: A = the chip and result: into Y with the START-released bit,
; then ~1.5 s of frames (POKEY's 15 kHz clock: voices 3 and 4 joined).
rp_show	tay
	lda PACTL
	and #2
	beq rs_t
	tya
	ora #$80
	tay
rs_t	lda #$09
	sta AUDCTL
	lda #<23549
	sta AUDF1+4
	lda #>23549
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

; rsnd: the ROM phase after a frame (and the keys): the next chip when the
; time is up; after the last, the code from the start. (With ROMID only
; spdone's ~2 s wait comes here: Y bits 2-3 its last chip's.)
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
	.ifndef ROMID
	tya
	and #$0C
	bne rn_1
	jmp rpch1
rn_1	cmp #4
	bne rn_e
	jmp rpch2
	.endif
rn_e	tya			; done: the code again
	and #$80
	ora #$40
	tay
	jmp skind

	.ifndef ROMID
; rpfrag: row 9's fragment in the ROM phase, by Y bits 0-3.
rpfl	dta <DT_OSD8_OK,<DT_OSD8_UNK,<DT_OSD8_NONE,<DT_BLANK
	dta <DT_OSE0_OK,<DT_OSE0_UNK,<DT_OSE0_NONE,<DT_BLANK
	dta <DT_OSF0_OK,<DT_OSF0_UNK,<DT_OSF0_NONE,<DT_BLANK
	dta <DT_OSXL_OK,<DT_OSXL_UNK,<DT_OSXL_NONE,<DT_BLANK
rpfh	dta >DT_OSD8_OK,>DT_OSD8_UNK,>DT_OSD8_NONE,>DT_BLANK
	dta >DT_OSE0_OK,>DT_OSE0_UNK,>DT_OSE0_NONE,>DT_BLANK
	dta >DT_OSF0_OK,>DT_OSF0_UNK,>DT_OSF0_NONE,>DT_BLANK
	dta >DT_OSXL_OK,>DT_OSXL_UNK,>DT_OSXL_NONE,>DT_BLANK

; ROW9: row 9's fragment (frame.asm): stage A's OS line, else the ROM phase's
.macro ROW9
	OSROW $3C0,fr_o9
	tya			; no RAM: the ROM phase's line, or blank
	and #$40
	bne fr_n9
	tya
	and #$0F
	tax
	lda rpfl,x
	sta DLISTL
	lda rpfh,x
	sta DLISTH
	jmp fr_o9
.endm

	.else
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
	.endif

	.endif
	icl 'frame.asm'
