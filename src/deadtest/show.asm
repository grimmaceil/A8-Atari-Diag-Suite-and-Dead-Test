; The show: the results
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
; the keys (on a fault: two functions' three ways, text.txt's KEYS); the rest blank.
	icl 'framemac.asm'
	icl 'lineshow.asm'	; (C_NONE, PMCOL, KSETUP)
	icl 'probe.asm'		; (macros: tick takes P_GTIA and P_POKEYQ)

; The tune's kinds (the numbers of build/signals.asm's SG_STD_* tables, which check them:
; mksignals.py's DEAD_STD): the tones as the suite's, a silent one (T_PAUSE, ~1 s), the ROM
; test's lower pair. Lengths are POKEY timer counts, voices 3 and 4 joined: units of 256 scan
; lines x 1042 at 64 kHz. No room here for the 8 Mbit's sounds: the tables and the codes are
; v0.16's, the file's alternates (mksignals.py's STANDALONE: closer.v16, doomgap.v16,
; passbeep.v16; chipcodes.v16: no marker, an OS chip three short for any part; grouping.v16:
; every count played straight; bank1noram.v16: bank 1 with no RAM as its D0), every note and gap
; at 64 kHz (after the font: main.asm).
T_ALONG	= 0
T_BSHORT = 1
T_END	= 2
T_J1	= 3
T_DM1	= 8
T_PAUSE	= 11
T_RLONG	= 12
T_RSHORT = 13
	.if [SG_STD_CHIPCODES_V16=0] .or [SG_STD_GROUPING_V16=0] .or [SG_STD_BANK1NORAM_V16=0]
	.error "the 8K standalone has no room for the new codes: mksignals.py's STANDALONE takes chipcodes.v16, grouping.v16 and bank1noram.v16"
	.endif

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
; a pass plays the charge and stays, quiet; a fault plays its code (the
; suite's tones: doom, a long beep per the first bad bank's number, short
; beeps for its lowest bad bit's number + 1, the end tone, 3 s quiet), round after round.
; T, SELECT or down plays the code again from the start; F, OPTION or up
; turns the screen off while held, so the whole screen is the border's
; flashes.
;
; Y carries the state from frame to frame: bits 1-5 the position in the tune (31, past any
; code's end), bit 0 the note (0) or the
; gap after it (1), bit 6 the fresh bit of the code again's and the screen off's lines (tick).
show
	KSETUP			; (lineshow.asm: the font, player 0, the screen on)
	ldy #Y_TUNE		; the tune from the start
	jmp skind

; Y_TUNE: Y at the tune's start: 0. A press's restart clears bit 6, tick's fresh bit; sd_f's
; (the code's own) keeps it: a screen off held goes on through it.
Y_TUNE	= 0

; tick: after each frame: the keys. A pass reads none (it has nothing to play again and never
; goes on; row 22 is blank there).
; On a fault two functions, each by its three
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
;   bank 2's mask, at the probe's own value): a bus that reads $FF or the
;   address's high byte fails the $3C at once, a varying one passes about 1
;   time in 2^21. The store is the PIA itself, never probed:
;   with the PIA out its rows read the bus anyway.
; Both act on a fresh press only (Y bit 6, set with none of their lines
; down, cleared by the restart: a SELECT held or stuck restarted the code
; every frame before). No other input acts.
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

; skind: X = the kind at Y's position (bits 1-5; 31 at most), then its note (Y bit 0 clear) or
; its gap (set): skret; past the code's end, sdone. A pass: the charge (T_J1 on). A fault: doom
; (T_DM1 on); where, the long beeps (the first bad bank's number; a chip's count); what, the
; short ones (the bank's lowest bad bit's number + 1; a chip's); the closer (T_END); three
; silent pauses (sk_pa). Y is never changed here.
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

; SKLONG n: bank n's long beeps: past them on to its short ones (sk_k, X their count).
.macro SKLONG
	cmp #:1
	bcc sk_lg
	sbc #:1			; (C set) past them
	jmp sk_k
.endm
skf	B1MASK			; the first bad bank, its mask in A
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
	SKLONG 1
skf2	B2MASK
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
skf3	B3MASK			; bank 3 (when it is the fault)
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

; skr: the RAM is fine: a chip's code, by the bits at $0400+$413 (0 an OS chip, 1 and 2
; ANTIC's and GTIA's, 3 POKEY's, else the PIA's): its long beeps, its short ones.
; SXLONG n: a chip's n long beeps: past them on to the short ones (sk_kr, X their count).
.macro SXLONG
	cmp #:1
	bcs xl_p
	jmp sk_rl
xl_p
	sbc #:1			; (C set) past them: the short ones
	jmp sk_kr
.endm
; SXPOS: past doom: the position in A, or one of doom's notes.
.macro SXPOS
	tya
	lsr
	and #$1F
	cmp #3
	bcs @+
	jmp sk_dm
@	sbc #3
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
; sk_k: A = the position after the long beeps, X = the short beeps' count (the lowest bad
; bit + 1: 1-8).
sk_k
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
sk_sh	ldx #T_BSHORT
	jmp skret
sk_en	ldx #T_END
	jmp skret
sk_pa				; (A: the pause, 1-3)
	ldx #T_PAUSE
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
sk_gap
	TIMERX sk_gpl,sk_gph
	jmp frame

; sdone: past the tune's end. A pass stays, quiet; a fault plays its code again.
sdone	ISFAULT sd_f
	ldy #$7E		; (a position past the end: quiet frames)
	lda #0
	sta IRQEN		; (the timer never fires again)
	jmp frame
sd_f	tya
	and #$C0		; fresh bit: F, OPTION or up held keeps the screen
	tay
	jmp skind


; rdisp: after a frame.
rdisp	jmp tick

	icl 'frame.asm'
