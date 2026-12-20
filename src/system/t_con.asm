; Test 3: console keys and the speaker.
;   items 1-3: START, SELECT, OPTION not seen (it waits for all three, or for
;              a keyboard key or joystick fire when one of them is dead)
;   item 4: the speaker tone not heard (it repeats until the answer)
;   (the keys are looked at a frame at a time: with no frame clock a frame
;   the CPU counts, never a fail: common.asm's vsync, the flow-first plan's
;   Tasks 18, 19; before, item 8, NO FRAME CLOCK)
; INOKS (the flow-first plan's Tasks 18, 19): GTIA's console port out
; (INOK bit 1, none held: ntpart), NOT TESTED (GTIA); a key goes on only
; while POKEY's keyboard answers (bit 0), and with no input left to go on
; with, NOIN (tnoin).
CONSEEN	= TSCR+$00		; console keys seen (CONSOL bits, 1 = seen)

t_con	lda #3
	sta TEST
	lda #<s_t3
	ldy #>s_t3
	jsr tpage
	.ifdef INOKS
	jsr ntchk		; GTIA's console port out: NOT TESTED (GTIA)
	.endif
	PRINT 5, 0, s_con1
	PRINT 6, 0, s_con2
	PRINT 8, 0, s_cons
	lda #0
	sta CONSEEN
	jsr waitrel		; (INOKS: it primes the sticks: a stick held now
	.ifndef INOKS		; doesn't count)
	jsr joyc		; (a stick held now doesn't count)
	.endif
co_lp	jsr tframe		; (no frame clock: a frame the CPU counts)
	lda CONSOL		; seen = pressed at least once
	eor #7
	and #7
	ora CONSEEN
	sta CONSEEN
	lsr
	bcc co_2
	lda #0
	jsr lcon
co_2	lda CONSEEN
	and #2
	beq co_3
	lda #7
	jsr lcon
co_3	lda CONSEEN
	and #4
	beq co_t
	lda #15
	jsr lcon
co_t	lda CONSEEN
	cmp #7
	beq co_spk
	.ifdef INOKS		; one of them dead: SPACE or right goes on, X or
	lda INOK		; left skips the test (no result): rdfn's KD_RUN,
	pha			; the console keys not read as controls (they are
	and #$FD		; what it tests: INOK bit 1 off meanwhile; the
	sta INOK		; three-ways plan)
	ldx #KD_RUN
	jsr rdfn
	tay
	pla
	sta INOK
	tya
	lsr
	bcs co_spk
	and #4			; (bit 3)
	beq co_n
	jmp tskip
co_n	lda #5			; neither the keyboard nor a stick left: NOIN
	jsr tnoin
	bcs co_spk
	jmp co_lp
	.else
	jsr joyc		; joystick fire: as a key (no keyboard)
	lsr
	bcs co_spk
	lda SKSTAT		; a keyboard key: one of them is dead; X: skip
	and #4			; the test (no result)
	bne co_lp
	lda KBCODE
	and #$3F
	cmp #$16		; X
	bne co_spk
	jmp tskip
	.endif
co_spk	lda CONSEEN		; the keys never seen are items 1-3
	eor #7
	sta BADMASK+3
	jsr waitrel
	PRINT 11, 0, s_spk
	PRINT 12, 0, s_heard
	lda #2			; the speaker tone, over and over
	sta YNSND
	jsr yesno
	bcs co_end
	lda #8
	ora BADMASK+3
	sta BADMASK+3
co_end	jmp tend

; lcon: invert the console key label at row 8, column A.
lcon	clc
	adc #<[8*40]
	sta CUR
	lda SCRPG
	adc #>[8*40]
	sta CUR+1
	ldx DISPOK
	beq lc_x
	ldy #0
lc_lp	lda (CUR),y
	beq lc_x
	ora #$80
	sta (CUR),y
	iny
	bne lc_lp
lc_x	rts

s_con1	dta d'PRESS START, SELECT, OPTION.',$FF
	.ifdef INOKS		; (the three-ways plan: its console keys under test)
s_con2	dta d'ONE DEAD? SPACE/',AR_RT,d'=GO ON  X/',AR_LT,d'=SKIP',$FF
	.else
s_con2	dta d'ONE DEAD? KEY/FIRE=GO ON. X=SKIP',$FF
	.endif
s_cons	dta d'START  SELECT  OPTION',$FF
s_spk	dta d'LISTEN: THE CONSOLE SPEAKER',$FF
