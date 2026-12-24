; A display bank of the ROM phase (romid/common.asm): one turn's, RIDTURN
; (build.py assembles one per turn, with build/rtext.asm its lines from
; src/deadtest/romtext.txt and their phrases' start, rid_speech_asm).
; Entered at phase ($A003, main.asm) with Y = r, the line to show; a chip
; turn's with Y = 0, and it checks its chip first (romid/chips.asm). The
; screen is the show bank's (the frame kernel, frame.asm, from this bank's
; own copy of the lines) with line r in row 9, for ~1.5 s (POKEY's timers
; 1+2: lineshow.asm's KTIMER); then line r is spoken (rd_v, rd_n; the
; screen is off while the words play), on POKEY, and the speech bank comes
; back here with Y = $80 + r (the phrase's end node: rspeak.asm); then again
; on the console speaker (ri_h: Task PO, never both at once), SPKBK2
; coming back with Y = $80 + r and A SPK_SWE: the hold, line r on the
; screen again for ~3 s (rid_hd), and then the next turn (the speech bank's
; node RIDTD).
; The two ways to show the line (the flow-first plan's Task 10;
; lineshow.asm): before each show (rid_sh) the clock probe, probe.asm's
; P_FRAME (ANTIC counts lines and frames) and P_TIMER (POKEY's timer
; runs). Both pass: the kernel show here, its clock looked at once a frame
; (rdisp's KBEAT: the heartbeat, then the time). Either fails, or the
; heartbeat misses: the plain show, in this turn's plain bank (RIDPB:
; romid/plain.asm; rs_pl), which comes back here when its counted time is
; up: with Y = $40 + r after the line's ~1.5 s (ri_v: the voice probe and
; the words, or straight to the hold), with $C0 + r after its hold (rd_x:
; the next turn). So r is under 64 (build.py's rid_lines stops the build
; past it).
; With POKEY out (the POKEY-out plan's Task P2) every show is the plain
; one (P_TIMER fails), whose bank reads its ways only with bank 1 proved
; (romid/plain.asm's pl_o: F14-2, ruling T4-8), and here none is read but
; the word player's own key (rd_v): rdisp's keys are the kernel show's.
; Since the flow-first plan's Task 12 its line is spoken
; all the same, on the console speaker alone (rd_vs: ANTIC's line sync by
; VCOUNT, P_WSYNC).
; A key without SHIFT held when the phrase would start (C7's read, the one
; the word player stops on; START and fire no longer stop a word, Mike's
; F2): no phrase, the line just stays for the hold's ~3 s. The same with
; bank 1 not proved when the page (below) doesn't read back from the PIA: no
; phrase, so a machine with no RAM and no PIA still gets every line.
; In both, the three ways (ruling R-3W; the three-ways plan's Task 5;
; lineshow.asm's WAYS3): F, OPTION or up turns the screen off while held, T,
; SELECT or down starts the round again (RIDEND: the RAM test, then the
; tune), and SPACE, START or a stick's right goes on to the suite with bank
; 1 proved (the flow-first plan's Task 9), never without it; no other input
; acts. Each group is read only after its chip's probe passes, at that frame
; or look (the sticks' P_PIAF: ruling F5). The kernel show's reader is in a
; bank of its own (rdisp; romid/rkeys.asm).
; The screen is the title, line r in row 9, over-voltage's verdict in row
; 20 and the ways' rows 22 and 23: no RAM row (frame.asm's RIDTURN form:
; call C9).
; Y = r while the line waits to be spoken, $80 + r in the hold (bit 7 is
; all that tells them apart: no RAM); the kernel passes Y through, and ROW9
; reads it.
; While its phrase plays, the turn's node page (RIDPG, build/rtext.asm:
; rspeak.asm's "The pages") is, with bank 1 proved, in bank 1's page (R_TPG,
; framemac.asm: ruling T12-6, the turns always talk; the hold clears it);
; with it not proved in PACTL bit 4 and PBCTL bit 4 (RIDPGSET), and the hold
; puts both back (RIDPG0), before anything reads port A.
; The serial console (console.asm): line r goes out of the SIO port as text
; when it is first shown (rid_sh with Y = r), never again for its hold.
DT_NEEDRAM = DT_BLANK		; row 12 blank: the chips have their own turns
T_SHOW	= 23549			; a line before its words: ~1.5 s at 15.7 kHz
T_HOLD	= 47099			; and after them, the hold: ~3 s

	icl 'framemac.asm'
	icl 'probe.asm'		; (macros: P_FRAME, P_TIMER, P_POKEY0, P_LINE; the
				; PIA turn's P_PIAF, the POKEY turn's: chips.asm)
	icl 'lineshow.asm'	; (C_NONE, PMCOL; KSETUP, KTIMER, KBEAT)
	.if [PLN>16] .or [RIDPOFF>=PLN]	; (a plain bank's Y: bits 0-3 the line)
	.error "turn.asm: a plain bank's lines, PLN: 16 at most, and RIDPOFF under it"
	.endif
	icl 'console.asm'
	icl 'kinds.asm'		; (the tune's kinds and V16_*: the PIA's code,
				; romid/pcode.asm; no bytes)

; ROW9 (frame.asm): row 9's line, r, by Y: r, or in the hold $80 + r, with
; the fresh bit (bit 6: rdisp) on either: Y's bits 0-5 alone, in X (the
; kernel's own register: free here).
.macro ROW9
	tya
	and #$3F
	tax
	lda rtfl,x
	sta DLISTL
	lda rtfh,x
	sta DLISTH
	jmp fr_o9
.endm

; The frame kernel first: right after main.asm's cold start, so in every
; display bank at the same place (its display list, dtop, must not cross a
; 1K boundary: main.asm checks).
	icl 'frame.asm'

; The breadcrumbs (the flow-first plan's Task 3; build/signals.asm's
; CRUMB_<PART>): a chip turn paints the border with its chip's crumb as its
; check starts (a ROM turn's first bank, a read bank, paints the OS's:
; logic.asm's RGCHK; the machine test too: common.asm's RIDGO); its phrase
; paints POKEY's as it starts (rd_n: the words are POKEY's); and when the
; line shows (rid_sh: first, and in the hold) the border is the status
; again, red (the ROM phase runs only with no RAM: a fault's round), so a
; machine that stops in a check or a word shows which.
	.if RIDTURN=T_ANT
TCRUMB	= CRUMB_ANTIC
	.elseif RIDTURN=T_GTI
TCRUMB	= CRUMB_GTIA
	.elseif RIDTURN=T_POK
TCRUMB	= CRUMB_POKEY
	.elseif RIDTURN=T_PIA
TCRUMB	= CRUMB_PIA
	.elseif RIDTURN>=T_ANT
	.error "turn.asm: a chip turn with no crumb (TCRUMB)"
	.endif

rid_in	cpy #RK_T		; back from the reader's bank (romid/rkeys.asm): Y
	bne ri_k		; its mark, A this turn's Y: the clock's look, or
	tay			; (RK_PL: POKEY lost at its look) the plain show
	jmp rd_t
ri_k	cpy #RK_PL
	bne ri_0
	tay
	jmp rs_pl
ri_0	cpy #$80		; Y = $80 + r: the phrase is over, the hold
	bcs ri_h
	tya
	and #$40		; $40 + r: the plain show's ~1.5 s are up (this
	beq ri_t		; turn's plain bank's way back): the voice
	tya
	and #$3F
	tay
	jmp rd_v
ri_h	cmp #SPK_SWE		; (A SPK_SWE: over on the speaker too, SPKBK2's
	bne ri_p		; sw_w; on POKEY the speech bank's A is Y, $80 on)
	jmp rid_hd
ri_p	tya
	and #$40		; $C0 + r: the plain show's hold is over: the
	bne ri_x		; next turn
; Over on POKEY (Task PO; Mike, 2026-12-18: each phrase on POKEY, then the
; same words on the console speaker, never both at once): line r's phrase
; again, its first word's speaker entry (+ $80: speak.asm), Y the node after
; it, the page still in R_TPG or the PIA (rd_vf, rd_n); the speaker's words come
; back to SPKBK2 (spkbank2.asm's sw_w), which walks the speech bank's page
; and comes back here at the line's last node with A SPK_SWE: the hold,
; ~3 s as before, after both passes. With POKEY out its pass was skipped
; word by word (speak.asm's WSTART), so this plays alone.
	tya
	and #$3F
	tay
	lda rtsp,y
	tay
	lda #RIDW1I+$80
	ldx #RIDW1
	jmp XBANK
ri_x	jmp rd_x
ri_t
	.if RIDTURN>=T_ANT
	lda #TCRUMB		; (the chip's check starts)
	sta COLBK
	icl 'romid/chips.asm'
	.else
	jmp rid_sh
	.endif

; rid_hd: the hold (Y = $80 + r): the phrase's mark out of bank 1's page
; (R_TPG, bank 1 proved: X 0, no PIA write, T12-6), else its page out of the
; PIA (before rdisp reads port A: PACTL bit 4 clear makes CA2 a read strobe),
; then line r as rid_sh shows it, ~3 s.
rid_hd	tsx
	bne rh_p
	stx R_TPG
	beq rid_sh		; (always: STX keeps Z)
rh_p	RIDPG0

; rid_sh: line r (Y: r, ~1.5 s; $80 + r, the hold, ~3 s) on the screen.
; First, when the line is new (Y = r, not the hold's $80 + r), it goes out
; on the serial console (console.asm's CONSEND: the screen off meanwhile,
; 20 to 50 ms; timers 3 and 4 are the baud rate's until the line is out).
; Then the clock probe (probe.asm): P_FRAME, P_TIMER, P_TIMER2, and
; before them P_POKEY0 (fix round 1 of P2, finding 3: a POKEY that isn't
; there but whose timer bit reads as one that runs must not get the kernel
; show, whose rdisp reads SELECT, OPTION and the sticks: POKEY out reads no
; input). P_TIMER2 since the flow-first plan's Task 11 (its --pokeyt2dead:
; with timer 2 dead the kernel show's time, timers 1+2, never ran out, and
; the turn stayed on its line for good). All pass: the
; kernel show: the display as the show bank sets it (lineshow.asm's
; KSETUP), POKEY's timers 1 and 2 joined at 15 kHz counting the line and
; timer 4 the heartbeat (KTIMER; IRQST polled: rdisp), then the frames.
; Either fails: rs_pl, the plain show.
rid_sh	tya
	bpl rs_c
	jmp rs_nc
rs_c	CONSEND
con_x	CONOFF
rs_nc	lda #C_RED		; the line shows: the border's status again (the
	sta COLBK		; turn's crumb, or its words', out)
	P_POKEY0 rs_pl		; (POKEY there at all: else never rdisp's keys)
	P_FRAME rs_pl
	P_TIMER rs_pl
	P_TIMER2 rs_pl		; (timer 2: KTIMER's line time is timers 1+2; with
				; it dead the line never ended: the flow-first
				; plan's Task 11)
	SETDL dtop		; KSETUP turns ANTIC on mid-frame, the kernel
	KSETUP			; points it at its rows from its frame's top:
				; till then the title row, not the last list (the
				; dead test's, $B330: in this bank its lines, all
				; of them, shown for most of a frame: Task 9b)
	tya
	bmi rs_h
	KTIMER T_SHOW
	jmp frame
rs_h	KTIMER T_HOLD
	jmp frame

; rs_pl: the plain show: to line r's plain bank (romid/plain.asm) with Y its
; number there, g, bit 7 as it is (the hold). The plain banks hold PLN lines
; each, the turns' one after another (build.py's plain_banks: since the
; three-ways plan's Task 5 a line has a display list for every set of ways,
; and a turn's lines no longer fit one bank): this turn's first line is line
; RIDPOFF of bank RIDPB, and its lines run on into the banks after it
; (build/rtext.asm), so the bank is counted up from there, PLN lines a bank
; (a loop of four turns at most: SBC with the carry set takes PLN exactly,
; and ADC with it clear gives the last back). It shows the line for its
; counted time and comes back to rid_in with Y = $40 + r, or $C0 + r after
; the hold. The kernel's fresh bit (rdisp: Y bit 6) goes out first: the
; plain show takes its ways as read, and the way back's bit 6 is the plain
; bank's own ($40 + r).
rs_pl	tya
	and #$3F
	clc
	adc #RIDPOFF
	ldx #RIDPB-1
	sec
rs_pb	inx
	sbc #PLN
	bcs rs_pb
	adc #PLN
	cpy #$80
	bcc rs_pg
	ora #$80
rs_pg	tay
	jmp XBANK

; rdisp: after each frame (frame.asm): the keys, in the reader's bank
; (romid/rkeys.asm, RIDKB: one bank for the eleven turns, a bank move: the
; three-ways plan's Task 5; the XL/XE display banks are at their floor),
; then the clock (rd_t; lineshow.asm's KBEAT): the heartbeat missed, rs_pl
; (the plain show, the line's time from its start); the time not up,
; another frame.
; The reader takes the three ways (ruling R-3W; lineshow.asm's WAYS3): SPACE,
; START or a stick's right on to the suite with bank 1 proved (S 0, which no
; PIA can change), never without it; T, SELECT or down the next round
; (RIDEND); F, OPTION or up the screen off while held; no other input (not
; any key, not fire, not left). Each group is read only after its chip
; answers at this frame: P_POKEYQ and the heartbeat (C5's keyboard; failing:
; the plain show, it comes back with Y RK_PL), P_PIAF (the sticks; ruling
; F5), and GTIA's console port by the kernel's look in row 21 of this frame
; (frame.asm's P_GTIA: its answer in V, kept to there: the wait, the load
; and XBANK change no V); with bank 1 proved a group held at the round's
; start is not read (R_STUCK, R_STKM: stage A's page; spkbank2.asm's s2_hd).
; Every press acts only when fresh: Y bit 6, the turn's fresh bit, set there
; on a frame with none of them down. It is clear at every way into the
; kernel show (rid_sh) and goes out at every way from it (rs_pl, the time
; up), so an input held from before a turn's line, or across its words, acts
; only once let go and pressed again. ROW9 masks it. (The plain show takes
; its ways as read: lineshow.asm's WAYS3, no Y bit free there.)
; Row 23's last scan line first (WAITROW 24: its two tries of VCOUNT are
; counted): the row's text and the font are this bank's, so ANTIC has drawn
; them before the reader's bank is in; its jump back to the top is the same
; bytes at the same place there (dtop), and the reader is back within ten
; scan lines, long before the top. A = this turn's number: which copy of
; the reader runs is the bank it comes back to (rid_in: Y RK_T, A this Y).
rdisp	WAITROW 24
	lda #RIDTURN
	ldx #RIDKB
	jmp XBANK
; Rows 22 and 23's fragments (frame.asm's fr_g, a turn's; text.txt's K3
; lines; ruling T4-2: only the ways read now are named), as the show bank's
; (show.asm): two rows each, or a row and a blank one, since the kernel sets
; no row after row 22 and ANTIC reads on; some start inside a line. 8 bytes
; apart from a multiple of 8, so none crosses 1K. fr_ql, fr_qh: with bank 1
; proved, by the groups read (bit 2 the keyboard, the console keys 2, a
; stick 1). fr_nl, fr_nh: with it not proved (nothing goes on): NO RAM, then
; NO GO (BANK 1), then that with the PIA failing (no stick); each again
; without the console keys (GTIA's port failing).
	.align 8
fq_0	dta $42,a(DT_K3_NONE_L),$70,0,0,0,0
fq_s	dta $42,a(DT_K3_S_L),$70,0,0,0,0
fq_c	dta $42,a(DT_K3_C_L),$70,0,0,0,0
fq_cs	dta $42,a(DT_K3_GO_L+6),$42,a(DT_K3_SO_L),0,0	; (START/right=GO ON)
fq_k	dta $42,a(DT_K3_K_L),$70,0,0,0,0
fq_ks	dta $42,a(DT_K3_KS_L),$70,0,0,0,0
fq_kc	dta $42,a(DT_K3_KC_L),$42,a(DT_K3_KCTF_L),0,0
fq_kcs	dta $42,a(DT_K3_GO_L),$42,a(DT_K3_TF_L),0,0
fq_nr	dta $42,a(DT_K3_NORAM_L),$42,a(DT_K3_TF_L),0,0
fq_nrg	dta $42,a(DT_K3_NORAM_L),$42,a(DT_K3_KS_L+15),0,0	; (T/down=TONES  F/up=FLASH)
fq_b1	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_TF_L),0,0
fq_b1g	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_KS_L+15),0,0
fq_b1p	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_KCTF_L),0,0
fq_b1q	dta $42,a(DT_K3_B1_L),$42,a(DT_K3_K_L+13),0,0	; (T=TONES  F=FLASH)
fr_ql	dta <fq_0,<fq_s,<fq_c,<fq_cs,<fq_k,<fq_ks,<fq_kc,<fq_kcs
fr_qh	dta >fq_0,>fq_s,>fq_c,>fq_cs,>fq_k,>fq_ks,>fq_kc,>fq_kcs
fr_nl	dta <fq_nr,<fq_nrg,<fq_b1,<fq_b1g,<fq_b1p,<fq_b1q
fr_nh	dta >fq_nr,>fq_nrg,>fq_b1,>fq_b1g,>fq_b1p,>fq_b1q
rd_t	KBEAT rs_pl,4,2,frame
	lda #0			; the time is up (the timers quiet)
	sta IRQEN
	tya			; (the fresh bit out)
	and #$BF
	tay
	bpl rd_v
	jmp rd_x		; the hold's: the next turn
; rd_v: the line's ~1.5 s are up (Y = r; from the plain show too, ri_v):
; its phrase, if the voice probe passes (probe.asm; call C6): P_POKEY0
; (POKEY is there), P_LINE (WSYNC gives the line clock the samples are
; paced by: timed on POKEY's timers 1+2); or, either failing, P_WSYNC
; (the same line clock by ANTIC's VCOUNT: the flow-first plan's Task 12,
; F7: the words on POKEY, then on the speaker, so with POKEY out on the
; speaker alone, its POKEY words skipped: speak.asm's WSTART, Task PO;
; and a POKEY there with its timers 1 and 2 dead still has its volume-only
; voice, which needs no timer: nothing after a turn's phrase waits on
; them); and no key without SHIFT held (C7's read, asked last; START and
; fire stop no word). Else straight to the hold.
; Where the phrase's state lives while its words play (every word bank
; hands back only Y, the next node, to the show bank's spk_n or, on the
; speaker's pass, SPKBK2's sw_w, which must tell a turn's node from a fault
; phrase's and pick one of four node pages; ruling T12-6, task AT1, Mike on
; the fault core's "PIA DDRs read FF": "cycling the dead tests and
; displaying them but only speaking the bad part not all of them. It should
; always talk"):
; - Bank 1 proved (S 0: rd_vf): one byte of stage A's page, R_TPG
;   (framemac.asm): the page + 1, RAM this round's test proved, and no PIA
;   register is asked or written for the phrase (ruling F5). So every turn
;   talks with the RAM good, any chip out but ANTIC: the PIA bad (out, its
;   direction registers reading $FF, A0 or A1 not reaching it), POKEY out
;   (the speaker alone), both. (Before, a turn with bank 1 proved had no
;   words: the walkers knew a turn's node only by PACTL bit 1 with no RAM
;   anywhere, ruling T12-2, and with the PIA bad nothing could be kept.)
; - Bank 1 not proved (rd_vg): the PIA, as hardware-tested: the page in
;   PACTL and PBCTL bit 4 (rd_n: RIDPGSET, read back), the ROM phase's flag
;   in PACTL bit 1 (RIDGO), which with S not 0 is never the show bank's
;   "START released" (its tick sets Y bit 7 behind RAMOK alone), so the
;   walkers ask bank 1's mask alone (banks 2 and 3 good with bank 1 bad and
;   POKEY out, a double fault whose turns run by F14: spoken too). Only
;   with the PIA's probe passing (P_PIAF): with it failing nothing can be
;   kept (F5: no RAM, no PIA), and the PIA's turn alone is heard, its
;   phrase handed to NOPIABK (rd_vb: NP_PIA, call C10, "pia bad", then the
;   next round: the PIA's turn is the round's last), the screen off first
;   (this display list is not in that bank); every other turn has none.
; The PIA's turn on a fault (its line BAD or BAD: REGISTER SELECT: the
; flow-first plan's Task 9, call C4, the PIA last): first its code
; (romid/pcode.asm's pc_go: counted, on voice 1 and the speaker), then on
; at rd_vn: with bank 1 proved its own line as any turn's (R_TPG), its 3 s
; hold, then the next round (rd_x); with it not proved rd_vb, as above.
rd_v
	.if RIDTURN=T_PIA
	cpy #RT_PIA_OK
	beq rd_v0
	jmp pc_go
rd_v0
	.endif
rd_vn	P_POKEY0 rd_vs		; POKEY's voice (else rd_vs: the speaker's?)
	P_LINE rd_vs
rd_vk	lda SKSTAT		; a key without SHIFT held already (C7: SKSTAT $FB
	cmp #$FB		; on three reads running): no phrase, which it
	bne rd_vf		; would stop at once (and a stopped word starts the
	lda SKSTAT		; turns again: held, they would never go on)
	cmp #$FB
	bne rd_vf
	lda SKSTAT
	cmp #$FB
	bne rd_vf
	jmp rd_h
rd_vf	tsx			; bank 1 proved: the phrase's mark in its page
	bne rd_vg		; (R_TPG: the page + 1; rid_hd takes it out), the
	lda #RIDPG+1		; PIA not asked: T12-6
	sta R_TPG
	jmp rd_ns
rd_vg	P_PIAF rd_n,rd_vb,rd_vb	; not proved: the PIA's bits, its probe first
rd_vb
	.if RIDTURN=T_PIA
	lda #0			; (the screen off: the words would turn it off,
	sta DMACTL		; but NOPIABK has not this display list)
	lda #CRUMB_POKEY	; (the words' crumb, from the phrase's start)
	sta COLBK
	ldy #RIDNPPIA		; the PIA turn's phrase in NOPIABK (its spk_n)
	ldx #NOPIABK
	jmp XBANK
	.else
	jmp rd_h
	.endif
rd_n	RIDPGSET		; the phrase's node page, in the PIA: read back,
	lda PACTL		; and if either bit isn't the page's (no PIA: the
	and #$10		; floating bus; a bit stuck) the speech bank would
	cmp #$10-[RIDPG&1]*$10	; take the nodes for another page's: no phrase
	bne rd_b		; then, as with a key held
	lda PBCTL
	and #$10
	cmp #$10-[RIDPG&2]*8
	bne rd_b
rd_ns	SETDL dtop		; ANTIC on the title row alone (chips.asm's HOME:
				; dtop is at the same place in every display bank)
				; while the words play with the screen off, so the
				; hold's first frame shows nothing stray
	lda #CRUMB_POKEY	; (the words' crumb, from the phrase's start)
	sta COLBK
	lda rtsp,y		; line r's phrase: its first word (bank RIDW1,
	tay			; entry RIDW1I: the region's letter or the chip's
	lda #RIDW1I		; name), Y the node after it (build/rtext.asm);
	ldx #RIDW1		; the speech bank (romid/rspeak.asm) plays the
	jmp XBANK		; rest, then the hold
rd_b	RIDPG0			; (the page out again, if it went in at all)
rd_h	tya			; (no voice, or a key held: rd_vk) straight to the
	ora #$80		; hold, the line still on the screen
	tay
	jmp rid_sh
rd_x	lda #0			; the hold is over: the screen off, as a word leaves
	sta DMACTL		; it (the next turn's first bank may be a read bank:
	ldy #RIDTD		; no display list there), and the turn's end node:
	ldx #RIDSP		; the speech bank goes on to the next turn (and
	jmp XBANK		; points ANTIC at dtop: rspeak.asm's rv_t, Task PO)
; rd_vs: POKEY's voice probe failed (rd_v; the flow-first plan's Task 12):
; ANTIC's line sync stepping VCOUNT (P_WSYNC), the phrase all the same (on
; the speaker alone with POKEY out); no line sync: no words, the hold.
rd_vs	P_WSYNC rd_h
	jmp rd_vk

	.if [RIDTURN=T_ANT] .or [RIDTURN=T_GTI]	; ANTIC's check: A against Y
rid_id					; (romid/chips.asm)
	.rept 256
	dta .r
	.endr
	.endif
	.if RIDTURN=T_PIA	; the PIA's code (rd_v's pc_go: the PIA last)
	icl 'romid/pcode.asm'
	.endif
