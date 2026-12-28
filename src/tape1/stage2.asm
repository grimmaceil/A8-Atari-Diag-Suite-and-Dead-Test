; A8 DIAG tape 1, stage 2. Loaded by stage 1 (with the OS's SIO) at S2LOAD,
; in bank 1 RAM stage 1 has just tested, and entered at S2LOAD+6 with
; interrupts off. Stage 1's results come over in its BSS page.
;
;   relocate test   the loader area, $0800 up to stage 1's TSTART: stage 1's
;                   own code and BSS, which stage 1 could not test
;   under the OS    XL/XE: the RAM behind the OS ROM ($C000-$CFFF and
;                   $D800-$FFFF; $D000-$D7FF is always I/O), as bank 4
;   130XE banks     the four extended 16K banks, as banks 5-8
;   the chips       the cartridge (ROM): the dead test's quick probes again
;                   (common/chipchk.asm, in test 2's bank: D3's FX5), into
;                   DTRES; the RAM test skipped too, and the long test's
;                   way back: every way to the menu passes no_os
;   the page        finished: every line, the verdict, the first fault's detail
;                   (ramrow.asm's ramdone)
;
; Then the final code: the loader area counts as bank 1 for the beeps.
; Built with -d:S1BSS=... -d:S1TSTART=... from stage 1's label table.
;
; ONE16 (the 16k tape): not loaded but part of stage 1's image, at S2AT,
; sharing stage 1's BSS page. The relocate test can't march the area it
; runs in, so each page of it is saved in the font copy's block (tested), given
; March C- and an address-in-page test, and put back, by a copy of the page
; test running from low RAM (common/pagetest.asm). That block's bank bad: the
; NOT test.
; ONE32 (the 32k+ tape, with ONE16): the same, then START goes on to the
; system tests, which are in the image too.
; PART2 (the 8K RAM tape in parts: vars.asm's PARTS, the three-ways plan's
; Task 8; this stage is its part 3): loaded by the block in low RAM (LNEXT,
; low.asm), which checks no sum: its own first, once (dsum; the test again
; comes in here too), and the start test again at each entry (LINSET, as
; every part's start: into stage 1's BSS page, before that is taken over).

	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/faults.asm'
	icl '../common/defs.asm'
	.ifdef ROM		; the hint rows' arrows (defs.asm's AR_*): bank 0's
ARB	= $40			; font in ROM has them at SFONTX, $40-$43 (up,
	.else			; down, left, right); the OS's at $5C-$5F
ARB	= AR_UP
	.endif

	.ifdef PART2
PARTS	= 1
LOAD	= S2LOAD		; (dsum's names)
CKSUM	= IMGSUM
	.endif
LDRFOLD	= 1			; report.asm: fold the loader area into bank 1
	.if [.def ROM] .or [.def ONE32]
WRARM	= 1			; report.asm's arm: the result's page comes after a waitrel (stage2.asm's ramdone)
	.endif
	.ifndef ROM		; a cartridge over the RAM (as stage 1: CARTIN):
	.ifdef ONE16		; never a pass. Not the diag cartridge (it tests
CARTRAM	= 1			; the RAM under itself)
	.else
	.ifndef DISK
CARTRAM	= 1
	.endif
	.endif
	.endif
	.ifdef ROM		; S skips the RAM test (as stage 1): on to the
SKIPKEY	= 1			; system tests (tomenu; the 32k+ image: SYS32)
SKIPTO	= no_os			; (the chips' probes first, then tomenu)
	.elseif .def ONE32
SKIPKEY	= 1
SKIPTO	= SYS32+6
	.elseif .def DISK	; (the boot disk: the menu's piece)
SKIPKEY	= 1
SKIPTO	= ramhand
	.endif
	.ifdef ONE16
RESTART	= 1			; report.asm: the end waits for START: again
SHLIB	= 1			; one-load image: stage 1's library (lib.asm)
	.endif
	.ifdef ONE32		; START at the result goes to the menu
GOMENU	= 1
	.elseif .def ROM	; (the cartridge: in another bank, cart/romsum.asm)
GOMENU	= 1
XBANK	= $BFF0
XREQ	= BSS+$FC
	.elseif .def DISK	; (the boot disk: in another piece, src/disk)
GOMENU	= 1
STASH	= BSS+$E3		; (system/common.asm: the tests' results, kept
KEEP	= BSS+$EB		; while the RAM test ran again)
	.endif
	.if .def ONE32
FONT	= $7800			; ROM font copy while the OS is out (above the
S2LOAD	= S2AT			; image, the screen and the BSS page)
S1LOADPG = $08
	.elseif .def ONE16
FONT	= $3800			; ROM font copy while the OS is switched out
S2LOAD	= S2AT
S1LOADPG = $08
	.else
FONT	= $3800			; ROM font copy while the OS is switched out
S2LOAD	= $2000
S1LOADPG = $08
S1KEEP	= BSS+$100		; (PARTS: stage 1's page kept, entry2: above this
	.endif			; one's, RAM stage 1 proved, below the font copy)

	opt h-
	org S2LOAD

; Same header layout as a boot file: stage 1 checks the record count and
; load address, then jumps to S2LOAD+6.
	.byte 0
	.byte NREC
	.word S2LOAD
	.word 0

entry2	sei
	cld
	ldx #$FF
	txs
	.ifdef PARTS		; the block in low RAM there (LNEXT's jmp)? Not:
	lda LNEXT		; this part's own file booted by itself, the bad
	cmp #$4C		; load's code (p2entry.asm says why, and what e2_bad
	bne e2_bad		; sets up for it)
	ldx #0			; stage 1's page: kept at S1KEEP the first time
e2_kp	lda S1BSS,x		; in, put back from there on the test again (the
	ldy e2_sum		; relocate test below marches it: the test again
	beq e2_k1		; took a page of $1B's over, and named a 27K
	lda S1KEEP,x		; XL/XE, PAL, with nine faults: Task 9b)
	sta S1BSS,x
e2_k1	sta S1KEEP,x
	inx
	bne e2_kp
	jsr LINSET
	.endif
	.ifndef ONE16		; (ONE16: the same page)
	ldx #0			; take over stage 1's results
tk_lp	lda S1BSS,x
	sta BSS,x
	inx
	bne tk_lp
	.endif
	.ifdef PARTS		; this part's sum, the first time in (the test
	lda e2_sum		; again finds its code as its tests left it)
	bne e2_ok
	jsr dsum
	beq e2_s1
e2_bad	lda #$3C
	sta PACTL
	lda #0
	sta NMIEN
	sta DMACTL
	tax
e2_cl	sta BSS,x
	inx
	bne e2_cl
	inc LOADERR
	jmp report
e2_s1	inc e2_sum
e2_ok
	.endif
	.ifdef SHLIB
	lda #<ramdraw		; (OPTION's screen: report.asm)
	sta REDRAWV
	lda #>ramdraw
	sta REDRAWV+1
	.endif
	.ifdef SKIPKEY
	lda #0			; (S: from here on only at skip2's safe points,
	sta INRT		; not in the middle of the march)
	.endif
	lda #0			; this stage's result is the tape's last
	sta CONTVEC+1
	.ifdef SKIPKEY		; S in stage 1: no RAM test, on to the tests
	.ifndef ROM		; (the cartridge: below, at rl_go)
	lda SKIPRAM
	beq noskip
	jmp s2_g
noskip
	.endif
	.endif

	lda #C_WORK
	sta COLBK
	.ifndef ONE16		; (ONE16: the page is up, stage 1's)
	jsr ramstart
	ldx #3			; and stage 1's three banks on it
e2_rw	stx RBIT
	jsr ramrow
	ldx RBIT
	inx
	cpx #6
	bne e2_rw
	.endif

; Relocate test: the area stage 1 ran from. Errors are charged to the loader
; area's own entry (the detail's), and BANK 1's line has them with its own.
	.ifdef ROM
rl_go	lda SKIPRAM		; (in ROM: no loader area to test.) S in stage 1,
	bne no_os		; or back from the long test: straight to the
				; chips' probes, with the page up, whose key
				; row GTIA's needs
	.elseif .def ONE16
rl_go	ldx #0			; the page and NOT tests into low RAM
rl_cp	lda pgsrc,x
	sta PGCODE,x
	inx
	cpx #PICLEN
	bne rl_cp
	lda #0
	sta NTPTR
	sta BUFP
	sta NTERR
	lda #>FONT		; the save page: the font copy's, not in use yet
	sta BUFP+1
	lda #S1LOADPG
	sta NTPTR+1
	lda BADMASK+1+FONT/$4000 ; its bank bad: no save page
	beq rl_pg
	ldx #S1TSTART-S1LOADPG
	jsr NTCODE
	lda NTERR
	beq rl_xl
	ldx #S1LOADPG		; (the first page, as the hint)
	jsr rlbad
	jmp rl_xl
rl_pg	lda #0			; page by page, to name the first bad one
	sta NTERR
	jsr PGCODE
	lda NTERR
	beq rl_ok
	ldx NTPTR+1
	jsr rlbad
rl_ok	inc NTPTR+1
	lda NTPTR+1
	cmp #S1TSTART
	bne rl_pg
	beq rl_xl		; (always)
; rlbad: page X failed with the bits in NTERR: the loader area's entry.
rlbad	lda NTERR
	ora BADMASK+LDRIDX
	sta BADMASK+LDRIDX
	lda NTERR		; the march found them (the detail's hint)
	ora MBAD+LDRIDX
	sta MBAD+LDRIDX
	lda ECNTLO+LDRIDX	; the first one: its page, as the detail
	ora ECNTHI+LDRIDX
	bne rb_n
	stx EADRHI+LDRIDX
	lda #0
	sta EADRLO+LDRIDX
	sta EWROTE+LDRIDX
	lda NTERR
	sta EREAD+LDRIDX
rb_n	inc ECNTLO+LDRIDX	; (pages, not bytes)
	bne rb_x
	inc ECNTHI+LDRIDX
rb_x	rts
rl_xl
	.else
rl_go	lda #LDRIDX
	sta CURBANK
	sta BANKOVR
	jsr setfmask
	lda #S1LOADPG
	sta RBS
	lda #S1TSTART
	sta RBE
	jsr split
	jsr march2
	inc INAIA
	lda #0
	sta AIAMODE
	jsr aia
	inc AIAMODE
	jsr aia
	dec INAIA
	lda #0
	sta BANKOVR
	.endif

	.ifdef SKIPKEY
	jsr skip2
	.endif
	lda MACHINE
	.ifdef SHLIB		; (a one-load image: xr.asm in its first part)
	bne e2_os
	jsr b4c0		; a 400/800's RAM at $C000 (a 52K board) is its bank 4
	jmp e2_x
e2_os	jsr underos
e2_x
	.ifdef SKIPKEY
	jsr skip2
	.endif
	jsr xrun		; every extra bank: lines 12 and 13
	.else
	beq no_os
	jsr underos
	.ifdef SKIPKEY
	jsr skip2
	.endif
	jsr xebanks
	.endif
no_os
	.ifdef ROM		; the chips again, as the dead test probes them
	jsr chips		; (Mike's A 4: a key still goes on past a chip
	lda SKIPRAM		; it called bad), into DTRES: the menu's
	beq ch_ok		; (skipped: what was found bad till then alone)
	jsr ramskip
	jmp tomenu
ch_ok
	.endif
	.ifdef WRARM
	jsr waitrel		; (one held from before is up before row 22 names the way on)
	.endif
	.ifdef GOMENU		; the ROM test (or the menu) follows: the code
	lda #3			; three times, then on by itself, for someone
	sta AUTON		; who walked away (a press stops the count)
	.endif
	jsr ramdone
	.ifdef ROM		; R: none where the menu follows (its line 0 is
	lda #0			; the RAM test again)
	.elseif .def ONE32
	lda #0
	.elseif .def DISK
	lda #0
	.elseif .def ONE16	; the 16k tape: the whole RAM test again (stage
	lda #<S1AGAIN		; 1's again); the 8k tape: this stage's tests
	sta RETESTV		; again (stage 1 is in RAM, its results in its
	lda #>S1AGAIN		; BSS: entry2 takes them over again)
	.else
	lda #<entry2
	sta RETESTV
	lda #>entry2
	.endif
	sta RETESTV+1
	.ifdef ROM
	lda #<tomenu		; START: on to the system tests' bank
	sta CONTVEC
	lda #>tomenu
	sta CONTVEC+1
	lda #1			; the page stays up till then
	sta ENDING
	.elseif .def ONE32
	lda #<[SYS32+6]		; START: on to the system tests, in this image
	sta CONTVEC		; (they take the RAM results over as test 0)
	lda #>[SYS32+6]
	sta CONTVEC+1
	lda #1			; the page stays up till then
	sta ENDING
	.elseif .def DISK
	lda #<ramhand		; START: on to the menu's piece
	sta CONTVEC
	lda #>ramhand
	sta CONTVEC+1
	lda #1			; the page stays up till then
	sta ENDING
	.endif
	lda RVERD
	beq fin_ps
	cmp #RS_BAD
	bne fin_nt
	jmp report
fin_ps	jmp pass
fin_nt
	.ifdef CARTRAM
	lda CARTIN		; no fault, but 8K untested: not a pass
	beq notdone
	jmp cartend
	.endif
					; no fault, but BANK 4 CAN'T TEST (the PIA): not
					; complete, yellow (R66), notdone

	icl '../common/notdone.asm'	; the not-complete end

redraw	= ramdraw		; scrtoggle's text screen

	.ifdef SKIPKEY
; skip2: S, between this stage's parts (as stage 1's skipchk).
skip2
				; S, SELECT or left (rdfn's KD_GO, its bit 3: the
	ldx #KD_GO		; three-ways plan), each while its chip answers,
	jsr rdfn		; or an S POKEY latched since the last look, as
	and #8			; skipchk
	bne s2_s
	lda INOK
	lsr
	bcc s2_x
	lda IRQST
	and #$40
	bne s2_x
	lda #0
	sta IRQEN
	lda #$40
	sta IRQEN
s2_key	lda KBCODE
	and #$3F
	cmp #$3E		; S
	bne s2_x
s2_s	inc SKIPRAM
	ldx #$FF
	txs
s2_g
	.ifndef ROM		; (the cartridge: after the chips, no_os)
	jsr ramskip
	.endif
	jmp SKIPTO
s2_x	rts
	.endif

	.ifdef ROM
; tomenu: the menu's bank (XREQ 0: trun). The RAM's results are in DTRES (ramrow.asm).
tomenu	lda #0
	sta XREQ
; The suite's font for the system banks (screen.asm's fontpg: no room for
; it in theirs, and test 1 reads other banks with the screen on): this
; bank's (SFONT, characters 0-63, and at SFONTX the keyboard test's arrows
; and bar) copied once to RAM, the 1K block next to the screen block (the
; RAM test has just tested it, unless S skipped it). The screen shows it
; at once, so the page stays readable across the switch. (No screen
; block: no screen, nothing to copy.)
	lda SCRPG
	beq tm_go
	jsr fontpg
	sta PTR+1
	ldy #0
	sty PTR
tm_f0	lda SFONT,y		; characters 0-63
	sta (PTR),y
	iny
	bne tm_f0
	inc PTR+1
tm_f1	lda SFONT+$100,y
	sta (PTR),y
	iny
	bne tm_f1
	inc PTR+1		; the arrows: +$200, $40-$43, where the page still up has
tm_fa	ldy #$1F		; them (ARB), and +$2E0, $5C-$5F, the system banks'
tm_fl	lda SFONTX,y
	sta (PTR),y
	dey
	bpl tm_fl
	lda PTR
	eor #$E0
	sta PTR
	bne tm_fa
	inc PTR+1		; the bar, $7C: +$3E0
	ldy #$E7
tm_fb	lda SFONTX+$20-$E0,y
	sta (PTR),y
	dey
	cpy #$DF
	bne tm_fb
	jsr fontpg
	sta CHBASE
tm_go	ldx #MENUBK
	jmp XBANK
	.endif


; ---------------------------------------------------------------------------
	.ifdef SHLIB
	icl '../../build/shlib.asm'	; the library's addresses, in stage 1
	.else
RAMBOARD = 1
	icl '../common/lib.asm'
	.endif
	icl '../common/xlram.asm'
	.ifdef PARTS
	icl '../common/dsum.asm'
e2_sum	.byte 0			; 1: this part's sum was right as it came in
	.endif
	.ifdef DISK
DLFETCH	= 1			; (the RAM pieces: the whole loader)
	icl '../disk/dload.asm'
	icl '../disk/ramhand.asm'
	.endif
	.ifdef ONE16
	.ifndef ROM
	icl '../common/pagetest.asm'
	.endif
	.endif
	.ifdef SHLIB
; xrun: every extra bank (xr.asm, in the image's first part): each real one filled, then each read, about 0.3 s a
; bank each way; S between two. A miss goes to the errors' tables as merr's: one of Atari's four, all four there, to
; its bank, 5 to 8; any other to the expansion's entry, XRIDX, its first bad bank's value and bits kept for line 13
; (XBV, DT_XRAM+15), and that another was bad too (XMORE). ramrow.asm's xrow makes the two lines from that. With an
; expansion, line 13 says where a pass is: n OF N, once up for the writes and once for the reads (255 banks take 80 s
; each way; the two words WRITE and READ before it had no room in the cartridge's bank 0).
XPH	= $94			; the pass: 0 write, 1 read
XNO	= $95			; the bank's number in it
xrun	jsr xcount
	ldx #0
	stx XPH
	lda NXB
	bne xu_f
	BOARDID
	cmp #$90
	bne xu_f
	inx
xu_f	stx XNOFF
xu_ph	lda #0
	sta XRV
	sta XNO
xu_b	jsr XR_NEXT
	bne *+5
	jmp xu_e
	inc XNO
	lda NXB
	beq xu_g
	lda #13
	ldx #11
	jsr at
	lda XNO
	jsr xu_d
	lda #<s_xof
	ldy #>s_xof
	jsr puts
	lda X4
	clc
	adc NXB
	jsr xu_d
	lda #0
	jsr putc
xu_g	lda XPH
	bne xu_r
	jsr XR_FILL
	jmp xu_s
xu_r	jsr XR_READ
	lda XRE
	beq xu_s
	ldx #XRIDX
	lda X4
	cmp #4
	bne xu_x
	jsr xfour
	bne xu_x
	lda XRV			; $E3 $E7 $EB $EF: banks 5 to 8
	lsr
	lsr
	and #3
	clc
	adc #5
	tax
	bne xu_c		; (always)
xu_x	lda XBV
	bne xu_m
	lda XRV
	sta XBV
	lda XRE
	sta DT_XRAM+15
	bne xu_c		; (always)
xu_m	inc XMORE
xu_c	lda XRE
	ora BADMASK,x
	sta BADMASK,x
	lda XRE
	ora MBAD,x
	sta MBAD,x
	lda ECNTLO,x
	ora ECNTHI,x
	bne xu_n
	lda XRF			; the first error: where, and what
	sta EADRLO,x
	lda XRF+1
	sta EADRHI,x
	lda XRF+2
	sta EWROTE,x
	lda XRF+3
	sta EREAD,x
xu_n	clc
	lda ECNTLO,x
	adc XRN
	sta ECNTLO,x
	lda ECNTHI,x
	adc XRN+1
	sta ECNTHI,x
	bcc xu_s
	lda #$FF		; (saturates, as merr's)
	sta ECNTLO,x
	sta ECNTHI,x
xu_s
	.ifdef SKIPKEY
	jsr skip2
	.endif
	jmp xu_b
xu_e	inc XPH
	lda XPH
	lsr
	bne xu_o
	jmp xu_ph
xu_o	rts
xu_d	sta DVAL
	lda #0
	sta DVAL+1
	jmp putdec
s_xof	dta d' OF ',$FF
	.endif

	.ifdef ROM
; chips: chipchk (common/chipchk.asm), in test 2's bank (CHIPBK = KBBK:
; system/main.asm's CHIPIN; ruling R58 moved it out of this bank, the
; bank-budget study's BB1 into that one), by a stub in low RAM (CKAT, as
; undercart runs from there: this bank's code is gone while the other is
; in), which switches that bank in, calls its chipchk (CHIPAT: build.py
; reads it from that bank's labels) and switches this one back. A = the
; parts found bad (R_ROMBAD's bits), as chipchk returns it. Uses A, X and
; Y.
CKAT	= $0600			; low RAM (tested; undercart.asm's UCAT, done with)
chips	ldx #ck_len-1
ck_cp	lda ck_src,x
	sta CKAT,x
	dex
	bpl ck_cp
	jmp CKAT
ck_src	sta $D500+CHIPBK	; the chips' bank in (test 2's)
	jsr CHIPAT		; its chipchk
	sta $D500		; bank 0 back (A kept: a bank is picked by the
	rts			; address written, not the value)
ck_len	= *-ck_src
	.endif

	.ifdef SHLIB
	icl '../../build/board.asm'	; (its numbers alone)
	.else
IN_RAM	= 1
	icl '../common/board.asm'
	.endif

	.ifndef ROM		; (in ROM every byte counts: no page alignment)
PADTO	= [[*+2+$FF]/$100]*$100
	.if PADTO-*-2>0
	:[PADTO-*-2] .byte 0
	.endif
	.endif
IMGSUM	.word 0			; mkcas.py: sum of every byte before this
IMGEND
NREC	= [IMGEND-S2LOAD]/128
	.if .def ONE16
BSS	= S1BSS			; one image: stage 1's BSS page is this one's
				; (ONE32: a page in the image, below $4000)
	.else
BSS	= IMGEND
	.endif
	.if .def ONE32
	.if IMGEND>$4000
	.error "stage 2 too big: it must end below $4000 (it runs while a 130XE bank is in at $4000-$7FFF)"
	.endif
	.elseif [>BSS]+1>[>FONT]
	.error "stage 2 too big: $3800-$3FFF must stay free (font copy, screen block)"
	.endif
