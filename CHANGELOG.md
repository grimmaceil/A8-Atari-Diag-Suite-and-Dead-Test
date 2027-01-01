# A8 Atari Diag Suite: changes

Every release, newest first. Each release file has its version in its
name, and the dead test's screen shows it at the right of its bottom line.

- **0.17** (in work; not yet released), against 0.15. Its test builds up to v0.16.42 were numbered 0.16, which was
  never released; v0.17.1 is v0.16.42's program with the new number.
  The first entry is what the dead test and the pages are now. The entries
  after it are the history of the test builds up to v0.16.30, newest first.
  Where one of them describes the dead test's screens, keys or lines, or the
  results page of the cartridge and the 32k+ tape, the first entry has taken
  its place.
  - **After v0.16.41:** the long memory test's summary in plain words: how many bits failed in `EVERY PASS` (it said `SOLID`), and
    `CHECK 5V & CONTACTS FIRST` (it said `FIX SOLID FIRST`, even with nothing solid). The guide: only the long memory test
    proves RAM good; what a bad RAM expansion looks like on the dead test.
  - **After v0.16.40:** run on the MiSTer fault core v0.10 (2026-12-31), every RAM board of both machines: named, sized and tested right.
    - **Three more RAM boards are found and tested**, in the RAM test, the long memory test and the totals. A Mosaic 64K
      RAM Select in a 400/800, 4K banks at $C000: `EXP. RAM   OK   16K`, `400/800 64K` (one bank was `BANK 4     OK   52K`,
      the others not seen). A card with its bank register at $CFFF in an XL/XE, as the MiSTer core's "RAM XL 4MB(Axlon)"
      (`XL/XE 4144K`; it was `NONE`). Newell's 4 MB in an XL/XE: all 255 extra banks (`XL/XE 4128K`; 64 were found).
    - **A good Newell 4 MB was called bad:** `MMU        BAD: OS STAYS IN` and `SELF-TEST  BAD: NOT THERE`, and so BANK 4 and
      every extra bank untested. All of its port B is the bank's, so the OS never leaves and there is no self-test: `MMU
      OK`, `SELF-TEST  NONE`; with its PB7 switch closed, `OK`. The 8K and 16K ROM tests of the tapes and the boot disk still call its OS unknown.
  - **After v0.16.39:** in the simulator only.
    - **The extra 16K of a 400's 64K upgrade is found and tested.** With no bank at $CFFF a 400/800 (not an Incognito)
      is asked once more with the register at $D7FF, Claus Buchholz's
      (<https://archive.org/details/Atari40048KUpgrade>): `EXP. RAM   OK   16K`, `400/800 64K`, or its bad bit, in the RAM test, the
      long memory test and the totals. An Atari 800 Plus 256K, whose register is there too, should show `240K`. A board
      whose select is dead can't be told from a 48K one: `NONE`.
    - The arrow in the RAM test's `S/SELECT` line was a solid block while the extra banks were counted and tested, on
      the cartridge.
    - The guide says what a bad bit means on a 400 with one set of eight RAM chips.
  - **After v0.16.38:** after Mike's run of v0.16.38 on the MiSTer fault core with "Bank select stuck" ("no error
    detected"). In the simulator only.
    - **The dead test finds a stuck bank select** on a 130XE and every bigger XL/XE board: `MMU        BAD: BANK
      SWITCH`, and so the menu before the RAM test has run. Until now only the RAM test asked, at its end. A bank
      window that never shuts reads the same. A 64K machine has no banks to select, and passes.
    - **An 800's RAM card with a dead select bit is a fault,** not a smaller card: `EXP. RAM   BAD: BANK SWITCH` on
      the RAM test, on the menu even with that test skipped, and in the long memory test, red. An Incognito with its
      extra RAM on must have its 64 banks. A plain card's highest select bit can't be told from a card of half the
      size, nor most of a bigger XL/XE board's: there the size is what to compare.
    - A 130XE with one extra bank missing was called `BAD: BANK SWITCH` when the empty bus read at random: it is
      `BANKS 5-8  BAD: BANK 7 BITS 01234567` now, as with a steady bus.
  - **After v0.16.37:** after Mike's run of v0.16.37 on the MiSTer ("MMU test should be part of deadtest but
    not cause it to halt", "OS stays in. Short test caught it"). In the simulator only.
    - **The dead test tests an XL/XE's MMU too.** `MMU` stands on line 7 of its page, under `SELF-TEST`, green
      `OK` or red with the RAM test's own texts (`BAD: OS STAYS IN`, `BAD: SELF-TEST AND RAM`, `BAD: BASIC STAYS
      IN`). It is the same test, run once more by the RAM test. It is spoken as every part is ("M M U pass", "M M
      U bad O S"), and its beep code is the fail tune alone, as in the full tests.
    - **It stops nothing.** The round goes on, and SPACE, START or a stick's right goes to the full tests as
      with any other bad part. The menu has the `MMU` line at once, before the RAM test has run, and `BANK 4`
      and the extra banks read `CAN'T TEST: MMU BAD` there.
    - **A self-test that stays in no longer makes `BANK 2` red.** It sits in bank 2's place, so what the bank's
      test read there was the ROM: `BANK 2     CAN'T TEST: MMU BAD`, grey, on the dead test, the RAM test and the
      menu, and the verdict is `FAULT: MMU`.
    - With the PIA bad the line reads `CAN'T TEST: PIA BAD`. With bank 1 bad it reads `CAN'T TEST: BANK 1 BAD`:
      the test must run in RAM (BASIC lies under the cartridge), and nothing goes on with bank 1 bad anyway.
    - `BAD: BANK SWITCH` (a 130XE's bank select) stays the RAM test's alone: it needs the count of the banks. (Not
      since: the entry above.)
    - One word more, "M M U" (the same voice), and one more word bank: the cartridge's own check counts 95
      banks. The 8K standalone dead test is as it was: it tests the RAM alone.
    - **The keyboard test counts 15 seconds down where no way out may be left** (Mike: "15 seconds count
      down"): START not readable (GTIA out, or a console key held at the start) and a stick dropped as stuck,
      or no stick read. Until now such a machine stayed in test 2 for ever, with no picture to say so (a stuck
      stick 1 with GTIA out; only a stick in port 2 got out). The screen says `NO START OR STICK: GOING ON IN
      15` and counts to 0; each second ticks like a key's click, on the TV and the console speaker (no spoken
      number: a tape or a disk has no voice, and one way serves every format). A key not pressed before starts
      the count again at 15; a held, stuck or repeated key doesn't. With no input left at all the test took
      about 4 seconds; it takes the same 15 now. Every other machine waits as before, and the other tests are
      as they were.
  - **After v0.16.36:** after Mike's run of v0.16.36 ("Short ram test did not recognize the incognito but long test
    did. The menu shows incognito"). In the simulator only.
    - **The machine and all its RAM** stand at the right of the keys on the RAM test's and test 1's screens too,
      as on the menu: `800 INCOGNITO 1072K`, `XL/XE 128K`. The test's name has moved up a line, to the right edge
      of the `HELD:` line; where the held keys' names reach it, it gives way. The short test had tested the
      Incognito's banks all along (`EXP. RAM   OK   1024K`); only the name was missing.
    - The 8k RAM tape's part 3 has the machine's name there without a size: it has no count.
  - **After v0.16.35:** after Mike's run of v0.16.35 on the MiSTer ("Nothing indicates or tests the
    incognito. the long ram test doeesn't even say how much ram it's testing"). In the simulator only.
    - **No screen has a title line.** The top line is the verdict; the bottom two are the keys, with the
      screen's name at their right edge. Every part's line is one to three higher than before, the same on
      every screen. Zero page, the stack and bank 1 share one line (`ZP OK  STACK OK  BANK 1 OK`): still
      three tests, three results, three phrases and bank 1's code.
    - **The machine and all its RAM** stand at the right of the menu's last line: `400/800 48K`,
      `XL/XE 128K`. The size is counted bank by bank, an Axlon-type card's, an Incognito's and a bigger
      XL/XE board's banks too (`800 INCOGNITO 1072K`); the count puts back every byte it turns over, and a 52K 800's
      byte at $CFFF stays its own through the RAM test and the long test.
    - **An Incognito is named** there and on the dead test's bottom line (`INCOGNITO V0.16.N`), found by
      two reads, never a write.
    - Test 1's CRC32 lines are under `BASIC`'s line now.
    - **Three lines for the RAM past bank 3**, each tested by the RAM test: `BANK 4`, the main RAM's last
      part alone (an XL/XE's RAM under the OS, `OK   64K`, never 128K; an 800's RAM at $C000 where a board
      has it, `OK   52K`); `BANKS 5-8`, Atari's own extra 64K, a 130XE's; `EXP. RAM`, every other bank: an
      Axlon-type card's and an Incognito's by $CFFF, a 256K to 1088K XL/XE board's by port B, with its size
      (`OK   1024K`) or the first bad bank and its bits (`BAD: BANK $E5 BIT 4`). An Incognito with its extra
      RAM off in its BIOS: `NONE: OFF IN SET-UP`, grey. Each extra bank gets a short write and read with its
      address in every byte; the test writes every byte of every extra bank, so a RAM disk there is lost. A
      bank that keeps nothing is no bank of an expansion; a 130XE's four dead banks are `BANKS 5-8  BAD`. With
      the picture's memory in the banks' window ($7C00, the 32k+ tape) the screen is off while a bank is in.
    - **The long memory test says how much RAM it tests and where it is**: `800 INCOGNITO 1072K: 48K +
      EXP. 1024K` under its `NOW:` line, which names the bank (`BANK 7, 3 OF 4`, `EXP. RAM BANK $E5, 38 OF
      64`). It marches every bank of an expansion too; the log's `X$E5 D4` line is such a bank's.
    - **An `MMU` line on an XL/XE**, where an 800 has its `OS $F000`: port B's bits must switch the OS, the
      self-test and BASIC (an XEGS's game) out and in with RAM beneath (`BAD: OS STAYS IN`, `BAD: OS AND
      RAM`), and Atari's four banks must be four or none (`BAD: BANK SWITCH`). With it bad, `BANK 4` and the
      extra banks read `CAN'T TEST`. A window open all the time (PB4) is `BAD: BANK
      SWITCH` too. ANTIC's own access to a bank (PB5) is not tested yet.
      FREDDIE has no register and no line; the guide says what its faults look like.
    - The boot disk's menu has the machine, the board and the total too; the 16k system tape's the machine
      or the board.
    - A fault in `EXP. RAM` or the `MMU` plays the fault's three tones alone: no beep code of its own yet.
    - The cartridge has one more bank (the extra banks' count and test, the MMU's, the test of the RAM
      under the cartridge): bank 0 had no room.
  - **After v0.16.34:** RAM expansions. In the simulator only, not yet on the MiSTer or a machine.
    - A good Axlon-type RAM card in an 800 (the MiSTer core's 4MB setting)
      no longer reads `BANK 2     BAD: NO RAM` in the dead test. Such a card also takes
      its bank number from RAM at $0FC0, which the test writes; now its bank 0
      is put back before bank 2 is written. On an Incognito the dead
      test's bank 2 is now its main RAM, not a bank of its extra RAM.
    - The long memory test runs on such a card (it stopped on a blank screen)
      and finds its bad bits, on a machine with 48K and no BASIC in.
    - Four more replacement OSes are known by name, those an Incognito and an
      Ultimate 1MB come with: AltirraOS 2.80 and 3.20, QMEG-OS 4.04, and a
      400/800 OS for the XL. The ROM map knows them too.
    - The guide has a section on upgraded machines, and no longer says that
      a bad bank always names a board.
  - **v0.16.34** (2026-12-27), after Mike's test of v0.16.33 on the MiSTer,
    where the new pages passed on a 400/800 and an XL/XE setting. Not yet
    tested by him.
    - The long memory test's keys show their arrow (it was a wrong character
      on the cartridge).
    - The menu's `MOVE` shows the stick's down and up.
    - `MOVE` (SELECT, OPTION, the stick) reaches `9=LONG RAM TEST`, between 7
      and 0, so it can be run with no keyboard, POKEY out for one (the
      cartridge, 16K or more).
    - The text's background no longer takes other colours, and keeps one,
      after the MiSTer core's pause key (right Alt, its Atari key) stopped the
      CPU a moment. While the key is held on a page with coloured lines, the
      background can still take one line's colour until it is let go.
  - **One page, one round** (v0.16.31 to v0.16.33, 2026-12-25 and 26). The dead
    test, the RAM test, test 1 and the menu were made anew, so that every
    part has one line, in the same place on each of them.
    - **The page.** Green is good, red is a fault, grey is `NONE` (this
      machine hasn't got it) or `CAN'T TEST`, with the chip that is bad beside
      it. Line 1 is the verdict: `PASS`, `FAULT:` and the part, `MANY FAULTS:
      CHECK THE POWER SUPPLY`, or on the full tests' pages `NOT ALL TESTED`.
      The dead test and the menu name a bad chip; no other page does. Which
      machine it is, is told from the OS ROM, not through the PIA.
    - **Colours.** The border is dark blue at work and red for a fault only.
      The part colours while testing and the orange flash of the held-key
      warning are gone; its three "pew" beeps stay.
    - **The dead test's round.** Every part is tested, whatever else is bad;
      then the page takes its colours at once. On a pass it says so and stays
      15 seconds. On a fault it plays the first bad part's beep code once, on
      the TV and the console speaker together, and then speaks every line,
      good or bad, on the TV and then on the speaker. Then the next round.
      There are no separate screens any more for no RAM, a bad PIA, POKEY out
      or ANTIC out.
    - **With no RAM** each line is tested, shown in its place, spoken, and the
      next one follows. (Up to v0.16.32 a 400/800 with no good bank and the
      PIA out kept going back to bank 1: its empty bus passed for a stick.)
    - **The RAM:** every bad bit is shown, not only the lowest; the voice names
      up to three, or four when they are 0 to 3 or 4 to 7. Banks 2 and 3
      are tested with the PIA bad too. A 16K or 32K machine's missing banks
      are `NONE`; half a bank is `OK   8K`, an 8K machine's bank 1 and a 24K
      400/800's bank 2. (Up to v0.16.32 a 24K machine's bank 2 was `NONE`, and
      a bad chip in it passed the dead test.) A bank that passes once and
      fails once is `UNSTABLE`.
    - **The OS:** each chip by its name with RAM and without, or not there,
      unstable, a stuck bit, swapped, of the wrong set, or unknown. On an
      XL/XE a fault in one half says which, as a 1200XL has a chip for each.
      The self-test has its own line, `NONE` with an OS that has none. A known
      replacement OS is `OK` with its name, no longer a fault. With the PIA
      bad an OS that reads right is still `OK`. The checksums are on test 1's
      page alone.
    - **Chips by their parts:** the PIA (not there, a register select, its
      registers, unstable), ANTIC, GTIA (not there, the PAL flag, collisions)
      and POKEY (random numbers, each timer).
    - **Keys in the dead test.** SPACE, START or a stick's right goes on at any
      moment, also when pressed during the tests or a word, unless bank 1,
      zero page or the stack is bad: then the page says so. T, SELECT or down,
      and F, OPTION or up, both play the code and the words from the start
      (F turned the screen off while held before). The bottom lines always
      name all three ways. With GTIA out it no longer goes on by itself after
      three plays: press SPACE or push a stick right. With no way left it goes
      on after one round, as before.
    - **The words** keep their speed with ANTIC out (they were a chirp).
    - **The serial log** is the page, once a round, or a line at a time with
      no RAM.
    - **The full tests** start from the dead test's results, and the menu
      shows them. The RAM test's page speaks of the RAM alone; a bank found
      bad once stays bad on the cartridge; it goes to the menu with `NOT ALL
      TESTED` when it was skipped or couldn't reach the RAM under the OS. The
      cartridge checks its chips again on every way to the menu, and a bad one
      makes the end a fault, with its code.
    - **The menu is the results page** on the cartridge and the 32k+ tape. Line
      8, the results page and the final page are gone from both. The other
      results stay through the RAM test and the long memory test; a test run
      again and left with X keeps the result it had. The end of the tests is
      the menu with its sound, once. With no picture a press at the end runs
      everything again. The boot disk and the 16k system tape keep their menu
      and results page, with a line `BAD CHIPS` for the chips.
    - **Test 1's page** has the OS, BASIC, the cartridge or tape and their
      checksums. Its count of the cartridge's banks covers every bank in use,
      the words and the long memory test's too: about 21 seconds (it was 10).
      S, SELECT or left skips it; hold SELECT or left until the bank ends.
    - **Fixed:** a press made as a result's page came up could be lost; the
      long memory test could say `ALL PASSED` over RAM it couldn't test.
    - Tests 2 to 7, the 8K and 16K tapes and the boot disk keep their old
      screens for now, but for the RAM test's page where 16K or more runs it.
      The 8K dead test on its own (`diag-deadtest`) is unchanged.
  - **Every prompt takes three ways: one key, one console key, one stick
    direction** (the three-ways plan, Tasks 2-9, after Mike's ruling of
    2026-12-19: "Every prompt will need 3 options"; deployed as v0.16.29
    on 2026-12-21, after one bench pass for all of it and the whole-branch
    review). The entries below are its parts, newest first.
    - **After the whole-branch review** (2026-12-21, the fix wave; in
      v0.16.29):
      - A key, console key or stick still down eight seconds after its
        press was taken gets the friendly warning (orange, three pews), is
        ignored from then on (that key's group or that stick alone) and is
        named on the RAM test's row 21; the other
        ways still answer, and tests 2, 3 and 4 still find it. Before, the
        wait for its release never ended: a key that stuck, or a chip that
        died, in the middle of a run stopped everything.
      - START, SELECT and OPTION all down together, and a stick's left
        with its right or up with its down, are no press: that is GTIA or
        the PIA gone, not a hand (a chip lost during the RAM test skipped
        it and then hung the run).
      - The dead test looks at SELECT and OPTION as held too (it looked at
        START alone: a stuck SELECT or OPTION took "the code again" or
        "screen off" from every way, with no word of it): the warning, row
        13 `HELD: SELECT` or `OPTION`, and the other ways answer.
      - A fire button held is warned of and named, and costs no other key
        (START, SELECT and OPTION were ignored with it, though fire answers
        no prompt); the joystick test reads the fire buttons wherever GTIA
        answers, so a stuck one always fails it (it could pass).
      - The dead test with POKEY out and no way left to go on (START held
        or GTIA out, and no stick to read) goes on to the full diagnostic
        by itself after one play; it came round for ever.
      - A disk or tape error with SPACE stuck down reads again by itself;
        it waited for SPACE to be let go, for ever.
      - The long memory test (`diag-16k-memtest`, the cartridge's line 9,
        the boot disk's) with a bad bit in the page it keeps its own
        counts in stops red with the low tone on and off; it hung silent.
      - Three 8k tapes are two records (5 s) longer: `diag-8k-01-ram`,
        `diag-8k-02-rom` and `diag-8k-memtest`, their first part.
      - The full diagnostic's bottom rows keep naming all three ways (row
        21's `HELD:` says what is ignored); only the dead test's rows name
        just the ways read now.
    - Every function of every prompt, in the dead test, the suite, the
      menu and every format, answers to exactly three inputs, one per
      chip: SPACE, START or right goes on; Y, START or right is yes; N,
      SELECT or down no; T, SELECT or down the tones (the dead test: the
      code again, or with bank 1 not proved the next round); F, OPTION or
      up the flashes (the dead test: the screen off while held); R, START
      or right re-tests at an end; SELECT and OPTION, down and up move
      the menu, a digit runs its line; S, SELECT or left skips (X in test
      3). Each is read only once its chip answers. Fire, other keys and
      the paddles act on no prompt (fire is still tested and looked at as
      held). One table, the spec's, is the guide's Keys section.
    - Either stick answers, each port with its own held check: a held or
      worn stick is dropped alone and the other port's still answers.
    - The dead test hands its input status (each group trusted or not,
      held or not) to the suite, which never reads an input the dead test
      found bad or held; with bank 1 proved it reaches the suite with any
      chip out (POKEY, GTIA, the PIA, ANTIC, or two of them), and the
      suite says `NOT TESTED (PART)` for what the missing chip holds.
    - Every tape and disk runs the same input test as it starts (the
      chips' probes, the held sample, both sticks); the 8k tapes but the
      sound one load in two parts to have the room, the boot disk has a
      13th piece, the cartridge's long memory test a second bank.
    - The bottom rows name the ways (`SPACE/START/→=GO ON`,
      `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`, at most two rows of 40
      columns: `deadtest.py --static` checks every one); the dead test's
      name only the ways read right now. Their wording is Mike's to rule.
    - Where three can't be (the spec's list, and the guide's): the input
      under test; the 8K RAM tape's one screen with four functions; the
      dead test's words; no RAM (nothing goes on); POKEY out (no
      keyboard); the standalone's one fixed row and lighter gates; the
      boot disk's first load and the disk set's two-program disks, which
      read SPACE, START and right as they are.
    - The checks: one per prompt, function and way, each chip out alone
      and in pairs, and a held input on every input (`tools/controls.py`,
      generated into the three suites), leaving out the combinations
      where the machine can never run (the fault scout's list).
  - **The 8k tapes and their disks take the three ways, each in two
    parts** (the three-ways plan's Task 8, v0.16.29).
    - `diag-8k-01-ram`, `diag-8k-02-rom`, `diag-8k-03-input`,
      `diag-8k-04-ports`, `diag-8k-06-video` and `diag-8k-memtest` (tape
      and disk) read every prompt by the three ways now, each way only
      while its chip answers, a key, button or stick held at the start
      dropped (three pews, orange): SPACE, START or a stick's right goes
      on; Y/START/right and N/SELECT/down answer; T, SELECT or down the
      tones; F, OPTION or up the flashes; at a tape's end R, START or
      right runs it again; either port's stick; fire and other keys do
      nothing. Up to v0.16.28 they read as 0.16.26 did (any key went on,
      fire was START, no stick left or right, nothing asked of the chips:
      a key held from switch-on or a 400/800 with GTIA out stopped them).
      Their tests say `NOT TESTED` with their part out, as everywhere.
    - 8K doesn't hold a tape's test with all that, so each of the six
      loads in two parts: a start part (the chirp, low RAM, the check of
      the keys, a screen with the tape's name, `PART 1`, `HELD:` and `PART
      2 FOLLOWS`), which then loads the test itself over it
      (`LOADING...`). Both are in the tape's one file; 75 to 85 seconds
      more of tape each (about 3 minutes; the sound tape is unchanged). The second
      part checks the keys again as it starts. New files:
      `diag-8k-02-rom-part2.cas` and so on, the second parts alone, for
      when one didn't load (they load only after part 1: booted by
      itself one plays the bad load's code, red). The disks load the same
      two parts in a few seconds.
    - A second part that won't read: red, a low tone and `TAPE ERROR.
      SPACE/START/→=AGAIN` (`DISK ERROR.` on a disk): put the part in
      again and press one of the three; with none of them left it tries
      again by itself.
    - `diag-8k-01-ram`: its 16K part (the RAM under the tape, an XL/XE's
      extras) is now part 3, its file `diag-8k-01-ram-part3.cas` (was
      `-part2`), loaded the same way when you go on from the first
      result, with the same message if it won't read (was: `STAGE 2: NOT
      ON TAPE` or `ERROR` on the result screen). The first result on 16K
      and up is the one screen with four functions: `SPACE/START/→=GO ON
      R/OPTION/←=RETEST`, `T/SELECT/↓=TONES  F/↑=FLASH`; on 8K
      `R/START/→=RETEST` and the 16K line (`PART 3: 16K ONLY. NEXT:
      DIAG-8K-02-ROM`) on row 18. Its part 3's summary takes the three
      ways too.
    - `diag-8k-memtest`: SPACE, START or a stick's right ends it after
      the pass (was: any key, any console key or fire), and it has the
      check of the keys at its start (it had none). Fixed: R at its end
      played a bad load's code (one long beep and the closer) for good:
      the test starts again now.
    - Fixed on `diag-8k-03-input`: a key tapped before test 3's speaker
      question no longer answers it.
    - Inside: `src/common/part1.asm` (the start part, one source),
      `low.asm` (a block it leaves at $0480-$07FF: the next part's loader
      and the start test, which every part calls), the programs built with
      `PART2` (no boot of their own, the BSS page fixed at $1B00); a later
      part checks its own sum (`dsum`); `loader.asm` is gone. No image is
      `NOINOK` or `FIREONLY` any more, and the raw readers' source is
      removed with the switch (`stuck.asm` too). The other tapes, the boot disk and
      the cartridge are byte for byte as before.
  - **The boot disk takes the three ways in every part** (the three-ways
    plan's Task 7, v0.16.29).
    - A key or button held from switch-on never stops it: up to v0.16.28
      the boot disk stopped for good at test 1's result with a key, START
      or SELECT held (and on a 400/800 with GTIA out), right after its RAM
      test had said `HELD:` and dropped it. Test 1's result now takes the
      three ways like every other result: SPACE, START or a stick's right
      goes on, T, SELECT or down the tones, F, OPTION or up the flashes,
      each only while its chip answers. It loads as a part of its own after
      the test (`LOADING...` under test 1's page, a few seconds more in
      every run of test 1), and plays the newer codes (the marker, two
      long beeps, the item's number), as the final result did.
    - An 8K machine: the RAM test starts with the input test every other
      start has (the chips asked, the held inputs sampled, `HELD:` on row
      21: the menu did that before, after the RAM test), S, SELECT or a
      stick's left skips it (a tap after its screen showed was not taken
      before; S held from switch-on is a key held now, not the skip), and
      its summary takes the three ways (`SPACE/START/→=GO ON OR WAIT 3
      CODES`, `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`), with the newer
      codes. The summary is a part of its own, loaded after the test (a
      few seconds).
    - A sector that won't read: SPACE, START or a stick's right reads it
      again (`DISK ERROR. SPACE/START/→=AGAIN`), either port's stick, each
      only while its chip answers and unless held at switch-on; fire and
      the other keys do nothing (before: any key, START or fire, no stick).
      With none of the three left it reads the sector again by itself
      within about 4 s (before: it waited for good).
      The disk set's two-program disks (sound, memory test) take the same
      three, read as they are.
    - The ROM test's part has room again: its test 1 paints the OS's crumb
      while it reads, its loader plays the sector tone on the speaker too
      and checks port B before it writes it (as does the 8K machine's RAM
      test's).
    - Inside: 13 pieces (SUM8, RAM8's summary), 524 of 720 sectors (502);
      test 1's result in the CONSOLE piece (`XREQ` 10); the loader keeps
      its sector and buffer in the OS's control block, its retry's
      masks at $03C0-$03C3 (the OS's printer buffer, which no piece loads
      over), made once by the start test; no piece of
      the boot disk is `NOINOK`. The tapes, the cartridge and the
      standalone are byte for byte as before.
  - **The cartridge's long memory test and the 8K standalone dead test
    take the three ways** (the three-ways plan's Task 6, v0.16.29).
    - The cartridge's long memory test (menu line 9): SPACE, START or a
      stick's right ends it after the pass in progress, and at its summary
      goes back to the menu; T, SELECT or down the tones; F, OPTION or up
      the flashes; either port's stick; each way read only while its chip
      answers, a key or button held at its start dropped (before: any key,
      any console key, fire or stick 1's up or down stopped it, with no
      chip asked; its summary took `T=TONES  ANY OTHER KEY=MENU`). Its
      bottom row says `SPACE/START/→: END AFTER PASS`.
    - It keeps the dead test's finding: a key or stick the dead test found
      held or bad is not read in the long test either, and is still
      ignored back at the menu (before, coming back from it every key was
      trusted afresh).
    - At a pass's result (every image that takes the three ways), T,
      SELECT or down in the 2 s after the charge plays it again at once
      (before, 5 s later; at the long memory test's summary those 5 s
      were silent).
    - `ENDING AFTER PASS` no longer leaves `AFTER PASS` a second time on
      its row (the 16k tape's, the boot disk's and the cartridge's long
      test; there since the row's three ways).
    - The 8K standalone dead test, on a fault: T, SELECT or a stick's down
      plays the code again; F, OPTION or up turns the screen off while
      held; either port's stick; a held one acts once (a SELECT held or
      stuck restarted the code every frame before). The console keys are
      read only while GTIA's port answers, the keyboard while POKEY's
      status reads its own, the sticks while the PIA's control register
      reads back (not the cartridge's full PIA probe: no room in 8K). No
      other input acts. Its row 22 says `T/SELECT/↓=TONES
      F/OPTION/↑=FLASH` (it said `ANY KEY=GO ON SELECT=TONES OPTION=FLASH`,
      and nothing goes on there). One row whatever answers: it has no room
      for a row a set of ways. A pass still reads no key.
    - Inside: the long test's image is 35 pages (31), two cartridge banks,
      so every bank after it is one further on (by its label; test 1's
      self-check counts the same 50); 45 banks free. The suite's input
      status crosses the long test in low RAM ($07FD). The standalone's
      image changed on purpose (its md5 pin re-based): the arrows after
      its font, its tune's tables moved after them, v0.15's unused
      `OTHER CHIPS NEED RAM` line out.
  - **The dead test's lines one at a time take the three ways too** (the
    three-ways plan's Task 5, v0.16.29; the
    8 Mbit cartridge: the ROM phase's turns, on the full screen and on the
    plain one).
    - While a line is on the screen: SPACE, START or a stick's right goes on
      to the suite with bank 1 good (never without it); T, SELECT or down
      starts the next round; F, OPTION or up turns the screen off while
      held; either port's stick; each way only when its chip answers at
      that look. No other input acts (before: any key, START or fire went
      on; no key did the other two).
    - On the plain screen (ANTIC's frame clock or POKEY's timer failing) a
      line takes the same three ways, and with the RAM good it goes on too
      (before: SELECT and OPTION alone, and nothing went on from there). It
      looks every 0.38 s, so a tap is enough. It now asks the PIA's probe
      and reads the sticks (its old rule, nothing written to the PIA, gave
      way to the standard probe: for Mike's list).
    - With POKEY out and the RAM good the lines after the code take START
      or right (go on), SELECT or down (the next round) and OPTION or up
      (before, they read nothing and said `POKEY OUT: NO KEYS, IT LOOPS BY
      ITSELF`; a press went on only between the code's beeps). The keyboard
      is still never read. With bank 1 bad too they read nothing, as before,
      and say so.
    - Rows 22 and 23 of a line's screen name the ways read right now, as the
      results' rows do (ruling T4-2): `SPACE/START/→=GO ON` over
      `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`; with no RAM `NO RAM` or `NO GO
      (BANK 1)` over the second; a group whose chip doesn't answer, or held
      at the round's start, is not named. The plain screen names them the
      same way, under its line: the set of ways is picked each time the
      line comes up (`NO GO (BANK 1)` over the second row with bank 1 bad;
      with POKEY out and the RAM good `POKEY OUT: START/→=GO ON` over
      `SELECT/↓=TONES  OPTION/↑=FLASH`).
    - Inside: the lines' key reader left their 11 display banks for one bank
      of its own (`RIDKB`, `src/deadtest/romid/rkeys.asm`), entered after
      each frame's last row; the plain banks look in a loop (one copy of
      the look, not twelve) and hold a display list for every line and set
      of ways (18), so they are 21 banks now, not 7. Fifteen banks more in
      the cartridge: test 1's self-check counts 50 (35), about 3.5 s
      longer; 46 banks are free. A line's times are as they were (the hold
      3.03 s, measured against the build before; the plain one's looks add
      1.5 ms each, 8 ms on an XL/XE with POKEY out: 0.1 s a line).
  - **The dead test's prompts take one key, one console key and one stick
    way each** (the three-ways plan's Task 4, v0.16.29; the 8 Mbit
    cartridge).
    - Its results (a pass's hold, a fault's, the speaker's round with POKEY
      out or a part of it bad, the bad-PIA round's): go on SPACE/START/a
      stick's right, the code again T/SELECT/down (the next round with bank
      1 not proved), the screen off while held F/OPTION/up, either port's
      stick, each way only when its chip answers. No other input acts: any
      other key, a fire button and the stick's left do nothing (before, any
      key and fire went on, and left or right only as the last resort).
      Not yet: its lines one at a time after a fault with no RAM (Task 5)
      and the 8K standalone (Task 6: its file is byte for byte the same).
    - Rows 22 and 23 name the three ways (`SPACE/START/→=GO ON`,
      `T/SELECT/↓=TONES  F/OPTION/↑=FLASH`), and only the ways read right
      now (ruling T4-2): a group whose chip doesn't answer, or held, is not
      named (GTIA's port failing: `SPACE/→=GO ON  T/↓=TONES  F/↑=FLASH`; a
      key held: `START/→=GO ON` over `SELECT/↓=TONES  OPTION/↑=FLASH`; the
      bad-PIA round: no stick), on the speaker's round's results page too.
      `HELD:` says `STK1` and `STK2`, as the suite's row.
    - A tap is enough in the speaker's round: with bank 1 good the keys are
      looked at through every beep and gap, not once a beep (a 0.5 s tap
      inside the 1.2 s closer was lost; ruling T2-4), and a tap in the
      round's first beep counts.
    - A key, START or a stick tapped while the dead test starts is no
      longer taken for a stuck one (ruling T2c-2: held is down at two looks
      1.1 s apart; before, a tap that fell on the one look cost its group
      for the whole session, in the suite too). A round with an input held
      is 1.1 s longer.
    - START or a stick's right between a fault's spoken words goes on
      during the console speaker's turn too (before, only between the words
      on the TV's sound); a key that stops a word goes on only if it is
      SPACE.
    - A stick's right is a way on in every round, so with a key and START
      both stuck and the PIA good the dead test waits for a stick (plug
      one into either port) instead of going on by itself after one play;
      it still goes on by itself with no way left at all (the PIA bad or
      both sticks held too) and after three plays with GTIA out.
    - No floor crossed: show bank 479 B free (659; five of its rows'
      lines sit after its font), SPKBK 1,041 (1,522; two pieces moved,
      byte for byte, into the room between its tone blocks), the console
      bank 2,201 (2,016: the results page's keys rows are written by new
      code in the speaker's second bank).
  - **The suite's prompts take one key, one console key and one stick way
    each** (the three-ways plan's Task 3, v0.16.29; Mike, 2026-12-19:
    "Every prompt will need 3 options ... Only map one key, one console
    key and one joy for each function").
    - Every prompt of the suite and the menu, in the images with the room
      (the cartridge's banks 0-2, test 2's and test 7's; the 16K and 32k+
      tapes, `diag-8k-05-sound`, `diag-controls`, `diag-16k-memtest`; the
      boot disk's pieces but its 8K RAM test and its ROM test's): go on
      SPACE/START/right, yes Y/START/right, no N/SELECT/down, tones
      T/SELECT/down, flash F/OPTION/up, re-test at an end R/START/right,
      the menu SELECT/OPTION/down/up with its number keys, skip S (X in
      test 3)/SELECT/left. One reader (`report.asm`'s `rdfn`), each way
      only while its chip answers, either stick by its own held bit. No
      other input acts: not "any key", not fire, not left where it isn't a
      skip. The tests' own endings: test 2 START or right, test 3 SPACE or
      right (X or left skips), tests 4 and 5 SPACE or START.
    - A short tap counts as the prompt shows and while a sound plays: a
      tap of any of the three ways inside a beep code's notes and gaps (ruling
      T3-1: before, START alone), the console speaker's tone in test 3 or a
      "hello" in test 6 is kept and taken at the next pause; the menu and the
      questions wait for the last press to be let go before they show, not
      after. Every suite tone and gap about 0.8% longer (the look).
    - A key group the dead test found held, let go since, no longer makes
      tests 2, 5 (or 3) `NOT TESTED`: its chip answered.
    - Every hint row names its three ways (two rows at most, the stick's
      arrows from the font: `SPACE/START/→=GO ON`, `T/SELECT/↓=TONES
      F/OPTION/↑=FLASH`); a tape's last screen puts what to load next on
      row 21 and the re-test's ways under it.
    - GTIA out is no picture (ruling T2c-1: GTIA makes the video signal), as
      ANTIC out: no menu, the tests in order, test 7 `NOT TESTED (GTIA)`;
      the cartridge's chip check then calls GTIA bad by its console port.
    - Rooms (bytes free, before -> after): bank 0 54 -> 26 before its font
      and 40 -> 1 after it (its RAM test's three strings moved after the
      font); bank 1 525 -> 403; bank 2 1130 -> 1094; test 7's bank 2193 ->
      2165; test 2's 613 -> 554; `diag-8k-05-sound` 161 -> 43;
      `diag-16k-02-system` 326 -> 314; `-03-hello` 3903 -> 3824;
      `diag-controls` 6611 -> 6452; the 32k+ tape's system part 11477 ->
      11515; the boot disk's MENU 401 -> 342, RESULTS 113 -> 137 (no test
      code there now: it runs the final alone), INPUT 491 -> 422, CONSOLE
      1029 -> 955, PORTS 598 -> 482, SOUND 644 -> 632, VIDEO 58 -> 9;
      `diag-16k-01-ram`, `-16k-memtest` and the disk's MEM a page longer.
      The 8K tapes, the boot disk's RAM8 and ROM pieces and the cartridge's
      memory test unchanged (their old reads: the plan's Tasks 6-8).
    - Checks: the generated `3w-S*` (tools/controls.py) for these images;
      `3w-both`; the GTIA-out walks become the no-picture judge
      (`3w-out-gtia`: the tests in order to the results page, an out part's
      never run, by a peek); the dead test's chip-out checks with ANTIC or
      GTIA out ask the results page and every present part's tests;
      `3w-latch-skip-s`, `-space-t1` (a key latched before a result, S
      skipping test 1's count or SPACE in a test, doesn't block it: each
      result clears POKEY's key latch as it arms), `-held-t` (nor one
      latched while START was held as it armed: a pause not yet armed arms
      again at each look). The long memory test's stop arms after a START
      held through a pass's tone is let go. The simulator keeps a
      latched key or BREAK until its IRQEN bit is written 0, as POKEY does
      (a 1 over a 1 had let it go).
  - **The dead test reaches the suite with any chip out but bank 1** (the
    three-ways plan's Task 2c, v0.16.29; Mike,
    2026-12-19: "Hopefully we can go to diag suite with any of the chips out
    except bank 1 ram of course").
    - With bank 1 of the RAM good the 8 Mbit's dead test already went on to
      the suite with POKEY, GTIA, the PIA or ANTIC out, and with any two of
      them (START, fire or the stick with POKEY out; a key, or by itself,
      with GTIA out; a key, START or fire with the PIA out; the inputs the
      other chips leave for a pair), and the suite says `NOT TESTED (PART)`
      for each test whose chip is out; with bank 1 bad it loops. The guide
      says so in one place.
    - ANTIC out on a 400/800 or a 130XE: their floating bus passed the
      suite's picture check, so it drew its menu, unseen, and ran test 7
      with no picture. The cartridge's chip check now tells the bus from
      ANTIC (a line count above any frame's top): no menu, the tests in
      order, test 7 `NOT TESTED (NO PICTURE)`, as on an XL/XE. Test 2's bank
      482 -> 471 bytes free; every tape and disk unchanged.
    - Checks: `3w-out-<chip>` and `-<chip>-<chip>` (ANTIC added, every pair of
      the four, both buses): the hand-over, then the suite's menu with its
      `NOT TESTED` lines, or with ANTIC out test 2 over and no test of a
      missing chip run (the tests-run bits); `3w-out-<chip>-noram`: the loop.
      24 checks (12 before, which asked the results page).
  - **The dead test hands its input status to the suite; each stick on its
    own; the same input test at every tape's and disk's start** (the
    three-ways plan's Task 2b, v0.16.29; Mike,
    2026-12-19: "the dead test needs to hand off to the diag suite the
    input status and the diag able to ignore bad inputs"; "joy 1 could be
    worn out ... reading joy 2 seems like a good compromise"; "disk and
    cassette could employ a similar test at the beginning of each tape and
    the start of the disk version").
    - The dead test's sample of the held inputs now also keeps, per group
      (the keyboard, the console keys and fire, stick 1, stick 2), trusted
      or held, in one byte of bank 1's page (`INSTAT`). The cartridge's
      suite starts from it, ANDed with its own probes: an input the dead
      test found held or on a chip that didn't answer is never read by the
      suite, even if let go since.
    - Each joystick port by itself: a stick held (or worn: making and
      breaking) at the start is dropped alone and the other port's is
      still read. The dead test's row 13 says `STICK2` for port 2's;
      before, the suite dropped both sticks for one, and the dead test
      never looked at port 2.
    - Held is now "down at any look" (rulings T2b-1, T2b-3): the suite
      first waits, up to 2 s, for every input to be up (the key that left
      the dead test), then looks 32 times in an eighth of a second (before:
      held only if down for the whole 2 s); the dead test looks 256 times at
      each round's start. A stuck input is still down after the wait; a
      worn contact is caught whatever it reads first. Every start is 0.13 s
      longer, every dead-test round 19 ms.
    - Every group the dead test dropped is named on the suite's `HELD:`
      row and warned of (the pews), let go since or not (ruling T2b-2):
      `KEY`, `STK1`, `STK2` (the sticks: the row fits its 40 columns with
      every group held), and `START/FIRE` for the console's.
    - Every tape and disk that reads its inputs by their chips (all but
      the 8K images named under Keys in the guide, the boot disk's RAM8
      and ROM pieces and the cartridge's long memory test: no room yet)
      now starts with the same input test: the three chips asked (the
      keyboard's POKEY too, by its timer 2: before, it was trusted for
      having loaded the program), then every input looked at.
    - R at the long memory test's end, and the RAM test again from the
      cartridge's menu, keep the status; back from the cartridge's long
      memory test the suite looks afresh (that test's image lies over the
      byte). Rooms: the cartridge's bank 0 96 -> 54 bytes before its font,
      bank 1 541 -> 525, bank 2 1,146 -> 1,130, test 2's 612 -> 482, test
      7's 2,209 -> 2,193, SPKBK2 1,978 -> 1,882; each tape and disk image
      with the start test one page longer (a tape about 5 s; the boot disk
      6 sectors).
    - Checks: `3w-handoff-key`, `-con`, `-stick1`, `-stick2`, `-again`,
      `-memback`; `3w-start-<image>` and `-gtiaout` for 11 images;
      `3w-worn-stick1`, `3w-worn-stick1-held` (the period pinned, 4 ms:
      open at the old first look in all three formats),
      `3w-start-16kmem-retest` (R keeps the status), `3w-handoff-lean-key`,
      `-con` (the go-on press held a second: its group trusted),
      `3w-start-32k-allheld` (the row with every group held);
      `st-noin-nopic` holds both sticks now (one alone leaves the other to
      press); `mem-*-retest` reads $40-$CD.
  - **With POKEY out, START, fire or the stick goes on; the keyboard is
    ignored** (branch `romloop`, task POG, built after v0.16.28, first
    deployed in v0.16.29: Mike, 2026-12-19, ruling F14-2: "with pokey out
    the floating buss makes the keyboard go crazy and can't go forward
    without checking that"). Since v0.16.2 (F14) a POKEY-out round read
    no input at all and never went on. Now only the keyboard is never
    read (POKEY's registers read the empty bus: keys at random); the
    inputs on other chips are:
    - With bank 1 of the RAM good, START or a fire button (GTIA's, checked
      first) or the stick left or right (the PIA's, checked first) goes on
      to the full diagnostic while the code beeps on the speaker; the
      results page's bottom row says `START=GO ON  SELECT=TONES
      OPTION=FLASH`, and the stick's down and up are SELECT and OPTION. The
      diagnostic runs with POKEY out (tests 2 and 5 `NOT TESTED (POKEY)`).
    - START, fire or the stick held from switch-on is warned of (orange,
      the pews) and shown (`HELD: ...`), and dropped, as with POKEY there.
    - The ROM and chip lines after the code (the turns) still read nothing;
      with no RAM, or with GTIA's port and the PIA out too, it loops by
      itself as before. A bad PIA as well: START or fire, no stick.
    - The hand-over's POKEY gate went (every key read asks POKEY's own
      probes at that look). Rooms: the show bank, SPKBK, NOPIABK and
      SPKNPBK about 270 bytes more each (the gate's probe out).
    - Checks: `pog-start`, `-fire`, `-left`, `-right` (and `-xl`),
      `pog-held`, `-left`, `in-last` (now: GTIA out too, the stick goes
      on), `pog-float-*` (the keyboard's empty bus: never on, never held),
      `pog-nogtia-noise-*`, `pog-none`, `pog-noram` (the loop),
      `pog-suite-*` (the suite after it), `pk-out-start` (a press in a turn:
      nothing); `pk-out*`, `ov-pokeyout-*`, `spk-nopokey-ram` take the
      results page's new row; `--static`'s `static_handover` (no gate).
  - **Each phrase on POKEY, then again on the console speaker, never both
    at once** (v0.16.28, branch `romloop`; Mike, 2026-12-18, after v0.16.27
    on the MiSTer: "it sounds rough", then "pokey only no console by
    default" and each output "alternating"). Since v0.16.20 every word
    played on POKEY's voice and the console speaker together; where the two
    are mixed (an XL/XE's TV sound, the MiSTer) the speaker's one-bit copy
    sat on top of POKEY's voice, on the MiSTer in opposite phase and about
    3.5 of POKEY's 16 levels tall: the roughness. Now:
    - Every phrase plays on POKEY's voice, the speaker still, then the same
      words on the console speaker, POKEY still: the fault's phrase, each
      line of the no-RAM turns, "dead test pass", "check the power supply"
      (still first, before the tune), the bad-PIA round's.
    - The delays are as they were, after both: a round with no RAM is about
      8.7 s longer on a 400/800 (58.7 s), 9.6 s on an XL/XE (67.7 s); a RAM
      fault's round its phrase longer (bank 2's bit: 21.8 s, was 19.5); the
      pass keeps its 15 s (its hold's four parts 0.3 s shorter each: the
      results on the screen 12.5 s of them).
    - With POKEY out each word on POKEY is skipped as it starts (the out
      rule asked there), so the speaker speaks alone, as before. A POKEY
      that answers every check but makes no sound can't be told: its pass
      is a silence as long as the phrase, then the speaker's.
    - `build.py --nospkwords` went (one path). The words fill 28 banks
      (22): each page has a loop for each output. 61 banks free. Bank moves
      for room: `sh_ovn`'s POKEY timer probe to `SPKBK2` (the show bank),
      a turn's display-list reset at its end to the speech bank (the XL/XE
      display banks).
    - Checks: `po-noram`, `-xl`, `po-fault`, `po-pass`, `po-nopia`,
      `po-nopia-noram`, `po-ov` (new), `wd-spk`, `-xl`, `wd-spk-quiet`,
      `wd-nopokey*`, `ov-pokeyout-*` (each phrase on POKEY, then on the
      speaker), `--words` (both passes and POKEY out); `show-pass` (12.5 s
      on the screen), `wd-start-noskip`, `wd-key-stops`, `wd-fire-noskip`
      (the first turn's word 1.47 s later). Previews:
      `word-previews/mix/` (not in git).
  - **The ROM phase reads each ROM page in a loop: 56 cartridge banks
    free** (branch `romloop`, v0.16.27; Mike: "It's a
    lookup table!"). The no-RAM ROM phase read every OS ROM byte with
    three instructions of its own, 59 banks of them; it reads each 256-byte
    page in a loop now, three banks for every turn. Every line, every word
    and every chip it names are as they were (the same CRC-8s: the loop
    works them out bit by bit, which gives the tables' values for every
    byte). It takes longer: each XL/XE ROM line comes about 0.6 s later
    than before (the screen off while it reads), a 400/800's 0.1-0.35 s.
    Test 1's own check of the cartridge counts 35 banks (91 before), about
    8 s. 67 banks are free (11 before).
  - **The tapes and disks read a key only after its chip answers, where
    they have room** (v0.16.27; the flow-first plan's Task 19: review I10,
    Tasks 17 and 18 carried to them). As each program starts it asks GTIA's
    console port and the PIA (POKEY loaded it: its keyboard counts), then
    looks for a key or button held (the same pews and orange flashes, and
    `HELD:` on the RAM test's screen), and from then on:
    - With GTIA out the console keys and fire are left alone: the 32k+
      tape's and the boot disk's RAM summary goes on by itself again (a
      400/800's bus read START held: the run stopped there for good), and
      test 3 says `NOT TESTED (GTIA)` (it passed on that bus). A START held
      from power-on no longer stops a run.
    - Every test as on the cartridge (v0.16.26): `NOT TESTED (PART)` with
      the notice, each wait ended by an input the fault leaves, test 6's
      timer 4 (item 8), test 7 `NOT TESTED (NO PICTURE)`.
    - With no frame clock every tape and disk counts a frame by the
      processor: tests 2-6 run, never `NO FRAME CLOCK`; `diag-8k-03-input`
      no longer stops at its first frame.
    - The memory test (tape and disk) reads the keyboard only while POKEY
      answers: POKEY lost in a pass doesn't stop it.
    - A key held through a program's start (about two seconds) is a key
      held, as on the cartridge: S held while the boot disk boots no longer
      skips the RAM test (tap it once the RAM test shows), and a fire button
      stuck from power-on drops START, SELECT and OPTION with it (one group,
      as the cartridge's): a key goes on.
    - The boot disk's loader tries a sector again only on a press whose
      chip answers; test 3 is a disk piece of its own (no room for both
      tests in one); the boot sectors' stuck-stick check is the RAM test's
      or the menu's now.
    - No room (`build.py`'s input_report): `diag-8k-01-ram`, `-02-rom`,
      `-03-input`, `-04-ports`, `-06-video`, `diag-8k-memtest`, the boot
      disk's RAM test on an 8K machine (its menu's piece asks the chips
      then) and its ROM test's piece, and the cartridge's memory test keep
      v0.16.26's reads. With GTIA out on a 400/800 the boot disk still
      waits at test 1's result.
    - Checks: `si-tape32-nogtia`, `si-tape32-stuck`, `si-tape-good`,
      `si-tape-memtest-nopokeyat` and their `-xl` twins, `vc-stuck0-8k03`
      (carttest); `si-disk-nogtia`, `si-disk-stuck`, `si-disk-good` (and
      `-xl`, `-8k`), `si-disk-err-nogtia` (disktest). The review's two
      more: `si-tape-memtest-nogtia` (carttest), `si-disk-err-keyheld`
      (disktest).
  - **Every test ends by an input that works; a test that needs a failed
    part says NOT TESTED; tests 2-6 run with no frame clock** (v0.16.26;
    the flow-first plan's Task 18: the review's C2 and I11, the re-review's
    R4). The cartridge's suite (the tapes and disks are unchanged: Task 19):
    - A test whose own part is out doesn't run: `TEST n NOT TESTED (PART)`
      on its line, the menu and the results page, and the notice (yellow),
      never an item: the keyboard test and the paddles with POKEY out
      (`POKEY`), the console keys with GTIA's console port out (`GTIA`),
      the joysticks with the PIA bad (`PIA`), the video test with no
      picture (`NO PICTURE`; it passed before). A key or button held at
      the start isn't a part out: that test runs and finds it.
    - Every test's own wait ends by an input the fault leaves: the keyboard
      test by a stick, up or down, with GTIA out (it ended only on a
      console key or fire: with GTIA out never); the joystick and paddle
      tests by START or a key, and with neither (POKEY and GTIA out) by
      themselves after about four seconds; the console key test's "any
      key" only while POKEY's keyboard answers; with nothing left at all,
      the paddle test's open-input check is skipped and the video test's
      questions are left (no result). With no input at all the run now
      reaches the results page (the known gaps `two-alone-final`, `-xl`:
      cured, none left).
    - The joysticks' fire buttons shown only while GTIA's console port
      answers; the paddles' buttons (the PIA's) not read with it bad (row
      6 `TRIGGERS NOT TESTED (PIA)`).
    - With no frame clock (VCOUNT stuck, or no ANTIC) a frame is counted
      by the processor instead: tests 2-6 run, never `NO FRAME CLOCK`.
    - Test 6 asks timer 4 too, as the dead test does: item 8 (it asked
      timer 1 alone).
    - A question left unanswered for want of any input keeps a fail its
      test already found (test 6's timer with POKEY out).
    - "Not complete" plays its notice in each of its three rounds when it
      goes on by itself (once before).
    - Test 7 moved to a bank of its own (116; bank 2 had no room), which
      test 1's own check reads in place of a second read of test 2's bank:
      the count and its time as before.
    - Checks: `st-t2-nopokey`, `st-t5-nopokey`, `st-t6-t4`, `st-t3-nogtia`,
      `st-t2-ends-nogtia`, `st-t4-ends-two`, `st-t4-piabad`, `st-vc0`,
      `st-t7-nopic`, `st-noin-nopic` and their `-xl` twins, `self-poke-sysc`; `vc-stuck*`,
      `vc-top110*` rewritten; `two-sticks*`' presses later (past three plays
      of test 1's result). The review's fix round: `st-t4-nogtia`,
      `st-t3-nopokey`, `st-t5-nopia` and their `-xl` twins (each test reads
      another chip's input only while that chip answers: fire, the
      keyboard, the paddles' buttons), and `vc-stuck0-final*` hears the
      "hello"'s word on the speaker again.
  - **The cartridge's suite reads a key only after its chip answers,
    skips held keys, and never waits on a key that can't come** (v0.16.25;
    the flow-first plan's Task 17: the flow audit's #5 and #9, the
    re-review's R1 and R4). As it starts the suite asks each chip once:
    the keyboard is read only if POKEY's keyboard status and timer 2 answer
    (timer 4 dead keeps it), START, SELECT, OPTION and fire only if GTIA's
    console port answers, the sticks only if the PIA does; the chip check
    before the RAM summary drops a part it finds bad from then on.
    - With POKEY out a random bus no longer presses S (the RAM test
      skipped) or walks the menu; with GTIA out a random CONSOL no longer
      presses START (test 1's count skipped); a bus that reads a key or
      START down for ever no longer hangs the first wait.
    - With only the sticks left, left or right goes on.
    - A key, console key, fire button or stick still down two seconds
      after the suite starts (the press that left the dead test is let go
      by then; with ANTIC out about 1.4 s, counted in cycles: WSYNC holds
      nothing there) is held: three pews and orange flashes (signals.txt row 9),
      `HELD:` and which on the RAM test's row 21, and its group ignored
      from then on (START or a key held from power-on hung the suite
      before test 1).
    - With nothing left to press (F1 per wait): each result plays its sound
      three times and goes on, a yes/no question goes unanswered (its test
      has no result) and the next test follows, and the menu runs the tests
      in order. The tests' own endings were Task 18's (v0.16.26, above):
      test 5's "press a key" on a 400/800 and test 2's ending on an XL/XE
      still waited here (the known gaps `two-alone-final`, `-xl`: the
      results page).
    - The PAL flag is GTIA's: with GTIA's port not answering, PAL is told
      by VCOUNT's top.
    - The long memory test's loader moved from bank 2 to bank 1 (bank 2's
      room for the reads). The tapes and disks are unchanged (Task 19).
    - Checks: `si-nopokey-*`, `si-nogtia-*`, `si-t4-key`, `-xl`,
      `si-stuck-start`, `-key` and their `-xl` twins, `two-sticks`,
      `two-alone`, `-xl`, `si-good`, `-xl` (covers); the simulator's
      `--nopiaat`.
    - Its review's fix round: an unanswered question no longer sends the
      menu round to the same test for ever (with no input the run looped
      on test 3); the held-key sample counts its time with ANTIC out too
      (a normal press that left the dead test was taken for held there, and
      START or the keyboard was ignored for the run); checks
      `si-noantic-start`, `-xl`, `si-chk-pokey`, `-gtia`, `-pia` and their
      `-xl` twins (the chip check's drops), `two-sticks`, `-xl` and
      `two-alone`, `-xl` made to fail without what they are named for, and
      the known gaps `two-alone-final`, `-xl` (Task 18's).
  - **With RAM every OS chip is read 16 times, each after a different
    wait** (v0.16.24; the flow-first plan's Task 16, ruling R7). Mike:
    "harden the redundant crc8 test in the first pass of the dead test and
    in the diag later. for roms only maybe more passes ... 10 seconds a
    chip or 30 seconds total is acceptable". A failing chip's bit can hold
    one value for a second or more and then the other, so two reads close
    together can agree.
    - The dead test (the 8 Mbit cartridge, RAM good): every round reads
      each OS chip 16 times, read k after a counted wait of k x 2.3 ms,
      each against the first; the first that differs ends them: `UNSTABLE`
      as before. The reads take about 3.3 s on a 400/800 (0.7 s before)
      and 4.7 s on an XL/XE (1.5 s), so each round's screen comes up about
      2.6 s (3.2 s) later; a key in a pass's hold goes on as before.
    - Test 1 reads the OS chips 16 times the same way where there is room:
      the cartridge (a 400/800 26.2 s, was 21.8 s; an XL/XE with BASIC
      29.6 s, was 22.6 s), the 16k system tape (15.1 s, was 8.9 s) and the
      32k+ tape (15.8 s, was 9.0 s); BASIC and the game twice as before. The
      8K ROM tape, its disk and the boot disk have no room: twice, as
      before (the build prints which).
    - With no RAM each byte is still read twice in a row (16 there would
      take about 528 banks), and every round reads every chip again.
    - The guide now says that a flaky OS chip on an XL/XE can stop the
      machine before the cartridge starts (a black screen).
    - The dead test's round on a good machine is about 20 s now (21 s on
      an XL/XE), with POKEY out about 55 s (63 s); the guide's times and
      the serial console's say so.
    - Checks: `st-slow-d`, `-e`, `-f`, `-d-xl`, `st-each-xl`, `st-round1-e`,
      `-f`, `st-budget`, `-xl` (the dead test); `t1-slow-d`, `-e`, `-f`,
      `-xl`, `rom-16k-slow`,
      `-xl`, `rom-32k-slow` (test 1), with the simulator's new slow flaky
      bit (`--romflaky LO-HI:BIT:@MS`: its value held MS ms at a time) and
      a bit flaky by chance (`LO-HI:BIT:P`).
  - **With no key left, or GTIA out, the dead test goes on by itself**
    (v0.16.23; the flow-first plan's Task 15: Mike's F1, ruling F6).
    Before, the 8 Mbit cartridge's dead test with every input that could
    go on held or gone with its chip tested round after round for ever, and
    so did one with GTIA out, where no picture says which key to press.
    - At each round's end, with bank 1 of the RAM good: when no input is
      left that could go on (the keyboard held or not to be trusted, START
      and fire held or GTIA's console port not answering, and no joystick
      as the last resort), it goes on to the full diagnostic by itself,
      after the one play of the code and its words (a pass: after its
      15 s). Row 22 says `NO KEYS: IT GOES ON BY ITSELF` meanwhile.
    - With GTIA's console port not answering (GTIA out) and a key still
      left, it plays the code three times, then goes on by itself (about a
      minute). A keyboard key still goes on at once (or, where the keyboard
      can't be trusted either, a stick left or right). The second and third
      plays come with no RAM test between (the count of plays is kept in
      the RAM this round proved).
    - Never with bank 1 not proved (nothing goes on on RAM that failed),
      and never with POKEY out (that round reads no input and loops by
      itself: Mike's ruling F14).
    - **With no RAM, SELECT starts the whole round again** (fix round 1,
      the coordinator's ruling T15-1). With bank 1 not proved (the keys row
      `NO GO (BANK 1)` or `NO RAM`) SELECT or stick down while the tune
      plays is the next round now: the RAM test (a second or two dark),
      then the code. Before, it played the tune alone from its start. With
      the RAM good it is as before, and so are the speaker's beeps.
      - Why: POKEY's timer 4 dying in the middle of a note with bank 1 not
        proved left the round on that note for good (the last known gap,
        `pk-t4from-noram`, `-xl`). No bound that keeps nothing exists for
        it (no register is free, and there is no second long timer while a
        note sounds), so its way out is by hand: SELECT stops the note,
        and the next round finds timer 4 dead and plays on the speaker.
      - A SELECT held is one round, not round after round (a new press
        only, as before).
      - Checks: `pk-t4from-noram`, `-xl` (they press SELECT at 8 s; off the
        known gaps: none left), `pk-t4from-noram-down`,
        `in-select-noram-held`, `in-select-b1bad`, `in-select-ram` (a
        cover: with the RAM good, the code alone).
    - **POKEY with one part bad and every key held now goes on too** (fix
      round 2, the review's I1). With POKEY there but a part of it bad
      (RANDOM stuck, say) its code plays as POKEY's tune, where no stick
      is read, yet the round's end counted a stick left or right as still
      left: with START and a key held it tested round after round for
      ever under `NO KEYS: IT GOES ON BY ITSELF`, and with GTIA out and a
      key held it played three times for the one. Now only the round that
      beeps on the speaker counts the stick (a mark of its own, no byte
      more).
      - Checks: `in-stuck-pokeydead`, `-xl`, `in-nogtia-pokeydead-key`;
        and for what was not run before: `pk-t4from-noram-nopia` (SELECT
        with no RAM in a bad-PIA round), `np-glitch-door`, `-spk` (a PIA
        that failed once in the round keeps it a bad-PIA round at its
        end), and `in-nogtia-alone-noram` now checks that with no RAM the
        round's end asks nothing.
  - **A key or button held at the start is shown and skipped, never a
    block** (v0.16.22; the flow-first plan's Task 14, F4). Before, a key,
    START or fire held from power-on on the 8 Mbit cartridge kept every
    other press from going on, a stick held kept SELECT and OPTION out,
    and with no RAM a SELECT held ended each round's first line, so the
    other lines never showed.
    - At each round's start, before the RAM test, the dead test looks at
      the keyboard, START, the fire buttons and stick 1, each only when its
      chip answers (not with POKEY out: there every input may read as
      pressed). One held gets the friendly warning: the screen bright
      orange and three "pew" beeps, on the TV's sound and the console
      speaker together, about 0.75 s, never red or the fault buzz.
    - With bank 1 good it looks again after the RAM test: row 13 (the
      `INPUT` row) says `HELD:` and which (`START`, `FIRE`, `KEY`,
      `STICK`), on the PC's log too, and that input is ignored for the
      round while any other goes on: a key held, START or fire (row 22
      `START=GO ON  SELECT=TONES  OPTION=FLASH`); START or fire held, a
      key (row 22 `KEY=GO ON ...`); in the results, the speaker's round
      and the lines after a bad-PIA round alike.
    - With no RAM, SELECT and OPTION act on a new press only in the lines
      after the code too: a SELECT held no longer ends their first line.
    - In those lines a SELECT or OPTION is told by the one read that found
      it: a SELECT whose contact bounces, or one let go at that moment,
      starts the round again and never goes on to the full diagnostic
      (the task's review, I1).
    - The bad-PIA round with GTIA's console port failing says `KEY=GO ON`
      alone (it reads no stick: Task 13's review M2).
    - A POKEY lost at a look between the speaker's beeps no longer leaves a
      held START cutting every later beep (Task 13's review 2, m2).
  - **The dead test reads a key only after its chip answers** (v0.16.21;
    the flow-first plan's Task 13, p1's 6a-6c, d3's Task 7 superseded).
    The keyboard is POKEY's, START, SELECT, OPTION and fire are GTIA's, the
    sticks come through the PIA, and a chip that is out reads as anything.
    Every frame (in the speaker's round, every beep) the 8 Mbit
    cartridge's dead test now checks each chip and reads a key only when
    its chip answers: the keyboard after POKEY's interrupt flags read as a
    POKEY's (and its timer 2 runs), the console keys and fire after a new
    probe of GTIA's console port (`P_GTIA`: its lines pulled low read 0,
    let go they come up), the sticks after the PIA's probe.
    - GTIA out no longer goes on by itself on a 400/800's or a 130XE's bus
      (audit #5), and with no RAM no longer plays the code's start over and
      over on SELECT's noise: the round comes to its lines, and GTIA's own
      line is spoken (the known gaps `wd-nogtia-words`, `-xe` cured). A
      keyboard key goes on, and the stick gives SELECT and OPTION; the keys
      row says `KEY=GO ON  SELECT=TONES  OPTION=FLASH`.
    - A GTIA lost in the middle of the speaker's round (POKEY there, its
      timer 4 dead, say) no longer goes on by itself either: the beeps'
      own quick looks at START and fire, read between two of the chip
      checks, now hand a press to the next check first (the beep cut
      short), which finds GTIA gone (Task 13's review I3; before, a
      400/800 went on at once, every time).
    - POKEY bad (its keyboard untrusted) and GTIA bad too: a stick pushed
      left or right goes on (the last resort: plug a joystick in). With
      POKEY out nothing is read, as before (F14).
    - A PIA whose select line lets go in the middle of a round is caught at
      the next frame: the rest of the round is the bad-PIA round (ruling
      I-N1; before, the stick read its control register, up and down held:
      the screen dark and the code restarting every frame).
    - SELECT and OPTION act on a new press only (a held or stuck SELECT no
      longer plays the code's start for ever); START or fire during the
      fault's words, with the RAM good, goes on at the end of the word
      (Task 12's review M4).
    - Room (bank moves): the fault's phrase pick and the round's POKEY
      probes from the show bank, the speaker's first-pause voice check from
      its bank, into `SPKBK2`; the plain screens in 7 banks (6 before). 12
      banks free.
    - Checks: `in-nogtia-*`, `in-last*`, `in-spk-nogtia-*`, `in-a1-late*`
      (after ruling I-N1: the bad-PIA round from the fault on),
      `in-nogtia-plain`, `nopress-*`, `noreset-*`, `in-good*` (covers at
      1x, 2x, 4x), `wd-start-words`, `-xl`; `--static`'s `static_inputs`
      (every read of SKSTAT, CONSOL, TRIG0-1 or port A after its probe on
      every path).
  - **The words on the console speaker too: POKEY bad still talks**
    (the flow-first plan's Task 12, F7; d3's Task 19 and the gap
    roadmap's D20 pulled forward; Mike: "if pokey is bad can you still
    talk in the console instead"). The 8 Mbit cartridge's dead test plays
    every word on POKEY and, at the same time, on the console speaker: a
    one-bit copy (each sample's top bit to CONSOL bit 3), the 400/800's
    speaker in the case, the XL/XE's in the TV's sound beside POKEY's.
    - With POKEY out the words are heard on the speaker alone: at the
      code's end the fault ("pokey bad"; with no RAM "bank one no ram",
      after "check the power supply": POKEY out and no RAM are two
      parts), and with no RAM every test's line. They need the machine's
      line clock: checked first by ANTIC's line counter (a new probe,
      `P_WSYNC`). The words come at the code's end, not its first pause,
      so its pauses stay as they were (with no RAM and many faults, the
      RAM's screen). A round is longer by its words (with RAM about
      1.4 s; with no RAM about 10 s, every line spoken).
    - Only a keyboard key without SHIFT stops a word (SKSTAT reading
      exactly $FB three times running: Mike's F2, call C7). START and fire
      act between words: they no longer cut a word short, nor skip a
      line's words when held (so GTIA out, reading them pressed at random,
      can't cut the words either).
    - The words are pinned for the speaker: every faint stretch (levels
      7-8 for 1 ms or more) is held at 7, the speaker's rest, so its copy
      doesn't chatter in a silence, and the ramps go to 7. On POKEY 11.4%
      of the samples move by one level, all in those stretches (the old
      gate's rule, at 7: the gate is gone). 12% fewer bytes: 22 word banks
      in place of 24. Previews for the ear in `word-previews/speaker/`.
    - The speaker's round's end moved to a second bank (`SPKBK2`, ruling
      T11-2: room for Tasks 13-15 in the speaker's bank, 559 -> 1,040
      bytes free). 13 banks free (115-127).
    - `build.py --nospkwords` builds POKEY alone (its build stays in
      `build/`).
    - Checks: `wd-spk`, `-xl`, `wd-spk-quiet`, `wd-nopokey`, `-xl`,
      `wd-nopokey-ram`, `-xl`, `wd-start-noskip`, `-xl`, `wd-fire-noskip`,
      `wd-key-stops`, `-xl`; `--words` (the speaker's bit on each sample's
      scan line, the pin, C7's one read), `--static`'s `static_spkbk2`;
      `wd-nogtia-words`, `-xe` are known gaps until Task 13 (with GTIA out
      the tune restarts on SELECT's noise). Re-measured: POKEY out's
      cycles, `ov-pokeyout-*` (their words now), `spk-goodpokey*` (the
      speaker set only inside words), `rid-keyword` (a keyboard key),
      `rid-held-fire`, `-start` (every line spoken). Its review's fix
      round: `P_WSYNC` reads one line a try at every CPU speed it is
      checked at (a good line counter failed it now and then on a faster
      CPU), checked alone from every bank's own bytes (`wd-wsync-turbo`)
      and in the round (`wd-turns-*`: every line spoken), its fail side
      too (no ANTIC, VCOUNT stuck: `wd-noantic*`, `wd-vc0*`).
  - **A natural voice** (task HW; Mike, of espeak's words: "This sounds
    like 1970's texas instruments. Do better!"). The 8 Mbit cartridge's
    spoken words are now Kokoro-82M's voice af_heart (an open model,
    Apache-2.0), his pick by ear, at the voice's own pace, through the
    words' own filter and stored as before (4 bits, a sample a scan
    line, with holds; the gate off).
    - "zero page" is said from its phonemes, the d and the zh of "page"
      as two sounds (as words Kokoro's j was too faint for 4 bits: "zero
      pay"); "not atari" is its two words said alone and joined (in the
      phrase the t of "not" became "nadda-tari"); "six" is cut from its
      first s to its last (the voice murmurs before and after it).
    - Their bytes are about the same (137,529 against 137,319): 24 word
      banks as before, twelve banks free (116-127).
    - `tools/mkvoice.py` makes the 44 recordings (`words/<name>.wav`:
      the 36 words and D3's 8, not spoken yet) the same, byte for byte,
      every time, under a Python with kokoro 0.9.4 kept outside the repo;
      `tools/mkwords.py` makes the words' bytes from them (espeak-ng is
      gone from it).
    - The words are about 0.1 s shorter than espeak's, so what follows
      them comes sooner: a pass's next round 0.09 s ("dead test" 0.10 s
      shorter; the hold itself as long), a round with no RAM 0.2 s.
    - Checks, re-timed by measurement: "check the power supply" whole at
      1.1 s of its 1.17 (`ov-*`; 1.5 s of espeak's 1.57); `show-pass`
      14.89 s from the results to the next round (14.98);
      `np-pia-code-noram`'s window 0.6 s sooner (its words before the
      turns 0.59 s shorter); `rid-speak`'s count of the middle level
      9,800 (10,918 measured; 9,700 of 10,811); `deadtest.py --words`'
      largest step 14 (the d of "random"; espeak's words had 11).
      `np-a0-b1bad` fails on a stray row 9-14 at two looks running, not
      one: a look now falls in the frame a turn's screen comes on in,
      which the simulator reads from the pointer as it is then
      (`outcycle`'s rule).
  - **Six more cartridge banks freed; the self-check covers the plain
    banks** (the bank-budget study's BB2). Nothing the cartridge shows,
    says or plays changes.
    - The first steps of each ROM line's turn with no RAM (is the chip
      there, does it read the same twice, has it a dead bit) sat in a
      bank of their own for each of the seven ROM turns. They share one
      bank now: the turn's number picks its steps. The steps themselves
      are the same instructions. They take up to 3 ms more or less than
      before (where they sit in a page), so on an XL/XE a line can come
      up one frame later; on a 400/800 the kernel show's frames are as they were (the
      simulator, 32 runs against v0.16.17).
    - Twelve banks are free (116-127; six before), and every bank after
      the shared one moved down by six.
    - Test 1's self-check (`DIAG CART`) now checks the six banks of the
      plain screens too (the ROM and chip lines as shown with POKEY out
      or its clock timer dead). Six banks left its count and six joined:
      still 90 banks in the same time.
    - Checks: `go-<turn>` for each of the seven ROM turns (its own bank
      entered straight from the shared one, after the turn before it and
      before its own line); `self-poke-plain` (a changed byte in a plain
      bank fails the self-check); `mkrread.py --check`'s shared-bank
      case.
  - **Three cartridge banks freed** (the bank-budget study's BB1): room
    for a natural voice, D3's new words and the flow-first plan's Task 12.
    Nothing the cartridge shows, says or plays changes; only where things
    sit in it:
    - The "hello" (test 6's recording) moved from a bank of its own into
      the end of the dead test's speech bank.
    - The suite's chip probes after the RAM test (and their copy of the
      font) moved from a bank of their own into test 2's bank, at the same
      place in a page, so their timing is the same.
    - The ROM lines' plain banks went from seven to six (two groups of
      turns joined).
    - So the dead test starts at bank 4 (was 5) and every bank after it
      moved down: six banks are free (122-127; three before). Test 1's
      self-check still counts 90 banks in the same time (test 2's bank,
      which now holds the chip probes, counted twice).
    - Checks: every check that names a moved bank reads it from the
      build (`deadtest.py --layout` now checks that bank 0 calls the chip
      probes in test 2's bank); the whole suite as before.
  - **The bad-PIA round's results hold about 6 s; the standalone has no
    ANTIC check; `NO GO (PIA)`** (Mike's rulings of 2026-12-13, task MR).
    - With the PIA the only bad part, the 8 Mbit cartridge's round holds
      its results (the RAM rows, `PIA BAD`, the chips' rows) about 6 s in
      quiet before the lines, time to read them (3.6 s before). Everything
      after it in that round comes 2.4 s later. Checks: `np-hold`, `-xl`.
    - The 8K standalone dead test has no ANTIC check (it tests the RAM
      alone), so VCOUNT's one-cycle top (0.16.12, below) never touched it:
      the guide said it could show `TRIES 2` or a false `ANTIC BAD` there,
      and it can't. Its image is unchanged.
    - A PIA "no go" keys line, should one come back, reads `NO GO (PIA)`,
      the shape of `NO GO (BANK 1)`. None shows now: since 0.16.11 a fresh
      key goes on with the PIA bad and bank 1 proved.
  - **POKEY out shows every result while its code plays, then the ROM
    lines; timer 4 dead keeps the keyboard and the words** (the
    flow-first plan's Task 11). On the 8 Mbit cartridge:
    - With POKEY out or its timer 4 dead and RAM that passed, the code on
      the console speaker plays with a results screen (built in the RAM
      the round proved): the title, `DEAD TEST -- FAULT` (or `MANY
      FAULTS: CHECK THE POWER SUPPLY`), `POKEY BAD: BEEPS ON THE
      SPEAKER`, the RAM's line, the OS chips with their CRC32s, the
      chips' row, what ANTIC and GTIA measured, POKEY's part, and the
      keys line. Before, that screen had one line of results, and the OS
      chips' CRC32s and the chips' row sat unseen. With the PIA bad as
      well, its RAM line is `RAM: BANK 1 PASS, 2-3 NOT CHECKED (PIA)`.
    - POKEY lost in the middle of a round (a pass held on the screen, a
      fault's code playing) starts the round again within a frame, as
      POKEY out's: those waits are timed on POKEY, and a second, quicker
      timer now shows when POKEY has gone. Before, on an XL/XE a pass
      held on the screen stayed until START or fire (the last known gap:
      `pk-late-pass-xl-nokey`; two newer ones are left, both for the
      flow-first plan's Task 15: `pk-t4from-noram`, `-xl`, below).
    - With only timer 4 dead the keyboard works where POKEY's keyboard
      can be trusted (its interrupt flags read as a POKEY's and its timer
      2 runs: `ANY KEY=GO ON` on the keys line, else `START=GO ON`), and
      the fault is spoken after the code ("pokey timer four bad"); then
      the next round, or with no RAM the lines (spoken). A key while those
      words play only stops them. With another part bad too, "check the
      power supply" comes first (Mike's D1).
    - A timer 4 that dies alone in the middle of a note, a pass's hold or a
      fault's quiet no longer leaves the round there for good: with bank 1
      good each wait is bounded (about 4 s), the round starts again on the
      speaker and the next names `BAD: TIMER 4`. With bank 1 not proved it
      still stayed: a known gap (`pk-t4from-noram`, `-xl`) until Task 15's
      fix round 1, above: SELECT is its way out.
    - With no RAM at all and POKEY out, the lines start at the code's
      second pause, a few seconds sooner.
    - A POKEY whose timer 2 is dead takes the speaker's round too, and
      with no RAM its lines go on (before, the first line stayed on the
      screen for good: its time is counted on timers 1 and 2).
    - Checks: `pk-out`, `-xl`, `-xe` (the results screen), `pk-out-b2d4`,
      `pk-out-start-xl`, `pk-t4`, `-xl`, `pk-t4-kb`, `-xl`,
      `pk-t4-noram`, `pk-late-pass-xl-nokey`, `pk-late-b2d4-xl`,
      `two-pia-pokey`, `pk-t2dead`, `-xl`, `pk-t2dead-noram`, `-xl`
      (`sim.py --pokeyt2dead`), `ov-pokeyt4` (its words), `-noram`, `-xl`,
      `pk-t4from-pass`, `-xl`, `pk-t4from-noram`, `-xl` (known gaps then).
  - **One misread of the PIA can't pass a bad bank** (the flow-first
    plan's Task P1). On the 8 Mbit cartridge the dead test keeps bank 2's
    and bank 3's RAM results in the PIA while it is good, and the PIA's
    check, which runs many times a round, reads them first and puts them
    back after. A PIA with a loose contact that misread one of them for a
    moment had that misread written back as the result: a misread that
    cleared bank 2's bad bit at the round's start showed `BANK 2 ... OK`
    and `DEAD TEST -- PASS` all round, and a misread of the PIA's control
    register showed `BANK 2 ... NO RAM` on good RAM. The check now reads
    each twice before it writes anything; two reads that differ make it
    fail, and the rest of the round is the bad-PIA round (`NOT CHECKED
    (PIA)`, then the lines), the next round testing the RAM again. 16 bytes more in each copy of the
    check (the cartridge suite's and the tapes' and disks' too), every
    bank and image with room. Checks: `np-glitch-store`, `-xl`,
    `np-glitch-ctl`, `-xl` (`sim.py --piaglitch SECS:store` and `:ctl`:
    the check's first read of the result, or of its control register,
    misread once).
  - **The bad-PIA round names the OS and the chips, the PIA last; a press
    in a line goes on** (the flow-first plan's Task 9). With the PIA bad
    (a register select broken, or no PIA at all) the 8 Mbit cartridge's
    dead test now gets through the lines after the round every time, on
    any machine and any empty bus, and keeps nothing in the PIA:
    - Each line's screen is the title, the line, the keys row and, with
      several parts bad, `MANY FAULTS: CHECK THE POWER SUPPLY`: no RAM
      rows any more (before, they read the PIA: with no PIA an XL showed
      `ZERO PAGE  BAD`, `STACK      BAD` and banks 2 and 3 `NO RAM` on
      every line, and with bank 2 bad its row read `OK`).
    - The sticks are read only after the PIA's check passes, every frame:
      with A1 broken they read as up and down held, which started the
      round again at the first line's first frame, so with no RAM the
      lines never came and the PIA was never named.
    - The PIA's verdict comes last: its line is the round's last, and on
      a fault it plays its code there (four long, one short: on POKEY's
      voice and the console speaker together, timed by the processor) and
      says "P I A bad", then the next round. The round's own results play
      another part's code if one is bad, else hold about 6 s in quiet
      (3.6 s until Mike's ruling of 2026-12-13, task MR).
    - With bank 1 proved a fresh key, START or fire goes on from any line
      too (it said `ANY KEY=GO ON` but did nothing until the next round).
    - An XL or XE whose PIA reads $FF from its direction registers after
      a reset no longer has its OS ROM switched out by the PIA's check:
      the check put back what it had read even when it failed, and that
      $FF drove port B low (the OS out, BASIC and the self-test in), so
      every round named a good OS `BAD BIT 0`. A failed check now writes
      back nothing it read, and the OS is named right (`np-piadead-real-xl`,
      `-xe`).
    - A PIA that fails its check once in the middle of a round (a loose
      contact) makes the rest of that round the bad-PIA round: its screen
      (`NOT CHECKED (PIA)`, `MANY FAULTS`), its words and then the lines.
      Since the check above no longer puts back what it read, the round's
      bank 2 result was gone after such a failure, and the results went on
      reading it: `BANK 2 ... OK` on a bank with no RAM, the lower rows
      gone, no lines that round, or even `DEAD TEST -- PASS` with bank 2
      bad. The bad-PIA round's own words now come back to it whatever the
      PIA does meanwhile (`np-glitch-*`, `pk-glitch`; `sim.py
      --piaglitch`: one misread of the PIA's check).
    Checks: `np-rom-*`, `np-rom-out-*`, `np-nostate*` (`sim.py --pialog`:
    every write to the PIA by where it comes from), `np-turn-key*`,
    `np-turn-key-noram`, `np-turn-held*`, `np-a1-noram*`, `np-a1h-noram*`
    (the folded `rid-pia-a1-noram*`), `np-turn-rows*`, `np-pia-code*`,
    `crumb-order-np*`, `go-nopia-noise-*-line`, `np-glitch-*`,
    `pk-glitch`, `ov-glitch*`, `ov-piaaat*` (with several parts bad, a PIA
    that fails as "check the power supply" ends: the bad-PIA round, its
    lines, the next round); the known gaps 12 -> 1 (`pk-late-pass-xl-nokey`,
    Task 11's). No bank taken (the lines' screens' rows freed the room).
  - **ANTIC's one-cycle top is a good top: no false `ANTIC BAD`** (the
    specific-diagnoses plan's Task V1). On the frame's last line VCOUNT
    reads one past its end for a single cycle (131 on NTSC, 156 on PAL)
    before it starts again at 0 (the Altirra Hardware Reference Manual,
    4.10; Altirra's ANTIC and the MiSTer core's do the same). The dead
    test's ANTIC check reads VCOUNT every 30 cycles or so, so now and then
    a read lands on that cycle; it wanted exactly 130 or 155, so on a good
    machine that try failed (`TRIES 2`, now and then 3), and with all three
    landing it would have said `ANTIC BAD`. Now, on the 8 Mbit cartridge's
    dead test and in the cartridge suite's chip probes after its RAM test,
    a read of 131 or 156 above the top so far is counted, not taken as the
    top: the try needs 130 or 155 as before, with that read no more often
    than once a frame (as a good chip reads it, whatever the try's length
    or DMA; a frame is a return to 0). So a good ANTIC passes in one try
    and row 14 reads `VCOUNT TOP 130 ... TRIES 1` as on any good run,
    and a VCOUNT that reads 131 or 156 on whole lines (a stuck output bit:
    5 or more a frame) is still `ANTIC BAD`, with that top on row 14. A
    stuck VCOUNT, or one that tops early or late, still fails. The 8K
    standalone dead test keeps its old check (its code is kept as it was).
    Checks: `cyc-vcount-top` (the dead test from power-on, cycle by cycle,
    on both machines, its start moved a clock at a time) and
    `cyc-vcount-top-code` (both checks' code, NTSC and PAL, the suite's
    with its screen's DMA, a good chip and four stuck bits), `c-vc-*`
    (VCOUNT's stuck bits and VCOUNT stuck at 131 or 156: `ANTIC BAD`);
    `sim.py --vcountbit B=V`. Also: the
    over-voltage checks' bad-PIA covers (`ov-not-pia-*`,
    `ov-not-single-piaa0`, `-piaa1-xl`, `-piadead`) now hold the round
    without sim.py's START, so they judge it.
  - **A bad PIA's round reads no PIA; a proved bank 1 goes on** (the
    flow-first plan's Task 8). With the PIA bad (a register select broken,
    or no PIA at all) the 8 Mbit cartridge's dead test runs the round in
    two banks of its own (123 and 124; three are free, 125-127), reading
    and writing nothing of the PIA (nothing is kept in a chip that failed
    its check):
    - The RAM rows by bank 1 alone, as the store-free RAM test found it:
      `BANK 1 $0000-$3FFF  OK` (or the 8K's `OK`) or `NOT PROVED` (never
      `NO RAM` for one stuck bit), zero page and the stack `OK` with it or
      blank, banks 2 and 3 `NOT CHECKED (PIA)` (before: whatever the PIA
      gave, `OK` too). The serial console's RAM line: `RAM: BANK 1 PASS,
      2-3 NOT CHECKED (PIA)` or `RAM: BANK 1 NOT PROVED (PIA BAD)`; the
      keys row with bank 1 not proved `NO GO (BANK 1) ...`.
    - The sticks aren't read: with A1 broken and the RAM good the screen
      no longer goes dark with one note held (the sticks' read got the
      PIA's other registers, up and down held), and the round comes round.
    - The hand-over's PIA gate is gone: with bank 1 proved a fresh key
      goes on (row 22 `ANY KEY=GO ON ...`; it was `NO GO ON (PIA)`), and
      the full diag names the PIA at its start (`FOUND: ? (PIA BAD)`,
      `RAM PASSED  PIA BAD`). With bank 1 not proved never.
    - The round's code and words are stage A's fault, the PIA's last
      ("P I A bad"), or bank 1's ("bank one bad", the no-RAM code); then
      each part's line follows, with bank 1 proved too (the OS can't be
      read through a bad PIA). A turn's own words play only with the PIA
      good; with it bad the PIA's line is spoken by the bad-PIA round
      ("P I A bad"), then the next round.
    - A PIA that lets go during a round is met at the fault's words (they
      are dropped, the round goes on its own way) or between words.
    - A key that stops a word no longer sets a PIA bit (the phrase's end
      says it).
    Checks: `np-a1-*`, `np-out-*`, `np-out-key`, `np-out-zp-key`,
    `np-die-ram`, `np-die-zp`, `np-a1-real-key-xl`, `-xe` (A1 at 0 from
    power-on on a real 6520's reset, through the hand-over: port B and
    the control registers safe), `np-b1np*`, `np-serial-*`; the PIA
    gate's checks rewritten (`c-pia-*-key*`, `keys-pia-bad*`,
    `ho-pia-names*`, `go-pia-late-*` and `-key-*`, `go-nopia-noise-*`,
    `go-nopia-pass-*`, `go-overvolt-*`); `--static`'s `static_nopia`.
  - **The keys row says why nothing goes on with bank 1 bad** (the
    specific-diagnoses plan's Task D4). With bank 1 (or zero page, or the
    stack) bad the 8 Mbit cartridge's keys row read `NO RAM  SELECT=TONES
    OPTION=FLASH` even with banks 2 and 3 `OK` on the screen above it, and
    on a 16K machine, which has RAM. Now it reads `NO GO (BANK 1)
    SELECT=TONES OPTION=FLASH`: nothing can go on without bank 1. `NO RAM`
    stays for no RAM anywhere (all three banks `NO RAM`). The same on the
    screens of the lines that follow the code with no good RAM (a 16K
    machine with bank 1 bad). The design's wording, `BANK 1 BAD: NO GO ON
    SELECT=TONES`, had no room for `OPTION=FLASH`, which still works:
    this keeps both keys in 40 columns. Checks: `keys-b1bad` (a 48K
    400/800, `-xl`, `-xe`, `-16k`, `-hole`) and its twins
    `keys-b1bad-noram`, `-noram-xl`.
  - **POKEY's fault named by part** (the specific-diagnoses plan's Task
    D2; Mike: "the pokey fault just says 'pokey bad' and should also show
    more specifically what"). The dead test checks POKEY a part at a time
    and names each that failed, on the 8 Mbit cartridge:
    `POKEY      BAD: NOT THERE`, `RANDOM` (its random numbers stuck),
    `TIMER 1`, `TIMER 2`, `TIMER 4` (timers 3 and 4, joined), or several
    (`POKEY      BAD: RANDOM, TIMER 1`, `TIMERS 1, 4`), within 40
    columns.
    - With RAM: the chips' row stays `POKEY BAD`, and a row under the
      measurements (row 15) names the parts; the serial console sends it;
      the fault is spoken by its parts ("pokey random and timer one bad").
      With timer 4 dead (the code on the speaker) the speaker's screen has
      the same line under `POKEY BAD: BEEPS ON THE SPEAKER`.
    - With no RAM: POKEY's own line names them and says them ("pokey
      timer four bad"). With timer 4 dead and no RAM the speaker's round
      now goes on to every test's line after the code (before, it played
      the code round after round and no line came).
    - POKEY out on an XL/XE's bus, which reads $FF, is `NOT THERE`, never
      its random numbers and timers: the round's own rule for "out"
      (RANDOM, timer 2 and timer 4 all dead). Two parts of one chip are
      one fault (never "many faults").
    - The guide says why a dead serial output can't be seen.

    Three new words (`random`, `timer`, `and`) and POKEY's 15 lines on
    the plain show in a plain bank of their own with the PIA's: the word
    banks are 96-119, the chips' bank 120, test 2's 121, the speaker's
    122; five banks are free (123-127). Stage A's detail pieces sit after
    its banks' font ($BE00). Checks: `pd-*` (14), `static_pokparts`
    (every set of dead parts through stage A's and the turn's own code,
    on the simulator's POKEY with a part of it made dead).
  - **The words stored with holds (run lengths): 28 word banks to 22**
    (the specific-diagnoses plan's Task W: room for the words that name
    each chip's fault by part). Nothing to hear or see: every word plays
    the same samples on the same scan lines and lasts as long as before.
    Speech is mostly waiting, and the 8 Mbit cartridge stored the waiting
    sample by sample. Now a word's bytes are two samples each, or `$F0`
    and a count: the level stays that many scan lines (a third of all
    samples are in such holds). The player (`speak.asm`) counts a hold's
    scan lines in A, with no RAM as before; a word's first page is the
    short one. One difference in the keys: a key pressed during a hold
    stops the word when the hold is over, 16 ms later at most.
    The word banks are 95-116, the chips' bank 117, test 2's 118, the
    speaker's 119; eight banks are free (120-127) where two were.
    Built and off: a gate that sets stretches flickering between levels
    7 and 8 to level 8 before the holds (18 word banks); `# gate: on` in
    `words/words.txt` turns it on once Mike has listened to it.
    Checks: `deadtest.py --words` decodes the files and holds every AUDC1
    write to its sample's scan line, the key reads, a key during a hold;
    the build stops on a hold where the player can't play it.
  - **Several faults at once: CHECK THE POWER SUPPLY, first, on screen
    and in words** (the specific-diagnoses plan's Task D1; Mike:
    "overvolt should be first and most important on screen and
    talking"). A supply whose 5 V has gone high takes several chips at
    once, and the dead test showed that as separate faults with nothing
    saying what to do first. Now, on the 8 Mbit cartridge, two or more
    unrelated parts bad in one round (the RAM, the OS ROM, GTIA, POKEY,
    the PIA; ANTIC counts with the RAM) is over-voltage:
    - each round begins with "check the power supply", before the tune
      and any other word, and no key stops it (with GTIA out a 400/800
      reads START pressed at random);
    - the verdict row reads `MANY FAULTS: CHECK THE POWER SUPPLY` in
      place of `DEAD TEST -- FAULT`, on the results screen and on each
      screen of a no-RAM round's turns, and so does the serial console;
    - with POKEY out too (no words) the verdict has the round's first
      screen, while the code beeps on the speaker; the RAM's screen
      follows it for 3 s, then the other tests' screens.

    One fault alone never raises it: the PIA out on a varying bus, which
    makes banks 2 and 3 read anything, is one fault (their results don't
    count with the PIA bad), and an OS chip counts only when it reads
    unsteadily. Nothing is kept: every place that shows or speaks the
    verdict works it out again, from stage A's results where bank 1
    passed, and from fresh probes of the PIA and GTIA where it didn't.
    One more word (`check_supply`, 48 pages): the word banks are 95-122,
    the chips' bank 123, test 2's 124, the speaker's 125; two banks are
    free. The guide has a new section, "Many faults at once: check the
    power supply first". Checks: `ov-*` (23), `ov-not-*` (28).
    Also, carried from Task 7's review: the two `-again` checks are
    anchored on bank 0's entry, and `boot.asm` states the rule its guard
    rests on.
  - **The suite's boot writes the PIA failsafe too** (the flow-first
    plan's Task 7; Mike: every PIA write failsafe). The cartridge's suite
    used to set the PIA up and run its machine test (which switches the
    OS ROM out for a moment) before it checked the PIA. A select line
    that lets go after the dead test's check (A0 or A1 stuck) could then
    switch the OS ROM out for real (A0 at 1) or put the set-up's $FF in a
    control register, an interrupt enabled (A1 at 1). Now its boot
    checks the PIA first with the dead test's own probe, whose writes
    can't switch anything wherever they land, and only a PIA that passed
    gets the set-up and the machine test; with it bad nothing is written
    to it and the machine line says `FOUND: ? (PIA BAD)`. Where the
    set-up's values are already in force (the RAM test again from the
    menu, the long memory test's way back) it reads the control registers
    first, as `piachk` does, so a select line lost since can't turn the
    probe's own write into a switch of port B. The tapes' and
    disks' PIA check (`piachk`, and the cartridge's after its RAM test)
    now uses that probe too: its old test values could enable an
    interrupt with A1 at 1. The boot disk's loader no longer writes port
    B where it reads as its control register (A1 lost), so its $FF can't
    enable an interrupt just before it turns interrupts on. `sim.py
    --piaaat ho` (a select fault from the dead test's hand-over) and
    `--ctllog` (the control registers' log); `carttest.py`'s `ctl_safe`
    (no interrupt enabled, CA2 and CB2 never driven low), `suite_safe`,
    `pb_safe` moved there from `deadtest.py`. Checks: `pb-safe-suite-*`
    (16), `pb-safe-suite-late-*` (4), `pb-safe-suite-again-*` (2),
    `pb-safe-suite-memback-a1-0-xl`, `pb-safe-tape32-*` (8),
    `disktest.py`'s `pb-safe-disk-*` (8).
  - **Room for the MiSTer's 16x in the frame-clock probe** (v0.16.5;
    fix round 3 of the plain show): `P_FRAME`'s climb to line 100
    counts only the tries where VCOUNT stood, so the core's fastest
    turbo, where a try can span no line, keeps half its count (16x used
    222 of 256 tries before). It costs no bytes (`pl-frame-turbo`:
    `P_FRAME` alone at 1x to 16x). POKEY's own checks still have room
    only up to 4x: at 8x and 16x a good machine can loop in the
    POKEY-out screens, so the guide says to run the dead test with the
    turbo off. `sim.py` lets a store's write through on a WSYNC wait's
    first cycle, as the core does, and takes `--turbo 16`; the checks'
    rule "no plain bank entered" no longer passes on an empty log.
  - **The frame-clock probe at any CPU speed** (v0.16.4; fix round 2
    of the plain show): `P_FRAME` now reads VCOUNT once a try, right
    after its line syncs, and compares it with the next value alone.
    v0.16.3's wait of six NOPs was right at the chip's own speed, but
    with the MiSTer's turbo (the CPU 2, 4 or 8 times ANTIC) it put the
    two reads on or around VCOUNT's step again, so a good machine's
    no-RAM lines could still come on the plain screen there. One read
    can't be split by the step. The NOPs are gone: 21 bytes back in
    each display bank. `sim.py --realline` now counts the turbo's CPU
    cycles around a WSYNC wait as the core does
    (`pl-good-real-turbo2`, `-turbo4`, `-turbo8`,
    `pl-good-xl-real-turbo2`).
  - **Fix round for the plain show and POKEY out** (v0.16.3; the review
    of v0.16.2): the frame-clock probe (`P_FRAME`) read VCOUNT once
    before and once after its step on a real machine's line timing and
    failed about every second time, so a good machine's no-RAM lines
    came on the plain screen by chance: its reads now wait past the
    line's end (`sim.py --realline`, `pl-good-real`). A turn asks whether POKEY is there before it takes
    the kernel's screen and its keys, and speaks only with no RAM
    anywhere (a POKEY that came back in a POKEY-out round's turns played
    the wrong words). One more known gap,
    listed: on an XL/XE a POKEY lost while a pass is held leaves the
    pass up until START or fire.
  - **POKEY out: the dead test stays and loops its tests by itself**
    (v0.16.2; ruling F14, Mike: "when pokey is out the input is
    triggered by the floating bus ... stop at the dead test and cycle
    individual tests"; the POKEY-out design, built first and cut down by
    `docs/superpowers/plans/2026-12-12-pokey-out-first.md`). With POKEY
    out (it isn't there, or its random numbers stand still and neither
    timer 4 nor timer 2 runs: `P_POKEYOUT`) the 8 Mbit cartridge's dead
    test never goes on to the suite and reads no input at all: every
    input may read as pressed. A round is the RAM test, the code on the
    console speaker (the screen: `POKEY BAD: BEEPS ON THE SPEAKER`, the
    RAM's result in one line, and `POKEY OUT: NO KEYS, IT LOOPS BY
    ITSELF`), then every OS part and chip on a screen of its own, about
    4.7 s each, with the RAM good too; then the next round. No words
    yet, no serial. A POKEY that is there with a part bad (timer 4 dead)
    keeps its keys and goes on as before. The hand-over itself refuses
    with POKEY out, so a POKEY lost in the middle of a round never
    reaches the suite.
  - **Deployed builds:**
    - **v0.16.29** (2026-12-21): the three ways (the three-ways plan's Tasks 0-9b and the final fix wave): every function of every prompt, in every format, answers to one key, one console key and one stick direction, each read only once its chip answers; the dead test hands its input status to the suite and reaches it with any chip out but bank 1; an input still down 8 s after its press is dropped with the friendly warning; the 8k tapes but the sound one load in two parts; POKEY out goes on by START or the stick (task POG). 0 known gaps. Reviewed before the deploy.
    - **v0.16.28** (2026-12-19): each phrase on POKEY, then again on the console speaker, never both at once (Mike: v0.16.27's words sounded rough on the MiSTer); the no-RAM rounds about 9 s longer; with POKEY out the speaker alone.
    - **v0.16.27** (2026-12-18): the ROM phase reads in a loop around its table (59 read banks become three: room for the audio), and the flow-first plan's Task 19 (the tapes and disks read a key only after its chip answers, skip a key held from the start, say `NOT TESTED` with a part out).
    - **v0.16.26** (2026-12-15): the flow-first plan's Task 18: the cartridge's tests with a part out say `NOT TESTED` and name the part, every wait ends by an input the fault leaves, test 7 in a bank of its own.
    - **v0.16.25** (2026-12-15): the flow-first plan's Task 17: the cartridge's suite reads a key only after its chip answers; a key, START or stick held from the start is warned of, named (`HELD:`) and ignored.
    - **v0.16.24** (2026-12-15): the flow-first plan's Task 16: with RAM every OS chip is read 16 times, each after its own wait (ROM stability).
    - **v0.16.23** (2026-12-15): the flow-first plan's Task 15: with no input left, or GTIA out, the dead test goes on to the full diagnostic by itself; with no RAM, SELECT or stick down starts the whole round again.
    - **v0.16.22** (2026-12-15): the flow-first plan's Task 14: an input held in the dead test is shown (`HELD:`), warned of and ignored, never a block.
    - **v0.16.21** (2026-12-14): the flow-first plan's Task 13: the dead test reads each input only after its chip answers.
    - **v0.16.20** (2026-12-14): the flow-first plan's Task 12: the words on the console speaker too, the speaker's round's end in a second bank.
    - **v0.16.19** (2026-12-14): the words remade in a natural voice (Kokoro's af_heart), through the hello's filter; the pass keeps its 15 s.
    - **v0.16.18** (2026-12-14): room: the seven ROM turns' first steps share one bank (six more banks free); test 1's self-check reads the plain banks too.
    - **v0.16.17** (2026-12-13): room: three relocations free three cartridge banks (the hello into the speech bank, the chip test's code into test 2's bank, the plain show in 6 banks instead of 7; the dead test now starts in bank 4); nothing seen or heard should change: if anything looks different, it's a bug (look at POKEY's turn first: its bank runs 3 bytes of code the other turns already ran); 2 known gaps. Reviewed before the deploy.
    - **v0.16.16** (2026-12-13): with the PIA the only bad part, the bad-PIA round's own results hold about 6 s (3.6 s before), then the part lines; the 8K standalone is unchanged (it tests the RAM only: it never had the VCOUNT check v0.16.12's note said it kept); 2 known gaps. Reviewed before the deploy.
    - **v0.16.15** (2026-12-13): the flow-first plan's Task 11: with POKEY out every result shows while its beep code plays, then the ROM lines; with POKEY's timer 4 dead the keyboard and the words keep working, "check the power supply" still comes first when other parts are bad too, and a timer 4 that dies in the middle of a round no longer stops it where bank 1 was proved (with no RAM it still can: a known gap for Task 15); POKEY lost mid-round on an XL no longer freezes the pass. 2 known gaps. Reviewed before the deploy.
    - **v0.16.14** (2026-12-13): the PIA probe reads PBCTL and the stored bank result twice before it trusts them; if the two reads differ, the PIA is treated as bad for the rest of the round. One misread of a flaky PIA can no longer give a false `DEAD TEST -- PASS` with bank 2 bad. 1 known gap. Reviewed before the deploy.
    - **v0.16.13** (2026-12-13): the flow-first plan's Task 9: with the PIA bad, the round names the OS ROM and each chip line by line, with the PIA's own line last, and a key pressed during a line goes on; the PIA probe no longer writes back what it read from a bad PIA (on an XL with a dead-register 6520 it used to switch the OS ROM out and show a false `OS ... BAD BIT 0`); a PIA that fails a probe in the middle of a round makes the rest of that round a bad-PIA round; 1 known gap left (14 at v0.16.1). Reviewed before the deploy (three fix rounds).
    - **v0.16.12** (2026-12-13): VCOUNT's one-cycle top: on a frame's last line VCOUNT reads 131 (NTSC) or 156 (PAL) for one cycle (Altirra's manual and source, the fault core's ANTIC agree), and a read landing there made the ANTIC check fail a try on a good machine (`TRIES 2` or `3`; all three would read `ANTIC BAD`). Stage A and the suite's chip check now count those reads and accept them only once a frame, so a stuck VCOUNT bit is still `ANTIC BAD` (PAL bits 0 and 1 stuck at 1 are caught now too). Found by the co-sim's lockstep. (This note said the 8K standalone keeps the old check: it has no ANTIC check at all, task MR.) 12 known gaps. Reviewed before the deploy.
    - **v0.16.11** (2026-12-13): the flow-first plan's Task 8: a bad PIA's round reads no PIA (its own banks; only the PIA probe touches it) and, with bank 1 proved, a key goes on to the suite from the round's results (the old gate is gone); the lines after that round still read the PIA until Task 9: press during the round's results (the tune), not during the part lines; 12 known gaps (14 before: three cured, one found and pinned to Task 9). Reviewed before the deploy.
    - **v0.16.10** (2026-12-12): the specific-diagnoses plan's D4: with bank 1 bad and the RAM above it good (or a hole, or the first RAM board out), row 22 reads `NO GO (BANK 1) SELECT=TONES OPTION=FLASH` in place of `NO RAM ...`; `NO RAM` only when no bank has good RAM; the same 14 known gaps. Reviewed before the deploy.
    - **v0.16.9** (2026-12-12): the specific-diagnoses plan's D2: POKEY's fault named by part (`POKEY      BAD: NOT THERE`, `RANDOM`, `TIMER 1`, `TIMER 2`, `TIMER 4`, two parts at once), on the turn, the results page and the serial line, and in words ("pokey timer four bad", "pokey random and timer one bad"); with no RAM and timer 4 dead the speaker's round now goes on to the chip turns after the code, as with POKEY out; the same 14 known gaps. Reviewed before the deploy. The co-sim tools merged in (no change to the images).
    - **v0.16.8** (2026-12-12): the words stored with holds (run lengths): 28 word banks -> 22, 8 banks free for the specific diagnoses' words; every word plays the same samples on the same scan lines, so they should sound exactly as before; the same 14 known gaps. Reviewed before the deploy.
    - **v0.16.7** (2026-12-12): the specific-diagnoses plan's D1: several faults at once read `MANY FAULTS: CHECK THE POWER SUPPLY` on row 20, and "check the power supply" is spoken first (with POKEY out: the loop's first screen, no words yet); the same 14 known gaps. Reviewed after the deploy.
    - **v0.16.6** (2026-12-12): the flow-first plan's Task 7: the suite's boot writes the PIA failsafe too
      (the cartridge proves the PIA with P_PIAF before its machine test, reading PACTL and PBCTL first
      on every way into bank 0; piachk on P_PIAF; the boot disk's loader writes PORTB only where it
      answers); the same 14 known gaps. `.car` md5 77eb6949.
    - **v0.16.5** (2026-12-12): P_FRAME's climb counts only the tries where VCOUNT stood (room at the MiSTer's 16x); the guide's turbo note says what 8x and 16x do (POKEY's checks have room to 4x only: turn the turbo off for the dead test); the same 14 known gaps. `.car` md5 024051fb.
    - **v0.16.4** (2026-12-12): P_FRAME reads VCOUNT once a try, so its answer is the same at the MiSTer's turbo speeds; a POKEY-out turn asks P_POKEY0 before the kernel show; a RAM-good POKEY-out turn stays silent (no wrong words) until Task 12; the same 14 known gaps. `.car` md5 ce233874.
    - **v0.16.3** (2026-12-12): P_FRAME reads VCOUNT past the line's end (a good machine's no-RAM lines no longer flip between the kernel and the plain show); the freeze when POKEY is lost during a pass on an XL/XE listed as a known gap (14). .car md5 ae90d586.
    - **v0.16.2** (2026-12-12): with POKEY out the dead test stays and loops its tests by itself,
      one per screen (about 4.7 s each), reading no input (Mike's F14); the plain show (the ROM lines
      with POKEY's timer or the frame clock out). No words with POKEY out yet. 13 known PIA gaps.
      `.car` md5 c8670207. Reviewed after the deploy (a fix would be v0.16.3).
    - **v0.16.1** (2026-12-12): Task 6 (a failsafe PIA probe before the RAM test;
      the RAM test stores nothing in a bad PIA) with its two fix rounds; 13 known
      PIA gaps, listed in the guide's "This build's known gaps". `.car` md5
      bfb694d8.
  - **The plain show** (the flow-first plan's Task 10, built first by
    the POKEY-out plan; the 8 Mbit cartridge, with no RAM): a ROM-phase
    line goes on with POKEY's timer or ANTIC's frame clock out. Before
    each line the dead test asks whether ANTIC counts lines and frames
    (`P_FRAME`) and whether POKEY's timer runs (`P_TIMER`), and while the
    line is up it looks once a frame at a heartbeat (timer 4) before the
    line's time (timers 1+2). If any of it fails the line is on a plain
    screen, the title and the line from a display list in ROM, for a
    time the processor counts (1.5 s, then 3 s), in new banks of its own
    (six; the word banks and the three after them moved up by six). The
    words play when POKEY is there and WSYNC gives the line clock
    (`P_LINE`, timed on POKEY, so a stuck VCOUNT keeps its words).
    POKEY's own line starts with the round's POKEY probes and no longer
    waits on ANTIC's frames. `sim.py --noantic`, `--pokeyt4from`.
  - **Build numbers** (2026-12-12; Mike: "v0.x is release and pushed
    version where v0.16.x x is a change round locally"): every deploy to
    the share gets the next build number, v0.16.N, shown on every title
    row (the suite's, the dead test's and its serial title line, the ROM
    map's) and in every release file's name
    (`diag-cart-8mbit-v0.16.1.car`); the share keeps the older ones. Only
    `python tools/build.py --deploy` (or `tools/bench.py --build
    --deploy`) deploys, and it raises the number; a plain build no longer
    deploys. A number never holds two builds (the deploy refuses a number
    the share holds with other bytes), a build that fails puts the number
    back, and every deploy prints the dead test's known gaps. The longest
    titles (some of the 16K tapes' screens; from v0.16.10 also the disk
    set's RAM disk, which has no room for the second digit) leave the
    version out. The 8K standalone's title row carries the number too,
    its fill shorter by it: its other bytes are as before.
    `tools/buildtest.py` checks the deploy's rules. v0.16.1 is the first.
  - **Every wait counted** (Task 1; the cartridge's dead test): no loop
    waits on a chip's answer alone. `WAITVC`, `WAITFR`, `FRAMES` and the
    frame kernel count their tries, paced by WSYNC. With ANTIC's VCOUNT
    stuck the round goes on (the screen scrambled, `ANTIC BAD`). The 8K
    standalone keeps its uncounted waits (no room): it still stops at
    its first screen. `sim.py --vcountstuck`.
  - **The hand-over with no OS ROM routine** (Task 8; Mike: "don't use
    the roms use your own routines"): the dead test jumps to the suite
    in bank 0 itself. The suite has its own font (bank 0 in ROM, banks 1
    and 2 a copy in RAM), sets the PIA itself, and tells the machine by
    whether PB0 switches the OS ROM (`MACHTEST`: 12 of 16 bytes, 6 bits
    or more). The long memory test's clock is polled from VCOUNT, so no
    NMI vector sits in RAM and page $FF under an XL/XE's OS is tested.
    On Mike's 800 with the $E000 chip out it goes on. `sim.py --romtrap`,
    `--font`.
  - **The PIA's register selects** (Task 2): DDRA and DDRB are given
    different values at once and swapped, the control registers checked
    after each, so a PIA whose A0 (its RS1, pin 35) or A1 (RS0, pin 36)
    doesn't reach it is `PIA BAD`, with no RAM `BAD: REGISTER SELECT`.
    An A1 fault from power-on is named once at most, with no RAM (D3's
    FX12, below); phase 1 names it every round. `sim.py --piaa0`,
    `--piaa1`, `--piaaat`.
  - **The speaker with POKEY out** (Task 3): the show bank's probes
    (`probe.asm`: `P_POKEY0`, RANDOM $FF 8 reads running with SKCTL 0,
    the first read 87 cycles after the write; `P_TIMER`, timers 3 and
    4's IRQ bit up, down in time, up again) pick the tune or, on a miss,
    the same code on GTIA's speaker (CONSOL bit 3) by counted loops, with
    the line `POKEY BAD: BEEPS ON THE SPEAKER`. A steady or varying bus
    can't pass both. Good on Mike's 800 and 800XL. `sim.py --nopokey`,
    `--pokeyt4dead`, `--turbo`, `--seed`; its good POKEY's init mode as
    the Altirra manual has it.
  - **Test 1 only on RAM that passed** (Tasks 4 and 4b; Mike: "crc32
    only if ram is stable"): on the cartridge, the 32k+ tape and the
    boot disk, after a RAM fault no ROM is read and every line says `NOT
    JUDGED: RAM FAULT` (yellow, not counted as run); with the RAM test
    skipped (S), `RAM NOT TESTED` and yellow. The boot disk's results
    page and final are their own piece (RESULTS, 34 sectors). The tape
    sets and the disk set ignore the rule (a power cycle between loads).
  - **Test 1 reads every ROM twice** (Tasks 5 and 5b): a chip whose two
    reads differ is `UNSTABLE` (its item, as unknown). The cartridge
    takes the CRC32 twice; the tapes and disks with room take a CRC-8
    with the first read and the CRC-8 alone the second time (Mike: "crc8
    is sufficient"), and an XL/XE's `$E000` half is read only when its
    halves are shown, so an XL/XE with BASIC is back to about 7.5 s on
    tape and disk.
  - **The cartridge's count can be skipped** (Task 5; Mike: "the cart
    check takes a lot of time so it should have a skip"): START, or fire
    on a stick in port 1 or 2, each on its own once seen up since the
    count began. `DIAG CART  SKIPPED AT BANK n`; the result is yellow and
    reads `TEST 1 SKIPPED`, on the menu and the results page `1 ROMS
    SKIPPED` (Mike: 'say "skipped"'). Test 3 moved to cartridge bank 2
    for room. `sim.py --con KEY:time:hold`, `--joy FIRE2`.
  - **The serial console** (Tasks 6 and 7; the cartridge's dead test
    only): every line as text out of the SIO port's DATA OUT at 9600
    baud, 8N1, CR LF (9,623 baud NTSC, 9,535 PAL), each byte 2,178
    cycles after the last by a counted delay, COMMAND left high. A pass:
    nine lines once. A fault with RAM: its lines every round, inside the
    dark spell its words make. No RAM: the title, the RAM line, the
    verdict, then each ROM line and chip line as its turn shows it. The
    console bank is bank 88; the word banks are 89-114, 13 banks free.
    A row's send ends at column 40 whatever its length byte reads.
    `sim.py`'s `serial:` lines, `OVERRUN`, `BADCLOCK`, `--stuckat`.
  - **The final review's fixes:** stage A's POKEY check starts with
    `P_POKEY0` (with the RAM good a dead POKEY on a varying bus passed
    half the time: green and the charge); a test run again and left with
    X has no result (`mr_t` clears its `MRUN` bit: a failed test 3 read
    PASS); a simulator run that dies fails its check, and 13 checks that
    asked only for things not to be seen each ask for something seen.
  - **Mike's MiSTer fault run (D3,
    `docs/superpowers/specs/2026-11-30-signals-and-mister-fixes-design.md`):**
    - **A dead timer 4 is a fault** (FX1; ruling R41 reverses R39): with
      POKEY's timer 4 dead the speaker's screen said `POKEY BAD` over a
      green border while the speaker played the charge. Now stage A's
      POKEY check runs `P_TIMER` after `P_POKEY0` (row 12 `POKEY BAD`
      for a timer 4 that fails there and runs again later), and the
      speaker loop, with the RAM good, sets stage A's POKEY bit before it
      starts: a red border and POKEY's code (doom, six long, one short,
      the end), never the charge, whose tones the speaker no longer has.
      START still goes on. Stage A's RAM code may now run to B+$1BFF
      ($1700 bytes, was $F00), its CRC routines first, so what runs with
      an XL/XE's self-test ROM in stays below $5000. `sim.py
      --pokeyt4until`; `spk-t4dead-fault`, `a-t4early`, `a-pokeydead`.
    - **`UNSTABLE` with RAM too** (FX7; Mike: "crc32 should also do a 2
      pass crc8 to report unstable like the no ram"): stage A reads each
      OS chip a second time, into a CRC-8 alone, and compares it with the
      CRC-8 its first read made beside the CRC32. Two that differ give
      the no-RAM reader's row letter for letter (`OS $E000   UNSTABLE`,
      no CRC; on an XL/XE `OS XL/XE   UNSTABLE`), a fault, spoken as the
      chip's letter and "unstable". It comes before `NOT THERE`, so a
      chip out on a real 800's random bus reads `UNSTABLE` almost always
      (1 time in 256 the reads agree: `UNKNOWN`); with the socket's bus
      steady it is still `NOT THERE`. With RAM the chip is read whole
      twice, with none each byte twice in a row, so the two can differ for
      a slow fault until D7. A good machine hands over 0.26 s later on a
      400/800 (17.45 s), 0.50 s on an XL/XE (18.20 s). `a-romflaky-e`,
      `-d`, `a-xl-romflaky-c`, `a-nochip-e-noise-s1..12`,
      `a-unstable-b2page`, `stagea-time`.
    - **The hand-over checks the PIA first** (FX2; ruling R42, until
      phase 1): with the PIA out on a random bus (a real 800's, the
      fault core's 400/800 and 130XE settings) the dead test read "RAM
      passed" and, with GTIA out too, START by chance, and went on to
      the suite with bad RAM (Mike's overvoltage run). Now every way on,
      a press or a pass's end, first runs the ROM phase's PIA check
      (`P_PIAX`, no RAM; it writes only DDRA and DDRB and puts them
      back, so an XL/XE's memory switches don't move); with the PIA bad
      nothing goes on, even a select fault with good RAM, and the round
      starts again. With the RAM good and the PIA bad the keys row says
      `NO GO ON (PIA) SELECT=TONES OPTION=FLASH`. A PIA whose A0 line
      lets go only after the dead test checked it is named there (R50):
      the chips' row turns to `PIA BAD` on the screen and the serial
      console, and a pass's end turns to the PIA's fault, its code and
      "P I A bad" (before, the pass replayed for ever). The hand-over
      is in the show bank alone (R52; stage A's banks have 504 bytes
      free).
      `go-nopia-noise-*`, `go-overvolt-*`, `c-pia-*-key` (both machines),
      `keys-pia-bad`, `ho-pia-names`, `go-pia-late-800`, `-xl`,
      `go-nopia-pass-*`, `go-pia-ok`.
    - **The suite's frame waits counted** (FX3; Mike: with `ANTIC BAD` a
      key still goes on): with VCOUNT stuck the suite's frame wait never
      ended, so a key after `ANTIC BAD` went on to a blank screen that sat
      there. Now every wait on VCOUNT in the suite is counted (256 tries
      of two lines a side, then on): `vsync`, test 7's (its bare poll in
      a two-byte count: the match a few cycles later at most; the bands
      to be looked at on hardware), the long memory test's
      refresh check and sweep, and the ROM map's turn back to the screen.
      A test that times by frames (2 to 5, and the "hello"'s wait in 6)
      with no frame clock fails at once with its sound (item 8), and the
      final result is a fault; keys are still answered. Its result line
      says `NO FRAME CLOCK` where there is a picture (VCOUNT counting but
      short of the frame's end); with VCOUNT stuck there is none, so the
      sound is what you get. `diag-8k-03-input` and `diag-8k-memtest`
      have no room and keep the old waits (build.py prints it).
      `vc-stuck0`, `vc-stuck200`, `vc-stuck0-final` (on to the final
      result), `-xl`, `vc-top110`, `-xl`, and a `--static` rule: no loop
      reads VCOUNT without a counter.
    - **The cartridge's suite checks the chips again** (FX5; Mike's fault
      run: after the dead test had called a chip bad, a key went on and
      the RAM summary said `ALL PASSED` with the charge; his A 4: a key
      still goes on past a chip fault). After its RAM test's last bank
      the cartridge runs the dead test's quick chip probes again, its own
      result in its own RAM, never a remembered flag: ANTIC (VCOUNT's
      top), GTIA (its PAL flag agreeing with the frame, then player 0's
      collision with the text, PF2 alone on eight reads running and none
      on eight after HITCLR: a GTIA that isn't there, reading a random
      byte, can't pass it, as the first build's one read each way could
      about 1 time in 256; skipped with no picture or ANTIC bad), POKEY
      (the dead test's two probes, RANDOM changing, timer 1)
      and the PIA (`piachk`: it reads PACTL and PBCTL before it writes
      either, so with A1 at 0 nothing lands in an XL/XE's memory
      switches). A part bad: the summary's line `RAM PASSED  POKEY BAD`
      (the parts in the tree's order), never `ALL PASSED`; red, the doom,
      the part's code as the dead test plays it (four long for the PIA,
      six for POKEY, seven for ANTIC or GTIA, one short, the low end
      beep), never the charge or a green border; the menu's line 0 says
      `FAIL` and the results page's line 0 names the part, and the final
      result is a fault. With the RAM failed too, every part is named as
      well: the summary's `RAM FAILED  GTIA BAD` over the RAM's detail
      (its code the RAM's first, then the chip's), and the results page's
      line 0 after the bad banks (`FAIL 2 GTIA BAD`), or on a line of
      their own, `0 OTHER CHIPS`, when the line is full. It also catches
      the PIA's A1 line letting go after the dead test (the fault core's
      "PIA A1 at 0/1 from 30s", which went undetected). The probes run
      from a bank of their own, the chips' bank (115, after the words:
      no other bank moved), with a copy of the suite's font for the
      screen it runs under; test 1's self-check counts it (88 banks; 89
      with test 2's bank, FX9 below).
      Bank 0 has 602 bytes left before its font. Stage A's frame wait and
      its older POKEY checks are one copy with the suite's (`probe.asm`'s
      `FRAMESX`, `P_POKEY1`), every dead-test image byte for byte as
      before. The RAM formats keep what they have.
      `ho-gtiadead`, `ho-vctop128`, `ho-pokeydead`, `ho-nopokey`,
      `ho-t4dead`, `ho-pia-a1-30`, `ho-pia-a1h-30`, `ho-t4pia` (each
      with `-xl`), `ho-xl-piaa0h`, `ho-piaa0h-800`, `ho-gtiadead-final`,
      `ho-ramgtia`, `ho-ramchips-row12` (each with `-xl`), `ho-nopokey-noise-s1..6`,
      `ho-nopokey-xe-s1..6` (`sim.py --nopokeyat`), `ho-nogtia-noise-s1..6`,
      `ho-nogtia-xe-s1..6`, `ho-nogtia-noise-old`, `-xe-old` (`sim.py
      --nogtiaat`; the simulator's collisions PF2, as GTIA's), `ho-none`,
      `-xl`, `self-poke-chip`.
    - **The PIA before the machine test** (FX8; ruling R43): with the
      PIA's A0 line not reaching it on an XL/XE, the dead test's machine
      test couldn't reach port B, took the XL/XE for a 400/800 and read
      its OS as three `UNKNOWN` chips, and the round played and spoke
      that ("rom bad"), never the PIA, though row 12 said `PIA BAD`
      (Mike's MiSTer answer 6). Now stage A checks the PIA first, and
      with it bad the OS isn't judged, on either machine: the OS row says
      `OS        NOT CHECKED` (on the PC too), the rows under it are
      blank, and the code and words are the PIA's (four long, one short,
      "P I A bad"). Stage A's banks have 310 bytes free; a good machine
      hands over a frame sooner (17.44 s, 18.19 s on an XL/XE).
      `a-xl-pia-a0`, `-a0h`, `c-pia-a0`, `ho-pia-names` (now on A0 at 0).
    - **`WRONG SET` only for a real mixed board** (FX11): with no RAM
      on a 400/800, a good $F000 chip was called `REV B NTSC WRONG SET`
      ("F wrong set") when the $E000 chip was out or failing, and a
      good $E000 chip when $F000 was failing: anything in the other
      socket but its own set's chip counted as another set. Now the
      line says `WRONG SET` only when the other socket's reading is
      another Atari set's chip; with the other chip missing, bad or
      unlisted this chip says `PASS`, and the other chip's own line
      names its fault. (The other chip is told by one CRC-8, so a
      failing chip's reading passes for another set's 3 times in 256,
      for that round.) Read banks 72 and 81 only.
      `rid8-nochip-f`, `-noise`, `rid8-flaky-f`, `rid8-flaky-e`,
      `rid8-mix-repl`; `rid8-wset` as before.
    - **The suite checks the PIA before its machine line, and test 1
      checks port B as a live port** (FX9): on an XL/XE with a PIA select
      fault the suite took the machine for a 400/800 (`FOUND: 400/800
      RAM 48K`), and its tests then failed the OS; and with the PIA's A1
      at 1 after the hand-over (the fault core's "PIA A1 at 1 from 30s")
      the summary said `7 BANK 4 $C000-$FFFF  NOT FOUND` and test 1
      `OS XL/XE unknown`, `TEST 1 fail, ITEMS 3`: the PIA's fault blamed
      on the RAM and the OS ROM. Now every program's start runs the PIA
      check (`piachk`: it reads the control registers before it writes
      any) just before it reads the machine; with the PIA bad the line
      reads `FOUND: ? (PIA BAD)  RAM 48K  NTSC`, nothing switches port B,
      and test 1's OS lines say `NOT CHECKED (PIA)`. Each switch of port
      B (test 1's self-test ROM, BASIC and the XEGS's game, the RAM test's
      bank 4) reads the bits it changes before (what it knows is there)
      and after (the new value), never the value it just wrote back: one
      that fails leaves that part `NOT CHECKED (PIA)` (bank 4's row
      `NOT CHECKED`), never an OS fault or `NOT FOUND`, and test 1's
      result "not every test ran" (yellow). Too big for some images,
      which keep the old way: `diag-8k-01-ram`, `-02-rom`, `-03-input`,
      `-06-video`, `diag-8k-memtest` (and their disks), the boot disk's
      RAM piece for 8K machines and the cartridge's long memory test
      (build.py prints which). On the cartridge test 2 (the keyboard)
      moved to a bank of its own (116, after the chips': no other bank
      moved) to make room in bank 1; test 1's self-check counts 89 banks.
      `t1-xl-pia-a1h-30`, `t1-xl-30-none`, `found-xl-pia-a0`,
      `found-800-pia-a0`, `found-xl-good`, `found-800-good`, and a
      `--static` rule: in every image with it, `jsr piachk` just before
      `jsr detect`.
    - **The words, as built** (D3 Task 11). The guide's beep code and
      colours say what the build does: the suite plays its beeps on the
      console speaker too, all at one pitch (about 980 Hz), so there the
      lengths are the code; the ROM test's short beeps count each failed
      item's number; the final result plays the doom, then the ROM
      test's and the RAM's codes (each bad bank's number in short beeps),
      and the doom alone for any other test; the pass's long green beep
      per bank or test, 2 s after the charge and then every 5 s, is
      listed; a bad image checksum is the doom, one long, the low beep;
      which colours come with a sound. The dead test's code table gives
      each code's tones, and a note says which one fault a round is
      beeped and spoken, in what order. With POKEY out and the RAM good
      the speaker plays one part's code: POKEY's, or an OS chip's,
      ANTIC's or GTIA's in its place. **FX12:** with the PIA's A1 line
      broken from power-on and no RAM, the docs said the PIA's line never
      comes; it is named at most once: where the empty bus reads anything
      (a random byte, or $FF) once, about 41 s after power-on on a
      400/800 and 47 s on an XL/XE, and where it holds the last byte
      read, never; then the round stops (a still screen, the red flash's
      colour, one note held) until phase 1. `rid-pia-a1-noram`, `-xl`,
      `-xe`, `rid-pia-a1-noram-quiet`, `-xl` (covers; `deadtest.py`'s
      new `still()`). DEVELOPMENT.md's "The MiSTer fault core" says
      what the D3 cartridge does there, by machine (FX6's diag side; the
      core's own docs have the full table). The README's ROM map path
      drops `carts/` (the ROM map stays out of `carts/`).
    - **The whole-D3 review's fixes** (rulings R65-R69). **A bad PIA is a
      fault on the tapes and disks** (R65): with the PIA found bad at the
      start (`FOUND: ? (PIA BAD)`) the RAM summary still said
      `ALL PASSED`, green with the charge. Now it says
      `RAM PASSED  PIA BAD` (`FAILURES: 1`), red with the doom; the menu's
      line 0 says `FAIL`, the results page's line 0 `PIA BAD`, and the
      final result is a fault (the long memory test: below). **Bank 4 `NOT CHECKED` is not a pass**
      (R66): with port B not switching the OS out the summary said
      `ALL PASSED` under that row; now `RAM PASSED  BANK 4 NOT CHECKED (PIA)`,
      steady yellow and one chirp (not complete, not red: the RAM isn't at
      fault), going on by itself after three rounds as before. Checks:
      `found-xl-pia-a0`, `found-800-pia-a0` (more asked), their `-final`
      twins, `t1-32k-xl-pia-a1h-8`. **GTIA out on an XL/XE** (R67):
      `ho-nogtia-xl` (the $FF bus, where the suite's collision reads
      decide) and `a-nogtia-xe-s1..12`, both covers. **The speaker's guard
      checked** (R68): `spk-pokeylate-fault`, `-xl` (POKEY lost by
      `--nopokeyat` after stage A passed it: only the guard names it; with
      the guard out both fail). The docs (R69): the guide and the README
      describe the empty bus by machine, not by the MiSTer's settings; the
      parts of 0.16 not yet tried on a real machine are listed; test 7's
      waits are a few cycles later at most, not "to the cycle".
    - **The long memory test with the PIA found bad is a fault** (ruling
      R72; `diag-16k-memtest`, its disks and the boot disk's; the
      cartridge's has no room for the PIA check). Under
      `FOUND: ? (PIA BAD)` it still ended `ALL PASSED`, green with the
      charge, and R cleared the PIA's result (the next run then named an
      XL/XE a 400/800). Now the border is red from the start, the pass's
      end (heard with no picture) is a red flash and the doom's first
      note, and with no RAM error the summary says `RAM PASSED  PIA BAD`
      and the doom plays; R keeps the result. R also clears the last
      run's results and first errors now, as it was meant to (its loop
      stored one byte, the PIA's result). The passes and the log are as
      before. Checks: `mem-xl-pia-a0`, `mem-800-pia-a0`, their `-nopic`
      twins, `mem-xl-retest`, `mem-800-retest`, the covers
      `mem-xl-good`, `mem-800-good`; and `t1-32k-xl-pia-a1h-8` now also
      wants bank 4's chirp.
  - **The signals (the same design's "signal grammar"), the table data**
    (its Task 13; Mike approved these sounds; v0.16's are to be kept as
    named alternates, its Task 14b):
    - **The closer is 1.2 s** (was 0.6 s), twice a long beep, so the end
      of a code can't be taken for a "where" beep, on the speaker either.
    - **1.4 s of quiet after the doom** (was 0.41 s) before a code's
      first beep.
    - **The pass beep per bank is short and high:** G5 (780 Hz, the
      charge's last note) for 0.2 s with its green flash; it was the
      fault's "where" beep, 440 Hz for 0.6 s.
    - **"Not complete" has its own sound, the notice:** long, short,
      long, all at C5 (523 Hz), the border steady yellow, through its
      gaps too (the design's row 7; ruling R73: it first went black
      between the notes where the picture wasn't confirmed, as on the
      RAM summary): the system tests' "not every test ran" and the RAM
      summary's bank 4 `NOT CHECKED`. It was the start-up chirp, which
      now only says the program is running. One macro plays it for both
      (`NOTICE`). Checks (R73): `rep-notice`, its new XL/XE twin
      `rep-notice-xl` and `t1-32k-xl-pia-a1h-8` want no black border
      during the notice.
    - **In the dead test** the closer and every gap are timed on POKEY's
      15 kHz clock (its 64 kHz count ends at 1.02 s): the closer at AUDF
      35 there (218 Hz), each note's clock written before it starts (so
      the doom's first note after the fault round's wait no longer
      starts at a quarter of its pitch). On the speaker the closer is
      213 Hz (256 periods are 1.2 s) and the quiet is counted in half
      units. The unused "siren" pitches are gone from `hw.asm`.
    - **No room, the older sounds:** the 8K standalone dead test keeps
      its 0.6 s closer and 0.41 s after the doom (its image is
      byte-identical), and `diag-8k-03-input` (tape and disk) the chirp
      for "not complete" (`build.py`'s `NONOTE`; the build prints which).
    - Checks: `notes()` and `notegap()` (`carttest.py`: voice 1's notes,
      each one's pitch and length); `beep-closer`, `beep-doomgap`,
      `spk-closer` (each with `-xl`); `rep-closer`, `rep-passbeep` (each
      with `-xl`), `rep-notice`; `t1-32k-xl-pia-a1h-8` wants the notice;
      the speaker checks' closer 213 Hz.
  - **One file for the signals** (the same design's G11, "one file makes
    the code's tables, the guide's tables and the checks' expectations";
    its Task 14a): `src/common/signals.txt` holds every sound and colour
    and every code, one row each, as built. `tools/mksignals.py` makes
    from it the tone tables (the suite's `tt_*`; the dead test's `sk_*`,
    its clocks, and its speaker's lengths and quiet) and the checks'
    expectations (`build/signals.json`); `build.py` runs it before
    anything is assembled. No tone table is written by hand now (the 8K
    standalone keeps v0.16's sounds: its tables from the alternates, the
    next entry). Every image is byte-identical:
    the proof that the tables are made exactly. Checks: `sig_notes`,
    `sig_beeps` (`carttest.py`), and the code-sound checks (`beep-*`,
    `spk-*`, `rep-*`) take their sounds from the file; `sig-json`. The
    guide's tables from it come next (Task 14b).
  - **The guide's tables from the signals file; G2 and the positions
    checked; v0.16's sounds kept** (the signals' Task 14b; the design's
    G11, G2 and "Keeping v0.16's sounds", Mike's answer 15). The guide's
    colour table, beep code table and the dead test's code table are
    made from `src/common/signals.txt` (its new `[guide]` section),
    between markers, and the build stops when one differs: made first
    from the guide's own text, which is unchanged. The build also stops
    when two messages share a rhythm that no list names (G2: every code
    and every two faults played together, with the design's tries; the
    v0.16 clashes Tasks 15 and 16a end are listed) or a dead-test code
    needs more than 31 tune positions. v0.16's four changed sounds (the
    0.6 s closer, 0.41 s after the doom, the long pass beep per bank,
    the chirp for "not complete") are kept in the file as named
    alternates: `tools/build.py --signals v16` puts them all back,
    `--signal closer=v16` one, and every build assembles them (the rot
    check). The 8K standalone dead test's tables are made from three of
    them now (its image byte-identical), so no tone table is written by
    hand anywhere. Every image is byte-identical. Checks:
    `deadtest.py --static`'s signals rule (G2, the positions, the
    guide's tables) and its tables rule (every built tone table, unit
    for unit, as `build/signals.json` has it: ruling R75). The guide's
    "Reading the results" ends with "Where to read more", the signals
    research's sources; the sources list has them too.
  - **The dead test's codes** (the signals' Task 15; the design's rows
    20-29, G4-G6; Mike: the marker with today's numbers, "same 4 is
    consistent", GTIA apart from ANTIC). Each code is one sentence: the
    doom, 1.4 s; for a chip the marker, two blips at 780 Hz (0.1 s each,
    0.1 s apart), 0.4 s; the long beeps; 1.4 s; the short beeps; 1.4 s;
    the closer. A count above four plays in fours with 0.6 s after each
    four (POKEY's six long beeps are four, a gap, two; bit D4's five
    short ones are four, a gap, one). An OS chip's short beeps are its
    part (1 an XL/XE's one chip, 2 $D800, 3 $E000, 4 $F000: was three
    for any part); GTIA has two short beeps, ANTIC one (was one code);
    bank 1 with no RAM is one long beep and the closer (was bank 1 D0's
    code). On the speaker too (POKEY out), the marker at its own pitch's
    tone block. The gaps are kinds of the tune, not positions: the
    longest code is 18 of the 31 positions. The 8K standalone keeps
    0.15's codes (no room; its image byte-identical). The three changes
    are kept as v0.16's alternates (`chipcodes.v16`, `grouping.v16`,
    `bank1noram.v16`: `build.py --signals v16` puts back 0.15's codes).
    G2's list loses the dead test's clashes; bank 1's, the zero page's
    and the stack's bit d share one code on purpose (ruling R78: the
    words and the screen say which page). Checks: `code-*` (each code's
    notes, lengths and gaps from the file, over the first round, with
    `-xl` twins), `spk-code-*` (the speaker, in order), and
    `spk-t4dead-fault` now wants the charge's four notes never, not
    "780 Hz never" (the marker's pitch).
  - **The suite's codes** (the signals' Task 16a; the design's G13 and
    rows 4, 20, 26-31; Mike: "same 4 is consistent"). Several faults are
    each a code of their own with their own closer: the doom once, then
    for each bad bit its bank's long beeps, 1.4 s, its short beeps, 1.4
    s, the closer, 1.4 s (was: a bank's long beeps once, every bad bit's
    short beeps, one closer, 1 s between groups); at most four codes a
    round, the screen has the rest. Every count in fours, the pass beeps
    too (a 130XE's eight banks are four, a gap, four). Test 1's code is
    the marker, two long beeps, the failed item's number short, each
    item its own (was one long, every item's shorts, no marker): two,
    not the dead test's OS chip's one, as test 1's items aren't the OS
    chip's parts. The final result plays each bad RAM bank as its number
    in long beeps and the closer (was one long, then each bank's number
    in short beeps). The cartridge's RAM summary plays a chip's code as
    the dead test does: the marker, the fours, GTIA's two short. Images
    with no room keep 0.15's codes: `diag-8k-02-rom`, `diag-8k-memtest`
    (and their disks) and the boot disk's RAM test on an 8K machine and
    its ROM test (the build prints which), so on the boot disk test 1's
    own result plays 0.15's code and its final result the new; a
    program whose result no code can reach plays the doom alone and
    leaves the codes' code out. Kept as v0.16's alternates: `final.v16` (new), and the
    suite's part of `grouping.v16` and `chipcodes.v16`. G2's list of
    0.15's clashes is empty. The simulator's `--stuck` can be given more
    than once. Checks: `rep-items-3` (and `-xl`, `-spk`),
    `rep-items-cap`, `rep-final-banks`, `rep-t1-code` (and `-xl`), the
    boot disk's `rep-final-banks-disk` and `rep-t1-final-disk` (and `-xl`),
    `rep-passbeep-xe`, and the `ho-*` chip checks each part's code from
    the file.
  - **The chirp, the typing and the loaders' tones on the console speaker
    too** (the signals' Task 16b; the design's G7 and rows 1, 8, 11, 12;
    Mike: "All speaking should be console speaker and sound voice"). Four
    sounds POKEY played alone now sound on the speaker at the same time,
    so a machine whose POKEY is out still beeps: the start-up chirp's
    three ticks (about 2 kHz, 0.04 s apart), the typing's nine clicks
    (about 980 Hz, as the keyboard's click), the too-little-RAM tone (218
    Hz, on and off with POKEY's 220 Hz; POKEY's on time 0.59 s, was 0.60)
    and the boot disk's sector tone (about 240 Hz, VCOUNT's bit 4, with
    POKEY's 220 Hz). No room, POKEY's alone as in 0.15 (the build prints
    which): the chirp on `diag-8k-01-ram`, `diag-8k-02-rom` and
    `diag-8k-memtest` (and their disks); the sector tone in the boot
    disk's ROM piece's loader. A bad load's code (the doom, one long, the
    closer) has 1.4 s before the closer, as every code (was 1.0 s; ruling
    R83). The guide's new table of the speaker's sounds comes from the
    signals file. The rot check assembles the cartridge's bank 0 too (the
    RAM's report with every alternate). Checks: `rep-chirp-spk`,
    `rep-typing-spk`, `rep-needram-spk`, `rep-badload` (each with `-xl`),
    `rep-final-banks-xl`, and the boot disk's `disk-sector-spk` (and
    `-xl`, `-menu`).
  - **Room in the dead test's show bank** (the flow-first plan's Task 1;
    nothing it does changes): the speaker's round with POKEY out moved to
    a bank of its own (bank 117, `spkbank.asm`, after test 2's), with its
    own copy of the hand-over and its PIA gate, and v0.15's unread CRC-8
    table left the show bank: 1,643 bytes free there (was 206), for the
    next tasks. Test 1's cartridge self-check counts the new bank too
    (90 banks), so it still covers that round. The 8K standalone is byte
    for byte as before. The simulator's POKEY gained timers 1 and 2
    (64 kHz, 15 kHz, 1.79 MHz, joined) and IRQST's idle bits ($F7), and a
    timer's IRQST bit, once down, now stays down through another STIMER
    until its IRQEN bit is cleared, as on the chip (timer 4's too).
    Checks: `spkbk-enter`, `-xl`, `self-poke-spk`; `--static` that Y's
    bit 6 is free in the show bank and the speaker's bank.
  - **The dead test loops** (the flow-first plan's Task 2; Mike: "pia a1
    0/1 at 30 goes undetected ... This is why a looping burnin is
    needed"): on the cartridge every round runs the RAM test again, then
    the OS chips' CRC32s and the chips (with a good RAM page; with none
    the ROM phase's lines), shows and sounds them, and starts the next
    round, so a fault that starts late is caught on a later round. A good
    machine no longer goes on by itself after 15 s: its pass is held 15 s
    each round, its keys row says `ANY KEY=GO ON SELECT=TONES
    OPTION=FLASH`, and it loops until a key, START or fire. A round is
    17.4 s on a good 400/800 (18.2 s on an XL/XE), 17.8 s with a RAM
    fault, about 50 s with no RAM (56 s on an XL/XE). A RAM fault still
    never goes on. With the PIA's A1 broken from power-on and no RAM the
    PIA is now named every round where the empty bus varies or reads $FF
    (each round sets the chips as at power-on; it was once, then a still
    screen). A PIA A1 that lets go during a pass's hold darkens the
    screen with one note held, as from power-on (named in the plan's Task
    13). The 8K standalone is byte for byte as before (it tests once). `sim.py --flaky BANK:BIT:P:FROM` (a RAM bit going bad
    from a time on); `--auto` leaves the dead test's pass alone; the
    checks that reach the full diag on a passing machine press a key in
    the pass's hold (`GO8M`, `carttest.py`). Checks: `loop-good`,
    `loop-noram`, `loop-b2d4`, `loop-late-b2`, `loop-late-a0`,
    `go-pass-key` (each with `-xl`).
  - **Each test paints the border with its part's colour while it runs**
    (the flow-first plan's Task 3; Mike: "It could change the screen
    color for each test then if it gets stuck we know where better"):
    each part has a colour of its own (the signals file's part rows: the
    OS white, the PIA cyan, POKEY pink, ANTIC blue, GTIA violet, RAM red)
    and a dark shade of it, its crumb, which a test of the part paints on
    the border as it starts; the result's status or the code's flashes
    take the border back, so if the machine stops, the border's colour
    says where. The dead test on the cartridge: the RAM test (darkest red,
    $30, until Mike says otherwise), stage A's PIA check, OS reads, ANTIC,
    GTIA and POKEY checks, the show's probes, the words, and with no RAM
    the machine test and each line's turn, every round. The suite: its
    RAM test, test 1's reads and the cartridge's chip probes, where the
    image has room (not the boot disk's ROM piece, whose test 1 stays
    yellow). No crumb is a status colour (the build and `--static` check
    it). The 8K standalone is byte for byte as before (no room). The
    guide's "Colours" has the parts' table. `sim.py --cpustop` (the CPU
    stops at a label: a hang). Checks:
    `crumb-order`, `crumb-order-noram`, `crumb-stop-ram`, `crumb-suite`
    (each with `-xl`).
  - **Bank 1's result in the processor; the go-on check reads no PIA**
    (the flow-first plan's Task 4; Mike: "the pia test locks up and is
    not failsafe"): the dead test's RAM test now tests bank 1 first and
    keeps its result (zero page and the stack inside it) in the CPU's
    stack pointer, banks 2 and 3 in the PIA as before. The check that
    lets a press go on (bank 1, zero page and the stack good) reads only
    that, never the PIA, so a PIA that goes bad later can't open or shut
    it; a RAM fault still never goes on. The rows, codes, words and the
    PC's lines read each bank's result where it now is. And a pass's
    words, "dead test pass", no longer paint POKEY's colour on the
    border (it is next to the fault red): the border stays green (Mike's
    friendly-signals rule). With the PIA's A1 broken from power-on and no
    RAM, the PIA is now named every round wherever the empty bus reads
    (where it holds the last byte read, the round stopped at its first
    screen before). The 8K standalone is byte for byte as before.
    `sim.py --storewatch` (the store as each bank is left), port A read
    by its pins (a held stick reads 0 whatever DDRA holds, as on the
    6520). Checks: the `b-*` (rewritten for the new places), `b-b3d2`,
    `store-intact`, `-xl`, `-noram`, `gate-b1`, `gate-b2` (each with
    `-xl`), `pass-nocrumb`, `-xl`; `rid-pia-a1-noram-quiet`, `-xl` now
    expect the PIA named every round; `crumb-order`, `-xl` one POKEY
    crumb, not two.
  - **The PIA write table** (the flow-first plan's Task 5; Mike: "the pia
    test locks up and is not failsafe"; nothing the diag does changes):
    every PIA write the dead test and the suite's boot make, where it
    lands with the PIA's A0 or A1 stuck at 0 or 1 (or no PIA), and what it
    does to an XL/XE's port B (the OS ROM, BASIC, the self-test, a 130XE's
    banks), CA2, CB2 and the interrupt enables, on the fault core's reset
    and on a real 6520's, from the 6520's data sheet and the Atari manuals
    (`.superpowers/sdd/2026-12-01-flow-first/pia-write-table.md`, on disk,
    not in git). With A0 stuck no write moves port B, on either reset (the
    MiSTer's A0 halt isn't the MMU). With A1 at 0 on a real 6520 the RAM
    test's own writes switch the OS ROM out (on a 130XE also its extended
    RAM in), and with no RAM the ROM lines then call every OS region bad;
    the fault core's reset hides this; the next tasks make the PIA's
    writes safe. The simulator gained a 6520's reset (`sim.py --piareset
    real`) and a log of port B's pins (`portb pins:`), and `deadtest.py`
    `pb_safe` (port B's protected pins never 0 in a window) with its
    `--static` self-check.
  - **The PIA checked first, by writes that can't switch anything;
    nothing kept in a bad PIA** (the flow-first plan's Task 6 and its fix
    round; Mike: "the pia test locks up and is not failsafe"): on the 8
    Mbit cartridge each round of the dead test now opens with the PIA's
    check (its crumb on the border), before the RAM test. Its writes are
    $00 and $04 to one address, after reading what is there, so whichever
    register a stuck select line lands them in, an XL/XE's OS ROM, BASIC,
    self-test ROM and a 130XE's banks stay as they were, on the fault
    core's reset and on a real 6520's (before, with A1 stuck at 0 on a
    real 6520, the first writes switched the OS ROM out). Only a PIA that
    passed gets the round's set-up and the RAM test's results for banks 2
    and 3. With the PIA bad nothing more is written to it: the RAM test
    proves bank 1 alone (zero page and the stack with it) and keeps the
    verdict in the processor; a bit dead across the upper 8K of bank 1 is
    a fault, not "an 8K machine" (the upper 8K is left out only where no
    bit stores). The tests after it are told the PIA failed and don't
    check it a second time (`PIA BAD`, `OS        NOT CHECKED`, as
    before). The guide: "A PIA fault can show as RAM BAD". The 8K
    standalone is byte for byte as before.
    **Known gaps in this build, until the next tasks give a bad PIA's
    round its own screens:** with a select fault from power-on, banks 2
    and 3 read `OK` without having been checked; with no RAM, or bank 1
    bad, the PIA isn't named (A0 stuck: a round every 11 s with bank 1's
    code, and with RAM above a bad bank 1 stray RAM rows in rows 9-14; A1
    stuck (at 0 or 1): a dark screen and one held note). With the RAM
    good a select fault shows as before. `deadtest.py` lists them
    (`KNOWN_GAPS`, thirteen checks, each pinned to its misses).
    `probe.asm`'s `P_PIAF`, `stageb.asm`'s `sbns`; `sim.py --ramalias`
    (an address line that doesn't reach the RAM). Checks: `pb-safe-*`
    (20), `np-store-a1-*`, `np-sbns-zp`, `-8k`, `-up`, `-up8k`,
    `-mirror`, `-pass1` (the last four with `-xl`), `crumb-order*` (the
    PIA first), `np-a0-b1bad`, `np-a0-b2bad`, `rid-pia-a1h-noram`, `-xl`
    (known gaps; the last two A1 at 1 with no RAM, from the re-review).
  - **Before phase 0, on the same branch:** the no-RAM ROM phase (each
    OS region and each chip its own turn, shown and spoken, two CRC-8s
    of each region read with registers only; confirmed on a real 800 with no
    RAM); each turn's line held 3 s after its words; the words at 15.7
    kHz in one voice with ramps, no clicks, in 26 banks; the pass held
    15 s in all; the ROM map cartridge (`diag-rommap`); the cartridge 8
    Mbit only (`.car` type 75 and the raw `.bin`; the 128K and the 1
    Mbit image no longer made); test 1 on the cartridge by a table CRC32
    (139 s to 20 s) with a bank counter; the XEGS's whole 32K chip in
    test 1 (Missile Command, CRC32 BDCA01FB); a 130XE's bad extended
    bank 5 caught; the simulator's 800 ROM-board model (`--sockets`,
    `--fight`, `--emptyread`); every suite at once
    (`tools/allsuites.py`). `docs/ROADMAP.md` has each with its spec.
- **0.15** (2026-11-20), against 0.14:
  - **The dead test** (the cartridge; `src/deadtest/`): every bank's header
    carries the OS's diagnostic flag, so at power-on the OS jumps to the
    cartridge before it touches RAM. The dead test (its own banks, from
    bank 5; its own font) tests the RAM $0000-$9FFF with no RAM at all
    (registers and the PIA's direction registers only: two passes, every
    page written before any is read back, rising then falling, so pages
    that answer for each other are caught; zero page and the stack page
    flagged on their own), then, with any good RAM page found (zero page
    not needed), each OS chip's CRC32 named as test 1 names it (`NOT
    THERE` for a floating bus), ANTIC (VCOUNT), GTIA (PAL flag, a
    collision), POKEY (RANDOM, a timer) and the PIA (ANTIC up to three
    tries, its measurements on their own row); with none, each OS
    chip by a CRC-8 in the fault round's pause. Rows picked by rewriting
    ANTIC's display-list pointer between rows, bit boxes drawn straight
    into player 0, the suite's colours and beep codes (a RAM bank and bit;
    an OS chip as test 1's code; a chip by its test number), live keys.
    A pass hands over (the OS cold-starts the suite as before); a fault
    waits, START goes on. Test 1's self-check covers its banks. An 8K
    machine passes (bank 1 `$0000-$1FFF`); RAM at $C000 (a 400/800's 64K
    upgrade) isn't taken for an XL/XE; with ANTIC bad, GTIA isn't judged.
  - **Spoken results** (8 Mbit): 22 words (espeak-ng, `tools/mkwords.py`)
    in a bank each, played through POKEY with no RAM: "dead test pass",
    "bank two bit four bad", "ROM not there"...
  - **The dead test on its own:** `carts/diag-deadtest.car` (standard 8K)
    and `carts/diag-deadtest.rom` (raw 8K).
  - **The 1 Mbit MaxFlash:** `carts/diag-cart-1mbit.bin`, the AtariMax 128K
    cartridge without the `.car` header, for Maxflash Cartridge Studio
    (it loads `.BIN`, not `.car`): Cartridge, Program, Maxflash 1Mbit.
  - The simulator: the diag start and the cold start at the OS's reset
    entry, `.car` type 1, `--hole`, `--nochip`, `--rompoke`, `--carpoke`,
    `--vcounttop`, `--ramc000`,
    PIA DDRA and PACTL/PBCTL reads, POKEY timer 4, display lists rewritten
    mid-frame (text and pictures, a cartridge font, player 0 written
    directly), GTIA collisions (an approximation), the `dead:` line;
    `tools/deadtest.py` (48 checks, `--static`, `--layout`, `--words`).
- **0.14** (2026-11-19), against 0.13:
  - **A cartridge in the way** (the RAM test: the 8k, 16k and 32k+ RAM
    tapes, the disk set's RAM disk, the boot disk from 16K): when the RAM
    reaches $A000 and a cartridge is there (TRIG3 on an XL/XE; on a
    400/800 $BFFC read as 0 eight times with ANTIC off), the 8K under it
    can't be tested. The test warns at once (white flashes, nine clicks of
    noise like typing), tests the RAM it can reach, and with no fault
    never passes: bank 3 says `CART IN WAY`, the result line `CARTRIDGE
    IN: $A000-$BFFF NOT TESTED`, and the result plays the white and the
    typing in place of the charge. The menu's line 0 says `CART IN WAY`,
    and the final code is the partial one. A fault still fails as ever.
    The diag cartridge tests the RAM under itself, so it never warns.
  - **The cartridge on the 8 Mbit MaxFlash** (`carts/diag-cart-8mbit.bin`,
    new): the same cartridge as a raw 1 MB image for Maxflash Cartridge
    Studio's Cartridge, Program (128 banks), with no Maxflash menu. That
    cartridge switches itself off at $D580 ($D510 selects bank 16 there),
    so its three code banks are built with `CART8M`; every bank carries
    the power-on jump to bank 0 (older ones start in bank 127). Tried in
    a real 48K 800: every test, the self-check, the 8K under it. The
    128K `.car` is byte for byte as before. The simulator runs 1 MB
    `.car` files (types 42 and 75).
  - **Test 1 on a 400/800** reads the slot's $BFFC eight times with ANTIC
    off: with nothing there, the bus could read $00 and an empty slot
    showed `BASIC UNKNOWN` (item 2) with 40K or less.
  - **The long memory test:** on a 130XE whose screen had moved to $7C00
    (both lower screen blocks bad), the refresh check printed into
    extended bank 3, a false B8 fault; and on a 16K 600XL the clock's NMI
    was switched on before the RAM under the OS was found to be missing,
    a rare crash.
  - The simulator: `--slot` (a cartridge in an XL/XE's slot) and
    `--dmabus` (the empty bus reads $00 while ANTIC fetches);
    `tools/carttest.py`.
- **0.13** (2026-11-19), against 0.12:
  - **The disk set** (`disk-set/`, new): the 8k tapes as disks, named as
    the tapes (`diag-8k-01-ram.atr` to `diag-8k-06-video.atr`,
    `diag-8k-memtest.atr`), one test to a disk, no menu and no DOS. When
    the boot disk can't get far on a sick machine, each test still boots
    on its own, as from tape. They hold the tapes' own programs, byte for
    byte, so each title bar and `NEXT:` line names the disk to load next.
    With 16K or more the RAM disk loads its part 2 from the disk by
    itself, the sound disk plays the sampled "hello" too (POKEY item 7),
    and the memtest disk runs `diag-16k-memtest`.
  - **The long memory test on a disk of its own**
    (`disks/diag-16k-memtest.atr`, new): it boots straight into
    `diag-16k-memtest`.
  - **The ROM test checks a BASIC cartridge itself:** the tapes and the
    disks run with BASIC in (the OS boots them before it would start
    BASIC, and they never hand it back), so test 1 reads a cartridge at
    $A000 and names BASIC rev A, B or C, as it does an XL/XE's built-in
    BASIC; any other cartridge shows `UNKNOWN` (item 2). With BASIC in,
    the 8K of RAM under it can't be tested (a 48K 800 shows `RAM 40K`).
  - **`diag-16k-03-hello` is the whole sound test** (test 6) with the
    sampled "hello", not the "hello" alone: the same test the disk set's
    sound disk runs on 16K. The hello-only build is gone.
  - **The "hello" recording is packed** to half its size (each sample a
    4-bit step from the one before) and unpacked as it plays, the same
    in every format: `diag-16k-03-hello` loads in about 3 minutes (64
    records, not 92), the boot disk reads 30 sectors for it, not 58.
  - **BASCRC stays** (its disk and its tape), as the BASIC check on its
    own: with the diag cartridge, which can't read a BASIC cartridge, or
    as a second opinion.
  - **The paddle test has no fast scan** (SELECT did it): POKEY's fast
    scan can't read paddles (the counts come out 114 times too high, and
    it turns off the transistors that empty the paddle capacitors, so the
    values freeze).
  - **The video modes page's VSCROL line moves a scan line at a time,**
    up and down: 0.12's jumped 7 lines at the top of its swing.
  - **The long memory test is one march** (16K and up: the cartridge, the
    boot disk, `diag-16k-memtest`): March C- over all the RAM at once
    (`ALL THE RAM, ONE MARCH`), the RAM under an XL/XE's OS included, in
    place of the steps `BANK 1`, 2 ..., `ADDRESSES` and `UNDER THE OS`;
    the separate address test on main RAM is gone (the march finds bad
    address lines). `diag-8k-memtest` is unchanged.
  - **The long memory test checks the refresh** (16K and up: the
    cartridge, the boot disk, `diag-16k-memtest`): once a pass it fills
    the RAM, switches the screen off and leaves the RAM alone for 5
    seconds, twice ($00, then $FF), so only ANTIC's refresh keeps it,
    then reads it back. The march can't see a refresh fault, since every
    access refreshes the row it touches: for example a replacement RAM
    chip that needs more rows refreshed than an older ANTIC does. The
    screen going off for those seconds is the check.
- **0.12** (2026-11-18), against 0.11:
  - **A stuck joystick's signal is friendlier:** three short "pew" beeps,
    like a toy ray gun, each with the screen flashing bright orange (about
    half a second), in place of 0.11's buzz and blue sparks, which sounded
    like a fault in the machine. The boot disk gives it in its boot
    sectors, before the RAM test loads.
  - **The menus lose `ALL OF THEM, IN ORDER`:** START, START... still walks
    the tests, as the next one is highlighted after each. A machine with no
    picture still runs them all in order.
  - Smaller: the boot disk's loader carries only what each piece uses (the
    boot's loads one way and has no screen; only the RAM pieces and the
    sound piece keep the whole one), and the menus are shorter.
  - **BASCRC has a disk of its own** (`disks/diag-bascrc.atr`, new): it
    boots straight into the BASIC cartridge check, in machine code, with
    no DOS; after a key the machine goes on to BASIC's `READY`. It is a
    DOS 2 disk too, with `BASCRC.XEX` (the same check, `L` from DOS) and
    `BASCRC.LST` (the BASIC listing, `ENTER "D:BASCRC.LST"`).
  - **No more executables** (`.xex`, the `xex/` folder): the boot disk does what
    `diag-32k-xl-xe.xex` and `diag-16k-memtest.xex` did, and BASCRC's
    disk carries `diag-bascrc.xex` and `bascrc.lst`. The 32k+ program and
    the long memory test are still tapes too.
  - The user guide shows test 7's second page, the video modes.
- **0.11** (2026-11-17), against 0.10:
  - **The joystick on every screen:** fire goes on, down plays the tones
    again (SELECT), up switches the flashes (OPTION), at every result as
    well as on the menu and the questions. Only a new press counts, so a
    held or stuck stick never holds a screen up (in 0.10 a stuck button
    froze the result screens). `diag-8k-memtest` takes fire only (no room).
  - **A stuck joystick shows at switch-on:** a direction or the button in
    port 1 or 2 already active (a short) gets about a second of buzz and
    crackle, the screen near black and flashing blue, before the green
    chirp. Every tape, the disks and the cartridge, but `diag-8k-memtest`.
  - Boot disk: test 6's voices 3 and 4 were silent (each disk load left
    POKEY in the serial mode that holds them). The disk error screen takes
    START and fire as a new press only.
  - `disks/` holds only the boot disk; the executables (`.xex`) and
    BASCRC's `.lst` are in `xex/`.
  - The user guide starts with the boot disk and the cartridge; the disk
    files and the cassettes follow, as the other ways in.
- **0.10** (2026-11-17), against 0.9:
  - **The boot disk** (`diag-disk.atr`, new), the place to start: the
    cartridge's menu from a disk you boot, on any Atari with a disk drive
    or an SIO adapter, 8K and up, no DOS. The RAM test is one part on
    every machine (it tests its own RAM page by page, as the long test
    does); each test loads from the disk as you pick it.
  - **The RAM summary goes on by itself** where the ROM test comes next
    (the boot disk, the cartridge, the 32k+ tape and executable): after its
    code has played three times, so a machine left alone runs on to the
    ROM test. Any key goes on at once; T or OPTION stops the count.
  - **Joystick as the console keys** (no keyboard): fire = START, down =
    SELECT, up = OPTION, in port 1 or 2: the menu, the yes/no questions,
    the end of the keyboard test and the console key test's "one dead"
    escape. A held or stuck stick counts once.
  - The title bar's version has room for two digits after the point.
  - Documents: start with the boot disk; the MiSTer is named only as the
    development set-up, not as a machine to test.
- **0.9** (2026-11-15), against 0.8:
  - **Keys:** R re-test, T or SELECT the tones, F or OPTION full-screen
    flashes, any other key goes on, at every result; every action has a
    console key and a keyboard key. S skips the RAM test on the cartridge,
    the 32k+ tape and the executable; X skips the console key test.
  - **No timers:** no result moves on by itself any more (a pass used to
    go on after 2 seconds). R works at the last screen of every tape
    without a menu (all its tests again), at the RAM summaries and at the
    memory test's summary.
  - **The end of a tape without a menu:** a line for each of its tests and
    what to load next, for example `DONE. R=RETEST. NEXT:
    DIAG-8K-04-PORTS`.
  - **Sounds:** a fail plays "impending doom" (C4, C4, F#3, the tritone)
    before its code, instead of the sad trombone. A final result with
    nothing failed but not every test run is steady yellow with the
    start-up chirp.
  - **The 8k set** is six tapes: the sound and video tape became
    `diag-8k-05-sound` and `diag-8k-06-video`, one load each.
  - **ROM test:** a self-check (item 6): a tape or executable checks its own
    copy in RAM by CRC32, the cartridge each of its program banks. The
    XL/XE's built-in BASIC must match a revision (item 2). The 400/800's
    BASIC cartridge is checked by **BASCRC** instead: an executable, a BASIC
    listing on tape and a `.lst` file.
  - **RAM:** one long beep per 16K bank at a pass (the 32k+ tape and disk
    file left bank 1 out, so a 130XE beeped 7 times, not 8). The cartridge
    counts the RAM under itself at every start (48K, not 40K, after S or
    the long test). The `FOUND:` line no longer says `CART IN`.
  - **Memory test:** the count is passes done, from 0; a key shows `ENDING
    AFTER PASS`; R starts it again. `diag-memtest` is now
    `diag-16k-memtest` (tape and executable); the 32k+ executable no longer
    carries it. `diag-8k-memtest` stops at once on an XL/XE (yellow,
    `XL/XE: USE DIAG-16K-MEMTEST`): it can't reach their extra RAM.
  - **Test 7 is GTIA/ANTIC:** the word ATARI scrolls right to left and
    snakes on its own wave; page 2 shows the video modes (ANTIC 6 and 7,
    the bitmaps 8, A, B, D, F, GTIA 9, 10, 11) and fine scrolling.
  - **"hello"** plays the cartridge's 15.7 kHz recording everywhere it is
    (cartridge, executable, `diag-16k-03-hello`), seven plays.
  - The keyboard test ends on any console key; the Atari key shows the
    logo on every machine.
  - Documents: a keys section and a table of every test by file, the MIT
    license, and current pictures.
- **0.8** (2026-11-15)
  - The 400 set is now the 8k set: `diag-8k-01-ram` to `diag-8k-05-av` and
    `diag-8k-memtest`. It runs on any Atari, tells a 400/800 from an XL/XE
    and tests every RAM bank the machine has.
  - Sounds: a pass plays the first four notes of the "charge" fanfare
    (twice for the final pass); a fail plays a sad trombone (two long
    falling notes) before its beep code.
  - The executable loads on 32K again (0.7 needed 34K): its "hello" is now
    4 bits, a quarter of the bytes, played on the four voices and the
    speaker. The cartridge keeps its 15.7 kHz version and the two-voice
    plays.
  - `diag-16k-03-hello`: the sampled sound test on its own tape (too big
    for 8K).
  - GTIA test: the sixteen colour bands are bigger (5 lines, from 3) and
    the gray steps smaller (3 lines, from 7). The ATARI letters snake: each
    rides the wave a little behind the one before, on every version (the
    wave is a 16-byte quarter table).
- **0.7** (2026-11-14)
  - The ROM test runs by itself only at power on; the RAM test run from
    the menu comes back to the menu. The RAM summary waits for START.
  - S skips the RAM test (cartridge), X skips the ROM test (cartridge,
    executable, 32k+ tape) and the console key test. A tap counts any time,
    from switching on.
  - "hello" plays with the screen off, at a steady rate: a sample every
    scan line on the cartridge (15.7 kHz, in a bank of its own), every
    other line on the disk. 0.5 and 0.6 played it with the screen on,
    which made the samples late and uneven. The recording is prepared
    properly now (`tools/mkhello.py`, with a preview to listen to on a PC).
  - GTIA test: on the cartridge the ATARI sprites bounce as well as scroll.
  - A tap of START right as a result appeared could be missed; fixed.
  - Smaller: the code every part shares (the beep reporter, the screen,
    the machine line, the RAM test engine) is now in the one-load images
    once instead of two or three times. The 32k+ program is 13.5K (was
    16.5K) and fits below $4000; the 16k RAM tape is 6K (was 8K); the
    cartridge's RAM bank has 2K more room. Screen rows and the GTIA rainbow
    are worked out instead of looked up, and the system tests keep their
    data in zero page.
- **0.6** (2026-11-14)
  - After the RAM test the ROM test runs by itself, then the menu. On the
    cartridge CTRL+X during the RAM test goes straight to the menu.
  - Menu: 8 is the results, 9 the long memory test. Re-running the RAM
    test (0) keeps the other tests' results.
  - The long memory test returns to the cartridge's menu (START at its
    summary).
  - The executable `diag-32k-xl-xe.xex` now holds the long memory test too
    (menu line 9) and the sampled "hello"; it needs 34K.
  - "hello" also plays on two voices at once, for twice the levels.
  - CTRL+X skips the console key test. A tap of START is no longer missed
    now and then at a result screen.
  - The results screen explains the numbers after FAIL; the guide lists
    every test's items.
- **0.5** (2026-11-14)
  - The cartridge runs from ROM: it needs 8K of RAM, not 32K, and works on
    a machine whose RAM can't hold a program. Power on goes straight into
    the RAM test; the START/SELECT start screen is gone. Only the long
    memory test (menu line 8) copies itself to RAM. The RAM test also tests
    the 8K under the cartridge (it switches itself off for a moment), so a
    48K machine shows as 48K.
  - CTRL+S skips the first RAM test on the cartridge (a tap any time
    during it).
  - The cartridge's ROM test also checks an XL/XE's built-in BASIC (it
    switches itself off to read it), and its POKEY test plays a sampled
    "hello" on each voice and the console speaker (item 7).
  - One menu, numbered in order: 0 RAM, 1 ROMs, 2 keyboard, 3 console
    keys, 4 joysticks, 5 paddles, 6 POKEY, 7 GTIA (and 8, the long memory
    test, on the cartridge). Joysticks, paddles and POKEY changed numbers.
  - No video check screen. The RAM result is the first screen, and START
    there says the picture can be read.
  - Beep codes only for the RAM and the ROMs, in different pitches. Other
    tests show their result: a jingle for a pass, one low beep for a fail.
  - Keyboard test: the key click sounds on the console speaker and POKEY.
  - POKEY test: each voice plays a scale, then noise.
  - Keyboard test: on a 400/800 the Atari logo key shows as `/|\`, not INV.
  - GTIA test: ramps and sprites on one screen, one question.
  - ROM test: the cartridge slot is named only for BASIC A, B and C; the
    diagnostic cartridge names itself.
  - The 16K and 32K images are smaller (an unused results screen removed).
- **0.4** (2026-11-14)
  - Fixed: a real 800 could be taken for an XL/XE. The test looked at what
    `$C000` reads, where a 400/800 has nothing, and an idle bus can read
    back anything. Then the ROM test compared the OS with the XL/XE tables
    (`UNKNOWN`, with sums that changed from run to run) and only joystick
    and paddle ports 1-2 were tested. The machine is now told apart by the
    direction of the PIA's port B, which the OS sets: outputs on an XL/XE,
    inputs on a 400/800.
  - Quieter once the picture is confirmed (a key at the video check; on
    the tapes without one, the display checks passing). A fault's beep code
    plays once, then the border stays steady red and silent, and SELECT
    plays the code again. The border doesn't flash while the text is up.
    The end of a tape stays green and silent. The memory test doesn't beep
    after each pass. Without a confirmed picture, and with full-screen
    flashes (OPTION), everything is as before.
  - A key now counts between the beeps of a code, not only in the pause
    after it.
  - The menu no longer blanks the screen when the highlight moves.
  - POKEY test: a new item 7, noise. After the four voices, voice 1 plays
    as a hiss; a POKEY whose polynomial counter is dead plays the pure
    tones but not this.
  - The version is in every file name and on every title bar.
  - Fixed: the 130XE check left a wrong byte at `$4000` in the 32k+
    tape, executable and cartridge (one wrong character in the GTIA test).
  - Fixed: the tapes without a RAM test accepted a screen block with a bit
    stuck through all of it, and showed garbled text.
  - Fixed: with no working screen block, the console key test wrote its
    text over page zero and crashed.
  - The cartridge menu: too little RAM for one program shows the message
    and comes back to the menu, so the other can still be picked.
  - The video check shows all 64 characters, normal and inverse.
  - `diag-8k-memtest` no longer shows the character ROM sum (no room in
    8K); `diag-8k-01-ram` shows it.
- **0.3** (2026-11-08)
  - Fixed: on a 130XE the 32k+ tape and `diag-32k-xl-xe.xex` crashed as
    the RAM test went from the RAM under the OS to extended bank 5. Their
    stage 2 kept its working storage at $4F00, inside the $4000-$7FFF
    window that a 130XE bank switch takes over, so switching in bank 5 lost
    it. That storage now sits in low RAM ($0600). The same mistake made
    their FOUND line say `RAM 64K` on a 130XE; it now says 128K. The other
    tapes and `diag-memtest.xex` are byte for byte the same as 0.2.
  - The cartridge, `carts/diag-cart.car` (AtariMax 128K, `.car` type 41):
    START runs the 32k+ tests (RAM, ROMs, keyboard, console keys,
    joysticks, paddles, sound, video), SELECT the long memory test. The
    title bars say CART.
- **0.2** (2026-11-08)
  - Executables: `diag-32k-xl-xe.xex` (32K) and `diag-memtest.xex` (16K),
    for DOS 2.0S/2.5, MyDOS, the MiSTer's XEX loader, AspeQt and FujiNet.
    The same tests as their tapes; the title bar says XEX. A machine with
    too little RAM, or a DOS in the way, gets a plain message before the
    file loads.
  - The tapes are unchanged (byte for byte the same as 0.1.2).
- **0.1.2** (2026-11-08)
  - Every tape that needs more than 8K checks the RAM first. On a machine
    with too little it stops at once, with a red border and a low tone on
    and off, instead of giving a meaningless code.
  - The documents pick tapes by RAM, for every Atari 8-bit model.
  - The leftover code of the old 48k+ tape is gone (the other tapes are
    unchanged by that).
- **0.1.1** (2026-11-08)
  - The 16k RAM tape and the 32k+ tape (it replaces the 48k+ tape) are one
    load each, and test their own RAM too. The 32k+ menu has `0 RAM TEST
    AGAIN`.
  - The machine's real RAM is reported (64K on an 800XL, 128K on a 130XE),
    a plugged-in cartridge shows as `CART IN`, and XL/XE BASIC is switched
    off for the RAM test.
  - Every screen's title bar names the tape; the `FOUND:` line below it is
    what the tape detected.
  - GTIA test: the word ATARI in players and missiles, scrolling, with a
    display-list-interrupt rainbow.
  - New `diag-controls` tape: keyboard, joysticks and paddles only.
  - At the end of a tape, START runs the tests again; the ROM test waits for
    a key so you can read it; the summaries name the next tape.
  - The burn-in is renamed the memory test (`diag-memtest`,
    `diag-8k-memtest`).
  - Fixed: the keyboard test's stray lines on the INV key; a scrambled
    screen in the 32k+ tape's ROM test on the XL/XE.
- **0.1** (2026-11-07): the first release.
