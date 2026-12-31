# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 02ef6f8cec4a70672b28f42f62ed7cdacdfe997b
environment: x86-64 Linux 6.18 container, 4 cores; ounce-core built from source with cargo build --release --locked --features native-jit; Alpine v3.23 aarch64 packages with the sha256 in packages.txt; QEMU 8.2.2 and g++ 13.3.0 for the comparisons
hardware: emulated
rerun: not rerunnable, because Alpine replaces package versions on its mirror, so assemble-and-run.sh would fetch newer packages than packages.txt names
