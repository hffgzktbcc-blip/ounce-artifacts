# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 013f94e36e12602c24c3f06b44a57ce61a544f3d
environment: ubuntu-24.04-arm runner; ounce-core 013f94e36e12602c24c3f06b44a57ce61a544f3d (nightly-fuzz.yml); rustc 1.100.1 (README.md, logs)
hardware: both
rerun: gh workflow run nightly-fuzz.yml --repo hffgzktbcc-blip/ounce-core --ref 013f94e36e12602c24c3f06b44a57ce61a544f3d -f runner=ubuntu-24.04-arm -f testfloat=true -f testfloat_ops=all && gh workflow run nightly-fuzz.yml --repo hffgzktbcc-blip/ounce-core --ref 013f94e36e12602c24c3f06b44a57ce61a544f3d -f runner=ubuntu-24.04-arm -f seed=20261204 -f words=1000000
