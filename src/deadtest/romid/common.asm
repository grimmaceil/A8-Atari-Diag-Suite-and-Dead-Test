; The ROM phase (the 8 Mbit cartridge only: build flag ROMID): with no RAM
; anywhere (DDRA, DDRB and S all nonzero), in v0.15's rphase's place, and
; with POKEY out with the RAM good too (after the speaker's code:
; spkbank.asm's sq_eo; the POKEY-out plan's Task P2: then always on the
; plain show, the keyboard not read, its words on the speaker alone), a
; list of turns, each one region of the OS ROM or one chip, shown one at a
; time in row 9: about 1.5 s, then its words (the screen off), then about
; 3 s more (the hold); after the last, the next round (RIDEND: the RAM
; test again, then the tune). Nothing is
; kept between turns: each turn reads what it needs again. PACTL bit 1 = 1
; says "in the ROM phase"; S, DDRA, DDRB and PACTL/PBCTL bit 0 keep the RAM
; test's results throughout (the PIA's check gives them back). PACTL bit 4
; and PBCTL bit 4 hold a phrase's node page while it plays (RIDPGSET).
; main.asm includes this file in every ROMID bank, and so does every read
; bank's source (tools/mkrread.py): symbols and macros only.
;
; The turns (build.py's RIDTURNS: build/ridbanks.asm numbers them T_<T>):
;   XL/XE     XC0 XD8 XE0 XF0, then ANT GTI POK PIA
;   400/800   OD8 OE0 OF0, then ANT GTI POK PIA
; (XC0-XF0 must be turns 0-3: an XL/XE turn's number goes in two bits of
; Y, turn<<5, in its shared read banks: romid/logic.asm.)
;
; The banks (build.py, build/ridbanks.asm): RIDBK the first ROM-phase bank
; (DEADBK+DEADN: after the dead test's program banks, before the word
; banks) and RIDN their count; for each turn built, RIDFB_<T> its first
; bank and RIDTB_<T> its display bank. The display banks come first, then
; from RIDRB the ROM turns' read banks (tools/mkrread.py, romid/logic.asm):
; first the go bank, RIDB_GO: the first steps of all seven ROM turns
; (R8GO, RXGO), so RIDFB_<T> of each of them is this one bank and the
; turn's number, in A, says whose steps to run (its dispatch: mkrread.py's
; gosource; the bank-budget study's BB2: each turn had a bank of its own
; for them, RIDB_<T>_0); then the read banks R0, R1, ... (the ROM-loop
; task: 59 banks of unrolled reads made three), each holding several
; units: each turn's own, <T>_<i>, i from 1; the XL/XE turns' shared
; ones, no turn of their own, XSH_<i>; the machine test's, MCH_<i>, the
; first: R0's unit 0, RIDFB_MCH), a unit in bank RIDB_<unit> picked there
; by A = RIDU_<unit>; and last the speech bank, RIDSP
; (romid/rspeak.asm). Every ROM-phase bank is
; entered only at its $A003 (main.asm's phase, or a read bank's or the
; speech bank's own), by XBANK:
;   a turn's first bank      with Y = 0 and A = the turn's number (T_<T>:
;                            a register, as Y; XBANK keeps it): it works
;                            out the result r (a ROM turn's in the go bank
;                            and its read banks, ending in its display bank);
;   a turn's display bank    with Y = r, the line it shows (romtext.txt's
;                            R<T> L<r>, romidsym.asm's RT_<T>_*), and Y stays
;                            r while it shows it; or with Y = $80 + r, its
;                            phrase over: the hold (line r again, ~3 s);
;   a chip turn              its first bank is its display bank: entered
;                            with Y = 0 (A is not read: turn.asm's rid_in),
;                            it checks the chip (romid/chips.asm)
;                            and then shows line r (Y = $80 + r: its hold,
;                            no check);
;   the speech bank          with Y = a node of the turns' phrases
;                            (romid/rspeak.asm).
;   the key reader's bank    (RIDKB, romid/rkeys.asm: after the console
;                            bank; the three-ways plan's Task 5) with A = the
;                            turn's number and Y the turn's own: it comes
;                            back to that turn's display bank with Y RK_T or
;                            RK_PL (below) and A that Y.
;
;   the machine test        its first bank (RIDFB_MCH) with A = 0 (RIDGO):
;                            it ends in the machine's first turn's first
;                            bank, with Y = 0 and A = that turn's number
;                            (RID1XLT, RID1800T).
;
; The machine test (the MCH chain: build.py's RIDREAD, logic.asm's RMP1,
; RMKEY and RMC0) tells a 400/800 from an XL/XE before the first turn,
; every round. $C000 alone can't: a real 800's floating bus reads varying
; data there (not its own address), and a chip in the math socket answers
; at $C000-$DFFF (the $E000 chip there puts its ROM at $C000-$CFFF): both
; measured on Mike's 800. So it reads the $F000 chip first:
;   1. p1 and p2 (the two CRC-8s) of $F000-$F7FF are a listed XL/XE
;      image's (romid.asm's rm_x): an XL/XE, whatever $C000 reads.
;   2. Else it is a 400/800 only when $C000-$CFFF reads one of:
;      - RAM (it takes a write: a 64K upgrade);
;      - every byte its address's high byte (a floating bus that holds
;        the last byte put on it: the simulator's default);
;      - unsteady in all eight bits (a real 800's floating bus: Mike's);
;      - a listed $E000 chip's 4K, and this only when $F000-$F7FF is a
;        listed 400/800 $F000 chip's lower half (rm_8): that chip in the
;        math socket.
;   3. Anything else is an XL/XE: steady $FF (an XL/XE's bus has pull-ups:
;      it reads $FF where nothing answers), steady $00, other steady data
;      (an XL/XE's $C000 is its own chip's), or data unsteady in only some
;      bits. This holds whatever $F000-$F7FF is: an XL/XE whose 16K chip
;      holds a 400/800 OS (a "translator" ROM) has a 400/800 chip's bytes
;      there.
; $F000-$F7FF is the half a 400/800's start runs in (rev B from $F125 with
; only $F000-$F7FF and the vector; rev A also reads $E477-$E479), so a
; 400/800 that started the cartridge reads it right, and it is the clean
; half when a chip of the math socket fights the $F000 chip ($F800-$FFFF).
; No pair is in both lists (mkromid.py --check).
; Every wrong guess lands on the XL/XE side, where a machine that is not
; that listed XL/XE chip can't get a PASS: a 400/800 board whose $C000
; reads none of step 2's (an unlisted chip in the math socket, a bus that
; reads steady $FF) shows four lines, UNKNOWN or the region's own fault.
; (RMC0, logic.asm, has the $C000-$CFFF tests, how each is done with no
; RAM, and their order.)
;
; The turn list lives here: RID1XL and RID1800 (the first turn's first bank
; on each machine; RID1XLT and RID1800T its number, for A) and for every
; turn number RIDNX_<T> (the next turn's first bank; 0: the last turn, the
; next round) and RIDNT_<T> (the next turn's number, for A). To put turns
; in front of ANT, point RID1XL / RID1800 (and their numbers) at the new
; first turn and chain the new turns' RIDNX_<T> and RIDNT_<T> on to ANT's.
;
; How a turn says "next": its display bank, when its time is up (Y = r),
; speaks line r (turn.asm's rd_n: the phrase's first word, then the speech
; bank, romid/rspeak.asm, RIDSP, the rest). The phrase's last node is line
; r's own: it sends the speech bank back to the display bank with Y = $80
; + r, the hold: line r on the screen again for ~3 s (turn.asm's rid_hd).
; When that is up, the display bank sends the turn's end node, RIDD0 + T
; (RIDTD), to the speech bank, which goes on to the next turn's first bank
; with Y = 0 (rid_nx) and A = its number (rid_nt), or after the last,
; RIDEND. A key that stops a word
; starts the turns again from the first (RIDGO); one held already when the
; phrase would start skips it (rd_h: straight to the hold, no words), so a
; stuck key can't hold the turns back. The word banks (RIDWB on, RIDWN of
; them: wordbank.asm) play the words with no RAM (speak.asm: a word is
; its bank and its entry there, sent in A), and hand Y back to the show
; bank, whose spk_n sends it to the speech bank in the ROM phase.
;
; A word leaves only Y (the word player uses A and X), and a phrase must
; end knowing its turn and its line, so no two lines share a node: more
; nodes than Y holds. So the nodes are in pages (build.py's
; rid_speech_asm), a turn's phrases all in one, RIDPG, and while a phrase
; plays its page is in the PIA: PACTL bit 4 clear for RIDPG bit 0, PBCTL
; bit 4 clear for bit 1 (RIDPGSET, by turn.asm's rd_n; RIDPG0 puts both
; back: the hold's start, and the speech bank's node 1). With bits 5 and 3
; set as stage B leaves them ($38: CA2 and CB2 outputs, high: the motor
; off, the command line high), bit 4 clear makes the line a strobe: still
; high, low for one cycle only after a read of port A (CA2) or a write to
; port B (CB2). Nothing reads port A or writes port B while a phrase plays
; (a turn's looks read port A, on the kernel show, romid/rkeys.asm, and on
; the plain one: the hold puts the bits back first; so does every
; other way out of a phrase: the speech bank's node 1 and its RIDEND, and
; the show bank's sp_v). rd_n reads the page back from the PIA before it
; starts the phrase: if the bits don't hold it (no PIA: $D302 and $D303
; read the floating bus; a stuck bit), no phrase, as with a key held:
; straight to the hold, and the turns go on.

; the first turn: its first bank, and its number (for A: the go bank)
RID1XL	= RIDFB_XC0		; XL/XE
RID1XLT	= T_XC0
RID1800	= RIDFB_OD8		; 400/800
RID1800T = T_OD8

; RIDNX_<T>: after turn T, the next turn's first bank (0: the last turn,
; then RIDEND)
RIDNX_XC0 = RIDFB_XD8
RIDNX_XD8 = RIDFB_XE0
RIDNX_XE0 = RIDFB_XF0
RIDNX_XF0 = RIDFB_ANT
RIDNX_OD8 = RIDFB_OE0
RIDNX_OE0 = RIDFB_OF0
RIDNX_OF0 = RIDFB_ANT
RIDNX_ANT = RIDFB_GTI
RIDNX_GTI = RIDFB_POK
RIDNX_POK = RIDFB_PIA
RIDNX_PIA = 0			; the last

; RIDNT_<T>: after turn T, the next turn's number, as RIDNX_<T> its first
; bank (after the last, 0: not used)
RIDNT_XC0 = T_XD8
RIDNT_XD8 = T_XE0
RIDNT_XE0 = T_XF0
RIDNT_XF0 = T_ANT
RIDNT_OD8 = T_OE0
RIDNT_OE0 = T_OF0
RIDNT_OF0 = T_ANT
RIDNT_ANT = T_GTI
RIDNT_GTI = T_POK
RIDNT_POK = T_PIA
RIDNT_PIA = 0			; the last

; rid_nx RIDNXT: the turn list as a table, by turn number: the next turn's
; first bank, 0 after the last (the label on the macro's line names it;
; the speech bank's, after each turn's phrase).
.macro RIDNXT
nx_0	dta RIDNX_XC0,RIDNX_XD8,RIDNX_XE0,RIDNX_XF0
	dta RIDNX_OD8,RIDNX_OE0,RIDNX_OF0
	dta RIDNX_ANT,RIDNX_GTI,RIDNX_POK,RIDNX_PIA
	.if *-nx_0<>RIDTN
	.error "RIDNXT: one entry for each turn number"
	.endif
.endm

; rid_nt RIDNTT: the same list's turn numbers, by turn number: the next
; turn's number (the speech bank's, with rid_nx: A for the next turn's
; first bank, which for a ROM turn is the go bank).
.macro RIDNTT
nt_0	dta RIDNT_XC0,RIDNT_XD8,RIDNT_XE0,RIDNT_XF0
	dta RIDNT_OD8,RIDNT_OE0,RIDNT_OF0
	dta RIDNT_ANT,RIDNT_GTI,RIDNT_POK,RIDNT_PIA
	.if *-nt_0<>RIDTN
	.error "RIDNTT: one entry for each turn number"
	.endif
.endm

; RIDPGSET: this display bank's node page (RIDPG, build/rtext.asm) into
; the PIA, for its phrase; RIDPG0: out again (both bits set, as stage B
; left them). Bits 0-3 and 5 stay.
.macro RIDPGSET
	lda PACTL
	and #$FF-[RIDPG&1]*$10
	sta PACTL
	lda PBCTL
	and #$FF-[RIDPG&2]*8
	sta PBCTL
.endm
.macro RIDPG0
	lda PACTL
	ora #$10
	sta PACTL
	lda PBCTL
	ora #$10
	sta PBCTL
.endm

; RIDGO: the ROM phase from its first turn: PACTL bit 1 set (in the ROM
; phase), then the machine test's first bank (RIDFB_MCH: a read bank, so
; the screen off first, as RGCHK does: its display list is not there),
; with A = 0 (unit 0 there: mkrread.py) and Y = 0. The machine test goes on
; to the machine's first turn's first bank (logic.asm's RMKEY and RMC0).
; (A = 0 picks the machine test's first unit: unit 0 of its read bank.)
; The border in the OS's crumb as the machine test starts (it reads the OS
; ROM: the flow-first plan's Task 3; each turn paints its own, and its
; display bank puts the status back when its line shows: turn.asm).
; The bad-PIA round's banks (NOPIA: NOPIABK, SPKNPBK; the flow-first plan's
; Task 8) set no PIA bit (ruling F5): the flag is the PIA-good round's
; alone, the show bank's (and SPKBK's, behind its probe, and the speech
; bank's after a word a key stopped with bank 1 not proved, behind its
; probe; with it proved a turn's phrase keeps its state in R_TPG: T12-6).
; RIDGO with an argument (any: RIDGO 0) sets none either: the speech bank's
; way with its probe failing (romid/rspeak.asm: the flow-first plan's Task
; 9).
.macro RIDGO
	lda #CRUMB_OS
	sta COLBK
	.if [.not .def NOPIA] .and [:0=0]
	lda PACTL
	ora #2
	sta PACTL
	.endif
	lda #0
	sta DMACTL
	ldx #RIDFB_MCH
	ldy #0
	jmp XBANK
.endm

; GOON: a fresh press with bank 1 proved goes on to the suite (the
; flow-first plan's Task 9: a turn's, SPACE, START or a stick's right at its
; look, romid/rkeys.asm and romid/plain.asm, and a key that
; stopped a turn's word, romid/rspeak.asm's node 1): the screen off (the
; console bank has no display list), then the console bank with Y = SN_GO
; (build/ridbanks.asm: no phrase's node, build.py) and A = 0 (not CB_NP):
; its routing (conbank.asm's cb_go, call C12) asks the PIA's probe and goes
; on to the show bank (DEADBK+1) or, the PIA bad, the bad-PIA round's
; NOPIABK, Y as it came, where spk_n hands over (show.asm: main.asm's
; handover, POKEY's gate first, with RAMOK again). No ROM-phase bank has the
; hand-over (ruling R52).
.macro GOON
	lda #0
	sta DMACTL
	ldy #SN_GO
	ldx #CONBK
	jmp XBANK
.endm

; RK_T, RK_PL: Y when the turns' key reader (romid/rkeys.asm: RIDKB, one
; bank for the eleven turns; the three-ways plan's Task 5) comes back to a
; turn's display bank, with A the turn's own Y (r, the fresh bit, the hold's
; bit 7): RK_T on to the clock's look (turn.asm's rd_t), RK_PL POKEY lost
; (rs_pl, the plain show). Line 63 of a turn, with bit 6 or without: no
; turn has one (build.py's rid_lines stops the build at 63 lines), so no
; other way into a display bank brings either (a read bank's A is whatever
; its last read left: only Y can tell).
RK_T	= $3F
RK_PL	= $7F

; RIDEND: out of the ROM phase: the next round (DEADBK's phase 0,
; main.asm's round: the chips set as at the cold start, PACTL's bit 1
; cleared with them, the RAM test again; the flow-first plan's Task 2),
; then the console bank's lines and the show bank's tune from the start.
.macro RIDEND
	lda #0			; (the screen off: DEADBK's display list is its own;
	sta DMACTL		; round turns it on again)
	ldx #DEADBK
	ldy #0
	jmp XBANK
.endm
