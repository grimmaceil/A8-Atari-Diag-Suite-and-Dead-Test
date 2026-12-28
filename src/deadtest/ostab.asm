; made by tools/mkromid.py from src/common/roms.txt: do not edit
; The OS rows' known chips (row.asm's OSREAD): os_<row>_1 their CRC-8s
; (polynomial $07), os_<row>_2 their sums (ossum), os_<row>_3 the CRC-8s in the
; sums' order (oscol), k = 0 first; OSN_<row> how
; many; OSFL_<row> the CRC-8 of a bus that holds the address's high byte;
; OSATARI Atari's own sets, the first of OE0's and OF0's.
OSATARI	= 4
; OSBLANK: its byte is OSBLANKV in every XL/XE OS with a blank self-test, in no other
OSBLANK	= $C0B8
OSBLANKV	= $C0
OSN_OE0	= 7
OSFL_OE0	= $27
os_OE0_1
	dta $E5,$9B,$AC,$1F,$7F,$88,$34
os_OE0_2
	dta $15,$E0,$37,$72,$C0,$BA,$B2
os_OE0_3
	dta $76,$AD,$42,$AE,$8A,$DD,$1C
OSN_OF0	= 7
OSFL_OF0	= $6F
os_OF0_1
	dta $5E,$AC,$86,$40,$7C,$25,$6B
os_OF0_2
	dta $85,$2B,$D8,$72,$4B,$19,$0D
os_OF0_3
	dta $70,$A9,$A1,$80,$BF,$98,$86
OSN_OD8	= 3
OSFL_OD8	= $EB
os_OD8_1
	dta $FB,$7A,$04
os_OD8_2
	dta $5E,$1A,$D6
os_OD8_3
	dta $E0,$3E,$C7
OSN_XOS	= 27
OSFL_XOS	= $EB
os_XOS_1
	dta $50,$8B,$DE,$4A,$F6,$BD,$45,$34,$20,$F4,$2D,$7A,$EB,$D4,$36,$42
	dta $3F,$CD,$8F,$9F,$4D,$59,$3E,$AE,$D5,$3A,$5A
os_XOS_2
	dta $1C,$37,$F9,$23,$EE,$93,$4C,$AD,$8D,$9B,$50,$0A,$AC,$4F,$CF,$50
	dta $62,$73,$8F,$B0,$90,$79,$3D,$D9,$2C,$65,$61
os_XOS_3
	dta $5C,$E2,$2E,$86,$C5,$28,$8A,$10,$58,$37,$EB,$07,$4E,$09,$F0,$44
	dta $AF,$0E,$43,$03,$D7,$21,$13,$DF,$FB,$FF,$71
OSN_SELF	= 20
OSFL_SELF	= $30
os_SELF_1
	dta $91,$8F,$1B,$AF,$FF,$DC,$B4,$5D,$2D,$A5,$2E,$78,$C8,$9A,$DA,$60
	dta $A9,$33,$22,$FA
os_SELF_2
	dta $8E,$BC,$53,$AF,$D1,$CA,$84,$15,$D0,$65,$02,$C6,$D2,$77,$DC,$DE
	dta $8C,$ED,$A8,$00
os_SELF_3
	dta $F4,$32,$5F,$AA,$81,$D0,$22,$F2,$E1,$11,$21,$5F,$46,$33,$23,$FC
	dta $C9,$30,$7E,$FA
