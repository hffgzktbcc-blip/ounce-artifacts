#!/usr/bin/env python3
"""Rebuild the skeptic/ test binaries from source without embedding a home-folder path.

Usage (from the repository root, with a Zig 0.17.1 toolchain folder):
    python3 scripts/rebuild_skeptic_elfs.py --zig /path/to/zig-toolchain          # overwrite
    python3 scripts/rebuild_skeptic_elfs.py --zig /path/to/zig-toolchain --check  # compare only

Zig writes the absolute location of its own libraries into debug info, so the toolchain is copied to
a temporary folder under /tmp and the build runs there with relative paths.

--check passes when each rebuilt binary has the same entry point and the same loaded code and data
as the committed one, and neither file contains a home-folder path.
"""
import argparse, hashlib, json, os, shutil, struct, subprocess, sys, tempfile

SOURCED = "skeptic"  # every <name>.elf with a <name>.c beside it
MUTANTS = "skeptic/rebuild-2026-12-14"  # fuzzer copies of primes.c with a few bytes changed
FLAGS = ["-target", "aarch64-linux-musl", "-O2", "-static", "-fdebug-compilation-dir=."]
HOME_MARKERS = (b"/Users/", b"/home/")
# Never held a home path, and these flags do not reproduce its code, so it is left as committed.
LEAVE_ALONE = {"sigaltstack_parity_break.elf"}


def segments(data):
    off = struct.unpack_from("<Q", data, 0x20)[0]
    size, count = struct.unpack_from("<HH", data, 0x36)
    return [struct.unpack_from("<IIQQQQQQ", data, off + i * size) for i in range(count)]


def loaded_image(data):
    """What the program runs: the entry point and every loadable segment."""
    out = [struct.unpack_from("<Q", data, 0x18)[0]]
    for kind, flags, offset, vaddr, _, filesz, memsz, _ in segments(data):
        if kind != 1:
            continue
        body = bytearray(data[offset:offset + filesz])
        if offset == 0:  # section-table position moves with debug-info size and is not used to run
            body[0x28:0x30] = bytes(8)
        out.append((vaddr, flags, filesz, memsz, hashlib.sha256(body).hexdigest()))
    return out


def section_offset(data, wanted):
    shoff = struct.unpack_from("<Q", data, 0x28)[0]
    size, count, names = struct.unpack_from("<HHH", data, 0x3A)
    table = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * size) for i in range(count)]
    for entry in table:
        start = table[names][4] + entry[0]
        if data[start:data.index(b"\0", start)].decode() == wanted:
            return entry[4], entry[5]
    sys.exit(f"section {wanted} not found")


def mutate(base, spec):
    data = bytearray(base)
    for vaddr, value in spec["flips"].items():
        address = int(vaddr, 16)
        for kind, _, offset, start, _, filesz, _, _ in segments(base):
            if kind == 1 and start <= address < start + filesz:
                data[offset + address - start] = int(value, 16)
                break
        else:
            sys.exit(f"address {vaddr} is not in a loaded segment")
    if spec["truncate_at"]:
        name, into = spec["truncate_at"]
        offset, size = section_offset(base, name)
        del data[offset + min(into, size):]
    return bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zig", required=True, help="folder holding the zig executable and lib/")
    parser.add_argument("--check", action="store_true", help="compare, do not overwrite")
    args = parser.parse_args()

    repo = os.getcwd()
    targets = []
    for folder, _, names in os.walk(SOURCED):
        for name in sorted(names):
            source = os.path.join(folder, name[:-4] + ".c")
            if name.endswith(".elf") and name not in LEAVE_ALONE and os.path.isfile(source):
                targets.append((os.path.join(folder, name), source))
    with open(os.path.join(MUTANTS, "mutations.json")) as handle:
        mutants = json.load(handle)

    failed = 0
    with tempfile.TemporaryDirectory(prefix="ounce-elfs-", dir="/tmp") as work:
        work = os.path.realpath(work)
        shutil.copytree(args.zig, os.path.join(work, "zig"), symlinks=True)
        src = os.path.join(work, "src")
        os.mkdir(src)
        env = dict(os.environ, ZIG_LIB_DIR="../zig/lib", ZIG_LOCAL_CACHE_DIR="../local-cache",
                   ZIG_GLOBAL_CACHE_DIR="../global-cache")

        def build(source):
            name = os.path.basename(source)[:-2]
            shutil.copy(os.path.join(repo, source), os.path.join(src, name + ".c"))
            subprocess.run(["../zig/zig", "cc", *FLAGS, name + ".c", "-o", name + ".elf"],
                           cwd=src, env=env, check=True)
            with open(os.path.join(src, name + ".elf"), "rb") as handle:
                return handle.read()

        def results():
            for target, source in sorted(targets):
                yield target, build(source)
            base = build(os.path.join(MUTANTS, "primes.c"))
            for target, spec in sorted(mutants.items()):
                yield target, mutate(base, spec)

        count = 0
        for target, data in results():
            count += 1
            problem = None
            if any(marker in data for marker in HOME_MARKERS):
                problem = "rebuilt file contains a home path"
            elif args.check:
                with open(target, "rb") as handle:
                    committed = handle.read()
                if loaded_image(committed) != loaded_image(data):
                    problem = "loaded code or data differs from the committed file"
                elif any(marker in committed for marker in HOME_MARKERS):
                    problem = "committed file contains a home path"
            if problem:
                failed += 1
                print(f"FAIL {target}: {problem}")
            elif not args.check:
                with open(target, "wb") as handle:
                    handle.write(data)

    print(f"{'checked' if args.check else 'rebuilt'} {count} binaries, {failed} failed")
    sys.exit(1 if failed or count == 0 else 0)


if __name__ == "__main__":
    main()
