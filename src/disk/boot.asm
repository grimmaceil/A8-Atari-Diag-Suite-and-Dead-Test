; The boot disk's sectors 1-4 (Atari-diag-boot-disk-scope.md). The OS
; loads them to $0600-$07FF at power-on and calls $0606, with everything
; running. Their loader (dload.asm's DLBOOT: one way, no screen) is in
; place at $0700 (DLDR), where every piece puts its own copy.
; They check the joysticks, then pick the RAM piece by the RAM the OS found
; (RAMTOP: under 16K, only a 400/800, gets RAM8, without the XL/XE parts)
; and load it.

	icl '../common/hw.asm'
	icl '../common/defs.asm'
	icl '../common/vars.asm'

BSS	= $0800		; (the pieces' results page: not set up yet)
DLBOOT	= 1			; (the boot's loader: dload.asm)
RAMTOP_OS = $6A

	opt h-
	org $0600
	.byte 0, 4		; flags, sectors
	.word $0600, bt_rts	; load, init

; (No short check here since the flow-first plan's Task 19: an input is
; read only once its chip answers, so the held inputs are sampled after
; the probes, by the RAM piece's boot (display.asm's inset: RAM16's, and
; RAM8's since the three-ways plan's Task 7); v0.16's short check read the
; sticks' fire and the PIA's port raw here. A sector that won't read
; while this loader runs is tried again by SPACE, START or a stick's right
; read raw: dload.asm's dl_in under DLBOOT.)
	jmp bt_st		; ($0606; the start is after the loader's table, page
				; 7's end: page 6 has the room for wlsrc)
bt_rts	rts
wlsrc	ins '../../build/wrlow-disk.bin'	; (wrlow.asm, for WRLOW: bt_wl)
	.if *-wlsrc>WRLEN
	.error "wrlow: over WRLEN"
	.endif

	icl 'dload.asm'

bt_st	sei
	ldx #WRLEN		; the wait for release's time-out into low RAM
bt_wl	lda wlsrc-1,x		; (WRLOW: every piece's waitrel calls it there; the
	sta WRLOW-1,x		; long test, with a BSS of its own, has its own.
	dex			; WRLEN: a few bytes past it, of the loader's)
	bne bt_wl
	lda #0			; no screen of ours yet: no text while it loads
	sta SCRON
	ldx #P_RAM16
	lda RAMTOP_OS
	cmp #$40
	bcs bt_go
	ldx #P_RAM8
bt_go	lda #6			; the power-on entry
	jmp dchain
	.if *>DMARK
	.error "the boot runs into the long test's mark ($07FE)"
	.endif
	:[$0800-*] .byte 0
