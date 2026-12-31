"""Check what the jobs printed. usage: python3 -I verify.py

PHP, PostgreSQL, nginx and the file tools are checked against values computed here; FFmpeg and the C++ program
against reference.log, which reference.sh wrote without ounce-core."""
import hashlib
import json
import pathlib

here = pathlib.Path(__file__).resolve().parent
logs = {name: (here / name).read_text() for name in ('tier3.log', 'tier3-added.log', 'tier4.log')}
reference = (here / 'reference.log').read_text().splitlines()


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
    # the file fetched plain and gzipped, then 30 requests
    'nginx': [sha(numbers(2000)) + '  -'] * 2 + ['30'],
    'files': [sha(numbers(100000)) + '  a', sha(numbers(100000), 'sha512')[:40], str(len(numbers(100000)))],
    'ffmpeg': reference[1:4],
    'cmake': reference[5:6],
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
        missing = [value for value in set(expected[name]) if lines.count(value) < expected[name].count(value)]
        print(f'{log}: {name}: ' + ('MISSING ' + repr(missing) if missing else 'matches'))
        bad += bool(missing)
raise SystemExit(bad)
