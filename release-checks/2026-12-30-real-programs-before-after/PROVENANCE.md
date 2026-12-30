# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: e7d1c8db99dbfa359903b009bed29418ea68d7ce, c5ddb07923f63e2543fe0242875dedb7fd6879a8
environment: x86-64 Linux container, Intel Xeon 2.10 GHz, 4 cores, 15 GiB; ounce-core built from source with cargo build --release --locked --features native-jit, rustc 1.99.0; qemu-aarch64 8.2.2 for the one comparison
hardware: emulated
rerun: not rerunnable, because the two Alpine aarch64 roots are assembled by hand-run steps that this folder does not script
