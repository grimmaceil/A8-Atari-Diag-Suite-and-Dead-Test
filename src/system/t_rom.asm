; Test 1: ROMs, identified by CRC32 against published tables (the scope doc,
; section 10a: atari800 sysrom.c and MAME, which agree). Not against any one
; machine's ROMs: a repaired board can carry chips of mixed revisions, so on
; the 400/800 each OS chip is named on its own.
;   item 1: the OS reads differently twice (flaky ROM, socket, data bus)
;   item 2: BASIC matches no revision (A, B, C): failing, reading
;           differently, or a cartridge that isn't BASIC
;   item 3: an OS ROM matches no known revision (patched, replacement,
;           failing or mis-socketed)
;   item 4: the character set read differently twice (dprereq's sums)
;   item 5: OS chips from different revisions
;   item 6: this program's own copy fails its CRC32 (selfchk): the tape or
;           boot disk's piece as it sits in RAM, or the cartridge's code banks
;   item 7: an XE Game System's built-in game matches no known one (ROMGAME)
; Every ROM is read twice (Mike, 2026-11-27: "in crc32 it should also check
; stability crc8 is sufficient but if it's faster do the crc32 twice"): the
; OS chips, BASIC, the XEGS's game. Two reads that differ name the chip
; RN_UNST: its line says UNSTABLE (inverse) in place of a name, even if one
; of the reads is a listed chip's, and its item is the one an unknown chip
; gets (the OS 1, BASIC 2, the game 7). The same twice and listed: its
; name; the same twice and not listed: UNKNOWN, as before. A cartridge
; (BASIC's slot) or a game found by the first read and not by the second
; is UNSTABLE too. Two ways, by build (build.py prints each image's):
;   C32TWICE, the cartridge: the CRC32 twice, the first read's kept (CRC1)
;     and the second named. Its table reader takes 52 cycles a byte, so a
;     second CRC32 is quicker than two CRC-8 passes would be.
;   C8RIDE, the tapes and disks with room (build.py's flag): their CRC32
;     is bit by bit (crcpg, about 280 cycles a byte), so a CRC-8 rides it:
;     the first read gives the CRC32 and, from the same bytes, a CRC-8; the
;     second read is the CRC-8 alone (about 50 cycles a byte); crcid
;     compares the two CRC-8s (CRC1+4n and CRC1+4n+1). The CRC32 named and
;     shown is the first read's. (A CRC-8 misses no change of one bit, nor
;     of any odd number of bits; Mike: "crc8 is sufficient".)
; PASSES (build.py's flag, where it fits: the cartridge, the 16k system
; tape, the 32k+ tape; the flow-first plan's Task 16, ruling R7; Mike:
; "harden the redundant crc8 test ... in the diag later. for roms only maybe
; more passes"): the OS chips are read STABN (16) times, not twice, pass k
; after a counted wait of k x 2.3 ms (hw.asm's STWAIT), each later read the
; second read's way and against the first; the first that differs ends
; them, left for crcid (UNSTABLE). A real chip's marginal bit can hold a
; value for seconds, and the reads spread over seconds catch it. BASIC and
; the game stay twice. The images with no room (the 8K ROM tape and its
; disk, the boot disk's ROM piece) read the OS twice (twice_report).
;
; The cartridge's count of its banks (selfchk, about 20 s) can be skipped
; (Mike: "the cart check takes a lot of time so it should have a skip"):
; S, SELECT or a stick's left (the three-ways plan: the skip's three
; ways), looked at between banks, each on its own once it was seen up
; since the count began (rulings R28, R29: held from before, or stuck, one
; never skips, and it keeps no other from skipping; a stick's left is a new
; press, so a held one reads up). Row 6 says
; S/SELECT/left SKIPS THIS CHECK; the self-check's line says SKIPPED AT BANK n
; (SKAT), and the result is "not every test ran" (tresult, final: partial),
; unless something failed.
;
; Only on stable RAM (Mike, 2026-11-27: "rom should be tested for
; pass/unknown/unstable all without ram, crc32 only if ram is stable"). The
; CRC32 is worked out in RAM (its sum, its pointers, the stack; on the
; cartridge its table at $0400), so a verdict made in RAM that failed its
; test is no verdict. The RAM as the suite's own RAM test left it in this
; power-on (ramstate; the dead test's result is not carried over):
;   stable: as above.
;   a fault (any, the user went on past it): no ROM read at all, and no
;     self-check (the cartridge's count of its banks, a tape's copy of
;     itself). Every ROM line says NOT
;     JUDGED: RAM FAULT, row 20 THE DEAD TEST JUDGES THE ROM WITH NO RAM
;     (the cartridge's dead test reads the ROMs with no RAM), no item is
;     set, and the test isn't counted as run, an earlier run of it neither
;     (tend's tendnr, MRUN's bit cleared): its result is "not every test
;     ran" (partial: yellow, the notice), and so is the final's,
;     unless something failed (the RAM's fault did: red).
;   not tested (S skipped it, or the long memory test's way back): the
;     CRC32 runs and judges, row 20 says RAM NOT TESTED, and the result is
;     at best "not every test ran".
; RAMRULE: all of this, where the RAM test runs in the same load as test 1
; (RAM8): the cartridge, the 32k+ tape and the boot disk. The boot disk's
; ROM piece must fit an 8K machine ($0900-$1BFF): the results page and the
; final are in a piece of their own there (system/main.asm's RESPC), which
; has this file's ROM lines (rominfo and what it needs) but not its
; readers (WANT_ROM). The separate-load builds (diag-8k-02-rom, its disk
; in the disk set, diag-16k-02-system) ignore the rule (ruling R23, Mike:
; "Power cycle is likely so ram pass state in ram won't work, just
; ignore"): the RAM test ran in another load, likely another power-on, so
; test 1 there reads every ROM as before.
;
; PIACHK (D3's FX9, plan call P13: build.py gives it where it fits, and
; prints which): port B as a live port. Each switch of PORTB (the
; self-test ROM in, BASIC in, the XEGS's game in) first reads the bits it
; changes at their known values (PORTB AND #$81 = $81 before the
; self-test's; bit 1 = 1, BASIC out, before BASIC's; bits 1 and 6 = 1
; before the game's), then the changed bit at its new value. Never a
; compare with the value just written: with the PIA's A1 at 1 a PORTB read
; is PBCTL ($3C), and a write lands there and reads back. A switch that
; fails either way (A1 at 1: the before-read; A0 at 0, port A's inputs:
; the after-read) leaves the part behind it not checked (RN_PIA: its line
; NOT CHECKED (PIA), no name, no CRC), never an item, and the result at
; best "not every test ran" (RH_NP: tresult, final). With the PIA bad at
; the boot (boot.asm's piachk: PIABAD; the machine line then names none)
; the OS is not read at all: its lines NOT CHECKED (PIA).
;
; The CRC32 is the reflected one, polynomial $EDB88320. A tape or a disk
; takes it a bit at a time (crcpg: no room for a 1K table in 8K). The
; cartridge (ROM) has 89 banks to check on the 8 Mbit, so it takes it a byte
; at a time from a table it makes in low RAM first (crctab, CRCT0-CRCT3):
; the same CRC32s, about seven times as fast.
;
; The 400/800 OS is three chips: $D800-$DFFF, $E000-$EFFF, $F000-$FFFF. The
; XL/XE OS is one 16K image, $C000-$CFFF, then $D000-$D7FF (the self-test,
; which the CPU sees at $5000-$57FF with PORTB bit 7 = 0), then $D800-$FFFF;
; the 1200XL's two 8K chips are its halves. BASIC, $A000-$BFFF: a
; cartridge there (a BASIC cartridge: the OS boots a tape or a disk with it
; in, and never starts it), or else the XL/XE's built-in ROM (PORTB bit 1
; = 0). On the diag cartridge a 400/800 has none: it has the slot.
;
; The XE Game System has one 32K chip: Missile Command, BASIC rev C and the
; OS (rev 4), in that order. Its game comes in at $A000-$BFFF with PORTB bit
; 6 = 0, below BASIC (bit 1 = 0 hides it) and below a cartridge (the Altirra
; Hardware Reference Manual, 2.6; MAME's xegs_state::portb_cb). ROMGAME:
; test 1 reads it too (gameread), after BASIC, on any XL/XE where a ROM
; answers there with bit 6 = 0 and BASIC out: its line, GAME, and item 7
; if it matches no known one. No such ROM: no line, but under the XEGS's own
; OS (rev 4), where the line says NONE (a rev 4 chip in another XL/XE; not
; a fault). It looks only where it can tell (GAMEK): an XEGS has 64K, so
; with no RAM at $A000-$BFFF (a 16K 600XL: an empty bus there, which need
; not read the same twice) there is no game and no line, and none with a
; cartridge in the slot, which covers it (a tape; the diag cartridge
; switches itself off). The cartridge has it, and the tapes with the room: the 16k
; system tape and the 32k+ tape. The 8K ROM tape and the boot disk's ROM
; piece (NOXLREPL: the builds with no room) leave it out.
	.ifndef NOXLREPL
ROMGAME	= 1
	.endif
	.ifdef RAM8		; the RAM test in this load (common.asm's tresult
RAMRULE	= 1			; and tline too): above
	.endif
	.ifdef RAMRULE		; common.asm's tresult: test 1's own result can
T1PART	= 1			; be "not every test ran" (RH_NJ, RH_NT, RH_SK;
	.elseif .def PIACHK	; RH_NP)
T1PART	= 1
	.endif
RH_NJ	= $80			; ROMHAVE bit 7: not judged, a RAM fault (RAMRULE)
RH_NT	= $40			; bit 6: the RAM not tested
RH_SK	= $01			; bit 0: the cartridge's count skipped (ROM: SKAT)
RH_NP	= $20			; bit 5: a part not checked, the PIA (PIACHK: a
				; port B switch failed, or PIABAD)
RN_UNST	= $FE			; a name number: the two reads differ (UNSTABLE;
				; $FF: unknown). Above every name (romtab.asm)
RN_PIA	= $FD			; a name number: not checked, port B didn't
				; switch (PIACHK): NOT CHECKED (PIA). Above every
				; name too
	.ifdef C8RIDE		; (build.py's flag: a tape or a disk with room;
CRC8	= TSCR+$2A		; its twice_report reads this label) the CRC-8
				; (zero page, as CRC: the 32k+ tape's self-test
				; window, osread)
C8ONLY	= TSCR+$2B		; bit 7: the read under way is the second, the
				; CRC-8 alone (crcpg, crcput); t_rom sets it
				; (sec, ror) and clears it (lsr) around each
	.else
C32TWICE = 1			; (build.py: test 1's second read is the CRC32's)
	.endif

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
BWAT	= $0100			; the cartridge: its BASIC and bank readers, in
BWHAVE	= $8B			; low RAM; nonzero: BASIC was there / a bank failed
				; (the bottom of the stack page, which is the
				; program's own once low RAM has passed: the
				; stack starts at $01FF and, with interrupts
				; off, is at most 7 bytes deep while a reader
				; runs and 8 in the counter (deadtest.py's
				; self-xl checks it); the readers end below BWTOP)
BWTOP	= $01C0
	.ifdef ROM
; The cartridge's CRC32 table: entry n's four bytes, low byte first, at
; CRCT0+n, CRCT1+n, CRCT2+n, CRCT3+n. $0400-$07FF: low RAM, which the boot
; tested before anything ran, and the 1K test 7 has its players and its
; display list in (t_gtia.asm, t_gtia2.asm); nothing keeps anything there
; from one test to the next (undercart, ldmem and the hello's player copy
; themselves to $0600 each time they run), and it is nothing the cartridge
; uses of the OS's ($0400-$047F is the tail of its cassette buffer; its
; variables are pages 0, 2 and 3). CRCT0 is the one at $0700, so
; $07FE/$07FF never read $5A, $A5 (tape1/main.asm: back from the long test).
CRCT3	= $0400
CRCT2	= $0500
CRCT1	= $0600
CRCT0	= $0700
SKN	= TSCR+$13		; selfchk: banks checked so far (the counter)
SKUP	= TSCR+$10		; selfchk: the keys seen up since the count began
				; (sk_keys' bits): each one, down, skips from then on
SKDN	= TSCR+$28		; ss_sk: the keys that skipped (the wait is theirs)
SKT	= TSCR+$29		; sk_keys: the bits as they come in
	.endif
CRCSV	= TSCR+$00		; 16: basread's and gameread's looks at RAM
CRC1	= TSCR+$14		; 20: each slot's first read (slot n at CRC1+4n, as
				; at OSCRC+4n): crcid's other read
PGLEFT	= $8A			; crcpg: pages to go (zero page: see osread)
	.ifdef PASSES
STK	= TSCR+$2C		; the pass under way, k (t_rom; build.py's
	.endif			; twice_report reads this label)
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
	.ifdef ROM
	jsr crctab		; the CRC32 table, for every read below
	.endif
	.ifdef PIACHK		; the PIA bad at the boot (boot.asm's piachk:
	lda PIABAD		; PIABAD): the OS not read, its lines NOT
	beq tr_rd		; CHECKED (PIA), no item
	lda #RH_NP
	ora ROMHAVE
	sta ROMHAVE
	bne tr_np		; (always)
	.endif
tr_rd	CRUMB OS		; the reads' crumb (defs.asm's CRUMB: the result
				; takes the border back)
	.ifdef C8RIDE		; the OS: the CRC32 and a CRC-8 beside it, then
	lsr C8ONLY		; the CRC-8 alone (crcid: RN_UNST where the two
	jsr osread		; CRC-8s differ)
	sec
	ror C8ONLY
	.else
	jsr osread		; the OS: the first read kept (CRC1), the last
	ldx #11			; named (crcid: RN_UNST where the two differ)
tr_sv	lda OSCRC,x
	sta CRC1,x
	dex
	bpl tr_sv
	.endif
	.ifdef PASSES		; (build.py's flag, where it fits) STABN reads in
	ldy #1			; all (the flow-first plan's Task 16, ruling R7):
tr_pl	sty STK			; pass k (1 to STABN-1) after STWAIT's k x 2.3 ms,
	STWAIT			; each against the first read; the first that
	jsr osread		; differs ends them (crcid: RN_UNST)
	.ifdef C8RIDE		; each slot osread fills: the first read's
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
	.else
	ldx #11			; the three CRC32s (an XL/XE's slot 8, the $E000
tr_pc	lda OSCRC,x		; half, osids' own: the same in both)
	cmp CRC1,x
	bne tr_px
	dex
	bpl tr_pc
	.endif
	ldy STK
	iny
	cpy #STABN
	bne tr_pl
tr_px
	.else
	jsr osread		; (no room: the second read alone)
	.endif
	.ifdef C8RIDE
	lsr C8ONLY		; (the CRC32 again: selfchk's, BASIC's first)
	.endif
	.ifdef PIACHK		; the self-test's switch failed (osread: RH_NP):
	lda ROMHAVE		; the OS not checked either
	and #RH_NP
	bne tr_np
	.endif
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
	.ifdef PIACHK
	bne tr_osok		; (always)
tr_np	lda #RN_PIA		; not checked (PIA): each OS line says so
	sta OSID
	sta OSID+1
	sta OSID+2
	.endif
tr_osok	jsr mixed
	jsr selfchk		; this program's own copy
	bcc tr_bas
	lda #32			; item 6
	ora BADMASK+1
	sta BADMASK+1
tr_bas
	jsr basread		; BASIC: a cartridge, or built in; twice
	bcc tr_game
	.ifdef C8RIDE
	sec			; the CRC-8 alone (gone the second time: the
	ror C8ONLY		; first read's crcput left its complement there,
	jsr basread		; so the two differ: unstable)
	lsr C8ONLY
	.else
	ldx #3
tb_sv	lda BASICCRC,x
	sta CRC1+BASICCRC-OSCRC,x
	dex
	bpl tb_sv
	jsr basread
	bcs tb_2
	dec CRC1+BASICCRC-OSCRC	; gone the second time: unstable
	.endif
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
	.ifdef C8RIDE
	sec			; the CRC-8 alone (gone: as BASIC's)
	ror C8ONLY
	jsr gameread
	lsr C8ONLY
	.else
	ldx #3
tg_sv	lda GAMECRC,x
	sta CRC1+GAMECRC-OSCRC,x
	dex
	bpl tg_sv
	jsr gameread
	bcs tg_2
	dec CRC1+GAMECRC-OSCRC	; gone the second time: unstable
	.endif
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
	.ifdef ROM
	lda #6			; (selfchk's S/SELECT/left SKIPS THIS CHECK)
	jsr clrrow
	.endif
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
or_xl	jsr crcnew		; XL/XE: the whole 16K image
	lda #$C0
	ldx #16
	jsr crcpg
	.ifdef CHAIN		; the 32k+ tape: ANTIC off first. The self-test
	lda #0			; covers $5000-$57FF, where this tape keeps its
	sta DMACTL		; screen and display list: ANTIC would run the
	.endif			; ROM as a display list, follow its jumps, and
				; stay lost after the RAM came back. (The other
				; tapes' screens are all below $5000.)
; While the self-test ROM is in, the RAM at $5000-$57FF is out of reach: on
; the 32k+ tape that can be the work page (BSS) as well as the screen. So
; this stretch uses only the stack and zero page (the tapes' crcpg does
; too; the cartridge's has its table at $0400), and the code itself must
; be outside the window (checked below).
	lda PORTB		; the self-test ROM in, for $D000-$D7FF
	pha
	.ifdef PIACHK		; port B as a live port (above): before, bits 7
	and #$81		; and 0 = 1 (the self-test out, the OS in); not
	cmp #$81		; so: nothing written
	bne or_nw
	pla
	pha
	.endif
	and #$7F
	sta PORTB
	.ifdef PIACHK		; after: bit 7 = 0 (in); not so: put back
	lda PORTB
	bmi or_pb
	.endif
	lda #$50
	ldx #8
	jsr crcpg
	pla
	sta PORTB
	.ifdef CHAIN
	jsr scr_re
	.endif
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
	.ifdef PIACHK
or_pb	pla			; (put back what it read)
	pha
	sta PORTB
or_nw	pla
	lda #RH_NP		; the OS not checked (t_rom: RN_PIA, no item)
	ora ROMHAVE
	sta ROMHAVE
	.ifdef CHAIN
	jmp scr_re
	.else
	rts
	.endif
	.endif
; or_e0: the XL/XE's $E000 half on its own, into OSCRC+8: osids reads it
; (twice) only when the whole image is unknown or unstable, as it shows
; the halves only then.
or_e0	jsr crcnew
	lda #$E0
	ldx #32
	jsr crcpg
	ldy #8
	jmp crcput

	.ifdef CHAIN
; scr_re: ANTIC back on our display list (its address written again, since
; ANTIC's own pointer may be anywhere), if the text screen is in use.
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
	.endif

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
	.ifdef C8RIDE		; $C000 half is the whole's CRC so far, in
	sec			; each of osread's two reads): the second the
	ror C8ONLY		; CRC-8 alone, as t_rom reads osread's
	jsr or_e0
	lsr C8ONLY
	.else
	ldx #3			; the first read kept, as t_rom keeps
oi_sv	lda OSCRC+8,x		; osread's
	sta CRC1+8,x
	dex
	bpl oi_sv
	jsr or_e0
	.endif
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

	.ifdef PIACHK
; bs_np, gm_np: BASIC's or the game's switch of port B failed (above): its
; line says NOT CHECKED (PIA) (its name number RN_PIA, its ROMHAVE bit:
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
	.endif

	.ifdef ROM
; basread, on the cartridge: the XL/XE's built-in BASIC into BASICCRC. C
; clear: none (a 400/800, where this cartridge has the slot, or a 1200XL).
; The cartridge covers BASIC, so a routine in low RAM (bw_src with crcpg
; behind it, copied to BWAT) switches the cartridge off, BASIC in, takes
; the CRC and switches this bank back in. Interrupts are off, so the OS
; never sees the cartridge go.
basread	lda MACHINE
	bne bx_xl
	clc
	rts
bx_xl	jsr bwcopy
	jsr crcnew
	jsr BWAT
	lda BWHAVE
	.ifdef PIACHK		; $FF: port B didn't switch BASIC in (bw_src):
	bmi bs_np		; not checked
	.endif
	cmp #1			; C set: BASIC
	bcc bx_x
	ldx #3
bx_put	lda CRC,x
	eor #$FF
	sta BASICCRC,x
	dex
	bpl bx_put
bx_x	rts

; bwcopy: the low-RAM readers (bw_src, bk_src, crcpg) to BWAT.
bwcopy	ldx #0
bc_lp	lda bw_src,x
	sta BWAT,x
	inx
	cpx #crcend-bw_src
	bne bc_lp
	rts

; gameread, on the cartridge: the XEGS's game into GAMECRC. C clear: none,
; Y = 0 if it wasn't looked for (a 400/800; an XL/XE with no RAM at
; $A000-$BFFF, GAMEK), Y = 1 if no ROM comes in there with PORTB bit 6 = 0.
; As basread: its reader in low RAM (xg_src, with crcpg behind it)
; switches the cartridge off, the game in, takes the CRC and switches this
; bank back in. ANTIC's DMA is off meanwhile, as for slotrom.
gameread	ldy #0
	lda MACHINE
	beq gr_no
	lda RAMK
	cmp #GAMEK
	bcc gr_x		; (C clear)
	jsr xgcopy
	jsr crcnew
	lda #0
	sta DMACTL
	jsr BWAT
	lda SCRON		; ANTIC back on if the screen was ($22), else off
	sta DMACTL
	ldy #1
	lda BWHAVE
	.ifdef PIACHK		; $FF: port B didn't switch the game in (xg_src):
	bmi gm_np		; not checked
	.endif
	cmp #1			; C set: a game
	bcc gr_x
	ldx #3
gr_put	lda CRC,x
	eor #$FF
	sta GAMECRC,x
	dex
	bpl gr_put
gr_x	rts
gr_no	clc
	rts

; xgcopy: the game's low-RAM reader (xg_src) to BWAT, and crcpg behind it.
xgcopy	ldx #xg_end-xg_src-1
gc_rd	lda xg_src,x
	sta BWAT,x
	dex
	bpl gc_rd
	ldx #crcend-crcpg-1
gc_crc	lda crcpg,x
	sta BWAT+xg_end-xg_src,x
	dex
	bpl gc_crc
	rts

	.if xg_end-xg_src>128
	.error "the game's low-RAM reader is too long for xgcopy"
	.endif
	.if BWAT+xg_end-xg_src+crcend-crcpg>BWTOP
	.error "the game's low-RAM reader reaches the stack's part of its page"
	.endif
; xg_src: runs at BWAT, a copy of crcpg right behind it (xgcopy). The 8K's
; last 16 bytes ($BFF0-$BFFF, GAMETAIL) with BASIC and the game out (the
; RAM: gameread has seen to it that there is some), then with the game in,
; as slotrom reads: eight looks, each at another point of its scan line (a
; WSYNC, then 5 cycles more for each look left), ANTIC's DMA off. A game
; ROM only if every look differs from the RAM; one look the same is no
; game. (A write can't tell a ROM. The last 16, a cartridge's tail: Missile
; Command's first 2K is all $00, as RAM nothing has written to can be.)
xg_src	sta CARTOFF		; the cartridge off
	.ifdef PIACHK		; (BWHAVE $FF: port B didn't switch, gameread's
	lda #$FF		; not checked)
	sta BWHAVE
	.endif
	lda PORTB
	pha
	.ifdef PIACHK		; port B as a live port (above): before, BASIC
	and #$42		; and the game out (bits 1 and 6 = 1); not so:
	cmp #$42		; nothing written
	bne xg_nw
	pla
	pha
	.endif
	ora #$42		; BASIC out, the game out
	sta PORTB
	ldx #15
xg_sv	lda GAMETAIL,x
	sta CRCSV,x
	dex
	bpl xg_sv
	lda PORTB
	and #$BF		; the game in
	sta PORTB
	.ifdef PIACHK		; after: bit 6 = 0; not so: put back
	lda PORTB
	and #$40
	bne xg_out
	.endif
	lda #0
	sta BWHAVE
	ldy #8
xg_rd	sta WSYNC
	tya
	tax
xg_dl	dex
	bne xg_dl
	ldx #15
xg_cmp	lda GAMETAIL,x
	cmp CRCSV,x
	bne xg_df
	dex
	bpl xg_cmp
	bmi xg_out		; a look the same as the RAM: no game
xg_df	dey
	bne xg_rd
xg_rom	inc BWHAVE
	lda SCRON		; a ROM: the screen back on while it is read
	sta DMACTL
	lda #$A0
	ldx #32
	jsr BWAT+xg_end-xg_src
xg_out	pla
	sta PORTB
	.ifdef PIACHK
	pha			; (xg_nw's PLA: the stack as it was)
xg_nw	pla
	.endif
	ldx #3-OTHER		; this bank back in
	sta $D500,x
	rts
xg_end

; selfchk, on the cartridge: each code bank's CRC32 of $A000-$BEFF against
; the one mkcar.py put in its tail ($BFF6, RCRCAT), by bk_src in low RAM,
; which switches the bank in. C set: one fails. Row 5 counts the banks
; meanwhile (sk_show): the 8 Mbit has 35 (the code banks, the dead test's
; program banks, the chips' bank, CHIPBK, D3's FX5, test 2's, KBBK, D3's
; FX9, and last the dead test's speaker bank, SPKBK, the flow-first plan's
; Task 1: SKBANKS), about 8 s of them (91 and 20 s until the ROM-loop task
; made the ROM phase's 59 read banks three). (Since the bank-budget study's BB1
; the chips' bank is test 2's, CHIPBK = KBBK: that bank was read twice, so
; the count and its time stayed. Test 7's bank, SYSCBK, took that place in
; the flow-first plan's Task 18: the count and its time the same.) Row 6 says
; S/SELECT/left SKIPS THIS CHECK: S, SELECT or a stick's left between two banks
; ends it there (sk_show, ss_sk; C set if a bank checked so far failed).
selfchk	jsr bwcopy
	lda #0
	sta BWHAVE
	sta SKN
	sta SKUP		; no key seen up yet
	PRINT 6, 0, s_skkey	; (putc writes nothing without a screen block)
	ldx #CODEBK-1
sk_bk	stx MTMP
	jsr sk_show
	ldx MTMP
	jsr BWAT+bk_src-bw_src
	ldx MTMP
	dex
	bpl sk_bk
	.ifdef DEADBK
	ldx #DEADBK+DEADCODE-1	; the dead test's program banks too (its word
sk_db	stx MTMP		; banks are data, not counted)
	jsr sk_show
	ldx MTMP
	jsr BWAT+bk_src-bw_src
	ldx MTMP
	dex
	cpx #DEADBK-1
	bne sk_db
	.ifdef CHIPBK		; and the chips' bank's place (chipchk: the suite's
	ldx #SYSCBK		; chip probes, test 2's bank since BB1, read in its
	stx MTMP		; own place, KBBK's, below): test 7's (Task 18)
	jsr sk_show
	ldx MTMP
	jsr BWAT+bk_src-bw_src
	.ifdef KBBK		; and test 2's (D3's FX9: build.py's build_car)
	ldx #KBBK
	stx MTMP
	jsr sk_show
	ldx MTMP
	jsr BWAT+bk_src-bw_src
	.ifdef SPKBK		; and the dead test's speaker bank (POKEY out's
	ldx #SPKBK		; round, spkbank.asm: the flow-first plan's
	stx MTMP		; Task 1; its tail a dead bank's, mkcar.py's
	jsr sk_show		; --deadafter)
	ldx MTMP
	jsr BWAT+bk_src-bw_src
SKBANKS	= CODEBK+DEADCODE+3
	.else
SKBANKS	= CODEBK+DEADCODE+2
	.endif
	.else
SKBANKS	= CODEBK+DEADCODE+1
	.endif
	.else
SKBANKS	= CODEBK+DEADCODE
	.endif
	.else
SKBANKS	= CODEBK
	.endif
sk_end	lda BWHAVE
	cmp #1
	rts
; ss_sk: the count skipped (sk_show; A = the keys that skipped): the bank
; it ended at (SKAT, RH_SK), then a wait for those keys to come up, so the
; press that skipped doesn't also leave the result (ruling R30: only the
; key that skipped; another key held or stuck costs nothing): 65536 loops
; at most, each a scan line or two (ss_w's 66 cycles after its WSYNC spill
; into a second line where ANTIC's DMA takes enough of the first), so about
; 4 to 8 s (a key stuck down then: the result's own hold waits for it to be
; released).
ss_sk	sta SKDN
	pla			; (sk_show's return: this returns from selfchk)
	pla
	lda SKN
	sta SKAT
	lda #RH_SK
	ora ROMHAVE
	sta ROMHAVE
	ldy #0
ss_w	sta WSYNC
	jsr sk_keys
	eor #7			; the keys down
	and SKDN		; of those that skipped
	beq sk_end
	dex
	bne ss_w
	dey
	bne ss_w
	beq sk_end

; sk_show: between two banks, the keys (sk_keys), each on its own (rulings
; R28, R29): one seen up since the count began (SKUP) skips the rest when
; it is down (ss_sk). Held from before the count, or stuck, a key never
; skips, and it keeps no other key from skipping. Then the next bank on
; the counter, row 5 (t_rom clears rows 5 and 6 before the ROM lines go
; there): CHECKING CARTRIDGE: BANK n OF m. Without a picture, no counter.
sk_show	jsr sk_keys		; A = the keys up
	tay
	ora SKUP		; seen up: armed
	sta SKUP
	tya
	eor #7			; down
	and SKUP		; and armed
	bne ss_sk
	inc SKN
	lda DISPOK
	beq ss_x
	lda #5
	ldx #0
	jsr at
	lda #<s_skrun
	ldy #>s_skrun
	jsr puts
	lda SKN
	jsr ss_dec
	lda #<s_skof
	ldy #>s_skof
	jsr puts
	lda #SKBANKS
ss_dec	sta DVAL
	lda #0
	sta DVAL+1
	jmp putdec
ss_x	rts
; sk_keys: A = the skip's ways up now, 1 = up (the three-ways plan: S,
; SELECT, a stick's left), each on its own (rulings R28, R29) and each
; while its chip answers: bit 0 SELECT (CONSOL bit 1, INOK bit 1), bit 1 S
; (held now, KBCODE, INOK bit 0), bit 2 left (rdfn's bit 3 with the console
; keys not read: INOK bit 1 off meanwhile; either stick by its own INSTAT
; bit; a new press, so one held reads up). Read directly: interrupts are
; off. Keeps X and Y (ss_w counts in them).
sk_keys	txa
	pha
	tya
	pha
	lda INOK
	pha
	and #$FD
	sta INOK
	ldx #KD_NONE
	jsr rdfn
	lsr			; (left: bit 3 to bit 2)
	and #4
	sta SKT
	pla
	sta INOK
	and #2
	beq sk_k
	lda CONSOL		; SELECT
	and #2
	bne sk_k
	inc SKT
sk_k	lda INOK
	lsr
	bcc sk_x
	lda SKSTAT		; S
	and #4
	bne sk_x
	lda KBCODE
	and #$3F
	cmp #$3E
	bne sk_x
	lda #2
	ora SKT
	sta SKT
sk_x	pla
	tay
	pla
	tax
	lda SKT
	eor #7
	rts
s_skrun	dta d'CHECKING CARTRIDGE: BANK ',$FF
s_skof	dta d' OF ',$FF
s_skkey	dta d'S/SELECT/',AR_LT,d' SKIPS THIS CHECK',$FF
s_skat	dta d'SKIPPED AT BANK ',$FF

; crctab: the CRC32 table into CRCT0-CRCT3: entry n is n shifted right 8
; times, the polynomial in at each 1 shifted out (crcpg's step on the
; tapes). A twentieth of a second.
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
	.else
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
	lda PORTB
	sta PBSAVE
	.ifdef PIACHK		; port B as a live port (above): before, BASIC
	and #2			; out (bit 1 = 1, boot.asm's lr_pass); not so:
	beq bs_np		; nothing written, not checked
	lda PBSAVE
	.endif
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
	.ifdef PIACHK		; after: bit 1 = 0 (BASIC in); not so: put back,
	lda PORTB		; not checked
	and #2
	bne br_pb
	.endif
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
	.ifdef PIACHK
br_pb	lda PBSAVE
	sta PORTB
	jmp bs_np
	.endif
br_no	clc
	rts
br_crc	jsr crcnew
	lda #$A0
	ldx #32
	jsr crcpg
	.ifdef C8RIDE
	ldy #BASICCRC-OSCRC	; (crcput: the CRC-8 too)
	jmp crcput
	.else
	ldx #3
br_put	lda CRC,x
	eor #$FF
	sta BASICCRC,x
	dex
	bpl br_put
	rts
	.endif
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
	lda #0
	sta DMACTL
	lda PORTB
	sta PBSAVE
	.ifdef PIACHK		; port B as a live port (above): before, BASIC
	and #$42		; and the game out (bits 1 and 6 = 1); not so:
	cmp #$42		; nothing written, not checked
	bne gr_nc
	lda PBSAVE
	.endif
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
	.ifdef PIACHK		; after: bit 6 = 0; not so: put back, not
	lda PORTB		; checked
	and #$40
	bne gr_pb
	.endif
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
	.ifdef C8RIDE
	ldy #GAMECRC-OSCRC	; (crcput: the CRC-8 too)
	jsr crcput
	.else
	ldx #3
gr_put	lda CRC,x
	eor #$FF
	sta GAMECRC,x
	dex
	bpl gr_put
	.endif
	sec
gr_out	lda PBSAVE		; (keeps C)
	sta PORTB
	lda SCRON		; ANTIC back on if the screen was ($22), else off
	sta DMACTL
	ldy #1
	rts
	.ifdef PIACHK
gr_pb	lda PBSAVE
	sta PORTB
gr_nc	lda SCRON		; (ANTIC as it was)
	sta DMACTL
	jmp gm_np
	.endif
	.endif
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
	.ifdef C8RIDE
	sta CRC8
	.endif
	rts

; crcput: the CRC so far (inverted, as CRC32 ends) into OSCRC+Y. The CRC
; itself carries on. C8RIDE: the CRC-8 so far too, into CRC1+Y (slot Y/4's
; first read) with its complement at CRC1+Y+1, where the second read (the
; CRC-8 alone, C8ONLY) puts its own and nothing else: the two differ until
; it does, so a cartridge or a game gone by then is UNSTABLE (crcid).
crcput
	.ifdef C8RIDE
	lda CRC8
	bit C8ONLY
	bpl cu_1
	sta CRC1+1,y		; the second read's
	rts
cu_1	sta CRC1,y		; the first read's
	eor #$FF
	sta CRC1+1,y
	.endif
	ldx #0
cu_lp	lda CRC,x
	eor #$FF
	sta OSCRC,y
	iny
	inx
	cpx #4
	bne cu_lp
	rts

	.ifdef ROM
	.if crcend-bw_src>255
	.error "the low-RAM readers are too long for bwcopy"
	.endif
	.if BWAT+crcend-bw_src>BWTOP
	.error "the low-RAM readers reach the stack's part of its page"
	.endif
; bw_src: runs at BWAT, with crcpg right behind it (copied along).
bw_src	sta CARTOFF		; the cartridge off
	.ifdef PIACHK		; (BWHAVE $FF: port B didn't switch, bx_xl's
	lda #$FF		; not checked)
	sta BWHAVE
	.endif
	lda PORTB
	pha
	.ifdef PIACHK		; port B as a live port (above): before, BASIC
	and #2			; out (bit 1 = 1, boot.asm's lr_pass); not so:
	beq bw_nw		; nothing written
	pla
	pha
	.endif
	and #$FD		; BASIC in
	sta PORTB
	.ifdef PIACHK		; after: bit 1 = 0; not so: put back
	lda PORTB
	and #2
	bne bw_out
	.endif
	lda #0
	sta BWHAVE
	lda $A000		; a ROM? A write doesn't change one
	tay
	eor #$FF
	sta $A000
	cmp $A000
	bne bw_rom
	sty $A000		; RAM (no BASIC: a 1200XL): put it back
	beq bw_out
bw_rom	inc BWHAVE
	lda #$A0
	ldx #32
	jsr BWAT+crcpg-bw_src
bw_out	pla
	sta PORTB
	.ifdef PIACHK
	pha			; (bw_nw's PLA: the stack as it was)
bw_nw	pla
	.endif
bk_back	ldx #3-OTHER		; this bank back in
	sta $D500,x
	rts
; bk_src: runs at BWAT too: code bank X's CRC32 of $A000-$BEFF against its
; tail's (RCRCAT); BWHAVE counts the banks that don't match.
bk_src	sta $D500,x		; bank X in
	lda #$FF		; a new CRC
	sta CRC
	sta CRC+1
	sta CRC+2
	sta CRC+3
	lda #$A0
	ldx #$1F
	jsr BWAT+crcpg-bw_src
	ldx #3
bk_cmp	lda CRC,x
	eor #$FF
	cmp RCRCAT,x
	bne bk_bad
	dex
	bpl bk_cmp
	bmi bk_back
bk_bad	inc BWHAVE
	bne bk_back		; (always)
	.endif

	.ifdef ROM
; crcpg, on the cartridge: add X pages from page A to the CRC, a byte at a
; time from crctab's table: 52 cycles a byte, so 0.23 s for a bank and half
; a second for an XL/XE OS. It runs here and, copied behind the readers, in
; low RAM (nothing in it but the table has an address).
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
	.else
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
	.ifdef C8RIDE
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
	.endif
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
	.endif
crcend

	.ifdef CHAIN
	.if *>$5000
	.if osread<$5800
	.error "t_rom's ROM read is inside $5000-$57FF, where the self-test ROM comes in"
	.endif
	.endif
	.endif

; crcid: look up the CRC at OSCRC+X in the table at A/Y: a count, then
; entries of the CRC32 (low byte first) and a name number. A = the name
; number, $FF if none matches; RN_UNST if the first read (at CRC1+X)
; differs, whatever either matches (C8RIDE: the two reads' CRC-8s, at
; CRC1+X and CRC1+X+1).
crcid	sta PTR
	sty PTR+1
	stx MTMP
	.ifdef C8RIDE
	lda CRC1,x		; the two reads' CRC-8s
	cmp CRC1+1,x
	bne ci_un
	.else
	ldy #4
ci_2	lda OSCRC,x		; the two reads
	cmp CRC1,x
	bne ci_un
	inx
	dey
	bne ci_2
	.endif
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
	.ifdef ROM
	lda ROMHAVE		; the count skipped (RH_SK): where
	lsr
	bcc ri_ok
	lda #<s_skat
	ldy #>s_skat
	jsr puts
	lda SKAT
	jsr ss_dec
	jmp ri_dn
ri_ok
	.endif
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
	lda CNT
	.ifdef RAMRULE
	jsr chinfo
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
	jmp chinfo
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
	.ifdef PIACHK
	cmp #RN_PIA		; not checked, the PIA: no name, no CRC
	beq rl_np
	.endif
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
	.ifdef PIACHK
rl_np	lda #<s_npia
	ldy #>s_npia
	.ifdef RAMRULE
	bne rl_pt
	.else
	jsr puts
	inc CNT
	rts
	.endif
	.endif
	.ifdef RAMRULE
rl_nj	lda #<s_nj
	ldy #>s_nj
rl_pt	jsr puts
	inc CNT
	rts
	.endif

	icl '../common/romtab.asm'
	.ifdef ROM
s_rself	dta d'DIAG CART',$FF
	.elseif .def DISK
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
	.ifdef PIACHK
s_npia	dta d'NOT CHECKED (PIA)',$FF
	.endif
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
