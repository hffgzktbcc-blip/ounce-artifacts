#!/bin/sh
B=/tmp/fuzzbuild-njit/release/ounce-core; R=/tmp/hawking-rootfs
for e in interpreter tier4; do
  ./run.sh $e-x11 $e no X=11 &
  ./run.sh $e-x17 $e no X=12345678901234567 &
  ./run.sh $e-under $e no "_=/a/much/longer/path/that/a/shell/might/leave/in/the/environment/ounce-core" &
  # full inherited environment, as the 12 Dec runs were made
  ( $B run-elf $R/usr/bin/python3.12 --cpu=$e --root=$R --deterministic --inherit-env --max-insns=1000000000000 -- /work/hawking_twa_mf.py >$e-full.out 2>$e-full.err; echo "$e-full (inherited shell env): $(tail -1 $e-full.err) out=$(shasum $e-full.out | cut -c1-12)" ) &
done
wait
