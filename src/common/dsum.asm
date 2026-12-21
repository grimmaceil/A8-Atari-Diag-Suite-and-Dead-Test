; dsum: Z set if this piece's sum is right: every byte from LOAD up to the
; stored sum (CKSUM; CRCFIX after it isn't summed), as tools/mkatr.py sums
; it. Needs the stack and PTR. A boot disk's piece (dload.asm includes it,
; WANTDSUM) and an 8K tape's program (vars.asm's PARTS: the three-ways
; plan's Task 8) check themselves with it as they are entered.
dsum	lda #0
	sta SUM
	sta SUM+1
	sta PTR
	tay
	lda #>LOAD
	sta PTR+1
ds_lp	lda PTR+1
	cmp #>CKSUM
	bne ds_add
	cpy #<CKSUM
	beq ds_cmp
ds_add	lda (PTR),y
	clc
	adc SUM
	sta SUM
	bcc ds_nc
	inc SUM+1
ds_nc	iny
	bne ds_lp
	inc PTR+1
	bne ds_lp
ds_cmp	lda SUM
	cmp CKSUM
	bne ds_x
	lda SUM+1
	cmp CKSUM+1
ds_x	rts
