; The page of a round with a store (docs/superpowers/plans/2026-12-24-one-page.md, Task 6):
; one bank for each store (STORE 0, 1, 2: PAGEBK + STORE), so everything it keeps is at a
; fixed address there (store.asm). It makes the page before the rows' tests (PA_NEW), which
; put their lines into it while ANTIC shows it; when the last is over (PA_END) it judges
; them, sends the page on the serial console, colours it, and has it said: the good round's
; phrase, or every row's in the page's order, after "check the power supply" where the faults
; are many. Before the first phrase of a round with a fault, its code: the first bad row's
; beeps and flashes, once (code.asm's bank). Between two phrases the page shows again. SPACE,
; START or a stick's right goes on to the suite, at any moment of the round: one taken in the
; tests acts when they are judged (NOTEK). T, SELECT or a stick's down, F, OPTION or its up:
; the code again, and the phrases after it from the first (the tones and the flash are one
; player's: both start it); nothing on a good page, which has no code and no row 23. With no way on left the round
; goes on by itself, once over. Never with bank 1 (or page zero or the stack, in it) bad. Then
; the next round, from the chips up. What the round's course hangs on is in registers (Y the
; phrase, S a look's frames or the code), so a cell of the store that goes bad can't stop it.
; No stack (page 1 may be the bad part) and no zero page.
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'
	icl '../../build/signals.asm'	; (CD_*, CM_*: the codes)
	icl 'probe.asm'
	icl '../common/boardid.asm'
	icl 'waits.asm'
	icl 'console.asm'
	icl 'store.asm'
XBANK	= $BFF0
RA_FROM	= 4			; (row.asm's)
RA_NEXT	= 5
B	= [STORE=0]*$0400+STORE*$4000
RES	= B+SB_RES+ST_RES
COL	= B+SB_COL
V_CODE	= B+SB_V		; the row whose code the round plays: the verdict's; $FF none (a good page)
V_EAT	= B+SB_V+1		; those (V_TRY's bits 1-3) that count for nothing till they are seen let go
				; again: held into their code (ke_cd), or no answer from their chip (KEYS)
V_STOP	= B+SB_V+3		; the row that lets nothing go on (B1, ZP, STACK), or 0
V_PART	= B+SB_V+4		; the bad parts, a bit each (PART_*)
V_D	= B+SB_V+5		; 0: START or a right was down before there was a store (NOTED)
V_TRY	= B+SB_V+6		; the ways whose chip is there by its row: bit 0 the keyboard, 1 the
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

; KEYS: on to the suite if a way on went down, to the code again (pg_code) if one of its keys
; did; on with X, A changed, Y and S kept. First, is
; the store still there? A bank 1 that has gone bad since keeps no page and no key's note: the
; next round tells it. A way counts once it has been seen let go at 16 looks running, so one
; held or chattering never does; then a press noted since the page was made goes on, and one
; of before it (V_D: which way isn't known) once all the three it can be of count. The code's
; keys the same way: SELECT or OPTION by the console keys' note, a stick's down or up by its
; own, T or F by POKEY's latch. They are let go before the code starts (ke_cd), so one press is
; one code. A chip that answered when the page was judged may be gone since, and a 400/800's bus
; is noise then: START down 1 look in 8, SPACE, T or F 1 in 43. So each is asked again at each look,
; before its keys: GTIA by its port, the PIA by the $3C it was given, eight times (1 in 2^24, in
; 2^40), POKEY by IRQST as its own, eight times (1 in 2^32). One that doesn't answer counts for
; nothing (V_EAT) till it is seen let go at 16 looks again, which noise never is; what was noted meanwhile goes
; then. V_TRY and V_ARM keep it for the suite: it may be a hand, not a fault, as all three console keys down read as
; no GTIA, and without its bit the suite takes GTIA for out: no console keys, no picture. Its own probes drop a chip
; that is really gone, its own sample a key still down (chipchk.asm's inboot).
.macro KEYS
	FIND1 B,ke_0
	ldx #DEADBK
	jmp XBANK
ke_0	P_GTIA ke_u
	bne ke_v		; (always: a key's line is up)
ke_u	lda V_EAT
	ora #2
	sta V_EAT
ke_v	ldx #8
ke_w	lda PACTL
	and #$3E
	cmp #$3C
	bne ke_x
	dex
	bne ke_w
	beq ke_y
ke_x	lda V_EAT
	ora #$0C
	sta V_EAT
ke_y	lda CONSOL		; NOTEK's look, and the same one tells which are let go: two reads, down
	and CONSOL		; if either is: one read, P_GTIA's before it, could find a chattering key
	sta V_CON		; up each time
	and #7
	eor #7
	beq ke_c
	sta B+SB_KC
ke_c	lda PORTA
	sta V_PA
	and #$0B
	eor #$0B
	beq ke_a
	sta B+SB_K1
ke_a	lda V_PA
	and #$B0
	eor #$B0
	beq ke_b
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
	lda V_UP		; one that counts again (V_EAT): what was noted meanwhile is no press
	and V_EAT
	lsr
	lsr
	ldx #$FF
	bcc *+5
	stx B+SB_KC
	lsr
	bcc *+5
	stx B+SB_K1
	lsr
	bcc *+5
	stx B+SB_K2
	lda V_UP
	eor #$FF
	and V_EAT
	sta V_EAT
	lda #LOOKS
	sta V_CNT
	lda #$0F
	sta V_UP
ke_1	lda V_EAT		; V_NOW: the ways that count at this look
	eor #$FF
	and V_ARM
	sta V_NOW
	lsr			; a key: POKEY's own latch (IRQST bit 6), on since the round's start but
				; for POKEY's row, which notes the key itself. Emptied here: once a press
	bcc ke_2
	ldx #8
ke_q	lda IRQST
	and #$F0
	cmp #$B0
	bne ke_2
	dex
	bne ke_q
	stx IRQEN
	lda #$40
	sta IRQEN
	lda KBCODE
	and #$3F
	sta B+SB_KS
ke_2	ldx V_CODE		; the code again, where the page has one (a hold
	cpx #ROW_POKEY+1	; into it counts no more, V_EAT): SELECT or OPTION alone, a stick's down or up, T or F
	bcs ke_s
	lda V_NOW
	and #2
	beq ke_j
	lda B+SB_KC
	cmp #2
	beq ke_t
	cmp #4
	bne ke_j
ke_t	jmp ke_cd
ke_j	lda V_NOW
	and #4
	beq ke_i
	lda B+SB_K1
	cmp #2
	beq ke_cd
	cmp #1
	beq ke_cd
ke_i	lda V_NOW
	and #8
	beq ke_k
	lda B+SB_K2
	cmp #$20
	beq ke_cd
	cmp #$10
	beq ke_cd
ke_k	lda V_NOW
	lsr
	bcc ke_s
	lda B+SB_KS
	cmp #$2D
	beq ke_cd
	cmp #$38
	beq ke_cd
ke_s	lda V_STOP
	bne ke_n1
	lda V_NOW		; before the store
	and #$0E
	eor #$0E
	ora V_D
	beq ke_go
	lda V_NOW		; START alone
	and #2
	beq ke_3
	lda B+SB_KC
	cmp #1
	beq ke_go
ke_3	lda V_NOW		; a stick's right: stick 1's bit 3, stick 2's bit 7
	and #4
	beq ke_4
	lda B+SB_K1
	cmp #8
	beq ke_go
ke_4	lda V_NOW
	and #8
	beq ke_5
	lda B+SB_K2
	cmp #$80
	beq ke_go
ke_5	lda V_NOW		; SPACE
	lsr
	bcc ke_n1
	lda B+SB_KS
	cmp #$21
	bne ke_n1
ke_go	jmp pg_on
ke_n1	jmp ke_no
; SELECT, OPTION and the sticks' down and up let go first, 256 reads running (14 ms: a contact's
; bounce is over), so one press is one code; one still down after a second: the console keys
; and the sticks count no more, each until it is let go (V_EAT), and what the hold noted is
; dropped then. Then the notes go: the code's own looks would write a held key's again. A group
; is read only where its chip answers (V_NOW).
ke_cd	ldy #0
kc_0	ldx #0
kc_1	lda V_NOW
	and #2
	beq kc_2
	lda CONSOL
	and #6
	eor #6
	bne kc_h
kc_2	lda V_NOW
	and #4
	beq kc_3
	lda PORTA
	and #$33
	eor #$33
	bne kc_h
kc_3	.rept 20
	nop
	.endr
	dex
	bne kc_1
	beq kc_x
kc_h	.rept 12		; (4.5 ms)
	nop
	.endr
	dex
	bne kc_h
	dey
	bne kc_0
	lda #$0E
	sta V_EAT
kc_x	lda #$FF
	sta B+SB_KC
	sta B+SB_KS
	sta B+SB_K1
	sta B+SB_K2
	jmp pg_code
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
; The same for bank 1, a field of its line: the short form in its own columns.
.macro UNSTABF
	lda RES+ROW_B1
	cmp #RS_NONE
	bcs un_x
	lda #RS_B1_UNSTABLE
	sta RES+ROW_B1
	lda #RC_BAD
	sta COL+LINE_B1
	COPY vd_unsf,B+40*LINE_B1+VDU_COL,VDU_LEN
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
	dex
	bne *+5
	jmp pg_adv
	dex
	beq pg_word		; (PA_NOTE)
	jmp pg_cx		; (PA_CODE)

; A word is over: the keys, then the next, in its row's bank (S its phrase's, $80 up, Y as it
; went out). A note of the code the same: back to its bank, S the code.
pg_word	KEYS
	tsx
	bmi pw_w
	txa
	ldx #TONEBK
	jmp XBANK
pw_w	tya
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
	COPY vd_test,B,40
	COPY nb_1+40,B+40,40*[LINE_OD8-1]
	COPY nb_a,B+40*LINE_ANTIC,120
	MACH
	beq pn_x
	COPY vd_go8,B+40*22,40	; (the machine at its right edge, by the OS's own bytes)
	COPY nb_o8,B+40*LINE_OD8,120
	jmp pn_y
pn_x	COPY vd_gox,B+40*22,40
	COPY nb_ox,B+40*LINE_OD8,120
pn_y	BOARDID			; a board that the machine is: its name for the machine's, to the row's end
	beq pn_s		; (with a store alone: the no-store page's lists are ROM, two machines')
	COPY vd_bINCOG+VDB_COL,B+40*22+VDB_COL,40-VDB_COL
pn_s	lda #<[B+SB_DL]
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
	beq je_p
	cpy RES+ROW_MMU
	bne je_q
je_p	UNSTAB PIA
je_q
	.if STORE
	UNSTABF
	.if STORE=2
	lda RES+ROW_PIA
	bne je_x
	UNSTAB B2
je_x
	.endif
	.endif
	.if STORE=0
; BANK 2's fault with the self-test in its place (the MMU's line: SELF-TEST STAYS IN, or AND RAM) is not the RAM's
; to answer for: CAN'T TEST: MMU BAD, its bits forgotten (a line never blames a part that a bad part explains;
; the RAM test's page the same: tape1/ramrow.asm). In this bank alone: with another store the MMU isn't tested.
	lda RES+ROW_MMU
	lsr
	cmp #RS_MMU_SELFIN/2
	bne je_m
	lda RES+ROW_B2
	cmp #RS_BAD
	bcc je_m
	lda #RS_CANT+1
	sta RES+ROW_B2
	lda #0
	sta B+SB_RES+ST_MASK+ROW_B2
	lda #RC_CANT
	sta COL+LINE_B2
	COPY vd_cmmu,B+40*LINE_B2+11,29
je_m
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
ju_v	sty V_CODE		; (its code: the verdict's row, whatever is said first)
	cpy #ROW_GOOD
	beq ju_g
	COPY nb_228+40,B+40*23,40	; a fault: row 23, the code's keys
ju_g	lda V_PART
	sec
	sbc #1
	and V_PART
	beq *+4
	ldy #ROW_SUPPLY
	lda pg_vc,y
	sta COL
	sta COLBK
	ldx #ROW_GOOD		; what follows the first look, in S while the keys and the serial console's
	cpy #ROW_GOOD		; lines are at work: the good phrase, or a fault's code ($40: pg_say)
	beq ju_w
	ldx #$40
ju_w	txs
	ldx pg_vl,y		; the verdict's text
	lda pg_vh,y
	tay
	PUTLINE vd_test,vd_end,0,0,40
	ldx V_STOP		; the keys': NO GO ON: <which> BAD
	beq pg_ser
	lda pg_no-1,x
	tax
	ldy #VDN_LEN-1		; (the machine and the version after it stay)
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
	.rept LINE_POKEY+1
	CONROW B+40*#,V_NOW
	.endr
	CONROW B+40*22,V_NOW	; (the machine and the version)
	CONOFF

; The ways on, each once its chip answers, so an empty bus is no press: the keyboard with
; POKEY there; the console keys with GTIA there, by its own row (not by its port: three keys down now would lose
; them for the round, and for the suite); the sticks with the PIA good (port A, all
; inputs since the round's start).
	ldx #1
	lda RES+ROW_POKEY
	cmp #RS_POKEY_GONE
	bne *+4
	ldx #0
	stx V_TRY
	lda RES+ROW_GTIA
	cmp #RS_GTIA_GONE
	beq pg_k1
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

; The phrase Y; $40: the fault's code, before the first. POKEY out: the speaker's alone, as
; the row's bank does with no store.
pg_say	tya
	bpl ps_0
	lda V_ARM		; the round is over: on by itself if no way was seen let go in it (each
	ora V_STOP		; out, or held), but never with bank 1 bad
	bne *+5
	jmp pg_on
	ldx #DEADBK
	jmp XBANK
ps_0	cpy #$40
	bne *+5
	jmp pg_code
	lda #0
	cpy #ROW_GOOD
	bcc ps_r
	beq ps_1
	dey			; ROW_SUPPLY: the second phrase (r 1) of the verdicts' bank, the row after the last
	lda #1			; (Y's four bits: 16 rows; row.asm brings its own number back)
	bne ps_1		; (always)
ps_r	lda RES,y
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

; The code of the verdict's row (code.asm: TONEBK, which puts the screen off; A the code, Y its count of
; short beeps in the high four bits; S keeps the code for the looks between its notes, pg_word).
; The count: a chip's own; an OS chip's part (signals.txt's row 25: 1 an XL/XE's chip, its
; self-test too, 2 $D800, 3 $E000, 4 $F000); a RAM row's lowest bad bit + 1, none where every
; bit or no bit is named (NO RAM, UNSTABLE). No such row (the cell gone bad): the phrases.
pg_code	ldx V_CODE
	cpx #ROW_POKEY+1
	bcs pg_cx
	ldy pg_cm,x
	bpl pc_1
	ldy #0
	lda B+SB_RES+ST_MASK,x
	beq pc_1
	cmp #$FF
	beq pc_1
pc_0	iny
	lsr
	bcc pc_0
pc_1	tya
	asl
	asl
	asl
	asl
	tay
	lda pg_cd,x
	tax
	txs
	ldx #TONEBK
	jmp XBANK

; The code is over: every row's phrase, "check the power supply" first where the faults are many.
pg_cx	ldy #0
	lda V_PART
	sec
	sbc #1
	and V_PART
	beq *+4
	ldy #ROW_SUPPLY
	jmp pg_say

; Y's phrase is over: the next, after a look: 2 s (Mike's page is to be read: PAL 2.4); the good
; round's, what is left of 15 s.
pg_adv	lda #120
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
; DTRES and DTMASK, the MMU's at DT_MMU, and the ways on at INSTAT: trusted, or held since power-on (its chip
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
	stx DTRES+14		; ($FF: BANK 4 not run; BASIC's, the store's sixteenth, is $FF there; the extra
	stx DTRES+31		; banks' two not run, and no bad bank of theirs kept: vars.asm's DT_B58, DT_XRAM,
	stx DTRES+32		; XBV, XMORE)
	inx
	stx DTRES+35
	stx DTRES+36
	lda RES+ROW_MMU		; the MMU's line to its own place there (DT_MMU; $FF on a 400/800: none), so the
	sta DTRES+30		; menu has it before the RAM test ran, and the three rows after it one down: the
	ldx #2			; suite's numbers are as they were (DT_ANTIC 11, DT_GTIA, DT_POKEY)
	lda RES+ROW_ANTIC,x
	sta DTRES+ROW_MMU,x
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

pg_cd	dta CD_PIA,CD_B1,CD_B1,CD_B1,CD_B2,CD_B3,CD_OS,CD_OS,CD_OS,CD_OS,CD_OS,CD_MMU,CD_ANTIC,CD_GTIA,CD_POKEY
pg_cm	dta CM_PIA,$FF,$FF,$FF,$FF,$FF,2,3,4,1,1,CM_MMU,CM_ANTIC,CM_GTIA,CM_POKEY
pg_no	dta VDN_LEN-1,VDN_LEN+39,VDN_LEN+79	; (the last characters of vd_no1's, vd_no2's, vd_no3's first VDN_LEN)
pg_part	dta PART_PIA,PART_ZP,PART_STACK,PART_B1,PART_B2,PART_B3,PART_OD8,PART_OE0
	dta PART_OF0,PART_XOS,PART_SELF,PART_MMU,PART_ANTIC,PART_GTIA,PART_POKEY
pg_only	dta PARTR_PIA,PARTR_ZP,PARTR_STACK,PARTR_B1,PARTR_B2,PARTR_B3,PARTR_OD8,PARTR_OE0
	dta PARTR_OF0,PARTR_XOS,PARTR_SELF,PARTR_MMU,PARTR_ANTIC,PARTR_GTIA,PARTR_POKEY
pg_vl	dta <vd_f0,<vd_f1,<vd_f2,<vd_f3,<vd_f4,<vd_f5,<vd_f6,<vd_f7
	dta <vd_f8,<vd_f9,<vd_f10,<vd_f11,<vd_f12,<vd_f13,<vd_f14,<vd_pass,<vd_many
pg_vh	dta >vd_f0,>vd_f1,>vd_f2,>vd_f3,>vd_f4,>vd_f5,>vd_f6,>vd_f7
	dta >vd_f8,>vd_f9,>vd_f10,>vd_f11,>vd_f12,>vd_f13,>vd_f14,>vd_pass,>vd_many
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
pg_font	DFONT
ROWNAMES = 1
ROWVERD	= 1
	icl '../../build/rows.asm'
	.if [vd_no3<>vd_no1+80] .or [DTMASK<>DTRES+ST_MASK+ROW_ZP]
	.error "page.asm: vd_no1-3 apart, or the hand-over's masks"
	.endif
	.if [ROW_MMU<>11] .or [ROW_POKEY<>ROW_MMU+3] .or [ROW_GOOD<>15] .or [ROW_SUPPLY<>16] .or [RS_MMU_SELFIN&1] .or [RS_MMU_SELFRAM<>RS_MMU_SELFIN+1]
	.error "page.asm: the hand-over's rows (the MMU's the eleventh, three after it, the suite's DT_*), the verdicts' two numbers, or the MMU's two self-test results"
	.endif
	.if *>$BF00
	.error "page.asm: over the bank"
	.endif
