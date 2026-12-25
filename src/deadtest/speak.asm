; The word player (the 8 Mbit cartridge's spoken results), in every word
; bank (wordbank.asm; build.py's word_layout packs the words into the
; banks and writes each bank's entries, build/wbank.asm, from the macros
; here). A word is 4-bit samples, one a scan line (15.7 kHz), stored with
; holds (tools/mkwords.py): a byte is two samples, high first, or WHOLD and
; a count (1-255): the level stays that many scan lines (the speech's
; waiting, between a vowel's pulses and in a closure, and the word's
; padding). Played with no RAM: POKEY voice 1 in volume-only mode (AUDC1
; bit 4) puts each sample's level straight out, one a scan line (WSYNC),
; the screen off (ANTIC's DMA would make the samples come unevenly); a hold
; is its count of WSYNC writes and no other, so every sample is on the scan
; line it had stored plain.
;
; The pace (the one-page plan's Task 2). With ANTIC out STA WSYNC waits for
; nothing (words were a chirp, 4.7 times too fast), so every way from one
; WSYNC write to the next takes about 99-101 CPU cycles by itself (104 at
; most, where branches cross a page): ANTIC there, WSYNC then sets the exact
; line (the CPU has 105 of a line's 114 cycles, refresh takes 9); ANTIC out,
; a sample is those 100 cycles, 12% short of a line. Cycles, not time: the
; same on NTSC and PAL, on a 400/800 and an XL/XE. The waits are loops in A
; (free between a sample's write and the next byte's read), but in a hold,
; where A counts: there NOPs, gone through twice by the carry.
;
; Without a pointer every page of 256 bytes needs
; its own loop (WPAGE), X the index; a word's first page is the short one,
; its loop starting X part-way (the pages are counted from the word's end).
; No register is free (A the sample, X the index, Y and S the row bank's): A counts a hold's scan lines. A hold is never a page's last byte
; (its count is at X + 1), and a plain byte follows every hold;
; mkwords.py writes them so, build.py's word_holds stops the build
; otherwise, and it stops on a count of 0 (256 scan lines here).
;
; In: the first word bank (WORDB), A the word's number (W_*, build/rows.asm), Y the row << 4,
; the pass << 3 (0 POKEY, 1 the speaker), the place in the phrase. A bank without the word
; sends A on to the next (under 1 ms for them all), so a caller needs no table of banks or
; entries, which it couldn't index: A and X are all it has. Number 0 is a word going on from
; the bank before. Out: bank ROWB + the row, A = RA_WORD, Y as it was; S is never touched, nor
; the PIA written. SKCTL is never written and the keyboard not looked at: POKEY latches a key
; itself (page.asm). The row bank has put the screen off (ANTIC's DMA would make the samples
; come unevenly) and asks for no POKEY word with POKEY out.
;
; No clicks: a word's own samples start and end at level 0, the level of a
; voice that is off, with a ramp to and from the middle (mkwords.py). The
; player sets AUDC1 to $10 (volume-only, level 0) before the first sample
; and leaves it there after the last: it never steps the level itself.
; Two passes, never both outputs at once (Mike, 2026-12-18: the console
; speaker's one-bit copy mixed on top of POKEY's voice sounds rough; the
; MiSTer sums it in opposite phase, about 3.5 of POKEY's levels tall):
; POKEY's, each sample's level to AUDC1, CONSOL never written; the speaker's, each
; sample's top bit (a level of 8 or more) to CONSOL bit 3, POKEY never written.
; mkwords.py's pin keeps the faint stretches and the ramps at 7, so the speaker rests
; (bit 3 clear) in a silence and as a word starts and ends.
RA_WORD	= 3			; a row bank's entry, A: back from a word
WHOLD	= $F0			; a hold: this byte, then its count (no two
				; samples make it: a step from 15 to 0)

; WENTRY n,pokey,speaker: word n (A): Y's pass picks the label.
.macro WENTRY
	cmp #:1
	bne we_n
	tya
	and #8
	bne we_s
	jmp :2
we_s	jmp :3
we_n
.endm

; WWAIT c: a wait of about c cycles in A (C set at entry, as a compare or
; SBC leaves it; C clear: a turn fewer). A turn is 5 cycles, 6 where its
; branch crosses a page, so the count is worked out from where it lands.
.macro WWAIT
ww_t	= 5+[[ww_l/256]<>[[ww_l+4]/256]]
	lda #:1/ww_t
ww_l	sbc #1
	bne ww_l
.endm

; WSTART: a word starts on POKEY: its clocks as the samples need them (AUDCTL 0), voice 1
; volume-only at level 0.
.macro WSTART
	lda #0
	sta AUDCTL
	lda #$10
	sta AUDC1
.endm

; WPAGE address,start,out: a page: the bytes from address+start to
; address+255 (start 0: a whole page; the address is where the page would
; start). out 0, POKEY's pass: each sample's level to AUDC1 (voice 1
; volume-only); out 1, the speaker's: each sample's top bit to CONSOL bit
; 3 (and #8: bits 0-2 written 0, the console keys' lines let go; the
; Altirra Hardware Reference Manual, p 436). Each write right after its
; WSYNC: one sample a scan line. A hold (wp_h): its count's scan lines, the level
; untouched, then on with the next byte.
; At the page's end (wp_n) the wait is still to come: WTURN's, or the bank
; change's own cycles (WNEXT).
.macro WPAGE
wp_t	= 5+[[wp_w/256]<>[[wp_w+4]/256]]	; (a turn of its wait: WWAIT)
	ldx #:2
wp_l	lda :1,x
	cmp #WHOLD
	beq wp_h
	lsr
	lsr
	lsr
	lsr
	.if :3
	and #8			; (the speaker: the high sample's bit 3)
	sta WSYNC
	sta CONSOL
	.else
	ora #$10
	sta WSYNC
	sta AUDC1
	.endif
	sec			; (the LSRs left a sample's bit in C)
	WWAIT 84		; high sample to low: 99 with the wait's 79
	lda :1,x
	.if :3
	and #8
	sta WSYNC
	sta CONSOL
	.else
	and #$0F
	ora #$10
	sta WSYNC
	sta AUDC1
	.endif
	lda #68/wp_t		; low sample to the next byte's: 99
wp_j	inx
	beq wp_n
wp_w	sbc #1
	bne wp_w
	beq wp_l
wp_h	inx			; a hold: A its count
	lda :1,x
wp_s	sta WSYNC
	sec
	sbc #1
	beq wp_e
wp_d	.rept 19		; a held line: 101; A and X are both taken, so
	nop			; the NOPs go through twice, C set, then clear
	.endr
	bcc wp_c
	clc
	bcc wp_d
wp_c	nop
	bcc wp_s
wp_e	lda #63/wp_t		; the last held line to the next byte's: 100
	bne wp_j
wp_n
.endm

; WTURN: from a page's end to the next page's first byte in the same bank,
; what its loop's own wait would have been; 24 of its 44 cycles look at START and the sticks,
; a page (33 ms and up) apart, and note in store 1 what was down: let go again before the
; word is over, a press still counts (page.asm's pg_key). In another store, or none, bank 1
; is bad, nothing goes on, and the note is lost: no harm.
.macro WTURN
	lda CONSOL
	and.w $0400+SB_KC
	sta.w $0400+SB_KC
	lda PORTA
	and.w $0400+SB_KP
	sta.w $0400+SB_KP
	WWAIT 20
.endm

; WNEXT bank: the word goes on there. The switch and the next bank's entry
; take the wait's place: 60 cycles from sample to sample at the least, so with
; ANTIC there the WSYNC still sets the line.
.macro WNEXT
	ldx #:1
	lda #0
	jmp XBANK
.endm

sp_back	tya			; to the row's bank, Y as it is
	lsr
	lsr
	lsr
	lsr
	clc
	adc #ROWB
	tax
	lda #RA_WORD
	jmp XBANK
