#!/usr/bin/env python3
"""The far end of a simulator run that simpool.py sends to another machine:
one job as JSON on stdin, its result as JSON on stdout. Standard library
only (it runs under any Python 3 on the bench machine; the simulator itself
runs under the interpreter the job names, PyPy where it gives the same
output).

The job: {"python": PATH, "pythonpath": DIR or "", "root": the repo's copy,
"args": sim.py's arguments, already mapped to this machine's paths, with
the token {JOB} for this run's own folder, "inputs": {NAME: base64} files
to put in that folder first, "outputs": [NAME, ...] files to send back}.

The result: {"returncode": N, "stdout": TEXT, "stderr": TEXT, "files":
{NAME: base64} for each output that was written}.

Two more ways in, so that a bench machine needs nothing but Python (no
shell commands: the machine may be Windows):

  simremote.py untar DIR    a tar on stdin unpacked into DIR (made if missing);
                            a tar with build/, src/ or docs/ in it makes DIR's its mirror:
                            a file there the tar lacks goes (an older build's,
                            as a dead bank's .lab from before the banks moved,
                            which sim.py's --cpustop @LABEL then found twice:
                            Task 9b), but build/suites, scratch and check-times
                            (each machine's own: simpool.sync never sends them)
  simremote.py isdir PATH   exit 0 if PATH is a folder, else 1
"""
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    job = json.loads(sys.stdin.buffer.read().decode('utf-8'))
    with tempfile.TemporaryDirectory(prefix='simjob-') as d:
        for name, data in job.get('inputs', {}).items():
            (Path(d) / name).write_bytes(base64.b64decode(data))
        args = [a.replace('{JOB}', d) for a in job['args']]
        env = dict(os.environ)
        if job.get('pythonpath'):
            env['PYTHONPATH'] = job['pythonpath']
        proc = subprocess.run([job['python'], str(Path(job['root']) / 'tools' / 'sim.py'), *args],
                              cwd=job['root'], env=env, capture_output=True)
        files = {}
        for name in job.get('outputs', []):
            f = Path(d) / name
            if f.exists():
                files[name] = base64.b64encode(f.read_bytes()).decode('ascii')
    out = {'returncode': proc.returncode,
           'stdout': proc.stdout.decode('utf-8', 'replace'),
           'stderr': proc.stderr.decode('utf-8', 'replace'),
           'files': files}
    sys.stdout.buffer.write(json.dumps(out).encode('utf-8'))


if __name__ == '__main__':
    if sys.argv[1:2] == ['untar']:
        import tarfile
        os.makedirs(sys.argv[2], exist_ok=True)
        got = set()
        with tarfile.open(fileobj=sys.stdin.buffer, mode='r|') as tar:
            for m in tar:
                got.add(m.name)
                tar.extract(m, sys.argv[2], **({'filter': 'data'} if hasattr(tarfile, 'data_filter') else {}))
        for top in {n.split('/')[0] for n in got} & {'build', 'src', 'docs'}:     # (not tools/: its bin/ is the hub's)
            for f in (Path(sys.argv[2]) / top).rglob('*'):
                r = f.relative_to(sys.argv[2]).as_posix()
                if f.is_file() and r not in got and not r.startswith(('build/suites/', 'build/scratch/', 'build/check-times/')):
                    f.unlink()
    elif sys.argv[1:2] == ['isdir']:
        sys.exit(0 if os.path.isdir(sys.argv[2]) else 1)
    else:
        main()
