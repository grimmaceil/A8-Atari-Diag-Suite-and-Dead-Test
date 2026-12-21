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
STASH	= BSS+$E3		; 8: BADMASK 1-8 while one test's code plays
KEEP	= BSS+$EB		; nonzero: STASH holds the tests' results (ramagain)
TIDX	= BSS+$ED		; next tlist entry, times 2
MRUN	= BSS+$F0		; tests run so far, bit per test number
T3D	= $A0			; 96 bytes of test data, in zero page ($A0-$FF:
				; nothing else uses it once the boot is over, and
				; each instruction that uses it is a byte shorter):
NPORT	= T3D+$02		; joystick ports on this machine (paddles: twice)
				; $03-$1F: test 1's results (kept for the summary)
	.ifdef ROM		; (the cartridge)
	.ifndef ROMLINES	; its bank 2 has no t_rom.asm: test 1's ROMHAVE
ROMHAVE	= T3D+$1C		; there, for putpass (RH_SK: the count skipped).
RH_NP	= $20			; build.py stops the build if the banks' differ
	.endif			; (and RH_NP, t_rom.asm's: final)
	.endif
	.ifdef T1RES		; the boot disk's CONSOLE piece: test 1's result is
ROMHAVE	= T3D+$17		; here (the three-ways plan's Task 7: the ROM piece,
RH_NJ	= $80			; which ran it and left its page on the screen, had
RH_NT	= $40			; no room for a result's reads by INOK), with
RH_SK	= $01			; t_rom.asm's ROMHAVE and its bits, which tresult
RH_NP	= $20			; and tline go by (the ROM piece's, NOXLREPL's
RAMRULE	= 1			; place: build.py's t1_same stops the build if the
T1PART	= 1			; pieces' differ), and its RAMRULE and T1PART (the
	.endif			; RAM test in this load: a result NOT JUDGED)
TSCR	= T3D+$20		; $20-$5F: scratch, each test its own use
	.ifdef ROM		; L0PART: line 0 (the RAM test's, RAM8) can name a
L0PART	= 1			; part bad with the RAM passed: the cartridge's
	.elseif .def PIACHK	; chips (CHIPBAD), a tape's or a disk's PIA its
L0PART	= 1			; boot found bad (PIABAD: D3's R65): the menu's
	.endif			; FAIL, the results page's part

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

; tinit: what the tests need to know about the machine and the tape.
tinit	lda #2			; ports: 4 on the 400/800, 2 on the XL/XE
	ldx MACHINE
	bne tst_xl
	lda #4
tst_xl	sta NPORT
	.ifdef MENU
	ldx #0			; MNT: the tests on the tape
tst_n	lda ttests,x
	beq tst_nt
	inx
	bne tst_n
tst_nt	stx MNT
	.endif
	rts

	.ifndef RESPC		; (the boot disk's results piece runs no test: the
				; final alone; room for its three ways, the
				; three-ways plan's Task 3)
; tend: the end of a test: its result, then the next one on the list (from
; the menu: back to the menu, the next test highlighted). tendnr: the same,
; the test not counted as run (test 1 after a RAM fault: t_rom.asm).
; T1OUT (the boot disk's ROM piece, the three-ways plan's Task 7): test 1's
; page stays on the screen and its result is the CONSOLE piece's (T1RES:
; loaded with XREQ XT1RES, its warm comes to tendnr with TEST, TIDX and
; MRUN as they are left here, in the results page); the ROM piece has no
; result's code at all (tresult, tshow, tline, partial; report.asm's pass).
tend	ldx TEST		; (run: its line says PASS or FAIL, not SKIPPED)
	lda bitn-1,x
	ora MRUN
	sta MRUN
tendnr
	.ifdef T1OUT
	lda #XT1RES
	jmp xgo
	.else
	jsr tnextv
	.ifdef MENU
	lda MMODE
	bne te_x
	inc MSEL		; the next test (after the last: the results)
	lda #<menu
	sta NEXTVEC
	lda #>menu
	sta NEXTVEC+1
te_x
	.endif
	jmp tresult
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
; vsync: wait for the start of the next frame: VCOUNT to the bottom (124
; is reached on NTSC, 130, and PAL, 155), then back from it. Each side
; counted, as the dead test's WAITVC (framemac.asm): read at once, then
; every second line (each value once), 256 tries (510 lines: a PAL frame
; is 312), then on, with NOCLK set: the frame clock is missing (ANTIC's
; VCOUNT stuck, or never reaching 124). From then every frame is one the
; CPU counts (vs_cpu, about 30,900 cycles: an NTSC frame is 29,868, 262
; lines of 114), so every wait on frames, a test's, a question's, the
; menu's, keeps about its pace with VCOUNT stuck and with no ANTIC at all
; (where WSYNC holds nothing), and tframe is vsync: nothing fails for want
; of the clock (the flow-first plan's Task 18, review I11, on the
; cartridge; its Task 19 on every tape and disk, D3's FX3's BAREVC and
; CLKFAIL gone: a test failed with NO FRAME CLOCK, item 8, and the 8k input
; tape's old wait never ended).
; Uses A only (X kept on the stack).
vsync	txa
	pha
	lda NOCLK
	bne vs_cpu
	ldx #0			; to the bottom: 256 tries
vs_1	lda VCOUNT
	cmp #124
	bcs vs_b
	sta WSYNC
	sta WSYNC
	dex
	bne vs_1
	beq vs_nc
vs_b	ldx #0			; back from it: 256 tries
vs_2	lda VCOUNT
	cmp #124
	bcc vs_x
	sta WSYNC
	sta WSYNC
	dex
	bne vs_2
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

	.ifdef INOKS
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
	.endif

	.ifdef NEEDYN
; yesno: wait for the answer, as long as it takes. C set: Y or START. C
; clear: N or SELECT. Console keys too, so a dead keyboard can answer, and
; a joystick (joyc: fire = START, down = SELECT). The
; border is purple while it waits, so a question shows without a picture.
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
	.ifdef INOKS
yesno	lda #0
	sta SLATCH
	sta AUTON		; (no count: NOIN sets it, below)
	sta IRQEN		; (POKEY's key latch cleared and on: rdfn; the
	lda #$40		; sticks primed by the callers' waitrel)
	sta IRQEN
	lda #C_PURPLE
	sta COLBK
	.else
yesno	jsr waitrel
	jsr joyc		; (a stick held now doesn't answer)
	lda #C_PURPLE
	sta COLBK
	lda #$40		; the keyboard IRQ latch (the CPU masks the IRQ)
	sta IRQEN
	.endif
	lda #0
	sta YNFRM
	.ifdef INOKS
	lda INOK
	and #7
	bne yn_lp
	lda #3
	sta AUTON
	.endif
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
	.ifdef INOKS		; NOIN: the third play done, not answered
	lda AUTON
	beq yn_k
	dec AUTON
	bne yn_k
	jsr ynoff
	jmp tnoans
	.endif
yn_k
	.ifdef INOKS
	ldx #KD_YN		; yes: Y, START, right; no: N, SELECT, down
	jsr rdfn
	ora SLATCH		; (or one in the speaker's tone: yo_spk)
	lsr
	bcs yn_yes
	lsr
	bcs yn_no
	.else
	lda IRQST		; a key since the last look?
	and #$40
	bne yn_con
	lda #0
	sta IRQEN
	lda #$40
	sta IRQEN
	lda KBCODE
	and #$3F
	cmp #$2B		; Y
	beq yn_yes
	cmp #$23		; N
	beq yn_no
yn_con	jsr joyc		; a joystick: fire = yes, down = no
	lsr
	bcs yn_yes
	lsr
	bcs yn_no
	lda CONSOL
	lsr			; START
	bcc yn_yes
	lsr			; SELECT
	bcc yn_no
	.endif
yn_n	jmp yn_lp
yn_no	clc
	bcc yn_x
yn_yes	sec
yn_x	php
	jsr ynoff
	lda #0
	sta IRQEN
	sta YNSND
	lda #C_BLACK
	sta COLBK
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
	.ifdef INOKS
	lda #7			; 0.7 s in seven slices, a look after each (the
	sta YNFRM		; CPU makes the tone: nothing else looks)
yo_sl	WAITMS 100
	ldx #KD_YN
	jsr rdfn
	ora SLATCH
	sta SLATCH
	dec YNFRM
	bne yo_sl
	.else
	WAITMS 700
	.endif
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

	.if [.not .def RESPC] .and [.not .def T1OUT]	; (the results piece
				; runs no test: tsend's; T1OUT: tend, above)
; tresult: the end of test TEST. A pass gives the charge and goes on after
; ~2 s (OPTION holds it). A fail: report.asm's doom and a steady red border,
; waiting for START, a key or fire; the ROM test plays its code too. Only
; this test's result is in BADMASK meanwhile (the others wait in STASH), so
; no other test's code plays. Then the flow goes on at NEXTVEC.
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
	jsr tshow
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
	.ifdef T1PART		; (t_rom.asm: RAMRULE, the RAM test in this load;
	lda ROMHAVE		; PIACHK, D3's FX9) not judged, the RAM not
	and #RH_NJ|RH_NT|RH_SK|RH_NP	; tested, the cartridge's count
	bne tr_pt		; skipped, or a part not checked (the PIA): at
	.endif			; best "not every test ran", yellow
	jmp pass
	.ifdef T1PART
tr_pt	jmp partial
	.endif
tr_go	lda #0
	sta ENDING
	jmp (NEXTVEC)
tr_ps
	.endif
	lda NEXTVEC
	sta CONTVEC
	lda NEXTVEC+1
	sta CONTVEC+1
	.ifdef NTTST		; (tests 2-7) one ntchk left, not run: "not
	lda bitn-1,x		; complete", yellow and the notice (partial),
	and MRUN		; never the charge (the flow-first plan's Tasks
	bne tr_pp		; 18, 19)
	jmp partial
tr_pp
	.endif
	jmp pass
tr_fail	ldx #8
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

; tpage: a fresh page for test TEST, titled A/Y.
tpage	ldx DISPOK
	beq tp_x
	pha
	tya
	pha
	jsr scr_on
	pla
	tay
	pla
	jsr header
	lda #2
	jmp machinfo
tp_x	rts

; tshow: the result lines of test TEST on rows 21-23 (the test's own screen
; stays above). Also scrtoggle's redraw. A tape without a menu, at its end
; (ENDING 2): every test's line and what to load next (tsend).
	.ifdef T1OUT		; (no result here: the screen back, blank, for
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
	lda DISPOK
	beq ts_x
	lda SCRON
	bne ts_on
	jsr scr_on		; back from full-screen flashes: a plain page
	lda TEST
	asl
	tax
	lda tnames-2,x
	ldy tnames-1,x
	jsr header
ts_on	lda #23
	jsr clrrow
	.ifdef INOKS
	lda #22
	jsr clrrow
	.endif
	.ifndef MENU
	lda ENDING
	cmp #2
	beq tsend
	.endif
	lda #21			; (every result waits for a key: time to read it)
	jsr tline
	.ifdef INOKS		; the three ways (the three-ways plan): row 22 go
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
	.else
	.ifdef MENU
	lda MMODE		; one test from the menu: back to it
	bne ts_ng
	PRINT 23, 0, s_toggle3
	rts
ts_ng
	.endif
	PRINT 23, 0, s_goon
	.endif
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
	.ifdef INOKS
	adc #21-NTT		; (NTT: tlist.asm's count of them)
	.else
	adc #21
	.endif
	jsr tline
	ldx CNT
	inx
	bne te_lp
te_x	pla
	sta TEST
	.ifdef INOKS
	lda #21
	jsr clrrow
	PRINT 21, 0, s_next
	PRINT 22, 0, s_rt
	PRINT 23, 0, s_tfl
	.else
	PRINT 23, 0, s_next
	.endif
	rts
	.endif

; tline: on row A, "TEST n PASS" or "TEST n FAIL, ITEMS 1 3" for test TEST
; (a tape without a menu: SKIPPED for one left with X). Tests 2-7 (INOKS):
; "TEST n NOT TESTED (POKEY)" for one its part kept from running (ntchk:
; not counted as run; putnr names the part, the flow-first plan's Tasks
; 18, 19).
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
	lda bitn-1,x		; (t_rom.asm): never PASS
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
	.ifdef ROM		; (the cartridge: SKIPPED for test 1 with its
	txa			; count skipped)
	jmp putpass
	.else
	lda #<s_pass
	ldy #>s_pass
	jmp puts
	.endif
tl_f	pha
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	lda #<s_items
	ldy #>s_items
	jsr puts
	pla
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
	.ifndef XFINAL
; final: past the last test: the results. A failed test: the doom, and a
; ROM or RAM fault's code (on the cartridge, a chip its RAM test's probes
; found bad, CHIPBAD, is a fault too: the doom; on a tape or a disk with
; PIACHK, the PIA its boot found bad, PIABAD); all passed: the charge,
; twice, and green; none
; failed but not all ran (left with X or S, or not run from the menu):
; partial, yellow and the notice (so too, on the cartridge, after test 1's
; count of its banks was skipped). With a menu: the results page, a press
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
	.ifdef ROM		; a chip the RAM test's own probes found bad
	lda CHIPBAD		; (chipchk, in test 2's bank: D3's FX5): a fault,
	bne fi_bad		; never the charge
	.elseif .def PIACHK	; the PIA its boot found bad (boot.asm's piachk,
	lda PIABAD		; PIABAD: the machine line's FOUND: ? (PIA BAD)):
	bne fi_bad		; a fault, never the charge (D3's R65)
	.endif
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
	.ifdef ROM
	lda ROMHAVE		; (test 1's count of the cartridge's banks skipped:
	.ifdef PIACHK		; t_rom.asm's RH_SK; or a part it didn't check,
	and #RH_SK|RH_NP	; the PIA: RH_NP, D3's FX9)
	bne partial
	.else
	lsr
	bcs partial
	.endif
	.elseif .def PIACHK
	.ifdef ROMLINES		; (a part test 1 didn't check, the PIA: RH_NP,
	lda ROMHAVE		; D3's FX9)
	and #RH_NP
	bne partial
	.endif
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
	.elseif .def NTTST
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
	.ifdef INOKS		; (NOIN, NOTICE's arm: no input left, three rounds
	lda AUTON		; and on by itself, as pass and report: the
	beq pt_lp		; flow-first plan's Task 17; each round with the
	dec AUTON		; notice again, as theirs play, but quiet, the
	bne pt_ag		; text on the screen: its Task 18, Task 17's M6)
	jmp (CONTVEC)
pt_ag	lda QUIET
	bne pt_lp
	NOTICET
	.endif
	jmp pt_lp
	.endif

	.ifdef MENU
; ---------------------------------------------------------------------------
; The test menu (16k and 32k+ tapes): every test on the tape with its state, then
; the results. START runs the highlighted
; line, SELECT moves down, OPTION up; keys 1-7 run that test. A joystick
; works too (joyc): fire runs, down and up move. After a test
; it comes back here with the next one highlighted, so START, START...
; walks the tests forward. It waits as long as it takes: no timeouts.
MSEL	= BSS+$EE		; highlighted line: a ttests index, MNT = the
				; results
MMODE	= BSS+$EF		; nonzero: running all of them in order (no
				; picture: no menu)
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
	.ifdef INOKS		; (no release wait after the screen: the one
	jsr waitrel		; before it, which primes the sticks; a short tap
	lda #0			; as it shows is taken: the three-ways plan's
	sta IRQEN		; ruling T2-4; POKEY's key latch cleared and on)
	lda #$40
	sta IRQEN
	jsr mdraw
	.else
	jsr mdraw
	jsr joyc		; (a stick held now doesn't count)
	.endif
mn_rel
	.ifdef INOKS		; NOIN (INOK: no input left, F1 per wait, the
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
	.else
	jsr waitrel
mn_lp	jsr vsync
	jsr joyc		; a joystick as the console keys: fire runs,
	sta MTMP		; down and up move
	lda CONSOL
	eor #7
	and #7
	ora MTMP
	bne mn_con
	.endif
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
	.ifdef INOKS		; (the move's press let go first)
	jsr waitrel
	.endif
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
	lda #2
	jsr machinfo
	PRINT 18, 0, s_m1
	.ifdef INOKS		; (the three ways: the three-ways plan)
	PRINT 19, 0, s_m3
	PRINT 20, 0, s_m2
	.else
	PRINT 19, 0, s_m2
	PRINT 20, 0, s_m3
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
	.ifdef ROM
	tya
	jsr putpass
	.else
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	.endif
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
	.ifdef ROM		; the RAM passed, a chip didn't (the RAM test's
	lda CHIPBAD		; probes, chipchk: D3's FX5): FAIL, never PASS
	beq md_gp		; (ruling R57; the results page names the parts)
	.elseif .def PIACHK	; the RAM passed, the PIA didn't at its boot
	lda PIABAD		; (PIABAD): FAIL, never PASS (D3's R65; the
	beq md_gp		; results page names it)
	.endif
	.ifdef L0PART
	lda #<s_fail
	ldy #>s_fail
	jsr puts
	jmp md_gx
md_gp
	.endif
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
	.endif			; (results uses it too; here, as it always was)
s_notrun dta d'-',$FF
	.ifdef MENUCODE
s_mres	dta d'8 RESULTS AND THE FINAL CODE',$FF
	.ifdef INOKS		; (the stick's arrows: defs.asm's AR_*)
s_m1	dta d'SPACE/START/',AR_RT,d'=RUN',$FF
s_m3	dta d'SELECT/',AR_DN,d'=DOWN  OPTION/',AR_UP,d'=UP',$FF
	.else
s_m1	dta d'START=RUN  SELECT=DOWN  OPTION=UP',$FF
s_m3	dta d'OR A JOYSTICK: FIRE=RUN, DOWN, UP',$FF
	.endif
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
	.ifdef INOKS
s_toggle3 dta d'SPACE/START/',AR_RT,d'=MENU',$FF
	.else
s_toggle3 dta d'T=TONES  ANY OTHER KEY=MENU',$FF
	.endif
	.endif

	.ifdef RESPAGE
; results: every test on the tape, PASS or FAIL and its items, then the ROM
; names if test 1 ran. (The cartridge: line 0 names the chips CHIPBAD holds:
; in place of PASS when the RAM passed; after the RAM's items when it
; failed, or on row 12, 0 OTHER CHIPS, when the line has no room: ruling
; R57. A tape's or a disk's, with PIACHK: PIA BAD in place of PASS when its
; boot found the PIA bad, PIABAD: D3's R65.)
	.ifdef RAM8		; the first test's row: under the RAM line (0)
RZROW0	= 5
	.else
RZROW0	= 4
	.endif
results	jsr scr_on
	lda #<s_hres
	ldy #>s_hres
	jsr header
	lda #2
	jsr machinfo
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
	.ifdef ROM
	tya
	jsr putpass
	.else
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	.endif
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
	.ifndef ROM		; the RAM passed, the PIA didn't at its boot
	.ifdef PIACHK		; (PIABAD: D3's R65): the part named in place of
	lda PIABAD		; PASS (column 18), as the cartridge's chips are
	beq rz_pb
	lda #<s_l0pia
	ldy #>s_l0pia
	jsr puts
	jmp rz_rd
rz_pb
	.endif
	.endif
	.ifdef CARTSYS
	lda CARTIN		; no fault, but a cartridge hid 8K: not a pass
	beq rz_ps
	lda #<s_cartway
	ldy #>s_cartway
	jsr puts
	jmp rz_rd
rz_ps
	.endif
	.ifdef ROM		; the RAM passed, a chip didn't (the RAM test's
	lda CHIPBAD		; probes, chipchk): the parts named
	beq rz_cp		; (from column 17: putparts puts a blank first)
	lda #4
	ldx #17
	jsr at
	lda CHIPBAD
	jsr putparts
	jmp rz_rd
rz_cp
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
	.ifdef ROM		; and a chip bad too (ruling R57): the parts after
	lda CHIPBAD		; the RAM's items when the line has room for them,
	beq rz_rd		; else on a row of their own (12, under the tests)
	jsr partcols
	clc			; (line 0 is row 4: CUR's low byte is 160 + the
	adc CUR			; column, the screen block page-aligned)
	cmp #160+41
	bcc rz_pt
	PRINT 12, 0, s_other
	lda #12
	ldx #17
	jsr at
rz_pt	lda CHIPBAD
	jsr putparts
	.endif
rz_rd	inc CNT
	.endif
	.ifdef ROMLINES		; (the ROM test's, or the boot disk's results
	lda CNT			; piece's copy of its lines: system/main.asm)
	clc
	adc #5
	jsr rominfo
	.endif
	PRINT 18, 0, s_items2
	.ifdef INOKS		; back to the menu, the tones, the flash: the
	PRINT 22, 0, s_toggle3	; three ways (the three-ways plan)
	PRINT 23, 0, s_tfl
	.else
	PRINT 23, 0, s_toggle3	; START: back to the menu
	.endif
	rts
s_items2 dta d'NUMBERS AFTER FAIL = FAILED ITEMS',$FF
s_hres	dta d'RESULTS',$FF
	.ifdef RAM8
	.ifndef ROM
	.ifdef PIACHK
s_l0pia	dta d'PIA BAD',$FF	; (line 0 with PIABAD: D3's R65)
	.endif
	.endif
	.endif
	.ifdef ROM
s_other	dta d'0 OTHER CHIPS',$FF	; (row 12: the parts, when line 0 is full)
; partcols: A = the columns putparts (info.asm) takes for the parts in A:
; each name with its blank, then " BAD" (each string's length from its
; labels). Uses A and X.
partcols lsr			; (bit 0: none)
	sta MTMP
	lda #s_bdend-s_bad-1	; " BAD"
	ldx #0
pq_lp	lsr MTMP
	bcc pq_nx
	clc
	adc pq_w,x
pq_nx	inx
	cpx #4
	bne pq_lp
	rts
pq_w	.byte s_gtia-s_antic-1, s_pokey-s_gtia-1, s_pia-s_pokey-1, s_bad-s_pia-1
	.endif
	.endif

bitn	.byte 1, 2, 4, 8, 16, 32, 64, 128

	.ifdef ROM
; putpass: the word for test A's result when nothing failed (tline, the
; menu's line, the results page's): PASS, or SKIPPED for test 1 with the
; cartridge's count of its banks skipped (t_rom.asm's ss_sk: ROMHAVE's
; RH_SK, bit 0. Ruling R38; Mike: 'say "skipped"': the count didn't run to
; its end, so the test isn't a pass). A failed item still says FAIL, and
; the RAM not tested keeps its PASS on yellow with its own mark (the CRC32
; ran). Only the cartridge has the skip.
putpass	cmp #1
	bne pp_p
	lda ROMHAVE
	lsr
	bcc pp_p
	lda #<s_skipd
	ldy #>s_skipd
	jmp puts
pp_p	lda #<s_pass
	ldy #>s_pass
	jmp puts
	.endif

	.ifdef NEEDNT
; ntpart: is test X's part out (the flow-first plan's Task 18)? Z clear: it
; is, A/Y its name (putnr's); Z set (Y 0): the test can run. Each test's
; part by INOK (vars.asm; Task 17's): tests 2 and 5, the keyboard and the
; paddles' POT, POKEY's (bit 0), unless a key was held at the boot (bit 7:
; test 2 finds a stuck key, POKEY answers) or at the dead test's sample
; (INSTAT bit 4: POKEY answered at the boot); test 3, the console keys,
; GTIA's port (bit 1), unless one was held (bits 3-6; INSTAT bit 5); test 4, the sticks,
; the PIA (PIABAD, the boot's probe; chipchk's PIA BAD, CHIPBAD's 16: a
; held stick leaves it proved, and test 4 finds it); test 7, the picture
; (DISPOK: GTIA's, its port not answering at the start, ruling T2c-1, else
; NO PICTURE). Tests 1 and 6 none (POKEY's own test runs, and fails). Keeps X.
ntpart	cpx #4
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
np_out	lda ntnl-2,x
	ldy ntnh-2,x		; (Z clear: a high byte)
	rts
np_4	lda PIABAD
	bne np_out
	lda CHIPBAD
	and #16
	bne np_out
	beq np_ok
np_7	lda DISPOK
	bne np_ok
	lda INSTAT		; no picture: GTIA's port not answering at the
	and #$22		; start (INSTAT bits 1, 5: the three-ways plan's
	bne np_out		; ruling T2c-1, display.asm's dprereq) is GTIA's,
	lda #<[s_gtia+1]	; else NO PICTURE (ANTIC's)
	ldy #>[s_gtia+1]	; (Z clear: a high byte)
	rts
np_ok	ldy #0
	rts
ntin	.byte 0, $81, $7A, 0, $81, 0	; 1-6: the group's bit and its held names
ntnl	.byte <[s_pokey+1], <[s_gtia+1], <[s_pia+1], <[s_pokey+1], 0, <s_npic	; 2-7
ntnh	.byte >[s_pokey+1], >[s_gtia+1], >[s_pia+1], >[s_pokey+1], 0, >s_npic

; putnr: test X not run (the menu's line, the results page's; tline's for
; one ntchk left): NOT TESTED (PART) where its part is out (ntpart: info.asm's
; names, past their blank), else "-". "NOT TESTED (NO PICTURE)" is 23
; columns: past the results page's 40 by one, the menu's by three, where
; neither is seen (DISPOK 0). Uses A, X, Y.
putnr	jsr ntpart
	.ifdef MENU		; (a tape without a menu: called with the part out)
	bne pn_nt
	lda #<s_notrun
	ldy #>s_notrun
	jmp puts
	.endif
pn_nt	pha
	tya
	pha
	lda #<s_ntst
	ldy #>s_ntst
	jsr puts
	pla
	tay
	pla
	jsr puts
	lda #9			; ")"
	jmp putc
s_ntst	dta d'NOT TESTED (',$FF
s_npic	dta d'NO PICTURE',$FF
	.ifndef ROM		; (the cartridge: info.asm's, its chips' names)
s_gtia	dta d' GTIA',$FF
s_pokey	dta d' POKEY',$FF
s_pia	dta d' PIA',$FF
	.endif
	.endif

	.ifdef WANT_GTIA	; (test 7)
; gans: the answer: A = 1 yes (Y, START, fire), 2 no (N, SELECT, stick
; down), 0 none (Z set). (The caller primes joyc first.) INOKS: 3, not
; answered: no input left, 256 frames (NOIN, tnoin: the flow-first plan's
; Tasks 18, 19), the caller's tnoans; yes Y/START/right, no N/SELECT/down
; (rdfn's KD_YN: the three-ways plan), each way while its chip answers.
	.ifdef INOKS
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
	.else
gans	jsr joyc
	lsr
	bcs ga_y
	lsr
	bcs ga_n
	lda SKSTAT
	and #4
	bne ga_c
	lda KBCODE
	and #$3F
	cmp #$2B		; Y
	beq ga_y
	cmp #$23		; N
	beq ga_n
ga_c	lda CONSOL
	lsr
	bcc ga_y		; START
	lsr
	bcc ga_n		; SELECT
	lda #0
	rts
ga_y	lda #1
	rts
ga_n	lda #2
	rts
	.endif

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
	.ifdef INOKS		; (page 2 has it from column 1: 39 at most)
s_gq	dta d'LOOKS OK? Y/START/',AR_RT,d'=YES  N/SELECT/',AR_DN,d'=NO',$FF
	.else
s_gq	dta d'LOOKS RIGHT? Y/START=YES, N/SELECT=NO',$FF
	.endif
	.endif


; tnames: the tests' names (a tape without a menu: only its own; the menu
; and the results page list them all; a boot disk piece with neither, only
; its own, as tshow's header needs: the flow-first plan's Task 19, room for
; INOK's reads in its pieces).
tnames	.word s_t1, s_t2, s_t3, s_tjoy, s_tpad, s_tpok, s_t7
	.ifdef WANT_ROM
s_t1	dta d'1 ROMS',$FF
	.elseif [.def MENUCODE] .or [.def RESPAGE]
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
	.ifdef RAM8
s_t8	dta d'0 RAM, BANKS',$FF
	.endif
	.ifdef SKIPKEY
s_skipd	dta d'SKIPPED',$FF
	.elseif .not .def MENU
s_skipd	dta d'SKIPPED',$FF
	.endif
	.ifdef CARTSYS		; (the 32k+ tape: the library's, from tape 1;
	.ifndef SHLIB		; the boot disk: the menu's and the results'
	.ifdef MENUCODE		; pieces, which show line 0)
s_cartway dta d'CART IN WAY',$FF
	.elseif .def RESPAGE
s_cartway dta d'CART IN WAY',$FF
	.endif
	.endif
	.endif
	.ifdef T1RES		; (tline's, test 1's: t_rom.asm's in the ROM piece)
s_nj	dta d'NOT JUDGED: RAM FAULT',$FF
	.endif
	.ifndef T1OUT		; (a result's: none in the boot disk's ROM piece)
s_test	dta d'TEST ',$FF
s_pass	dta d'PASS',$FF
s_fail	dta d'FAIL'*,$FF
s_items	dta d', ITEMS',$FF
	.endif
	.ifdef T1OUT
	.elseif .def INOKS	; the three ways (the three-ways plan): a result
s_goon	dta d'SPACE/START/',AR_RT,d'=GO ON',$FF	; goes on (row 22), the tones
s_tfl	dta d'T/SELECT/',AR_DN,d'=TONES  F/OPTION/',AR_UP,d'=FLASH',$FF	; and the
	.ifndef MENU		; flash (23); an end's test again (22)
s_rt	dta d'R/START/',AR_RT,d'=RETEST',$FF
	.endif
	.ifdef NEEDYN
s_heard	dta d'HEARD IT? Y/START/',AR_RT,d'=YES  N/SELECT/',AR_DN,d'=NO',$FF
	.endif
	.else
s_goon	dta d'T=TONES  ANY OTHER KEY=GO ON',$FF
	.ifdef NEEDYN
s_heard	dta d'HEARD IT? Y/START=YES, N/SELECT=NO',$FF
	.endif
	.endif
	.ifndef MENU
; s_next: the end of a tape without a menu: what to load next (INOKS: the
; test again's three ways on the row after: s_rt).
	.ifdef INOKS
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
	.elseif SETNO=0
	.if TAPENO=6
s_next	dta d'DONE. R=RETEST. LAST 8K TAPE',$FF
	.else
s_next	dta d'DONE. R=RETEST. NEXT: DIAG-8K-0',[TAPENO+$11]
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
s_next	dta d'DONE. R=RETEST. LAST 16K TAPE',$FF
	.else
s_next	dta d'DONE. R=RETEST',$FF
	.endif
	.endif
