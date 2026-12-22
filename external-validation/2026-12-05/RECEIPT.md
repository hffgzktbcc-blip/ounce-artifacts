# Receipt: differential CI on the Linux ARM runner (5 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check, arm-routines** | **Passed.** CI run 47487206207, upstream `414526d7a12976a70f882082ed25d8c8752fea35`: fast string/MTE suite on interpreter, Tier-3 and Tier-4; memset and chksum (simple/scalar/simd) on Tier-3 and Tier-4; 1183 wall seconds. |
| **Machine Check, xxhash** | **Passed.** CI run 47487209838, upstream `2ec67caeb18ec15ae60c0853174331089acddfc0`: sanity_test -O3, 49,948 tests, 5,201,244,922 instructions across all engines; 312 s. |
| **Machine Check, testfloat** | **Passed.** CI run 47487212877 (berkeley-softfloat `afdc157e` + berkeley-testfloat `a9c849f1`): -all1 (47 function/rounding suites) and -all2 (38 suites), 0 errors; 197 s. |
| **Machine Check, byteorder** | **Passed.** CI run 47487215655: 1 test binary, 680 tests, 0 differences vs native arm64; 59 s. |

The runs were the differential.yml workflow with runners=linux-arm, engines=interpreter/tier3/tier4 and opt=O1, on an ubuntu-24.04-arm runner. This is conformance against native arm64 on a CI runner, not an independent reproduction by a third party.

## Rerun it

- Date: 2026-12-05 (archive date; the folder records no timezone).
- Runner commit: `bee80e4f766e58d80aa6e23a3ea33e757ccb9140` (PROVENANCE.md).
- Environment: ubuntu-24.04-arm runner; ounce-core v0.13.1 native-jit; differential.yml, O1.
- Not rerunnable: no single local command is recorded, and `gh workflow run --ref` cannot target an untagged past commit; the evidence is the four CI run logs: 47487206207, 47487209838, 47487212877, 47487215655.

## Limits of this check

- The evidence is CI logs; the runs cannot be pointed at that past commit again.
- One workflow configuration (O1), one runner image.
- Not an independent third-party reproduction.
