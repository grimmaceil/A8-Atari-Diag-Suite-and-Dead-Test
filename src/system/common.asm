; System tapes, shared code: the test list, the per-test result flow, frame
; sync, yes/no answers, the test-result screen and the tape's results.
;
; Each test leaves its failed items in BADMASK[test] (item n = bit n-1). A
; test ends with jmp tend; the tape's tlist says what comes next. Only the
; ROMs (test 1) and the RAM (index 8, shown as test 0) get a beep code
; (report.asm, SYSCODES); the other tests' results are on the screen.

; The system tapes run no RAM tests, so their data lives in the first-error
; arrays ($70-$CF of the BSS page), which only merr writes. (qscr uses ECNTLO.)
TEST	= BSS+$E0		; current test, 1-7
NEXTVEC	= BSS+$E1		; 2: where the test flow goes on to
STASH	= BSS+$E3		; 8: BADMASK 1-8 while one test's code plays (menu.asm's own bytes, with BMENU)
KEEP	= BSS+$EB		; nonzero: the RAM test runs again from the menu (the old one: STASH holds the tests' results)
TIDX	= BSS+$ED		; next tlist entry, times 2
MRUN	= BSS+$F0		; tests run so far, bit per test number
T3D	= $A0			; 96 bytes of test data, in zero page ($A0-$FF:
				; nothing else uses it once the boot is over, and
				; each instruction that uses it is a byte shorter):
NPORT	= T3D+$02		; joystick ports on this machine (paddles: twice)
				; $03-$1F: test 1's results (kept for the summary)
T1NOT	= T3D+$1C		; test 1 on the board (t_rom.asm): nonzero, no fault but not all
				; tested; all of it on the cartridge
	.ifdef T1RES		; the boot disk's CONSOLE piece: test 1's result is
ROMHAVE	= T3D+$17		; here (the three-ways plan's Task 7: the ROM piece,
RH_NJ	= $80			; which ran it and left its page on the screen, had
RH_NT	= $40			; no room for a result's reads by INOK), with
RH_SK	= $01			; t_rom8.asm's ROMHAVE and its bits, which tresult
RH_NP	= $20			; and tline go by (the ROM piece's, NOXLREPL's
RAMRULE	= 1			; place: build.py's t1_same stops the build if the
T1PART	= 1			; pieces' differ), and its RAMRULE and T1PART (the
	.endif			; RAM test in this load: a result NOT JUDGED)
	.if [.def BMENU] .and [.not .def IN_BOARD]
	icl '../../build/board.asm'	; (its numbers alone: tend's)
	.endif
TSCR	= T3D+$20		; $20-$5F: scratch, each test its own use

	.ifdef NEEDTRUN		; (the boot disk: only in the menu's piece)
; trun: from the boot, the first test on the list.
trun	jsr tinit
	lda #0
	sta TIDX
	.ifdef MENU
	sta MMODE
	sta MSEL		; the first test's line
	lda DISPOK		; no picture: no menu, all of them in order
	beq tst_all
	.ifdef RAM8		; at power on, after the RAM test: the ROM test,
	lda KEEP		; then the menu. The RAM test run from the menu
	bne tst_mn		; (KEEP): back to the menu
	jmp mgo
tst_mn	lda #0
	sta KEEP
	.endif
	jmp menu
tst_all	inc MMODE
	.endif
	jsr tnextv
	jmp (NEXTVEC)
	.endif

	.ifndef MENUBANK
; tinit: what the tests need to know about the machine and the tape.
tinit	lda #2			; ports: 4 on the 400/800, 2 on the XL/XE
	ldx MACHINE
	bne tst_xl
	lda #4
tst_xl	sta NPORT
	.if [.def MENU] .and [.not .def BMENU]
	ldx #0			; MNT: the tests on the tape
tst_n	lda ttests,x
	beq tst_nt
	inx
	bne tst_n
tst_nt	stx MNT
	.endif
	rts
	.endif

	.ifndef NOTESTS		; (the menu's bank and the boot disk's results
				; piece run no test)
; tend: the end of a test: its result, then the next one on the list (from
; the menu: back to the menu, the next test highlighted). tendnr: the same,
; the test not counted as run (test 1 after a RAM fault: t_rom8.asm).
; T1OUT (the boot disk's ROM piece, the three-ways plan's Task 7): test 1's
; page stays on the screen and its result is the CONSOLE piece's (T1RES:
; loaded with XREQ XT1RES, its warm comes to tendnr with TEST, TIDX and
; MRUN as they are left here, in the results page); the ROM piece has no
; result's code at all (tresult, tshow, tline, partial; report.asm's pass).
tend	ldx TEST		; (run: its line says PASS or FAIL, not SKIPPED)
	lda bitn-1,x
	ora MRUN
	sta MRUN
; BMENU: tests 2 to 7 leave their row's result at DT_T (vars.asm), by the items that failed: none OK, one its
; own number, the first item's RS_BAD; more, MORE. A test left with X, its part out or not answered leaves what
; was there ($FF: never run). Test 1 leaves its own (t_rom.asm).
	.ifdef BMENU
	.ifdef CHAIN
	cpx #1
	beq tendnr
	.endif
	.ifndef WANT_ROM
TE_RES	= 1
	.elseif .def CHAIN
TE_RES	= 1
	.endif
	.ifdef TE_RES
	.ifdef WANT_POK		; (no POKEY: all of test 6 fails, and its line is CAN'T TEST)
	cpx #6
	bne te_p
	lda DT_POKEY
	sec
	sbc #RS_BAD
	bpl tendnr		; (30-127; $FF is not run, as in the menu)
te_p
	.endif
	lda BADMASK,x
	beq te_s		; (RS_OK)
	ldy #RS_BAD-1
te_b	iny
	lsr
	bcc te_b
	bne te_m
	tya
	bne te_s		; (always)
te_m	lda te_more-2,x
te_s	sta DT_T,x
	.endif
	.endif
tendnr
	.ifdef T1OUT
	lda #XT1RES
	jmp xgo
	.else
	jsr tnextv
	.ifdef MENU
	lda MMODE
	bne te_x
	inc MSEL		; the next test (after the last: the old menu's results)
	lda #<menu
	sta NEXTVEC
	lda #>menu
	sta NEXTVEC+1
te_x
	.endif
	jmp tresult
	.endif
	.ifdef TE_RES
te_more	.byte RS_KEYBOARD_MORE, RS_CONSOLE_MORE, RS_JOYSTICKS_MORE, RS_PADDLES_MORE, RS_SOUND_MORE, RS_PICTURE_MORE
	.endif

	.ifndef T1OUT		; (test 1 has no X)
; tskip: leave test TEST without a result (X): on to the next test
; when running them all (or without a menu), else back to the menu.
tskip
	.ifdef RAM8
	lda #0			; (the keyboard latch off: t_rom's xkey)
	sta IRQEN
	.endif
	jsr waitrel
	jsr tnextv
	.ifdef MENU
	lda MMODE
	bne tk_go
	jmp menu
tk_go
	.endif
	jmp (NEXTVEC)
	.endif
	.endif

	.ifndef MENU
; trestart: R at the end of a tape without a menu: its tests again from the
; first, with fresh results (no reloading after a slip). (With a menu a test
; is picked again there instead.)
trestart lda #0
	sta ENDING
	sta TIDX
	sta MRUN
	sta RETESTV+1		; (R again only at the end)
	ldx #7
trs_cl	sta BADMASK,x
	dex
	bne trs_cl
	jsr tnextv
	jmp (NEXTVEC)
	.endif

; tnextv: NEXTVEC = the next tlist entry.
tnextv	ldx TIDX
	lda tlist,x
	sta NEXTVEC
	lda tlist+1,x
	sta NEXTVEC+1
	inx
	inx
	stx TIDX
	rts

	.ifdef NEEDVS		; (main.asm: where something waits on frames)
; vsync: wait for the end of the picture, VCOUNT 112, once a frame, and give the rows their colour on
; the way (PAINT). Out of the last frame's end first, then to this one's; what follows has the 38
; lines (PAL: 88) to there and the 32 above row 0 before a row can miss its colour. Each side is counted:
; 256 tries of two lines out of the last frame's end, below's 256 lines twice to this one's. Then on, with
; NOCLK set: the frame clock is missing (ANTIC's VCOUNT stuck, or never reaching 112).
; Why twice: the MiSTer core stops the CPU, not ANTIC, while right Alt, its Atari key, is down. Up to 223 tries
; are spent before the stop, and after it the picture's end can be 224 lines away; NOCLK is for good, and no
; vsync paints a row after it.
; With NOCLK every frame is one the CPU counts (vs_cpu, about 30,900 cycles: an NTSC frame is 29,868, 262
; lines of 114), so every wait on frames, a test's, a question's, the
; menu's, keeps about its pace with VCOUNT stuck and with no ANTIC at all
; (where WSYNC holds nothing), and tframe is vsync: nothing fails for want
; of the clock (the flow-first plan's Task 18, review I11, on the
; cartridge; its Task 19 on every tape and disk, D3's FX3's BAREVC and
; CLKFAIL gone: a test failed with NO FRAME CLOCK, item 8, and the 8k input
; tape's old wait never ended).
; Uses A and Y (X kept on the stack).
vsync	txa
	pha
	lda NOCLK
	bne vs_cpu
	ldx #0			; out of the last frame's end: 256 tries
vs_1	lda VCOUNT
	cmp #112
	bcc vs_t
	sta WSYNC
	sta WSYNC
	dex
	bne vs_1
	beq vs_nc
vs_t	jsr below		; to this one's
	bcs vs_x
	jsr below
	bcs vs_x
vs_nc	lda #1			; a side ran out: no frame clock
	sta NOCLK
vs_x	pla
	tax
	rts
vs_cpu	lda #24			; 24 x (256 x 5 + 7) cycles (the bne crossing a
	ldx #0			; page: a cycle more a turn)
vs_c	dex
	bne vs_c
	sec
	sbc #1
	bne vs_c
	beq vs_x
	.endif

	.ifdef NEEDNC		; (the tests that time by frames, 2-5, and 6's
tframe	= vsync			; sampled "hello": a frame counted by the CPU with
	.endif			; no clock, never a fail)

	.ifdef NTTST		; (where a test can be NOT TESTED: 2-5, 7)
; tnoin: a test's wait, once a frame (the flow-first plan's Tasks 18, 19, F1 per
; wait): A the INOK bits whose inputs can end it, less what the test is
; testing. One of them trusted: C clear. None: NOIN, and C set once 256
; frames have gone (about 4 s, AUTON's count from the 0 waitrel left it),
; the wait over by itself.
tnoin	and INOK
	clc
	bne ti_x
	dec AUTON
	bne ti_x
	sec
ti_x	rts

; ntchk: test TEST's part out (ntpart): out of the test from any depth (S
; from the test's top, as each bank's warm sets it), no item and not counted
; as run (tendnr): its line says NOT TESTED and the part (tline), the notice
; plays (tresult's partial). After its page's title (tpage), so the screen
; says which test.
ntchk	ldx TEST
	jsr ntpart
	beq nk_x
	ldx #$FF
	txs
	jmp tendnr
nk_x	rts
	.endif
	.if [.def NEEDYN] .or [.def WANT_GTIA]	; (yesno's, test 7's gans)
; tnoans: a question nobody can answer (NOIN, F1 per wait: yesno's, test
; 7's gans): out of its test from any depth (S from the test's top again,
; as each bank's warm sets it), the keyboard latch off; an item it already
; found is its result (tend: test 6's timer with POKEY out, the flow-first
; plan's Task 18), else none, as X leaves it (tskip), the menu's line moved
; on as a test's end moves it (tend's; else the menu's NOIN ran the test
; again for ever: Task 17's review, C1), the next test, then the results.
tnoans	ldx #$FF
	txs
	lda #0
	sta IRQEN
	ldx TEST
	lda BADMASK,x
	beq tq_sk
	jmp tend
tq_sk
	.ifdef MENU		; (a tape without a menu: tskip goes on)
	lda MMODE
	bne tq_x
	inc MSEL
	.endif
tq_x	jmp tskip
	.endif

	.ifdef NEEDYN
; yesno: wait for the answer, as long as it takes. C set: yes (Y, START or
; a stick's right). C clear: no (N, SELECT or down): rdfn's KD_YN, so a
; dead keyboard or console can still answer. The
; border stays the working one.
; YNSND: the sound being asked about, repeated until the answer: 0 none,
; 1 POKEY voice YNV/2 (a scale, then noise: 1 s on, 0.2 s off), 2 the
; console speaker (0.7 s on, 0.5 s off). A key
; pressed while the speaker tone runs (the CPU is busy making it) still
; counts: POKEY latches it in IRQST.
YNSND	= BSS+$F4
YNV	= BSS+$F5		; POKEY voice times 2 (its AUDF/AUDC offset)
YNFRM	= BSS+$F6		; frame in the on/off cycle
; INOK (the flow-first plan's Tasks 17, 19): each input only while
; its group is trusted; with none (NOIN, F1 per wait) the sound plays three
; times (AUTON's count) and the question is not answered (tnoans): its test
; is left with no result, as X leaves it, and the menu's line moves on, as
; after a test; or, with an item it already found, with that (its Task 18:
; test 6's timer). INOKS (the three-ways plan): yes Y/START/right, no
; N/SELECT/down (rdfn's KD_YN), nothing else; a press while the speaker's
; tone keeps the CPU busy counts too: the tone in slices, rdfn between
; them into SLATCH (where delay keeps START). No release wait first: the
; callers wait before they print the question (a short tap as it shows is
; taken: the three-ways plan's ruling T2-4).
yesno	lda #0
	sta SLATCH
	sta AUTON		; (no count: NOIN sets it, below)
	sta IRQEN		; (POKEY's key latch cleared and on: rdfn; the
	lda #$40		; sticks primed by the callers' waitrel)
	sta IRQEN
	lda #0
	sta YNFRM
	lda INOK
	and #7
	bne yn_lp
	lda #3
	sta AUTON
yn_lp	lda YNFRM
	bne yn_s1
	jsr ynon
	jmp yn_f
yn_s1	cmp #60
	bne yn_f
	jsr ynoff
yn_f	jsr vsync
	.ifdef WANT_POK
	jsr ynnote
	.endif
	inc YNFRM
	lda YNFRM
	cmp #72
	bne yn_k
	lda #0
	sta YNFRM
				; NOIN: the third play done, not answered
	lda AUTON
	beq yn_k
	dec AUTON
	bne yn_k
	jsr ynoff
	jmp tnoans
yn_k
	ldx #KD_YN		; yes: Y, START, right; no: N, SELECT, down
	jsr rdfn
	ora SLATCH		; (or one in the speaker's tone: yo_spk)
	lsr
	bcs yn_yes
	lsr
	bcs yn_no
yn_n	jmp yn_lp
yn_no	clc
	bcc yn_x
yn_yes	sec
yn_x	php
	jsr ynoff
	lda #0
	sta IRQEN
	sta YNSND
	jsr waitrel
	plp
	rts

; ynon/ynoff: YNSND's sound on, off. The console speaker has no hardware
; tone: ynon makes 0.7 s of it then and there (WAITMS toggles the speaker).
ynon	lda YNSND
	beq yo_x
	.ifdef WANT_POK
	cmp #1
	bne yo_spk
	ldx YNV
	lda #AUD_ON
	sta AUDC1,x
	.else
	bne yo_spk
	.endif
yo_x	rts
yo_spk	lda #$08
	sta SPKMASK
	lda #7			; 0.7 s in seven slices, a look after each (the
	sta YNFRM		; CPU makes the tone: nothing else looks)
yo_sl	WAITMS 100
	ldx #KD_YN
	jsr rdfn
	ora SLATCH
	sta SLATCH
	dec YNFRM
	bne yo_sl
	lda #0
	sta SPKMASK
	lda #42			; that was the on time: on to the gap
	sta YNFRM
	rts
	.ifdef WANT_POK
; ynnote: a POKEY voice (YNSND 1) plays a rising scale, a note every 4
; frames (C5 to C6), not one pitch: a voice whose divider has a dead bit
; plays some of the notes wrong. Then, from frame 32 until it goes off (60),
; noise at the last note's rate.
ynnote	lda YNSND
	cmp #1
	bne yt_x
	ldx YNV
	lda YNFRM
	cmp #32
	bcc yt_n
	bne yt_x
	lda #AUD_NOISE
	sta AUDC1,x
	rts
yt_n	lsr
	lsr
	tay
	lda scale,y
	sta AUDF1,x
yt_x	rts
scale	.byte 60, 53, 47, 45, 40, 35, 31, 30
	.endif
ynoff
	.ifdef WANT_POK
	lda YNSND
	cmp #1
	bne yf_x
	ldx YNV
	lda #AUD_OFF
	sta AUDC1,x
	.endif
yf_x	rts
	.endif

	.if [.not .def NOTESTS] .and [.not .def T1OUT]	; (T1OUT: tend, above)
; tresult: the end of test TEST. A pass gives the charge and goes on after
; ~2 s. A fail: report.asm's doom and a steady red border, waiting for a
; go-on (SPACE, START or a stick's right); the ROM test plays its code too. Only
; this test's result is in BADMASK meanwhile, so no other test's code plays (BMENU: the others' are at DT_T; else
; they wait in STASH). Then the flow goes on at NEXTVEC.
; A tape without a menu: after its last test, straight to final (the end:
; its lines and its sound say it all, no pause before them).
tresult
	.ifndef MENU
	lda TIDX		; (tnextv has read final's entry, the last)
	cmp #ttests-tlist
	bne tr_nl
	jmp final
tr_nl
	.endif
	.ifdef BMENU
	jsr waitrel		; (test 1's skip is still down: report.asm's arm)
	.endif
	jsr tshow
	.ifdef BMENU
	lda NEXTVEC
	sta CONTVEC
	lda NEXTVEC+1
	sta CONTVEC+1
	.endif
	ldx TEST
	lda BADMASK,x
	bne tr_fail
	.if [.def WANT_ROM] .or [.def T1RES]
	cpx #1			; the ROMs: a pass waits too, to read the sums
	bne tr_ps
	stx ENDING		; (report.asm's pass: no going on by itself)
	stx NBANKS		; (one flash)
	lda #<tr_go
	sta CONTVEC
	lda #>tr_go
	sta CONTVEC+1
	.ifdef T1B
	lda T1NOT
	bne tr_pt
	jmp pass
tr_pt	jmp partial
	.else
	.ifdef T1PART		; (t_rom8.asm: RAMRULE, the RAM test in this load;
	lda ROMHAVE		; and the PIA, D3's FX9) not judged, the RAM not
	and #RH_NJ|RH_NT|RH_SK|RH_NP	; tested, the cartridge's count
	bne tr_pt		; skipped, or a part not checked (the PIA): at
	.endif			; best "not every test ran", yellow
	jmp pass
	.ifdef T1PART
tr_pt	jmp partial
	.endif
	.endif
tr_go	lda #0
	sta ENDING
	jmp (NEXTVEC)
tr_ps
	.endif
	.ifndef BMENU
	lda NEXTVEC
	sta CONTVEC
	lda NEXTVEC+1
	sta CONTVEC+1
	.endif
	.ifdef NTTST		; (tests 2-7) one ntchk left, not run: "not
	lda bitn-1,x		; complete", yellow and the notice (partial),
	and MRUN		; never the charge (the flow-first plan's Tasks
	bne tr_pp		; 18, 19)
	jmp partial
tr_pp
	.endif
	jmp pass
tr_fail
	.ifdef BMENU
	.ifdef CHAIN		; (in the cartridge's banks no other test's code can play)
	pha
	jsr mclr
	pla
	ldx TEST
	sta BADMASK,x
	.endif
	jmp report
	.else
	ldx #8
tf_st	lda BADMASK,x
	sta STASH-1,x
	cpx TEST
	beq tf_keep
	lda #0
	sta BADMASK,x
tf_keep	dex
	bne tf_st
	lda #<tr_back
	sta CONTVEC
	lda #>tr_back
	sta CONTVEC+1
	jmp report
tr_back	ldx #8
tf_rs	lda STASH-1,x
	sta BADMASK,x
	dex
	bne tf_rs
	jmp (NEXTVEC)
	.endif
	.endif

; tpage: a fresh page for test TEST, titled A/Y, and the working border.
tpage	ldx #C_WORK
	stx COLBK
	ldx DISPOK
	beq tp_x
	pha
	tya
	pha
	jsr scr_on
	pla
	tay
	pla
	jmp header
tp_x	rts

; tshow: the result lines of test TEST on rows 21-23 (the test's own screen
; stays above). Also scrtoggle's redraw. A tape without a menu, at its end
; (ENDING 2): every test's line and what to load next (tsend).
	.if [.def T1OUT] .or [.def MENUBANK]	; (no result here: the screen back, blank, for
redraw	= scr_on		; this piece's own sum's fault)
	.else
tshow
	.ifdef RESPAGE
	lda TEST		; 8: past the last test, the results
	cmp #8
	bne ts_t
	jmp results
ts_t
	.endif
	.ifdef T1B		; test 1's page is its own
	.if [.def ROM]		; (the cartridge's bank 1: its only test)
	jmp t1show
	.else
	ldx TEST
	dex
	bne ts_1
	jmp t1show
ts_1
	.endif
	.endif
	.if [.not .def T1B] .or [.not .def ROM]
	lda DISPOK
	beq ts_x
	lda SCRON
	bne ts_on
	jsr scr_on		; back from full-screen flashes: a plain page
ts_on	lda TEST		; (the name anew each time: on the boot disk this piece shows another's result, test 1's)
	asl
	tax
	lda tnames-2,x
	ldy tnames-1,x
	jsr header
	lda #23
	jsr clrrow
	lda #22
	jsr clrrow
	.ifndef MENU
	lda ENDING
	cmp #2
	beq tsend
	.endif
	lda #21			; (every result waits for a key: time to read it)
	jsr tline
				; the three ways (the three-ways plan): row 22 go
	lda #22			; on (one test from the menu: back to it), 23
	ldx #0			; the tones and the flash
	jsr at
	lda #<s_goon
	ldy #>s_goon
	.ifdef MENU
	ldx MMODE
	bne ts_ng
	lda #<s_toggle3
	ldy #>s_toggle3
ts_ng
	.endif
	jsr puts
	PRINT 23, 0, s_tfl
ts_x	rts

	.ifndef MENU
; tsend: the end of a tape without a menu: a line for each test on it (two
; at most: rows 21-22), then what to load next. Nothing to press. INOKS:
; the tests' lines over row 21's, what to load next, then the three ways
; of the test again (R/START/right: the three-ways plan's C3) on row 22
; and of the tones and the flash on row 23.
tsend	lda TEST
	pha
	ldx #0
te_lp	stx CNT
	lda ttests,x
	beq te_x
	sta TEST
	txa
	clc
	adc #21-NTT		; (NTT: tlist.asm's count of them)
	jsr tline
	ldx CNT
	inx
	bne te_lp
te_x	pla
	sta TEST
	lda #21
	jsr clrrow
	PRINT 21, 0, s_next
	PRINT 22, 0, s_rt
	PRINT 23, 0, s_tfl
	rts
	.endif

; tline: on row A, "TEST n PASS" or "TEST n FAIL, ITEMS 1 3" for test TEST
; (a tape without a menu: SKIPPED for one left with X). Tests 2-7 (INOKS):
; "TEST n NOT TESTED" for one its part kept from running (ntchk: not counted
; as run; putnr).
tline	pha
	jsr clrrow
	pla
	ldx #0
	jsr at
	lda #<s_test
	ldy #>s_test
	jsr puts
	lda TEST
	clc
	adc #$10
	jsr putc
	lda #0
	jsr putc
	ldx TEST
	.ifndef MENU
	lda bitn-1,x
	and MRUN
	bne tl_ran
	.ifdef NEEDNT		; (one ntchk left, its part out: NOT TESTED, else
	jsr ntpart		; left with X: the flow-first plan's Task 19)
	beq tl_sk
	jmp pn_nt
tl_sk
	.endif
	lda #<s_skipd
	ldy #>s_skipd
	jmp puts
tl_ran
	.elseif .def RAMRULE	; test 1 after a RAM fault, not counted as run
	lda bitn-1,x		; (t_rom8.asm): never PASS
	and MRUN
	bne tl_ran
	.ifdef NTTST		; (tests 2-7 here: one ntchk left, not run: NOT
	cpx #1			; TESTED, putnr; the flow-first plan's Task 19)
	bne tl_nr
	.endif
	lda #<s_nj
	ldy #>s_nj
	jmp puts
	.ifdef NTTST
tl_nr	jmp putnr
	.endif
tl_ran
	.elseif .def NEEDNT	; (tests 2-7: one ntchk left, not run)
	lda bitn-1,x
	and MRUN
	bne tl_ran
	jmp putnr
tl_ran
	.endif
	lda BADMASK,x
	bne tl_f
	lda #<s_pass
	ldy #>s_pass
	jmp puts
tl_f	pha
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	lda #<s_items
	ldy #>s_items
	jsr puts
	pla
	.endif
; putitems: the set bits of A as item numbers, " 1 3".
putitems sta MTMP
	ldx #0
pi_lp	lsr MTMP
	bcc pi_nx
	lda #0
	jsr putc
	txa
	clc
	adc #$11
	jsr putc
pi_nx	inx
	cpx #8
	bne pi_lp
	rts

redraw	= tshow			; scrtoggle's text screen
	.endif

; ---------------------------------------------------------------------------
	.if [.not .def XFINAL] .and [.not .def BMENU]
; final: past the last test: the results. A failed test: the doom, and a
; ROM or RAM fault's code (a chip BAD in DTRES is a fault too, nchip: the doom); all passed: the
; charge, twice, and green; none
; failed but not all ran (left with X or S, or not run from the menu):
; partial, yellow and the notice. With a menu: the results page, a press
; back to the menu. Without: the tape's lines on the last test's screen,
; and it stays: nothing to press.
final
	.ifdef MENU
	lda #8			; tshow, as redraw, shows the results from here
	sta TEST
	lda #0			; (no R: the menu picks a test again)
	sta RETESTV+1
	lda #<menu		; a key: back to the menu
	sta CONTVEC
	lda #>menu
	.else
	lda #<trestart		; R: the tape's tests again
	sta RETESTV
	lda #>trestart
	sta RETESTV+1
	lda #0			; (a key: the tones again)
	.endif
	sta CONTVEC+1
	lda #2			; the result stays up (2: a pass plays the charge
	sta ENDING		; twice; tshow: the end of a tape)
	ldx #0
fi_cnt	lda ttests,x
	beq fi_n
	inx
	bne fi_cnt
fi_n	stx NBANKS
	jsr tshow
fi_chk	ldx #8			; any failed test: the doom, and the codes of the
fi_lp	lda BADMASK,x		; ROMs and the RAM (report.asm)
	bne fi_bad
	dex
	bne fi_lp
	jsr nchip		; (X $FF) a chip BAD: a fault, never the charge
	bcc fi_bad
	ldx #0			; none failed: did every one run?
fi_rn	ldy ttests,x
	beq fi_all
	lda bitn-1,y
	and MRUN
	beq partial
	inx
	bne fi_rn
fi_all
	.ifdef SKIPKEY
	lda SKIPRAM		; (the RAM test, skipped with S)
	bne partial
	.endif
	.ifdef CARTSYS
	lda CARTIN		; (a cartridge hid 8K of the RAM: not all of it ran)
	bne partial
	.endif
	.ifdef ROMLINES		; (a part test 1 didn't check, the PIA: RH_NP,
	lda ROMHAVE		; D3's FX9)
	and #RH_NP
	bne partial
	.endif
	jmp pass		; all passed: the charge, twice
fi_bad	jmp report
	.endif

	.ifndef XFINAL		; partial: final's, and test 1's own result's
HASPART	= 1			; (tresult, RAMRULE), also where final is in
	.elseif .def T1OUT	; another piece (the boot disk's CONSOLE piece,
				; T1RES; not its ROM piece, T1OUT: no result
				; there); the cartridge's test banks and the boot
	.elseif .def RAMRULE	; disk's pieces too: a test NOT TESTED (tresult,
HASPART	= 1			; the flow-first plan's Tasks 18, 19)
	.elseif [.def NTTST] .or [.def T1B]	; (and test 1's NOT ALL TESTED)
HASPART	= 1
	.endif
	.ifdef HASPART
; partial: none failed, but not every test ran: "not complete", steady
; yellow and the notice (defs.asm's NOTICE: long, short, long), then it
; waits (a press: CONTVEC). NONOTE (build.py: no room for the notice in
; the tone table) or notcomplete.v16 (signals.txt's alternate): v0.16's
; one chirp (the start-up one: boot.asm) instead, NOTICE's other way.
partial
	.ifndef NONOTE
	.if SG_NOTCOMPLETE_V16=0
	.ifndef SHLIB		; (a one-load image's table is its first part's:
	.ifndef RPNOTE		; build.py's note_report checks it)
	.error "partial: NOTICE needs the notice in the tone table (report.asm's RPNOTE)"
	.endif
	.endif
	.endif
	.endif
	NOTICE
pt_lp	lda #50
	sta RCNT
	lda #C_YELLOW
	sta HOLDC
	NCALL RET1, hold
	lda HSEL		; T, SELECT or down: the notice again (as stage
	bne partial		; 2's notdone; row 23 offers TONES: Task 9b)
				; (NOIN, NOTICE's arm: no input left, three rounds
	lda AUTON		; and on by itself, as pass and report: the
	beq pt_lp		; flow-first plan's Task 17; each round with the
	dec AUTON		; notice again, as theirs play, but quiet, the
	bne pt_ag		; text on the screen: its Task 18, Task 17's M6)
	jmp (CONTVEC)
pt_ag	lda QUIET
	bne pt_lp
	NOTICET
	jmp pt_lp
	.endif

	.ifdef MENU
MSEL	= BSS+$EE		; the menu's line: the old one a ttests index; BMENU a test's key, 8 the end
MMODE	= BSS+$EF		; nonzero: running all of them in order (no
				; picture: no menu)
	.ifndef MENUBANK
s_toggle3 dta d'SPACE/START/',AR_RT,d'=MENU',$FF
	.endif
	.if [.def MENUPG] .or [[.def MENUCODE] .and [.def DISK]]
; mtotal: all the machine's RAM in K, in DVAL: the menu's, on the board (menu.asm's row 23) and the boot disk's older
; one (menu8.asm's row 22): the main RAM (RAMK), 64K with all four of Atari's banks, 16K a bank of an expansion
; (xr.asm's count at the start: X4, NXB). Uses A and X.
mtotal	lda NXB
	sta DVAL
	lda #0
	ldx #4
mt_x	asl DVAL
	rol
	dex
	bne mt_x
	sta DVAL+1
	lda X4
	cmp #4
	lda RAMK
	bcc *+4
	adc #63			; (C set)
	clc
	adc DVAL
	sta DVAL
	bcc *+5
	inc DVAL+1
	rts
	.endif
	.ifdef BMENU
	.ifdef MENUPG
	icl 'menu.asm'
	.endif
	.else
	icl 'menu8.asm'
	.endif
	.endif

; nchip: X = the next chip after X ($FF: the first) that is BAD in DTRES, in the
; codes' order, ANTIC, GTIA, POKEY, the PIA; C set: none. Uses A and Y. (Where the old final or chipln is, and report.asm's code for one.)
	.if [.def CHIPCK] .or [[.not .def BMENU] .and [[.not .def XFINAL] .or [[.def RAM8] .and [[.def MENUCODE] .or [.def RESPAGE]]]]]
nchip	inx
	cpx #4
	bcs nc_x
	ldy nc_row,x
	lda DTRES,y
	cmp #RS_BAD
	bcc nchip
	clc
nc_x	rts
nc_row	.byte DT_ANTIC-DTRES, DT_GTIA-DTRES, DT_POKEY-DTRES, DT_PIA-DTRES
	.endif

bitn	.byte 1, 2, 4, 8, 16, 32, 64, 128

	.ifdef NEEDNT
; ntpart: is test X's part out (the flow-first plan's Task 18)? Z clear (Y 1): it
; is; Z set (Y 0): the test can run. Each test's
; part by INOK (vars.asm; Task 17's): tests 2 and 5, the keyboard and the
; paddles' POT, POKEY's (bit 0), unless a key was held at the boot (bit 7:
; test 2 finds a stuck key, POKEY answers) or at the dead test's sample
; (INSTAT bit 4: POKEY answered at the boot); test 3, the console keys,
; GTIA's port (bit 1), unless one was held (bits 3-5; INSTAT bit 5); test 4, the sticks,
; the PIA (DTRES: a held stick leaves it OK, and test 4 finds it); test 7, the
; picture (DISPOK). Tests 1 and 6 none (POKEY's own test runs, and fails). Keeps X.
; NT7 (main.asm: test 7 alone, the boot disk's VIDEO piece and the 8K video
; tape): only test 7's part (the piece had no room for waitrel's bound,
; ruling T9b-1, with the other tests' tables it never asks).
ntpart
	.ifndef NT7
	cpx #4
	beq np_4
	cpx #7
	beq np_7
	lda ntin-1,x		; (1, 6: none)
	beq np_ok
	and INOK
	bne np_ok
	lda ntin-1,x		; held at the dead test's sample (INSTAT bits 4,
	and #3			; 5: its chip answered at the boot, the three-ways
	asl			; plan's Task 2b; let go since, it is dropped but
	asl			; not out): the test runs
	asl
	asl
	and INSTAT
	bne np_ok
np_out	ldy #1
	rts
np_4	lda DT_PIA
	cmp #RS_BAD
	bcs np_out
	bcc np_ok
	.endif
np_7	lda DISPOK
	.ifdef NT7
	bne np_ok
	ldy #1
	rts
	.else
	beq np_out
	.endif
np_ok	ldy #0
	rts
	.ifndef NT7
ntin	.byte 0, $81, $3A, 0, $81, 0	; 1-6: the group's bit and its held names
				; (test 3: START, SELECT, OPTION; not fire, ruling FR-2)
	.endif

; putnr: test X not run (the menu's line, the results page's; tline's for
; one ntchk left): NOT TESTED where its part is out (ntpart), else "-". Uses A, X, Y.
putnr
	.if [.def MENU] .and [.not .def BMENU]	; (else: called with the part out)
	jsr ntpart
	bne pn_nt
	lda #<s_notrun
	ldy #>s_notrun
	jmp puts
	.endif
pn_nt	lda #<s_ntst
	ldy #>s_ntst
	jmp puts
s_ntst	dta d'NOT TESTED',$FF
	.endif

	.ifdef WANT_GTIA	; (test 7)
; gans: the answer: A = 1 yes, 2 no, 0 none (Z set). (The caller's waitrel
; primes the sticks first.) 3, not
; answered: no input left, 256 frames (NOIN, tnoin: the flow-first plan's
; Tasks 18, 19), the caller's tnoans; yes Y/START/right, no N/SELECT/down
; (rdfn's KD_YN: the three-ways plan), each way while its chip answers.
gans	ldx #KD_YN
	jsr rdfn
	lsr
	bcs ga_y
	lsr
	bcs ga_n
	lda #7			; (no input left: NOIN)
	jsr tnoin
	bcs ga_u
	lda #0
	rts
ga_y	lda #1
	rts
ga_u	lda #3
	rts
ga_n	lda #2
	rts

; gwave: A = 0-63, a point on the wave -> A = 4 + 4 sin, 0-8. The table is
; a quarter of it (gqsin, 16 steps); the rest by symmetry: the second
; quarter backwards, the second half below the middle. Keeps X.
gwave	pha
	and #15
	tay
	pla
	pha
	and #16
	beq gw_q
	tya			; the second and fourth quarters: backwards
	eor #15
	tay
gw_q	pla
	and #32
	beq gw_up
	lda gqsin,y		; the second half: 4 - it
	eor #$FF
	clc
	adc #5
	rts
gw_up	lda gqsin,y		; the first half: 4 + it
	clc
	adc #4
	rts

gqsin	.byte 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4	; 4 sin, a quarter
				; (page 2 has it from column 1: 39 at most)
s_gq	dta d'LOOKS OK? Y/START/',AR_RT,d'=YES  N/SELECT/',AR_DN,d'=NO',$FF
	.endif


; tnames: the tests' names (a tape without a menu: only its own; the menu
; and the results page list them all; a boot disk piece with neither, only
; its own, as tshow's header needs: the flow-first plan's Task 19, room for
; INOK's reads in its pieces).
tnames	.word s_t1, s_t2, s_t3, s_tjoy, s_tpad, s_tpok, s_t7
	.ifdef WANT_ROM
s_t1	dta d'1 ROMS',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE] .or [.def T1RES]	; (T1RES: the piece with test 1's result names its screen)
s_t1	dta d'1 ROMS',$FF
	.else
s_t1	= 0
	.endif
	.ifdef WANT_KB
s_t2	dta d'2 KEYBOARD',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
s_t2	dta d'2 KEYBOARD',$FF
	.else
s_t2	= 0
	.endif
	.ifdef WANT_CON
s_t3	dta d'3 CONSOLE KEYS',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
s_t3	dta d'3 CONSOLE KEYS',$FF
	.else
s_t3	= 0
	.endif
	.ifdef WANT_JOY
s_tjoy	dta d'4 JOYSTICKS',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
s_tjoy	dta d'4 JOYSTICKS',$FF
	.else
s_tjoy	= 0
	.endif
	.ifdef WANT_PAD
s_tpad	dta d'5 PADDLES',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
s_tpad	dta d'5 PADDLES',$FF
	.else
s_tpad	= 0
	.endif
	.ifdef WANT_POK
s_tpok	dta d'6 POKEY',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
s_tpok	dta d'6 POKEY',$FF
	.else
s_tpok	= 0
	.endif
	.ifdef WANT_GTIA
s_t7	dta d'7 GTIA/ANTIC',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
s_t7	dta d'7 GTIA/ANTIC',$FF
	.else
s_t7	= 0
	.endif
	.if [.def RAM8] .and [.def RESPAGE]
s_t8	dta d'0 RAM, BANKS',$FF
	.endif
	.if [.not .def MENU] .or [[.def SKIPKEY] .and [[.def MENUCODE] .or [.def RESPAGE]]]
s_skipd	dta d'SKIPPED',$FF
	.endif
	.if [.def CARTSYS] .and [[.def MENUCODE] .or [.def RESPAGE]]
s_cartway dta d'CART IN WAY',$FF
	.endif
	.ifdef T1RES		; (tline's, test 1's: t_rom8.asm's in the ROM piece)
s_nj	dta d'NOT JUDGED: RAM FAULT',$FF
	.endif
	.if [.not .def T1OUT] .and [.not .def MENUBANK]	; (a result's: none in the boot disk's ROM piece)
s_test	dta d'TEST ',$FF
s_pass	dta d'PASS',$FF
s_fail	dta d'FAIL'*,$FF
s_items	dta d', ITEMS',$FF
	.endif
	.if [.not .def T1OUT] .and [.not .def MENUBANK]	; the three ways (the three-ways plan): a result
s_goon	dta d'SPACE/START/',AR_RT,d'=GO ON',$FF	; goes on (row 22), the tones
s_tfl	dta d'T/SELECT/',AR_DN,d'=TONES  F/OPTION/',AR_UP,d'=FLASH',$FF	; and the
	.ifndef MENU		; flash (23); an end's test again (22)
s_rt	dta d'R/START/',AR_RT,d'=RETEST',$FF
	.endif
	.ifdef NEEDYN
s_heard	dta d'HEARD IT? Y/START/',AR_RT,d'=YES  N/SELECT/',AR_DN,d'=NO',$FF
	.endif
	.endif
	.ifndef MENU
; s_next: the end of a tape without a menu: what to load next (INOKS: the
; test again's three ways on the row after: s_rt).
	.if SETNO=0
	.if TAPENO=6
s_next	dta d'DONE. LAST 8K TAPE',$FF
	.else
s_next	dta d'DONE. NEXT: DIAG-8K-0',[TAPENO+$11]
	.if TAPENO=2
	dta d'-INPUT',$FF
	.elseif TAPENO=3
	dta d'-PORTS',$FF
	.elseif TAPENO=4
	dta d'-SOUND',$FF
	.else
	dta d'-VIDEO',$FF
	.endif
	.endif
	.elseif SETNO=1
s_next	dta d'DONE. LAST 16K TAPE',$FF
	.else
s_next	dta d'DONE.',$FF
	.endif
	.endif
