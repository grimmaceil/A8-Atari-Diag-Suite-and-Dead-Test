; chipchk: the dead test's quick chip probes again, in the cartridge's suite
; (D3's FX5; Mike's A 4: with a chip the dead test called bad a key still
; goes on to the suite, so the suite finds the chip again by running the
; probes, never by a remembered flag). In the chips' bank (cart/chipbank.asm,
; ruling R58), which bank 0's stage 2 (tape1/stage2.asm) calls after the RAM
; test's last bank, before its summary. Stage A's checks (deadtest/chips.asm),
; with RAM and the stack:
;   ANTIC (2): VCOUNT over 12 x 256 reads tops out at 130 (NTSC) or 155
;     (PAL) and goes back down; up to three tries (one glitch isn't a bad
;     chip). A top of 131 or 156 with the wrap is good too, and CKTOP is
;     the frame's then, 130 or 155 (the specific-diagnoses plan's Task V1:
;     stage A's note, deadtest/chips.asm): the frame's last line reads one
;     past its end on cycle 111, and this loop, with no line sync, lands a
;     read there now and then.
;   GTIA (4): a rule a random bus can't meet (ruling R56: a chip that isn't
;     there reads a varying byte on a real 800 and on the fault core's
;     400/800 and 130XE settings). Its PAL flag agrees with ANTIC's frame
;     (stage A's rule: PAL's bits 1-3 0 and VCOUNT's top 155, or 7 and 130);
;     then player 0 (no P/M DMA: GRAFP0 written directly) across the screen's
;     text sets its playfield collision: P0PF AND #$0F is PF2's bit alone, 4,
;     on 8 reads running (ANTIC mode 2 is hi-res, whose lit pixels GTIA
;     reports as PF2: Altirra's gtia.cpp, the fault core's gtia.vhdl); then,
;     player 0 off, HITCLR clears it: 0 on 8 reads running. Each looked at
;     two frames on. A random byte meets the PAL flag 1 time in 8 and each
;     read 1 in 16: about 1 time in 2^67 in all (the one read each way it
;     replaces, 1 in 256: R56). It needs the picture and ANTIC's frames: with
;     DISPOK 0 or ANTIC bad it is skipped, not BAD (stage A skips it with
;     ANTIC bad). The screen's font is this bank's own copy at the same
;     address as bank 0's (chipbank.asm), so the title bar's lit pixels are
;     there while this bank is in.
;   POKEY (8): the dead test's probes (deadtest/probe.asm: P_POKEY0, then
;     P_TIMER), then P_POKEY1: RANDOM gives more than one value in 16 reads,
;     then timer 1 runs out (IRQST bit 0, polled: interrupts stay off) across
;     two frames.
;   the PIA (16): piachk (piachk.asm: its reads first, then P_PIAF).
; Every probe and every wait is counted: the frames by ck_frames (probe.asm's
; FRAMESX, stage A's own wait), P_TIMER's under 9 ms, each read loop by X. A
; = the parts found bad, R_ROMBAD's bits (0: all four answer). IRQEN and
; AUDCTL go back as the suite has them ($40, the keyboard latch for S,
; boot.asm; 0, the tones' 64 kHz clock): P_TIMER leaves IRQEN 0, P_POKEY1 1.
; Uses A, X, Y and CK*: zero page the suite's library leaves alone
; (undercart.asm, before the RAM test, uses $8A-$8B too). Each probe paints
; the border with its part's crumb as it starts (defs.asm's CRUMB: the
; flow-first plan's Task 3), so a machine that stops in one shows which;
; the RAM summary's status takes the border back.
GRAFP0	= $D00D			; player 0, written directly (no P/M DMA)
HITCLR	= $D01E			; clears the collision registers
P0PF	= $D004			; player 0's playfield collisions
PF2BIT	= 4			; P0PF's bit for playfield 2 (hi-res text's pixels)
CKBAD	= $86			; the parts found bad so far
CKTOP	= $87			; VCOUNT's highest
CKPREV	= $88			; VCOUNT the read before
CKWRAP	= $89			; times VCOUNT went back down (frames)
CKTRY	= $8A			; ANTIC's tries
CKRND	= $8B			; RANDOM's first read

	icl '../deadtest/probe.asm'	; (macros: P_POKEY0, P_TIMER, P_POKEY1,
					; FRAMESX, P_PIAF)

chipchk	CRUMB ANTIC
	lda #0
	sta CKBAD
	sta CKTRY
ck_try	inc CKTRY		; ANTIC: VCOUNT's top and its wraps
	lda #0
	sta CKTOP
	sta CKWRAP
	lda VCOUNT
	sta CKPREV
	ldy #12			; (12 x 256 reads: about two frames)
	ldx #0
ck_v	lda VCOUNT
	cmp CKTOP
	bcc ck_v1
	sta CKTOP
ck_v1	cmp CKPREV
	bcs ck_v2
	inc CKWRAP
ck_v2	sta CKPREV
	dex
	bne ck_v
	dey
	bne ck_v
	lda CKTOP
	cmp #130
	beq ck_vt
	cmp #155
	beq ck_vt
	cmp #131		; (the one-cycle tops: above)
	beq ck_v0
	cmp #156
	bne ck_vb
ck_v0	lda CKWRAP		; with the wrap a good top: the frame's from
	beq ck_vb		; here on (130 or 155), for GTIA's flag
	dec CKTOP
ck_vt	lda CKWRAP
	bne ck_g
ck_vb	lda CKTRY		; again, up to three times
	cmp #3
	bcc ck_try
	lda #2
	sta CKBAD

ck_g	CRUMB GTIA
	lda DISPOK		; GTIA: the picture up (the RAM test's screen,
	beq ck_p		; stage 2's scr_on: its text under player 0)
	lda CKBAD		; and ANTIC good (its only bit so far)
	bne ck_p
	lda PAL			; its PAL flag agrees with ANTIC's frame
	and #$0E		; (CKTOP: the try that passed)
	beq ck_gp		; (0: PAL)
	cmp #$0E		; (7: NTSC; any other: neither)
	bne ck_gb
	lda CKTOP
	cmp #130
	beq ck_gc
	bne ck_gb
ck_gp	lda CKTOP
	cmp #155
	bne ck_gb
ck_gc	lda #0
	sta GRACTL
	sta SIZEP0
	lda #100		; columns 13-14 (the title bar, row 0, inverse:
	sta HPOSP0		; lit there on every screen)
	sta HITCLR
	lda #$FF
	sta GRAFP0
	ldx #2
	jsr ck_frames
	ldx #8			; PF2 alone, 8 reads running
ck_g1	lda P0PF
	and #$0F
	cmp #PF2BIT
	bne ck_gb
	dex
	bne ck_g1
	stx GRAFP0		; (X 0) player 0 off, the collisions cleared
	stx HITCLR
	ldx #2
	jsr ck_frames
	ldx #8			; none, 8 reads running
ck_g2	lda P0PF
	and #$0F
	bne ck_gb
	dex
	bne ck_g2
	beq ck_gk
ck_gb	lda #4
	sta CKBAD
ck_gk	lda #0
	sta GRAFP0

ck_p	CRUMB POKEY
	P_POKEY0 ck_pb		; POKEY: the probes, then RANDOM and timer 1
	P_TIMER ck_pb
	P_POKEY1 ck_pk, CKRND
ck_pb	lda CKBAD
	ora #8
	sta CKBAD
ck_pk	lda #$40		; IRQEN and AUDCTL as the suite has them
	sta IRQEN
	lda #0
	sta AUDCTL

; The PIA: piachk (its reads first, then P_PIAF: no write it makes can
; switch an XL/XE's memory controller or enable an interrupt, wherever a
; select fault lands it; the flow-first plan's Task 7). A select line that
; let go after the boot's probe, with PBCTL's $3C in force (A1 at 0: a
; write meant for PBCTL lands in port B's latch), meets its reads first
; (port A and port B there, not $3C): nothing written.
	CRUMB PIA
	jsr piachk
	bcc ck_x
	lda CKBAD
	ora #16
	sta CKBAD
ck_x	lda CKBAD
	rts

; ck_frames: X frames, each wait counted (probe.asm's FRAMESX: stage A's
; FRAMES' own). Uses A, X and Y.
ck_frames
	FRAMESX
	rts

	icl '../common/piachk.asm'
