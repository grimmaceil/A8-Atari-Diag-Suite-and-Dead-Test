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
