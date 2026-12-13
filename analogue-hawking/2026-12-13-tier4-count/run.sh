#!/bin/sh
# usage: run.sh <label> <engine> <report yes|no> [extra NAME=VALUE]
B=/tmp/fuzzbuild-njit/release/ounce-core; R=${R:-/tmp/hawking-rootfs}
label=$1; e=$2; rep=$3; shift 3
if [ "$rep" = yes ]; then REP="--report-json=$label.json"; else REP=""; fi
env -i HOME=/root PATH=/usr/bin:/bin PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 "$@" $B run-elf $R/usr/bin/python3.12 --cpu=$e --root=$R --deterministic --inherit-env $REP --max-insns=1000000000000 -- /work/hawking_twa_mf.py >$label.out 2>$label.err
echo "$label env[$*] report=$rep: $(tail -1 $label.err) out=$(shasum $label.out | cut -c1-12)"
