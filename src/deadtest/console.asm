; The serial console (the 8 Mbit cartridge's dead test only; the design's
; check 26, docs/superpowers/specs/2026-11-27-deadtest-more-design.md):
; every line the dead test shows goes out of the SIO port's DATA OUT as
; plain text, for a PC on an SIO2PC adapter (PuTTY: 9600 baud, 8 data
; bits, no parity, 1 stop bit, no flow control). With no RAM: A carries
; the byte, X indexes the text, Y is not touched; no stack, no zero page.
;
; Who sends what:
;   the console bank (conbank.asm)   a round's lines: the title, the RAM
;                                    line, stage A's rows 9-15 where there
;                                    is a good RAM page, the verdict
;   a turn's display bank            its ROM line or chip line, when
;   (romid/turn.asm's rid_sh)        it is first shown (no RAM)
;
; The text is ready-made ASCII in ROM (the display banks' copies: build.py's
; rid_ascii, build/rtext.asm; the console bank's: conram.asm): the
; screen line without its inverse video and trailing blanks, then CR, LF,
; and a 0 that ends it (never sent). Stage A's rows are the one exception:
; they are screen codes in the good RAM page, sent from there (CONROW).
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
				; (CONLOOP: the delay's 9 x CON_D - 1, and 19 more)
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
; count running out. AUDCTL is the next set-up's own (rid_sh's $09, the
; tune's $08). Only after a line's last byte's delay. Uses A.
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

; CONLOOP base: the text at base + X out, a byte at a time, up to its 0;
; X is left at the 0. The text must end within 256 bytes of base. Uses A
; and X.
.macro CONLOOP
cl_n	lda :1,x
	beq cl_x
	CONBYTE
	inx
	jmp cl_n
cl_x
.endm

; CONPG n, base: in CONSEND's chain: A = the line's page; page n's text is
; at base. (Assembled only where the bank has a page n: CONNP pages,
; build.py's define.)
.macro CONPG
	.if CONNP>:1
	cmp #:1
	bne cp_n
	CONLOOP :2
	jmp con_x
cp_n
	.endif
.endm

; CONSEND: a display bank's line Y out (build/rtext.asm: its text is in
; page asc_pg,y, at asc_off,y from the page's start, asc<page>; a page is
; 256 bytes at most, a line never split between two). Ends at con_x, a
; label the including bank puts right after the macro. Y is kept; uses A
; and X.
CON_MAXPG = 8			; the pages CONSEND's chain can pick
	.ifdef CONNP
	.if CONNP>CON_MAXPG
	.error "the console: more pages of text than CONSEND's chain picks"
	.endif
	.endif
.macro CONSEND
	CONON
	ldx asc_off,y
	lda asc_pg,y
	CONPG 0,asc0
	CONPG 1,asc1
	CONPG 2,asc2
	CONPG 3,asc3
	CONPG 4,asc4
	CONPG 5,asc5
	CONPG 6,asc6
	CONPG 7,asc7
.endm

; CONBIT: A = a bank's mask (not 0): its lowest set bit's number as a
; digit, '0' to '7', in A. Uses A and X. (The caller reads the mask a
; second time for this, after its test for 0. With no PIA, banks 2's and
; 3's, DDRB and DDRA, are the floating bus and may read differently the
; second time (bank 1's, S, can't): a wrong
; digit then, or with 0 read the loop runs X round to 0 and a NUL goes
; out. The loop is counted by X either way: it can't hang.)
.macro CONBIT
	ldx #'0'
cn_b	lsr
	bcs cn_x
	inx
	bne cn_b
cn_x	txa
.endm

; CONROW row, len: one of stage A's rows out, from the good RAM page: 40
; screen codes at row, sent as ASCII (bits 7 and 6 dropped: inverse video;
; then + $20: the font's characters 0-63 are ASCII $20-$5F) without its
; trailing blanks, then CR LF; a blank row sends nothing. len is a byte of
; that page for the row's length (the page passed the RAM test and stage A
; ran in it: ruling R31's RAM path). The send is counted on its own too:
; it ends at column 40 whatever the length byte reads back (a bit of it
; gone bad since the RAM test: 40 bytes at most, never up to 256; ruling
; R1). Y is kept; uses A and X.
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

; CONROWS base: stage A's seven rows (the screen's rows 9-15: the OS chips'
; lines, the chips' row, the live input row, what ANTIC and GTIA measured,
; the detail row: POKEY's parts by name, the specific-diagnoses plan's
; Task D2, blank and so not sent with none) from the good page at base
; (ramcode.asm: R_LINES = base, 40 columns a row; base+$40F is stage A's
; R_A, free once stage A is over: the length).
.macro CONROWS
	CONROW :1,:1+$40F
	CONROW :1+40,:1+$40F
	CONROW :1+80,:1+$40F
	CONROW :1+120,:1+$40F
	CONROW :1+160,:1+$40F
	CONROW :1+200,:1+$40F
	CONROW :1+240,:1+$40F
.endm

; CONRAM1: a round's first lines out (the console bank's; their text is
; conram.asm's, at ca): the port on (CONON); the title; the RAM line,
; picked as the beep code and the words pick theirs (show.asm's skf
; and spkf: bank 1 with no RAM, the zero page, the stack, its lowest bad
; bit; else bank 2's; else bank 3's; else RAM PASS, whatever stage A
; found). Y is kept; uses A and X.
.macro CONRAM1
	CONON
	ldx #0
	CONLOOP ca
	B1MASK
	beq cr_2
	cmp #$FF
	bne cr_1
	ldx #ca_none-ca
	jmp cr_s
cr_1	lda PACTL
	and #1
	beq cr_1s
	ldx #ca_zp-ca
	jmp cr_s
cr_1s	lda PBCTL
	and #1
	beq cr_1b
	ldx #ca_st-ca
	jmp cr_s
cr_1b	ldx #ca_b1-ca
	CONLOOP ca
	B1MASK
	jmp cr_d
cr_2	B2MASK
	beq cr_3
	cmp #$FF
	beq cr_3
	ldx #ca_b2-ca
	CONLOOP ca
	B2MASK
	jmp cr_d
cr_3	B3MASK
	beq cr_p
	cmp #$FF
	beq cr_p
	ldx #ca_b3-ca
	CONLOOP ca
	B3MASK
cr_d	CONBIT
	CONBYTE
	ldx #ca_nl-ca
	jmp cr_s
cr_p	ldx #ca_pass-ca
cr_s	CONLOOP ca
.endm

; CONRAMNP: the bad-PIA round's lines (the console bank's bad-PIA way: the
; flow-first plan's Task 8, its call C18), the PIA known bad by which code
; runs (ruling F5: nothing of it read): the port on; the title; the RAM line
; by S alone (cnp: bank 1 proved, banks 2 and 3 not tested; cnp_np: bank 1
; not proved, which bit sbns doesn't keep); with bank 1 proved stage A's
; rows from $0400 (it ran there this round); the verdict, always a fault,
; over-voltage's line in FAULT's place by OVERVOLTNP (framemac.asm); the
; port off. Y is kept; uses A and X.
.macro CONRAMNP
	CONON
	ldx #0
	CONLOOP ca
	B1MASK
	beq cn_p
	jmp cn_n
cn_p	ldx #0
	CONLOOP cnp
	CONROWS $0400
	jmp cn_v
cn_n	ldx #cnp_np-cnp
	CONLOOP cnp
cn_v	OVERVOLTNP cn_m
	ldx #ca_vf-ca
	jmp cn_w
cn_m	ldx #ca_vm-ca
cn_w	CONLOOP ca
	CONOFF
.endm

; CONRAM2: a round's last line out: the verdict, the screen's row 20
; (ISFAULT; on a fault OVERVOLT, framemac.asm: over-voltage's line in
; FAULT's place, asked afresh here: the specific-diagnoses plan's Task D1);
; then the port off (CONOFF). Y is kept; uses A and X.
.macro CONRAM2
	ISFAULT cr_f
	ldx #ca_vp-ca
	jmp cr_v
cr_f	OVERVOLT cr_m
	ldx #ca_vf-ca
	jmp cr_v
cr_m	ldx #ca_vm-ca
cr_v	CONLOOP ca
	CONOFF
.endm
