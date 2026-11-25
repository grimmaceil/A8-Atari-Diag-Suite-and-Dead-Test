; The frame kernel's row macros, shared by the dead test's display banks (frame.asm
; is the kernel itself). A bank includes this file before any code that uses
; them, and frame.asm where the kernel goes.

; WAITROW r: to the start of row r's first scan line: VCOUNT 15+4r is the
; row before's last two lines; then two line syncs.
.macro WAITROW
	lda #15+4*:1
	cmp VCOUNT
	bne *-3
	sta WSYNC
	sta WSYNC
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

; ISFAULT target: to target (a jmp away) on any fault: bank 1 not all
; good, bank 2 or 3 neither good nor empty, or (stage A's R_ROMBAD) an OS
; chip unknown or not there. Uses A and X.
.macro ISFAULT
	lda DDRA
	bne @+2
	lda DDRB
	beq @+
	cmp #$FF
	bne @+2
@	tsx
	txa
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
; zero page and the stack good (DDRA 0, PACTL bit 0 and PBCTL bit 0 clear).
; Uses A.
.macro RAMOK
	.ifdef STANDALONE	; (it never goes on, and has no room: always "ok")
	jmp :1
	.else
	lda DDRA
	bne @+
	lda PACTL
	and #1
	bne @+
	lda PBCTL
	and #1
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
	lda DDRA
	bne @+
	LIVEB $0400
	jmp @+2
@	lda DDRB
	bne @+
	LIVEB $4000
	jmp @+1
@	tsx
	txa
	bne @+
	LIVEB $8000
@
.endm
