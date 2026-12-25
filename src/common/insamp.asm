; insamp: the inputs held as the program starts (F4, ruling on the
; re-review's R1): the cartridge's inboot (chipchk.asm) and a tape's or
; disk's inset (inset.asm) include it after their probes (the flow-first
; plan's Tasks 17, 19). In: INSTAT (vars.asm; the three-ways plan's Task
; 2b), bits 0-3 the groups the probes trust (the keyboard, the console
; keys, stick 1, stick 2: each port by itself), bits 4-7 those held
; before (the cartridge's: the dead test's); INOK's bits 0-3 the groups to
; look at (the trusted ones, and those the dead test found held, whose chip
; still answers: their names if still down, never trusted again), its bits
; 4-7 0. Out: INSTAT less the groups held, their held bits set; INOK from
; it, bit 0 the keyboard, 1 the console keys, 2 either stick, and the names
; of the keys seen down in bits 3-7 (the RAM test's row 21: tape1's held,
; which names a group held before and let go since from INSTAT).
; First the wait (ruling T2b-3, 2026-12-19): until every input looked at is
; up, at most 123 looks 256 scan lines apart (2.0 s; with no ANTIC, where
; WSYNC holds nothing, each line is also 80 counted cycles: 1.4 s; no frame
; clock is asked): the dead test hands over on a press, still down as this
; runs, 0.86 s on (0.72 s with no ANTIC), and a finger still on it is off by
; then; a good machine waits for nothing. Then the sample (ruling T2b-1):
; 32 looks, 64 scan lines apart (0.13 s; no ANTIC: 0.09 s), always, and a
; group with an input down at ANY of them is held: a stuck input is down
; after the wait, and a contact that makes and breaks (a worn stick; Mike:
; "joy 1 could be worn out") ends the wait at a look where it is open and
; is down again in the sample. A held group's bit is cleared (nothing waits
; on it or takes it: report.asm's rdfn and waitrel), and with one held, now
; or by the dead test's finding (ruling T2b-2: every group INSTAT drops is
; told), or fire held (no group's since ruling FR-2, 2026-12-21: named in
; INOK's bit 6, never a console key dropped for it), the friendly warning
; plays: three "pew" shots, the border as it is
; (signals.txt row 9; the dead test's pw_go is the same sound), its
; step in MTMP. Read: SKSTAT bit 2
; (a key), CONSOL bits 0-2 (START, SELECT, OPTION), TRIG0 and TRIG1 (fire),
; PORTA (bits 0-3 stick 1, 4-7 stick 2, any direction).
; Uses A, X, Y, INB and MTMP (free at the boot: the looks left, then the
; warning's step). Ends with rts. DISK (the boot disk's RAM pieces and its
; long test): then the loader's retry masks from INSTAT (the three-ways
; plan's Task 7).
	lda #123		; the wait (ruling T2b-3): every input up, or 123
	sta MTMP		; looks 256 lines apart (2.0 s; no ANTIC: 1.4 s)
ib_wt	jsr ib_look
	txa
	beq ib_go
	ldx #0
	jsr ib_ln
	dec MTMP
	bne ib_wt
ib_go	lda #32			; the sample (ruling T2b-1): 32 looks, 64 lines
	sta MTMP		; apart
	lda #0
	sta INB			; INB: the names seen down (INOK's bits 3-7)
ib_lp	jsr ib_look
	txa			; down at this look: kept in INOK's bits 4-7
	asl
	asl
	asl
	asl
	ora INOK
	sta INOK
	ldx #64
	jsr ib_ln
	dec MTMP
	bne ib_lp
ib_h	lda INOK		; the groups seen down: their held bits (4-7)
	and #$F0		; set,
	ora INSTAT
	sta INSTAT
	lda INOK
	lsr
	lsr
	lsr
	lsr
	eor #$FF		; their trust gone (bits 0-3)
	and INSTAT
	sta INSTAT
	and #$F0		; none held, now or before, nor fire (INB bit 6):
	.ifndef NOFIRES		; no warning
	bne ib_w
	bit INB
	bvc ib_x
ib_w
	.else
	beq ib_x
	.endif
	lda #16			; the warning's shots, their step (scan
	sta MTMP		; lines) 16, 12, then 8
iw_sh	lda #$AA		; (a pure tone, volume 10)
	ldy #$10		; (the first pitch, 1.9 kHz)
iw_gp	sta AUDC1
iw_sw	sty AUDF1		; (in the gap too: silent)
	sty PCY			; (putc's: none prints here)
	ldx MTMP
iw_w	PAINT			; (at waitrel's time-out a result is on the screen)
	dex
	bne iw_w
	ldy PCY
	iny
	beq iw_nx		; Y round to 0: the shot and its gap done
	bpl iw_sw		; below $80: the beep
	lda #AUD_OFF		; $80-$FF: the gap, quiet
	bmi iw_gp
iw_nx	lda MTMP
	sec
	sbc #4
	sta MTMP
	cmp #4
	bne iw_sh
ib_x	lda INSTAT		; INOK from the groups still trusted: the
	and #$0F		; keyboard, the console keys, bit 2 either stick
	cmp #8			; (stick 2 alone: bit 3 to bit 2); the names of
	bcc ib_y		; the keys seen down (INB: 0 with none)
	ora #4
ib_y	and #7
	ora INB
	sta INOK
	.ifdef DISK		; the boot disk: its loader's retry masks (vars.asm's
	lda INSTAT		; DLOKK, DLOKC, DLOKS; dload.asm's dl_in ORs them in),
	and #$0F		; a way a bit of INSTAT, as rdfn goes by it (DLANY:
	sta DLANY		; the four, 0 with no way left): bit 0
	lsr			;
	ldx #$21		; the keyboard (SPACE's code, or none's),
	bcs id_k
	ldx #$FF
id_k	stx DLOKK
	lsr			; bit 1 the console keys (START's bit let through,
	ldx #$FE		; or not),
	bcs id_c
	inx
id_c	stx DLOKC
	and #3			; bits 2 and 3 the sticks, each port's right (PORTA
	tax			; bits 3 and 7) by its own
	lda id_s,x
	sta DLOKS
	.endif
	rts
	.ifdef DISK
id_s	.byte $FF, $F7, $7F, $77
	.endif
; ib_ln: X scan lines (0: 256). A line: ANTIC holds the CPU to its end
; (WSYNC); with no ANTIC nothing holds it (Task 17's review, I1), so a line
; is also 80 cycles or more to the next store's write (with ANTIC they end
; inside the line, but a text line's). Uses A, X and Y.
ib_ln	PAINT
	ldy #12
ib_d	dey
	bne ib_d
	dex
	bne ib_ln
	rts
; ib_look: X = the groups to look at (INOK's bits 0-3) with an input down
; now (INSTAT's bits 0-3), their keys' names ORed into INB. Uses A and X.
ib_look	ldx #0
	lda INOK
	lsr
	bcc ib_c
	lda SKSTAT
	and #4			; (0: a key down)
	bne ib_c
	inx
	lda #$80		; KEY
	ora INB
	sta INB
ib_c	lda #2
	bit INOK
	beq ib_s
	lda CONSOL
	eor #7
	and #7
	beq ib_u
	asl
	asl
	asl			; START, SELECT, OPTION: bits 3-5
	ora INB
	sta INB
	txa
	ora #2
	tax
ib_u
	.ifndef NOFIRES		; fire: named, and no more (ruling FR-2: it acts
	lda TRIG0		; on no prompt, so one held drops no console key
	and TRIG1		; and is no group's; test 4 finds it). NOFIRES: a
	lsr			; system tape (inset.asm): no row to name it on.
	bcs ib_s		; (C clear: fire)
	lda #$40		; FIRE
	ora INB
	sta INB
	.endif
ib_s	lda #4
	bit INOK
	beq ib_2
	lda PORTA		; stick 1: bits 0-3 (0 = pressed)
	and #$0F
	cmp #$0F
	beq ib_2
	txa
	ora #4
	tax
ib_2	lda #8
	bit INOK
	beq ib_e
	lda PORTA		; stick 2: bits 4-7
	cmp #$F0
	bcs ib_e
	txa
	ora #8
	tax
ib_e	rts
