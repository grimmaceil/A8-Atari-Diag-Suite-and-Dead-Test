; piachk: does the PIA answer as a PIA? The suite's own check (D3: FX5's
; chip probes after the RAM test, chipchk.asm; FX9's check before the
; machine line on a tape or a disk, boot.asm, just before detect:
; display.asm includes this file there, PIACHK; the cartridge's boot uses
; P_PIAF itself, boot.asm), with RAM and the stack: the dead test's
; P_PIAF (deadtest/probe.asm, which the includer brings in first: its
; macros), between two reads and the writes that select the registers it
; needs.
;   1. Reads first (plan call P13): PACTL AND #$3F and PBCTL AND #$3F must
;      both read $3C, as the suite left them (boot.asm: the ports, motor
;      off; on a tape or a disk the XL OS's cold start left PBCTL $3C).
;      With address line A1 not reaching the PIA (its RS0) at 0 those two
;      reads are port A and port B (the sticks $FF, port B $FF): bad, and
;      nothing is written at all, since a write meant for PBCTL would land
;      in port B's latch, an XL/XE's MMU (the OS ROM out). P_PIAF alone
;      can't stand in for this: its own first write, PBCTL $00 when PBCTL
;      reads bit 2 set, would land in that latch too (the PIA write table,
;      section 6.3, N2's note).
;   2. The direction registers selected ($38: CA2 and CB2 high, no
;      interrupt; under A0 or A1 at 1 it lands in a control register, the
;      same harmless $38), P_PIAF's writes and reads ($D301 alone, $04 and
;      then $00, every value one that can't switch the MMU or enable an
;      interrupt wherever it lands; it puts back what it changed on its ok
;      and sel ways, and on its bad way writes back nothing it read: the
;      flow-first plan's Task 9 fix round, ruling M-a), then the ports
;      selected again ($3C), on either way out.
;      (D3's FX9 had P_PIAX here, the hand-over's gate as it was: DDRA and
;      DDRB $55 and $AA, which A1 at 1 landed in PACTL, an interrupt
;      enabled: the flow-first plan's Task 7.)
; C clear: the PIA answers as a PIA; C set: bad (a select fault or none
; there). Uses A and X; Y kept.
DDRA	= $D300			; PIA direction registers (PACTL/PBCTL bit 2 = 0)
DDRB	= $D301

piachk	lda PACTL		; 1. reads first: both control registers as
	and #$3F		; the suite left them
	cmp #$3C
	bne pia_no
	lda PBCTL
	and #$3F
	cmp #$3C
	beq pia_rd
pia_no	sec			; (a read wrong: nothing written)
	rts
pia_rd	lda #$38		; 2. the direction registers
	sta PACTL
	sta PBCTL
	P_PIAF pia_ok, pia_bd, pia_bd
pia_ok	clc
	bcc pia_sl
pia_bd	sec
pia_sl	lda #$3C		; the ports again (C kept)
	sta PACTL
	sta PBCTL
	rts
