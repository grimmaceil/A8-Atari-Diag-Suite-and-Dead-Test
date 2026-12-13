; The frame kernel, shared by the dead test's display banks: one frame of the
; results screen (frame .. djvb), ending in a jump to rdisp. It uses A and X
; (and the V flag: the verdict's colour across its wait) only; Y is passed
; through to rdisp (the including bank's state, and ROW9 may read it).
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
;           (not STANDALONE) DT_VERDICT_MANY (over-voltage: row 20),
;           DT_KEYS, DT_KEYS_NORAM, (not STANDALONE) DT_KEYS_B1 (row 22
;           with bank 1 bad and RAM somewhere) and DT_NEEDRAM, row
;           12's with no RAM: show.asm and romid/turn.asm make it DT_BLANK,
;           and (the show bank's only) DT_KEYS_PIA.
; It reads the RAM test's results (the store: framemac.asm's B1MASK-B3MASK
; and the control registers' bit 0s) and,
; when STANDALONE is not defined, stage A's lines in the work page at $0400,
; $4000 or $8000 (OSROW), and in the show bank its R_ROMBAD's PIA bit (row
; 22, with the RAM passed: the keys' row, on a fault and on a pass).

; OSROW off, done: rows 9-11 with a good page: the line stage A left at
; B+off (B: the first good bank's); with none, on past it.
.macro OSROW
	B1MASK
	bne @+
	SETDL [$0400+:1]
	jmp :2
@	B2MASK
	bne @+
	SETDL [$4000+:1]
	jmp :2
@	B3MASK
	bne @+
	SETDL [$8000+:1]
	jmp :2
@
.endm

; frame: one frame of the results screen. From the vertical blank (VCOUNT
; 124, line 248): the top fragment (blank lines and the title), then each
; row. Every wait is counted (framemac.asm). Row 0's WAITROW counts about
; 25 lines of tries, and from line 248 to row 0 is 44 lines (NTSC) or 94
; (PAL), so WAITVC takes it to line 16 first. A row whose colour goes in X
; works it out after its wait (WAITLAST), in the row before's last line.
frame	WAITVC 124
	SETDL dtop
	.ifndef STANDALONE
	WAITVC 8
	.endif
	PLAIN 0,DT_BLANK
	FLAG 1,PACTL,DT_ZP_OK,DT_ZP_BAD
	WAITLAST 2		; row 2: zero page
	FLAGCOL PACTL
	sta WSYNC
	stx COLPF2
	sta WSYNC
	lda PBCTL
	and #1
	bne @+
	SETDL DT_STACK_OK
	jmp @+1
@	SETDL DT_STACK_BAD
@	WAITLAST 3		; row 3: the stack page
	FLAGCOL PBCTL
	sta WSYNC
	stx COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 4		; row 4, then bank 1's line
	lda #0
	sta COLPF2
	sta WSYNC
	B1MASK			; (good, and $3F00 doesn't keep what's written:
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
fr_b1x	WAITLAST 5		; row 5: bank 1
	B1MASK
	MASKCOL C_RED
	sta WSYNC
	stx COLPF2
	B1MASK
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	B2MASK
	PICK3 DT_B2_OK,DT_B2_BAD,DT_B2_NONE
	WAITLAST 6		; row 6: bank 2
	B2MASK
	MASKCOL C_NONE
	sta WSYNC
	stx COLPF2
	B2MASK
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	B3MASK
	PICK3 DT_B3_OK,DT_B3_BAD,DT_B3_NONE
	WAITLAST 7		; row 7: bank 3
	B3MASK
	MASKCOL C_NONE
	sta WSYNC
	stx COLPF2
	B3MASK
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
	.ifndef STANDALONE
fr_o14	WAITROW 14		; row 14, then the detail row (15: POKEY's parts by
	lda #0			; name, chips.asm's line 6; blank with none: the
	sta COLPF2		; specific-diagnoses plan's Task D2)
	sta WSYNC
	OSROW $3D8,fr_o15
	SETDL DT_BLANK
fr_o15	PLAIN 15,DT_BLANK
	.else
fr_o14	PLAIN 14,DT_BLANK
	PLAIN 15,DT_BLANK
	.endif
	PLAIN 16,DT_BLANK
	PLAIN 17,DT_BLANK
	PLAIN 18,DT_BLANK
	WAITROW 19		; row 19, then the verdict's line
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	ISFAULT fr_vf		; the verdict in V across the wait (its tries are
	SETDL DT_VERDICT_PASS	; X's, and Y is the bank's): clear, a pass
	clv
	.ifdef STANDALONE
	bvc fr_v
	.else
	jmp fr_v		; (past OVERVOLT: out of a branch's reach)
	.endif
fr_vf
	.ifndef STANDALONE
; A fault: over-voltage first (framemac.asm's OVERVOLT, asked afresh every
; frame: nothing kept): two or more unrelated parts bad, and the verdict is
; DT_VERDICT_MANY, MANY FAULTS: CHECK THE POWER SUPPLY. (fr_ov: the show
; bank's show asks the same code before the tune, with Y = OV_ASK, a value
; no tune position has: its answer goes back to sh_ovn or sh_ovy. A turn's
; display bank has no such caller: its Y is its line's number.)
fr_ov	OVERVOLT fr_vm
	.ifndef RIDTURN
	cpy #OV_ASK
	bne fr_vn
	jmp sh_ovn
fr_vn
	.endif
	SETDL DT_VERDICT_FAULT
	jmp fr_vs
fr_vm
	.ifndef RIDTURN
	cpy #OV_ASK
	bne fr_vy
	jmp sh_ovy
fr_vy
	.endif
	SETDL DT_VERDICT_MANY
fr_vs
	.else
	SETDL DT_VERDICT_FAULT
	.endif
	bit dtop		; (set: dtop's first byte, $70, has bit 6 set)
fr_v	WAITLAST 20		; row 20: the verdict
	ldx #C_GREEN
	bvc @+
	ldx #C_RED
@	sta WSYNC
	stx COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 21		; row 21, then the keys: on a fault, and (not the
	lda #0			; standalone, whose pass never goes on) on a pass
	sta COLPF2		; too, which loops until a press (call C14: a pass
	sta WSYNC		; has the RAM passed, no PIA BAD: DT_KEYS)
	.ifdef STANDALONE
	ISFAULT fr_kf
	SETDL DT_BLANK
	jmp fr_k
fr_kf
	.endif
	.ifndef STANDALONE
; With the RAM failed (S not 0) nothing goes on, and the row says why (the
; specific-diagnoses plan's Task D4): DT_KEYS_NORAM only with no RAM
; anywhere, every bank's row NO RAM (S, DDRB and DDRA $FF, as rows 5-7 read
; them), else DT_KEYS_B1, bank 1 is why: under banks 2 and 3 OK, or with
; nothing above it (a 16K machine: RAM, but bank 1 bad), or bank 1 with
; none at all under RAM. Nothing kept: the store as rows 5-7 read it (with
; the PIA bad it reads what the PIA gives, and so does this), and only to
; pick between two lines that both say nothing goes on: no gate reads it.
	RAMOK fr_ko
	B1MASK
	cmp #$FF
	bne fr_kb
	B2MASK
	cmp #$FF
	bne fr_kb
	B3MASK
	cmp #$FF
	bne fr_kb
	SETDL DT_KEYS_NORAM
	jmp fr_k
fr_kb	SETDL DT_KEYS_B1
	jmp fr_k
fr_ko
	.ifndef RIDTURN		; (a turn's display bank: never the RAM passed)
	lda $0400+$413		; stage A's PIA BAD (R_ROMBAD bit 4; the RAM
	and #$10		; passed, so stage A ran from $0400): no key goes
	beq fr_kk		; on (handover's gate, FX2: until phase 1)
	SETDL DT_KEYS_PIA
	jmp fr_k
fr_kk
	.endif
	.endif
	SETDL DT_KEYS
fr_k	PLAIN 22,DT_BLANK
	PLAIN 23,djvb		; then the jump back to the top
	jmp rdisp

dtop	dta $70,$70,$70,$42,a(scr)	; blank lines and the title
djvb	dta $41,a(dtop)
