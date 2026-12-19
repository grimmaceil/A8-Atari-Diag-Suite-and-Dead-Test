#!/usr/bin/env python3
"""Simulator slots shared by every suite, on this machine and on others.

allsuites.py starts a broker (serve) that owns the slots of every bench
machine: this one's and each remote's. A suite's check calls run(cmd) in
place of subprocess.run for each simulator (sim.py): it asks the broker for
a slot, holds it while the simulator runs, and lets it go when done (the
socket's close gives it back, so a check that dies can't keep a slot).
With no broker (a suite run alone) run() is subprocess.run, as before.

A remote slot runs the same sim.py on its machine through ssh and
tools/simremote.py: every path in the arguments is mapped to that machine's
copy (the repo's, synced by allsuites.py before the run; the ROM share's,
mirrored once), a file that exists only here (a temporary or build/scratch
image) is sent with the job, and a file the run writes (--events) comes
back to its own path here. The simulator counts time in CPU cycles, not by
the clock, so its output is the same wherever it runs: allsuites.py
--verify checks that, check by check.

The machines are in a file outside git (.superpowers/bench-hosts.json; no
network names in the repo), each with its physical cores less one as its
slots (one core left for the machine's own work: the hub's suites, ssh):

  {"hosts": [
    {"name": "local", "slots": 11},
    {"name": "NAME", "ssh": "SSH-HOST", "slots": 27,
     "root": "/remote/copy/of/the/repo", "share": "/remote/copy/of/the/ROM/share",
     "python": "/path/to/pypy3 or python3", "pythonpath": "/dir/with/py65",
     "helper": "python3"}]}

The least time: every check asks for its slot with its work (suitepool.each:
the longest first, from the last run's durations.json), the broker serves
the longest waiting first across every suite and gives it the free slot that
finishes it soonest (the machines in order of their measured speed), and
writes each check's time and machine for the next run (allsuites.py).
"""
import base64
import heapq
import itertools
import json
import os
import shutil
import socket
import socketserver
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARE = os.environ.get('ATARI_SHARE', '//nas/share/ATARI800')
HOSTSFILE = ROOT / '.superpowers' / 'bench-hosts.json'
# the last bench run's build/suites/durations.json, kept beside the hosts file
# (outside git, outside build/): bench.py brings it back after a run and puts it
# on the hub before the next
DURFILE = ROOT / '.superpowers' / 'bench-durations.json'


def hosts(path=None):
    """The bench machines from the hosts file, or [] if there is none."""
    p = Path(path or os.environ.get('SIMPOOL_HOSTS') or HOSTSFILE)
    return json.loads(p.read_text())['hosts'] if p.is_file() else []


def durations():
    """The last run's times: {check (its suite's tag/its name): [seconds, machine]}."""
    return json.loads(DURFILE.read_text()) if DURFILE.exists() else {}


def slowness(d):
    """{machine: its seconds a check over the median machine's}: its median
    check's time over every check's median. The broker gives each check
    whichever slot frees, so every machine runs the same mix of checks; the
    median, not the mean, so the few longest, which start the run on the
    fastest machine, don't count."""
    if not d:
        return {}
    med = statistics.median(s for s, _ in d.values())
    return {m: statistics.median(s for s, n in d.values() if n == m) / med
            for m in {n for _, n in d.values()}}


# ---------------------------------------------------------------- the broker

class Broker:
    """The slots. take(work) blocks until its check is the longest waiting
    (work: its seconds on the median machine, inf if never timed; ties:
    first come) and a slot is free, then gives it the free slot that
    finishes it soonest: the first machine in order with one free (machines
    listed fastest first: allsuites.py sorts them by slowness()). give()
    returns the slot and keeps the check's time and machine (done: the
    next durations.json). Counts each machine's checks and busy time."""

    def __init__(self, machines):
        self.order = [h['name'] for h in machines]
        self.slots = {h['name']: int(h['slots']) for h in machines}
        self.free = dict(self.slots)
        self.jobs = {n: 0 for n in self.order}
        self.busy = {n: 0.0 for n in self.order}
        self.done = {}                      # check: [seconds, machine]
        self.wait = []                      # heap: (-work, arrival) of each waiting check
        self.seq = itertools.count()
        self.cv = threading.Condition()
        self.t0 = self.t1 = time.monotonic()    # the broker's start, the last slot back

    def take(self, work):
        with self.cv:
            me = (-work, next(self.seq))
            heapq.heappush(self.wait, me)
            while self.wait[0] != me or not any(self.free.values()):
                self.cv.wait()
            heapq.heappop(self.wait)
            n = next(n for n in self.order if self.free[n])
            self.free[n] -= 1
            self.jobs[n] += 1
            self.cv.notify_all()            # the next longest: another free slot?
            return n

    def give(self, n, secs, check):
        with self.cv:
            self.free[n] += 1
            self.busy[n] += secs
            if check:                       # a check's runs add up (one run each, so far)
                self.done[check] = [round(self.done.get(check, [0])[0] + secs, 2), n]
            self.t1 = time.monotonic()
            self.cv.notify_all()

    def report(self):
        """The run's end line: the makespan (the broker's start to its last
        slot back) against all slots busy (the work over the slots), the
        slot-minutes idle, each machine's busy seconds a slot, its checks and
        their mean (its speed: whether its slots move by one), the longest
        check (the floor on the makespan)."""
        span, cap, work = self.t1 - self.t0, sum(self.slots.values()), sum(self.busy.values())
        c, (s, m) = max(self.done.items(), key=lambda x: x[1][0], default=('-', (0, '-')))
        return (f'makespan {span:.0f} s, idle {(cap * span - work) / 60:.0f} slot-min, per machine: '
                + ', '.join(f'{n} busy {self.busy[n] / self.slots[n]:.0f} s of {span:.0f} '
                            f'({self.slots[n]} slots, {self.jobs[n]} checks, '
                            f'{self.jobs[n] and self.busy[n] / self.jobs[n]:.1f} s each)'
                            for n in self.order)
                + f'; all slots busy: {work / cap:.0f} s; the longest check {c} {s:.0f} s on {m}')


def serve(machines):
    """Start the broker on a free port of 127.0.0.1 (a daemon thread): the
    (Broker, 'host:port') to put in SIMPOOL for the suites."""
    broker = Broker(machines)

    class Slot(socketserver.StreamRequestHandler):
        def handle(self):
            got = self.rfile.readline().decode().strip().split(maxsplit=2)    # GET work [check]
            if got[:1] != ['GET']:
                return
            name = broker.take(float(got[1]))
            t0 = time.monotonic()
            try:
                self.wfile.write(name.encode() + b'\n')
                self.wfile.flush()
                self.rfile.read()           # until the client closes: done
            finally:
                broker.give(name, time.monotonic() - t0, ''.join(got[2:]))

    class Server(socketserver.ThreadingTCPServer):
        daemon_threads = True
        allow_reuse_address = True
        request_queue_size = 512

    srv = Server(('127.0.0.1', 0), Slot)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return broker, f'127.0.0.1:{srv.server_address[1]}'


# ---------------------------------------------------------------- the client

_DOWN = set()                               # remotes that failed in this process
RUNTIME = [0.0]     # seconds this process's simulators ran (not waiting for a slot):
                    # suitepool.each times a check by it
CHECK = 'inf'       # 'work check' of the check this process runs, sent with its GET
                    # (suitepool.each sets it; else inf: the longest, not kept)


def run(cmd):
    """subprocess.run(cmd, capture_output=True, text=True) for a simulator
    run (cmd: [python, .../sim.py, args...]), in a broker's slot when
    SIMPOOL names one, on whichever machine that slot is."""
    addr = os.environ.get('SIMPOOL')
    t0 = time.monotonic()
    if not addr:
        try:
            return subprocess.run(cmd, capture_output=True, text=True)
        finally:
            RUNTIME[0] += time.monotonic() - t0
    host, port = addr.rsplit(':', 1)
    s = socket.create_connection((host, int(port)))
    try:
        s.sendall(f'GET {CHECK}\n'.encode())
        name = _line(s)
        t0 = time.monotonic()                   # the slot's: from here it runs
        machine = next((h for h in hosts() if h['name'] == name), None)
        if machine is None or name == 'local' or name in _DOWN:
            return subprocess.run(cmd, capture_output=True, text=True)
        try:
            if os.environ.get('SIMPOOL_VERIFY'):
                return verify(machine, cmd)
            return remote(machine, cmd)
        except RemoteError as e:
            _DOWN.add(name)
            print(f'simpool: {name} failed ({e}); this check and the rest of this '
                  f'process run here', file=sys.stderr)
            return subprocess.run(cmd, capture_output=True, text=True)
    finally:
        RUNTIME[0] += time.monotonic() - t0
        # The slot goes back when the broker reads the end of the stream:
        # shutdown sends it at once. (socket.close() alone waits for every
        # makefile() object of the socket to be freed, which PyPy does late:
        # the slots were never given back, every check waited, 2026-12-06.)
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        s.close()


def _line(s):
    """One line from the socket, read a byte at a time (no makefile())."""
    got = b''
    while not got.endswith(b'\n'):
        c = s.recv(1)
        if not c:
            break
        got += c
    return got.decode().strip()


class RemoteError(Exception):
    pass


def _py(machine):
    """The machine's helper Python, quoted for its shell (sh or cmd.exe)."""
    return f'"{machine.get("helper", "python3")}"'

# simremote.py put in place by Python alone (the first sync, any system)
_BOOT = ('-c "import os,sys;p=sys.argv[1];os.makedirs(os.path.dirname(p),exist_ok=True);'
         "open(p,'wb').write(sys.stdin.buffer.read())\"")


def verify(machine, cmd):
    """allsuites.py --verify: the run here and on the machine, compared
    (exit status, output, the files it wrote); the local result is the one
    used. One line per run in build/suites/verify/<pid>.txt: SAME or DIFF."""
    here = subprocess.run(cmd, capture_output=True, text=True)
    _, _, outs = mapped(machine, cmd[2:])
    mine = {n: p.read_bytes() if p.exists() else None for n, p in outs.items()}
    there = remote(machine, cmd)
    theirs = {n: p.read_bytes() if p.exists() else None for n, p in outs.items()}
    same = (here.returncode, here.stdout, mine) == (there.returncode, there.stdout, theirs)
    for n, p in outs.items():                   # the local run's files back in place
        if mine[n] is not None:
            p.write_bytes(mine[n])
    d = ROOT / 'build' / 'suites' / 'verify'
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f'{os.getpid()}.txt', 'a', encoding='utf-8') as f:
        f.write(f"{'SAME' if same else 'DIFF'} {machine['name']} {' '.join(cmd[2:])}\n")
    return here


def _forms(p):
    """A path's spellings in arguments: backslashes and slashes."""
    p = str(p)
    return {p, p.replace('\\', '/'), p.replace('/', '\\')}


def mapped(machine, args):
    """(args for the remote machine, {name: bytes} to send, {name: local
    path} to bring back). Each comma-separated part of an argument is looked
    at from the first place a local path starts in it."""
    root = machine['root'].rstrip('/')
    share = machine['share'].rstrip('/')
    scratch = _forms(ROOT / 'build' / 'scratch')
    prefixes = [(f, 'root') for f in _forms(ROOT)] + [(f, 'share') for f in _forms(SHARE)]
    prefixes += [(f, 'temp') for f in _forms(tempfile.gettempdir())]
    prefixes.sort(key=lambda x: -len(x[0]))
    inputs, outputs, out = {}, {}, []
    for a in args:
        parts = []
        for part in a.split(','):
            hits = [(part.lower().find(f.lower()), f, k) for f, k in prefixes]
            hits = [h for h in hits if h[0] >= 0]
            if not hits:
                parts.append(part)
                continue
            i, f, kind = min(hits, key=lambda h: (h[0], -len(h[1])))
            head, path = part[:i], part[i:]
            local = Path(path)
            in_scratch = any(path.lower().startswith(s.lower()) for s in scratch)
            if kind == 'share':
                parts.append(head + share + path[len(f):].replace('\\', '/'))
            elif kind == 'root' and not in_scratch and local.exists():
                parts.append(head + root + path[len(f):].replace('\\', '/'))
            else:
                name = f'f{len(inputs) + len(outputs)}-{local.name}'
                if local.is_file():
                    inputs[name] = local.read_bytes()
                else:
                    outputs[name] = local
                parts.append(head + '{JOB}/' + name)
        out.append(','.join(parts))
    return out, inputs, outputs


def remote(machine, cmd):
    """Run sim.py (cmd[1]) with cmd[2:] on a remote machine: a
    CompletedProcess as subprocess.run's (text)."""
    args, inputs, outputs = mapped(machine, cmd[2:])
    job = {'python': machine['python'], 'pythonpath': machine.get('pythonpath', ''),
           'root': machine['root'], 'args': args,
           'inputs': {n: base64.b64encode(b).decode('ascii') for n, b in inputs.items()},
           'outputs': list(outputs)}
    ssh = shutil.which('ssh') or 'ssh'
    proc = subprocess.run([ssh, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', machine['ssh'],
                           f'{_py(machine)} {machine["root"]}/tools/simremote.py'],
                          input=json.dumps(job).encode('utf-8'), capture_output=True)
    if proc.returncode:
        raise RemoteError(f'ssh exit {proc.returncode}: '
                          f'{proc.stderr.decode("utf-8", "replace").strip()[-200:]}')
    try:
        res = json.loads(proc.stdout.decode('utf-8'))
    except ValueError as e:
        raise RemoteError(f'no result: {e}')
    for name, data in res['files'].items():
        outputs[name].write_bytes(base64.b64decode(data))
    # text as subprocess.run(text=True) gives it here: a Windows machine's CR LF as LF
    return subprocess.CompletedProcess(cmd, res['returncode'], res['stdout'].replace('\r\n', '\n'),
                                      res['stderr'].replace('\r\n', '\n'))


# ---------------------------------------------------------------- the sync

def sync(machine, log=print, dirs=('tools', 'build'), files=()):
    """Copy dirs (tools/ and build/; never build/suites, build/scratch or
    build/check-times, which each machine keeps for itself) and files (at
    the repo's top) to the machine's copy of the repo, and the ROM share's
    _sysroms and palettes once. Returns the seconds it took."""
    import io
    import tarfile
    t0 = time.monotonic()
    ssh = shutil.which('ssh') or 'ssh'

    def ssh_run(command, data=None):
        return subprocess.run([ssh, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
                               machine['ssh'], command], input=data, capture_output=True)

    def send(files, dest, base):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode='w') as tar:
            for f in files:
                tar.add(f, arcname=f.relative_to(base).as_posix(), recursive=False)
        p = ssh_run(f'{_py(machine)} {machine["root"]}/tools/simremote.py untar {dest}',
                    buf.getvalue())
        if p.returncode:
            raise RemoteError(f'sync to {machine["name"]}: {p.stderr.decode(errors="replace")[-200:]}')

    helper = ROOT / 'tools' / 'simremote.py'
    p = ssh_run(f'{_py(machine)} {_BOOT} {machine["root"]}/tools/simremote.py', helper.read_bytes())
    if p.returncode:
        raise RemoteError(f'{machine["name"]}: simremote.py not put in place: '
                          f'{p.stderr.decode(errors="replace")[-200:]}')

    skip = {ROOT / 'build' / d for d in ('suites', 'scratch', 'check-times')}
    tree = [f for d in dirs for f in (ROOT / d).rglob('*')
            if f.is_file() and '__pycache__' not in f.parts
            and not any(s in f.parents for s in skip)]
    send(tree + [ROOT / f for f in files if (ROOT / f).is_file()], machine['root'], ROOT)
    marker = f"{machine['share']}/_sysroms"
    have = ssh_run(f'{_py(machine)} {machine["root"]}/tools/simremote.py isdir {marker}')
    if have.returncode:
        share = Path(SHARE)               # (here: the network share, or a hub's copy)
        roms = [f for f in (share / '_sysroms').iterdir() if f.is_file()]
        roms += [share / n for n in ('ntsc.act', 'pal.act') if (share / n).exists()]
        send(roms, machine['share'], share)
        log(f'  {machine["name"]}: the ROM share mirrored ({len(roms)} files)')
    return time.monotonic() - t0


# ---------------------------------------------------------------- the self-check

def _job(i):
    """(a process of selfcheck) one stand-in check: a slot, a tiny run."""
    return run([sys.executable, '-c', 'pass']).returncode


def selfcheck(slots=4, checks=60, workers=20):
    """More checks than slots, from a pool of processes, as the suites ask:
    every check must get a slot and give it back (under this Python: PyPy
    frees objects late, CPython at once). Prints PASS or FAIL; exit 1 on
    FAIL."""
    from concurrent.futures import ProcessPoolExecutor
    broker, addr = serve([{'name': 'local', 'slots': slots}])
    os.environ['SIMPOOL'] = addr
    os.environ['SIMPOOL_HOSTS'] = os.devnull
    t0 = time.monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        fut = ex.map(_job, range(checks))
        try:
            got = list(fut)
        except Exception as e:
            got = [e]
    ok = got == [0] * checks and broker.free['local'] == slots
    print(f'simpool self-check ({sys.implementation.name}): {checks} checks, {slots} slots, '
          f'{workers} workers: {"PASS" if ok else "FAIL"} ({time.monotonic() - t0:.1f} s; '
          f'slots free at the end {broker.free["local"]} of {slots})')
    return ok


if __name__ == '__main__':
    if sys.argv[1:] != ['--selfcheck']:
        sys.exit('python tools/simpool.py --selfcheck')
    sys.exit(0 if selfcheck() else 1)
