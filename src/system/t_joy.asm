; Test 4: joysticks and triggers, live: a direction or fire shows inverse
; while it is active. One already active at the start is stuck: item = port.
; START ends it, or a keyboard key (in case START is dead). Shown a frame at
; a time: with no frame clock a frame the CPU counts, never a fail
; (common.asm's vsync: the flow-first plan's Tasks 18, 19).
; INOKS (the flow-first plan's Tasks 18, 19; the cartridge's bank 2, as
; tests 3, 5 and 6): the PIA out (ntpart), NOT TESTED (PIA); fire only while GTIA's
; port answers (INOK bit 1), START only then too, SPACE (the three-ways
; plan: one key) only while POKEY's keyboard does (bit 0), and with
; neither, NOIN: on by itself (tnoin; the sticks and fire are what it
; tests: re-review R4).
JX	= TSCR+$00		; jshow: label being printed
JBITS	= TSCR+$01		; jshow: the port's active bits

t_joy	lda #4
	sta TEST
	lda #<s_tjoy
	ldy #>s_tjoy
	jsr tpage
	jsr ntchk		; the PIA out: NOT TESTED (PIA)
	lda DISPOK
	beq jy_s0
	PRINT 5, 0, s_joy1
jy_s0	ldx #0			; stuck: whatever is active now
jy_st	jsr jread
	beq jy_sn
	lda bitn,x
	ora BADMASK+4
	sta BADMASK+4
jy_sn	inx
	cpx NPORT
	bne jy_st
	jsr waitrel
jy_lp	jsr tframe		; (no frame clock: a frame the CPU counts)
	ldx #0
jy_port	stx CNT
	jsr jread
	jsr jshow
	ldx CNT
	inx
	cpx NPORT
	bne jy_port
				; (GTIA's port, INOK bit 1)
	lda #2
	bit INOK
	beq jy_k
	lda CONSOL		; START ends it, or a key if START is dead
	lsr
	bcc jy_end
				; (POKEY's keyboard, bit 0)
jy_k	lda INOK
	lsr
	bcc jy_n
	lda SKSTAT
	and #4
	bne jy_n
	lda KBCODE		; SPACE (one key: the three-ways plan; the sticks
	and #$3F		; and fire are what it tests)
	cmp #$21
	beq jy_end
jy_n	lda #3			; neither: NOIN
	jsr tnoin
	bcc jy_lp
jy_end	jsr waitrel
	jmp tend

; jread: port X now: bits 0-3 up, down, left, right, bit 4 fire (1 =
; active). Ports 0-1 are PORTA, 2-3 PORTB (400/800 only). Keeps X.
jread	lda PORTA
	cpx #2
	bcc jr_a
	lda PORTB
jr_a	sta MTMP
	txa
	and #1
	beq jr_lo
	lsr MTMP		; odd port: the high nibble
	lsr MTMP
	lsr MTMP
	lsr MTMP
jr_lo	lda MTMP
	eor #$0F		; 0 = pressed
	and #$0F
	sta MTMP
				; (fire, GTIA's: while its port answers, INOK bit
	lda #2			; 1, or answered at the start with a console key
	bit INOK		; held, INSTAT bit 5: fire is the input under
	bne jr_f		; test, so a stuck console key doesn't hide a stuck
	lda #$20		; trigger, ruling FR-2; never from a GTIA that isn't
	bit INSTAT		; there, or that chipchk found gone since, whose bus
	beq jr_x		; reads every trigger down)
jr_f
	lda TRIG0,x
	and #1
	bne jr_x
	lda #$10
	ora MTMP
	sta MTMP
jr_x	lda MTMP
	rts

; jshow: port CNT's row (7+port), bits A: "STICK n  UP DOWN LEFT RIGHT
; FIRE", each active one inverse.
jshow	sta JBITS
	lda DISPOK
	beq js_x
	lda CNT
	clc
	adc #7
	ldx #0
	jsr at
	lda #<s_stick
	ldy #>s_stick
	jsr puts
	lda CNT
	clc
	adc #$11
	jsr putc
	lda #0
	sta JX
js_lp	lda #0
	sta INV
	jsr putc
	lsr JBITS
	bcc js_n
	lda #$80
	sta INV
js_n	lda JX
	asl
	tay
	lda jlabels,y
	pha
	lda jlabels+1,y
	tay
	pla
	jsr puts
	inc JX
	lda JX
	cmp #5
	bne js_lp
	lda #0
	sta INV
js_x	rts
jlabels	.word s_up, s_down, s_left, s_right, s_fire

				; (the three-ways plan)
s_joy1	dta d'MOVE EACH STICK, FIRE. SPACE/START ENDS',$FF
s_stick	dta d'STICK ',$FF
s_up	dta d'UP',$FF
s_down	dta d'DOWN',$FF
s_left	dta d'LEFT',$FF
s_right	dta d'RIGHT',$FF
s_fire	dta d'FIRE',$FF
