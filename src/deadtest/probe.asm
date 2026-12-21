; The probes (docs/superpowers/specs/2026-11-27-deadtest-more-design.md,
; "The probes"): each asks whether a chip can do what the code about to run
; needs, with registers only and a counted limit, and has two ways out: on
; through the macro's end, or a jump to its fail label. The answer picks
; the code that runs next and is kept nowhere. A probe's pass rule is one a
; varying bus can't meet by chance (a dead chip's bus on a real 800 reads
; anything): a fixed value read many times running, then a change.
; None touches S, DDRA, DDRB, or PACTL/PBCTL bits 0, 1 and 4 (the RAM test's
; results and the ROM phase's flags); P_PIAF writes the register $D301
; reaches (DDRB on a good PIA) and puts it back. The first dead bank (each
; round's P_PIAF), the show bank (its probes, and spk_n's P_PIAF), the
; speaker's bank and its second (SPKBK2: the code's end, the speaker's
; voice, P_WSYNC; the flow-first plan's Task 12), the console bank (its
; routing: the flow-first plan's Task 8), the bad-PIA round's NOPIABK and
; SPKNPBK (the POKEY probes; no P_PIAF: no PIA access at all), stage A's
; banks (chips.asm's POKEY check), the PIA turn's display bank
; (romid/chips.asm), the cartridge suite's chips bank (common/chipchk.asm:
; D3's FX5; its piachk) and every suite boot with PIACHK (display.asm: the
; cartridge's bank 0 runs P_PIAF itself before its PIA set-up, a tape's or
; a disk's piachk; the flow-first plan's Task 7) include this file; every
; bank that needs a probe will: the ROM phase's display banks
; (romid/turn.asm: the clock probe, the voice probe) and its plain banks
; (romid/plain.asm: P_POKEYOUT). After the probes, two pieces
; stage A and the suite's chipchk share (FRAMESX; P_POKEY1, the chipchk's
; alone since Task D2).

; P_POKEY0 fail: is POKEY there? SKCTL 0 holds its polynomial counters in
; reset, and RANDOM then reads $FF (the Altirra Hardware Reference Manual,
; p 103): it must, 8 reads running. But not at once: RANDOM shifts right a
; bit a cycle, 1s coming in from the left, and reads $FF only from 9 cycles
; after SKCTL 0 (p 112; 18 for the whole counter). So the first read waits
; 87 CPU cycles (a counted loop: pp_w): 18 POKEY cycles and more with the
; CPU up to 4 times POKEY's speed (the MiSTer's turbo: 21.75), 9 and more
; up to 8 times (10.9). (v0.16's first build read it 6 cycles after: $FC
; on Altirra's 800, the old low bits still there, and on Mike's real 800
; and 800XL, good POKEYs both, the speaker.) SKCTL goes back to 3 (the
; dead test's: keyboard on, serial idle) either way, then a miss jumps to
; fail.
; - The rule: $FF, 8 reads running. A bus that reads steady $FF (an
;   XL/XE's pull-ups) passes it: P_TIMER, after it, can't be passed so.
;   A floating bus that holds the address's high byte reads $D2; a varying
;   one gives 8 x $FF about 1 time in 2^64.
; - Uses A and X. The limit: 8 reads, after a wait of 16 turns.
; - The design's P_POKEY is this and a second half (RANDOM changing within
;   8 reads with SKCTL 3), which is POKEY's own deeper check (phase N2): a
;   POKEY whose counters stopped (RANDOM always $FF) still has its timers,
;   and so its tune and its words.
.macro P_POKEY0
	lda #0
	sta SKCTL
	ldx #16			; 81 cycles, then ldx and lda's 6: the first read
pp_w	dex			; 87 cycles after the write (ANTIC's DMA and a page
	bne pp_w		; crossing can only make it later)
	ldx #8
pp_r	lda RANDOM
	cmp #$FF
	bne pp_x		; (a miss: X not 0)
	dex
	bne pp_r
pp_x	lda #3
	sta SKCTL
	cpx #0
	beq pp_ok
	jmp :1
pp_ok
.endm

; P_TIMER fail: does POKEY's timer run? IRQEN 0 (any latched IRQ let go),
; voices 3 and 4 joined, silent, at 64 kHz (AUDCTL $08), a count of PT_N +
; 1 ticks (64: 1792 POKEY cycles, about 16 scan lines), STIMER, and only
; then IRQEN bit 2 on. (The other way round, IRQEN before STIMER, a timer
; still on its old count can latch IRQST bit 2 at once: from the dead
; test's start AUDF3/AUDF4 are 0, a 1-tick period, so it underflows every
; tick until STIMER loads the new count; the AHRM, p 109, 123. Ruling R18.)
; Then IRQST bit 2 (0 = timer 4's count is up; polled, interrupts stay off):
;   1. reads 1 on 16 reads running (about 210 cycles: before the count can
;      be up, even with ANTIC's DMA halving the CPU);
;   2. reads 0 inside a counted loop: 256 tries of 56 cycles (a turn of
;      PT_D x 5 in A between reads), about 14,550 CPU cycles from IRQEN:
;      8 times the count, 4 times with the CPU at twice POKEY's speed (the
;      MiSTer's turbo), twice at 4x (ruling R19);
;   3. reads 0 on 8 more reads (the bit is latched);
;   4. IRQEN is cleared, and it reads 1 on 8 reads.
; A miss anywhere jumps to fail. Either way IRQEN and AUDCTL go back to 0
; (as cold leaves them; every user of the timers sets both again).
; - The rule: 1 x 16, a fall, 0 x 8, 1 x 8 once IRQEN is cleared. A bus
;   whose bit 2 never changes fails it (steady $FF: step 2; steady $D2:
;   step 1). One whose bit 2 varies at random passes about 1 time in 2^32
;   (16 + 8 + 8 reads it must match); with P_POKEY0 before it, a bus
;   varying in every bit passes both about 1 time in 2^96.
; - Uses A and X. The limit: 16 + 256 + 8 + 8 reads, under 9 ms (a
;   timer that never runs out).
PT_N	= 63
PT_D	= 8			; step 2's turn: 16 + 5 x PT_D cycles a try
.macro P_TIMER
	lda #0
	sta IRQEN
	sta AUDC1+4
	sta AUDC1+6
	lda #$08
	sta AUDCTL
	lda #<PT_N
	sta AUDF1+4
	lda #>PT_N
	sta AUDF1+6
	sta STIMER		; the count loaded, and only then
	lda #4
	sta IRQEN
	ldx #16			; 1. up, before the count can be
pt_1	lda IRQST
	and #4
	beq pt_f
	dex
	bne pt_1
pt_2	lda IRQST		; 2. down, inside 256 tries (X 0: 256)
	and #4
	beq pt_3
	lda #PT_D		; (the turn: a count in A)
	sec
pt_2d	sbc #1
	bne pt_2d
	dex
	bne pt_2
	beq pt_f
pt_3	ldx #8			; 3. still down
pt_4	lda IRQST
	and #4
	bne pt_f
	dex
	bne pt_4
	stx IRQEN		; 4. IRQEN cleared (X 0): up again
	ldx #8
pt_5	lda IRQST
	and #4
	beq pt_f
	dex
	bne pt_5
	stx AUDCTL		; (X 0)
	beq pt_ok
pt_f	lda #0
	sta IRQEN
	sta AUDCTL
	jmp :1
pt_ok
.endm

; P_TIMER2 fail: does POKEY's timer 2 run, alone? P_TIMER's four rules on
; timer 2 by itself (the flow-first plan's Task 10, call C5: a POKEY whose
; timer 4 is dead may still have it): IRQEN 0, AUDCTL 0 (no voices joined,
; 64 kHz), voice 2 silent, AUDF2 PT_N (64 ticks), STIMER, and only then
; IRQEN bit 1 on (ruling R18's order). Then IRQST bit 1: 1 on 16 reads; 0
; inside 256 tries of 56 cycles; 0 on 8 more; and, IRQEN cleared, 1 on 8.
; A miss anywhere jumps to fail; either way IRQEN and AUDCTL are left 0.
; - The rule and its odds on a varying bus: P_TIMER's (about 1 in 2^32).
; - Uses A and X. The limit: P_TIMER's, under 9 ms.
.macro P_TIMER2
	lda #0
	sta IRQEN
	sta AUDC1+2
	sta AUDCTL
	lda #PT_N
	sta AUDF1+2
	sta STIMER		; the count loaded, and only then
	lda #2
	sta IRQEN
	ldx #16			; 1. up, before the count can be
p2_1	lda IRQST
	and #2
	beq p2_f
	dex
	bne p2_1
p2_2	lda IRQST		; 2. down, inside 256 tries (X 0: 256)
	and #2
	beq p2_3
	lda #PT_D
	sec
p2_2d	sbc #1
	bne p2_2d
	dex
	bne p2_2
	beq p2_f
p2_3	ldx #8			; 3. still down
p2_4	lda IRQST
	and #2
	bne p2_f
	dex
	bne p2_4
	stx IRQEN		; 4. IRQEN cleared (X 0): up again
	ldx #8
p2_5	lda IRQST
	and #2
	beq p2_f
	dex
	bne p2_5
	beq p2_ok
p2_f	lda #0
	sta IRQEN
	jmp :1
p2_ok
.endm

; P_POKEYQ fail: do IRQST's interrupt bits read as POKEY's own? (The
; flow-first plan's Task 11, call C5: the keyboard is trusted only after
; this and P_TIMER2.) IRQEN 0 first: a status bit reads 0 only while its
; interrupt is enabled and has come, so with every one disabled bits 4-7
; (serial input ready, serial output needed, a key, BREAK) and the timers'
; 0-2 read 1; bit 3 (serial output complete) is not latched nor masked
; and reads 0 while the port is idle (the Altirra Hardware Reference
; Manual's POKEY chapter, IRQEN and IRQST, p 123; the MiSTer core's
; pokey.vhdl:872, irqst_next <= irqst_reg or not(irqen_reg), and :849,
; bit 3 serout_active). So IRQST OR #$0F must read $FF, 8 reads running.
; - The rule: a 400/800's bus that reads the address's high byte ($D2)
;   fails it at once, a varying one passes about 1 time in 2^32 (bits 4-7
;   all 1, 8 times). An XL/XE's $FF bus passes it: P_TIMER2, asked with it,
;   can't be passed so. A key's own interrupt can't clear bit 6 with IRQEN
;   0, so a key held passes.
; - Uses A and X. The limit: 8 reads.
; P_POKEYQ fail, 1: the same with IRQEN as it is (the flow-first plan's Task
; 13: each frame's look at the keyboard in a kernel show, show.asm's tick and
; a turn's reader (romid/rkeys.asm), whose IRQEN bits 1 and 2 hold the heartbeat and
; the count KBEAT looks at: an IRQEN write would let a fallen bit go). No
; dead-test code ever sets IRQEN bits 4-7, so bits 4-7 read 1 there all the
; same.
.macro P_POKEYQ
	.if :0<2
	lda #0
	sta IRQEN
	.endif
	ldx #8
pq_r	lda IRQST
	ora #$0F
	cmp #$FF
	bne pq_f
	dex
	bne pq_r
	beq pq_ok
pq_f	jmp :1
pq_ok
.endm

; P_POKEYOUT out: is POKEY out? (The POKEY-out design's call D1,
; docs/superpowers/specs/2026-12-11-pokey-out-cycle-design.md; ruling F14:
; with POKEY out the dead test loops its tests by itself; Mike's ruling
; F14-2, 2026-12-19: its keyboard is never read, START, fire or the stick
; still goes on with bank 1 proved.) The rule rests only on checks that a
; bus can't pass:
;   1. P_POKEY0 fails (RANDOM not $FF with SKCTL 0): out. A 400/800's
;      varying bus, a bus that reads the address's high byte.
;   2. P_POKEY0 passes, but nothing else of POKEY answers: RANDOM reads
;      the same 17 times running with SKCTL 3, P_TIMER fails (timers 3+4)
;      and P_TIMER2 fails (timer 2 alone): out. An XL/XE's bus, steady $FF.
;   3. Otherwise POKEY is there, whatever part of it is bad (timer 4 dead:
;      RANDOM changes; RANDOM stopped: its timers run): on through the
;      macro's end, and the round keeps its keys and may go on.
; One way out by a jump, out; POKEY there falls through. Either way IRQEN
; and AUDCTL are left 0 and SKCTL 3 (the probes').
; - A varying bus is out by 1 (it passes P_POKEY0 about 1 time in 2^64). A
;   POKEY that is there fails 1 never and 2 only with RANDOM, timers 3+4
;   and timer 2 all dead at once.
; - Uses A and X; Y untouched. The limit: P_POKEY0's, 17 reads, P_TIMER's
;   and P_TIMER2's: under 20 ms (an XL/XE's bus: both timers' 256 tries);
;   a POKEY that is there with RANDOM working: under 0.3 ms.
.macro P_POKEYOUT
	P_POKEY0 po_o
	ldx RANDOM
	lda #16
po_r	cpx RANDOM
	bne po_v		; it changes: POKEY is there
	sec
	sbc #1
	bne po_r
	beq po_s
po_v	jmp po_in
po_s	P_TIMER po_t		; RANDOM steady: does a timer answer?
	jmp po_in
po_t	P_TIMER2 po_o
	jmp po_in
po_o	jmp :1
po_in
.endm

; P_GTIA0 fail: is GTIA there? (The specific-diagnoses plan's Task D1: the
; over-voltage rule's fresh look at GTIA with no RAM, framemac.asm's
; OVERVOLT; the collisions' own check needs frames and a player on a row:
; stage A's, chips.asm, and the GTIA turn's, romid/chips.asm.) Reads only,
; 4 times running (the frame kernel asks every frame, in row 19: it must
; be short):
;   1. M0PF ($D000, missile 0's playfield collisions) reads $00: no missile
;      is ever drawn (GRAFM 0 from the round's start, no P/M DMA), the
;      round's start cleared the collisions (its write to HITCLR), and a
;      collision register's bits 4-7 always read 0.
;   2. PAL ($D014) AND $0E reads $00 (PAL) or $0E (NTSC): stage A's rule
;      for the flag.
; A miss jumps to fail.
; - The rule: a bus that reads steady $FF (an XL/XE's pull-ups) or the
;   address's high byte ($D0) fails 1; a varying one passes about 1 time
;   in 2^40 (four zero bytes, and PAL's three bits alike four times). A
;   bus that reads steady $00 passes it (GTIA is then not counted: the
;   GTIA turn's own check still finds it).
; - Uses A and X; nothing written. The limit: 4 turns, about 100 cycles.
.macro P_GTIA0
	ldx #4
pg_r	lda $D000		; (M0PF)
	bne pg_f
	lda PAL
	and #$0E
	beq pg_n
	cmp #$0E
	bne pg_f
pg_n	dex
	bne pg_r
	beq pg_ok
pg_f	jmp :1
pg_ok
.endm

; P_GTIA fail: does GTIA's console port answer? (The flow-first plan's Task
; 13: START, SELECT, OPTION and the sticks' fire, TRIG0 and TRIG1, are read
; only after this passes at that frame or that beep; a GTIA that isn't there
; reads the bus, and a 400/800's varies: START or SELECT down at random.)
; CONSOL's bits 0-2 are a port: a 1 written pulls its line low, so it reads
; 0 whatever the key; a 0 lets it go, and it reads the key (1 up) (the
; Altirra Hardware Reference Manual, pp 158, 436; the MiSTer core's
; gtia.vhdl:2081, not(CONSOL_IN) and not(consol_output_reg)).
;   1. CONSOL 7: CONSOL AND 7 reads 0 on 8 reads running.
;   2. CONSOL 0 (bit 3, the speaker, at the dead test's rest, 0): CONSOL
;      AND 7 reads nonzero within 8 reads (a line comes up: some key is
;      not held; all three held is a fail, as no GTIA).
; A miss jumps to fail; CONSOL is left 0 either way.
; - The rule: an XL/XE's $FF bus fails 1 at once; a bus that reads the
;   address's high byte ($D0), or steady $00, fails 2; a varying one passes
;   1 about 1 time in 2^24 (eight 3-bit zeros).
; - Uses A and X; Y, C and V untouched (the callers carry what they found in
;   C and V: show.asm's tick, spkbank.asm's spk_k, lineshow.asm's WAYS3).
;   The limit: 16 reads, about 200 cycles.
.macro P_GTIA
	lda #7
	sta CONSOL		; 1. its lines pulled low ...
	ldx #8
gt_1	lda CONSOL		; ... read 0, 8 reads running
	and #7
	bne gt_x		; (a miss: X not 0)
	dex
	bne gt_1
gt_x	lda #0			; 2. let go
	sta CONSOL
	txa
	bne gt_f		; (1 missed)
	ldx #8
gt_2	lda CONSOL		; ... a line comes up within 8 reads
	and #7
	bne gt_ok
	dex
	bne gt_2
gt_f	jmp :1
gt_ok
.endm

; P_FRAME fail: does ANTIC count lines and frames? (The clock probe's
; first half, before a kernel show: the flow-first plan's Task 10; the
; frame kernel finds its rows by VCOUNT.)
;   1. VCOUNT read nine times back to back, all equal. A miss (a line's
;      end between two reads; a varying bus) starts again, 32 tries at
;      most. Then a line sync, and X is VCOUNT: X then follows it, what
;      it should read.
;   2. Two line syncs a try and ONE read of VCOUNT, until X is 100 or
;      more. The read is X + 1: X follows it (not counted: 100 such tries
;      at most). It is more: a miss (it steps by 0 or 1). It is X or
;      less: it stood, and X stays (counted: the 256th fails).
;   3. The same, 256 tries at most, until the read is not X + 1 and a
;      second read (into X) is under 8: the next frame began (130 to 0,
;      or 155 on PAL). The first read more than X + 1 is a miss; the
;      second under 100 and not under 8 is a miss; 100 or more, it stood
;      (X is that reading now).
; A miss anywhere jumps to fail.
; One read a try, because two can fall on either side of VCOUNT's step.
; The CPU goes on from a WSYNC at cycle 105 of the line and VCOUNT steps
; at cycle 111 (the MiSTer core's antic.vhdl:1024, hcount $D2, "cycle 105
; - reset wsync", and :1038, $DE, "Increment vcount immediately before
; cycle 111"; Altirra's kernel, Shared/vbi.s:367, "ANTIC halts CPU until
; cycle 105", and :468, "the incremented value starting on cycle 111";
; 114 cycles a line).
; - v0.16.2 read twice a try (X? then X + 1?), at about cycles 107 and
;   115: on a line where VCOUNT steps the first read found X + 1 (no
;   match) and, X made X + 1, the second X + 2: a miss, about every
;   second show (the review of P1, finding 1).
; - v0.16.3 waited six NOPs before the reads (PFNOP), which put both
;   early in the next line at the chip's own speed. With the MiSTer's
;   turbo the CPU is 2, 4 or 8 times ANTIC, and the core holds it only
;   from the second ANTIC cycle after the WSYNC write (antic.vhdl:
;   1695-1698; shared_enable.vhdl): the same NOPs put the reads at about
;   cycles 111 and 115 at 2x and 108 and 110.5 at 4x, on either side of
;   the step again or on it (the re-review, finding 1; sim.py's
;   --realline with --turbo, pl-good-real-turbo4 RED).
; - Now the try's read is the instruction right after the line syncs
;   (the inx comes before them). By sim.py's model, on a display bank's
;   own bytes (deadtest.py's pl-frame-turbo), it is taken at cycle 107
;   at the chip's own speed, 105.5 to 106.5 at 2x, 105 to 105.75 at 4x,
;   107.4 to 109.5 at 8x and 105 to 107.5 at 16x: all before the step.
; - Where a try is one line, VCOUNT stands every second try, which the
;   rule allows, and a read that fell after the step now and then would
;   be X + 1 a try early and the next try's X: no miss. So from 4x on,
;   where the second WSYNC store runs before the first one's wait, and
;   at 2x when the second store's write falls on the wait's first cycle
;   (a write cycle is never held: the core's cpu.vhd:118). Where a try
;   is two lines (1x, the other tries at 2x) VCOUNT steps every try, and
;   a read after the step would be X + 2: a miss. There the margin keeps
;   it: the reads come 4 cycles or more before the step (the round 2
;   re-review, M1).
; - Only A and X are free here (Y is the caller's line), and A is the
;   count: so the one read is a compare with X + 1, exact, and "X or
;   less" is taken as "it stood" without a second read. What that gives
;   up (its M3): where VCOUNT steps every try (two-line tries) a low read
;   leaves X a step behind, and the next read is X + 2: a miss, nothing
;   lost. A low read passes only where X can catch up: in step 2 where
;   tries are one line (from 4x on, two in three at 2x: VCOUNT stands
;   every second try) and in step 3, whose second read seeds X again.
;   One that reads high, ever, fails.
; - Step 2 counts only the tries where VCOUNT stood (the round 2
;   re-review, finding 1). From the frame's top the climb to 100 is 200
;   lines. From 4x on a try is one line, or at 16x none: a try whose
;   stores run before the last try's wait reads the same line again.
;   With every try counted 16x took up to 222 of 256 (the model's worst
;   start, at the top). The tries where X follows (100 at most) aren't
;   counted now, and those where it stood take at most 50 of 256 at 2x,
;   100 at 4x, 101 at 8x and 135 at 16x: pl-frame-turbo wants a quarter
;   left at every speed. The count is in the carry: sbc #0 takes the
;   borrow, none after a follow (C 1), one after a stand (C 0), and a
;   borrow out of 0 (C 0 after it) fails.
; - The rule: a steady value, then steps of 0 or 1 up past 100, then a
;   value under 8. VCOUNT stuck at any value fails 2 or 3; a bus that
;   reads the address's high byte ($D4) fails 3 (it stands: the tries
;   run out), $FF fails 3 at once (X + 1 is 0: the read is more); a
;   varying bus fails 1 (nine equal reads: about 1 time in 2^64).
; - Uses A (2 and 3's counts) and X. The limit: 32 x 9 reads, then 356
;   tries in step 2 (100 where X follows, 256 where it stood) and 256 in
;   step 3, of two line syncs: 1.3 frames at most when it passes (from
;   under 8 round to under 8 again), 33 ms when VCOUNT is stuck, under
;   80 ms at worst (a VCOUNT that climbs as slowly as it may, then
;   stops); with no line sync at all (no ANTIC) under 10 ms.
.macro P_FRAME
	ldx #32
pm_a	lda VCOUNT		; 1. steady
	.rept 8
	cmp VCOUNT
	bne pm_n
	.endr
	beq pm_2		; (always: the last was equal)
pm_n	dex
	bne pm_a
pm_f	jmp :1
pm_2	sta WSYNC
	ldx VCOUNT
	lda #255		; 2. up to 100 (A: the stands, 256: the 256th fails)
pm_u	cpx #100
	bcs pm_w
	inx			; (before the syncs: the read comes right after them)
	sta WSYNC
	sta WSYNC
	cpx VCOUNT		; the try's one read: X + 1?
	beq pm_un		; X follows it (C 1: not counted)
	bcc pm_f		; more than X + 1: a jump
	dex			; X or less: it stood (C 0: counted)
	clc
pm_un	sbc #0			; (A less C's borrow; none left: C 0)
	bcs pm_u
	bcc pm_f
pm_w	lda #0			; 3. on to the frame's end
pm_d	inx
	sta WSYNC
	sta WSYNC
	cpx VCOUNT		; the try's one read: X + 1?
	beq pm_dn
	bcc pm_f		; more than X + 1: a jump
	ldx VCOUNT		; not X + 1: the next frame (under 8)? Else it
	cpx #8			; stood (100 or more: X is this reading now), or
	bcc pm_ok		; it jumped (under 100)
	cpx #100
	bcc pm_f
pm_dn	sec
	sbc #1
	bne pm_d
	beq pm_f
pm_ok
.endm

; P_LINE fail: does WSYNC give the line clock? (The voice probe's second
; half, before a phrase: the words' samples are paced by it; the flow-first
; plan's Task 10, call C6.) Timed on POKEY, not on VCOUNT (a stuck VCOUNT
; still lets the words play): timers 1 and 2 joined at 15 kHz (AUDCTL $11:
; a tick a scan line), both voices silent, a count of PL_N (41 lines),
; STIMER, then IRQEN bit 1. After 32 line syncs IRQST bit 1 still reads 1
; (4 reads); after 16 more it reads 0 (4 reads). Either way IRQEN and
; AUDCTL go back to 0.
; - The rule: up after 32 line syncs, down after 48. No ANTIC (WSYNC
;   returns at once): still up after 48, a miss. No timer (a bus that
;   reads $FF): the same. A varying bus passes it about 1 time in 2^8: it
;   runs only after P_POKEY0, which such a bus can't pass.
; - Uses A and X. The limit: 48 line syncs, 3 ms.
PL_N	= 40
.macro P_LINE
	lda #0
	sta IRQEN
	sta AUDC1
	sta AUDC1+2
	sta AUDF1+2
	lda #$11
	sta AUDCTL
	lda #PL_N
	sta AUDF1
	sta STIMER		; the count loaded, and only then
	lda #2
	sta IRQEN
	ldx #32
pn_1	sta WSYNC
	dex
	bne pn_1
	ldx #4			; still up
pn_2	lda IRQST
	and #2
	beq pn_f
	dex
	bne pn_2
	ldx #16
pn_3	sta WSYNC
	dex
	bne pn_3
	ldx #4			; down
pn_4	lda IRQST
	and #2
	bne pn_f
	dex
	bne pn_4
	stx IRQEN		; (X 0)
	stx AUDCTL
	beq pn_ok
pn_f	lda #0
	sta IRQEN
	sta AUDCTL
	jmp :1
pn_ok
.endm

; P_WSYNC fail: does ANTIC's line sync give the line clock, by ANTIC's own
; count? (The voice probe with POKEY out, where P_LINE, timed on POKEY's
; timers, can't run: the flow-first plan's Task 12, call C6; the words are
; then on the console speaker alone, paced by WSYNC alone.) VCOUNT counts
; scan lines in twos, so from line to line it must stand and step by one in
; turn. A try is a line sync and VCOUNT read by the instruction right after
; it, one line a try at 1x to 4x (the MiSTer's turbo). ANTIC lets the CPU
; go on at cycle 105 and steps VCOUNT at 111 (P_FRAME's notes and sources),
; and holds the CPU from the second ANTIC cycle after the WSYNC write: the
; CPU cycles in between run first, 1 at 1x, 2-3 at 2x, 4-7 at 4x
; (antic.vhdl, sim.py's --realline). So at 1x and 2x the read comes after
; the wait, at cycle 105-107 of the sync's line; at 4x before it, on the
; line the store ran on. That is the line the last sync let go on, one a
; try, only if (the review of Task 12, I1: without them a good ANTIC
; failed now and then at 4x, two reads on one line or past the step):
; - a sync let go before the store: step 0's store may run anywhere in a
;   line, so nothing reads after it;
; - the store's write comes 9 CPU cycles or more after the last one's (5
;   of code between), else it falls in the last one's wait or on its first
;   cycle and the two are one sync (the nops);
; - the read's instruction starts within 20 CPU cycles (5 ANTIC cycles) of
;   the wait's end, before the step at 111 (the frame's end arm is the
;   longest, 18; 20 with two page crossings).
;   0. a sync;
;   1. a sync and X = VCOUNT; a sync: VCOUNT the same (it stood: one more
;      sync, and it must differ) or not (it stepped); then X = VCOUNT, the
;      count of a line it stepped on (steady to the next line's cycle 111);
;   2. 16 times: a sync, VCOUNT = X (it stands); a sync, VCOUNT = X + 1 (it
;      steps), or 0 where X + 1 is 131 or more (the frame's end: NTSC's
;      130, PAL's 155, then 0; that pair not counted: 34 lines hold one
;      frame's end at most).
; A miss anywhere jumps to fail.
; - The rule: a stand and a step of one in turn, 32 line syncs running,
;   each sync a scan line. No ANTIC (WSYNC returns at once: VCOUNT stands
;   try after try; it reads the bus), VCOUNT stuck, a bus that reads $FF
;   (X + 1 is 0) or the address's high byte ($D4: it stands) fail; a
;   varying bus passes about 1 time in 2^256 (32 reads exact).
; - Uses A and X. The limit: 38 line syncs, 2.4 ms. (8x and up: two
;   stores may still be one sync; the dead test wants the turbo off, R11.)
.macro P_WSYNC
	sta WSYNC		; 0. a sync to start from
	lda #16			; (and 6 cycles: the next store is a sync of
	nop			; its own at 4x)
	nop
	sta WSYNC
	ldx VCOUNT		; 1. X: this line's count
	nop			; (2 cycles: as above)
	sta WSYNC
	cpx VCOUNT
	bne pw_1		; it stepped
	sta WSYNC		; it stood: the next line steps
	cpx VCOUNT
	beq pw_f
pw_1	ldx VCOUNT		; (a line it stepped on: its count)
pw_l	sta WSYNC		; 2. it stands
	cpx VCOUNT
	bne pw_f
	inx			; it steps: X + 1
	sta WSYNC
	cpx VCOUNT
	bne pw_e
	sec
	sbc #1
	bne pw_l
	beq pw_ok
pw_e	cpx #131		; (not X + 1: the frame's end only, 131 or 156 read
	bcc pw_f		; as 0, steady all that line; that pair uncounted,
	ldx VCOUNT		; so the next read starts 18 cycles after the
	beq pw_l		; wait, not 23)
pw_f	jmp :1
pw_ok
.endm

; FRAMESX: X frames (VCOUNT back to 0 X times). Every wait is counted:
; VCOUNT read at once, then every second line (each value once), at most
; 256 tries of two line syncs a side (512 lines: a PAL frame is 312), then
; on. So a VCOUNT that never reads 0, or never leaves it (a bad ANTIC),
; ends it all the same, in about the time X frames take: P_POKEY1 times
; its timer across it. Uses A, X and Y. Stage A's FRAMES n (stagea.asm) is
; LDX #n and this; the cartridge suite's chipchk (common/chipchk.asm, in
; test 2's bank) has it as a subroutine, ck_frames (D3's FX5: one copy of
; the wait, ruling R56's follow-up).
.macro FRAMESX
fm_f	ldy #0			; (Z set: the first read at once)
	beq fm_0
fm_1	sta WSYNC		; to VCOUNT 0
	sta WSYNC
fm_0	lda VCOUNT
	beq fm_2
	dey
	bne fm_1
	beq fm_e		; (the frame's tries over)
fm_2	sta WSYNC		; on past 0
	sta WSYNC
	lda VCOUNT
	bne fm_e
	dey
	bne fm_2
fm_e	dex
	bne fm_f
.endm

; P_POKEY1 ok, tmp: the rest of the suite's chipchk's POKEY check (stage
; A's, chips.asm, until the specific-diagnoses plan's Task D2, which asks
; RANDOM and timer 1 apart, so that each is named), after
; P_POKEY0 and P_TIMER: RANDOM gives more than one value in 16 reads (the
; first kept in tmp), then timer 1 (AUDF1 10 at 64 kHz, IRQEN bit 0 alone)
; runs out (IRQST bit 0, polled: interrupts stay off) across two frames
; (FRAMESX 2: a whole frame at least, as one frame begun as VCOUNT turns 0
; is over in a line or two). Two ways out, the other way round from the
; probes above, as stage A's code had them: a jump to ok (both answer), or
; on through the macro's end (a miss). Not a probe by this file's rule: a
; varying bus passes it (RANDOM "changes", and IRQST bit 0 reads 0 one
; time in two: chips.asm's note), so it runs only after P_POKEY0 and
; P_TIMER, which such a bus can't pass. It leaves AUDCTL 0, AUDC1 0, AUDF1
; 10 and IRQEN 1: the caller puts IRQEN as it needs it. Uses A, X and Y.
; The cartridge suite's chipchk (D3's FX5) runs it.
.macro P_POKEY1
	lda RANDOM
	sta :2
	ldx #16
p1_r	lda RANDOM
	cmp :2
	bne p1_t
	dex
	bne p1_r
	jmp p1_f
p1_t	lda #0
	sta AUDCTL
	sta AUDC1
	sta IRQEN
	lda #10
	sta AUDF1
	lda #1
	sta IRQEN
	sta STIMER
	ldx #2
	FRAMESX
	lda IRQST
	and #1
	beq :1
p1_f
.endm

; P_PIAF ok, sel, bad[, yok, ysel, ybad]: do the PIA's register selects
; work, by writes that can't switch an XL/XE's memory controller wherever
; they land? (The flow-first plan's Task 6, call C4: each round's start,
; main.asm's round, before anything is stored in the PIA; the ROM phase's
; PIA turn, romid/chips.asm; Task 8's: the console bank's routing, the show
; bank's spk_n and a turn's rd_v, before it speaks (the hand-over's gate,
; FX2, until Task 8); Task 7: the suite's, the cartridge's boot and
; common/piachk.asm; and Task 14: stage A's sample of the held inputs,
; spkbank2.asm's s2_hd, before stick 1.) Port B
; is the XL/XE's MMU (PB0 the OS ROM, PB1 BASIC, PB7 the self-test, a
; 130XE's PB2-PB5 its banks, an XEGS's PB6 its game): with address line A0
; or A1 not reaching the PIA (its RS1, pin 35; RS0, pin 36: open or stuck
; at 0 or 1) a write meant for one register lands in another, and a real
; 6520's reset leaves port B's latch at 0, so a 1 that reaches DDRB drives
; its pin low; the fault core's reset leaves the latch and DDRB $FF, so a 0
; that reaches the latch does. The PIA write table
; (.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md, sections 1.6
; and 6, from the Rockwell R6520 data sheet) has where each write lands
; under each fault; this is its section 6.3 order with one change, every
; cell kept (docs/DEVELOPMENT.md, "The PIA's probe"):
;   1. Reads first: $D303, whose bit 2 says what $D301 reaches (wired,
;      CRB: a direction register or a port; A0 at 0, CRA; A0 at 1, CRB;
;      A1 at 0, DDRB itself; A1 at 1, CRB itself), twice: its bits 0-5
;      must read alike (6-7 are its IRQ flags, which an edge on CB1 or CB2
;      may set between the two). With bit 2 clear, $D301 too, twice, alike
;      (what X keeps: on a good PIA mid-round DDRB, the store, bank 2's
;      result). Either pair that differs takes the bad way before anything
;      is written (the flow-first plan's Task P1, the coordinator's ruling
;      P1): the ok way puts back what step 1 read (step 5), so read once, a
;      misread there (a flaky contact, the kind of PIA this test exists to
;      find) was written back as the truth for the rest of the round: a
;      DDRB misread rewrote bank 2's result (DEAD TEST -- PASS where it
;      cleared the bad bit), a PBCTL one with bit 2 set lost the store and
;      left $D301 at port B (bank 2 NO RAM). A misread that comes alike in
;      both reads still gets through, as does a data line that stays wrong
;      and passes step 4 (Task 6's M1: every store read loses it anyway).
;   2. Bit 2 set ($D301 would reach a port: the sim's power-on $3C, or the
;      core's DDRB $FF under A1 at 0): $D303 $00 first (a control register
;      0: the direction register selected, CA2/CB2 an input while this
;      runs; under A1 at 0 DDRB 0), its value kept in X and put back
;      after (on the ok and sel ways: step 5). Bit 2 clear: no control
;      register is written, and X keeps what $D301 reaches instead. (The
;      table's N2 writes both control registers $00 every time; with A and
;      X alone only one value can be kept, so the one written is the one
;      kept.)
;   3. $D301 alone is written, $04 and then $00 (DDRB-safe: no bit of PB0,
;      PB1, PB4-PB7; $04 is a 130XE's bank bit, nothing while PB4 and PB5
;      are 1; in a control register an input, no interrupt): never $D300
;      or $D302 (A0 at 1 lands them in port B and CRB).
;   4. The reads: $D303 AND $3F reads $04, then $00 (it follows $D301): A1;
;      else its bit 2 must read 0 both times. $D301 reads $04 and then $00
;      back, each twice (exact). $D300 reads $04, then $00 (it follows):
;      A0. A0 at 0 and at 1 read alike, A1 at 0 and at 1 too: the way out
;      tells A0 or A1 from any other wrong read, not the level.
;   5. Put back on the ok and sel ways, where the reads are proved: X to
;      the register it came from, and $D301's register left at the test's
;      $00 where X came from $D303 (it was never read: step 2). On the bad
;      way nothing read from the PIA is written back (the flow-first plan's
;      Task 9 fix round, ruling M-a): a read there is no evidence of what
;      the register held (a 6520 whose direction registers read $FF after
;      a real reset, its latch 0: X = $FF put into DDRB drove every port B
;      pin low, the OS ROM out, and the ROM phase then read RAM for the
;      OS: BAD BIT 0 on a good XL OS), so each register keeps the probe's
;      own last write, or, where step 1's two reads differ (Task P1), what
;      it held before the probe: nothing written at all, the store kept.
;      The probe's own last writes are every one failsafe: $D303 $00 (if
;      step 2 wrote it: CRB 0, no interrupt, CB2 an input, never driven low);
;      $D301 $00, the test's last ($D301 reaches a direction register
;      there, where $00 makes every pin an input, pulled up: 6.1), or $04
;      on the one way out that leaves it so: bad with $D303's bit 2
;      reading set after step 3 (no PIA on a bus that reads $FF, or a
;      control register that won't clear): a $00 to $D301 then could reach
;      port B's latch, which the core's DDRB $FF would drive onto every
;      pin, so none is written (the table's 6.1 and 6.2). Bad with $D303's
;      bit 2 clear and $D301 not reading its $04 gets the $00 first
;      (pf_b0). So after the bad way (but step 1's) DDRB no longer holds
;      bank 2's result (a PIA-good round's store): it holds $00 or $04,
;      which a reader would take for bank 2 good or its bit 2 bad; after
;      step 1's it holds the store, from a PIA that has just read wrong.
;      The callers see to it either way (Task 9's fix round 2, ruling
;      I-N1): a probe that fails at any point of a PIA-good round makes
;      the rest of that round a bad-PIA round, which reads no store
;      (NOPIABK, SPKNPBK: the show bank's and the console bank's
;      OVERVOLT, cb_bad, sp_np, SPKBK's sq_pl); the turns' readers
;      each ask this probe in the same frame or for the same phrase, and
;      the residue there is in docs/DEVELOPMENT.md ("What is bounded, not
;      closed"): until the next round's RAM test sets it again.
;   6. (main.asm's round, on the ok way alone: the round's set-up, the latch
;      $FF before DDRB is written: W1-W4.)
; Wired, $D301 reaches DDRB with port B's latch $FF from the round's set-up
; (at power-on: a 6520's latch 0, its DDRB $04 for a moment drives PB2
; alone); under A0 DDRA or DDRB; under A1 DDRB or CRB: no pin of PB0, PB1,
; PB4-PB7 moves in any cell, on either reset (deadtest.py's pb-safe-*).
; Three ways out, each a jump: ok (both selects proved); sel (A0's or
; A1's signature); bad (any other wrong read, or step 1's two reads of a
; register differing: no PIA at all reads neither; no put-back, step 5).
; - The rule: step 1's reads alike, $D301's $04 and $00 read back twice
;   each, exactly, and $D303's bit 2 clear: a bus that varies at random
;   meets the read-backs about 1 time in 2^34 (step 1's pairs alike make
;   it rarer still), one that reads each address the same every time
;   never ($D301 must read $04, then $00). A select fault's signature is
;   12 bits (A1) or 16 (A0): a varying bus shows one about 1 time in 2^12.
; - Uses A and X (and the carry: step 2's way); Y untouched, S untouched.
;   With the optional yok, ysel, ybad (the PIA turn's lines) it loads that
;   value in Y on its way out, after the put-back (on the bad way: none).
.macro P_PIAF
pf_r	ldx PBCTL		; 1. reads first: $D303, twice: its bits 0-5 alike
	txa			; (6-7 are its IRQ flags, which an edge on CB1 or
	eor PBCTL		; CB2 may set between the two), else the bad way,
	and #$3F		; nothing written yet (Task P1)
	bne pf_x
	txa
	and #4
	beq pf_d
pf_c	lda #0			; 2. its bit 2 set: $D303 $00 first, its value in X
	sta PBCTL		; (put back on the ok and sel ways); C set
	sec
	bcs pf_t
pf_x	jmp pf_b		; (step 1's two reads differ: bad, nothing written)
pf_d	ldx DDRB		; its bit 2 clear: X keeps what $D301 reaches (the
	cpx DDRB		; store), read twice alike, else the bad way,
	bne pf_x		; nothing written yet (Task P1); the carry clear
	clc
pf_t	lda #4			; 3. $D301 $04
	sta DDRB
	lda PBCTL		; 4. A1: $D303 reads it too ...
	and #$3F
	eor #4
	bne pf_1
	lda #0			; ... and follows it to $00
	sta DDRB
	lda PBCTL
	and #$3F
	beq pf_s		; A1
	bne pf_b
pf_1	and #4			; (A: $D303 EOR 4: bit 2 set = $D303's clear)
	beq pf_b
	lda DDRB		; $D301 reads its $04, twice
	eor #4
	bne pf_b0
	lda DDRB
	eor #4
	bne pf_b0
	lda DDRA		; A0: $D300 reads it too ...
	eor #4
	bne pf_2
	lda #0			; ... and follows it to $00 (A0), or stays (DDRA's
	sta DDRB		; own $04)
	lda DDRA
	eor #4
	beq pf_3
	eor #4
	beq pf_s		; A0
	bne pf_b
pf_2	lda #0			; $D301 $00
	sta DDRB
pf_3	lda PBCTL		; $D303's bit 2 still clear
	and #4
	bne pf_b
	lda DDRB		; $D301 reads its $00, twice
	ora #0
	bne pf_b
	lda DDRB
	ora #0
	bne pf_b
	bcs pf_ok1		; 5. put back: X where it came from
	stx DDRB
	bcc pf_ok2
pf_ok1	stx PBCTL
pf_ok2
	.if :0>3
	ldy #:4
	.endif
	jmp :1
pf_s	bcs pf_s1		; a select fault
	stx DDRB
	bcc pf_s2
pf_s1	stx PBCTL
pf_s2
	.if :0>3
	ldy #:5
	.endif
	jmp :2
pf_b0	lda #0			; any other, $D301's $04 not yet taken back and
	sta DDRB		; $D303's bit 2 read clear: $D301 $00
pf_b				; any other: no put-back (X is an untrusted read:
	.if :0>3		; step 5)
	ldy #:6
	.endif
	jmp :3
.endm
