#!/bin/sh
B=/tmp/fuzzbuild-njit/release/ounce-core; R=/tmp/hawking-rootfs
( $B run-elf $R/usr/bin/python3.12 --cpu=interpreter --root=$R --deterministic --inherit-env --max-insns=1000000000000 -- /work/hawking_twa_mf.py >ex-int.out 2>ex-int.err; tail -1 ex-int.err ) &
( $B run-elf $R/usr/bin/python3.12 --cpu=tier4 --root=$R --deterministic --inherit-env --max-insns=1000000000000 --report-json=ex-t4.json -- /work/hawking_twa_mf.py >ex-t4.out 2>ex-t4.err; tail -1 ex-t4.err ) &
wait
