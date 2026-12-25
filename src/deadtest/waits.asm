; The cartridge's waits for a row of the picture (row.asm, page.asm). Every one is counted: a
; VCOUNT that never reads what it looks for (an ANTIC partly dead) never stops the round; the
; frame is wrong then, and ANTIC's own line says why. (The standalone's: framemac.asm.)

; WAITROW r: to the start of row r's first scan line (WAITLAST r, then a
; line sync). Uses A and X.
.macro WAITROW
	WAITLAST :1
	sta WSYNC
.endm

; WAITLAST r: to the last scan line of the row before row r: VCOUNT 15+4r
; is that row's last two lines, then a line sync. VCOUNT's tries are
; counted in X: 256 (about 25 lines with the screen off, 40 with it on; a
; row is 8), then on. A row whose colour goes in X works it out after
; this, in that last line, then a line sync and stx COLPF2. Uses A and X.
.macro WAITLAST
	ldx #0
	lda #15+4*:1
wl_t	cmp VCOUNT
	beq wl_x
	dex
	bne wl_t
wl_x
	sta WSYNC
.endm

; WAITVC v: to VCOUNT v, from anywhere in the frame: read at once, then
; every second line (each value once, as row.asm's VTRY reads it),
; 256 tries (510 lines: a PAL frame is 312), then on. Uses A and X.
.macro WAITVC
	lda #:1
	ldx #0			; (Z set: the first read at once)
	beq wv_r
wv_t	sta WSYNC
	sta WSYNC
wv_r	cmp VCOUNT
	beq wv_x
	dex
	bne wv_t
wv_x
.endm
