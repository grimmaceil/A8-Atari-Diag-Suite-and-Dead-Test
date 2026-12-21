; The boot disk's loader (Atari-diag-boot-disk-scope.md, section 8), in
; every piece and in the boot. A piece can't load the next one over itself,
; so dchain sets everything up, copies dl_src to page 7 (DLDR) and runs it
; there: it reads the piece's sectors with the OS's SIOV, turns the
; interrupts off again and enters the piece (or, dfetch, comes back: a data
; piece that loads above the caller).
; Each has only what it uses: DLFETCH (the sound piece, for "hello"; and
; RAM16, which keeps the whole loader) has dfetch; DLBOOT (the boot
; sectors: no screen yet, the loader already in place, one way) has no
; messages, no copy and none of the screen's or the VBI's set-up.
;
; Needs from the includer: BSS (SCRON, SCRPG), hw.asm, defs.asm, and for a
; piece's (not the boot's) vars.asm (the retry's masks: dl_in).
; The disk's layout, build/disktab.asm (tools/mkatr.py): for each piece its
; first sector (dtsl, dtsh), its sector count (dtcnt) and its load page
; (dtpg); every piece loads at a page start and is entered at LOAD+6 (or
; LOAD+9: a RAM piece's "again").

	.ifndef DLBOOT		; (dl_in by the start test's masks: a piece's,
DLOK	= 1			; not the boot's, which runs before it)
	.endif
DLDR	= $0700			; the loader runs here (page 7: free once booted;
DMARK	= $07FE			; $07FE-$07FF: "back from the long test", $5A $A5)
DLOAD	= $0900			; where the pieces load (the results page: $0800)
HELLOAT	= $1C00			; the "hello" recording, packed (16K: up to $2AFF)
P_RAM8	= 0			; the pieces, in disk order (mkatr.py's PIECES)
P_RAM16	= 1
P_MENU	= 2
P_ROM	= 3
P_INPUT	= 4
P_PORTS	= 5
P_SOUND	= 6
P_VIDEO	= 7
P_HELLO	= 8
P_MEM	= 9
P_RESULTS = 10			; (the results page and the final: system/main.asm)
P_CONS	= 11			; (test 3: INPUT had no room for INOK's reads with
				; both tests, the flow-first plan's Task 19; and
				; test 1's result, XT1RES: the three-ways plan's
				; Task 7, the ROM piece had no room for its reads)
P_SUM8	= 12			; (RAM8's summary: tape1/main.asm's SUM8, the
				; three-ways plan's Task 7: RAM8 had no room for
				; the start test and the three ways with it)
XREQ	= BSS+$FC		; why a piece was loaded: 0 the menu, 1-7 that
				; test, 8 the long test, 9 the results,
XT1RES	= 10			; test 1's result (the ROM piece ran it, its page
				; is on the screen: system/common.asm's tend),
XPWRON	= $80			; and the RAM piece's power-on hand-over

DDEVIC	= $0300			; the OS's SIO control block (SIOV changes only
DUNIT	= $0301			; DSTATS)
DCOMND	= $0302
DSTATS	= $0303
DBUFLO	= $0304
DTIMLO	= $0306
DBYTLO	= $0308
DAUX1	= $030A
SIOV	= $E459
SYSVBV	= $E45F			; the OS's own VBI routines (fixed jump-table
	.ifndef XITVBV		; addresses on every OS; the long test has
XITVBV	= $E462			; these two already)
	.endif
	.ifndef VVBLKI
VVBLKI	= $0222
	.endif
VVBLKD	= $0224
SDMCTL	= $022F			; the shadows the OS's VBI copies to the chips
SDLSTL	= $0230
CHACT	= $02F3
CHBAS	= $02F4
COLOR1	= $02C5
COLOR2	= $02C6
COLOR4	= $02C8
ATRACT	= $4D
DLPTR	= $80			; (PTR: the messages' screen row)

	.ifdef DLFETCH
; dfetch: load piece X and come back (the "hello" recording).
dfetch	lda #$FF
	.endif
; dchain: load piece X and enter it at LOAD + A (6 or 9). Never returns.
dchain	pha
	txa
	pha
	sei
	.ifndef DLBOOT		; (the boot's is in place: dl_src is at DLDR)
	ldx #0			; the loader to page 7
dc_cp	lda dl_src,x
	sta DLDR,x
	inx
	cpx #DLLEN
	bne dc_cp
	.endif
	pla			; the piece's first sector and its page straight
	tax			; into the OS's control block, where the loader
	lda dtsl,x		; steps them (SIOV changes only DSTATS: no copy
	sta DAUX1		; of them in page 7, whose 28 bytes dl_in's three
	lda dtsh,x		; ways took: the three-ways plan's Task 7)
	sta DAUX1+1
	lda dtcnt,x
	sta DLDR+[dl_cnt-dl_src]
	lda dtpg,x
	sta DBUFLO+1
	sta DLDR+[dl_vec-dl_src]+1
	pla
	sta DLDR+[dl_vec-dl_src]	; (the entry: LOAD+A; $FF: come back)
	lda #$31			; drive 1, read, 128 bytes
	sta DDEVIC
	lda #1
	sta DUNIT
	lda #$52
	sta DCOMND
	lda #7
	sta DTIMLO
	lda #128
	sta DBYTLO
	lda #0
	sta DBYTLO+1
	sta DBUFLO			; (a piece loads at a page start)
	sta ATRACT			; the shadows, so the OS's VBI keeps the
	sta IRQEN			; screen as it is while the piece loads
	.ifdef DLBOOT			; (SIOV turns on the serial IRQs it needs)
	sta SDMCTL			; the boot: no screen, a yellow border
	lda #C_YELLOW
	sta COLOR4
	.else
	sta DLPTR
	sta DLPTR+1			; (no screen: no messages)
	ldx SCRON
	beq dc_ns
	lda #<[23*40]			; the messages: row 23
	sta DLPTR
	lda SCRPG
	clc
	adc #>[23*40]
	sta DLPTR+1
	lda #$22
dc_ns	sta SDMCTL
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
	lda #C_YELLOW
	sta COLOR4
	.ifndef NOPBCHK
	lda PORTB		; XL/XE: the OS in (SIOV), BASIC out, main RAM:
	cmp PBCTL		; PORTB $FF, unless it reads as PBCTL does (A1 not
	beq dc_pb		; reaching the PIA: both PBCTL, or both DDRB), where
	.endif			; the $FF would land in PBCTL, an interrupt enabled
	lda #$FF		; just before the cli below (the flow-first plan's
	sta PORTB		; Task 7). (400/800: an input port, the write does
dc_pb				; nothing.) NOPBCHK (build.py: no room, 8 bytes):
				; v0.16's write, $FF whatever PORTB reads
	lda #<SYSVBV		; the OS's own VBI (the long test hooks it)
	sta VVBLKI
	lda #>SYSVBV
	sta VVBLKI+1
	lda #<XITVBV
	sta VVBLKD
	lda #>XITVBV
	sta VVBLKD+1
	.endif
	lda #$40
	sta NMIEN
	cli
	jmp DLDR

; ---------------------------------------------------------------------------
; dl_src: runs at DLDR. Branches, and its own bytes by DLDR+offset.
	.ifdef DLBOOT		; the boot: already in place (it isn't copied,
	.if *>DLDR		; so it can't run over itself)
	.error "the boot's code runs into page 7"
	.endif
	:[DLDR-*] .byte 0
	.endif
dl_src
dl_new
	.ifndef DLBOOT
	ldx #dt_load-dl_txt	; LOADING...
	jsr DLDR+[dl_msg-dl_src]
	.endif
dl_rd	lda #$40		; (the sector and where it goes: the control
	sta DSTATS		; block's own DAUX1 and DBUFLO, dchain's)
	jsr SIOV
	bmi dl_err
	inc DAUX1		; the next sector, 128 bytes on
	bne dl_s1
	inc DAUX1+1
dl_s1	lda DBUFLO
	eor #$80
	sta DBUFLO
	bne dl_s2
	inc DBUFLO+1
dl_s2	dec DLDR+[dl_cnt-dl_src]
	bne dl_rd
	sei
	lda #0
	sta NMIEN
	sta IRQEN
	sta SKCTL		; POKEY out of SIO's receive mode, which holds
	lda #3			; voices 3 and 4 silent (as boot.asm, l2stop)
	sta SKCTL
	.ifdef DLFETCH
	lda DLDR+[dl_vec-dl_src]
	cmp #$FF
	bne dl_go
	rts			; dfetch: back to the caller
	.endif
dl_go	jmp (DLDR+[dl_vec-dl_src])

; A sector that won't read (the OS's SIO has tried it again already): red,
; a low tone (on the console speaker too: dl_in) and the message; SPACE,
; START or a stick's right tries it again (the speaker's bit put back by
; the OS's VBI within a frame).
dl_err	lda #C_RED
	sta COLOR4
	lda #F_END
	sta AUDF1
	lda #AUD_ON
	sta AUDC1
	.ifndef DLBOOT
	ldx #dt_err-dl_txt
	jsr DLDR+[dl_msg-dl_src]
	.endif
dl_wr	jsr DLDR+[dl_in-dl_src]	; all let go, then a press
	bne dl_wr
dl_wp	jsr DLDR+[dl_in-dl_src]
	.ifdef DLOK		; with no way left (DLANY 0: every group out or held
	bne dl_ag		; at the start) the sector is tried again by itself
	lda DLANY		; when the OS's frame count's low byte ($14, its VBI
	ora $14			; runs here) comes round to 0: within 4.3 s, the tone
	bne dl_wp		; heard meanwhile (ruling T7-1: a disk error is never
dl_ag				; a dead end)
	.else
	beq dl_wp
	.endif
	lda #AUD_OFF
	sta AUDC1
	lda #C_YELLOW
	sta COLOR4
	jmp DLDR+[dl_new-dl_src]

; dl_in: the retry's three ways (the three-ways plan's spec, ruling R-3W:
; go on = SPACE, START, a stick's right; its Task 7: fire and any other key
; act on nothing). A nonzero (Z clear) while SPACE is down, or when START
; or a right has just gone down: those two only as a new press (dl_fup),
; so one stuck (a short) never holds dl_wr's wait. Its callers loop on it,
; so it also plays dl_err's low tone on the console speaker (G7, the
; design's row 12; the signals' Task 16b): the speaker's bit is VCOUNT's
; bit 4, flipped every 32 scan lines (about 240 Hz: four periods a frame),
; counted by nothing (no RAM, no register kept) and steady through the
; OS's VBI, which sets the bit each frame from the frame's line 248,
; VCOUNT 124, where bit 4 sets it too. CONSOL's key bits (0-2) clear.
; NOSPKERR (build.py: no room in the piece): POKEY's alone, v0.16's.
; Each way only once its chip answered and unless it was held at the start
; (DLOK: a piece's): by the start test's three masks in low RAM
; (vars.asm's DLOKS, DLOKC, DLOKK: insamp.asm makes them from INSTAT, so a
; chip that isn't there, whose bus reads a press at random, or a key held
; from switch-on, which would hold dl_wr's wait for good, is never read;
; the flow-first plan's Task 19, review I10). The masks are ORed in: all
; ones is a way never down. With none left the sector is tried again by
; itself (dl_wp). The boot's own and the disk set's (DLBOOT: before any
; start test; ruling T7-2, the spec's exception) read the three raw: a
; console bus that floats can only lose a way there (START and the rights
; share dl_fup's "all up") or try a sector again by itself, never load
; wrongly.
; How: right is PORTA's bit 3 (stick 1) and 7 (stick 2), 0 = down; the
; other bits and an untrusted port's ORed to 1, so $FF is no right: C. Then
; CONSOL's START (bit 0, 0 = down; its bits 4-7 read 0) with the rest ORed
; to 1 is $FF up, $FE down; adding the carry in, only "START up and no
; right" ($FF + 1) carries out: C set = both up, rolled into bit 0.
dl_in
	.ifndef NOSPKERR
dl_spk	lda VCOUNT
	lsr
	and #8
	sta CONSOL
	.endif
	lda PORTA
	.ifdef DLOK
	ora DLOKS		; ($77: both ports; $F7, $7F: one; $FF: neither)
	.else
	ora #$77
	.endif
	cmp #$FF		; C set: no right down
	lda CONSOL
	.ifdef DLOK
	ora DLOKC		; ($FE: START read; $FF: never down)
	.else
	ora #$FE
	.endif
	adc #0			; C set: START and both rights up
	lda #0
	rol
	tax			; 1: all up now
	eor #1			; down now,
	and DLDR+[dl_fup-dl_src]	; and up at the last look
	stx DLDR+[dl_fup-dl_src]
	bne dl_ix		; a new press
	lda SKSTAT		; bit 2: 0 while a key is down:
	and #4
	bne dl_i0
	lda KBCODE		; SPACE? (with or without SHIFT, CONTROL)
	and #$3F
	.ifdef DLOK
	eor DLOKK		; ($21: SPACE; $FF: the keyboard never read, no
	.else			; code is that)
	eor #$21
	.endif
	beq dl_i1
dl_i0	lda #$FF
dl_i1	eor #$FF		; (SPACE: $FF; else 0)
dl_ix	rts

	.ifndef DLBOOT
; dl_msg: the text at dl_txt+X ($FF ends) on row 23, blanks after it.
dl_msg	lda DLPTR+1
	beq dm_x
	ldy #0
dm_lp	lda DLDR+[dl_txt-dl_src],x
	cmp #$FF
	bne dm_put
	lda #0			; (then blanks to the end of the row)
	dex
dm_put	sta (DLPTR),y
	inx
	iny
	cpy #40
	bne dm_lp
dm_x	rts

dl_txt
dt_load	dta d'LOADING...',$FF
dt_err	dta d'DISK ERROR. SPACE/START/',AR_RT,d'=AGAIN',$FF	; (the stick's right:
				; defs.asm's arrow, the OS's font)
	.endif
dl_cnt	.byte 0			; sectors left
dl_vec	.word 0			; the entry ($FF: come back)
dl_fup	.byte 0			; dl_in: 1 if START and both rights were up at the last look
dl_end
DLLEN	= dl_end-dl_src
	.if DLLEN>DMARK-DLDR
	.error "the disk loader runs into the long test's mark ($07FE)"
	.endif

	.ifdef SETTAB			; (the disk set's boot: its two programs)
	icl '../../build/settab.asm'
	.else
	icl '../../build/disktab.asm'	; (after the loader: in the boot, page 7)
	.endif

; dsum: Z set if this piece's sum is right: every byte from LOAD up to the
; stored sum (CKSUM; CRCFIX after it isn't summed), as tools/mkatr.py sums
; it. Needs the stack and PTR.
	.ifdef WANTDSUM
dsum	lda #0
	sta SUM
	sta SUM+1
	sta PTR
	tay
	lda #>LOAD
	sta PTR+1
ds_lp	lda PTR+1
	cmp #>CKSUM
	bne ds_add
	cpy #<CKSUM
	beq ds_cmp
ds_add	lda (PTR),y
	clc
	adc SUM
	sta SUM
	bcc ds_nc
	inc SUM+1
ds_nc	iny
	bne ds_lp
	inc PTR+1
	bne ds_lp
ds_cmp	lda SUM
	cmp CKSUM
	bne ds_x
	lda SUM+1
	cmp CKSUM+1
ds_x	rts
	.endif
