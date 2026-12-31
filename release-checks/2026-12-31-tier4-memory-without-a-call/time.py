"""Time real jobs under two ounce-core builds, taking turns. usage: python3 -I time.py MAIN HELD ROOTS [RUNS]"""
import hashlib
import subprocess
import sys
import time

main, held, roots = sys.argv[1:4]
runs = int(sys.argv[4]) if len(sys.argv) > 4 else 3
PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
ENV = {'PATH': PATH, 'HOME': '/tmp', 'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'safe.directory',
       'GIT_CONFIG_VALUE_0': '*'}
COMMIT = '93ec3677a6798c2d186464baae8614781d391121'
PY = ('import json,hashlib; d=[{"i":i,"s":str(i)*3} for i in range(60000)]; '
      'print(hashlib.sha256(json.dumps(sorted(d,key=lambda x:x["s"])).encode()).hexdigest()[:16])')

JOBS = [
    ('tar, gzip, checksum', 'busybox', 'cd /bench && tar -cf - src | gzip -6 | gzip -d | tar -xOf - | sha256sum'),
    ('word counts', 'busybox', "cd /bench/src/src/linux && find . -name '*.rs' | sort | xargs cat | "
     "tr -cs 'A-Za-z_' '\\n' | sort | uniq -c | sort -rn | head -20"),
    ('git log and diff', 'toolchain', f'cd /bench/ounce.git && git log --format=%ad --date=short {COMMIT} | sort | '
     f'uniq -c | sort -rn | head -5; git diff --stat v1.2.0 v1.3.0 | tail -1; git log -n 200 --stat {COMMIT} | wc -l'),
    ('python json and sort', 'toolchain', f"python3 -c '{PY}'"),
]

for name, kind, script in JOBS:
    root = f'{roots}/{kind}'
    seen = set()
    best = {}
    for _ in range(runs):
        for label, binary in (('main tier4', main), ('held tier4', held), ('held tier3', held)):
            cpu = label.split()[1]
            start = time.monotonic()
            done = subprocess.run([binary, 'run-elf', f'{root}/bin/busybox', f'--root={root}', f'--cpu={cpu}',
                                   '--inherit-env', '--max-insns=1000000000000', '--', 'sh', '-c', script],
                                  env=ENV, capture_output=True, timeout=1800)
            wall = time.monotonic() - start
            seen.add((done.returncode, hashlib.sha256(done.stdout).hexdigest()[:12]))
            best[label] = min(wall, best.get(label, wall))
    print(f'{name:22}', '  '.join(f'{k} {v:6.2f} s' for k, v in best.items()),
          '  outputs agree' if len(seen) == 1 and next(iter(seen))[0] == 0 else f'  DIFFER {seen}', flush=True)
