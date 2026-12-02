; The other chips, dead-test style: the end of stage A's RAM code
; (ramcode.asm includes this, so it runs from the good page, RB, with no
; stack and no zero page). Each check sets a bit in R_ROMBAD when the chip
; fails (bit 1 ANTIC, 2 GTIA, 3 POKEY, 4 PIA: the show bank's verdict and
; code). The PIA's, ch_pia, runs first, before the machine test (rstart
; CALLs it: FX8, ruling R43); then the OS chips (ramcode.asm), then
; ANTIC, GTIA and POKEY (chips), then row 12's line (ANTIC OK  GTIA OK
; POKEY OK  PIA OK, BAD where one failed), row 13's (the live input row:
; the show bank fills in its numbers while a fault waits) and row 14's
; (what the ANTIC and GTIA checks measured: VCOUNT's top, GTIA's PAL/NTSC
; flag, the tries). Each check paints the border with its part's crumb as
; it starts (the flow-first plan's Task 3: build/signals.asm's
; CRUMB_<PART>), so a machine that stops in one shows which; the show
; bank's probes paint POKEY's next, and its tune's status takes the border
; back.
R_VTOP	= RB+$424		; VCOUNT's highest
R_PREV	= RB+$425		; VCOUNT the read before
R_WRAP	= RB+$426		; times VCOUNT went back down (frames)
R_T	= RB+$427		; RANDOM's first read
R_SV1	= RB+$428		; DDRA (bank 3's result) while the PIA is checked
R_SV2	= RB+$429		; DDRB (bank 2's; bank 1's is in S: framemac.asm)
R_TRY	= RB+$42A		; ANTIC's tries (up to three: one glitch after a
				; quick power off and on isn't a bad chip)

; ch_pia: the PIA, as the ROM phase's turn checks it (romid/chips.asm,
; which tells a select fault apart; row 12 has room for BAD only): DDRA
; and DDRB given $55 and $AA at once, read back, then swapped (with A0 not
; reaching the PIA, its RS1, they are one register); after DDRA's $55
; PACTL AND #$2C reads $28, bits 2, 3 and 5 as stage B left them (nothing
; has written them since: this runs first), and PBCTL after DDRB's (with
; A1 not reaching it, its RS0, the control register is the direction
; register). Their results kept here meanwhile. Bit 4 of R_ROMBAD when it
; fails; CALLed (rstart), back through R_RET.
ch_pia	lda #CRUMB_PIA
	sta COLBK
	lda DDRA
	sta R_SV1
	lda DDRB
	sta R_SV2
	lda #$55
	sta DDRA
	lda PACTL
	and #$2C
	cmp #$28
	bne ch_ib
	lda #$AA
	sta DDRB
	cmp DDRB
	bne ch_ib
	lda #$55
	cmp DDRA
	bne ch_ib
	sta DDRB
	lda PBCTL
	and #$2C
	cmp #$28
	bne ch_ib
	lda #$AA
	sta DDRA
	cmp DDRA
	bne ch_ib
	lda #$55
	cmp DDRB
	beq ch_ik
ch_ib	lda R_ROMBAD
	ora #16
	sta R_ROMBAD
ch_ik	lda R_SV1
	sta DDRA
	lda R_SV2
	sta DDRB
	jmp (R_RET)

; ANTIC: VCOUNT over about 3 frames: its top is 130 (NTSC, 262 lines) or 155
; (PAL, 312), and it wraps. Up to three tries.
chips	lda #CRUMB_ANTIC
	sta COLBK
	lda #0
	sta R_TRY
ch_try	inc R_TRY
	lda #0
	sta R_VTOP
	sta R_WRAP
	lda VCOUNT
	sta R_PREV
	ldy #0
	ldx #0
ch_v	lda VCOUNT
	cmp R_VTOP
	bcc ch_v1
	sta R_VTOP
ch_v1	cmp R_PREV
	bcs ch_v2
	inc R_WRAP
ch_v2	sta R_PREV
	inx
	bne ch_v
	iny
	cpy #12
	bne ch_v
	lda R_VTOP
	cmp #130
	beq ch_vt
	cmp #155
	bne ch_vb
ch_vt	lda R_WRAP
	bne ch_g
ch_vb	lda R_TRY		; again, up to three times
	cmp #3
	bcs ch_vx
	jmp ch_try
ch_vx	lda R_ROMBAD
	ora #2
	sta R_ROMBAD

; GTIA: its PAL flag agrees with the frame ANTIC makes (PAL: VCOUNT's top
; 155, NTSC 130), and player 0 over a text row sets its playfield
; collision, which HITCLR clears. Both need ANTIC: with ANTIC bad, GTIA
; isn't judged (row 12 shows -- for it).
ch_g	lda #CRUMB_GTIA
	sta COLBK
	lda R_ROMBAD
	and #2
	beq ch_g1
	jmp ch_gk
ch_g1	lda PAL
	and #$0E
	beq ch_gp
	cmp #$0E
	bne ch_gx
	lda R_VTOP
	cmp #130
	beq ch_gc
ch_gx	jmp ch_gb
ch_gp	lda R_VTOP
	cmp #155
	bne ch_gx
ch_gc	lda #$70		; a screen: OS row 9's line, from RAM
	sta R_FRAG+$20
	sta R_FRAG+$21
	sta R_FRAG+$22
	lda #$42
	sta R_FRAG+$23
	lda #<R_LINES
	sta R_FRAG+$24
	lda #>R_LINES
	sta R_FRAG+$25
	lda #$41
	sta R_FRAG+$26
	lda #<[R_FRAG+$20]
	sta R_FRAG+$27
	sta DLISTL
	lda #>[R_FRAG+$20]
	sta R_FRAG+$28
	sta DLISTH
	lda #>FONTAT
	sta CHBASE
	lda #0
	sta GRACTL
	sta SIZEP0
	lda #100		; across the row's middle
	sta HPOSP0
	lda #$22
	sta DMACTL
	sta HITCLR
	lda #$FF
	sta GRAFP0
	FRAMES 2
	lda P0PF
	beq ch_gb
	lda #0
	sta GRAFP0
	sta HITCLR
	FRAMES 2
	lda P0PF
	beq ch_gk
ch_gb	lda R_ROMBAD
	ora #4
	sta R_ROMBAD
ch_gk	lda #0
	sta GRAFP0
	sta DMACTL

; POKEY: first the show bank's own probes, P_POKEY0 (probe.asm: with SKCTL
; 0 RANDOM reads $FF, 8 reads running; SKCTL back to 3 either way) and
; P_TIMER (timer 4's IRQ bit up, down and up again), then RANDOM gives more
; than one value in 16 reads, and timer 1 runs out (IRQST bit 0, polled:
; interrupts stay off). A dead timer 4 is a fault (FX1, ruling R41: R39,
; which left P_TIMER to the show bank, reversed): the show's own P_TIMER
; sends it to the speaker, whose guard sets this bit too (show.asm,
; spk_loop); this one keeps row 12 true for a timer 4 that fails here and
; runs again by the show's probes.
; The probe is here because the two older checks alone can be passed by
; chance: with POKEY out, a real 800's bus reads a varying byte, so RANDOM
; "changes", and IRQST bit 0 reads 0 one time in two. That gave a dead
; POKEY a green border and the charge on half the power-ons (the final
; review's finding, sim.py --nopokey --emptyread noise with the RAM good).
; A varying bus gives the probe's 8 x $FF about 1 time in 2^64. The probes
; keep nothing in POKEY and use A and X; their waits are counted (P_TIMER's
; under 9 ms). The two older checks are probe.asm's P_POKEY1 (on to ch_pk
; when both answer; RANDOM's first read in R_T), which the suite's chipchk
; runs too.
	lda #CRUMB_POKEY
	sta COLBK
	P_POKEY0 ch_pb
	P_TIMER ch_pb
	P_POKEY1 ch_pk, R_T
ch_pb	lda R_ROMBAD
	ora #8
	sta R_ROMBAD
ch_pk	lda #0
	sta IRQEN

; Rows 12, 13 and 14's lines (3, 4 and 5); the PIA's result is ch_pia's,
; from the start.
	ldx #39
ch_l	lda s_chips,x
	sta R_LINES+120,x
	lda s_live,x
	sta R_LINES+160,x
	lda s_vc,x
	sta R_LINES+200,x
	dex
	bpl ch_l
	lda R_VTOP		; VCOUNT's top, in decimal
	ldx #$10
ch_d1	cmp #100
	bcc ch_d2
	sbc #100
	inx
	bne ch_d1
ch_d2	stx R_LINES+200+11
	ldx #$10
ch_d3	cmp #10
	bcc ch_d4
	sbc #10
	inx
	bne ch_d3
ch_d4	stx R_LINES+200+12
	ora #$10
	sta R_LINES+200+13
	lda R_TRY		; the tries
	ora #$10
	sta R_LINES+200+38
	lda PAL			; GTIA's flag: NTSC, PAL or ?
	and #$0E
	beq ch_fp
	cmp #$0E
	beq ch_fx
	lda #$1F		; ('?')
	sta R_LINES+200+26
	lda #0
	sta R_LINES+200+27
	sta R_LINES+200+28
	sta R_LINES+200+29
	jmp ch_fx
ch_fp	ldx #3
ch_fq	lda s_pal,x
	sta R_LINES+200+26,x
	dex
	bpl ch_fq
ch_fx
	lda R_ROMBAD
	and #2
	beq ch_l1
	BADAT 6
ch_l1	lda R_ROMBAD
	and #4
	beq ch_l1n
	BADAT 15
ch_l1n	lda R_ROMBAD		; ANTIC bad: GTIA not judged
	and #2
	beq ch_l2
	lda #$0D		; ('--')
	sta R_LINES+120+15
	sta R_LINES+120+16
ch_l2	lda R_ROMBAD
	and #8
	beq ch_l3
	BADAT 25
ch_l3	lda R_ROMBAD
	and #16
	beq ch_l4
	BADAT 33
ch_l4	FRAG 3
	FRAG 4
	FRAG 5
	jmp sa_ret
