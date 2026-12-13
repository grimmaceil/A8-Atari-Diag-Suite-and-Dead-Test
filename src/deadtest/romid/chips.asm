; The chip turns' checks (turn.asm includes this in the ANT, GTI, POK and
; PIA display banks, each assembling its own check): v0.15's chips.asm
; (stage A, with RAM), here in A, X and Y alone: no RAM, no stack. Entered
; from the bank's phase with Y = 0; each ends at rid_sh with Y = r, the line
; to show (romidsym.asm's RT_<T>_*). Meanwhile the screen is this bank's own:
; the title row alone (dtop), so a bank switch leaves nothing stray on it.

; WAITFR n: n frames (VCOUNT through 0 n times), as stagea.asm's FRAMES.
; Every wait is counted: VCOUNT read at once, then every second line (each
; value once, as VTRY reads it), at most 256 tries of two line syncs a
; frame (512 lines: a PAL frame is 312). So a VCOUNT that never reads 0,
; or never leaves it (a bad ANTIC), ends it all the same, in about the
; time n frames take: POKEY's check times its timer across it. Uses A, X
; and Y (free in both checks that wait: GTIA's and POKEY's).
.macro WAITFR
	ldx #:1
wf_f	ldy #0			; (Z set: the first read at once)
	beq wf_0
wf_1	sta WSYNC		; to VCOUNT 0
	sta WSYNC
wf_0	lda VCOUNT
	beq wf_2
	dey
	bne wf_1
	beq wf_e		; (the frame's tries over)
wf_2	sta WSYNC		; on past 0
	sta WSYNC
	lda VCOUNT
	bne wf_e
	dey
	bne wf_2
wf_e	dex
	bne wf_f
.endm

; VTRY next: one try of the ANTIC check, to next when it fails, on with
; Y = VCOUNT's top when it passes: VCOUNT every second scan line (each value
; once), 256 times (512 lines: a frame and more); its top must be 130 (NTSC,
; 262 lines) or 155 (PAL, 312), and it must wrap (read below the top so far:
; the next frame began). The top so far stays in Y, compared through
; rid_id (CMP rid_id,Y: A against Y); the wrap is which copy of the loop runs.
.macro VTRY
	ldy #0
	ldx #0
vt_1	sta WSYNC		; not wrapped yet
	sta WSYNC
	lda VCOUNT
	cmp rid_id,y
	bcc vt_2		; below the top so far: it wrapped
	tay
	inx
	bne vt_1
	jmp :1			; it never wrapped
vt_2	sta WSYNC		; wrapped: the top still goes up
	sta WSYNC
	lda VCOUNT
	cmp rid_id,y
	bcc vt_3
	tay
vt_3	inx
	bne vt_2
	cpy #130
	beq vt_ok
	cpy #155
	beq vt_ok
	jmp :1			; the top wrong
vt_ok
.endm

; HOME: this bank's own screen (the title row alone) while a check runs.
.macro HOME
	SETDL dtop
	lda #$22
	sta DMACTL
.endm

	.if RIDTURN=T_ANT
; ANTIC: VCOUNT's top 130 or 155, and it wraps; up to three tries (one
; glitch after a quick power off and on isn't a bad chip).
	HOME
	VTRY ca_2
	jmp ca_ok
ca_2	VTRY ca_3
	jmp ca_ok
ca_3	VTRY ca_b
ca_ok	ldy #RT_ANT_OK
	jmp rid_sh
ca_b	ldy #RT_ANT_BAD
	jmp rid_sh

	.elseif RIDTURN=T_GTI
; GTIA: its PAL flag agrees with the frame ANTIC makes (PAL: VCOUNT's top
; 155, NTSC 130: ANTIC's check, three tries, again), and player 0 over the
; title row (inverse: lit across) sets its playfield collision, which HITCLR
; clears. Both need ANTIC: with ANTIC bad, GTIA isn't judged (--).
	HOME
	VTRY cg_2
	jmp cg_f
cg_2	VTRY cg_3
	jmp cg_f
cg_3	VTRY cg_s
cg_f	lda PAL
	and #$0E
	beq cg_p
	cmp #$0E
	bne cg_x
	cpy #130		; NTSC
	beq cg_c
cg_x	jmp cg_b		; (cg_b is past two WAITFRs: out of a branch's reach)
cg_p	cpy #155		; PAL
	bne cg_x
cg_c	lda #0			; player 0 written directly, normal width
	sta GRACTL
	sta SIZEP0
	lda #100		; across the title row's middle
	sta HPOSP0
	sta HITCLR
	lda #$FF
	sta GRAFP0
	WAITFR 2
	lda P0PF
	beq cg_b
	lda #0
	sta GRAFP0
	sta HITCLR
	WAITFR 2
	lda P0PF
	bne cg_b
	ldy #RT_GTI_OK
	jmp rid_sh
cg_b	lda #0
	sta GRAFP0
	ldy #RT_GTI_BAD
	jmp rid_sh
cg_s	ldy #RT_GTI_SKIP
	jmp rid_sh

	.elseif RIDTURN=T_POK
; POKEY, by part (the specific-diagnoses plan's Task D2), as stage A's
; check (chips.asm) works them out, again here with no RAM: the parts value
; in Y (mkromid.py's: 1 RANDOM, 2 timer 1, 4 timer 2, 8 timers 3+4), and
; the line by it, rtpok (romidsym.asm's RT_POK_V<v>: OK for none, a line
; naming the parts, NOT THERE for RANDOM, timer 2 and timers 3+4 all dead,
; P_POKEYOUT's rule 2, an XL/XE's bus that reads $FF: never "not there"
; and the timers both).
;   - P_POKEY0 (probe.asm: RANDOM $FF with SKCTL 0) fails: NOT THERE, and
;     nothing else asked (a varying bus passes the rest by chance: RANDOM
;     "changes", IRQST bit 0 reads 0 one time in two).
;   - P_TIMER (timers 3+4 run) fails: 8.
;   - RANDOM gives one value on 16 reads (the first kept in X): 1.
;   - Timer 1 (AUDF1 10 at 64 kHz: 308 cycles; STIMER, then IRQEN bit 0:
;     ruling R18) doesn't run out (IRQST bit 0, polled: interrupts stay
;     off) inside a wait the CPU counts, 256 turns of 13 cycles (3,328: 832
;     of POKEY's with the CPU at 4 times its speed, the MiSTer's turbo:
;     ruling R19), not across two frames: POKEY's line never rests on
;     ANTIC (p1's call P9; with no ANTIC the frames' wait was over at
;     once): 2.
;   - P_TIMER2 (timer 2 alone) fails: 4.
; The probes use A and X; Y keeps the parts.
	HOME
	P_POKEY0 cp_nt
	ldy #0
	P_TIMER cp_4
	jmp cp_r0
cp_4	ldy #8
cp_r0	ldx RANDOM
	lda #16
cp_r	cpx RANDOM
	bne cp_t
	sec
	sbc #1
	bne cp_r
	iny			; (Y 0 or 8: RANDOM stuck)
cp_t	lda #0
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	sta STIMER
	lda #1
	sta IRQEN
	ldx #0			; the counted wait
cp_w	nop
	nop
	nop
	nop
	dex
	bne cp_w
	lda IRQST
	and #1
	beq cp_2
	iny			; (bit 1 clear: timer 1 dead)
	iny
cp_2	P_TIMER2 cp_2b		; (IRQEN 0 first, and left 0)
	jmp cp_l
cp_2b	tya
	ora #4
	tay
cp_l	lda rtpok,y		; the line by the parts
	tay
	jmp rid_sh
cp_nt	ldy #RT_POK_NONE
	jmp rid_sh
rtpok	dta RT_POK_V00,RT_POK_V01,RT_POK_V02,RT_POK_V03
	dta RT_POK_V04,RT_POK_V05,RT_POK_V06,RT_POK_V07
	dta RT_POK_V08,RT_POK_V09,RT_POK_V10,RT_POK_V11
	dta RT_POK_V12,RT_POK_V13,RT_POK_V14,RT_POK_V15

	.elseif RIDTURN=T_PIA
; The PIA: probe.asm's P_PIAF, the round's own probe too (main.asm: the
; flow-first plan's Task 6): $D301 alone
; given $04 and $00, read back, $D303 and $D300 read for A1's and A0's
; signatures, writes that can't move an XL/XE's memory controller
; wherever a stuck select lands them. Its three ways out are the three
; lines: RT_PIA_OK; a select fault (A0's or A1's signature) RT_PIA_RS
; (BAD: REGISTER SELECT); any other wrong read RT_PIA_BAD (no PIA at all
; reads neither signature). What it wrote waits in X (DDRB: bank 2's
; result, on a good PIA) and goes back on every way out; which line comes
; carries the result. (S keeps bank 1's, DDRA bank 3's: untouched.)
; The PIA's turn is the round's last (call C4: the PIA last): on a fault,
; once its line has shown, its code plays (romid/pcode.asm, from turn.asm's
; rd_v: counted, on voice 1 and the speaker), and then, where P_PIAF fails,
; its phrase goes to NOPIABK (NP_PIA: "pia bad", then the next round).
	HOME
	P_PIAF rid_sh,rid_sh,rid_sh,RT_PIA_OK,RT_PIA_RS,RT_PIA_BAD

	.endif
