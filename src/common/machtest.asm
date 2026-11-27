; MACHTEST: the machine, an XL/XE or a 400/800, told by what an XL/XE
; is: PORTB bit 0 switches its OS ROM out (the coordinator's ruling R11,
; 2026-11-27). Not by what $C000 reads: a 400/800 with a chip in the
; math socket answers there with steady ROM, and an XL/XE with a flaky OS
; bit reads unsteady; each was taken for the other that way.
;   1. PB0 = 0. If MT_N bytes at MT_AT, ROM in every listed OS (none of
;      src/common/roms.txt's images is all $FF or one value there), each
;      read back $55 and then $AA as written: RAM under the OS, an XL/XE.
;      (A ROM byte can't read back both, flaky or not.)
;   2. Else, if with PB0 = 0 every one reads $FF, twice (an XL/XE's pull-
;      ups, nothing under the OS: a 600XL with 16K), and with PB0 = 1 not
;      all of them do: an XL/XE.
;   3. Else a 400/800: its PB0 switches no memory.
; PB0 is back to 1 at once, either way.
; Needs: interrupts off; port B's output register selected (PBCTL bit 2
; = 1), its latch $FF and DDRB $FF (all outputs: the caller sets them and
; puts DDRB back after). Uses A, X and Y only: no stack, no zero page, no
; RAM but the bytes under an XL/XE's OS it tests (left $AA). Returns A =
; $FF (Z clear) for an XL/XE, A = 0 (Z set) for a 400/800, PORTB $FF.
; Used by boot.asm's entry (the cartridge) and stage A's rstart
; (deadtest/ramcode.asm), so the dead test and the suite agree.
MT_AT	= $F000
MT_N	= 16

.macro MACHTEST
	lda #$FE		; PB0 = 0: an XL/XE's OS ROM out
	sta PORTB
	ldx #MT_N-1
mt_w	lda #$55		; 1. each byte takes $55, then $AA
	sta MT_AT,x
	cmp MT_AT,x
	bne mt_e
	lda #$AA
	sta MT_AT,x
	cmp MT_AT,x
	bne mt_e
	dex
	bpl mt_w
	bmi mt_xl		; (always) RAM under the OS
mt_e	ldx #MT_N-1		; 2. nothing there: $FF, twice, in every byte
mt_f	lda MT_AT,x
	and MT_AT,x
	cmp #$FF
	bne mt_8
	dex
	bpl mt_f
	lda #$FF		; the OS back in: not every byte $FF
	sta PORTB
	ldx #MT_N-1
mt_r	lda MT_AT,x
	cmp #$FF
	bne mt_xl
	dex
	bpl mt_r
mt_8	lda #$FF		; 3. a 400/800 (the OS back in)
	sta PORTB
	lda #0
	beq mt_x		; (always)
mt_xl	lda #$FF		; an XL/XE (the OS back in)
	sta PORTB
mt_x
.endm
