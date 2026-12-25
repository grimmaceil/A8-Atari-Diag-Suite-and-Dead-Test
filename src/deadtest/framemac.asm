; The standalone's frame kernel's row macros (frame.asm is the kernel itself). Its waits are
; uncounted: its 8K has no room for the count, five bytes a row (the cartridge's: waits.asm).

; WAITROW r: to the start of row r's first scan line (WAITLAST r, then a
; line sync). Uses A and X.
.macro WAITROW
	WAITLAST :1
	sta WSYNC
.endm

; WAITLAST r: to the last scan line of the row before row r: VCOUNT 15+4r
; is that row's last two lines, then a line sync. A row whose colour goes in X works it out after
; this, in that last line, then a line sync and stx COLPF2. Uses A and X.
.macro WAITLAST
	lda #15+4*:1
	cmp VCOUNT
	bne *-3
	sta WSYNC
.endm

; WAITVC v: to VCOUNT v, from anywhere in the frame. Uses A.
.macro WAITVC
	lda #:1
	cmp VCOUNT
	bne *-3
.endm

; SETDL frag: ANTIC's next row from this fragment.
.macro SETDL
	lda #<:1
	sta DLISTL
	lda #>:1
	sta DLISTH
.endm

; PLAIN r, next: row r black, no box; row r+1 from fragment next.
.macro PLAIN
	WAITROW :1
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	SETDL :2
.endm

; FLAG r, ctl, next0, next1: row r black; row r+1 by bit 0 of ctl
; (PACTL: zero page, PBCTL: stack).
.macro FLAG
	WAITROW :1
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	lda :2
	and #1
	bne @+
	SETDL :3
	jmp @+1
@	SETDL :4
@
.endm

; FLAGROW r, ctl, next...: row r green or red by bit 0 of ctl.
.macro FLAGCOL
	ldx #C_GREEN
	lda :1
	and #1
	beq @+
	ldx #C_RED
@
.endm

; MASKCOL: X = the row's colour from the mask in A: 0 green, $FF :1 (red
; for bank 1, C_NONE above it), else red.
.macro MASKCOL
	ldx #C_GREEN
	cmp #0
	beq @+1
	ldx #:1
	cmp #$FF
	beq @+1
@	ldx #C_RED
@
.endm

; PICK3: row's fragment from the mask in A: OK, BAD, NONE.
.macro PICK3
	cmp #0
	bne @+
	SETDL :1
	jmp @+2
@	cmp #$FF
	bne @+
	SETDL :3
	jmp @+1
@	SETDL :2
@
.endm

; The store: the RAM test's results (stageb.asm). Every reader takes a
; bank's mask by these, not by the register's name:
; B1MASK: bank 1's mask in A (and Z, N).
.macro B1MASK
	lda DDRA
.endm

; B2MASK: bank 2's mask in A (and Z, N).
.macro B2MASK
	lda DDRB
.endm

; B3MASK: bank 3's mask in A (and Z, N). Uses X.
.macro B3MASK
	tsx
	txa
.endm

; ISFAULT target: to target (a jmp away) on any fault: bank 1 not all
; good, bank 2 or 3 neither good nor empty. Uses A and X.
.macro ISFAULT
	B1MASK
	bne @+2
	B2MASK
	beq @+
	cmp #$FF
	bne @+2
@	B3MASK
	beq @+
	cmp #$FF
	bne @+1
@
	jmp @+1
@	jmp :1
@
.endm

; The three ways (ruling R-3W, Mike, 2026-12-19: "only map one key, one
; console key and one joy for each function"): no other input acts:
;   the code again              T       SELECT   down
;   the screen off while held   F       OPTION   up
; show.asm's tick makes one byte of them, the functions' lines, in
; port A's own form (0: down; both sticks' bits): bits 1 and 5
; the code again, 0 and 4 the screen off (3 and 7 are go on's, which never looks here). Both act
; on a fresh press only: Y bit 6, set when none of their lines is down.

; FNTABS: the tables, as fnk FNTABS (a macro's own labels stay inside it): fnk, a key's
; function's lines by KFN's X (none, SPACE, T, F); after it fnc, the console
; keys' by CONSOL's value (bits 0-2: 0 down; bit 3, the speaker's, either
; way: GTIA's high four read 0): START right's lines, SELECT down's, OPTION
; up's.
.macro FNTABS
	dta $FF,$77,$DD,$EE
	dta $44,$CC,$66,$EE,$55,$DD,$77,$FF,$44,$CC,$66,$EE,$55,$DD,$77,$FF
.endm

; KFN: X = the function of the key that is down (fnk's index): 1 SPACE (go
; on), 2 T (the code again), 3 F (the screen off); none down, or any other
; key: X as it came, 0. KBCODE's bits 6 and 7 (SHIFT, CONTROL) are left out,
; as the suite's readers leave them (SHIFT + SPACE is SPACE; alone they are
; no key: SKSTAT bit 2 stays up). Only after P_POKEYQ passed at this frame.
; Uses A; C and V kept (EOR, no CMP: the callers carry what
; they found there).
.macro KFN
	lda SKSTAT		; a key down (bit 2 at 0)
	and #4
	bne kf_x
	lda KBCODE		; which
	and #$3F
	inx
	eor #$21		; SPACE
	beq kf_x
	inx
	eor #$21^$2D		; T
	beq kf_x
	inx
	eor #$2D^$38		; F
	beq kf_x
	ldx #0			; (another: no function)
kf_x
.endm
