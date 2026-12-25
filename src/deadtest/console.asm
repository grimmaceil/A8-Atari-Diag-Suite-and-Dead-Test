; The serial console (the 8 Mbit cartridge's dead test only; the design's
; check 26, docs/superpowers/specs/2026-11-27-deadtest-more-design.md):
; every line the dead test shows goes out of the SIO port's DATA OUT as
; plain text, for a PC on an SIO2PC adapter (PuTTY: 9600 baud, 8 data
; bits, no parity, 1 stop bit, no flow control). With no RAM: A carries
; the byte, X indexes the text, Y is not touched; no stack, no zero page.
;
; Who sends what: the page at once from its store, a line at a time as shown (page.asm's
; pg_ser, CONROW: screen codes sent as ASCII, a CR and an LF after each); with no store each
; row's own line, from its bank (row.asm).
;
; POKEY's set-up (CONON), each value checked against the Altirra Hardware
; Reference Manual's POKEY chapter (serial port; timers) and Altirra
; 4.40's pokey.cpp:
;   SKCTL  $23   bits 6-4 = 010: the send clock and the receive clock
;                are both timer 4 (the manual's table 10: the mode SIO
;                sends in); bit 4, asynchronous receive, is clear, so
;                timers 3 and 4 run free; bits 0-1: the keyboard scan
;                stays on. The value the OS's SIO sends with.
;   AUDCTL $28   timers 3 and 4 joined (bit 3), timer 3 on the 1.79 MHz
;                clock (bit 5)
;   AUDF3  86, AUDF4 0   the joined timer runs out every 86 + 7 = 93
;                cycles; a bit is two of those, 186 cycles: 1789790 / 186
;                = 9,623 baud on an NTSC machine (+0.2%), 1773447 / 186 =
;                9,535 on a PAL one (-0.7%)
;   AUDC3, AUDC4 $A0   volume 0: the timers make no sound
;   STIMER       the timers start on the new count at once (else the old
;                count runs out first, up to 65,536 cycles of it)
; The PIA is not touched: COMMAND (CB2) stays high, as the dead test's
; start set it, so a drive on the port takes the text for nothing (it
; acts only on a frame sent with COMMAND low).
;
; No wait is on the chip: IRQST is never read. A byte is written to SEROUT,
; then a delay counted in A (CON_D turns of 9 cycles), so the bytes are
; CON_CYC cycles apart at least, and a byte on the wire is 10 bits, 1,860.
; POKEY loads a byte into its shift register at its next bit clock, up to
; 186 cycles after the write, so it is all out 2,046 cycles after the
; write at the latest: before the next one, and, for a line's last byte,
; before CONOFF touches the port. (Cycles the CPU loses to ANTIC and a
; branch that crosses a page only make the gap longer. A CPU faster than
; POKEY's clock, the MiSTer's turbo, makes it shorter: at twice the speed
; bytes are lost. The console is for a real machine.) With POKEY bad or
; not there the writes go nowhere and the delays still end.
;
; The screen is off while a line goes out (CONON: DMACTL 0): the frame
; kernel isn't running, and a line takes about three frames. The caller
; turns it on again.
;
; The including bank includes this file before its code uses the macros.

SEROUT	= $D20D			; POKEY's serial output register
CON_D	= 240			; a byte's delay: turns of 9 cycles
CON_CYC	= 9*CON_D+18		; cycles from one byte's write to the next's
				; (the delay's 9 x CON_D - 1, and 19 more)
	.if CON_CYC<2046+20
	.error "the console: a byte must be out before the next is written"
	.endif

; CONON: the screen off, POKEY's serial port sending at 9600 baud. Uses A.
.macro CONON
	lda #0
	sta DMACTL
	sta AUDF1+6		; AUDF4
	lda #$A0
	sta AUDC1+4		; AUDC3
	sta AUDC1+6		; AUDC4
	lda #$28
	sta AUDCTL
	lda #86
	sta AUDF1+4		; AUDF3
	lda #$23
	sta SKCTL
	sta STIMER
.endm

; CONOFF: SKCTL back to the dead test's 3 (keyboard on, serial idle), and
; timers 3 and 4 on their longest count, so the next set-up of the line's
; or the tune's timer (IRQEN before STIMER) can't meet the baud rate's
; count running out. AUDCTL is the next set-up's own (the tune's $08). Only after a line's last byte's delay. Uses A.
.macro CONOFF
	lda #3
	sta SKCTL
	lda #$FF
	sta AUDF1+4
	sta AUDF1+6
	sta STIMER
.endm

; CONBYTE: the byte in A out, then a byte's time. Uses A.
.macro CONBYTE
	sta SEROUT
	lda #CON_D
	sec			; (sbc #1 from 1 up never borrows: C stays set)
cb_d	nop
	nop
	sbc #1
	bne cb_d
.endm

; CONROW row, len: one of the page's lines out, from its store: 40
; screen codes at row, sent as ASCII (bits 7 and 6 dropped: inverse video;
; then + $20: the font's characters 0-63 are ASCII $20-$5F) without its
; trailing blanks, then CR LF; a blank line sends nothing. len is a byte of
; the store for the line's length; the send is counted on its own too, so
; it ends at column 40 whatever that byte reads back (a bit gone bad since the RAM
; test). A line is up to 75 ms, so the keys are looked at (NOTEK) after each byte. Y is kept; uses A and X.
.macro CONROW
	ldx #39
cw_s	lda :1,x
	bne cw_f
	dex
	bpl cw_s
	jmp cw_x		; (blank)
cw_f	inx
	stx :2
	ldx #0
cw_n	lda :1,x
	and #$3F
	clc
	adc #$20
	CONBYTE
	NOTEK
	inx
	cpx :2
	beq cw_e
	cpx #40			; (the hard bound: a row is 40 columns)
	bne cw_n
cw_e	lda #13
	CONBYTE
	lda #10
	CONBYTE
cw_x
.endm
