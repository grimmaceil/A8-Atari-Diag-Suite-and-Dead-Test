; A display bank of the ROM phase (romid/common.asm): one turn's, RIDTURN
; (build.py assembles one per turn, with build/rtext.asm its lines from
; src/deadtest/romtext.txt and their phrases' start, rid_speech_asm).
; Entered at phase ($A003, main.asm) with Y = r, the line to show; a chip
; turn's with Y = 0, and it checks its chip first (romid/chips.asm). The
; screen is the show bank's (the frame kernel, frame.asm, from this bank's
; own copy of the lines) with line r in row 9, for ~1.5 s (POKEY's timer,
; as v0.15's rp_show); then line r is spoken (rd_n; not while a key, START
; or fire is held), and the speech bank goes on to the next turn.
; Meanwhile OPTION or up turns the screen off while held, and SELECT or
; down goes back to the tune (RIDEND); no key goes on (no RAM).
; Y = r throughout: the kernel passes it through, and ROW9 reads it.
C_NONE	= $04			; a bank with no RAM (show.asm's)
PMCOL	= 30			; the bit digits' first column (show.asm's)
DT_NEEDRAM = DT_BLANK		; row 12 blank: the chips have their own turns

	icl 'framemac.asm'

; ROW9 (frame.asm): row 9's line, r, by Y.
.macro ROW9
	lda rtfl,y
	sta DLISTL
	lda rtfh,y
	sta DLISTH
	jmp fr_o9
.endm

; The frame kernel first: right after main.asm's cold start, so in every
; display bank at the same place (its display list, dtop, must not cross a
; 1K boundary: main.asm checks).
	icl 'frame.asm'

rid_in
	.if RIDTURN>=T_ANT
	icl 'romid/chips.asm'
	.endif

; rid_sh: line r (Y) on the screen, ~1.5 s: the display as the show bank
; sets it (show.asm's show), then POKEY's voices 3 and 4 joined at 15 kHz
; count it (IRQST bit 2, polled), as v0.15's rp_show.
rid_sh	lda #>FONTAT
	sta CHBASE
	lda #0
	sta GRACTL		; players written directly, no DMA
	sta GRAFP0
	lda #3			; quadruple width: a bit to a column
	sta SIZEP0
	lda #48+PMCOL*4		; the digits' first column (a column = 4 clocks)
	sta HPOSP0
	lda #C_BLACK
	sta COLPM0
	lda #1			; players in front
	sta PRIOR
	lda #$22
	sta DMACTL
	lda #$09
	sta AUDCTL
	lda #<23549
	sta AUDF1+4
	lda #>23549
	sta AUDF1+6
	lda #0
	sta AUDC1+4
	sta AUDC1+6
	sta IRQEN
	lda #4
	sta IRQEN
	sta STIMER
	jmp frame

; rdisp: after each frame (frame.asm): the sticks (port A: up = OPTION,
; down = SELECT) and the console keys, then the time.
rdisp	lda PACTL
	ora #4
	sta PACTL
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	txa
	and #1			; OPTION or up: the screen off while held
	beq rd_oo
	lda CONSOL
	and #4
	beq rd_oo
	lda #$22
	bne rd_od
rd_oo	lda #0
rd_od	sta DMACTL
	txa			; SELECT or down: the tune again
	and #2
	beq rd_s
	lda CONSOL
	and #2
	bne rd_t
rd_s	RIDEND
rd_t	lda IRQST		; the time not up yet: another frame
	and #4
	beq rd_n
	jmp frame
rd_n	lda #0			; the time is up (the timer quiet)
	sta IRQEN
	SETDL dtop		; ANTIC on the title row alone (chips.asm's HOME:
				; dtop is at the same place in every display bank)
				; while the words play with the screen off, so the
				; next display bank's first frame shows nothing stray
	ANYKEY rd_h		; a key, START or fire held already: no phrase
	lda rtsp,y		; line r's phrase: its first word (RIDW1: the
	tay			; region's letter or the chip's name), Y the node
	ldx #RIDW1		; after it (build/rtext.asm); the speech bank
	jmp XBANK		; (romid/rspeak.asm) plays the rest, then the next turn
rd_h	ldy #RIDTD		; (the word player stops on what ANYKEY tests, and
	ldx #RIDSP		; a stopped word starts the turns again: held, it
	jmp XBANK		; would never let them on): the turn's end node

	.if [RIDTURN=T_ANT] .or [RIDTURN=T_GTI]	; ANTIC's check: A against Y
rid_id					; (romid/chips.asm)
	.rept 256
	dta .r
	.endr
	.endif
