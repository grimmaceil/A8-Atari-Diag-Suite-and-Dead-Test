; The page of a round with a store (docs/superpowers/plans/2026-12-24-one-page.md, Task 6):
; one bank for each store (STORE 0, 1, 2: PAGEBK + STORE), so everything it keeps is at a
; fixed address there (store.asm). It makes the page before the rows' tests (PA_NEW), which
; put their lines into it while ANTIC shows it; when the last is over (PA_END) it judges
; them, sends the page on the serial console, colours it, and has it said: the good round's
; phrase, or every row's in the page's order, after "check the power supply" where the
; faults are many. Between two phrases the page shows again. SPACE, START or a
; stick's right goes on to the suite, on the page and after any word (PA_WORD), but with
; bank 1 (or page zero or the stack, in it) bad. Then the next round, from the chips up.
; No stack (S is the phrase's $80 | r, and page 1 may be the bad part) and no zero page.
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'
	icl 'probe.asm'
	icl 'framemac.asm'	; (WAITROW, WAITVC)
	icl 'console.asm'
	icl 'store.asm'
XBANK	= $BFF0
RA_FROM	= 4			; (row.asm's)
RA_NEXT	= 5
B	= [STORE=0]*$0400+STORE*$4000
RES	= B+SB_RES+ST_RES
COL	= B+SB_COL
V_N	= B+SB_V		; what is said next: a row, 14 the good phrase, 15 the
				; power supply's, $80 nothing: the round is over
V_FRM	= B+SB_V+1		; the look's length, in pairs of frames,
V_ODD	= B+SB_V+2		; and which of the pair
V_STOP	= B+SB_V+3		; the row that lets nothing go on (B1, ZP, STACK), or 0
V_PART	= B+SB_V+4		; the bad parts, a bit each (PART_*)
V_Y	= B+SB_V+5		; Y while the keys are looked at after a word; $FF on the page
V_TRY	= B+SB_V+6		; the ways whose chip answers: bit 0 the keyboard, 1 the
				; console keys, 2 and 3 the sticks (INSTAT's bits)
V_ARM	= B+SB_V+7		; those seen let go, 16 looks running: only then is one down a
				; press (a key held or chattering from power-on never is)
V_UP	= B+SB_V+8		; those let go at every look of this 16,
V_CNT	= B+SB_V+9		; and the looks left of it
V_NOW	= B+SB_V+10
K_C	= B+SB_KC
K_P	= B+SB_KP
LOOKS	= 16

	opt h-f+
	org $A000
	jmp *			; $A000: never
	jmp pg_go
	rts			; $A006: the OS's init
	nop
	nop
	jmp pg_cp		; $A009: SB_CP is done: the verdict is in

; COPY from, to, bytes (256 at most). Uses A, X.
.macro COPY
	ldx #<:3
	lda :1-1,x
	sta :2-1,x
	dex
	bne *-7
.endm

pg_go	tax
	beq pg_new
	dex
	bne *+5
	jmp pg_end
	cpy #$FF
	bne *+5
	jmp pg_adv
	sty V_Y
	jmp pg_key

; The page, no row tested yet; ANTIC shows it from here on. Its one colour is the
; background's until it is judged: the CPU, which paints the rows, is at the tests.
pg_new	lda #0
pn_1	sta B,x			; (X 0)
	sta B+$100,x
	sta B+$200,x
	sta B+$300,x
	sta B+$600,x
	inx
	bne pn_1
	lda #$FF
	ldx #15
	sta RES,x
	dex
	bpl *-4
	COPY pg_font,B+SB_FONT,256
	COPY pg_font+$100,B+SB_FONT+$100,256
	COPY pg_ram,B+SB_CP,48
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

; Judged: Y the first bad row, V_PART the parts that count, two of which are many faults
; (an OS chip only where it is UNSTABLE: PARTR_*). A bad page zero or stack is bank 1's,
; where that is bad too (ruling OP-18), and any of the three lets nothing go on.
pg_end	ldy #ROW_GOOD
	ldx #ROW_POKEY
ju_1	lda RES,x
	bmi ju_n
	cmp #RS_BAD
	bcc ju_n
	lda pg_only,x
	beq ju_p
	cmp RES,x
	bne ju_f
ju_p	lda pg_part,x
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
	lda #RC_OK
	cpy #ROW_GOOD
	beq *+4
	lda #RC_BAD
	sta COL+1
	sta COLBK
	sty V_N			; (what is said first)
	cpy #ROW_GOOD
	bcs *+7
	lda #0
	sta V_N
	lda #<[B+40]		; the verdict's text
	sta B+SB_CP+4
	lda #>[B+40]
	sta B+SB_CP+5
	lda pg_vl,y
	sta B+SB_CP+1
	lda pg_vh,y
	sta B+SB_CP+2
	ldx #39
	jmp B+SB_CP
pg_cp	ldx V_STOP		; the keys': NO GO ON: <which> BAD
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
	lda #90			; the first look: 3 s (PAL 3.6)

; A look at the page: A pairs of frames. A frame: each row's colour as the row above it ends,
; then the keys. With ANTIC bad no frame to go by: the CPU's count, no colours but the
; border's (ANTIC draws the page all the same, where it can).
pg_look	sta V_FRM
	lda #$22
	sta DMACTL
	lda #$FF
	sta V_Y
pg_f	lda RES+ROW_ANTIC
	beq pf_1
	lda #RC_TEXT
	sta COLPF2
	ldy #23			; (23 x 1,280 cycles)
	ldx #0
	dex
	bne *-1
	dey
	bne *-4
	beq pg_key
pf_1	WAITVC 10
	WAITROW 0
	ldx #0
pf_2	lda COL,x
	sta COLPF2
	ldy #8
	sta WSYNC
	dey
	bne *-4
	inx
	cpx #24
	bne pf_2

; The keys. Y isn't used: after a word it is the row bank's.
pg_key	lda CONSOL		; (now, and since the last look: a tap inside a word)
	and K_C
	sta K_C
	lda #0
	sta V_NOW
	lda PORTA
	and K_P
	sta K_P			; which are let go: C into V_NOW, bit 3 to bit 0
	cmp #$F0
	rol V_NOW
	ora #$F0
	cmp #$FF
	rol V_NOW
	lda K_C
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
	tax			; 16 looks: those let go all through count from now on
	lda V_ARM
	lsr
	bcs ke_2
	lda #0			; (the keyboard not yet: POKEY's latch is emptied of
	sta IRQEN		; what came before)
	lda #$40
	sta IRQEN
ke_2	txa
	ora V_ARM
	sta V_ARM
	lda #LOOKS
	sta V_CNT
	lda #$0F
	sta V_UP
ke_1	lda V_STOP
	bne ke_no
	lda V_ARM		; START
	and #2
	beq ke_3
	lda K_C
	lsr
	bcc ke_go
ke_3	lda V_ARM		; a stick's right
	and #4
	beq ke_4
	lda K_P
	and #8
	beq ke_go
ke_4	lda V_ARM
	and #8
	beq ke_5
	lda K_P
	bpl ke_go
ke_5	lda V_ARM		; SPACE: POKEY's own latch (IRQST bit 6), so a tap in the
	lsr			; middle of a word is one
	bcc ke_no
	bit IRQST
	bvs ke_no
	lda #0
	sta IRQEN
	lda #$40
	sta IRQEN
	lda KBCODE
	and #$3F
	cmp #$21
	beq ke_go
ke_no	lda #$FF
	sta K_C
	sta K_P
	lda V_Y
	cmp #$FF
	bne ke_w
	lda V_ODD
	eor #1
	sta V_ODD
	bne pg_fx
	dec V_FRM
	beq pg_say
pg_fx	jmp pg_f
ke_w	tay			; after a word: the next, in its row's bank
	lsr
	lsr
	lsr
	lsr
	clc
	adc #ROWB
	tax
	lda #RA_NEXT
	jmp XBANK
ke_go	jmp pg_on

; The phrase of V_N. (Task 7: the fault's code goes before the first.) POKEY out: the
; speaker's alone, as the row's bank does with no store.
pg_say	ldy V_N
	bpl *+7
	ldx #DEADBK		; the round is over
	jmp XBANK
	lda #0
	cpy #ROW_GOOD
	bcs ps_1
	lda RES,y
	bmi ps_n		; (not on this machine)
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
ps_n	inc V_N			; (never the last)
	bne pg_say

; A phrase is over: the next, after a look: 1 s; the good round's, what is left of 15 s.
pg_adv	lda #30
	ldx V_N
	cpx #ROW_SUPPLY
	beq pa_0
	cpx #ROW_POKEY
	bcc pa_1
	beq pa_x
	lda PAL
	and #$0E
	beq pa_p
	lda #HOLDN
	bne pa_x
pa_p	lda #HOLDP
pa_x	ldx #$80-1
	bne pa_1
pa_0	ldx #$FF
pa_1	inx
	stx V_N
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

pg_ram	dta $BD,a(0),$9D,a(0),$CA,$10,$F7,$4C,a($A009)	; SB_CP
st_m	dta $A9,$3C,$E6,$51	; SB_MK
	dta $70,$70,$70,$42,a(B)	; SB_DL
	:23 dta $02
	dta $41,a(B+SB_DL)
	.if [*-pg_ram<>48] .or [SB_MK<>SB_CP+12] .or [SB_DL<>SB_CP+16] .or [SB_V<>SB_CP+48]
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
