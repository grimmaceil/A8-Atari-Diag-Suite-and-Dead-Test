; The row engine (docs/superpowers/plans/2026-12-24-one-page.md, Task 3): one
; bank a row of the page, ROW (0 the PIA to ROWN-1, POKEY: rows.txt's order), all
; from this source: test the part, show its line in its own place on the page,
; say it on the TV (POKEY) and then on the console speaker, and go on to the
; next row's bank. No RAM, no stack, nothing kept in the PIA or in POKEY.
;
; A row's test ends with the line's index in the row's own table (Y); the line is
; shown by it, and only then does the table's r take its place, for the words (ruling
; OP-11). One way, every row: a chip's index is its r; a RAM row's is the mask of its bad
; bits, and its 256 lines take four banks (this source with PART): its test, in banks
; of its own (ramrow.asm), goes to the one that has the line, by RA_LINE.
;
; Two paths, and one question tells them apart, FINDST (store.asm): is there a store? With
; one, a line goes into its page (page.asm), which shows as the tests run, and the next
; row's test follows; the page's bank then sends the phrases here, a row at a time. With
; none, each row is tested, shown, said, and then the next is; bank 1's row plays the round's
; code before its words (code.asm: no store is no good bank, and nothing remembers another
; row's fault), and T, SELECT, F or OPTION while any line shows go back to that row (rs_k).
;
; What is kept, across the banks too:
;   S   while the line shows, its index (under 128; bit 7: SELECT or OPTION down as the look
;       began, rs_k); then $80 | r, r the row's result (rows.asm's RS_*). No stack here: no
;       JSR, IRQs and NMIs off (start.asm's round).
;   Y   while the line shows, its frames; while the words play the row << 4, the
;       pass << 3 (0 the TV, 1 the speaker), the place in the phrase. Free else:
;       the row is the bank's own number, so Y is made again from it.
;   A, X free: the word player has them.
; The bank after the last row's (ROW = ROWN) has no line and two phrases, by r: 0 the good round's, 1 the
; one before a round of many faults (Y's four bits hold 16 rows: the fifteen and this); it goes back to the
; page with Y ROWN + r, the page's numbers for the two (ROW_GOOD, ROW_SUPPLY).
; Entered at $A003 alone, by XBANK, with A what to do (RA_*):
;   RA_TEST the row from its start; X, Y and S anything
;   RA_LINE (any part) the line Y is the index of; X and S anything
;   RA_SAY  no store, the line has been shown: its words, S $80 | r
;   RA_WORD a word is over (speak.asm's sp_back), Y and S as they went out
;   RA_FROM the words from Y's place, S $80 | r (the page's bank: POKEY out, the speaker's)
;   RA_NEXT the word after Y's (the page's bank: no key goes on)
; It leaves by RA_TEST to bank ROWB + ROW + 1; the last row to the page's bank, or with no
; store back to the first dead bank for the next round. It expects the chips as round sets
; them: CHBASE (FONTAT, the same in every bank; the store's own copy), CHACTL 2, COLPF1.
;
; To add a row: its test, .macro RT_<row>, here; nothing else names it (its
; lines, words and machine are rows.asm's). It ends with Y as above; it may use A, X, Y
; and the chips, and puts back what the page needs (GRAFP0 0). (RAM, page zero and the
; stack in one row alone, the MMU's, and there only once the store says bank 1 is good.)
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'	; (ROWB, WORDB, DEADBK's phase)
	icl 'probe.asm'
	icl 'waits.asm'
	icl 'console.asm'
	icl 'store.asm'
XBANK	= $BFF0
FONTAT	= $BC00
DDRA	= $D300
DDRB	= $D301
GRAFP0	= $D00D
HITCLR	= $D01E
M0PF	= $D000
P0PF	= $D004
RA_TEST	= 0
RA_LINE	= 1
RA_SAY	= 2
RA_WORD	= 3			; (speak.asm's)
RA_FROM	= 4
RA_NEXT	= 5
LOOK	= 180			; a line's frames before its words: 3 s (PAL 3.6)
XRAT	= $0200			; RT_MMU's: mmu.asm's copy, in bank 1 under the store's $0400; its nine bytes of
MMZ	= $86			; page zero (the suite's own places: vars.asm); the cartridge on again after
XRCELL	= $7FFF			; (its banks' question: vars.asm's)
MMCART	= ROWB+ROW		; BASIC's look under it: this bank; and store.asm's look at the keys in its
MMLOOK	= 1			; search for a ROM's byte (NOTEK: the store is bank 1's there)

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp r_go
	rts			; $A006: the OS's init
	.if ROW<ROWN
r_lines				; the part's lines and their tables, rl_*
ROWNAMES = 1			; (and the page's names: nb_*)
	icl '../../build/rows.asm'

; The page's display list, one for each machine (they differ in the OS rows' names and
; in row 22, which names the machine): every row its name, this row's too, so ANTIC draws a
; whole page by itself, and the CPU turns it aside for this row alone (rs_f).
; dr*: the rest, from the row after this one. Text pointers are given where a
; block starts and at dr*. The 400/800's list is 64 bytes after the XL/XE's, both in
; one page (PAGEDL adds to the low byte alone).
; RDL from, to, os, keys: the list's rows from-to, a pointer at the first and at each
; block's (rows 0-4 the verdict's and the names', the OS's 5-7, ANTIC's 8-10, the keys' 22-23;
; 11-21 are blank, two rows a pointer at nb_bl's 80 blanks: a pointer each is more than the
; 64 bytes hold), os and keys the machine's rows 5-7 and 22-23.
.macro RDL
	.rept :2-:1+1
	.if [:1+.r>LINE_POKEY] .and [:1+.r<22]
	.if [[:1+.r-LINE_POKEY]&1]=1
	dta $42,a(nb_bl)
	.else
	dta $02
	.endif
	.elseif .r=0 .or [:1+.r=LINE_OD8] .or [:1+.r=LINE_ANTIC] .or [:1+.r=22]
	dta $42
	.if :1+.r>21
	dta a(:4+40*[:1+.r-22])
	.elseif :1+.r<LINE_OD8
	dta a(nb_1+40*[:1+.r])
	.elseif :1+.r<LINE_ANTIC
	dta a(:3+40*[:1+.r-LINE_OD8])
	.else
	dta a(nb_a+40*[:1+.r-LINE_ANTIC])
	.endif
	.else
	dta $02
	.endif
	.endr
.endm
	.if [*&$FF]>$80
	.align $100
	.endif
dlx	dta $70,$70,$70,$42,a(nb_1)
	RDL 1,RLINE,nb_ox,nb_22x
drx	RDL [RLINE+1],23,nb_ox,nb_22x
	dta $41,a(dlx)
	.if *>dlx+$40
	.error "row.asm: a list over 64 bytes"
	.endif
	:[dlx+$40-*] dta 0
dl8	dta $70,$70,$70,$42,a(nb_1)
	RDL 1,RLINE,nb_o8,nb_228
dr8	RDL [RLINE+1],23,nb_o8,nb_228
	dta $41,a(dl8)
	.if dl8<>dlx+$40
	.error "row.asm: the two lists are not 64 bytes apart"
	.endif
	.if ROW=ROW_ANTIC	; the page with ANTIC's bad line in it (rs_v)
	.if [*&$FF]>$80
	.align $100
	.endif
dvx	dta $70,$70,$70,$42,a(nb_1)
	RDL 1,RLINE-1,nb_ox,nb_22x
	dta $42,a(rl_30)
	RDL [RLINE+1],23,nb_ox,nb_22x
	dta $41,a(dvx)
	:[dvx+$40-*] dta 0
dv8	dta $70,$70,$70,$42,a(nb_1)
	RDL 1,RLINE-1,nb_o8,nb_228
	dta $42,a(rl_30)
	RDL [RLINE+1],23,nb_o8,nb_228
	dta $41,a(dv8)
	.if [dv8<>dvx+$40] .or [RS_ANTIC_VCOUNT<>30]
	.error "row.asm: the ANTIC row's own lists"
	.endif
	.endif
	.else
	icl '../../build/rows.asm'
	.endif

; PAGEDL at: ANTIC goes on from at (dlx, drx) or the 400/800's same place.
.macro PAGEDL
	MACH
	clc
	adc #<:1
	sta DLISTL
	lda #>:1
	sta DLISTH
.endm

; VTRY next: one try of ANTIC's check: to next when it fails, else on with Y =
; VCOUNT's top. From a line where it reads 0, every second scan line (each value once) it must
; be one more, so a bit that never changes can't pass, up to 130 (NTSC, 262 lines) or 155
; (PAL, 312), and then 0. It is read past the line's end, as it changes at cycle 111. At
; most 512 lines to the 0 and a frame. (The rows before ANTIC's ask with no store: no keys.) Uses A, X, Y.
.macro VTRY
	.if ROW>=ROW_ANTIC
	NOTEK
	.endif
	ldx #0
vt_1	sta WSYNC
	sta WSYNC
	nop
	nop
	nop
	lda VCOUNT
	beq vt_2
	dex
	bne vt_1
vt_n	jmp :1
vt_2	tay			; (0)
	.if ROW>=ROW_ANTIC
	NOTEK
	.endif
vt_3	sta WSYNC
	sta WSYNC
	iny
	nop
	nop
	cpy VCOUNT
	bne vt_4
	cpy #156
	bne vt_3
vt_4	lda VCOUNT
	bne vt_n
	dey
	cpy #130
	beq vt_ok
	cpy #155
	bne vt_n
vt_ok
.endm

; P_ANTIC bad: ANTIC good (Y VCOUNT's top), else to bad: up to three tries (one
; glitch after a quick power off and on isn't a bad chip). 33 ms good, 100 bad.
.macro P_ANTIC
	VTRY an_2
	jmp an_ok
an_2	VTRY an_3
	jmp an_ok
an_3	VTRY :1
an_ok
.endm

; RT_PIA: probe.asm's P_PIAF: $D301 alone given $04 and $00 and read back, $D303
; and $D300 read for a select line's signatures: writes that can't move an XL/XE's
; memory, wherever a stuck select lands them. A wrong read that is neither
; signature: there at all? An empty bus varies (PBCTL's bits 0-5: 8 pairs of reads
; or more of 16 differ; a PIA with a poor contact has a few: REGISTERS; bits 6-7 are
; its IRQ flags), or it reads $FF (an XL/XE's) or $D3, the address's high byte (a
; 400/800's): a PIA that answers has just been written $00 or $04.
.macro RT_PIA
	P_PIAF pi_x,pi_x,pi_b,RS_OK,RS_PIA_SELECT,RS_PIA_REGS
pi_b	ldx #16
	ldy #0
pi_1	lda PBCTL
	eor PBCTL
	and #$3F
	beq pi_2
	iny
pi_2	dex
	bne pi_1
	cpy #8
	bcs pi_n
	ldy #RS_PIA_REGS
	lda PBCTL
	cmp #$FF
	beq pi_n
	cmp #$D3
	bne pi_x
pi_n	ldy #RS_PIA_GONE
pi_x
.endm

; RT_ANTIC: VCOUNT alone: it reaches the frame's top and wraps.
.macro RT_ANTIC
	P_ANTIC at_b
	ldy #RS_OK
	beq at_x		; (always)
at_b	ldy #RS_ANTIC_VCOUNT
at_x
.endm

; WAITFR n: n frames (VCOUNT through 0 n times), VCOUNT read every second line,
; 256 tries a frame. Uses A, X, Y.
.macro WAITFR
	ldx #:1
wf_f	NOTEK
	ldy #0			; (Z set: the first read at once)
	beq wf_0
wf_1	sta WSYNC
	sta WSYNC
wf_0	lda VCOUNT
	beq wf_2
	dey
	bne wf_1
	beq wf_e		; (the frame's tries over)
wf_2	sta WSYNC		; on past 0
	sta WSYNC
	lda VCOUNT
	bne wf_e
	dey
	bne wf_2
wf_e	dex
	bne wf_f
.endm

; RT_GTIA: its PAL flag agrees with the frame ANTIC makes (VCOUNT's top), and
; player 0 over the page's names (HPOS 100 is column 13: the title's and the
; keys' letters) sets its playfield collision, which HITCLR clears. Both need
; ANTIC: with it bad GTIA isn't judged. First, with no ANTIC in it: is it there? The
; collision registers' bits 4-7 always read 0 (the Altirra manual), and no bus
; without a GTIA gives that four times running: an XL/XE's reads $FF, a 400/800's
; $D0 or anything.
.macro RT_GTIA
	ldx #4
gt_t	lda P0PF
	ora M0PF
	and #$F0
	beq gt_u
	ldy #RS_GTIA_GONE
	jmp gt_x
gt_u	dex
	bne gt_t
	P_ANTIC gt_s
	lda PAL
	and #$0E
	beq gt_p
	cmp #$0E
	bne gt_f
	cpy #130		; NTSC
	beq gt_c
gt_f	ldy #RS_GTIA_PAL
	jmp gt_x
gt_s	ldy #RS_CANT
	jmp gt_x
gt_p	cpy #155		; PAL
	bne gt_f
gt_c	FINDST gt_m,gt_m,gt_m	; (the store's page is up: the same letters there)
	PAGEDL dlx
	lda #$22
	sta DMACTL
gt_m
	lda #0			; player 0 written directly, normal width
	sta GRACTL
	sta SIZEP0
	lda #100
	sta HPOSP0
	sta HITCLR
	lda #$FF
	sta GRAFP0
	WAITFR 2
	lda P0PF
	beq gt_b
	lda #0
	sta GRAFP0
	sta HITCLR
	WAITFR 2
	ldy #RS_OK
	lda P0PF
	beq gt_x
gt_b	ldy #RS_GTIA_COLL
	lda #0
	sta GRAFP0
gt_x
.endm

; RT_POKEY: by part, the parts in Y (1 RANDOM, 2 timer 1, 4 timer 2, 8 timers
; 3+4), then the result by them:
;   - P_POKEY0 (RANDOM $FF with SKCTL 0) fails: not there, nothing else asked
;     (a varying bus passes the rest by chance).
;   - P_TIMER (timers 3+4) fails: 8.
;   - RANDOM gives one value on 16 reads: 1.
;   - Timer 1 (AUDF1 10 at 64 kHz, 308 cycles; STIMER before IRQEN, so an old
;     count can't latch the bit) isn't up in 256 turns of 13 cycles, counted
;     by the CPU so ANTIC has no part in it: 2.
;   - P_TIMER2 fails: 4.
; RANDOM and timers 2 and 3+4 all dead is not there: an XL/XE's empty bus.
; It takes IRQEN, whose key latch keeps a key for the page (page.asm's KEYS: SPACE, T, F): one in it
; before, or down when it gets it back, is noted in store 1.
.macro RT_POKEY
	bit IRQST
	bvs cp_a
	KSPACE
cp_a
	P_POKEY0 cp_nt
	ldy #0
	P_TIMER cp_4
	jmp cp_r0
cp_4	ldy #8
cp_r0	ldx RANDOM
	lda #16
cp_r	cpx RANDOM
	bne cp_t
	sec
	sbc #1
	bne cp_r
	iny
cp_t	lda #0
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	sta STIMER
	lda #1
	sta IRQEN
	ldx #0
cp_w	nop
	nop
	nop
	nop
	dex
	bne cp_w
	lda IRQST
	and #1
	beq cp_2
	iny
	iny
cp_2	P_TIMER2 cp_2b
	jmp cp_l
cp_2b	tya
	ora #4
	tay
cp_l	lda r_pok,y
	tay
	bpl cp_x		; (always)
r_pok	dta RS_OK,RS_POKEY_P01,RS_POKEY_P02,RS_POKEY_P03
	dta RS_POKEY_P04,RS_POKEY_P05,RS_POKEY_P06,RS_POKEY_P07
	dta RS_POKEY_P08,RS_POKEY_P09,RS_POKEY_P10,RS_POKEY_P11
	dta RS_POKEY_P12,RS_POKEY_GONE,RS_POKEY_P14,RS_POKEY_GONE
cp_nt	ldy #RS_POKEY_GONE
cp_x	lda #0
	sta IRQEN
	lda #$40
	sta IRQEN
	lda SKSTAT
	and #4
	bne cp_z
	KSPACE
cp_z
.endm

; KSPACE: the last key, noted (SB_KS).
.macro KSPACE
	lda KBCODE
	and #$3F
	sta.w $0400+SB_KS
.endm

	icl 'osmac.asm'		; (OSREAD, OSFIND, OSSAME, OSONE)

; OSPAIR row, address, other row, its address: a 400/800's $E000 or $F000 chip: one of
; its known ones: OK, its name (but WRONG SET when it is one of Atari's and the other
; socket holds another Atari set's; whatever else is there is the other row's to
; say); one that belongs in the other socket: SWAPPED; else UNKNOWN.
.macro OSPAIR
	OSREAD :1,:2,16,0
	OSFIND :1,op_k
	OSFIND :3,op_s
op_u	ldy #RS_:1_UNKNOWN
	jmp os_x
op_s	txa
	clc
	adc #RS_:1_SWAP0
	tay
	jmp os_x
op_k	OSSAME :1,:2,16,op_u
	txa
	tay			; r = k
	cpy #OSATARI
	bcc *+5
	jmp os_x
	OSSUM :4,16		; the other socket's: the same set's?
	cmp os_:3_2,y
	beq os_x
	ldx #OSATARI-1
op_1	cmp os_:3_2,x
	beq op_w
	dex
	bpl op_1
	bmi os_x		; (always)
op_w	tya
	clc
	adc #RS_:1_WSET0
	tay
os_x	jmp os_z
	icl 'ostab.asm'
	icl 'crc8tab.asm'
os_z
.endm
.macro RT_OE0
	OSPAIR OE0,$E000,OF0,$F000
.endm
.macro RT_OF0
	OSPAIR OF0,$F000,OE0,$E000
.endm

.macro RT_OD8
	OSONE OD8,$D800,8,0
.endm

; RT_XOS: the XL/XE's OS: its lines leave no room for its test, which has a bank of
; its own (xosbank.asm) and comes back with the line's index, by RA_LINE.
.macro RT_XOS
	ldx #XOSBK
	jmp XBANK
.endm

; RT_SELF: the self-test, 2K of the OS chip at $5000 while port B bit 7 is low. Port B
; only with the PIA proved, its latch before its direction, bit 7 alone an output; back
; to $FF on every way out, then all inputs and the direction register selected, as the
; round left it: the next probe's first write then can't reach the latch. A blank one ($FF:
; the last known), an empty bus (no RAM there either) and RAM still there (it keeps a
; byte): it never came in; NONE, no fault, with an OS that has
; none (OSBLANK: a byte that tells those in roms.txt).
.macro RT_SELF
	P_PIAF se_1,se_c,se_c
se_c	ldy #RS_CANT
	jmp se_x
se_1	lda #$3C
	sta PBCTL
	lda #$7F
	sta PORTB
	lda #$38
	sta PBCTL
	lda #$80
	sta DDRB
	OSCRC $5000,8
	tay
	OSSUM $5000,8
	OSFIND SELF,se_k
	cpy #OSFL_SELF
	beq se_g
	lda $5000
	eor #$FF
	sta $5000
	cmp $5000
	bne se_u
se_g	jmp se_n
se_u	ldy #RS_SELF_UNKNOWN
	jmp se_o
se_k	OSSAME SELF,$5000,8,se_u
	ldy #RS_OK
	cpx #OSN_SELF-1
	bne se_o
se_n	lda #$3C		; no self-test: right where bit 7 is a bank's (Newell's 4 MB: common/pbtwo.asm's question, with no RAM to keep
	sta PBCTL		; a byte in): $5000 with bit 7 high turned over through bit 7 low, which keeps that (an empty bus doesn't), and still what
	lda #$FF		; it was: NONE
	sta PORTB
	ldx $5000
	lda #$7F
	sta PORTB
	txa
	eor #$FF
	sta $5000
	cmp $5000
	bne se_g2
	lda #$FF
	sta PORTB
	ldy #RS_NONE
	cpx $5000
	beq se_o
se_g2	ldy #RS_SELF_GONE
	lda OSBLANK
	cmp #OSBLANKV
	bne se_o
	ldy #RS_NONE
se_o	lda #$3C
	sta PBCTL
	lda #$FF
	sta PORTB
	lda #$38
	sta PBCTL
	lda #0
	sta DDRB
se_x	jmp os_z
	icl 'ostab.asm'
	icl 'crc8tab.asm'
os_z
.endm

; RT_MMU: an XL/XE's MMU: port B's bits really switch the OS, the self-test, BASIC and an XEGS's game out and in,
; RAM beneath each: common/mmu.asm, the one test, the RAM test's too (Mike, 2026-12-28: "MMU test should be part
; of deadtest but not cause it to halt": its line, its words, and the round goes on). BASIC is under this
; cartridge, so the test runs as a copy in RAM, with page zero and a stack: only when the store is bank 1's, which
; RFIND proved this round, page zero, the stack and page 2 (the copy's, under the store) with it: the one JSR of
; the rows (S is free in a row's test). Else CAN'T TEST: BANK 1 BAD (no store at all too: the bank is bad), and
; with the PIA bad CAN'T TEST: PIA BAD (no port B). Port B as RT_SELF has it: its latch $FF before its direction,
; all eight outputs for the test (pulled up before, driven high now: no pin moves), then inputs and the direction
; register selected again, as the round left it. The banks' question (BANK SWITCH) uses one byte of bank 2,
; $7FFF: with that bank bad or not there it finds no mark, or the banks' own, and blames nothing wrongly. 100 ms on an
; XL/XE with no BASIC in (measured, cycle by cycle: two searches of 4K of RAM for a ROM's byte, the keys looked at a page: MMLOOK).
.macro RT_MMU
	P_PIAF mu_p,mu_c,mu_c
mu_c	ldy #RS_CANT
	jmp mu_x
mu_p	FIND1 $0400,mu_r
	ldy #RS_CANT+1
	jmp mu_x
mu_r	lda #$3C
	sta PBCTL
	lda #$FF
	sta PORTB
	sta MMZ			; (port B as it is: mmu.asm's MMM)
	lda #$38
	sta PBCTL
	lda #$FF
	sta DDRB
	lda #$3C
	sta PBCTL
	ldx #$FF
	txs
	jsr mm_go		; Y the result: the line's index
	lda #$38
	sta PBCTL
	lda #0
	sta DDRB
	jmp mu_x
	icl '../common/mmu.asm'
mu_x
.endm

; RT_RAM, the five RAM rows: ramrow.asm's banks, which come back with the line's index to
; the part that has it. (By RFIND's bank, which knows the
; one for the store there is.)
.macro RT_RAM
	ldy #4*[ROW-ROW_ZP]
	ldx #RAMBK+4
	lda #1
	jmp XBANK
.endm

; STPUT b: the line's r, a RAM row's bad bits and its colour into the store at b. (A RAM
; row's index is its mask, less its part's first; past RP_1 in part 0 a line with no bad bit.)
.macro STPUT
	tsx
	lda rl_r,x
	sta :1+SB_RES+ST_RES+ROW
	lda rl_c,x
	.if RFLEN		; a field: the line is red with any of its fields bad, and green
	cmp #RC_BAD		; with its last one's result if none is (black until then: pg_new)
	beq sp_c
	.if RFLAST
	lda :1+SB_COL+RLINE
	cmp #RC_BAD
	beq sp_n
	lda rl_c,x
	.else
	bne sp_n		; (always: a colour is never 0 here)
	.endif
	.endif
sp_c	sta :1+SB_COL+RLINE
sp_n
	.if [ROW>=ROW_ZP] .and [ROW<=ROW_B3]
	txa
	.if PART
	clc
	adc #[PART=1]*RP_1+[PART=2]*RP_2+[PART=3]*RP_3
	.else
	cmp #RP_1
	bcc *+4
	lda #0
	.endif
	sta :1+SB_RES+ST_MASK+ROW
	.endif
.endm

st_m	dta $A9,$3C,$E6,$51	; (store.asm's mark)

r_go
	.if PART=0
	tax
	.if ROW<ROWN
	beq rt_0
	dex
	beq r_go1
	dex
	beq r_go2
	dex
	.else
	dex
	dex
	dex
	.endif
	beq r_go3
	dex
	beq r_go4
	jmp rw_c
r_go3	jmp rw_b
r_go4	jmp rw_0
	.if ROW<ROWN
r_go1	jmp r_line
r_go2	jmp rw_1

; The row. One not on this machine's page (ROWOFF) goes on to the next. The border
; is the one working colour while its test runs.
rt_0	MACH
	cmp #ROWOFF
	bne rt_1
	jmp r_put
rt_1	ROWTEST
	.endif
	.endif

	.if ROW<ROWN
r_line	tya			; the line's index
	tax
	txs
	FINDST rl_s0,rl_s1,rl_s2
	jmp r_send
rl_s0	STPUT $0400
	jmp rl_t
rl_s1	STPUT $4000
	jmp rl_t
rl_s2	STPUT $8000
rl_t	ldy rl_pg,x		; (X the index)
	lda rl_lo,x
	tax
	PUTLINE r_lines,rl_end,RLINE,RFCOL,RFLEN+40*[RFLEN=0]
r_put
	.if ROW=ROWN-1		; every test is over
	TOPAGE PA_END		; (the store gone since: the next round)
	.endif
	jmp r_next

; No store from here to rs_x.
r_send	lda #RC_BAD		; (no bank is good: a fault, whatever this row's is)
	sta COLBK

; RSEND: the line out on the serial console, its 40 characters and CR LF (50 ms,
; the screen off). With no RAM there is no pointer: Y the line's page, asked for
; every character (a line is in one page), X its place there, to the $FF after it.
; (SEROUT with POKEY out goes nowhere.)
	CONON
	tsx
	ldy rl_pg,x
	lda rl_lo,x
	tax
rc_l	.rept [rl_end-1]/256-r_lines/256+1,#
	cpy #:1+r_lines/256
	bne *+8
	lda $100*:1+[r_lines&$FF00],x
	jmp rc_c
	.endr
rc_c	cmp #$FF
	beq rc_x
	clc
	adc #$20		; (a screen code, 0-63, as ASCII)
	CONBYTE
	inx
	jmp rc_l
rc_x	lda #13
	CONBYTE
	lda #10
	CONBYTE
	CONOFF

; RSHOW: the line in its place on the page, LOOK frames. With ANTIC bad there is
; no picture: words alone, but for ANTIC's own row (rs_v). (Asked here in every row,
; as nothing remembers it.)
; A frame: the list set below the screen; row 1's colour; then in the row above
; this one's, on its second scan line, ANTIC's pointer to the result's line, and
; in this row, on its second, to the rest of the list. So ANTIC has read each
; row's instruction (its first scan line) before the pointer moves.
	.if ROW=ROW_ANTIC
	P_ANTIC rs_v
	.else
	P_ANTIC rs_x
	.endif
	ldy #LOOK
rs_f	WAITVC 124
	PAGEDL dlx
	lda #$22
	sta DMACTL
	WAITVC 10
	WAITROW 0		; the verdict's: with no store always a fault
	lda #RC_BAD
	sta COLPF2
	.if RLINE>1		; (row 1's own: the pointer goes in this row, and
	WAITROW 1		; its colour comes with it)
	lda #RC_TEXT
	sta COLPF2
	.endif
	.if RLINE>2
	WAITVC 9+4*RLINE	; (WAITROW alone gives up after 25 lines)
	WAITROW [RLINE-1]	; (brackets: the macro multiplies the text it is given)
	.endif
	sta WSYNC
	tsx			; rl_dl + 4 * the index
	txa
	asl
	asl
	sta DLISTL
	txa
	and #$7F
	.rept 6
	lsr
	.endr
	clc
	adc #>rl_dl
	sta DLISTH
	WAITLAST RLINE
	tsx
	txa
	and #$7F
	tax
	lda rl_c,x
	sta WSYNC
	sta COLPF2
	sta WSYNC
	PAGEDL drx
	WAITROW [RLINE+1]
	lda #RC_TEXT
	sta COLPF2
; rs_k: the code's keys, each frame of the look (row 23 names them, and it is on the screen):
; the round's code again, which is bank 1's row's: back to that row (its test, its line, the
; code, its words, and on from there); in that row on to the code at once. Nothing is kept
; with no store, so: a key is POKEY's own latch, emptied as the look begins (one held then is
; no press), IRQST read as POKEY's own eight times (bit 6 low, 7, 5 and 4 high: an empty bus
; isn't) and T or F; SELECT, OPTION or a stick's down or up counts once none of them was down
; in the look's first 16 frames (S bit 7: one held or chattering, or a bus with no chip on it,
; never does; one bit for them all, there is no second). The sticks only where PACTL reads the
; $3C the round's start gave a PIA it had proved (bits 1-5) eight times running, and only one way
; of one stick by itself: a bad PIA's port never stops the console keys, nor passes for a stick.
; Eight, by the odds on a bus of pure noise: a read is $3C 1 time in 2^5 and the port one way 1 in
; 4, so n reads let 1 frame in 2^(5n+2) through, of the 2^31 in a year. (One read: 1 in 128, and
; two looks in three went back to bank 1: a round with no RAM and no PIA never came to its end.)
; With POKEY out the latch lets 1 frame in 2^38 through; with GTIA out the console keys 1 look
; in 2^32 (both of them up in all 16 first frames).
	cpy #LOOK
	bne rk_1
	lda #0
	sta IRQEN
	lda #$40
	sta IRQEN
rk_1	lda CONSOL
	and #6
	eor #6
	bne rk_d
	ldx #8
rk_4	lda PACTL
	and #$3E
	cmp #$3C
	bne rk_k
	dex
	bne rk_4
	lda PORTA		; (one way of one stick alone: a port that misreads gives more)
	and #$33
	eor #$33
	cmp #1
	beq rk_d
	cmp #2
	beq rk_d
	cmp #$10
	beq rk_d
	cmp #$20
	bne rk_k
rk_d	tsx
	cpy #LOOK-15
	bcc rk_2
	txa
	ora #$80
	tax
	txs
	bne rk_n		; (always)
rk_2	txa
	bpl rk_go
rk_k	bit IRQST
	bvs rk_n
	ldx #8
rk_3	lda IRQST
	and #$F0
	cmp #$B0
	bne rk_n
	dex
	bne rk_3
	stx IRQEN		; (the latch emptied: once a press)
	lda #$40
	sta IRQEN
	lda KBCODE
	and #$3F
	cmp #$2D
	beq rk_go
	cmp #$38
	bne rk_n
rk_go
	.if ROW=ROW_B1
	jmp rs_x
	.else
	ldx #ROWB+ROW_B1
	lda #RA_TEST
	jmp XBANK
	.endif
rk_n	dey
	beq rs_x
	jmp rs_f

; rs_v: VCOUNT bad says nothing of ANTIC's picture, but a page can't be turned aside
; without it. ANTIC's own row has a list with its bad line in it, which ANTIC runs by
; itself (no colours), so it is seen wherever ANTIC draws. About 3 s by the CPU's
; count (2.2 with no ANTIC, which takes no cycles).
	.if ROW=ROW_ANTIC
rs_v	tsx
	cpx #RS_ANTIC_VCOUNT	; (bad only now: words alone)
	bne rs_x
	PAGEDL dvx
	lda #RC_TEXT
	sta COLPF2
	lda #$22
	sta DMACTL
	ldy #12
	ldx #0
	sec
rs_w	lda #0
	sbc #1
	bne *-2
	dex
	bne rs_w
	dey
	bne rs_w
	.endif
rs_x	tsx			; shown: r for the words, in part 0
	txa
	and #$7F
	tax
	.if ROW=ROW_B1		; and before them the round's code, bank 1's: Y its count of short beeps,
	.if PART		; the lowest bad bit + 1 (the index is the mask, less this part's first;
	clc			; in part 0 the lines after the masks have no bit), none with every bit
	adc #[PART=1]*RP_1+[PART=2]*RP_2+[PART=3]*RP_3	; or no bit bad
	.else
	cmp #RP_1
	bcc *+4
	lda #0
	.endif
	ldy #0
	cmp #0
	beq rs_c
	cmp #$FF
	beq rs_c
	iny
	lsr
	bcc *-2
rs_c	tya
	asl
	asl
	asl
	asl
	tay
	.endif
	lda rl_r,x
	ora #$80
	tax
	txs
	.if ROW=ROW_B1
	ldx #TONEBK		; (code.asm: A 0 is bank 1's code; back by RA_SAY)
	lda #0
	.else
	ldx #ROWB+ROW
	lda #RA_SAY
	.endif
	jmp XBANK

; On to the next row, or after the last round again.
r_next
	.if ROW=ROWN-1
	ldx #DEADBK
	.else
	ldx #ROWB+ROW+1
	lda #RA_TEST
	.endif
	jmp XBANK
	.endif

	.if PART=0
; RSAY: the phrase (rows.asm's pw0, pw1 ...: a column a place, by r), on the TV,
; then again on the speaker, a word at a time: its number in A to the first word
; bank, which finds it and comes back here. The screen stays off all through. After each
; word the page's bank looks at the keys; with no store nothing can go on.
	.if ROW<ROWN
rw_1	lda #0
	sta DMACTL
	P_POKEYOUT rw_2		; out: the speaker's words alone
	ldy #ROW*16
	.endif
rw_0	tsx
	lda pw0-$80,x
rw_w	ldx #WORDB
	jmp XBANK
rw_c	tya
	and #7			; the next place's word, 0 after the last (and
	tsx			; none after the last column)
	.rept PWN-1,#+1
	cmp #:1-1
	bne *+8
	lda pw:1-$80,x
	jmp rw_n
	.endr
	lda #0
rw_n	beq rw_p
	iny			; (only now: 7 + 1 would carry into the pass)
	bne rw_w		; (always)
rw_p	tya
	and #8
	bne rw_x
rw_2	ldy #ROW*16+8
	jmp rw_0
rw_b	TOPAGE PA_WORD
	jmp rw_c
rw_x
	.if ROW<ROWN
	ldy #ROW		; the phrase is over
	.else
	tsx			; (the two verdicts' bank: ROWN + r, the page's number for the one said)
	txa
	clc
	adc #[ROW-$80]&$FF
	tay
	.endif
	TOPAGE PA_OVER
	jmp r_next
	.if ROW>=ROWN
r_next	ldx #DEADBK		; (the store gone while it was said: the next round)
	jmp XBANK
	.endif
	.endif

r_end
	.if ROW<ROWN
	.if *>FONTAT
	.error "row.asm: the row's code runs into its font"
	.endif
	org FONTAT
	DFONT
r_id	:256 dta #		; r_id[n] = n: a compare with Y
	.if [r_id&$FF] .or [*>$BF00]
	.error "row.asm: r_id"
	.endif
	.endif
