; A display bank of the ROM phase (romid/common.asm): one turn's, RIDTURN
; (build.py assembles one per turn, with build/rtext.asm its lines from
; src/deadtest/romtext.txt and their phrases' start, rid_speech_asm).
; Entered at phase ($A003, main.asm) with Y = r, the line to show; a chip
; turn's with Y = 0, and it checks its chip first (romid/chips.asm). The
; screen is the show bank's (the frame kernel, frame.asm, from this bank's
; own copy of the lines) with line r in row 9, for ~1.5 s (POKEY's timer,
; as v0.15's rp_show); then line r is spoken (rd_n; the screen is off while
; the words play), and the speech bank comes back here with Y = $80 + r
; (the phrase's end node: rspeak.asm): the hold, line r on the screen again
; for ~3 s (rid_hd), and then the next turn (the speech bank's node RIDTD).
; A key, START or fire held when the phrase would start: no phrase, the
; line just stays for the hold's ~3 s (so every line is on the screen ~4.5
; s, spoken or not). The same when the page (below) doesn't read back
; from the PIA: no phrase, so a machine with no PIA still gets every line.
; In both, OPTION or up turns the screen off while held, and SELECT or
; down starts the round again (RIDEND: the RAM test, then the tune); no
; key goes on (no RAM).
; Y = r while the line waits to be spoken, $80 + r in the hold (bit 7 is
; all that tells them apart: no RAM); the kernel passes Y through, and ROW9
; reads it.
; While its phrase plays, the turn's node page (RIDPG, build/rtext.asm:
; rspeak.asm's "The pages") is in PACTL bit 4 and PBCTL bit 4 (RIDPGSET);
; the hold puts both back (RIDPG0), before anything reads port A.
; The serial console (console.asm): line r goes out of the SIO port as text
; when it is first shown (rid_sh with Y = r), never again for its hold.
C_NONE	= $04			; a bank with no RAM (show.asm's)
PMCOL	= 30			; the bit digits' first column (show.asm's)
DT_NEEDRAM = DT_BLANK		; row 12 blank: the chips have their own turns
T_SHOW	= 23549			; a line before its words: ~1.5 s at 15.7 kHz
T_HOLD	= 47099			; and after them, the hold: ~3 s

	icl 'framemac.asm'
	icl 'console.asm'

; ROW9 (frame.asm): row 9's line, r, by Y: r, or in the hold $80 + r.
.macro ROW9
	tya
	bmi r9_h
	lda rtfl,y
	sta DLISTL
	lda rtfh,y
	sta DLISTH
	jmp fr_o9
r9_h	lda rtfl-$80,y
	sta DLISTL
	lda rtfh-$80,y
	sta DLISTH
	jmp fr_o9
.endm

; The frame kernel first: right after main.asm's cold start, so in every
; display bank at the same place (its display list, dtop, must not cross a
; 1K boundary: main.asm checks).
	icl 'frame.asm'

; The breadcrumbs (the flow-first plan's Task 3; build/signals.asm's
; CRUMB_<PART>): a chip turn paints the border with its chip's crumb as its
; check starts (a ROM turn's first bank, a read bank, paints the OS's:
; logic.asm's RGCHK; the machine test too: common.asm's RIDGO); its phrase
; paints POKEY's as it starts (rd_n: the words are POKEY's); and when the
; line shows (rid_sh: first, and in the hold) the border is the status
; again, red (the ROM phase runs only with no RAM: a fault's round), so a
; machine that stops in a check or a word shows which.
	.if RIDTURN=T_ANT
TCRUMB	= CRUMB_ANTIC
	.elseif RIDTURN=T_GTI
TCRUMB	= CRUMB_GTIA
	.elseif RIDTURN=T_POK
TCRUMB	= CRUMB_POKEY
	.elseif RIDTURN=T_PIA
TCRUMB	= CRUMB_PIA
	.elseif RIDTURN>=T_ANT
	.error "turn.asm: a chip turn with no crumb (TCRUMB)"
	.endif

rid_in	tya			; Y = $80 + r: the phrase is over, the hold
	bpl ri_t
	jmp rid_hd
ri_t
	.if RIDTURN>=T_ANT
	lda #TCRUMB		; (the chip's check starts)
	sta COLBK
	icl 'romid/chips.asm'
	.else
	jmp rid_sh
	.endif

; rid_hd: the hold (Y = $80 + r): the phrase's page out of the PIA (before
; rdisp reads port A: PACTL bit 4 clear makes CA2 a read strobe), then line
; r as rid_sh shows it, ~3 s.
rid_hd	RIDPG0

; rid_sh: line r (Y: r, ~1.5 s; $80 + r, the hold, ~3 s) on the screen: the
; display as the show bank sets it (show.asm's show), then POKEY's voices 3
; and 4 joined at 15 kHz count it (IRQST bit 2, polled), as v0.15's rp_show.
; First, when the line is new (Y = r, not the hold's $80 + r), it goes out
; on the serial console (console.asm's CONSEND: the screen off meanwhile,
; 20 to 50 ms; timers 3 and 4 are the baud rate's until the line is out,
; then this line's time's).
rid_sh	tya
	bpl rs_c
	jmp rs_nc
rs_c	CONSEND
con_x	CONOFF
rs_nc	lda #C_RED		; the line shows: the border's status again (the
	sta COLBK		; turn's crumb, or its words', out)
	lda #>FONTAT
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
	tya
	bmi rs_h
	lda #<T_SHOW
	sta AUDF1+4
	lda #>T_SHOW
	bne rs_t
rs_h	lda #<T_HOLD
	sta AUDF1+4
	lda #>T_HOLD
rs_t	sta AUDF1+6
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
	txa			; SELECT or down: the round again (the tune)
	and #2
	beq rd_s
	lda CONSOL
	and #2
	bne rd_t
rd_s	RIDEND
rd_t	lda IRQST		; the time not up yet: another frame
	and #4
	beq rd_u
	jmp frame
rd_u	lda #0			; the time is up (the timer quiet)
	sta IRQEN
	tya
	bmi rd_x		; the hold's: the next turn
	ANYKEY rd_h		; a key, START or fire held already: no phrase
rd_n	RIDPGSET		; the phrase's node page, in the PIA: read back,
	lda PACTL		; and if either bit isn't the page's (no PIA: the
	and #$10		; floating bus; a bit stuck) the speech bank would
	cmp #$10-[RIDPG&1]*$10	; take the nodes for another page's: no phrase
	bne rd_b		; then, as with a key held
	lda PBCTL
	and #$10
	cmp #$10-[RIDPG&2]*8
	bne rd_b
	SETDL dtop		; ANTIC on the title row alone (chips.asm's HOME:
				; dtop is at the same place in every display bank)
				; while the words play with the screen off, so the
				; hold's first frame shows nothing stray
	lda #CRUMB_POKEY	; (the words' crumb, from the phrase's start)
	sta COLBK
	lda rtsp,y		; line r's phrase: its first word (bank RIDW1,
	tay			; entry RIDW1I: the region's letter or the chip's
	lda #RIDW1I		; name), Y the node after it (build/rtext.asm);
	ldx #RIDW1		; the speech bank (romid/rspeak.asm) plays the
	jmp XBANK		; rest, then the hold
rd_b	RIDPG0			; (the page out again, if it went in at all)
rd_h	tya			; (the word player stops on what ANYKEY tests, and
	ora #$80		; a stopped word starts the turns again: held, it
	tay			; would never let them on): straight to the hold,
	jmp rid_sh		; the line still on the screen
rd_x	lda #0			; the hold is over: the screen off, as a word leaves
	sta DMACTL		; it (the next turn's first bank may be a read bank:
	SETDL dtop		; no display list there), and the turn's end node:
	ldy #RIDTD		; the speech bank goes on to the next turn
	ldx #RIDSP
	jmp XBANK

	.if [RIDTURN=T_ANT] .or [RIDTURN=T_GTI]	; ANTIC's check: A against Y
rid_id					; (romid/chips.asm)
	.rept 256
	dta .r
	.endr
	.endif
