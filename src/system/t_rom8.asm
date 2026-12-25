; Test 1 as it was before the board (t_rom.asm), for the images with no room for it: the 8K ROM tape and
; its disk, the 16K system tape, and the boot disk's ROM piece with its RESULTS piece. It goes when they
; get the board, or go (the suite's plan, Task S9). Its ways, short:
;   item 1: the OS reads differently twice; 2: BASIC matches no revision, or reads differently; 3: an OS
;   ROM matches no known one; 4: the character set read differently twice (dprereq); 5: OS chips from
;   different revisions; 6: this program's own copy fails its CRC32 (selfchk); 7: the XEGS's game matches no known one
; Every ROM is read twice: the first read's CRC32, bit by bit (no room for a table), with a CRC-8 riding
; it, then the CRC-8 alone; two CRC-8s that differ: UNSTABLE. PASSES
; (the 16K tape): the OS 16 times. NOXLREPL (the others): no XL/XE replacements' names, no game (ROMGAME).
; RAMRULE (the boot disk: the RAM test in the same load): with a bad bank no ROM is read, each line NOT
; JUDGED: RAM FAULT, the test not counted as run; the RAM not tested: read, at best "not every test ran".
; Port B is a live port: each switch first reads the bits it changes at their known values, then the
; changed bit at its new one, never a compare with the value just written (a PIA with A1 at 1 reads PBCTL
; there, and a write reads back). A switch that fails, or PIABAD: the part is NOT CHECKED (RH_NP).
; The XL/XE OS is one 16K image, the self-test's 2K seen at $5000 with PORTB bit 7 = 0; the 1200XL's two
; 8K chips are its halves.
	.ifndef NOXLREPL
ROMGAME	= 1
	.endif
	.ifdef RAM8		; the RAM test in this load (common.asm's tresult
RAMRULE	= 1			; and tline too): above
	.endif
T1PART	= 1			; common.asm's tresult: test 1's own result can
				; be "not every test ran" (RH_NJ, RH_NT, RH_SK;
				; RH_NP)
RH_NJ	= $80			; ROMHAVE bit 7: not judged, a RAM fault (RAMRULE)
RH_NT	= $40			; bit 6: the RAM not tested
RH_SK	= $01			; bit 0: the cartridge's count skipped (ROM: SKAT)
RH_NP	= $20			; bit 5: a part not checked, the PIA (a
				; port B switch failed, or PIABAD)
RN_UNST	= $FE			; a name number: the two reads differ (UNSTABLE;
				; $FF: unknown). Above every name (romtab.asm)
RN_PIA	= $FD			; a name number: not checked, port B didn't
				; switch: NOT CHECKED. Above every
				; name too
CRC8	= TSCR+$2A		; the CRC-8 riding the CRC32's read
				; (zero page, as CRC: the 32k+ tape's self-test
				; window, osread)
C8ONLY	= TSCR+$2B		; bit 7: the read under way is the second, the
				; CRC-8 alone (crcpg, crcput); t_rom sets it
				; (sec, ror) and clears it (lsr) around each

CRC	= $86			; 4: CRC32 being built (zero page: the inner loop)
OSCRC	= T3D+$03		; 3 x 4: 400/800 chips $D800, $E000, $F000;
				; XL/XE whole, $C000 half, $E000 half
BASICCRC	= T3D+$0F		; 4
	.ifdef ROMGAME		; (romline's slots: slot n's CRC32 at OSCRC+4n,
GAMECRC	= T3D+$13		; 4   its name number at OSID+n; the game is
OSID	= T3D+$17		; 3   slot 4, so the numbers sit after its CRC32)
BASID	= T3D+$1A
GAMEID	= T3D+$1B
ROMHAVE	= T3D+$1C		; bit 1: BASIC read, bit 2: halves read, bit 3:
				; the game read (bits 1 and 3: or not checked,
				; RN_PIA), bit 4: no game under OS rev 4; bits 6
				; and 7: the RAM (RH_NT, RH_NJ); bit 0: the
				; count skipped (RH_SK); bit 5: RH_NP
SKAT	= T3D+$1D		; the cartridge: the bank its count was skipped at
GAMETAIL	= $BFF0			; 16: gameread's bytes, to tell a game ROM by
GAMEK	= 48			; RAMK from here: RAM at $A000-$BFFF (the RAM the
				; program found, boot.asm; not RAMTOP, which
				; is $A0 with BASIC in)
	.else
OSID	= T3D+$13		; 3: name number of each OSCRC ($FF: unknown)
BASID	= T3D+$16
ROMHAVE	= T3D+$17		; bit 1: BASIC read, bit 2: halves read; bits 6
	.endif				; and 7: the RAM (RH_NT, RH_NJ); bit 5: RH_NP
CRCSV	= TSCR+$00		; 16: basread's and gameread's looks at RAM
CRC1	= TSCR+$14		; 20: each slot's first read (slot n at CRC1+4n, as
				; at OSCRC+4n): crcid's other read
PGLEFT	= $8A			; crcpg: pages to go (zero page: see osread)
	.ifdef PASSES
STK	= TSCR+$2C		; the pass under way, k (t_rom)
	.endif
RTAB	= TSCR+$11		; crcid: the table's entries left
CIENT	= TSCR+$12		; crcid: offset of the entry being compared

	.ifdef WANT_ROM		; the test and its readers (not the boot disk's
				; results piece: only the ROM lines, below)
t_rom	lda #1
	sta TEST
	lda #<s_t1
	ldy #>s_t1
	jsr tpage
	.ifdef RAMRULE
	jsr ramstate		; the RAM as the suite's RAM test left it
	tax
	lda rs_have,x
	.else
	lda #0			; (no RAMRULE, the separate-load builds: as
	.endif			; before, R23)
	sta ROMHAVE
	.ifdef RAMRULE
	bpl tr_ram		; a RAM fault (RH_NJ): no ROM read at all
	jmp tr_show
tr_ram
	.endif
	lsr C8ONLY		; the OS: the CRC32 and a CRC-8 beside it, then
	jsr osread		; the CRC-8 alone (crcid: RN_UNST where the two differ)
	sec
	ror C8ONLY
	.ifdef PASSES		; (build.py's flag, where it fits) STABN reads in
	ldy #1			; all (the flow-first plan's Task 16, ruling R7):
tr_pl	sty STK			; pass k (1 to STABN-1) after STWAIT's k x 2.3 ms,
	STWAIT			; each against the first read; the first that
	jsr osread		; differs ends them (crcid: RN_UNST)
	ldx #8			; CRC-8 and this pass's (CRC1+n, CRC1+n+1)
	lda MACHINE
	beq tr_pc
	ldx #4			; (an XL/XE: the image and its $C000 half)
tr_pc	lda CRC1,x
	cmp CRC1+1,x
	bne tr_px
	dex
	dex
	dex
	dex
	bpl tr_pc
	ldy STK
	iny
	cpy #STABN
	bne tr_pl
tr_px
	.else
	jsr osread		; (no room: the second read alone)
	.endif
	lsr C8ONLY		; (the CRC32 again: selfchk's, BASIC's first)
				; the self-test's switch failed (osread: RH_NP):
	lda ROMHAVE		; the OS not checked either
	and #RH_NP
	bne tr_np
	jsr osids		; C set: one isn't a pass
	ldx #2
tr_un	lda OSID,x		; one unstable: item 1 (EOR keeps C)
	eor #RN_UNST
	beq tr_flk
	dex
	bpl tr_un
	bcc tr_osok
	lda #4			; the same twice: not a known revision
	bne tr_osb
tr_flk	lda #1
tr_osb	ora BADMASK+1
	sta BADMASK+1
	bne tr_osok		; (always)
tr_np	lda #RN_PIA		; not checked (PIA): each OS line says so
	sta OSID
	sta OSID+1
	sta OSID+2
tr_osok	jsr mixed
	jsr selfchk		; this program's own copy
	bcc tr_bas
	lda #32			; item 6
	ora BADMASK+1
	sta BADMASK+1
tr_bas
	jsr basread		; BASIC: a cartridge, or built in; twice
	bcc tr_game
	sec			; the CRC-8 alone (gone the second time: the
	ror C8ONLY		; first read's crcput left its complement there,
	jsr basread		; so the two differ: unstable)
	lsr C8ONLY
tb_2	lda #2
	ora ROMHAVE
	sta ROMHAVE
	jsr basname
	cmp #RN_UNST		; not revision A, B or C, or unstable: item 2
	bcc tr_game		; (any other cartridge reads so too: the guide
	lda #2			; says so)
	ora BADMASK+1
	sta BADMASK+1

tr_game
	.ifdef ROMGAME
	jsr gameread		; the XEGS's game, where PORTB bit 6 has one;
	bcc tg_no		; twice
	sec			; the CRC-8 alone (gone: as BASIC's)
	ror C8ONLY
	jsr gameread
	lsr C8ONLY
tg_2	lda #8
	ora ROMHAVE
	sta ROMHAVE
	ldx #GAMECRC-OSCRC	; crcid's X counts from OSCRC
	lda #<tab_game
	ldy #>tab_game
	jsr crcid
	sta GAMEID
	cmp #RN_UNST		; not a known game, or unstable: item 7
	bcc tr_font
	lda #64
	ora BADMASK+1
	sta BADMASK+1
	bne tr_font		; (always)
tg_no	tya			; not looked for (no RAM there, a cartridge in
	beq tr_font		; the slot): no line
	lda OSID		; none: said so under the XEGS's own OS
	cmp #RN_1EAF4002
	bne tr_font
	lda #16
	ora ROMHAVE
	sta ROMHAVE
	.endif

tr_font	lda CHSTAB		; the font, summed twice by dprereq
	bne tr_show
	lda #8
	ora BADMASK+1
	sta BADMASK+1
tr_show
	lda DISPOK
	beq tr_end
	lda #5
	jsr clrrow
	lda #5
	jsr rominfo
tr_end
	.ifdef RAMRULE
	bit ROMHAVE		; not judged: not counted as run (its result,
	bpl tr_x		; and the final's: not every test ran), and an
	lda MRUN		; earlier run of it neither, which a RAM test run
	and #$FE		; again from the menu has made stale (MRUN bit 0:
	sta MRUN		; test 1, bitn)
	jmp tendnr
tr_x
	.endif
	jmp tend

	.ifdef RAMRULE
; ramstate: the RAM as the suite's own RAM test left it in this power-on,
; from its record (test 0's, as the menu and the results show it): A = 0
; stable, 1 a fault, 2 not tested.
;   BADMASK+8 (BSS+$48): the RAM's items, one bit a bank (1-4 main, 5-8 a
;     130XE's, the loader area in bank 1's), as tomenu (the cartridge) and
;     the 32k+ image's start make it from the RAM test's entries (ramhand,
;     the boot disk's, as well). Any bit: a fault, one found before S too. Low
;     RAM ($0000-$07FF, the start's check) never gets here bad: its fault
;     halts at the boot.
;   SKIPRAM (BSS+$FE): S skipped the RAM test, or the long memory test's
;     way back came in with none (BACKMK): not tested.
; (STASH holds BADMASK 1-8 only while a failed test's code plays, and with
; KEEP BADMASK 1-7 while the RAM test runs again; test 1 runs in neither,
; and KEEP is cleared on the way to the menu.)
ramstate lda BADMASK+8
	bne rs_f
	lda SKIPRAM
	beq rs_x		; 0: stable
	lda #2
rs_x	rts
rs_f	lda #1
	rts
; ROMHAVE for each: a fault: RH_NJ, and bit 1 so BASIC's line shows
rs_have	.byte 0, RH_NJ|2, RH_NT
	.endif

; osread: the OS CRCs into OSCRC.
osread	lda MACHINE
	bne or_xl
	jsr crcnew		; 400/800: each chip on its own
	lda #$D8
	ldx #8
	jsr crcpg
	ldy #0
	jsr crcput
	jsr crcnew
	lda #$E0
	ldx #16
	jsr crcpg
	ldy #4
	jsr crcput
	jsr crcnew
	lda #$F0
	ldx #16
	jsr crcpg
	ldy #8
	jmp crcput
or_xl
				; an XL/XE: its self-test needs port B: with the
	lda PIABAD		; PIA bad not checked
	bne or_np
	jsr crcnew		; the whole 16K image
	lda #$C0
	ldx #16
	jsr crcpg
				; stay lost after the RAM came back. (The other
				; tapes' screens are all below $5000.)
; While the self-test ROM is in, the RAM at $5000-$57FF is out of reach: on
; the 32k+ tape that can be the work page (BSS) as well as the screen. So
; this stretch uses only the stack and zero page (the tapes' crcpg does
; too; the cartridge's has its table at $0400), and the code itself must
; be outside the window (checked below).
	lda PORTB		; the self-test ROM in, for $D000-$D7FF
	pha
				; port B as a live port (above): before, bits 7
	and #$81		; and 0 = 1 (the self-test out, the OS in); not
	cmp #$81		; so: nothing written
	bne or_nw
	pla
	pha
	and #$7F
	sta PORTB
				; after: bit 7 = 0 (in); not so: put back
	lda PORTB
	bmi or_pb
	lda #$50
	ldx #8
	jsr crcpg
	pla
	sta PORTB
	lda #$D8
	ldx #8
	jsr crcpg
	ldy #4			; the $C000 half: the CRC so far
	jsr crcput
	lda #$E0
	ldx #32
	jsr crcpg
	ldy #0
	jmp crcput
or_pb	pla			; (put back what it read)
	pha
	sta PORTB
or_nw	pla
or_np	lda #RH_NP		; the OS not checked (t_rom: RN_PIA, no item)
	ora ROMHAVE
	sta ROMHAVE
	rts
; or_e0: the XL/XE's $E000 half on its own, into OSCRC+8: osids reads it
; (twice) only when the whole image is unknown or unstable, as it shows
; the halves only then.
or_e0	jsr crcnew
	lda #$E0
	ldx #32
	jsr crcpg
	ldy #8
	jmp crcput


; osids: name each OSCRC. C set if any OS ROM is unknown or a replacement
; (name number from ROM_REPL: named, but never a pass; on the XL/XE: the
; whole image, unless both halves are known).
osids	lda MACHINE
	bne oi_xl
	ldx #0
	lda #<tab_d8
	ldy #>tab_d8
	jsr crcid
	sta OSID
	ldx #4
	lda #<tab_e0
	ldy #>tab_e0
	jsr crcid
	sta OSID+1
	ldx #8
	lda #<tab_f0
	ldy #>tab_f0
	jsr crcid
	sta OSID+2
	ldx #2
oi_any	lda OSID,x		; any unknown or a replacement?
	cmp #ROM_REPL
	bcs oi_unk
	dex
	bpl oi_any
	clc
	rts
oi_unk	sec
	rts
oi_xl	ldx #0
	lda #<tab_xl
	ldy #>tab_xl
	jsr crcid
	sta OSID
	lda #$FF
	sta OSID+1
	sta OSID+2
	lda OSID
	cmp #ROM_REPL
	bcc oi_x		; a known image: the halves don't matter
	cmp #RN_UNST
	bcc oi_unk		; a replacement: named, not a pass
	lda #4			; unknown or unstable: show the halves (the
				; 1200XL's chips), each named or UNSTABLE
	ora ROMHAVE
	sta ROMHAVE
	jsr or_e0		; the $E000 half, read twice here only (the
	sec			; each of osread's two reads): the second the
	ror C8ONLY		; CRC-8 alone, as t_rom reads osread's
	jsr or_e0
	lsr C8ONLY
	ldx #4
	lda #<tab_c0h
	ldy #>tab_c0h
	jsr crcid
	sta OSID+1
	ldx #8
	lda #<tab_e0h
	ldy #>tab_e0h
	jsr crcid
	sta OSID+2
	lda OSID+1
	cmp #RN_UNST		; (unknown or unstable)
	bcs oi_unk
	lda OSID+2
	cmp #RN_UNST
	bcs oi_unk
	clc
oi_x	rts

; mixed: item 5 if two known OS chips are from different revisions (the
; 400/800's $E000 and $F000 chips, or an XL/XE image made of two known
; halves: two chips on a 1200XL, a damaged or patched image otherwise).
mixed	ldx OSID+1
	cpx #ROM_REPL		; (unknown or a replacement: item 3 has it)
	bcs mx_x
	ldy OSID+2
	cpy #ROM_REPL
	bcs mx_x
	cpx OSID+2
	beq mx_x
	lda #16
	ora BADMASK+1
	sta BADMASK+1
mx_x	rts

; bs_np, gm_np: BASIC's or the game's switch of port B failed (above): its
; line says NOT CHECKED (its name number RN_PIA, its ROMHAVE bit:
; romline), no item, the result at best "not every test ran" (RH_NP). C
; clear (no second read), Y 0 (gameread: no NONE line).
bs_np	ldx #BASID-OSID
	lda #2
	.ifdef ROMGAME
	bne pt_np
gm_np	ldx #GAMEID-OSID
	lda #8
	.endif
pt_np	ora #RH_NP
	ora ROMHAVE
	sta ROMHAVE
	lda #RN_PIA
	sta OSID,x
	ldy #0
	clc
	rts

; selfchk: this program's own copy in RAM, by CRC32. The build puts the CRC
; of the image from CRCAT (SELFAT here) up to the last 4 bytes in those 4
; bytes (CRCFIX, mkcas.py), so the CRC of all of it ends at the CRC32
; residue, the same for every program. C set: it doesn't.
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
	clc
	rts
sk_bad	sec
	rts
sk_res	.byte $E3, $20, $BB, $DE	; (before CRC32's final inversion)

; basread: BASIC into BASICCRC. C clear: none to see. A cartridge, found as
; the OS finds one: on a 400/800 no RAM at $A000 and $BFFC zero (slotrom:
; eight reads with ANTIC off); on an XL/XE TRIG3 (the slot's RD5). Or else
; the XL/XE's built-in BASIC (none on a 1200XL).
basread	lda MACHINE
	bne br_xl
	lda RAMTOP		; 400/800
	cmp #$A1
	bcs br_no
	jsr slotrom
	lda SCRON		; ANTIC back on if the screen was ($22), else off
	sta DMACTL		; (keeps C)
	bcc br_no
br_cart	jsr br_crc
	sec
	rts
br_xl	lda $D013		; TRIG3: 1 = a cartridge in the slot
	lsr
	bcs br_cart
	lda PIABAD
	bne br_np
	lda PORTB
	sta PBSAVE
				; port B as a live port (above): before, BASIC
	and #2			; out (bit 1 = 1, boot.asm's lr_pass); not so:
	beq bs_np		; nothing written, not checked
	lda PBSAVE
	ora #2			; BASIC out: RAM at $A000
	sta PORTB
	ldx #15			; the 1200XL has no BASIC: RAM is there either
br_sv	lda $A000,x		; way, so $A000 reads the same with it in
	sta CRCSV,x
	dex
	bpl br_sv
	lda PBSAVE
	and #$FD
	sta PORTB
				; after: bit 1 = 0 (BASIC in); not so: put back,
	lda PORTB		; not checked
	and #2
	bne br_pb
	ldx #15
br_cmp	lda $A000,x
	cmp CRCSV,x
	bne br_rom
	dex
	bpl br_cmp
	clc			; the same both ways: RAM (a 1200XL)
	bcc br_out
br_rom	jsr br_crc
	sec
br_out	lda PBSAVE		; (keeps C)
	sta PORTB
	rts
br_pb	lda PBSAVE
	sta PORTB
br_np	jmp bs_np
br_no	clc
	rts
br_crc	jsr crcnew
	lda #$A0
	ldx #32
	jsr crcpg
	ldy #BASICCRC-OSCRC	; (crcput: the CRC-8 too)
	jmp crcput
	icl '../common/slotrom.asm'
	.ifdef ROMGAME
; gameread: the XEGS's game into GAMECRC. C clear: none, Y = 0 if it wasn't
; looked for (a 400/800; a cartridge in the slot, TRIG3: it covers the
; game; no RAM at $A000-$BFFF, GAMEK), Y = 1 if no ROM comes in at $A000
; with PORTB bit 6 = 0. The 8K's last 16 bytes ($BFF0-$BFFF, GAMETAIL) with
; BASIC and the game out (the RAM), then with the game in, as slotrom
; reads: eight looks, each at another point of its scan line, ANTIC's DMA
; off. A game ROM only if every look differs from the RAM; one look the
; same is no game. (The last 16, a cartridge's tail: Missile Command's
; first 2K is all $00, as RAM nothing has written to can be.)
gr_no	clc			; (here: within reach of the branches below)
	rts
gameread	ldy #0
	lda MACHINE
	beq gr_no
	lda $D013		; TRIG3: 1 = a cartridge in the slot
	lsr
	bcs gr_no
	lda RAMK
	cmp #GAMEK
	bcc gr_no
	lda PIABAD
	bne gr_nc
	lda #0
	sta DMACTL
	lda PORTB
	sta PBSAVE
				; port B as a live port (above): before, BASIC
	and #$42		; and the game out (bits 1 and 6 = 1); not so:
	cmp #$42		; nothing written, not checked
	bne gr_nc
	lda PBSAVE
	ora #$42		; BASIC out, the game out
	sta PORTB
	ldx #15
gr_sv	lda GAMETAIL,x
	sta CRCSV,x
	dex
	bpl gr_sv
	lda PORTB
	and #$BF		; the game in
	sta PORTB
				; after: bit 6 = 0; not so: put back, not
	lda PORTB		; checked
	and #$40
	bne gr_pb
	ldy #8
gr_rd	sta WSYNC
	tya
	tax
gr_dl	dex
	bne gr_dl
	ldx #15
gr_cmp	lda GAMETAIL,x
	cmp CRCSV,x
	bne gr_df
	dex
	bpl gr_cmp
	clc			; a look the same as the RAM: no game
	bcc gr_out
gr_df	dey
	bne gr_rd
gr_rom	lda SCRON		; a ROM: the screen back on while it is read
	sta DMACTL
	jsr crcnew
	lda #$A0
	ldx #32
	jsr crcpg
	ldy #GAMECRC-OSCRC	; (crcput: the CRC-8 too)
	jsr crcput
	sec
gr_out	lda PBSAVE		; (keeps C)
	sta PORTB
	lda SCRON		; ANTIC back on if the screen was ($22), else off
	sta DMACTL
	ldy #1
	rts
gr_pb	lda PBSAVE
	sta PORTB
gr_nc	lda SCRON		; (ANTIC as it was)
	sta DMACTL
	jmp gm_np
	.endif

; basname: name BASICCRC into BASID (A too).
basname	ldx #BASICCRC-OSCRC	; crcid's X counts from OSCRC
	lda #<tab_bas
	ldy #>tab_bas
	jsr crcid
	sta BASID
	rts

; crcnew: start a CRC32 (all ones), and the CRC-8 (C8RIDE: from $FF too).
crcnew	lda #$FF
	sta CRC
	sta CRC+1
	sta CRC+2
	sta CRC+3
	sta CRC8
	rts

; crcput: the CRC so far (inverted, as CRC32 ends) into OSCRC+Y. The CRC
; itself carries on. C8RIDE: the CRC-8 so far too, into CRC1+Y (slot Y/4's
; first read) with its complement at CRC1+Y+1, where the second read (the
; CRC-8 alone, C8ONLY) puts its own and nothing else: the two differ until
; it does, so a cartridge or a game gone by then is UNSTABLE (crcid).
crcput
	lda CRC8
	bit C8ONLY
	bpl cu_1
	sta CRC1+1,y		; the second read's
	rts
cu_1	sta CRC1,y		; the first read's
	eor #$FF
	sta CRC1+1,y
	ldx #0
cu_lp	lda CRC,x
	eor #$FF
	sta OSCRC,y
	iny
	inx
	cpx #4
	bne cu_lp
	rts


; crcpg: add X pages from page A to the CRC. Reflected CRC32, polynomial
; $EDB88320, a bit at a time (no room for a 1K table in 8K): about 280
; cycles a byte, so 2.5 s for an XL/XE OS.
; C8RIDE: each byte, read once, goes to a CRC-8 as well (CRC8: polynomial
; $07, the high bit first), a byte at a time with no table. With t the
; CRC-8 EOR the byte, the new CRC-8 is t times x^8, mod x^8+x^2+x+1: t EOR
; t<<1 EOR t<<2 in 8 bits, and for the two bits shifted past bit 7, t's
; bit 7 EOR $09 and its bit 6 EOR $07 (x^8 = $07, x^9 = $0E). About 30
; cycles. The second read (C8ONLY) stops there: the CRC-8 alone, about 50
; cycles a byte in all.
crcpg	sta PTR+1
	stx PGLEFT
	lda #0
	sta PTR
	tay
cp_lp	lda (PTR),y
	tax			; (the byte, for the CRC32 below)
	eor CRC8		; t
	sta CRC8
	asl
	eor CRC8		; t EOR t<<1
	asl
	eor CRC8		; t EOR t<<1 EOR t<<2
	bit CRC8		; N: t's bit 7, V: its bit 6
	bpl c8_7
	eor #$09
c8_7	bvc c8_6
	eor #$07
c8_6	sta CRC8
	bit C8ONLY
	bmi cb_x		; the second read: the CRC-8 alone
	txa
	eor CRC
	sta CRC
	ldx #8
cb_lp	lsr CRC+3		; CRC >> 1; the bit shifted out picks the XOR
	ror CRC+2
	ror CRC+1
	ror CRC
	bcc cb_n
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
cb_n	dex
	bne cb_lp
cb_x	iny
	bne cp_lp
	inc PTR+1
	dec PGLEFT
	bne cp_lp
	rts
crcend


; crcid: look up the CRC at OSCRC+X in the table at A/Y: a count, then
; entries of the CRC32 (low byte first) and a name number. A = the name
; number, $FF if none matches; RN_UNST if the first read (at CRC1+X)
; differs, whatever either matches (C8RIDE: the two reads' CRC-8s, at
; CRC1+X and CRC1+X+1).
crcid	sta PTR
	sty PTR+1
	stx MTMP
	lda CRC1,x		; the two reads' CRC-8s
	cmp CRC1+1,x
	bne ci_un
	ldy #0
	lda (PTR),y
	sta RTAB
	iny
ci_ent	sty CIENT		; compare the 4 bytes
	ldx MTMP
ci_by	lda (PTR),y
	cmp OSCRC,x
	bne ci_no
	iny
	inx
	tya
	sec
	sbc CIENT
	cmp #4
	bne ci_by
	lda (PTR),y		; a match: the name number follows
	rts
ci_no	lda CIENT
	clc
	adc #5
	tay
	dec RTAB
	bne ci_ent
	lda #$FF
	rts
ci_un	lda #RN_UNST
	rts
	.endif

; rominfo: the ROM lines from row A: each OS chip (or the XL/XE image, and
; its halves if it is unknown), BASIC or the cartridge, the XEGS's game
; (ROMGAME), the font.
rominfo	sta CNT
	lda MACHINE
	bne ri_xl
	ldx #0			; 400/800: three chips
	lda #<s_rd8
	ldy #>s_rd8
	jsr romline
	ldx #1
	lda #<s_re0
	ldy #>s_re0
	jsr romline
	ldx #2
	lda #<s_rf0
	ldy #>s_rf0
	jsr romline
	jmp ri_bas
ri_xl	ldx #0
	lda #<s_rxl
	ldy #>s_rxl
	jsr romline
	lda ROMHAVE
	and #4
	beq ri_bas
	ldx #1
	lda #<s_rc0
	ldy #>s_rc0
	jsr romline
	ldx #2
	lda #<s_re0
	ldy #>s_re0
	jsr romline
ri_bas	lda #<s_rself		; this program's own copy
	ldy #>s_rself
	jsr ri_lbl
	.ifdef RAMRULE
	bit ROMHAVE		; not judged (a RAM fault): not checked either
	bpl ri_jd
	lda #<s_nj
	ldy #>s_nj
	bne ri_put
ri_jd
	.endif
	lda BADMASK+1
	and #32
	beq ri_sk
	lda #<s_skbad
	ldy #>s_skbad
	bne ri_put
ri_sk
	lda #<s_skok
	ldy #>s_skok
ri_put	jsr puts
ri_dn	inc CNT
	lda ROMHAVE
	and #2
	bne ri_have
	lda #<s_rbas		; none: no cartridge, none built in (on the
	ldy #>s_rbas		; diag cartridge, a 400/800: it has the slot)
	jsr ri_lbl
	lda #<s_none
	ldy #>s_none
	jsr puts
ri_nx	inc CNT
	jmp ri_ch
ri_have	ldx #3			; BASICCRC is OSCRC+12 and BASID is OSID+3: slot 3
	lda #<s_rbas
	ldy #>s_rbas
	jsr romline
ri_ch
	.ifdef ROMGAME
	lda ROMHAVE		; the XEGS's game: read, or (under its OS) none
	and #8
	beq ri_gn
	ldx #4			; GAMECRC is OSCRC+16 and GAMEID is OSID+4: slot 4
	lda #<s_rgame
	ldy #>s_rgame
	jsr romline
	jmp ri_gx
ri_gn	lda ROMHAVE
	and #16
	beq ri_gx
	lda #<s_rgame
	ldy #>s_rgame
	jsr ri_lbl
	lda #<s_none
	ldy #>s_none
	jsr puts
	inc CNT
ri_gx
	.endif
	.ifdef RAMRULE
	lda #20			; row 20: the RAM, where it isn't stable (below
	ldx #0			; every ROM line, here and on the results page,
	jsr at			; where they end by row 19)
	bit ROMHAVE
	bmi ri_dt
	bvc ri_x
	lda #<s_rnt		; RH_NT
	ldy #>s_rnt
	jmp puts
ri_dt	lda #<s_dtnr		; RH_NJ
	ldy #>s_dtnr
	jmp puts
ri_x	rts
	.else
	rts
	.endif

; ri_lbl: label A/Y at column 0 of row CNT, then the cursor at column 11.
ri_lbl	pha
	tya
	pha
	lda CNT
	ldx #0
	jsr at
	pla
	tay
	pla
	jsr puts
	lda CNT
	ldx #11
	jmp at

; romline: row CNT (then CNT+1): label A/Y, then the name of slot X (0-2:
; the OS, 3: BASIC, 4: the game) and its CRC32 (C32TWICE: the second
; read's; C8RIDE: the first's, the read with a CRC32): UNKNOWN ($FF) or
; UNSTABLE (RN_UNST) in its place, inverse. Not judged (RH_NJ): NOT
; JUDGED: RAM FAULT, no name, no CRC.
romline	stx MTMP
	jsr ri_lbl
	.ifdef RAMRULE
	bit ROMHAVE
	bmi rl_nj
	.endif
	ldx MTMP
	lda OSID,x
	cmp #RN_PIA		; not checked, the PIA: no name, no CRC
	beq rl_np
	cmp #RN_UNST
	bcc rl_k
	beq rl_us
	lda #<s_unk		; unknown: a fault (inverse)
	ldy #>s_unk
	bne rl_p
rl_us	lda #<s_uns		; the two reads differ: a fault (inverse)
	ldy #>s_uns
	bne rl_p
rl_k	cmp #ROM_REPL		; an OS or BASIC rev (below the replacements and
				; the game): "REV " first
	bcs rl_nr
	pha
	lda #<s_rev
	ldy #>s_rev
	jsr puts
	pla
rl_nr	asl
	tax
	lda romnames,x
	ldy romnames+1,x
rl_p	jsr puts
	lda CNT
	ldx #29
	jsr at
	lda #4			; '$', then the CRC high byte first
	jsr putc
	lda MTMP
	asl
	asl
	clc
	adc #3
	tax
rl_hx	lda OSCRC,x
	jsr puthex
	dex
	txa
	and #3
	cmp #3
	bne rl_hx
	inc CNT
	rts
rl_np	lda #<s_npia
	ldy #>s_npia
	.ifdef RAMRULE
	bne rl_pt
	.else
	jsr puts
	inc CNT
	rts
	.endif
	.ifdef RAMRULE
rl_nj	lda #<s_nj
	ldy #>s_nj
rl_pt	jsr puts
	inc CNT
	rts
	.endif

	icl '../common/romtab.asm'
	.ifdef DISK
s_rself	dta d'DIAG DISK',$FF
	.else
s_rself	dta d'DIAG TAPE',$FF
	.endif
s_skok	dta d'SELF-CHECK OK',$FF
s_skbad	dta d'SELF-CHECK FAILED'*,$FF
s_rev	dta d'REV ',$FF
s_unk	dta d'UNKNOWN'*,$FF
s_uns	dta d'UNSTABLE'*,$FF
s_none	dta d'NONE',$FF
s_npia	dta d'NOT CHECKED',$FF
s_rd8	dta d'OS $D800',$FF
s_re0	dta d'OS $E000',$FF
s_rf0	dta d'OS $F000',$FF
s_rc0	dta d'OS $C000',$FF
s_rxl	dta d'OS XL/XE',$FF
s_rbas	dta d'BASIC',$FF
	.ifdef ROMGAME
s_rgame	dta d'GAME',$FF
	.endif
	.ifdef RAMRULE
s_rnt	dta d'RAM NOT TESTED',$FF
s_nj	dta d'NOT JUDGED: RAM FAULT',$FF	; (common.asm's tline too)
s_dtnr	dta d'THE DEAD TEST JUDGES THE ROM WITH NO RAM',$FF
	.endif
