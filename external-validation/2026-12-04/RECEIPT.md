# Receipt: third-party test suites through ounce-core (4 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check, optimized-routines** | **One pass, the rest hit the instruction budget.** strlen PASS rc=0 on all engines (23,667,650 instructions); memcmp rc=73 on Tier-4 (5B instruction budget exhausted, LEN=250000 matrix); memcpy/memmove/memset/memchr rc=73 on all engines (200M-2B budget). |
| **Machine Check, QEMU tests** | **Mixed.** test-2150, test-2248, test-2375 and test-aes PASS on all 3 engines; lse2-fault rc=70 (unimplemented syscall 194, shmget); pcalign-a64 rc=71 (unaligned PC fetched instead of SIGBUS; fixed afterwards by ounce-core #822, merged 4 Dec 2026, but the QEMU binary was not re-run on the fixed build); sysregs rc=1; dcpop, dcpodp and test-826 skipped (ccpp/ccdp/sve2 features not compiled or advertised). |
| **Machine Check, crates** | **All ran.** Five unmodified crates.io crates via run-elf (aarch64-unknown-linux-musl), rc=0 on all 3 engines: cpufeatures-0.3.1 (host 1 pass, guest 2), fnv-1.0.7 (2/1), scopeguard-1.2.0 (6/8; its readme integration bin exited 101 on all tiers), subtle-2.6.1 (7/28), zeroize-1.9.0 (9/2+16). |

RESULTS.md calls this bounded-verified conformance on the listed upstream tests, not third-party independent reproduction, which would need an outside person on their own machine. The rc=73 rows are budget exhaustion, not tool failures, and the rc=70/71/1 rows are real gaps in the build that ran.

## Rerun it

- Date: 2026-12-04 (archive date; the folder records no timezone).
- Runner commit: `a5dad958addc5d09c76061cf0e87c026e3f0dd9c` (PROVENANCE.md).
- Environment: ounce-core v0.13.1 native-jit at that commit, built on aarch64-macos; zig cc 0.17.1; rustc and rust-lld.
- Not rerunnable: the suites were run by hand and only summaries and logs are archived (PROVENANCE.md).

## Limits of this check

- Summaries and logs only; no single command reruns the suites.
- One Mac; not an outside reproduction by a third party.
- Some suites stopped at an instruction budget or on real gaps (listed above).
