# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 013f94e36e12602c24c3f06b44a57ce61a544f3d
environment: ubuntu-24.04-arm runner; ounce-core 013f94e36e12602c24c3f06b44a57ce61a544f3d (nightly-fuzz.yml); rustc 1.100.1 (README.md, logs)
hardware: both
rerun: not rerunnable, because no local rerun command is recorded and gh workflow run --ref cannot target an untagged past commit (the evidence is two nightly-fuzz.yml CI run logs: 47418842476 and 47418850386)
