; chipchk: the dead test's quick chip probes again, in the cartridge's suite
; (D3's FX5; Mike's A 4: with a chip the dead test called bad a key still
; goes on to the suite, so the suite finds the chip again by running the
; probes, never by a remembered flag). In test 2's bank (system/main.asm's
; CHIPIN: ruling R58 moved it out of bank 0, the bank-budget study's BB1
; into that bank), which bank 0's stage 2 (tape1/stage2.asm) calls after the
; RAM test's last bank, before its summary. Stage A's checks (deadtest/chips.asm),
; with RAM and the stack:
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
;     times: so no fixed bound, the frames (the re-review's I2).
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
;     address as bank 0's (system/main.asm's CHIPIN), so the title bar's
;     lit pixels are there while this bank is in.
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
CKWRAP	= $89			; frames: times VCOUNT came back to 0
CKTRY	= $8A			; ANTIC's tries
CKRND	= $8B			; RANDOM's first read
CKCNT	= CKRND			; ANTIC's reads of 131 or 156 above the top (before
				; POKEY's check, which writes CKRND first)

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
ck_pc	CRUMB POKEY
	P_POKEY0 ck_pb		; POKEY: the probes, then RANDOM and timer 1
	P_TIMER ck_pb
	P_POKEY1 ck_pk, CKRND
ck_pb	lda CKBAD
	ora #8
	sta CKBAD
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
; (port A and port B there, not $3C): nothing written.
	CRUMB PIA
	jsr piachk
	bcc ck_x
	lda CKBAD
	ora #16
	sta CKBAD
	lda INOK		; (the sticks untrusted from now: INOK bit 2)
	and #$FB
	sta INOK
ck_x	lda CKBAD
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
; Then the sample (F4, ruling on the re-review's R1): each trusted group
; down now is read again every 256 scan lines, up to 123 times (2.0 s: the
; dead test hands over on a press, still down as this runs, 0.86 s on;
; a long one is let go within that; with no ANTIC 1.4 s, 0.72 s on: the
; lines counted in cycles too), and one still down then is held: its
; bit cleared (nothing waits on it or takes it: report.asm's inputs and
; waitrel), its names in bits 3-7 (bank 0's held shows them on the RAM
; test's screen), and the friendly warning plays: stuck.asm's three "pew"
; shots with the whole screen bright orange (signals.txt row 9), its step
; in MTMP (stuck.asm keeps it in S, with no RAM; here the stack is in use).
; Read: SKSTAT bit 2 (a key), CONSOL bits 0-2 (START, SELECT, OPTION),
; TRIG0 and TRIG1 (fire), PORTA (either stick, any direction). Uses A, X,
; Y, INB and MTMP (free at the boot: the looks left, then the warning's
; step).
inboot	ldy #0
	lda PIABAD
	bne ib_k
	ldy #4
ib_k	jsr inpok
	bcs ib_g
	iny
ib_g	P_GTIA ib_t
	iny
	iny
ib_t	sty INOK
	lda #$40
	sta IRQEN
	lda #123		; the looks left
	sta MTMP
ib_lp	ldx #0			; X: the groups down now (INOK's bits)
	stx INB			; INB: their names (INOK's bits 3-7)
	lda INOK
	lsr
	bcc ib_c
	lda SKSTAT
	and #4			; (0: a key down)
	bne ib_c
	inx
	lda #$80		; KEY
	sta INB
ib_c	lda #2
	bit INOK
	beq ib_s
	lda CONSOL
	eor #7
	and #7
	asl
	asl
	asl			; START, SELECT, OPTION: bits 3-5
	ora INB
	sta INB
	lda TRIG0
	and TRIG1
	lsr			; C clear: fire
	lda INB
	bcs ib_f
	ora #$40		; FIRE
	sta INB
ib_f	and #$78
	beq ib_s
	inx
	inx
ib_s	lda INOK
	and #4
	beq ib_e
	lda PORTA
	cmp #$FF
	beq ib_e
	inx
	inx
	inx
	inx
ib_e	txa
	beq ib_x		; none down
	ldx #0
ib_w	sta WSYNC		; a line: ANTIC holds the CPU to its end. With
	ldy #14			; no ANTIC nothing holds it (Task 17's review,
ib_d	dey			; I1: 123 x 256 bare stores took 0.16 s, and
	bne ib_d		; the go-on press, still down, was held), so a
	dex			; line is also these 80 cycles to the next
	bne ib_w		; store's write: 1.4 s in all at 1x. With ANTIC
	dec MTMP		; they end inside the line (105 for the CPU
	bne ib_lp		; from the release, refresh's 9 out; a page
				; crossing adds 14)
	eor #$FF		; still down: held
	and INOK
	ora INB
	sta INOK
	lda #16			; the warning: stuck.asm's shots, its step (scan
	sta MTMP		; lines) 16, 12, then 8
iw_sh	lda #SG_ORANGE
	sta COLBK
	lda #$AA		; (stuck.asm's SC_TONE: pure, volume 10)
	ldy #$10		; (SC_F0: the first pitch, 1.9 kHz)
iw_gp	sta AUDC1
iw_sw	sty AUDF1		; (in the gap too: silent)
	ldx MTMP
iw_w	sta WSYNC
	dex
	bne iw_w
	iny
	beq iw_nx		; Y round to 0: the shot and its gap done
	bpl iw_sw		; below $80: the beep
	lda #AUD_OFF		; $80-$FF: the gap, quiet, and near black
	sta COLBK
	bmi iw_gp
iw_nx	lda MTMP
	sec
	sbc #4
	sta MTMP
	cmp #4
	bne iw_sh
ib_x	rts

; ck_frames: X frames, each wait counted (probe.asm's FRAMESX: stage A's
; FRAMES' own). Uses A, X and Y.
ck_frames
	FRAMESX
	rts

	icl '../common/piachk.asm'
