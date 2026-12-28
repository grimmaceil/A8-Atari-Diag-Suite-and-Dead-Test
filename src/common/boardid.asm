; BOARDID: the board that the machine is (rows.txt's [boards]: Mike, 2026-12-28), by reads alone: $D380-$D3FF is
; such a board's set-up and is never written. An Incognito's logic drives two bytes there always, locked or
; not (the fault core's incognito.vhd, q): $D383 the cold flag, EXTSEL, the loader, then 00001, its number;
; $D384 1, m36, 0, Colleen, 0000. A stock machine has the PIA again at both: PBCTL, which this program leaves at
; $3C or $38 (a PIA that reads xxx00001 there by itself proves nothing: the second look), and port A or its
; direction register. With no PIA the bus: $D3, or an XL's $FF.
; A = 0 and Z: none. Else C is set and A = $80, an Incognito in its XL/XE map, or $90, in an 800's. Uses A.
.macro BOARDID
	lda $D383
	and #$1F
	cmp #1
	bne bi_n
	lda $D303
	and #$1F
	cmp #1
	beq bi_n
	lda $D384
	and #$BF
	cmp #$80
	beq bi_x
	cmp #$90
	beq bi_x
bi_n	lda #0
bi_x	ora #0			; (Z by A: a match came here with its compare's)
.endm
