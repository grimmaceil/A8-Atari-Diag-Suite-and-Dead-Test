; Working storage. BSS is the page right after the loaded image: it is not
; loaded, so the image checksum does not cover it, and it is outside both the
; low-RAM test ($0000-$07FF) and the main RAM tests (which start one page
; above it). It is the only RAM the code trusts before low RAM is proven.

; No-stack return vectors (see NCALL). Page-aligned, so JMP (vec) never hits
; the 6502 $xxFF wrap bug.
RET1	= BSS+$00	; tone level
RET2	= BSS+$02	; delay level

SUM	= BSS+$04	; 2: image checksum accumulator
RTONE	= BSS+$06	; report: the long tone of the group being played
SYSMODE	= BSS+$07	; nonzero: the system tests run (report.asm, SHLIB)
REDRAWV	= BSS+$08	; 2: the screen OPTION brings back (report.asm, SHLIB)
SPKMASK	= BSS+$0A	; $08 while a beep plays: delay toggles the console speaker
SPKPH	= BSS+$0B	; current CONSOL speaker value
RCNT	= BSS+$0C	; reporter: tones left in this group
RBANK	= BSS+$0D	; reporter: bank being reported
RMASK	= BSS+$0E	; reporter: bad bits left to report
RBIT	= BSS+$0F	; reporter: bit number being examined (0-7)
LOADERR	= BSS+$10	; nonzero: the loaded image failed its checksum
NBANKS	= BSS+$11	; banks that got tested (pass report count)
RAMTOP	= BSS+$12	; first page with no RAM
MSTART	= BSS+$13	; march range, pages [MSTART, MEND)
MEND	= BSS+$14
MREAD	= BSS+$15	; expected value
MWRITE	= BSS+$16	; value to write
MFLAGS	= BSS+$17	; bit 7: skip write, bit 6: skip read
MTMP	= BSS+$18
CURBANK	= BSS+$19	; bank errors are charged to (1-4)
FMASK	= BSS+$1A	; FAULT builds: bits flipped on every read in CURBANK
P0	= BSS+$1B	; march background
P1	= BSS+$1C	; march inverse background
CNT	= BSS+$1D
AIAMODE	= BSS+$1E	; address-in-address: 0 = low byte, 1 = high byte
LXOR	= BSS+$1F
SCRPG	= BSS+$20	; first page of the 1K text screen block; 0 = none found
DISPOK	= BSS+$21	; display prerequisites passed
VIDEOOK	= BSS+$22	; user confirmed the video check screen
MACHINE	= BSS+$23	; 0 = 400/800, 1 = XL/XE
CHSUM	= BSS+$24	; 2: character ROM sum, $E000-$E3FF
CHSTAB	= BSS+$26	; nonzero: second read of the character ROM matched
VCMIN	= BSS+$27	; VCOUNT range seen
VCMAX	= BSS+$28
INAIA	= BSS+$29	; nonzero while the address test runs (merr bookkeeping)
	.ifdef XSWEEP		; the long test (tape 2, BOUNCE): one march over
RNGN	= $91		; all the RAM it reaches (ramtest.asm): count,
RNGS	= $92		; 10 start pages,
RNGE	= $9C		; 10 end pages (zero page: $91 up is free there)
XBLK	= $A6		; pages left out at the screen block: 4, or 8 with
			; the font's block while the OS is out (xlram.asm)
	.else
RNGN	= BSS+$2A	; range list (a bank minus the screen block): count,
RNGS	= BSS+$2B	; 2 start pages,
RNGE	= BSS+$2D	; 2 end pages
	.endif
RBS	= BSS+$2F	; range to split
RBE	= BSS+$30
PCY	= BSS+$31	; putc: saved Y
INV	= BSS+$32	; putc: $80 = inverse
DVAL	= BSS+$33	; 2: putdec value
RETESTV	= BSS+$35	; 2: where R in a result's pause goes (0 = nowhere): the
		; test again (report.asm's hold)
AUTON	= BSS+$37	; rounds of the code left before it goes on by itself (0 =
		; it waits for a press): the RAM test's summary where the ROM
		; test follows (report.asm, RPAUTO)
ISPAL	= BSS+$38
LEAD	= BSS+$39	; putdec: still in leading zeros
SCRERR	= BSS+$3A	; 2: error count before a screen-block test
RROW	= BSS+$3C	; results: current row
JPREV	= BSS+$3D	; rdfn: the sticks' directions down at the last look
		; (report.asm: a direction counts as a new press only)
HOLDC	= BSS+$3E	; hold: border color
SCRON	= BSS+$3F	; nonzero while the text screen is on
STACKOK	= BSS+$D0	; low RAM passed: stack/zero page usable, controls read
HARMED	= BSS+$D1	; hold: controls seen released
INB	= BSS+$D2	; inputs: result being built
CONTVEC	= BSS+$D3	; 2: where a press in the result pauses goes on to (0 = end)
BANKOVR	= BSS+$D5	; nonzero: charge address-test errors here, not by page
INOK	= BSS+$D7	; the input groups the program may read (defs.asm:
			; the flow-first plan's Task 17 on the
			; cartridge, its Task 19 on the tapes and disks), set
			; at the boot after each group's chip answered: the
			; cartridge's by test 2's bank's inboot (chipchk.asm),
			; whose chipchk clears the bits of the parts it finds
			; bad; a tape's or disk's by display.asm's inset. Bit 0
			; the keyboard (the cartridge: P_POKEYQ and P_TIMER2,
			; C5; a tape or disk: set, POKEY loaded it; the long
			; memory test clears it when POKEY stops answering),
			; bit 1 the console keys (P_GTIA), bit 2 the
			; sticks (the PIA proved: PIABAD 0). A group held at
			; the boot's sample (F4) has its bit clear and its
			; names in bits 3-7: START, SELECT, OPTION, FIRE, KEY
			; (a stick held: INSTAT's bits 6-7). Bit 2 is either
			; stick: each port's own bit is INSTAT's (below; the
			; three-ways plan's Task 2b). The long memory test's
			; mtagain leaves it alone
L2MSG	= BSS+$D8	; 2: why stage 2 didn't run (0 = it did / not tried)
RVERD	= BSS+$DB	; the RAM test's verdict (ramrow.asm): RS_BAD a fault, RS_NONE not all tested, 0 a pass
PBSAVE	= BSS+$DC	; PORTB as the OS left it (xlram.asm)
OSRAM	= BSS+$DD	; 0 = not an XL/XE, 1 = no RAM under the OS, 2 = tested, 3 = not checked (the PIA)
XERAM	= BSS+$DE	; nonzero: 130XE extended banks found
XEBANK	= BSS+$DF	; extended bank being tested (0-3)
TCUR	= BSS+$F8	; tone: the tone being played (its pause, after)
ENDING	= BSS+$F7	; nonzero: the end of a program: START goes on, nothing by itself;
			; 2: the final results (pass: the charge twice)
RAMK	= BSS+$F9	; all the RAM found, in K (boot.asm: test 1's look for the game)
HSEL	= BSS+$FA	; hold: it ended on SELECT (report: play the code again)
INRT	= BSS+$FF	; nonzero: the RAM test proper runs (SKIPKEY: its march looks for S)
SKIPRAM	= BSS+$FE	; nonzero: CTRL+S skipped the first RAM test (SKIPKEY builds)
SLATCH	= BSS+$FD	; START was seen down during a delay (a tap in mid-tone counts)
QUIET	= BSS+$FB	; the picture is confirmed (VIDEOOK) and the text is on: the
			; reporter keeps the border steady and doesn't repeat (screen.asm)
NOCLK	= BSS+$EC	; 1: the frame clock is missing (the suite's vsync gave up
			; waiting for VCOUNT: system/common.asm); cleared with the
			; rest of BSS at the suite's entry (boot.asm). Among the
			; system tests' bytes (common.asm's $E0-$F3, which the RAM
			; test run again leaves alone); tape2's FAULTON shares the
			; place, as that program never runs with the suite's BSS

; Per-bank results, 16 entries each, indexed by:
;   1-4  main RAM banks (16K each; 4 = under the XL/XE OS)
;   5-8  130XE extended banks 0-3 (reported as 5-8, as the brief has it)
;   9    the loader area (stage 2's relocate test); it is in bank 1, so
;        it is folded into bank 1 for the beep code
; Entry 0: no bank's.
LDRIDX	= 9
BADMASK	= BSS+$40	; OR of every (wrote XOR read)
ECNTLO	= BSS+$50	; error count, saturates at $FFFF
ECNTHI	= BSS+$60
EADRLO	= BSS+$70	; first error: address, value written, value read
EADRHI	= BSS+$80
EWROTE	= BSS+$90
EREAD	= BSS+$A0
MBAD	= BSS+$B0	; bad bits seen by the march tests
AIABAD	= BSS+$C0	; bad bits seen by the address test
RET3	= BADMASK+$0A	; 2: report.asm's run level (NCALL; not at $xxFF): a
			; reporter's own bytes while a code or a pass plays,
			; BADMASK's entries 10-14, which no bank uses (1-9;
			; tape 2 copies its EVER over them, 0, before a code)
RNUM	= BADMASK+$0C	; run: the count it plays (bit 7: no quiet after it)
RWHAT	= BADMASK+$0D	; report: the item's "what", short beeps (0: none)
RITEM	= BADMASK+$0E	; report: the items played this round (four at most)
CARTIN	= BADMASK+$0F	; nonzero: a cartridge sits over RAM, the 8K under it
			; untested (tape1's cartchk; BADMASK's entry 15, which
			; nothing else uses or clears)
PIABAD	= AIABAD+$0F	; 1: the PIA failed at this boot (boot.asm): nothing
			; writes port B, whatever the machine. AIABAD's entry
			; 15, which only merr writes, by bank (1-9): cleared
			; with BSS (the boot, again) and set again there
INSTAT	= BSS+INSTATO	; the input status (hw.asm's INSTATO; the three-ways
			; plan's Task 2b), a group a bit: bit 0 the keyboard
			; trusted, 1 the console keys, 2 stick 1, 3 stick
			; 2 (each port by itself: a held or worn stick is dropped
			; alone, the other still answers: rdfn); bits 4-7 the same
			; four held at a sample. The cartridge's comes from the
			; dead test (the same byte, BSS $0800: boot.asm
			; carries it over its clear), ANDed with the boot's own
			; probes (inboot), so the suite never reads a group the
			; dead test found bad or held; a tape's or disk's is its
			; own start test's (inset). Then the sample (insamp.asm)
			; drops what is held now and sets INOK from it. AIABAD's
			; entry 14 (as PIABAD its 15): tape 2's R keeps both
; The board's results in low RAM (the OS's IOCBs 0 and 1: no CIO here), kept from the start to the
; menu: DTRES a result number a row, in rows.txt's order but the MMU's, DT_MMU (its RS_*; $FF a row not run
; or that this machine hasn't), DTMASK the RAM rows' bad bits, one at least where the row is BAD (ramrow.asm
; counts them). On the cartridge the dead test's, written at its hand-over; its chips' probe (chipchk) turns an OK into BAD and nothing else. On a tape or a disk
; dprereq's: the four chips, every other row $FF. DT_BASIC and DT_OWN
; are test 1's (system/t_rom.asm): BASIC's row, and what has no row, the CRC32s run (OK; 28: not all)
; and the program's own (30: bad), which the menu's verdict needs. $FF: test 1 hasn't got to it.
; Tests 2 to 7 leave theirs at DT_T. The menu (system/menu.asm) shows them all.
DTRES	= $0340		; 16
DTMASK	= $0350		; 5, and BANK 4's at +13 (tape1/ramrow.asm)
DT_PIA	= DTRES+0
DT_OE0	= DTRES+7
DT_OF0	= DTRES+8
DT_ANTIC	= DTRES+11
DT_GTIA	= DTRES+12
DT_POKEY	= DTRES+13
DT_BASIC	= DTRES+15
DT_OWN	= DTMASK+6
; The extra banks and an XL/XE's MMU (xr.asm; ramrow.asm's xrow), beside the board's, kept as they are from the start to the menu:
DT_MMU	= DTRES+30		; $035E: line 7's result on an XL/XE, MMU ($FF: not run, and a 400/800 has none; the cartridge's dead test's first)
DT_B58	= DTRES+31		; $035F: line 12's result, BANKS 5-8; its bad bank's bits 15 on, $036E, as every RAM row's
DT_XRAM	= DTRES+32		; $0360: line 13's, EXP. RAM; its first bad bank's bits $036F
X4	= $0361			; how many of Atari's four ($E3 $E7 $EB $EF) are real banks: 4 a 130XE's, 0 none
NXB	= $0362			; the expansion's banks: every other real bank, 16K each
XBV	= $0363			; its first bad bank's value, and
XMORE	= $0364			; its bad banks: 0 none (XBV nothing's), 1, or more (the long test: 2)
XNOFF	= $0365			; 1: none found on an Incognito in its 800 map: its extra RAM is off in its set-up (xrun0)
XRG	= $0366			; the bank register that has them: 0 port B, 1 $CFFF, 2 $D7FF, 3 a Mosaic's (xcount)
XRU	= $0367			; an expansion's bank is 2^XRU K: 4, a Mosaic's 2 (xrset)
XRIDX	= 10			; its entry in BADMASK and the errors' tables (5 to 8 Atari's four, 9 the loader's)
	.ifdef XSWEEP		; xr.asm's copy in low RAM (the walk and the test's two passes; in its turn the MMU's), its
XRAT	= $0700			; entries, its cell and its zero page (the start's and the RAM test's alone). The long
	.else			; test's log is in pages 5 and 6: its copy, the walk alone, in page 7, under INSTKP ($07FD)
XRAT	= $0600
	.endif
XR_SEL	= XRAT
XRCELL	= $7FFF
XRM	= $86			; main RAM's value
XRV	= $87			; the bank's
XRB	= $88			; rule 2's bit
XRS	= $89			; xr_same's two values, its cell's byte and the other's before
XRW	= $8A
XRT	= $8B
XRC	= $8C
XRE	= $8D			; a bank's bad bits
XRN	= $8E			; 2: its bad bytes
XRF	= $90			; 4: the first: low, high, written, read
XPH	= $94			; the test's pass: 0 the writes, 1 the reads
XNO	= $95			; the bank's number in it
XRA	= $A7			; 1: only port B's values that open a window and keep the OS in; 0: every value
XRD	= $A8			; xr_same: the ways still to ask
XRP0	= $A9			; the window's first page, and
XRP1	= $AA			; the page after its last
XRPS	= $AB			; its first page with a value's bit 7 low: $58 past the self-test on a Newell 4 MB with its switch closed
DT_T	= DTMASK+5		; +TEST: tests 2 to 7's rows, $0357-$035C (system/common.asm's tend); +1 DT_OWN
	icl '../../build/results.asm'	; RS_*, the results' numbers, from rows.txt (mkrows.py): below RS_NONE every OK, from RS_BAD on every BAD
WRLOW	= $0108		; the wait for release's time-out, in low RAM for the boot
			; disk's pieces and the 8K tapes' parts (wrlow.asm): the
			; stack's page, far under what the suite's calls reach
WRLEN	= $A0		; (its room; disk/boot.asm's copy)
DLOKK	= $03C0		; the boot disk's loader's retry (disk/dload.asm's dl_in:
DLOKC	= $03C1		; SPACE, START, a stick's right, the three-ways plan's
DLOKS	= $03C2		; Task 7): each way's mask, which a piece's start test
DLANY	= $03C3		; makes from INSTAT (insamp.asm, DISK) and every piece's
			; loader ORs into its read, all ones a way never down:
			; DLOKK the key's code ($21 SPACE; $FF none), DLOKC
			; CONSOL's ($FE START read; $FF not), DLOKS PORTA's ($77
			; both ports' right read, $F7 stick 1's, $7F stick 2's,
			; $FF neither); DLANY INSTAT's four trusted bits (0: no
			; way left, the loader tries again by itself). Not in
			; the results page: the long test's piece loads over it
			; ($0800), its loader still reading them (fix round 1's
			; I1); nor page 7 (test 7's players). The OS's printer
			; buffer (PRNBUF, $03C0-$03E7): low RAM the boot tested
			; and put back, which no piece loads over (they start at
			; $0800: mkatr.py's layout stops otherwise), no test
			; writes, and the OS writes only for P:
HDT	= $03C7			; screen.asm's header: the screen's name, its text's address (2; high 0: none; after
			; board.asm's BSCR, BSENT, BFLD). Here for the loaders, which forget it
; The 8K tapes in parts (PARTS, the three-ways plan's Task 8: 8K won't hold
; a tape's tests with the start test and the three ways' reads, so each is a
; start part the OS boots, common/part1.asm, and its program, loaded over
; it): what the parts share. PBSSPG: their BSS page, one fixed place (under
; the screen block, $1C00, the top 1K of 8K), so what the start part found
; is the program's. LOWAT: the block the start part leaves in low RAM
; (common/low.asm: tested RAM no OS read uses, above the cassette buffer's
; end, $047F), by its three fixed places: LNEXT loads the next part and
; enters it (A: the page it must load at), LINSET is the start test
; (inset.asm: each part's start runs it), LSEC the next part's first sector
; (the disk set's copies).
PBSSPG	= $1B
LOWAT	= $0480
LNEXT	= LOWAT
LINSET	= LOWAT+3
LSEC	= LOWAT+6
	.ifdef ROM
	.if INSTAT<>$0800+INSTATO
	.error "INSTAT: the cartridge's BSS is not the dead test's page ($0800)"
	.endif
	.endif

; Zero page, used only after low RAM passes.
PTR	= $80
CUR	= $82		; screen cursor
SPTR	= $84		; string pointer
