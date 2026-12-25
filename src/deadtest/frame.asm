; The frame kernel (the standalone's): one frame of the
; results screen (frame .. djvb), ending in a jump to rdisp. It uses A and X
; (and the V flag: the verdict's colour across its wait) only; Y is passed
; through to rdisp. The including bank defines rdisp, C_NONE (the colour of a bank with no
; RAM), scr (the title row's screen memory) and the text fragments DT_*. It reads the RAM
; test's results: framemac.asm's B1MASK-B3MASK and the control registers' bit 0s.
; From the vertical blank (VCOUNT
; 124, line 248): the top fragment (blank lines and the title), then each
; row. A row whose colour goes in X
; works it out after its wait (WAITLAST), in the row before's last line.
frame	WAITVC 124
	SETDL dtop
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
fr_b1
	PICK3 DT_B1_OK,DT_B1_BAD,DT_B1_NONE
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
	WAITROW 8		; row 8
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 9		; row 9
	lda #0
	sta COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 10		; row 10
	lda #0
	sta COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 11		; row 11
	lda #0
	sta COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 12		; row 12
	lda #0
	sta COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 13		; row 13
	lda #0
	sta COLPF2
	sta WSYNC
	SETDL DT_BLANK
	PLAIN 14,DT_BLANK
	PLAIN 15,DT_BLANK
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
	bvc fr_v
fr_vf
	SETDL DT_VERDICT_FAULT
	bit dtop		; (set: dtop's first byte, $70, has bit 6 set)
fr_v	WAITLAST 20		; row 20: the verdict
	ldx #C_GREEN
	bvc @+
	ldx #C_RED
@	sta WSYNC
	stx COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 21		; row 21, then the keys: on a fault
	lda #0
	sta COLPF2
	sta WSYNC
	ISFAULT fr_kf
	SETDL DT_BLANK
	jmp fr_k
fr_kf
	SETDL DT_KEYS
fr_k
	PLAIN 22,DT_BLANK
	PLAIN 23,djvb		; then the jump back to the top
	jmp rdisp

dtop	dta $70,$70,$70,$42,a(scr)	; blank lines and the title
djvb	dta $41,a(dtop)
