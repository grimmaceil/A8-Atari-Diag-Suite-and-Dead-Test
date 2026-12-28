#!/usr/bin/env python3
"""The build's own deploy rules (the build-number plan's Task 2): only
--deploy deploys, raising the build number; a number never holds two
builds; a deploy prints the known gaps.

  python tools/buildtest.py            every check (about 2 minutes: three builds)
  python tools/buildtest.py NAME ...   only these

Each check that runs tools/build.py runs it in a scratch copy of the tree
(build/scratch/buildtest/<check>/: tools/, src/, docs/, README.md and
CHANGELOG.md, as bench.py copies them to the hub), with ATARI_DEPLOY_DIR a
folder there in place of the share. So this tree's build.py, release
folders and build/ are never touched; its VERSION line is read before the
checks and after them all the same, and put back if it moved.
bench-no-deploy builds nothing: bench.py's plan for its arguments.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
SCRATCH = ROOT / 'build' / 'scratch' / 'buildtest'
sys.path.insert(0, str(TOOLS))
VERLINE = re.compile(rb"^VERSION = '([\d.]+)'", re.M)
RELEASE = ('carts', 'cassettes', 'disks', 'disk-set')


def version(tree):
    """tree's build.py's VERSION ('0.16.1')."""
    return VERLINE.search((tree / 'tools' / 'build.py').read_bytes())[1].decode()


def set_version(tree, v):
    """tree's build.py's VERSION line made v (its line ending kept)."""
    p = tree / 'tools' / 'build.py'
    b = p.read_bytes()
    m = VERLINE.search(b)
    p.write_bytes(b[:m.start(1)] + v.encode() + b[m.end(1):])


def tree(name, ver='0.16.1'):
    """A fresh scratch copy of the tree for check name, its VERSION ver,
    and its deploy folder (empty): (the tree, the folder)."""
    t = SCRATCH / name
    shutil.rmtree(t, ignore_errors=True)
    skip = shutil.ignore_patterns('__pycache__')
    for d in ('tools', 'src', 'docs'):
        shutil.copytree(ROOT / d, t / d, ignore=skip)
    for f in ('README.md', 'CHANGELOG.md'):
        shutil.copy2(ROOT / f, t / f)
    set_version(t, ver)
    dep = t / 'deployed'
    dep.mkdir()
    return t, dep


class NotSafe(Exception):
    """A build.py that wouldn't deploy to the scratch folder: never run."""


def safe(t, dep):
    """t's build.py, imported (nothing built) with ATARI_DEPLOY_DIR dep:
    its DEPLOY must be dep, or it is never run (a build.py before this rule
    deploys to the share on a plain build)."""
    got = subprocess.run([sys.executable, '-c', 'import build; print(build.DEPLOY)'],
                         cwd=t / 'tools', env=dict(os.environ, ATARI_DEPLOY_DIR=str(dep)),
                         capture_output=True, text=True)
    if got.returncode or Path(got.stdout.strip()) != dep:
        raise NotSafe(f"its build.py doesn't deploy to ATARI_DEPLOY_DIR (build.DEPLOY: "
                      f"{got.stdout.strip() or got.stderr.strip()[-200:]}): not run")


def build(t, dep, *args):
    """t's build.py with args, deploying to dep: (exit status, output).
    Only a build.py that deploys there (safe()) is run."""
    safe(t, dep)
    env = dict(os.environ, ATARI_DEPLOY_DIR=str(dep))
    p = subprocess.run([sys.executable, str(t / 'tools' / 'build.py'), *args], cwd=t, env=env,
                       capture_output=True, text=True, errors='replace')
    return p.returncode, p.stdout + p.stderr


def files(d):
    """d's files: {name: bytes}."""
    return {f.name: f.read_bytes() for f in sorted(d.iterdir()) if f.is_file()}


def released(t, ver):
    """t's release files of version ver, and the ROM map's as a deploy names
    them: their names."""
    names = {f.name for d in RELEASE if (t / d).exists() for f in (t / d).glob(f'*-v{ver}.*')}
    return names | {f'{n}-v{ver}{x}' for n, x in (('diag-rommap', '.car'), ('diag-rommap', '.rom'),
                                                   ('diag-rommap-8mbit', '.bin'))
                    if (t / 'build' / f'{n}{x}').exists()}


def plain_no_deploy():
    """build.py --nodeploy and build.py with no flag: nothing in the deploy
    folder, the number as it was; a plain build says it didn't deploy."""
    t, dep = tree('plain-no-deploy')
    bad = []
    for args in (['--nodeploy'], []):
        rc, out = build(t, dep, *args)
        what = 'build.py ' + ' '.join(args) if args else 'build.py'
        if rc:
            bad.append(f'{what}: exit {rc}: {out[-500:]}')
        if files(dep):
            bad.append(f'{what}: deployed {sorted(files(dep))}')
        if version(t) != '0.16.1':
            bad.append(f"{what}: VERSION {version(t)!r}, not '0.16.1'")
        if 'not deployed (python tools/build.py --deploy)' not in out:
            bad.append(f"{what}: never 'not deployed (python tools/build.py --deploy)'")
    if not released(t, '0.16.1'):
        bad.append('no -v0.16.1 release files built')
    return bad


def deploy_bumps():
    """From 0.16.1, build.py --deploy: VERSION '0.16.2', the deploy folder
    every release file (and the ROM map) at -v0.16.2 and nothing else, and
    the output the known gaps, as deadtest.py lists them, and 'v0.16.2
    deployed'."""
    from deadtest import KNOWN_GAPS
    t, dep = tree('deploy-bumps')
    rc, out = build(t, dep, '--deploy')
    bad = [] if rc == 0 else [f'exit {rc}: {out[-500:]}']
    if version(t) != '0.16.2':
        bad.append(f"VERSION {version(t)!r}, not '0.16.2'")
    want, got = released(t, '0.16.2'), set(files(dep))
    if not want or got != want:
        bad.append(f'deployed {sorted(got)}, not the -v0.16.2 release files {sorted(want)}')
    gaps = (f'KNOWN GAPS ({len(KNOWN_GAPS)}): {" ".join(KNOWN_GAPS)}' if KNOWN_GAPS
            else 'KNOWN GAPS (0)')    # (build.py's own line with none listed)
    for line in (gaps, 'v0.16.2 deployed'):
        if line not in out.splitlines():
            bad.append(f'never the line {line!r}')
    return bad


def deploy_fail_restores():
    """A deliberate assembly error (in the scratch tree's src/, never this
    tree's): build.py --deploy exits non-zero, VERSION still '0.16.1',
    nothing deployed."""
    t, dep = tree('deploy-fail-restores')
    asm = t / 'src' / 'tape1' / 'main.asm'
    asm.write_bytes(asm.read_bytes() + b'\t.error "buildtest: a deliberate assembly error"\n')
    rc, out = build(t, dep, '--deploy')
    bad = [] if rc else ['exit 0: the build went on past the error']
    if 'buildtest: a deliberate assembly error' not in out:
        bad.append("the error not in the output (another failure?): " + out[-500:])
    if version(t) != '0.16.1':
        bad.append(f"VERSION {version(t)!r}, not put back to '0.16.1'")
    if files(dep):
        bad.append(f'deployed {sorted(files(dep))}')
    return bad


def deploy_same_number_refuses():
    """build.py --deployonly where the deploy folder holds a release file of
    this number with one byte changed: exit 2, the folder unchanged (no
    other file copied, that one as it was). And where it holds the same
    bytes (the cover): exit 0, every file copied."""
    t, dep = tree('deploy-same-number-refuses')
    rel = {'carts': ['diag-cart-8mbit-v0.16.1.car', 'diag-deadtest-v0.16.1.rom'],
           'cassettes': ['diag-8k-01-ram-v0.16.1.cas'], 'disks': ['diag-disk-v0.16.1.atr']}
    for d, names in rel.items():
        (t / d).mkdir()
        for i, n in enumerate(names):
            (t / d / n).write_bytes(bytes(range(i, i + 64)) * 4)
    (t / 'build').mkdir()               # a deploy follows a build: its KNOWN GAPS line imports deadtest.py, which reads this
    shutil.copy2(ROOT / 'build' / 'rows.json', t / 'build')
    one = t / 'carts' / 'diag-cart-8mbit-v0.16.1.car'
    bad = []
    changed = bytearray(one.read_bytes())
    changed[100] ^= 0x01
    (dep / one.name).write_bytes(changed)
    before = files(dep)
    rc, out = build(t, dep, '--deployonly')
    if rc != 2:
        bad.append(f'one byte changed: exit {rc}, not 2: {out[-300:]}')
    if files(dep) != before:
        bad.append(f'one byte changed: the folder changed: {sorted(files(dep))}')
    shutil.copy2(one, dep / one.name)
    rc, out = build(t, dep, '--deployonly')
    want = {n for names in rel.values() for n in names}
    if rc or set(files(dep)) != want:
        bad.append(f'the same bytes (the cover): exit {rc}, deployed {sorted(files(dep))}')
    return bad


def bench_no_deploy():
    """bench.py's plan: --build alone (and with --nodeploy) no bump and no
    deploy; --build --deploy the number raised here first, then the tree
    copied, the build on the hub, the deploy from here, the suites."""
    import bench
    bad = []
    for args in (['--build'], ['--build', '--nodeploy'], [], ['--verify']):
        steps = bench.plan(args)
        if 'deploy' in steps or 'bump' in steps:
            bad.append(f'{args}: {steps}')
    steps = bench.plan(['--build', '--deploy'])
    if steps[:4] != ['bump', 'sync', 'build', 'deploy'] or 'start' not in steps:
        bad.append(f"['--build', '--deploy']: {steps}")
    return bad


CHECKS = {'plain-no-deploy': plain_no_deploy, 'deploy-bumps': deploy_bumps,
          'deploy-fail-restores': deploy_fail_restores,
          'deploy-same-number-refuses': deploy_same_number_refuses,
          'bench-no-deploy': bench_no_deploy}


def main():
    names = sys.argv[1:] or list(CHECKS)
    if [n for n in names if n not in CHECKS]:
        sys.exit(__doc__)
    mine = version(ROOT)
    bad = 0
    for n in names:
        try:
            miss = CHECKS[n]()
        except Exception as e:      # (a check that can't run: a FAIL, not a stop)
            miss = [f'{type(e).__name__}: {e}']
        print(f'{n}: {"PASS" if not miss else "FAIL"}')
        for m in miss:
            print(' ', m)
        sys.stdout.flush()
        bad += len(miss)
    if version(ROOT) != mine:
        print(f"this tree's VERSION moved ({mine} -> {version(ROOT)}): put back")
        set_version(ROOT, mine)
        bad += 1
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
