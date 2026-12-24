; A fault's phrase, picked from the results (spkf, spk_c; the flow-first
; plan's Task 13, ruling T11-5: a bank move, out of the show bank to give
; it room). Two banks include it: the speaker's second (spkbank2.asm,
; SPKBK2: the PIA-good round's, entered with A = SPK_PICK from the show
; bank's first pause, its sh_ovp and SPKBK's first pause, or by its own
; code's end with POKEY out; the screen off, as the console bank leaves it
; for the words) and the bad-PIA round's NOPIABK (show.asm with NOPIA: its
; own, as before). The code as it was in the show bank, moved unchanged.
; From either, spk_c: through the console bank to the show bank's spk_n
; (NOPIABK's with A = CB_NP). Before it the including bank has
; framemac.asm, kinds.asm's CRUMB_*, build/ridbanks.asm; after it
; build/speech.asm (ST_*, st_ram, st_none, st_unst, st_pok: emitted only
; where spkf is, build.py's speech_asm).

; LOWBIT: X = the lowest set bit's number in A (not 0).
.macro LOWBIT
	ldx #0
@	lsr
	bcs @+
	inx
	bne @-
@
.endm

spkf	lda #CRUMB_POKEY	; the words' crumb, from the phrase's start (the
	sta COLBK		; flow-first plan's Task 3; spdone puts the status
	.ifdef NOPIA		; back)
; The bad-PIA round's phrase (the flow-first plan's Task 8): bank 1 not
; proved (S not 0): "bank 1 bad" (ST_B1NP: sbns found a byte wrong, not
; which; never "no ram", Task 6's review M6); else stage A's other part's
; as below (sf_r), and with the PIA the only part bad "pia bad" (sf_i:
; ST_PIA, the show bank's nodes, played by NOPIABK behind its mark as any
; other part's; task AT1, ruling T12-6: the round's results were silent, the
; PIA named only by its turn, the round's last, 40 s on), then the ROM phase
; (NOPIABK's spdone).
	B1MASK
	beq sf_r
	ldy #ST_B1NP
	jmp spk_c
	.else
	lda PACTL
	and #$FD
	sta PACTL
	.ifdef ROMID		; the flag won't clear (no PIA: PACTL reads the
	lda PACTL		; floating bus) and bank 1 is not proved: spk_n
	and #2			; would take this phrase's nodes for the ROM
	beq sf_c		; phase's (its rule since task AT1: the flag and
	B1MASK			; bank 1's mask alone). No phrase then: node 1,
	beq sf_c		; which there starts the ROM phase from its first turn
	ldy #1
	jmp spk_c
sf_c
	.endif
	tya
	bpl sf_0
	lda PACTL		; (bit 7 is only set with the RAM passed: with it
	ora #2			; failed, bit 1 stays clear: the ROM phase's flag)
	sta PACTL
sf_0	B1MASK			; bank 1: no RAM, zero page, the stack, a bit
	beq sf_2
	cmp #$FF
	bne sf_1
	ldy st_none
	jmp spk_c
sf_1	lda PACTL
	and #1
	beq sf_1s
	ldy #ST_ZP
	jmp spk_c
sf_1s	lda PBCTL
	and #1
	beq sf_1b
	ldy #ST_STACK
	jmp spk_c
sf_1b	B1MASK
	LOWBIT
	ldy st_ram,x
	jmp spk_c
sf_2	B2MASK			; bank 2's lowest bit
	beq sf_3
	cmp #$FF
	beq sf_3
	LOWBIT
	ldy st_ram+8,x
	jmp spk_c
sf_3	B3MASK			; bank 3's
	beq sf_r
	cmp #$FF
	beq sf_r
	LOWBIT
	ldy st_ram+16,x
	jmp spk_c
	.endif
sf_r	lda $0400+$413		; the RAM is fine: stage A's (R_ROMBAD)
	lsr
	bcc sf_a
	ldx $0400+$42C		; an OS chip unstable (FX7): its part's letter,
	bmi sf_rn		; then "unstable" (stage A's R_UNST: 0-3 for C to
	ldy st_unst,x		; F, $FF none)
	jmp spk_c
sf_rn	lda $0400+$410		; an OS chip: not there, or bad
	cmp #$FE
	beq sf_nt
	lda $0400+$411
	cmp #$FE
	beq sf_nt
	lda $0400+$412
	cmp #$FE
	beq sf_nt
	ldy #ST_ROM
	jmp spk_c
sf_nt	ldy #ST_ROMNT
	jmp spk_c
sf_a	lsr
	bcc sf_g
	ldy #ST_ANTIC
	jmp spk_c
sf_g	lsr
	bcc sf_p
	ldy #ST_GTIA
	jmp spk_c
sf_p	lsr
	bcc sf_i
	ldx $0400+$428		; POKEY by its parts (stage A's R_POKPARTS: the
	ldy st_pok,x		; specific-diagnoses plan's Task D2): st_pok's
	jmp spk_c		; phrase (build.py's speech_asm; "pokey bad" where
				; it has none: ST_POKEY)
sf_i	ldy #ST_PIA		; (the bad-PIA round's too, the PIA its only bad
				; part: task AT1)

; spk_c: a fault's phrase is picked (Y its first node): first, through the
; console bank (conbank.asm): with a good RAM page it sends the round's
; lines on the serial console (the screen off: the dark spell the words
; make starts here, a third of a second sooner), with none it sends
; nothing here; either way it comes back with Y as it is, to spk_n (this
; bank's phase). A says whose phrase it is (the flow-first plan's Task 8:
; the console bank routes by the PIA's probe, call C12): 0 the show
; bank's, which the console bank drops with the PIA bad (on in NOPIABK
; from its round's start); CB_NP NOPIABK's, its own lines and back to it
; with no probe (which code runs: ruling F5).
spk_c
	.ifdef NOPIA
	lda #CB_NP
	.else
	lda #0
	.endif
	ldx #CONBK
	jmp XBANK

