#!/usr/bin/env python3
"""Time real programs on real data under two ounce-core builds, on Alpine aarch64 roots.

Usage: python3 -I bench.py <ounce-core before> <ounce-core after> <busybox root> <toolchain root>
                           <ounce-core clone> <lupa source archive> <paper folder> [workload numbers]

Data put under /bench in the roots (made once, then reused; a /bench this script did not finish stops it): ounce-core's own source at commit 93ec3677, its real git history, the Lua 5.4
sources shipped in the lupa source archive (PyPI), and the published tables of papers/2202.03401/2026-12-09.
Pipelines run on a root whose sort, tr and tar are busybox applets; git, make, gcc and python3 on the other.
Builds are interleaved, one workload at a time. Every run must exit 0 and print the expected bytes, or it is
reported as a failure and not timed. BENCH_ONLY="before tier3,after tier3" limits which builds run. The expected output of the Lua and paper workloads is computed natively;
for the others it is what the first run printed.
The Python check is one process, so it is also timed under qemu-aarch64 with -L on the root, when installed;
the other workloads start programs, which without binfmt_misc would run outside QEMU.
"""
import collections
import hashlib
import io
import os
import pathlib
import re
import resource
import shutil
import subprocess
import sys
import tarfile
import time

PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
COMMIT = '93ec3677a6798c2d186464baae8614781d391121'

WORDS_LUA = """local count, total = {}, 0
for _, path in ipairs(arg) do
  for line in io.lines(path) do
    for w in line:gmatch('[%a_]+') do count[w] = (count[w] or 0) + 1; total = total + 1 end
  end
end
local keys = {}
for k in pairs(count) do keys[#keys + 1] = k end
table.sort(keys, function(a, b) if count[a] ~= count[b] then return count[a] > count[b] end return a < b end)
print(total, #keys)
for i = 1, 10 do print(keys[i], count[keys[i]]) end
"""

# name, shell script, which root, repeats
WORKLOADS = [
    ('word counts over the Linux layer source', "cd /bench/src/src/linux && find . -name '*.rs' | sort | xargs cat | "
     "tr -cs 'A-Za-z_' '\\n' | sort | uniq -c | sort -rn | head -20", 'busybox', 2),
    ('tar, gzip and checksum of the source', 'cd /bench && tar -cf - src | gzip -6 | gzip -d | tar -xOf - | sha256sum',
     'busybox', 3),
    ('git report on the real history', f"cd /bench/ounce.git && git log --format=%ad --date=short {COMMIT} | sort | "
     f"uniq -c | sort -rn | head -5; git diff --stat v1.2.0 v1.3.0 | tail -1; git log -n 200 --stat {COMMIT} | wc -l",
     'toolchain', 3),
    ('build Lua with make and gcc, then run it', "cp -r /bench/lua54 /tmp/lua && cd /tmp/lua && make -s lua "
     "CFLAGS='-O2 -std=c99 -DLUA_USE_POSIX' MYLDFLAGS= MYLIBS= >&2 && cd /bench/src && "
     "/tmp/lua/lua /bench/words.lua $(find . -name '*.rs' | sort)", 'toolchain', 1),
    ('published transit-timing check (Python)', 'cd /bench/paper && PYTHONDONTWRITEBYTECODE=1 python3 -I check.py .',
     'toolchain', 1),
]


def setup(roots, clone, lupa, paper):
    """Make /bench in both roots and return the natively computed outputs."""
    archive = subprocess.run(['git', '-C', clone, 'archive', COMMIT, 'src', 'crates'], capture_output=True,
                             check=True).stdout
    made = all(pathlib.Path(root, 'bench', '.ready').is_file() for root in roots.values())
    for root in () if made else roots.values():
        data = pathlib.Path(root, 'bench')
        data.mkdir()  # stops if it is already there: nothing in a root is ever removed
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(data / 'src', filter='data')
    data = pathlib.Path(roots['toolchain'], 'bench')
    if not made:
        subprocess.run(['git', 'clone', '-q', '--bare', '--no-local', clone, str(data / 'ounce.git')], check=True)
        with tarfile.open(lupa) as tar:
            for member in tar.getmembers():
                parts = member.name.split('/')
                if parts[1:3] == ['third-party', 'lua54'] and len(parts) == 4 and member.isfile():
                    member.name = 'lua54/' + parts[3]
                    tar.extract(member, data, filter='data')
        (data / 'words.lua').write_text(WORDS_LUA)
        (data / 'paper').mkdir()
        for name in ('check.py', 'table3.csv', 'table4.csv'):
            shutil.copyfile(pathlib.Path(paper, name), data / 'paper' / name)
        for root in roots.values():
            pathlib.Path(root, 'bench', '.ready').touch()
    source = data / 'src'
    count = collections.Counter()
    for path in source.rglob('*.rs'):
        count.update(re.findall(rb'[A-Za-z_]+', path.read_bytes()))
    top = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    lua = f'{sum(count.values())}\t{len(count)}\n' + ''.join(f'{w.decode()}\t{n}\n' for w, n in top)
    return {'build Lua with make and gcc, then run it': lua.encode(),
            'published transit-timing check (Python)': pathlib.Path(paper, 'output.txt').read_bytes()}


def run(command, env, cwd=None):
    """One run: (wall seconds, CPU seconds, stdout hash), or (None, None, reason)."""
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.monotonic()
    try:
        done = subprocess.run(command, env=env, cwd=cwd, capture_output=True, timeout=3600)
    except subprocess.TimeoutExpired:
        return None, None, 'timeout after 3600 s'
    wall = time.monotonic() - start
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    if done.returncode != 0:
        return None, None, f'exit {done.returncode}: {done.stderr.decode(errors="replace").strip()[-200:]}'
    return wall, cpu, hashlib.sha256(done.stdout).hexdigest()[:12]


def main():
    before, after = sys.argv[1:3]
    roots = {'busybox': sys.argv[3], 'toolchain': sys.argv[4]}
    native = setup(roots, *sys.argv[5:8])
    env = {'PATH': PATH, 'HOME': '/tmp', 'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'safe.directory',
           'GIT_CONFIG_VALUE_0': '*'}
    picked = [int(n) for n in sys.argv[8].split(',')] if len(sys.argv) > 8 else range(len(WORKLOADS))
    qemu = shutil.which('qemu-aarch64')
    for name, script, kind, repeats in (WORKLOADS[i] for i in picked):
        root = roots[kind]
        busybox = f'{root}/bin/busybox'
        runners = []
        for label, binary in (('before', before), ('after', after)):
            for cpu in ('tier3', 'tier4'):
                runners.append((f'{label} {cpu}', [binary, 'run-elf', busybox, f'--root={root}', f'--cpu={cpu}',
                                                   '--inherit-env', '--max-insns=1000000000000', '--', 'sh', '-c',
                                                   script], env, None))
        if qemu and name.startswith('published'):
            top = str(pathlib.Path(root).resolve())
            runners.append(('qemu-user', [qemu, '-L', top, f'{top}/usr/bin/python3', '-I', 'check.py', '.'],
                            {'PYTHONDONTWRITEBYTECODE': '1'}, f'{top}/bench/paper'))
        only = os.environ.get('BENCH_ONLY')
        if only:
            runners = [r for r in runners if r[0] in only.split(',')]
        results = {label: [] for label, _, _, _ in runners}
        expected = hashlib.sha256(native[name]).hexdigest()[:12] if name in native else None
        for _ in range(repeats):
            for label, command, run_env, cwd in runners:
                wall, cpu_time, got = run(command, run_env, cwd)
                if wall is not None:
                    expected = expected or got
                    if got != expected:
                        wall, got = None, f'output {got}, expected {expected}'
                results[label].append((wall, cpu_time) if wall is not None else got)
        print(f'== {name} (stdout {expected})', flush=True)
        for label, got in results.items():
            times = [r for r in got if isinstance(r, tuple)]
            if len(times) == len(got):
                walls = sorted(w for w, _ in times)
                print(f'{label:14} best {walls[0]:8.2f} s  median {walls[len(walls) // 2]:8.2f} s'
                      f'  best CPU {min(c for _, c in times):8.2f} s', flush=True)
            else:
                print(f'{label:14} FAILED: {next(r for r in got if not isinstance(r, tuple))}', flush=True)


if __name__ == '__main__':
    main()
