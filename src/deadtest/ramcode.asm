; Stage A's work, run from the good page whose base is RB (each .local in
; stagea.asm sets RB and includes this; stagea.asm copies the bytes to
; RB+$500 and jumps there). Assembled for RB+$500 with org r:, stored in
; place. No stack, no zero page (the good page may be in bank 2 or 3, with
; zero page and the stack page bad): the primitives return through R_RET,
; and their pointers are their own operands (this runs in RAM).
;
; The good page (the plan's ledger: B = RB):
;   B+$000  the OS rows' lines, 40 columns each (rows 9, 10, 11; to 15)
;   B+$118  free (more detail rows: the specific-diagnoses plan's D3, D4)
;   B+$280  the console bank's results page (not stage A's: R_PAGE)
;   B+$3C0  their display-list fragments, 4 bytes apart
;   B+$400  the work: below
;   B+$500  this code, to B+$1BFF at most ($1700 bytes): stage B passed the
;           whole bank (bank 1's $0900-$1FFF is all an 8K machine has;
;           bank 2's $4500-$5BFF and bank 3's $8500-$9BFF are inside
;           what stage B tests). Its first bytes are the CRC routines,
;           behind a jmp: what runs while the XL's self-test ROM covers
;           $5000-$57FF (crcpg, c8pass, crc8pg, and mxl's two switches, the
;           macro STREAD in stagea.asm) stays below $5000 in the bank-2
;           build (the .error at rend; each STREAD checks its own).
; No two work labels overlap, here or in chips.asm (WORKSPAN, at rend).
R_LINES	= RB
R_PAGE	= RB+$280		; B+$280-$3BF: the console bank's results page, not
				; stage A's (the flow-first plan's Task 11, call
				; C16: framemac.asm's PG_TI to PG_MK; written after stage A,
				; with POKEY's probes failed: conbank.asm's PGB)
R_FRAG	= RB+$3C0
R_SAVB	= RB+$400		; DDRB (a RAM result) while the self-test ROM is in
R_CRC	= RB+$404		; the CRC32 being made
R_FLT	= RB+$408		; 0: every byte so far read its own page number
R_RET	= RB+$40A		; a primitive's return address
R_N	= RB+$40C		; pages or entries left
R_SLOT	= RB+$40D		; a CRC's slot (0, 4, 8) in R_CRCS
R_E	= RB+$40E		; an entry's start in a table
R_A	= RB+$40F		; A, kept across CALL
R_IDS	= RB+$410		; 3 name numbers: $FF unknown, $FE not there, $FD
				; unstable
R_ROMBAD = RB+$413		; the faults, 0 at rstart: bit 0 an OS chip shown
				; unknown, not there or unstable (test 1's item 3);
				; bits 1-4 chips.asm's (the show bank's verdict
				; reads it); bit 5 NOPIABK's mark that the rest
				; of the round is its own (show.asm's spk_n, the
				; flow-first plan's Task 9, fix round 2: set only
				; with bank 1 proved, read by the show bank's
				; spk_n; since Task 15 also by the next round's
				; door, SPKBK2's s2_dr); bit 6 the speaker's
				; round's mark (SPKBK's spk_loop, with bit 3, bank
				; 1 proved: the round that reads the last resort,
				; which s2_dr counts; Task 15's review I1). Every
				; reader masks them out but ISFAULT (bit 6 never
				; without bit 3, a fault already), which takes the
				; whole byte (any bit a fault): its
				; PIA-good form, in the show bank, the console bank
				; and SPKBK alone. Of those only the console bank's
				; CB_NP way (CONRAMNP: OVERVOLTNP, no ISFAULT) and
				; the show bank's spk_n (SN_GO to the hand-over,
				; else NOPIABK's nodes and its mark asked first: on
				; to NOPIABK) run after NOPIABK in a round, and
				; neither reaches it (Task 9's re-review 3)
R_CRCS	= RB+$414		; 3 CRC32s, low byte first
R_C8	= RB+$420		; the CRC-8 being made (FX7: crcpg's, beside the
				; CRC32; c8pass's and crc8pg's, the later reads')
R_C8S	= RB+$421		; 3 CRC-8s of the first reads, by slot: R_C8S + X/4
				; (X 0, 4, 8: R_CRCS's slot)
				; (chips.asm: RB+$424-$42A; Task 17's R_PCOL RB+$42B)
R_UNST	= RB+$42C		; the first unstable chip's part, 0-3 for C, D, E,
				; F ($FF none): the show bank's words (unst)
R_STUCK	= RB+$42D		; the inputs held at the round's start, a bit each
				; (framemac.asm's STK_*: the flow-first plan's Task
				; 14, F4): not stage A's code's, written after it by
				; SPKBK2's s2_hd with bank 1 proved (framemac.asm's
				; R_STUCK, this page's at $0400)
R_PLAYS	= RB+$42E		; the round's plays of its code with GTIA's port not
				; answering (the flow-first plan's Task 15, F6): not
				; stage A's code's either: SPKBK2's, set 0 by its s2_hd,
				; raised by its s2_dr (framemac.asm's R_PLAYS)
R_K	= RB+$42F		; the passes left of a chip's STABN reads (the
				; flow-first plan's Task 16: c8pass)
R_3W	= RB+$430		; 4 bytes, not stage A's code's either: the sticks'
				; lines not read (SPKBK2's s2_hd) and the speaker's
				; beeps' looks' masks (SPKBK's spk_k): framemac.asm's
				; R_STKM, R_LC, R_LS, R_LK (the three-ways plan's
				; Task 4)
R_TPG	= RB+$434		; a turn's phrase in flight, its node page + 1 (0
				; none): not stage A's code's either, the ROM
				; phase's with bank 1 proved (framemac.asm's R_TPG:
				; ruling T12-6, task AT1)
				; (B+$4CE in bank 1's page, $08CE: INSTAT, the input
				; status handed to the suite, not stage A's code's:
				; SPKBK2's s2_hd's, framemac.asm; the three-ways
				; plan's Task 2b. The .error at rend keeps the work
				; bytes below it and the code at B+$500 above)

tmpl
	org r:RB+$500
rbeg	jmp rstart		; (the CRC routines first: see B+$500 above)

; crcnew: a new CRC32 and CRC-8, and no byte seen that isn't floating.
crcnew	lda #$FF
	sta R_CRC
	sta R_CRC+1
	sta R_CRC+2
	sta R_CRC+3
	lda #0
	sta R_FLT
	sta R_C8
	jmp (R_RET)

; crcpg: X pages from page A into the CRC32 (table-driven: crc32tab.asm)
; and, from the same reads, the CRC-8 R_C8 (FX7: polynomial $07, init 0,
; crc = table[crc EOR byte], with the no-RAM reader's table, romid.asm's
; rid_t1); R_FLT set by any byte that isn't its own page number.
crcpg	sta rd+2
	sta fl+1
	stx R_N
cp_pg	ldx #0
rd	lda $FF00,x
	tay
fl	cpy #$FF
	beq cp_f
	lda #1
	sta R_FLT
cp_f	sty cp_b+1		; (the byte, for the CRC-8 after the CRC32's)
	tya
	eor R_CRC
	tay
	lda R_CRC+1
	eor crc32t0,y
	sta R_CRC
	lda R_CRC+2
	eor crc32t1,y
	sta R_CRC+1
	lda R_CRC+3
	eor crc32t2,y
	sta R_CRC+2
	lda crc32t3,y
	sta R_CRC+3
cp_b	lda #0			; (the byte: this operand)
	eor R_C8
	tay
	lda rid_t1,y
	sta R_C8
	inx
	bne rd
	inc rd+2
	inc fl+1
	dec R_N
	bne cp_pg
	jmp (R_RET)

; c8pass: one of a chip's reads after its first (FX7's second read, STABN-1
; of them since the flow-first plan's Task 16, ruling R7: a marginal bit can
; hold a value for seconds, so the reads are spread out). Pass k (R_K =
; STABN-k, from STABN-1 down to 1) waits k x 2.3 ms first (hw.asm's STWAIT:
; each pass at another time), then reads X pages from page A into R_C8 from
; 0, as crc8pg does; the XL/XE's pass goes on through crc8pg (its self-test
; window and the rest). The caller compares each pass's CRC-8 with the
; first read's: the first that differs ends the passes, left in R_C8 for
; ident (UNSTABLE).
c8pass	sta c8_rd+2
	stx R_N
	lda #STABN
	sec
	sbc R_K
	tay
	STWAIT
	sty R_C8		; (0: STWAIT leaves Y 0 and Z set)
	beq c8_pg		; (always)
; crc8pg: X pages from page A into the CRC-8 R_C8 only (as crcpg makes it):
; the XL/XE's passes after their first part (c8pass's), which ident
; compares with the first read's.
crc8pg	sta c8_rd+2
	stx R_N
c8_pg	ldx #0
c8_rd	lda $FF00,x
	eor R_C8
	tay
	lda rid_t1,y
	sta R_C8
	inx
	bne c8_rd
	inc c8_rd+2
	dec R_N
	bne c8_pg
	jmp (R_RET)
cp_end				; (the CRC routines' end: below $5000, the .error)

rstart	lda #$FF		; no chip unstable yet (unst)
	sta R_UNST
	lda #0			; no fault yet (each check sets its bit)
	sta R_ROMBAD
	cpy #2			; the PIA's verdict, from the entry (main.asm's
	bne rmach		; round: its probe, P_PIAF, before anything was
	lda #16			; stored; Y 2 it failed, sbdone_np; the flow-first
	sta R_ROMBAD		; plan's Task 6, call C4: no second probe here):
	jmp onchk		; bit 4, and the machine test and the self-test
				; switch go through port B, so the OS is not judged
				; (onchk; FX8, ruling R43)
rmach	lda #CRUMB_OS		; the OS reads' crumb (the flow-first plan's Task 3:
	sta COLBK		; the machine test, then each chip's reads)
	lda PBCTL		; the machine (common/machtest.asm, as the suite's
	and #$FB		; entry tells it): PB0 switching the OS ROM out is
	sta PBCTL		; an XL/XE. Port B all outputs meanwhile (its latch
	lda DDRB		; is $FF: stage B), DDRB (bank 2's result) kept
	sta R_SAVB		; here
	lda #$FF
	sta DDRB
	lda PBCTL
	ora #4
	sta PBCTL
	MACHTEST
	tax			; (X: $FF an XL/XE, 0 a 400/800)
	lda PBCTL		; the direction registers selected again, as
	and #$FB		; stage B leaves them (they hold its results)
	sta PBCTL
	lda R_SAVB
	sta DDRB
	txa
	beq m800
	jmp mxl

; The 400/800: each chip on its own, read STABN times (FX7; the flow-first
; plan's Task 16): the CRC32 and a CRC-8 from the first read, a CRC-8 alone
; from each later one (PASSES), then ident.
m800	CALL crcnew
	lda #$D8
	ldx #8
	CALL crcpg
	ldy #0
	CALL crcput
	lda R_C8		; the first read's CRC-8 kept, the later reads'
	sta R_C8S		; made
	PASSES $D8,8,R_C8S
	ldx #0
	lda #<tab_d8
	ldy #>tab_d8
	CALL ident
	sta R_IDS
	CALL crcnew
	lda #$E0
	ldx #16
	CALL crcpg
	ldy #4
	CALL crcput
	lda R_C8
	sta R_C8S+1
	PASSES $E0,16,R_C8S+1
	ldx #4
	lda #<tab_e0
	ldy #>tab_e0
	CALL ident
	sta R_IDS+1
	CALL crcnew
	lda #$F0
	ldx #16
	CALL crcpg
	ldy #8
	CALL crcput
	lda R_C8
	sta R_C8S+2
	PASSES $F0,16,R_C8S+2
	ldx #8
	lda #<tab_f0
	ldy #>tab_f0
	CALL ident
	sta R_IDS+2
	ldx #2			; any chip unknown, not there or unstable: a fault
mb_lp	lda R_IDS,x		; unknown, not there, unstable or a replacement
	cmp #ROM_REPL
	bcc mb_n
	lda R_ROMBAD		; (bit 0: the OS)
	ora #1
	sta R_ROMBAD
mb_n	dex
	bpl mb_lp
	LINE 0,lbl_d8,1		; (parts: D, E, F)
	LINE 1,lbl_e0,2
	LINE 2,lbl_f0,3
	jmp chips

; The XL/XE: the 16K image as test 1 reads it ($C000-$CFFF, the self-test
; ROM for $D000-$D7FF, $D800-$FFFF); the $C000 half (to $DFFF) and the
; $E000 half on their own, shown when the image is unknown. Then the
; image read again STABN-1 times, by CRC-8 only (FX7; the flow-first plan's
; Task 16: pass k after c8pass's wait, the first that differs from the
; first read's ends them): the chip is one, so the halves' slots keep the
; image's first CRC-8 too, and ident calls all three unstable or none.
mxl	CALL crcnew
	lda #$C0
	ldx #16
	CALL crcpg
	STREAD crcpg		; (the image's $D000-$D7FF)
	lda #$D8
	ldx #8
	CALL crcpg
	ldy #4			; the $C000 half
	CALL crcput
	lda #$E0
	ldx #32
	CALL crcpg
	ldy #0			; the image
	CALL crcput
	lda R_C8		; its first CRC-8, for every slot
	sta R_C8S
	sta R_C8S+1
	sta R_C8S+2
	CALL crcnew
	lda #$E0
	ldx #32
	CALL crcpg
	ldy #8			; the $E000 half
	CALL crcput
	lda #STABN-1		; the image's later reads: as the first, the
	sta R_K			; self-test ROM in for $5000-$57FF
mx_p	lda #$C0
	ldx #16
	CALL c8pass
	STREAD crc8pg
	lda #$D8
	ldx #8
	CALL crc8pg
	lda #$E0
	ldx #32
	CALL crc8pg
	lda R_C8
	cmp R_C8S
	bne mx_px		; differs: no more (ident: UNSTABLE)
	dec R_K
	beq mx_px
	jmp mx_p		; (past a branch's reach: STREAD's switches)
mx_px	lda #1			; (an XL/XE's ROM is there: the reset ran in it)
	sta R_FLT
	ldx #0
	lda #<tab_xl
	ldy #>tab_xl
	CALL ident
	sta R_IDS
	ldx #4
	lda #<tab_c0h
	ldy #>tab_c0h
	CALL ident
	sta R_IDS+1
	ldx #8
	lda #<tab_e0h
	ldy #>tab_e0h
	CALL ident
	sta R_IDS+2
	lda R_IDS		; a fault: the image unknown and a half unknown
	cmp #ROM_REPL		; (test 1: two known halves are a known pair); a
	bcc mx_k		; replacement or unstable: a fault too
	cmp #$FF
	bne mx_b
	lda R_IDS+1
	cmp #$FF
	beq mx_b
	lda R_IDS+2
	cmp #$FF
	bne mx_k
mx_b	lda R_ROMBAD		; (bit 0: the OS)
	ora #1
	sta R_ROMBAD
mx_k	LINE 0,lbl_xl,0		; (part C: the ROM is one chip)
	lda R_IDS		; a known or unstable image: the halves' rows stay
	cmp #$FF		; blank
	beq mx_h
	BLANKLINE 1
	BLANKLINE 2
	jmp chips
mx_h	LINE 1,lbl_c0,0		; (parts: C, E)
	LINE 2,lbl_e0,2
	jmp chips

; The PIA bad (FX8, ruling R43): no OS verdict from a test that went
; through a failed PIA. MACHTEST's PB0 write (and mxl's self-test switch)
; needs port B, which a select fault can put out of reach: on an XL/XE
; with A0 at 0 the write lands on port A, the machine is taken for a
; 400/800 and its OS read as three unknown chips, a false ROM fault that
; the round would speak before the PIA. So neither runs, on either
; machine: row 9 OS NOT CHECKED, rows 10 and 11 blank, R_ROMBAD bit 0
; clear (the round's code and phrase are the PIA's). Then the other chips.
onchk	BLANKLINE 0
	DEST R_LINES
	lda #<lbl_os
	ldy #>lbl_os
	CALL puts
	DEST R_LINES+10
	lda #<s_nchk
	ldy #>s_nchk
	CALL puts
	BLANKLINE 1
	BLANKLINE 2
	jmp chips

; crcput: the CRC32 (inverted, as CRC32 ends) to slot Y of R_CRCS.
crcput	ldx #0
cu_lp	lda R_CRC,x
	eor #$FF
	sta R_CRCS,y
	iny
	inx
	cpx #4
	bne cu_lp
	jmp (R_RET)

; ident: A = the name number of slot X's CRC in the table at A/Y (romtab:
; a count, then entries of 4 CRC bytes and a name number); $FD if the
; chip's reads differ (FX7: its first CRC-8, R_C8S + X/4, isn't the last
; pass's, R_C8, the first pass that differed: unstable), first, so a chip
; out on a random bus reads
; UNSTABLE as it does with no RAM; $FF if none matches, $FE if the chip
; read as a floating bus (R_FLT 0: not there).
ident	stx R_SLOT
	txa
	lsr
	lsr
	tax
	lda R_C8S,x
	cmp R_C8
	beq id_s
	lda #$FD
	jmp (R_RET)
id_s	lda R_A			; (A as it came: CALL keeps it there)
	ldx R_FLT
	bne id_go
	lda #$FE
	jmp (R_RET)
id_go	sta id_n+1
	sty id_n+2
	clc
	adc #1
	sta id_d+1
	sta id_m+1
	tya
	adc #0
	sta id_d+2
	sta id_m+2
id_n	lda $FFFF		; the count
	sta R_N
	ldy #0
id_ent	sty R_E
	ldx R_SLOT
id_d	lda $FFFF,y
	cmp R_CRCS,x
	bne id_no
	iny
	inx
	tya
	sec
	sbc R_E
	cmp #4
	bne id_d
id_m	lda $FFFF,y		; the name number
	jmp (R_RET)
id_no	lda R_E
	clc
	adc #5
	tay
	dec R_N
	bne id_ent
	lda #$FF
	jmp (R_RET)

; puts: the $FF-ended string at A/Y to ps_d's address (set by DEST).
puts	sta ps_s+1
	sty ps_s+2
	ldx #0
ps_s	lda $FFFF,x
	cmp #$FF
	beq ps_x
ps_d	sta $FFFF,x
	inx
	bne ps_s
ps_x	jmp (R_RET)

; unst: UNSTABLE (stagea.asm's s_unst: the no-RAM reader's row, so no
; CRC after it) at puts's address (DEST: a LINE's name column); A = the
; chip's part, 0-3 for C, D, E, F, kept in R_UNST if it is the first
; unstable chip (the show bank speaks that one).
unst	ldx R_UNST
	bpl un_p
	sta R_UNST
un_p	lda #<s_unst
	ldy #>s_unst
	jmp puts		; (puts returns through R_RET: to the LINE)

; hex: slot R_SLOT's CRC32, high byte first, as 8 digits at the address
; HEXDEST set (both stores' operands).
hex	lda R_SLOT
	clc
	adc #3
	sta R_SLOT
	ldy #0
hx_b	ldx R_SLOT
	lda R_CRCS,x
	lsr
	lsr
	lsr
	lsr
	DIGIT
hx_d	sta $FFFF,y
	iny
	ldx R_SLOT
	lda R_CRCS,x
	and #$0F
	DIGIT
hx_e	sta $FFFF,y
	iny
	dec R_SLOT
	cpy #8
	bne hx_b
	jmp (R_RET)
	icl 'chips.asm'
rend
	.if rend-rbeg>$1700
	.error "stage A's RAM code is over $1700 bytes (the good page: B+$500-$1BFF)"
	.endif
	.if [RB=$4000] .and [cp_end>$5000]
	.error "code runs while the XL's self-test ROM covers $5000 (crcpg, crc8pg): keep it below"
	.endif				; (each STREAD switch checks itself)
; The work bytes, in the page's order (this map and chips.asm's): each
; ends by the next one's start, the last by the code's. (The gap at RB+$42B
; is Task 17's R_PCOL.)
	WORKSPAN R_LINES,7*40,R_PAGE	; rows 9-15's lines (15: the detail row, Task D2)
	WORKSPAN R_PAGE,$140,R_FRAG	; the console bank's results page (Task 11)
	WORKSPAN R_FRAG,$29,R_SAVB	; their fragments; chips.asm's screen at +$20
	WORKSPAN R_SAVB,1,R_CRC
	WORKSPAN R_CRC,4,R_FLT
	WORKSPAN R_FLT,1,R_RET
	WORKSPAN R_RET,2,R_N
	WORKSPAN R_N,1,R_SLOT
	WORKSPAN R_SLOT,1,R_E
	WORKSPAN R_E,1,R_A
	WORKSPAN R_A,1,R_IDS
	WORKSPAN R_IDS,3,R_ROMBAD
	WORKSPAN R_ROMBAD,1,R_CRCS
	WORKSPAN R_CRCS,12,R_C8
	WORKSPAN R_C8,1,R_C8S
	WORKSPAN R_C8S,3,R_VTOP
	WORKSPAN R_VTOP,1,R_PREV
	WORKSPAN R_PREV,1,R_WRAP
	WORKSPAN R_WRAP,1,R_T
	WORKSPAN R_T,1,R_POKPARTS
	WORKSPAN R_POKPARTS,1,R_VCNT
	WORKSPAN R_VCNT,1,R_TRY
	WORKSPAN R_TRY,1,R_UNST
	WORKSPAN R_UNST,1,R_STUCK
	WORKSPAN R_STUCK,1,R_PLAYS
	WORKSPAN R_PLAYS,1,R_K
	WORKSPAN R_K,1,R_3W
	WORKSPAN R_3W,4,R_TPG
	WORKSPAN R_TPG,1,RB+$400+INSTATO	; (INSTAT, framemac.asm: bank 1's page's,
	WORKSPAN RB+$400+INSTATO,1,rbeg	; SPKBK2's s2_hd's)
	org tmpl+[rend-rbeg]
