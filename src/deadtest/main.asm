; The 8K standalone dead test (docs/superpowers/specs/2026-11-20-dead-test-design.md): a plain
; cartridge that starts in diag mode; the OS jumps here before it touches RAM, and this tests
; and tells what it can with no RAM. One bank, no suite to go on to. (The 8 Mbit cartridge's
; dead test is another program: start.asm, then the page's banks.)
; The font (tools/mkfont.py: characters 0-63, our own) sits at FONTAT; code and data stay
; below $BF00 and, but for what follows the font, below it.
STANDALONE = 1			; (kinds.asm's and skind.asm's codes)
	icl '../common/hw.asm'
; The signals (src/common/signals.txt, tools/mksignals.py, made before
; anything is assembled): the tone tables' macros.
	icl '../../build/signals.asm'

FONTAT	= $BC00			; 1K-aligned for CHBASE; chars 0-63 = 512 bytes
C_LUM	= $0C			; text luminance, as the suite's C_TEXTLUM
DDRA	= $D300			; PIA direction registers (PACTL/PBCTL bit 2 = 0):
DDRB	= $D301			; stage B's results (stageb.asm)
GRAFP0	= $D00D			; player 0, written directly (no P/M DMA)
HITCLR	= $D01E			; clears the collision registers
P0PF	= $D004			; player 0's playfield collisions


	opt h-f+
	org $A000
dtcold	jmp cold
dtphase	jmp phase
dtrts	rts

; cold: from the OS's diag jump: interrupts off, every chip set here (the
; OS hasn't cleared any register yet), the screen from ROM. Its PIA writes come first (no
; probe: no room for one).
cold	sei
	cld
	lda #0
	sta NMIEN
	sta DMACTL
	ldx #$1F		; GTIA: every register 0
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
	lda #<dl
	sta DLISTL
	lda #>dl
	sta DLISTH
	lda #>FONTAT
	sta CHBASE
	lda #2			; inverse characters shown
	sta CHACTL
	lda #C_LUM
	sta COLPF1
	lda #0
	sta COLPF2
	sta COLBK
	lda #$22		; normal playfield, display list DMA
	sta DMACTL
	jmp stageb		; the RAM test (stageb.asm), then sbdone

; sbdone: stage B's results are in the store (S, the PIA's DDRA and DDRB,
; PACTL/PBCTL bit 0: stageb.asm): on to the show (show.asm).
; Bank 1 good with its upper 8K left out (nothing answered there, and
; $3F00 doesn't keep what's written): an 8K machine when nothing answers
; above it either (banks 2 and 3 $FF); RAM above an empty $2000-$3FFF is a
; fault, bank 1 NO RAM ($FF). (The kernel's row 5 makes the same test.)
; The store: bank 1 in DDRA, bank 2 in DDRB, bank 3 in S.
sbdone	lda DDRA
	bne sb_8x
	lda #$55
	sta $3F00
	cmp $3F00
	bne sb_8h
	lda #$AA
	sta $3F00
	cmp $3F00
	beq sb_8x
sb_8h	lda DDRB
	cmp #$FF
	bne sb_8f
	tsx
	inx
	beq sb_8x
sb_8f	lda #$FF
	sta DDRA
sb_8x
	ldy #0
	jmp phase
	icl 'stageb.asm'
	icl 'show.asm'
	icl '../../build/dtextstd.asm'

; phase: Y 0, the results.
phase
	cpy #0
	bne *+5
	jmp show
	jmp *			; (no other phase)

	.if *>FONTAT
	.error "the dead test's code runs into its font"
	.endif
	org FONTAT
	ins '../../build/dtfont.bin'
; After the font (no room before it): the arrows (the suite's font's up and down, screen codes
; $40 and $41 of the four: the keys row's stick ways, text.txt's KEYS), the start-up screen,
; and the tune's tables (show.asm's, v0.16's sounds).
	ins '../../build/sfont.bin',$5C*8,32
	icl 'screen0.asm'
sk_frq	SG_STD_FRQ
sk_col	SG_STD_COL
sk_lnl	SG_STD_LNL
sk_lnh	SG_STD_LNH
sk_gpl	SG_STD_GPL
sk_gph	SG_STD_GPH
	.if *>$BF00
	.error "the standalone's data after its font: past $BEFF"
	.endif
