; The chip turns' checks (turn.asm includes this in the ANT, GTI, POK and
; PIA display banks, each assembling its own check): v0.15's chips.asm
; (stage A, with RAM), here in A, X and Y alone: no RAM, no stack. Entered
; from the bank's phase with Y = 0; each ends at rid_sh with Y = r, the line
; to show (romidsym.asm's RT_<T>_*). Meanwhile the screen is this bank's own:
; the title row alone (dtop), so a bank switch leaves nothing stray on it.

; WAITFR n: n frames (VCOUNT through 0 n times), as stagea.asm's FRAMES.
; Every wait is counted: VCOUNT read at once, then every second line (each
; value once, as VTRY reads it), at most 256 tries of two line syncs a
; frame (512 lines: a PAL frame is 312). So a VCOUNT that never reads 0,
; or never leaves it (a bad ANTIC), ends it all the same, in about the
; time n frames take: POKEY's check times its timer across it. Uses A, X
; and Y (free in both checks that wait: GTIA's and POKEY's).
.macro WAITFR
	ldx #:1
wf_f	ldy #0			; (Z set: the first read at once)
	beq wf_0
wf_1	sta WSYNC		; to VCOUNT 0
	sta WSYNC
wf_0	lda VCOUNT
	beq wf_2
	dey
	bne wf_1
	beq wf_e		; (the frame's tries over)
wf_2	sta WSYNC		; on past 0
	sta WSYNC
	lda VCOUNT
	bne wf_e
	dey
	bne wf_2
wf_e	dex
	bne wf_f
.endm

; VTRY next: one try of the ANTIC check, to next when it fails, on with
; Y = VCOUNT's top when it passes: VCOUNT every second scan line (each value
; once), 256 times (512 lines: a frame and more); its top must be 130 (NTSC,
; 262 lines) or 155 (PAL, 312), and it must wrap (read below the top so far:
; the next frame began). The top so far stays in Y, compared through
; rid_id (CMP rid_id,Y: A against Y); the wrap is which copy of the loop runs.
.macro VTRY
	ldy #0
	ldx #0
vt_1	sta WSYNC		; not wrapped yet
	sta WSYNC
	lda VCOUNT
	cmp rid_id,y
	bcc vt_2		; below the top so far: it wrapped
	tay
	inx
	bne vt_1
	jmp :1			; it never wrapped
vt_2	sta WSYNC		; wrapped: the top still goes up
	sta WSYNC
	lda VCOUNT
	cmp rid_id,y
	bcc vt_3
	tay
vt_3	inx
	bne vt_2
	cpy #130
	beq vt_ok
	cpy #155
	beq vt_ok
	jmp :1			; the top wrong
vt_ok
.endm

; HOME: this bank's own screen (the title row alone) while a check runs.
.macro HOME
	SETDL dtop
	lda #$22
	sta DMACTL
.endm

	.if RIDTURN=T_ANT
; ANTIC: VCOUNT's top 130 or 155, and it wraps; up to three tries (one
; glitch after a quick power off and on isn't a bad chip).
	HOME
	VTRY ca_2
	jmp ca_ok
ca_2	VTRY ca_3
	jmp ca_ok
ca_3	VTRY ca_b
ca_ok	ldy #RT_ANT_OK
	jmp rid_sh
ca_b	ldy #RT_ANT_BAD
	jmp rid_sh

	.elseif RIDTURN=T_GTI
; GTIA: its PAL flag agrees with the frame ANTIC makes (PAL: VCOUNT's top
; 155, NTSC 130: ANTIC's check, three tries, again), and player 0 over the
; title row (inverse: lit across) sets its playfield collision, which HITCLR
; clears. Both need ANTIC: with ANTIC bad, GTIA isn't judged (--).
	HOME
	VTRY cg_2
	jmp cg_f
cg_2	VTRY cg_3
	jmp cg_f
cg_3	VTRY cg_s
cg_f	lda PAL
	and #$0E
	beq cg_p
	cmp #$0E
	bne cg_x
	cpy #130		; NTSC
	beq cg_c
cg_x	jmp cg_b		; (cg_b is past two WAITFRs: out of a branch's reach)
cg_p	cpy #155		; PAL
	bne cg_x
cg_c	lda #0			; player 0 written directly, normal width
	sta GRACTL
	sta SIZEP0
	lda #100		; across the title row's middle
	sta HPOSP0
	sta HITCLR
	lda #$FF
	sta GRAFP0
	WAITFR 2
	lda P0PF
	beq cg_b
	lda #0
	sta GRAFP0
	sta HITCLR
	WAITFR 2
	lda P0PF
	bne cg_b
	ldy #RT_GTI_OK
	jmp rid_sh
cg_b	lda #0
	sta GRAFP0
	ldy #RT_GTI_BAD
	jmp rid_sh
cg_s	ldy #RT_GTI_SKIP
	jmp rid_sh

	.elseif RIDTURN=T_POK
; POKEY: RANDOM gives more than one value in 16 reads (the first kept in
; Y), and timer 1 runs out (IRQST bit 0, polled: interrupts stay off).
	HOME
	ldy RANDOM
	ldx #16
cp_r	tya
	cmp RANDOM
	bne cp_t
	dex
	bne cp_r
	jmp cp_b
cp_t	lda #0
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	lda #1
	sta IRQEN
	sta STIMER
	WAITFR 2		; (a whole frame at least: one begun as VCOUNT
	lda IRQST		; turns 0 is over in a line or two)
	and #1
	bne cp_b
	lda #0
	sta IRQEN
	ldy #RT_POK_OK
	jmp rid_sh
cp_b	lda #0
	sta IRQEN
	ldy #RT_POK_BAD
	jmp rid_sh

	.elseif RIDTURN=T_PIA
; The PIA: DDRA and DDRB given different values at once, $55 and $AA, read
; back, then swapped. With address line A0 not reaching the PIA (its RS1,
; pin 35, open or stuck) the two are one register: one reads the value the
; other was given. After DDRA's $55, PACTL AND #$2C must read $28: bits 2,
; 3 and 5 as stage B left them (SB_CTL; nothing after it changes 3 or 5;
; bits 0, 1 and 4 hold results and flags, 6 and 7 are the IRQ flags);
; after DDRB's $55, PBCTL the same. With A1 not reaching it (its RS0, pin
; 36) the control register and the direction register are one, and it
; reads the $55 there ($04). A select
; fault is RT_PIA_RS (BAD: REGISTER SELECT); any other wrong read is
; RT_PIA_BAD (no PIA at all reads neither signature). The RAM results wait
; in X (DDRA: bank 1's) and Y (DDRB: bank 2's) meanwhile and go back after
; either way; which code runs carries the result. (S keeps bank 3's.) With
; a select fault the results may be spoiled already: the line says the PIA
; is bad, which is the truth.
	HOME
	ldx DDRA
	ldy DDRB
	lda #$55
	sta DDRA
	lda PACTL
	and #$2C
	cmp #$28
	beq ci_1
	cmp #[$55&$2C]		; PACTL reads DDRA's $55: A1
	beq ci_r
	bne ci_b
ci_1	lda #$AA
	sta DDRB
	cmp DDRA		; DDRA reads DDRB's $AA: A0
	beq ci_r
	cmp DDRB
	bne ci_b
	lda #$55
	cmp DDRA
	bne ci_b
	sta DDRB		; swapped: DDRB $55 (its control register as
	lda PBCTL		; PACTL was), then DDRA $AA
	and #$2C
	cmp #$28
	beq ci_2
	cmp #[$55&$2C]		; PBCTL reads DDRB's $55: A1
	beq ci_r
	bne ci_b
ci_2	lda #$AA
	sta DDRA
	cmp DDRB		; DDRB reads DDRA's $AA: A0
	beq ci_r
	cmp DDRA
	bne ci_b
	lda #$55
	cmp DDRB
	bne ci_b
	stx DDRA
	sty DDRB
	ldy #RT_PIA_OK
	jmp rid_sh
ci_r	stx DDRA
	sty DDRB
	ldy #RT_PIA_RS
	jmp rid_sh
ci_b	stx DDRA
	sty DDRB
	ldy #RT_PIA_BAD
	jmp rid_sh
	.endif
