; insamp: the inputs held as the program starts (F4, ruling on the
; re-review's R1): the cartridge's inboot (chipchk.asm) and a tape's or
; disk's inset (inset.asm) include it after their probes (the flow-first
; plan's Tasks 17, 19). In: INSTAT (vars.asm; the three-ways plan's Task
; 2b), bits 0-3 the groups the probes trust (the keyboard, the console keys
; and fire, stick 1, stick 2: each port by itself), bits 4-7 those held
; before (the cartridge's: the dead test's); INOK's bits 0-3 the groups to
; look at (the trusted ones, and those the dead test found held, whose chip
; still answers: their names if still down, never trusted again), its bits
; 4-7 0. Out: INSTAT less the groups held, their held bits set; INOK from
; it, bit 0 the keyboard, 1 the console keys, 2 either stick, and the names
; of the keys seen down in bits 3-7 (the RAM test's row 21: tape1's held,
; which names a group held before and let go since from INSTAT).
; The window (ruling T2b-1, 2026-12-19): 32 looks, 64 scan lines apart
; (0.13 s; with no ANTIC, where WSYNC holds nothing, each line is also 80
; counted cycles: 0.09 s), always, and a group with an input down at ANY
; of them is held: so a contact that makes and breaks (a worn stick; Mike:
; "joy 1 could be worn out") is caught whatever it reads at the first look,
; and a press made on purpose in the window drops its group too, named on
; row 21, with the other ways left. (Before it: looks only while something
; was down, up to 2 s, and held only if down at every one: the dead test's
; go-on press, 0.86 s before, was let go in that; now one still down here
; is held.) A held group's bit is cleared (nothing waits on it or takes it:
; report.asm's inputs and waitrel, joyc), and with one held, now or by the
; dead test's finding (ruling T2b-2: every group INSTAT drops is told), the
; friendly warning plays: stuck.asm's three "pew" shots with the whole
; screen bright orange (signals.txt row 9), its step in MTMP (stuck.asm
; keeps it in S, with no RAM; here the stack is in use). Read: SKSTAT bit 2
; (a key), CONSOL bits 0-2 (START, SELECT, OPTION), TRIG0 and TRIG1 (fire),
; PORTA (bits 0-3 stick 1, 4-7 stick 2, any direction).
; Uses A, X, Y, INB and MTMP (free at the boot: the looks left, then the
; warning's step). Ends with rts.
	lda #32			; the looks left
	sta MTMP
	lda #0
	sta INB			; INB: the names seen down (INOK's bits 3-7)
ib_lp	ldx #0			; X: the groups down at this look (INSTAT's bits 0-3)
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
ib_u	lda TRIG0
	and TRIG1
	lsr			; C clear: fire
	bcs ib_s
	lda #$40		; FIRE
	ora INB
	sta INB
	txa
	ora #2
	tax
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
ib_e	txa			; down at this look: kept in INOK's bits 4-7
	asl
	asl
	asl
	asl
	ora INOK
	sta INOK
	ldx #64			; 64 lines to the next look
ib_w	sta WSYNC		; a line: ANTIC holds the CPU to its end. With
	ldy #14			; no ANTIC nothing holds it (Task 17's review,
ib_d	dey			; I1), so a line is also these 80 cycles to the
	bne ib_d		; next store's write; with ANTIC they end inside
	dex			; the line
	bne ib_w
	dec MTMP
	beq ib_h
	jmp ib_lp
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
	and #$F0		; none held, now or before: no warning
	beq ib_x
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
	bcc ib_y		; the keys seen down (INB: 0 with none)
	ora #4
ib_y	and #7
	ora INB
	sta INOK
	rts
