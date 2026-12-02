# Berkeley TestFloat vectors against the host CPU, Tier-3 and Tier-4, 2 Dec 2026

Berkeley TestFloat 3e (`testfloat_gen -level 1`, ARM-VFPv2 specialization, `-tininessbefore`) generated the operands. `fuzz_host --vectors` ran each vector on the runner's own CPU, and `ounce-core fuzz-replay` replayed the trace through Tier-3 and Tier-4. **The reference is each runner's CPU, not TestFloat's expected column.** Run from the `Nightly instruction fuzz` workflow (`testfloat=true`, defaults) at ounce-core commit `4085b46`, from the branch of PR #793. TestFloat and SoftFloat 3e are downloaded from jhauser.us at run time, not stored here. Their pinned sha256 are `6d4bdf0096b48a653aa59fc203a9e5fe18b5a58d7a1b715107c7146776a0aad6` (TestFloat-3e.zip) and `21130ce885d35c1fe73fc1e1bf2244178167e05c6747cad5f450cc991714c746` (SoftFloat-3e.zip).

| Host | Run | CPU as logged | Cases | Vectors | Executed on host | Tier-3 and Tier-4 mismatches | Flag-only differences | Time |
|---|---|---|---|---|---|---|---|---|
| `ubuntu-24.04-arm` | 46924818609 | Neoverse-N2 (part 0xd49) | 149 | 2,599,152 | 2,599,152 | 0 | 0 | 374 s |
| `macos-latest` | 46924826693 | Apple M1 (Virtual) | 149 | 2,599,152 | 2,599,152 | 0 | 0 | 513 s |

Totals above were summed from the per-case lines of the two logs in this folder. A case is one function and one rounding mode. `mulAdd` keeps every 64th vector (stride 64); every other function runs all level-1 vectors.

## TestFloat's own column (informational)

TestFloat's expected result differed from the host only for `f32_mulAdd` and `f64_mulAdd`: 528 vectors on the arm runner and 532 on macOS in total. Exception flags never differed. The workflow logs only the first ten per case. In those, both a product operand and the addend are NaNs: SoftFloat's ARM-VFPv2 rules return the product operand's NaN, and the hardware returns the addend's. The remaining vectors were not read one by one.

## Limits

- Functions covered: add, sub, mul, div, sqrt, mulAdd, f32/f64 conversions, int/float conversions, roundToInt (and exact), comparisons; not f16, f128/extF80, `rem` or round-to-odd.
- Level 1 is a sample of TestFloat's space, not exhaustive. The FZ pass (`testfloat_fz=true`) was not run.
- Tier-3 and Tier-4 share the interpreter's decoder and floating-point code, so their agreement with each other is regression evidence. The agreement with the host is what carries the claim, for these inputs only.
- Two hosts, one commit, one day.

Files: `testfloat_linux-arm_46924818609.log` and `testfloat_macos_46924826693.log` (the `testfloat.log` each job uploaded).
