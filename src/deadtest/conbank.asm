; The console bank (the 8 Mbit cartridge; build.py's RIDCON, CONBK: the ROM
; phase's last bank, after its speech bank): a round's lines on the serial
; console (console.asm: SIO DATA OUT, 9600 baud). Entered only at $A003, by
; XBANK, and it goes on to the show bank's $A003 (DEADBK+1) with Y as it
; came, or, the PIA's probe failing, to the bad-PIA round's NOPIABK (the
; routing, cb_go below: the flow-first plan's Task 8). With the PIA good:
;
;   Y = 0   on the way to the show bank's phase 0, a round's start (every
;           such jump comes here: main.asm's SHOW0, after each round's RAM
;           test and stage A). First POKEY's probes (probe.asm: the show bank makes
;           them again, and takes the speaker if they fail): with POKEY out
;           nothing is sent. Then:
;           - no good RAM page (the ROM phase's machine): the title, the
;             RAM line, the verdict. Its ROM lines and chip lines follow
;             from their display banks.
;           - a good page and no fault (a pass): the title, the RAM line,
;             stage A's rows 9-15, the verdict.
;           - a good page and a fault: nothing here. Its lines go out with
;             its words (ruling R35), so its results stay on the screen
;             until then.
;   Y > 0   a fault's phrase is about to play (the show bank's spk_c; Y
;           its first node, for spk_n): with a good page the title, the
;           RAM line, stage A's rows 9-15 and the verdict, every round;
;           with none, nothing. The screen is off from here to the
;           phrase's end: one dark spell, the words'.
;
; The good page is the one stage A ran in, the first good bank's: $0400
; (bank 1's mask, S, 0), $4000 (bank 2's, DDRB) or $8000 (bank 3's,
; DDRA: the store, framemac.asm's B1MASK-B3MASK). Only its rows are read, and
; one byte of it written (CONROWS: a row's length), and only on that
; bank's own good result: with no RAM anywhere this bank touches no RAM
; (deadtest.py --static walks it both ways). No stack, no zero page.
; No font and no display list. On the Y = 0 way in, the screen is off
; already where the display list was in the cartridge (main.asm's sb_n),
; and after stage A too: its own little screen, whose display list
; is in RAM, is turned off at the end of its GTIA check (chips.asm), before
; this bank is entered. The lines themselves go out with the screen off
; (CONON).
	icl '../common/hw.asm'
XBANK	= $BFF0			; the tail's bank switch (main.asm, mkcar.py)
DDRA	= $D300			; PIA direction registers: stage B's results
DDRB	= $D301
	icl '../../build/ridbanks.asm'
	icl 'framemac.asm'	; (ISFAULT, B1MASK-B3MASK)
	icl 'probe.asm'
	icl 'console.asm'
OVLOSTF	= 1			; (OVERVOLT in CONRAM2: a failed probe to pialost)

; The results page (the flow-first plan's Task 11, call C16; review I4;
; framemac.asm's PG_*): a round whose POKEY probes failed at its start
; (POKEY out, or its timer 4 dead) plays its code on the console speaker
; (spkbank.asm), whose own screen has room for one line of results. With a
; good RAM page this bank builds a screen in it on its Y = 0 way, and the
; speaker's bank shows it (its sq_scr: where the marker is there): the
; title, the verdict, SPKLINE, the RAM's line, stage A's rows 9-15 (the
; OS chips, the chips' row, the input row, what ANTIC and GTIA measured,
; POKEY's parts by name) and row 22's keys, so every result is on screen
; while the code plays. Its lines are this bank's ASCII (conram.asm's, the
; page's own below: one text for the serial console and the screen) as
; screen codes (the font's characters 0-63 are ASCII $20-$5F); the title
; is screen0.asm's row. Written only in the good page, B+$280-$3BF (the
; plan's "writes below $A000": ramcode.asm's WORKSPAN keeps it free of
; stage A's work), the marker last.

; PGTEXT text, dst: the ASCII at text + X up to its first byte under $20
; (its CR or its 0), 40 at most, to dst on as screen codes; Y the column
; after it. Uses A, X and Y.
.macro PGTEXT
	ldy #0
pt_l	lda :1,x
	cmp #$20
	bcc pt_x
	sbc #$20		; (C set)
	sta :2,y
	inx
	iny
	cpy #40
	bne pt_l
pt_x
.endm

; KEYPICK: Y = rows 22 and 23's lines, their pair in pg_k (the speaker's
; banks' own lines, framemac.asm's SPK3: the three-ways plan's Task 4): with
; bank 1 not proved, NO GO (BANK 1) over the code again's and the screen
; off's ways (nothing goes on without it: the specific-diagnoses plan's D4),
; or with POKEY out (the out rule, probe.asm's P_POKEYOUT: the POKEY-out
; design's D5) POKEY OUT: NO KEYS, IT LOOPS BY ITSELF alone (that round reads
; no input: spkbank.asm's sq_kb); with bank 1 proved and the keyboard
; trusted (call C5: P_POKEYQ, the interrupt bits POKEY's own, and P_TIMER2,
; timer 2 alone runs out) the three ways, SPACE/START/right=GO ON and
; T/SELECT/down=TONES  F/OPTION/up=FLASH; else the two without the keyboard,
; START/right=GO ON and SELECT/down=TONES  OPTION/up=FLASH (the speaker's
; bank reads the keyboard only where C5 trusts it, spk_k; with POKEY out,
; which C5 never trusts, it is never read: Mike's ruling F14-2). The
; bad-PIA round's page gets SPKNPBK's lines at the same places: no stick
; named. Uses A and X.
.macro KEYPICK
	B1MASK
	bne kp_1
	P_POKEYQ kp_s
	P_TIMER2 kp_s
	ldy #0
	jmp kp_x
kp_s	ldy #2
	jmp kp_x
kp_1	P_POKEYOUT kp_o
	ldy #6
	bne kp_x		; (always)
kp_o	ldy #4
kp_x
.endm

; PGB base, np, dl: the results page in the good page at base (dl its
; display list, pgdl1-3); Y KEYPICK's keys line, bit 7 set for MANY
; FAULTS (the caller's OVERVOLT: POKEY bad and the RAM bad or another
; part, the specific-diagnoses plan's Task D1; else DEAD TEST -- FAULT: a
; round whose POKEY probes failed is a fault, FX1). np 1: the bad-PIA
; round's, its RAM line by S (bank 1 proved: C18's BANK 1 PASS, 2-3 NOT
; CHECKED (PIA)); else the serial console's (CONRAM1's pick: WRAM1). First
; the page blank, Y kept in it meanwhile (the marker's byte: every
; register is a copy's index), the marker last. Uses A, X and Y.
.macro PGB
	lda #0			; the page blank (the marker with it)
	ldx #160
pb_c	sta :1+PG_TI-1,x
	sta :1+PG_KY-1,x
	dex
	bne pb_c
	sty :1+PG_MK		; (Y meanwhile)
	ldx #39			; the title row (screen0.asm's, as the screen's)
pb_t	lda scr,x
	sta :1+PG_TI,x
	dex
	bpl pb_t
	ldx #ca_vf-ca		; the verdict
	lda :1+PG_MK
	bpl pb_v
	ldx #ca_vm-ca
pb_v	PGTEXT ca,:1+PG_VD
	ldx #pg_spk-pgt		; SPKLINE
	PGTEXT pgt,:1+PG_SP
	.if :2
	ldx #0			; the RAM's line by S (bank 1 proved)
	PGTEXT cnp,:1+PG_RM
	.else
	WRAM1 :1+PG_RM
	.endif
	ldx #PGDLN-1		; the display list (its addresses this page's)
pb_d	lda :3,x
	sta :1+PG_DL,x
	dex
	bpl pb_d
	.if :2 .or :1<>$0400	; (bank 1's page in a PIA-good round: its rows 22 and
				; 23 are in the page, the ways read now, written by
				; SPKBK2's s2_spk on the way to the speaker's bank:
				; ruling T4-5; pgdl1 points there)
	lda :1+PG_MK		; rows 22 and 23: KEYPICK's pair of the speaker's
	and #$7F		; banks' lines (SPK3: their low bytes into the list)
	tax
	lda pg_k,x
	sta :1+PG_DL+PGKO
	lda pg_k+1,x
	sta :1+PG_DL+PGKO+3
	.if :1=$0400		; (the bad-PIA round's: bank 1's page, pgdl1: SPK3's
	lda #>SPK3		; high byte too)
	sta :1+PG_DL+PGKO+1
	sta :1+PG_DL+PGKO+4
	.endif
	.endif
	lda #PG_MARK		; the marker, last: the page is whole
	sta :1+PG_MK
.endm

; WRAM1 dst: the RAM's line at dst as screen codes, picked as the serial
; console's (console.asm's CONRAM1: bank 1 with no RAM, the zero page,
; the stack, its lowest bad bit; else bank 2's; else bank 3's; else RAM
; PASS), its text conram.asm's: a bank's line ends in a 0 where its bit's
; digit follows, the others in their CR. Uses A, X and Y.
.macro WRAM1
	B1MASK
	beq wr_2
	cmp #$FF
	beq wr_n
	lda PACTL
	and #1
	bne wr_z
	lda PBCTL
	and #1
	bne wr_t
	ldx #ca_b1-ca
	bne wr_s		; (always: no offset is 0 but the title's)
wr_n	ldx #ca_none-ca
	bne wr_s
wr_z	ldx #ca_zp-ca
	bne wr_s
wr_t	ldx #ca_st-ca
	bne wr_s
wr_2	B2MASK
	beq wr_3
	cmp #$FF
	beq wr_3
	ldx #ca_b2-ca
	bne wr_s
wr_3	B3MASK
	beq wr_p
	cmp #$FF
	beq wr_p
	ldx #ca_b3-ca
	bne wr_s
wr_p	ldx #ca_pass-ca
wr_s	PGTEXT ca,:1
	lda ca,x		; a bank's line (its 0 here): its bit's digit
	bne wr_e
	B1MASK			; (bank 1's line: its mask not 0)
	bne wr_d
	B2MASK
	beq wr_b3
	cmp #$FF
	bne wr_d
wr_b3	B3MASK
wr_d	CONBIT			; the digit, at Y's column
	sec
	sbc #$20
	sta :1,y
wr_e
.endm

; PGDL base: the page's display list for the page at base (ANTIC reads it
; from RAM while the speaker's bank is in: so every address is the
; page's): rows 0 the title, 1 the verdict, 2 SPKLINE, 4 the RAM's line,
; 9-15 stage A's (R_LINES, base+$000: seven rows of 40 one after another),
; 22 and 23 the keys: the speaker's banks' own lines, in ROM (framemac.asm's
; SPK3: ANTIC reads them from whichever of SPKBK and SPKNPBK shows the
; page), their low bytes, PGKO and PGKO+3 into the list, PGB's from pg_k.
PGKO	= 36
.macro PGDL
	dta $70,$70,$70
	dta $42,a(:1+PG_TI)
	dta $42,a(:1+PG_VD)
	dta $42,a(:1+PG_SP)
	dta $70
	dta $42,a(:1+PG_RM)
	dta $70,$70,$70,$70
	dta $42,a(:1),$02,$02,$02,$02,$02,$02
	dta $70,$70,$70,$70,$70,$70
	.if :1=$0400		; (bank 1's page: its own rows, PG_KY and the row
	dta $42,a(:1+PG_KY),$42,a(:1+PG_KY+40)	; after it: SPKBK2's s2_spk)
	.else
	dta $42,a(SPK3),$42,a(SPK3)
	.endif
	dta $41,a(:1+PG_DL)
.endm

; GOODPG target: to target (a jmp away) when a bank passed (its mask 0):
; stage A ran, its rows are there. Uses A and X.
.macro GOODPG
	B1MASK
	beq gp_y
	B2MASK
	beq gp_y
	B3MASK
	bne gp_n
gp_y	jmp :1
gp_n
.endm

	opt h-f+
	org $A000
	jmp *			; $A000: never (the tail starts the first dead bank)
	jmp cb_go		; $A003: the only entry (XBANK)
	rts			; $A006: the OS's init

; The routing (the flow-first plan's Task 8, call C12): every way in but
; NOPIABK's phrase asks the PIA's probe (probe.asm's P_PIAF: A and X, Y
; kept). It passes: the ways above, on to the show bank. It fails (ruling
; F5: from here the round is a bad-PIA round, which code runs its state,
; nothing kept in the PIA or read from it):
;   Y = 0   POKEY's probes as above (out: nothing sent); then with bank 1
;           not proved (S not 0: no good page) the title, the RAM line by S
;           alone (CONRAMNP: C18's NOT PROVED (PIA BAD)) and the verdict
;           now; with it proved, nothing here (its lines with its phrase,
;           as a PIA-good round's fault: ruling R35), but with the PIA the
;           only part bad (stage A's R_ROMBAD, bit 4 alone) NOPIABK has no
;           phrase (the PIA's is its turn's: the flow-first plan's Task 9),
;           so its lines now; on to NOPIABK.
;   Y > 0   the show bank's phrase (A 0: the PIA let go since this round's
;           probe): dropped; on to NOPIABK from its round's start (Y 0).
; NOPIABK's phrase (A = CB_NP, its spk_c: framemac.asm) is not probed again:
; with bank 1 proved its lines (the title, C18's BANK 1 PASS, 2-3 NOT
; CHECKED (PIA), stage A's rows from $0400, the verdict), then back to
; NOPIABK with Y as it came.
; Y = SN_GO (build/ridbanks.asm; A 0): a fresh press with bank 1 proved in
; a ROM-phase turn, or one that stopped a turn's word (romid/common.asm's
; GOON: the flow-first plan's Task 9): no lines, on by the probe, to the
; show bank (good) or NOPIABK (bad) with Y as it came, whose spk_n hands
; over (show.asm).
cb_go	cpy #0
	beq cb_y0
	jmp cb_ph
cb_y0	P_POKEY0 cb_pk		; a round's start: POKEY's probes first (the show
	P_TIMER cb_pk		; bank asks them again, and takes the speaker if
	P_TIMER2 cb_pk		; they fail; timer 2: its tune's heartbeat): they
	jmp cb_pr		; pass, as before
cb_ph	cmp #CB_NP
	bne cb_pr
	jmp cb_npf		; NOPIABK's phrase: no probe
cb_pr	P_PIAF cb_pg,cb_bad,cb_bad
cb_bad	cpy #0
	beq cb_n0
	cpy #SN_GO		; a turn's fresh press (GOON): on to NOPIABK, its
	bne cb_dr		; hand-over (Y as it came)
	jmp cb_npx
cb_dr	lda #0			; the show bank's phrase, the PIA bad now: dropped
	sta DMACTL		; (the screen off: its display list is the show
	ldy #0			; bank's), NOPIABK from its round's start
	ldx #NOPIABK
	jmp XBANK
cb_n0	B1MASK			; a bad-PIA round's start (POKEY there: cb_go)
	bne cb_nps		; bank 1 not proved: its lines now
	lda $0400+$413		; bank 1 proved: its lines with its phrase (R35);
	and #$0F		; with the PIA the only part bad (R_ROMBAD's bit 4
	beq cb_nps		; alone) NOPIABK has none (its sf_i: the flow-first
	jmp cb_npx		; plan's Task 9, the PIA's phrase its turn's): now
cb_npf	lda #0			; NOPIABK's phrase: the screen off (the word bank
	sta DMACTL		; would: no display list here either)
	B1MASK
	beq cb_nps		; bank 1 proved: its lines now
	jmp cb_npx		; (not proved: sent at the round's start)
cb_nps	CONRAMNP		; the title, the RAM line by S, the rows, the verdict
cb_npx	ldx #NOPIABK		; on to NOPIABK, Y as it came
	jmp XBANK
cb_pg	cpy #0			; the PIA good: as before
	beq cb_st
	cpy #SN_GO		; a turn's fresh press (GOON): on to the show
	bne cb_w		; bank, its hand-over (no lines)
	jmp cb_out
cb_w	lda #0			; a fault's words: the screen off (the word bank
	sta DMACTL		; would: no display list here either)
	GOODPG cb_send		; with a good page, its lines
	jmp cb_out
cb_st	GOODPG cb_sg		; a round's start (POKEY there: cb_go)
	jmp cb_send		; no RAM: the title, the RAM line, the verdict
cb_sg	ISFAULT cb_out		; a fault with RAM: with its words
cb_send	CONRAM1
	B1MASK			; stage A's rows, from the first good bank's page
	beq cb_r1
	jmp cb_r2
cb_r1	CONROWS $0400
	jmp cb_v
cb_r2	B2MASK
	beq cb_r2y
	jmp cb_r3
cb_r2y	CONROWS $4000
	jmp cb_v
cb_r3	B3MASK
	beq cb_r3y
	jmp cb_v
cb_r3y	CONROWS $8000
cb_v	CONRAM2
cb_out	lda #0			; on to the show bank, Y as it came; A 0, not
	ldx #DEADBK+1		; SPK_PICK (framemac.asm: the show bank's phase 0
	jmp XBANK		; tells the speaker's bank's way in by it)

; cb_pk: a round's start whose POKEY probes failed (POKEY out, or its timer
; 4 dead: the flow-first plan's Task 11): nothing sent here (POKEY is the
; serial port, timer 4 its clock; with only timer 4's interrupt lost the
; lines can still go out with the fault's words, cb_w, as with any phrase).
; With a good page the results page there (PGB),
; for the speaker's bank's screen (spkbank.asm's sq_scr): its keys line and
; its verdict first (Y, KEYPICK and OVERVOLT), then the PIA's probe, as at
; every way in (cb_pr): good, the first good bank's page (the store); bad,
; the bad-PIA round's, bank 1's alone when S proves it (OVERVOLTNP), and
; on to NOPIABK. Y 0 again for the way on (the round's start).
cb_pk	KEYPICK
	P_PIAF cb_kg,cb_kb,cb_kb
cb_kb	B1MASK			; the PIA bad: bank 1 proved, its page
	beq cb_kb1
	jmp cb_kx
cb_kb1
	OVERVOLTNP cb_kbm
	jmp cb_kbp
cb_kbm	tya
	ora #$80
	tay
cb_kbp	PGB $0400,1,pgdl1
cb_kx	ldy #0
	ldx #NOPIABK
	jmp XBANK
cb_kg	GOODPG cb_kp		; the PIA good: with a good page
	jmp cb_k0
cb_kp	OVERVOLT cb_km,1	; (with POKEY bad, bank 1 bad is two parts at once)
	jmp cb_kv
cb_km	tya
	ora #$80
	tay
cb_kv	B1MASK			; the first good bank's page
	beq cb_k1
	jmp cb_k2
cb_k1	PGB $0400,0,pgdl1
	jmp cb_k0
cb_k2	B2MASK
	beq cb_k2y
	jmp cb_k3
cb_k2y	PGB $4000,0,pgdl2
	jmp cb_k0
cb_k3	PGB $8000,0,pgdl3
cb_k0	ldy #0
	jmp cb_out

; pialost: CONRAM2's over-voltage probe failed (framemac.asm's OVERVOLT:
; P_PIAF, bank 1 not proved). The flow-first plan's Task 9, fix round 2,
; ruling I-N1: from here the round is a bad-PIA round. Its bad way left
; DDRB, bank 2's result, at the probe's own $00 or $04 (M-a: nothing read
; is written back), so the show bank, which reads the store with no probe
; (its rows, OSROW, its flow), is not entered again this round: the
; verdict line as the PIA's failure makes it, two parts (bank 1 and the
; PIA: MANY FAULTS), the port off, then NOPIABK from its round's start
; (Y 0), the show bank's phrase dropped if one was about to play, as
; cb_dr. (Its lines with bank 1 not proved are sent at the round's start,
; so NOPIABK sends none: these are this round's.)
pialost	ldx #ca_vm-ca
	CONLOOP ca
	CONOFF
	lda #0
	sta DMACTL
	ldy #0
	ldx #NOPIABK
	jmp XBANK
cb_end				; (deadtest.py --static: the code ends here)

	icl 'conram.asm'

; The results page's own line (PGB; not sent on the serial console, so
; outside conram.asm's page): SPKLINE, as text.txt has it (SPK), ASCII, ended
; by a 0. Rows 22 and 23 are the speaker's banks' own lines (framemac.asm's
; SPK3; the three-ways plan's Task 4: out of this bank, a data move, it is at
; its 2K floor): pg_k, KEYPICK's pairs, each line's low byte (one page: the
; list has the high byte).
pgt
pg_spk	dta c'POKEY BAD: BEEPS ON THE SPEAKER',0
pg_k	dta <SPK3_GO,<SPK3_TF	; 0: the three ways
	dta <SPK3_ST,<SPK3_SO	; 2: the keyboard not read
	dta <SPK3_OUT,<SPK3_NO	; 4: POKEY out, bank 1 not proved: no input read
	dta <SPK3_B1,<SPK3_TF	; 6: bank 1 not proved
	.if [SPK3^[SPK3_NO+39]]&$FF00
	.error "the speaker's lines (SPK3): more than a page"
	.endif
; The page's display list for each good page (PGDL), PGDLN bytes.
pgdl1	PGDL $0400
PGDLN	= *-pgdl1
pgdl2	PGDL $4000
pgdl3	PGDL $8000
	.if PG_DL+PGDLN>PG_MK
	.error "the results page's display list runs into its marker"
	.endif
	.if PGDLN<>PGKO+8
	.error "PGKO: rows 22 and 23's place in the results page's display list"
	.endif
; The title row (screen0.asm's scr: the page copies it; its own display
; list, dl, unused here).
	icl 'screen0.asm'

	.if *>$BF00
	.error "the console bank: past $BEFF (a dead bank's code: mkcar.py's CODEMAX)"
	.endif
