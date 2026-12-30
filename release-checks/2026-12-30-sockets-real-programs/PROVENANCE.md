# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 9ca7c9f625b325a52132fd0786cfed521646879d
environment: x86-64 Linux 6.18 container, 4 cores; ounce-core built from source with cargo build --release --locked --features native-jit; strace 6.8; an Alpine aarch64 root with the program versions in output.log
hardware: emulated
rerun: not rerunnable, because the Alpine aarch64 root is assembled by hand-run steps that this folder does not script
