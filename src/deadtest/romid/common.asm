; The ROM phase (the 8 Mbit cartridge only: build flag ROMID): with no RAM
; anywhere (DDRA, DDRB and S all nonzero), in v0.15's rphase's place, a
; list of turns, each one region of the OS ROM or one chip, shown one at a
; time in row 9 for about 1.5 s; after the last, the tune again. Nothing is
; kept between turns: each turn reads what it needs again. PACTL bit 1 = 1
; says "in the ROM phase"; S, DDRA, DDRB and PACTL/PBCTL bit 0 keep the RAM
; test's results throughout (the PIA's check gives them back).
; main.asm includes this file in every ROMID bank, and so does every read
; bank's source (tools/mkrread.py): symbols and macros only.
;
; The turns (build.py's RIDTURNS: build/ridbanks.asm numbers them T_<T>):
;   XL/XE     XC0 XD8 XE0 XF0, then ANT GTI POK PIA
;   400/800   OD8 OE0 OF0, then ANT GTI POK PIA
; (XC0-XF0 must be turns 0-3: an XL/XE turn's number goes in two bits of
; Y, turn<<5, in its shared read banks: romid/logic.asm.)
;
; The banks (build.py, build/ridbanks.asm): RIDBK the first ROM-phase bank
; (DEADBK+DEADN: after the dead test's program banks, before the word
; banks) and RIDN their count; for each turn built, RIDFB_<T> its first
; bank and RIDTB_<T> its display bank. The display banks come first, then
; from RIDRB the ROM turns' read banks (tools/mkrread.py, romid/logic.asm;
; RIDB_<T>_<i>, i = 0 the turn's first bank; the XL/XE turns' shared
; chains, no turn of their own, RIDB_XSH_<i> from RIDFB_XSH), and last
; the speech bank, RIDSP (romid/rspeak.asm). Every ROM-phase bank is
; entered only at its $A003 (main.asm's phase, or a read bank's or the
; speech bank's own), by XBANK:
;   a turn's first bank      with Y = 0: it works out the result r (a ROM
;                            turn's in its read banks, ending in its display
;                            bank);
;   a turn's display bank    with Y = r, the line it shows (romtext.txt's
;                            R<T> L<r>, romidsym.asm's RT_<T>_*), and Y stays
;                            r while it shows it;
;   a chip turn              its first bank is its display bank: entered
;                            with Y = 0, it checks the chip (romid/chips.asm)
;                            and then shows line r;
;   the speech bank          with Y = a node of the turns' phrases
;                            (romid/rspeak.asm).
;
; The turn list lives here: RID1XL and RID1800 (the first turn's first bank
; on each machine) and RIDNX_<T> for every turn number (the next turn's
; first bank; 0: the last turn, the tune again). To put turns in front of
; ANT, point RID1XL / RID1800 at the new first turn and chain the new
; turns' RIDNX_<T> on to RIDFB_ANT.
;
; How a turn says "next": its display bank, when its time is up (Y = r),
; speaks line r (turn.asm's rd_n: the phrase's first word, then the speech
; bank, romid/rspeak.asm, RIDSP, the rest), and the phrase's end, node
; RIDD0 + T, sends the speech bank on to the next turn's first bank with
; Y = 0 (rid_nx), or after the last, RIDEND. A key that stops a word starts
; the turns again from the first (RIDGO); one held already when the phrase
; would start skips it (rd_n: straight to the turn's end node, RIDTD), so a
; stuck key can't hold the turns back. The word banks (RIDWB on, RIDWN of
; them) play a word each with no RAM (speak.asm), and hand Y back to the
; show bank, whose spk_n sends it to the speech bank in the ROM phase.

; the first turn
RID1XL	= RIDFB_XC0		; XL/XE
RID1800	= RIDFB_OD8		; 400/800

; RIDNX_<T>: after turn T, the next turn's first bank (0: the last turn)
RIDNX_XC0 = RIDFB_XD8
RIDNX_XD8 = RIDFB_XE0
RIDNX_XE0 = RIDFB_XF0
RIDNX_XF0 = RIDFB_ANT
RIDNX_OD8 = RIDFB_OE0
RIDNX_OE0 = RIDFB_OF0
RIDNX_OF0 = RIDFB_ANT
RIDNX_ANT = RIDFB_GTI
RIDNX_GTI = RIDFB_POK
RIDNX_POK = RIDFB_PIA
RIDNX_PIA = 0			; the last

; rid_nx RIDNXT: the turn list as a table, by turn number: the next turn's
; first bank, 0 after the last (the label on the macro's line names it;
; the speech bank's, after each turn's phrase).
.macro RIDNXT
nx_0	dta RIDNX_XC0,RIDNX_XD8,RIDNX_XE0,RIDNX_XF0
	dta RIDNX_OD8,RIDNX_OE0,RIDNX_OF0
	dta RIDNX_ANT,RIDNX_GTI,RIDNX_POK,RIDNX_PIA
	.if *-nx_0<>RIDTN
	.error "RIDNXT: one entry for each turn number"
	.endif
.endm

; MACHINE xltarget, o800target: to xltarget on an XL/XE (ROM at
; $C000-$CFFF), to o800target on a 400/800: RAM at $C000 (a 64K upgrade: it
; takes a write) or page $C0 floating (its CRC-8 that of a floating bus).
; v0.15's rp_m test (show.asm); needs crc8t and C8FL_C0 (romcrc8.asm). Uses
; A, X and Y.
.macro MACHINE
	lda $C000
	tax
	eor #$FF
	sta $C000
	cmp $C000
	stx $C000
	bne @+
	jmp :2			; RAM: a 400/800
@	ldy #0
	ldx #0
@	tya
	eor.w $C000,x
	tay
	lda crc8t,y
	tay
	inx
	bne @-
	cpy #C8FL_C0
	bne @+
	jmp :2			; floating: a 400/800
@	jmp :1			; ROM: an XL/XE
.endm

; RIDGO: the ROM phase from its first turn: PACTL bit 1 set (in the ROM
; phase), the machine's first turn's first bank, Y = 0.
.macro RIDGO
	lda PACTL
	ora #2
	sta PACTL
	MACHINE rg_xl, rg_8
rg_xl	ldx #RID1XL
	ldy #0
	jmp XBANK
rg_8	ldx #RID1800
	ldy #0
	jmp XBANK
.endm

; RIDEND: out of the ROM phase: PACTL bit 1 clear, the show bank's phase 0
; (the tune from the start, as v0.15's rn_e).
.macro RIDEND
	lda PACTL
	and #$FD
	sta PACTL
	ldx #DEADBK+1
	ldy #0
	jmp XBANK
.endm
