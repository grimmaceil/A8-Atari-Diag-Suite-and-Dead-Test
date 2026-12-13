; The PIA's turn's code (romid/turn.asm includes this at its end in the
; PIA turn's display bank alone, RIDTURN = T_PIA: after the turn's code, so
; its tone blocks' page rule and its screens' 1K rule pad nothing there;
; romid/chips.asm's check comes first, as for every chip turn).
; pc_go: the PIA's code (the flow-first plan's Task 9, call C4: the PIA's
; verdict last, its code and words from this turn, the round's last; before
; it the bad-PIA round, NOPIABK, played them in its tune). From turn.asm's
; rd_v, when line r's ~1.5 s are up and r is a fault's (RT_PIA_BAD or
; RT_PIA_RS: Y), on every round with the PIA bad, the RAM good or not:
; signals.txt's row 26, dead: doom, the marker, four long, one short, the
; closer (its three pauses left out: the words and the next round follow),
; the kinds the tune's position logic gives a PIA (skind.asm's skr: pc_k,
; with v0.16's codes where the build takes them, V16_CHIP, V16_GROUP).
; Each note on POKEY's voice 1 (the tune's AUDF and AUDCTL, build/
; signals.asm's sk_frq and sk_ctl) and on the console speaker at once (its
; pitch and length the speaker's bank's: SG_SPKK, spkbank.asm's SPKTONE
; without its look at the keys), the border its flash, then red; its quiet
; after it (SG_SP_GQ's half units). Every length is counted by the CPU (A
; and X): no POKEY timer, no VCOUNT, so the code plays with POKEY out (the
; speaker alone then) or ANTIC out, and nothing waits on a chip (the flow-
; first plan's rule B4). Meanwhile the screen is the title and line r in
; row 9, from a display list ANTIC runs by itself (pc_dlb, pc_dlr). Y: bit
; 7 the line (set: REGISTER SELECT), bits 0-4 the position in pc_k. Then
; rd_vn with Y = r: its phrase, NOPIABK's NP_PIA where P_PIAF fails.
; No key is read while it plays (about 11 s): the next turn's frames, or
; the next round's tune, take a fresh press. No RAM, no stack.
	.if [RT_PIA_BAD<>1] .or [RT_PIA_RS<>2]
	.error "romid/pcode.asm: pc_dlb and pc_dlr show romtext.txt's RPIA L01 (BAD) and L02 (BAD: REGISTER SELECT)"
	.endif
PC_U	= 256*114		; a unit (256 scan lines), in CPU cycles
PC_IT	= 19			; a tone's delay loop's turn (7 nops, sbc, bne)
PC_HK	= 247			; a half unit of quiet: turns of 59 cycles (27 nops)

; PCNOX n: the next n bytes inside one page, with NOPs before them if not
; (a branch taken to another page costs a cycle more: a counted loop's
; time; spkbank.asm's NOCROSS).
.macro PCNOX
	.if [*&$FF]+:1>$100
	:[$100-[*&$FF]] nop
	.endif
.endm

; SPKK kind, units, audf, tone: build/signals.asm's SG_SPKK lines (as
; spkbank.asm's): kind's beep, units long at AUDF audf's pitch: X its
; periods (0: 256), then its tone block.
.macro SPKK
	cpx #:1
	bne sk_n
	.if [:2*PC_U+28*[:3+1]]/[56*[:3+1]]>=256
	ldx #0
	.else
	ldx #[:2*PC_U+28*[:3+1]]/[56*[:3+1]]
	.endif
	jmp :4
sk_n
.endm

; PCTONE audf: the speaker's tone at AUDF audf's pitch (half a period 28 x
; (audf + 1) cycles), X periods (0: 256): CONSOL bit 3 high, then low
; (bits 0-2 written 0), each half a counted loop in A; then pc_nd. (In one
; page: PC_TN bytes. Seven NOPs written out: in a macro :7 is its
; seventh argument.)
PC_TN	= 41
.macro PCTONE
	.if [[28*[:1+1]-7]/PC_IT>255] .or [[28*[:1+1]-12]/PC_IT<1]
	.error "PCTONE: the pitch is out of the delay loop's range"
	.endif
	PCNOX PC_TN
pt_0	sec			; (sbc #1 from 1 up never borrows: C stays set)
pt_p	lda #8
	sta CONSOL
	lda #[28*[:1+1]-7]/PC_IT
pt_1	nop
	nop
	nop
	nop
	nop
	nop
	nop
	sbc #1
	bne pt_1
	sta CONSOL		; (A 0: low)
	lda #[28*[:1+1]-12]/PC_IT
pt_2	nop
	nop
	nop
	nop
	nop
	nop
	nop
	sbc #1
	bne pt_2
	dex
	bne pt_p
	jmp pc_nd
	.if *-pt_0<>PC_TN
	.error "PCTONE: PC_TN is its size"
	.endif
.endm

pc_go	cpy #RT_PIA_RS
	bne pc_b
	SETDL pc_dlr		; the title and the line, from ROM
	ldy #$80
	bne pc_s
pc_b	SETDL pc_dlb
	ldy #0
pc_s	lda #$22
	sta DMACTL
	lda #0
	sta IRQEN		; (no timer: the lengths are counted)
	sta CONSOL		; (the speaker at rest)
pc_n	tya			; the note at Y's position
	and #$1F
	tax
	lda pc_k,x
	tax
	lda pc_col,x		; its flash
	sta COLBK
	lda pc_ctl,x		; voice 1: its clock, its pitch, on
	sta AUDCTL
	lda pc_frq,x
	sta AUDF1
	lda #AUD_ON
	sta AUDC1
	SG_SPKK			; the speaker: its periods, its tone block
	jmp pc_nd		; (no other kind comes)
pc_nd	lda #AUD_OFF		; the note over: voice 1 silent, the border red
	sta AUDC1		; (the status: a fault), AUDF1 0 between notes (as
	lda #0			; the tune's snd: each note's pitch a new write)
	sta AUDF1
	lda #C_RED
	sta COLBK
	tya			; its quiet
	and #$1F
	tax
	lda pc_k,x
	tax
	lda pc_gq,x
	beq pc_nx
	tax
	PCNOX 37
pq_0	sec			; X half units (128 scan lines' time)
pq_q	lda #PC_HK
pq_1	:27 nop
	sbc #1
	bne pq_1
	dex
	bne pq_q
pc_nx	iny			; the next position
	tya
	and #$1F
	cmp #PC_KN
	bcs pc_e
	jmp pc_n
pc_e	lda #0			; the code over: on with line r (its words)
	sta AUDCTL
	tya
	bmi pc_er
	ldy #RT_PIA_BAD
	jmp rd_vn
pc_er	ldy #RT_PIA_RS
	jmp rd_vn
	.if pc_nx-pq_0<>37
	.error "romid/pcode.asm: the quiet's loop is 37 bytes (PCNOX)"
	.endif
; The tone blocks: one for each speaker pitch SG_SPKK names (spkbank.asm's
; set: a pitch with no block here stops the build).
sq_t72	PCTONE 72		; long
sq_t35	PCTONE 35		; short
	.if SG_CLOSER_V16	; (closer.v16: v0.16's closer)
sq_t144	PCTONE 144
	.else
sq_t149	PCTONE 149		; closer15
	.endif
sq_t47	PCTONE 47		; rshort
sq_t121	PCTONE 121		; doom.1, doom.2
sq_t172	PCTONE 172		; doom.3
sq_t96	PCTONE 96		; rlong
sq_t40	PCTONE 40		; the marker's blips
; The tables (build/signals.asm, from src/common/signals.txt: the tune's)
pc_frq	SG_SK_FRQ
pc_ctl	SG_SK_CTL
pc_col	SG_SK_COL
pc_gq	SG_SP_GQ
; pc_k: the PIA's code, a kind a position (skind.asm's skr for the PIA,
; bit 4 of R_ROMBAD: doom, the marker, SXLONG 4, one short, the closer)
pc_k	dta T_DM1,T_DM1+1,T_DM1+2
	.if V16_CHIP=0
	dta T_MK1,T_MK1+1
	.endif
	.if V16_GROUP
	dta T_RLONG,T_RLONG,T_RLONG,T_RLONG,T_RSHORT
	.else
	dta T_RLONG,T_RLONG,T_RLONG,T_RLONG7,T_RSHORT7
	.endif
	dta T_END
PC_KN	= *-pc_k
; The code's screens: the title row and line r in row 9 (as the plain
; show's: romid/plain.asm), each inside 1K (ANTIC's list counter)
	.if [*&$3FF]+20>$400
	.align $400
	.endif
pc_dlb	dta $70,$70,$70,$42,a(scr)
	:8 dta $70
	dta $42,a(DT_RPIA_L01_L),$41,a(pc_dlb)
	.if [*&$3FF]+20>$400
	.align $400
	.endif
pc_dlr	dta $70,$70,$70,$42,a(scr)
	:8 dta $70
	dta $42,a(DT_RPIA_L02_L),$41,a(pc_dlr)
