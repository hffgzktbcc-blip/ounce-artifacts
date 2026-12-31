"""Check what the jobs printed against values computed here, without the emulator. usage: python3 -I verify.py"""
import hashlib
import json
import pathlib

here = pathlib.Path(__file__).resolve().parent
logs = {name: (here / name).read_text() for name in ('tier3.log', 'tier3-added.log', 'tier4.log')}


def sha(data, kind='sha256'):
    return hashlib.new(kind, data).hexdigest()


def numbers(last):
    return ''.join(f'{i}\n' for i in range(1, last + 1)).encode()


words = {}
for i in range(200000):
    key = 'k' + str(i * 31 % 977)
    words[key] = words.get(key, 0) + 1
rows = [hashlib.md5(str(i).encode()).hexdigest() for i in range(1, 50001)]
expected = {
    'php': [f'{len(words)} {sha(json.dumps(dict(sorted(words.items())), separators=(",", ":")).encode())}',
            'gz ' + sha(b'abc\n' * 1000, 'md5')],
    'postgres': [f'50000|{sum(range(1, 50001))}|{min(rows)}|{max(rows)}', 'stopped'],
    'nginx': [sha(numbers(2000)) + '  -'],
    'files': [sha(numbers(100000)) + '  a', sha(numbers(100000), 'sha512')[:40], str(len(numbers(100000)))],
    # printed by the same ffmpeg binary and commands under qemu-aarch64 8.2.2
    'ffmpeg': ['mpeg4,320,240,75', 'aac,131', '10a1ea58fc3573942bd355648332cdd74c28d9a2dfd84d6b8235e728200ca3df  -'],
    # printed by the same source built with g++ 13.3.0 for x86-64 and run natively
    'cmake': ['caught 977 -3260103977925528968'],
}
where = {
    'tier3.log': ['php', 'postgres', 'ffmpeg', 'cmake'],
    'tier3-added.log': ['nginx', 'files'],
    'tier4.log': list(expected),
}
bad = 0
for log, names in where.items():
    lines = logs[log].splitlines()
    for name in names:
        missing = [value for value in expected[name] if value not in lines]
        print(f'{log}: {name}: ' + ('MISSING ' + repr(missing) if missing else 'matches'))
        bad += bool(missing)
raise SystemExit(bad)
