# Arm's SVE string functions under ounce-core

Reference: each AArch64 runner, natively. ounce-core commit: caaab500c7de14446ed63926745b093415ff5635.
Sources: https://github.com/ARM-software/optimized-routines at 6af9c3ffa027a5095cea10cc920a969bffd93ba2.
One job per test program; this table joins the eleven RESULTS.md files. CPU part is that job's runner.

| Test program | SVE functions in it | Vector bits under ounce-core | Seconds | Output | CPU part |
|---|---|---|---|---|---|
| memchr | 2 | 128 | 884 | same | 0xd49 |
| memchr | 2 | 256 | 1075 | same | 0xd49 |
| memcmp | 2 | 128 | 379 | same | 0xd49 |
| memcmp | 2 | 256 | 501 | same | 0xd49 |
| stpcpy | 1 | 128 | 96 | same | 0xd84 |
| stpcpy | 1 | 256 | 119 | same | 0xd84 |
| strchr | 2 | 128 | 609 | same | 0xd84 |
| strchr | 2 | 256 | 686 | same | 0xd84 |
| strchrnul | 2 | 128 | 708 | same | 0xd49 |
| strchrnul | 2 | 256 | 822 | same | 0xd49 |
| strcmp | 2 | 128 | 354 | same | 0xd84 |
| strcmp | 2 | 256 | 440 | same | 0xd84 |
| strcpy | 1 | 128 | 95 | same | 0xd49 |
| strcpy | 1 | 256 | 132 | same | 0xd49 |
| strlen | 4 | 128 | 2 | same | 0xd49 |
| strlen | 4 | 256 | 2 | same | 0xd49 |
| strncmp | 1 | 128 | 608 | same | 0xd49 |
| strncmp | 1 | 256 | 812 | same | 0xd49 |
| strnlen | 1 | 128 | 438 | same | 0xd49 |
| strnlen | 1 | 256 | 516 | same | 0xd49 |
| strrchr | 1 | 128 | 639 | same | 0xd49 |
| strrchr | 1 | 256 | 751 | same | 0xd49 |

0 of 22 runs failed or differed.
