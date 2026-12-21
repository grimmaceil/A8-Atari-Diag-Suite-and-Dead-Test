; Boot sequence shared by the boot stages: alive, image checksum, low RAM
; test, then (with the stack allowed) the RAM size probe. Included straight
; after the cassette boot header; falls through to the stage's code at the
; end, with RAMTOP set. Needs LOAD, IMGEND, CKSUM, BSS from the stage.
; LRCALL: lowram may also be called with JSR once STACKOK is set; it then
; returns (errors are charged to bank 1 as at boot).
; ROM (the cartridge): the code can't change itself, so the low RAM test
; does page 0 by fixed addresses and pages 1-7 through a pointer in page 0,
; and the checksum (of this 8K bank, cart/romsum.asm) comes after it, once
; the stack is allowed.
; PARTS (vars.asm: an 8K tape in parts, the three-ways plan's Task 8): the
; start part (PART1, part1.asm) is all of this, and copies the block for low
; RAM down before its start test, which is in it (LINSET). A program (PART2)
; has no entry, no chirp and no image sum (it checks its sum as a disk
; piece does, dload.asm's dsum): the RAM tape's (tape1/main.asm) comes in
; at lowram, as its test again does, and runs the rest; the memory test's
; (tape2/main.asm, LRONLY) has only lowram, for its passes: what the start
; part found is in the BSS page.

; ---------------------------------------------------------------------------
; Nothing below may use the stack or zero page until low RAM passes.
	.ifndef PART2
entry	sei
	cld
	lda #0
	sta NMIEN
	sta IRQEN
	.ifdef SKIPKEY		; the keyboard latch (IRQST; the CPU masks the
	lda #$40		; IRQ): S for "skip the RAM test" counts from now
	sta IRQEN
	lda #0
	.endif
	sta DMACTL		; ANTIC off: GTIA shows COLBK on the whole screen
	sta AUDCTL
	sta SKCTL		; reset POKEY's serial state from the tape load
	lda #3
	sta SKCTL
	lda #AUD_OFF
	sta AUDC1
	sta AUDC1+2
	sta AUDC1+4
	sta AUDC1+6
	lda #$3C
	sta PACTL		; cassette motor off
	lda #$08
	sta CONSOL

	.ifdef ROM
; (The cartridge's PIA: no write here but PACTL's $3C above, which no
; select fault can turn into a switch. Its probe, its set-up and the
; machine test come after the RAM size, before detect: below, at the PIA.)
	icl '../common/machtest.asm'
	.endif

	.if [.def NEEDPG] .or [.def BOUNCE]
; Too little RAM for this tape (NEEDPG pages; build.py): the OS loaded part
; of the image into RAM that isn't there, so nothing past this point can
; run. The OS sized the RAM at power-on (RAMTOP, $6A: a cartridge counts
; as the end of RAM). Halt: red border and the low end tone, on and off,
; for good. Use the tapes for a smaller machine (the 8k set fits all).
; On the console speaker too (G7, the design's row 11; the signals' Task
; 16b): on, 256 flips of its bit, one every 36 scan lines (0.59 s at 218
; Hz, with POKEY's 220 Hz); off, 37 x 256 lines (0.6 s). AUD_ON and
; AUD_OFF differ only in bit 3, the speaker's, and have CONSOL's key bits
; (0-2) clear, so A flips it. No stack or RAM needed: A, X, Y only.
	.if [AUD_ON^AUD_OFF]<>8 .or [AUD_ON&7]<>0 .or [AUD_OFF&7]<>0
	.error "rm_tone: AUD_ON and AUD_OFF must differ only in bit 3, bits 0-2 clear"
	.endif
	.ifdef NEEDPG
	lda $6A
	cmp #NEEDPG
	.else			; (the cartridge's and the boot disk's long test:
	sec			; no RAM size asked, their suite ran in it; the
	.endif			; halt is here for their BSS page's check, below)
	bcs rm_ok
rm_red	lda #C_RED
	sta COLBK
	lda #F_END
	sta AUDF1
rm_tone	lda #AUD_ON		; on: POKEY, and the speaker flipped 256 times
	sta AUDC1
	ldy #0
rm_hp	ldx #36
rm_hl	sta WSYNC
	dex
	bne rm_hl
	eor #AUD_ON^AUD_OFF
	sta CONSOL
	dey
	bne rm_hp
	lda #AUD_OFF		; off (A was AUD_ON again, the speaker at rest:
	sta AUDC1		; an even count of flips)
	ldy #37
rm_wy	ldx #0
rm_wx	sta WSYNC
	dex
	bne rm_wx
	dey
	bne rm_wy
	beq rm_tone
rm_ok
	.ifdef BOUNCE
; The long test's own BSS page first (ruling T9b-2, 2026-12-21; FW-2: the
; cartridge's and the boot disk's too, their suite's RAM test's verdict on
; that page notwithstanding: it may be skipped, or the page gone since): the page
; above its image, which nothing has tested and everything from here keeps
; its state in (the reporter's return addresses among it: with a bit of the
; page stuck the program hung silent at its first call back, 9b's
; mem-xe-scr7c at $1CC2, Task 19's before it). Every byte takes $55 and
; $AA and reads them back, no stack, no RAM; a miss: the tape's RAM halt
; above (signals.txt's row 11: red, the low tone on and off, for good: the
; one RAM signal that needs no RAM), never a dead end with no sign.
	ldx #0
bp_lp	lda #$55
	sta BSS,x
	cmp BSS,x
	bne rm_red
	asl
	sta BSS,x
	cmp BSS,x
	bne rm_red
	inx
	bne bp_lp
	.endif
	.endif

; (No input is read here, before its chip answers: the inputs held at the
; start are sampled after the probes below, insamp.asm: the cartridge's
; test 2 bank's inboot, a tape's or disk's inset. v0.16's short check of the
; sticks, read raw at this point, went with its last image, the three-ways
; plan's Task 8.)

	.ifdef ROM		; (the dead test's input status, INSTAT, vars.asm:
	ldy INSTAT		; carried over the clear in Y, the three-ways plan's
				; Task 2b; the cartridge's suite starts only by the
				; dead test's hand-over, which filled it this round.
	lda $07FE		; But back from the long memory test (tape2's
	cmp #$5A		; backcart: its mark, which tape1/main.asm takes
	bne clr0		; after this) its image lay over this page: the
	lda $07FF		; status as its loader kept it in low RAM (hw.asm's
	cmp #$A5		; INSTKP: the three-ways plan's Task 6), so a group
	bne clr0		; the dead test dropped stays dropped
	ldy INSTKP
clr0
	.endif
	ldx #0			; clear BSS (absolute,X: no zero page needed;
	txa			; NOCLK too: the suite's frame clock not yet missed)
clr	sta BSS,x
	inx
	bne clr
	.ifdef ROM
	sty INSTAT
	.endif
	lda #$08
	sta SPKPH

	; Alive: green and a rising chirp (AUDF 80 down to 21, 40 lines a
	; step), and on the console speaker three ticks in it (G7, the design's
	; row 1; the signals' Task 16b): on the steps whose AUDF's low four bits
	; are 4 (68, 52 and 36: 0.04 s apart) the speaker's bit is Y's bit 2
	; inverted, flipped every 4 lines (about 2 kHz) for the step, $08 (at
	; rest) on its first and last lines; CONSOL's key bits (0-2) clear.
	; NOTICKS (build.py: no room): v0.16's chirp, POKEY's alone.
	lda #C_GREEN
	sta COLBK
	lda #AUD_ON
	sta AUDC1
	ldx #80
ch_step	stx AUDF1
	ldy #40
	.ifndef NOTICKS
	txa
	and #$0F
	cmp #4
	bne ch_line
ch_tick	sta WSYNC		; a tick
	tya
	asl
	and #8
	eor #8
	sta CONSOL
	dey
	bne ch_tick
	beq ch_next
	.endif
ch_line	sta WSYNC
	dey
	bne ch_line
ch_next	dex
	cpx #20
	bne ch_step
	lda #AUD_OFF
	sta AUDC1

	lda #C_YELLOW
	sta COLBK

	.ifndef ROM
; ---------------------------------------------------------------------------
; Image checksum. The OS checks each record in the cassette buffer, but not
; the copy to LOAD, so the copy is verified here. 16-bit sum of every image
; byte except the stored sum and what follows it (SELFCRC: CRCFIX, the
; ROM test's self-check). The page operand of ck_op changes as the loop
; runs; mkcas.py allows for that. (ck_go: a boot disk's RAM piece run again
; from the menu comes in here: it was just loaded again.)
ck_go	lda #>LOAD
	sta ck_op+2
	ldx #0
ck_lp
ck_op	lda LOAD,x
	clc
	adc SUM
	sta SUM
	bcc ck_nc
	inc SUM+1
ck_nc	inx
	bne ck_lp
	inc ck_op+2
	lda ck_op+2
	.ifdef ONE32		; the BSS page in the image: in use by now, not
	cmp #>BSS		; summed (its bytes in the image are 0, and
	bne ck_nb		; mkcas.py sums them as 0)
	inc ck_op+2
	lda ck_op+2
ck_nb
	.endif
	cmp #>IMGEND
	bne ck_lp
	ldx #IMGEND-CKSUM-1	; take the stored sum (and CRCFIX) back out
ck_out	sec
	lda SUM
	sbc CKSUM,x
	sta SUM
	bcs ck_s1
	dec SUM+1
ck_s1	dex
	bpl ck_out
	lda SUM
	cmp CKSUM
	bne ck_bad
	lda SUM+1
	cmp CKSUM+1
	beq lowram
ck_bad	inc LOADERR
	jmp report
	.endif
	.endif

; ---------------------------------------------------------------------------
; Low RAM, $0000-$07FF: zero page, stack, OS variables, cassette buffer.
; Non-destructive: each byte is saved, hit with every pattern, restored.
; Bytes are tested one at a time, so this finds stuck and shorted bits, not
; address faults; the march and address tests in main RAM cover those.
; The page operands of lr_a..lr_d walk $00-$07.
	.ifdef ROM
lowram	ldx #0			; page 0: X = the byte, Y = the pattern
lz_byte	lda a:$0000,x
	sta MTMP
	ldy #NPAT-1
lz_pat	lda pats,y
	sta a:$0000,x
	eor a:$0000,x
	beq lz_ok
	sta LXOR
	ora BADMASK+1
	sta BADMASK+1
	lda ECNTLO+1
	ora ECNTHI+1
	bne lz_cnt
	stx EADRLO+1		; first error only (EADRHI stays 0)
	lda pats,y
	sta EWROTE+1
	eor LXOR
	sta EREAD+1
lz_cnt	inc ECNTLO+1
	bne lz_ok
	inc ECNTHI+1
lz_ok	dey
	bpl lz_pat
	lda MTMP
	sta a:$0000,x
	inx
	bne lz_byte
	lda BADMASK+1		; page 0 bad: no pointer to go on with
	beq lz_go
	jmp report
lz_go	lda #0			; pages 1-7: Y = the byte, X = the pattern
	sta PTR
	tay
	lda #1
	sta PTR+1
lr_byte	lda (PTR),y
	sta MTMP
	ldx #NPAT-1
lr_pat	lda pats,x
	sta (PTR),y
	eor (PTR),y
	beq lr_ok
	sta LXOR
	ora BADMASK+1
	sta BADMASK+1
	lda ECNTLO+1
	ora ECNTHI+1
	bne lr_cnt
	sty EADRLO+1		; first error only
	lda PTR+1
	sta EADRHI+1
	lda pats,x
	sta EWROTE+1
	eor LXOR
	sta EREAD+1
lr_cnt	inc ECNTLO+1
	bne lr_ok
	inc ECNTHI+1
lr_ok	dex
	bpl lr_pat
	lda MTMP
	sta (PTR),y
	iny
	bne lr_byte
	inc PTR+1
	lda PTR+1
	cmp #8
	bne lr_byte
	.else
lowram	lda #0
	sta lr_a+2
	sta lr_b+2
	sta lr_c+2
	sta lr_d+2
	tax
lr_byte
lr_a	lda $FF00,x		; page set at run time; $FF00 forces absolute,X
	sta MTMP
	ldy #NPAT-1
lr_pat	lda pats,y
lr_b	sta $FF00,x
lr_c	eor $FF00,x		; A = bits that came back wrong
	.if FAULT_BANK=0
	eor #FAULT_MASK
	.endif
	beq lr_ok
	sta LXOR
	ora BADMASK+1		; low RAM is in bank 1
	sta BADMASK+1
	lda ECNTLO+1
	ora ECNTHI+1
	bne lr_cnt
	stx EADRLO+1		; first error only
	lda lr_a+2
	sta EADRHI+1
	lda pats,y
	sta EWROTE+1
	eor LXOR
	sta EREAD+1
lr_cnt	inc ECNTLO+1
	bne lr_ok
	inc ECNTHI+1
lr_ok	dey
	bpl lr_pat
	lda MTMP
lr_d	sta $FF00,x
	inx
	bne lr_byte
	inc lr_a+2
	inc lr_b+2
	inc lr_c+2
	inc lr_d+2
	lda lr_a+2
	cmp #8
	bne lr_byte
	.endif

	.ifdef LRONLY		; (the 8K memory test's program: only ever called)
	rts
	.else
	.if .def LRCALL
	lda STACKOK		; called again later (burn-in): just return
	beq lr_boot
	rts
lr_boot
	.endif
	lda BADMASK+1
	beq lr_pass
	jmp report		; still no stack: report needs none

; ---------------------------------------------------------------------------
; Low RAM is good: from here on, the stack and zero page are allowed.
lr_pass	ldx #$FF
	txs
	inc STACKOK
	.ifdef ROM		; this bank's checksum
	jsr romsum
	beq rs_ok
	inc LOADERR
	jmp report
rs_ok
	.endif
	.ifndef ROM
	lda PORTB		; XL/XE: built-in BASIC out (PORTB bit 1), so the
	ora #$02		; RAM under it is found and tested. (400/800: the
	sta PORTB		; PIA port is input, the write does nothing. A
				; plugged-in cartridge can't be switched out.
				; Not on the cartridge: BASIC can't be in over it,
				; the slot's cartridge is seen first, and port B's
				; latch is the dead test's $FF, BASIC out; nothing
				; is written to port B there before its PIA probe,
				; below)
	.endif

; RAM size. One probe per 4K block from $2000 (the stage itself loaded below
; $2000, and every machine has 8K). A block counts as RAM if $A5 and $5A
; come back with 4 or fewer wrong bits in total. A floating bus reads back
; the same byte for both, so it is wrong in exactly 8 bits; this way a block
; with a few dead bits is still found and tested, not taken for missing.
	lda #$20
	sta RAMTOP
	lda #0
	sta PTR
	tay
pr_lp	lda RAMTOP
	cmp #$C0		; $C000 up is ROM or I/O on every model
	beq pr_done
	sta PTR+1
	lda (PTR),y
	sta MTMP
	lda #$A5
	sta (PTR),y
	lda (PTR),y
	eor #$A5
	jsr popcnt
	stx CNT
	lda #$5A
	sta (PTR),y
	lda (PTR),y
	eor #$5A
	jsr popcnt
	txa
	clc
	adc CNT
	tax
	lda MTMP
	sta (PTR),y
	cpx #5
	bcs pr_done
	lda RAMTOP
	clc
	adc #$10
	sta RAMTOP
	bne pr_lp
pr_done

; The RAM beyond $0000-$BFFF, for the FOUND line: an XL/XE's RAM under the
; OS (switched out, PORTB bit 0 = 0) and a 130XE's extended banks (PORTB bit
; 4 = 0: bank 0 at $4000, unless it just aliases main RAM). Interrupts are
; off and every byte is put back. On a 400/800 the PORTB writes do nothing
; and $C000 isn't RAM, so both probes fail. RAMK = the total, in K.
	lda RAMTOP
	lsr
	lsr
	sta RAMK
	.ifdef ROM
; The cartridge's PIA (the flow-first plan's Task 7): the cartridge comes
; from the dead test, whose hand-over runs no OS start (deadtest/main.asm)
; and leaves the PIA as its round set it (port B's latch $FF, the direction
; registers selected, its RAM results in them), or, in a bad-PIA round,
; untouched but by its probe (NOPIABK: since the flow-first plan's Task 8
; a bad PIA goes on when this round's RAM test proved bank 1, its gate
; gone). A select line can be bad from power-on or let go at any time,
; and then a write meant for one register lands in another: on an XL/XE
; port B is the memory controller (PB0 the OS ROM, PB1 BASIC, PB7 the
; self-test, a 130XE's
; PB2-PB5 its banks). So the PIA is proved here first, by probe.asm's
; P_PIAF (the dead test's own probe: writes that can't switch any of
; those wherever a stuck A0 or A1 lands them, on the fault core's reset or
; a real 6520's; the PIA write table, section 6), before anything else is
; written to it, and only a PIA it proved gets the set-up and the machine
; test (machtest.asm's PB0 switch). Bad: PIABAD, no PIA write at all, the
; machine line FOUND: ? (PIA BAD) (info.asm), MACHINE 0 (detect), so
; nothing below or after writes PORTB. (D3's FX9 had piachk here, after
; the set-up and the machine test: A0 at 1 from the hand-over on let the
; test switch the OS ROM out for real, and A1 at 1 put the set-up's $FF in
; PBCTL, an interrupt enabled.)
; The set-up, the PIA proved: as the OS would leave it. Port B's output
; latch $FF first (before DDRB: the latch is what a 1 in DDRB drives): on
; an XL/XE the OS ROM in, BASIC and the self-test ROM out, a 1200XL's
; lights off (a 400/800's port B is joystick ports 3 and 4). Port A all
; inputs. Then the machine (machtest.asm, as stage A tells it): port B all
; outputs for the test, PB0 switching the OS ROM out is an XL/XE. Its port
; B stays all outputs (DDRB $FF), a 400/800's all inputs (0). detect
; (display.asm) reads DDRB. A, X, Y.
; Reads first where PBCTL reads bit 2 set (Task 7's fix round 1, as
; piachk.asm's step 1): bank 0's boot has three ways in. From the dead
; test's hand-over (entry) PBCTL is the round's $38, bit 2 clear, and
; P_PIAF's step 1 writes no control register. But the RAM test again from
; the menu (again, jmp lowram) and the long memory test's way back
; (tape2's backcart: entry) come with the set-up's PBCTL $3C in force, and
; with A1 at 0 from after the boot $D303 is then port B's latch: P_PIAF's
; step 2 ($D303 $00) would drive every pin low (DDRB $FF). So with bit 2
; set, PACTL and PBCTL AND #$3F must both read $3C (with A1 at 0 they are
; port A's and port B's pins, $FF: bad, nothing written); A0 at 0 or 1
; reads one control register twice ($3C: on to P_PIAF, which names it).
; Bit 2 clear goes straight to the probe, and that rests on a rule the
; suite keeps (Task 7's review; nothing checks it here): at again and at
; the long test's way back port B's output latch has bit 2 set. With A1
; at 0 by then $D303 reads that latch (the set-up left PBCTL $3C: the
; ports), so a latch with bit 2 clear would look like "the direction
; registers selected" and P_PIAF's $D301 $04 and $00 would land in the
; latch, every pin driven (DDRB $FF). The set-up writes the latch $FF,
; and whatever changes port B afterwards changes PB0, PB1 or PB7 alone
; (test 1's OS and BASIC switches, the self-test) or puts PB2-PB5 back to
; 1 before it ends (the 130XE's banks: bank 4's test and the long memory
; test). Code that leaves PB2 at 0 on a way to again or to backcart
; breaks this guard.
	.ifndef PIACHK
	.error "boot.asm: the cartridge's bank 0 needs PIACHK (its PIA probe)"
	.endif
	lda PBCTL		; bit 2 clear: on to the probe
	and #4
	beq bp_pf
	lda PACTL		; bit 2 set: both control registers as the set-up
	and #$3F		; left them, or nothing is written
	cmp #$3C
	bne bp_g
	lda PBCTL
	and #$3F
	cmp #$3C
	beq bp_pf
bp_g	jmp bp_no
bp_pf	P_PIAF bp_ok, bp_no, bp_no
bp_ok	lda #$3C		; the ports
	sta PBCTL
	lda #$FF
	sta PORTB
	lda #$38		; the direction registers
	sta PACTL
	sta PBCTL
	lda #0
	sta PORTA		; DDRA: inputs
	lda #$FF
	sta PORTB		; DDRB: outputs, for the test
	lda #$3C
	sta PACTL
	sta PBCTL
	MACHTEST		; A: $FF an XL/XE, 0 a 400/800
	ldx #$38
	stx PBCTL
	sta PORTB		; DDRB
	ldx #$3C
	stx PBCTL
	bne bp_x		; (always: X $3C)
bp_no	inc PIABAD		; (BSS cleared: now 1)
bp_x
; The inputs (the flow-first plan's Task 17): INOK (vars.asm), each group
; trusted only once its chip answers (POKEY's IRQST and timer 2, GTIA's
; console port, the PIA just proved), then the groups held now sampled
; (F4: the friendly warning, a held group dropped): test 2's bank's inboot
; (chipchk.asm, where its probes are; INBAT from that bank's labels,
; build.py), by a stub in low RAM as stage 2's chips calls chipchk (low
; RAM is tested; undercart's and chips' $0600, both later). Nothing before
; this reads an input; detect (PAL) and every read after it go by INOK.
	ldx #ib_len-1
ib_cp	lda ib_src,x
	sta IBAT,x
	dex
	bpl ib_cp
	jsr IBAT
	.elseif .def PIACHK
; The PIA first (common/piachk.asm, D3's FX9), just before the machine:
; detect reads port B's direction register through PBCTL, which a select
; fault turns into a guess (an XL/XE read as a 400/800). Bad: PIABAD, the
; machine line FOUND: ? (PIA BAD) (info.asm), and MACHINE 0 (detect), so
; nothing below or after writes PORTB. piachk reads PACTL and PBCTL before
; it writes either (plan call P13): both $3C here, the ports selected and
; the motor off (entry's PACTL; PBCTL as the XL OS's cold start left it,
; rev 2 and rev 3: PBCTL $3C, then PORTB $FF, DDRB $FF, PBCTL $3C). Then
; probe.asm's P_PIAF (the flow-first plan's Task 7), whose writes can't
; switch an XL/XE's memory controller wherever a select fault lands them.
	jsr piachk
	lda #0			; PIABAD: its C (1: bad)
	rol
	sta PIABAD
	.endif
	.ifndef ROM		; a tape's or disk's INOK and the inputs held now
				; (display.asm's inset: the flow-first plan's Task
	.ifdef PART1		; 19; the cartridge's: its inboot, above). Nothing
	ldx #0			; before this reads an input; detect's PAL flag
lw_cp	lda lowsrc,x		; and every read after it go by INOK.
	sta LOWAT,x		; PARTS: inset is in the block for low RAM, LINSET
	lda lowsrc+$100,x	; (low.asm), which the start part copies down
	sta LOWAT+$100,x	; first, $0480-$07FF (low RAM has passed)
	lda lowsrc+$200,x
	sta LOWAT+$200,x
	inx
	bne lw_cp
lw_c2	lda lowsrc+$300,x
	sta LOWAT+$300,x
	inx
	bpl lw_c2
	ldx #wllen		; and the wait for release's time-out (wrlow.asm,
lw_c3	lda wlsrc-1,x		; WRLOW: every part's waitrel calls it there)
	sta WRLOW-1,x
	dex
	bne lw_c3
	.endif
	.ifdef PARTS
	jsr LINSET
	.else
	jsr inset
	.endif
	.endif
	jsr detect		; the machine (display.asm)
	.ifndef NORAMK		; (the 8K memory test: main RAM is all there is)
	lda MACHINE		; a 400/800: no more RAM, and port B is joystick
	beq rk_end		; ports 3 and 4. (The PIA bad, PIACHK: MACHINE is 0,
				; so no PORTB write: main RAM, as the probe above
				; found it, is all the line counts)
	lda PORTB
	pha
	and #$FE		; OS out
	sta PORTB
	ldx $C000		; RAM under the OS: does an inverted byte stick?
	txa
	eor #$FF
	sta $C000
	cmp $C000
	stx $C000
	bne rk_x
	lda RAMK		; 64K
	adc #15			; (C is set: the CMP matched)
	sta RAMK
	pla			; extended bank 0 in
	pha
	and #$E2
	sta PORTB
	ldx $4000
	txa
	eor #$FF
	sta $4000		; if that went to main RAM, it shows there
	pla
	pha
	sta PORTB
	txa
	eor #$FF
	eor $4000		; Z: main RAM changed, no extended RAM
	bne rk_xe
	stx $4000
	beq rk_x
rk_xe	pla			; extended RAM: put its byte back
	pha
	and #$E2
	sta PORTB
	stx $4000
	lda RAMK		; 128K
	clc
	adc #64
	sta RAMK
rk_x	pla
	sta PORTB
rk_end
	.endif
	.endif			; (LRONLY)
