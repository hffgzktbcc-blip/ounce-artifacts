# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: bdc3e252ebb7e61e54f686d912f31c6b2e9abf50, 7517e8dec6b53e3ca56c9c37648982aa5d296d86
environment: ubuntu-24.04-arm CI runner (Neoverse-N2), Zig 0.17.1, XSBench ba08e5221af6106252b866e50ea123c69d31a4e2, RSBench 34b644787ea9af4fb188e1253da72e09bbed9989 (run.log)
hardware: both
rerun: ZIG=/path/to/zig OUNCE_CORE=target/release/ounce-core BASE=7517e8dec6b53e3ca56c9c37648982aa5d296d86 RUNS=3 bash scripts/verify/tier4-speed.sh
