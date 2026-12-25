; Abstract reporter: border flashes paired with beeps.
; Uses no stack and no zero page, so it can report a low-RAM failure. Calls go
; through NCALL, which keeps the return address in a BSS vector; each call
; level has its own vector, so levels nest but don't recurse.

; (The macros NCALL, WAITMS, BEEP and the tone numbers T_*: defs.asm.)

; SHLIB (lib.asm): one copy of this file serves every part of the image, so
; what the parts do differently is decided at run time: SYSMODE (the system
; tests: a code only for the ROMs and the RAM), REDRAWV (the screen OPTION
; brings back). Otherwise the part's own defines decide.
	.ifdef SHLIB
RPSYS	= 1
RPFOLD	= 1
RPEND	= 1
RPRAM	= 1
	.ifdef ONE32		; (the board's menu is in this image: system/menu.asm)
RPMENU	= 1
				; AUTON: the RAM test's result goes on by itself where
RPAUTO	= 1			; the ROM test follows (the 32k+ image and the
	.elseif .def ROM	; cartridge, the boot disk; not the 16k RAM tape)
RPAUTO	= 1
	.elseif .def DISK
RPAUTO	= 1
	.endif
	.else
	.ifdef SYSCODES		; the system tests (system/main.asm)
RPSYS	= 1
	.else
RPRAM	= 1
	.endif
	.ifdef LDRFOLD		; stage 2, the memory test
RPFOLD	= 1
	.endif
	.ifdef RESTART		; the end waits for START
RPEND	= 1
	.endif
	.ifdef RAMPC		; the boot disk's RAM8: its results go on by
RPAUTO	= 1			; themselves (AUTON)
	.elseif .def SYSCODES	; the system tests (the
RPAUTO	= 1			; cartridge's banks, a tape's, a disk's pieces):
	.endif			; a result with no input left goes on by itself
				; (arm's NOIN; the flow-first plan's Tasks 17, 19)
	.endif

; RPNOTE: the notice ("not complete", defs.asm's NOTICE: T_N1-T_N3) is in
; the tone table, for the image's not-complete results: the system tests'
; partial (system/common.asm: final's, where final is in this image or
; piece, and test 1's own, RAMRULE) and notdone's (stage 2, the long memory test). NONOTE (build.py: an image
; with no room for it) keeps v0.16's start-up chirp there, and the table
; without them; so does the alternate notcomplete.v16 (signals.txt,
; SG_NOTCOMPLETE_V16: v0.16's sound put back by build.py's switch).
	.ifndef NONOTE
	.if SG_NOTCOMPLETE_V16=0
	.ifdef SHLIB		; (one copy for every part of the image)
RPNOTE	= 1
	.elseif .def SYSCODES	; the system tests: partial, where it is in
	.ifndef XFINAL		; this program (system/common.asm's HASPART:
RPNOTE	= 1			; the cartridge's test banks too, a test NOT
	.elseif .def T1OUT	; TESTED, the flow-first plan's Task 18; a
				; tape's or disk's, its Task 19; not the boot
	.elseif .def RAMRULE	; disk's ROM piece, T1OUT: no result there)
RPNOTE	= 1
	.elseif [.def NTTST] .or [.def T1B]	; (system/main.asm)
RPNOTE	= 1
	.endif
	.elseif .def XSWEEP	; the long memory test (notdone)
RPNOTE	= 1
	.endif
	.endif
	.elseif .def SHLIB
	.error "NONOTE: not for a one-load image (its later parts' NOTICE needs the notice here)"
	.endif

; The codes (the signals' Task 16a; the design's G5, G6 and G13, "Every
; code, in one table" rows 20-31): each fault an item with its own closer,
; at most four a round, every count in fours, the suite's 1.4 s (signals.txt
; gs), the marker before a chip's code and test 1's (report, below).
; V16CODES (build.py: an image or piece with no room for them; its
; codes_report prints which): v0.16's code, byte for byte: a bank's bits
; one item, counts straight, 0.8 s between groups, no marker, every item a
; round; the pass's beeps straight.
; RPDOOM: a system program whose report no code can reach (no test 1 here,
; and no final with the RAM's results: XFINAL, or no RAM8): the doom alone
; (row 32), the codes' own code not assembled (each format carries only
; code it can run). Its pass still plays its beeps in fours (run).
; The boot disk's test 1 (the three-ways plan's Task 7): its result is the
; CONSOLE piece's (T1RES: test 1's codes there, with test 3), not the ROM
; piece's (T1OUT: the doom alone, for its own sum's fault).
	.ifndef V16CODES
	.ifdef RPSYS
	.ifndef SHLIB
	.ifdef T1OUT
RPDOOM	= 1
	.elseif [.not .def WANT_ROM] .and [.not .def T1RES]
	.ifndef RAM8
RPDOOM	= 1
	.elseif .def XFINAL
RPDOOM	= 1
	.endif
	.endif
	.endif
	.endif
	.endif
; RPMARK: the marker's two kinds (T_MK1: two blips, "a chip, not RAM") in
; the tone table, where a chip's code or test 1's plays it: a system code
; this image can reach (RPSYS, not RPDOOM), not V16CODES, not
; chipcodes.v16 (signals.txt: no marker). The kinds are numbered in the
; table's order (tools/mksignals.py's SUITE): the marker's come after the
; notice's, so the notice's come too (RPNOTE).
; RPGR_R, RPGR_S: a bank's bits played as one item (rp_grp), v0.16's way,
; where an alternate takes it back: the RAM's (RPGR_R: grouping.v16 a RAM
; bank's), the system tests' (RPGR_S: chipcodes.v16 test 1's, final.v16
; the final's). RPITEM: a bad bit an item (ri_one), where a bank still
; plays so (each format carries only code it can run: with grouping.v16
; the 8K RAM tape's banks are all rp_grp's, and it has no room for both).
	.ifndef V16CODES
	.ifndef RPDOOM
	.ifdef RPSYS
	.if SG_CHIPCODES_V16=0
RPMARK	= 1
	.ifndef RPNOTE
RPNOTE	= 1
	.endif
	.endif
RPGR_S	= SG_CHIPCODES_V16|SG_FINAL_V16
RPIT_S	= 1-[SG_CHIPCODES_V16&SG_FINAL_V16]
	.else
RPGR_S	= 0
RPIT_S	= 0
	.endif
	.ifdef RPRAM
RPGR_R	= SG_GROUPING_V16
RPIT_R	= 1-SG_GROUPING_V16
	.else
RPGR_R	= 0
RPIT_R	= 0
	.endif
	.ifdef CHIPCK
RPITEM	= 1
	.else
RPITEM	= RPIT_R|RPIT_S
	.endif
	.endif
	.endif
	.if [.def RPSYS] .or [.def RPNOTE]
RPLOW	= 1			; (rlong and rshort: the notice's kinds come after them)
	.endif

; Tone table: frequency (AUDF), flash color, length and the pause after it,
; both in units of 256 scan lines (16 ms); the kinds' numbers: defs.asm's
; T_*. Made from src/common/signals.txt (its [elements]: long, short,
; closer, the charge, passbeep, doom, rlong and rshort under RPLOW, the
; notice under RPNOTE, the marker under RPMARK) by tools/mksignals.py,
; which build.py runs first: build/signals.asm's macros (defs.asm includes
; it), which also check the T_* numbers against the layout. Not to be
; edited here: the signals' G11.
tt_frq	SG_TT_FRQ
tt_col	SG_TT_COL
tt_len	SG_TT_LEN
tt_gap	SG_TT_GAP
	.ifdef RPMARK
	.if tt_col-tt_frq<>T_MK1+2
	.error "tt_frq: the marker's kinds are T_MK1 and T_MK1+1, the table's last (defs.asm)"
	.endif
	.elseif .def RPNOTE
	.if tt_col-tt_frq<>T_N3+1
	.error "tt_frq: the notice's kinds are T_N1 to T_N3 (defs.asm)"
	.endif
	.endif

; ---------------------------------------------------------------------------
; delay: X + 256*Y scan lines, X even, two a turn. The second is always even, as a row's first is,
; so PAINT there gives every row its colour, and all the rest is done on the odd one: a row's first
; line leaves the CPU too little. While SPKMASK=$08 it drives the console speaker at ~980 Hz, a flip
; each 8 lines, so a beep is still heard if POKEY is dead. (The OS keyclick drives CONSOL the same
; way.) INOKS (ruling T3-1): once a frame, below the rows (VCOUNT 112), rdfn's console keys and
; sticks (no key: their bits are every prompt's) into SLATCH, once low RAM passed (rdfn needs the
; stack), so a tap inside a code's long notes and its gaps is taken: hold and rpkey take it as a
; press; it costs 2 lines a frame (0.8%). A key's tap POKEY latches (IRQST), read with the prompt's
; own keys at its next look (rdfn). Before low RAM passes: BSS alone, and what ROWCOL then holds
; colours nothing (no screen yet). With no picture (DISPOK 0: VCOUNT may never be 112) the look is
; every 256 lines, X at 0. Returns via RET2.
delay	sty PCY			; (putc's: none prints here)
dl_al
	.ifndef NOROWS
	sta WSYNC		; onto an odd line: VCOUNT, at cycle 108 and 116, steps
	ldy VCOUNT		; between them only into an even one
	nop
	nop
	cpy VCOUNT
	bne dl_al
	.endif
dl_nk	txa
	bne dl_lp
	dec PCY
	bmi dl_x
dl_lp	and #7			; (A = X)
	bne dl_nt
	lda SPKPH
	eor SPKMASK
	sta SPKPH
	sta CONSOL
dl_nt	PAINT
	sta WSYNC
	dex
	dex
	.ifndef NOROWS
	bcs dl_np		; (Y, C: PAINT's)
	cpy #112/4
	beq dl_look
dl_np	txa
	ora DISPOK
	.else			; (no row to wait for: every 256 lines)
	txa
	.endif
	bne dl_nk
dl_look	lda STACKOK
	beq dl_nk
	txa
	pha
	ldx #KD_NONE
	jsr rdfn
	ora SLATCH
	sta SLATCH
	pla
	tax
	jmp dl_al
dl_x	jmp (RET2)

; tone: flash and beep tone X of the table, then its pause, black and
; silent (200 ms; the charge's notes run on); the notice's kinds (from
; SG_TT_HOLD on: signals.txt's quiet column) keep their yellow through
; the pause, so the notice is steady yellow (the design's row 7, R73).
; Returns via RET1.
; QUIET (the picture confirmed and the text on): the result is on the
; screen, so the border keeps its steady color and only the sound plays.
; After the tone it looks at the controls (once low RAM has passed: rpkey
; uses the stack), so a press doesn't have to wait for the end of a code.
tone	stx TCUR
	lda QUIET
	bne tn_nf
	lda tt_col,x
	sta COLBK
tn_nf	lda tt_frq,x
	sta AUDF1
	lda #AUD_ON
	sta AUDC1
	lda #$08
	sta SPKMASK
	ldy tt_len,x
	ldx #0			; (delay: 256 lines a step)
	NCALL RET2, delay
	lda #AUD_OFF
	sta AUDC1
	lda #0
	sta SPKMASK
	lda #$08
	sta SPKPH
	sta CONSOL
	.if SG_TT_HOLD<tt_col-tt_frq	; this table has kinds that hold (the
	ldx TCUR			; notice's, SG_TT_HOLD on): their quiet
	lda QUIET			; keeps their colour, the notice's steady
	bne tn_nb			; yellow
	cpx #SG_TT_HOLD
	.if SG_TT_HOLDE<tt_col-tt_frq	; (and kinds after them that don't:
	bcc tn_bk			; the marker's, RPMARK)
	cpx #SG_TT_HOLDE
	bcc tn_nb
tn_bk
	.else
	bcs tn_nb
	.endif
	lda #C_BLACK
	sta COLBK
tn_nb
	.else				; (none: as before, byte for byte)
	lda QUIET
	bne tn_nb
	lda #C_BLACK
	sta COLBK
tn_nb	ldx TCUR
	.endif
	ldy tt_gap,x
	ldx #0
	NCALL RET2, delay
	lda STACKOK
	beq tn_x
	jsr rpkey
tn_x	jmp (RET1)

; ---------------------------------------------------------------------------
; report: the failure code, until a press continues to CONTVEC (when set;
; never before low RAM passes). Without CONTVEC it never returns.
; Not quiet (see tone): the code repeats, flashing the border. Quiet: it
; plays once, then the border stays steady red and silent; SELECT plays it
; again. A press counts between the tones too, not only in the pause.
; The doom, then each fault an item with its own closer (the signals' G13;
; the design's "Every code, in one table", rows 20-31, as signals.txt
; says them): [the marker,] where, its long beeps, gs (1.4 s, G6), what,
; its short beeps, gs, the closer, gs; every count in fours (G5: 0.6 s
; after each fourth with more to come); at most four items a round (the
; screen has the rest), then the round's pause:
;   the RAM: each bad bit of each bad bank (1-4 main, 5-8 130XE): the
;   bank's number long, the bit's short (D0 1 ... D7 8; row 20);
;   the system tests (RPSYS; SHLIB: SYSMODE): a code only for the ROMs
;   (1) and the RAM (8); the other tests' results are on the screen.
;   Test 1's each failed item: the marker, two long, the item's number
;   short, at the ROM test's tones (row 30: two, as its items aren't the
;   OS chip's parts, row 25's one); the final's each bad bank: its number
;   long, no short (row 31);
;   CHIPCK (the cartridge's bank 1: the chips BAD in DTRES): in the final only (TEST
;   8), after the banks, as a ninth, the first bad part's code as the dead
;   test plays it, at the ROM test's tones:
;   the marker, 4 long for the PIA, 4+2 POKEY, 4+3 ANTIC and GTIA, one
;   short, GTIA's two (rows 26-29).
;   Between rounds the border holds steady red for 3 s.
; A bad image checksum reports as one long then the closer, no short: the
; RAM the loader landed in is suspect but no bit is known (row 24), gs
; (1.4 s) between them as between any where and closer (G6, ruling R83;
; V16CODES v0.16's 1.0 s).
; signals.txt's alternates take v0.16's back (build.py --signal NAME=v16):
; grouping.v16 a RAM bank's bits one item (rp_grp) and no four a round,
; its one gap 1 s and counts straight (gs and g3: SG_SU_*); chipcodes.v16
; no marker, GTIA ANTIC's one short, test 1's items one item; final.v16
; the final's banks one item, one long and each bank's number short.
; V16CODES (no room) and RPDOOM (no code): above.
report	lda #AUD_OFF
	sta AUDC1
	lda STACKOK		; (before low RAM passed: BSS was just cleared,
	beq rp_na		; and there is no stack for arm)
	jsr arm
rp_na
				; the first second red, the controls looked at
	lda #10			; (hold: a tap as the result shows is taken, the
	sta RCNT		; three-ways plan's ruling T2-4; before low RAM
	lda #C_RED		; passed, none: STACKOK)
	sta HOLDC
	NCALL RET1, hold

rp_top	lda #T_DM1		; impending doom (C4 C4 F#3), then the code
	sta RCNT
rp_dm	ldx RCNT
	NCALL RET1, tone
	inc RCNT
	lda RCNT
	cmp #T_DM3+1
	bne rp_dm
	lda LOADERR
	.ifdef RPDOOM		; (no code can come here: the doom alone)
	beq rp_wait
	.else
	beq rp_banks
	.endif
	BEEP T_ALONG
	.ifdef V16CODES
	WAITMS 800		; (v0.16's: 1.0 s before the closer)
	.else
	WAITLN SG_SU_GSL	; gs before the closer (G6's 1.4 s: ruling R83)
	.endif
	BEEP T_END
	jmp rp_wait

	.ifdef V16CODES
; v0.16's codes (V16CODES: no room for the new): for each bad bank, A =
; the bank's number (long; the system tests one long, at the ROM's or the
; RAM's pitch), then for each bad bit, B = its number 1-8 (short), each
; group 0.8 s after the 0.2, then the closer.
rp_banks lda #1
	sta RBANK
rp_bank	ldx RBANK
	.ifdef RPSYS		; the system tests: a code only for the ROMs (1)
	.ifdef SHLIB		; and the RAM (8); the other tests' results are
	lda SYSMODE		; on the screen
	beq rp_sy
	.endif
	cpx #2
	bcc rp_sy
	cpx #8
	bcs rp_sy
	jmp rp_next
rp_sy
	.endif
	lda BADMASK,x
	.ifdef RPFOLD
	cpx #1			; the loader area is part of bank 1
	bne rp_fold
	ora BADMASK+LDRIDX
rp_fold	cmp #0			; the CPX changed Z
	.endif
	bne rp_have
	jmp rp_next
rp_have	sta RMASK
	.ifdef RPSYS		; the system tests: one long tone, in the ROM's
	.ifdef SHLIB		; pitch or the RAM's
	lda SYSMODE
	beq rp_ram
	.endif
	lda #1
	sta RCNT
	lda #T_ALONG
	ldx RBANK
	cpx #1
	bne rp_tn
	lda #T_RLONG
rp_tn	sta RTONE
	.ifdef RPRAM
	jmp rp_along
	.endif
	.endif
	.ifdef RPRAM		; the RAM: the bank number in long tones
rp_ram	lda RBANK
	sta RCNT
	lda #T_ALONG
	sta RTONE
	.endif
rp_along ldx RTONE
	NCALL RET1, tone
	dec RCNT
	bne rp_along
	WAITMS 800		; +200 after the last tone = 1 s between groups

	lda #0
	sta RBIT
rp_bit	lsr RMASK		; D0 first, reported as 1
	bcc rp_nobit
	ldx RBIT
	inx
	stx RCNT
rp_bshort ldx RTONE		; (the short tone follows its long one)
	inx
	NCALL RET1, tone
	dec RCNT
	bne rp_bshort
	WAITMS 800
rp_nobit inc RBIT
	lda RBIT
	cmp #8
	bne rp_bit

	BEEP T_END
	WAITMS 800
rp_next	inc RBANK
	lda RBANK
	cmp #9			; banks 1-8
	beq rp_wait
	jmp rp_bank
	.elseif .not .def RPDOOM
rp_banks lda #0
	sta RITEM
	lda #1
	sta RBANK
rp_bank	ldx RBANK
	.ifdef RPSYS		; the system tests: a code only for the ROMs (1)
	.ifdef SHLIB		; and the RAM (8); the other tests' results are
	lda SYSMODE		; on the screen
	beq rp_sy
	.endif
	cpx #2
	bcc rp_sy
	cpx #8
	bcs rp_sy
	jmp rp_next
rp_sy
	.endif
	lda BADMASK,x
	.ifdef RPFOLD
	cpx #1			; the loader area is part of bank 1
	bne rp_fold
	ora BADMASK+LDRIDX
rp_fold	cmp #0			; the CPX changed Z
	.endif
	bne rp_have
	jmp rp_next
rp_have	sta RMASK
	lda #0
	sta RBIT
	.if RPGR_R|RPGR_S	; an alternate's bank as one item (rp_grp)?
	ldx RBANK
	.ifdef CHIPCK
	cpx #9
	beq rp_bit		; (the chips: one item)
	.endif
	.ifdef RPSYS
	.ifdef SHLIB
	lda SYSMODE
	beq rg_ram
	.endif
	lda #1			; test 1 or the final as one item: one long
	cpx #1
	bne rg_fn
	.if SG_CHIPCODES_V16
	ldx #T_RLONG		; test 1 (chipcodes.v16)
	jmp rp_grp
	.else
	beq rp_bit
	.endif
rg_fn
	.if SG_FINAL_V16
	ldx #T_ALONG		; the final (final.v16)
	jmp rp_grp
	.else
	jmp rp_bit
	.endif
	.endif
rg_ram
	.if RPGR_R
	txa			; a RAM bank (grouping.v16): its number long
	ldx #T_ALONG
	jmp rp_grp
	.endif
	.endif
	.if RPITEM
; one item a bad bit (G13): what it says, from the bank and the bit
rp_bit	lsr RMASK		; D0 first, reported as 1
	bcs ri_one
	jmp rp_nobit
ri_one	ldx RBIT
	inx
	stx RWHAT		; what: the bit's number (D0 1 ... D7 8)
	lda RBANK		; where: the RAM bank's number, long
	ldx #T_ALONG
	.ifdef CHIPCK
	cmp #9
	bne ri_nc
	jmp ri_chip
ri_nc
	.endif
	.ifdef RPSYS
	.ifdef SHLIB
	ldy SYSMODE
	beq ri_go
	.endif
	cmp #1
	bne ri_fn
	lda #2			; test 1: the marker, two long, the item's number
	ldx #T_RLONG		; short (row 30)
	bne ri_go
ri_fn	lda RWHAT		; the final (8): the bank's number long, no short
	ldy #0			; (row 31)
	sty RWHAT
	.endif
ri_go	stx RTONE
	sta RNUM		; (run's count: NCALL takes A)
	.ifdef RPMARK
	cpx #T_RLONG		; the ROM test or a chip: the marker first, two
	bne ri_wh		; blips (T_MK1's two kinds)
	ldx #T_MK1
ri_mk	NCALL RET1, tone
	ldx TCUR
	inx
	cpx #T_MK1+2
	bne ri_mk
ri_wh	ldx RTONE
	.endif
	NCALL RET3, run		; where, in fours, then gs
	lda RWHAT
	beq ri_cl
	sta RNUM
	ldx RTONE		; what: the short tone follows its long one
	inx
	NCALL RET3, run
	.endif
ri_cl	lda #1			; the closer, then gs
	sta RNUM
	ldx #T_END
	NCALL RET3, run
	.if SG_GROUPING_V16=0
	inc RITEM		; at most four items a round (G13): the screen
	lda RITEM		; has the rest
	cmp #4
	bcc rp_nobit
	jmp rp_wait
	.endif
rp_nobit inc RBIT
	lda RBIT
	cmp #8
	beq rp_next
	.if RPITEM
	jmp rp_bit
	.else
	jmp rp_next		; (an item's end: rp_grp's, RBIT 7)
	.endif
rp_next	inc RBANK
	lda RBANK
	cmp #9			; banks 1-8
	.ifdef CHIPCK
	bcc rp_nb
	bne rp_x		; (10: past the chips)
	lda TEST		; 9: the chips the RAM test's probes found bad
	cmp #8			; (chipchk): the final's, one item, the first's
	bne rp_x
	ldx #$FF
	jsr nchip
	bcs rp_x
	lda #1			; (its one "bit")
	jmp rp_have
rp_nb
	.else
	beq rp_x
	.endif
	jmp rp_bank
rp_x	jmp rp_wait

	.ifdef CHIPCK
; ri_chip: the first bad chip (nchip's order: system/common.asm): ANTIC 4+3
; long, GTIA 4+3 long and two short (row 29; chipcodes.v16: ANTIC's one),
; POKEY 4+2, the PIA 4; one short; the marker first (ri_go: T_RLONG).
ri_chip	ldx #$FF
	jsr nchip
	.if SG_CHIPCODES_V16=0
	cpx #1
	bne ri_cn
	inc RWHAT		; GTIA: two short (RWHAT 1: bank 9's one bit)
	.endif
ri_cn	lda ri_lng,x
	ldx #T_RLONG
	jmp ri_go
ri_lng	.byte 7, 7, 6, 4
	.endif

	.if RPGR_R|RPGR_S
; rp_grp: a bank's bits as one item, v0.16's way (signals.txt's
; grouping.v16, chipcodes.v16, final.v16): A long beeps (kind X) once,
; then each bad bit's number in short ones, gs after each, one closer.
rp_grp	stx RTONE
	sta RNUM
	NCALL RET3, run		; where
rg_bit	lsr RMASK
	bcc rg_nb
	ldx RBIT
	inx
	stx RNUM
	ldx RTONE		; what: this bit's number, the short tone
	inx
	NCALL RET3, run
rg_nb	inc RBIT
	lda RBIT
	cmp #8
	bne rg_bit
	dec RBIT		; (7: after the closer, on to the next bank)
	jmp ri_cl
	.endif
	.endif

rp_wait	lda #30
	sta RCNT
	lda #0
	sta HSEL
	.if .def RPCOLVAR
	lda RPCOL		; the stage picks the steady color (burn-in: yellow
	.else			; when every error was intermittent)
	lda #C_RED
	.endif
	sta HOLDC
	NCALL RET1, hold
	lda HSEL		; SELECT: the code again
	bne rp_rep
	.ifdef RPAUTO
	lda AUTON		; counting (the RAM summary, the ROM test next):
	beq rp_q		; the third round goes on by itself
	dec AUTON
	bne rp_q
	jmp (CONTVEC)
rp_q
	.endif
	lda QUIET		; quiet: once was enough, wait on
	bne rp_wait
rp_rep	jmp rp_top

	.ifndef V16CODES
; run: kind X's tone RNUM times (bit 7 set: and no quiet after it, the
; pass's beeps, whose pause follows), in fours (G5: after each fourth with
; more to come the quiet is g3's, 0.6 s), then the quiet gs (the suite's
; 1.4 s, G6: between where and what, before the closer and after it):
; each SG_SU_* scan lines more than the note's own (g1's, the table's), so
; signals.txt says both (none: not waited; grouping.v16 g3 0.2 s, counts
; straight). Returns via RET3: report's items and pass call it (the
; count in RNUM, not A: NCALL takes A).
	.if [.not .def RPDOOM] .or [.not .def NOPASS]	; (neither codes nor a
				; pass: nothing calls it)
run	lda RNUM
	and #$7F
	sta RCNT
rn_lp	NCALL RET1, tone	; (X: the kind; tone keeps it in TCUR)
	dec RCNT
	beq rn_end
	.if SG_SU_G3L>0
	lda RNUM		; a fourth played, with more to come?
	and #$7F
	sec
	sbc RCNT
	and #3
	bne rn_nx
	WAITLN SG_SU_G3L
rn_nx
	.endif
	ldx TCUR
	jmp rn_lp
rn_end	bit RNUM
	bmi rn_x
	.if SG_SU_GSL>0
	WAITLN SG_SU_GSL
	.endif
rn_x	jmp (RET3)
	.endif
	.endif

; rpkey: the controls, after a tone (JSR: only once STACKOK is set). A
; go-on (inputs' bit 0: SPACE, START or a stick's right), after all were
; seen released, goes on to CONTVEC (if one is set) and doesn't come back.
; The other functions wait in SLATCH for the next pause (hold): a stick's
; press is only seen once.
rpkey	jsr inputs
	ldx HARMED
	bne rq_in
	ldx #0			; not seen released yet: nothing counts
	stx SLATCH
	cmp #0
	bne rq_x
	inc HARMED
	rts
rq_in	ora SLATCH
	sta SLATCH
	.ifdef RPMENU
	bit ENDING
	bmi rq_mn
	.endif
	lsr
	bcc rq_x
	ldx CONTVEC+1
	beq rq_x
	pla
	pla
	jsr waitrel
	jmp (CONTVEC)
	.ifdef RPMENU
rq_mn	cmp #0			; the menu up: any press goes there, in SLATCH
	beq rq_x
	pla
	pla
	jmp (CONTVEC)
	.endif
rq_x	rts

; ---------------------------------------------------------------------------
; pass: the charge (G4 C5 E5 G5); twice at the end (no continue vector, or
; ENDING 2: the final results; the menu's, $80). Then it waits, with no time limit, so the
; screen can be read: every ~5 s one short high beep (G5, the charge's
; last note's pitch) and green flash per bank tested, in fours (G5: 0.6 s
; after each fourth with more to come: run; V16CODES straight), steady
; green between (v0.16: a long beep at A's pitch, which a fault's "where"
; has too); quiet (see tone): steady green and silent. A key
; goes on (the continue vector; at the end of a tape: the tones again).
; AUTON set (the RAM summary where the ROM test follows): after that many
; rounds it goes on by itself, as report does; a press first stops the count.
; NOPASS: a piece where no result waits (the boot disk's RAM8's test piece,
; whose summary is another piece's, and its ROM piece, whose result is the
; CONSOLE piece's: the three-ways plan's Task 7) has none.
	.ifndef NOPASS
pass	lda #C_GREEN
	sta COLBK
	jsr arm
	ldx #1			; once, or twice at the end
	lda CONTVEC+1
	beq pa_2
	lda ENDING
	cmp #2			; (the menu's too, $80)
	bcc pa_n
pa_2	inx
pa_n	stx RBIT		; (repeats left: RBIT is free here)
pa_rep	lda #T_J1
	sta RCNT
pa_jin	ldx RCNT
	NCALL RET1, tone
	inc RCNT
	lda RCNT
	cmp #T_J4+1
	bne pa_jin
	dec RBIT
	bne pa_rep
	lda #20
	sta RCNT
	lda #C_GREEN
	sta HOLDC
	NCALL RET1, hold
				; T, SELECT or down taken in these first 2 s: the
	lda HSEL		; charge again now (the three-ways plan's Task 6:
	bne pass		; it waited out pa_hold's 5 s first, silent with
				; QUIET: the long memory test's summary)
pa_top	lda QUIET
	bne pa_hold
	.ifdef V16CODES
	lda NBANKS
	sta RCNT
pa_beep	BEEP T_GBEEP
	dec RCNT
	bne pa_beep
	.else
	lda NBANKS		; one a bank, in fours, no quiet after (the hold)
	ora #$80
	sta RNUM
	ldx #T_GBEEP
	NCALL RET3, run
	.endif
pa_hold	lda #50
	sta RCNT
	lda #C_GREEN
	sta HOLDC
	NCALL RET1, hold
	lda HSEL		; T, SELECT (or a key at the end): the charge
	.ifdef RPAUTO		; again
	bne pa_ch
	lda AUTON		; counting (the RAM summary, the ROM test next):
	beq pa_top		; the third round goes on by itself
	dec AUTON
	bne pa_top
	jmp (CONTVEC)
pa_ch
	.else
	beq pa_top
	.endif
	jmp pass
	.endif

	.ifdef CARTRAM
; cartend: no fault found, but a cartridge sat over the RAM (CARTIN), so 8K
; went untested: never a pass. As pass, with white for green and the typing
; for the charge (once, or twice at the end), then rounds of steady white,
; the typing in each (quiet: none) where pass flashes once per bank.
cartend	lda #C_WHITE
	sta COLBK
	jsr arm
	ldx #1			; once, or twice at the end
	lda CONTVEC+1
	beq ce_2
	lda ENDING
	cmp #2
	bne ce_n
ce_2	inx
ce_n	stx RBIT		; (repeats left: RBIT is free here)
ce_rep	jsr typing
	dec RBIT
	bne ce_rep
ce_top	lda #50
	sta RCNT
	lda #C_WHITE
	sta HOLDC
	NCALL RET1, hold
	lda HSEL		; T, SELECT (or a key at the end): from the top
	.ifdef RPAUTO
	bne ce_ch
	lda AUTON		; counting (the ROM test next): the third round
	beq ce_q		; goes on by itself
	dec AUTON
	bne ce_q
	jmp (CONTVEC)
ce_ch
	.else
	beq ce_q
	.endif
	jmp cartend
ce_q	lda QUIET
	bne ce_top
	jsr typing
	jmp ce_top

; typing: a cartridge in the way: nine clicks of noise, the border white on
; each, the gaps between them uneven, like keys being typed. About 0.8 s,
; and unlike every other signal (red a fault, green a pass, blue testing,
; "pew" a stuck joystick). Each click on the console speaker
; too (G7, the design's row 8; the signals' Task 16b): its bit X's bit 3
; inverted, flipped every 8 lines (about 980 Hz, as the OS's keyclick),
; $08 (at rest) on the click's first and last lines; CONSOL's key bits
; (0-2) clear. Leaves voice 1 off, the speaker at rest and the border
; black. The text's lines keep their colours (PAINT). Uses A, X, Y, TCUR.
TY_C	= $0F			; noise (the 5- and 17-bit polys), volume 15
TY_F	= $04
typing	ldy #0
ty_clk	sty TCUR
	lda #C_WHITE
	sta COLBK
	lda #TY_F
	sta AUDF1
	lda #TY_C
	sta AUDC1
	ldx #80			; the click: 80 scan lines (5 ms)
ty_on	PAINT
	txa
	and #8
	eor #8
	sta CONSOL
	dex
	bne ty_on
	lda #AUD_OFF
	sta AUDC1
	lda #C_BLACK
	sta COLBK
	ldy TCUR
	lda ty_gap,y		; the gap: 256 scan lines each, dark and quiet
	tay
	ldx #0
	NCALL RET2, delay
	ldy TCUR
	iny
	cpy #9
	bne ty_clk
	rts
ty_gap	.byte 5, 3, 8, 4, 3, 10, 5, 3, 6
s_cartway dta d'CART IN WAY',$FF
s_cartln dta d'CARTRIDGE IN: $A000-$BFFF NOT TESTED',$FF
	.endif

; hold: border = HOLDC for RCNT tenths of a second (set HOLDC before the
; NCALL: NCALL itself clobbers A). Once low RAM has passed (STACKOK) it
; also reads the controls; a press only counts after all of them have been
; seen released, so a stuck key does nothing. The three-ways plan's spec
; (R-3W): one key, one console key, one direction a function (inputs,
; rdfn):
;   SPACE, START, right    go on to CONTVEC (if one is set)
;   T, SELECT, down        end the pause: replay the code now
;   F, OPTION, up          text <-> full-screen flashes (if the display
;                          checks passed)
;   R, START, right        at an end (no CONTVEC): the test again (its C3:
;                          RETESTV, if one is set)
; Fire, another key, left: nothing.
; S2B (the 8K RAM tape's program, tape1/main.asm; the spec's one screen
; with four functions for three console keys, its stage 1 summary on 16K
; and up: a go-on and a test again, CONTVEC and RETESTV both set): the test
; again there is R, OPTION or left (bit 3), the flash F or up only (rdfn's
; rf_c2); its end on an 8K machine (no CONTVEC) as every end.
; (HARMED, "seen released", is cleared by whoever starts a result: pass,
; report. Not here: a pause is entered over and over, and a tap
; that began just then was lost.)
; Before low RAM passes STACKOK is 0 and no JSR runs. Returns via RET1.
hold
ho_lp	lda HOLDC
	sta COLBK
	WAITMS 98		; (a little short of six frames, PAL five: below
	lda STACKOK		; makes it whole)
	beq ho_n
	jsr below
	jsr inputs
	ldx HARMED
	bne ho_in
				; not seen released yet: nothing counts; arm
	jsr arm			; again (POKEY's latch cleared, a fresh look):
	bne ho_n		; else a key latched while something was down
				; read as held for good (re-review 2's I1; Z
				; clear: arm's look, or its inc of HARMED)
ho_in	ora SLATCH
	beq ho_n
	.ifdef RPMENU
	bit ENDING
	bmi ho_mn
	.endif
	lsr			; bit 0: go on
	bcc ho_sel
	ldx CONTVEC+1		; (none: the end: INOKS the test again, else the
				; tones again)
	beq ho_rt
	jsr waitrel
	jmp (CONTVEC)
	.ifdef RPMENU
ho_mn	sta SLATCH		; (as rpkey's: the press is the menu's)
	jmp (CONTVEC)
	.endif
ho_sel	lsr			; bit 1: SELECT or T: the tones again
	bcc ho_opt
ho_tn	jsr waitrel
	inc HSEL		; (0 since arm or rp_wait; only 0 or not is asked)
	jmp (RET1)
ho_opt	lsr			; bit 2: OPTION or F: the flashes
	.ifdef S2B		; (S2B: bit 3, R, OPTION or left, where the result
	bcs ho_fl		; goes on too: the test again)
	lsr
	bcc ho_n
	ldx CONTVEC+1
	beq ho_n
	bne ho_rt
ho_fl
	.else			; (bit 3, SELECT or left: nothing here)
	bcc ho_n
	.endif
	ldx DISPOK
	beq ho_n
	jsr scrtoggle		; (returns with Z set)
	beq ho_n
ho_rt	ldx RETESTV+1		; bit 3: R: the test again
	beq ho_n
	jsr waitrel
	jmp (RETESTV)
ho_n	dec RCNT
	bne ho_lp
	jmp (RET1)

; arm: a fresh result. Controls held now don't count (a key still down from
; the test), but if none is, the next press does, even one in the first
; tone.
; WRARM: waitrel, just before the page, has seen all of them up and set HARMED: what is down or
; latched since then is a press, kept. (arm's one look took it for held from before, and the next,
; a whole note later, dropped it: a tap in the notice's first 0.6 s, after a skip still down as the page came.)
arm	lda #0
	sta HSEL
	.ifdef WRARM
	ldx HARMED
	bne am_no
	.endif
	sta HARMED
	sta SLATCH
				; (POKEY's key latch cleared and on: a key tapped
	sta IRQEN		; from now is taken, rdfn; one latched before, as
	lda #$40		; test 1's count's S or a SPACE in a test, would
	sta IRQEN		; read as held for good and keep the result from
				; arming: fix round 2's C1)
				; NOIN (INOK: the flow-first plan's Tasks 17,
am_no	lda INOK		; 19, F1 per wait): no input left that can
	and #7			; go on (every group untrusted or held), so the
	bne am_in		; result goes on by itself after three rounds of
	ldx CONTVEC+1		; its sound, AUTON's count (pass, report, partial);
	beq am_in		; not at an end with nowhere to go (CONTVEC 0)
	lda #3
	sta AUTON
am_in
	.ifdef WRARM
	ldx HARMED
	bne am_x
	.endif
	jsr inputs
	bne am_x
	inc HARMED
am_x	rts

; inputs: what a result's pause takes (hold, rpkey, arm): rdfn with the keys
; of a result that goes on (KD_GO: SPACE, T, F) or, at an end with nothing
; to go on to (CONTVEC 0), of the test again (KD_END: R, T, F; the three-
; ways plan's C3: START and right retest there, as R does). Uses A, X, Y.
; RPMENU, the menu up (ENDING $80), its loop and the end's sound: KD_RUN's, and $10 for any other key,
; down now or latched (KBCODE says which: a digit).
inputs	ldx #KD_GO
	.ifdef RPMENU
	bit ENDING
	bmi in_mn
	.endif
	lda CONTVEC+1
	bne rdfn
	ldx #KD_END
	.ifdef RPMENU
	bne rdfn		; (always)
in_mn	ldx #KD_RUN
	jsr rdfn
	bne in_x
	lda INOK
	lsr
	lda #0
	bcc in_x
	bit IRQST		; (V clear: latched)
	bvc in_k
	lda SKSTAT
	eor #4
	and #4
	beq in_x
in_k	lda #$10
in_x	rts
	.endif
; rdfn: the functions pressed, by the three ways (the three-ways plan's
; spec, ruling R-3W: one key, one console key, one stick direction a
; function), A (Z set: none): bit 0 START, right or the kind's first key
; (go on, yes, the test again, run, check); bit 1 SELECT, down or its
; second (tones, no, menu down); bit 2 OPTION, up or its third (flash, menu
; up); bit 3 SELECT, left or its fourth (skip: SELECT is the skip's console
; key too, and no prompt has both). Each way only once its chip answered:
; the console keys while INOK trusts GTIA's port (bit 1), the keyboard
; POKEY's (bit 0: a key held now, KBCODE less SHIFT and CONTROL), the
; sticks the PIA (bit 2), each port only while its own bit of INSTAT trusts
; it (2 stick 1, 3 stick 2: a held or worn one dropped alone, Task 2b). Fire
; acts on nothing, nor any other key. The keys and the console keys count
; while held, a direction only as a new press (JPREV): one held, or stuck
; since the boot's sample, counts once; a caller primes it (one call) where
; a held one must not count. Left and right are the stick's (the paddles'
; triggers on those lines are not considered: the spec). X: the prompt's
; kind (KD_*: its keys in rf_k0-rf_k3). Uses A, Y and INB; keeps X.
rdfn	lda INOK
	and #2
	beq rf_k		; (A 0: the console keys not read)
	lda CONSOL		; 0 = pressed
	eor #7
	and #7
	tay
	.ifdef S2B		; (the four-function summary, CONTVEC set: OPTION
	lda CONTVEC+1		; the test again, bit 3, SELECT the tones alone;
	beq rf_cn		; rf_c2's 0, none down, is rf_con's too)
	lda rf_c2,y
	bne rf_k
rf_cn
	.endif
	lda rf_con,y
rf_k	sta INB
	lda INOK
	lsr
	bcc rf_s
	lda SKSTAT		; bit 2 = 0 while a key is held,
	and #4
	beq rf_kd
	bit IRQST		; or one POKEY latched since (V: bit 6, 0 latched;
	bvs rf_s		; arm turns it on, waitrel clears it): a tap
rf_kd	lda KBCODE		; between looks (a code's notes, a word: T3-1)
	and #$3F
	ldy #1
	cmp rf_k0,x
	beq rf_kh
	ldy #2
	cmp rf_k1,x
	beq rf_kh
	ldy #4
	cmp rf_k2,x
	beq rf_kh
	ldy #8
	cmp rf_k3,x
	bne rf_s
rf_kh	tya
	ora INB
	sta INB
rf_s	ldy #$0F		; (the sticks not read: none down)
	lda INOK
	and #4
	beq rf_t
	lda #8
	bit INSTAT
	beq rf_1		; (stick 2 not read: Y its four bits up)
	lda PORTA		; stick 2: bits 4-7 (0 = pressed)
	lsr
	lsr
	lsr
	lsr
	tay
rf_1	lda #4
	bit INSTAT
	beq rf_t		; (stick 1 not read)
	tya
	and PORTA		; stick 1: bits 0-3; either: up, down, left, right
	tay
rf_t	lda rf_dir,y		; down now, as A's bits
	tay
	eor JPREV
	sty JPREV
	and JPREV		; changed, and down now
	ora INB
	rts
; CONSOL's START, SELECT, OPTION (1 = down) as A's bits 0, 1 and 3, 2. All
; three down: none (the last entry: P_GTIA's own rule, all three low is GTIA
; not answering: a GTIA lost after the boot's probe reads so on a 400/800's
; empty bus, $D0, and its SELECT skipped the RAM test before chipchk could
; drop the port: ruling T9b-1's false press, which this spares)
rf_con	.byte 0, 1, $0A, $0B, 4, 5, $0E, 0
	.ifdef S2B		; ... as bits 0, 1 and 3 (S2b: OPTION the test again)
rf_c2	.byte 0, 1, 2, 3, 8, 9, $0A, 0
	.endif
; a stick's four bits as PORTA has them (0 = down: up, down, left, right)
; as A's: right 1, down 2, up 4, left 8. Left with right, or up with down:
; none (no stick's switches close both: it is the PIA lost after the boot's
; probe, port A reading the empty bus, $D3, or with a select line gone its
; control register, $3C, whose left skipped the RAM test: 9b's FAILs; two
; sticks pushed against each other read so too, and ask for nothing)
rf_dir	.byte 0, 0, 0, 0, 0, 3, 5, 1, 0, $0A, $0C, 8, 0, 2, 4, 0
; the kinds' keys (KBCODE; $FF none), A's bits 0-3 (defs.asm's KD_*)
rf_k0	.byte $FF, $21, $28, $2B, $21
rf_k1	.byte $FF, $2D, $2D, $23, $FF
rf_k2	.byte $FF, $38, $38, $FF, $FF
	.ifdef S2B		; (S2b, this program's one KD_GO: its fourth key R,
rf_k3	.byte $FF, $28, $FF, $FF, $16	; the test again; it has no skip)
	.else
rf_k3	.byte $FF, $3E, $FF, $FF, $16
	.endif

; below: to below the rows (VCOUNT 112), giving them their colour on the way: a look at the inputs
; there costs no row its own. At once if there already. C set: there. C clear: 256 lines and never
; there, ANTIC's VCOUNT stands still. X: 255 less the lines but one. Uses A, Y. (hold, waitrel, vsync.)
below	ldx #0
be_lp	dex
	PAINT
	.ifndef NOROWS
	cpy #112/4
	.else			; (PAINT: the scan line alone)
	ldy VCOUNT
	cpy #112
	.endif
	bcs be_x
	txa
	bne be_lp
be_x	rts

; waitrel: wait until every control is released: rdfn's console keys and
; sticks (INB; JPREV: a direction of a port it reads, down now), and any
; key (the next prompt's may be another). (Whatever was pressed, someone
; is there: a count to going on by itself stops, AUTON 0; tnoin's and
; yesno's start from it.) A group INOK doesn't trust is not waited on (the
; flow-first plan's Task 17, F4).
; Never for ever (ruling T9b-1, 2026-12-21, and FW-1 on it: 8 s, not the
; start test's 2: a person rarely holds a button that long once it has
; acted, a stuck one is still caught): WR_N x 256 pairs of lines, counted in SLATCH
; and AUTON (both 0 at the end anyway), a look only below the rows
; (below), so no row waits for its colour. What
; is still down then is stuck, or its chip went after the boot's probe:
; only its group is read no more, named for the RAM test's row 21, with
; the friendly warning: wrdrop.asm, in the cartridge's system banks'
; images; in low RAM, WRLOW, for the boot disk's pieces and the 8K tapes'
; parts; WRSAMP, every one-part tape and the long tests, whose start test
; is in the image: its own sample again (insamp.asm's ib_go: the groups
; trusted now looked at 32 times, those down dropped, named and warned of
; the same way), 24 bytes where wrdrop's 143 made three tapes two records
; longer and the cartridge's long test a 1K block. The tests
; still run on a dropped group (ntpart: its names say held, not out), so
; test 2, 3 or 4 finds the stuck input. Uses A, X, Y, INB and MTMP.
;   The cartridge's bank 0 (WRAT: build.py, test 2's bank's waitrel; the
; bank has no room for the loop): by a stub in low RAM, as its chips and
; inboot go to that bank (stage2.asm's CKAT; this bank's code is gone
; while the other is in): the same bytes of BSS, that bank's rdfn.
	.ifdef WRAT
waitrel	ldx #wq_len-1
wq_cp	lda wq_src,x
	sta WQAT,x
	dex
	bpl wq_cp
	jmp WQAT
wq_src	sta $D500+CHIPBK	; test 2's bank in
	jsr WRAT		; its waitrel
	sta $D500		; bank 0 back (a bank is picked by the address
	rts			; written, not the value)
wq_len	= *-wq_src
WQAT	= $0600			; low RAM (tested; stage2.asm's CKAT, done with)
	.else
	.ifdef PARTS		; (wrdrop in low RAM: wrlow.asm)
WRLOWU	= 1
	.elseif [.def DISK] .and [.not .def BOUNCE]
WRLOWU	= 1
	.elseif .not .def ROM	; (a one-part tape, a long test: the start test is
WRSAMP	= 1			; in the image, inset.asm: its sample again)
	.endif
WR_N	= 232
waitrel	jsr below
	txa			; the count: half its lines, 1 for a look alone
	lsr
	eor #$7F
	sec
	adc SLATCH
	sta SLATCH
	bcc wr_lk
	inc AUTON
wr_lk	ldx #KD_NONE
	jsr rdfn
	ora JPREV
	bne wr_dn
	lda INOK
	lsr
	bcc wr_x
	lda SKSTAT
	and #4
	bne wr_x
wr_dn	lda AUTON
	cmp #WR_N
	bcc waitrel
	.ifdef WRSAMP		; the time-out: the start test's sample again,
	lda INOK		; the names it had kept
	and #$F8
	pha
	lda INSTAT
	and #$0F
	sta INOK
	jsr ib_go
	pla
	ora INOK
	sta INOK
	.elseif .def WRLOWU
	jsr WRLOW
	.else
	jsr wrdrop
	.endif
wr_x	ldx #0
	stx SLATCH
	stx AUTON
	stx IRQEN		; (POKEY's key latch cleared, and on: a key the
	lda #$40		; press just taken latched isn't the next
	sta IRQEN		; prompt's; arm, yesno and the menu clear it too)
	.ifdef WRARM
	sta HARMED
	.endif
	txa
	rts
	.if [.not .def WRSAMP] .and [.not .def WRLOWU]
	icl '../common/wrdrop.asm'
	.endif
	.endif

; scrtoggle: text results <-> full-screen flashes (ANTIC off, easier to
; read when the picture is garbled). redraw is the stage's results screen.
scrtoggle lda SCRON
	beq tg_on
	jsr scr_off
	jmp waitrel
tg_on
	.ifdef SHLIB
	jsr rdvec
	.else
	jsr redraw
	.endif
	jmp waitrel
	.ifdef SHLIB
rdvec	jmp (REDRAWV)		; (each part sets it: its results screen)
	.endif
