; lscreen: straight before a jump to LNEXT (vars.asm; low.asm's loader, which
; has no room for it), where the includer goes on to load its next part: the
; OS's shadows made this program's screen, so the OS's VBI, which SIO's
; timers need, keeps the picture as it is while the part loads (a blue
; border: at work); CUR the loader's message row, 23 (0 with no screen: no
; messages); then the VBI on and the interrupts let go. As the boot disk's
; loader does (dload.asm's dchain). Not a routine: it falls through. Uses
; A and X.
SDMCTL	= $022F			; the shadows the OS's VBI copies to the chips
SDLSTL	= $0230
CHACT	= $02F3
CHBAS	= $02F4
COLOR1	= $02C5
COLOR2	= $02C6
COLOR4	= $02C8
ATRACT	= $4D
	sei
	lda #0
	sta ATRACT
	sta HDT+1		; (the screen's name goes with this part, its text's: dload.asm's dl_go)
	sta CUR
	sta CUR+1
	ldx SCRON
	beq ls_ns
	lda #<[23*40]
	sta CUR
	lda SCRPG
	clc
	adc #>[23*40]
	sta CUR+1
	lda #$22
ls_ns	sta SDMCTL
	lda #<SCRDL
	sta SDLSTL
	lda SCRPG
	clc
	adc #>SCRDL
	sta SDLSTL+1
	lda #$E0
	sta CHBAS
	lda #2
	sta CHACT
	lda #C_TEXTLUM
	sta COLOR1
	lda #C_TEXTBG
	sta COLOR2
	lda #C_WORK
	sta COLOR4
	lda #$40
	sta NMIEN
	cli
