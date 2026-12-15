; Stage A (phase 1): from stage B when some bank passed. The first good
; bank gives a work page B (bank 1 $0400, bank 2 $4000, bank 3 $8000), and
; stage B goes to the dead bank built for it (DEADBK+2, +3, +4: SABASE):
; neither zero page nor the stack is needed, so the work runs there even
; when zero page is bad. Y says the round's PIA probe's verdict (main.asm:
; 1 passed; 2 failed, from sbdone_np, bank 1's page alone: the flow-first
; plan's Task 6, call C4) and is kept to rstart. ramcode.asm, assembled
; for B, is copied to B+$500 and run: with the PIA bad (Y 2) the OS isn't
; judged (FX8: OS NOT CHECKED), else each OS chip's CRC32, named from test 1's
; table (romtab.asm), or UNSTABLE when a later read's CRC-8 isn't the
; first's (FX7; STABN reads a chip since the flow-first plan's Task 16, each
; after its own wait: about 3.4 s on a 400/800, 4.6 s on an XL/XE), and the
; OS rows' lines and display-list fragments
; left in B for the show bank (rows 9-11); then the other chips
; (chips.asm). Then on to the show bank.
; ramcode.asm's macros and strings are here; its labels are local (ra).

	icl '../common/machtest.asm'	; MACHTEST: the machine (rstart)

; CALL target: a call with no stack: the return address to R_RET, A, X
; and Y kept (A through R_A); the target ends with jmp (R_RET).
.macro CALL
	sta R_A
	lda #<[*+16]
	sta R_RET
	lda #>[*+11]
	sta R_RET+1
	lda R_A
	jmp :1
.endm

; STREAD routine: the XL's self-test ROM in, its $5000-$57FF (8 pages)
; read by routine (crcpg or crc8pg: CALLed with A $50, X 8), and out again
; (mxl reads the 16K image this way twice). The self-test ROM is PORTB bit
; 7 low, which needs it an output: DDRB (bank 2's result) kept in R_SAVB
; meanwhile, then put back. Every byte that runs while the ROM covers
; $5000 must sit below it in the bank-2 build: the .if after the switch
; back checks each use where it is.
.macro STREAD
	lda PBCTL		; the self-test ROM in: PORTB bit 7 low, which
	and #$FB		; needs it an output: DDRB (bank 2's result)
	sta PBCTL		; kept here meanwhile
	lda DDRB
	sta R_SAVB
	lda #$FF
	sta DDRB
	lda PBCTL
	ora #4
	sta PBCTL
	lda #$7F
	sta PORTB
	lda #$50
	ldx #8
	CALL :1
	lda #$FF
	sta PORTB
	.if [RB=$4000] .and [*>$5000]
	.error "code runs while the XL's self-test ROM covers $5000 (a STREAD switch): keep it below"
	.endif
	lda PBCTL		; (the self-test ROM out again)
	and #$FB
	sta PBCTL
	lda R_SAVB
	sta DDRB
.endm

; PASSES page, pages, first: a 400/800 chip's reads after its first
; (the flow-first plan's Task 16): c8pass's STABN-1 passes over it, each
; pass's CRC-8 against first, the first read's (R_C8S's slot); the first
; that differs ends them, left in R_C8 (ident: UNSTABLE).
.macro PASSES
	lda #STABN-1
	sta R_K
ps_lp	lda #:1
	ldx #:2
	CALL c8pass
	lda R_C8
	cmp :3
	bne ps_x
	dec R_K
	bne ps_lp
ps_x
.endm

; DEST addr: puts writes there. HEXDEST addr: hex writes there.
.macro DEST
	lda #<[:1]
	sta ps_d+1
	lda #>[:1]
	sta ps_d+2
.endm
.macro HEXDEST
	lda #<[:1]
	sta hx_d+1
	sta hx_e+1
	lda #>[:1]
	sta hx_d+2
	sta hx_e+2
.endm

; DIGIT: A (0-15) as a hex digit's screen code ('0' $10, 'A' $21).
.macro DIGIT
	cmp #10
	bcc *+4
	adc #6
	adc #$10
.endm

; FRAG k: row k's fragment: mode 2 from line k.
.macro FRAG
	lda #$42
	sta R_FRAG+4*:1
	lda #<[R_LINES+40*:1]
	sta R_FRAG+4*:1+1
	lda #>[R_LINES+40*:1]
	sta R_FRAG+4*:1+2
.endm

; BLANKLINE k: line k blank (its fragment too).
.macro BLANKLINE
	ldx #39
	lda #0
	sta R_LINES+40*:1,x
	dex
	bpl *-4
	FRAG :1
.endm

; LINE k, label, part: line k as test 1 shows an OS chip: the label, the
; name at column 11 (REV and the name; a replacement's name alone, inverse;
; UNKNOWN inverse, NOT THERE, or UNSTABLE as the no-RAM reader's row: unst,
; given the chip's part, 0-3 for C, D, E, F), the CRC32 at column 29 ($
; then 8 digits; none when the chip isn't there or is unstable).
.macro LINE
	BLANKLINE :1
	DEST R_LINES+40*:1
	lda #<:2
	ldy #>:2
	CALL puts
	DEST R_LINES+40*:1+11
	lda R_IDS+:1
	cmp #$FD		; unstable (FX7)
	bne @+
	lda #:3
	CALL unst
	jmp @+5
@	cmp #$FE
	bne @+
	lda #<s_nt
	ldy #>s_nt
	CALL puts
	jmp @+4
@	cmp #$FF
	bne @+
	lda #<s_unk
	ldy #>s_unk
	CALL puts
	jmp @+2
@	sta R_N
	cmp #ROM_REPL		; a replacement: no REV
	bcs @+
	lda #<s_rev
	ldy #>s_rev
	CALL puts
	DEST R_LINES+40*:1+15
@	lda R_N
	asl
	tax
	lda romnames,x
	ldy romnames+1,x
	CALL puts
@	lda #4
	sta R_LINES+40*:1+29
	HEXDEST R_LINES+40*:1+30
	lda #4*:1
	sta R_SLOT
	CALL hex
@
.endm

; WORKSPAN label, n, next: the work bytes from label, n of them, end by
; next (ramcode.asm's work map and chips.asm's: no two overlap).
.macro WORKSPAN
	.if [:1]+[:2]>[:3]
	.error "stage A's work bytes overlap: one runs into the next (ramcode.asm's WORKSPAN lines)"
	.endif
.endm

; FRAMES n: n frames (VCOUNT back to 0 n times), each wait counted:
; probe.asm's FRAMESX with X = n (the suite's chipchk has the same wait).
; Uses A, X and Y (free in the GTIA and POKEY checks, chips.asm, that
; wait).
.macro FRAMES
	ldx #:1
	FRAMESX
.endm

; BADAT col: BAD over row 12's OK at col.
.macro BADAT
	lda #$22
	sta R_LINES+120+:1
	lda #$21
	sta R_LINES+121+:1
	lda #$24
	sta R_LINES+122+:1
.endm

; PKPUT piece: one of the detail row's pieces (s_pk's pool, below: the
; specific-diagnoses plan's Task D2), $FF-ended, into row 15 (line 6) from
; column Y; Y on past it. PKPUTX: the piece at X in the pool. Uses A and X.
.macro PKPUT
	ldx #:1-s_pk
	PKPUTX
.endm
.macro PKPUTX
pk_l	lda s_pk,x
	cmp #$FF
	beq pk_x
	sta R_LINES+240,y
	inx
	iny
	bne pk_l
pk_x
.endm

; COPYRUN from, to, length: the RAM code to the work page, run there.
.macro COPYRUN
	.rept [[:3]+255]/256
	ldx #0
	lda :1+$100*.r,x
	sta :2+$100*.r,x
	inx
	bne *-7
	.endr
	jmp :2
.endm

stagea	lda #0			; (no display list for ANTIC in this bank: the
	sta DMACTL		; screen off for the half second this takes)
	COPYRUN ra.tmpl,SABASE+$500,ra.rend-ra.rbeg

; sa_ret: the RAM code's end: on to the show bank (SHOW0, main.asm: through
; the console bank on the 8 Mbit). From bank 1's page (bank 1 proved) first
; the inputs held at the round's start, sampled again and kept in R_STUCK
; with row 13's HELD: (the flow-first plan's Task 14), in the speaker's
; second bank (spkbank2.asm's s2_hd, A SPK_HELD: a bank move, these banks
; have 71 bytes, under their 100 floor), which then goes on to SHOW0.
SPK_HELD = $48			; (framemac.asm's: deadtest.py --static, static_spkbk2)
sa_ret
	.if SABASE=$0400
	lda #SPK_HELD
	ldx #SPKBK2
	.else
	ldx #SHOW0
	.endif
	ldy #0
	jmp XBANK

lbl_d8	dta d'OS $D800',$FF
lbl_e0	dta d'OS $E000',$FF
lbl_f0	dta d'OS $F000',$FF
lbl_c0	dta d'OS $C000',$FF
lbl_xl	dta d'OS XL/XE',$FF
lbl_os	dta d'OS',$FF		; (onchk: the PIA bad, FX8)
s_rev	dta d'REV ',$FF
s_unk	dta d'UNKNOWN'*,$FF
s_nt	dta d'NOT THERE',$FF
s_unst	dta d'UNSTABLE',$FF
				; (s_nchk and rows 12-14's texts, s_chips to s_pal:
				; after the font, detail.asm)

	icl 'probe.asm'		; (macros: chips.asm's POKEY check: P_POKEY0, P_TIMER,
				; P_TIMER2)
	.local ra
RB	= SABASE
	icl 'ramcode.asm'
	.endl

	icl '../common/romtab.asm'
	icl 'crc32tab.asm'
	.def RID_NEED_RID_T1 = 1	; the CRC-8's table (FX7: crcpg, crc8pg), the
	icl 'romid.asm'			; no-RAM reader's, read from ROM (its only table here)
