#!/usr/bin/env python3
"""Every suite at once: the simulator's checks and the static ones.

  python tools/allsuites.py                     every suite, on build/ as it is
  python tools/allsuites.py --build [--nodeploy]
                                                tools/build.py first, once
                                                (it never deploys; --nodeploy
                                                is still taken)
  python tools/allsuites.py --jobs N            N simulators at once in all
                                                (without it, one per core)
  python tools/allsuites.py --local             this machine only (no bench hosts)
  python tools/allsuites.py --noimages          disktest's images as they are (a bench
                                                hub: bench.py builds them on Windows)
  python tools/allsuites.py --verify            every remote run run here too,
                                                compared byte for byte
  python tools/allsuites.py ... --only 'op-suite-*' deadtest-static
                                                only the checks (of any suite) and the
                                                one-process suites these names or patterns
                                                match: always the last option

In order: build.py if asked for; disktest.py's own images (disktest.py
--images: build/disktest-stub.atr and build/diag-disk-fast.atr), by itself,
since it writes build/ as build.py does; then every suite of SUITES, each
its own process, all started together. Each suite's output goes to
build/suites/<name>.txt, and a line per suite here as it ends: its PASS and
FAIL lines counted, its time. Exit 1 if a suite failed (or a build did).

With a bench hosts file (simpool.py: .superpowers/bench-hosts.json, outside
git), every suite's simulators share one pool of slots: this machine's and
each remote's, handed out by a broker (simpool.serve) as each check asks,
the longest waiting first across every suite, each to the free slot that
finishes it soonest (the machines in order of their speed: simpool.slowness
of the last run's times, .superpowers/bench-durations.json); tools/ and
build/ are copied to each remote first. At the end the broker's line
(makespan, idle slot-minutes, each machine's busy time, checks and speed,
the longest check) and each check's time and machine in
build/suites/durations.json (bench.py keeps it for the next run). Without
a hosts file (or with --local) the cores are shared out among the suites
by SUITES' shares, each its part of --jobs as its own --jobs. The suites
of share 0 (one process each: those with no simulator, a few seconds, and
cyclestest.py, its simulator in its own process, about a minute) are not
counted.
"""
import fnmatch
import importlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import simpool
import suitepool

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
OUT = ROOT / 'build' / 'suites'

# name: (its command, its share of the cores: its checks' simulated time
# in all, in hundreds of seconds (the simulator's speed is about the same
# in every check); 0: one process, no --jobs)
SUITES = {
    'deadtest': (['deadtest.py'], 40),
    'deadtest-static': (['deadtest.py', '--static'], 0),
    'deadtest-layout': (['deadtest.py', '--layout'], 0),
    'deadtest-words': (['deadtest.py', '--words'], 0),
    'rommaptest': (['rommaptest.py'], 2),
    'carttest': (['carttest.py'], 10),
    'disktest': (['disktest.py', '--noimages'], 28),
    'mkromid-check': (['mkromid.py', '--check'], 0),
    # (the cycle layer, sim.py --cycles: its default checks, one process, about a minute; not the
    # lockstep's ls-* runs, which need the A8PicoCart fork and Node)
    'cyclestest': (['cyclestest.py'], 0),
}
RESULT = re.compile(r'^\S.*: (PASS|FAIL)(   \(.*\))?$', re.M)


def shares(total):
    """{suite: its --jobs}: total shared out by SUITES' shares, each 1 or more."""
    w = {n: s for n, (_, s) in SUITES.items() if s}
    return {n: max(1, round(total * s / sum(w.values()))) for n, s in w.items()}


def chosen(pats):
    """SUITES cut to what pats match: a suite's checks by name on its command line, a
    one-process suite by its own name. A pattern that matches nothing stops the run."""
    out, used = {}, set()
    for name, (cmd, s) in SUITES.items():
        all_ = list(importlib.import_module(cmd[0][:-3]).CHECKS) if s else [name]
        got = [n for n in all_ if any(fnmatch.fnmatchcase(n, p) for p in pats)]
        used |= {p for p in pats if fnmatch.filter(got, p)}
        if got:
            out[name] = (cmd + got if s else cmd, s)
    if set(pats) - used:
        sys.exit(f'--only: no check is {" ".join(sorted(set(pats) - used))}')
    return out


def step(what, cmd):
    """A build step, by itself: its output here; exit 1 if it failed."""
    print(f'{what}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    if subprocess.run([sys.executable, str(TOOLS / cmd[0]), *cmd[1:]], cwd=ROOT).returncode:
        sys.exit(f'{what}: FAILED')
    print(f'{what}: done, {time.time() - t0:.0f} s', flush=True)


def synced(machine):
    """tools/ and build/ copied to a remote bench machine: True, or False
    (it is left out of this run) with the reason."""
    try:
        secs = simpool.sync(machine)
        print(f'{machine["name"]}: tools/ and build/ copied, {secs:.0f} s', flush=True)
        return True
    except (simpool.RemoteError, OSError) as e:
        print(f'{machine["name"]}: left out ({e})', flush=True)
        return False


def main():
    args = sys.argv[1:]
    global SUITES
    if '--only' in args:
        i = args.index('--only')
        SUITES = chosen(args[i + 1:])
        del args[i:]
    total = os.cpu_count() or 1
    if '--jobs' in args:
        i = args.index('--jobs')
        if i + 1 >= len(args) or not args[i + 1].isdigit() or int(args[i + 1]) < 1:
            sys.exit('--jobs N: N simulators at once in all, 1 or more')
        total = int(args[i + 1])
        del args[i:i + 2]
    local = '--local' in args
    verify = '--verify' in args
    noimages = '--noimages' in args
    args = [a for a in args if a not in ('--local', '--verify', '--noimages')]
    if [a for a in args if a not in ('--build', '--nodeploy')]:
        sys.exit(__doc__)
    if '--nodeploy' in args and '--build' not in args:
        sys.exit('--nodeploy is build.py\'s: with --build')
    t0 = time.time()
    if '--build' in args:
        step('build', ['build.py', *(['--nodeploy'] if '--nodeploy' in args else [])])
    if not noimages:
        step('disktest images', ['disktest.py', '--images'])

    OUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    machines = [] if local else simpool.hosts()
    broker = None
    if machines:
        if '--jobs' in sys.argv:
            for m in machines:
                if m['name'] == 'local':
                    m['slots'] = total
        machines = [m for m in machines if m['name'] == 'local' or synced(m)]
        slow = simpool.slowness(simpool.durations())
        machines.sort(key=lambda m: slow.get(m['name'], 1))    # the fastest first (not timed: the median's)
        step('the slots', ['simpool.py', '--selfcheck'])
        broker, addr = simpool.serve(machines)
        env.update(SIMPOOL=addr, SIMPOOL_HOSTS=str(simpool.HOSTSFILE),
                   **({'SIMPOOL_VERIFY': '1'} if verify else {}))
        if verify:
            import shutil
            shutil.rmtree(OUT / 'verify', ignore_errors=True)
        slots = sum(int(m['slots']) for m in machines)
        jobs = {n: min(slots, suitepool.MAXJOBS) for n, (_, s) in SUITES.items() if s}
        each = ', '.join(f'{m["name"]} {m["slots"]}' for m in machines)
        how = f'{slots} slots shared ({each})'
    else:
        jobs = shares(total)
        how = (f'{sum(jobs.values())} simulators at once '
               f'({", ".join(f"{n} {j}" for n, j in jobs.items())})')
    t1 = time.time()
    running = {}
    for name, (cmd, _) in SUITES.items():
        cmd = [sys.executable, str(TOOLS / cmd[0]), *cmd[1:],
               *(['--jobs', str(jobs[name])] if name in jobs else [])]
        f = open(OUT / f'{name}.txt', 'w', encoding='utf-8', errors='replace')
        running[name] = (subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT,
                                          env=env), f)
    print(f'{len(running)} suites started, {how}; output in '
          f'{OUT.relative_to(ROOT).as_posix()}/', flush=True)
    failed = []
    npass = nfail = 0
    while running:
        for name, (p, f) in list(running.items()):
            if p.poll() is None:
                continue
            del running[name]
            f.close()
            text = (OUT / f'{name}.txt').read_text(encoding='utf-8', errors='replace')
            got = [m.group(1) for m in RESULT.finditer(text)]
            ok = p.returncode == 0
            if not ok:
                failed.append(name)
            npass += got.count('PASS')
            nfail += got.count('FAIL')
            print(f'{name + ":":19}{"PASS" if ok else "FAIL"}  {got.count("PASS"):3} PASS '
                  f'{got.count("FAIL"):3} FAIL  {time.time() - t1:6.1f} s'
                  + ('' if ok else f'   (exit {p.returncode}: see {name}.txt)'), flush=True)
        time.sleep(0.1)
    if broker:
        print(broker.report())
        if not verify:          # (--verify runs each remote run here too: no machine's time)
            (OUT / 'durations.json').write_text(json.dumps(broker.done, indent=0, sort_keys=True))
    if verify:
        lines = [ln for f in (OUT / 'verify').glob('*.txt')
                 for ln in f.read_text(encoding='utf-8').splitlines()] \
            if (OUT / 'verify').exists() else []
        diff = [ln for ln in lines if ln.startswith('DIFF')]
        print(f'verify: {len(lines) - len(diff)} remote runs the same as here, {len(diff)} different'
              + (f' (build/suites/verify/): FAILED' if diff else ''))
        if diff:
            failed.append('verify')
    print(f'{len(SUITES) - len(failed)} of {len(SUITES)} suites PASS: {npass} PASS, '
          f'{nfail} FAIL; the suites {time.time() - t1:.0f} s, in all {time.time() - t0:.0f} s'
          + (': FAILED ' + ' '.join(failed) if failed else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
