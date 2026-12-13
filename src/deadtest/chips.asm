; The other chips, dead-test style: the end of stage A's RAM code
; (ramcode.asm includes this, so it runs from the good page, RB, with no
; stack and no zero page). Each check sets a bit in R_ROMBAD when the chip
; fails (bit 1 ANTIC, 2 GTIA, 3 POKEY, 4 PIA: the show bank's verdict and
; code). The PIA's bit is the round's own probe's (main.asm's round:
; probe.asm's P_PIAF, before anything is stored in the PIA; stage A is
; entered with Y 2 when it failed, and rstart sets bit 4 before the machine
; test: FX8, ruling R43; the flow-first plan's Task 6, call C4: no second
; probe here); then the OS chips (ramcode.asm), then
; ANTIC, GTIA and POKEY (chips), then row 12's line (ANTIC OK  GTIA OK
; POKEY OK  PIA OK, BAD where one failed), row 13's (the live input row:
; the show bank fills in its numbers while a fault waits) and row 14's
; (what the ANTIC and GTIA checks measured: VCOUNT's top, GTIA's PAL/NTSC
; flag, the tries), and row 15's, the detail row: POKEY's parts by name
; (R_POKPARTS; the specific-diagnoses plan's Task D2; blank with none).
; Each check paints the border with its part's crumb as
; it starts (the flow-first plan's Task 3: build/signals.asm's
; CRUMB_<PART>), so a machine that stops in one shows which; the show
; bank's probes paint POKEY's next, and its tune's status takes the border
; back.
; Stage A's alone (stagea.asm, the dead banks DEADBK+2 to +4: main.asm):
; the 8K standalone has no chips' check, only the RAM test and its screen
; (task MR's finding: V1's "the standalone keeps the old loop" was this
; file's dead STANDALONE blocks, never assembled, taken out by task MR).
	.ifdef STANDALONE
	.error "chips.asm is stage A's: the 8K standalone has no chips' check"
	.endif
R_VTOP	= RB+$424		; VCOUNT's highest
R_PREV	= RB+$425		; VCOUNT the read before
R_WRAP	= RB+$426		; frames: times VCOUNT came back to 0
R_T	= RB+$427		; RANDOM's first read (the detail row's: the timers)
R_POKPARTS = RB+$428		; POKEY's parts (the specific-diagnoses plan's Task
				; D2): bit 0 not there, 1 RANDOM, 2 timer 1, 3 timer
				; 2, 4 timers 3+4; 0 all good. R_ROMBAD bit 3 with
				; any (the show bank's words, the detail row)
R_VCNT	= RB+$429		; ANTIC: the reads of 131 or 156 above the top
				; (the specific-diagnoses plan's Task V1; ch_pia's
				; save until the flow-first plan's Task 6)
R_TRY	= RB+$42A		; ANTIC's tries (up to three: one glitch after a
				; quick power off and on isn't a bad chip)

; ANTIC: VCOUNT over about 3 frames: its top is 130 (NTSC, 262 lines) or 155
; (PAL, 312), and it wraps. Up to three tries. On the frame's last line,
; cycle 111 reads the count one past its end, 131 or 156, before it turns 0
; at 112 (the specific-diagnoses plan's Task V1: the Altirra Hardware
; Reference Manual's 4.10, "End-of-frame anomaly"; Altirra 4.40's
; antic.cpp, ReadByte; the fault core's antic.vhdl, :1038 and :771/:778),
; and this loop reads every 30 cycles or so with no line sync, so now and
; then one read lands there: a good chip, not a fault. So a read of 131 or
; 156 above the top so far isn't a top: it is counted (R_VCNT, from 0 at
; each new top: PAL's 131s are counted until its 132 comes). The real one
; is read once a frame at most, and the next read is the next frame's 0;
; so the count may be the try's frames (R_WRAP: a read of 0 after one that
; wasn't) and one more, for a try whose last read was it: whatever the
; try's length or DMA (2.6-2.7 frames here on NTSC, DMA off; the suite's
; chipchk's 3.3-3.7 with its screen up, and a loop that locks to the frame
; reads it in every one). A chip that reads it on more (a stuck data bit:
; NTSC's 129 or 130 read as 131; a frame that runs on) reads it on every
; read of two lines, 5 or more a frame: then the try fails, with that top
; on row 14. A wrap is a return to 0, not any read below the one
; before: NTSC's bit 1 stuck at 1 goes down a step every 4 values (3 reads
; 2, 7 reads 6), 107 times a try, but never reads 0. A stuck bit that
; hides the frame's own top fails as before: NTSC's 130 read as 131 tops
; at 129, PAL's 155 read as 154 or 153 tops there. A VCOUNT stuck at 131
; or 156 counts to 256 and then takes it as its top (no wrap: a fail, row
; 14 shows it). The top kept is the frame's either way, so GTIA's flag
; check compares 130 or 155 as before.
chips	lda #CRUMB_ANTIC
	sta COLBK
	lda #0
	sta R_TRY
ch_try	inc R_TRY
	lda #0
	sta R_VTOP
	sta R_WRAP
	sta R_VCNT
	lda VCOUNT
	sta R_PREV
	ldy #0
	ldx #0
ch_v	lda VCOUNT
	bne ch_v1
	cmp R_PREV
	bcs ch_v1
	inc R_WRAP		; 0 after a read that wasn't: the next frame
ch_v1	sta R_PREV
	cmp R_VTOP
	bcc ch_v3		; below the top so far, or
	beq ch_v3		; the top again
	cmp #131
	beq ch_v2
	cmp #156
	bne ch_vn
ch_v2	inc R_VCNT		; 131 or 156 above it: counted, not a top
	bne ch_v3		; (the 256th is a top: one stuck there shows)
ch_vn	sta R_VTOP		; a new top: counted from 0 again
	lda #0
	sta R_VCNT
ch_v3	inx
	bne ch_v
	iny
	cpy #12
	bne ch_v
	lda R_VTOP
	cmp #130
	beq ch_vc
	cmp #155
	bne ch_vb
ch_vc	ldx R_WRAP		; read once a frame at most: the one-cycle top,
	inx			; the frames and one more
	cpx R_VCNT
	bcs ch_vt
	inc R_VTOP		; more: a top of 131 (156), and the try fails
	bcc ch_vb		; (always)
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
; 155, NTSC 130: the frame's, never the one-cycle top, above), and player
; 0 over a text row sets its playfield collision, which HITCLR clears. Both
; need ANTIC: with ANTIC bad, GTIA isn't judged (row 12 shows -- for it).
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

; POKEY, by part (the specific-diagnoses plan's Task D2: Mike, "The faults
; are more specific so the diagnosis should be too"), each part's result a
; bit of R_POKPARTS, and any one R_ROMBAD bit 3:
;   - P_POKEY0 (probe.asm: with SKCTL 0 RANDOM reads $FF, 8 reads running;
;     SKCTL back to 3 either way) fails: not there (bit 0 alone; nothing
;     else is asked). A real 800's bus with POKEY out reads a varying byte,
;     which passes the older checks below by chance (RANDOM "changes", IRQST
;     bit 0 reads 0 one time in two: the final review's finding, sim.py
;     --nopokey --emptyread noise) and P_POKEY0 about 1 time in 2^64; so it
;     comes first, and the rest only after it.
;   - P_TIMER (timer 4's IRQ bit up, down and up again) fails: timers 3+4
;     (bit 4). A dead timer 4 is a fault (FX1, ruling R41: R39, which left
;     P_TIMER to the show bank, reversed): the show's own P_TIMER sends it to
;     the speaker, whose guard sets R_ROMBAD bit 3 too (spkbank.asm,
;     spk_loop); this keeps row 12 true for a timer 4 that fails here and
;     runs again by the show's probes. (deadtest.py --static: P_TIMER
;     straight after P_POKEY0.)
;   - RANDOM gives one value on 16 reads (SKCTL 3): RANDOM stuck (bit 1).
;   - Timer 1 (AUDF1 10 at 64 kHz, IRQEN bit 0 alone) doesn't run out
;     across two frames (IRQST bit 0, polled: interrupts stay off): bit 2.
;   - P_TIMER2 (timer 2 alone, P_TIMER's rule) fails: bit 3.
;   - RANDOM, timer 2 and timers 3+4 all dead is not there (bit 0 alone):
;     probe.asm's P_POKEYOUT, its rule 2, the round's own (an XL/XE's bus
;     reads $FF with POKEY out: P_POKEY0 passes, and nothing else answers),
;     so the round's "out" and the parts never both show (Review Focus 2).
; Every part is asked, so two parts of one chip are both named (the fault
; core's "RANDOM+T1 dead"). They are one fault: R_ROMBAD bit 3, which the
; over-voltage rule counts (framemac.asm's OVERVOLT). The probes keep
; nothing in POKEY and use A and X; their waits are counted (P_TIMER's and
; P_TIMER2's under 9 ms each). (The suite's chipchk runs probe.asm's
; P_POKEY1, RANDOM and timer 1 as one check.)
ch_pok	lda #CRUMB_POKEY
	sta COLBK
	lda #0
	sta R_POKPARTS
	P_POKEY0 ch_po
	P_TIMER ch_p4
	jmp ch_pr
ch_p4	lda #16			; timers 3+4 dead
	sta R_POKPARTS
ch_pr	lda RANDOM		; RANDOM: more than one value in 16 reads
	sta R_T
	ldx #16
ch_r	lda RANDOM
	cmp R_T
	bne ch_p1
	dex
	bne ch_r
	lda #2			; RANDOM stuck
	ora R_POKPARTS
	sta R_POKPARTS
ch_p1	lda #0			; timer 1
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	lda #1
	sta IRQEN
	sta STIMER
	FRAMES 2
	lda IRQST
	and #1
	beq ch_p2
	lda #4			; timer 1 dead
	ora R_POKPARTS
	sta R_POKPARTS
ch_p2	P_TIMER2 ch_pt
	jmp ch_pn
ch_pt	lda #8			; timer 2 dead
	ora R_POKPARTS
	sta R_POKPARTS
ch_pn	lda R_POKPARTS		; RANDOM, timer 2 and timers 3+4 all dead:
	and #$1A		; not there (P_POKEYOUT's rule 2)
	cmp #$1A
	bne ch_pb
ch_po	lda #1			; not there
	sta R_POKPARTS
ch_pb	lda R_POKPARTS
	beq ch_pk
	lda R_ROMBAD
	ora #8
	sta R_ROMBAD
ch_pk	lda #0
	sta IRQEN

; Rows 12, 13 and 14's lines (3, 4 and 5); the PIA's result is the
; round's probe's (rstart: bit 4 from the entry).
ch_rows	ldx #39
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

; Row 15's line (6), the detail row: POKEY's parts by name, as its turn's
; line names them (romtext.txt's RPOK: mkromid.py's pokey_text, to which
; deadtest.py's static_pokparts holds these pieces): blank with none; else
; POKEY      BAD: (s_pkh), then NOT THERE (s_pknt), or RANDOM (s_pkr) and
; the timers' piece by their bits (s_pkto: TIMER 4, TIMERS 1, 4 ...), ', '
; (s_pkc) between: PKPUT's pieces, from stagea.asm's pool. Y the column;
; the timers' bits in R_T (bit 0 timer 1, 1 timer 2, 2 timers 3+4).
; (deadtest.py's static_pokparts runs ch_pok to ch_rows, and ch_6 to ch_6x.)
ch_6	BLANKLINE 6
	lda R_POKPARTS
	beq ch_6x
	ldy #0
	PKPUT s_pkh
	lda R_POKPARTS
	lsr
	bcc ch_6r
	PKPUT s_pknt
	jmp ch_6x
ch_6r	lsr
	sta R_T
	bcc ch_6t
	PKPUT s_pkr
	lda R_T
	beq ch_6x
	PKPUT s_pkc
ch_6t	ldx R_T
	lda s_pkto,x
	tax
	PKPUTX
ch_6x	jmp sa_ret
