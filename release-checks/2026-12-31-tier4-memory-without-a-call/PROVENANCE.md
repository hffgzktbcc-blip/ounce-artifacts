# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 0cd099810e12e6b6335cdef4da148c985da064a3, edabeb7d09a776aa10f6184ff0eb60918ebbacc8, f632d87174c24c07c87f29f943a9dd45ce7ba736
environment: x86-64 Linux 6.18 container, 4 cores; ounce-core built from source with cargo build --release --locked --features native-jit; Alpine aarch64 roots with the programs named in timings.log
hardware: emulated
rerun: not rerunnable, because the two Alpine aarch64 roots are assembled by hand-run steps that this folder does not script
