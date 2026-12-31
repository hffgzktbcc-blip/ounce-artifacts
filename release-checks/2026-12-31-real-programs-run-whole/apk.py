"""Unpack Alpine aarch64 packages and their dependencies into a root. usage: python3 -I apk.py DL ROOT PKG..."""
import io
import os
import subprocess
import sys
import tarfile
import urllib.request

MIRROR = 'https://dl-cdn.alpinelinux.org/alpine/v3.23'
dl, root, wanted = sys.argv[1], sys.argv[2], sys.argv[3:]


def fetch(url, dest):
    if not os.path.exists(dest):
        with urllib.request.urlopen(url, timeout=300) as r, open(dest + '.part', 'wb') as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        os.rename(dest + '.part', dest)
    return dest


packages, provides = {}, {}
for repo in ('main', 'community'):
    index = fetch(f'{MIRROR}/{repo}/aarch64/APKINDEX.tar.gz', f'{dl}/APKINDEX-{repo}.tar.gz')
    with tarfile.open(index) as tar:
        text = tar.extractfile('APKINDEX').read().decode()
    for block in text.split('\n\n'):
        f = dict(line.split(':', 1) for line in block.splitlines() if ':' in line)
        if 'P' not in f:
            continue
        f['repo'] = repo
        packages.setdefault(f['P'], f)
        for token in f.get('p', '').split():
            name = token.split('=')[0]
            best = provides.get(name)
            priority = int(f.get('k', 0))
            if best is None or priority > best[0]:
                provides[name] = (priority, f['P'])


def resolve(name):
    if name in packages:
        return name
    return provides[name][1] if name in provides else None


todo, done, missing = list(wanted), [], []
while todo:
    dep = todo.pop(0)
    if dep.startswith('!'):
        continue
    for op in ('>=', '<=', '><', '=', '<', '>', '~'):
        dep = dep.split(op)[0]
    name = resolve(dep)
    if name is None:
        missing.append(dep)
    elif name not in done:
        done.append(name)
        todo += packages[name].get('D', '').split()

print(f'{len(done)} packages, {sum(int(packages[n]["I"]) for n in done) / 1e6:.0f} MB installed; missing: {missing}')
for n in done:
    p = packages[n]
    apk = fetch(f'{MIRROR}/{p["repo"]}/aarch64/{n}-{p["V"]}.apk', f'{dl}/{n}-{p["V"]}.apk')
    subprocess.run(['tar', '-xzf', apk, '-C', root, '--warning=no-unknown-keyword', '--no-same-owner',
                    '--exclude=.PKGINFO', '--exclude=.SIGN.*', '--exclude=.pre-*', '--exclude=.post-*',
                    '--exclude=.trigger'], check=True)
print(' '.join(f'{n}-{packages[n]["V"]}' for n in wanted if n in packages))
