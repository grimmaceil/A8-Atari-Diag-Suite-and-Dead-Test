; The frame kernel, shared by the dead test's display banks: one frame of the
; results screen (frame .. djvb), ending in a jump to rdisp. It uses A and X
; only; Y is passed through to rdisp (the including bank's state, and ROW9 may
; read it).
;
; Include order: icl 'framemac.asm' before any macro use, and icl 'frame.asm'
; where the kernel goes in the bank.
;
; The including bank defines:
;   rdisp   a label: where the frame ends (the show bank's tick).
;   ROW9    a macro, needed only when STANDALONE is not defined: sets
;           DLISTL/DLISTH for row 9 and ends by jumping to fr_o9 (row 9's
;           line is set) or to fr_n9 (a blank row 9).
;   C_NONE  the colour of a bank with no RAM (C_GREEN and C_RED come from
;           the common defs).
;   scr     the title row's screen memory (dtop points at it).
;   DT_*    the text fragments: DT_BLANK, DT_ZP_OK/BAD, DT_STACK_OK/BAD,
;           DT_B1_OK/BAD/NONE/OK8, DT_B2_*, DT_B3_*, DT_VERDICT_PASS/FAULT,
;           DT_KEYS, DT_KEYS_NORAM and (not STANDALONE) DT_NEEDRAM, row
;           12's with no RAM: show.asm and romid/turn.asm make it DT_BLANK.
; It reads the RAM test's results (DDRA, DDRB and the stack pointer as S) and,
; when STANDALONE is not defined, stage A's lines in the work page at $0400,
; $4000 or $8000 (OSROW).

; OSROW off, done: rows 9-11 with a good page: the line stage A left at
; B+off (B: the first good bank's); with none, on past it.
.macro OSROW
	lda DDRA
	bne @+
	SETDL [$0400+:1]
	jmp :2
@	lda DDRB
	bne @+
	SETDL [$4000+:1]
	jmp :2
@	tsx
	txa
	bne @+
	SETDL [$8000+:1]
	jmp :2
@
.endm

; frame: one frame of the results screen. From the vertical blank: the
; top fragment (blank lines and the title), then each row.
frame	lda #124
	cmp VCOUNT
	bne *-3
	SETDL dtop
	PLAIN 0,DT_BLANK
	FLAG 1,PACTL,DT_ZP_OK,DT_ZP_BAD
	FLAGCOL PACTL		; row 2: zero page
	WAITROW 2
	stx COLPF2
	sta WSYNC
	lda PBCTL
	and #1
	bne @+
	SETDL DT_STACK_OK
	jmp @+1
@	SETDL DT_STACK_BAD
@	FLAGCOL PBCTL		; row 3: the stack page
	WAITROW 3
	stx COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 4		; row 4, then bank 1's line
	lda #0
	sta COLPF2
	sta WSYNC
	lda DDRA		; (good, and $3F00 doesn't keep what's written:
	bne fr_b1		; an 8K machine, $0000-$1FFF: main.asm's sbdone)
	lda #$55
	sta $3F00
	cmp $3F00
	bne fr_b18
	lda #$AA
	sta $3F00
	cmp $3F00
	bne fr_b18
	lda #0
fr_b1	PICK3 DT_B1_OK,DT_B1_BAD,DT_B1_NONE
	jmp fr_b1x
fr_b18	SETDL DT_B1_OK8
fr_b1x	lda DDRA		; row 5: bank 1
	MASKCOL C_RED
	WAITROW 5
	stx COLPF2
	lda DDRA
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	lda DDRB
	PICK3 DT_B2_OK,DT_B2_BAD,DT_B2_NONE
	lda DDRB		; row 6: bank 2
	MASKCOL C_NONE
	WAITROW 6
	stx COLPF2
	lda DDRB
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	tsx
	txa
	PICK3 DT_B3_OK,DT_B3_BAD,DT_B3_NONE
	tsx			; row 7: bank 3
	txa
	MASKCOL C_NONE
	WAITROW 7
	stx COLPF2
	tsx
	txa
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 8		; row 8, then the first OS row
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	.ifndef STANDALONE
	ROW9
	.endif
fr_n9	SETDL DT_BLANK
fr_o9	WAITROW 9		; row 9, then the second
	lda #0
	sta COLPF2
	sta WSYNC
	.ifndef STANDALONE
	OSROW $3C4,fr_o10
	.endif
	SETDL DT_BLANK
fr_o10	WAITROW 10		; row 10, then the third
	lda #0
	sta COLPF2
	sta WSYNC
	.ifndef STANDALONE
	OSROW $3C8,fr_o11
	.endif
	SETDL DT_BLANK
fr_o11	WAITROW 11		; row 11, then the other chips' line (row 12)
	lda #0
	sta COLPF2
	sta WSYNC
	.ifndef STANDALONE
	OSROW $3CC,fr_o12
	SETDL DT_NEEDRAM	; (no RAM: blank, the ROM phase has their turns)
	.else
	SETDL DT_BLANK
	.endif
fr_o12	WAITROW 12		; row 12, then the live input row (13)
	lda #0
	sta COLPF2
	sta WSYNC
	.ifndef STANDALONE
	OSROW $3D0,fr_o13
	.endif
	SETDL DT_BLANK
fr_o13	WAITROW 13		; row 13, then what ANTIC and GTIA measured (14)
	lda #0
	sta COLPF2
	sta WSYNC
	.ifndef STANDALONE
	OSROW $3D4,fr_o14
	.endif
	SETDL DT_BLANK
fr_o14	PLAIN 14,DT_BLANK
	PLAIN 15,DT_BLANK
	PLAIN 16,DT_BLANK
	PLAIN 17,DT_BLANK
	PLAIN 18,DT_BLANK
	WAITROW 19		; row 19, then the verdict's line
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	ISFAULT fr_vf
	SETDL DT_VERDICT_PASS
	ldx #C_GREEN
	jmp fr_v
fr_vf	SETDL DT_VERDICT_FAULT
	ldx #C_RED
fr_v	WAITROW 20		; row 20: the verdict
	stx COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 21		; row 21, then the keys on a fault
	lda #0
	sta COLPF2
	sta WSYNC
	ISFAULT fr_kf
	SETDL DT_BLANK
	jmp fr_k
fr_kf
	.ifndef STANDALONE
	RAMOK fr_ko
	SETDL DT_KEYS_NORAM
	jmp fr_k
fr_ko
	.endif
	SETDL DT_KEYS
fr_k	PLAIN 22,DT_BLANK
	PLAIN 23,djvb		; then the jump back to the top
	jmp rdisp

dtop	dta $70,$70,$70,$42,a(scr)	; blank lines and the title
djvb	dta $41,a(dtop)
