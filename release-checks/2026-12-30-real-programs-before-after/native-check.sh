#!/bin/sh
# The same three pipelines with the host's own tools, to check the emulated output. Each line must print
# the hash bench.py prints for that workload. Usage: sh native-check.sh <busybox root> <toolchain root>,
# after bench.py has made /bench in both.
set -e
export LC_ALL=C GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'
C=93ec3677a6798c2d186464baae8614781d391121
printf 'word counts 2c045843bb72: '
(cd "$1/bench/src/src/linux" && find . -name '*.rs' | sort | xargs cat | tr -cs 'A-Za-z_' '\n' | sort | uniq -c |
    sort -rn | head -20) | sha256sum | cut -c1-12
# --sort=name: ounce-core lists a directory by name, so the guest's tar stores files in that order.
printf 'tar round trip 134513d0271c: '
(cd "$1/bench" && tar --sort=name -cf - src | gzip -6 | gzip -d | tar -xOf - | sha256sum) | sha256sum | cut -c1-12
printf 'git report 3e39ac0e7bc6: '
(cd "$2/bench/ounce.git" && git --no-pager log --format=%ad --date=short $C | sort | uniq -c | sort -rn | head -5
    git diff --stat v1.2.0 v1.3.0 | tail -1
    git log -n 200 --stat $C | wc -l) | sha256sum | cut -c1-12
