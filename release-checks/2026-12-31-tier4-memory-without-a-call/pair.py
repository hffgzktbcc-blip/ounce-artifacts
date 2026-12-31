"""Run two builds at the same moment, so both see the same machine, and compare the CPU time each took.

usage: python3 -I pair.py ROOT JOB PAIRS A B
ROOT is one root for a job of programs.py, or the roots folder for a job of time.py.
"""
import hashlib
import os
import pathlib
import statistics
import subprocess
import sys
import tempfile

here = pathlib.Path(__file__).resolve().parent
root, wanted, pairs, first, second = sys.argv[1:6]
scope = {}
saved, sys.argv = sys.argv, ['programs.py', first, root]
exec((here / 'programs.py').read_text().split('\nbuilds = [')[0], scope)
sys.argv = saved
if pathlib.Path(root).name == 'roots':
    other = {}
    saved, sys.argv = sys.argv, ['time.py', first, second, root]
    exec((here / 'time.py').read_text().split('\nfor name, kind, script in JOBS:')[0], other)
    sys.argv = saved
    kind, script = next((k, s) for n, k, s in other['JOBS'] if n == wanted)
    root, scope['ENV'] = f'{root}/{kind}', other['ENV']
else:
    script = next(s for n, s in scope['JOBS'] if n == wanted)


PERF = os.environ.get('PERF_DIR')


def start(exe, out, turn):
    command = [exe, 'run-elf', f'{root}/bin/busybox', f'--root={root}', '--cpu=tier4', '--inherit-env',
               '--max-insns=1000000000000', '--', 'sh', '-c', script]
    if PERF:
        command = ['/usr/lib/linux-tools/6.8.0-163-generic/perf', 'record', '-q', '-e', 'task-clock:u', '-F', '999',
                   '-o', f'{PERF}/{pathlib.Path(exe).name}.{turn}.data', '--'] + command
    return subprocess.Popen(command, env=scope['ENV'], stdout=out, stderr=subprocess.DEVNULL)


ratios, outputs = [], set()
for i in range(int(pairs)):
    order = [first, second] if i % 2 == 0 else [second, first]
    files = {exe: tempfile.TemporaryFile() for exe in order}
    running = {start(exe, files[exe], i).pid: exe for exe in order}
    cpu = {}
    while running:
        pid, status, usage = os.wait4(-1, 0)
        exe = running.pop(pid, None)
        if exe is None:
            continue
        cpu[exe] = usage.ru_utime + usage.ru_stime
        files[exe].seek(0)
        outputs.add((status, hashlib.sha256(files[exe].read()).hexdigest()[:10]))
    ratios.append(cpu[second] / cpu[first])
    print(f'pair {i + 1}: {pathlib.Path(first).name} {cpu[first]:7.2f} s  {pathlib.Path(second).name} '
          f'{cpu[second]:7.2f} s  ratio {ratios[-1]:.3f}', flush=True)
print(f'{wanted}: {pathlib.Path(second).name}/{pathlib.Path(first).name} CPU median {statistics.median(ratios):.3f} '
      f'(min {min(ratios):.3f}, max {max(ratios):.3f}); outputs {outputs}')
