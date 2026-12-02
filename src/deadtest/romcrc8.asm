; made by tools/mkromid.py from src/common/roms.txt: do not edit
; v0.15's no-RAM chip phase (rphase, no longer built: the ROM phase took
; its place). No image assembles this table now (0.16 took it out of
; the show bank, for room); kept for the record:
; the CRC-8 (polynomial $07, init 0, crc = table[crc EOR byte]) of each
; Atari production OS chip in the order rphase reads with no RAM: one X loop
; of 256, the chip's pages inside it (byte X of every page, then X+1);
; the XL/XE image without $D000-$D7FF (the self-test ROM). A count then
; the CRC-8s; and of a floating bus (every byte its own page number:
; the chip not there).
c8_d8	dta 1
	dta $E0		; CRC32 $6A5D766E: REV A/B, ANY
c8_e0	dta 4
	dta $76		; CRC32 $29F64E17: REV A NTSC
	dta $AD		; CRC32 $8E547F56: REV A PAL
	dta $42		; CRC32 $D818F3E8: REV B NTSC
	dta $AE		; CRC32 $6D4BED8D: REV B PAL
c8_f0	dta 4
	dta $70		; CRC32 $BC533F0C: REV A NTSC
	dta $A9		; CRC32 $BE55B413: REV A PAL
	dta $A1		; CRC32 $C1690A9B: REV B NTSC
	dta $80		; CRC32 $24F8DFAD: REV B PAL
c8_xl	dta 8
	dta $5C		; CRC32 $643BCC98: REV 1
	dta $E2		; CRC32 $1F9CD270: REV 2
	dta $2E		; CRC32 $29F133F7: REV 3
	dta $86		; CRC32 $1EAF4002: REV 4
	dta $C5		; CRC32 $C5C11546: 1200XL REV 10
	dta $28		; CRC32 $1A1D7B1B: 1200XL REV 11
	dta $8A		; CRC32 $45F47988: REV 59
	dta $10		; CRC32 $F0A236D3: REV 59A
C8FL_D8	= $17	; a floating bus
C8FL_E0	= $3A	; a floating bus
C8FL_F0	= $72	; a floating bus
C8FL_XL	= $53	; a floating bus
C8FL_C0	= $A3	; a floating bus
crc8t			; the CRC-8 table
	dta $00,$07,$0E,$09,$1C,$1B,$12,$15,$38,$3F,$36,$31,$24,$23,$2A,$2D
	dta $70,$77,$7E,$79,$6C,$6B,$62,$65,$48,$4F,$46,$41,$54,$53,$5A,$5D
	dta $E0,$E7,$EE,$E9,$FC,$FB,$F2,$F5,$D8,$DF,$D6,$D1,$C4,$C3,$CA,$CD
	dta $90,$97,$9E,$99,$8C,$8B,$82,$85,$A8,$AF,$A6,$A1,$B4,$B3,$BA,$BD
	dta $C7,$C0,$C9,$CE,$DB,$DC,$D5,$D2,$FF,$F8,$F1,$F6,$E3,$E4,$ED,$EA
	dta $B7,$B0,$B9,$BE,$AB,$AC,$A5,$A2,$8F,$88,$81,$86,$93,$94,$9D,$9A
	dta $27,$20,$29,$2E,$3B,$3C,$35,$32,$1F,$18,$11,$16,$03,$04,$0D,$0A
	dta $57,$50,$59,$5E,$4B,$4C,$45,$42,$6F,$68,$61,$66,$73,$74,$7D,$7A
	dta $89,$8E,$87,$80,$95,$92,$9B,$9C,$B1,$B6,$BF,$B8,$AD,$AA,$A3,$A4
	dta $F9,$FE,$F7,$F0,$E5,$E2,$EB,$EC,$C1,$C6,$CF,$C8,$DD,$DA,$D3,$D4
	dta $69,$6E,$67,$60,$75,$72,$7B,$7C,$51,$56,$5F,$58,$4D,$4A,$43,$44
	dta $19,$1E,$17,$10,$05,$02,$0B,$0C,$21,$26,$2F,$28,$3D,$3A,$33,$34
	dta $4E,$49,$40,$47,$52,$55,$5C,$5B,$76,$71,$78,$7F,$6A,$6D,$64,$63
	dta $3E,$39,$30,$37,$22,$25,$2C,$2B,$06,$01,$08,$0F,$1A,$1D,$14,$13
	dta $AE,$A9,$A0,$A7,$B2,$B5,$BC,$BB,$96,$91,$98,$9F,$8A,$8D,$84,$83
	dta $DE,$D9,$D0,$D7,$C2,$C5,$CC,$CB,$E6,$E1,$E8,$EF,$FA,$FD,$F4,$F3
