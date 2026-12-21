; The wait for release's time-out (wrdrop.asm) in low RAM, for every piece
; of the boot disk (but its long test, whose BSS is its own) and every part
; of an 8K tape: their images have no room for it (ruling FW-1). Assembled
; by itself at WRLOW (vars.asm: $0320, in the OS's handler table, HATABS
; $031A-$033F, and its IOCBs, up to its printer buffer's first bytes, the
; retry masks' place; both CIO's alone: low RAM the start test
; proved and put back, which no piece or part loads over, no test writes
; and no OS call this makes touches: SIOV keeps its block at $0300, CIO is
; never called), with the BSS page those programs share: the boot disk's
; results page ($0800: build/wrlow-disk.bin, which the boot sectors copy
; down, disk/boot.asm) or the parts' (PBSSPG: build/wrlow-parts.bin, the
; start part's, common/boot.asm's PART1).
	icl '../common/hw.asm'
	icl '../common/vars.asm'
	icl '../common/defs.asm'
	.ifdef WLPARTS
BSS	= PBSSPG*$100
	.else
BSS	= $0800
	.endif
	opt h-
	org WRLOW
	icl '../common/wrdrop.asm'
	.if *>DLOKK
	.error "wrlow: over the retry masks ($03C0)"
	.endif
