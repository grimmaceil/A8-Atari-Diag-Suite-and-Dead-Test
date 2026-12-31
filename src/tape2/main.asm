; A8 DIAG tape 2: RAM burn-in.
;
; Boots like tape 1 (alive, image checksum, low RAM, size probe, machine,
; display prerequisites; no video check), then loops the RAM tests over all
; the RAM it can reach until a key is pressed:
;   low RAM (non-destructive), the main banks above this stage, a global
;   address test, and on the XL/XE the RAM under the OS (bank 4, but not
;   page $FF) and the 130XE banks (5-8).
; Not covered: $0800 up to TSTART, where this stage runs (tape 1's stage 2
; tests it), unless built with:
;   OWNTEST (diag-8k-burnin): every pass also checks this stage's own RAM.
;     Its image sum must not change from pass 1's (the code changes a few of
;     its own operands as it runs, the same way every pass). Then each page
;     from $0800 up to TSTART is saved in the screen block, given March C-
;     ($00/$FF and $55/$AA) and an address-in-page test, put back and read
;     back: the full patterns, and the code survives. With no display (no
;     tested buffer) this stage's RAM takes a NOT test instead (invert,
;     read back, put back, read back). Then the screen block: a visible
;     sweep, an inverse bar down the screen (see sweep), every pass, in
;     every burn-in build. These tests
;     run from copies in low RAM ($0400-$04FF), written with branches and
;     (zp),y only so they run from anywhere and never test themselves; the
;     clock isn't looked at and ANTIC is off. Faults go in the log as bank 9 ("B9", this
;     tape's RAM), and beep as bank 1.
;   NOXL (diag-8k-burnin): no RAM under the OS, no 130XE banks (an 8K
;     machine is never an XL), which leaves the room for OWNTEST.
;   BOUNCE (diag-16k-memtest, the cartridge's and the boot disk's long
;     test): one march over all the RAM it reaches (XSWEEP), then in copy
;     A's half the refresh check (retain): the RAM filled, a few seconds
;     with the screen off and the CPU idle so only ANTIC's refresh keeps
;     it, read back ($00, then $FF; the 130XE banks with their cross-bank
;     values). Two copies take turns. Copy A runs at
;     $0800; at the end of each pass the running copy writes the other one
;     BOFF pages away (A up, B back down), adds BOFF to every byte the
;     bitmap at BMAP marks (the high bytes of its own addresses; build.py
;     makes the bitmap by assembling at two addresses), copies its BSS page
;     across, reads it all back, and goes on there. Each copy tests the
;     other's RAM in full, march and address tests included, so over two
;     passes every byte from $0800 up is tested, this tape's own RAM too.
;     So one counted pass is A's half and B's half together: the log, the
;     pass number and the border all go by the pair. The distance is BOFFXL
;     on an XL/XE and a 48K 400/800: copy B sits at $8000, out of the
;     banking window ($4000-$7FFF), which a 130XE's extended-bank test
;     switches away from under the CPU, and an Axlon-type card at copy B's
;     writes to copy A's page $0F (ramtest.asm's ax0: with copy B from $3400
;     up the first $FF written to $0FC0 took the march's own next
;     instruction away). BOFF on a smaller 400/800. Both are whole 1K blocks, and
;     the bitmap works for any such distance (no page number overflows).
;     Without the RAM for copy B (it needs about 20K), A gives its own RAM
;     the OWNTEST checks instead (BOUNCE builds include OWNTEST).
;
; Every bad bit goes in a log: bank, bit, the pass it was first seen in, and
; how many passes since then it failed in. A bit that fails every pass is
; solid; one that skips passes is intermittent.
;   green border     no errors yet
;   yellow border    an intermittent error has been seen
;   red border       solid errors only
;   bright pulse     end of a pass
; SPACE, START or a stick's right stops after the pass in progress (the
; three ways, each read only while its chip answers; the cartridge's too
; since the three-ways plan's Task 6, its image two banks for it, its start
; test's groups those its suite trusted as well: inset.asm, hw.asm's INSTKP;
; the 8k tape's since its Task 8, in parts for it); then the
; summary, and the beep code for every bank with a bad bit (steady yellow
; between repeats when all of them were intermittent).
; (With the PIA bad port B isn't touched: the RAM under the OS and the 130XE
; banks are left out: xlram.asm.)
;
; The clock (POLLCLK: every BOUNCE build, the cartridge's, the boot
; disk's and the 16k tape's) is polled (clkpoll): no interrupt and no OS
; routine, so the cartridge's copy runs with an OS chip out. A frame is
; VCOUNT's wrap, seen at the march's safe points (every page, every
; error: ramtest.asm; the 130XE banks' loops, xlram.asm), at least once a
; frame; each tick also looks for the stop press. The 8k tape has no room
; for it: there the OS's VBI calls the clock (vbios), off during the low RAM
; test (the stack is under test). The parts with no look in them (the low
; RAM test, the copy to the other copy, the own-RAM test) are added to the
; clock as fixed allowances, so the time is approximate.
; PART2 (the 8K tape's program: vars.asm's PARTS, the three-ways plan's
; Task 8): 8K won't hold this with the start test and the three ways'
; reads, so the tape's start part (common/part1.asm) boots, finds the
; machine and loads this over itself: no boot here but the low RAM test its
; passes call (boot.asm's LRONLY), no display checks, the BSS page (PBSSPG) as
; the start part left it. Entered at LOAD+6, interrupts off: its sum (dsum),
; the start test again (LINSET, in low RAM: before the log and the page
; test's copy take that), then as ever. R at its end: mtagain in place, as
; the long test's (until then it was the boot again, whose image sum no
; longer matched once the low RAM test had run: the end's R played the bad
; load's code for good).
; OWNFONT (the cartridge's copy): the screen's font is its own, the dead
; test's (tools/mkfont.py), in this image 1K-aligned (MFONT: it moves with
; the copy), not the OS ROM's.

	.ifdef BOUNCE		; the long test: one march over all the RAM it
XSWEEP	= 1			; reaches, the RAM under an XL/XE's OS too
POLLCLK	= 1			; (ramtest.asm, xlram.asm, vars.asm); its clock
XR	= 1			; polled (no room in the 8k tape); every extra bank
	.endif			; found, counted and marched (xr.asm's walk: xpand, showsize)
	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/faults.asm'
	icl '../common/defs.asm'

NOROWS	= 1			; defs.asm's PAINT: no line of the board here
BURNIN	= 1			; xlram.asm: page $FF stays out, NMI vector in RAM
LRCALL	= 1			; boot.asm: lowram can be called again
NOFONT	= 1			; (display.asm: no test 1 here)
	.ifdef PART2
PARTS	= 1
LRONLY	= 1			; boot.asm: lowram alone
	.endif
RPCOLVAR = 1			; report.asm: steady color from RPCOL
	.ifdef CART		; from the cartridge: START at the end goes back
RESTART	= 1			; to its menu (report.asm: the end waits)
	.endif
	.ifdef BOUNCE
FONT	= [SCR1+4]*256		; ROM font copy while the OS is out: the 1K after
				; the screen block (moves with the copy; the
				; march leaves it out, XBLK)
REGLO	= BSS+$F4		; bankrange: the region, pages [REGLO, REGHI)
REGHI	= BSS+$F5
XOFF	= BSS+$F6		; the distance to copy B, pages: BOFF or BOFFXL
BOFFXL	= $78			; XL/XE, a 48K 400/800: copy B at $8000
BMP	= $88			; bcopy: bitmap pointer, its byte, its bit,
BMB	= $8A			; bytes left, write (0) or read back, the
BMK	= $8B			; offset in pages, a read-back failed
BLEFT	= $8C
BVER	= $8E
BDIR	= $8F
BFAIL	= $90
	.else
FONT	= $3800			; ROM font copy while the OS is switched out
	.endif
	.ifdef OWNTEST
LDRFOLD	= 1			; report.asm: bank 9 (own RAM) beeps as bank 1
REFSUM	= BSS+$F1		; 2: pass 1's image sum
REFOK	= BSS+$F3		; nonzero: REFSUM is set
	.endif

; Tape 2 variables, in the BSS page above the shared ones.
PASSNO	= BSS+$E0		; 2: passes done (up by one as each one ends)
STOPREQ	= BSS+$E2		; a stop press was seen (set by tick)
TARM	= BSS+$E3		; tick: controls seen released
TFRM	= BSS+$E4		; clock: frames left in this second
TSEC	= BSS+$E5		; clock: seconds, minutes, hours
TMIN	= BSS+$E6
THRS	= BSS+$E7
FPSV	= BSS+$E8		; frames per second, 50 or 60
RPCOL	= BSS+$E9		; report.asm: steady color between repeats
BCOL	= BSS+$EA		; border color for the state so far
FCNT	= BSS+$EB		; FAULT_EVERY countdown
FAULTON	= BSS+$EC		; FAULT_EVERY: inject on this pass
LOGROW	= BSS+$ED		; log printing: row
NSOLID	= BSS+$EE		; summary: solid and intermittent log entries
NINT	= BSS+$EF
LOGIX	= BSS+$F0		; log printing: entry index
	.ifdef POLLCLK
CLKVC	= BSS+$D6		; clkpoll: VCOUNT at the last look (a byte no other
				; part of this program uses)
	.else
VVBLKI	= $0222			; OS immediate VBI vector
XITVBV	= $E462			; OS VBI exit: restores the registers, RTI
	.endif

; The error log, one entry per bank (1-9; 10, XRIDX, an expansion's banks together: xpand) and bit: index
; (bank-1)*8 + bit. In pages 5-6 of low RAM: free while this tape runs (no DOS, no OS floating
; point), and the per-pass low RAM test puts every byte back. (xr.asm's copy is in page 7 here: vars.asm's XRAT.)
LOGN	= 80
FIRSTLO	= $0500			; pass first seen in (0 = never)
FIRSTHI	= FIRSTLO+LOGN
CNTLO	= FIRSTHI+LOGN		; passes failed in
CNTHI	= CNTLO+LOGN
EVER	= CNTHI+LOGN		; 16: every bad bit seen, per bank

	opt h-
	.ifdef BOUNCE
LOAD	= BLOAD			; build.py: $0800 (and $0C00 for the bitmap)
	.else
LOAD	= $0800
	.endif
	org LOAD

; Cassette boot header. The OS reads NREC records to LOAD, then JSRs LOAD+6.
	.byte 0
	.byte NREC
	.word LOAD
	.word init_rts

	.ifdef PART2		; from the start part's loader (low.asm): the block
				; in low RAM there and this program's sum, else the
				; bad load's code
	icl '../common/p2entry.asm'
	jsr LINSET
	lda #1			; tick armed: LINSET's release wait and sample
	sta TARM		; drop what is held now (INSTAT), so START or
	jmp mtinit		; right tapped as the screen comes is a stop
				; (ruling T2-5: unarmed, tick took it for one
				; held through; Task 9b)
	.endif
	icl '../common/boot.asm'

mtinit	ldx #0			; clear the log pages
	txa
cl_log	sta FIRSTLO,x
	sta FIRSTLO+$100,x
	inx
	bne cl_log
	.ifndef PART2		; (the start part's: DISPOK, SCRPG)
	jsr dprereq
	.endif
	lda DISPOK		; no video check here: the display checks passing
	sta VIDEOOK		; counts as the picture confirmed (report.asm)
	.ifdef XR
	.ifndef CART
	lda #$FF		; (the cartridge's: the menu's)
	sta DT_XRAM
	.endif
	jsr xcount		; every extra bank: X4, NXB (row 7's total; each pass walks them again), DT_XRAM
	lda #0
	sta XBV
	sta XMORE
	.endif
	.ifdef BOUNCE
	lda #BOFF		; copy B at $8000 on an XL/XE, and on a 400/800 with
	ldx MACHINE		; RAM up to $BFFF (RAMTOP, sized with the cartridge
	bne bi_hi		; off: a BASIC there, plugged in or an Incognito's
	stx $CFFF		; own, ends it at $9FFF, and copy B would run into it)
	ldx RAMTOP		; (X 0 to $CFFF: an Axlon-type card's bank 0 in before
	cpx #$C0		; copy B may lie in its window: ax0 writes it again)
	bne bi_off
bi_hi	lda #BOFFXL
bi_off	sta XOFF
	.endif
	.ifdef OWNTEST
	ldx #0			; the page and NOT tests into low RAM
nt_cp	lda pgsrc,x
	sta PGCODE,x
	inx
	cpx #PICLEN
	bne nt_cp
	.endif
	lda #60
	ldx ISPAL
	beq bi_fps
	lda #50
bi_fps	sta FPSV
	sta TFRM
	jsr logcnt		; (the log is empty: green, or red with the expansion's BANK SWITCH)
	sta RPCOL
	.if .def FAULT_EVERY
	lda #FAULT_EVERY
	sta FCNT
	.endif
	lda DISPOK
	beq bi_vbi
	jsr scr_on
	jsr bscreen
	.ifdef XR
	jsr showlog		; (that fault's line, from the start: a pass can be twenty minutes)
	.endif

bi_vbi
	.ifdef NOXL		; the 8K tape has no test for an XL/XE's bank 4
	lda MACHINE		; (under the OS) or a 130XE's banks 5-8: there it
	beq bi_8k		; would be incomplete. It stops: yellow, and the
	lda #C_YELLOW		; bottom line says to load diag-16k-memtest
	sta COLBK		; (bscreen)
bi_hlt	bne bi_hlt
bi_8k
	.endif
	lda #$40		; keyboard interrupt on in POKEY (the CPU still
	sta IRQEN		; masks it): IRQST bit 6 latches a keypress
	.ifdef POLLCLK
	lda VCOUNT		; start the clock
	sta CLKVC
	.else
	lda #<vbios		; start the clock
	sta VVBLKI
	lda #>vbios
	sta VVBLKI+1
	lda #$40
	sta NMIEN
	.endif

; ---------------------------------------------------------------------------
; One pass.
pass1
	.ifdef BOUNCE
	lda #>LOAD		; copy B: the second half of A's pass, which
	cmp #$08		; goes on as it is
	beq ps_a
	jmp ps_half
ps_a
	.endif
	lda BCOL
	sta COLBK
	ldx #15			; this pass's bad bits; first errors stay
	lda #0
ps_clr	sta BADMASK,x
	dex
	bpl ps_clr
	sta NBANKS
	.if .def FAULT_EVERY
	sta FAULTON
	dec FCNT
	bne ps_nf
	inc FAULTON
	lda #FAULT_EVERY
	sta FCNT
ps_nf
	.endif
	jsr showpass

ps_half	lda #<s_low		; low RAM (no look at the clock meanwhile; the
	ldy #>s_low		; VBI off)
	jsr step
	.ifndef POLLCLK
	lda #0
	sta NMIEN
	.endif
	jsr lowram
	ldx #34			; the time it took, about 0.57 s
	lda ISPAL
	beq ps_lr
	ldx #28
ps_lr	jsr tick
	dex
	bne ps_lr
	.ifdef OWNTEST
	jsr owntest
	jsr sweep
	.endif
	.ifndef POLLCLK
	lda #$40
	sta NMIEN
	.endif

	.ifdef BOUNCE
; One march (March C-) over all the RAM this copy reaches, as one sweep:
; below it (copy B: A's RAM), above it, and on an XL/XE the RAM under the
; OS, the same 64K chips (osout). Each range is a bank's part, its errors
; charged to that bank (ramtest.asm's rngbank). March C- over one sweep
; finds address faults in it too, so there is no address test here (the
; 130XE banks keep theirs).
	lda RAMTOP		; one flash per 16K bank, at the end (osout
	clc			; adds bank 4)
	adc #$3F
	asl
	rol
	rol
	and #3
	sta NBANKS
	lda #4			; the screen block left out (osout: and the font's)
	sta XBLK
	jsr osout
	lda #0
	sta RNGN
	lda #$08		; main banks: below this copy (copy B: A's RAM)
	sta REGLO
	lda #>LOAD
	sta REGHI
	jsr banks
	lda #TSTART		; and above it
	sta REGLO
	lda RAMTOP
	sta REGHI
	jsr banks
	ldx RNGN
	lda OSRAM		; under the OS: $C000-$CFFF, $D800-$FEFF
	cmp #2
	bne ps_one
	lda #$C0
	sta RNGS,x
	lda #$D0
	sta RNGE,x
	inx
	lda #$D8
	sta RNGS,x
	lda #UOEND
	sta RNGE,x
	inx
	stx RNGN
ps_one	lda #<s_main
	ldy #>s_main
	jsr step
	jsr march2
	lda #>LOAD		; the refresh check: in copy A's half (once a
	cmp #$08		; pass: a refresh fault takes whole rows of the
	bne ps_nr		; chips, so it shows wherever the check looks)
	jsr retain
ps_nr	lda OSRAM
	cmp #2
	bne ps_xl
	jsr osin
	.else
	lda #1			; main banks
	sta CURBANK
ps_bank	jsr bankrange
	bcs ps_nb
	inc NBANKS
	lda #<s_bank
	ldy #>s_bank
	jsr step
	lda CURBANK
	clc
	adc #$10
	jsr putc_s
	jsr split
	lda RNGN
	beq ps_nb
	jsr setfmask
	jsr march2
ps_nb	inc CURBANK
	lda CURBANK
	cmp #4
	bne ps_bank

	lda #<s_aia		; address-in-address over all of them
	ldy #>s_aia
	jsr step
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
	.endif

ps_xl
	.ifndef NOXL
	lda MACHINE
	beq ps_end
	.ifdef XSWEEP		; (the RAM under the OS: in the march, osout)
	lda #0
	sta XERAM
	.else
	lda #0
	sta OSRAM
	sta XERAM
	jsr underos
	.endif
	jsr xebanks
	.endif

ps_end
	.ifdef XR
	lda #>LOAD		; an expansion's banks: in copy A's half (copy B may lie in the window)
	cmp #$08
	bne *+5
	jsr xpand
	.endif
	.ifdef BOUNCE
	jsr halfa		; copy A's half with copy B to come: B's half ends
	bcc ps_log		; the pass (the pass in progress is the pair)
	jsr bounce
	jsr endpass		; (back here: the copy didn't read back: A's half
	jmp pass1		; was the pass, and A goes on alone)
ps_log	jsr endpass
	jsr bounce		; on to the other copy, if there is room for it
	jmp pass1
	.endif

; endpass: a pass is done: the count up, the log, the end-of-pass beep; a
; stop press seen: the summary. (The count shows as the next pass starts.)
endpass	inc PASSNO
	bne ep_lg
	inc PASSNO+1
ep_lg	jsr logpass
	lda QUIET		; the green end-of-pass flash and beep (quiet: the
	bne ep_col		; pass count is on the screen), then the state
	BEEP T_J1
ep_col	lda BCOL
	sta COLBK
	lda DISPOK
	beq ep_st
	jsr showlog
ep_st	lda STOPREQ
	bne stop
	.ifdef BOUNCE
	rts
	.else
	jmp pass1
	.endif

; ---------------------------------------------------------------------------
; Stop: the clock off, summary, then the code for every bank with a bad bit.
stop	lda #0
	sta NMIEN
	sta IRQEN
	.ifndef CART		; R: the memory test again (the cartridge's: its
	lda #<mtagain		; menu instead)
	sta RETESTV
	lda #>mtagain
	sta RETESTV+1
	.endif
	ldx #15
st_m	lda EVER,x
	sta BADMASK,x
	dex
	bpl st_m
	jsr waitrel
	lda DISPOK
	beq st_code
	jsr summary
st_code
	.ifdef CART
	lda #<backcart
	sta CONTVEC
	lda #>backcart
	sta CONTVEC+1
	lda #1
	sta ENDING
	.else
	lda #0
	sta CONTVEC+1
	.endif
	ldx #LOGN/8
st_any	lda BADMASK,x
	bne st_bad
	dex
	bne st_any
	.ifdef XR
	lda DT_XRAM		; (no bank's fault, but the expansion's select: the doom alone, as the RAM test's)
	cmp #RS_XRAM_SWITCH
	beq st_bad
	.endif
	.ifdef XSWEEP
	lda OSRAM		; none, but bank 4 NOT CHECKED (the PIA, osoff):
	cmp #3			; not a pass (R66)
	beq notdone
	.endif
	jmp pass
st_bad	lda BCOL		; yellow if every error was intermittent
	sta RPCOL
	jmp report
	.ifdef XSWEEP
	icl '../common/notdone.asm'
	.endif

redraw	= summary		; scrtoggle's text screen

; mtagain: R at the end: the memory test from the start, a fresh log, clock
; and pass count. Without BOUNCE: the boot again (the image is intact: its
; own pages are tested and put back). With it the copy running now may be
; B, at another address: a fresh start in place (what the boot found stays:
; its PIABAD, BSS $CF).
; Not in the cartridge's or the boot disk's (CART: R is their menu's, stop
; points RETESTV nowhere; the cartridge's copy, never run, stored one byte
; where it meant $90, kept until the final review's M2 "so the image is
; unchanged", which the three-ways plan's Task 6 changed anyway).
	.ifndef CART
	.if [.not .def BOUNCE] .and [.not .def PART2]
mtagain	= LOAD+6
	.else			; (PART2, the 8K tape's program: in place too: it
mtagain	sei			; has no boot of its own)
	ldx #$FF
	txs
	lda #0
				; the results and first errors, BSS $40 up to
	ldx #INSTAT-[BSS+$40]	; INSTAT and PIABAD (BSS $CE, $CF, the boot's,
				; kept: the three-ways plan's Task 2b): $40-$CD, X $8E
mg_c1	sta BSS+$3F,x		; down to 1 (BNE: BPL would end at once with
	dex			; X >= $80, as it did before D3 Task 12b's
	bne mg_c1		; review: one store, R cleared nothing else)
	ldx #LOGIX-PASSNO	; this tape's state, PASSNO-LOGIX
mg_c2	sta PASSNO,x
	dex
	bpl mg_c2
	sta ENDING
	jmp mtinit
	.endif
	.endif

	.ifdef CART
; backcart: the cartridge back in (a bank select switches it on again) and
; its power-on entry. Two bytes at the top of low RAM tell it to skip the
; RAM test and go to the menu: its low RAM test puts every byte back, and
; its own working storage (which this program has overwritten) is cleared.
; (DISK, the boot disk: the same, with its 16K+ RAM piece loaded instead.)
backcart lda #$5A
	sta $07FE
	lda #$A5
	sta $07FF
	.ifdef DISK
	ldx #P_RAM16		; (the long test needs 16K)
	lda #6
	jmp dchain
	.else
	sta $D500		; bank 0
	jmp $A000
	.endif
	.endif

; ---------------------------------------------------------------------------
; The clock. clkpoll (POLLCLK): a frame since the last look if VCOUNT is
; below what it was then (it wrapped: a look at least once a frame sees
; every wrap), then tick. Keeps X and Y (tick uses them: inputs). vbios
; (the 8k tape): the OS's immediate VBI (VVBLKI), which saves them.
	.ifdef POLLCLK
clkpoll	lda VCOUNT
	cmp CLKVC
	sta CLKVC
	bcs cp_x
	txa
	pha
	tya
	pha
	jsr tick
	pla
	tay
	pla
	tax
cp_x	rts
	.else
vbios	jsr tick
	jmp XITVBV
	.endif

; tick: one frame. Also latches a stop press (after a release, so a stuck
; key doesn't stop it). INOKS (the flow-first plan's Task 19, review I10):
; the keyboard, POKEY's IRQST latch and SKSTAT, only while POKEY answers:
; IRQST's disabled bits (4, 5 and 7: IRQEN has only the key's, bit 6) read
; 1 on 8 reads running (P_POKEYQ's rule, probe.asm, with the key's bit
; kept: tk_pq), and again after a press the keyboard was read for (a key
; read as POKEY went, between the two, is none: the check's POKEY out came
; at rwait's end, tick five times at once); once they don't, the keyboard
; is untrusted from then on (INOK bit 0: report.asm's inputs leave SKSTAT
; alone), so a POKEY lost in a pass never stops the test by its bus (a
; 400/800's $D2 reads a key latched and one held); the console keys and
; fire only while INOK trusts GTIA's port (bit 1: inputs, rwait). Uses A,
; X, Y.
tick	dec TFRM
	bne tk_in
	lda FPSV
	sta TFRM
	inc TSEC
	lda TSEC
	cmp #60
	bne tk_in
	lda #0
	sta TSEC
	inc TMIN
	lda TMIN
	cmp #60
	bne tk_in
	lda #0
	sta TMIN
	inc THRS
tk_in	lda STOPREQ
	bne tk_x
	jsr tk_pq		; POKEY there? (Z clear: not, the keyboard left
	bne tk_ni		; alone from now)
	lda INOK		; (the keyboard trusted: a key held at the boot
	lsr			; isn't)
	bcc tk_ni
	lda IRQST		; a keypress POKEY latched: also seen when it fell
	and #$40		; in the low RAM test, when the clock isn't kept
	bne tk_ni
				; (SPACE: one key, the three-ways plan; another
	lda #0			; key's latch cleared, nothing)
	sta IRQEN
	lda #$40
	sta IRQEN
	lda KBCODE
	and #$3F
	cmp #$21
	bne tk_ni
	inc STOPREQ
	rts
				; SPACE, START, right (rdfn's KD_GO, its bit 0:
tk_ni	txa			; the three-ways plan), each while its chip
	pha			; answers (X kept: ps_lr, bo_t, ot_t count in it)
	ldx #KD_GO
	jsr rdfn
	ora SLATCH		; (and one delay took in a tone: SLATCH)
	tay
	pla
	tax
	tya
	and #1
	bne tk_dn
	lda #1
	sta TARM
	rts
tk_dn	lda TARM
				; (not armed: what delay took in goes too, or a
	bne tk_ar		; START held through a pass's tone, in SLATCH,
	sta SLATCH		; kept the stop from ever arming: re-review 2's
	rts			; M1)
tk_ar
				; the keyboard read (INOK bit 0): POKEY asked again,
	lda INOK		; so a key read as POKEY went (its bus between
	lsr			; the look above and inputs' SKSTAT) is no press
	bcc tk_s
	jsr tk_pq
	bne tk_x
tk_s
	inc STOPREQ
tk_x	rts
; tk_pq: Z set if POKEY answers (IRQST's disabled bits 4, 5 and 7 read 1, 8
; reads running); else INOK bit 0 cleared, Z clear. Uses A and Y (not X:
; ps_lr counts its ticks in X, and inputs keeps X with no key down).
tk_pq	ldy #8
tq_r	lda IRQST
	ora #$4F
	cmp #$FF
	bne tq_f
	dey
	bne tq_r
	rts
tq_f	lda INOK
	and #$FE
	sta INOK
	lda #1
	rts

	.ifdef BOUNCE
; ---------------------------------------------------------------------------
; retain: the refresh check, over the march's range list (the RAM under an
; XL/XE's OS too): all of it $00, rwait, read back; then the same with $FF
; (a cell can fade to 0 or to 1). Errors go to each range's bank.
retain	lda #$00
	jsr rt_one
	lda #$FF
rt_one	sta MWRITE
	sta MREAD
	lda #$40		; write only
	sta MFLAGS
	jsr elem_up
	jsr rwait
	lda #$80		; read only
	sta MFLAGS
	jmp elem_up

; rwait: about RWSECS seconds with the screen off and no interrupts, the CPU
; in this loop alone: only ANTIC's refresh keeps the RAM. (Any other read or
; write refreshes the row it touches, so the march itself can't see a
; refresh fault; the screen's DMA would refresh the rows it reads.) A stop
; press is still seen, as tick takes it: START or a stick's right after a
; release, SPACE latched by POKEY (the three-ways plan: nothing else stops
; it, not fire, not another key). The clock gets the time after.
; Also the 130XE banks' (xlram.asm).
; A frame is VCOUNT through 0, each side counted as the suite's vsync
; (system/common.asm): read at once, then every second line, 256 tries,
; then on, so a stuck VCOUNT can't hold the check for ever (each frame
; then takes about two). The count is RWCNT, CLKVC's byte (set again
; after): X and Y are the frames and the seconds. It is in the BSS page,
; as TARM is: one more row kept fresh, as the loop's own code keeps its.
RWSECS	= 5
RWCNT	= CLKVC
rwait	lda #<s_ref
	ldy #>s_ref
	jsr step
				; the stop's START and right (the three-ways plan),
	ldy #$FF		; each while its chip answers: the loop's masks,
	lda #2			; written into it here (it reads no RAM of its own
	bit INOK		; for them): CONSOL's bit 0 while GTIA's port is
	beq rw_c0		; trusted (INOK bit 1),
	ldy #$FE
rw_c0	sty rw_cm+1
	ldy #$FF		; PORTA's bit 3 (stick 1) and 7 (stick 2) while the
	lda #4			; PIA is (bit 2) and each port by INSTAT's own bit
	bit INOK
	beq rw_s0
	bit INSTAT
	beq rw_s1
	ldy #$F7
rw_s1	lda #8
	bit INSTAT
	beq rw_s0
	tya
	and #$7F
	tay
rw_s0	sty rw_sm+1
	lda #0
	sta DMACTL
	ldy #RWSECS
rw_s	ldx FPSV
rw_f	lda #0			; to VCOUNT 0: 256 tries
	sta RWCNT
rw_0	lda VCOUNT		; a frame: VCOUNT through 0
	beq rw_z
	sta WSYNC
	sta WSYNC
	dec RWCNT
	bne rw_0
rw_z	lda #0			; and past it: 256 tries
	sta RWCNT
rw_1	lda VCOUNT
	bne rw_k
	sta WSYNC
	sta WSYNC
	dec RWCNT
	bne rw_1
rw_k	lda TARM
	beq rw_n
	lda CONSOL
rw_cm	ora #$FF		; (START: rwait's mask)
	cmp #$FF
	bne rw_st
	lda PORTA
rw_sm	ora #$FF		; (right: rwait's mask)
	cmp #$FF
	beq rw_n
rw_st	lda #1
	sta STOPREQ
rw_n	dex
	bne rw_f
	dey
	bne rw_s
	dey			; ($FF) the masks out of the code again: the image as
	sty rw_cm+1		; it loaded, so its sum stays pass 1's (owntest, B9:
	sty rw_sm+1		; every pass, where there is no room for copy B)
	lda SCRON		; the screen back ($22; 0 if it was off)
	sta DMACTL
	lda VCOUNT		; (the frames counted here: the clock's look from now)
	sta CLKVC
	ldx #RWSECS		; the clock, a second at a time (tick uses X)
rw_t	txa
	pha
	lda #1
	sta TFRM
	jsr tick
	pla
	tax
	dex
	bne rw_t
	rts
	.endif

; ---------------------------------------------------------------------------
; logpass: put this pass's bad bits in the log.
logpass	ldx #1
lp_bank	lda BADMASK,x
	beq lp_next
	ora EVER,x
	sta EVER,x
	lda BADMASK,x
	sta MTMP
	txa			; Y = (bank-1)*8
	sec
	sbc #1
	asl
	asl
	asl
	tay
lp_bit	lsr MTMP
	bcc lp_nob
	lda FIRSTLO,y
	ora FIRSTHI,y
	bne lp_cnt
	lda PASSNO
	sta FIRSTLO,y
	lda PASSNO+1
	sta FIRSTHI,y
lp_cnt	lda CNTLO,y
	clc
	adc #1
	sta CNTLO,y
	bcc lp_nob
	lda CNTHI,y
	adc #0
	sta CNTHI,y
lp_nob	iny
	lda MTMP
	bne lp_bit
lp_next	inx
	cpx #LOGN/8+1
	bne lp_bank

; The border: yellow once anything intermittent, else red if anything, else
; green. Also counts both kinds for the summary; the expansion's BANK SWITCH is a solid one.
logcnt	lda #0
	sta NINT
	.ifdef XR
	ldx DT_XRAM
	cpx #RS_XRAM_SWITCH
	bne *+4
	lda #1
	.endif
	sta NSOLID
	ldy #LOGN-1
lc_lp	lda FIRSTLO,y
	ora FIRSTHI,y
	beq lc_n
	jsr solid
	bcc lc_int
	inc NSOLID
	bne lc_n
lc_int	inc NINT
lc_n	dey
	bpl lc_lp
	lda #C_GREEN
	ldx NINT
	bne lc_y
	ldx NSOLID
	beq lc_set
	lda #C_RED
	bne lc_set
lc_y	lda #C_YELLOW
lc_set	sta BCOL
	rts

; solid: C set if log entry Y failed in every pass since its first:
; count = PASSNO - first + 1. Keeps Y.
solid	lda PASSNO
	sec
	sbc FIRSTLO,y
	sta DVAL
	lda PASSNO+1
	sbc FIRSTHI,y
	sta DVAL+1
	inc DVAL
	bne so_c
	inc DVAL+1
so_c	lda DVAL
	cmp CNTLO,y
	bne so_no
	lda DVAL+1
	cmp CNTHI,y
	bne so_no
	sec
	rts
so_no	clc
	rts


; ---------------------------------------------------------------------------
; Screens.
bscreen	lda #<s_hburn
	ldy #>s_hburn
	jsr header
	PRINT 8, 0, s_legend
	.ifdef XR
	jsr showsize
	.endif
	lda #23			; the bottom line: how to stop (the 8K tape on an
	ldx #0			; XL/XE: which tape to use instead, mtinit)
	jsr at
	lda #<s_stop
	ldy #>s_stop
	.ifdef NOXL
	ldx MACHINE
	beq bs_st
	lda #<s_use16
	ldy #>s_use16
bs_st
	.endif
	jmp puts

; step: "NOW: " + the string at A/Y on row 6, the rest of the row blank.
; The stop line first (once a press was seen): the caller may add to the
; step's text (a bank number), at the cursor this leaves.
step	ldx DISPOK
	beq st_x
	pha
	tya
	pha
	lda STOPREQ
	beq st_ns
	PRINT 23, 0, s_stopping
st_ns	lda #6
	jsr clrrow
	PRINT 6, 0, s_now
	pla
	tay
	pla
	jmp puts
st_x	rts

; putc_s: putc, only with a screen.
putc_s	ldx DISPOK
	beq st_x
	jmp putc

; showpass: "PASSES n   TIME h:mm:ss" on row 5, as a pass starts: the
; passes done (0 in the first).
showpass lda DISPOK
	beq st_x
	PRINT 5, 0, s_pass
	lda PASSNO
	sta DVAL
	lda PASSNO+1
	sta DVAL+1
	jsr putdec
	lda #<s_time
	ldy #>s_time
	jsr puts
	jsr puttime
	lda #0
	jmp putc

; puttime: h:mm:ss.
puttime	lda THRS
	sta DVAL
	lda #0
	sta DVAL+1
	jsr putdec
	lda #$1A		; ':'
	jsr putc
	lda TMIN
	jsr put2
	lda #$1A
	jsr putc
	lda TSEC
; put2: A (0-99) as two digits.
put2	ldx #0
p2_lp	cmp #10
	bcc p2_x
	sbc #10
	inx
	bne p2_lp
p2_x	pha
	txa
	clc
	adc #$10
	jsr putc
	pla
	clc
	adc #$10
	jmp putc

; showlog: the log from row 9: "B2 D4  FIRST 3  FAILED 5/7", up to 12
; entries, then "+n MORE". First the expansion's BANK SWITCH, line 13's of the RAM test (xr.asm's xcount).
LOGTOP	= 9
LOGMAX	= 12
showlog	lda #LOGTOP
	sta LOGROW
	lda #0
	sta LOGIX
	sta CNT			; entries not shown
	.ifdef XR
	lda DT_XRAM
	cmp #RS_XRAM_SWITCH
	bne sl_lp
	PRINT LOGTOP, 0, s_xsw
	inc LOGROW
	.endif
sl_lp	ldy LOGIX
	lda FIRSTLO,y
	ora FIRSTHI,y
	bne sl_have
	jmp sl_next
sl_have	lda LOGROW
	cmp #LOGTOP+LOGMAX
	bcc sl_show
	inc CNT
	jmp sl_next
sl_show	jsr clrrow
	lda LOGROW
	ldx #0
	jsr at
	lda LOGIX		; bank = index/8 + 1
	lsr
	lsr
	lsr
	.ifdef XR
	cmp #XRIDX-1		; an expansion's: X, its first bad bank's value, a + with another bad too
	bne sl_b
	lda #<s_xlog
	ldy #>s_xlog
	jsr puts
	lda XBV
	jsr puthex
	lda XMORE
	cmp #2
	bcc sl_d
	lda #$0B		; '+'
	jsr putc
	bne sl_d		; (always: putc leaves A's code)
sl_b
	.endif
	pha
	lda #$22		; 'B'
	jsr putc
	pla
	clc
	adc #$11
	jsr putc
sl_d	lda #0
	jsr putc
	lda #$24		; 'D'
	jsr putc
	lda LOGIX
	and #7
	clc
	adc #$10
	jsr putc
	lda #<s_first
	ldy #>s_first
	jsr puts
	ldy LOGIX
	lda FIRSTLO,y
	sta DVAL
	lda FIRSTHI,y
	sta DVAL+1
	jsr putdec
	lda #<s_failed
	ldy #>s_failed
	jsr puts
	ldy LOGIX
	lda CNTLO,y
	sta DVAL
	lda CNTHI,y
	sta DVAL+1
	jsr putdec
	lda #$0F		; '/'
	jsr putc
	ldy LOGIX		; passes since first
	jsr solid
	php
	jsr putdec		; DVAL is that count now
	plp
	bcs sl_sol
	lda #<s_int
	ldy #>s_int
	jsr puts
sl_sol	inc LOGROW
sl_next	inc LOGIX
	lda LOGIX
	cmp #LOGN
	beq sl_end
	jmp sl_lp
sl_end	lda CNT
	beq sl_x
	lda LOGROW
	ldx #0
	jsr at
	lda #$0B		; '+'
	jsr putc
	lda CNT
	sta DVAL
	lda #0
	sta DVAL+1
	jsr putdec
	lda #<s_more2
	ldy #>s_more2
	jsr puts
sl_x	rts

; summary: the run's result and the whole log.
summary	jsr scr_on
	lda #<s_hsum
	ldy #>s_hsum
	jsr header
	jsr showpass		; the passes done and the time
	.ifdef XR
	jsr showsize
	.endif
	PRINT 6, 0, s_result
	lda NSOLID
	ora NINT
	bne su_bad
	lda #<s_noerr
	ldy #>s_noerr
	jsr puts
	.ifdef XSWEEP
	lda OSRAM		; (bank 4 NOT CHECKED: never ALL PASSED)
	cmp #3
	bne su_ap
	PRINT 21, 0, s_os4nc
	jmp su_end
su_ap
	.endif
	PRINT 21, 0, s_nextok
	jmp su_end
su_bad	lda NSOLID
	sta DVAL
	lda #0
	sta DVAL+1
	jsr putdec
	lda #<s_nsol
	ldy #>s_nsol
	jsr puts
	lda NINT
	sta DVAL
	lda #0
	sta DVAL+1
	jsr putdec
	lda #<s_int
	ldy #>s_int
	jsr puts
	PRINT 8, 0, s_legend
	jsr showlog
	PRINT 21, 0, s_nextbad	; (the supply and the contacts before any chip, whether the bit fails always or now and then)
su_end
	PRINT 22, 0, s_rt
	PRINT 23, 0, s_toggle2
	rts


	.ifndef NOXL
; The progress line for xlram.asm: the four banks against each other (XSWEEP: before that the bank being
; marched, xebprog: BANK 7, 3 OF 4).
xeprog	lda #<s_xe
	ldy #>s_xe
	jmp step
	.endif

	.ifdef BOUNCE
; banks: the parts of banks 1-3 in [REGLO, REGHI) added to the range list,
; each cut at its bank's edges (the one march goes over all of it).
banks	lda #1
	sta CURBANK
bk_lp	jsr bankrange
	bcs bk_nb
	jsr splitadd
bk_nb	inc CURBANK
	lda CURBANK
	cmp #4
	bne bk_lp
	rts

; halfa: C set if this is copy A and copy B fits (A's pass is half a pass).
halfa	lda #>LOAD
	cmp #$08
	bne ha_no
	jmp broom
ha_no	clc
	rts

; broom: C set if the RAM reaches copy B's screen block (its last page).
broom	lda #SCR1+4
	clc
	adc XOFF
	sta MTMP
	lda RAMTOP
	cmp MTMP
	rts

; bounce: write the other copy and go on there. Copy A goes up to B if the
; RAM reaches B's screen block; B always comes back down. The clock isn't
; looked at while the image and the BSS page (clock included) are copied
; and read back; it gets the time back as an allowance.
bounce	lda #>LOAD
	cmp #$08
	bne bo_dn
	jsr broom
	bcc bo_x
	lda XOFF
	bne bo_go
bo_dn	lda #0
	sec
	sbc XOFF
bo_go	sta BDIR
	ldx #24			; the time the copy takes, about 0.4 s, first:
bo_t	jsr tick		; the clock goes across with the BSS page
	dex
	bne bo_t
	lda #0
	sta BVER
	sta BFAIL
	jsr bcopy
	inc BVER
	jsr bcopy
	lda BFAIL		; the copy didn't read back: stay here (the next
	beq bo_sw		; pass's march finds that RAM)
bo_x	rts
bo_sw	lda #<resume		; on in the other copy
	sta PTR
	lda #>resume
	clc
	adc BDIR
	sta PTR+1
	jmp (PTR)

; resume: here in the other copy. Its own screen block, then the next pass.
resume	ldx #$FF
	txs
	lda DISPOK
	beq rs_go
	lda #SCR1
	sta SCRPG
	jsr scr_on
	jsr bscreen
	jsr showpass
	jsr showlog
rs_go	lda VCOUNT		; (the copy's time is in the allowance)
	sta CLKVC
	jmp pass1

; bcopy: BVER 0: write this copy's image BDIR pages away, plus BDIR on
; every byte the bitmap marks; then the rest (the bitmap, padding, BSS page)
; as is. BVER 1: read it all back the same way, BFAIL nonzero on a miss.
bcopy	lda #0
	sta PTR
	sta SPTR
	sta BMK			; (0: fetch a bitmap byte first)
	lda #>LOAD
	sta PTR+1
	clc
	adc BDIR
	sta SPTR+1
	lda #<BMAP
	sta BMP
	lda #>BMAP
	sta BMP+1
	lda #<[BMAP-LOAD]
	sta BLEFT
	lda #>[BMAP-LOAD]
	sta BLEFT+1
	ldy #0
bc_lp	lda BMK
	bne bc_hb
	lda (BMP),y
	sta BMB
	inc BMP
	bne bc_m1
	inc BMP+1
bc_m1	lda #1
	sta BMK
bc_hb	lda BMB
	and BMK
	beq bc_raw
	lda (PTR),y
	clc
	adc BDIR
	jmp bc_put
bc_raw	lda (PTR),y
bc_put	jsr bc_st
	asl BMK
	jsr bc_inc
	bne bc_lp
	lda #<[BSS+$100-BMAP]	; the rest, as is
	sta BLEFT
	lda #>[BSS+$100-BMAP]
	sta BLEFT+1
bc_r	lda (PTR),y
	jsr bc_st
	jsr bc_inc
	bne bc_r
	jmp ax0			; (Z set: written back over page $0F, copy A's code)
; bc_st: store A at (SPTR), or compare it there.
bc_st	ldx BVER
	bne bc_cmp
	sta (SPTR),y
	rts
bc_cmp	cmp (SPTR),y
	beq bc_ok
	inc BFAIL
bc_ok	rts
; bc_inc: both pointers on, one byte less to go. Z set at the end.
bc_inc	inc PTR
	bne bc_i1
	inc PTR+1
bc_i1	inc SPTR
	bne bc_i2
	inc SPTR+1
bc_i2	lda BLEFT
	bne bc_i3
	dec BLEFT+1
bc_i3	dec BLEFT
	lda BLEFT
	ora BLEFT+1
	rts
	.endif

	.ifdef OWNTEST
; owntest: this stage's own RAM (the clock not kept meanwhile). The image sum
; first, then the page test over $0800 up to TSTART (the NOT test without a
; display), then the NOT test over the screen block, with ANTIC off (the
; display list is in that block; the screen is redrawn after). The clock
; gets the time back as a fixed allowance, like the low RAM test.
owntest
	.ifdef BOUNCE
	lda #>LOAD		; copy B, or A with copy B coming: the bounce
	cmp #$08		; tests this RAM in full
	bne ot_no
	jsr broom
	bcc ot_go
ot_no	rts
ot_go
	.endif
	lda #0
	sta NTERR
	sta SUM
	sta SUM+1
	sta PTR
	lda #>LOAD
	sta PTR+1
	ldy #0
ot_sum	lda (PTR),y		; every image byte but the stored sum
	clc
	adc SUM
	sta SUM
	bcc ot_nc
	inc SUM+1
ot_nc	iny
	bne ot_s1
	inc PTR+1
ot_s1	lda PTR+1
	cmp #>CKSUM
	bne ot_sum
	cpy #<CKSUM
	bne ot_sum
	lda REFOK		; pass 1: this is the reference
	bne ot_cmp
	inc REFOK
	lda SUM
	sta REFSUM
	lda SUM+1
	sta REFSUM+1
ot_cmp	lda SUM			; changed: the bits that differ, as a hint
	eor REFSUM
	sta NTERR
	lda SUM+1
	eor REFSUM+1
	ora NTERR
	sta NTERR
	lda #0			; (the display stays on: the top rows show the
	sta NTPTR		; save page at work)
	sta BUFP
	lda #>LOAD
	sta NTPTR+1
	ldx #TSTART-[>LOAD]
	lda DISPOK		; no display: no tested save page, the NOT test
	bne ot_pg0
	jsr NTCODE
	ldx #9			; about 0.15 s
	bne ot_end
ot_pg0	lda SCRPG		; the page test, page by page
	sta BUFP+1
ot_pg	jsr PGCODE
	inc NTPTR+1
	dex
	bne ot_pg
	lda SCRON		; the screen back: it was the save page
	beq ot_nt
	jsr scr_on
	jsr bscreen
	jsr showpass
	jsr showlog
ot_nt	ldx #60			; about 1 s
ot_end	lda NTERR
	ora BADMASK+LDRIDX
	sta BADMASK+LDRIDX
ot_t	jsr tick
	dex
	bne ot_t
	rts

; sweep: the screen block, with the display on so the test can be seen.
; Row by row: the row saved in ROWBUF, inverted (read back), held inverted
; two frames, read again (bits that didn't hold), put back (read back): an
; inverse bar runs down the screen. Then the display list, NOT-tested in
; the vertical blank, while ANTIC isn't reading it. It counts its own
; frames on the clock.
ROWBUF	= PICBASE+$C8		; 40 bytes, after the page and NOT tests
sweep	lda DISPOK
	beq sw_no
	lda SCRON
	bne sw_go
sw_no	rts
sw_go	lda #0
	sta NTERR
	sta NTPTR
	lda SCRPG
	sta NTPTR+1
	ldx #24
sw_row	ldy #39
sw_inv	lda (NTPTR),y		; save, invert, read back
	sta ROWBUF,y
	eor #$FF
	sta (NTPTR),y
	eor (NTPTR),y
	ora NTERR
	sta NTERR
	dey
	bpl sw_inv
	jsr swframe
	jsr swframe
	ldy #39
sw_bk	lda ROWBUF,y		; still inverted? then back, read back
	eor #$FF
	eor (NTPTR),y
	ora NTERR
	sta NTERR
	lda ROWBUF,y
	sta (NTPTR),y
	eor (NTPTR),y
	ora NTERR
	sta NTERR
	dey
	bpl sw_bk
	lda NTPTR		; the next row
	clc
	adc #40
	sta NTPTR
	bcc sw_nc
	inc NTPTR+1
sw_nc	dex
	bne sw_row
	.ifdef BAREVC		; (the 8k tape: no room for the count: the old
sw_vb	lda VCOUNT		; wait; build.py prints it)
	cmp #124		; the display list, $3C0-$3FF: in the blank
	bcc sw_vb
	.else
	ldx #0			; the display list, $3C0-$3FF: in the blank. A
	ldy #0			; two-byte count around the poll (X and Y are free:
sw_vb	lda VCOUNT		; 64K tries, about half a second, then on), so
	cmp #124		; the blank is met a few cycles later at most
	bcs sw_vx		; (still in the blank), and a stuck VCOUNT can't
				; hold the sweep for ever
	dex
	bne sw_vb
	dey
	bne sw_vb
sw_vx
	.endif
	lda #0			; (the rows left NTPTR at +$3C0)
	sta NTPTR
	lda SCRPG
	clc
	adc #3
	sta NTPTR+1
	ldy #$C0
sw_dl	lda (NTPTR),y
	sta NTSAV
	eor #$FF
	sta (NTPTR),y
	eor (NTPTR),y
	ora NTERR
	sta NTERR
	lda NTSAV
	sta (NTPTR),y
	eor (NTPTR),y
	ora NTERR
	sta NTERR
	iny
	bne sw_dl
	lda NTERR
	ora BADMASK+LDRIDX
	sta BADMASK+LDRIDX
sw_x	rts
; swframe: wait for the next frame, and count it. Each side counted as the
; suite's vsync (system/common.asm): read at once, then every second line,
; 256 tries (Y: sweep sets it again after, and tick uses it), then on, so
; a stuck VCOUNT can't hold the sweep for ever. BAREVC (the 8k tape: no
; room): the old wait, not counted.
	.ifdef BAREVC
swframe	lda VCOUNT
	cmp #124
	bcc swframe
sf_2	lda VCOUNT
	cmp #124
	bcs sf_2
	.else
swframe	ldy #0			; to the bottom: 256 tries
sf_1	lda VCOUNT
	cmp #124
	bcs sf_b
	sta WSYNC
	sta WSYNC
	dey
	bne sf_1
sf_b	ldy #0			; back from it: 256 tries
sf_2	lda VCOUNT
	cmp #124
	bcc sf_x
	sta WSYNC
	sta WSYNC
	dey
	bne sf_2
sf_x
	.endif
	.ifdef POLLCLK
	sta CLKVC		; (counted here: not again by clkpoll)
	.endif
	jmp tick

	icl '../common/pagetest.asm'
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
	.ifdef BOUNCE
	cmp REGLO
	bcs br_s
	lda REGLO
	.else
	cmp #TSTART
	bcs br_s
	lda #TSTART
	.endif
br_s	sta RBS
	lda CURBANK
	asl
	asl
	asl
	asl
	asl
	asl
	.ifdef BOUNCE
	cmp REGHI
	bcc br_e
	lda REGHI
	.else
	cmp RAMTOP
	bcc br_e
	lda RAMTOP
	.endif
br_e	sta RBE
	lda RBS
	cmp RBE
	rts

	.ifdef PART2		; (no display checks here: the start part's)
	icl '../common/dsum.asm'
	.else
	icl '../common/display.asm'
	.endif

init_rts rts

; Low-RAM patterns: solid, checkerboard, walking 1, walking 0.
pats	.byte $00,$FF,$55,$AA
	.byte $01,$02,$04,$08,$10,$20,$40,$80
	.byte $FE,$FD,$FB,$F7,$EF,$DF,$BF,$7F
NPAT	= *-pats

	icl '../common/lib.asm'
	.ifndef NOXL
	icl '../common/xlram.asm'
; (after the library: ramat.asm must not move across a 4K edge in copy B)
	.ifdef XR
xebprog	lda #<s_bank
	ldy #>s_bank
	jsr step
	lda XEBANK
	clc
	adc #$15
	jsr putc
	ldx XEBANK
	inx
	stx DVAL
	lda #<s_cs
	ldy #>s_cs
	jsr sz_of
	lda #<s_of4
	ldy #>s_of4
	jmp puts

; xpand: an expansion's banks (xr.asm's walk: an Axlon-type card's or an Incognito's by $CFFF, the bigger XL/XE
; sizes' by port B), each marched in full as a main bank is (March C-, march2), with main RAM in again after
; each; Atari's own four are xebanks'. Row 6 says the bank's value and its place. The misses of all of them go to
; one entry of the log, XRIDX (X in its lines), with the first bad bank's value kept (XBV) and whether another
; was bad too (XMORE). Not in the refresh check.
xpand	lda NXB			; (none at the start: no walk again, which would leave its 0 at a 52K board's $CFFF)
	beq xp_r
	jsr xrset
	bcs xp_r
	lda #0
	sta XNO
	lda XRM
	sta XRV
xp_n	jsr xp_d		; (the walk's own looks into the banks too)
	jsr XR_NEXT
	lda SCRON
	sta DMACTL
	lda XRV
	cmp XRM
	bne *+3
xp_r	rts
	jsr xfour
	beq xp_n
	inc XNO
	lda #<s_xpb
	ldy #>s_xpb
	jsr step
	lda XRV
	jsr puthex
	lda XNO
	sta DVAL
	lda #<s_cs
	ldy #>s_cs
	jsr sz_of
	lda #<s_of
	ldy #>s_of
	jsr puts
	lda NXB
	jsr sz_n
	inc NBANKS
	lda BADMASK+XRIDX	; (this bank's own misses: the pass's so far kept aside)
	pha
	lda #0
	sta BADMASK+XRIDX
	lda #XRIDX
	sta CURBANK
	sta BANKOVR
	lda #1
	sta RNGN
	lda XRP0
	bit XRV
	bmi *+4
	lda XRPS		; (past a self-test in the bank: xrset)
	sta RNGS
	lda XRP1
	sta RNGE
	jsr setfmask
	jsr xp_d
	lda XRV
	jsr XR_SEL
	jsr march2
	lda XRM
	jsr XR_SEL
	lda SCRON
	sta DMACTL
	lda #0
	sta BANKOVR
	pla
	tax
	lda BADMASK+XRIDX
	beq xp_k
	ldy XRV			; a bad bank: the first one's value, or another too
	lda XMORE
	bne xp_m
	sty XBV
	inc XMORE
xp_m	cpy XBV
	beq xp_k
	lda #2
	sta XMORE
xp_k	txa
	ora BADMASK+XRIDX
	sta BADMASK+XRIDX
	jmp xp_n
xp_x	rts
; xp_d: the screen block in the window (its last place, $7C00): the picture off while a bank is in, as the short
; test's (xr.asm's xrun0); row 6 shows between two banks.
xp_d	lda SCRPG
	asl
	bcs xp_q
	bpl xp_q
	lda #0
	sta DMACTL
xp_q	rts

; showsize: row 7: the machine, or the board that it is (BOARDID), all its RAM and what it is made of:
; 800 INCOGNITO 1072K: 48K + EXP. 1024K; XL/XE 128K: 64K + 5-8 64K. The main RAM (boot.asm's RAMK; a 400/800's
; RAM at $C000 4K more), 64K with all four of Atari's banks, 2^XRU K a bank of an expansion.
SZK	= $8D			; the main RAM, K
showsize lda DISPOK
	beq xp_x
	lda #7
	jsr clrrow
	lda #7
	ldx #0
	jsr at
	BOARDID
	beq sz_m
	and #$10		; (its XL/XE map: 2; an 800's: 3)
	beq *+4
	lda #1
	adc #1			; (C set, BOARDID's match)
	bne sz_p
sz_m	lda MACHINE
sz_p	tax
	lda sz_lo,x
	ldy sz_hi,x
	jsr puts
	lda RAMK
	sta SZK
	lda MACHINE
	bne sz_t
	lda #$C0
	jsr ramat
	bcs sz_t
	lda SZK
	adc #4			; (C clear)
	sta SZK
sz_t	lda NXB			; the total: 16 (a Mosaic's 4) x NXB + the main RAM + 64 with Atari's four
	sta DVAL
	lda #0
	ldx XRU
sz_x	asl DVAL
	rol
	dex
	bne sz_x
	sta DVAL+1
	pha			; (the expansion's K, for its part of the line)
	lda DVAL
	pha
	lda X4
	cmp #4
	lda SZK
	bcc *+4
	adc #63			; (C set)
	clc
	adc DVAL
	sta DVAL
	bcc *+5
	inc DVAL+1
	lda #0
	jsr putc
	jsr putdec
	lda SZK
	sta DVAL
	lda #<s_kc
	ldy #>s_kc
	jsr sz_of
	lda X4
	cmp #4
	bne sz_e
	lda #<s_58
	ldy #>s_58
	jsr puts
sz_e	pla
	sta DVAL
	pla
	sta DVAL+1
	ora DVAL
	beq sz_k
	lda #<s_kexp
	ldy #>s_kexp
	jsr puts
	jsr putdec
sz_k	lda #$2B		; K
	jmp putc
; sz_of: the text at A/Y, then DVAL's low byte as a number; sz_n: A as a number.
sz_of	jsr puts
	lda DVAL
sz_n	sta DVAL
	lda #0
	sta DVAL+1
	jmp putdec
sz_lo	.byte <s_m8,<s_mx,<s_mix,<s_mi8
sz_hi	.byte >s_m8,>s_mx,>s_mix,>s_mi8
s_m8	dta d'400/800',$FF
s_mx	dta d'XL/XE',$FF
s_mix	dta d'INCOGNITO',$FF
s_mi8	dta d'800 INCOGNITO',$FF
s_kc	dta d'K: ',$FF
s_58	dta d'K + 5-8 64',$FF
s_kexp	dta d'K + EXP. ',$FF
s_xpb	dta d'EXP. RAM BANK $',$FF
s_cs	dta d', ',$FF
s_of4	dta d' OF 4',$FF
s_of	dta d' OF ',$FF
s_xlog	dta d'X$',$FF
s_xsw	dta d'EXP. RAM   BAD: BANK SWITCH',$FF
	.endif
	.endif

s_hburn	dta d'MEMTEST',$FF
s_hsum	dta d'SUMMARY',$FF
s_legend dta d'BANK BIT  FIRST  FAILED/PASSES',$FF
				; (the three-ways plan)
s_stop	dta d'SPACE/START/',AR_RT,d'=END AFTER PASS',$FF
	.ifdef NOXL
s_use16	dta d'XL/XE: USE DIAG-16K-MEMTEST',$FF
	.endif
				; (over s_stop, all of it: its three ways make it
s_stopping dta d'ENDING AFTER PASS           ',$FF	; 28 columns; it left AFTER PASS
s_now	dta d'NOW: ',$FF
s_low	dta d'LOW RAM',$FF
	.ifdef BOUNCE
s_main	dta d'ALL THE RAM, ONE MARCH',$FF
s_ref	dta d'REFRESH CHECK: THE SCREEN GOES OFF',$FF
s_bank	dta d'BANK ',$FF
	.else
s_bank	dta d'BANK ',$FF
s_aia	dta d'ADDRESSES',$FF
	.endif
	.ifndef NOXL
	.ifdef XR
s_xe	dta d'BANKS 5-8, ONE AGAINST ANOTHER',$FF
	.else
s_xe	dta d'130XE BANKS 5-8',$FF
	.endif
	.endif
s_pass	dta d'PASSES ',$FF
s_time	dta d'   TIME ',$FF
s_first	dta d'  FIRST ',$FF
s_failed dta d'  FAILED ',$FF
s_int	dta d' INTERMITTENT',$FF
s_more2	dta d' MORE',$FF
s_result dta d'RESULT: ',$FF
s_noerr	dta d'NO ERRORS',$FF
s_nsol	dta d' EVERY PASS, ',$FF
s_nextok dta d'ALL PASSED',$FF
	.ifdef XSWEEP
s_os4nc	dta d'RAM PASSED  BANK 4 NOT CHECKED',$FF
	.endif
s_nextbad dta d'CHECK 5V & CONTACTS FIRST',$FF	; (disk-mem's image must stay under $3100: on 16K a page more doesn't start)
				; the three ways (the three-ways plan): back to
	.ifdef CART		; the menu (the boot disk's: CART) or the test
s_rt	dta d'SPACE/START/',AR_RT,d'=MENU',$FF	; again (row 22), the tones
	.else			; and the flash (23)
s_rt	dta d'R/START/',AR_RT,d'=RETEST',$FF
	.endif
s_toggle2 dta d'T/SELECT/',AR_DN,d'=TONES  F/OPTION/',AR_UP,d'=FLASH',$FF

	.ifdef DISK		; (the boot disk: the way back, src/disk)
	icl '../disk/dload.asm'
	.endif

	.ifdef BOUNCE
; The relocation bitmap: one bit per image byte before BMAP, LSB first; set
; for the bytes that hold this copy's own page numbers (build.py).
BMAP	ins '../../build/bounce.bmap'
	.endif

	.ifdef OWNFONT
; The screen's font (screen.asm's scr_on), the suite's own (tools/mkfont.py:
; characters 0-63 and the keys' arrows, AR_UP on, all this program shows): 1K-aligned for CHBASE, in the
; image, so it needs no RAM of its own and moves with the copy (the copies
; are whole 1K blocks apart: BOFF, BOFFXL). After the bitmap: not moved.
	.align $400,0		; (the fill written: it is in the image)
MFONT	ins '../../build/dtfont.bin'
	ins '../../build/sfont.bin',+$2E0,$20
	.endif

; Pad to a whole page; the last two bytes hold the image sum (mkcas.py).
PADTO	= [[*+2+$FF]/$100]*$100
	.if PADTO-*-2>0
	:[PADTO-*-2] .byte 0
	.endif
CKSUM	.word 0
IMGEND
NREC	= [IMGEND-LOAD]/128
	.ifdef PART2
BSS	= PBSSPG*$100	; (the start part's, under the screen block)
	.if IMGEND>PBSSPG*$100
	.error "the 8K memory test's program runs into its BSS page (PBSSPG): it must fit 8K"
	.endif
	.else
BSS	= IMGEND
	.endif
TSTART	= [>BSS]+1
