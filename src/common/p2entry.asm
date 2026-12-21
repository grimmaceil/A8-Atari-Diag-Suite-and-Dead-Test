; An 8K tape's program's entry (vars.asm's PARTS: the three-ways plan's Task
; 8), from its start part's loader (low.asm), LOAD+6, interrupts off: is the
; block in low RAM there (LNEXT's jmp), and is this program's sum right
; (dsum)? Then on at p2_ok, the includer's. Not: the bad load's code (one
; long beep and the closer, red: report.asm), for good.
; The block missing is this part's own file (-part2) booted by itself: the
; OS loads it as any tape (its header is a boot's), low RAM is as the OS
; cleared it, and LINSET, the start test every program calls there, would
; run nothing (the review's I2: a hang with no signal). So for that way in:
; the OS's VBI off (it puts its own colours back every frame), its screen
; off, the motor off (the OS left it on), and the BSS page cleared (report
; reads it: STACKOK 0, no input read, no stack).
	sei
	cld
	ldx #$FF
	txs
	lda LNEXT
	cmp #$4C
	bne p2_bad
	jsr dsum
	beq p2_ok
p2_bad	lda #$3C
	sta PACTL
	lda #0
	sta NMIEN
	sta DMACTL
	tax
p2_cl	sta BSS,x
	inx
	bne p2_cl
	inc LOADERR
	jmp report
p2_ok
