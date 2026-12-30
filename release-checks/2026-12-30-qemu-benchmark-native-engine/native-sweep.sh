#!/bin/bash
# The two commands behind native-sweep.log, as run inside the virtual machine. /tmp/ounce-main is a checkout of
# 1ec5622f built with --features nce; the second command adds /tmp/ounce-old at c5ddb079, built the same way.

# sweep
(cd /tmp/ounce-main/tests/linux-elf || exit 1; B=/tmp/ounce-main/target/release/ounce-core; mkdir -p /tmp/sweep; n=0; bad=0; for e in *.expected; do p=${e%.expected}; [ -f bin/$p.elf ] || continue; n=$((n+1)); timeout 20 $B run-elf bin/$p.elf --cpu=native </dev/null >/tmp/sweep/$p.n 2>/tmp/sweep/$p.ne; rc=$?; cmp -s /tmp/sweep/$p.n $e && continue; timeout 60 $B run-elf bin/$p.elf </dev/null >/tmp/sweep/$p.d 2>/dev/null; drc=$?; if cmp -s /tmp/sweep/$p.d $e; then bad=$((bad+1)); echo "$p native_rc=$rc default_rc=$drc $(head -c 160 /tmp/sweep/$p.ne | tr "\n" " ")"; else echo "$p not-comparable default_rc=$drc"; fi; done; echo "programs=$n native_only_failures=$bad")

# before and after
(cd /tmp/ounce-main && git fetch -q --depth 1 origin c5ddb07923f63e2543fe0242875dedb7fd6879a8 && git worktree add -q --detach /tmp/ounce-old c5ddb07923f63e2543fe0242875dedb7fd6879a8 && (cd /tmp/ounce-old && timeout 500 cargo build -q --release --locked --features nce 2>&1 | tail -3) && cd tests/linux-elf && for p in futexkeys itimer lockfair pifutex signalfd sigwait threadsleep timedwaits timeorder waitintr; do timeout 20 /tmp/ounce-old/target/release/ounce-core run-elf bin/$p.elf --cpu=native </dev/null >/tmp/sweep/$p.o 2>/dev/null; o=$?; timeout 20 /tmp/ounce-main/target/release/ounce-core run-elf bin/$p.elf --cpu=native </dev/null >/tmp/sweep/$p.m 2>/dev/null; m=$?; echo "$p before=$o after=$m same_stdout=$(cmp -s /tmp/sweep/$p.o /tmp/sweep/$p.m && echo yes || echo no)"; done)
