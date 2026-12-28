; A8 DIAG tape 1, stage 1: boot and RAM, abstract (beep/flash) reporting.
;
;   green + chirp       alive: the CPU is running the loaded code
;   blue                testing (a hang shows blue)
;   red + beep code     fail; see report.asm for the code
;   green + jingle      pass; then one long flash per 16K bank tested
;
; Once low RAM passes it checks the display (VCOUNT, a 1K screen block) and
; runs the RAM test with text progress and results; if the display checks
; fail it stays beeps-only. The result screen is the picture check: the
; code flashes and repeats until START, which says someone can see it.
; OPTION switches between the text and full-screen flashes.
;
; Build flags (mads -d:NAME=value):
;   FAULT_BANK=0..4, FAULT_BIT=1..8   inject a stuck bit; bank 0 = low RAM
;   FAST=1                            skip the $55/$AA march pass
;   ONE16=1                           the 16k tape, one boot file: stage 2
;                                     is in the image (PAYAT), no loader;
;                                     it page-tests this stage's RAM
;   ONE32=1 (with ONE16)              the 32k+ tape: the same, with the
;                                     system tests in the image too
;   ROM=1 (with ONE16)                the cartridge's bank 0: runs from ROM
;                                     at $A000 (cart/romsum.asm), BSS at
;                                     $0800; START at the result goes to
;                                     the menu's bank. Its screens' font is
;                                     the suite's own, in this bank (SFONT,
;                                     screen.asm)
;   DISK=1                            a boot disk's RAM piece (src/disk):
;                                     at $0900, BSS at $0800 (the results
;                                     page every piece shares); with ONE16
;                                     RAM16 (16K and up), without it RAM8,
;                                     the 8K machine's, in two pieces (the
;                                     three-ways plan's Task 7: one had no
;                                     room for the start test, inset, and
;                                     the three ways' reads): the boot and
;                                     the tests (R8TEST), which loads
;   SUM8=1 (with DISK)                RAM8's summary: the results screen,
;                                     its code and its wait by the three
;                                     ways, the hand-over to the menu's
;                                     piece (ramhand). R8TOP: R8TEST's
;                                     TSTART (build.py, from its labels)
;   PART2=1                           the 8K RAM tape's program (vars.asm's
;                                     PARTS; the three-ways plan's Task 8:
;                                     8K won't hold this stage with the
;                                     start test and the three ways'
;                                     reads): the tape's start part
;                                     (common/part1.asm) boots and loads
;                                     this over itself. No entry, chirp or
;                                     image sum of its own (boot.asm): its
;                                     sum by dsum, then as the test again
;                                     (again): low RAM, the RAM's size, the
;                                     start test (LINSET, in low RAM), the
;                                     machine, the display, the RAM test.
;                                     Its stage 2 (16K and up; the tape's
;                                     part 3) is loaded by the block in low
;                                     RAM too (LNEXT: load2). Its summary
;                                     on 16K and up is the one screen with
;                                     four functions (the spec's S2b: S2B,
;                                     report.asm)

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
NOFONT	= 1			; (display.asm: no test 1 after this one)
S2B	= 1			; (report.asm: its summary's four functions)
	.endif
	.ifdef ONE16		; a one-load image: its later parts use this
SHLIB	= 1			; part's library (lib.asm)
XR	= 1			; and it finds and tests every extra bank and an XL/XE's MMU (xr.asm; ramrow.asm's lines 7, 12 and 13)
RAMBOARD = 1			; and its page is the board's (ramrow.asm; the 8K
	.elseif .def DISK	; RAM8's two pieces (above)
	.ifdef SUM8
NORAMT	= 1			; (lib.asm: no RAM test engine in the summary)
WANTDSUM = 1			; (dload.asm: it checks its own sum, as a
	.else			; system piece does)
R8TEST	= 1
NOPASS	= 1			; (report.asm: no result waits here, so no pass)
	.endif
	.endif

KEEP	= BSS+$EB		; (system/common.asm)
	.ifdef ROM		; S skips the RAM test, on the cartridge, the boot
SKIPKEY	= 1			; disk and the 32k+ tape (ramtest.asm
	.elseif .def ONE32	; looks at it every page)
SKIPKEY	= 1
	.elseif [.def DISK] .and [.not .def SUM8]
SKIPKEY	= 1
	.endif
	.ifdef ROM		; the suite's own font, in this bank (screen.asm)
SFONTIN	= 1
	.endif
	.ifdef ROM		; the long test's way back: no RAM test, the menu
BACKMK	= 1
	.elseif [.def DISK] .and [.def ONE16]	; (RAM16: the long test needs
BACKMK	= 1			; 16K and comes back to it, never to RAM8, which is
	.endif			; full: the mark's 20 bytes are its room)
	.ifdef DISK		; (display.asm, report.asm: a boot disk's RAM
RAMPC	= 1			; piece, RAM8 or RAM16)
	.endif
	.ifndef ROM		; a cartridge over the RAM: the warning, and never
	.ifdef ONE16		; a pass (cartchk, report.asm's cartend). Not the
CARTRAM	= 1			; diag cartridge (it tests the RAM under itself)
	.else			; nor RAM8 (under 16K the RAM never reaches it)
	.ifndef DISK
CARTRAM	= 1
	.endif
	.endif
	.endif
	.ifdef ONE16		; where S and the long test's way back go on to:
RAMEND	= PAYAT+6		; stage 2, in the image
	.elseif .def DISK	; (RAM8: its summary's piece, which goes on to
	.ifndef SUM8		; the menu's)
RAMEND	= tosum
	.endif
STASH	= BSS+$E3		; (system/common.asm: the tests' results, kept
				; while the RAM test runs again)
LDRFOLD	= 1			; report.asm: its own RAM (LDRIDX) beeps as bank 1
	.endif
	.if [.def ROM] .or [.def ONE32]
WRARM	= 1			; report.asm's arm: the result's page comes after a waitrel (stage2.asm's ramdone)
	.endif
	.ifdef DISK		; the last result entry the final code looks at
	.ifndef ONE16
RESLAST	= LDRIDX		; (RAM8: its own RAM too)
	.endif
	.endif
	.ifndef RESLAST
RESLAST	= 4
	.endif
	.ifdef ROM		; (the font at SFONT: the gap before it filled)
	opt h-f+
	.else
	opt h-
	.endif
	.ifdef ROM
LOAD	= $A000
	org LOAD
	jmp entry		; power-on
	jmp again		; from the menu: the RAM test again
; XBGO: the extra banks' bank (cart/xrbank.asm: xr.asm's count, test and MMU test, which this bank has no room
; for), entry Y of its four, and back. The bank comes in between two instructions: it has its call and the
; switch back to this one at the same addresses, and the rts after them is this bank's again. A, X, Y and the
; flags come back as the entry left them.
XBGO	sta $D500+XRBK
	:6 nop			; (there: jsr its entry / sta $D500)
	rts
	.if XBGO<>$A006
	.error "XBGO is xrbank.asm's too"
	.endif
	.else
	.ifdef DISK
LOAD	= $0900
	.else
LOAD	= $0800
	.endif
	org LOAD

; Cassette boot header. The OS reads NREC records to LOAD, then JSRs LOAD+6.
; We never return, so CASINI and DOSVEC are never used. (DISK: the same
; header; the disk loader enters at LOAD+6, or LOAD+9 from the menu.)
	.byte 0
	.byte NREC
	.word LOAD
	.word init_rts
	.ifdef SUM8
	jmp r8sum		; (from R8TEST, LOAD+6)
	jmp r8sum
	.elseif .def DISK
	jmp entry		; power-on, or back from the long test
	jmp again		; from the menu: the RAM test again
	.endif
	.endif

	.ifdef SUM8
; r8sum: RAM8's summary, from R8TEST's loader, interrupts off: everything the
; boot and the tests found is in the results page ($0800), the screen block
; above the pieces. This piece's sum first, as a system piece's (dsum). S
; in the RAM test (SKIPRAM): no summary, the menu's piece.
r8sum	sei
	cld
	ldx #$FF
	txs
	inx			; RAM8's name for the screen: its text is not here (dload.asm's dl_go, which RAM8
	stx HDT+1		; has no byte for)
	jsr dsum
	beq sm_ok
	inc LOADERR
	jmp report
sm_ok	lda SKIPRAM
	beq sm_sh
	jmp ramhand
sm_sh
	.else
	.ifdef PART2		; from the start part's loader (low.asm), LOAD+6,
				; interrupts off, low RAM proved by that part: the
				; block in low RAM there and this program's sum
				; (else the bad load's code), then as the test again
	icl '../common/p2entry.asm'
	jmp again
	.endif
	icl '../common/boot.asm'
	jsr dprereq
	.ifdef ROM
	jsr ucsize		; the RAM under the cartridge, in the RAM count
	.endif			; (even when the RAM test is skipped)
	.ifdef XR
	jsr xcount		; the extra banks too: X4, NXB (the menu's total)
	lda MACHINE
	bne st_52
	lda #$C0		; and a 400/800's RAM at $C000 (a 52K board; an Incognito set so): 4K more
	jsr ramat
	bcs st_52
	lda RAMK
	adc #4			; (C clear)
	sta RAMK
st_52
	.endif
	.ifdef SKIPKEY		; (the keyboard latch is on: boot.asm)
	.ifdef BACKMK
	lda $07FE		; back from the long memory test (tape2's
	cmp #$5A		; backcart): no RAM test, the menu
	bne rt_nb
	lda $07FF
	cmp #$A5
	bne rt_nb
	sta $07FE		; (once)
	inc SKIPRAM
	inc KEEP		; (the menu, not the ROM test: system/common.asm)
	.ifdef ROM
	jsr ramstart		; (the chips' probes, GTIA's, need lit text)
	.endif
	jmp RAMEND
rt_nb
	.endif
	inc INRT		; (not before: the screen block's march, in
	jsr skipchk		; dprereq, must run to the end)
	.endif
	.ifdef ROM
	jsr undercart		; the 8K under the cartridge (cart/undercart.asm)
	.endif
	.ifdef CARTRAM
	jsr cartchk		; a cartridge over the RAM: CARTIN, the warning
	.endif
	.ifdef ONE16
	lda #C_WORK		; (with no display it is drawn to nowhere)
	sta COLBK
	jsr ramstart
	jsr held		; (the cartridge's: after the font)
	.else
	lda DISPOK		; no display: beeps only (ANTIC stays off)
	beq rt_go
	jsr ramscreen
rt_go
	.endif
	jsr ramtest
	.endif
	.ifdef ONE16
	jmp PAYAT+6		; no result here: stage 2's page (ramdone) has it
	.elseif .def R8TEST	; RAM8: its own RAM too, then its summary's piece
	jsr ownram		; (S, skipchk: straight to it)
tosum	lda DISPOK		; (the RAM test's screen again while the summary
	beq ts_ld		; loads: ownram saved its pages in the screen
	jsr ramscreen		; block, whose top rows show the last one)
ts_ld	ldx #P_SUM8
	lda #6
	jmp dchain
	.else
	.ifdef DISK		; RAM8's summary: then the menu's piece, by itself
				; after three codes or at a press (no R: the menu
	lda #<ramhand		; has line 0)
	sta CONTVEC
	lda #>ramhand
	sta CONTVEC+1
	lda #1
	sta ENDING
	lda #3
	sta AUTON
	.else
	lda RAMTOP		; 16K and up: a key goes on to
	cmp #$40		; stage 2. 8K: the end, nothing to press; the
	bcc rt_8k		; results' stage 2 line says what to load next
	lda #<load2
	sta CONTVEC
	lda #>load2
	sta CONTVEC+1
	bne rt_res
rt_8k	lda #<s_l2_8k
	sta L2MSG
	lda #>s_l2_8k
	sta L2MSG+1
rt_res	lda #<again		; R: the RAM test again
	sta RETESTV
	lda #>again
	sta RETESTV+1
	.endif
	lda DISPOK
	beq final
	jsr results
final	ldx #RESLAST
res_lp	lda BADMASK,x
	bne res_bad
	dex
	bne res_lp
	.ifdef CARTRAM
	lda CARTIN		; no fault, but 8K untested: not a pass
	beq res_ps
	jmp cartend
res_ps
	.endif
	jmp pass
res_bad	jmp report
	.endif

	.ifdef R8TEST		; (scrtoggle's text screen; R8TEST: no result
redraw	= ramscreen		; waits in it. ONE16: no results here, stage 2's
	.elseif .not .def ONE16	; summary has them)
redraw	= results
	.endif

	.ifndef ONE16
	.ifndef DISK
; load2: a go-on at the summary, 16K and up: stage 2 (the tape's part 3),
; into bank 1 above this program ($2000), which this stage has just tested:
; not with bank 1 bad. By the block in low RAM (LNEXT, low.asm: its own
; LOADING... on row 23, and its message and three ways if it won't read);
; stage 2 checks its own sum. (loader.asm did this until the three-ways
; plan's Task 8: no room for it here with the three ways' reads.)
load2	lda #0			; from here on a result is final
	sta CONTVEC+1
	lda BADMASK+1
	beq l2_go
	lda #<s_l2_bad
	sta L2MSG
	lda #>s_l2_bad
	sta L2MSG+1
	lda SCRON
	beq l2_end
	jsr results
l2_end	jmp final
l2_go	lda SCRON
	beq l2_ld
	lda #22			; (the summary's ways are over)
	jsr clrrow
l2_ld
	icl '../common/lscreen.asm'
	lda #$20
	jmp LNEXT
	.endif
	.endif

	.ifdef R8TEST
	.ifndef ONE16
; ownram: RAM8's own RAM, the results page ($0800) up to TSTART, which the
; RAM test (from TSTART up) can't march: page by page, as the long test
; does (common/pagetest.asm, from a copy in low RAM): each page saved in
; the screen block (tested), March C- and an address-in-page test, put
; back. No display (no tested block to save in): the NOT test. Faults go
; to this piece's own entry (LDRIDX), which beeps as bank 1 (LDRFOLD).
; (The summary's piece, SUM8, shows them: the pages it lies in are tested
; here, before it loads; a fault there fails its sum, as RAM8's own.)
ownram	ldx #0
or_cp	lda pgsrc,x
	sta PGCODE,x
	inx
	cpx #PICLEN
	bne or_cp
	lda #0
	sta NTPTR
	sta BUFP
	sta NTERR
	lda SCRPG
	sta BUFP+1
	lda #>BSS
	sta NTPTR+1
	lda DISPOK
	bne or_pg
	ldx #TSTART-[>BSS]
	jsr NTCODE
	jmp orbad
or_pg	lda #0
	sta NTERR
	jsr PGCODE
	jsr orbad
	jsr skipchk		; (S, SELECT or left: no more of it. An 8K machine's
				; bank test is over within a second of its screen,
				; this is the test's long part: without a look
				; here a tap after the text was never taken, the
				; three-ways plan's Task 7)
	inc NTPTR+1
	lda NTPTR+1
	cmp #TSTART
	bne or_pg
	rts
orbad	lda NTERR		; (bad bits: this piece's own entry)
	ora BADMASK+LDRIDX
	sta BADMASK+LDRIDX
	rts
	.endif
	.endif

; again: the whole RAM test once more, from the low RAM test on (R at its
; results, here or on stage 2's page). The image is intact (the page test put every page
; back), so no reload and no image checksum: fresh results, then as at boot.
	.ifndef SUM8		; (the boot, the display's checks and the RAM
				; test: not in RAM8's summary)
again	sei
	.ifdef SKIPKEY		; the keyboard latch: S counts from now
	lda #$40
	sta IRQEN
	.endif
	lda #0
	sta NMIEN
	sta DMACTL
	tax
ag_cl	cpx #$E0		; (not $E0-$F3: the system tests' state and their
	bcc ag_c		; results, which wait there while this runs)
	cpx #$F4
	bcc ag_n
ag_c
	.ifdef ROM		; (nor the dead test's input status, INSTAT: the boot
	cpx #INSTATO		; again starts from it, inboot; a tape's or disk's
	beq ag_n		; inset fills its own afresh: the three-ways plan's
	.endif			; Task 2b)
	sta BSS,x
ag_n	inx
	bne ag_cl
	lda #$08
	sta SPKPH
	lda #C_WORK
	sta COLBK
	.ifdef DISK
	jmp ck_go		; (just loaded again: its sum first)
	.else
	jmp lowram
	.endif
	icl '../common/display.asm'

; ---------------------------------------------------------------------------
; RAM test, bank by bank (16K each) from TSTART to RAMTOP, minus the screen
; block (tested in findscr). Below TSTART is low RAM (tested) and this stage.
ramtest	lda RAMTOP		; one long beep per 16K bank at a pass, every bank
	clc			; the RAM reaches: bank 1 too when this stage sits
	adc #$3F		; over all of its part (the 32k+ image, above
	asl			; $4000). (XL/XE banks 4-8: xlram.asm adds them.)
	rol
	rol
	and #3
	sta NBANKS
	lda #1
	sta CURBANK
rt_bank	jsr bankrange
	bcs rt_next
	.ifndef ONE16
	jsr showbank
	.endif
	jsr split
	lda RNGN
	beq rt_next
	jsr setfmask
	jsr march2
rt_next
	.ifdef ONE16
	ldx CURBANK		; its line
	inx
	inx
	jsr ramrow
	.endif
	inc CURBANK
	lda CURBANK
	cmp #4
	bne rt_bank

; Address-in-address over everything at once, so a bank that mirrors
; another (an address-line or decoder fault) shows up too.
	lda #TSTART
	sta RBS
	lda RAMTOP
	sta RBE
	jsr split
	inc INAIA
	lda #0
	sta AIAMODE
	jsr aia
	inc AIAMODE
	jsr aia
	dec INAIA
	rts
	.endif

; bankrange: RBS/RBE = the pages of bank CURBANK to test. C set if none.
bankrange lda CURBANK
	sec
	sbc #1
	asl
	asl
	asl
	asl
	asl
	asl
	cmp #TSTART
	bcs br_s
	lda #TSTART
br_s	sta RBS
	lda CURBANK
	asl
	asl
	asl
	asl
	asl
	asl
	cmp RAMTOP
	bcc br_e
	lda RAMTOP
br_e	sta RBE
	lda RBS
	cmp RBE
	rts


; ---------------------------------------------------------------------------
; Text screens for the RAM test.
	.ifdef SKIPKEY
; skipchk: S pressed: no RAM test (or no more of it). Stage 2 sees SKIPRAM
; and goes straight on (at power on: the ROM test; from the menu: the menu),
; and the menu shows the RAM as SKIPPED.
; A key held now, or pressed since the last look (the latch). Only A is used.
; INOKS (the three-ways plan): S, SELECT or a stick's left (rdfn's KD_GO,
; its bit 3), each only while its chip answers (with POKEY out a random bus
; reads S, FX5-S; a key held at the boot; the flow-first plan's Tasks 17,
; 19), and an S POKEY latched since the last look (a tap where none looks:
; the address test). Uses A, X; Y 0 after (m_up's).
skipchk	lda INRT
	beq sk_x
	ldx #KD_GO
	jsr rdfn
	ldy #0
	and #8
	bne sk_s
	lda INOK
	lsr
	bcc sk_x
	lda IRQST
	and #$40
	bne sk_x
	lda #0			; (the latch: off and on again clears it)
	sta IRQEN
	lda #$40
	sta IRQEN
sk_key	lda KBCODE
	and #$3F		; (with or without SHIFT, CONTROL)
	cmp #$3E		; S
	bne sk_x
sk_s	inc SKIPRAM
	jmp RAMEND		; (stage 2 sets the stack up again; RAM8: ramhand)
sk_x	rts
	.endif
	.ifdef ROM
IBAT	= $0600			; boot.asm's stub, in low RAM: test 2's bank's
ib_src	sta $D500+CHIPBK	; inboot (chipchk.asm; INBAT: build.py, from
	jsr INBAT		; that bank's labels), then bank 0 back (A kept:
	sta $D500		; a bank is picked by the address written)
	rts
ib_len	= *-ib_src
	.endif

	.ifndef ONE16
ramscreen jsr scr_on
	lda #C_WORK
	sta COLBK
	lda #<s_hram
	ldy #>s_hram
	jsr header
	.ifdef SKIPKEY
	PRINT 23, 0, s_skip
	.endif
	jmp held
	.endif
	.ifndef ROM
	icl 'held.asm'
	.endif

	.ifdef CARTRAM
; cartchk: a cartridge over the RAM? The RAM stops at $A000 (RAMTOP, from
; boot.asm's probe) and a cartridge is there: XL/XE, TRIG3 (the slot's
; RD5; INOKS: with GTIA's port untrusted, slotrom); 400/800, slotrom.
; Then the 8K under it can't be tested (nothing switches a plain
; cartridge out): CARTIN, and the warning, with ANTIC off
; so the whole screen flashes (ramscreen turns it back on). A 40K 800 with
; a cartridge counts too: it can't be told apart, and the advice is the
; same.
cartchk	lda RAMTOP
	cmp #$A0
	bne cc_x
	lda MACHINE
	beq cc_800
				; (TRIG3 is GTIA's: while INOK trusts its port,
	lda #2			; bit 1; else the slot judged by its ROM, as a
	bit INOK		; 400/800's: the flow-first plan's Task 19)
	beq cc_800
	lda $D013		; TRIG3: 1 = a cartridge in the slot
	lsr
	bcc cc_x
	bcs cc_in
cc_800	jsr slotrom
	bcc cc_x
cc_in	inc CARTIN
	lda #0
	sta DMACTL
	jmp typing
cc_x	rts
	icl '../common/slotrom.asm'
	.endif

	.if [.not .def SUM8] .and [.not .def ONE16]
showbank lda DISPOK
	beq sb_x
	PRINT 5, 0, s_testing
	lda CURBANK
	clc
	adc #$10
	jmp putc
sb_x	rts
	.endif

	.if [.not .def ONE16] .and [.not .def R8TEST]
; results: one line per bank (plus the bad bits for a failed one), then the
; overall result. The full detail (first error, hint) is on stage 2's page (ramrow.asm).
;   BANK 2 $4000-$7FFF  FAIL
;    FIRST $4000 W $00 R $10 X $10 HI
;    ERRORS 65535  BITS D4
;    ONE BIT: ONE RAM CHIP
results	jsr ramscreen
	PRINT 4, 0, s_legend
	lda #6
	sta RROW
	lda #1
	sta CURBANK
rs_bank	lda RROW
	ldx #0
	jsr at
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
	lda CURBANK		; $(b-1)*40 00 - $(b*40-1) FF
	sec
	sbc #1
	asl
	asl
	asl
	asl
	asl
	asl
	jsr puthex
	lda #<s_00dash
	ldy #>s_00dash
	jsr puts
	lda CURBANK
	asl
	asl
	asl
	asl
	asl
	asl
	sec
	sbc #1
	jsr puthex
	lda #<s_ff
	ldy #>s_ff
	jsr puts
	jsr bankrange
	bcc rs_found
	lda #<s_none
	ldy #>s_none
	jsr puts
	jmp rs_next
rs_found ldx CURBANK
	lda BADMASK,x
	bne rs_fail
	.ifdef CARTRAM
	cpx #3			; bank 3 under a cartridge: 8K of it untested
	bne rs_ps
	lda CARTIN
	beq rs_ps
	lda #<s_cartway
	ldy #>s_cartway
	jsr puts
	jmp rs_next
rs_ps
	.endif
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	jmp rs_next
rs_fail	lda #<s_fail
	ldy #>s_fail
	jsr puts
	jsr bitsline
rs_next	inc RROW
	inc CURBANK
	lda CURBANK
	cmp #4
	beq rs_end
	jmp rs_bank

rs_end
	.ifdef DISK		; RAM8: its own RAM (a 400/800: no bank 4)
	lda RROW
	ldx #0
	jsr at
	lda #<s_own
	ldy #>s_own
	jsr puts
	lda #R8TOP-1		; (R8TEST's TSTART: build.py)
	jsr puthex
	lda #<s_ff
	ldy #>s_ff
	jsr puts
	lda #LDRIDX
	sta CURBANK
	lda BADMASK+LDRIDX
	bne rs_of
	lda #<s_pass
	ldy #>s_pass
	jsr puts
	jmp rs_tot
rs_of	lda #<s_fail
	ldy #>s_fail
	jsr puts
	jsr bitsline
rs_tot	PRINT 22, 0, s_go22	; the three ways (the three-ways plan), as stage
	lda AUTON		; 2's summary: row 22 go on (while it counts, by
	beq rs_na		; itself after three codes: gone after a press,
	lda #<s_auto		; OPTION's redraw), row 23 the tones and the flash
	ldy #>s_auto
	jsr puts
rs_na	PRINT 23, 0, s_toggle
	.else
	lda MACHINE
	beq rs_tot
	lda RROW
	ldx #0
	jsr at
	lda #<s_bank4
	ldy #>s_bank4
	jsr puts
rs_tot	lda CONTVEC+1		; the three ways (the three-ways plan), rows 22
	beq rs_end2		; and 23. 16K and up, stage 2 next: the one screen
	PRINT 22, 0, s_go22	; with four functions (the spec's S2b: go on, and
	PRINT 23, 0, s_toggle	; the test again by R, OPTION, left; the tones;
	jmp rs_l2		; the flash by F and up only). An end: the test
rs_end2	PRINT 22, 0, s_rt22	; again by R, START, right
	PRINT 23, 0, s_toggle2
rs_l2	lda L2MSG+1		; why stage 2 didn't run (row 18: 22 is the ways')
	beq rs_res
	PRINT 18, 0, s_l2pre
	lda L2MSG
	ldy L2MSG+1
	jsr puts
	.endif
rs_res
	PRINT 20, 0, s_result
	ldx #RESLAST
rs_any	lda BADMASK,x
	bne rs_some
	dex
	bne rs_any
	.ifdef CARTRAM
	lda CARTIN		; none failed, but 8K untested: the line in
	beq rs_ap		; place of the result
	lda #20
	ldx #0
	jsr at
	lda #<s_cartln
	ldy #>s_cartln
	jmp puts
rs_ap
	.endif
	lda #<s_allpass
	ldy #>s_allpass
	jmp puts
rs_some	lda #<s_somefail
	ldy #>s_somefail
	jmp puts

	.endif

; ---------------------------------------------------------------------------
; Strings, in screen codes ($FF ends).
	.ifndef ONE16
s_hram	dta d'RAM TEST',$FF
	.ifdef SKIPKEY
				; (the three ways: the three-ways plan; ARB: this
s_skip	dta d'S/SELECT/',ARB+2,d'=SKIP',$FF	; image's font's left arrow)
	.endif
	.ifndef SUM8
s_testing dta d'TESTING BANK ',$FF
	.endif
	.endif
	.if [.not .def ONE16] .and [.not .def R8TEST]
s_legend dta d'CODE: LONG=BANK, SHORT=BIT (D0=1)',$FF
s_bank	dta d'BANK ',$FF
s_dol	dta d' $',$FF
s_00dash dta d'00-$',$FF
s_ff	dta d'FF  ',$FF
s_none	dta d'NOT FOUND',$FF
s_pass	dta d'PASS',$FF
s_fail	dta d'FAIL'*,$FF
	.ifdef DISK		; (SUM8 never shows it: its bytes as they were, the
s_bank4	dta d'BANK 4 $C000-$FFFF  IN STAGE 2',$FF	; piece unchanged)
	.else			; (the 8K RAM tape: its stage 2 is the tape's part 3)
s_bank4	dta d'BANK 4 $C000-$FFFF  IN PART 3',$FF
	.endif
s_result dta d'RESULT: ',$FF
	.ifdef DISK
s_go22	dta d'SPACE/START/',ARB+3,d'=GO ON',$FF	; (stage2.asm's rows)
s_auto	dta d' OR WAIT 3 CODES     ',$FF	; (to the row's end: over the screen's name, which its 35 columns cut in two)
s_toggle dta d'T/SELECT/',ARB+1,d'=TONES  F/OPTION/',ARB,d'=FLASH',$FF
s_own	dta d'OWN RAM $0800-$',$FF
	.else
s_go22	dta d'SPACE/START/',ARB+3,d'=GO ON  R/OPTION/',ARB+2,d'=RETEST  ',$FF	; (40: the row is full, header's name gone)
s_toggle dta d'T/SELECT/',ARB+1,d'=TONES  F/',ARB,d'=FLASH',$FF
s_rt22	dta d'R/START/',ARB+3,d'=RETEST',$FF
s_toggle2 dta d'T/SELECT/',ARB+1,d'=TONES  F/OPTION/',ARB,d'=FLASH',$FF
s_l2pre	dta d'PART 3: ',$FF
s_l2_8k	dta d'16K ONLY. NEXT: DIAG-8K-02-ROM',$FF
s_l2_bad dta d'NOT LOADED, BANK 1 FAILED',$FF
	.endif
s_allpass dta d'ALL RAM PASSED',$FF
s_somefail dta d'FAIL: SEE THE CODE'*,$FF
	.endif

init_rts rts

	.ifndef SUM8
; Low-RAM patterns: solid, checkerboard, walking 1, walking 0.
pats	.byte $00,$FF,$55,$AA
	.byte $01,$02,$04,$08,$10,$20,$40,$80
	.byte $FE,$FD,$FB,$F7,$EF,$DF,$BF,$7F
NPAT	= *-pats
	.endif

	icl '../common/lib.asm'
	.ifdef ONE16
IN_RAM	= 1
	icl '../common/board.asm'	; (outside the library: a later part with other
	.endif				; screens has its own)
	.ifdef R8TEST
	icl '../common/pagetest.asm'
	icl '../disk/dload.asm'	; (without dfetch, which only the sound piece
				; calls, for a recording that needs 16K: this
				; piece is full, its ten bytes are its room)
	.elseif .not .def ONE16
	icl '../common/bits.asm'
	.ifdef PART2
	icl '../common/dsum.asm'
	.endif
	.ifdef SUM8
	icl '../disk/dload.asm'
	icl '../disk/ramhand.asm'
	.endif
	.endif
	.ifdef ROM
	icl '../cart/romsum.asm'
	.endif


	.ifdef ONE32
; The BSS page, in the image: below $4000, so stage 2 can use it while a
; 130XE bank is in at $4000-$7FFF, and stage 2 and the system tests share it
; with this part and its library. Zeros in the image; boot.asm's checksum
; skips it (it is in use by then); stage 2 page-tests it with the rest.
BSSPAD	= [[*+$FF]/$100]*$100
	.if BSSPAD-*>0
	:[BSSPAD-*] .byte 0
	.endif
BSS
	:256 .byte 0
	.if BSS>=$4000
	.error "the BSS page must be below $4000 (130XE banks)"
	.endif
	.endif

	.ifdef ONE16
; Stage 2, as built to run here (build.py's build_one16).
	.ifndef ROM		; (in ROM every byte counts: no page alignment)
PAYPAD	= [[*+$FF]/$100]*$100
	.if PAYPAD-*>0
	:[PAYPAD-*] .byte 0
	.endif
	.endif
PAYAT	ins '../../build/payload16.bin'
	.endif

	.ifdef ROM
; The suite's own font (tools/mkfont.py's build/sfont.bin): characters 0-63
; at SFONT, 1K-aligned, for this bank's screens; then at SFONTX the others
; the system banks' screens use (the keyboard test's arrows, then its bar),
; which tomenu (stage2.asm) copies to RAM with the rest for those banks.
CODEEND				; (build.py: the room left before the font)
	.if *>SFONT
	.error "the cartridge's RAM bank runs into its font (SFONT)"
	.endif
	org SFONT
	ins '../../build/sfont.bin',0,$200
	ins '../../build/sfont.bin',+$2E0,$20
	ins '../../build/sfont.bin',+$3E0,8
	icl 'held.asm'		; (the RAM test's row 21: HELD:)
	.if *>$BF00
	.error "the cartridge's RAM bank is over $BEFF (its CRC32's end)"
	.endif
IMGEND
BSS	= $0800			; in RAM: the page above low RAM
TSTART	= [>BSS]+1
	.else
	.ifdef DISK		; (RAM8 must fit an 8K machine: $0900-$1BFF)
	.ifndef ONE16
	.if *>$1C00-2
	.error "RAM8 is over $1BFF: it must fit an 8K machine"
	.endif
	.endif
	.endif
; Pad to a whole page; the last two bytes hold the image sum (mkcas.py),
; or (ONE32) the last six: the sum, then CRCFIX, for the ROM test's check
; of the image from PAYAT on (stage 2, the system tests, the long test's
; copy: all as loaded when it runs; t_rom.asm's selfchk).
	.ifdef ONE32
TAILN	= 6
CRCAT	= PAYAT
	.else
TAILN	= 2
	.endif
PADTO	= [[*+TAILN+$FF]/$100]*$100
	.if PADTO-*-TAILN>0
	:[PADTO-*-TAILN] .byte 0
	.endif
CKSUM	.word 0
	.ifdef ONE32
CRCFIX	.dword 0
	.endif
IMGEND
NREC	= [IMGEND-LOAD]/128
	.ifdef ONE32
TSTART	= >IMGEND		; (BSS is the page in the image, above)
	.elseif .def DISK
BSS	= $0800			; (the results page every disk piece shares)
TSTART	= >IMGEND
	.elseif .def PART2
BSS	= PBSSPG*$100	; (the start part's, under the screen block)
TSTART	= [>BSS]+1
	.if IMGEND>PBSSPG*$100
	.error "the 8K RAM tape's program runs into its BSS page (PBSSPG): it must fit 8K"
	.endif
	.else
BSS	= IMGEND
TSTART	= [>BSS]+1
	.endif
	.endif
