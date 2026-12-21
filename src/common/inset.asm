; inset: a tape's or disk's start test of its inputs (the three-ways plan's
; Task 2b; Mike: "disk and cassette could employ a similar test at the
; beginning of each tape and the start of the disk version"; the flow-first
; plan's Task 19 put its first half here, the cartridge's inboot's way), as
; the dead test's: the three chips' probes, then the sample of every input
; held now, each stick by its own port; INSTAT and INOK filled (vars.asm).
; From boot.asm after its PIA check, before detect (the PAL flag) and
; anything that reads an input (the boot disk: its RAM piece's boot, RAM8's
; too since the three-ways plan's Task 7; the menu's piece did it for an
; 8K machine before).
; INSTAT's bit 0 the keyboard: POKEY's IRQST reads its idle bits and its
; timer 2 runs out (probe.asm's P_POKEYQ and P_TIMER2: C5, the dead test's
; rule; POKEY loaded this image, but that proves its serial port, not the
; keyboard's reads); bits 2 and 3 the sticks (the PIA: PIABAD 0, piachk's,
; where the image has it); bit 1 GTIA's console port (P_GTIA: its lines
; pulled low read 0, let go one comes up; a GTIA that isn't there reads
; the bus: the flow-first plan's Task 13). The probes leave IRQEN 0:
; SKIPKEY's keyboard latch (boot.asm's entry: S skips the RAM test) on
; again. Then the groups held now (insamp.asm: the sample and the friendly
; warning). Uses A, X, Y, INB and MTMP.
; The cartridge's long memory test (CART without DISK; the three-ways plan's
; Task 6) trusts a group only if the suite that loaded it did too (INSTKP):
; its sticks' trust is the suite's P_PIAF's, this image having no PIACHK.
	.ifdef SYSCODES		; (a system tape, system/main.asm's: the sound, hello
NOFIRES	= 1			; and controls tapes: no RAM test's row 21 to name
	.endif			; a held fire on, so insamp doesn't sample it)
inset	ldy #$0C
	.ifdef PIACHK
	lda PIABAD
	beq is_k
	ldy #0
is_k
	.endif
	P_POKEYQ is_g
	P_TIMER2 is_g
	iny
is_g	P_GTIA is_t
	iny
	iny
is_t
	.if [.def CART] .and [.not .def DISK]
	tya			; the cartridge's long memory test: only the groups
	and INSTKP		; its suite trusted too (hw.asm's INSTKP: the dead
	tay			; test's hand-off, carried on; a group it found held
	.endif			; was told there: no warning again here)
	sty INSTAT
	sty INOK		; (insamp's: the groups to look at)
	.ifdef SKIPKEY
	lda #$40
	sta IRQEN
	.endif
	icl '../common/insamp.asm'	; (ends with rts)
