# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 6fc4651919f0bef2f51646529b70715433b10d3a
environment: ubuntu-24.04-arm CI runner (image 20261213.212.1, Neoverse N2, run 51768987139), rustc 1.101.0, Zig 0.17.1, program commits pinned in scripts/verify/tier4-speed-real.sh, inputs pinned in data.sha256
hardware: both
rerun: ZIG=/path/to/zig OUNCE_CORE=target/release/ounce-core bash scripts/verify/tier4-speed-real.sh
