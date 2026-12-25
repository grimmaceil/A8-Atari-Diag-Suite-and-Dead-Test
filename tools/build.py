#!/usr/bin/env python3
"""Build the diag tapes, the disks and the cartridge: assemble with MADS,
wrap as .cas (mkcas.py), .atr (mkatr.py: build_disk, build_diskset, and
build_bascrc for BASCRC's) and .car (mkcar.py, CAR8M), optionally deploy.
Also the ROM map, a cartridge of its own (build_rommap): built and
deployed, not a release file yet. First, the tone tables from
src/common/signals.txt (signals(): tools/mksignals.py), which also checks
G2, the dead test's tune positions and the guide's tables against it.

  python tools/build.py                 build everything into build/ and the release folders; no
                                        deploy (it prints "not deployed (python tools/build.py
                                        --deploy)")
  python tools/build.py --deploy        raise the build number (VERSION's third part, N), build,
                                        and copy the release files to the share; the known gaps
                                        (deadtest.py's KNOWN_GAPS) and "v0.16.N deployed" after.
                                        A build or deploy that fails puts the number back
  python tools/build.py --fault 2,5     also tapes with an injected fault
                                        (0 = low RAM, 4 = under the XL OS,
                                        5-8 = 130XE, 9 = loader area)
  python tools/build.py --fault 2,5,3   ... only every 3rd burn-in pass
  python tools/build.py --fast          skip the slow test patterns
  python tools/build.py --nodeploy      (taken, as before: a plain build never deploys)
  python tools/build.py --deployonly    copy the release files as built (by tools/bench.py --build,
                                        on the bench's hub) to the share, building nothing;
                                        refused (exit 2, nothing copied) where the share holds a
                                        file of this number with other bytes
  python tools/build.py --bumponly      raise the build number, building nothing (bench.py
                                        --build --deploy, before it builds on the hub)
  ATARI_DEPLOY_DIR=folder               a deploy copies there in place of the share (the
                                        checks: tools/buildtest.py)
  python tools/build.py --signals v16   v0.16's sounds back, every one kept in
                                        signals.txt's [alternates] (the closer
                                        0.6 s, 0.41 s after doom, the long pass
                                        beep, the chirp for "not complete")
  python tools/build.py --signal closer=v16
                                        one of them (repeatable); with either,
                                        the checks' expectations follow
                                        (build/signals.json)
"""
import argparse
import re
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import mkrows                       # noqa: E402  (the one page's table: rows.txt)
from mkcar import CODEMAX           # noqa: E402  (a dead bank's code: $A000-$BEFF)
MADS = ROOT / 'tools' / 'bin' / ('mads.exe' if os.name == 'nt' else 'mads')   # MADS 2.1.9: the release's own binary for the system
BUILD = ROOT / 'build'          # everything the assembler makes (not in git)
CASSETTES = ROOT / 'cassettes'  # the release tapes (in git): what users load
DISKS = ROOT / 'disks'          # the release disks (.atr, in git): the boot disk, the 16k memtest's, BASCRC's
DISKSET = ROOT / 'disk-set'     # the disk set (.atr, in git): the 8k tapes as disks
CARTS = ROOT / 'carts'          # the release cartridges (.bin, .car, .rom; in git)
SHARE = Path('//nas/share/ATARI800/_diag')   # the tapes, in the MiSTer Atari800 core's folder
DEPLOY = Path(os.environ.get('ATARI_DEPLOY_DIR') or SHARE)   # where a deploy copies (buildtest.py: scratch)
# The version: in every release file's name (diag-...-v0.16.1.cas) and at
# the right of every screen's title bar, so a file and what it shows can be
# matched. One digit before the point, one or two after (the release, v0.16),
# then the build number N, one or two digits after a second point (v0.16.N:
# the build-number design, 2026-12-12; the assembler's VPAT): it goes up by
# one with each deploy to the share. build/ keeps the plain names.
VERSION = '0.16.30'
VDEFS = dict(zip(('VMAJ', 'VMIN', 'VPAT'), VERSION.split('.')))
VERLINE = re.compile(rb"^VERSION = '(\d+)\.(\d+)\.(\d+)'", re.M)   # (--deploy rewrites it)


def set_version(v):
    """build.py's VERSION line made v (its line ending kept), and this run's
    VERSION and VDEFS with it."""
    global VERSION, VDEFS
    me = Path(__file__).resolve()
    b = me.read_bytes()
    m = VERLINE.search(b)
    if not m:
        sys.exit("build.py: its VERSION line isn't VERSION = 'a.b.n'")
    me.write_bytes(b[:m.start(1)] + v.encode() + b[m.end(3):])
    VERSION, VDEFS = v, dict(zip(('VMAJ', 'VMIN', 'VPAT'), v.split('.')))


def raised(v):
    """v with its build number one more: '0.16.1' -> '0.16.2'."""
    major, minor, n = v.split('.')
    if int(n) >= 99:
        sys.exit(f'build.py: v{v}: the build number is at most 99 (two digits on the title row)')
    return f'{major}.{minor}.{int(n) + 1}'

# Each tape: source dir, name, stages (first = boot), defines. A later stage
# is told where the boot stage keeps its BSS and where its own test area ends.
# The system tapes are one main.asm with the tests picked by WANT_* defines.
# The 8k and 16k sets share tape 1: its stage 2 (16K and up) relocates the
# RAM test to the RAM stage 1 sat in, and tests the XL/XE extras where it
# finds them. The one-load 16k and 32k+ RAM tapes are built by build_one16
# and build_one32.
# PART2 (the three-ways plan's Task 8; src/common/vars.asm's PARTS): an 8K
# tape whose tests 8K won't hold together with the start test (inset) and
# the three ways' reads (report.asm's rdfn): every 8K tape but the sound
# tape. It is in parts (build): a start part the OS boots
# (src/common/part1.asm: the boot, the start test, the block for low RAM,
# src/common/low.asm, with the next part's loader), then its program
# (stages[0] with PART2), loaded over the start part; diag-8k-01-ram's
# stage 2 is then its part 3. The tape's file holds them all; each later
# part is also a file of its own, -part2 (and -part3).
ALL7 = dict(WANT_ROM=1, WANT_KB=1, WANT_CON=1, WANT_JOY=1, WANT_PAD=1,
            WANT_POK=1, WANT_GTIA=1)
S8 = {'SETNO': 0}
# NEEDPG: the RAM a tape needs, in pages. Below it the tape halts at once
# (boot.asm): red border, the low tone on and off. Every tape runs on any
# machine with at least that much RAM, the bigger and newer ones included.
# The 8k set needs 8K, which every Atari has, so it has no check.
N16 = {'NEEDPG': '$40'}
# Test 1's second read of each ROM, on the tape and disk images it runs in:
# a CRC-8 riding the CRC32's read, then the CRC-8 alone (t_rom.asm's C8RIDE,
# 0.16's Task 5b), where it fits: each of them has room (twice_report
# prints their bytes free). Not the cartridge: its table CRC32 is the
# quicker way twice.
C8 = {'C8RIDE': 1}
# PASSES (the flow-first plan's Task 16, ruling R7): test 1 reads the OS
# chips STABN (16) times, each later read after its own counted wait and
# against the first (t_rom.asm), where it fits: the cartridge, the 16k
# system tape and the 32k+ tape. The 8K ROM tape (and its disk) and the boot
# disk's ROM piece have no room (15 and 0 bytes free): they read it twice,
# as before (twice_report prints which).
STAB = {'PASSES': 1}
# PIACHK (D3's FX9, plan call P13): the suite's PIA check (common/piachk.asm)
# just before its machine line (boot.asm, display.asm's detect, info.asm's
# FOUND: ? (PIA BAD)), test 1's port B as a live port (t_rom.asm) and the
# bank 4 test's (xlram.asm, stage2.asm's NOT CHECKED), where it fits: every
# image but those pia_report names (no room), which keep v0.16's way.
PIA = {'PIACHK': 1}
# BAREVC: an image with no room for the counted frame waits (D3's FX3:
# tape2's sweep; the system tests' vsync counts its frames everywhere since
# the flow-first plan's Task 19, and with no frame clock a frame the CPU
# counts, never a fail) keeps the old one, which never ends with VCOUNT
# stuck; frame_report prints which.
# (NOINOK, the flow-first plan's Task 19: an image or piece with no room
# for INOK's reads kept v0.16's raw ones. The last went in parts with the
# three-ways plan's Task 8, PART2, and the switch and those readers with
# them: every program reads by INOK.)
# NONOTE: an image with no room for the notice, "not complete" (long,
# short, long: defs.asm's NOTICE, its three kinds in report.asm's tone
# table: the signals' Task 13) keeps v0.16's start-up chirp there;
# note_report prints which. (The table's other new values, the closer's
# 1.2 s, the 1.4 s after doom and the pass beep, take no room: every image
# has them.)
# V16CODES: an image or piece with no room for the suite's codes as the
# signals' Task 16a plays them (report.asm's run: each fault an item with
# its own closer, at most four a round, counts in fours, the marker before
# test 1's and the chips') keeps v0.16's code for them, byte for byte, and
# its pass beeps straight; codes_report prints which (and signals.txt's
# images column says so).
# NOTICKS: an image with no room for the start-up chirp's three ticks on
# the console speaker (boot.asm: the signals' Task 16b, G7, 24 bytes)
# keeps v0.16's chirp, POKEY's alone; NOSPKERR: a boot disk piece with no
# room for its loader's low tone on the speaker (dload.asm's dl_in, 9
# bytes) keeps POKEY's alone there; speaker_report prints which (and
# signals.txt's images column, rows 1 and 12, says so). The typing's
# clicks and the too-little-RAM tone on the speaker fit every image that
# has them.
# NOPBCHK (the flow-first plan's Task 7): a boot disk piece with no room
# for its loader's port B check (dload.asm's dchain: PORTB $FF only where
# PORTB and PBCTL read differently, so A1 lost can't put the $FF in PBCTL,
# an interrupt enabled just before its cli; 8 bytes) keeps v0.16's PORTB
# $FF; pbchk_report prints which.
P2 = {'PART2': 1}
TAPES = [('tape1', 'diag-8k-01-ram', ['main.asm', 'stage2.asm'],   # (FOUND: main RAM; as before
          dict(P2, NORAMK=1, NOTICKS=1)),                 # it was in parts: no PIACHK, nor
                                                          # the chirp's ticks)
         ('system', 'diag-8k-02-rom', ['main.asm'],     # (as before: not the
          dict(P2, **S8, TAPENO=2, WANT_ROM=1, NOXLREPL=1, **C8,   # XL/XE replacements' names,
               V16CODES=1, NOTICKS=1)),                 # nor PIACHK, nor the new codes, nor
                                                        # the chirp's ticks)
         ('system', 'diag-8k-03-input', ['main.asm'],     # (as before: not
          dict(P2, **S8, TAPENO=3, WANT_KB=1, WANT_CON=1,   # PIACHK, nor the notice)
               NONOTE=1)),
         ('system', 'diag-8k-04-ports', ['main.asm'],
          dict(P2, **S8, **PIA, TAPENO=4, WANT_JOY=1, WANT_PAD=1)),
         ('system', 'diag-8k-05-sound', ['main.asm'], dict(S8, **PIA, TAPENO=5, WANT_POK=1)),
         ('system', 'diag-8k-06-video', ['main.asm'],     # (as before: no PIACHK)
          dict(P2, **S8, TAPENO=6, WANT_GTIA=1)),
         ('one16', 'diag-16k-01-ram', [], dict(N16, **PIA)),
         ('system', 'diag-16k-02-system', ['main.asm'],
          dict(ALL7, **N16, **C8, **STAB, **PIA, SETNO=1, TAPENO=2, MENU=1, BIGSTAGE=1)),
         ('system', 'diag-16k-03-hello', ['main.asm'],     # the sampled sound: too big
          dict(N16, **PIA, SETNO=1, TAPENO=3, WANT_POK=1, HELLO16=1, BIGSTAGE=1)),   # for 8K
         ('one32', 'diag-32k-xl-xe', [], {'NEEDPG': '$80', **PIA}),
         ('system', 'diag-controls', ['main.asm'],
          dict(N16, **PIA, SETNO=3, WANT_KB=1, WANT_JOY=1, WANT_PAD=1, BIGSTAGE=1)),
         ('tape2', 'diag-8k-memtest', ['main.asm'], {**P2, 'OWNTEST': 1, 'NOXL': 1, 'NORAMK': 1,
                                                  'NOFONT': 1,
                                                  'BAREVC': 1,     # (as before: no room; nor
                                                  'V16CODES': 1,   # PIACHK, nor the new codes,
                                                  'NOTICKS': 1}),  # nor the chirp's ticks)
         ('bounce', 'diag-16k-memtest', [], dict(N16, **PIA, BOUNCE=1, BIGSTAGE=1, OWNTEST=1))]
# The long memory test as the cartridge and the boot disk carry it (with
# CART: no NEEDPG, its own title bar), as diag-16k-memtest's defines. (Not
# PIACHK on the cartridge: its PIA-bad end, R72, is not the cartridge's
# long test's as built, and its sticks are trusted by its suite's status,
# hw.asm's INSTKP; the boot disk's has it. Its image is two banks since
# the three-ways plan's Task 6, so room is no longer why.)
MEMDEFS = dict(BOUNCE=1, BIGSTAGE=1, OWNTEST=1)
# The cartridge (mkcar.py, src/cart/romsum.asm): the tests run from ROM,
# one program to an 8K bank (build_car), and need 8K of RAM. Only the long
# memory test is copied to RAM, as it tests the RAM under the cartridge too.
CAR8M = 'diag-cart-8mbit'       # the 8 Mbit MaxFlash: a raw 1 MB .bin (and a .car)
CARMEMBK = 3                    # the memory test's image: from this bank on
CARDATAPG = 0x1F                # (mkcar.DATAPG)
HELLOADR = 0xB000               # the "hello" (15 pages) in a bank of its own: to its end
                                # ($BEFF; hellobk.asm, cart/hello.asm)
# The ROM map (src/rommap/, build_rommap): a cartridge of its own, built and
# deployed, but not a release file (not in carts/).
ROMMAP = 'diag-rommap'
PAGETAB = ROOT / 'src' / 'rommap' / 'pagetab.asm'     # its tables (rommap_tab)


def hello_pak():
    """The sampled "hello" packed for every format (cart/hello.asm's player
    unpacks it as it plays): build/hello-pak.bin from
    src/cart/audio/hello-15k.bin (tools/mkhello.py), whose samples, 0-30,
    each become a 4-bit step from the one before, the step + 8, two to a
    byte, high first. A step beyond -8..7 is cut there and made up on the
    next samples (35 of 7424 come out off, by at most 5). Steps of 0 pad it
    to whole pages. Half the size: 15 pages, not 29."""
    out = BUILD / 'hello-pak.bin'
    lev, nib = 0, []
    for s in (ROOT / 'src' / 'cart' / 'audio' / 'hello-15k.bin').read_bytes():
        step = max(-8, min(7, s - lev))
        lev += step
        nib.append(step + 8)
    nib += [8] * (-len(nib) % 512)
    out.write_bytes(bytes(nib[i] << 4 | nib[i + 1] for i in range(0, len(nib), 2)))
    return out


def fonts():
    """The suite's own font (tools/mkfont.py, src/deadtest/font.txt):
    build/dtfont.bin, characters 0-63 (the dead test's banks, the ROM map,
    the cartridge's long memory test), and build/sfont.bin, all 128 (the
    cartridge's bank 0 holds 0-63 and the others its system banks show)."""
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkfont.py'),
                    str(ROOT / 'src' / 'deadtest' / 'font.txt'), str(BUILD / 'dtfont.bin'),
                    str(BUILD / 'sfont.bin')], check=True)


def signals():
    """The signals (the signal grammar's G11): tools/mksignals.py makes,
    from src/common/signals.txt, build/signals.asm (the tone tables and the
    alternates' flags: defs.asm, the dead test's code.asm and page.asm and the
    standalone's main.asm include it) and
    build/signals.json (the checks' expectations: carttest.py's sig_notes),
    with the alternates SIGNAL_ARGS takes (main: --signals v16, --signal
    NAME=v16), and checks every code of the 8K standalone within its 31 tune
    positions and the parts' crumbs (none a status colour, none shared: the
    flow-first plan's Task 3); then, from the file as it is (the release's:
    no alternate),
    G2 (no two messages share a rhythm but the pairs its lists name) and
    the guide's tables (docs/USER-GUIDE.md, between their markers: the same
    text as the file makes). Any of them wrong stops the build (mksignals.py
    says why). Once a run: main() asks first, and mads() too, so a tool
    that assembles through this module (disktest.py) has them."""
    if SIGNALS_MADE:
        return
    BUILD.mkdir(exist_ok=True)
    tool = [sys.executable, str(ROOT / 'tools' / 'mksignals.py')]
    r = subprocess.run(tool + SIGNAL_ARGS + ['--asm', str(BUILD / 'signals.asm'),
                                             '--json', str(BUILD / 'signals.json'),
                                             '--positions', '--crumbs'],
                       capture_output=True, text=True)
    print(r.stdout + r.stderr, end='')
    if r.returncode:
        sys.exit('build.py: no tone tables (src/common/signals.txt: above)')
    r = subprocess.run(tool + ['--g2', '--guide', str(GUIDE), '--check'],
                       capture_output=True, text=True)
    out = (r.stdout + r.stderr).splitlines()
    print('\n'.join(out if r.returncode else [x for x in out if x.startswith(('G2:', 'the '))
                                               and 'PASS' in x]))
    if r.returncode:
        sys.exit('build.py: src/common/signals.txt: G2 or the guide\'s tables (above; '
                 'tools/mksignals.py --guide docs/USER-GUIDE.md --write makes the tables)')
    SIGNALS_MADE.append(True)


SIGNALS_MADE = []
SIGNAL_ARGS = []                # (main: --signals v16, --signal NAME=v16)
GUIDE = ROOT / 'docs' / 'USER-GUIDE.md'
ASSEMBLED = []                  # the stems mads() assembled into build/ (main writes
                                # build/assembled.txt: deadtest.py --static's tables)


def mads(src, asm, out, defines):
    signals()
    args = [str(MADS), asm, f'-o:{out}.bin', f'-l:{out}.lst', f'-t:{out}.lab']
    args += [f'-d:{k}={v}' for k, v in dict(VDEFS, **defines).items()]
    r = subprocess.run(args, cwd=ROOT / 'src' / src, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'{src}/{asm}:\n' + r.stdout + r.stderr)
    if Path(out).parent == BUILD:
        ASSEMBLED.append(Path(out).name)


# The alternates' rot check (src/common/signals.txt's [alternates]: v0.16's
# sounds kept, the design's "Keeping v0.16's sounds"): every build assembles
# the code that keeps v0.16's ways, with every alternate taken (SG_ALT:
# build/signals.asm's other half), into build/scratch/v16-<name>: the dead
# test's code bank (code.asm: its notes and strings as the alternates' shapes
# make them), the cartridge's bank 1 (the
# suite's table, NOTICE's chirp in partial, RPNOTE's, and rp_have's test for
# the chips, CHIPCK's) and its bank 0 (the RAM's report, RPRAM: grouping.v16's
# way into rp_grp for a RAM bank, rg_ram; the signals' Task 16b, from Task
# 16a's review). Not a second build: three programs;
# the 8K standalone takes its alternates (mksignals.py's STANDALONE) on
# every build anyway. A failure stops the build, as any assembly's does.
ROTTED = []


def rot(src, asm, name, defines):
    """One program of the rot check (above), assembled with SG_ALT."""
    (BUILD / 'scratch').mkdir(exist_ok=True)
    mads(src, asm, BUILD / 'scratch' / f'v16-{name}', dict(defines, SG_ALT=1))
    ROTTED.append(f'v16-{name}')


def rowproof():
    """build/rows.asm's blocks assembled as the banks will take them, into
    build/rowproof/ (not build/scratch, which the bench doesn't carry): row n's bank
    rows-<n>, a RAM row's rows-<n>p<part>; the rest -PAGE (op-rows-asm). And build/board.asm's
    for each screen of the suite alone, board-<screen>, and for all, board-ALL (op-board-asm)."""
    (BUILD / 'rowproof').mkdir(exist_ok=True)
    rows = mkrows.table()['rows']
    runs = {'rows-PAGE': {'ROWNAMES': 1, 'ROWVERD': 1}}
    for n in range(ROWN + 2):
        ram = n < ROWN and 'NORAM' in rows[n]['results']
        runs |= {f'rows-{n}' + f'p{p}' * ram: {'ROW': n, 'PART': p} for p in range(4 if ram else 1)}
    screens = [k for k in mkrows.table()['screens'] if k != 'DEAD']
    runs |= {f'board-{k}': {'BOARD': 1, f'IN_{k}': 1} for k in screens}
    runs['board-ALL'] = {'BOARD': 1} | {f'IN_{k}': 1 for k in screens}
    for name, d in runs.items():
        mads('deadtest', 'rowproof.asm', BUILD / 'rowproof' / name, d)
    print("the board's texts and tables (board.asm), bytes for each screen alone: " + ', '.join(
        f"{k} {(BUILD / 'rowproof' / f'board-{k}.bin').stat().st_size}" for k in screens))


def labels(path):
    lab = {}
    for line in open(path, encoding='latin-1'):
        p = line.split()
        if len(p) == 3 and len(p[1]) == 4:
            lab[p[2].upper()] = int(p[1], 16)
    return lab


def gen_shlib(lab_path):
    """The library's addresses for the later parts of a one-load image
    (src/common/lib.asm, SHLIB): every label in stage 1's table between
    LIBBEG and LIBEND, without the macro-made ones, as build/shlib.asm."""
    lab = labels(lab_path)
    lo, hi = lab['LIBBEG'], lab['LIBEND']
    names = [(n, a) for n, a in sorted(lab.items())   # (a branch label inside a
             if lo <= a < hi and '.' not in n          # routine, "mu_by", stays
             and not re.match(r'[A-Z]{2}\d?_', n)      # inside: another part may
             and n not in ('LIBBEG', 'LIBEND')]         # use the same name)
    (BUILD / 'shlib.asm').write_text(
        '; build.py: the library in stage 1 (src/common/lib.asm)\n'
        + ''.join(f'{n}\t= ${a:04X}\n' for n, a in names))
    return hi - lo


def low_block():
    """The 8K tapes' block for low RAM (src/common/low.asm: the next part's
    loader and the start test), which each start part has in its image: a
    tape's, build/low-tape.bin, and the disk set's copies', low-disk.bin."""
    mads('common', 'wrlow.asm', BUILD / 'wrlow-parts', {'WLPARTS': 1})   # (the wait for release's
    #   time-out in low RAM: the parts' BSS; the boot disk's: build_disk)
    mads('common', 'low.asm', BUILD / 'low-tape', {})
    mads('common', 'low.asm', BUILD / 'low-disk', {'DSKLD': 1})


def part1(name, defines, dskat=None):
    """An 8K tape's start part (src/common/part1.asm), with the tape's own
    defines: build/NAME.p1. dskat: the disk set's copy (DSKLD), build/
    NAME.d1, the sectors in front of it on its disk plus one (1; 5 behind a
    two-program boot), its sum put in. Needs low_block()."""
    d = {k: v for k, v in defines.items() if k != 'PART2'}
    if dskat is None:
        out = BUILD / f'{name}.p1'
    else:
        out, d = BUILD / f'{name}.d1', dict(d, DSKLD=1, DSKAT=dskat)
    mads('common', 'part1.asm', out, d)
    if dskat is not None:
        import mkatr
        mkatr.patch_piece(f'{out}.bin', f'{out}.lab')
    return out


def build(src, name, stages, defines, label):
    """A tape from src. With PART2 in its defines (TAPES: an 8K tape in
    parts): the start part, then its program (stages[0]: build/NAME, as a
    one-part tape's), then tape 1's stage 2, which is told where the
    program keeps its BSS and where its test area starts. Each later part
    checks its own sum (dload.asm's dsum), put in as a boot disk piece's.
    Without: one boot image."""
    out = BUILD / name
    mads(src, stages[0], out, defines)
    if 'PART2' not in defines:
        return wrap(out, label)
    import mkatr
    p1, s1, parts = part1(name, defines), labels(f'{out}.lab'), [out]
    for k, asm in enumerate(stages[1:], 2):
        d = dict(defines, S1BSS=f"${s1['BSS']:04X}", S1TSTART=f"${s1['TSTART']:02X}",
                 PREVBSS=f"${s1['BSS']:04X}")
        mads(src, asm, Path(f'{out}.s{k}'), d)
        parts.append(Path(f'{out}.s{k}'))
    for p in parts:
        mkatr.patch_piece(f'{p}.bin', f'{p}.lab')
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkcas.py'), f'{out}.cas',
                    '--boot', f'{p1}.bin', f'{p1}.lab',
                    *[x for p in parts for x in ('--next', f'{p}.bin')], '--name', label],
                   check=True)
    return [Path(f'{out}.cas')] + [Path(f'{out}-part{k}.cas')
                                   for k in range(2, len(parts) + 2)]


def build_bounce(name, defines, label, img=False):
    """The 16K+ burn-in: tape 2 with BOUNCE. Its relocation bitmap marks the
    bytes that hold its own page numbers: assembled at $0800 and at $0C00,
    those bytes differ by exactly 4 (4 pages, not 1: the screen block is
    found on a 1K boundary, so values made from it only move in steps of 4,
    which is why BOFF is a multiple of 4 too). BOFF, the distance to copy B, is a
    whole number of 1K blocks just past copy A's screen block. Checked: copy
    A patched by the bitmap must equal the stage assembled at B's address."""
    out = BUILD / name
    bmap = BUILD / 'bounce.bmap'
    tmp = Path(f'{out}.reloc')
    def asm(load, boff, path):
        mads('tape2', 'main.asm', path, dict(defines, BLOAD=f'${load:04X}', BOFF=f'${boff:02X}'))
        return Path(f'{path}.bin').read_bytes(), labels(f'{path}.lab')
    bmap.write_bytes(bytes(1))
    _, lab = asm(0x0800, 0x1C, out)
    nrel = lab['BMAP'] - 0x0800                  # bytes the bitmap covers
    bmap.write_bytes(bytes((nrel + 7) // 8))
    _, lab = asm(0x0800, 0x1C, out)
    boff = (lab['SCR1'] + 4 - 0x08 + 3) & ~3
    a0, lab = asm(0x0800, boff, out)
    a1, _ = asm(0x0C00, boff, tmp)
    assert lab['BMAP'] - 0x0800 == nrel and len(a0) == len(a1)
    bits = bytearray((nrel + 7) // 8)
    for i in range(nrel):
        d = (a1[i] - a0[i]) & 0xFF
        if d not in (0, 4):
            sys.exit(f'build_bounce: byte ${0x0800 + i:04X} moves by {d}, not 0 or 4')
        if d:
            bits[i >> 3] |= 1 << (i & 7)
    assert a0[nrel:] == a1[nrel:-2] + a0[-2:] or a0[nrel:-2] == a1[nrel:-2]
    bmap.write_bytes(bytes(bits))
    a0, lab = asm(0x0800, boff, out)             # the real one, with the bitmap
    for off in (boff, lab['BOFFXL']):            # both places copy B can go
        b0, _ = asm(0x0800 + off * 256, boff, tmp)   # as the assembler sees it
        patched = bytes((v + off) & 0xFF if bits[i >> 3] >> (i & 7) & 1 else v
                        for i, v in enumerate(a0[:nrel])) + a0[nrel:]
        if patched[:-2] != b0[:-2]:
            bad = next(i for i in range(len(b0) - 2) if patched[i] != b0[i])
            sys.exit(f'build_bounce: copy B ({off:#04x} pages up) differs at ${bad:04X}')
    print(f'{name}: copy A $0800-${lab["BSS"] - 1:04X}, copy B {boff:#04x} pages up, '
          f'{sum(bin(x).count("1") for x in bits)} relocated bytes')
    return wrap(out, label, img)


def build_one16(name, defines, label, disk=False):
    """The one-load 16k RAM tape: tape 1's stage 1 (ONE16) with stage 2
    inserted at PAYAT, built to run there. Stage 1's BSS and TSTART depend
    on stage 2's size, and stage 2 on those, but no size depends on an
    address: two rounds settle it."""
    out = BUILD / name
    s2, pay = Path(f'{out}.s2'), BUILD / 'payload16.bin'
    pay.write_bytes(bytes(0x1000))
    d1 = dict(defines, ONE16=1)
    mads('tape1', 'main.asm', out, d1)
    s1 = labels(f'{out}.lab')
    for _ in range(4):
        gen_shlib(f'{out}.lab')
        d2 = dict(defines, ONE16=1, S2AT=f"${s1['PAYAT']:04X}", S1AGAIN=f"${s1['AGAIN']:04X}",
                  S1BSS=f"${s1['BSS']:04X}", S1TSTART=f"${s1['TSTART']:02X}")
        mads('tape1', 'stage2.asm', s2, d2)
        pay.write_bytes(Path(f'{s2}.bin').read_bytes())
        mads('tape1', 'main.asm', out, d1)
        new = labels(f'{out}.lab')
        if all(new[k] == s1[k] for k in ('BSS', 'PAYAT', 'TSTART')):
            break
        s1 = new
    else:
        sys.exit('build_one16: did not settle')
    if disk:                        # a boot disk's piece: just the image
        return Path(f'{out}.bin')
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkcas.py'), f'{out}.cas',
                    '--boot', f'{out}.bin', f'{out}.lab', '--name', label], check=True)
    return [Path(f'{out}.cas')]


def build_one32(name, defines, label):
    """The one-load 32k+ tape: tape 1's stage 1 (ONE16, ONE32) with, at
    PAYAT, stage 2 and then the system tests (SYSAT), all three sharing
    stage 1's BSS page. No size depends on an address: a few rounds settle
    the addresses."""
    out = BUILD / name
    s2, sy, pay = Path(f'{out}.s2'), Path(f'{out}.sys'), BUILD / 'payload16.bin'
    pay.write_bytes(bytes(0x4000))
    d1 = dict(defines, ONE16=1, ONE32=1)
    mads('tape1', 'main.asm', out, d1)
    s1 = labels(f'{out}.lab')
    sysat = s1['PAYAT'] + 0x1200
    for _ in range(6):
        gen_shlib(f'{out}.lab')
        common = dict(S1BSS=f"${s1['BSS']:04X}", S1TSTART=f"${s1['TSTART']:02X}",
                      S1AGAIN=f"${s1['AGAIN']:04X}")
        d2 = dict(d1, S2AT=f"${s1['PAYAT']:04X}", SYS32=f'${sysat:04X}', **common)
        mads('tape1', 'stage2.asm', s2, d2)
        b2 = Path(f'{s2}.bin').read_bytes()
        sysat = s1['PAYAT'] + len(b2)
        d2['SYS32'] = f'${sysat:04X}'
        mads('tape1', 'stage2.asm', s2, d2)
        b2 = Path(f'{s2}.bin').read_bytes()
        dsy = dict(ALL7, **C8, **STAB, SETNO=4, MENU=1, CHAIN=1, SYSAT=f'${sysat:04X}',
                   SHAREBSS=f"${s1['BSS']:04X}", RAMAGAIN=f"${s1['AGAIN']:04X}",
                   SELFAT=f"${s1['PAYAT']:04X}",       # the ROM test's self-check:
                   SELFPG=(s1['IMGEND'] - s1['PAYAT']) // 256,  # stage 1's CRCAT on
                   **{k: 1 for k in ('CART', 'PIACHK') if k in defines})
        mads('system', 'main.asm', sy, dsy)
        pay.write_bytes(b2 + Path(f'{sy}.bin').read_bytes())
        mads('tape1', 'main.asm', out, d1)
        new = labels(f'{out}.lab')
        if all(new[k] == s1[k] for k in ('BSS', 'PAYAT', 'TSTART', 'IMGEND')):
            break
        s1 = new
    else:
        sys.exit('build_one32: did not settle')
    return wrap(out, label)


def build_car(fast):
    """The cartridge, the 8 Mbit MaxFlash (128 banks of 8K; its off switch
    is $D580, romsum.asm's CARTOFF): its three code banks, the memory
    test's image, the dead test's banks (build_dead: with the rows and
    the words), as the raw 1 MB image its flasher writes
    (returned), and beside it the .car (type 75: the same 1 MB after a
    header), for emulators, the MiSTer and the simulator; both are release
    files (R36).
    Bank 0, the RAM test: tape 1's stage 1 with stage 2 in the same image,
    as build_one16, but assembled for ROM at $A000. Banks 1 and 2: the
    system tests, each with the menu: test 1 in bank 1, 3-6 in bank 2
    (test 3 moved there in 0.16 to make room for test 1's double read and
    its skip: the coordinator's ruling R27). Test 7's bank (SYSCBK, a
    system bank with the menu too: the flow-first plan's Task 18 moved
    test 7 out of bank 2, which had no room for the tests' endings and
    NOT TESTED), the one after test 2's: mkcar.py
    --sysbank places it with its CRC32, xgobk's seventh entry goes there,
    and test 1's self-check reads it in the chips' bank's second slot
    (the chips' bank was read twice). Test 2's bank
    (KBBK, a system bank with the menu, as 1 and 2: D3's FX9 moved test 2
    there to make room in bank 1 for test 1's live-port checks), the first
    after the word banks. It holds the chip probes too (CHIPBK = KBBK:
    chipchk, D3's FX5, and its font at SFONT, system/main.asm's CHIPIN),
    which bank 0's stage 2 runs after its RAM test at CHIPAT, read from
    this bank's labels: so it is assembled first. (Ruling R58 moved
    chipchk out of bank 0 into a bank of its own, the bank-budget study's
    BB1 into test 2's.)
    The "hello" (hello_pak, played by bank 2's test 6) has a small bank of
    its own after the dead test's (HELLOBK: src/deadtest/hellobk.asm), from
    HELLOADR to its end. mkcar.py stops the build if the banks don't fit.
    Test 1's self-check (DEADCODE: t_rom.asm) runs from DEADBK to the last
    of the page's: every program bank of the dead test and the "hello"
    (the word banks after them are data, not counted), 0.23 s a
    bank.
    Since BB1 the chips' bank is test 2's (CHIPBK = KBBK): the self-check
    read that bank twice until Task 18, which reads test 7's bank (SYSCBK)
    in its second slot.
    The screens' font is the suite's own (fonts(); no OS ROM routine or
    font after the dead test, Mike 2026-11-27): in ROM, 1K-aligned, in a
    bank with 1K free for it (bank 0); else the copy bank 0 makes in RAM
    (the system banks); the long memory test's in its image (OWNFONT).
    Printed (font_report)."""
    f = {'FAST': 1} if fast else {}
    pre = 'cart8m'                  # (the code banks' names in build/)
    fonts()
    me = build_bounce('diag-memtest-cart', dict(MEMDEFS, CART=1, OWNFONT=1, **f),
                      '', img=True)     # (with INOK's reads, the three ways, since the
                                        # three-ways plan's Task 6: 35 pages, 4 more for its 1K
                                        # font's alignment, so two banks from CARMEMBK, and every
                                        # bank after them one further on, each by its label)
    mempg = -(-len(me[0].read_bytes()) // 256)
    deadbk = CARMEMBK + -(-mempg // CARDATAPG)   # the dead test: after the memory test
    hellobk = deadbk + 1                  # the "hello"
    rowsyms, rwbanks = row_layout(hellobk + 1)     # the row banks and their words
    kbbk = rowsyms['WORDB'] + len(rwbanks)         # test 2's bank (D3's FX9): after the words
    chipbk = kbbk                         # the chip probes: in test 2's bank (BB1)
    syscbk = kbbk + 1                     # test 7's bank (the flow-first plan's Task 18)
    for old in BUILD.glob(f'{pre}-chip.*'):      # (the chips' bank of its own before BB1:
        old.unlink()                             # no check reads an old one)
    hello = hello_pak()
    hellopg = len(hello.read_bytes()) // 256
    common = dict(f, **PIA, ROM=1, MENU=1, SETNO=0, TAPENO=0, MEMBK=CARMEMBK, MEMPG=mempg,
                  DATAPG=CARDATAPG, HELLOBK=hellobk, HELLOPG=hellopg,
                  HELLOADR=f'${HELLOADR:04X}',
                  CODEBK=3,                  # (the ROM test's self-check: banks 0-2,
                  DEADBK=deadbk,             # the dead test's program banks, to the
                  DEADCODE=rowsyms['WORDB'] - deadbk,    # last before the words: build_car's note),
                  CHIPBK=chipbk, KBBK=kbbk,  # the chips' bank (test 2's), test 2's
                  SYSCBK=syscbk)             # and test 7's (Task 18: xgobk; the self-check's second slot)
    mads('system', 'main.asm', BUILD / f'{pre}-syskb', dict(common, WANT_KB=1, CHIPIN=1))
    kb = labels(BUILD / f'{pre}-syskb.lab')    # (test 2's bank first: its chipchk's
    if kb.get('CHIPBANK') != chipbk:           # address, CHIPAT, for bank 0's stub)
        sys.exit(f"build_car: test 2's bank's CHIPBANK is {kb.get('CHIPBANK')}, not {chipbk}")
    out = BUILD / f'{pre}-ram'
    s2, pay = Path(f'{out}.s2'), BUILD / 'payload16.bin'
    pay.write_bytes(bytes(0x100))
    d1 = dict(f, **PIA, ONE16=1, ROM=1, SYSA=1, CHIPBK=chipbk, CHIPAT=f"${kb['CHIPCHK']:04X}",
              INBAT=f"${kb['INBOOT']:04X}",     # (its inboot: the boot's inputs, Task 17)
              WRAT=f"${kb['WAITREL']:04X}")     # (its waitrel: report.asm, ruling T9b-1)
    mads('tape1', 'main.asm', out, d1)
    s1 = labels(f'{out}.lab')
    for _ in range(4):
        gen_shlib(f'{out}.lab')
        d2 = dict(d1, S2AT=f"${s1['PAYAT']:04X}", S1AGAIN=f"${s1['AGAIN']:04X}",
                  S1BSS=f"${s1['BSS']:04X}", S1TSTART=f"${s1['TSTART']:02X}")
        mads('tape1', 'stage2.asm', s2, d2)
        pay.write_bytes(Path(f'{s2}.bin').read_bytes())
        mads('tape1', 'main.asm', out, d1)
        new = labels(f'{out}.lab')
        if new['PAYAT'] == s1['PAYAT']:
            break
        s1 = new
    else:
        sys.exit('build_car: did not settle')
    rot('tape1', 'main.asm', f'{pre}-ram', d1)     # (its stage 2 as built: only assembled)
    # (the long memory test's loader, HASLDR, in bank 1 since the flow-first
    # plan's Task 17: bank 2 had no room for the inputs' checks, INOK)
    mads('system', 'main.asm', BUILD / f'{pre}-sysa',
         dict(common, **STAB, WANT_ROM=1, OTHER=2, HASLDR=1))
    rot('system', 'main.asm', f'{pre}-sysa', dict(common, **STAB, WANT_ROM=1, OTHER=2, HASLDR=1))
    mads('system', 'main.asm', BUILD / f'{pre}-sysb',
         dict(common, WANT_CON=1, WANT_JOY=1, WANT_PAD=1, WANT_POK=1, OTHER=1))
    mads('system', 'main.asm', BUILD / f'{pre}-sysc', dict(common, WANT_GTIA=1))  # (test 7:
    # the flow-first plan's Task 18 moved it out of bank 2, which had no room for the
    # tests' endings and NOT TESTED; build_car's note)
    for k in ('ROMHAVE', 'RH_NP'):
        have = {b: labels(BUILD / f'{pre}-{b}.lab').get(k) for b in ('sysa', 'sysb', 'syskb', 'sysc')}
        if have['sysa'] is None or len(set(have.values())) != 1:
            sys.exit(f"build_car: test 1's {k} (t_rom.asm) is {have['sysa']} in bank 1, "
                     f"{have['sysb']} in bank 2, {have['syskb']} in test 2's and {have['sysc']} "
                     f"in test 7's (common.asm's own equate, for putpass and final): make them "
                     f"agree")
    car = BUILD / f'{CAR8M}.car'
    raw = BUILD / f'{CAR8M}.bin'
    dead = build_dead(fast, deadbk)
    keep = range(deadbk, kbbk)                 # (this build's dead banks)
    for old in BUILD.glob('dead[0-9]*.*'):     # a dead bank an older layout left in build/
        if old.stem[4:].isdigit() and int(old.stem[4:]) not in keep:     # (BB1 moved them:
            old.unlink()                       # sim.py --cpustop @label and the checks read
                                               # every dead<N>.lab there)
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkcar.py'), str(car),
                    *[x for b in ('ram', 'sysa', 'sysb')
                      for x in ('--bank', str(BUILD / f'{pre}-{b}.bin'))],
                    '--mem', *map(str, me),
                    *[x for d in dead for x in ('--deadbank', str(d))],
                    '--dead-at', str(deadbk),
                    '--kbbank', str(BUILD / f'{pre}-syskb.bin'), '--kb-at', str(kbbk),
                    '--sysbank', str(BUILD / f'{pre}-sysc.bin'), '--sys-at', str(syscbk),
                    '--raw8m', str(raw)],
                   check=True)
    font_report(pre, me[1], kbbk, syscbk)
    print(f'the "hello": {len(hello.read_bytes())} bytes in its bank ({hellobk}) at ${HELLOADR:04X}')
    return raw


def font_report(pre, memlab, kbbk, syscbk):
    """build_car's font, printed: bank 0's in its ROM (the room left before
    it), the system banks' copy in RAM (their room: no 1K), test 2's bank's
    (kbbk) at SFONT for its chip probes (the room left before it), the long
    memory test's in its image; test 7's bank (syscbk: the flow-first plan's
    Task 18) a system bank as 1 and 2."""
    import mkcar
    lab = labels(BUILD / f'{pre}-ram.lab')
    free = {b: mkcar.CODEMAX - (BUILD / f'{pre}-{b}.bin').stat().st_size
            for b in ('sysa', 'sysb', 'sysc')}
    mem = labels(memlab)
    kb = labels(BUILD / f'{pre}-syskb.lab')
    print(f"the suite's font: bank 0 in ROM at ${lab['SFONT']:04X} "
          f"({lab['SFONT'] - lab['CODEEND']} bytes to spare before it); banks 1-2, test 2's "
          f"({kbbk}) and test 7's ({syscbk}: the system tests) the copy in RAM bank 0 "
          f"makes at tomenu (banks 1-2 and test 7's have {free['sysa']}, {free['sysb']} and "
          f"{free['sysc']} bytes free: no 1K); test 2's bank a copy at "
          f"${kb['SFONT']:04X} for its chip probes ({kb['SFONT'] - kb['CHIPEND']} bytes to "
          f"spare before it); the long memory test in its image at ${mem['MFONT']:04X} (copy A)")


# A word bank's bytes (src/deadtest/wordbank.asm, speak.asm's macros): the header, sp_back and
# the entries' last jump (W_FIXED); a part's entry (WENTRY); a word's start on POKEY (WSTART); a
# page's two loops, POKEY's and the speaker's, each with its turn to the next page (WPAGE, NOTEK:
# its bytes, 256 or fewer in a word's first, come after the bank's code, once for
# both); a part's two ends (WNEXT, the longer, twice); and the least the code
# counts for (the pages start at $A000 + W_CODEMIN or later: wbank_asm).
# word_layout packs by these; the bank's own check (wordbank.asm) and
# mkcar.py's stop a bank that came out longer.
W_FIXED, W_ENTRY, W_START, W_LOOP, W_END, W_CODEMIN = 26, 15, 10, 366, 98, 256
W_HOLD = 0xF0                   # a hold in a word's bytes (speak.asm's WHOLD)
WORDDIR = ROOT / 'src' / 'deadtest' / 'words'


def word_names():
    """src/deadtest/words/words.txt's words, in its order."""
    return [ln.split(':')[0].strip() for ln in (WORDDIR / 'words.txt').read_text().splitlines()
            if ln.strip() and not ln.startswith('#')]


def word_holds(name):
    """Word name's file (src/deadtest/words/<name>.bin: tools/mkwords.py's
    bytes, two samples each, or a hold, W_HOLD and its count) read as the
    player reads it (speak.asm's WPAGE): the build stops if a hold is where
    the player can't play it: at a page's last byte (the pages counted from
    the file's end: its count would be the next page's first byte) or the
    file's; with a count of 0 (the player would hold 256 scan lines); right
    after a hold; and if
    the samples are not whole pages of 512 (a file from before the holds,
    or a cut one). Returns the file's size and its samples' count."""
    data = (WORDDIR / f'{name}.bin').read_bytes()
    i, held, samples = 0, False, 0
    while i < len(data):
        if data[i] != W_HOLD:
            i, held, samples = i + 1, False, samples + 2
            continue
        why = ("the file's last byte" if i + 1 == len(data) else
               "a page's last byte" if (len(data) - 1 - i) % 256 == 0 else
               'a count of 0' if not data[i + 1] else 'right after a hold' if held else None)
        if why:
            sys.exit(f'word_holds: {name}.bin: a hold (${W_HOLD:02X}) at byte {i}: {why} '
                     f'(tools/mkwords.py writes none there)')
        i, held, samples = i + 2, True, samples + data[i + 1]
    if samples % 512 or not samples:
        sys.exit(f'word_holds: {name}.bin: {samples} samples, not whole pages of 512 '
                 f'(tools/mkwords.py)')
    return len(data), samples


# The row banks (src/deadtest/row.asm; the one-page plan's Task 3): bank ROWB + n is
# row n's (rows.txt's order, so a word finds its way back by Y alone), after the
# "hello"; then two phrases said by the page (row.asm too: ROW 14 the good round's, 15 many
# faults'); the XL/XE's OS row's test (xosbank.asm: XOSBK); the RAM
# rows' test (ramrow.asm: RAMBK + n, n where the results are: bank 1, 2, 3, nowhere; and
# 4, to find that); the second to fourth part of each one's lines (row.asm with PART:
# ROWX, three a row); the page (page.asm: PAGEBK + n, one a store); the fault's code (code.asm:
# TONEBK); and the words, in banks of their own from WORDB on, entered by the word's number
# (speak.asm).
ROWN = 14
RAMN = 5
PAGEN = 3
RAMROWS = ('ZP', 'STACK', 'B1', 'B2', 'B3')


def row_layout(rowb):
    """(the symbols, the rows' word banks: word_layout's) with row 0 in bank rowb."""
    said = {w for r in mkrows.table()['rows'] for _, _, ws in r['results'].values() for w in ws} | {
        w for _, ws in mkrows.table()['verdicts'] for w in ws}
    ram = rowb + ROWN + 3       # (between them the two verdicts' phrases, then the XL/XE's OS row's
    page = ram + RAMN + 3 * len(RAMROWS)        # test, xosbank.asm)
    words = page + PAGEN + 1
    banks = word_layout(words, said)
    return {'ROWB': rowb, 'XOSBK': ram - 1, 'RAMBK': ram, 'ROWX': ram + RAMN, 'PAGEBK': page, 'TONEBK': words - 1,
            'WORDB': words, 'WORDN': len(banks)}, banks


def word_layout(first, said):
    """The words said (in word_names' order; src/deadtest/words/<name>.bin, tools/mkwords.py:
    stored with holds, word_holds) packed into the word banks, from bank
    first: one after another in the list's order, by bytes, each bank
    filled (a word that doesn't fit what is left of a bank goes on in the
    next, and in the one after: a long word is more than a bank). A word is
    cut into pages of 256 bytes from its END (each page a loop of its own
    in the player, speak.asm's WPAGE): its first page is the short one, and
    it goes on in the next bank only between two pages, so the pages are
    the same wherever the banks' ends fall (mkwords.py keeps a hold off a
    page's last byte). Returns the banks, each a list of parts in order, a part (name, its first
    byte in the file, its bytes, the bank it goes on in or None)."""
    banks, code, data = [[]], W_FIXED, 0
    for name in [n for n in word_names() if n in said]:
        size = word_holds(name)[0]
        pages = [size % 256 or 256] + [256] * ((size - 1) // 256)
        at = 0
        while at < len(pages):
            n, c, d = 0, code + W_ENTRY + (0 if at else W_START) + W_END, data
            while (at + n < len(pages)
                   and max(c + W_LOOP, W_CODEMIN) + d + pages[at + n] <= CODEMAX):
                n, c, d = n + 1, c + W_LOOP, d + pages[at + n]
            if not n:
                if not banks[-1]:
                    sys.exit(f'word_layout: no room for a page in a bank of {CODEMAX} bytes')
                banks.append([])
                code, data = W_FIXED, 0
                continue
            more = at + n < len(pages)
            banks[-1].append((name, sum(pages[:at]), sum(pages[at:at + n]),
                              first + len(banks) if more else None))
            code, data, at = c, d, at + n
            if more:
                banks.append([])
                code, data = W_FIXED, 0
    return banks


def wbank_asm(n, parts):
    """build/wbank.asm for word bank n (word_layout's parts): its entries
    (speak.asm's macros: the words' numbers, 0 one going on), then from WDATA
    its words' bytes, once for both passes. A part's pages: its first loop starts X
    at its start index, 256 less the short page's bytes (0: a whole page),
    from an address that much before the bytes;
    WDATA is at $A000 + W_CODEMIN or later, so that address is never below
    the cartridge (no RAM operand)."""
    words = word_names()
    out = [f'; made by build.py (wbank_asm): word bank {n}; do not edit',
           'wgo\n' + ''.join(f'\tWENTRY {0 if at else words.index(name) + 1},wp{i},ws{i}\n'
                             for i, (name, at, _, _) in enumerate(parts))
           + f'\tldx #{n + 1}\t\t; not here: the next word bank\n\tjmp XBANK']
    for i, (name, at, size, more) in enumerate(parts):
        start = -size % 256
        out.append(f'; {name}'
                   + (f', from its byte {at}' if at else '')
                   + (f'; it goes on in bank {more}' if more else ''))
        for e in (0, 1):
            out.append(f'w{"ps"[e]}{i}' + ('' if at or e else '\tWSTART\n')
                       + '\tNOTEK\n'.join(f'\tWPAGE wd{i}+{p * 256 - start},{0 if p else start},{e}\n'
                                          for p in range((size + start) // 256))
                       + (f'\tWNEXT {more}' if more else '\tjmp sp_back'))
    out.append(f'\t.if *<$A000+{W_CODEMIN}\n\torg $A000+{W_CODEMIN}\n\t.endif')
    out.append('WDATA')
    out += [f"wd{i}\tins 'words/{name}.bin',+{at},{size}"
            for i, (name, at, size, _) in enumerate(parts)]
    return '\n'.join(out) + '\n'


def build_dead(fast, deadbk):
    """The dead test, once per bank: build/dead<N>.bin for banks deadbk on, in order (returned):
    its start (start.asm), the "hello" (HELLOBK: hellobk.asm), then row_layout's: the rows, the
    RAM rows' test, the page and their words (wordbank.asm, each with its build/wbank.asm).
    build/ridbanks.asm names the banks."""
    syms, rwbanks = row_layout(deadbk + 2)
    (BUILD / 'ridbanks.asm').write_text(
        '; made by build.py (build_dead): the banks; do not edit\n'
        + ''.join(f'{k}\t= {v}\n' for k, v in syms.items()), encoding='latin-1')
    outs = []
    for n, src, d in ((deadbk, 'start.asm', {}), (deadbk + 1, 'hellobk.asm', {'HELLOADR': f'${HELLOADR:04X}'})):
        mads('deadtest', src, BUILD / f'dead{n}', d)
        outs.append(BUILD / f'dead{n}.bin')
    print(f"the dead test's start ({deadbk}): {CODEMAX - outs[0].stat().st_size} bytes free")
    room = []
    for r in range(ROWN + 2):      # (14 and 15: the good round's phrase, and many faults')
        n = syms['ROWB'] + r
        mads('deadtest', 'row.asm', BUILD / f'dead{n}',
             {'ROW': r, 'PART': 0, 'ROWN': ROWN, 'DEADBK': deadbk})
        outs.append(BUILD / f'dead{n}.bin')
        room.append(labels(BUILD / f'dead{n}.lab'))
    mads('deadtest', 'xosbank.asm', BUILD / f"dead{syms['XOSBK']}", {})
    outs.append(BUILD / f"dead{syms['XOSBK']}.bin")
    print(f"the XL/XE's OS row's test ({syms['XOSBK']}): {CODEMAX - outs[-1].stat().st_size} bytes free")
    for s in range(RAMN):
        mads('deadtest', 'ramrow.asm', BUILD / f"dead{syms['RAMBK'] + s}", {'STORE': s})
        outs.append(BUILD / f"dead{syms['RAMBK'] + s}.bin")
    print("the RAM rows' test (" + f"{syms['RAMBK']}-{syms['RAMBK'] + RAMN - 1}), bytes free: "
          + ', '.join(str(CODEMAX - p.stat().st_size) for p in outs[-RAMN:]))
    for i, sym in enumerate(RAMROWS):
        for p in (1, 2, 3):
            n = syms['ROWX'] + 3 * i + p - 1
            mads('deadtest', 'row.asm', BUILD / f'dead{n}',
                 {'ROW': [r['sym'] for r in mkrows.table()['rows']].index(sym), 'PART': p, 'ROWN': ROWN,
                  'DEADBK': deadbk})
            outs.append(BUILD / f'dead{n}.bin')
    for s in range(PAGEN):
        mads('deadtest', 'page.asm', BUILD / f"dead{syms['PAGEBK'] + s}", {"STORE": s, "DEADBK": deadbk, "HOLDN": 110, "HOLDP": 80})
        outs.append(BUILD / f"dead{syms['PAGEBK'] + s}.bin")
    print(f"the page's banks ({syms['PAGEBK']}-{syms['PAGEBK'] + PAGEN - 1}): {CODEMAX - outs[-1].stat().st_size} bytes free")
    mads('deadtest', 'code.asm', BUILD / f"dead{syms['TONEBK']}", {'DEADBK': deadbk})
    outs.append(BUILD / f"dead{syms['TONEBK']}.bin")
    print(f"the fault's code ({syms['TONEBK']}): {CODEMAX - outs[-1].stat().st_size} bytes free")
    rot('deadtest', 'code.asm', 'dead-code', {'DEADBK': deadbk})
    print('the row banks (' + f"{syms['ROWB']}-{syms['ROWB'] + ROWN - 1}), bytes free before the font: "
          + ', '.join(f"{sym} {0xBC00 - lab['R_END']}" for sym, lab in
                      zip([r['sym'] for r in mkrows.table()['rows']], room))
          + f"; their words in {len(rwbanks)} banks from {syms['WORDB']}")
    for n, parts in enumerate(rwbanks, syms['WORDB']):
        (BUILD / 'wbank.asm').write_text(wbank_asm(n, parts), encoding='latin-1')
        mads('deadtest', 'wordbank.asm', BUILD / f'dead{n}', {'ROWB': syms['ROWB']})
        outs.append(BUILD / f'dead{n}.bin')
    held = {name: word_holds(name) for parts in rwbanks for name, *_ in parts}
    print(f"the words: {len(held)}, {sum(s for _, s in held.values())} samples in "
          f"{sum(b for b, _ in held.values())} bytes (stored with holds); bytes free in their banks: "
          + ', '.join(str(CODEMAX - p.stat().st_size) for p in outs[-len(rwbanks):])
          + f"; after them test 2's bank, test 7's and {mkcar_banks() - n - 3} free")
    return outs


def mkcar_banks():
    """The 8 Mbit cartridge's banks (mkcar.py's NBANKS8M)."""
    sys.path.insert(0, str(ROOT / 'tools'))
    import mkcar
    return mkcar.NBANKS8M


def build_deadstd(fast):
    """The standalone dead test (src/deadtest/main.asm): build/diag-deadtest.car (type 1) and .rom."""
    car, rom, out = BUILD / 'diag-deadtest.car', BUILD / 'diag-deadtest.rom', BUILD / 'deadstd'
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkdtext.py'),
                    str(ROOT / 'src' / 'deadtest' / 'text.txt'), str(BUILD / 'dtextstd.asm')], check=True)
    mads('deadtest', 'main.asm', out, {'FAST': 1} if fast else {})
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkcar.py'), str(car),
                    '--std8k', str(rom), '--deadbank', f'{out}.bin'], check=True)
    return [car, rom]


def crc16_table():
    t = []
    for i in range(256):
        c = i << 8
        for _ in range(8):
            c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
        t.append(c)
    return t


CRC16 = crc16_table()


def crc16(data):
    """CRC-16/CCITT-FALSE (polynomial $1021, from $FFFF, not reflected; check
    $29B1): the ROM map's checksum of a page (src/rommap/main.asm's chunk:
    crc = crc << 8 EOR table[crc >> 8 EOR byte])."""
    c = 0xFFFF
    for b in data:
        c = (c << 8 & 0xFFFF) ^ CRC16[c >> 8 ^ b]
    return c


assert crc16(b'123456789') == 0x29B1


def rommap_tab():
    """src/rommap/pagetab.asm, the ROM map's tables, from mkromid.load()'s
    ROMs (src/common/roms.txt, with the dumps): every chip that can be read
    at $C000-$FFFF, each 400/800 socket's (mkromid.socket: D8, E0, F0, the
    Atari chips first), then each XL/XE image (one 16K chip, all 64 pages),
    in that order (on a tie the map takes the first); per chip its socket's
    high byte (0: an XL/XE image), its pages, where they start in etab and
    its name (mkromid's screen name); etab: every chip's pages in order, a
    page's CRC-16 (crc16) each, low byte first; and the CRC-16 table.
    BASIC isn't read there: not in it. Committed, as mkromid's tables are,
    so a build needs the dumps only to make it again: without them (the
    share offline) the committed file is used."""
    import mkromid
    if not mkromid.SYSROMS.is_dir():
        print(f'rommap_tab: no {mkromid.SYSROMS}: {PAGETAB.name} as committed')
        return
    roms = mkromid.load()
    chips = [(int(s, 16), c.rom.screen, c.data) for s in ('D8', 'E0', 'F0')
             for c in mkromid.socket(roms, s)]
    chips += [(0, r.screen, r.data) for r in roms if r.fit == 'xl']
    rows = lambda vals: [f'\tdta {",".join(vals[i:i + 16])}' for i in range(0, len(vals), 16)]
    hexs = lambda vals: [f'${v:02X}' for v in vals]
    L = ["; made by tools/build.py (rommap_tab) from mkromid.load()'s ROMs: do not edit",
         '; The ROM map\'s tables (src/rommap/main.asm includes them), from',
         '; src/common/roms.txt: every chip that can be read at $C000-$FFFF, each',
         "; 400/800 socket's (the Atari chips first), then each XL/XE image (one",
         '; 16K chip), in the order the map prefers them on a tie.',
         ';   t16l, t16h  the CRC-16 table (polynomial $1021), low and high bytes',
         ";   etab        every chip's pages in order: a page's CRC-16 (from $FFFF)",
         ';               each, low byte first; etabend after the last',
         ";   c_sock      each chip's socket's high byte ($D8, $E0, $F0; 0: an XL/XE image)",
         ';   c_n         its pages',
         ';   c_ptrl/h    where they start in etab',
         ';   c_naml/h    its name: a length, then the characters (internal codes)',
         f'NCHIP\t= {len(chips)}',
         '\t.align $100',
         't16l']
    L += rows(hexs([v & 0xFF for v in CRC16]))
    L.append('t16h')
    L += rows(hexs([v >> 8 for v in CRC16]))
    L.append('etab')
    base = []
    for k, (sock, name, data) in enumerate(chips):
        base.append(sum(len(d) // 256 for _, _, d in chips[:k]))
        L.append(f'; {k}: {f"${sock:02X}00 chip " if sock else "XL/XE "}{name}, '
                 f'{len(data) // 256} pages')
        crcs = [crc16(data[p:p + 256]) for p in range(0, len(data), 256)]
        L += rows([f'${c & 0xFF:02X},${c >> 8:02X}' for c in crcs])
    L.append('etabend')
    names = list(dict.fromkeys(name for _, name, _ in chips))
    L += ['c_sock'] + rows(hexs([s for s, _, _ in chips]))
    L += ['c_n'] + rows([str(len(d) // 256) for _, _, d in chips])
    L += ['c_ptrl'] + rows([f'<[etab+{2 * b}]' for b in base])
    L += ['c_ptrh'] + rows([f'>[etab+{2 * b}]' for b in base])
    L += ['c_naml'] + rows([f'<rn_{names.index(n)}' for _, n, _ in chips])
    L += ['c_namh'] + rows([f'>rn_{names.index(n)}' for _, n, _ in chips])
    for i, n in enumerate(names):
        L.append(f'rn_{i}\tdta {len(n)},' + ','.join(f'${ord(ch) - 0x20:02X}' for ch in n)
                 + f'\t; {n}')
    text = '\n'.join(L) + '\n'
    new = text.encode()                 # (LF, as git keeps it)
    if not PAGETAB.exists() or PAGETAB.read_bytes().replace(b'\r\n', b'\n') != new:
        PAGETAB.write_bytes(new)
        print(f'rommap_tab: {PAGETAB} written ({len(chips)} chips)')


def build_rommap():
    """The ROM map (src/rommap/main.asm, its tables rommap_tab's, the dead
    test's font): build/diag-rommap.rom, the 8K as it is ($A000-$BFFF, its
    diag header at $BFFA), build/diag-rommap.car (type 1, standard 8K) and
    build/diag-rommap-8mbit.bin (the 8 Mbit MaxFlash's raw 1 MB: the 8K in
    every one of its 128 banks, so it starts whether the cartridge powers
    up in bank 0 or, as older ones do, in bank 127; it never switches
    banks)."""
    rommap_tab()
    fonts()
    out = BUILD / 'rommap'
    mads('rommap', 'main.asm', out, {})
    rom = Path(f'{out}.bin').read_bytes()
    if len(rom) != 0x2000:
        sys.exit(f'build_rommap: {len(rom)} bytes, not 8K')
    paths = [BUILD / f'{ROMMAP}.car', BUILD / f'{ROMMAP}.rom', BUILD / f'{ROMMAP}-8mbit.bin']
    paths[0].write_bytes(b'CART' + (1).to_bytes(4, 'big') + (sum(rom) & 0xFFFFFFFF).to_bytes(4, 'big')
                         + bytes(4) + rom)
    paths[1].write_bytes(rom)
    paths[2].write_bytes(rom * 128)
    raw = paths[2].read_bytes()
    assert raw[0xFE000 + 0x1FFA:] == raw[0x1FFA:0x2000] == rom[0x1FFA:], \
        'build_rommap: bank 127 must start as bank 0 does (its header and vectors)'
    lab = labels(f'{out}.lab')
    print(f'{paths[0]}: the ROM map, code and tables $A000-${lab["ROMEND"] - 1:04X}, '
          f'the font at ${lab["FONTROM"]:04X}')
    return paths


def build_disk(fast, out=None):
    """The boot disk (Atari-diag-boot-disk-scope.md): every piece built, laid
    out (build/disktab.asm, which every piece includes: its size is fixed,
    so a second round settles it), summed, and written as an .atr."""
    import mkatr
    out = out or BUILD / ('diag-disk-fast.atr' if fast else 'diag-disk.atr')
    f = {'FAST': 1} if fast else {}
    hello = hello_pak()
    sysd = dict(f, **PIA, DISK=1, MENU=1, SETNO=0, TAPENO=0,
                HELLOPG=len(hello.read_bytes()) // 256)
    def system(name, **want):
        mads('system', 'main.asm', BUILD / f'disk-{name.lower()}', dict(sysd, **want))
        return BUILD / f'disk-{name.lower()}.bin'
    def pieces():
        # RAM8, the 8K machine's RAM piece, in two (the three-ways plan's Task 7: one had
        # no room for the start test, inset, and the three ways' reads): RAM8 the boot and
        # the tests (tape1/main.asm's R8TEST; no PIACHK, nor the new codes for its own
        # bad load: no room, 17 bytes free), which loads SUM8, its summary (the results
        # screen, the RAM's code, the wait by the three ways, the hand-over to MENU; R8TOP:
        # RAM8's TSTART, for the summary's OWN RAM line)
        mads('tape1', 'main.asm', BUILD / 'disk-ram8', dict(f, DISK=1, NORAMK=1, V16CODES=1))
        mads('tape1', 'main.asm', BUILD / 'disk-sum8',
             dict(f, DISK=1, SUM8=1, R8TOP=labels(BUILD / 'disk-ram8.lab')['TSTART']))
        return {'RAM8': BUILD / 'disk-ram8.bin', 'SUM8': BUILD / 'disk-sum8.bin',
                'RAM16': build_one16('disk-ram16', dict(f, **PIA, DISK=1), '',
                                     disk=True),
                'MENU': system('MENU', MENUPC=1),
                'ROM': system('ROM', WANT_ROM=1, NOXLREPL=1, **C8,   # (T1OUT: test 1's result
                              T1OUT=1),                 # is CONSOLE's, T1RES, the three-ways
                                                        # plan's Task 7: with it here the piece
                                                        # had no room for INOK's reads, 173
                                                        # bytes for 65, and a key held from
                                                        # switch-on stopped the disk at test
                                                        # 1's result. So it has the room for
                                                        # what it lacked: its loader's low
                                                        # tone on the speaker and port B
                                                        # check, test 1's crumb. NOXLREPL: no
                                                        # XL/XE replacements' names, as the
                                                        # RESULTS piece, which has no room
                                                        # for them: the same name numbers)
                'RESULTS': system('RESULTS', RESPC=1, NOXLREPL=1),  # (test 1's name
                                                        # numbers: the ROM piece's)
                'INPUT': system('INPUT', WANT_KB=1),
                'CONSOLE': system('CONSOLE', WANT_CON=1, T1RES=1),  # (test 3: out of INPUT,
                                                        # the flow-first plan's Task 19: its
                                                        # INOK reads with test 2 took 142
                                                        # bytes more than it had; and test
                                                        # 1's result, with the new codes)
                'PORTS': system('PORTS', WANT_JOY=1, WANT_PAD=1),
                'SOUND': system('SOUND', WANT_POK=1),
                'VIDEO': system('VIDEO', WANT_GTIA=1),
                'HELLO': hello,
                'MEM': build_bounce('disk-mem', dict(MEMDEFS, **PIA, CART=1, DISK=1, **f),
                                    '', img=True)[0]}
    tabf = BUILD / 'disktab.asm'
    tabf.write_text(mkatr.disktab(mkatr.layout({})))
    first = {n: b.read_bytes() for n, b in pieces().items()}
    tabf.write_text(mkatr.disktab(mkatr.layout(first)))
    bins = pieces()
    for n, b in bins.items():
        if len(b.read_bytes()) != len(first[n]):
            sys.exit(f'build_disk: {n} changed size with the real layout')
        if n != 'HELLO':
            mkatr.patch_piece(b, b.with_suffix('.lab'))
    t1_same(BUILD / 'disk-rom.lab', BUILD / 'disk-results.lab')
    t1_same(BUILD / 'disk-rom.lab', BUILD / 'disk-console.lab', T1RESULT)
    return make_disk(out, bins)


# test 1's symbols the boot disk's ROM piece and its RESULTS piece share
# (the ROM piece writes test 1's results in zero page, the RESULTS piece
# shows them on the results page: t_rom.asm, in both)
T1SHARED = ('OSCRC', 'OSID', 'BASID', 'ROMHAVE', 'ROM_REPL', 'RH_NJ', 'RH_NT', 'RH_SK', 'RN_UNST',
            'RH_NP', 'RN_PIA')


# ... and those its CONSOLE piece, which shows test 1's result (T1RES, system/common.asm:
# tresult and tline go by ROMHAVE's bits), shares with the ROM piece
T1RESULT = ('ROMHAVE', 'RH_NJ', 'RH_NT', 'RH_SK', 'RH_NP')


def t1_same(rom, res, shared=T1SHARED):
    """build_disk's guard: test 1's shared symbols (T1SHARED; T1RESULT) are
    the same in the ROM piece's labels as in the RESULTS piece's (the
    CONSOLE piece's), so the two can't drift apart (a stop, not a
    warning)."""
    a, b = labels(rom), labels(res)
    bad = [f'{k} ${a.get(k, -1):04X} / ${b.get(k, -1):04X}' for k in shared
           if k not in a or a.get(k) != b.get(k)]
    if bad:
        sys.exit(f"build_disk: test 1's symbols differ in {Path(rom).stem} and "
                 f"{Path(res).stem}: " + ', '.join(bad))


# Each image test 1 runs in (build/'s name: what twice_report calls it) and
# the last IMGEND it may have, where it has one (the bytes past its code up
# to there, less its tail, the sum and CRCFIX, are its room: t1_room). A
# tape's screen block must fit above it (display.asm: SCR1, 4 pages, under
# 8K, 16K, 32K), so its image ends by $1AFF on the 8K tape, $3AFF on the
# 16k system tape and $7BFF on the 32k+ tape; a boot disk's piece by $1BFF
# (system/main.asm's .error). The 32k+ tape's system tests (.sys) are the
# end of tape 1's image (build_one32): their end is its code's. The
# cartridge's bank has mkcar.py's CODEMAX.
T1IMGS = {'cart8m-sysa': ('the cartridge', None),
          'diag-8k-02-rom': ('diag-8k-02-rom (and its disk)', 0x1B00),
          'diag-16k-02-system': ('diag-16k-02-system', 0x3B00),
          'diag-32k-xl-xe.sys': ('diag-32k-xl-xe', 0x7C00),
          'disk-rom': ("the boot disk's ROM piece", 0x1C00)}
T1TAIL = {'diag-32k-xl-xe.sys': 'diag-32k-xl-xe'}   # (whose tail it is)


def t1_room(n):
    """The bytes free in test 1's image n (T1IMGS)."""
    import mkcar
    top = T1IMGS[n][1]
    if top is None:
        return mkcar.CODEMAX - (BUILD / f'{n}.bin').stat().st_size
    tail = labels(BUILD / f'{T1TAIL.get(n, n)}.lab')
    return top - (tail['IMGEND'] - tail['CKSUM']) - labels(BUILD / f'{n}.lab')['CODEEND']


def twice_report():
    """Which way each image's test 1 reads every ROM twice, printed, with
    its bytes free (t1_room): its CRC32 twice (t_rom.asm's C32TWICE) or,
    where it fits, a CRC-8 riding the CRC32's pass and one more pass of the
    CRC-8 alone (C8RIDE, Task 5b: the images build.py gives it; CRC8 is
    its label)."""
    way, n16 = {}, {}
    for n, (w, _) in T1IMGS.items():
        lab = labels(BUILD / f'{n}.lab')
        k = 'a CRC-8 riding the CRC32 (C8RIDE)' if 'CRC8' in lab else (
            'the CRC32 twice' if 'C32TWICE' in lab else 'ONCE (no C32TWICE: check t_rom.asm)')
        way.setdefault(k, []).append(f'{w} {t1_room(n)} free')
        n16.setdefault('STK' in lab, []).append(w)   # (STK: PASSES's pass, t_rom.asm)
    print("test 1 reads every ROM twice (bytes free): " + '; '.join(f'{k}: {", ".join(v)}'
                                                                  for k, v in way.items()))
    print(f"test 1 reads the OS chips 16 times (PASSES, the flow-first plan's Task 16): "
          f"{', '.join(n16.get(True, [])) or 'none'}; twice (no room): "
          f"{', '.join(n16.get(False, [])) or 'none'}")


def make_disk(out, bins):
    """The boot disk from finished pieces ({name: .bin}, tools/mkatr.py's
    PIECES names): their layout into build/disktab.asm, the boot (which
    includes it), then the .atr."""
    import mkatr
    pieces = {n: Path(b).read_bytes() for n, b in bins.items()}
    tab = mkatr.layout(pieces)
    (BUILD / 'disktab.asm').write_text(mkatr.disktab(tab))
    mads('common', 'wrlow.asm', BUILD / 'wrlow-disk', {})   # (wrdrop.asm in low RAM, the pieces' BSS)
    mads('disk', 'boot.asm', BUILD / 'disk-boot', {})
    mkatr.atr(out, (BUILD / 'disk-boot.bin').read_bytes(), pieces, tab)
    return Path(out)


def build_diskset(fast):
    """The disk set (disk-set/): the 8k tapes as disks, for when the boot
    disk can't help (its menu and loader need more of the machine). Each
    disk is named as its tape and holds the tape's own program, byte for
    byte (a tape in parts: its later parts, build/'s; else mkatr.cas_image),
    so its title bar and its NEXT line name the disk to load next. The OS
    boots it from sector 1 as from tape:
      - a tape in parts (TAPES' PART2: every 8K tape but the sound tape):
        its start part built for the disk (part1's DSKLD: the block for low
        RAM reads sectors), then its later parts, sector after sector;
      - diag-8k-05-sound and diag-8k-memtest: a boot (src/disk/setboot.asm)
        that picks by the RAM: under 16K the tape's program (the memory
        test's: its start part, which loads the rest), 16K and up the sound
        test with the sampled "hello" (HELLO16: the recording in the image)
        or diag-16k-memtest's.
    Also the 16k memtest's own disk, for disks/. Needs the tapes built.
    Returns (the disk set, the 16k memtest disk)."""
    import mkatr
    tape = lambda n: mkatr.cas_image(BUILD / f'{n}.cas')
    f = {'FAST': 1} if fast else {}     # (as the tapes it goes with)
    defs = {n: dict(d, **f) for _, n, _, d in TAPES}

    def parts(n, dskat):                # a tape in parts, as its disk has it
        later = [BUILD / f'{n}.bin'] + sorted(BUILD.glob(f'{n}.s[0-9].bin'))
        return [Path(f'{part1(n, defs[n], dskat)}.bin').read_bytes(),
                *(p.read_bytes() for p in later)]
    out = []
    for n in ('diag-8k-01-ram', 'diag-8k-02-rom', 'diag-8k-03-input', 'diag-8k-04-ports',
              'diag-8k-06-video'):
        mkatr.plain(BUILD / f'{n}.atr', parts(n, 1))
        out.append(BUILD / f'{n}.atr')
    build('system', 'dset-sound16', ['main.asm'],
          dict(f, **N16, **PIA, SETNO=0, TAPENO=5, WANT_POK=1, HELLO16=1, BIGSTAGE=1), '')
    for n, small, big in (('diag-8k-05-sound', [tape('diag-8k-05-sound')], 'dset-sound16'),
                          ('diag-8k-memtest', parts('diag-8k-memtest', mkatr.FIRST),
                           'diag-16k-memtest')):
        imgs = [small, [tape(big)]]
        (BUILD / 'settab.asm').write_text(mkatr.settab(imgs))
        mads('disk', 'setboot.asm', BUILD / 'dset-boot', {})
        mkatr.choice(BUILD / f'{n}.atr', (BUILD / 'dset-boot.bin').read_bytes(), imgs)
        out.append(BUILD / f'{n}.atr')
    mkatr.plain(BUILD / 'diag-16k-memtest.atr', [tape('diag-16k-memtest')])
    return out, BUILD / 'diag-16k-memtest.atr'


def build_bascrc(lst):
    """BASCRC's disk (mkatr.dos2): it boots to the check in machine code
    (src/basic/bascrc.asm with BOOT), and holds it as a DOS file too, with
    the BASIC listing (lst, mkbasic.py's): BASCRC.XEX, for L from DOS 2,
    and BASCRC.LST, for ENTER "D:BASCRC.LST"."""
    import mkatr
    bx, bb = BUILD / 'diag-bascrc', BUILD / 'bascrc-boot'
    mads('basic', 'bascrc.asm', bx, {})
    mads('basic', 'bascrc.asm', bb, {'BOOT': 1})
    out = BUILD / 'diag-bascrc.atr'
    mkatr.dos2(out, Path(f'{bb}.bin').read_bytes(),
               [('BASCRC.XEX', Path(f'{bx}.bin').read_bytes()), ('BASCRC.LST', lst.read_bytes())])
    return out


def clock_report():
    """Which builds of the long memory test (src/tape2) keep their clock
    by polling VCOUNT (clkpoll: no NMI, no OS routine; the cartridge's must,
    as it runs with an OS chip out), printed: every one it fits in."""
    builds = {'diag-8k-memtest': 'the 8k tape', 'diag-16k-memtest': 'the 16k tape',
              'disk-mem': "the boot disk's", 'diag-memtest-cart': "the cartridge's"}
    polled = [w for n, w in builds.items() if 'CLKPOLL' in labels(BUILD / f'{n}.lab')]
    other = [w for n, w in builds.items() if w not in polled]
    print("the long memory test's clock, polled from VCOUNT (no NMI): " + ', '.join(polled)
          + (f'; by the OS\'s VBI: {", ".join(other)}' if other else ''))


# The images with a test that times by frames (2-5, and 6's sampled
# "hello"): build/'s name, and what frame_report calls it
FRAMEIMGS = {'diag-8k-03-input': 'diag-8k-03-input', 'diag-8k-04-ports': 'diag-8k-04-ports',
             'diag-16k-02-system': 'diag-16k-02-system', 'diag-16k-03-hello': 'diag-16k-03-hello',
             'diag-controls': 'diag-controls', 'diag-32k-xl-xe.sys': 'diag-32k-xl-xe',
             'dset-sound16': "the disk set's sound disk (16K)",
             'disk-input': "the boot disk's INPUT", 'disk-console': 'CONSOLE',
             'disk-ports': 'PORTS', 'disk-sound': 'SOUND',
             'cart8m-syskb': "the cartridge's test 2 bank", 'cart8m-sysb': 'bank 2'}


def frame_report():
    """D3's FX3 and the flow-first plan's Tasks 18-19, printed: every image
    with a test that times by frames (FRAMEIMGS) counts its frame waits
    and, with no frame clock (VCOUNT stuck, no ANTIC), counts a frame by the
    CPU (system/common.asm's vsync, VS_CPU): never a fail, never a wait for
    ever (until Task 19 a tape's or disk's test failed, NO FRAME CLOCK, and
    BAREVC's diag-8k-03-input waited for good). The long memory test's sweep
    (tape2) counts its waits but where TAPES gives BAREVC (no room). Stops
    the build if one of FRAMEIMGS lacks VS_CPU."""
    bare = [n for _, n, _, d in TAPES if d.get('BAREVC')]
    no = [w for n, w in FRAMEIMGS.items() if 'VS_CPU' not in labels(BUILD / f'{n}.lab')]
    if no:
        sys.exit(f"frame_report: no CPU-counted frame (vsync's VS_CPU) in {', '.join(no)}")
    print("the frame waits counted, with no frame clock a frame counted by the CPU, never a fail "
          "(D3's FX3; the flow-first plan's Tasks 18, 19): " + ', '.join(FRAMEIMGS.values())
          + "; the long memory test's sweep counted but in " + ' and '.join(bare)
          + ' (no room: the old wait, which never ends with VCOUNT stuck; and its disk)')


# The flow-first plan's Task 19: every image or piece with the reporter
# (CODEIMGS, report.asm's inputs: every wait reads through it), by build/'s
# name, reads by INOK (RDFN in its labels). Each sets INOK at its
# boot (the cartridge's test 2 bank's inboot; a tape's or disk's inset,
# display.asm: the boot disk's RAM pieces, RAM8 too since the three-ways
# plan's Task 7; an 8K tape in parts: its start part's and each later
# part's, LINSET in its block in low RAM) or takes it from the part that
# did (the 32k+ tape's system tests, the boot disk's other pieces).


def input_report():
    """The flow-first plan's Task 19, printed: the images and pieces that
    read each input only once its chip answered and drop a group held at
    the boot, whose tests say NOT TESTED with their part out and end by an
    input the fault leaves (INOK: report.asm's rdfn, RDFN in their labels;
    Tasks 17-18): all of them. And the boot disk's loader's dl_in (DLOK: a
    piece's retry reads by the start test's masks, vars.asm's DLOKK, DLOKC
    and DLOKS). Stops the build if an image has no rdfn, or a piece of the
    boot disk has that loader without DLOK."""
    have = []
    for n, w in CODEIMGS.items():
        lab = labels(BUILD / f'{n}.lab')
        if 'RDFN' not in lab and not (BUILD / f'{n}.s2.lab').exists():
            sys.exit(f'input_report: {n}: no rdfn (its inputs not read by INOK)')
        have.append(w)
        if ('DLOK' in lab) != ('DL_SRC' in lab):
            sys.exit(f"input_report: {n}: its loader has no DLOK")
    print("each input read only once its chip answered, a held one dropped (INOK: the flow-first "
          "plan's Tasks 17, 19): " + ', '.join(have) + "; in parts for it (PART2, the three-ways "
          "plan's Task 8, and their disks in the disk set): "
          + ', '.join(n for _, n, _, d in TAPES if 'PART2' in d))


# D3's FX9 (PIACHK, above): the images whose own boot (boot.asm) draws the
# machine line, by build/'s name, and what pia_report calls them. NOPIA:
# those with no room for it (their defines leave PIACHK out), which keep
# v0.16's way: the machine named by detect, and test 1 and the bank 4 test
# as before. deadtest.py --static's call-site rule reads both. PIAPARTS:
# the parts with no boot of their own that show the machine line or run
# test 1 (the cartridge's system banks, the 32k+ tape's system tests, the
# boot disk's pieces): each has PIACHK (their boot's PIABAD: FOUND: ? (PIA
# BAD), test 1's live-port checks).
PIABOOT = {'cart8m-ram': "the cartridge's bank 0 (its RAM test)",
           'diag-memtest-cart': "the cartridge's long memory test",
           'diag-8k-01-ram': 'diag-8k-01-ram (and its disk)',
           'diag-8k-02-rom': 'diag-8k-02-rom (and its disk)',
           'diag-8k-03-input': 'diag-8k-03-input (and its disk)',
           'diag-8k-04-ports': 'diag-8k-04-ports (and its disk)',
           'diag-8k-05-sound': 'diag-8k-05-sound (and its disk under 16K)',
           'dset-sound16': "the disk set's sound disk on 16K",
           'diag-8k-06-video': 'diag-8k-06-video (and its disk)',
           'diag-8k-memtest': 'diag-8k-memtest (and its disk under 16K)',
           'diag-16k-01-ram': 'diag-16k-01-ram', 'diag-16k-02-system': 'diag-16k-02-system',
           'diag-16k-03-hello': 'diag-16k-03-hello',
           'diag-16k-memtest': 'diag-16k-memtest (and its disks)',
           'diag-32k-xl-xe': 'diag-32k-xl-xe', 'diag-controls': 'diag-controls',
           'disk-ram8': "the boot disk's RAM8 (under 16K)", 'disk-ram16': "the boot disk's RAM16",
           'disk-mem': "the boot disk's long memory test"}
NOPIA = {'diag-memtest-cart', 'diag-8k-01-ram', 'diag-8k-02-rom', 'diag-8k-03-input',
         'diag-8k-06-video', 'diag-8k-memtest', 'disk-ram8'}
PIAPARTS = ('cart8m-sysa', 'cart8m-sysb', 'cart8m-syskb', 'cart8m-sysc', 'diag-32k-xl-xe.sys',
            'disk-menu', 'disk-rom', 'disk-results', 'disk-input', 'disk-console', 'disk-ports',
            'disk-sound', 'disk-video')


def pia_report():
    """D3's FX9, printed: the images whose boot checks the PIA before the
    machine line, and with it test 1's and the bank 4 test's live-port
    checks (PIACHK in their labels), and those that don't (no room:
    NOPIA). Stops the build if their builds and NOPIA disagree, or a part
    in PIAPARTS lacks it. (A .lab's second line is MADS's command line: its
    -d:PIACHK=1.)"""
    have = {n: ' -d:PIACHK=' in open(BUILD / f'{n}.lab', encoding='latin-1').read(4096)
            for n in (*PIABOOT, *PIAPARTS)}
    bad = [n for n in PIABOOT if have[n] == (n in NOPIA)] + [n for n in PIAPARTS if not have[n]]
    if bad:
        sys.exit(f"pia_report: PIACHK isn't as NOPIA says in {', '.join(bad)}")
    print('the PIA checked before the machine line, test 1 and bank 4 checking port B as a '
          'live port (FX9, PIACHK): ' + ', '.join(w for n, w in PIABOOT.items() if have[n])
          + ', and every system bank or piece they hand over to; not (no room, v0.16\'s way; '
          "the cartridge's long memory test: its sticks by its suite's status): "
          + ', '.join(w for n, w in PIABOOT.items() if not have[n]))


# The signals' Task 13: the images and pieces with a "not complete" result
# (system/common.asm's HASPART: partial; stage 2's RAMPIA: notdone), by
# build/'s name, and what note_report calls them. A one-load image's later
# parts (.s2, .sys: SHLIB) take its first part's tone table.
NOTEIMGS = {**{n: n for _, n, _, _ in TAPES}, 'dset-sound16': "the disk set's sound disk (16K)",
            'cart8m-ram': "the cartridge's bank 0", 'cart8m-sysa': "the cartridge's bank 1",
            'cart8m-sysb': 'bank 2', 'cart8m-syskb': "test 2's bank",
            'cart8m-sysc': "test 7's bank",
            'disk-ram16': "the boot disk's RAM16", 'disk-rom': 'ROM', 'disk-results': 'RESULTS',
            'disk-menu': 'MENU', 'disk-input': 'INPUT', 'disk-console': 'CONSOLE',
            'disk-ports': 'PORTS', 'disk-sound': 'SOUND', 'disk-video': 'VIDEO'}


def note_report():
    """The signals' Task 13, printed: the images whose "not complete"
    results (partial, notdone) play the notice (NOTICE: long, short, long;
    report.asm's RPNOTE puts its three kinds in the tone table), and those
    given NONOTE (TAPES: no room), which keep v0.16's start-up chirp (and
    their disks in the disk set: the same programs). Stops the build if an
    image has such a result and its table has neither (NOTICE would play
    past the table's end)."""
    def lab(f):                 # its labels, and NONOTE (a .lab's second line is
        return labels(f), ' -d:NONOTE=' in open(f, encoding='latin-1').read(4096)  # MADS's)
    have, chirp, bad, v16 = [], [], [], False
    for n, w in NOTEIMGS.items():
        top = lab(BUILD / f'{n}.lab')
        parts = [top] + [lab(f) for f in (BUILD / f'{n}.s2.lab', BUILD / f'{n}.sys.lab')
                         if f.exists()]
        for part in parts:
            if 'HASPART' in part[0] or 'RAMPIA' in part[0]:
                table, nonote = top if 'SHLIB' in part[0] else part
                v16 |= bool(part[0].get('SG_NOTCOMPLETE_V16'))    # (notcomplete.v16: NOTICE's
                where = (have if 'RPNOTE' in table                # chirp, no kinds)
                         else chirp if nonote or part[0].get('SG_NOTCOMPLETE_V16') else bad)
                if w not in where:
                    where.append(w)
    if bad:
        sys.exit(f'note_report: a "not complete" result with no notice in its tone table and '
                 f'no NONOTE: {", ".join(bad)}')
    if v16:
        print("\"not complete\" plays v0.16's start-up chirp (notcomplete.v16 taken): "
              + ', '.join(chirp))
        return
    print('"not complete" plays the notice (long, short, long): ' + ', '.join(have)
          + "; not (no room, v0.16's start-up chirp): " + ', '.join(chirp)
          + ' (and its disk in the disk set)')


# The signals' Task 16a: every image and piece with the reporter
# (report.asm), by build/'s name, and what codes_report calls them (each
# by its whole name: the three lists split them). A one-load image's later
# parts (SHLIB) take its first part's.
CODEIMGS = {**{n: n for _, n, _, _ in TAPES},
            'dset-sound16': "the disk set's sound disk (16K)",
            'cart8m-ram': "the cartridge's bank 0", 'cart8m-sysa': "the cartridge's bank 1",
            'cart8m-sysb': "the cartridge's bank 2", 'cart8m-syskb': "the cartridge's test 2 bank",
            'cart8m-sysc': "the cartridge's test 7 bank",
            'diag-memtest-cart': "the cartridge's long memory test",
            **{f'disk-{p.lower()}': f"the boot disk's {p}"
               for p in ('RAM8', 'SUM8', 'RAM16', 'ROM', 'RESULTS', 'MENU', 'INPUT', 'CONSOLE',
                         'PORTS', 'SOUND', 'VIDEO', 'MEM')}}


def codes_report():
    """The signals' Task 16a, printed: the images and pieces whose reporter
    plays the suite's codes as the design's rows 4, 20 and 26-31 have them
    (report.asm's run: each fault an item with its own closer, at most four
    a round, counts in fours, the marker before test 1's and the chips'),
    those given V16CODES (TAPES, build_disk: no room), which keep v0.16's,
    and those whose report no code can reach (RPDOOM: the doom alone)."""
    v16, doom, new = [], [], []
    for n, w in CODEIMGS.items():
        f = BUILD / f'{n}.lab'
        lab = labels(f)
        if ' -d:V16CODES=' in open(f, encoding='latin-1').read(4096):
            v16.append(w)
        elif 'RPDOOM' in lab:
            doom.append(w)
        elif 'RUN' in lab:
            new.append(w)
        else:
            sys.exit(f'codes_report: {n} has the reporter but none of its ways (no RUN, '
                     f'RPDOOM or V16CODES)')
    print("the suite's codes as signals.txt says them (report.asm's run: each fault an item, "
          "four a round, in fours, the marker, but where this build takes an alternate back): "
          + ', '.join(new) + "; the doom alone (no code reaches its report): " + ', '.join(doom)
          + "; v0.16's (no room): " + ', '.join(v16) + ' (and their disks in the disk set)')


# The signals' Task 16b: every image or piece with the start-up chirp
# (boot.asm) or the boot disk's loader (dload.asm), by build/'s name, and
# what speaker_report calls them
SPKIMGS = {**{n: n for _, n, _, _ in TAPES},
           'dset-sound16': "the disk set's sound disk (16K)",
           'cart8m-ram': "the cartridge's bank 0",
           'diag-memtest-cart': "the cartridge's long memory test",
           'disk-boot': "the boot disk's boot", 'dset-boot': "the disk set's boot",
           **{f'disk-{p.lower()}': f"the boot disk's {p}"
              for p in ('RAM8', 'SUM8', 'RAM16', 'MENU', 'ROM', 'RESULTS', 'INPUT', 'CONSOLE',
                        'PORTS', 'SOUND', 'VIDEO', 'MEM')}}


def pbchk_report():
    """The flow-first plan's Task 7, printed: the boot disk's pieces whose
    loader (dload.asm's dchain, DC_PB in their labels: not the boot's, which
    writes no port B) writes PORTB $FF only where PORTB and PBCTL read
    differently, and those given NOPBCHK (build_disk: no room), which keep
    v0.16's PORTB $FF."""
    new, old = [], []
    for n, w in SPKIMGS.items():
        for f in (BUILD / f'{n}.lab', BUILD / f'{n}.s2.lab'):     # (a one-load image's
            if not f.exists() or 'DC_PB' not in labels(f):        # stage 2: RAM16's loader)
                continue
            (old if ' -d:NOPBCHK=' in open(f, encoding='latin-1').read(4096) else new).append(w)
    print("the boot disk's loader writes port B only where it reads as a port (the flow-first "
          f"plan's Task 7): {', '.join(dict.fromkeys(new))}; not (no room, v0.16's PORTB $FF): "
          f"{', '.join(dict.fromkeys(old)) or 'none'}")


def speaker_report():
    """The signals' Task 16b, printed: the images and pieces that play the
    fixed signals POKEY played alone on the console speaker too (G7; the
    design's rows 1, 8, 11 and 12): the chirp's three ticks (boot.asm's
    ch_tick), the typing's clicks (report.asm's typing, where it is: every
    one has them), the too-little-RAM tone (rm_tone: every one), the
    boot disk's sector tone (dload.asm's dl_spk); and those given NOTICKS
    or NOSPKERR (TAPES, build_disk, build_diskset: no room), which keep
    v0.16's, POKEY's alone. Stops the build if an image has the chirp or
    the loader with neither its speaker's code nor the flag."""
    have = {"the chirp's ticks": ([], [], 'CH_STEP', 'CH_TICK', 'NOTICKS',
                                  ' (and their disks in the disk set)'),
            'the sector tone': ([], [], 'DL_ERR', 'DL_SPK', 'NOSPKERR', '')}
    bad = []
    for n, w in SPKIMGS.items():
        for f in (BUILD / f'{n}.lab', BUILD / f'{n}.s2.lab',      # (a one-load image's stage
                  BUILD / f'{n}.p1.lab'):                         # 2: RAM16's loader; an 8K
            if not f.exists():                                     # tape's start part: its
                continue                                           # chirp)
            lab = labels(f)
            head = open(f, encoding='latin-1').read(4096)
            for what, (new, old, mark, code, flag, _) in have.items():
                if mark not in lab:
                    continue
                if f' -d:{flag}=' in head:
                    old.append(w)
                elif code in lab:
                    new.append(w)
                else:
                    bad.append(f'{w} ({what})')
    if bad:
        sys.exit("speaker_report: the speaker's code missing with no flag: " + ', '.join(bad))
    print("the fixed signals on the console speaker too (G7): the typing's clicks and the "
          "too-little-RAM tone wherever they are; " + '; '.join(
              f"{what}: {', '.join(new)}; not (no room, v0.16's, POKEY's alone): "
              f"{', '.join(old) or 'none'}{also}"
              for what, (new, old, *_, also) in have.items()))


# The flow-first plan's Task 3: every image or piece with a suite test that
# paints its part's crumb, by build/'s name (CODEIMGS': the cartridge's chip
# probes are in its test 2 bank since BB1), and the label that marks it: the
# RAM test (tape1/main.asm's ramtest, stage2.asm's entry2), test 1's reads
# (t_rom.asm's tr_rd), the chip probes (chipchk.asm's chipchk)
CRUMBIMGS = CODEIMGS
CRUMBTESTS = {'RAMTEST': 'the RAM test', 'ENTRY2': 'the RAM test', 'TR_RD': 'test 1',
              'CHIPCHK': 'the chip probes'}


def crumb_report():
    """The flow-first plan's Task 3, printed: the images and pieces whose
    suite tests paint the border with their part's crumb as they start
    (defs.asm's CRUMB: the RAM test RAM's, test 1's reads the OS's, the
    cartridge's chip probes each chip's), and those given NOCRUMB
    (build_disk: no room), which keep v0.16's yellow "testing" there (and
    their disks in the disk set: the same programs). The dead test has the one
    working colour; the 8K standalone none (main.asm)."""
    have, none = [], []
    for n, w in CRUMBIMGS.items():
        what = []
        for f in (BUILD / f'{n}.lab', BUILD / f'{n}.s2.lab', BUILD / f'{n}.sys.lab'):
            if f.exists():
                nocrumb = ' -d:NOCRUMB=' in open(f, encoding='latin-1').read(4096)
                what += [(CRUMBTESTS[k], nocrumb) for k in CRUMBTESTS if k in labels(f)]
        for t, nocrumb in dict.fromkeys(what):
            (none if nocrumb else have).append(f'{w} ({t})')
    print("the crumbs (a test paints the border with its part's crumb while it runs): the "
          "suite's in " + ', '.join(have)
          + " (and their disks in the disk set); not (no room, v0.16's yellow): "
          + ', '.join(none + ['the 8K standalone dead test']))


def signals_report():
    """The signals' alternates (src/common/signals.txt's [alternates]),
    printed: which this build takes (--signals v16, --signal NAME=v16),
    which the 8K standalone takes, and the rot check's programs."""
    import json
    s = json.loads((BUILD / 'signals.json').read_text(encoding='utf-8'))
    print(f"v0.16's sounds kept as alternates ({', '.join(s['alternates'])}): this build takes "
          f"{', '.join(s['taken']) or 'none (the new sounds)'}; the 8K standalone "
          f"{', '.join(s['standalone']['taken'])} (no room for the new); all assembled with "
          f"every alternate taken (SG_ALT, the rot check): build/scratch/"
          f"{', '.join(ROTTED)}")


def wrap(out, label, img=False):
    """The boot image as a tape; img: just the image (.bin, .lab), for
    mkcar.py and the boot disk."""
    if img:
        return [Path(f'{out}.bin'), Path(f'{out}.lab')]
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkcas.py'), f'{out}.cas',
                    '--boot', f'{out}.bin', f'{out}.lab', '--name', label], check=True)
    return [Path(f'{out}.cas')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fault', help='BANK,BIT[,EVERY]  (bank 0 = low RAM; EVERY: burn-in '
                    'only, inject every n-th pass)')
    ap.add_argument('--fast', action='store_true')
    ap.add_argument('--deploy', action='store_true')
    ap.add_argument('--nodeploy', action='store_true')    # (taken: a plain build doesn't deploy)
    ap.add_argument('--deployonly', action='store_true')
    ap.add_argument('--bumponly', action='store_true')
    ap.add_argument('--signals', choices=['v16'], help="v0.16's sounds: every alternate in "
                    "src/common/signals.txt's [alternates]")
    ap.add_argument('--signal', action='append', metavar='NAME=v16',
                    help="one of v0.16's sounds (closer=v16; repeatable)")
    a = ap.parse_args()

    if a.bumponly:                      # (bench.py --build --deploy, before the hub builds)
        old = VERSION
        set_version(raised(old))
        print(f'v{old} -> v{VERSION}')
        return
    if a.deployonly:                    # what is built, to the share (bench.py --build --deploy)
        rel = sorted(f for d in (CASSETTES, DISKS, DISKSET, CARTS) if d.exists()
                     for f in d.glob(f'*-v{VERSION}.*'))
        sys.exit(deploy(rel, [f for f in (BUILD / n for n in ('diag-rommap.car', 'diag-rommap.rom',
                                                              'diag-rommap-8mbit.bin'))
                              if f.exists()]))
    if not a.deploy:
        make(a)
        print('not deployed (python tools/build.py --deploy)')
        return
    if a.fast or a.fault:
        sys.exit('--deploy: not with --fast or --fault (their builds stay in build/)')
    old = VERSION                       # the number raised, built, deployed; a build or a
    set_version(raised(old))            # deploy that fails puts it back (no gap, no number
    try:                                # lost)
        rc = deploy(*make(a))
    except BaseException:
        set_version(old)
        print(f'the build failed: VERSION back to {old!r}')
        raise
    if rc in (2, 3):
        set_version(old)
        sys.exit(f'not deployed: VERSION back to {old!r}')
    sys.exit(rc)


def make(a):
    """The build (main's arguments a): the release files and the ROM map's
    files, for deploy()."""
    BUILD.mkdir(exist_ok=True)
    SIGNAL_ARGS.extend((['--signals', a.signals] if a.signals else [])
                       + [x for s in a.signal or () for x in ('--signal', s)])
    signals()                           # the tone tables (and the checks' expectations)
    mkrows.make(VERSION, word_names())  # the one page's: build/rows.asm
    hello_pak()                         # (the tapes' hello.asm includes it)
    low_block()                         # (the 8K tapes' start parts include it)
    cas = []
    for src, name, stages, defs in TAPES:
        d = dict(defs, FAST=1) if a.fast else dict(defs)
        if src == 'one32':
            cas += build_one32(name, d, f'A8 {name.upper()}')
            continue
        if src == 'one16':
            cas += build_one16(name, d, f'A8 {name.upper()}')
            continue
        if src == 'bounce':
            cas += build_bounce(name, d, f'A8 {name.upper()}')
            continue
        cas += build(src, name, stages, d, f'A8 {name.upper()}')
        if a.fault:
            bank, bit, *every = a.fault.split(',')
            fd = dict(d, FAULT_BANK=bank, FAULT_BIT=bit)
            tag = f'b{bank}-d{bit}'
            if every:
                if src != 'tape2':
                    continue        # only the burn-in has passes
                fd['FAULT_EVERY'] = every[0]
                tag += f'-e{every[0]}'
            cas += build(src, f'{name}-FAULT-{tag}', stages, fd,
                         f'A8 {name.upper()} FAULT {tag}')
    car8m = build_car(a.fast)           # the cartridge (the 8 Mbit MaxFlash's raw 1 MB)
    rowproof()                          # (after it: build/ridbanks.asm)
    dstd = build_deadstd(a.fast)        # the standalone dead test (.car, .rom)
    rmap = build_rommap()               # the ROM map (.car, .rom, 8 Mbit .bin): build/ only
    atr = build_disk(a.fast)            # the boot disk (Atari-diag-boot-disk-scope.md)
    dset, memdisk = build_diskset(a.fast)     # the 8k tapes as disks, and the 16k memtest's
    # BASCRC, the BASIC cartridge check: the BASIC program as a tape for
    # ENTER "C:", and a disk that boots to it in machine code and holds the
    # listing for ENTER "D:"
    bas, lst = BUILD / 'diag-bascrc.cas', BUILD / 'bascrc.lst'
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'mkbasic.py'),
                    str(ROOT / 'src' / 'basic' / 'bascrc.bas'), str(lst), str(bas)], check=True)
    cas.append(bas)
    bdisk = build_bascrc(lst)
    clock_report()
    twice_report()
    frame_report()
    input_report()
    pia_report()
    note_report()
    codes_report()
    speaker_report()
    pbchk_report()
    crumb_report()
    signals_report()
    (BUILD / 'assembled.txt').write_text('\n'.join(dict.fromkeys(ASSEMBLED)) + '\n')
    if a.fast:                      # FAST builds skip test patterns: not for use,
        return [], []               # so they stay in build/
    rel = []                        # the release files, named with the version
    for folder, files in ((CASSETTES, cas), (DISKS, [atr, memdisk, bdisk]), (DISKSET, dset),
                          (CARTS, [car8m, car8m.with_suffix('.car'), *dstd])):
        folder.mkdir(exist_ok=True)
        for f in files:
            if 'FAULT' in f.name:   # fault-injection builds stay in build/
                continue
            for old in folder.glob(f'{f.stem}-v[0-9]*{f.suffix}'):   # other versions,
                old.unlink()                                         # and the name
            (folder / f.name).unlink(missing_ok=True)                # without one
            dst = folder / f'{f.stem}-v{VERSION}{f.suffix}'
            shutil.copy2(f, dst)
            rel.append(dst)
    return rel, rmap


def deploy(rel, rmap):
    """The release files to the share (DEPLOY), for testing; and the ROM map
    from build/, named as a release file is (not in carts/ until a release).
    A number never holds two builds: where the share has a file of this
    number with other bytes, nothing is copied. Then the known gaps
    (deadtest.py's KNOWN_GAPS: a deploy is never silent about them) and
    'v0.16.N deployed'. Its status: 0 every file there; 1 some not copied
    (the share offline or a file in use) and some copied; 2 refused; 3
    none copied."""
    dep = [(c, c.name) for c in rel] + [(f, f'{f.stem}-v{VERSION}{f.suffix}') for f in rmap]
    if not rel:
        print(f'NOT deployed: no release file of v{VERSION} (build it first)')
        return 3
    try:
        clash = [name for c, name in dep
                 if (DEPLOY / name).exists() and (DEPLOY / name).read_bytes() != c.read_bytes()]
    except OSError as e:
        print(f'NOT deployed: {DEPLOY}: {e}')
        return 3
    if clash:
        print(f'REFUSED: {DEPLOY} holds v{VERSION} with other bytes ({", ".join(clash)}): nothing '
              f'copied (a number never holds two builds; python tools/build.py --deploy raises it)')
        return 2
    copied, failed = 0, 0
    for c, name in dep:
        dst = DEPLOY / name
        try:
            if dst.exists():        # (the same bytes: above)
                continue
            shutil.copy2(c, dst)
            print('deployed', dst)
            copied += 1
        except OSError as e:        # share offline, or the file in use
            print(f'NOT deployed {name}: {e}')
            failed += 1
    if failed:
        return 1 if copied else 3
    from deadtest import KNOWN_GAPS
    print(f'KNOWN GAPS ({len(KNOWN_GAPS)}): {" ".join(KNOWN_GAPS)}' if KNOWN_GAPS else 'KNOWN GAPS (0)')
    print(f'v{VERSION} deployed')
    return 0


if __name__ == '__main__':
    main()
