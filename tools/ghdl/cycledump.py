#!/usr/bin/env python3
"""The fault core's cycle dump: the MiSTer Atari800_Faults core run in GHDL
with tb_cycledump, which writes one record a machine cycle in the cycle
trace format (docs/design/cycle-trace-format.md). The reference
tools/cyclecompare.py holds sim.py --cycles against.

It runs on a bench server (Linux, GHDL's LLVM backend), on a SCRATCH COPY
of the core's tree (the servers' ~/faultcore copied; the core's repo and
the servers' own copy are not changed):

    python3 cycledump.py build --core DIR [--zero] [--simlib DIR]
    python3 cycledump.py run --core DIR --out DIR --machine 400800|xl --os FILE --car FILE
        --cycles N [--zero] [--heartbeat N] [--ram K] [--simlib DIR]

build: copies tb_cycledump.vhd and cyc_probe_pkg.vhd (beside this file)
into DIR/sim/core, adds them and CYC_PATCHES to the core bench's own lists
(sim/core/core_files.py: read-only taps in its sim-only patched copies, as
its TAP_PATCHES are), and builds the top tb_cycledump on the lean build
with the bench's own run_core.build (NativeLlvm; A8_GHDL_LLVM names GHDL,
A8_LLVM_WORK the build's folder: set it to a folder of the scratch copy's).
It prints BUILD OK.

run: builds if needed, writes the case (case.txt) and the SDRAM image
(mem.txt) into --out and runs tb_cycledump for N machine cycles from the
reset's release: --out/core.trace, GHDL's output in ghdl.txt, the wall
times in timing.txt. The image is the core bench's (corecase.sdram_image:
the OS, the cartridge) with the 64K of RAM as sim.py has it at power-on
(sim_ram(): zeros, $0000-$07FF (i * 7 + 3) & $FF, $6A the RAM's top), not
Main_MiSTer's $FF $00 pattern, so both sides read the same RAM.

--zero: the 6502's A, X and Y and its C, Z, D, V and N flags, and ANTIC's
NMIST, start at 0 (ZERO_PATCHES: an initial value on each signal in the
sim-only copies of cpu_65xx.vhd and antic.vhdl; nothing else changes). The
core gives them no reset and no
initial value: the FPGA powers them up at 0, but GHDL starts them at 'U',
and a 'U' register is no 6502's: every DEY of a 'U' Y gives Z = 1
(cpu_65xx.vhd:814's to_01), so the XL/XE OS's power-on delay loop ($C2AB:
140 x 256 turns of DEY, BNE, a tenth of a second) falls through in 1,400
cycles. With --zero the run is the FPGA's, and sim.py's 6502 (py65's:
A, X, Y 0, the flags clear) starts the same. Use another A8_LLVM_WORK for
it: the two builds differ.

--simlib: Altera's altera_mf (the core bench's README), by default
QUARTUS_SIMLIB or ~/simlib.

This file is MIT, as the repo. The patch anchors below (CYC_PATCHES,
ZERO_PATCHES: the old lines each patch finds, and the lines it puts in
their place) quote single lines of the core's own files
(address_decoder.vhdl, atari800core.vhd, cpu_65xx.vhd, antic.vhdl), each
under its own terms. The two .vhd files beside this one are under Mark
Watson's (LICENSE; docs/DEVELOPMENT.md, Attributions).
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
A8 = 'rtl/common/a8core/'
VHDL = ['cyc_probe_pkg.vhd', 'tb_cycledump.vhd']
TOP = 'tb_cycledump'
USE = 'use work.cyc_probe_pkg.all; '
# Read-only taps, in the core bench's hunk form (why, the old lines, the new: each whole
# line found by its text). They assign cyc_probe_pkg's signals only.
CYC_PATCHES = {
    A8 + 'address_decoder.vhdl': [
        ('(cyc) address_decoder.vhdl:14: the probe package',
         ['ENTITY address_decoder IS'], [USE + 'ENTITY address_decoder IS']),
        ("(cyc) address_decoder.vhdl:650: the emulated cartridge's selects",
         ['CART_TRIG3_OUT <= CART_RD5 or emu_cart_rd5;'],
         ['CART_TRIG3_OUT <= CART_RD5 or emu_cart_rd5; cyc_s4_n <= emu_cart_s4_n; '
          'cyc_s5_n <= emu_cart_s5_n; cyc_cctl_n <= emu_cart_cctl_n;']),
    ],
    A8 + 'atari800core.vhd': [
        ('(cyc) atari800core.vhd:18: the probe package',
         ['ENTITY atari800core IS'], [USE + 'ENTITY atari800core IS']),
        ("(cyc) atari800core.vhd:910: ANTIC's refresh cycle",
         ['PBI_ADDR <= PBI_ADDR_INT;'], ['PBI_ADDR <= PBI_ADDR_INT; cyc_refresh <= ANTIC_REFRESH_CYCLE;']),
    ],
}


ZERO_PATCHES = {
    A8 + 'cpu_65xx.vhd': [
        ("(zero) cpu_65xx.vhd:645-647: A, X and Y start at 0 (the FPGA's power-up; GHDL's is 'U')",
         ['signal A: unsigned(7 downto 0); -- Accumulator', 'signal X: unsigned(7 downto 0); -- Index X',
          'signal Y: unsigned(7 downto 0); -- Index Y'],
         ["signal A: unsigned(7 downto 0) := (others => '0'); -- Accumulator",
          "signal X: unsigned(7 downto 0) := (others => '0'); -- Index X",
          "signal Y: unsigned(7 downto 0) := (others => '0'); -- Index Y"]),
        ('(zero) cpu_65xx.vhd:651-652, :654-656: the flags C, Z, D, V and N start at 0',
         ['signal Creg: std_logic; -- Carry', 'signal Zreg: std_logic; -- Zero flag'],
         ["signal Creg: std_logic := '0'; -- Carry", "signal Zreg: std_logic := '0'; -- Zero flag"]),
        ('(zero) cpu_65xx.vhd:654-656',
         ['signal Dreg: std_logic; -- Decimal mode', 'signal Vreg: std_logic; -- Overflow',
          'signal Nreg: std_logic; -- Negative'],
         ["signal Dreg: std_logic := '0'; -- Decimal mode", "signal Vreg: std_logic := '0'; -- Overflow",
          "signal Nreg: std_logic := '0'; -- Negative"]),
    ],
    A8 + 'antic.vhdl': [
        ("(zero) antic.vhdl:173: NMIST starts at 0 (its bit 5, the reset key's, is 'U' in GHDL until NMIRES)",
         ['signal nmist_reg : std_logic_vector(7 downto 5);'],
         ['signal nmist_reg : std_logic_vector(7 downto 5) := "000";']),
    ],
}


def sim_ram(ramtop=0xA0):
    """The 64K of RAM as tools/sim.py has it at power-on with a cartridge in."""
    ram = bytearray(0x10000)
    for i in range(0x800):
        ram[i] = (i * 7 + 3) & 0xFF
    ram[0x6A] = ramtop
    return bytes(ram)


def bench(core, zero=False):
    """The core bench's modules from the tree at core, with the dump's files and taps added
    (and with zero, ZERO_PATCHES)."""
    core = Path(core).resolve()
    for f in VHDL:
        dst = core / 'sim' / 'core' / f
        if not dst.is_file() or dst.read_bytes() != (HERE / f).read_bytes():
            shutil.copyfile(HERE / f, dst)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(core / 'sim' / 'core'))
    import core_files
    import corecase
    import run_core
    assert core_files.ROOT == core, (core_files.ROOT, core)
    core_files.BENCH_FILES += ['sim/core/' + f for f in VHDL]
    for table in (CYC_PATCHES, ZERO_PATCHES if zero else {}):
        for rel, hunks in table.items():
            core_files.TAP_PATCHES.setdefault(rel, []).extend(hunks)
    return core_files, corecase, run_core


def simlib(a):
    return Path(a.simlib or os.environ.get('QUARTUS_SIMLIB') or Path.home() / 'simlib')


def build(a):
    _, cc, rc = bench(a.core, a.zero)
    b = rc.NativeLlvm.from_env()
    return rc.build(simlib(a), [TOP], lean=True, backend=b), cc, rc, b


def run(a):
    code, cc, rc, b = build(a)
    if code:
        return code
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    ram = a.ram or {'400800': 48, 'xl': 64}[a.machine]
    os_rom, car = Path(a.os).read_bytes(), Path(a.car).read_bytes()
    sel, img = cc.car_payload(car)
    image = cc.sdram_image(a.machine, os_rom, img)
    cc._put(image, cc.SD_RAM, sim_ram())
    cc.write_mem(out / 'mem.txt', image)
    status = cc.machine_status(a.machine, ram, a.machine == '400800' and len(os_rom) == 16384)
    cc.write_case(out / 'case.txt', cc.Case(status=status, cart=sel, stop=a.cycles, heartbeat=a.heartbeat))
    (out / 'inputs.txt').write_text(rc.inputs_text(Path(a.os), Path(a.car), True, b)
                                    + f'machine {a.machine}\nram {ram}\ncycles {a.cycles}\n'
                                    + f"6502 registers at power-on {'0 (--zero)' if a.zero else 'U'}\n")
    argv = b.run_argv(TOP, True) + [
        f'-gCASE_FILE={out}/case.txt', f'-gMEM_FILE={out}/mem.txt', f'-gTRACE_FILE={out}/core.trace',
        f"-gMACHINE={0 if a.machine == '400800' else 1}", f'-gNAME={Path(a.car).name}',
        '--ieee-asserts=disable', '--assert-level=error']
    t0 = time.time()
    with open(out / 'ghdl.txt', 'w') as save, open(out / 'timing.txt', 'w') as tim:
        p = subprocess.Popen(argv, cwd=rc.ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for raw in p.stdout:
            line = raw.decode('utf-8', 'replace').rstrip()
            save.write(line + '\n')
            save.flush()
            note = line.split('(report note): ')
            if len(note) == 2:
                tim.write(f'{time.time() - t0:.1f} {note[1]}\n')
                tim.flush()
                print(f'{out.name}: {time.time() - t0:.0f} s: {note[1]}', flush=True)
        code = p.wait()
        tim.write(f'{time.time() - t0:.1f} exit {code}\n')
    print(f'{out.name}: GHDL exited {code} after {time.time() - t0:.0f} s', flush=True)
    return code


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('build', 'run'):
        p = sub.add_parser(name)
        p.add_argument('--core', required=True, help="a scratch copy of the fault core's tree")
        p.add_argument('--simlib')
        p.add_argument('--zero', action='store_true',
                       help="the 6502's A, X, Y and flags start at 0, not GHDL's 'U'")
    p.add_argument('--out', required=True)
    p.add_argument('--machine', required=True, choices=['400800', 'xl'])
    p.add_argument('--os', required=True)
    p.add_argument('--car', required=True)
    p.add_argument('--cycles', type=int, required=True, help="machine cycles from the reset's release")
    p.add_argument('--heartbeat', type=int, default=17898, help='cycles between progress lines (and flushes)')
    p.add_argument('--ram', type=int)
    a = ap.parse_args()
    return build(a)[0] if a.cmd == 'build' else run(a)


if __name__ == '__main__':
    sys.exit(main())
