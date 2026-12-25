; The suite's "hello" (cart/hello.asm; build.py's hello_pak), in a dead bank of its own:
; nothing enters it, the player reads it from low RAM.
	opt h-f+
	org $A000
	jmp *			; (as every dead bank's first three: main.asm)
	jmp *
	rts
	org HELLOADR
	ins '../../build/hello-pak.bin'
	.if *>$BF00
	.error "hellobk: past $BEFF (HELLOADR)"
	.endif
