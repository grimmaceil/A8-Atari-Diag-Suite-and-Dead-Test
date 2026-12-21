; An 8K tape's start part (vars.asm's PARTS; the three-ways plan's Task 8:
; "the 8K tapes ... a further load part where 8K won't hold it"). 8K holds
; none of the 8K tapes' tests together with the start test (inset) and the
; three ways' reads (report.asm's rdfn), so each of them (but the sound
; tape, which fits) is two parts: this one, which the OS boots, and the
; tape's program, which it loads over itself (diag-8k-01-ram: and that
; one's stage 2 after, on 16K and up, as before).
; One source for all of them; build.py's defines for the tape name it
; (name.asm) and pick what its boot has (PIACHK, NORAMK; WANT_ROM: the
; font's sum for test 1's lines).
;   boot.asm    alive, this part's sum, low RAM, the RAM's size, the block
;               for low RAM copied down (low.asm: the next part's loader and
;               the start test, which neither part has room for), the PIA
;               where the tape checks it, the start test (LINSET), the
;               machine;
;   display.asm the display's checks and a quick test of the screen block
;               (the top 1K of 8K; the RAM tape's program tests it again
;               with its march, the memory test sweeps it every pass);
;   then its screen (the tape's name, PART 1; the machine; HELD: and what
;   the start test dropped) and the next part: LNEXT.
; A fault here (this part's sum, low RAM) plays the RAM's code, as every
; tape's boot does, and stays. Everything it found is in the BSS page
; (PBSSPG), which the program takes as it is.
; DSKLD (the disk set's copies): the program is on the disk after this
; part's sectors, DSKAT sectors in front of this part (build.py: 1 a plain
; disk, 5 behind the two-program boot's four).

	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/faults.asm'
	icl '../common/defs.asm'

PARTS	= 1
PART1	= 1
QUICKSCR = 1			; display.asm: the quick screen-block test
NORAMT	= 1			; lib.asm: no RAM test engine
NOPASS	= 1			; report.asm: no result waits here, so no pass
	.ifndef WANT_ROM	; display.asm, info.asm: the font's sum only where
NOFONT	= 1			; test 1's lines show it
	.endif

	opt h-
LOAD	= $0800
	org LOAD

; Cassette boot header. The OS reads NREC records to LOAD, then JSRs LOAD+6.
	.byte 0
	.byte NREC
	.word LOAD
	.word init_rts

	icl '../common/boot.asm'

	jsr dprereq
	lda DISPOK		; no display: beeps only (ANTIC stays off)
	beq p1_ld
	jsr redraw
p1_ld
	.ifdef DSKLD		; the program's first sector: after this part's
	lda #[IMGEND-LOAD]/128+DSKAT
	sta LSEC		; (LSEC+1: 0 in the block)
	.endif
	icl '../common/lscreen.asm'
	lda #>LOAD		; (the program loads here, over this part)
	jmp LNEXT

; redraw: this part's screen (scrtoggle's too, report.asm: a fault's flash
; and back).
redraw	jsr scr_on
	lda #<s_p1
	ldy #>s_p1
	jsr header
	lda #2
	jsr machinfo
	jsr held
	PRINT 22, 0, s_p2
	rts
s_p1	dta d'PART 1',$FF
s_p2	dta d'PART 2 FOLLOWS',$FF

	icl '../common/display.asm'
	icl '../tape1/held.asm'

init_rts rts

; Low-RAM patterns: solid, checkerboard, walking 1, walking 0.
pats	.byte $00,$FF,$55,$AA
	.byte $01,$02,$04,$08,$10,$20,$40,$80
	.byte $FE,$FD,$FB,$F7,$EF,$DF,$BF,$7F
NPAT	= *-pats

	icl '../common/lib.asm'

wlsrc	ins '../../build/wrlow-parts.bin'	; (wrlow.asm at WRLOW: boot.asm's lw_c3)
wllen	= *-wlsrc
; The block for low RAM (low.asm, assembled at LOWAT: build.py), which
; boot.asm copies down once low RAM passed: $0480-$07FF.
lowsrc
	.ifdef DSKLD
	ins '../../build/low-disk.bin'
	.else
	ins '../../build/low-tape.bin'
	.endif
	.if *-lowsrc>$0800-LOWAT
	.error "the block for low RAM is over $07FF"
	.endif
	:[$0800-LOWAT-[*-lowsrc]] .byte 0

; Pad to a whole page; the last two bytes hold the image sum (mkcas.py).
PADTO	= [[*+2+$FF]/$100]*$100
	.if PADTO-*-2>0
	:[PADTO-*-2] .byte 0
	.endif
CKSUM	.word 0
IMGEND
NREC	= [IMGEND-LOAD]/128
BSS	= PBSSPG*$100
TSTART	= [>BSS]+1
	.if IMGEND>PBSSPG*$100
	.error "an 8K tape's start part runs into its BSS page (PBSSPG)"
	.endif
