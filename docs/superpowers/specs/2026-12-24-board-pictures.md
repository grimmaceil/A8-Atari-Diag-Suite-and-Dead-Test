# The board's pictures (2026-12-24)

What each screen looks like, by "Mike's rules after v0.16.30" in `2026-12-23-one-flow-one-page.md`: a part's line is
the same on every screen. `op-page-text` (`tools/deadtest.py`) reads these pictures in this order and compares them with
what `src/deadtest/rows.txt` makes, so a line, a word or a key that changes in the table changes here too.

Built, as of the build after v0.16.37: pictures 1 to 25 and 38 to 48, the dead test, the menu, the RAM test and test 1. Pictures 26 to 37, tests 2 to 7, are
what comes next: those tests still have their old screens (their name, inverse, at the right of row 22).

Since 2026-12-28 (Mike: "the top line isn't needed and the machine type can be incorporated in the bottom two lines", "zero page stack and
bank one ... the line could show all three together") no screen has a title line: row 0 is the verdict, rows 22 and 23 the keys
(the dead test's name, the machine and the version, at the right edge of row 22), and ZP, STACK and BANK 1 are three fields
of row 2 (`BAD` and the bad bits as digits). Rows 12 and 13 are kept for `BANKS 5-8` and `EXP. RAM`.
After v0.16.36 (Mike of it: "short ram test did not recognize the incognito but long test did. The menu shows incognito") every screen of the
suite has the machine and all its RAM at the right edge of row 22 (the menu's row 23: its row 22 is full), an Incognito's name for the
machine's, and a test's name stands above it, at the right edge of row 21. The menu has no name. `HELD:` on row 21 keeps its place;
what is held wins where it reaches the name (38 columns: every key and both sticks), and the name is gone whole.

`>` and `<` are the arrows, `^` and `v` up and down, `$xxxxxxxx` a CRC32, `V0.16.xx` the version. On a test's screen, what stands on a line that the
table leaves blank is the test's own drawing (in brackets where it stays as it is). A name with no result hasn't run yet.
A line is green when it is OK, red when it is BAD, grey for NONE and CAN'T TEST, black else; row 2 is red with any of its three bad and
green with the last one's result.

## 1. Dead test, good, an XL/XE

```
 0 |PASS                                    |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  OK                           |
 7 |MMU        OK                           |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON       XL/XE V0.16.xx|
23 |                                        |
```

(No row 23: T, SELECT, F, OPTION and a stick's down and up play a fault's code again, and a good page has none.)

## 2. Dead test, PIA bad

```
 0 |FAULT: PIA                              |
 1 |PIA        BAD: NOT THERE               |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  CAN'T TEST: PIA BAD          |
 7 |MMU        CAN'T TEST: PIA BAD          |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON       XL/XE V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 3. Dead test, POKEY out

```
 0 |FAULT: POKEY                            |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  OK                           |
 7 |MMU        OK                           |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      BAD: NOT THERE               |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON       XL/XE V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 4. Dead test, no RAM, bank 2's turn, a 400/800

```
 0 |FAULT: RAM                              |
 1 |PIA                                     |
 2 |ZP        STACK         BANK 1          |
 3 |BANK 2     BAD: NO RAM                  |
 4 |BANK 3                                  |
 5 |OS $D800                                |
 6 |OS $E000                                |
 7 |OS $F000                                |
 8 |ANTIC                                   |
 9 |GTIA                                    |
10 |POKEY                                   |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |NO GO ON: BANK 1 BAD    400/800 V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 5. Dead test, bank 2 bit 3

```
 0 |FAULT: BANK 2                           |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     BAD: BIT 3                   |
 4 |BANK 3     OK                           |
 5 |OS $D800   OK   REV A/B                 |
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON     400/800 V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 6. Dead test, the $E000 chip out

```
 0 |FAULT: OS $E000                         |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS $D800   OK   REV A/B                 |
 6 |OS $E000   BAD: NOT THERE               |
 7 |OS $F000   OK   REV B                   |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON     400/800 V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 7. Menu, just after the RAM test

```
 0 |NOT ALL TESTED                          |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS                                     1|
 6 |SELF-TEST                               |
 7 |MMU                                     |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8                               |
13 |EXP. RAM                                |
14 |BASIC                                   |
15 |KEYBOARD                               2|
16 |CONSOLE                                3|
17 |JOYSTICKS                              4|
18 |PADDLES                                5|
19 |SOUND                                  6|
20 |PICTURE                                7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM            XL/XE 64K|
```

## 8. Menu, good, all run

```
 0 |PASS                                    |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                  1|
 6 |SELF-TEST  OK                           |
 7 |MMU        OK                           |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |BASIC      OK   REV C                   |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  OK                          4|
18 |PADDLES    OK                          5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM            XL/XE 64K|
```

## 9. Menu, PIA bad

```
 0 |FAULT: PIA                              |
 1 |PIA        BAD: REGISTER SELECT         |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                  1|
 6 |SELF-TEST  CAN'T TEST: PIA BAD          |
 7 |MMU        CAN'T TEST: PIA BAD          |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     CAN'T TEST: PIA BAD          |
12 |BANKS 5-8  CAN'T TEST: PIA BAD          |
13 |EXP. RAM   CAN'T TEST: PIA BAD          |
14 |BASIC      CAN'T TEST: PIA BAD          |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  CAN'T TEST: PIA BAD         4|
18 |PADDLES    CAN'T TEST: PIA BAD         5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM            XL/XE 48K|
```

## 10. Menu, PIA, POKEY and bank 2 bad (the OS as the dead test read it)

```
 0 |MANY FAULTS: CHECK THE POWER SUPPLY     |
 1 |PIA        BAD: NOT THERE               |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     BAD: BITS 4 6                |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                  1|
 6 |SELF-TEST  CAN'T TEST: PIA BAD          |
 7 |MMU        CAN'T TEST: PIA BAD          |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      BAD: NOT THERE               |
11 |BANK 4     CAN'T TEST: PIA BAD          |
12 |BANKS 5-8  CAN'T TEST: PIA BAD          |
13 |EXP. RAM   CAN'T TEST: PIA BAD          |
14 |BASIC      CAN'T TEST: PIA BAD          |
15 |KEYBOARD   CAN'T TEST: POKEY BAD       2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  CAN'T TEST: PIA BAD         4|
18 |PADDLES    CAN'T TEST: POKEY BAD       5|
19 |SOUND      CAN'T TEST: POKEY BAD       6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM            XL/XE 48K|
```

## 11. Menu, good, a 400/800

```
 0 |PASS                                    |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS $D800   OK   REV A/B                1|
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |BASIC      NONE                         |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  OK                          4|
18 |PADDLES    OK                          5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM          400/800 48K|
```

## 12. Menu, bank 2 bad, a 400/800

```
 0 |FAULT: BANK 2                           |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     BAD: BIT 4                   |
 4 |BANK 3     OK                           |
 5 |OS $D800   OK   REV A/B                1|
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |BASIC      NONE                         |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  OK                          4|
18 |PADDLES    OK                          5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM          400/800 48K|
```

## 13. Menu, the cartridge's own CRC32 wrong (test 1's find; it has no line)

```
 0 |FAULT: CARTRIDGE                        |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                  1|
 6 |SELF-TEST  OK                           |
 7 |MMU        OK                           |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |BASIC      OK   REV C                   |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  OK                          4|
18 |PADDLES    OK                          5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM            XL/XE 64K|
```

## 14. RAM test, running, START held

```
 0 |TESTING                                 |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2                                  |
 4 |BANK 3                                  |
 5 |                                        |
 6 |                                        |
 7 |MMU                                     |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4                                  |
12 |BANKS 5-8                               |
13 |EXP. RAM                                |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |HELD: START                     RAM TEST|
22 |S/SELECT/<=SKIP                XL/XE 64K|
23 |                                        |
```

## 15. RAM test, good

```
 0 |PASS                                    |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |MMU        OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 16. RAM test, bank 2 bad

```
 0 |FAULT: BANK 2                           |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     BAD: BIT 4                   |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |MMU        OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |                                        |
15 |                                        |
16 |FIRST $5234  WROTE $00  READ $10        |
17 |ERRORS 8192                             |
18 |ONE BIT: ONE RAM CHIP                   |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 17. RAM test, PIA bad, an XL/XE

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |MMU        CAN'T TEST                   |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     CAN'T TEST                   |
12 |BANKS 5-8  CAN'T TEST                   |
13 |EXP. RAM   CAN'T TEST                   |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 18. RAM test, PIA bad, a 400/800

```
 0 |PASS                                    |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE                         |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON          400/800 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 19. Test 1, good, a 400/800, the PIA bad or not

```
 0 |PASS                                    |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS $D800   OK   REV A/B                 |
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      NONE                         |
15 |                                        |
16 |CRC32 $D800     $xxxxxxxx               |
17 |CRC32 $E000     $xxxxxxxx               |
18 |CRC32 $F000     $xxxxxxxx               |
19 |                                        |
20 |CARTRIDGE  OK                           |
21 |                             TEST 1: ROM|
22 |SPACE/START/>=GO ON          400/800 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 20. Test 1, a bad OS chip

```
 0 |FAULT: OS $E000                         |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS $D800   OK   REV A/B                 |
 6 |OS $E000   BAD: UNKNOWN                 |
 7 |OS $F000   OK   REV B                   |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      NONE                         |
15 |                                        |
16 |CRC32 $D800     $xxxxxxxx               |
17 |CRC32 $E000     $xxxxxxxx               |
18 |CRC32 $F000     $xxxxxxxx               |
19 |                                        |
20 |CARTRIDGE  OK                           |
21 |                             TEST 1: ROM|
22 |SPACE/START/>=GO ON          400/800 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 21. Test 1, PIA bad, an XL/XE

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  CAN'T TEST                   |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      CAN'T TEST                   |
15 |                                        |
16 |CRC32 OS        $xxxxxxxx               |
17 |CRC32 SELF-TEST CAN'T TEST              |
18 |CRC32 BASIC     CAN'T TEST              |
19 |                                        |
20 |CARTRIDGE  OK                           |
21 |                             TEST 1: ROM|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 22. Test 1, bank 2 bad: the CRC32 and BASIC need good RAM

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  OK                           |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      CAN'T TEST                   |
15 |                                        |
16 |CRC32 OS        CAN'T TEST              |
17 |CRC32 SELF-TEST CAN'T TEST              |
18 |CRC32 BASIC     CAN'T TEST              |
19 |                                        |
20 |CARTRIDGE  OK                           |
21 |                             TEST 1: ROM|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 23. Test 1, bank 2 bad, a 400/800

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS $D800   OK   REV A/B                 |
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      NONE                         |
15 |                                        |
16 |CRC32 $D800     CAN'T TEST              |
17 |CRC32 $E000     CAN'T TEST              |
18 |CRC32 $F000     CAN'T TEST              |
19 |                                        |
20 |CARTRIDGE  OK                           |
21 |                             TEST 1: ROM|
22 |SPACE/START/>=GO ON          400/800 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 24. Test 1, the cartridge's own CRC32 wrong

```
 0 |FAULT: CARTRIDGE                        |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS $D800   OK   REV A/B                 |
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      NONE                         |
15 |                                        |
16 |CRC32 $D800     $xxxxxxxx               |
17 |CRC32 $E000     $xxxxxxxx               |
18 |CRC32 $F000     $xxxxxxxx               |
19 |                                        |
20 |CARTRIDGE  BAD                          |
21 |                             TEST 1: ROM|
22 |SPACE/START/>=GO ON          400/800 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 25. Test 1 at work, its last part: the cartridge's own CRC32, a bank at a time

```
 0 |TESTING                                 |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  OK                           |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BASIC      OK   REV C                   |
15 |                                        |
16 |CRC32 OS        $xxxxxxxx               |
17 |CRC32 SELF-TEST $xxxxxxxx               |
18 |CRC32 BASIC     $xxxxxxxx               |
19 |                                        |
20 |CARTRIDGE  BANK 12 OF 35                |
21 |                             TEST 1: ROM|
22 |S/SELECT/<=SKIP                XL/XE 64K|
23 |                                        |
```

## 26. Test 2, good

```
 0 |PASS                                    |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |PRESS EVERY KEY. START/> ENDS.          |
 6 |                                        |
 7 |                                        |
 8 |(the keyboard as now, five rows,        |
 9 |                                        |
10 | none of them moved,                    |
11 |                                        |
12 | rows 8 to 12)                          |
13 |PLAIN=TO DO  INVERSE=DONE  BLINK=HELD   |
14 |KEYS LEFT: 0                            |
15 |KEYBOARD   OK                           |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                        TEST 2: KEYBOARD|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 27. Test 2, POKEY out

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |KEYBOARD   CAN'T TEST                   |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                        TEST 2: KEYBOARD|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 28. Test 3, good

```
 0 |PASS                                    |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |PRESS START, SELECT, OPTION.            |
 6 |                                        |
 7 |                                        |
 8 |START  SELECT  OPTION                   |
 9 |                                        |
10 |                                        |
11 |(the speaker question, 11 and 12)       |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |CONSOLE    OK                           |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                         TEST 3: CONSOLE|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 29. Test 3, GTIA out

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |CONSOLE    CAN'T TEST                   |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                         TEST 3: CONSOLE|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 30. Test 4, good

```
 0 |PASS                                    |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |MOVE EACH STICK, FIRE. SPACE/START ENDS |
 6 |                                        |
 7 |STICK 1  (as now)                       |
 8 |STICK 2                                 |
 9 |STICK 3                                 |
10 |STICK 4                                 |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |JOYSTICKS  OK                           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                       TEST 4: JOYSTICKS|
22 |SPACE/START/>=GO ON          400/800 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 31. Test 4, PIA out

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |FIRE ON EACH STICK. SPACE/START ENDS    |
 6 |                                        |
 7 |STICK 1  FIRE                           |
 8 |STICK 2  FIRE                           |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |JOYSTICKS  CAN'T TEST                   |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                       TEST 4: JOYSTICKS|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 32. Test 5, good

```
 0 |PASS                                    |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |TURN EACH. SPACE/START ENDS.            |
 6 |                                        |
 7 |                       VAL MIN MAX JIT  |
 8 |(paddles, 8 to 15 on a 400/800,         |
 9 | 8 to 11 on an XL/XE)                   |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |PADDLES    OK                           |
19 |                                        |
20 |                                        |
21 |                         TEST 5: PADDLES|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 33. Test 5, POKEY out

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |PRESS EACH BUTTON. SPACE/START ENDS.    |
 6 |                                        |
 7 |(buttons only, 8 to 15)                 |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |PADDLES    CAN'T TEST                   |
19 |                                        |
20 |                                        |
21 |                         TEST 5: PADDLES|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 34. Test 6, good

```
 0 |PASS                                    |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |LISTEN TO EACH VOICE                    |
 6 |                                        |
 7 |VOICE 1                                 |
 8 |HEARD IT?                               |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |SOUND      OK                           |
20 |                                        |
21 |                           TEST 6: SOUND|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 35. Test 6, POKEY out

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |LISTEN TO THE CONSOLE SPEAKER           |
 6 |                                        |
 7 |                                        |
 8 |HEARD IT?                               |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |SOUND      CAN'T TEST                   |
20 |                                        |
21 |                           TEST 6: SOUND|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

## 36. Test 7, page 1

```
 0 |TESTING                                 |
 1 |                                        |
 2 |                                        |
 3 |VIDEO: NTSC                             |
 4 |LUMINANCE: 8 STEPS, BLACK TO WHITE      |
 5 |(grey steps, 5 to 7)                    |
 6 |                                        |
 7 |                                        |
 8 |HUES: 16 COLORS. BELOW: ATARI           |
 9 |(hues, 9 to 16)                         |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |(the ATARI sprites, 17 to 19)           |
18 |                                        |
19 |                                        |
20 |PICTURE                                 |
21 |                         TEST 7: PICTURE|
22 |                               XL/XE 64K|
23 |COLORS RIGHT?  Y/START  X/<             |
```

## 37. Test 7, ANTIC or GTIA out

```
 0 |NOT ALL TESTED                          |
 1 |                                        |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |PICTURE    CAN'T TEST                   |
21 |                         TEST 7: PICTURE|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 38. RAM test, an 800 with an Incognito, its 1 MB on

```
 0 |PASS                                    |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   OK   1024K                   |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON  800 INCOGNITO 1072K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 39. RAM test, the same, one bank of the expansion bad

```
 0 |FAULT: EXP. RAM                         |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   BAD: BANK $E5 BIT 4          |
14 |                                        |
15 |                                        |
16 |FIRST $4000  WROTE $A5  READ $B5        |
17 |ERRORS 8192                             |
18 |ONE BIT: ONE RAM CHIP                   |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON  800 INCOGNITO 1072K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 40. RAM test, the Incognito's extra RAM off in its set-up

```
 0 |PASS                                    |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   NONE: OFF IN SET-UP          |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON    800 INCOGNITO 48K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 41. RAM test, a 130XE, bank 7 bad

```
 0 |FAULT: BANKS 5-8                        |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |MMU        OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8  BAD: BANK 7 BIT 2            |
13 |EXP. RAM   NONE                         |
14 |                                        |
15 |                                        |
16 |BANK 7  FIRST $4000  WROTE $AB  READ $AF|
17 |ERRORS 8192                             |
18 |ONE BIT: ONE RAM CHIP                   |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON           XL/XE 128K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 42. RAM test, an XL/XE whose OS ROM stays in

```
 0 |FAULT: MMU                              |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |MMU        BAD: OS STAYS IN             |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     CAN'T TEST                   |
12 |BANKS 5-8  CAN'T TEST                   |
13 |EXP. RAM   CAN'T TEST                   |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 43. RAM test, a 130XE, a bank select bit stuck

```
 0 |FAULT: MMU                              |
 1 |                                        |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |                                        |
 6 |                                        |
 7 |MMU        BAD: BANK SWITCH             |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |BANK 4     CAN'T TEST                   |
12 |BANKS 5-8  CAN'T TEST                   |
13 |EXP. RAM   CAN'T TEST                   |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                RAM TEST|
22 |SPACE/START/>=GO ON            XL/XE 64K|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```


## 44. Menu, a 1088K XL/XE

```
 0 |PASS                                    |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                  1|
 6 |SELF-TEST  OK                           |
 7 |MMU        OK                           |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     OK   64K                     |
12 |BANKS 5-8  OK   64K                     |
13 |EXP. RAM   OK   960K                    |
14 |BASIC      OK   REV C                   |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  OK                          4|
18 |PADDLES    OK                          5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM          XL/XE 1088K|
```


## 45. Menu, an 800 with an Incognito, two banks of its 1 MB bad

```
 0 |FAULT: EXP. RAM                         |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS $D800   OK   REV A/B                1|
 6 |OS $E000   OK   REV B                   |
 7 |OS $F000   OK   REV B                   |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     NONE                         |
12 |BANKS 5-8  NONE                         |
13 |EXP. RAM   BAD: BANK $E5 BITS 06 +      |
14 |BASIC      NONE                         |
15 |KEYBOARD   OK                          2|
16 |CONSOLE    OK                          3|
17 |JOYSTICKS  OK                          4|
18 |PADDLES    OK                          5|
19 |SOUND      OK                          6|
20 |PICTURE    OK                          7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM  800 INCOGNITO 1072K|
```

## 46. Dead test, an XL/XE whose OS ROM stays in

```
 0 |FAULT: MMU                              |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  OK                           |
 7 |MMU        BAD: OS STAYS IN             |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON       XL/XE V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

(The MMU's line is the dead test's too: the one test, `common/mmu.asm`. Its code is the fail tune alone; "M M U bad O S"; the round goes on.)

## 47. Dead test, the self-test stays in, in bank 2's place

```
 0 |FAULT: MMU                              |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK       |
 3 |BANK 2     CAN'T TEST: MMU BAD          |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                   |
 6 |SELF-TEST  OK                           |
 7 |MMU        BAD: SELF-TEST STAYS IN      |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |                                        |
12 |                                        |
13 |                                        |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON       XL/XE V0.16.xx|
23 |T/SELECT/v=TONES  F/OPTION/^=FLASH      |
```

(What bank 2's test read at $5000 was the ROM: the page's judge makes its line CAN'T TEST, grey, and the verdict the MMU's.)

## 48. Menu, after that dead test, the RAM test skipped

```
 0 |FAULT: MMU                              |
 1 |PIA        OK                           |
 2 |ZP OK     STACK OK      BANK 1 OK      0|
 3 |BANK 2     OK                           |
 4 |BANK 3     OK                           |
 5 |OS         OK   REV 2                  1|
 6 |SELF-TEST  OK                           |
 7 |MMU        BAD: OS STAYS IN             |
 8 |ANTIC      OK                           |
 9 |GTIA       OK                           |
10 |POKEY      OK                           |
11 |BANK 4     CAN'T TEST: MMU BAD          |
12 |BANKS 5-8  CAN'T TEST: MMU BAD          |
13 |EXP. RAM   CAN'T TEST: MMU BAD          |
14 |BASIC                                   |
15 |KEYBOARD                               2|
16 |CONSOLE                                3|
17 |JOYSTICKS                              4|
18 |PADDLES                                5|
19 |SOUND                                  6|
20 |PICTURE                                7|
21 |                                        |
22 |SPACE/START/>=RUN SELECT/v OPTION/^=MOVE|
23 |0-7=TEST 9=LONG RAM            XL/XE 64K|
```

(The hand-over carries the MMU's line, so the menu has it before the RAM test ran; what a bad MMU switches is not tested.)

## The results

Every result but the RAM rows' bits and the known OSes' names: its row and symbol in the table (and the machine, where only
one has it), what it shows, and what the dead test says. `op-page-text` holds the table to this list too.

```
PIA OK                | OK                            | pia pass
PIA GONE              | BAD: NOT THERE                | pia bad not_there
PIA SELECT            | BAD: REGISTER SELECT          | pia bad
PIA REGS              | BAD: REGISTERS                | pia bad
PIA UNSTABLE          | BAD: UNSTABLE                 | pia bad unstable
ZP OK                 | OK                            | zero_page pass
ZP NORAM              | BAD: NO RAM                   | zero_page bad no_ram
ZP UNSTABLE           | BAD: UNSTABLE                 | zero_page bad unstable
STACK OK              | OK                            | stack pass
STACK NORAM           | BAD: NO RAM                   | stack bad no_ram
STACK UNSTABLE        | BAD: UNSTABLE                 | stack bad unstable
B1 OK                 | OK                            | bank d1 pass
B1 NORAM              | BAD: NO RAM                   | bank d1 bad no_ram
B1 UNSTABLE           | BAD: UNSTABLE                 | bank d1 bad unstable
B1 8K                 | OK   8K                       | bank d1 pass
B2 OK                 | OK                            | bank d2 pass
B2 NORAM              | BAD: NO RAM                   | bank d2 bad no_ram
B2 UNSTABLE           | BAD: UNSTABLE                 | bank d2 bad unstable
B2 NONE               | NONE                          | bank d2 none
B2 8K                 | OK   8K                       | bank d2 pass
B2 CANT, XL/XE        | CAN'T TEST: PIA BAD           | bank d2 cant_test
B2 CANT2, XL/XE       | CAN'T TEST: MMU BAD           | bank d2 cant_test
B3 OK                 | OK                            | bank d3 pass
B3 NORAM              | BAD: NO RAM                   | bank d3 bad no_ram
B3 UNSTABLE           | BAD: UNSTABLE                 | bank d3 bad unstable
B3 NONE               | NONE                          | bank d3 none
OD8 GONE              | BAD: NOT THERE                | os d bad not_there
OD8 UNSTABLE          | BAD: UNSTABLE                 | os d bad unstable
OD8 BIT0              | BAD: BIT 0                    | os d bad bit d0
OD8 BIT1              | BAD: BIT 1                    | os d bad bit d1
OD8 BIT2              | BAD: BIT 2                    | os d bad bit d2
OD8 BIT3              | BAD: BIT 3                    | os d bad bit d3
OD8 BIT4              | BAD: BIT 4                    | os d bad bit d4
OD8 BIT5              | BAD: BIT 5                    | os d bad bit d5
OD8 BIT6              | BAD: BIT 6                    | os d bad bit d6
OD8 BIT7              | BAD: BIT 7                    | os d bad bit d7
OD8 UNKNOWN           | BAD: UNKNOWN                  | os d bad unknown
OD8 CANT              | CAN'T TEST: RAM BAD           | os d cant_test
OE0 GONE              | BAD: NOT THERE                | os e bad not_there
OE0 UNSTABLE          | BAD: UNSTABLE                 | os e bad unstable
OE0 BIT0              | BAD: BIT 0                    | os e bad bit d0
OE0 BIT1              | BAD: BIT 1                    | os e bad bit d1
OE0 BIT2              | BAD: BIT 2                    | os e bad bit d2
OE0 BIT3              | BAD: BIT 3                    | os e bad bit d3
OE0 BIT4              | BAD: BIT 4                    | os e bad bit d4
OE0 BIT5              | BAD: BIT 5                    | os e bad bit d5
OE0 BIT6              | BAD: BIT 6                    | os e bad bit d6
OE0 BIT7              | BAD: BIT 7                    | os e bad bit d7
OE0 UNKNOWN           | BAD: UNKNOWN                  | os e bad unknown
OE0 WSET0             | BAD: WRONG SET, REV A         | os e bad wrong_set
OE0 WSET1             | BAD: WRONG SET, REV A PAL     | os e bad wrong_set
OE0 WSET2             | BAD: WRONG SET, REV B         | os e bad wrong_set
OE0 WSET3             | BAD: WRONG SET, REV B PAL     | os e bad wrong_set
OE0 SWAP0             | BAD: SWAPPED, REV A           | os e bad swap
OE0 SWAP1             | BAD: SWAPPED, REV A PAL       | os e bad swap
OE0 SWAP2             | BAD: SWAPPED, REV B           | os e bad swap
OE0 SWAP3             | BAD: SWAPPED, REV B PAL       | os e bad swap
OE0 SWAP4             | BAD: SWAPPED, NEWELL OSN 6.01 | os e bad swap
OE0 SWAP5             | BAD: SWAPPED, ALTIRRAOS 3.44  | os e bad swap
OE0 SWAP6             | BAD: SWAPPED, OS-B FOR XL     | os e bad swap
OE0 CANT              | CAN'T TEST: RAM BAD           | os e cant_test
OF0 GONE              | BAD: NOT THERE                | os f bad not_there
OF0 UNSTABLE          | BAD: UNSTABLE                 | os f bad unstable
OF0 BIT0              | BAD: BIT 0                    | os f bad bit d0
OF0 BIT1              | BAD: BIT 1                    | os f bad bit d1
OF0 BIT2              | BAD: BIT 2                    | os f bad bit d2
OF0 BIT3              | BAD: BIT 3                    | os f bad bit d3
OF0 BIT4              | BAD: BIT 4                    | os f bad bit d4
OF0 BIT5              | BAD: BIT 5                    | os f bad bit d5
OF0 BIT6              | BAD: BIT 6                    | os f bad bit d6
OF0 BIT7              | BAD: BIT 7                    | os f bad bit d7
OF0 UNKNOWN           | BAD: UNKNOWN                  | os f bad unknown
OF0 WSET0             | BAD: WRONG SET, REV A         | os f bad wrong_set
OF0 WSET1             | BAD: WRONG SET, REV A PAL     | os f bad wrong_set
OF0 WSET2             | BAD: WRONG SET, REV B         | os f bad wrong_set
OF0 WSET3             | BAD: WRONG SET, REV B PAL     | os f bad wrong_set
OF0 SWAP0             | BAD: SWAPPED, REV A           | os f bad swap
OF0 SWAP1             | BAD: SWAPPED, REV A PAL       | os f bad swap
OF0 SWAP2             | BAD: SWAPPED, REV B           | os f bad swap
OF0 SWAP3             | BAD: SWAPPED, REV B PAL       | os f bad swap
OF0 SWAP4             | BAD: SWAPPED, NEWELL OSN 6.01 | os f bad swap
OF0 SWAP5             | BAD: SWAPPED, ALTIRRAOS 3.44  | os f bad swap
OF0 SWAP6             | BAD: SWAPPED, OS-B FOR XL     | os f bad swap
OF0 CANT              | CAN'T TEST: RAM BAD           | os f cant_test
XOS CBIT0             | BAD: $C000 BIT 0              | os c bad bit d0
XOS CBIT1             | BAD: $C000 BIT 1              | os c bad bit d1
XOS CBIT2             | BAD: $C000 BIT 2              | os c bad bit d2
XOS CBIT3             | BAD: $C000 BIT 3              | os c bad bit d3
XOS CBIT4             | BAD: $C000 BIT 4              | os c bad bit d4
XOS CBIT5             | BAD: $C000 BIT 5              | os c bad bit d5
XOS CBIT6             | BAD: $C000 BIT 6              | os c bad bit d6
XOS CBIT7             | BAD: $C000 BIT 7              | os c bad bit d7
XOS CGONE             | BAD: $C000 NOT THERE          | os c bad not_there
XOS EBIT0             | BAD: $E000 BIT 0              | os e bad bit d0
XOS EBIT1             | BAD: $E000 BIT 1              | os e bad bit d1
XOS EBIT2             | BAD: $E000 BIT 2              | os e bad bit d2
XOS EBIT3             | BAD: $E000 BIT 3              | os e bad bit d3
XOS EBIT4             | BAD: $E000 BIT 4              | os e bad bit d4
XOS EBIT5             | BAD: $E000 BIT 5              | os e bad bit d5
XOS EBIT6             | BAD: $E000 BIT 6              | os e bad bit d6
XOS EBIT7             | BAD: $E000 BIT 7              | os e bad bit d7
XOS EGONE             | BAD: $E000 NOT THERE          | os e bad not_there
XOS GONE              | BAD: NOT THERE                | os bad not_there
XOS UNSTABLE          | BAD: UNSTABLE                 | os bad unstable
XOS BIT0              | BAD: BIT 0                    | os bad bit d0
XOS BIT1              | BAD: BIT 1                    | os bad bit d1
XOS BIT2              | BAD: BIT 2                    | os bad bit d2
XOS BIT3              | BAD: BIT 3                    | os bad bit d3
XOS BIT4              | BAD: BIT 4                    | os bad bit d4
XOS BIT5              | BAD: BIT 5                    | os bad bit d5
XOS BIT6              | BAD: BIT 6                    | os bad bit d6
XOS BIT7              | BAD: BIT 7                    | os bad bit d7
XOS UNKNOWN           | BAD: UNKNOWN                  | os bad unknown
XOS CANT              | CAN'T TEST: PIA BAD           | os cant_test
XOS CANT2             | CAN'T TEST: RAM BAD           | os cant_test
SELF OK               | OK                            | self_test pass
SELF NONE             | NONE                          | self_test none
SELF GONE             | BAD: NOT THERE                | self_test bad not_there
SELF UNKNOWN          | BAD: UNKNOWN                  | self_test bad unknown
SELF CANT             | CAN'T TEST: PIA BAD           | self_test cant_test
SELF CANT2            | CAN'T TEST: RAM BAD           | self_test cant_test
MMU OK                | OK                            | mmu pass
MMU OSIN              | BAD: OS STAYS IN              | mmu bad os
MMU OSRAM             | BAD: OS AND RAM               | mmu bad os
MMU SELFIN            | BAD: SELF-TEST STAYS IN       | mmu bad self_test
MMU SELFRAM           | BAD: SELF-TEST AND RAM        | mmu bad self_test
MMU SWITCH            | BAD: BANK SWITCH              | mmu bad
MMU BASIN             | BAD: BASIC STAYS IN           | mmu bad
MMU BASRAM            | BAD: BASIC AND RAM            | mmu bad
MMU CANT              | CAN'T TEST: PIA BAD           | mmu cant_test
MMU CANT2             | CAN'T TEST: BANK 1 BAD        | mmu cant_test
ANTIC OK              | OK                            | antic pass
ANTIC VCOUNT          | BAD: VCOUNT                   | antic bad
ANTIC UNSTABLE        | BAD: UNSTABLE                 | antic bad unstable
GTIA OK               | OK                            | gtia pass
GTIA GONE             | BAD: NOT THERE                | gtia bad not_there
GTIA PAL              | BAD: PAL FLAG                 | gtia bad
GTIA COLL             | BAD: COLLISIONS               | gtia bad
GTIA CANT             | CAN'T TEST: ANTIC BAD         | gtia cant_test
POKEY OK              | OK                            | pokey pass
POKEY GONE            | BAD: NOT THERE                | pokey bad not_there
POKEY P01             | BAD: RANDOM                   | pokey bad random
POKEY P02             | BAD: TIMER 1                  | pokey bad timer d1
POKEY P03             | BAD: RANDOM, TIMER 1          | pokey bad random and timer d1
POKEY P04             | BAD: TIMER 2                  | pokey bad timer d2
POKEY P05             | BAD: RANDOM, TIMER 2          | pokey bad random and timer d2
POKEY P06             | BAD: TIMERS 1, 2              | pokey bad timer d1 and d2
POKEY P07             | BAD: RANDOM, TIMERS 1, 2      | pokey bad random timer d1 and d2
POKEY P08             | BAD: TIMER 4                  | pokey bad timer d4
POKEY P09             | BAD: RANDOM, TIMER 4          | pokey bad random and timer d4
POKEY P10             | BAD: TIMERS 1, 4              | pokey bad timer d1 and d4
POKEY P11             | BAD: RANDOM, TIMERS 1, 4      | pokey bad random timer d1 and d4
POKEY P12             | BAD: TIMERS 2, 4              | pokey bad timer d2 and d4
POKEY P14             | BAD: TIMERS 1, 2, 4           | pokey bad timer d1 d2 and d4
B4 OK                 | OK   64K
B4 NORAM              | BAD: NO RAM
B4 UNSTABLE           | BAD: UNSTABLE
B4 52K                | OK   52K
B4 NONE               | NONE
B4 CANT, XL/XE        | CAN'T TEST: PIA BAD
B4 CANT2, XL/XE       | CAN'T TEST: MMU BAD
B58 OK                | OK   64K
B58 NONE              | NONE
B58 BANK5             | BAD: BANK 5 BIT{bits}
B58 BANK6             | BAD: BANK 6 BIT{bits}
B58 BANK7             | BAD: BANK 7 BIT{bits}
B58 BANK8             | BAD: BANK 8 BIT{bits}
B58 CANT, XL/XE       | CAN'T TEST: PIA BAD
B58 CANT2, XL/XE      | CAN'T TEST: MMU BAD
XRAM OK               | OK   {size}K
XRAM NONE             | NONE{off}
XRAM BAD              | BAD: BANK ${bank} BIT{bits}
XRAM MORE             | BAD: BANK ${bank} BIT{bits} +
XRAM SWITCH           | BAD: BANK SWITCH
XRAM CANT, XL/XE      | CAN'T TEST: PIA BAD
XRAM CANT2, XL/XE     | CAN'T TEST: MMU BAD
BASIC OK              | OK   REV A
BASIC REVB            | OK   REV B
BASIC REVC            | OK   REV C
BASIC NONE            | NONE
BASIC UNKNOWN         | BAD: UNKNOWN
BASIC UNSTABLE        | BAD: UNSTABLE
BASIC GAME            | BAD: GAME UNKNOWN
BASIC GAMEUNST        | BAD: GAME UNSTABLE
BASIC CANT, XL/XE     | CAN'T TEST: PIA BAD
BASIC CANT2, XL/XE    | CAN'T TEST: RAM BAD
KEYBOARD OK           | OK
KEYBOARD STUCK        | BAD: KEY STUCK
KEYBOARD UNSEEN       | BAD: KEYS NOT SEEN
KEYBOARD MORE         | BAD: MORE THAN ONE
KEYBOARD CANT         | CAN'T TEST: POKEY BAD
CONSOLE OK            | OK
CONSOLE START         | BAD: START
CONSOLE SELECT        | BAD: SELECT
CONSOLE OPTION        | BAD: OPTION
CONSOLE SPEAKER       | BAD: SPEAKER
CONSOLE MORE          | BAD: MORE THAN ONE
CONSOLE CANT          | CAN'T TEST: GTIA BAD
JOYSTICKS OK          | OK
JOYSTICKS PORT1       | BAD: PORT 1
JOYSTICKS PORT2       | BAD: PORT 2
JOYSTICKS PORT3       | BAD: PORT 3
JOYSTICKS PORT4       | BAD: PORT 4
JOYSTICKS MORE        | BAD: MORE THAN ONE
JOYSTICKS CANT        | CAN'T TEST: PIA BAD
JOYSTICKS CANT2       | CAN'T TEST: GTIA BAD
PADDLES OK            | OK
PADDLES PAD1          | BAD: PADDLE 1
PADDLES PAD2          | BAD: PADDLE 2
PADDLES PAD3          | BAD: PADDLE 3
PADDLES PAD4          | BAD: PADDLE 4
PADDLES PAD5          | BAD: PADDLE 5
PADDLES PAD6          | BAD: PADDLE 6
PADDLES PAD7          | BAD: PADDLE 7
PADDLES PAD8          | BAD: PADDLE 8
PADDLES MORE          | BAD: MORE THAN ONE
PADDLES CANT          | CAN'T TEST: POKEY BAD
PADDLES CANT2         | CAN'T TEST: PIA BAD
SOUND OK              | OK
SOUND TIMER1          | BAD: TIMER 1
SOUND RANDOM          | BAD: RANDOM
SOUND VOICE1          | BAD: VOICE 1
SOUND VOICE2          | BAD: VOICE 2
SOUND VOICE3          | BAD: VOICE 3
SOUND VOICE4          | BAD: VOICE 4
SOUND HELLO           | BAD: HELLO
SOUND TIMER4          | BAD: TIMER 4
SOUND SPEAKER         | BAD: SPEAKER
SOUND MORE            | BAD: MORE THAN ONE
SOUND CANT            | CAN'T TEST: POKEY BAD
SOUND CANT2           | CAN'T TEST: GTIA BAD
PICTURE OK            | OK
PICTURE COLORS        | BAD: COLORS
PICTURE MODES         | BAD: MODES
PICTURE MORE          | BAD: MORE THAN ONE
PICTURE CANT          | CAN'T TEST: ANTIC BAD
PICTURE CANT2         | CAN'T TEST: GTIA BAD
```
