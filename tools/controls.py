#!/usr/bin/env python3
"""The three ways (ruling R-3W) as one table, and the checks it makes.

  python tools/controls.py --list     the prompts and their walks, the checks counted per
                                      suite and kind

MAP is the spec's mapping (docs/superpowers/specs/2026-12-19-three-ways-design.md): each
function's one key (KBCODE), one console key (its CONSOL bit) and one stick direction (its
PORTA nibble bit, read on stick 1 and on stick 2); WAYX the two screens with a row of their
own. PROMPTS is every prompt place of the inventory (D1-D10 the dead test, S1-S17 the
suite): the functions it offers, each with the effect a check looks for, and the ways the
spec's "Where three can't be" leaves out.

A prompt is reached by a walk (WALKS): an image, its simulator options and the steps to it,
each (prompt, the text that says it is up, the function or key that leaves it). No time is
written or measured (ruling T2-2): every press is sim.py's --on, made when the step's text
is on the screen and the second before had no sound and no screen-off write (so a sound or
a dark screen after the press is the press's), each step after the one before; sim.py
prints when each was made and the screen then and 1 s later, and the check's one look
(judge) reads those. A press is a 0.5 s tap (ruling T2-4: a short tap must be taken).

checks(suite) makes, in that suite's own check format:
  3w-<ID>[.<walk>]-<fn>-<way>         one way of one function at one prompt: the press, and
                                      its effect within 1 s (way: key, con, s1, s2; the first
                                      walk a prompt is in has the bare ID)
  ...-<chip>out[-xl|-xe]              the same with another chip out (its inputs ignored,
                                      this way still acts), on the 400/800's random bus
                                      (--emptyread noise) and the 64K XL/XE's $FF one (not
                                      GTIA in the suite: no picture, ruling T2c-1, no text
                                      to walk by: 3w-out-gtia judges it)
  3w-both                             SPACE and down together at test 1's result (the
                                      cartridge): go on, never the tones too
  3w-<ID>[.<walk>]-noalias[-...out]   every input the prompt has no function for: a plain
                                      key (A), SHIFT, CONTROL, BREAK, fire 1, fire 2, the
                                      other console keys and directions together, then each
                                      other function's letter: nothing happens
  3w-<ID>[.<walk>]-<fn>-<way>-early   the prompt's first function, each way, tapped as its
                                      text shows (no wait, no quiet second: before or in its
                                      code): a short tap is taken there too (ruling T2-5), its
                                      effect there by 1 s after the code's end (T2-7)
  3w-held-<input>                     that input held from power-on: another chip's way
                                      still goes on (stick1, stick2: the other stick's)
  3w-worn-stick1                      stick 1 worn (a direction held, its contact opening at
                                      random: sim.py's --joybounce): stick 2's way goes on
  3w-handoff-<group>                  the dead test's hand-off (Task 2b): a group (key, con,
                                      stick1, stick2) held as the dead test samples it and let
                                      go before the suite starts is not read by the suite (its
                                      tap at the RAM summary: nothing; another way's: the
                                      tones; the other stick's for a stick), INSTAT as handed
  3w-handoff-again, -memback          the cartridge's status after the RAM test again (0 on
                                      the menu: kept) and back from the long memory test (its
                                      image lay over the page: kept in low RAM, Task 6;
                                      -memback-stick1: stick 1 the dead test found held is
                                      still dropped there; -memin-stick1: and in the long test)
  3w-start-<image>[-gtiaout[-xl]]     a tape's and a disk's start test (each image that has
                                      it; diskram8: the boot disk on an 8K machine): stick 1
                                      held from power-on, or GTIA out, is in INSTAT, and INOK
                                      is made from it
  3w-out-<chip>[-<chip>][-xl]         the chip (or two) out from power-on, the ways left
                                      pressed in turn: a tape or a disk comes to the results
                                      page; the cartridge's dead test (POKEY, GTIA, the PIA,
                                      ANTIC and each pair) reaches the suite: its menu, each
                                      test whose chip is out NOT TESTED (PART) on it, or with
                                      ANTIC out (no menu) test 2 over and none of those run
                                      (MRUN) (Task 2c)
  3w-out-<chip>-noram                 ... with no RAM (bank 1 not proved): the dead test's
                                      loop, never the suite (R31)
  3w-lost-pia, -gtia, 3w-tap-<group>, 3w-D6-key-untrusted, 3w-D6-other-key, the dead test's 3w-both
                                      the dead test's own (dead(), Task 4)
  3w-D6n-<fn>-<way>, 3w-D6n-noalias   the speaker's round with bank 1 not proved (ruling T4-8),
                                      each way held 1.5 s in the round itself (dead(), Task 5)
  3w-D7-nogo, 3w-D8-nogo              a turn with no RAM, the go-on's three ways: the turn
                                      stays the dead test's (R31; dead(), Task 5)
NEVER lists what is not run (the fault scout's never-run combinations).
"""
import functools
import re
from collections import namedtuple
from pathlib import Path

LPS = 15700                     # scan lines a second (carttest.LINES_PER_S: the events' clock)

# function: (KBCODE, CONSOL bit, PORTA nibble bit): SPACE/START/right, Y, N/SELECT/down, T,
# F/OPTION/up, R, the menu's down and up (no key: a digit runs its line), S/SELECT/left
MAP = {'on': (0x21, 1, 8), 'yes': (0x2B, 1, 8), 'no': (0x23, 2, 2), 'tones': (0x2D, 2, 2),
       'flash': (0x38, 4, 1), 'retest': (0x28, 1, 8), 'down': (None, 2, 2), 'up': (None, 4, 1),
       'skip': (0x3E, 2, 4)}
# ... but: test 3's skip is X; the one screen with four functions for three console keys (the
# 8K RAM tape's stage 1 summary on 16K+): retest R / OPTION / left, flash F and up only
WAYX = {('S12', 'skip'): (0x16, 2, 4), ('S2b', 'retest'): (0x28, 4, 4), ('S2b', 'flash'): (0x38, None, 1)}
WAYS = ('key', 'con', 's1', 's2')
CHIP = {'key': 'pokey', 'con': 'gtia', 's1': 'pia', 's2': 'pia'}    # the chip a way is read on
COL = {'key': 0, 'con': 1, 's1': 2, 's2': 2}
CON = {1: 'START', 2: 'SELECT', 4: 'OPTION'}
DIR = {1: 'UP', 2: 'DOWN', 4: 'LEFT', 8: 'RIGHT'}

# The fault scout's never-run combinations (its "Left out" list): not simulated; for them
# only the held inputs are checked.
NEVER = {
    'never runs (held inputs only)': ('C1', 'C2', 'C3', 'O2 (400/800)', 'O3 (XL/XE)',
                                      'O6 on the whole OS', 'A2', 'G2', 'PW3', 'IN15 (XL/XE)'),
    'the cartridge never starts': ('O10 (XL/XE)',),
    'tapes and disks never load': ('PK1', 'PK10', 'PI1', 'any pair with POKEY or the PIA out'),
    'no go (never the suite, R31)': ('R2', 'R5', 'PW1', 'any pair with them'),
    'three input chips out': ('Mike asked for two at most',),
}
LOADS = ('gtia',)               # the one input chip a tape or a disk still loads without
# the chips whose out means no picture (the suite's DISPOK 0: no screen text to walk by, no
# menu, the tests in order): ANTIC, and GTIA, which makes the video signal (ruling T2c-1)
DARK = ('antic', 'gtia')

# Prompt: images (the walks it is in), reach (walk: its simulator options with the --on
# presses that bring it up), functions (function: effect) and exceptions (function: the ways
# the spec leaves out, of key, con, stick). Effects, each 1 s after the press: next (the next
# step's text up, or this prompt's gone, or a piece LOADING), gone (this prompt's text gone, a screen up),
# stop (the long memory test's STOPREQ 1 at the run's end), sound (a sound starts, the prompt stays), top (the code from its top: its first note starts,
# the prompt stays), off (the screen off: DMACTL 0), handed (the dead
# test's hand-over), round (the dead test's next round: the text gone, no hand-over), down,
# up (the menu's line), ('to', text), ('not', text): this prompt's gone and text not up,
# ('handed', s): within s seconds, not 1, again (the test again: this prompt's text gone for 1.5 s, then a suite
# screen up, in the time the test takes; a flash leaves the screen off; ('again', cond): that
# screen, where going on would bring a suite screen too), ('then', cond): that screen comes, in the walk's time (what only this function
# brings: a skip's own word, the loading a retest never starts), ('result', regex): the walk gone on
# by its own presses to the test's result, whose screen has regex (a function told from the
# prompt's other one: yes from no, the check from its skip).
Prompt = namedtuple('Prompt', 'id images reach functions exceptions')
HOLDS = {'on': 'next', 'tones': 'sound', 'flash': 'off'}
DEADHOLD = {'on': 'handed', 'tones': 'sound', 'flash': 'off'}
TURN = {'on': 'handed', 'tones': 'round', 'flash': 'off'}
# ... a ROM-phase turn's (the three-ways plan's Task 5): its screen goes off for its words by
# itself, 1.5 s after it comes, so the effects that only a press brings: the next round begun
# (restart: the first dead bank entered within 1 s) and the screen off while the tap is down
# (offnow: within 0.45 s); the press 0.3 s after the line shows, in its first 1.5 s (cond)
TURNK = {'on': 'handed', 'tones': 'restart', 'flash': 'offnow'}
TURNS = ('D7', 'D7g', 'D8', 'D8g', 'D9t')
ASK = lambda n: {'yes': ('result', f'TEST {n} PASS'), 'no': ('result', f'TEST {n} fail')}
ALL = ('key', 'con', 'stick')
_P = {
    # the dead test (8 Mbit banks 4-65; D10 the 8K standalone)
    'D1': (DEADHOLD, {}),                       # a fault's results, bank 1 proved
    'D2': (DEADHOLD, {}),                       # the pass's hold
    'D3': (TURN, {'on': ALL}),                  # no RAM: nothing goes on (R31)
    'D4': ({'on': ('handed', 8)}, {}),          # words on POKEY: a key stops the word, START
    'D5': ({'on': ('handed', 8)}, {}),          # and right act at the phrase's end; the speaker's
    'D6': (DEADHOLD, {}),                       # the speaker's round
    'D7': (TURNK, {'on': ALL}),                 # a ROM-phase turn (kernel show), no RAM (R31: no
                                                # go-on: 3w-D7-nogo)
    'D7g': (TURNK, {f: ('stick',) for f in TURN}),  # ... with bank 1 proved: a bad-PIA round's
                                                # turns (NOPIABK's pause runs the ROM phase; a
                                                # PIA-good round with it proved has none): the
                                                # PIA is out there, so no stick
    'D8': (TURNK, {'on': ALL}),                 # a turn on the plain show (VCOUNT stuck: the
                                                # clock probe's P_FRAME fails), no RAM (3w-D8-nogo)
    'D8g': (TURNK, {f: ('stick',) for f in TURN}),  # ... with bank 1 proved (a bad-PIA round's)
    'D9': ({'on': 'handed'}, {'on': ('key',)}),     # POKEY out: the keyboard is never read
    'D9t': (TURNK, {f: ('key',) for f in TURN}),    # ... its turns after the code (the plain show),
                                                # bank 1 proved (F14-2): the console keys and the
                                                # sticks; not proved they read none (T4-8:
                                                # deadtest.py's pk-out-allheld-noram)
    'D10': ({'tones': 'top', 'flash': 'off'}, {}),      # the standalone: no suite to go on to;
                                                # its fault's code plays round after round by
                                                # itself, so the code again is told by its top
                                                # (the doom's first note) started in the code's
                                                # middle (check's press: 3.5 s after the text, in
                                                # its beeps; the other presses in the quiet second
                                                # after its closer, 0.9 s before the next doom)
    # the suite
    'S1': ({'skip': ('then', 'RAM NOT TESTED')}, {}),   # the RAM test running (its own end
                                                # never says that)
    'S2': (HOLDS, {}),                          # the RAM summary that goes on
    'S2b': ({**HOLDS, 'on': ('then', 'LOADING'), 'retest': ('again', '##ram#test#&&!RESULT:&&!LOADING')}, {}),  # ... with a
                                                # retest too (WAYX): stage 1's test again, no loading
    'S3': ({'retest': 'again', 'tones': 'sound', 'flash': 'off'}, {}),   # an end
    'S4': (HOLDS, {}),                          # a test's result
    'S5': (HOLDS, {}),                          # the results page; the memtest's summary
    'S6': ({'on': 'next', 'down': 'down', 'up': 'up'}, {}),     # the menu
    'S7': ({'yes': ('result', r'(?m)TEST 3 fail, ITEMS 1 2 3 *$'),     # test 3's speaker: heard it?
            'no': ('result', 'TEST 3 fail, ITEMS 1 2 3 4')}, {}),      # (the walk leaves its keys
                                                # unseen, items 1-3; a no is item 4: t_con.asm)
    'S7v': (ASK(6), {}), 'S8': (ASK(6), {}), 'S9': (ASK(7), {}),    # a voice? all 7? looks right?
    'S10': ({'skip': ('then', 'TEST 1 SKIPPED')}, {}),  # test 1's count of the cartridge
    'S11': ({'on': 'next'}, {'on': ('key',)}),  # test 2: the keyboard is under test
    'S12': ({'on': ('to', 'CONSOLE SPEAKER'), 'skip': ('not', 'CONSOLE SPEAKER')},  # test 3
            {'on': ('con',), 'skip': ('con',)}),
    'S13': ({'on': 'next'}, {'on': ('stick',)}),    # test 4: the sticks
    'S14': ({'on': ('result', 'TEST 5 fail'), 'skip': ('result', 'TEST 5 PASS')}, {}),  # test 5:
                                                # unplug, then check or skip (ARGX: a paddle in)
    'S15': ({'on': 'next'}, {'on': ('stick',)}),    # test 5's live part: the triggers' lines
    'S16': ({'on': 'stop'}, {}),                # the long memory test: its stop is taken at the
                                                # press (STOPREQ, peeked: MEMBSS), the row's
                                                # ENDING AFTER PASS only at the pass's next step
    'S17': ({'on': 'gone'}, {}),                # a sector won't read: try again
}
# the inputs a prompt's test reads as its subject: a noalias check leaves them alone
UNDER = {'S11': ('key',), 'S12': ('con',), 'S13': ('stick', 'fire'), 'S15': ('stick',),
         'S14': ('stick',)}
# prompts whose screen moves on by itself (the no-RAM turns, words): a noalias check there
# can only say that nothing went on
MOVES = ('D1', 'D3', 'D4', 'D5', 'D7', 'D7g', 'D8', 'D8g', 'D9', 'D9t')   # (D1, D9: a fault's screen goes off for its words by
#   itself, 11 s into each round and at the speaker's code's end; D2, the pass's hold, is the same
#   reader's full check: show.asm's tick; D6 the speaker's, spkbank.asm's spk_k)
# prompts whose screen goes off by itself while they wait (the long memory test's refresh
# check, 5 s twice a pass): a noalias check there takes the screen off as no press's
DARKS = ('S16', 'S8')   # (S8, HEARD ALL 7?: the seven voices again with the screen off, 3.0 s
#   after the question shows, 5.5 s each, then the question again: a noalias press's second
#   met it, measured: Task 9b)
LOUD = ('S7', 'S7v', 'S17')     # a question (or the disk error) whose sound plays on while it waits
# S16's checks peek the long test's STOPREQ (tape2/main.asm: BSS + $E2) at their end: 1 after
# a stop's press, 0 after a noalias check's (Task 6's fix round 1: the row's text comes up to
# a march later, so a wrong stop was never seen and a press inside a march failed falsely).
# In the page of the copy that runs then (_stopreq: copy A's, or, the run's last PC in copy B,
# its: the other's page is under test, any value). The walk's image's labels (build/NAME.lab;
# the disk set's 8K disk loads the 16k one on the walk's 48K; the 8k tape has no copy B)
MEMBSS = {'cart9': 'diag-memtest-cart', '8kmem': 'diag-8k-memtest', '16kmem': 'diag-16k-memtest',
          'disk9': 'disk-mem', 'd8kmem': 'diag-16k-memtest', 'd8kmem8': 'diag-8k-memtest',
          'd16kmem': 'diag-16k-memtest'}


def mempeek(walk, xl):
    """An S16 check's options: its long test's BSS page, copy A's and copy B's (BOFF pages on,
    on an XL/XE BOFFXL: the build's labels; no build yet: 0, the check fails)."""
    path = BUILD / f'{MEMBSS[walk]}.lab'
    a = int(bssof(MEMBSS[walk]), 16)
    text = path.read_text(encoding='latin-1') if path.exists() else ''
    off = re.search(r' -d:BOFF=\$([0-9A-Fa-f]+)', text)
    xo = re.search(r'^00\s+([0-9A-F]{4})\s+BOFFXL$', text, re.M)
    off = int((xo if xl and xo else off)[1], 16) if off else 0
    return ['--bss', hex(a), '--peek', 'E2-E2'] + (['--bssb', hex(a + 256 * off)] if off else [])


def _stopreq(out):
    """STOPREQ at a run's end, two hex digits (None: no peek): the running copy's."""
    a = re.search(r'^BSS \$([0-9A-F]{4}) \+E2: ([0-9A-F]{2})', out, re.M)
    b = re.search(r'^BSSB \$([0-9A-F]{4}) \+E2: ([0-9A-F]{2})', out, re.M)
    pc = re.search(r'ended at \d+ s, PC \$([0-9A-F]{4})', out)
    if not a:
        return None
    if b and pc and 0x0800 + int(b[1], 16) - int(a[1], 16) <= int(pc[1], 16) < int(b[1], 16) + 0x100:
        return b[2]
    return a[2]
# S14's checks run with a paddle in every port (sim.py --pot): the open-input check then
# fails test 5, its skip doesn't
ARGX = {'S14': ['--pot', '100']}

# The machines. T_GO: the key in the 8 Mbit's pass hold (carttest.T_GO, its hand-over at
# 17.35 s); T_HO: a chip out from just after it, before the suite's boot asks (deadtest.T_HO)
T_GO, T_HO = 17.34, 17.44
NOPICK = ['--pick', 'START:999']                # (no START at sim.py's .car default, 1 s)
GO8M = NOPICK + ['--kb', f'21:{T_GO}:0.1']
BUS800 = ['--emptyread', 'noise', '--floatnoise']
XL3 = ['--xl', '--osrom', '@29F133F7']          # (@CRC: each suite puts the ROM's file)
DIGIT = dict(zip('1234567890', ('1F', '1E', '1A', '18', '1D', '1B', '33', '35', '30', '32')))

# Steps: (prompt, the text that says it is up ('!text': gone; a number: that many seconds
# into the step before's text, words playing), the press that leaves it: a function, a
# digit's KBCODE, or None (it passes by itself, or the walk ends here)[, the seconds it may
# take to come, if over 40: a check's run is bounded by their sum]).
T2 = [('S11', 'PRESS EVERY KEY', 'on')]
T3 = [('S12', 'ONE DEAD?', 'on'), ('S7', 'CONSOLE SPEAKER', 'yes')]
T4 = [('S13', 'MOVE EACH STICK', 'on')]
T5 = [('S14', 'UNPLUG ALL', 'on'), ('S15', 'TURN EACH', 'on')]
T6 = [('S7v', f'VOICE {n}:', 'yes') for n in (1, 2, 3, 4)]
T6H = T6 + [('S8', 'HEARD ALL 7?', 'yes', 60)]
T7 = [('S9', '#7#gtia/antic', 'yes'), ('S9', '#7#video#modes', 'yes')]
END = [('S3', 'DONE.', None)]
RES = lambda n, back=True: [('S4', f'TEST {n} ', 'on')] + [('S6', '##menu#', None)] * back
MEM = [('S16', 'END AFTER PASS', 'on'), ('S3', '##summary#', None, 90)]


def menu(pre, lines, t6=T6, mem=None):
    """A menu image's walks: pre (the steps to the menu, its S6 last) then each line's key."""
    tests = {'2': T2 + RES(2), '3': T3 + RES(3), '4': T4 + RES(4), '5': T5 + RES(5),
             '6': t6 + RES(6), '7': T7 + RES(7),
             '8': [('S5', '##results#', 'on'), ('S6', '##menu#', None)],
             '9': mem or [], '0': []}
    go = lambda d: pre[:-1] + [(*pre[-1][:2], DIGIT[d])]
    return {'': pre, **{d: go(d) + tests[d] for d in lines if tests[d]}}


RAMSUM = [('S1', '##ram#test#', None), ('S2', '##summary#', 'on', 90)]
CART = RAMSUM + [('S10', 'SKIPS THIS CHECK', None), ('S4', 'TEST 1 ', 'on', 60), ('S6', '##menu#', None)]
BOOT = RAMSUM + [('S4', 'TEST 1 ', 'on', 60), ('S6', '##menu#', None, 60)]
# An 8K tape in parts (the three-ways plan's Task 8: every one but the sound tape): its
# program loads after its start part, 34-38 records of 2.46 s (PARTLOAD: its first step's
# wait; the RAM tape's stage 2, its part 3, 40 records after its go-on)
PARTLOAD = 150
late = lambda steps, s=PARTLOAD: [(*steps[0][:3], s)] + steps[1:]



def _d1(name):
    """The sectors of an 8K tape's start part on its disk (build/NAME.d1.bin; no build yet: 30)."""
    p = Path(__file__).resolve().parent.parent / 'build' / f'{name}.d1.bin'
    return p.stat().st_size // 128 if p.exists() else 30


TAPE8 = {       # the 8K tapes, and their disk-set copies (the same steps)
    '8k01': (['--ram', '0x2000'], [('S3', 'RESULT:', None, PARTLOAD)]),
    '8k01x': ([], [('S2b', 'RESULT:', 'on', PARTLOAD), ('S3', '##summary#', None, 90 + PARTLOAD)]),
    '8k02': ([], [('S3', 'DONE.', None, PARTLOAD)]),
    '8k03': ([], late(T2 + RES(2, False) + T3 + END)),
    '8k04': ([], late(T4 + RES(4, False) + T5 + END)),
    '8k05': ([], T6 + END),
    '8k06': ([], late(T7 + END)),
    '8kmem': ([], [('S16', 'END AFTER PASS', 'on', PARTLOAD), ('S3', 'RESULT', None, 90)]),
}
# walk: (suite, image, simulator options, steps)
WALKS = {
    **{f'cart{d}': ('carttest', 'diag-cart-8mbit.car', GO8M, s)
       for d, s in menu(CART, '234567890', T6H, [('S16', 'END AFTER PASS', 'on'),
                                                 ('S5', '##summary#', 'on', 90),
                                                 ('S6', '##menu#', None)]).items()},
    **{k: ('carttest', f'diag-8k-0{k[3]}-{n}.cas' if k[2] == '0' else 'diag-8k-memtest.cas', *v)
       for (k, v), n in zip(TAPE8.items(), ('ram', 'ram', 'rom', 'input', 'ports', 'sound', 'video', ''))},
    '16k01': ('carttest', 'diag-16k-01-ram.cas', [], [('S3', '##summary#', None, 90)]),
    **{f'16k02{d}': ('carttest', 'diag-16k-02-system.cas', [], s)
       for d, s in menu([('S6', '##menu#', None)], '2345678').items()},
    '16k02t1': ('carttest', 'diag-16k-02-system.cas', [],
                [('S6', '##menu#', DIGIT['1']), ('S4', 'TEST 1 ', 'on', 60), ('S6', '##menu#', None)]),
    '16k03': ('carttest', 'diag-16k-03-hello.cas', [], T6H + END),
    **{f'32k{d}': ('carttest', 'diag-32k-xl-xe.cas', ['--xl'], s)
       for d, s in menu(BOOT, '2345678').items()},
    'ctl': ('carttest', 'diag-controls.cas', [], T2 + RES(2, False) + T4 + RES(4, False) + T5 + END),
    '16kmem': ('carttest', 'diag-16k-memtest.cas', [], MEM),
    # the boot disk (FAST: disktest's real_disk), 16K and up, and an 8K machine's RAM piece.
    # With real OS ROMs (XL3; the 400/800's rev B NTSC) since the three-ways plan's Task 7,
    # as the cartridge's walks: test 1 passes, its result the charge and the wait. On
    # sim.py's stand-in ROM it fails, and a tap of the flash's way as a fault's long code
    # plays is kept and taken at the code's end (ruling T3-1), not within the judge's second
    **{f'disk{d}': ('disktest', 'diag-disk-fast.atr', XL3, s)
       for d, s in menu(BOOT, '234567890', T6H, [('S16', 'END AFTER PASS', 'on'),
                                                 ('S5', '##summary#', 'on', 90),
                                                 ('S6', '##menu#', None, 60)]).items()},
    'diskram8': ('disktest', 'diag-disk-fast.atr', ['--ram', '0x2000', '--osrom', '@0E86D61D'],
                 [('S1', 'SKIP', None), ('S2', 'RESULT:', 'on'), ('S4', 'TEST 1 ', None, 60)]),
    'diskerr': ('disktest', 'diag-disk-fast.atr', XL3 + ['--diskerr', '@MENU:1'],
                [('S2', '##summary#', 'on', 90), ('S17', 'DISK ERROR', 'on', 60),
                 ('S4', 'TEST 1 ', None, 60)]),
    # ... a sector inside the long test's piece (its fifth: MEM loads at $0800, over the
    # results page, from its second sector on: fix round 1's I1), and on an 8K machine the
    # summary's piece's first (the masks through ownram's save and put back)
    'diskerrmem': ('disktest', 'diag-disk-fast.atr', XL3 + ['--diskerr', '@MEM+4:1'],
                   BOOT[:-1] + [('S6', '##menu#', DIGIT['9'], 60), ('S17', 'DISK ERROR', 'on', 60)]),
    'diskerr8': ('disktest', 'diag-disk-fast.atr',
                 ['--ram', '0x2000', '--osrom', '@0E86D61D', '--diskerr', '@SUM8:1'],
                 [('S1', 'SKIP', None), ('S17', 'DISK ERROR', 'on', 60), ('S2', 'RESULT:', None, 60)]),
    # the disk set: the 8K tapes' steps
    **{f'd{k}': ('disktest', f'diag-8k-0{k[3]}-{n}.atr' if k[2] == '0' else 'diag-8k-memtest.atr', *v)
       for (k, v), n in zip(TAPE8.items(), ('ram', 'ram', 'rom', 'input', 'ports', 'sound', 'video', ''))},
    'd8k05': ('disktest', 'diag-8k-05-sound.atr', [], T6H + END),   # (16K and up: its "hello" too)
    # (the ROM disk with a real OS ROM, the 400/800's rev B NTSC, as the boot disk's walks: on
    # sim.py's stand-in test 1 fails, and a flash's tap in its long code is taken at the code's
    # end, ruling T3-1, not within the judge's second)
    'd8k02': ('disktest', 'diag-8k-02-rom.atr', ['--osrom', '@0E86D61D'], TAPE8['8k02'][1]),
    # an 8K tape in parts, its program's third record not read (sim.py's --taperr: a timeout,
    # then the part played again), and its disk's copy, the program's third sector (--diskerr):
    # the loader in low RAM's try again (low.asm's ln_in: S17's three ways)
    '8k02err': ('carttest', 'diag-8k-02-rom.cas', ['--taperr', '3'],
                [('S17', 'TAPE ERROR', 'on', PARTLOAD), ('S3', 'DONE.', None, PARTLOAD)]),
    'd8k02err': ('disktest', 'diag-8k-02-rom.atr',
                 ['--osrom', '@0E86D61D', '--diskerr', f'{_d1("diag-8k-02-rom") + 3}:1'],
                 [('S17', 'DISK ERROR', 'on', 60), ('S3', 'DONE.', None, 60)]),
    # (the memory test's disk under 16K: the 8K tape's own program, its two parts behind the
    # two-program boot; d8kmem's 48K loads the 16k one)
    'd8kmem8': ('disktest', 'diag-8k-memtest.atr', ['--ram', '0x2000'], TAPE8['8kmem'][1]),
    'd16kmem': ('disktest', 'diag-16k-memtest.atr', [], MEM),
    # the dead test
    'dfault': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--stuck', '2:5:0'],
               [('D1', 'INPUT  KEY', None), ('D4', '!#dead#test#', None), ('D5', 2.5, None)]),
    'dpass': ('deadtest', 'diag-cart-8mbit.car', NOPICK, [('D2', 'DEAD TEST -- PASS', None)]),
    'dnoram': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--ram', '0'],
               [('D3', 'ZERO PAGE  BAD', None), ('D7', 'OS $D800   REV', None)]),
    'dspk': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--pokeyt4dead'],
             [('D6', 'BEEPS ON THE SPEAKER', None)]),
    'dnopia': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--nopia'],
               [('D7g', 'OS $D800   REV', None, 90)]),
    'dplain': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--ram', '0', '--vcountstuck', '0'],
               [('D8', 'OS $D800   REV', None, 90)]),
    'dplaing': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--nopia', '--vcountstuck', '0'],
                [('D8g', 'OS $D800   REV', None, 90)]),
    'dnopokey': ('deadtest', 'diag-cart-8mbit.car', NOPICK + XL3 + ['--nopokey'],
                 [('D9', '=GO ON', None),            # (the results page's row 22, START/right=GO ON, while
                  #   the code plays: there the round reads; then its turns, on the plain show)
                  ('D9t', 'OS $C000   REV', None, 90)]),
    # (the standalone reads its keys on a fault only: a pass has no code to play again and row
    # 22 is blank there; bank 2's D5 stuck, as dfault's)
    'dalone': ('deadtest', 'diag-deadtest.car', NOPICK + ['--stuck', '2:5:0'],
               [('D10', 'DEAD TEST -- FAULT', None)]),
}
# A copy of the suite's code of its own: (label, the step it starts at; None: after the menu
# line's key): the cartridge's bank, the boot disk's piece, the 8K machine's RAM piece, the 8K
# RAM tape's part 2. A prompt is checked once in each (the disk's menu is one piece: once).
PIECE = {**{f'cart{d}': (b, None) for d, b in zip('23456789', ('KBBK', '2', '2', '2', '2', 'SYSCBK', '1', '3'))},
         **{f'disk{d}': (b, None) for d, b in zip('23456789', ('INPUT', 'CONSOLE', 'PORTS', 'PORTS', 'SOUND',
                                                                'VIDEO', 'RESULTS', 'MEM'))},
         'diskram8': ('RAM8', 0), '8k01x': ('part3', 1), 'd8k01x': ('part3', 1),
         'd8kmem8': ('8K', 0),      # (the disk's other program: d8kmem's is the 16k one)
         'diskerrmem': ('MENU>MEM', 4), 'diskerr8': ('RAM8>SUM8', 1)}   # (the loader's copy that
#   reads, and what it loads)
FN = {'deadtest': 'fn', 'carttest': 'fn', 'disktest': 'fnout'}     # each suite's f(screens, events, out)
# a held input: its sim.py press from power-on, and the way that must still go on (another
# chip's; stick1 and stick2: one direction held, the other stick's right)
HELD = {
    **{k: (('--kb', f'{c}:0:999'), 'con') for k, c in
       (('key', '21'), ('shift', 'SHIFT'), ('control', 'CONTROL'), ('break', 'BREAK'))},
    **{k.lower(): (('--con', f'{k}:0:999'), 'key') for k in CON.values()},
    'fire1': (('--joy', 'FIRE:0:999'), 'key'), 'fire2': (('--joy', 'FIRE2:0:999'), 'key'),
    **{f's{p}{d.lower()}': (('--joy', f'{"S2" * (p == 2)}{d}:0:999'), 'key')
       for p in (1, 2) for d in DIR.values()},
    # (stick1, stick2: right held, the other stick's right goes on: read held, the held one's
    # right would be in every look, so the other's never a new press: the per-port gate's
    # check, the review's M6)
    'stick1': (('--joy', 'RIGHT:0:999'), 's2'), 'stick2': (('--joy', 'S2RIGHT:0:999'), 's1'),
}
# a worn stick 1 (Mike: "joy 1 could be worn out"; the fault scout's IN11): a direction held
# from power-on whose contact opens at random, the choice new every 4 ms: stick 2's right.
# (4 ms: the period whose contact is open at the first look of the sample in all three
# formats, measured on a7acced with 1, 2, 4, 16, 32 and 64 ms: the dead test's, the 32k+ tape's
# and the boot disk's INSTAT all $0F there, so a rule that goes by the first look misses it;
# ruling T2b-1's, down at any look, holds it: 3w-worn-stick1-held)
WORN = {'stick1': (('--joy', 'DOWN:0:999', '--joybounce', '1:4'), 's2')}
HELDWALKS = {'deadtest': 'dpass', 'carttest': '32k', 'disktest': 'disk'}    # each format's
OUTS = {'deadtest': ('diag-cart-8mbit.car', NOPICK, 420),       # 3w-out-*: image, options, by
        'carttest': ('diag-16k-02-system.cas', [], 300), 'disktest': ('diag-disk-fast.atr', [], 360)}
FINAL = '##results#'                            # the results page's title bar
MENU = '##menu#'                                # the menu's
NORAM = 150                                     # 3w-out-*-noram: the loop watched that long, s
# a chip out: its tests' lines on the suite's menu, not run (system/common.asm's putnr, its
# state at column 20; ntpart's parts: tests 2 and 5 POKEY's, 3 GTIA's port, 4 the PIA)
NTMENU = {'pokey': (r'2 KEYBOARD +NOT TESTED \(POKEY\)', r'5 PADDLES +NOT TESTED \(POKEY\)'),
          'gtia': (r'3 CONSOLE KEYS +NOT TESTED \(GTIA\)',), 'pia': (r'4 JOYSTICKS +NOT TESTED \(PIA\)',)}
# ... with no picture (ANTIC out: no menu), MRUN's bits (BSS $F0, a test's bit set by tend,
# never by NOT TESTED's tendnr): the same tests, and test 7 (NO PICTURE)
NTRUN = {'pokey': 0x12, 'gtia': 0x04, 'pia': 0x08, 'antic': 0x40}


def merged(args):
    """The options with each repeated --kb, --con and --joy made one (sim.py takes one)."""
    out, at = [], {}
    it = iter(args)
    for a in it:
        if a in ('--kb', '--con', '--joy'):
            v = next(it)
            if a in at:
                out[at[a]] += ',' + v
            else:
                at[a] = len(out) + 1
                out += [a, v]
        else:
            out.append(a)
    return out


def act(pid, fn, way):
    """One way of a function (or a key's KBCODE, two hex digits) as an --on action."""
    if fn not in MAP:
        return f'KB:{fn}'
    k, c, d = WAYX.get((pid, fn), MAP[fn])
    return f'KB:{k:02X}' if way == 'key' else f'CON:{CON[c]}' if way == 'con' else \
        f'JOY:{"S2" * (way == "s2")}{DIR[d]}'


def ways(pid, fn, out=()):
    """The ways of a function at a prompt: not the spec's exceptions, not a chip that is out."""
    exc = _P[pid][1].get(fn, ())
    return [w for w in WAYS if WAYX.get((pid, fn), MAP[fn])[COL[w]] is not None and CHIP[w] not in out
            and ('stick' if w[0] == 's' else w) not in exc]


def heldway(k):
    """The way a held input (HELD's, WORN's key) takes with it: its group's, a stick's its own
    port's; fire none (ruling FR-2: it is no group's)."""
    return ('key' if k in ('key', 'shift', 'control', 'break') else 'con' if k in ('start', 'select', 'option')
            else None if k.startswith('fire') else 's2' if k.startswith(('s2', 'stick2')) else 's1')


def cond(steps, i, quiet):
    """Step i's --on condition: its text ('!text': gone; a number: that long into the step
    before's). A press (quiet) waits 1.2 s more and for a quiet second: a result's code
    starts up to a second after its text, and today a tap before or in it is lost (hold reads
    the controls only in the pause after: ruling T2-4's finding, kept by the -early checks)."""
    m = steps[i][1]
    if not isinstance(m, str):
        return f'~{steps[i - 1][1]}@{m}'
    if quiet and steps[i][0] in TURNS:          # (a turn's line: 1.5 s, then its words: the press
        return f'~{m}@0.3'                      # in its first second, no quiet second to wait for)
    if quiet and steps[i][0] in LOUD:           # (its sound repeats: no quiet second comes)
        return f'~{m}@1.2'
    if steps[i][0] in ('S1', 'S10'):            # (a shortcut while a test runs: no wait, the 8K
        return '~' + m                          # machine's RAM test is over a second after its text)
    return f'{m}@1.2' if quiet and m[0] != '!' else '~' + m


def walked(steps, n, out, m=0):
    """The --on's that bring a walk from its step m to its step n: each step's own press (the
    first way the prompt and the chips there leave), or none where it passes by itself."""
    return [x for i in range(m, n) for pid, _, fn, *_ in [steps[i]]
            for x in ('--on', cond(steps, i, bool(fn)),
                      act(pid, fn, ways(pid, fn, out)[0] if fn in MAP else 'key') if fn else '-')]


def variants(key):
    """A walk's other runs, {name: (its options, the chips out)}: each input chip it runs
    without (NEVER: a tape or a disk loads only without GTIA; the cartridge's suite loses a
    chip at T_HO, the dead test's fault show and the standalone from power-on), on the
    400/800's random bus and the XL/XE's $FF one (a walk on an XL/XE: that and the 130XE's
    random one); and for each format's HELDWALKS walk every held input. The first walk of an
    image only (the others share its code); the dead test's POKEY out is D9, its own walk."""
    suite, image, args, steps = WALKS[key]
    v = {}
    first = next(k for k, w in WALKS.items() if w[1] == image and w[0] == suite)
    cart = image == 'diag-cart-8mbit.car'
    if key == first or key == 'dfault':
        for chip in (('gtia', 'pia') if key == 'dfault' else ('pokey', 'gtia', 'pia') if cart
                     or key == 'dalone' else LOADS if suite != 'deadtest' else ()):
            if chip in DARK and suite != 'deadtest':    # (the suite then shows no text to walk
                continue                                # by: 3w-out-*, 3w-nopicture judge it)
            how = [f'--no{chip}at', str(T_HO)] if suite != 'deadtest' and cart else [f'--no{chip}']
            for tag, bus in (('-xl', []), ('-xe', ['--xe'])) if '--xl' in args else \
                    (('', BUS800),) if '--ram' in args else (('', BUS800), ('-xl', XL3)):
                v[f'{chip}out{tag}'] = ([x for x in args if x != '--xl' or '--xe' not in bus] + how + bus, (chip,))
    if HELDWALKS[suite] == key:
        v.update({f'held-{k}': (args + list(h[0]), ()) for k, h in HELD.items()})
        v.update({f'worn-{k}': (args + list(h[0]), ()) for k, h in WORN.items()})
    return v


# ---- the checks' one look (carttest.one's 'fn': f(screens, events, output)) ----

def _loud(t0, t1, events):
    """A sound from t0 to t1 s: a voice's AUDC written with a volume, or the speaker's bit
    (CONSOL bit 3) written 1 (the dead test writes CONSOL's other bits every frame: P_GTIA)."""
    return any(t0 * LPS <= ln < t1 * LPS and (r in (0xD201, 0xD203, 0xD205, 0xD207) and v & 15
                                             or r == 0xD01F and v & 8) for ln, r, v in events)


def _alias(t0, t1, events):
    """A noalias press's tones from t0 to t1 s: voice 1 starting the charge's first note
    (AUDF1 81, 390 Hz: a pass) or the doom's (121, 262 Hz: a fault), as the tones again
    start a result's sound from its top; or another voice. Not a result's sound running on
    by itself (a RAM summary's pass beeps, a round every 6 s while VIDEOOK isn't set yet; a
    fault's code, its items 1.4 s apart, gs: a press's quiet second can fall in either), nor
    the speaker (delay drives it with every tone)."""
    f, hit = 0, False
    for ln, r, v in events:
        if r == 0xD200:
            f = v
        elif t0 * LPS <= ln < t1 * LPS and r in (0xD201, 0xD203, 0xD205, 0xD207) and v & 15:
            hit = hit or r != 0xD201 or f in (81, 121)
    return hit


def _dark(t0, t1, events):
    return any(t0 * LPS <= ln < t1 * LPS and r == 0xD400 and not v for ln, r, v in events)


def _line(sc):
    """The menu's highlighted line (its inverse number) on a screen."""
    m = re.search(r'^ ?\d+\|#(\d)#', sc, re.M)
    return int(m[1]) if m else None


def judge(n, labels, marker, eff, nxt, dead, nothing, early, screens, events, out):
    """A check's misses. sim.py's 'on K: T s' lines say when each --on was made, and its
    screens at T and T + 1: every --on made (else the walk stopped: at which step), then the
    press n's effect (nothing: each press from n on a noalias one, nothing happens), looked
    for 1 s after the press; early (ruling T2-7): 1 s after the --on after it, made when the
    prompt's code is over (a tap kept and acted on after the code is taken)."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    stop = [] if len(on) >= len(labels) else [
        f'the walk stopped: {labels[len(on)]} never came (the presses made: '
        f'{", ".join(f"{a} {t:g} s" for a, t in zip(labels, on)) or "none"})']
    if stop and not (nothing and len(on) > n):  # (a noalias check: the presses made are judged)
        return stop
    scr = lambda t: min(screens.items(), key=lambda kv: abs(kv[0] - t), default=(0, ''))[1]
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    handed = lambda t0, t1: bool(m) and t0 <= float(m[1]) <= t1
    cart = re.search(r'^cartridge: (.*)$', out, re.M)       # the dead test's next round: its first
    rounds = [float(t) for t, b in re.findall(r'([\d.]+) s bank (\d+)', cart[1] if cart else '')   # bank
              if dead and int(b) == _deadbk()]
    began = lambda t0, t1: any(t0 <= t <= t1 for t in rounds)
    up = lambda sc: (marker[1:] not in sc) if marker[0] == '!' else marker in sc
    sr = _stopreq(out)          # (S16's: STOPREQ at the end)
    miss = stop + [f'a stop taken (STOPREQ {sr} at the end)'] * bool(nothing and sr not in (None, '00'))
    for T in on[n:] if nothing else on[n:n + 1]:
        if nothing and nothing[4:5] == (True,) and m and float(m[1]) < T:
            break       # (GTIA out at D4, D5: F6, the dead test goes on by itself after its third
            #             play, 60.7 s, measured; a press after it is the suite's, not the prompt's:
            #             the presses before it judged, the hand-over 1.5 s after each: Task 9b)
        W = on[n + 1] if early else T           # (the window's end, less its last second)
        a, b, say = scr(T), scr(W + 1), f'the press at {T:g} s: '
        new = lambda text: text in b and text not in a
        if nothing:
            dark = nothing[0] or nothing[1] and 'DMA off' in b     # (DARKS: its own screen-off)
            bad = [w for w, x in (('the prompt gone', not up(b) and not dark),
                                  ('the next one up', nxt and new(nxt) and not nothing[0]),
                                  ('a sound', _alias(T, T + 0.5, events) and not nothing[0] and not nothing[2]),
                                  ('the screen off', _dark(T, T + 1, events) and not nothing[0] and not nothing[1]),
                                  ('a piece loading', new('LOADING')),
                                  ('the next round', len(nothing) > 3 and nothing[3] and began(T, T + 1)),
                                  ('a hand-over', handed(on[n], T + 1.5))) if x]
            miss += [say + ', '.join(bad)] * bool(bad)
            continue
        kind, arg = (eff, None) if isinstance(eff, str) else eff
        # next: the next step's text new on the screen, or a piece loading under the old one,
        # or this prompt's text gone and another title bar up (the next step's own text can
        # be seconds away: test 1's first line after the summary). Never with the screen off,
        # and never this prompt's text merely gone under its own title: a go-on way that
        # flashed or ran the test again took the text away too, and passed (the final review's
        # I5; a flash: DMA off; the test again: the same title). (Where a go-on's own way is
        # through a dark screen, the long test's summary's, check asks the next step itself.)
        bar = lambda sc: next((ln for ln in sc.splitlines() if ln.startswith(' 0|')), '')
        went = 'DMA off' not in b and (bool(nxt) and new(nxt) or 'LOADING' in b
                                       or not up(b) and bar(a) != bar(b))
        la, lb = _line(a), _line(b)
        ok = {'next': went, 'result': True, 'again': True, 'then': True,   # (those three: the walk's
              'gone': not up(b) and 'DMA off' not in b,                    # later steps; gone: no flash)
              'round': not up(b) and not handed(0, T + 1),
              'restart': began(T, T + 1) and not handed(0, T + 1),
              'offnow': _dark(T, T + 0.45, events) and not handed(0, T + 1) and not began(T, T + 1),
              'sound': _loud(T, T + 1, events) and (not handed(0, T + 1) if dead else up(b)),
              'top': _alias(T, T + 1, events) and up(b),
              'stop': sr == '01',
              'off': _dark(T, T + (arg if isinstance(arg, (int, float)) else 1), events)
              and not (dead and handed(0, T + 1)),   # (the cartridge's
              #   suite: its dead test's hand-over is before every prompt of it; with it counted every
              #   flash check on the cartridge's image failed: found by Task 6, none had been run)
              'handed': handed(T, W + (arg if isinstance(arg, (int, float)) else 1)),
              'down': None not in (la, lb) and (lb == la + 1 or lb < la - 1),
              'up': None not in (la, lb) and (lb == la - 1 or lb > la + 1),
              'to': bool(arg) and new(str(arg)),
              'not': (not up(b) or 'LOADING' in b or new('DONE.')) and str(arg) not in b}[kind]   # (a
              #   disk's next piece loads under the old screen; a tape's end comes under its last
              #   test's: the 8K input tape's test 3, skipped)
        miss += [] if ok else [say + f'not {kind}' + (f' {arg!r}' if arg else '')
                               + (f' (the next step: {nxt!r})' if kind in ('next', 'result') else '')]
        if kind == 'result' and not re.search(arg, scr(on[-1])):
            miss.append(f'the result at {on[-1]:g} s: no {arg!r}')
    return miss


def _results(t1, screens, events, out):
    return [] if any(FINAL in sc for t, sc in screens.items() if t <= t1) else \
        [f'by {t1} s: never the results page ({FINAL})']


def _nopic(t1, nt, screens, events, out):
    """No picture (a DARK chip out: DISPOK 0, ruling T2c-1; the plan's 3w-nopicture-S4, -S6,
    -S7): the tests in order (no menu to pick from), the results reached at the end (TEST,
    BSS $E0, 8: final's; a press there goes to the menu, whose highlighted line is the
    results again, so TEST stays 8 and MMODE says nothing: Task 2c's measurement), every
    test whose part is there run (its results went on, its questions answered: MRUN, BSS
    $F0, tests 1-6 less nt) and none whose part is out (nt: NTRUN's, and 7, which needs the
    picture). The results reached: TEST 8, or the menu since (MMODE 0: with no picture the
    menu comes only after the results, final's go-on; with no input left at all its NOIN
    runs the tests again). From --peek E0-F0."""
    m = re.search(r'^BSS \$[0-9A-F]{4} \+E0:((?: [0-9A-F]{2}){17})', out, re.M)
    if not m:
        return ['no peek of BSS $E0-$F0 in the output (--bss, --peek E0-F0)']
    t = [int(x, 16) for x in m[1].split()]
    need = 0x3F & ~nt
    return ([f'by {t1} s: never the results page (TEST {t[0]}, not 8; MMODE {t[15]}, not 0)']
            * (t[0] != 8 and t[15] != 0)
            + [f'a test whose part is out ran (MRUN ${t[16]:02X}, those ${nt:02X})'] * bool(t[16] & nt)
            + [f'a test whose part is there never ran (MRUN ${t[16]:02X}, those ${need:02X})'] * (t[16] & need != need))


def others(pid):
    """A noalias check's presses, as --on actions: first, together, a plain key (A), SHIFT,
    CONTROL, BREAK, fire 1 and 2, the console keys and the directions of both sticks no
    function of the prompt has; then, one by one, the letter of each function it has not;
    never the inputs its test reads as its subject (UNDER)."""
    fns, exc = _P[pid]
    under = UNDER.get(pid, ())
    used = lambda col, kind: {WAYX.get((pid, f), MAP[f])[col] for f in fns if kind not in exc.get(f, ())}
    a, keys = [], []
    if 'key' not in under:
        a += ['KB:3F', 'KB:SHIFT', 'KB:CONTROL', 'KB:BREAK']
        keys = sorted({r[0] for r in (*MAP.values(), *WAYX.values()) if r[0]} - used(0, 'key'))
    if 'fire' not in under:
        a += ['JOY:FIRE', 'JOY:FIRE2']
    if 'con' not in under:
        a += [f'CON:{k}' for b, k in CON.items() if b not in used(1, 'con')]
    if 'stick' not in under:
        a += [f'JOY:{s}{d}' for b, d in DIR.items() if b not in used(2, 'stick') for s in ('', 'S2')]
    # (each a 0.2 s tap: a key's or a console key's alias to the tones replays after its
    # release, waitrel's, and so inside the judge's 0.5 s: the review's I1; a turn's: 0.5 s,
    # the plain show looks every 0.38 s)
    tap = 0.5 if pid in TURNS else 0.2
    return [','.join(f'{x}:{tap}' for x in a)] * bool(a) + [f'KB:{k:02X}:{tap}' for k in keys]


def bound(args, steps):
    """A check's longest run, s: its steps' waits (40 s where none is given), and the dead
    test before the cartridge's suite."""
    return 30 + 20 * ('--kb' in args) + sum(s[3] if len(s) > 3 else 40 for s in steps)


def checks(suite):
    """The suite's generated checks, {name: (image in build/, options, asserts)}, sorted."""
    C, seen = {}, set()
    F = FN[suite]
    first = {pid: next((k for k, w in WALKS.items() if any(s[0] == pid for s in w[3])), None) for pid in _P}
    for walk, (st, image, args, steps) in WALKS.items():
        if st != suite:
            continue
        digit = next((i for i, s in enumerate(steps) if s[2] not in MAP and s[2]), len(steps))
        press1 = next((i for i, s in enumerate(steps) if s[2]), len(steps) - 1)
        label, frm = PIECE.get(walk, ('', 0))
        labels = [f'step {k} ({s[0]} {s[1]!r})' for k, s in enumerate(steps)]
        for var, (vargs, out) in {'': (args, ()), **variants(walk)}.items():
            for i, (pid, marker, *_) in enumerate(steps):
                piece = label if i >= (digit + 1 if frm is None else frm) and (pid, suite) != ('S6', 'disktest') else ''
                held = var.startswith(('held-', 'worn-'))
                if pid in ('D4', 'D5') and 'pia' in out:
                    continue        # (the bad-PIA round with the PIA its only bad part, this walk's,
                    #                 speaks no phrase in its round, NOPIABK: no words to press in)
                if (image, pid, var, piece) in seen or var and (
                        i > press1 and not held or held and 'on' not in _P[pid][0]):
                    continue        # (a prompt once in an image's copy of the code, and variant; a
                seen.add((image, pid, var, piece))  # variant: the image's first pressed prompt and
                #                                     those before it; a held one: its first go-on)
                marker = marker if isinstance(marker, str) else '!' + steps[i - 1][1].lstrip('!')
                nxt = next((s[1] for s in steps[i + 1:i + 2] if isinstance(s[1], str) and s[1][0] != '!'), None)
                tag = pid if walk == first[pid] else f'{pid}.{walk}'
                pre = vargs + ARGX.get(pid, []) + walked(steps, i, out) + (
                    mempeek(walk, '--xl' in vargs or '--xe' in vargs) if pid == 'S16' else [])

                def check(action, eff, nothing=False, early=False):
                    if eff == 'next' and not nothing and pid == 'S5' and i and steps[i - 1][0] == 'S16' and nxt:
                        eff = ('then', nxt)     # (the long test's summary goes on through the
                        #   cartridge's or the disk's boot, its screen off a second on: the menu
                        #   itself is asked, not the second after the press: judge's next)
                    # the walk to the prompt, the press (a noalias check's: each after a look), and
                    # for a result the walk on, by its own presses, to the result's step
                    end = next((k for k in range(i + 1, len(steps)) if re.match(r'TEST \d |DONE\.', str(steps[k][1]))),
                               i) if not nothing and eff[0] == 'result' else i
                    on = ['--on', '~' + marker if early else f'~{marker}@3.5' if eff == 'top'    # (top: in the
                          else cond(steps, i, True), action[0]]     # code's beeps, 4 s before its next round)
                    again = eff == 'again' or eff[0] == 'again'
                    over = early and not (again and (i == 0 and '--ram' in vargs or walk.lstrip('d') == '8k01x'))
                    # (an 8K machine's RAM test again is over within 3 s of the tap's code, silent:
                    #   the quiet second to wait for is then inside it, and its text is back before
                    #   the look after; so the 8K RAM tape's stage 2 on 16K and up, 8k01x: its tests
                    #   again about 2 s on the 48K 400/800, measured after Task 9b's fix of them)
                    if over:                    # the prompt's code over: 1.5 s on, a quiet second
                        on += ['--on', '~ @1' if pid in LOUD or eff == 'again' and steps[0][0] in LOUD
                               or steps[i + 1:i + 2] and steps[i + 1][0] in LOUD   # (S12's go on: test
                               #   3's speaker question, its beep every 1.2 s: no quiet second: Task 9b)
                               else ' @1.5', '-']   # (' ': any screen; a re-test into a question
                        #                             that sounds as it waits: none, 16k03, d8k05)
                    for more in action[1:]:
                        on += ['--on', cond(steps, i, True), more]
                    if end > i:
                        on += walked(steps, end, out, i + 1) + ['--on', cond(steps, end, False), '-']
                    if not nothing and eff[0] == 'then':
                        on += ['--on', '~' + eff[1], '-']
                    if again:
                        on += ['--on', f'~!{marker}@1.5', '-', '--on', '~' + ('#diag-' if eff == 'again' else eff[1]), '-']
                    said = (labels[:i + 1] + [labels[i]] * (len(action) - 1) + ["the prompt's code over"] * over
                            + labels[i + 1:end + 1]
                            + [f'{eff[1]!r}'] * (not nothing and eff[0] == 'then')
                            + ["the prompt's text gone for 1.5 s", 'a suite screen up again'] * again)
                    wait = eff[1] if not nothing and eff[0] in ('handed', 'off') and len(eff) == 2 else 1
                    return (image, merged(pre + on + ['--onend', str(wait + 0.3)]),
                            [(F, bound(vargs, steps[:end + 2]) + 10 * len(action),     # (the next step's time too)
                              functools.partial(judge, i, said, marker, eff, nxt, suite == 'deadtest', nothing, early))])
                if held:
                    if f'3w-{var}' in C:        # (the walk's first go-on's prompt only)
                        continue
                    h = (WORN if var[0] == 'w' else HELD)[var[5:]][1]
                    C[f'3w-{var}'] = check([act(pid, 'on', h)], _P[pid][0]['on'])
                    # ... and its every other function (ruling FR-1, the final review's I1: a
                    # stuck SELECT took the code again from all three ways, its line down at
                    # every look, and the go-on alone was asked): each by a way the held input
                    # leaves, the tones by one, the flash by another (one a function: the
                    # simulation's budget)
                    gone = heldway(var[5:])
                    for fn, eff in _P[pid][0].items():
                        left = [w for w in ways(pid, fn) if w != gone]
                        if fn != 'on' and left:
                            w = left[-1] if fn == 'flash' else left[left[0] == h and len(left) > 1]
                            C[f'3w-{var}-{fn}'] = check([act(pid, fn, w)], eff)
                    continue
                sfx = f'-{var}' * bool(var)
                for fn, eff in _P[pid][0].items():
                    if (pid, fn) == ('D1', 'tones') and 'pia' in out:
                        continue    # (... and plays no code there, its results held silent: the code
                        #             again has no sound to show)
                    if (pid, fn) == ('D10', 'tones') and 'pokey' in out:
                        continue    # (the standalone's code is POKEY's, its notes and their times:
                        #             with POKEY out there is no top to hear; its screen off's ways
                        #             and its noalias are checked there)
                    for w in ways(pid, fn, out):
                        C[f'3w-{tag}-{fn}-{w}{sfx}'] = check(
                            [act(pid, fn, w)], ('off', 13) if (pid, fn) == ('S2', 'flash') and out else eff)
                        # (the RAM summary with POKEY or the PIA out: RAM PASSED, the part BAD, a
                        #   fault: the press's quiet second falls in its code's 1.4 s gap, the tap kept
                        #   and taken at the code's end, ruling T3-1: off 9.8 s on (the PIA), 11.9 s
                        #   (POKEY), measured: Task 9b)
                fn, eff = next(iter(_P[pid][0].items()))     # ruling T2-5: the first function's tap
                if not var and eff not in ('sound', 'top', 'off') and marker[0] != '!':   # as the text shows (a
                    for w in ways(pid, fn, out)[:1 if piece and pid in ('S4', 'S6') else 3]:
                        # (a sound's cause can't be told in a code; words have no text; stick 1 for
                        # the stick; ruling T2-6: a bank's or piece's own copy of S4 and S6 by key)
                        C[f'3w-{tag}-{fn}-{w}-early'] = check([act(pid, fn, w)], eff, early=True)
                if others(pid) and pid not in ('S1', 'S10'):    # (a shortcut while a test runs: its
                    #   end by itself and a skip look the same; MOVES: only a hand-over is told)
                    C[f'3w-{tag}-noalias{sfx}'] = check(others(pid), 'next',
                                                        (pid in MOVES, pid in DARKS, pid in LOUD, pid in TURNS,
                                                         pid in ('D4', 'D5') and 'gtia' in out))
                if pid == 'S8' and not var:
                    # S8 is in DARKS (its own screen-off, 3.0 s after it shows, hides a wrong
                    # flash alias from the noalias check: Task 9b's limit): so the inputs with no
                    # function there, together, 0.3 s after the text, and the second after judged
                    # with the screen-off counted (it ends 1.7 s before the question's own)
                    C[f'3w-{tag}-noflash'] = (
                        image, merged(pre + ['--on', f'~{marker}@0.3', others(pid)[0], '--onend', '1.3']),
                        [(F, bound(vargs, steps[:i + 2]),
                          functools.partial(judge, i, labels[:i + 1], marker, 'next', nxt, False, (False, False, False),
                                            False))])
    if suite == 'deadtest':
        # the standalone's screen off while held (Task 6's fix round 1): F, OPTION or up held
        # 20 s from 3 s, across two of the code's own restarts (every 7.3 s: 8.7 s, 16.0 s): off
        # by 4 s, never on again to 22 s (DMACTL $22 not written), on again at the release (23 s)
        _, image, args, _ = WALKS['dalone']
        for w, a in (('key', ['--kb', '38:3:20']), ('con', ['--con', 'OPTION:3:20']),
                     ('s1', ['--joy', 'UP:3:20']), ('s2', ['--joy', 'S2UP:3:20'])):
            C[f'3w-D10-flash-{w}-held'] = (image, merged(args + a),
                                           [('ev', 3, 4, 0xD400, 0, 'min', 1), ('ev', 4, 22, 0xD400, 0x22, 'max', 0),
                                            ('ev', 22.9, 25, 0xD400, 0x22, 'min', 1)])
    C.update(outs(suite))
    C.update(status(suite))
    C.update(parts(suite))
    C.update(both(suite))
    C.update(dead(suite))
    C.update(nopics(suite))
    C.update(midcode(suite))
    C.update(latch(suite))
    return dict(sorted(C.items()))


# ---- the input status (Task 2b): the dead test's hand-off, a tape's and a disk's start test ----
# INSTAT (src/common/hw.asm's INSTATO: the BSS page's $CE): bits 0-3 the keyboard, the console
# keys (not fire: ruling FR-2), stick 1, stick 2 trusted; bits 4-7 the same four held. INOK (vars.asm: $D7):
# bit 0 the keyboard, 1 the console keys, 2 either stick. A check peeks both at its end.
BUILD = Path(__file__).resolve().parent.parent / 'build'
PEEK = ['--peek', 'CE-D7']
# group: its press held from power-on to 8 s (past the dead test's first sample: its pass is up
# by 6 s; let go long before the pass hold's end, 14.96 s, and the suite's start), the chip a
# go-on way must not be read on (its own), its way, the other way that still plays the tones,
# INSTAT and INOK after the suite's boot (trusted less this group, its held bit), and the
# suite's RAM test's row 21 (ruling T2b-2: every group INSTAT dropped is named there, let go
# or not; the console keys', with none of them down now, as CONSOLE: the dead test's row 13
# said which, START, SELECT or OPTION, ruling FR-1, and hands over the group's bit alone)
HANDOFF = {'key': (('--kb', '21:0:8'), ('pokey',), 'key', 'con', 0x1E, 0x06, r'^21\|HELD: KEY *$'),
           'con': (('--con', 'START:0:8'), ('gtia',), 'con', 'key', 0x2D, 0x05, r'^21\|HELD: CONSOLE *$'),
           'stick1': (('--joy', 'DOWN:0:8'), (), 's1', 's2', 0x4B, 0x07, r'^21\|HELD: STK1 *$'),
           'stick2': (('--joy', 'S2DOWN:0:8'), (), 's2', 's1', 0x87, 0x07, r'^21\|HELD: STK2 *$')}
# the images with the start test (the walks' names): where the BSS label is (build/NAME.lab;
# None: $0800, the boot disk's results page), the seconds its start test is over by.
# PARTED: the 8K tapes in parts (the three-ways plan's Task 8) and their disk-set copies: the
# start part's start test and the program's (a further part's start runs it again) fill the one
# BSS page (the program's label), the program's by PARTLOAD s from tape, 40 s from disk
PARTED = {'8k01': '01-ram', '8k02': '02-rom', '8k03': '03-input', '8k04': '04-ports', '8k06': '06-video',
          '8kmem': 'memtest'}
STARTS = {**{k: (f'diag-8k-{n}', PARTLOAD) for k, n in PARTED.items()},
          **{f'd{k}': (f'diag-8k-{n}', 40) for k, n in PARTED.items() if k != '8kmem'},
          'd8kmem8': ('diag-8k-memtest', 40),
          '8k05': ('diag-8k-05-sound', 10), '16k01': ('diag-16k-01-ram', 10),
          '16k02': ('diag-16k-02-system', 10), '16k03': ('diag-16k-03-hello', 10),
          '32k': ('diag-32k-xl-xe', 12), 'ctl': ('diag-controls', 10), '16kmem': ('diag-16k-memtest', 10),
          'disk': (None, 30), 'diskram8': (None, 30),       # (an 8K machine: RAM8's own since the
          #   three-ways plan's Task 7, its summary still up at 30 s; the menu piece's, 140 s, before)
          'd8k05': ('dset-sound16', 40), 'd16kmem': ('diag-16k-memtest', 40)}


def bssof(stem):
    """An image's BSS page, hex: its BSS label in build/STEM.lab (no build yet: 0, the check
    peeks a wrong page and fails); None: $0800."""
    path = BUILD / f'{stem}.lab'
    if stem is None or not path.exists():
        return '0x0800' if stem is None else '0'
    return hex(next((int(p[1], 16) for p in (ln.split() for ln in path.read_text(encoding='latin-1').splitlines())
                     if len(p) == 3 and p[2] == 'BSS'), 0))


def membss():
    """diag-16k-memtest's copy B's BSS page on a 400/800, hex (carttest.membss's: copy A's BSS
    label plus BOFF pages, from the build's labels; no build yet: 0)."""
    path = BUILD / 'diag-16k-memtest.lab'
    if not path.exists():
        return '0'
    text = path.read_text(encoding='latin-1')
    return hex(int(bssof('diag-16k-memtest'), 16) + 256 * int(re.search(r' -d:BOFF=\$([0-9A-Fa-f]+)', text)[1], 16))


def _status(instat, inok, need, taps, row, screens, events, out):
    """A status check's misses: INSTAT and INOK (None: not asked, the dead test's page) at the
    run's end; every one of its need --on's made (a walk: it came to its end); taps (a
    hand-off's): the --on before last (the dropped group's way) brings no sound within 1 s, the
    last (another way) does; row: that text on a screen of the run (the suite's HELD: row)."""
    m = re.search(r'^BSS \$[0-9A-F]{4} \+CE:((?: [0-9A-F]{2}){10})', out, re.M)
    if not m:
        return ['no peek of BSS $CE-$D7 in the output (--bss, --peek CE-D7)']
    got = [int(x, 16) for x in m[1].split()]
    miss = [f'{n} ${g:02X} at the end, not ${w:02X}' for n, g, w in (('INSTAT', got[0], instat), ('INOK', got[9], inok))
            if w is not None and g != w]
    if row and not any(re.search(row, sc, re.M) for sc in screens.values()):
        miss.append(f'never on a screen: {row!r}')
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if len(on) < need:
        return miss + [f'the walk stopped after {len(on)} of its {need} steps']
    if taps:
        a, b = on[need - 2:need]
        miss += [f'the dropped way at {a:g} s: a sound'] * _loud(a, a + 1, events)
        miss += [f'the other way at {b:g} s: no sound'] * (not _loud(b, b + 1, events))
    return miss


def status(suite):
    """3w-handoff-<group> (the 8 Mbit cartridge, with the dead test's checks) and
    3w-start-<image>[-gtiaout[-xl]] (the tapes with the cartridge's, the disks with theirs)."""
    C, F = {}, FN[suite]
    if suite == 'deadtest':
        steps = [('D2', 'DEAD TEST -- PASS', 'on'), ('S1', '##ram#test#', None), ('S2', '##summary#', 'tones', 90)]
        for g, (held, out, way, other, instat, inok, row) in HANDOFF.items():
            taps = [x for w in (way, other) for x in ('--on', cond(steps, 2, True), act('S2', 'tones', w))]
            C[f'3w-handoff-{g}'] = (
                'diag-cart-8mbit.car',
                merged(NOPICK + list(held) + ['--bss', '0x0800'] + PEEK + walked(steps, 2, out) + taps + ['--onend', '1.3']),
                [(F, bound(['--kb'], steps) + 20, functools.partial(_status, instat, inok, 4, True, row))])
        # ruling T2b-3: the go-on press still down as the suite starts (held 1.0 s: the hand-over
        # is at the press, the suite's sample 0.86 s on) is waited out, up to 2 s, before the
        # sample: its group stays trusted, nothing is held
        lean = [('D2', 'DEAD TEST -- PASS', 'on'), ('S1', '##ram#test#', None), ('S2', '##summary#', None, 90)]
        for g, a in (('key', 'KB:21:1.0'), ('con', 'CON:START:1.0')):
            C[f'3w-handoff-lean-{g}'] = (
                'diag-cart-8mbit.car',
                merged(NOPICK + ['--bss', '0x0800'] + PEEK + ['--on', cond(lean, 0, True), a]
                       + walked(lean, 2, ())[3:] + ['--on', cond(lean, 2, False), '-', '--onend', '3']),
                [(F, bound(['--kb'], lean) + 20, functools.partial(_status, 0x0F, 0x07, 3, False, None))])
        # the dead test's own sample (ruling T2b-1: down at any of its looks is held): stick 1
        # worn, its status in bank 1's page while the pass holds
        C['3w-worn-stick1-held'] = ('diag-cart-8mbit.car', merged(NOPICK + list(WORN['stick1'][0]) + ['--bss', '0x0800'] + PEEK),
                                    [(F, 12, functools.partial(_status, 0x4B, None, 0, False, r'^13\|HELD: STK1 *$'))])
        return C
    if suite == 'carttest':
        # the cartridge's status kept where its page is cleared or lost: 0 on the menu (the RAM
        # test again: tape1's again clears BSS) keeps it; back from the long memory test (its
        # image lay over the page: tape2's backcart) the boot starts from the byte its loader
        # kept in low RAM (hw.asm's INSTKP: Task 6). A good machine: every group trusted both
        # times, the walk to its end
        for name, key, more in (('again', 'cart', [('S6', '##menu#', DIGIT['0']), ('S1', '##ram#test#', None),
                                                   ('S2', '##summary#', None, 90)]), ('memback', 'cart9', [])):
            _, image, args, steps = WALKS[key]
            steps = steps[:-1] + more if more else steps
            n = len(steps) - 1
            C[f'3w-handoff-{name}'] = (
                image, merged(args + ['--bss', '0x0800'] + PEEK + walked(steps, n, ())
                              + ['--on', cond(steps, n, False), '-', '--onend', '3']),
                [(F, bound(args, steps) + 20, functools.partial(_status, 0x0F, 0x07, n + 1, False, None))])
        # ... and with stick 1 held as the dead test samples it (let go at 8 s, long before the
        # suite): back on the menu after the long memory test it is still dropped, its held bit
        # kept (INSTAT $4B; $0F before Task 6: lost with the page); in the long test itself (the
        # walk stopped there, the status peeked in its own BSS page, copy A's) $0B, trusted less it: its
        # start test trusts only what the suite did
        _, image, args, steps = WALKS['cart9']
        held = list(HANDOFF['stick1'][0])
        n = len(steps) - 1
        C['3w-handoff-memback-stick1'] = (
            image, merged(args + held + ['--bss', '0x0800'] + PEEK + walked(steps, n, ())
                          + ['--on', cond(steps, n, False), '-', '--onend', '3']),
            [(F, bound(args, steps) + 20, functools.partial(_status, 0x4B, 0x07, n + 1, False, None))])
        i = next(k for k, st in enumerate(steps) if st[0] == 'S16')
        C['3w-handoff-memin-stick1'] = (
            image, merged(args + held + ['--bss', bssof('diag-memtest-cart')] + PEEK + walked(steps, i, ())
                          + ['--on', cond(steps, i, False), '-', '--onend', '3']),
            [(F, bound(args, steps[:i + 1]) + 20, functools.partial(_status, 0x0B, 0x07, i + 1, False, None))])
        # the long memory test's R (tape2's mtagain clears its results, BSS $40 up) keeps the
        # status: stick 1 held at the start is still dropped after the test again (the walk to
        # its end: a key ends it after its pass, R at its summary, the test up again)
        _, image, args, steps = WALKS['16kmem']
        steps = steps[:1] + [('S3', '##summary#', 'retest', 90), ('S16', 'END AFTER PASS', None)]
        C['3w-start-16kmem-retest'] = (
            image, merged(args + ['--joy', 'DOWN:0:999', '--bss', membss()] + PEEK + walked(steps, 2, ())
                          + ['--on', cond(steps, 2, False), '-', '--onend', '3']),
            [(F, bound(args, steps) + 20, functools.partial(_status, 0x4B, 0x07, 3, False, None))])
    for key, (stem, secs) in STARTS.items():
        st, image, args, _ = WALKS[key]
        if st != suite:
            continue
        peek = args + ['--bss', bssof(stem)] + PEEK
        C[f'3w-start-{key}'] = (image, peek + ['--joy', 'DOWN:0:999'],
                                [(F, secs, functools.partial(_status, 0x4B, 0x07, 0, False, None))])
        if key == '32k':                # every group held, the row's longest: the two longer
            # console keys (all three down is GTIA's port not answering: P_GTIA's rule, none of
            # them read), fire, a key and both sticks: row 21 names them all in 38 of its 40 columns
            C['3w-start-32k-allheld'] = (
                image, peek + ['--kb', '3F:0:999', '--con', 'SELECT:0:999,OPTION:0:999',
                               '--joy', 'FIRE:0:999,DOWN:0:999,S2DOWN:0:999'],
                [(F, secs + 4, functools.partial(_status, 0xF0, 0xF0, 0, False,
                                                 r'^21\|HELD: SELECT OPTION FIRE KEY STK1 STK2$'))])
        if key == HELDWALKS[suite]:     # stick 1 worn: seen down at a look of the sample, held
            C['3w-worn-stick1-held'] = (image, peek + list(WORN['stick1'][0]),
                                        [(F, secs, functools.partial(_status, 0x4B, 0x07, 0, False, None))])
        tag, bus = ('-xl', []) if '--xl' in args else ('', BUS800)
        C[f'3w-start-{key}-gtiaout{tag}'] = (image, peek + bus + ['--nogtia'],
                                             [(F, secs, functools.partial(_status, 0x0D, 0x05, 0, False, None))])
        if key.lstrip('d').rstrip('8') in PARTED:    # a further part's start runs the start test: stick
            # 1 down only from after the start part's (its sample is over 1.3 s in: 20 s into
            # the tape's load, 3.5 s into the disk's) is held to the program's
            C[f'3w-start-{key}-part2'] = (image, peek + ['--joy', f'DOWN:{20 if suite == "carttest" else 3.5}:999'],
                                          [(F, secs, functools.partial(_status, 0x4B, 0x07, 0, False, None))])
    return C


def parts(suite):
    """The 8K tapes in parts (the three-ways plan's Task 8), their own checks:
    3w-S17.8k02err-keyheld, 3w-S17.d8k02err-keyheld: SPACE held from power-on (the start
    test drops the keyboard: the loader in low RAM's mask, DLOKK) and a part that won't read:
    START still tries again (read raw, the held SPACE would hold the loader's wait for a
    release for good).
    3w-start-8k01x-part3, -d8k01x-part3: the RAM tape's part 3 runs the start test too: stick
    1 down only from its LOADING on is held at its summary (INSTAT in stage 2's own BSS page:
    sim.py's, once stage 2 is entered)."""
    C, F = {}, FN[suite]
    for key in ('8k02err', 'd8k02err'):
        st, image, args, steps = WALKS[key]
        if st == suite:
            C[f'3w-S17.{key}-keyheld'] = (
                image, merged(args + ['--kb', '21:0:999', '--on', cond(steps, 0, True), act('S17', 'on', 'con'),
                                      '--onend', '1.3']),
                [(F, bound(args, steps), functools.partial(judge, 0, [f'step 0 (S17 {steps[0][1]!r})'], steps[0][1],
                                                           'gone', None, False, False, False))])
    for key in ('8k01x', 'd8k01x'):
        st, image, args, steps = WALKS[key]
        if st == suite:
            C[f'3w-start-{key}-part3'] = (
                image, merged(args + PEEK + walked(steps, 1, ()) + ['--on', '~LOADING', 'JOY:DOWN:999',
                                                                     '--on', '~' + steps[1][1], '-', '--onend', '3']),
                [(F, bound(args, steps) + 20, functools.partial(_status, 0x4B, 0x07, 3, False, None))])
    return C


def _suite(t1, chips, loop, screens, events, out):
    """The dead test's chip-out misses: the hand-over, then the suite. With a picture (ANTIC
    and GTIA there) its menu, and on it each test whose part is out NOT TESTED (PART)
    (NTMENU: the suite runs what it can, Task 18's rule); with none (DISPOK 0: no menu, its
    tests in order, system/common.asm's trun) _nopic: the results page reached, every
    present part's tests run, none of an out one's (the plan's Task 3: its readers take the
    three ways, so tests 3-6 go on by the inputs left; Task 2c's deferred minor). loop (bank
    1 not proved, R31): never a hand-over."""
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    if loop:
        return [f'a hand-over at {m[1]} s (bank 1 not proved: the loop, R31)'] if m else []
    if not m:
        return [f'by {t1} s: no hand-over (the dead test never reached the suite)']
    if set(chips) & set(DARK):          # (no picture: _nopic's peek)
        return _nopic(t1, sum(NTRUN[c] for c in chips) | NTRUN['antic'], screens, events, out)
    menus = [sc for at, sc in screens.items() if at > float(m[1]) and MENU in sc]
    return [f'never on the menu: {rx!r}' for c in chips for rx in NTMENU.get(c, ())
            if not any(re.search(rx, sc) for sc in menus)] if menus else [
        f'the hand-over at {m[1]} s, then by {t1} s never the menu ({MENU})']


def outs(suite):
    """3w-out-<chip>[-<chip>]: the chips out from power-on, on both buses; every 8 s the ways
    left are pressed in turn (SPACE, Y two seconds on, START, right), each 1 s. A tape or a
    disk (LOADS: GTIA, no picture since ruling T2c-1): _nopic, the plan's 3w-nopicture-S4,
    -S6, -S7 (every result went on, the tests in order with no menu to pick from, every
    question answered: the results page, every present part's test run). The cartridge (the
    dead test first; the three-ways plan's Task 2c: on to the suite with any chip out but
    bank 1's RAM): POKEY, GTIA, the PIA and ANTIC, each alone and every pair (the scout's
    six), reach the suite (_suite); and each alone with no RAM (3w-out-<chip>-noram): the
    loop, never the suite (R31)."""
    image, args, end = OUTS[suite]
    one = ('antic', 'pokey', 'gtia', 'pia') if suite == 'deadtest' else LOADS
    sets = [(c,) for c in one] + [(a, b) for i, a in enumerate(one) for b in one[i + 1:]]
    rot = (('key', '--kb', '21', 0), ('key', '--kb', '2B', 2), ('con', '--con', 'START', 4),
           ('s1', '--joy', 'RIGHT', 6))
    acts = lambda out, by: [x for w, opt, k, at in rot if CHIP[w] not in out
                            for x in (opt, ','.join(f'{k}:{t + at}:1' for t in range(4, by, 8)))]
    flags = lambda out: [f'--no{c}' for c in out]
    C = {}
    bss = '0x0800' if suite != 'carttest' else bssof(Path(image).stem)
    for out in sets:
        dark = bool(set(out) & set(DARK))
        for tag, bus in (('', BUS800), ('-xl', XL3)):
            C[f'3w-out-{"-".join(out)}{tag}'] = (
                image, merged(args + bus + flags(out) + acts(out, end) + ['--bss', bss, '--peek', 'E0-F0'] * dark),
                [(FN[suite], end, functools.partial(_suite, end, out, False) if suite == 'deadtest'
                  else functools.partial(_nopic, end, sum(NTRUN[c] for c in out) | NTRUN['antic']) if dark
                  else functools.partial(_results, end))])
        if suite == 'deadtest' and len(out) == 1:
            C[f'3w-out-{out[0]}-noram'] = (image, merged(args + BUS800 + flags(out) + ['--ram', '0'] + acts(out, NORAM)),
                                           [(FN[suite], NORAM, functools.partial(_suite, NORAM, out, True))])
    return C


def _both(screens, events, out):
    """3w-both's misses: the press made, the menu up 1 s on, and no sound in that second."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if len(on) < 4:
        return [f'the walk stopped after {len(on)} of its 4 presses']
    T = on[-1]
    b = min(screens.items(), key=lambda kv: abs(kv[0] - T - 1), default=(0, ''))[1]
    return [f'the press at {T:g} s: not the menu 1 s on'] * (MENU not in b) + \
        [f'the press at {T:g} s: a sound (the tones too)'] * _loud(T, T + 1, events)


def both(suite):
    """3w-both (the cartridge, carttest): SPACE and down together at test 1's result: the
    prompt takes the first function in its fixed order (report.asm's hold: go on), never the
    other too (the plan's Review Focus: no tones)."""
    if suite != 'carttest':
        return {}
    _, image, args, steps = WALKS['cart']
    i = next(k for k, s in enumerate(steps) if s[0] == 'S4')
    return {'3w-both': (image, merged(args + walked(steps, i, ()) + ['--on', cond(steps, i, True), 'KB:21,JOY:DOWN',
                                                                        '--onend', '1.3']),
                        [(FN[suite], bound(args, steps[:i + 2]), _both)])}


def _ho(out):
    """The dead test's hand-over's time, s (sim.py's line), or None."""
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    return float(m[1]) if m else None


def _lost(t0, summary, inok, screens, events, out):
    """3w-lost-*'s misses: no hand-over before the live way's tap at t0 (the lost chip's bus
    is no press), one within 1 s of it; summary: then the suite's RAM summary came and is
    still up 5 s on (the bus is no press there either), INOK inok at the end (--peek CE-D7)."""
    ho = _ho(out)
    miss = [f'a hand-over at {ho} s, before the tap at {t0} s (the lost chip\'s bus read as a press)'] * (
        ho is not None and ho < t0) + [f'no hand-over within 1 s of the tap at {t0} s ({ho})'] * (
        ho is None or ho > t0 + 1)
    if not summary or miss:
        return miss
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if not on:
        return ['the RAM summary never came']
    at = min(screens.items(), key=lambda kv: abs(kv[0] - on[0] - 5), default=(0, ''))[1]
    got = _peek(out, 0xCE)
    return ([f'the summary gone 5 s after it came ({on[0]:g} s): a press by the bus'] * ('##summary#' not in at)
            + [f'INOK ${got[9]:02X} at the end, not ${inok:02X}' if len(got) > 9 else 'no peek of BSS $CE-$D7']
            * (len(got) < 10 or got[9] != inok))


def _bothdead(screens, events, out):
    """3w-both's misses (the dead test's): the hand-over within 1 s of the press, and no
    sound between them (the charge again: the code again's way taken too)."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    ho = _ho(out)
    if not on:
        return ['the pass never came']
    T = on[-1]
    return [f'the press at {T:g} s: no hand-over within 1 s ({ho})'] * (ho is None or not T <= ho <= T + 1) + \
        [f'the press at {T:g} s: a sound before the hand-over (the code again too)'] * (
            ho is not None and _loud(T, ho, events))


def _sym(name):
    """A label of build/ridbanks.asm (the dead test's banks), or None with no build yet."""
    path = BUILD / 'ridbanks.asm'
    m = path.exists() and re.search(rf'^{name}\t= (\d+)', path.read_text(encoding='latin-1'), re.M)
    return int(m[1]) if m else None


def _deadbk():
    """DEADBK, the first dead bank, as the build has it (bank 1's MADS command line in its .lab:
    deadtest.py's deadbk()), or None with no build yet."""
    path = BUILD / 'cart8m-sysa.lab'
    m = path.exists() and re.search(r' -d:DEADBK=(\d+)', path.read_text(encoding='latin-1')[:4096])
    return int(m[1]) if m else None


def _tap(screens, events, out):
    """3w-tap-*'s misses (ruling T2c-2): the tap fell on the sample's first look (the speaker's
    second bank, SPKBK2, stayed over 1 s: its second look), nothing is held (INSTAT $0F, no
    HELD: row) and the pass's hold came."""
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    log = [(float(t), int(b)) for t, b in re.findall(r'([\d.]+) s bank (\d+)', m[1])] if m else []
    b2 = _sym('SPKBK2')
    stay = next((log[i + 1][0] - t for i, (t, b) in enumerate(log[:-1]) if b == b2), 0)
    return (_status(0x0F, None, 0, False, r'DEAD TEST -- PASS', screens, events, out)
            + [f'the sample took {stay:.2f} s, not over 1 s: the tap missed its first look (the check\'s timing)']
            * (stay < 1)
            + ['HELD: on a screen: the tap taken for a held input'] * any('HELD:' in sc for sc in screens.values()))


def _untrusted(screens, events, out):
    """3w-D6-key-untrusted's misses: SPACE with the keyboard untrusted (POKEY's timer 2 dead:
    C5) is no press, START after it goes on; row 22 names no key."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    ho = _ho(out)
    if len(on) < 2:
        return [f'the walk stopped after {len(on)} of its 2 presses'
                + (f': a hand-over at {ho} s (SPACE read with the keyboard untrusted?)' if ho else '')]
    return ([f'a hand-over at {ho} s, before START at {on[1]:g} s: SPACE read with the keyboard untrusted']
            * (ho is not None and ho < on[1])
            + [f'no hand-over within 1 s of START at {on[1]:g} s ({ho})'] * (ho is None or ho > on[1] + 1)
            + ['row 22 not START/right=GO ON alone'] * (not any(re.search(r'^\d+\|START/.=GO ON *$', sc, re.M)
                                                               for sc in screens.values())))


def _nocut(screens, events, out):
    """3w-D6-other-key's misses: no speaker beep from 8 to 20 s is cut short (under 50 ms: a
    look that fired), and the code's beeps are there (3 at least); no hand-over."""
    m = re.search(r'^speaker: .*$', out, re.M)
    beeps = [(float(t), int(ms)) for t, ms in re.findall(r'([\d.]+) s \d+ Hz (\d+) ms', m[0])] if m else []
    mid = [(t, ms) for t, ms in beeps if 8 <= t <= 20]
    return ([f'a beep cut short while the A key is held: {[(t, ms) for t, ms in mid if ms < 50][:4]}']
            * any(ms < 50 for _, ms in mid)
            + [f'{len(mid)} beeps from 8 to 20 s, not 3 at least'] * (len(mid) < 3)
            + [f'a hand-over at {_ho(out)} s'] * (_ho(out) is not None))


def _spkn(fn, screens, events, out):
    """3w-D6n-*'s misses (ruling T4-8: the speaker's round with bank 1 not proved, its own
    reader, spkbank.asm's spk_k): the press, held 1.5 s from the code's first pause (no look
    in a beep there, no RAM for its masks: the read is at the next beep's end, ruling T4-7),
    by its function: tones: the code again from its start (the doom's first note, 264 Hz, on
    the speaker again within 2.5 s) with no round between (the first dead bank not entered);
    flash: the screen off within 2.5 s, the code not again; none (the go-on's inputs and
    those with no function: R31, nothing goes on): neither. Never a hand-over."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if not on:
        return ["the speaker's round never came"]
    T = on[0]
    m = re.search(r'^speaker: .*$', out, re.M)
    doom = [float(t) for t, hz in re.findall(r'([\d.]+) s (\d+) Hz', m[0] if m else '')
            if abs(int(hz) - 264) <= 4 and T < float(t) <= T + 2.5]
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    rnd = [float(t) for t, b in re.findall(r'([\d.]+) s bank (\d+)', m[1] if m else '')
           if int(b) == _deadbk() and T <= float(t) <= T + 2.5]
    dark = _dark(T, T + 2.5, events)
    say = f'the press at {T:g} s: '
    return ([f'a hand-over at {_ho(out)} s'] * (_ho(out) is not None)
            + [say + f'a round at {rnd[:1]} s (the first dead bank entered)'] * bool(rnd)
            + [say + 'the code not again (no 264 Hz beep within 2.5 s)'] * (fn == 'tones' and not doom)
            + [say + f'the code again at {doom[:1]} s'] * (fn != 'tones' and bool(doom))
            + [say + 'the screen not off within 2.5 s'] * (fn == 'flash' and not dark)
            + [say + 'the screen off'] * (fn != 'flash' and dark))


def _nogo(screens, events, out):
    """3w-D7-nogo's and 3w-D8-nogo's misses (R31: with bank 1 not proved a turn's go-on
    inputs do nothing): no hand-over, and the console bank (the go-on's routing: common.asm's
    GOON) not entered within 1.5 s of the press (a noalias check there sees a hand-over only,
    and the show bank's own RAMOK refuses that: a turn that left for the routing would pass)."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if not on:
        return ["the turn's line never came"]
    m = re.search(r'^cartridge: (.*)$', out, re.M)
    con = [float(t) for t, b in re.findall(r'([\d.]+) s bank (\d+)', m[1] if m else '')
           if int(b) == _sym('CONBK') and on[0] <= float(t) <= on[0] + 1.5]
    return ([f'a hand-over at {_ho(out)} s'] * (_ho(out) is not None)
            + [f'the press at {on[0]:g} s: the console bank entered at {con[:1]} s (a go-on with bank 1 not proved)']
            * bool(con))


def dead(suite):
    """The dead test's own (the three-ways plan's Task 4), with deadtest.py's checks:
    3w-lost-pia, -gtia (the plan's Review Focus: a chip that answers at the boot and fails
    later, its way stops counting at the next look, no false press): the chip out from 10 s, in
    the pass's hold (its words are over by 8.2 s: there the frames' own probes, show.asm's
    tick's, meet it), on the 400/800's random bus (its lines read as pressed at random); the
    live way's 0.5 s tap at 13 s goes on, nothing before it. The PIA's: SPACE; then the
    suite (its boot's own probe: INOK without the stick, $03, though the dead test's status
    trusted both sticks) keeps its RAM summary 5 s: the bus's "right" is no go-on there. GTIA's:
    a stick's right.
    3w-both: SPACE and down together in the pass's hold: on, the charge not again too.
    3w-tap-<group> (ruling T2c-2): a 0.5 s tap that falls on the sample of the held inputs
    (spkbank2.asm's s2_hd, 4.8 s in) is no held input: its second look 1.1 s on finds it up.
    3w-D6-key-untrusted: the speaker's round with POKEY's timer 2 dead (the keyboard
    untrusted: C5): SPACE is not read, START goes on."""
    if suite != 'deadtest':
        return {}
    F, image = FN[suite], 'diag-cart-8mbit.car'
    peek = ['--bss', '0x0800'] + PEEK
    C = {
        '3w-lost-pia': (image, merged(NOPICK + BUS800 + ['--nopiaat', '10', '--kb', '21:13:0.5'] + peek
                                      + ['--on', '~##summary#', '-', '--onend', '5.3']),
                        [(F, 130, functools.partial(_lost, 13, True, 0x03))]),
        '3w-lost-gtia': (image, merged(NOPICK + BUS800 + ['--nogtiaat', '10', '--joy', 'RIGHT:13:0.5']),
                         [(F, 15, functools.partial(_lost, 13, False, None))]),
        '3w-both': (image, merged(NOPICK + ['--on', 'DEAD TEST -- PASS@1.2', 'KB:21,JOY:DOWN', '--onend', '1.3']),
                    [(F, 30, _bothdead)]),
        '3w-D6-key-untrusted': (image, merged(NOPICK + ['--pokeyt2dead', '--on', 'BEEPS ON THE SPEAKER@1.2', 'KB:21',
                                                        '--on', '~BEEPS ON THE SPEAKER@3', 'CON:START',
                                                        '--onend', '1.3']),
                                [(F, 40, _untrusted)]),
    }
    # no unmapped input acts on a beep (fix round 1): the A key held from 6 s (after the round's
    # sample) to 21 s in the speaker's round cuts no beep short and goes nowhere
    C['3w-D6-other-key'] = (image, merged(NOPICK + ['--pokeyt4dead', '--kb', '3F:6:15']), [(F, 21, _nocut)])
    # ruling T4-8 (Task 5): the speaker's round with bank 1 not proved (timer 4 dead, no RAM):
    # each way of the code again and of the screen off, pressed in the round itself; and the
    # go-on's three with fire, left and a plain key: nothing
    for fn in ('tones', 'flash'):
        for w in WAYS:
            C[f'3w-D6n-{fn}-{w}'] = (image, merged(NOPICK + ['--ram', '0', '--pokeyt4dead', '--on', 'BEEPS ON THE SPEAKER@1.2',
                                                             act('D6', fn, w) + ':1.5', '--onend', '3']),
                                     [(F, 30, functools.partial(_spkn, fn))])
    C['3w-D6n-noalias'] = (image, merged(NOPICK + ['--ram', '0', '--pokeyt4dead', '--on', 'BEEPS ON THE SPEAKER@1.2',
                                                   ','.join(f'{a}:1.5' for a in ('KB:21', 'CON:START', 'JOY:RIGHT', 'JOY:S2RIGHT',
                                                                                 'JOY:FIRE', 'JOY:FIRE2', 'JOY:LEFT', 'JOY:S2LEFT')),
                                                   '--onend', '3']),
                           [(F, 30, functools.partial(_spkn, None))])
    # R31 at a turn (Task 5): the go-on's three ways, bank 1 not proved, on the kernel show and
    # the plain one: the turn stays the dead test's (its reader's own gate: lineshow.asm's FNACT)
    for pid, more in (('D7', []), ('D8', ['--vcountstuck', '0'])):
        C[f'3w-{pid}-nogo'] = (image, merged(NOPICK + ['--ram', '0'] + more
                                             + ['--on', '~OS $D800   REV@0.3', 'KB:21,CON:START,JOY:RIGHT,JOY:S2RIGHT',
                                                '--onend', '1.8']),
                               [(F, 130, _nogo)])
    for g, press in (('key', ('--kb', '21:4.5:0.5')), ('con', ('--con', 'START:4.5:0.5')),
                     ('stick1', ('--joy', 'RIGHT:4.5:0.5')), ('stick2', ('--joy', 'S2DOWN:4.5:0.5'))):
        C[f'3w-tap-{g}'] = (image, merged(NOPICK + list(press) + peek), [(F, 12, _tap)])
    return C


def _peek(out, lo):
    """The --peek's bytes from BSS+lo on (sim.py's 'BSS $XXXX +LO:' line), or []."""
    m = re.search(rf'^BSS \$[0-9A-F]{{4}} \+{lo:02X}:((?: [0-9A-F]{{2}})+)', out, re.M)
    return [int(x, 16) for x in m[1].split()] if m else []


def _nps4(t1, screens, events, out):
    """3w-nopicture-S4's misses (--peek E0-F0): test 1 run (MRUN bit 0) and its result gone on
    by the one way pressed (TEST 2 or more: S4), with no menu (MMODE 1: the tests in order,
    S6's no-picture case)."""
    t = _peek(out, 0xE0)
    if len(t) < 17:
        return ['no peek of BSS $E0-$F0 in the output (--bss, --peek E0-F0)']
    return ([f'by {t1} s: test 1 never ran (MRUN ${t[16]:02X})'] * (not t[16] & 1)
            + [f'by {t1} s: test 1\'s result never went on (TEST {t[0]})'] * (t[0] < 2)
            + [f'a menu (MMODE {t[15]}): with no picture the tests run in order'] * (t[15] != 1))


def _nps7(t1, purple, screens, events, out):
    """3w-nopicture-S7v's misses (--peek 40-F0): test 6 run (MRUN bit 5) with its four voices
    heard (BADMASK+6's items 3-6, $3C, clear: each question's yes by the one way pressed);
    purple: a COLBK write of the question's purple ($56; with GTIA out its writes are lost)."""
    b = _peek(out, 0x40)
    if len(b) < 0xB1:
        return ['no peek of BSS $40-$F0 in the output (--bss, --peek 40-F0)']
    return ([f'by {t1} s: test 6 never ran (MRUN ${b[0xB0]:02X})'] * (not b[0xB0] & 0x20)
            + [f'by {t1} s: a voice not heard (BADMASK+6 ${b[6]:02X}): a yes not taken'] * bool(b[6] & 0x3C)
            + ['no purple border (COLBK $56) while a question waited']
            * (purple and not any(r == 0xD01A and v == 0x56 for ln, r, v in events)))


def nopics(suite):
    """3w-nopicture-S4-<way>-<chip>, -S7v-<way>-<chip>: no picture (ANTIC out; GTIA out, ruling
    T2c-1), each live way on its own (the plan's Review Focus: every prompt still answers
    by its live ways): ANTIC out all three, GTIA out the key and the stick (its console keys
    are GTIA's). S4 (and S6's no-picture case) on the cartridge (deadtest.py: the dead test
    first; ANTIC out from power-on, the hand-over by that way's own press at 8 s, the
    stick's by SPACE, the dead test's own readers being the plan's Task 4; GTIA lost after
    GO8M's hand-over): that way's go-on, a 0.5 s tap every 4 s from 20 s; _nps4. S7 on
    diag-8k-05-sound (carttest.py: test 6 at once, its four voices' questions): that way's
    yes every 3 s from 5 s; _nps7."""
    tap = lambda w, ts: (['--kb', ','.join(f'{MAP["on"][0]:02X}:{t}:0.5' for t in ts)] if w == 'key' else
                         ['--con', ','.join(f'START:{t}:0.5' for t in ts)] if w == 'con' else
                         ['--joy', ','.join(f'RIGHT:{t}:0.5' for t in ts)])
    C = {}
    if suite == 'deadtest':
        for chip, ws, base in (('antic', ('key', 'con', 's1'), NOPICK + BUS800 + ['--noantic']),
                               ('gtia', ('key', 's1'), GO8M + BUS800 + ['--nogtiaat', str(T_HO)])):
            for w in ws:
                ho = (tap(w, [8]) if w != 's1' else ['--kb', '21:8:0.5']) if chip == 'antic' else []
                C[f'3w-nopicture-S4-{w}-{chip}'] = (
                    'diag-cart-8mbit.car',
                    merged(base + ho + tap(w, range(20, 200, 4)) + ['--bss', '0x0800', '--peek', 'E0-F0']),
                    [(FN[suite], 200, functools.partial(_nps4, 200))])
    if suite == 'carttest':
        yes = lambda w, ts: (['--kb', ','.join(f'{MAP["yes"][0]:02X}:{t}:0.5' for t in ts)] if w == 'key'
                             else tap(w, ts))
        for chip, ws, base in (('antic', ('key', 'con', 's1'), BUS800 + ['--noantic']),
                               ('gtia', ('key', 's1'), BUS800 + ['--nogtia'])):
            for w in ws:
                C[f'3w-nopicture-S7v-{w}-{chip}'] = (
                    'diag-8k-05-sound.cas',
                    merged(base + yes(w, range(5, 60, 3)) + ['--bss', bssof('diag-8k-05-sound'), '--peek', '40-F0']),
                    [(FN[suite], 60, functools.partial(_nps7, 60, chip == 'antic'))])
    return C


def _midcode(screens, events, out):
    """3w-midcode's misses: the press made with the summary up, and 3 s on the summary gone
    (gone on: the tap was latched inside the code's note or gap, ruling T3-1)."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if len(on) < 2:
        return [f'the walk stopped after {len(on)} of its 2 presses']
    at = lambda t: min(screens.items(), key=lambda kv: abs(kv[0] - t), default=(0, ''))[1]
    T = on[-1]
    return [f'the tap at {T:g} s: the summary not up'] * ('##summary#' not in at(T)) + \
        [f'the tap at {T:g} s: the summary still up 3 s on (the tap inside the code lost)'] * ('##summary#' in at(T + 3))


def midcode(suite):
    """3w-midcode-key, -s1 (ruling T3-1): a fault's code at a result that goes on (the 32k+
    tape's RAM summary, bank 3's bit 5 stuck: the doom, then its items), a 0.5 s SPACE or
    right tap 2.5 s after the summary shows (in the doom's last note or the 1.4 s quiet
    after it, where nothing looks): taken (delay's latch, POKEY's key latch) at the next
    look, the summary gone 3 s on. (Before T3-1 only START was kept there.)"""
    if suite != 'carttest':
        return {}
    _, image, args, steps = WALKS['32k']
    return {f'3w-midcode-{w}': (image, merged(args + ['--stuck', '3:5:0', '--on', '~##ram#test#', '-',
                                                      '--on', '~##summary#@2.5', act('S2', 'on', w), '--onend', '3.5']),
                                [(FN[suite], 120, _midcode)])
            for w in ('key', 's1')}


def _latch(n, screens, events, out):
    """3w-latch-*'s misses: every one of its n steps made, the last (the menu) within 3 s of
    SPACE at test 1's result (a key POKEY latched before the result armed blocked it for good:
    fix round 2's C1, re-review 2's I1)."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if len(on) < n:
        return [f'the walk stopped after {len(on)} of its {n} steps (the result never left?)']
    return [f'the menu {on[n - 1] - on[n - 2]:.1f} s after SPACE at the result, not within 3 s'] * (
        on[n - 1] - on[n - 2] > 3)


def latch(suite):
    """3w-latch-skip-s, -space-t1 (fix round 2's C1), -held-t (re-review 2's I1): a key POKEY
    latched before a result armed is no press there and doesn't block it: S skips test 1's
    count (its result then partial, the notice), or SPACE tapped 2 s into the count (latched,
    no function there), or START held from late in the count until 2.3 s into the result (so
    it isn't armed) with T tapped 1 s in (latched while START is down); then SPACE at test
    1's result goes on to the menu."""
    if suite != 'carttest':
        return {}
    # 3w-latch-yn-8k03 (the three-ways plan's Task 8; Task 3's note: v0.16's raw readers'
    # yesno turned POKEY's key latch on without clearing it): a Y tapped at test 3's ONE
    # DEAD? (no function there) is no answer to the speaker's question after it: 3 s on the
    # question is still up, no result
    _, image, args, steps = WALKS['8k03']
    i = next(k for k, s in enumerate(steps) if s[0] == 'S12')
    yn = {'3w-latch-yn-8k03': (
        image, merged(args + walked(steps, i, ()) + ['--on', cond(steps, i, True), 'KB:2B:0.2',
                                                       '--on', cond(steps, i, True), act('S12', 'on', 'key'),
                                                       '--on', '~CONSOLE SPEAKER@3', '-', '--onend', '0.3']),
        [(FN[suite], bound(args, steps[:i + 2]), functools.partial(_ynlatch, i + 3))])}
    _, image, args, steps = WALKS['cart']
    go = (cond(steps, 3, True), 'KB:21')
    L = {'skip-s': [('~SKIPS THIS CHECK', 'KB:3E'), go],
         'space-t1': [('~SKIPS THIS CHECK@2', 'KB:21'), go],
         'held-t': [('~SKIPS THIS CHECK@6', 'CON:START:5'), ('~TEST 1 @1', 'KB:2D:0.2'),
                    ('~TEST 1 @2.5', 'KB:21')]}
    return {**yn,
            **{f'3w-latch-{n}': (image, merged(args + walked(steps, 2, ()) + sum((['--on', c, a] for c, a in L[n]), [])
                                               + ['--on', '~' + MENU, '-', '--onend', '1.3']),
                                 [(FN[suite], bound(args, steps), functools.partial(_latch, len(L[n]) + 3))])
               for n in L}}


def _ynlatch(need, screens, events, out):
    """3w-latch-yn-*'s misses: every --on made, and at the last (3 s into the question) the
    question still up and no result of its test."""
    on = [float(t) for t in re.findall(r'^on \d+: ([\d.]+) s', out, re.M)]
    if len(on) < need:
        return [f'the walk stopped after {len(on)} of its {need} steps']
    sc = min(screens.items(), key=lambda kv: abs(kv[0] - on[-1]), default=(0, ''))[1]
    return [f'the question answered by itself by {on[-1]:g} s (a key latched before it)'] * (
        'HEARD IT?' not in sc or 'TEST 3 ' in sc)


def prompts():
    """PROMPTS: each prompt with its walks and the options that reach it in each."""
    P = {}
    for pid, (fns, exc) in _P.items():
        at = {k: i for k, w in WALKS.items() for i, s in reversed(list(enumerate(w[3]))) if s[0] == pid}
        P[pid] = Prompt(pid, tuple(at), {k: merged(WALKS[k][2] + walked(WALKS[k][3], i, ())
                                                   + ['--on', cond(WALKS[k][3], i, True), '-'])
                                         for k, i in at.items()}, fns, exc)
    return P


PROMPTS = prompts()


def main():
    for pid, p in PROMPTS.items():
        print(f'{pid}: {" ".join(f"{f}={e}" for f, e in p.functions.items())}'
              + (f'  but {p.exceptions}' if p.exceptions else ''))
        print('   ', ' '.join(p.images) or '(no walk)')
    total = 0
    for suite in FN:
        c = checks(suite)
        kind = lambda n: ('held' if n.startswith(('3w-held', '3w-worn')) else 'out' if n.startswith('3w-out') else
                          'hand-off' if n.startswith('3w-handoff') else 'start' if n.startswith('3w-start') else
                          'noalias' if 'noalias' in n else 'chip out' if 'out' in n else 'way')
        by = {}
        for n in c:
            by[kind(n)] = by.get(kind(n), 0) + 1
        total += len(c)
        print(f'{suite}: {len(c)} checks:', ', '.join(f'{v} {k}' for k, v in sorted(by.items())))
    print(f'{total} checks')


if __name__ == '__main__':
    main()
