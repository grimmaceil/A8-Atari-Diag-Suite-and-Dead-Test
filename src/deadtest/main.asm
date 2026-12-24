; The dead test (docs/superpowers/specs/2026-11-20-dead-test-design.md):
; the cartridge starts in diag mode, the OS jumps here before it touches
; RAM, and this tests and tells what it can with no RAM, then hands over
; to the suite.
;
; One source, assembled once per dead bank (build.py's build_dead):
;   DTBANK      this bank's number (DEADBK on; the standalone: 0)
;   DEADBK      the first dead bank (the tail's stub selects it)
;   STANDALONE  the plain 8K cartridge: one bank, no bank switching, no
;               suite to hand over to
;   ROMID       the 8 Mbit: with no RAM anywhere the ROM phase
;               (romid/common.asm), in banks RIDBK on (build/ridbanks.asm)
;   RIDTURN     a ROM-phase turn's display bank (romid/turn.asm), T_<T>
;   RIDPLAIN    a ROM-phase plain bank (romid/plain.asm: the plain show of
;               a group of turns' lines, build/ptext.asm), with DTOPAT the
;               display banks' dtop's address
;   SPKBK       (build/ridbanks.asm) the speaker's bank, with DTBANK = SPKBK:
;               POKEY out's round (spkbank.asm), after test 2's bank
;   NOPIA       the bad-PIA round's banks (the flow-first plan's Task 8,
;               call C3; ruling F5: which code runs is the PIA's state),
;               after SPKBK: with DTBANK = NOPIABK the show bank's code
;               (show.asm, frame.asm, skind.asm) and with DTBANK = SPKNPBK
;               the speaker's (spkbank.asm), each reading no PIA (no store
;               but S, no sticks, no flag) and writing none
; Every dead bank starts with the same three entries:
;   $A000  cold start (the tail's stub, from whichever bank the cartridge
;          powered up in)
;   $A003  a phase, Y saying which (from another dead bank, by XBANK; the
;          first dead bank's, the 8 Mbit's: Y = 0 the next round's door,
;          phase below, then round; Y = 1 round)
;   $A006  rts: the dead banks' init address (their ordinary header's: an
;          OS start with a dead bank in calls it; the hand-over runs no OS
;          start, it jumps to the bank's tail at $BFE0: handover)
; The font (tools/mkfont.py: characters 0-63, our own) sits at FONTAT in
; every bank that shows text; code and data stay below $BF00 (the code
; banks' CRC32 covers $A000-$BEFF) and below the font.
	icl '../common/hw.asm'
; The signals (src/common/signals.txt, tools/mksignals.py, made before
; anything is assembled): the tone tables' macros (kinds.asm, show.asm,
; spkbank.asm) and the parts' crumbs, CRUMB_<PART> (the flow-first plan's
; Task 3: each test paints the border with its part's crumb as it starts,
; so a machine that stops shows where; the status colours and the code's
; flashes take the border back when a result shows). Not the standalone's:
; no room (build.py prints it).
	icl '../../build/signals.asm'

FONTAT	= $BC00			; 1K-aligned for CHBASE; chars 0-63 = 512 bytes
XBANK	= $BFF0			; the tail's bank switch: bank X, then its $A003
C_LUM	= $0C			; text luminance, as the suite's C_TEXTLUM
DDRA	= $D300			; PIA direction registers (PACTL/PBCTL bit 2 = 0):
DDRB	= $D301			; stage B's results (stageb.asm)
GRAFP0	= $D00D			; player 0, written directly (no P/M DMA)
HITCLR	= $D01E			; clears the collision registers
P0PF	= $D004			; player 0's playfield collisions

	.ifdef ROMID		; the ROM phase (symbols and macros, no bytes):
	icl '../../build/ridbanks.asm'	; its turns and banks,
	icl 'romidsym.asm'		; its lines' numbers (RT_<T>_*),
	icl 'romid/common.asm'		; its turn list and macros
	.endif
	.if [DTBANK=DEADBK] .and [.not .def STANDALONE]
	icl 'probe.asm'		; (macros: each round's P_PIAF)
SPK_DOOR = $35			; (framemac.asm's, which this bank doesn't include:
	.endif			; deadtest.py --static, static_spkbk2)

; SHOWB, SPKB: this bank is the show bank (DEADBK+1, or with NOPIA NOPIABK)
; or the speaker's (SPKBK, or with NOPIA SPKNPBK).
	.ifdef NOPIA
SHOWB	= [DTBANK=NOPIABK]
SPKB	= [DTBANK=SPKNPBK]
	.elseif .def ROMID
SHOWB	= [DTBANK=DEADBK+1]
SPKB	= [DTBANK=SPKBK]
	.else
SHOWB	= [DTBANK=DEADBK+1]
SPKB	= 0
	.endif

; SHOW0: the bank a jump to the show bank's phase 0 (Y = 0) goes to: on the
; 8 Mbit the console bank (conbank.asm), which sends the round's first
; lines on the serial console and goes on to the show bank itself.
	.ifdef ROMID
SHOW0	= CONBK
	.else
SHOW0	= DEADBK+1
	.endif

	opt h-f+
	org $A000
dtcold	jmp cold
dtphase	jmp phase
dtrts	rts

; cold: from the OS's diag jump: interrupts off, every chip set here (the
; OS hasn't cleared any register yet), the screen from ROM.
; round (the 8 Mbit's DEADBK, its phase with Y = 0): the next round, the
; same way (the flow-first plan's Task 2; the tree's "Phase 1: the loop for
; every case"): every round runs the RAM test again (stage B), then stage
; A where a page passed, the console bank's lines and the show (or SPKBK),
; so a fault that starts after power-on is caught on a later round. A pass
; is held 15 s (show.asm's spdone), a fault's code plays once with its
; words and its quiet, the no-RAM machine's ROM phase runs its turns: then
; this again (show.asm's ph_n and rn_e, spkbank.asm's spk_end,
; romid/common.asm's RIDEND), until a fresh press with the RAM passed goes
; on to the suite, or the run goes on by itself at the next round's door
; (phase, below: no input left, or GTIA out; the flow-first plan's Task
; 15). Nothing of a round is kept for the next: the chips set
; as at the cold start, no OS ROM routine.
; The PIA first (the 8 Mbit; the flow-first plan's Task 6, call C4): no
; PIA write before its probe, probe.asm's P_PIAF, whose writes can't move
; an XL/XE's memory controller wherever a stuck register select lands them
; (the PIA write table, .superpowers/sdd/2026-12-01-flow-first/, section
; 6.3). Proved, the round's set-up (the port registers $3C here, then
; stage B's $FF to both ports before $00 to the direction registers: port
; B's latch $FF before DDRB is written, the table's N6) and the RAM test
; that keeps its results in the PIA (stage B). Not proved (a select fault,
; or any other wrong read), nothing more is written to it (ruling F5):
; bank 1 tested with no store (stageb.asm's sbns), its verdict in S, then
; sbdone_np. The standalone keeps its own start ($3C first: its md5).
cold
round	sei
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
	.ifdef STANDALONE
	lda #$3C		; PIA: the port registers; motor off, command high
	sta PACTL
	sta PBCTL
	.endif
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
	.if DTBANK=DEADBK
	.ifndef STANDALONE
	lda #CRUMB_PIA		; the PIA's probe first, its crumb (Task 3's
	sta COLBK		; scheme): a machine that stops in it shows it
	P_PIAF rd_set,rd_np,rd_np
rd_set	lda #$3C		; proved: the port registers; motor off, command
	sta PACTL		; high (then stage B's start: the latch $FF, then
	sta PBCTL		; the direction registers)
	lda PORTA		; the sticks (port A, $3C: its register), the PIA
	lsr			; proved: a line down on either (stick 2's nibble
	lsr			; over stick 1's: the three-ways plan's Task 4, each
	lsr			; port's lines sampled) in Y bits 0-3 (0: held), bit
	lsr			; 7 the PIA proved (on to stage B); the PIA bad: none
	and PORTA		; held, bit 7 clear (on to sbns, which writes none)
	ora #$F0
	tay
	bne rd_in
rd_np	ldy #$0F
; The inputs held at the round's start (the flow-first plan's Task 14, F4,
; calls C8 and C5, re-review R8: a dead chip's bus is never a held input):
; each group read only after its chip answers, by the probes Task 13's
; readers ask (registers only): the keyboard (SKSTAT bit 2) after P_POKEYQ
; and P_TIMER2; START, SELECT, OPTION and fire on either stick (CONSOL bits
; 0-2, TRIG0, TRIG1) after P_GTIA; the sticks (port A, both ports' lines:
; PACTL $3C here) right after the round's P_PIAF passed, above. With POKEY
; out (P_POKEYOUT, the out rule) the keyboard is not read (Mike's ruling
; F14-2, 2026-12-19: its registers read the empty bus, keys at random), the
; console keys, fire and the sticks are, as with POKEY there. One held: the
; friendly warning (pw_go, below), then the RAM test as ever. Nothing is
; kept (no RAM yet): stage A's sample (spkbank2.asm's s2_hd) reads them
; again after it, where bank 1 is proved, and keeps them there (R_STUCK) for
; the readers, which drop a held console key's, key's or stick's group (a
; held fire is named and no more: ruling FR-2); with no RAM nothing goes on
; anyway, and the code again and the screen off act on a fresh press only.
; (SELECT and OPTION: ruling FR-1, 2026-12-21; the sample took START's bit
; alone, and one of them stuck was dropped nowhere and warned of nowhere.)
; Each probe paints its part's crumb (Task 3's scheme).
rd_in	lda #CRUMB_POKEY
	sta COLBK
	P_POKEYOUT rd_c		; (out: no key read, F14-2)
	P_POKEYQ rd_c
	P_TIMER2 rd_c
	lda SKSTAT		; a key down
	and #4
	beq pw_go
rd_c	lda #CRUMB_GTIA
	sta COLBK
	P_GTIA rd_s
	lda TRIG0		; fire on either stick (0: down),
	and TRIG1
	lsr
	bcc pw_go
	lda CONSOL		; or START, SELECT or OPTION
	and #7
	eor #7
	bne pw_go
rd_s	tya			; the sticks (read above)
	and #$0F
	eor #$0F
	beq rd_go
; pw_go: the friendly warning (signals.txt's row 9, its dead-test shape;
; Mike, 2026-11-18: a warning must not sound or look like a fault: the
; border bright orange, three "pew" beeps, never red or the buzz;
; common/insamp.asm's, the suite's): three shots, each a glide down from
; AUDF 16 (1.9 kHz) to 127 (250 Hz), on POKEY's voice 1 (a pure tone) and,
; at about its pitch, the console speaker (CONSOL bit 3, a period a step:
; F7's both outputs), the border orange; the first a step of one AUDF a
; period (0.24 s), the second two (0.12 s), the third three (0.08 s): each
; quicker; then 0.1 s quiet and dark. About 0.75 s, counted: no timer, no
; WSYNC (S the pitch, free until stage B sets it; X a half period's count,
; 27 cycles a turn, against AUDF n's 28(n + 1); A the speaker's bit, then
; the quiet's count; Y's bit 7 kept, bits 0-1 the shot's step).
pw_go	tya
	and #$80
	ora #1
	tay
pw_s	lda #SG_ORANGE		; a shot: the border orange, the voice on
	sta COLBK
	lda #$AA		; (a pure tone, volume 10: the suite's)
	sta AUDC1
	ldx #16
	txs
pw_p	tsx			; a step: the pitch on POKEY, a period on the
	stx AUDF1		; speaker, high then low
	lda #8
pw_h	sta CONSOL
	tsx
pw_d	:11 nop
	dex
	bne pw_d
	eor #8
	beq pw_h
	tsx			; the next pitch: the shot's step on
	tya
	and #3
pw_i	inx
	sec
	sbc #1
	bne pw_i
	txs
	cpx #128
	bcc pw_p
	lda #AUD_OFF		; the quiet after it, the border dark (the suite's
	sta AUDC1		; $A0)
	sta COLBK
	lda #140		; (140 x 1,289 cycles: 0.1 s)
pw_q	ldx #0
pw_w	dex
	bne pw_w
	sec
	sbc #1
	bne pw_q
	iny			; the next shot, a step more; three
	tya
	and #3
	bne pw_s
; On to the page's rows (row.asm: the one-page plan's Task 3), the first in bank
; ROWB; the last comes back at phase 2 (ph_2) for today's RAM test, until its rows
; (Task 4) and the OS's (Task 5) take their places among them.
rd_go	ldx #ROWB
	lda #0			; (row.asm's RA_TEST)
	sta DMACTL		; the screen is theirs
	jmp XBANK
ph_2	lda #<dl		; the screen again: the rows' lists were theirs
	sta DLISTL
	lda #>dl
	sta DLISTH
	lda #$22
	sta DMACTL
	P_PIAF rd_b,rd_nb,rd_nb	; the PIA again (nothing said here what it was): proved,
rd_nb	jmp sbns		; the RAM test's store in it (stage B), else none (sbns)
rd_b	lda #$3C		; (as rd_set)
	sta PACTL
	sta PBCTL
	lda #CRUMB_RAM		; the RAM test's crumb (stage B, every round)
	sta COLBK
	.endif
	jmp stageb		; the RAM test (stageb.asm), then sbdone
	.else
	jmp *			; (only the first dead bank is entered cold)
	.endif

; sbdone: stage B's results are in the store (S, the PIA's DDRA and DDRB,
; PACTL/PBCTL bit 0: stageb.asm): on to the show bank (phase 0), or in the
; standalone straight on.
	.if DTBANK=DEADBK
; Bank 1 good with its upper 8K left out (nothing answered there, and
; $3F00 doesn't keep what's written): an 8K machine when nothing answers
; above it either (banks 2 and 3 $FF); RAM above an empty $2000-$3FFF is a
; fault, bank 1 NO RAM ($FF). (The show bank's row 5 makes the same test.)
; The 8 Mbit's store: bank 1 in S, bank 2 in DDRB, bank 3 in DDRA (the
; flow-first plan's call C1); the standalone's: bank 1 in DDRA, bank 3 in
; S (its md5).
	.ifdef STANDALONE
sbdone	lda DDRA
	.else
sbdone	tsx
	.endif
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
	.ifdef STANDALONE
	tsx
	inx
	beq sb_8x
sb_8f	lda #$FF
	sta DDRA
	.else
	lda DDRA
	cmp #$FF
	beq sb_8x
sb_8f	ldx #$FF
	txs
	.endif
sb_8x
	.ifdef STANDALONE
	ldy #0
	jmp phase
	.else
	ldy #1			; a bank passed: stage A uses it, from the bank
	tsx			; built for that page: bank 1's $0400 (S 0:
	bne sb_2		; DEADBK+2), bank 2's $4000 (DDRB 0: +3), bank
	ldx #DEADBK+2		; 3's $8000 (DDRA 0: +4)
	jmp XBANK
sb_2	ldx #DEADBK+3
	lda DDRB
	beq sb_a
	inx
	lda DDRA
	bne sb_n
sb_a	jmp XBANK
sb_n
	.ifdef ROMID
	lda #0			; (the screen off: the console bank has no display
	sta DMACTL		; list; the show bank turns it on again)
	.endif
	ldx #SHOW0		; none: straight to the results
	ldy #0
	jmp XBANK

; sbdone_np: from sbns (stageb.asm: the round's PIA probe failed, nothing
; stored in the PIA; the flow-first plan's Task 6, call C13): bank 1
; proved (S 0: zero page and the stack with it): stage A from $0400 with
; Y = 2, the PIA's verdict (ramcode.asm's rstart: R_ROMBAD bit 4, the OS
; not judged, no second probe: call C4); else straight to the results
; (sb_n). Banks 2 and 3 are not tested with the PIA bad.
sbdone_np tsx
	bne sb_n
	ldx #DEADBK+2
	ldy #2
	jmp XBANK
	.endif
	icl 'stageb.asm'
	.endif
	.if SHOWB		; the show bank, or NOPIABK (NOPIA)
GOESON	= 1			; (this bank goes on: handover, below)
	icl 'show.asm'
	.ifdef NOPIA		; (text.txt without NEEDRAM and SPK: build.py; with
	icl '../../build/dtextnp.asm'	; NOPIA the bad-PIA round's RAM rows too)
	.else
	icl '../../build/dtextshow.asm'
	.endif
	.ifdef SPEECH
	icl '../../build/speech.asm'
	.endif
	.ifdef NOPIA
	.if RIDNPPIA<>NP_PIA
	.error "build/ridbanks.asm's RIDNPPIA is not build/speech.asm's NP_PIA"
	.endif
	.endif
	.endif
	.ifdef ROMID		; the speaker's bank (POKEY out: the show bank's
	.if SPKB		; probes failed), or SPKNPBK (NOPIA)
GOESON	= 1			; (this bank goes on: handover, below)
	icl 'spkbank.asm'
	.endif
	.endif
	.ifdef STANDALONE
	icl 'show.asm'
	icl '../../build/dtextstd.asm'
	.endif
	.if DTBANK>=DEADBK+2 .and DTBANK<=DEADBK+4
SABASE	= [DTBANK-DEADBK-2]*$4000+[DTBANK=DEADBK+2]*$0400
	icl 'stagea.asm'
	.endif
	.ifdef RIDTURN		; a ROM-phase turn's display bank: its lines
	icl 'romid/turn.asm'	; (build.py: build/rtext.asm, this turn's)
	icl '../../build/dtextrid.asm'	; (text.txt's lines of a turn's screen: build.py's
					; TURNLINES)
	icl '../../build/rtext.asm'
	.endif
	.ifdef RIDPLAIN		; a ROM-phase plain bank: its turns' lines, plain
	icl 'romid/plain.asm'	; (build.py: build/ptext.asm, this group's)
	icl '../../build/ptext.asm'
	.endif

; phase: Y says which: 0 the results (the show bank), 1 stage A; in a
; ROM-phase bank, its turn (Y: romid/common.asm; a plain bank's line:
; romid/plain.asm); in the speaker's bank, 0
; its round; in the first dead bank (the 8 Mbit's), 0 the next round, by its
; door, and 1 the round itself (the door's answer).
phase
	.if [DTBANK=DEADBK] .and [.not .def STANDALONE]
; The next round's door (the flow-first plan's Task 15; Mike's F1 and the
; coordinator's F6): every way to the next round comes here with Y = 0 (the
; show bank's ph_n and rn_e, SPKBK2's sq_rd, RIDEND, hb_m) and S
; still the last round's bank 1 (nothing between stage B and here moves S).
; With it proved (S 0: RAMOK's rule, R31) the round that just ended may go
; on by itself: asked in the speaker's second bank (spkbank2.asm's s2_dr, A
; SPK_DOOR: a bank move, this bank has its 1K floor), before anything of
; the last round is lost (its page: R_STUCK, R_ROMBAD, R_PLAYS; the PIA's
; store). The screen off first (Y is 0: no display list there). It answers
; with the hand-over (the show bank's or NOPIABK's spk_n, SN_GO), the code
; again (SHOW0 or NOPIABK, Y 0), or the round: here again with Y 1. Bank 1
; not proved: the round (nothing goes on, nothing to count in).
	cpy #2
	bne *+5
	jmp ph_2		; (the last row's way back)
	cpy #0
	bne ph_r
	tsx
	bne ph_r
	sty DMACTL
	lda #SPK_DOOR
	ldx #SPKBK2
	jmp XBANK
ph_r	jmp round
	.endif
	.if [SHOWB] .or [.def STANDALONE]
	cpy #0
	.if [.def SPEECH] .and [.not .def NOPIA]
	bne pz_n		; 0: phase 0 from the console bank (A 0, its cb_out),
	cmp #SPK_OV		; or from the speaker's bank's first pause (A
	bne pz_t		; SPK_OV: spkbank.asm's sk_pa, POKEY's voice
	jmp sh_ovy		; working, its timer not, in an over-voltage round:
pz_t	cmp #SPK_TUNE		; "check the power supply" first, the flow-first
	bne pz_s		; plan's Task 11, fix round 1, ruling T11-1; its
	jmp sh_tune		; SPK_PICK, the fault's phrase alone, goes to SPKBK2's
pz_s	cmp #SPK_E		; spkf since Task 13), or from SPKBK2 with the round's
	bne pz_o		; probes passed (A SPK_TUNE: framemac.asm, Task 13);
	jmp spdone		; or from SPKBK2 after a phrase's speaker's pass (A
pz_o	cmp #SPK_OVE		; SPK_E: spdone; SPK_OVE, the over-voltage line's:
	bne pz_w		; the tune; Task PO, framemac.asm)
	jmp sh_ovn
pz_w	jmp show
pz_n	jmp spk_n		; (a spoken phrase's next node, from a word bank)
	.else
	bne *+5
	jmp show
	.ifdef SPEECH
	jmp spk_n		; (a spoken phrase's next node, from a word bank)
	.endif
	.endif
	.endif
	.if DTBANK>=DEADBK+2 .and DTBANK<=DEADBK+4
	cpy #1			; 1: stage A, the round's PIA probe passed; 2 (bank
	beq *+6			; 1's page alone: main.asm's sbdone_np): it failed
	cpy #2
	bne *+5
	jmp stagea
	.endif
	.ifdef RIDTURN
	jmp rid_in		; a turn's display bank
	.endif
	.ifdef RIDPLAIN
	jmp pl_in		; a plain bank: line Y, plainly
	.endif
	.ifdef ROMID
	.if SPKB
	cpy #0
	bne *+5
	jmp spk_loop		; the speaker's round (show.asm's sh_spk)
	.ifndef NOPIA		; Y not 0: SPKBK2's first-pause look found no voice
	cmp #SPK_NVO		; (framemac.asm, the flow-first plan's Task 13): an
	bne *+5			; over-voltage round's screen chosen again, or the
	jmp sq_p3		; pause plays
	jmp sk_nv
	.endif
	.endif
	.endif
	jmp *			; (no other phase)

; handover: on to the suite with no OS ROM routine (Mike, 2026-11-27: "don't
; use the roms use your own routines"; the OS's cold start, ($FFFC), needs
; the very chips this may have found missing): this bank's own tail at
; $BFE0 switches to bank 0 and runs its $A000, the suite's entry, which
; sets the chips and the PIA itself (common/boot.asm). GTIA is cleared here
; as the OS's start cleared it (player 0 drew the bit boxes); POKEY and
; ANTIC are the entry's. $033D-$033F: the XL/XE OS takes them for its
; warm-start magic (a RESET later must start cold). Only the banks that
; can go on jump here, the show bank and the speaker's (SPKBK: its fresh
; press), and the bad-PIA round's two (NOPIABK, SPKNPBK: the flow-first
; plan's Task 8), so only they have it, GOESON (deadtest.py --static;
; ruling R52: each format carries only code it can run, every bank that can
; go on has its own; not the standalone, which never goes on, nor a
; ROM-phase bank, which never hands over).
; No POKEY gate (Mike's ruling F14-2, 2026-12-19, which took F14's out: with
; POKEY out START or a stick's right goes on, and the suite runs with it out:
; its own sample, inboot, trusts the keyboard only by C5, and tests 2 and 5
; say NOT TESTED (POKEY), the flow-first plan's Tasks 17-18). No way here
; is a keyboard read with POKEY out: every key read asks C5 (P_POKEYQ and
; P_TIMER2, or a kernel show's heartbeat) at that look, which an empty bus
; fails (an XL/XE's $FF fails P_TIMER2; a varying one passes both about 1
; time in 2^64, the out rule's own odds), and the speaker's round asks the
; out rule before it (spkbank.asm's spk_k). Every way here is a fresh press,
; or the door's F1 (spkbank2.asm's s2_dr: no way to press left; with POKEY
; out too since ruling FR-3),
; with this round's RAM test's bank 1 proved (S 0: RAMOK; "halt on RAM
; failure", ruling R31), the PIA good or bad: the PIA's gate (FX2, ruling
; R42's interim) and its refusal naming the PIA (ho_pia, R50) went with the
; flow-first plan's Task 8 (call C11): a bad PIA's round reads nothing of
; it (NOPIABK), and the suite proves the PIA again at its boot (its own
; P_PIAF: Task 7) and names it there (FOUND: ? (PIA BAD)).
; The input status goes with it (the three-ways plan's Task 2b): INSTAT, in
; bank 1's page (framemac.asm; SPKBK2's s2_hd wrote it this round, after the
; RAM test proved that page, and every bank with this code is entered after
; it), which the suite's boot keeps over its clear and ANDs with its own
; probes (boot.asm, chipchk.asm's inboot). Nothing is written here: this is
; in four banks, none with a status of its own to add, and a chip lost since
; the sample fails the suite's probe.
	.ifdef GOESON
handover
ho_go	lda #0
	sta DMACTL		; (the screen off while the suite starts)
	sta $033D
	sta $033E
	sta $033F
	ldx #$1F		; GTIA: every register 0
ho_gt	sta $D000,x
	dex
	bpl ho_gt
	jmp $BFE0		; the tail: bank 0, its $A000
	.endif

	.ifndef STANDALONE
	.if [[*+11]^[*+11+39]]&$F000	; (ANTIC's screen counter wraps at 4K: a
	:[[*+11+39]&$F000]-[*+11] dta 0	; title row, scr, that would cross one
	.endif				; starts at it, its display list before it)
	icl 'screen0.asm'
	.endif
	.ifdef RIDTURN		; ANTIC's counters wrap: the display list's within
	.if [dtop^[djvb+2]]&$FC00	; 1K, the screen's within 4K
	.error "the kernel's display list crosses a 1K boundary"
	.endif
	.if [scr^[scr+39]]&$F000
	.error "the title row crosses a 4K boundary"
	.endif
	.endif

	.if *>FONTAT
	.error "the dead test's code runs into its font"
	.endif
	org FONTAT
	ins '../../build/dtfont.bin'
	.if DTBANK>=DEADBK+2 .and DTBANK<=DEADBK+4
	icl 'detail.asm'	; stage A's data after the font: the detail row's
	.if *>$BF00		; pieces (the specific-diagnoses plan's Task D2),
	.error "stage A's data after the font: past $BEFF"	; rows 12-14's texts (Task 16)
	.endif
	.elseif .not .def STANDALONE
; The arrows (the three-ways plan's Task 4: the hint rows' stick ways, as the
; suite's rows have them): the suite's font's four (font.txt's $5C-$5F: up,
; down, left, right) after the 64, screen codes $40-$43, as the suite's bank
; 0 has them (tape1's ARB): text.txt's arrows (mkdtext.py), the results
; page's rows. No room taken before the font.
	ins '../../build/sfont.bin',$5C*8,32
	.ifdef ROMID
	.if SHOWB		; (a show bank: those of its rows 22 and 23's lines
	.ifdef NOPIA		; that sit here, build.py's K3TAIL: no room before
	icl '../../build/dtextnp2.asm'	; the font taken)
	.else
	icl '../../build/dtextshow2.asm'
	.endif
	.if *+15>$BF00
	.error "a show bank's lines after its font: past $BEFF"
	.endif
	:15 dta 0		; (blank: a row that starts inside the last line)
	.endif
	.ifdef RIDPLAIN		; (a plain bank: five of its rows' lines, build.py's
	icl '../../build/ptext2.asm'	; PLAINTAIL: the three-ways plan's Task 5)
	.if *>$BF00
	.error "a plain bank's lines after its font: past $BEFF"
	.endif
	.endif
	.ifdef RIDTURN		; (a turn's display bank: the same, build.py's
	icl '../../build/dtextrid2.asm'	; TURNTAIL: the three-ways plan's Task 5)
	.if *+15>$BF00
	.error "a display bank's lines after its font: past $BEFF"
	.endif
	:15 dta 0
	.endif
	.if SPKB
; The results page's rows 22 and 23 (framemac.asm's SPK3: one address in
; SPKBK and SPKNPBK; conbank.asm's KEYPICK picks the two rows): this bank's
; own ways (SPKNPBK, NOPIA, reads no stick), and POKEY out's notice
; (text.txt's KEYS OUT: also this bank's own POKEY-out screens',
; build/dtextspk.asm's lists). Each line 40 bytes.
	.if *<>SPK3
	.error "the speaker's lines: not at framemac.asm's SPK3"
	.endif
	.ifdef NOPIA
	dta d'T/SELECT=TONES  F/OPTION=FLASH'
	:40-30 dta 0
	dta d'SELECT=TONES  OPTION=FLASH'
	:40-26 dta 0
	.else
	dta d'T/SELECT/',$41,d'=TONES  F/OPTION/',$40,d'=FLASH'
	:40-34 dta 0
	dta d'SELECT/',$41,d'=TONES  OPTION/',$40,d'=FLASH'
	:40-30 dta 0
	.endif
DT_KEYS_OUT_L
	dta d'POKEY OUT: NO KEYS, IT LOOPS BY ITSELF'
	:40-38 dta 0
	dta d'NO GO (BANK 1)'
	:40-14 dta 0
	.ifdef NOPIA		; (the last: a row may start inside it, SPK3_ST, and
	dta d'SPACE/START=GO ON'	; the blank row is its tail, SPK3_NO)
	.else
	dta d'SPACE/START/',$43,d'=GO ON'
	.endif
	:$BF00-* dta 0
	.endif
	.endif
	.endif
	.ifdef STANDALONE
; The standalone, after its font (no room before it): the arrows (the suite's
; font's up and down, screen codes $40 and $41 of the four, as the
; cartridge's banks have them above: its keys row's stick ways, text.txt's
; KEYS; the three-ways plan's Task 6), the start-up screen, and the tune's
; tables (show.asm's, v0.16's sounds: moved here to make room before the
; font for tick's gates).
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
	.endif
