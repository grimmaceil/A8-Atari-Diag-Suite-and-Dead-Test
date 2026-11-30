; The cartridge's chips bank (CHIPBK, build.py's build_car: the first bank
; after the word banks): chipchk (common/chipchk.asm, D3's FX5), the dead
; test's quick chip probes again after the suite's RAM test, in a bank of
; its own (ruling R58: bank 0 had 107 bytes left, and FX9's boot changes go
; there too; the cartridge's banks are free). Nothing else is here.
;   $A000  jmp $BFE0   power-on in this bank: on to bank 0 (the tail)
;   $A003  jmp $BFE0   (nothing switches here by XBANK: the same)
;   $A006  jmp chipchk bank 0's call: stage 2's chips copies its stub to low
;                      RAM (UCAT), which switches this bank in, JSRs here and
;                      switches bank 0 back; A = the parts found bad
; It runs with the RAM test's screen up (the display list and the text in
; RAM), so its font is here too, at the address bank 0's is (SFONT,
; characters 0-63, all the RAM test's screen shows): ANTIC fetches it from
; this bank while it is in, the screen stays readable across the switch,
; and GTIA's collision probe finds the title bar's lit pixels (with no font
; there they would read as $FF bytes: inverse, unlit). deadtest.py --layout
; checks the copy. Test 1's self-check (t_rom.asm's selfchk) covers this
; bank's CRC32 as every code bank's.
	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/defs.asm'
CHIPBANK = CHIPBK		; this bank's number (build.py's -d:CHIPBK), in
				; the labels for the checks (deadtest.py --layout)

	opt h-f+		; (the font at SFONT: the gap before it filled)
	org $A000
	jmp $BFE0		; power-on in this bank: on to bank 0 (the tail)
	jmp $BFE0		; (no XBANK entry)
	jmp chipchk		; $A006: bank 0's stub (tape1/stage2.asm's chips)

	icl '../common/chipchk.asm'

CODEEND				; (build.py: the room left before the font)
	.if *>SFONT
	.error "the chips' bank runs into its font (SFONT)"
	.endif
	org SFONT
	ins '../../build/sfont.bin',0,$200
	.if *>$BF00
	.error "the chips' bank is over $BEFF (its CRC32's end)"
	.endif
BSS	= $0800			; in RAM: the suite's page (DISPOK)
