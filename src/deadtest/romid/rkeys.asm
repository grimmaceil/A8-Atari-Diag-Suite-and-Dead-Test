; The ROM phase's key reader's bank (romid/common.asm; build.py's RIDKEYS,
; RIDKB; the three-ways plan's Task 5): what a turn's kernel show reads
; after each frame, for all eleven turns, in one bank (a bank move, as the
; go bank took the ROM turns' first steps, BB2: the XL/XE display banks are
; at their floor, and the three ways' reader and its rows 22 and 23 are
; more than the one key, START and fire they had). A turn's display bank
; (romid/turn.asm's rdisp) comes here when its frame's last row is drawn,
; with A = its turn's number (T_<T>: which copy of the reader runs is the
; bank to go back to; no RAM, and the reader takes A and X), Y its own (r,
; bit 6 the fresh bit, bit 7 the hold) and V GTIA's console port's answer
; of this frame (frame.asm's row 21, P_GTIA). Entered only at $A003, by
; XBANK, as every ROM-phase bank; assembled from src/deadtest on its own.
;
; The reader (TKEYS; lineshow.asm's WAYS3 is the three ways): first
; P_POKEYQ (IRQST's interrupt bits POKEY's own; IRQEN kept: its bits are
; the display bank's heartbeat and count), failing: back with Y RK_PL (the
; plain show, as a missed heartbeat: no key read from a bus). Then each
; group after its chip's answer at this frame, the console keys (V), the
; keyboard (C5: that probe and the heartbeat), the sticks (P_PIAF here;
; ruling F5: a bad PIA is written by P_PIAF alone):
;   SPACE, START or right   on to the suite, bank 1 proved (GOON: the
;                           console bank's routing, R52), never without it;
;   T, SELECT or down       the next round (RIDEND);
;   F, OPTION or up         the screen off while held;
; each only on a fresh press: Y bit 6, set here on a frame with none of
; them down (with bank 1 not proved the go-on inputs don't count: nothing
; goes on, so a SPACE held keeps no SELECT out), clear at every way into a
; kernel show and out of it (turn.asm), so one held from before a line, or
; stuck, never acts (F4: a SELECT held ended each round's first turn at its
; first frame). No other input acts: not any key, not fire, not left. Then
; back with Y RK_T and A the turn's Y (the display bank's rd_t: its clock),
; DMACTL written here.
; ANTIC meanwhile: the frame's rows are over (the display bank waits for
; row 23's last scan line before it comes), and its jump back to the top is
; the same bytes at the same place here (dtop, DTOPAT: the title row's
; address after it is never fetched, the display bank is in again well
; before the top: the reader takes under 10 scan lines).
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
DDRA	= $D300			; (probe.asm's P_PIAF)
DDRB	= $D301
	icl '../../build/ridbanks.asm'
	icl '../../build/signals.asm'	; (CRUMB_OS: common.asm's RIDGO)
	icl 'romid/common.asm'		; (GOON, RIDEND, RK_T, RK_PL)
	icl 'framemac.asm'		; (KFN, FNTABS, R_STUCK, R_STKM)
	icl 'probe.asm'			; (P_POKEYQ, P_PIAF)
	icl 'lineshow.asm'		; (WAYS3)

; RKPICK T: turn T's copy, by A.
.macro RKPICK
	cmp #T_:1
	bne *+5
	jmp rk_:1
.endm

; TKEYS bank: a turn's look (above), back to its display bank.
.macro TKEYS
	P_POKEYQ tk_pl,1
	WAYS3 rk_gon,rk_end,tk_on
	bvs tk_of
	tya			; none down: a press from now is fresh (bit 6)
	ora #$40
	tay
tk_on	lda #$22		; the screen on
	bne tk_od
tk_of	lda #0			; F, OPTION or up, fresh: off while held
tk_od	sta DMACTL
	tya
	ldy #RK_T
tk_bk	ldx #:1
	jmp XBANK
tk_pl	tya
	ldy #RK_PL
	jmp tk_bk
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp rk_go		; $A003: the only entry (XBANK), A = the turn's number
	rts			; $A006: the OS's init
rk_go	RKPICK XC0
	RKPICK XD8
	RKPICK XE0
	RKPICK XF0
	RKPICK OD8
	RKPICK OE0
	RKPICK OF0
	RKPICK ANT
	RKPICK GTI
	RKPICK POK
	jmp rk_PIA		; (A comes from a constant in ROM, a display bank's
				; RIDTURN: no other number is sent)
rk_gon	GOON
rk_end	RIDEND
fnk	FNTABS			; (WAYS3's tables: framemac.asm's)
fnc	= fnk+4

	.if *>DTOPAT
	.error "the reader's bank: its dispatch runs into dtop (DTOPAT)"
	.endif
	org DTOPAT
dtop	dta $70,$70,$70,$42,a(dtop)	; (the display banks' bytes but the title's
	dta $41,a(dtop)			; address: never fetched here)

rk_XC0	TKEYS RIDTB_XC0
rk_XD8	TKEYS RIDTB_XD8
rk_XE0	TKEYS RIDTB_XE0
rk_XF0	TKEYS RIDTB_XF0
rk_OD8	TKEYS RIDTB_OD8
rk_OE0	TKEYS RIDTB_OE0
rk_OF0	TKEYS RIDTB_OF0
rk_ANT	TKEYS RIDTB_ANT
rk_GTI	TKEYS RIDTB_GTI
rk_POK	TKEYS RIDTB_POK
rk_PIA	TKEYS RIDTB_PIA
RK_X				; (build.py: the room left)
	.if *>$BF00
	.error "the reader's bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
