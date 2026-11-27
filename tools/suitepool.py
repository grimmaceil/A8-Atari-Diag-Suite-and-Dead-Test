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

MAXJOBS = 61            # Windows: no more processes than this in one pool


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


def each(fn, items, jobs=None):
    """fn(item) for every item, jobs at once (None: one per core), its
    results in the items' order, each as soon as it and those before it are
    done. fn: at its module's top level; it and the items picklable. One
    job, or one item: no pool, in this process."""
    items = list(items)
    n = min(jobs or os.cpu_count() or 1, MAXJOBS, len(items))
    if n <= 1:
        for item in items:
            yield fn(item)
        return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=n) as ex:
        yield from ex.map(fn, items)
