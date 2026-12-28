; Definitions every program and part shares: the macros and constants of
; the reporter (report.asm) and the text screen (screen.asm). No code. Every
; assembly includes it after hw.asm, vars.asm and faults.asm, so a part that
; takes the library's code from another part of its image (SHLIB, lib.asm)
; has them too.

; No-stack call: NCALL vector, target. The callee returns with JMP (vector).
; Clobbers A.
.macro NCALL
	lda #<ret
	sta :1
	lda #>ret
	sta :1+1
	jmp :2
ret
.endm

; WAITMS ms: busy-wait about that many milliseconds. Clobbers A/X/Y.
; delay counts X + 256*Y scan lines, two at a time: an even count (the inner brackets: MADS takes a/b*c as a/(b*c)).
.macro WAITMS
	ldx #<[[:1*157/20]*2]
	ldy #>[[:1*157/20]*2]
	NCALL RET2, delay
.endm

; WAITLN lines: busy-wait that many scan lines (a quiet the signals file
; gives: build/signals.asm's SG_SU_* counts, even). Clobbers A/X/Y.
.macro WAITLN
	ldx #<[:1]
	ldy #>[:1]
	NCALL RET2, delay
.endm

; BEEP n: one flash+beep from the tone table (T_* below), then 200 ms
; dark and silent.
.macro BEEP
	ldx #:1
	NCALL RET1, tone
.endm

; PRINT row, col, string
	icl 'boardid.asm'	; (BOARDID: the menu's name for the machine, board.asm's {off})
.macro PRINT
	lda #:1
	ldx #:2
	jsr at
	lda #<:3
	ldy #>:3
	jsr puts
.endm

C_FLASH	= C_RED+4	; fail flash: brighter than the steady fail color
C_GFLASH = C_GREEN+4

; The signals (the signal grammar's G11): build/signals.asm, made from
; src/common/signals.txt by tools/mksignals.py (build.py runs it first):
; the tone table's macros (report.asm's tt_*) and the alternates' flags,
; SG_<NAME>_V16 (1: this build takes v0.16's sound back, build.py's
; --signals v16 or --signal NAME=v16). Here, so every part of a one-load
; image sees the flags (NOTICE), not only the part with the table.
	icl '../../build/signals.asm'

; ROWCOL: each text row's background, 0-23 (ANTIC has one colour for all text: COLPF2). Around them 0s:
; $0380-$03BF, 64 bytes, is all that PAINT can read, whatever VCOUNT says (PAL's 0-155, a stuck one's 0-255),
; so a CPU stopped outside the rows, or a VCOUNT stuck there, leaves the text's background black.
; scr_on clears the 64, board.asm writes the 24, nothing else has a byte there: the OS's IOCBs 4 to 7 (no CIO here).
ROWCOL	= $0384
; PAINT: one scan line on, and COLPF2 is that line's row's. Every wait runs it (delay, vsync,
; waitrel), so the CPU does what a display list interrupt would, with no NMI to trust. After WSYNC
; the CPU goes on at cycle 105 and VCOUNT steps at 111: the read is at 112, the write at 13 of the
; new line (its first character at 24), also on a row's first line, which leaves the CPU about
; 10 cycles more. Uses A; Y = VCOUNT/4, C its bit 1. Outside the rows it reads 0.
; NOROWS (the long memory test, which has no line of the board): the scan line alone.
.macro PAINT
	sta WSYNC
	.ifndef NOROWS
	nop
	nop
	lda VCOUNT
	lsr
	lsr
	tay
	lda ROWCOL-4,y		; (row 0 is line 32, VCOUNT 16)
	sta COLPF2
	.endif
.endm

; Every program reads its inputs by INOK (vars.asm: each group only once
; its chip answered, a group held at the boot dropped; the flow-first plan's
; Task 17 on the cartridge, its Task 19 on the tapes and disks), its tests
; say NOT TESTED with their part out and end by an input the fault leaves
; (Task 18). (INOKS, where a comment names it: the switch this was while the
; images with no room, NOINOK, kept v0.16's raw reads; the last of them
; went in parts with the three-ways plan's Task 8, and the switch with it.)

; The prompts' kinds (report.asm's rdfn, X; its keys in rf_k0-rf_k3,
; A's bits 0-3 as the three-ways plan's spec maps them; $FF none).
KD_NONE	= 0		; no key: test 2's end (the keyboard under test), waitrel,
			; delay's latch (0: delay's X is 0 there, and rdfn keeps X)
KD_GO	= 1		; a result that goes on (hold), the RAM test's and test
			; 1's count's skip, test 5's check or skip, the long
			; test's stop: SPACE, T, F, S
KD_END	= 2		; an end (no CONTVEC): R (the test again), T, F
KD_YN	= 3		; a question: Y, N
KD_RUN	= 4		; the menu's run, test 3's go on or skip: SPACE, X

; The stick's directions in the hint rows (the three-ways plan's spec: the
; font's own arrows): the OS's font and the copy of the suite's the
; cartridge's system banks show (tomenu) have them at internal $5C-$5F (the
; keyboard test's -, =, +, * keys: up, down, left, right). (Bank 0's font
; in ROM has them at SFONTX, $40-$43: tape1's ARB.)
	.ifdef OWNFONT		; (the cartridge's long memory test: its image's font has them
AR_UP	= $40			; right after its 64 characters, as bank 0's: tape2's MFONT)
	.else
AR_UP	= $5C
	.endif
AR_DN	= AR_UP+1
AR_LT	= AR_UP+2
AR_RT	= AR_UP+3

; Tone table (report.asm): frequency, flash color, length, the pause after.
T_ALONG	= 0		; group A: long, red
T_BSHORT = 1		; group B: short, red
T_END	= 2		; end of list, the closer: low, very long (1.2 s), red
T_J1	= 3		; pass: the charge, G4 C5 E5 G5, green
T_J4	= 6
T_GBEEP	= 7		; pass: one short high beep per bank, a green flash
T_DM1	= 8		; fail: impending doom, C4 C4 F#3 (the tritone, the
T_DM3	= 10		; devil's interval), dun dun DUNNN, then 1.4 s quiet
T_RLONG	= 11		; the ROM test's group A and B, lower than the RAM's,
T_RSHORT = 12		; so the two can be told apart by ear
T_N1	= 13		; the notice, "not complete": long, short, long at one
T_N3	= 15		; pitch, level, yellow (report.asm's RPNOTE)
T_MK1	= 16		; the marker, "a chip, not RAM": two blips, before a
			; chip's or test 1's code (report.asm's RPMARK; after
			; the notice's kinds: those that hold their colour)

; NOTICE: "not complete": no fault was found, but not every test ran or a
; part went unchecked (system/common.asm's partial, stage 2's notdone). The
; controls armed (report.asm's arm), the border steady yellow, and the
; notice: long, short, long at one level pitch, then 1.4 s quiet (the tone
; table's T_N1 to T_N3: it must have them, report.asm's RPNOTE). In v0.16
; it was the start-up chirp, which now says only "alive" (boot.asm); that
; chirp plays here still where the image has no room for the notice
; (NONOTE, build.py) or the build takes it back (signals.txt's
; notcomplete.v16: SG_NOTCOMPLETE_V16), byte for byte v0.16's. Each user
; keeps its own wait after it. Clobbers A, X, Y. NOTICET: the same, not
; armed: the cartridge's partial plays it again each round it counts to
; going on by itself (NOIN: the flow-first plan's Task 18, Task 17's M6).
.macro NOTICE
	jsr arm
	NOTICET
.endm
.macro NOTICET
	lda #C_YELLOW
	sta COLBK
	.if [.def NONOTE] .or [SG_NOTCOMPLETE_V16<>0]
	lda #AUD_ON		; the start-up chirp: a rising sweep
	sta AUDC1
	ldx #80
nt_st	stx AUDF1
	ldy #40
nt_ln	sta WSYNC
	dey
	bne nt_ln
	dex
	cpx #20
	bne nt_st
	lda #AUD_OFF
	sta AUDC1
	.else
	ldx #T_N1
nt_lp
	NCALL RET1, tone
	ldx TCUR		; (tone keeps its kind there)
	inx
	cpx #T_N3+1
	bne nt_lp
	.endif
.endm

C_TEXTBG = $00		; text area background (COLPF2); the border keeps the status color
C_TEXTLUM = $0C		; text luminance (COLPF1)
SCRDL	= $3C0		; display list offset in the 1K screen block

; The suite's own font on the cartridge (tools/mkfont.py; screen.asm): in
; bank 0 at SFONT, characters 0-63, 1K-aligned for CHBASE; there too, at
; SFONTX, its other characters (the keyboard test's arrows, $5C-$5F, then
; its bar, $7C) for the copy in RAM the system banks show (tomenu, fontpg).
SFONT	= $BC00
SFONTX	= SFONT+$200
