; Machine/display info lines, shared by the text screens.

; machinfo: "FOUND: 400/800  RAM 16K  NTSC" on row A. PIACHK (D3's FX9):
; with the PIA bad at the boot (boot.asm's piachk, PIABAD) the machine
; can't be read, and the line says so, never a guess: "FOUND: ? (PIA BAD)
; RAM 48K  NTSC" (the RAM as the boot's probe found it, none past $BFFF).
machinfo ldx #0
	jsr at
	.ifdef PIACHK
	lda PIABAD
	bne mi_pb
	.endif
	lda MACHINE
	beq mi_8
	lda #<s_xl
	ldy #>s_xl
	bne mi_p
	.ifdef PIACHK
mi_pb	lda #<s_pbad
	ldy #>s_pbad
	bne mi_p
	.endif
mi_8	lda #<s_800
	ldy #>s_800
mi_p	jsr puts
	lda #<s_ram
	ldy #>s_ram
	jsr puts
	lda RAMK		; all of it, in K (boot.asm)
	sta DVAL
	lda #0
	sta DVAL+1
	jsr putdec
	lda ISPAL
	beq mi_n
	lda #<s_pal
	ldy #>s_pal
	bne mi_v
mi_n	lda #<s_ntsc
	ldy #>s_ntsc
mi_v	jmp puts

	.ifndef NOFONT
; chinfo: "CHAR ROM $xxxx  SCREEN $xx00" on row A.
chinfo	ldx #0
	jsr at
	lda #<s_chrom
	ldy #>s_chrom
	jsr puts
	lda CHSUM+1
	jsr puthex
	lda CHSUM
	jsr puthex
	lda CHSTAB
	bne ci_s
	lda #<s_unstab
	ldy #>s_unstab
	jsr puts
ci_s	lda #<s_scr
	ldy #>s_scr
	jsr puts
	lda SCRPG
	jsr puthex
	lda #0
	jmp puthex
	.endif

	.ifdef ROM
; putparts: the cartridge's chip probes after its RAM test (chipchk.asm,
; CHIPBAD): the parts in A (R_ROMBAD's bits: 2 ANTIC, 4 GTIA, 8 POKEY, 16
; the PIA), each named with a blank before it in the tree's order, then
; " BAD": the RAM summary's RAM PASSED  POKEY PIA BAD (and RAM FAILED  ...
; with the RAM bad too), the results page's line 0 (or its row 12, system
; common.asm's partcols: the columns these take). Uses A, X and Y.
putparts lsr			; (bit 0: none)
	sta MTMP
	ldx #0
pz_lp	lsr MTMP
	bcc pz_nx
	lda pz_lo,x
	ldy pz_hi,x
	jsr puts		; (keeps X)
pz_nx	inx
	cpx #4
	bne pz_lp
	lda #<s_bad
	ldy #>s_bad
	jmp puts
pz_lo	.byte <s_antic, <s_gtia, <s_pokey, <s_pia
pz_hi	.byte >s_antic, >s_gtia, >s_pokey, >s_pia
s_antic	dta d' ANTIC',$FF
s_gtia	dta d' GTIA',$FF
s_pokey	dta d' POKEY',$FF
s_pia	dta d' PIA',$FF
s_bad	dta d' BAD',$FF
s_bdend				; (partcols: the strings' lengths)
	.endif

s_800	dta d'FOUND: 400/800',$FF	; what the tape detected
s_xl	dta d'FOUND: XL/XE',$FF
	.ifdef PIACHK
s_pbad	dta d'FOUND: ? (PIA BAD)',$FF
	.endif
s_ram	dta d'  RAM ',$FF
s_pal	dta d'K  PAL',$FF
s_ntsc	dta d'K  NTSC',$FF
	.ifndef NOFONT
s_chrom	dta d'CHAR ROM $',$FF
s_unstab dta d' UNSTABLE',$FF
s_scr	dta d'  SCREEN $',$FF
	.endif

