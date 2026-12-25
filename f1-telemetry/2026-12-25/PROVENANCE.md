# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: b729c9a1960bffec5d86a21588db653b49a812ef
environment: ubuntu-24.04-arm CI runner (run 51759129479, verify-f1-telemetry.yml), Zig 0.17.1, FastF1 3.6.1, NumPy 2.5.5, pandas 2.3.3, SciPy 1.18.1
hardware: both
rerun: ZIG=/path/to/zig OUNCE_CORE=target/release/ounce-core bash scripts/verify/f1_telemetry.sh
