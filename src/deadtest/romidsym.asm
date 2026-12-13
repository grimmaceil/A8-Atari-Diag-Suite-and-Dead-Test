; made by tools/mkromid.py from src/common/roms.txt: do not edit
; The 8 Mbit's no-RAM ROM phase's symbols, equates only (no bytes: any
; bank may include it); its tables are in romid.asm.

; Turn T's lines (romtext.txt R<T> L<r>, tools/mkdtext.py's DT_R<T>_L<r>):
; a ROM turn's candidates k = 0, 1, ... (Atari first: PASS, else NOT
; ATARI), then RT_<T>_UNK UNKNOWN, _NONE NOT THERE, _UNST UNSTABLE,
; _BIT0 + n BAD BIT n; on OE0 and OF0 _WSET0 + k WRONG SET (Atari set
; k), _SWAP0 + k SWAP (the other socket's candidate k). A chip turn's:
; _OK, _BAD, GTIA's _SKIP (--: ANTIC bad) and the PIA's _RS (BAD:
; REGISTER SELECT: A0 or A1 not reaching it, its RS1 or RS0); POKEY's
; _OK, _NONE (BAD: NOT THERE), _P<v> its parts value v's line and
; _V<v> the line for every v, 0-15 (mkromid.py's pokey_text: Task D2).
; RT_<T>_N: the count.
RT_XC0_UNK	= 24
RT_XC0_NONE	= 25
RT_XC0_UNST	= 26
RT_XC0_BIT0	= 27
RT_XC0_N	= 35
RT_XD8_UNK	= 24
RT_XD8_NONE	= 25
RT_XD8_UNST	= 26
RT_XD8_BIT0	= 27
RT_XD8_N	= 35
RT_XE0_UNK	= 24
RT_XE0_NONE	= 25
RT_XE0_UNST	= 26
RT_XE0_BIT0	= 27
RT_XE0_N	= 35
RT_XF0_UNK	= 24
RT_XF0_NONE	= 25
RT_XF0_UNST	= 26
RT_XF0_BIT0	= 27
RT_XF0_N	= 35
RT_OD8_UNK	= 3
RT_OD8_NONE	= 4
RT_OD8_UNST	= 5
RT_OD8_BIT0	= 6
RT_OD8_N	= 14
RT_OE0_UNK	= 6
RT_OE0_NONE	= 7
RT_OE0_UNST	= 8
RT_OE0_BIT0	= 9
RT_OE0_WSET0	= 17
RT_OE0_SWAP0	= 21
RT_OE0_N	= 27
RT_OF0_UNK	= 6
RT_OF0_NONE	= 7
RT_OF0_UNST	= 8
RT_OF0_BIT0	= 9
RT_OF0_WSET0	= 17
RT_OF0_SWAP0	= 21
RT_OF0_N	= 27
RT_ANT_OK	= 0
RT_ANT_BAD	= 1
RT_ANT_N	= 2
RT_GTI_OK	= 0
RT_GTI_BAD	= 1
RT_GTI_SKIP	= 2
RT_GTI_N	= 3
RT_POK_OK	= 0
RT_POK_NONE	= 1
RT_POK_P01	= 2
RT_POK_P02	= 3
RT_POK_P03	= 4
RT_POK_P04	= 5
RT_POK_P05	= 6
RT_POK_P06	= 7
RT_POK_P07	= 8
RT_POK_P08	= 9
RT_POK_P09	= 10
RT_POK_P10	= 11
RT_POK_P11	= 12
RT_POK_P12	= 13
RT_POK_P14	= 14
RT_POK_V00	= 0
RT_POK_V01	= 2
RT_POK_V02	= 3
RT_POK_V03	= 4
RT_POK_V04	= 5
RT_POK_V05	= 6
RT_POK_V06	= 7
RT_POK_V07	= 8
RT_POK_V08	= 9
RT_POK_V09	= 10
RT_POK_V10	= 11
RT_POK_V11	= 12
RT_POK_V12	= 13
RT_POK_V13	= 1
RT_POK_V14	= 14
RT_POK_V15	= 1
RT_POK_N	= 15
RT_PIA_OK	= 0
RT_PIA_BAD	= 1
RT_PIA_RS	= 2
RT_PIA_N	= 3

; p1 of each region with no chip there (a floating bus: each byte its
; address's high byte): NOT THERE
RFL_C0	= $B7
RFL_D8	= $EB
RFL_E0	= $27
RFL_F0	= $6F

; the 400/800 sockets' candidate counts (romid.asm's r8_<socket>_<p>)
R8_D8_N	= 3
R8_E0_N	= 6
R8_F0_N	= 6

; the machine test's candidate counts (romid.asm's rm_<machine>_<p>)
RM_8_N	= 6
RM_X_N	= 15
