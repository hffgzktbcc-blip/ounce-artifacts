# External Differential Verification Runs on `ubuntu-24.04-arm` (2026-12-05)

- **`ounce-core` commit:** `bee80e4f766e58d80aa6e23a3ea33e757ccb9140` (`v0.13.1`, built with `--features native-jit` on `ubuntu-24.04-arm`)
- **Workflow:** `differential.yml` (`runners=linux-arm`, `engines="interpreter tier3 tier4"`, `opt=O1`)
- **Rerun (workflow dispatch at `bee80e4f766e58d80aa6e23a3ea33e757ccb9140`):** `gh workflow run differential.yml --repo hffgzktbcc-blip/ounce-core --ref bee80e4f766e58d80aa6e23a3ea33e757ccb9140 -f target=<arm-routines|xxhash|testfloat|crate-byteorder> -f runners=linux-arm -f engines="interpreter tier3 tier4" -f opt=O1`

| Target | Run ID | Upstream Commit | Result | Wall Seconds | Log |
|---|---|---|---|---|---|
| `arm-routines` | [`47487206207`](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/47487206207) | `ARM-software/optimized-routines` (`414526d7a12976a70f882082ed25d8c8752fea35`) | PASS: fast string/MTE suite on `interpreter`/`tier3`/`tier4`; `memset` and `chksum` (`simple`/`scalar`/`simd`) on `tier3`/`tier4` | 1183 | [`arm-routines-47487206207.log`](differential-linux-arm/arm-routines-47487206207.log) |
| `xxhash` | [`47487209838`](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/47487209838) | `Cyan4973/xxHash` (`2ec67caeb18ec15ae60c0853174331089acddfc0`) | PASS: `sanity_test` (`-O3`) — 49,948 tests, `5,201,244,922` instructions across `interpreter`/`tier3`/`tier4` | 312 | [`xxhash-47487209838.log`](differential-linux-arm/xxhash-47487209838.log) |
| `testfloat` | [`47487212877`](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/47487212877) | `berkeley-softfloat-3` (`afdc157e...`) + `berkeley-testfloat-3` (`a9c849f1...`) | PASS: `-all1` (47 function/rounding suites, 0 errors) and `-all2` (38 function/rounding suites, 0 errors) across `interpreter`/`tier3`/`tier4` | 197 | [`testfloat-47487212877.log`](differential-linux-arm/testfloat-47487212877.log) |
| `crate-byteorder` | [`47487215655`](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/47487215655) | `byteorder` (`crates.io`) | PASS: 1 test binary, 680 tests, 0 differences vs native `arm64` across `interpreter`/`tier3`/`tier4` | 59 | [`crate-byteorder-47487215655.log`](differential-linux-arm/crate-byteorder-47487215655.log) |
