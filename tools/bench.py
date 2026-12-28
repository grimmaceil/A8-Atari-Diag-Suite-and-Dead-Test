#!/usr/bin/env python3
"""Every suite on the bench hub, from here: the machine with the cores and
the memory runs them, this one only builds and watches.

  python tools/bench.py                       the suites on build/ as it is here
  python tools/bench.py --build               build on the hub first (MADS 2.1.9 there, compiled
                                              from its release commit: byte-identical output),
                                              the result copied back here; no deploy
  python tools/bench.py --build --deploy      the same, the build number raised first (build.py
                                              --bumponly here) and the build deployed from here
                                              (build.py --deployonly) before the suites
  python tools/bench.py [--build] --only 'op-suite-*' deadtest-static
                                              only the checks and one-process suites these
                                              names or patterns match (allsuites.py --only;
                                              always the last option), logged as "part"
  python tools/bench.py --verify              allsuites.py --verify on the hub
  python tools/bench.py --attach              watch a run already going (after
                                              this machine restarted, say)

In order (plan()): with --deploy, build.py's build number raised here
(build.py --bumponly), so the hub builds the new number; tools/, src/, docs/
and the top's README.md and CHANGELOG.md copied to the hub's copy of the repo
(simpool.sync), with build/ too unless --build; with --build, build.py on the
hub, then its carts/, cassettes/, disks/, disk-set/ and build/ copied back
here and, with --deploy, deployed from here (build.py --deployonly: the share
is this machine's; a build or a deploy that fails puts the number back).
Without --deploy nothing is deployed (--nodeploy is still taken: it changes
nothing);
the hub's own hosts file written (its slots as "local", the other bench
machines after it) with the last run's times (.superpowers/bench-durations.json:
the longest checks first, each machine by its speed); then allsuites.py
started on the hub DETACHED (setsid,
nohup: it goes on if this machine restarts or the network drops), under the
hub's Python (PyPy where it gives the same output: allsuites.py --verify).
This machine then follows the hub's log (build/bench-run.log there) and,
when the run ends, copies the hub's build/suites/ back to build/suites/
here, its durations.json kept as .superpowers/bench-durations.json (outside
git and build/: the next run's). Exit status: allsuites.py's.

The machines: simpool.py's hosts file (.superpowers/bench-hosts.json, not in
git), with "hub": the name of the machine that runs the suites.

The shared run log (RUNLOG, ~/.atari-bench/runs.log on this machine, the one
that starts every bench run): the A8PicoCart repo's tests/bench.py uses the
same machines and the same log, so the two never run at once. Before it uses
the machines a run waits while the log has an open run (a START with no END,
not stale: stale once now > eta + (eta - start)), then writes
  <time> START <id> diag suites eta <time>
(eta from the length of the last diag END whose rc is a number, a run that ran
through; a failed or interrupted one is skipped; 360 s with none), and when it is done
  <time> END <id> diag suites rc <exit status, or failed> <seconds>s
Times are local ISO, to the second; id is <unix start>-<pid>. A run stopped
here while following (Ctrl-C) writes no END: it goes on on the hub, and
--attach writes the END of the open diag START when it sees the run done.
Only this script writes the log: allsuites.py run directly isn't covered.
tools/ghdl/crosscheck.py (the fault core's GHDL runs on the same machines)
writes its lines through run_begin() and run_end() here, as suite ghdl.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

import simpool

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
SSH = shutil.which('ssh') or 'ssh'
BUILDPY = TOOLS / 'build.py'
VERLINE = re.compile(rb"^VERSION = '[\d.]+'", re.M)
RUNLOG = Path(os.environ.get('ATARI_BENCH_RUNLOG') or Path.home() / '.atari-bench' / 'runs.log')
REPO, SUITE, ETA0, WAITSTEP = 'diag', 'suites', 360, 30
ETAOF = {'part': 'suites'}      # a part may be any length: a full run's, or a long one after a short one is stale and let in on


def _iso(t):
    return time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(t))


def _when(s):
    return time.mktime(time.strptime(s, '%Y-%m-%dT%H:%M:%S'))


def runlog():
    """The log's events: dicts with t, ev, id, repo, suite and (START) eta or
    (END) rc and secs. A line that doesn't parse is skipped."""
    out = []
    try:
        lines = RUNLOG.read_text(encoding='utf-8').splitlines()
    except FileNotFoundError:
        return out
    for line in lines:
        w = line.split()
        try:
            e = {'t': _when(w[0]), 'ev': w[1], 'id': w[2], 'repo': w[3], 'suite': w[4]}
            if w[1] == 'START' and w[5] == 'eta':
                e['eta'] = _when(w[6])
            elif w[1] == 'END' and w[5] == 'rc':
                e['rc'], e['secs'] = w[6], int(w[7].rstrip('s'))
            else:
                continue
        except (IndexError, ValueError):
            continue
        out.append(e)
    return out


def open_runs(now=None):
    """The open runs: STARTs with no END of their id, not stale."""
    now = time.time() if now is None else now
    ev = runlog()
    ended = {e['id'] for e in ev if e['ev'] == 'END'}
    return [e for e in ev if e['ev'] == 'START' and e['id'] not in ended
            and not now > e['eta'] + (e['eta'] - e['t'])]


def run_note(line):
    RUNLOG.parent.mkdir(parents=True, exist_ok=True)
    with open(RUNLOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def run_begin(eta=None):
    """Wait while another run is open, then write this run's START: its id.
    eta: the run's length in seconds, from a caller that knows it (the GHDL
    runs of tools/ghdl/crosscheck.py, repo diag, suite ghdl: their length
    is their arguments'); without it, the last such run's."""
    told = None
    while True:
        busy = open_runs()
        if not busy:
            break
        now = sorted((e['repo'], e['suite'], e['t'], e['eta']) for e in busy)
        if now != told:
            print('bench: waiting for ' + '; '.join(
                f"{r} {s} (started {time.strftime('%H:%M', time.localtime(t))}, "
                f"ETA {time.strftime('%H:%M', time.localtime(eta))})" for r, s, t, eta in now),
                flush=True)
            told = now
        time.sleep(WAITSTEP)
    last = [e['secs'] for e in runlog() if e['ev'] == 'END' and e['repo'] == REPO
            and e['suite'] == ETAOF.get(SUITE, SUITE) and e['rc'].lstrip('-').isdigit()]   # ran through: rc a number
    t = time.time()
    rid = f'{int(t)}-{os.getpid()}'
    run_note(f'{_iso(t)} START {rid} {REPO} {SUITE} eta '
             f'{_iso(t + (eta if eta is not None else last[-1] if last else ETA0))}')
    return rid, t


def run_end(rid, t0, rc):
    t = time.time()
    run_note(f'{_iso(t)} END {rid} {REPO} {SUITE} rc {rc} {int(t - t0)}s')


def plan(args):
    """The steps for these arguments, in order (main runs them): 'bump'
    (build.py --bumponly here), 'sync', 'build' (on the hub), 'deploy'
    (build.py --deployonly here), 'start', 'follow', 'fetch'. Only --build
    with --deploy deploys (and raises the number)."""
    if '--attach' in args:
        return ['follow', 'fetch']
    build, deploy = '--build' in args, '--build' in args and '--deploy' in args
    return ((['bump'] if deploy else []) + ['sync'] + (['build'] if build else [])
            + (['deploy'] if deploy else []) + ['start', 'follow', 'fetch'])


def put_back(line):
    """build.py's VERSION line made line again (a build or deploy that
    failed after the bump: no number lost)."""
    BUILDPY.write_bytes(VERLINE.sub(lambda m: line, BUILDPY.read_bytes(), count=1))
    print(f'build.py: {line.decode()} again', flush=True)


def step(what, cmd):
    """A step here, by itself; exit 1 if it failed."""
    print(f'{what}: {" ".join(cmd)}', flush=True)
    if subprocess.run([sys.executable, str(TOOLS / cmd[0]), *cmd[1:]], cwd=ROOT).returncode:
        sys.exit(f'{what}: FAILED')


def on(hub, command, data=None):
    """A command on the hub: the CompletedProcess (stdout as bytes)."""
    return subprocess.run([SSH, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
                           '-o', 'ServerAliveInterval=15', hub['ssh'], command],
                          input=data, capture_output=True)


def state(hub):
    """'running', 'done N' (allsuites.py's exit status) or 'none'."""
    b = f"{hub['root']}/build"
    got = on(hub, f'if [ -f {b}/bench-run.rc ]; then echo done $(cat {b}/bench-run.rc); '
                  f'elif [ -f {b}/bench-run.pid ] && kill -0 $(cat {b}/bench-run.pid) 2>/dev/null; '
                  f'then echo running; else echo none; fi')
    return got.stdout.decode().strip() if got.returncode == 0 else 'unreachable'


def start(hub, cfg, verify, only=()):
    """The run started on the hub, detached."""
    if state(hub) == 'running':
        sys.exit(f'a run is already going on {hub["name"]}: python tools/bench.py --attach')
    # the hosts file, the hub as "local" (allsuites.py orders the machines by their
    # speed in the last run; one not yet timed keeps its place: list the fastest first),
    # and the last run's times (simpool.DURFILE: the longest checks first, {} before the first)
    mine = json.dumps({'hosts': [{'name': 'local', 'slots': hub['slots']} if h['name'] == hub['name'] else h
                                 for h in cfg['hosts'] if h['name'] != 'local']})
    root = hub['root']
    dur = simpool.DURFILE.read_bytes() if simpool.DURFILE.exists() else b'{}'
    if on(hub, f'mkdir -p {root}/.superpowers && cat > {root}/.superpowers/bench-hosts.json',
          mine.encode()).returncode or \
            on(hub, f'cat > {root}/.superpowers/{simpool.DURFILE.name}', dur).returncode:
        sys.exit(f'{hub["name"]}: its hosts file or times not written')
    env = f"ATARI_SHARE={hub['share']} PYTHONPATH={hub.get('pythonpath', '')}"
    run = (f"{env} {hub['python']} tools/allsuites.py"
           + (' --verify' if verify else '')
           + (' --only ' + ' '.join(f'"{p}"' for p in only) if only else ''))   # (in sh -c's quotes)
    b = f'{root}/build'
    go = (f'cd {root} && rm -f {b}/bench-run.rc {b}/bench-run.log && '
          f'setsid nohup sh -c \'{run} > {b}/bench-run.log 2>&1; echo $? > {b}/bench-run.rc\' '
          f'< /dev/null > /dev/null 2>&1 & echo $! > {b}/bench-run.pid')
    if on(hub, go).returncode:
        sys.exit(f'{hub["name"]}: the run did not start')
    print(f'{hub["name"]}: the suites started (detached; python tools/bench.py --attach '
          f'follows it again)', flush=True)


def follow(hub):
    """The hub's log, here as it grows, until the run ends: its exit status.
    A dropped connection is waited out."""
    log = f"{hub['root']}/build/bench-run.log"
    seen = 0
    while True:
        st = state(hub)
        got = on(hub, f'tail -c +{seen + 1} {log} 2>/dev/null')
        if got.returncode == 0 and got.stdout:
            sys.stdout.write(got.stdout.decode('utf-8', 'replace'))
            sys.stdout.flush()
            seen += len(got.stdout)
        if st.startswith('done'):
            return int(st.split()[1])
        if st == 'none':
            sys.exit(f'no run on {hub["name"]} (it ended without a result?)')
        time.sleep(10)


def build_on(hub):
    """build.py on the hub (--nodeploy: never a deploy there, whatever
    build.py it has), with nothing of another branch's build left; its release folders and build/ (not build/suites,
    scratch or check-times) copied back here."""
    t0 = time.time()
    got = on(hub, f"cd {hub['root']} && find carts cassettes disks disk-set build -type f "
                  f"-not -path 'build/suites/*' -not -path 'build/scratch/*' -not -path 'build/check-times/*' -delete; "
                  f"ATARI_SHARE={hub['share']} {hub.get('helper', 'python3')} "
                  f"tools/build.py --nodeploy > build/bench-build.log 2>&1; echo $?; "
                  f"tail -5 build/bench-build.log")
    out = got.stdout.decode('utf-8', 'replace').splitlines()
    if got.returncode or not out or out[0].strip() != '0':
        sys.exit(f'build on {hub["name"]}: FAILED\n' + '\n'.join(out[1:]))
    print(f'build on {hub["name"]}: done, {time.time() - t0:.0f} s', flush=True)
    got = on(hub, f"cd {hub['root']} && tar cf - carts cassettes disks disk-set "
                  f"--exclude=build/suites --exclude=build/scratch --exclude=build/check-times build")
    if got.returncode:
        sys.exit(f'build on {hub["name"]}: its files not copied back')
    with tarfile.open(fileobj=io.BytesIO(got.stdout)) as tar:
        tar.extractall(ROOT, filter='data')
    print(f'build on {hub["name"]}: carts/, cassettes/, disks/, disk-set/ and build/ copied back', flush=True)


def fetch(hub):
    """The hub's build/suites/ copied back here; its durations.json (each
    check's time and machine) kept as simpool.DURFILE for the next run."""
    got = on(hub, f"cd {hub['root']}/build && tar cf - suites")
    if got.returncode:
        print(f'build/suites/ NOT copied back from {hub["name"]}', file=sys.stderr)
        return
    out = ROOT / 'build'
    shutil.rmtree(out / 'suites', ignore_errors=True)
    with tarfile.open(fileobj=io.BytesIO(got.stdout)) as tar:
        tar.extractall(out, filter='data')
    if (out / 'suites' / 'durations.json').exists():     # (none until a run's broker has ended)
        new = json.loads((out / 'suites' / 'durations.json').read_text())   # (a part's over the rest)
        simpool.DURFILE.write_text(json.dumps(simpool.durations() | new, indent=0, sort_keys=True))
    print(f'build/suites/ copied back from {hub["name"]}')


def main():
    args, only = sys.argv[1:], []
    if '--only' in args:
        global SUITE
        i = args.index('--only')
        only, SUITE = args[i + 1:], 'part'      # (the log's: a part's length is no full run's ETA)
        del args[i:]
        if not only or any(re.search(r'[^\w.*?\[\]-]', p) for p in only):
            sys.exit(__doc__)
    if [a for a in args if a not in ('--build', '--deploy', '--nodeploy', '--verify', '--attach')] \
            or ('--deploy' in args and '--build' not in args):
        sys.exit(__doc__)
    if not simpool.HOSTSFILE.exists():
        sys.exit(f'no bench hosts file ({simpool.HOSTSFILE}): allsuites.py runs here')
    cfg = json.loads(simpool.HOSTSFILE.read_text())
    hub = next((h for h in cfg['hosts'] if h['name'] == cfg.get('hub')), None)
    if hub is None:
        sys.exit('the hosts file names no "hub" among its hosts')
    t0 = time.time()
    steps = plan(args)
    if 'start' not in steps:            # --attach: the open diag START's END, when done
        mine = [e for e in runlog() if e['ev'] == 'START' and e['repo'] == REPO
                and e['id'] not in {x['id'] for x in runlog() if x['ev'] == 'END'}]
        rc = follow(hub)
        fetch(hub)
        if mine:
            run_end(mine[-1]['id'], mine[-1]['t'], rc)
        print(f'bench: exit {rc}, {time.time() - t0:.0f} s here')
        sys.exit(rc)
    rid, t0 = run_begin()
    old = None
    try:
        if 'bump' in steps:
            old = VERLINE.search(BUILDPY.read_bytes())[0]
            step('bump', ['build.py', '--bumponly'])
        if 'sync' in steps:
            secs = simpool.sync(hub, dirs=('tools', 'src', 'docs', '.superpowers/sysroms')
                                + (() if 'build' in steps else ('build',)),
                                files=('README.md', 'CHANGELOG.md'))
            print(f'{hub["name"]}: the tree copied, {secs:.0f} s', flush=True)
        if 'build' in steps:
            build_on(hub)
        if 'deploy' in steps:
            print('deploy: build.py --deployonly', flush=True)
            rc = subprocess.run([sys.executable, str(BUILDPY), '--deployonly'], cwd=ROOT).returncode
            if rc in (2, 3):            # refused, or nothing copied: the number not used
                sys.exit(f'deploy: FAILED (exit {rc})')
            if rc:
                print('deploy: some files NOT deployed (the number kept: some are on the share)')
            old = None
        start(hub, cfg, '--verify' in args, only)
    except BaseException:
        if old:
            put_back(old)
        run_end(rid, t0, 'failed')
        raise
    try:
        rc = follow(hub)
    except KeyboardInterrupt:           # it goes on on the hub: no END (--attach writes it)
        raise
    except BaseException:
        run_end(rid, t0, 'failed')
        raise
    fetch(hub)
    run_end(rid, t0, rc)
    print(f'bench: exit {rc}, {time.time() - t0:.0f} s here')
    sys.exit(rc)


if __name__ == '__main__':
    main()
