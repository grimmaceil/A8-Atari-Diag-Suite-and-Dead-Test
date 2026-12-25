; The page of a round with a store (docs/superpowers/plans/2026-12-24-one-page.md, Task 6):
; one bank for each store (STORE 0, 1, 2: PAGEBK + STORE), so everything it keeps is at a
; fixed address there (store.asm). It makes the page before the rows' tests (PA_NEW), which
; put their lines into it while ANTIC shows it; when the last is over (PA_END) it judges
; them, sends the page on the serial console, colours it, and has it said: the good round's
; phrase, or every row's in the page's order, after "check the power supply" where the faults
; are many. Between two phrases the page shows again. SPACE, START or a stick's right goes on
; to the suite, at any moment of the round: one taken in the tests acts when they are judged
; (NOTEK). With none of them left it goes on by itself, the round once over. Never with bank 1
; (or page zero or the stack, in it) bad. Then the next round, from the chips up. What the
; round's course hangs on is in registers (Y the phrase, S a look's frames), so a cell of the
; store that goes bad can't stop it.
; No stack (page 1 may be the bad part) and no zero page.
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'
	icl 'probe.asm'
	icl 'waits.asm'
	icl 'console.asm'
	icl 'store.asm'
XBANK	= $BFF0
RA_FROM	= 4			; (row.asm's)
RA_NEXT	= 5
B	= [STORE=0]*$0400+STORE*$4000
RES	= B+SB_RES+ST_RES
COL	= B+SB_COL
V_STOP	= B+SB_V+3		; the row that lets nothing go on (B1, ZP, STACK), or 0
V_PART	= B+SB_V+4		; the bad parts, a bit each (PART_*)
V_D	= B+SB_V+5		; 0: START or a right was down before there was a store (NOTED)
V_TRY	= B+SB_V+6		; the ways whose chip answers: bit 0 the keyboard, 1 the
				; console keys, 2 and 3 the sticks (INSTAT's bits)
V_ARM	= B+SB_V+7		; those seen let go, 16 looks running: only then is one down a
				; press (a key held or chattering from power-on never is)
V_UP	= B+SB_V+8		; those let go at every look of this 16,
V_CNT	= B+SB_V+9		; and the looks left of it
V_NOW	= B+SB_V+10
V_PA	= B+SB_V+11		; PORTA and CONSOL at this look
V_CON	= B+SB_V+12
LOOKS	= 16

	opt h-f+
	org $A000
	jmp *			; $A000: never
	jmp pg_go
	rts			; $A006: the OS's init

; COPY from, to, bytes (256 at most). Uses A, X.
.macro COPY
	ldx #<:3
	lda :1-1,x
	sta :2-1,x
	dex
	bne *-7
.endm

; KEYS: on to the suite if a way on went down; on with X, A changed, Y and S kept. First, is
; the store still there? A bank 1 that has gone bad since keeps no page and no key's note: the
; next round tells it. A way counts once it has been seen let go at 16 looks running, so one
; held or chattering never does; then a press noted since the page was made goes on, and one
; of before it (V_D: which way isn't known) once all the three it can be of count.
.macro KEYS
	FIND1 B,ke_0
	ldx #DEADBK
	jmp XBANK
ke_0	lda CONSOL		; NOTEK's look, and the same one tells which are let go: at a second
	sta V_CON		; read a chattering key could be up each time
	and #1
	bne ke_c
	sta B+SB_KC
ke_c	lda PORTA
	sta V_PA
	and #8
	bne ke_a
	sta B+SB_K1
ke_a	lda V_PA
	bmi ke_b
	lda #0
	sta B+SB_K2
ke_b
	lda #0
	sta V_NOW
	lda V_PA		; C into V_NOW, bit 3 to bit 0
	cmp #$F0
	rol V_NOW
	ora #$F0
	cmp #$FF
	rol V_NOW
	lda V_CON
	and #7
	cmp #7
	rol V_NOW
	lda SKSTAT
	and #4
	cmp #4
	rol V_NOW
	lda V_NOW
	and V_UP
	and V_TRY
	sta V_UP
	dec V_CNT
	bne ke_1
	ora V_ARM		; 16 looks: those let go all through count from now on
	sta V_ARM
	lda #LOOKS
	sta V_CNT
	lda #$0F
	sta V_UP
ke_1	lda V_STOP
	bne ke_no
	lda V_ARM		; before the store
	and #$0E
	eor #$0E
	ora V_D
	beq ke_go
	lda V_ARM		; START
	and #2
	beq ke_3
	lda B+SB_KC
	beq ke_go
ke_3	lda V_ARM		; a stick's right: stick 1's bit 3, stick 2's bit 7
	and #4
	beq ke_4
	lda B+SB_K1
	beq ke_go
ke_4	lda V_ARM
	and #8
	beq ke_5
	lda B+SB_K2
	beq ke_go
ke_5	lda V_ARM		; SPACE: POKEY's own latch (IRQST bit 6), on since the round's
	lsr			; start but for POKEY's row, which notes it (SB_KS)
	bcc ke_no
	lda B+SB_KS
	beq ke_go
	bit IRQST
	bvs ke_no
	lda #0
	sta IRQEN
	lda #$40
	sta IRQEN
	lda KBCODE
	and #$3F
	cmp #$21
	bne ke_no
ke_go	jmp pg_on
ke_no
.endm

; UNSTAB row: a row that read OK, but not when it was asked at another moment of the round.
.macro UNSTAB
	lda RES+ROW_:1
	cmp #RS_NONE
	bcs un_x
	lda #RS_:1_UNSTABLE
	sta RES+ROW_:1
	lda #RC_BAD
	sta COL+LINE_:1
	COPY vd_unst,B+40*LINE_:1+11,13
un_x
.endm

pg_go	tax
	bne *+5
	jmp pg_new
	dex
	bne *+5
	jmp pg_end
	dex
	beq pg_word
	jmp pg_adv

; A word is over: the keys, then the next, in its row's bank (S its phrase's, Y as it went out).
pg_word	KEYS
	tya
	lsr
	lsr
	lsr
	lsr
	clc
	adc #ROWB
	tax
	lda #RA_NEXT
	jmp XBANK

; The page, no row tested yet; ANTIC shows it from here on. Its one colour is the
; background's until it is judged: the CPU, which paints the rows, is at the tests.
pg_new	lda #9			; (NOTED's: D set, 9 and 1 are $10)
	clc
	adc #1
	cld
	and #2
	tay			; (0 noted)
	lda #0
pn_1	sta B,x			; (X 0)
	sta B+$100,x
	sta B+$200,x
	sta B+$300,x
	sta B+$600,x
	inx
	bne pn_1
	sty V_D
	lda #$FF
	sta B+SB_KS
	sta B+SB_KC
	sta B+SB_K1
	sta B+SB_K2
	ldx #15
	sta RES,x
	dex
	bpl *-4
	COPY pg_font,B+SB_FONT,256
	COPY pg_font+$100,B+SB_FONT+$100,256
	COPY pg_ram,B+SB_MK,36
	COPY vd_test,B+40,40
	COPY nb_1+40,B+80,40*[LINE_OD8-2]
	COPY nb_a,B+40*LINE_ANTIC,120
	COPY vd_go,B+40*22,40
	COPY nb_22+40,B+40*23,40
	MACH
	beq pn_x
	COPY nb_t8,B,40
	COPY nb_o8,B+40*LINE_OD8,120
	jmp pn_y
pn_x	COPY nb_tx,B,40
	COPY nb_ox,B+40*LINE_OD8,120
pn_y	lda #<[B+SB_DL]
	sta DLISTL
	lda #>[B+SB_DL]
	sta DLISTH
	lda #>[B+SB_FONT]
	sta CHBASE
	lda #RC_TEXT
	sta COLPF2
	lda #$22
	sta DMACTL
	ldx #ROWB
	lda #0			; (RA_TEST)
	jmp XBANK

; Judged. No line blames a chip whose own line is OK: a chip that was there in its row and bad when
; another row needed it (CAN'T TEST) is BAD: UNSTABLE. So is a bank RFIND passed over, whatever its row
; has read since (but bank 2 with the PIA bad, whose probes may have moved another bank there).
; Then Y the first bad row, V_PART the parts that count, two of which are many faults
; (an OS chip's results from PARTR_* on don't). A bad page zero or stack is bank 1's,
; where that is bad too (ruling OP-18), and any of the three lets nothing go on.
pg_end	ldy #RS_CANT
	cpy RES+ROW_GTIA
	bne je_a
	UNSTAB ANTIC
je_a	cpy RES+ROW_B2
	beq je_p
	cpy RES+ROW_XOS
	beq je_p
	cpy RES+ROW_SELF
	bne je_q
je_p	UNSTAB PIA
je_q
	.if STORE
	UNSTAB B1
	.if STORE=2
	lda RES+ROW_PIA
	bne je_x
	UNSTAB B2
je_x
	.endif
	.endif
	ldy #ROW_GOOD
	ldx #ROW_POKEY
ju_1	lda RES,x
	bmi ju_n
	cmp #RS_BAD
	bcc ju_n
	cmp pg_only,x
	bcs ju_f
	lda pg_part,x
	ora V_PART
	sta V_PART
ju_f	txa
	tay
ju_n	dex
	bpl ju_1
	ldx #ROW_B1
	lda RES+ROW_B1
	cmp #RS_BAD
	bcs ju_s
	ldx #ROW_ZP
	lda RES+ROW_ZP
	cmp #RS_BAD
	bcs ju_s
	inx			; (ROW_STACK)
	lda RES+ROW_STACK
	cmp #RS_BAD
	bcs ju_s
	ldx #0
ju_s	stx V_STOP
	cpy #ROW_ZP
	beq ju_b
	cpy #ROW_STACK
	bne ju_v
ju_b	ldy V_STOP
ju_v	lda V_PART
	sec
	sbc #1
	and V_PART
	beq *+4
	ldy #ROW_SUPPLY
	lda pg_vc,y
	sta COL+1
	sta COLBK
	ldx #0			; what is said first, in S while the keys and the serial console's lines
	cpy #ROW_GOOD		; are at work: the good phrase, the power supply's, or the first row
	bcc ju_w
	tya
	tax
ju_w	txs
	ldx pg_vl,y		; the verdict's text
	lda pg_vh,y
	tay
	PUTLINE vd_test,vd_end,1
	ldx V_STOP		; the keys': NO GO ON: <which> BAD
	beq pg_ser
	lda pg_no-1,x
	tax
	ldy #39
	lda vd_no1,x
	sta B+40*22,y
	dex
	dey
	bpl *-8

; The page on the serial console, a line at a time without its blanks: about 0.4 s. (The
; screen stays: ANTIC only makes the bytes come further apart.)
pg_ser	CONON
	lda #$22
	sta DMACTL
	.rept ROW_POKEY+1
	CONROW B+40*#,V_NOW
	.endr
	CONOFF

; The ways on, each once its chip answers, so an empty bus is no press: the keyboard with
; POKEY there; the console keys by GTIA's port; the sticks with the PIA good (port A, all
; inputs since the round's start).
	ldx #1
	lda RES+ROW_POKEY
	cmp #RS_POKEY_GONE
	bne *+4
	ldx #0
	stx V_TRY
	P_GTIA pg_k1
	lda V_TRY
	ora #2
	sta V_TRY
pg_k1	lda RES+ROW_PIA
	bne pg_k2
	lda #$3C
	sta PACTL
	lda V_TRY
	ora #$0C
	sta V_TRY
pg_k2	lda #$0F
	sta V_UP
	lda #LOOKS
	sta V_CNT
	tsx
	txa
	tay
	lda #180		; the first look: 3 s (PAL 3.6)

; A look at the page: A frames, in S; Y the phrase after it. A frame: each row's colour as the
; row above it ends, then the keys. With ANTIC bad no frame to go by: the CPU's count, no
; colours but the border's (ANTIC draws the page all the same, where it can).
pg_look	tax
	txs
	lda #$22
	sta DMACTL
pg_f	lda RES+ROW_ANTIC
	beq pf_1
	lda #RC_TEXT
	sta COLPF2
	lda #23			; (23 x 1,280 cycles)
	ldx #0
	sec
pf_0	dex
	bne *-1
	sbc #1
	bne pf_0
	beq pf_k
pf_1	WAITVC 10
	WAITROW 0
	ldx #0
pf_2	lda COL,x
	sta COLPF2
	:8 sta WSYNC
	inx
	cpx #24
	bne pf_2
pf_k	KEYS
	tsx
	dex
	beq pg_say
	txs
	jmp pg_f

; The phrase Y. (Task 7: the fault's code goes before the first.) POKEY out: the
; speaker's alone, as the row's bank does with no store.
pg_say	tya
	bpl ps_0
	lda V_ARM		; the round is over: on by itself if no way was seen let go in it (each
	ora V_STOP		; out, or held), but never with bank 1 bad
	bne *+5
	jmp pg_on
	ldx #DEADBK
	jmp XBANK
ps_0	lda #0
	cpy #ROW_GOOD
	bcs ps_1
	lda RES,y
	bpl ps_1
	iny			; (not on this machine; never the last)
	bne pg_say
ps_1	ora #$80
	tax
	txs
	lda #0
	sta DMACTL
	tya
	clc
	adc #ROWB
	tax
	tya
	asl
	asl
	asl
	asl
	tay
	lda RES+ROW_POKEY
	cmp #RS_POKEY_GONE
	bne *+6
	tya
	ora #8
	tay
	lda #RA_FROM
	jmp XBANK

; Y's phrase is over: the next, after a look: 1 s; the good round's, what is left of 15 s.
pg_adv	lda #60
	cpy #ROW_POKEY
	bcc pa_1
	beq pa_x
	cpy #ROW_SUPPLY
	beq pa_0
	lda PAL
	and #$0E
	beq pa_p
	lda #HOLDN
	bne pa_x
pa_p	lda #HOLDP
pa_x	ldy #$80-1		; ($80: nothing)
	bne pa_1
pa_0	ldy #$FF
pa_1	iny
	jmp pg_look

; On to the suite, with no OS ROM routine: every row's result and the RAM rows' bad bits at
; DTRES and DTMASK, and the ways on at INSTAT: trusted, or held since power-on (its chip
; answers, and it was never let go). Then GTIA cleared as the OS's start would, and the tail
; at $BFE0: bank 0, its $A000 (common/boot.asm sets the other chips and the PIA). $033D-
; $033F: the XL/XE OS's warm-start marks: a RESET later starts cold.
pg_on	lda #0
	sta DMACTL
	sta $033D
	sta $033E
	sta $033F
	ldx #ST_LEN-1
	lda RES,x
	sta DTRES,x
	dex
	bpl *-7
	lda V_ARM
	eor V_TRY
	asl
	asl
	asl
	asl
	ora V_ARM
	sta $0800+INSTATO
	lda #0
	ldx #$1F
	sta $D000,x
	dex
	bpl *-4
	jmp $BFE0

pg_no	dta 39,79,119		; (vd_no1's, vd_no2's, vd_no3's last characters)
pg_part	dta PART_PIA,PART_ZP,PART_STACK,PART_B1,PART_B2,PART_B3,PART_OD8,PART_OE0
	dta PART_OF0,PART_XOS,PART_SELF,PART_ANTIC,PART_GTIA,PART_POKEY
pg_only	dta PARTR_PIA,PARTR_ZP,PARTR_STACK,PARTR_B1,PARTR_B2,PARTR_B3,PARTR_OD8,PARTR_OE0
	dta PARTR_OF0,PARTR_XOS,PARTR_SELF,PARTR_ANTIC,PARTR_GTIA,PARTR_POKEY
pg_vl	dta <vd_f0,<vd_f1,<vd_f2,<vd_f3,<vd_f4,<vd_f5,<vd_f6,<vd_f7
	dta <vd_f8,<vd_f9,<vd_f10,<vd_f11,<vd_f12,<vd_f13,<vd_pass,<vd_many
pg_vh	dta >vd_f0,>vd_f1,>vd_f2,>vd_f3,>vd_f4,>vd_f5,>vd_f6,>vd_f7
	dta >vd_f8,>vd_f9,>vd_f10,>vd_f11,>vd_f12,>vd_f13,>vd_pass,>vd_many
pg_vc	:ROW_GOOD dta RC_BAD	; its colour
	dta RC_OK,RC_BAD

pg_ram
st_m	dta $A9,$3C,$E6,$51	; SB_MK
	dta $70,$70,$70,$42,a(B)	; SB_DL
	:23 dta $02
	dta $41,a(B+SB_DL)
	.if [*-pg_ram<>36] .or [SB_DL<>SB_MK+4] .or [SB_V<>SB_MK+36]
	.error "page.asm: the store's own bytes"
	.endif
pg_font	ins '../../build/dtfont.bin'
ROWNAMES = 1
ROWVERD	= 1
	icl '../../build/rows.asm'
	.if [vd_no3<>vd_no1+80] .or [DTMASK<>DTRES+ST_MASK+ROW_ZP]
	.error "page.asm: vd_no1-3 apart, or the hand-over's masks"
	.endif
	.if *>$BF00
	.error "page.asm: over the bank"
	.endif
