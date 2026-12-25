; wrdrop: a wait for release ran out (report.asm's waitrel, 8 s: ruling
; FW-1, 2026-12-21, on T9b-1): what is still down is stuck, or its chip
; went after the start test. Only the groups really down are dropped, each
; named for the RAM test's row 21 (tape1's held), and the friendly warning
; plays (pew: three pews, the border as it is, never the buzz: the start
; test's own, insamp.asm's, signals.txt's row 9):
;   a stick, by its own port (rdfn's JPREV: a direction of a port it reads
;   is down): the port with a line down gets its held bit (INSTAT 6, 7:
;   STK1, STK2) and loses its trust (2, 3): a port dropped before keeps
;   both as they are; with neither port read now INOK's bit 2 goes;
;   a console key (rdfn's INB: none without the port trusted): INOK's bit 1
;   off, and the keys down in its bits 3-5 (START, SELECT, OPTION);
;   a key (SKSTAT, with the keyboard trusted): bit 0 off, bit 7 (KEY).
; In: INB and JPREV as waitrel's last rdfn left them. Uses A, X, Y, MTMP.
; In the image (report.asm, after waitrel), or once in low RAM for every
; piece of the boot disk and every part of an 8K tape (wrlow.asm, WRLOW:
; their pieces and programs have no room for it: the 8K memory test's had
; 0 bytes, the VIDEO piece 35).
wrdrop	lda JPREV
	beq wd_c
	lda PORTA
	tax
	and #$0F
	cmp #$0F		; (C clear: a line of stick 1's down)
	lda INSTAT
	bcs wd_2
	ora #$40
	and #$FB
wd_2	cpx #$F0		; (C clear: one of stick 2's)
	bcs wd_3
	ora #$80
	and #$F7
wd_3	sta INSTAT
	and #$0C
	bne wd_c
	lda INOK
	and #$FB
	sta INOK
wd_c	lda INB
	beq wd_k
	lda CONSOL
	eor #7
	and #7
	asl
	asl
	asl
	ora #2			; (bit 1 is set: its trust goes, the names come)
	eor INOK
	sta INOK
wd_k	lda INOK
	lsr
	bcc pew
	lda SKSTAT
	and #4
	bne pew
	lda INOK
	eor #$81
	sta INOK
; pew: the friendly warning: three shots, each a pure tone falling from 1.9
; kHz to 250 Hz, then its gap, quiet;
; a step every MTMP scan lines, 16, 12, then 8 (insamp.asm's iw_sh: the
; same sound; with no ANTIC, where WSYNC holds nothing, shorter). PAINT: the
; result's lines keep their colours meanwhile.
pew	lda #16
pw_s	sta MTMP
	lda #$AA
	ldy #$10
pw_g	sta AUDC1
pw_w	sty AUDF1
	sty PCY			; (putc's: none prints here)
	ldx MTMP
pw_l	PAINT
	dex
	bne pw_l
	ldy PCY
	iny
	beq pw_n
	bpl pw_w
	lda #AUD_OFF
	bmi pw_g
pw_n	lda MTMP
	sec
	sbc #4
	cmp #4
	bne pw_s
	rts
