; XL/XE extra RAM: the RAM under the OS ROM (bank 4) and the 130XE extended
; banks (5-8). Needs FONT (a free 1K block for the ROM font copy) and, in the
; long test (XSWEEP), its progress line, xeprog. No interrupt is on while the OS is out: the long test's clock
; is polled (tape 2's clkpoll), so all of the RAM under it is tested, page
; $FF too. Where the screen's font isn't the OS ROM's (the cartridge: its
; bank 0's, ROM; its long test's, in its image: OWNFONT) nothing is copied:
; that font stays in view with the OS out.

UOEND	= $00			; MEND $00 = up to $FFFF

; ---------------------------------------------------------------------------
	.ifdef XSWEEP
; osout: the long test (tape 2, BOUNCE) marches the RAM under an XL/XE's OS
; in the same sweep as banks 1-3 (the same 64K chips), so the OS is switched
; out for the whole march (PORTB bit 0 = 0). OSRAM: 0 not an XL/XE, 1 no RAM
; under the OS (the OS back in at once), 2 there: the OS out until osin;
; the OS ROM's font copied to FONT first (the 1K after the screen block,
; left out of the march with it: XBLK 8; the other copy tests it), unless
; the font is the long test's own (OWNFONT). The switch is osoff's
; (port B as a live port); one that fails leaves OSRAM 3, not checked
; (main.asm counts only OSRAM 2).
osout	lda #0
	sta OSRAM
	lda MACHINE
	beq oo_x
	inc OSRAM		; an XL/XE
	.ifndef OWNFONT
	ldy #0			; copy the font while the ROM is still in
	sty PTR
	sty SPTR
	lda #$E0
	sta PTR+1
	lda #>FONT
	sta SPTR+1
	ldx #4
oo_cp	lda (PTR),y
	sta (SPTR),y
	iny
	bne oo_cp
	inc PTR+1
	inc SPTR+1
	dex
	bne oo_cp
	lda #>FONT
	sta CHBASE
	.endif
	jsr osoff		; the OS out (C set: port B didn't switch:
	bcs os_font		; OSRAM 3, nothing to put back but the font)
	lda #$C0		; anything there? (a 600XL with 16K has nothing)
	jsr ramat
	bcs osin
	lda #$E0
	jsr ramat
	bcs osin
	inc OSRAM		; 2: there, the OS out
	inc NBANKS
	.ifndef OWNFONT
	lda #8			; the font's block left out with the screen's
	sta XBLK
	.endif
oo_x	rts

; osin: the OS back in, and its font.
osin	lda PBSAVE
	sta PORTB
os_font
	.ifndef OWNFONT
	lda #$E0
	sta CHBASE
	.endif
	rts
	.else

; underos: test the RAM under the XL/XE OS ROM as bank 4. PORTB bit 0 = 0
; switches the ROM out. While it is out:
;   - no interrupts: the NMI/IRQ vectors at $FFFA come from the RAM under
;     test (stage 2 already runs with SEI and NMIEN = 0; the XL RESET key is
;     a real reset, which brings the OS back);
;   - ANTIC would draw its characters from the test patterns at $E000, so
;     the ROM font is copied to FONT first and CHBASE points there (not on
;     the cartridge: its bank 0's own font, in ROM, stays in view).
; The switch is osoff's (port B as a live port); one that fails
; leaves OSRAM 3, the page's BANK 4 CAN'T TEST (ramrow.asm), never NOT
; FOUND.
underos	inc OSRAM		; an XL/XE
	.ifndef ROM
	ldy #0			; copy the font while the ROM is still in
	sty PTR
	sty SPTR
	lda #$E0
	sta PTR+1
	lda #>FONT
	sta SPTR+1
	.ifdef S1KEEP
	ldx #>[S1KEEP-FONT]	; (its last page is stage 1's results' there: stage2.asm)
	.else
	ldx #4
	.endif
uo_cp	lda (PTR),y
	sta (SPTR),y
	iny
	bne uo_cp
	inc PTR+1
	inc SPTR+1
	dex
	bne uo_cp
	lda #>FONT
	sta CHBASE
	.endif
	jsr osoff		; the OS out (C set: port B didn't switch:
	bcs uo_font		; OSRAM 3, nothing to put back but the font)
	lda #$C0		; anything there? (a 600XL with 16K has nothing)
	jsr ramat
	bcs uo_back
	lda #$E0
	jsr ramat
	bcs uo_back
	inc OSRAM		; 2: present, tested
	inc NBANKS
	lda #2			; $C000-$CFFF and $D800-$FFFF (MEND $00 = to $FFFF)
	sta RNGN
	lda #$D0
	sta RNGE
	lda #$D8
	sta RNGS+1
	lda #UOEND
	sta RNGE+1
	jsr b4m
uo_back	lda PBSAVE		; the OS back in, and its font
	sta PORTB
uo_font
	.ifndef ROM
	lda #$E0
	sta CHBASE
	.endif
	rts
	.ifdef SHLIB
; b4c0: a 400/800's bank 4 (Mike, 2026-12-28: "Short test doesn't test bank 4 on 800"): RAM at $C000 where a board
; has it (a 52K machine, an Incognito set so), $C000-$CEFF, nothing switched. Page $CF is left alone: an Axlon-type
; card's register is $CFFF, and xr.asm leaves that byte 0. OSRAM 2: ramrow.asm's OK 52K.
b4c0	lda #$C0
	jsr ramat
	bcs b4_x
	lda #2
	sta OSRAM
	inc NBANKS
	lda #1
	sta RNGN
	lda #$CF
	sta RNGE
	.endif
; b4m: bank 4 marched and its addresses tested, from $C000 in the ranges set.
b4m	lda #$C0
	sta RNGS
	lda #4
	sta CURBANK
	sta BANKOVR
	jsr setfmask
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
b4_x	rts
	.endif

; osoff: the OS ROM out (PORTB bit 0 = 0), port B checked as a live port
; (D3's FX9, plan call P13: never a compare with the value just written,
; which with A1 at 1 reads back from PBCTL, $3C). Before the switch bit 0
; must read 1 (the OS in: it runs from it), after it 0. C clear: out,
; PBSAVE as PORTB read. C set: not so, OSRAM 3 (not checked, the PIA):
; nothing written (bit 0 read 0 before: A1 at 1 reads PBCTL's $3C), or
; put back (it read 1 after: A0 at 0 reads port A's inputs).
; PIABAD: no port B at all.
osoff	lda PIABAD
	bne of_no
	lda PORTB
	sta PBSAVE
	lsr			; before: bit 0 = 1
	bcc of_no
	lda PBSAVE
	and #$FE
	sta PORTB
	lda PORTB		; after: bit 0 = 0 (C clear: out)
	lsr
	bcc of_x
	lda PBSAVE		; (still 1: put back)
	sta PORTB
of_no	lda #3
	sta OSRAM
	sec
of_x	rts

	.ifndef SHLIB		; (a one-load image's short test: xr.asm, every extra bank; stage2.asm's xrun)
; ---------------------------------------------------------------------------
; xebanks: 130XE extended RAM. With PORTB bit 4 = 0 the CPU sees extended
; bank (bits 2-3) at $4000-$7FFF instead of main RAM. Bit 5 (ANTIC access)
; is kept 1, so on a 130XE ANTIC goes on showing main RAM; a bigger board's
; ANTIC follows the CPU (a 256K Rambo's: no bit 5), so with the screen block
; in that window (its last place, $7C00) the picture is off while a bank is
; in (xesel, xemain), the border alone. Banks are charged as 5-8.
XEKEEP	= %11100011		; PORTB bits left as they were
; The PIA bad: port B isn't touched, and no bank is found.
; With main RAM at $4000 (ramat), extended RAM exists if a write with bank 0 in
; leaves main RAM's byte as it read before: the banking is proven then, whatever
; bank 0 itself reads back (a bit bad there is march2's to report, as bank 5, and
; banks all dead are still found, tested and BAD). The two bytes differ in every
; bit, so main RAM with one good bit left still shows a write that went to it.
; With none (a 16K 600XL, or main bank 2 dead), RAM there with bank 0 in is
; extended RAM (ramat again: an empty bus's noise isn't).
xebanks	lda PIABAD
	bne xe_x
	lda PORTB
	sta PBSAVE
	lda $4000		; (main RAM's byte: put back at the end. It can
	pha			; be part of the program)
	lda #$40
	jsr ramat
	bcc xe_main
	ldx #0
	jsr xesel
	lda #$40
	jsr ramat
	bcc xe_have
	bcs xe_back
xe_main	lda #$5A
	sta $4000
	ldy $4000		; (as it reads: with its bad bits)
	ldx #0
	jsr xesel
	lda #$A5
	sta $4000
	jsr xemain
	cpy $4000
	beq xe_have
xe_back	lda #0			; bank 0 is main RAM: no extended RAM
	sta BANKOVR
	jsr xemain
	pla
	sta $4000
xe_x	rts
xe_have	inc XERAM
	lda #4			; (ramrow.asm's line 12 where it has one: Atari's four)
	sta X4
	jsr xemain
	lda #0
	sta XEBANK
xe_bank
	.ifdef XSWEEP		; (the long test's row 6: the bank, BANK 7, 3 OF 4; printed with main RAM in)
	jsr xemain
	jsr xebprog
	.endif
	ldx XEBANK
	jsr xesel
	txa
	clc
	adc #5
	sta CURBANK
	sta BANKOVR
	inc NBANKS
	lda #1
	sta RNGN
	lda #$40
	sta RNGS
	lda #$80
	sta RNGE
	jsr setfmask
	jsr march2
	inc INAIA
	lda #0
	sta AIAMODE
	jsr aia
	inc AIAMODE
	jsr aia
	dec INAIA
	.ifdef SKIPKEY		; S after each bank (stage2.asm's skip2: it may not
	jsr xemain		; come back), so main RAM is in, its $4000 put back
	pla			; (kept on the stack too)
	sta $4000
	pha
	lda #0
	sta BANKOVR
	jsr skip2
	.endif
	inc XEBANK
	lda XEBANK
	cmp #4
	bne xe_bank

; The banks against each other: every byte of every bank gets its page
; number with the bank in bits 6-7, then all are checked. A bank-select
; fault (two banks the same, a bank that is main RAM) shows here.
	.ifdef XSWEEP
	jsr xemain
	jsr xeprog		; its progress line
	.endif
	lda #0
	sta XEBANK
xw_bank	ldx XEBANK
	jsr xesel
	jsr xe_pg0
xw_by	jsr xe_val
	sta (PTR),y
	iny
	bne xw_by
	inc PTR+1
	.ifdef POLLCLK		; (the long test's clock, polled)
	jsr clkpoll
	lda PTR+1
	.endif
	bpl xw_by		; up to $7FFF
	inc XEBANK
	lda XEBANK
	cmp #4
	bne xw_bank
	.ifdef XSWEEP		; the long test: its refresh check here too, in
	lda #>LOAD		; copy A's half (tape 2's rwait), on the values
	cmp #$08		; just written: the extended banks' own chips
	bne xw_nr
	jsr xemain		; (main RAM in first: rwait prints, and a screen
	jsr rwait		; at $7C00 would land in extended bank 3)
xw_nr
	.endif
	inc INAIA
	lda #0
	sta XEBANK
xc_bank	ldx XEBANK
	jsr xesel
	txa
	clc
	adc #5
	sta CURBANK
	jsr setfmask
	jsr xe_pg0
xc_by	jsr xe_val
	sta MREAD
	lda (PTR),y
	FAULTINJ
	cmp MREAD
	beq xc_ok
	jsr merr
xc_ok	iny
	bne xc_by
	inc PTR+1
	.ifdef POLLCLK
	jsr clkpoll
	lda PTR+1
	.endif
	bpl xc_by
	inc XEBANK
	lda XEBANK
	cmp #4
	bne xc_bank
	dec INAIA
	jmp xe_back

; xesel: CPU sees extended bank X at $4000-$7FFF. Keeps X.
xesel	lda SCRPG		; (the screen block in the window, $40-$7F: the picture off first)
	asl
	bcs xl_r
	bpl xl_r
	lda #0
	sta DMACTL
xl_r	txa
	asl
	asl
	sta MTMP
	lda PBSAVE
	and #XEKEEP
	ora #$20		; ANTIC: main RAM
	ora MTMP
	sta PORTB
	rts
xemain	lda PBSAVE
	sta PORTB
	lda SCRON		; (the picture again)
	sta DMACTL
	rts
xe_pg0	lda #0
	sta PTR
	tay
	lda #$40
	sta PTR+1
	rts
; xe_val: the page in bits 0-5, the bank in bits 6-7.
xe_val	lda XEBANK		; bank 0-3 -> bits 6-7
	lsr
	ror
	ror
	sta CNT
	lda PTR+1
	and #$3F
	ora CNT
	rts
	.endif
