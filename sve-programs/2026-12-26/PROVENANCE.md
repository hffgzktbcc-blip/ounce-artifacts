# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: fa61e455ca42669f40888762ed77380636d2d3dc
environment: ubuntu-24.04-arm CI runner (image 20261213.212.1, Neoverse N2 with 128-bit SVE, run 51935429177), rustc 1.101.0, program commits pinned in ounce-core docs/verify/differential.json
hardware: both
rerun: OUNCE_CORE=target/release/ounce-core bash scripts/verify/sve_programs.sh

# The run built GitHub's test merge of that commit into ounce-core 754ac0a7ff9fe84b9b5f37aa81dbbbb2219e185a, which RESULTS.md names.
# The reference chip is 128 bits wide. The 256 rows show ounce-core's 256-bit mode giving the same output as that chip; no 256-bit chip ran them.
