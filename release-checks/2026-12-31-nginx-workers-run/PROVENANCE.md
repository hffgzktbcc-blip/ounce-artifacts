# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 7add325ffd96e74fb610376f6af319bcde06bdf7
environment: x86-64 Linux 6.18 container, 4 cores; ounce-core built from source with cargo build --release --locked --features native-jit; the Alpine v3.23 aarch64 root of ../2026-12-31-real-programs-run-whole
hardware: emulated
rerun: not rerunnable, because Alpine replaces package versions on its mirror, so the root cannot be rebuilt with the same packages
