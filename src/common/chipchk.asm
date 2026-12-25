; chipchk: the dead test's quick chip probes again, in the cartridge's suite
; (D3's FX5; Mike's A 4: with a chip the dead test called bad a key still
; goes on to the suite, so the suite finds the chip again by running the
; probes, never by a remembered flag). In test 2's bank (system/main.asm's
; CHIPIN: ruling R58 moved it out of bank 0, the bank-budget study's BB1
; into that bank), which bank 0's stage 2 (tape1/stage2.asm) calls after the
; RAM test's last bank, or once it is skipped or the long test comes back,
; before the summary or the menu. It has one say in the board's results
; (vars.asm's DTRES, the dead test's): a chip that is OK there and fails here
; is BAD, by the part that failed; any other result stays (ck_bad).
; Stage A's checks (deadtest/chips.asm), with RAM and the stack:
;   ANTIC (2): VCOUNT over 12 x 256 reads tops out at 130 (NTSC) or 155
;     (PAL) and goes back down; up to three tries (one glitch isn't a bad
;     chip). The frame's last line reads one past its end on cycle 111
;     (131, 156), and this loop, with no line sync, lands a read there now
;     and then: stage A's rule (deadtest/chips.asm, the specific-diagnoses
;     plan's Task V1): a read of 131 or 156 above the top is counted, not a
;     top (CKCNT, from 0 at each new top), and the try fails when it came
;     more times than its frames and one (CKWRAP: a read of 0 after one
;     that wasn't), as a stuck data bit or a frame that runs on reads it on
;     every read of two lines. With the RAM test's screen up (its 24 rows'
;     DMA) a try is 3.3-3.7 frames on NTSC, 2.7-2.9 on PAL (2.4-2.5 on NTSC
;     with DMA off); the loop before the fix round's (~24 cycles a read)
;     made it 3.9-4.0, locked to the frame and read the blip in each one, 4
;     times: so no fixed bound, the frames (the re-review's I2). Bad with a
;     top of 160 or more, VCOUNT is the empty bus (ANTIC not there): DISPOK
;     0 too (the three-ways plan's Task 2c).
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
;     address as bank 0's (system/main.asm's CHIPIN), so the key row's
;     lit pixels are there while this bank is in.
;   POKEY (8): the dead test's probes (deadtest/probe.asm: P_POKEY0, then
;     P_TIMER), then P_POKEY1: RANDOM gives more than one value in 16 reads,
;     then timer 1 runs out (IRQST bit 0, polled: interrupts stay off) across
;     two frames.
;   the PIA (16): piachk (piachk.asm: its reads first, then P_PIAF).
; Every probe and every wait is counted: the frames by ck_frames (probe.asm's
; FRAMESX, stage A's own wait), P_TIMER's under 9 ms, each read loop by X. IRQEN and
; AUDCTL go back as the suite has them ($40, the keyboard latch for S,
; boot.asm; 0, the tones' 64 kHz clock): P_TIMER leaves IRQEN 0, P_POKEY1 1.
; Uses A, X, Y and CK*: zero page the suite's library leaves alone
; (undercart.asm, before the RAM test, uses $8A-$8B too).
GRAFP0	= $D00D			; player 0, written directly (no P/M DMA)
HITCLR	= $D01E			; clears the collision registers
P0PF	= $D004			; player 0's playfield collisions
PF2BIT	= 4			; P0PF's bit for playfield 2 (hi-res text's pixels)
CKTOP	= $87			; VCOUNT's highest
CKPREV	= $88			; VCOUNT the read before
CKWRAP	= $89			; frames: times VCOUNT came back to 0
CKTRY	= $8A			; ANTIC's tries
CKRND	= $8B			; RANDOM's first read
CKCNT	= CKRND			; ANTIC's reads of 131 or 156 above the top (before
				; POKEY's check, which writes CKRND first)

	icl '../deadtest/probe.asm'	; (macros: P_POKEY0, P_TIMER, P_POKEY1,
					; FRAMESX, P_PIAF)

chipchk	lda #0
	sta CKTRY
ck_try	inc CKTRY		; ANTIC: VCOUNT's top and its wraps
	lda #0
	sta CKTOP
	sta CKWRAP
	sta CKCNT
	lda VCOUNT
	sta CKPREV
	ldy #12			; (12 x 256 reads: 3.3-3.7 frames, the screen up)
	ldx #0
ck_v	lda VCOUNT
	bne ck_v1
	cmp CKPREV
	bcs ck_v1
	inc CKWRAP		; 0 after a read that wasn't: the next frame
ck_v1	sta CKPREV
	cmp CKTOP
	bcc ck_v3		; below the top so far, or
	beq ck_v3		; the top again
	cmp #131
	beq ck_v2
	cmp #156
	bne ck_vn
ck_v2	inc CKCNT		; 131 or 156 above it: counted, not a top
	bne ck_v3		; (the 256th is a top)
ck_vn	sta CKTOP		; a new top: counted from 0 again
	lda #0
	sta CKCNT
ck_v3	dex
	bne ck_v
	dey
	bne ck_v
	lda CKTOP
	cmp #130
	beq ck_vc
	cmp #155
	bne ck_vb
ck_vc	ldx CKWRAP		; read once a frame at most: the one-cycle top,
	inx			; the frames and one more
	cpx CKCNT
	bcc ck_vb
ck_vt	lda CKWRAP
	bne ck_g
ck_vb	lda CKTRY		; again, up to three times
	cmp #3
	bcc ck_try
	ldx #DT_ANTIC-DTRES
	ldy #DR_ANTIC_VCOUNT
	jsr ck_bad
	lda CKTOP		; a top no frame has (PAL's 155, 156 at its blip,
	cmp #160		; 159 with bits 0-4 stuck high): no ANTIC, the
	bcc ck_g		; empty bus (a 400/800's or 130XE's random byte,
	lda #0			; which dprereq's sweep took for one: the
	sta DISPOK		; three-ways plan's Task 2c): no picture, so no
				; menu, the tests in order, test 7 NOT TESTED

ck_g	lda DISPOK		; GTIA: the picture up (the RAM test's screen,
	beq ck_p		; stage 2's scr_on: its text under player 0)
	lda DT_ANTIC		; and ANTIC good
	cmp #DR_BAD
	bcs ck_p
	ldy #DR_GTIA_PAL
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
	lda #100		; columns 13-14 (the RAM test's page: row 22's
	sta HPOSP0		; S/SELECT/<=SKIP is lit there)
	sta HITCLR
	lda #$FF
	sta GRAFP0
	ldx #2
	jsr ck_frames
	ldx #8			; PF2 alone, 8 reads running
ck_g1	lda P0PF
	and #$0F
	cmp #PF2BIT
	bne ck_gx
	dex
	bne ck_g1
	stx GRAFP0		; (X 0) player 0 off, the collisions cleared
	stx HITCLR
	ldx #2
	jsr ck_frames
	ldx #8			; none, 8 reads running
ck_g2	lda P0PF
	and #$0F
	bne ck_gx
	dex
	bne ck_g2
	beq ck_gk
ck_gx	ldy #DR_GTIA_COLL
ck_gb	ldx #DT_GTIA-DTRES
	jsr ck_bad
ck_gk	lda #0
	sta GRAFP0

; The console keys and fire (INOK bit 1, the flow-first plan's Task 17): by
; GTIA's console port (P_GTIA, as inboot asks it at the boot), not by the
; collisions above: a GTIA whose collisions fail (BAD here) may still have
; its port, and a picture or ANTIC this check can't use doesn't keep the
; port from being asked. Failing: untrusted from now (CONSOL left 0).
ck_p	P_GTIA ck_gn
	bne ck_pc		; (passed: Z clear)
ck_gn	lda INOK
	and #$FD
	sta INOK
	lda DISPOK		; no picture: the collisions above weren't asked
	bne ck_pc		; (GTIA's port not answering at the boot makes it
	ldx #DT_GTIA-DTRES	; so: dprereq, the three-ways plan's ruling T2c-1),
	ldy #DR_GTIA_GONE	; so its port's failure is GTIA's verdict
	jsr ck_bad
ck_pc	ldy #DR_POKEY_GONE	; POKEY: the probes, then RANDOM and timer 1
	P_POKEY0 ck_pb
	ldy #DR_POKEY_P08
	P_TIMER ck_pb
	P_POKEY1 ck_pk, CKRND
	bne ck_p1		; (Z: RANDOM's 16 reads the same)
	ldy #DR_POKEY_P01
	bne ck_pb
ck_p1	ldy #DR_POKEY_P02
ck_pb	ldx #DT_POKEY-DTRES
	jsr ck_bad
ck_pk	jsr inpok		; the keyboard by C5's rule (INOK bit 0: a dead
	bcc ck_pq		; timer 4 keeps it; the flow-first plan's Task 17)
	lda INOK
	and #$FE
	sta INOK
ck_pq	lda #$40		; IRQEN and AUDCTL as the suite has them
	sta IRQEN
	lda #0
	sta AUDCTL

; The PIA: piachk (its reads first, then P_PIAF: no write it makes can
; switch an XL/XE's memory controller or enable an interrupt, wherever a
; select fault lands it; the flow-first plan's Task 7). A select line that
; let go after the boot's probe, with PBCTL's $3C in force (A1 at 0: a
; write meant for PBCTL lands in port B's latch), meets its reads first
; (port A and port B there, not $3C): nothing written. Bad here or at bank
; 0's boot (PIABAD: once is enough), it is both, PIABAD and DTRES's row: what
; no test may use, the menu names.
	lda PIABAD
	bne ck_pi
	jsr piachk
	bcc ck_x
	inc PIABAD
ck_pi	ldx #DT_PIA-DTRES
	ldy #DR_PIA_REGS
	jsr ck_bad
	lda INOK		; (the sticks untrusted from now: INOK bit 2)
	and #$FB
	sta INOK
ck_x	rts

; ck_bad: row X of DTRES is Y, if it was OK.
ck_bad	lda DTRES,x
	cmp #DR_NONE
	bcs ck_x
	tya
	sta DTRES,x
	rts

; inpok: C clear if the keyboard may be read (C5: POKEY's IRQST reads its
; idle bits, P_POKEYQ, IRQEN 0 first, and timer 2 runs out, P_TIMER2; the
; dead test's rule, its Task 13). IRQEN and AUDCTL left 0. Uses A and X.
inpok	P_POKEYQ ip_f
	P_TIMER2 ip_f
	clc
	rts
ip_f	sec
	rts

; inboot: the suite's input groups (INOK, vars.asm; the flow-first plan's
; Task 17), from bank 0's boot (boot.asm, by its stub in low RAM: interrupts
; off, ANTIC off, low RAM tested, the PIA's probe just run). Each group is
; trusted only once its chip answers: the keyboard (bit 0) by inpok, the
; console keys and fire (bit 1) by GTIA's console port (probe.asm's P_GTIA:
; Task 13's), the sticks (bit 2) by the PIA's probe (PIABAD 0). IRQEN $40
; again (the keyboard latch for S: the probes leave it 0).
; The dead test's hand-off (the three-ways plan's Task 2b; INSTAT, vars.asm:
; its s2_hd's status of this round, carried over the boot's clear): a group
; is trusted only if the dead test trusted it and its probe passes now (Y,
; INSTAT's bits 0-3: the sticks' two, 2 and 3, by the one PIA), so the
; suite never reads one the dead test found bad or held; a group it found
; held keeps its held bit (4-7) while its chip answers, and is looked at
; with the trusted ones (INOK, insamp's in); let go since or not it is told:
; the warning (insamp), its name on the RAM test's row 21 (tape1's held,
; from INSTAT: ruling T2b-2).
; Then the sample and the friendly warning (insamp.asm, a tape's and a
; disk's inset's too: the flow-first plan's Task 19). Uses A, X, Y, INB
; and MTMP.
inboot	ldy #0
	lda PIABAD
	bne ib_k
	ldy #$0C
ib_k	jsr inpok
	bcs ib_g
	iny
ib_g	P_GTIA ib_t
	iny
	iny
ib_t	sty INB			; the groups whose chips answer now,
	tya
	asl
	asl
	asl
	asl
	ora INB			; as trusted and as held,
	and INSTAT		; of the dead test's
	sta INSTAT
	lsr
	lsr
	lsr
	lsr
	ora INSTAT
	and #$0F
	sta INOK		; (to look at: trusted or held)
	lda #$40
	sta IRQEN
	icl '../common/insamp.asm'	; (the sample and the warning)

; ck_frames: X frames, each wait counted (probe.asm's FRAMESX: stage A's
; FRAMES' own). Uses A, X and Y.
ck_frames
	FRAMESX
	rts

	icl '../common/piachk.asm'
