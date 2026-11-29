; The probes (docs/superpowers/specs/2026-11-27-deadtest-more-design.md,
; "The probes"): each asks whether a chip can do what the code about to run
; needs, with registers only and a counted limit, and has two ways out: on
; through the macro's end, or a jump to its fail label. The answer picks
; the code that runs next and is kept nowhere. A probe's pass rule is one a
; varying bus can't meet by chance (a dead chip's bus on a real 800 reads
; anything): a fixed value read many times running, then a change.
; None touches S, DDRA, DDRB, or PACTL/PBCTL bits 0, 1 and 4 (the RAM test's
; results and the ROM phase's flags). The show bank, the console bank and
; stage A's banks (chips.asm's POKEY check) include this file; every bank
; that needs a probe will.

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
