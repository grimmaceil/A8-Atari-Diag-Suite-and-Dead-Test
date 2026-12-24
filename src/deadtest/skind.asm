; The tune's position logic, shared by the banks that play the dead
; test's codes (the flow-first plan's Task 1, call C2): the show bank
; (show.asm, and the standalone's), whose skret plays kind X as the tune,
; on POKEY, and the speaker's bank (spkbank.asm, SPKBK), whose skret plays
; it on GTIA's speaker. The code is the show bank's skind, moved unchanged.
; The including bank defines, after this file:
;   sk_pa   a pause position (A: the pause, 1-3): a branch reaches it from
;           sk_kx, so it comes straight after this file; it ends at skret
;           with X = T_PAUSE (the show bank first speaks the fault or runs
;           the ROM phase there: show.asm);
;   skret   kind X at Y's position: its note (Y bit 0 clear) or the gap
;           after it (set);
;   sdone   past the code's end.
; And before it: kinds.asm (the kinds' numbers, V16_*), framemac.asm
; (ISFAULT, and B1MASK-B3MASK: the store). It reads the RAM test's
; results (each bank's mask by B1MASK-B3MASK) and, with the RAM passed,
; stage A's R_ROMBAD, R_IDS and row 9 in the page at $0400. In the bad-PIA
; round's banks (NOPIA: NOPIABK, SPKNPBK; the flow-first plan's Task 8)
; ISFAULT is always a fault and banks 2 and 3 read as no RAM (framemac.asm):
; S not 0, bank 1's no-RAM code (sk1n); S 0, stage A's fault, R_ROMBAD's
; lowest set bit without the PIA's (bit 4: its code is its turn's, the
; round's last, since the flow-first plan's Task 9; skr below); with no
; other part bad no code, the results held NPHOLD silent positions (~6 s).
; Y: bits 1-5 the position (31 at most), bit 0 the note or its gap; skind
; reads Y and never changes it (bits 7 and 6 are the including bank's: in
; the 8 Mbit's two the inputs' fresh bits, the flow-first plan's Task 13; the
; standalone's show bank sets bit 6 too: its tick's fresh bit for the code
; again and the screen off, the three-ways plan's Task 6).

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
; kept: kinds.asm.)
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
skf	B1MASK			; the first bad bank, its mask in A
	beq skf2
	.ifdef NOPIA		; the bad-PIA round (the flow-first plan's Task 8):
	lda #$FF		; S not 0 is bank 1 not proved, which bit sbns
	.endif			; doesn't keep: bank 1's no-RAM code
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
; In the bad-PIA round (NOPIA: NOPIABK, SPKNPBK) stage A's fault without
; the PIA's bit (4: the round's own probe's), whose code and words are its
; ROM-phase turn's, the round's last (romid/pcode.asm: the flow-first
; plan's Task 9, call C4). With no other part bad, no code: NPHOLD silent
; positions (the results on the screen ~6 s, a fresh key goes on: each
; T_PAUSE's second, with T_ALONG's quiet after it, a code's g1, 0.2 s:
; T_PAUSE's own is none, and a note after a timer loaded with none can
; end at once, the timer's IRQ race: so after a code's closer only its
; first pause is a whole second), then the first pause (sk_pa: NOPIABK's
; phrase, "pia bad" since task AT1, ruling T12-6: spkf.asm's sf_i; then the
; ROM phase), past it the code's end (sdone).
; NPHOLD: 5, 1.2 s each, ~6 s (Mike, 2026-12-13, ruling MR-3: "About 6 s";
; it was 3, 3.6 s, flow-first Task 9); positions 0 to NPHOLD-1, then
; NPHOLD the pause, within Y's 31.
	.ifdef NOPIA
NPHOLD	= 5
skr	lda $0400+$413
	and #$0F
	bne skr_c
	tya
	lsr
	and #$1F
	cmp #NPHOLD
	bcs sk_n3
	ldx #T_PAUSE		; the note: a silent second
	tya
	lsr
	bcc sk_n2
	ldx #T_ALONG		; its quiet: T_ALONG's (0.2 s)
sk_n2	jmp skret
sk_n3	bne sk_n4
	lda #1
	jmp sk_pa
sk_n4	jmp sdone
	.else
skr
	.endif
skr_c
	.if V16_CHIP
	lda $0400+$413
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
	tya			; past doom and the marker: the position in X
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
