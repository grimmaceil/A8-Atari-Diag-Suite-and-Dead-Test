# The board's pictures (2026-12-24)

What each screen looks like, by "Mike's rules after v0.16.30" in `2026-12-23-one-flow-one-page.md`: a part's line is
the same on every screen. `op-page-text` (`tools/deadtest.py`) reads these pictures in this order and compares them with
what `src/deadtest/rows.txt` makes, so a line, a word or a key that changes in the table changes here too.

`>` and `<` are the arrows, `$xxxxxxxx` a CRC32, `V0.16.xx` the version. On a test's screen, what stands on a line that the
table leaves blank is the test's own drawing (in brackets where it stays as it is). A name with no result hasn't run yet.
A line is green when it is OK, red when it is BAD, grey for NONE and CAN'T TEST, black else.

## 1. Dead test, good, an XL/XE

```
 0 |DEAD TEST V0.16.xx             XL/XE    |
 1 |PASS                                    |
 2 |PIA        OK                           |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS         OK   REV 2                   |
 9 |SELF-TEST  OK                           |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 2. Dead test, PIA bad

```
 0 |DEAD TEST V0.16.xx             XL/XE    |
 1 |FAULT: PIA                              |
 2 |PIA        BAD: NOT THERE               |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS         OK   REV 2                   |
 9 |SELF-TEST  CAN'T TEST: PIA BAD          |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 3. Dead test, POKEY out

```
 0 |DEAD TEST V0.16.xx             XL/XE    |
 1 |FAULT: POKEY                            |
 2 |PIA        OK                           |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS         OK   REV 2                   |
 9 |SELF-TEST  OK                           |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      BAD: NOT THERE               |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 4. Dead test, no RAM, bank 2's turn, a 400/800

```
 0 |DEAD TEST V0.16.xx             400/800  |
 1 |FAULT: RAM                              |
 2 |PIA                                     |
 3 |ZERO PAGE                               |
 4 |STACK                                   |
 5 |BANK 1                                  |
 6 |BANK 2     BAD: NO RAM                  |
 7 |BANK 3                                  |
 8 |OS $D800                                |
 9 |OS $E000                                |
10 |OS $F000                                |
11 |ANTIC                                   |
12 |GTIA                                    |
13 |POKEY                                   |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |NO GO ON: BANK 1 BAD                    |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 5. Dead test, bank 2 bit 3

```
 0 |DEAD TEST V0.16.xx             400/800  |
 1 |FAULT: BANK 2                           |
 2 |PIA        OK                           |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     BAD: BIT 3                   |
 7 |BANK 3     OK                           |
 8 |OS $D800   OK   REV A/B                 |
 9 |OS $E000   OK   REV B                   |
10 |OS $F000   OK   REV B                   |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 6. Dead test, the $E000 chip out

```
 0 |DEAD TEST V0.16.xx             400/800  |
 1 |FAULT: OS $E000                         |
 2 |PIA        OK                           |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS $D800   OK   REV A/B                 |
 9 |OS $E000   BAD: NOT THERE               |
10 |OS $F000   OK   REV B                   |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |                                        |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 7. Menu, just after the RAM test

```
 0 |MENU                           XL/XE    |
 1 |NOT ALL TESTED                          |
 2 |PIA        OK                           |
 3 |ZERO PAGE  OK                          0|
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS                                     1|
 9 |SELF-TEST                               |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |BANK 4     OK   64K                     |
15 |BASIC                                   |
16 |KEYBOARD                               2|
17 |CONSOLE                                3|
18 |JOYSTICKS                              4|
19 |PADDLES                                5|
20 |SOUND                                  6|
21 |PICTURE                                7|
22 |SPACE/START/>=RUN  SELECT OPTION=MOVE   |
23 |0-7=RUN THAT TEST  9=LONG RAM TEST      |
```

## 8. Menu, good, all run

```
 0 |MENU                           XL/XE    |
 1 |PASS                                    |
 2 |PIA        OK                           |
 3 |ZERO PAGE  OK                          0|
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS         OK   REV 2                  1|
 9 |SELF-TEST  OK                           |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |BANK 4     OK   64K                     |
15 |BASIC      OK   REV C                   |
16 |KEYBOARD   OK                          2|
17 |CONSOLE    OK                          3|
18 |JOYSTICKS  OK                          4|
19 |PADDLES    OK                          5|
20 |SOUND      OK                          6|
21 |PICTURE    OK                          7|
22 |SPACE/START/>=RUN  SELECT OPTION=MOVE   |
23 |0-7=RUN THAT TEST  9=LONG RAM TEST      |
```

## 9. Menu, PIA bad

```
 0 |MENU                           XL/XE    |
 1 |FAULT: PIA                              |
 2 |PIA        BAD: REGISTER SELECT         |
 3 |ZERO PAGE  OK                          0|
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |OS         OK   REV 2                  1|
 9 |SELF-TEST  CAN'T TEST: PIA BAD          |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      OK                           |
14 |BANK 4     CAN'T TEST: PIA BAD          |
15 |BASIC      CAN'T TEST: PIA BAD          |
16 |KEYBOARD   OK                          2|
17 |CONSOLE    OK                          3|
18 |JOYSTICKS  CAN'T TEST: PIA BAD         4|
19 |PADDLES    OK                          5|
20 |SOUND      OK                          6|
21 |PICTURE    OK                          7|
22 |SPACE/START/>=RUN  SELECT OPTION=MOVE   |
23 |0-7=RUN THAT TEST  9=LONG RAM TEST      |
```

## 10. Menu, PIA, POKEY and bank 2 bad (the OS as the dead test read it)

```
 0 |MENU                           XL/XE    |
 1 |MANY FAULTS: CHECK THE POWER SUPPLY     |
 2 |PIA        BAD: NOT THERE               |
 3 |ZERO PAGE  OK                          0|
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     BAD: BITS 4 6                |
 7 |BANK 3     OK                           |
 8 |OS         OK   REV 2                  1|
 9 |SELF-TEST  CAN'T TEST: PIA BAD          |
10 |                                        |
11 |ANTIC      OK                           |
12 |GTIA       OK                           |
13 |POKEY      BAD: NOT THERE               |
14 |BANK 4     CAN'T TEST: PIA BAD          |
15 |BASIC      CAN'T TEST: PIA BAD          |
16 |KEYBOARD   CAN'T TEST: POKEY BAD       2|
17 |CONSOLE    OK                          3|
18 |JOYSTICKS  CAN'T TEST: PIA BAD         4|
19 |PADDLES    CAN'T TEST: POKEY BAD       5|
20 |SOUND      CAN'T TEST: POKEY BAD       6|
21 |PICTURE    OK                          7|
22 |SPACE/START/>=RUN  SELECT OPTION=MOVE   |
23 |0-7=RUN THAT TEST  9=LONG RAM TEST      |
```

## 11. RAM test, running, START held

```
 0 |RAM TEST                       XL/XE    |
 1 |TESTING                                 |
 2 |                                        |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2                                  |
 7 |BANK 3                                  |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BANK 4                                  |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |HELD: START                             |
22 |S/SELECT/<=SKIP                         |
23 |                                        |
```

## 12. RAM test, good

```
 0 |RAM TEST                       XL/XE    |
 1 |PASS                                    |
 2 |                                        |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BANK 4     OK   64K                     |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 13. RAM test, bank 2 bad

```
 0 |RAM TEST                       XL/XE    |
 1 |FAULT: BANK 2                           |
 2 |                                        |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     BAD: BIT 4                   |
 7 |BANK 3     OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BANK 4     OK   64K                     |
15 |                                        |
16 |FIRST $5234  WROTE $00  READ $10        |
17 |ERRORS 8192                             |
18 |ONE BIT: ONE RAM CHIP                   |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 14. RAM test, PIA bad, an XL/XE

```
 0 |RAM TEST                       XL/XE    |
 1 |NOT ALL TESTED                          |
 2 |                                        |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BANK 4     CAN'T TEST                   |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 15. RAM test, PIA bad, a 400/800

```
 0 |RAM TEST                       400/800  |
 1 |PASS                                    |
 2 |                                        |
 3 |ZERO PAGE  OK                           |
 4 |STACK      OK                           |
 5 |BANK 1     OK                           |
 6 |BANK 2     OK                           |
 7 |BANK 3     OK                           |
 8 |                                        |
 9 |                                        |
10 |                                        |
11 |                                        |
12 |                                        |
13 |                                        |
14 |BANK 4     NONE                         |
15 |                                        |
16 |                                        |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 16. Test 1, good, a 400/800, the PIA bad or not

```
 0 |TEST 1: ROM                    400/800  |
 1 |PASS                                    |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |OS $D800   OK   REV A/B                 |
 9 |OS $E000   OK   REV B                   |
10 |OS $F000   OK   REV B                   |
11 |                                        |
12 |CRC32 $D800     $xxxxxxxx               |
13 |CRC32 $E000     $xxxxxxxx               |
14 |CRC32 $F000     $xxxxxxxx               |
15 |BASIC      NONE                         |
16 |                                        |
17 |CARTRIDGE  OK                           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 17. Test 1, a bad OS chip

```
 0 |TEST 1: ROM                    400/800  |
 1 |FAULT: OS $E000                         |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |OS $D800   OK   REV A/B                 |
 9 |OS $E000   BAD: UNKNOWN                 |
10 |OS $F000   OK   REV B                   |
11 |                                        |
12 |CRC32 $D800     $xxxxxxxx               |
13 |CRC32 $E000     $xxxxxxxx               |
14 |CRC32 $F000     $xxxxxxxx               |
15 |BASIC      NONE                         |
16 |                                        |
17 |CARTRIDGE  OK                           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 18. Test 1, PIA bad, an XL/XE

```
 0 |TEST 1: ROM                    XL/XE    |
 1 |NOT ALL TESTED                          |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |OS         OK   REV 2                   |
 9 |SELF-TEST  CAN'T TEST                   |
10 |                                        |
11 |                                        |
12 |CRC32 OS        $xxxxxxxx               |
13 |                                        |
14 |                                        |
15 |BASIC      CAN'T TEST                   |
16 |                                        |
17 |CARTRIDGE  OK                           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 19. Test 1, bank 2 bad: the CRC32 and BASIC need good RAM

```
 0 |TEST 1: ROM                    XL/XE    |
 1 |NOT ALL TESTED                          |
 2 |                                        |
 3 |                                        |
 4 |                                        |
 5 |                                        |
 6 |                                        |
 7 |                                        |
 8 |OS         OK   REV 2                   |
 9 |SELF-TEST  OK                           |
10 |                                        |
11 |                                        |
12 |CRC32 OS        CAN'T TEST              |
13 |                                        |
14 |                                        |
15 |BASIC      CAN'T TEST                   |
16 |                                        |
17 |CARTRIDGE  OK                           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 20. Test 2, good

```
 0 |TEST 2: KEYBOARD               XL/XE    |
 1 |PASS                                    |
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
15 |                                        |
16 |KEYBOARD   OK                           |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 21. Test 2, POKEY out

```
 0 |TEST 2: KEYBOARD               XL/XE    |
 1 |NOT ALL TESTED                          |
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
16 |KEYBOARD   CAN'T TEST                   |
17 |                                        |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 22. Test 3, good

```
 0 |TEST 3: CONSOLE                XL/XE    |
 1 |PASS                                    |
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
16 |                                        |
17 |CONSOLE    OK                           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 23. Test 3, GTIA out

```
 0 |TEST 3: CONSOLE                XL/XE    |
 1 |NOT ALL TESTED                          |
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
17 |CONSOLE    CAN'T TEST                   |
18 |                                        |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 24. Test 4, good

```
 0 |TEST 4: JOYSTICKS              400/800  |
 1 |PASS                                    |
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
17 |                                        |
18 |JOYSTICKS  OK                           |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 25. Test 4, PIA out

```
 0 |TEST 4: JOYSTICKS              XL/XE    |
 1 |NOT ALL TESTED                          |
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
17 |                                        |
18 |JOYSTICKS  CAN'T TEST                   |
19 |                                        |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 26. Test 5, good

```
 0 |TEST 5: PADDLES                XL/XE    |
 1 |PASS                                    |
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
18 |                                        |
19 |PADDLES    OK                           |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 27. Test 5, POKEY out

```
 0 |TEST 5: PADDLES                XL/XE    |
 1 |NOT ALL TESTED                          |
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
18 |                                        |
19 |PADDLES    CAN'T TEST                   |
20 |                                        |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 28. Test 6, good

```
 0 |TEST 6: SOUND                  XL/XE    |
 1 |PASS                                    |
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
19 |                                        |
20 |SOUND      OK                           |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 29. Test 6, POKEY out

```
 0 |TEST 6: SOUND                  XL/XE    |
 1 |NOT ALL TESTED                          |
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
19 |                                        |
20 |SOUND      CAN'T TEST                   |
21 |                                        |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```

## 30. Test 7, page 1

```
 0 |TEST 7: PICTURE                XL/XE    |
 1 |TESTING                                 |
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
17 |(the ATARI sprites, 17 to 20)           |
18 |                                        |
19 |                                        |
20 |                                        |
21 |PICTURE                                 |
22 |COLORS RIGHT?  Y/START  X/<             |
23 |                                        |
```

## 31. Test 7, ANTIC or GTIA out

```
 0 |TEST 7: PICTURE                XL/XE    |
 1 |NOT ALL TESTED                          |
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
20 |                                        |
21 |PICTURE    CAN'T TEST                   |
22 |SPACE/START/>=GO ON                     |
23 |T/SELECT=TONES  F/OPTION=FLASH          |
```
