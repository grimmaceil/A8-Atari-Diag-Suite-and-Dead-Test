; The start-up screen (main.asm includes it: in the standalone after the
; font, where there is room).
; The screen: three blank-line groups, then the rows (mode 2, 40 columns).
dl	dta $70,$70,$70
	dta $42,a(scr)
	dta $02,$02
	dta $41,a(dl)

scr	dta d' DEAD TEST'*	; row 0: the title bar, the version at the right
	.if VPAT>99
	.error 'the build number is one or two digits'
	.endif			; (the version, v0.16.N: 4 to 8 places; the fill
	:[30-[4+[VMIN>9]+[VPAT>0]*2+[VPAT>9]]] dta $80	; shorter by them)
	dta d'V'*,[VMAJ+$90],d'.'*
	.if VMIN>9
	dta [VMIN/10+$90]
	.endif
	dta [VMIN-VMIN/10*10+$90]
	.if VPAT>0		; the build number: .n or .nn
	dta d'.'*
	.if VPAT>9
	dta [VPAT/10+$90]
	.endif
	dta [VPAT-VPAT/10*10+$90]
	.endif
	:40 dta 0		; row 1
	dta d'TESTING THE RAM'	; row 2
	:25 dta 0
