; The dead test's start on the 8 Mbit cartridge (DEADBK): each round's first bank. The tail's
; stub jumps to $A000 from whichever bank the cartridge powered up in, before the OS touches
; RAM; a round that is over comes back by $A003 (page.asm; the last row's bank with no
; store). It sets the chips, warns of an input held, and goes to the RAM banks' test, which
; finds a store for the page (ramrow.asm's RFIND). Nothing of a round is kept for the next,
; and there is no picture until there is a page. The 8K standalone's start is main.asm.
; No PIA write before its probe, P_PIAF, whose writes can't move an XL/XE's memory
; controller wherever a stuck register select lands them.
	icl '../common/hw.asm'
	icl '../../build/ridbanks.asm'
	icl '../../build/rows.asm'	; (RC_WORK)
	icl 'probe.asm'
	icl 'store.asm'		; (NOTED)
FONTAT	= $BC00
DDRA	= $D300			; (PACTL and PBCTL bit 2 clear)
DDRB	= $D301
XBANK	= $BFF0			; the tail's bank switch: bank X, then its $A003
C_LUM	= $0C			; text luminance, as the suite's C_TEXTLUM

	opt h-f+
	org $A000
	jmp round
	jmp round
	rts			; $A006: the OS's init
round	sei
	cld
	lda #0
	sta NMIEN
	sta DMACTL
	ldx #$1F		; GTIA: every register 0
c_gt	sta $D000,x
	dex
	bpl c_gt
	ldx #$0F		; POKEY: every voice off, AUDCTL 0
c_pk	sta $D200,x
	dex
	bpl c_pk
	lda #3			; keyboard on, serial idle
	sta SKCTL
	lda #>FONTAT		; the cartridge's font (a round with no store: page.asm sets its own)
	sta CHBASE
	lda #2			; inverse characters shown
	sta CHACTL
	lda #C_LUM
	sta COLPF1
	lda #RC_WORK		; the one working colour
	sta COLBK
	P_PIAF rd_set,rd_np,rd_np
rd_set	lda #$3C		; proved: port A's register (the sticks, below); motor
	sta PACTL		; off, command high. Port B's direction register, as
	lda #$38		; long as the rows run: with a register select fallen
	sta PBCTL		; low the next probe finds its signature there, not the pins
	lda PORTA		; the sticks: a line down on either (stick 2's nibble over
	lsr			; stick 1's) in Y bits 0-3 (0: held); the PIA bad: none
	lsr
	lsr
	lsr
	and PORTA
	ora #$F0
	tay
	bne rd_in
rd_np	ldy #$0F
; The inputs held at the round's start, each group read only once its chip answers (a dead
; chip's bus is never a held input): the keyboard after P_POKEYQ and P_TIMER2, and not with
; POKEY out (F14-2); START, SELECT, OPTION and fire after P_GTIA; the sticks with the PIA
; proved. One held: the friendly warning, and nothing kept: page.asm's keys see for
; themselves what is let go.
rd_in	P_POKEYOUT rd_c		; (out: no key read, F14-2)
	P_POKEYQ rd_c
	P_TIMER2 rd_c
	lda SKSTAT		; a key down
	and #4
	beq pw_go
rd_c	P_GTIA rd_s
	lda TRIG0		; fire on either stick (0: down),
	and TRIG1
	lsr
	bcc pw_go
	lda CONSOL		; or START, SELECT or OPTION
	and #7
	eor #7
	bne pw_go
rd_s	tya			; the sticks (read above)
	and #$0F
	eor #$0F
	beq rd_go
; The friendly warning (signals.txt's row 9; Mike: a warning must not sound or look like a
; fault): three "pew" shots, each a glide from AUDF 16 (1.9 kHz) to 127 (250 Hz) on POKEY's
; voice 1 and, at about its pitch, on the console speaker; each quicker (a step of one AUDF
; a period, two, three); then 0.1 s quiet. About 0.75 s, counted: no timer, no WSYNC (S the
; pitch; X a half period's count, 27 cycles a turn; A the speaker's bit, then the quiet's
; count; Y's bits 0-1 the shot's step).
pw_go	lda #$40		; a SPACE from here on waits in POKEY's latch, START and right
	sta IRQEN		; in the D flag (NOTED), for the page
	ldy #1
pw_s	lda #$AA		; a shot: the voice on (a pure tone, volume 10: the suite's)
	sta AUDC1
	ldx #16
	txs
pw_p	tsx			; a step: the pitch on POKEY, a period on the
	stx AUDF1		; speaker, high then low
	NOTED
	lda #8
pw_h	sta CONSOL
	tsx
pw_d	:11 nop
	dex
	bne pw_d
	eor #8
	beq pw_h
	tsx			; the next pitch: the shot's step on
	tya
	and #3
pw_i	inx
	sec
	sbc #1
	bne pw_i
	txs
	cpx #128
	bcc pw_p
	lda #AUD_OFF		; the quiet after it (the suite's $A0)
	sta AUDC1
	ldx #140		; (140 x 1,310 cycles: 0.1 s; no SBC with D set)
pw_q	txs
	NOTED
	ldx #0
pw_w	dex
	bne pw_w
	tsx
	dex
	bne pw_q
	iny			; the next shot, a step more; three
	tya
	and #3
	bne pw_s
; On: which bank can hold the results (ramrow.asm's RFIND; it writes over all the RAM, so it
; is before anything is kept), then the page's rows. After the PIA's probe, above: where
; its writes move a bad PIA's banks, they have moved already, and a store in bank 2 is
; what the later probes leave there.
rd_go	lda #$40		; (pw_go's)
	sta IRQEN
	ldx #RAMBK+4
	ldy #8			; (RQ_B1)
	lda #0
	jmp XBANK
	.if *>$BF00
	.error "start.asm: over the bank"
	.endif
