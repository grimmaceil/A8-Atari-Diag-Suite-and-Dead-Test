; chipchk: the dead test's quick chip probes again, in the cartridge's suite
; (D3's FX5; Mike's A 4: with a chip the dead test called bad a key still
; goes on to the suite, so the suite finds the chip again by running the
; probes, never by a remembered flag). The cartridge's bank-0 RAM program
; only (tape1/stage2.asm, ROM): after the RAM test's last bank, before its
; summary. Stage A's checks (deadtest/chips.asm), with RAM and the stack:
;   ANTIC (2): VCOUNT over 12 x 256 reads tops out at 130 (NTSC) or 155
;     (PAL) and goes back down; up to three tries (one glitch isn't a bad
;     chip).
;   GTIA (4): player 0 (no P/M DMA: GRAFP0 written directly) across the
;     screen's text sets its playfield collision, which HITCLR clears, each
;     looked at two frames on. It needs the picture and ANTIC's frames:
;     with DISPOK 0 or ANTIC bad it is skipped, not BAD (stage A skips it
;     with ANTIC bad).
;   POKEY (8): the dead test's probes (deadtest/probe.asm: P_POKEY0, then
;     P_TIMER), then RANDOM gives more than one value in 16 reads, then
;     timer 1 runs out (IRQST bit 0, polled: interrupts stay off) across
;     two frames.
;   the PIA (16): piachk (piachk.asm: its reads first, then P_PIAX).
; Every probe and every wait is counted: the frames by ck_frames (bank 0
; has no vsync: as stage A's FRAMES), P_TIMER's under 9 ms. A = the parts
; found bad, R_ROMBAD's bits (0: all four answer). IRQEN and AUDCTL go back
; as the suite has them ($40, the keyboard latch for S, boot.asm; 0, the
; tones' 64 kHz clock): P_TIMER leaves IRQEN 0, timer 1's check 1. Uses A,
; X, Y and CK*: zero page the suite's library leaves alone (undercart.asm,
; before the RAM test, uses $8A-$8B too).
GRAFP0	= $D00D			; player 0, written directly (no P/M DMA)
HITCLR	= $D01E			; clears the collision registers
P0PF	= $D004			; player 0's playfield collisions
CKBAD	= $86			; the parts found bad so far
CKTOP	= $87			; VCOUNT's highest
CKPREV	= $88			; VCOUNT the read before
CKWRAP	= $89			; times VCOUNT went back down (frames)
CKTRY	= $8A			; ANTIC's tries
CKRND	= $8B			; RANDOM's first read

	icl '../deadtest/probe.asm'	; (macros: P_POKEY0, P_TIMER, P_PIAX)

chipchk	lda #0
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
	bne ck_vb
ck_vt	lda CKWRAP
	bne ck_g
ck_vb	lda CKTRY		; again, up to three times
	cmp #3
	bcc ck_try
	lda #2
	sta CKBAD

ck_g	lda DISPOK		; GTIA: the picture up (the RAM test's screen,
	beq ck_p		; stage 2's scr_on: its text under player 0)
	lda CKBAD		; and ANTIC good (its only bit so far)
	bne ck_p
	sta GRACTL		; (A 0)
	sta SIZEP0
	lda #100		; columns 13-14 (the title bar, row 0, inverse:
	sta HPOSP0		; lit there on every screen)
	sta HITCLR
	lda #$FF
	sta GRAFP0
	ldx #2
	jsr ck_frames
	lda P0PF
	beq ck_gb
	lda #0
	sta GRAFP0
	sta HITCLR
	ldx #2
	jsr ck_frames
	lda P0PF
	beq ck_gk
ck_gb	lda #4
	sta CKBAD
ck_gk	lda #0
	sta GRAFP0

ck_p	P_POKEY0 ck_pb		; POKEY: the probes, then RANDOM and timer 1
	P_TIMER ck_pb
	lda RANDOM
	sta CKRND
	ldx #16
ck_r	lda RANDOM
	cmp CKRND
	bne ck_t
	dex
	bne ck_r
	beq ck_pb
ck_t	lda #0
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	lda #1
	sta IRQEN
	sta STIMER
	ldx #2			; (a whole frame at least, as stage A)
	jsr ck_frames
	lda IRQST
	and #1
	beq ck_pk
ck_pb	lda CKBAD
	ora #8
	sta CKBAD
ck_pk	lda #$40		; IRQEN and AUDCTL as the suite has them
	sta IRQEN
	lda #0
	sta AUDCTL

; The PIA. piachk's precondition, port B's latch $FF: boot.asm's entry
; wrote it and lr_pass's BASIC-out write keeps it (bit 1 set), and
; xlram.asm's underos and xebanks put PORTB back as they read it (PBSAVE:
; with DDRB $FF, the latch).
	jsr piachk
	bcc ck_x
	lda CKBAD
	ora #16
	sta CKBAD
ck_x	lda CKBAD
	rts

; ck_frames: X frames (VCOUNT back to 0 X times), each wait counted as stage
; A's FRAMES (stagea.asm): VCOUNT read at once, then every second line
; (each value once), at most 256 tries of two line syncs a side (512 lines:
; a PAL frame is 312), then on. Uses A, X and Y.
ck_frames
ck_f	ldy #0			; (Z set: the first read at once)
	beq ck_f0
ck_f1	sta WSYNC		; to VCOUNT 0
	sta WSYNC
ck_f0	lda VCOUNT
	beq ck_f2
	dey
	bne ck_f1
	beq ck_fe		; (the frame's tries over)
ck_f2	sta WSYNC		; on past 0
	sta WSYNC
	lda VCOUNT
	bne ck_fe
	dey
	bne ck_f2
ck_fe	dex
	bne ck_f
	rts

	icl '../common/piachk.asm'
