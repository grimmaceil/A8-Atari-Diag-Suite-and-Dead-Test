; The detail row's pieces (the specific-diagnoses plan's Task D2) and rows
; 12-14's texts (the flow-first plan's Task 16): stage A's banks' data
; after their font (main.asm: $BE00-$BEFF, free in a dead bank, whose font
; is characters 0-63, $BC00-$BDFF), out of the code's room. chips.asm's
; row 15 (PKPUT, stagea.asm) and rows 12-14 (ch_l) copy them from here.
; The detail row's pieces (chips.asm's row 15, PKPUT: mkromid.py's
; pokey_text, which deadtest.py's static_pokparts holds them to), each
; $FF-ended, in one pool (X indexes it); s_pkto, the timers' piece by their
; bits (R_POKPARTS bits 2-4: 1 timer 1, 2 timer 2, 4 timers 3+4; 0 none: an
; empty piece)
s_pk
s_pkh	dta d'POKEY      BAD: ',$FF
s_pknt	dta d'NOT THERE',$FF
s_pkr	dta d'RANDOM',$FF
s_pkc	dta d', ',$FF
s_pkt1	dta d'TIMER 1',$FF
s_pkt2	dta d'TIMER 2',$FF
s_pkt12	dta d'TIMERS 1, 2',$FF
s_pkt4	dta d'TIMER 4',$FF
s_pkt14	dta d'TIMERS 1, 4',$FF
s_pkt24	dta d'TIMERS 2, 4',$FF
s_pkt124 dta d'TIMERS 1, 2, 4',$FF
s_pkto	dta s_pkc+2-s_pk,s_pkt1-s_pk,s_pkt2-s_pk,s_pkt12-s_pk
	dta s_pkt4-s_pk,s_pkt14-s_pk,s_pkt24-s_pk,s_pkt124-s_pk
	.if s_pkto-s_pk>256
	.error "the detail row's pieces: more than X reaches"
	.endif
; Rows 12, 13 and 14's texts (chips.asm's ch_l, and ch_fq's PAL) and row
; 9's NOT CHECKED (ramcode.asm's onchk), moved here from stagea.asm by the
; flow-first plan's Task 16: out of the code's room, which the 16 passes
; (c8pass, PASSES) took.
s_nchk	dta d'NOT CHECKED',$FF	; (onchk: row 9, OS        NOT CHECKED)
s_chips	dta d'ANTIC OK  GTIA OK  POKEY OK  PIA OK'	; rows 12 and 13
	:5 dta 0
s_live	dta d'INPUT  KEY $--  CONSOL -  STICKS $--'
	:4 dta 0
s_vc	dta d'VCOUNT TOP ---  GTIA FLAG NTSC  TRIES -'	; row 14
	:1 dta 0
s_pal	dta d'PAL '
