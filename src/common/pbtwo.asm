; pbtwo: do port B's values A and Y bring two different banks to $4000-$7FFF? Z: yes. On Newell's 4 MB every bit of port B is the
; bank's and none is a ROM's select any more (its lines are cut from the board: MEG XL 1-4 MB sheet, rev C): the OS then always
; stays in and the self-test never comes, both as they should be, so neither may be called a fault (mmu.asm, bit 0;
; system/t_rom.asm, bit 7). One cell, $7FFF: A's is turned over through Y, which must keep that, and A's must stay as it was. On
; every other machine they are one cell (or an empty bus, or dead RAM, which keeps nothing): not two, and the fault is said. Y's
; byte is put back, and port B as it was. Interrupts off, this code outside the window. PBT: a byte of the includer's. Uses A, X.
pbtwo	sta PBT
	lda PORTB
	pha
	lda PBT
	sta PORTB
	ldx XRCELL
	sty PORTB
	lda XRCELL
	pha
	txa
	eor #$FF
	sta XRCELL
	eor XRCELL
	bne pb_n		; not kept
	lda PBT
	sta PORTB
	txa
	eor XRCELL
pb_n	tax
	sty PORTB
	pla
	sta XRCELL
	pla
	sta PORTB
	txa
	rts
