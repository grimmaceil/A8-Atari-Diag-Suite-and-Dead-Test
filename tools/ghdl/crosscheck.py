#!/usr/bin/env python3
"""The fault core's cycle dumps, made on a bench server from here.

    python tools/ghdl/crosscheck.py --out DIR --host NAME [--cycles 268466]
        [--machines 400800+zero,xl+zero] [--eta S] [--car build/diag-cart-8mbit.car]

--host: a bench server with GHDL, by its name in the bench's hosts file
(.superpowers/bench-hosts.json, outside git: its ssh address is read there);
needed but with --compare.

In order:
1. The shared bench run log (tools/bench.py's: ~/.atari-bench/runs.log, or
   ATARI_BENCH_RUNLOG): wait while another run is open, then a START line
   for repo diag, suite ghdl (bench.run_begin), and at the end its END
   (bench.run_end). GHDL uses the bench's machines, so the two never run at
   once. --eta: the run's length in seconds, for the START's ETA (by
   default 155 s to the release and 6,700 s an Atari second, plus 120 s).
2. tools/ghdl/'s files, the OS ROMs (ATARI_SHARE's _sysroms: rev B NTSC for
   the 400/800, XL/XE rev 2) and the cartridge copied to the server's
   scratch folder ~/cosim-ghdl (never the bench's shared folders).
3. There, detached (it goes on if this machine's connection drops; run this
   again with the same arguments and --attach to pick it up): ~/faultcore
   copied to ~/cosim-ghdl/faultcore once (the server's own copy is not
   changed), cycledump.py build, then one cycledump.py run for each of
   --machines, at the same time (one GHDL run a physical core). A machine
   is 400800 or xl; with +zero, cycledump.py's --zero (the 6502's
   registers start at 0, as on the FPGA, not at GHDL's 'U'), built in its
   own folder.
4. Each run's core.trace, ghdl.txt, timing.txt and inputs.txt copied back
   to DIR/core-<machine>[-zero]/.
5. For each: sim.py --cycles --corereset --resethold 0 on the same OS ROM
   and cartridge (its trace: DIR/sim-<machine>.trace; the 400/800 with 48K,
   as the core's), and cyclecompare.py on the two, clock for clock from
   the reset's release, with the rules EXPLAIN (the results README has
   each one's reason; --readdata names the registers of its readdata
   rule): DIR/compare-<machine>[-zero].txt.

--compare: step 5 alone, on the traces already in DIR.

Exit status: 0 when GHDL ran through and every comparison has no
difference outside the rules.
"""
import argparse
import io
import json
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))
import bench        # noqa: E402  (tools/bench.py: the run log)
import cyclestest   # noqa: E402  (sysrom(), OS800, OSXL)

SCRATCH = 'cosim-ghdl'              # in the server's home
SIMARGS = {'400800': ['--ram', '0xC000'], 'xl': ['--xl']}
EXPLAIN = ['--explain', 'refresh,rdselect,readdata', '--readdata']
READDATA = 'D200-D207,D20D'         # POKEY's POT0-7 and SERIN before anything set them
FILES = ['cycledump.py', 'tb_cycledump.vhd', 'cyc_probe_pkg.vhd']
KEEP = ['core.trace', 'ghdl.txt', 'timing.txt', 'inputs.txt']


def on(ssh, command, data=None):
    return subprocess.run([bench.SSH, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
                           '-o', 'ServerAliveInterval=15', ssh, command], input=data, capture_output=True)


def must(got, what):
    if got.returncode:
        sys.exit(f'{what}: FAILED\n{got.stdout.decode("utf-8", "replace")}{got.stderr.decode("utf-8", "replace")}')
    return got.stdout


def job(tag, machines, cycles):
    """The server's script: the tree copied once, the build, the runs at once; its status in job.rc."""
    def env(m):
        return 'A8_LLVM_WORK=$S/llvm' + ('-zero' if '+' in m else '')

    def flag(m):
        return ' --zero' if '+' in m else ''
    builds = '\n'.join(
        f'{env(m)} python3 ghdl/cycledump.py build --core $S/faultcore{flag(m)} >> runs/{tag}/job.log 2>&1 || exit 1'
        for m in sorted({m.partition('+')[1]: m for m in machines}.values()))
    runs = '\n'.join(
        f'{env(m)} python3 ghdl/cycledump.py run --core $S/faultcore --out $S/runs/{tag}/core-{m.replace("+", "-")} '
        f'--machine {m.partition("+")[0]}{flag(m)} --os $S/in/os-{m.partition("+")[0]}.rom --car $S/in/{{car}} '
        f'--cycles {cycles} >> $S/runs/{tag}/job.log 2>&1 &'
        for m in machines)
    return f'''S=$HOME/{SCRATCH}
cd $S
[ -f $HOME/ghdl-local/env.sh ] && . $HOME/ghdl-local/env.sh
if [ ! -d faultcore ]; then
  mkdir faultcore.new && (cd $HOME/faultcore && tar cf - --exclude=./sim/core_llvm_sim .) | (cd faultcore.new && tar xf -) && mv faultcore.new faultcore
fi
: > runs/{tag}/job.log
{builds}
{runs}
rc=0
for j in $(jobs -p); do wait $j || rc=1; done
exit $rc
'''


def compare(out, machines, roms, car, cycles, readdata=READDATA):
    """Step 5: sim.py's trace for each machine, and cyclecompare.py against each core run's. 0 when
    none has a difference outside the rules."""
    rc = 0
    for m in sorted({m.partition('+')[0] for m in machines}):
        run = subprocess.run([sys.executable, str(ROOT / 'tools' / 'sim.py'), str(car), *SIMARGS[m], '--osrom',
                              str(roms[m]), '--cycles', '--corereset', '--resethold', '0', '--until',
                              str(cycles / 1789772.5 + 0.01), '--cycletrace', str(out / f'sim-{m}.trace')],
                             capture_output=True, text=True)
        if run.returncode:
            print(f'sim.py ({m}): exit {run.returncode}\n{run.stderr[-400:]}')
            return 1
    for m in machines:
        base, name = m.partition('+')[0], m.replace('+', '-')
        got = subprocess.run([sys.executable, str(ROOT / 'tools' / 'cyclecompare.py'), f'sim-{base}.trace',
                              f'core-{name}/core.trace', *EXPLAIN, readdata, '--limit', str(cycles)],
                             capture_output=True, text=True, cwd=out)
        (out / f'compare-{name}.txt').write_text(got.stdout + got.stderr, newline='\n')
        line = next((x for x in got.stdout.splitlines() if x.startswith('compared:')), got.stderr.strip())
        print(f'{name}: exit {got.returncode}: {line}')
        rc = rc or got.returncode
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--out', required=True)
    ap.add_argument('--host', help="a bench server with GHDL: its name in .superpowers/bench-hosts.json "
                                   "(outside git); needed but with --compare")
    ap.add_argument('--cycles', type=int, default=268466, help="machine cycles from the reset's release (0.15 s)")
    ap.add_argument('--machines', default='400800+zero,xl+zero')
    ap.add_argument('--eta', type=int)
    ap.add_argument('--car', default=str(ROOT / 'build' / 'diag-cart-8mbit.car'))
    ap.add_argument('--attach', action='store_true', help='pick up the run already going for --out')
    ap.add_argument('--compare', action='store_true', help='only compare the traces already in --out')
    ap.add_argument('--readdata', default=READDATA,
                    help="cyclecompare.py's --readdata: the registers whose read data isn't compared")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    tag = out.name
    machines = a.machines.split(',')
    car = Path(a.car)
    roms = {'400800': cyclestest.sysrom(cyclestest.OS800), 'xl': cyclestest.sysrom(cyclestest.OSXL)}
    bad = [m for m in machines if m.partition('+')[0] not in roms or m.partition('+')[2] not in ('', 'zero')]
    if bad:
        ap.error(f'--machines: {", ".join(bad)}: 400800 or xl, with +zero or not')
    if a.compare:
        sys.exit(compare(out, machines, roms, car, a.cycles, a.readdata))
    if not a.host:
        ap.error('--host NAME: the bench server with GHDL, by its name in .superpowers/bench-hosts.json')
    cfg = json.loads((ROOT / '.superpowers' / 'bench-hosts.json').read_text())
    ssh = next((h['ssh'] for h in cfg['hosts'] if h['name'] == a.host and h.get('ssh')), None)
    if ssh is None:
        ap.error(f'--host {a.host}: no bench server of that name in .superpowers/bench-hosts.json')
    d = f'$HOME/{SCRATCH}/runs/{tag}'
    bench.SUITE = 'ghdl'
    eta = a.eta if a.eta is not None else round(275 + a.cycles / 1789772.5 * 6700)
    if a.attach:
        mine = [e for e in bench.runlog() if e['ev'] == 'START' and e['repo'] == bench.REPO
                and e['suite'] == bench.SUITE
                and e['id'] not in {x['id'] for x in bench.runlog() if x['ev'] == 'END'}]
        if not mine:
            sys.exit('no open diag ghdl run in the log')
        rid, t0 = mine[-1]['id'], mine[-1]['t']
    else:
        rid, t0 = bench.run_begin(eta)
    rc = 'failed'
    try:
        if not a.attach:
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode='w') as tar:
                for f in FILES:
                    tar.add(HERE / f, arcname=f'ghdl/{f}')
                for m in sorted({m.partition('+')[0] for m in machines}):
                    tar.add(roms[m], arcname=f'in/os-{m}.rom')
                tar.add(car, arcname=f'in/{car.name}')
                script = job(tag, machines, a.cycles).replace('{car}', car.name).encode()
                info = tarfile.TarInfo(f'runs/{tag}/job.sh')
                info.size = len(script)
                tar.addfile(info, io.BytesIO(script))
            must(on(ssh, f'mkdir -p $HOME/{SCRATCH} && cd $HOME/{SCRATCH} && rm -rf runs/{tag} && tar xf -',
                    buf.getvalue()), 'the copy to the server')
            must(on(ssh, f'cd {d} && setsid nohup sh -c \'bash job.sh; echo $? > job.rc\' '
                         f'< /dev/null > /dev/null 2>&1 & echo started'), 'the start')
            print(f'{a.host}: started (detached), {d}', flush=True)
        seen = 0
        while True:
            got = on(ssh, f'tail -c +{seen + 1} {d}/job.log 2>/dev/null; '
                          f'[ -f {d}/job.rc ] && echo "@rc $(cat {d}/job.rc)"')
            text = got.stdout.decode('utf-8', 'replace') if got.returncode == 0 else ''
            done = None
            if '@rc ' in text:
                text, _, tail = text.rpartition('@rc ')
                done = int(tail.split()[0])
            if text:
                sys.stdout.write(text)
                sys.stdout.flush()
                seen += len(text.encode('utf-8'))
            if done is not None:
                rc = done
                break
            time.sleep(30)
        for m in (m.replace('+', '-') for m in machines):
            got = on(ssh, f'cd {d}/core-{m} && tar cf - {" ".join(KEEP)}')
            if got.returncode:
                print(f'core-{m}: NOT copied back', file=sys.stderr)
                rc = rc or 1
                continue
            (out / f'core-{m}').mkdir(parents=True, exist_ok=True)
            with tarfile.open(fileobj=io.BytesIO(got.stdout)) as tar:
                tar.extractall(out / f'core-{m}', filter='data')
            print(f'core-{m}: copied back to {out / f"core-{m}"}')
    except KeyboardInterrupt:               # it goes on on the server: no END (--attach writes it)
        raise
    except BaseException:
        bench.run_end(rid, t0, 'failed')
        raise
    bench.run_end(rid, t0, rc)
    print(f'crosscheck: GHDL exit {rc}, {time.time() - t0:.0f} s')
    if rc == 0:
        rc = compare(out, machines, roms, car, a.cycles, a.readdata)
    sys.exit(rc)


if __name__ == '__main__':
    main()
