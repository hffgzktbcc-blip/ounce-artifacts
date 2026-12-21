# Ubuntu 24.04 ARM64 (`ubuntu-24.04-arm`) Nightly Instruction Fuzz & TestFloat Runs (2026-12-04)

Hardware-verified `nightly-fuzz.yml` dispatches against `hffgzktbcc-blip/ounce-core` `main` (`013f94e36e12602c24c3f06b44a57ce61a544f3d`):

| Run | Mode | Runner | Conclusion | Log |
|---|---|---|---|---|
| [47418842476](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/47418842476) | Berkeley TestFloat 3e (`testfloat=true`, `testfloat_ops=all`) | `ubuntu-24.04-arm` | `success` | `testfloat-47418842476.log` |
| [47418850386](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/47418850386) | Random instruction fuzz (`seed=20261204`, `words=1000000`) | `ubuntu-24.04-arm` | `success` | `fuzz-1m-47418850386.log` |

- **Rerun:** `gh workflow run nightly-fuzz.yml --repo hffgzktbcc-blip/ounce-core --ref 013f94e36e12602c24c3f06b44a57ce61a544f3d -f runner=ubuntu-24.04-arm -f testfloat=true -f testfloat_ops=all && gh workflow run nightly-fuzz.yml --repo hffgzktbcc-blip/ounce-core --ref 013f94e36e12602c24c3f06b44a57ce61a544f3d -f runner=ubuntu-24.04-arm -f seed=20261204 -f words=1000000`
