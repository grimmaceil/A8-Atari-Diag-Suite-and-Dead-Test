; insamp: the inputs held now (F4, ruling on the re-review's R1): the
; cartridge's inboot (chipchk.asm) and a tape's or disk's inset
; (inset.asm) include it after their probes (the flow-first plan's Tasks
; 17, 19). In: INSTAT (vars.asm; the three-ways plan's Task 2b), bits 0-3
; the groups the probes trust (the keyboard, the console keys and fire,
; stick 1, stick 2: each port by itself), bits 4-7 those held before (the
; cartridge's: the dead test's); INOK's bits 0-3 the groups to look at
; (the trusted ones, and those the dead test found held, whose chip still
; answers: looked at for their names and the warning, never trusted again).
; Out: INSTAT less the groups held now, their held bits set; INOK from it,
; bit 0 the keyboard, 1 the console keys, 2 either stick, and the names of
; those down at the last look in bits 3-7.
; Each group to look at that is down now is read again every 256 scan lines,
; up to 123 times (2.0 s: the dead test hands over on a press, still down
; as this runs, 0.86 s on; a long one is let go within that; with no ANTIC
; 1.4 s, 0.72 s on: the lines counted in cycles too), and one still down
; then is held: its bit cleared (nothing waits on it or takes it:
; report.asm's inputs and waitrel), its names in bits 3-7 (the RAM test's
; screen shows them: tape1's held), and the friendly warning plays:
; stuck.asm's three "pew" shots with the whole screen bright orange
; (signals.txt row 9), its step in MTMP (stuck.asm keeps it in S, with no
; RAM; here the stack is in use). Read: SKSTAT bit 2 (a key), CONSOL bits
; 0-2 (START, SELECT, OPTION), TRIG0 and TRIG1 (fire), PORTA (bits 0-3
; stick 1, 4-7 stick 2, any direction).
; A stick's contact that opens and makes again (a worn one; Mike: "joy 1
; could be worn out"): a port seen down keeps the looks going, though
; nothing is down at one, to the closing 31 (0.5 s), and down in one of
; those it is held too. A press let go (the go-on one) is not down in
; them: the looks end at the 32nd from the end. A worn one whose contact
; is open at the first look is not seen here (nothing down: no looks, a
; good machine's boot takes no longer): its presses come and go, the
; other port still answers.
; Uses A, X, Y, INB and MTMP (free at the boot: the looks left, then the
; warning's step). Ends with rts.
	lda #123		; the looks left
	sta MTMP
ib_lp	ldx #0			; X: the groups down now (INSTAT's bits 0-3)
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
ib_s	lda #4
	bit INOK
	beq ib_2
	lda PORTA		; stick 1: bits 0-3 (0 = pressed)
	and #$0F
	cmp #$0F
	beq ib_2
	inx
	inx
	inx
	inx
ib_2	lda #8
	bit INOK
	beq ib_e
	lda PORTA		; stick 2: bits 4-7
	cmp #$F0
	bcs ib_e
	txa
	ora #8
	tax
ib_e	txa			; a stick down at this look: kept (INOK's bits
	asl			; 6, 7, free while this runs)
	asl
	asl
	asl
	and #$C0
	ora INOK
	sta INOK
	lda MTMP		; the closing looks' start (31 left): the
	cmp #32			; sticks seen down before them forgotten
	bne ib_q
	lda INOK
	and #$0F
	sta INOK
ib_q	txa
	bne ib_r		; one down now: on
	bit INOK		; none: done, but with a stick seen down (N, V:
	bmi ib_r		; bits 7, 6) on to the closing looks (a worn
	bvc ib_x		; one's contact makes again)
ib_r	ldx #0
ib_w	sta WSYNC		; a line: ANTIC holds the CPU to its end. With
	ldy #14			; no ANTIC nothing holds it (Task 17's review,
ib_d	dey			; I1: 123 x 256 bare stores took 0.16 s, and
	bne ib_d		; the go-on press, still down, was held), so a
	dex			; line is also these 80 cycles to the next
	bne ib_w		; store's write: 1.4 s in all at 1x. With ANTIC
	dec MTMP		; they end inside the line (105 for the CPU
	beq ib_h		; from the release, refresh's 9 out; a page
	jmp ib_lp		; crossing adds 14)
ib_h	sta MTMP		; (0 now) the groups down at the last look, and
	lda INOK		; the sticks down in a closing look: held
	lsr
	lsr
	lsr
	lsr
	ora MTMP
	tax
	asl
	asl
	asl
	asl
	ora INSTAT		; their held bits (4-7) set,
	sta INSTAT
	txa
	eor #$FF		; their trust gone (bits 0-3)
	and INSTAT
	sta INSTAT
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
ib_x	lda INSTAT		; INOK from the groups still trusted: the
	and #$0F		; keyboard, the console keys, bit 2 either stick
	cmp #8			; (stick 2 alone: bit 3 to bit 2); the names of
	bcc ib_y		; those down at the last look (INB: 0 with none)
	ora #4
ib_y	and #7
	ora INB
	sta INOK
	rts
