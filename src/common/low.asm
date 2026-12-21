; The 8K tapes' block in low RAM (vars.asm's PARTS, LOWAT; the three-ways
; plan's Task 8): what an 8K tape's parts share and none can hold, at a
; place no part loads over. Assembled by itself at LOWAT (build.py:
; build/low-tape.bin, and build/low-disk.bin with DSKLD for the disk set's
; copies); the start part (part1.asm) has it in its image and copies it
; down once low RAM passed. $0480-$07FF: above the cassette buffer's end
; ($047F), tested by the start part's low RAM test (and put back by every
; later one: the RAM tape's, the memory test's passes), read by no OS call
; this makes. A part's own tests may use it once their start test has run
; (test 1's tables, test 7's players, the memory test's log): only the RAM
; tape's program calls it again (LINSET at each test again, LNEXT for its
; stage 2).
;   LNEXT   load the next part and enter it at its LOAD+6. A: the page it
;           must load at; the caller has made the OS's shadows the screen's
;           and let the interrupts go (lscreen.asm, no room for it here).
;           Never returns.
;   LINSET  the start test (inset.asm, insamp.asm: the chips' probes, the
;           wait for every input up, the held sample; INSTAT and INOK in
;           the parts' BSS page, PBSSPG, and the loader's retry masks,
;           DLOKK, DLOKC, DLOKS and DLANY, as the boot disk's).
;   LSEC    DSKLD: the next part's first sector (the start part sets it:
;           the sector after its own last; nextp steps it on).
; nextp is the boot disk's loader's way (disk/dload.asm: the OS's SIOV with
; its VBI running from the shadows, so the screen stays as it is; a read
; that fails: red, the low tone, row 23's message, and SPACE, START or a
; stick's right tries again, each by the start test's mask, with no way
; left by itself), reading as the 8K RAM tape's own loader did for its stage
; 2 until this took its place (common/loader.asm, gone: a tape record as
; the OS's RBLOK, short gaps; DSKLD a sector), 128 bytes at a time through
; the cassette buffer. The part's first record is its
; header: flags 0, its record count, its load address (a page start; the
; page as asked, or it is not the part: a player that ran past it, or isn't
; at it yet). A record that is not a full data record ($FC) is the part
; before's end-of-file record, which only the OS's boot reads: skipped. A
; try again starts the part from its header (DSKLD: its first sector), so
; a part's own -partN file played then loads too. Each part checks its own
; sum once in (dload.asm's dsum).

	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/defs.asm'

BSS	= PBSSPG*$100
PIACHK	= 1			; (inset.asm: the sticks by PIABAD, 0 where the
				; start part has no PIA check)
DISK	= 1			; (insamp.asm: the retry masks, as the boot disk's)
DDEVIC	= $0300			; the OS's SIO control block
DSTATS	= $0303
DAUX1	= $030A
SIOV	= $E459
CASBUF	= $03FD			; a record as read: $55 $55, its type, 128 bytes
CASDAT	= CASBUF+3		; (DSKLD: the sector goes there too)
COLOR4	= $02C8			; (the border's shadow: the OS's VBI runs)
RTCLOK	= $14			; the OS's frame count, low byte

	opt h-
	org LOWAT
	jmp nextp		; LNEXT
	jmp inset		; LINSET
	.ifdef DSKLD
ln_sec	.word 0			; LSEC
	.endif

nextp	sta ln_pg+1
ln_new	ldx #lt_load-ln_txt	; LOADING...
	jsr ln_msg
	lda #0
	sta ln_cnt		; (0: the header not read yet)
	.ifdef DSKLD
	lda ln_sec
	sta ln_cur
	lda ln_sec+1
	sta ln_cur+1
	.endif
ln_rd	ldx #ln_tabn-1		; the control block afresh (SIOV changes DSTATS)
ln_dcb	lda ln_tab,x
	sta DDEVIC,x
	dex
	bpl ln_dcb
	jsr SIOV
	bmi ln_err
	.ifdef DSKLD
	inc ln_cur
	bne ln_hd
	inc ln_cur+1
	.else
	lda CASBUF+2		; not a full data record: the part before's EOF
	cmp #$FC
	bne ln_rd
	.endif
ln_hd	lda ln_cnt
	bne ln_cp
	lda CASDAT		; the header: flags 0, a page start, the page
	ora CASDAT+2		; asked for
	bne ln_err
	sta PTR
	lda CASDAT+3
ln_pg	cmp #0
	bne ln_err
	sta PTR+1
	sta ln_go+2
	lda CASDAT+1
	sta ln_cnt
ln_cp	ldy #127
ln_by	lda CASDAT,y
	sta (PTR),y
	dey
	bpl ln_by
	lda PTR
	eor #$80
	sta PTR
	bne ln_nx
	inc PTR+1
ln_nx	dec ln_cnt
	bne ln_rd
	.ifdef DSKLD		; (the part after this one)
	lda ln_cur
	sta ln_sec
	lda ln_cur+1
	sta ln_sec+1
	.endif
	sei			; as the part runs: no interrupts, the motor off,
	lda #0			; POKEY out of SIO's receive mode (it holds voices
	sta NMIEN		; 3 and 4 silent), every voice off (as boot.asm's
	sta IRQEN		; entry)
	sta AUDCTL
	sta SKCTL
	lda #3
	sta SKCTL
	lda #$3C
	sta PACTL
	lda #AUD_OFF
	sta AUDC1
	sta AUDC1+2
	sta AUDC1+4
	sta AUDC1+6
ln_go	jmp $FF06		; (its page: ln_pg's)

; A read that failed (the OS's SIO has tried a sector again already; a tape
; record it can't), or not this part: the motor off (the tape is put right
; by hand), red, the low tone (on the console speaker too: ln_in) and the
; message; SPACE, START or a stick's right tries again; with no way left
; (DLANY 0: every group out or held at the start) by itself when the OS's
; frame count's low byte comes round to 0 (within 256 frames, 4.3 s at 60
; Hz, 5.1 s at 50: dload.asm's ruling T7-1, a load error is never a dead
; end).
ln_err	lda #$3C
	sta PACTL
	lda #C_RED
	sta COLOR4
	lda #F_END
	sta AUDF1
	lda #AUD_ON
	sta AUDC1
	ldx #lt_err-ln_txt
	jsr ln_msg
ln_wp	jsr ln_in		; a press (no wait for "all let go" first: a stuck
				; SPACE held it for good, dload.asm's dl_wp)
	bne ln_ag
	lda DLANY
	ora RTCLOK
	bne ln_wp
ln_ag	lda #AUD_OFF
	sta AUDC1
	lda #C_YELLOW
	sta COLOR4
	jmp ln_new

; ln_in: the retry's three ways, dload.asm's dl_in (its masks, its sums:
; see there). A nonzero (Z clear) while SPACE is down, or when START or a
; right has just gone down. The low tone on the console speaker as it is
; called (VCOUNT's bit 4: about 240 Hz).
ln_in	lda VCOUNT
	lsr
	and #8
	sta CONSOL
	lda PORTA
	ora DLOKS		; ($77: both ports; $F7, $7F: one; $FF: neither)
	cmp #$FF		; C set: no right down
	lda CONSOL
	ora DLOKC		; ($FE: START read; $FF: never down)
	adc #0			; C set: START and both rights up
	lda #0
	rol
	tax			; 1: all up now
	eor #1			; down now,
	and ln_fup		; and up at the last look
	stx ln_fup
	bne ln_ix		; a new press
	lda SKSTAT		; bit 2: 0 while a key is down:
	and #4
	bne ln_i0
	lda KBCODE		; SPACE? (with or without SHIFT, CONTROL)
	and #$3F
	eor DLOKK		; ($21: SPACE; $FF: the keyboard never read)
	beq ln_i1
ln_i0	lda #$FF
ln_i1	eor #$FF		; (SPACE: $FF; else 0)
ln_ix	rts

; ln_msg: the text at ln_txt+X ($FF ends) on row 23, blanks after it.
ln_msg	lda CUR+1
	beq lm_x
	ldy #0
lm_lp	lda ln_txt,x
	cmp #$FF
	bne lm_put
	lda #0			; (then blanks to the end of the row)
	dex
lm_put	sta (CUR),y
	inx
	iny
	cpy #40
	bne lm_lp
lm_x	rts

ln_txt
lt_load	dta d'LOADING...',$FF
	.ifdef DSKLD
lt_err	dta d'DISK ERROR. SPACE/START/',AR_RT,d'=AGAIN',$FF
	.else
lt_err	dta d'TAPE ERROR. SPACE/START/',AR_RT,d'=AGAIN',$FF
	.endif
; The control block, $0300 on. A tape: the cassette, read ('R', status $40)
; 131 bytes into CASBUF, 35 s, short gaps (DAUX2 bit 7: the motor stays on
; between records), as the OS's RBLOK sets it for the boot. DSKLD: drive 1,
; 128 bytes into CASDAT, 7 s, the sector ln_cur.
ln_tab
	.ifdef DSKLD
	.byte $31, 1, 'R', $40
	.word CASDAT
	.byte 7, 0
	.word 128
ln_cur	.word 0
	.else
	.byte $60, 0, 'R', $40
	.word CASBUF
	.byte 35, 0
	.word 131
	.byte 0, $80
	.endif
ln_tabn	= *-ln_tab
ln_cnt	.byte 0			; records left (0: the header's is next)
ln_fup	.byte 0			; ln_in: 1 if START and both rights were up at the last look

	icl '../deadtest/probe.asm'	; (inset's probes: macros)
	icl '../common/inset.asm'

	.if *>$0800
	.error "the 8K tapes' block in low RAM runs into $0800 (the parts load there)"
	.endif
