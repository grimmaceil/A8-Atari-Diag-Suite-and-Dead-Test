#!/usr/bin/env python3
"""Every suite at once: the simulator's checks and the static ones.

  python tools/allsuites.py                     every suite, on build/ as it is
  python tools/allsuites.py --build [--nodeploy]
                                                tools/build.py first, once
                                                (--nodeploy: its own option)
  python tools/allsuites.py --jobs N            N simulators at once in all
                                                (without it, one per core)

In order: build.py if asked for; disktest.py's own images (disktest.py
--images: build/disktest-stub.atr and build/diag-disk-fast.atr), by itself,
since it writes build/ as build.py does; then every suite of SUITES, each
its own process, all started together. Each suite's output goes to
build/suites/<name>.txt, and a line per suite here as it ends: its PASS and
FAIL lines counted, its time. Exit 1 if a suite failed (or a build did).

The cores are shared out among the suites that run the simulator, by
SUITES' shares: each gets its part of --jobs as its own --jobs, 1 or more, so about
one simulator per core runs in all. The others (one process each, a few
seconds) are not counted.
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
OUT = ROOT / 'build' / 'suites'

# name: (its command, its share of the cores: its checks' simulated time
# in all, in hundreds of seconds (the simulator's speed is about the same
# in every check); 0: no simulator, one process)
SUITES = {
    'deadtest': (['deadtest.py'], 40),
    'deadtest-all-roms': (['deadtest.py', '--all-roms'], 48),
    'deadtest-static': (['deadtest.py', '--static'], 0),
    'deadtest-layout': (['deadtest.py', '--layout'], 0),
    'deadtest-words': (['deadtest.py', '--words'], 0),
    'rommaptest': (['rommaptest.py'], 2),
    'carttest': (['carttest.py'], 10),
    'disktest': (['disktest.py', '--noimages'], 28),
    'mkromid-check': (['mkromid.py', '--check'], 0),
    'mkrread-check': (['mkrread.py', '--check'], 0),
}
RESULT = re.compile(r'^\S.*: (PASS|FAIL)(   \(.*\))?$', re.M)


def shares(total):
    """{suite: its --jobs}: total shared out by SUITES' shares, each 1 or more."""
    w = {n: s for n, (_, s) in SUITES.items() if s}
    return {n: max(1, round(total * s / sum(w.values()))) for n, s in w.items()}


def step(what, cmd):
    """A build step, by itself: its output here; exit 1 if it failed."""
    print(f'{what}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    if subprocess.run([sys.executable, str(TOOLS / cmd[0]), *cmd[1:]], cwd=ROOT).returncode:
        sys.exit(f'{what}: FAILED')
    print(f'{what}: done, {time.time() - t0:.0f} s', flush=True)


def main():
    args = sys.argv[1:]
    total = os.cpu_count() or 1
    if '--jobs' in args:
        i = args.index('--jobs')
        if i + 1 >= len(args) or not args[i + 1].isdigit() or int(args[i + 1]) < 1:
            sys.exit('--jobs N: N simulators at once in all, 1 or more')
        total = int(args[i + 1])
        del args[i:i + 2]
    if [a for a in args if a not in ('--build', '--nodeploy')]:
        sys.exit(__doc__)
    if '--nodeploy' in args and '--build' not in args:
        sys.exit('--nodeploy is build.py\'s: with --build')
    t0 = time.time()
    if '--build' in args:
        step('build', ['build.py', *(['--nodeploy'] if '--nodeploy' in args else [])])
    step('disktest images', ['disktest.py', '--images'])

    OUT.mkdir(parents=True, exist_ok=True)
    jobs = shares(total)
    t1 = time.time()
    running = {}
    for name, (cmd, _) in SUITES.items():
        cmd = [sys.executable, str(TOOLS / cmd[0]), *cmd[1:],
               *(['--jobs', str(jobs[name])] if name in jobs else [])]
        f = open(OUT / f'{name}.txt', 'w', encoding='utf-8', errors='replace')
        running[name] = (subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT,
                                          env=dict(os.environ, PYTHONIOENCODING='utf-8')), f)
    print(f'{len(running)} suites started, {sum(jobs.values())} simulators at once '
          f'({", ".join(f"{n} {j}" for n, j in jobs.items())}); output in '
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
    print(f'{len(SUITES) - len(failed)} of {len(SUITES)} suites PASS: {npass} PASS, '
          f'{nfail} FAIL; the suites {time.time() - t1:.0f} s, in all {time.time() - t0:.0f} s'
          + (': FAILED ' + ' '.join(failed) if failed else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
