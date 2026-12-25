; A8 DIAG system tapes: one boot stage that runs a list of tests. build.py
; picks the tests with WANT_* defines, and SETNO/TAPENO for the header:
;   1 ROMs (WANT_ROM)            identified by CRC32 against published tables
;   2 keyboard (WANT_KB)         stuck keys, then a map with three key states
;   3 console keys (WANT_CON)    START, SELECT, OPTION and the console speaker
;   4 joysticks (WANT_JOY)       live, per port
;   5 paddles (WANT_PAD)         open-input check, then live values
;   6 POKEY (WANT_POK)           timer IRQ, RANDOM, the voices and noise by ear
;   7 GTIA (WANT_GTIA)           ramps and sprites by eye
; They run in that order (progressive: the Y/N answers later tests ask for
; come from the keyboard and console keys tested before them), and the menu
; lists them by number (0 is the RAM test, on the 32k+ image). The numbers
; are the same on every tape, the boot disk and the cartridge.
;
; Boots like the other tapes (alive, image checksum, low RAM, size probe,
; machine, display prerequisites). The screen block gets a quick test only:
; tape 1 tests RAM. The image must fit an 8K 400 (display.asm checks).
;
; A test that passes plays the jingle and goes on by itself (~2 s). One that
; fails shows which items failed, with one low tone, and waits for a go-on
; (SPACE, START or a stick's right). Only the ROM test also plays a code (one
; long tone, then item = short tones); F, OPTION or up switches to
; full-screen flashes. After the
; last test, the tape's results; the final code is for ROM and RAM faults.
;
; CHAIN (the 32k+ tape): not a boot file but part of tape 1's image, at
; SYSAT, entered by its stage 2. It takes over stage 2's results; their RAM
; faults become test 8, item = bank, on the results screen and in the final
; code. Built with -d:PREVBSS=... (stage 2's BSS).
;
; ROM (the cartridge): one of its code banks (cart/romsum.asm), running at
; $A000 with BSS at $0800. The seven tests are split over two banks (the
; WANT_* defines say which are in this one); the menu is in both and lists
; all seven. A test in the other bank is a thunk that asks for it (XREQ)
; and switches to that bank (OTHER), whose warm entry runs it. HASLDR: this
; bank holds the long memory test's loader (cart/ldmem.asm).
;
; DISK (the boot disk, Atari-diag-boot-disk-scope.md): one of its pieces,
; built as the cartridge's banks are, with a disk load (src/disk/dload.asm)
; where they switch banks: at $0900 with the results page at $0800, entered
; at $0906 with XREQ saying why. MENUPC: the menu's piece (the menu screen
; and the power-on start); the others reach it by a thunk. RESPC: the
; results' piece (XREQ 9: the results page and the final, with test 1's
; ROM lines, t_rom8.asm's rominfo, but not its readers); the others reach
; it by a thunk too (final), so the ROM test's piece has the room for
; test 1's RAM rule (t_rom8.asm's RAMRULE). T1OUT (the ROM piece) and T1RES
; (the CONSOLE piece): test 1's result is CONSOLE's, the ROM piece running
; the test and leaving its page up (system/common.asm's tend; the
; three-ways plan's Task 7: the ROM piece had no room for a result's reads
; by INOK, so a key held from switch-on stopped the disk there for good).
;
; PART2 (an 8K tape's program: vars.asm's PARTS, the three-ways plan's Task
; 8): 8K won't hold an 8K tape's tests with the start test and the three
; ways' reads, so its start part (common/part1.asm) boots, finds the
; machine and loads this over itself: no boot here, the BSS page (PBSSPG) as
; that part left it. Entered at LOAD+6, interrupts off: its sum (dsum),
; the start test again (LINSET, in low RAM: each part's start runs it; the
; tests may use low RAM after), then the tests.

	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/faults.asm'
	icl '../common/defs.asm'
	.ifdef CHAIN		; part of a one-load image: tape 1's library
SHLIB	= 1			; (lib.asm)
	.endif
	.ifdef PART2
PARTS	= 1
	.endif

QUICKSCR = 1			; display.asm: quick screen-block test
RESTART	= 1			; report.asm: the end waits for START (see final)
SYSCODES = 1			; report.asm: beep codes for the ROMs (test 1) and
				; the RAM (index 8) only, each with its own tones
	.ifdef ROM		; report.asm: the first bad chip's code in the
CHIPCK	= 1			; final (DTRES): bank 1's; the
	.endif			; other banks have no final (XFINAL) and only the
				; doom (RPDOOM), and assemble none of it
	.ifdef CHAIN		; common.asm: the RAM's result is here too, as
RAM8	= 1			; test 0 (kept at index 8)
	.elseif .def ROM
RAM8	= 1
RAMAGAIN = xram			; and the RAM test again is in bank 0
	.elseif .def DISK
RAM8	= 1
RAMAGAIN = xram			; (a RAM piece)
	.endif
	.ifdef ROM		; common.asm: the RAM test can be skipped (S,
SKIPKEY	= 1			; tape1/main.asm): its line says so
	.elseif .def CHAIN
SKIPKEY	= 1
	.elseif .def DISK
SKIPKEY	= 1
	.endif
	.ifdef SKIPKEY		; common.asm: a cartridge over the RAM (CARTIN,
	.ifndef ROM		; from the RAM test): line 0 CART IN WAY, the final
CARTSYS	= 1			; code partial. (The diag cartridge tests the RAM
	.endif			; under itself.)
	.endif
	.ifdef ROM		; screen.asm: the suite's own font, the copy in RAM
SFONTRAM = 1			; bank 0 makes (tomenu): no room for it here, and
	.endif			; test 1 reads other banks with the screen on
	.ifdef ROM		; common.asm: the long memory test on the menu (9):
LONGT	= 1			; the cartridge and the boot disk (the .xex is a
	.elseif .def DISK	; file of its own: it can't come back)
LONGT	= 1
	.endif
	.ifdef ROM		; tlist.asm: the tests are split over banks or
SPLIT	= 1			; pieces; the others' are thunks
	.elseif .def DISK
SPLIT	= 1
WANTDSUM = 1			; (dload.asm: a piece checks its own sum)
	.endif
	.ifdef DISK		; common.asm: the menu screen and the power-on
	.ifdef MENUPC		; start only in the menu's piece, the results page
MENUCODE = 1			; (and the final) only in the results' piece;
NEEDTRUN = 1			; elsewhere both are in every program with a menu
	.endif
	.ifdef RESPC
RESPAGE	= 1
	.endif
	.elseif [.def ROM] .and [.def WANT_ROM]	; the cartridge's bank 1: the results page; its
RESPAGE	= 1			; menu and the power-on start are bank 2's
	.else
NEEDTRUN = 1
	.ifdef MENU
MENUCODE = 1
RESPAGE	= 1
	.endif
	.endif
	.ifdef T1OUT		; report.asm: no result waits in the boot disk's
NOPASS	= 1			; ROM piece (test 1's is the CONSOLE piece's)
	.endif
	.ifdef WANT_POK		; cart/hello.asm: sampled sound, where there is
	.ifdef ROM		; room: the cartridge, the boot disk (it fetches
SAMPLED	= 1			; the recording), and HELLO16: the 16k hello tape
	.elseif .def DISK	; and the disk set's sound disk on 16K, the
SAMPLED	= 1			; recording in the image
	.elseif .def HELLO16
SAMPLED	= 1
	.endif
	.endif
	.ifdef WANT_CON		; common.asm: the tests that ask Y/N
NEEDYN	= 1
	.elseif .def WANT_POK
NEEDYN	= 1
	.endif
	.ifdef WANT_KB		; common.asm's tframe: the tests that time by
NEEDNC	= 1			; frames (2-5, and 6's sampled "hello"): with no
	.elseif .def WANT_CON	; frame clock, a frame counted by the CPU (vsync's
NEEDNC	= 1			; NOCLK; the flow-first plan's Tasks 18, 19)
	.elseif .def WANT_JOY
NEEDNC	= 1
	.elseif .def WANT_PAD
NEEDNC	= 1
	.elseif .def SAMPLED
NEEDNC	= 1
	.endif
	.ifdef NEEDNC		; common.asm's vsync: where something waits on
NEEDVS	= 1			; frames (those tests, a question, the menu)
	.elseif .def NEEDYN
NEEDVS	= 1
	.elseif .def MENUCODE
NEEDVS	= 1
	.endif
				; common.asm's ntpart and putnr: a test whose part
	.if [.def WANT_KB] .or [.def WANT_CON] .or [.def WANT_JOY] .or [.def WANT_PAD] .or [.def WANT_GTIA]
NTTST	= 1			; is out says NOT TESTED (PART) (the flow-first
NEEDNT	= 1			; plan's Tasks 18, 19): where a test that can be
	.elseif .def MENUCODE	; (2-5, 7: NTTST), and the menu's and the results
				; page's lines
NEEDNT	= 1
	.elseif .def RESPAGE
NEEDNT	= 1
	.endif
	.ifdef NTTST		; common.asm's ntpart: test 7's part alone where it
	.if [.not .def WANT_KB] .and [.not .def WANT_CON] .and [.not .def WANT_JOY] .and [.not .def WANT_PAD] .and [.not .def MENUCODE] .and [.not .def RESPAGE]
NT7	= 1			; is the one test (the VIDEO piece, the 8K video
	.endif			; tape: the others' names and tables left out)
	.endif
	.ifdef WANT_ROM		; the ROM test checks this program's own copy too
	.ifndef ROM		; (t_rom.asm's selfchk): a tape or disk piece on its
	.ifndef CHAIN		; own ends in CRCFIX (mkcas.py), from CRCAT = LOAD;
SELFCRC	= 1			; the 32k+ image's comes from tape 1 (build.py)
SELFAT	= LOAD
SELFPG	= [IMGEND-LOAD]/256
CRCAT	= LOAD
	.endif
	.endif
	.endif
	.ifdef WANT_ROM		; test 1's ROM lines (t_rom8.asm's rominfo): with
ROMLINES = 1			; the ROM test, and in the boot disk's results
	.elseif .def RESPC	; piece, which shows them on the results page
ROMLINES = 1			; (it has t_rom8.asm's lines but not its readers)
	.endif
				; T1B: test 1 on the board (t_rom.asm); elsewhere no
	.if [.def WANT_ROM] .and [[.def ROM] .or [.def CHAIN]]	; room for it, the old one (t_rom8.asm)
T1B	= 1
	.endif
	.if [.not .def ROMLINES] .or [.def T1B]
NOFONT	= 1			; display.asm: only the old test 1 looks at
	.endif			; the font's sum (the 8k tapes are short of room)

	opt h-
	.if .def ROM
LOAD	= $A000
	.elseif .def DISK
LOAD	= $0900
	.elseif .def SYSAT
LOAD	= SYSAT			; the 32k+ one-load tape: in tape 1's image,
				; after its stage 2 (build.py's build_one32)
	.else
LOAD	= $0800
	.endif
	org LOAD

	.ifdef ROM
	jmp $BFE0		; power-on in this bank: on to bank 0 (the tail)
	jmp warm
; warm: from another bank. This bank's checksum, then what was asked for.
warm	sei
	cld
	ldx #$FF
	txs
	jsr romsum
	beq wm_ok
	inc LOADERR
	jmp report
wm_ok	lda DISPOK		; (START at the RAM summary: the picture is seen)
	sta VIDEOOK
	lda XREQ
	bne wm_t
	jmp trun		; 0: the power-on start, from bank 0
wm_t
	.ifdef MENUCODE
	bpl wm_m
	jmp menu		; $80: the menu, from bank 1
wm_m
	.endif
	.ifdef HASLDR
	cmp #8			; 8: the long memory test
	bne wm_f
	jmp ldmem
wm_f
	.endif
	.ifdef WANT_ROM
	cmp #9			; 9: the results (this bank has the ROM names)
	bne wm_r
	jsr tinit
	jmp final
wm_r
	.endif
	pha			; 1-7: that test (it is in this bank)
	jsr tinit
	pla
	ldx #0
wm_fd	cmp ttests,x
	beq wm_go
	inx
	bne wm_fd
wm_go	txa
	asl
	sta TIDX
	jsr tnextv
	jmp (NEXTVEC)

; The other banks' tests, the RAM test (bank 0) and the long memory test.
; xgobk: the bank that has each (build.py's build_car): test 1 and the
; results bank 1 (the ROM names), test 2 its own bank (KBBK: D3's FX9 moved
; it out of bank 1 to make room for test 1's live-port checks), tests 3-6
; bank 2, test 7 a bank of its own (SYSCBK: the flow-first plan's Task 18
; moved it out of bank 2 to make room for the tests' endings and NOT
; TESTED), the long memory test's loader bank 1 (its Task 17 moved it out of
; bank 2 to make room for the inputs' checks, INOK).
xgo	sta XREQ		; A = 1-9
	tax
	lda xgobk-1,x
	tax
	jmp XBANK
xgobk	.byte 1, KBBK, 2, 2, 2, 2, SYSCBK, 1, 1
	.ifndef MENUCODE
menu	lda #$80		; (bank 2's; and trun, XREQ still 0)
	sta XREQ
trun	ldx #2
	jmp XBANK
	.endif
xram	ldx #0
	jmp XBANK
	.ifndef WANT_ROM	; the results are the ROM test's bank's
XFINAL	= 1
final	lda #9
	bne xgo
	.endif
	.ifdef HASLDR
xmem	= ldmem
	.else
xmem	lda #8
	bne xgo
	.endif
	.ifndef WANT_ROM
xt1	lda #1
	bne xgo
	.endif
	.ifndef WANT_KB
xt2	lda #2
	bne xgo
	.endif
	.ifndef WANT_CON
xt3	lda #3
	bne xgo
	.endif
	.ifndef WANT_JOY
xt4	lda #4
	bne xgo
	.endif
	.ifndef WANT_PAD
xt5	lda #5
	bne xgo
	.endif
	.ifndef WANT_POK
xt6	lda #6
	bne xgo
	.endif
	.ifndef WANT_GTIA
xt7	lda #7
	bne xgo
	.endif
	.elseif .def DISK
; A disk piece: the tape-style header (tools/mkatr.py reads it), then the
; entries the disk loader uses.
	.byte 0
	.byte NREC
	.word LOAD
	.word 0
	jmp warm		; LOAD+6
	jmp warm		; LOAD+9 (a RAM piece's "again"; not used here)
; warm: from the disk loader, interrupts off. This piece's sum, then what
; was asked for (XREQ, as on the cartridge; and $80, the power-on start).
warm	sei
	cld
	ldx #$FF
	txs
	jsr dsum
	beq wm_ok
	inc LOADERR
	jmp report
wm_ok	lda DISPOK		; (a key at the RAM summary: the picture is seen)
	sta VIDEOOK
	jsr tinit
	.ifdef RESPC
	jmp final		; 9: the results, the only reason it is loaded
	.else
	lda XREQ
	.ifdef MENUPC
	bpl wm_m
	jmp trun		; $80: the power-on start (INOK is the RAM piece's
wm_m	bne wm_t		; start test's: RAM8's too since the three-ways
	jmp menu		; plan's Task 7). 0: the menu
wm_t
	.endif
	.ifdef T1RES		; 10: test 1's result (CONSOLE: the ROM piece ran
	cmp #XT1RES		; the test, system/common.asm's tend; TEST is
	bne wm_n1		; still 1, its page on the screen)
	jmp tendnr
wm_n1
	.endif
	ldx #0			; 1-7: that test (it is in this piece)
wm_fd	cmp ttests,x
	beq wm_go
	inx
	bne wm_fd
wm_go	txa
	asl
	sta TIDX
	jsr tnextv
	jmp (NEXTVEC)
	.endif

; The other pieces' tests, the RAM test, the long memory test, the menu,
; the results.
xgo	sta XREQ		; A = 1-9: the piece that has it, at LOAD+6 (the
	tax			; ROM piece: and 10, XT1RES, test 1's result)
	lda tpiece-1,x
	tax
	lda #6
	jmp dchain
tpiece	.byte P_ROM, P_INPUT, P_CONS, P_PORTS, P_PORTS, P_SOUND, P_VIDEO
	.byte P_MEM, P_RESULTS
	.ifdef T1OUT
	.byte P_CONS
	.endif
xram	ldx #P_RAM8		; the RAM piece for this machine, again (its
	lda RAMTOP		; LOAD+9)
	cmp #$40
	bcc xr_go
	ldx #P_RAM16
xr_go	lda #9
	jmp dchain
	.ifndef MENUPC
menu	lda #0			; the menu's piece
	sta XREQ
	ldx #P_MENU
	lda #6
	jmp dchain
	.endif
	.ifndef RESPC		; the results and the final: their own piece's
XFINAL	= 1
final	lda #9
	bne xgo
	.endif
xmem	lda #8
	bne xgo
	.ifndef WANT_ROM
xt1	lda #1
	bne xgo
	.endif
	.ifndef WANT_KB
xt2	lda #2
	bne xgo
	.endif
	.ifndef WANT_CON
xt3	lda #3
	bne xgo
	.endif
	.ifndef WANT_JOY
xt4	lda #4
	bne xgo
	.endif
	.ifndef WANT_PAD
xt5	lda #5
	bne xgo
	.endif
	.ifndef WANT_POK
xt6	lda #6
	bne xgo
	.endif
	.ifndef WANT_GTIA
xt7	lda #7
	bne xgo
	.endif
	.elseif .def CHAIN
; Same header layout as a boot file: the loader checks the record count and
; load address, then jumps to LOAD+6.
	.byte 0
	.byte NREC
	.word LOAD
	.word 0

	sei
	cld
	ldx #$FF
	txs
	lda #<tshow		; (report.asm: OPTION's screen; and SYSMODE,
	sta REDRAWV		; a code only for the ROMs and the RAM)
	lda #>tshow
	sta REDRAWV+1
	sta SYSMODE		; (nonzero)
	lda #0			; RAM faults (banks 1-8; the loader area is
	sta MTMP		; bank 1) into test 8, item = bank
	ldx #8
ch_rm	lda BADMASK,x
	beq ch_rn
	lda bitn-1,x
	ora MTMP
	sta MTMP
	lda #0
	sta BADMASK,x
ch_rn	dex
	bne ch_rm
	lda BADMASK+LDRIDX
	beq ch_r9
	lda #1
	ora MTMP
	sta MTMP
	lda #0
	sta BADMASK+LDRIDX
ch_r9	lda MTMP
	sta BADMASK+8
	lda KEEP		; the RAM test again, from the menu: the tests'
	beq ch_nk		; results back (common.asm's ramagain)
	ldx #7
ch_kp	lda STASH-1,x		; (KEEP stays set: trun goes to the menu)
	sta BADMASK,x
	dex
	bne ch_kp
ch_nk
	lda DISPOK		; START at the summary: someone sees the picture
	sta VIDEOOK
	jmp trun
	.elseif .def PART2
; The header the start part's loader reads (low.asm: the record count, the
; load address), then the entry.
	.byte 0
	.byte NREC
	.word LOAD
	.word 0

	icl '../common/p2entry.asm'	; (the block in low RAM there, this
	jsr LINSET			; program's sum: else the bad load's code)
	lda DISPOK		; no video check on this tape: the display checks
	sta VIDEOOK		; passing counts as the picture confirmed
	jmp trun
	.else
; Cassette boot header. The OS reads NREC records to LOAD, then JSRs LOAD+6.
	.byte 0
	.byte NREC
	.word LOAD
	.word init_rts

	icl '../common/boot.asm'

	jsr dprereq
	lda DISPOK		; no video check on this tape: the display checks
	sta VIDEOOK		; passing counts as the picture confirmed
	jmp trun
	.endif

	icl 'tlist.asm'

	.ifdef T1B
	icl 't_rom.asm'
	.elseif .def ROMLINES	; (RESPC: only its ROM lines, for the results)
	icl 't_rom8.asm'
	.endif
	.ifdef WANT_KB
	icl 't_kb.asm'
	.endif
	.ifdef WANT_CON
	icl 't_con.asm'
	.endif
	.ifdef WANT_JOY
	icl 't_joy.asm'
	.endif
	.ifdef WANT_PAD
	icl 't_pad.asm'
	.endif
	.ifdef WANT_POK
	icl 't_pok.asm'
	.endif
	.ifdef WANT_GTIA
	icl 't_gtia.asm'
	.endif

	.ifdef ROM		; (no boot here: bank 0 did it)
	icl '../cart/romsum.asm'
	.ifdef HASLDR
	icl '../cart/ldmem.asm'
	.endif
	.elseif .def DISK	; (no boot here: the RAM piece did it)
	.ifdef SAMPLED		; (the sound piece fetches "hello")
DLFETCH	= 1
	.endif
	icl '../disk/dload.asm'
	.elseif .def PART2	; (no boot here: the start part did it)
	icl '../deadtest/probe.asm'	; (the probes' macros: a test's)
	icl '../common/dsum.asm'
	.elseif .not .def CHAIN
	icl '../common/display.asm'

init_rts rts

; Low-RAM patterns: solid, checkerboard, walking 1, walking 0.
pats	.byte $00,$FF,$55,$AA
	.byte $01,$02,$04,$08,$10,$20,$40,$80
	.byte $FE,$FD,$FB,$F7,$EF,$DF,$BF,$7F
NPAT	= *-pats
	.endif

	.ifdef SHLIB
	icl '../../build/shlib.asm'	; the library's addresses (tape 1's part)
	.else
NORAMT	= 1			; (no RAM test here)
	icl '../common/lib.asm'
	.endif
	icl 'common.asm'
	.ifdef SAMPLED
	icl '../cart/hello.asm'
	.endif

	.ifdef CHIPIN		; the cartridge's test 2 bank (build.py's build_car)
; holds chipchk (common/chipchk.asm, D3's FX5: CHIPBK = KBBK), the dead
; test's quick chip probes again, which bank 0's stage 2 calls after its RAM
; test (tape1/stage2.asm's chips, by a stub in low RAM, at CHIPAT: this
; bank's CHIPCHK, from its labels). Ruling R58 moved it out of bank 0 into a
; bank of its own; the bank-budget study's BB1 into this one, unchanged. It
; runs with the RAM test's screen up (its display list and text in RAM), so
; its font is here too, at the address bank 0's is (SFONT, characters 0-63,
; all the RAM test's screen shows): ANTIC fetches it from this bank while it
; is in, the screen stays readable across the switch, and GTIA's collision
; probe finds the title bar's lit pixels (with no font there they would read
; as $FF bytes: inverse, unlit). The system tests here use the copy in RAM,
; as banks 1 and 2 do. deadtest.py --layout checks the font; test 1's
; self-check (t_rom.asm's selfchk) covers this bank's CRC32. It starts at
; the place in its page it had in its own bank (CHIPOFF: $A009, after that
; bank's three JMPs), so each of its branches and indexed reads crosses a
; page where it did and its loops take the cycles they took (its VCOUNT
; loop, ck_v, across a page would take one more a read: cyclestest.py's
; cyc-vcount-top-code measures them).
CHIPBANK = CHIPBK		; (this bank's number: deadtest.py's chipbank())
CHIPOFF	= $09
	:[[CHIPOFF-*]&$FF] dta $FF
	icl '../common/chipchk.asm'
	.if [chipchk&$FF]<>CHIPOFF
	.error "test 2's bank: chipchk not at its place in the page (CHIPOFF)"
	.endif
CHIPEND				; (build.py's font_report: the room left)
	.if *>SFONT
	.error "test 2's bank with chipchk runs into its font (SFONT)"
	.endif
	:SFONT-* dta $FF
	ins '../../build/sfont.bin',0,$200
	ins '../../build/sfont.bin',+$2E0,$20	; and the hint rows' arrows (SFONTX,
				; as bank 0 has them after its font: tape1/main.asm):
				; bank 0's waitrel runs here (report.asm's WRAT, the
				; fix wave), a result's screen up for as long as the
				; press is down, and with $FF there its arrows were
				; solid blocks meanwhile (go-xl-romtrap's font: line)
	.endif

	.ifdef ROM
	.if *>$BFE0
	.error "this cartridge bank is over 8K (the tail starts at $BFE0)"
	.endif
IMGEND
BSS	= $0800			; in RAM, shared by the banks
TSTART	= [>BSS]+1
	.elseif .def DISK
CODEEND				; (build.py's t1_room: the room left)
	.ifdef SELFCRC		; the sum (and CRCFIX), as a tape's, on a page end
TAILN	= 6
	.else
TAILN	= 2
	.endif
PADTO	= [[*+TAILN+$FF]/$100]*$100
	.if PADTO-*-TAILN>0
	:[PADTO-*-TAILN] .byte 0
	.endif
CKSUM	.word 0
	.ifdef SELFCRC
CRCFIX	.dword 0
	.endif
IMGEND
	.if IMGEND>$1C00
	.error "this disk piece is over $1BFF: it must fit an 8K machine"
	.endif
NREC	= [IMGEND-LOAD]/128
BSS	= $0800			; the results page, shared by the pieces
TSTART	= [>BSS]+1
	.else
CODEEND				; (build.py's t1_room: the room left)
	.ifndef CHAIN		; (the one-load image: no pages of its own, so the
				; 32k+ image needs no more than 32K)
; Pad to a whole page; the last two bytes hold the image sum (mkcas.py),
; or (SELFCRC) the last six: the sum, then CRCFIX.
	.ifdef SELFCRC
TAILN	= 6
	.else
TAILN	= 2
	.endif
PADTO	= [[*+TAILN+$FF]/$100]*$100
	.if PADTO-*-TAILN>0
	:[PADTO-*-TAILN] .byte 0
	.endif
CKSUM	.word 0			; (as stage 3: the loader's plain sum)
	.ifdef SELFCRC
CRCFIX	.dword 0
	.endif
	.endif
IMGEND
NREC	= [IMGEND-LOAD]/128
	.ifdef SHAREBSS
BSS	= SHAREBSS		; one image: tape 1's BSS page is this one's
	.elseif .def PART2
BSS	= PBSSPG*$100	; (the start part's, under the screen block)
	.if IMGEND>PBSSPG*$100
	.error "an 8K tape's program runs into its BSS page (PBSSPG): it must fit 8K"
	.endif
	.else
BSS	= IMGEND
	.endif
TSTART	= [>BSS]+1
	.endif
