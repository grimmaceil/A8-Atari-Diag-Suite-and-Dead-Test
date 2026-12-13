#!/usr/bin/env python3
"""The co-sim's proof against the hardware log (the co-sim plan's Task 7, the
design's K2): the A8PicoCart fork's docs/TEST-LOG.md rows for the reference
build, each run in lockstep (sim.py --cycles --pico: docs/DEVELOPMENT.md,
"The lockstep") from power-on, through the menu's own RETURN, to what
decides the row.

  python tools/cosimproof.py list                      the rows
  python tools/cosimproof.py prepare                   the work folder: each row's image under a short
                                                       name and its flash file system (the fork's
                                                       mkflashfs -w, compiled and run in WSL: every
                                                       sector of the file in flash, as on the cart)
  python tools/cosimproof.py run [--only ID,...] [--local] [--redo | --failed]
                                                       the rows on the bench (or here, two at a time);
                                                       a row with its .out already there is skipped
                                                       (--redo: none is; --failed: only those whose
                                                       sim.py ended with an exit status of 0 are)
  python tools/cosimproof.py table [--out DIR]         table.md and the rows' .out files into DIR

Where things are (the environment, or the defaults):
  A8PICOCART    the fork's root (tests/sim/bus_sim.mjs, build/fw/<the one .uf2> and its .elf.map)
  COSIM_DRIVE   a copy of the cart's drive (CARTS/TYPES, CARTS/GAMES, BIGTEST, DIAG)
  COSIM_BIGRAND the BIGRAND images that are not on the drive (the builds folder's bigrand-v0.2.16)
  COSIM_WORK    the work folder (default build/cosim-proof: not in git, as no image is)
  COSIM_HOSTS   the bench's machines for this (default .superpowers/cosim-hosts.json, not in git):
                {"hosts": [{"name", "ssh", "dir", "python", "pythonpath", "node", "slots"}]}
                dir: a scratch folder of this script's own on the machine (never the bench's shared
                folders), emptied at each run: its name must begin with "cosim" ('run' refuses
                another); python, pythonpath (py65) and node are only read. slots: lockstep runs at
                once, half the machine's physical cores (a run is two processes).
The OS ROMs: cyclestest.py's (ATARI_SHARE).

The bench is shared (tools/bench.py's run log): 'run' waits while another
run is open, and writes its own START and END (repo diag, suite cosim).
Each row has a time limit (limit_of(): 300 wall s an Atari second of its
until, and 600 s more; the most a row took on the bench was 206 wall s an
Atari second): a run still going then is stopped, with the bus sim it
started, and the row has no result (NO RESULT, its .err kept), so a hung
run can't hold its slot or keep the run log's START open; the END is
written all the same.

A row: the machine ('ras': the 800, OS rev B, 48K; 'ras32': the same with
its third RAM card out, 32K, so the cart's bank 3 RAM comes on by itself;
'xl': the 800XL, OS rev 2), the image, alone on the cart's drive, the
hardware result with the TEST-LOG row it is from, and the run's length
after the cartridge's start. RETURN is pressed once the menu's list is up
(0.9 s; an XL/XE 2.1 s); OPEN_ITEM's flash check takes about 1.05 s a
megabyte (four passes; over 2 MB one pass), the menu's launch line 1 s.
A 'ras32' row runs with the bus sim's b3on (--picoopt): its model of bank
3's RAM, which the firmware turns on by itself there; and with pollchange,
which lets off, by name and counted, the one $D500 poll in whose cycle
the status becomes $11 at the end of the menu's bank 3 command.
"""
import argparse
import base64
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
WORK = Path(os.environ.get('COSIM_WORK') or ROOT / 'build' / 'cosim-proof')
HOSTS = Path(os.environ.get('COSIM_HOSTS') or ROOT / '.superpowers' / 'cosim-hosts.json')
SSH = shutil.which('ssh') or 'ssh'
KEY = {'ras': 0.9, 'ras32': 0.9, 'xl': 2.1}
RET = '0C'
ROWWAIT = (300, 600)    # a row's time limit: wall s an Atari second of its until, and wall s more

# what the hardware rows are from (the fork's docs/TEST-LOG.md)
V22 = 'v0.2.22, 2026-12-12'
V20 = 'v0.2.20, 2026-12-07'

TC = {1: 'Standard 8 KB (1)', 2: 'Standard 16 KB (2)', 8: 'Williams 64 KB (8)', 9: 'Express 64 KB (9)',
      10: 'Diamond 64 KB (10)', 11: 'SpartaDos X 64 KB (11)', 12: 'XEGS 32 KB (12)', 13: 'XEGS 64 KB (13)',
      14: 'XEGS 128 KB (14)', 15: 'OSS two chip 16 KB (M091) (15)', 17: 'Decoded Atrax 128 K (17)',
      21: 'Right slot 8 KB (21)', 26: 'MegaCart 16 KB (26)', 27: 'MegaCart 32 KB (27)', 28: 'MegaCart 64 KB (28)',
      29: 'MegaCart 128 KB (29)', 33: 'Switchable XEGS 32 KB (33)', 34: 'Switchable XEGS 64 KB (34)',
      35: 'Switchable XEGS 128 KB (35)', 40: 'Blizzard 16 KB (40)', 41: 'Atarimax 128 KB (41)'}
BR_DRIVE = (8, 9, 12, 22, 27, 30, 33, 67, 104, 105, 106, 107, 108, 109, 110)
BR_V20_XL = (31, 32, 42, 61, 64, 75)       # v0.2.20's on the 800XL (with 30), not on the drive now


def rows():
    """[{id, machine, kind, src (drive: a path in it; bigrand: a file of
    COSIM_BIGRAND), name (on the cart's drive here), type, hw, from, after}]"""
    r = []

    def add(rid, machine, kind, src, name, hw, frm, after, where='drive', more=(), opt=''):
        r.append(dict(id=rid, machine=machine, kind=kind, src=src, where=where, name=name, hw=hw, frm=frm,
                      after=after, more=list(more), opt=opt))
    for m in ('ras', 'xl'):
        mm = 'the 800' if m == 'ras' else 'the 800XL'
        add(f'diag-{m}', m, 'diag', 'DIAG/diag-cart-8mbit-v0.16.car', 'DIAG.CAR',
            'works (the 1 MB diagnostics)', f'{V22} ("the earlier carts")', 3.2)
        for t, n in TC.items():
            if m == 'xl' and t == 21:
                continue                    # (the 800XL's refusal of a right-slot image: not tried on hardware)
            add(f'tc{t:02d}-{m}', m, 'thecart', f'CARTS/TYPES/{n}.car', f'TC{t:02d}.CAR',
                'works' if t != 21 else 'works (K off: the third RAM card in)',
                V22 if t == 21 or m == 'xl' else f'{V20}; {V22} ("the earlier carts")', 1.0)
        for b in BR_DRIVE:
            add(f'br{b}-{m}', m, 'bigrand', f'BIGTEST/BIGRAND{b}.CAR', f'BIGRAND{b}.CAR',
                'works: counts 0' + (' (7 passes; it looks frozen: one bank)' if b == 104 else ''), V22, 9.5)
        add(f'flicky-{m}', m, 'game', 'CARTS/GAMES/Flicky (512K, type 110).car', 'FLICKY.CAR',
            "doesn't start (an XL/XE game: it writes PORTB for the RAM under the OS)" if m == 'ras' else 'works',
            V22, 8.0, more=('--snap', '7,9' if m == 'ras' else '8,10'))
        add(f'sf2-{m}', m, 'game', 'CARTS/GAMES/sf2-v1.14 (Flash MegaCart 4MB, type 63).car', 'SF2.CAR',
            "doesn't start (a 64K XL/XE game)" if m == 'ras' else 'runs, its text corrupt (open)', V22,
            9.0 if m == 'ras' else 24.0,
            # (the 800XL: its title is up some 9 s after its start; fire, for the text screens ANTIC reads from
            # the cartridge)
            more=('--snap', '8,11') if m == 'ras' else ('--joy', 'FIRE:17:0.3,FIRE:20:0.3,FIRE:23:0.3',
                                                        '--snap', '12,16,19,22,26'))
    # a control for sf2's fault on the 800XL: the same run with ANTIC's address on the bus 220 ns into its
    # cycles (the bus sim's anticads=; the 6502's stay at 140 ns), where the hardware's time is not known
    add('sf2-xl-ads220', 'xl', 'control', 'CARTS/GAMES/sf2-v1.14 (Flash MegaCart 4MB, type 63).car', 'SF2.CAR',
        'runs, its text corrupt (open)', V22, 16.0, opt='anticads=220',
        more=('--joy', 'FIRE:17:0.3,FIRE:20:0.3', '--snap', '12,16,19'))
    for b in BR_V20_XL:
        add(f'br{b}-xl', 'xl', 'bigrand', f'BIGRAND{b}.CAR', f'BIGRAND{b}.CAR', 'works', V20, 9.5, 'bigrand')
    # the 800 with bank 3's RAM on (K on: its third RAM card out)
    add('diag-ras32', 'ras32', 'diag', 'DIAG/diag-cart-8mbit-v0.16.car', 'DIAG.CAR',
        'works (the 1 MB diagnostics with bank 3)', V20, 3.2)
    for t in (1, 8, 9, 10, 11, 17, 41):
        add(f'tc{t:02d}-ras32', 'ras32', 'thecart', f'CARTS/TYPES/{TC[t]}.car', f'TC{t:02d}.CAR',
            'works at the first start (text and black area, no RESET)', V20, 1.0)
    for b in (8, 12, 30):
        add(f'br{b}-ras32', 'ras32', 'bigrand', f'BIGTEST/BIGRAND{b}.CAR', f'BIGRAND{b}.CAR', 'works', V20, 9.5)
    return r


def fork():
    root = os.environ.get('A8PICOCART')
    if not root or not (Path(root) / 'tests' / 'sim' / 'bus_sim.mjs').is_file():
        sys.exit("cosimproof: A8PICOCART, the A8PicoCart fork's root, in the environment")
    root = Path(root)
    uf2s = sorted((root / 'build' / 'fw').glob('*.uf2'))
    if len(uf2s) != 1:
        sys.exit(f'cosimproof: one .uf2 in {root / "build" / "fw"} ({len(uf2s)} there)')
    return root, uf2s[0], Path(str(uf2s[0])[:-4] + '.elf.map')


def src_of(row):
    base = os.environ.get('COSIM_DRIVE' if row['where'] == 'drive' else 'COSIM_BIGRAND')
    if not base:
        sys.exit('cosimproof: COSIM_DRIVE (a copy of the cart\'s drive) and COSIM_BIGRAND in the environment')
    return Path(base) / row['src']


def until_of(row, size):
    mb = size / 1048576
    # (an XL/XE's cold start takes 1.2 s longer to reach the cartridge: its RAM test)
    return round(KEY[row['machine']] + 0.15 + 1.05 * mb * (1 if mb > 2 else 4) / 4 + 1.0 + row['after']
                 + (1.3 if row['machine'] == 'xl' else 0), 2)


def limit_of(row):
    """The row's time limit, wall seconds (ROWWAIT)."""
    return round(row['until'] * ROWWAIT[0] + ROWWAIT[1])


def bounded(cmd, limit, env=None):
    """cmd run, its standard output and error kept together, for limit
    seconds at most: (its exit status, or None when it was stopped at the
    limit, with every process it started; its output so far). (job.py runs
    sim.py through this on a bench machine, Linux or Windows.) The output
    is read to its end, or for 30 s more when a process it left behind
    still holds the pipe."""
    posix = os.name == 'posix'
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                         start_new_session=posix)   # (POSIX: its own process group, stopped whole)
    got = []

    def drain():
        for part in iter(lambda: p.stdout.read1(65536), b''):
            got.append(part)
    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    try:
        rc = p.wait(limit)
    except subprocess.TimeoutExpired:
        rc = None
        if posix:
            import signal
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
        else:                               # (Windows: the process and its children, by the tree)
            subprocess.run(['taskkill', '/F', '/T', '/PID', str(p.pid)], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        try:
            p.wait(30)
        except subprocess.TimeoutExpired:
            pass
    reader.join(30)
    return rc, b''.join(got)


def scratch_ok(d):
    """A bench machine's dir is this script's own: its last part begins
    with "cosim" (run() empties it)."""
    return PurePosixPath(d.replace('\\', '/')).name.startswith('cosim')


def prepare(a):
    """WORK/img/<name> and WORK/fs/<name>.img for every row's image, the OS
    ROMs, and rows.json (each row with its type, size and until)."""
    import cyclestest
    froot, uf2, pmap = fork()
    (WORK / 'img').mkdir(parents=True, exist_ok=True)
    (WORK / 'fs').mkdir(exist_ok=True)
    shutil.copyfile(cyclestest.sysrom(cyclestest.OS800), WORK / 'os800b.rom')
    shutil.copyfile(cyclestest.sysrom(cyclestest.OSXL), WORK / 'osxl2.rom')
    mk = WORK / 'mk.sh'
    mk.write_text('#!/bin/bash\n# mk.sh FORK OUT.img FILE: the fork\'s mkflashfs (tests/run_tests.sh\'s line)\nset -e\n'
                  'FW="$1/source/Pico VSCode Project/a8_pico_cart"\n'
                  '[ /tmp/mkflashfs-cosim -nt "$1/tests/mkflashfs.c" ] || gcc -O1 -w -I"$FW" -I"$FW/fatfs" -o /tmp/mkflashfs-cosim '
                  '"$1/tests/mkflashfs.c" "$FW/fatfs/ff.c" "$FW/fatfs/ffunicode.c"\n'
                  '/tmp/mkflashfs-cosim -w "$2" "$3" > /dev/null\n', newline='\n')

    def wsl(p):
        p = Path(p).resolve()
        return f'/mnt/{p.drive[0].lower()}{p.as_posix()[2:]}'
    out = []
    for row in rows():
        src, img = src_of(row), WORK / 'img' / row['name']
        raw = src.read_bytes()
        if raw[:4] != b'CART':
            sys.exit(f'{src}: not a .car')
        if not img.is_file() or img.read_bytes() != raw:
            img.write_bytes(raw)
        fs = WORK / 'fs' / (row['name'] + '.img')
        if not fs.is_file() or fs.stat().st_mtime < img.stat().st_mtime:
            subprocess.run(['wsl', '-d', 'Ubuntu', '--', 'bash', wsl(mk), wsl(froot), wsl(fs), wsl(img)], check=True)
        row = dict(row, type=int.from_bytes(raw[4:8], 'big'), size=len(raw) - 16)
        row['until'] = until_of(row, row['size'])
        out.append(row)
    (WORK / 'rows.json').write_text(json.dumps(out, indent=1))
    print(f'{len(out)} rows, {len(set(r["name"] for r in out))} images in {WORK}')


def loaded():
    f = WORK / 'rows.json'
    if not f.is_file():
        sys.exit('cosimproof: prepare first')
    return json.loads(f.read_text())


def sim_args(row, base, uf2='fw.uf2', pmap='fw.elf.map'):
    """sim.py's arguments for a row, its files under base (posix)."""
    m = row['machine']
    return [f'{base}/img/{row["name"]}', '--cycles', '--osrom', f'{base}/{"osxl2" if m == "xl" else "os800b"}.rom',
            *(['--xl'] if m == 'xl' else []), *(['--ram', '0x8000'] if m == 'ras32' else []),
            '--pico', f'{base}/{uf2}', '--picomap', f'{base}/{pmap}', '--picofs', f'{base}/fs/{row["name"]}.img',
            '--picoopt', 's5writes pollchange' + (' b3on' if m == 'ras32' else '') + (' ' + row['opt'] if row.get('opt') else ''),
            '--kb', f'{RET}:{KEY[m]}', *row.get('more', []),
            # (the diag cartridge: stop 0.05 s after sim.py's first result, the dead test's results screen,
            # which it leaves after its hold; any other image runs to --until)
            '--seconds', '0.05' if row['kind'] == 'diag' else '999', '--until', str(row['until'])]


JOB = r'''
# job.py B64: sim.py with these arguments, node on the PATH, for limit seconds at most (cosimproof.py's,
# on a bench machine)
import base64, json, os, sys
j = json.loads(base64.b64decode(sys.argv[1]))
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here + '/tools')
from cosimproof import bounded
env = dict(os.environ, A8PICOCART=here + '/fork', PYTHONIOENCODING='utf-8')
env['PATH'] = os.path.dirname(j['node']) + os.pathsep + env.get('PATH', '')
if j.get('pythonpath'):
    env['PYTHONPATH'] = j['pythonpath']
rc, out = bounded([sys.executable, here + '/tools/sim.py', *j['args']], j['limit'], env)
sys.stdout.buffer.write(out + (f'\njob: sim.py exit {rc}\n' if rc is not None else
                               f'\njob: sim.py stopped at its time limit, {j["limit"]} s\n').encode())
'''
# (the folder emptied only if its name begins with "cosim": scratch_ok(), on the machine too)
UNTAR = ("import sys,tarfile,shutil,os;d=sys.argv[1];"
         "os.path.basename(os.path.normpath(d)).startswith('cosim') or sys.exit('not a cosim folder, left: '+d);"
         "shutil.rmtree(d,ignore_errors=True);os.makedirs(d);"
         "tarfile.open(fileobj=sys.stdin.buffer,mode='r|gz').extractall(d)")


def bundle(rws):
    """The tar.gz a machine's scratch folder is made from: tools/*.py, the
    fork's bus sim and the headers it reads, the firmware, the OS ROMs, the
    rows' images and flash file systems."""
    froot, uf2, pmap = fork()
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz', compresslevel=3) as tar:
        job = tarfile.TarInfo('job.py')
        job.size = len(JOB.encode())
        tar.addfile(job, io.BytesIO(JOB.encode()))
        for f in TOOLS.glob('*.py'):
            tar.add(f, arcname=f'tools/{f.name}')
        sim = froot / 'tests' / 'sim'
        for f in [sim / 'bus_sim.mjs', sim / 'trace.mjs', *(p for p in (sim / 'vendor').rglob('*') if p.is_file())]:
            tar.add(f, arcname='fork/tests/sim/' + f.relative_to(sim).as_posix())
        src = froot / 'source'
        for f in [*(src / 'Pico VSCode Project' / 'a8_pico_cart').glob('*.h'), src / 'Atari Boot ROM' / 'version.inc']:
            tar.add(f, arcname='fork/source/' + f.relative_to(src).as_posix())
        tar.add(uf2, arcname='fw.uf2')
        tar.add(pmap, arcname='fw.elf.map')
        for n in ('os800b.rom', 'osxl2.rom'):
            tar.add(WORK / n, arcname=n)
        for n in sorted(set(r['name'] for r in rws)):
            tar.add(WORK / 'img' / n, arcname=f'img/{n}')
            tar.add(WORK / 'fs' / (n + '.img'), arcname=f'fs/{n}.img')
    return buf.getvalue()


def ssh(host, command, data=None, timeout=None):
    return subprocess.run([SSH, '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15', '-o', 'ServerAliveInterval=30',
                           host['ssh'], command], input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout)


def run(a):
    import bench
    rws = loaded()
    if a.only:
        want = set(a.only.split(','))
        rws = [r for r in rws if r['id'] in want or r['kind'] in want or r['machine'] in want]
    out = WORK / 'out'
    out.mkdir(exist_ok=True)
    if a.failed:                            # (the rows with no result, or sim.py's exit not 0)
        rws = [r for r in rws if not (out / f'{r["id"]}.out').is_file()
               or facts(read_out(r['id']))['exit'] != 0]
    elif not a.redo:
        rws = [r for r in rws if not (out / f'{r["id"]}.out').is_file()]
    if not rws:
        print('nothing to run')
        return 0
    rws.sort(key=lambda r: -r['until'])     # the longest first
    froot, uf2, pmap = fork()
    if a.local:
        hosts = [dict(name='local', slots=2)]
    else:
        hosts = json.loads(HOSTS.read_text())['hosts']
        odd = [h['name'] for h in hosts if not scratch_ok(h['dir'])]
        if odd:
            sys.exit(f'cosimproof: {HOSTS}: a dir that is not this script\'s own ({", ".join(odd)}): '
                     'run empties it, so its name must begin with "cosim"')
    # (the lockstep under the engines: about 100 wall s an Atari s; the menu half that)
    eta = int(max(max(r['until'] for r in rws) * 110, sum(r['until'] for r in rws) * 100 / sum(h['slots'] for h in hosts))) + 120
    bench.SUITE = 'cosim'
    rid, t0 = (None, time.time()) if a.local else bench.run_begin(eta)
    rc = 'failed'
    try:
        if not a.local:
            data = bundle(rws)
            for h in list(hosts):
                p = ssh(h, f'{h["python"]} -c "{UNTAR}" {h["dir"]}', data, 600)
                if p.returncode:
                    print(f'{h["name"]}: left out, no copy: {p.stderr.decode(errors="replace")[-300:]}')
                    hosts.remove(h)
                else:
                    print(f'{h["name"]}: the copy ({len(data) >> 20} MB), {h["slots"]} at once', flush=True)
        if not hosts:
            return 1
        lock, todo, bad = threading.Lock(), list(rws), []

        def one(h, row):
            """A row's run, within its time limit: (its output, ssh's errors)."""
            lim = limit_of(row)
            if a.local:
                env = dict(os.environ, PYTHONIOENCODING='utf-8')
                rc, out = bounded([sys.executable, str(TOOLS / 'sim.py'),
                                   *sim_args(row, WORK.as_posix(), uf2.as_posix(), pmap.as_posix())], lim, env)
                return out + (f'\njob: sim.py exit {rc}\n' if rc is not None else
                              f'\njob: sim.py stopped at its time limit, {lim} s\n').encode(), b''
            j = dict(node=h['node'], pythonpath=h.get('pythonpath'), args=sim_args(row, h['dir']), limit=lim)
            for attempt in range(4):           # (a connection the machine's sshd refused or dropped: again)
                try:                           # (job.py stops sim.py at lim; ssh itself gets 300 s more)
                    p = ssh(h, f'{h["python"]} {h["dir"]}/job.py {base64.b64encode(json.dumps(j).encode()).decode()}',
                            timeout=lim + 300)
                except subprocess.TimeoutExpired as e:
                    return e.stdout or b'', (e.stderr or b'') + f'ssh: no end in {lim + 300} s: stopped'.encode()
                if p.returncode != 255 or b'job: sim.py exit' in p.stdout:
                    break
                time.sleep(20 * (attempt + 1))
            return p.stdout, p.stderr

        def work(h):
            while True:
                with lock:
                    if not todo:
                        return
                    row = todo.pop(0)
                t = time.time()
                try:
                    text, err = one(h, row)
                except Exception as e:         # (any other failure: the row has no result, the others go on)
                    text, err = b'', f'cosimproof: {type(e).__name__}: {e}'.encode()
                m = re.search(rb'^job: sim.py exit (-?\d+)', text, re.M)
                head = f'# {row["id"]} on {h["name"]}: sim.py {" ".join(sim_args(row, "."))}\n'.encode()
                with lock:
                    if m:
                        (out / f'{row["id"]}.out').write_bytes(head + text.replace(b'\r\n', b'\n'))
                    else:
                        bad.append(row['id'])
                        (out / f'{row["id"]}.err').write_bytes(head + text + b'\n--- ssh\n' + err)
                    print(f'{time.strftime("%H:%M:%S")} {row["id"]} on {h["name"]}: '
                          f'{"sim.py exit " + m[1].decode() if m else "NO RESULT"} in {time.time() - t:.0f} s '
                          f'({len(todo)} to start)', flush=True)
        th = [threading.Thread(target=work, args=(h,)) for h in hosts for _ in range(h['slots'])]
        for t in th:
            t.start()
            time.sleep(0.5)                # (not every connection to a machine in the same instant)
        for t in th:
            t.join()
        rc = len(bad)
        print(f'{len(rws)} rows in {time.time() - t0:.0f} s; {len(bad)} with no result' + (': ' + ' '.join(bad) if bad else ''))
        return rc
    except KeyboardInterrupt:
        rc = 'interrupted'
        raise
    finally:
        if rid is not None:
            bench.run_end(rid, t0, rc)


def read_out(rid):
    f = WORK / 'out' / f'{rid}.out'
    return f.read_text(encoding='utf-8', errors='replace') if f.is_file() else None


def facts(text):
    """What a run's output says: a dict."""
    d = {}
    block = r'((?:[ \d][ \d]\|.*\n|\(.*\)\n)*)'       # (a screen's rows, or "(ANTIC DMA off)")
    m = re.search(r"^pico: (\d+) cycles asked; the bus sim's verdict: (\S+) \(exit (\S+)\)", text, re.M)
    d['verdict'] = m[2] if m else 'none'
    m = re.search(r'^job: sim.py exit (-?\d+)', text, re.M)
    d['exit'] = int(m[1]) if m else None
    m = re.search(r"outside the bus scan: right (\d+) \(ANTIC's: (\d+)\), wrong (\d+), late (\d+), not driven (\d+)", text)
    d['right'], d['antic'], d['wrong'], d['late'], d['nodrive'] = (int(x) for x in m.groups()) if m else (0,) * 5
    m = re.search(r'^pico: the cartridge runs at ([\d.]+) s', text, re.M)
    d['start'] = float(m[1]) if m else None
    m = re.search(r'^pico: lockstep: ([\d.]+) Atari s in ([\d.]+) wall s', text, re.M)
    d['atari'], d['wall'] = (float(m[1]), float(m[2])) if m else (0, 0)
    m = re.search(r"the menu's commands \(\$D5DF\): ([0-9a-f ]+);", text)
    d['cmds'] = m[1].split() if m else []
    m = re.search(r'(\d+) bank switches', text)
    d['switches'] = int(m[1]) if m else 0
    m = re.search(r'^pico: late reads: (\d+) \(the byte after its time: (\d+); nothing driven[^:]*: (\d+)\)', text, re.M)
    d['k5'] = (int(m[2]), int(m[3])) if m else None
    m = re.search(r'^pico: d5none: (\d+)', text, re.M)
    d['d5none'] = int(m[1]) if m else None
    m = re.search(r'^pico: d5edge: (\d+)', text, re.M)
    d['d5edge'] = int(m[1]) if m else None
    m = re.search(r'\(pollchange: let off, the menu polls again\): (\d+)', text)
    d['pollchange'] = int(m[1]) if m else None
    m = re.search(r"bank 3's RAM \(b3on\): from clock \d+ [^:]*: (\d+) writes; reads right (\d+), wrong (\d+), late (\d+), "
                  r'not driven (\d+); (\d+) of places', text)
    d['b3'] = tuple(int(x) for x in m.groups()) if m else None
    m = re.search(r"\$d500 late: [^\n]*", text, re.I)
    d['d500late'] = m[0] if m else None
    d['snaps'] = [(float(t), '\n'.join(ln[3:] if ln[2:3] == '|' else ln for ln in b.splitlines()))
                  for t, b in re.findall(r'^--- screen at ([\d.]+) s[^\n]*\n' + block, text, re.M)]
    m = re.search(r'^--- final screen\n' + block, text, re.M)
    d['screen'] = [ln[3:] if ln[2:3] == '|' else ln for ln in m[1].splitlines()] if m else []
    m = re.search(r'ended at \d+ s, PC \$([0-9A-F]{4}), PORTB \$([0-9A-F]{2})', text)
    d['pc'], d['portb'] = (m[1], m[2]) if m else ('', '')
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=('list', 'prepare', 'run', 'table'))
    ap.add_argument('--only')
    ap.add_argument('--local', action='store_true')
    ap.add_argument('--redo', action='store_true')
    ap.add_argument('--failed', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.what == 'list':
        for r in rows():
            print(f'{r["id"]:14} {r["machine"]:6} {r["src"]:55} {r["hw"]} [{r["frm"]}]')
        return 0
    if a.what == 'prepare':
        return prepare(a)
    if a.what == 'run':
        return run(a)
    import cosimtable
    return cosimtable.main(a)


if __name__ == '__main__':
    sys.exit(main())
