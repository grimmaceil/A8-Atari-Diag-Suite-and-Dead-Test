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
; No register is free (A the sample, X the index, Y the node, S bank 1's
; result): A counts a hold's scan lines. A hold is never a page's last byte
; (its count is at X + 1), and a plain byte follows every hold (the look at
; the keys is after a plain byte: 257 scan lines after a key at most);
; mkwords.py writes them so, build.py's word_holds stops the build
; otherwise, and it stops on a count of 0 (256 scan lines here).
;
; Two ways in and out, ROWB says which. Not defined (the show bank's and the
; ROM phase's word banks, until the one-page plan's Tasks 6 and 7 take their
; callers out): what follows here. Defined (the row banks' first: row.asm's
; words, WORDB on): the first word bank is entered with A = the word's number
; (W_*, build/rows.asm) and Y = the row << 4, the pass << 3 (0 POKEY, 1 the
; speaker), the place in the phrase. A bank without the word sends A on to
; the next (37 banks: under 1 ms), so a caller needs no table of banks or
; entries, which it couldn't index: A and X are all it has. Entry 0 is a
; word going on from the bank before. After the word: bank ROWB + the row,
; A = RA_WORD, Y as it was; S is never touched, nor the PIA. A key that
; stops the word makes Y's low four bits 1, the last place of the last pass:
; the row's words are over. So a row bank, back from a word, asks in this
; order (ruling OP-6): Y's low four bits all 1, the words are over (a key, or
; the 8th word on the speaker: either way over); then the table's end (the
; last column, or the next place reads 0): the pass is over; else, and only
; then, Y steps. (The table alone, asked first, would say a shorter phrase
; goes on after a key.)
;
; A bank's entries (XBANK keeps A: the entry's number; Y the phrase's next
; node, handed back untouched): a word's start (WSTART, then its pages), or
; a word going on from the bank before (its pages alone). After its last
; page here a word ends (WEND: back to the show bank) or goes on in the
; next bank (WNEXT: that bank's entry, by XBANK as every bank is entered;
; the next sample still comes on the next scan line: deadtest.py --words
; counts the cycles).
;
; No clicks: a word's own samples start and end at level 0, the level of a
; voice that is off, with a ramp to and from the middle (mkwords.py). The
; player sets AUDC1 to $10 (volume-only, level 0) before the first sample
; and leaves it there after the last: it never steps the level itself.
; Two passes, never both outputs at once (Mike, 2026-12-18: the console
; speaker's one-bit copy mixed on top of POKEY's voice sounds rough; the
; MiSTer sums it in opposite phase, about 3.5 of POKEY's levels tall): each
; part of a word has two entries, its POKEY one (entry n: each sample's
; level to AUDC1, CONSOL never written) and its speaker one (entry $80 + n:
; each sample's top bit, bit 3, a level of 8 or more, to CONSOL bit 3, POKEY
; never written: its voice stays at level 0, its timers count on). A phrase
; plays on POKEY, then the same words again on the speaker: the walkers
; send the POKEY entries (the show bank's spk_n, the speech bank, a turn's
; display bank), and at the phrase's end the speaker's pass starts
; (SPKBK2's sw_go: spkbank2.asm; a turn's from its display bank, turn.asm's
; ri_h), whose words come back to SPKBK2 (sp_bs, A SPK_SW), which walks the
; same nodes. With POKEY out (probe.asm's P_POKEYOUT, the out rule, asked
; as each word starts on POKEY) the POKEY word is skipped at once, so its
; pass takes no time and the speaker's plays alone, as before. mkwords.py's
; pin keeps the faint stretches and the ramps at 7, so the speaker rests
; (bit 3 clear) in a silence and as a word starts and ends. A key without
; SHIFT stops a word on either pass (C7, Mike's F2: only a probed keyboard
; key does; START and fire act between words, the callers'):
; SKSTAT reads exactly $FB, a key down, no SHIFT, no serial error latched,
; on three reads running, which a bus with no POKEY on it can't give (an
; XL/XE's reads $FF, a 400/800's floating one $D2 or anything: three $FB
; running about 1 time in 2^24 a look); all three are read with no key
; down too, so the look takes 20 cycles either way. Then POKEY's level
; comes down a step at a time from where it was (sp_key), or the speaker
; rests at once
; (sp_kes), and the phrase ends with node 1, which itself says a key
; stopped it (Y = 1: since the flow-first plan's Task 8 no PBCTL bit, so a
; bad PIA keeps nothing: ruling F5), so a press while the fault is spoken
; still goes on (the show bank's spdone; with the PIA bad it only stops
; the word): no speaker's pass after a key.
WRAMP	= 10			; sp_key: scan lines to a level on the way down
RA_WORD	= 3			; a row bank's entry, A: back from a word
WHOLD	= $F0			; a hold: this byte, then its count (no two
				; samples make it: a step from 15 to 0)

; WENTRY n,label: entry n (A) is at label. WENTRYR n,pokey,speaker: with
; ROWB: Y's pass picks the label.
.macro WENTRY
	cmp #:1
	bne *+5
	jmp :2
.endm
.macro WENTRYR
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

; WSTART: a word starts on POKEY: the screen off (ANTIC's DMA would make
; the samples come unevenly); then the out rule (probe.asm's P_POKEYOUT,
; about 0.1 ms with POKEY there, 17 ms at most on an XL/XE's empty bus):
; out, the word is skipped, its node handed back at once (sp_back: the
; walker goes on, so POKEY's pass of the phrase takes no time and its
; speaker's plays alone); there, POKEY's clocks as the samples need them
; (AUDCTL 0) and voice 1 volume-only at level 0. The speaker's pass needs
; none of it: its words come after POKEY's, the screen still off. With ROWB
; a row's line may have been shown in between: WSTARTS puts it off again.
.macro WSTARTS
	.ifdef ROWB
	lda #0
	sta DMACTL
	.endif
.endm
.macro WSTART
	ldx #0
	stx DMACTL
	P_POKEYOUT sp_back
	lda #0
	sta AUDCTL
	lda #$10
	sta AUDC1
.endm

; WPAGE address,start,out,nokey: a page: the bytes from address+start to
; address+255 (start 0: a whole page; the address is where the page would
; start). out 0, POKEY's pass: each sample's level to AUDC1 (voice 1
; volume-only); out 1, the speaker's: each sample's top bit to CONSOL bit
; 3 (and #8: bits 0-2 written 0, the console keys' lines let go; the
; Altirra Hardware Reference Manual, p 436). Each write right after its
; WSYNC: one sample a scan line. Then (nokey 0) the key after each plain
; byte's two samples (C7: SKSTAT $FB, three reads running). A key, POKEY's
; pass: A = the byte just played (its low nibble the level now), to sp_key;
; the speaker's, to sp_kes. A hold (wp_h): its count's scan lines, the level
; untouched, then on with the next byte.
; At the page's end (wp_n) the wait is still to come: WTURN's, or the bank
; change's own cycles (WNEXT).
; nokey 1: the over-voltage line's pages (build.py's NOKEY_WORDS:
; check_supply; the specific-diagnoses plan's Task D1), which come first
; and must be heard: with GTIA out (the over-voltage pattern's) CONSOL and
; TRIG0 read the bus, on a 400/800 START or fire down at random; since the
; flow-first plan's Task 12 a key stops a word only on SKSTAT's $FB, which
; no bus gives, but this line still reads none.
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
	.if :4=0
	lda SKSTAT		; a key without SHIFT: $FB, three reads running (C7)
	cmp SKSTAT
	bne wp_i
	cmp SKSTAT
	bne wp_i
	cmp #$FB
	beq wp_k
wp_i	lda #48/wp_t		; low sample to the next byte's: 99
	.else
	lda #68/wp_t		; (and the look's 20)
	.endif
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
	.if :4=0
	.if :3
wp_k	jmp sp_kes
	.else
wp_k	lda :1,x
	jmp sp_key
	.endif
	.endif
wp_n
.endm

; WTURN: from a page's end to the next page's first byte in the same bank,
; what its loop's own wait would have been.
.macro WTURN
	WWAIT 44
.endm

; WEND: the word is over on POKEY (AUDC1 is at $10: its last sample): its
; node back to the show bank (sp_back). WENDS: on the speaker (CONSOL bit
; 3 clear: its last sample's): to SPKBK2's speaker walk (sp_bs).
.macro WEND
	jmp sp_back
.endm
.macro WENDS
	.ifdef ROWB
	jmp sp_back
	.else
	jmp sp_bs
	.endif
.endm

; WNEXT bank,entry: the word goes on there (entry 0, or $80 on the
; speaker; with ROWB 0, Y says which). The switch and the next bank's entry
; take the wait's place: 60 cycles from sample to sample at the least, so with
; ANTIC there the WSYNC still sets the line.
.macro WNEXT
	ldx #:1
	.ifdef ROWB
	lda #0
	.else
	lda #:2
	.endif
	jmp XBANK
.endm

; sp_key: a key stopped the word on POKEY, A = the byte just played: its
; level down to 0 a step every WRAMP scan lines (no click); sp_kes, on the
; speaker: at rest at once (a one-bit voice has no way down). Then node 1
; (the show bank's and the speech bank's "a key stopped it": no PIA bit
; since the flow-first plan's Task 8, build.py's W_FIXED); a word of the
; bad-PIA round's own phrases (Y, its next node, NPNODE or more: build.py's
; speech_asm puts them last) SN_KNP instead, which the show bank's spk_n
; sends back to NOPIABK with no PIA probe (Task 9's fix round 2, ruling
; I-N1: node 1 doesn't say whose phrase it stopped, and the probe would
; take it into the PIA-good flow when an intermittent PIA passes it).
; Either pass's goes back to the show bank: node 1 ends the phrase there.
sp_key	and #$0F
	ora #$10
sk_l	cmp #$10
	beq sk_x
	sec
	sbc #1
	ldx #WRAMP
sk_w	sta WSYNC
	dex
	bne sk_w
	sta AUDC1
	beq sk_l
sp_kes	lda #0
	sta CONSOL
	.ifdef ROWB
sk_x	tya			; the row's words are over: the last place of the
	ora #$0F		; speaker's pass
	tay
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
	.else
sk_x	cpy #NPNODE		; (a ROM-phase node is below it: rid_speech_asm;
	bcc sk_1		; SN_OV's word, no key's)
	ldy #SN_KNP
	bcs sp_back		; (always: C set)
sk_1	ldy #1
sp_back	ldx #DEADBK+1		; back to the show bank, Y the node
	jmp XBANK
; sp_bs: a word on the speaker is over: SPKBK2's speaker walk, Y the next
; node (spkbank2.asm's sw_w).
sp_bs	lda #SPK_SW
	ldx #SPKBK2
	jmp XBANK
	.endif
