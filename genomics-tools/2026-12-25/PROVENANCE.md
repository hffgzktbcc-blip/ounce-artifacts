# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: b729c9a1960bffec5d86a21588db653b49a812ef
environment: ubuntu-24.04-arm CI runner (run 51759318899, verify-genomics-tools.yml), Zig 0.17.1, samtools/htslib 1.22.1, bcftools 1.22, BWA, seqtk and zlib at the commits in RESULTS.md
hardware: both
rerun: ZIG=/path/to/zig OUNCE_CORE=target/release/ounce-core bash scripts/verify/genomics_tools.sh
