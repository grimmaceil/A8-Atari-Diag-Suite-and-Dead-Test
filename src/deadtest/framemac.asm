; The frame kernel's row macros, shared by the dead test's display banks (frame.asm
; is the kernel itself). A bank includes this file before any code that uses
; them, and frame.asm where the kernel goes.

; Every wait is counted: a VCOUNT that never reads what a wait looks for
; (an ANTIC partly dead) never stops the frame, so the round goes on. The
; frame is drawn wrong then, and ANTIC's own line says why. (The
; standalone keeps its waits uncounted: its 8K has no room for the count,
; five bytes a row.)

; WAITROW r: to the start of row r's first scan line (WAITLAST r, then a
; line sync). Uses A and X.
.macro WAITROW
	WAITLAST :1
	sta WSYNC
.endm

; WAITLAST r: to the last scan line of the row before row r: VCOUNT 15+4r
; is that row's last two lines, then a line sync. VCOUNT's tries are
; counted in X: 256 (about 25 lines with the screen off, 40 with it on; a
; row is 8), then on. A row whose colour goes in X works it out after
; this, in that last line, then a line sync and stx COLPF2. Uses A and X.
.macro WAITLAST
	.ifdef STANDALONE
	lda #15+4*:1
	cmp VCOUNT
	bne *-3
	.else
	ldx #0
	lda #15+4*:1
wl_t	cmp VCOUNT
	beq wl_x
	dex
	bne wl_t
wl_x
	.endif
	sta WSYNC
.endm

; WAITVC v: to VCOUNT v, from anywhere in the frame: read at once, then
; every second line (each value once, as romid/chips.asm's VTRY reads it),
; 256 tries (510 lines: a PAL frame is 312), then on. Uses A and X.
.macro WAITVC
	.ifdef STANDALONE
	lda #:1
	cmp VCOUNT
	bne *-3
	.else
	lda #:1
	ldx #0			; (Z set: the first read at once)
	beq wv_r
wv_t	sta WSYNC
	sta WSYNC
wv_r	cmp VCOUNT
	beq wv_x
	dex
	bne wv_t
wv_x
	.endif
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

; The store: the RAM test's results (stageb.asm; the flow-first plan's
; call C1, Task 4): bank 1's bad bits in S, with zero page and the stack
; inside them; bank 2's in DDRB; bank 3's in DDRA ($FF: no RAM there);
; PACTL bit 0 zero page bad, PBCTL bit 0 the stack bad. So the gate that
; lets the RAM go on (RAMOK) reads no PIA. The standalone keeps its own
; order (bank 1 in DDRA, bank 3 in S: its md5). Every reader takes a
; bank's mask by these, not by the register's name:
; B1MASK: bank 1's mask in A (and Z, N). Uses X (S through it).
.macro B1MASK
	.ifdef STANDALONE
	lda DDRA
	.else
	tsx
	txa
	.endif
.endm

; B2MASK: bank 2's mask in A (and Z, N).
.macro B2MASK
	lda DDRB
.endm

; B3MASK: bank 3's mask in A (and Z, N). The standalone's uses X.
.macro B3MASK
	.ifdef STANDALONE
	tsx
	txa
	.else
	lda DDRA
	.endif
.endm

; ISFAULT target: to target (a jmp away) on any fault: bank 1 not all
; good, bank 2 or 3 neither good nor empty, or (stage A's R_ROMBAD) an OS
; chip unknown or not there. Uses A and X.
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
	.ifdef STANDALONE
	jmp @+1
	.else
	lda $0400+$413		; the RAM passed, so stage A ran from $0400: an
	beq @+1			; OS chip unknown or not there (R_ROMBAD)
	.endif
@	jmp :1
@
.endm

; RAMOK target: to target (a jmp away) when the RAM passed: bank 1 good,
; zero page and the stack with it (S 0: they are inside bank 1's mask).
; It reads no PIA (call C1): once the RAM test has set S, a PIA that goes
; bad can neither open the gate nor shut it. Uses X.
.macro RAMOK
	.ifdef STANDALONE	; (it never goes on, and has no room: always "ok")
	jmp :1
	.else
	tsx
	bne @+
	jmp :1
@
	.endif
.endm

; ANYKEY target: to target (a jmp away) when a key is down: a keyboard key,
; START or a joystick button. SELECT and OPTION are not (they have their
; own jobs). Uses A.
.macro ANYKEY
	lda SKSTAT
	and #4
	beq @+
	lda CONSOL
	and #1
	beq @+
	lda TRIG0
	bne @+1
@	jmp :1
@
.endm

; DIGIT: A (0-15) as a hex digit's screen code ('0' $10, 'A' $21).
.macro DIGIT
	cmp #10
	bcc *+4
	adc #6
	adc #$10
.endm

; HEX2 addr: A as two digits at addr (the second's byte holds A meanwhile).
.macro HEX2
	sta :1+1
	lsr
	lsr
	lsr
	lsr
	DIGIT
	sta :1
	lda :1+1
	and #$0F
	DIGIT
	sta :1+1
.endm

; LIVEB base: the live input row's numbers in the work page at base (stage
; A left the row's text at base+160): KBCODE (the last key), the console
; keys (0 = pressed, bits 0-2), the sticks (PORTA: 0 = pressed).
.macro LIVEB
	lda KBCODE
	HEX2 :1+160+12
	lda CONSOL
	and #7
	ora #$10
	sta :1+160+23
	lda PACTL
	ora #4
	sta PACTL
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	txa
	HEX2 :1+160+34
.endm

; LIVE: LIVEB for the first good bank's page; with none, nothing.
.macro LIVE
	B1MASK
	bne @+
	LIVEB $0400
	jmp @+2
@	B2MASK
	bne @+
	LIVEB $4000
	jmp @+1
@	B3MASK
	bne @+
	LIVEB $8000
@
.endm
