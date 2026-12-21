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
;                   CHIPBAD
;   summary         every test on the tape, with the first failure's detail
;
; Then the final code: the loader area counts as bank 1 for the beeps.
; Built with -d:S1BSS=... -d:S1TSTART=... from stage 1's label table.
;
; ONE16 (the 16k tape): not loaded but part of stage 1's image, at S2AT,
; sharing stage 1's BSS page. The relocate test can't march the area it
; runs in, so each page of it is saved in the screen block (tested), given
; March C- and an address-in-page test, and put back, by a copy of the page
; test running from low RAM (common/pagetest.asm). No display: the NOT test.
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
SKIPTO	= tomenu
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
SROW	= BSS+$DB		; summary: row of the item being printed
	.ifdef ROM		; the cartridge: the dead test's quick chip probes
CHIPCK	= 1			; again after the RAM test (chipchk.asm, in the
	.endif			; chips' bank CHIPBK = KBBK: D3's FX5), into CHIPBAD
	.ifdef PIACHK		; RAMPIA: a tape's or a disk's RAM test with the
	.ifndef CHIPCK		; boot's PIA check (D3's FX9; not the cartridge,
RAMPIA	= 1			; whose chip probes name the PIA: CHIPBAD). The
	.endif			; PIA found bad there (PIABAD) is a fault, never
	.endif			; ALL PASSED (R65), and bank 4 NOT CHECKED (OSRAM
				; 3) not a pass (R66): fin and the summary
	.ifdef RAMPIA
	.ifndef CARTRAM
	.error "RAMPIA: the summary's notice shares CARTIN's NEXT line (CARTRAM)"
	.endif
	.endif
	.ifdef ONE32		; START at the summary goes to the menu
GOMENU	= 1
	.elseif .def ROM	; (the cartridge: in another bank, cart/romsum.asm)
GOMENU	= 1
XBANK	= $BFF0
XREQ	= BSS+$FC
STASH	= BSS+$E3		; (system/common.asm: the tests' results, kept
KEEP	= BSS+$EB		; while the RAM test ran again)
	.elseif .def DISK	; (the boot disk: in another piece, src/disk)
GOMENU	= 1
STASH	= BSS+$E3
KEEP	= BSS+$EB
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
	lda #<summary		; (OPTION's screen: report.asm)
	sta REDRAWV
	lda #>summary
	sta REDRAWV+1
	.endif
	.ifdef SKIPKEY
	lda #0			; (S: from here on only at skip2's safe points,
	sta INRT		; not in the middle of the march)
	.endif
	lda #0			; this stage's result is the tape's last
	sta CONTVEC+1
	.ifdef SKIPKEY		; S in stage 1: no RAM test, on to the tests
	lda SKIPRAM
	beq noskip
	jmp SKIPTO
noskip
	.endif

	.ifdef NOCRUMB		; testing: yellow, or the RAM test's crumb (it
	lda #C_YELLOW		; goes on here: defs.asm's CRUMB)
	.else
	lda #CRUMB_RAM
	.endif
	sta COLBK
	lda DISPOK
	beq rl_go
	jsr scr_on
	lda #<s_hrel
	ldy #>s_hrel
	jsr header
	lda #2
	jsr machinfo
	lda #3
	jsr chinfo
	.ifndef ROM
	PRINT 5, 0, s_tldr
	jsr ldrend
	.endif

; Relocate test: the area stage 1 ran from. Errors are charged to the loader
; area's own entry, so the summary can tell it apart from the rest of bank 1.
	.ifdef ROM
rl_go				; (in ROM: no loader area to test)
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
	lda SCRPG
	sta BUFP+1
	lda #S1LOADPG
	sta NTPTR+1
	lda DISPOK		; no display: no tested save page
	bne rl_pg
	sta NTERR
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
	lda DISPOK		; the screen: it was the save page
	beq rl_xl
	jsr scr_on
	lda #<s_hrel
	ldy #>s_hrel
	jsr header
	jmp rl_xl
; rlbad: page X failed with the bits in NTERR: the loader area's entry.
rlbad	lda NTERR
	ora BADMASK+LDRIDX
	sta BADMASK+LDRIDX
	lda NTERR		; the march found them (the summary's hint)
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

	lda MACHINE
	beq no_os
	.ifdef SKIPKEY
	jsr skip2
	.endif
	jsr underos
	.ifdef SKIPKEY
	jsr skip2
	.endif
	jsr xebanks
no_os
	.ifdef CHIPCK		; the chips again, as the dead test probes them
	jsr chips		; (Mike's A 4: a key still goes on past a chip
	sta CHIPBAD		; it called bad), with or without a picture
	.endif
	.ifdef GOMENU		; the ROM test (or the menu) follows: the code
	lda #3			; three times, then on by itself, for someone
	sta AUTON		; who walked away (a press stops the count)
	.endif
	lda DISPOK
	beq fin
	jsr summary
fin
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
	lda #1			; the summary stays up till then
	sta ENDING
	.elseif .def ONE32
	lda #<[SYS32+6]		; START: on to the system tests, in this image
	sta CONTVEC		; (they take the RAM results over as test 0)
	lda #>[SYS32+6]
	sta CONTVEC+1
	lda #1			; the summary stays up till then
	sta ENDING
	.elseif .def DISK
	lda #<ramhand		; START: on to the menu's piece
	sta CONTVEC
	lda #>ramhand
	sta CONTVEC+1
	lda #1			; the summary stays up till then
	sta ENDING
	.endif
	ldx #LDRIDX
fin_lp	lda BADMASK,x
	bne fin_bad
	dex
	bne fin_lp
	.ifdef CHIPCK		; the RAM passed, a chip didn't: a fault, its
	lda CHIPBAD		; code (report.asm), never the charge
	bne fin_bad
	.endif
	.ifdef RAMPIA		; the RAM passed, the PIA didn't at the boot
	lda PIABAD		; (piachk: the machine line's FOUND: ? (PIA
	bne fin_bad		; BAD)): a fault, the doom, never the charge (R65)
	.endif
	.ifdef CARTRAM
	lda CARTIN		; no fault, but 8K untested: not a pass
	beq fin_ps
	jmp cartend
fin_ps
	.endif
	.ifdef RAMPIA		; no fault, but bank 4 NOT CHECKED (OSRAM 3:
	lda OSRAM		; port B didn't switch the OS out): not a pass,
	cmp #3			; and not the RAM's fault (fs rule T5): not
	beq notdone		; complete, yellow (R66)
	.endif
	jmp pass
fin_bad	jmp report

	.ifdef RAMPIA
; notdone: none failed, but a part went unchecked (bank 4, OSRAM 3): "not
; complete", as the system tests' "not every test ran" (system/common.asm's
; partial): steady yellow and the notice (defs.asm's NOTICE: long, short,
; long), then it waits (a press: CONTVEC; R: RETESTV; SELECT or T: the
; notice again). AUTON (the menu next): after that many rounds it goes on
; by itself, as pass does.
notdone	NOTICE
nd_top	lda #50
	sta RCNT
	lda #C_YELLOW
	sta HOLDC
	NCALL RET1, hold
	lda HSEL		; T, SELECT (or a key at the end): the notice
	bne notdone		; again
	.ifdef GOMENU
	lda AUTON		; counting (the menu next): the third round goes
	beq nd_top		; on by itself
	dec AUTON
	bne nd_top
	jmp (CONTVEC)
	.else
	beq nd_top
	.endif
	.endif

redraw	= summary		; scrtoggle's text screen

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
	jmp SKIPTO
s2_x	rts
	.endif

	.ifdef ROM
; tomenu: the RAM faults (banks 1-8) become test 0's items (kept at index
; 8: item = bank), as the system tests' results have them; then the menu.
tomenu	lda #0
	sta MTMP
	ldx #8
tm_lp	asl MTMP
	lda BADMASK,x
	beq tm_n
	inc MTMP
	lda #0
	sta BADMASK,x
tm_n	dex
	bne tm_lp
	lda MTMP
	sta BADMASK+8
	lda KEEP		; the RAM test again, from the menu: the tests'
	beq tm_nk		; results back
	ldx #7
tm_kp	lda STASH-1,x		; (KEEP stays set: trun goes to the menu)
	sta BADMASK,x
	dex
	bne tm_kp
tm_nk	lda #0			; (XREQ 0: trun)
	sta XREQ
; The suite's font for the system banks (screen.asm's fontpg: no room for
; it in theirs, and test 1 reads other banks with the screen on): this
; bank's (SFONT, characters 0-63, and at SFONTX the keyboard test's arrows
; and bar) copied once to RAM, the 1K block next to the screen block (the
; RAM test has just tested it, unless S skipped it). The screen shows it
; at once, so the summary stays readable across the switch. (No screen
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
	inc PTR+1		; the arrows, $5C-$5F: +$2E0
	lda #$E0
	sta PTR
	ldy #$1F
tm_fa	lda SFONTX,y
	sta (PTR),y
	dey
	bpl tm_fa
	inc PTR+1		; the bar, $7C: +$3E0
	ldy #7
tm_fb	lda SFONTX+$20,y
	sta (PTR),y
	dey
	bpl tm_fb
	jsr fontpg
	sta CHBASE
tm_go	ldx #SYSA
	jmp XBANK
	.endif


; Progress lines for xlram.asm.
osprog	lda DISPOK
	beq pg_x
	PRINT 6, 0, s_tos
pg_x	rts
xeprog	lda DISPOK
	beq pg_x
	PRINT 7, 0, s_txe
	rts

; ldrend: "$xxFF", the end of the loader area.
ldrend	lda #S1TSTART-1
	jsr puthex
	lda #<s_ff
	ldy #>s_ff
	jmp puts

; ---------------------------------------------------------------------------
; summary: every test on the tape, then the first failure in detail.
SCOL	= 26			; status column
summary	jsr scr_on
	lda #<s_hsum
	ldy #>s_hsum
	jsr header
	lda #2
	jsr machinfo
	lda #3
	jsr chinfo

	lda #5
	sta SROW
	PRINT 5, 0, s_i1	; got here, so low RAM passed
	lda #<s_pass
	ldy #>s_pass
	jsr puts_st
	lda #6
	sta SROW
	PRINT 6, 0, s_i2	; and so did the display checks (or no summary)
	lda #<s_pass
	ldy #>s_pass
	jsr puts_st

su_banks lda #1
	sta CURBANK
su_bk	clc
	adc #6			; rows 7-9
	sta SROW
	ldx #0
	jsr at
	lda CURBANK		; "3 BANK 1 $0000-$3FFF"
	clc
	adc #$12		; '2' + bank
	jsr putc
	lda #<s_bank
	ldy #>s_bank
	jsr puts
	lda CURBANK
	clc
	adc #$10
	jsr putc
	lda #<s_dol
	ldy #>s_dol
	jsr puts
	lda CURBANK
	sec
	sbc #1
	jsr bankhi
	jsr puthex
	lda #<s_00dash
	ldy #>s_00dash
	jsr puts
	lda CURBANK
	jsr bankhi
	sec
	sbc #1
	jsr puthex
	lda #<s_ff
	ldy #>s_ff
	jsr puts
	lda CURBANK		; present at all?
	sec
	sbc #1
	jsr bankhi
	cmp RAMTOP
	bcc su_have
	lda #<s_none
	ldy #>s_none
	jsr puts_st
	jmp su_next
su_have	jsr bankstat
su_next	inc CURBANK
	lda CURBANK
	cmp #4
	bne su_bk

	.ifndef ROM
	lda #10
	sta SROW
	PRINT 10, 0, s_i7	; loader area
	jsr ldrend
	lda #LDRIDX
	sta CURBANK
	jsr bankstat
	.endif
	lda OSRAM
	.ifdef PIACHK		; (0, not an XL/XE: no XE banks either, XERAM 0;
	beq su_xe		; su_cnt is out of reach with PIACHK's lines)
	.else
	beq su_cnt
	.endif
	lda #11
	sta SROW
	PRINT 11, 0, s_i8
	lda OSRAM
	cmp #2
	beq su_os
	lda #<s_none
	ldy #>s_none
	.ifdef PIACHK		; 3: port B didn't switch the OS out (xlram.asm's
	bcc su_nf		; osoff, D3's FX9): NOT CHECKED, never NOT FOUND
	lda #<s_nchk		; (the PIA's fault: on the cartridge FX5's chip
	ldy #>s_nchk		; probes name it, CHIPBAD)
su_nf
	.endif
	jsr puts_st
	jmp su_xe
su_os	lda #4
	sta CURBANK
	jsr bankstat
su_xe	lda XERAM		; 130XE: one line for banks 5-8
	beq su_cnt
	lda #12
	sta SROW
	PRINT 12, 0, s_i9
	lda BADMASK+5
	ora BADMASK+6
	ora BADMASK+7
	ora BADMASK+8
	bne su_xf
	lda #<s_pass
	ldy #>s_pass
	jsr puts_st
	jmp su_cnt
su_xf	lda #<s_fail		; FAIL and which banks
	ldy #>s_fail
	jsr puts_st
	ldx #5
su_xl	lda BADMASK,x
	beq su_xn
	lda #0
	jsr putc
	txa
	clc
	adc #$10
	jsr putc
su_xn	inx
	cpx #9
	bne su_xl

su_cnt	PRINT 14, 0, s_nfail	; failures, and the first one's detail
	lda #0
	sta DVAL
	sta DVAL+1
	sta CNT			; first failed index
	ldx #LDRIDX
su_cl	lda BADMASK,x
	beq su_cn
	inc DVAL
	stx CNT
su_cn	dex
	bne su_cl
	.ifdef CHIPCK
	lda CHIPBAD		; each bad part counts too
su_pc	tax
	beq su_pd
	lsr
	bcc su_pc
	inc DVAL		; (C kept)
	bcs su_pc
su_pd
	.endif
	.ifdef RAMPIA		; the PIA its boot found bad counts too, as the
	lda DVAL		; cartridge's chips do (R65; PIABAD is 0 or 1)
	clc
	adc PIABAD
	sta DVAL
	.endif
	jsr putdec
	lda CNT
	bne su_det
	.ifdef RAMPIA
	lda PIABAD		; the RAM passed, the PIA didn't at the boot (the
	beq su_pg		; machine line's FOUND: ? (PIA BAD)): never ALL
	PRINT 16, 0, s_rampia	; PASSED (R65): RAM PASSED  PIA BAD
	jmp su_end
su_pg
	.endif
	.ifdef CARTRAM
	lda CARTIN		; none failed, but 8K untested: no ALL PASSED
	beq su_ok
	PRINT 16, 0, s_cartln
su_nx				; (RAMPIA: bank 4 NOT CHECKED's notice too)
	.ifndef GOMENU
	lda #17			; "NEXT: ...": s_nextok without "ALL PASSED. "
	ldx #0
	jsr at
	lda #<[s_nextok+12]
	ldy #>[s_nextok+12]
	jsr puts
	.endif
	jmp su_end
su_ok
	.endif
	.ifdef RAMPIA
	lda OSRAM		; bank 4 NOT CHECKED (OSRAM 3): not complete,
	cmp #3			; never ALL PASSED (R66): its notice, as
	bne su_ap		; CARTIN's, and the next tape
	PRINT 16, 0, s_os4nc
	jmp su_nx
	.endif
	.ifdef CHIPCK
	lda CHIPBAD		; the RAM passed, a chip didn't: never ALL
	beq su_ap		; PASSED: RAM PASSED and the parts, BAD
	PRINT 16, 0, s_rampas
	lda CHIPBAD
	jsr putparts
	jmp su_end
	.endif
su_ap	PRINT 16, 0, s_nextok
	jmp su_end
su_det	sta CURBANK
	.ifdef CHIPCK
	lda CHIPBAD		; the RAM failed and a chip too (ruling R57): both
	beq su_dt		; named, on a row of their own (15, over the RAM's
	PRINT 15, 0, s_ramfl	; detail): RAM FAILED  POKEY PIA BAD
	lda CHIPBAD
	jsr putparts
su_dt
	.endif
	PRINT 16, 0, s_detail
	lda CURBANK
	cmp #LDRIDX
	beq su_dl
	cmp #5
	bcc su_mb
	lda #<s_xe
	ldy #>s_xe
	jsr puts
su_mb	lda #<s_bank
	ldy #>s_bank
	jsr puts
	lda CURBANK
	clc
	adc #$10
	jsr putc
	jmp su_dd
su_dl	lda #<s_ldr
	ldy #>s_ldr
	jsr puts
su_dd	lda #16
	sta RROW
	jsr faildetail
	PRINT 21, 0, s_nextbad
su_end
				; the three ways (the three-ways plan): row 22 go
	PRINT 22, 0, s_go22	; on (GOMENU; while it counts, by itself after
	.ifdef GOMENU		; three codes) or the test again, row 23 the
	lda AUTON		; tones and the flash (the count gone after a
	beq su_na		; press: OPTION's redraw)
	lda #<s_auto
	ldy #>s_auto
	jsr puts
su_na
	.endif
	PRINT 23, 0, s_toggle2
	rts

; bankhi: A = bank-1 (0-3) -> A = its first page ($00/$40/$80/$C0).
bankhi	asl
	asl
	asl
	asl
	asl
	asl
	rts

; bankstat: PASS, or FAIL and the bad bits (as $xx if more than 3), for
; CURBANK, at the status column of the current row.
bankstat ldx CURBANK
	lda BADMASK,x
	bne bs_fail
	.ifdef CARTRAM
	cpx #3			; bank 3 under a cartridge: 8K of it untested
	bne bs_ps
	lda CARTIN
	beq bs_ps
	lda #<s_cartway
	ldy #>s_cartway
	jmp puts_st
bs_ps
	.endif
	lda #<s_pass
	ldy #>s_pass
	jmp puts_st
bs_fail	lda #<s_fail
	ldy #>s_fail
	jsr puts_st
	ldx CURBANK
	lda BADMASK,x
	jsr popcnt
	cpx #4
	bcs bs_hex
	jmp putbits
bs_hex	lda #<s_dol
	ldy #>s_dol
	jsr puts
	ldx CURBANK
	lda BADMASK,x
	jmp puthex

; puts_st: print A/Y at the status column of row SROW.
puts_st	pha
	tya
	pha
	lda SROW
	ldx #SCOL
	jsr at
	pla
	tay
	pla
	jmp puts

; ---------------------------------------------------------------------------
	.ifdef SHLIB
	icl '../../build/shlib.asm'	; the library's addresses, in stage 1
	.else
	icl '../common/lib.asm'
	.endif
	icl '../common/bits.asm'
	icl '../common/detail.asm'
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
	.ifdef CHIPCK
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

	.ifdef ROM
s_hrel	dta d'RAM TEST',$FF
	.else
s_hrel	dta d'LOADER AREA',$FF
	.endif
s_hsum	dta d'SUMMARY',$FF
s_tldr	dta d'TESTING LOADER AREA $0800-$',$FF
s_i1	dta d'1 LOW RAM $0000-$07FF',$FF
s_i2	dta d'2 DISPLAY CHECKS',$FF
s_i7	dta d'6 LOADER AREA $0800-$',$FF
s_i8	dta d'7 BANK 4 $C000-$FFFF',$FF
s_i9	dta d'8 130XE BANKS 5-8',$FF
s_xe	dta d' XE',$FF
s_bank	dta d' BANK ',$FF
s_ldr	dta d' LOADER AREA',$FF
s_dol	dta d' $',$FF
s_00dash dta d'00-$',$FF
s_ff	dta d'FF',$FF
s_pass	dta d'PASS',$FF
s_fail	dta d'FAIL'*,$FF
s_none	dta d'NOT FOUND',$FF
	.ifdef PIACHK
s_nchk	dta d'NOT CHECKED',$FF
	.endif
s_tos	dta d'TESTING RAM UNDER THE OS ROM',$FF
s_txe	dta d'TESTING 130XE BANKS',$FF
s_nfail	dta d'FAILURES: ',$FF
s_detail dta d'DETAIL:',$FF
	.ifdef CHIPCK
s_rampas dta d'RAM PASSED ',$FF	; (then putparts: ' POKEY PIA BAD')
s_ramfl	dta d'RAM FAILED ',$FF
	.endif
	.ifdef RAMPIA		; (R65: as the cartridge's chips line; R66)
s_rampia dta d'RAM PASSED  PIA BAD',$FF
s_os4nc	dta d'RAM PASSED  BANK 4 NOT CHECKED (PIA)',$FF
	.endif
	.ifdef GOMENU
s_nextok dta d'ALL PASSED',$FF
s_nextbad dta d'FIX THIS FIRST',$FF
	.elseif .def ONE16
s_nextok dta d'ALL PASSED. NEXT: DIAG-16K-02-SYSTEM',$FF
s_nextbad dta d'FIX THIS FIRST',$FF
	.else
s_nextok dta d'ALL PASSED. NEXT: DIAG-8K-02-ROM',$FF
s_nextbad dta d'FIX THIS FIRST',$FF
	.endif
				; (ARB: this image's font's up arrow, then down,
	.ifdef GOMENU		; left, right)
s_go22	dta d'SPACE/START/',ARB+3,d'=GO ON',$FF
s_auto	dta d' OR WAIT 3 CODES',$FF
	.else
s_go22	dta d'R/START/',ARB+3,d'=RETEST',$FF
	.endif
s_toggle2 dta d'T/SELECT/',ARB+1,d'=TONES  F/OPTION/',ARB,d'=FLASH',$FF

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
