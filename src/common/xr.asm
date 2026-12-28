; xr: every extra bank found and tested, one way for every machine, and an XL/XE's MMU (Mike, 2026-12-28: "the
; long ram test doeesn't even say how much ram it's testing. Short test doesn't test bank 4 on 800 with aclon or
; incognito. what about an mmu or freddy test? ... should the extra 64kb be banks 5 to 8? Then a line for third
; party ram expansions": the RAM test's lines 7, MMU, 12, BANKS 5-8, and 13, EXP. RAM: ramrow.asm's xrow; the
; menu's and the long test's total). In a one-load image's library (lib.asm), but the cartridge: there in a bank
; of its own (cart/xrbank.asm; bank 0 has no room), which bank 0 calls by XBGO (tape1/main.asm).
;
; A bank is switched into $4000-$7FFF by a byte, its value, written to one register: an XL/XE's port B (bit 4 low
; opens the window; bits 2 and 3 a 130XE's four, 1, 5, 6 and 7 a bigger board's), a 400/800's $CFFF (an
; Axlon-type card's, an Incognito's in its 800 map). No size is taken from a list: a value is a REAL BANK when
;   1. it is not main RAM (its cell changes nothing in main RAM's), and
;   2. no value with one more bit set is the same bank (so of the values that pick one bank the highest counts:
;      its unused bits are 1, on an XL/XE BASIC and the self-test out and ANTIC in main RAM), and
;   3. its cell keeps a byte: one that keeps nothing (a bank's chips dead or out: every one of its values passes
;      rules 1 and 2, 64 of them on a 130XE) is no bank. But Atari's four on an XL/XE: the window opens there, so
;      they are banks, for their line to call BAD (a 130XE's four all dead: BANKS 5-8, never a 64K machine).
; "The same bank" is asked with one cell, $7FFF: read through one value, turned over through the other, read
; again, put back at once. The cell is past a screen block's text at $7C00 and outside $5000-$57FF, where a low
; bit 7 brings the self-test in. Rule 1 on an XL/XE asks with the value's bits 3 and 2 made 01: a 256K Rambo's
; $8x group is main RAM's own four blocks, and that one is $4000-$7FFF itself, so the byte turned over there is
; main RAM's $7FFF and never one at $3FFF, $BFFF or $FFFF. An Incognito's $40 and $80 are its $C0 again, 64 banks
; of its 256 values; a real Axlon's unused high bits fold the same way.
; Atari's own four, $E3 $E7 $EB $EF with all four there, are banks 5 to 8 as ever (X4); every other real bank is
; the expansion's (NXB), 16K each.
;
; The code is copied to XRAT, tested low RAM (page 6: never in the window, under the cartridge or under a ROM a
; value brings in), and runs there: the window can hold this program. Interrupts are off (the start's, stage
; 2's). Every entry ends with main RAM in again, XRM: port B as found, or 0, on which an Axlon's register always
; ends. $D380-$D3FF is never touched.
;   xrset   the copy, the machine's register in it; XRM. C set: no walk (an XL/XE's PIA bad, or its port B no live
;           port: xlive; no RAM at $7FFF; the
;           32k+ tape on a 400/800: its program lies in the window and may be in a bank: $CFFF can't be read, so
;           it couldn't be put back)
;   XR_NEXT the next real bank below XRV (0 to start), in XRV and A; Z: none left
;   XR_FILL bank XRV filled: a byte holds its place in its page, its page and its bank, so a bank or a page that
;           answers for another reads wrong. XR_READ the same read back: XRE the bank's bad bits, XRN how many
;           bytes, XRF the first: where, what was written, what it read. About 0.3 s a bank each (15, 16 cycles a byte)
xrset	lda RAMTOP		; (first: with no RAM at $7FFF nothing is written, xlive's look at port B neither)
	cmp #$80
	bcc xs_n
	lda MACHINE
	.ifdef ONE32
	beq xs_n
	.else
	beq xs_r
	.endif
	lda PIABAD
	bne xs_n
	jsr xlive
	bcs xs_n
xs_r	ldx #0
xs_c	lda xr_src,x
	sta XRAT,x
	inx
	cpx #xr_len
	bne xs_c
	lda PORTB		; (an XL/XE's: bit 4 high, the window shut)
	ldx MACHINE
	bne xs_m
	lda #$FF		; a 400/800: the register is $CFFF, main RAM its 0
	sta XR_SEL+1
	lda #$CF
	sta XR_SEL+2
	txa
xs_m	sta XRM
	clc
	rts
xs_n	sec
	rts
; xlive: an XL/XE's port B is a live port, as xlram.asm's osoff asks before it switches (never a compare with the
; value just written: with a register select line stuck the address is another register's): bit 0 reads 1, the
; OS in; written 0 it reads 0; put back. C set: not so: no walk, no MMU test, nothing more written.
xlive	lda PORTB
	tax
	lsr
	bcc xs_n
	txa
	and #$FE
	sta PORTB
	lda PORTB
	stx PORTB
	lsr
	rts

xr_src	jmp XRAT+xq_next-xr_src	; (XR_NEXT, XR_FILL, XR_READ: vars.asm's)
	jmp XRAT+xq_fill-xr_src
	jmp XRAT+xq_read-xr_src
xq_sel	sta PORTB		; (xrset: a 400/800's $CFFF)
	rts
; xr_same: are values A and Y one bank? NE: yes. X, Y used.
xr_same	sta XRS
	sty XRW
	tya
	jsr XR_SEL
	lda XRCELL
	sta XRC
	lda XRS
	jsr XR_SEL
	lda XRCELL
	sta XRT
	eor #$FF
	sta XRCELL
	lda XRW
	jsr XR_SEL
	ldx XRCELL
	lda XRS
	jsr XR_SEL
	lda XRT
	sta XRCELL		; put back before anything else
	jsr XRAT+xr_main-xr_src
	cpx XRC
	rts
xq_next	dec XRV
	beq xn_x		; (0 is no bank: main RAM's value, or with bit 0 low no value of an XL/XE's)
	lda XRV
	ldx MACHINE
	beq xn_g
	and #$11		; an XL/XE: the OS in, the window open
	cmp #$01
	bne xq_next
	lda XRV
	and #$F3		; (rule 1 with the window's own block of a 256K Rambo's main group)
	ora #$04
xn_g	ldy XRM
	jsr XRAT+xr_same-xr_src
	bne xq_next		; main RAM
	lda #$80
	sta XRB
xn_b	lda XRB
	bit XRV
	bne xn_k
	ora XRV
	tay
	lda XRV
	jsr XRAT+xr_same-xr_src
	bne xq_next		; a value above is this bank
xn_k	lsr XRB
	bne xn_b
	lda XRV			; rule 3: turned over through the value itself, it reads turned over
	tay
	jsr XRAT+xr_same-xr_src
	bne xn_v
	jsr xfour		; (main RAM is in, and so the library, which the window can hold)
	bne xq_next
xn_v	lda XRV
xn_x	rts
xr_main	lda XRM
	jmp XR_SEL
	.ifndef XSWEEP		; (the long test marches a bank with its own march: the walk alone)
xq_fill	jsr XRAT+xr_in-xr_src
xf_p	lda PTR+1
	eor XRV
	tax
xf_b	txa
	sta (PTR),y
	inx
	iny
	bne xf_b
	inc PTR+1
	bpl xf_p
	bmi xr_main		; (always)
xr_in	lda XRV			; the bank in, PTR at its start, Y 0
	jsr XR_SEL
	ldy #0
	sty PTR
	lda #$40
	sta PTR+1
	rts
xq_read	jsr XRAT+xr_in-xr_src
	sty XRE
	sty XRN
	sty XRN+1
xd_p	lda PTR+1
	eor XRV
	tax
xd_b	txa
	eor (PTR),y
	beq xd_k
	pha
	lda XRN
	ora XRN+1
	bne xd_c
	sty XRF			; the first
	lda PTR+1
	sta XRF+1
	stx XRF+2
	lda (PTR),y
	sta XRF+3
xd_c	inc XRN
	bne xd_o
	inc XRN+1
xd_o	pla
	ora XRE
	sta XRE
xd_k	inx
	iny
	bne xd_b
	inc PTR+1
	bpl xd_p
	bmi xr_main		; (always)
	.else
xq_fill
xq_read
	.endif
xr_len	= *-xr_src
	.if [xr_len>253] .or [xq_sel-xr_src<>9]
	.error "xr: over its page of low RAM (to $07FC in the long test), or its entries moved (vars.asm)"
	.endif

; xcount: the walk: X4, how many of Atari's four are real banks, and NXB, the expansion's. At every start
; (tape1/main.asm: the menu's total needs them when the RAM test is skipped) and before the test (xrun0). XRV 0
; after it. A 400/800's byte at $CFFF is kept: it is the register's, 0 after the walk, or with no card a 52K
; board's RAM, which gets its byte back (and no bank found is no walk again: xrun0, the long test's xpand).
; An XL/XE's window open with bit 4 high (PB4 stuck low at the MMU): main RAM's $7FFF is then another cell with
; bits 3 and 2 turned over, and the walk found nothing (rule 2: every value's one with bit 4 set is the same
; bank): X4 1, not four, which is mmu's BANK SWITCH, never a good 64K machine. C set: no walk (xrset's).
xcount	lda #0
	sta X4
	sta NXB
	sta XRV
	jsr xrset
	bcs xc_x
	lda $CFFF
	pha
xc_n	jsr XR_NEXT
	beq xc_e
	jsr xfour
	bne *+7
	inc X4
	bne xc_n		; (always)
	inc NXB
	bne xc_n		; (255 at most)
xc_e	pla
	ldx MACHINE
	bne xc_w
	ldx NXB
	bne xc_k
	sta $CFFF
xc_k	clc
xc_x	rts
xc_w	lda XRM
	eor #$0C
	tay
	eor #$0C
	jsr XRAT+xr_same-xr_src
	bne xc_k
	inc X4			; (0 till now)
	bne xc_k		; (always)
; xfour: is XRV one of Atari's four, $E3 $E7 $EB $EF on an XL/XE? Z: yes.
xfour	lda MACHINE
	eor #1
	bne xo_x
	lda XRV
	and #$F3
	cmp #$E3
xo_x	rts

	.ifndef XSWEEP
; The short test of every extra bank (stage2.asm's loop; S is looked for between two banks there): each real
; one filled, then each read, about 0.3 s a bank each way.
;   xrun0   the walk again and the test's start; XNOFF: no expansion on an Incognito in its 800 map (by
;           BOARDID's reads): its extra RAM is off in its set-up. With the screen block in the window (SCRPG
;           $40-$7F: the 32k+ tape's always, any format's where the blocks below it are bad) the picture is off
;           from here, the walk's banks too, till xstep is done (or S: stage2.asm's skip2), the border alone:
;           ANTIC shows the bank that is in, on every board but one that leaves it bit 5
;   xstep   the next bank's write, and with every bank written the next one's read. Z: every bank read: done
; A miss goes to the errors' tables as merr's: one of Atari's four, all four there, to its bank, 5 to 8; any
; other to the expansion's entry, XRIDX, its first bad bank's value and bits kept for line 13 (XBV, DT_XRAM+15),
; and that another was bad too (XMORE). ramrow.asm's xrow makes the two lines from that. With an expansion,
; line 13 says where a pass is: WRITE n OF N, then READ n OF N (255 banks take 80 s each way).
xrun0	lda SCRPG
	asl
	bcs xu_i
	bpl xu_i
	lda #0
	sta DMACTL
xu_i	jsr xcount
	lda X4			; (the pass's beeps, one a bank: banks 5 to 8 are four more; an expansion's, up to 255, aren't beeped)
	and #4
	clc
	adc NBANKS
	sta NBANKS
	lda X4			; no bank (no walk too): XPH $FF, and xstep is done at once: XR_NEXT may not be there,
	ora NXB			; and a walk again would leave its 0 at a 52K board's $CFFF
	cmp #1
	lda #$FF
	adc #0
	sta XPH
	ldx #0
	stx XNO
	stx XBV			; (no bad bank of the expansion yet: a test again starts new)
	stx XMORE
	lda NXB
	bne xu_f
	BOARDID
	cmp #$90
	bne xu_f
	inx
xu_f	stx XNOFF
	rts
xstep	bit XPH
	bmi xu_z
	jsr XR_NEXT
	bne xu_b
	lda XPH			; a pass's end: the reads, or done (Z)
	bne xu_z
	inc XPH
	sta XNO
	bne xstep		; (always: XPH 1)
xu_z	lda SCRON		; (the picture again: xrun0)
	sta DMACTL
	lda #0
	rts
xu_b	inc XNO
	lda NXB
	beq xu_g
	lda #13
	ldx #11
	jsr at
	lda #<s_xwr
	ldy #>s_xwr
	ldx XPH
	beq *+6
	lda #<s_xrd
	ldy #>s_xrd
	jsr puts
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
	jsr putc
xu_g	lda XPH
	bne xu_r
	jsr XR_FILL
xu_nz	lda #1			; (NE: more)
	rts
xu_r	jsr XR_READ
	lda XRE
	beq xu_nz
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
	bcc xu_nz
	lda #$FF		; (saturates, as merr's)
	sta ECNTLO,x
	sta ECNTHI,x
	rts			; (NE)
xu_d	sta DVAL
	lda #0
	sta DVAL+1
	jmp putdec
s_xwr	dta d'WRITE ',$FF
s_xrd	dta d'READ  ',$FF	; (as long as WRITE: over it; two blanks after the numbers for a pass's first, shorter by two)
s_xof	dta d' OF ',$FF

; mmu: an XL/XE's MMU (line 7, DT_MMU: rows.txt's results), after the start's walk. Port B's bits must really
; switch each ROM out and in with RAM beneath, no two at once: the OS (bit 0; a byte of $C000-$C0FF and one of
; $E000-$E0FF, a 1200XL's two chips), the self-test (bit 7 low, $5000), BASIC (bit 1 low, $A000) and an XEGS's
; game (bit 6 low, $A000), by a copy in low RAM (mm_src; the diag cartridge off for the last two, as undercart;
; with another cartridge over them, CARTIN, they are not looked at): with the ROM in, a byte r of the page, or
; of the fifteen after it, that is no $00 or $FF and not the page's high byte (an empty bus reads that, in and out); with it out, $00 written and read, $FF written and read, the byte put back:
;   $00 and $FF            RAM beneath, and the ROM went: good (a page that is RAM both ways too: no such ROM)
;   r both times           the ROM did not go: STAYS IN
;   $00, then r            ROM and RAM answer at once, a low wins: AND RAM
;   anything else          no RAM beneath (a 16K 600XL): good, BANK 4 says NONE
; A ROM that never comes in is its own line's to say. Then the banks, from the walk: Atari's four must be four
; or none (one to three: a select bit, PB2 or PB3, stuck; or the window open with bit 4 high, xcount's 1): BANK
; SWITCH. The first fault found is the line's. CAN'T TEST with the PIA bad (no port B). ANTIC's own access to a
; bank (bit 5) is not tested yet. With the line BAD, stage 2 tests neither bank 4 nor an extra bank: CAN'T TEST.
MMP	= XRS			; the page looked at (2, XRW with it: its low byte 0)
MMI	= XRT			; port B with the ROM in, and
MMO	= XRC			; out
MMR	= XRE			; r
MM0	= XRB			; what $00 read back, and
MM1	= XRN			; what $FF did
mmu	ldy #RS_CANT
	lda PIABAD
	bne mm_s
	jsr xlive		; (port B no live port: the PIA's too)
	bcs mm_s
	ldx #0
mm_c	lda mm_src,x
	sta XRAT,x
	inx
	cpx #mm_len
	bne mm_c
	lda PORTB
	sta XRM
	jsr XRAT
	bne mm_s
	lda X4			; (Y 0: RS_OK)
	beq mm_s
	cmp #4
	beq mm_s
	ldy #RS_MMU_SWITCH
mm_s	sty DT_MMU
	rts
; mm_src: at XRAT. Y and A: the line's result; Z: good.
mm_src	ldx #mm_n-1
mm_l	lda XRM			; port B with the entry's bit low, and high
	ora XRAT+mm_bit-mm_src,x
	sta MMI
	eor XRAT+mm_bit-mm_src,x
	sta MMO
	lda XRAT+mm_pg-mm_src,x
	cmp #$C0
	bcs mm_d		; (the OS's: in is the bit high. The others, in low: the two turned round)
	ldy MMI
	lda MMO
	sta MMI
	sty MMO
	lda XRAT+mm_pg-mm_src,x
	cmp #$A0
	bne mm_d
	.ifdef ROM
	sta CARTOFF		; under the cartridge: off
	.else
	ldy CARTIN		; another's over it: no telling
	bne mm_k
	.endif
mm_d	sta MMP+1
	ldy #0
	sty MMP
	lda MMI
	sta PORTB
mm_f	lda (MMP),y		; r
	beq mm_fn
	cmp #$FF
	beq mm_fn
	cmp MMP+1		; the page's high byte: an empty bus reads it (the last byte on it, (MMP),y's fetch of MMP+1:
	bne mm_g		; a 16K 600XL's $A000 with no game), in and out alike: no ROM's, or it is STAYS IN
mm_fn	iny
	bne mm_f
	inc MMP+1		; the next page, of sixteen (an XEGS's game starts with 2K of zeros)
	lda MMP+1
	and #$0F
	bne mm_f
	beq mm_k		; (always: nothing to tell a ROM by)
mm_g	sta MMR
	lda MMO
	sta PORTB
	lda (MMP),y
	pha
	lda #0
	sta (MMP),y
	lda (MMP),y
	sta MM0
	lda #$FF
	sta (MMP),y
	lda (MMP),y
	sta MM1
	pla
	sta (MMP),y
	lda MM1
	cmp MMR
	bne mm_k
	lda MM0
	beq mm_a		; $00, r: both at once
	cmp MMR
	bne mm_k
	clc			; r, r: it stays in
	.byte $24		; (bit zp: over the sec)
mm_a	sec
	lda XRAT+mm_res-mm_src,x
	adc #0
	tay
	bne mm_x		; (always)
mm_k	dex
	bmi *+5
	jmp XRAT+mm_l-mm_src
	ldy #0
mm_x	lda XRM
	sta PORTB
	.ifdef ROM
	sta $D500+XRBK		; (the cartridge on again, this bank)
	.endif
	tya
	rts
mm_bit	.byte $40,$02,$80,$01,$01	; (from the last: the OS first)
mm_pg	.byte $A0,$A0,$50,$E0,$C0
mm_res	.byte RS_MMU_BASIN,RS_MMU_BASIN,RS_MMU_SELFIN,RS_MMU_OSIN,RS_MMU_OSIN
mm_n	= 5
mm_len	= *-mm_src
	.if [mm_len>255] .or [RS_MMU_OSRAM<>RS_MMU_OSIN+1] .or [RS_MMU_SELFRAM<>RS_MMU_SELFIN+1] .or [RS_MMU_BASRAM<>RS_MMU_BASIN+1]
	.error "xr: mmu's copy is over a page; rows.txt's AND RAM is the number after its STAYS IN"
	.endif
	.endif
