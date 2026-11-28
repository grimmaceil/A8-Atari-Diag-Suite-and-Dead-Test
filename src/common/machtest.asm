; MACHTEST: the machine, an XL/XE or a 400/800, told by what an XL/XE
; is: PORTB bit 0 switches its OS ROM out (the coordinator's ruling R11,
; 2026-11-27). Not by what $C000 reads: a 400/800 with a chip in the
; math socket answers there with steady ROM, and an XL/XE with a flaky OS
; bit reads unsteady; each was taken for the other that way.
;   1. PB0 = 0. 16 bytes under it (ruling R13): $55 written, read (r1),
;      $AA written, read (r2). A byte whose r1 EOR r2 has 6 bits or more
;      set is like RAM; 12 or more of the 16: RAM under the OS, an XL/XE.
;      A ROM reads the same twice (0 bits; a flaky one 1 or 2), and a
;      400/800's PB0 switches nothing, so neither passes; one dead RAM
;      chip of an XL's 64K, a bit stuck in every byte, still does. The
;      bytes: $F000 + the byte's number + 16 times the misses so far (the
;      count rides in Y with the number: no other register is free; at
;      most $F04F, ROM in every listed OS).
;   2. Else, if with PB0 = 0 the MT_N bytes at MT_AT (none of
;      src/common/roms.txt's images is all $FF there) each read $FF,
;      twice (an XL/XE's pull-ups, nothing under the OS: a 600XL with
;      16K), and with PB0 = 1 not all of them do: an XL/XE.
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
	ldy #0			; 1. Y: 16 x the misses + the byte's number
mt_w	lda #$55
	sta MT_AT,y
	ldx MT_AT,y		; r1
	lda #$AA
	sta MT_AT,y
	txa
	eor MT_AT,y		; r1 EOR r2
	ldx #$FF		; its bits set, in X
mt_p	inx
mt_s	asl
	bcs mt_p
	bne mt_s
	cpx #6
	bcs mt_ok		; like RAM
	tya			; a miss (C clear)
	adc #$10
	tay
	cmp #$50		; 5 misses: not 12 of 16
	bcs mt_e
mt_ok	iny			; the next byte
	tya
	and #$0F
	bne mt_w
	beq mt_xl		; 16 bytes, 4 misses at most: RAM under the OS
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
