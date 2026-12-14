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
; line it had stored plain. Without a pointer every page of 256 bytes needs
; its own loop (WPAGE), X the index; a word's first page is the short one,
; its loop starting X part-way (the pages are counted from the word's end).
; No register is free (A the sample, X the index, Y the node, S bank 1's
; result): A counts a hold's scan lines. A hold is never a page's last byte
; (its count is at X + 1), and a plain byte follows every hold (the look at
; the keys is after a plain byte: 257 scan lines after a key at most);
; mkwords.py writes them so, build.py's word_holds stops the build
; otherwise, and it stops on a count of 0 (256 scan lines here).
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
; Both outputs (the flow-first plan's Task 12, F7; d3's design, "Both
; outputs at once"): after each AUDC1 write the sample's top bit (bit 3: a
; level of 8 or more) goes to the console speaker, CONSOL bit 3 (and #8:
; bits 0-2 written 0, the console keys' lines let go; the Altirra Hardware
; Reference Manual, p 436): a one-bit copy of the word, the 400/800's
; speaker in the case, the XL/XE's in the TV's sound beside POKEY's. Timed
; by ANTIC's line sync alone, so with POKEY out the word is on the speaker
; still. mkwords.py's pin keeps the faint stretches and the ramps at 7, so
; the speaker rests (bit 3 clear) in a silence and as a word starts and
; ends. build.py's --nospkwords assembles it without (SPKWORDS 0: POKEY
; alone). A key without SHIFT stops the word (C7, Mike's F2: only a probed
; keyboard key does; START and fire act between words, the callers'):
; SKSTAT reads exactly $FB, a key down, no SHIFT, no serial error latched,
; on three reads running, which a bus with no POKEY on it can't give (an
; XL/XE's reads $FF, a 400/800's floating one $D2 or anything: three $FB
; running about 1 time in 2^24 a look). Then the level comes down a step
; at a time from where it was (sp_key), the speaker at rest at once, and
; the phrase ends with node 1, which itself says a key stopped it (Y = 1:
; since the flow-first plan's Task 8 no PBCTL bit, so a bad PIA keeps
; nothing: ruling F5), so a press while the fault is spoken still goes on
; (the show bank's spdone; with the PIA bad it only stops the word).
WRAMP	= 10			; sp_key: scan lines to a level on the way down
WHOLD	= $F0			; a hold: this byte, then its count (no two
				; samples make it: a step from 15 to 0)

; WENTRY n,label: entry n (A) is at label.
.macro WENTRY
	cmp #:1
	bne *+5
	jmp :2
.endm

; WSTART: a word starts: the screen off, POKEY's clocks as the samples
; need them, voice 1 volume-only at level 0.
.macro WSTART
	ldx #0
	stx DMACTL
	stx AUDCTL
	ldx #$10
	stx AUDC1
.endm

; WPAGE address,start: a page: the bytes from address+start to
; address+255 (start 0: a whole page; the address is where the page would
; start); each sample on POKEY and the speaker (SPKWORDS); the key after
; each plain byte's two samples (C7: SKSTAT $FB three reads running; one
; read when none is down). A key: A = the byte just played (its low nibble
; the level now), to sp_key. A hold (wp_h): its count's scan lines, the
; level untouched (on the speaker too), then on with the next byte.
.macro WPAGE
	ldx #:2
wp_l	lda :1,x
	cmp #WHOLD
	beq wp_h
	lsr
	lsr
	lsr
	lsr
	ora #$10
	sta WSYNC
	sta AUDC1
	.if SPKWORDS
	and #8			; its top bit to the speaker
	sta CONSOL
	.endif
	lda :1,x
	and #$0F
	ora #$10
	sta WSYNC
	sta AUDC1
	.if SPKWORDS
	and #8
	sta CONSOL
	.endif
	lda SKSTAT		; a key without SHIFT: $FB, three reads running (C7)
	cmp #$FB
	bne wp_i
	lda SKSTAT
	cmp #$FB
	bne wp_i
	lda SKSTAT
	cmp #$FB
	beq wp_k
wp_i	inx
	bne wp_l
	beq wp_n
wp_k	lda :1,x
	jmp sp_key
wp_h	inx
	lda :1,x
wp_w	sta WSYNC
	sec
	sbc #1
	bne wp_w
	beq wp_i
wp_n
.endm

; WPAGEQ address,start: WPAGE with no look at the keys: the over-voltage line's
; pages (build.py's NOKEY_WORDS: check_supply; the specific-diagnoses
; plan's Task D1). That line comes first and must be heard: with GTIA out
; (the over-voltage pattern's) CONSOL and TRIG0 read the bus, on a 400/800
; START or fire down at random, which would stop the word in its first
; byte (since the flow-first plan's Task 12 a key stops a word only on
; SKSTAT's $FB, which no bus gives; this line still reads none: it must be
; heard). The samples come a scan line apart all the same (WSYNC), on both
; outputs, the holds as WPAGE's.
.macro WPAGEQ
	ldx #:2
wq_l	lda :1,x
	cmp #WHOLD
	beq wq_h
	lsr
	lsr
	lsr
	lsr
	ora #$10
	sta WSYNC
	sta AUDC1
	.if SPKWORDS
	and #8			; (the speaker too, as WPAGE)
	sta CONSOL
	.endif
	lda :1,x
	and #$0F
	ora #$10
	sta WSYNC
	sta AUDC1
	.if SPKWORDS
	and #8
	sta CONSOL
	.endif
wq_i	inx
	bne wq_l
	beq wq_n
wq_h	inx
	lda :1,x
wq_w	sta WSYNC
	sec
	sbc #1
	bne wq_w
	beq wq_i
wq_n
.endm

; WEND: the word is over (AUDC1 is at $10: its last sample).
.macro WEND
	jmp sp_back
.endm

; WNEXT bank,entry: the word goes on there.
.macro WNEXT
	ldx #:1
	lda #:2
	jmp XBANK
.endm

; sp_key: a key stopped the word, A = the byte just played: the speaker at
; rest at once (SPKWORDS: a one-bit voice has no way down), its level down
; to 0 a step every WRAMP scan lines (no click), then node 1 (the show
; bank's and the speech bank's "a key stopped it": no PIA bit since the
; flow-first plan's Task 8, build.py's W_FIXED); a word of the bad-PIA
; round's own phrases (Y, its next node, NPNODE or more: build.py's
; speech_asm puts them last) SN_KNP instead, which the show bank's spk_n
; sends back to NOPIABK with no PIA probe (Task 9's fix round 2, ruling
; I-N1: node 1 doesn't say whose phrase it stopped, and the probe would
; take it into the PIA-good flow when an intermittent PIA passes it).
sp_key
	.if SPKWORDS
	ldx #0
	stx CONSOL
	.endif
	and #$0F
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
sk_x	cpy #NPNODE		; (a ROM-phase node is below it: rid_speech_asm;
	bcc sk_1		; SN_OV's word, no key's, WPAGEQ)
	ldy #SN_KNP
	bcs sp_back		; (always: C set)
sk_1	ldy #1
sp_back	ldx #DEADBK+1		; back to the show bank, Y the node
	jmp XBANK
