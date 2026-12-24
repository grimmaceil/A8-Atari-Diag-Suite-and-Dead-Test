; The frame kernel's row macros, shared by the dead test's display banks (frame.asm
; is the kernel itself). A bank includes this file before any code that uses
; them, and frame.asm where the kernel goes.

; Every wait is counted: a VCOUNT that never reads what a wait looks for
; (an ANTIC partly dead) never stops the frame, so the round goes on. The
; frame is drawn wrong then, and ANTIC's own line says why. (The
; standalone keeps its waits uncounted: its 8K has no room for the count,
; five bytes a row.)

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
	.ifdef STANDALONE
	lda #15+4*:1
	cmp VCOUNT
	bne *-3
	.else
	ldx #0
	lda #15+4*:1
wl_t	cmp VCOUNT
	beq wl_x
	dex
	bne wl_t
wl_x
	.endif
	sta WSYNC
.endm

; WAITVC v: to VCOUNT v, from anywhere in the frame: read at once, then
; every second line (each value once, as romid/chips.asm's VTRY reads it),
; 256 tries (510 lines: a PAL frame is 312), then on. Uses A and X.
.macro WAITVC
	.ifdef STANDALONE
	lda #:1
	cmp VCOUNT
	bne *-3
	.else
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
	.endif
.endm

; SETDL frag: ANTIC's next row from this fragment.
.macro SETDL
	lda #<:1
	sta DLISTL
	lda #>:1
	sta DLISTH
.endm

; PLAIN r, next: row r black, no box; row r+1 from fragment next.
.macro PLAIN
	WAITROW :1
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	SETDL :2
.endm

; FLAG r, ctl, next0, next1: row r black; row r+1 by bit 0 of ctl
; (PACTL: zero page, PBCTL: stack).
.macro FLAG
	WAITROW :1
	lda #0
	sta COLPF2
	sta GRAFP0
	sta WSYNC
	lda :2
	and #1
	bne @+
	SETDL :3
	jmp @+1
@	SETDL :4
@
.endm

; FLAGROW r, ctl, next...: row r green or red by bit 0 of ctl.
.macro FLAGCOL
	ldx #C_GREEN
	lda :1
	and #1
	beq @+
	ldx #C_RED
@
.endm

; MASKCOL: X = the row's colour from the mask in A: 0 green, $FF :1 (red
; for bank 1, C_NONE above it), else red.
.macro MASKCOL
	ldx #C_GREEN
	cmp #0
	beq @+1
	ldx #:1
	cmp #$FF
	beq @+1
@	ldx #C_RED
@
.endm

; PICK3: row's fragment from the mask in A: OK, BAD, NONE.
.macro PICK3
	cmp #0
	bne @+
	SETDL :1
	jmp @+2
@	cmp #$FF
	bne @+
	SETDL :3
	jmp @+1
@	SETDL :2
@
.endm

; The store: the RAM test's results (stageb.asm; the flow-first plan's
; call C1, Task 4): bank 1's bad bits in S, with zero page and the stack
; inside them; bank 2's in DDRB; bank 3's in DDRA ($FF: no RAM there);
; PACTL bit 0 zero page bad, PBCTL bit 0 the stack bad. So the gate that
; lets the RAM go on (RAMOK) reads no PIA. The standalone keeps its own
; order (bank 1 in DDRA, bank 3 in S: its md5). Every reader takes a
; bank's mask by these, not by the register's name:
; With the PIA bad (the bad-PIA round's banks, NOPIABK and SPKNPBK: NOPIA,
; the flow-first plan's Task 8, call C3; ruling F5: which code runs is the
; PIA's state) nothing of the PIA is read: bank 1's mask is S (the
; store-free RAM test's, sbns: 0 proved, else $FF), banks 2 and 3 were not
; tested and read as no RAM ($FF, a constant: no reader takes either for a
; good page or a fault), and ISFAULT, OVERVOLT and LIVE have their NOPIA
; forms below.
; B1MASK: bank 1's mask in A (and Z, N). Uses X (S through it).
.macro B1MASK
	.ifdef STANDALONE
	lda DDRA
	.else
	tsx
	txa
	.endif
.endm

; B2MASK: bank 2's mask in A (and Z, N). (NOPIA: $FF, not tested.)
.macro B2MASK
	.ifdef NOPIA
	lda #$FF
	.else
	lda DDRB
	.endif
.endm

; B3MASK: bank 3's mask in A (and Z, N). The standalone's uses X. (NOPIA:
; $FF, not tested.)
.macro B3MASK
	.ifdef STANDALONE
	tsx
	txa
	.elseif .def NOPIA
	lda #$FF
	.else
	lda DDRA
	.endif
.endm

; CB_NP: A when NOPIABK's spk_c enters the console bank with a phrase
; (conbank.asm's cb_go: its lines, and back to NOPIABK, with no probe: the
; round is a bad-PIA round from the console bank's routing on); the show
; bank's spk_c enters with A 0 (the flow-first plan's Task 8). XBANK keeps
; A.
CB_NP	= $4E

; SPK_PICK: A when the speaker's bank enters the show bank's phase 0 for a
; fault's phrase (spkbank.asm's sk_pa: its first pause, POKEY's voice
; working and its timer not; the flow-first plan's Task 11): main.asm's
; phase goes to spkf, not show. The node space is full (build.py's
; speech_asm: nodes 2-251 the phrases', 252-255 SN_KNP, SN_OVNP, SN_GO,
; SN_OV), so it is A with Y 0 (no node), as CB_NP is A for the console
; bank. The show bank's phase 0 has two ways in, this and the console
; bank's cb_out, which loads A 0 (conbank.asm). Not NOPIABK's (its phase 0
; has many ways in): the bad-PIA round's speaker has no words.
SPK_PICK = $5C
; SPK_OV: the same way in, an over-voltage round (OVERVOLT: two parts or
; more): "check the power supply" first (show.asm's sh_ovy), then the
; fault's phrase (sw_ov: P_TIMER or P_TIMER2 fails, so spkf); Mike's D1 (the flow-
; first plan's Task 11, fix round 1, ruling T11-1).
SPK_OV	= $6B
; SPK_SHOW, SPK_TUNE: the show bank's round-start probes (P_POKEY0, P_TIMER,
; P_TIMER2: does POKEY's tune have its timers?) run in the speaker's second
; bank (spkbank2.asm, SPKBK2: the flow-first plan's Task 13, ruling T11-5:
; a bank move, out of the show bank to give it room; the screen is off
; there, as the console bank leaves it): the show bank's show enters it
; with A SPK_SHOW, Y 0; all passing, it comes back to the show bank's phase
; 0 with A SPK_TUNE (its sh_tune: the tune); failing, the speaker's round
; (SPKBK). (NOPIABK asks its own, as before.)
SPK_SHOW = $7A
SPK_TUNE = $3D
; SPK_P1, SPK_NV, SPK_NVO: the speaker's bank's first pause (spkbank.asm's
; sk_pa) asks POKEY's voice in SPKBK2 (A SPK_P1, Y the state; the
; flow-first plan's Task 13, ruling T11-2: a bank move, out of SPKBK); with
; no voice SPKBK2 comes back to SPKBK's phase with Y as it came (never 0 at
; a pause): A SPK_NV, the pause plays (sk_nv); A SPK_NVO, an over-voltage
; round, the screen chosen again (sq_p3).
SPK_P1	= $2E
SPK_NV	= $27
SPK_NVO	= $19
; SPK_HELD: stage A's RAM code with bank 1 proved is over (stagea.asm's
; sa_ret, its bank-1 build, Y 0: its own SPK_HELD, the same value): the
; speaker's second bank takes the inputs held at the round's start into
; R_STUCK (spkbank2.asm's s2_hd: the flow-first plan's Task 14), then SHOW0.
SPK_HELD = $48
; SPK_DOOR: the next round's door (main.asm's phase in the first dead bank,
; Y 0, with the last round's bank 1 proved: its own SPK_DOOR, the same
; value): the speaker's second bank says whether the run goes on by itself
; (spkbank2.asm's s2_dr: the flow-first plan's Task 15, F1 and F6).
SPK_DOOR = $35
; The speaker's pass (Mike, 2026-12-18: each phrase on POKEY, then again on
; the console speaker, never both at once; speak.asm's two entries a part):
; SPK_SWGO, a phrase's POKEY pass is over (the show bank's or NOPIABK's
; spk_n at its end node, Y that node, or the over-voltage line's SN_OV,
; SN_OVNP): SPKBK2 starts the speaker's pass from the phrase's first node
; (spkbank2.asm's sw_go). SPK_SW, a word on the speaker is over (the word
; bank's sp_bs, Y the next node): SPKBK2 walks on (sw_w). At the end, SPKBK2
; comes back with Y 0 to the show bank's phase 0 with A SPK_E (spdone) or
; SPK_OVE (the over-voltage line's: sh_ovn, the tune), to NOPIABK with Y 1
; (its spdone: no PIA, no other flag) or SN_OV (its sh_ovn), or to a turn's
; display bank with Y $80 + r and A SPK_SWE (the hold: turn.asm's rid_in;
; under $80, so no other way in there has it: those have A = Y, $80 on).
SPK_SWGO = $56
SPK_SW	= $63			; (speak.asm's own copy: the word banks don't
				; include this file)
SPK_E	= $71
SPK_OVE	= $2A
SPK_SWE	= $14

; SPK3: the results page's rows 22 and 23 (the three-ways plan's Task 4): the
; speaker's banks' own lines, after their font at one address in SPKBK and
; SPKNPBK (main.asm: five lines of 40, each bank's own ways), which the
; page's display list points ANTIC at (conbank.asm's PGDL and KEYPICK: the
; page is shown only while one of the two is in, spkbank.asm's sq_scr). In
; ROM, so the console bank carries no keys line (a data move: it is at its
; 2K floor), and the bad-PIA round's page names no stick. One page: the
; list's two addresses share the high byte.
SPK3	= $BE20
SPK3_TF	= SPK3			; T/SELECT/down=TONES  F/OPTION/up=FLASH
SPK3_SO	= SPK3+40		; ... without T and F (the keyboard not read)
SPK3_OUT = SPK3+80		; POKEY OUT: NO KEYS, IT LOOPS BY ITSELF
SPK3_B1	= SPK3+120		; NO GO (BANK 1)
SPK3_GO	= SPK3+160		; SPACE/START/right=GO ON (SPKNPBK: SPACE/START), the
				; last: blank after it to $BEFF, so a row can start
				; inside it:
SPK3_ST	= SPK3_GO+6		; ... from its START (the keyboard not read),
SPK3_NO	= SPK3_GO+19		; and a blank row

; R_STUCK: the inputs held at the round's start (the flow-first plan's Task
; 14, F4, call C8: a held input is a finding, never a block): a bit each
; (STK_*), in bank 1's page (ramcode.asm's work map, B+$42D), written each
; round by SPKBK2's s2_hd after stage A, with bank 1 proved, and read only
; behind RAMOK (S 0): there the readers drop the held ones' groups (show.asm's
; tick, spkbank.asm's spk_k, lineshow.asm's WAYS3, frame.asm's rows 21-22):
; START, SELECT or OPTION held takes the console keys' group out (as GTIA's
; port failing: a key or a stick goes on), a key the keyboard, a stick its
; own port (R_STKM); and LIVE leaves row 13, which says HELD: and their
; names. Fire is named there and no more (ruling FR-2, 2026-12-21: it acts
; on no prompt since the three-ways plan's Task 4, so one held drops no
; console key; the suite's test 4 finds it).
R_STUCK	= $0400+$42D
STK_START = 1			; START (CONSOL bit 0)
STK_FIRE = 2			; fire on either stick (TRIG0, TRIG1): named only
STK_KEY	= 4			; a key (SKSTAT bit 2)
STK_STICK = 8			; stick 1 (port A's bits 0-3: its R_STKM $0F)
STK_STICK2 = $10		; stick 2 (port A's bits 4-7; the three-ways plan's
				; Task 2b: each port by itself)
STK_SELECT = $20		; SELECT and OPTION (CONSOL bits 1, 2; ruling FR-1:
STK_OPTION = $40		; one stuck took the code again or the screen off
				; from every way, its line down at every look, and
				; nothing said so)
STK_CON	= STK_START|STK_SELECT|STK_OPTION	; (the console keys' group)
; R_STKM: the sticks' lines not read (the three-ways plan's Task 4), ORed
; into port A's byte by every reader (INLINES below; the speaker's looks'
; R_LS): $44 always (left, bits 2 and 6: no function of the dead test's, and
; the paddles' triggers' line), with $0F a held stick 1 (STK_STICK), $F0 a
; held stick 2 (STK_STICK2): each port by itself, so a worn or held stick 1
; leaves stick 2 its right, down and up. Beside R_PLAYS in bank 1's page
; (ramcode.asm's work map, B+$430), written each round with R_STUCK by
; SPKBK2's s2_hd, read only behind RAMOK.
R_STKM	= $0400+$430
; R_LC, R_LS, R_LK: the masks of the speaker's beeps' own looks
; (spkbank.asm's SPKTONE and spk_sil: CONSOL, port A and SKSTAT, each ORed
; with its mask, must read $FF, else the beep is cut short for spk_k's
; look): a trusted group's mask lets its lines through ($F8 START, SELECT
; and OPTION; R_STKM; $FB a key), $FF hides them (its chip didn't answer at
; spk_k's last look, or one is held, or a line was down there). Bank 1's
; page (B+$431-$433), written by spk_k with bank 1 proved, read by the looks
; only with Y bit 7 set, which only RAMOK sets.
R_LC	= $0400+$431
R_LS	= $0400+$432
R_LK	= $0400+$433
; R_TPG: a turn's phrase in flight (ruling T12-6, task AT1; Mike: "It should
; always talk"): 0 none; 1-4 a ROM-phase turn's phrase is playing, its node
; page (romid/rspeak.asm's "The pages") this less one. Bank 1's page
; (ramcode.asm's work map, B+$434), so with bank 1 proved (S 0) the phrase's
; state is in RAM this round's test proved and never in the PIA (ruling F5:
; nothing kept in a PIA that may be the fault), and a turn talks with the PIA
; out or POKEY out as with both good. One byte is the flag and the page: set
; by the turn's display bank as its phrase starts (turn.asm's rd_vf), read by
; the three walkers every word comes back to (the show bank's spk_n, the
; speech bank's rv_pg, SPKBK2's sw_w), each behind a TSX and BNE, cleared at
; the hold (rid_hd), by a key that stops a word (rv_k) and each round by
; SPKBK2's s2_hd (the RAM test leaves its last pattern there). With bank 1
; not proved it is never touched: the page in PACTL and PBCTL bit 4 and the
; ROM phase's flag in PACTL bit 1, as before.
R_TPG	= $0400+$434
; INSTAT: the input status the suite starts from (the three-ways plan's Task
; 2b; Mike: "the dead test needs to hand off to the diag suite the input
; status and the diag able to ignore bad inputs"): in bank 1's page too
; (hw.asm's INSTATO: $08CE, past the work map's bytes and below stage A's
; RAM code, which ramcode.asm's WORKSPAN lines keep clear; the suite's BSS
; byte, vars.asm), written each round with R_STUCK by SPKBK2's s2_hd, bank 1
; proved (F5), and not again: a hand-over is always later in that round
; (every bank that goes on is entered after s2_hd), and a chip lost since is
; the suite's boot's own probes' to find (chipchk.asm's inboot ANDs them in).
; Bit 0 the keyboard trusted (POKEY there, its timer 2 running, P_POKEYQ:
; C5), 1 the console keys and fire (P_GTIA), 2 stick 1, 3 stick 2 (P_PIAF,
; not a bad-PIA round); a group held at the sample has its held bit, 4-7,
; and not its trust.
INSTAT	= $0800+INSTATO
; R_PLAYS: the round's plays of its code with GTIA's console port not
; answering (the flow-first plan's Task 15, ruling F6: no picture, so after
; three the run goes on by itself): in bank 1's page beside R_STUCK
; (ramcode.asm's work map, B+$42E), set 0 each round by SPKBK2's s2_hd after
; stage A, raised and read only by its s2_dr, the next round's door, behind
; the door's RAMOK (S 0: the count lives in RAM this round's test proved).
R_PLAYS	= $0400+$42E

; The results page (the flow-first plan's Task 11, call C16; review I4): with
; POKEY's probes failed at a round's start (POKEY out, or its timer 4 dead)
; and a RAM page passed, the console bank (conbank.asm's PGB) builds a
; screen in that page, B (the first good bank's: $0400, $4000 or $8000;
; the bad-PIA round's only $0400), beside stage A's rows 9-15 (B+$000-$117)
; and before its work (R_FRAG, B+$3C0: ramcode.asm's WORKSPAN keeps the
; room); the speaker's bank (spkbank.asm's sq_scr) shows it where the marker
; is there. B+$118-$27F stays free for more detail rows (the specific-
; diagnoses plan's D3, D4). Offsets from B:
PG_TI	= $280			; the title row
PG_RM	= $2A8			; the RAM's line
PG_VD	= $2D0			; the verdict
PG_SP	= $2F8			; the speaker's line (SPKLINE)
PG_KY	= $320			; the keys (row 22)
PG_DL	= $380			; the page's display list (inside the page's 1K, as
				; ANTIC's list counter needs)
PG_MK	= $3BF			; the marker, written last
PG_MARK	= $A5			; (stage B's last pass leaves $47, $03 or $C3 there)

; ISFAULT target: to target (a jmp away) on any fault: bank 1 not all
; good, bank 2 or 3 neither good nor empty, or (stage A's R_ROMBAD) an OS
; chip unknown or not there. Uses A and X. (NOPIA: always: the PIA bad is
; a fault.)
.macro ISFAULT
	.ifdef NOPIA
	jmp :1
	.else
	B1MASK
	bne @+2
	B2MASK
	beq @+
	cmp #$FF
	bne @+2
@	B3MASK
	beq @+
	cmp #$FF
	bne @+1
@
	.ifdef STANDALONE
	jmp @+1
	.else
	lda $0400+$413		; the RAM passed, so stage A ran from $0400: an
	beq @+1			; OS chip unknown or not there (R_ROMBAD)
	.endif
@	jmp :1
@
	.endif
.endm

; OVERVOLT many[, 1]: to many (a jmp away) on over-voltage: two or more
; unrelated parts bad in this round (the specific-diagnoses plan's Task D1;
; Mike: "overvolt should be first and most important on screen and
; talking"; the rule's table is in docs/DEVELOPMENT.md, "Over-voltage
; first"). The cartridge can't measure the supply: several parts failing at
; once is its sign (the fault core's overvolt.flt: the PIA and GTIA out,
; RAM's D3 stuck, the $E000 chip unsteady). Nothing is kept: every place
; that draws, sends or speaks the verdict asks again (ruling F5: no state
; in a bad chip, none in unproved RAM), each frame in the kernel's row 19.
; The parts: the RAM, the OS ROM, GTIA, POKEY, the PIA; ANTIC counts with
; the RAM as one (it refreshes the RAM: with it dead the RAM may read bad).
; - Bank 1 passed (S 0, read from the CPU: stage A ran from $0400, and its
;   results are in RAM that passed): R_ROMBAD's chip bits (1 ANTIC, 2 GTIA,
;   3 POKEY, 4 the PIA: this round's probes); the RAM bad when bank 2 or 3
;   is neither good nor empty, read only with the PIA good (with it bad
;   they were not tested and DDRB and DDRA read anything: a PIA fault that
;   shows as bad RAM rows is one fault); the OS ROM only when a chip read
;   unsteady (R_UNST: an unknown, missing or swapped chip is a question of
;   the set, not of the supply). Two bits or more: many.
; - Bank 1 bad (S not 0): the RAM is one part already, so any chip bad is
;   two: the PIA by its failsafe probe (P_PIAF: a select fault or any
;   other wrong read), GTIA not there (P_GTIA0). POKEY's probes passed
;   where this runs (the show bank, the console bank's lines, a turn's
;   kernel show: with them failed the round is the speaker's bank's, which
;   gives the second argument: straight to many). The OS ROM is not
;   judged here (its turns do that, later).
; A turn's display bank (RIDTURN: its row 20, the flow-first plan's Task
; 9, call C9) with bank 1 proved: OVERVOLTNP's rule (OVNPPAGE: stage A's
; ANTIC, GTIA and POKEY bits and R_UNST, with the PIA's), banks 2 and 3
; never read. A turn's kernel show with S 0 follows a bad-PIA round
; (NOPIABK's pause runs the ROM phase with bank 1 proved; a PIA-good round
; with it proved never does, and POKEY out's turns are the plain show),
; and stage A ran from $0400 that round, told (its R_ROMBAD bit 4).
; A PIA-good round's show bank and console bank (their includer defines
; OVLOSTF and a label pialost, before the expansion): a failed P_PIAF here
; goes to pialost, not to many: from there the rest of the round is a
; bad-PIA round, NOPIABK (the flow-first plan's Task 9, fix round 2,
; ruling I-N1: P_PIAF's bad way writes back nothing it read, so DDRB, bank
; 2's mask, holds the probe's own $00 or $04 after it, and the kernel's
; rows, OSROW and the show's flow would read that as bank 2's result). A
; turn's (RIDTURN) keeps many: its readers of the store each ask P_PIAF in
; the same frame (row 22) or for the same phrase (rd_v), and the speaker's
; bank (the second argument) has no probe here.
; Uses A and X; Y untouched (the kernel's state).
; The time: with the RAM passed about 60 cycles; else P_PIAF's 121 (105
; before the flow-first plan's Task P1, its second reads) and P_GTIA0's
; 100, about 230 (the kernel has row 19's last six scan lines for it and
; its verdict, about 65 cycles each beside ANTIC's fetches on a real
; machine).
.macro OVERVOLT
	.ifdef NOPIA		; (the bad-PIA round's banks: OVERVOLTNP)
	OVERVOLTNP :1
	.else
	B1MASK			; (S: tsx, txa, as every reader takes bank 1's)
	bne ov_b
	jmp ov_a
ov_b
	.if :0>1
	jmp :1			; (the speaker's bank: the RAM and POKEY)
	.else
	.ifdef OVLOSTF
	P_PIAF ov_g,pialost,pialost	; (failed: the rest of the round is
	.else				; NOPIABK's: fix round 2, I-N1)
	P_PIAF ov_g,ov_m,ov_m
	.endif
ov_m	jmp :1
ov_g	P_GTIA0 ov_m
	jmp ov_n
	.endif
ov_a
	.ifdef RIDTURN
	OVNPPAGE :1
	.else
	lda $0400+$413		; (R_ROMBAD)
	and #$1E
	tax			; X: the parts bad, a bit each
	and #$10
	bne ov_o		; the PIA bad: banks 2 and 3 not read
	B2MASK
	beq ov_3
	cmp #$FF
	bne ov_r
ov_3	B3MASK
	beq ov_o
	cmp #$FF
	beq ov_o
ov_r	txa			; the RAM bad: ANTIC's bit (one part with it)
	ora #2
	tax
ov_o	lda $0400+$42C		; (R_UNST: $FF none) an OS chip unsteady: bit 0
	bmi ov_c
	inx
ov_c	txa
	beq ov_n
ov_s	lsr			; the lowest set bit out: any left is a second
	bcc ov_s		; part
	beq ov_n
	jmp :1
	.endif
ov_n
	.endif
.endm

; OVERVOLTNP many: OVERVOLT in a round with the PIA bad (the bad-PIA round:
; NOPIABK, SPKNPBK, the console bank's bad-PIA way; the flow-first plan's
; Task 8). The PIA is one part, known by which code runs (ruling F5: no
; second probe, nothing read from it): bank 1 not proved (S not 0: sbns
; found a byte wrong) is a second, so many; with bank 1 proved stage A ran
; from $0400 (sbns's S 0, or the round's RAM test before a PIA that let go
; after it), and its ANTIC, GTIA and POKEY bits (R_ROMBAD bits 1-3, POKEY's
; set by the speaker's FX1 store too) and an OS chip unsteady (R_UNST) count
; with the PIA's: two bits or more, many. Banks 2 and 3 are never read.
; Uses A and X; Y untouched.
.macro OVERVOLTNP
	B1MASK
	beq on_a
	jmp :1
on_a	OVNPPAGE :1
.endm

; OVNPPAGE many: OVERVOLTNP's look with bank 1 proved (stage A's page at
; $0400: its ANTIC, GTIA and POKEY bits, R_UNST, and the PIA): two parts
; or more, to many (a jmp away). Also a turn's (OVERVOLT with RIDTURN: the
; flow-first plan's Task 9). Uses A and X.
.macro OVNPPAGE
	lda $0400+$413		; (R_ROMBAD)
	and #$0E		; ANTIC, GTIA, POKEY
	ora #$10		; and the PIA
	tax
	lda $0400+$42C		; (R_UNST: $FF none) an OS chip unsteady: bit 0
	bmi on_c
	inx
on_c	txa
on_s	lsr			; the lowest set bit out: any left is a second
	bcc on_s		; part
	beq on_n
	jmp :1
on_n
.endm

; RAMOK target: to target (a jmp away) when the RAM passed: bank 1 good,
; zero page and the stack with it (S 0: they are inside bank 1's mask).
; It reads no PIA (call C1): once the RAM test has set S, a PIA that goes
; bad can neither open the gate nor shut it. Uses X. (Not the standalone's:
; it never goes on.)
.macro RAMOK
	tsx
	bne @+
	jmp :1
@
.endm

; (ANYKEY, the 8K standalone's any key, START or fire, read with no chip
; asked, went with the three-ways plan's Task 6: its tick takes KFN and
; FNTABS from here, and its own gates: show.asm.)

; The inputs' groups (the flow-first plan's Task 13; call C5): each read
; only after its chip's probe passed at that frame or that beep (probe.asm):
;   the keyboard   SKSTAT bit 2 and KBCODE: P_POKEYQ, and P_TIMER2 or a
;                  kernel show's heartbeat (KBEAT): POKEY's;
;   the console    START, SELECT and OPTION (CONSOL bits 0-2): P_GTIA;
;   the sticks     port A, either port: P_PIAF; never in the bad-PIA round's
;                  banks (NOPIA).
; A group held at the round's start is dropped as untrusted (R_STUCK, R_STKM:
; the flow-first plan's Task 14; each stick by itself).
; The three ways (ruling R-3W, Mike, 2026-12-19: "only map one key, one
; console key and one joy for each function"; the three-ways plan's Task 4):
; each function a prompt offers has one input of each group, and no other
; input acts (not any key, not fire, not left):
;   go on                       SPACE   START    right
;   the code again (bank 1 not
;   proved: the next round)     T       SELECT   down
;   the screen off while held   F       OPTION   up
; KFN and INLINES below make one byte of them, the functions' lines, in
; port A's own form (0: down; both sticks' bits): bits 3 and 7 go on, 1 and 5
; the code again, 0 and 4 the screen off; the readers (show.asm's tick,
; spkbank.asm's spk_k) take each function from its two bits, whichever way
; pulled them down. (A ROM-phase turn's readers, Task 5's, take a group at a
; time in the same form: lineshow.asm's WAYS3 and FNACT, with KFN and FNTABS
; from here: romid/rkeys.asm, romid/plain.asm.) Go on: with Y bit 7 (the
; go-on lines seen up since, the RAM passed: RAMOK), main.asm's handover.
; The code again and the screen off act on a fresh press only: Y bit 6, set
; when none of their lines is down. (The standalone, show.asm's tick: the
; code again and the screen off alone, the same lines; it never goes on.)

; FNTABS: KFN's and INLINES's tables, once in a bank that reads the three
; ways, as fnk FNTABS (a macro's own labels stay inside it): fnk, a key's
; function's lines by KFN's X (none, SPACE, T, F); after it fnc, the console
; keys' by CONSOL's value (bits 0-2: 0 down; bit 3, the speaker's, either
; way: GTIA's high four read 0): START right's lines, SELECT down's, OPTION
; up's.
.macro FNTABS
	dta $FF,$77,$DD,$EE
	dta $44,$CC,$66,$EE,$55,$DD,$77,$FF,$44,$CC,$66,$EE,$55,$DD,$77,$FF
.endm

; KFN: X = the function of the key that is down (fnk's index): 1 SPACE (go
; on), 2 T (the code again), 3 F (the screen off); none down, or any other
; key: X as it came, 0. KBCODE's bits 6 and 7 (SHIFT, CONTROL) are left out,
; as the suite's readers leave them (SHIFT + SPACE is SPACE; alone they are
; no key: SKSTAT bit 2 stays up). Only after P_POKEYQ passed (and P_TIMER2 or
; the heartbeat: C5) at this frame or look, and not with a key held at the
; round's start. Uses A; C and V kept (EOR, no CMP: the callers carry what
; they found there).
.macro KFN
	lda SKSTAT		; a key down (bit 2 at 0)
	and #4
	bne kf_x
	lda KBCODE		; which
	and #$3F
	inx
	eor #$21		; SPACE
	beq kf_x
	inx
	eor #$21^$2D		; T
	beq kf_x
	inx
	eor #$2D^$38		; F
	beq kf_x
	ldx #0			; (another: no function)
kf_x
.endm

; INLINES: A and X = the functions' lines (above), from the three groups.
; In: X KFN's (0: the keyboard not read), C set with bank 1 not proved (the
; caller's TSX, CPX #1: nothing is known held, R_STKM not read), V set where
; the console's port answers (P_GTIA at this frame or look, START and fire
; not held: the callers' rule). The sticks, both ports, after the caller's
; P_PIAF at this frame or look (PACTL bit 2 for the read, then back: $D300 is
; DDRA, the store, the rest of the time); none in the bad-PIA round's banks
; (NOPIA). V kept (the callers' row 22, their looks' masks); C kept.
.macro INLINES
	.ifdef NOPIA
	lda fnk,x		; (no stick: the key's lines alone)
	.else
	lda PACTL
	ora #4
	sta PACTL
	lda PORTA
	bcs il_p
	ora R_STKM		; (bank 1 proved: a held stick's lines up, left's)
il_p	and fnk,x		; the key's
	tax
	lda PACTL
	and #$FB
	sta PACTL
	txa
	.endif
	bvc il_c
	ldx CONSOL		; the console keys'
	and fnc,x
il_c	tax
.endm

; PRESS target: a trusted go-on input is down: with Y bit 7 set (seen up
; since, the RAM passed) on (main.asm's handover); else to target. C kept.
.macro PRESS
	tya
	bpl :1
	jmp handover
.endm

; DIGIT: A (0-15) as a hex digit's screen code ('0' $10, 'A' $21).
.macro DIGIT
	cmp #10
	bcc *+4
	adc #6
	adc #$10
.endm

; HEX2 addr: A as two digits at addr (the second's byte holds A meanwhile).
.macro HEX2
	sta :1+1
	lsr
	lsr
	lsr
	lsr
	DIGIT
	sta :1
	lda :1+1
	and #$0F
	DIGIT
	sta :1+1
.endm

; LIVEB base: the live input row's numbers in the work page at base (stage
; A left the row's text at base+160): KBCODE (the last key), the console
; keys (0 = pressed, bits 0-2), the sticks (PORTA: 0 = pressed). (NOPIA:
; not the sticks, port A unread with the PIA bad: their digits stay stage
; A's "--".)
.macro LIVEB
	lda KBCODE
	HEX2 :1+160+12
	lda CONSOL
	and #7
	ora #$10
	sta :1+160+23
	.ifndef NOPIA
	lda PACTL
	ora #4
	sta PACTL
	ldx PORTA
	lda PACTL
	and #$FB
	sta PACTL
	txa
	HEX2 :1+160+34
	.endif
.endm

; LIVE: LIVEB for the first good bank's page; with none, nothing. (NOPIA:
; bank 1's alone, the one proved.) With bank 1 proved and an input held at
; the round's start (R_STUCK: the flow-first plan's Task 14) row 13 says
; HELD: and their names (spkbank2.asm's s2_hd), and LIVE leaves it.
.macro LIVE
	.ifdef NOPIA
	B1MASK
	bne lv_x
	lda R_STUCK
	bne lv_x
	LIVEB $0400
lv_x
	.else
	B1MASK
	bne lv_2
	lda R_STUCK
	bne lv_s
lv_1	LIVEB $0400		; (a label for its PIA writes' site: deadtest.py's
lv_s	jmp lv_x		; PIA_SITES, W10)
lv_2	B2MASK
	bne lv_3
	LIVEB $4000
	jmp lv_x
lv_3	B3MASK
	bne lv_x
	LIVEB $8000
lv_x
	.endif
.endm
