# Arm's SVE maths library under ounce-core

Reference: this AArch64 machine, natively. ounce-core commit: caaab500c7de14446ed63926745b093415ff5635.
Sources: https://github.com/ARM-software/optimized-routines at 6af9c3ffa027a5095cea10cc920a969bffd93ba2.
CPU part: 0xd84.
Part 1/1: 11264 runs of the ulp tool, 200 points an interval, 211 seconds.

| Vector bits under ounce-core | Routines | Runs | Output lines compared | Runs that differ |
|---|---|---|---|---|
| 128 | 119 | 11264 | 1660847 | 0 |
| 256 | 119 | 11264 | 1660847 | 0 |

0 of 22528 comparisons failed or differed.
