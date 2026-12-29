; Test 1: the ROMs, by CRC32 against published tables (t1tab.asm, tools/mkromid.py), on the board
; (common/board.asm): the cartridge and the 32K tape. (t_rom8.asm: the images with no room for
; the board.) One page from the first second to the result.
;
; Its rows are the dead test's: DTRES (vars.asm) has their results, shown at once. What is read here
; can only turn an OK into BAD (t1_put); a tape, with no dead test, starts with none ($FF: not known
; yet). BASIC has no row in the dead test: DT_BASIC is this test's own. Its CRC32s and the program's
; own copy (row 17) are its own drawing, in rows the table leaves blank; DT_OWN has their result.
;
; The slots, one ROM each, in the order read: 0-2 a 400/800's three chips; 3-6 an XL/XE's OS, the 14K
; at $C000-$CFFF and $D800-$FFFF, its self-test, BASIC, the XEGS's game. The self-test (at $5000),
; BASIC and the game (at $A000) need port B, the 14K doesn't: a bad PIA stops only those three.
; A 400/800's BASIC is NONE, always. A known XL/XE OS shows its file's CRC32, all 16K, from the table;
; with its self-test BAD the 14K's own.
;
; Each is read STABN (16) times, the self-test one less (it is done before the OS's line, which goes by
; it), BASIC and the game twice: a pass over all of them, so that a chip's
; reads are seconds apart (a marginal bit can hold its value for a while), then k x 2.3 ms (STWAIT).
; The first read that differs: UNSTABLE.
;
; The CRC32 is worked out in RAM, so with a bad bank no ROM is read: the CRC32 lines, BASIC and the
; game CAN'T TEST. (The OS lines stay: the dead test read them with no RAM.) The cartridge's banks are
; still counted.
;
; Port B is a live port: a switch first reads the bits it needs at 1, then its own bit at 0, never a
; compare with the value just written (a PIA with A1 at 1 reads PBCTL there, and a write reads back).
;
; The CRC32: reflected, polynomial $EDB88320, a byte at a time from a table made here in low RAM.
	icl 't1tab.asm'

; Kept while the result is up (T3D+$02 is NPORT, +$1C common.asm's T1NOT):
T1CRC	= T3D+$03		; 4 x 4: the machine's slots' CRC32s, the first pass's
T1HAVE	= T3D+$13		; a bit a slot: read
T1SL	= T3D+$14		; the slot
T1OF	= T3D+$15		; its place in T1CRC
T1RAM	= T3D+$16		; nonzero: a RAM bank is bad
T1CS	= T3D+$17		; this program's own copy: RS_OK, RS_BAD, RS_CANT (skipped), $FF not yet
T1FB	= T3D+$18		; the first bad row's line
SKN	= T3D+$19		; the cartridge's banks counted
T1DN	= T3D+$1A		; a bit a slot: done with
; While it runs:
T1SV	= TSCR+$00		; 16: the RAM under a ROM's last bytes
STK	= TSCR+$10		; the pass; $FF the first
T1MSK	= TSCR+$11		; t1_win's: port B's bit, 0
T1PG	= TSCR+$12		; its first page
T1PN	= TSCR+$13		; its pages
SKHIT	= TSCR+$14		; not 0: skipped (sk_look)
CRC	= $86			; 4: the CRC32 being built
PGLEFT	= $8A
BWHAVE	= $8B			; t1_win: 1 read, 0 no ROM there, $FF port B didn't switch; the count: a bank bad
GAMEK	= 48			; RAMK from here: RAM at $A000 (an XEGS has 64K; without, an empty bus)
; The table, entry n's four bytes at CRCT0+n to CRCT3+n: low RAM the boot tested, which nothing keeps
; from one test to the next. CRCT0 is the one at $0700, so $07FE/$07FF never read $5A, $A5
; (tape1/main.asm: back from the long test).
CRCT3	= $0400
CRCT2	= $0500
CRCT1	= $0600
CRCT0	= $0700
	.ifdef ROM
BWAT	= $0100			; t1_low's copy: the bottom of the stack's page (the stack is at most
BWTOP	= $01C0			; 16 deep then: deadtest.py's stack_low)
T1D	= BWAT-t1_low
	.else
T1D	= 0			; (a tape runs it where it is)
	.endif

.macro PUTSTR
	lda #<:1
	ldy #>:1
	jsr puts
.endm

t_rom	jsr waitrel		; (one held from before, or stuck, skips nothing: sk_look)
	lda #1
	sta TEST
	lda #C_WORK
	sta COLBK
	ldx #$FF
	stx T1CS
	stx DT_OWN		; at work
	inx
	stx T1HAVE
	stx T1NOT
	stx SKN
	stx SKHIT
	stx T1DN
	dex
	stx STK
	lda #0			; the RAM's six rows: the dead test's and the RAM test's
	ldx #14
tr_r	ldy DTRES,x
	bmi tr_g		; ($FF: not run)
	cpy #RS_BAD
	bcc tr_g
	lda #1
tr_g	cpx #14
	bne tr_h
	ldx #6
tr_h	dex
	bne tr_r
	sta T1RAM
	ldy #RS_NONE		; BASIC: none on a 400/800
	ldx MACHINE
	beq tr_b
	ldy #$FF
	tax
	beq tr_b
	ldy #RS_CANT+1		; (needs good RAM)
tr_b	sty DT_BASIC
	jsr t1_page
	jsr crctab
	.ifdef ROM
	ldx #0			; the readers to low RAM
tr_l	lda t1_low,x
	sta BWAT,x
	inx
	cpx #t1_lend-t1_low
	bne tr_l
	.endif
tr_p	jsr t1_fst
tr_s	ldx T1SL
	lda bitn,x
	and T1DN
	bne tr_d
	jsr t1_slot
tr_d	jsr t1_nxt
	bne tr_s
tr_i	inc STK
	beq tr_i		; (the first, $FF: on to pass 1)
	ldy STK
	cpy #STABN
	beq tr_e
	STWAIT
	jmp tr_p
tr_e
	.ifndef ROM		; a tape's $E000 and $F000, two of Atari's, not of one set (the
	lda DT_OE0		; cartridge's dead test has said so); an XL/XE's are $FF
	cmp #RS_OE0_WSET3-RS_OE0_WSET0+1
	bcs tr_w
	lda DT_OF0
	cmp #RS_OF0_WSET3-RS_OF0_WSET0+1
	bcs tr_w
	cmp DT_OE0
	beq tr_w
	clc
	adc #RS_OF0_WSET0
	sta DT_OF0
	lda DT_OE0
	adc #RS_OE0_WSET0
	sta DT_OE0
	ldx #BD_OE0
	jsr bline
	ldx #BD_OF0
	lda DT_OF0
	jsr bline
tr_w
	.endif
	jsr selfchk
	stx T1CS
	jsr t1_own
; The verdict, from the rows: BADMASK+1 the items that played as beeps (3 an OS, 2 BASIC or the game,
; 6 this program's own copy), T1NOT nonzero: not all tested.
	jsr t1_fst
tr_j	ldx T1SL
	ldy t1_dt,x
	lda DTRES,y
	cmp #RS_CANT
	bcc tr_jn
	cmp #RS_BAD
	bcs tr_jb
	sta T1NOT
	bcc tr_jn		; (always)
tr_jb	lda BADMASK+1		; the first bad row's line is the verdict's
	bne tr_ji
	lda t1_bd,x
	sta T1FB
tr_ji	lda t1_it,x
	ora BADMASK+1
	sta BADMASK+1
tr_jn	jsr t1_nxt
	bne tr_j
	ldx T1CS		; DT_OWN: BAD wins over CAN'T TEST
	cpx #RS_BAD
	bne tr_jc
	lda #32
	ora BADMASK+1
	sta BADMASK+1
	bne tr_jo		; (always)
tr_jc	lda T1RAM
	beq tr_js
	ldx #RS_CANT
tr_js	txa
	beq tr_jo
	sta T1NOT
tr_jo	stx DT_OWN
	jmp tend

t1_fst	ldx MACHINE		; T1SL: this machine's first slot
	lda t1_beg,x
	sta T1SL
	rts
t1_nxt	inc T1SL		; the next; Z: no more
	ldx MACHINE
	lda T1SL
	cmp t1_beg+1,x
	rts
t1_beg	.byte 0, 3, 7

; A slot's: its place in T1CRC, its result in DTRES (6: BASIC's line), its line, its CRC32's row, its
; item; its pages, how many, port B's bit at 0; its numbers, unknown and unstable; its last pass; its table.
t1_ofs	.byte 0, 4, 8, 0, 4, 8, 12
t1_dt	.byte 6, 7, 8, 9, 10, 15, 15
t1_bd	.byte BD_OD8, BD_OE0, BD_OF0, BD_XOS, BD_SELF, BD_BASIC, BD_BASIC
t1_row	.byte 16, 17, 18, 16, 17, 18, 19	; (under BASIC's line, 14: the board's 15 to 20 are other tests', blank here)
t1_it	.byte 4, 4, 4, 4, 4, 2, 2
t1_pg	.byte $D8, $E0, $F0, $C0, $50, $A0, $A0
t1_pn	.byte 8, 16, 16, 16, 8, 32, 32
t1_pb	= *-4
	.byte $7F, $FD, $BF
t1_un	.byte RS_OD8_UNKNOWN, RS_OE0_UNKNOWN, RS_OF0_UNKNOWN, RS_XOS_UNKNOWN, RS_SELF_UNKNOWN, RS_BASIC_UNKNOWN, RS_BASIC_GAME
t1_us	.byte RS_OD8_UNSTABLE, RS_OE0_UNSTABLE, RS_OF0_UNSTABLE, RS_XOS_UNSTABLE, RS_SELF_UNKNOWN, RS_BASIC_UNSTABLE, RS_BASIC_GAMEUNST
t1_np	.byte STABN-1, STABN-1, STABN-1, STABN-1, STABN-2, 1, 1
t1_tl	.byte <t1_od8, <t1_oe0, <t1_of0, <t1_xos, <t1_self, <t1_basic, <t1_game
t1_th	.byte >t1_od8, >t1_oe0, >t1_of0, >t1_xos, >t1_self, >t1_basic, >t1_game
t1_tn	.byte T1N_OD8, T1N_OE0, T1N_OF0, T1N_XOS, T1N_SELF, T1N_BASIC, T1N_GAME
t1_nl	.byte <s_cd8, <s_ce0, <s_cf0, <s_cos, <s_cself, <s_cbas, <s_cgame
t1_nh	.byte >s_cd8, >s_ce0, >s_cf0, >s_cos, >s_cself, >s_cbas, >s_cgame

	.ifdef ROM		; (a tape's is the library's: mmu.asm)
PBT	= MTMP
	icl '../common/pbtwo.asm'
	.endif
; t1_slot: slot T1SL read once more; after its last pass (or with no need of one) named, its result put
; and its lines drawn.
t1_slot	ldx T1SL
	lda t1_ofs,x
	sta T1OF
	lda T1RAM
	bne ts_nz
	cpx #4
	bcc ts_go		; (the OS needs no port B)
	lda PIABAD
	bne ts_nz
	.ifndef ROM
	cpx #5			; a cartridge in the slot covers BASIC and the game: none
	bcc ts_go
	lda $D013			; TRIG3: 1 = one is
	lsr
	lda #RS_NONE
	bcs ts_pz
	.endif
	cpx #6
	bne ts_go
	lda RAMK
	cmp #GAMEK
	bcc ts_nz
ts_go
	.ifdef ROM
	jsr sk_look
	.endif
	jsr t1_rd
	ldx T1SL
	lda BWHAVE
	bmi ts_nz
	bne ts_rd
	lda #RS_NONE		; none there; or gone since the first pass
	bit STK
	bmi ts_pz
	jmp ts_uns
ts_pz	jmp ts_put
ts_nz	jmp ts_no
ts_rd	lda bitn,x
	ora T1HAVE
	sta T1HAVE
	ldy T1OF
	ldx #0
ts_c	lda CRC,x		; (inverted, as a CRC32 ends)
	eor #$FF
	bit STK
	bpl ts_k
	sta T1CRC,y
ts_k	cmp T1CRC,y
	bne ts_uns
	iny
	inx
	cpx #4
	bne ts_c
	ldx T1SL
	lda STK
	cmp t1_np,x
	beq ts_l
	rts
ts_l	jsr t1_look
	ldx T1SL
	bcs ts_unk
	cpx #3
	bcc ts_put
	beq ts_xos
	cpx #4
	bne ts_put
	cmp #T1N_SELF/4-1	; the self-test: any OK but the last, a blank one
	lda #RS_OK
	bcc ts_put
	lda #RS_NONE
	bne ts_put
ts_xos	ldy DTRES+10		; a known OS: its file's CRC32, but with a bad self-test
	cpy #RS_BAD
	bcs ts_put
	pha
	asl
	asl
	tay
	ldx #0
ts_f	lda t1_xos_f,y
	sta T1CRC,x
	iny
	inx
	cpx #4
	bne ts_f
	pla
	ldx #3
	bne ts_put
ts_unk	cpx #4			; the self-test: none where bit 7 is a bank's (Newell's 4 MB, always open): what was read is its RAM
	bne ts_un
	lda #$FF
	ldy #$7F
	jsr pbtwo
	ldx #4
	tay
	bne ts_un
	lda T1HAVE
	and #$EF
	sta T1HAVE
	lda #RS_NONE
	bne ts_put		; (always)
ts_un	lda t1_un,x
	bne ts_bad
ts_uns	ldx T1SL
	lda t1_us,x
ts_bad	cpx #3			; an XL/XE's OS with a bad PIA: which bank port B has in isn't known
	bne ts_put
	ldy PIABAD
	beq ts_put
	lda #RS_CANT
; The result A, kept if the row is OK or not known yet. The game has BASIC's row: only a bad one counts.
ts_put	cpx #6
	bne ts_pt
	cmp #RS_BAD
	bcc ts_no
ts_pt	pha
	ldy t1_dt,x
	lda DTRES,y
	sec			; (0-27, and $FF, less 28: negative)
	sbc #RS_CANT
	bpl ts_kp
	pla
	sta DTRES,y
	pha
ts_kp	pla
ts_no	ldx T1SL
	lda bitn,x
	ora T1DN
	sta T1DN
	cpx #6			; (BASIC's own slot settles their row; its last pass is to come)
	beq t1_draw
	ldy t1_dt,x
	lda DTRES,y
	cmp #$FF		; still not known: CAN'T TEST, an XL/XE's by the PIA or (the second need) the
	bne t1_draw		; RAM, a 400/800's by the RAM
	lda PIABAD
	eor #1
	and MACHINE
	ora #RS_CANT
	sta DTRES,y
; t1_draw: slot T1SL's lines: its CRC32 (its name from the start, but the game's, which only an XEGS has;
; done with and not read, CAN'T TEST, or NONE as its row), its row.
t1_draw	ldx T1SL
	cpx #6
	bcc td_c
	lda bitn,x
	and T1HAVE
	beq td_r
td_c	lda t1_row,x
	jsr brow
	PUTSTR s_crc
	ldx T1SL
	lda t1_nl,x
	ldy t1_nh,x
	jsr puts
	ldx T1SL
	lda t1_row,x
	ldx #16
	jsr at
	ldx T1SL
	lda bitn,x
	and T1HAVE
	beq td_n
	lda #4			; '$', then the high byte first
	jsr putc
	ldy #4
	lda t1_ofs,x
	tax
td_h	lda T1CRC+3,x
	jsr puthex
	dex
	dey
	bne td_h
	beq td_r
td_n	lda bitn,x
	and T1DN
	beq td_r
	ldy t1_dt,x
	lda DTRES,y
	cmp #RS_NONE
	beq td_no
	PUTSTR s_cant
	jmp td_nc
td_no	PUTSTR s_none
td_nc	lda #RS_NONE		; (CAN'T TEST's colour too)
	sta DVAL
	jsr bl_c
td_r	ldx T1SL
	ldy t1_dt,x
	lda DTRES,y
	cmp #$FF
	beq td_x
	pha
	lda t1_bd,x
	tax
	pla
	jmp bline
td_x	rts

; t1_page: the page with what is known so far.
t1_page	lda #BS_T1
	jsr bpage
	.ifndef ROM
	PRINT 22, 0, s_t1bl	; (nothing to skip on a tape: the key's 15 columns alone, the machine at the row's right stays)
	.endif
	jsr t1_fst
tg_l	jsr t1_draw
	jsr t1_nxt
	bne tg_l
	lda DT_BASIC
	cmp #$FF
	beq t1_own
	ldx #BD_BASIC
	jsr bline
; t1_own: row 20, this program's own copy: OK or BAD; the cartridge's count of its banks as it runs, and
; where it was skipped.
t1_own	lda #20
	jsr brow
	PUTSTR s_own
t1_cnt	lda #20			; (the count writes over itself: no blank row in between)
	ldx #11
	jsr at
	lda T1CS
	beq to_ok
	cmp #RS_BAD
	beq to_bad
	.ifdef ROM
	lda SKN
	bne to_n
	lda T1CS		; (none yet: its name alone, till it is skipped)
	bmi to_x
to_n	PUTSTR s_bank
	lda SKN
	jsr to_dec
	PUTSTR s_of
	lda #SKBANKS
	jsr to_dec
	lda T1CS
	bpl to_c
	.endif
to_x	rts
to_ok	PUTSTR s_ok
	jmp to_r
to_bad	PUTSTR s_bad
to_r	lda T1CS
to_c	sta DVAL
	jmp bl_c
	.ifdef ROM
to_dec	sta DVAL
	lda #0
	sta DVAL+1
	jmp putdec
	.endif

; t1show: the page finished (common.asm's tshow, also back from the full-screen flashes).
t1show	lda DISPOK
	beq to_x
	lda SCRON
	bne t1_v
	jsr t1_page
t1_v	lda T1CS
	cmp #RS_BAD
	bne tv_f
	ldx #RS_BAD
	lda #<bv_fault
	ldy #>bv_fault
	jsr bverd
	PUTSTR s_own
	jmp tv_k
tv_f	lda BADMASK+1
	beq tv_n
	ldx T1FB
	jsr bfault
	jmp tv_k
tv_n	ldx #RS_OK
	lda T1NOT
	bne tv_a
	lda #<bv_pass
	ldy #>bv_pass
	bne tv_p
tv_a	ldx #RS_NONE
	lda #<bv_notall
	ldy #>bv_notall
tv_p	jsr bverd
tv_k	lda #BK_DONE
	jmp bkeys

; t1_rd: slot T1SL's CRC32 into CRC (not yet inverted); BWHAVE: t1_win's.
t1_rd	jsr crcnew
	ldx T1SL
	cpx #4
	bcs tq_w
	lda #1
	sta BWHAVE
	ldy t1_pn,x
	lda t1_pg,x
	cpx #3
	php
	jsr tq_p
	plp
	bne tr_dn
	lda #$D8		; (an XL/XE's: past the self-test's hole)
	ldy #40
tq_p	pha
	tya
	tax
	pla
	jmp crcpg
tr_dn	rts
tq_w	lda t1_pb,x
	sta T1MSK
	lda t1_pn,x
	sta T1PN
	lda t1_pg,x
	sta T1PG
	clc
	adc T1PN
	sta PTR+1
	dec PTR+1		; its last 16 bytes
	lda #$F0
	sta PTR
	jmp t1_win+T1D

; t1_look: T1CRC's in slot T1SL's table: C clear, A = its number, k; C set: not there.
t1_look	ldx T1SL
	lda t1_tl,x
	sta PTR
	lda t1_th,x
	sta PTR+1
	lda t1_tn,x
	sta T1PN
	ldy #0
tl_e	ldx T1OF
tl_b	lda (PTR),y
	cmp T1CRC,x
	bne tl_n
	inx
	iny
	tya
	and #3
	bne tl_b
	dey
	tya
	lsr
	lsr
	clc
	rts
tl_n	iny
	tya
	and #3
	bne tl_n
	cpy T1PN
	bne tl_e
	rts			; (C set)

; crctab: entry n is n shifted right 8 times, the polynomial in at each 1 shifted out. A twentieth of
; a second.
crctab	ldx #0
ct_ent	stx CRC
	lda #0
	sta CRC+1
	sta CRC+2
	sta CRC+3
	ldy #8
ct_bit	lsr CRC+3
	ror CRC+2
	ror CRC+1
	ror CRC
	bcc ct_n
	lda CRC+3
	eor #$ED
	sta CRC+3
	lda CRC+2
	eor #$B8
	sta CRC+2
	lda CRC+1
	eor #$83
	sta CRC+1
	lda CRC
	eor #$20
	sta CRC
ct_n	dey
	bne ct_bit
	lda CRC
	sta CRCT0,x
	lda CRC+1
	sta CRCT1,x
	lda CRC+2
	sta CRCT2,x
	lda CRC+3
	sta CRCT3,x
	inx
	bne ct_ent
	rts

	.ifdef ROM
; selfchk: each code bank's CRC32 of $A000-$BEFF against the one mkcar.py put in its tail (RCRCAT), 0.23 s
; a bank: every one the image uses, 0 to the menu's, the last (mkcar.py gives each its CRC32: the suite's, the long
; memory test's image, the dead test's with its words, test 2's, test 7's, the menu's). Not read: a bank's last 256
; bytes (the tail, with the CRC32 itself) and the banks after the menu's, which hold the tail alone. S, SELECT or a stick's left, any time since the test began, skips it. X = its
; result: a bank bad, whether skipped or not; skipped.
selfchk	lda #0
	sta BWHAVE
sk_bk	jsr sk_look
	ldx #RS_CANT
	bcs sk_e
	inc SKN
	jsr t1_cnt
	ldx SKN
	dex
	jsr t1_bk+T1D
	lda SKN
	cmp #SKBANKS
	bne sk_bk
	ldx #RS_OK
sk_e	lda BWHAVE
	beq sk_x
	ldx #RS_BAD
sk_x	rts
SKBANKS	= MENUBK+1

; sk_look: the skip, S, SELECT or a stick's left, down now or at an earlier look: C set. (rdfn: each only
; while its chip answers, a direction only as a new press, an S tapped between two looks too.)
sk_look	ldx #KD_GO
	jsr rdfn
	and #8
	ora SKHIT
	sta SKHIT
	cmp #1
	rts
	.else
; selfchk: this program's copy in RAM. The build puts the CRC32 of the image from CRCAT (SELFAT here) to
; its last 4 bytes in those 4 (CRCFIX, mkcas.py), so the CRC of all of it is the residue, every
; program's. X = its result.
selfchk	jsr crcnew
	lda #>SELFAT
	ldx #SELFPG
	jsr crcpg
	ldx #3
sk_cmp	lda CRC,x
	cmp sk_res,x
	bne sk_bad
	dex
	bpl sk_cmp
	inx			; (RS_OK)
	rts
sk_bad	ldx #RS_BAD
	rts
sk_res	.byte $E3, $20, $BB, $DE	; (before CRC32's final inversion)
	.endif

; What must run outside the ROMs it reads: the cartridge's copy at BWAT (it covers BASIC, and its banks
; are switched), a tape's here. Only zero page and the stack while the self-test is in: it covers the 32K
; tape's work page and screen. Its own calls by +T1D.
t1_low
crcnew	lda #$FF		; a new CRC32
	sta CRC
	sta CRC+1
	sta CRC+2
	sta CRC+3
	rts
; crcpg: X pages from page A into the CRC: 52 cycles a byte.
crcpg	sta PTR+1
	stx PGLEFT
	lda #0
	sta PTR
	tay
cp_lp	lda (PTR),y
	eor CRC
	tax
	lda CRC+1
	eor CRCT0,x
	sta CRC
	lda CRC+2
	eor CRCT1,x
	sta CRC+1
	lda CRC+3
	eor CRCT2,x
	sta CRC+2
	lda CRCT3,x
	sta CRC+3
	iny
	bne cp_lp
	inc PTR+1
	dec PGLEFT
	bne cp_lp
	rts
; t1_win: the ROM that port B's bit (T1MSK) brings in, T1PN pages from T1PG. PTR: its last 16 bytes, a
; cartridge's tail, which no ROM leaves as the RAM's: the same after the switch is no ROM (a 1200XL's
; BASIC, any but an XEGS's game). The self-test is read whatever is there: every XL/XE has one.
t1_win	lda #$FF
	sta BWHAVE
	.ifdef ROM
	sta CARTOFF		; the cartridge off
	.else
	lda #0			; ANTIC off: its display list is in the self-test's window
	sta DMACTL
	.endif
	lda PORTB		; before: the self-test, the game and BASIC out, the OS in; not so:
	pha			; nothing written
	and #$C3
	cmp #$C3
	bne tw_x
	ldy #15
tw_s	lda (PTR),y
	sta T1SV,y
	dey
	bpl tw_s
	pla
	pha
	and T1MSK
	sta PORTB
	lda PORTB		; after: its bit 0
	ora T1MSK
	cmp T1MSK
	bne tw_b
	iny			; (0)
	sty BWHAVE
	lda T1MSK
	bpl tw_r		; (the self-test)
	ldy #15
tw_c	lda (PTR),y
	cmp T1SV,y
	bne tw_r
	dey
	bpl tw_c
	bmi tw_b
tw_r	inc BWHAVE
	lda T1PG
	ldx T1PN
	jsr crcpg+T1D
tw_b	pla
	sta PORTB
	pha
tw_x	pla
	.ifdef ROM
tw_bk	ldx #3-OTHER		; this bank back in
	sta $D500,x
	rts
; t1_bk: code bank X's CRC32 against its tail's; BWHAVE: not it.
t1_bk	sta $D500,x
	jsr crcnew+T1D
	lda #$A0
	ldx #$1F
	jsr crcpg+T1D
	ldx #3
tb_c	lda CRC,x
	eor #$FF
	cmp RCRCAT,x
	beq tb_n
	inc BWHAVE
tb_n	dex
	bpl tb_c
	bmi tw_bk
t1_lend
	.if BWAT+t1_lend-t1_low>BWTOP
	.error "test 1's low-RAM readers reach the stack's part of its page"
	.endif
	.else
; scr_re: ANTIC back on our display list (its address again: ANTIC's own pointer may be anywhere), if the
; text screen is in use.
scr_re	lda SCRON
	beq sr_x
	lda #<SCRDL
	sta DLISTL
	lda SCRPG
	clc
	adc #>SCRDL
	sta DLISTH
	lda #$22
	sta DMACTL
sr_x	rts
	.if *>$5000 .and t1_low<$5800
	.error "test 1's reader is inside $5000-$57FF, where the self-test ROM comes in"
	.endif
	.endif

s_crc	dta d'CRC32 ',$FF
	.ifndef ROM
s_t1bl	dta d'               ',$FF
	.endif
s_cd8	dta d'$D800',$FF
s_ce0	dta d'$E000',$FF
s_cf0	dta d'$F000',$FF
s_cos	dta d'OS',$FF
s_cself	dta d'SELF-TEST',$FF
s_cbas	dta d'BASIC',$FF
s_cgame	dta d'GAME',$FF
s_cant	dta d'CAN''T TEST',$FF
s_none	dta d'NONE',$FF
s_ok	dta d'OK',$FF
s_bad	dta d'BAD',$FF
	.ifdef ROM
s_own	dta d'CARTRIDGE',$FF
s_bank	dta d'BANK ',$FF
s_of	dta d' OF ',$FF
	.else
s_own	dta d'TAPE',$FF
	.endif

ARB	= AR_UP			; (the arrows in the OS's font, and in the cartridge's copy in RAM)
IN_T1	= 1
	icl '../common/board.asm'
