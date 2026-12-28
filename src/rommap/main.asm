; The ROM map (docs/superpowers/specs/2026-11-26-rommap-cart-design.md): a
; cartridge of its own that shows what every 256-byte page from $C000 to
; $FFFF reads (all but the I/O chips' $D000-$D7FF), so a 400/800's ROM
; board can be measured as it stands: which chip answers where, what an
; empty socket reads, what two chips answering at once read.
;
; It starts by the cartridge's diagnostic flag ($BFFD bit 7), as the dead
; test does: the OS's reset code jumps here before it uses anything else.
; Nothing of the OS is used after that: no routine, no font, no vector
; (interrupts stay off). It needs RAM at $0000-$1FFF (one RAM board) for its
; display list, screen, font and work; without it, a line from ROM says so.
;
; Each page is read 8 times with ANTIC's DMA off (DMACTL = 0), as the dead
; test reads: below the last row and in the vertical blank only, so the
; screen is back on between the reads and stays steady (2 reads a frame on
; NTSC, 3 on PAL). A read copies the page to RAM; between the reads, with
; the screen on, the first copy gets its CRC-16 and the others are compared
; with it. Each page's result:
;   BITS VARY n   reads differ in these bits (kept from pass to pass: a bit
;                 seen to vary once stays in the list)
;   a chip        steady, its CRC-16 a listed ROM's page (pagetab.asm, made
;                 from src/common/roms.txt), and the next page that ROM's
;                 next page: two pages at least (one page alone could be the
;                 CRC-16 matching by chance). Pages all one value are never
;                 the first of a chip's line, but go on one.
;   THE ADDRESS   every byte reads the page's own high byte (a floating bus)
;   ALL $nn       every byte reads $nn
;   UNKNOWN       steady, and none of those
; Pages in a row with the same result are one line, '$SSSS-$EEEE  result';
; a chip's pages are one line while they are its pages in order, with the
; first one's offset in the chip when it isn't 0; $C000-$CFFF and
; $D800-$FFFF are never on one line. After each pass the lines are drawn
; again and the pass counter (row 1) goes up. Lines past the 16 rows go on
; more screens: SELECT shows the next. It loops for ever.
	icl '../common/hw.asm'

C_LUM	= $0C			; text luminance, as the dead test's

; RAM ($0000-$1FFF)
DLRAM	= $0200			; the display list
HEAD	= $0240			; row 0, the title, and row 1, the pass counter
PCRCL	= $0300			; per page, NPG of them: the first copy's CRC-16,
PCRCH	= $0340
PVARY	= $0380			; the bits seen to vary, every pass so far,
PSAME	= $03C0			; 1 when every byte is the same,
PVAL	= $0400			; and the first byte
BUF	= $0800			; the page's 8 copies, a page each
FONT	= $1000			; the font (CHBASE: 1K-aligned)
RUNTXT	= $1400			; the lines, 40 bytes each: NSCMAX screens of ROWS
NPG	= 56			; pages: $C000-$CFFF (16), $D800-$FFFF (40)
ROWS	= 16			; lines on a screen
NSCMAX	= 4			; screens (NPG lines at most)
; When reads may be made (VCOUNT: scan line / 2). The last row ends at line
; 183; a read takes ~16 steps (with the refresh DMA, 17); the screen comes
; back on in the vertical blank (line 248 on), before ANTIC starts at line 8.
WINVC	= 92			; reads from line 184
RLIMN	= 114			; a read starts below this: NTSC (the frame ends at 130),
RLIMP	= 139			; PAL (155)
VBLVC	= 124			; line 248: the vertical blank
WORKVC	= 46			; the longest piece of work between reads (the first
				; copy's CRC-16 and check): started only if it ends before the reads

; zero page
src	= $80			; the page read ($xx00)
dst	= $82			; the copy written
ptr	= $84			; a copy compared; the table's scan
ptr2	= $86			; a chip's pages (extend)
out	= $88			; the line written
sptr	= $8A			; a string
crclo	= $8C			; the first copy's CRC-16
crchi	= $8D
same	= $8E			; 1: its bytes all the same
pg	= $8F			; the page read (0 to NPG-1)
kread	= $90			; its copies read,
kproc	= $91			; and looked at
vpass	= $92			; the bits that differ in this pass
rlim	= $93			; RLIMN or RLIMP
pass	= $94			; the passes, BCD (3 bytes)
scrn	= $97			; the screen shown
nscr	= $98			; screens (1 to NSCMAX)
nruns	= $99			; lines
selst	= $9A			; SELECT: 0 = a press counts, else frames to wait up
lastvc	= $9B			; VCOUNT when last looked at
flipreq	= $9C			; SELECT pressed: the next screen (main loop)
col	= $9D			; the column written
rp	= $9E			; the run's first page,
rend	= $9F			; its last,
rkind	= $A0			; its kind (K_*)
rkey	= $A1			; and its key (the bits, the value)
cp	= $A2			; the page classified (clsfy): its kind's key,
key	= $A3
segend	= $A4			; the end of its 4K (best) or of its part (extend),
clo	= $A5			; its CRC-16
chi	= $A6
ty	= $A7			; the scan's Y
cc	= $A8			; a candidate: its chip,
co	= $A9			; its page in the chip
bc	= $AA			; the best: chip, page, pages that follow on
bo	= $AB
bl	= $AC
prevc	= $AD			; the chip of the line before ($FF: none)
lim	= $AE			; extend: pages it may go to,
len	= $AF			; the pages that follow on
t0	= $B0
va	= $B1			; the first bit of a run of varying bits
slen	= $B2
partend	= $B3			; clsfy: the end of cp's part (16 or NPG)
hits	= $B4			; extend: the pages that are the chip's in place,
k	= $B5			; and the pages looked at
bh	= $B6			; the best's hits

; a page's kind
K_VARY	= 0
K_CHIP	= 1
K_ADDR	= 2
K_ALL	= 3
K_UNK	= 4

; characters (Atari's internal codes)
CH_DOL	= $04
CH_PLUS	= $0B
CH_MIN	= $0D
CH_0	= $10
CH_A	= $21
CH_F	= $26

.macro	PUTS			; the string at label :1 at the column
	lda #<:1
	sta sptr
	lda #>:1
	sta sptr+1
	jsr putstr
.endm

	opt h-f+
	org $A000

; cold: from the OS's diag jump: interrupts off, every chip set here, the
; RAM checked before any of it is used (zero page by X, the rest by it).
cold	sei
	cld
	lda #0
	sta NMIEN
	sta DMACTL
	ldx #$1F		; GTIA: every register 0 (CONSOL: the keys readable)
c_gt	sta $D000,x
	dex
	bpl c_gt
	ldx #$0F		; POKEY: every voice off, AUDCTL 0
c_pk	sta $D200,x
	dex
	bpl c_pk
	lda #3			; keyboard on, serial idle
	sta SKCTL
	lda #$3C		; PIA: the port registers; motor off, command high
	sta PACTL
	sta PBCTL
	lda #2			; inverse characters shown
	sta CHACTL
	lda #C_LUM
	sta COLPF1
	ldx #0
c_zp	lda #$55
	sta $00,x
	cmp $00,x
	bne noram
	lda #$AA
	sta $00,x
	cmp $00,x
	bne noram
	inx
	bne c_zp
	stx src			; (0) then $0100-$1FFF
	inx
	stx src+1
	ldy #0
c_ram	lda #$55
	sta (src),y
	cmp (src),y
	bne noram
	lda #$AA
	sta (src),y
	cmp (src),y
	bne noram
	iny
	bne c_ram
	inc src+1
	lda src+1
	cmp #$20
	bcc c_ram
	ldx #$FF
	txs
	jmp init

; noram: one line from ROM (its display list and font too), red, for ever
noram	lda #<nrdl
	sta DLISTL
	lda #>nrdl
	sta DLISTH
	lda #>FONTROM
	sta CHBASE
	lda #C_RED
	sta COLPF2
	lda #$22
	sta DMACTL
	jmp *
nrdl	dta $70,$70,$70,$42,a(nrmsg),$41,a(nrdl)
nrmsg	dta d'NEEDS RAM AT $0000-$1FFF: ONE RAM BOARD '
	.if [nrmsg^[nrmsg+39]]&$F000
	.error "the no-RAM line crosses a 4K boundary"
	.endif

; init: the work cleared, the font, display list and title copied to RAM,
; the screen on in the vertical blank
init	lda #0
	ldx #$7F
i_zp	sta $80,x
	dex
	bpl i_zp
	tax			; (0) the pages' results
i_pg	sta PCRCL,x
	sta PCRCL+$100,x
	dex
	bne i_pg
	sta out			; the lines blank
	lda #>RUNTXT
	sta out+1
	ldx #[NSCMAX*ROWS*40+255]/256
	lda #0
	tay
i_rt	sta (out),y
	iny
	bne i_rt
	inc out+1
	dex
	bne i_rt
i_f	lda FONTROM,x		; (X = 0)
	sta FONT,x
	lda FONTROM+$100,x
	sta FONT+$100,x
	inx
	bne i_f
	ldx #DLLEN-1
i_dl	lda dltmpl,x
	sta DLRAM,x
	dex
	bpl i_dl
	ldx #39
i_t	lda title,x
	sta HEAD,x
	dex
	bpl i_t
	ldx #s_rdend-s_read-1	; the first line until the first pass is done
i_r	lda s_read,x
	sta RUNTXT,x
	dex
	bpl i_r
	lda #1
	sta nscr
	lda #3			; SELECT held at the start: not a press
	sta selst
	lda PAL			; bits 1-3 0: PAL
	and #$0E
	bne i_n
	lda #RLIMP
	bne i_p
i_n	lda #RLIMN
i_p	sta rlim
	jsr passrow
	jsr setpage		; (page 0)
	lda #>FONT
	sta CHBASE
	lda #0
	sta COLPF2
	sta COLBK
	jsr dmaon

; main: the reads in their window, the work between them; SELECT
main	jsr keys
	lda flipreq
	beq m_rd
	lda #0
	sta flipreq
	jsr flip
m_rd	lda kread
	cmp #8
	bcs m_wk		; every copy read: work, no window to keep
	lda VCOUNT
	cmp #WINVC
	bcc m_t
	cmp rlim
	bcs m_t
	jsr window
	jmp main
m_t	cmp #VBLVC		; work now only if it ends before the window
	bcs m_wk
	cmp #WINVC-WORKVC
	bcs main
m_wk	lda kproc
	cmp kread
	bcs m_dn
	jsr chunk
	jmp main
m_dn	cmp #8			; (kproc) every copy looked at: the page's result
	bcc main
	jsr pagedone
	jmp main

; window: DMA off, copies read while there is time, the screen back on
window	lda #0
	sta DMACTL
w_rd	jsr readcp
	lda kread
	cmp #8
	bcs dmaon
	lda VCOUNT
	cmp #WINVC
	bcc dmaon
	cmp rlim
	bcc w_rd
; dmaon: in the vertical blank (or lines 0-7), the display list from its
; start and DMA on. The wait counted, as the suite's vsync (src/system/
; common.asm): read at once, then every second line, 256 tries (X: free
; here), then on anyway: VCOUNT stuck from 4 to below VBLVC would hold the
; map for ever (at 0 or 200 it went on)
dmaon	ldx #0
d_vc	lda VCOUNT
	cmp #VBLVC
	bcs d_on
	cmp #4
	bcc d_on
	sta WSYNC
	sta WSYNC
	dex
	bne d_vc
d_on	lda #<DLRAM
	sta DLISTL
	lda #>DLRAM
	sta DLISTH
	lda #$22		; normal playfield, display list DMA
	sta DMACTL
	rts

; readcp: copy kread of the page (src) to BUF + kread pages. lda (src),y:
; the cycle before the read fetched the page's high byte, so where no chip
; answers the floating bus reads it (as the dead test's abs reads)
readcp	lda kread
	clc
	adc #>BUF
	sta dst+1
	ldy #0
rc_l	lda (src),y
	sta (dst),y
	iny
	lda (src),y
	sta (dst),y
	iny
	lda (src),y
	sta (dst),y
	iny
	lda (src),y
	sta (dst),y
	iny
	bne rc_l
	inc kread
	rts

; chunk: look at copy kproc: the first, its CRC-16 and whether its bytes
; are all the same; any other, the bits where it differs from the first
chunk	lda kproc
	bne ck_k
	lda #$FF
	sta crclo
	sta crchi
	ldx #0
ck_c	lda BUF,x
	eor crchi
	tay
	lda crclo
	eor t16h,y
	sta crchi
	lda t16l,y
	sta crclo
	inx
	bne ck_c
	ldy #0
	lda BUF
	ldx #$FF
ck_s	cmp BUF,x
	bne ck_d
	dex
	bne ck_s
	iny
ck_d	sty same
	inc kproc
	rts
ck_k	clc
	adc #>BUF
	sta ptr+1
	lda #0
	sta ptr
	tay
ck_l	lda (ptr),y
	cmp BUF,y
	bne ck_x
ck_n	iny
	bne ck_l
	inc kproc
	rts
ck_x	eor BUF,y
	ora vpass
	sta vpass
	jmp ck_n

; pagedone: the page's results kept; the next page, after the last the
; lines (endpass)
pagedone ldx pg
	lda vpass
	ora PVARY,x
	sta PVARY,x
	lda crclo
	sta PCRCL,x
	lda crchi
	sta PCRCH,x
	lda same
	sta PSAME,x
	lda BUF
	sta PVAL,x
	inx
	stx pg
	cpx #NPG
	bcc setpage
	jsr endpass
	lda #0
	sta pg
; setpage: page pg's address, no copies yet
setpage	lda pg
	jsr pghb
	sta src+1
	lda #0
	sta src
	sta dst
	sta kread
	sta kproc
	sta vpass
	rts

; pghb: page A (0 to NPG-1): its high byte, $C0-$CF or $D8-$FF
pghb	cmp #16
	bcc ph_c
	adc #$D8-16-1		; (C = 1)
	rts
ph_c	adc #$C0		; (C = 0)
	rts

; endpass: the lines, runs of pages with the same result, from page 0;
; then the screens and the pass count
endpass	lda #<RUNTXT
	sta out
	lda #>RUNTXT
	sta out+1
	lda #0
	sta rp
	sta nruns
	lda #$FF
	sta prevc
ep_lp	lda rp
	cmp #NPG
	bcs ep_end
	sta cp
	sta rend
	jsr clsfy
	sta rkind
	lda key
	sta rkey
	lda rkind
	cmp #K_CHIP
	bne ep_x
	lda bc			; a chip: its pages that follow on
	sta prevc
	lda rp
	clc
	adc bl
	sec
	sbc #1
	sta rend
	jmp ep_put
ep_x	ldx rend		; any other: while the next page's result is the same
	inx
	cpx partend
	bcs ep_put
	stx cp
	jsr clsfy
	cmp rkind
	bne ep_put
	lda key
	cmp rkey
	bne ep_put
	inc rend
	jmp ep_x
ep_put	jsr line
	inc nruns
	jsr nextln
	ldx rend
	inx
	stx rp
	jmp ep_lp
ep_end	lda nruns		; the lines left blank
	sta t0
ep_cl	lda t0
	cmp #NSCMAX*ROWS
	bcs ep_sc
	jsr lnclr
	jsr nextln
	inc t0
	jmp ep_cl
ep_sc	lda nruns		; screens: 16 lines each
	clc
	adc #ROWS-1
	lsr
	lsr
	lsr
	lsr
	sta nscr
	lda scrn
	cmp nscr
	bcc ep_p
	lda #0
	sta scrn
ep_p	jsr setlms
	sed			; a pass more
	lda pass
	clc
	adc #1
	sta pass
	lda pass+1
	adc #0
	sta pass+1
	lda pass+2
	adc #0
	sta pass+2
	cld
	jmp passrow

nextln	lda out
	clc
	adc #40
	sta out
	bcc nl_x
	inc out+1
nl_x	rts

; clsfy: page cp's result: A = its kind, key = its key (the bits, the
; value, else 0); for K_CHIP bc, bo, bl the chip's line from it: the chip
; chosen in cp's 4K (best: one of the 400/800's sockets, so an XL/XE image
; that holds a 400/800 chip's pages and more, as XL FIX holds rev B's, never
; wins over the chip there), its pages then followed on to the part's end
; (an XL/XE image's $D800-$FFFF one line). partend: the end of cp's part.
clsfy	ldx cp
	lda #16
	cpx #16
	bcc cl_0
	lda #NPG
cl_0	sta partend
	ldy #$FF
cl_r	iny
	txa
	cmp regend,y
	bcs cl_r
	lda regend,y
	sta segend
	lda PVARY,x
	beq cl_1
	sta key
	lda #K_VARY
	rts
cl_1	lda #0
	sta key
	lda PSAME,x
	bne cl_s
	jsr best
	lda bl
	beq cl_u
	lda bc
	sta cc
	lda bo
	sta co
	lda partend
	sta segend
	jsr extend
	sta bl
	cmp #2
	bcc cl_u
	lda #K_CHIP
	rts
cl_u	lda #K_UNK
	rts
cl_s	txa
	jsr pghb
	cmp PVAL,x
	bne cl_a
	lda #K_ADDR
	rts
cl_a	lda PVAL,x
	sta key
	lda #K_ALL
	rts
regend	dta 16,24,40,NPG	; the 4Ks' ends ($D800-$DFFF, the D socket's 2K)

; best: every listed page with page cp's CRC-16 (etab: the low byte first,
; then the high, then the chip and where in it), and how many pages to
; segend are that chip's in place (extend's hits): the most wins (rev A and
; rev B share the $E000 chip's first pages: the rest of the 4K tells), on
; a tie the chip of the line before, else the first in the table. bl: the
; pages that follow on in it (0: none).
best	jsr keys		; (a SELECT press: noted, shown after)
	lda #0
	sta bl
	sta bh
	ldx cp
	lda PCRCL,x
	sta clo
	lda PCRCH,x
	sta chi
	lda #<etab
	sta ptr
	lda #>etab
	sta ptr+1
	ldy #0
bs_l	lda (ptr),y
	cmp clo
	beq bs_h
bs_n	iny
	iny
	bne bs_l
	inc ptr+1
	lda ptr+1
	cmp #ETABTOP
	bcc bs_l
	rts
bs_h	sty ty			; (the scan reads on to its last page's end)
	lda ptr+1
	cmp #>etabend
	bne bs_1
	cpy #<etabend
	bcs bs_r
bs_1	iny
	lda (ptr),y
	cmp chi
	bne bs_r
	ldx #0			; the chip: the last that starts at or below it
bs_c	inx
	cpx #NCHIP
	bcs bs_d
	lda ty
	cmp c_ptrl,x
	lda ptr+1
	sbc c_ptrh,x
	bcs bs_c
bs_d	dex
	stx cc
	lda ty			; (a chip's entries are within 128 bytes)
	sec
	sbc c_ptrl,x
	lsr
	sta co
	jsr extend
	lda hits
	cmp bh
	bcc bs_r		; fewer
	bne bs_t		; more: this one
	ldx cc			; as many: the chip of the line before
	cpx prevc
	bne bs_r
bs_t	sta bh
	lda len
	sta bl
	lda cc
	sta bc
	lda co
	sta bo
bs_r	ldy ty
	jmp bs_n

; extend: chip cc from its page co at page cp, up to the chip's end and
; segend: A = len, the pages from cp on that follow on in it (1 at least:
; cp's own); hits, those that are its pages in place, in a row or not. A
; page is the chip's when steady with that page's CRC-16.
extend	ldx cc
	lda co
	asl
	clc
	adc c_ptrl,x
	sta ptr2
	lda c_ptrh,x
	adc #0
	sta ptr2+1
	lda c_n,x
	sec
	sbc co
	sta lim
	lda segend
	sec
	sbc cp
	cmp lim
	bcs ex_0
	sta lim
ex_0	lda #1
	sta len
	sta hits
	sta k
	ldx cp
	ldy #2
ex_l	lda k
	cmp lim
	bcs ex_x
	inx			; page cp+k, the chip's co+k
	lda PVARY,x
	bne ex_n
	lda (ptr2),y
	cmp PCRCL,x
	bne ex_n
	iny
	lda (ptr2),y
	dey
	cmp PCRCH,x
	bne ex_n
	inc hits
	lda len			; in a row so far: one more
	cmp k
	bne ex_n
	inc len
ex_n	iny
	iny
	inc k
	jmp ex_l
ex_x	lda len
	rts

; line: the run rp-rend as a line at out
line	jsr lnclr
	lda #CH_DOL
	jsr putc
	lda rp
	jsr pghb
	jsr hex2
	lda #CH_0
	jsr putc
	jsr putc
	lda #CH_MIN
	jsr putc
	lda #CH_DOL
	jsr putc
	lda rend
	jsr pghb
	jsr hex2
	lda #CH_F
	jsr putc
	jsr putc
	inc col
	inc col
	lda rkind
	cmp #K_VARY
	bne ln_1
	PUTS s_vary
	jmp varyl
ln_1	cmp #K_ADDR
	bne ln_2
	PUTS s_addr
	rts
ln_2	cmp #K_ALL
	bne ln_3
	PUTS s_all
	lda rkey
	jmp hex2
ln_3	cmp #K_UNK
	bne chipnm
	PUTS s_unk
	rts

; chipnm: chip bc's name: a 400/800 chip by its socket ('E000 CHIP REV B
; NTSC'; CHIP left out where it wouldn't fit with an offset), an XL/XE
; image by its own; then its offset when not 0 (' +$300', ' +$1800')
chipnm	ldx bc
	lda c_sock,x
	beq cn_n
	jsr hex2
	lda #CH_0
	jsr putc
	jsr putc
	inc col
	lda bo
	beq cn_c
	ldx bc
	lda c_naml,x
	sta sptr
	lda c_namh,x
	sta sptr+1
	ldy #0
	lda (sptr),y
	cmp #12
	bcs cn_n
cn_c	PUTS s_chip
cn_n	ldx bc
	lda c_naml,x
	sta sptr
	lda c_namh,x
	sta sptr+1
	jsr putstr
	lda bo
	beq cn_x
	inc col
	lda #CH_PLUS
	jsr putc
	lda #CH_DOL
	jsr putc
	lda bo
	cmp #$10
	bcs cn_2
	jsr hexd
	jmp cn_0
cn_2	jsr hex2
cn_0	lda #CH_0
	jsr putc
	jsr putc
cn_x	rts

; varyl: the bits in rkey, a run of them as 'a-b': ' 0-7', ' 2 5'
varyl	ldx #0
vl_l	cpx #8
	bcs vl_x
	lda rkey
	and bits,x
	beq vl_n
	inc col
	stx va
	txa
	jsr hexd
vl_r	inx
	cpx #8
	bcs vl_e
	lda rkey
	and bits,x
	bne vl_r
vl_e	dex
	cpx va
	beq vl_1
	lda #CH_MIN
	jsr putc
	txa
	jsr hexd
vl_1	inx			; (the bit after the run: clear)
vl_n	inx
	jmp vl_l
vl_x	rts
bits	dta 1,2,4,8,16,32,64,128

; passrow: row 1: the passes (no leading zeros) and, with more than one
; screen, which is shown
passrow	lda #<[HEAD+40]
	sta out
	lda #>[HEAD+40]
	sta out+1
	jsr lnclr
	PUTS s_pass
	lda #0
	sta t0
	ldx #2
pr_l	lda pass,x
	lsr
	lsr
	lsr
	lsr
	jsr pdig
	cpx #0			; the last digit always
	bne pr_1
	stx t0
	inc t0
pr_1	lda pass,x
	and #$0F
	jsr pdig
	dex
	bpl pr_l
	lda nscr
	cmp #2
	bcc pr_x
	lda #12
	sta col
	PUTS s_scr
	lda scrn
	clc
	adc #CH_0+1
	jsr putc
	PUTS s_of
	lda nscr
	ora #CH_0
	jsr putc
	PUTS s_sel
pr_x	rts
pdig	cmp #0
	bne pd_s
	ldy t0
	beq pd_x
pd_s	ldy #1
	sty t0
	ora #CH_0
	jmp putc
pd_x	rts

; keys: SELECT pressed after being up for 3 frames: flipreq (the main loop
; shows the next screen). X changed.
keys	ldx #0
	lda VCOUNT
	cmp lastvc
	sta lastvc
	bcs k_0
	inx			; a new frame
k_0	lda CONSOL
	and #2
	bne k_up
	lda selst
	bne k_h
	inc flipreq
k_h	lda #3
	sta selst
	rts
k_up	lda selst
	beq k_x
	txa
	beq k_x
	dec selst
k_x	rts

; flip: the next screen, if there is more than one
flip	lda nscr
	cmp #2
	bcc f_x
	inc scrn
	lda scrn
	cmp nscr
	bcc f_1
	lda #0
	sta scrn
f_1	jsr setlms
	jmp passrow
f_x	rts

; setlms: the display list's lines start at screen scrn's first
setlms	ldx scrn
	lda lmsl,x
	sta DLRAM+DL_LMS
	lda lmsh,x
	sta DLRAM+DL_LMS+1
	rts
lmsl	dta <[RUNTXT],<[RUNTXT+ROWS*40],<[RUNTXT+2*ROWS*40],<[RUNTXT+3*ROWS*40]
lmsh	dta >[RUNTXT],>[RUNTXT+ROWS*40],>[RUNTXT+2*ROWS*40],>[RUNTXT+3*ROWS*40]
	.if [RUNTXT^[RUNTXT+NSCMAX*ROWS*40-1]]&$F000
	.error "the lines cross a 4K boundary"
	.endif

; lnclr: the line at out blank, the column 0
lnclr	ldy #39
	lda #0
	sta col
lc_l	sta (out),y
	dey
	bpl lc_l
	rts

; putc: A at the column (A, X kept); putstr: the string at sptr (a length,
; then the characters); hex2: A as two hex digits; hexd: its low digit
putc	ldy col
	sta (out),y
	inc col
	rts
putstr	ldy #0
	lda (sptr),y
	sta slen
ps_l	cpy slen
	beq ps_x
	iny
	lda (sptr),y
	sty t0
	ldy col
	sta (out),y
	inc col
	ldy t0
	jmp ps_l
ps_x	rts
hex2	pha
	lsr
	lsr
	lsr
	lsr
	jsr hexd
	pla
hexd	and #$0F
	cmp #10
	bcc hd_n
	adc #CH_A-10-1		; (C = 1)
	jmp putc
hd_n	adc #CH_0		; (C = 0)
	jmp putc

	icl 'pagetab.asm'	; the CRC-16 table, the chips and their pages
ETABTOP	= [etabend-1]/256+1	; the page after the last entry's
romend

	.align $400
FONTROM	ins '../../build/dtfont.bin'	; the dead test's font (tools/mkfont.py)
; (the texts and the display list here, behind the font: the tables fill the room before it)
s_vary	dta 9,d'BITS VARY'
s_addr	dta 11,d'THE ADDRESS'
s_all	dta 5,d'ALL $'
s_unk	dta 7,d'UNKNOWN'
s_chip	dta 5,d'CHIP '
s_pass	dta 5,d'PASS '
s_scr	dta 7,d'SCREEN '
s_of	dta 4,d' OF '
s_sel	dta 13,d'  SELECT=NEXT'
s_read	dta d'READING EVERY PAGE...'
s_rdend

; the display list: the title and the pass counter, a blank line, the
; ROWS lines of screen scrn (setlms)
dltmpl	dta $70,$70,$70,$42,a(HEAD),$02,$70,$42
DL_LMS	= *-dltmpl
	dta a(RUNTXT)
	:ROWS-1 dta $02
	dta $41,a(DLRAM)
DLLEN	= *-dltmpl

title	dta d' ROM MAP'*		; the version at the right, as the dead test's
	.if VPAT>99
	.error 'the build number is one or two digits'
	.endif			; (v0.16.N: 4 to 8 places, the fill shorter by them)
	:[32-[4+[VMIN>9]+[VPAT>0]*2+[VPAT>9]]] dta $80
	dta d'V'*,[VMAJ+$90],d'.'*
	.if VMIN>9
	dta [VMIN/10+$90]
	.endif
	dta [VMIN-VMIN/10*10+$90]
	.if VPAT>0		; the build number: .n or .nn
	dta d'.'*
	.if VPAT>9
	dta [VPAT/10+$90]
	.endif
	dta [VPAT-VPAT/10*10+$90]
	.endif
	.if *>$BFFA
	.error "the ROM map runs into the cartridge header"
	.endif

	org $BFFA		; the header: diag ($BFFD bit 7), started at cold
	dta a(cold),0,$80,a(cold)
