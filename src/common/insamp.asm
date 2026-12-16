; insamp: the inputs held now (F4, ruling on the re-review's R1), INOK's
; trusted groups set (bits 0-2) and its names (bits 3-7) clear: the
; cartridge's inboot (chipchk.asm) and a tape's or disk's inset
; (display.asm) include it after their probes (the flow-first plan's Tasks
; 17, 19). Each trusted group down now is read again every 256 scan lines,
; up to 123 times (2.0 s: the dead test hands over on a press, still down
; as this runs, 0.86 s on; a long one is let go within that; with no ANTIC
; 1.4 s, 0.72 s on: the lines counted in cycles too), and one still down
; then is held: its bit cleared (nothing waits on it or takes it:
; report.asm's inputs and waitrel), its names in bits 3-7 (the RAM test's
; screen shows them: tape1's held), and the friendly warning plays:
; stuck.asm's three "pew" shots with the whole screen bright orange
; (signals.txt row 9), its step in MTMP (stuck.asm keeps it in S, with no
; RAM; here the stack is in use). Read: SKSTAT bit 2 (a key), CONSOL bits
; 0-2 (START, SELECT, OPTION), TRIG0 and TRIG1 (fire), PORTA (either
; stick, any direction). Uses A, X, Y, INB and MTMP (free at the boot: the
; looks left, then the warning's step). Ends with rts.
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
