#!/bin/sh
# Build the Alpine aarch64 root and run the jobs on two engines.
# usage: sh assemble-and-run.sh OUNCE_BINARY EMPTY_WORK_DIR
# The binary needs --features native-jit. The logs are written into the work directory.
set -eu
bin=$(realpath "$1")
here=$(dirname "$(realpath "$0")")
work=$(realpath "$2")
mkdir -p "$work/dl" "$work/root"
python3 -I "$here/apk.py" "$work/dl" "$work/root" alpine-baselayout busybox busybox-binsh bash coreutils \
    ca-certificates postgresql17 postgresql17-contrib nginx php84 php84-mbstring php84-openssl php84-curl \
    ffmpeg curl make ninja cmake build-base file 2>"$work/unpack.log"
# only where tar saved a link as a file
python3 -I "$here/copylinks.py" "$work/root" "$work/unpack.log" >"$work/copylinks.log"
rm -f "$work/root/var/lib/nginx/run"
mkdir -p "$work/root/var/lib/nginx/run" "$work/root/tmp"
for cpu in tier3 tier4; do
    python3 -I "$here/jobs.py" "$bin" "$work/root" "$cpu" >"$work/$cpu.log" 2>&1
done
