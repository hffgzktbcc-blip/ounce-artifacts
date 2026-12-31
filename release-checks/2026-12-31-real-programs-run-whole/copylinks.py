"""Where the unpacker saved a link as a file, put a copy of the target (from inside the root) there instead."""
import os
import shutil
import sys

root, log = os.path.realpath(sys.argv[1]), sys.argv[2]
names = {line.split('saved as a file: ')[1].strip().strip('"') for line in open(log) if 'saved as a file: ' in line}
for dirpath, _, files in os.walk(root):
    for name in names.intersection(files):
        path = os.path.join(dirpath, name)
        if os.path.islink(path) or os.path.getsize(path) > 200:
            continue
        target = open(path).read()
        source = os.path.join(root, target.lstrip('/')) if target.startswith('/') else os.path.join(dirpath, target)
        source = os.path.realpath(source)
        shown = f'{path[len(root):]} -> {target}'
        if not source.startswith(root + os.sep) or not os.path.exists(source):
            print('left as it is:', shown)
            continue
        os.remove(path)
        if os.path.isdir(source):
            shutil.copytree(source, path, symlinks=True)
        else:
            shutil.copy2(source, path)
        print('copied:', shown)
