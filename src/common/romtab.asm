; made by tools/mkromid.py from src/common/roms.txt: do not edit
; romtab: the known ROMs, by CRC32, and their names: test 1
; (src/system/t_rom8.asm) includes it. Each table: a count, then
; entries of the CRC32 (low byte first) and a name number (romnames).
; Name numbers: the Atari OS ROMs, then BASIC, then the replacements
; (from ROM_REPL: never a pass; their names inverse). RN_<CRC32>: the
; name number of the list's line with that CRC32. NOXLREPL (a build
; with no room for them: the 8K ROM tape and the boot disk's ROM
; piece) leaves out the XL/XE replacements: such a chip reads as
; unknown there, as any other. ROMGAME (test 1 where it reads the XEGS's
; game, t_rom8.asm): the game's table (tab_game) and its name, the last
; name number (so never with NOXLREPL: the numbers before it are the
; XL/XE replacements').
RN_6A5D766E	= 0	; REV A/B, ANY
RN_C1B3BB02	= 1	; REV A NTSC
RN_72B3FED4	= 2	; REV A PAL
RN_0E86D61D	= 3	; REV B NTSC
RN_0C913DFC	= 4	; REV B PAL
RN_643BCC98	= 5	; REV 1
RN_1F9CD270	= 6	; REV 2
RN_29F133F7	= 7	; REV 3
RN_1EAF4002	= 8	; REV 4
RN_C5C11546	= 9	; 1200XL REV 10
RN_1A1D7B1B	= 10	; 1200XL REV 11
RN_45F47988	= 11	; REV 59
RN_F0A236D3	= 12	; REV 59A
RN_4BEC4DE2	= 13	; BASIC REV A
RN_F0202FB3	= 14	; BASIC REV B
RN_7D684184	= 15	; BASIC REV C
RN_D54388A0	= 16	; FASTCHIP
RN_6B787243	= 17	; NEWELL OSN 6.01
RN_306064D2	= 18	; ALTIRRAOS 3.44
RN_8D208898	= 19	; OS-B FOR XL
RN_BFA09B66	= 20	; OMNIMON XL
RN_64B77137	= 21	; RAMROD XL
RN_E4BF5B98	= 22	; OMNIVIEW XE 5
RN_8CD48719	= 23	; QMEG-OS 3.2
RN_BE2242DA	= 24	; QMEG-OS 4.3
RN_820C9819	= 25	; APE WARP+ OS
RN_BBBCD15C	= 26	; HIAS HISPEED
RN_5B1EADF3	= 27	; ARGS OS 3.0
RN_A991769B	= 28	; SPEEDER+ 1.33N
RN_5CBDC47B	= 29	; ULTRA SPEED OS
RN_41BB4047	= 30	; HIGH CHIP XL
RN_A01830AD	= 31	; BIBOMON
RN_138EEE5E	= 32	; XL FIX
RN_10ABFD80	= 33	; OLDRUNNER
RN_2E2C0630	= 34	; MYIDE 4.3E
RN_2EEE705F	= 35	; ALTIRRAOS 3.44
RN_461DA801	= 36	; ALTIRRAOS 2.80
RN_5166E00B	= 37	; ALTIRRAOS 3.20
RN_0547F499	= 38	; QMEG-OS 4.04
RN_BDCA01FB	= 39	; MISSILE COMMAND
ROM_REPL	= 16	; the first replacement
; 400/800: each chip on its own ($D800-$DFFF, $E000-$EFFF, $F000-$FFFF)
tab_d8	.byte 3
	.dword $6A5D766E
	.byte RN_6A5D766E
	.dword $D54388A0
	.byte RN_D54388A0
	.dword $EB6CA2B6
	.byte RN_306064D2
tab_e0	.byte 7
	.dword $29F64E17
	.byte RN_C1B3BB02
	.dword $8E547F56
	.byte RN_72B3FED4
	.dword $D818F3E8
	.byte RN_0E86D61D
	.dword $6D4BED8D
	.byte RN_0C913DFC
	.dword $20A2B110
	.byte RN_6B787243
	.dword $6F31B50C
	.byte RN_306064D2
	.dword $B189BB5C
	.byte RN_8D208898
tab_f0	.byte 7
	.dword $BC533F0C
	.byte RN_C1B3BB02
	.dword $BE55B413
	.byte RN_72B3FED4
	.dword $C1690A9B
	.byte RN_0E86D61D
	.dword $24F8DFAD
	.byte RN_0C913DFC
	.dword $36817393
	.byte RN_6B787243
	.dword $EC6C641A
	.byte RN_306064D2
	.dword $63530CC3
	.byte RN_8D208898
; XL/XE: the 16K image
	.ifdef NOXLREPL
tab_xl	.byte 8
	.else
tab_xl	.byte 27
	.endif
	.dword $643BCC98
	.byte RN_643BCC98
	.dword $1F9CD270
	.byte RN_1F9CD270
	.dword $29F133F7
	.byte RN_29F133F7
	.dword $1EAF4002
	.byte RN_1EAF4002
	.dword $C5C11546
	.byte RN_C5C11546
	.dword $1A1D7B1B
	.byte RN_1A1D7B1B
	.dword $45F47988
	.byte RN_45F47988
	.dword $F0A236D3
	.byte RN_F0A236D3
	.ifndef NOXLREPL
	.dword $BFA09B66
	.byte RN_BFA09B66
	.dword $64B77137
	.byte RN_64B77137
	.dword $E4BF5B98
	.byte RN_E4BF5B98
	.dword $8CD48719
	.byte RN_8CD48719
	.dword $BE2242DA
	.byte RN_BE2242DA
	.dword $820C9819
	.byte RN_820C9819
	.dword $BBBCD15C
	.byte RN_BBBCD15C
	.dword $5B1EADF3
	.byte RN_5B1EADF3
	.dword $A991769B
	.byte RN_A991769B
	.dword $5CBDC47B
	.byte RN_5CBDC47B
	.dword $41BB4047
	.byte RN_41BB4047
	.dword $A01830AD
	.byte RN_A01830AD
	.dword $138EEE5E
	.byte RN_138EEE5E
	.dword $10ABFD80
	.byte RN_10ABFD80
	.dword $2E2C0630
	.byte RN_2E2C0630
	.dword $2EEE705F
	.byte RN_2EEE705F
	.dword $461DA801
	.byte RN_461DA801
	.dword $5166E00B
	.byte RN_5166E00B
	.dword $0547F499
	.byte RN_0547F499
	.endif
; The halves: the 1200XL's two chips (MAME), and revs 1-4 split from
; the images above (section 10a).
tab_c0h	.byte 6
	.dword $C376D2F2
	.byte RN_643BCC98
	.dword $F1E30A44
	.byte RN_1F9CD270
	.dword $79E0D038
	.byte RN_29F133F7
	.dword $4A3AE4E5
	.byte RN_1EAF4002
	.dword $0391386B
	.byte RN_C5C11546
	.dword $6E29EC8D
	.byte RN_1A1D7B1B
tab_e0h	.byte 6
	.dword $4502AF6F
	.byte RN_643BCC98
	.dword $397BAA67
	.byte RN_1F9CD270
	.dword $2C8B447A
	.byte RN_29F133F7
	.dword $ACCF9678
	.byte RN_1EAF4002
	.dword $B502F1E7
	.byte RN_C5C11546
	.dword $D73CE29A
	.byte RN_1A1D7B1B
tab_bas	.byte 3		; BASIC (the XL/XE's built-in ROM is B or C)
	.dword $4BEC4DE2
	.byte RN_4BEC4DE2
	.dword $F0202FB3
	.byte RN_F0202FB3
	.dword $7D684184
	.byte RN_7D684184
	.ifdef ROMGAME
	.ifdef NOXLREPL
	.error "ROMGAME: not with NOXLREPL (the name numbers)"
	.endif
tab_game	.byte 1		; the XEGS's built-in game ($A000, PORTB bit 6 = 0)
	.dword $BDCA01FB
	.byte RN_BDCA01FB
	.endif

romnames .word nm_6A5D766E, nm_C1B3BB02, nm_72B3FED4, nm_0E86D61D, nm_0C913DFC, nm_643BCC98
	.word nm_1F9CD270, nm_29F133F7, nm_1EAF4002, nm_C5C11546, nm_1A1D7B1B, nm_45F47988
	.word nm_F0A236D3, nm_4BEC4DE2, nm_F0202FB3, nm_7D684184, nm_D54388A0, nm_6B787243
	.word nm_306064D2, nm_8D208898
	.ifndef NOXLREPL
	.word nm_BFA09B66, nm_64B77137, nm_E4BF5B98, nm_8CD48719, nm_BE2242DA, nm_820C9819
	.word nm_BBBCD15C, nm_5B1EADF3, nm_A991769B, nm_5CBDC47B, nm_41BB4047, nm_A01830AD
	.word nm_138EEE5E, nm_10ABFD80, nm_2E2C0630, nm_306064D2, nm_461DA801, nm_5166E00B
	.word nm_0547F499
	.endif
	.ifdef ROMGAME
	.word nm_BDCA01FB
	.endif
nm_6A5D766E	dta d'A/B, ANY',$FF
nm_C1B3BB02	dta d'A NTSC',$FF
nm_72B3FED4	dta d'A PAL',$FF
nm_0E86D61D	dta d'B NTSC',$FF
nm_0C913DFC	dta d'B PAL',$FF
nm_643BCC98	dta d'1',$FF
nm_1F9CD270	dta d'2',$FF
nm_29F133F7	dta d'3',$FF
nm_1EAF4002	dta d'4',$FF
nm_C5C11546	dta d'10 1200XL',$FF
nm_1A1D7B1B	dta d'11 1200XL',$FF
nm_45F47988	dta d'59',$FF
nm_F0A236D3	dta d'59A',$FF
nm_4BEC4DE2	dta d'A',$FF
nm_F0202FB3	dta d'B',$FF
nm_7D684184	dta d'C',$FF
nm_D54388A0	dta d'FASTCHIP'*,$FF
nm_6B787243	dta d'NEWELL OSN 6.01'*,$FF
nm_306064D2	dta d'ALTIRRAOS 3.44'*,$FF
nm_8D208898	dta d'OS-B FOR XL'*,$FF
	.ifndef NOXLREPL
nm_BFA09B66	dta d'OMNIMON XL'*,$FF
nm_64B77137	dta d'RAMROD XL'*,$FF
nm_E4BF5B98	dta d'OMNIVIEW XE 5'*,$FF
nm_8CD48719	dta d'QMEG-OS 3.2'*,$FF
nm_BE2242DA	dta d'QMEG-OS 4.3'*,$FF
nm_820C9819	dta d'APE WARP+ OS'*,$FF
nm_BBBCD15C	dta d'HIAS HISPEED'*,$FF
nm_5B1EADF3	dta d'ARGS OS 3.0'*,$FF
nm_A991769B	dta d'SPEEDER+ 1.33N'*,$FF
nm_5CBDC47B	dta d'ULTRA SPEED OS'*,$FF
nm_41BB4047	dta d'HIGH CHIP XL'*,$FF
nm_A01830AD	dta d'BIBOMON'*,$FF
nm_138EEE5E	dta d'XL FIX'*,$FF
nm_10ABFD80	dta d'OLDRUNNER'*,$FF
nm_2E2C0630	dta d'MYIDE 4.3E'*,$FF
nm_461DA801	dta d'ALTIRRAOS 2.80'*,$FF
nm_5166E00B	dta d'ALTIRRAOS 3.20'*,$FF
nm_0547F499	dta d'QMEG-OS 4.04'*,$FF
	.endif
	.ifdef ROMGAME
nm_BDCA01FB	dta d'MISSILE COMMAND',$FF
	.endif
