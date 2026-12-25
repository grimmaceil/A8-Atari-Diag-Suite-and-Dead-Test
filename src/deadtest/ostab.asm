; made by tools/mkromid.py from src/common/roms.txt: do not edit
; The OS rows' known chips (row.asm's OSREAD): os_<row>_1 their CRC-8s
; (polynomial $07), os_<row>_2 their sums (ossum), k = 0 first; OSN_<row> how
; many; OSFL_<row> the CRC-8 of a bus that holds the address's high byte;
; OSATARI Atari's own sets, the first of OE0's and OF0's.
OSATARI	= 4
OSN_OE0	= 6
OSFL_OE0	= $27
os_OE0_1
	dta $E5,$9B,$AC,$1F,$7F,$88
os_OE0_2
	dta $15,$E0,$37,$72,$C0,$BA
OSN_OF0	= 6
OSFL_OF0	= $6F
os_OF0_1
	dta $5E,$AC,$86,$40,$7C,$25
os_OF0_2
	dta $85,$2B,$D8,$72,$4B,$19
OSN_OD8	= 3
OSFL_OD8	= $EB
os_OD8_1
	dta $FB,$7A,$04
os_OD8_2
	dta $5E,$1A,$D6
OSN_XOS	= 24
OSFL_XOS	= $EB
os_XOS_1
	dta $50,$8B,$DE,$4A,$F6,$BD,$45,$34,$20,$F4,$2D,$7A,$EB,$D4,$36,$42
	dta $3F,$CD,$8F,$9F,$4D,$59,$3E,$AE
os_XOS_2
	dta $1C,$37,$F9,$23,$EE,$93,$4C,$AD,$8D,$9B,$50,$0A,$AC,$4F,$CF,$50
	dta $62,$73,$8F,$B0,$90,$79,$3D,$D9
OSN_SELF	= 17
OSFL_SELF	= $30
os_SELF_1
	dta $91,$8F,$1B,$AF,$FF,$DC,$B4,$5D,$2D,$A5,$2E,$78,$C8,$9A,$DA,$60
	dta $FA
os_SELF_2
	dta $8E,$BC,$53,$AF,$D1,$CA,$84,$15,$D0,$65,$02,$C6,$D2,$77,$DC,$DE
	dta $00
os_t1			; the CRC-8 table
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
