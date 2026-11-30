; piachk: does the PIA answer as a PIA? The suite's own check (D3: FX5's
; chip probes after the RAM test, chipchk.asm; FX9's check before the
; machine line, boot.asm, just before detect: display.asm includes this
; file there, PIACHK), with RAM and the stack: the dead test's
; P_PIAX (deadtest/probe.asm, which the includer brings in first: its
; macros), run as the hand-over's gate runs it, between two reads and the
; writes that select the registers it needs.
;   1. Reads first (plan call P13): PACTL AND #$3F and PBCTL AND #$3F must
;      both read $3C, as the suite left them (boot.asm: the ports, motor
;      off). With address line A1 not reaching the PIA (its RS0) at 0 those
;      two reads are port A and port B (the sticks $FF, port B $FF): bad,
;      and nothing is written at all, since a write meant for PBCTL would
;      land in port B's latch, an XL/XE's MMU (the OS ROM out).
;   2. The direction registers selected ($38: bits 3 and 5 as stage B's
;      SB_CTL, so P_PIAX's AND #$2C reads $28), P_PIAX's writes and reads
;      (DDRA and DDRB $55 and $AA at once, read back, swapped; it puts both
;      back on every way out), then the ports selected again ($3C), on
;      either way out.
; C clear: the PIA answers as a PIA; C set: bad (a select fault or none
; there). Uses A, X and Y.
; Precondition: port B's latch is $FF, so no DDRB value P_PIAX writes can
; move an XL/XE's MMU (a pin is the latch's bit where DDRB's is 1, else
; pulled up). Each call site says why it holds there.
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
	P_PIAX pia_ok, pia_bd, pia_bd
pia_ok	clc
	bcc pia_sl
pia_bd	sec
pia_sl	lda #$3C		; the ports again (C kept)
	sta PACTL
	sta PBCTL
	rts
