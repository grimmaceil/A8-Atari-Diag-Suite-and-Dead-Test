; The store (the one-page plan's Task 6): 2K of the first RAM bank that passes (ramrow.asm's
; RFIND: bank 1, else 2, else 3), where a round keeps its results and its page. No
; register remembers which: it is marked, and asked for (FINDST), so the OS rows' tests, a
; line and the words may use S. RFIND writes over every bank first, so a mark is this
; round's; and a store that goes away (a bad PIA moving a 130XE's bank 2) is no store: the
; rows go on as with none. Read by row.asm and page.asm; $5000 (SELF-TEST's row) is in none.
SB_FONT	= $400			; from its base: the screen (24 rows), the font (64 characters),
SB_RES	= $600			; each row's r (ST_RES + its number; $FF: not on this machine) and a
				; RAM row's bad bits (ST_MASK + its number),
SB_COL	= $618			; each line's colour,
SB_MK	= $63C			; the mark (every bit is 0 in one byte of it and 1 in another),
SB_DL	= $640			; the display list, page.asm's bytes
SB_V	= $660
SB_KS	= $66D			; the presses since the page was made: SPACE, 0 (row.asm's POKEY row, which
SB_KC	= $66E			; empties the latch); the console keys down at a look (NOTEK: 1 START, 2
SB_K1	= $66F			; SELECT, 4 OPTION, as the last look with one down had them); stick 1's
SB_K2	= $670			; ways down (8 right, 2 down, 1 up), stick 2's ($80, $20, $10)
; FINDST l0, l1, l2: to the store there is; on when there is none (four bytes: no noisy
; bus gives them in a machine's life). Uses A, X; its table is st_m.
.macro FIND1
	ldx #3
f1_l	lda :1+SB_MK,x
	cmp st_m,x
	bne f1_n
	dex
	bpl f1_l
	jmp :2
f1_n
.endm
.macro FINDST
	FIND1 $0400,:1
	FIND1 $4000,:2
	FIND1 $8000,:3
.endm
; NOTEK: a look at the console keys and the sticks (22 cycles with none down, A alone, C kept), noted:
; a tap of 0.1 s is never missed while the looks are 50 ms apart at most. It is in every loop of a round
; that is longer. A note is written, never read back and rewritten, and every value that counts is seven
; bits from the $FF of no press: a RAM bit that slips for a moment is no press. The console keys' note
; goes where each store's would be, so the page has it whichever bank it is in (with bank 1 bad too: a
; SELECT or OPTION tapped in the dark); the sticks' to store 1 alone: with another store only a stick
; down at the page's own look counts (KEYS). NOTEK 1: store 1 alone (ramrow.asm, whose rows test the
; other two banks).
.macro NOTEK
	lda CONSOL
	and #7
	eor #7
	beq nk_1
	sta.w $0400+SB_KC
	.if :0=0
	sta $4000+SB_KC
	sta $8000+SB_KC
	.endif
nk_1	lda PORTA		; a stick's right, down or up (bits 3, 1, 0; stick 2's 7, 5, 4)
	and #$BB
	eor #$BB
	beq nk_3
	and #$0B		; stick 1: 8 right, 2 down, 1 up
	beq nk_2
	sta.w $0400+SB_K1
nk_2	lda PORTA		; stick 2: $80, $20, $10
	and #$B0
	eor #$B0
	beq nk_3
	sta.w $0400+SB_K2
nk_3
.endm
; DFONT: the dead test's font: the suite's 64 characters, and where its backslash is (screen code
; $3C, in no text) a down arrow, the mate of ^: row 23's sticks.
.macro DFONT
	ins '../../build/dtfont.bin',0,$3C*8
	dta $00,$00,$00,$C6,$6C,$38,$10,$00
	ins '../../build/dtfont.bin',$3D*8
.endm
; NOTED: the same before there is a store (start.asm, and RFIND, which writes over all the
; RAM): the D flag, set if START or a stick's right was down. No ADC or SBC until pg_new
; has read it, but of one figure. Uses A, C.
.macro NOTED
	lda CONSOL
	lsr
	bcc nd_1
	lda PORTA
	and #$88
	eor #$88
	beq nd_2
nd_1	sed
nd_2
.endm
; PUTLINE first, end, line, col, len: the characters of a line of this bank, X and Y its address's
; low byte and page, all of them between first and end, to the page's line: the STORE's, or
; with none given to all three places (two aren't a store: their banks' tests write over them).
; col 0, len 40: the whole line. A field's line (rows.asm's RFCOL, RFLEN): len characters from column col alone, so
; the line's other fields keep what their rows put there (a line is in one page: X + col too).
; By code in ROM for each page: a pointer or a copy in RAM may be the bad part. Uses A, X, Y.
.macro PUTLINE
	.rept [:2-1]/256-:1/256+1
	cpy #:1/256+.r
	.ifdef STORE
	bne *+16
	.else
	bne *+22
	.endif
	ldy #0
	lda $100*.r+[:1&$FF00]+:4,x
	.ifdef STORE
	sta B+40*:3+:4,y
	.else
	sta $0400+40*:3+:4,y
	sta $4000+40*:3+:4,y
	sta $8000+40*:3+:4,y
	.endif
	inx
	iny
	cpy #:5
	.ifdef STORE
	bne *-10
	.else
	bne *-16
	.endif
	.endr			; (copied: Y the count, which is no page of this bank)
.endm

; TOPAGE a: on to the page's bank of the store there is (page.asm), A what to do there
; (PA_*), Y and S as they are; on when there is none.
PA_NEW	= 0			; make the page
PA_END	= 1			; every row's test is over
PA_WORD	= 2			; a word is over, Y as it went out
PA_OVER	= 3			; a phrase is, Y its row
PA_NOTE	= 4			; a note of the code is (code.asm), Y its place, S the code
PA_CODE	= 5			; the code is
.macro TOPAGE
	FINDST tp_0,tp_1,tp_2
	jmp tp_n
tp_0	ldx #PAGEBK
	bne tp_j
tp_1	ldx #PAGEBK+1
	bne tp_j
tp_2	ldx #PAGEBK+2
tp_j	lda #:1
	jmp XBANK
tp_n
.endm
; What the suite is handed (page.asm's pg_on), in low RAM its boot tests and puts back: a
; row's r each by its number (ROW_*; $FF not on this machine; the MMU's at DTRES+30, the suite's
; DT_MMU, and the rows after it one down, the suite's numbers), and the RAM rows' bad bits
; from ZERO PAGE's on: a BAD one always has some (a RAM row's UNSTABLE, which has none, never
; leaves the dead test: bank 1 is bad with it).
DTRES	= $0340			; 16 bytes
DTMASK	= $0350			; 5 bytes
