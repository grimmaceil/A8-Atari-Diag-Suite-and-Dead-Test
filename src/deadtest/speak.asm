; The word player (the 8 Mbit cartridge's spoken results), in every word
; bank (wordbank.asm; build.py's word_layout packs the words into the
; banks and writes each bank's entries, build/wbank.asm, from the macros
; here). A word is 4-bit samples, two to a byte, high first, in whole pages
; of 256 bytes (tools/mkwords.py), played with no RAM: POKEY voice 1 in
; volume-only mode (AUDC1 bit 4) puts each sample's level straight out, one
; a scan line (WSYNC, 15.7 kHz), the screen off (ANTIC's DMA would make
; the samples come unevenly). Without a pointer every page needs its own
; loop (WPAGE), X the index.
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
; and leaves it there after the last: it never steps the level itself. Any
; key (keyboard, START or fire) stops the word at once: the level comes
; down a step at a time from where it was (sp_key), PBCTL bit 1 says a
; key stopped it, and the phrase ends (Y = 1), so a press while the fault
; is spoken still goes on.
WRAMP	= 10			; sp_key: scan lines to a level on the way down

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

; WPAGE address: the 256 bytes there, 512 samples; the keys after each
; byte's two. A key: A = the byte just played (its low nibble the level
; now), to sp_key.
.macro WPAGE
	ldx #0
wp_l	lda :1,x
	lsr
	lsr
	lsr
	lsr
	ora #$10
	sta WSYNC
	sta AUDC1
	lda :1,x
	and #$0F
	ora #$10
	sta WSYNC
	sta AUDC1
	lda SKSTAT
	and #4
	beq wp_k
	lda CONSOL
	and #1
	beq wp_k
	lda TRIG0
	beq wp_k
	inx
	bne wp_l
	beq wp_n
wp_k	lda :1,x
	jmp sp_key
wp_n
.endm

; WPAGEQ address: WPAGE with no look at the keys: the over-voltage line's
; pages (build.py's NOKEY_WORDS: check_supply; the specific-diagnoses
; plan's Task D1). That line comes first and must be heard: with GTIA out
; (the over-voltage pattern's) CONSOL and TRIG0 read the bus, on a 400/800
; START or fire down at random, which would stop the word in its first
; byte. The samples come a scan line apart all the same (WSYNC).
.macro WPAGEQ
	ldx #0
wq_l	lda :1,x
	lsr
	lsr
	lsr
	lsr
	ora #$10
	sta WSYNC
	sta AUDC1
	lda :1,x
	and #$0F
	ora #$10
	sta WSYNC
	sta AUDC1
	inx
	bne wq_l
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

; sp_key: a key stopped the word, A = the byte just played: its level down
; to 0 a step every WRAMP scan lines (no click), then PBCTL bit 1 (the show
; bank's and the speech bank's "a key stopped it") and node 1.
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
sk_x	lda PBCTL
	ora #2
	sta PBCTL
	ldy #1
sp_back	ldx #DEADBK+1		; back to the show bank, Y the node
	jmp XBANK
