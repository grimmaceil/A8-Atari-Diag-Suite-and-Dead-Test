; xr: every extra bank found and tested, one way for every machine, and an XL/XE's MMU (Mike, 2026-12-28: "the
; long ram test doeesn't even say how much ram it's testing. Short test doesn't test bank 4 on 800 with aclon or
; incognito. what about an mmu or freddy test? ... should the extra 64kb be banks 5 to 8? Then a line for third
; party ram expansions": the RAM test's lines 7, MMU, 12, BANKS 5-8, and 13, EXP. RAM: ramrow.asm's xrow; the
; menu's and the long test's total). In a one-load image's library (lib.asm), but the cartridge: there in a bank
; of its own (cart/xrbank.asm; bank 0 has no room), which bank 0 calls by XBGO (tape1/main.asm).
;
; A bank is switched into $4000-$7FFF by a byte, its value, written to one register: an XL/XE's port B (bit 4 low
; opens the window; bits 2 and 3 a 130XE's four, 1, 5, 6 and 7 a bigger board's), a 400/800's $CFFF (an
; Axlon-type card's, an Incognito's in its 800 map) or, with no bank there, $D7FF (xcount). No size is taken from a list: a value is a REAL BANK when
;   1. it is not main RAM (its cell changes nothing in main RAM's), and
;   2. no value with one more bit set is the same bank (so of the values that pick one bank the highest counts:
;      its unused bits are 1, on an XL/XE BASIC and the self-test out and ANTIC in main RAM), and
;   3. its cell keeps a byte: one that keeps nothing (a bank's chips dead or out: every one of its values passes
;      rules 1 and 2, 64 of them on a 130XE) is no bank. But Atari's four on an XL/XE: the window opens there, so
;      they are banks, for their line to call BAD (a 130XE's four all dead: BANKS 5-8, never a 64K machine).
; "The same bank" is asked with one cell, $7FFF: read through one value, turned over through the other, read
; again, put back at once, and read once more: a bank that isn't there on a bus that is random (the fault core's empty
; reads) must not pass for a changed one (1 in 256). The cell is past a screen block's text at $7C00 and outside $5000-$57FF, where a low
; bit 7 brings the self-test in. Rule 1 on an XL/XE asks with the value's bits 3 and 2 made 01: a 256K Rambo's
; $8x group is main RAM's own four blocks, and that one is $4000-$7FFF itself, so the byte turned over there is
; main RAM's $7FFF and never one at $3FFF, $BFFF or $FFFF. An Incognito's $40 and $80 are its $C0 again, 64 banks
; of its 256 values; a real Axlon's unused high bits fold the same way.
; Atari's own four, $E3 $E7 $EB $EF with all four there, are banks 5 to 8 as ever (X4); every other real bank is
; the expansion's (NXB), 16K each.
;
; The code is copied to XRAT, tested low RAM (page 6: never in the window, under the cartridge or under a ROM a
; value brings in), and runs there: the window can hold this program. Interrupts are off (the start's, stage
; 2's). Every entry ends with main RAM in again, XRM: port B as found, or 0, on which a 400/800's register always
; ends, $D7FF's flip-flop too, which nothing resets. $D380-$D3FF is never touched.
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
	.ifndef ONE32
	ldx MACHINE
	bne xs_m
	lda #$FF		; a 400/800: the register is $CFFF or $D7FF, main RAM its 0
	sta XR_SEL+1
	lda XRG
	sta XR_SEL+2
	txa
	.endif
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
xq_sel	sta PORTB		; (xrset: a 400/800's $CFFF or $D7FF)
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
	lda XRW
	jsr XR_SEL
	ldy XRCELL
	jsr XRAT+xr_main-xr_src
	cpy XRC			; (Y's cell isn't what it was: no bank's)
	beq *+4
	ldx XRC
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
; C set: no walk (xrset's).
; A 400/800 with no bank at $CFFF is walked once more, 30 ms, with the register at $D7FF: Buchholz's 64K 400 (the 400's I/O decoder's
; eighth output, $D700-$D7FF; bit 0 of a write into a flip-flop: 1 the extra 16K, 0 main RAM; it wakes with either, no reset clears it,
; a read gives the empty bus: archive.org/details/Atari40048KUpgrade, fig. 8) and Byrd's 800 Plus 256K (15 banks, 0 main RAM). On every other 400/800
; nothing is there. Never on an Incognito (its own page) nor an XL/XE. XRG keeps the register found for the tests after; none: $CF
; again. The flip-flop's select dead can't be told from a 48K board: no bank.
; Line 13's BANK SWITCH too (DT_XRAM; with the RAM test skipped the menu has it): a 400/800's register with a bit that switches
; nothing. A smaller card leaves its HIGH bits out: every $CFFF card documented takes the bank from the byte's low bits. So the
; bits every real bank's value has set (XNO: a value is the highest of its bank's) are 1s over 0s; a 1 under a 0 is a dead
; select bit, never a size. An Incognito has 64 banks, always: $C0, no other. A plain card's highest bit dead can't be told
; from half its size. A port B board's lost bit is another documented size as well: its two of Atari's are mmu.asm's.
xcount	lda #0
	sta X4
	sta NXB
	sta XRV
	lda #$FF
	sta XNO
	.ifndef ONE32
	lda #$CF
	sta XRG
	.endif
xc_w	jsr xrset
	bcs xc_x
	lda $CFFF
	pha
xc_n	jsr XR_NEXT
	beq xc_e
	and XNO
	sta XNO
	jsr xfour
	bne *+7
	inc X4
	bne xc_n		; (always)
	inc NXB
	bne xc_n		; (255 at most)
xc_e	pla
	ldx MACHINE
	bne xc_k
	ldx NXB
	bne *+5
	sta $CFFF
	BOARDID			; (X kept; not 0 on a 400/800: an Incognito in its 800 map)
	bne xc_a
	txa
	bne xc_l
	.ifndef ONE32
	lda XRG
	eor #$CF^$D7		; $D7FF's turn (X4, NXB, XRV 0 and XNO $FF, as the first walk began); after it $CFFF again
	sta XRG
	cmp #$D7
	beq xc_w
	.endif
	bne xc_k		; (always)
xc_a	txa
	beq xc_k		; (its extra RAM off in its set-up)
	lda XNO
	cmp #$C0
	beq xc_k
	bne xc_b		; (always)
xc_l	ldx XNO			; 1s over 0s: the lowest 1 taken off and ORed in again leaves no 0
	dex
	txa
	ora XNO
	eor #$FF
	beq xc_k
xc_b	lda #RS_XRAM_SWITCH
	sta DT_XRAM
xc_k	clc
xc_x	rts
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
xrun0	jsr xdark
	jsr xcount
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
xdark	lda SCRPG
	asl
	bcs xu_i
	bpl xu_i
	lda #0
	sta DMACTL
xu_i	rts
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

; mmu: an XL/XE's MMU (line 7, DT_MMU: rows.txt's results), after the start's walk: mmu.asm's test (its header: the one
; test, the dead test's row's too), from its copies at XRAT: the ROMs' selects, then the banks'. The first fault found is
; the line's. What the cartridge's dead test found BAD stays (ramrow.asm's rule: never made better); else it is asked
; again here. CAN'T TEST with the PIA bad (no port B). ANTIC's own access to a bank (bit 5) is not tested yet. With the
; line BAD, stage 2 tests neither bank 4 nor an extra bank: CAN'T TEST. The banks come in: xdark.
mmu	ldy DT_MMU
	bmi mm_r		; ($FF: not run)
	cpy #RS_BAD
	bcs mm_s		; (BAD already: it stays)
mm_r	ldy #RS_CANT
	lda PIABAD
	bne mm_s
	jsr xlive		; (port B no live port: the PIA's too)
	bcs mm_s
	jsr xdark
	lda PORTB
	sta XRM
	jsr mm_go
	lda SCRON
	sta DMACTL
mm_s	sty DT_MMU
	rts
	.ifdef ROM
MMCART	= XRBK			; (the cartridge on again: this bank)
	.endif
MMZ	= XRM			; (its nine bytes of page zero: XRM to XRN)
	icl 'mmu.asm'
	.if [XRN<>XRM+8] .or [XRS<>XRM+3] .or [XRW<>XRS+1]
	.error "xr: mmu.asm's page zero is XRM's nine bytes, as vars.asm has them"
	.endif
	.endif
