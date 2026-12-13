; The console bank (the 8 Mbit cartridge; build.py's RIDCON, CONBK: the ROM
; phase's last bank, after its speech bank): a round's lines on the serial
; console (console.asm: SIO DATA OUT, 9600 baud). Entered only at $A003, by
; XBANK, and it always goes on to the show bank's $A003 (DEADBK+1) with Y
; as it came:
;
;   Y = 0   on the way to the show bank's phase 0, a round's start (every
;           such jump comes here: main.asm's SHOW0, after each round's RAM
;           test and stage A). First POKEY's probes (probe.asm: the show bank makes
;           them again, and takes the speaker if they fail): with POKEY out
;           nothing is sent. Then:
;           - no good RAM page (the ROM phase's machine): the title, the
;             RAM line, the verdict. Its ROM lines and chip lines follow
;             from their display banks.
;           - a good page and no fault (a pass): the title, the RAM line,
;             stage A's rows 9-15, the verdict.
;           - a good page and a fault: nothing here. Its lines go out with
;             its words (ruling R35), so its results stay on the screen
;             until then.
;   Y > 0   a fault's phrase is about to play (the show bank's spk_c; Y
;           its first node, for spk_n): with a good page the title, the
;           RAM line, stage A's rows 9-15 and the verdict, every round;
;           with none, nothing. The screen is off from here to the
;           phrase's end: one dark spell, the words'.
;
; The good page is the one stage A ran in, the first good bank's: $0400
; (bank 1's mask, S, 0), $4000 (bank 2's, DDRB) or $8000 (bank 3's,
; DDRA: the store, framemac.asm's B1MASK-B3MASK). Only its rows are read, and
; one byte of it written (CONROWS: a row's length), and only on that
; bank's own good result: with no RAM anywhere this bank touches no RAM
; (deadtest.py --static walks it both ways). No stack, no zero page.
; No font and no display list. On the Y = 0 way in, the screen is off
; already where the display list was in the cartridge (main.asm's sb_n),
; and after stage A too: its own little screen, whose display list
; is in RAM, is turned off at the end of its GTIA check (chips.asm), before
; this bank is entered. The lines themselves go out with the screen off
; (CONON).
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
DDRA	= $D300			; PIA direction registers: stage B's results
DDRB	= $D301
	icl '../../build/ridbanks.asm'
	icl 'framemac.asm'	; (ISFAULT, B1MASK-B3MASK)
	icl 'probe.asm'
	icl 'console.asm'

; GOODPG target: to target (a jmp away) when a bank passed (its mask 0):
; stage A ran, its rows are there. Uses A and X.
.macro GOODPG
	B1MASK
	beq gp_y
	B2MASK
	beq gp_y
	B3MASK
	bne gp_n
gp_y	jmp :1
gp_n
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp cb_go		; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

cb_go	cpy #0
	beq cb_st
	lda #0			; a fault's words: the screen off (the word bank
	sta DMACTL		; would: no display list here either)
	GOODPG cb_send		; with a good page, its lines
	jmp cb_out
cb_st	P_POKEY0 cb_out		; a round's start: POKEY first
	P_TIMER cb_out
	GOODPG cb_sg
	jmp cb_send		; no RAM: the title, the RAM line, the verdict
cb_sg	ISFAULT cb_out		; a fault with RAM: with its words
cb_send	CONRAM1
	B1MASK			; stage A's rows, from the first good bank's page
	beq cb_r1
	jmp cb_r2
cb_r1	CONROWS $0400
	jmp cb_v
cb_r2	B2MASK
	beq cb_r2y
	jmp cb_r3
cb_r2y	CONROWS $4000
	jmp cb_v
cb_r3	B3MASK
	beq cb_r3y
	jmp cb_v
cb_r3y	CONROWS $8000
cb_v	CONRAM2
cb_out	ldx #DEADBK+1		; on to the show bank, Y as it came
	jmp XBANK
cb_end				; (deadtest.py --static: the code ends here)

	icl 'conram.asm'

	.if *>$BF00
	.error "the console bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
