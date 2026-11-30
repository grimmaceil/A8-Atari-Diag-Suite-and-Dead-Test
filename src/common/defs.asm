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
; delay counts X + 256*(Y-1) scanlines, so Y is the scanline count
; rounded up to whole pages.
.macro WAITMS
	ldx #<[:1*157/10]
	ldy #>[:1*157/10+255]
	NCALL RET2, delay
.endm

; BEEP n: one flash+beep from the tone table (T_* below), then 200 ms
; dark and silent.
.macro BEEP
	ldx #:1
	NCALL RET1, tone
.endm

; PRINT row, col, string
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

; NOTICE: "not complete": no fault was found, but not every test ran or a
; part went unchecked (system/common.asm's partial, stage 2's notdone). The
; controls armed (report.asm's arm), the border steady yellow, and the
; notice: long, short, long at one level pitch, then 1.4 s quiet (the tone
; table's T_N1 to T_N3: it must have them, report.asm's RPNOTE). In v0.16
; it was the start-up chirp, which now says only "alive" (boot.asm). Each
; user keeps its own wait after it. Clobbers A, X, Y.
.macro NOTICE
	jsr arm
	lda #C_YELLOW
	sta COLBK
	ldx #T_N1
nt_lp
	NCALL RET1, tone
	ldx TCUR		; (tone keeps its kind there)
	inx
	cpx #T_N3+1
	bne nt_lp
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
