# Specific diagnoses, and over-voltage first (short design)

Date: 2026-12-12. Branch `rom-id`. **Approved by Mike, 2026-12-12** ("yes approved"). Comes before the flow-first plan's Task 7 (after v0.16.4).

## Why

Mike, 2026-12-12, testing on the MiSTer fault core:
- "the pokey fault just says 'pokey bad' and should also show more specifically what. this is on the
  one screen report, possibly single loop too. The faults are more specific so the diagnosis should
  be too."
- "overvolt should be first and most important on screen and talking."

The checks already tell the parts of each chip apart, but every chip fault reads `<CHIP> BAD`. An
over-voltage event (the fault core's `overvolt.flt`: the PIA and GTIA out, RAM's D3 stuck in every
bank, the $E000 chip flaky) shows as several separate faults. Nothing says the first thing to do:
check the power supply before it kills more chips.

## The design

1. **Over-voltage first.**
   - **When it is flagged:** several unrelated parts are bad at once. The builder settles the exact
     rule against `overvolt.flt` (`go-overvolt-*`) and the single-fault cases, so that one fault
     alone never raises it. A PIA fault that makes RAM read bad counts as one fault, as the guide
     already warns.
   - **The verdict row (20):** `MANY FAULTS: CHECK THE POWER SUPPLY` in place of
     `DEAD TEST -- FAULT`.
   - **The words:** "check the power supply" is spoken first, before any other words, every round.
   - **In the loop with POKEY out:** this screen comes first.
   - **The guide:** a section headed "Many faults at once: check the power supply first". It covers
     measuring the supply's 5 V (the 800XL's supply is known to fail high), stopping using a bad
     supply, and the parts an over-voltage usually takes.
2. **Each chip's fault named by part:**
   - **POKEY:** not there (the bus answers instead); RANDOM stuck; timer 1 dead; timer 2 dead;
     timers 3+4 (timer 4) dead. Serial out dead can't be seen from inside the machine: the guide
     says so.
   - **ANTIC:** VCOUNT stuck; VCOUNT tops out early; the frame or line clock missing.
   - **GTIA:** not there; collisions dead.
   - **The PIA:** register select (already named); its direction registers read $FF; not there.
3. **Where the part names appear:**
   - **The one-screen report:** the chip row stays compact (`ANTIC OK  GTIA OK  POKEY BAD  PIA OK`),
     and a detail row under it names the parts, for example `POKEY BAD: RANDOM, TIMER 1`.
   - **A chip's screen in the loop** (the ROM phase's turn): its line names the part, for example
     `POKEY      BAD: TIMER 4`.
   - **The serial console** sends the same text.
   - **The words** name the part, for example "pokey random and timer one bad". The word banks grow,
     so the banks after them move; banks are free.

4. **Row 22 with bank 1 bad:**
   - Today it reads `NO RAM  SELECT=TONES  OPTION=FLASH` even when banks 2 and 3 show `OK`.
   - It means "nothing can go on without bank 1", so say that: for example
     `BANK 1 BAD: NO GO ON  SELECT=TONES`, within 40 columns.
   - Found while checking Mike's 2026-12-12 report. That report itself was a 16K setting in the core,
     not a bug.

## Calls (Claude's; Mike may change them)

- Over-voltage is inferred from a pattern of faults. The cartridge can't measure the supply's
  voltage.
- The wording, within 40 columns: Mike may reword.
- POKEY first (Mike's report), then ANTIC, GTIA and the PIA. Each chip goes out as a v0.16.N when
  done.
- The suite's own reports (test 6 and the rest) follow in the flow-first plan's suite tasks (17-21),
  not here.

## Left to the builder

- The over-voltage rule's exact form, with its checks: `overvolt.flt`'s pattern must raise it on
  both buses, and every single-fault check must not.
- Where each chip's part results are kept: stage A's results page with RAM; registers or the turn
  itself with no RAM.
- The word list and its banks.

## As built

- **D1, over-voltage first** (2026-12-12). The rule, its table and where
  it is asked: `docs/DEVELOPMENT.md`, "Over-voltage first".
  - The parts are the RAM, the OS ROM (only when a chip reads unsteady),
    GTIA, POKEY and the PIA; ANTIC counts with the RAM; with the PIA bad
    banks 2 and 3 don't count. Two or more is over-voltage.
  - Nothing is kept: with bank 1 passed it is read from stage A's
    results, with bank 1 bad from fresh probes (`P_PIAF`, `P_GTIA0`),
    each frame in the kernel's row 19.
  - The words come before the tune, not at the first pause: with GTIA or
    the PIA out on a varying bus the tune starts again and again and
    never reaches its pause. They are one word no key stops
    (`check_supply`).
  - With POKEY out the verdict has the loop's first screen, while the
    code plays; the RAM's screen follows it from the code's first pause
    (a RAM line's list has no room for the verdict too). No words there
    until the speaker can say them.
  - D2, POKEY's parts named (2026-12-12). DEVELOPMENT, "POKEY's parts
    named".
    - The parts: not there, RANDOM, timer 1, timer 2, timers 3+4 (named
      "timer 4"), stage A's `R_POKPARTS` with RAM, worked out again in
      the POKEY turn with none. RANDOM, timer 2 and timers 3+4 all dead is
      NOT THERE, the round's own out rule (`P_POKEYOUT`): never the
      timers on an XL/XE's $FF bus.
    - The text: `POKEY      BAD: RANDOM, TIMER 1`; two or three timers
      `TIMERS 1, 4` (three as `TIMER n` would take 41 columns). The words:
      "pokey random and timer one bad", "pokey timer one and four bad".
    - The detail row is row 15 (under what ANTIC and GTIA measured: rows
      13-14 were taken), shown by the kernel, sent on the console, and on
      the speaker's screen with the RAM passed (timer 4 dead plays the
      code on the speaker, which had no line for it).
    - With no RAM and timer 4 dead the speaker's round now goes on to the
      turns after the code, as with POKEY out: before, no line came.
    - With RAM the show bank speaks only the parts it can come to (its
      probes passed: RANDOM, timers 1 and 2, timer 4 alone); any other
      "pokey bad": its node table is nearly full (ten nodes left).
- **D4, row 22 with bank 1 bad** (2026-12-12). DEVELOPMENT, "Row 22 with
  bank 1 bad".
  - The line: `NO GO (BANK 1) SELECT=TONES OPTION=FLASH` (40 columns).
    The example `BANK 1 BAD: NO GO ON  SELECT=TONES` left `OPTION=FLASH`
    out, and OPTION still works with bank 1 bad: this keeps both keys, in
    the PIA's line's shape (`NO GO ON (PIA) ...`). Mike may reword it in
    `text.txt`.
  - When: S not 0 (bank 1, zero page or the stack bad) with RAM
    somewhere. `NO RAM  SELECT=TONES  OPTION=FLASH` only with every bank's
    row `NO RAM` (S, DDRB and DDRA $FF). A 16K machine with bank 1 bad
    has RAM: it reads the new line, on the turns' screens too.
