; notdone: none failed, but a part went unchecked (OSRAM 3: bank 4, and a
; 130XE's banks; the RAM test's stage 2, the long memory test): "not
; complete", as the system tests' "not every test ran" (system/common.asm's
; partial): steady yellow and the notice (defs.asm's NOTICE: long, short,
; long), then it waits (a press: CONTVEC; R: RETESTV; SELECT or T: the
; notice again). AUTON (the menu next): after that many rounds it goes on
; by itself, as pass does.
notdone	NOTICE
nd_top	lda #50
	sta RCNT
	lda #C_YELLOW
	sta HOLDC
	NCALL RET1, hold
	lda HSEL		; T, SELECT (or a key at the end): the notice
	bne notdone		; again
	.ifdef GOMENU
	lda AUTON		; counting (the menu next): the third round goes
	beq nd_top		; on by itself
	dec AUTON
	bne nd_top
	jmp (CONTVEC)
	.else
	beq nd_top
	.endif
