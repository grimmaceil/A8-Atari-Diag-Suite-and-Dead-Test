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
SB_CP	= $630			; the copy: LDA line,X, STA screen,X, DEX, BPL, JMP $A009 (no
				; pointer: zero page may be the bad part),
SB_MK	= $63C			; the mark,
SB_DL	= $640			; the display list, page.asm's bytes
SB_V	= $660
SB_KC	= $66E			; CONSOL and PORTA, each bit 0 if it was at any look since pg_key's
SB_KP	= $66F			; last (speak.asm's WTURN, in a word)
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
; TOPAGE a: on to the page's bank of the store there is (page.asm), A what to do there
; (PA_*), Y and S as they are; on when there is none.
PA_NEW	= 0			; make the page
PA_END	= 1			; every row's test is over
PA_WORD	= 2			; a word is over; Y $FF: a phrase is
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
; row's r each by its number (ROW_*; $FF not on this machine), and the RAM rows' bad bits
; from ZERO PAGE's on.
DTRES	= $0340			; 16 bytes
DTMASK	= $0350			; 5 bytes
