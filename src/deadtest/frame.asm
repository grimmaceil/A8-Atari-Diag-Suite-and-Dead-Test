; The frame kernel, shared by the dead test's display banks: one frame of the
; results screen (frame .. djvb), ending in a jump to rdisp. It uses A and X
; (and the V flag: the verdict's colour across its wait) only; Y is passed
; through to rdisp (the including bank's state, and ROW9 may read it). The
; cartridge's kernel leaves V for rdisp: GTIA's console port answering, its
; row 21's P_GTIA (the flow-first plan's Task 13; a turn's rdisp takes it on
; to the reader's bank, romid/rkeys.asm).
;
; Include order: icl 'framemac.asm' before any macro use, and icl 'frame.asm'
; where the kernel goes in the bank.
;
; The including bank defines:
;   rdisp   a label: where the frame ends (the show bank's tick).
;   ROW9    a macro, needed only when STANDALONE is not defined: sets
;           DLISTL/DLISTH for row 9 and ends by jumping to fr_o9 (row 9's
;           line is set) or to fr_n9 (a blank row 9).
;   C_NONE  the colour of a bank with no RAM (C_GREEN and C_RED come from
;           the common defs).
;   scr     the title row's screen memory (dtop points at it).
;   DT_*    the text fragments: DT_BLANK, DT_ZP_OK/BAD, DT_STACK_OK/BAD,
;           DT_B1_OK/BAD/NONE/OK8, DT_B2_*, DT_B3_*, DT_VERDICT_PASS/FAULT,
;           (not STANDALONE) DT_VERDICT_MANY (over-voltage: row 20),
;           (STANDALONE) DT_KEYS, and (not STANDALONE) DT_NEEDRAM, row
;           12's with no RAM: show.asm and romid/turn.asm make it
;           DT_BLANK; with NOPIA (NOPIABK) DT_B1_NP, DT_B2_NC, DT_B3_NC;
;           the 8 Mbit's show bank, NOPIABK and display banks, in the KEYS
;           line's place, rows 22 and 23's fragments fq_* and their table
;           fr_ql, fr_qh (show.asm, romid/turn.asm: the three ways' lines,
;           text.txt's K3), a display bank's fr_nl, fr_nh too (bank 1 not
;           proved).
; It reads the RAM test's results (the store: framemac.asm's B1MASK-B3MASK
; and the control registers' bit 0s) and,
; when STANDALONE is not defined, stage A's lines in the work page at $0400,
; $4000 or $8000 (OSROW). With NOPIA (the bad-PIA round's NOPIABK: the
; flow-first plan's Task 8) nothing of the PIA: S alone for rows 2-5 (zero
; page and the stack OK or blank, bank 1 OK, the 8K OK or NOT PROVED), rows
; 6 and 7 NOT CHECKED (PIA), stage A's rows from $0400 with S 0, row 20
; always a fault (OVERVOLTNP), row 22 by S.

; NPCOL: X = row 2's and row 3's colour in the bad-PIA round (NOPIA): green
; with S 0 (zero page and the stack proved with bank 1), else 0 (black: the
; row blank). Uses X.
.macro NPCOL
	tsx
	beq @+
	ldx #0			; (S not 0: black)
	beq @+1
@	ldx #C_GREEN
@
.endm

; OSROW off, done: rows 9-11 with a good page: the line stage A left at
; B+off (B: the first good bank's); with none, on past it.
.macro OSROW
	B1MASK
	bne @+
	SETDL [$0400+:1]
	jmp :2
@	B2MASK
	bne @+
	SETDL [$4000+:1]
	jmp :2
@	B3MASK
	bne @+
	SETDL [$8000+:1]
	jmp :2
@
.endm

; frame: one frame of the results screen. From the vertical blank (VCOUNT
; 124, line 248): the top fragment (blank lines and the title), then each
; row. Every wait is counted (framemac.asm). Row 0's WAITROW counts about
; 25 lines of tries, and from line 248 to row 0 is 44 lines (NTSC) or 94
; (PAL), so WAITVC takes it to line 16 first. A row whose colour goes in X
; works it out after its wait (WAITLAST), in the row before's last line.
frame	WAITVC 124
	SETDL dtop
	.ifndef STANDALONE
	WAITVC 8
	.endif
	PLAIN 0,DT_BLANK
	.ifdef RIDTURN
; A ROM-phase turn's screen (the flow-first plan's Task 9, call C9): the
; title, its line (row 9), over-voltage's verdict alone in row 20 and the
; keys row; rows 1-8, 10-19 and 21 blank, black: nothing of the store read
; (S, PACTL/PBCTL bit 0, DDRB, DDRA: with the PIA bad they read anything,
; ruling F5), no row from a page stage A may not have written
	PLAIN 1,DT_BLANK
	PLAIN 2,DT_BLANK
	PLAIN 3,DT_BLANK
	PLAIN 4,DT_BLANK
	PLAIN 5,DT_BLANK
	PLAIN 6,DT_BLANK
	WAITROW 7		; row 7, then row 8 (below)
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	.else
	.ifdef NOPIA
; The bad-PIA round (NOPIABK: the flow-first plan's Task 8): zero page and
; the stack by S alone (inside bank 1, proved together by sbns: OK, green,
; with S 0; blank and black else: PACTL and PBCTL bit 0 aren't kept there)
	WAITROW 1		; row 1, then zero page's line
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	B1MASK
	bne @+
	SETDL DT_ZP_OK
	jmp @+1
@	SETDL DT_BLANK
@	WAITLAST 2		; row 2: zero page
	NPCOL
	sta WSYNC
	stx COLPF2
	sta WSYNC
	B1MASK
	bne @+
	SETDL DT_STACK_OK
	jmp @+1
@	SETDL DT_BLANK
@	WAITLAST 3		; row 3: the stack page
	NPCOL
	sta WSYNC
	stx COLPF2
	sta WSYNC
	.else
	FLAG 1,PACTL,DT_ZP_OK,DT_ZP_BAD
	WAITLAST 2		; row 2: zero page
	FLAGCOL PACTL
	sta WSYNC
	stx COLPF2
	sta WSYNC
	lda PBCTL
	and #1
	bne @+
	SETDL DT_STACK_OK
	jmp @+1
@	SETDL DT_STACK_BAD
@	WAITLAST 3		; row 3: the stack page
	FLAGCOL PBCTL
	sta WSYNC
	stx COLPF2
	sta WSYNC
	.endif
	SETDL DT_BLANK
	WAITROW 4		; row 4, then bank 1's line
	lda #0
	sta COLPF2
	sta WSYNC
	B1MASK			; (good, and $3F00 doesn't keep what's written:
	bne fr_b1		; an 8K machine, $0000-$1FFF: main.asm's sbdone)
	lda #$55
	sta $3F00
	cmp $3F00
	bne fr_b18
	lda #$AA
	sta $3F00
	cmp $3F00
	bne fr_b18
	lda #0
fr_b1
	.ifdef NOPIA		; (the bad-PIA round: S 0, OK; else NOT PROVED,
	cmp #0			; which bit sbns doesn't keep: never NO RAM,
	bne @+			; Task 6's review M6)
	SETDL DT_B1_OK
	jmp fr_b1x
@	SETDL DT_B1_NP
	.else
	PICK3 DT_B1_OK,DT_B1_BAD,DT_B1_NONE
	.endif
	jmp fr_b1x
fr_b18	SETDL DT_B1_OK8
fr_b1x	WAITLAST 5		; row 5: bank 1
	B1MASK
	MASKCOL C_RED
	sta WSYNC
	stx COLPF2
	.ifdef NOPIA		; (no bit boxes: bank 1 proved, or not proved
	lda #0			; with no bits kept)
	.else
	B1MASK
	cmp #$FF
	bne @+
	lda #0
	.endif
@	sta GRAFP0
	sta WSYNC
	.ifdef NOPIA
; The bad-PIA round: banks 2 and 3 not tested (call C13): NOT CHECKED
; (PIA), black, no boxes; nothing read from the PIA
	SETDL DT_B2_NC
	WAITROW 6		; row 6: bank 2
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	SETDL DT_B3_NC
	WAITROW 7		; row 7: bank 3
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	.else
	B2MASK
	PICK3 DT_B2_OK,DT_B2_BAD,DT_B2_NONE
	WAITLAST 6		; row 6: bank 2
	B2MASK
	MASKCOL C_NONE
	sta WSYNC
	stx COLPF2
	B2MASK
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	B3MASK
	PICK3 DT_B3_OK,DT_B3_BAD,DT_B3_NONE
	WAITLAST 7		; row 7: bank 3
	B3MASK
	MASKCOL C_NONE
	sta WSYNC
	stx COLPF2
	B3MASK
	cmp #$FF
	bne @+
	lda #0
@	sta GRAFP0
	sta WSYNC
	.endif
	.endif			; (not a turn's: rows 1-7)
	SETDL DT_BLANK
	WAITROW 8		; row 8, then the first OS row
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	.ifndef STANDALONE
	ROW9
	.endif
fr_n9	SETDL DT_BLANK
fr_o9	WAITROW 9		; row 9, then the second
	lda #0
	sta COLPF2
	sta WSYNC
	.if [.not .def STANDALONE] .and [.not .def RIDTURN]	; (a turn: blank, C9)
	OSROW $3C4,fr_o10
	.endif
	SETDL DT_BLANK
fr_o10	WAITROW 10		; row 10, then the third
	lda #0
	sta COLPF2
	sta WSYNC
	.if [.not .def STANDALONE] .and [.not .def RIDTURN]	; (a turn: blank, C9)
	OSROW $3C8,fr_o11
	.endif
	SETDL DT_BLANK
fr_o11	WAITROW 11		; row 11, then the other chips' line (row 12)
	lda #0
	sta COLPF2
	sta WSYNC
	.if [.not .def STANDALONE] .and [.not .def RIDTURN]	; (a turn: blank, C9)
	OSROW $3CC,fr_o12
	SETDL DT_NEEDRAM	; (no RAM: blank, the ROM phase has their turns)
	.else
	SETDL DT_BLANK
	.endif
fr_o12	WAITROW 12		; row 12, then the live input row (13)
	lda #0
	sta COLPF2
	sta WSYNC
	.if [.not .def STANDALONE] .and [.not .def RIDTURN]	; (a turn: blank, C9)
	OSROW $3D0,fr_o13
	.endif
	SETDL DT_BLANK
fr_o13	WAITROW 13		; row 13, then what ANTIC and GTIA measured (14)
	lda #0
	sta COLPF2
	sta WSYNC
	.if [.not .def STANDALONE] .and [.not .def RIDTURN]	; (a turn: blank, C9)
	OSROW $3D4,fr_o14
	.endif
	SETDL DT_BLANK
	.ifndef STANDALONE
fr_o14	WAITROW 14		; row 14, then the detail row (15: POKEY's parts by
	lda #0			; name, chips.asm's line 6; blank with none: the
	sta COLPF2		; specific-diagnoses plan's Task D2)
	sta WSYNC
	.ifndef RIDTURN
	OSROW $3D8,fr_o15
	.endif
	SETDL DT_BLANK
fr_o15	PLAIN 15,DT_BLANK
	.else
fr_o14	PLAIN 14,DT_BLANK
	PLAIN 15,DT_BLANK
	.endif
	PLAIN 16,DT_BLANK
	PLAIN 17,DT_BLANK
	PLAIN 18,DT_BLANK
	WAITROW 19		; row 19, then the verdict's line
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	.ifdef RIDTURN
; A turn (call C9, with the specific-diagnoses plan's Task D1): row 20 is
; over-voltage's verdict alone, MANY FAULTS: CHECK THE POWER SUPPLY, asked
; afresh every frame (framemac.asm's OVERVOLT: with bank 1 bad the fresh
; probes, P_PIAF and P_GTIA0; with it proved stage A's page, the PIA one
; part: a turn's kernel show with bank 1 proved is a bad-PIA round's);
; else blank, black (no FAULT or PASS: the store isn't read, F5)
	OVERVOLT fr_vm
	SETDL DT_BLANK
	clv
	jmp fr_v
fr_vm	SETDL DT_VERDICT_MANY
	.else
	ISFAULT fr_vf		; the verdict in V across the wait (its tries are
	SETDL DT_VERDICT_PASS	; X's, and Y is the bank's): clear, a pass
	clv
	.ifdef STANDALONE
	bvc fr_v
	.else
	jmp fr_v		; (past OVERVOLT: out of a branch's reach)
	.endif
fr_vf
	.ifndef STANDALONE
; A fault: over-voltage first (framemac.asm's OVERVOLT, asked afresh every
; frame: nothing kept): two or more unrelated parts bad, and the verdict is
; DT_VERDICT_MANY, MANY FAULTS: CHECK THE POWER SUPPLY. (fr_ov: the show
; bank's show asks the same code before the tune, with Y = OV_ASK, a value
; no tune position has: its answer goes back to sh_ovn or sh_ovy.)
fr_ov	OVERVOLT fr_vm
	cpy #OV_ASK
	bne fr_vn
	jmp sh_ovn
fr_vn	SETDL DT_VERDICT_FAULT
	jmp fr_vs
fr_vm	cpy #OV_ASK
	bne fr_vy
	jmp sh_ovy
fr_vy	SETDL DT_VERDICT_MANY
fr_vs
	.else
	SETDL DT_VERDICT_FAULT
	.endif
	.endif			; (not a turn's: row 20's verdict)
	bit dtop		; (set: dtop's first byte, $70, has bit 6 set)
fr_v	WAITLAST 20		; row 20: the verdict
	.ifdef RIDTURN
	ldx #0			; (a turn's blank row: black)
	.else
	ldx #C_GREEN
	.endif
	bvc @+
	ldx #C_RED
@	sta WSYNC
	stx COLPF2
	sta WSYNC
	SETDL DT_BLANK
	WAITROW 21		; row 21, then the keys: on a fault, and (not the
	lda #0			; standalone, whose pass never goes on) on a pass
	sta COLPF2		; too, which loops until a press (call C14: a pass
	sta WSYNC		; has the RAM passed, no PIA BAD: DT_KEYS)
	.ifdef STANDALONE
	ISFAULT fr_kf
	SETDL DT_BLANK
	jmp fr_k
fr_kf
	.endif
	.ifndef STANDALONE
; With the RAM failed (S not 0) nothing goes on, and the row says why (the
; specific-diagnoses plan's Task D4): NO RAM (text.txt's K3 NORAM) only
; with no RAM anywhere, every bank's row NO RAM (S, DDRB and DDRA $FF, as
; rows 5-7 read them), else NO GO (BANK 1), bank 1 is why: under banks 2 and
; 3 OK, or with
; nothing above it (a 16K machine: RAM, but bank 1 bad), or bank 1 with
; none at all under RAM. Nothing kept: the store as rows 5-7 read it, and
; only to pick between two lines that both say nothing goes on: no gate
; reads it. In the bad-PIA round (NOPIA: the flow-first plan's Task 8;
; Task 6's review M6) by S alone: NO GO (BANK 1) (bank 1 not proved: nothing
; goes on; NO RAM can't be told there, banks 2 and 3 unread). With the RAM
; passed the ways' rows, the PIA good or bad: a fresh press goes on (the hand-over's
; PIA gate, FX2, and its NO GO ON (PIA) went with Task 8: call C11). A
; ROM-phase turn's (RIDTURN: the flow-first plan's Task 9, call C9, row 22
; by S) asks probe.asm's P_PIAF before DDRB and DDRA: they are read only
; with it passing (ruling F5; the turns follow a PIA-good no-RAM round and
; a bad-PIA round alike, and shared banks can't tell which by the code
; that runs); failing, NO GO (BANK 1) as NOPIABK's (M6). With S 0 a fresh
; press goes on from a turn too (romid/rkeys.asm).
; First GTIA's console port, asked afresh each frame here, in row 21's time
; (probe.asm's P_GTIA: the flow-first plan's Task 13): its answer in V, for
; row 22's line below and for the inputs after the frame (show.asm's tick,
; a turn's reader, romid/rkeys.asm: nothing in the rows' waits, B1MASK-B3MASK or
; P_PIAF changes V), which read START, SELECT, OPTION and fire only with it
; set: one look a frame, about 200 cycles.
	clv
	P_GTIA fr_g
	.ifndef RIDTURN		; (the show bank, NOPIABK: a turn's reader drops it
	tsx			; itself) START or fire held at the round's start
	bne fr_gv		; (R_STUCK, read with bank 1 proved, RAMOK: the
	lda R_STUCK		; flow-first plan's Task 14, F4): their group out, as
	and #STK_CON		; GTIA's port failing (V clear: the keyboard and the
	bne fr_g		; sticks are the ways left)
fr_gv
	.endif
	bit dtop		; (V 1: GTIA answers; dtop's first byte, $70)
fr_g
	.ifdef RIDTURN
; A ROM-phase turn's rows 22 and 23 (the three-ways plan's Task 5: its
; reader, romid/rkeys.asm, takes the three ways; ruling T4-2: only the ways
; read now are named; the fragments and their tables are turn.asm's). The
; sticks' chip first, P_PIAF at this frame, its answer in C across S's look
; (the reader asks it again before it reads port A: F5). Bank 1 proved (S
; 0): X the groups read, as the show bank's below (the keyboard 4 unless a
; key was held at the round's start, the console keys 2 where their port
; answers, V, and neither START nor fire was held, a stick 1 where the PIA
; answers and not both were held): fr_ql. Not proved: nothing goes on, and
; row 22 says why: NO RAM with every bank's row NO RAM (S, DDRB and DDRA
; $FF: read only with the PIA's probe passing, F5; the specific-diagnoses
; plan's Task D4), else NO GO (BANK 1); row 23 the next round's and the
; screen off's ways, the keyboard's always (nothing is known held), the
; console keys' by V, the sticks' by the PIA: fr_nl. V is kept for the
; reader (no CMP after C is read but the masks', no BIT).
	P_PIAF fr_tp,fr_tn,fr_tn
fr_tp	clc
	bcc fr_tc
fr_tn	sec
fr_tc	tsx
	beq fr_to
	bcs fr_tb		; (the PIA failed: banks 2 and 3 not read)
	B1MASK
	cmp #$FF
	bne fr_tg
	B2MASK
	cmp #$FF
	bne fr_tg
	B3MASK
	cmp #$FF
	bne fr_tg
	ldx #0			; NO RAM
	beq fr_tv
fr_tg	ldx #2			; NO GO (BANK 1)
	bne fr_tv
fr_tb	ldx #4			; ... with no stick
fr_tv	bvs fr_tx
	inx			; (the console's port not answering: no SELECT, OPTION)
fr_tx	lda fr_nl,x
	sta DLISTL
	lda fr_nh,x
	sta DLISTH
	jmp fr_k
fr_to	ldx #0
	bcs fr_o1
	lda R_STKM
	eor #$FF
	beq fr_o1
	inx			; a stick
fr_o1	bvc fr_o2
	lda R_STUCK
	and #STK_CON
	bne fr_o2
	inx			; the console keys
	inx
fr_o2	lda R_STUCK
	and #STK_KEY
	bne fr_o3
	txa			; the keyboard
	ora #4
	tax
fr_o3	lda fr_ql,x
	sta DLISTL
	lda fr_qh,x
	sta DLISTH
	.else
	RAMOK fr_ko
	.ifndef NOPIA
	B1MASK
	cmp #$FF
	bne fr_kb
	B2MASK
	cmp #$FF
	bne fr_kb
	B3MASK
	cmp #$FF
	bne fr_kb
	bvc fr_kn		; (the console's port not answering: row 23 without
	SETDL fq_nr		; SELECT and OPTION)
	jmp fr_k
fr_kn	SETDL fq_nrg
	jmp fr_k
	.endif
fr_kb
	bvc fr_kc
	SETDL fq_b1
	jmp fr_k
fr_kc	SETDL fq_b1g
	jmp fr_k
; Rows 22 and 23 name the ways that are read now, and only those (ruling
; R-3W, the three-ways plan's Task 4; ruling T4-2: the rows are diagnostic
; information, C18's per-group rows with the stick a third way; show.asm's
; tick reads them): the keyboard (SPACE, T, F) unless a key was held at the
; round's start (R_STUCK); the console keys (START, SELECT, OPTION) where
; their port answers and neither START nor fire was held (V); a stick
; (right, down, up) unless both were held (R_STKM $FF; never in the bad-PIA
; round, NOPIA: it reads none). X counts them, a bit each, and fr_ql/fr_qh
; give the set's fragment (show.asm's fq_*, text.txt's K3 lines: all three
; SPACE/START/right=GO ON over T/SELECT/down=TONES  F/OPTION/up=FLASH; one
; group gone, its names gone, e.g. GTIA's port failing: SPACE/right=GO ON
; T/down=TONES  F/up=FLASH); none left, NO KEYS: IT GOES ON BY ITSELF (F1,
; the flow-first plan's Task 15: the next round's door, spkbank2.asm's
; s2_dr, by the same three). With bank 1 not proved (above) the keyboard
; and the sticks are always read (nothing is known held): NO RAM or NO GO
; (BANK 1) over the code again's and the screen off's ways, the console's
; by V. (A ROM-phase turn's, RIDTURN: above.)
fr_ko
	ldx #0			; X: the groups read (CPX, INX: V kept for tick)
	lda R_STUCK
	and #STK_KEY
	bne fr_q1
	.ifdef NOPIA
	ldx #2			; the keyboard (fr_ql's order: show.asm)
	.else
	ldx #4
	.endif
fr_q1	bvc fr_q2
	inx			; the console keys
	.ifndef NOPIA
	inx
fr_q2	lda R_STKM
	cmp #$FF
	beq fr_q3
	inx			; a stick
fr_q3
	.else
fr_q2
	.endif
	lda fr_ql,x
	sta DLISTL
	lda fr_qh,x
	sta DLISTH
	.endif
	.else			; (the standalone: its keys line)
	SETDL DT_KEYS
	.endif
fr_k
	.ifdef STANDALONE
	PLAIN 22,DT_BLANK
	.else
	WAITROW 22		; row 22: no row set after it: its fragment has row
	lda #0			; 23's line too (mkdtext.py's two-row fragments:
	sta COLPF2		; ANTIC reads on in it)
	sta GRAFP0
	sta WSYNC
	.endif
	PLAIN 23,djvb		; then the jump back to the top
	jmp rdisp

dtop	dta $70,$70,$70,$42,a(scr)	; blank lines and the title
djvb	dta $41,a(dtop)
