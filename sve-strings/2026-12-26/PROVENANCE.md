# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: aa4cf269285b51af521cb5261e5fe10068916c72
environment: ubuntu-24.04-arm CI runner (image 20261213.212.1), rustc 1.101.0, ARM-software/optimized-routines 6af9c3ffa027a5095cea10cc920a969bffd93ba2, run 51957587918
hardware: both
rerun: OUNCE_CORE=target/release/ounce-core bash scripts/verify/sve_string_routines.sh

# The run built GitHub's test merge of that commit into ounce-core main; RESULTS.md names it.
# The reference chips are 128 bits wide. The 256 rows show ounce-core's 256-bit mode giving the same output as those
# chips; no 256-bit chip ran them.
