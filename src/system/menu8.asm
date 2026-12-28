; ---------------------------------------------------------------------------
; The old menu and results page, the 16K system tape's and the boot disk's until they go on the board (menu.asm,
; the cartridge's and the 32K tape's): every test on the tape with its state, then
; the results. SPACE, START or a stick's right runs the highlighted
; line, SELECT or down moves down, OPTION or up moves up (rdfn's KD_RUN);
; keys 0-9 run that line. After a test
; it comes back here with the next one highlighted, so START, START...
; walks the tests forward. It waits as long as it takes: no timeouts.
MNT	= BSS+$F3		; tests on the tape
	.ifdef RAMAGAIN		; the first test's row: under the RAM line (0)
MROW0	= 5
	.else
MROW0	= 4
	.endif

	.ifdef MENUCODE		; (the boot disk: only in the menu's piece)
menu	lda #0
	sta MMODE
	lda #C_BLACK		; a steady border, whatever the last test left
	sta COLBK
				; (no release wait after the screen: the one
	jsr waitrel		; before it, which primes the sticks; a short tap
	lda #0			; as it shows is taken: the three-ways plan's
	sta IRQEN		; ruling T2-4; POKEY's key latch cleared and on)
	lda #$40
	sta IRQEN
	jsr mdraw
mn_rel
				; NOIN (INOK: no input left, F1 per wait, the
	lda INOK		; flow-first plan's Task 17): the highlighted
	and #7			; line runs, as START: after each test the next,
	bne mn_lp		; so the tests run in order, then the results
	jmp mgo
mn_lp	jsr vsync
	ldx #KD_RUN		; run: SPACE, START, right; down: SELECT, down;
	jsr rdfn		; up: OPTION, up (the three-ways plan; X, S, left:
	and #7			; nothing)
	bne mn_con
	lda INOK		; (the digits: the keyboard, INOK bit 0)
	lsr
	bcc mn_lp
	lda SKSTAT		; a key: 1-7 runs that test
	and #4
	bne mn_lp
	lda KBCODE
	and #$3F
	.ifdef RAMAGAIN
	cmp #$32		; 0: the RAM test again (the 32k+ tape: tape 1's
	bne mn_n0		; code is still here, intact; it comes back here)
	jsr waitrel
	jmp ramrun
mn_n0
	.endif
	cmp #$35		; 8: the results
	bne mn_n8
	ldx MNT
	stx MSEL
	jmp mgo
mn_n8
	.ifdef LONGT
	cmp #$30		; 9: the long memory test
	bne mn_n9
	jsr waitrel
	jmp golong
mn_n9
	.endif
	ldx #6
mn_dig	cmp kdigit,x
	beq mn_d
	dex
	bpl mn_dig
	bmi mn_lp
mn_d	inx			; test number X: its line, if it is on the tape
	txa
	ldx MNT
mn_fd	dex
	bmi mn_lp
	cmp ttests,x
	bne mn_fd
	stx MSEL
	jmp mgo
mn_con	lsr
	bcs mgo			; START
	lsr
	bcc mn_up
	ldx MNT			; SELECT: down (the last line is MNT, the
	.ifdef RAMAGAIN		; results; then the long memory test and the RAM
	inx			; test, where the tape has them), round to the top
	.endif
	.ifdef LONGT
	inx
	.endif
	stx MTMP
	ldx MSEL
	cpx MTMP
	inx
	bcc mn_set
	ldx #0
	beq mn_set
mn_up	ldx MSEL		; OPTION: up, round to the bottom
	dex
	bpl mn_set
	ldx MNT
	.ifdef RAMAGAIN
	inx
	.endif
	.ifdef LONGT
	inx
	.endif
mn_set	stx MSEL
	jsr mlines		; just the lines: no blanking, no flicker
				; (the move's press let go first)
	jsr waitrel
	jmp mn_rel

; mgo: run the highlighted line: a test or the results.
mgo	jsr waitrel
	lda #0			; (a pass goes on by itself again)
	sta ENDING
	lda MSEL
	cmp MNT
	bcc mr_t
	.ifdef RAMAGAIN
	sbc MNT			; (carry set) 0: the results, then (the
	.ifdef LONGT		; cartridge) 1: the long memory test; last:
	cmp #1			; the RAM test
	bne mg_r
	jmp golong
mg_r	cmp #2
	.else
	cmp #1
	.endif
	bne mg_fin
	jmp ramrun
mg_fin
	.endif
	jmp final
mr_t	tax			; one test: its old result goes (a run after a
	ldy ttests,x		; fail must be able to pass), and its "ran" bit
	lda #0			; with it: left with X (tskip, which sets
	sta BADMASK,y		; neither) the test has no result, where the
	lda bitn-1,y		; old bit and the cleared result read as PASS
	eor #$FF		; on the menu and the results page (tend sets
	and MRUN		; the bit again when the test ends)
	sta MRUN
	txa
	asl
	sta TIDX
	jsr tnextv
	jmp (NEXTVEC)

	.ifdef RAMAGAIN
; ramrun: the RAM test again. It uses BADMASK 1-8 for its banks, so the
; tests' results (BADMASK 1-7) wait in STASH: the RAM stages leave BSS
; $E0-$F3 alone, and put them back on the way to the menu (KEEP).
ramrun	ldx #7
ra_st	lda BADMASK,x
	sta STASH-1,x
	dex
	bne ra_st
	inc KEEP
	jmp RAMAGAIN
	.endif

	.ifdef LONGT
; golong: the long memory test (it copies itself to RAM: 16K or more).
golong	lda RAMTOP
	cmp #$40
	bcs gl_ok
	jmp menu
gl_ok	jmp xmem
	.endif

; mdraw: the menu screen.
mdraw	jsr scr_on
	lda #<s_hmenu
	ldy #>s_hmenu
	jsr header
	lda #22			; the machine, or the board that it is (BOARDID's reads), at the left of the name's row (no
	ldx #0			; title line: it stood at the bar's right), and on the boot disk all its RAM (mtotal: the
	jsr at			; RAM piece counted every bank; the 16K system tape is a load of its own and has no count)
	BOARDID
	beq md_mm
	and #$10		; (its XL/XE map: 2; an 800's: 3)
	beq *+4
	lda #1
	adc #1			; (C set, BOARDID's match)
	bne md_mn		; (always)
md_mm	lda MACHINE
md_mn	tax
	lda mm_lo,x
	ldy mm_hi,x
	jsr puts
	.ifdef DISK
	jsr mtotal
	lda #0
	jsr putc
	jsr putdec
	lda #$2B		; K
	jsr putc
	.endif
	PRINT 18, 0, s_m1
				; (the three ways: the three-ways plan)
	PRINT 19, 0, s_m3
	PRINT 20, 0, s_m2
	.ifdef RAM8
	lda #15			; the bad chips' line, under the tests (rows
	jsr chipln		; 14-17 are free in every format)
	.endif
; mlines: the menu's lines, the highlighted one in inverse (over the old).
mlines	ldx #0
md_lp	stx CNT
	lda #0			; the highlighted line in inverse
	cpx MSEL
	bne md_inv
	lda #$80
md_inv	sta INV
	txa
	clc
	adc #MROW0
	ldx #0
	jsr at
	lda #0
	jsr putc
	ldx CNT
	lda ttests,x
	beq md_res
	asl
	tax
	lda tnames-2,x
	ldy tnames-1,x
	jsr puts
	lda CNT			; its state at column 20
	clc
	adc #MROW0
	ldx #20
	jsr at
	ldx CNT
	ldy ttests,x
	lda bitn-1,y
	and MRUN
	bne md_ran
	.ifdef NEEDNT		; (not run: NOT TESTED with its part where that
	tya			; is out, putnr: the flow-first plan's Task 18)
	tax
	jsr putnr
	.else
	lda #<s_notrun
	ldy #>s_notrun
	jsr puts
	.endif
	jmp md_nx
md_ran	lda BADMASK,y
	bne md_f
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	jmp md_nx
md_f	pha
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	pla
	jsr putitems
md_nx	ldx CNT
	inx
	bne md_lp
md_res	lda #<s_mres		; then the results (the row and its
	ldy #>s_mres		; highlight are set: this is line MNT)
	jsr puts
	.ifdef LONGT		; the cartridge: the long memory test, as key 9
	lda #0
	sta INV
	ldx MNT
	inx
	cpx MSEL
	bne md_l
	lda #$80
	sta INV
md_l	txa
	clc
	adc #MROW0
	ldx #0
	jsr at
	lda #0
	jsr putc
	lda #<s_mlong
	ldy #>s_mlong
	jsr puts
	lda #0
	sta INV
	lda RAMTOP
	cmp #$40
	bcs md_lx
	lda MNT
	clc
	adc #MROW0+1
	ldx #20
	jsr at
	lda #<s_m16
	ldy #>s_m16
	jsr puts
md_lx
	.endif
	.ifdef RAMAGAIN		; the 32k+ tape: the RAM test too, as key 0,
	lda #0			; with its result so far (test 8)
	sta INV
	ldx MNT
	inx
	.ifdef LONGT
	inx
	.endif
	cpx MSEL
	bne md_g
	lda #$80
	sta INV
md_g	lda #4			; (the top line; SELECT reaches it from the
	ldx #0			; bottom, OPTION from the first test)
	jsr at
	lda #0
	jsr putc
	lda #<s_mram
	ldy #>s_mram
	jsr puts
	lda #0
	sta INV
	lda #4
	ldx #20
	jsr at
	.ifdef SKIPKEY
	lda SKIPRAM
	beq md_gr
	lda #<s_skipd
	ldy #>s_skipd
	jsr puts
	jmp md_gx
md_gr
	.endif
	lda BADMASK+8
	bne md_gf
	.ifdef CARTSYS
	lda CARTIN		; no fault, but a cartridge hid 8K: not a pass
	beq md_ps
	lda #<s_cartway
	ldy #>s_cartway
	jsr puts
	jmp md_gx
md_ps
	.endif
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	jmp md_gx
md_gf	pha
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	pla
	jsr putitems
md_gx
	.endif
	lda #0
	sta INV
	rts

kdigit	.byte $1F, $1E, $1A, $18, $1D, $1B, $33	; KBCODEs of 1-7
s_hmenu	dta d'MENU',$FF
s_m8	dta d'400/800',$FF
s_mx	dta d'XL/XE',$FF
s_mix	dta d'INCOGNITO',$FF
s_mi8	dta d'800 INCOGNITO',$FF
mm_lo	.byte <s_m8,<s_mx,<s_mix,<s_mi8
mm_hi	.byte >s_m8,>s_mx,>s_mix,>s_mi8
	.endif			; (results uses it too; here, as it always was)
s_notrun dta d'-',$FF
	.ifdef MENUCODE
s_mres	dta d'8 RESULTS AND THE FINAL CODE',$FF
				; (the stick's arrows: defs.asm's AR_*)
s_m1	dta d'SPACE/START/',AR_RT,d'=RUN',$FF
s_m3	dta d'SELECT/',AR_DN,d'=DOWN  OPTION/',AR_UP,d'=UP',$FF
	.ifdef LONGT
s_m2	dta d'OR PRESS 0-9 FOR THAT LINE',$FF
s_mram	dta d'0 RAM',$FF
s_mlong	dta d'9 LONG RAM TEST',$FF
s_m16	dta d'NEEDS 16K',$FF
	.elseif .def RAMAGAIN
s_m2	dta d'OR PRESS 0-8 FOR THAT LINE',$FF
s_mram	dta d'0 RAM',$FF
	.else
s_m2	dta d'OR PRESS 1-8 FOR THAT LINE',$FF
	.endif
	.endif

	.ifdef RESPAGE
; results: every test on the tape, PASS or FAIL and its items, then the ROM
; names if test 1 ran. (RAM8: line 0 is the RAM's own result; the bad chips
; have row 12, under the tests: chipln.)
	.ifdef RAM8		; the first test's row: under the RAM line (0)
RZROW0	= 5
	.else
RZROW0	= 4
	.endif
results	jsr scr_on
	lda #<s_hres
	ldy #>s_hres
	jsr header
	ldx #0
rz_lp	stx CNT
	lda ttests,x
	beq rz_end
	txa
	clc
	adc #RZROW0
	ldx #0
	jsr at
	ldx CNT
	lda ttests,x
	asl
	tax
	lda tnames-2,x
	ldy tnames-1,x
	jsr puts
	lda CNT
	clc
	adc #RZROW0
	ldx #18			; status at column 18
	jsr at
	ldx CNT
	ldy ttests,x
	.ifdef MENU
	lda bitn-1,y		; not run (from the menu)
	and MRUN
	bne rz_ran
	.ifdef NEEDNT		; (NOT TESTED with its part where that is out,
	tya			; putnr: the flow-first plan's Task 18)
	tax
	jsr putnr
	.else
	lda #<s_notrun
	ldy #>s_notrun
	jsr puts
	.endif
	jmp rz_n
rz_ran
	.endif
	lda BADMASK,y
	bne rz_f
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	jmp rz_n
rz_f	pha
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	pla
	jsr putitems
rz_n	ldx CNT
	inx
	bne rz_lp
rz_end	.ifdef RAM8
	lda #4			; the 32k+ tape: RAM from stages 1-2, as test 0,
	ldx #0			; on top
	jsr at
	lda #<s_t8
	ldy #>s_t8
	jsr puts
	lda #4
	ldx #18
	jsr at
	.ifdef SKIPKEY
	lda SKIPRAM
	beq rz_rr
	lda #<s_skipd
	ldy #>s_skipd
	jsr puts
	jmp rz_rd
rz_rr
	.endif
	lda BADMASK+8
	bne rz_rf
	.ifdef CARTSYS
	lda CARTIN		; no fault, but a cartridge hid 8K: not a pass
	beq rz_ps
	lda #<s_cartway
	ldy #>s_cartway
	jsr puts
	jmp rz_rd
rz_ps
	.endif
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	jmp rz_rd
rz_rf	pha
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	pla
	jsr putitems
rz_rd	lda #12			; the bad chips' line, the row free under the tests
	jsr chipln
	inc CNT
	.endif
	.ifdef ROMLINES		; (the old test 1's ROM lines, or the boot disk's results
	lda CNT			; piece's copy of them: system/main.asm)
	clc
	adc #5
	jsr rominfo
	.endif
	PRINT 18, 0, s_items2
				; back to the menu, the tones, the flash: the
	PRINT 22, 0, s_toggle3	; three ways (the three-ways plan)
	PRINT 23, 0, s_tfl
	rts
s_items2 dta d'NUMBERS AFTER FAIL = FAILED ITEMS',$FF
s_hres	dta d'RESULTS',$FF
	.endif

	.if [.def RAM8] .and [[.def MENUCODE] .or [.def RESPAGE]]
; chipln: the chips BAD in DTRES, on row A, a line of their own on the menu and
; on the results page, no test's (Mike, 2026-12-23, 2026-12-24); none, no line.
; Uses A, X, Y.
chipln	pha
	ldx #$FF
	jsr nchip
	pla
	bcs cl_x
	ldx #0
	jsr at
	lda #<s_chips
	ldy #>s_chips
	jsr puts
	ldx #$FF
	jsr nchip
cl_lp	lda cl_lo,x
	ldy cl_hi,x
	jsr puts		; (keeps X)
	jsr nchip
	bcc cl_lp
cl_x	rts
cl_lo	.byte <s_antic, <s_gtia, <s_pokey, <s_pia
cl_hi	.byte >s_antic, >s_gtia, >s_pokey, >s_pia
s_chips	dta d'BAD CHIPS        ',$FF	; (the result's column, 18, after each name's blank)
s_antic	dta d' ANTIC',$FF
s_gtia	dta d' GTIA',$FF
s_pokey	dta d' POKEY',$FF
s_pia	dta d' PIA',$FF
	.endif

