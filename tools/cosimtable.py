#!/usr/bin/env python3
"""cosimproof.py table: each row's run judged against its hardware result,
table.md written (and the rows' outputs copied beside it with --out DIR).

What a run must show for a hardware pass (the design's K2):
  - the firmware started the cartridge: the menu's commands end OPEN_ITEM,
    ACTIVATE (00 ... ff) and the Pico's read loop runs;
  - the bus sim's verdict PASS and sim.py's exit 0: outside the bus scan no
    read of the cartridge wrong, late or not driven, nothing driven out of
    turn, the engines' state right at the end;
  - a 'ras32' row: bank 3's RAM on (the bus sim's b3on line there), written
    and read back right: writes and reads right above 0, none wrong, late
    or not driven;
  - at most one poll of $D500 at the edge of the cart's answer let off (the
    bus sim's pollchange count, sim.py's d5edge);
  - the cartridge's own screen, as sim.py reads it at the end (lower case
    shows as ~):
      thecart   the test's rows with the type's number, "(N)", and its
                "I~~~~~~ B~~~:" (Initial Bank) row;
      bigrand   PASS 0001 or more (a whole pass done), ERRORS 0000, WRONG
                BANK 0000, BAD SUM 0000;
      diag      DEAD TEST -- PASS;
      game      it runs: PORTB written, its screens differ from one --snap
                to the next.
A hardware failure is REPRODUCED when the run shows it:
  "doesn't start"  the firmware starts the cartridge and serves every read
                   right (the bus sim's PASS), and the game's screen never
                   comes: ANTIC's DMA off, or one still screen with the 6502
                   in the OS ROM;
or it is EXPLAINED (WHY below, by row). A CONTROL row is a run made on
purpose with something changed; its cell says what it showed.
"""
import json
import re
import shutil
from pathlib import Path

import cosimproof as cp

WHY = {
    'sf2-xl': "Not reproduced, and why: on the 800XL sf2's text screens are read by ANTIC from the cartridge, "
              "straight from flash. Here ANTIC's address is on the bus at the 6502's time (140 ns into the "
              "cycle) and settles in one step, and every one of ANTIC's reads of the cartridge is right and "
              "in time. When ANTIC's address and the MMU's S4/S5 really come on the 800XL's bus is not known "
              "(the fork's sf2-800xl-findings.md, hypothesis 3): the co-sim clears the firmware's logic for "
              "the whole game (the loader's off/on pairs, the VBI's bank switches, ANTIC's fetches), and "
              "leaves the bus's analogue timing, which it does not model. The control row is the same run "
              "with ANTIC's address 220 ns in.",
    'sf2-xl-ads220': "The same run with ANTIC's address on the bus 220 ns into its cycles (the 6502's stay at "
                     "140 ns): the title and the game's own reads are as in the row above (the screens at 12 "
                     "and 16 s are the same), and from the first text screen on (18.12 s, after fire at 17 s) "
                     "ANTIC's bytes from the cartridge come 35 to 51 ns before the cycle's end, after the "
                     "70 ns point: late, ANTIC reads the empty bus, and that screen is spoilt (its display "
                     "list and rows are the cartridge's). So the fault is where the hardware has it if "
                     "ANTIC's address is that late on the 800XL; the run does not say that it is.",
}


def moving(d):
    scr = [s for _, s in d['snaps']] + ['\n'.join(d['screen'])]
    return len(set(scr)) > 1


def judge(row, d):
    """(verdict, what the co-sim showed, explanation)."""
    if d is None:
        return 'NOT RUN', '-', ''
    bad = []
    started = d['start'] is not None and d['cmds'][-1:] == ['ff'] and '00' in d['cmds']
    if not started:
        bad.append(f'the cartridge never started (commands end {" ".join(d["cmds"][-3:])})')
    if d['verdict'] != 'PASS' or d['exit'] != 0:
        bad.append(f'the bus sim {d["verdict"]}, sim.py exit {d["exit"]}')
    if d['wrong'] or d['late'] or d['nodrive']:
        bad.append(f'reads wrong {d["wrong"]}, late {d["late"]}, not driven {d["nodrive"]}')
    if row['machine'] == 'ras32':          # (the row's subject: bank 3's RAM came on and read back right)
        b3 = d.get('b3')
        if not b3 or b3[0] <= 0 or b3[1] <= 0 or b3[2] or b3[3] or b3[4]:
            bad.append("bank 3's RAM: " + ('the bus sim never turned it on' if not b3 else
                       f'{b3[0]} writes, reads right {b3[1]}, wrong {b3[2]}, late {b3[3]}, not driven {b3[4]}'))
    for k in ('pollchange', 'd5edge'):     # (one $D500 poll at the edge of the cart's answer let off, no more)
        if (d.get(k) or 0) > 1:
            bad.append(f'{d[k]} polls of $D500 at the edge of the answer ({k}): 1 at most')
    scr = '\n'.join(d['screen'])
    kind, show, hwpass = row['kind'], '', row['hw'].startswith('works')
    if kind == 'thecart':
        ok = f'({row["type"]})' in scr and re.search(r'I~+ B~+:\d', scr)
        show = 'its test screen' + ('' if ok else ' NOT shown')
        if not ok:
            bad.append("the test's screen is not there")
    elif kind == 'bigrand':
        m = re.search(r'PASS ([0-9A-F]{4})', scr)
        zero = all(re.search(p, scr) for p in (r'ERRORS 0000', r'WRONG BANK 0000', r'BAD SUM 0000'))
        show = f'PASS {m[1] if m else "?"}, counts {"0" if zero else "NOT 0"}'
        if not m or int(m[1], 16) < 1 or not zero:
            bad.append(f'BIGRAND\'s screen: {show}')
    elif kind == 'diag':
        ok = 'DEAD TEST -- PASS' in scr
        b3 = row['machine'] == 'ras32' and 'BANK 3 $8000-$9FFF  OK' in scr
        show = 'DEAD TEST -- PASS' + (", BANK 3 $8000-$9FFF OK (the cart's RAM)" if b3 else '') \
            if ok else 'no DEAD TEST -- PASS'
        if not ok:
            bad.append(show)
    else:
        dma_off = all('(ANTIC DMA off)' in s for _, s in d['snaps']) and '(ANTIC DMA off)' in scr and d['snaps']
        mv = moving(d)
        show = (f'ANTIC\'s DMA off at every look, PC ${d["pc"]}, PORTB ${d["portb"]}' if dma_off else
                f'its screens {"move" if mv else "stand still"}, PC ${d["pc"]}, PORTB ${d["portb"]}')
        if hwpass and (not mv or dma_off):
            bad.append('the game does not come up')
    co = (f'starts at {d["start"]:.2f} s; ' if d['start'] is not None else '') + show + \
        f'; reads right {d["right"]:,} (ANTIC\'s {d["antic"]:,}), wrong {d["wrong"]}, late {d["late"]}, ' \
        f'not driven {d["nodrive"]}; {d["switches"]:,} bank switches' + \
        (f'; bank 3\'s RAM: {d["b3"][0]:,} writes, reads right {d["b3"][1]:,}, wrong {d["b3"][2]}, late {d["b3"][3]}, '
         f'not driven {d["b3"][4]}' if d.get('b3') else '') + \
        (f'; {d["pollchange"]} poll of $D500 met the answer\'s edge (let off)' if d.get('pollchange') else '') + \
        f'; the bus sim {d["verdict"]}'
    if kind == 'control':
        return 'CONTROL', co, WHY.get(row['id'], '')
    if hwpass:
        return ('PASS' if not bad else 'FAIL'), co, '; '.join(bad)
    if row['hw'].startswith("doesn't start"):
        gone = kind == 'game' and (not moving(d) or '(ANTIC DMA off)' in scr)
        if started and not bad and gone:
            return 'REPRODUCED', co, WHY.get(row['id'], 'the cart serves the image right, and the game never '
                                             'shows its screen: it needs an XL/XE\'s RAM under the OS')
        return 'DIFFERS', co, '; '.join(bad) or 'the game comes up here'
    if row['id'] in WHY:
        return ('EXPLAINED' if not bad else 'DIFFERS'), co, WHY[row['id']] if not bad else '; '.join(bad)
    return '?', co, '; '.join(bad)


def main(a):
    rws = cp.loaded()
    out = Path(a.out) if a.out else None
    if out:
        (out / 'out').mkdir(parents=True, exist_ok=True)
    lines = ['| Row | Machine | Image (type) | Hardware (from) | Co-sim | Run (Atari s / wall s, machine) | Verdict | Explanation |',
             '|---|---|---|---|---|---|---|---|']
    tally = {}
    mach = {'ras': 'the 800, 48K', 'ras32': 'the 800, 32K: bank 3 on', 'xl': 'the 800XL'}
    for row in rws:
        text = cp.read_out(row['id'])
        d = cp.facts(text) if text else None
        v, co, why = judge(row, d)
        tally[v] = tally.get(v, 0) + 1
        host = re.match(r'# \S+ on (\S+):', text)[1] if text else '-'
        if out and text:
            shutil.copyfile(cp.WORK / 'out' / f'{row["id"]}.out', out / 'out' / f'{row["id"]}.out')
        lines.append(f'| `{row["id"]}` | {mach[row["machine"]]} | {Path(row["src"]).name} ({row["type"]}) | '
                     f'{row["hw"]} ({row["frm"]}) | {co} | '
                     f'{(format(d["atari"], ".2f") + " / " + format(d["wall"], ".0f") + ", " + host) if d else "-"} | '
                     f'**{v}** | {why} |')
    text = '\n'.join(lines) + '\n'
    summary = ', '.join(f'{n} {v}' for v, n in sorted(tally.items()))
    print(f'{len(rws)} rows: {summary}')
    if out:
        (out / 'table.md').write_text(f'{len(rws)} rows: {summary}\n\n' + text, encoding='utf-8')
        (out / 'rows.json').write_text(json.dumps(rws, indent=1))
    else:
        print(text)
    return 0
