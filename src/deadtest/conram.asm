; The serial console's text in the console bank (conbank.asm; console.asm's
; CONRAM1 and CONRAM2 send it): a round's first line (the title, with the
; build's version), the RAM line, and the verdict (the screen's row 20:
; PASS, FAULT, or over-voltage's MANY FAULTS line, text.txt's VERDICT MANY).
; ASCII, each line ended CR, LF and a 0 (not sent). A bank's bad bit is a
; digit CONRAM1 sends between ca_b<n> and ca_nl. All within 256 bytes of ca
; (X indexes it).
ca	dta c'DEAD TEST V',[VMAJ+$30],c'.'
	.if VMIN>9
	dta [VMIN/10+$30]
	.endif
	dta [VMIN-VMIN/10*10+$30]
	.if VPAT>0		; the build number (v0.16.N): .n or .nn
	dta c'.'
	.if VPAT>9
	dta [VPAT/10+$30]
	.endif
	dta [VPAT-VPAT/10*10+$30]
	.endif
	dta 13,10,0
ca_pass	dta c'RAM PASS',13,10,0
ca_none	dta c'NO RAM',13,10,0
ca_zp	dta c'RAM: ZERO PAGE BAD',13,10,0
ca_st	dta c'RAM: STACK BAD',13,10,0
ca_b1	dta c'RAM: BANK 1 BAD, BIT ',0
ca_b2	dta c'RAM: BANK 2 BAD, BIT ',0
ca_b3	dta c'RAM: BANK 3 BAD, BIT ',0
ca_nl	dta 13,10,0
ca_vp	dta c'DEAD TEST -- PASS',13,10
ca_vpe	dta 0
ca_vf	dta c'DEAD TEST -- FAULT',13,10,0
ca_vm	dta c'MANY FAULTS: CHECK THE POWER SUPPLY',13,10,0
	.if *-ca>256
	.error "the console's RAM lines: more than a page"
	.endif

; The bad-PIA round's RAM line (console.asm's CONRAMNP: the flow-first
; plan's Task 8, its call C18), by S alone: bank 1 proved by the store-free
; RAM test and banks 2 and 3 not tested, or bank 1 not proved. Within 256
; bytes of cnp.
cnp	dta c'RAM: BANK 1 PASS, 2-3 NOT CHECKED (PIA)',13,10,0
cnp_np	dta c'RAM: BANK 1 NOT PROVED (PIA BAD)',13,10,0
