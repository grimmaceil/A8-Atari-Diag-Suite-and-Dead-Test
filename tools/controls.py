#!/usr/bin/env python3
"""The three ways (ruling R-3W) as one table, and the checks it makes.

  python tools/controls.py --list           the prompts, each walk's steps and times, the
                                            checks counted per suite and kind
  python tools/controls.py --times [WALK..] measure the walks' press times again (every walk,
                                            or the named ones and their variants) and write
                                            tools/controls_times.json; --jobs N simulators
                                            at once (10)

MAP is the spec's mapping (docs/superpowers/specs/2026-12-19-three-ways-design.md): each
function's one key (KBCODE), one console key (its CONSOL bit) and one stick direction (its
PORTA nibble bit, read on stick 1 and on stick 2). PROMPTS is every prompt place of the
inventory (D1-D10 the dead test, S1-S17 the suite): the functions it offers, each with the
effect a check looks for, and the ways the spec's "Where three can't be" leaves out.

A prompt is reached by a walk (WALKS): an image, its simulator options and the steps to it,
each (prompt, the text that says it is up, the function or key that leaves it). The times
are measured, not written here: --times runs each walk in the simulator step by step, finds
when each step's text first shows, picks the press time (one second with no sound and no
screen-off write around it, so a sound or a dark screen after the press is the press's) and
notes what the walk's own press did within 1 s (the next step's text up, or this one's gone).
They are kept in controls_times.json and measured again whenever a task moves a prompt in
time (a walk with no times makes no checks: --list names it).

checks(suite) makes, in that suite's own check format:
  3w-<ID>[.<walk>]-<fn>-<way>         one way of one function at one prompt: the press, and
                                      its effect within 1 s (way: key, con, s1, s2; the first
                                      walk a prompt is in has the bare ID)
  ...-<chip>out[-xl|-xe]              the same with another chip out (its inputs ignored,
                                      this way still acts), on the 400/800's random bus
                                      (--emptyread noise) and the 64K XL/XE's $FF one
  3w-<ID>[.<walk>]-noalias            every input the prompt has no function for, pressed
                                      together (a plain key, fire 1, fire 2, the other
                                      console keys and directions): nothing happens
  3w-held-<input>                     that input held from power-on: another chip's way
                                      still goes on (stick1, stick2: the other stick's)
  3w-out-<chip>[-<chip>][-xl]         the chip (or two) out from power-on: the ways left,
                                      pressed in turn, bring the results page
NEVER lists what is not run (the fault scout's never-run combinations).

A press is held HOLD s. The suites look at the screen every 2 s (the dead test's every 0.5
s), so a suite's press is at an odd second and its effect is looked for at the next look, 1 s
on.
"""
import functools
import json
import re
import sys
from collections import namedtuple
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIMEFILE = HERE / 'controls_times.json'
LPS = 15700                     # scan lines a second (carttest.LINES_PER_S: the events' clock)
HOLD = 0.5                      # s: a press

# function: (KBCODE, CONSOL bit, PORTA nibble bit): SPACE/START/right, Y, N/SELECT/down, T,
# F/OPTION/up, R, the menu's down and up (no key: a digit runs its line), S/SELECT/left
MAP = {'on': (0x21, 1, 8), 'yes': (0x2B, 1, 8), 'no': (0x23, 2, 2), 'tones': (0x2D, 2, 2),
       'flash': (0x38, 4, 1), 'retest': (0x28, 1, 8), 'down': (None, 2, 2), 'up': (None, 4, 1),
       'skip': (0x3E, 2, 4)}
WAYS = ('key', 'con', 's1', 's2')
CHIP = {'key': 'pokey', 'con': 'gtia', 's1': 'pia', 's2': 'pia'}    # the chip a way is read on
COL = {'key': 0, 'con': 1, 's1': 2, 's2': 2}
CON = {1: 'START', 2: 'SELECT', 4: 'OPTION'}
DIR = {1: 'UP', 2: 'DOWN', 4: 'LEFT', 8: 'RIGHT'}
KEYX = {('S12', 'skip'): 0x16}  # test 3's skip is X (the spec's table)

# The fault scout's never-run combinations (its "Left out" list): not simulated; for them
# only the held inputs are checked. variants() and outs() read the last three.
NEVER = {
    'never runs (held inputs only)': ('C1', 'C2', 'C3', 'O2 (400/800)', 'O3 (XL/XE)',
                                      'O6 on the whole OS', 'A2', 'G2', 'PW3', 'IN15 (XL/XE)'),
    'the cartridge never starts': ('O10 (XL/XE)',),
    'tapes and disks never load': ('PK1', 'PK10', 'PI1', 'any pair with POKEY or the PIA out'),
    'no go (never the suite, R31)': ('R2', 'R5', 'PW1', 'any pair with them'),
    'three input chips out': ('Mike asked for two at most',),
}
LOADS = ('gtia',)               # the one input chip a tape or a disk still loads without

# Prompt: images (the walks it is in), reach (walk: (simulator options, press time), from
# the measured times), functions (function: effect) and exceptions (function: the ways the
# spec leaves out, of key, con, stick). Effects: next (what the walk's own press did, as
# measured: the next step's text, or this one's gone), gone (this prompt's text gone), sound
# (a sound starts, the prompt stays), off (the screen off: DMACTL 0), handed (the dead test's
# hand-over), round (the dead test's next round: the text gone, no hand-over), down, up (the
# menu's line), ('to', text), ('handed', s): within s seconds, not 1.
Prompt = namedtuple('Prompt', 'id images reach functions exceptions')
HOLDS = {'on': 'next', 'tones': 'sound', 'flash': 'off'}
DEADHOLD = {'on': 'handed', 'tones': 'sound', 'flash': 'off'}
TURN = {'on': 'handed', 'tones': 'round', 'flash': 'off'}
ASK = {'yes': 'next', 'no': 'next'}
ALL = ('key', 'con', 'stick')
_P = {
    # the dead test (8 Mbit banks 4-65; D10 the 8K standalone)
    'D1': (DEADHOLD, {}),                       # a fault's results, bank 1 proved
    'D2': (DEADHOLD, {}),                       # the pass's hold
    'D3': (TURN, {'on': ALL}),                  # no RAM: nothing goes on (R31)
    'D4': ({'on': ('handed', 8)}, {}),          # words on POKEY: a key stops the word, START
    'D5': ({'on': ('handed', 8)}, {}),          # and right act at the phrase's end; the speaker's
    'D6': (DEADHOLD, {}),                       # the speaker's round
    'D7': (TURN, {'on': ALL}),                  # a ROM-phase turn (kernel show): reached with no
                                                # RAM only (R31: no go-on; with bank 1 proved a turn
                                                # goes on: no walk reaches one yet)
    'D8': (TURN, {}),                           # a turn on the plain show (dplain: no times yet,
                                                # sim.py reads no text off a screen with VCOUNT stuck)
    'D9': ({'on': 'handed'}, {'on': ('key',)}),     # POKEY out: the keyboard is never read
    'D10': ({'tones': 'sound', 'flash': 'off'}, {}),    # the standalone: no suite to go on to
    # the suite
    'S1': ({'skip': 'gone'}, {}),               # the RAM test running
    'S2': (HOLDS, {}),                          # the RAM summary that goes on
    'S2b': ({**HOLDS, 'retest': 'gone'},        # ... with a retest too (8k-01-ram on 16K+): go
            {'retest': ('con', 'stick')}),      # on has START and right, so the retest is R's
    'S3': ({'retest': 'gone', 'tones': 'sound', 'flash': 'off'}, {}),   # an end
    'S4': (HOLDS, {}),                          # a test's result
    'S5': (HOLDS, {}),                          # the results page; the memtest's summary
    'S6': ({'on': 'next', 'down': 'down', 'up': 'up'}, {}),     # the menu
    'S7': (ASK, {}), 'S8': (ASK, {}), 'S9': (ASK, {}),          # heard it? all 7? looks right?
    'S10': ({'skip': 'gone'}, {}),              # test 1's count of the cartridge
    'S11': ({'on': 'next'}, {'on': ('key',)}),  # test 2: the keyboard is under test
    'S12': ({'on': 'next', 'skip': 'next'}, {'on': ('con',), 'skip': ('con',)}),   # test 3
    'S13': ({'on': 'next'}, {'on': ('stick',)}),    # test 4: the sticks
    'S14': ({'on': 'next', 'skip': 'next'}, {}),    # test 5: unplug, then check or skip
    'S15': ({'on': 'next'}, {'on': ('stick',)}),    # test 5's live part: the triggers' lines
    'S16': ({'on': ('to', 'ENDING AFTER PASS')}, {}),   # the long memory test
    'S17': ({'on': 'gone'}, {}),                # a sector won't read: try again
}
# the inputs a prompt's test reads as its subject: a noalias check leaves them alone
UNDER = {'S11': ('key',), 'S12': ('con',), 'S13': ('stick', 'fire'), 'S15': ('stick',),
         'S14': ('stick',)}

# The machines. T_GO: the key in the 8 Mbit's pass hold (carttest.T_GO, its hand-over at
# 17.35 s); T_HO: a chip out from just after it, before the suite's boot asks (deadtest.T_HO)
T_GO, T_HO = 17.34, 17.44
NOPICK = ['--pick', 'START:999']                # (no START at sim.py's .car default, 1 s)
GO8M = NOPICK + ['--kb', f'21:{T_GO}:0.1']
BUS800 = ['--emptyread', 'noise', '--floatnoise']
XL3, XE3 = ['--xl', '--osrom', '@29F133F7'], ['--xe', '--osrom', '@29F133F7']
DIGIT = dict(zip('1234567890', ('1F', '1E', '1A', '18', '1D', '1B', '33', '35', '30', '32')))

# Steps: (prompt, the text that says it is up ('!text': gone; a number: that many seconds
# after the step before), the press that leaves it: a function, a digit's KBCODE, or None
# (it passes by itself, or the walk ends here)[, the seconds to wait for it, if over 40]).
T2 = [('S11', 'PRESS EVERY KEY', 'on')]
T3 = [('S12', 'ONE DEAD?', 'on'), ('S7', 'CONSOLE SPEAKER', 'yes')]
T4 = [('S13', 'MOVE EACH STICK', 'on')]
T5 = [('S14', 'UNPLUG ALL', 'on'), ('S15', 'TURN EACH', 'on')]
T6 = [('S7', f'VOICE {n}:', 'yes') for n in (1, 2, 3, 4)]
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
TAPE8 = {       # the 8K tapes, and their disk-set copies (the same steps)
    '8k01': (['--ram', '0x2000'], [('S3', 'RESULT:', None)]),
    '8k01x': ([], [('S2b', 'RESULT:', 'on'), ('S3', '##summary#', None, 90)]),
    '8k02': ([], [('S3', 'DONE.', None)]),
    '8k03': ([], T2 + RES(2, False) + T3 + END),
    '8k04': ([], T4 + RES(4, False) + T5 + END),
    '8k05': ([], T6 + END),
    '8k06': ([], T7 + END),
    '8kmem': ([], [('S16', 'END AFTER PASS', 'on'), ('S3', 'RESULT', None, 90)]),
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
    # the boot disk (FAST: disktest's real_disk), 16K and up, and an 8K machine's RAM piece
    **{f'disk{d}': ('disktest', 'diag-disk-fast.atr', ['--xl'], s)
       for d, s in menu(BOOT, '234567890', T6H, [('S16', 'END AFTER PASS', 'on'),
                                                 ('S5', '##summary#', 'on', 90),
                                                 ('S6', '##menu#', None, 60)]).items()},
    'disk8': ('disktest', 'diag-disk-fast.atr', ['--ram', '0x2000'],
              [('S1', 'SKIP', None), ('S2', 'RESULT:', 'on')]),
    'diskerr': ('disktest', 'diag-disk-fast.atr', ['--xl', '--diskerr', '@MENU:1'],
                [('S2', '##summary#', 'on', 90), ('S17', 'DISK ERROR', 'on', 60),
                 ('S4', 'TEST 1 ', None, 60)]),
    # the disk set: the 8K tapes' steps
    **{f'd{k}': ('disktest', f'diag-8k-0{k[3]}-{n}.atr' if k[2] == '0' else 'diag-8k-memtest.atr', *v)
       for (k, v), n in zip(TAPE8.items(), ('ram', 'ram', 'rom', 'input', 'ports', 'sound', 'video', ''))},
    'd8k05': ('disktest', 'diag-8k-05-sound.atr', [], T6H + END),   # (16K and up: its "hello" too)
    'd16kmem': ('disktest', 'diag-16k-memtest.atr', [], MEM),
    # the dead test
    'dfault': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--stuck', '2:5:0'],
               [('D1', 'INPUT  KEY', None), ('D4', '!#dead#test#', None), ('D5', 2.5, None)]),
    'dpass': ('deadtest', 'diag-cart-8mbit.car', NOPICK, [('D2', 'DEAD TEST -- PASS', None)]),
    'dnoram': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--ram', '0'],
               [('D3', 'ZERO PAGE  BAD', None), ('D7', 'OS $D800   REV', None)]),
    'dspk': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--pokeyt4dead'],
             [('D6', 'BEEPS ON THE SPEAKER', None)]),
    'dplain': ('deadtest', 'diag-cart-8mbit.car', NOPICK + ['--nochip', 'D800', '--vcountstuck', '0'],
               [('D8', 'OS $D800', None, 90)]),
    'dnopokey': ('deadtest', 'diag-cart-8mbit.car', NOPICK + XL3 + ['--nopokey'],
                 [('D9', 'POKEY OUT', None)]),
    'dalone': ('deadtest', 'diag-deadtest.car', NOPICK, [('D10', 'DEAD TEST -- PASS', None)]),
}
# A menu line's own copy of the suite's code: the cartridge's bank, the boot disk's piece (a
# tape is one program). A prompt is checked once in each: after its line's key the walk is
# in that copy (the disk's menu is one piece: once).
PIECE = {**{f'cart{d}': b for d, b in zip('23456789', ('61', '2', '2', '2', '2', '66', '1', '3'))},
         **{f'disk{d}': b for d, b in zip('23456789', ('INPUT', 'CONSOLE', 'PORTS', 'PORTS', 'SOUND',
                                                        'VIDEO', 'RESULTS', 'MEM'))}}
SUITE_STEP = {'deadtest': 0.5, 'carttest': 2, 'disktest': 2}
# a held input: its sim.py press from power-on, and the way that must still go on (another
# chip's; stick1 and stick2: one direction held, the other stick's right)
HELD = {
    **{k: (('--kb', f'{c}:0:999'), 'con') for k, c in
       (('key', '21'), ('shift', 'SHIFT'), ('control', 'CONTROL'), ('break', 'BREAK'))},
    **{k.lower(): (('--con', f'{k}:0:999'), 'key') for k in CON.values()},
    'fire1': (('--joy', 'FIRE:0:999'), 'key'), 'fire2': (('--joy', 'FIRE2:0:999'), 'key'),
    **{f's{p}{d.lower()}': (('--joy', f'{"S2" * (p == 2)}{d}:0:999'), 'key')
       for p in (1, 2) for d in DIR.values()},
    'stick1': (('--joy', 'DOWN:0:999'), 's2'), 'stick2': (('--joy', 'S2DOWN:0:999'), 's1'),
}
HELDWALKS = {'deadtest': 'dpass', 'carttest': '32k', 'disktest': 'disk'}    # each format's
OUTS = {'deadtest': ('diag-cart-8mbit.car', NOPICK, 420),       # 3w-out-*: image, options, by
        'carttest': ('diag-16k-02-system.cas', [], 300), 'disktest': ('diag-disk-fast.atr', [], 360)}
FINAL = '##results#'                            # the results page's title bar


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


def press(pid, fn, way, t, hold=HOLD):
    """One way of a function (or a key's KBCODE, two hex digits) as sim.py's option."""
    if fn not in MAP:
        return ['--kb', f'{fn}:{t}:{hold}']
    k, c, d = MAP[fn]
    if way == 'key':
        return ['--kb', f'{KEYX.get((pid, fn), k):02X}:{t}:{hold}']
    return ['--con', f'{CON[c]}:{t}:{hold}'] if way == 'con' else \
        ['--joy', f'{"S2" * (way == "s2")}{DIR[d]}:{t}:{hold}']


def ways(pid, fn, out=()):
    """The ways of a function at a prompt: not the spec's exceptions, not a chip that is out."""
    exc = _P[pid][1].get(fn, ())
    return [w for w in WAYS if MAP[fn][COL[w]] is not None and CHIP[w] not in out
            and ('stick' if w[0] == 's' else w) not in exc]


def variants(key):
    """A walk's other runs, {name: (more options, the chips out)}: each input chip it runs
    without (NEVER: a tape or a disk loads only without GTIA; the cartridge's suite loses a
    chip at T_HO, the dead test's fault show from power-on), on the 400/800's random bus
    and the XL/XE's $FF one (a walk on an XL/XE: that and the 130XE's random one); and for
    each format's HELDWALKS walk every held input. The first walk of an image only (the
    others share its code); the dead test: its fault show (POKEY out is D9, its own walk)."""
    suite, image, args, steps = WALKS[key]
    v = {}
    first = next(k for k, w in WALKS.items() if w[1] == image and w[0] == suite)
    cart = image == 'diag-cart-8mbit.car'
    if key == first or key == 'dfault':
        for chip in (('gtia', 'pia') if key == 'dfault' else ('pokey', 'gtia', 'pia') if cart
                     else LOADS if suite != 'deadtest' else ()):
            how = [f'--no{chip}at', str(T_HO)] if suite != 'deadtest' and cart else [f'--no{chip}']
            for tag, bus in (('-xl', []), ('-xe', ['--xe'])) if '--xl' in args else \
                    (('', BUS800),) if '--ram' in args else (('', BUS800), ('-xl', XL3)):
                v[f'{chip}out{tag}'] = (how + bus, (chip,))
    if HELDWALKS[suite] == key:
        v.update({f'held-{k}': (list(h[0]), ()) for k, h in HELD.items()})
    return v


def configs():
    """Every run that needs times, {name: (suite, image, options, steps, the chips out)}: each
    walk, and each of its variants as 'walk|variant' (a chip-out variant: the walk up to its
    first press, one prompt of the image and those that pass before it: further on the same
    code reads the inputs; a held one: to its first go-on)."""
    c = {}
    for key, (suite, image, args, steps) in WALKS.items():
        c[key] = (suite, image, args, steps, ())
        for name, (more, out) in variants(key).items():
            n = next((i + 1 for i, s in enumerate(steps) if s[2]), len(steps))
            if name.startswith('held-'):
                n = next(i for i, s in enumerate(steps) if 'on' in _P[s[0]][0]) + 1
            c[f'{key}|{name}'] = (suite, image, [x for x in args if x != '--xl' or '--xe' not in more] + more,
                                  steps[:n], out)
    return c


def times():
    return json.loads(TIMEFILE.read_text()) if TIMEFILE.exists() else {}


def walkway(pid, fn, out):
    """The way a walk's own press takes: the first the prompt and the chips there leave."""
    return ways(pid, fn, out)[0] if fn in MAP else 'key'


def walked(steps, ts, n, out):
    """The presses that bring a walk to its step n (the steps before it, at their times)."""
    return [x for (pid, _, fn, *_), t in zip(steps[:n], ts) if fn
            for x in press(pid, fn, walkway(pid, fn, out), t['t'])]


# ---- the checks' own looks (carttest.one's 'fn': f(screens, events, output)) ----

def _wrote(lo, hi, vals, t0, t1, events):
    return any(lo <= r <= hi and (vals is None or v in vals) and t0 * LPS <= ln < t1 * LPS
               for ln, r, v in events)


def _loud(t0, t1, events):
    """A sound from t0 to t1 s: a voice's AUDC written with a volume, or the speaker's bit
    (CONSOL bit 3) written 1 (the dead test writes CONSOL's other bits every frame: P_GTIA)."""
    return any(t0 * LPS <= ln < t1 * LPS and (r in (0xD201, 0xD203, 0xD205, 0xD207) and v & 15
                                             or r == 0xD01F and v & 8) for ln, r, v in events)


def _noise(t0, t1, events):
    """A sound, or the screen's off (DMACTL 0), from t0 to t1 s."""
    return _loud(t0, t1, events) or _wrote(0xD400, 0xD400, (0,), t0, t1, events)


def _sound(t0, t1, want, screens, events, out):
    return [] if _loud(t0, t1, events) == want else [f'{t0}-{t1} s: {"no sound" if want else "a sound"}']


def _off(t0, t1, want, screens, events, out):
    got = _wrote(0xD400, 0xD400, (0,), t0, t1, events)
    return [] if got == want else [f'{t0}-{t1} s: the screen {"not" if want else ""} off (DMACTL 0)']


def _handed(t0, t1, want, screens, events, out):
    m = re.search(r'^hand-over at ([\d.]+) s', out, re.M)
    at = float(m[1]) if m else None
    if want:
        return [] if at is not None and t0 <= at <= t1 else [f'the hand-over at {at} s, not {t0}-{t1} s']
    return [] if at is None or at > t1 else [f'a hand-over at {at} s (none due by {t1} s)']


def _line(screens, t):
    """The menu's highlighted line (its inverse number) at the look at t s."""
    m = re.search(r'^ ?\d+\|#(\d)#', screens.get(t, ''), re.M)
    return int(m[1]) if m else None


def _moved(t0, t1, down, screens, events, out):
    a, b = _line(screens, t0), _line(screens, t1)
    ok = None not in (a, b) and a != b and ((b == a + 1 or b < a - 1) if down else (b == a - 1 or b > a + 1))
    return [] if ok else [f'the menu\'s line {a} at {t0} s, {b} at {t1} s: not one {"down" if down else "up"}']


def _results(t1, screens, events, out):
    return [] if any(FINAL in sc for t, sc in screens.items() if t <= t1) else \
        [f'by {t1} s: never the results page ({FINAL})']


def effect(suite, eff, marker, t, t1):
    """A check's asserts for an effect of a press at t s (t1: the measured step's record)."""
    lb = SUITE_STEP[suite]
    F = 'fnout' if suite == 'disktest' else 'fn'
    fn = lambda f, *a, by=1: (F, t + by, functools.partial(f, *a))
    gone = [(t + 1 - lb, t + 1, '!' + marker)] if marker[0] != '!' else []
    dead = [fn(_handed, t, t + 1, False)] if suite == 'deadtest' else []
    stays = dead or [(t + 1 - lb, t + 1, marker)]
    if eff == 'next':
        eff = tuple(t1.get('eff') or ('gone',))
        eff = eff[0] if len(eff) == 1 else eff
    if eff == 'gone':
        return gone
    if eff == 'round':
        return gone + dead
    if eff == 'sound':
        return [fn(_sound, t, t + 1, True)] + stays
    if eff == 'off':
        return [fn(_off, t, t + 1, True)] + dead
    if eff == 'handed':
        return [fn(_handed, t, t + 1, True)]
    if eff in ('down', 'up'):
        return [fn(_moved, t - 1, t + 1, eff == 'down')]
    if eff[0] == 'handed':
        return [fn(_handed, t, t + eff[1], True, by=eff[1])]
    if eff[0] == 'late':                        # (measured: the next step's text, by then)
        return [(t, t + int(-(-eff[2] // 1)), eff[1])]
    return [(t + 1 - lb, t + 1, eff[1])]        # ('to', text)


def nothing(suite, pid, marker, t, t1):
    """A noalias check's asserts: the prompt as it was 1 s after the press."""
    lb = SUITE_STEP[suite]
    F = 'fnout' if suite == 'disktest' else 'fn'
    fns = _P[pid][0]
    want = [(t + 1 - lb, t + 1, marker)] if marker[0] != '!' else []
    nxt = t1.get('eff') or ()
    if nxt and nxt[0] == 'to':
        want.append((t + 1 - lb, t + 1, '!' + nxt[1]))
    if 'tones' in fns:
        want.append((F, t + 1, functools.partial(_sound, t, t + 1, False)))
    if 'flash' in fns:
        want.append((F, t + 1, functools.partial(_off, t, t + 1, False)))
    if suite == 'deadtest':
        want.append((F, t + 1.5, functools.partial(_handed, t, t + 1.5, False)))
    return want


def others(pid, t):
    """Every input a prompt has no function for (noalias), pressed at t: a plain key (A),
    fire 1 and 2, the console keys and the directions of both sticks no function of its has;
    not the inputs its test reads as its subject (UNDER)."""
    fns, exc = _P[pid]
    under = UNDER.get(pid, ())
    used = lambda col, kind: {MAP[f][col] for f in fns if kind not in exc.get(f, ())}
    a = []
    if 'key' not in under:
        a += ['--kb', f'3F:{t}:{HOLD}']
    if 'fire' not in under:
        a += ['--joy', f'FIRE:{t}:{HOLD},FIRE2:{t}:{HOLD}']
    if 'con' not in under:
        a += [x for b, k in CON.items() if b not in used(1, 'con') for x in ('--con', f'{k}:{t}:{HOLD}')]
    if 'stick' not in under:
        a += [x for b, d in DIR.items() if b not in used(2, 'stick') for s in ('', 'S2')
              for x in ('--joy', f'{s}{d}:{t}:{HOLD}')]
    return a


def before(suite, marker, t):
    lb = SUITE_STEP[suite]                      # (the last look before the press)
    at = t - min(lb, 1)
    return [(at - lb, at, marker)] if isinstance(marker, str) and marker[0] != '!' else []


def entry(suite, image, args, want):
    """A check: (image in build/, options, asserts); disktest.py puts its maker for the name."""
    return (image, merged(args), want)


def checks(suite):
    """The suite's generated checks, {name: its check}, sorted by name."""
    T, C, seen = times(), {}, set()
    for name, (st, image, args, steps, out) in configs().items():
        ts = T.get(name)
        if st != suite or not ts:
            continue
        walk, _, var = name.partition('|')
        digit = next((i for i, s in enumerate(steps) if s[2] not in MAP and s[2]), len(steps))
        for i, ((pid, marker, *_), t1) in enumerate(zip(steps, ts)):
            piece = PIECE.get(walk, '') if i > digit and (pid, suite) != ('S6', 'disktest') else ''
            if (image, pid, var, piece) in seen:    # (a prompt once in an image's copy of the
                continue                            # code, and variant: the same code further on)
            seen.add((image, pid, var, piece))
            t, pre = t1['t'], args + walked(steps, ts, i, out)
            t = t if suite == 'deadtest' else int(t)    # (disktest.py counts its looks in whole s)
            if 'eff' not in t1 and var:         # (a variant ends at its press: what the walk's did)
                t1 = {**t1, **{k: v for k, v in T.get(walk, [{}] * (i + 1))[i].items() if k == 'eff'}}
            marker = marker if isinstance(marker, str) else '!'
            tag = pid if walk == next(k for k, w in WALKS.items() if any(s[0] == pid for s in w[3])) \
                else f'{pid}.{walk}'
            if var.startswith('held-'):
                if 'on' in _P[pid][0]:          # the first go-on: the answering way's
                    w = HELD[var[5:]][1]
                    C[f'3w-{var}'] = entry(suite, image, pre + press(pid, 'on', w, t), before(suite, marker, t)
                                           + effect(suite, _P[pid][0]['on'], marker, t, t1))
                continue
            for fn, eff in _P[pid][0].items():
                for w in ways(pid, fn, out):
                    C[f'3w-{tag}-{fn}-{w}' + f'-{var}' * bool(var)] = entry(
                        suite, image, pre + press(pid, fn, w, t),
                        before(suite, marker, t) + effect(suite, eff, marker, t, t1))
            if not var:
                C[f'3w-{tag}-noalias'] = entry(suite, image, pre + others(pid, t),
                                               before(suite, marker, t) + nothing(suite, pid, marker, t, t1))
    C.update(outs(suite))
    return dict(sorted(C.items()))


def outs(suite):
    """3w-out-<chip>[-<chip>]: the chips out from power-on (the cartridge: each input chip
    and every pair; a tape or a disk: LOADS), on both buses; every 8 s the ways left are
    pressed in turn (SPACE, Y two seconds on, START, right), each 1 s: the results page."""
    image, args, end = OUTS[suite]
    one = ('pokey', 'gtia', 'pia') if suite == 'deadtest' else LOADS
    sets = [(c,) for c in one] + [(a, b) for i, a in enumerate(one) for b in one[i + 1:]]
    rot = (('key', '--kb', '21', 0), ('key', '--kb', '2B', 2), ('con', '--con', 'START', 4),
           ('s1', '--joy', 'RIGHT', 6))
    F = 'fnout' if suite == 'disktest' else 'fn'
    C = {}
    for out in sets:
        acts = [x for w, opt, k, at in rot if CHIP[w] not in out
                for x in (opt, ','.join(f'{k}:{t + at}:1' for t in range(4, end, 8)))]
        for tag, bus in (('', BUS800), ('-xl', XL3)):
            C[f'3w-out-{"-".join(out)}{tag}'] = entry(
                suite, image, args + bus + [f'--no{c}' for c in out] + acts,
                [(F, end, functools.partial(_results, end))])
    return C


# ---- the times (--times) ----

def measure(names, jobs=10):
    """Measure the named runs' steps (configs(); none: all) and write TIMEFILE. Each step's
    text is looked for on 1 s looks (the dead test's: 0.5 s) in a run with the presses of
    the steps before it; a run is shared by every walk that begins the same way."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    import carttest
    import disktest
    cfg, T = configs(), times()
    names = [n for n in cfg if not names or n.partition('|')[0] in names or n in names]
    sims, memo, lock = ThreadPoolExecutor(jobs), {}, threading.Lock()

    def run(image, args, end, step):       # (a run as long or longer serves)
        key = (image, tuple(args), step)
        with lock:
            if key not in memo or memo[key][0] < end:
                memo[key] = (end, sims.submit(carttest.sim, image, args, end, step))
        return memo[key][1].result()

    def one(name):
        suite, image, args, steps, out = cfg[name]
        step = 0.5 if suite == 'deadtest' else 1
        args = [re.sub(r'^@([A-Z]+[0-9]*)(?=:)', lambda m: str(disktest.piece_sector(
            carttest.BUILD / image, m[1])), x) for x in args]
        ts, m0 = [], 0
        for i, (pid, marker, fn, *wait) in enumerate(steps):
            base = merged(args + walked(steps, ts, i, out))
            start = ts[-1]['t'] + HOLD if ts and steps[i - 1][2] else m0
            for end in (start + (wait[0] if wait else 40) + 4, start + 150):
                screens, events, _, died = run(image, base, end, step)
                looks = sorted(t for t in screens if t > start)
                if not isinstance(marker, str):
                    m = m0 + marker
                else:
                    up = lambda t: (marker[1:] not in screens[t]) if marker[0] == '!' else marker in screens[t]
                    m = next((a for a, b in zip(looks, looks[1:]) if up(a) and up(b)), None)
                if m is not None:
                    if max(screens) < m + 12:   # (room to find the press's quiet second)
                        screens, events, _, died = run(image, base, m + 34, step)
                    break
            if m is None:
                last = max(screens, default=None)
                return name, f'step {i} ({pid} {marker!r}) never up by {end} s; the last screen:\n' \
                    + ''.join(ln for ln in (screens.get(last) or '').splitlines(True) if ln.rstrip()[-1:] != '|')
            if ts and steps[i - 1][2]:          # what the walk's press before did within 1 s
                p, pm = ts[-1]['t'], steps[i - 1][1]
                if isinstance(marker, str) and marker in screens.get(p + 1, '') and marker not in screens.get(p - 1, ''):
                    ts[-1]['eff'] = ['to', marker]
                elif isinstance(pm, str) and pm not in screens.get(p + 1, pm):
                    ts[-1]['eff'] = ['gone']
                else:
                    ts[-1]['eff'] = ['late', marker, round(m - p + 2, 1)]
            # the press: the first second (odd, for the suites' 2 s looks) from 1 s after the
            # text, the text still up, with no sound or screen-off write from 0.5 s before to 1.6 s after; words
            # (a '!' or timed step) are sound: 0.5 s in. None found in 30 s: 3 s after
            if not isinstance(marker, str) or marker[0] == '!':
                t = m + 0.5
            else:
                grid = [m + 1 + k for k in range(31) if suite == 'deadtest' or (m + 1 + k) % 2 == 1]
                t = next((g for g in grid if g + 1.6 <= max(screens) and marker in screens.get(g, '')
                          and marker in screens.get(g - step, '')
                          and not _noise(g - 0.5, g + 1.6, events)), grid[1])
            ts.append({'t': t, 'up': m})
            m0 = m
        return name, ts

    with ThreadPoolExecutor(64) as pool:
        for name, ts in pool.map(one, names):
            if isinstance(ts, str):
                print(f'{name}: {ts}')
                T.pop(name, None)
            else:
                T[name] = ts
                print(f'{name}:', ' '.join(f'{s[0]}@{t["t"]:g}' + ('>' + t['eff'][0] if 'eff' in t else '')
                                           for s, t in zip(cfg[name][3], ts)))
            sys.stdout.flush()
    TIMEFILE.write_text(json.dumps({k: T[k] for k in sorted(T) if k in cfg}, indent=0) + '\n')


def prompts():
    """PROMPTS: each prompt with its walks and, where measured, its reach."""
    T, P = times(), {}
    for pid, (fns, exc) in _P.items():
        at = {k: i for k, w in WALKS.items() for i, s in reversed(list(enumerate(w[3]))) if s[0] == pid}
        P[pid] = Prompt(pid, tuple(at), {k: (merged(WALKS[k][2] + walked(WALKS[k][3], T[k], i, ())), T[k][i]['t'])
                                         for k, i in at.items() if len(T.get(k, ())) > i}, fns, exc)
    return P


PROMPTS = prompts()


def main():
    args = sys.argv[1:]
    jobs = 10
    if '--jobs' in args:
        i = args.index('--jobs')
        jobs = int(args[i + 1])
        del args[i:i + 2]
    if '--times' in args:
        return measure([a for a in args if a != '--times'], jobs)
    T = times()
    for pid, p in PROMPTS.items():
        print(f'{pid}: {" ".join(f"{f}={e}" for f, e in p.functions.items())}'
              + (f'  but {p.exceptions}' if p.exceptions else ''))
        print('   ', ' '.join(f'{k}@{p.reach[k][1]:g}' if k in p.reach else f'{k}@?' for k in p.images))
    missing = [n for n in configs() if n not in T]
    print(f'{len(missing)} runs with no times (no checks): {" ".join(missing)}')
    total = 0
    for suite in SUITE_STEP:
        c = checks(suite)
        kind = lambda n: ('held' if n.startswith('3w-held') else 'out' if n.startswith('3w-out') else
                          'noalias' if n.endswith('noalias') else 'chip out' if 'out' in n else 'way')
        by = {}
        for n in c:
            by[kind(n)] = by.get(kind(n), 0) + 1
        total += len(c)
        print(f'{suite}: {len(c)} checks:', ', '.join(f'{v} {k}' for k, v in sorted(by.items())))
    print(f'{total} checks')


if __name__ == '__main__':
    main()
