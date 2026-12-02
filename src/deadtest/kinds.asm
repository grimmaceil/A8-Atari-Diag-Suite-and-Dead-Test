; The tune's kinds and the codes this build takes, shared by the banks
; that play the dead test's codes (no bytes: numbers and build/signals.asm's
; macros): the show bank (show.asm, and the standalone's) and the speaker's
; bank (spkbank.asm, SPKBK: the flow-first plan's Task 1, call C2). Each
; includes this file before its tables and before skind.asm, the position
; logic they share, which reads these numbers.

; The tones (kinds T_ALONG 0 to T_DM3 10 as report.asm's tt_* tables,
; from the same file, src/common/signals.txt) and a silent one (T_PAUSE,
; ~1 s); lengths in POKEY timer counts with voices 3 and 4 joined:
; report.asm's units (256 scan lines, 16.3 ms) x 1042 at 64 kHz, or x 256
; at 15 kHz (a scan line a count).
T_ALONG	= 0			; (defs.asm's numbers: the table's order)
T_BSHORT = 1
T_END	= 2
T_J1	= 3
T_DM1	= 8
T_PAUSE	= 11
T_RLONG	= 12			; the ROM test's code (test 1, item 3): lower
T_RSHORT = 13			; tones, as report.asm's
; The signals' Task 15's (not the standalone's: its table ends at T_RSHORT,
; mksignals.py's DEAD_STD): the chip marker's two blips, and the kinds
; whose quiet is a code's other gaps (gaps are kinds, not positions: G5,
; G6): a count's last beep, with 1.4 s after it (between where and what,
; before the closer), and the fourth with more after it, 0.6 s (in fours).
T_MK1	= 14			; the marker: two blips, 0.1 s apart, 0.4 s
				; before the first long beep (T_MK1+1)
T_ALONG7 = 16			; long, short, ROM test long, ROM test short:
T_BSHORT3 = 17			; the last (7: 1.4 s after it), or the fourth
T_BSHORT7 = 18			; with more after it (3: 0.6 s)
T_RLONG3 = 19
T_RLONG7 = 20
T_RSHORT7 = 21
T_KINDS	= 22			; (the 8 Mbit's table: sk_ctl's and sp_gq's size)
OSREPL	= 16			; romtab.asm's ROM_REPL, the first replacement's
				; name number (skr: an OS chip's part; not
				; assembled here: deadtest.py --static checks it
				; in both banks)
; The tables are made from src/common/signals.txt by tools/mksignals.py,
; which build.py runs first: build/signals.asm's macros (main.asm includes
; it in every dead bank), which also check the T_* numbers above against
; the layout. Not to be edited here: the signals' G11.
; v0.16's codes, kept (signals.txt's [alternates]: build.py --signals v16,
; --signal NAME=v16): 1 takes v0.16's code (skind.asm), as the 8K
; standalone always does (no room for the new: mksignals.py's STANDALONE,
; its flags SG_STD_*). V16_CHIP: no marker, the OS three short for any
; part, GTIA ANTIC's code (chipcodes.v16). V16_GROUP: every count played
; straight, no kind for a count's last or fourth (grouping.v16; its gaps
; are all 0.2 s then). V16_NORAM: bank 1 with no RAM as bank 1's D0
; (bank1noram.v16).
	.ifdef STANDALONE
V16_CHIP = SG_STD_CHIPCODES_V16
V16_GROUP = SG_STD_GROUPING_V16
V16_NORAM = SG_STD_BANK1NORAM_V16
	.if [V16_CHIP=0] .or [V16_GROUP=0] .or [V16_NORAM=0]
	.error "the 8K standalone has no room for the new codes: mksignals.py's STANDALONE takes chipcodes.v16, grouping.v16 and bank1noram.v16"
	.endif
	.else
V16_CHIP = SG_CHIPCODES_V16
V16_GROUP = SG_GROUPING_V16
V16_NORAM = SG_BANK1NORAM_V16
	.endif
