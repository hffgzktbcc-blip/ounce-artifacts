# Receipt: genomics tools (BWA, samtools, bcftools, seqtk) through ounce-core (7 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Matched: 99 of 99 engine steps.** 33 steps x 3 engines (interpreter, Tier-3, Tier-4), each with exit 0 and stdout byte-identical to the native AArch64 Linux reference run of the same ELF. |
| **Science Check** | **Counts recorded, not checked further.** The folder records no numeric claim: the check is exit status and SHA-256 equality of each tool's output against `reference-outputs/`, and the same hash appears for every engine. |

RESULTS.md's summary line is "99 of 99 engine steps match the reference", on 33 steps from bwa, samtools, bcftools and seqtk (index, align, sort, markdup, stats, mpileup, call and more). This shows the emulator reproduces the native outputs on these steps; it does not show the genomics tools themselves are correct. SAM/BAM/CRAM outputs are omitted from the folder because their @PG lines record the absolute build path, so their hashes are per run (see `ci-run-47856345829.sha256`).

## Rerun it

- Date: 2026-12-07 (archive date; RESULTS.md is stamped 2026-12-07T15:41:36Z).
- Runner commit: `ae4795a1fb2e7be054417d1189070b71542327e0` (PROVENANCE.md).
- Environment: ubuntu-24.04-arm CI runner (run 47856345829); samtools/htslib 1.22.1, bcftools 1.22, BWA `b92993c1161e73167181558856567ef2f367e3f0`, seqtk `94e707082d39b0a038f234df676e32d9802c0dc7`, zlib `51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf`; reads from nf-core/test-datasets; Zig 0.17.1.
- Not rerunnable: no rerun command is recorded; the driver script lives in ounce-core and the evidence is the CI run's outputs (PROVENANCE.md).

## Limits of this check

- One runner, one run; the evidence is the CI run's outputs.
- Only the 33 archived steps; SAM/BAM/CRAM hashes are per run and not stored.
- Zig 0.17.1 builds the tools; the emulator's own build is not recorded here beyond the runner commit.
- Not an independent third-party reproduction.
