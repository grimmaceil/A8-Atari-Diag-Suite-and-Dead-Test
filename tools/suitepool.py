#!/usr/bin/env python3
"""The suites' checks, several at once (carttest.py, deadtest.py,
rommaptest.py, disktest.py): one pool of processes, each check its own
simulator. The simulator counts time in CPU cycles, not by the clock, so
checks side by side give the results they give one by one.

  --jobs N    N checks at once (every suite; without it, one per core)

Windows starts each process of the pool as a new Python that imports the
suite again: the function a pool runs is at a module's top level, and a
suite's entry point under `if __name__ == '__main__'`.
"""
import os
import sys

MAXJOBS = 61 if os.name == 'nt' else 512   # Windows: no more processes than 61 in one pool


def jobs_arg(args):
    """(--jobs' N or None, args without it)."""
    args = list(args)
    n = None
    while '--jobs' in args:
        i = args.index('--jobs')
        if i + 1 >= len(args) or not args[i + 1].isdigit() or int(args[i + 1]) < 1:
            sys.exit('--jobs N: N checks at once, 1 or more')
        n = int(args[i + 1])
        del args[i:i + 2]
    return n, args


def ended(proc):
    """[] if a simulator's run (a finished subprocess.run of sim.py, its
    output captured as text) went to its end: exit status 0, and its
    '--- final screen' line in the output. Else its misses (strings), with
    the last line it wrote to stderr: a simulator that died (no image, a
    bad option, an exception, the ROMs' share away) shows nothing, and a
    check that only asks for things not to be seen would pass on it."""
    miss = []
    if proc.returncode:
        miss.append(f'the simulator ended with exit status {proc.returncode}')
    if '--- final screen' not in proc.stdout.splitlines():
        miss.append("the simulator's run didn't reach its end (no '--- final screen' line)")
    if miss:
        err = (proc.stderr or '').strip().splitlines()
        miss[-1] += f': {err[-1].strip()[:200]}' if err else ''
    return miss


def _timed(fn, item, check):
    """(seconds, fn(item)): a pool's job, timed where it ran: the time its
    simulators ran (simpool.RUNTIME, not the time spent waiting for a
    broker's slot), or its whole time if it ran none. check: 'work
    tag/name', sent with each of its slots' GET (simpool.CHECK)."""
    import time
    import simpool
    simpool.CHECK = check
    r0, t0 = simpool.RUNTIME[0], time.monotonic()
    r = fn(item)
    return (simpool.RUNTIME[0] - r0) or (time.monotonic() - t0), r


def _timesfile():
    """build/check-times/<the suite and its switches>.json: each check's last
    run time, so the next run starts the longest first."""
    from pathlib import Path
    tag = '_'.join([Path(sys.argv[0]).stem] + sorted(
        a.lstrip('-') for a in sys.argv[1:] if a.startswith('--') and a != '--jobs'))
    return Path(__file__).resolve().parent.parent / 'build' / 'check-times' / f'{tag}.json'


def each(fn, items, jobs=None):
    """fn(item) for every item, jobs at once (None: one per core), its
    results in the items' order, each as soon as it and those before it are
    done. fn: at its module's top level; it and the items picklable. One
    job, or one item: no pool, in this process.

    The pool starts the longest items first (an item whose [0] is its
    name), so the run's tail is short, and each tells the broker its work
    (simpool.py, from allsuites.py: every suite's checks share every bench
    machine's slots, the longest waiting first). Its work: its time in the
    last bench run (simpool.durations()) over its machine's slowness; else
    its last time in this suite (build/check-times/: the machine unknown,
    on average the same; all a bench has before its first durations.json);
    else the longest (never timed)."""
    import json
    import math
    import simpool
    items = list(items)
    n = min(jobs or os.cpu_count() or 1, MAXJOBS, len(items))
    if n <= 1:
        for item in items:
            yield fn(item)
        return
    from concurrent.futures import ProcessPoolExecutor
    tf = _timesfile()
    try:
        last = json.loads(tf.read_text())
    except (OSError, ValueError):
        last = {}
    def name(i):
        it = items[i]
        return it[0] if isinstance(it, tuple) and it and isinstance(it[0], str) else None
    dur = simpool.durations()
    slow = simpool.slowness(dur)
    keys = [f'{tf.stem}/{name(i)}' for i in range(len(items))]
    work = [dur[k][0] / slow[dur[k][1]] if k in dur else last.get(name(i), math.inf)
            for i, k in enumerate(keys)]
    order = sorted(range(len(items)), key=lambda i: -work[i])
    with ProcessPoolExecutor(max_workers=n) as ex:
        futs = [None] * len(items)
        for i in order:
            futs[i] = ex.submit(_timed, fn, items[i], f'{work[i]:.2f} {keys[i]}')
        times = {}
        for i, f in enumerate(futs):
            secs, r = f.result()
            if name(i) is not None:
                times[name(i)] = round(secs, 2)
            yield r
    try:
        tf.parent.mkdir(parents=True, exist_ok=True)
        tf.write_text(json.dumps({**last, **times}, indent=0, sort_keys=True))
    except OSError:
        pass
