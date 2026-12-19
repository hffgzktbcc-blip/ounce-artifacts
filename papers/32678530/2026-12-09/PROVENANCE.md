# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 347cd2e
environment: ounce-core native-jit at the runner commit; Zig 0.17.1; Docker alpine:3 on linux/arm64 (Apple M3) for the reference (RECEIPT.md)
hardware: both
rerun: ounce-core run-elf check.elf --cpu=tier4 --deterministic
