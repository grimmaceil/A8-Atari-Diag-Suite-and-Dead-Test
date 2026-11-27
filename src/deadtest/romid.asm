; made by tools/mkromid.py from src/common/roms.txt: do not edit
; The 8 Mbit's no-RAM ROM phase's tables (its symbols: romidsym.asm):
; p1 = CRC-8 polynomial $07, p2 = $1D (init 0, crc = table[crc EOR
; byte]), each region in the ROM's own byte order. Each table is
; assembled only where RID_NEED_<its label> is defined before this file
; is included (romid/logic.asm's RIDNEED): a read bank (tools/mkrread.py)
; gets the tables its code names, and no others.

; the CRC-8 tables: p1 (rid_t1), p2 (rid_t2)
	.ifdef RID_NEED_RID_T1
rid_t1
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
	.endif
	.ifdef RID_NEED_RID_T2
rid_t2
	dta $00,$1D,$3A,$27,$74,$69,$4E,$53,$E8,$F5,$D2,$CF,$9C,$81,$A6,$BB
	dta $CD,$D0,$F7,$EA,$B9,$A4,$83,$9E,$25,$38,$1F,$02,$51,$4C,$6B,$76
	dta $87,$9A,$BD,$A0,$F3,$EE,$C9,$D4,$6F,$72,$55,$48,$1B,$06,$21,$3C
	dta $4A,$57,$70,$6D,$3E,$23,$04,$19,$A2,$BF,$98,$85,$D6,$CB,$EC,$F1
	dta $13,$0E,$29,$34,$67,$7A,$5D,$40,$FB,$E6,$C1,$DC,$8F,$92,$B5,$A8
	dta $DE,$C3,$E4,$F9,$AA,$B7,$90,$8D,$36,$2B,$0C,$11,$42,$5F,$78,$65
	dta $94,$89,$AE,$B3,$E0,$FD,$DA,$C7,$7C,$61,$46,$5B,$08,$15,$32,$2F
	dta $59,$44,$63,$7E,$2D,$30,$17,$0A,$B1,$AC,$8B,$96,$C5,$D8,$FF,$E2
	dta $26,$3B,$1C,$01,$52,$4F,$68,$75,$CE,$D3,$F4,$E9,$BA,$A7,$80,$9D
	dta $EB,$F6,$D1,$CC,$9F,$82,$A5,$B8,$03,$1E,$39,$24,$77,$6A,$4D,$50
	dta $A1,$BC,$9B,$86,$D5,$C8,$EF,$F2,$49,$54,$73,$6E,$3D,$20,$07,$1A
	dta $6C,$71,$56,$4B,$18,$05,$22,$3F,$84,$99,$BE,$A3,$F0,$ED,$CA,$D7
	dta $35,$28,$0F,$12,$41,$5C,$7B,$66,$DD,$C0,$E7,$FA,$A9,$B4,$93,$8E
	dta $F8,$E5,$C2,$DF,$8C,$91,$B6,$AB,$10,$0D,$2A,$37,$64,$79,$5E,$43
	dta $B2,$AF,$88,$95,$C6,$DB,$FC,$E1,$5A,$47,$60,$7D,$2E,$33,$14,$09
	dta $7F,$62,$45,$58,$0B,$16,$31,$2C,$97,$8A,$AD,$B0,$E3,$FE,$D9,$C4
	.endif

; XL/XE: rx_<region>_<p>: entry y = candidate (y AND $1F)'s CRC-8 (Y =
; bad<<7 | turn<<5 | k; $00 past the last). The candidates k:
;   0 REV 1           $643BCC98  $C000 p1 $10 p2 $65
;   1 REV 2           $1F9CD270  $C000 p1 $5E p2 $82
;   2 REV 3           $29F133F7  $C000 p1 $21 p2 $C8
;   3 REV 4           $1EAF4002  $C000 p1 $5D p2 $BF
;   4 1200XL REV 10   $C5C11546  $C000 p1 $14 p2 $88
;   5 1200XL REV 11   $1A1D7B1B  $C000 p1 $A1 p2 $8E
;   6 REV 59          $45F47988  $C000 p1 $45 p2 $2E
;   7 REV 59A         $F0A236D3  $C000 p1 $2D p2 $39
;   8 OMNIMON XL      $BFA09B66  $C000 p1 $EC p2 $FC
;   9 RAMROD XL       $64B77137  $C000 p1 $08 p2 $97
;  10 OMNIVIEW XE 5   $E4BF5B98  $C000 p1 $1E p2 $06
;  11 QMEG-OS 3.2     $8CD48719  $C000 p1 $56 p2 $F5
;  12 QMEG-OS 4.3     $BE2242DA  $C000 p1 $FC p2 $04
;  13 APE WARP+ OS    $820C9819  $C000 p1 $FC p2 $67
;  14 HIAS HISPEED    $BBBCD15C  $C000 p1 $B1 p2 $40
;  15 ARGS OS 3.0     $5B1EADF3  $C000 p1 $05 p2 $E4
;  16 SPEEDER+ 1.33N  $A991769B  $C000 p1 $99 p2 $73
;  17 ULTRA SPEED OS  $5CBDC47B  $C000 p1 $10 p2 $DB
;  18 HIGH CHIP XL    $41BB4047  $C000 p1 $EC p2 $C2
;  19 BIBOMON         $A01830AD  $C000 p1 $5A p2 $BF
;  20 XL FIX          $138EEE5E  $C000 p1 $CC p2 $38
;  21 OLDRUNNER       $10ABFD80  $C000 p1 $8E p2 $5B
;  22 MYIDE 4.3E      $2E2C0630  $C000 p1 $5F p2 $24
;  23 ALTIRRAOS 3.44  $2EEE705F  $C000 p1 $3F p2 $C5
	.ifdef RID_NEED_RX_C0_1
rx_C0_1
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	dta $10,$5E,$21,$5D,$14,$A1,$45,$2D,$EC,$08,$1E,$56,$FC,$FC,$B1,$05
	dta $99,$10,$EC,$5A,$CC,$8E,$5F,$3F,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_C0_2
rx_C0_2
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $65,$82,$C8,$BF,$88,$8E,$2E,$39,$FC,$97,$06,$F5,$04,$67,$40,$E4
	dta $73,$DB,$C2,$BF,$38,$5B,$24,$C5,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_D8_1
rx_D8_1
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	dta $D7,$D7,$D7,$D7,$D7,$D7,$D7,$D7,$20,$20,$20,$D7,$D7,$D7,$7A,$D7
	dta $D7,$7A,$D7,$FB,$FB,$FB,$D7,$04,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_D8_2
rx_D8_2
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	dta $12,$12,$12,$12,$12,$12,$12,$12,$4E,$4E,$4E,$12,$12,$12,$50,$12
	dta $12,$50,$12,$9D,$9D,$9D,$12,$F5,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_E0_1
rx_E0_1
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	dta $B1,$84,$A8,$A8,$AA,$FE,$FF,$7C,$AA,$AA,$4E,$7C,$0D,$57,$0E,$3C
	dta $B8,$A1,$8E,$B8,$04,$B8,$82,$96,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_E0_2
rx_E0_2
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	dta $A8,$2C,$12,$12,$4B,$EF,$A3,$30,$A6,$A6,$EA,$1E,$63,$95,$71,$42
	dta $5E,$F5,$DF,$0C,$52,$0C,$A3,$7C,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_F0_1
rx_F0_1
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	dta $C7,$37,$1F,$26,$8D,$53,$7B,$2B,$5B,$5B,$D5,$28,$51,$01,$F9,$41
	dta $DB,$FC,$39,$9D,$0F,$9D,$BA,$4D,$00,$00,$00,$00,$00,$00,$00,$00
	.endif
	.ifdef RID_NEED_RX_F0_2
rx_F0_2
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	dta $DD,$3B,$E9,$D8,$FE,$B8,$6A,$D7,$3C,$3C,$20,$A3,$2F,$CD,$A4,$AA
	dta $88,$D3,$C7,$E4,$90,$E4,$F3,$25,$00,$00,$00,$00,$00,$00,$00,$00
	.endif

; 400/800: r8_<socket>_<p>: each candidate's CRC-8 of its chip, k = 0 first
; (R8_<socket>_N of them: romidsym.asm)
	.ifdef RID_NEED_R8_D8_1
r8_D8_1
	dta $FB	; 0 REV A/B, ANY $6A5D766E
	dta $7A	; 1 FASTCHIP $D54388A0
	dta $04	; 2 ALTIRRAOS 3.44 $EB6CA2B6
	.endif
	.ifdef RID_NEED_R8_D8_2
r8_D8_2
	dta $9D	; 0 REV A/B, ANY $6A5D766E
	dta $50	; 1 FASTCHIP $D54388A0
	dta $F5	; 2 ALTIRRAOS 3.44 $EB6CA2B6
	.endif
	.ifdef RID_NEED_R8_E0_1
r8_E0_1
	dta $E5	; 0 REV A NTSC $29F64E17
	dta $9B	; 1 REV A PAL $8E547F56
	dta $AC	; 2 REV B NTSC $D818F3E8
	dta $1F	; 3 REV B PAL $6D4BED8D
	dta $7F	; 4 NEWELL OSN 6.01 $20A2B110
	dta $88	; 5 ALTIRRAOS 3.44 $6F31B50C
	.endif
	.ifdef RID_NEED_R8_E0_2
r8_E0_2
	dta $87	; 0 REV A NTSC $29F64E17
	dta $48	; 1 REV A PAL $8E547F56
	dta $F2	; 2 REV B NTSC $D818F3E8
	dta $8C	; 3 REV B PAL $6D4BED8D
	dta $55	; 4 NEWELL OSN 6.01 $20A2B110
	dta $05	; 5 ALTIRRAOS 3.44 $6F31B50C
	.endif
	.ifdef RID_NEED_R8_F0_1
r8_F0_1
	dta $5E	; 0 REV A NTSC $BC533F0C
	dta $AC	; 1 REV A PAL $BE55B413
	dta $86	; 2 REV B NTSC $C1690A9B
	dta $40	; 3 REV B PAL $24F8DFAD
	dta $7C	; 4 NEWELL OSN 6.01 $36817393
	dta $25	; 5 ALTIRRAOS 3.44 $EC6C641A
	.endif
	.ifdef RID_NEED_R8_F0_2
r8_F0_2
	dta $D1	; 0 REV A NTSC $BC533F0C
	dta $F4	; 1 REV A PAL $BE55B413
	dta $C5	; 2 REV B NTSC $C1690A9B
	dta $91	; 3 REV B PAL $24F8DFAD
	dta $F0	; 4 NEWELL OSN 6.01 $36817393
	dta $0C	; 5 ALTIRRAOS 3.44 $EC6C641A
	.endif

; the machine test (romid/logic.asm's RMKEY): rm_<machine>_<p>: the CRC-8s of
; $F000-$F7FF of each 400/800 $F000 chip (rm_8: its lower half) and of
; each XL/XE image (rm_x), each pair once (RM_<machine>_N of them:
; romidsym.asm)
	.ifdef RID_NEED_RM_8_1
rm_8_1
	dta $15	; 0 REV A NTSC
	dta $B9	; 1 REV A PAL
	dta $A5	; 2 REV B NTSC
	dta $09	; 3 REV B PAL
	dta $21	; 4 NEWELL OSN 6.01
	dta $16	; 5 ALTIRRAOS 3.44
	.endif
	.ifdef RID_NEED_RM_8_2
rm_8_2
	dta $03	; 0 REV A NTSC
	dta $98	; 1 REV A PAL
	dta $46	; 2 REV B NTSC
	dta $DD	; 3 REV B PAL
	dta $FA	; 4 NEWELL OSN 6.01
	dta $77	; 5 ALTIRRAOS 3.44
	.endif
	.ifdef RID_NEED_RM_X_1
rm_x_1
	dta $E2	; 0 REV 1
	dta $80	; 1 REV 2
	dta $65	; 2 1200XL REV 10
	dta $80	; 3 1200XL REV 11
	dta $5C	; 4 REV 59
	dta $A2	; 5 REV 59A
	dta $AF	; 6 OMNIMON XL
	dta $BE	; 7 OMNIVIEW XE 5
	dta $7B	; 8 QMEG-OS 3.2
	dta $2E	; 9 ULTRA SPEED OS
	dta $14	; 10 HIGH CHIP XL
	dta $68	; 11 BIBOMON
	dta $BC	; 12 XL FIX
	dta $91	; 13 MYIDE 4.3E
	dta $F6	; 14 ALTIRRAOS 3.44
	.endif
	.ifdef RID_NEED_RM_X_2
rm_x_2
	dta $86	; 0 REV 1
	dta $A3	; 1 REV 2
	dta $08	; 2 1200XL REV 10
	dta $54	; 3 1200XL REV 11
	dta $FD	; 4 REV 59
	dta $D8	; 5 REV 59A
	dta $A4	; 6 OMNIMON XL
	dta $70	; 7 OMNIVIEW XE 5
	dta $9F	; 8 QMEG-OS 3.2
	dta $15	; 9 ULTRA SPEED OS
	dta $17	; 10 HIGH CHIP XL
	dta $DE	; 11 BIBOMON
	dta $87	; 12 XL FIX
	dta $8C	; 13 MYIDE 4.3E
	dta $DF	; 14 ALTIRRAOS 3.44
	.endif
